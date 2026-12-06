---
name: bim-write
description: >
  Generate Anki Q/A flashcards tagged against the user's own tag taxonomies in topic/ (topic::, source::, bloom::). Use this whenever the user wants flashcards, Anki cards, Q/A pairs, or spaced-repetition cards from a topic, notes, a book chapter, documentation, or a pasted passage — e.g. "Let's learn Kafka consumer groups", "make cards on git interactive rebase", "turn this chapter into Anki cards", "cards for this, source::book::kleppmann::ddia", "rewrite #4" — even if they don't say "Anki" or mention tags or taxonomies.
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

# BIM Write

Write atomic, self-contained Q/A flashcards and tag every card using the user's existing tag taxonomies. These
cards get imported into Anki and reviewed at random months later. Every card has to stand alone, and every tag has to
be one the user's system already recognizes. An invented tag pollutes searches and filtered decks.

`topic/` and `docs/` are read-only reference material. Never edit them while using this skill.

This skill owns the card-writing rules: [card-rules.md](references/card-rules.md) for every card, and
[changing-cards.md](references/changing-cards.md) for rewriting, splitting, or fixing a card that already exists.
`bim-fix` drafts its fixes under the same files. The tag rules belong to `bim-tag`
([tag-rules.md](../bim-tag/references/tag-rules.md)), and this skill follows them for every card it tags.

This skill adds notes. It never changes the text of a note already in Anki, never changes its `topic::`, `source::`,
or `bloom::` tags, and never calls `delete_notes`. The only tag it puts on an existing note is a `meta::` tag the
user agreed to. It hands other work to the skill that owns it:

- **A note in Anki needs new text**: that's `bim-fix`. Offer to tag the note with the matching `meta::` tag so it
  joins the fix queue, then point to `/bim-fix nid:<id>` (see [changing-cards.md](references/changing-cards.md)).
- **A note in Anki needs other tags**: that's `/bim-tag nid:<id>`.
- **No taxonomy covers the material**: that's `/bim-topic <topic>`.
- **A new card replaces an existing one** and the user wants the old one gone: soft-delete it as
  `meta::delete-candidate::superseded` per
  [`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../docs/ANKI_SYSTEM.md#deleting-cards), after the new card is added.

## 1. Read the request

- **"Let's learn X"** (or any topic or passage) means: make a batch of cards covering X. Treat X as a statement of what
  the user wants to remember, not as a fact to accept.
- **Single-card requests** ("rewrite #4", "rephrase", "another variant", "make it compact", "add context so it stands
  alone") get only the changed card with its tags, followed by one or two sentences on what changed and why. Follow
  [changing-cards.md](references/changing-cards.md).
- **A change to a note already in Anki** ("fix this card in Anki", a note ID): don't edit it. Say it goes through
  `/bim-fix nid:<id>`, and offer to put it in the queue with the matching `meta::` tag (see
  [changing-cards.md](references/changing-cards.md)).
- **"One card listing all of them"** or **"one card for the four values"** is honored even though it breaks atomicity.
  See *Enumeration cards* in the card rules.
- **"Exact names"** means one card per item: the front describes the item's purpose, the back is the exact identifier.
- If no topic or material was given, ask what to make cards on. Otherwise start right away. There's no
  "acknowledge and wait" step.

## 2. Find the right taxonomy

Follow [`bim-tag`'s tag rules › Find the taxonomy](../bim-tag/references/tag-rules.md#find-the-taxonomy): pick the
1–3 matching files in `topic/`, read them in full once per conversation, and say in one line which ones you used. If
no taxonomy fits, say so and offer `/bim-topic <topic>`; never make up a `topic::` tag.

## 3. Check the facts

- Before writing cards about a product, tool, API, CLI, file format, or anything version-dependent, check the current
  official documentation with web search or fetch. Don't rely on memory for names, flags, defaults, limits, or values.
- If the request contains a wrong or outdated premise (a wrong value, a feature that no longer exists, an incomplete
  list, a misspelled flag), say so in one or two sentences **before** the cards, then write the cards about the correct
  fact. Where the mistake is a likely exam trap, add one card that targets it.
- When the docs are newer than a taxonomy's version note, follow the docs and point out the discrepancy after the cards.
- If a fact can't be verified, leave it off the cards and say so after the batch.

## 4. Write the cards

Read [references/card-rules.md](references/card-rules.md) before writing the first card of the conversation. It contains
the full rules, the topic defaults, and worked examples. Like the taxonomy, it stays valid for later batches while it
is still in your context. The rules that matter most:

- **One atomic fact per card**, answerable in 5–7 seconds. Non-atomic cards are the main cause of leeches. If a card
  takes longer than that, split it.
- **Self-contained front**: open with the product or setting ("In Gradle, …") and say what kind of answer is expected
  ("which exact flag", "which XML tag"). Write for someone who last saw this topic 8 months ago.
- **Stands alone in a mixed review**: every card, new or rewritten, passes the
  [Stand-alone test](references/card-rules.md#stand-alone-test). It comes up between unrelated cards, without its
  batch: no "this" or "the above", no term from the source left unexplained, and a front that tells it apart from its
  parallel cards. A rewrite that makes a card compact or simpler keeps its context.
- **Never leak the answer** onto the front: describe the purpose or behavior instead.
- **Q/A only**: no cloze, no reverse cards, no yes/no or negatively phrased questions. Prefer *why* and *when* over *what*.
- **Short fronts** (about 25 words, a `<pre>` block not counted): a soft cap that never beats the context a card
  needs to stand alone.
- **Short answers** (under 10 words). The exceptions are one verbatim command or snippet (never more than one per
  card) and enumeration cards the user asked for.
- **HTML, not Markdown, inside cards**: use `<code>` for inline code and `<pre>` for multi-line, on both the question
  and the answer side. Keep `<pre>` lines to 35 characters or fewer, and split long commands with a trailing `\`.
  Escape angle brackets shown as text (`&lt;role&gt;`).
- **Bracketed hint** after the answer when it aids recall: `<code>-d</code> [-d = "detached"]`.
- **Never `&nbsp;`**: use plain spaces only.

## 5. Tag every card

Every card gets all three namespaces on one `Tags:` line, chosen under
[`bim-tag`'s tag rules › Choose the tags](../bim-tag/references/tag-rules.md#choose-the-tags): 1–3 `topic::` tags
from the files you read, one `source::` tag (a user-supplied `source::…` tag applied verbatim to the whole batch), and
exactly one `bloom::` tag. Never a priority tag, and never a `Source:` line on the card.

## 6. Output

Follow [references/output-format.md](references/output-format.md):

- Start with any premise correction, then the taxonomy line, then the cards.
- Put each card in its own fenced code block with no language identifier, as `Q:`, `A:`, and `Tags:` lines. Number
  cards in bold above the block and group them under subheadings when the material has natural sections. The fence is
  what keeps `<code>` and `<pre>` visible as literal markup instead of being rendered.
- Use this one format whether or not Anki is reachable. Without Anki, the user copies the cards from the chat by hand.
- End with the total card count and the Bloom distribution, short notes where they help, and **Sources**.
- Cards go in chat only. Don't render them in artifacts, canvases, or widgets, and don't write files unless the user
  asks for a file. The question dialog in step 7 is only for picking cards.

The user may steer a batch with modifiers such as `Difficulty level:`, `Target card count:`, `Focus on:` and `Source:`.
They're listed in the output-format reference.

## 7. Offer to add the cards to Anki

When the Anki MCP server is reachable, Anki is running locally and the cards can go straight in. After the batch, follow
[references/add-to-anki.md](references/add-to-anki.md):

1. Run the shared Anki check (`python3 scripts/anki_mcp.py check`). Unless it says `ANKI UP` and the Anki tools load,
   end with the copy hint and stop.
2. Ask about each card with the multiple-choice question tool (`AskUserQuestion` in Claude Code): one **Add** /
   **Skip** question per card, headed `Card <n>`, with the card's front and back verbatim (HTML intact, tags left out)
   in the option preview. Without such a tool, ask in one chat line which card numbers to add.
3. Always add to the `default` deck with the `xbasic` note type. Don't ask which deck.
4. Add only the cards marked **Add** with one `add_notes` call, then report added, duplicate, and failed counts.
   Don't offer a sync.

## Before you send

Quickly check the batch:
- Every tag exists in a file you read, and every card has all three namespaces and no priority tag.
- No front contains its answer.
- Every card passes the [Stand-alone test](references/card-rules.md#stand-alone-test): read alone, among unrelated
  cards, its setting is named, it points to nothing outside itself, and parallel cards differ on the front.
- No `<pre>` line is over 35 characters.
- There's no Markdown backtick or `&nbsp;` inside any card, and no `Source:` line.
