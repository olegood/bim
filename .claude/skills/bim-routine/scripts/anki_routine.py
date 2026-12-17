#!/usr/bin/env python3
"""The weekly and the monthly upkeep routine: run the other skills' read-only scripts in a fixed order, keep the
run's state, and write one dated report.

This script measures nothing itself. Every number comes from a script that already exists, run here as a
subprocess with its own --json, or from the summary lines it prints:

    stats-week, stats-month  bim-stats      anki_stats.py --days 7 | 30
    check-week, check-month  bim-check      anki_health.py --query '<the scope>'
    anchor-lapsed            bim-anchor     anki_anchor.py lapsed
    preset                   bim-preset     anki_preset.py diff
    fsrs                     bim-fsrs       anki_fsrs.py check, then optimize (a dry run on a private copy)
    coverage                 bim-coverage   anki_coverage.py <root>, for the topics studied this month
    lint                                    scripts/lint_taxonomy.py --anki
    note-type                bim-note-type  anki_note_type.py diff
    retire                                  the topics with no reviews and no new cards, from stats-month
    audit                    bim-anchor     nothing to run here: the skill runs its own script
    handoff                  bim-fix        groom_budget.py, and the oldest notes of the meta:: queue

What it adds, and no other script does:
- the run's state: which steps are done, wait for the user, were skipped, or failed, so a run that stops is
  picked up again on the same Anki day and the report says what didn't run;
- the scopes, from numbers that exist: the week's search, the topics studied this month, the topics untouched;
- the findings the user already settled (a pair judged fine, a card already tagged), so the weekly check
  doesn't raise them again while the cards stay as they are;
- the carry-over from the report before, the month's health score, and the hand-off lines.

Four steps end in a judgment, and three of them in a write that needs the user's approval: check-week, fsrs,
check-month, and audit. `run` stops at each one (WAITING). Claude does that step with the skill that owns it,
writes its outcome down with `record`, and calls `run` again.

Usage (from the repo root, Anki running):
    anki_routine.py run week --work <scratchpad>/routine            # run until a step waits; again to go on
    anki_routine.py run month --work <dir> --skip audit             # a step the user doesn't want today
    anki_routine.py record week check-week --work <dir> --status done --proposed 4 \\
        --applied 1795448946552='meta::needs-update → meta::needs-review' --fine same-answer:123:456 --left 0
    anki_routine.py record month audit --status skipped --reason 'no time today'
    anki_routine.py report week --work <dir>                        # carry-over and hand-off; writes the report
    anki_routine.py report week --work <dir> --text <dir>/text.json # the same, with the run's own lists

The report is two files in reports/routine/ (not committed): YYYY-MM-DD-<mode>.json, the state, with IDs and
numbers and no card text, and YYYY-MM-DD-<mode>.md, the readable one. The date is the Anki day.

Exit code 0 when the command finishes (a step that failed is in the report, not in the exit code), 1 on a
wrong argument, 2 when Anki can't be reached. Writes nothing to Anki. Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
SKILLS = REPO / ".claude" / "skills"
OUT = REPO / "reports" / "routine"
STATS_DIR = REPO / "reports" / "stats"
GROOM_LOG = REPO / "logs" / "groom"
sys.dont_write_bytecode = True  # no __pycache__ in scripts/
sys.path.insert(0, str(REPO / "scripts"))
from anki_mcp import DAY, call, next_day_start, unreachable  # noqa: E402  (the shared helpers)

SCRIPTS = {
    "stats": SKILLS / "bim-stats/scripts/anki_stats.py",
    "health": SKILLS / "bim-check/scripts/anki_health.py",
    "anchor": SKILLS / "bim-anchor/scripts/anki_anchor.py",
    "budget": SKILLS / "bim-fix/scripts/groom_budget.py",
    "preset": SKILLS / "bim-preset/scripts/anki_preset.py",
    "fsrs": SKILLS / "bim-fsrs/scripts/anki_fsrs.py",
    "coverage": SKILLS / "bim-coverage/scripts/anki_coverage.py",
    "note-type": SKILLS / "bim-note-type/scripts/anki_note_type.py",
    "lint": REPO / "scripts/lint_taxonomy.py",
}

HOME = "deck:default"
WEEK_QUERY = f"{HOME} (rated:7 or added:7)"   # the cards reviewed or added in the last 7 Anki days
MONTH_QUERY = f"{HOME} added:30"              # every pair that involves a card added this month
QUEUE_QUERY = f"{HOME} tag:meta::* -tag:meta::delete-candidate"
PAIR_CHECKS = ("duplicate-exact", "same-answer", "subset", "look-alike")
TAG_CHECKS = ("missing-topic", "too-many-topics", "topic-undefined", "bloom-count", "bloom-unknown")
COVERAGE_TOPICS = 3   # the most reviewed topics get a coverage digest; the rest are named
RETIRE_ROWS = 8
BASELINE_DAYS = 21    # the health score compares the queue and the leeches with a report at least this old

WEEK = ("stats-week", "check-week", "anchor-lapsed", "handoff")
MONTH = ("stats-week", "check-week", "anchor-lapsed", "stats-month", "preset", "fsrs", "coverage", "lint",
         "check-month", "note-type", "retire", "audit", "handoff")
JUDGED = ("check-week", "fsrs", "check-month", "audit")  # run stops here: a skill, and the user, decide
STEPS = {  # name -> (what it is, the command that runs it on its own)
    "stats-week": ("The last 7 days against the 7 before", "/bim-stats week"),
    "check-week": ("New problems on the cards reviewed or added this week", f'/bim-check "{WEEK_QUERY}"'),
    "anchor-lapsed": ("The anchors at risk", "/bim-anchor lapsed"),
    "stats-month": ("The last 30 days against the 30 before", "/bim-stats month"),
    "preset": ("The Default preset against its backup", "/bim-preset diff"),
    "fsrs": ("FSRS: retention, workload, the optimizer as a dry run", "/bim-fsrs optimize"),
    "coverage": ("Coverage of the topics studied this month", "/bim-coverage <topic>"),
    "lint": ("Card tags against the taxonomies", "python3 scripts/lint_taxonomy.py --anki"),
    "check-month": ("Duplicates among the cards added this month", f'/bim-check "{MONTH_QUERY}"'),
    "note-type": ("The card templates against the repo", "/bim-note-type diff"),
    "retire": ("Topics untouched for 30 days", "/bim-retire <topic>"),
    "audit": ("The audit of the anchor set", "/bim-anchor audit"),
    "handoff": ("Today's fix budget and the oldest queued notes", "/bim-fix"),
}

# The month's health score: the weight of each part, 100 in all. A part that can't be judged (its step didn't
# run, the sample is too small, there is nothing to compare with) is left out and the rest is scaled to 100.
WEIGHTS = (("retention", 25), ("workload", 10), ("consistency", 15), ("queue", 15), ("leeches", 5), ("rules", 10),
           ("tags", 5), ("anchors", 10), ("preset", 3), ("note-types", 2))
MIN_GRADED = 30        # fewer graded answers than this say nothing about retention
MIN_JUDGED_WEIGHT = 50  # below this, too little ran to give a score


class Unreachable(Exception):
    """Anki doesn't answer: the run stops and is picked up again later."""


class StepError(Exception):
    """One step failed: it goes into the report and the run goes on."""


# --- small helpers ----------------------------------------------------------------------------------

def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def sh(key: str, args: list, work: Path, name: str) -> tuple[int, str]:
    """Run one of the other scripts; keep everything it printed in <work>/<name>.txt."""
    try:
        proc = subprocess.run([sys.executable, str(SCRIPTS[key]), *map(str, args)], cwd=REPO, capture_output=True,
                              text=True, timeout=900)
    except subprocess.TimeoutExpired:
        raise StepError(f"{SCRIPTS[key].name} didn't finish in 15 minutes") from None
    text = proc.stdout + (proc.stderr if proc.stderr.strip() else "")
    (work / f"{name}.txt").write_text(text, encoding="utf-8")
    if proc.returncode == 2 and "reach Anki" in proc.stderr:
        raise Unreachable(proc.stderr.strip().splitlines()[-1])
    return proc.returncode, text


def shown_path(path: Path) -> str:
    """A path as the user reads it: from the repo root when it is inside the repo."""
    try:
        return str(path.resolve().relative_to(REPO))
    except ValueError:
        return str(path)


def last_line(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return lines[-1] if lines else "no output"


def head(text: str, limit: int) -> str:
    lines = text.rstrip().splitlines()
    if len(lines) <= limit:
        return "\n".join(lines)
    return "\n".join(lines[:limit]) + f"\n… {len(lines) - limit} more line(s)"


def find_all(query: str) -> list[int]:
    ids, offset = [], 0
    while True:
        page = call("find_notes", {"query": query, "limit": 500, "offset": offset})
        ids += page["noteIds"]
        if not page.get("hasMore"):
            return ids
        offset += 500


def anki_today() -> str | None:
    """The Anki day that is running now (YYYY-MM-DD), by the rollover hour of the newest bim-stats snapshot."""
    for path in sorted(STATS_DIR.glob("*.json"), reverse=True):
        try:
            rollover = int(load_json(path)["rollover_hour"])
        except (OSError, ValueError, KeyError, TypeError):
            continue
        return date.fromtimestamp(next_day_start(rollover) - DAY).isoformat()
    return None


# --- the state --------------------------------------------------------------------------------------

def state_path(out: Path, day: str, mode: str) -> Path:
    return out / f"{day}-{mode}.json"


def reports(out: Path) -> list[dict]:
    """Every routine report in the folder, oldest first."""
    found = []
    for path in sorted(out.glob("*.json")):
        match = re.fullmatch(r"(\d{4}-\d{2}-\d{2})-(week|month)", path.stem)
        if not match:
            continue
        try:
            data = load_json(path)
        except (OSError, ValueError):
            continue
        if isinstance(data, dict) and data.get("date") == match.group(1):
            found.append(data)
    return sorted(found, key=lambda r: (r["date"], r["mode"] == "month"))


def new_state(out: Path, day: str, mode: str) -> dict:
    state = {"_about": "bim-routine report: the steps of one run, with their numbers. IDs and numbers, no card "
                       "text. Written by anki_routine.py; not committed.",
             "mode": mode, "date": day, "started": now_iso(), "finished": None, "steps": {}, "settled": [],
             "text": {}}
    week = state_path(out, day, "week")
    if mode == "month" and week.exists():  # a week run of the same day: its steps are this run's first steps
        earlier = load_json(week)
        for name in WEEK:
            step = earlier.get("steps", {}).get(name)
            if name != "handoff" and step and step["status"] in ("done", "skipped"):
                state["steps"][name] = {**step, "from": week.name}
        state["settled"] = list(earlier.get("settled", []))
    return state


def open_state(out: Path, mode: str, day: str | None, create: bool) -> dict | None:
    if day is None:
        return None
    path = state_path(out, day, mode)
    if path.exists():
        return load_json(path)
    return new_state(out, day, mode) if create else None


def set_step(state: dict, name: str, status: str, result: dict | None = None, reason: str | None = None) -> None:
    step = state["steps"].setdefault(name, {})
    step.update({"status": status, "at": now_iso()})
    step.pop("from", None)
    if result is not None:
        step["result"] = result
    if reason:
        step["reason"] = reason
    elif status in ("done", "waiting"):
        step.pop("reason", None)


def status_of(state: dict, name: str) -> str:
    return state["steps"].get(name, {}).get("status", "not run")


def result_of(state: dict, name: str) -> dict:
    return state["steps"].get(name, {}).get("result") or {}


# --- settled findings -------------------------------------------------------------------------------

def finding_key(check: str, hit: dict) -> str:
    ids = {hit["noteId"]}
    other = hit.get("other")
    ids.update(other if isinstance(other, list) else [other] if other else [])
    return check + ":" + ":".join(str(i) for i in sorted(ids))


def normal_key(key: str) -> str:
    check, _, rest = key.partition(":")
    try:
        ids = sorted({int(i) for i in rest.split(":") if i})
    except ValueError:
        ids = []
    if not check or not ids:
        raise SystemExit(f"error: {key!r} is not a finding: write it as <check>:<note ID>[:<the other note ID>]")
    return check + ":" + ":".join(map(str, ids))


def signatures(doc: dict) -> dict[str, tuple[str, str]]:
    """finding key -> (severity, a hash of what the script said about it). The hash changes when a card does."""
    groups: dict[str, tuple[str, list[str]]] = {}
    for check, c in doc["checks"].items():
        for hit in c["notes"]:
            groups.setdefault(finding_key(check, hit), (c["severity"], []))[1].append(hit.get("detail", ""))
    return {key: (sev, hashlib.sha1("\n".join(sorted(details)).encode()).hexdigest()[:12])
            for key, (sev, details) in groups.items()}


def all_settled(out: Path, state: dict) -> set[tuple[str, str]]:
    pairs = {(s["key"], s["sig"]) for s in state.get("settled", [])}
    for report in reports(out):
        pairs |= {(s["key"], s["sig"]) for s in report.get("settled", [])}
    return pairs


# --- the steps --------------------------------------------------------------------------------------

def step_stats(days: int, work: Path, name: str) -> tuple[dict, str]:
    out = work / f"{name}.json"
    rc, text = sh("stats", ["--days", days, "--json", out], work, name)
    if rc:
        raise StepError(last_line(text))
    j = load_json(out)
    keep = ("answers", "filtered", "time_s", "graded", "retention", "lapses", "started", "added", "days_studied")
    window = j["windows"][str(days)]
    topics = {}
    for root, g in j["by_topic"].items():
        cur, prev = g["windows"][str(days)]["current"], g["windows"][str(days)]["previous"]
        topics[root] = {"active": g["cards"]["active"], "total": g["cards"]["total"], "answers": cur["answers"],
                        "graded": cur["graded"], "retention": cur["retention"], "lapses": cur["lapses"],
                        "added": cur["added"], "prev_answers": prev["answers"], "prev_added": prev["added"]}
    result = {"days": days, "date": j["date"], "desired_retention": j.get("desired_retention"),
              "current": {k: window["current"].get(k) for k in keep},
              "previous": {k: window["previous"].get(k) for k in keep},
              "cards": j["cards"], "leeches": j["leeches"],
              "meta": {"collection": j["meta"]["collection"], "scope": j["meta"]["scope"],
                       "tags": {tag: n["collection"] for tag, n in j["meta"]["tags"].items()}},
              "topics": topics}
    return result, text.rstrip()


def step_check(name: str, query: str, pairs_only: bool, work: Path, settled: set) -> tuple[dict, str]:
    full = work / f"{name}.full.json"
    rc, text = sh("health", ["--query", query, "--json", full], work, name)
    if rc:
        raise StepError(last_line(text))
    doc = load_json(full)
    sigs = signatures(doc)
    flagged = {h["noteId"] for c in doc["checks"].values() if c["severity"] in ("error", "warn") for h in c["notes"]}
    tag_ids = sorted({h["noteId"] for check in TAG_CHECKS for h in doc["checks"].get(check, {}).get("notes", [])})
    left_out, others, kept = 0, 0, {}
    for check, c in doc["checks"].items():
        if pairs_only and check not in PAIR_CHECKS:
            others += len(c["notes"])
            continue
        hits = []
        for hit in c["notes"]:
            key = finding_key(check, hit)
            if (key, sigs[key][1]) in settled:
                left_out += 1
            else:
                hits.append(hit)
        if hits:
            kept[check] = {**c, "notes": hits}
    save_json(work / f"{name}.json", {**doc, "checks": kept})  # anki_health.py's own shape, for bim-check to read

    order = {"error": 0, "warn": 1, "info": 2}
    lines = [f"{doc['notes']} notes in: {query}, each compared with {doc['pool']}"]
    for check, c in sorted(kept.items(), key=lambda kv: (order[kv[1]["severity"]], kv[0])):
        lines.append(f"\n{c['severity'].upper():5}  {check}: {len(c['notes'])} note(s), {c['description']}")
        lines += [f"       {h['noteId']}  {h['front']}  [{h.get('detail', '')}]" for h in c["notes"][:5]]
        if len(c["notes"]) > 5:
            lines.append(f"       … {len(c['notes']) - 5} more")
    if not kept:
        lines.append("\nNothing to judge in this scope.")
    if left_out:
        lines.append(f"\nLeft out: {left_out} finding(s) settled in an earlier run, on cards that haven't changed.")
    if others:
        lines.append(f"Not part of this step: {others} finding(s) of the other checks. They are the weekly "
                     f"check's: /bim-check \"{query}\"")
    lines.append(f"\nJSON for bim-check: {work / f'{name}.json'}")
    result = {"query": query, "notes": doc["notes"], "pool": doc["pool"],
              "found": {check: len(c["notes"]) for check, c in doc["checks"].items()},
              "flagged_notes": len(flagged), "to_judge": {check: len(c["notes"]) for check, c in kept.items()},
              "settled_left_out": left_out, "tag_ids": tag_ids}
    return result, "\n".join(lines)


def step_anchor(work: Path) -> tuple[dict, str]:
    out = work / "anchor-lapsed.json"
    rc, text = sh("anchor", ["lapsed", "--json", out], work, "anchor-lapsed")
    if rc:
        raise StepError(last_line(text))
    j = load_json(out)
    s = j["summary"]
    result = {"notes": j["notes"], "cards": j["cards"], "days": j["days"], "states": s["states"],
              **{k: s[k] for k in ("at_risk", "lapsed", "not_recovered", "repeat", "recall_falling")},
              "lists": {k: v[:10] for k, v in j["lists"].items()}}
    shown = [line for line in text.splitlines() if line.strip() and not line.startswith(" ")
             and not line.startswith("JSON:")]
    return result, "\n".join(shown) + f"\nEvery row: {work / 'anchor-lapsed.txt'}"


def step_preset(work: Path) -> tuple[dict, str]:
    rc, text = sh("preset", ["diff"], work, "preset")
    if rc:
        raise StepError(last_line(text))
    differ = re.search(r"(\d+) setting\(s\) differ", text)
    result = {"in_sync": "No differences" in text, "differ": int(differ.group(1)) if differ else 0}
    return result, head(text, 30)


def step_fsrs(work: Path) -> tuple[dict, str]:
    check_json, opt_json = work / "fsrs-check.json", work / "fsrs-optimize.json"
    rc, text = sh("fsrs", ["--json", check_json, "check"], work, "fsrs-check")
    if rc:
        raise StepError(last_line(text))
    j = load_json(check_json)
    result = {"desired_retention": j["fsrs"].get("desired_retention"),
              "retention_30": j["retention"]["30"]["current"], "retention_30_before": j["retention"]["30"]["previous"],
              "load_30": j["load"]["30"], "due": j["due"], "leeches": j["leeches"], "flags": j["flags"],
              "optimizer": None}
    rc, opt_text = sh("fsrs", ["--json", opt_json, "optimize"], work, "fsrs-optimize")
    if rc:
        result["optimizer_error"] = last_line(opt_text)
        opt_text = f"The optimizer's dry run failed: {result['optimizer_error']}"
    else:
        o = load_json(opt_json)
        fit = o["fits"][0] if o.get("fits") else {}
        result["optimizer"] = {"items": fit.get("items"), "already_optimal": fit.get("same"),
                               "rmse_current": (fit.get("current_fit") or {}).get("rmse"),
                               "rmse_optimized": (fit.get("optimized_fit") or {}).get("rmse"),
                               "backup_differences": len((o.get("backup") or {}).get("differences") or [])}
    return result, text.rstrip() + "\n\n" + opt_text.rstrip()


def active_topics(month: dict) -> list[str]:
    """The roots with reviews or new cards in the last 30 days, the most reviewed first."""
    rows = [(root, t) for root, t in month["topics"].items()
            if root.startswith("topic::") and (t["answers"] or t["added"])]
    return [root for root, t in sorted(rows, key=lambda r: (-r[1]["answers"], -r[1]["added"], r[0]))]


def step_coverage(state: dict, work: Path) -> tuple[dict, str]:
    month = result_of(state, "stats-month")
    if not month:
        raise StepError("needs the numbers of stats-month, which didn't run")
    roots = active_topics(month)
    result, lines = {"active": roots, "topics": {}}, []
    for root in roots[:COVERAGE_TOPICS]:
        short = root.split("::", 1)[1]
        out = work / f"coverage-{short}.json"
        rc, text = sh("coverage", [short, "--json", out], work, f"coverage-{short}")
        if rc:
            result["topics"][root] = {"error": last_line(text)}
            lines.append(f"{root}: {last_line(text)}")
            continue
        j = load_json(out)
        gaps, upkeep = j["gaps"], j["upkeep"]
        flagged = [{"area": a["area"], "flags": flags} for a in j["areas"]
                   if (flags := [f for f in a.get("flags", []) if f != "untouched"])]
        topic = {"file": j["file"], "cards": j["cards"], "map": j["map"], "lint_errors": j.get("lint_errors", 0),
                 "gaps": {k: len(v) for k, v in gaps.items()},
                 "top_empty": [{"tag": g["top"], "tags": len(g["tags"]), "around": g["around"]}
                               for g in gaps["empty"][:3]],
                 "top_bloom": [{"tag": g["tag"], "kind": g["kind"], "cards": g["cards"]["cards"]}
                               for g in gaps["bloom"][:3]],
                 "area_flags": flagged, "upkeep": {k: len(v) for k, v in upkeep.items()}}
        result["topics"][root] = topic
        c, m = j["cards"], j["map"]
        lines.append(f"{root} ({j['file']}): {c['cards']} cards ({c['active']} active) on {m['with_cards']} of "
                     f"{m['tags']} tags; empty {m['empty']}, thin {m['thin']}, overloaded {m['overloaded']}")
        lines.append(f"  bloom: remember {c['remember']}, understand {c['understand']}, apply {c['apply']}, "
                     f"analyze {c['analyze']}, evaluate {c['evaluate']}")
        for g in topic["top_empty"]:
            more = f" (+{g['tags'] - 1} beside it)" if g["tags"] > 1 else ""
            lines.append(f"  gap, no cards: {g['tag']}{more}  [{g['around']} cards around]")
        for g in topic["top_bloom"]:
            lines.append(f"  gap, bloom: {g['tag']}  [{g['cards']} cards, {g['kind']}]")
        for a in flagged[:3]:
            lines.append(f"  area {a['area']}: {', '.join(a['flags'])}")
        if gaps.get("untouched"):
            lines.append(f"  {len(gaps['untouched'])} area(s) of the map have no cards yet")
        lines.append(f"  map upkeep: {topic['upkeep'].get('overloaded', 0)} overloaded tag(s), "
                     f"{topic['upkeep'].get('branch_tags', 0)} branch tag(s) with cards, "
                     f"{topic['upkeep'].get('outside_map', 0)} card tag(s) the file doesn't define")
        lines.append(f"  the full read: /bim-coverage {short}   ({work / f'coverage-{short}.txt'})")
    if not roots:
        lines.append("No topic had a review or a new card in the last 30 days.")
    rest = [r.split("::", 1)[1] for r in roots[COVERAGE_TOPICS:]]
    if rest:
        lines.append("Also studied this month, not read here: " + ", ".join(f"/bim-coverage {r}" for r in rest))
    lines.append("The gaps are the script's ranking, not yet judged against the map.")
    return result, "\n".join(lines)


def step_lint(work: Path) -> tuple[dict, str]:
    rc, text = sh("lint", ["--anki"], work, "lint")
    if rc not in (0, 1):
        raise StepError(last_line(text))
    lines = [line.rstrip() for line in text.splitlines() if line.strip()]
    result = {"passed": rc == 0, "drift": sum("doesn't define" in line for line in lines),
              "warnings": sum(line.lstrip().startswith("warn") for line in lines),
              "summary": last_line(text).split(". Run with")[0]}
    return result, head("\n".join(lines), 30)


def step_note_type(work: Path) -> tuple[dict, str]:
    rc, text = sh("note-type", ["diff"], work, "note-type")
    if rc:
        raise StepError(last_line(text))
    blocked = sum("can't push" in line for line in text.splitlines())
    result = {"in_sync": "No differences" in text, "blocked": blocked}
    return result, head(text, 40) + (f"\nEvery line: {work / 'note-type.txt'}" if len(text.splitlines()) > 40 else "")


def step_retire(state: dict) -> tuple[dict, str]:
    month = result_of(state, "stats-month")
    if not month:
        raise StepError("needs the numbers of stats-month, which didn't run")
    rows = []
    for root, t in month["topics"].items():
        if not root.startswith("topic::") or not t["total"] or t["answers"] or t["added"]:
            continue
        rows.append({"root": root, "cards": t["total"], "active": t["active"],
                     "state": "dormant" if not t["active"] else "idle",
                     "days": 60 if not (t["prev_answers"] or t["prev_added"]) else 30})
    rows.sort(key=lambda r: (-r["cards"], r["root"]))
    cards = month["cards"]
    result = {"roots": sum(r.startswith("topic::") for r in month["topics"]), "candidates": rows,
              "cards": sum(r["cards"] for r in rows),
              "suspended_share": round(cards["suspended"] / cards["total"], 3) if cards["total"] else 0}
    lines = [f"{len(rows)} of {result['roots']} topics had no review and no new card in the last 30 days "
             f"({result['cards']} cards)."]
    if rows:
        lines.append(f"  {'topic':<26}{'cards':>6}  {'active':>6}  {'state':<8}untouched")
        lines += [f"  {r['root']:<26}{r['cards']:>6}  {r['active']:>6}  {r['state']:<8}{r['days']}+ days"
                  for r in rows[:RETIRE_ROWS]]
        if len(rows) > RETIRE_ROWS:
            lines.append(f"  … {len(rows) - RETIRE_ROWS} more, smaller")
        lines.append("  dormant: every card is suspended (/bim-revive <topic> brings one back, a batch a day). "
                     "idle: cards are in review, none came up.")
    if result["suspended_share"] > 0.5:
        lines.append(f"{result['suspended_share']:.0%} of default is suspended: most of this list is cards that "
                     "are parked, not knowledge that is out of date.")
    lines.append("Untouched is not out of date. /bim-retire <topic> only where a version, an edition, or a tool "
                 "was replaced.")
    return result, "\n".join(lines)


def step_handoff(state: dict, work: Path) -> tuple[dict, str]:
    rc, text = sh("budget", ["--json"], work, "budget")
    if rc:
        raise StepError(last_line(text))
    budget = json.JSONDecoder().raw_decode(text, text.index("{"))[0]
    try:
        queue = sorted(find_all(QUEUE_QUERY))  # a note's ID is the moment it was created: oldest first
    except OSError as exc:
        raise Unreachable(f"Can't reach Anki ({exc}). {unreachable('run the routine')}") from None
    except RuntimeError as exc:
        raise StepError(f"Anki reported an error: {exc}") from None
    result = {"budget": budget, "queue": len(queue), "oldest": queue[:min(max(budget["budget"], 3), 10)]}
    lines = [f"Reset budget today: {budget['budget']}"] + [f"  - {r}" for r in budget["reasons"]]
    lines.append(f"{len(queue)} notes of default are in the meta:: queue (delete candidates apart).")
    return result, "\n".join(lines)


WAITING = {
    "check-week": "Do this step with the bim-check skill (Skill tool, args: the search above). Its step 2 is done: "
                  "the JSON above is its script's output, less the findings settled before. Go on from its step 3.",
    "check-month": "Do this step with the bim-check skill, as for check-week: the pair findings only, from the "
                   "JSON above.",
    "fsrs": "Do this step with the bim-fsrs skill (Skill tool, args: optimize). Both of its scripts have run: "
            "the output above is theirs. Go on from 'How to read the output', to its one proposal.",
    "audit": "Do this step with the bim-anchor skill (Skill tool, args: audit). It runs its own script, which "
             "also saves the day's anchor snapshot.",
}


def run_step(name: str, state: dict, work: Path, out: Path) -> tuple[dict, str]:
    if name == "stats-week":
        return step_stats(7, work, name)
    if name == "stats-month":
        return step_stats(30, work, name)
    if name == "check-week":
        return step_check(name, WEEK_QUERY, False, work, all_settled(out, state))
    if name == "check-month":
        return step_check(name, MONTH_QUERY, True, work, all_settled(out, state))
    if name == "anchor-lapsed":
        return step_anchor(work)
    if name == "preset":
        return step_preset(work)
    if name == "fsrs":
        return step_fsrs(work)
    if name == "coverage":
        return step_coverage(state, work)
    if name == "lint":
        return step_lint(work)
    if name == "note-type":
        return step_note_type(work)
    if name == "retire":
        return step_retire(state)
    if name == "audit":
        return {}, "Nothing to run here."
    return step_handoff(state, work)


# --- run --------------------------------------------------------------------------------------------

def cmd_run(args) -> int:
    out, work, mode = args.out, args.work, args.mode
    work.mkdir(parents=True, exist_ok=True)
    order = WEEK if mode == "week" else MONTH
    for name in args.skip + args.redo:
        if name not in order:
            raise SystemExit(f"error: {name!r} is not a step of {mode}: {', '.join(order)}")

    def save(st: dict) -> None:
        save_json(state_path(out, st["date"], mode), st)

    state = open_state(out, mode, anki_today(), create=True)
    if state is None:  # no bim-stats snapshot yet says when the Anki day ends: the first step writes one
        try:
            result, shown = step_stats(7, work, "stats-week")
        except Unreachable as exc:
            print(exc, file=sys.stderr)
            return 2
        except StepError as exc:
            print(f"The routine can't start: {exc}", file=sys.stderr)
            return 1
        state = open_state(out, mode, result["date"], create=True)
        if status_of(state, "stats-week") != "done":
            set_step(state, "stats-week", "done", result)
        save(state)

    path = state_path(out, state["date"], mode)
    print(f"bim-routine {mode}: the Anki day {state['date']}."
          + (f" Picking up {shown_path(path)}" if path.exists() and state["steps"] else ""))
    if state.get("finished"):
        print(f"This run was closed at {state['finished']}; steps that are still open run now.")
    for name in args.redo:
        state["steps"].pop(name, None)
    for name in args.skip:  # written down now, so a skip holds when the run stops before it reaches the step
        if status_of(state, name) != "done":
            set_step(state, name, "skipped", reason=args.reason or "skipped by you")
    if args.redo or args.skip:
        save(state)

    total = len(order)
    for i, name in enumerate(order, 1):
        title, command = STEPS[name]
        label = f"== {i}/{total} {name} · {title}"
        status = status_of(state, name)
        if status in ("done", "skipped"):
            step = state["steps"][name]
            src = f", from {step['from']}" if step.get("from") else ""
            own = f". On its own: {command}" if status == "skipped" else ""
            print(f"{label}\n   {status} at {step['at'][11:16]}{src}: not run again{own}")
            continue
        text_file = work / f"{name}.shown.txt"
        if status == "waiting" and text_file.exists():
            print(f"{label}\n{text_file.read_text(encoding='utf-8')}")
        else:
            try:
                result, shown = run_step(name, state, work, out)
            except Unreachable as exc:
                print(f"{label}\n   FAILED: {exc}", file=sys.stderr)
                if not state["steps"] and not path.exists():  # nothing ran: there is no run to pick up
                    print("The routine didn't start, and wrote nothing.", file=sys.stderr)
                    return 2
                set_step(state, name, "failed", reason=str(exc))
                save(state)
                print("The run stops here. Its state is saved: run the same command again once Anki answers.",
                      file=sys.stderr)
                return 2
            except StepError as exc:
                set_step(state, name, "failed", reason=str(exc))
                save(state)
                print(f"{label}\n   FAILED: {exc}\n   The run goes on. This step on its own: {command}")
                continue
            text_file.write_text(shown, encoding="utf-8")
            set_step(state, name, "waiting" if name in JUDGED else "done", result)
            save(state)
            print(f"{label}\n{shown}")
        if name in JUDGED:
            print(f"\nWAITING at {name}: {WAITING[name]}")
            print(f"Then write its outcome down and run this command again:\n"
                  f"  anki_routine.py record {mode} {name} --work {work} --status done|skipped …")
            return 0
        print()

    open_steps = [n for n in order if status_of(state, n) not in ("done", "skipped")]
    if open_steps:
        print(f"Steps that didn't finish: {', '.join(open_steps)}. They are in the report as they stand.")
    print(f"Every step is accounted for. Next: anki_routine.py report {mode} --work {work}")
    return 0


# --- record -----------------------------------------------------------------------------------------

def cmd_record(args) -> int:
    out, mode, name = args.out, args.mode, args.step
    order = WEEK if mode == "week" else MONTH
    if name not in order:
        raise SystemExit(f"error: {name!r} is not a step of {mode}: {', '.join(order)}")
    state = open_state(out, mode, args.date or anki_today() or date.today().isoformat(), create=False)
    if state is None:
        raise SystemExit(f"error: no {mode} run of today in {out}: run `anki_routine.py run {mode}` first")
    if name not in JUDGED and args.status != "skipped":
        raise SystemExit(f"error: {name} is run by `run`; only `--status skipped` can be recorded for it")

    settled = []
    if args.fine or args.tagged:
        full = args.work / f"{name}.full.json" if args.work else None
        if not full or not full.exists():
            raise SystemExit(f"error: --fine and --tagged need --work with {name}.full.json, this run's findings")
        sigs = signatures(load_json(full))
        for how, keys in (("fine", args.fine), ("tagged", args.tagged)):
            for raw in keys:
                key = normal_key(raw)
                if key not in sigs:
                    raise SystemExit(f"error: {key} is not among this run's findings in {full.name}")
                if sigs[key][0] != "info":
                    raise SystemExit(f"error: {key} is a rule finding ({sigs[key][0]}): it can't be settled, "
                                     "only fixed")
                settled.append({"key": key, "sig": sigs[key][1], "as": how, "date": state["date"]})

    applied = []
    for item in args.applied:
        nid, sep, what = item.partition("=")
        if not sep or not nid.strip().isdigit() or not what.strip():
            raise SystemExit(f"error: {item!r}: write an applied change as <note ID>=<what changed>")
        applied.append({"nid": int(nid), "what": what.strip()})

    outcome = {"proposed": args.proposed, "applied": applied, "left": args.left, "note": args.note,
               "fine": sum(s["as"] == "fine" for s in settled), "tagged": sum(s["as"] == "tagged" for s in settled)}
    step = state["steps"].setdefault(name, {})
    reason = args.reason or ("skipped by you" if args.status == "skipped" else None)
    set_step(state, name, args.status, reason=reason)
    step["outcome"] = outcome
    known = {(s["key"], s["sig"]) for s in state["settled"]}
    state["settled"] += [s for s in settled if (s["key"], s["sig"]) not in known]
    save_json(state_path(out, state["date"], mode), state)
    print(f"{name}: {args.status}" + (f" ({reason})" if reason else "")
          + f". {len(applied)} note(s) changed, {len(settled)} finding(s) settled.")
    print(f"Next: anki_routine.py run {mode}" + (f" --work {args.work}" if args.work else ""))
    return 0


# --- carry-over and the score -----------------------------------------------------------------------

def fixes_since(day: str) -> int:
    """The undo-log entries of bim-fix, bim-review, and bim-write from that day on
    (<note ID>-<YYYYMMDD>-<HHMMSS>.json)."""
    stamp = day.replace("-", "")
    return sum(1 for p in GROOM_LOG.glob("*.json") if (m := re.search(r"-(\d{8})-\d{6}$", p.stem))
               and m.group(1) >= stamp)


def notes_changed(report: dict) -> int:
    return sum(len((s.get("outcome") or {}).get("applied") or []) for s in report.get("steps", {}).values())


def carry_over(state: dict, earlier: list[dict]) -> dict | None:
    if not earlier:
        return None
    prev = earlier[-1]
    order = WEEK if prev["mode"] == "week" else MONTH
    then, now = result_of(prev, "stats-week"), result_of(state, "stats-week")
    carry = {"date": prev["date"], "mode": prev["mode"], "finished": bool(prev.get("finished")),
             "changed_then": notes_changed(prev), "fixes_since": fixes_since(prev["date"]),
             "open_steps": [{"step": n, "status": status_of(prev, n),
                             "reason": prev["steps"].get(n, {}).get("reason"), "command": STEPS[n][1]}
                            for n in order if status_of(prev, n) != "done"],
             "next_then": (prev.get("text") or {}).get("next") or [],
             "left_then": {n: s["outcome"]["left"] for n, s in prev.get("steps", {}).items()
                           if (s.get("outcome") or {}).get("left")}}
    if then and now:
        a, b = then["meta"]["collection"], now["meta"]["collection"]
        delta = b["to_fix"] - a["to_fix"]
        carry["queue"] = {"then": a["to_fix"], "now": b["to_fix"], "delta": delta,
                          "verdict": "shrank" if delta < 0 else "held steady" if delta == 0 else "grew"}
        carry["delete_candidates"] = {"then": a["delete_candidates"], "now": b["delete_candidates"]}
        carry["leeches"] = {"then": then["leeches"], "now": now["leeches"]}
    return carry


def baseline(state: dict, earlier: list[dict]) -> dict | None:
    """The newest earlier report that is at least BASELINE_DAYS old and holds the week's numbers."""
    limit = (date.fromisoformat(state["date"]) - timedelta(days=BASELINE_DAYS)).isoformat()
    old = [r for r in earlier if r["date"] <= limit and result_of(r, "stats-week")]
    return old[-1] if old else None


def health_score(state: dict, earlier: list[dict]) -> dict:
    """The month's health score. Pure arithmetic on the numbers the steps recorded: the same state gives the
    same score."""
    week, month = result_of(state, "stats-week"), result_of(state, "stats-month")
    fsrs, check = result_of(state, "fsrs"), result_of(state, "check-month")
    anchor, lint = result_of(state, "anchor-lapsed"), result_of(state, "lint")
    preset, types = result_of(state, "preset"), result_of(state, "note-type")
    base = baseline(state, earlier)
    parts: dict[str, tuple[float | None, str]] = {}

    r = fsrs.get("retention_30")
    desired = fsrs.get("desired_retention")
    if not r or not desired:
        parts["retention"] = (None, "the FSRS check didn't run")
    elif r["graded"] < MIN_GRADED:
        parts["retention"] = (None, f"{r['graded']} graded answers in 30 days: too few to judge")
    else:
        shown = f"{r['retention']:.1%} ({r['passed']}/{r['graded']}) against the desired {desired:.0%}: {r['verdict']}"
        value = max(0.0, 1 - (desired - r["retention"]) / 0.10) if r["verdict"].startswith("below") else 1.0
        parts["retention"] = (value, shown + "; full marks unless below, then 10 points of retention to zero")

    load = fsrs.get("load_30")
    if not load or not load["previous"]["scheduled_per_day"]:
        parts["workload"] = (None, "no scheduled reviews in the 30 days before to compare with")
    else:
        cur, prev = load["current"]["scheduled_per_day"], load["previous"]["scheduled_per_day"]
        growth = cur / prev - 1
        value = 1.0 if growth <= 0.25 else 0.0 if growth >= 1 else 1 - (growth - 0.25) / 0.75
        parts["workload"] = (value, f"{cur} scheduled answers a day, {growth:+.0%} on the 30 days before; "
                                    "full marks up to +25%, zero from +100%")

    if not month:
        parts["consistency"] = (None, "the month's stats didn't run")
    else:
        days = month["current"]["days_studied"]
        parts["consistency"] = (days / 30, f"studied on {days} of 30 days; the share of days")

    if not base or not week:
        why = "the week's stats didn't run" if not week else f"no report {BASELINE_DAYS}+ days old to compare with"
        parts["queue"] = parts["leeches"] = (None, why)
    else:
        then, now = result_of(base, "stats-week"), week
        a, b = then["meta"]["collection"]["to_fix"], now["meta"]["collection"]["to_fix"]
        growth = (b - a) / max(a, 1)
        parts["queue"] = (1.0 if growth <= 0 else max(0.0, 1 - growth / 0.25),
                          f"{b} notes to fix, {b - a:+d} since {base['date']}; full marks when it shrinks or "
                          "holds, zero from +25%")
        parts["leeches"] = (1.0 if now["leeches"] <= then["leeches"] else 0.0,
                            f"{now['leeches']} leeches, {now['leeches'] - then['leeches']:+d} since {base['date']}; "
                            "all or nothing: not more than then")

    if not check or not check.get("notes"):
        parts["rules"] = (None, "the month's check didn't run, or no card was added")
    else:
        share = check["flagged_notes"] / check["notes"]
        parts["rules"] = (max(0.0, 1 - share / 0.10),
                          f"{check['flagged_notes']} of {check['notes']} notes added in 30 days break a system or "
                          "a card rule; zero from 10%")

    parts["tags"] = (None, "the linter didn't run") if not lint else \
        (1.0 if lint["passed"] else 0.0, f"lint_taxonomy.py --anki: {lint['summary']}")
    if not anchor or not anchor.get("cards"):
        parts["anchors"] = (None, "the anchor check didn't run, or there are no anchors")
    else:
        parts["anchors"] = (1 - anchor["at_risk"] / anchor["cards"],
                            f"{anchor['at_risk']} of {anchor['cards']} anchor cards at risk; the share that isn't")
    parts["preset"] = (None, "the preset diff didn't run") if not preset else \
        (1.0 if preset["in_sync"] else 0.0, "the Default preset matches its backup" if preset["in_sync"]
         else f"{preset['differ']} setting(s) differ from the backup")
    parts["note-types"] = (None, "the template diff didn't run") if not types else \
        (1.0 if types["in_sync"] else 0.0, "the card templates match the repo" if types["in_sync"]
         else "the card templates differ from the repo")

    rows, got, judged = [], 0.0, 0
    for name, weight in WEIGHTS:
        value, detail = parts[name]
        points = None if value is None else round(weight * value, 1)
        if value is not None:
            got += weight * value
            judged += weight
        rows.append({"part": name, "weight": weight, "value": None if value is None else round(value, 3),
                     "points": points, "detail": detail})
    total = round(100 * got / judged) if judged >= MIN_JUDGED_WEIGHT else None
    return {"score": total, "judged_weight": judged, "parts": rows}


# --- the report -------------------------------------------------------------------------------------

def dur(seconds: int | None) -> str:
    hours, minutes = divmod(round((seconds or 0) / 60), 60)
    return f"{hours}h {minutes:02d}m" if hours else f"{minutes}m"


def ret(m: dict) -> str:
    return f"{m['retention']:.1%} ({m['graded']} graded)" if m.get("graded") else "–"


def fronts(work: Path | None) -> dict[int, str]:
    """note ID -> the start of its Front, from the files this run's scripts wrote. For the readable report only."""
    found: dict[int, str] = {}
    if not work:
        return found
    for name in ("check-week.full.json", "check-month.full.json"):
        try:
            for c in load_json(work / name)["checks"].values():
                found.update({h["noteId"]: h["front"] for h in c["notes"]})
        except (OSError, ValueError, KeyError):
            pass
    for name in ("anchor-lapsed.json", "anchor.json", "anchor-audit.json"):
        try:
            found.update({row["nid"]: row["front"] for row in load_json(work / name)["rows"]})
        except (OSError, ValueError, KeyError):
            pass
    return found


def cell(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def table(headers: list[str], rows: list[list]) -> list[str]:
    rows = [[cell(c) for c in row] for row in rows]
    widths = [max(len(h), *(len(r[i]) for r in rows)) for i, h in enumerate(headers)]
    lines = ["| " + " | ".join(h.ljust(w) for h, w in zip(headers, widths)) + " |",
             "|" + "|".join("-" * (w + 2) for w in widths) + "|"]
    return lines + ["| " + " | ".join(c.ljust(w) for c, w in zip(row, widths)) + " |" for row in rows]


def step_line(state: dict, name: str) -> str:
    """One line on what a step found, from its recorded numbers."""
    r, status = result_of(state, name), status_of(state, name)
    step = state["steps"].get(name, {})
    outcome = step.get("outcome") or {}
    if status in ("failed", "skipped", "not run") and not (r and name in JUDGED):
        return step.get("reason") or ""
    tail = ""
    if name in JUDGED:
        if status == "waiting":
            tail = " Waiting for you: nothing was proposed or applied."
        elif status == "skipped":
            proposed = f"{outcome['proposed']} proposed, " if outcome.get("proposed") is not None else ""
            tail = f" {proposed}{step.get('reason') or 'skipped'}: nothing was applied."
        elif outcome and name == "fsrs":
            tail = f" {outcome['note']}" if outcome.get("note") else ""
        elif outcome:
            bits = [f"{len(outcome['applied'])} note(s) changed"]
            if outcome.get("proposed") is not None:
                bits.insert(0, f"{outcome['proposed']} proposed")
            if outcome.get("fine"):
                bits.append(f"{outcome['fine']} judged fine")
            if outcome.get("left"):
                bits.append(f"{outcome['left']} left for the next run")
            tail = " " + ", ".join(bits) + "." + (f" {outcome['note']}" if outcome.get("note") else "")
    if name in ("stats-week", "stats-month"):
        c = r["current"]
        return (f"{c['answers']} reviews ({c['filtered']} cram), {dur(c['time_s'])}, studied {c['days_studied']}/"
                f"{r['days']} days, true retention {ret(c)}, {c['lapses']} lapses, {c['added']} cards added")
    if name in ("check-week", "check-month"):
        found = ", ".join(f"{check} {n}" for check, n in r["to_judge"].items()) or "nothing to judge"
        return f"{r['notes']} notes checked: {found}.{tail}"
    if name == "anchor-lapsed":
        return (f"{r['at_risk']} of {r['cards']} anchor cards at risk: {r['lapsed']} lapsed this week, "
                f"{r['not_recovered']} not recovered, {r['repeat']} repeat lapsers, {r['recall_falling']} with "
                f"recall falling; {r['states'].get('suspended', 0)} suspended")
    if name == "preset":
        return "matches the backup" if r["in_sync"] else f"{r['differ']} setting(s) differ from the backup"
    if name == "fsrs":
        t, o = r["retention_30"], r.get("optimizer")
        fit = "the dry run failed" if not o else "the weights are already optimal" if o["already_optimal"] else \
            f"new weights: RMSE {o['rmse_current']:.2%} → {o['rmse_optimized']:.2%}"
        return f"30-day true retention {t['retention']:.1%} ({t['verdict']}); {fit}; {len(r['flags'])} flag(s).{tail}"
    if name == "coverage":
        read = [root for root, t in r["topics"].items() if "error" not in t]
        return f"{len(r['active'])} topic(s) studied this month; read: {', '.join(read) or 'none'}"
    if name == "lint":
        return r["summary"] + (f"; {r['drift']} card tag(s) no file defines" if r["drift"] else "")
    if name == "note-type":
        return "in sync with the repo" if r["in_sync"] else "the templates differ: /bim-note-type diff"
    if name == "retire":
        return f"{len(r['candidates'])} of {r['roots']} topics untouched for 30 days ({r['cards']} cards)"
    if name == "audit":
        return tail.strip() or "done"
    if name == "handoff":
        return f"budget {r['budget']['budget']} reset(s); {r['queue']} notes queued in default"
    return ""


def handoff_lines(state: dict, report_file: Path) -> list[str]:
    h = result_of(state, "handoff")
    lines = ["Yours to run (the routine can't start these):"]
    if not h:
        lines.append("  /bim-fix    today's budget wasn't read: " + (state["steps"].get("handoff", {}).get("reason")
                                                                     or "the step didn't run"))
    elif not h["queue"]:
        lines.append("  /bim-fix    nothing to hand over: no note of default is in the meta:: queue")
    else:
        b, ids = h["budget"], h["oldest"]
        why = "" if b["budget"] else " (" + b["reasons"][-1] + "): only work that resets nothing"
        lines.append(f"  /bim-fix nid:{','.join(map(str, ids))}    the {len(ids)} oldest of {h['queue']} queued "
                     f"notes in default · budget today: {b['budget']} reset(s){why}")
    checks = [n for n in ("check-week", "check-month") if n in state["steps"]]
    tag_ids = sorted({i for n in checks for i in result_of(state, n).get("tag_ids", [])})
    if tag_ids:
        lines.append(f"  /bim-tag nid:{','.join(map(str, tag_ids))}    {len(tag_ids)} note(s) of this "
                     f"{state['mode']} lack a required tag or carry a wrong one")
    elif any(result_of(state, n) for n in checks):
        lines.append(f"  /bim-tag    nothing to hand over: every note of this {state['mode']} has its topic:: and "
                     "bloom:: tags")
    else:
        lines.append("  /bim-tag    not known: the check didn't run")
    lines.append(f"Report: {shown_path(report_file)}")
    return lines


def render(state: dict, carry: dict | None, score: dict | None, trend: list[dict], front: dict[int, str],
           report_file: Path) -> str:
    mode, order = state["mode"], WEEK if state["mode"] == "week" else MONTH
    text = state.get("text") or {}
    week = result_of(state, "stats-week")
    md = [f"# bim routine: {mode} of {state['date']}", ""]
    opened = [n for n in order if status_of(state, n) != "done"]
    md.append(f"Started {state['started'][:16].replace('T', ' ')}, closed "
              f"{(state.get('finished') or '')[:16].replace('T', ' ')}. "
              + (f"{len(order) - len(opened)} of {len(order)} steps done; not done: {', '.join(opened)}."
                 if opened else f"All {len(order)} steps done."))
    if score:
        md.append("")
        md.append(f"**Health score: {score['score']} of 100**" if score["score"] is not None
                  else "**Health score: none.** Too little of the month's routine ran to give one.")

    def bullets(title: str, key: str, empty: str) -> None:
        md.extend(["", f"## {title}", ""])
        items = text.get(key) or []
        for item in items:
            if isinstance(item, dict):
                md.append(f"- {item.get('what', '')}" + (f": `{item['command']}`" if item.get("command") else ""))
            else:
                md.append(f"- {item}")
        if not items:
            md.append(empty)

    bullets("Wins", "wins", "Not written.")
    bullets("Problems", "problems", "Not written.")

    md.extend(["", "## Carry-over", ""])
    if not carry:
        md.append("No earlier routine report: nothing to carry over.")
    else:
        md.append(f"From the {carry['mode']} run of {carry['date']}"
                  + ("" if carry["finished"] else ", which was never closed") + ":")
        md.append("")
        if "queue" in carry:
            q = carry["queue"]
            md.append(f"- The `meta::` queue {q['verdict']}: {q['then']} → {q['now']} notes to fix "
                      f"({q['delta']:+d}). "
                      f"That run changed tags on {carry['changed_then']} note(s); since then "
                      f"`bim-fix`, `bim-review`, and `bim-write` logged {carry['fixes_since']} note change(s).")
            d, lee = carry["delete_candidates"], carry["leeches"]
            md.append(f"- Delete candidates {d['then']} → {d['now']}; leeches {lee['then']} → {lee['now']}.")
        for s in carry["open_steps"]:
            md.append(f"- Not done then: {s['step']} ({s['status']}" + (f": {s['reason']}" if s["reason"] else "")
                      + f"). On its own: `{s['command']}`")
        for name, n in carry["left_then"].items():
            md.append(f"- {name} left {n} finding(s) for this run.")
        for item in carry["next_then"]:
            what, command = (item.get("what"), item.get("command")) if isinstance(item, dict) else (item, None)
            md.append(f"- Suggested then: {what}" + (f" (`{command}`)" if command else ""))

    bullets("Next steps", "next", "Not written.")
    if mode == "month":
        bullets("Decisions made", "decisions", "None recorded.")
        bullets("Plan for next month", "plan", "Not written.")

    md.extend(["", "## Steps", ""])
    rows = []
    for i, name in enumerate(order, 1):
        step = state["steps"].get(name, {})
        status = status_of(state, name)
        rows.append([i, name, "waiting for you" if status == "waiting" else status,
                     step.get("at", "")[11:16], step_line(state, name),
                     f"`{STEPS[name][1]}`" if status != "done" else ""])
    md += table(["#", "Step", "Status", "At", "What it found", "On its own"], rows)

    if week:
        md.extend(["", "## The numbers", ""])
        month = result_of(state, "stats-month") if mode == "month" else {}
        heads = ["", "Last 7 days", "The 7 before"] + (["Last 30 days", "The 30 before"] if month else [])
        cols = [week["current"], week["previous"]] + ([month["current"], month["previous"]] if month else [])
        rows = [["Reviews"] + [c["answers"] for c in cols], ["of them cram"] + [c["filtered"] for c in cols],
                ["Time"] + [dur(c["time_s"]) for c in cols],
                ["Days studied"] + [c["days_studied"] for c in cols],
                ["True retention"] + [ret(c) for c in cols], ["Lapses"] + [c["lapses"] for c in cols],
                ["New cards started"] + [c["started"] for c in cols], ["Cards added"] + [c["added"] for c in cols]]
        md += table(heads, rows)
        c, m = week["cards"], week["meta"]["collection"]
        md.extend(["", f"Cards in default: {c['total']} = {c['active']} active (young {c['young']}, mature "
                       f"{c['mature']}, new {c['new']}), {c['suspended']} suspended. Leeches: {week['leeches']}. "
                       f"`meta::` queue: {m['to_fix']} notes to fix and {m['delete_candidates']} delete "
                       "candidates in the collection."])
        topics = sorted(((r, t) for r, t in (month or week)["topics"].items() if t["answers"]),
                        key=lambda x: -x[1]["answers"])[:6]
        if topics:
            md.extend(["", f"Topics by reviews, last {(month or week)['days']} days:", ""])
            md += table(["Topic", "Active/all", "Reviews", "True retention", "Lapses", "Added"],
                        [[r, f"{t['active']}/{t['total']}", t["answers"], ret(t), t["lapses"], t["added"]]
                         for r, t in topics])

    changed = [(name, a) for name in order for a in (state["steps"].get(name, {}).get("outcome") or {})
               .get("applied", [])]
    md.extend(["", "## What was applied", ""])
    if changed:
        md += table(["Step", "Note", "Front", "Change"],
                    [[name, a["nid"], front.get(a["nid"], ""), a["what"]] for name, a in changed])
    else:
        md.append("Nothing was written to Anki in this run.")

    anchor = result_of(state, "anchor-lapsed")
    risky = [("lapsed this week", n) for n in anchor.get("lists", {}).get("lapsed", [])] + \
            [("not recovered", n) for n in anchor.get("lists", {}).get("not_recovered", [])]
    if risky:
        md.extend(["", "## Anchors at risk", ""])
        md += table(["Note", "Front", "Why"], [[n, front.get(n, ""), why] for why, n in risky[:10]])
        md.extend(["", "Every list: `/bim-anchor lapsed`."])

    if mode == "month":
        md.extend(["", "## Health score", ""])
        md += table(["Part", "Points", "Of", "From"],
                    [[p["part"], "not judged" if p["points"] is None else p["points"], p["weight"], p["detail"]]
                     for p in score["parts"]])
        md.extend(["", f"The score is the points over the {score['judged_weight']} that could be judged, scaled "
                       "to 100. It compares one month with the next: act on the rows, not on the total."])
        if trend:
            md.extend(["", "## Trend", ""])
            md += table(["Month report", "Score", "True retention, 30 days", "Reviews", "Days studied", "Mature",
                         "Leeches", "To fix"], [list(t.values()) for t in trend])

        cov = result_of(state, "coverage")
        if cov:
            md.extend(["", "## Coverage of the topics studied", ""])
            for root, t in cov["topics"].items():
                if "error" in t:
                    md.append(f"- `{root}`: {t['error']}")
                    continue
                gaps = [f"`{g['tag']}`" for g in t["top_empty"]] + \
                       [f"`{g['tag']}` ({g['kind']})" for g in t["top_bloom"]]
                md.append(f"- `{root}`: {t['cards']['cards']} cards on {t['map']['with_cards']} of "
                          f"{t['map']['tags']} tags. First gaps, unjudged: {', '.join(gaps) or 'none'}. "
                          f"`/bim-coverage {root.split('::', 1)[1]}`")
        retire = result_of(state, "retire")
        if retire.get("candidates"):
            md.extend(["", "## Untouched topics", "",
                       "No review and no new card in 30 days. Untouched is not out of date: `/bim-retire <topic>` "
                       "only where a version, an edition, or a tool was replaced. A dormant topic that is still "
                       "current comes back with `/bim-revive <topic>`, a batch a day.", ""])
            md += table(["Topic", "Cards", "Active", "State", "Untouched"],
                        [[r["root"], r["cards"], r["active"], r["state"], f"{r['days']}+ days"]
                         for r in retire["candidates"][:RETIRE_ROWS]])
            if len(retire["candidates"]) > RETIRE_ROWS:
                md.extend(["", f"And {len(retire['candidates']) - RETIRE_ROWS} smaller ones."])
        md.extend(["", "## Backup", "",
                   "Export a collection backup now: `File → Export → Anki Collection Package`."])

    md.extend(["", "## Hand-off", "", "```", *handoff_lines(state, report_file), "```", ""])
    return "\n".join(md)


def trend_rows(state: dict, earlier: list[dict], score: dict) -> list[dict]:
    rows = []
    for r in [e for e in earlier if e["mode"] == "month"][-5:] + [state]:
        month, week = result_of(r, "stats-month"), result_of(r, "stats-week")
        s = score if r is state else (r.get("score") or {})
        cur = month.get("current") or {}
        rows.append({"date": r["date"], "score": "–" if s.get("score") is None else s["score"],
                     "retention": ret(cur) if cur else "–", "reviews": cur.get("answers", "–"),
                     "days": cur.get("days_studied", "–"),
                     "mature": (month or week).get("cards", {}).get("mature", "–"),
                     "leeches": (month or week).get("leeches", "–"),
                     "to_fix": (week.get("meta") or {}).get("collection", {}).get("to_fix", "–")})
    return rows if len(rows) > 1 else []


def read_text(path: Path, mode: str) -> dict:
    try:
        raw = load_json(path)
    except (OSError, ValueError) as exc:
        raise SystemExit(f"error: can't read {path}: {exc}") from None
    allowed = ("wins", "problems", "next") + (("decisions", "plan") if mode == "month" else ())
    if not isinstance(raw, dict) or set(raw) - set(allowed):
        raise SystemExit(f"error: {path.name} holds lists under these keys only: {', '.join(allowed)}")
    for key, items in raw.items():
        ok = isinstance(items, list) and all(isinstance(i, str) or (isinstance(i, dict) and i.get("what"))
                                             for i in items)
        if not ok:
            raise SystemExit(f"error: {key} is a list of lines, or of {{\"what\": …, \"command\": …}}")
    if len(raw.get("next") or []) > 3:
        raise SystemExit("error: at most three next steps: the report suggests, it doesn't plan the month")
    return raw


def cmd_report(args) -> int:
    out, mode = args.out, args.mode
    day = args.date or anki_today() or date.today().isoformat()
    state = open_state(out, mode, day, create=False)
    if state is None:
        raise SystemExit(f"error: no {mode} run of {day} in {out}: run `anki_routine.py run {mode}` first")
    if args.text:
        state["text"] = read_text(args.text, mode)
    earlier = [r for r in reports(out) if r["date"] < state["date"]]
    carry = carry_over(state, earlier)
    score = health_score(state, earlier) if mode == "month" else None
    state["carry"] = carry
    if score:
        state["score"] = score
    state["finished"] = state.get("finished") or now_iso()
    json_file = state_path(out, state["date"], mode)
    md_file = json_file.with_suffix(".md")
    trend = trend_rows(state, earlier, score) if score else []
    md_file.write_text(render(state, carry, score, trend, fronts(args.work), md_file), encoding="utf-8")
    save_json(json_file, state)

    order = WEEK if mode == "week" else MONTH
    print(f"bim-routine {mode} of {state['date']}")
    for i, name in enumerate(order, 1):
        status = status_of(state, name)
        print(f"  {i:>2} {name:<14}{'waiting for you' if status == 'waiting' else status:<16}"
              f"{step_line(state, name)}")
    print()
    if not carry:
        print("Carry-over: no earlier routine report.")
    else:
        print(f"Carry-over from the {carry['mode']} run of {carry['date']}"
              + ("" if carry["finished"] else " (never closed)") + ":")
        if "queue" in carry:
            q = carry["queue"]
            print(f"  the meta:: queue {q['verdict']}: {q['then']} → {q['now']} ({q['delta']:+d}); that run changed "
                  f"{carry['changed_then']} note(s); {carry['fixes_since']} note change(s) logged since")
        for s in carry["open_steps"]:
            print(f"  not done then: {s['step']} ({s['status']}) · {s['command']}")
        for name, n in carry["left_then"].items():
            print(f"  {name} left {n} finding(s)")
        for item in carry["next_then"]:
            print(f"  suggested then: {item.get('what') if isinstance(item, dict) else item}")
    if score:
        print(f"\nHealth score: {score['score'] if score['score'] is not None else 'none'} of 100 "
              f"(over the {score['judged_weight']} points that could be judged)")
        for p in score["parts"]:
            points = "not judged" if p["points"] is None else f"{p['points']:g}/{p['weight']}"
            print(f"  {p['part']:<12}{points:>11}  {p['detail']}")
    if not args.text and not state.get("text"):
        keys = "wins, problems, next" + (", decisions, plan" if mode == "month" else "")
        print(f"\nThe report's own lists are not written yet ({keys}): write them to a JSON file and run "
              f"`report {mode} --text <file>`.")
    print()
    print("\n".join(handoff_lines(state, md_file)))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=OUT, help="where the reports are kept (default: reports/routine)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    run = sub.add_parser("run", help="run the steps that haven't run, up to the next one that waits for the user")
    run.add_argument("mode", choices=("week", "month"))
    run.add_argument("--work", type=Path, required=True, help="a scratch folder for the scripts' own output")
    run.add_argument("--skip", action="append", default=[], metavar="STEP", help="leave this step out (repeatable)")
    run.add_argument("--redo", action="append", default=[], metavar="STEP", help="run this step again (repeatable)")
    run.add_argument("--reason", help="why the --skip steps are left out, for the report")

    rec = sub.add_parser("record", help="write down the outcome of a step that waited, or skip a step")
    rec.add_argument("mode", choices=("week", "month"))
    rec.add_argument("step")
    rec.add_argument("--status", choices=("done", "skipped"), required=True)
    rec.add_argument("--work", type=Path, help="the run's scratch folder (needed for --fine and --tagged)")
    rec.add_argument("--reason", help="why it was skipped")
    rec.add_argument("--proposed", type=int, help="how many notes or changes were proposed")
    rec.add_argument("--applied", action="append", default=[], metavar="NID=WHAT",
                     help="a change the user approved and that was made (repeatable)")
    rec.add_argument("--fine", action="append", default=[], metavar="CHECK:NID[:NID]",
                     help="a finding judged fine: not raised again while the cards stay as they are (repeatable)")
    rec.add_argument("--tagged", action="append", default=[], metavar="CHECK:NID[:NID]",
                     help="a finding answered with a meta:: tag: not raised again until the card changes")
    rec.add_argument("--left", type=int, help="findings left for the next run")
    rec.add_argument("--note", help="one line for the report: the proposal, what was decided. No card text")
    rec.add_argument("--date", help="the run's Anki day, when it is not today (YYYY-MM-DD)")

    rep = sub.add_parser("report", help="work out the carry-over, the score and the hand-off; write the report")
    rep.add_argument("mode", choices=("week", "month"))
    rep.add_argument("--work", type=Path, help="the run's scratch folder: gives the readable report its Fronts")
    rep.add_argument("--text", type=Path, help="JSON with the run's own lists: wins, problems, next, decisions, plan")
    rep.add_argument("--date", help="the run's Anki day, when it is not today (YYYY-MM-DD)")

    args = ap.parse_args()
    return {"run": cmd_run, "record": cmd_record, "report": cmd_report}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
