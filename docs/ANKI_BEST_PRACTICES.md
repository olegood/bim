# ANKI_BEST_PRACTICES.md

> Habits, mental models, and principles for getting compounding returns from Anki as a long-term learning system.

---

## Core Premise

The other documents of this library (listed in [`README.md`](../README.md#documentation)) cover the mechanics of
Anki.

Most Anki failures are not technical. They are behavioral. This document covers the habits, mental models, and
principles that separate learners who get compounding returns from those who abandon the system after six months.

---

## 1. Consistency Over Intensity

### The Minimum Viable Session

Daily review is the single most important habit in spaced repetition. Missing one day is recoverable. Missing a week
causes a backlog that is psychologically discouraging and practically damaging — cards you once knew return in degraded
condition.

**The minimum viable session is 5 minutes.** On low-motivation days, do not skip — do the minimum. Clear the most
overdue cards and stop. A tiny honest session beats no session.

Attach reviews to an existing daily anchor — morning coffee, commute, lunch — so they require no willpower to initiate.

### Reviews Before Everything Optional

New cards are optional every day. Reviews are not. When time is short:

- Reviews first, always
- Skip new cards entirely if necessary
- Never sacrifice reviews to fit in more new cards

### Track Streaks Loosely

Anki's streak counter is motivating but brittle — one missed day resets it. The real metric is: **what percentage of the
last 30 days did you review?** 90%+ is excellent. 70%+ is functional. Below that, investigate why the habit is breaking
down.

---

## 2. Card Authorship as a Skill

### Quality Over Quantity

A well-written card reviewed 50 times over two years is worth more than 20 poorly written cards that become leeches and
get suspended. Card writing compounds — the better you get early, the less refactoring you do later.

After finishing any source (book, course, article), spend 15 minutes reviewing the cards you created. You will almost
always find cards that are too broad, vague, or poorly phrased when seen fresh. Fix them before they embed themselves as
leeches.

### Follow the Card Rules

How a single card is written (atomic, self-contained, a short answer, context on the front, precise minimum wording) is
defined once in [`ANKI_SYSTEM.md` › Card Design Rules](ANKI_SYSTEM.md#card-design-rules). The habit that matters here:
never create a card you can't currently answer. If you half-understand the material, leave it out and come back after
further reading.

---

## 3. Reading, Thinking, and Encoding

### The Sequence Is Non-Negotiable

**Read → Understand → Encode.** Never encode in parallel with reading. Never encode before understanding. For books,
[`ANKI_TECHNICAL_BOOK.md`](ANKI_TECHNICAL_BOOK.md) turns this into a stage-by-stage workflow.

Reading and card creation are separate sessions with a clear boundary between them. Reading requires absorption and
flow. Card creation requires critical evaluation and precision. They interfere with each other when combined.

### Use Writing to Test Understanding

Before creating a card on a concept, explain it in writing as if to a colleague. If your explanation is clear, you
understand it well enough to encode. If it is muddled or vague, you don't yet understand it — and the card will reflect
that.

### Elaborative Interrogation: Ask "Why" Before Writing Cards

For every major concept, ask:

- *Why is this true?*
- *Why is it designed this way and not another way?*
- *What would break if this were different?*
- *Where does this apply, and where does it not?*

The answers produce your best cards. "What" cards are easy to write but weak for retention. "Why" and "when" cards are
harder to write but produce deep, durable understanding — and live at Bloom's Level 2–4 rather than Level 1.

### Interleave Multiple Sources

Do not read one book on a topic and call it done. Deliberately use multiple sources — a book, official documentation, a
conference talk — on the same core concepts. Each source frames the concept differently, strengthening the associative
network and revealing gaps.

Cards from multiple sources under the same `topic::` tag are a sign of healthy, robust coverage.

---

## 4. Managing Cognitive Load

### The 30-Minute Session Limit

Review quality degrades sharply after 30–40 minutes of continuous reviewing. Beyond that point you are going through
motions rather than genuinely testing recall. Your "Good" presses become less reliable and your retention data becomes
noisier.

**Two 25-minute sessions separated by a break outperform one 50-minute session.** Structure your day accordingly.

### Fatigue and Honest Grading

The most damaging thing you can do in Anki is press "Good" on a card you only vaguely recalled. This tells the scheduler
the card is stronger than it is, the next interval is too long, and a future lapse is the result.

When fatigued: be more conservative. When in doubt, press "Hard" or "Again" rather than "Good". Stop the session rather
than grinding on autopilot. A shorter honest session beats a longer dishonest one.

### Separate Difficult Topics Across Sessions

Do not batch all your hardest cards into one session. Mix difficult and easier material within each session. Ending on
cards you answered confidently improves motivation and next-session engagement.

---

## 5. Deck Hygiene and Long-Term Maintenance

### The Refactoring Mindset

Your deck is a living system, not a static archive. Cards that were well-written a year ago may now be too basic,
outdated, superseded, or orphaned from their original context. Schedule deliberate refactoring time. A clean,
high-quality deck reviews faster and retains better than a bloated one.

### Delete Aggressively

Most Anki users are too reluctant to delete. Deletion is curation, not failure. Delete a card when:

- You have outgrown it (the knowledge is automatic and wastes review time)
- The knowledge is no longer relevant to your goals
- A better card on the same topic exists
- It is a leech that resists all rewriting attempts

A smaller, higher-quality deck is strictly better than a large, diluted one.

### Suspend Temporarily, Delete Permanently

Use suspension as trial deletion. Suspend a card you are uncertain about. If you don't miss it after 60–90 days and it
isn't an `anchor` card, delete it. If it turns out to matter, it will reassert itself through other cards that
reference it.

When Claude proposes a deletion, it never deletes: it suspends the card, flags it red, and tags it
`meta::delete-candidate::<reason>`, and you make the final call ([`ANKI_SYSTEM.md` › Deleting
Cards](ANKI_SYSTEM.md#deleting-cards)).

---

## 6. Grading Discipline

### What Each Button Actually Means

Most users press "Good" reflexively. Understanding what each button does changes how you grade:

| Button    | Meaning                                        | When to use                                            |
|-----------|------------------------------------------------|--------------------------------------------------------|
| **Again** | Complete failure; resets to learning           | Wrong, or nothing came within 5 seconds                |
| **Hard**  | Recalled with significant effort or hesitation | Right answer, started in time but slow or uncertain    |
| **Good**  | Recalled correctly with normal effort          | The default; use when recall was solid but not trivial |
| **Easy**  | Recalled immediately and effortlessly          | Genuinely automatic recall; use sparingly              |

### Press "Hard" More Than You Think

Most learners under-use "Hard." If you hesitated, second-guessed yourself, or had to reconstruct rather than recall the
answer, that is "Hard", not "Good". Accurate grading produces accurate scheduling.

### Never Press "Easy" Out of Impatience

"Easy" extends the interval aggressively. Pressing it because a card feels familiar after a short interval often leads
to a lapse when the card returns months later. Reserve "Easy" for cards where the answer appeared before you finished
reading the question.

### The 5-Second Rule

The 5 seconds separate Again from Hard. If nothing comes to mind within 5 seconds of reading the question, press
"Again", even if you work the answer out afterwards: a 30-second struggle that ends in the right answer is reasoning,
not recall. If the answer starts coming within 5 seconds but takes effort or hesitation to complete, press "Hard".

### Grading in a Chat Quiz

In `/bim-quiz` you type the answer and Claude grades it against the card's Back. It can tell right from wrong, so
it suggests "Again" or "Good". It can't see the 5 seconds: "Hard" and "Easy" depend on how the answer came, and that
stays your call in the dialog after each card. A rating is recorded only when you choose one
([`ANKI_SYSTEM.md` › A Quiz in the Chat](ANKI_SYSTEM.md#a-quiz-in-the-chat)).

---

## 7. Memory Techniques

Anki handles *when* to review. It does not handle *how* to make material memorable in the first place. These techniques
reduce leech formation by making material stick before it enters the review cycle.

### Elaborative Encoding

Actively connect new concepts to things you already know. Ask: *"What does this remind me of? Where have I seen this
pattern before? How does this differ from X, which it superficially resembles?"* These connections are the neural
scaffolding that makes retrieval fast and reliable.

### Concrete Examples as Memory Anchors

Abstract concepts without concrete examples are the primary source of leeches. Before creating a card on an abstract
concept, find or invent a concrete example — a real system that uses this approach, a bug this pattern prevents, a
scenario where this tradeoff matters. Put it on the front as the scenario, or on the back as a bracketed hint.

### The Memory Palace for Ordered Information

For ordered lists, sequences, or frameworks that must be recalled in order, a memory palace or vivid narrative sequence
is far more effective than flashcards alone. Build the spatial or narrative structure once; use a Q/A card to test
that you can still retrieve it.

### Mnemonics for Arbitrary Associations

For genuinely arbitrary associations (command flags, port numbers, keyboard shortcuts), a mnemonic is not cheating — it
is optimal. Put the mnemonic in brackets after the answer.

---

## 8. Learning Velocity and Progress Tracking

### Measure Retention, Not Card Count

Wrong metric: "I have 3,000 cards in my deck."  
Right metric: "My 30-day true retention is 94% and my daily review time is 25 minutes."

Card count is an output metric. Retention rate and review efficiency are outcome metrics. Check your Anki statistics
monthly:

- **True retention** (target: close to the desired retention, see [`ANKI_TUNING.md`](ANKI_TUNING.md#desired-retention))
- **Average daily reviews** (should feel sustainable)
- **Mature card count** (an interval of 21 days or more — proxy for consolidated knowledge)
- **Leech count** (should be low and stable, not growing)
- **Bloom's coverage** (audit quarterly — see [`ANKI_BLOOMS.md`](ANKI_BLOOMS.md))

### The Learning Rate Illusion

New cards feel like progress. Reviews feel like maintenance. This is backwards. Reviews are where learning actually
happens — each review strengthens the neural trace. New cards are raw material.

Do not judge productive days by new cards added. Judge them by whether reviews were completed with high retention.

### Expect the J-Curve

When starting a new deck aggressively, review load grows for 2–3 weeks before stabilizing. Many learners see this growth
and panic — either adding more new cards to "catch up" or capping reviews, both of which make things worse.

Understand the J-curve before it happens: early growth in review load is normal and temporary. It plateaus and becomes
manageable. Ride it out without changing settings in a panic.

---

## 9. The Long Game

### Compound Returns Require Time

Spaced repetition is a compounding system. The returns are not linear — they are exponential over multi-year timescales.
A card reviewed 30 times over 3 years requires a fraction of the total time that 30 individual study sessions on the
same material would require.

The system rewards patience and consistency over intensity and sprints. A learner who reviews 20 minutes every day for 3
years retains vastly more than someone who does 5-hour sessions periodically.

### Knowledge Networks, Not Silos

The most powerful long-term benefit of a well-maintained deck is not individual card retention — it is the emergent
network of connected knowledge that builds over years. When your `topic::sql` transaction cards connect to the
consensus cards in `topic::etcd`, which connect to the control plane in `topic::k8s`, you develop the cross-domain
intuition that is genuinely rare and hard to fake.

This only happens if you study multiple topics continuously rather than sequentially, and tag consistently so the
connections are searchable. Where a link between two topics is worth testing, make it its own card: an Analyze card on
what separates or connects them.

---

## 10. System Maintenance

### The Monthly Review

Once a month, spend 45–60 minutes on the system itself rather than on cards: `/bim-routine month` walks the
checklist in [`ANKI_SYSTEM.md` › Refactoring Schedule](ANKI_SYSTEM.md#refactoring-schedule) and writes the report.
When time is short, it names the steps to drop first, and each of them runs on its own another day.

### Keep the Library Updated

These documents are only valuable if they reflect your current practice. When you discover a new technique, find that a
recommendation doesn't work for your context, or change your workflow, update the relevant document, and check the
skills that apply it ([`README.md`](../README.md#documentation) names them).

Outdated documentation is worse than none — it creates false confidence and contradicts actual practice.

---

## Quick Reference: High-Leverage Habits

Ranked by impact-to-effort ratio:

| Habit                                        | Impact      | Effort              |
|----------------------------------------------|-------------|---------------------|
| Review every day without exception           | 🔴 Critical | Low — 5 min minimum |
| Separate reading and card creation sessions  | 🔴 Critical | Low                 |
| Tag both required namespaces at creation     | 🔴 Critical | Low                 |
| Delete cards aggressively                    | 🟡 High     | Low                 |
| Press "Hard" more; "Easy" rarely             | 🟡 High     | Low                 |
| Write "Why" cards, not just "What" cards     | 🟡 High     | Medium              |
| Add concrete examples to abstract cards      | 🟡 High     | Medium              |
| Monthly system review (stats + tags + flags) | 🟡 High     | Low                 |
| Audit Bloom's coverage per topic quarterly   | 🟡 High     | Low                 |
| Interleave multiple sources per topic        | 🟢 Medium   | Medium              |
