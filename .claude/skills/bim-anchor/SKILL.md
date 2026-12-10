---
name: bim-anchor
description: >
  Look after the Anki cards tagged anchor, the short list of knowledge the user must not forget. Two modes. lapsed (read-only): which anchors were answered Again lately, lapsed earlier and have not recovered, keep lapsing, or are past due with falling recall, and how many are suspended and out of review. audit: read every anchor for accuracy and for whether it is still current, check that each still deserves the tag and that the list is still small, queue fixes with meta:: tags, and remove anchor only where the user decides. Use when the user asks how their anchor cards are doing, which anchors lapsed or are at risk, for an audit or a review of the anchor list, whether the anchor list has grown or still fits, or for the anchor step of the weekly or monthly maintenance. Not for drilling: an anchor drill deck is bim-cram's.
argument-hint: "[lapsed | audit] [days] [topic or anki search]"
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
  version: "1.0.4"
---

# BIM Anchor

Look after the notes tagged `anchor`: the load-bearing cards, whose quiet failure is expensive
([`docs/ANKI_SYSTEM.md` › anchor](../../../docs/ANKI_SYSTEM.md#anchor)). `lapsed` says which anchors are at risk
right now. `audit` checks that every anchor is still right, still current, and still worth the tag. The numbers come
from this skill's script; you read them, and in an audit you read the cards.

`lapsed` is **read-only**: it changes nothing in Anki and writes no file. `audit` makes two kinds of change, each
only after the user approves it:

- a `meta::` tag on an anchor that needs a fix, which puts it in `bim-fix`'s queue;
- the removal of `anchor` from a note, when the user decides the note no longer needs it. This is the only skill
  that removes `anchor`, and it never adds it: the user tags an anchor by hand.

It never changes a note's fields, note type, deck, flags, suspension, or scheduling, and it **never deletes a note**.
Everything else goes to the skill that owns it, by naming the command for the user to run:

- the card text → `/bim-fix`, once the note carries its `meta::` tag;
- card-rule problems and a leech's diagnosis → `/bim-check "tag:anchor"`;
- a drill that doesn't reschedule → `/bim-cram anchor cards`;
- `topic::` and `bloom::` tags → `/bim-tag "tag:anchor"`.

It stores no priorities. `anchor` is the one importance mark the system has, and which notes carry it is the
user's decision.

`topic/` and `docs/` are read-only reference material. Never edit them while using this skill.

## 1. Check Anki

!`python3 ${CLAUDE_PROJECT_DIR}/scripts/anki_mcp.py check --for "check your anchor cards"`

Do what the `Next:` line above says before anything else: don't read files, run scripts, or ask questions until it
says go on. Every skill that needs Anki runs this same check
([`docs/ANKI_MCP.md` › How the skills check](../../../docs/ANKI_MCP.md#how-the-skills-check)). If no `ANKI` line
appears above, run `python3 scripts/anki_mcp.py check --for "check your anchor cards"` from the repo root and follow
its output.

The script makes every read itself. `lapsed` needs no `mcp__anki__*` tool, so skip the ToolSearch that the `Next:`
line asks for. `audit` needs only `tag_batch` and `find_notes`: load them when there is an approved change to apply.

## 2. Mode and scope

From `$ARGUMENTS` or the user's message:

| Argument                  | Meaning                                              | Script option        |
|---------------------------|------------------------------------------------------|----------------------|
| `lapsed`, or nothing      | The anchors at risk (step 3)                         | `lapsed`             |
| `audit`                   | The full check of the set (step 4)                   | `audit`              |
| a number                  | The window in days (7 for `lapsed`, 30 for `audit`)  | `--days <n>`         |
| a topic or an Anki search | Only the anchors that match                          | `--query '<search>'` |

The scope is every note tagged `anchor`, in any deck. A topic becomes a search on its root tag
(`tag:topic::git`). Find the root in the topic's file, never from memory:

```bash
grep -m1 -H '^\*\*Root:\*\*' topic/*.md
```

Anything that already reads as an Anki search is passed as given. The script adds `tag:anchor` itself.

## 3. `lapsed`: the anchors at risk

From the repo root:

```bash
python3 .claude/skills/bim-anchor/scripts/anki_anchor.py lapsed [--days <n>] [--query '<search>']
```

It takes about a second and changes nothing. It reads the anchors and each card's memory state through the add-on,
and the review log from a copy of the collection file that it makes in a temporary folder and deletes before it
ends. Never copy the collection yourself. The text shows the first 15 rows of each list; `--limit 0` prints every
row, and `--json <scratchpad>/anchor.json` writes them all.

How to read the output:

- **A day** is an Anki day: it ends at the rollover hour printed on the second line.
- **Cards by state**: `in review`, `suspended`, `buried`, and `new` (never studied, or reset). A suspended anchor
  gets no reviews and stays out of every filtered deck, drills included.
- **Estimated recall** places each started card in a band with Anki's own `prop:r` search, so the bands are the
  browser's. The top band starts at the desired retention of the `Default` preset.
- **Answered Again** in the window: a lapse (a review card answered Again; `held` is the interval it had), or Again
  in a filtered deck (`in a drill`: a cram or an anchor drill, which leaves the card's schedule as it was).
- **Lapsed earlier, not recovered**: the last lapse is older than the window, and the card's FSRS stability is still
  below `held`, the longest interval it had when it lapsed. FSRS stability only falls at a lapse, so this list and
  the one above are the anchors whose stability fell and has not come back.
- **Repeat lapsers**: Anki's `leech` tag, or 3 or more lapses.
- **Recall falling**: the card is past its interval, hasn't been reviewed, and its recall is below the desired
  retention. For a card in review this means overdue. For a suspended card it means no review is coming.
- **At risk** counts the cards in at least one list.

Judge before you report:

- **Suspended anchors come first.** The system's rule is that an anchor is never suspended without an explicit
  review, and that anchors stay active through a recovery
  ([`docs/ANKI_RECOVERY.md`](../../../docs/ANKI_RECOVERY.md)). Say how many are suspended and how many of those are
  past their interval, and give the browser search `tag:anchor is:suspended`. Change nothing and don't offer to
  unsuspend: bringing cards back is the user's step, because every card that returns adds reviews. Name the
  command for it: `/bim-revive <topic>` brings a topic back a batch a day, its anchors first.
- **One lapse is ordinary forgetting.** The desired retention in the report's header says how many answers are
  meant to fail: one in twenty at 95%. A single lapse that is relearning needs nothing. Don't propose a fix for it.
- **Not recovered, and repeat lapsers,** point at the card, not at the memory: too much on one card, a vague
  question, a look-alike. Name `/bim-check "tag:anchor (tag:leech or prop:lapses>2)"`, or `/bim-check nid:<ids>` for
  the listed notes: it picks the `meta::` tag by the
  [Leech Protocol](../../../docs/ANKI_SYSTEM.md#leech-protocol), and `/bim-fix` then fixes the card.
- **Recall falling on cards in review** means the reviews are due: doing them is the fix. A drill
  (`/bim-cram anchor cards`) reassures, but it doesn't reschedule, so it doesn't replace them.
- **Small numbers.** With a handful of anchors answered in the window, give the counts and don't call a trend.

Report: lead with the answer in two or three lines (how many anchors, how many in review, how many at risk, and the
one finding that matters most). Then the lists that have rows, as tables with the script's numbers unchanged, and
one to three next steps, each with its command or browser search. Say when a list is empty in one line; don't
print an empty table. This mode proposes no tags.

## 4. `audit`: is every anchor still right, current, and worth the tag

### Run the script

```bash
python3 .claude/skills/bim-anchor/scripts/anki_anchor.py audit --json <scratchpad>/anchor.json [--query '<search>']
```

It prints the size of the set, the notes per topic, area, and bloom level, the tags that hold four or more
anchors, the risk counts of step 3 over 30 days, and what is already queued. The JSON holds every anchor with its
full Front and Back (`rows[].fields`), its tags, and its numbers.

A run over every anchor also saves the day's snapshot, `reports/anchor/YYYY-MM-DD.json`: note IDs and numbers, no
card text, not committed. The next audit compares the set with it: how many notes gained the tag, which ones, and
which lost it. A run with `--query` reads and writes no snapshot.

Read the rules once per conversation: [`docs/ANKI_SYSTEM.md`](../../../docs/ANKI_SYSTEM.md) (anchor, `meta::` Tag
Taxonomy, Deleting Cards) and `bim-tag`'s
[Change tags on existing notes](../bim-tag/references/tag-rules.md#change-tags-on-existing-notes).

### Read every anchor

The set is meant to be small, so read all of it from the JSON, one note at a time. Ask three questions of each.

**Is it right?** Check the fact against the current official documentation, not against memory, whenever the card
states something a product defines: a command, a flag, a default, an annotation, a class name, a behavior. Group
the cards by product, which the topic root names, so one page serves several cards.
A fact that is wrong, or that you can't confirm, gets `meta::not-sure`, with what the documentation says now in the
Finding column. `bim-fix` then checks the fact and corrects the card.

**Is it still current?** A card about something deprecated, renamed, or replaced that still exists in a newer form
gets `meta::not-sure`, with the current form in the Finding. A card about something that is gone is a candidate for
losing `anchor` (below).

**Does it still deserve the tag?** An anchor is knowledge the user relies on in daily work and can't afford to
forget, and the list is deliberately small: a short, trusted list, not another tier. Propose removing `anchor`
from a note that is:

- history or trivia, not something the user acts on;
- a detail one looks up when needed, with no cost when it is forgotten;
- one of several anchors on the same fact, or one of a family on the same narrow tag (the script's "Tags with 4+
  anchors"). When every sibling carries the tag, it marks a topic, not the cards that hold the topic up: name the
  one or two that carry the rest and propose the others;
- about something that no longer exists (also name it as a deletion candidate in the report);
- in a topic the user no longer relies on.

Only the user knows what their work rests on. If they haven't said, ask once with `AskUserQuestion` (multi-select)
which of the topics that hold anchors they still rely on day to day. Use the answer for this run and store it
nowhere.

Never propose a removal because:

- the card is easy or has never lapsed: the tag marks importance, not difficulty;
- the card lapses or is a leech: that calls for a fix, and matters more on an anchor;
- the card is suspended, or the list is long. There is no target number. Report the count, its share of `default`,
  and what the snapshot comparison shows; the user decides what goes.

What this audit leaves to others:

- **Card-rule problems** (layout, more than one fact, an ambiguous question) are found by
  `/bim-check "tag:anchor"`. One you notice while reading may go in the preview with its `meta::` tag; don't hunt
  for them.
- **A note that already carries a `meta::` tag** is in the queue: leave it, unless you found something the tag
  doesn't cover.
- **An anchor marked `meta::delete-candidate`** needs the user's own decision
  ([`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../docs/ANKI_SYSTEM.md#deleting-cards)): list it and ask nothing
  else of it.
- **A soft delete.** This skill doesn't soft-delete. When an anchor should go altogether, propose the removal of
  `anchor` and say in the report that the note is a candidate for `meta::delete-candidate::obsolete`; the user asks
  for the soft delete as a separate step.

Never guess from keywords across the set. A finding you can't settle from the card and the documentation is left
out, or proposed as `meta::needs-review` with the reason.

**At most 25 notes per run.** One run proposes changes for no more than 25 notes, removals included, so the review
stays short. Fill the 25 in this order: wrong facts, outdated facts, removals. Say how many findings are left for
the next run.

### Preview and confirm

Show two tables. Nothing is applied before the user answers.

**Fixes to queue**, as `bim-tag`'s
[Preview and confirm](../bim-tag/references/tag-rules.md#preview-and-confirm) lays out, with a **Finding** column:

| Note ID | Front (first ~60 characters) | Finding | Added |
|---------|------------------------------|---------|-------|

**`anchor` to remove**, always in its own table:

| Note ID | Front (first ~60 characters) | Why it no longer needs the tag |
|---------|------------------------------|--------------------------------|

Say under it what a removal changes: the note keeps every other tag, its text, and its schedule, and only stops
being an anchor (no green edge, out of anchor drills).

Then ask with one `AskUserQuestion` call, one question per table that has rows:

- the fixes: **Apply all**, **Review one by one**, or **Cancel**;
- the removals: **Remove all**, **Review one by one**, or **Keep all**.

A removal is never part of "Apply all" for the fixes: it needs its own answer. **Review one by one** follows
`bim-tag`'s rules (one question per note with the card in the option preview, up to 4 notes per call). If the user
types in "Other", follow what they wrote.

### Apply

One `tag_batch` call (up to 50 operations), per
[`tag-rules.md` › Apply](../bim-tag/references/tag-rules.md#apply):

- a fix: `{"type": "add", "note_ids": [...], "tags": "meta::not-sure"}`, one operation per tag;
- a removal: `{"type": "remove", "note_ids": [...], "tags": "anchor"}`, with only the notes the user confirmed.

Remove the whole tag `anchor` and nothing else: every other tag on the note stays, and a `topic::` tag that has
"anchor" in its name is a different tag. Never add `anchor` to a note. Check the result with `find_notes`
(`tag:anchor`): the count has dropped by the number of removals. If a call fails, stop, report what was and wasn't
applied, and don't retry on your own.

### Report

Lead with the answer in a few lines: the size of the set and how it changed, and what the audit found. Then:

1. **The set**: the script's counts by topic and the tags with several anchors, with its numbers unchanged.
2. **What was applied**: `meta::` tags added and `anchor` tags removed, with the note IDs. For the removals, give
   the way back by hand: browser search `nid:<ids>`, then `Notes → Add Tags…` with `anchor`.
3. **What is left**: findings beyond the 25, the anchors you couldn't verify, and the notes named as deletion
   candidates.
4. **Next steps**, each with its command: `/bim-fix "tag:anchor tag:meta::*"` for the queued fixes,
   `/bim-check "tag:anchor"` for the card rules, and `/bim-anchor lapsed` for the anchors at risk when the health
   line shows any.

Don't start `/bim-fix`, `/bim-check`, `/bim-tag`, or `/bim-cram` yourself: name the command and let the user run
it. Don't offer to sync with AnkiWeb: the user syncs by hand.
