#!/usr/bin/env python3
"""Deterministic health checks for the notes in the Anki collection.

Reads notes through the AnkiMCP add-on (read-only calls: find_notes, notes_info)
and checks them against the rules in docs/ANKI_SYSTEM.md and the card rules in
.claude/skills/bim-flashcards/references/card-rules.md. Changes nothing.

Usage (from the repo root, Anki running):
    python3 .claude/skills/bim-health/scripts/anki_health.py                      # deck:default, summary
    python3 .claude/skills/bim-health/scripts/anki_health.py -v                   # every finding
    python3 .claude/skills/bim-health/scripts/anki_health.py --query 'tag:topic::git*'
    python3 .claude/skills/bim-health/scripts/anki_health.py --json out.json      # findings as JSON too

Exit code 0 when the run finishes (findings never fail it), 2 when Anki can't be reached.
Standard library only.
"""

from __future__ import annotations

import argparse
import difflib
import html
import json
import re
import sys
import urllib.request
from collections import defaultdict
from itertools import combinations
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.dont_write_bytecode = True  # no __pycache__ in scripts/
sys.path.insert(0, str(REPO / "scripts"))
import lint_taxonomy  # noqa: E402  (reuses the taxonomy parser, so "defined tag" means the same thing)

ANKI_MCP_URL = "http://127.0.0.1:3141/"
SYSTEM_DOC = REPO / "docs" / "ANKI_SYSTEM.md"
NOTE_TYPE = "xbasic"
BLOOMS = {"bloom::remember", "bloom::understand", "bloom::apply", "bloom::analyze", "bloom::evaluate"}
PRE_MAX = 35            # card-rules.md: lines inside <pre> stay at 35 characters or fewer
ANSWER_WORDS = 15       # card-rules.md says under 10 words; 15 leaves room before flagging
QUESTION_WORDS = 25     # card-rules.md: a soft cap of about 25 words on the front, a <pre> block not counted
NEAR_DUP = 0.8          # Jaccard similarity of word sets that counts as similar
STALE_DAYS = 90         # a meta:: tag on a note not edited for this long is deferred maintenance

# name -> (severity, description). Severity: error = breaks a system rule, warn = breaks a card rule,
# info = a candidate for a closer look.
CHECKS = {
    "missing-topic":       ("error", "no topic:: tag"),
    "too-many-topics":     ("error", "more than 3 topic:: tags"),
    "topic-undefined":     ("error", "topic:: tag that no file in topic/ defines"),
    "missing-source":      ("error", "no source:: tag"),
    "bloom-count":         ("error", "not exactly one bloom:: tag"),
    "bloom-unknown":       ("error", "bloom:: tag outside the five levels"),
    "priority-tag":        ("error", "cram:: or other priority tag (cards carry no priority)"),
    "meta-unknown":        ("error", "meta:: tag that docs/ANKI_SYSTEM.md doesn't define (typo or invented)"),
    "meta-legacy":         ("info",  "legacy meta:: tag (no new card gets these)"),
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
    "similar":             ("info",  f"≥{int(NEAR_DUP * 100)}% of words shared with a note on the same topic: duplicate or look-alike"),
    "long-question":       ("info",  f"question over {QUESTION_WORDS} words outside <pre>"),
    "long-answer":         ("info",  f"answer over {ANSWER_WORDS} words outside code"),
    "leech":               ("info",  "Anki tagged it leech"),
    "stale-meta":          ("info",  f"meta:: tag on a note not edited for {STALE_DAYS}+ days"),
}

TAG_RE = re.compile(r"<[^>]+>")
PRE_RE = re.compile(r"<pre\b[^>]*>(.*?)</pre>", re.S | re.I)
CODE_RE = re.compile(r"<code\b[^>]*>.*?</code>", re.S | re.I)
BR_RE = re.compile(r"<br\s*/?>|</div>|</p>", re.I)
HINT_RE = re.compile(r"\[[^\]]*\]")
WORD_RE = re.compile(r"[a-z0-9_]+")
META_DOC_RE = re.compile(r"`(meta::[a-z-]+(?:::[a-z-]+)*)`")


# --- AnkiMCP ---------------------------------------------------------------------------------------

def call(name: str, arguments: dict):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": name, "arguments": arguments}}).encode()
    req = urllib.request.Request(ANKI_MCP_URL, data=body, headers={
        "Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        raw = resp.read().decode("utf-8")
    payloads = [line[5:].strip() for line in raw.splitlines() if line.startswith("data:")] or [raw]
    msg = json.loads(payloads[-1])
    if "error" in msg:
        raise RuntimeError(f"{name}: {msg['error']}")
    result = msg["result"]
    if result.get("isError"):
        raise RuntimeError(f"{name}: {result['content'][0]['text']}")
    return result.get("structuredContent") or json.loads(result["content"][0]["text"])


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


def meta_tags() -> tuple[set[str], set[str]]:
    """(current, legacy) meta:: tags from the meta:: section of docs/ANKI_SYSTEM.md."""
    text = SYSTEM_DOC.read_text(encoding="utf-8")
    section = text.split("## `meta::` Tag Taxonomy", 1)[1].split("\n---", 1)[0]
    before, _, legacy = section.partition("### Legacy")
    return set(META_DOC_RE.findall(before)), set(META_DOC_RE.findall(legacy))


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


def words(*parts: str) -> set[str]:
    return set(WORD_RE.findall(" ".join(plain(p) for p in parts).lower()))


# --- checks -------------------------------------------------------------------------------------------

def check_note(note: dict, topics: set[str], meta_now: set[str], meta_old: set[str]) -> list[tuple[str, str]]:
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
    if not any(t.startswith("source::") for t in tags):
        found.append(("missing-source", ""))
    bloom = [t for t in tags if t.startswith("bloom::")]
    if len(bloom) != 1:
        found.append(("bloom-count", ", ".join(bloom) or "none"))
    for t in bloom:
        if t not in BLOOMS:
            found.append(("bloom-unknown", t))
    for t in tags:
        if t.startswith("cram::") or t.lower().startswith(("priority::", "tier::")):
            found.append(("priority-tag", t))

    meta = [t for t in tags if t.startswith("meta::")]
    for t in meta:
        if t in meta_old:
            found.append(("meta-legacy", t))
        elif t not in meta_now:
            close = difflib.get_close_matches(t, sorted(meta_now | meta_old), n=1, cutoff=0.6)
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


def duplicates(notes: list[dict]) -> list[tuple[str, int, str]]:
    found: list[tuple[str, int, str]] = []
    by_front: dict[str, list[int]] = defaultdict(list)
    for note in notes:
        key = " ".join(plain(front_back(note)[0]).split())  # case kept: -d and -D differ
        if key:
            by_front[key].append(note["noteId"])
    exact = set()
    for ids in by_front.values():
        for a, b in combinations(ids, 2):
            exact.add(frozenset((a, b)))
            found.append(("duplicate-exact", a, f"same question as {b}"))
            found.append(("duplicate-exact", b, f"same question as {a}"))

    vocab = {n["noteId"]: words(*front_back(n)) for n in notes}
    by_topic: dict[str, list[int]] = defaultdict(list)
    for note in notes:
        for t in note["tags"]:
            if t.startswith("topic::"):
                by_topic[t].append(note["noteId"])
    seen = set()
    for ids in by_topic.values():
        for a, b in combinations(ids, 2):
            pair = frozenset((a, b))
            if pair in seen or pair in exact:
                continue
            seen.add(pair)
            wa, wb = vocab[a], vocab[b]
            if min(len(wa), len(wb)) < 4:
                continue
            j = len(wa & wb) / len(wa | wb)
            if j >= NEAR_DUP:
                found.append(("similar", a, f"{j:.0%} like {b}"))
                found.append(("similar", b, f"{j:.0%} like {a}"))
    return found


def run(query: str) -> dict:
    topics = defined_topic_tags()
    meta_now, meta_old = meta_tags()
    ids = find_all(query)
    notes = notes_info(ids)
    by_id = {n["noteId"]: n for n in notes}

    findings: dict[str, list[dict]] = {name: [] for name in CHECKS}

    def add(check: str, note_id: int, detail: str) -> None:
        note = by_id.get(note_id)
        front = snippet(front_back(note)[0]) if note else ""
        findings[check].append({"noteId": note_id, "front": front, "detail": detail})

    for note in notes:
        for check, detail in check_note(note, topics, meta_now, meta_old):
            add(check, note["noteId"], detail)
    for check, note_id, detail in duplicates(notes):
        add(check, note_id, detail)

    scoped = f"({query})"
    for check, q in (
        ("delete-not-parked", f"{scoped} tag:meta::delete-candidate::* (-flag:1 OR -is:suspended)"),
        ("delete-anchor", f"{scoped} tag:anchor tag:meta::delete-candidate::*"),
        ("leech", f"{scoped} tag:leech"),
        ("stale-meta", f"{scoped} tag:meta::* -tag:meta::delete-candidate::* -edited:{STALE_DAYS}"),
    ):
        for note_id in find_all(q):
            add(check, note_id, "")

    return {
        "query": query,
        "notes": len(notes),
        "checks": {name: {"severity": CHECKS[name][0], "description": CHECKS[name][1], "notes": hits}
                   for name, hits in findings.items() if hits},
    }


def print_report(report: dict, verbose: bool, limit: int = 5) -> None:
    print(f"{report['notes']} notes in: {report['query']}")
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


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--query", default="deck:default", help="Anki search for the notes to check (default: deck:default)")
    ap.add_argument("--json", type=Path, help="also write every finding to this JSON file")
    ap.add_argument("-v", "--verbose", action="store_true", help="print every finding")
    args = ap.parse_args()
    try:
        report = run(args.query)
    except OSError as exc:
        print(f"Can't reach Anki at {ANKI_MCP_URL} ({exc}). Start Anki (see docs/ANKI_MCP.md).", file=sys.stderr)
        return 2
    print_report(report, args.verbose)
    if args.json:
        args.json.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"\nJSON: {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
