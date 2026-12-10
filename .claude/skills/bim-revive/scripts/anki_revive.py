#!/usr/bin/env python3
"""Bring a topic's suspended cards back into study a day's batch at a time: measure the topic, work out what fits
today, record the batch before anything changes, and check the result afterwards.

This script makes no write to Anki. It reads, writes the record and the progress file, and prints the calls to
make; Claude makes them with the add-on's tools (card_unsuspend, and card_suspend for an undo), and `verify` reads
the result back, inside the batch and outside it.

Sources, all read-only:
- the AnkiMCP add-on's find_notes, for the notes a search matches;
- a private copy of the collection file, for every card's deck, queue, due day, interval, flag, FSRS memory state,
  and last answer, every note's tags, and the review log. Anki's `is:due` and `prop:due` skip suspended cards, so
  a suspended card's due day can only be read there. Each read is checked against find_notes and refused when the
  two disagree;
- bim-fix's budget script, for how many new cards today has room for.

Which suspended cards come back. Only cards in `default`, and never these, which are held and named with the
command that deals with them: a deletion candidate (meta::delete-candidate), a red flag without that tag, a note
in an open bim-review batch, any other meta:: tag (the fix resets the card anyway), Anki's `leech` tag, and a card
that never consolidated (in learning with 3 or more lapses).

The order. Anchors first. Then the tiers of the revival's goal, when it has one; they are kept in the record and
nowhere else. Inside a tier: started cards that are not yet due (they cost nothing today, and waiting only makes
them late), then overdue cards, the best remembered first. Never-studied cards follow, in the order of the map in
topic/, once the started cards of their tier and of the tiers before it are back.

Recall. A started card's recall now is worked out from its FSRS stability, its decay, and the time since its last
answer, with FSRS's forgetting curve, as Anki's own `prop:r` search does, and checked against that search. The
add-on's get_card_memory_state returns another number (0.58 where Anki says 0.77, for a card far past its due
day), so it is not used.

The day's amount. The room for overdue cards is the user's usual day (the median of graded answers per study day
over the last 30 days, at least 10) less what is due now, and at most 50 cards that cost a review. An overdue card
costs one answer plus its chance of being forgotten. The room for never-studied cards is bim-fix's budget for the
day. One batch per Anki day, unless the user asks for more.

The record is backup/revive-log/<name>.json (not committed; IDs and numbers, no card text): the scope, the goal
and its tiers, and every batch with its cards. The progress file is reports/revive/<name>.md, written from the
record. `undo` suspends again only the cards a batch brought back that have not been answered since, and never an
anchor.

Usage (from the repo root, Anki running):
    anki_revive.py status                               # the revivals, from their records
    anki_revive.py start git --query 'tag:topic::git' --dry-run        # measure: what is there to bring back?
    anki_revive.py start git --query 'tag:topic::git' [--goal '…' --date 2027-02-01 --tiers tiers.json]
    anki_revive.py today git --out batch.json           # progress, and today's batch with its token
    anki_revive.py record git --preview batch.json      # writes the batch into the record, prints the calls
    anki_revive.py verify git                           # after the calls: is everything as expected?
    anki_revive.py undo git [D03]                       # what taking a batch back would change, and a token
    anki_revive.py undo git D03 --token <token>         # records the undo, prints the calls; then verify git
    anki_revive.py intent git --goal '…' --tiers tiers.json            # change the order of what is left
    anki_revive.py close git                            # every card is back, or --as-is

Exit code 0 when the command finishes, 1 when something is refused or doesn't match, 2 when Anki can't be reached.
Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.error
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
LOG_DIR = REPO / "backup" / "revive-log"
REPORT_DIR = REPO / "reports" / "revive"
REVIEWS = REPO / "reports" / "review"
PRESET = REPO / "backup" / "anki-default-preset.json"
BUDGET = REPO / ".claude" / "skills" / "bim-fix" / "scripts" / "groom_budget.py"
sys.dont_write_bytecode = True  # no __pycache__ in scripts/
sys.path.insert(0, str(REPO / "scripts"))
import lint_taxonomy  # noqa: E402  (the taxonomy parser: the order of the map)
from anki_mcp import (DAY, DEFAULT_ROLLOVER, call, collection_path, copy_collection,  # noqa: E402
                      next_day_start, unreachable)

SCRIPT = ".claude/skills/bim-revive/scripts/anki_revive.py"
HOME_DECK = "default"
ANCHOR = "anchor"
LEECH = "leech"
META = "meta::"
DELETE_PREFIX = "meta::delete-candidate"
SUSPENDED = -1
NEW, LEARNING, REVIEW, RELEARNING = range(4)  # cards.type
RED = 1
GRADED = (0, 1, 2)   # revlog.type: learning, review, relearning. Not a cram (3), a reset or a reschedule (4, 5)
WINDOW = 30          # days of answers the usual day is read from
MIN_DAYS = 5         # study days in the window below which the usual day is not trusted
FLOOR = 10           # answers a day a revival may always count on
CEILING = 50         # cards that cost a review, per batch (docs/ANKI_RECOVERY.md: batches of 50)
FSRS5_DECAY = 0.5    # the curve's decay for a card that stores none (Anki's own fallback)
UNSTABLE = 3         # lapses that make a card still in learning "never consolidated" (the doc's Mode 2)
CHUNK = 200          # IDs per call: short enough to copy into a tool call without a slip
INLINE = 20000       # characters of calls printed at once; a longer list is printed in slices with `calls`
LIMIT = 20           # rows per list in the text output; the list file holds every row
BANDS = (0.9, 0.7, 0.5)

HELD = {  # why a suspended card is not brought back, and what deals with it ({q} is the scope's search)
    "candidate": ("deletion candidates", "browse tag:meta::delete-candidate: delete or keep each note by hand"),
    "red": ("red-flagged without the tag", '/bim-check "{q} flag:1 -tag:meta::delete-candidate"'),
    "review": ("in an open review batch", "/bim-review {names}"),
    "fix": ("wait for a fix (a meta:: tag)", '/bim-fix "{q} is:suspended tag:meta -tag:meta::delete-candidate"'),
    "leech": ("leeches", '/bim-check "{q} tag:leech"'),
    "unstable": ("never consolidated (in learning, 3+ lapses)", "/bim-check nid:{nids}"),
}
MATRIX = {  # docs/ANKI_RECOVERY.md › The Recovery Matrix
    ("short", "high"): "Clear-and-Continue", ("short", "medium"): "Clear-and-Continue",
    ("short", "low"): "Selective Reset", ("medium", "high"): "Selective Reset",
    ("medium", "medium"): "Selective Reset", ("medium", "low"): "Rebuild-from-Cram",
    ("long", "high"): "Selective Reset", ("long", "medium"): "Rebuild-from-Cram", ("long", "low"): "Full Reset",
}


class Fail(Exception):
    """The command can't go on. The message is for the user."""


# --- reading Anki ----------------------------------------------------------------------------------

def chunks(seq: list, size: int):
    for i in range(0, len(seq), size):
        yield seq[i:i + size]


def find_all(query: str) -> list[int]:
    ids, offset = [], 0
    while True:
        page = call("find_notes", {"query": query, "limit": 500, "offset": offset})
        ids += page["noteIds"]
        if not page.get("hasMore"):
            return ids
        offset += 500


def day_number(created: int, minutes_west: int | None, rollover: int, now: datetime) -> int:
    """Anki's day number: today's local date less the date the collection was created, read in the time zone it
    was created in (`creationOffset`, minutes west of UTC), and one less before the rollover hour."""
    zone = timezone(timedelta(minutes=-minutes_west)) if minutes_west is not None else None
    born = datetime.fromtimestamp(created, zone).date()
    days = (now.date() - born).days
    return days if now.hour >= rollover else days - 1


def snapshot(profile: str | None, since_ms: int | None = None) -> dict:
    """Every note's tags, every card's state, and the review log since `since_ms` or the usual-day window,
    whichever is earlier, from a private copy of the collection file.

    The copy is deleted before this returns. One taken in the middle of a write can be unreadable: retried."""
    path = collection_path(profile)
    for attempt in range(3):
        with tempfile.TemporaryDirectory() as tmp:
            db = sqlite3.connect(str(copy_collection(path, Path(tmp))))
            try:
                now = datetime.now()
                created = db.execute("SELECT crt FROM col").fetchone()[0]
                config = dict(db.execute("SELECT key, val FROM config WHERE key IN ('rollover', 'creationOffset')"))
                rollover = int(json.loads(config["rollover"])) if "rollover" in config else DEFAULT_ROLLOVER
                west = int(json.loads(config["creationOffset"])) if "creationOffset" in config else None
                end = next_day_start(rollover, now)
                decks = {did: name.replace("\x1f", "::") for did, name in db.execute("SELECT id, name FROM decks")}
                notes = {nid: {"tags": tags.split(), "front": str(sfld)}
                         for nid, tags, sfld in db.execute("SELECT id, tags, sfld FROM notes")}
                cards, by_note = {}, defaultdict(list)
                for cid, nid, did, odid, queue, ctype, due, odue, ivl, lapses, flags, data in db.execute(
                        "SELECT id, nid, did, odid, queue, type, due, odue, ivl, lapses, flags, data FROM cards "
                        "ORDER BY id"):
                    try:
                        state = json.loads(data) if data else {}
                    except ValueError:
                        state = {}
                    home = odid or did  # a card in a filtered deck keeps its home deck in odid, its due in odue
                    cards[cid] = {"cid": cid, "nid": nid, "deck": decks.get(home, str(home)), "filtered": bool(odid),
                                  "queue": queue, "type": ctype, "due": odue if odid else due, "ivl": ivl,
                                  "lapses": lapses, "flag": flags & 7, "last": state.get("lrt"),
                                  "s": state.get("s"), "decay": state.get("decay")}
                    by_note[nid].append(cid)
                window = (end - (WINDOW + 1) * DAY) * 1000
                since = min(window, since_ms) if since_ms else window
                log = db.execute("SELECT id, cid, ease, type, time FROM revlog WHERE id > ? ORDER BY id",
                                 (since,)).fetchall()
                return {"today": day_number(created, west, rollover, now), "end": end, "now": int(now.timestamp()),
                        "day": (now - timedelta(hours=rollover)).date().isoformat(), "notes": notes, "cards": cards,
                        "by_note": dict(by_note), "log": log}
            except sqlite3.DatabaseError:
                if attempt == 2:
                    raise
            finally:
                db.close()
    raise AssertionError("unreachable")


def has_tag(tags: list[str], tag: str) -> bool:
    """Whether the note carries the tag or a child of it, as Anki's tag: search reads it."""
    want = tag.casefold()
    return any(t.casefold() == want or t.casefold().startswith(want + "::") for t in tags)


def is_anchor(tags: list[str]) -> bool:
    return any(t.casefold() == ANCHOR for t in tags)


def is_candidate(tags: list[str]) -> bool:
    return any(t.casefold().startswith(DELETE_PREFIX) for t in tags)


def suspended(card: dict) -> bool:
    return card["queue"] == SUSPENDED


def scope_search(nids: list[int], query: str | None) -> list[str]:
    """Searches that cover the notes: the scope's own search, or the note IDs in chunks."""
    return [f"({query})"] if query else ["nid:" + ",".join(map(str, part)) for part in chunks(sorted(nids), CHUNK)]


def disagreements(snap: dict, nids: list[int], query: str | None) -> list[str]:
    """Where the add-on and the copy differ on these notes: suspension, the deletion tag, and the day number."""
    out = []
    mine = set(nids)
    checks = [("suspended", "is:suspended",
               lambda n: any(suspended(snap["cards"][c]) for c in snap["by_note"].get(n, []))),
              ("deletion candidate", f'"tag:{DELETE_PREFIX}"', lambda n: is_candidate(snap["notes"][n]["tags"]))]
    for label, term, test in checks:
        live: set[int] = set()
        for scope in scope_search(nids, query):
            live |= set(find_all(f"{scope} {term}"))
        copy = {n for n in mine if test(n)}
        if live & mine != copy:
            out.append(f"{label}: {', '.join(map(str, sorted((live & mine) ^ copy)[:5]))}")
    probe = next((c for c in snap["cards"].values() if c["queue"] == REVIEW and not c["filtered"]), None)
    if probe:  # one card in review says whether the day number is Anki's
        days = probe["due"] - snap["today"]
        if call("find_notes", {"query": f"cid:{probe['cid']} prop:due={days}", "limit": 1})["total"] != 1:
            out.append(f"the day number ({snap['today']}) is not Anki's")
    return out


def read_state(profile: str | None, query: str | None = None, nids: list[int] | None = None,
               since_ms: int | None = None) -> tuple[dict, list[int]]:
    """(a snapshot that Anki itself confirms for the notes, the notes). Raises Fail when the two keep disagreeing."""
    diff: list[str] = []
    for attempt in range(3):
        found = find_all(query) if query else list(nids or [])
        snap = snapshot(profile, since_ms)
        missing = [n for n in found if n not in snap["notes"]]
        if not query:  # a note deleted since is no disagreement: the caller says what became of it
            found, missing = [n for n in found if n in snap["notes"]], []
        diff = [f"not in the copy: {', '.join(map(str, missing[:5]))}"] if missing \
            else disagreements(snap, found, query)
        if not diff:
            return snap, found
        time.sleep(1)
    raise Fail("Anki and the copy of its collection file disagree (" + "; ".join(diff[:4]) + "). A change may be "
               "in flight: nothing was recorded. Run the command again; if it repeats, close Anki's Browse "
               "window and try once more.")


def recall(card: dict, snap: dict) -> float | None:
    """The card's recall now by FSRS's forgetting curve, as Anki's `prop:r` search works it out: from the stability
    and decay stored on the card and the time since its last answer. None where the card has no memory state."""
    if not card["s"]:
        return None
    decay = card["decay"] or FSRS5_DECAY
    if card["last"]:
        days = max(0, snap["now"] - card["last"]) / DAY
    else:
        days = max(0, snap["today"] - (card["due"] - card["ivl"]))
    return (1 + (0.9 ** (-1 / decay) - 1) * days / card["s"]) ** -decay


def recall_check(snap: dict, rows: list[dict], query: str) -> int:
    """How many started cards Anki's own search puts on the other side of 0.9. More than a few means the curve
    above is no longer Anki's."""
    live = set(find_all(f"({query}) is:suspended -is:new prop:r<0.9"))
    off = 0
    for r in rows:
        if r["state"] == "started" and r["r"] is not None and abs(r["r"] - 0.9) > 0.005:
            off += (r["nid"] in live) != (r["r"] < 0.9) and len(snap["by_note"][r["nid"]]) == 1
    return off


def open_reviews() -> dict[int, str]:
    """note → the bim-review that still has it in a batch it has not applied. A rewrite there resets the card."""
    out: dict[int, str] = {}
    for path in sorted(REVIEWS.glob("*/review.json")):
        try:
            review = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if review.get("closed"):
            continue
        for b in review.get("batches", []):
            if b.get("status") not in ("applied", "left"):
                for key in b.get("keys", []):
                    if isinstance(key, int) or str(key).isdigit():
                        out.setdefault(int(key), review.get("slug", path.parent.name))
    return out


# --- the map, and the goal's tiers ------------------------------------------------------------------

def tag_order() -> dict[str, int]:
    """Each topic:: tag's place in topic/: file by file, line by line. A parent takes its first child's place."""
    order: dict[str, int] = {}
    i = 0
    for path in sorted(lint_taxonomy.TOPIC_DIR.glob("*.md")):
        for line in path.read_text(encoding="utf-8").splitlines():
            m = lint_taxonomy.TAG_RE.match(line.strip())
            if not m:
                continue
            i += 1
            parts = m.group(1).split("::")
            for k in range(2, len(parts) + 1):
                order.setdefault("::".join(parts[:k]), i)
    return order


def read_tiers(path: Path, order: dict[str, int]) -> list[dict]:
    """The goal's tiers from a file: [{"name", "why", "tags": [topic:: tags from topic/]}], most important first."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise Fail(f"Can't read the tiers file {path}: {exc}")
    if not isinstance(raw, list) or not raw:
        raise Fail("The tiers file is a list of {\"name\", \"why\", \"tags\"}, most important first.")
    tiers, unknown = [], []
    for i, t in enumerate(raw, 1):
        tags = [str(x).strip() for x in (t.get("tags") or [])] if isinstance(t, dict) else []
        if not tags:
            raise Fail(f"Tier {i} names no tags.")
        unknown += [x for x in tags if x not in order]
        tiers.append({"name": str(t.get("name") or f"Tier {i}"), "why": str(t.get("why") or ""), "tags": tags})
    if unknown:
        raise Fail("Not in topic/: " + ", ".join(sorted(set(unknown))[:8]) + ". A tier holds only tags a file in "
                   "topic/ defines: never a guessed one.")
    return tiers


def tier_names(intent: dict) -> list[str]:
    """The stages of the order: anchors, the goal's tiers, and everything else."""
    tiers = intent.get("tiers") or []
    return ["Anchors"] + [t["name"] for t in tiers] + ["The rest" if tiers else "The topic"]


def tier_of(tags: list[str], intent: dict) -> int:
    if is_anchor(tags):
        return 0
    tiers = intent.get("tiers") or []
    for i, t in enumerate(tiers, 1):
        if any(has_tag(tags, tag) for tag in t["tags"]):
            return i
    return len(tiers) + 1


# --- the scope's cards ------------------------------------------------------------------------------

def classify(snap: dict, nids: list[int], intent: dict, reviews: dict[int, str]) -> list[dict]:
    """Every card of the scope with its state: `active`, `elsewhere` (another deck), `held` (and why), or to
    bring back: `started` or `new`."""
    out = []
    for nid in nids:
        tags = snap["notes"][nid]["tags"]
        for cid in snap["by_note"].get(nid, []):
            c = snap["cards"][cid]
            row = {"cid": cid, "nid": nid, "anchor": is_anchor(tags), "tier": tier_of(tags, intent),
                   "deck": c["deck"], "why": None}
            if not suspended(c):
                row["state"] = "active"
            elif c["deck"].casefold() != HOME_DECK:
                row["state"] = "elsewhere"
            elif is_candidate(tags):
                row.update(state="held", why="candidate")
            elif c["flag"] == RED:
                row.update(state="held", why="red")
            elif nid in reviews:
                row.update(state="held", why="review", review=reviews[nid])
            elif any(t.casefold().startswith(META) for t in tags):
                row.update(state="held", why="fix")
            elif any(t.casefold() == LEECH for t in tags):
                row.update(state="held", why="leech")
            elif c["type"] in (LEARNING, RELEARNING) and c["lapses"] >= UNSTABLE:
                row.update(state="held", why="unstable")
            elif c["type"] == NEW:
                row["state"] = "new"
            else:
                row["state"] = "started"
                # a card in learning has a clock time as its due, not a day: it is due the moment it returns
                row["due_in"] = c["due"] - snap["today"] if c["type"] == REVIEW else 0
                row["ivl"] = c["ivl"]
            out.append(row)
    return out


def relearn_steps() -> int:
    try:
        return max(1, len(json.loads(PRESET.read_text(encoding="utf-8"))["preset"]["lapse"]["delays"]))
    except (OSError, ValueError, KeyError, TypeError):
        return 1


def cost(row: dict, steps: int) -> float:
    """The answers a started card is expected to need on the day it returns."""
    if row["due_in"] > 0:
        return 0.0
    r = row.get("r")
    return 1 + (1 - r if r is not None else 1) * steps


def home_tag(tags: list[str], order: dict[str, int]) -> int:
    return min((order.get(t, 10 ** 8) for t in tags if t.startswith("topic::")), default=10 ** 8)


def queues(rows: list[dict], snap: dict, order: dict[str, int]) -> tuple[list[dict], list[dict]]:
    """(the started cards, the never-studied cards), each in the order they come back."""
    started = sorted((r for r in rows if r["state"] == "started"),
                     key=lambda r: (r["tier"], r["due_in"] <= 0, -(r["r"] if r.get("r") is not None else -1),
                                    r["cid"]))
    fresh = sorted((r for r in rows if r["state"] == "new"),
                   key=lambda r: (r["tier"], home_tag(snap["notes"][r["nid"]]["tags"], order), r["nid"], r["cid"]))
    return started, fresh


# --- the load ---------------------------------------------------------------------------------------

def usual_day(snap: dict) -> dict:
    """The median of graded answers per study day over the window, today left out, and today's own count."""
    per_day: Counter = Counter()
    seconds = []
    for rid, _, ease, kind, taken in snap["log"]:
        if kind not in GRADED or not ease:
            continue
        ago = (snap["end"] - rid // 1000 - 1) // DAY
        if ago <= WINDOW:
            per_day[ago] += 1
            seconds.append(taken / 1000)
    days = [n for ago, n in per_day.items() if ago >= 1]
    median = statistics.median(days) if days else 0
    trusted = len(days) >= MIN_DAYS
    return {"usual": max(FLOOR, round(median)) if trusted else FLOOR, "median": median, "study_days": len(days),
            "trusted": trusted, "answered_today": per_day[0],
            "seconds": round(statistics.mean(seconds), 1) if seconds else None}


def due_now(snap: dict) -> int:
    """Cards waiting for an answer today, in every deck: reviews due or overdue, and cards in learning."""
    n = 0
    for c in snap["cards"].values():
        if c["queue"] == REVIEW or c["queue"] == 3:  # 3: learning that crossed a day
            n += c["due"] <= snap["today"]
        elif c["queue"] == LEARNING:
            n += 1
    return n


def steady(cards: list[dict]) -> float:
    """Reviews a day these cards ask for once they are on their schedule: the sum of 1/interval."""
    return sum(1 / max(c["ivl"] or 1, 1) for c in cards)


def new_room() -> dict:
    """bim-fix's budget for today: how many new cards the queue has room for, and why."""
    try:
        done = subprocess.run([sys.executable, str(BUDGET), "--json"], capture_output=True, text=True, timeout=180)
        if done.returncode == 0:
            return json.loads(done.stdout)
        why = (done.stderr.strip().splitlines() or ["no output"])[-1]
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        why = str(exc)
    return {"budget": 0, "daily_cap": 0, "reasons": [f"the budget script failed: {why}"], "failed": True}


# --- the record -------------------------------------------------------------------------------------

def record_path(name: str) -> Path:
    return LOG_DIR / f"{name}.json"


def names() -> list[str]:
    return sorted(p.stem for p in LOG_DIR.glob("*.json"))


def load_record(name: str) -> dict:
    path = record_path(name)
    if not path.exists():
        raise Fail(f"No revival named {name} in {LOG_DIR.relative_to(REPO)}/ (revivals: "
                   f"{', '.join(names()) or 'none'}). Start one: python3 {SCRIPT} start {name} --query '<search>'")
    return json.loads(path.read_text(encoding="utf-8"))


def save_record(record: dict) -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    record_path(record["name"]).write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n",
                                           encoding="utf-8")
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / f"{record['name']}.md").write_text(progress_file(record), encoding="utf-8")


def live(batch: dict) -> list[dict]:
    """The cards a batch brought back and no undo took back."""
    return [c for c in batch["cards"] if not c.get("undone")]


def batch_status(batch: dict) -> str:
    pending = batch.get("pending")
    if pending:
        return "recorded, not verified" if pending["phase"] == "release" else "undo recorded, not verified"
    if not batch.get("applied"):
        return "recorded"
    left = len(live(batch))
    if not left:
        return "undone"
    return "applied" if left == len(batch["cards"]) else f"applied, {len(batch['cards']) - left} taken back"


def first_ms(record: dict) -> int | None:
    stamps = [b["applied_ms"] for b in record["batches"] if b.get("applied_ms")]
    return min(stamps) if stamps else None


def token_of(payload) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:12]


# --- measuring --------------------------------------------------------------------------------------

def band(gap_days: int | None, mean_r: float | None) -> str | None:
    """The cell of the recovery doc's matrix, from the days since the last answer and the estimated recall."""
    if gap_days is None or mean_r is None or gap_days < 14:
        return None
    gap = "short" if gap_days <= 56 else "medium" if gap_days <= 183 else "long"
    kept = "high" if mean_r > 0.7 else "medium" if mean_r >= 0.4 else "low"
    return f"{gap} gap ({gap_days} days), {kept} retention (about {mean_r:.0%}): {MATRIX[(gap, kept)]}"


def answers_since(record: dict, snap: dict) -> None:
    """Per applied batch: how many of its cards were answered since, and how the started ones did at first."""
    graded: dict[int, list[tuple[int, int]]] = defaultdict(list)
    for rid, cid, ease, kind, _ in snap["log"]:
        if kind in GRADED and ease:
            graded[cid].append((rid, ease))
    for b in record["batches"]:
        if not b.get("applied_ms"):
            continue
        got = []
        for c in live(b):  # the card's first answer after the batch came back
            hit = next((x for x in graded.get(c["cid"], []) if x[0] > b["applied_ms"]), None)
            if hit:
                got.append((c, hit))
        started = [(c, hit) for c, hit in got if c["lane"] == "started" and not c.get("free")]
        b["answered"] = len(got)
        b["first"] = {"n": len(started), "right": sum(hit[1] > 1 for _, hit in started),
                      "expected": round(sum(c["r"] for c, _ in started if c.get("r") is not None), 1),
                      "rated": sum(c.get("r") is not None for c, _ in started)}


def measure(record: dict, profile: str | None) -> dict:
    """Everything a run needs, read once: the scope's cards by state, the queues, and the load."""
    snap, nids = read_state(profile, query=record["query"], since_ms=first_ms(record))
    if not nids:
        raise Fail(f"No note matches {record['query']}. Check the tag in Anki's browser, or the topic's root in "
                   "topic/.")
    order = tag_order()
    rows = classify(snap, nids, record.get("intent") or {}, open_reviews())
    started = [r for r in rows if r["state"] == "started"]
    for r in started:
        r["r"] = recall(snap["cards"][r["cid"]], snap)
    steps = relearn_steps()
    for r in started:
        r["cost"] = cost(r, steps)
    lane_a, lane_b = queues(rows, snap, order)
    rated = [r["r"] for r in started if r["r"] is not None]
    lasts = [snap["cards"][r["cid"]]["last"] for r in started if snap["cards"][r["cid"]]["last"]]
    gap = int(snap["now"] - statistics.median(lasts)) // DAY if lasts else None  # the middle card's last answer
    mean_r = statistics.mean(rated) if rated else None
    in_study = [c for c in snap["cards"].values() if c["queue"] == REVIEW]
    answers_since(record, snap)
    return {"snap": snap, "nids": nids, "rows": rows, "lane_a": lane_a, "lane_b": lane_b, "steps": steps,
            "intent": record.get("intent") or {}, "load": {**usual_day(snap), "due_now": due_now(snap)},
            "recall": {"mean": mean_r, "rated": len(rated), "unrated": len(started) - len(rated),
                       "off": recall_check(snap, rows, record["query"]) if rated else 0,
                       "below": {str(b): sum(r < b for r in rated) for b in BANDS}},
            "gap": gap, "matrix": band(gap, mean_r),
            "steady": {"topic": steady(started), "now": steady(in_study)}}


def counts(m: dict) -> dict:
    rows = m["rows"]
    by = Counter(r["state"] for r in rows)
    held = Counter(r["why"] for r in rows if r["state"] == "held")
    back = [r for r in rows if r["state"] in ("started", "new")]
    return {"cards": len(rows), "notes": len(m["nids"]), "active": by["active"],
            "home": sum(r["deck"].casefold() == HOME_DECK for r in rows),
            "started": by["started"], "new": by["new"],
            "free": sum(r["due_in"] > 0 for r in rows if r["state"] == "started"),
            "overdue": sum(r["due_in"] <= 0 for r in rows if r["state"] == "started"),
            "cost": round(sum(r["cost"] for r in rows if r["state"] == "started"), 1),
            "anchors": sum(r["anchor"] for r in back), "held": dict(held),
            "held_anchors": sum(r["anchor"] for r in rows if r["state"] == "held"),
            "elsewhere": dict(Counter(r["deck"] for r in rows if r["state"] == "elsewhere")),
            "tiers": [{"started": sum(r["state"] == "started" and r["tier"] == i for r in rows),
                       "new": sum(r["state"] == "new" and r["tier"] == i for r in rows),
                       "cost": sum(r["cost"] for r in rows if r["state"] == "started" and r["tier"] == i)}
                      for i in range(len(tier_names(m["intent"])))]}


def forecast(c: dict, target: int, new_cap: int, day: str) -> list[dict]:
    """When each stage is back if every day's batch is answered: started cards at the day's room, never-studied
    ones at the new-card cap, a stage's new cards after its started ones and after the stages before it."""
    out, spent, free_from = [], 0.0, 0
    start = date.fromisoformat(day)
    rate = max(1, min(target, CEILING))
    for t in c["tiers"]:
        spent += t["cost"]
        a_days = math.ceil(spent / rate) if spent else 0
        b_days = None
        if t["new"]:
            if new_cap:
                b_days = max(a_days, free_from) + math.ceil(t["new"] / new_cap)
                free_from = b_days
            else:
                b_days = -1  # no room for new cards at today's numbers: no date
        out.append({"started": (start + timedelta(days=max(a_days - 1, 0))).isoformat() if t["started"] else None,
                    "new": None if b_days is None else "" if b_days < 0
                    else (start + timedelta(days=max(b_days - 1, 0))).isoformat()})
    return out


# --- the day's batch --------------------------------------------------------------------------------

def released_today(record: dict, day: str, lane: str | None = None) -> int:
    return sum(1 for b in record["batches"] if b["day"] == day
               for c in live(b) if lane is None or c["lane"] == lane)


def new_today_everywhere(day: str) -> int:
    """Never-studied cards every revival brought back today: they share one day's new-card room."""
    n = 0
    for name in names():
        try:
            n += released_today(json.loads(record_path(name).read_text(encoding="utf-8")), day, "new")
        except (OSError, ValueError, KeyError):
            continue
    return n


def pick(m: dict, room: float, fresh_room: int, ceiling: int) -> list[dict]:
    """Today's batch: the started cards from the front of their queue while the room lasts, then the
    never-studied cards of the stages whose started cards are all back."""
    batch, spent, costly = [], 0.0, 0
    left_by_tier: Counter = Counter(r["tier"] for r in m["lane_a"])
    for r in m["lane_a"]:
        if r["cost"] and (spent + r["cost"] > room + 0.5 or costly >= ceiling):
            break
        spent += r["cost"]
        costly += bool(r["cost"])
        left_by_tier[r["tier"]] -= 1
        batch.append({**r, "lane": "started", "free": not r["cost"]})
    closed = min((t for t, n in left_by_tier.items() if n > 0), default=None)  # the first stage not yet back
    for r in m["lane_b"]:
        if fresh_room <= 0 or costly >= ceiling or (closed is not None and r["tier"] >= closed):
            break
        fresh_room -= 1
        costly += 1
        batch.append({**r, "lane": "new", "free": False})
    return batch


def batch_token(name: str, day: str, cards: list[dict]) -> str:
    return token_of([name, day, sorted((c["cid"], c["lane"]) for c in cards)])


def make_calls(tool: str, cids: list[int]) -> list[dict]:
    expect = ("the count it reports is the number sent, not checked: verify reads the cards back"
              if tool == "card_unsuspend" else None)
    return [{"tool": tool, "expect": expect or f"suspended_count {len(part)}", "args": {"card_ids": part}}
            for part in chunks(sorted(cids), CHUNK)]


def print_calls(name: str, calls: list[dict], first: int = 1, last: int | None = None) -> None:
    last = min(last or len(calls), len(calls))
    lines = [f"{i:>3}. {c['tool']:<15} {json.dumps(c['args'], separators=(',', ':'))}\n"
             f"     expect: {c['expect']}" for i, c in enumerate(calls, 1) if first <= i <= last]
    if not calls:
        print("No call to make: nothing changes in Anki.")
    elif first == 1 and last == len(calls) and sum(map(len, lines)) > INLINE:
        print(f"{len(calls)} calls, too long to print at once. Print them in slices, a few at a time:\n"
              f"  python3 {SCRIPT} calls {name} --from 1 --to 3")
    else:
        print(f"Calls to make with the mcp__anki__ tools, in this order ({first}–{last} of {len(calls)}). Copy "
              "each argument as printed, and stop at the first failure:")
        print("\n".join(lines))
    print(f"Then: python3 {SCRIPT} verify {name}")


def outside(snap: dict, inside: set[int]) -> list[int]:
    """Every suspended card that is not in the batch, so that verify can tell a stray write."""
    return sorted(cid for cid, c in snap["cards"].items() if cid not in inside and suspended(c))


# --- text -------------------------------------------------------------------------------------------

def clip(text: str, width: int) -> str:
    text = " ".join(text.split())
    return text if len(text) <= width else text[:width - 1] + "…"


def held_lines(m: dict, c: dict, query: str) -> list[str]:
    lines = []
    for why, n in sorted(c["held"].items(), key=lambda kv: list(HELD).index(kv[0])):
        label, command = HELD[why]
        rows = [r for r in m["rows"] if r.get("why") == why]
        command = command.format(q=query, names=", ".join(sorted({r.get("review", "") for r in rows})),
                                 nids=",".join(str(r["nid"]) for r in rows[:10]) + (",…" if len(rows) > 10 else ""))
        anchors = sum(r["anchor"] for r in rows)
        lines.append(f"  {n:>4}  {label}" + (f", {anchors} of them anchors" if anchors else "") + f": {command}")
    return lines


def print_measure(record: dict, m: dict, c: dict) -> None:
    load, rec = m["load"], m["recall"]
    intent = record.get("intent") or {}
    print(f"{record['name']} · {record['query']} · Anki day {m['snap']['day']}"
          + (f" · goal: {intent['goal']}" if intent.get("goal") else "")
          + (f" · by {intent['date']}" if intent.get("date") else ""))
    print(f"Scope: {c['notes']} notes, {c['cards']} cards. In study: {c['active']}. To bring back: "
          f"{c['started'] + c['new']} ({c['started']} started: {c['overdue']} overdue, {c['free']} not yet due; "
          f"{c['new']} never studied or reset). Anchors among them: {c['anchors']}.")
    if c["held"]:
        print(f"Held back, suspended ({sum(c['held'].values())}); each line names what deals with them:")
        print("\n".join(held_lines(m, c, record["query"])))
    if c["elsewhere"]:
        decks = ", ".join(f"{name} {n}" for name, n in sorted(c["elsewhere"].items()))
        print(f"Suspended in another deck, not planned here ({decks}): the day's numbers are those of {HOME_DECK}. "
              f"/bim-review deck:<name> brings such a deck into {HOME_DECK}.")
    if c["started"]:
        below = ", ".join(f"{rec['below'][str(b)]} below {b}" for b in BANDS)
        print("Recall of the started cards now, by FSRS: "
              + (f"mean {rec['mean']:.2f}; {below}" if rec["mean"] is not None else "none has a memory state")
              + (f"; {rec['unrated']} without a memory state, counted as forgotten" if rec["unrated"] else "")
              + (f". Half of them were last answered {m['gap']} or more days ago." if m["gap"] is not None
                 else "."))
        if rec["off"]:
            print(f"Recall check: Anki's own search puts {rec['off']} of these cards on the other side of 0.9. "
                  "Read the recall numbers as rough, and say so.")
        if m["matrix"]:
            print(f"The recovery doc's matrix reads this as {m['matrix']}.")
        print(f"Once back and on schedule, these cards ask for about {m['steady']['topic']:.1f} reviews a day, on "
              f"top of the {m['steady']['now']:.1f} of the cards in review now.")
    names_ = tier_names(intent)
    if len(names_) > 2 or c["tiers"][0]["started"] + c["tiers"][0]["new"]:
        print("Order: " + " → ".join(f"{n} ({t['started']} started, {t['new']} new)"
                                      for n, t in zip(names_, c["tiers"]) if t["started"] or t["new"]))
    usual = (f"{load['usual']} answers (the median of {load['study_days']} study days in the last {WINDOW})"
             if load["trusted"] else f"{load['usual']} answers (too few study days in the last {WINDOW} to read "
             f"a usual day from: the floor)")
    print(f"Your usual day: {usual}" + (f", about {load['seconds']:.0f} s each" if load["seconds"] else "")
          + f". Due now, every deck: {load['due_now']}. Answered today: {load['answered_today']}.")


def print_batches(record: dict) -> None:
    """What became of the batches so far: the last one, and how the returned overdue cards did at first answer."""
    done = [b for b in record["batches"] if b.get("applied") and live(b)]
    if not done:
        return
    b = done[-1]
    print(f"Brought back so far: {sum(len(live(x)) for x in done)} cards in {len(done)} batch(es). Last: {b['id']} "
          f"on {b['day']}, {len(live(b))} cards, {b.get('answered', 0)} answered since.")
    firsts = [x["first"] for x in done if x.get("first", {}).get("n")]
    n, right = sum(f["n"] for f in firsts), sum(f["right"] for f in firsts)
    if n:
        rated = all(f["rated"] == f["n"] for f in firsts)
        print(f"The returned overdue cards at their first answer: {right} of {n} right ({right / n:.0%})"
              + (f"; FSRS expected {sum(f['expected'] for f in firsts):.0f}" if rated else "")
              + (". Under 70% on 20 or more answers: more is forgotten than the estimate says, so the recovery "
                 "doc's matrix moves a row down." if n >= 20 and right / n < 0.7 else "."))


def print_forecast(record: dict, c: dict, target: int, cap: int, day: str) -> list[dict]:
    plan = forecast(c, target, cap, day)
    intent = record.get("intent") or {}
    names_ = tier_names(intent)
    parts = []
    for name, t, when in zip(names_, c["tiers"], plan):
        if not (t["started"] or t["new"]):
            continue
        bits = ([f"started by {when['started']}"] if when["started"] else []) + \
               ([f"never studied by {when['new']}" if when["new"] else "never studied: no room for new cards at "
                 "today's numbers"] if when["new"] is not None else [])
        parts.append(f"{name}: " + ", ".join(bits))
    if parts:
        print(f"If each day's batch is answered ({min(target, CEILING)} answers and {cap} new cards a day, as "
              "today): " + "; ".join(parts) + ".")
    if intent.get("date") and intent.get("tiers"):
        last = max((w for when in plan[:len(intent["tiers"]) + 1] for w in (when["started"], when["new"]) if w),
                   default=None)
        if last and last > intent["date"]:
            print(f"That is after {intent['date']}: the goal's tiers are not all back by the date at this pace. "
                  "A higher --pace, fewer tags in the tiers, or the started cards only would fit it.")
        elif last:
            print(f"The goal's tiers are back by {last}, before {intent['date']}.")
    return plan


def progress_file(record: dict) -> str:
    """The progress file. Everything in it comes from the record, so it is never edited by hand."""
    intent = record.get("intent") or {}
    last = record.get("last") or {}
    c = last.get("counts") or {}
    state = f"closed {record['closed']}" if record.get("closed") else "open"
    lines = [f"# {record['title']}", "",
             f"Started {record['created'][:10]} · revival `{record['name']}` · {state} · go on with "
             f"`/bim-revive {record['name']}`", "",
             f"**Scope.** `{record['query']}`, the cards in `{HOME_DECK}`. At the start: {record['start']['cards']} "
             f"cards, {record['start']['active']} in study, {record['start']['back']} to bring back "
             f"({record['start']['started']} started, {record['start']['new']} never studied or reset), "
             f"{record['start']['held']} held back.", ""]
    if intent.get("goal") or intent.get("tiers"):
        lines += ["**Goal.** " + (intent.get("goal") or "an order of your own")
                  + (f", by {intent['date']}" if intent.get("date") else "")
                  + (f". Pace: {intent['pace']} answers a day." if intent.get("pace") else "."), ""]
        if intent.get("tiers"):
            lines += ["| Tier | Why | Tags |", "|------|-----|------|"]
            lines += [f"| {t['name']} | {t['why'] or '—'} | {', '.join(f'`{x}`' for x in t['tags'])} |"
                      for t in intent["tiers"]]
            lines += ["", "The tiers are this revival's order and nothing more: no card and no file in `topic/` "
                      "carries them.", ""]
    lines += ["**The order.** Anchors, then " + ("the tiers, then the rest" if intent.get("tiers") else "the topic")
              + ". In each: started cards that are not yet due, then overdue cards, the best remembered first, "
              "then the never-studied cards in the order of the map.", "",
              "**The day's amount.** Your usual day of answers less what is due now, at most "
              f"{CEILING} cards that cost a review; never-studied cards within `bim-fix`'s budget for the day. One "
              "batch a day. Nothing is unsuspended before you approve the day's batch.", "", "## Progress", ""]
    if c:
        done = sum(len(live(b)) for b in record["batches"] if b.get("applied"))
        lines += [f"As of {last['day']}: {c['active']} of {c['home']} cards in study, {done} brought back by this "
                  f"revival, {c['started'] + c['new']} still to come ({c['overdue']} overdue, {c['free']} not yet "
                  f"due, {c['new']} never studied or reset), {sum(c['held'].values())} held back.", ""]
        if last.get("held"):
            lines += ["Held back, suspended:", ""] + [f"- {line.strip()}" for line in last["held"]] + [""]
        if last.get("forecast"):
            lines += [last["forecast"], ""]
    if record["batches"]:
        lines += ["| Batch | Day | Cards | Not yet due | Overdue | New | Anchors | Status | Answered | Right at "
                  "first |", "|-------|-----|-------|-------------|---------|-----|---------|--------|----------|"
                  "----------------|"]
        for b in record["batches"]:
            cards = b["cards"]
            first = b.get("first") or {}
            right = (f"{first['right']} of {first['n']}"
                     + (f" (expected {first['expected']:.0f})" if first.get("rated") == first["n"] else "")
                     ) if first.get("n") else "—"
            lines.append(
                f"| {b['id']} | {b['day']} | {len(cards)} | {sum(c['lane'] == 'started' and c['free'] for c in cards)} "
                f"| {sum(c['lane'] == 'started' and not c['free'] for c in cards)} "
                f"| {sum(c['lane'] == 'new' for c in cards)} | {sum(c['anchor'] for c in cards)} "
                f"| {batch_status(b)} | {b.get('answered', 0)} of {len(live(b))} | {right} |")
        lines.append("")
    else:
        lines += ["No batch yet.", ""]
    if record.get("result"):
        lines += ["## Result", "", record["result"], ""]
    return "\n".join(lines)


def remember(record: dict, m: dict, c: dict, forecast_line: str | None) -> None:
    """What the progress file shows of this run."""
    record["last"] = {"day": m["snap"]["day"], "counts": c, "held": held_lines(m, c, record["query"]),
                      "forecast": forecast_line}


# --- commands ---------------------------------------------------------------------------------------

def cmd_status(args) -> int:
    if not args.name:
        found = names()
        if not found:
            print(f"No revival yet in {LOG_DIR.relative_to(REPO)}/.")
        for name in found:
            r = json.loads(record_path(name).read_text(encoding="utf-8"))
            done = sum(len(live(b)) for b in r["batches"] if b.get("applied"))
            state = f"closed {r['closed']}" if r.get("closed") else "open"
            left = (r.get("last") or {}).get("counts") or {}
            last = r["batches"][-1] if r["batches"] else None
            print(f"{name:<18} {state:<18} {r['query']}  ·  {done} brought back in {len(r['batches'])} batch(es)"
                  + (f", {left['started'] + left['new']} to come as of {r['last']['day']}" if left else "")
                  + (f"  ·  last batch {last['id']} on {last['day']}: {batch_status(last)}" if last else ""))
        return 0
    record = load_record(args.name)
    m = measure(record, args.profile)
    c = counts(m)
    print_measure(record, m, c)
    print_batches(record)
    for b in record["batches"][-args.limit:]:
        print(f"  {b['id']}  {b['day']}  {len(b['cards'])} cards  {batch_status(b)}  answered "
              f"{b.get('answered', 0)} of {len(live(b))}")
    remember(record, m, c, (record.get("last") or {}).get("forecast"))
    save_record(record)
    print(f"Progress file: {(REPORT_DIR / (record['name'] + '.md')).relative_to(REPO)}")
    return 0


def intent_of(args, order: dict[str, int], old: dict | None = None) -> dict:
    intent = dict(old or {})
    if args.goal is not None:
        intent["goal"] = args.goal.strip()
    if args.date is not None:
        try:
            intent["date"] = date.fromisoformat(args.date).isoformat()
        except ValueError:
            raise Fail(f"--date takes YYYY-MM-DD: got '{args.date}'.")
    if args.tiers is not None:
        intent["tiers"] = read_tiers(args.tiers, order)
    if args.pace is not None:
        if args.pace < 1:
            raise Fail("--pace is a number of answers a day, 1 or more.")
        intent["pace"] = args.pace
    return intent


def cmd_start(args) -> int:
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", args.name):
        raise Fail("A revival's name is lowercase letters, digits, and hyphens: the topic's root, as a rule.")
    if record_path(args.name).exists():
        raise Fail(f"The revival {args.name} exists: go on with `python3 {SCRIPT} today {args.name}`, or change "
                   f"its order with `intent`.")
    record = {"name": args.name, "title": args.title or f"{args.name}: bringing {args.query} back",
              "created": datetime.now().isoformat(timespec="seconds"), "query": args.query,
              "intent": intent_of(args, tag_order()), "batches": []}
    m = measure(record, args.profile)
    c = counts(m)
    print_measure(record, m, c)
    back = c["started"] + c["new"]
    if not back:
        print(f"\nACTIVE: nothing to bring back. No card of this scope in {HOME_DECK} is suspended and free to "
              "return" + (" (the held ones are named above)" if c["held"] else "") + ". No revival was started.")
        return 0
    budget = new_room()
    target = record["intent"].get("pace") or m["load"]["usual"]
    print_forecast(record, c, target, budget.get("daily_cap", 0), m["snap"]["day"])
    if args.dry_run:
        print(f"\nDry run: nothing was written. Start it with the same command without --dry-run.")
        return 0
    record["start"] = {"cards": c["home"], "active": c["active"], "back": back, "started": c["started"],
                       "new": c["new"], "held": sum(c["held"].values())}
    remember(record, m, c, None)
    save_record(record)
    print(f"\nStarted: {record_path(args.name).relative_to(REPO)}. Progress file: "
          f"{(REPORT_DIR / (args.name + '.md')).relative_to(REPO)}. Today's batch: python3 {SCRIPT} today "
          f"{args.name} --out <file>")
    return 0


def cmd_intent(args) -> int:
    record = load_record(args.name)
    if args.clear:
        record["intent"] = {}
    record["intent"] = intent_of(args, tag_order(), record.get("intent"))
    save_record(record)
    intent = record["intent"]
    print(f"{args.name}: " + (f"goal '{intent.get('goal', '—')}'" if intent else "no goal: the topic in one stage")
          + (f", by {intent['date']}" if intent.get("date") else "")
          + (f", {len(intent['tiers'])} tier(s)" if intent.get("tiers") else "")
          + (f", pace {intent['pace']} answers a day" if intent.get("pace") else "")
          + ". It orders the cards that are still to come; the batches already out stay as they are.")
    return 0


def cmd_today(args) -> int:
    record = load_record(args.name)
    if record.get("closed"):
        print(f"{args.name} is closed ({record['closed']}). A new revival of the scope needs another name, or "
              "delete nothing and ask the user.")
        return 0
    m = measure(record, args.profile)
    c = counts(m)
    day = m["snap"]["day"]
    print_measure(record, m, c)
    print_batches(record)
    waiting = next((b for b in record["batches"] if b.get("pending")), None)
    target = (record.get("intent") or {}).get("pace") or m["load"]["usual"]
    budget = new_room()
    plan_line = None
    if c["started"] + c["new"]:
        plan = forecast(c, target, budget.get("daily_cap", 0), day)
        ends = [w for when in plan for w in (when["started"], when["new"]) if w]
        plan_line = (f"If each day's batch is answered, the last card is back around {max(ends)}." if ends else None)
    remember(record, m, c, plan_line)
    save_record(record)
    if waiting:
        print(f"\nPENDING: {waiting['id']} is {batch_status(waiting)}. Run `python3 {SCRIPT} verify {args.name}` "
              "before anything else.")
        return 0
    if not c["started"] + c["new"]:
        print(f"\nACTIVE: nothing left to bring back"
              + (f" ({sum(c['held'].values())} held, named above)" if c["held"] else "")
              + f". Close the revival: python3 {SCRIPT} close {args.name}")
        return 0
    out_today = [b for b in record["batches"] if b["day"] == day and live(b)]
    if out_today and not args.more:
        b = out_today[-1]
        print(f"\nDONE FOR TODAY: {b['id']} is out ({len(live(b))} cards, {b.get('answered', 0)} answered so far). "
              "The next batch is tomorrow's. More today only when the user asks: --more.")
        print_forecast(record, c, target, budget.get("daily_cap", 0), day)
        return 0
    room = args.room if args.room is not None else max(0, target - m["load"]["due_now"])
    fresh = args.new if args.new is not None else max(0, budget["budget"] - new_today_everywhere(day))
    ceiling = max(CEILING, int(args.room or 0) + int(args.new or 0))
    batch = pick(m, room, fresh, ceiling)
    paced = " (the pace you set)" if target != m["load"]["usual"] else ""
    why_room = "" if args.room is not None else f" ({target} a day{paced} less {m['load']['due_now']} due now)"
    why_new = "" if args.new is not None else (f" (bim-fix's budget: {budget['budget']}"
                                               + "".join(f"; {x}" for x in budget.get("reasons", [])) + ")")
    print(f"\nRoom today: {room:g} answers{why_room}. New cards: {fresh}{why_new}.")
    if not batch:
        why = []
        if m["lane_a"] and room < 1:
            why.append("the cards due now use up the day's room: answer them first, then run this again")
        if m["lane_b"] and not fresh:
            why.append("there is no room for new cards today")
        elif m["lane_b"] and m["lane_a"]:
            why.append("the never-studied cards wait for the started ones of their stage")
        print("NO BATCH TODAY: " + "; ".join(why or ["nothing fits"]) + ".")
        print_forecast(record, c, target, budget.get("daily_cap", 0), day)
        return 0
    costly = [r for r in batch if r["lane"] == "started" and not r["free"]]
    names_ = tier_names(m["intent"])
    stages = Counter(names_[r["tier"]] for r in batch)
    answers = sum(r["cost"] for r in costly)
    minutes = f", {m['load']['seconds'] * answers / 60:.0f} min" if m["load"]["seconds"] and costly else ""
    print(f"Today's batch: {len(batch)} cards. {sum(r['free'] for r in batch)} not yet due (no review today), "
          f"{len(costly)} overdue (about {answers:.0f} answers{minutes}), "
          f"{sum(r['lane'] == 'new' for r in batch)} never studied. Anchors: {sum(r['anchor'] for r in batch)}. "
          "Stages: " + ", ".join(f"{name} {n}" for name, n in stages.items()) + ".")
    anchors = [r for r in batch if r["anchor"]][:args.limit or None]
    shown = anchors or batch[:10]
    print(("The anchors" if anchors else "The first cards") + " of the batch:")
    for r in shown:
        print(f"  {r['nid']}  {clip(m['snap']['notes'][r['nid']]['front'], 70)}")
    left = c["started"] + c["new"] - len(batch)
    print(f"After it: {left} still to come.")
    print_forecast(record, c, target, budget.get("daily_cap", 0), day)
    token = batch_token(record["name"], day, batch)
    cards = [{"cid": r["cid"], "nid": r["nid"], "lane": r["lane"], "free": r["free"], "anchor": r["anchor"],
              "tier": r["tier"], "r": r.get("r")} for r in batch]
    if args.list:
        rows = ["| Note ID | Stage | Kind | Recall | Front |", "|---|---|---|---|---|"]
        for r in batch:
            kind = "never studied" if r["lane"] == "new" else "not yet due" if r["free"] else "overdue"
            rows.append(f"| {r['nid']} | {names_[r['tier']]} | {kind} | "
                        f"{'—' if r.get('r') is None else format(r['r'], '.2f')} | "
                        f"{clip(m['snap']['notes'][r['nid']]['front'], 70).replace('|', '/')} |")
        args.list.write_text("\n".join(rows) + "\n", encoding="utf-8")
        print(f"Every card of the batch: {args.list}")
    if args.out:
        args.out.write_text(json.dumps({"name": record["name"], "day": day, "token": token, "cards": cards},
                                       indent=1) + "\n", encoding="utf-8")
        print(f"\nToken: {token}  ·  preview file: {args.out}\nNothing is written yet. After the approval: "
              f"python3 {SCRIPT} record {record['name']} --preview {args.out}")
    else:
        print("\nNo --out: record needs the preview file.")
    return 0


def cmd_record(args) -> int:
    pre = json.loads(args.preview.read_text(encoding="utf-8"))
    record = load_record(pre["name"])
    if any(b.get("pending") for b in record["batches"]):
        raise Fail(f"A batch of {record['name']} is recorded and not verified: run verify first.")
    nids = sorted({c["nid"] for c in pre["cards"]})
    snap, found = read_state(args.profile, nids=nids)
    rows = {r["cid"]: r for r in classify(snap, found, record.get("intent") or {}, open_reviews())}
    wrong = [c["cid"] for c in pre["cards"] if rows.get(c["cid"], {}).get("state") != c["lane"]]
    fresh = [{**c, "lane": rows[c["cid"]]["state"]} for c in pre["cards"] if c["cid"] not in wrong]
    if wrong or snap["day"] != pre["day"] or batch_token(record["name"], snap["day"], fresh) != pre["token"]:
        raise Fail("The cards changed since the batch was shown (a suspension, a tag, a flag, a reset, or a new "
                   "Anki day): the approval was for another state. Run today again and show it again. Nothing was "
                   "recorded." + (f" Changed: {', '.join(map(str, wrong[:8]))}." if wrong else ""))
    now = datetime.now()
    inside = {c["cid"] for c in pre["cards"]}
    calls = make_calls("card_unsuspend", sorted(inside))
    batch = {"id": f"D{len(record['batches']) + 1:02d}", "day": snap["day"],
             "recorded": now.isoformat(timespec="seconds"), "cards": pre["cards"],
             "pending": {"phase": "release", "cards": sorted(inside), "calls": calls,
                         "outside": outside(snap, inside)}}
    record["batches"].append(batch)
    save_record(record)
    print(f"Recorded {batch['id']} in {record_path(record['name']).relative_to(REPO)}: {len(inside)} cards, all "
          "suspended now, none of them a deletion candidate or held for a fix.")
    print_calls(record["name"], calls)
    return 0


def cmd_verify(args) -> int:
    record = load_record(args.name)
    batch = next((b for b in record["batches"] if b.get("pending")), None)
    if not batch:
        print(f"{args.name}: nothing is waiting to be verified.")
        return 0
    pending = batch["pending"]
    inside = set(pending["cards"])
    snap, _ = read_state(args.profile, nids=sorted({c["nid"] for c in batch["cards"]}))
    release = pending["phase"] == "release"
    problems = []
    for cid in sorted(inside):
        card = snap["cards"].get(cid)
        if card is None:
            problems.append(f"card {cid}: no longer in the collection")
        elif suspended(card) == release:
            problems.append(f"card {cid}: {'still suspended' if release else 'not suspended'}")
        elif release and is_candidate(snap["notes"][card["nid"]]["tags"]):
            problems.append(f"card {cid}: a deletion candidate, and it is not suspended")
    was, now_ = set(pending["outside"]), set(outside(snap, inside))
    stray = []
    for label, ids in (("suspended", now_ - was), ("unsuspended", (was - now_) & set(snap["cards"]))):
        if ids:
            gone = sum(is_candidate(snap["notes"][snap["cards"][c]["nid"]]["tags"]) for c in ids)
            stray.append(f"{len(ids)} card(s) {label}" + (f", {gone} of them deletion candidates" if gone else "")
                         + f": {', '.join(map(str, sorted(ids)[:8]))}")
    what = f"{batch['id']}" if release else f"the undo of {batch['id']}"
    if problems:
        print(f"{args.name}: {what} is NOT as recorded: {len(problems)} difference(s).")
        for line in problems[:args.limit or None]:
            print(f"  {line}")
        if len(problems) > (args.limit or len(problems)):
            print(f"  … {len(problems) - args.limit} more (--limit 0)")
    if stray:
        print(f"{args.name}: something OUTSIDE the batch changed since it was recorded (your own change in Anki, "
              "or a mistyped ID in a call):")
        for line in stray:
            print(f"  {line}")
        if not args.accept_outside:
            print("If these are your own changes, run verify again with --accept-outside.")
    if problems or (stray and not args.accept_outside):
        print("The record keeps its pending state. Don't retry on your own: report this.")
        return 1
    stamp = datetime.now()
    if release:
        batch["applied"] = stamp.isoformat(timespec="seconds")
        batch["applied_ms"] = int(stamp.timestamp() * 1000)
    else:  # every card of the batch that is suspended now is out of it: the undo's own, and any never applied
        for c in batch["cards"]:
            card = snap["cards"].get(c["cid"])
            if not c.get("undone") and (card is None or suspended(card)):
                c["undone"] = stamp.isoformat(timespec="seconds")
        if not batch.get("applied") and live(batch):
            batch["applied"] = stamp.isoformat(timespec="seconds")
            batch["applied_ms"] = int(stamp.timestamp() * 1000)
    del batch["pending"]
    save_record(record)
    print(f"{args.name}: {what} is as recorded: {len(inside)} cards checked, "
          + ("all back in study" if release else "all suspended again")
          + f", and nothing outside the batch changed. {batch['id']}: {batch_status(batch)}. Progress file: "
          f"{(REPORT_DIR / (args.name + '.md')).relative_to(REPO)}")
    return 0


def cmd_calls(args) -> int:
    record = load_record(args.name)
    batch = next((b for b in record["batches"] if b.get("pending")), None)
    if not batch:
        print(f"{args.name}: no call is pending.")
        return 0
    print_calls(args.name, batch["pending"]["calls"], args.first, args.last)
    return 0


def cmd_undo(args) -> int:
    record = load_record(args.name)
    if any(b.get("pending") for b in record["batches"]) and not args.token:
        print("A batch is recorded and not verified: this works from what is in Anki now, whatever was applied.")
    wanted = args.batch.upper() if args.batch else None
    batch = next((b for b in reversed(record["batches"]) if (b["id"] == wanted if wanted else live(b))), None)
    if not batch:
        raise Fail(f"No batch {wanted or 'left to take back'} in {args.name} (batches: "
                   f"{', '.join(b['id'] for b in record['batches']) or 'none'}).")
    since = batch.get("applied_ms") or int(datetime.fromisoformat(batch["recorded"]).timestamp() * 1000)
    cards = live(batch)
    snap, _ = read_state(args.profile, nids=sorted({c["nid"] for c in cards}), since_ms=since)
    answered = {cid for rid, cid, ease, kind, _ in snap["log"] if rid > since and ease and kind in GRADED}
    back, left = [], Counter()
    for c in cards:
        card = snap["cards"].get(c["cid"])
        if card is None:
            left["no longer in the collection"] += 1
        elif suspended(card):
            left["suspended already"] += 1
        elif c["anchor"]:
            left["anchors, which stay in study"] += 1
        elif c["cid"] in answered or (c["lane"] == "new" and card["type"] != NEW):
            left["answered since: they are in review"] += 1
        else:
            back.append(c["cid"])
    token = token_of([record["name"], batch["id"], sorted(back)])
    print(f"Undo of {batch['id']} of {args.name} ({batch['day']}, {batch_status(batch)}): {len(back)} of "
          f"{len(cards)} cards would be suspended again.")
    if left:
        print("Left as they are: " + "; ".join(f"{n} {why}" for why, n in left.items()) + ".")
    if not back:
        if (batch.get("pending") or {}).get("phase") == "release" and left["suspended already"] == len(cards):
            record["batches"].remove(batch)  # recorded and never applied: nothing in Anki to take back
            save_record(record)
            print(f"{batch['id']} was recorded and never applied: it is dropped from the record. Nothing changed "
                  "in Anki.")
            return 0
        print("Nothing to take back.")
        return 0
    if not args.token:
        print(f"\nToken: {token}\nNothing is written yet. After the approval: python3 {SCRIPT} undo {args.name} "
              f"{batch['id']} --token {token}")
        return 0
    if args.token != token:
        raise Fail("The cards changed since the undo was previewed (an answer, a suspension): the approval was for "
                   "another state. Run undo again without --token and show it again. Nothing was recorded.")
    calls = make_calls("card_suspend", back)
    batch["pending"] = {"phase": "undo", "cards": sorted(back), "calls": calls, "outside": outside(snap, set(back))}
    save_record(record)
    print(f"\nUndo recorded in {record_path(args.name).relative_to(REPO)}.")
    print_calls(args.name, calls)
    return 0


def cmd_close(args) -> int:
    record = load_record(args.name)
    if record.get("closed"):
        print(f"{args.name} is closed already ({record['closed']}).")
        return 0
    if any(b.get("pending") for b in record["batches"]):
        raise Fail("A batch is recorded and not verified: run verify first.")
    m = measure(record, args.profile)
    c = counts(m)
    left = c["started"] + c["new"]
    if left and not args.as_is:
        raise Fail(f"{left} cards are still to come. Go on with today, or close with --as-is when the user says "
                   "to leave them suspended.")
    done = sum(len(live(b)) for b in record["batches"] if b.get("applied"))
    record["closed"] = date.today().isoformat()
    record["result"] = (f"Closed {record['closed']}. {done} cards brought back in {len(record['batches'])} "
                        f"batch(es); {c['active']} of {c['home']} cards of the scope are in study"
                        + (f"; {left} left suspended at your word" if left else "")
                        + (f"; {sum(c['held'].values())} held back, named above" if c["held"] else "") + ".")
    remember(record, m, c, None)
    save_record(record)
    print(record["result"])
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", help="Anki profile name (default: the only profile with a collection)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def intent_args(p) -> None:
        p.add_argument("--goal", help="what the order serves, in a few words (kept in the record only)")
        p.add_argument("--date", help="the day the goal's tiers should be back by, YYYY-MM-DD")
        p.add_argument("--tiers", type=Path, help='a JSON list of {"name", "why", "tags"}, most important first')
        p.add_argument("--pace", type=int, help="answers a day to plan with, in place of the usual day")

    p = sub.add_parser("status", help="the revivals; with a name, that revival's numbers of today")
    p.add_argument("name", nargs="?")
    p.add_argument("--limit", type=int, default=LIMIT)
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("start", help="measure a scope and start its revival (--dry-run: measure only)")
    p.add_argument("name")
    p.add_argument("--query", required=True, help="Anki search, e.g. 'tag:topic::git'")
    p.add_argument("--title")
    p.add_argument("--dry-run", action="store_true", help="write nothing")
    intent_args(p)
    p.set_defaults(func=cmd_start)

    p = sub.add_parser("intent", help="set or change the goal, its date, its tiers, or the pace")
    p.add_argument("name")
    p.add_argument("--clear", action="store_true", help="drop the goal first: the topic in one stage")
    intent_args(p)
    p.set_defaults(func=cmd_intent)

    p = sub.add_parser("today", help="the progress, and today's batch with its token (read-only)")
    p.add_argument("name")
    p.add_argument("--room", type=float, help="answers to plan today's overdue cards with, at the user's word")
    p.add_argument("--new", type=int, help="never-studied cards for today, at the user's word")
    p.add_argument("--more", action="store_true", help="another batch on a day that has one, at the user's word")
    p.add_argument("--out", type=Path, help="write the batch here; record reads it")
    p.add_argument("--list", type=Path, help="also write every card of the batch to this Markdown file")
    p.add_argument("--limit", type=int, default=LIMIT)
    p.set_defaults(func=cmd_today)

    p = sub.add_parser("record", help="write an approved batch into the record and print the calls")
    p.add_argument("--preview", type=Path, required=True)
    p.add_argument("name", nargs="?", help="the revival (the preview file names it too)")
    p.set_defaults(func=cmd_record)

    p = sub.add_parser("verify", help="check Anki against the pending batch or undo")
    p.add_argument("name")
    p.add_argument("--accept-outside", action="store_true", help="changes outside the batch are the user's own")
    p.add_argument("--limit", type=int, default=LIMIT)
    p.set_defaults(func=cmd_verify)

    p = sub.add_parser("calls", help="print the pending calls again, or a slice of them")
    p.add_argument("name")
    p.add_argument("--from", dest="first", type=int, default=1)
    p.add_argument("--to", dest="last", type=int)
    p.set_defaults(func=cmd_calls)

    p = sub.add_parser("undo", help="take a batch back: a preview, or with --token the record and the calls")
    p.add_argument("name")
    p.add_argument("batch", nargs="?", help="the batch (default: the last one with cards in study)")
    p.add_argument("--token", help="the token the preview printed")
    p.set_defaults(func=cmd_undo)

    p = sub.add_parser("close", help="close a revival whose cards are all back (--as-is: with cards left)")
    p.add_argument("name")
    p.add_argument("--as-is", action="store_true")
    p.set_defaults(func=cmd_close)

    args = ap.parse_args()
    if getattr(args, "limit", 0) < 0:
        ap.error("--limit must be 0 or more")
    try:
        return args.func(args)
    except Fail as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, ConnectionError, TimeoutError) as exc:
        print(f"Can't reach Anki ({exc}). {unreachable('revive a topic')}", file=sys.stderr)
        return 2
    except RuntimeError as exc:  # the add-on refused a call: a search it can't parse
        print(f"Anki reported an error: {exc}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as exc:  # a preview, tiers, or record file that is missing or unreadable
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
