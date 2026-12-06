#!/usr/bin/env python3
"""Read-only FSRS check of Anki's 'Default' deck-options preset: is the desired retention being met, what does the
review load look like, and would new weights or another desired retention help.

    python3 .claude/skills/bim-fsrs/scripts/anki_fsrs.py check      # Anki running; standard library only
    python3 .claude/skills/bim-fsrs/scripts/anki_fsrs.py optimize   # Anki's optimizer and simulator, on a copy

`check` reads Anki through the AnkiMCP add-on and the review log through the shared read_revlog():
- the preset's settings: the FSRS values from get_fsrs_params, the rest from backup/anki-default-preset.json;
- true retention over 30 and 90 Anki days against the desired retention, with a 95% interval (Wilson), counted by
  bim-stats's own functions, so the number is the one bim-stats and Anki's Stats screen show;
- the workload: answers and minutes a day, the weekly trend, new cards started, and the reviews already scheduled;
- how much of the preset is suspended, and how many answers Anki's Optimize would train on;
- whether the backup's FSRS values and the "This collection" values in docs/ANKI_TUNING.md match Anki.

`optimize` works on a private copy of the collection file, opened with the `anki` package at the version of the
installed Anki.app (through uv, as anki_preset.py does). Nothing it does reaches the running Anki:
- the whole preset against the backup (anki_preset.py's own comparison);
- Anki's optimizer as a dry run, with the log loss and RMSE of the current and the optimized weights;
- Anki's simulator: reviews and minutes a day over a year at the current desired retention and at its neighbors.

Neither command changes anything in Anki, and the copy is deleted before the script ends. The copy holds every
card: it never enters the repo.

Exit code 0 when the run finishes, 1 when Anki rejects a call, 2 when Anki can't be reached.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import tempfile
import urllib.error
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
SKILLS = REPO / ".claude" / "skills"
TUNING = REPO / "docs" / "ANKI_TUNING.md"
sys.dont_write_bytecode = True  # no __pycache__ in scripts/
for folder in (SKILLS / "bim-preset" / "scripts", SKILLS / "bim-stats" / "scripts", REPO / "scripts"):
    sys.path.insert(0, str(folder))
from anki_mcp import DAY, call, collection_path, read_revlog, unreachable  # noqa: E402  (the shared Anki helpers)
from anki_preset import PRESET_ID, changes, ensure_runtime, open_copy, print_changes, snapshot  # noqa: E402
from anki_stats import FILTERED, MANUAL, RESCHEDULED, all_cards, count, dur, measure  # noqa: E402
import anki_preset  # noqa: E402  (BACKUP is read at call time, so a test can point it elsewhere)

WINDOWS = (7, 30, 90)       # Anki days; 30 is the one the verdict is read from
WEEKS = 8                   # weeks in the trend line
MIN_GRADED = 30             # graded answers below which a retention figure is noise (as in bim-stats)
FEW_ANSWERS = 1000          # answers below which a fit is weak (docs/ANKI_TUNING.md › Optimize)
OUT_OF_REVIEW = 0.25        # share of the started cards suspended at which the figures cover too little
GROWING = 0.25              # growth of the scheduled answers, period on period, that is flagged
LONG_SESSION = 30           # minutes a day (docs/ANKI_RECOVERY.md › Preventing Recurrence)
DELETE_PREFIX = "meta::delete-candidate"
PARAM_TOLERANCE = 6e-5      # Anki's own test for "the weights are the same"
RETENTIONS = (0.85, 0.88, 0.90, 0.92, 0.93, 0.94, 0.95, 0.96, 0.97)  # the simulator's table
SIM_DAYS = 365
SIM_RUNS = 10               # the simulator is random: its runs are averaged
DOC_SECTIONS = {"Desired Retention": "desired_retention", "New Cards Per Day": "new_per_day",
                "Maximum Reviews Per Day": "reviews_per_day"}


# --- the preset ---------------------------------------------------------------------------------------

def read_backup() -> dict | None:
    try:
        return json.loads(anki_preset.BACKUP.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def weights_of(preset: dict) -> list[float]:
    """The preset's FSRS weights: the newest version that is filled in, as Anki reads them."""
    keys = sorted((k for k in preset if re.fullmatch(r"fsrsParams\d+", k)), key=lambda k: -int(k[10:]))
    for key in (*keys, "fsrsWeights"):
        if preset.get(key):
            return list(preset[key])
    return []


def same_weights(a: list[float], b: list[float]) -> bool:
    return len(a) == len(b) and all(math.isclose(x, y, abs_tol=PARAM_TOLERANCE, rel_tol=0.0) for x, y in zip(a, b))


def steps(delays: list[float]) -> str:
    def one(minutes: float) -> str:
        return f"{minutes / 1440:g}d" if minutes >= 1440 else f"{minutes:g}m"
    return " ".join(one(m) for m in delays) or "none"


def steps_in_day(delays: list[float]) -> int:
    """The steps that fit in one day, as Anki's deck options count them for the optimizer and the simulator."""
    n, total = 0, 0.0
    for minutes in delays:
        total += minutes
        if total >= 24 * 60:
            break
        n += 1
    return n


def settings_of(preset: dict) -> dict:
    """The deck options this skill reports, from a preset in Anki's own format (the backup, or a snapshot)."""
    return {
        "desired_retention": preset.get("desiredRetention"),
        "new_per_day": preset["new"]["perDay"],
        "reviews_per_day": preset["rev"]["perDay"],
        "learning_steps": steps(preset["new"]["delays"]),
        "relearning_steps": steps(preset["lapse"]["delays"]),
        "max_interval": preset["rev"]["maxIvl"],  # the one Anki uses
        "stray_max_interval": preset.get("maxIvl"),  # a top-level key Anki ignores (set_fsrs_params writes it)
        "leech_threshold": preset["lapse"]["leechFails"],
        "leech_action": "tag only" if preset["lapse"]["leechAction"] == 1 else "suspend",
        "optimizer_search": preset.get("paramSearch") or preset.get("weightSearch") or "",
        "ignore_reviews_before": preset.get("ignoreRevlogsBeforeDate") or "1970-01-01",
    }


def default_search(name: str, suspended: bool = False) -> str:
    """The search Anki's Optimize uses when the preset names none: the preset's cards that aren't suspended."""
    escaped = name.replace("\\", "\\\\").replace('"', '\\"')
    return f'preset:"{escaped}"' + ("" if suspended else " -is:suspended")


def ignore_before_ms(day: str) -> int:
    try:
        return max(0, int(datetime.fromisoformat(day).replace(tzinfo=timezone.utc).timestamp() * 1000))
    except ValueError:
        return 0


def doc_values(actual: dict) -> list[dict]:
    """The "This collection" values of docs/ANKI_TUNING.md, each against the preset's value."""
    try:
        lines = TUNING.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    out, section = [], None
    for number, line in enumerate(lines, 1):
        if line.startswith("#"):
            section = line.lstrip("#").strip()
            continue
        found = re.search(r"This collection\D*?(\d+(?:\.\d+)?)", line) if section in DOC_SECTIONS else None
        if found:
            key = DOC_SECTIONS[section]
            said, now = float(found.group(1)), actual.get(key)
            out.append({"line": number, "setting": key, "doc": found.group(1), "preset": now,  # ok: None = unknown
                        "ok": None if now is None else math.isclose(said, float(now), abs_tol=1e-9)})
    return out


# --- check: counting ------------------------------------------------------------------------------------

def wilson(passed: int, total: int, z: float = 1.96) -> tuple[float, float] | None:
    """The 95% interval of a share (Wilson score)."""
    if not total:
        return None
    p, scale = passed / total, 1 + z * z / total
    mid = (p + z * z / (2 * total)) / scale
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / scale
    return max(0.0, mid - half), min(1.0, mid + half)


def retention(m: dict, desired: float | None, ages: tuple[str, ...] = ("young", "mature")) -> dict:
    passed = sum(m[f"{a}_passed"] for a in ages)
    total = passed + sum(m[f"{a}_failed"] for a in ages)
    span = wilson(passed, total)
    if desired is None or span is None:
        verdict = "no answers" if span is None else "no desired retention to compare with"
    elif total < MIN_GRADED:
        verdict = "too few answers to judge"
    elif desired > span[1]:
        verdict = "below the desired retention"
    elif desired < span[0]:
        verdict = "above the desired retention"
    else:
        verdict = "consistent with the desired retention"
    return {"passed": passed, "graded": total, "retention": round(passed / total, 4) if total else None,
            "interval": [round(x, 4) for x in span] if span else None, "verdict": verdict}


def load(m: dict, days: int) -> dict:
    return {"answers_per_day": round(m["answers"] / days, 1),
            "scheduled_per_day": round((m["answers"] - m["filtered"]) / days, 1),
            "cram_per_day": round(m["filtered"] / days, 1),
            "minutes_per_day": round(m["time_s"] / 60 / days, 1),
            "days_studied": m["days_studied"],
            "started_per_day": round(m["started"] / days, 1),
            "lapses": m["lapses"]}


def deck_table(cards: list[dict], last_answer: dict[int, int], end: int, today: date) -> list[dict]:
    out: dict[str, dict] = {}
    for c in cards:
        row = out.setdefault(c["deck"], dict.fromkeys(("cards", "in_review", "new", "suspended_started",
                                                       "suspended_new", "soft_deleted"), 0) | {"last": 0})
        row["cards"] += 1
        started = c["type"] != 0
        if any(t.startswith(DELETE_PREFIX) for t in c["tags"]):
            row["soft_deleted"] += 1
        elif c["queue"] == -1:
            row["suspended_started" if started else "suspended_new"] += 1
            row["last"] = max(row["last"], last_answer.get(c["cid"], 0))
        else:
            row["in_review" if started else "new"] += 1
    for name, row in out.items():
        secs = row.pop("last")
        row["deck"] = name
        row["suspended_last_answered"] = (today - timedelta(days=(end - secs) // DAY)).isoformat() if secs else None
    return sorted(out.values(), key=lambda r: -r["cards"])


def build_check(profile: str | None) -> dict:
    fsrs = call("get_fsrs_params")
    live = next((p for p in fsrs["presets"] if p["preset_id"] == PRESET_ID), None)
    if live is None:
        raise RuntimeError(f"get_fsrs_params: no preset with id {PRESET_ID}")
    name, desired, weights = live["preset_name"], live["desired_retention"], live["fsrs_weights"]

    cards: dict[int, dict] = {}
    for deck in live["decks"]:
        for card in all_cards(deck):
            cards.setdefault(card["cid"], card | {"deck": deck})
    rollover, end, rows = read_revlog(profile, None)
    since = ignore_before_ms(live.get("ignore_revlogs_before_date") or "1970-01-01")
    rows = [r for r in rows if r[1] in cards]
    today = date.fromtimestamp(end - DAY)

    measured = measure(list(cards.values()), rows, end, WINDOWS, 1)["windows"]
    weeks = [{"answers": 0, "cram": 0, "time_s": 0} for _ in range(WEEKS)]
    last_answer: dict[int, int] = {}
    fit = {"active": 0, "all": 0}
    for rid, cid, _, _, _, ms, kind in rows:
        if kind in (MANUAL, RESCHEDULED):  # a reset, a set due date: no answer was given
            continue
        secs = rid // 1000
        last_answer[cid] = secs
        if rid >= since:
            fit["all"] += 1
            fit["active"] += cards[cid]["queue"] != -1
        week = (end - secs) // (7 * DAY)
        if week < WEEKS:
            weeks[week]["answers"] += 1
            weeks[week]["cram"] += kind == FILTERED
            weeks[week]["time_s"] += ms / 1000

    decks = deck_table(list(cards.values()), last_answer, end, today)
    started = sum(d["in_review"] + d["suspended_started"] for d in decks)
    parked = sum(d["suspended_started"] for d in decks)
    scope = default_search(name)
    due = {k: count(f"{scope} prop:due<={n}") for k, n in (("now", 0), ("7", 7), ("30", 30))}

    backup = read_backup()
    saved = settings_of(backup["preset"]) if backup else None
    actual = {"desired_retention": desired} | ({k: saved[k] for k in ("new_per_day", "reviews_per_day")}
                                                if saved else {})
    report = {
        "date": today.isoformat(), "rollover_hour": rollover, "preset": name, "decks": live["decks"],
        "fsrs": {"enabled": fsrs["fsrs_enabled"], "version": fsrs.get("fsrs_version"), "weights": len(weights),
                 "desired_retention": desired, "optimizer_search": live.get("param_search") or "",
                 "ignore_reviews_before": live.get("ignore_revlogs_before_date") or "1970-01-01"},
        "backup": None if not backup else {
            "exported": backup.get("exported"), "settings": saved,
            "desired_retention_matches": math.isclose(saved["desired_retention"] or 0, desired, abs_tol=1e-6),
            "weights_match": same_weights(weights_of(backup["preset"]), weights),
            "deck_overrides": [d["name"] for d in backup.get("decks", []) if d.get("desiredRetention") is not None]},
        "retention": {str(n): {w: retention(measured[str(n)][w], desired) for w in ("current", "previous")}
                      for n in WINDOWS if n >= 30},
        "retention_by_age": {a: retention(measured["30"]["current"], desired, (a,)) for a in ("young", "mature")},
        "load": {str(n): {w: load(measured[str(n)][w], n) for w in ("current", "previous")} for n in WINDOWS},
        "weeks": [{"answers": w["answers"], "cram": w["cram"], "minutes": round(w["time_s"] / 60)}
                  for w in reversed(weeks)],  # oldest first
        "due": {"now": due["now"], "next_7": due["7"] - due["now"], "next_30": due["30"] - due["now"]},
        "leeches": len({c["nid"] for c in cards.values() if "leech" in c["tags"]}),
        "cards": {"decks": decks, "started": started, "suspended_started": parked,
                  "out_of_review": round(parked / started, 4) if started else 0.0},
        "optimizer": {"search": live.get("param_search") or scope, "custom_search": bool(live.get("param_search")),
                      "answers_active": fit["active"], "answers_all": fit["all"],
                      "active_cards": sum(d["in_review"] + d["new"] for d in decks)},
        "doc": doc_values(actual),
    }
    report["flags"] = flags(report)
    return report


def flags(r: dict) -> list[str]:
    """What trips one of this script's thresholds. Each line is a fact to weigh, not a decision."""
    out = []
    if not r["fsrs"]["enabled"]:
        out.append("FSRS is off in this collection: none of the figures below apply until it is on.")
    month = r["retention"]["30"]["current"]
    if month["verdict"].startswith(("below", "above")):
        out.append(f"True retention over 30 days is {month['verdict']}: the whole 95% interval is on one side.")
    now, before = r["load"]["30"]["current"], r["load"]["30"]["previous"]
    if before["scheduled_per_day"] and now["scheduled_per_day"] >= (1 + GROWING) * before["scheduled_per_day"]:
        grew = now["scheduled_per_day"] / before["scheduled_per_day"] - 1
        out.append(f"Scheduled answers a day grew {grew:+.0%} against the 30 days before.")
    if now["minutes_per_day"] > LONG_SESSION:
        out.append(f"{now['minutes_per_day']:g} minutes a day over 30 days: above {LONG_SESSION}.")
    if r["cards"]["out_of_review"] >= OUT_OF_REVIEW:
        out.append(f"{r['cards']['out_of_review']:.0%} of the started cards are suspended: the retention and "
                   "workload figures cover the cards in review only, and Anki's Optimize leaves the rest out.")
    opt = r["optimizer"]
    if not opt["custom_search"] and opt["answers_active"] < FEW_ANSWERS:
        out.append(f"Anki's Optimize would train on {opt['answers_active']} answers: fewer than {FEW_ANSWERS}.")
    backup = r["backup"]
    if backup is None:
        out.append("No preset backup (backup/anki-default-preset.json): make one before any change.")
    else:
        if not (backup["desired_retention_matches"] and backup["weights_match"]):
            out.append("The preset backup's FSRS values differ from Anki: the backup is out of date.")
        stray, real = backup["settings"]["stray_max_interval"], backup["settings"]["max_interval"]
        if stray is not None and stray != real:
            out.append(f"The preset holds a stray maxIvl of {stray} that Anki ignores (get_fsrs_params reports it "
                       f"as the maximum interval). The maximum interval in force is {real} days.")
        if backup["deck_overrides"]:
            out.append("Decks with their own desired retention, which the preset's value doesn't reach: "
                       + ", ".join(backup["deck_overrides"]) + ".")
    if any(d["ok"] is False for d in r["doc"]):
        out.append("docs/ANKI_TUNING.md gives a \"This collection\" value that differs from the preset.")
    return out


# --- check: output --------------------------------------------------------------------------------------

def pct(x: float | None, digits: int = 1) -> str:
    return "–" if x is None else f"{100 * x:.{digits}f}%"


def retention_line(label: str, x: dict) -> str:
    if not x["graded"]:
        return f"  {label:<16}–"
    low, high = x["interval"]
    return (f"  {label:<16}{pct(x['retention'])} ({x['passed']}/{x['graded']})".ljust(38)
            + f"{100 * low:.1f}–{100 * high:.1f}%".ljust(14) + x["verdict"])


def print_check(r: dict) -> None:
    f, backup = r["fsrs"], r["backup"]
    print(f"bim-fsrs check: preset {r['preset']} (decks: {', '.join(r['decks'])})")
    print(f"FSRS {'on' if f['enabled'] else 'OFF'}, version {f['version']}, {f['weights']} weights. "
          f"Today is {r['date']}; an Anki day ends at {r['rollover_hour']:02d}:00.")

    print("\nSettings")
    print(f"  desired retention     {f['desired_retention']:g}   (Anki, now)")
    if backup:
        s = backup["settings"]
        print(f"  new cards/day         {s['new_per_day']}   (this and the rows below: the preset backup of "
              f"{backup['exported']})")
        print(f"  maximum reviews/day   {s['reviews_per_day']}")
        print(f"  learning steps        {s['learning_steps']}")
        print(f"  relearning steps      {s['relearning_steps']}")
        print(f"  maximum interval      {s['max_interval']}d")
        print(f"  leech threshold       {s['leech_threshold']} lapses, {s['leech_action']}")
        same = backup["desired_retention_matches"] and backup["weights_match"]
        print("  The backup's FSRS values (desired retention, weights) "
              + ("match Anki." if same else "DIFFER from Anki: " + ", ".join(
                  what for what, ok in (("desired retention", backup["desired_retention_matches"]),
                                        ("weights", backup["weights_match"])) if not ok) + "."))
    else:
        print("  No preset backup to read the other settings from.")
    if f["optimizer_search"]:
        print(f"  optimizer search      {f['optimizer_search']}")
    if f["ignore_reviews_before"] != "1970-01-01":
        print(f"  ignores reviews before {f['ignore_reviews_before']}")

    print("\nTrue retention (answers on cards with an interval of a day or more; crams left out)")
    print("  " + " " * 16 + "true retention".ljust(20) + "95% interval".ljust(14)
          + f"against the desired {pct(f['desired_retention'], 0)}")
    for n, pair in r["retention"].items():
        print(retention_line(f"last {n} days", pair["current"]))
        print(retention_line(f"{n} days before", pair["previous"]))
    for age, x in r["retention_by_age"].items():
        print(retention_line(f"{age}, 30 days", x))

    print("\nWorkload")
    for n, pair in r["load"].items():
        now, was = pair["current"], pair["previous"]
        print(f"  last {n + ' days':<8} {now['answers_per_day']:>5} answers/day "
              f"({now['scheduled_per_day']} scheduled, {now['cram_per_day']} cram), "
              f"{now['minutes_per_day']} min/day, studied {now['days_studied']}/{n} days"
              f"   [before: {was['answers_per_day']} answers/day, {was['minutes_per_day']} min/day]")
    print(f"  answers per week, oldest first:  {'  '.join(str(w['answers']) for w in r['weeks'])}")
    print(f"    of them cram:                  {'  '.join(str(w['cram']) for w in r['weeks'])}")
    month = r["load"]["30"]["current"]
    limit = f" (the limit is {backup['settings']['new_per_day']}/day)" if backup else ""
    print(f"  new cards started: {month['started_per_day']}/day over 30 days{limit}")
    due = r["due"]
    print(f"  scheduled reviews: {due['now']} notes due today or overdue, {due['next_7']} more in the next 7 days "
          f"({due['next_7'] / 7:.0f}/day), {due['next_30']} in the next 30 ({due['next_30'] / 30:.0f}/day)")
    print(f"  lapses over 30 days: {month['lapses']} (before: {r['load']['30']['previous']['lapses']}); "
          f"notes tagged leech: {r['leeches']}")

    print("\nCards on the preset")
    table = [("deck", "cards", "in review", "new", "suspended", "suspended, new", "soft-deleted",
              "last answer on a suspended card")]
    for d in r["cards"]["decks"]:
        table.append((d["deck"], str(d["cards"]), str(d["in_review"]), str(d["new"]), str(d["suspended_started"]),
                      str(d["suspended_new"]), str(d["soft_deleted"]), d["suspended_last_answered"] or "–"))
    widths = [max(len(row[i]) for row in table) for i in range(len(table[0]))]
    for row in table:
        print("  " + "  ".join(cell.ljust(w) for cell, w in zip(row, widths)).rstrip())
    print(f"  {r['cards']['suspended_started']} of the {r['cards']['started']} started cards are suspended "
          f"({pct(r['cards']['out_of_review'], 0)}).")

    opt = r["optimizer"]
    print("\nOptimizer")
    if opt["custom_search"]:
        print(f"  The preset names its own optimizer search: {opt['search']}")
        print(f"  The preset's cards hold {opt['answers_all']} answers in the review log.")
    else:
        print(f"  Anki's Optimize trains on the cards that aren't suspended ({opt['search']}):")
        print(f"  {opt['answers_active']} answers from {opt['active_cards']} cards. With the suspended cards the "
              f"preset holds {opt['answers_all']} answers.")

    if r["doc"]:
        print("\ndocs/ANKI_TUNING.md, the \"This collection\" values")
        for d in r["doc"]:
            if d["ok"] is None:
                verdict = "not checked: no preset backup to read the value from"
            else:
                verdict = "matches the preset" if d["ok"] else f"DIFFERS: the preset has {d['preset']:g}"
            print(f"  line {d['line']:<4} {d['setting'].replace('_', ' '):<18} {d['doc']:<6}{verdict}")

    print("\nFlags")
    for line in r["flags"] or ["none"]:
        print(f"  - {line}")


# --- optimize: Anki's optimizer and simulator on a private copy -----------------------------------------

def refusal(exc: Exception) -> str:
    """The backend's reason, in one line: too little history to fit, no cards to simulate."""
    text = str(exc).strip()
    return text.splitlines()[0] if text else type(exc).__name__


def fit_weights(backend, search: str, current: list[float], preset: dict) -> dict:
    """One optimizer dry run over a search, and how well both sets of weights predict the same answers."""
    since = ignore_before_ms(preset.get("ignoreRevlogsBeforeDate") or "1970-01-01")
    out: dict = {"search": search}
    try:
        got = backend.compute_fsrs_params(search=search, current_params=current, ignore_revlogs_before_ms=since,
                                          num_of_relearning_steps=steps_in_day(preset["lapse"]["delays"]),
                                          health_check=False)
        best = list(got.params) or current
        out |= {"items": got.fsrs_items, "optimized": best, "same": same_weights(current, best)}
        for label, weights in (("current", current), ("optimized", best)):
            score = backend.evaluate_params_legacy(params=weights, search=search, ignore_revlogs_before_ms=since)
            out[label + "_fit"] = {"log_loss": round(score.log_loss, 4), "rmse": round(score.rmse_bins, 4)}
    except Exception as exc:  # the backend refuses a search with too little history
        out["error"] = refusal(exc)
    return out


def simulate(backend, preset: dict, collection: dict, weights: list[float], search: str, new_per_day: int) -> dict:
    """Anki's simulator over a year: reviews and minutes a day, and cards remembered, per desired retention."""
    from anki import scheduler_pb2

    request = scheduler_pb2.SimulateFsrsReviewRequest(
        params=weights, desired_retention=preset["desiredRetention"], deck_size=new_per_day * SIM_DAYS,
        days_to_simulate=SIM_DAYS, new_limit=new_per_day, review_limit=preset["rev"]["perDay"],
        max_interval=preset["rev"]["maxIvl"], search=search,
        new_cards_ignore_review_limit=bool(collection.get("newCardsIgnoreReviewLimit")),
        easy_days_percentages=preset.get("easyDaysPercentages") or [1.0] * 7,
        review_order=preset.get("reviewOrder", 0), historical_retention=preset.get("sm2Retention", 0.9),
        learning_step_count=steps_in_day(preset["new"]["delays"]),
        relearning_step_count=steps_in_day(preset["lapse"]["delays"]))
    now = round(100 * preset["desiredRetention"])
    wanted = sorted({round(100 * r) for r in RETENTIONS} | {now})
    total = {r: [0.0, 0.0, 0.0] for r in wanted}
    for _ in range(SIM_RUNS):
        try:
            got = backend.simulate_fsrs_workload(request)
        except Exception as exc:  # the backend refuses a search with no cards
            return {"search": search, "new_per_day": new_per_day, "error": refusal(exc)}
        for r in wanted:
            if r in got.review_count:
                total[r][0] += got.review_count[r]
                total[r][1] += got.cost[r]
                total[r][2] += got.memorized[r]
    base = total[now]
    rows = []
    for r in wanted:
        reviews, cost, memorized = (x / SIM_RUNS for x in total[r])
        rows.append({"desired_retention": r / 100, "reviews_per_day": round(reviews / SIM_DAYS, 1),
                     "minutes_per_day": round(cost / 60 / SIM_DAYS, 1), "memorized": round(memorized),
                     "reviews_change": round(total[r][0] / base[0] - 1, 3) if base[0] else None,
                     "minutes_change": round(total[r][1] / base[1] - 1, 3) if base[1] else None})
    return {"search": search, "new_per_day": new_per_day, "rows": rows}


def build_optimize(col) -> dict:
    backend = col._backend  # the optimizer, the evaluation, and the simulator have no public wrapper
    snap = snapshot(col)
    preset, settings = snap["preset"], settings_of(snap["preset"])
    name, current = preset["name"], weights_of(preset)
    backup = read_backup()

    def cards(extra: str = "") -> int:
        return len(col.find_cards(f"{default_search(name, suspended=True)} {extra}".strip()))

    counts = {"cards": cards(), "active": cards("-is:suspended"), "started": cards("-is:new"),
              "suspended_started": cards(f"is:suspended -is:new -tag:{DELETE_PREFIX}*")}
    out_of_review = counts["suspended_started"] / counts["started"] if counts["started"] else 0.0

    search = settings["optimizer_search"] or default_search(name)
    fits = [fit_weights(backend, search, current, preset)]
    if not settings["optimizer_search"] and out_of_review >= OUT_OF_REVIEW:
        fits.append(fit_weights(backend, default_search(name, suspended=True), current, preset))

    month_ago = (int(datetime.now().timestamp()) - 30 * DAY) * 1000
    mine = set(col.find_cards(default_search(name, suspended=True)))
    started = sum(cid in mine for cid in col.db.list(
        "select cid from revlog where id > ? and type = 0 and lastIvl = 0", month_ago))
    pace = round(started / 30)
    sims = [simulate(backend, preset, snap["collection"], current, default_search(name), 0)]
    if pace:
        sims.append(simulate(backend, preset, snap["collection"], current, default_search(name), pace))

    return {
        "preset": name, "anki_version": snap["anki_version"], "settings": settings, "weights": current,
        "backup": None if backup is None else {"exported": backup.get("exported"),
                                               "differences": [list(d) for d in changes(snap, backup)]},
        "deck_overrides": [d["name"] for d in snap["decks"] if d.get("desiredRetention") is not None],
        "cards": counts | {"out_of_review": round(out_of_review, 4)},
        "fits": fits, "new_cards_pace": pace, "simulations": sims,
    }


def print_optimize(r: dict) -> None:
    s, c = r["settings"], r["cards"]
    print(f"bim-fsrs optimize: preset {r['preset']}, on a private copy of the collection (Anki {r['anki_version']}). "
          "Nothing below was written to Anki.")

    print("\nPreset against the backup")
    if r["backup"] is None:
        print("  No backup at backup/anki-default-preset.json: make one (bim-preset › Back up) before any change.")
    else:
        print(f"  Backup of {r['backup']['exported']}. ", end="")
        print_changes([tuple(d) for d in r["backup"]["differences"]])
    print(f"  In force: desired retention {s['desired_retention']:g}, maximum interval {s['max_interval']}d, "
          f"new cards {s['new_per_day']}/day, reviews {s['reviews_per_day']}/day, "
          f"steps {s['learning_steps']} / {s['relearning_steps']}.")
    if s["stray_max_interval"] is not None and s["stray_max_interval"] != s["max_interval"]:
        print(f"  The preset also holds a stray maxIvl of {s['stray_max_interval']} that Anki ignores.")
    if r["deck_overrides"]:
        print(f"  Decks with their own desired retention: {', '.join(r['deck_overrides'])}.")
    print(f"  Cards: {c['cards']} on the preset, {c['active']} not suspended; {c['suspended_started']} of the "
          f"{c['started']} started cards are suspended ({pct(c['out_of_review'], 0)}).")

    print("\nOptimizer (a dry run: Anki keeps the current weights unless the new ones fit the answers better)")
    for i, fit in enumerate(r["fits"]):
        what = "What Anki's Optimize would use" if i == 0 else "For comparison, with the suspended cards"
        print(f"  {what}: {fit['search']}")
        if "error" in fit:
            print(f"    The optimizer refused: {fit['error']}")
            continue
        now, new = fit["current_fit"], fit["optimized_fit"]
        print(f"    {fit['items']} training items. "
              + ("Result: the current weights (already optimal)." if fit["same"] else "Result: new weights."))
        print(f"    current weights     log loss {now['log_loss']:.4f}   RMSE {100 * now['rmse']:.2f}%")
        if not fit["same"]:
            print(f"    optimized weights   log loss {new['log_loss']:.4f}   RMSE {100 * new['rmse']:.2f}%")
            old, opt = r["weights"], fit["optimized"]
            first = "  ".join(f"{a:.2f}→{b:.2f}" for a, b in zip(old[:4], opt[:4]))
            print(f"    first stability in days after Again / Hard / Good / Easy:  {first}")
            print(f"    optimized: {' '.join(f'{w:.4f}' for w in opt)}")
    print(f"    current:   {' '.join(f'{w:.4f}' for w in r['weights'])}")

    print(f"\nWorkload by desired retention (Anki's simulator, {SIM_DAYS} days, the mean of {SIM_RUNS} runs; "
          "suspended cards are not simulated)")
    for sim in r["simulations"]:
        extra = (f"plus {sim['new_per_day']} new cards a day, the pace of the last 30 days"
                 if sim["new_per_day"] else "no new cards")
        print(f"  The {c['active']} cards in review now, {extra}:")
        if "error" in sim:
            print(f"    The simulator refused: {sim['error']}")
            continue
        print("    desired  reviews/day  min/day  cards remembered  reviews   time")
        for row in sim["rows"]:
            here = math.isclose(row["desired_retention"], s["desired_retention"], abs_tol=1e-6)
            change = ("    now     now" if here else
                      f"{row['reviews_change']:>+7.0%} {row['minutes_change']:>+7.0%}")
            print(f"    {row['desired_retention']:<7.2f}  {row['reviews_per_day']:>11}  {row['minutes_per_day']:>7}  "
                  f"{row['memorized']:>16}  {change}")


# --- commands -------------------------------------------------------------------------------------------

def cmd_check(args) -> int:
    try:
        report = build_check(args.profile)
    except (urllib.error.URLError, ConnectionError, TimeoutError) as exc:
        print(f"Can't reach Anki ({exc}). {unreachable('check your FSRS settings')}", file=sys.stderr)
        return 2
    except RuntimeError as exc:  # the add-on refused a call
        print(f"Anki reported an error: {exc}", file=sys.stderr)
        return 1
    print_check(report)
    return write_json(args, report)


def cmd_optimize(args) -> int:
    ensure_runtime(str(Path(__file__).resolve()))  # the `anki` package of the installed Anki.app, through uv
    with tempfile.TemporaryDirectory() as tmp:
        col = open_copy(collection_path(args.profile), Path(tmp))
        try:
            report = build_optimize(col)
        finally:
            col.close(downgrade=False)
    print_optimize(report)
    return write_json(args, report)


def write_json(args, report: dict) -> int:
    if args.json:
        args.json.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"\nJSON: {args.json}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", help="Anki profile name (default: the only profile with a collection)")
    ap.add_argument("--json", type=Path, help="also write the whole report to this JSON file")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="desired against true retention, the workload, the flags (Anki running)")
    sub.add_parser("optimize", help="the optimizer as a dry run and the simulator, on a private copy")
    args = ap.parse_args()
    return {"check": cmd_check, "optimize": cmd_optimize}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
