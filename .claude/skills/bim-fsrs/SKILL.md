---
name: bim-fsrs
description: >
  Tune the FSRS scheduler of Anki's Default deck-options preset by the rules in docs/ANKI_TUNING.md. Two modes. check (read-only): desired retention against true retention with a 95% interval, the review workload and its trend, the tuning doc's diagnostic signals, how much of the preset is suspended, and whether the preset backup still matches Anki. optimize: Anki's optimizer as a dry run and its workload simulator, both on a private copy of the collection, then one proposal: leave everything, run Optimize in Anki, or change the desired retention, with the expected effect on the workload. Applies only a desired-retention change, only after approval, and only when the preset backup is current. Use when the user asks whether their FSRS settings or parameters are right, whether true retention matches the desired retention, whether to run Optimize, to raise or lower the desired retention, what a retention change would cost in reviews, or for the FSRS step of the monthly maintenance.
argument-hint: "[check | optimize]"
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
  - mcp__anki__optimize_fsrs_params
metadata:
  version: "1.0.0"
---

# BIM FSRS

Tune the FSRS settings of the `Default` preset, the one the `default` deck uses, by
[`docs/ANKI_TUNING.md`](../../../docs/ANKI_TUNING.md). `check` says whether the scheduler is doing what it was asked
to. `optimize` adds Anki's own optimizer and simulator and ends in one proposal. The numbers come from this skill's
script; you read them against the docs and say what they call for. "Change nothing" is a normal result.

`check` is **read-only**: it changes nothing in Anki and writes no file. `optimize` computes on a private copy of the
collection, and can end in the one write this skill makes to Anki:

- the **desired retention** of the `Default` preset, with `set_fsrs_params`, after the user approves the proposal and
  only when the preset backup matches Anki. The backup is the undo.

Everything else is advice for the user to carry out in Anki's Deck Options:

- **The weights.** Never write them, with any tool. The user clicks Optimize in Anki, which also recomputes every
  card's memory state. The add-on's two ways of saving weights don't
  ([`docs/ANKI_MCP.md` › The FSRS tools](../../../docs/ANKI_MCP.md#the-fsrs-tools)).
- **The maximum interval, new cards a day, the review limit, the steps, the leech settings.** The add-on can't set
  them: its `max_interval` writes a key Anki ignores.

The skill never changes a note, a card, a tag, or a deck, never suspends or reschedules, and **never deletes a
note**. Other presets are not its business. What the numbers call for elsewhere goes to the skill that owns it, by
naming the command: `/bim-stats month` for the study report, `/bim-check tag:leech` for leeches, `/bim-preset` for
the preset backup on its own.

`topic/` and `docs/` are read-only reference material. The one exception is in step 4: the "This collection" values
of `docs/ANKI_TUNING.md`, after an applied change, when the user says yes.

## 1. Check Anki

!`python3 ${CLAUDE_PROJECT_DIR}/scripts/anki_mcp.py check --for "check your FSRS settings"`

Do what the `Next:` line above says before anything else: don't read files, run scripts, or ask questions until it
says go on. Every skill that needs Anki runs this same check
([`docs/ANKI_MCP.md` › How the skills check](../../../docs/ANKI_MCP.md#how-the-skills-check)). If no `ANKI` line
appears above, run `python3 scripts/anki_mcp.py check --for "check your FSRS settings"` from the repo root and follow
its output.

The script makes every read itself, so skip the ToolSearch that the `Next:` line asks for. Load `set_fsrs_params` and
`get_fsrs_params` only when there is an approved change to apply.

## 2. Mode

From `$ARGUMENTS` or the user's message:

| Argument            | Meaning                                                            |
|---------------------|--------------------------------------------------------------------|
| `check`, or nothing | The report of step 3. Changes nothing                              |
| `optimize`          | Step 3, then the optimizer, the simulator, and a proposal (step 4) |

A question that asks for a change ("should I lower my retention?", "is it time to optimize?") is `optimize`.

Read once per conversation: [`docs/ANKI_TUNING.md`](../../../docs/ANKI_TUNING.md) (Desired Retention, Optimize,
Diagnostic Signals, Summary Table) and
[`docs/ANKI_RECOVERY.md` › FSRS During Recovery](../../../docs/ANKI_RECOVERY.md#fsrs-during-recovery). Every judgment
below rests on them: quote the doc, not your memory of FSRS.

## 3. `check`

From the repo root:

```bash
python3 .claude/skills/bim-fsrs/scripts/anki_fsrs.py check
```

It takes about a second and changes nothing. It reads the preset and the cards through the add-on, and the review log
from a copy of the collection file that it makes in a temporary folder and deletes before it ends. Never copy the
collection yourself. Add `--json <scratchpad>/fsrs.json` before `check` for the numbers as JSON.

How to read the output:

- **Settings.** The desired retention is Anki's value now. The other rows come from
  `backup/anki-default-preset.json`, so they are as old as the backup: the next line says whether its FSRS values
  still match Anki. The maximum interval is the one in force (`rev.maxIvl`), not what `get_fsrs_params` reports.
- **True retention** is counted as in `bim-stats` and Anki's Stats screen: answers other than Again on cards with an
  interval of a day or more, crams left out, over every deck on the preset. The **95% interval** is what the sample
  can support. The verdict is `below` or `above` only when the whole interval is on one side of the desired
  retention; otherwise the difference is within the noise.
- **Workload.** Answers and minutes a day, with the cram answers apart, then eight weeks of answers, oldest first.
  `scheduled reviews` are the reviews already on the calendar: a floor, because every answer schedules another.
- **Cards on the preset**, by deck. `suspended` are started cards out of review; the last column is when one of them
  was last answered.
- **Optimizer.** How many answers Anki's Optimize would train on. It leaves suspended cards out unless the preset
  names its own search.
- **`docs/ANKI_TUNING.md`.** Each "This collection" value against the preset.
- **Flags** are the script's thresholds, tripped. Each is a fact to weigh, not a decision.

Judge with [`ANKI_TUNING.md` › Diagnostic Signals](../../../docs/ANKI_TUNING.md#diagnostic-signals):

- **True retention below the desired value** points at stale weights or at grading, never at a desired retention
  that is too low. The fix the doc gives is Optimize and honest grading. Don't propose raising the desired retention
  to make up the difference.
- **Small samples.** Fewer than about 30 graded answers is noise, and the interval says how wide a larger sample
  still is. The young and mature rows of one month rarely hold enough to judge on their own.
- **Most of the preset suspended.** This is what a recovery looks like
  ([`docs/ANKI_RECOVERY.md`](../../../docs/ANKI_RECOVERY.md)), or a deck parked for good. Either way the retention
  and workload figures describe the cards in review only. Cards that return from a long suspension are answered
  late, which pulls true retention down for reasons the scheduler didn't cause. If you can't tell a recovery from a
  parked deck, ask.
- **A growing load** means too many new cards, by the doc. During a recovery it is also every batch that comes back.
  The fix order is the doc's: new cards a day first, then retention.
- **Leeches and lapses** are card problems before they are scheduler problems: name `/bim-check tag:leech`.
- **Settings off the doc's Summary Table** (the steps, the leech threshold, the maximum interval, a review cap): say
  which, with the doc's value. The user changes them in Deck Options.
- **The stray `maxIvl`.** If the flag appears, say once what the maximum interval really is. Nothing removes the
  stray key, and it does no harm.

Report: lead with the answer in two or three lines (is the desired retention being met, is the load sustainable, is
there anything to do). Then the retention table and the workload with the script's numbers unchanged, the flags that
matter with what each means, and one to three next steps. In this mode propose no change to the preset: name
`/bim-fsrs optimize` when the numbers ask for one.

## 4. `optimize`

Run step 3 first, then:

```bash
python3 .claude/skills/bim-fsrs/scripts/anki_fsrs.py optimize
```

It takes a few seconds. It opens a private copy of the collection with the `anki` package of the installed Anki.app
(fetched with `uv` when needed, as `anki_preset.py` does) and deletes the copy before it ends. The running Anki is
never touched: this is the dry run. Never call the add-on's `optimize_fsrs_params`.

How to read the output:

- **Preset against the backup** is `bim-preset`'s own comparison, every setting. `No differences` is the condition
  for any change.
- **Optimizer.** The first block is what the Optimize button would do. `already optimal` means Anki found no weights
  that fit the answers better. With new weights, compare the two rows: log loss and RMSE, lower is better. A second
  block appears when most of the preset is suspended: the same run over every card, for comparison only.
- **Workload by desired retention** is Anki's simulator over a year, for the cards in review now, alone and with new
  cards at the recent pace. `cards remembered` is the other side of the trade. Suspended cards are not simulated.
  The simulator is random; the table is a mean, so read differences of a few percent as nothing.

### The backup comes first

If the preset differs from the backup, settle that before any proposal. Show the differences and ask which side is
right:

- Anki is right (the user changed a setting on purpose): refresh the backup by
  [`bim-preset` › Back up](../bim-preset/SKILL.md#back-up-refresh). Read that section and follow it; overwriting the
  backup needs consent.
- The backup is right: restore it (step 5).

No backup file is the same case: make one first, with consent. Until the backup matches, report and propose, but
apply nothing.

### What to propose

One proposal, from the docs. Usually it is the first.

**Leave everything.** The weights are already optimal, or the gain is marginal, and true retention is consistent
with the desired retention. Say so, and when to look again (monthly, by the Refactoring Schedule).

**Hold.** Tuning now would fit the wrong data. By the docs, optimize only after 2–4 weeks of consistent reviews
following a break or a recovery. Propose no change when:

- most of the preset is suspended and coming back (a recovery in progress);
- the optimizer would train on fewer than about 1,000 answers;
- the 30 days hold too few graded answers to tell true retention from the desired value.

Say what would have to be true to tune, and name the date or the condition. The user can overrule a hold: it is
advice.

**Run Optimize in Anki.** When the dry run returns new weights that fit clearly better (as a rule of thumb for this
skill: RMSE lower by a tenth of its value or more) and no hold applies. The user does it:
`Deck Options → FSRS → Optimize Current Preset → Save`. Say which search it uses. If the comparison block shows
that the suspended cards' history changes the result, say that the search can be set in the same panel, and that it
is the user's choice whether suspended cards are valid evidence (deferred cards are; broken ones aren't).

**Change the desired retention.** Only for a reason the docs give:

- the load is unsustainable and new cards a day have already been lowered: a step down, 0.01 or 0.02 at a time;
- a recovery whose backlog needs relief: 0.90 while it clears, back to the normal value afterwards;
- going back to the doc's value after a temporary change.

Never propose a value above 0.95 for everyday reviews, and never a change to chase a true-retention figure. A cram's
temporary 0.97 belongs to [`docs/ANKI_CRAMMING.md`](../../../docs/ANKI_CRAMMING.md): apply it only when the user asks
for it.

Show a proposal like every change in this system:

- **AS IS / TO BE**: the desired retention now and proposed.
- **WHY**: the signal, with its numbers, and the doc line it rests on.
- **Expected effect**: the simulator's rows for both values (reviews and minutes a day, the change in percent, cards
  remembered), and what the forecast leaves out (suspended cards).
- **How it takes effect**: each card gets its new interval at its next review. Nothing is rescheduled now, and no
  card's memory state changes.
- **The undo**: the preset backup, restored by step 5.

Then ask with one `AskUserQuestion` call: **Apply**, **Keep the current value**, or another value in "Other".

### Apply

Only the desired retention, only after the answer, and only with a backup that matched in this run:

1. Call `set_fsrs_params` with exactly two arguments: `preset_name: "Default"` and `desired_retention`. Never pass
   `fsrs_params` or `max_interval`; the guard hook blocks both.
2. Check with `get_fsrs_params`: the preset's `desired_retention` is the new value. Report the old and the new value
   from the tool's answer.
3. If the call fails, stop and report. Don't retry, and don't reach the preset another way.

### After a change

A change made here, or one the user made in Deck Options (an Optimize, another limit), leaves two things out of
date. Offer both, and do neither without a yes:

- **The preset backup.** Until it is refreshed, it is the undo of the change. Say so, then offer the refresh by
  [`bim-preset` › Back up](../bim-preset/SKILL.md#back-up-refresh): `diff`, consent, `dump`,
  `git diff --stat backup/`. A user who wants to try the new value for a while keeps the old backup.
- **The "This collection" values in `docs/ANKI_TUNING.md`.** Run `check` again: its last table names the lines that
  differ. Show each line as it is and as it would be. On a yes, edit those values and nothing else on the line or
  in the file, then show `git diff docs/ANKI_TUNING.md`. Other mentions of the old value in `docs/`
  (`grep -n '<old value>' docs/*.md`) are recommendations, not this collection's settings: list them and leave them.

Commit nothing unless the user asks.

## 5. Undo: restore the preset

The backup holds the whole preset, so a restore undoes any change to it. Follow
[`bim-preset` › Restore](../bim-preset/SKILL.md#restore): read that section, then

1. run `python3 .claude/skills/bim-preset/scripts/anki_preset.py diff` and show what will change, as
   `setting: current → backup`;
2. ask the user to confirm and to **quit Anki themselves** (Cmd+Q). Never quit Anki yourself: closing can start a
   sync;
3. once they say Anki is closed, run the script with `restore`. It refuses while Anki is open; don't work around
   that;
4. report what it printed, with the path of the pre-restore snapshot, and tell the user to reopen Anki.

A restore that changes the weights leaves each card's stored memory state as it was until the card's next review.
Say so when the diff lists `fsrsParams`.

## Errors

- `Can't reach Anki`: the script's message says whether to start Anki or to check the add-on. Report it and stop.
- `Anki reported an error`: report the message; `get_fsrs_params` found no `Default` preset, or the add-on refused a
  call.
- `pass --profile`: more than one Anki profile has a collection. Ask which one, then add `--profile <name>` before
  the command.
- `uv` failing to fetch `anki==<version>`: report it. Don't fall back to an `anki` package of another version, and
  don't replace the dry run with the add-on's optimizer.
- `The optimizer refused`: the search holds too little history. That is a hold.
- A denied tool call: the guard hook or a permission rule refused it. Report which, and don't work around it.

Don't offer to sync with AnkiWeb: the user syncs by hand.
