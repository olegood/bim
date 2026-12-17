---
name: bim-write
description: >
  Generate Anki Q/A flashcards tagged against the user's own tag taxonomies in topic/ (topic::, bloom::). Use this whenever the user wants flashcards, Anki cards, Q/A pairs, or spaced-repetition cards from a topic, notes, a book chapter, documentation, or a pasted passage — e.g. "Let's learn Kafka consumer groups", "make cards on git interactive rebase", "turn this chapter into Anki cards", "rewrite #4" — even if they don't say "Anki" or mention tags or taxonomies. It checks every fact against the current documentation and warns about anything wrong, outdated, or deprecated, in the request or on an old card. Before offering a card it compares it with the cards already in Anki: where one already holds the fact it proposes a fix or a replacement, and where that card is suspended it offers to bring it back into study, rewritten first if it needs it, along with the other suspended cards on the same subject. It proposes a taxonomy leaf where a card needs one that topic/ lacks.
effort: high
allowed-tools:
  - Bash(python3 ${CLAUDE_PROJECT_DIR}/scripts/anki_mcp.py check *)
  - Bash(python3 scripts/anki_mcp.py check *)
  - Bash(python3 ${CLAUDE_PROJECT_DIR}/.claude/skills/bim-check/scripts/anki_health.py --drafts *)
  - Bash(python3 .claude/skills/bim-check/scripts/anki_health.py --drafts *)
  - Bash(python3 ${CLAUDE_PROJECT_DIR}/scripts/lint_taxonomy.py *)
  - Bash(python3 scripts/lint_taxonomy.py *)
disallowed-tools:
  - mcp__anki__delete_notes
  - mcp__anki__delete_media_file
  - mcp__anki__model_field_remove
  - mcp__anki__change_note_type
  - mcp__anki__tag_clear_unused
  - mcp__anki__update_notes
  - mcp__anki__card_change_deck
metadata:
  version: "1.4.1"
---

# BIM Write

Write atomic, self-contained Q/A flashcards and tag every card using the user's existing tag taxonomies. These
cards get imported into Anki and reviewed at random months later. Every card has to stand alone, and every tag has to
be one the user's system already recognizes. An invented tag pollutes searches and filtered decks.

`topic/` and `docs/` are read-only reference material. Never edit them while using this skill. The one exception is
a taxonomy leaf the user approved for a card of the batch ([§ 5](#5-tag-every-card)): one tag line, added under
`bim-topic`'s rules.

This skill owns the card-writing rules: [card-rules.md](references/card-rules.md) for every card, and
[changing-cards.md](references/changing-cards.md) for rewriting, splitting, or fixing a card that already exists.
`bim-fix` drafts its fixes under the same files. The tag rules belong to `bim-tag`
([tag-rules.md](../bim-tag/references/tag-rules.md)), and this skill follows them for every card it tags. Whether two
cards test the same fact is judged under `bim-check`'s [pair rules](../bim-check/references/pair-rules.md).

This skill adds notes, and adds a card only when no card in Anki tests its fact yet
([§ 6](#6-compare-with-the-cards-in-anki)). It never changes an existing note's `topic::` or `bloom::` tags, and
never calls `delete_notes`. It makes three changes to an existing note, each only after the user agreed to it for
that note:

- a `meta::` tag that queues a fix;
- the soft delete of a note that a new card replaces;
- **bringing a suspended card back** into study, as it is or with a new text the user approved
  ([bring-back.md](references/bring-back.md)). This is the only case in which this skill changes a note's text, and
  it logs the old text first, so `/bim-fix undo <id>` can restore it.

It hands other work to the skill that owns it:

- **An active note in Anki needs new text**: that's `bim-fix`. Offer to tag the note with the matching `meta::` tag so
  it joins the fix queue, then point to `/bim-fix nid:<id>` (see [changing-cards.md](references/changing-cards.md)).
- **A note in Anki needs other tags**: that's `/bim-tag nid:<id>`.
- **No taxonomy covers the material**, or the map needs more than a leaf: that's `/bim-topic <topic>`.
- **A new card replaces an existing one** and the user wants the old one gone: soft-delete it as
  `meta::delete-candidate::superseded` per
  [`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../docs/ANKI_SYSTEM.md#deleting-cards), after the new card is added.
- **Two notes in Anki duplicate each other**: that's `/bim-check 'nid:<a>,<b>'`.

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
- **Proposals from an apply session** (`bim-quiz` lists them, and the user asks for some: "write 1 and 3") are one
  card each: the fact as proposed, at the level named, with the session's task as the reason and not as the card's
  text. Add no cards around them. Steps 2 to 8 apply as for any batch.
- **"Exact names"** means one card per item: the front describes the item's purpose, the back is the exact identifier.
- If no topic or material was given, ask what to make cards on. Otherwise start right away. There's no
  "acknowledge and wait" step.

## 2. Find the right taxonomy

Follow [`bim-tag`'s tag rules › Find the taxonomy](../bim-tag/references/tag-rules.md#find-the-taxonomy): pick the
1–3 matching files in `topic/`, read them in full once per conversation, and say in one line which ones you used. If
no taxonomy fits, say so and offer `/bim-topic <topic>`; never make up a `topic::` tag.

## 3. Check the facts

A card is repeated for years, so a wrong one teaches the mistake thoroughly. Check the facts of every batch, however
small or familiar the subject:

- **What to check**: what the user's request states or implies, every fact that goes on a draft, and every suspended
  card before it is offered ([§ 6](#6-compare-with-the-cards-in-anki)): it may have gone out of date since it was
  written. A passage the user pasted and a book are sources to check too, not proof.
- **Against what**: the current official documentation, with web search or fetch, or a primary source where no
  official one exists. Never memory, for names, flags, defaults, limits, and values above all. Where the docs are
  silent, running the tool in a scratch folder is a check too: say that this is the source. A page already read in
  this conversation isn't fetched again. If the web can't be reached, say so first and ask whether to go on with
  unchecked cards.

**Always warn, and explain.** Report every problem you find, in the request or on a card in Anki: a command that
doesn't work, a misspelled, deprecated, or removed flag, a changed default, an incomplete list, a claim that is only
partly true. Say what is wrong, what is right now, since which version when the docs say, and the page. Put it
**before** the cards, and again in the question of the card it concerns, because the dialog can cover the chat.

Then what becomes of it:

- **Corrected by default.** New cards are about the correct fact, and an outdated suspended card gets a corrected
  text. Where the mistake is a likely exam trap, add one card that targets it.
- **Outdated**: true for an older version, not for the current one. The user may have a reason to learn it (an old
  cluster at work), so it can still be a card, but only on their explicit yes for that card, given in its own
  question, where it is labeled **outdated** and never recommended. "Add all", "bring back the rest", an unanswered
  question, and the request itself are not that yes, even when the request names the old version. Draft such a card
  when the request asks for the old version, or when someone who still runs it would need the fact. Otherwise explain
  the problem, and say that the user can ask for the old fact as a card. A new card of this kind names its version on
  the front ("In Kubernetes 1.24 and earlier, …"), which keeps it true.
- **Wrong in every version**: explain it and offer only the correction.
- **Not verifiable**: leave it off the new cards and say so after the batch. A suspended card is offered with the
  warning that it isn't verified.

When the docs are newer than a taxonomy's version note, follow the docs and point out the discrepancy after the cards.

## 4. Write the cards

Read [references/card-rules.md](references/card-rules.md) before writing the first card of the conversation. It contains
the full rules, the topic defaults, and worked examples. Like the taxonomy, it stays valid for later batches while it
is still in your context. The rules that matter most:

- **One atomic fact per card**, answerable in 5–7 seconds. Non-atomic cards are the main cause of leeches. If a card
  takes longer than that, split it.
- **Self-contained front**: open with the product or setting ("In Gradle, …") and say what kind of answer is expected
  ("which flag", "which XML tag"). Write for someone who last saw this topic 8 months ago.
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
- **Bracketed hint** after the answer, only when it adds what the card lacks: a decoding, a mnemonic, the nearest
  neighbor, the reason, an example. Never a repeat of the question or the answer, never the obvious; no hint is
  better than a filler ([Hints](references/card-rules.md#hints)).
- **Never `&nbsp;`**: use plain spaces only.

## 5. Tag every card

Every card gets both namespaces on one `Tags:` line, chosen under
[`bim-tag`'s tag rules › Choose the tags](../bim-tag/references/tag-rules.md#choose-the-tags): 1–3 `topic::` tags
from the files you read and exactly one `bloom::` tag. Never a priority tag.

**A missing leaf.** When a file owns a card's fact and none of its tags covers it, follow
[tag rules › A missing leaf](../bim-tag/references/tag-rules.md#a-missing-leaf): don't make the tag up. Check the
leaf against `bim-topic`'s
[Add one leaf to an existing file](../bim-topic/SKILL.md#add-one-leaf-to-an-existing-file), give the card the parent
tag for now, and propose the leaf with the batch:

1. In the output, list each proposed leaf: the tag line with its `#` comment as it would stand in the file, the file
   and section, the cards it is for, and one line on why no existing tag covers them.
2. After the batch and before the Add dialog, ask with `AskUserQuestion`, one question per leaf, headed
   `Leaf <n>`: **Add the leaf** or **Use the parent tag**. Put the tag line, the file and section, and the fronts
   of its cards in the option preview. Up to 4 leaves per call.
3. For each approved leaf: add the one line to the file under `bim-topic`'s rules, then run
   `python3 scripts/lint_taxonomy.py topic/<file>.md` and fix every error. Change nothing else in the file.
4. Say in one line which cards now carry the leaf in place of the parent tag, and use the new tags from here on (the
   Add dialog, `add_notes`, the copy hint). Don't print the cards again.
5. A declined leaf changes nothing: the card keeps the parent tag.

Without Anki the leaf is still proposed: it is a change to the repo, not to Anki. The edit stays in the working tree
for the user to commit. More than five leaves for one batch, or a whole area, is `/bim-topic <topic>` instead.

## 6. Compare with the cards in Anki

Follow [references/overlap.md](references/overlap.md) before the batch is shown. It needs Anki; without it, the batch
goes out as drafted, with one line saying it was not compared.

1. Run the shared Anki check (`python3 scripts/anki_mcp.py check`), once per batch. Unless it says `ANKI UP` and the
   Anki tools load, skip this step and step 8.
2. Write the drafts to a file in the scratchpad and run
   `python3 .claude/skills/bim-check/scripts/anki_health.py --drafts <file> --suspended`. Fix what its `rule` lines
   report.
3. Read the close notes and the same-tag notes it lists, and judge each pair under the
   [pair rules](../bim-check/references/pair-rules.md).
4. Give each draft one verdict: **New**, **Another side**, **Duplicate**, **Bring back**, **Enhance**, **Replace**,
   **Merge**, or **Split first**. A card is offered as new only when no note tests its fact, or when it tests another
   side of the subject. Where a note already holds the fact, propose what improves the collection: nothing, a fix to
   the note through `bim-fix`, a replacement, or, when the note is suspended, bringing it back.
5. Follow [references/bring-back.md](references/bring-back.md) for every note the script marks `suspended`: the ones
   that hold a draft's fact, and the others on the subject the user is learning. Check the facts of each before it is
   offered, and decide whether it comes back as it is or needs a new text first.

Don't propose a change to a note for wording taste: a fix resets its card.

## 7. Output

Follow [references/output-format.md](references/output-format.md):

- Start with any warning from the fact check, then the taxonomy line, then the cards that are offered. After them
  come the cards that overlap a note in Anki, each with that note and its verdict, the suspended cards on the same
  subject, and the proposed leaves.
- Put each card in its own fenced code block with no language identifier, as `Q:`, `A:`, and `Tags:` lines. Number
  cards in bold above the block and group them under subheadings when the material has natural sections. The fence is
  what keeps `<code>` and `<pre>` visible as literal markup instead of being rendered.
- Use this one format whether or not Anki is reachable. Without Anki, the user copies the cards from the chat by hand.
- End with the total card count and the Bloom distribution, short notes where they help, and **Sources**.
- Cards go in chat only. Don't render them in artifacts, canvases, or widgets, and don't write files unless the user
  asks for a file (the drafts file of step 6 is a working file in the scratchpad). The question dialogs of steps 5
  and 8 are only for deciding on leaves and cards.

The user may steer a batch with modifiers such as `Difficulty level:`, `Target card count:`, and `Focus on:`. They're
listed in the output-format reference.

## 8. Offer to add the cards to Anki

When the Anki MCP server is reachable, Anki is running locally and the cards can go straight in. After the batch,
follow [references/add-to-anki.md](references/add-to-anki.md):

1. Use the Anki check of step 6; don't run it again. If Anki wasn't reachable there, end with the copy hint and stop.
2. Ask with the multiple-choice question tool (`AskUserQuestion` in Claude Code), **5–7 cards per dialog**. Cards
   that only need a yes or no (a sound new card, a sound suspended one) share a tick list; a card with a real choice,
   and any card with a warning, gets a question of its own with the options of its verdict. The user sees each card's
   front and back verbatim in the dialog. A **Duplicate** isn't asked. Without such a tool, ask in the chat.
3. Always add to the `default` deck with the `xbasic` note type. Don't ask which deck.
4. Add the chosen cards with one `add_notes` call. Then make the changes the user chose for notes in Anki: the soft
   delete of a replaced note, the `meta::` tag of a queued fix, and the suspended cards that come back, rewritten
   where the user approved the new text. Report the counts, and name `/bim-fix nid:<ids>` for the queued notes. Don't
   offer a sync.

## Before you send

Quickly check the batch:
- Every tag exists in a file you read, and every card has both namespaces and no priority tag. A proposed leaf
  is on no card until the user approved it and the linter passed.
- Every fact, the suspended cards' included, was checked against a page you read in this conversation, and every
  problem found is explained before the cards. An outdated card is labeled so.
- With Anki reachable, every card has a verdict, and every card that overlaps a note is shown with that note. No
  held card is offered.
- No front contains its answer.
- Every card passes the [Stand-alone test](references/card-rules.md#stand-alone-test): read alone, among unrelated
  cards, its setting is named, it points to nothing outside itself, and parallel cards differ on the front.
- No `<pre>` line is over 35 characters.
- There's no Markdown backtick or `&nbsp;` inside any card.
