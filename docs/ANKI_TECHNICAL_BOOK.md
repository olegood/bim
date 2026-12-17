# ANKI_TECHNICAL_BOOK.md

> Six-stage workflow for extracting and encoding knowledge from technical books into Anki, with the annotation symbols
> that connect reading to card creation.

---

## Overview

Reading a technical book without a structured encoding workflow produces shallow, short-lived learning. This document
defines a six-stage process that treats reading and card creation as distinct, sequential activities — each with its
own session, purpose, and deliverable.

The stages map directly to the Bloom's taxonomy progression in [`ANKI_BLOOMS.md`](ANKI_BLOOMS.md):

| Stage           | Activity                    | Bloom's Level |
|-----------------|-----------------------------|---------------|
| 0 — Setup       | Survey book; set up tags    | —             |
| 1 — Read        | Annotate; free recall       | —             |
| 2 — Create      | Encode cards                | 1–2 primarily |
| 3 — Review      | Active review; extend cards | 2–4           |
| 4 — Consolidate | Post-book audit             | 3–5           |
| 5 — Maintain    | Normal maintenance cycle    | —             |

---

## Stage 0: Pre-Reading Setup

Do this before opening Chapter 1.

### Define Your Purpose

Write one sentence answering: *"What do I need to be able to do with this knowledge?"*

This sentence decides how deeply you read and encode each chapter. Without a purpose statement, you will encode
everything equally and remember nothing distinctly. The sentence stays with you, not with the cards: when it's time to
review for a goal, `/bim-cram <topic and/or goal>` works out the priorities for that goal from the topic's knowledge map.

Examples:

```
"I need to design storage systems confidently and understand the tradeoffs."
"I need to pass a systems design interview at a senior level."
"I need to understand enough to evaluate architectural decisions at work."
```

### Survey the Book

Before reading, spend 20–30 minutes surveying the full structure:

- Read the table of contents in full
- Read chapter summaries or opening paragraphs for each chapter
- Read the conclusion or final chapter if one exists

Classify each chapter by how much it serves your purpose:

```
Core        — will be read carefully and encoded fully
Secondary   — will be read and partially encoded
Peripheral  — skim only; encode if something stands out
```

This classification decides your reading and encoding effort for the book. It isn't written onto the cards: cards carry
no priority tag, because what matters changes with each goal you review for (see [`ANKI_SYSTEM.md` › No priority
tags](ANKI_SYSTEM.md#no-priority-tags)).

### Set Up the Tags and Notes

Before encoding any cards:

1. Check that `topic/` has a taxonomy for the book's subject; if not, create one with `/bim-topic <topic>`
2. Create a parallel notes file for the book (see [Parallel Reading Notes File](#parallel-reading-notes-file)), and
   write the day you start at its top
3. Note the search that finds the book's cards, by its topic and by when they were added:
   `tag:topic::<root> added:<days since you started>`, with `(tag:topic::<a> or tag:topic::<b>)` when the book spans
   two topics

---

## Stage 1: First-Pass Reading

**Rule: read for understanding only. Create zero cards during this stage** (why: [`ANKI_BEST_PRACTICES.md` › The
Sequence Is Non-Negotiable](ANKI_BEST_PRACTICES.md#the-sequence-is-non-negotiable)).

### The Annotation Pass

Annotate while reading using the [Annotation Symbols](#annotation-symbols) below. Mark the material — do not encode it.
The symbols are a deferred encoding queue, not a card-writing trigger.

The most important rule: **never annotate what you don't understand.** Mark `?` and continue. Annotating confused
material produces confused cards.

### End-of-Chapter Free Recall

After finishing each chapter — before reading the next — close the book and write freely for 5–10 minutes:

*"What were the key ideas? What surprised me? What connects to things I already know? What am I still confused about?"*

This is the highest-leverage retention technique in the entire workflow. Do not skip it. Do not do it with the book
open. The gaps revealed by free recall are exactly the gaps your cards need to address.

Write directly into your parallel notes file.

### Resolve All `?` Annotations Before Moving On

Do not carry unresolved questions across chapter boundaries. A `?` annotation means you did not understand something.
Encoding it before resolving it produces a card that is wrong or incoherent. Options:

- Re-read the passage
- Check the book's glossary or index
- Consult external documentation
- Look up a prerequisite concept

Mark the annotation as resolved before starting the card creation pass.

---

## Stage 2: Card Creation

Run this as a dedicated session, separate from the reading session. Ideal timing: same day or the morning after reading
the chapter, while the material is still fresh.

### The Encoding Workflow

Work through your annotations in the order of [The Encoding Pass](#the-encoding-pass) (`?` resolved first, then `★`,
`!`, …). The symbol decides what kind of question each card asks ([Annotation Symbols](#annotation-symbols)).

Turn the annotations into cards with `bim-write`:

```
Let's learn <the chapter's ideas, from your notes file>
```

It tags every card with `topic::` and `bloom::` from the taxonomy. At this stage most cards are
`bloom::remember` or `bloom::understand`; higher levels emerge later.

### Approve Each Card

The dialog of `bim-write` is the quality gate: nothing enters Anki without it. Read each card once as a
reviewer, not as its author, and skip any card that holds more than one fact or doesn't stand alone. Approving a whole
batch unread defeats the gate.

Before the dialog, `bim-write` compares the batch with the cards you already have
([`ANKI_SYSTEM.md` › New Cards Against the Deck](ANKI_SYSTEM.md#new-cards-against-the-deck)). A later chapter often
returns to a fact an earlier one gave you a card for: such a card is not offered again. Where the new chapter adds an
example or corrects the old card, the skill proposes to improve that card instead. Where the old card is
suspended, it offers to bring it back into study, with a new text first if it needs one.

### What Not to Create

- **Cards for things you don't understand yet.** Leave them out until the `?` is resolved.
- **Cards that restate the book verbatim.** Rewrite in your own words.
- **Cards for things you already know solidly.** If recall is automatic, the card adds noise, not value.
- **Cards for peripheral chapters.** Unless something genuinely surprises you, skip them.

---

## Stage 3: Active Review

This stage runs continuously alongside reading the rest of the book.

### Daily Review Loop

```
Morning:   Clear all due reviews
Encoding:  Create cards for previous chapter's annotations
Weekly:    Integration review — look for connections across chapters
```

The encoding session for Chapter N happens before reading Chapter N+1. This is the rule. Never carry more than one
un-encoded chapter.

### Extending Cards During Review

When reviewing a card that feels shallow or isolated:

- Add `meta::needs-example` so `/bim-fix` adds a concrete example (any change to the text resets the card, see
  [`ANKI_SYSTEM.md` › Changing Cards](ANKI_SYSTEM.md#changing-cards))
- If understanding has deepened, write a new card at the higher Bloom's level — don't retag this one (the tag follows
  the question, see [`ANKI_BLOOMS.md` › Tagging Rules](ANKI_BLOOMS.md#tagging-rules))
- Add `meta::needs-split` if the card has grown too broad

This is how Level 3 (Apply) and Level 4 (Analyze) cards emerge — from the experience of reviewing Level 1–2 cards over
time.

### The Weekly Integration Review

Once a week, spend 20 minutes browsing (not reviewing) the cards of the current book, found by its topic and the
days since you started it ([Set Up the Tags and Notes](#set-up-the-tags-and-notes)):

```
tag:topic::kafka added:30 tag:bloom::remember
```

Ask:

- What connections exist between these cards?
- Are there Level 1–2 cards that I now understand well enough to extend to Level 3?
- Are there any patterns or principles that span multiple chapters?

Turn a connection worth testing into its own card — an Analyze card on what separates or links the two ideas — rather
than a note on an existing card. Every card stays self-contained.

---

## Stage 4: Post-Book Consolidation

Run this within one week of finishing the book's final chapter.

### The Full Deck Audit

Search for all the cards you wrote from the book:

```
tag:topic::kafka added:90
```

Review each card critically:

- Does it still represent what you actually learned?
- Are there cards that duplicate others? Delete the weaker one.
- Are there cards that should be split?

Tag issues immediately: `meta::needs-rewrite`, `meta::needs-split`.

### The Free-Recall Concept Map

Without looking at your cards, write down the major ideas from the book and how they connect. This takes 15–30 minutes.

Compare your concept map against the cards you created. Gaps in the map that are not covered by cards are missing
encodings. Encode them now while the book is still fresh. Do not wait.

### Bloom's Level Audit

Run:

```
tag:topic::kafka added:90 tag:bloom::apply
tag:topic::kafka added:90 tag:bloom::analyze
tag:topic::kafka added:90 tag:bloom::evaluate
```

If these searches return very few cards, you have a coverage gap. At this stage, after reading the whole book, you have
enough context to write higher-level cards. Write at least 3–5 Apply-level scenario cards per major topic domain from
the book.

See [`ANKI_BLOOMS.md` › Level 3 is the Most Common Gap](ANKI_BLOOMS.md#level-3-is-the-most-common-gap) for guidance on
writing scenario cards.

### Close the Book

Once the audit is complete, export a collection backup (`File → Export → Anki Collection Package`).

---

## Stage 5: Long-Term Maintenance

Cards from this book enter the normal maintenance cycle described in [`ANKI_SYSTEM.md` › Refactoring
Schedule](ANKI_SYSTEM.md#refactoring-schedule).

When you start a related source (another book, a paper, a conference talk), pull up the existing cards on the topic
first:

```
tag:topic::sql is:review
```

Browsing them activates existing knowledge and shows what the new source adds: write cards for what is new, and tag
`meta::needs-rewrite` on any existing card the new source corrects.

---

## Annotation Symbols

A symbol system is only useful if it is fast and consistent: a symbol you hesitate over breaks reading flow. Use few
symbols, decide in the moment, and write each in one or two strokes.

| Symbol | Meaning                                                  | What the card asks                                    |
|--------|----------------------------------------------------------|-------------------------------------------------------|
| `★`    | Core concept — fundamental to the topic                  | One fact or definition: what X is or does             |
| `?`    | Don't fully understand yet                               | No card until resolved                                |
| `!`    | Surprising, counterintuitive, contradicts a prior belief | Why X behaves unexpectedly, or what causes this error |
| `W`    | Why something works — mechanism, not just fact           | Why X happens, or how X works                         |
| `T`    | Tradeoff or design decision with competing forces        | When to choose X over Y, and what it costs            |
| `→`    | Connects to something you already know                   | What separates or links the two, if worth testing     |
| `~`    | Interesting but peripheral                               | A card only if time permits                           |
| `✗`    | Wrong, outdated, or contradicts a source you trust       | No card: investigate                                  |

`★` combines with another symbol when both apply: `★?` (core but not yet understood — resolve first), `★W`, `★T`.

Short margin text helps where a symbol alone is ambiguous: `? durability` (the term you don't understand),
`→ topic::sql::indexes::btree` (the tag it connects to). Anything longer than five words goes into the notes file.

### Digital Books

Map the symbols to highlight colors for one-tap annotation:

| Color    | Symbol    | Meaning                             |
|----------|-----------|-------------------------------------|
| 🟡 Yellow | `★`       | Core concept — will become a card   |
| 🔵 Blue   | `?`       | Don't understand — needs resolution |
| 🟠 Orange | `!`       | Surprising or counterintuitive      |
| 🟢 Green  | `→`       | Connection to existing knowledge    |
| 🔴 Red    | `✗`       | Disputed, wrong, or contradicted    |
| 🟣 Purple | `T` / `W` | Tradeoff or mechanism               |

In a physical book, use pencil, write the symbol in the left margin, and tick `✓` once you've made the card.

### Parallel Reading Notes File

For material too complex for a margin symbol, keep a notes file per book. It becomes the main input of the card
creation pass — richer than margin symbols and searchable:

```
## Ch. 4 — Encoding and Evolution

★W  p.112  Write-ahead log: not just durability — also enables replication.

?   p.118  "Avro schema resolution" — don't understand how reader/writer
            schema negotiation works. Re-read + check Avro docs.

★T  p.124  Row-oriented vs. column-oriented storage:
            Row: fast writes, slow analytics
            Column: slow writes, fast analytics

→   p.131  Same ordering guarantees as topic::kafka::replication.
```

### The Encoding Pass

After finishing a chapter, the symbols become a processing queue. Work through them in this order:

| Step | Symbols     | Action                                                  |
|------|-------------|---------------------------------------------------------|
| 1    | `?`         | Resolve all gaps — nothing else until these are cleared |
| 2    | `★`         | Core cards — one atomic fact per card                   |
| 3    | `!`         | Counterintuitive cards — high value                     |
| 4    | `W` and `T` | Mechanism and tradeoff cards                            |
| 5    | `→`         | Connection cards, where the link is worth testing       |
| 6    | `~`         | Only if steps 1–5 are complete and time permits         |
| 7    | `✗`         | Research list only — not Anki                           |

Mark each annotation done (`✓` in the margin, or `[done]` in the notes file) once its card exists.

---

## Common Failure Modes

| Failure                           | Cause                                      | Fix                                                                          |
|-----------------------------------|--------------------------------------------|------------------------------------------------------------------------------|
| Encoding during reading           | Reading and creating in the same session   | Strict session separation; annotate only while reading                       |
| Skipping free recall              | Feels like wasted time                     | Free recall is the highest-leverage step; do it before encoding              |
| Encoding before understanding     | Creating cards from `?`-annotated passages | Resolve all `?` before the encoding session                                  |
| All cards at bloom::remember      | Never writing Why or Tradeoff cards        | Use the `W` and `T` symbols; check [`ANKI_BLOOMS.md`](ANKI_BLOOMS.md)        |
| Carrying un-encoded chapters      | Too many chapters ahead of encoding        | One chapter encoding limit; encode before reading next chapter               |
| Adding cards without reading them | Approving a whole batch unread             | Read each card as a reviewer in the Add / Skip dialog                        |
| No post-book audit                | Assuming Stage 2 was complete              | Stage 4 is mandatory; Level 3–5 cards cannot be written during first reading |
