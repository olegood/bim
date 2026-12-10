# ANKI_RECOVERY.md

> Restoring abandoned decks — triage, four recovery modes, bringing a topic back in daily batches, and prevention.
> Written for FSRS, which is on in every preset of this collection.

---

## The Core Insight

Abandonment is not binary. A deck untouched for three weeks after an exam is a different problem from one abandoned
eighteen months ago after a job change. The right strategy depends on two things:

- **Elapsed time** since the last consistent review session
- **How much is still known**, which you measure in triage rather than guess

The mountain of overdue cards is not the real problem: FSRS already orders and reschedules them. The real problems are
cards that were never well learned, now posing as memory failures, and a review load that discourages you from coming
back. Both are solvable, but only after triage.

---

## Phase 0: Triage Before You Touch Anything

Do not start reviewing. Triage takes 20 minutes and determines everything that follows.

### Step 1: Measure the Backlog

Note these numbers as your baseline (`Stats`, and the browser's card count):

```
is:due                      # total due
is:due prop:due<-30         # overdue by more than a month (try -90, -365 for the range)
is:due prop:r<0.5           # FSRS's estimate: more likely forgotten than not
is:due prop:ivl>=21         # were mature when you stopped
tag:leech                   # were already failing before you stopped
```

### Step 2: Sample 20 Cards

Make a filtered deck of 20 random overdue cards (`is:due prop:due<-1`), with rescheduling off, and answer them
honestly. Don't learn from this session — just observe what fraction you still know immediately, what fraction feel
completely gone, and what fraction feel like they were always poorly written.

If 15 of 20 are still solid, the backlog is mostly a scheduling problem. If 15 of 20 are blank, you have a genuine
re-learning problem.

---

## The Recovery Matrix

|                                       | Short gap (2–8 weeks) | Medium gap (2–6 months) | Long gap (6 months–2+ years) |
|---------------------------------------|-----------------------|-------------------------|------------------------------|
| **High retention** (>70% still known) | Clear-and-Continue    | Selective Reset         | Selective Reset              |
| **Medium retention** (40–70% known)   | Clear-and-Continue    | Selective Reset         | Rebuild-from-Cram            |
| **Low retention** (<40% known)        | Selective Reset       | Rebuild-from-Cram       | Full Reset                   |

If you are unsure which cell you are in, pick the more aggressive one — most people underestimate how much they've
forgotten.

---

## The Four Recovery Modes

### Mode 1: Clear-and-Continue

**When:** short gap with retention above 40%. The problem is the backlog size, not decay.

1. Set new cards to 0.
2. Cap daily reviews temporarily at `max(50, backlog / 14)` — enough to clear the backlog in two weeks.
3. Review every day without exception.
4. When the backlog drops below 100, remove the cap: back to the usual value ([`ANKI_TUNING.md` › Maximum Reviews
   Per Day](ANKI_TUNING.md#maximum-reviews-per-day)).
5. When it reaches 0, re-enable new cards at half your usual rate for one week, then return to normal.

Don't suspend or delete cards in this mode. **Duration:** 1–3 weeks.

### Mode 2: Selective Reset

**When:** medium gap with retention above 40%, a short gap with retention below 40%, or a long gap with retention
above 70%.

Not every overdue card deserves recovery. Cards that were failing before you stopped will fail again and cost more
frustration than they return. Suspend them first, then clear the rest as in Mode 1:

```
# 1. Pre-existing leeches
is:due tag:leech
→ Suspend. Fix them later with the Leech Protocol.

# 2. Cards that never consolidated: still in learning steps, with lapses
is:due is:learn prop:lapses>=3
→ Suspend.
```

Then check the revised backlog and follow Mode 1 with a cap of `max(50, revised_backlog / 14)`.
**Duration:** 2–5 weeks.

### Mode 3: Rebuild-from-Cram

**When:** medium gap with retention below 40%, or a long gap with retention between 40% and 70%.

Accept that most of the material has been forgotten. Instead of clearing the backlog card by card, re-learn what
matters **now** from the top down, and defer the rest.

**Set the tiers first.** Cards carry no priority tag, and after a long gap your priorities have probably moved anyway.
Run `/bim-cram <topics> core of the topic` (or name your current work or goal instead) and stop at its plan: it shows
the tier 1 and tier 2 tags and their search terms. Below, `<tier 1 search>` and `<tier 2 search>` stand for those
search terms without the `-is:new` part, and "out" means everything else. Cancel the deck if you only need the
searches.

**Week 0 — defer everything outside tier 1:**

```
is:due -(<tier 1 search>) -tag:anchor
→ Suspend. You are deferring, not deleting. `anchor` cards stay active.

is:due (<tier 1 search>) tag:leech
→ Suspend. Too broken to recover efficiently.
```

**Weeks 1–2 — re-learn tier 1.** Review the remaining due queue daily, 20–30 minutes. Grade honestly: FSRS rebuilds
the intervals from your answers.

**Weeks 3–4 — reintroduce tier 2** once the tier 1 backlog is below 30 cards: unsuspend tier 2 in batches of 50
(`is:suspended (<tier 2 search>) -tag:meta::delete-candidate`; the last term leaves soft-deleted cards parked).
`/bim-revive <topic> <goal>` does the reintroduction for you, a day's batch at a time
([Bringing a Topic Back](#bringing-a-topic-back)).

**Week 5+ — decide on the rest.** For each remaining suspended area, ask whether it is still relevant to your work or
goals. Delete what has expired; unsuspend the rest in batches once tier 2 is stable, again leaving
`meta::delete-candidate` cards suspended.

**Duration:** 4–8 weeks to restore tiers 1 and 2; the rest may take several months.

### Mode 4: Full Reset

**When:** a long gap (6+ months) with retention below 40%, or any gap where the sample shows the material is
essentially gone.

Treat the collection as new. Re-learning is still faster than first learning, even though the scheduler starts from
zero. Clearing 2,000 two-year-old overdue cards is almost always slower than resetting 800 good ones.

1. **Audit first.** Cards that were mediocre two years ago are still mediocre. Delete duplicates
   (`Notes → Find Duplicates`), cards that were leeches, and topics no longer relevant; fix unclear cards. Aim to delete
   20–40% of the collection.
2. **Back up:** `File → Export → Anki Collection Package`. The reset can't be undone.
3. **Reset:** in the browser, select `-is:suspended` → `Cards → Reset` (Forget). The review history stays in the log for
   statistics.
4. **Sequence by tier.** Work out tier 1 with `bim-cram` (see Mode 3) and suspend everything else. Learn tier 1 at
   20–30 new cards a day; unsuspend tier 2 after four weeks of stable reviews, and the rest only after tier 1 is solid.

**Duration:** 3–6 months. A full reset is a deliberate restart, not a quick fix.

---

## Bringing a Topic Back

Deferred cards are suspended cards: the ones a mode above set aside, the ones a card review parked, or a whole
collection suspended on the day you stepped away. `/bim-revive <topic>` brings one topic's suspended cards back, a
batch a day, over as many sessions as it takes. It only unsuspends, and only the batch you approve. A card returns
as it was, with its interval and its memory state, and FSRS reschedules it from your next answer.

It keeps a record of the revival (`backup/revive-log/`) and a progress file (`reports/revive/<topic>.md`), so
`/bim-revive <topic>` on another day goes on where you stopped. The plan is read from Anki each time: a day you
skip costs nothing, and a topic that is already in study gets the answer "nothing to bring back".

### What Stays Suspended

| Card                                                 | Why                                              | Deal with it through             |
|------------------------------------------------------|--------------------------------------------------|----------------------------------|
| A deletion candidate (`meta::delete-candidate`)      | It is on its way out. Never unsuspended          | The browser: delete or keep      |
| A card that waits for a fix (any other `meta::` tag) | The fix resets the card anyway                   | `/bim-fix`, which can unsuspend  |
| A leech, or a card in learning with 3 or more lapses | It was failing before the break (Mode 2)         | `/bim-check`, the Leech Protocol |
| A note in an open `/bim-review` batch                | The review may rewrite it, which resets the card | `/bim-review <name>`             |
| A card in another deck than `default`                | The day's numbers are those of `default`         | `/bim-review deck:<name>`        |

Knowledge that went out of date while you were away is not revived either: retire it first with
`/bim-retire <topic>`.

### The Order

1. **Anchors first.** They are the cards you can't afford to lose
   ([`ANKI_SYSTEM.md` › anchor](ANKI_SYSTEM.md#anchor)).
2. **A goal's tiers, if you name a goal** ("for the CKAD exam by 2027-02-01", "core of the topic"). The tiers are
   worked out as `/bim-cram` works them out and kept in the revival's record only. Everything else in the topic
   comes after them: a revival leaves nothing out.
3. **In each of these, started cards before never-studied ones:**
   - cards that are **not yet due** come back at once;
   - **overdue** cards come back with the best remembered first;
   - **never-studied** cards (and cards a rewrite reset) follow in the order of the map in `topic/`, once the
     started cards of their stage are back.

### The Day's Amount

- **Overdue cards:** your usual day (the median of graded answers per study day over the last 30 days, at least
  10) less what is due now, and never more than 50 cards that cost a review. An overdue card counts as one answer
  plus its chance of being forgotten. With a full queue the room is 0: today's reviews come first.
- **Cards not yet due:** all of them at the front of the queue. They cost nothing today.
- **Never-studied cards:** what `bim-fix`'s daily budget leaves ([`ANKI_SYSTEM.md` › Changing
  Cards](ANKI_SYSTEM.md#changing-cards)): about a quarter of your usual reviews, none while reviews are overdue.
- **One batch a day.** You can ask for more on a given day; Claude says what it costs first.

A returned backlog raises tomorrow's "due now", so a batch you didn't answer makes the next one smaller. The skill
also says what the topic costs for good once it is back: its reviews a day on schedule, beside the ones you have.

### Why These Rules

| Rule                               | Why                                                                                                                                                                                                    | How solid                                                   |
|------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------|
| No reset                           | A right answer after a long gap is the one FSRS rewards most: the lower the recall at the review, the larger the gain in stability. Anki's manual: you "can just start back from where you left"       | FSRS's model, fitted on review data; savings in relearning  |
| Not-yet-due cards at once          | A suspended card keeps being forgotten: Anki works out recall from the time since the last answer, whatever the queue. Holding the card back only makes its review late                                | How Anki computes retrievability                            |
| Overdue: best remembered first     | Anki 24.11 added the *descending retrievability* order because "simulations have shown this is a better choice when you have a backlog": the least review time, with true retention kept at the target | Simulation of a standing backlog, not a trial with learners |
| Never-studied cards last, and few  | Anki's manual: "stop introducing new cards until you catch up with that backlog". New cards add reviews for weeks                                                                                      | A long-standing recommendation; no measured figure per card |
| The usual day as the limit         | A load you have already carried is one you will carry again; a load you avoid grows ([Coming Back](#coming-back))                                                                                      | Convention. No published data ties session length to recall |
| Leeches and broken cards held back | Cards that were failing before the break fail again and cost the most reviews (Mode 2)                                                                                                                 | Convention                                                  |

What the simulations don't say: with the best remembered first, the cards you remember least wait longest, and
other orders end with somewhat more cards remembered at the price of more review time. If a goal needs the weak
cards early, name the goal: its tiers come before the recall order.

The skill reads recall as Anki's `prop:r` search does. After each batch it compares your first answers on the
returned cards with what FSRS expected, which stands in for the 20-card sample of [Step 2](#step-2-sample-20-cards):
a suspended card can't enter a filtered deck, so the sample can't be taken on deferred cards.

---

## FSRS During Recovery

- **Let it collapse the intervals.** Long-gap cards have low retrievability, so FSRS schedules them often until their
  stability is rebuilt. That's correct; don't fight it.
- **Optimize after recovery, not before.** Run Optimize only after 2–4 weeks of consistent reviews. Optimizing on the
  gap produces poor parameters.
- **Optionally lower desired retention** to 0.90 while the backlog clears, to cut the review load, and return it to
  its usual value once the backlog is clear ([`ANKI_TUNING.md` › Desired
  Retention](ANKI_TUNING.md#desired-retention)). `/bim-fsrs optimize` shows what the change saves in reviews a day,
  and applies it when you approve.

---

## Coming Back

- **Don't look at the total.** Opening Anki to 800 overdue cards and closing it again is a normal reaction to an
  overwhelming number, and every avoidance makes the number bigger. Choose a mode, set the cap, and review exactly that
  many today.
- **Abandonment doesn't void the system.** A card that was mature before a six-month gap is not lost; its interval just
  needs rebuilding. The cards that fail tell you what needs attention now.
- **Time-box the first two weeks.** "Twenty minutes" beats "clear all due cards" while motivation is fragile. Keep Anki
  one tap away.

---

## Preventing Recurrence

After recovery, spend 30 minutes on what caused the abandonment:

| Cause                                                       | Intervention                                                 |
|-------------------------------------------------------------|--------------------------------------------------------------|
| Daily review load became unsustainable                      | Reduce new cards/day permanently; audit card quality         |
| Life event (travel, illness, exam, job change)              | Accept — one-time events are not design flaws                |
| Material became irrelevant                                  | Retire stale topic areas each quarter (`/bim-retire`)        |
| Card quality was bad — reviews felt punishing               | Run a full card quality audit; rewrite weak cards            |
| New cards added too aggressively during a productive period | Set a hard cap on new cards/day                              |

- **Keep sessions short.** If your average daily session takes more than 30 minutes, reduce new cards/day until it
  doesn't. A 10–15 minute session survives busy weeks; a 45-minute one doesn't.
- **Stop new cards before a known gap.** Set new cards/day to 0 two weeks before travel, a launch, or a new job.

---

## Monitoring Recovery

Check these weekly while you recover:

```
is:due prop:due<-7       # still critically overdue (should shrink daily)
is:review prop:ivl>=21   # mature cards re-established (should grow)
```

---

## Quick Reference

```
STEP 1 — Triage (before any reviewing)
  ├─ Browser searches            → backlog, overdue range, low retrievability, leeches
  └─ 20-card sample              → calibrate the retention estimate

STEP 2 — Choose a mode (the Recovery Matrix)
  ├─ Short gap                   → Mode 1: Clear-and-Continue (Mode 2 below 40% retention)
  ├─ Medium gap                  → Mode 2: Selective Reset (Mode 3 below 40% retention)
  └─ Long gap                    → Mode 2 above 70% retention, Mode 3 at 40–70%, Mode 4 below 40%

STEP 3 — Execute
  All modes: new cards = 0 and a temporary review cap until the backlog is clear
  Mode 2+:   suspend leeches and never-consolidated cards
  Mode 3+:   tier-based reintroduction (tier 1 → tier 2 → the rest)
  Mode 4:    audit → back up → reset → restart from tier 1

BRINGING IT BACK — /bim-revive <topic> [<goal> by <date>]
  ├─ Each day: anchors → not yet due → overdue (best remembered first) → never studied
  ├─ Amount: your usual day less what is due now; new cards within bim-fix's budget
  └─ Held: deletion candidates, cards that wait for a fix, leeches

STEP 4 — After recovery
  ├─ New cards at half rate for 1 week, then normal
  ├─ Run Optimize after 2–4 weeks of consistent reviews
  └─ Post-mortem: what caused the abandonment?
```

---

## References

- Anki 24.11 release notes: the *descending retrievability* review order and the simulations behind it.
  https://github.com/ankitects/anki/releases/tag/24.11
- open-spaced-repetition, *review-sort-order-comparison*: the simulations.
  https://github.com/open-spaced-repetition/review-sort-order-comparison
- Anki manual, *Studying › Falling Behind*: returning after a break, and stopping new cards during a backlog.
  https://docs.ankiweb.net/studying.html
- open-spaced-repetition, *The Algorithm*: the forgetting curve, and the stability gain of a review at low recall.
  https://github.com/open-spaced-repetition/awesome-fsrs/wiki/The-Algorithm
- The memory research behind spacing, testing, and savings in relearning:
  [`ANKI_TUNING.md` › References](ANKI_TUNING.md#references).
