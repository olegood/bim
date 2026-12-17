# Bringing Back a Suspended Card

Most of the collection can be suspended at any time (a break, a recovery, a big review), so a card on what the user
is learning now often exists already and is only out of study. Bringing that card back beats writing a second one: it
keeps its history, and the deck keeps one card per fact. This file says which suspended cards a batch offers, when a
card needs a new text first, and how the user's choice is applied.

It covers notes in `default` whose cards are all suspended, as `anki_health.py --drafts --suspended` marks them. An
active note never comes here: its verdicts are in [overlap.md](overlap.md#4-give-each-draft-a-verdict).

## 1. Which cards to offer

- **It holds a draft's fact** (the same fact under the
  [pair rules](../../bim-check/references/pair-rules.md#the-same-fact)): the draft's verdict is **Bring back**. The
  draft isn't added, and what it has that the note lacks goes into the note's new text.
    - An active note holds the fact too: the draft is a **Duplicate** of that one, and the suspended note isn't
      offered. Name `/bim-check 'nid:<a>,<b>'` for the pair.
    - Two suspended notes hold it: offer the better one under the pair rules, and name the pair the same way.
    - One note holds two drafts' facts as a single comparison (how `squash` and `fixup` differ): it is **Bring back**
      for both.
    - The note holds several facts that don't belong together, the draft's among them: the verdict is **Split first**,
      as for an active note.
- **It is on what the user is learning, and no draft has its fact**: a related card. Take them from the suspended
  rows among the `close` notes and from the script's last list, and read them in full with `notes_info`. Keep a card
  when it tests something the request is about, in the sense that it could have been one of this batch's cards. A
  shared tag alone is not enough: "which push flag sets the upstream" belongs to a batch on `git push`, not to one on
  force pushes. A focus named in the request (squash and fixup, within interactive rebase) comes first, and the rest
  of its subject after it.
- **At most 20 related cards** per batch, the nearest to the request first, because each one is read, fact-checked,
  and asked about. When more are on the subject, say how many are left, and name `/bim-revive <branch>`, which brings
  a whole branch back at a daily pace.
- **Held cards are never offered.** The script marks them `held:` with the reason and the command: another skill has
  to deal with them first, and for most of them its fix resets the card anyway. A held card still counts as a card:
  a draft with its fact is a **Duplicate**, listed with that command.

## 2. Check each card before offering it

A card that was suspended for months may have gone out of date, and the user would learn it again as it stands. So
every card offered here goes through the fact check ([SKILL.md › Check the facts](../SKILL.md#3-check-the-facts)),
and then through the [card rules](card-rules.md) and the [Stand-alone test](card-rules.md#stand-alone-test). One of
these comes out:

| The card is                                                                                             | Offer                                                          |
|---------------------------------------------------------------------------------------------------------|----------------------------------------------------------------|
| Sound                                                                                                   | It comes back as it is                                         |
| Right or partly right, but unclear, imprecise, too long, or without the setting or the example it needs | A new text, and as it is                                       |
| Outdated: it was right for an older version (a deprecated flag, a changed default)                      | A corrected text, and as it is, labeled outdated               |
| Wrong: it was never right                                                                               | A corrected text only                                          |
| Not verifiable                                                                                          | It comes back as it is, with the warning that it isn't checked |

**When a new text is worth it.** A changed Front or Back resets the card
([`docs/ANKI_SYSTEM.md` › Changing Cards](../../../../docs/ANKI_SYSTEM.md#changing-cards)). For a card marked
`studied before` that throws away its interval, so propose a new text only when it changes what the card teaches or
how well it stands alone. A card marked `never studied` has no progress to lose, so a smaller improvement is enough.
Wording taste is no reason for either.

Write the new text under [changing-cards.md](changing-cards.md), from the note and, for **Bring back**, the draft.
The new text keeps the card's subject. When the corrected fact is already on another card, there is nothing left to
rewrite: don't make up another question for the note. Leave it suspended, say that it is wrong or outdated, and name
`/bim-check 'nid:<a>,<b>'` for the pair. The tags stay as they are, `anchor` included. If the new text belongs under
other tags, name `/bim-tag nid:<id>`.

## 3. Show them

A draft with the verdict **Bring back** is listed under **Already in Anki** with its number. The related cards get
their own heading after it, **Suspended, on this subject**, and the batch's numbering runs on through them, so that
"bring back 12" names one card. Say for each whether it was studied before.

A sound card is shown once:

````
**12** · Bring back note 1779886020131 (never studied)
```
Q: <the note's Front, verbatim>
A: <the note's Back, verbatim>
Tags: <the note's tags>
```
````

A card with a proposed text is shown as it is and as it would be:

````
**7** · Rewrite and bring back note 1779885994091 (studied before: the rewrite resets it)
AS IS
```
Q: <the note's Front, verbatim>
A: <the note's Back, verbatim>
Tags: <the note's tags>
```
TO BE
```
Q: <the new Front>
A: <the new Back>
```
WHY: <what changes and the rule it answers. For an outdated or wrong card: what is wrong, what is right now, since
which version, and the page checked>
````

For **Bring back**, one more line says what the draft and the note share. The draft itself isn't printed: the user
asks for it with "show the draft of 7", and adds it with "add 7 anyway".

## 4. Options

| The card       | Options, in this order                                                                      |
|----------------|---------------------------------------------------------------------------------------------|
| Sound          | **Bring it back**, **Leave it suspended** (or a tick in a list, below)                      |
| Needs work     | **Rewrite and bring back**, **Bring back as it is**, **Leave it suspended**                 |
| Outdated       | **Rewrite and bring back**, **Bring back outdated, as it is**, **Leave it suspended**       |
| Wrong          | **Rewrite and bring back**, **Leave it suspended**                                          |
| Not verifiable | **Bring back, not verified**, **Leave it suspended**                                        |

The dialog itself is in [add-to-anki.md](add-to-anki.md#2-show-each-card-and-ask). Only sound cards go into a tick
list. A comment typed in "Other" on a rewrite asks for another text: revise it, show the block again, and ask again.
The approval is for the exact text shown.

## 5. Apply

Only after every card has its answer, and after the new cards are added. Load `card_unsuspend` with ToolSearch, and
`update_note_fields` and `card_forget` when a text changes. The card IDs are in the `cards` of `notes_info`.

**Rewritten cards**, one note at a time, in the order `bim-fix` uses, so that its undo works on them:

1. **Read the note again** with `notes_info`. If it differs from the AS IS the user saw, leave it and say so: the
   approval was for another text.
2. **Log** the AS IS to `logs/groom/<note id>-<YYYYMMDD-HHMMSS>.json` with the Write tool, before any write to the
   note: `{"noteId", "modelName", "deck": "default", "suspended": true, "fields": {name: value}, "tags", "cards",
   "change": "bim-write: <one line>", "cost": 1}`. The log is the only way back, so no log means no edit. `cost` is
   the new card it makes, which `bim-fix`'s budget counts.
3. **Fields**: `update_note_fields` with the full new Front and Back. Read the note back and compare; if it doesn't
   match, the note is probably open in Anki's Browse window: say so and stop.
4. **Reset**: `card_forget` on its cards, with `restore_position: false`, so the card goes to the end of the new
   queue. The reset also takes the card out of suspension. If the user wants the new text but the card left suspended,
   `card_suspend` it again and log `cost` 0.

**Then bring the cards back**: one `card_unsuspend` call with the card IDs of every card chosen, rewritten or not. It
changes nothing else: a card that wasn't rewritten keeps its interval, due day, and memory state.

**Check**, because `card_unsuspend` reports the number of IDs it was sent, whatever it changed: `find_notes` with
`nid:<ids> is:suspended` must find none of them, and `nid:<ids> is:new` must find every rewritten one. Then count
what the cards add today with `nid:<ids> prop:due<=0` and `nid:<ids> is:new`.

If a call fails, stop, report what was and wasn't applied, and don't retry on your own.

There is no daily limit, because the user chose each card by hand. But each rewritten card uses up one of the day's
resets, which `bim-fix` and `bim-revive` (for never-studied cards) share: say so in the report when any was rewritten.
If an open `bim-revive` revival covers the topic, it reads Anki again each time and goes on without these cards.

## 6. Limits

- The text of a note changes only when all of its cards are suspended, the user approved that exact text in this
  conversation, and the log entry is written. Every other note's text is `bim-fix`'s.
- Nothing else about the note changes: not its tags, flag, deck, or note type.
- A card the user didn't answer for stays suspended and untouched.
