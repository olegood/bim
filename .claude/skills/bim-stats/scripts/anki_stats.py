#!/usr/bin/env python3
"""Read-only progress report for the cards of one Anki deck: reviews, true retention, lapses, time spent, card
counts by state, the meta:: queue, and a breakdown by topic:: and bloom::, each against the period before.

Two sources, both read-only:
- the AnkiMCP add-on for card states and tags (cards_stats) and for note counts (find_notes, tag_list);
- the review log, which no add-on tool returns: the script copies the collection file to a temporary folder, reads
  its `revlog` table with sqlite3, and deletes the copy. The copy holds every card, so it never enters the repo.

The numbers follow Anki's own Stats screen (deck selected, not the whole collection):
- an Anki day ends at the collection's rollover hour (Preferences → Review → Next day starts at);
- "last N days" is today's Anki day and the N-1 before it, as in the True Retention table;
- reviews count every answer (learning, relearning, young, mature, filtered), as in the Reviews graph;
- true retention counts answers on cards with an interval of a day or more, and leaves out answers in a filtered
  deck that doesn't reschedule (a cram).

Usage (from the repo root, Anki running):
    python3 .claude/skills/bim-stats/scripts/anki_stats.py                          # last 7 days, deck default
    python3 .claude/skills/bim-stats/scripts/anki_stats.py --days 30
    python3 .claude/skills/bim-stats/scripts/anki_stats.py --query 'tag:topic::kafka' --depth 2
    python3 .claude/skills/bim-stats/scripts/anki_stats.py --json out.json          # the whole report as JSON too

A run over the whole `default` deck also writes the day's snapshot, reports/stats/YYYY-MM-DD.json, with the 7-day
and the 30-day window whatever --days says, so snapshots stay comparable. A run with --query or another --deck
prints its report and writes no snapshot.

Exit code 0 when the run finishes, 1 when Anki rejects the deck or the search, 2 when Anki can't be reached.
Standard library only.
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import tempfile
import urllib.error
from datetime import date, datetime, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
SNAPSHOT_DIR = REPO / "reports" / "stats"
PRESET = REPO / "backup" / "anki-default-preset.json"
sys.dont_write_bytecode = True  # no __pycache__ in scripts/
sys.path.insert(0, str(REPO / "scripts"))
from anki_mcp import call, collection_path, copy_collection, unreachable  # noqa: E402  (the shared Anki helpers)

DAY = 86400
MATURE = 21                 # Anki: a review card with an interval of 21+ days is mature
HOME_DECK = "default"       # the snapshot's scope
SNAPSHOT_WINDOWS = (7, 30)  # the windows every snapshot holds
DEFAULT_ROLLOVER = 4        # Anki's own default when the collection doesn't set one
DELETE_PREFIX = "meta::delete-candidate"
LEARN, REVIEW, RELEARN, FILTERED, MANUAL, RESCHEDULED = range(6)  # revlog.type
KINDS = ("learn", "relearn", "young", "mature", "filtered")
COUNTERS = ("answers", *KINDS, "time_ms", "young_passed", "young_failed", "mature_passed", "mature_failed",
            "lapses", "started", "added")


# --- AnkiMCP ---------------------------------------------------------------------------------------

def count(query: str) -> int:
    return call("find_notes", {"query": query, "limit": 1})["total"]


def find_all(query: str) -> list[int]:
    ids, offset = [], 0
    while True:
        page = call("find_notes", {"query": query, "limit": 500, "offset": offset})
        ids += page["noteIds"]
        if not page.get("hasMore"):
            return ids
        offset += 500


def all_cards(deck: str) -> list[dict]:
    """Every card whose home is the deck (a card sitting in a filtered deck included): cid, nid, tags, type,
    queue, ivl."""
    cards, offset = [], 0
    while True:
        page = call("cards_stats", {"deck": deck, "limit": 1000, "offset": offset})
        cards += page["cards"]
        if not page.get("hasMore"):
            return cards
        offset += 1000


# --- the review log ---------------------------------------------------------------------------------

def next_day_start(rollover: int, now: datetime | None = None) -> int:
    """Epoch seconds at which the current Anki day ends (the next rollover hour, local time)."""
    now = now or datetime.now()
    cut = now.replace(hour=rollover, minute=0, second=0, microsecond=0)
    if now >= cut:
        cut += timedelta(days=1)
    return int(cut.timestamp())


def read_revlog(profile: str | None, days_back: int) -> tuple[int, int, list[tuple]]:
    """(rollover hour, end of today's Anki day, review-log rows of the last days_back Anki days).

    Rows are (id, cid, ease, lastIvl, factor, time, type). Read from a private copy of the collection, which is
    deleted before this returns. A copy taken in the middle of a write can be unreadable, so it is retried."""
    path = collection_path(profile)
    for attempt in range(3):
        with tempfile.TemporaryDirectory() as tmp:
            db = sqlite3.connect(str(copy_collection(path, Path(tmp))))
            try:
                row = db.execute("SELECT val FROM config WHERE key = 'rollover'").fetchone()
                rollover = int(json.loads(row[0])) if row else DEFAULT_ROLLOVER
                end = next_day_start(rollover)
                rows = db.execute("SELECT id, cid, ease, lastIvl, factor, time, type FROM revlog WHERE id > ?",
                                  ((end - days_back * DAY) * 1000,)).fetchall()
                return rollover, end, rows
            except sqlite3.DatabaseError:
                if attempt == 2:
                    raise
            finally:
                db.close()
    raise AssertionError("unreachable")


# --- counting ---------------------------------------------------------------------------------------

def blank() -> dict:
    return dict.fromkeys(COUNTERS, 0)


def tally(m: dict, row: tuple) -> None:
    """Add one review-log row to a counter, by Anki's rules (rslib: stats/graphs/reviews.rs and retention.rs)."""
    _, _, ease, last, factor, ms, kind = row
    if kind in (MANUAL, RESCHEDULED):  # a reset, a set due date, a reschedule: no answer was given
        return
    m["answers"] += 1
    m["time_ms"] += ms
    if kind == LEARN:
        m["learn"] += 1
        if last == 0:  # the first answer on a new card, or on a card that was reset
            m["started"] += 1
    elif kind == RELEARN:
        m["relearn"] += 1
    elif kind == FILTERED:
        m["filtered"] += 1
    else:
        m["mature" if last >= MATURE else "young"] += 1
        if ease == 1:
            m["lapses"] += 1
    # True retention: not a cram (a filtered deck that doesn't reschedule logs factor 0), and only cards with an
    # interval of a day or more (a negative lastIvl is a learning step in seconds).
    if (kind != FILTERED or factor != 0) and (kind == REVIEW or last <= -DAY or last >= 1):
        age = "mature" if last >= MATURE else "young"
        m[f"{age}_{'failed' if ease == 1 else 'passed'}"] += 1


def finish(m: dict, days: set[int] | None = None) -> dict:
    """A counter as it is reported: seconds, and the retention ratio with its counts."""
    passed = m["young_passed"] + m["mature_passed"]
    failed = m["young_failed"] + m["mature_failed"]
    out = {k: m[k] for k in COUNTERS if k != "time_ms"}
    out["time_s"] = round(m["time_ms"] / 1000)
    out["graded"] = passed + failed
    out["retention"] = round(passed / (passed + failed), 4) if passed + failed else None
    if days is not None:
        out["days_studied"] = len(days)
    return out


def card_state(card: dict) -> str:
    """One of Anki's card-count states (Stats → Card Counts, with 'Separate suspended/buried cards' on)."""
    queue, kind = card["queue"], card["type"]
    if queue == -1:
        return "suspended"
    if queue in (-2, -3):
        return "buried"
    if queue == 0:
        return "new"
    if queue == 2:
        return "mature" if (card.get("ivl") or 0) >= MATURE else "young"
    return "relearning" if kind == 3 else "learning"


def topic_groups(tags: list[str], depth: int) -> set[str]:
    """The topic:: tags of a card cut to `depth` levels below topic:: (1 = the root, topic::kafka)."""
    found = {"::".join(t.split("::")[:depth + 1]) for t in tags if t.startswith("topic::")}
    return found or {"(no topic::)"}


def bloom_groups(tags: list[str]) -> set[str]:
    return {t for t in tags if t.startswith("bloom::")} or {"(no bloom::)"}


def measure(cards: list[dict], rows: list[tuple], end: int, windows: tuple[int, ...], depth: int) -> dict:
    """Totals and the topic/bloom breakdowns for each window, current period and the one before."""
    by_cid = {c["cid"]: c for c in cards}
    groups = {c["cid"]: (topic_groups(c["tags"], depth), bloom_groups(c["tags"])) for c in cards}

    def slots() -> dict:
        return {n: {"current": blank(), "previous": blank()} for n in windows}

    totals = slots()
    studied = {n: {"current": set(), "previous": set()} for n in windows}
    topics: dict[str, dict] = {}
    blooms: dict[str, dict] = {}

    def periods(secs: int):
        """(window, 'current' | 'previous') for each window the moment falls in."""
        back = end - secs
        for n in windows:
            if back < n * DAY:
                yield n, "current"
            elif back < 2 * n * DAY:
                yield n, "previous"

    def each_counter(cid: int, n: int, which: str):
        yield totals[n][which]
        for name in groups[cid][0]:
            yield topics.setdefault(name, {"cards": blank_cards(), "windows": slots()})["windows"][n][which]
        for name in groups[cid][1]:
            yield blooms.setdefault(name, {"cards": blank_cards(), "windows": slots()})["windows"][n][which]

    for row in rows:
        cid = row[1]
        if cid not in by_cid:  # another deck, out of the search, or a card deleted since
            continue
        secs = row[0] // 1000
        for n, which in periods(secs):
            for m in each_counter(cid, n, which):
                tally(m, row)
            if row[6] not in (MANUAL, RESCHEDULED):
                studied[n][which].add((end - secs) // DAY)

    states = blank_cards()
    for card in cards:
        cid, state = card["cid"], card_state(card)
        add_card(states, state)
        for name in groups[cid][0]:
            add_card(topics.setdefault(name, {"cards": blank_cards(), "windows": slots()})["cards"], state)
        for name in groups[cid][1]:
            add_card(blooms.setdefault(name, {"cards": blank_cards(), "windows": slots()})["cards"], state)
        for n, which in periods(cid // 1000):  # a card's id is the moment it was created
            for m in each_counter(cid, n, which):
                m["added"] += 1

    def done(group: dict) -> dict:
        return {"cards": group["cards"],
                "windows": {str(n): {w: finish(m) for w, m in pair.items()} for n, pair in group["windows"].items()}}

    return {
        "cards": states,
        "windows": {str(n): {w: finish(m, studied[n][w]) for w, m in pair.items()} for n, pair in totals.items()},
        "by_topic": {name: done(g) for name, g in sorted(topics.items())},
        "by_bloom": {name: done(g) for name, g in sorted(blooms.items())},
    }


def blank_cards() -> dict:
    return dict.fromkeys(("total", "active", "new", "learning", "relearning", "young", "mature", "suspended",
                          "buried"), 0)


def add_card(counts: dict, state: str) -> None:
    counts["total"] += 1
    counts[state] += 1
    if state not in ("suspended", "buried"):
        counts["active"] += 1


def meta_queue(cards: list[dict]) -> dict:
    """Notes per meta:: tag: in the whole collection (the queue bim-fix works through) and among these cards."""
    in_scope: dict[str, set[int]] = {}
    for card in cards:
        for tag in card["tags"]:
            if tag.startswith("meta::"):
                in_scope.setdefault(tag, set()).add(card["nid"])
    listed = {t for t in call("tag_list")["tags"] if t.startswith("meta::")} | set(in_scope)
    tags = {}
    for tag in sorted(listed):
        everywhere = count(f'"tag:{tag}" -"tag:{tag}::*"')  # this tag itself, not the tags below it
        if everywhere or tag in in_scope:
            tags[tag] = {"collection": everywhere, "scope": len(in_scope.get(tag, ()))}

    everyone = set().union(*in_scope.values())
    doomed = set().union(*(nids for tag, nids in in_scope.items() if tag.startswith(DELETE_PREFIX)))
    return {
        "collection": {"notes": count("tag:meta::*"),
                       "to_fix": count(f"tag:meta::* -tag:{DELETE_PREFIX}"),
                       "delete_candidates": count(f"tag:{DELETE_PREFIX}")},
        "scope": {"notes": len(everyone), "to_fix": len(everyone - doomed), "delete_candidates": len(doomed)},
        "tags": tags,
    }


# --- snapshots --------------------------------------------------------------------------------------

def desired_retention() -> float | None:
    try:
        return json.loads(PRESET.read_text(encoding="utf-8"))["preset"]["desiredRetention"]
    except (OSError, ValueError, KeyError):
        return None


def earlier_snapshot(today: date, days: int) -> dict | None:
    """The snapshot to compare card counts with: the latest one at least `days` old, else the oldest earlier one."""
    found = []
    for path in SNAPSHOT_DIR.glob("*.json"):
        try:
            day = date.fromisoformat(path.stem)
        except ValueError:
            continue
        if day < today:
            found.append((day, path))
    if not found:
        return None
    old_enough = [f for f in found if f[0] <= today - timedelta(days=days)]
    _, path = max(old_enough) if old_enough else min(found)
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def build(deck: str, query: str | None, days: int, depth: int, profile: str | None) -> tuple[dict, dict | None]:
    """(the report for --days, the day's snapshot or None when the scope isn't the whole home deck)."""
    cards = all_cards(deck)
    if query:
        keep = set(find_all(f'"deck:{deck}" ({query})'))
        cards = [c for c in cards if c["nid"] in keep]
    whole = not query and deck == HOME_DECK
    windows = tuple(sorted({days, *SNAPSHOT_WINDOWS})) if whole else (days,)

    rollover, end, rows = read_revlog(profile, 2 * max(windows))
    measured = measure(cards, rows, end, windows, depth)
    today = date.fromtimestamp(end - DAY)  # the Anki day that is running now
    head = {
        "date": today.isoformat(),
        "generated": datetime.now().astimezone().isoformat(timespec="seconds"),
        "deck": deck,
        "query": query,
        "rollover_hour": rollover,
        "day_ends": end,
        "desired_retention": desired_retention(),
        "leeches": len({c["nid"] for c in cards if "leech" in c["tags"]}),  # Anki's own tag, see Leech Protocol
        "meta": meta_queue(cards),
    }

    def view(data: dict, keep: tuple[int, ...], levels: int) -> dict:
        def cut(group: dict) -> dict:
            return {name: {"cards": g["cards"], "windows": {str(n): g["windows"][str(n)] for n in keep}}
                    for name, g in group.items()}

        return {**head,
                "topic_depth": levels,
                "cards": data["cards"],
                "windows": {str(n): data["windows"][str(n)] for n in keep},
                "by_topic": cut(data["by_topic"]),
                "by_bloom": cut(data["by_bloom"])}

    report = {**view(measured, (days,), depth), "days": days, "compared_with": None}
    snapshot = None
    if whole:
        # The snapshot never depends on the arguments: both standard windows, topics by root.
        by_root = measured if depth == 1 else measure(cards, rows, end, SNAPSHOT_WINDOWS, 1)
        snapshot = {"_about": "bim-stats snapshot of the default deck. Windows are the last N Anki days ending on "
                              "`date`, and the N days before. Written by anki_stats.py; not committed.",
                    **view(by_root, SNAPSHOT_WINDOWS, 1)}
        before = earlier_snapshot(today, days)
        if before:
            report["compared_with"] = {"date": before.get("date"), "cards": before.get("cards"),
                                       "leeches": before.get("leeches"),
                                       "meta": {k: before.get("meta", {}).get(k) for k in ("collection", "scope")}}
    return report, snapshot


# --- output -----------------------------------------------------------------------------------------

def dur(seconds: int) -> str:
    hours, minutes = divmod(round(seconds / 60), 60)
    return f"{hours}h {minutes:02d}m" if hours else f"{minutes}m"


def pct(m: dict, age: str | None = None) -> str:
    ages = (age,) if age else ("young", "mature")
    passed = sum(m[f"{a}_passed"] for a in ages)
    total = passed + sum(m[f"{a}_failed"] for a in ages)
    return f"{100 * passed / total:.1f}% ({passed}/{total})" if total else "–"


def was(cur: int, prev: int) -> str:
    return f"(was {prev}, {cur - prev:+d})"


def print_report(r: dict) -> None:
    days = r["days"]
    cur, prev = (r["windows"][str(days)][w] for w in ("current", "previous"))
    end = date.fromisoformat(r["date"])
    start = end - timedelta(days=days - 1)
    scope = f"deck {r['deck']}" + (f", {r['query']}" if r["query"] else "")
    print(f"bim-stats: {scope}")
    span = "day" if days == 1 else f"{days} days"
    print(f"Last {span} ({start} to {end}) against the {span} before "
          f"({start - timedelta(days=days)} to {start - timedelta(days=1)}). "
          f"An Anki day ends at {r['rollover_hour']:02d}:00.")

    if not r["cards"]["total"]:
        print("\nNo cards in this scope: check the deck name and the search.")
        return

    print(f"\nReviews            {cur['answers']:>6}  {was(cur['answers'], prev['answers'])}")
    for kind, label in (("learn", "learning"), ("relearn", "relearning"), ("young", "young"), ("mature", "mature"),
                        ("filtered", "filtered (cram)")):
        print(f"  {label:<17}{cur[kind]:>6}  (was {prev[kind]})")
    per = f", {cur['time_s'] / cur['answers']:.1f} s/answer" if cur["answers"] else ""
    print(f"Time spent         {dur(cur['time_s']):>6}  (was {dur(prev['time_s'])}){per}")
    print(f"Days studied       {str(cur['days_studied']) + '/' + str(days):>6}  "
          f"(was {prev['days_studied']}/{days})")
    target = f"   desired: {r['desired_retention']:.0%}" if r.get("desired_retention") else ""
    print(f"True retention     {pct(cur)}  (was {pct(prev)}){target}")
    print(f"  young            {pct(cur, 'young')}  (was {pct(prev, 'young')})")
    print(f"  mature           {pct(cur, 'mature')}  (was {pct(prev, 'mature')})")
    print(f"Lapses             {cur['lapses']:>6}  {was(cur['lapses'], prev['lapses'])}")
    print(f"New cards started  {cur['started']:>6}  {was(cur['started'], prev['started'])}")
    print(f"Cards added        {cur['added']:>6}  {was(cur['added'], prev['added'])}")

    c = r["cards"]
    print(f"\nCards now: {c['total']} = {c['active']} active (new {c['new']}, learning {c['learning']}, "
          f"relearning {c['relearning']}, young {c['young']}, mature {c['mature']}), "
          f"{c['suspended']} suspended, {c['buried']} buried")
    print(f"Leeches: {r['leeches']} notes tagged leech")
    m = r["meta"]
    print(f"meta:: queue: {m['collection']['to_fix']} notes to fix and {m['collection']['delete_candidates']} "
          f"delete candidates in the collection; {m['scope']['to_fix']} and {m['scope']['delete_candidates']} "
          f"in this scope")
    whole = r["query"] is None and r["deck"] == HOME_DECK
    for tag, n in sorted(m["tags"].items(), key=lambda kv: -kv[1]["collection"]):
        if whole or n["scope"]:  # a narrowed run lists only the tags its own cards carry
            print(f"  {tag:<38}{n['collection']:>5}  ({n['scope']} in this scope)")

    then = r.get("compared_with")
    if then and then.get("cards"):
        old, old_meta = then["cards"], (then.get("meta") or {}).get("collection") or {}
        parts = [f"{k} {c[k] - old.get(k, 0):+d}" for k in ("total", "active", "new", "young", "mature", "suspended")]
        if then.get("leeches") is not None:
            parts.append(f"leeches {r['leeches'] - then['leeches']:+d}")
        if old_meta:
            parts += [f"meta:: to fix {m['collection']['to_fix'] - old_meta.get('to_fix', 0):+d}",
                      f"delete candidates "
                      f"{m['collection']['delete_candidates'] - old_meta.get('delete_candidates', 0):+d}"]
        print(f"Since the snapshot of {then['date']}: " + ", ".join(parts))
    elif whole:
        print("No earlier snapshot to compare card counts with.")

    for title, key in ((f"By topic (level {r['topic_depth']})", "by_topic"), ("By bloom", "by_bloom")):
        table = r[key]
        rows = []
        for name, g in table.items():
            now, before = (g["windows"][str(days)][w] for w in ("current", "previous"))
            if now["answers"] or before["answers"]:
                rows.append((name, g["cards"], now, before))
        rows.sort(key=lambda x: (-x[2]["answers"], -x[3]["answers"], x[0]))
        print(f"\n{title}; the period before in brackets")
        if not rows:
            print("  no reviews in either period")
        lines = [("", "active/all", "reviews", "true retention", "lapses", "time")]
        for name, cards, now, before in rows:
            lines.append((name, f"{cards['active']}/{cards['total']}",
                          f"{now['answers']} ({before['answers']})",
                          f"{pct(now)} ({pct(before).split(' ')[0]})",
                          f"{now['lapses']} ({before['lapses']})",
                          f"{dur(now['time_s'])} ({dur(before['time_s'])})"))
        widths = [max(len(line[i]) for line in lines) for i in range(len(lines[0]))]
        for line in lines if rows else ():
            print("  " + "  ".join(cell.ljust(w) for cell, w in zip(line, widths)).rstrip())
        idle = len(table) - len(rows)
        if idle:
            print(f"  … {idle} more with no reviews in either period (--json lists them)")
    if whole:
        print("\nA card with tags under two topics counts in both rows, so the rows can add up to more than the "
              "totals.")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--days", type=int, default=7, help="length of the period in Anki days (default: 7)")
    ap.add_argument("--deck", default=HOME_DECK, help=f"deck to report on (default: {HOME_DECK})")
    ap.add_argument("--query", help="Anki search that narrows the deck, e.g. 'tag:topic::kafka'")
    ap.add_argument("--depth", type=int, default=1, help="levels below topic:: in the topic breakdown (default: 1)")
    ap.add_argument("--profile", help="Anki profile name (default: the only profile with a collection)")
    ap.add_argument("--json", type=Path, help="also write the whole report to this JSON file")
    ap.add_argument("--no-snapshot", action="store_true", help="don't write reports/stats/YYYY-MM-DD.json")
    args = ap.parse_args()
    if args.days < 1 or args.depth < 1:
        ap.error("--days and --depth must be 1 or more")
    try:
        report, snapshot = build(args.deck, args.query, args.days, args.depth, args.profile)
    except (urllib.error.URLError, ConnectionError, TimeoutError) as exc:
        print(f"Can't reach Anki ({exc}). {unreachable('report your stats')}", file=sys.stderr)
        return 2
    except RuntimeError as exc:  # the add-on refused a call: a deck that doesn't exist, a search it can't parse
        print(f"Anki reported an error: {exc}", file=sys.stderr)
        return 1
    print_report(report)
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
