---
name: bim-check
description: >
  Check the health of the Anki cards in the default deck and propose fixes: missing or unknown tags, duplicates and look-alike cards, leeches, and cards that break the card rules (pre lines over 35 characters, &nbsp;, Markdown, long questions or answers, more than one fact, ambiguous questions). Proposes meta:: tags, after approval, so bim-fix can fix the cards; never edits card text. Use when the user asks for a health check, an audit, a collection checkup, duplicate or similar cards, missing tags, or cards that break the rules. The weekly and the monthly routine (bim-routine) start it for their check steps.
argument-hint: "[anki search query, default deck:default]"
effort: high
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
  version: "1.5.5"
---

# BIM Check

Find what is wrong with the cards in Anki, and turn each finding into a proposal: usually a `meta::` tag that puts the
card in `bim-fix`'s queue. Work through the Anki MCP tools (`mcp__anki__*`) and this skill's script.

This skill **diagnoses; it doesn't treat**. It never changes a note's fields, note type, deck, or scheduling. The only
changes it makes, each after the user approves it, are `meta::` tags (the maintenance queue) and the soft delete of a
duplicate ([`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../docs/ANKI_SYSTEM.md#deleting-cards)). **Never delete a
note**. Everything else goes to the skill that owns it:

- the card text → `meta::` tag now, then `/bim-fix`, which writes the fix under `bim-write`'s rules;
- `topic::` and `bloom::` tags → `/bim-tag nid:<ids>`;
- a missing taxonomy leaf → `/bim-topic`;
- missing foundation cards (a leech's missing prerequisite) → `bim-write`.

`topic/` and `docs/` are read-only reference material. Never edit them while using this skill.

## 1. Check Anki

!`python3 ${CLAUDE_PROJECT_DIR}/scripts/anki_mcp.py check --for "run a health check"`

Do what the `Next:` line above says before anything else: don't read files, run scripts, or ask questions until it
says go on. Every skill that needs Anki runs this same check
([`docs/ANKI_MCP.md` › How the skills check](../../../docs/ANKI_MCP.md#how-the-skills-check)). If no `ANKI` line
appears above, run `python3 scripts/anki_mcp.py check --for "run a health check"` from the repo root and follow
its output.

## 2. Run the script

The scope is `deck:default` unless `$ARGUMENTS` or the user's message gives another Anki search. Other decks are out
of scope by default: their cards join `bim-fix`'s queue when the user tags them by hand.

From the repo root:

```bash
python3 .claude/skills/bim-check/scripts/anki_health.py --query '<scope>' --json <scratchpad>/health.json
```

The script is read-only and takes a few seconds for the whole deck. It checks every note in the scope against the
system rules (required tags, defined `topic::` tags, known `meta::` tags, the soft-delete state, the note type) and the
mechanical card rules (`<pre>` lines, `&nbsp;`, Markdown, cloze syntax, empty fields, long questions and answers). It
also lists leeches and stale `meta::` tags. Each check has a severity: `error` breaks a system rule, `warn` a card
rule, `info` is a candidate for a closer look.

Four **pair checks** compare each note in the scope with every note in `deck:default`, whatever its topic, so a
narrow scope such as `tag:leech` still finds a twin elsewhere in the deck:

- `duplicate-exact`: the same question text.
- `same-answer`: the same answer and a similar question, so likely the same fact asked twice.
- `subset`: a card whose fact sits inside a larger card that asks for several things. Both cards are listed.
- `look-alike`: two cards that share most of their words and ask about different things.

For each leech, `leech-look-alike` lists up to three cards whose question resembles the leech's. Each pair finding
names the other note (`other` in the JSON), how alike the two are, and the words each question has that the other
lacks. The surest pairs come first. Notes already tagged `meta::delete-candidate` are left out of the pair checks.

Show the user the script's summary (counts per check, worst first) and say which checks you will look at closely. Read
the JSON file for the note IDs and details.

The script has two more modes, which other skills run and this one doesn't: `--like <note ID>` (`bim-fix`, the cards
closest to one note) and `--drafts <file>` (`bim-write`, `bim-fix`, and `bim-review`, cards that are not in Anki
yet against the deck, before they are added). With `--drafts`, `--suspended` also lists the suspended notes on the
drafts' tags, which `bim-write` offers to bring back.

**At most 25 notes per run.** One run proposes tag changes for no more than 25 notes, so the review stays short. Fill
the 25 in this order: `error` checks, then leeches, then `warn` checks, then the other `info` checks. Judge notes in
that order and stop once 25 proposals are ready; say how many findings are left for the next run. Duplicate soft
deletes count toward the 25.

## 3. Look closer

The script flags; you judge. Read the rules once per conversation:
[`card-rules.md`](../bim-write/references/card-rules.md), [`references/pair-rules.md`](references/pair-rules.md) (how
to judge two cards against each other, and which of two is the better one), and
[`docs/ANKI_SYSTEM.md`](../../../docs/ANKI_SYSTEM.md) (`meta::` Tag Taxonomy, Leech Protocol, Deleting Cards). Then read
the flagged notes with `notes_info` and decide one note at a time:

- **`duplicate-exact`** and **`same-answer`** pairs: judge them under
  [pair-rules › The same fact](references/pair-rules.md#the-same-fact). For a duplicate, keep
  [the better card](references/pair-rules.md#which-card-is-the-better-one) and propose the other as
  `meta::delete-candidate::duplicate`. Two different facts are fine: drop the finding. When the kept card should
  also carry the other card's topic, recommend `/bim-tag nid:<id>`.
- **`subset`** pairs: judge them under
  [pair-rules › One card holds the other](references/pair-rules.md#one-card-holds-the-other). A larger card with
  several facts gets `meta::needs-split`, and the smaller card stays. A smaller card that one larger fact fully
  covers is proposed as `meta::delete-candidate::duplicate`. A card that only builds on a shorter one asks a
  different question: drop the finding.
- **`look-alike`** pairs: judge them under [pair-rules › Look-alikes](references/pair-rules.md#look-alikes). A
  confirmed look-alike gets `meta::needs-context` on the card whose front doesn't say what sets it apart. Parallel
  cards that already state their difference clearly are fine: drop the finding.
- **`long-answer`**: more than one fact is `meta::needs-split`; one fact in too many words is `meta::needs-simplify`;
  a list the user asked for (an enumeration card) is fine.
- **`long-question`**: a front that asks two things is `meta::needs-split`; one that says more than the answer needs
  is `meta::needs-simplify`. A front that needs its length to stand alone is fine: drop the finding.
- **`leech`**: follow the Leech Protocol to choose the tag. A missing prerequisite gets no tag: recommend writing the
  foundation cards with `bim-write` ("Let's learn <the foundation>").
- **`leech-look-alike`**: read the leech and the cards listed for it. When the leech is being confused with one of
  them (the two questions read alike and the difference is easy to miss), the cause is **interference**: propose
  `meta::needs-context` on the leech and name the other note in the Finding column. Tag the other card too only
  when its front doesn't state the difference either, and say that it would be reset as well. A leech with no
  `leech-look-alike` finding, or with look-alikes it is clearly told apart from, has another cause: go on with the
  rest of the Leech Protocol.
- **Scope runs** (when the user asks for a review of a topic, not only the script's findings): read up to 25 notes in
  the scope and judge each against the card rules: one fact, an unambiguous question, the answer not given away on the
  front, enough context to survive a mixed review (the card rules'
  [Stand-alone test](../bim-write/references/card-rules.md#stand-alone-test)), a hint that adds something
  ([Hints](../bim-write/references/card-rules.md#hints); one that repeats the card is `meta::needs-simplify`).
  Propose the matching `meta::` tag.
  A `bloom::` level that doesn't match the question has no `meta::` tag: recommend `/bim-tag nid:<ids>`, as for
  every `topic::` or `bloom::` finding.

Never guess from keywords across a batch. A finding you can't settle from the card's text alone gets
`meta::needs-review` with a reason, or is left out.

## 4. Map findings to proposals

| Finding                                                            | Proposal                                                                                       |
|--------------------------------------------------------------------|------------------------------------------------------------------------------------------------|
| `pre-too-long`, `nbsp`, `markdown`, `cloze-syntax`                 | Add `meta::needs-layout`                                                                       |
| `empty-field`                                                      | Add `meta::needs-rewrite`                                                                      |
| `meta-unknown` with a clear closest match                          | Replace the tag with the closest one                                                           |
| `meta-unknown` with no clear match                                 | Name the intent you infer and the tag that expresses it; the user decides                      |
| `missing-topic`, `too-many-topics`, `bloom-count`, `bloom-unknown` | Recommend `/bim-tag nid:<ids>` (it is user-invoked); change nothing here                       |
| `topic-undefined`                                                  | Recommend `/bim-tag nid:<ids>`, or `/bim-topic` when the topic file lacks a needed leaf        |
| `note-type`                                                        | Add `meta::needs-rewrite`; `bim-fix` asks whether to keep the fact, then writes `xbasic` cards |
| `delete-not-parked`, `delete-multi-reason`                         | Finish the soft delete (red flag, suspend) or keep one reason, as the user decides             |
| `delete-anchor`                                                    | List on its own and ask: keep the `anchor`, or confirm the deletion separately                 |
| Confirmed duplicate (`duplicate-exact`, `same-answer`)             | Soft-delete the weaker card as `meta::delete-candidate::duplicate`                             |
| `subset`: the larger card holds several facts                      | Add `meta::needs-split` to the larger card; the smaller card stays                             |
| `subset`: the larger card is one fact that covers the smaller      | Soft-delete the smaller card as `meta::delete-candidate::duplicate`                            |
| Confirmed look-alike, or a leech confused with a look-alike        | Add `meta::needs-context` to the card whose front doesn't say what sets it apart (the leech)   |
| `stale-meta`                                                       | Report only: these cards are already in `bim-fix`'s queue                                      |

Keep every other tag on the note. Never add or remove `anchor`. A note can get more than one `meta::` tag when it has
more than one problem, but prefer the single tag that covers the main one.

## 5. Preview and confirm

These are tag-only changes: follow `bim-tag`'s
[Change tags on existing notes › Preview and confirm](../bim-tag/references/tag-rules.md#preview-and-confirm), with
a **Finding** column after the Front. Keep [the tags that stay](../bim-tag/references/tag-rules.md#tags-that-stay);
never add or remove `anchor`.

List soft-delete proposals in a separate table with the reason and the note it duplicates; an `anchor` note is listed
on its own. Below the tables, list the recommendations for other skills (`/bim-tag`, `/bim-topic`,
`bim-write`) with the exact note IDs. They are part of the report, not of the question.

## 6. Apply

- Tags: [`tag-rules.md` › Apply](../bim-tag/references/tag-rules.md#apply) (`tag_batch`, the parent-tag rule, stop on
  failure).
- Soft deletes: steps 2–4 of
  [`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../docs/ANKI_SYSTEM.md#deleting-cards) (tag, red flag, suspend).

## 7. Report

In two or three lines: notes checked, tags added and removed, notes soft-deleted. Then name the next steps, each with
its command: `/bim-fix` for the new `meta::` tags (give the search, for example `tag:meta::needs-layout`), and the
`/bim-tag`, `/bim-topic`, and `bim-write` recommendations with their note IDs. For a `meta::needs-context` or
`meta::needs-split` that came from a pair, give `/bim-fix nid:<id>` and name the other note: the tag can't carry it,
and `bim-fix` finds the pair again with this skill's script (`--like <note ID>`). Don't offer to sync with AnkiWeb:
the user syncs by hand.
