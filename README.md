# bim — bear in mind

<img src="assets/bear-in-mind.jpg" alt="A bear in a boy's open head holds a sign that says &quot;Bear in mind!&quot;" width="360" align="right">

Personal Anki knowledge system: conventions, tag taxonomies, Claude Code skills, and note type templates.

Cards are plain Q/A notes (front/back) classified entirely by tags. Every card carries a `topic::` and a `bloom::`
tag. The `topic::` tags come from the per-topic taxonomy files in `topic/`.

The collection is a knowledge base: cards say what they are about, never how important they are. Importance depends on
the goal of each review (an exam, an interview, a project, a refresher), so `/bim-cram <topic and/or goal>` works out
the priorities for that goal when you drill.

---

## The Name

> **bear in mind** (idiom): to hold something in memory, and to take it into account when you act or decide.
> Synonyms: *keep in mind*, *remember*.

The phrase goes back to the late 14th century (Etymonline) or to the 1500s (Merriam-Webster, Dictionary.com,
Wiktionary).

Read literally, with *bear* as "to carry" and *mind* in its first sense of "memory", it is a phrase about carrying
knowledge with you.

That is the idea of this repository. Reading and looking things up leave knowledge outside your head. Spaced
repetition is how you keep carrying it: each review comes just before a fact would be dropped. And the phrase means
more than recall. People say "bear in mind that…" before a decision, as a reminder or a warning. The cards are for
that too: knowledge that is present at the moment you make a choice, not only when a card asks for it.

Sources: [Merriam-Webster](https://www.merriam-webster.com/dictionary/bear%20in%20mind),
[Dictionary.com](https://www.dictionary.com/browse/bear--in--mind),
[Wiktionary](https://en.wiktionary.org/wiki/bear_in_mind),
[Etymonline: mind](https://www.etymonline.com/word/mind),
[Etymonline: bear](https://www.etymonline.com/word/bear).

---

## Repository Structure

```
bim/
├── .claude/
│   ├── hooks/
│   │   └── anki_guard.py         # Blocks destructive Anki MCP calls (see docs/ANKI_MCP.md)
│   ├── skills/                   # Claude Code skills
│   │   ├── bim-anchor/           # /bim-anchor [lapsed | audit] — anchors at risk, and the audit of the anchor set
│   │   │   └── scripts/          #   anki_anchor.py — lapses, stability, recall bands, the audit's facts
│   │   ├── bim-check/            # /bim-check [search] — find card problems, propose meta:: tags
│   │   │   ├── references/       #   pair-rules.md — whether two cards test the same fact, and which is better
│   │   │   └── scripts/          #   anki_health.py — read-only card checks; --drafts compares new cards with the deck
│   │   ├── bim-coverage/         # /bim-coverage <topic> [branch] — a topic's map against its cards, read-only
│   │   │   └── scripts/          #   anki_coverage.py — cards per tag, bloom balance, the ranked gap list
│   │   ├── bim-cram/             # /bim-cram <topic and/or goal> — no-reschedule cram filtered deck
│   │   ├── bim-fix/              # /bim-fix [meta tag | search | undo <id>] — fix cards in the meta:: queue, or undo a fix
│   │   │   ├── references/       #   playbook.md — the path for each meta:: tag
│   │   │   └── scripts/          #   groom_budget.py — today's reset budget
│   │   ├── bim-fsrs/             # /bim-fsrs [check | optimize] — FSRS settings against your reviews, tuning proposal
│   │   │   └── scripts/          #   anki_fsrs.py — retention, workload, optimizer dry run, workload simulator
│   │   ├── bim-note-type/        # /bim-note-type [diff | push | pull] [type] — keep templates and Anki the same
│   │   │   └── scripts/          #   anki_note_type.py — diff / push / pull
│   │   ├── bim-preset/           # /bim-preset — back up / restore the Default deck preset
│   │   │   └── scripts/          #   anki_preset.py — diff / dump / restore
│   │   ├── bim-quiz/             # /bim-quiz [topic] [n] [apply] — a quiz in the chat, or tasks from your cards
│   │   │   ├── references/       #   apply-tasks.md — how an apply task is written and graded
│   │   │   └── scripts/          #   anki_quiz.py — the session's cards, each side as chat text, the check
│   │   ├── bim-retire/           # /bim-retire <topic> | undo — retire out-of-date cards, or bring them back
│   │   │   └── scripts/          #   anki_retire.py — the groups, the record of each card's state, the check
│   │   ├── bim-review/           # /bim-review <topic | search | file> — a pile of cards in batches, a file per batch
│   │   │   └── scripts/          #   anki_review.py — the batches, the batch files, the calls of a batch, the check
│   │   ├── bim-revive/           # /bim-revive <topic> [<goal> by <date>] — a suspended topic back, a batch a day
│   │   │   └── scripts/          #   anki_revive.py — the measurement, the day's batch, its record, the check
│   │   ├── bim-routine/          # /bim-routine week | month — the upkeep routine: the other skills in order, one report
│   │   │   └── scripts/          #   anki_routine.py — the run's state, carry-over, the health score, the hand-off
│   │   ├── bim-stats/            # /bim-stats [week | month | <days>] [topic] — read-only progress report
│   │   │   └── scripts/          #   anki_stats.py — reviews, retention, card counts, the dated snapshot
│   │   ├── bim-tag/              # /bim-tag <search> — retag notes in Anki; owns the tag rules
│   │   │   └── references/       #   tag-rules.md — choosing and changing topic:: and bloom:: tags
│   │   ├── bim-topic/            # /bim-topic <topic> — create a taxonomy file in topic/, or extend one
│   │   │   └── references/       #   template.md — the structure of a taxonomy file
│   │   └── bim-write/            # Write tagged Q/A cards, compared with the deck first; owns the card-text rules
│   │       └── references/       #   card-rules.md, changing-cards.md, overlap.md, output-format.md, add-to-anki.md
│   └── settings.json             # Deny rules and the PreToolUse hook for Anki tools
│
├── assets/
│   └── bear-in-mind.jpg          # The image at the top of this README
│
├── backup/                       # Backup artifacts only
│   ├── note-types/               # Template text each bim-note-type push replaced (not committed)
│   └── anki-default-preset.json  # The Default deck-options preset (bim-preset)
│
├── docs/                         # System documentation (see below)
│
├── logs/                         # What the skills record before a change, for the undo (not committed)
│   ├── groom/                    # Undo log of bim-fix, bim-review, and bim-write, one .json per change (card text)
│   ├── retire/                   # bim-retire records: card states before a retirement
│   └── revive/                   # bim-revive records: a revival's goal and the cards of each batch
│
├── note-types/                   # Anki note type templates kept under version control
│   ├── gio/                      # Number / Picture, and reversed (two card templates, see note-type.json)
│   │   └── card-2/               #   The second card template, reversed
│   └── xbasic/                   # Extended Basic (Front / Back) — the Q/A type in daily use
│
├── reports/                      # What the skills report (not committed)
│   ├── anchor/                   # bim-anchor audit snapshots: the anchor set of the day, no card text
│   ├── quiz/                     # bim-quiz session records: cards, grades, and ratings, no card text
│   ├── review/                   # bim-review: a folder per review — README.md (progress) and a .md per batch
│   ├── revive/                   # bim-revive progress files, one <name>.md per revival
│   ├── routine/                  # bim-routine reports: YYYY-MM-DD-week|month, a .json (the run) and a .md (to read)
│   └── stats/                    # bim-stats snapshots, one YYYY-MM-DD.json per day
│
├── scripts/
│   ├── anki_mcp.py               # Shared Anki check (UP / CLOSED / NO-MCP), AnkiMCP client, collection copy, revlog
│   └── lint_taxonomy.py          # Checks topic/ files against the taxonomy template
│
├── topic/                        # One tag taxonomy per technology or domain (git.md, kafka.md, …)
│
├── .gitignore                    # Leaves out logs/, reports/, backup/note-types/, and local settings
├── .mcp.json                     # Anki MCP server (local, http://127.0.0.1:3141/)
├── CLAUDE.md                     # Guidance for Claude Code in this repository
├── LICENSE                       # MIT
└── README.md
```

---

## Making Cards

In Claude Code, send "Let's learn X" or ask for cards on a topic. The `bim-write` skill finds the matching taxonomy
in `topic/` on its own and tags each card from it. If no taxonomy covers the topic, create one first with
`/bim-topic <topic>`; a single missing tag the skill proposes itself, and adds to the file once you approve it. When
Anki is running with the AnkiMCP add-on (see [`docs/ANKI_MCP.md`](docs/ANKI_MCP.md)), the skill compares each card
with the cards you already have. A card whose fact is new is offered with Add / Skip. Where a card in Anki already
holds the fact, it proposes to improve or replace that card instead of adding a second one, or, when that card is
suspended, to bring it back into study. It checks every fact against the current documentation and warns you about
what is wrong or outdated. Without Anki, copy the cards from the chat by hand.

---

## Taxonomy Files

Each file in `topic/` is a **knowledge map**: the `topic::` tree that cards are tagged from, plus Bloom's guidance. It
holds no priorities, tiers, exams, or study purposes: those depend on the goal of each cram, and `bim-cram` works them
out on the spot. [`topic/kubernetes.md`](topic/kubernetes.md) is the reference example, and
[`template.md`](.claude/skills/bim-topic/references/template.md) the structure. Check a file with:

```
python3 scripts/lint_taxonomy.py topic/kubernetes.md   # one file, every finding
python3 scripts/lint_taxonomy.py                       # all files, summary
```

`/bim-coverage <topic>` compares a file with the cards you have: the tags with no cards or too few, the branches
whose cards stop at `bloom::remember`, and the card tags the file doesn't define. It changes nothing; its gap list
is ready to hand to `bim-write`.

---

## Documentation

| Document                                                | Description                                                                                                                                               |
|---------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------|
| [`ANKI_SKILLS.md`](docs/ANKI_SKILLS.md)                 | Playbook for the skills in Claude Code — which skill answers which need, how to call it, example sessions, what to do when something goes wrong           |
| [`ANKI_SYSTEM.md`](docs/ANKI_SYSTEM.md)                 | Tag namespaces (`topic::` `bloom::` `meta::`), `anchor`, deck structure, changing and deleting cards, leech protocol, the maintenance schedule            |
| [`ANKI_TUNING.md`](docs/ANKI_TUNING.md)                 | FSRS deck options — recommended values, the evidence behind them, diagnostic signals                                                                      |
| [`ANKI_CRAMMING.md`](docs/ANKI_CRAMMING.md)             | High-intensity exam and interview workflow — config overrides, daily routine, final 48 hours, timeline templates                                          |
| [`ANKI_TECHNICAL_BOOK.md`](docs/ANKI_TECHNICAL_BOOK.md) | Six-stage workflow for learning from technical books, with the reading annotation symbols                                                                 |
| [`ANKI_BLOOMS.md`](docs/ANKI_BLOOMS.md)                 | Bloom's taxonomy integration — `bloom::` tag convention, coverage audit, leech diagnosis                                                                  |
| [`ANKI_SEARCH.md`](docs/ANKI_SEARCH.md)                 | Search syntax, saved presets, filtered deck recipes, monthly maintenance searches                                                                         |
| [`ANKI_BEST_PRACTICES.md`](docs/ANKI_BEST_PRACTICES.md) | Habits, mental models, grading discipline, long-term maintenance                                                                                          |
| [`ANKI_MCP.md`](docs/ANKI_MCP.md)                       | Connecting Claude Code to Anki through the AnkiMCP add-on — install, configure, verify, troubleshoot                                                      |
| [`ANKI_RECOVERY.md`](docs/ANKI_RECOVERY.md)             | Abandoned deck triage and recovery — four recovery modes, and bringing a topic back in daily batches (`/bim-revive`)                                      |

`/bim-fsrs` applies [`ANKI_TUNING.md`](docs/ANKI_TUNING.md) to your reviews. `check` compares true retention with
the desired retention and reads the workload, and changes nothing. `optimize` runs Anki's optimizer and simulator on
a copy of the collection and proposes one thing: leave the settings, run Optimize in Anki, or change the desired
retention, with what the change would cost in reviews. It applies only a desired-retention change you approve, and
the preset backup (`/bim-preset`) is the undo.

`/bim-routine week` and `/bim-routine month` run the maintenance calendar of
[`ANKI_SYSTEM.md` › Refactoring Schedule](docs/ANKI_SYSTEM.md#refactoring-schedule): the stats, a health check of
the cards you reviewed or added, the anchors at risk, and for a month the FSRS settings, coverage, tag drift,
duplicates, the card templates, the topics left untouched, and the anchor audit. Each run asks before every write
and leaves a report in `reports/routine/`: wins, problems, what is carried over from the last run, next steps, and
for a month a health score out of 100. It never edits a card's text or retags: it ends by naming the `/bim-fix`
and `/bim-tag` commands for you to run.

`/bim-revive <topic>` brings a topic's suspended cards back into study after a break, a batch a day: anchors
first, then the cards that are not yet due, the overdue ones with the best remembered first, and the never-studied
ones last. The day's amount comes from your usual day of answers, and a goal with a date ("for the CKAD exam by
2027-02-01") puts that goal's areas first. It only unsuspends, only the batch you approve, and keeps a progress
file in `reports/revive/` so another day goes on where you stopped
([`ANKI_RECOVERY.md` › Bringing a Topic Back](docs/ANKI_RECOVERY.md#bringing-a-topic-back)).

`/bim-quiz [topic] [n]` is a way to study without Anki's window: Claude asks your due cards in the chat, grades
what you type against each card's Back, and says what you missed. A rating reaches Anki only when you choose one
for that card; any other answer is practice and leaves the schedule as it is. When too few cards are due, it
offers cards that are not due, as practice only. A card you keep failing is proposed for a `meta::` tag, for
`/bim-fix` ([`ANKI_SYSTEM.md` › A Quiz in the Chat](docs/ANKI_SYSTEM.md#a-quiz-in-the-chat)).
`/bim-quiz <topic> apply` goes a level up: Claude builds tasks from the cards you have already learned, each one
needing several of them at once (a command with combined flags, a config fragment, a scenario to decide), and
grades what you type. Nothing is rated, and a gap it finds becomes a proposal for a new card.

---

## Tag Namespaces at a Glance

All tags use `::` hierarchy. Every card carries 1–3 `topic::` tags and exactly one `bloom::` tag.

| Namespace  | Required  | Purpose                                                       | Example                         |
|------------|-----------|---------------------------------------------------------------|---------------------------------|
| `topic::`  | Yes       | What the card is about                                        | `topic::sql::indexes`           |
| `bloom::`  | Yes       | Cognitive level (see [`ANKI_BLOOMS.md`](docs/ANKI_BLOOMS.md)) | `bloom::understand`             |
| `meta::`   | Transient | Card health and workflow status                               | `meta::needs-split`             |
| `anchor`   | Optional  | Load-bearing card you must not forget                         | `anchor`                        |

`/bim-anchor` looks after the `anchor` cards: `lapsed` lists the ones at risk (lapsed, not recovered, past due, or
suspended) and changes nothing; `audit` checks that each is still right and still deserves the tag, and removes the
tag only where you decide.

`/bim-retire <topic>` handles knowledge that has gone out of date: an old framework version, a replaced tool. It
groups the notes by topic area, checks what is current, and recommends; you decide each group: a soft delete as
`meta::delete-candidate::obsolete`, a check against the current version (`meta::not-sure`, for `/bim-fix`), or
nothing. It records each card's flag and suspension first, so `/bim-retire undo` brings a run back as it was.

`/bim-review <topic | search | file>` goes through a big pile of cards from the first to the last: a whole topic,
a deck imported long ago, or an old file of cards. It cuts the pile into batches and writes one file per batch to
`reports/review/<name>/`, with every note AS IS / TO BE / WHY and a decision: keep, retag, rewrite, replace, or
soft-delete. An entry of an old file is shown as it is and as the card it would become, to add or to skip. You
read a file at your own pace and answer in the chat ("apply B03 except 4, 9"); nothing is written to Anki before
that. A README in the same folder tracks the batches, so a review runs over several sessions.

---

## Note Types

Each subdirectory of `note-types/` holds one Anki note type as three files, matching the three panes of Anki's card
template editor: `front.html`, `back.html`, and `styling.css`. The folder's name is the note type's name in Anki. A
`note-type.json` in the folder says otherwise: `gio` is `gio (and reversed card)` in Anki and has a second card
template, kept in `gio/card-2/`.

| Directory | Fields              | What it adds                                                        |
|-----------|---------------------|---------------------------------------------------------------------|
| `xbasic/` | `Front`, `Back`     | "Ledger" design: mono, a plain rule between question and answer     |
|           |                     | Answer-side footer: `topic::` breadcrumbs, `bloom::` and `meta::`   |
|           |                     | Trailing `[hint]` shown on its own muted line under the answer      |
|           |                     | Green top edge and label on `anchor` cards                          |
|           |                     | "NEEDS WORK" label on any card with a `meta::` tag                  |
|           |                     | Light and warm dark themes; font file `_JetBrainsMono.ttf` in media |
| `gio/`    | `Number`, `Picture` | Large centered number on the front, picture on the back             |
|           |                     | A second card template, reversed: picture first, then the number    |

The `bim-note-type` skill keeps the two sides the same, with Anki running:

- `/bim-note-type` (or `diff`) shows what differs between the files and Anki, and changes nothing.
- **Repo → Anki:** `/bim-note-type push xbasic` shows the diff and, once you approve it, writes the changed parts to
  Anki. The text it replaces is saved in `backup/note-types/` first.
- **Anki → Repo:** `/bim-note-type pull gio` writes Anki's text into the files, for you to review and commit.

It changes template text only: it never creates a note type and never adds, removes, or renames a card template or a
field. Without Claude Code, paste each file into its pane by hand (`Tools → Manage Note Types → select type → Cards`).

The repository is the source of truth: never leave a template change only in Anki.
