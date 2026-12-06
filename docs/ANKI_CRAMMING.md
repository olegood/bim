# ANKI_CRAMMING.md

> Recommendations and best practices for using Anki in high-intensity, time-constrained study contexts such as exams,
> interviews, and certifications.

---

## Core Principle

Cramming with Anki is fundamentally different from long-term learning with Anki. In normal use, you optimize for
*lifetime retention with minimal reviews*. In a cram, you optimize for *maximum retention at one specific future
moment*, accepting that much of it will fade afterward.

This means deliberately breaking several long-term best practices — knowingly and temporarily.

---

## The Cram Mindset

**Define your target date.** Everything flows from this. "The exam is in 14 days" is a completely different situation
from "the exam is in 3 days." Your strategy, card volume, and daily schedule all depend on the countdown.

**Accept the forgetting curve will reset.** Material crammed aggressively will decay faster than material learned
sustainably. This is fine. The goal is performance on a specific date, not permanent knowledge. (You can always re-learn
after the event — and re-learning is always faster than first learning.)

**Reviews are your primary activity.** During a cram, new cards are secondary. Your existing deck is the asset.
Reviewing known material to peak retention at the right moment is the job.

---

## Phase 1: Before the Cram (Setup)

Do this as far in advance as possible — ideally weeks before the cram window begins.

### Build the Deck First

- Identify exactly what is in scope for the exam or interview
- Create or import cards for every testable topic
- Tag every card from the taxonomies in `topic/` (`bim-write` does this): `topic::k8s::workloads::pod`,
  `topic::sql::indexes`, etc.
- Fix or finish flagged cards (`meta::not-sure`, `meta::needs-*`) before the cram begins
- **A cram is not the time to be building cards.** Every hour spent making cards during a cram is an hour not spent
  reviewing them

### Scope Ruthlessly

Not all cards are equal for this goal. Before the cram, sort the material by priority **for this goal**:

- **Tier 1 — Must know:** High-frequency, high-weight topics. These get reviewed first every session.
- **Tier 2 — Should know:** Likely to appear; medium weight. Review after Tier 1 is solid.
- **Out — Nice to know:** Edge cases, low-frequency topics. Only if time permits.

The tiers belong to the goal, not to the cards: the same card is tier 1 for one exam and out of scope for another, so
cards carry no tier tag. `/bim-cram <topic and/or goal>` works out the tiers from the `topic::` knowledge maps (and,
for an exam, its official guide), shows them for you to adjust, and turns them into search terms. Below, "tier 1 cards"
means the cards that the goal's tier 1 search matches.

### Create a Filtered Deck for the Cram

Use Anki's **filtered deck** feature to isolate cram material. `bim-cram` builds one with two search terms, tier 1
first:

```
Term 1: (tag:topic::<tier 1 tag> or tag:topic::<tier 1 tag> or …) -is:new
Term 2: (tag:topic::<tier 2 tag> or …) -is:new
```

This keeps your main deck untouched while giving you a focused cram workspace. You can rebuild the filtered deck daily
to pull in the same goal's cards again.

For a drill too big for one session, ask `bim-cram` for batches (`in 3 batches`, `100 per batch`): it builds one deck
per batch, even in size and with no card in two of them. Drill one a day and delete each when it is done; a batch deck
is never rebuilt.

---

## Phase 2: Deck Configuration for Cramming

These settings deliberately override your long-term configuration for the cram window. A filtered deck schedules its
cards with their home deck's options, so the overrides go on the preset of `default`, where the cards live. That preset
(`Default`) is shared with other decks, so don't edit it in place: clone it as a cram preset, switch the `default` deck
to the clone, and switch back after the exam (Phase 5). The overrides shape the normal due reviews you keep doing during
the cram. The `bim-cram` drill deck doesn't reschedule, so its drills don't use them.

### New Cards Per Day

**50–100/day if more than 7 days out. 20–30/day from 7 to 5 days out. 0/day once fewer than 5 days remain.**

"New" here means learning cards you built before the cram, not writing new ones. With more than a week remaining, you
can still absorb new material. Taper in the last week, then stop learning new cards entirely. Unreviewed new cards
sitting in the queue on exam day are pure noise — you haven't had time to consolidate them and they crowd out review
of material you actually know.

### Learning Steps

**`10m 1h`** — a second same-day look at each new card before FSRS takes over.

The long-term `1m 10m` lets a card graduate within minutes. In a cram, the extra hour-later check catches new cards that
didn't stick while there is still time to fix them, and it stays within the same day, as FSRS needs.

### Maximum Interval

**Cap at 7–14 days** during a cram.

You do not want any card scheduled beyond the exam date. A card that was going to appear in 60 days is useless if the
exam is in 10. Capping the maximum interval forces everything to stay within the review window.

A good rule: **set maximum interval to (days until exam) - 1**.

### Desired Retention

**Raise it to 0.97** for the cram window, to pull every review earlier.

You are trading review efficiency for retention density: reviewing more often to keep retention high going into the
target date. This is the correct trade-off during a cram, and the wrong one afterwards
([`ANKI_TUNING.md` › Desired Retention](ANKI_TUNING.md#desired-retention)).

### Relearning Steps

**`5m 20m`** — faster relearning cycle.

You want lapsed cards back in front of you quickly. Shorter steps mean you re-encounter them within the same session
rather than waiting until tomorrow.

---

## Phase 3: The Daily Cram Routine

### Session Structure

Structure each day in two blocks, not one long session:

**Morning block (primary):**

- Review all due cards — prioritize tier 1 cards first
- Do not add new cards until all due reviews are cleared
- Aim for full accuracy; do not rush

**Evening block (reinforcement):**

- Use a filtered deck to re-drill any cards you failed in the morning
- Add new cards only if morning reviews are fully cleared and you have capacity
- 20–30 minutes maximum — fatigue degrades retention

**Why two blocks?** Spaced repetition within a single day (morning → evening) adds a meaningful additional consolidation
cycle. Even a short evening session meaningfully improves next-day retention on material you struggled with.

### The 80/20 Review Rule

Spend 80% of your review time on material you *almost* know — cards you are getting right 50–80% of the time. These are
your highest-yield cards.

- Cards you always get right → review briefly and move on
- Cards you always fail → tag `meta::needs-review`, check for missing prerequisites, simplify or split; don't waste time
  grinding on cards that aren't consolidating
- Cards in the middle → drill these

### Active Recall Over Passive Re-reading

This seems obvious but breaks down under exam stress: **always cover the answer before revealing it.** Never flip a card
without having attempted to recall the answer first, even if you're pretty sure you know it. Passive reading of the
answer without the recall attempt gives almost no retention benefit.

---

## Phase 4: The Final 48 Hours

### 2 Days Before

- New cards stay at 0 (since 4 days out) — no new material from this point
- Run a full review of all tier 1 cards regardless of due date, in the no-reschedule `bim-cram` deck
  (`/bim-cram <goal> tier1`): "Review ahead" in custom study would reschedule them
- Identify any remaining weak cards; do a focused drill session on these
- Get 8 hours of sleep — this is not optional; sleep is when memory consolidates

### 1 Day Before

- Light review only — 30–45 minutes maximum
- Focus exclusively on tier 1 cards you are still uncertain about
- Do not attempt to cram new material; it will not consolidate in time and will increase anxiety
- No late nights — sleep quality the night before is one of the highest-leverage performance variables

### Day Of

- A brief 15–20 minute review of key tier 1 highlights in the morning is fine
- Do not review within 1–2 hours of the exam — you want recall, not the cognitive noise of recent study
- Trust the preparation

---

## Phase 5: After the Exam

### Immediate (Within 1 Week)

- Switch the `default` deck back to its normal preset: maximum interval, desired retention, and steps return to normal
- Delete the filtered cram deck

### Within 1 Month

- Review which cards you failed during the cram — these are genuine knowledge gaps, not just cram failures
- Tag persistent weak areas with `meta::needs-review` for deliberate follow-up
- Cards made for the cram already live in `default` under long-term settings: delete the ones not worth retaining

### The Re-learning Dividend

Material you crammed will fade, but it re-learns much faster than it was first learned (savings in relearning,
[`ANKI_TUNING.md` › Why These Settings Work](ANKI_TUNING.md#why-these-settings-work)). Don't be discouraged when
retention drops after the exam.

---

## Interview-Specific Adaptations

Job interview preparation has different characteristics from exam preparation: the material is often less defined,
recall must be fluent (not just correct), and you may be building the deck from scratch.

### Card Design for Interviews

Interview cards follow the same card rules as every other card ([`ANKI_SYSTEM.md` › Card Design
Rules](ANKI_SYSTEM.md#card-design-rules)): one fact, one correct answer, a short back. Interviews test explanation, but
the explanation is practiced out loud, not stored on the card.

- **Ask why, when, and what separates.** "Why does X beat Y under high write load?" or "What one property separates X
  from Y?" makes an interview-grade card with a short answer. An open "Explain X" front has no single answer; split it
  into the facts the explanation rests on.
- **Behavioral stories and your own CV need a taxonomy first.** No file in `topic/` covers them, so `bim-write`
  can't tag such cards. Create one with `/bim-topic` before writing them, or practice the stories out loud instead.

### Fluency Over Accuracy

For technical interviews especially, the goal is not just recall but *fluent, structured explanation*. Say your answer
out loud before you flip the card; silent recall is not the same as spoken explanation. After a correct answer, expand
it into a coherent paragraph out loud, and time yourself if needed. Rough accuracy is not enough — you need to be able
to explain clearly under social pressure.

### The Day-Before Interview Protocol

Unlike exams, a brief structured review the morning of the interview is beneficial — interviews reward active recent
recall more than exams do. Do a 20-minute pass through your tier 1 cards in the morning, focusing especially on
anything you stumbled on recently.

---

## Common Cramming Mistakes

| Mistake                                           | Why It Fails                                            | Fix                                                   |
|---------------------------------------------------|---------------------------------------------------------|-------------------------------------------------------|
| Adding new cards right up to exam day             | Unreviewed cards add noise, not knowledge               | Stop new cards once fewer than 5 days remain          |
| Capping daily reviews to "not overwhelm yourself" | Deferred reviews return in worse condition              | Never cap reviews; reduce new cards instead           |
| Reviewing passively without attempting recall     | No retrieval = minimal memory benefit                   | Always attempt recall before flipping                 |
| Grinding cards you always fail                    | Time-negative: failing cards resist drilling            | Split, simplify, or temporarily suspend; fix the card |
| One long session instead of two shorter ones      | Fatigue degrades encoding in the second half            | Split into morning and evening blocks                 |
| Sacrificing sleep for one more hour of reviews    | Sleep is when consolidation happens                     | Hard stop; sleep is part of the study plan            |
| No tier prioritization                            | Running out of time with low-priority material reviewed | Set the goal's tiers with `bim-cram` before the cram  |
| Rebuilding or redesigning cards during the cram   | Costs review time; creates incomplete cards             | Card building ends before the cram window opens       |

---

## Cram Timeline Templates

The cards are built before day 1 (see [Build the Deck First](#build-the-deck-first)): "new cards" below means
learning cards that already exist. The tier 1 drill is the no-reschedule `bim-cram` deck (`/bim-cram <goal> tier1`),
not Review Ahead, which would reschedule the cards.

### 14-Day Cram

| Days         | Focus                                                                        |
|--------------|------------------------------------------------------------------------------|
| 14–8         | Set tiers; set cram config; 50–100 new cards/day; full daily reviews         |
| 7–5          | 20–30 new cards/day; full daily reviews; two-block sessions                  |
| 4–2          | 0 new cards; full reviews + targeted weak-card drills; tier 1 drill on day 2 |
| 1            | Light review only (30 min); sleep early                                      |
| 0 (exam day) | 15-min morning highlights; stop 1–2 hrs before exam                          |

### 7-Day Cram

| Days | Focus                                                         |
|------|---------------------------------------------------------------|
| 7–5  | Set tiers; set cram config; 20–30 new cards/day; full reviews |
| 4–3  | 0 new cards; full reviews; two-block sessions                 |
| 2    | 0 new cards; full reviews; tier 1 drill                       |
| 1    | Light review only; sleep                                      |
| 0    | 15-min morning highlights                                     |

### 3-Day Cram

| Days | Focus                                                                                    |
|------|------------------------------------------------------------------------------------------|
| 3    | Set tiers; set cram config; 0 new cards; full reviews                                    |
| 2    | 0 new cards; two full review blocks; brutal prioritization — tier 1 drill only if behind |
| 1    | 30-min light review; sleep                                                               |
| 0    | 15-min morning highlights                                                                |

---

## Bloom's Levels During a Cram

Which levels to cram depends on what the exam or interview tests.

For a **recall-heavy exam** (definitions, names, flags) or a **hands-on exam** (CKAD, CKA, RHCSA), focus on
`bloom::remember`, `bloom::understand`, and `bloom::apply` cards. An Apply card is a single command or value in a given
situation, such as `k get pods -n kmp` to list the pods in a namespace. It answers as fast as a recall card, and hands-on
exam tasks test exactly that. Type or say the full command before you flip the card. Analyze and Evaluate cards are slower,
more cognitively demanding, and add little to these exams. With `<tier 1 search>` standing for the goal's tier 1
search term from `bim-cram`:

```
<tier 1 search> (tag:bloom::remember or tag:bloom::understand or tag:bloom::apply)
```

For a **scenario-based exam** or **interview prep** (system design, architecture), the upper levels are exactly what
gets tested. Keep every tier 1 card, at all levels:

```
<tier 1 search>
```

Do not suspend or skip the cards you leave out permanently — simply deprioritize them during the cram window. After the
exam, restore normal review order.

For the full Bloom's integration, see [`ANKI_BLOOMS.md` › When to Write Each
Level](ANKI_BLOOMS.md#when-to-write-each-level).

---

## Cram Configuration Summary

| Parameter           | Long-Term | Cram                                                      |
|---------------------|-----------|-----------------------------------------------------------|
| New cards/day       | 30        | 50–100 early; 20–30 at 7–5 days out; 0 in the last 4 days |
| Maximum reviews/day | 999       | 999                                                       |
| Learning steps      | `1m 10m`  | `10m 1h`                                                  |
| Relearning steps    | `10m`     | `5m 20m`                                                  |
| Desired retention   | 0.95      | 0.97                                                      |
| Maximum interval    | 180–365d  | Days until exam − 1                                       |
| Leech action        | Tag Only  | Tag Only                                                  |
