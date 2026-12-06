#!/usr/bin/env python3
"""Retire out-of-date knowledge, and bring it back: find the notes of a topic or a source, group them, record each
card's state before anything changes, and check the result afterwards.

This script makes no write to Anki. It reads, writes the record, and prints the calls to make; Claude makes them
with the add-on's tools (tag_batch, card_set_flag, card_suspend, card_unsuspend), and `verify` reads the result
back, inside the run and outside it.

Two sources, both read-only:
- the AnkiMCP add-on's find_notes, for the notes a search matches;
- a private copy of the collection file, for every note's tags and every card's queue, flag, and deck. No add-on
  tool returns a card's flag, and find_notes answers per note, not per card. Each read is checked against
  find_notes (is:suspended, flag:N, the two tags) for the notes of the run, and refused when the two disagree.

A decision per group, and what it changes:
- obsolete: the soft delete of docs/ANKI_SYSTEM.md › Deleting Cards. The note gets meta::delete-candidate::obsolete,
  and its cards a red flag and a suspension. A note that is already a deletion candidate is left alone.
- not-sure: the note gets meta::not-sure, for bim-fix to check it against the current version. Nothing else.
- keep: nothing.
Notes tagged `anchor` follow --anchors (default: keep), never their group.

The record is backup/retire-log/<run>.json (not committed; IDs, tags, and card states, no card text): each note's
tags and whether the run added its tag, and each card's queue, flag, and deck. `undo` works from it and undoes only
what the run did, and only where it is still as the run left it: the tag goes if the run added it, a red flag goes
back to the recorded flag, and a card is unsuspended only if it was not suspended before.

Usage (from the repo root, Anki running):
    anki_retire.py plan --query 'tag:source::book::x::y-2ed' --by topic --json plan.json
    anki_retire.py preview --plan plan.json --set G1=obsolete --set G2=not-sure --rest keep --out preview.json
    anki_retire.py record --preview preview.json      # writes the record, prints the calls
    anki_retire.py verify <run>                       # after the calls: is everything as expected?
    anki_retire.py runs                               # the records, newest first
    anki_retire.py undo <run>                         # what bringing it back would change, and a token
    anki_retire.py undo <run> --token <token>         # records the undo, prints the calls; then verify <run>
    anki_retire.py calls <run> [--from 3 --to 5]      # the pending calls again

Exit code 0 when the command finishes, 1 when something is refused or doesn't match, 2 when Anki can't be reached.
Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import sys
import tempfile
import time
import urllib.error
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
LOG_DIR = REPO / "backup" / "retire-log"
TOPIC_DIR = REPO / "topic"
sys.dont_write_bytecode = True  # no __pycache__ in scripts/
sys.path.insert(0, str(REPO / "scripts"))
from anki_mcp import call, collection_path, copy_collection, unreachable  # noqa: E402  (the shared Anki helpers)

SCRIPT = ".claude/skills/bim-retire/scripts/anki_retire.py"
TAGS = {"obsolete": "meta::delete-candidate::obsolete", "not-sure": "meta::not-sure"}
DECISIONS = ("obsolete", "not-sure", "keep")
DELETE_PREFIX = "meta::delete-candidate"
ANCHOR = "anchor"
HOME_DECK = "default"
SUSPENDED = -1
RED = 1
FLAGS = {0: "no flag", 1: "red", 2: "orange", 3: "green", 4: "blue", 5: "pink", 6: "turquoise", 7: "purple"}
CHUNK = 200       # IDs per call: short enough to copy into a tool call without a slip
INLINE = 20000    # characters of calls printed at once; a longer list is printed in slices with `calls`
SAMPLE = 8        # notes per group named for a closer read
LIMIT = 20        # rows per list in the text output; the JSON files hold every row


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


def snapshot(profile: str | None) -> dict:
    """Every note's tags and first field, and every card's state, from a private copy of the collection file.

    The copy is deleted before this returns. One taken in the middle of a write can be unreadable: retried."""
    path = collection_path(profile)
    for attempt in range(3):
        with tempfile.TemporaryDirectory() as tmp:
            db = sqlite3.connect(str(copy_collection(path, Path(tmp))))
            try:
                decks = {did: name.replace("\x1f", "::") for did, name in db.execute("SELECT id, name FROM decks")}
                notes = {nid: {"tags": tags.split(), "front": str(sfld)}
                         for nid, tags, sfld in db.execute("SELECT id, tags, sfld FROM notes")}
                cards = defaultdict(list)
                for cid, nid, did, odid, queue, ctype, flags in db.execute(
                        "SELECT id, nid, did, odid, queue, type, flags FROM cards ORDER BY id"):
                    home = odid or did  # a card in a filtered deck keeps its home deck in odid
                    cards[nid].append({"cid": cid, "queue": queue, "type": ctype, "flag": flags & 7,
                                       "deck": decks.get(home, str(home)),
                                       "filtered": decks.get(did, str(did)) if odid else None})
                return {"notes": notes, "cards": dict(cards)}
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


def candidate_tags(tags: list[str]) -> list[str]:
    return [t for t in tags if t.casefold().startswith(DELETE_PREFIX)]


def suspended(card: dict) -> bool:
    return card["queue"] == SUSPENDED


def disagreements(nids: list[int], snap: dict) -> list[str]:
    """Where the add-on and the copy differ on these notes: suspension, flags, and the two tags."""
    out = []

    def cards(nid: int) -> list[dict]:
        return snap["cards"].get(nid, [])

    for part in chunks(sorted(nids), 200):
        scope = "nid:" + ",".join(map(str, part))
        checks = [("suspended", "is:suspended", lambda n: any(suspended(c) for c in cards(n))),
                  ("flagged", "-flag:0", lambda n: any(c["flag"] for c in cards(n)))]
        for tag in TAGS.values():
            checks.append((tag, f'"tag:{tag}"', lambda n, t=tag: has_tag(snap["notes"][n]["tags"], t)))
        flagged = False
        for label, term, test in checks:
            live = set(find_all(f"{scope} {term}"))
            copy = {n for n in part if test(n)}
            flagged = flagged or (label == "flagged" and bool(live | copy))
            if live != copy:
                out.append(f"{label}: {', '.join(map(str, sorted(live ^ copy)[:5]))}")
        if flagged:  # which color, only where there is a flag at all
            for flag in range(1, 8):
                live = set(find_all(f"{scope} flag:{flag}"))
                copy = {n for n in part if any(c["flag"] == flag for c in cards(n))}
                if live != copy:
                    out.append(f"{FLAGS[flag]} flag: {', '.join(map(str, sorted(live ^ copy)[:5]))}")
    return out


def read_state(nids: list[int], profile: str | None) -> dict:
    """A snapshot that Anki itself confirms for these notes. Raises Fail when the two keep disagreeing."""
    diff: list[str] = []
    for attempt in range(3):
        snap = snapshot(profile)
        missing = [n for n in nids if n not in snap["notes"]]
        diff = [f"not in the copy: {', '.join(map(str, missing[:5]))}"] if missing else disagreements(nids, snap)
        if not diff:
            return snap
        time.sleep(1)
    raise Fail("Anki and the copy of its collection file disagree (" + "; ".join(diff[:4]) + "). A change may be "
               "in flight: nothing was recorded. Run the command again; if it repeats, close Anki's Browse "
               "window and try once more.")


def existing(nids: list[int]) -> set[int]:
    """The notes of the list that are still in the collection."""
    found: set[int] = set()
    for part in chunks(sorted(nids), 200):
        found |= set(find_all("nid:" + ",".join(map(str, part))))
    return found


# --- groups ----------------------------------------------------------------------------------------

def area(tag: str, depth: int) -> str:
    return "::".join(tag.split("::")[:2 + depth])


def group_key(tags: list[str], by: str, depth: int) -> tuple:
    sources = tuple(sorted(t for t in tags if t.startswith("source::"))) or ("(no source)",)
    areas = tuple(sorted({area(t, depth) for t in tags if t.startswith("topic::")})) or ("(no topic)",)
    return {"source": (sources,), "topic": (areas,), "both": (sources, areas)}[by]


def added(nid: int) -> str:
    return datetime.fromtimestamp(nid / 1000).strftime("%Y-%m")


def tally(nids: list[int], snap: dict) -> dict:
    c = Counter()
    decks, flags = Counter(), Counter()
    for nid in nids:
        tags = snap["notes"][nid]["tags"]
        c["notes"] += 1
        c["anchors"] += is_anchor(tags)
        c["candidates"] += bool(candidate_tags(tags))
        c["not_sure"] += has_tag(tags, TAGS["not-sure"])
        for card in snap["cards"].get(nid, []):
            c["cards"] += 1
            c["suspended" if suspended(card) else "active"] += 1
            c["filtered"] += bool(card["filtered"])
            decks[card["deck"]] += 1
            if card["flag"]:
                flags[FLAGS[card["flag"]]] += 1
    span = sorted(added(n) for n in nids)
    return {**{k: c[k] for k in ("notes", "cards", "active", "suspended", "filtered", "anchors", "candidates",
                                 "not_sure")},
            "flags": dict(flags), "decks": dict(decks), "added": [span[0], span[-1]] if span else []}


def topic_files() -> dict:
    """root → the file that owns it and its Version line."""
    out = {}
    for path in sorted(TOPIC_DIR.glob("*.md")):
        with path.open(encoding="utf-8") as fh:
            head = fh.read(8000)
        m = re.search(r"^\*\*Root:\*\*\s*`topic::([a-z0-9\-]+)`", head, re.M)
        if m:
            v = re.search(r"^\*\*Version:\*\*\s*(.+?)(?=\n\s*\n|\n\*\*)", head, re.M | re.S)
            out[m.group(1)] = {"file": f"topic/{path.name}", "version": " ".join(v.group(1).split()) if v else None}
    return out


def make_plan(query: str, by: str, depth: int, profile: str | None) -> dict:
    nids = find_all(query)
    if not nids:
        raise Fail(f"No note matches {query}. Check the tag in Anki's browser, or the topic's root in topic/.")
    snap = read_state(nids, profile)
    members = defaultdict(list)
    for nid in nids:
        members[group_key(snap["notes"][nid]["tags"], by, depth)].append(nid)
    ordered = sorted(members.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    groups = []
    for i, (key, ids) in enumerate(ordered, 1):
        ids.sort()
        step = max(1, len(ids) // SAMPLE)
        groups.append({"id": f"G{i}", "label": " × ".join(" + ".join(part) for part in key), "notes": ids,
                       "counts": tally(ids, snap), "sample": ids[::step][:SAMPLE],
                       "anchors": [n for n in ids if is_anchor(snap["notes"][n]["tags"])]})
    files = topic_files()
    roots = Counter(root for n in nids for root in
                    {t.split("::")[1] for t in snap["notes"][n]["tags"] if t.startswith("topic::") and t[7:]})
    return {"query": query, "by": by, "depth": depth, "created": datetime.now().isoformat(timespec="seconds"),
            "counts": tally(nids, snap), "groups": groups,
            "taxonomy": [{"root": f"topic::{r}", "notes": n, **files.get(r, {"file": None, "version": None})}
                         for r, n in roots.most_common()],
            "notes": {str(n): {"front": snap["notes"][n]["front"][:120], "tags": snap["notes"][n]["tags"],
                               "cards": snap["cards"].get(n, [])} for n in nids}}


# --- the change ------------------------------------------------------------------------------------

def decide(plan: dict, sets: dict, rest: str | None, anchors: str, notes: dict) -> dict[int, str]:
    """nid → decision. A note override beats the anchor rule, which beats the group."""
    known = {g["id"] for g in plan["groups"]}
    if unknown := sorted(set(sets) - known):
        raise Fail(f"No such group in the plan: {', '.join(unknown)}. The plan has {', '.join(sorted(known))}.")
    out = {}
    for g in plan["groups"]:
        decision = sets.get(g["id"], rest)
        if decision is None:
            raise Fail(f"{g['id']} has no decision: give --set {g['id']}=<decision>, or --rest for the others.")
        for nid in g["notes"]:
            out[nid] = decision
        if decision != "keep":  # an anchor in a kept group is kept like the rest
            for nid in g["anchors"]:
                out[nid] = anchors
    in_plan = set(out)
    for nid, decision in notes.items():
        if nid not in in_plan:
            raise Fail(f"Note {nid} is not in the plan.")
        out[nid] = decision
    return out


def build_changes(decisions: dict[int, str], snap: dict) -> tuple[list[dict], list[dict]]:
    """(the notes that change, with their state before; the notes left alone, with the reason)."""
    changes, skipped = [], []
    for nid, decision in sorted(decisions.items()):
        if decision == "keep":
            continue
        note = snap["notes"].get(nid)
        if note is None:
            skipped.append({"nid": nid, "why": "no longer in the collection"})
            continue
        tags = note["tags"]
        if held := candidate_tags(tags):
            skipped.append({"nid": nid, "why": f"already a deletion candidate ({held[0]})"})
            continue
        tag = TAGS[decision]
        if decision == "not-sure" and has_tag(tags, tag):
            skipped.append({"nid": nid, "why": f"already carries {tag}"})
            continue
        changes.append({"nid": nid, "decision": decision, "anchor": is_anchor(tags), "tag": tag,
                        "add": not has_tag(tags, tag), "tags": tags, "cards": snap["cards"].get(nid, [])})
    return changes, skipped


def token_of(payload) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:12]


def retire_token(changes: list[dict], skipped: list[dict]) -> str:
    """Changes only with what the approval was about: the notes, their tags, each card's suspension and flag."""
    return token_of([[(c["nid"], c["decision"], sorted(c["tags"]),
                       [(k["cid"], suspended(k), k["flag"]) for k in c["cards"]]) for c in changes],
                     sorted(s["nid"] for s in skipped)])


def retire_work(changes: list[dict]) -> dict:
    """What the run writes: tag operations, flags by value, and the cards to suspend."""
    add = defaultdict(list)
    red, park = [], []
    for c in changes:
        if c["add"]:
            add[c["tag"]].append(c["nid"])
        if c["decision"] == "obsolete":
            red += [k["cid"] for k in c["cards"] if k["flag"] != RED]
            park += [k["cid"] for k in c["cards"] if not suspended(k)]
    return {"tags": [("add", tag, ids) for tag, ids in sorted(add.items())],
            "flags": {RED: red} if red else {}, "suspend": park, "unsuspend": []}


def make_calls(work: dict) -> list[dict]:
    """The tool calls, in the order of Deleting Cards: tags, flags, suspension."""
    calls = []
    for kind, tag, ids in work["tags"]:
        for part in chunks(sorted(ids), CHUNK):
            calls.append({"tool": "tag_batch", "expect": f"affected_count {len(part)}",
                          "args": {"operations": [{"type": kind, "note_ids": part, "tags": tag}]}})
    for flag, ids in sorted(work["flags"].items()):
        for part in chunks(sorted(ids), CHUNK):
            calls.append({"tool": "card_set_flag", "expect": f"flagged_count {len(part)}",
                          "args": {"card_ids": part, "flag": flag}})
    for part in chunks(sorted(work["suspend"]), CHUNK):
        calls.append({"tool": "card_suspend", "expect": f"suspended_count {len(part)}", "args": {"card_ids": part}})
    for part in chunks(sorted(work["unsuspend"]), CHUNK):
        calls.append({"tool": "card_unsuspend", "expect": "the count it reports is the number sent, not checked",
                      "args": {"card_ids": part}})
    return calls


def outside(snap: dict, run_nids: set[int]) -> dict:
    """The state of everything that is not in the run, so that verify can tell a stray write."""
    parked, flags = [], {}
    for nid, cards in snap["cards"].items():
        if nid in run_nids:
            continue
        for card in cards:
            if suspended(card):
                parked.append(card["cid"])
            if card["flag"]:
                flags[str(card["cid"])] = card["flag"]
    tags = {tag: sorted(n for n, note in snap["notes"].items() if n not in run_nids and has_tag(note["tags"], tag))
            for tag in TAGS.values()}
    return {"suspended": sorted(parked), "flags": flags, "tags": tags}


def outside_diff(before: dict, snap: dict, run_nids: set[int]) -> list[str]:
    now = outside(snap, run_nids)
    known = {c["cid"] for cards in snap["cards"].values() for c in cards}
    out = []
    was, is_ = set(before["suspended"]), set(now["suspended"])
    for label, ids in (("suspended", is_ - was), ("unsuspended", (was - is_) & known)):
        if ids:
            out.append(f"{len(ids)} card(s) {label}: {', '.join(map(str, sorted(ids)[:8]))}")
    changed = sorted(cid for cid in set(before["flags"]) | set(now["flags"])
                     if before["flags"].get(cid, 0) != now["flags"].get(cid, 0) and int(cid) in known)
    if changed:
        out.append(f"{len(changed)} card(s) with another flag: {', '.join(changed[:8])}")
    for tag in TAGS.values():
        gained = set(now["tags"][tag]) - set(before["tags"][tag])
        lost = (set(before["tags"][tag]) - set(now["tags"][tag])) & set(snap["notes"])
        for label, ids in ((f"gained {tag}", gained), (f"lost {tag}", lost)):
            if ids:
                out.append(f"{len(ids)} note(s) {label}: {', '.join(map(str, sorted(ids)[:8]))}")
    return out


# --- the record ------------------------------------------------------------------------------------

def record_path(run: str) -> Path:
    path = LOG_DIR / f"{run.removesuffix('.json')}.json"
    if not path.exists():
        have = ", ".join(p.stem for p in sorted(LOG_DIR.glob("*.json"))[-5:]) or "none"
        raise Fail(f"No record {path.relative_to(REPO)}. Records: {have}. Without a record nothing can be "
                   "restored exactly: see the skill's 'No record'.")
    return path


def load_record(run: str) -> tuple[Path, dict]:
    path = record_path(run)
    return path, json.loads(path.read_text(encoding="utf-8"))


def save_record(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def status(record: dict) -> str:
    pending = record.get("pending")
    if pending:
        return "recorded, not verified" if pending["phase"] == "retire" else "undo recorded, not verified"
    done = sum(1 for n in record["notes"] if n.get("undone"))
    if done == len(record["notes"]):
        return "undone"
    if done:
        return f"partly undone ({done} of {len(record['notes'])} notes)"
    return "applied" if record.get("applied") else "recorded"


def print_calls(run: str, calls: list[dict], first: int = 1, last: int | None = None) -> None:
    last = min(last or len(calls), len(calls))
    lines = [f"{i:>3}. {c['tool']:<15} {json.dumps(c['args'], separators=(',', ':'))}\n"
             f"     expect: {c['expect']}" for i, c in enumerate(calls, 1) if first <= i <= last]
    if not calls:
        print("No call to make: nothing changes in Anki.")
    elif first == 1 and last == len(calls) and sum(map(len, lines)) > INLINE:
        print(f"{len(calls)} calls, too long to print at once. Print them in slices, a few at a time:\n"
              f"  python3 {SCRIPT} calls {run} --from 1 --to 3")
    else:
        print(f"Calls to make with the mcp__anki__ tools, in this order ({first}–{last} of {len(calls)}). Copy "
              "each argument as printed, check the count each call reports, and stop at the first failure:")
        print("\n".join(lines))
    print(f"Then: python3 {SCRIPT} verify {run}")


# --- commands --------------------------------------------------------------------------------------

def clip(text: str, width: int) -> str:
    text = " ".join(text.split())
    return text if len(text) <= width else text[:width - 1] + "…"


def state_line(c: dict) -> str:
    flags = ", ".join(f"{n} {name}" for name, n in sorted(c["flags"].items())) or "none"
    decks = ", ".join(f"{name} {n}" for name, n in sorted(c["decks"].items(), key=lambda kv: -kv[1]))
    return (f"{c['notes']} notes, {c['cards']} cards  ·  active {c['active']}, suspended {c['suspended']}"
            f"  ·  flags of their own: {flags}  ·  anchors {c['anchors']}\n"
            f"Already deletion candidates: {c['candidates']}  ·  already {TAGS['not-sure']}: {c['not_sure']}"
            f"  ·  in a filtered deck now: {c['filtered']}  ·  decks: {decks}")


def cmd_plan(args) -> int:
    plan = make_plan(args.query, args.by, args.depth, args.profile)
    c = plan["counts"]
    print(f"Scope: {plan['query']}  ·  grouped by {plan['by']}"
          + (f" (topic depth {plan['depth']})" if plan["by"] != "source" else ""))
    print(state_line(c))
    for t in plan["taxonomy"]:
        where = f"{t['file']}  ·  Version: {clip(t['version'], 150) if t['version'] else 'none stated'}" \
            if t["file"] else "no file in topic/ has this root"
        print(f"{t['root']} ({t['notes']} notes): {where}")
    print(f"\n{'ID':<5}{'Notes':>6}{'Active':>8}{'Susp.':>7}{'Flags':>7}{'Anchors':>9}  {'Added':<18} Group")
    shown = plan["groups"][:args.limit or None]
    for g in shown:
        k = g["counts"]
        span = k["added"][0] if k["added"][0] == k["added"][1] else f"{k['added'][0]} … {k['added'][1]}"
        print(f"{g['id']:<5}{k['notes']:>6}{k['active']:>8}{k['suspended']:>7}{sum(k['flags'].values()):>7}"
              f"{k['anchors']:>9}  {span:<18} {g['label']}")
    if len(shown) < len(plan["groups"]):
        print(f"… {len(plan['groups']) - len(shown)} more groups (--limit 0 for all, or a coarser --by / --depth)")
    print("\nNotes to read per group (notes_info):")
    for g in shown:
        print(f"  {g['id']}: {', '.join(map(str, g['sample']))}")
    if args.json:
        args.json.write_text(json.dumps(plan, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"\nPlan: {args.json}")
    else:
        print("\nNo --json: preview needs the plan file.")
    return 0


def pairs(items: list[str], what: str, values: tuple = ()) -> dict:
    out = {}
    for item in items or []:
        key, sep, value = item.partition("=")
        if not sep or (values and value not in values):
            raise Fail(f"{what} takes <id>=<value>" + (f" with one of {', '.join(values)}" if values else "")
                       + f": got '{item}'.")
        out[key.strip()] = value.strip()
    return out


def bare_tags(changes: list[dict], snap: dict) -> list[tuple[str, int]]:
    """The topic:: tags whose every live card this run soft-deletes: (tag, notes retired)."""
    going = {c["nid"] for c in changes if c["decision"] == "obsolete"}
    tags = Counter(t for c in changes if c["decision"] == "obsolete" for t in c["tags"] if t.startswith("topic::"))
    live = Counter()
    for nid, note in snap["notes"].items():
        if nid not in going and not candidate_tags(note["tags"]):
            live.update(t for t in note["tags"] if t in tags)
    return sorted((t, n) for t, n in tags.items() if not live[t])


def cmd_preview(args) -> int:
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    sets = pairs(args.set, "--set", DECISIONS)
    notes = {int(k): v for k, v in pairs(args.note, "--note", DECISIONS).items()}
    reasons = pairs(args.reason, "--reason")
    decisions = decide(plan, sets, args.rest, args.anchors, notes)
    snap = read_state(sorted(existing(list(decisions))), args.profile)
    changes, skipped = build_changes(decisions, snap)
    by_nid = {c["nid"]: c for c in changes}
    token = retire_token(changes, skipped)
    print(f"Preview of {plan['query']}")
    print(f"\n{'ID':<5}{'Decision':<10}{'Notes':>6}{'Tag':>6}{'Red':>6}{'Suspend':>9}{'Left':>6}  Group")
    groups = []
    for g in plan["groups"]:
        apart = set(g["anchors"]) | set(notes)
        plain = [n for n in g["notes"] if n not in apart]
        decision = sets.get(g["id"], args.rest)
        mine = [by_nid[n] for n in plain if n in by_nid]
        work = retire_work(mine)
        print(f"{g['id']:<5}{decision:<10}{len(plain):>6}{sum(len(ids) for _, _, ids in work['tags']):>6}"
              f"{len(work['flags'].get(RED, [])):>6}{len(work['suspend']):>9}"
              f"{len(plain) - len(mine) if decision != 'keep' else 0:>6}  {g['label']}")
        groups.append({"id": g["id"], "label": g["label"], "decision": decision, "notes": len(plain),
                       "reason": reasons.get(g["id"])})
    print("Tag: notes that get the tag. Red, Suspend: cards. Left: notes of the group that are skipped (below).")
    anchors = [(n, decisions[n]) for g in plan["groups"] for n in g["anchors"]]
    if anchors:
        print(f"\nAnchors, decided apart ({len(anchors)}). `anchor` stays on the note whatever the decision:")
        for nid, decision in anchors[:args.limit or None]:
            print(f"  {nid}  {decision:<9} {clip(plan['notes'][str(nid)]['front'], 70)}")
    if others := [(n, d) for n, d in sorted(notes.items()) if not is_anchor(plan["notes"][str(n)]["tags"])]:
        print(f"\nNotes decided one by one ({len(others)}):")
        for nid, decision in others[:args.limit or None]:
            print(f"  {nid}  {decision:<9} {clip(plan['notes'][str(nid)]['front'], 70)}")
    if skipped:
        why = Counter(re.sub(r" \(.*\)$", "", s["why"]) for s in skipped)
        print("\nLeft alone: " + "; ".join(f"{n} {w}" for w, n in why.most_common())
              + ": " + ", ".join(str(s["nid"]) for s in skipped[:10]) + (" …" if len(skipped) > 10 else ""))
    work = retire_work(changes)
    cards = [k for c in changes if c["decision"] == "obsolete" for k in c["cards"]]
    own = Counter(FLAGS[k["flag"]] for k in cards if k["flag"] not in (0, RED))
    print(f"\nIn all: {len(changes)} notes change. Tags added: "
          + (", ".join(f"{len(ids)} × {tag}" for _, tag, ids in work["tags"]) or "none"))
    if cards:
        print(f"Cards: {len(work['flags'].get(RED, []))} flagged red, {len(work['suspend'])} suspended, "
              f"{sum(1 for k in cards if suspended(k))} already suspended (recorded, so an undo leaves them so)")
        if own:
            print("Flags the red flag replaces (recorded, so an undo puts them back): "
                  + ", ".join(f"{n} {name}" for name, n in own.items()))
        if moved := sum(1 for k in cards if k["filtered"]):
            print(f"Cards in a filtered deck now: {moved}. Suspended there, they stay in that deck.")
    if bare := bare_tags(changes, snap):
        print(f"\nTags left with no live card ({len(bare)}); they stay in topic/, for /bim-topic to look at:")
        for tag, n in bare[:args.limit or None]:
            print(f"  {tag}  ({n} retired)")
    out = {"query": plan["query"], "by": plan["by"], "depth": plan["depth"], "token": token, "groups": groups,
           "anchors": args.anchors, "decisions": {str(n): d for n, d in decisions.items()},
           "group_of": {str(n): g["id"] for g in plan["groups"] for n in g["notes"]}, "bare_tags": bare}
    args.out.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.list:
        rows = ["| Note ID | Group | Decision | Tag added | Cards: flag, suspension now | Front |",
                "|---|---|---|---|---|---|"]
        for c in changes:
            state = "; ".join(f"{FLAGS[k['flag']]}, {'suspended' if suspended(k) else 'active'}" for k in c["cards"])
            rows.append(f"| {c['nid']} | {out['group_of'][str(c['nid'])]}{' (anchor)' if c['anchor'] else ''} | "
                        f"{c['decision']} | {c['tag'] if c['add'] else '—'} | {state} | "
                        f"{clip(plan['notes'][str(c['nid'])]['front'], 70).replace('|', '/')} |")
        args.list.write_text("\n".join(rows) + "\n", encoding="utf-8")
        print(f"\nEvery note that changes: {args.list}")
    print(f"\nToken: {token}  ·  preview file: {args.out}\nNothing is written yet. After the approval: "
          f"python3 {SCRIPT} record --preview {args.out}")
    return 0


def cmd_record(args) -> int:
    pre = json.loads(args.preview.read_text(encoding="utf-8"))
    decisions = {int(n): d for n, d in pre["decisions"].items()}
    snap = read_state(sorted(existing(list(decisions))), args.profile)
    changes, skipped = build_changes(decisions, snap)
    if retire_token(changes, skipped) != pre["token"]:
        raise Fail("The notes changed since the preview (a tag, a flag, or a suspension): the approval was for "
                   "another state. Run preview again and show it again. Nothing was recorded.")
    if not changes:
        print("Nothing changes in Anki (every group is kept, or its notes are left alone): no record written.")
        return 0
    now = datetime.now()
    run = now.strftime("%Y%m%d-%H%M%S")
    while (LOG_DIR / f"{run}.json").exists():  # never overwrite a record
        run += "x"
    work = retire_work(changes)
    calls = make_calls(work)
    run_nids = {c["nid"] for c in changes}
    expect_cards = {}
    for c in changes:
        for k in c["cards"]:
            parked = c["decision"] == "obsolete"
            expect_cards[str(k["cid"])] = {"flag": RED if parked else k["flag"],
                                           "suspended": True if parked else suspended(k)}
    record = {
        "run": run, "created": now.isoformat(timespec="seconds"), "query": pre["query"], "by": pre["by"],
        "groups": pre["groups"], "anchors": pre["anchors"], "skipped": skipped,
        "notes": [{"nid": c["nid"], "group": pre["group_of"].get(str(c["nid"])), "decision": c["decision"],
                   "anchor": c["anchor"], "tag": c["tag"], "add": c["add"], "tags": c["tags"],
                   "cards": c["cards"]} for c in changes],
        "pending": {"phase": "retire", "created": now.isoformat(timespec="seconds"),
                    "notes": {str(c["nid"]): {"has": sorted(set(c["tags"]) | {c["tag"]}), "lacks": []}
                              for c in changes},
                    "cards": expect_cards, "calls": calls, "outside": outside(snap, run_nids)},
    }
    path = LOG_DIR / f"{run}.json"
    save_record(path, record)
    print(f"Record: {path.relative_to(REPO)} ({len(changes)} notes, {len(expect_cards)} cards, as they are now).")
    print_calls(run, calls)
    return 0


def check_pending(record: dict, snap: dict) -> list[str]:
    pending = record["pending"]
    problems = []
    for nid, want in pending["notes"].items():
        note = snap["notes"].get(int(nid))
        if note is None:
            problems.append(f"note {nid}: no longer in the collection")
            continue
        if missing := [t for t in want["has"] if not has_tag(note["tags"], t)]:
            problems.append(f"note {nid}: lacks {', '.join(missing)}")
        if extra := [t for t in want["lacks"] if has_tag(note["tags"], t)]:
            problems.append(f"note {nid}: still carries {', '.join(extra)}")
    cards = {str(c["cid"]): c for cs in snap["cards"].values() for c in cs}
    for cid, want in pending["cards"].items():
        card = cards.get(cid)
        if card is None:
            problems.append(f"card {cid}: no longer in the collection")
            continue
        if card["flag"] != want["flag"]:
            problems.append(f"card {cid}: flag is {FLAGS[card['flag']]}, expected {FLAGS[want['flag']]}")
        if suspended(card) != want["suspended"]:
            problems.append(f"card {cid}: {'suspended' if suspended(card) else 'not suspended'}, expected "
                            f"{'suspended' if want['suspended'] else 'not suspended'}")
    return problems


def cmd_verify(args) -> int:
    path, record = load_record(args.run)
    pending = record.get("pending")
    if not pending:
        print(f"{record['run']}: {status(record)}. Nothing is waiting to be verified.")
        return 0
    run_nids = {int(n) for n in pending["notes"]}
    snap = read_state(sorted(existing(sorted(run_nids))), args.profile)
    problems = check_pending(record, snap)
    stray = outside_diff(pending["outside"], snap, run_nids)
    what = "the retirement" if pending["phase"] == "retire" else "the undo"
    if problems:
        print(f"{record['run']}: {what} is NOT as recorded: {len(problems)} difference(s).")
        for line in problems[:args.limit or None]:
            print(f"  {line}")
        if len(problems) > (args.limit or len(problems)):
            print(f"  … {len(problems) - args.limit} more (--limit 0)")
    if stray:
        print(f"{record['run']}: something OUTSIDE the run changed since it was recorded (your own change in "
              "Anki, or a mistyped ID in a call):")
        for line in stray:
            print(f"  {line}")
        if not args.accept_outside:
            print("If these are your own changes, run verify again with --accept-outside.")
    if problems or (stray and not args.accept_outside):
        print("The record keeps its pending state. Don't retry on your own: report this.")
        return 1
    now = datetime.now().isoformat(timespec="seconds")
    if pending["phase"] == "retire":
        record["applied"] = now
    else:
        for note in record["notes"]:
            if str(note["nid"]) in pending["notes"] or note["nid"] in pending.get("gone", []):
                note["undone"] = now
    del record["pending"]
    save_record(path, record)
    print(f"{record['run']}: {what} is as recorded: {len(pending['notes'])} notes and {len(pending['cards'])} "
          f"cards checked, and nothing outside the run changed. Status: {status(record)}.")
    return 0


def cmd_runs(args) -> int:
    files = sorted(LOG_DIR.glob("*.json"), reverse=True)
    if not files:
        print(f"No record in {LOG_DIR.relative_to(REPO)}/: nothing has been retired through this skill.")
        return 0
    print(f"{'Run':<19}{'Notes':>6}  {'Status':<32} Scope and decisions")
    for path in files[:args.limit or None]:
        r = json.loads(path.read_text(encoding="utf-8"))
        made = Counter(n["decision"] for n in r["notes"])
        print(f"{r['run']:<19}{len(r['notes']):>6}  {status(r):<32} {clip(r['query'], 60)}  ·  "
              + ", ".join(f"{d} {n}" for d, n in made.items()))
    return 0


def undo_plan(record: dict, snap: dict, groups: set[str], only: set[int]) -> dict:
    """What bringing the run back changes now, note by note: only what the run did, where it still stands."""
    acts, left, gone = [], [], []
    for note in record["notes"]:
        nid = note["nid"]
        if note.get("undone") or (groups and note["group"] not in groups) or (only and nid not in only):
            continue
        cur = snap["notes"].get(nid)
        if cur is None:
            gone.append(nid)
            continue
        act = {"nid": nid, "tag": note["tag"], "remove": note["add"] and has_tag(cur["tags"], note["tag"]),
               "flags": {}, "unsuspend": [], "cards": {}}
        if note["add"] and not act["remove"]:
            left.append(f"note {nid}: {note['tag']} is already gone")
        if not note["add"]:
            left.append(f"note {nid}: carried {note['tag']} before the run, so it keeps it")
        now = {c["cid"]: c for c in snap["cards"].get(nid, [])}
        for before in note["cards"]:
            cid, card = before["cid"], now.get(before["cid"])
            if card is None:
                left.append(f"card {cid}: no longer in the collection")
                continue
            flag, parked = card["flag"], suspended(card)
            if note["decision"] == "obsolete":
                if before["flag"] != RED and card["flag"] == RED:
                    flag = act["flags"][cid] = before["flag"]
                elif card["flag"] not in (RED, before["flag"]):
                    left.append(f"card {cid}: its flag is {FLAGS[card['flag']]} now, set since the run: left")
                if not suspended(before) and parked:
                    act["unsuspend"].append(cid)
                    parked = False
                elif suspended(before) and parked:
                    left.append(f"card {cid}: was suspended before the run, stays suspended")
                elif suspended(before):
                    left.append(f"card {cid}: was suspended before the run, is active now: left")
            act["cards"][str(cid)] = {"flag": flag, "suspended": parked}
        acts.append(act)
    return {"acts": acts, "left": left, "gone": gone}


def undo_work(acts: list[dict]) -> dict:
    remove, flags, back = defaultdict(list), defaultdict(list), []
    for act in acts:
        if act["remove"]:
            remove[act["tag"]].append(act["nid"])
        for cid, flag in act["flags"].items():
            flags[flag].append(int(cid))
        back += act["unsuspend"]
    return {"tags": [("remove", tag, ids) for tag, ids in sorted(remove.items())], "flags": dict(flags),
            "suspend": [], "unsuspend": back}


def cmd_undo(args) -> int:
    path, record = load_record(args.run)
    pending = record.get("pending")
    todo = [n["nid"] for n in record["notes"] if not n.get("undone")]
    if not todo:
        print(f"{record['run']}: {status(record)}. Nothing is left to bring back.")
        return 0
    snap = read_state(sorted(existing(todo)), args.profile)
    plan = undo_plan(record, snap, set(args.group or []), set(args.note or []))
    work = undo_work(plan["acts"])
    token = token_of([[(a["nid"], a["remove"], sorted(a["flags"].items()), a["unsuspend"]) for a in plan["acts"]],
                      plan["gone"]])
    if not plan["acts"] and not plan["gone"]:
        raise Fail("No note of the run matches --group / --note, or all of them are already brought back.")
    print(f"Undo of {record['run']} ({clip(record['query'], 70)}), recorded {record['created']}: {status(record)}")
    if pending:
        print(("The retirement" if pending["phase"] == "retire" else "An earlier undo") + " was recorded and never "
              "verified: this works from what is in Anki now, whatever was applied, and replaces its pending calls.")
    flags = ", ".join(f"{len(ids)} to {FLAGS[f]}" for f, ids in sorted(work["flags"].items())) or "none"
    print(f"{len(plan['acts'])} notes: "
          + (", ".join(f"{len(ids)} lose {tag}" for _, tag, ids in work["tags"]) or "no tag to remove")
          + f"  ·  red flags changed: {flags}  ·  cards unsuspended: {len(work['unsuspend'])}")
    kept = sum(1 for a in plan["acts"] for c in a["cards"].values() if c["suspended"])
    print(f"Cards that stay suspended, as they were before the run: {kept}")
    if plan["gone"]:
        print(f"Deleted since the run ({len(plan['gone'])}): " + ", ".join(map(str, plan["gone"][:10])))
    if plan["left"]:
        print(f"Left as it is ({len(plan['left'])}):")
        for line in plan["left"][:args.limit or None]:
            print(f"  {line}")
        if len(plan["left"]) > (args.limit or len(plan["left"])):
            print(f"  … {len(plan['left']) - args.limit} more (--limit 0)")
    if not args.token:
        print(f"\nToken: {token}\nNothing is written yet. After the approval: python3 {SCRIPT} undo "
              f"{record['run']} --token {token}" + "".join(f" --group {g}" for g in args.group or [])
              + "".join(f" --note {n}" for n in args.note or []))
        return 0
    if args.token != token:
        raise Fail("The notes changed since the undo was previewed: the approval was for another state. Run "
                   "undo again without --token and show it again. Nothing was recorded.")
    calls = make_calls(work)
    record["pending"] = {
        "phase": "undo", "created": datetime.now().isoformat(timespec="seconds"),
        "notes": {str(a["nid"]): {"has": [], "lacks": [a["tag"]] if a["remove"] else []} for a in plan["acts"]},
        "cards": {cid: want for a in plan["acts"] for cid, want in a["cards"].items()},
        "gone": plan["gone"], "calls": calls, "outside": outside(snap, {a["nid"] for a in plan["acts"]}),
    }
    save_record(path, record)
    print(f"\nUndo recorded in {path.relative_to(REPO)}.")
    print_calls(record["run"], calls)
    return 0


def cmd_calls(args) -> int:
    _, record = load_record(args.run)
    pending = record.get("pending")
    if not pending:
        print(f"{record['run']}: {status(record)}. No call is pending.")
        return 0
    print_calls(record["run"], pending["calls"], args.first, args.last)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", help="Anki profile name (default: the only profile with a collection)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("plan", help="find the notes and group them (read-only)")
    p.add_argument("--query", required=True, help="Anki search, e.g. 'tag:topic::spring' or 'tag:source::book::x::y'")
    p.add_argument("--by", choices=("topic", "source", "both"), default="topic",
                   help="what a group is: a topic area, a source, or both (default: topic)")
    p.add_argument("--depth", type=int, default=1, help="topic levels below the root in a group (default: 1)")
    p.add_argument("--json", type=Path, help="write the plan here; preview reads it")
    p.add_argument("--limit", type=int, default=LIMIT, help=f"groups shown, 0 for all (default: {LIMIT})")
    p.set_defaults(func=cmd_plan)

    p = sub.add_parser("preview", help="the exact change for a set of decisions, and its token (read-only)")
    p.add_argument("--plan", type=Path, required=True)
    p.add_argument("--set", action="append", metavar="G=DECISION", help="a group's decision; repeat")
    p.add_argument("--rest", choices=DECISIONS, help="the decision for every group --set doesn't name")
    p.add_argument("--anchors", choices=DECISIONS, default="keep", help="the decision for anchor notes (default: keep)")
    p.add_argument("--note", action="append", metavar="NID=DECISION", help="one note's own decision; repeat")
    p.add_argument("--reason", action="append", metavar="G=TEXT", help="why, kept in the record; repeat")
    p.add_argument("--out", type=Path, required=True, help="write the preview here; record reads it")
    p.add_argument("--list", type=Path, help="also write every note that changes to this Markdown file")
    p.add_argument("--limit", type=int, default=LIMIT, help=f"rows per list, 0 for all (default: {LIMIT})")
    p.set_defaults(func=cmd_preview)

    p = sub.add_parser("record", help="write the record of an approved preview and print the calls")
    p.add_argument("--preview", type=Path, required=True)
    p.set_defaults(func=cmd_record)

    p = sub.add_parser("verify", help="check Anki against a run's pending retirement or undo")
    p.add_argument("run")
    p.add_argument("--accept-outside", action="store_true", help="changes outside the run are the user's own")
    p.add_argument("--limit", type=int, default=LIMIT)
    p.set_defaults(func=cmd_verify)

    p = sub.add_parser("runs", help="list the records")
    p.add_argument("--limit", type=int, default=LIMIT)
    p.set_defaults(func=cmd_runs)

    p = sub.add_parser("undo", help="bring a run back: a preview, or with --token the record and the calls")
    p.add_argument("run")
    p.add_argument("--group", action="append", help="only this group of the run; repeat")
    p.add_argument("--note", action="append", type=int, help="only this note; repeat")
    p.add_argument("--token", help="the token the preview printed")
    p.add_argument("--limit", type=int, default=LIMIT)
    p.set_defaults(func=cmd_undo)

    p = sub.add_parser("calls", help="print a run's pending calls again, or a slice of them")
    p.add_argument("run")
    p.add_argument("--from", dest="first", type=int, default=1)
    p.add_argument("--to", dest="last", type=int)
    p.set_defaults(func=cmd_calls)

    args = ap.parse_args()
    if getattr(args, "limit", 0) < 0 or getattr(args, "depth", 0) < 0:
        ap.error("--limit and --depth must be 0 or more")
    try:
        return args.func(args)
    except Fail as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, ConnectionError, TimeoutError) as exc:
        print(f"Can't reach Anki ({exc}). {unreachable('retire cards')}", file=sys.stderr)
        return 2
    except RuntimeError as exc:  # the add-on refused a call: a search it can't parse
        print(f"Anki reported an error: {exc}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as exc:  # a plan, preview, or record file that is missing or unreadable
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
