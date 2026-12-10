---
name: bim-quiz
description: >
  Quiz the user in the chat on their Anki cards: ask a card's question, grade the free-text answer against the card's Back, explain what was missed, and suggest a rating. Asks the cards that are due in the default deck (everything, one topic, or an Anki search), and records a rating in Anki only for a due card and only when the user chooses one in that card's own dialog; every other answer is practice and leaves the schedule as it is. When too few cards are due, offers to fill up with cards that are not due, as practice only. Checks every recorded rating against Anki's review log at the end, and proposes a meta:: tag for a card the user keeps failing, so bim-fix can fix it. Second mode, apply: tasks that Claude builds from the cards the user has already learned in a scope, each one needing several of those cards at once (a command with combined flags, a pipeline, a config fragment, a scenario to decide, a symptom to diagnose, a process step to place), graded in the chat, never rated, and ending with at most three proposals for new cards, which bim-write drafts. Use when the user wants to be quizzed or tested on their cards or on a topic, to study or do their due reviews in the chat instead of Anki's window, or to practice a topic by typing answers: "quiz me on kafka", "test me on 10 git cards", "do my reviews here"; and for apply when they want exercises, tasks, scenarios, or a challenge on a topic beyond its cards: "grep exercises", "challenge me on kafka", "practice combining git commands", "apply what I know about hooks". Not for a drill deck inside Anki: that is bim-cram's.
argument-hint: "[topic or anki search] [n] [practice | apply]"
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

# BIM Quiz

Study cards by chatting: you ask a card's question, the user answers in their own words, and you grade the answer
against the card's Back, say what was missed, and suggest a rating. This skill's script picks the session's cards,
hands you one side of a card at a time, and checks afterwards. It makes no write to Anki.

**A quiz is practice unless the user says otherwise, card by card.** It makes two kinds of change, each only on
the user's own answer:

- a **rating** (`rate_card`), for a card that is due, with the rating the user chose in that card's dialog. No
  choice, no call: the card stays due and its schedule is as it was;
- a **`meta::` tag** on a card the user keeps failing, from one preview at the end, which puts the card in
  `bim-fix`'s queue.

**An apply session** (step 8) asks no card. You write tasks from the cards the user has learned in the scope,
each task needing several of them at once, and grade the answers. It rates nothing and writes nothing to Anki;
what it leaves is a short list of proposals for new cards, which `bim-write` drafts when the user asks.

It never changes a note's fields, its `topic::` or `bloom::` tags, a flag, suspension, or a deck, never resets a
card, never adds or removes `anchor`, and **never deletes a note**. Everything else goes to the skill that owns
it, by naming the command for the user to run:

- the text of a card → `/bim-fix nid:<id>`, once the note carries its `meta::` tag;
- a leech's diagnosis, with its look-alikes → `/bim-check nid:<id>`;
- a drill inside Anki that doesn't reschedule → `/bim-cram <topic or goal>`;
- a topic whose cards are suspended → `/bim-revive <topic>`;
- a wrong `topic::` or `bloom::` tag → `/bim-tag nid:<id>`; a fact with no card, and every new card → `bim-write`.

`topic/` and `docs/` are read-only reference material. Never edit them while using this skill.

## 1. Check Anki

!`python3 ${CLAUDE_PROJECT_DIR}/scripts/anki_mcp.py check --for "run a quiz"`

Do what the `Next:` line above says before anything else: don't read files, run scripts, or ask questions until it
says go on. Every skill that needs Anki runs this same check
([`docs/ANKI_MCP.md` › How the skills check](../../../docs/ANKI_MCP.md#how-the-skills-check)). If no `ANKI` line
appears above, run `python3 scripts/anki_mcp.py check --for "run a quiz"` from the repo root and follow its
output.

The one tool to load with ToolSearch: `rate_card`, and for an apply session none. Load `tag_batch` only when a
tag proposal is approved (step 6). The script makes every read itself. **Don't use `get_due_cards` or
`present_card`**: the first knows one deck's next card and no search, and returns the same card again while it
is unrated; the second sends the whole card template and stylesheet with every side
([`docs/ANKI_MCP.md` › The review tools](../../../docs/ANKI_MCP.md#the-review-tools)).

## 2. Scope and size

From `$ARGUMENTS` or the user's message:

| Argument                             | Meaning                                                  | Script option        |
|--------------------------------------|----------------------------------------------------------|----------------------|
| nothing                              | The due cards of `default`, 10 of them                   | none                 |
| a topic, or a branch of one          | Only its cards: `deck:default tag:<tag>`                 | `--query '<search>'` |
| an Anki search                       | Passed as given; add `deck:default` unless it has a deck | `--query '<search>'` |
| a number                             | How many cards to ask (1 to 200)                         | `-n <n>`             |
| `practice`, "don't record anything"  | A session where nothing is rated, due cards included     | `--practice only`    |
| "due only", "no practice cards"      | Never fill up with cards that are not due                | `--practice no`      |
| `apply`, "exercises", "tasks"        | An apply session: tasks built from the cards (step 8)    | `--apply`            |

Take `apply` from the user's words, not only from the keyword: exercises, tasks, scenarios, a challenge, "beyond
the cards", "combine what I know", "hands-on". With `apply`, a number is the number of tasks (5 unless given, 20
at most), and steps 3 to 5 are replaced by step 8.

A topic becomes a search on its root tag (`tag:topic::git`), and a branch on its own tag; a tag search matches
the tag and everything under it. Find the root in the topic's file, never from memory, and use a branch tag only
when the file defines it:

```bash
grep -m1 -H '^\*\*Root:\*\*' topic/*.md
```

## 3. Plan the session

From the repo root:

```bash
python3 .claude/skills/bim-quiz/scripts/anki_quiz.py plan [--query '<search>'] [-n <n>] [--practice <mode>]
```

It takes about a second. `is:due` is Anki's own search, and each card's deck, queue, and lapses come from a copy
of the collection file that the script makes in a temporary folder and deletes before it ends. Never copy the
collection yourself. A session's cards are of two kinds:

- **`due`**: Anki calls the card due, in its own deck. The user may rate it.
- **`practice`**: the card is in study and not due, or it sits in a filtered deck. **Never rated.** A filtered
  deck calls every card due whatever its real due day, and a rating in a deck that doesn't reschedule (a
  `#cram-*` deck) would only send the card home, out of the drill.

New, suspended, and buried cards are in neither. A note that isn't `xbasic`, or that holds a picture or a sound,
is left out and counted: the chat can't show it.

What the output asks of you:

- **`NO SESSION YET`**: fewer cards are due than the user asked for, and cards that are not due could fill up.
  Ask with `AskUserQuestion`, with the script's numbers in the question: **Fill up with practice cards** (they
  are never rated, so the schedule stays as it is) or **Due cards only**. When nothing is due, the second option
  is **Cancel**. Then run the command again with the `--practice` value that the script printed. Skip the
  question when the user already said which they want. When the script also prints an `--apply` line, the scope
  has enough answered cards for tasks: add **Apply tasks** as an option ("tasks built from what you have
  learned here; nothing is rated"), and go to step 8 if they choose it.
- **`NO SESSION`**: nothing to ask. Say so in a line, with the script's reason (for a suspended topic it names
  `/bim-revive`), and stop.
- **`QUIZ <session>`**: the session is planned and its record written. Tell the user in two or three lines: how
  many cards, how many of them are due and may be rated, how many are practice, and what was left out. Say once
  how it goes: they answer in their own words, `skip` passes a card, `stop` ends the session. When the session
  has due cards, add that they shouldn't review the same deck in Anki's window meanwhile: an answer there and a
  rating here would both be recorded.
- **`Not closed: …`**: an earlier session never got its summary. Mention it in a line; `close <session>` checks
  its ratings and keeps its record. Don't close it unasked in the middle of this one.

Then ask question 1, which the script printed last.

## 4. Ask, grade, rate

One card at a time, in the script's order.

**Ask.** Give the question as the script printed it, headed with its number (`3 of 10`). The text is already chat
text: card HTML turned into Markdown, `<pre>` as a code block. Add nothing: no tags, no card ID, no hint, no "this
one is about…". You have not read the Back yet, and must not: the script prints it only in the next step.

**Wait for the user's answer.** What else they may say:

- `skip`, `next`: grade the card `skipped` and ask the next one. Run `ask <session> <k+1>` for its text. The
  Back is not shown.
- "I don't know": that is an answer. Go on to the Back; the grade is `wrong`.
- "hint": run `answer` now, and give a hint that narrows the answer without stating it. The card can then be
  `partial` at best, and the suggested rating is Again: an answer that needed a hint was not recalled.
- `stop`, or anything that ends the session: go to step 5 with the cards asked so far.
- a question about something else: answer it briefly, then give the card's question again.

**Read the Back.** Only now:

```bash
python3 .claude/skills/bim-quiz/scripts/anki_quiz.py answer <session> <k>
```

It prints the card's Back, its tags, its lapses, a `Rating:` line, and under a rule the next question. Before it
allows a rating it asks Anki again whether the card is still due: a card answered, suspended, or pulled into a
filtered deck since the plan is practice from then on.

**Grade** the answer against the Back, as one of `right`, `partial`, `wrong`:

- **Grade the fact, not the wording.** A card tests one fact. A synonym, another word order, or an extra true
  detail is `right`.
- **A literal must be right**: a command, a flag, a class or key name, a value. Where the slip is the fact itself
  (`n` for `N`, `-r` for `-R`), the answer is `wrong`. A typo that changes nothing is `right`: say you read it
  as a typo.
- **Part of the fact** right and part missing or wrong is `partial`. Nothing right, or "I don't know", is `wrong`.
- **The Back is the reference, not your memory.** When the answer differs from the Back and is also true (another
  valid command, a question with two defensible answers), grade it `right`, say that the card wants something
  else, and keep the card for step 6. When you think the Back itself is wrong or out of date, check a fact a
  product defines in its official documentation before you say so; without a check, say that you doubt it and
  keep the card for step 6. Never mark a user wrong on your own recollection.
- **Be honest.** Don't round a `partial` up to spare the user: a generous grade schedules the card too far away
  ([`docs/ANKI_BEST_PRACTICES.md` › Grading Discipline](../../../docs/ANKI_BEST_PRACTICES.md#6-grading-discipline)).

**Show the result**, briefly:

1. the verdict in a word (**Right**, **Partly**, **Wrong**);
2. the Back as the script printed it. A trailing `[…]` on a Back is the card's own hint line;
3. what was missed or mixed up, in a line or two, from the card. One more line of why is welcome when it helps the
   fact stick. What goes beyond the card is your own knowledge: say so, and don't state a version-dependent fact
   you haven't checked.

**A practice card ends here**: no dialog, no `rate_card`. Say once per session that practice cards are not rated,
then ask the next question.

**A due card gets its dialog** (`Rating: ALLOWED`): one `AskUserQuestion` call, header `Rating`. The dialog can
cover the chat, so its question stands on its own: the card's number, the verdict, the Back when it fits in a
line, and "Record a rating in Anki?". Four options, the suggested rating first:

| The answer                                                              | Suggest           |
|-------------------------------------------------------------------------|-------------------|
| `right`                                                                 | **Good**          |
| `right`, and the user said they guessed, hesitated, or corrected a slip | **Hard**          |
| `partial`, `wrong`, "I don't know", or after a hint                     | **Again**         |

- the suggested rating, as the first option and marked `(Recommended)`;
- the other two of **Again**, **Hard**, **Good**;
- **Don't record**: practice only, the card stays due.

Give each option its meaning in a few words: Again "wrong or incomplete: the card is relearned today", Hard
"right, with effort or hesitation", Good "right, with normal effort". **Easy** has no button and is never
suggested: only the user knows that the answer was there at once, and they type `easy` in Other. Hard is a pass,
not a soft fail: never suggest it for an answer that was not right. You can't see how long the user took; they
can, which is why the choice is theirs.

What comes back:

- **A rating**: call `rate_card` with the card ID from the `Rating:` line and that rating (Again 1, Hard 2,
  Good 3, Easy 4). **Once.** Then one line, from the result's `new_interval`: `Recorded Good · next review in 14
  days`, or for a card that is now relearning `Recorded Again · relearning today`. Don't quote the result's
  `next_review` date: it can be a day early
  ([`docs/ANKI_MCP.md` › The review tools](../../../docs/ANKI_MCP.md#the-review-tools)).
- **Don't record**: no call. Say "not recorded" in two words.
- **Other, a rating word** (`easy`, `good`, `3`): that rating.
- **Other, a question or an objection** ("but `-R` works too?"): answer it, change the grade if they are right,
  and ask the dialog again.
- **Anything you can't read as a rating**: no call.

**Never call `rate_card`** for a practice card, for a card whose `Rating:` line says `NO`, before the Back was
shown, without the user's choice in that card's dialog, or a second time for the same card. A rating can't be
corrected by rating again: that records a second answer. If the call fails, say so and go on without a rating:
don't retry, since the first call may have gone through, and step 5 shows whether it did.

**A rating recorded by mistake**: Anki's `Edit → Undo` takes back the last answer, as long as nothing else was
changed in Anki since. Say that. Call `gui_undo` only when the user asks for it right after the rating.

Then ask the next question, which `answer` printed under the rule. In a session of more than 10 cards, save the
grades every 10 cards, so a long conversation can't lose them:

```bash
python3 .claude/skills/bim-quiz/scripts/anki_quiz.py mark <session> 1=right:good 2=wrong:again 3=partial 4=skipped
```

Each item is `<k>=<grade>`, with `:<rating>` only where `rate_card` was called for that card.

## 5. Close the session

After the last card, or when the user stops:

```bash
python3 .claude/skills/bim-quiz/scripts/anki_quiz.py close <session> 9=right:good 10=wrong
```

with every grade not yet saved by `mark`. It reads Anki's review log from a fresh copy of the collection and
checks it against the session: each rating that was recorded is there once, with that rating, and no other card
of the session got an answer. Then it prints the summary and writes the record,
`reports/quiz/<session>.json` (IDs, grades, and ratings, no card text, not committed).

- **`In Anki's review log`** is the number to report as recorded: it is what Anki holds, not what you remember.
- **`DOES NOT MATCH`**: give the user each line as it is. A rating that is missing was not recorded: the card is
  still due, and the next quiz or Anki asks it again. An answer you didn't record is usually a review the user
  did in Anki during the session. Never rate again to repair a line.
- **`Answered Again`**: those cards are relearning and come up again today, in Anki or in another quiz.
- **`Keeps failing`** and **`Missed once`**: step 6.

## 6. Cards that keep failing

A card missed once is ordinary forgetting: the desired retention says how many answers are meant to fail. It
gets no tag. Propose a `meta::` tag only for:

- a card in the script's **Keeps failing** list: missed in this session, and before (Anki's `leech` tag, 3 or
  more lapses, an Again in the 30 days before, or a miss in an earlier quiz);
- a card the session showed to be at fault whatever its history: the user called it wrong, outdated, or unclear,
  or gave an answer that fits the question and is not the Back.

Read once per conversation: [`docs/ANKI_SYSTEM.md`](../../../docs/ANKI_SYSTEM.md) (`meta::` Tag Taxonomy, Leech
Protocol) and `bim-tag`'s
[Change tags on existing notes](../bim-tag/references/tag-rules.md#change-tags-on-existing-notes). Use only tags
the taxonomy lists. You heard the user's wrong answers, which no other skill does: choose the tag from what they
showed, by the Leech Protocol.

| What the answers showed                                                 | Proposal                                            |
|-------------------------------------------------------------------------|-----------------------------------------------------|
| The answer was another card's fact, or mixed two similar things up      | `meta::needs-context`; name what it was mixed with  |
| One part came and the others didn't; the Back holds several facts       | `meta::needs-split`                                 |
| The answer fits the question and is not the Back                        | `meta::ambiguous`                                   |
| The user couldn't tell what the question asks                           | `meta::needs-rewrite`, or `meta::needs-simplify`    |
| The claim is abstract, and the user couldn't apply or picture it        | `meta::needs-example`                               |
| The user doubts the Back, or the documentation says otherwise           | `meta::not-sure`; say what the documentation says   |
| Nothing shows why it fails                                              | `meta::needs-review`, with what happened            |
| The fact needs knowledge the user doesn't have yet                      | No tag: name the foundation cards for `bim-write`   |
| The user says the card isn't worth knowing                              | No tag: the soft delete is a step they ask for      |

- **A note that already carries a `meta::` tag** is in the queue: propose nothing more unless you found a
  problem its tag doesn't cover, and name `/bim-fix nid:<id>` for it.
- **A leech you can't diagnose from the answers** goes to `/bim-check nid:<id>`, which lists the cards it may
  be confused with.
- Never propose a `topic::` or `bloom::` change, and never add or remove `anchor`. A wrong one is a line in the
  report: `/bim-tag nid:<id>`.
- This skill doesn't soft-delete. A card that should go is named in the report; the user asks for the soft delete
  as a separate step ([`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../docs/ANKI_SYSTEM.md#deleting-cards)).

With nothing to propose, skip to step 7. Otherwise these are tag-only changes: follow `bim-tag`'s
[Preview and confirm](../bim-tag/references/tag-rules.md#preview-and-confirm), with a **Finding** column that
says what the user's answer showed:

| Note ID | Front (first ~60 characters) | Finding | Added |
|---------|------------------------------|---------|-------|

Ask **Apply all**, **Review one by one**, or **Cancel**. Apply with one `tag_batch` call, an `add` operation per
tag, per [`tag-rules.md` › Apply](../bim-tag/references/tag-rules.md#apply). Every other tag on the note stays.
If a call fails, stop, report what was and wasn't applied, and don't retry on your own.

## 7. Report

In a few lines:

- the cards asked, and how many were right, partly right, and wrong;
- the ratings recorded, with the script's numbers from the review log, and how many cards stayed practice;
- the cards that are relearning, and how many due cards the scope still holds, when the script named any;
- the `meta::` tags added, with the note IDs.

Then the next steps, each with its command: `/bim-fix nid:<ids>` for the tagged cards, `/bim-check nid:<id>`
for a leech left undiagnosed, `/bim-tag nid:<id>` for a wrong tag, and `/bim-quiz` again for the cards still due.
The tag can't carry what the user's answers showed: say that `/bim-fix`, run in this conversation, has the Finding
to start from.
When `close` printed an `Apply:` line and most answers of a topic's session were right, name
`/bim-quiz <scope> apply` in one line as the step after recall: tasks that need several of these cards at once.
Don't start `/bim-fix`, `/bim-check`, `/bim-tag`, `/bim-cram`, or `/bim-revive` yourself: name the command and
let the user run it. Don't offer to sync with AnkiWeb: the user syncs by hand.

## 8. An apply session

For `apply` (step 2). It replaces steps 3 to 5: no card is asked, and **`rate_card` is never called**. The rules
for the tasks are in [references/apply-tasks.md](references/apply-tasks.md): read it once per conversation,
before you write the first task.

**Plan.** From the repo root:

```bash
python3 .claude/skills/bim-quiz/scripts/anki_quiz.py plan --apply [--query '<search>'] [-n <tasks>]
```

- **`NO SESSION`**: the scope has fewer than 6 answered cards (in study, with an interval of a day or more). Say
  so with the script's count, and its line on suspended cards when it prints one. A topic the user has not
  learned yet has nothing to apply.
- **`APPLY <session>`**: the session's record is written, and the **pool** follows: the answered cards of the
  scope, numbered, by area of the tag map, each with both sides. A scope of more than 60 cards gives 40 from a
  few areas. Say which, and that a narrower scope picks the area (`/bim-quiz linux grep apply`).

**The pool is for you.** The user sees no pool card, no card number, and no note ID before they answered the
task built on it. `pool <session>` prints it again when a long conversation has lost it.

**Write the tasks**, all of them, each with your own reference answer, before you ask the first one. Choose the
forms from what the pool's Backs hold: commands, patterns, code, configuration, concepts, a method, or terms
each have their own forms in `apply-tasks.md`. Then save each task's form and source cards:

```bash
python3 .claude/skills/bim-quiz/scripts/anki_quiz.py tasks <session> 1=combine-flags:8,50,53 2=repair:11,13,28
```

Each item is `<k>=<form>:<i>,<i>`, the cards by their numbers in the pool. Write fewer tasks than planned when
the pool gives fewer honest ones, and say so.

**Tell the user** in two lines what comes: how many tasks, built from the cards they have learned in which
areas; that nothing is rated and no schedule changes; that they answer as they would type it at work, and that
`skip`, `hint`, and `stop` work as in a quiz.

**Ask** one task at a time, headed `Task 2 of 5`. Give the task and nothing else: no source card, no hint.

**Grade** as `apply-tasks.md` › Grading says: against the goal, so any answer that reaches it is `right`. Then
show, briefly:

1. the verdict in a word;
2. an answer that works, and the user's own when it is right and different;
3. the cards it was built from, each by its fact in a few words;
4. for each part that was missed: the card behind it, with its Back. A missed part that no pool card holds is
   not the user's miss by the cards: say so.

There is no dialog and no rating: a task tests several cards at once, so a rating on any one of them would be
false. A card whose fact was missed stays as it is and comes up in its own reviews.

**Close** after the last task, or when the user stops:

```bash
python3 .claude/skills/bim-quiz/scripts/anki_quiz.py close <session> 1=right 2=partial:13 3=wrong:8,50
```

Each item is `<k>=<grade>`, with `:<i>,<i>` for the source cards whose fact the answer missed. In a session of
more than 10 tasks, save them with `mark` every 10. The script writes the record (each task's form, source
cards, and grade; no task text and no card text) and reads the review log: an answer on a pool card since the
session started is a review the user did in Anki meanwhile. Give them the number when there is one.

**Propose cards**, as `apply-tasks.md` › From a task to a card proposal says: at most three, from the misses
only, and none when the tasks showed no gap. List them numbered, one line each. Write no Front and no Back:
when the user asks for the cards ("write 1 and 3"), follow `bim-write` from its start with those proposals as
the request. It checks the facts, compares each draft with the deck, and shows the batch for the user's choice.

**A pool card at fault** (wrong, out of date, or two cards that the user mixed up) goes through step 6: the same
table, the same preview.

**Report** in a few lines: the tasks and their grades; the cards whose fact was missed, each by its fact and
note ID; the proposals. Then the next steps: `/bim-quiz <scope> apply` again builds other tasks, and from a
large scope draws other areas; `/bim-quiz <scope>` asks the cards that are due. Don't offer to sync with
AnkiWeb.
