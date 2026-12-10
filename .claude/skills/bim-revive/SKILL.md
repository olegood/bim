---
name: bim-revive
description: >
  Bring a topic's suspended cards back into study, a day's batch at a time, over as many sessions as it takes. Measures the topic (cards in study, suspended, held back, their recall now), works out how many cards fit today from the user's usual day of answers and what is already due, and unsuspends that batch after approval: anchors first, then cards that are not yet due, then overdue cards with the best remembered first, then never-studied cards within the day's new-card room. Takes a goal (an exam by a date, an interview, a project) to order the topic by that goal's tiers. Keeps a record and a progress file, so a later session goes on where the last one stopped; asking for a topic that is already in study only reports that nothing is left to bring back. Never unsuspends a deletion candidate, and holds back cards that wait for a fix. Use when the user wants to revive, resume, restore, or bring back a topic, unsuspend a topic's cards gradually, get back into a topic after a break, asks what is left to bring back, or wants today's batch of a revival.
argument-hint: "[<topic | branch | revival>] [<goal> [by <date>]] | undo [batch] | close"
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
  version: "1.0.1"
---

# BIM Revive

Bring a topic back into study after a break: its suspended cards return a day's batch at a time, in an order
that serves the user, at a pace their days can carry. A revival runs over many sessions. **Each session brings
back one batch, after the user approves it**, and nothing else.

The one thing this skill changes in Anki is **suspension**: it unsuspends the cards of an approved batch
(`card_unsuspend`), and an undo suspends again the cards a batch brought back that were not answered since
(`card_suspend`). It never changes a note's fields, tags, flags, deck, or scheduling, never resets a card, never
changes a deck option, never adds or removes `anchor`, and **never deletes a note**. This skill's script measures,
plans, records, and verifies. It makes no write to Anki: you make the calls it prints.

A card comes back as it was: with its interval, its due day, and its memory state. FSRS reschedules it from the
user's next answer, so a revival needs no reset
([`docs/ANKI_RECOVERY.md` › Bringing a Topic Back](../../../docs/ANKI_RECOVERY.md#bringing-a-topic-back)).

**Held back.** Some suspended cards are not this skill's to bring back. They stay suspended, and the report names
the command that deals with each kind:

| Held                                            | Why                                                      | Goes to                          |
|-------------------------------------------------|----------------------------------------------------------|----------------------------------|
| A deletion candidate (`meta::delete-candidate`) | It is on its way out. **Never unsuspended**              | The user, by hand in the browser |
| A red flag without that tag                     | A soft delete that lost its tag                          | `/bim-check`                     |
| A note in an open `bim-review` batch            | The review may rewrite it, and a rewrite resets the card | `/bim-review <name>`             |
| Any other `meta::` tag                          | The fix resets the card anyway                           | `/bim-fix`, which can unsuspend  |
| Anki's `leech` tag                              | It was failing before the break                          | `/bim-check`, the Leech Protocol |
| In learning with 3 or more lapses               | It never consolidated                                    | `/bim-check`                     |
| A card in another deck than `default`           | The day's numbers are those of `default`                 | `/bim-review deck:<name>`        |

Everything else goes to the skill that owns it, by naming the command for the user to run:

- knowledge that went out of date during the break → `/bim-retire <topic>`;
- a drill before or beside the revival → `/bim-cram <topic>`, which doesn't reschedule;
- the deck options and the desired retention → `/bim-preset`, `/bim-fsrs optimize`;
- the cards a review parked, a batch of that review at a time → `/bim-review <name> release`.

`topic/` and `docs/` are read-only reference material. Never edit them while using this skill.

## 1. Check Anki

!`python3 ${CLAUDE_PROJECT_DIR}/scripts/anki_mcp.py check --for "revive a topic"`

Do what the `Next:` line above says before anything else: don't read files, run scripts, or ask questions until it
says go on. Every skill that needs Anki runs this same check
([`docs/ANKI_MCP.md` › How the skills check](../../../docs/ANKI_MCP.md#how-the-skills-check)). If no `ANKI` line
appears above, run `python3 scripts/anki_mcp.py check --for "revive a topic"` from the repo root and follow its
output.

The tools to load with ToolSearch: `card_unsuspend`, and for an undo `card_suspend`. The script makes every read
itself.

## 2. What the user asked for

List the revivals first, from the repo root. Each is a record in `backup/revive-log/` (not committed):

```bash
python3 .claude/skills/bim-revive/scripts/anki_revive.py status
```

Then read `$ARGUMENTS` or the user's message:

| Argument                                      | Meaning                                                     |
|-----------------------------------------------|-------------------------------------------------------------|
| nothing                                       | One revival is open: its batch of today (step 6). None: ask |
| a revival's name, or its topic (`git`)        | That revival's batch of today (step 6)                      |
| a topic or a branch with no revival yet       | Measure it (step 3), then start one if cards are suspended  |
| a goal with it (`k8s for CKAD by 2027-02-01`) | The goal orders the topic (step 4). On a revival: change it |
| `<name> undo [batch]`                         | Take a batch back (step 9)                                  |
| `<name> close`                                | Close the revival (step 10)                                 |
| "more", "40 more", "only the anchors"         | Another amount for today, at the user's word (step 6)       |

A revival's name is the topic's root (`git`), or the last parts of a branch with hyphens (`k8s-network`). One
revival per scope: a second request for the same topic goes on with the first.

**An open revival comes before a new one**, in a later session as in this one. The record is the memory: before
you start anything, compare the request with the search of each open revival in the list, shown after its name.
The same scope is that revival: go on with it, whatever name the user used ("continue bringing kubernetes
networking back" is `k8s-network`). A scope that overlaps an open revival's (a branch of its topic, or the topic
above its branch) is a question, with that revival named: go on with it, or start a second one, which shares the
day's room. A closed revival is never reopened: say when it was closed, measure the scope (step 3), and when
cards are suspended again, ask before a new revival of it under another name. A revival whose last batch is
`recorded, not verified` was interrupted: step 6 says `PENDING`, and `verify` comes before anything else.

Find a topic's root in its file, never from memory:

```bash
grep -m1 -H '^\*\*Root:\*\*' topic/*.md
```

The search is `tag:topic::<root>`, or `tag:<tag>` for a branch. A tag search matches the tag and everything under
it. Never revive the whole collection in one revival: ask which topic first. Several topics are several revivals,
and they share the day's room, so say that two at once take twice as long each.

Read once per conversation: [`docs/ANKI_RECOVERY.md` › Bringing a Topic
Back](../../../docs/ANKI_RECOVERY.md#bringing-a-topic-back) (the order and the day's amount, with the evidence
behind them) and [`docs/ANKI_SYSTEM.md` › anchor](../../../docs/ANKI_SYSTEM.md#anchor).

## 3. Measure

For a scope with no revival yet:

```bash
python3 .claude/skills/bim-revive/scripts/anki_revive.py start <name> --query '<search>' --dry-run
```

It takes a few seconds and writes nothing. It finds the notes with `find_notes`, and reads every card's state from
a copy of the collection file that it makes in a temporary folder and deletes before it ends. Never copy the
collection yourself. It checks that copy against Anki and refuses to go on when the two disagree.

How to read the output:

- **Scope**: the cards in study, and the cards to bring back: `started` cards (`overdue`, or `not yet due`) and
  cards `never studied or reset`.
- **Held back**: one line per kind, with the command that deals with it. Give these lines as they are.
- **Recall**: FSRS's estimate for the started cards now, worked out as Anki's `prop:r` search does. A card keeps
  being forgotten while it is suspended, so this is the number that says how much is left.
- **The recovery doc's matrix**: the cell the gap and the recall fall in
  ([The Recovery Matrix](../../../docs/ANKI_RECOVERY.md#the-recovery-matrix)). Say it in one line and what it
  means here:
  - *Clear-and-Continue*, *Selective Reset*: bring the topic back as it is. The leeches and the cards that never
    consolidated are already held.
  - *Rebuild-from-Cram*: much is forgotten, so the order matters: recommend a goal in step 4.
  - *Full Reset*: the doc's audit comes first: `/bim-review <topic>` reads every card, and the Forget is the
    user's own step in Anki. This skill never resets. The cards come back afterwards as never-studied cards.
- **Once back and on schedule**: the reviews a day the topic adds for good. It is the honest price of the
  revival: say it beside the reviews a day the user has now.
- **Your usual day**, **due now**, **answered today**: what the day's room is worked out from.
- **If each day's batch is answered**: the dates each stage is back by, at today's numbers. An estimate.

**`ACTIVE: nothing to bring back`**: the topic is in study. Say so in two lines, with the cards in study and any
held lines, and stop. Start no revival and ask nothing.

## 4. The order

The script orders every revival the same way, and the user chooses only what comes first among the topic's areas:

1. **Anchors**, before everything: the system's rule is that anchors stay in study
   ([`docs/ANKI_SYSTEM.md` › anchor](../../../docs/ANKI_SYSTEM.md#anchor)).
2. **The goal's tiers**, when the revival has a goal, then the rest of the topic.
3. Inside each of these: started cards that are **not yet due** (they cost no review today, and waiting only
   makes them late), then **overdue** cards with the best remembered first, then **never-studied** cards in the
   order of the map in `topic/`, once the started cards of their stage and of the stages before it are back.

**No goal named.** Ask once with `AskUserQuestion`: **The topic as it is** (Recommended, unless the matrix read
*Rebuild-from-Cram*), **Core of the topic first**, or **A goal** (an exam, an interview, a project: the user types
it, with a date if there is one). **The topic as it is** needs no tiers: go to step 5.

**A goal, or the core.** The tiers are worked out the way `bim-cram` works them out, with no deck built. Read
`bim-cram`'s [4. Find the topics](../bim-cram/SKILL.md#4-find-the-topics) and
[5. Work out the priorities](../bim-cram/SKILL.md#5-work-out-the-priorities) and follow them for this goal: the
taxonomy files, the exam guide for a named exam, tier 1 and tier 2 as lists of `topic::` tags from the files, and
never a guessed tag. Everything the tiers don't name is the rest, and comes last: nothing is left out of a
revival. Write the tiers to a file in the scratchpad:

```json
[{"name": "Tier 1", "why": "workloads and config: 45% of the exam", "tags": ["topic::k8s::workloads"]},
 {"name": "Tier 2", "why": "networking and storage", "tags": ["topic::k8s::network", "topic::k8s::storage"]}]
```

Run step 3's command again with `--goal '<the goal>' --tiers <file>`, and `--date YYYY-MM-DD` when the goal has a
day. The `Order:` line now counts each tier. Calibrate as `bim-cram` does: a tier 1 that holds more than about a
third of the cards is not a priority any more.

**The tiers live in the revival's record and nowhere else.** Never tag a card with them and never write them into
`topic/`.

**A date.** The script says whether the goal's tiers are back by the date at the user's usual day. When they are
not, say by how much and offer what fits, with what each costs:

- fewer tags in the tiers;
- a higher pace: `--pace <answers a day>`. Say what it means in answers and minutes a day beside the usual day;
- the started cards by the date, the never-studied ones after it.

The user chooses. Cards should be back about a week before the day, so that each is answered at least once on its
schedule; the last days belong to a drill ([`docs/ANKI_CRAMMING.md`](../../../docs/ANKI_CRAMMING.md),
`/bim-cram <goal>`).

## 5. Start

Show the user the measurement in a few lines (the scope, the held lines, the recall and the matrix, the price in
reviews a day, the order with its counts, the dates), and ask with `AskUserQuestion`: **Start**, or **Cancel**.
Changes typed in "Other" (another order, a pace, a narrower scope) are applied and shown again. Then:

```bash
python3 .claude/skills/bim-revive/scripts/anki_revive.py start <name> --query '<search>' \
  [--goal '<goal>' --date <day> --tiers <file> --pace <n>]
```

It writes the record, `backup/revive-log/<name>.json` (the scope, the goal and its tiers, later every batch: IDs
and numbers, no card text), and the progress file, `reports/revive/<name>.md`. The script writes both; never edit
them by hand. Starting changes nothing in Anki. Go on to step 6 in the same turn.

To change the order of a revival that runs, at the user's word: `anki_revive.py intent <name> --goal … --tiers …`
(`--clear` drops the goal). It orders the cards still to come; the batches already out stay as they are.

## 6. Today's batch

```bash
python3 .claude/skills/bim-revive/scripts/anki_revive.py today <name> \
  --out <scratchpad>/revive-<name>.json --list <scratchpad>/revive-<name>.md
```

It reads Anki again, so the plan is of this moment: cards the user unsuspended, fixed, or deleted in the meantime
are simply no longer in it. It changes nothing. It ends in one of five ways:

| The output says        | Do                                                                                     |
|------------------------|----------------------------------------------------------------------------------------|
| `ACTIVE: nothing left` | Every card is back. Report it, and close the revival (step 10)                         |
| `PENDING`              | A batch was recorded and not verified: run `verify` first (step 7), then `today` again |
| `DONE FOR TODAY`       | Today's batch is out. Report the progress and when the last card is back. Don't ask    |
| `NO BATCH TODAY`       | Nothing fits today. Give the reason as printed: usually "answer today's cards first"   |
| `Today's batch: …`     | Show it and ask (below)                                                                |

**The day's amount** is the script's, from three rules
([why](../../../docs/ANKI_RECOVERY.md#bringing-a-topic-back)):

- **Overdue cards**: the user's usual day (the median of graded answers per study day over the last 30 days, at
  least 10) less the cards due now, and at most 50 cards that cost a review. An overdue card costs one answer
  plus its chance of being forgotten. Cards due now come first: with a full queue the room is 0.
- **Cards not yet due** cost nothing today, so every one at the front of the queue comes back.
- **Never-studied cards**: `bim-fix`'s budget for the day (`groom_budget.py`), which the two skills share. It is 0
  while reviews are overdue, so the never-studied cards wait until the returned backlog is answered.

One batch per Anki day. Don't recompute the numbers and don't round them.

**Show the user**, before asking:

1. the progress in two lines: in study, still to come, held back, and what became of the last batch (the
   `Brought back so far` and `first answer` lines);
2. today's batch with the script's numbers: how many cards, how many cost a review today and about how many
   answers and minutes, how many are never studied, and the stages they come from;
3. the anchors of the batch (note ID and the start of the Front, as printed), and the path of the `--list` file,
   which holds every card;
4. what is left after it, and the dates of the forecast;
5. how it comes back: `/bim-revive <name> undo`.

Then ask with one `AskUserQuestion` call: **Bring back**, or **Cancel**. Apply nothing before the answer.

**Another amount, at the user's word only.** "More today", "40 more", "only the anchors", "no new cards today":
run `today` again with `--room <answers>` and `--new <cards>` (`--more` on a day that already has a batch), and
say what it costs before asking: the answers and minutes today, and that every card brought back early is a
review that comes due on the same days as the others. `--room 0 --new 0` gives the cards that are not yet due
only. Never raise the amount yourself, and **never push to finish a revival**: the pace is the user's.

**When the first answers disappoint.** The `first answer` line compares the returned overdue cards with what FSRS
expected. Under 70% right on 20 or more answers, more is forgotten than the estimate says: tell the user, and
offer a goal's order (step 4) or `/bim-cram <topic>` for a relearning pass that leaves the schedule alone. Don't
change the amount on your own.

## 7. Record, apply, verify

Only what the user approved, in this order.

**Record.** The record comes before the write:

```bash
python3 .claude/skills/bim-revive/scripts/anki_revive.py record --preview <scratchpad>/revive-<name>.json
```

It reads the batch's cards once more and refuses if one changed since the batch was shown (a suspension, a tag, a
flag, a reset, a new Anki day): then run `today` again and show it again. Otherwise it writes the batch into the
record, with the state of every other suspended card, and prints the calls.

**Apply.** Make the printed `card_unsuspend` calls in their order.

- Copy each call's arguments exactly as printed. Never retype, reorder, or merge the ID lists, and never build
  one from memory or from an earlier output.
- `card_unsuspend` reports the number of IDs it was sent, whatever it changed: only verify says what happened.
- A long batch prints its calls in slices: `anki_revive.py calls <name> --from 1 --to 3`.
- If a call fails, stop. Make no further call and don't retry: go to verify and report.

**Verify.** Always, also after a failure:

```bash
python3 .claude/skills/bim-revive/scripts/anki_revive.py verify <name>
```

It reads Anki again and checks that every card of the batch is in study and that none is a deletion candidate. It
also checks that nothing **outside** the batch changed its suspension since the record: that is how a mistyped ID
shows, and how a deletion candidate that came back by mistake shows.

- `is as recorded`: the batch is out. Go on to the report.
- Differences inside the batch: report them as printed. The user decides between making the calls again and
  `/bim-revive <name> undo`. A batch that was recorded and never applied is dropped by `undo`.
- A change outside the batch: report the IDs and ask. If the user made that change in Anki in the meantime, run
  verify again with `--accept-outside`. If not, it is a stray write: show the user the card, and suspend it again
  only on their word.

## 8. Report

Lead with the answer in two or three lines: how many cards came back, how many of them wait for an answer today,
and what is still to come. Then, only what applies:

- **Today**: the cards are in the normal queue of `default`. Answering them is the revival: a card answered right
  after a long gap gets a longer interval than it had, a card answered Again is relearned in the same session.
  Grade honestly ([`docs/ANKI_BEST_PRACTICES.md` › Grading
  Discipline](../../../docs/ANKI_BEST_PRACTICES.md#6-grading-discipline)).
- **Next**: `/bim-revive <name>` on another day gives that day's batch. A day skipped costs nothing: the plan is
  read from Anki each time.
- **The held cards**, with the lines the script printed.
- **The progress file**: `reports/revive/<name>.md`.
- **The way back**: `/bim-revive <name> undo`.

Don't start `/bim-fix`, `/bim-check`, `/bim-review`, `/bim-retire`, or `/bim-cram` yourself: name the command.
Don't offer to sync with AnkiWeb, and don't offer to schedule the next session: the user runs it by hand.

## 9. Undo: take a batch back

An undo suspends again **only the cards that batch brought back, and only those not answered since**:

| The card                                | The undo                                 |
|-----------------------------------------|------------------------------------------|
| Brought back by the batch, not answered | Suspended again. It keeps its schedule   |
| Answered since                          | Left in study: it is in review now       |
| An anchor                               | Left in study: anchors are not suspended |
| Suspended again by hand, or deleted     | Left as it is, and counted               |

1. **Preview**: `anki_revive.py undo <name> [<batch>]`. Without a batch it takes the last one that still has
   cards in study. It changes nothing. Show its numbers: the cards suspended again, and what is left with the
   reason.
2. **Ask**: **Take back**, or **Cancel**.
3. **Record and apply**: `anki_revive.py undo <name> <batch> --token <token>`. It refuses if anything changed
   since the preview. It writes the undo into the record and prints the `card_suspend` calls. Make them under the
   rules of step 7, and compare each call's count with its `expect:` line.
4. **Verify**: `anki_revive.py verify <name>`, as in step 7. The cards taken back are part of the plan again, and
   return with a later batch.

To suspend an anchor, or a card that was answered, is not an undo: the user does that by hand in the browser.

## 10. Close

When `today` says nothing is left:

```bash
python3 .claude/skills/bim-revive/scripts/anki_revive.py close <name>
```

`--as-is` closes a revival with cards still suspended, only when the user says to leave them. It writes the
result into the progress file. Then report in a few lines: the cards brought back and over how many batches, the
held cards with their commands, and what the recovery doc says comes after
([Quick Reference › After recovery](../../../docs/ANKI_RECOVERY.md#quick-reference)): new cards at the usual rate
again, and `/bim-fsrs optimize` only after two to four weeks of steady reviews. A closed revival's record stays;
a new revival of the same topic takes another name.

## Errors

- `Can't reach Anki`: the script's message says whether to start Anki or to check the add-on. Report it and stop.
- `Anki reported an error`: usually a search Anki can't parse. Fix the search; quote a tag that holds special
  characters.
- `No note matches`: check the topic's root with the grep of step 2.
- `Anki and the copy of its collection file disagree`: a change was in flight. Run the command again; nothing was
  recorded. A day number that is not Anki's is reported the same way: report it and stop.
- `The cards changed since the batch was shown`: run `today` again and show it again. The approval was for another
  state.
- `Recall check`: the script's curve no longer matches Anki's search. The batch is still safe, but its order and
  its cost are rough: say so, and that `anki_revive.py` needs a look.
- `the budget script failed`: no never-studied card is planned today. Report the reason; the started cards go on.
- `Not in topic/`: a tier names a tag no file defines. Use the file's tags, or hand the missing one to
  `/bim-topic <topic>`.
- `pass --profile`: more than one Anki profile has a collection. Ask which one, then add `--profile <name>` before
  the command (`anki_revive.py --profile <name> today …`).
- A denied tool call: the guard hook or a permission rule refused it. Report which, and don't work around it.
