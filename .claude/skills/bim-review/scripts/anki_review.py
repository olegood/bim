#!/usr/bin/env python3
"""Review a pile of cards in batches: split a scope into batches, render each batch as a file the user reads, and
keep the progress in one README. For bim-review.

A review lives in reports/review/<name>/ (not committed; the batch files hold card text):
    README.md               the progress file: scope, end state, decisions, the batch table (this script writes it)
    review.json             the review's state: the scope, the settings, the batches and their status
    B01.md, B02.md, ...     one file per batch, for the user: every note AS IS / TO BE / WHY
    batches/B01.asis.json   what the batch's notes hold now, to read while drafting (`open` writes it)
    batches/B01.json        the decisions of the batch (Claude writes it)
    batches/B01.drafts.json every TO BE text of the batch, for anki_health.py --drafts (`render` writes it)
    batches/B01.plan.json   the calls of an approved batch and the state they must leave (`plan` writes it)
    source.json             a file review only: the entries of the input file

This script makes no write to Anki. It reads (find_notes, notes_info, and a private copy of the collection file
for each card's deck, suspension, and flag), writes the files above and bim-fix's undo log (backup/groom-log/),
and prints the calls to make. Claude makes them with the add-on's tools, and `verify` reads the result back.

A batch's decisions, in batches/<batch>.json:
    {"batch": "B03", "summary": "<what was checked and found, Markdown>",
     "leaves": [{"file": "topic/git.md", "line": "topic::git::stash::pop   # git stash pop ..."}],
     "items": [{"nid": 1712345678901, "action": "keep", "why": "..."}, ...]}
One item per note of the batch, in any order. Actions on a note:
    keep     nothing changes on the note
    retag    tags only: "topic" (the full list of topic:: tags it ends with), "bloom" (the level's name),
             "meta" (meta:: tags to add), "drop" (other tags to remove)
    rewrite  "front" and "back" (HTML as stored), and the tag keys of retag. The card is reset
    replace  "new": [{"front", "back", "topic": [...], "bloom"}]: new xbasic notes take the note's place, and the
             note is soft-deleted as superseded (a split, or a note that isn't xbasic)
    delete   the soft delete, with "reason": duplicate | superseded | obsolete | wrong | low-value
Actions on an entry of a file review ("entry": "E0007" in place of "nid"). The batch file shows each entry AS IS,
as it was parsed, and the TO BE: the card it becomes under the card rules. Every entry gets one of two:
    add      "new": [...] as for replace: the notes to add. The default: an entry that is badly written, a cloze,
             several facts, or simple still gets its TO BE, and the user decides
    skip     no card is proposed, for one of four reasons ("reason"), and no other:
               duplicate  the collection already holds the fact and the entry would add nothing to it: "of_note"
                          (the note in Anki, shown in the batch file) or "of" (the entry of this batch whose card
                          holds it)
               no-map     no file in topic/ covers the subject, so the card could not be tagged
               no-card    there is nothing to write a card from: no fact in the text, or none that can be stated
                          correctly today
               decision   a Decision of the review, which the user made, says so
Every item has "why". "skip": true on an item is the user's "apply all except 4": that note is left untouched,
or that entry's card is not added, whatever the action says. "anchor_ok": true is the user's explicit yes to
the soft delete of an anchor note.

Usage (from the repo root, Anki running):
    anki_review.py start linux --query 'tag:topic::linux' [--title T] [--size 30] [--park changed|all|none]
                                [--stay] [--dry-run]      # --dry-run prints the plan and writes nothing
    anki_review.py start old-notes --tsv ~/old/export.txt | --entries entries.json
    anki_review.py list linux [B07]                  # keys with their area and the start of the front
    anki_review.py regroup linux --from groups.json  # batches by subject, before any batch is drafted
    anki_review.py status [linux]                    # the reviews, or one review's batches; rewrites its README
    anki_review.py open linux B03                    # the batch's AS IS file, and the check to run on it
    anki_review.py render linux B03                  # batches/B03.json -> B03.md, validated
    anki_review.py plan linux B03 --approved '<the user's reply>'   # the undo log, then the calls to make
    anki_review.py calls linux B03 [--from 3 --to 5] # the calls again, or a slice of them
    anki_review.py verify linux B03                  # after the calls: is everything as planned?
    anki_review.py release linux [B03 ...] [--all]   # the call that unsuspends what the review parked
    anki_review.py decide linux '<a decision>'       # a line for the README's Decisions
    anki_review.py close linux [--as-is]             # the end check and the result

Exit code 0 when the command finishes, 1 when something is refused or doesn't match, 2 when Anki can't be reached.
Standard library only.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import re
import sqlite3
import sys
import tempfile
import time
import urllib.error
from collections import Counter
from datetime import date, datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
REVIEWS = REPO / "reports" / "review"
LOG_DIR = REPO / "backup" / "groom-log"
sys.dont_write_bytecode = True  # no __pycache__ in scripts/
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / ".claude" / "skills" / "bim-check" / "scripts"))
import lint_taxonomy  # noqa: E402  (the order of the tags in topic/)
from anki_health import defined_topic_tags, meta_tags, snippet  # noqa: E402  (one reading of "a defined tag")
from anki_mcp import call, collection_path, copy_collection, unreachable  # noqa: E402  (the shared Anki helpers)

SCRIPT = ".claude/skills/bim-review/scripts/anki_review.py"
HEALTH = ".claude/skills/bim-check/scripts/anki_health.py"
NOTE_TYPE = "xbasic"
HOME_DECK = "default"
ANCHOR = "anchor"
DELETE = "meta::delete-candidate"
NO_TOPIC = "no topic:: tag"
REASONS = ("duplicate", "superseded", "obsolete", "wrong", "low-value")
BLOOMS = ("remember", "understand", "apply", "analyze", "evaluate")
NOTE_ACTIONS = ("keep", "retag", "rewrite", "replace", "delete")
ENTRY_ACTIONS = ("add", "skip")
SKIP_REASONS = ("duplicate", "no-map", "no-card", "decision")  # the only reasons to propose no card for an entry
LABEL = {"keep": "KEEP", "retag": "RETAG", "rewrite": "REWRITE", "replace": "REPLACE", "delete": "SOFT-DELETE",
         "add": "ADD", "skip": "SKIP", "skipped": "LEFT AS IS", "left-out": "NOT ADDED, your answer", "gone": "GONE"}
COUNT_WORD = {"keep": "kept", "retag": "retagged", "rewrite": "rewritten", "replace": "replaced",
              "delete": "soft-deleted", "add": "added", "skip": "skipped", "skipped": "left as is",
              "left-out": "left out by you", "gone": "gone"}
PARK = {"changed": "The cards the review resets or adds end suspended; every other card keeps its state.",
        "all": "Every card of the review ends suspended.",
        "none": "No card is suspended by the review: a reset card and a new card are due as new cards at once."}
STAY = (ANCHOR, "leech", "marked")  # tags a review never removes
SUSPENDED = -1
RED = 1
SIZE = 30          # notes per batch: what one sitting reads properly
SLACK = 1.2        # a batch may run this far over the size before an area is cut
UPDATE_CHUNK = 10  # notes per update_notes call: short enough to copy without a slip
ADD_CHUNK = 10     # notes per add_notes call
ID_CHUNK = 200     # IDs per card or tag call
OPS = 50           # operations per tag_batch call (the tool's limit)
INLINE = 20000     # characters of calls printed at once; a longer list is printed in slices with `calls`
LIMIT = 40         # rows per list in the text output


class Fail(Exception):
    """A command that is refused, with the message to print."""


# --- Anki, read-only -------------------------------------------------------------------------------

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


def read_notes(nids: list[int]) -> dict[int, dict]:
    """Each note as {nid, model, tags, fields: {name: value} in field order, cards}. A note that is gone is absent."""
    out = {}
    for part in chunks(list(nids), 100):
        for n in call("notes_info", {"notes": part})["notes"]:
            fields = {k: v["value"] for k, v in sorted(n["fields"].items(), key=lambda kv: kv[1]["order"])}
            out[n["noteId"]] = {"nid": n["noteId"], "model": n["modelName"], "tags": list(n["tags"]),
                                "fields": fields, "cards": list(n["cards"])}
    return out


def snapshot(profile: str | None) -> dict:
    """Every card's home deck, queue, type, and flag, by note, from a private copy of the collection file.

    No add-on tool returns a card's flag or deck. The copy is deleted before this returns. One taken in the
    middle of a write can be unreadable: retried."""
    path = collection_path(profile)
    for attempt in range(3):
        with tempfile.TemporaryDirectory() as tmp:
            db = sqlite3.connect(str(copy_collection(path, Path(tmp))))
            try:
                decks = {did: name.replace("\x1f", "::") for did, name in db.execute("SELECT id, name FROM decks")}
                cards: dict[int, list[dict]] = {}
                for cid, nid, did, odid, queue, ctype, flags in db.execute(
                        "SELECT id, nid, did, odid, queue, type, flags FROM cards ORDER BY id"):
                    home = odid or did  # a card in a filtered deck keeps its home deck in odid
                    cards.setdefault(nid, []).append({"cid": cid, "queue": queue, "type": ctype, "flag": flags & 7,
                                                      "deck": decks.get(home, str(home))})
                home = next((n for n in decks.values() if n.casefold() == HOME_DECK), HOME_DECK)
                return {"cards": cards, "home": home}
            except sqlite3.DatabaseError:
                if attempt == 2:
                    raise
            finally:
                db.close()
    raise AssertionError("unreachable")


def card_states(nids: list[int], profile: str | None) -> dict:
    """A snapshot that Anki itself confirms for these notes: which of them have a suspended card."""
    diff: set[int] = set()
    for attempt in range(3):
        snap = snapshot(profile)
        live: set[int] = set()
        for part in chunks(sorted(nids), ID_CHUNK):
            live |= set(find_all("nid:" + ",".join(map(str, part)) + " is:suspended"))
        copy = {n for n in nids if any(c["queue"] == SUSPENDED for c in snap["cards"].get(n, []))}
        diff = live ^ copy
        if not diff:
            return snap
        time.sleep(1)
    raise Fail("Anki and the copy of its collection file disagree on which cards are suspended (notes "
               + ", ".join(map(str, sorted(diff)[:5])) + "). A change may be in flight: run the command again.")


def is_anchor(tags: list[str]) -> bool:
    return any(t.casefold() == ANCHOR for t in tags)


def is_candidate(tags: list[str]) -> bool:
    return any(t.casefold().startswith(DELETE) for t in tags)


def front_of(fields: dict) -> str:
    return fields.get("Front") or next(iter(fields.values()), "")


# --- the review's files ----------------------------------------------------------------------------

def review_dir(slug: str) -> Path:
    return REVIEWS / slug


def load_review(slug: str) -> dict:
    path = review_dir(slug) / "review.json"
    if not path.exists():
        names = ", ".join(sorted(p.parent.name for p in REVIEWS.glob("*/review.json"))) or "none"
        raise Fail(f"No review named {slug} in {REVIEWS.relative_to(REPO)}/ (reviews: {names}).")
    return json.loads(path.read_text(encoding="utf-8"))


def save_review(review: dict) -> None:
    folder = review_dir(review["slug"])
    (folder / "batches").mkdir(parents=True, exist_ok=True)
    (folder / "review.json").write_text(json.dumps(review, ensure_ascii=False, indent=1), encoding="utf-8")
    (folder / "README.md").write_text(readme(review), encoding="utf-8")


def batch_of(review: dict, batch: str) -> dict:
    for b in review["batches"]:
        if b["id"].casefold() == batch.casefold():
            return b
    raise Fail(f"No batch {batch} in the review {review['slug']} (batches: "
               f"{review['batches'][0]['id']}–{review['batches'][-1]['id']}).")


def batch_file(review: dict, b: dict, kind: str) -> Path:
    return review_dir(review["slug"]) / "batches" / f"{b['id']}.{kind}.json"


def decisions_file(review: dict, b: dict) -> Path:
    return review_dir(review["slug"]) / "batches" / f"{b['id']}.json"


def rel(path: Path) -> str:
    try:
        return str(path.relative_to(REPO))
    except ValueError:
        return str(path)


def is_file_review(review: dict) -> bool:
    return review["source"]["kind"] == "file"


def counts_line(counts: dict) -> str:
    order = ("keep", "retag", "rewrite", "replace", "delete", "add", "skip", "skipped", "left-out", "gone")
    parts = [f"{counts[k]} {COUNT_WORD[k]}" for k in order if counts.get(k)]
    if counts.get("new"):
        parts.append(f"{counts['new']} new")
    return ", ".join(parts) or "nothing"


def readme(review: dict) -> str:
    """The progress file. Everything in it comes from review.json, so it is never edited by hand."""
    slug, src, start = review["slug"], review["source"], review["start"]
    done = [b for b in review["batches"] if b["status"] == "applied"]
    total = sum(len(b["keys"]) for b in review["batches"])
    state = f"closed {review['closed']}" if review.get("closed") else "open"
    lines = [f"# {review['title']}", "", f"Started {review['started']} · review `{slug}` · {state} · "
             f"resume with `/bim-review {slug}`", ""]
    if src["kind"] == "notes":
        scope = (f"**Scope.** `{src['query']}`: {start['notes']} notes, {start['cards']} cards at the start "
                 f"({start['active']} active, {start['suspended']} suspended). ")
        scope += "Decks: " + ", ".join(f"{k} {v}" for k, v in start["decks"].items()) + ". "
        scope += "Note types: " + ", ".join(f"{k} {v}" for k, v in start["models"].items()) + ". "
        if start["anchors"]:
            scope += f"{start['anchors']} `anchor` notes. "
        if start["left_out"]:
            scope += f"{start['left_out']} notes that were already deletion candidates are left out."
    else:
        scope = f"**Scope.** The {start['notes']} entries of `{src['path']}`, none of them in Anki yet."
    lines += [scope.strip(), "", "**End state.** " + PARK[review["park"]]
              + (" A kept note outside `default` moves into it." if review["move"] and src["kind"] == "notes" else "")
              + " A rewrite resets its card. A note that should go is soft-deleted (tagged "
              "`meta::delete-candidate::<reason>`, flagged red, suspended) and waits for you to delete it by hand.",
              "", "**How to answer a batch.** Read its file, then reply in the chat: `apply B03`, `apply B03 except "
              "4, 9`, or what to change (`B03: for 12 make the answer …`). Nothing is written to Anki before that.",
              "", "## Progress", ""]
    sums: Counter = Counter()
    for b in done:
        sums.update(b.get("counts", {}))
    lines += [f"{len(done)} of {len(review['batches'])} batches applied, {sum(len(b['keys']) for b in done)} of "
              f"{total} {'entries' if src['kind'] == 'file' else 'notes'}"
              + (f": {counts_line(sums)}." if done else "."), "",
              "| Batch | Subject | Notes | Status |", "|-------|---------|-------|--------|"]
    for b in review["batches"]:
        name = f"[{b['id']}]({b['id']}.md)" if b["status"] != "open" else b["id"]
        if b["status"] == "applied":
            status = f"applied {b['date']}: {counts_line(b.get('counts', {}))}"
        elif b["status"] == "drafted":
            status = f"drafted {b['date']}, waits for your answer: {counts_line(b.get('counts', {}))}"
        elif b["status"] == "planned":
            status = f"approved {b['date']}, being applied"
        elif b["status"] == "left":
            status = "left as it is at the close"
        else:
            status = "not started"
        lines.append(f"| {name} | {b['title']} | {len(b['keys'])} | {status} |")
    if review.get("decisions"):
        lines += ["", "## Decisions", ""] + [f"- {d['date']}: {d['text']}" for d in review["decisions"]]
    if review.get("leaves"):
        lines += ["", "## Leaves added to `topic/`", "", "Uncommitted until you commit them.", ""]
        lines += [f"- `{leaf['tag']}` in `{leaf['file']}` ({leaf['batch']})" for leaf in review["leaves"]]
    if review.get("result"):
        lines += ["", "## Result", "", review["result"]]
    return "\n".join(lines) + "\n"


# --- batches ---------------------------------------------------------------------------------------

def tag_order() -> dict[str, int]:
    """Each topic:: tag's place in topic/: file by file, line by line. A parent takes its first child's place."""
    order: dict[str, int] = {}
    i = 0
    for path in sorted(lint_taxonomy.TOPIC_DIR.glob("*.md")):
        for line in path.read_text(encoding="utf-8").splitlines():
            m = lint_taxonomy.TAG_RE.match(line)
            if not m:
                continue
            i += 1
            parts = m.group(1).split("::")
            for k in range(2, len(parts) + 1):
                order.setdefault("::".join(parts[:k]), i)
    return order


def root_of(tag: str) -> str:
    return (tag.split("::") + [""])[1]


def home_of(tags: list[str], order: dict[str, int], roots: Counter) -> tuple[str | None, tuple]:
    """(the note's home tag, its sort key). The home tag is the one that places the note in a batch: of its
    topic:: tags, the one under the root most of the scope shares, and among those the first in topic/."""
    topics = [t for t in tags if t.startswith("topic::")]
    if not topics:
        return None, (1, 0, 0, "")
    home = min(topics, key=lambda t: (-roots[root_of(t)], order.get(t, 10 ** 8), t))
    return home, (0, -roots[root_of(home)], order.get(home, 10 ** 8), home)


def title_of(labels: list[str]) -> str:
    """'topic::linux::vim', 'topic::linux::grep::flag', 'topic::linux::grep::files' -> 'linux: vim, grep (flag, files)'."""
    groups: list[tuple[str, dict[str, list[str]] | None]] = []
    for label in labels:
        if not label.startswith("topic::"):  # a subject the user or Claude named, or the input file
            groups.append((label, None))
            continue
        root, area, part = (label[len("topic::"):].split("::", 2) + ["", ""])[:3]
        if not groups or groups[-1][0] != root or groups[-1][1] is None:
            groups.append((root, {}))
        groups[-1][1].setdefault(area or "root tag", [])
        if part:
            groups[-1][1][area].append(part)

    def area_text(area: str, parts: list[str]) -> str:
        if not parts:
            return area
        return f"{area} ({', '.join(parts[:3])}{f', +{len(parts) - 3}' if len(parts) > 3 else ''})"

    text = "; ".join(root if areas is None else f"{root}: " + ", ".join(area_text(a, ps) for a, ps in areas.items())
                     for root, areas in groups)
    return text if len(text) <= 110 else text[:109] + "…"


def pack(sections: list[tuple[str, list]], size: int) -> list[dict]:
    """Batches of about `size` keys: neighboring small sections share a batch, a large one is cut into even parts."""
    limit = int(size * SLACK)
    out: list[dict] = []
    labels: list[str] = []
    keys: list = []

    def flush() -> None:
        nonlocal labels, keys
        if keys:
            out.append({"title": title_of(labels), "keys": keys})
        labels, keys = [], []

    for label, members in sections:
        if len(members) > limit:
            flush()
            parts = math.ceil(len(members) / size)
            per = math.ceil(len(members) / parts)
            for i in range(parts):
                out.append({"title": f"{title_of([label])} ({i + 1}/{parts})", "keys": members[i * per:(i + 1) * per]})
            continue
        if keys and len(keys) + len(members) > limit:
            flush()
        labels.append(label)
        keys += members
    flush()
    return out


def area_of(home: str, depth: int) -> str:
    return "::".join(home.split("::")[:2 + depth]) if home.startswith("topic::") else home


def auto_sections(review: dict, keys: list, depth: int | None = None) -> list[tuple[str, list]]:
    """The keys by area, in the order given (the order of the map, or of the file). An area too large for one
    batch is divided by the next level of its tags, where it has one."""
    depth = depth or review["depth"]
    homes = {key: review["index"][str(key)]["home"] for key in keys}
    groups: dict[str, list] = {}
    for key in keys:
        groups.setdefault(area_of(homes[key], depth), []).append(key)
    out: list[tuple[str, list]] = []
    for label, members in groups.items():
        if len(members) > review["size"] * SLACK and any(homes[k] != label for k in members):
            finer = auto_sections(review, members, depth + 1)
            if len(finer) > 1:
                out += finer
                continue
        out.append((label, members))
    return out


def number(review: dict, batches: list[dict]) -> None:
    review["batches"] = [{"id": f"B{i:02d}", "title": b["title"], "keys": b["keys"], "status": "open"}
                         for i, b in enumerate(batches, 1)]


def print_batches(review: dict) -> None:
    print(f"{'Batch':<6} {'Notes':>5}  {'Status':<12} Subject")
    for b in review["batches"]:
        print(f"{b['id']:<6} {len(b['keys']):>5}  {b['status']:<12} {b['title']}")


# --- the input file of a file review ---------------------------------------------------------------

def read_tsv(path: Path) -> list[dict]:
    """Anki's "Notes in Plain Text" export, or any delimited text: one entry per row, first two fields Q and A."""
    lines = path.read_text(encoding="utf-8-sig").splitlines(keepends=True)
    head: dict[str, str] = {}
    i = 0
    while i < len(lines) and lines[i].startswith("#"):
        key, _, value = lines[i][1:].strip().partition(":")
        head[key.strip().lower()] = value.strip()
        i += 1
    names = {"tab": "\t", "comma": ",", "semicolon": ";", "pipe": "|", "space": " ", "colon": ":"}
    default = "," if path.suffix.lower() == ".csv" else "\t"
    sep = names.get(head.get("separator", "").lower(), head.get("separator") or default)
    special = {int(head[k]) - 1: k.split()[0] for k in ("notetype column", "deck column", "tags column",
                                                         "guid column") if head.get(k, "").isdigit()}
    entries = []
    for n, row in enumerate(csv.reader(io.StringIO("".join(lines[i:])), delimiter=sep), 1):
        if not any(cell.strip() for cell in row):
            continue
        values = [cell for k, cell in enumerate(row) if k not in special]
        tags = next((row[k].split() for k, kind in special.items() if kind == "tags" and k < len(row)), [])
        if len(values) == 1:
            fields = {"Text": values[0]}
        else:
            fields = {"Front": values[0], "Back": values[1]}
            fields.update({f"Field {k}": v for k, v in enumerate(values[2:], 3) if v.strip()})
        entries.append({"ref": f"row {n}", "fields": fields, "tags": tags})
    return entries


def read_entries(path: Path) -> list[dict]:
    """A JSON list of entries: {"front", "back"} or {"text"} or {"fields": {...}}, with optional "tags", "ref"."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise Fail(f"{path}: expected a JSON list of entries.")
    entries = []
    for n, e in enumerate(data, 1):
        fields = e.get("fields") or ({"Front": e["front"], "Back": e.get("back", "")} if "front" in e
                                     else {"Text": e.get("text", "")})
        if not any(str(v).strip() for v in fields.values()):
            raise Fail(f"{path}: entry {n} holds no text.")
        entries.append({"ref": e.get("ref") or f"entry {n}", "fields": fields, "tags": e.get("tags", [])})
    return entries


# --- what one item does ----------------------------------------------------------------------------

def new_tags(card: dict) -> list[str]:
    return sorted(card["topic"]) + [f"bloom::{card['bloom']}"]


def want_tags(item: dict, tags: list[str]) -> set[str]:
    """The tags the note ends with."""
    want = set(tags)
    act = item["action"]
    if act in ("retag", "rewrite"):
        if "topic" in item:
            want = {t for t in want if not t.startswith("topic::")} | set(item["topic"])
        if item.get("bloom"):
            want = {t for t in want if not t.startswith("bloom::")} | {f"bloom::{item['bloom']}"}
        want -= set(item.get("drop", []))
        want |= set(item.get("meta", []))
    elif act in ("delete", "replace"):
        want.add(f"{DELETE}::{item.get('reason') or 'superseded'}")
    return want


def outcome(review: dict, item: dict, note: dict, cards: list[dict]) -> dict:
    """Everything applying one note item changes, and the state each card must end in."""
    out = {"action": item["action"], "skipped": bool(item.get("skip")), "want": sorted(note["tags"]), "remove": [],
           "add": [], "fields": None, "forget": [], "flag": [], "soft": [], "move": [], "park": [], "new": [],
           "cost": 0, "sure": 0, "cards": {}}
    for c in cards:
        out["cards"][str(c["cid"])] = {"suspended": c["queue"] == SUSPENDED, "deck": c["deck"],
                                       "was_suspended": c["queue"] == SUSPENDED, "red": None, "new": None}
    if out["skipped"]:
        return out
    act = item["action"]
    want = want_tags(item, note["tags"])
    out["want"] = sorted(want)
    out["remove"] = sorted(set(note["tags"]) - want)
    out["add"] = sorted(want - set(note["tags"]))
    edited = act == "rewrite" and (note["fields"].get("Front") != item["front"]
                                   or note["fields"].get("Back") != item["back"])
    if act == "rewrite":
        out["fields"] = {"Front": item["front"], "Back": item["back"]}
    park, parked_new = review["park"], review["park"] in ("changed", "all")
    for c in cards:
        end = out["cards"][str(c["cid"])]
        was = end["was_suspended"]
        if act in ("delete", "replace"):
            end.update(suspended=True, red=True)
            if c["flag"] != RED:
                out["flag"].append(c["cid"])
            if not was:
                out["soft"].append(c["cid"])
            continue
        if review["move"] and c["deck"].casefold() != HOME_DECK:
            out["move"].append(c["cid"])
            end["deck"] = HOME_DECK
        if park == "all" or (park == "changed" and act == "rewrite"):
            end["suspended"] = True
        if act == "rewrite":
            end["new"] = True
            if edited or c["type"] != 0:
                out["forget"].append(c["cid"])
            if not end["suspended"]:
                out["cost"] += 1
        # A reset can lift a suspension, so a rewritten card that must end suspended is suspended again.
        if end["suspended"] and (not was or act == "rewrite"):
            out["park"].append(c["cid"])
            out["sure"] += 0 if was else 1
    if act == "replace":
        out["new"] = [{"front": n["front"], "back": n["back"], "tags": new_tags(n), "suspended": parked_new}
                      for n in item["new"]]
        out["cost"] += 0 if parked_new else len(out["new"])
    return out


def entry_outcome(review: dict, item: dict) -> dict:
    parked = review["park"] in ("changed", "all")
    new = [{"front": n["front"], "back": n["back"], "tags": new_tags(n), "suspended": parked}
           for n in item.get("new", [])] if item["action"] == "add" and not item.get("skip") else []
    return {"action": item["action"], "skipped": bool(item.get("skip")), "new": new}


# --- reading and checking a batch's decisions ------------------------------------------------------

def read_context(review: dict, b: dict, profile: str | None) -> dict:
    """What the batch's keys are now: the notes and their cards, or the entries of the file."""
    if is_file_review(review):
        source = json.loads((review_dir(review["slug"]) / "source.json").read_text(encoding="utf-8"))
        return {"entries": {k: source[k] for k in b["keys"]}}
    notes = read_notes(b["keys"])
    snap = card_states([k for k in b["keys"] if k in notes], profile)
    return {"notes": notes, "cards": {k: snap["cards"].get(k, []) for k in notes}, "home": snap["home"]}


def read_others(data: dict, ctx: dict) -> None:
    """The notes in Anki that a file review's skipped entries name as holding their fact ("of_note")."""
    nids = sorted({it["of_note"] for it in data.get("items", [])
                   if it.get("action") == "skip" and isinstance(it.get("of_note"), int)})
    ctx["others"] = read_notes(nids) if "entries" in ctx and nids else {}


def read_decisions(review: dict, b: dict) -> dict:
    path = decisions_file(review, b)
    if not path.exists():
        raise Fail(f"{rel(path)} doesn't exist yet: write the batch's decisions there first "
                   f"(python3 {SCRIPT} open {review['slug']} {b['id']} gives the AS IS to read).")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise Fail(f"{rel(path)} is not valid JSON: {exc}")
    if not isinstance(data.get("items"), list):
        raise Fail(f"{rel(path)}: no \"items\" list.")
    return data


def leaf_tags(data: dict) -> dict[str, str]:
    """{tag: file} of the leaves the batch proposes."""
    out = {}
    for leaf in data.get("leaves", []):
        m = lint_taxonomy.TAG_RE.match(leaf.get("line", ""))
        if m:
            out[m.group(1)] = leaf.get("file", "")
    return out


def check_new(where: str, cards, defined: set[str], errors: list[str]) -> None:
    if not isinstance(cards, list) or not cards:
        errors.append(f"{where}: no \"new\" cards.")
        return
    if len(cards) > 9:
        errors.append(f"{where}: more than 9 new cards from one item; split the item's work.")
    for k, card in enumerate(cards, 1):
        if not str(card.get("front", "")).strip() or not str(card.get("back", "")).strip():
            errors.append(f"{where}, new card {k}: an empty front or back.")
        topic = card.get("topic") or []
        if not 1 <= len(topic) <= 3:
            errors.append(f"{where}, new card {k}: {len(topic)} topic:: tags (1–3 are required).")
        errors.extend(f"{where}, new card {k}: {t} is in no topic/ file." for t in topic if t not in defined)
        if card.get("bloom") not in BLOOMS:
            errors.append(f"{where}, new card {k}: bloom is {card.get('bloom')!r} (one of {', '.join(BLOOMS)}).")


def check(review: dict, b: dict, data: dict, ctx: dict, pending_ok: bool) -> tuple[list[dict], list[str], list[str]]:
    """(the items in the batch's order, errors, warnings). An error stops render and plan; a warning is shown."""
    errors: list[str] = []
    warnings: list[str] = []
    pending = leaf_tags(data)
    for leaf in data.get("leaves", []):
        m = lint_taxonomy.TAG_RE.match(leaf.get("line", ""))
        if not m or "#" not in leaf.get("line", "") or not (REPO / leaf.get("file", "-")).is_file():
            errors.append(f"leaf {leaf}: needs \"file\" (a topic/ file) and \"line\" (the tag with its # comment).")
    defined_now = defined_topic_tags()
    missing = sorted(t for t in pending if t not in defined_now)
    if missing and not pending_ok:
        errors.append("These leaves are not in topic/ yet: " + ", ".join(missing) + ". Add each one the user "
                      "approved (bim-topic › Add one leaf to an existing file) and run the linter; for a declined "
                      "one, take it out of \"leaves\" and give its cards the parent tag.")
    defined = defined_now | set(pending)
    metas = {t for t in meta_tags() if not t.startswith(DELETE)}
    file_review = is_file_review(review)
    key_name = "entry" if file_review else "nid"
    by_key: dict = {}
    for item in data["items"]:
        key = item.get(key_name)
        if key not in b["keys"]:
            errors.append(f"item {key_name} {key!r} is not in {b['id']}.")
        elif key in by_key:
            errors.append(f"{key_name} {key} has two items.")
        else:
            by_key[key] = item
    items = []
    for n, key in enumerate(b["keys"], 1):
        where = f"#{n} ({key})"
        if not file_review and key not in ctx["notes"]:
            items.append({"n": n, "nid": key, "action": "gone"})
            continue
        item = by_key.get(key)
        if item is None:
            errors.append(f"{where}: no item.")
            continue
        item = {**item, "n": n}
        items.append(item)
        act = item.get("action")
        if act not in (ENTRY_ACTIONS if file_review else NOTE_ACTIONS):
            errors.append(f"{where}: action {act!r} (one of "
                          f"{', '.join(ENTRY_ACTIONS if file_review else NOTE_ACTIONS)}).")
            continue
        if not str(item.get("why", "")).strip():
            errors.append(f"{where}: no \"why\".")
        if file_review:
            if act == "add":
                check_new(where, item.get("new"), defined, errors)
                continue
            reason = item.get("reason")
            if reason not in SKIP_REASONS:
                errors.append(f"{where}: skip reason {reason!r}. No card is proposed for an entry only when the "
                              "collection already holds its fact (duplicate), no topic/ file covers it (no-map), "
                              "it holds nothing to write a card from (no-card), or a Decision of the review says "
                              "so (decision). Any other entry gets its TO BE as an \"add\", with the doubt in "
                              "its WHY: the user decides.")
            elif reason == "duplicate":
                other = ctx.get("others", {}).get(item.get("of_note"))
                if item.get("of_note") is not None and other is None:
                    errors.append(f"{where}: note {item['of_note']!r} is not in Anki.")
                elif other is not None and is_candidate(other["tags"]):
                    warnings.append(f"{where}: note {item['of_note']} is a deletion candidate, so the collection "
                                    "is about to lose this fact: draft the entry's card instead.")
                elif other is None and not isinstance(item.get("of"), int):
                    errors.append(f"{where}: a duplicate names the card that holds the fact: \"of_note\" (a "
                                  "note ID in Anki) or \"of\" (the number of this batch's entry).")
            elif reason == "decision" and not review.get("decisions"):
                errors.append(f"{where}: the review has no Decision yet. Record the user's rule first (decide).")
            continue
        note = ctx["notes"][key]
        anchor = is_anchor(note["tags"])
        if is_candidate(note["tags"]) and not item.get("skip"):
            warnings.append(f"{where}: already a deletion candidate; mark it \"skip\": true unless it comes back.")
        if item.get("skip"):
            continue
        if act in ("retag", "rewrite"):
            for t in item.get("drop", []):
                if t.casefold() in STAY:
                    errors.append(f"{where}: a review never removes `{t}`.")
                elif t not in note["tags"]:
                    warnings.append(f"{where}: drops {t}, which the note doesn't carry.")
            for t in item.get("meta", []):
                if t not in metas:
                    errors.append(f"{where}: {t} is not a meta:: tag of docs/ANKI_SYSTEM.md (a soft delete is "
                                  "the action \"delete\").")
        if act == "rewrite":
            if note["model"] != NOTE_TYPE:
                errors.append(f"{where}: a {note['model']} note is never rewritten in place: replace it.")
            if not str(item.get("front", "")).strip() or not str(item.get("back", "")).strip():
                errors.append(f"{where}: a rewrite needs \"front\" and \"back\".")
            elif (note["fields"].get("Front"), note["fields"].get("Back")) == (item["front"], item["back"]):
                warnings.append(f"{where}: the TO BE is the text the note already holds.")
        if act == "replace":
            check_new(where, item.get("new"), defined, errors)
            item.setdefault("reason", "superseded")
            if item["reason"] != "superseded":
                errors.append(f"{where}: a replaced note is soft-deleted as superseded.")
        if act == "delete" and item.get("reason") not in REASONS:
            errors.append(f"{where}: reason {item.get('reason')!r} (one of {', '.join(REASONS)}).")
        if act in ("delete", "replace") and anchor and not item.get("anchor_ok"):
            warnings.append(f"{where}: an `anchor` note. Its soft delete needs the user's own explicit yes "
                            "(then \"anchor_ok\": true); plan refuses it until then.")
        if act in ("keep", "retag", "rewrite"):
            want = want_tags(item, note["tags"])
            topics = sorted(t for t in want if t.startswith("topic::"))
            blooms = sorted(t for t in want if t.startswith("bloom::"))
            fix = "retag it" if act == "keep" else "set \"topic\" and \"bloom\""
            if not 1 <= len(topics) <= 3:
                errors.append(f"{where}: ends with {len(topics)} topic:: tags (1–3 are required): {fix}.")
            errors.extend(f"{where}: {t} is in no topic/ file: {fix}, or propose the leaf." for t in topics
                          if t not in defined)
            if len(blooms) != 1 or blooms[0][len("bloom::"):] not in BLOOMS:
                errors.append(f"{where}: ends with the bloom:: tags {blooms or 'none'} (exactly one of "
                              f"{', '.join(BLOOMS)}): {fix}.")
            if note["model"] != NOTE_TYPE:
                warnings.append(f"{where}: a {note['model']} note is kept. Q/A on xbasic is the only card type: "
                                "replace it or soft-delete it, unless the user keeps this note type on purpose.")
    if file_review:
        added = {it["n"] for it in items if it.get("action") == "add" and not it.get("skip")}
        for it in items:
            if (it.get("action") == "skip" and it.get("reason") == "duplicate" and it.get("of_note") is None
                    and isinstance(it.get("of"), int) and it["of"] not in added - {it["n"]}):
                errors.append(f"#{it['n']} ({it['entry']}): a duplicate of #{it['of']}, which is not an entry of "
                              f"{b['id']} that is added. Give this entry its own card, or name the one that holds "
                              "the fact.")
    return items, errors, warnings


def tally(items: list[dict]) -> dict:
    counts: Counter = Counter()
    for it in items:
        counts[("left-out" if "entry" in it else "skipped") if it.get("skip") else it["action"]] += 1
        if not it.get("skip") and it["action"] in ("replace", "add"):
            counts["new"] += len(it.get("new", []))
    return dict(counts)


def digest(payload) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def fingerprints(data: dict, ctx: dict) -> dict:
    """Two hashes: of the decisions file, and of what the batch's notes and cards are in Anki."""
    others = {str(k): [n["fields"], sorted(n["tags"])] for k, n in sorted(ctx.get("others", {}).items())}
    state = [ctx["entries"], others] if "entries" in ctx else {
        str(k): [n["fields"], sorted(n["tags"]), [[c["cid"], c["queue"] == SUSPENDED, c["deck"], c["flag"]]
                                                   for c in ctx["cards"][k]]] for k, n in ctx["notes"].items()}
    return {"file": digest([data.get("items"), data.get("leaves", [])]), "anki": digest(state)}


# --- the batch file --------------------------------------------------------------------------------

def md_prose(text: str) -> str:
    """Escape & < > outside `code spans`, so a WHY that mentions <pre> can't open a raw HTML block."""
    parts = text.split("`")
    for i in range(0, len(parts), 2):  # the even parts are outside backticks
        parts[i] = parts[i].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return "`".join(parts)


def fields_text(fields: dict) -> list[str]:
    if "Front" in fields and "Back" in fields:
        rest = [f"{k}: {v}" for k, v in fields.items() if k not in ("Front", "Back") and str(v).strip()]
        return [f"Q: {fields['Front']}", f"A: {fields['Back']}"] + rest
    return [f"{k}: {v}" for k, v in fields.items() if str(v).strip()]


def fence_for(block: list[str]) -> str:
    """A code fence longer than any run of backticks in the text it holds: an old Markdown file has its own."""
    longest = max((len(m.group(0)) for line in block for m in re.finditer(r"`+", line)), default=0)
    return "`" * max(3, longest + 1)


def skip_text(item: dict) -> str:
    """Why no card is proposed for an entry, in a few words."""
    reason = item.get("reason", "")
    if reason == "duplicate":
        return (f"in Anki already: note {item['of_note']}" if item.get("of_note") is not None
                else f"the same fact as #{item.get('of')}")
    return {"no-map": "no topic/ file covers it", "no-card": "nothing to write a card from",
            "decision": "a decision of yours"}.get(reason, reason)


def state_text(cards: list[dict]) -> str:
    decks = sorted({c["deck"] for c in cards}) or ["no card"]
    held = [c["queue"] == SUSPENDED for c in cards]
    state = "suspended" if held and all(held) else "partly suspended" if any(held) else "active"
    return f"{', '.join(decks)} · {state}"


def also_text(out: dict, cards: list[dict]) -> str:
    parts = []
    if out["action"] == "rewrite":
        parts.append("the card is reset")
    if out["action"] in ("delete", "replace"):
        parts.append("red flag, suspended")
    if out["move"]:
        parts.append(f"moves from {', '.join(sorted({c['deck'] for c in cards if c['cid'] in out['move']}))} "
                     f"to {HOME_DECK}")
    if out["action"] not in ("delete", "replace"):
        active = [c for c in cards if c["queue"] != SUSPENDED]
        ends = [c for c in cards if out["cards"][str(c["cid"])]["suspended"]]
        if active and len(ends) == len(cards):
            parts.append("ends suspended")
        elif out["action"] == "rewrite" and not ends:
            parts.append("due as a new card at once")
    return "; ".join(parts)


def build_md(review: dict, b: dict, data: dict, items: list[dict], ctx: dict, warnings: list[str]) -> str:
    file_review = is_file_review(review)
    unit = "entries" if file_review else "notes"
    counts = tally(items)
    lines = [f"# {b['id']} · {b['title']}", "",
             f"Review `{review['slug']}` · {len(items)} {unit}: {counts_line(counts)}. Rendered "
             f"{datetime.now().strftime('%Y-%m-%d %H:%M')}.", ""]
    if str(data.get("summary", "")).strip():
        lines += [md_prose(data["summary"].strip()), ""]
    if file_review:
        lines += [f"**To answer**, reply in the chat: `apply {b['id']}` adds every TO BE under an ADD, `apply "
                  f"{b['id']} except 4, 9` leaves those out, `add 7 anyway` asks for the card of a skipped entry, "
                  f"or say what to change (`{b['id']}: for 12 make the answer …`). Nothing is written to Anki "
                  "before that.", "",
                  "**Reading it.** AS IS is the entry as it was read from the file, unchanged. TO BE is the card "
                  "it becomes under the card rules, with tags from `topic/`; the entry's own tags are only a "
                  "hint. **Applying it.** Each TO BE becomes a new `xbasic` note in `default`, "
                  + ("due as a new card at once." if review["park"] == "none" else
                     "suspended until you release it.") + " The file you brought is not changed.", ""]
    else:
        lines += [f"**To answer**, reply in the chat: `apply {b['id']}`, `apply {b['id']} except 4, 9`, or what "
                  f"to change (`{b['id']}: for 12 make the answer …`). Nothing is written to Anki before that.", "",
                  "**Applying it.** " + PARK[review["park"]] + " A rewrite resets its card (the review log keeps "
                  "the history). A soft-deleted note keeps its other tags, gets a red flag, is suspended, and "
                  "waits for you to delete it by hand.", ""]
    anchors = [it for it in items if not file_review and it["action"] in ("delete", "replace")
               and not it.get("skip") and is_anchor(ctx["notes"][it["nid"]]["tags"])]
    if anchors:
        lines += ["## Anchors", "", "These `anchor` notes would be soft-deleted. That needs your own explicit "
                  "yes, by number; `apply` alone leaves them as they are. A new note never gets `anchor`: tag "
                  "it by hand.", ""]
        lines += [f"- #{it['n']} · {it['nid']} · {snippet(front_of(ctx['notes'][it['nid']]['fields']), 70)}"
                  + (" · confirmed" if it.get("anchor_ok") else "") for it in anchors] + [""]
    if data.get("leaves"):
        lines += ["## Leaves to add to `topic/`", "", "Each is added once you approve the batch (say \"without "
                  "the leaf …\" to decline one: its cards then keep the parent tag).", ""]
        for file in sorted({leaf["file"] for leaf in data["leaves"]}):
            lines += [f"`{file}`", "", "```text"] + [leaf["line"] for leaf in data["leaves"] if leaf["file"] == file]
            lines += ["```", ""]
    if warnings:
        lines += ["## To settle before applying", ""] + [f"- {md_prose(w)}" for w in warnings] + [""]
    skips = [it for it in items if file_review and it["action"] == "skip"]
    if skips:
        lines += ["## Proposed to skip", "", "No card is proposed for these entries. A skip is proposed only when "
                  "your collection already holds the fact, when no card can be written, or when a decision of "
                  "yours says so. Each is shown in full below; say `add <number> anyway` for its card.", ""]
        lines += [f"- #{it['n']} · {skip_text(it)} · "
                  f"{snippet(front_of(ctx['entries'][it['entry']]['fields']), 70)}" for it in skips] + [""]
    lines += [f"## {unit.capitalize()}", ""]
    for it in items:
        n, act = it["n"], it["action"]
        if act == "gone":
            lines += [f"### {n} · {it['nid']} · GONE", "", "The note is no longer in Anki.", ""]
            continue
        label = LABEL["skipped"] + f" (was {LABEL[act]})" if it.get("skip") else LABEL[act]
        block: list[str] = []
        if file_review:
            entry = ctx["entries"][it["entry"]]
            label = LABEL["left-out"] if it.get("skip") and act == "add" else LABEL[act]
            head = f"### {n} · {it['entry']} · {label}"
            if act == "skip":
                head += f" ({skip_text(it)})"
            block += [f"AS IS ({entry['ref']})"] + fields_text(entry["fields"])
            if entry.get("tags"):
                block.append("Tags: " + " ".join(entry["tags"]))
            other = ctx.get("others", {}).get(it.get("of_note")) if act == "skip" else None
            if other:
                block += ["", f"IN ANKI (note {it['of_note']})"] + fields_text(other["fields"])
                block.append("Tags: " + " ".join(other["tags"]))
        else:
            note, cards = ctx["notes"][it["nid"]], ctx["cards"][it["nid"]]
            out = outcome(review, it, note, cards)
            head = f"### {n} · {it['nid']} · {label}"
            if act == "delete":
                other = f" of #{it['of']}" if it.get("of") else f" of note {it['of_note']}" if it.get("of_note") else ""
                head += f" ({it['reason']}{other})"
            if is_anchor(note["tags"]):
                head += " · ANCHOR"
            block += ["AS IS"] + fields_text(note["fields"])
            block += ["Tags: " + " ".join(note["tags"]), "Card: " + state_text(cards)
                      + ("" if note["model"] == NOTE_TYPE else f" · note type {note['model']}")]
            if act == "rewrite":
                block += ["", "TO BE", f"Q: {it['front']}", f"A: {it['back']}"]
        for k, new in enumerate(it.get("new", []) if act in ("replace", "add") else [], 1):
            block += ["", f"TO BE {k} (new note)", f"Q: {new['front']}", f"A: {new['back']}",
                      "Tags: " + " ".join(new_tags(new))]
        if not file_review and not it.get("skip"):
            extra = []
            if out["remove"] or out["add"]:
                extra.append("Tags: " + " ".join([f"−{t}" for t in out["remove"]] + [f"+{t}" for t in out["add"]]))
            if also_text(out, cards):
                extra.append("Also: " + also_text(out, cards))
            block += [""] + extra if extra else []
        ticks = fence_for(block)
        why = md_prose(str(it.get("why", "")).strip())
        lines += [head, "", f"{ticks}text"] + block + [ticks, "", f"WHY: {why}", ""]
    return "\n".join(lines)


def drafts_of(items: list[dict], ctx: dict) -> list[dict]:
    """Every TO BE text of the batch, for anki_health.py --drafts. A draft's number is the item's number and one
    more digit: 0 for a rewrite, 1–9 for the item's new cards."""
    out = []
    for it in items:
        if it.get("skip"):
            continue
        if it["action"] == "rewrite":
            tags = sorted(t for t in want_tags(it, ctx["notes"][it["nid"]]["tags"])
                          if t.startswith(("topic::", "bloom::")))
            out.append({"n": it["n"] * 10, "front": it["front"], "back": it["back"], "tags": tags})
        for k, new in enumerate(it.get("new", []) if it["action"] in ("replace", "add") else [], 1):
            out.append({"n": it["n"] * 10 + k, "front": new["front"], "back": new["back"], "tags": new_tags(new)})
    return out


# --- the calls of an approved batch ----------------------------------------------------------------

def tag_calls(ops: list[tuple[str, str, list[int], bool]]) -> list[dict]:
    """tag_batch calls from (type, tag, note IDs, whether the count is sure)."""
    flat = []
    for kind, tag, nids, sure in ops:
        for part in chunks(sorted(nids), ID_CHUNK):
            flat.append(({"type": kind, "note_ids": part, "tags": tag}, str(len(part)) if sure else f"0–{len(part)}"))
    return [{"tool": "tag_batch", "args": {"operations": [op for op, _ in part]},
             "expect": "affected_count per operation: " + ", ".join(e for _, e in part)}
            for part in chunks(flat, OPS)]


def by_tag(pairs: list[tuple[str, int]]) -> dict[str, list[int]]:
    out: dict[str, list[int]] = {}
    for tag, nid in pairs:
        out.setdefault(tag, []).append(nid)
    return dict(sorted(out.items()))


def make_calls(outs: dict[int, dict], notes: dict[int, dict], new: list[dict], home: str) -> list[dict]:
    """The tool calls, in bim-fix's order: fields, tags, reset, new notes, soft deletes, moves, suspensions."""
    calls: list[dict] = []
    edits = [{"id": nid, "fields": o["fields"]} for nid, o in outs.items() if o["fields"]
             and any(notes[nid]["fields"].get(k) != v for k, v in o["fields"].items())]
    for part in chunks(edits, UPDATE_CHUNK):
        calls.append({"tool": "update_notes", "args": {"notes": part}, "expect": f"updated {len(part)}, failed 0"})
    removes, adds, back, soft = [], [], [], []
    for nid, o in outs.items():
        for t in o["remove"]:
            removes.append((t, nid))
        for t in o["add"]:
            (soft if t.startswith(DELETE) else adds).append((t, nid))
        # Removing a tag also strips its children: a child the note keeps is put back after the removals.
        back += [(t, nid) for t in o["want"] if t not in o["add"] and any(t.startswith(r + "::") for r in o["remove"])]
    calls += tag_calls([("remove", t, n, True) for t, n in by_tag(removes).items()]
                       + [("add", t, n, True) for t, n in by_tag(adds).items()]
                       + [("add", t, n, False) for t, n in by_tag(back).items()])
    forget = sorted(c for o in outs.values() for c in o["forget"])
    # restore_position false: a reset card goes to the end of the new queue. Restoring the position it had when it
    # was created brings back whatever that was, including a position over 1,000,000 that Anki then flags.
    for part in chunks(forget, ID_CHUNK):
        calls.append({"tool": "card_forget", "args": {"card_ids": part, "restore_position": False},
                      "expect": f"affected_count {len(part)}"})
    for part in chunks(new, ADD_CHUNK):
        calls.append({"tool": "add_notes", "expect": f"created {len(part)}, skipped 0, failed 0",
                      "args": {"deck_name": home, "model_name": NOTE_TYPE,
                               "notes": [{"fields": {"Front": n["front"], "Back": n["back"]}, "tags": n["tags"]}
                                         for n in part]}})
    calls += tag_calls([("add", t, n, True) for t, n in by_tag(soft).items()])
    for part in chunks(sorted(c for o in outs.values() for c in o["flag"]), ID_CHUNK):
        calls.append({"tool": "card_set_flag", "args": {"card_ids": part, "flag": RED},
                      "expect": f"flagged_count {len(part)}"})
    for part in chunks(sorted(c for o in outs.values() for c in o["soft"]), ID_CHUNK):
        calls.append({"tool": "card_suspend", "args": {"card_ids": part}, "expect": f"suspended_count {len(part)}"})
    for part in chunks(sorted(c for o in outs.values() for c in o["move"]), ID_CHUNK):
        calls.append({"tool": "card_change_deck", "args": {"card_ids": part, "deck": home},
                      "expect": f"moved {len(part)}"})
    park = sorted(c for o in outs.values() for c in o["park"])
    sure = sum(o["sure"] for o in outs.values())
    if park:
        expect = f"suspended_count {len(park)}" if sure == len(park) else f"suspended_count {sure}–{len(park)}"
        calls.append({"tool": "card_suspend", "args": {"card_ids": park},
                      "expect": expect + " (a reset card may still be suspended)"})
    return calls


def print_calls(review: dict, b: dict, calls: list[dict], first: int = 1, last: int | None = None) -> None:
    where = f"{review['slug']} {b['id']}"
    last = min(last or len(calls), len(calls))
    lines = [f"{i:>3}. {c['tool']:<16} {json.dumps(c['args'], separators=(',', ':'), ensure_ascii=False)}\n"
             f"     expect: {c['expect']}" for i, c in enumerate(calls, 1) if first <= i <= last]
    if not calls:
        print("No call to make: the batch changes nothing in Anki.")
    elif first == 1 and last == len(calls) and sum(map(len, lines)) > INLINE:
        print(f"{len(calls)} calls, too long to print at once. Print them in slices, a few at a time:\n"
              f"  python3 {SCRIPT} calls {where} --from 1 --to 3")
    else:
        print(f"Calls to make with the mcp__anki__ tools, in this order ({first}–{last} of {len(calls)}). Copy "
              "each argument as printed, check the count each call reports, and stop at the first failure:")
        print("\n".join(lines))
    print(f"Then: python3 {SCRIPT} verify {where}")


# --- commands --------------------------------------------------------------------------------------

def cmd_start(args) -> int:
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", args.slug):
        raise Fail("A review's name is lowercase letters, digits, and hyphens (linux, old-java-notes).")
    if (review_dir(args.slug) / "review.json").exists():
        raise Fail(f"A review named {args.slug} exists: python3 {SCRIPT} status {args.slug}")
    review = {"slug": args.slug, "title": args.title or f"{args.slug} card review", "started": date.today().isoformat(),
              "closed": None, "park": args.park, "move": not args.stay, "size": args.size, "depth": args.depth,
              "decisions": [], "leaves": [], "index": {}}
    if args.query:
        nids = find_all(args.query)
        if not nids:
            raise Fail(f"No note matches {args.query!r}.")
        notes = read_notes(nids)
        scope = [n for n in nids if n in notes and not is_candidate(notes[n]["tags"])]
        if not scope:
            raise Fail("Every note the search matches is already a deletion candidate.")
        snap = card_states(scope, args.profile)
        cards = [c for n in scope for c in snap["cards"].get(n, [])]
        order = tag_order()
        roots = Counter(r for n in scope for r in {root_of(t) for t in notes[n]["tags"] if t.startswith("topic::")})
        placed = {n: home_of(notes[n]["tags"], order, roots) for n in scope}
        scope.sort(key=lambda n: (placed[n][1], n))
        for n in scope:
            review["index"][str(n)] = {"home": placed[n][0] or NO_TOPIC,
                                       "front": snippet(front_of(notes[n]["fields"]), 80)}
        review["source"] = {"kind": "notes", "query": args.query}
        review["start"] = {"notes": len(scope), "cards": len(cards),
                           "active": sum(c["queue"] != SUSPENDED for c in cards),
                           "suspended": sum(c["queue"] == SUSPENDED for c in cards),
                           "decks": dict(Counter(c["deck"] for c in cards).most_common()),
                           "models": dict(Counter(notes[n]["model"] for n in scope).most_common()),
                           "anchors": sum(is_anchor(notes[n]["tags"]) for n in scope),
                           "left_out": len(nids) - len(scope)}
        keys: list = scope
    else:
        path = (args.tsv or args.entries).expanduser()
        if not path.is_file():
            raise Fail(f"No file at {path}.")
        entries = read_tsv(path) if args.tsv else read_entries(path)
        if not entries:
            raise Fail(f"{path} holds no entry.")
        source = {f"E{i:04d}": e for i, e in enumerate(entries, 1)}
        for key, e in source.items():
            review["index"][key] = {"home": path.name, "front": snippet(front_of(e["fields"]), 80)}
        review["source"] = {"kind": "file", "path": str(path)}
        review["start"] = {"notes": len(source)}
        keys = list(source)
    number(review, pack(auto_sections(review, keys), args.size))
    if not args.dry_run:
        save_review(review)
        if not args.query:
            (review_dir(args.slug) / "source.json").write_text(json.dumps(source, ensure_ascii=False, indent=1),
                                                               encoding="utf-8")
    start = review["start"]
    print(f"Review {args.slug}: {start['notes']} {'entries' if args.query is None else 'notes'} in "
          f"{len(review['batches'])} batches of about {args.size}. "
          + ("A dry run: nothing is written yet." if args.dry_run else f"Folder: {rel(review_dir(args.slug))}/"))
    if args.query:
        print(f"  cards: {start['cards']} ({start['active']} active, {start['suspended']} suspended); decks: "
              + ", ".join(f"{k} {v}" for k, v in start["decks"].items()))
        print("  note types: " + ", ".join(f"{k} {v}" for k, v in start["models"].items())
              + f"; anchors: {start['anchors']}; already deletion candidates, left out: {start['left_out']}")
        loose = sum(v["home"] == NO_TOPIC for v in review["index"].values())
        if loose:
            print(f"  {loose} notes carry no topic:: tag: they are batched in the order they were added. Group them "
                  f"by subject (python3 {SCRIPT} list {args.slug}, then regroup) before the first batch is drafted.")
    else:
        print(f"  The entries are batched in the file's order. To batch them by subject: python3 {SCRIPT} list "
              f"{args.slug}, then regroup.")
    print(f"  end state: {PARK[args.park]}")
    print_batches(review)
    return 0


def cmd_list(args) -> int:
    review = load_review(args.slug)
    keys = batch_of(review, args.batch)["keys"] if args.batch else [k for b in review["batches"] for k in b["keys"]]
    where = {str(k): b["id"] for b in review["batches"] for k in b["keys"]}
    for key in keys:
        row = review["index"][str(key)]
        print(f"{key}  {where[str(key)]}  {row['home']}  |  {row['front']}")
    return 0


def cmd_regroup(args) -> int:
    review = load_review(args.slug)
    busy = [b["id"] for b in review["batches"] if b["status"] != "open"]
    if busy:
        raise Fail(f"Batches {', '.join(busy)} are drafted or applied: the batches can only be regrouped before "
                   "the first one is drafted.")
    groups = json.loads(args.source.read_text(encoding="utf-8"))
    every = [k for b in review["batches"] for k in b["keys"]]
    known = {str(k): k for k in every}
    seen: set[str] = set()
    sections = []
    for g in groups:
        members = []
        for key in g.get("keys", []):
            if str(key) not in known:
                raise Fail(f"{key} (group {g.get('title')!r}) is not in the review.")
            if str(key) in seen:
                raise Fail(f"{key} is in two groups.")
            seen.add(str(key))
            members.append(known[str(key)])
        if not g.get("title") or not members:
            raise Fail("Each group needs a \"title\" and a non-empty \"keys\" list.")
        sections.append(pack([(g["title"], members)], review["size"]))
    batches = [b for part in sections for b in part]
    rest = [k for k in every if str(k) not in seen]
    batches += pack(auto_sections(review, rest), review["size"])
    number(review, batches)
    save_review(review)
    print(f"{len(seen)} keys in {len(groups)} groups; {len(rest)} left in their own areas. {len(batches)} batches:")
    print_batches(review)
    return 0


def cmd_status(args) -> int:
    if not args.slug:
        found = sorted(REVIEWS.glob("*/review.json"))
        if not found:
            print(f"No review yet in {rel(REVIEWS)}/.")
        for path in found:
            r = json.loads(path.read_text(encoding="utf-8"))
            done = sum(b["status"] == "applied" for b in r["batches"])
            state = f"closed {r['closed']}" if r.get("closed") else "open"
            src = r["source"]
            scope = f"`{src['query']}`" if src["kind"] == "notes" else src["path"]
            print(f"{r['slug']:<20} {state:<18} {done}/{len(r['batches'])} batches applied  started {r['started']}  "
                  f"{r['title']}  ·  scope: {scope}")
        return 0
    review = load_review(args.slug)
    save_review(review)  # the README again, from the state
    src = review["source"]
    print(f"{review['title']} ({review['slug']}): "
          + (f"`{src['query']}`" if src["kind"] == "notes" else src["path"])
          + (f", closed {review['closed']}" if review.get("closed") else ", open")
          + f". Progress file: {rel(review_dir(review['slug']) / 'README.md')}")
    print_batches(review)
    waiting = [b["id"] for b in review["batches"] if b["status"] == "drafted"]
    midway = [b["id"] for b in review["batches"] if b["status"] == "planned"]
    nxt = next((b["id"] for b in review["batches"] if b["status"] == "open"), None)
    if midway:
        print(f"Approved and not verified: {', '.join(midway)}. Run verify on each before anything else.")
    if waiting:
        print(f"Drafted, waiting for the user's answer: {', '.join(waiting)}.")
    if nxt:
        print(f"Next to draft: {nxt} (python3 {SCRIPT} open {review['slug']} {nxt}).")
    elif not waiting and not midway and not review.get("closed"):
        print(f"Every batch is applied: python3 {SCRIPT} close {review['slug']}")
    return 0


def cmd_open(args) -> int:
    review = load_review(args.slug)
    b = batch_of(review, args.batch)
    ctx = read_context(review, b, args.profile)
    (review_dir(review["slug"]) / "batches").mkdir(parents=True, exist_ok=True)
    asis = []
    if is_file_review(review):
        drafts = []
        for n, key in enumerate(b["keys"], 1):
            e = ctx["entries"][key]
            asis.append({"n": n, "entry": key, "ref": e["ref"], "fields": e["fields"], "tags": e["tags"]})
            if e["fields"].get("Front") and e["fields"].get("Back"):
                drafts.append({"n": n, "front": e["fields"]["Front"], "back": e["fields"]["Back"], "tags": []})
        check_file = batch_file(review, b, "entries")
        check_file.write_text(json.dumps(drafts, ensure_ascii=False, indent=1), encoding="utf-8")
        hint = (f"The entries as they are, against the deck (read-only; expect a `rule` row on each for its "
                f"missing tags):\n  python3 {HEALTH} --drafts {rel(check_file)}\n" if drafts else "") + (
                "Every entry gets its TO BE (\"add\"). Propose \"skip\" only where the collection already holds "
                "the fact and the entry adds nothing to it (\"duplicate\", with \"of_note\"), or where no card can "
                "be written (\"no-map\", \"no-card\"), or a Decision of the review says so (\"decision\").")
    else:
        gone = [k for k in b["keys"] if k not in ctx["notes"]]
        for n, key in enumerate(b["keys"], 1):
            if key in gone:
                asis.append({"n": n, "nid": key, "gone": True})
                continue
            note, cards = ctx["notes"][key], ctx["cards"][key]
            asis.append({"n": n, "nid": key, "model": note["model"], "card": state_text(cards),
                         "anchor": is_anchor(note["tags"]), "fields": note["fields"], "tags": note["tags"]})
        live = [k for k in b["keys"] if k not in gone]
        hint = (f"The mechanical checks and the pairs, against the whole deck (read-only):\n  python3 {HEALTH} "
                f"--query 'nid:{','.join(map(str, live))}' --json {rel(batch_file(review, b, 'health'))}")
        models = Counter(ctx["notes"][k]["model"] for k in live)
        print(f"{b['id']} · {b['title']}: {len(live)} notes ("
              + ", ".join(f"{k} {v}" for k, v in models.most_common()) + "), "
              f"{sum(is_anchor(ctx['notes'][k]['tags']) for k in live)} anchors"
              + (f", {len(gone)} no longer in Anki" if gone else "") + ".")
    path = batch_file(review, b, "asis")
    path.write_text(json.dumps(asis, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"AS IS, to read in full: {rel(path)}")
    if hint:
        print(hint)
    print(f"Decisions go to {rel(decisions_file(review, b))}; then: python3 {SCRIPT} render {review['slug']} {b['id']}")
    return 0


def cmd_render(args) -> int:
    review = load_review(args.slug)
    b = batch_of(review, args.batch)
    if b["status"] == "applied":
        raise Fail(f"{b['id']} was applied on {b['date']}. A later change to one of its notes is /bim-fix's.")
    if b["status"] == "planned" and not args.again:
        raise Fail(f"{b['id']} is approved and its calls are out: run verify first. If part of it was applied and "
                   "the rest should change, verify, then say so to the user before rendering again (--again).")
    data = read_decisions(review, b)
    ctx = read_context(review, b, args.profile)
    read_others(data, ctx)
    items, errors, warnings = check(review, b, data, ctx, pending_ok=True)
    if errors:
        print(f"{b['id']} is not rendered: {len(errors)} thing(s) to fix in {rel(decisions_file(review, b))}:")
        print("\n".join(f"  - {e}" for e in errors))
        return 1
    folder = review_dir(review["slug"])
    out = folder / f"{b['id']}.md"
    out.write_text(build_md(review, b, data, items, ctx, warnings), encoding="utf-8")
    drafts = drafts_of(items, ctx)
    batch_file(review, b, "drafts").write_text(json.dumps(drafts, ensure_ascii=False, indent=1), encoding="utf-8")
    b.update(status="drafted", date=date.today().isoformat(), counts=tally(items), rendered=fingerprints(data, ctx))
    save_review(review)
    print(f"Wrote {rel(out)}: {len(items)} {'entries' if is_file_review(review) else 'notes'}, "
          f"{counts_line(b['counts'])}.")
    if data.get("leaves"):
        print(f"  leaves proposed: {', '.join(leaf_tags(data))}")
    for w in warnings:
        print(f"  to settle: {w}")
    if drafts:
        print(f"  {len(drafts)} TO BE text(s) to compare with the deck before the batch is shown (a draft's number "
              f"is the item's number and one digit: 0 its rewrite, 1–9 its new cards):\n  python3 {HEALTH} --drafts "
              f"{rel(batch_file(review, b, 'drafts'))}")
    return 0


def cmd_plan(args) -> int:
    review = load_review(args.slug)
    b = batch_of(review, args.batch)
    if b["status"] not in ("drafted", "planned"):
        raise Fail(f"{b['id']} is {b['status']}: only a rendered batch the user approved is planned.")
    if not args.approved.strip():
        raise Fail("--approved takes the user's reply that approved this batch, in their words.")
    data = read_decisions(review, b)
    ctx = read_context(review, b, args.profile)
    read_others(data, ctx)
    prints = fingerprints(data, ctx)
    if prints["file"] != b["rendered"]["file"]:
        raise Fail(f"{rel(decisions_file(review, b))} changed since {b['id']}.md was rendered: render it again, so "
                   "the file the user reads is the one that is applied.")
    if prints["anki"] != b["rendered"]["anki"]:
        raise Fail(f"A note or a card of {b['id']} changed in Anki since the batch was rendered. Render it again "
                   "and tell the user what changed: the approval was for another state.")
    items, errors, _ = check(review, b, data, ctx, pending_ok=False)
    file_review = is_file_review(review)
    if not file_review:
        errors += [f"#{it['n']} ({it['nid']}): the soft delete of an `anchor` note needs the user's own explicit "
                   "yes (\"anchor_ok\": true), or \"skip\": true." for it in items
                   if it["action"] in ("delete", "replace") and not it.get("skip") and not it.get("anchor_ok")
                   and is_anchor(ctx["notes"][it["nid"]]["tags"])]
    if errors:
        print(f"{b['id']} is not planned:")
        print("\n".join(f"  - {e}" for e in errors))
        return 1
    stamp = datetime.now()
    home = ctx.get("home", HOME_DECK)
    outs: dict[int, dict] = {}
    new: list[dict] = []
    plan_notes: dict[str, dict] = {}
    if file_review:
        for it in items:
            new += [{**n, "item": it["n"]} for n in entry_outcome(review, it)["new"]]
    else:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        for it in items:
            if it["action"] == "gone":
                continue
            nid = it["nid"]
            note, cards = ctx["notes"][nid], ctx["cards"][nid]
            o = outcome(review, it, note, cards)
            outs[nid] = o
            new += [{**n, "item": it["n"], "source": nid} for n in o["new"]]
            changed = bool(o["remove"] or o["add"] or o["forget"] or o["flag"] or o["soft"] or o["move"] or o["park"]
                           or o["new"] or (o["fields"] and o["fields"] != {k: note["fields"].get(k)
                                                                         for k in o["fields"]}))
            log = None
            if changed:  # bim-fix's undo log, in its format: /bim-fix undo <note ID> takes the note back
                log = LOG_DIR / f"{nid}-{stamp.strftime('%Y%m%d-%H%M%S')}.json"
                log.write_text(json.dumps({
                    "noteId": nid, "modelName": note["model"], "deck": cards[0]["deck"] if cards else home,
                    "suspended": any(c["queue"] == SUSPENDED for c in cards), "fields": note["fields"],
                    "tags": note["tags"], "cards": note["cards"],
                    "change": f"bim-review {review['slug']} {b['id']} #{it['n']}: {it['action']}",
                    "cost": o["cost"]}, ensure_ascii=False, indent=1), encoding="utf-8")
            plan_notes[str(nid)] = {"n": it["n"], "action": it["action"], "skipped": o["skipped"], "tags": o["want"],
                                    "fields": o["fields"], "was": digest(note["fields"]), "cards": o["cards"],
                                    "log": log.name if log else None}
    calls = make_calls(outs, ctx.get("notes", {}), new, home)
    plan = {"review": review["slug"], "batch": b["id"], "planned": stamp.isoformat(timespec="seconds"),
            "since_ms": int(stamp.timestamp() * 1000) - 300000, "approved": args.approved.strip(),
            "notes": plan_notes, "new": new, "calls": calls}
    batch_file(review, b, "plan").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    b.update(status="planned", date=date.today().isoformat(), approved=args.approved.strip())
    for tag, file in leaf_tags(data).items():
        if not any(leaf["tag"] == tag for leaf in review["leaves"]):
            review["leaves"].append({"batch": b["id"], "file": file, "tag": tag})
    save_review(review)
    logged = sum(1 for n in plan_notes.values() if n["log"])
    print(f"{b['id']} planned: {counts_line(tally(items))}. Undo log: {logged} entries in {rel(LOG_DIR)}/ "
          f"({stamp.strftime('%Y%m%d-%H%M%S')}); plan: {rel(batch_file(review, b, 'plan'))}")
    cost = sum(o["cost"] for o in outs.values()) + (0 if review["park"] != "none" else
                                                    sum(1 for n in new if "source" not in n))
    if cost:
        print(f"  {cost} card(s) end active and new: they add learning reviews from today "
              "(python3 .claude/skills/bim-fix/scripts/groom_budget.py gives today's room).")
    print_calls(review, b, calls)
    return 0


def load_plan(review: dict, b: dict) -> dict:
    path = batch_file(review, b, "plan")
    if not path.exists():
        raise Fail(f"{b['id']} has no plan yet: python3 {SCRIPT} plan {review['slug']} {b['id']} --approved '…'")
    return json.loads(path.read_text(encoding="utf-8"))


def cmd_calls(args) -> int:
    review = load_review(args.slug)
    b = batch_of(review, args.batch)
    print_calls(review, b, load_plan(review, b)["calls"], args.first, args.last)
    return 0


def find_new(plan: dict) -> tuple[dict[int, dict], list[str]]:
    """The notes the batch added, matched to the plan by their exact Front and Back: {index in plan: note}."""
    if not plan["new"]:
        return {}, []
    recent = [n for n in find_all(f"note:{NOTE_TYPE} added:3") if n >= plan["since_ms"]]
    notes = read_notes(recent)
    by_text = {(n["fields"].get("Front"), n["fields"].get("Back")): n for n in notes.values()}
    found, problems = {}, []
    for i, want in enumerate(plan["new"]):
        note = by_text.get((want["front"], want["back"]))
        if not note:
            problems.append(f"new card of #{want['item']} is not in Anki: {snippet(want['front'], 60)}")
        else:
            found[i] = note
    return found, problems


def cmd_verify(args) -> int:
    review = load_review(args.slug)
    b = batch_of(review, args.batch)
    plan = load_plan(review, b)
    nids = [int(k) for k in plan["notes"]]
    notes = read_notes(nids)
    found, problems = find_new(plan)
    snap = card_states([n for n in nids if n in notes] + [n["nid"] for n in found.values()], args.profile)
    for key, want in plan["notes"].items():
        nid, where = int(key), f"#{want['n']} ({key})"
        note = notes.get(nid)
        if not note:
            problems.append(f"{where}: the note is no longer in Anki.")
            continue
        if {t.casefold() for t in note["tags"]} != {t.casefold() for t in want["tags"]}:
            extra = sorted(set(note["tags"]) - set(want["tags"]))
            lacks = sorted(set(want["tags"]) - set(note["tags"]))
            problems.append(f"{where}: tags differ" + (f", still carries {' '.join(extra)}" if extra else "")
                            + (f", lacks {' '.join(lacks)}" if lacks else ""))
        if want["fields"] and not want["skipped"]:
            problems += [f"{where}: {k} differs from the TO BE (is the note open in Anki's Browse window?)"
                         for k, v in want["fields"].items() if note["fields"].get(k) != v]
        elif digest(note["fields"]) != want["was"]:
            problems.append(f"{where}: its text changed, and the batch doesn't change it.")
        cards = {str(c["cid"]): c for c in snap["cards"].get(nid, [])}
        for cid, end in want["cards"].items():
            c = cards.get(cid)
            if not c:
                problems.append(f"{where}: card {cid} is gone.")
                continue
            if (c["queue"] == SUSPENDED) != end["suspended"]:
                problems.append(f"{where}: card {cid} is {'suspended' if c['queue'] == SUSPENDED else 'active'}, "
                                f"expected {'suspended' if end['suspended'] else 'active'}.")
            if c["deck"].casefold() != end["deck"].casefold():
                problems.append(f"{where}: card {cid} is in {c['deck']}, expected {end['deck']}.")
            if end["red"] and c["flag"] != RED:
                problems.append(f"{where}: card {cid} has no red flag.")
            if end["new"] and c["type"] != 0:
                problems.append(f"{where}: card {cid} was not reset.")
    to_park: list[int] = []
    for i, note in found.items():
        want, where = plan["new"][i], f"new note {found[i]['nid']} (of #{plan['new'][i]['item']})"
        if set(note["tags"]) != set(want["tags"]):
            problems.append(f"{where}: tags are {' '.join(note['tags'])}, expected {' '.join(want['tags'])}.")
        for c in snap["cards"].get(note["nid"], []):
            if c["deck"].casefold() != HOME_DECK:
                problems.append(f"{where}: card {c['cid']} is in {c['deck']}, expected {HOME_DECK}.")
            if want["suspended"] and c["queue"] != SUSPENDED:
                to_park.append(c["cid"])
            elif not want["suspended"] and c["queue"] == SUSPENDED:
                problems.append(f"{where}: card {c['cid']} is suspended, expected active.")
    if problems:
        print(f"{b['id']} is not as planned ({len(problems)}):")
        print("\n".join(f"  - {p}" for p in problems[:args.limit]))
        if len(problems) > args.limit:
            print(f"  … and {len(problems) - args.limit} more (--limit 0 for all).")
        if to_park:
            print(f"  ({len(to_park)} new card(s) also wait to be suspended; verify prints that call once the "
                  "rest is as planned.)")
        print("Report this as it is. Make no further call on your own.")
        return 1
    if to_park:
        print(f"One more call: the {len(to_park)} new card(s) of {b['id']} end suspended.\n"
              f"  1. card_suspend     {json.dumps({'card_ids': sorted(to_park)}, separators=(',', ':'))}\n"
              f"     expect: suspended_count {len(to_park)}\n"
              f"Then: python3 {SCRIPT} verify {review['slug']} {b['id']}")
        return 0
    added: dict[int, list[int]] = {}
    for i, note in found.items():
        added.setdefault(plan["new"][i].get("source", 0), []).append(note["nid"])
    for source, ids in added.items():  # so that /bim-fix undo finds the notes a replacement added
        log = plan["notes"].get(str(source), {}).get("log")
        if log and (LOG_DIR / log).exists():
            entry = json.loads((LOG_DIR / log).read_text(encoding="utf-8"))
            entry["added"] = ids
            (LOG_DIR / log).write_text(json.dumps(entry, ensure_ascii=False, indent=1), encoding="utf-8")
    counts: Counter = Counter()
    for want in plan["notes"].values():
        counts["skipped" if want["skipped"] else want["action"]] += 1
    if is_file_review(review):
        counts = Counter(b.get("counts", {}))
    counts["new"] = len(found)
    b.update(status="applied", date=date.today().isoformat(), counts={k: v for k, v in counts.items() if v},
             added=sorted(n["nid"] for n in found.values()))
    save_review(review)
    print(f"{b['id']} is applied as planned: {counts_line(b['counts'])}. "
          f"Progress: {rel(review_dir(review['slug']) / 'README.md')}")
    nxt = next((x["id"] for x in review["batches"] if x["status"] == "open"), None)
    waiting = [x["id"] for x in review["batches"] if x["status"] == "drafted"]
    if waiting:
        print(f"Drafted, waiting for the user's answer: {', '.join(waiting)}.")
    if nxt:
        print(f"Next to draft: {nxt} (python3 {SCRIPT} open {review['slug']} {nxt}).")
    elif not waiting:
        print(f"Every batch is applied: python3 {SCRIPT} close {review['slug']}")
    return 0


def cmd_release(args) -> int:
    review = load_review(args.slug)
    chosen = [batch_of(review, x) for x in args.batches] or [b for b in review["batches"] if b["status"] == "applied"]
    held: dict[int, int] = {}  # card -> note
    earlier = 0
    new_notes: list[int] = []
    for b in chosen:
        if b["status"] != "applied":
            raise Fail(f"{b['id']} is {b['status']}: only an applied batch is released.")
        plan = load_plan(review, b)
        for key, want in plan["notes"].items():
            if want["skipped"] or want["action"] in ("delete", "replace"):
                continue
            for cid, end in want["cards"].items():
                if end["suspended"] and (args.all or not end["was_suspended"]):
                    held[int(cid)] = int(key)
                elif end["suspended"]:
                    earlier += 1
        new_notes += b.get("added", [])
    notes = read_notes(sorted(set(held.values()) | set(new_notes)))
    snap = card_states(list(notes), args.profile)
    for nid in new_notes:
        for c in snap["cards"].get(nid, []):
            held[c["cid"]] = nid
    live = {c["cid"]: c for nid in notes for c in snap["cards"].get(nid, [])}
    cards = sorted(cid for cid, nid in held.items() if nid in notes and not is_candidate(notes[nid]["tags"])
                   and cid in live and live[cid]["queue"] == SUSPENDED)
    fresh = sum(live[c]["type"] == 0 for c in cards)
    names = ", ".join(b["id"] for b in chosen)
    if not cards:
        print(f"Nothing to release in {names}: no card the review parked is still suspended."
              + (f" {earlier} card(s) were suspended before the review and stay so (--all includes them)."
                 if earlier else ""))
        return 0
    print(f"{len(cards)} suspended card(s) in {names} to release, {fresh} of them new: each new card adds learning "
          "reviews from the day it is released (python3 .claude/skills/bim-fix/scripts/groom_budget.py gives "
          "today's room)." + (f" {earlier} more were suspended before the review and stay so (--all includes them)."
                              if earlier else ""))
    print("After the user's yes, make these calls, then run this command again: it must find nothing left.")
    for i, part in enumerate(chunks(cards, ID_CHUNK), 1):
        print(f"{i:>3}. card_unsuspend   {json.dumps({'card_ids': part}, separators=(',', ':'))}\n"
              f"     expect: unsuspended_count {len(part)}")
    return 0


def cmd_decide(args) -> int:
    review = load_review(args.slug)
    review["decisions"].append({"date": date.today().isoformat(), "text": args.text.strip()})
    save_review(review)
    print(f"Recorded in {rel(review_dir(review['slug']) / 'README.md')} › Decisions.")
    return 0


def cmd_close(args) -> int:
    review = load_review(args.slug)
    unfinished = [b for b in review["batches"] if b["status"] != "applied"]
    if unfinished and not args.as_is:
        raise Fail(f"Not applied yet: {', '.join(b['id'] + ' (' + b['status'] + ')' for b in unfinished)}. Close "
                   "with --as-is only when the user says to leave them.")
    if any(b["status"] == "planned" for b in unfinished):
        raise Fail("A batch is approved and not verified: run verify on it first. One that is left unapplied "
                   "goes back to drafted with render --again.")
    kept: list[int] = []
    sums: Counter = Counter()
    for b in review["batches"]:
        if b["status"] != "applied":
            b["status"] = "left"
            continue
        sums.update(b.get("counts", {}))
        plan = load_plan(review, b)
        kept += [int(k) for k, v in plan["notes"].items() if v["action"] in ("keep", "retag", "rewrite")
                 and not v["skipped"]]
        kept += b.get("added", [])
    problems: list[str] = []
    joined: list[int] = []
    if kept:
        notes = read_notes(kept)
        defined = defined_topic_tags()
        snap = card_states(list(notes), args.profile)
        for nid in kept:
            note = notes.get(nid)
            if not note or is_candidate(note["tags"]):
                continue  # deleted, or soft-deleted since: the user's own change
            topics = [t for t in note["tags"] if t.startswith("topic::")]
            blooms = [t for t in note["tags"] if t.startswith("bloom::")]
            if not 1 <= len(topics) <= 3 or len(blooms) != 1:
                problems.append(f"{nid}: {len(topics)} topic:: and {len(blooms)} bloom:: tags")
            problems += [f"{nid}: {t} is in no topic/ file" for t in topics if t not in defined]
            if review["move"] and any(c["deck"].casefold() != HOME_DECK for c in snap["cards"].get(nid, [])):
                problems.append(f"{nid}: a card outside {HOME_DECK}")
    if review["source"]["kind"] == "notes":
        every = {k for b in review["batches"] for k in b["keys"]}
        now = find_all(review["source"]["query"])
        fresh = [n for n in now if n not in every and n not in kept]
        joined = [n for n, note in read_notes(fresh).items() if not is_candidate(note["tags"])]
    total = sum(len(b["keys"]) for b in review["batches"] if b["status"] == "applied")
    result = (f"Closed {date.today().isoformat()}. {len(review['batches']) - len(unfinished)} of "
              f"{len(review['batches'])} batches applied, {total} "
              f"{'entries' if is_file_review(review) else 'notes'}: {counts_line(sums)}.")
    if unfinished:
        result += f" Left as they are: {', '.join(b['id'] for b in unfinished)}."
    result += (" End check: every kept note has its required tags from `topic/`"
               + (" and sits in `default`." if review["move"] else ".")) if not problems else \
        f" End check: {len(problems)} thing(s) to look at: " + "; ".join(problems[:10]) + "."
    if joined:
        result += (f" {len(joined)} note(s) joined the scope after the start and were not reviewed: "
                   f"`nid:{','.join(map(str, joined[:50]))}`.")
    if sums.get("delete") or sums.get("replace"):
        result += " The soft-deleted notes wait for you: browse `tag:meta::delete-candidate`."
    review.update(closed=date.today().isoformat(), result=result)
    save_review(review)
    print(result)
    print(f"Progress file: {rel(review_dir(review['slug']) / 'README.md')}")
    return 1 if problems else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", help="Anki profile name (default: the only profile with a collection)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("start", help="start a review: read the scope and cut it into batches (read-only)")
    p.add_argument("slug", help="the review's name: its folder in reports/review/")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--query", help="Anki search for the notes, e.g. 'tag:topic::linux' or 'deck:old'")
    src.add_argument("--tsv", type=Path, help="a text export (Anki's Notes in Plain Text, tab- or comma-separated)")
    src.add_argument("--entries", type=Path, help="a JSON list of entries taken from any other file")
    p.add_argument("--title", help="the title of the progress file")
    p.add_argument("--size", type=int, default=SIZE, help=f"notes per batch (default: {SIZE})")
    p.add_argument("--depth", type=int, default=1, help="topic levels below the root in an area (default: 1)")
    p.add_argument("--park", choices=tuple(PARK), default="changed",
                   help="which cards end suspended: the reset and new ones (changed, the default), all, or none")
    p.add_argument("--stay", action="store_true", help="leave kept notes in their deck (default: move to default)")
    p.add_argument("--dry-run", action="store_true", help="print the plan and write nothing")
    p.set_defaults(fn=cmd_start)

    p = sub.add_parser("list", help="the keys of a review or of one batch, with area and the start of the front")
    p.add_argument("slug")
    p.add_argument("batch", nargs="?")
    p.set_defaults(fn=cmd_list)

    p = sub.add_parser("regroup", help="batch by subject, from a JSON list of {title, keys}")
    p.add_argument("slug")
    p.add_argument("--from", dest="source", type=Path, required=True)
    p.set_defaults(fn=cmd_regroup)

    p = sub.add_parser("status", help="the reviews, or one review's batches (rewrites its README)")
    p.add_argument("slug", nargs="?")
    p.set_defaults(fn=cmd_status)

    for name, fn, text in (("open", cmd_open, "write a batch's AS IS file and name the check to run"),
                           ("verify", cmd_verify, "check Anki against an approved batch's plan")):
        p = sub.add_parser(name, help=text)
        p.add_argument("slug")
        p.add_argument("batch")
        p.add_argument("--limit", type=int, default=LIMIT)
        p.set_defaults(fn=fn)

    p = sub.add_parser("render", help="validate a batch's decisions and write the file the user reads")
    p.add_argument("slug")
    p.add_argument("batch")
    p.add_argument("--again", action="store_true", help="render an approved batch again, after a partial apply")
    p.set_defaults(fn=cmd_render)

    p = sub.add_parser("plan", help="write the undo log of an approved batch and print the calls")
    p.add_argument("slug")
    p.add_argument("batch")
    p.add_argument("--approved", required=True, help="the user's reply that approved the batch, in their words")
    p.set_defaults(fn=cmd_plan)

    p = sub.add_parser("calls", help="print a planned batch's calls again, or a slice of them")
    p.add_argument("slug")
    p.add_argument("batch")
    p.add_argument("--from", dest="first", type=int, default=1)
    p.add_argument("--to", dest="last", type=int)
    p.set_defaults(fn=cmd_calls)

    p = sub.add_parser("release", help="the call that unsuspends the cards the review parked (read-only)")
    p.add_argument("slug")
    p.add_argument("batches", nargs="*")
    p.add_argument("--all", action="store_true", help="also the kept cards that were suspended before the review")
    p.set_defaults(fn=cmd_release)

    p = sub.add_parser("decide", help="record a decision in the progress file")
    p.add_argument("slug")
    p.add_argument("text")
    p.set_defaults(fn=cmd_decide)

    p = sub.add_parser("close", help="the end check, and the result in the progress file")
    p.add_argument("slug")
    p.add_argument("--as-is", action="store_true", help="close with batches left unapplied, at the user's word")
    p.set_defaults(fn=cmd_close)

    args = ap.parse_args()
    if getattr(args, "limit", None) == 0:
        args.limit = 10 ** 9
    try:
        return args.fn(args)
    except Fail as exc:
        print(exc, file=sys.stderr)
        return 1
    except urllib.error.HTTPError as exc:
        print(f"The AnkiMCP server answered with an error: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        if isinstance(exc, (FileNotFoundError, PermissionError, IsADirectoryError)):
            print(f"Can't read or write a file: {exc}", file=sys.stderr)
            return 1
        print(f"Can't reach Anki. {unreachable('review cards')}", file=sys.stderr)
        return 2
    except RuntimeError as exc:
        print(f"Anki reported an error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
