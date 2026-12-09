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

Use the agent's multiple-choice question tool (`AskUserQuestion` in Claude Code) with **one question per card**. The
dialog shows the questions of one call as tabs, so the user moves between cards with the tab headers:

- `header`: `Card <n>`, using the card's number from the batch.
- `question`: "Add card <n> (<few-word gist>) to Anki?", e.g. "Add card 2 (safe force push) to Anki?". For a card
  that overlaps a note, name the verdict: "Card 7 (interactive rebase) repeats a card in Anki that lacks its
  example: queue that card for a fix?". Question texts must differ (`AskUserQuestion` rejects repeats), so each must
  contain the card number. Keep the gist free of the answer.
- `multiSelect`: `false`.
- `options`: set by the card's verdict ([overlap.md › What the user decides](overlap.md#6-what-the-user-decides)):

  | Verdict                                             | Options, in this order                                                                 |
  |-----------------------------------------------------|----------------------------------------------------------------------------------------|
  | **New**                                             | **Add**, **Skip**                                                                      |
  | **Another side**                                    | **Add**, **Skip**; **Add, and queue the old card** second when that note needs context |
  | **Replace**                                         | **Add and retire the old card**, **Add and keep both**, **Skip**                       |
  | **Enhance**, **Merge** on the note, **Split first** | **Queue the fix**, **Add as a new card anyway**, **Skip**                              |

  A **Duplicate** gets no question. The user adds one by saying so.
- `preview`: the same for every option of a question. For a new card, the card exactly as it will be added to Anki,
  without the `Tags:` line:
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
  Copy the fields character for character: keep every HTML tag (`<code>`, `<pre>`), every entity (`&lt;`, `&gt;`),
  the bracketed hint, and the line breaks inside `<pre>`. Don't strip, decode, reflow, or shorten anything. What the
  user approves must be exactly what `add_notes` sends, and exactly the note that gets the change.
- One `AskUserQuestion` call takes up to 4 questions, so it covers up to 4 cards. For a longer batch, make further
  calls with the next 4 cards, one call after another, and change nothing until every card has an answer.
- The dialog adds an "Other" field to each question. If the user types there instead of choosing (for example "add all
  the rest" or "skip, the answer is wrong"), follow what they wrote. Treat an unanswered card as **Skip**: it is not
  added, and its note in Anki is not touched.

If the agent has no multiple-choice question tool, ask in the chat: one line for the new cards ("Add which cards to
Anki? (all, none, or numbers such as 1-3 5)"), and one line per card that overlaps a note, naming its options. Treat
anything not named as **Skip**.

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

- **Add and retire the old card**: soft-delete the replaced note as `meta::delete-candidate::superseded`, steps 2–4
  of [`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../../docs/ANKI_SYSTEM.md#deleting-cards) (tag, red flag,
  suspend). Do it only when the new card was added: if `add_notes` skipped or failed it, leave the note alone and
  say so. An `anchor` note is never retired here.
- **Queue the fix**, **Add, and queue the old card**: add the proposed `meta::` tag to the note with `tag_batch`,
  one `add` operation per note. Keep every other tag
  ([tag rules › Tags that stay](../../bim-tag/references/tag-rules.md#tags-that-stay)).

If a call fails, stop, report what was and wasn't applied, and don't retry on your own.

## 6. Report

In a few lines:

- the number of cards added, skipped as duplicates by Anki, and failed, with their card numbers;
- the cards not added because a note holds their fact, with the note IDs;
- the notes retired, and the notes queued, each with its tag. For the queued ones, name `/bim-fix nid:<ids>`, and say
  that the fix resets the card and counts against the day's budget. The tag can't carry the draft: run `/bim-fix` in
  this conversation and the draft is where its TO BE starts; in a later session it drafts from the tag alone.

Don't offer to sync with AnkiWeb: the user syncs by hand. If they ask for a sync, follow the job flow in the `sync`
tool's description (start it, then poll until it finishes).

## Rules

- Add only the cards the user chose. Never add cards they didn't pick.
- Never change the text, the `topic::`, `source::`, or `bloom::` tags, the deck, or the scheduling of a note that is
  already in Anki. The two changes this step makes to such a note are the ones in § 5, each chosen by the user in
  that note's own question.
- Never call `delete_notes`. An existing note the new cards replace is soft-deleted only when the user chose it
  ([`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../../docs/ANKI_SYSTEM.md#deleting-cards)).
- If `add_notes` fails as a whole (for example, Anki was closed in the meantime), say so and keep the batch in the
  chat. Don't retry on your own.
