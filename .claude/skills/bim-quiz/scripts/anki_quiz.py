#!/usr/bin/env python3
"""A quiz in the chat on the cards of a scope: which cards a session asks, each card's two sides as chat text, the
session's record, and the check of every recorded rating against Anki's review log. And an apply session: the
answered cards that Claude builds tasks from, and the record of those tasks.

It writes nothing to Anki. A quiz has one write, `rate_card`, and Claude makes it: only for a card whose `answer`
output says a rating is allowed, and only with the rating the user chose for that card. This script plans the
session, hands out one side of a card at a time, and verifies afterwards.

Three sources, all read-only:
- the AnkiMCP add-on's find_notes for the scope and for what is due (`is:due` is Anki's own judgement), and its
  notes_info for a card's text, read when the card is asked and again when it is answered;
- a private copy of the collection file for each card's deck, queue, due day, and lapses, and for the review log.
  The copy is made in a temporary folder and deleted before the read returns;
- the records of earlier sessions in reports/quiz/, for the cards missed in a quiz before.

A session asks two kinds of card:
- `due`: a card Anki calls due, in its own deck. The user may rate it, and the rating is recorded.
- `practice`: a card that is in study and not due, or that sits in a filtered deck (it counts as due there whatever
  its real due day, and a rating in a deck that doesn't reschedule would only send it home). Never rated.
Left out of every session: a note that isn't `xbasic`, and a note with a picture or a sound, which the chat can't
show. New, suspended, and buried cards are not in study, so they are neither due nor practice.

An apply session (`plan --apply`) asks no card. Its pool is the scope's answered cards: in study, with an interval of
a day or more. A scope of up to 60 such cards is the pool as a whole; a larger one gives 40, drawn area by area of
the tag map, so the cards of a pool can be combined. Claude writes tasks from two or more of them, the user answers,
and nothing is rated. The record keeps each task's form, its source cards, its grade, and the source cards whose
fact was missed: no task text and no card text.

The order: of the due cards, the longest overdue first into the session, cards in a learning step ahead of the
rest. Of the practice cards, the ones due soonest. Each part is then shuffled, so neighbors on the map don't answer
each other.

Commands:
    plan      pick the session's cards, write its record, print the first question
    ask       print a question again
    answer    print a card's Back and whether it may be rated, then the next question
    mark      save grades during a long session
    close     save the grades, check every recorded rating against the review log, print the summary
    pool      an apply session: print its pool again, and the tasks saved so far
    tasks     an apply session: save each task's form and source cards, before the first one is asked

The record is reports/quiz/<session>.json: IDs, grades, and ratings, no card text. Not committed.

Usage (from the repo root, Anki running):
    python3 .claude/skills/bim-quiz/scripts/anki_quiz.py plan --query 'deck:default tag:topic::git' -n 10
    python3 .claude/skills/bim-quiz/scripts/anki_quiz.py plan -n 10 --practice fill     # top up with practice cards
    python3 .claude/skills/bim-quiz/scripts/anki_quiz.py answer 2026-12-10-2231 1
    python3 .claude/skills/bim-quiz/scripts/anki_quiz.py close 2026-12-10-2231 1=right:good 2=wrong:again 3=partial
    python3 .claude/skills/bim-quiz/scripts/anki_quiz.py plan --apply --query 'deck:default tag:topic::git' -n 5
    python3 .claude/skills/bim-quiz/scripts/anki_quiz.py tasks 2026-12-10-2240 1=pipeline:3,17 2=repair:5,8,21
    python3 .claude/skills/bim-quiz/scripts/anki_quiz.py close 2026-12-10-2240 1=right 2=partial:8

Exit code 0 when the command finishes, 1 on an error or when `close` finds a rating that is not in the review log
as it was recorded, 2 when Anki can't be reached. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sqlite3
import sys
import tempfile
import time
import urllib.error
from collections import Counter, defaultdict
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
REPORT_DIR = REPO / "reports" / "quiz"
sys.dont_write_bytecode = True  # no __pycache__ in scripts/
sys.path.insert(0, str(REPO / "scripts"))
from anki_mcp import DAY, call, collection_path, copy_collection, unreachable  # noqa: E402  (the shared helpers)

SCRIPT = ".claude/skills/bim-quiz/scripts/anki_quiz.py"
HOME_SCOPE = "deck:default"
NOTE_TYPE = "xbasic"
LEECH = "leech"
META = "meta::"
LEARNING, IN_REVIEW, DAY_LEARNING = 1, 2, 3  # cards.queue of a card in study
FORGOT = (1, 2)      # revlog.type of an Again that is a failed recall: a review or a relearning step. Not a first
                     # learning step (0), a cram (3), a reset or a reschedule (4, 5)
AGAIN = 1
WINDOW = 30          # days in which an earlier miss makes a new one "keeps failing"
REPEAT = 3           # lapses that make a repeat lapser, as in bim-anchor (Anki's leech threshold is a deck option)
DEFAULT_N = 10
MAX_N = 200
TIMESTAMP = 1_000_000_000  # a due value above this is a time of day (a learning step), below it a day number
MEDIA = re.compile(r"<(img|svg|audio|video|object)\b|\[sound:", re.I)
RATINGS = {"again": 1, "hard": 2, "good": 3, "easy": 4}
RATING_NAMES = {v: k.capitalize() for k, v in RATINGS.items()}
GRADES = ("right", "partial", "wrong", "skipped")
MISSES = ("partial", "wrong")
APPLY = "apply"      # the record's mode of a session of tasks; a session of cards has none
MIN_POOL = 6         # answered cards an apply session needs: a task combines two or more of them
POOL_ALL = 60        # a scope with up to this many answered cards is the pool as a whole
POOL_DRAW = 40       # a larger scope gives this many, drawn area by area, up to half of them from one area
AREA_MIN = 8         # cards that make a tag an area of its own; a smaller tag counts with its parent
AREA_DRAW = 4        # an area with fewer cards is not drawn from
APPLY_N = 5
APPLY_MAX = 20


class Fail(Exception):
    """The command can't go on. The message is for the user."""


# --- reading Anki ----------------------------------------------------------------------------------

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


def snapshot(profile: str | None, since_ms: int) -> dict:
    """Every note's type, tags, and whether it holds media; every card's state; the review log since `since_ms`.

    Read from a private copy of the collection file, which is deleted before this returns. A copy taken in the
    middle of a write can be unreadable, so it is retried."""
    path = collection_path(profile)
    for attempt in range(3):
        with tempfile.TemporaryDirectory() as tmp:
            db = sqlite3.connect(str(copy_collection(path, Path(tmp))))
            try:
                decks = {did: name.replace("\x1f", "::") for did, name in db.execute("SELECT id, name FROM decks")}
                types = dict(db.execute("SELECT id, name FROM notetypes"))
                notes = {nid: {"type": types.get(mid, str(mid)), "tags": tags.split(),
                               "media": bool(MEDIA.search(flds))}
                         for nid, mid, tags, flds in db.execute("SELECT id, mid, tags, flds FROM notes")}
                cards, by_note = {}, defaultdict(list)
                for cid, nid, did, odid, queue, due, odue, ivl, lapses in db.execute(
                        "SELECT id, nid, did, odid, queue, due, odue, ivl, lapses FROM cards ORDER BY id"):
                    # a card in a filtered deck keeps its home deck in odid and its real due in odue
                    cards[cid] = {"cid": cid, "nid": nid, "deck": decks.get(odid or did, str(odid or did)),
                                  "filtered": decks.get(did, str(did)) if odid else None, "queue": queue,
                                  "due": odue if odid else due, "ivl": ivl, "lapses": lapses}
                    by_note[nid].append(cid)
                log = db.execute("SELECT id, cid, ease, type FROM revlog WHERE id > ? ORDER BY id",
                                 (since_ms,)).fetchall()
                return {"notes": notes, "cards": cards, "by_note": dict(by_note), "log": log}
            except sqlite3.DatabaseError:
                if attempt == 2:
                    raise
            finally:
                db.close()
    raise AssertionError("unreachable")


def note_text(nid: int, field: str) -> tuple[str | None, list[str]]:
    """(one field of the note as Anki holds it now, the note's tags). The field is None when the note is gone."""
    found = call("notes_info", {"notes": [nid], "include_fields": [field]})["notes"]
    if not found:
        return None, []
    value = (found[0].get("fields") or {}).get(field, {}).get("value")
    return value, found[0].get("tags") or []


def notes_text(nids: list[int]) -> dict[int, tuple[str, str]]:
    """{note: (Front, Back)} as Anki holds them now. A note that is gone is not in it."""
    out = {}
    for i in range(0, len(nids), 50):
        for note in call("notes_info", {"notes": nids[i:i + 50], "include_fields": ["Front", "Back"]})["notes"]:
            fields = note.get("fields") or {}
            out[note["noteId"]] = (fields.get("Front", {}).get("value") or "",
                                   fields.get("Back", {}).get("value") or "")
    return out


# --- card HTML as chat text ------------------------------------------------------------------------

class Chat(HTMLParser):
    """Card HTML as Markdown for the chat: <pre> as a fenced block, <code> in backticks, <br> as a line break,
    lists as lists. What the chat can't show is named in brackets."""

    BLOCKS = {"p", "div", "ul", "ol", "table", "blockquote", "h1", "h2", "h3", "h4"}
    MARKS = {"b": "**", "strong": "**", "i": "*", "em": "*"}
    HIDDEN = {"script", "style", "svg"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.pre = 0
        self.code: list[str] | None = None
        self.hidden = 0
        self.lists: list[int | None] = []   # None for <ul>, the next number for <ol>
        self.cells = 0
        self.link: str | None = None

    def emit(self, text: str) -> None:
        (self.code if self.code is not None else self.out).append(text)

    def line(self) -> None:
        """Start a new line, unless one has just started."""
        if self.out and not self.out[-1].endswith("\n"):
            self.out.append("\n")

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag in self.HIDDEN:
            if tag == "svg" and not self.hidden:
                self.emit("[diagram]")
            self.hidden += 1
        elif self.hidden:
            return
        elif tag == "br":
            self.emit("\n")
        elif tag == "img":
            self.emit(f"[image: {dict(attrs).get('src') or '?'}]")
        elif self.pre:
            return  # markup inside <pre> (a <code>, a <span>) adds nothing to a code block
        elif tag == "pre":
            self.code = None
            self.line()
            self.pre = 1
            self.out.append("\x02")  # the block's text follows; the fence is chosen when it ends
        elif tag in ("code", "kbd", "samp", "tt"):
            if self.code is None:
                self.code = []
        elif self.code is not None:
            return
        elif tag in self.MARKS:
            self.emit(self.MARKS[tag])
        elif tag in ("ul", "ol"):
            self.line()
            self.lists.append(1 if tag == "ol" else None)
        elif tag == "li":
            self.line()
            depth = max(len(self.lists) - 1, 0)
            number = self.lists[-1] if self.lists else None
            self.emit("  " * depth + (f"{number}. " if number else "- "))
            if number:
                self.lists[-1] = number + 1
        elif tag == "tr":
            self.line()
            self.cells = 0
        elif tag in ("td", "th"):
            if self.cells:
                self.emit(" | ")
            self.cells += 1
        elif tag == "hr":
            self.line()
            self.emit("---\n")
        elif tag == "a":
            self.link = dict(attrs).get("href")
        elif tag == "sup":
            self.emit("^")
        elif tag in self.BLOCKS:
            self.line()

    def handle_endtag(self, tag: str) -> None:
        if tag in self.HIDDEN:
            self.hidden = max(self.hidden - 1, 0)
        elif self.hidden:
            return
        elif tag == "pre" and self.pre:
            self.pre = 0
            start = len(self.out) - 1 - self.out[::-1].index("\x02")
            block = "".join(self.out[start + 1:]).strip("\n")
            fence = "~~~~" if "```" in block else "```"
            self.out[start:] = [f"{fence}\n{block}\n{fence}\n"]
        elif self.pre:
            return
        elif tag in ("code", "kbd", "samp", "tt") and self.code is not None:
            text, self.code = " ".join("".join(self.code).split()), None
            if text:
                tick = "``" if "`" in text else "`"
                pad = " " if "`" in text else ""
                self.out.append(f"{tick}{pad}{text}{pad}{tick}")
        elif self.code is not None:
            return
        elif tag in self.MARKS:
            self.emit(self.MARKS[tag])
        elif tag in ("ul", "ol"):
            if self.lists:
                self.lists.pop()
            self.line()
        elif tag == "a":
            if self.link and self.link not in "".join(self.out[-3:]):
                self.emit(f" ({self.link})")
            self.link = None
        elif tag in self.BLOCKS or tag in ("li", "tr"):
            self.line()

    def handle_data(self, data: str) -> None:
        if self.hidden:
            return
        if self.pre or self.code is not None:
            self.emit(data)
            return
        text = re.sub(r"\s+", " ", data.replace("\xa0", " "))
        if text == " " and (not self.out or self.out[-1].endswith(("\n", " "))):
            return
        if self.out and self.out[-1].endswith("\n"):
            text = text.lstrip(" ")
        # a literal * or a free-standing _ would read as emphasis in the chat
        text = re.sub(r"(?<![A-Za-z0-9])_+|_+(?![A-Za-z0-9])", lambda m: "\\_" * len(m.group()), text)
        self.emit(text.replace("*", "\\*"))

    def text(self) -> str:
        self.close()
        if self.code is not None:  # a <code> that was never closed
            self.out.append("".join(self.code))
        raw = "".join(self.out).replace("\x02", "")
        lines = [line.rstrip() for line in raw.split("\n")]
        return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def to_chat(value: str) -> str:
    """A card field as chat text. [sound:…] is named, since the chat can't play it."""
    parser = Chat()
    parser.feed(re.sub(r"\[sound:([^\]]*)\]", r"[sound: \1]", value or ""))
    return parser.text() or "(empty)"


# --- the session's record --------------------------------------------------------------------------

def record_path(session: str) -> Path:
    if not re.fullmatch(r"[0-9][0-9-]*", session):
        raise Fail(f"'{session}' is not a session: its name is the date and time `plan` printed")
    return REPORT_DIR / f"{session}.json"


def load(session: str) -> dict:
    path = record_path(session)
    if not path.exists():
        known = ", ".join(p.stem for p in sorted(REPORT_DIR.glob("*.json"))[-5:]) or "none"
        raise Fail(f"no session '{session}' in {REPORT_DIR.relative_to(REPO)}/ (the latest: {known})")
    return json.loads(path.read_text(encoding="utf-8"))


def save(record: dict) -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    path = record_path(record["id"])
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    tmp.replace(path)


def records() -> list[dict]:
    out = []
    for path in sorted(REPORT_DIR.glob("*.json")):
        try:
            out.append(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            continue  # a file that is not a record says nothing about a card
    return out


def new_session_id() -> str:
    base = datetime.now().strftime("%Y-%m-%d-%H%M")
    name, n = base, 1
    while (REPORT_DIR / f"{name}.json").exists():
        n += 1
        name = f"{base}-{n}"
    return name


def is_apply(record: dict) -> bool:
    return record.get("mode") == APPLY


def card_of(record: dict, k: int) -> dict:
    if is_apply(record):
        raise Fail(f"session {record['id']} is an apply session: it has tasks, not cards (`pool`, `tasks`, `close`)")
    if not 1 <= k <= len(record["cards"]):
        raise Fail(f"session {record['id']} has cards 1 to {len(record['cards'])}, not {k}")
    return record["cards"][k - 1]


def earlier_misses(since_ms: int, skip: str | None = None) -> Counter:
    """How often each note was missed in the quizzes closed since `since_ms`. Practice misses are in no review
    log, so this is the only place they are counted."""
    seen: Counter = Counter()
    for record in records():
        if record["id"] == skip or not record.get("closed") or record["started_ms"] < since_ms:
            continue
        for card in record["cards"]:
            if card.get("grade") in MISSES:
                seen[card["nid"]] += 1
    return seen


# --- plan --------------------------------------------------------------------------------------------

def in_study(card: dict) -> bool:
    return card["queue"] in (LEARNING, IN_REVIEW, DAY_LEARNING)


def by_due(card: dict) -> tuple:
    """Sooner first: a learning step due by the clock, then a due day, the shorter interval first."""
    step = card["due"] > TIMESTAMP
    return (0 if step else 1, card["due"], card["ivl"], card["cid"])


def shuffled(cards: list[dict], seed: str) -> list[dict]:
    """Cards in a learning step first, as they are due by the clock; the rest in an order that is random and the
    same for the same session."""
    steps = [c for c in cards if c["queue"] == LEARNING]
    rest = [c for c in cards if c["queue"] != LEARNING]
    random.Random(seed).shuffle(rest)
    return steps + rest


def classify(query: str, snap: dict) -> dict:
    """The scope's cards as the quiz sees them: due, for practice, and left out, with the reason."""
    due_notes = set(find_all(f"({query}) is:due"))
    live_notes = set(find_all(f"({query}) -is:suspended -is:buried -is:new")) | due_notes
    due, practice, left = [], [], Counter()
    for nid in sorted(live_notes):
        note = snap["notes"].get(nid)
        if note is None:
            continue  # added after the copy was taken: the next session has it
        if note["type"] != NOTE_TYPE:
            left[f"not {NOTE_TYPE}"] += 1
            continue
        if note["media"]:
            left["with a picture or a sound"] += 1
            continue
        for cid in snap["by_note"].get(nid, []):
            card = snap["cards"][cid]
            if not in_study(card):
                continue
            if card["filtered"]:
                practice.append({**card, "why": f"in the filtered deck {card['filtered']}"})
            elif nid in due_notes:
                due.append(card)
            else:
                practice.append({**card, "why": "not due"})
    return {"due": sorted(due, key=by_due), "practice": sorted(practice, key=by_due), "left": left}


def entry(card: dict, kind: str, why: str | None, snap: dict, again: Counter) -> dict:
    tags = snap["notes"][card["nid"]]["tags"]
    return {"cid": card["cid"], "nid": card["nid"], "kind": kind, "why": why, "deck": card["deck"],
            "lapses": card["lapses"], "leech": any(t.casefold() == LEECH for t in tags),
            "meta": sorted(t for t in tags if t.casefold().startswith(META)),
            "again_before": again[card["cid"]], "revealed": None, "grade": None, "claimed": None}


def open_sessions(skip: str | None = None) -> list[dict]:
    return [r for r in records() if not r.get("closed") and r["id"] != skip and (r["cards"] or r.get("tasks"))]


def question(record: dict, k: int) -> list[str]:
    card = card_of(record, k)
    front, _ = note_text(card["nid"], "Front")
    head = f"Question {k} of {len(record['cards'])} · {card['kind']}"
    if front is None:
        return [head, f"(note {card['nid']} is no longer in Anki: go on to the next card)"]
    return [head, to_chat(front)]


def next_step(record: dict, k: int) -> str:
    return (f"Next: when the user has answered, python3 {SCRIPT} answer {record['id']} {k}  "
            "(never show or hint at the Back before that)")


def cmd_plan(args) -> int:
    args.n_given = args.n is not None
    args.n = args.n if args.n_given else DEFAULT_N
    if not 1 <= args.n <= MAX_N:
        raise Fail(f"-n must be between 1 and {MAX_N}")
    query = (args.query or HOME_SCOPE).strip()
    started = int(time.time() * 1000)
    snap = snapshot(args.profile, started - WINDOW * DAY * 1000)
    found = classify(query, snap)
    due, pool, left = found["due"], found["practice"], found["left"]
    parked = sum(1 for c in pool if c["why"] != "not due")

    print(f"Scope: {query}")
    steps = sum(1 for c in due if c["queue"] == LEARNING)
    print(f"Due: {len(due)} card(s)" + (f", {steps} of them in a learning step" if steps else "") + ". "
          f"In study and not due: {len(pool) - parked}.")
    if parked:
        print(f"In a filtered deck: {parked} card(s). Practice only: a filtered deck calls every card due, and a "
              "rating in a deck that doesn't reschedule would only send the card home.")
    if left:
        print("Left out: " + ", ".join(f"{n} {why}" for why, n in sorted(left.items())) + ". The chat shows "
              f"{NOTE_TYPE} text only: these stay for Anki.")

    pool_cards = answered(found)
    if args.apply:
        return plan_apply(args, query, started, snap, pool_cards)

    asked = due[:args.n] if args.practice != "only" else []
    short = args.n - len(asked)
    if args.practice == "ask" and short and pool:
        fill = min(short, len(pool))
        have = f"{len(asked)} of the {args.n} asked for are due" if asked else "Nothing is due in this scope"
        print(f"\nNO SESSION YET. {have}. {fill}{' more' if asked else ''} can come from the cards that are not "
              "due, the ones due soonest first: practice only, never rated, so the schedule stays as it is.")
        print("Ask the user, then run the same command with one of:")
        if asked:
            print(f"  --practice fill    the {len(asked)} due card(s), then {fill} for practice")
            print(f"  --practice no      the {len(asked)} due card(s) only")
        else:
            print(f"  --practice fill    {fill} card(s) for practice")
            print("  (or stop: with nothing due there is no session without practice cards)")
        if len(pool_cards) >= MIN_POOL:
            print(f"  --apply            tasks built from the scope's {len(pool_cards)} answered card(s), in place "
                  "of card questions: nothing is rated")
        return 0

    session = new_session_id()
    again = Counter(cid for _, cid, ease, kind in snap["log"] if ease == AGAIN and kind in FORGOT)
    cards = [entry(c, "due", None, snap, again) for c in shuffled(asked, session)]
    if args.practice in ("fill", "only"):
        if args.practice == "only":  # nothing is rated, so a due card is practice like any other
            extra = [{**c, "why": "a practice session"} for c in due] + pool
        else:
            extra = pool
        extra = extra[:args.n - len(cards)]
        cards += [entry(c, "practice", c["why"], snap, again) for c in shuffled(extra, session + "p")]
    if not cards:
        print("\nNO SESSION. Nothing is due in this scope" + ("" if pool else ", and no card of it is in study")
              + ".")
        parked_away = count(f"({query}) is:suspended") if not pool else 0
        if parked_away:
            print(f"{parked_away} note(s) of it are suspended: a quiz asks cards in study only. "
                  "/bim-revive <topic> brings a topic back, a batch a day.")
        return 0

    record = {"id": session, "started_ms": started, "query": query, "asked_for": args.n,
              "practice": args.practice, "in_scope": {"due": len(due), "not_due": len(pool) - parked,
                                                      "filtered": parked, "left_out": dict(left),
                                                      "answered": len(pool_cards)},
              "cards": cards, "closed": None}
    save(record)
    rated = sum(1 for c in cards if c["kind"] == "due")
    print(f"\nQUIZ {session}: {len(cards)} card(s). {rated} due (the user may rate each), {len(cards) - rated} "
          "practice (never rated).")
    if len(due) > len(asked) and args.practice != "only":
        print(f"{len(due) - len(asked)} more are due in this scope: another session asks them.")
    stale = open_sessions(skip=session)
    if stale:
        print("Not closed: " + ", ".join(r["id"] for r in stale[-3:]) + f". `python3 {SCRIPT} close <session>` "
              "checks its ratings and keeps its record.")
    print()
    print("\n".join(question(record, 1)))
    print()
    print(next_step(record, 1))
    return 0


# --- an apply session: the pool, the tasks ---------------------------------------------------------------

def answered(found: dict) -> list[dict]:
    """The scope's cards the user has learned: in study, with an interval of a day or more."""
    return [c for c in found["due"] + found["practice"] if c["ivl"] >= 1]


def topic_tags(card: dict, snap: dict) -> list[str]:
    return sorted(t for t in snap["notes"][card["nid"]]["tags"] if t.startswith("topic::"))


def areas(cards: list[dict], snap: dict) -> dict[str, list[dict]]:
    """The cards by area of the tag map. A card's area is the narrowest tag above it that holds AREA_MIN of these
    cards or more (its root, when none does), so the cards of one area are neighbors that a task can combine."""
    size: Counter = Counter()
    for card in cards:
        seen = set()
        for tag in topic_tags(card, snap):
            parts = tag.split("::")
            seen.update("::".join(parts[:i]) for i in range(2, len(parts) + 1))
        size.update(seen)
    groups: dict[str, list[dict]] = defaultdict(list)
    for card in cards:
        tags = topic_tags(card, snap)
        if not tags:
            groups["(no topic tag)"].append(card)
            continue
        parts = tags[0].split("::")  # a card with two tags counts in the first one's area, once
        key = "::".join(parts[:2])
        for i in range(len(parts), 2, -1):
            if size["::".join(parts[:i])] >= AREA_MIN:
                key = "::".join(parts[:i])
                break
        groups[key].append(card)
    return groups


def draw(cards: list[dict], snap: dict, seed: str) -> list[tuple[str, list[dict]]]:
    """The pool, area by area. A scope of up to POOL_ALL cards is the pool; a larger one gives POOL_DRAW, whole
    areas in an order that is random and the same for the same session."""
    share = POOL_DRAW // 2
    groups = areas(cards, snap)
    if len(cards) <= POOL_ALL:
        return [(key, groups[key]) for key in sorted(groups)]
    rng = random.Random(seed)
    order = sorted(groups)
    rng.shuffle(order)
    picked: list[tuple[str, list[dict]]] = []
    total = 0
    for key in order:
        limit = min(POOL_DRAW - total, share)
        if limit < 2:
            break
        group = groups[key]
        if len(group) < AREA_DRAW:
            continue  # too few neighbors to combine
        take = group if len(group) <= limit else sorted(rng.sample(group, limit), key=lambda c: c["cid"])
        picked.append((key, take))
        total += len(take)
    if total < MIN_POOL:  # a scope of scattered cards: no areas to keep together
        return [("(mixed)", sorted(rng.sample(cards, POOL_DRAW), key=lambda c: c["cid"]))]
    return sorted(picked)


def used_before(since_ms: int) -> Counter:
    """How many tasks of the apply sessions since `since_ms` were built from each card."""
    seen: Counter = Counter()
    for record in records():
        if is_apply(record) and record["started_ms"] >= since_ms:
            for task in record.get("tasks") or []:
                seen.update(task["sources"])
    return seen


def print_pool(record: dict) -> None:
    pool = record["pool"]
    text = notes_text([c["nid"] for c in pool])
    area = None
    for i, card in enumerate(pool, 1):
        if card["area"] != area:
            area = card["area"]
            print(f"\n## {area}  ({sum(1 for c in pool if c['area'] == area)} card(s))")
        marks = [card["bloom"] or "no bloom:: tag", f"interval {card['ivl']} d", f"lapses {card['lapses']}"]
        if card["used"]:
            marks.append(f"in {card['used']} earlier task(s)")
        print(f"\n[{i}] note {card['nid']} · " + " · ".join(marks))
        if card["nid"] not in text:
            print("(the note is no longer in Anki: don't build on it)")
            continue
        front, back = text[card["nid"]]
        print("Q: " + to_chat(front).replace("\n", "\n   "))
        print("A: " + to_chat(back).replace("\n", "\n   "))


def plan_apply(args, query: str, started: int, snap: dict, cards: list[dict]) -> int:
    n = args.n if args.n_given else APPLY_N
    if not 1 <= n <= APPLY_MAX:
        raise Fail(f"an apply session has 1 to {APPLY_MAX} tasks")
    print(f"Answered cards in study (an interval of a day or more): {len(cards)}.")
    if len(cards) < MIN_POOL:
        print(f"\nNO SESSION. An apply session builds tasks from cards the user has answered, {MIN_POOL} or more: "
              "a task combines two or more of them.")
        parked_away = count(f"({query}) is:suspended")
        if parked_away:
            print(f"{parked_away} note(s) of the scope are suspended. /bim-revive <topic> brings a topic back, a "
                  "batch a day.")
        return 0
    session = new_session_id()
    drawn = draw(cards, snap, session)
    seen = used_before(started - WINDOW * DAY * 1000)
    pool = []
    for area, group in drawn:
        for card in sorted(group, key=lambda c: (topic_tags(c, snap), c["cid"])):
            tags = snap["notes"][card["nid"]]["tags"]
            pool.append({"cid": card["cid"], "nid": card["nid"], "area": area, "ivl": card["ivl"],
                         "lapses": card["lapses"], "used": seen[card["cid"]],
                         "bloom": next((t for t in sorted(tags) if t.startswith("bloom::")), None)})
    tasks = min(n, len(pool) // 2)
    record = {"id": session, "mode": APPLY, "started_ms": started, "query": query, "asked_for": tasks,
              "in_scope": {"answered": len(cards)}, "pool": pool, "tasks": [], "cards": [], "closed": None}
    save(record)

    print(f"\nAPPLY {session}: up to {tasks} task(s), built from a pool of {len(pool)} card(s). Nothing is rated.")
    if tasks < n:
        print(f"{n} were asked for: a pool of {len(pool)} gives {tasks}, two cards a task.")
    if len(pool) < len(cards):
        print(f"The pool is {len(pool)} of the scope's {len(cards)}, from {len(drawn)} area(s): "
              + ", ".join(f"{area} ({len(group)})" for area, group in drawn)
              + ". Another session draws other areas; a narrower scope names the area.")
    stale = open_sessions(skip=session)
    if stale:
        print("Not closed: " + ", ".join(r["id"] for r in stale[-3:]) + f". `python3 {SCRIPT} close <session>` "
              "keeps its record.")
    print("\nThe pool: for you, not for the user. They see no card of it, and no note ID, before they answered.")
    print_pool(record)
    print(f"\nNext: write the tasks, then save them before you ask the first one:\n"
          f"  python3 {SCRIPT} tasks {session} 1=<form>:<i>,<i> 2=<form>:<i>,<i>,<i> …   "
          "(<i>: a card's number in the pool)")
    return 0


def load_apply(session: str) -> dict:
    record = load(session)
    if not is_apply(record):
        raise Fail(f"session {record['id']} is a session of cards, not an apply session")
    return record


def cmd_pool(args) -> int:
    record = load_apply(args.session)
    print(f"APPLY {record['id']} · {record['query']} · a pool of {len(record['pool'])} card(s)"
          + (" · closed" if record.get("closed") else ""))
    print_pool(record)
    if record["tasks"]:
        number = {c["cid"]: i for i, c in enumerate(record["pool"], 1)}
        print("\nTasks:")
        for k, task in enumerate(record["tasks"], 1):
            print(f"  {k} · {task['form']} · cards " + ", ".join(str(number[c]) for c in task["sources"])
                  + f" · {task['grade'] or 'not graded'}")
    return 0


def cmd_tasks(args) -> int:
    record = load_apply(args.session)
    if record.get("closed"):
        raise Fail(f"session {record['id']} is closed: `plan --apply` starts another")
    if any(t["grade"] for t in record["tasks"]):
        raise Fail("a task of this session has its grade already: the tasks can't be replaced now")
    pool = record["pool"]
    tasks = []
    for item in args.tasks:
        m = re.fullmatch(r"(\d+)=([a-z][a-z-]*):(\d+(?:,\d+)*)", item.strip().lower())
        if not m:
            raise Fail(f"'{item}': write <k>=<form>:<i>,<i>, e.g. 2=pipeline:3,17 (the cards' numbers in the pool)")
        if int(m.group(1)) != len(tasks) + 1:
            raise Fail(f"'{item}': the tasks are numbered from 1, in the order they are asked")
        picks = [int(i) for i in m.group(3).split(",")]
        if len(set(picks)) != len(picks) or not all(1 <= i <= len(pool) for i in picks):
            raise Fail(f"'{item}': the pool has cards 1 to {len(pool)}, each once in a task")
        tasks.append({"form": m.group(2), "sources": [pool[i - 1]["cid"] for i in picks], "grade": None,
                      "missed": []})
    if len(tasks) > APPLY_MAX:
        raise Fail(f"an apply session has at most {APPLY_MAX} tasks")
    record["tasks"] = tasks
    save(record)
    single = sum(1 for t in tasks if len(t["sources"]) == 1)
    cards = {cid for t in tasks for cid in t["sources"]}
    print(f"Saved: {len(tasks)} task(s) of {record['id']}, built from {len(cards)} of the pool's {len(pool)} "
          "card(s).")
    if single * 2 > len(tasks):
        print(f"{single} of them have one source card. A task is meant to combine: keep a one-card task for a "
              "principle put to a new case, and rewrite the others.")
    print("Ask task 1. Name no source card and no note ID before the user answered.")
    return 0


def read_task_results(record: dict, results: list[str]) -> None:
    """`1=right 2=partial:8 3=wrong:5,21`: a task's grade, and the pool numbers of the source cards whose fact
    the answer missed."""
    number = {i: c["cid"] for i, c in enumerate(record["pool"], 1)}
    for item in results:
        m = re.fullmatch(r"(\d+)=([a-z]+)(?::([a-z0-9,]+))?", item.strip().lower())
        if not m:
            raise Fail(f"'{item}': write <k>=<grade>[:<i>,<i>], e.g. 2=partial:8 or 3=right")
        k, grade, missed = int(m.group(1)), m.group(2), m.group(3)
        if grade not in GRADES:
            raise Fail(f"'{item}': the grade is one of {', '.join(GRADES)}")
        if not 1 <= k <= len(record["tasks"]):
            raise Fail(f"'{item}': session {record['id']} has tasks 1 to {len(record['tasks'])}. Save a task's "
                       "source cards with `tasks` before its grade")
        task = record["tasks"][k - 1]
        cids = []
        if missed:
            if missed in RATINGS or not re.fullmatch(r"\d+(,\d+)*", missed):
                raise Fail(f"'{item}': an apply session records no rating. After the grade come the pool numbers "
                           "of the source cards whose fact was missed. If rate_card was called, say so to the "
                           "user: Anki's Edit → Undo takes the last answer back.")
            cids = [number.get(int(i)) for i in missed.split(",")]
            if not all(cid in task["sources"] for cid in cids):
                raise Fail(f"'{item}': a missed card is one of the task's own source cards")
        task["grade"], task["missed"] = grade, cids


def close_apply(args, record: dict) -> int:
    read_task_results(record, args.results)
    snap = snapshot(args.profile, record["started_ms"])
    cids = {c["cid"] for c in record["pool"]}
    logged = sum(1 for _, cid, ease, _ in snap["log"] if cid in cids and ease)
    record["closed"] = int(time.time() * 1000)
    record["answers_in_log"] = logged
    save(record)

    tasks = record["tasks"]
    asked = [t for t in tasks if t["grade"]]
    grades = Counter(t["grade"] for t in asked)
    print(f"APPLY {record['id']} closed · {record['query']}")
    print(f"Tasks: {len(asked)} asked of {len(tasks)} written" + (": " if asked else "") + ", ".join(
        f"{grades[g]} {g}" for g in GRADES if grades[g]) + ".")
    if asked:
        forms = Counter(t["form"] for t in asked)
        print("Forms: " + ", ".join(f"{form} {n}" for form, n in forms.most_common()) + ".")
        print(f"Built from {len({c for t in asked for c in t['sources']})} of the pool's {len(record['pool'])} "
              "card(s).")
    note = {c["cid"]: c["nid"] for c in record["pool"]}
    missed = [(k, cid) for k, t in enumerate(tasks, 1) for cid in t["missed"]]
    if missed:
        print(f"Source cards whose fact was missed: {len({cid for _, cid in missed})}.")
        for k, cid in missed:
            print(f"  task {k} · note {note[cid]}")
        print("No tag and no rating: a task is harder than the card. Each comes up in its own reviews.")
    if logged:
        print(f"Review log: {logged} answer(s) on the pool's cards since the session started. An apply session "
              "rates nothing, so they are reviews done in Anki meanwhile: say the number to the user.")
    else:
        print("Review log: no answer on the pool's cards since the session started. Nothing was rated.")
    print(f"\nRecord: {record_path(record['id']).relative_to(REPO)}")
    return 0


# --- ask, answer ---------------------------------------------------------------------------------------

def cmd_ask(args) -> int:
    record = load(args.session)
    print("\n".join(question(record, args.k)))
    print()
    print(next_step(record, args.k))
    return 0


def still_due(card: dict) -> bool:
    """Whether Anki still calls the card due in its own deck: not answered, suspended, or pulled into a filtered
    deck since the plan."""
    return count(f"cid:{card['cid']} is:due -deck:filtered") == 1


def cmd_answer(args) -> int:
    record = load(args.session)
    card = card_of(record, args.k)
    if record.get("closed"):
        raise Fail(f"session {record['id']} is closed: `plan` starts another")
    back, tags = note_text(card["nid"], "Back")
    total = len(record["cards"])
    if card["kind"] == "due" and not still_due(card):
        card["kind"], card["why"] = "practice", "no longer due: answered, suspended, or moved since the plan"
    card["revealed"] = card["revealed"] or int(time.time() * 1000)
    save(record)

    marks = [f"lapses {card['lapses']}"] + (["leech"] if card["leech"] else []) + card["meta"]
    print(f"Card {args.k} of {total} · note {card['nid']} · card {card['cid']} · " + " · ".join(marks))
    print("Back:")
    print(to_chat(back) if back is not None else f"(note {card['nid']} is no longer in Anki)")
    shown = [t for t in tags if t.startswith(("topic::", "bloom::")) or t == "anchor"]
    if shown:
        print("Tags: " + " ".join(sorted(shown)))
    if back is None:
        print("Rating: NO. The note is gone.")
    elif card["kind"] == "due":
        print(f"Rating: ALLOWED. If the user chooses one in this card's dialog: rate_card card_id {card['cid']}, "
              "once, with that rating. No rating chosen: no call.")
    else:
        print(f"Rating: NO. Practice only ({card['why']}). Never call rate_card for this card.")

    print("\n---")
    if args.k < total:
        print("\n".join(question(record, args.k + 1)))
        print()
        print(next_step(record, args.k + 1))
    else:
        print(f"That was the last card. Next: python3 {SCRIPT} close {record['id']} <k>=<grade>[:<rating>] …")
    return 0


# --- mark, close ---------------------------------------------------------------------------------------

def read_results(record: dict, results: list[str]) -> None:
    """`3=wrong:again 4=right 5=partial 6=skipped`: the grade of a card, and the rating recorded for it, if any."""
    for item in results:
        m = re.fullmatch(r"(\d+)=([a-z]+)(?::([a-z1-4]+))?", item.strip().lower())
        if not m:
            raise Fail(f"'{item}': write <k>=<grade>[:<rating>], e.g. 3=wrong:again or 4=right")
        k, grade, rating = int(m.group(1)), m.group(2), m.group(3)
        if grade not in GRADES:
            raise Fail(f"'{item}': the grade is one of {', '.join(GRADES)}")
        card = card_of(record, k)
        value = None
        if rating:
            value = RATINGS.get(rating) or (int(rating) if rating.isdigit() else None)
            if value not in RATING_NAMES:
                raise Fail(f"'{item}': the rating is one of {', '.join(RATINGS)} (or 1 to 4)")
            if card["kind"] != "due":
                raise Fail(f"'{item}': card {k} is a practice card and can't have a rating. If rate_card was "
                           "called for it, say so to the user: Anki's Edit → Undo takes the last answer back.")
        card["grade"], card["claimed"] = grade, value


def cmd_mark(args) -> int:
    record = load(args.session)
    if is_apply(record):
        read_task_results(record, args.results)
        save(record)
        done = sum(1 for t in record["tasks"] if t["grade"])
        print(f"Saved: {done} of {len(record['tasks'])} task(s) of {record['id']} have a grade.")
        return 0
    read_results(record, args.results)
    save(record)
    done = sum(1 for c in record["cards"] if c["grade"])
    print(f"Saved: {done} of {len(record['cards'])} card(s) of {record['id']} have a grade.")
    return 0


def verify(record: dict, log: list[tuple]) -> list[str]:
    """Set each card's `rating` from the review log since the session started, and return what doesn't match."""
    rows = defaultdict(list)
    for _, cid, ease, kind in log:
        rows[cid].append((ease, kind))
    problems = []
    for k, card in enumerate(record["cards"], 1):
        answers = [ease for ease, kind in rows.get(card["cid"], []) if ease]
        card["rating"] = answers[-1] if answers else None
        claimed = card.get("claimed")
        label = f"card {k} (card {card['cid']}, note {card['nid']})"
        if card["kind"] != "due" and answers:
            problems.append(f"{label} is a practice card ({card['why']}), and the review log has "
                            f"{len(answers)} answer(s) for it since the session started")
        elif claimed and not answers:
            problems.append(f"{label}: {RATING_NAMES[claimed]} was to be recorded, and the review log has no "
                            "answer for it")
        elif claimed and answers != [claimed]:
            got = ", ".join(RATING_NAMES.get(a, str(a)) for a in answers)
            problems.append(f"{label}: {RATING_NAMES[claimed]} was to be recorded, and the review log has: {got}")
        elif not claimed and answers:
            got = ", ".join(RATING_NAMES.get(a, str(a)) for a in answers)
            problems.append(f"{label}: no rating was recorded by the quiz, and the review log has: {got} "
                            "(answered in Anki during the session?)")
    return problems


def cmd_close(args) -> int:
    record = load(args.session)
    if is_apply(record):
        return close_apply(args, record)
    read_results(record, args.results)
    snap = snapshot(args.profile, record["started_ms"])
    problems = verify(record, snap["log"])
    record["closed"] = int(time.time() * 1000)
    record["problems"] = problems
    save(record)

    cards = record["cards"]
    asked = [c for c in cards if c["revealed"] or c["grade"]]
    grades = Counter(c["grade"] or "no grade" for c in asked)
    print(f"QUIZ {record['id']} closed · {record['query']}")
    print(f"Asked: {len(asked)} of {len(cards)} card(s)" + (": " if asked else "") + ", ".join(
        f"{grades[g]} {g}" for g in (*GRADES, "no grade") if grades[g]) + ".")
    rated = [c for c in cards if c["rating"]]
    by_rating = Counter(RATING_NAMES.get(c["rating"], str(c["rating"])) for c in rated)
    if rated:
        print(f"In Anki's review log: {len(rated)} answer(s): " + ", ".join(
            f"{name} {by_rating[name]}" for name in RATING_NAMES.values() if by_rating[name]) + ".")
    else:
        print("In Anki's review log: no answer from this session. Nothing was rated.")
    print(f"Practice only, the schedule untouched: {sum(1 for c in asked if not c['rating'])}.")
    again = by_rating.get("Again", 0)
    if again:
        print(f"Answered Again: {again}. They are relearning and come up again today, in Anki or in another quiz.")

    if problems:
        print("\nDOES NOT MATCH:")
        for line in problems:
            print(f"  {line}")
        print("Tell the user each line as it is. Don't rate a card again to repair it: Anki's Edit → Undo takes "
              "back the last answer, and the card's history is in Anki's browser (Card Info).")

    seen = earlier_misses(record["started_ms"] - WINDOW * DAY * 1000, skip=record["id"])
    failing, once = [], 0
    for k, card in enumerate(cards, 1):
        if card["grade"] not in MISSES:
            continue
        history = []
        if card["leech"]:
            history.append("leech")
        if card["lapses"] >= REPEAT:
            history.append(f"{card['lapses']} lapses")
        if card["again_before"]:
            history.append(f"Again {card['again_before']}x in the {WINDOW} days before")
        if seen[card["nid"]]:
            history.append(f"missed in {seen[card['nid']]} earlier quiz(zes)")
        if history:
            failing.append((k, card, history))
        else:
            once += 1
    if failing:
        print("\nKeeps failing (missed here, and before):")
        for k, card, history in failing:
            queued = f" · already queued: {' '.join(card['meta'])}" if card["meta"] else ""
            print(f"  card {k} · note {card['nid']} · {card['grade']} · " + ", ".join(history) + queued)
    if once:
        print(f"\nMissed once, with no history: {once}. Ordinary forgetting: no tag.")
    pool = (record.get("in_scope") or {}).get("answered", 0)
    if pool >= MIN_POOL:
        print(f"\nApply: the scope has {pool} answered card(s), enough for a session of tasks (`plan --apply`).")
    print(f"\nRecord: {record_path(record['id']).relative_to(REPO)}")
    return 1 if problems else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", help="Anki profile name (default: the only profile with a collection)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("plan", help="pick the session's cards, write its record, print the first question")
    p.add_argument("--query", help=f"Anki search for the scope (default: {HOME_SCOPE})")
    p.add_argument("-n", type=int, help=f"cards to ask (default {DEFAULT_N}), or tasks with --apply (default "
                                        f"{APPLY_N})")
    p.add_argument("--apply", action="store_true",
                   help="an apply session: tasks that Claude builds from the scope's answered cards; nothing is "
                        "rated")
    p.add_argument("--practice", choices=("ask", "fill", "no", "only"), default="ask",
                   help="cards that are not due: ask first when too few are due (default), fill up with them, "
                        "never, or a session where nothing is rated")
    p.set_defaults(func=cmd_plan)

    p = sub.add_parser("ask", help="print a question again")
    p.add_argument("session")
    p.add_argument("k", type=int)
    p.set_defaults(func=cmd_ask)

    p = sub.add_parser("answer", help="print a card's Back and whether it may be rated, then the next question")
    p.add_argument("session")
    p.add_argument("k", type=int)
    p.set_defaults(func=cmd_answer)

    results = ("<k>=<grade>[:<rating>]: right, partial, wrong, or skipped; again, hard, good, or easy if recorded. "
               "An apply session: <k>=<grade>[:<i>,<i>], the pool numbers of the source cards that were missed")
    p = sub.add_parser("pool", help="an apply session: print its pool again, and the tasks saved so far")
    p.add_argument("session")
    p.set_defaults(func=cmd_pool)

    p = sub.add_parser("tasks", help="an apply session: save each task's form and source cards")
    p.add_argument("session")
    p.add_argument("tasks", nargs="+", help="<k>=<form>:<i>,<i>: the task's form, and its source cards by their "
                                            "numbers in the pool")
    p.set_defaults(func=cmd_tasks)

    p = sub.add_parser("mark", help="save grades during a long session")
    p.add_argument("session")
    p.add_argument("results", nargs="+", help=results)
    p.set_defaults(func=cmd_mark)

    p = sub.add_parser("close", help="save the grades, check the ratings against the review log, summarize")
    p.add_argument("session")
    p.add_argument("results", nargs="*", help=results)
    p.set_defaults(func=cmd_close)

    args = ap.parse_args()
    try:
        return args.func(args)
    except Fail as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, ConnectionError, TimeoutError) as exc:
        print(f"Can't reach Anki ({exc}). {unreachable('run a quiz')}", file=sys.stderr)
        return 2
    except RuntimeError as exc:  # the add-on refused a call: a search it can't parse
        print(f"Anki reported an error: {exc}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as exc:  # a record that is missing or unreadable
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
