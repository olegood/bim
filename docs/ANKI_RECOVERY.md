# ANKI_RECOVERY.md

> Restoring abandoned decks — triage, four recovery modes, and prevention. Written for FSRS, which is on in every preset
> of this collection.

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

STEP 4 — After recovery
  ├─ New cards at half rate for 1 week, then normal
  ├─ Run Optimize after 2–4 weeks of consistent reviews
  └─ Post-mortem: what caused the abandonment?
```
