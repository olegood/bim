---
name: bim-fix
description: >
  Work through the Anki notes that carry a meta:: tag (needs-split, needs-rewrite, needs-context, not-sure, needs-layout, misspelled tags, and so on) and fix each one through the Anki MCP: rewrite, simplify, add context or an example, verify a fact, split, or move a card into the default deck. Every change is shown as AS IS / TO BE with the reason and applied only after the user approves it; every content change resets the card, and a daily budget keeps the extra reviews manageable. Also undoes one of its own changes from its log (undo <note ID>). User-invoked only.
argument-hint: "[meta:: tag | anki search query | note ID | undo <note ID>]"
model: opus
effort: high
disable-model-invocation: true
allowed-tools:
  - Bash(python3 ${CLAUDE_PROJECT_DIR}/scripts/anki_mcp.py check *)
  - Bash(python3 scripts/anki_mcp.py check *)
disallowed-tools:
  - mcp__anki__delete_notes
  - mcp__anki__delete_media_file
  - mcp__anki__model_field_remove
  - mcp__anki__change_note_type
  - mcp__anki__tag_clear_unused
metadata:
  version: "1.5.9"
---

# BIM Fix

Fix the notes in the `meta::` queue, one at a time, through the Anki MCP tools (`mcp__anki__*`). The `meta::` tag says
what is wrong; [`references/playbook.md`](references/playbook.md) says which fix and path answer each tag. It
changes the text of notes already in Anki, so it follows
[`docs/ANKI_SYSTEM.md` › Changing Cards](../../../docs/ANKI_SYSTEM.md#changing-cards) to the letter: **nothing is
written until the user has approved the exact AS IS / TO BE for that note.** Two other skills change text, with the
apply order and the undo log of this skill: `bim-review`, for a whole pile of notes in batch files, and `bim-write`,
for a suspended note that it brings back into study.

This skill owns the safe application of a change: the queue, the approval, the undo log, the reset, and the daily
budget. It holds no writing or tagging rules of its own. The new text follows `bim-write`'s rules, and new tags
follow `bim-tag`'s ([§ 4](#4-read-the-rules)). A tag problem beyond the fix (a `topic::` or `bloom::` tag that is
wrong on a card whose text is fine) is handed to `/bim-tag nid:<id>`.

**Never delete a note**, and never empty a field. A note that should go is soft-deleted
([`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../docs/ANKI_SYSTEM.md#deleting-cards)).

`topic/` and `docs/` are read-only reference material. Never edit them while using this skill. A taxonomy leaf that a
fixed card would need is named and handed to `/bim-topic`
([tag rules › A missing leaf](../bim-tag/references/tag-rules.md#a-missing-leaf)).

## 1. Check Anki

!`python3 ${CLAUDE_PROJECT_DIR}/scripts/anki_mcp.py check --for "fix cards"`

Do what the `Next:` line above says before anything else: don't read files, run scripts, or ask questions until it
says go on. Every skill that needs Anki runs this same check
([`docs/ANKI_MCP.md` › How the skills check](../../../docs/ANKI_MCP.md#how-the-skills-check)). If no `ANKI` line
appears above, run `python3 scripts/anki_mcp.py check --for "fix cards"` from the repo root and follow
its output.

## 2. Pick the queue

The queue is every note with a `meta::` tag, in any deck, except deletion candidates:
`tag:meta::* -tag:meta::delete-candidate::*`. Narrow it with `$ARGUMENTS` or the user's message:

- a tag (`needs-layout`, `meta::needs-split`) → `tag:meta::needs-layout`
- an Anki search (`deck:default tag:topic::git*`) → that search, within the queue
- a note ID → `nid:<id>`
- `undo <note ID>`, or a request to undo an earlier fix → no queue and no budget check: go to
  [Undo a change](#undo-a-change)

With no argument, count the queue with `find_notes` per `meta::` tag and per deck (`deck:default` and the rest), show
the counts, and ask with `AskUserQuestion` where to start. Suggest `default` first, and a tag with few notes for a
short session. Work through the chosen notes in order.

## 3. Check today's budget

Every change to a card's Front or Back resets the card, so each fix brings back a new card with its learning reviews
([`docs/ANKI_SYSTEM.md` › Changing Cards](../../../docs/ANKI_SYSTEM.md#changing-cards)). Fixing is meant to heal the
collection a little at a time, never to flood the review queue. Before the first note, from the repo root:

```bash
python3 .claude/skills/bim-fix/scripts/groom_budget.py
```

It prints how many cards may still be reset today and why (the user's usual review load, cards already fixed today or
rewritten by `bim-write`, new cards waiting, reviews due or overdue). Show its output in two or three lines. Each fix
has a **cost**: the number of cards that end up active and new after it (an edited card that stays active: 1; a split
into three active cards: 3; a card that stays suspended: 0). Tag-only changes and soft deletes cost 0.

- Keep a running total. Before drafting a fix that would go over the budget, stop and say so: what was done, what is
  left in the queue, and that the budget renews tomorrow.
- With a budget of 0, say why, and offer only the work that costs nothing (unknown-tag fixes, soft deletes the user
  wants), or stop.
- If the user asks for more anyway, give the cost once ("each extra card adds about 4 reviews over the next days"),
  then follow their choice. Never push to finish the queue.

## 4. Read the rules

Once per conversation, before the first note:

- [`references/playbook.md`](references/playbook.md): which fix and path answer each `meta::` tag
- `bim-write`'s [`changing-cards.md`](../bim-write/references/changing-cards.md) and
  [`card-rules.md`](../bim-write/references/card-rules.md): how to write every TO BE
- `bim-tag`'s [`tag-rules.md`](../bim-tag/references/tag-rules.md): how to choose any new tag and which tags stay
- [`docs/ANKI_SYSTEM.md`](../../../docs/ANKI_SYSTEM.md): `meta::` Tag Taxonomy, Changing Cards, Deleting Cards

When a note needs new `topic::` or `bloom::` tags (a card moving into `default`, a split), find and read the
taxonomy files as `tag-rules.md` says. Use only tags those files define; never invent one.

## 5. Fix one note

1. **Read** the note with `notes_info` (fields, tags, note type, card IDs). Find its deck and state with `find_notes`:
   `nid:<id> deck:default`, `nid:<id> is:suspended`.
2. **Read the tags.** For each `meta::` tag, name the intent: a listed tag as it is; an unknown one (typo,
   invented) read through the playbook. Say the interpretation in one line.
   **Not `xbasic`** (a cloze note, for example): whatever the tag, follow the playbook's *Cloze and other non-`xbasic`
   notes*. Show the AS IS and ask first whether to keep the fact; only then draft `xbasic` cards for it.
3. **Diagnose** the card against the tag and the card rules, as
   [`changing-cards.md`](../bim-write/references/changing-cards.md) says: the fix the tag names, any other rule
   the card breaks, and the Stand-alone test whatever the tag. For `needs-context` and `needs-split`, first look up
   the cards closest to the note (the playbook's *Tags that come from a pair*).
4. **Draft the TO BE** under `changing-cards.md` and `card-rules.md`, as HTML exactly as it will be stored, and pick
   the path from Changing Cards: edit + reset (any change to Front or Back), split, or replace (not `xbasic`). Work
   out the fix's cost. If the only fix needed is a tag, the card keeps its scheduling. When this conversation holds
   a draft that `bim-write` proposed for the note (its **Enhance**, **Merge**, or **Split first** verdict), start
   the TO BE from that draft. Before showing a split or a replace, compare its new cards with the deck (the
   playbook's *New cards of a split or a replace*).
5. **Show it** in the chat, fields copied character for character (every tag, entity, and line break):

   ```
   Note <id> · <deck> · <note type> · <suspended or active> · <meta:: tags>

   AS IS
   Q: <Front, verbatim>
   A: <Back, verbatim>
   Tags: <all tags>

   TO BE
   Q: <new Front>
   A: <new Back>
   Tags: − <removed>  + <added>
   Also: <reset | split into N notes | replace and soft-delete the original> · cost <n> (budget left <m>)

   WHY: <what changes, which tag or rule it answers, the source checked>
   ```

   For a split, show every new card as its own `TO BE <n>` block. For a soft delete instead of a fix, show the AS IS,
   the reason, and the `meta::delete-candidate::<reason>` tag.
6. **Ask** with one `AskUserQuestion` call:
   - `Note <id>`: **Apply**, **Refine**, **Skip**. The Apply option's preview shows **AS IS and TO BE side by side**,
     because the dialog can cover the chat and the user decides from the preview alone. The user approves what the
     preview shows, so it follows these rules:
     - **Verbatim**: both columns hold the HTML exactly as stored (`<code>`, `<pre>`, line breaks, `\` continuations,
       `&lt;` entities), never a rendered or simplified version.
     - **Fenced**: the preview renders as Markdown, which hides a trailing `\` and turns entities into characters, so
       wrap it all in an ```` ```text ```` fence.
     - **Layout**: `AS IS` on the left, `TO BE` on the right, each column about 52 characters wide, separated by
       ` │ `. The `Q:`, `A:`, and `Tags:` rows start on the same line in both columns; pad the shorter side with blank
       lines. Continuation lines get a 3-space hanging indent.
     - **Wrapping**: prose wraps at spaces. A display wrap inside `<pre>`, or where no space is stored, ends in `↩`;
       every other line break inside `<pre>` is real, shown with its stored indentation after the hanging indent.
       Break before a tag or at a `.` or `(`, never inside an HTML tag or an entity.
     - **Tags**: one per line. In the TO BE column, mark a removed tag `−` and an added one `+`.
     - A tag-only fix shows the unchanged Q/A once, above the two tag columns. A split puts `TO BE 1`, `TO BE 2`, …
       one under another in the right column.

     Example (`needs-layout`):

     ````
     ```text
     AS IS                                                │ TO BE
     Q: How do you install a local JAR into the Maven     │ Q: In Maven, what command adds a JAR file from
        local repository manually?                        │    disk to your local repository
                                                          │    (<code>~/.m2</code>)?
                                                          │
     A: <pre>mvn install:install-file ↩                   │ A: <pre>mvn install:install-file \
        -Dfile=&lt;path&gt; \                             │      -Dfile=&lt;path&gt; \
          -DgroupId=&lt;gid&gt; \                         │      -DgroupId=&lt;gid&gt; \
          -DartifactId=&lt;aid&gt; \                      │      -DartifactId=&lt;aid&gt; \
          -Dversion=&lt;ver&gt; \                         │      -Dversion=&lt;ver&gt; \
          -Dpackaging=jar</pre>                           │      -Dpackaging=jar</pre>[plugin install, goal
                                                          │    install-file]
                                                          │
     Tags:                                                │ Tags:
       bloom::apply                                       │   bloom::apply
       meta::needs-layout                                 │ − meta::needs-layout
       topic::maven::repos::local                         │   topic::maven::repos::local
     ```
     ````
   - Only when the card is suspended or outside `default`, a second question `Move`: **Unsuspend + move to default**,
     **Unsuspend only**, **Move only**, **Leave as is**. Offer the move only if the TO BE meets the rules for
     `default` ([Changing Cards](../../../docs/ANKI_SYSTEM.md#changing-cards)); otherwise say what's missing in WHY
     and offer only the unsuspend. Unsuspending makes the reset card active, so it adds to the cost; a card left
     suspended is reset but costs nothing today.
7. **Refine**: if the user picks **Refine** or types in "Other", ask what to change if they didn't say, revise the TO BE,
   and show the whole block again (step 5). Repeat until they apply or skip.
8. **Skip**: change nothing, including the `meta::` tag. If the tag is unknown, offer once to replace it with the listed
   tag it stands for.

An `anchor` note can be fixed like any other, but never add or remove `anchor`, and a soft delete of an `anchor` note
needs its own explicit confirmation.

## 6. Apply

Only what the user approved, in this order. Stop at the first failure, report what was and wasn't applied, and don't
retry on your own.

1. **Log**: write the AS IS state to `logs/groom/<note id>-<YYYYMMDD-HHMMSS>.json` with the Write tool:
   `{"noteId", "modelName", "deck", "suspended", "fields": {name: value}, "tags", "cards", "change": "<one line>",
   "cost": <n>}`. Do this before any write to the note, for every path. The budget script sums today's `cost`.
   A split or replace adds `"added": [<new note IDs>]` to the entry after step 5, so an undo can find the new notes.
2. **Fields** (edit paths): `update_note_fields` with `fields` set to the full new Front and Back. Then read the note
   back with `notes_info` and check the fields match the TO BE; if they don't, the note is probably open in Anki's
   Browse window: say so and stop.
3. **Tags**: one `tag_batch` call: remove every `meta::` tag the fix resolves, add the approved tags. A `meta::` tag for
   a problem that remains stays. Mind the parent-tag rule in
   [`tag-rules.md` › Apply](../bim-tag/references/tag-rules.md#apply).
4. **Reset** (every edit, never skipped): `card_forget` on the note's cards, with `restore_position: false`, so the
   card goes to the end of the new queue. The default restores the position the card had when it was created, which
   can be a number over 1,000,000 that Anki flags in Check Database.
5. **Split / replace**: `add_notes` to deck `default`, note type `xbasic`, with the approved fields and tags
   (`allow_duplicate` false). A new note is added active; it is never suspended. Then soft-delete the original as
   `meta::delete-candidate::superseded`
   ([`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../docs/ANKI_SYSTEM.md#deleting-cards), steps 2–4).
6. **Move**: `card_unsuspend` and/or `card_change_deck` to `default`, as chosen.
7. **Check the state**: `find_notes` with `nid:<id> is:new`, and `nid:<id> is:suspended`.
   - **Edit path** (the note was reset): the card must be new, and suspended only if the user chose to leave it so; if
     a reset changed that, `card_suspend` or `card_unsuspend` it back to the approved state.
   - **Split / replace**: the original isn't reset; it must be suspended (soft-deleted). Check each new note with
     `nid:<new id> is:new -is:suspended`.
   - **Tag-only fix**: nothing was reset, so the card keeps its state; check only the suspension the user chose.

Then go on to the next note.

## 7. Report

At the end of the session, in two or three lines: notes fixed in place, reset, split, replaced, moved into `default`,
soft-deleted, skipped, and failed (with note IDs for the last three), the budget used and left for today, and the log
folder `logs/groom/`. Give the
search for what's left in the queue. Don't offer to sync with AnkiWeb: the user syncs by hand.

## Undo a change

An undo puts a note back to a state in `logs/groom/`. It is one more change to a note in Anki, so it gets the
same approval, log entry, and reset as a fix. Run [§ 1](#1-check-anki) first. `bim-review` and `bim-write` write
their entries to the same folder, in the same format (the `change` line starts with the skill's name), and they are
undone the same way.

1. **Find the entry**: `logs/groom/<note id>-*.json`. With none, say that there is nothing to restore from, and
   stop. With several, the newest is the state before the latest change: list them (time and `change` line) and ask
   which to restore, unless the user said.
2. **Read the note** as in [§ 5](#5-fix-one-note) step 1. Its current state is the AS IS and the entry is the TO BE. If
   they already match, say so and stop.
3. **Show it and ask** as in § 5 steps 5–6, with **Apply** and **Skip** only: the logged text goes back verbatim, even
   where it breaks a card rule. WHY names the change being undone and its time. Say before the user decides that the
   log holds no scheduling, so the interval the card had before the fix can't be restored.
4. **Apply** in the order of [§ 6](#6-apply):
   - **Log** the current state first, so the undo can be undone too.
   - **Fields**, when Front or Back differ: `update_note_fields` with the logged fields, read back, then `card_forget`
     with `restore_position: false`.
   - **Tags**: one `tag_batch` call that brings the note's tags back to the logged list. The `meta::` tag the fix
     removed comes back with it, so the note is in the queue again.
   - **A split or replace**: the original was soft-deleted, never edited, so it is not reset and keeps its schedule.
     Restoring its tags removes `meta::delete-candidate::superseded`; clear the red flag (`card_set_flag`, `flag: 0`).
     Then soft-delete the notes the change added as `meta::delete-candidate::duplicate`: the IDs are in the entry's
     `added`; for an entry without it, find them with `find_notes` (same tags, added that day) and confirm the list
     with the user.
   - **Deck and suspension**: back to the logged `deck` and `suspended` (`card_change_deck`, `card_suspend` or
     `card_unsuspend`). Then check the state as in § 6 step 7.

The undo's **cost** is 1 for each card that ends up active and new and wasn't new already, and 0 otherwise: an undo
soon after the fix, a tag-only undo, and an undone split all cost 0. The budget never holds an undo back; say the cost
and log it.
