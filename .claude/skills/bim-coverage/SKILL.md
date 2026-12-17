---
name: bim-coverage
description: >
  Check one topic's knowledge map in topic/ against the Anki cards that exist, read-only: cards per area and per tag (empty, thin, and overloaded tags), the bloom:: balance per branch against the file's Bloom's guidance, and card tags the file doesn't define (tag drift). Produces a ranked gap list ready to hand to bim-write. Use when the user asks about a topic's coverage, which parts of a topic have no cards or too few, what to write cards on next for a topic, whether a topic's cards are only recall or lack apply and analyze cards, where a topic's cards pile up on one tag, or whether a topic's card tags have drifted from its taxonomy.
argument-hint: "<topic> [branch or area] [goal]"
effort: medium
allowed-tools:
  - Bash(python3 ${CLAUDE_PROJECT_DIR}/scripts/anki_mcp.py check *)
  - Bash(python3 scripts/anki_mcp.py check *)
disallowed-tools:
  - mcp__anki__delete_notes
  - mcp__anki__delete_media_file
  - mcp__anki__model_field_remove
  - mcp__anki__change_note_type
  - mcp__anki__tag_clear_unused
  - mcp__anki__update_note_fields
  - mcp__anki__update_notes
  - mcp__anki__card_forget
  - mcp__anki__card_change_deck
metadata:
  version: "1.1.0"
---

# BIM Coverage

Compare one knowledge map in `topic/` with the cards that exist in Anki: where the map has no cards, where it has
too few, where the cards stop at recall, and where they pile up on one tag. The counts come from this skill's script
and the tag-drift verdict from the linter; you read them against the map and say which gaps are real.

This skill is **read-only**. It never changes anything in Anki: no notes, tags, flags, decks, or scheduling, and it
never deletes a note. It writes no file in the repo: the script's `--json` goes to the scratchpad. What it finds goes
to the skill that owns it, by naming the command for the user to run:

- a gap to fill with cards → `bim-write` ("Let's learn …", with the tags and what their comments name);
- cards on a tag the file doesn't define, or on a branch tag when a tag below it fits → `/bim-tag <search>`;
- a tag that needs more tags below it, or a card tag missing from the file → `/bim-topic <topic>`, which extends
  the file. A tag in `topic/` is never renamed or removed;
- a tag whose many cards may hide duplicates → `/bim-check "tag:<tag>"`.

It stores no priorities. The order of the gap list is advice for this report only, never a tag and never a note in
`topic/`.

`topic/` and `docs/` are read-only reference material. Never edit them while using this skill.

## 1. Check Anki

!`python3 ${CLAUDE_PROJECT_DIR}/scripts/anki_mcp.py check --for "check a topic's coverage"`

Do what the `Next:` line above says before anything else: don't read files, run scripts, or ask questions until it
says go on. Every skill that needs Anki runs this same check
([`docs/ANKI_MCP.md` › How the skills check](../../../docs/ANKI_MCP.md#how-the-skills-check)). If no `ANKI` line
appears above, run `python3 scripts/anki_mcp.py check --for "check a topic's coverage"` from the repo root and follow
its output.

The script and the linter make every Anki call themselves, so this skill needs no `mcp__anki__*` tool: skip the
ToolSearch that the `Next:` line asks for.

## 2. Topic and scope

From `$ARGUMENTS` or the user's message:

| Argument            | Meaning                                                                   | Script option      |
|---------------------|---------------------------------------------------------------------------|--------------------|
| a topic             | A file in `topic/`: its root (`k8s`), its name (`kubernetes`), or a path  | the first argument |
| a branch or an area | Only that part of the map, tag by tag                                     | `--area '<text>'`  |
| a goal              | An exam, an interview, daily work: how to read the Bloom numbers (step 5) | none               |

One topic per run. If no topic was given, ask which one. Find the file's root in the file, never from memory:

```bash
grep -m1 -H '^\*\*Root:\*\*' topic/*.md
```

If no file covers the topic, say so, name `/bim-topic <topic>`, and stop: don't guess a tag or a file.

`--area` takes a branch tag with or without the root (`network`, `topic::k8s::network::service`) or part of a `##`
heading of the file ("cluster admin"). The scope is the `default` deck. Another deck is counted only when the user
names it (`--deck <name>`).

A goal is used for this report and stored nowhere.

## 3. Run the script

From the repo root:

```bash
python3 .claude/skills/bim-coverage/scripts/anki_coverage.py <topic> [--area '<text>'] --json <scratchpad>/coverage.json
```

It takes under a second and changes nothing. It reads the file with the linter's parser and the cards through the
add-on's `cards_stats`. The text shows the first 15 rows of each list; the JSON file holds every row and every tag
with its comment and counts. Read the JSON for the rows you report. `--limit 0` prints every row, and `--thin <n>`
and `--overloaded <n>` change the two thresholds when the user asks for other ones.

How to read the output:

- **Every card counts**, suspended ones too: a fact that has a card is not a gap. `active/all` shows how many are
  not suspended. An area flagged `dormant`, or a header that says every card is suspended, means cards exist and
  none is being reviewed. Notes tagged `meta::delete-candidate` are left out, and the header says how many.
- **An area** is a `##` section of the file. A card with tags in two areas counts in both, so the rows can add up to
  more than the total.
- **Empty**: a tag with no card on it or below it. **Thin**: a leaf with 1–2 cards. **Overloaded**: a tag with 10 or
  more cards on the tag itself, the number at which the file's depth rule allows a level below it.
- **`rem und app ana eva`** are the cards per `bloom::` level. The flags `remember only`, `no apply+`, and
  `no understand` appear on an area with 10 or more cards.
- **`Mix`** in the header is the same count as percentages in three groups, remember / understand / apply and up, the
  form the goal table in `docs/ANKI_BLOOMS.md` uses. Like every count here, it includes the suspended cards.
- **Gaps** come in this order: (1) empty tags in a branch that already has cards, the branch with the most cards
  first (`[75 cards around]` is the cards under the tag's parent, or in its area for a second-level tag); a run of
  empty tags under one parent is one line (`…::csi::* (4 tags: …)`); (2) Bloom gaps: tags with 5 or more cards that
  miss [the minimum per tag](../../../docs/ANKI_BLOOMS.md#the-minimum-per-tag), first `remember only`, then
  `no apply or above`, then `no understand`; (3) thin tags; (4) areas with no cards
  at all, as a list.
- **Map upkeep** is not about missing cards: overloaded tags; cards on a branch tag that the file doesn't list as a
  tag of its own (allowed, but a tag below it usually fits better); listed tags that differ only by letter case
  (Anki ignores case in tags, so each group shows the same cards); and card tags the file doesn't define, with the
  number of cards in the deck.

Errors:

- `No file in topic/ has the root or the name …`: use a name from the `Close:` list, or name `/bim-topic`.
- `No branch … and no area named like …`: the message lists the file's areas. Pick one or ask.
- `Can't reach Anki`: the script's own message says whether to start Anki or to check the add-on. Report it and stop.
- `Anki reported an error`: the deck doesn't exist. Fix `--deck` and run again.
- `The linter reports N error(s) in this file`: the map itself is broken. Report the linter's findings first; the
  counts may be off until `/bim-topic` or the user fixes the file.

## 4. Check tag drift

Tag drift has one check, the linter's. Run it on the same file:

```bash
python3 scripts/lint_taxonomy.py --anki topic/<file>.md
```

Each `Anki cards use <tag>, which this file doesn't define` line is a drifted tag. The script's "Card tags the file
doesn't define" list adds how many cards in the deck carry each one. The linter reads the tags of the whole
collection, so it can name a tag that only cards in another deck carry: report it with "no cards in `default`". Its
`warn … root(s) no file defines` line is about other topics: leave it out.

For each drifted tag, name the two ways out and let the user choose: `/bim-tag "tag:<tag>"` moves the cards to a tag
the file defines, and `/bim-topic <topic>` adds the tag to the file when the cards are right and the map is short.
Never propose renaming or removing a tag in `topic/`.

## 5. Judge

The script counts; you judge. Read the comments of the tags you are about to report (they are in the JSON), the
file's header (Scope and Related files), and its `## Bloom's Guidance` section. For a large file, read only those
parts: `grep -n '^## ' topic/<file>.md` lists the areas.

- **Empty tags.** A gap is real when the tag's comment names content that no card can be covering. It may not be
  one when a card on the parent tag or on a neighboring tag already covers it (the upkeep lists show those tags), or
  when Related files says another root owns the depth behind the tag. Say which gaps you can't settle from the
  counts; don't present them as certain.
- **Thin tags.** Compare the comment with the count. A comment that names five commands and has one card is thin. A
  tag for a single fact with one card is complete: leave it out.
- **Bloom balance.** The tags come first, the mix second. A tag in the Bloom gaps is a real gap when its comment names
  something to explain (`no understand`) or something to do (`no apply or above`); a tag of pure lookup facts, such as
  port numbers, is complete without them. Read the level counts against the file's own guidance, which names the
  levels this topic's decks miss. When the user named a goal, compare the mix with that goal's row in
  [`docs/ANKI_BLOOMS.md` › Which Levels Matter](../../../docs/ANKI_BLOOMS.md#which-levels-matter), and drop the `no
  apply or above` gaps for background reading. The mix is a rough guide: skip it under 30 cards, report only a group
  that is 10 points or more off, and never turn the difference into a number of cards to write or a reason to remove
  any. Without a goal, give the mix and judge only the tags. Don't ask for `bloom::evaluate` cards from reading alone
  ([When to Write Each Level](../../../docs/ANKI_BLOOMS.md#when-to-write-each-level)). A tag with a handful of cards
  says little: lead with the areas and the larger tags. For an area in study that is all recall, name `/bim-quiz
  <topic> apply` beside the gap: its tasks show which Apply cards are worth writing before any is written.
- **Overloaded tags.** Not a gap. With tags below it, the cards may belong on them (`/bim-tag`). A leaf needs new
  tags below it first (`/bim-topic`, then `/bim-tag`). Many near-identical cards on one tag are worth a
  `/bim-check "tag:<tag>"`.
- **Dormant cards.** A dormant branch is not a gap for `bim-write`: new cards would repeat suspended ones. Say that
  the cards exist and are suspended. Bringing them back is the user's call: `/bim-revive <topic>`
  ([`docs/ANKI_RECOVERY.md` › Bringing a Topic Back](../../../docs/ANKI_RECOVERY.md#bringing-a-topic-back)) for
  the whole branch, or `bim-write` for one subject in it, which offers its suspended cards along with any new ones.
- **Untouched areas** are the part of the map the user hasn't started. List them briefly, last. Don't rank them
  above gaps in what is being studied, unless the user's goal calls for one of them.

Never judge a card's text here, and never read cards to rate them: card problems are `/bim-check`'s.

## 6. Report

Lead with the answer in a few lines: how much of the map has cards, where the cards are, and the two or three gaps
that matter most. Then:

1. **The map**: the script's area table (for a large file, the areas with cards, then the number of untouched
   ones). Keep the script's numbers as they are.
2. **The gap list**: up to about ten gaps in the script's order, minus the ones step 5 dropped. A goal the user
   named may reorder them for this report; say so when it does. One row per gap:

   | # | Tag(s)                             | What is missing                  | To fill it                           |
   |---|------------------------------------|----------------------------------|--------------------------------------|
   | 1 | `topic::k8s::network::gateway-api` | no cards: Gateway, HTTPRoute     | "Let's learn the Gateway API"        |
   | 2 | `topic::k8s::arch::node`           | 18 cards, none at apply or above | "Scenario cards on kubelet failures" |

   The last column is a request the user can paste for `bim-write`: it names the content from the tag's comment, so
   `bim-write` finds the same tag. Say how many more gaps the JSON holds.
3. **Bloom balance**: the level counts and the mix for the topic, beside the goal's mix when the user named a goal,
   what the file's guidance asks for, and the areas flagged `remember only`, `no apply+`, or `no understand`.
4. **Map upkeep**: overloaded tags, cards on branch tags, case-only tag groups, and the linter's drift verdict,
   each with its command. Leave out a list that is empty, except drift: always say what the linter found.
5. **Untouched areas and dormant cards**, in a line or two.

Don't start `bim-write`, `/bim-tag`, `/bim-topic`, or `/bim-check` yourself: name the command and let the user run
it. Don't offer to sync with AnkiWeb: the user syncs by hand.
