# ANKI_SYSTEM.md

> The conventions that the skills of bim share — tag namespaces, deck structure, card design, changing and deleting
> cards, the leech protocol, and the maintenance schedule. Every skill follows them, and the other documents link
> here rather than repeat these rules.

---

## Tag Naming Convention

Use a **hierarchical namespace** with `::` as separator (Anki's native hierarchy delimiter):

```
namespace::domain::subdomain::qualifier
```

**Rules:**

- All lowercase; hyphens for spaces (`data-structures`, not `dataStructures`)
- At most three levels below the namespace; a `topic::` subtree goes deeper only when it holds 10+ cards
- Each namespace has a distinct purpose; never mix them

---

## Required Tag Namespaces

Every card carries one to three `topic::` tags and exactly one `bloom::` tag. `bim-write` assigns them when it writes
the card, and `bim-tag` changes them later. How a tag is chosen is defined once, in `bim-tag`'s
[`tag-rules.md`](../.claude/skills/bim-tag/references/tag-rules.md); this section is the vocabulary.

### `topic::` — What the Card Is About

```
topic::<domain>::<subdomain>::<concept>
```

Examples, all from files in `topic/` (a card may only use tags that a taxonomy file defines):

```
topic::sql::indexes::btree
topic::etcd::raft::leader-election
topic::kafka::replication::isr
topic::http::conn::handshake
```

### `bloom::` — Cognitive Level (Bloom's Taxonomy)

Exactly one `bloom::` tag per card. Tag the **primary cognitive demand** of the card — the highest level it genuinely
requires to answer correctly. See [`ANKI_BLOOMS.md`](ANKI_BLOOMS.md) for the full integration guide.

```
bloom::remember      Level 1 — recall a fact or definition
bloom::understand    Level 2 — explain a mechanism or concept
bloom::apply         Level 3 — use knowledge in a scenario
bloom::analyze       Level 4 — compare, distinguish, diagnose
bloom::evaluate      Level 5 — judge under competing criteria
```

### No priority tags

Cards carry **no priority** tag. The collection is a knowledge base, and what matters in
it depends on the goal of the moment: an exam, an interview, a project, a recovery after a break. `bim-cram` works out
the priorities for each goal when you drill, from the `topic::` knowledge maps in `topic/`, and stores them only in the
filtered deck's search. `bim-revive` works them out the same way when a topic comes back for a goal, and keeps them
only in that revival's record. A new goal never means retagging cards.

---

## `meta::` Tag Taxonomy

`meta::` tags are **transient** — they signal that a card needs attention. Remove them once the problem is resolved.
Never use `meta::` to describe what a card is about; only how it is functioning. The `xbasic` note type shows a
"NEEDS WORK" label above the question on any card with a `meta::` tag.

Most cards should have zero `meta::` tags. A growing `meta::` count is a signal that maintenance has been deferred too
long.

The tags are a work queue with a skill at each end. `bim-check` finds cards that need attention and proposes
the tag; `bim-fix` works through tagged cards, fixes each one after you approve it, and removes the tag with the fix.
A card in any deck joins the queue once you give it a `meta::` tag: tagging a card is how you put it up for
improvement.

### 🔴 Structural Problems

| Tag                    | Meaning                                                                         |
|------------------------|---------------------------------------------------------------------------------|
| `meta::needs-split`    | Contains more than one fact; must be broken up                                  |
| `meta::needs-simplify` | Wording too complex, verbose, or convoluted                                     |
| `meta::needs-rewrite`  | Fundamentally poorly written; not just simplification                           |
| `meta::needs-context`  | Doesn't stand alone in a mixed review: setting, terms, or contrast missing      |
| `meta::needs-example`  | Abstract claim needs a concrete example                                         |
| `meta::ambiguous`      | Question has more than one defensible answer                                    |
| `meta::needs-layout`   | HTML breaks the card rules: `<pre>` line over 35 characters, `&nbsp;`, Markdown |

### 🟡 Accuracy

| Tag              | Meaning                        |
|------------------|--------------------------------|
| `meta::not-sure` | You doubt the factual accuracy |

### ⚪ Workflow

| Tag                  | Meaning                                                       |
|----------------------|---------------------------------------------------------------|
| `meta::needs-review` | Look at it in the next maintenance session (weak area, doubt) |

### ⚫ Deletion Review

A note proposed for deletion carries exactly one of these tags, and its cards are red-flagged and suspended (see
[Deleting Cards](#deleting-cards)). `tag:meta::delete-candidate` finds every reason at once.

| Tag                                  | Meaning                                                       |
|--------------------------------------|---------------------------------------------------------------|
| `meta::delete-candidate::duplicate`  | Another card already tests the same fact                      |
| `meta::delete-candidate::superseded` | A newer or corrected card replaces it                         |
| `meta::delete-candidate::obsolete`   | Outdated (old version, removed feature) or no longer relevant |
| `meta::delete-candidate::wrong`      | Factually wrong and not worth fixing                          |
| `meta::delete-candidate::low-value`  | Outgrown, trivial, or a leech not worth rescuing              |

### Unknown Tags

A `meta::` tag this section doesn't list is a typo, or a tag you invented on the spot. `bim-fix` matches the closest
tag or infers your intent, says so, and offers to replace the tag.

No `meta::` tag rates a card's importance. A card you can't afford to forget gets `anchor`; what matters for a goal is
worked out by `bim-cram` (see [No priority tags](#no-priority-tags)).

---

## Standalone Tags

Standalone tags carry no namespace and stand apart from the two classification axes (`topic::`, `bloom::`) and from
`meta::`. They are **permanent designations**, not transient signals — never auto-removed by maintenance scripts. Keep
the set tiny; each standalone tag must earn its place.

Anki adds two standalone tags of its own: `leech` (when a card reaches the leech threshold, see *Leech Protocol*) and
`marked` (the Mark Note command). Leave them to Anki.

### `anchor`

Knowledge you rely on in daily work and cannot afford to forget. The `anchor` tag marks load-bearing cards — the ones
whose quiet failure would be structurally expensive.

| Property     | Rule                                                                                  |
|--------------|---------------------------------------------------------------------------------------|
| Lifecycle    | Permanent. You add it by hand; it goes only when you decide so in an audit.           |
| Size         | Deliberately small. A short, trusted list — not another tier.                         |
| Deletion     | Never delete or suspend an `anchor` card without explicit review.                     |
| Relationship | The only importance marker on cards. Distinct from a cram tier 1 (a goal's priority). |

**Review pattern.** Drill `anchor` cards on your own schedule via a filtered deck with **Reschedule cards based on my
answers turned OFF**. Reviews then reassure without disturbing the card's real FSRS intervals.
`/bim-cram all my anchor cards` builds that deck (`#cram-anchor`), and `/bim-cram <topic> anchor cards` builds one
topic's.

```
tag:anchor                    # the filtered-deck search
tag:anchor prop:ivl>=21       # mature anchors only, for a confidence pass
```

**Maintenance.** `/bim-anchor` looks after the set, in two modes:

- `/bim-anchor lapsed` (weekly, read-only) lists the anchors at risk: answered Again in the last week, lapsed earlier
  and not yet recovered, repeat lapsers, and anchors past their interval whose recall is falling. It also says how
  many anchors are suspended, and so out of review.
- `/bim-anchor audit` (monthly) reads every anchor: is the fact still right, is it still current, and does the card
  still deserve the tag? Fixes join the `meta::` queue. `anchor` is removed only from the notes you confirm, in a
  list of its own, and no skill ever adds it.

The audit saves the day's set in `reports/anchor/`, so the next one shows which notes gained the tag. If the count
creeps upward, the tag is losing its meaning — prune it back to genuinely critical cards.

---

## Deck Structure

Keep decks **shallow and broad**. Tags filter content; decks control scheduling. The cards the skills look after
live in the `default` deck, and `bim-write` adds every new card there. A card is checked before it enters Anki, so
there is no staging deck: `bim-write` compares it with the cards already in `default`
([New Cards Against the Deck](#new-cards-against-the-deck)), and you decide on it in the skill's dialog.

Temporary **filtered decks** pull cards out of `default` for a drill: `#cram-*` decks from `bim-cram`, `anchor` drills,
leech triage. Delete or empty them when the drill ends.

Never create a deck per topic — that is what `topic::` tags are for. A separate deck makes sense only when material
needs its own daily limits (for example professional vs personal).

---

## Card Design Rules

The full rules, with worked examples, are in
[`card-rules.md`](../.claude/skills/bim-write/references/card-rules.md) of the `bim-write` skill, and the
fixes for an existing card in its [`changing-cards.md`](../.claude/skills/bim-write/references/changing-cards.md):
one atomic
fact per card, enough context on the front for the card to stand alone in a mixed review, Q/A only (Front/Back
`xbasic` notes, no cloze), a short answer, and HTML for code.
Whether a card tests a fact, a mechanism, or a tradeoff shows in how the question is phrased, not in the note type.

**Never create a card you don't understand.** Encoding confusion produces permanent confusion.

---

## Leech Protocol

When a card hits the leech threshold ([`ANKI_TUNING.md` › Leech Threshold](ANKI_TUNING.md#leech-threshold)), Anki
tags it `leech` (with the leech action set to Tag Only). Diagnose before suspending:

1. **Too complex?** → `meta::needs-split` — break into atomic cards
2. **Poorly worded?** → `meta::needs-rewrite`
3. **Confused with a similar card?** → `meta::needs-context` — interference: another card asks a near-identical
   question, and you answer one with the other. The fix states on the front what sets the card apart.
   `/bim-check` lists each leech's look-alikes
4. **Not worth knowing?** → Delete (Claude marks it `meta::delete-candidate::low-value` instead, see
   [Deleting Cards](#deleting-cards))
5. **Missing prerequisite?** → create the foundation cards first (`bim-write`)
6. **Wrong Bloom's level?** → Check [`ANKI_BLOOMS.md` › Bloom's and the Leech
   Diagnosis](ANKI_BLOOMS.md#blooms-and-the-leech-diagnosis)

---

## Changing Cards

Claude never changes a note that is already in Anki without your approval, in any skill. Each kind of change has one
skill that holds its rules; the others hand the work to it instead of repeating them:

| Change                                      | Rules in                                                                             | Applied by                                                                                                                                                              |
|---------------------------------------------|--------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Card text, new or changed                   | `bim-write` (`card-rules.md`, `changing-cards.md`)                                   | `bim-write` (new cards, and a suspended note it brings back), `bim-fix` (notes in Anki), `bim-review` (the notes of a batch)                                            |
| `topic::` and `bloom::` tags                | `bim-tag` (`tag-rules.md`)                                                           | `bim-write` (new cards), `bim-tag` (notes in Anki), `bim-fix` (the tags a fix changes), `bim-review` (the notes of a batch)                                             |
| `meta::` tags (the maintenance queue)       | [`meta::` Tag Taxonomy](#meta-tag-taxonomy)                                          | `bim-check` adds them, as do `bim-anchor`, `bim-quiz`, `bim-retire`, `bim-review`, `bim-tag`, `bim-write`, and you; `bim-fix` and `bim-review` remove them with the fix |
| The `anchor` tag                            | [anchor](#anchor)                                                                    | you add it by hand; `bim-anchor` removes it from the notes you confirm                                                                                                  |
| Soft delete                                 | [Deleting Cards](#deleting-cards)                                                    | `bim-check`, `bim-fix`, `bim-retire`, `bim-review`, `bim-write`, or Claude when you ask; always after you confirm the list                                              |
| Out-of-date knowledge, a group at a time    | [Out-of-Date Knowledge](#out-of-date-knowledge)                                      | `bim-retire`, as you decide each group; its undo brings a run back                                                                                                      |
| A whole pile of notes, a batch at a time    | [Reviewing a Pile of Cards](#reviewing-a-pile-of-cards)                              | `bim-review`, as you answer each batch file                                                                                                                             |
| Suspended cards of a topic, back into study | [`ANKI_RECOVERY.md` › Bringing a Topic Back](ANKI_RECOVERY.md#bringing-a-topic-back) | `bim-revive`, a day's batch at a time, as you approve each; its undo suspends a batch again; `bim-write`, the cards you choose with a batch                             |
| A card's schedule, by an answer in the chat | [A Quiz in the Chat](#a-quiz-in-the-chat)                                            | `bim-quiz`, a due card at a time, with the rating you choose for that card                                                                                              |
| A topic's tags (the knowledge map)          | `bim-topic`                                                                          | `bim-topic`; `bim-write` and `bim-review` for a leaf you approve with a batch                                                                                           |
| Whether two cards test the same fact        | `bim-check` (`pair-rules.md`)                                                        | `bim-check` (two notes), `bim-write` (a new card and a note), `bim-fix` (the new cards of a split), `bim-review` (the notes of a batch)                                 |
| A note type's card templates and styling    | `bim-note-type` (the text is in `note-types/`)                                       | `bim-note-type`, from the repo's files                                                                                                                                  |

What the approval shows depends on the change:

- **Field changes** (Front or Back): one note at a time, **AS IS** (the fields exactly as they are now), **TO BE** (the
  fields exactly as they will be written), and **WHY** (what changes and which rule or `meta::` tag it answers). Any
  tag, deck, suspend, or reset change for the same note is listed with it. If the TO BE misses your intent, say what
  you want instead; Claude revises it and shows it again. Nothing is written until you approve the final version.
- **A batch of a card review** (`bim-review`): the same AS IS / TO BE / WHY per note, written to a file instead of
  the chat, one file per batch of about 30 notes. You answer the file in the chat: apply it, apply it except the
  notes you name, or say what to change. Nothing is written until that answer, and a batch whose notes changed in
  Anki after its file was written is shown again first (see
  [Reviewing a Pile of Cards](#reviewing-a-pile-of-cards)).
- **Tag-only changes**: one table for the batch (note ID, the first ~60 characters of the Front, tags removed, tags
  added), then **Apply all**, **Review one by one**, or **Cancel**. Removing `anchor` is never part of such a batch:
  `bim-anchor` lists those notes in a table of their own, with its own answer.
- **Template changes**: the diff between Anki and the files in `note-types/`, then **Push** or **Cancel**. A template
  change touches no note and resets no card: it only changes how cards are shown.
- **A rating in a quiz** (`bim-quiz`): after your answer, the card's Back, what you missed, and a suggested rating,
  then **Again**, **Hard**, **Good**, or **Don't record**. Only the rating you choose is recorded, and only for that
  card (see [A Quiz in the Chat](#a-quiz-in-the-chat)).

**A content change resets the card.** Any change to a card's Front or Back, however small, resets its progress
(`card_forget`): the old memory state belongs to the old card, so the card starts again as new and comes up within a
day. Tag-only changes keep the scheduling. The reset is part of the approval; the review log keeps the card's history.

| The fix                                                                         | How                                                                                    |
|---------------------------------------------------------------------------------|----------------------------------------------------------------------------------------|
| The note keeps its shape: wording, context, example, layout, a corrected answer | Edit the fields in place and reset the card                                            |
| One note becomes several (`meta::needs-split`)                                  | Add the new notes, then soft-delete the original as `superseded`                       |
| The note isn't `xbasic` (a cloze, for example)                                  | If you keep the fact: add `xbasic` Q/A notes, soft-delete the original as `superseded` |

**A daily budget.** Each reset or new card adds learning reviews, so `bim-fix` paces itself instead of resetting the
whole queue at once. Before it starts, it works out how many cards it may reset today: about a quarter of your usual
daily reviews (at least 2, at most half the new-card limit), less what it fixed earlier today and what `bim-write`
rewrote to bring back. It lowers the budget when new cards are already waiting (the waiting queue stays within one day's
new-card limit, so every reset card comes up the next day), halves it when today's reviews run well above usual, and
stops when reviews are overdue. When the budget is spent it stops, and says what is left for another day. Changes that
reset nothing (tags, a soft delete) don't count. You can ask for more on a given day; Claude says what it will cost
first. Run often, it heals the collection gradually without forcing it. A `bim-review` batch is not paced by the budget.
It keeps the load off your queue another way: the cards it resets or adds end suspended until you bring them back.

**Undo log.** Before writing a note's fields, `bim-fix` saves the AS IS state (note ID, note type, deck, fields, tags,
and the change's cost in new cards) to `logs/groom/`, one JSON file per change. The folder is not committed. To
undo a change, run `/bim-fix undo <note ID>`: it shows the logged state as the TO BE and, once you approve, writes it
back as one more change, logged and reset like any other. The log holds text, tags, deck, and suspension, not
scheduling, so a card whose text is restored starts again as new. An undone split is the exception: its original was
only soft-deleted, so it comes back with its schedule, and the cards the split added become deletion candidates.
`bim-review` writes the same entry for every note a batch changes, and `bim-write` for a suspended note it brings back
with a new text, so the same undo takes such a note back.

**Moving into `default`.** When a fixed card is suspended, or sits in another deck, `bim-fix` offers to unsuspend it
and move it into `default`, as part of the same approval. A card enters `default` only when it meets the rules there:
the `xbasic` note type, 1–3 `topic::` tags from `topic/`, and exactly one `bloom::` tag. Other tags on the note are
listed so you can keep or drop them. On Anki before 26.09, moving a card clears its FSRS memory state until its next
review; its interval and due date stay.

### New Cards Against the Deck

A card is added only when no card tests its fact yet, or when it tests another side of the subject. So `bim-write`
compares every card of a batch with the notes in `default` before it shows the batch (suspended cards count: a fact
with a suspended card has a card; deletion candidates don't). The script finds the candidates by their words, Claude
reads them, and each card gets a verdict under `bim-check`'s
[`pair-rules.md`](../.claude/skills/bim-check/references/pair-rules.md):

| Verdict      | The card in Anki                                           | What you are offered                                                       |
|--------------|------------------------------------------------------------|----------------------------------------------------------------------------|
| New          | None tests the fact                                        | **Add** or **Skip**                                                        |
| Another side | Same subject, a different fact                             | **Add** or **Skip**; the new front says what sets it apart                 |
| Bring back   | Tests the same fact, and is suspended                      | The card back in study, as it is or with a new text                        |
| Duplicate    | Tests the same fact, as well or better                     | Nothing: the card is listed with the note, and not added unless you say so |
| Enhance      | Tests the same fact, and lacks what the new card has       | A `meta::` tag on the note for `/bim-fix`; the new card is not added       |
| Replace      | Tests the same fact, and breaks the card rules or is wrong | The new card, and the soft delete of the old one as `superseded`           |
| Merge        | Holds one piece of a fact, the new card the other          | One card: as Enhance or as Replace, whichever card is the base             |
| Split first  | Holds several facts, the new card's among them             | `meta::needs-split` on the note; the split writes the new card             |

Every card that overlaps a note is shown with that note, and the change to the note is yours to choose for that card: in
a question of its own or, for a sound suspended card, as a tick in a list. `bim-write` never edits an active note: an
enhancement goes through `/bim-fix`, which resets the card, so none is proposed for wording taste. An `anchor` note is
never replaced. Without Anki the batch is not compared, and says so. The monthly `/bim-check` stays the net for what
slips through: cards added by hand, or without Anki.

**Suspended cards.** A suspended card on what you are learning is better than a second card, so `bim-write` offers to
bring it back: the cards that hold a fact of the batch, and the other suspended cards on the same subject, at most 20
a batch (`/bim-revive <branch>` brings back a whole branch at a daily pace). A card that comes back as it is keeps its
schedule. A card that is unclear, out of date, or wrong is shown with a new text first. If you approve it, `bim-write`
logs the old text, changes the note, resets the card, and unsuspends it; this is the only case in which it edits a
note. The cards that [`bim-revive` holds back](ANKI_RECOVERY.md#what-stays-suspended) are not offered. There is no
daily limit, since you choose each card, but every rewritten card counts against the day's reset budget, which
`bim-fix` and `bim-revive` (for never-studied cards) share.

**The fact check.** Before a card is offered, new or suspended, `bim-write` checks its fact against the current
documentation, along with what your request takes for granted. It always says what it found: a wrong command, a
deprecated flag, a changed default, with what is right now and the page. New cards are written on the correct fact. A
fact that was true for an older version can still be a card, but only when you say yes to that card, and a new one
names the version on its front. A fact that was never true is only corrected.

**A missing leaf.** When a card needs a `topic::` tag that its taxonomy lacks, `bim-write` proposes the leaf with the
batch: the tag, its comment, the file and section, and why no existing tag covers the card. On **Add the leaf** it
adds that one line to the file and runs the linter; on **Use the parent tag** nothing changes. A tag is never used
before it is in its file. `bim-review` proposes a leaf the same way, at the top of the batch file that needs it,
and adds it when you approve that batch. `bim-fix` and `bim-tag` name the leaf and leave it to `/bim-topic`.

### Reviewing a Pile of Cards

Some work is too big for one card at a time: every card of a topic that grew over the years, a deck imported long
ago, an old file of cards or notes. `/bim-review <topic, search, or file>` goes through such a pile from the first
note to the last. It reads every note, and gives each one decision:

| Decision | When                                                     | What happens once you approve the batch                          |
|----------|----------------------------------------------------------|------------------------------------------------------------------|
| Keep     | The card is right as it is                               | Nothing                                                          |
| Retag    | The text is right, the tags are not                      | Tags only; the card keeps its schedule                           |
| Rewrite  | The text breaks a card rule, or states a fact wrongly    | The fields are edited in place, and the card is reset            |
| Replace  | Several facts in one note, or a note that isn't `xbasic` | New `xbasic` notes; the original is soft-deleted as `superseded` |
| Delete   | A duplicate, or not worth a card                         | The soft delete of [Deleting Cards](#deleting-cards)             |

An entry of a file is not in Anki yet. The batch file shows it AS IS, as it was read from the file, and TO BE: the
card it becomes under the card rules, with tags from `topic/`. Every entry gets its TO BE, and you decide: add it,
or skip it. A skip is proposed only when the collection already holds the fact and the entry would add nothing to
it (judged as in [New Cards Against the Deck](#new-cards-against-the-deck), with the note shown beside the entry),
or when no card can be written: no file in `topic/` covers the subject, or the text holds no fact. A rough,
long, or simple entry is no reason for one.

**The files carry the work.** The pile is cut into batches of about 30 notes, in the order of the topic's map, so
cards on the same subject meet in one batch. Each batch is one file in `reports/review/<name>/` (not committed),
with every note's AS IS, its decision, the TO BE, and the WHY. The chat only names the file and what needs your
eye. You answer a batch in a line, and it is applied, checked against Anki, and marked in the folder's `README.md`,
the review's progress file. A review runs over as many sessions as it takes: `/bim-review <name>` goes on where it
stopped.

**What ends suspended.** A rewrite resets its card and a replacement adds notes, and a big review does that to
hundreds of cards. So the cards a review resets or adds end suspended, and you bring them back in parts: in the
browser, or with `/bim-review <name> release <batch>`. You choose at the start: suspend those (the default),
every card of the review, or none. A kept note outside `default` moves into it, since it ends with the tags
`default` requires.

**The limits.** A rewrite is proposed for a broken rule or a wrong fact, never for wording taste: it costs the
card its schedule. A note outside the pile is never changed; where one is the weaker card of a pair, the batch
names it for `/bim-check`. An `anchor` note keeps its tag, and its soft delete needs your own yes for that note.
Every changed note can be taken back with `/bim-fix undo <note ID>`.

### A Quiz in the Chat

`/bim-quiz [topic or search] [n]` is a second way to answer your cards: Claude asks a card's question in the chat,
you type the answer, and it grades the answer against the card's Back and says what you missed. It never shows the
Back, or hints at it, before you answer.

**An answer is practice unless you rate it.** After a card that is due, a dialog offers a rating, with the one
Claude suggests first: Again for an answer that was wrong, incomplete, or needed a hint; Good for a right one; Hard
for a right one you said you struggled with. Easy is yours alone to give, since only you know that the answer was
there at once ([`ANKI_BEST_PRACTICES.md` › Grading Discipline](ANKI_BEST_PRACTICES.md#6-grading-discipline)). The
rating you choose is recorded as a normal review, as if you had pressed the button in Anki. **Don't record** leaves
the card due and its schedule as it was.

| The card                                   | In a quiz                                                                    |
|--------------------------------------------|------------------------------------------------------------------------------|
| Due, in its own deck                       | Asked. Rated when you choose a rating                                        |
| In study and not due                       | Asked only to fill up a session, when you agree. Never rated                 |
| In a filtered deck (`#cram-*`)             | Practice only. Never rated                                                   |
| New, suspended, or buried                  | Not asked: learn a new card in Anki; `/bim-revive` brings a topic back       |
| Not `xbasic`, or with a picture or a sound | Not asked: the chat can't show it                                            |

The two "never" have reasons. A rating on a card that is not due is an early review, and moves its schedule. A
filtered deck calls every card due whatever its real due day, and a rating in a deck that doesn't reschedule only
sends the card home, out of your drill.

**What is checked.** Before a rating is allowed, the script asks Anki again whether the card is still due. When the
session closes, it reads the review log and compares: each rating that was recorded is there once, and no other
card of the session got an answer. A session's record goes to `reports/quiz/` (not committed, no card text).

**A rating from the chat carries no answer time.** The add-on records the rating and not how long you took, so
quiz answers count as reviews in `/bim-stats` and in Anki's statistics, and add nothing to the time studied. A
rating given by mistake is taken back with Anki's `Edit → Undo`, right away. Rating the card again doesn't correct
it: that records a second answer.

**Cards that keep failing.** A card missed once is ordinary forgetting, and gets nothing. A card missed in a quiz
that also failed before (a leech, 3 or more lapses, an Again in the 30 days before, a miss in an earlier quiz) is
proposed for a `meta::` tag in one preview at the end. The tag is chosen by the [Leech Protocol](#leech-protocol)
from what your wrong answers showed, which no other skill sees. `/bim-fix nid:<id>` then fixes the card.

**Apply: tasks beyond the cards.** `/bim-quiz <topic> apply` asks no card. Claude reads the cards you have
learned in the scope (in study, with an interval of a day or more) and writes tasks that need several of them at
once, in a situation no card describes: a command with three flags combined, a pipeline, a fragment of a config
file, a scenario to decide, a symptom to diagnose, a step of a process to place. The kind of task follows what
the cards hold, not the topic's name. This is practice at the Apply and Analyze levels
([`ANKI_BLOOMS.md`](ANKI_BLOOMS.md#practice-above-recall)), built from what recall already holds.

- **Nothing is rated.** A task tests several cards at once, so a rating on any one of them would be false. A card
  whose fact you missed stays as it is and comes up in its own reviews.
- **Nothing beyond your cards is asked.** A fact a task needs and no card of yours holds is given in the task.
- **Any answer that reaches the goal is right**, not only the one Claude had in mind.
- **It ends with at most three proposals for new cards**, and often none: a fact the tasks showed you lack, or a
  combination you would use again. They are proposals, as facts. `bim-write` drafts the cards when you ask, and
  compares each with the deck first.
- A scope needs 6 answered cards. A large scope gives a pool of 40 from a few areas of the map, other areas next
  time. The record holds each task's form, source cards, and grade, no text.

---

## Deleting Cards

**Only you delete notes**, by hand in Anki's browser. Claude never deletes a note: it never calls the Anki MCP
`delete_notes` tool (the guard hook blocks it as well, see [`ANKI_MCP.md` › Destructive tools are
blocked](ANKI_MCP.md#destructive-tools-are-blocked)) and never gets the same effect another way, such as emptying a
note's fields or moving it to a throwaway deck. When a card should go (you ask to delete it, a skill finds a duplicate,
or a new card replaces it), Claude **soft-deletes** it:

1. **List and confirm.** Show the notes (note ID, the first ~60 characters of the Front, the reason) and apply nothing
   until you confirm. An `anchor` note is listed on its own and needs its own confirmation (see [anchor](#anchor)).
2. **Tag** each note `meta::delete-candidate::<reason>`, with one reason from
   [Deletion Review](#-deletion-review) (`tag_add` or `tag_batch`). Every other tag stays.
3. **Flag red** every card of the note: `card_set_flag` with `flag: 1`. The card IDs are in the `cards` field of
   `notes_info`.
4. **Suspend** the same cards: `card_suspend`.
5. **Report** the note IDs and the review search `tag:meta::delete-candidate`.

The red flag (`flag:1`) means "deletion candidate" in this collection. Don't use it for anything else.

**Review.** In the browser, search `tag:meta::delete-candidate` and decide per note:

- **Delete:** `Notes → Delete`.
- **Keep:** remove the `meta::delete-candidate::…` tag (`Notes → Remove Tags…`), clear the red flag
  (`Cards → Flag → Red` toggles it), and unsuspend (`Cards → Toggle Suspend`). Claude can do the same on request:
  `tag_remove`, `card_set_flag` with `flag: 0`, and `card_unsuspend`. Notes that `/bim-retire` soft-deleted come
  back with `/bim-retire undo`, which knows what each card was before.

Suspended cards stay out of reviews and out of every filtered deck, so a candidate costs nothing while it waits.

### Out-of-Date Knowledge

A framework moves to a new major version, a tool is replaced: the cards written from the old one are no longer all
true. `/bim-retire <topic>` goes through them a group at a time, one group per topic area. For each group it checks
what is current in the official documentation, reads a sample of the cards, and recommends. You decide each group:

| Decision | When                                            | What happens                                                            |
|----------|-------------------------------------------------|-------------------------------------------------------------------------|
| Obsolete | The thing is gone or replaced                   | The soft delete above, as `meta::delete-candidate::obsolete`            |
| Check    | It still exists, but the details may have moved | `meta::not-sure`: `/bim-fix` checks each card. The cards stay in review |
| Keep     | It doesn't depend on the version                | Nothing                                                                 |

There is no "historical" marker: a card is current, in the queue, or on its way out. An `anchor` note never follows
its group: it is listed apart, gets its own decision, and keeps the tag.

**Bringing a group back.** Before it changes anything, `bim-retire` records every card's flag and suspension in
`logs/retire/` (not committed). `/bim-retire undo` works from that record and undoes only what the run did:
it removes the tag the run added, puts back the flag each card had, and unsuspends only the cards that were
active. A card that was already suspended, for a recovery say, stays suspended. What you changed since (another
flag, a card unsuspended by hand) is left as it is and listed. The other way round, `/bim-revive` never brings a
deletion candidate back, whatever topic it revives.

The knowledge map is not edited by a retirement, and tags in `topic/` are never renamed or removed. The report
names what `/bim-topic` should look at: a Version line that is behind, leaves whose content no longer exists, and
leaves that are missing for what replaced it.

---

## Refactoring Schedule

The one maintenance calendar for the collection. Other documents link here. `/bim-routine` runs the weekly and the
monthly list in this order and writes one report per run to `reports/routine/` (not committed); each step also
runs on its own, with the command beside it. The routine asks before every write, and never edits a card's text,
retags, or resets a card: those stay yours.

### Weekly (a weekend, 20–30 minutes): `/bim-routine week`

1. `/bim-stats week`: the last 7 days against the 7 before
2. `/bim-check` on the cards reviewed or added this week (`deck:default (rated:7 or added:7)`): new problems get
   their `meta::` tag, a leech by the *Leech Protocol*
3. `/bim-anchor lapsed`: the anchors that lapsed, haven't recovered, or are past due (see [anchor](#anchor))
4. The report: what went well, what didn't, what is carried over from the last run, and one to three next steps
   (cards to write, a topic to drill)

Then, by hand:

- Run `/bim-fix` on the notes the report names, within the day's budget, so the `meta::` queue shrinks or holds
  steady
- Run `/bim-tag` on the week's notes that lack a required tag, when the report names any
- Browse `tag:meta::delete-candidate` — delete or keep each note (see *Deleting Cards*)

### Monthly (the first weekend, 45–60 minutes): `/bim-routine month`

The weekly list first, then:

1. `/bim-stats month`: true retention (target: close to the desired retention), reviews and time against the month
   before, mature card count, leech count, and the size of the `meta::` queue ([`ANKI_BEST_PRACTICES.md` › Measure
   Retention, Not Card Count](ANKI_BEST_PRACTICES.md#measure-retention-not-card-count)). The numbers are those of
   Anki's own Stats screen
2. `/bim-preset diff`, then `/bim-fsrs optimize`: true retention against the desired retention, the workload,
   Anki's optimizer as a dry run on a copy of the collection, and one proposal. Click Optimize in Anki only when
   it says the new parameters fit better ([`ANKI_TUNING.md` › Optimize](ANKI_TUNING.md#optimize))
3. `/bim-coverage` on the topics studied this month (the routine reads the three most reviewed and names the
   rest), and the card tags against the taxonomies: `python3 scripts/lint_taxonomy.py --anki`
4. `/bim-check` for duplicates among the cards added this month, and `/bim-note-type diff`. For cards outside
   `default`, use the same checks as browser searches ([`ANKI_SEARCH.md` › Monthly Maintenance Search
   Workflow](ANKI_SEARCH.md#monthly-maintenance-search-workflow))
5. The topics with no review and no new card in 30 days, as candidates for `/bim-retire`. Untouched is not out of
   date: retire only what you know was replaced (see [Out-of-Date Knowledge](#out-of-date-knowledge)). A topic
   whose cards are all suspended and still current comes back with `/bim-revive <topic>`, a batch a day
   ([`ANKI_RECOVERY.md` › Bringing a Topic Back](ANKI_RECOVERY.md#bringing-a-topic-back))
6. `/bim-anchor audit`: every anchor checked for accuracy and for whether it still deserves the tag, and the size
   of the set against the last audit
7. The report: a health score out of 100 with the numbers behind each part, the trend over the earlier months,
   the decisions made, and a short plan for the month ahead
8. Export a collection backup (`File → Export → Anki Collection Package`)

### Quarterly

- Audit coverage for the topics the monthly pass didn't reach: `/bim-coverage <topic>` lists the tags with no
  cards or too few, the cards per Bloom's level in each area, and the tags that have outgrown the map (10+ cards
  on one tag). Read the Bloom's numbers with [`ANKI_BLOOMS.md` › Bloom's Coverage Audit
  Checklist](ANKI_BLOOMS.md#blooms-coverage-audit-checklist)
- Retire what has gone out of date: `/bim-retire <topic>` for a version or a tool that was
  replaced (see [Out-of-Date Knowledge](#out-of-date-knowledge))
- Review the tag taxonomies in `topic/` and extend them with `/bim-topic`. Never rename or remove a tag in a file,
  whether cards use it or not. When a card tag is missing from a taxonomy, add it to the file, or move the cards to
  a tag the file defines with `/bim-tag`
