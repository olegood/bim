---
name: bim-routine
description: >
  Run the weekly or the monthly upkeep routine of the Anki collection, in the fixed order of docs/ANKI_SYSTEM.md › Refactoring Schedule, and write one dated report to reports/routine/. week: the last 7 days of study, a health check of the cards reviewed or added this week, the anchors at risk, then a report with wins, problems, what is carried over from the last run, and next steps. month: the week's steps, then the month's stats, the preset backup and the FSRS settings, coverage of the topics studied, tag drift, duplicates among the month's new cards, the card templates, the topics left untouched, the audit of the anchor set, and a report with a health score, trends, and a plan. Asks before every write and never edits card text, retags, or resets: it ends by handing those to /bim-fix and /bim-tag. Use when the user asks for the weekly or the monthly routine, the weekly review or the monthly maintenance of the collection, an upkeep or maintenance session, or to pick up a routine run that was interrupted.
argument-hint: "week | month [skip <steps>]"
effort: high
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
  version: "1.0.5"
---

# BIM Routine

Run the regular upkeep of the collection: the steps of
[`docs/ANKI_SYSTEM.md` › Refactoring Schedule](../../../docs/ANKI_SYSTEM.md#refactoring-schedule), in its order,
with one report at the end. The routine adds no content and holds no rules of its own. Every number comes from
another skill's script, and every judgment that ends in a write is made by the skill that owns it.

What the routine itself does to Anki: **nothing**. Its script reads, and writes only the report in
`reports/routine/` (not committed). Three of its steps start a skill that can write, each after the user approves
that skill's own preview:

- `bim-check`: `meta::` tags, and the soft delete of a duplicate;
- `bim-fsrs optimize`: the desired retention of the `Default` preset;
- `bim-anchor audit`: `meta::` tags, and the removal of `anchor` from the notes the user confirms.

The routine never edits a card's text, never changes `topic::` or `bloom::` tags, and never resets a
card. It ends by handing those to the user: `/bim-fix` and `/bim-tag` are user-invoked, so **never start them**.
It never pushes a card template, never starts `/bim-retire` or `/bim-revive`, never restores or refreshes the
preset backup on its own, and **never deletes a note**. It stores no priorities: a next step is advice for this
report, never a tag and never a line in `topic/`.

`topic/` and `docs/` are read-only reference material. Never edit them while using this skill. A skill the
routine starts keeps its own rules, `bim-fsrs`'s one exception for `docs/ANKI_TUNING.md` included.

## 1. Check Anki

!`python3 ${CLAUDE_PROJECT_DIR}/scripts/anki_mcp.py check --for "run the routine"`

Do what the `Next:` line above says before anything else: don't read files, run scripts, or ask questions until it
says go on. Every skill that needs Anki runs this same check
([`docs/ANKI_MCP.md` › How the skills check](../../../docs/ANKI_MCP.md#how-the-skills-check)). If no `ANKI` line
appears above, run `python3 scripts/anki_mcp.py check --for "run the routine"` from the repo root and follow its
output. If the result is not `ANKI UP`, stop: the routine has no mode without Anki, and writes no report.

The routine's script makes every read itself, so skip the ToolSearch that the `Next:` line asks for. A skill the
routine starts loads the tools it needs when it has an approved change to apply.

## 2. Mode and steps

From `$ARGUMENTS` or the user's message: `week` or `month`. With neither, ask which. `month` holds the week's
steps, so it is never run in addition to `week` on the same day; when a week run of the same day exists, the month
run takes its steps over.

| #  | Step            | Mode  | What runs                                                    | Ends in                  |
|----|-----------------|-------|--------------------------------------------------------------|--------------------------|
| 1  | `stats-week`    | both  | `bim-stats`'s script, 7 days                                 | numbers                  |
| 2  | `check-week`    | both  | `bim-check` on the cards reviewed or added this week         | **a write, if approved** |
| 3  | `anchor-lapsed` | both  | `bim-anchor`'s script, `lapsed`                              | numbers                  |
| 4  | `stats-month`   | month | `bim-stats`'s script, 30 days                                | numbers                  |
| 5  | `preset`        | month | `bim-preset`'s script, `diff`                                | numbers                  |
| 6  | `fsrs`          | month | `bim-fsrs optimize`: its check, the optimizer as a dry run   | **a write, if approved** |
| 7  | `coverage`      | month | `bim-coverage`'s script, for the three most reviewed topics  | numbers                  |
| 8  | `lint`          | month | `scripts/lint_taxonomy.py --anki`                            | numbers                  |
| 9  | `check-month`   | month | `bim-check`, the pair checks on the cards added this month   | **a write, if approved** |
| 10 | `note-type`     | month | `bim-note-type`'s script, `diff`                             | numbers                  |
| 11 | `retire`        | month | the topics with no review and no new card in 30 days         | a list of candidates     |
| 12 | `audit`         | month | `bim-anchor audit`                                           | **a write, if approved** |
| 13 | `handoff`       | both  | `bim-fix`'s budget script, and the oldest notes of the queue | the last lines           |

Say at the start, in two lines, what the run holds and which steps will ask for a decision. `week` is meant to
take 20–30 minutes and `month` 45–60, and most of that is the steps in bold.

**Skipping.** Every step can be left out. When the user names steps to skip, pass each as `--skip <step>`. When
they are short of time, name what to drop first: `audit` (the longest), then `coverage`, then `check-month`. A
skipped step is in the report as skipped, with the command that runs it on its own.

The scratch folder for the run is `<scratchpad>/routine`; it is `<work>` below.

## 3. Run

From the repo root:

```bash
python3 .claude/skills/bim-routine/scripts/anki_routine.py run <week|month> --work <work> [--skip <step>]
```

It runs the steps in order and prints each one's output: the owning script's own text, or a digest of its JSON.
It **stops at a step that waits** (`WAITING at <step>`): do that step (section 4), write its outcome down, and
run the same command again. It goes on from where it stopped. When it prints `Every step is accounted for`, go to
section 5.

Read each step's output as the skill that owns it reads it. Don't recompute or round a number, and don't run a
script a second time to "check" it. Open the owning `SKILL.md` only when a number raises a question:

- **`stats-week`, `stats-month`**: [`bim-stats` § 4](../bim-stats/SKILL.md#4-report). A retention figure from fewer
  than about 30 graded answers is noise: give the counts. A week that is mostly cram says little about retention.
- **`anchor-lapsed`**: [`bim-anchor` § 3](../bim-anchor/SKILL.md#3-lapsed-the-anchors-at-risk). Suspended anchors
  come first, and one lapse is ordinary forgetting. Change nothing and don't offer to unsuspend.
- **`preset`**: a difference means the backup is behind Anki, or a setting changed by accident. Say which
  settings. Refreshing or restoring is [`bim-preset`](../bim-preset/SKILL.md)'s, with the user's consent, and
  until it is settled the `fsrs` step can propose and can't apply.
- **`coverage`**: the gaps are the script's ranking, **not judged** against the map. Name at most one per topic
  as a next step, and `/bim-coverage <topic>` for the full read. Never present them as certain.
- **`lint`**: a card tag no file defines is drift: `/bim-tag "tag:<tag>"` moves the cards, `/bim-topic <topic>`
  adds the tag to the file. The user chooses. A `warn` about roots no file defines comes from cards outside `default`.
- **`note-type`**: when the templates differ, name `/bim-note-type diff`. Never push or pull from the routine.
- **`retire`**: the list is candidates, nothing more. **Untouched is not out of date**: a topic rests because
  its cards are suspended or simply not due. Never start `/bim-retire` and never guess which topic is
  outdated: the user knows which version, edition, or tool was replaced. A `dormant` topic that is still current
  comes back with `/bim-revive <topic>`: name it at most once, as a next step, and never start it.

**When a step fails**, the script records it and goes on: a failed step is in the report with its reason and its
own command. Don't repair another skill's script from here. **When Anki stops answering**, the script stops
(exit 2) with the state saved: tell the user, and run the same command again once Anki is back.

## 4. The steps that wait

Each of the four is done by the skill that owns it, started with the Skill tool, under that skill's rules:
its preview, its question, its apply, its limits. The routine adds three things.

- **Stop where the step stops.** Ask the user at each step as it comes, with the skill's own question. Never
  collect proposals to ask about later: a preview is only good for the state it was made from.
- **Keep the skill's report short.** When the skill reaches its report, give it in two or three lines, and keep
  its next steps for the routine's report. Don't stop there: record the outcome and run the script again.
- **Record what happened**, whatever it was:

  ```bash
  python3 .claude/skills/bim-routine/scripts/anki_routine.py record <mode> <step> --work <work> \
    --status <done|skipped> [--proposed <n>] [--applied <note ID>='<what changed>'] [--left <n>] [--note '…']
  ```

  `--applied` is given once per note that was changed, with the change in a few words
  (`'+ meta::needs-split'`, `'meta::needs-update → meta::needs-review'`, `'soft delete: duplicate of <id>'`,
  `'− anchor'`). `--left` is the findings beyond the skill's own limit of 25. `--note` is one line for the report:
  the proposal, the decision. Never put card text in it.

**When the user declines** (Cancel, Keep all, Keep the current value), nothing is written: record
`--status skipped --reason 'declined'` with `--proposed`, and go on. The next run's report carries it over. When
they approve part of a preview, record `done` with only the changes that were made.

### `check-week` and `check-month`: `bim-check`

Start `bim-check` with the search the script printed as its argument. Its
[step 2](../bim-check/SKILL.md#2-run-the-script) is already done: the routine ran `anki_health.py` on that scope,
and `<work>/<step>.json` is the script's output in its own shape. Read that file and go on from the skill's
step 3. Don't run `anki_health.py` again for the scope.

- `check-week` is the whole check on `deck:default (rated:7 or added:7)`.
- `check-month` is the four pair checks only (duplicates, same answer, subset, look-alike) on
  `deck:default added:30`: each new card is compared with the whole deck, so every pair a new card is part of is
  there. Its other findings are the weekly check's; the script says how many it left out.

The script reads a scope of any size. What limits a run is `bim-check`'s own rule: at most 25 notes proposed,
errors first. Count what is beyond that and pass it as `--left`.

**Settled findings.** The same pair would come back every week. So after the preview is answered, list under it,
in one short table, the findings you judged fine and dropped (note IDs, the Fronts, and why in a few words), and
say that the routine won't raise them again unless the cards change. If the user objects to one, leave it out.
Then add to `record`:

- `--fine <check>:<note ID>[:<the other note ID>]` for each finding judged fine;
- `--tagged <check>:<note ID>[:<the other note ID>]` for each finding answered with a `meta::` tag on a card that
  stays (a `needs-split`, a `needs-context`): it is in `bim-fix`'s queue now.

A soft-deleted duplicate needs neither: the script leaves deletion candidates out. Only `info` findings can be
settled; a rule finding stays until it is fixed. A settled finding comes back by itself when one of its cards
changes, and `/bim-check <search>`, run on its own, shows everything.

### `fsrs`: `bim-fsrs optimize`

Start `bim-fsrs` with `optimize`. Both of its scripts have run: the output above is theirs, and
`<work>/fsrs-check.txt` and `<work>/fsrs-optimize.txt` hold it again. Go on from the skill's "How to read the
output" to its **one proposal**, and through its question when the proposal is a change. Don't run the scripts
again.

Most months the proposal is "leave everything" or "hold", and there is nothing to ask. A change to the desired
retention is applied by the skill's own Apply step, after the user's answer and only when the `preset` step
showed no difference. Record the proposal and the answer in `--note` (`'Hold: a recovery is in progress'`,
`'desired retention 0.95 → 0.93, applied'`).

### `audit`: `bim-anchor audit`

Start `bim-anchor` with `audit`. It runs its own script, which also saves the day's anchor snapshot: have it
write `--json <work>/anchor-audit.json`, so the report can name the notes. Record each `meta::` tag added and each
`anchor` removed with `--applied`, and what it left beyond its 25 with `--left`.

It is the longest step: it reads every anchor against the documentation. If the user runs out of time, it is the
one to skip; `/bim-anchor audit` runs it on its own any day.

## 5. The report

```bash
python3 .claude/skills/bim-routine/scripts/anki_routine.py report <week|month> --work <work>
```

It works out what no step measured: the **carry-over** from the report before, the month's **health score**, and
the **hand-off**. It prints them with one line per step, and writes the report without its own lists. Read the
output, then write those lists to `<work>/text.json` and run the command again with `--text <work>/text.json`:

```json
{"wins": ["…"], "problems": ["…"],
 "next": [{"what": "…", "command": "/bim-cram mcp"}],
 "decisions": ["…"], "plan": ["…"]}
```

- **`wins`** and **`problems`**: up to three lines each, each resting on a number from this run. A problem names
  its cause only when a doc gives one
  ([`ANKI_TUNING.md` › Diagnostic Signals](../../../docs/ANKI_TUNING.md#diagnostic-signals),
  [`ANKI_BEST_PRACTICES.md` › Measure Retention, Not Card
  Count](../../../docs/ANKI_BEST_PRACTICES.md#measure-retention-not-card-count)).
- **`next`**: one to three steps, never more, each with its command: cards to write (the request to paste for
  `bim-write`), a topic to drill (`/bim-cram <topic>`), a step that didn't run. They are suggestions for this
  report and are stored nowhere else.
- **`decisions`** (month): what the user approved and declined in this run, one line each.
- **`plan`** (month): up to five lines for the month ahead, from the score's weakest rows and the carry-over.

No card text in these lists: name topics, tags, counts, and commands.

How to read the script's output:

- **Carry-over** comes from the newest earlier report, of either mode: the `meta::` queue then and now (the goal is a
  queue that shrinks or holds), the tags that run added, the note changes logged since in `logs/groom/` (by `bim-fix`,
  `bim-review`, and `bim-write`, so not only fixes from the queue), the steps that didn't run then, the findings it
  left, and its next steps. Say in the wins or the problems what became of them.
- **Health score** (month): a weighted number out of 100. Each row gives its points, its weight, and the numbers
  and the rule it comes from. A row that couldn't be judged is left out and the rest is scaled, so the score
  says over how many points it was taken. It exists to compare one month with the next: lead with the two
  weakest rows, never with the total alone, and never call a weight a priority.
- **A step that didn't run** is in the report as `skipped`, `failed`, `waiting for you`, or `not run`, with the
  command that runs it on its own.

Then show the user the report in the chat: the answer in two or three lines (how the week or the month went, the
score for a month, what needs them), the wins and problems, the carry-over, the next steps, and for a month the
score's rows and the reminder to **export a collection backup** (`File → Export → Anki Collection Package`). The
file holds the tables; don't repeat them all.

## 6. Hand off

End the reply with the hand-off lines exactly as `report` printed them, in a code block:

```
Yours to run (the routine can't start these):
  /bim-fix nid:<ids>    the 3 oldest of 60 queued notes in default · budget today: 7 reset(s)
  /bim-tag nid:<ids>    2 note(s) of this week lack a required tag or carry a wrong one
Report: reports/routine/2026-12-06-week.md
```

"Oldest" is by when the note was created; when a tag was added is recorded nowhere. The budget is `bim-fix`'s
own, from its script: don't restate its rules and don't push to use it up. When there is nothing to hand over,
the line says so. Don't start `/bim-fix`, `/bim-tag`, `/bim-cram`, `/bim-retire`, `/bim-revive`, or `bim-write`
yourself, and don't offer to sync with AnkiWeb: the user syncs by hand.

## Stopping and picking up

- **The same Anki day**: run the same `run` command. Steps that are done or skipped are kept, a step that failed
  or still waits runs again. `--redo <step>` runs a finished step again.
- **The user stops for today**: run `report` anyway, so the run is closed with what it has. The steps left open
  are in it.
- **A later day**: a new run starts, with that day's numbers. The earlier run's open steps and next steps show
  in its carry-over.

## Errors

- `Can't reach Anki`: the script's message says whether to start Anki or to check the add-on. Report it and stop;
  the state is saved.
- `FAILED: …` on one step: the reason is the owning script's own message. Report it with the step's command; the
  run goes on.
- `error: no <mode> run of today`: `record` and `report` need a run. Start it with `run`.
- `error: … is not among this run's findings`: the key of `--fine` or `--tagged` doesn't match a finding. Copy
  the check's name and the note IDs from `<work>/<step>.json`.
- A denied tool call inside a step: the guard hook or a permission rule refused it. Report which, record the step
  as skipped, and don't work around it.
