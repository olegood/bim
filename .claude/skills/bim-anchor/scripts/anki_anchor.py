#!/usr/bin/env python3
"""Read-only report on the notes tagged `anchor`: which ones are at risk (`lapsed`), and the facts an audit of the
tag starts from (`audit`).

Three sources, all read-only:
- the AnkiMCP add-on's find_notes and notes_info for the anchors, their tags, and their text;
- its get_card_memory_state for each card's state, interval, lapses, and FSRS stability;
- the review log, which no add-on tool returns, through the shared read_revlog(): a private copy of the collection
  file, deleted before the call returns.

Estimated recall is not computed here. Each note is placed in a band with Anki's own `prop:r<…` search, so the
bands are the ones the browser shows.

`lapsed` lists, worst first:
- anchors answered Again in the window: a lapse (a review card answered Again; `held` is the interval it had), or
  Again in a filtered deck (a cram or an anchor drill, which may leave no trace on the card);
- anchors that lapsed earlier and have not recovered: FSRS stability still below the longest interval the card
  held before a lapse;
- repeat lapsers: Anki's `leech` tag, or 3 or more lapses;
- anchors past their interval and not reviewed, by recall band: where recall is falling;
- how many anchors are out of review (suspended or buried) or not started.

`audit` prints the size of the set (and what changed since the last snapshot), the notes per topic, bloom level,
and source, the tags that hold several anchors, the same risk counts, and what is already queued. With --json it
also writes every anchor with its full text, for the audit to read. A run over every anchor saves the day's
snapshot, reports/anchor/YYYY-MM-DD.json (IDs and numbers, no card text).

Usage (from the repo root, Anki running):
    python3 .claude/skills/bim-anchor/scripts/anki_anchor.py lapsed                     # the last 7 days
    python3 .claude/skills/bim-anchor/scripts/anki_anchor.py lapsed --days 30
    python3 .claude/skills/bim-anchor/scripts/anki_anchor.py lapsed --query 'tag:topic::git'
    python3 .claude/skills/bim-anchor/scripts/anki_anchor.py audit --json out.json      # the facts and every anchor

Exit code 0 when the run finishes, 1 when Anki rejects a call or a search, 2 when Anki can't be reached. Changes
nothing in Anki. Standard library only.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.error
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
SNAPSHOT_DIR = REPO / "reports" / "anchor"
PRESET = REPO / "backup" / "anki-default-preset.json"
sys.dont_write_bytecode = True  # no __pycache__ in scripts/
sys.path.insert(0, str(REPO / "scripts"))
from anki_mcp import DAY, call, read_revlog, unreachable  # noqa: E402  (the shared Anki helpers)

TAG = "anchor"
HOME_DECK = "default"
DELETE_PREFIX = "meta::delete-candidate"
LEARN, REVIEW, RELEARN, FILTERED, MANUAL, RESCHEDULED = range(6)  # revlog.type
REVLOG_COLUMNS = "id, cid, ease, ivl, lastIvl, type"
WINDOW = {"lapsed": 7, "audit": 30}  # days: the weekly check and the monthly audit
REPEAT = 3             # lapses that make a repeat lapser (Anki's leech threshold is in the deck options)
BANDS = (0.7, 0.8, 0.9)  # recall bands below the desired retention
FALLBACK_RETENTION = 0.9
CROWDED = 4            # anchors on one topic:: tag before the tag is listed as crowded
LIMIT = 15             # rows per list in the text report; the JSON always holds every row
BATCH = 100


# --- AnkiMCP ---------------------------------------------------------------------------------------

def find_all(query: str) -> list[int]:
    ids, offset = [], 0
    while True:
        page = call("find_notes", {"query": query, "limit": 500, "offset": offset})
        ids += page["noteIds"]
        if not page.get("hasMore"):
            return ids
        offset += 500


def count(query: str) -> int:
    return call("find_notes", {"query": query, "limit": 1})["total"]


def notes_info(nids: list[int], full: bool) -> list[dict]:
    """The anchors' tags, card IDs, and text: the whole fields for an audit, else the start of the Front."""
    out = []
    for i in range(0, len(nids), BATCH):
        args: dict = {"notes": nids[i:i + BATCH]}
        if not full:
            args.update(include_fields=["Front"], excerpt_chars=300)
        out += call("notes_info", args)["notes"]
    return out


def memory_states(cids: list[int]) -> dict[int, dict]:
    out = {}
    for i in range(0, len(cids), BATCH):
        for card in call("get_card_memory_state", {"card_ids": cids[i:i + BATCH]})["cards"]:
            out[card["card_id"]] = card
    return out


def desired_retention() -> float:
    try:
        return float(json.loads(PRESET.read_text(encoding="utf-8"))["preset"]["desiredRetention"])
    except (OSError, ValueError, KeyError, TypeError):
        return FALLBACK_RETENTION


# --- reading -----------------------------------------------------------------------------------------

def plain(value: str, width: int = 60) -> str:
    """A field as one line of text: no tags, no entities, cut to width."""
    text = re.sub(r"<[^>]*>?", " ", value or "")
    text = " ".join(html.unescape(text).split())
    return text if len(text) <= width else text[:width - 1].rstrip() + "…"


def first_field(note: dict) -> str:
    fields = note.get("fields") or {}
    if "Front" in fields:
        return fields["Front"]["value"]
    ordered = sorted(fields.values(), key=lambda f: f.get("order", 0))
    return ordered[0]["value"] if ordered else ""


def history(rows: list[tuple], end: int, today: date, days: int) -> dict:
    """What one card's review-log rows say, counted from its last reset (a reset card starts a new life)."""
    start = 0
    for i, (_, _, _, ivl, _, kind) in enumerate(rows):
        if kind == MANUAL and ivl == 0:
            start = i + 1
    lapses, drills, last, held = [], [], None, 0
    for rid, _, ease, ivl, last_ivl, kind in rows[start:]:
        if kind in (MANUAL, RESCHEDULED):  # a set due date, a reschedule: no answer was given
            continue
        ago = (end - rid // 1000) // DAY
        day = (today - timedelta(days=ago)).isoformat()
        last = day
        if kind == REVIEW and ease == 1:
            lapses.append({"date": day, "days_ago": ago, "from": last_ivl})
            held = max(held, last_ivl)
        elif kind == FILTERED and ease == 1:
            drills.append({"date": day, "days_ago": ago})
    return {"last_answer": last,
            "lapse_log": lapses,
            "drill_fails": drills,
            "held": held,  # the longest interval (days) the card had when it lapsed
            "window_lapses": [x for x in lapses if x["days_ago"] < days],
            "window_drill_fails": [x for x in drills if x["days_ago"] < days]}


def band_labels(edges: list[float]) -> list[str]:
    """The recall bands, lowest first: '<0.70', '0.70-0.80', …, '>=0.95'."""
    return ([f"<{edges[0]:.2f}"] + [f"{a:.2f}-{b:.2f}" for a, b in zip(edges, edges[1:])]
            + [f">={edges[-1]:.2f}"])


def band_of(nid: int, below: dict[float, set[int]]) -> int:
    """The index of the recall band that Anki's own searches put the note in (0 is the lowest)."""
    edges = sorted(below)
    return next((i for i, edge in enumerate(edges) if nid in below[edge]), len(edges))


def load(mode: str, scope: str | None, days: int, profile: str | None) -> dict:
    base = f"tag:{TAG}" + (f" ({scope})" if scope else "")
    notes = [n for n in notes_info(find_all(base), full=(mode == "audit"))
             if TAG in {t.lower() for t in n["tags"]}]  # tag:anchor also matches anchor::…, which is another tag
    desired = desired_retention()
    edges = sorted({*(b for b in BANDS if b < desired), desired})
    labels = band_labels(edges)
    head = {"mode": mode, "query": base, "days": days, "desired_retention": desired, "notes": len(notes)}
    if not notes:
        return {**head, "cards": 0, "rows": []}

    cids = [c for n in notes for c in n["cards"]]
    states = memory_states(cids)
    below = {edge: set(find_all(f"{base} prop:r<{edge}")) for edge in edges}
    filtered = set(find_all(f"{base} deck:filtered"))
    outside = set(find_all(f'{base} -"deck:{HOME_DECK}"'))

    rollover, end, log = read_revlog(profile, None, REVLOG_COLUMNS)
    today = date.fromtimestamp(end - DAY)  # the Anki day that is running now
    wanted, by_card = set(cids), defaultdict(list)
    for row in log:
        if row[1] in wanted:
            by_card[row[1]].append(row)

    rows = []
    for note in notes:
        nid, tags = note["noteId"], note["tags"]
        low = {t.lower() for t in tags}
        for cid in note["cards"]:
            st = states.get(cid) or {}
            hist = history(by_card.get(cid, []), end, today, days)
            kind, queue = st.get("type", "?"), str(st.get("queue", "?"))
            stability, in_cram = st.get("stability"), nid in filtered
            over = None
            if kind == "review" and not in_cram and st.get("elapsed_days") is not None:
                over = st["elapsed_days"] - st["interval"]  # a filtered deck holds its own due date: no figure
            started = kind in ("review", "relearning")
            band = band_of(nid, below) if started else None
            row = {
                "nid": nid, "cid": cid,
                "front": plain(first_field(note)),
                "model": note.get("modelName"),
                "tags": tags,
                "topics": sorted(t for t in tags if t.startswith("topic::")),
                "meta": sorted(t for t in tags if t.startswith("meta::")),
                "state": kind,
                "queue": queue,
                "suspended": queue == "suspended",
                "buried": "buried" in queue,
                "in_filtered_deck": in_cram,
                "outside_default": nid in outside,
                "interval": st.get("interval"),
                "stability": round(stability, 1) if stability is not None else None,
                "difficulty": round(st["difficulty"], 2) if st.get("difficulty") is not None else None,
                "lapses": st.get("lapses", 0),
                "leech": "leech" in low,
                "delete_candidate": any(t.startswith(DELETE_PREFIX) for t in low),
                "recall": labels[band] if started else None,
                "recall_band": band,  # 0 is the lowest band
                "days_past_interval": over,
                **hist,
            }
            row["lapsed_in_window"] = bool(hist["window_lapses"] or hist["window_drill_fails"])
            row["not_recovered"] = bool(started and hist["lapse_log"] and not row["lapsed_in_window"]
                                        and stability is not None and stability < hist["held"])
            row["repeat"] = bool(row["leech"] or row["lapses"] >= REPEAT)
            row["recall_falling"] = bool(over is not None and over > 0 and nid in below[desired])
            row["at_risk"] = any(row[k] for k in ("lapsed_in_window", "not_recovered", "repeat", "recall_falling"))
            if mode == "audit":
                row["fields"] = {name: f["value"] for name, f in (note.get("fields") or {}).items()}
            rows.append(row)

    return {**head,
            "cards": len(rows),
            "date": today.isoformat(),
            "generated": datetime.now().astimezone().isoformat(timespec="seconds"),
            "rollover_hour": rollover,
            "window": {"from": (today - timedelta(days=days - 1)).isoformat(), "to": today.isoformat()},
            "home_deck_notes": count(f'"deck:{HOME_DECK}"'),
            "recall_bands": labels,
            "rows": rows}


# --- lists -------------------------------------------------------------------------------------------

def lists(rows: list[dict]) -> dict[str, list[dict]]:
    def latest(r: dict) -> int:
        return min(x["days_ago"] for x in r["window_lapses"] + r["window_drill_fails"])

    return {
        "lapsed": sorted((r for r in rows if r["lapsed_in_window"]),
                         key=lambda r: (latest(r), -len(r["window_lapses"]), r["nid"])),
        "not_recovered": sorted((r for r in rows if r["not_recovered"]),
                                key=lambda r: (r["stability"] / r["held"], r["nid"])),
        "repeat": sorted((r for r in rows if r["repeat"]), key=lambda r: (-r["lapses"], r["nid"])),
        "recall_falling": sorted((r for r in rows if r["recall_falling"]),
                                 key=lambda r: (r["recall_band"], -r["days_past_interval"], r["nid"])),
    }


def summary(rows: list[dict], found: dict[str, list[dict]]) -> dict:
    states = Counter("suspended" if r["suspended"] else "buried" if r["buried"] else
                     "new" if r["state"] == "new" else "in review" for r in rows)
    return {"states": dict(states),
            "at_risk": sum(r["at_risk"] for r in rows),
            **{name: len(found[name]) for name in found},
            "recall": dict(Counter(r["recall"] for r in rows if r["recall"])),
            "leeches": sum(r["leech"] for r in rows),
            "delete_candidates": sorted({r["nid"] for r in rows if r["delete_candidate"]}),
            "queued": sorted({r["nid"] for r in rows if r["meta"]}),
            "outside_default": sorted({r["nid"] for r in rows if r["outside_default"]}),
            "not_xbasic": sorted({r["nid"] for r in rows if r["model"] != "xbasic"})}


def breakdown(rows: list[dict]) -> dict:
    """Notes per topic root, per topic area (two levels), per bloom level, per source, and the crowded tags."""
    notes = {r["nid"]: r for r in rows}
    roots, areas, tags, bloom, source = Counter(), Counter(), Counter(), Counter(), Counter()
    for r in notes.values():
        parts = [t.split("::") for t in r["topics"]]
        roots.update({p[1] for p in parts if len(p) > 1})
        areas.update({"::".join(p[1:3]) for p in parts if len(p) > 2})
        tags.update(r["topics"])
        bloom.update(t for t in r["tags"] if t.startswith("bloom::"))
        source.update(t for t in r["tags"] if t.startswith("source::"))
    return {"by_root": dict(roots.most_common()), "by_area": dict(areas.most_common()),
            "by_bloom": dict(bloom.most_common()), "by_source": dict(source.most_common()),
            "crowded_tags": {t: n for t, n in tags.most_common() if n >= CROWDED}}


# --- snapshots ---------------------------------------------------------------------------------------

def earlier_snapshot(today: str) -> dict | None:
    """The latest snapshot from before today."""
    found = sorted(p for p in SNAPSHOT_DIR.glob("????-??-??.json") if p.stem < today)
    for path in reversed(found):
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
    return None


def make_snapshot(report: dict) -> dict:
    notes = {}
    for r in report["rows"]:
        notes.setdefault(str(r["nid"]), {"front": None, "topics": r["topics"], "cards": []})["cards"].append(
            {"cid": r["cid"], "state": r["state"], "suspended": r["suspended"], "stability": r["stability"],
             "lapses": r["lapses"]})
    for n in notes.values():
        del n["front"]  # IDs and numbers only: no card text leaves Anki for this file
    return {"_about": "bim-anchor snapshot: the notes tagged anchor on `date`, with each card's state, FSRS "
                      "stability, and lapses. Written by anki_anchor.py audit; not committed.",
            "date": report["date"], "generated": report["generated"], "count": len(notes),
            "by_root": report["breakdown"]["by_root"], "notes": notes}


def compare(report: dict, before: dict | None) -> dict | None:
    if not before:
        return None
    fronts = {str(r["nid"]): r["front"] for r in report["rows"]}
    now, then = set(fronts), set(before.get("notes", {}))
    return {"date": before.get("date"), "count": before.get("count"),
            "added": [{"nid": int(n), "front": fronts[n]} for n in sorted(now - then)],
            "removed": sorted(int(n) for n in then - now)}


# --- output ------------------------------------------------------------------------------------------

def days_text(value: float | None) -> str:
    if value is None:
        return "–"
    return f"{value:.1f}d" if value < 10 else f"{value:.0f}d"


def when(events: list[dict]) -> str:
    last = max(events, key=lambda x: x["date"])["date"][5:]
    return last if len(events) == 1 else f"{last} x{len(events)}"


def state_text(r: dict) -> str:
    return "suspended" if r["suspended"] else "buried" if r["buried"] else r["state"]


def table(title: str, rows: list[dict], columns: list[tuple], limit: int, note: str = "") -> None:
    print(f"\n{title}: {len(rows)}" + (f"  ({note})" if note and rows else ""))
    if not rows:
        return
    shown = rows if not limit else rows[:limit]
    cells = [[str(get(r)) for _, get in columns] for r in shown]
    widths = [max(len(name), *(len(c[i]) for c in cells)) for i, (name, _) in enumerate(columns)]
    last = len(columns) - 1
    for line in ([name for name, _ in columns], *cells):
        print("  " + "  ".join(c if i == last else c.ljust(widths[i]) for i, c in enumerate(line)).rstrip())
    if len(rows) > len(shown):
        print(f"  … and {len(rows) - len(shown)} more (--limit 0, or the JSON)")


def print_head(r: dict, s: dict) -> None:
    scope = "" if r["query"] == f"tag:{TAG}" else f", {r['query']}"
    cards = "" if r["cards"] == r["notes"] else f" ({r['cards']} cards)"
    print(f"bim-anchor {r['mode']}: {r['notes']} anchor notes{cards}{scope}")
    span = "day" if r["days"] == 1 else f"{r['days']} days"
    print(f"Window: the last {span} ({r['window']['from']} to {r['window']['to']}). An Anki day ends at "
          f"{r['rollover_hour']:02d}:00. Desired retention: {r['desired_retention']:.0%}.")
    print("\nCards by state:  " + "  ·  ".join(f"{name} {s['states'].get(name, 0)}"
                                               for name in ("in review", "suspended", "buried", "new")))


def print_risk(r: dict, s: dict, found: dict[str, list[dict]], limit: int) -> None:
    rows = r["rows"]
    out = [x for x in rows if x["suspended"] or x["buried"]]
    if out:
        late = sum(1 for x in out if (x["days_past_interval"] or 0) > 0)
        print(f"Out of review: {len(out)} of {len(rows)} cards are suspended or buried, and {late} of them are "
              "past their interval: no review is coming for them.")
    print("Estimated recall (Anki's prop:r):  "
          + "  ·  ".join(f"{b}: {s['recall'].get(b, 0)}" for b in r["recall_bands"]))
    print(f"At risk: {s['at_risk']} of {len(rows)} cards are in at least one list below.")

    table(f"Answered Again in the last {r['days']} days", found["lapsed"], [
        ("note", lambda x: x["nid"]),
        ("lapsed", lambda x: when(x["window_lapses"]) if x["window_lapses"] else "–"),
        ("held", lambda x: f"{max(e['from'] for e in x['window_lapses'])}d" if x["window_lapses"] else "–"),
        ("in a drill", lambda x: when(x["window_drill_fails"]) if x["window_drill_fails"] else "–"),
        ("stability", lambda x: days_text(x["stability"])),
        ("state", state_text),
        ("question", lambda x: x["front"]),
    ], limit)
    table("Lapsed earlier, not recovered", found["not_recovered"], [
        ("note", lambda x: x["nid"]),
        ("last lapse", lambda x: x["lapse_log"][-1]["date"]),
        ("held", lambda x: f"{x['held']}d"),
        ("stability", lambda x: days_text(x["stability"])),
        ("recall", lambda x: x["recall"] or "–"),
        ("state", state_text),
        ("question", lambda x: x["front"]),
    ], limit, "stability is still below the longest interval the card held before a lapse")
    table("Repeat lapsers", found["repeat"], [
        ("note", lambda x: x["nid"]),
        ("lapses", lambda x: x["lapses"]),
        ("leech", lambda x: "leech" if x["leech"] else "–"),
        ("stability", lambda x: days_text(x["stability"])),
        ("state", state_text),
        ("question", lambda x: x["front"]),
    ], limit, f"Anki's leech tag, or {REPEAT}+ lapses")
    table("Recall falling", found["recall_falling"], [
        ("note", lambda x: x["nid"]),
        ("recall", lambda x: x["recall"]),
        ("past interval", lambda x: f"{x['days_past_interval']}d"),
        ("stability", lambda x: days_text(x["stability"])),
        ("state", state_text),
        ("question", lambda x: x["front"]),
    ], limit, "past the interval, not reviewed, recall below the desired retention")


def print_counter(title: str, counts: dict, total: int, limit: int) -> None:
    print(f"\n{title}")
    items = list(counts.items())
    shown = items if not limit else items[:limit]
    width = max(len(name) for name, _ in shown)
    for name, n in shown:
        print(f"  {name.ljust(width)}  {n:4}  {100 * n / total:3.0f}%")
    if len(items) > len(shown):
        print(f"  … and {len(items) - len(shown)} more (--limit 0, or the JSON)")


def print_audit(r: dict, s: dict, limit: int) -> None:
    b, home, change = r["breakdown"], r["home_deck_notes"], r["compared_with"]
    print(f"\nSize: {r['notes']} anchor notes, {100 * r['notes'] / home:.1f}% of the {home} notes in "
          f"{HOME_DECK}." if home else f"\nSize: {r['notes']} anchor notes.")
    if r["query"] != f"tag:{TAG}":
        print("A narrowed run: no snapshot is read or written.")
    elif change is None:
        print("No earlier snapshot: nothing to compare the size with yet.")
    else:
        print(f"Since the snapshot of {change['date']} ({change['count']} notes): "
              f"+{len(change['added'])} −{len(change['removed'])}.")
        for item in change["added"][:limit or None]:
            print(f"  + {item['nid']}  {item['front']}")
        if change["removed"]:
            print("  − no longer anchors (or deleted): " + ", ".join(map(str, change["removed"])))
    for title, key in (("By topic", "by_root"), ("By area (two levels)", "by_area"),
                       ("By bloom level", "by_bloom"), ("By source", "by_source")):
        if b[key]:
            print_counter(title, b[key], r["notes"], limit)
        if key == "by_root" and len(b[key]) > 1:
            print("  (a note with tags under two topics counts in both rows)")
    if b["crowded_tags"]:
        print_counter(f"Tags with {CROWDED}+ anchors", b["crowded_tags"], r["notes"], limit)
    print(f"\nHealth, the last {r['days']} days: answered Again {s['lapsed']}  ·  not recovered "
          f"{s['not_recovered']}  ·  repeat lapsers {s['repeat']} (leeches {s['leeches']})  ·  recall falling "
          f"{s['recall_falling']}")
    for label, key in (("Already in bim-fix's queue (a meta:: tag)", "queued"),
                       ("Marked as delete candidates", "delete_candidates"),
                       (f"Outside {HOME_DECK}", "outside_default"), ("Not xbasic", "not_xbasic")):
        if s[key]:
            print(f"{label}: {len(s[key])}: " + ", ".join(map(str, s[key][:10]))
                  + (" …" if len(s[key]) > 10 else ""))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=("lapsed", "audit"))
    ap.add_argument("--days", type=int, help="the window in Anki days (default: 7 for lapsed, 30 for audit)")
    ap.add_argument("--query", help="Anki search that narrows the anchors, e.g. 'tag:topic::git'")
    ap.add_argument("--limit", type=int, default=LIMIT, help=f"rows per list, 0 for all (default: {LIMIT})")
    ap.add_argument("--profile", help="Anki profile name (default: the only profile with a collection)")
    ap.add_argument("--json", type=Path, help="also write every row to this JSON file (audit: with the card text)")
    ap.add_argument("--no-snapshot", action="store_true", help="audit: don't write reports/anchor/YYYY-MM-DD.json")
    args = ap.parse_args()
    days = WINDOW[args.mode] if args.days is None else args.days
    if days < 1 or args.limit < 0:
        ap.error("--days must be 1 or more, and --limit 0 or more")
    try:
        report = load(args.mode, args.query, days, args.profile)
    except (urllib.error.URLError, ConnectionError, TimeoutError) as exc:
        print(f"Can't reach Anki ({exc}). {unreachable('check your anchor cards')}", file=sys.stderr)
        return 2
    except RuntimeError as exc:  # the add-on refused a call: a search it can't parse, FSRS turned off
        print(f"Anki reported an error: {exc}", file=sys.stderr)
        return 1
    if not report["rows"]:
        print(f"No note matches {report['query']}: nothing carries the anchor tag in this scope.")
        return 0

    found = lists(report["rows"])
    report["summary"] = s = summary(report["rows"], found)
    report["lists"] = {name: [r["nid"] for r in rows] for name, rows in found.items()}
    whole = not args.query
    snapshot = None
    if args.mode == "audit":
        report["breakdown"] = breakdown(report["rows"])
        report["compared_with"] = compare(report, earlier_snapshot(report["date"])) if whole else None
        snapshot = make_snapshot(report) if whole else None

    print_head(report, s)
    if args.mode == "lapsed":
        print_risk(report, s, found, args.limit)
    else:
        print_audit(report, s, args.limit)
    if snapshot and not args.no_snapshot:
        SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
        path = SNAPSHOT_DIR / f"{snapshot['date']}.json"
        path.write_text(json.dumps(snapshot, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"\nSnapshot: {path.relative_to(REPO)}")
    if args.json:
        args.json.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"JSON: {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
