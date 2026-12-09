# ANKI_SKILLS.md

> A playbook for the bim skills in Claude Code — which skill answers which need, how to call it, and what a session
> looks like, with examples. It holds no rules of its own: each skill's `SKILL.md` and
> [`ANKI_SYSTEM.md`](ANKI_SYSTEM.md) define what this document only shows.

---

## Table of Contents

- [How the Skills Work](#how-the-skills-work)
- [The Skills at a Glance](#the-skills-at-a-glance)
- [Which Skill Do I Need?](#which-skill-do-i-need)
- [Learn](#learn)
    - [`bim-topic` — Map a Topic](#bim-topic--map-a-topic)
    - [`bim-write` — Write Cards](#bim-write--write-cards)
    - [`bim-coverage` — Find the Gaps](#bim-coverage--find-the-gaps)
- [Drill](#drill)
    - [`bim-cram` — Build a Drill Deck](#bim-cram--build-a-drill-deck)
- [Maintain](#maintain)
    - [`bim-check` — Find Problems](#bim-check--find-problems)
    - [`bim-fix` — Fix Tagged Cards](#bim-fix--fix-tagged-cards)
    - [`bim-tag` — Retag Notes](#bim-tag--retag-notes)
    - [`bim-anchor` — Look After the Anchors](#bim-anchor--look-after-the-anchors)
    - [`bim-retire` — Retire Out-of-Date Knowledge](#bim-retire--retire-out-of-date-knowledge)
- [Measure and Tune](#measure-and-tune)
    - [`bim-stats` — Study Progress](#bim-stats--study-progress)
    - [`bim-fsrs` — Scheduler Settings](#bim-fsrs--scheduler-settings)
    - [`bim-preset` — Deck Options Backup](#bim-preset--deck-options-backup)
- [Templates](#templates)
    - [`bim-note-type` — Card Templates](#bim-note-type--card-templates)
- [The Routine](#the-routine)
    - [`bim-routine` — Weekly and Monthly Upkeep](#bim-routine--weekly-and-monthly-upkeep)
- [Worked Sessions](#worked-sessions)
    - [Start a New Topic](#start-a-new-topic)
    - [Learn From a Book Chapter](#learn-from-a-book-chapter)
    - [Prepare for an Exam](#prepare-for-an-exam)
    - [The Weekly Half Hour](#the-weekly-half-hour)
    - [A Card That Keeps Failing](#a-card-that-keeps-failing)
    - [A Framework Moved to a New Major Version](#a-framework-moved-to-a-new-major-version)
- [When Something Goes Wrong](#when-something-goes-wrong)

---

## How the Skills Work

A skill is a set of instructions in `.claude/skills/<name>/SKILL.md`. Claude Code loads them when you start `claude`
in this repository, so there is nothing to install. Type `/bim` in the prompt to list them.

**Two ways to start one.**

- **A slash command**, with its arguments after the name: `/bim-cram kafka`, `/bim-stats month`.
- **A plain request.** Claude picks the skill whose description fits: "Let's learn Kafka consumer groups" starts
  `bim-write`, and "how are my anchors doing?" starts `bim-anchor`. `bim-fix` and `bim-tag` are the exception: they
  change notes that already exist, so they start only when you type the command.

**Most skills need Anki running**, with the AnkiMCP add-on ([`ANKI_MCP.md`](ANKI_MCP.md)). A skill checks this as it
loads and says what to do when it can't reach Anki. To check it yourself:

```bash
python3 scripts/anki_mcp.py check    # ANKI UP, ANKI CLOSED, or ANKI NO-MCP, and what to do next
```

**Every change asks first.** Nothing is written to a note that exists until you approve it
([`ANKI_SYSTEM.md` › Changing Cards](ANKI_SYSTEM.md#changing-cards)). The question depends on the change:

| The change               | What you see                                    | Your answers                         |
|--------------------------|-------------------------------------------------|--------------------------------------|
| New cards                | Each card, front and back                       | Add, Skip                            |
| The text of a card       | AS IS, TO BE, and WHY, one note at a time       | Apply, Refine, Skip                  |
| Tags on a batch of notes | One table: note, tags removed, tags added       | Apply all, Review one by one, Cancel |
| A cram deck              | The plan: tiers, card counts, the deck's search | Create, Cancel                       |
| A card template          | The diff between Anki and the repo              | Push, Cancel                         |

Every question also has an **Other** field. Type there to change the plan instead of choosing: "move the storage
tags to tier 1", "make the question shorter".

**Skills hand work to each other through you.** A skill ends by naming the next command, such as
`/bim-fix tag:meta::needs-layout` or `/bim-tag nid:<ids>`. It doesn't start it. Copy the line and run it when you
are ready.

**What no skill does.** No skill deletes a note: a card that should go is soft-deleted (tagged
`meta::delete-candidate::<reason>`, flagged red, and suspended), and you delete it by hand
([`ANKI_SYSTEM.md` › Deleting Cards](ANKI_SYSTEM.md#deleting-cards)). No skill syncs with AnkiWeb, and none stores a
priority on a card or in `topic/`.

---

## The Skills at a Glance

| Skill           | Call it with                                        | What it does                                             | What it changes in Anki                                    |
|-----------------|-----------------------------------------------------|----------------------------------------------------------|------------------------------------------------------------|
| `bim-topic`     | `/bim-topic <topic> [--covers <exam>]`              | Creates or extends a topic's tag taxonomy in `topic/`    | Nothing (it edits `topic/`)                                |
| `bim-write`     | "Let's learn …", or any request for cards           | Writes tagged Q/A cards, compared with your deck first   | Adds the cards you choose; a `meta::` tag or soft delete   |
| `bim-coverage`  | `/bim-coverage <topic> [area] [goal]`               | Compares a topic's map with its cards: the gap list      | Nothing                                                    |
| `bim-cram`      | `/bim-cram <topic and/or goal>`                     | Builds a drill deck that doesn't reschedule              | `#cram-*` filtered decks only                              |
| `bim-check`     | `/bim-check [search]`                               | Finds card problems, duplicates, and leeches             | `meta::` tags; soft-deletes duplicates                     |
| `bim-fix`       | `/bim-fix [meta tag, search, or note ID]`           | Fixes the cards that carry a `meta::` tag, one at a time | Card text (the card is reset), tags, a move into `default` |
| `bim-tag`       | `/bim-tag <search>`                                 | Renames tags in bulk, or re-reads notes and retags them  | Tags only                                                  |
| `bim-anchor`    | `/bim-anchor [lapsed or audit]`                     | Lists the `anchor` cards at risk; audits the anchor set  | `audit`: `meta::` tags, and `anchor` removed               |
| `bim-retire`    | `/bim-retire <topic or source>`, `/bim-retire undo` | Retires out-of-date knowledge a group at a time          | Tags, flags, and suspension                                |
| `bim-stats`     | `/bim-stats [week, month, or days] [topic]`         | Reports reviews, retention, time, and the `meta::` queue | Nothing                                                    |
| `bim-fsrs`      | `/bim-fsrs [check or optimize]`                     | Checks the FSRS settings against your reviews            | `optimize`: the desired retention only                     |
| `bim-preset`    | `/bim-preset diff`, `backup`, or `restore`          | Backs up and restores the `Default` deck-options preset  | `restore`: the preset, with Anki closed                    |
| `bim-note-type` | `/bim-note-type [diff, push, or pull] [type]`       | Keeps the card templates in `note-types/` and Anki equal | `push`: template text and styling                          |
| `bim-routine`   | `/bim-routine week`, `/bim-routine month`           | Runs the weekly or monthly upkeep and writes one report  | Nothing itself; three of its steps ask and write           |

Without Anki: `bim-topic` works on files only, `bim-write` shows its cards for you to copy by hand, and `bim-cram`
can give you the search to paste into Anki ("by hand"). `bim-preset` reads the collection file itself, and its
`restore` needs Anki closed. Every other skill stops and asks you to start Anki.

---

## Which Skill Do I Need?

| I want to…                                         | Run                                                            |
|----------------------------------------------------|----------------------------------------------------------------|
| Learn something new                                | "Let's learn `<topic>`"                                        |
| Make cards from a chapter, a doc page, or my notes | Paste it, then "turn this into cards"                          |
| Start a topic that has no file in `topic/`         | `/bim-topic <topic>`                                           |
| Add one tag that a topic's file lacks              | Approve the leaf `bim-write` proposes, or `/bim-topic <topic>` |
| Make a topic's map cover an exam's objectives      | `/bim-topic <topic> --covers <exam>`                           |
| See what a topic still lacks                       | `/bim-coverage <topic>`                                        |
| Drill for an exam, an interview, or a project      | `/bim-cram <goal>`                                             |
| Drill every card of a topic, or my anchors         | `/bim-cram all <topic> cards`, `/bim-cram all my anchor cards` |
| Spread a big drill evenly over a few days          | `/bim-cram all <topic> cards in 3 batches`                     |
| Find broken, duplicate, or look-alike cards        | `/bim-check`                                                   |
| Deal with a leech                                  | `/bim-check tag:leech`, then `/bim-fix`                        |
| Fix a card's text                                  | Tag it `meta::…` in Anki, then `/bim-fix nid:<id>`             |
| Take back a fix                                    | `/bim-fix undo <note ID>`                                      |
| Move cards to other tags                           | `/bim-tag <search>`                                            |
| Know whether my must-know cards are slipping       | `/bim-anchor`                                                  |
| Clear out a framework version or a book edition    | `/bim-retire <topic or source>`                                |
| See how the week or the month went                 | `/bim-stats`, `/bim-stats month`                               |
| Know whether my FSRS settings are right            | `/bim-fsrs`                                                    |
| Undo a change to the deck options                  | `/bim-preset restore`                                          |
| Change how cards look                              | Edit `note-types/`, then `/bim-note-type push`                 |
| Do the regular upkeep                              | `/bim-routine week`, `/bim-routine month`                      |

How the skills connect:

```
/bim-topic ──► bim-write ──► your reviews ──► /bim-check ──► /bim-fix
 the map        new cards     in Anki          meta:: tags     approved fixes

/bim-coverage   what to write next      /bim-cram    a drill for a goal
/bim-tag        cards on wrong tags     /bim-retire  knowledge that went out of date
/bim-stats, /bim-fsrs, /bim-anchor      how it is going
/bim-routine    all of the above, in order, once a week and once a month
```

The note IDs, counts, and cards in the examples below are made up.

---

## Learn

### `bim-topic` — Map a Topic

Use it before the first cards on a topic, or when an exam or syllabus has to be covered. It writes one file in
`topic/`: the `topic::` tags that cards may use. It never touches cards.

```
/bim-topic grpc                        # a new file, topic/grpc.md
/bim-topic kubernetes --covers CKAD    # adds the missing leaves for the exam; creates no file
```

1. It checks that no file covers the topic already. If one does, it offers to extend that file.
2. If the scope is unclear, it asks one question: what you want to be able to do with the topic.
3. It checks the current official documentation, drafts the map, and runs the linter on it.
4. It reports the file, the root, and the number of tags.

It records no exam and no priority in the file: `bim-cram` works those out per goal.

A single leaf doesn't need a run of its own: when a card needs a tag the file lacks, `bim-write` proposes the leaf
with its batch and adds it once you approve it. A new area, or more than five leaves, is a `/bim-topic` run.

### `bim-write` — Write Cards

Use it for every new card. It finds the taxonomy on its own, checks version-dependent facts in the official
documentation, and tags each card with `topic::`, `source::`, and `bloom::`.

```
Let's learn Kafka consumer groups
make cards on git interactive rebase
<a pasted passage>  cards for this, source::book::kleppmann::ddia
rewrite #4                             # one card of the batch again; also "make it compact", "another variant"
```

Steer a batch by adding lines to the request:

```
Let's learn PostgreSQL index types
Target card count: ~10
Focus on: when the planner skips an index
Source: source::docs::postgres
```

Each card comes in the chat as a block, with the HTML that Anki will store:

```
Q: In Git, which exact command starts an interactive rebase of the last 3 commits?
A: <code>git rebase -i HEAD~3</code> [-i = "interactive"]
Tags: topic::git::rewrite::interactive-rebase source::docs::git bloom::remember
```

With Anki running, it compares every card with the cards already in `default` before it shows the batch, and adds
a card only when no card tests its fact yet
([`ANKI_SYSTEM.md` › New Cards Against the Deck](ANKI_SYSTEM.md#new-cards-against-the-deck)):

| It says      | Meaning                                                     | What you can answer                                              |
|--------------|-------------------------------------------------------------|------------------------------------------------------------------|
| New          | No card tests this fact                                     | **Add**, **Skip**                                                |
| Another side | A card is on the same subject and tests something else      | **Add**, **Skip**                                                |
| Duplicate    | A card already tests it, as well or better                  | Nothing; "add 7 anyway" if you disagree                          |
| Enhance      | A card tests it and lacks the new card's example or context | **Queue the fix**, **Add as a new card anyway**, **Skip**        |
| Replace      | A card tests it badly, and the new one is better            | **Add and retire the old card**, **Add and keep both**, **Skip** |
| Merge        | The new card and an old one each hold a piece of one fact   | As Enhance or Replace, whichever card is the base                |
| Split first  | An old card holds several facts, this one among them        | **Queue the fix**, **Add as a new card anyway**, **Skip**        |

A card that overlaps one in Anki is shown with it, in the chat and in the dialog. **Queue the fix** tags the old
card (`meta::needs-example`, `meta::needs-context`, `meta::needs-split`, …) and changes nothing else: run
`/bim-fix nid:<id>` in the same conversation and the new card is where its TO BE starts. The fix resets that card.
**Add and retire the old card** soft-deletes it as `superseded` once the new card is in.

Then one question per card. The cards you add go to the `default` deck as `xbasic` notes. Read each card as a
reviewer before you add it: the comparison catches a repeated fact, and this dialog is the gate for everything else
([`ANKI_TECHNICAL_BOOK.md` › Approve Each Card](ANKI_TECHNICAL_BOOK.md#approve-each-card)).

- If your request holds a wrong or outdated fact, it says so before the cards and writes them on the correct one.
- If no file in `topic/` covers the material, it says so and names `/bim-topic <topic>`. It never invents a tag.
- If a file covers the material and lacks one tag a card needs, it proposes the leaf (the tag, its comment, the
  section) and asks **Add the leaf** or **Use the parent tag**. On Add it writes that one line to the file and runs
  the linter; you commit the change.
- It doesn't change the text of a note that is already in Anki. For that, it points to `/bim-fix nid:<id>`.
- Without Anki, the cards are not compared, and it says so; a leaf is still proposed.

### `bim-coverage` — Find the Gaps

Use it to decide what to write next, or to see whether a topic's cards stop at recall. It is read-only.

```
/bim-coverage kafka
/bim-coverage k8s network              # one branch or area of the map, tag by tag
/bim-coverage kubernetes CKA exam      # a goal changes how the Bloom's numbers are read
```

The report gives the cards per area, then a ranked gap list. Its last column is a request you can paste for
`bim-write`:

| #   | Tag(s)                             | What is missing                  | To fill it                           |
|-----|------------------------------------|----------------------------------|--------------------------------------|
| 1   | `topic::k8s::network::gateway-api` | no cards: Gateway, HTTPRoute     | "Let's learn the Gateway API"        |
| 2   | `topic::k8s::arch::node`           | 18 cards, none at apply or above | "Scenario cards on kubelet failures" |

It also lists map upkeep: tags with 10 or more cards (`/bim-topic` adds leaves below them), and card tags the file
doesn't define (`/bim-tag` moves the cards, or `/bim-topic` adds the tag).

---

## Drill

### `bim-cram` — Build a Drill Deck

Use it before an exam, an interview, or a task, or for a full pass over a topic. It builds one filtered deck named
`#cram-<slug>` that **doesn't reschedule**: your answers in it leave every card's real interval as it was.

```
/bim-cram CKAD exam, 10 days left
/bim-cram backend interview at a fintech: python + sql + http
/bim-cram kafka                        # no goal given: it asks what the drill is for
/bim-cram CKAD exam tier1 weak         # only the top tier, the cards you fail most first
/bim-cram all kubernetes cards         # the whole topic, no tiers
/bim-cram kafka anchor cards           # one topic's anchors
/bim-cram all my anchor cards          # every anchor: #cram-anchor
/bim-cram all git cards in 3 batches   # three even decks that share no card: #cram-git-1 … -3
/bim-cram CKAD exam, 100 per batch     # as many even decks as that takes, tier 1 in the first ones
```

1. From the goal, it sorts the topic's tags into tier 1 (what the goal tests most), tier 2, and out. For a named
   exam it reads the current official exam guide.
2. It shows the plan: the tiers with card counts, any gaps (exam objectives with no tag or no cards), the deck
   name, and the search.
3. You answer **Create** or **Cancel**, or type changes in Other.
4. It creates the deck and tells you how to drill.

In the deck, Good sends a card home and Again keeps it in the drill. Keep doing your normal reviews: the drill
doesn't replace them. When the session ends, ask Claude to empty the deck (to drill the same goal again later) or
to delete it (the goal is done); both return every card home with its schedule untouched. The cram routine itself
is in [`ANKI_CRAMMING.md`](ANKI_CRAMMING.md).

**Batches.** With `in <n> batches` or `<n> per batch`, it creates one deck per batch, all at once, even in size and
with no card in two of them. Drill one deck a day, in order, and ask Claude to delete each when it is done. Never
rebuild a batch deck: the cards of a finished batch are back home, and a rebuild can pull them again. Cards in a
waiting batch miss their normal reviews until you reach it, so keep the batches few.

---

## Maintain

Card problems travel through one queue, the `meta::` tags
([`ANKI_SYSTEM.md` › `meta::` Tag Taxonomy](ANKI_SYSTEM.md#meta-tag-taxonomy)). `bim-check` puts cards in it,
`bim-fix` takes them out. You can also put a card in it yourself: add the tag in Anki's browser.

### `bim-check` — Find Problems

Use it for a health check, for duplicates, or for a leech's diagnosis. It never edits a card's text.

```
/bim-check                             # the whole default deck
/bim-check tag:leech                   # diagnose the leeches
/bim-check "tag:topic::kafka"          # one topic
/bim-check deck:default added:7        # this week's new cards
```

1. Its script checks every note in the scope: required tags, layout, length, duplicates, look-alikes, leeches.
2. Claude reads the flagged cards and proposes a `meta::` tag for each real problem, for at most 25 notes a run.
3. You see one table (note, front, finding, tag added), and a separate table for duplicates to soft-delete. Answer
   **Apply all**, **Review one by one**, or **Cancel**.
4. It ends with the next commands: `/bim-fix` for the new tags, `/bim-tag nid:<ids>` for wrong `topic::` or
   `bloom::` tags.

### `bim-fix` — Fix Tagged Cards

Use it to work down the `meta::` queue. It is the only skill that changes the text of a card in Anki, and it starts
only when you type it.

```
/bim-fix                               # counts the queue per tag and asks where to start
/bim-fix needs-layout                  # one kind of problem
/bim-fix deck:default tag:topic::git*  # the queued notes of one topic
/bim-fix nid:1712345678901             # one note
/bim-fix undo 1712345678901            # put a note back as it was before a fix
```

For each note it shows the stored text, the proposed text, and the reason:

```
Note 1712345678901 · default · xbasic · active · meta::needs-context

AS IS
Q: What does <code>--autosquash</code> do?
A: Moves fixup! commits next to their targets
Tags: bloom::understand meta::needs-context source::docs::git topic::git::branching::rebase

TO BE
Q: In Git, what does <code>git rebase -i --autosquash</code> do with commits named <code>fixup! …</code>?
A: Moves each one under the commit it fixes
Tags: − meta::needs-context
Also: reset · cost 1 (budget left 6)

WHY: the front named no tool and no setting, so the card didn't stand alone in a mixed review.
```

Answer **Apply**, **Refine** (say what to change, and it shows the note again), or **Skip**.

- **A fix resets the card.** Any change to Front or Back makes the card new again, so each fix adds learning
  reviews. Tag-only fixes keep the schedule.
- **A daily budget** limits how many cards it resets in one day, from your usual review load. When the budget is
  spent, it stops and says what is left. The budget renews the next day
  ([`ANKI_SYSTEM.md` › Changing Cards](ANKI_SYSTEM.md#changing-cards)).
- **An undo log.** The state before each fix is saved in `backup/groom-log/`, and `/bim-fix undo <note ID>` writes
  it back after you approve it.

### `bim-tag` — Retag Notes

Use it when cards sit on the wrong tags. It changes tags only, and starts only when you type it. Give it an Anki
search, and say what you want in the same message:

```
/bim-tag tag:topic::spring-retry::*    rename to topic::spring::retry::*
/bim-tag deck:default added:7          re-read these and assign topic:: and bloom:: tags
/bim-tag nid:1712345678901,1712345678902
```

- **Rename** moves one tag or subtree to another without reading the cards.
- **Reassign** reads each note's front and back and chooses new `topic::` and `bloom::` tags from the taxonomy.

It shows one preview table, then **Apply all**, **Review one by one**, or **Cancel**. With more than 100 matches it
asks you to narrow the search. A target tag must exist in `topic/`: if it doesn't, run `/bim-topic` first.

### `bim-anchor` — Look After the Anchors

`anchor` marks the short list of cards you can't afford to forget
([`ANKI_SYSTEM.md` › anchor](ANKI_SYSTEM.md#anchor)). You add the tag by hand in Anki. No skill adds it.

```
/bim-anchor                            # lapsed: the anchors at risk in the last 7 days, read-only
/bim-anchor lapsed 14 git              # a 14-day window, one topic
/bim-anchor audit                      # reads every anchor: right, current, still worth the tag?
```

`lapsed` lists the anchors answered Again, lapsed and not recovered, lapsing repeatedly, or past due, and says how
many are suspended. `audit` checks each anchor against the current documentation and shows two tables with two
separate questions: fixes to queue (`meta::` tags), and notes to lose `anchor`. A removal never rides along with
the fixes.

### `bim-retire` — Retire Out-of-Date Knowledge

Use it when you know something was replaced: a framework's major version, a book's edition, a tool.

```
/bim-retire spring                         # a topic, grouped by source
/bim-retire topic::spring::security        # one branch
/bim-retire source::book::kleppmann::ddia  # a source, grouped by topic area
/bim-retire undo                           # bring a run back
```

1. It groups the notes, checks what is current in the official source, and reads a sample of each group.
2. It recommends one decision per group, and you decide:

   | Decision   | When                                    | What happens                                           |
   |------------|-----------------------------------------|--------------------------------------------------------|
   | `obsolete` | The thing is gone or replaced           | The soft delete, as `meta::delete-candidate::obsolete` |
   | `not-sure` | It still exists; details may have moved | `meta::not-sure`: `/bim-fix` checks each card          |
   | `keep`     | It doesn't depend on the version        | Nothing                                                |

3. It previews the exact notes and asks **Apply**, **Review one by one**, or **Cancel**.
4. It records every card's flag and suspension in `backup/retire-log/` before the first write, so
   `/bim-retire undo` brings the run back exactly.

`anchor` notes never follow their group: they are listed apart and get their own decision.

---

## Measure and Tune

### `bim-stats` — Study Progress

Read-only. The numbers match Anki's own Stats screen for the `default` deck.

```
/bim-stats                             # the last 7 days against the 7 before
/bim-stats month
/bim-stats 90                          # any number of days
/bim-stats month kafka                 # one topic, one level deeper
```

The report covers reviews, true retention, lapses, time, new and mature cards, leeches, and the `meta::` queue, by
topic and by Bloom's level, and ends with one to three suggested commands. A run over the whole deck saves a
snapshot in `reports/stats/` for later comparison.

### `bim-fsrs` — Scheduler Settings

```
/bim-fsrs                              # check: read-only
/bim-fsrs optimize                     # a dry run of Anki's optimizer and simulator, then one proposal
```

`check` compares true retention with the desired retention and reads the workload. `optimize` ends in one of:
leave everything, hold, run Optimize in Anki yourself, or change the desired retention. Only the last is applied
by the skill, after you approve it and only when the preset backup matches Anki. "Change nothing" is a normal
result. The settings themselves are explained in [`ANKI_TUNING.md`](ANKI_TUNING.md).

### `bim-preset` — Deck Options Backup

```
/bim-preset diff                       # what changed in the Default preset since the backup
/bim-preset backup                     # refresh backup/anki-default-preset.json, after you agree
/bim-preset restore                    # put the backup back: you quit Anki first
```

Refresh the backup after you change a deck option on purpose. Restore it to undo a change, including one that
`bim-fsrs` made.

---

## Templates

### `bim-note-type` — Card Templates

The repo is the source of truth for the templates in `note-types/`. A change starts in the files.

```
/bim-note-type                         # diff: what differs between the repo and Anki
/bim-note-type push xbasic             # repo → Anki, after you approve the diff
/bim-note-type pull gio                # Anki → repo files, to review and commit
```

To change how cards look, ask for the change ("make the hint line smaller on xbasic"): Claude edits the files and
then pushes them through this skill. It changes template text and styling only, never a note, a field, or the
structure of a note type. If you edited a template in Anki, `pull` brings it into the repo.

---

## The Routine

### `bim-routine` — Weekly and Monthly Upkeep

Use it instead of running the maintenance skills one by one. It follows
[`ANKI_SYSTEM.md` › Refactoring Schedule](ANKI_SYSTEM.md#refactoring-schedule) and writes one report to
`reports/routine/`.

```
/bim-routine week                      # 20–30 minutes
/bim-routine month                     # 45–60 minutes; includes the week's steps
/bim-routine month skip audit          # short of time: drop the longest step
```

- **`week`**: the week's stats, a health check of the cards reviewed or added this week, the anchors at risk, and
  the report: wins, problems, what is carried over from the last run, and next steps.
- **`month`**: the week's steps, then the month's stats, the preset backup and the FSRS settings, coverage of the
  topics studied, tag drift, duplicates among the month's new cards, the card templates, the topics left untouched,
  the anchor audit, and a report with a health score out of 100.

It stops at each step that could write (the health check, the FSRS proposal, the anchor audit) and asks that
skill's own question. A step you decline is recorded as skipped and carried over to the next report. It never
starts `/bim-fix` or `/bim-tag`. It ends with the lines for you to run:

```
Yours to run (the routine can't start these):
  /bim-fix nid:<ids>    the 3 oldest of 60 queued notes in default · budget today: 7 reset(s)
  /bim-tag nid:<ids>    2 note(s) of this week lack a required tag or carry a wrong one
Report: reports/routine/2026-12-06-week.md
```

If you stop halfway, run the same command again the same day: it goes on from where it stopped.

---

## Worked Sessions

### Start a New Topic

```
/bim-topic grpc
Let's learn gRPC streaming             # add the cards you want
/bim-coverage grpc                     # a few weeks later: what is still missing?
```

### Learn From a Book Chapter

```
Let's learn <the chapter's ideas, from your notes file>
Source: source::book::kleppmann::ddia
```

The full workflow, from reading to consolidation, is in [`ANKI_TECHNICAL_BOOK.md`](ANKI_TECHNICAL_BOOK.md).

### Prepare for an Exam

```
/bim-topic kubernetes --covers CKAD    # every exam objective gets a tag
/bim-coverage kubernetes CKAD exam     # which objectives have no cards
Let's learn <each gap>                 # fill them
/bim-cram CKAD exam, 10 days left      # the drill deck: #cram-ckad
/bim-cram CKAD exam tier1              # the last two days: tier 1 only
```

After the exam, ask Claude to delete `#cram-ckad`. The timeline around these commands is in
[`ANKI_CRAMMING.md` › Cram Timeline Templates](ANKI_CRAMMING.md#cram-timeline-templates).

### The Weekly Half Hour

```
/bim-routine week
/bim-fix nid:<ids>                     # the line the report ends with, within today's budget
/bim-tag nid:<ids>                     # only when the report names notes
```

Then browse `tag:meta::delete-candidate` in Anki and delete or keep each note.

### A Card That Keeps Failing

```
/bim-check tag:leech                   # picks the meta:: tag by the Leech Protocol, lists look-alikes
/bim-fix nid:<id>                      # rewrite, split, or add context; you approve the new text
```

When the cause is a missing prerequisite, `bim-check` proposes no tag and tells you which foundation cards to
write with `bim-write`.

### A Framework Moved to a New Major Version

```
/bim-retire spring                     # decide each group: obsolete, not-sure, or keep
/bim-fix "tag:meta::not-sure tag:topic::spring"    # check the queued cards, a few a day
Let's learn <what the new version changed>
/bim-topic spring                      # with the list the retire report gives: new leaves, the Version line
```

---

## When Something Goes Wrong

| What you see                                      | What to do                                                                                                                                |
|---------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------|
| `ANKI CLOSED`                                     | Start Anki and run the command again                                                                                                      |
| `ANKI NO-MCP`                                     | The add-on's server doesn't answer: [`ANKI_MCP.md` › Troubleshooting](ANKI_MCP.md#troubleshooting)                                        |
| `ANKI UP`, but the Anki tools don't load          | Reconnect `anki` from `/mcp`                                                                                                              |
| A skill says no file in `topic/` covers the topic | `/bim-topic <topic>`, then ask again                                                                                                      |
| `bim-write` says a card is already in Anki        | Read the two cards it shows. Agree, queue the fix it proposes, or say "add <n> anyway"                                                    |
| `bim-write` says the cards were not compared      | Anki wasn't reachable. Start it and ask again, or run `/bim-check` after adding the cards by hand                                         |
| `bim-fix` says the budget is 0                    | Come back tomorrow, or do the work that resets nothing: tag fixes, soft deletes                                                           |
| A fix reports success but the card didn't change  | The note is open in Anki's Browse window: deselect it, then retry                                                                         |
| A cram deck holds fewer cards than the plan       | Another filtered deck holds them: empty or delete that deck, then rebuild (a batch set: delete it and ask for the batches again)        |
| `The token doesn't match` on a template push      | A file or Anki changed after the diff: Claude runs the diff again and asks again                                                          |
| `pass --profile`                                  | More than one Anki profile has a collection: say which one                                                                                |
| A tool call was denied                            | The guard blocks destructive calls on purpose: [`ANKI_MCP.md` › Destructive tools are blocked](ANKI_MCP.md#destructive-tools-are-blocked) |
| A skill proposed something you don't want         | Cancel, or type what you want in Other. Nothing is written before you approve                                                             |
