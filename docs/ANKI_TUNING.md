# ANKI_TUNING.md

> Deck option settings for the FSRS scheduler, and the evidence behind them. FSRS is on in every preset of this
> collection. While it is, Anki ignores the SM-2 options (starting ease, minimum ease, easy bonus, interval modifier,
> new interval after a lapse), so this document doesn't cover them.

---

## Guiding Principle

**Minimize total lifetime reviews while keeping retention high at the moment you need it.**

Every setting trades review load against retention. There is no universally optimal configuration, but there are
principled defaults, clear diagnostic signals, and a reliable tuning process.

---

## Why These Settings Work

Four findings from memory research carry everything below. All four are among the most replicated results in
psychology.

| Finding                                              | What it says                                                    | What it justifies                                            |
|------------------------------------------------------|-----------------------------------------------------------------|--------------------------------------------------------------|
| Spacing effect (Ebbinghaus 1885; Cepeda et al. 2006) | Reviews spread out over time beat the same reviews massed       | Spaced repetition itself; a sustainable new-card rate        |
| Testing effect (Roediger & Karpicke 2006, 2008)      | Retrieving an answer strengthens memory more than re-reading    | Active recall before flipping; honest grading                |
| Desirable difficulties (Bjork & Bjork)               | Retrieval that is effortful but succeeds builds the most memory | A retention target in the 0.90s, not 0.99; rarely using Easy |
| Savings in relearning (Ebbinghaus; Nelson 1985)      | Forgotten material is relearned much faster than it was learned | A lapse isn't a reset; abandoned decks are recoverable       |

**FSRS** (Free Spaced Repetition Scheduler) models each card's difficulty, stability, and retrievability (the current
probability of recall), and fits its parameters to your own review history. It schedules a review when the predicted
retrievability falls to your desired retention. On the open-spaced-repetition benchmark (hundreds of millions of
reviews) it predicts recall better than SM-2 for nearly every user, and reaches the same retention with roughly 20–30%
fewer reviews. That figure comes from simulation, not a controlled trial with students.

**Where the evidence is thin.** The retention target and spacing rest on solid memory science. The exact learning-step
timing, the maximum interval cap, and the leech threshold are practical conventions: tune them to your own data.

---

## Settings

### Desired Retention

The one setting to tune with intent: the probability of recalling a card when it comes due.

**This collection: 0.95.** The cards are professional knowledge you rely on day to day, so recall matters more than
review time.

Forgetting is roughly exponential, so the last few percent of retention cost disproportionately many reviews. Moving
from 0.85 to 0.90 adds a modest load; 0.95 costs noticeably more than 0.90, and moving from 0.95 to 0.97 can nearly
double the load again for a 2% gain.

| Context                     | Desired retention | Why                                                               |
|-----------------------------|-------------------|-------------------------------------------------------------------|
| Pure curiosity / low stakes | 0.85–0.88         | Accept more forgetting; you'll re-encounter key ideas in the wild |
| Balanced general use        | 0.90              | The efficiency sweet spot for most people                         |
| Exam / professional core    | 0.92–0.95         | You need reliability on a known date, or every working day        |
| This collection             | **0.95**          | Load-bearing professional knowledge; recall over review time      |

Don't go above 0.95 for everyday reviews. Past that point the review load is the most common cause of the abandonment
spiral in [`ANKI_RECOVERY.md`](ANKI_RECOVERY.md). Watch the daily review count: if it becomes unsustainable, lower new
cards/day first, then retention. A cram raises it to 0.97 only for the cram window
([`ANKI_CRAMMING.md`](ANKI_CRAMMING.md)).

### Optimize

`Deck Options → FSRS → Optimize` fits the parameters to your review history.

- Run it once you have about 1,000 reviews: a fit on a few hundred is weak. After that, check monthly whether it
  pays (part of the [`ANKI_SYSTEM.md` › Refactoring Schedule](ANKI_SYSTEM.md#refactoring-schedule)).
- After a long break, optimize only once you have reviewed consistently again for 2–4 weeks
  ([`ANKI_RECOVERY.md`](ANKI_RECOVERY.md)).
- `/bim-fsrs optimize` runs the optimizer as a dry run on a copy of the collection and says whether the new parameters
  fit your answers better, so you click Optimize only when it pays. It also shows what another desired retention
  would cost in reviews a day, from Anki's simulator.
- Save the parameters in Anki itself. Saving there also recomputes every card's memory state under the new
  parameters; the AnkiMCP add-on's tools don't ([`ANKI_MCP.md` › The FSRS tools](ANKI_MCP.md#the-fsrs-tools)).

### New Cards Per Day

The most consequential setting. New cards create a compounding review debt that arrives 1–3 weeks later.

**This collection: 30/day.** Steady, serious study of professional knowledge, with the review time to carry it.

For a new deck, build up to a rate rather than starting at it:

- Start at 10/day and measure your daily review count after two full weeks.
- If reviews feel manageable, increase by 5/day and reassess.
- Never increase new cards while carrying a review backlog: clear the backlog first.
- Ceiling: `max new cards = (available minutes per day × 0.4) / 0.5`, assuming about 30 seconds per review and 40% of
  the session for new cards. 30/day needs about 40 minutes a day.

| Situation                     | Suggested rate |
|-------------------------------|----------------|
| Casual long-term learning     | 5–10/day       |
| Steady serious study          | 20–30/day      |
| This collection               | **30/day**     |
| Exam sprint (temporary)       | 50–100/day     |
| Maintenance / no new material | 0/day          |

**Warning signs you're adding too many:** the daily review count grows week over week, you rush through reviews, or
retention feels low even on recently learned cards.

### Maximum Reviews Per Day

**Set it high enough that it never binds. This collection: 999. Never cap reviews.**

Capping reviews doesn't reduce your workload, it defers it. Cards pile up and return in worse condition. If the review
load feels unmanageable, reduce new cards instead. The one exception is a temporary cap while recovering from a long
break ([`ANKI_RECOVERY.md`](ANKI_RECOVERY.md)). Remove it once the backlog is cleared.

### Learning Steps

**Recommended: `1m 10m`.**

Keep every learning step within the same day. FSRS sets the first real interval itself, and does it better than a fixed
step. A step of a day or longer overrides that judgment and can even make the Hard interval longer than the Good one.
(The `1m 10m 1d` often recommended for SM-2 doesn't fit FSRS.)

### Relearning Steps

**Recommended: `10m`.**

One same-day step confirms the re-exposure registered. FSRS then schedules the next review from the card's lowered
stability. As with learning steps, avoid steps of a day or longer.

### Maximum Interval

**Default: 36500 days. Recommended: 180–365 days.**

A cap makes sure even your strongest cards are checked at least once or twice a year. It's a convention, not memory
science: FSRS on its own would space them further, so a tighter cap costs some reviews.

| Context                        | Maximum interval                                                     |
|--------------------------------|----------------------------------------------------------------------|
| Exam preparation               | Days until the exam − 1 (see [`ANKI_CRAMMING.md`](ANKI_CRAMMING.md)) |
| Ongoing professional knowledge | 180 days                                                             |
| Long-term general retention    | 365 days                                                             |

### Leech Threshold

The number of lapses before Anki marks a card as a leech.

**Default: 8 lapses. Recommended: 4–5 lapses.**

By the time a card has lapsed 8 times it has already wasted many reviews. Catching leeches at 4–5 lapses forces earlier
intervention.

### Leech Action

**Recommended: Tag Only.**

Anki then adds its own `leech` tag and keeps the card in review, which gives you a visible queue to fix
([`ANKI_SYSTEM.md` › Leech Protocol](ANKI_SYSTEM.md#leech-protocol)). Suspending hides the problem.

---

## Diagnostic Signals

Use these signals to guide tuning, rather than setting the options once and forgetting them. `Stats → True Retention`
shows how often you actually recalled cards. `/bim-fsrs check` reads the signals from your reviews, and gives true
retention with the interval the sample supports, so a small month isn't read as a gap.

| Signal                                    | Diagnosis                                           | Fix                                              |
|-------------------------------------------|-----------------------------------------------------|--------------------------------------------------|
| Daily reviews keep growing                | Too many new cards                                  | Reduce new cards/day                             |
| True retention far from desired retention | Stale parameters, or dishonest grading              | Run Optimize; grade honestly                     |
| Many early lapses on new cards            | Cards too complex, or learned without understanding | Split the cards; check for missing prerequisites |
| Leeches accumulating fast                 | Cards poorly written, or learning gaps              | Leech Protocol; write the foundation cards first |
| Queue cleared but feels exhausting        | New cards/day still too high for your pace          | Reduce new cards/day                             |

---

## Tuning Process

### New Deck Setup

1. Apply the settings in the summary table below, except new cards/day.
2. Add new cards conservatively (10/day).
3. After 2 weeks, check the daily review count and true retention.
4. Adjust new cards/day by 5 based on the load, up to the recommended rate.
5. Optimize once you have enough reviews, then monthly.

### Recovering a Neglected Deck

Don't apply the new-deck settings to a deck you abandoned. Triage it first and pick one of four recovery modes:
[`ANKI_RECOVERY.md`](ANKI_RECOVERY.md).

### Periodic Review

The monthly parameter check (true retention, leech trend, maximum interval) is part of [`ANKI_SYSTEM.md` ›
Refactoring Schedule](ANKI_SYSTEM.md#refactoring-schedule). Adjust the settings above when it shows a problem, using
*Diagnostic Signals*.

---

## Summary Table

| Parameter           | Default  | Recommended | Priority    |
|---------------------|----------|-------------|-------------|
| Desired retention   | 0.90     | 0.95        | 🔴 Critical |
| New cards/day       | 20       | 30          | 🔴 Critical |
| Maximum reviews/day | 200      | 999         | 🔴 Critical |
| Learning steps      | `1m 10m` | `1m 10m`    | 🟡 High     |
| Relearning steps    | `10m`    | `10m`       | 🟡 High     |
| Leech threshold     | 8        | 4–5         | 🟡 High     |
| Leech action        | —        | Tag Only    | 🟡 High     |
| Maximum interval    | 36500d   | 180–365d    | 🟢 Optional |
| Optimize            | —        | Monthly     | 🟡 High     |

---

## References

- Ebbinghaus, H. (1885). *Über das Gedächtnis.* The forgetting curve and savings in relearning.
- Cepeda, N. J., Pashler, H., Vul, E., Wixted, J. T., & Rohrer, D. (2006). Distributed practice in verbal recall tasks.
  *Psychological Bulletin, 132(3)*, 354–380.
- Roediger, H. L., & Karpicke, J. D. (2006). Test-enhanced learning. *Psychological Science, 17(3)*, 249–255.
- Karpicke, J. D., & Roediger, H. L. (2008). The critical importance of retrieval for learning. *Science, 319*, 966–968.
- Nelson, T. O. (1985). Savings and forgetting from long-term memory. *Journal of Verbal Learning and Verbal Behavior.*
- Bjork, R. A., & Bjork, E. L. *New Theory of Disuse*; "desirable difficulties" (1992 onward).
- Ye, J. et al. Free Spaced Repetition Scheduler (FSRS) and the open-spaced-repetition benchmark.
