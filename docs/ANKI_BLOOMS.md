# ANKI_BLOOMS.md

> Integrating Bloom's Taxonomy into the Anki learning system — the `bloom::` tag, writing atomic Q/A cards at each
> cognitive level, topic coverage audits, and leech diagnosis.

---

## Why Bloom's Taxonomy Matters for Anki

Most Anki decks fail at transfer. A learner can answer every card correctly yet be unable to apply the knowledge to a
real problem, debug a system, or make a design decision under pressure. The cards worked — the knowledge didn't
transfer.

The root cause is almost always a **Bloom's level mismatch**: the deck tests Remember and Understand while the actual
skill requires Apply, Analyze, or Evaluate.

Bloom's Taxonomy (in its revised form, Anderson & Krathwohl, 2001) describes six levels of cognitive complexity. Used as
a design constraint, it transforms a deck from a fact archive into a structured progression from recognition to
judgment.

---

## Bloom's Taxonomy — The Six Levels

| Level              | Cognitive Operation                  | Key Verbs                                    | Anki Implication                                |
|--------------------|--------------------------------------|----------------------------------------------|-------------------------------------------------|
| 1 — **Remember**   | Retrieve facts from memory           | define, list, recall, identify, name         | Foundational — necessary but not sufficient     |
| 2 — **Understand** | Interpret and explain meaning        | explain, describe, summarize, classify       | Most "good" Anki cards live here                |
| 3 — **Apply**      | Use knowledge in a new situation     | implement, use, execute, demonstrate         | Requires scenario-based cards                   |
| 4 — **Analyze**    | Break down and examine relationships | compare, differentiate, examine, distinguish | Requires comparison and diagnosis cards         |
| 5 — **Evaluate**   | Make judgments using criteria        | justify, critique, assess, decide            | Requires judgment cards with competing criteria |
| 6 — **Create**     | Produce new work from components     | design, construct, formulate, propose        | Not cardable — belongs in practice projects     |

### The Crucial Insight

**Higher levels lean on the ones below them.** It is hard to Apply what you don't Understand, or to Analyze what you
can't Apply. The revised taxonomy treats this as a tendency, not a strict ladder, so a deck doesn't have to climb one
level at a time. In practice, though, a deck that skips the foundation produces brittle knowledge: the learner answers
cards correctly but fails when the context shifts even slightly.

The goal is not to have cards at every level for every concept. It is to consciously choose which levels matter for your
purpose and ensure the deck covers them.

---

## Bloom's Level Tag Convention

`bloom::` is one of the two required tag namespaces (see [`ANKI_SYSTEM.md`](ANKI_SYSTEM.md)). It makes coverage
auditable in Anki's browser.

### Tag Structure

```
bloom::remember       Level 1
bloom::understand     Level 2
bloom::apply          Level 3
bloom::analyze        Level 4
bloom::evaluate       Level 5
```

Level 6 (Create) is not tagged — it belongs in practice projects, not flashcards.

### Tagging Rules

- Tag every card with exactly one `bloom::` level — the **primary cognitive demand** of the card.
- Tag the highest level the card genuinely **requires**, not the highest level its answer happens to touch.
- A card that asks "What is X?" is Level 1 even if the answer is complex.
- A card that asks "Why does X happen under condition Y?" is Level 2.
- A scenario card is Level 3–5, depending on what it asks you to do:
    - carry out a known action in a given situation → **Apply**
    - diagnose a cause, or tell two things apart → **Analyze**
    - choose between defensible options under constraints → **Evaluate**
- If a card genuinely spans two levels, it is two cards. Split it.
- The level changes only when the question changes. If your understanding of a topic deepens, write a new card at the
  higher level. Don't retag the old card: a recall question tagged `bloom::apply` corrupts every coverage search.

### Example Tags

```
Q: In distributed systems, what does eventual consistency guarantee?
A: Replicas converge once writes stop
→ bloom::remember

Q: Under eventual consistency, why can a read return stale data?
A: Replicas apply writes asynchronously
→ bloom::understand

Q: Which Postgres statement adds an index to a 50M-row table without blocking writes?
A: <code>CREATE INDEX CONCURRENTLY</code>
→ bloom::apply

Q: A user updates their profile, refreshes, and sees the old value. Which consistency guarantee is missing?
A: Read-your-writes consistency
→ bloom::analyze

Q: A shopping cart must stay available during network partitions; brief staleness is acceptable. Strong or eventual consistency?
A: Eventual [carts can be merged; lost sales cost more]
→ bloom::evaluate
```

---

## Writing Cards at Each Level

### Upper Levels Still Follow the Card Rules

Every card the skills write is atomic Q/A: one fact, a short answer, recalled in seconds (see [`ANKI_SYSTEM.md` › Card
Design Rules](ANKI_SYSTEM.md#card-design-rules)). Bloom's levels do not relax that. An upper-level card moves the
complexity to the **front**. The scenario, symptom, or constraints live in the question, and the answer stays a single
short decision.

| Level    | Front carries                                | Back carries                                     |
|----------|----------------------------------------------|--------------------------------------------------|
| Apply    | A concrete situation with a clear goal       | The one action, command, or value                |
| Analyze  | A symptom, or two things to tell apart       | The cause, or the one distinguishing factor      |
| Evaluate | The options plus the constraints that decide | The choice, with the deciding reason in brackets |

Reading a scenario takes time. Recalling the answer must still be one quick decision. If the honest answer is a
paragraph, it is not a card: break it into a chain of smaller cards, or leave it to practice.

### The Same Concept at Each Level

The question wording is the primary signal of Bloom's level. The same underlying concept can be encoded at different
levels depending on how the question is framed.

**Concept: Write-Ahead Logging (WAL)**

```
Level 1 — Remember
Q: In database storage engines, what does WAL stand for?
A: Write-ahead log

Level 2 — Understand
Q: In a database, why does writing a change to the WAL before the data pages make crash recovery possible?
A: Committed changes survive in the log and can be replayed

Level 3 — Apply
Q: You bulk-load a throwaway Postgres staging table and can afford to lose it in a crash.
   How do you create it so its writes skip the WAL?
A: <code>CREATE UNLOGGED TABLE</code> [no WAL → fast, but emptied after a crash]

Level 4 — Analyze
Q: After a config change, a database's crash recovery takes minutes instead of seconds. The WAL is intact.
   What did the change most likely do?
A: Made checkpoints less frequent — a longer WAL tail to replay

Level 5 — Evaluate
Q: A write-heavy service with many small transactions needs crash recovery. WAL or shadow paging?
A: WAL [sequential appends beat copying whole pages per write]
```

### Keeping Upper-Level Cards Honest

**Scenario cards decay into recall.** After a few reviews you stop reasoning through the scenario and simply recognize
it: *this* story → *that* answer. The card still passes, but it now tests Level 1. Counter it:

- Write two or three scenarios for the same principle, with different surface details.
- Keep the scenario to the details that decide the answer. Memorable decoration makes recognition easier.
- Rewrite the scenario on mature upper-level cards from time to time (`tag:bloom::apply prop:ivl>180`, and likewise for
  `analyze` and `evaluate`). Keep the principle and change the story.

**Grade Evaluate cards on the reason.** An "A or B?" front can be guessed half the time. Press Good only if you also
recalled the bracketed reason. The right choice without the reason is Again.

### Practice Above Recall

A scenario card can only ever show one scenario. `/bim-quiz <topic> apply` writes fresh ones each time: tasks that
need several of the cards you have learned at once, typed and graded in the chat, and never rated
([`ANKI_SYSTEM.md` › A Quiz in the Chat](ANKI_SYSTEM.md#a-quiz-in-the-chat)). Use it where a topic is all
`bloom::remember` and you can't yet tell which Apply cards are worth writing: the tasks you miss show the gaps, and
the session proposes cards only for those.

---

## The Bloom's Coverage Audit

The most practical use of Bloom's taxonomy in this library is the **coverage audit**: for each topic you study, check
whether you have cards at each level that matters for your goal.

`/bim-coverage <topic>` does the counting: the cards per level for the topic, for each area of its taxonomy file, and
for each tag, with the tags below the minimum listed as gaps. It changes nothing. The judgment below stays yours.

### The Minimum per Tag

A tag with **5 or more cards** should have:

- at least one **Understand** card: why it works that way;
- at least one card at **Apply or above**: what to do, what went wrong, or which to choose.

Check this before any percentage. A topic can have a good mix overall and still hold a tag that is all recall.

Recall cards don't add up to the levels above them. In Agarwal's 2019 study of retrieval practice, fact quizzes improved
the recall of facts but not higher-order performance; practice at the level of the final test did ([a
summary](https://www.learningscientists.org/blog/2019/6/27-1)).

The minimum has exceptions:

- A tag of pure lookup facts (port numbers, abbreviations) may have nothing to explain or to apply.
- On a first reading, the Apply card can wait for the second pass (see [When to Write Each
  Level](#when-to-write-each-level)).
- For background reading, Apply and above are optional.

### Coverage Matrix

For each major `topic::` tag, map which Bloom's levels are represented by existing cards:

```
topic::sql::indexes

  Level 1 Remember  : ✓ (definitions of B-tree, hash index, covering index)
  Level 2 Understand: ✓ (why hash indexes don't support range queries)
  Level 3 Apply     : ✗ ← MISSING: no card on choosing an index for a given query
  Level 4 Analyze   : ✓ (what separates a B-tree index from a hash index)
  Level 5 Evaluate  : ✓ (add an index or accept the sequential scan, under stated constraints)
  Level 6 Create    : — (not applicable — belongs in practice)

  Gap: Level 3 — need a scenario card: "Given query X and schema Y, which index?"
```

### Which Levels Matter

Your goal for the topic decides which levels the audit should expect. The goal isn't stored anywhere: it is whatever
you are studying the topic for right now.

| Goal                                          | Levels to expect                                    | Rough mix, % |
|-----------------------------------------------|-----------------------------------------------------|--------------|
| Recall-heavy exam (definitions, names, flags) | 1–2 broadly; a few Level 3 for the core             | 65 / 25 / 10 |
| Hands-on exam (CKAD, CKA, RHCSA)              | 1–3; a Level 3 command card for every core task     | 45 / 20 / 35 |
| Scenario-based exam, or interview prep        | 1–2 as foundation; 3–5 for every core area          | 40 / 25 / 35 |
| Daily work                                    | 1–4; Level 5 only where you have made the decisions | 50 / 25 / 25 |
| Background reading                            | 1–2; upper levels are optional                      | 70 / 25 / 5  |

The mix is the share of a topic's cards at Remember / Understand / Apply and above. **The numbers are starting guesses,
not research**: no established ratio exists, so change them when your own results say otherwise. How to use them:

- **To choose what to write next**, never as a quota. Chasing a percentage produces recall cards dressed up as Apply.
- **Per topic, from about 30 cards.** Below that, a few cards move the percentages too much. A difference under 10
  points means nothing.
- **Never remove a good Remember card to fix the mix.** One Apply card draws on several facts, so a wide base is normal.
- **Cards aren't the only practice.** `/bim-quiz <topic> apply` trains the upper levels too and doesn't show in the mix.

### Level 3 is the Most Common Gap

Apply-level cards are the most commonly missing in technical decks. They require **scenario-based fronts** — not "what
is X?" but "given situation Y, what would you do?":

```
Common — Level 1
Q: In SQL databases, what is a covering index?
A: An index holding every column a query needs

Rare — Level 3
Q: <code>SELECT name, email FROM users WHERE age > 30</code> runs on a 1M-row Postgres table.
   What index lets it be answered without reading the table?
A: <code>(age) INCLUDE (name, email)</code> [covering → index-only scan]
```

Both cards are valid. The Level 3 card is harder to write but produces knowledge that transfers to real query tuning.

---

## Useful Bloom's Search Presets

In Anki, `tag:topic::sql` also matches every child tag (`topic::sql::indexes::btree`, …).

**All cards at a specific level:**

```
tag:bloom::remember
tag:bloom::understand
tag:bloom::apply
tag:bloom::analyze
tag:bloom::evaluate
```

**Cards missing a Bloom's tag:**

```
tag:topic::* -tag:bloom::*
```

Run this during monthly maintenance. Any card without a `bloom::` tag is unclassified.

**Level distribution for a topic:**

```
tag:topic::sql tag:bloom::remember
tag:topic::sql tag:bloom::understand
tag:topic::sql tag:bloom::apply
tag:topic::sql tag:bloom::analyze
tag:topic::sql tag:bloom::evaluate
```

Run each search and note the counts. A healthy topic has cards at multiple levels.

**Is a topic Remember-only (shallow coverage)?**

```
tag:topic::sql -tag:bloom::remember
```

Anki searches match individual cards, not topics, so check one topic at a time. If this search returns no cards,
everything in the topic has been memorized but not understood. Add why cards and scenario cards.

**Upper-level cards only (Evaluate + Analyze):**

```
tag:bloom::evaluate or tag:bloom::analyze
```

Browse this to confirm these cards are genuinely at the claimed level — they're easy to overrate.

**Mature scenario cards due for a new story:**

```
(tag:bloom::apply or tag:bloom::analyze or tag:bloom::evaluate) prop:ivl>180
```

See *Keeping Upper-Level Cards Honest* above.

---

## When to Write Each Level

Bloom's levels map to **when** in the study process each kind of card can be written well.

| Study Phase                              | Bloom's Levels    | Notes                                                            |
|------------------------------------------|-------------------|------------------------------------------------------------------|
| First reading (week 1)                   | 1–2               | Definitions, facts, mechanisms — the factual and conceptual base |
| Second pass / consolidation (weeks 2–3)  | 2–4               | Add why cards; write first scenario, comparison, and debug cards |
| After finishing the source               | 3–4               | Comparison and analysis cards that cut across chapters           |
| After applying the knowledge in practice | 4–5               | Evaluation cards grounded in real decisions made or observed     |
| Cram (exam or interview)                 | Depends on format | Drill rather than write; see below                               |

Do not force Level 5 cards during first reading. Evaluation-level judgment emerges from experience with the material —
premature evaluation cards are often shallow or wrong.

Which levels to drill in a cram depends on the exam or interview format: Levels 1–3 for recall-heavy and hands-on exams,
every level for scenario exams and interviews. The rules and the reasons are in [`ANKI_CRAMMING.md` › Bloom's Levels
During a Cram](ANKI_CRAMMING.md#blooms-levels-during-a-cram).

---

## Bloom's and the Leech Diagnosis

When a card becomes a leech, Bloom's level is one of the first diagnostic questions. Each row names the `meta::` tag
that records the diagnosis, or `—` when the fix is new cards rather than a change to this one (see [`ANKI_SYSTEM.md` ›
Leech Protocol](ANKI_SYSTEM.md#leech-protocol)):

| Leech Pattern                                        | Bloom's Diagnosis                                      | Tag                 | Fix                                                                       |
|------------------------------------------------------|--------------------------------------------------------|---------------------|---------------------------------------------------------------------------|
| Can't recall the answer despite seeing it many times | Missing foundation — underlying concept never encoded  | —                   | Write the Level 1–2 cards for the underlying concept first                |
| Can recall the answer but it feels arbitrary         | Missing Level 2 — understanding *why* the fact is true | —                   | Write a why card that explains the mechanism behind the fact              |
| Answer is too long to recall reliably                | Card is spanning multiple Bloom's levels at once       | `meta::needs-split` | Split: one card per level                                                 |
| Gets it right in isolation but wrong in context      | Missing Level 3 — Apply cards not present              | —                   | Add a scenario-based card                                                 |
| Card feels meaningless without real experience       | Premature Level 5 card                                 | —                   | Suspend until you have practical experience; write a Level 2 card instead |

Revisit suspended evaluation cards once you have the experience:

```
is:suspended tag:bloom::evaluate -tag:meta::delete-candidate
```

---

## Bloom's Coverage Audit Checklist

Run this during quarterly reviews for each major `topic::` domain:

```
□ Count cards per Bloom's level for this topic
  (/bim-coverage <topic>, or the search presets: tag:topic::X tag:bloom::Y)
  Compare against the levels your goal calls for (see Which Levels Matter)

□ Does every tag with 5+ cards have an Understand card and a card at Apply or above?
  If not → write the missing one first (see The Minimum per Tag)

□ Are Level 1–2 cards present for all core concepts?
  If not → write definition and why cards

□ Are Level 3 Apply cards present for the core sub-topics?
  If not → write 2–3 scenario-based cards for each

□ Are Level 4 Analyze cards present?
  If not → add distinguish and diagnose cards

□ Are Level 5 Evaluate cards appropriate?
  Only add if you have real experience with this material
  Do not force evaluation cards from reading alone

□ Are any cards tagged at a level they don't genuinely require?
  Review upper-level cards critically — downgrade if the question
  is actually just recall dressed as evaluation

□ Do upper-level cards still have short, atomic answers?
  A paragraph-long answer means the card must be split

□ Have mature scenario cards decayed into recognition?
  Rewrite the story on upper-level cards with prop:ivl>180

□ Are there leeches concentrated at one Bloom's level?
  Concentration at Level 1 → missing Level 2 foundation
  Concentration at Level 3+ → card may be premature or too complex
```

