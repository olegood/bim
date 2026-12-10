---
name: bim-cram
description: >
  Create a short-named Anki filtered deck for a cram drill that does not reschedule cards. Works out on the spot which tags matter most for the user's goal (an exam, an interview, a project, a refresher, or just a topic's core) from the knowledge maps in topic/ and the cramming rules in docs/, or takes a whole topic root or a topic's anchor cards as asked. Use when the user wants a cram deck, a drill deck, an exam-prep filtered deck, a no-reschedule review of a topic, a full review of all of a topic's cards ("all kubernetes cards"), or an anchor-card drill ("kafka anchor cards"). Splits a large drill into even batches that share no card, one filtered deck per batch, all created at once ("all claude cards in 3 batches", "100 cards a day"). Not for a quiz in the chat with typed answers: that is bim-quiz's.
argument-hint: "<topic and/or goal> | all <topic> cards | <topic> anchor cards [tier1] [weak] [<n> days left] [in <n> batches | <n> per batch]"
allowed-tools:
  - Bash(python3 ${CLAUDE_PROJECT_DIR}/scripts/anki_mcp.py check *)
  - Bash(python3 scripts/anki_mcp.py check *)
disallowed-tools:
  - mcp__anki__delete_notes
  - mcp__anki__delete_media_file
  - mcp__anki__model_field_remove
  - mcp__anki__change_note_type
  - mcp__anki__tag_clear_unused
  - mcp__anki__update_note_fields
  - mcp__anki__update_notes
  - mcp__anki__card_forget
  - mcp__anki__card_change_deck
metadata:
  version: "2.4.2"
---

# BIM Cram

Build one Anki filtered deck for a cram drill, or one deck per batch when the user asks for batches, through the
Anki MCP tools (`mcp__anki__*`). The deck **never reschedules**: answers in it leave every card's real interval
untouched, the same way `anchor` drills work ([`docs/ANKI_SYSTEM.md` › anchor](../../../docs/ANKI_SYSTEM.md#anchor)).
Its search follows the cramming rules in
[`docs/ANKI_CRAMMING.md`](../../../docs/ANKI_CRAMMING.md) and [`docs/ANKI_BLOOMS.md`](../../../docs/ANKI_BLOOMS.md).

Cards carry no priority. The collection is a knowledge base, and what matters in it depends on the goal of the
moment. This skill works out the priorities for **this** goal, every time, from the `topic::` knowledge maps in
`topic/`. Nothing about the goal is stored in `topic/` or on cards. The deck's saved search is the only record of it.

`topic/` and `docs/` are read-only reference material. Never edit them while using this skill. Never add, edit, retag,
suspend, flag, or delete notes, and never call `delete_notes`. The only things this skill creates or changes are
`#cram-*` filtered decks. `filtered_deck_delete` is safe: it removes only a `#cram-*` filtered deck and sends its
cards home with their scheduling untouched; it never deletes a card. If the user wants cards gone, point to
[`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../docs/ANKI_SYSTEM.md#deleting-cards) instead. A drill is done in
Anki's window. To be asked in the chat and answer by typing, the command is `/bim-quiz <topic>`: it never rates a
card that sits in a `#cram-*` deck.

## 1. Check Anki

!`python3 ${CLAUDE_PROJECT_DIR}/scripts/anki_mcp.py check --for "build the cram deck"`

Do what the `Next:` line above says before anything else: don't read files, run scripts, or ask questions until it
says go on. Every skill that needs Anki runs this same check
([`docs/ANKI_MCP.md` › How the skills check](../../../docs/ANKI_MCP.md#how-the-skills-check)). If no `ANKI` line
appears above, run `python3 scripts/anki_mcp.py check --for "build the cram deck"` from the repo root and follow
its output.

**By hand.** When the check says Anki is closed or its server doesn't answer, end its message with "or say *by hand*
to get a search to paste into Anki yourself". Only when the user answers *by hand*: go on without Anki. Skip every
count, and instead of steps 7 and 8, give the priorities, the deck name, and the search terms, with these manual steps:
`Tools → Create Filtered Deck`, paste the search, set the limit and order, **untick "Reschedule cards based on my
answers in this deck"**, then Build. Then stop.

The skill uses:

| Tool                     | Used for                                                                 |
|--------------------------|--------------------------------------------------------------------------|
| `list_decks`             | Existing deck names, IDs, and `is_filtered`                              |
| `find_notes`             | Counting the matches: read `total`; `limit: 1` is enough                 |
| `filtered_deck_upsert`   | Creating (`deck_id: 0`) or updating (the existing ID) the deck           |
| `filtered_deck_get_info` | Checking the result: search terms, `reschedule`, `card_count`            |
| `filtered_deck_rebuild`  | Re-pulling cards into an existing cram deck from its saved search        |
| `filtered_deck_empty`    | Returning every card home but keeping the deck for the next session      |
| `filtered_deck_delete`   | Returning every card home and removing the deck; scheduling is untouched |

## 2. Read the request

The input comes from `$ARGUMENTS` or the user's message. It can name:

- **Topics** (`kafka`, `git rebase`, `python + sql + http`): what to drill.
- **A goal** (`CKAD exam`, `backend interview at a fintech`, `on-call for the Kafka cluster next week`,
  `refresh before reading DDIA ch. 5`): why. The goal decides the priorities and the Bloom levels.

Optional modifiers: `tier1` (drill only the top priority), `weak` (drill the cards you fail most), a card limit, the
number of days left, and batches (`in 3 batches`, `100 per batch`, `100 a day`: see [Batches](#batches)).

- Neither topics nor goal: ask for both.
- A goal but no topics (`CKA exam`): work out the topics from the goal.
- Topics but no goal: ask with `AskUserQuestion` what the drill is for, with the options **Core of the topic**
  (Recommended), **Exam**, **Interview**, **Project or task**. The user types the specifics in "Other" or in the follow-up.
  **Core of the topic** means: what you can't work with the subject without.
- A whole topic or anchor cards: see the next section. Don't ask for a goal.

### Whole-topic and anchor drills

Some requests need no priorities, because they already say which cards to take:

| Intent                    | Examples                                                                                       | Selector                       |
|---------------------------|------------------------------------------------------------------------------------------------|--------------------------------|
| **Whole topic**           | "all kubernetes cards", "fully review claude topic", "everything on git", "kafka, whole topic" | `tag:topic::<root>`            |
| **Anchor cards of topic** | "kafka anchor cards", "anchors for k8s and helm"                                               | `tag:topic::<root> tag:anchor` |
| **All anchor cards**      | "all my anchor cards", "anchor drill"                                                          | `tag:anchor`                   |

For several topics, join the roots with `or` inside parentheses: `(tag:topic::k8s or tag:topic::helm) tag:anchor`.
An anchor request that names a goal instead of topics ("anchor cards for CKA") uses the goal's topic roots (step 4).

Take this path only when the user asks for all of a topic's cards or for its anchor cards. A topic named on its own
("kafka", "cram git") still goes through the goal question above.

These requests skip the tiers, the calibration, and the Bloom part. `anchor` is already the user's own short list of
must-know cards, so ranking it again adds nothing. The flow changes like this:

- **Step 3:** skip it.
- **Step 4:** resolve each topic to its file's **root** with `grep -m1 -H '^\*\*Root:\*\*' topic/*.md`. The root
  isn't always the file name: `kubernetes.md` is `topic::k8s`, `claude-ai.md` is `topic::claude`, `observability.md` is
  `topic::obs`. Use the root itself, never a guessed tag and never a child tag. Skip the exam guide.
- **Step 5:** skip it.
- **Step 6:** one search term: the selector, then `-is:new`. `weak` still adds `prop:lapses>=1` and order `lapses`.
  Example: `tag:topic::kafka tag:anchor -is:new`.
- **Step 7:** name the deck `#cram-<root>` for a whole topic, `#cram-<root>-anc` for its anchors, and `#cram-anchor`
  for all anchors. Shorten the root if the name would pass 16 characters (`#cram-lchain-anc`). The plan is the scope
  in one line, the card count, the deck name, the search, the order, and the limit. **Limit:** the full count, with no
  300 cap, because the user asked for every card. Above 300, say the drill takes more than one session, that cards
  waiting in the deck miss their normal reviews until they leave it, and that `in <n> batches` splits the drill into
  even decks ([Batches](#batches)). If nothing matches, say so: for anchors, the topic
  has no `anchor` cards yet. Don't loosen the search to fill the deck.
- **Steps 1, 8, and 9** stay as they are.

### Batches

A drill too big for one session can be split into **even batches that share no card**: one filtered deck per batch,
all created in one go, one deck drilled per day. Take this path only when the user asks for it: a number of batches
(`in 3 batches`, `over 3 days`) or a size (`100 per batch`, `100 a day`). `<n> days left` is not a batch request: it
is the time to the exam. Batches work with every kind of drill: tiers, a whole topic, anchors, `weak`.

The split needs no card lists. A card can sit in only one filtered deck at a time, and Anki leaves cards that another
filtered deck holds out of a build. So decks created one after another from the same search each take cards the
earlier ones didn't.

The flow changes like this:

- **Step 7, count:** add `-is:suspended -is:buried -deck:filtered` to each term's count, so the count is what a build
  can pull. If that is lower than the plain count, say how many cards are left out and why. This part is for counting
  only: the decks' searches don't need it.
- **Step 7, sizes:** the total is every match, with no 300 cap. With a number of batches `n`, split the total evenly:
  each batch gets `total // n` cards, and the first `total % n` batches one more (301 in 3: 101, 100, 100). With a
  size, `n` is the total divided by the size, rounded up, and the split is even again (250 at 100 per batch: 84, 83,
  83). If `n` comes to 1, build one deck the normal way. Above 5 batches, say that the last batch's cards miss their
  normal reviews for that many days, and ask whether to go on.
- **Step 7, limits:** with one search term, a batch's limit is its size. With two terms, tier 1 fills the batches
  first: walk the batches in order, give term 1 what is left of tier 1 up to the batch's size, and give term 2 the
  rest of the size. Leave out a term whose limit is 0. Tier 1 of 120 and tier 2 of 180 in 3 batches: batch 1 is
  term 1 with limit 100; batch 2 is term 1 with limit 20 and term 2 with limit 80; batch 3 is term 2 with limit 100.
- **Step 7, names:** `#cram-<slug>-<i>`, numbered from 1, still at most 16 characters: shorten the slug, not the
  number (`#cram-claude-1`, `#cram-k8s-anc-2`).
- **Step 7, names taken:** a batch set is built once. If decks named `#cram-<slug>-<i>` already exist, never rebuild
  or update one of them. Show them with their card counts and ask: delete the old set and build a new one, or cancel.
  Delete only after that answer, then count. A `#cram-<slug>` deck without a number is another drill: its cards are
  out of the count while it holds them, so name it and its `card_count` in the plan.
- **Step 7, plan:** item 4 becomes a **Deck | Terms and limits | Cards** table, one row per batch, with the shared
  search and the order above it.
- **Step 8:** create the decks one at a time, in order, and check each with `filtered_deck_get_info` before the
  next: the order of creation is what keeps the batches apart, so never create them in parallel. When all exist,
  check that their `card_count`s add up to the total. If a call fails, stop there and report which decks exist. If
  any deck has `reschedule: true`, delete every deck of the set and report it.
- **Step 9:** see the batch lines there.

With `weak`, the order is `lapses`, so batch 1 holds the cards failed most and the batches are even in size, not in
difficulty. Say so in the plan.

## 3. Read the rules

Read these sections of [`docs/ANKI_CRAMMING.md`](../../../docs/ANKI_CRAMMING.md) once per conversation, and reuse them
while they're still in your context:

- [Scope Ruthlessly](../../../docs/ANKI_CRAMMING.md#scope-ruthlessly)
- [Bloom's Levels During a Cram](../../../docs/ANKI_CRAMMING.md#blooms-levels-during-a-cram)
- [Phase 4: The Final 48 Hours](../../../docs/ANKI_CRAMMING.md#phase-4-the-final-48-hours)
- [Interview-Specific Adaptations](../../../docs/ANKI_CRAMMING.md#interview-specific-adaptations)

## 4. Find the topics

1. Run `ls topic/`. If the names don't settle it, map files to their roots with
   `grep -m1 -H '^\*\*Root:\*\*' topic/*.md`. Read the **Scope:** and **Related files** of the candidates: a goal
   often spans several files (CKA touches `kubernetes.md`, `kubeadm.md`, `etcd.md`, `helm.md`).
2. **For a named exam or certification**, check the current official exam guide with web search: its domains, their
   weights, and the product version it runs. Say so if you couldn't find it, and go on from what you know.
3. Never invent a tag. If no file covers a topic, say so, offer `/bim-topic <topic>`, and go on with the topics
   that have files, or stop if none do. If an exam objective has no matching tag, name it in the plan (step 7) as a
   gap: there are no cards for it.
4. In one line, tell the user which taxonomy files you used.

## 5. Work out the priorities

Read the knowledge map of each file: the tag lines inside code blocks and their `#` comments, which name the commands,
flags, and concepts each tag covers. For a large file (over about 100 KB, e.g. `linux.md`, `python.md`), list its
areas first with `grep -n '^## ' topic/<file>.md`, choose the areas the goal touches, and read only those.

Sort the tags into three groups, judged against **this goal**:

| Group      | Meaning                                                                                       |
|------------|-----------------------------------------------------------------------------------------------|
| **Tier 1** | What the goal tests most, or what you can't do the task without. Small: the "must know" core. |
| **Tier 2** | Likely to come up; supports tier 1.                                                           |
| **Out**    | Everything else. Not drilled in this deck, and never suspended or changed.                    |

- For an exam: follow the domains and weights of the guide. Heavier domains, and the hands-on tasks within them, go to
  tier 1. Every domain should reach the deck through tier 1 or tier 2.
- For an interview: the fundamentals and trade-offs the role is judged on go to tier 1; the depth around them to tier 2.
- For a project or task: what the task touches directly goes to tier 1; the neighboring areas to tier 2.
- For **Core of the topic**: what you can't work with the subject without goes to tier 1; regular use to tier 2.

**Selectors.** Write each group as a list of `topic::` tags from the files. A tag includes its subtree, the way
Anki's `tag:` search does, so use the broadest tag whose whole subtree belongs in the group. Tier 2 may use a parent of
a tier 1 tag: a card that matches both lands in tier 1, because Anki fills the first search term first.

`bim-revive` follows this step and step 4 to order a topic it brings back for a goal, with no deck built. Keep
both headings as they are.

**Calibrate with counts.** Run `find_notes` (`limit: 1`, read `total`) for each group's search (step 6). If tier 1
holds more than about a third of the cards in scope, or more than 300 cards, it isn't a priority any more: move its
broadest selectors to tier 2. If a group matches no cards, say so: the topic has tags but no cards yet.

## 6. Build the search

**Topics.** Term 1 joins the tier 1 selectors with `or`, each as `tag:topic::<tag>`, inside parentheses. Term 2 does
the same for tier 2. A filtered deck holds at most two search terms, so with two terms Anki pulls tier 1 first, and
tier 2 only fills the limit that's left. With `tier1`, or with fewer than 3 days left, use term 1 only
([`docs/ANKI_CRAMMING.md` › Phase 4: The Final 48 Hours](../../../docs/ANKI_CRAMMING.md#phase-4-the-final-48-hours)).

**Bloom levels.** Choose by the goal's format
([`docs/ANKI_CRAMMING.md` › Bloom's Levels During a Cram](../../../docs/ANKI_CRAMMING.md#blooms-levels-during-a-cram)):

| Format                                                         | Bloom part                                                           |
|----------------------------------------------------------------|----------------------------------------------------------------------|
| Recall-heavy exam (definitions, names, flags, multiple choice) | `(tag:bloom::remember or tag:bloom::understand or tag:bloom::apply)` |
| Hands-on exam (CKAD, CKA, CKS, RHCSA, LFCS)                    | `(tag:bloom::remember or tag:bloom::understand or tag:bloom::apply)` |
| Scenario-based exam or interview (system design, architecture) | none: every level                                                    |
| Core of the topic, project, or refresher                       | none: every level                                                    |

If the format is unclear from the goal, ask with `AskUserQuestion` (recall-heavy / hands-on / scenario or interview).

**Always add:** `-is:new`. A deck that doesn't reschedule can't teach new cards, and the cram docs keep new material
out of the final days.

Anki already leaves suspended and buried cards, and cards in other filtered decks, out of every filtered deck.

**With `weak`**, add `prop:lapses>=1` and use order `lapses` (most lapses first). This follows [`docs/ANKI_CRAMMING.md`
› The 80/20 Review Rule](../../../docs/ANKI_CRAMMING.md#the-8020-review-rule). Otherwise use order `random`.

Example, CKAD (selectors shortened):

```
Term 1: (tag:topic::k8s::workloads::pod or tag:topic::k8s::workloads::deployment or … or tag:topic::helm::lifecycle
        or tag:topic::k8s::network::network-policy)
        (tag:bloom::remember or tag:bloom::understand or tag:bloom::apply) -is:new
Term 2: (tag:topic::k8s::config or tag:topic::k8s::storage or … or tag:topic::docker::images)
        (tag:bloom::remember or tag:bloom::understand or tag:bloom::apply) -is:new
```

## 7. Name, count, and confirm

- **Name:** `#cram-<slug>`, lowercase, at most 16 characters. The `#` matches the user's other hand-made drill decks, and
  the `cram-` part keeps this skill away from them. Make the slug the exam, the goal, or the topic root,
  e.g. `#cram-ckad`, `#cram-kafka`, or `#cram-aws-saa`. Add `-weak` for a weak-card drill if it fits.
- **Name already taken** (check `list_decks`):
  - By a filtered deck: it's probably the same drill from an earlier session. Read its search with
    `filtered_deck_get_info`. If the user only wants to drill again, offer `filtered_deck_rebuild` on it: the same
    priorities, no new work. Otherwise offer to update it in place with its ID.
  - By a regular deck: pick another name. Never touch a regular deck, or any deck whose name doesn't start with
    `#cram-`.
- **Count:** `find_notes` once per search term, reading `total`. Every `xbasic` note has one card, so the note count
  is the card count.
- **No matches:** loosen one part at a time (add tier 2 selectors, drop the Bloom part) and say which part emptied it.

Show the plan:

1. The goal and the format, in one line.
2. The priorities: a **Tier | Why | Tags** table (the why in a few words: the exam domain and its weight, or the
   reason) with the card count per tier, and a one-line summary of what's out.
3. Any gaps: exam objectives with no tag (`/bim-topic <topic> --covers <exam>` adds the leaves), or tags with no
   cards (`bim-write` writes them: "Let's learn <the objective>"). Don't create either here.
4. The deck name, each search term, the order, and the limit. **Limit** (per term): the term's count. Cap the total
   at 300, and when you cap it, say the drill takes more than one session.

Ask with `AskUserQuestion`: **Create** or **Cancel**. If the user types changes in "Other" (move a tag between tiers,
add a topic, drop the Bloom part), apply them, recount, and ask again.

## 8. Create

On **Create**, call `filtered_deck_upsert` with:

- `deck_id`: `0` for a new deck, or the existing `#cram-` deck's ID;
- `name` and `search_terms` (one or two terms, each with `search`, `limit`, `order`);
- `reschedule: false`, always passed explicitly, because the tool's default is `true`;
- `allow_empty: false`, so a search that matches nothing creates no deck.

Then:

1. Check the returned `name`. Anki renames a deck on a name conflict, so tell the user if the name changed.
2. Call `filtered_deck_get_info` on the new deck and check `reschedule: false` and the `card_count`. If `reschedule` is
   `true`, delete the deck at once with `filtered_deck_delete` and report it.
3. If `card_count` is below the count you showed, some cards are held by another filtered deck, which a card can belong
   to only one of at a time. Check the user's other filtered decks with `filtered_deck_get_info`, and name the ones with
   a `card_count` above 0. Don't empty them yourself.

Leave the preview delays (Again, Hard, Good) at Anki's defaults.

## 9. Report

In a few lines:

- The deck name, the card count, and the Bloom levels and tiers it holds.
- **How to drill:**
  - Answer Good when you know a card. Without rescheduling, Good sends it back to its home deck, so the deck empties as
    you go. Again keeps it in the drill.
  - For hands-on exams, type or say the full command before you flip the card.
  - For interviews, say the answer out loud.
- **Keep doing normal reviews.** This deck doesn't replace them. The cram config overrides in [`docs/ANKI_CRAMMING.md` ›
  Phase 2](../../../docs/ANKI_CRAMMING.md#phase-2-deck-configuration-for-cramming) (max interval, desired retention,
  learning steps) go on a cram preset for the `default` deck and shape the normal reviews; this deck doesn't use them.
- **Empty or delete the deck when the session ends.** While a card sits in a filtered deck, it doesn't appear in its
  home deck's due reviews. To drill the same goal again, keep the deck and empty it with `filtered_deck_empty`; next
  time, `filtered_deck_rebuild` refills it from the saved search with the same priorities. When the goal is done,
  delete it with `filtered_deck_delete`, which returns every card home. Offer to do either now or next time.

**For batches**, report one line per deck (name and card count), and replace the last point with these:

- **One deck a day, in order.** Cards answered Again stay in their deck, so finish a batch before the next one.
- **Never rebuild a batch, and don't empty one to refill it.** A finished batch's cards are back home, and a rebuild
  of any deck of the set can pull them again. Delete each deck when it is done, or all of them at the end: offer to.
- **Waiting batches hold their cards.** A card in batch 3 misses its normal reviews until day 3.
- To drill the whole set again later, ask for the batches again: a new split, built from scratch.

Don't offer to sync with AnkiWeb: the user syncs by hand. If a `filtered_deck_*` call fails, say what failed and
don't retry on your own.
