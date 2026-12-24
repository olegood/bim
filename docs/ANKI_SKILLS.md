# ANKI_SKILLS.md

> The playbook of bim, a skill library built around Anki — which skill answers which need, how to call it in Claude
> Code, and what a session looks like, with examples. It holds no rules of its own: each skill's `SKILL.md` and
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
    - [`bim-quiz` — Quiz in the Chat](#bim-quiz--quiz-in-the-chat)
- [Maintain](#maintain)
    - [`bim-check` — Find Problems](#bim-check--find-problems)
    - [`bim-fix` — Fix Tagged Cards](#bim-fix--fix-tagged-cards)
    - [`bim-tag` — Retag Notes](#bim-tag--retag-notes)
    - [`bim-anchor` — Look After the Anchors](#bim-anchor--look-after-the-anchors)
    - [`bim-retire` — Retire Out-of-Date Knowledge](#bim-retire--retire-out-of-date-knowledge)
    - [`bim-review` — Review a Pile in Batches](#bim-review--review-a-pile-in-batches)
    - [`bim-revive` — Bring a Topic Back](#bim-revive--bring-a-topic-back)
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
    - [Clean Up a Whole Topic](#clean-up-a-whole-topic)
    - [Cards From an Old File](#cards-from-an-old-file)
    - [Back to a Topic After a Break](#back-to-a-topic-after-a-break)
    - [Reviews Without Anki's Window](#reviews-without-ankis-window)
    - [From Recall to Use](#from-recall-to-use)
- [When Something Goes Wrong](#when-something-goes-wrong)

---

## How the Skills Work

The library is the set of skills in `.claude/skills/`. A skill is a set of instructions for one job
(`.claude/skills/<name>/SKILL.md`), with the rules and the scripts that job needs beside it. Claude Code loads the
skills when you start `claude` in this repository, so there is nothing to install. Type `/bim` in the prompt to list
them.

**Two ways to start one.**

- **A slash command**, with its arguments after the name: `/bim-cram kafka`, `/bim-stats month`.
- **A plain request.** Claude picks the skill whose description fits: "Let's learn Kafka consumer groups" starts
  `bim-write`, and "how are my anchors doing?" starts `bim-anchor`. `bim-fix`, `bim-tag`, and `bim-review` are the
  exception: they change notes that already exist, so they start only when you type the command.

**Most skills need Anki running**, with the AnkiMCP add-on ([`ANKI_MCP.md`](ANKI_MCP.md)). A skill checks this as it
loads and says what to do when it can't reach Anki. To check it yourself:

```bash
python3 scripts/anki_mcp.py check    # ANKI UP, ANKI CLOSED, or ANKI NO-MCP, and what to do next
```

**Every change asks first.** Nothing is written to a note that exists until you approve it
([`ANKI_SYSTEM.md` › Changing Cards](ANKI_SYSTEM.md#changing-cards)). The question depends on the change:

| The change                 | What you see                                    | Your answers                         |
|----------------------------|-------------------------------------------------|--------------------------------------|
| New cards                  | Each card, front and back                       | Add, Skip                            |
| The text of a card         | AS IS, TO BE, and WHY, one note at a time       | Apply, Refine, Skip                  |
| Tags on a batch of notes   | One table: note, tags removed, tags added       | Apply all, Review one by one, Cancel |
| A batch of a card review   | A file: every note AS IS, TO BE, and WHY        | "apply B03 except 4, 9", in the chat |
| A cram deck                | The plan: tiers, card counts, the deck's search | Create, Cancel                       |
| A day's batch of a revival | The cards that come back today, and their cost  | Bring back, Cancel                   |
| A rating in a quiz         | The Back, what you missed, a suggested rating   | Again, Hard, Good, Don't record      |
| A card template            | The diff between Anki and the repo              | Push, Cancel                         |

Every question also has an **Other** field. Type there to change the plan instead of choosing: "move the storage
tags to tier 1", "make the question shorter". A batch of `bim-review` has no dialog: you read its file and answer
in the chat, in your own words.

**Skills hand work to each other through you.** A skill ends by naming the next command, such as
`/bim-fix tag:meta::needs-layout` or `/bim-tag nid:<ids>`. It doesn't start it. Copy the line and run it when you
are ready. `bim-routine` is the exception: it runs the steps of the weekly or the monthly list in order, and stops
at each one that could write.

**What no skill does.** No skill deletes a note: a card that should go is soft-deleted (tagged
`meta::delete-candidate::<reason>`, flagged red, and suspended), and you delete it by hand
([`ANKI_SYSTEM.md` › Deleting Cards](ANKI_SYSTEM.md#deleting-cards)). No skill syncs with AnkiWeb, and none stores a
priority on a card or in `topic/`.

---

## The Skills at a Glance

| Skill           | Call it with                                   | What it does                                             | What it changes in Anki                                                                                           |
|-----------------|------------------------------------------------|----------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------|
| `bim-topic`     | `/bim-topic <topic> [--covers <exam>]`         | Creates or extends a topic's tag taxonomy in `topic/`    | Nothing (it edits `topic/`)                                                                                       |
| `bim-write`     | "Let's learn …", or any request for cards      | Writes tagged Q/A cards, compared with your deck first   | Adds the cards you choose; brings suspended ones back, rewritten if you approve it; a `meta::` tag or soft delete |
| `bim-coverage`  | `/bim-coverage <topic> [area] [goal]`          | Compares a topic's map with its cards: the gap list      | Nothing                                                                                                           |
| `bim-cram`      | `/bim-cram <topic and/or goal>`                | Builds a drill deck that doesn't reschedule              | `#cram-*` filtered decks only                                                                                     |
| `bim-quiz`      | `/bim-quiz [topic] [n] [practice or apply]`    | Asks your due cards in the chat, or sets tasks from them | The rating you choose for a card; `meta::` tags                                                                   |
| `bim-check`     | `/bim-check [search]`                          | Finds card problems, duplicates, and leeches             | `meta::` tags; soft-deletes duplicates                                                                            |
| `bim-fix`       | `/bim-fix [meta tag, search, or note ID]`      | Fixes the cards that carry a `meta::` tag, one at a time | Card text (the card is reset), tags, a move into `default`                                                        |
| `bim-tag`       | `/bim-tag <search>`                            | Renames tags in bulk, or re-reads notes and retags them  | Tags only                                                                                                         |
| `bim-anchor`    | `/bim-anchor [lapsed or audit]`                | Lists the `anchor` cards at risk; audits the anchor set  | `audit`: `meta::` tags, and `anchor` removed                                                                      |
| `bim-retire`    | `/bim-retire <topic>`, `/bim-retire undo`      | Retires out-of-date knowledge a group at a time          | Tags, flags, and suspension                                                                                       |
| `bim-review`    | `/bim-review <topic, search, file, or review>` | Goes through a pile of cards in batches, a file each     | Card text (reset), tags, soft deletes, new notes                                                                  |
| `bim-revive`    | `/bim-revive <topic> [<goal> by <date>]`       | Brings a topic's suspended cards back, a batch a day     | Suspension only: the day's batch, after you approve it                                                            |
| `bim-stats`     | `/bim-stats [week, month, or days] [topic]`    | Reports reviews, retention, time, and the `meta::` queue | Nothing                                                                                                           |
| `bim-fsrs`      | `/bim-fsrs [check or optimize]`                | Checks the FSRS settings against your reviews            | `optimize`: the desired retention only                                                                            |
| `bim-preset`    | `/bim-preset diff`, `dump`, or `restore`       | Backs up and restores the `Default` deck-options preset  | `restore`: the preset, with Anki closed                                                                           |
| `bim-note-type` | `/bim-note-type [diff, push, or pull] [type]`  | Keeps the card templates in `note-types/` and Anki equal | `push`: template text and styling                                                                                 |
| `bim-routine`   | `/bim-routine week`, `/bim-routine month`      | Runs the weekly or monthly upkeep and writes one report  | Nothing itself; three of its steps ask and write                                                                  |

Without Anki: `bim-topic` works on files only, `bim-write` shows its cards for you to copy by hand, and `bim-cram`
can give you the search to paste into Anki ("by hand"). `bim-preset` reads the collection file itself, and its
`restore` needs Anki closed. Every other skill stops and asks you to start Anki.

---

## Which Skill Do I Need?

| I want to…                                          | Run                                                            |
|-----------------------------------------------------|----------------------------------------------------------------|
| Learn something new                                 | "Let's learn `<topic>`"                                        |
| Make cards from a chapter, a doc page, or my notes  | Paste it, then "turn this into cards"                          |
| Start a topic that has no file in `topic/`          | `/bim-topic <topic>`                                           |
| Add one tag that a topic's file lacks               | Approve the leaf `bim-write` proposes, or `/bim-topic <topic>` |
| Make a topic's map cover an exam's objectives       | `/bim-topic <topic> --covers <exam>`                           |
| See what a topic still lacks                        | `/bim-coverage <topic>`                                        |
| Drill for an exam, an interview, or a project       | `/bim-cram <goal>`                                             |
| Drill every card of a topic, or my anchors          | `/bim-cram all <topic> cards`, `/bim-cram all my anchor cards` |
| Spread a big drill evenly over a few days           | `/bim-cram all <topic> cards in 3 batches`                     |
| Do my due reviews in the chat, typing the answers   | `/bim-quiz`                                                    |
| Be quizzed on one topic                             | `/bim-quiz <topic> [n]`                                        |
| Practice using what I learned: exercises, scenarios | `/bim-quiz <topic> apply`                                      |
| Find broken, duplicate, or look-alike cards         | `/bim-check`                                                   |
| Deal with a leech                                   | `/bim-check tag:leech`, then `/bim-fix`                        |
| Fix a card's text                                   | Tag it `meta::…` in Anki, then `/bim-fix nid:<id>`             |
| Take back a fix                                     | `/bim-fix undo <note ID>`                                      |
| Move cards to other tags                            | `/bim-tag <search>`                                            |
| Know whether my must-know cards are slipping        | `/bim-anchor`                                                  |
| Clear out an old framework version                  | `/bim-retire <topic>`                                          |
| Go through every card of a topic or a deck          | `/bim-review <topic or search>`                                |
| Turn an old file of cards or notes into cards       | `/bim-review <file>`                                           |
| Get back into a topic whose cards are suspended     | `/bim-revive <topic>`                                          |
| Bring a topic back in time for an exam              | `/bim-revive <topic> for <exam> by <date>`                     |
| See how the week or the month went                  | `/bim-stats`, `/bim-stats month`                               |
| Know whether my FSRS settings are right             | `/bim-fsrs`                                                    |
| Undo a change to the deck options                   | `/bim-preset restore`                                          |
| Change how cards look                               | Edit `note-types/`, then `/bim-note-type push`                 |
| Do the regular upkeep                               | `/bim-routine week`, `/bim-routine month`                      |

How the skills connect:

```
/bim-topic ──► bim-write ──► your reviews ──► /bim-check ──► /bim-fix
 the map        new cards     in Anki          meta:: tags     approved fixes

/bim-coverage   what to write next      /bim-cram    a drill for a goal
/bim-tag        cards on wrong tags     /bim-retire  knowledge that went out of date
/bim-stats, /bim-fsrs, /bim-anchor      how it is going
/bim-routine    all of the above, in order, once a week and once a month

/bim-review     a whole topic, a deck, or an old file: every card read, a batch file at a time
/bim-revive     a topic whose cards are suspended: back into study, a batch a day
/bim-quiz       your due cards asked in the chat: a typed answer, a rating only on your word
                `apply`: tasks built from the cards you have learned; a gap becomes a card proposal for bim-write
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

Use it for every new card. It finds the taxonomy on its own, checks every fact in the official documentation, and
tags each card with `topic::` and `bloom::`.

```
Let's learn Kafka consumer groups
make cards on git interactive rebase
<a pasted passage>  cards for this
rewrite #4                             # one card of the batch again; also "make it compact", "another variant"
```

Steer a batch by adding lines to the request:

```
Let's learn PostgreSQL index types
Target card count: ~10
Focus on: when the planner skips an index
```

Each card comes in the chat as a block, with the HTML that Anki will store:

```
Q: In Git, which command starts an interactive rebase of the last 3 commits?
A: <code>git rebase -i HEAD~3</code> [-i = "interactive"]
Tags: topic::git::rewrite::interactive-rebase bloom::remember
```

With Anki running, it compares every card with the cards already in `default` before it shows the batch, and adds
a card only when no card tests its fact yet
([`ANKI_SYSTEM.md` › New Cards Against the Deck](ANKI_SYSTEM.md#new-cards-against-the-deck)):

| It says      | Meaning                                                     | What you can answer                                                         |
|--------------|-------------------------------------------------------------|-----------------------------------------------------------------------------|
| New          | No card tests this fact                                     | **Add**, **Skip**                                                           |
| Another side | A card is on the same subject and tests something else      | **Add**, **Skip**                                                           |
| Bring back   | A suspended card already tests it                           | **Bring it back**, **Leave it suspended**; a new text first if it needs one |
| Duplicate    | A card already tests it, as well or better                  | Nothing; "add 7 anyway" if you disagree                                     |
| Enhance      | A card tests it and lacks the new card's example or context | **Queue the fix**, **Add as a new card anyway**, **Skip**                   |
| Replace      | A card tests it badly, and the new one is better            | **Add and retire the old card**, **Add and keep both**, **Skip**            |
| Merge        | The new card and an old one each hold a piece of one fact   | As Enhance or Replace, whichever card is the base                           |
| Split first  | An old card holds several facts, this one among them        | **Queue the fix**, **Add as a new card anyway**, **Skip**                   |

A card that overlaps one in Anki is shown with it, in the chat and in the dialog. **Queue the fix** tags the old
card (`meta::needs-example`, `meta::needs-context`, `meta::needs-split`, …) and changes nothing else: run
`/bim-fix nid:<id>` in the same conversation and the new card is where its TO BE starts. The fix resets that card.
**Add and retire the old card** soft-deletes it as `superseded` once the new card is in.

**Suspended cards.** After the batch it lists the other suspended cards on the same subject, up to 20, and offers each
one. A sound card comes back as it is and keeps its schedule. A card that is unclear, outdated, or wrong is shown as
AS IS / TO BE / WHY: **Rewrite and bring back**, **Bring back as it is** (not for a card that was never right), or
**Leave it suspended**. Type a comment instead to change the new text. A rewrite resets the card, and
`/bim-fix undo <id>` restores the old text.

Then the dialog, 5–7 cards at a time. Cards that only need a yes or no share a tick list: tick the ones to add or to
bring back. A card with a real choice, or with a warning, has a question of its own; when only such cards are left, a
dialog holds 4. The cards you add go to the `default` deck as `xbasic` notes. Read each card as a
reviewer before you add it: the comparison catches a repeated fact, and this dialog is the gate for everything else
([`ANKI_TECHNICAL_BOOK.md` › Approve Each Card](ANKI_TECHNICAL_BOOK.md#approve-each-card)).

- If your request or a card in Anki holds a wrong or outdated fact, it explains the problem before the cards (what is
  wrong, what is right now, the page) and writes the cards on the correct one. A card on an outdated fact is still
  possible: it is labeled so, and "add all" never includes it.
- If no file in `topic/` covers the material, it says so and names `/bim-topic <topic>`. It never invents a tag.
- If a file covers the material and lacks one tag a card needs, it proposes the leaf (the tag, its comment, the
  section) and asks **Add the leaf** or **Use the parent tag**. On Add it writes that one line to the file and runs
  the linter; you commit the change.
- It doesn't change the text of an active note in Anki. For that, it points to `/bim-fix nid:<id>`.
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

A tag with 5 or more cards is also a gap when none of them is at Understand, or none at Apply or above. With a goal, the
report compares the topic's mix of levels with that goal's rough mix ([`ANKI_BLOOMS.md` › Which Levels
Matter](ANKI_BLOOMS.md#which-levels-matter)).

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

### `bim-quiz` — Quiz in the Chat

Use it to answer cards by typing instead of pressing a button: Claude asks, you answer in your own words, and it
grades the answer against the card's Back and says what you missed. It asks the cards that are due
([`ANKI_SYSTEM.md` › A Quiz in the Chat](ANKI_SYSTEM.md#a-quiz-in-the-chat)).

```
/bim-quiz                              # 10 of the cards due in default
/bim-quiz kafka 20                     # 20 due cards of one topic
/bim-quiz "tag:topic::git::rebase"     # an Anki search
/bim-quiz linux 10 practice            # nothing is rated, due or not
/bim-quiz grep apply                   # 5 tasks built from the grep cards you have learned
/bim-quiz "claude hooks" 8 apply       # 8 tasks: fragments to write, cases to decide
quiz me on kubernetes networking       # a plain request starts it too
give me some kafka exercises           # ... and this one starts an apply session
```

1. It counts what is due in the scope. With fewer due cards than you asked for, it offers cards that are not due:
   **Fill up with practice cards** or **Due cards only**.
2. It asks one question at a time and waits. `skip` passes a card, `hint` gets you one at the price of the card,
   and `stop` ends the session.
3. After your answer it shows the verdict, the Back, and what you missed:

   ```
   3 of 10 · In Vim, after a forward `/` search, which two commands, in order, jump to the file's last
   occurrence of the pattern?
   > G then n
   Partly. Back: `G` then `N`
   `G` is right. From the last line, `N` searches backward and lands on the last match; `n` wraps to the first.
   ```

4. For a card that is due, a dialog offers a rating: the one it suggests first, the other two of **Again**,
   **Hard**, and **Good**, and **Don't record**. In Other, type `easy` for Easy, or a question about the answer.
5. At the end it checks every recorded rating against Anki's review log, and reports: right and wrong, the
   ratings recorded, the cards left as practice.

- **Unrated means untouched.** A card you don't rate stays due, with its schedule as it was. Anki or the next
  quiz asks it again.
- **Practice cards are never rated**: a card that is not due (a rating would be an early review), and a card that
  sits in a `#cram-*` deck (a rating there wouldn't reschedule it). A practice card shows no dialog.
- **Some cards stay for Anki**: new cards, cards with a picture or a sound, and notes that are not `xbasic`. A
  topic whose cards are suspended has nothing to ask: `/bim-revive <topic>` brings it back.
- **A rating from the chat has no answer time.** It counts as a review in `/bim-stats` and in Anki's statistics,
  and adds nothing to the time studied.
- **A wrong rating** is taken back with Anki's `Edit → Undo`, right away. Rating again would add a second answer.
- **Not beside Anki's review screen.** Don't answer the same deck in Anki's window while a quiz runs: both answers
  would be recorded.
- **A card you keep failing** (missed in the quiz, and before) is proposed for a `meta::` tag at the end, chosen
  from what your wrong answers showed. It ends by naming `/bim-fix nid:<id>`.
- A session's record is `reports/quiz/<date>-<time>.json`: the cards, your grades, and the ratings, no card text.

**`apply`: tasks beyond the cards.** A card asks for one fact. An apply session asks you to use several at once,
in a situation no card describes. Claude reads the cards you have learned in the scope and builds the tasks from
them, in the form that suits what the cards hold:

| Your cards hold                            | A task may ask for                                                   |
|--------------------------------------------|----------------------------------------------------------------------|
| Commands and flags (`grep`, `git`, `sdk`)  | One command with flags combined, a pipeline, the fix of a broken one |
| Patterns (regex, SQL, `jq`)                | The pattern for these strings; which strings a pattern matches       |
| Code and APIs                              | A short snippet, its output, the bug in it                           |
| Configuration (manifests, hooks, settings) | The fragment that does X; what a fragment does; the wrong key        |
| Concepts and mechanisms                    | A decision for a scenario, the cause of a symptom, a trade-off       |
| Methods and processes                      | The next step, who does it, the step that was skipped                |
| Terms and facts                            | Which term fits each case, a calculation, two neighbors told apart   |

```
Task 2 of 5
`deploy.log` and the files in the folders under `logs/` may mention a timeout as `Timeout`, `TIMEOUT`, or
`timeout`. Print, for each file, how many of its lines do.
> grep -rc timeout logs/
Partly. `-r` and `-c` do the walk and the per-file count. The letter case is missing: `grep -ric timeout logs/`.
Built from your cards on `-r`, `-c`, and `-i`. The one that was missed: case-insensitive matching → `-i`.
```

- **Nothing is rated**, and no schedule changes: a task tests several cards at once.
- **Only what you have learned is asked.** The pool is the scope's cards in study with an interval of a day or
  more, 6 at least. A fact a task needs beyond them is given in the task.
- **Any answer that works is right.** A longer way counts, and you are shown the shorter one.
- **A large scope gives some areas at a time**: 40 cards from a few areas of the map, and other areas next time.
  Name a branch to choose it: `/bim-quiz linux grep apply`.
- **It ends with at most three card proposals**, and often none: a fact you turned out to lack, or a combination
  worth a card of its own. Say "write 1 and 3", and `bim-write` drafts them and compares them with the deck.
- With nothing due in a scope, a plain `/bim-quiz <topic>` offers the apply tasks beside the practice cards.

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

Use it to work down the `meta::` queue. It changes the text of a card in Anki, one card at a time, and it starts
only when you type it. (Two other skills change text: `bim-review`, a whole pile in batch files, and `bim-write`, a
suspended card that it brings back.)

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
Tags: bloom::understand meta::needs-context topic::git::branching::rebase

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
- **A daily budget** limits how many cards it resets in one day, from your usual review load. The cards `bim-write`
  rewrote that day count too. When the budget is spent, it stops and says what is left. The budget renews the next day
  ([`ANKI_SYSTEM.md` › Changing Cards](ANKI_SYSTEM.md#changing-cards)).
- **An undo log.** The state before each fix is saved in `logs/groom/`, and `/bim-fix undo <note ID>` writes
  it back after you approve it. It takes back a rewrite by `bim-review` or `bim-write` too.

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

Use it when you know something was replaced: a framework's major version, a tool.

```
/bim-retire spring                   # a topic, grouped by topic area
/bim-retire topic::spring::security  # one branch
/bim-retire undo                     # bring a run back
```

1. It groups the notes, checks what is current in the official documentation, and reads a sample of each group.
2. It recommends one decision per group, and you decide:

   | Decision   | When                                    | What happens                                           |
   |------------|-----------------------------------------|--------------------------------------------------------|
   | `obsolete` | The thing is gone or replaced           | The soft delete, as `meta::delete-candidate::obsolete` |
   | `not-sure` | It still exists; details may have moved | `meta::not-sure`: `/bim-fix` checks each card          |
   | `keep`     | It doesn't depend on the version        | Nothing                                                |

3. It previews the exact notes and asks **Apply**, **Review one by one**, or **Cancel**.
4. It records every card's flag and suspension in `logs/retire/` before the first write, so
   `/bim-retire undo` brings the run back exactly.

`anchor` notes never follow their group: they are listed apart and get their own decision.

### `bim-review` — Review a Pile in Batches

Use it for a pile too big for the chat: every card of a topic, a deck you imported long ago, an old file of cards
or notes. Every card is read, and the work is kept in files you read at your own pace. It starts only when you
type it.

```
/bim-review sdkman                     # every note under topic::sdkman, in every deck
/bim-review deck:old                   # what an Anki search matches
/bim-review ~/old/java-cards.txt       # the entries of a file: each becomes a card, or doesn't
/bim-review linux                      # a review by its name: go on where it stopped
/bim-review                            # the one open review, in a new session too
/bim-review linux release B03          # unsuspend the cards the review parked in one batch
/bim-review linux close                # every batch is applied: a last check, and the review is closed
```

1. It cuts the pile into batches of about 30, in the order of the topic's map, shows the plan, and asks once which
   cards should end suspended.
2. For each batch it writes a file, `reports/review/<name>/B03.md`: every note with its stored text, a decision,
   the new text where the text changes, and the reason.

   | Decision      | When                                         | What happens once you approve the batch         |
   |---------------|----------------------------------------------|-------------------------------------------------|
   | `keep`        | The card is right                            | Nothing                                         |
   | `retag`       | The text is right, the tags are not          | Tags only; the card keeps its schedule          |
   | `rewrite`     | It breaks a card rule, or the fact is wrong  | New text and tags; the card is reset            |
   | `replace`     | Several facts, or a note that isn't `xbasic` | New `xbasic` notes; the old one is soft-deleted |
   | `delete`      | A duplicate, or not worth a card             | The soft delete: tag, red flag, suspended       |
   | `add`         | An entry of a file: the card it becomes      | A new note in `default`                         |
   | `skip`        | An entry whose fact is in Anki already       | Nothing                                         |

3. In the chat it says only where the file is and what needs your eye:

   ```
   B03 · git: stash, worktree is ready: reports/review/git/B03.md
   31 notes: 19 kept, 4 retagged, 6 rewritten, 2 soft-deleted.
   To look at: #7 needs a new leaf (topic::git::stash::pop). #18: I couldn't confirm the default in the docs.
   Reply "apply B03", "apply B03 except 4, 9", or say what to change.
   ```

4. You read the file and answer in a line: `apply B03`, `apply B03 except 4, 9`, `B03: for 12 make the answer …`,
   or a rule for the rest of the review ("drop every acronym card"). Nothing is written to Anki before that.
5. It applies the batch, reads the result back, updates the progress file, and drafts the next batch.

`reports/review/<name>/README.md` is the progress file: the scope, the batch table with each batch's status, your
decisions, and the leaves added to `topic/`. A review can run over many sessions: `/bim-review <name>` goes on
where it stopped. Ask for several drafts at once ("draft the next three") when you want to read ahead.

- **A rewrite resets the card**, and a replacement adds new ones. So that a big review doesn't flood your queue,
  those cards end **suspended** unless you chose otherwise at the start. Unsuspend them in the browser, or ask:
  `/bim-review <name> release B03`.
- **A note outside the pile is never changed.** When one turns out to be the weaker card of a pair, the batch
  names it for `/bim-check nid:<id>`.
- **An `anchor` note** keeps its tag. Its soft delete needs your own yes for that note, by its number.
- **A missing tag** is proposed at the top of the batch file and added to `topic/` when you approve the batch.
- **An entry of a file** is shown AS IS, as it was read from your file, and TO BE, as the card it becomes under
  the card rules. Every entry gets its TO BE, however rough it is. A skip is proposed only when your collection
  already holds the fact and the entry adds nothing to it (the note is shown beside it), or when no card can be
  written at all. The proposed skips are listed at the top of the file: `add 7 anyway` overrules one.
- **To take one note back**: `/bim-fix undo <note ID>`. The review writes to the same undo log.

For a handful of notes, `/bim-check` and `/bim-fix` are the shorter way.

### `bim-revive` — Bring a Topic Back

Use it when a topic's cards are suspended and you want them in study again: after a break, after a recovery that
deferred them, after a review that parked them. It unsuspends one batch a day and nothing else: no card is reset,
retagged, or moved ([`ANKI_RECOVERY.md` › Bringing a Topic Back](ANKI_RECOVERY.md#bringing-a-topic-back)).

```
/bim-revive git                              # measure the topic, start its revival, show today's batch
/bim-revive git                              # another day: the progress, and that day's batch
/bim-revive k8s for the CKAD exam by 2027-02-01    # the exam's tiers come first, with the dates they are back by
/bim-revive git 40 more                      # more today, at your word: it says what that costs first
/bim-revive git undo                         # suspend the last batch again, except what you answered
/bim-revive                                  # the revivals and where each stands
```

1. It measures the topic: the cards in study, the cards to bring back, their recall now by FSRS, what the topic
   will cost in reviews a day once it is back, and the cards it holds back.
2. It asks once in what order: the topic as it is, its core first, or a goal you name. Anchors always come first.
3. Each day it shows the batch that fits and asks **Bring back** or **Cancel**:

   ```
   git: 0 of 299 cards in study, 298 to come, 1 held back.
   Today's batch: 60 cards. 33 not yet due (no review today), 18 overdue (about 20 answers, 5 min),
   9 never studied. Anchors: 18.
   Your usual day is 20 answers, and 0 are due now. If each day's batch is answered, the last card is back
   around 2026-12-28.
   ```

4. It records the batch, unsuspends its cards, reads Anki back, and updates the progress file,
   `reports/revive/<topic>.md`. You answer the cards in your normal reviews.

- **The amount is your usual day**, less what is already due, and at most 50 cards that cost a review. Cards that
  are not yet due cost nothing today and come back at once. Never-studied cards come last, within the same daily
  budget `bim-fix` uses.
- **It is safe to ask twice.** A second `/bim-revive git` on the same day says today's batch is out. For a topic
  that is already in study it says there is nothing to bring back, and starts nothing.
- **A day you skip costs nothing.** The plan is read from Anki each time, so cards you unsuspended, fixed, or
  deleted yourself are simply no longer in it.
- **Some cards stay suspended**, each kind with the command that deals with it: deletion candidates (never
  brought back), cards that wait for a fix (`/bim-fix`), leeches (`/bim-check`), notes in an open review
  (`/bim-review`), and cards outside `default`.
- **A goal's tiers** are kept in the revival's record and nowhere else: no card and no file in `topic/` carries
  them. Change them any time: `/bim-revive git for the interview on the 20th`.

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
/bim-preset dump                       # refresh backup/anki-default-preset.json, after you agree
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

### Clean Up a Whole Topic

```
/bim-review linux                      # the plan: 1,021 notes in 33 batches; choose what ends suspended
apply B01                              # after reading reports/review/linux/B01.md
apply B02 except 4, 9; drop every card that only expands an acronym
/bim-review linux                      # another day: goes on at the next batch
/bim-review linux release B01 B02      # bring the reset cards of two batches back into study
```

Then browse `tag:meta::delete-candidate` in Anki and delete or keep each note, and commit the leaves the review
added to `topic/`.

### Cards From an Old File

```
/bim-review ~/old/java-cards.txt       # each entry AS IS and TO BE: the card it becomes, compared with your deck
apply B01 except 12                    # add every TO BE but one
add 7 anyway                           # a skip it proposed because note 1712… holds the fact already
/bim-topic <topic>                     # for the entries it couldn't tag because no map covers them
```

A package (`.apkg`) is not read as a file: import it in Anki, then review the deck it lands in
(`/bim-review deck:<name>`).

### Back to a Topic After a Break

```
/bim-retire spring                     # first, when a version moved on while you were away
/bim-revive spring                     # the plan: 1,091 cards to bring back; today's batch
/bim-revive spring                     # each day after your reviews: the next batch
/bim-fix "tag:topic::spring is:suspended tag:meta"    # the cards it held back for a fix, a few a day
/bim-revive spring close               # when it says nothing is left
```

For a whole collection you stepped away from, read [`ANKI_RECOVERY.md`](ANKI_RECOVERY.md) first, then bring back
one topic at a time: two revivals at once share the same day, so each takes twice as long.

### Reviews Without Anki's Window

```
/bim-quiz 20                           # 20 of today's due cards: rate each, or leave it as practice
/bim-quiz 20                           # the next 20: a card you rated is no longer due
/bim-quiz kafka 10 practice            # before a meeting: ten Kafka cards, and nothing is recorded
/bim-fix nid:<id>                      # a card you kept failing, once it carries the tag you approved
```

Anki still has to run: the quiz reads and rates through the add-on. New cards, and cards with a picture, wait for
Anki's own review screen.

### From Recall to Use

```
/bim-coverage linux                    # grep: 59 cards, 2 of them above recall
/bim-quiz grep apply                   # five tasks from those cards; two missed
write 1 and 2                          # the two proposals, drafted by bim-write and compared with the deck
/bim-quiz grep apply                   # a week later: other tasks from the same cards
```

Use it once a topic's cards come back easily. The tasks you miss show which Apply cards are worth writing, so you
write those and not a scenario for every fact.

---

## When Something Goes Wrong

| What you see                                      | What to do                                                                                                                                |
|---------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------|
| `ANKI CLOSED`                                     | Start Anki and run the command again                                                                                                      |
| `ANKI NO-MCP`                                     | The add-on's server doesn't answer: [`ANKI_MCP.md` › Troubleshooting](ANKI_MCP.md#troubleshooting)                                        |
| `ANKI UP`, but the Anki tools don't load          | Reconnect `anki` from `/mcp`                                                                                                              |
| A skill says no file in `topic/` covers the topic | `/bim-topic <topic>`, then ask again                                                                                                      |
| `bim-write` says a card is already in Anki        | Read the two cards it shows. Agree, queue the fix it proposes, or say "add <n> anyway"                                                    |
| `bim-write` marks a suspended card as held        | Another skill has to deal with it first: run the command beside it                                                                        |
| `bim-write` says the cards were not compared      | Anki wasn't reachable. Start it and ask again, or run `/bim-check` after adding the cards by hand                                         |
| `bim-fix` says the budget is 0                    | Come back tomorrow, or do the work that resets nothing: tag fixes, soft deletes                                                           |
| A fix reports success but the card didn't change  | The note is open in Anki's Browse window: deselect it, then retry                                                                         |
| A cram deck holds fewer cards than the plan       | Another filtered deck holds them: empty or delete that deck, then rebuild (a batch set: delete it and ask for the batches again)          |
| `The token doesn't match` on a template push      | A file or Anki changed after the diff: Claude runs the diff again and asks again                                                          |
| `pass --profile`                                  | More than one Anki profile has a collection: say which one                                                                                |
| A review batch `changed since it was rendered`    | A note of the batch changed in Anki after its file was written: Claude writes the file again and asks again                               |
| `bim-revive` says `NO BATCH TODAY`                | Cards are due now: answer today's reviews, then ask again. Or say how many you want today                                                 |
| `bim-revive` holds cards back                     | Run the command beside each line: `/bim-fix` for a card that waits for a fix, `/bim-check` for a leech                                    |
| `bim-quiz` says `NO SESSION YET`                  | Fewer cards are due than you asked for: choose practice cards as well, or the due ones only                                               |
| `bim-quiz … apply` says `NO SESSION`              | The scope has fewer than 6 cards you have answered. Learn or revive the topic first, or name a wider scope                                |
| `bim-quiz` says `DOES NOT MATCH`                  | A rating is not in Anki's review log as it was recorded. The card is still due, or you answered it in Anki meanwhile                      |
| A tool call was denied                            | The guard blocks destructive calls on purpose: [`ANKI_MCP.md` › Destructive tools are blocked](ANKI_MCP.md#destructive-tools-are-blocked) |
| A skill proposed something you don't want         | Cancel, or type what you want in Other. Nothing is written before you approve                                                             |
