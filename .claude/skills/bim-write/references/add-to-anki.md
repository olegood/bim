# Add to Anki

After a batch is in the chat, let the user decide on each card and add the chosen ones to their local Anki collection
through the Anki MCP server. Setup is described in [`docs/ANKI_MCP.md`](../../../../docs/ANKI_MCP.md).

## 1. Use the Anki check of the overlap step

The batch was compared with Anki before it was shown ([overlap.md › Detect Anki](overlap.md#1-detect-anki)), and that
step ran the shared Anki check. Use its result; don't run the check again.

- Anki was reachable: go on. Every card has a verdict.
- Anki wasn't reachable: the batch ended with the copy hint (see `output-format.md`). Skip the rest of this file.

## 2. Show each card and ask

Go straight to the cards: no "add N cards?" question first. The user decides by reading each card in the dialog.

Use the agent's multiple-choice question tool (`AskUserQuestion` in Claude Code). One call takes at most 4 questions
of 2–4 options each, and the user wants **5–7 cards per dialog**, so the cards that need only a yes or no share a
question:

- **A question of its own** for a card with a real choice (**Another side** with a note to queue, **Replace**,
  **Enhance**, **Merge**, **Split first**, a suspended card that needs a new text) and for every card with a warning
  (outdated, or not verified). These decisions are easy to miss in a list.
- **A tick list** of 2–4 cards for the rest: sound new cards in one list, sound suspended ones in another, never
  mixed, because a tick means something different in each.

**Fill a dialog** with 5–7 cards, never more: 1–3 single questions plus one or two tick lists, or two lists when
nothing needs a question of its own. Keep the order of the batch as far as that allows, and spread the single
questions over the dialogs instead of asking them all first. The last dialog may hold fewer. When only single
questions are left, a dialog holds 4. A card left over on its own gets a single question. Make the calls one after
another, and change nothing until every card has an answer.

### A card with its own question

- `header`: `Card <n>`, using the card's number from the batch.
- `question`: "Add card <n> (<few-word gist>) to Anki?", e.g. "Add card 2 (safe force push) to Anki?". A card with a
  warning says it and the reason: "Card 4 is OUTDATED (<flag> was removed in 1.25, now <what>): add it anyway?". For
  a card that overlaps a note, name the verdict: "Card 7 (interactive rebase) repeats a card in Anki that lacks its
  example: queue that card for a fix?". Question texts must differ (`AskUserQuestion` rejects repeats), so each must
  contain the card number. Keep the gist free of the answer.
- `multiSelect`: `false`.
- `options`: for a suspended note, those of [bring-back.md › Options](bring-back.md#4-options). For the rest, set by
  the card's verdict ([overlap.md › What the user decides](overlap.md#6-what-the-user-decides)):

  | Verdict                                             | Options, in this order                                                                 |
  |-----------------------------------------------------|----------------------------------------------------------------------------------------|
  | **New**                                             | **Add**, **Skip**                                                                      |
  | **Another side**                                    | **Add**, **Skip**; **Add, and queue the old card** second when that note needs context |
  | **Replace**                                         | **Add and retire the old card**, **Add and keep both**, **Skip**                       |
  | **Enhance**, **Merge** on the note, **Split first** | **Queue the fix**, **Add as a new card anyway**, **Skip**                              |

  A **Duplicate** gets no question. The user adds one by saying so. A new card that is outdated gets **Skip**
  first and options that say so, by its verdict: the second table of
  [overlap.md › What the user decides](overlap.md#6-what-the-user-decides).
- The card itself goes into every option's `preview`, the same for each. Where the tool has no such field, put the
  same text at the end of `question`: the dialog can cover the chat, so the user decides from the dialog alone. For a
  new card, the card exactly as it will be added to Anki, without the `Tags:` line:
  ```
  Q: <Front field, verbatim>
  A: <Back field, verbatim>
  ```
  For a card that overlaps a note, the note comes below it, with what would change on it:
  ```
  NEW
  Q: <Front field, verbatim>
  A: <Back field, verbatim>

  IN ANKI · note <id>
  Q: <the note's Front, verbatim>
  A: <the note's Back, verbatim>
  Change: <+ meta::needs-example | soft delete as meta::delete-candidate::superseded (red flag, suspended)>
  ```
  For a suspended card, the note and its new text (leave `REWRITTEN` and `Why` out when there is none):
  ```
  IN ANKI · note <id> · suspended, <never studied | studied before>
  Q: <the note's Front, verbatim>
  A: <the note's Back, verbatim>

  REWRITTEN
  Q: <the new Front, verbatim>
  A: <the new Back, verbatim>
  Why: <one line>
  Change: <unsuspend, keeps its schedule | rewrite, reset to new, unsuspend>
  ```
  Copy the fields character for character: keep every HTML tag (`<code>`, `<pre>`), every entity (`&lt;`, `&gt;`),
  the bracketed hint, and the line breaks inside `<pre>`. Don't strip, decode, reflow, or shorten anything. What the
  user approves must be exactly what `add_notes` sends, and exactly the note that gets the change.

### A tick list

- `multiSelect`: `true`. `header`: `Add` or `Bring back`.
- `question`: "Tick the cards to add to Anki (1, 2, 3, 5)" or "Tick the suspended cards to bring back (12, 13)". The
  card numbers keep the questions different.
- `options`: one per card. `label`: `Card <n>: <few-word gist>`, without the answer. `description`: the card,
  verbatim as above, as `Q: <Front> A: <Back>`. Then, for a suspended card, "· never studied" or "· studied before",
  and for **Another side**, "· beside note <id>: <that note's Front, shortened>".
- A ticked card is added or brought back, an unticked one is skipped. A list with nothing ticked comes back without an
  answer: skip all of its cards, and don't ask again.

### Reading the answers

- The dialog adds an "Other" field to each question. If the user types there instead of choosing (for example "add all
  the rest" or "skip, the answer is wrong"), follow what they wrote. Treat an unanswered card as **Skip**: it is not
  added, and its note in Anki is not touched.
- "Add all", "add the rest", and "bring back the rest" cover the sound cards only. An outdated card, a card that isn't
  verified, and a new text for a note each need the user's yes to that card: go on asking about them.

If the agent has no multiple-choice question tool, ask in the chat: one line for the new cards ("Add which cards to
Anki? (all, none, or numbers such as 1-3 5)"), one for the sound suspended cards, and one line per card that has a
question of its own, naming its options. Treat anything not named as **Skip**.

If the user rewrites some cards later in the conversation ("rewrite #4"), show the changed cards again the same way.

## 3. Deck and note type

- **Deck:** always `default`. Don't ask. If the collection has no deck named `default` (match its name ignoring case),
  tell the user and ask where to add the cards instead.
- **Note type:** `xbasic` (this repository's extended Basic, see `note-types/xbasic/`) with the fields `Front` and
  `Back`. Check it once per session with `model_field_names`. If it's missing or its fields differ, tell the user and
  ask which note type to use.

## 4. Add the chosen cards

Call `add_notes` once, with up to 100 notes per call, for every card whose answer adds it:

- `deck_name`: `default`. `model_name`: `xbasic`.
- For each card: `fields` is `{"Front": <question>, "Back": <answer>}`. Copy the HTML exactly as it appears in the
  card's block, without the leading `Q: ` and `A: `. Keep the bracketed hint on the back.
- `tags`: the card's `Tags:` line split on spaces, one array element per tag. A card whose leaf the user approved
  carries the leaf.
- Leave `allow_duplicate` at `false`, so Anki skips a card whose front already exists in the collection. For a card
  the user added knowing that a note holds its fact ("add 7 anyway"), the fronts differ, so nothing is skipped.

## 5. Change the notes in Anki the user decided on

Only after `add_notes` has returned, and only for the notes whose question the user answered that way:

- **Add and retire the old card**, or its outdated form: soft-delete the replaced note as
  `meta::delete-candidate::superseded`, steps 2–4 of [`docs/ANKI_SYSTEM.md` › Deleting
  Cards](../../../../docs/ANKI_SYSTEM.md#deleting-cards) (tag, red flag, suspend). Do it only when the new card was
  added: if `add_notes` skipped or failed it, leave the note alone and say so. An `anchor` note is never retired here.
- **Queue the fix**, **Add, and queue the old card**, or its outdated form: add the proposed `meta::` tag to the note
  with `tag_batch`, one `add` operation per note. Keep every other tag ([tag rules › Tags that
  stay](../../bim-tag/references/tag-rules.md#tags-that-stay)).
- **The suspended cards that come back**, rewritten or not: [bring-back.md › Apply](bring-back.md#5-apply), last.

If a call fails, stop, report what was and wasn't applied, and don't retry on your own.

## 6. Report

In a few lines:

- the number of cards added, skipped as duplicates by Anki, and failed, with their card numbers;
- the cards not added because a note holds their fact, with the note IDs;
- the suspended cards brought back, with their note IDs: how many as they were, how many rewritten, any kept outdated
  at the user's word, how many are due today, and how many wait as new cards. The way back: ask to suspend them again
  by ID, or `/bim-fix undo <id>` for a rewritten one;
- the notes retired, and the notes queued, each with its tag. For the queued ones, name `/bim-fix nid:<ids>`, and say
  that the fix resets the card and counts against the day's budget. The tag can't carry the draft: run `/bim-fix` in
  this conversation and the draft is where its TO BE starts; in a later session it drafts from the tag alone.

Don't offer to sync with AnkiWeb: the user syncs by hand. If they ask for a sync, follow the job flow in the `sync`
tool's description (start it, then poll until it finishes).

## Rules

- Add only the cards the user chose. Never add cards they didn't pick.
- Never change the `topic::` or `bloom::` tags or the deck of a note that is already in Anki. The changes this step
  makes to such a note are the ones in § 5, each chosen by the user for that note. Its text changes, and its card is
  reset, only when it is suspended and comes back with a new text the user approved.
- Never call `delete_notes`. An existing note the new cards replace is soft-deleted only when the user chose it
  ([`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../../docs/ANKI_SYSTEM.md#deleting-cards)).
- If `add_notes` fails as a whole (for example, Anki was closed in the meantime), say so and keep the batch in the
  chat. Don't retry on your own.
