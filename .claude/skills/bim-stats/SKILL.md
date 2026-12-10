---
name: bim-stats
description: >
  Report study progress from Anki for the last week, month, or any number of days, read-only: reviews, true retention, lapses, time spent, new and mature card counts, and the size of the meta:: queue, broken down by topic:: and bloom:: and compared with the period before. Saves a dated snapshot in reports/stats/ so trends can be compared later. Use when the user asks for stats, a progress report, a weekly or monthly review of their studying, their retention, how many reviews or how much time they spent, how a topic is going, or how big the maintenance queue is.
argument-hint: "[week | month | <days>] [topic or anki search]"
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
  version: "1.0.4"
---

# BIM Stats

Report how the studying went over a period, from the cards and the review log in Anki. All the numbers come from this
skill's script; you read them, point out what moved, and say what it suggests.

This skill is **read-only**. It never changes anything in Anki: no notes, tags, flags, decks, or scheduling, and it
never deletes a note. The only file it writes is the day's snapshot in `reports/stats/`, which is not committed.
What the numbers call for goes to the skill that owns it, by naming the command for the user to run:

- cards waiting in the `meta::` queue → `/bim-fix`;
- cards that keep lapsing or look badly written → `/bim-check <search>`;
- a topic to drill → `/bim-cram <topic>`;
- a topic with too few cards → `bim-write` ("Let's learn <topic>").

It stores no priorities. A suggestion is advice for this report only, never a tag.

`topic/` and `docs/` are read-only reference material. Never edit them while using this skill.

## 1. Check Anki

!`python3 ${CLAUDE_PROJECT_DIR}/scripts/anki_mcp.py check --for "report your stats"`

Do what the `Next:` line above says before anything else: don't read files, run scripts, or ask questions until it
says go on. Every skill that needs Anki runs this same check
([`docs/ANKI_MCP.md` › How the skills check](../../../docs/ANKI_MCP.md#how-the-skills-check)). If no `ANKI` line
appears above, run `python3 scripts/anki_mcp.py check --for "report your stats"` from the repo root and follow
its output.

The script makes every Anki call itself, so this skill needs no `mcp__anki__*` tool: skip the ToolSearch that the
`Next:` line asks for.

## 2. Period and scope

From `$ARGUMENTS` or the user's message:

| Argument                  | Meaning                                                   | Script option           |
|---------------------------|-----------------------------------------------------------|-------------------------|
| `week`, or nothing        | The last 7 days                                           | `--days 7`              |
| `month`                   | The last 30 days                                          | `--days 30`             |
| a number                  | That many days                                            | `--days <n>`            |
| a topic or an Anki search | Only the matching cards, with the topics one level deeper | `--query '…' --depth 2` |

The scope is the `default` deck. Another deck is reported only when the user names it (`--deck <name>`).

A topic becomes a search on its root tag. Find the root in the topic's file, never from memory:

```bash
grep -m1 -H '^\*\*Root:\*\*' topic/*.md
```

`tag:topic::kafka` matches the tag and everything below it. If no file covers the topic, say so and stop: don't guess
a tag. Anything that already reads as an Anki search (`tag:…`, `added:30`, `tag:anchor`) is passed as given.

## 3. Run the script

From the repo root:

```bash
python3 .claude/skills/bim-stats/scripts/anki_stats.py --days <n> [--query '<search>' --depth 2]
```

It takes about a second and changes nothing in Anki. It reads the card states and tags through the add-on, and the
review log from a copy of the collection file that it makes in a temporary folder and deletes before it ends. Never
copy the collection yourself and never keep a copy: it holds every card.

A run over the whole `default` deck also writes the day's snapshot, `reports/stats/YYYY-MM-DD.json`. The snapshot
always holds the 7-day and the 30-day window and the topics by root, whatever the arguments, so snapshots stay
comparable. A run with `--query` or `--deck` writes none. Add `--json <scratchpad>/stats.json` when you need the
numbers the text leaves out (the topics with no reviews, the counts per group).

How to read the output:

- **A day** is an Anki day: it ends at the collection's rollover hour, printed on the second line. "Last 7 days" is
  today and the six days before, as in the True Retention table of Anki's Stats screen.
- **Reviews** count every answer. `filtered (cram)` is the answers given in filtered decks, mostly `bim-cram` drills.
- **True retention** is the share of answers other than Again on cards with an interval of a day or more: `young`
  below 21 days, `mature` from 21. Answers in a deck that doesn't reschedule (a cram, an `anchor` drill) stay out of
  it, as they do in Anki.
- **Lapses** are review cards answered Again.
- **Time** is the answer time Anki logged. A rating recorded by `/bim-quiz` is logged with none, so quiz answers
  count as reviews and add nothing to the time
  ([`docs/ANKI_MCP.md` › The review tools](../../../docs/ANKI_MCP.md#the-review-tools)).
- **New cards started** are first answers on new cards, including cards that `bim-fix` reset. Anki's `introduced:`
  search leaves the reset ones out, so it can show a few less.
- **Cards added** are cards created in the period that are still in the collection.
- **Leeches** are the notes Anki tagged `leech`
  ([`docs/ANKI_SYSTEM.md` › Leech Protocol](../../../docs/ANKI_SYSTEM.md#leech-protocol)).
- **`meta::` queue**: notes per tag in the whole collection (a tagged card in any deck is in `bim-fix`'s queue), and
  how many of them are in this report's scope.
- **By topic / by bloom**: `active/all` cards now, then reviews, true retention, lapses, and time, with the period
  before in brackets. A card with tags under two topics counts in both rows. With `--query`, cards that also carry a
  tag from another topic bring that topic's row along.

Errors:

- `Can't reach Anki`: the script's own message says whether to start Anki or to check the add-on. Report it and stop.
- `Anki reported an error`: the deck doesn't exist or the search doesn't parse. Fix the option and run again.
- `pass --profile`: more than one Anki profile has a collection. Ask which one, then add `--profile <name>`.
- `No cards in this scope`: say so, with the search you used.

## 4. Report

Lead with the answer, in a few lines: how much was studied, the true retention against the desired retention, and
what changed since the period before. Then:

1. **Totals**: the script's first block as a table (this period, the period before, the change). Keep the script's
   numbers as they are; never recompute or round a retention figure differently.
2. **Topics and bloom levels**: the rows that carry the period. Name the two or three that moved the most, in either
   direction.
3. **Cards and the queue**: the counts by state, the `meta::` queue, and the change since the earlier snapshot when
   the script printed one.
4. **What it suggests**: one to three next steps, each with its command. Read the signals in
   [`docs/ANKI_TUNING.md` › Diagnostic Signals](../../../docs/ANKI_TUNING.md#diagnostic-signals) and
   [`docs/ANKI_BEST_PRACTICES.md` › Measure Retention, Not Card
   Count](../../../docs/ANKI_BEST_PRACTICES.md#measure-retention-not-card-count) before you name a cause.

Judge with care:

- **Small samples.** A retention figure from fewer than about 30 graded answers is noise: give the counts
  (`5/7`) and don't draw a conclusion from it. This applies to most topic and bloom rows of a single week.
- **Retention below the desired value** over a month, with enough answers, is worth a line. Changing the FSRS
  settings is not this skill's job: name `/bim-fsrs check`, which says whether the gap is more than the sample's
  noise.
- **A growing `meta::` queue** means maintenance is deferred: suggest `/bim-fix`.
- **More leeches than last time**: suggest `/bim-check tag:leech`, which picks each leech's `meta::` tag.
- **A week that is mostly cram** says little about retention; say so instead of reading the retention line as if it
  covered those answers.

Don't offer to sync with AnkiWeb: the user syncs by hand.

## 5. Check against Anki

When the user wants to check the numbers, they match Anki's own Stats screen with the deck `default` selected (not
"Collection"):

- **True Retention** table: the week row for `--days 7`, the month row for `--days 30`.
- **Today**: "Studied N cards in M minutes today" is the reviews and the time of `--days 1`.
- **Reviews** graph: the answers and the time of the same days, by kind (Learning, Relearning, Young, Mature,
  Filtered).
- **Card Counts**: the counts by state, with "Separate suspended/buried cards" on.
