#!/usr/bin/env python3
"""Lint the tag taxonomy files in topic/ against the structure in
.claude/skills/bim-topic/references/template.md.

Usage:
    python3 scripts/lint_taxonomy.py                 # every file in topic/, summary table
    python3 scripts/lint_taxonomy.py topic/git.md    # one or more files, full findings
    python3 scripts/lint_taxonomy.py -v              # every file, full findings
    python3 scripts/lint_taxonomy.py --anki          # also check the tags your Anki cards use (Anki running)
    python3 scripts/lint_taxonomy.py --anki-tags tags.txt   # same, from a file with one tag per line

Exit code 1 when any checked file has an error. Warnings never fail the run.
Standard library only.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from anki_mcp import call, unreachable

REPO = Path(__file__).resolve().parent.parent
TOPIC_DIR = REPO / "topic"

HEADER_FIELDS = ("Root", "Scope", "Version", "Depth rule", "Related files")  # in this order
REQUIRED_FIELDS = ("Root", "Scope", "Depth rule", "Related files")
GUIDANCE = "Bloom's Guidance"
TAG_RE = re.compile(r"^(topic::[^\s#`]+)")
H2_RE = re.compile(r"^## (.+?)\s*$")
H3_RE = re.compile(r"^### (.+?)\s*$")


@dataclass
class Report:
    path: Path
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    root: str | None = None
    tags: set[str] = field(default_factory=set)  # full tags, e.g. topic::git::local::stash

    def err(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def anchor(heading: str) -> str:
    """GitHub-style heading anchor."""
    a = heading.strip().lower()
    a = re.sub(r"[^\w\- ]", "", a)
    return a.replace(" ", "-")


def split_sections(lines: list[str]) -> tuple[list[str], list[tuple[str, int, list[str]]]]:
    """Return (header lines before the first ##, [(h2 title, line no, body lines)])."""
    header: list[str] = []
    sections: list[tuple[str, int, list[str]]] = []
    in_fence = False
    for no, line in enumerate(lines, 1):
        if line.startswith("```"):
            in_fence = not in_fence
        m = None if in_fence else H2_RE.match(line)
        if m:
            sections.append((m.group(1), no, []))
        elif sections:
            sections[-1][2].append(line)
        else:
            header.append(line)
    return header, sections


def fenced_tag_lines(body: list[str]) -> list[tuple[str, str]]:
    """Return (tag, its # comment, or "" when it has none) for every tag line inside a code block."""
    tags, in_fence = [], False
    for line in body:
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            m = TAG_RE.match(line.strip())
            if m and "*" not in m.group(1):
                rest = line.strip()[m.end():].strip()
                tags.append((m.group(1), rest.lstrip("#").strip() if rest.startswith("#") else ""))
    return tags


def knowledge_areas(sections: list[tuple[str, int, list[str]]]) -> list[tuple[str, list[str]]]:
    """(title, body lines) of every ## section that holds tags: all but the Table of Contents and the guidance."""
    return [(title, body) for title, _, body in sections if title not in ("Table of Contents", GUIDANCE)]


def defines(tags: set[str], tag: str) -> bool:
    """Whether a file's tags define a card's tag: as a tag of its own, or as a parent of one."""
    return any(t == tag or t.startswith(tag + "::") for t in tags)


def fence_languages(lines: list[str]) -> list[tuple[int, str]]:
    """Return (line no, info string) for every code block opened with a language."""
    found, in_fence = [], False
    for no, line in enumerate(lines, 1):
        if line.startswith("```"):
            info = line.strip("`").strip()
            if not in_fence and info:
                found.append((no, info))
            in_fence = not in_fence
    return found


def table_rows(body: list[str]) -> list[list[str]]:
    rows = []
    for line in body:
        s = line.strip()
        if s.startswith("|") and not re.match(r"^\|[\s\-:|]+\|$", s):
            rows.append([c.strip() for c in s.strip("|").split("|")])
    return rows


def code_spans(cell: str) -> list[str]:
    return re.findall(r"`([^`]+)`", cell)


def lint_file(path: Path) -> Report:
    rep = Report(path)
    lines = path.read_text(encoding="utf-8").splitlines()
    header, sections = split_sections(lines)
    titles = [t for t, _, _ in sections]

    # --- H1 -------------------------------------------------------------
    if not lines or not re.match(r"^# .+ Tag Taxonomy\s*$", lines[0]):
        rep.err("line 1 must be '# <Topic> Tag Taxonomy'")

    # --- header fields --------------------------------------------------
    fields = re.findall(r"^\*\*([^*]+?):\*\*", "\n".join(header), re.M)
    for f in fields:
        if f not in HEADER_FIELDS:
            rep.err(f"non-standard header field **{f}:** (fold into Scope or Related files)")
    for required in REQUIRED_FIELDS:
        if required not in fields:
            rep.err(f"missing header field **{required}:**")
    known = [f for f in fields if f in HEADER_FIELDS]
    if known != [f for f in HEADER_FIELDS if f in known]:
        rep.err(f"header fields must appear once each, in the order {', '.join(HEADER_FIELDS)}; found {', '.join(known)}")
    m = re.search(r"^\*\*Root:\*\*\s*`topic::([a-z0-9\-]+)`", "\n".join(header), re.M)
    if m:
        rep.root = m.group(1)

    # related files exist
    in_related = False
    for line in header:
        if line.startswith("**Related files:**"):
            in_related = True
            continue
        if in_related and line.startswith("**"):
            in_related = False
        if in_related and line.strip() and not line.startswith(("- ", "  ")) and line.strip() not in ("None.", "---"):
            rep.err("Related files must be a list of `- ` entries, or `None.`")
        if in_related:
            for name in re.findall(r"`([\w.\-]+\.md)`", line):
                if not (TOPIC_DIR / name).exists():
                    rep.err(f"Related files names {name}, which is not in topic/")

    # --- section order --------------------------------------------------
    if not titles or titles[0] != "Table of Contents":
        rep.err("the first ## section must be 'Table of Contents'")
    if GUIDANCE not in titles:
        rep.err(f"missing '## {GUIDANCE}'")
    elif titles[-1] != GUIDANCE:
        rep.err(f"'## {GUIDANCE}' must be the last section, found {titles[titles.index(GUIDANCE) + 1 :]} after it")
    for t in titles:
        if re.search(r"(Certification|Exam).*(Map|Mapping)", t):
            rep.err(f"'## {t}': exam and purpose material doesn't belong in a taxonomy; bim-cram works it out per cram")

    # --- table of contents ---------------------------------------------
    if titles and titles[0] == "Table of Contents":
        toc = re.findall(r"\]\(#([^)]+)\)", "\n".join(sections[0][2]))
        expected = [anchor(t) for t in titles[1:]]
        if toc != expected:
            missing = [a for a in expected if a not in toc]
            extra = [a for a in toc if a not in expected]
            rep.err(f"Table of Contents does not match the ## headings (missing {missing}, extra {extra})")

    # --- tags -----------------------------------------------------------
    for no, info in fence_languages(lines):
        rep.err(f"line {no}: code block opened with '{info}'; tag lists use plain fenced blocks (no language)")
    tag_lines: list[tuple[str, str]] = []
    relevant_to = []
    for title, body in knowledge_areas(sections):
        if any(re.match(r"^\*?Relevant to:", line.strip()) for line in body):
            relevant_to.append(title)
        tag_lines += fenced_tag_lines(body)
    if relevant_to:
        rep.err(f"{len(relevant_to)} section(s) carry 'Relevant to' exam notes; tag comments describe content only"
                f" (first: '{relevant_to[0]}')")
    all_tags = [t for t, _ in tag_lines]
    bare = [t for t, comment in tag_lines if not comment]
    if bare:
        rep.err(f"{len(bare)} tag line(s) without a '# comment' naming the content (first: {bare[0]})")
    for tag, n in Counter(all_tags).items():
        if n > 1:
            rep.err(f"duplicate tag {tag}")
    rep.tags = set(all_tags)
    if rep.root:
        prefix = f"topic::{rep.root}::"
        bad = sorted(t for t in rep.tags if not t.startswith(prefix))
        if bad:
            rep.err(f"{len(bad)} tag(s) outside the root, e.g. {bad[0]}")
    if not rep.tags:
        rep.err("no topic:: tags found in code blocks")

    # --- guidance: bloom only ------------------------------------------
    sec = {t: body for t, _, body in sections}
    if GUIDANCE in sec:
        h3 = [m.group(1) for line in sec[GUIDANCE] if (m := H3_RE.match(line))]
        if len(h3) != 1 or not h3[0].startswith("Bloom's"):
            rep.err(f"'## {GUIDANCE}' must hold exactly one '### Bloom's — …', found {h3}")
    return rep


def fetch_anki_tags() -> list[str]:
    """Read every tag in the collection through the AnkiMCP add-on (read-only tag_list call)."""
    return call("tag_list")["tags"]


def anki_checks(reports: list[Report], all_reports: list[Report], anki_tags: list[str]) -> list[str]:
    """Every topic:: tag on a card must exist in its root's file, as a tag or as a parent of one.

    Returns card tags whose root no file defines; they are reported once, as a warning."""
    by_root = {r.root: r for r in all_reports if r.root}
    unowned = []
    for tag in sorted(t for t in anki_tags if t.startswith("topic::")):
        root = tag.split("::")[1]
        owner = by_root.get(root)
        if owner is None:
            unowned.append(tag)
            continue
        if owner in reports and not defines(owner.tags, tag):
            owner.err(f"Anki cards use {tag}, which this file doesn't define; add it (never remove a tag cards use)")
    return unowned


def cross_checks(reports: list[Report], all_reports: list[Report]) -> None:
    roots = Counter(r.root for r in all_reports if r.root)
    for rep in reports:
        if rep.root and roots[rep.root] > 1:
            others = [r.path.name for r in all_reports if r.root == rep.root and r is not rep]
            rep.err(f"root topic::{rep.root} is also used by {', '.join(others)}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", type=Path)
    ap.add_argument("-v", "--verbose", action="store_true", help="print every finding for every file")
    ap.add_argument("--anki", action="store_true", help="check card tags from the running Anki (AnkiMCP add-on)")
    ap.add_argument("--anki-tags", type=Path, help="check card tags listed in this file, one per line")
    args = ap.parse_args()

    every = sorted(TOPIC_DIR.glob("*.md"))
    all_reports = [lint_file(p) for p in every]
    by_path = {r.path.resolve(): r for r in all_reports}
    if args.files:
        reports = []
        for f in args.files:
            p = f.resolve()
            reports.append(by_path.get(p) or lint_file(p))
    else:
        reports = all_reports
    cross_checks(reports, all_reports)
    unowned: list[str] = []
    if args.anki or args.anki_tags:
        if args.anki_tags:
            anki_tags = [t.strip() for t in args.anki_tags.read_text(encoding="utf-8").splitlines() if t.strip()]
        else:
            try:
                anki_tags = fetch_anki_tags()
            except OSError as exc:
                print(f"Can't reach Anki ({exc}). {unreachable('check card tags')} Or use --anki-tags.", file=sys.stderr)
                return 2
        unowned = anki_checks(reports, all_reports, anki_tags)

    detailed = args.verbose or bool(args.files)
    for rep in reports:
        if detailed:
            status = "ok" if not rep.errors else f"{len(rep.errors)} error(s)"
            print(f"{rep.path.name}: {status}, {len(rep.warnings)} warning(s), {len(rep.tags)} tags")
            for e in rep.errors:
                print(f"  ERROR  {e}")
            for w in rep.warnings:
                print(f"  warn   {w}")
    if not detailed:
        width = max(len(r.path.name) for r in reports)
        for rep in reports:
            if rep.errors or rep.warnings:
                print(f"{rep.path.name:<{width}}  {len(rep.errors):>3} errors  {len(rep.warnings):>3} warnings")
    if unowned:
        roots = sorted({t.split("::")[1] for t in unowned})
        print(f"\nwarn   {len(unowned)} card tag(s) under root(s) no file defines: {', '.join(roots)}")
    clean = sum(1 for r in reports if not r.errors)
    print(f"\n{clean}/{len(reports)} file(s) pass. Run with a file path or -v for details.")
    return 0 if clean == len(reports) else 1


if __name__ == "__main__":
    sys.exit(main())
