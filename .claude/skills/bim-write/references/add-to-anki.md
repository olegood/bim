# Add to Anki

After a batch is in the chat, let the user pick cards and add them to their local Anki collection through the Anki MCP
server. Setup is described in [`docs/ANKI_MCP.md`](../../../../docs/ANKI_MCP.md).

## 1. Detect Anki

Run the shared Anki check, the same one every skill that needs Anki runs
([`docs/ANKI_MCP.md` › How the skills check](../../../../docs/ANKI_MCP.md#how-the-skills-check)):

```bash
python3 scripts/anki_mcp.py check --for "add these cards from here"
```

- `ANKI UP`: load the Anki tools this file uses (`list_decks`, `model_field_names`, `add_notes`) with ToolSearch and go
  on. If they don't load, say the check's "isn't connected" message and end with the copy hint.
- Anything else: say the check's message and end the batch with the copy hint (see `output-format.md`). Skip the rest
  of this file.

Run the check once per batch, after the cards are written. Never before, because the cards matter more than the check.
Don't retry it.

## 2. Show each card and ask Add or Skip

Go straight to the cards: no "add N cards?" question first. The user decides by reading each card in the dialog.

Use the agent's multiple-choice question tool (`AskUserQuestion` in Claude Code) with **one question per card**. The
dialog shows the questions of one call as tabs, so the user moves between cards with the tab headers:

- `header`: `Card <n>`, using the card's number from the batch.
- `question`: "Add card <n> (<few-word gist>) to Anki?", e.g. "Add card 2 (safe force push) to Anki?". Question
  texts must differ (`AskUserQuestion` rejects repeats), so each must contain the card number. Keep the gist free of the
  answer.
- `multiSelect`: `false`.
- `options`: **Add**, then **Skip**. Give both options the same `preview`, the card exactly as it will be added to Anki,
  without the `Tags:` line:
  ```
  Q: <Front field, verbatim>
  A: <Back field, verbatim>
  ```
  Copy both fields character for character from the card's block: keep every HTML tag (`<code>`, `<pre>`), every entity
  (`&lt;`, `&gt;`), the bracketed hint, and the line breaks inside `<pre>`. Don't strip, decode, reflow, or shorten
  anything. What the user approves must be exactly what `add_notes` sends.
- One `AskUserQuestion` call takes up to 4 questions, so it covers up to 4 cards. For a longer batch, make further
  calls with the next 4 cards, one call after another, and add nothing until every card has an answer.
- The dialog adds an "Other" field to each question. If the user types there instead of choosing (for example "add all
  the rest" or "skip, the answer is wrong"), follow what they wrote. Treat an unanswered card as **Skip**.

If the agent has no multiple-choice question tool, ask in one chat line which cards to add, e.g. "Add which cards to
Anki? (all, none, or numbers such as 1-3 5)", and treat anything not named as **Skip**.

If the user rewrites some cards later in the conversation ("rewrite #4"), show the changed cards again the same way.

## 3. Deck and note type

- **Deck:** always `default`. Don't ask. If the collection has no deck named `default` (match its name ignoring case),
  tell the user and ask where to add the cards instead.
- **Note type:** `xbasic` (this repository's extended Basic, see `note-types/xbasic/`) with the fields `Front` and
  `Back`. Check it once per session with `model_field_names`. If it's missing or its fields differ, tell the user and
  ask which note type to use.

## 4. Add the selected cards

Call `add_notes` once, with up to 100 notes per call:

- `deck_name`: `default`. `model_name`: `xbasic`.
- For each card: `fields` is `{"Front": <question>, "Back": <answer>}`. Copy the HTML exactly as it appears in the
  card's block, without the leading `Q: ` and `A: `. Keep the bracketed hint on the back.
- `tags`: the card's `Tags:` line split on spaces, one array element per tag.
- Leave `allow_duplicate` at `false`, so Anki skips a card whose front already exists in the collection.

## 5. Report

In one or two lines, give the number of cards added, skipped as duplicates, and failed, with their card numbers.
Don't offer to sync with AnkiWeb: the user syncs by hand. If they ask for a sync, follow the job flow in the `sync`
tool's description (start it, then poll until it finishes).

## Rules

- Add only the cards the user selected. Never add cards they didn't pick, and never edit or delete existing notes in
  this step.
- Never call `delete_notes`. An existing note the new cards replace is soft-deleted only when the user asks
  ([`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../../docs/ANKI_SYSTEM.md#deleting-cards)).
- If `add_notes` fails as a whole (for example, Anki was closed in the meantime), say so and keep the batch in the
  chat. Don't retry on your own.
