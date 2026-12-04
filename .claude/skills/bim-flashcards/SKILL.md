---
name: bim-flashcards
description: >
  Generate Anki Q/A flashcards tagged against the user's own tag taxonomies in topic/ (topic::, source::, bloom::). Use this whenever the user wants flashcards, Anki cards, Q/A pairs, or spaced-repetition cards from a topic, notes, a book chapter, documentation, or a pasted passage — e.g. "Let's learn Kafka consumer groups", "make cards on git interactive rebase", "turn this chapter into Anki cards", "cards for this, source::book::kleppmann::ddia", "rewrite #4" — even if they don't say "Anki" or mention tags or taxonomies.
disallowed-tools:
  - mcp__anki__delete_notes
  - mcp__anki__delete_media_file
  - mcp__anki__model_field_remove
  - mcp__anki__change_note_type
  - mcp__anki__tag_clear_unused
---

# BIM Flashcards

Write atomic, self-contained Q/A flashcards and tag every card using the user's existing tag taxonomies. These
cards get imported into Anki and reviewed at random months later. Every card has to stand alone, and every tag has to
be one the user's system already recognizes. An invented tag pollutes searches and filtered decks.

`topic/` and `docs/` are read-only reference material. Never edit them while using this skill.

This skill only adds notes. It never edits or deletes notes already in Anki, and never calls `delete_notes`. When a new
card replaces an existing one and the user wants the old one gone, soft-delete it as
`meta::delete-candidate::superseded` per
[`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../docs/ANKI_SYSTEM.md#deleting-cards), after the new card is added.

## 1. Read the request

- **"Let's learn X"** (or any topic or passage) means: make a batch of cards covering X. Treat X as a statement of what
  the user wants to remember, not as a fact to accept.
- **Single-card requests** ("rewrite #4", "rephrase", "another variant", "make it compact", "add context so it stands
  alone") get only the changed card with its tags, followed by one or two sentences on what changed and why.
- **"One card listing all of them"** or **"one card for the four values"** is honoured even though it breaks atomicity.
  See *Enumeration cards* in the card rules.
- **"Exact names"** means one card per item: the front describes the item's purpose, the back is the exact identifier.
- If no topic or material was given, ask what to make cards on. Otherwise start right away. There's no
  "acknowledge and wait" step.

## 2. Find the right taxonomy

`topic/` holds one Markdown taxonomy per technology or domain (`git.md`, `kafka.md`, `fastapi.md`, …).
Choose the files from what the conversation is actually about. Don't load all of them.

A learning session usually stays on one topic, so this lookup normally happens once per conversation. If the matching
taxonomy files and `docs/ANKI_SYSTEM.md` were already read in full earlier in this conversation, use them as they are:
don't list, grep, or read them again for the next batch, a rewrite, or a modifier such as `Focus on:`. Look up and
read again only when:

- the material moves to a domain that the files you read don't cover (then read just the new file);
- a file you read has changed since, for example after `/bim-taxonomy` or an edit by the user;
- the earlier read is no longer in your context, for example after the conversation was summarized. A summary or a
  remembered tag is not enough: tags must come from the file itself.

1. List the file names: `ls topic/`. The names usually identify the domain straight away.
2. If the name alone doesn't settle it (synonyms, umbrella topics like `kubernetes.md` vs `kind.md`, or concepts
   with no obvious file), map each file to its tag root, and read the **Scope:** lines when roots look alike:
   ```bash
   grep -m1 -H '^\*\*Root:\*\*' topic/*.md
   ```
   Every file has exactly one root, and no two files share one.
3. Read the 1–3 best-matching files in full. Each file lists its `topic::` tags inside code blocks, plus a
   **Bloom's Guidance** section and a **Related files** list. **Related files** lists only ownership boundaries:
   which neighbouring file owns which facts. When the material crosses into a neighbouring domain (FastAPI + Pydantic,
   Kubernetes + Helm), read that file too and tag each card under the file the entry says owns the fact.
4. Read [`docs/ANKI_SYSTEM.md` › Required Tag Namespaces](../../../docs/ANKI_SYSTEM.md#required-tag-namespaces)
   (`topic::`, `source::`, `bloom::`). That is where the `source::` patterns (`source::book::<author>::<title>`,
   `source::docs::<product>`, `source::docs::gnu-<pkg>`, …), the established `source::docs::` slugs, and the Bloom
   vocabulary are defined.
5. Before the cards, tell the user in one line which taxonomy files you used, e.g. *"Taxonomy: `topic/git.md`"*.

**If no taxonomy fits**, say so plainly and offer to create one with `/bim-taxonomy <topic>`. Don't make up `topic::`
tags. A guessed tag looks valid but silently breaks the user's hierarchy. If they still want cards now, use the closest
existing tag only if it truly covers the material, and say that you did.

Use only `topic::` tags that appear in the files you read. A card may be broader than the deepest leaf. In that case
use the parent tag that exists rather than inventing a new leaf.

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
- **Never leak the answer** onto the front: describe the purpose or behaviour instead.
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

Every card gets all three namespaces on one `Tags:` line:

- `topic::`: 1–3 tags, only as many as genuinely fit. One is fine.
- `source::`: if the user supplies a fully formed `source::…` tag (or `Source: source::…`), apply it **verbatim** to
  every card in the batch, without remapping or reformatting. Otherwise pick the most accurate source per card using the
  `docs/ANKI_SYSTEM.md` patterns and established slugs (see [card-rules.md › Versions, dates, and
  sources](references/card-rules.md#versions-dates-and-sources)). Never add a separate `Source:` line to a card. The
  source lives only in the tag.
- `bloom::`: exactly one. The primary cognitive demand. On a first pass most cards are `bloom::remember` or
  `bloom::understand`. Use `apply`, `analyze` and `evaluate` sparingly.

Never add a `cram::` tag or any other priority tag. Cards carry no priority: what matters depends on the goal of each
cram, and `bim-cram` works that out when the user drills.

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

1. Check that the Anki MCP tools exist and `list_decks` answers. If not, end with the copy hint and stop.
2. Ask about each card with the multiple-choice question tool (`AskUserQuestion` in Claude Code): one **Add** /
   **Skip** question per card, headed `Card <n>`, with the card's front and back verbatim (HTML intact, tags left out)
   in the option preview. Without such a tool, ask in one chat line which card numbers to add.
3. Always add to the `default` deck with the `xbasic` note type. Don't ask which deck.
4. Add only the cards marked **Add** with one `add_notes` call, then report added, duplicate, and failed counts.
   Don't offer a sync.

## Before you send

Quickly check the batch:
- Every tag exists in a file you read, and every card has all three namespaces and no `cram::` tag.
- No front contains its answer.
- Every card passes the [Stand-alone test](references/card-rules.md#stand-alone-test): read alone, among unrelated
  cards, its setting is named, it points to nothing outside itself, and parallel cards differ on the front.
- No `<pre>` line is over 35 characters.
- There's no Markdown backtick or `&nbsp;` inside any card, and no `Source:` line.
