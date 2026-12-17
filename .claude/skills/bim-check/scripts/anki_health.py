#!/usr/bin/env python3
"""Deterministic health checks for the notes in the Anki collection.

Reads notes through the AnkiMCP add-on (read-only calls: find_notes, notes_info)
and checks them against the rules in docs/ANKI_SYSTEM.md and the card rules in
.claude/skills/bim-write/references/card-rules.md. Changes nothing.

Usage (from the repo root, Anki running):
    python3 .claude/skills/bim-check/scripts/anki_health.py                      # deck:default, summary
    python3 .claude/skills/bim-check/scripts/anki_health.py -v                   # every finding
    python3 .claude/skills/bim-check/scripts/anki_health.py --query 'tag:topic::git*'
    python3 .claude/skills/bim-check/scripts/anki_health.py --json out.json      # findings as JSON too
    python3 .claude/skills/bim-check/scripts/anki_health.py --like 1776194989700 # one note's closest cards
    python3 .claude/skills/bim-check/scripts/anki_health.py --drafts drafts.json # cards not in Anki yet
    python3 .claude/skills/bim-check/scripts/anki_health.py --drafts drafts.json --suspended # and the suspended notes
    python3 .claude/skills/bim-check/scripts/anki_health.py --notes notes.json   # notes from a file, no Anki

The pair checks (duplicates, look-alikes, subset pairs, a leech's look-alike) compare each note in the scope
with every note of the pool, whatever its topic. The pool is deck:default (--pool) plus the scope, so a narrow
scope such as tag:leech still finds a twin elsewhere in the deck. Notes already tagged meta::delete-candidate
are left out of the pair checks.

--notes reads the notes from a JSON file instead of Anki: a list of notes as notes_info returns them (noteId,
modelName, tags, fields). The file is the scope and the pool. The two checks that need Anki's search (card
state, edit date) are skipped.

--drafts compares cards that are not in Anki yet with the pool, before bim-write, bim-fix, or bim-review adds them. The
file is a JSON list of drafts: {"n": <the card's number>, "front": <HTML>, "back": <HTML>, "tags": [<tags>]}.
For each draft it lists the rules the card breaks (the checks of a note, run on the draft), the cards closest to
it (the pool's and the batch's other drafts, as --like does), and the closest notes on the draft's own topic::
tags, where the same fact in other words usually sits. With --notes, that file is the pool.

A note whose cards are all suspended is marked in that list: [suspended, never studied] or [suspended, studied
before], with what holds it back when another skill has to deal with it first (a meta:: tag, a red flag, a leech, a
card that never consolidated, an open bim-review batch: the kinds bim-revive holds back). --suspended also lists the
suspended notes on the drafts' topic:: tags that no draft has as a close one, the closest first: what bim-write offers
to bring back. In a --notes file, a note's state is in three optional keys: "suspended" and "studied" (true or false)
and "flag" (a number).

Exit code 0 when the run finishes (findings never fail it), 2 when Anki can't be reached, a file can't be read,
or the note of --like doesn't exist. Standard library only.
"""

from __future__ import annotations

import argparse
import difflib
import html
import json
import math
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.dont_write_bytecode = True  # no __pycache__ in scripts/
sys.path.insert(0, str(REPO / "scripts"))
import lint_taxonomy  # noqa: E402  (reuses the taxonomy parser, so "defined tag" means the same thing)
from anki_mcp import call, unreachable  # noqa: E402  (the shared AnkiMCP client)

SYSTEM_DOC = REPO / "docs" / "ANKI_SYSTEM.md"
NOTE_TYPE = "xbasic"
BLOOMS = {"bloom::remember", "bloom::understand", "bloom::apply", "bloom::analyze", "bloom::evaluate"}
PRE_MAX = 35            # card-rules.md: lines inside <pre> stay at 35 characters or fewer
ANSWER_WORDS = 15       # card-rules.md says under 10 words; 15 leaves room before flagging
QUESTION_WORDS = 25     # card-rules.md: a soft cap of about 25 words on the front, a <pre> block not counted
STALE_DAYS = 90         # a meta:: tag on a note not edited for this long is deferred maintenance
POOL = "deck:default"   # the notes every note is compared with in the pair checks

# The pair checks compare content words: lower case, a plural -s cut, the words of STOP left out, hints
# (a bracketed [note] on the back) not counted. "Shared" is the Jaccard similarity of two such word sets.
LOOK_ALIKE = 0.8        # question and answer words shared by two cards whose answers differ
SAME_ANSWER = 0.3       # question and answer words shared by two cards with the same answer
SAME_ANSWER_FUZZY = 0.85  # answer words shared by two prose answers of 4+ words that count as the same answer
SUBSET_COVER = 0.8      # share of the smaller card's words, weighted by rarity, found in the larger card
LEECH_LIKE = 0.5        # question words a leech shares with a card it may be confused with
LEECH_NEIGHBORS = 3     # look-alikes listed per leech
LIKE_MIN = 0.3          # --like lists cards that share at least this much of the question or of the card
LIKE_LIMIT = 5          # cards listed by --like, and per draft by --drafts
TAG_LIMIT = 10          # notes on a draft's own topic:: tags listed by --drafts, the closest first
PARKED_LIMIT = 40       # suspended notes on the drafts' topic:: tags printed by --suspended (--json has them all)
UNSTABLE = 3            # lapses that make a card still in learning "never consolidated" (as bim-revive counts them)
STOP = frozenset("a an the of in on to as is are do does what which how many s it its for with by at "
                 "from that this be you your can when where why who".split())
# A question with one of these asks for several things. Only such a card can hold another card's fact (subset):
# a card that adds a flag or a condition to a shorter one asks a different question, and is left alone.
SEVERAL = frozenset("and both each two three four five six seven eight nine ten".split())

# name -> (severity, description). Severity: error = breaks a system rule, warn = breaks a card rule,
# info = a candidate for a closer look.
CHECKS = {
    "missing-topic":       ("error", "no topic:: tag"),
    "too-many-topics":     ("error", "more than 3 topic:: tags"),
    "topic-undefined":     ("error", "topic:: tag that no file in topic/ defines"),
    "bloom-count":         ("error", "not exactly one bloom:: tag"),
    "bloom-unknown":       ("error", "bloom:: tag outside the five levels"),
    "meta-unknown":        ("error", "meta:: tag that docs/ANKI_SYSTEM.md doesn't define (typo or invented)"),
    "delete-multi-reason": ("error", "more than one meta::delete-candidate:: reason"),
    "delete-not-parked":   ("error", "delete candidate that isn't red-flagged and suspended"),
    "delete-anchor":       ("error", "anchor note marked as a delete candidate"),
    "note-type":           ("error", f"note type isn't {NOTE_TYPE}"),
    "empty-field":         ("error", "Front or Back is empty"),
    "cloze-syntax":        ("warn",  "{{c1::…}} cloze syntax in a Q/A note"),
    "nbsp":                ("warn",  "&nbsp; or a non-breaking space"),
    "markdown":            ("warn",  "Markdown (backticks or **bold**) outside <pre>"),
    "pre-too-long":        ("warn",  f"line inside <pre> longer than {PRE_MAX} characters"),
    "duplicate-exact":     ("warn",  "same question text as another note"),
    "same-answer":         ("info",  f"same answer as another note and ≥{int(SAME_ANSWER * 100)}% of words shared: likely the same fact"),
    "subset":              ("info",  "its fact is inside a card that asks for several things, or it is that larger card"),
    "look-alike":          ("info",  f"≥{int(LOOK_ALIKE * 100)}% of words shared with a note that asks about something else"),
    "long-question":       ("info",  f"question over {QUESTION_WORDS} words outside <pre>"),
    "long-answer":         ("info",  f"answer over {ANSWER_WORDS} words outside code"),
    "leech":               ("info",  "Anki tagged it leech"),
    "leech-look-alike":    ("info",  f"leech whose question shares ≥{int(LEECH_LIKE * 100)}% of its words with another card's"),
    "stale-meta":          ("info",  f"meta:: tag on a note not edited for {STALE_DAYS}+ days"),
}

TAG_RE = re.compile(r"<[^>]+>")
PRE_RE = re.compile(r"<pre\b[^>]*>(.*?)</pre>", re.S | re.I)
CODE_RE = re.compile(r"<code\b[^>]*>.*?</code>", re.S | re.I)
CODE_OR_PRE_RE = re.compile(r"<(pre|code)\b[^>]*>.*?</\1>", re.S | re.I)
HELD_RE = re.compile(r"\x00(\d+)\x00")
BR_RE = re.compile(r"<br\s*/?>|</div>|</p>", re.I)
HINT_RE = re.compile(r"\[[^\]]*\]")
WORD_RE = re.compile(r"[a-z0-9_]+")
META_DOC_RE = re.compile(r"`(meta::[a-z-]+(?:::[a-z-]+)*)`")


# --- AnkiMCP ---------------------------------------------------------------------------------------

def find_all(query: str) -> list[int]:
    ids, offset = [], 0
    while True:
        page = call("find_notes", {"query": query, "limit": 500, "offset": offset})
        ids += page["noteIds"]
        if not page.get("hasMore"):
            return ids
        offset += 500


def notes_info(ids: list[int]) -> list[dict]:
    out = []
    for i in range(0, len(ids), 100):
        out += call("notes_info", {"notes": ids[i:i + 100]})["notes"]
    return out


# --- reference data from the repo --------------------------------------------------------------------

def defined_topic_tags() -> set[str]:
    tags: set[str] = set()
    for path in sorted(lint_taxonomy.TOPIC_DIR.glob("*.md")):
        tags |= lint_taxonomy.lint_file(path).tags
    # A card may carry a parent of a defined tag.
    parents = {"::".join(t.split("::")[:i]) for t in tags for i in range(2, t.count("::") + 1)}
    return tags | parents


def meta_tags() -> set[str]:
    """The meta:: tags that the meta:: section of docs/ANKI_SYSTEM.md defines."""
    text = SYSTEM_DOC.read_text(encoding="utf-8")
    section = text.split("## `meta::` Tag Taxonomy", 1)[1].split("\n---", 1)[0]
    return set(META_DOC_RE.findall(section))


# --- text helpers -------------------------------------------------------------------------------------

def plain(fragment: str) -> str:
    return html.unescape(TAG_RE.sub(" ", BR_RE.sub("\n", fragment)))


def snippet(front: str, n: int = 60) -> str:
    s = " ".join(plain(front).split())
    return s if len(s) <= n else s[:n - 1] + "…"


def front_back(note: dict) -> tuple[str, str]:
    fields = note["fields"]
    if "Front" in fields and "Back" in fields:
        return fields["Front"]["value"], fields["Back"]["value"]
    ordered = [f["value"] for f in sorted(fields.values(), key=lambda f: f["order"])]
    return (ordered + ["", ""])[0], (ordered + ["", ""])[1]


def delete_candidate(note: dict) -> bool:
    return any(t.startswith("meta::delete-candidate") for t in note["tags"])


# --- comparing two cards ----------------------------------------------------------------------------------

def content(text: str) -> frozenset[str]:
    """The content words of plain text: lower case, stop words out, a plural -s cut."""
    return frozenset(w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w
                     for w in WORD_RE.findall(text.lower()) if w not in STOP)


def answer_html(back: str) -> str:
    """The back without its hints. A bracket inside <code> or <pre> is code, not a hint, so it stays."""
    held: list[str] = []

    def hold(m: re.Match) -> str:
        held.append(m.group(0))
        return f"\x00{len(held) - 1}\x00"

    masked = HINT_RE.sub(" ", CODE_OR_PRE_RE.sub(hold, back))
    return HELD_RE.sub(lambda m: held[int(m.group(1))], masked)


class Card:
    """What the pair checks compare: a note's question and answer as word sets, and its answer as written."""

    def __init__(self, note: dict):
        self.front, self.back = front_back(note)
        self.front_key = " ".join(plain(self.front).split())  # case kept: -d and -D differ
        answer = plain(answer_html(self.back))
        self.question = content(plain(self.front))
        self.named = content(" ".join(plain(m.group(0)) for m in CODE_OR_PRE_RE.finditer(self.front)))  # code it names
        self.answer = content(answer)
        self.all = self.question | self.answer
        tokens = [t.strip(".,;:") or t for t in answer.split()]
        self.tokens = tuple(t for t in tokens if t not in ("—", "–", "-"))
        self.code = bool(CODE_OR_PRE_RE.search(self.back))  # code is compared with its case, prose without
        self.topics = {t for t in note["tags"] if t.startswith("topic::")}
        self.leech = any(t.lower() == "leech" for t in note["tags"])


def jaccard(a: frozenset[str], b: frozenset[str]) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def answer_tokens(a: Card, b: Card) -> tuple[tuple[str, ...], tuple[str, ...]]:
    if a.code and b.code:
        return a.tokens, b.tokens
    return tuple(t.lower() for t in a.tokens), tuple(t.lower() for t in b.tokens)


def same_answer(a: Card, b: Card) -> bool:
    """The same answer text, or two prose answers of 4+ words that share nearly all of them."""
    ta, tb = answer_tokens(a, b)
    if ta and ta == tb:
        return True
    return (not (a.code and b.code) and min(len(a.answer), len(b.answer)) >= 4
            and jaccard(a.answer, b.answer) >= SAME_ANSWER_FUZZY)


def parallel(a: Card, b: Card) -> bool:
    """Whether two questions differ only in the code each one names (thenThrow / doThrow): parallel cards about
    two things, not one fact asked twice, even when the answer is the same."""
    mine, theirs = a.question - b.question, b.question - a.question
    return bool(mine) and bool(theirs) and mine <= a.named and theirs <= b.named


def holds(large: Card, small: Card) -> bool:
    """Whether the larger card asks for several things and its answer has the smaller answer in it, word for word."""
    ts, tl = answer_tokens(small, large)
    n = len(ts)
    return (0 < n < len(tl) and bool(large.question & SEVERAL)
            and any(tl[i:i + n] == ts for i in range(len(tl) - n + 1)))


def rarity(cards: dict[int, Card]) -> dict[str, float]:
    """A weight per word: the fewer cards use it, the more it says about a card."""
    df = Counter(w for c in cards.values() for w in c.all)
    return {w: math.log(1 + len(cards) / n) for w, n in df.items()}


def covered(small: Card, large: Card, weight: dict[str, float]) -> float:
    """The share of the smaller card's words found in the larger card, rare words counting for more."""
    total = sum(weight[w] for w in small.all)
    return sum(weight[w] for w in small.all & large.all) / total if total else 0.0


def differs(a: Card, b: Card, limit: int = 5) -> str:
    """The words each question has that the other lacks: what tells two look-alike cards apart."""
    def only(mine: str, theirs: str) -> str:
        other = {t.strip(".,;:?!\"'“”").lower() for t in plain(theirs).split()}
        seen, out = set(), []
        for token in plain(mine).split():
            word = token.strip(".,;:?!\"'“”")
            if word and word.lower() not in other and word.lower() not in STOP and word.lower() not in seen:
                seen.add(word.lower())
                out.append(word)
        return " ".join(out[:limit]) + (" …" if len(out) > limit else "") if out else "—"

    mine, theirs = only(a.front, b.front), only(b.front, a.front)
    return "the questions use the same words" if mine == theirs == "—" else f"questions differ: {mine} / {theirs}"


def candidates(cards: dict[int, Card]):
    """Every pair of cards that shares two or more content words, as (a, b, shared), with a < b."""
    index: dict[str, list[int]] = defaultdict(list)
    for a in sorted(cards):
        shared: dict[int, int] = defaultdict(int)
        for w in cards[a].all:
            for b in index[w]:
                shared[b] += 1
            index[w].append(a)
        for b, n in shared.items():
            if n >= 2:
                yield b, a, n


# --- checks -------------------------------------------------------------------------------------------

def check_note(note: dict, topics: set[str], meta_now: set[str]) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    tags = note["tags"]
    front, back = front_back(note)

    topic = [t for t in tags if t.startswith("topic::")]
    if not topic:
        found.append(("missing-topic", ""))
    if len(topic) > 3:
        found.append(("too-many-topics", f"{len(topic)} tags"))
    for t in topic:
        if t not in topics:
            found.append(("topic-undefined", t))
    bloom = [t for t in tags if t.startswith("bloom::")]
    if len(bloom) != 1:
        found.append(("bloom-count", ", ".join(bloom) or "none"))
    for t in bloom:
        if t not in BLOOMS:
            found.append(("bloom-unknown", t))

    meta = [t for t in tags if t.startswith("meta::")]
    for t in meta:
        if t not in meta_now:
            close = difflib.get_close_matches(t, sorted(meta_now), n=1, cutoff=0.6)
            found.append(("meta-unknown", f"{t}" + (f" (closest: {close[0]})" if close else "")))
    reasons = [t for t in meta if t.startswith("meta::delete-candidate::")]
    if len(reasons) > 1:
        found.append(("delete-multi-reason", ", ".join(reasons)))

    if note["modelName"] != NOTE_TYPE:
        found.append(("note-type", note["modelName"]))
        return found  # the field checks below assume a Front/Back note
    for name, value in (("Front", front), ("Back", back)):
        if not plain(value).strip():
            found.append(("empty-field", name))
    raw = front + back
    if "{{c" in raw and "::" in raw:
        found.append(("cloze-syntax", ""))
    if "&nbsp;" in raw or "\xa0" in raw:
        found.append(("nbsp", ""))
    outside_pre = PRE_RE.sub(" ", raw)
    if "`" in plain(outside_pre) or re.search(r"\*\*[^*\s][^*]*\*\*", plain(outside_pre)):
        found.append(("markdown", ""))
    for block in PRE_RE.findall(raw):
        long = [ln for ln in plain(block).split("\n") if len(ln.rstrip()) > PRE_MAX]
        if long:
            worst = max(long, key=len).rstrip()
            found.append(("pre-too-long", f"{len(worst)} chars: {worst[:50]}"))
            break
    question = plain(PRE_RE.sub(" ", front))  # inline <code> is part of the sentence, so it counts
    n = len(question.split())
    if n > QUESTION_WORDS:
        found.append(("long-question", f"{n} words"))
    answer = plain(HINT_RE.sub(" ", CODE_RE.sub(" ", PRE_RE.sub(" ", back))))
    n = len(answer.split())
    if n > ANSWER_WORDS:
        found.append(("long-answer", f"{n} words"))
    return found


def pairs(scope: list[dict], pool: list[dict]) -> list[tuple[str, int, str, int, float]]:
    """The pair checks, as (check, note ID, detail, the other note's ID, score). Findings are for the notes in
    scope; each is compared with every note of the pool."""
    in_scope = {n["noteId"] for n in scope}
    cards = {n["noteId"]: Card(n) for n in pool if not delete_candidate(n) and n["modelName"] == NOTE_TYPE}
    found: list[tuple[str, int, str, int, float]] = []

    def add(check: str, a: int, b: int, score: float, detail_a: str, detail_b: str) -> None:
        for note_id, other, detail in ((a, b, detail_a), (b, a, detail_b)):
            if note_id in in_scope:
                found.append((check, note_id, detail, other, score))

    by_front: dict[str, list[int]] = defaultdict(list)
    for note_id, card in cards.items():
        if card.front_key:
            by_front[card.front_key].append(note_id)
    exact = set()
    for ids in by_front.values():
        for a, b in combinations(ids, 2):
            exact.add((min(a, b), max(a, b)))
            add("duplicate-exact", a, b, 1.0, f"same question as {b}", f"same question as {a}")

    weight = rarity(cards)
    likes: dict[int, list[tuple[float, int]]] = defaultdict(list)
    for a, b, shared in candidates(cards):
        if (a, b) in exact:
            continue
        ca, cb = cards[a], cards[b]
        sim = shared / (len(ca.all) + len(cb.all) - shared)
        q = jaccard(ca.question, cb.question)
        for leech, other in ((a, b), (b, a)):
            if cards[leech].leech and leech in in_scope and q >= LEECH_LIKE:
                likes[leech].append((q, other))
        if min(len(ca.all), len(cb.all)) < 3:
            continue
        apart = "" if ca.topics & cb.topics else "; no topic:: tag in common"
        same = same_answer(ca, cb)
        if same and not parallel(ca, cb):
            if sim >= SAME_ANSWER:
                add("same-answer", a, b, sim, f"same answer as {b}, {sim:.0%} of words shared; {differs(ca, cb)}{apart}",
                    f"same answer as {a}, {sim:.0%} of words shared; {differs(cb, ca)}{apart}")
            continue
        small, large = (a, b) if len(ca.answer) <= len(cb.answer) else (b, a)
        cover = covered(cards[small], cards[large], weight)
        if cover >= SUBSET_COVER and holds(cards[large], cards[small]):
            add("subset", small, large, cover, f"its answer is part of {large}'s answer, {cover:.0%} of this card is in that "
                f"one{apart}", f"its answer contains {small}'s answer{apart}")
        elif sim >= LOOK_ALIKE:
            answers = "same answer" if same else "answers differ"
            add("look-alike", a, b, sim, f"{sim:.0%} like {b}, {answers}; {differs(ca, cb)}{apart}",
                f"{sim:.0%} like {a}, {answers}; {differs(cb, ca)}{apart}")
    for leech, near in likes.items():
        for q, other in sorted(near, reverse=True)[:LEECH_NEIGHBORS]:
            found.append(("leech-look-alike", leech, f"question {q:.0%} like {other}'s; {differs(cards[leech], cards[other])}",
                          other, q))
    return sorted(found, key=lambda f: -f[4])  # the surest first; the sort keeps a pair's two rows together


def relation(me: Card, card: Card, weight: dict[str, float]) -> str:
    """What a card of the pool is to this one, in the words --like and --drafts print."""
    if me.front_key == card.front_key:
        return "same question"
    if same_answer(me, card):
        return "same answer, parallel questions" if parallel(me, card) else "same answer"
    if covered(me, card, weight) >= SUBSET_COVER and holds(card, me):
        return "its answer contains this note's answer"
    if covered(card, me, weight) >= SUBSET_COVER and holds(me, card):
        return "its answer is part of this note's answer"
    return "answers differ"


def near(me: Card, cards: dict[int, Card], weight: dict[str, float], floor: float = LIKE_MIN) -> list[dict]:
    """The cards closest to one card, closest first. `cards` doesn't hold the card itself."""
    out = []
    for note_id, card in cards.items():
        q, sim = jaccard(me.question, card.question), jaccard(me.all, card.all)
        if max(q, sim) < floor:
            continue
        out.append({"noteId": note_id, "question": round(q, 2), "card": round(sim, 2),
                    "relation": relation(me, card, weight), "differs": differs(me, card),
                    "front": snippet(card.front, 90), "answer": snippet(card.back, 60)})
    out.sort(key=lambda r: -max(r["question"], r["card"]))
    return out


def like(note: dict, pool: list[dict]) -> list[dict]:
    """The cards of the pool closest to one note, closest first: what bim-fix reads before it writes a contrast."""
    me = Card(note)
    cards = {n["noteId"]: Card(n) for n in pool
             if n["noteId"] != note["noteId"] and not delete_candidate(n) and n["modelName"] == NOTE_TYPE}
    return near(me, cards, rarity({**cards, note["noteId"]: me}))[:LIKE_LIMIT]


def draft_note(draft: dict) -> dict:
    """A draft as a note: the shape notes_info returns, with the card's number as a negative note ID."""
    return {"noteId": -int(draft["n"]), "modelName": NOTE_TYPE, "tags": list(draft.get("tags", [])),
            "fields": {"Front": {"value": draft["front"], "order": 0}, "Back": {"value": draft["back"], "order": 1}}}


def open_reviews() -> dict[int, str]:
    """note → the open bim-review that has it in a batch. Read by bim-revive's own reader, so both hold the same."""
    sys.path.insert(0, str(REPO / ".claude" / "skills" / "bim-revive" / "scripts"))
    import anki_revive
    return anki_revive.open_reviews()


def held_by(note: dict, red: bool, unstable: bool, reviews: dict[int, str]) -> str | None:
    """Why a suspended note isn't brought back before another skill has dealt with it, and which one that is."""
    nid, tags = note["noteId"], [t.lower() for t in note["tags"]]
    if red:
        return f"red flag, /bim-check nid:{nid}"
    if nid in reviews:
        return f"in an open review batch, /bim-review {reviews[nid]}"
    meta = [t for t in tags if t.startswith("meta::")]
    if meta:
        return f"waits for a fix ({', '.join(meta)}), /bim-fix nid:{nid}"
    if "leech" in tags:
        return f"leech, /bim-check nid:{nid}"
    if unstable:
        return f"never consolidated (in learning, {UNSTABLE}+ lapses), /bim-check nid:{nid}"
    return None


def parked(pool: list[dict], scope: str | None) -> dict[int, dict]:
    """note → {"studied", "held"} for the pool's notes that are suspended as a whole. `scope` is the pool's search,
    or None when the pool comes from a file: then the state is in the note itself."""
    if scope is None:
        off = {n["noteId"] for n in pool if n.get("suspended")}
        fresh = {n["noteId"] for n in pool if not n.get("studied")}
        red = {n["noteId"] for n in pool if n.get("flag") == 1}
        unstable: set[int] = set()
    else:
        base = f"({scope})"
        off = set(find_all(f"{base} is:suspended")) - set(find_all(f"{base} -is:suspended"))
        fresh = set(find_all(f"{base} is:suspended is:new"))
        red = set(find_all(f"{base} is:suspended flag:1"))
        unstable = set(find_all(f"{base} is:suspended is:learn prop:lapses>={UNSTABLE}"))
    reviews = open_reviews() if off else {}
    return {n["noteId"]: {"studied": n["noteId"] not in fresh,
                          "held": held_by(n, n["noteId"] in red, n["noteId"] in unstable, reviews)}
            for n in pool if n["noteId"] in off and not delete_candidate(n)}


def same_branch(a: set[str], b: set[str]) -> bool:
    """Whether two cards share a topic:: tag, or one's tag sits under the other's."""
    return any(x == y or x.startswith(y + "::") or y.startswith(x + "::") for x in a for y in b)


def check_drafts(drafts: list[dict], pool: list[dict], asleep: dict[int, dict]) -> tuple[list[dict], list[dict]]:
    """(each draft against the notes in Anki and the batch's other drafts, the suspended notes on their tags): what
    bim-write reads before it offers a card. A draft's own number is `n`; another draft in a row is `draft`, a note
    in Anki `noteId`. `asleep` is parked()'s answer. A suspended note that is close to a draft is in that draft's
    rows and not in the second list."""
    topics = defined_topic_tags()
    meta_now = meta_tags()
    notes = [draft_note(d) for d in drafts]
    cards = {n["noteId"]: Card(n) for n in pool if not delete_candidate(n) and n["modelName"] == NOTE_TYPE}
    cards.update({n["noteId"]: Card(n) for n in notes})
    weight = rarity(cards)

    def row(r: dict) -> dict:
        return {("draft" if r["noteId"] < 0 else "noteId"): abs(r["noteId"]),
                **{k: v for k, v in r.items() if k != "noteId"},
                **({"suspended": asleep[r["noteId"]]} if r["noteId"] in asleep else {})}

    out = []
    near_by: dict[int, dict] = {}  # suspended note -> its row for the draft it is closest to, and all its drafts
    shown: set[int] = set()        # the notes some draft has as a close one
    for note in notes:
        me = cards[note["noteId"]]
        rows = near(me, {i: c for i, c in cards.items() if i != note["noteId"]}, weight, floor=0.0)
        close = [r for r in rows if max(r["question"], r["card"]) >= LIKE_MIN][:LIKE_LIMIT]
        listed = {r["noteId"] for r in close}
        shown |= listed
        tagged = [r for r in rows if r["noteId"] > 0 and r["noteId"] not in listed
                  and same_branch(me.topics, cards[r["noteId"]].topics)]
        for r in tagged:
            if r["noteId"] in asleep:
                best = near_by.setdefault(r["noteId"], {**row(r), "drafts": []})
                if max(r["question"], r["card"]) > max(best["question"], best["card"]):
                    best.update(row(r))
                best["drafts"].append(-note["noteId"])
        out.append({"n": -note["noteId"], "front": snippet(me.front, 90), "answer": snippet(me.back, 60),
                    "rules": [{"check": c, "detail": d} for c, d in check_note(note, topics, meta_now)],
                    "close": [row(r) for r in close],
                    "sameTag": {"notes": len(tagged) + sum(1 for r in close if r["noteId"] > 0 and same_branch(
                        me.topics, cards[r["noteId"]].topics)), "closest": [row(r) for r in tagged[:TAG_LIMIT]]}})
    rest = sorted((r for i, r in near_by.items() if i not in shown), key=lambda r: -max(r["question"], r["card"]))
    return out, rest


# --- the run --------------------------------------------------------------------------------------------

def load(args: argparse.Namespace) -> tuple[list[dict], list[dict], str, bool]:
    """(scope, pool, the scope's name, whether Anki is there to search)."""
    if args.notes:
        data = json.loads(args.notes.read_text(encoding="utf-8"))
        notes = data["notes"] if isinstance(data, dict) else data
        return notes, notes, f"file {args.notes}", False
    if args.drafts:
        return [], notes_info(find_all(args.pool)), args.pool, True
    scope = notes_info(find_all(args.query))
    pool = scope if args.pool == args.query else scope + [
        n for n in notes_info(find_all(args.pool)) if n["noteId"] not in {s["noteId"] for s in scope}]
    return scope, pool, args.query, True


def run(scope: list[dict], pool: list[dict], name: str, anki: bool) -> dict:
    topics = defined_topic_tags()
    meta_now = meta_tags()
    by_id = {n["noteId"]: n for n in pool}

    findings: dict[str, list[dict]] = {check: [] for check in CHECKS}

    def add(check: str, note_id: int, detail: str, other: int | None = None) -> None:
        note = by_id.get(note_id)
        hit = {"noteId": note_id, "front": snippet(front_back(note)[0]) if note else "", "detail": detail}
        if other is not None:
            hit["other"] = other
        findings[check].append(hit)

    for note in scope:
        for check, detail in check_note(note, topics, meta_now):
            add(check, note["noteId"], detail)
        tags = {t.lower() for t in note["tags"]}
        if "leech" in tags:
            add("leech", note["noteId"], "")
        if "anchor" in tags and delete_candidate(note):
            add("delete-anchor", note["noteId"], "")
    for check, note_id, detail, other, _ in pairs(scope, pool):
        add(check, note_id, detail, other)

    searches = (
        ("delete-not-parked", "tag:meta::delete-candidate::* (-flag:1 OR -is:suspended)"),
        ("stale-meta", f"tag:meta::* -tag:meta::delete-candidate::* -edited:{STALE_DAYS}"),
    )
    if anki:
        for check, q in searches:
            for note_id in find_all(f"({name}) {q}"):
                add(check, note_id, "")

    return {
        "query": name,
        "notes": len(scope),
        "pool": len(pool),
        "skipped": [] if anki else [check for check, _ in searches],
        "checks": {check: {"severity": CHECKS[check][0], "description": CHECKS[check][1], "notes": hits}
                   for check, hits in findings.items() if hits},
    }


def print_report(report: dict, verbose: bool, limit: int = 5) -> None:
    compared = f", each compared with {report['pool']}" if report["pool"] != report["notes"] else ""
    print(f"{report['notes']} notes in: {report['query']}{compared}")
    if report["skipped"]:
        print(f"Not checked without Anki: {', '.join(report['skipped'])}")
    if not report["checks"]:
        print("No findings.")
        return
    order = {"error": 0, "warn": 1, "info": 2}
    for name, c in sorted(report["checks"].items(), key=lambda kv: (order[kv[1]["severity"]], kv[0])):
        hits = c["notes"]
        notes = len({h["noteId"] for h in hits})
        print(f"\n{c['severity'].upper():5}  {name}: {notes} note(s), {c['description']}")
        shown = hits if verbose else hits[:limit]
        for h in shown:
            detail = f"  [{h['detail']}]" if h["detail"] else ""
            print(f"       {h['noteId']}  {h['front']}{detail}")
        if len(hits) > len(shown):
            print(f"       … {len(hits) - len(shown)} more (-v or --json for all)")


def print_like(note: dict, near: list[dict]) -> None:
    front, back = front_back(note)
    print(f"{note['noteId']}  {snippet(front, 90)}  =>  {snippet(back, 60)}")
    if not near:
        print(f"No card shares {LIKE_MIN:.0%} of its words with this one.")
    for r in near:
        print(f"\n  {r['noteId']}  question {r['question']:.0%} alike, whole card {r['card']:.0%}: {r['relation']}; {r['differs']}")
        print(f"      {r['front']}  =>  {r['answer']}")


def print_drafts(report: dict) -> None:
    def who(r: dict) -> str:
        if "draft" in r:
            return f"draft {r['draft']}"
        state = r.get("suspended")
        if not state:
            return str(r["noteId"])
        held = f"; held: {state['held']}" if state["held"] else ""
        return f"{r['noteId']}  [suspended, {'studied before' if state['studied'] else 'never studied'}{held}]"

    print(f"{len(report['drafts'])} draft(s), each compared with {report['pool']} notes in: {report['query']}")
    for d in report["drafts"]:
        print(f"\nDraft {d['n']}  {d['front']}  =>  {d['answer']}")
        for r in d["rules"]:
            detail = f" [{r['detail']}]" if r["detail"] else ""
            print(f"  rule   {r['check']}: {CHECKS[r['check']][1]}{detail}")
        if not d["close"]:
            print(f"  close  no card shares {LIKE_MIN:.0%} of its words with this one")
        for r in d["close"]:
            print(f"  close  {who(r)}  question {r['question']:.0%} alike, whole card {r['card']:.0%}: {r['relation']}; "
                  f"{r['differs']}")
            print(f"           {r['front']}  =>  {r['answer']}")
        tag = d["sameTag"]
        if tag["closest"]:
            print(f"  same tag  {tag['notes']} note(s) on its topic:: tags; besides the close ones, the nearest:")
            for r in tag["closest"]:
                print(f"           {who(r)}  {r['front']}  =>  {r['answer']}")
        elif not tag["notes"]:
            print("  same tag  no note on its topic:: tags yet")
    if "suspended" in report:
        rest = report["suspended"]
        print(f"\nSuspended on the drafts' topic:: tags, besides the close ones: {len(rest)} note(s)"
              + (", the closest first" if rest else ""))
        for r in rest[:PARKED_LIMIT]:
            print(f"  {who(r)}  (draft {', '.join(map(str, r['drafts']))})")
            print(f"           {r['front']}  =>  {r['answer']}")
        if len(rest) > PARKED_LIMIT:
            print(f"  … {len(rest) - PARKED_LIMIT} more (--json for all)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--query", default=POOL, help=f"Anki search for the notes to check (default: {POOL})")
    ap.add_argument("--pool", default=POOL, help=f"Anki search for the notes each one is compared with (default: {POOL})")
    ap.add_argument("--notes", type=Path, help="read the notes from this JSON file instead of Anki")
    ap.add_argument("--like", type=int, metavar="NOTE_ID", help="list the cards closest to this note, and nothing else")
    ap.add_argument("--drafts", type=Path, metavar="FILE", help="compare the draft cards in this JSON file with the pool, "
                    "and nothing else")
    ap.add_argument("--suspended", action="store_true", help="with --drafts: also list the suspended notes on the "
                    "drafts' topic:: tags")
    ap.add_argument("--json", type=Path, help="also write every finding to this JSON file")
    ap.add_argument("-v", "--verbose", action="store_true", help="print every finding")
    args = ap.parse_args()
    if args.suspended and not args.drafts:
        ap.error("--suspended goes with --drafts")
    if args.like:
        args.query = f"nid:{args.like}"
    drafts: list[dict] = []
    if args.drafts:
        try:
            drafts = json.loads(args.drafts.read_text(encoding="utf-8"))
            for d in drafts:
                int(d["n"]), d["front"], d["back"]
            if len({int(d["n"]) for d in drafts}) != len(drafts) or any(int(d["n"]) < 1 for d in drafts):
                raise ValueError("every draft needs its own number n, from 1 up")
        except (OSError, ValueError, KeyError, TypeError) as exc:
            print(f"Can't read the drafts in {args.drafts} ({exc!r}). It is a JSON list of "
                  '{"n", "front", "back", "tags"}.', file=sys.stderr)
            return 2
    try:
        scope, pool, name, anki = load(args)
        asleep = parked(pool, args.pool if anki else None) if args.drafts else {}
    except OSError as exc:
        if args.notes:
            print(f"Can't read {args.notes} ({exc}).", file=sys.stderr)
        else:
            print(f"Can't reach Anki ({exc}). {unreachable('compare the cards' if args.drafts else 'run a health check')}",
                  file=sys.stderr)
        return 2
    if args.drafts:
        checked, rest = check_drafts(drafts, pool, asleep)
        report = {"query": name, "pool": len(pool), "drafts": checked, **({"suspended": rest} if args.suspended else {})}
        print_drafts(report)
    elif args.like:
        note = next((n for n in pool if n["noteId"] == args.like), None)
        if note is None:
            print(f"No note {args.like} in {name}.", file=sys.stderr)
            return 2
        report = {"noteId": args.like, "like": like(note, pool)}
        print_like(note, report["like"])
    else:
        report = run(scope, pool, name, anki)
        print_report(report, args.verbose)
    if args.json:
        args.json.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"\nJSON: {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
