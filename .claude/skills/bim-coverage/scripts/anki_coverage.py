#!/usr/bin/env python3
"""Read-only coverage report for one taxonomy file in topic/: which parts of its topic:: map have cards, how
many, and at which bloom:: levels.

Two sources, both read-only:
- the taxonomy file, read with the linter's own parser (scripts/lint_taxonomy.py), so a tag, its comment, and
  "a tag the file defines" mean here what they mean there;
- the AnkiMCP add-on's cards_stats, for the tags and the state of every card in the deck.

What it reports:
- per area (a `##` section of the file): tags, tags with cards, empty, thin, and overloaded tags, cards, and the
  cards per bloom:: level;
- gaps, ranked: empty tags where the surrounding branch already has cards, tags below the bloom:: minimum (one card
  at understand and one at apply or above, from 5 cards up), thin tags, and last the areas with no cards at all;
- map upkeep: tags with too many cards of their own, cards that sit on a branch tag the file doesn't list,
  listed tags that differ only by letter case, and card tags the file doesn't define (with the number of cards;
  the verdict is lint_taxonomy.py --anki's).

Every card counts, suspended ones too: the fact has a card, so it is not a gap. The active count stands beside it.
Notes tagged meta::delete-candidate are left out: they are on their way out. Nothing here is a priority: the
order is by how much of the surrounding branch has cards, and it is stored nowhere.

Usage (from the repo root, Anki running):
    python3 .claude/skills/bim-coverage/scripts/anki_coverage.py k8s                    # a root, a file, or its name
    python3 .claude/skills/bim-coverage/scripts/anki_coverage.py k8s --area network     # one branch or one area
    python3 .claude/skills/bim-coverage/scripts/anki_coverage.py k8s --json out.json    # every row as JSON too
    python3 .claude/skills/bim-coverage/scripts/anki_coverage.py k8s --cards cards.json # cards from a file, no Anki

Exit code 0 when the run finishes, 1 when the topic or the area isn't found or Anki rejects the deck, 2 when
Anki can't be reached. Changes nothing in Anki and writes no file but --json's. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.dont_write_bytecode = True  # no __pycache__ in scripts/
sys.path.insert(0, str(REPO / "scripts"))
import lint_taxonomy as lt  # noqa: E402  (the taxonomy parser and the "defined tag" rule)
from anki_mcp import call, unreachable  # noqa: E402  (the shared AnkiMCP client)

HOME_DECK = "default"
LEVELS = ("remember", "understand", "apply", "analyze", "evaluate")
UPPER = ("apply", "analyze", "evaluate")
DELETE_PREFIX = "meta::delete-candidate"
THIN = 2             # a leaf with this many cards or fewer is thin
OVERLOADED = 10      # the depth rule: a tag with 10+ cards of its own can take a level below it
BLOOM_TAG_MIN = 5    # from this many cards a tag should have one at understand and one at apply or above
BLOOM_WIDE_MIN = 10  # an area needs this many cards before the same flags say anything
BLOOM_KINDS = ("remember only", "no apply or above", "no understand")  # the order of the Bloom gaps
LIMIT = 15           # rows per list in the text report of a whole topic; the JSON always holds every row


class Fail(Exception):
    """The topic or the area can't be resolved. The message is for the user."""


# --- the taxonomy -----------------------------------------------------------------------------------

def find_file(topic: str) -> Path:
    """The taxonomy file for a path, a file name (kubernetes), or a root (k8s, topic::k8s)."""
    if Path(topic).is_file():
        return Path(topic).resolve()
    name = topic.strip().lower().removesuffix(".md")
    if name.startswith("topic::"):
        name = name.split("::")[1]
    files = sorted(lt.TOPIC_DIR.glob("*.md"))
    roots = {p: lt.lint_file(p).root for p in files}
    hits = [p for p in files if roots[p] == name] or [p for p in files if p.stem.lower() == name]
    if len(hits) == 1:
        return hits[0]
    close = [f"{p.stem} (topic::{roots[p]})" for p in files
             if name and (name in p.stem.lower() or name in (roots[p] or ""))]
    hint = f" Close: {', '.join(close)}." if close else " No file covers it: /bim-topic creates one."
    raise Fail(f"No file in topic/ has the root or the name '{topic}'.{hint}")


def load(path: Path) -> dict:
    """The file as the report needs it: the root, the tags in file order (tag, comment, area), the guidance."""
    rep = lt.lint_file(path)
    if not rep.root:
        raise Fail(f"{path.name} has no **Root:** line: run python3 scripts/lint_taxonomy.py {path}")
    root_tag = f"topic::{rep.root}"
    _, sections = lt.split_sections(path.read_text(encoding="utf-8").splitlines())
    tags, seen = [], set()
    for area, body in lt.knowledge_areas(sections):
        for tag, comment in lt.fenced_tag_lines(body):
            if tag not in seen and tag.startswith(root_tag + "::"):
                seen.add(tag)
                tags.append({"tag": tag, "comment": comment, "area": area})
    heading, prose = "", []
    for title, _, body in sections:
        if title != lt.GUIDANCE:
            continue
        for line in body:
            if m := lt.H3_RE.match(line):
                heading = m.group(1)
            elif line.startswith("|"):
                break
            elif heading and line.strip() and line.strip() != "---":
                prose.append(line.strip())
    try:
        shown = str(path.relative_to(REPO))
    except ValueError:
        shown = str(path)
    return {"file": shown, "root_tag": root_tag, "tags": tags, "lint_errors": len(rep.errors),
            "guidance": {"heading": heading, "text": " ".join(prose)}}


def ancestors(tag: str):
    """The tags above a tag, nearest first, down to the root: topic::a::b::c → topic::a::b, topic::a."""
    parts = tag.split("::")
    for i in range(len(parts) - 1, 1, -1):
        yield "::".join(parts[:i])


def pick_area(tax: dict, text: str) -> tuple[set[str], str | None, str]:
    """(the listed tags in scope, the tag prefix or None, a label) for --area: a branch tag, or an area title."""
    want = text.strip().strip(":")
    prefix = want if want.startswith("topic::") else f"{tax['root_tag']}::{want}"
    under = {t["tag"] for t in tax["tags"] if t["tag"] == prefix or t["tag"].startswith(prefix + "::")}
    if under:
        return under, prefix, prefix
    titles = list(dict.fromkeys(t["area"] for t in tax["tags"]))
    hits = [title for title in titles if want.lower() in title.lower()]
    if not hits:
        raise Fail(f"No branch {prefix} and no area named like '{text}' in {tax['file']}. Areas: "
                   + "; ".join(titles))
    return {t["tag"] for t in tax["tags"] if t["area"] in hits}, None, " + ".join(hits)


# --- the cards --------------------------------------------------------------------------------------

def all_cards(deck: str) -> list[dict]:
    """Every card whose home is the deck: cid, nid, tags, type, queue, ivl."""
    cards, offset = [], 0
    while True:
        page = call("cards_stats", {"deck": deck, "limit": 1000, "offset": offset})
        cards += page["cards"]
        if not page.get("hasMore"):
            return cards
        offset += 1000


def blank() -> dict:
    return dict.fromkeys(("cards", "active", *LEVELS, "other"), 0)


def bloom_gap(c: dict, least: int) -> str | None:
    """What a counter misses of the bloom:: minimum, or None. Cards with no single bloom:: tag say nothing."""
    if c["cards"] - c["other"] < least:
        return None
    upper = any(c[level] for level in UPPER)
    if not upper:
        return "no apply or above" if c["understand"] else "remember only"
    return None if c["understand"] else "no understand"


def measure(tax: dict, cards: list[dict], area: str | None = None, thin: int = THIN,
            overloaded: int = OVERLOADED) -> dict:
    """The whole report as a dict, from a taxonomy and a list of cards. Reads nothing else."""
    root_tag = tax["root_tag"]
    listed = {t["tag"]: t for t in tax["tags"]}
    above = {a for t in listed for a in ancestors(t)}  # every tag with a listed tag below it
    leaves = set(listed) - above
    # Anki ignores letter case in tags, so two listed tags that differ only by case are one tag on a card:
    # a card that carries either spelling counts for both.
    fold: dict[str, list[str]] = {}
    for t in listed:
        fold.setdefault(t.lower(), []).append(t)
    twins = {key: names for key, names in fold.items() if len(names) > 1}
    scope, prefix, label = pick_area(tax, area) if area else (set(listed), None, None)
    scope_above = {a for t in scope for a in ancestors(t)}
    areas_below: dict[str, set[str]] = {}
    for t in scope:
        for a in ancestors(t):
            areas_below.setdefault(a, set()).add(listed[t]["area"])

    def in_scope(tag: str) -> bool:
        if not area:
            return True
        if prefix and (tag == prefix or tag.startswith(prefix + "::")):
            return True
        return tag in scope or tag in scope_above or any(a in scope for a in ancestors(tag))

    total, left_out = blank(), 0
    direct: dict[str, dict] = {}   # cards that carry exactly this tag
    subtree: dict[str, dict] = {}  # cards that carry this tag or one below it
    by_area: dict[str, dict] = {}
    for card in cards:
        mine = {name for t in card["tags"] if t == root_tag or t.startswith(root_tag + "::")
                for name in twins.get(t.lower(), (t,)) if in_scope(name)}
        if not mine:
            continue
        if any(t.startswith(DELETE_PREFIX) for t in card["tags"]):
            left_out += 1
            continue
        blooms = [t[len("bloom::"):] for t in card["tags"] if t.startswith("bloom::")]
        level = blooms[0] if len(blooms) == 1 and blooms[0] in LEVELS else "other"
        active = card["queue"] != -1

        def add(counter: dict) -> None:
            counter["cards"] += 1
            counter["active"] += active
            counter[level] += 1

        add(total)
        for tag in mine:
            add(direct.setdefault(tag, blank()))
        for tag in mine | {a for t in mine for a in ancestors(t)}:
            add(subtree.setdefault(tag, blank()))
        hit: set[str] = set()
        for tag in mine:
            if tag in listed:
                hit.add(listed[tag]["area"])
            elif tag != root_tag and tag in areas_below:  # a branch tag: it counts in the areas below it
                hit |= areas_below[tag]
            else:  # an undefined tag below a listed one counts in that tag's area
                hit |= {listed[a]["area"] for a in ancestors(tag) if a in listed}
        for name in hit:
            add(by_area.setdefault(name, blank()))

    zero = blank()

    def sub(tag: str) -> dict:
        return subtree.get(tag, zero)

    def own(tag: str) -> dict:
        return direct.get(tag, zero)

    def around(tag: str, area_name: str) -> int:
        """Cards in the branch a tag sits in: under its parent, or in its area when the parent is the root."""
        parent = next(ancestors(tag))
        return sub(parent)["cards"] if parent != root_tag else by_area.get(area_name, zero)["cards"]

    scoped = [t for t in tax["tags"] if t["tag"] in scope]
    tags_out, area_rows = [], {}
    for t in scoped:
        name = t["tag"]
        state = {"empty": sub(name)["cards"] == 0,
                 "thin": name in leaves and 1 <= sub(name)["cards"] <= thin,
                 "overloaded": own(name)["cards"] >= overloaded}
        tags_out.append({**t, "leaf": name in leaves, "direct": own(name), "subtree": sub(name), **state})
        row = area_rows.setdefault(t["area"], {"area": t["area"], "tags": 0, "with_cards": 0, "empty": 0,
                                               "thin": 0, "overloaded": 0})
        row["tags"] += 1
        row["with_cards"] += not state["empty"]
        for key, on in state.items():
            row[key] += on
    for row in area_rows.values():
        c = by_area.get(row["area"], zero)
        row["cards"] = c
        flags = []
        if not c["cards"]:
            flags.append("untouched")
        else:
            if not c["active"] and total["active"]:  # a topic with no active card says so once, in the header
                flags.append("dormant")
            if kind := bloom_gap(c, BLOOM_WIDE_MIN):
                flags.append("no apply+" if kind == "no apply or above" else kind)
        row["flags"] = flags

    # Empty tags, as the largest empty subtrees. In a whole-topic run the areas with no cards at all are kept
    # apart: they are untouched ground, not holes in something being studied.
    untouched = [r for r in area_rows.values() if not r["cards"]["cards"]] if not area else []
    skip = {r["area"] for r in untouched}
    groups: dict[str, list[dict]] = {}
    for t in tags_out:
        if not t["empty"] or t["area"] in skip:
            continue
        top = t["tag"]
        while (parent := next(ancestors(top))) != root_tag and sub(parent)["cards"] == 0 and parent != prefix:
            top = parent
        groups.setdefault(top, []).append(t)
    empty = [{"top": top, "area": found[0]["area"], "around": around(top, found[0]["area"]),
              "tags": [{"tag": t["tag"], "comment": t["comment"]} for t in found]}
             for top, found in groups.items()]
    empty.sort(key=lambda g: -g["around"])

    bloom = []
    for t in tags_out:
        c = t["subtree"] if t["leaf"] else t["direct"]
        if kind := bloom_gap(c, BLOOM_TAG_MIN):
            bloom.append({"tag": t["tag"], "comment": t["comment"], "area": t["area"], "kind": kind, "cards": c})
    bloom.sort(key=lambda b: (BLOOM_KINDS.index(b["kind"]), -b["cards"]["cards"]))

    thin_rows = [{"tag": t["tag"], "comment": t["comment"], "area": t["area"], "cards": t["subtree"],
                  "around": around(t["tag"], t["area"])} for t in tags_out if t["thin"]]
    thin_rows.sort(key=lambda r: -r["around"])
    over_rows = [{"tag": t["tag"], "comment": t["comment"], "area": t["area"], "cards": t["direct"],
                  "tags_below": sum(1 for o in listed if o.startswith(t["tag"] + "::"))}
                 for t in tags_out if t["overloaded"]]
    over_rows.sort(key=lambda r: -r["cards"]["cards"])

    branch_tags, outside = [], []
    defined = set(listed)
    for tag, c in sorted(direct.items(), key=lambda kv: (-kv[1]["cards"], kv[0])):
        if tag in listed:
            continue
        row = {"tag": tag, "cards": c["cards"], "active": c["active"]}
        if lt.defines(defined, tag):
            row["tags_below"] = sum(1 for o in listed if o.startswith(tag + "::"))
            branch_tags.append(row)
        else:
            outside.append(row)

    return {
        "topic": root_tag, "file": tax["file"], "area": label,
        "thresholds": {"thin": thin, "overloaded": overloaded, "bloom_tag_min": BLOOM_TAG_MIN,
                       "bloom_wide_min": BLOOM_WIDE_MIN},
        "lint_errors": tax["lint_errors"],
        "cards": {**total, "delete_candidates_left_out": left_out},
        "map": {"tags": len(tags_out), "leaves": sum(t["leaf"] for t in tags_out),
                "with_cards": sum(not t["empty"] for t in tags_out), "empty": sum(t["empty"] for t in tags_out),
                "thin": len(thin_rows), "overloaded": len(over_rows)},
        "guidance": tax["guidance"],
        "areas": list(area_rows.values()),
        "gaps": {"empty": empty, "bloom": bloom, "thin": thin_rows,
                 "untouched": [{"area": r["area"], "tags": r["tags"]} for r in untouched]},
        "upkeep": {"overloaded": over_rows, "branch_tags": branch_tags, "outside_map": outside,
                   "case_twins": [names for names in twins.values() if scope.intersection(names)]},
        "tags": tags_out,
    }


# --- output -----------------------------------------------------------------------------------------

def clip(text: str, width: int) -> str:
    return text if len(text) <= width else text[:width - 1].rstrip() + "…"


def table(lines: list[tuple], right: tuple[int, ...] = ()) -> None:
    widths = [max(len(str(line[i])) for line in lines) for i in range(len(lines[0]))]
    for line in lines:
        cells = [str(c).rjust(w) if i in right else str(c).ljust(w) for i, (c, w) in enumerate(zip(line, widths))]
        print("  " + "  ".join(cells).rstrip())


def n_cards(n: int) -> str:
    return f"{n} card" if n == 1 else f"{n} cards"


def levels(c: dict) -> tuple:
    return tuple(c[level] or "·" for level in LEVELS)


def more(rows: list, limit: int) -> None:
    if limit and len(rows) > limit:
        print(f"  … {len(rows) - limit} more (--limit 0, --area, or --json for all)")


def print_report(r: dict, limit: int) -> None:
    c, m, th = r["cards"], r["map"], r["thresholds"]
    short = len(r["topic"]) + 2  # tags are shown without the root in the tables
    where = f", {r['area']}" if r["area"] else ""
    print(f"bim-coverage: {r['topic']} ({r['file']}){where}, {r['deck']}")
    if r["lint_errors"]:
        print(f"The linter reports {r['lint_errors']} error(s) in this file: python3 scripts/lint_taxonomy.py "
              f"{r['file']}")
    left = c["delete_candidates_left_out"]
    left = f"; {left} delete candidate(s) left out" if left else ""
    dormant = " — every card is suspended (dormant)" if c["cards"] and not c["active"] else ""
    print(f"Cards: {c['cards']} ({c['active']} active, {c['cards'] - c['active']} suspended){left}{dormant}")
    print(f"Map: {m['tags']} tags, {m['leaves']} leaves; {m['with_cards']} tags with cards, {m['empty']} empty, "
          f"{m['thin']} thin (1–{th['thin']} cards), {m['overloaded']} overloaded "
          f"({th['overloaded']}+ cards on the tag itself)")
    g = r["guidance"]
    if not c["cards"]:
        print(f"\nNo cards under {r['area'] or r['topic']} in {r['deck']}: the whole map is open.")
        if g["text"]:
            print(f"\nThe file's guidance ({g['heading']}):\n  {g['text']}")
        print("\nAreas")
        table([(a["area"], f"{a['tags']} tags") for a in r["areas"]])
        print(f"\nThe verdict on tag drift is the linter's: python3 scripts/lint_taxonomy.py --anki {r['file']}")
        return
    parts = [f"{level} {c[level]} ({100 * c[level] / c['cards']:.0f}%)" for level in LEVELS]
    if c["other"]:
        parts.append(f"no single bloom:: tag {c['other']}")
    print("Bloom: " + ", ".join(parts))
    if known := c["cards"] - c["other"]:
        mix = (c["remember"], c["understand"], sum(c[level] for level in UPPER))
        print("Mix, remember / understand / apply and up: " + " / ".join(f"{100 * n / known:.0f}" for n in mix))
    if g["text"]:
        print(f"\nThe file's guidance ({g['heading']}):\n  {g['text']}")

    if r["area"]:
        rows = [t for t in r["tags"] if not t["empty"]]
        print(f"\nTags with cards ({len(rows)} of {m['tags']}); own = cards on the tag itself, all = with the tags "
              "below it")
        lines = [("tag", "own", "active/all", "rem", "und", "app", "ana", "eva", "")]
        for t in rows:
            s = t["subtree"]
            lines.append((t["tag"][short:], t["direct"]["cards"], f"{s['active']}/{s['cards']}", *levels(s),
                          clip(t["comment"], 60)))
        if rows:
            table(lines, right=(1, 2, 3, 4, 5, 6, 7))
    else:
        print("\nBy area (a card with tags in two areas counts in both)")
        lines = [("area", "tags", "with cards", "empty", "thin", "over", "active/all", "rem", "und", "app", "ana",
                  "eva", "")]
        for a in r["areas"]:
            lines.append((clip(a["area"], 46), a["tags"], a["with_cards"], a["empty"], a["thin"], a["overloaded"],
                          f"{a['cards']['active']}/{a['cards']['cards']}", *levels(a["cards"]),
                          ", ".join(a["flags"])))
        table(lines, right=tuple(range(1, 12)))

    gaps, up = r["gaps"], r["upkeep"]
    cut = limit or None
    print("\nGaps, in order (most-studied surroundings first; nothing here is stored as a priority)")

    print(f"\n1. Empty tags where the branch already has cards: {sum(len(e['tags']) for e in gaps['empty'])} tag(s) "
          f"in {len(gaps['empty'])} place(s)")
    for e in gaps["empty"][:cut]:
        near = f"[{n_cards(e['around'])} around]"
        if len(e["tags"]) == 1:
            print(f"  {e['tags'][0]['tag']}  # {clip(e['tags'][0]['comment'], 70)}  {near}")
        else:
            names = [t["tag"][len(e["top"]) + 2:] or t["tag"].rsplit("::", 1)[1] for t in e["tags"]]
            shown = ", ".join(names[:6]) + (", …" if len(names) > 6 else "")
            print(f"  {e['top']}::* ({len(names)} tags: {shown})  {near}")
    more(gaps["empty"], limit)

    kinds = [b["kind"] for b in gaps["bloom"]]
    split = ", ".join(f"{kinds.count(k)} {k}" for k in BLOOM_KINDS if k in kinds)
    print(f"\n2. Bloom gaps: {len(kinds)} tag(s) with {th['bloom_tag_min']}+ cards and none at understand, or none at "
          f"apply or above{f' ({split})' if split else ''}")
    lines = [(b["tag"], b["kind"], n_cards(b["cards"]["cards"]),
              "/".join(str(b["cards"][level]) for level in LEVELS), clip(b["comment"], 50))
             for b in gaps["bloom"][:cut]]
    if lines:
        table([("tag", "", "", "r/u/ap/an/ev", "")] + lines)
    more(gaps["bloom"], limit)

    print(f"\n3. Thin tags (1–{th['thin']} cards): {len(gaps['thin'])}")
    lines = [(t["tag"], f"{t['cards']['active']}/{t['cards']['cards']}", clip(t["comment"], 70))
             for t in gaps["thin"][:cut]]
    if lines:
        table([("tag", "active/all", "")] + lines)
    more(gaps["thin"], limit)

    if not r["area"]:
        print(f"\n4. Untouched areas (no cards at all): {len(gaps['untouched'])}")
        for u in gaps["untouched"]:
            print(f"  {u['area']} ({u['tags']} tags)")

    print("\nMap upkeep")
    print(f"\nOverloaded tags ({th['overloaded']}+ cards on the tag itself): {len(up['overloaded'])}")
    lines = [(o["tag"], n_cards(o["cards"]["cards"]),
              f"{o['tags_below']} tag(s) below it" if o["tags_below"] else "a leaf", clip(o["comment"], 50))
             for o in up["overloaded"][:cut]]
    if lines:
        table(lines)
    more(up["overloaded"], limit)
    print(f"\nCards on a branch tag the file doesn't list as a tag of its own: {len(up['branch_tags'])} tag(s), "
          f"{sum(b['cards'] for b in up['branch_tags'])} card(s)")
    lines = [(b["tag"], n_cards(b["cards"]), f"{b['tags_below']} tag(s) below it") for b in up["branch_tags"][:cut]]
    if lines:
        table(lines)
    more(up["branch_tags"], limit)
    if up["case_twins"]:
        print(f"\nListed tags that differ only by letter case: {len(up['case_twins'])} group(s). Anki treats each "
              "group as one tag, so its tags show the same cards")
        for names in up["case_twins"][:cut]:
            print("  " + " = ".join(names))
        more(up["case_twins"], limit)
    print(f"\nCard tags the file doesn't define: {len(up['outside_map'])} tag(s), "
          f"{sum(o['cards'] for o in up['outside_map'])} card(s)")
    if up["outside_map"]:
        table([(o["tag"], n_cards(o["cards"])) for o in up["outside_map"]])
    print(f"  The verdict on tag drift is the linter's: python3 scripts/lint_taxonomy.py --anki {r['file']}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("topic", help="a root (k8s, topic::k8s), a file name (kubernetes), or a path to a taxonomy file")
    ap.add_argument("--area", help="one branch (network, topic::k8s::network) or one area (part of a ## title)")
    ap.add_argument("--deck", default=HOME_DECK, help=f"deck to count cards in (default: {HOME_DECK})")
    ap.add_argument("--thin", type=int, default=THIN, help=f"a leaf with this many cards or fewer is thin ({THIN})")
    ap.add_argument("--overloaded", type=int, default=OVERLOADED,
                    help=f"a tag with this many cards of its own is overloaded ({OVERLOADED})")
    ap.add_argument("--limit", type=int, help=f"rows per list; 0 for all (default: {LIMIT}, all with --area)")
    ap.add_argument("--json", type=Path, help="also write the whole report, every tag included, to this JSON file")
    ap.add_argument("--cards", type=Path, help="read the cards from this JSON file instead of Anki (a list of "
                                               "cards as cards_stats returns them: tags and queue)")
    args = ap.parse_args()
    if args.thin < 1 or args.overloaded <= args.thin:
        ap.error("--thin must be 1 or more, and --overloaded above --thin")
    try:
        tax = load(find_file(args.topic))
        if args.cards:
            data = json.loads(args.cards.read_text(encoding="utf-8"))
            cards, deck = (data["cards"] if isinstance(data, dict) else data), f"cards from {args.cards.name}"
        else:
            cards, deck = all_cards(args.deck), f"deck {args.deck}"
        report = measure(tax, cards, args.area, args.thin, args.overloaded)
    except Fail as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except (urllib.error.URLError, ConnectionError, TimeoutError) as exc:
        print(f"Can't reach Anki ({exc}). {unreachable('check coverage')}", file=sys.stderr)
        return 2
    except RuntimeError as exc:  # the add-on refused the call: a deck that doesn't exist
        print(f"Anki reported an error: {exc}", file=sys.stderr)
        return 1
    report = {"generated": datetime.now().astimezone().isoformat(timespec="seconds"), "deck": deck, **report}
    print_report(report, (LIMIT if not args.area else 0) if args.limit is None else args.limit)
    if args.json:
        args.json.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"\nJSON: {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
