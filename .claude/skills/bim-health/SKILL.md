---
name: bim-health
description: >
  Check the health of the Anki cards in the default deck and propose fixes: missing or unknown tags, duplicates and look-alike cards, leeches, and cards that break the card rules (pre lines over 35 characters, &nbsp;, Markdown, long questions or answers, more than one fact, ambiguous questions). Proposes meta:: tags, after approval, so bim-groom can fix the cards; never edits card text. Use when the user asks for a health check, an audit, a collection checkup, duplicate or similar cards, missing tags, cards that break the rules, or the monthly maintenance pass.
argument-hint: "[anki search query, default deck:default]"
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
  version: "1.2.0"
---

# BIM Health

Find what is wrong with the cards in Anki, and turn each finding into a proposal: usually a `meta::` tag that puts the
card in `bim-groom`'s queue. Work through the Anki MCP tools (`mcp__anki__*`) and this skill's script.

This skill **diagnoses; it doesn't treat**. It never changes a note's fields, note type, deck, or scheduling. The only
changes it makes, each after the user approves it, are `meta::` tags (the maintenance queue) and the soft delete of a
duplicate ([`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../docs/ANKI_SYSTEM.md#deleting-cards)). **Never delete a
note**. Everything else goes to the skill that owns it:

- the card text → `meta::` tag now, then `/bim-groom`, which writes the fix under `bim-flashcards`' rules;
- `topic::`, `bloom::`, and priority tags → `/bim-retag nid:<ids>`;
- a missing taxonomy leaf → `/bim-taxonomy`;
- missing foundation cards (a leech's missing prerequisite) → `bim-flashcards`.

`topic/` and `docs/` are read-only reference material. Never edit them while using this skill.

## 1. Check Anki

Do this first: don't read files, run scripts, or ask questions until it passes. Call `list_decks`. The `mcp__anki__*`
tools may be deferred, so load them with ToolSearch first. Calling one also retries a server that failed to connect
when the session started.

- **It answers:** go on.
- **The tools are missing or the call fails:** probe the port with
  `curl -s -o /dev/null -m 2 -w '%{http_code}' http://127.0.0.1:3141/`.
  - `000` (nothing is listening): Anki is closed. Say "Start Anki to run a health check (see `docs/ANKI_MCP.md`)"
    and stop.
  - Any other code: Anki is running, but this session isn't connected to it. Say "Anki is running, but the `anki` MCP
    server isn't connected: reconnect it from `/mcp`, then try again" and stop.

## 2. Run the script

The scope is `deck:default` unless `$ARGUMENTS` or the user's message gives another Anki search. Legacy decks are out
of scope by default: their cards join `bim-groom`'s queue when the user tags them by hand.

From the repo root:

```bash
python3 .claude/skills/bim-health/scripts/anki_health.py --query '<scope>' --json <scratchpad>/health.json
```

The script is read-only and takes a few seconds for the whole deck. It checks every note in the scope against the
system rules (required tags, defined `topic::` tags, known `meta::` tags, the soft-delete state, the note type) and the
mechanical card rules (`<pre>` lines, `&nbsp;`, Markdown, cloze syntax, empty fields, long questions and answers). It
also lists exact duplicates, cards that share most of their words with a card on the same topic (`similar`), leeches,
and stale `meta::` tags. Each check has a severity: `error` breaks a system rule, `warn` a card rule, `info` is a candidate for a
closer look.

Show the user the script's summary (counts per check, worst first) and say which checks you will look at closely. Read
the JSON file for the note IDs and details.

**At most 25 notes per run.** One run proposes tag changes for no more than 25 notes, so the review stays short. Fill
the 25 in this order: `error` checks, then leeches, then `warn` checks, then the other `info` checks. Judge notes in
that order and stop once 25 proposals are ready; say how many findings are left for the next run. Duplicate soft
deletes count toward the 25.

## 3. Look closer

The script flags; you judge. Read the rules once per conversation:
[`card-rules.md`](../bim-flashcards/references/card-rules.md) and
[`docs/ANKI_SYSTEM.md`](../../../docs/ANKI_SYSTEM.md) (`meta::` Tag Taxonomy, Leech Protocol, Deleting Cards). Then read
the flagged notes with `notes_info` and decide one note at a time:

- **`similar`** pairs: read both cards. A **duplicate** tests the same fact (keep the better card, propose the other as
  `meta::delete-candidate::duplicate`). A **look-alike** tests a different fact in near-identical words, so the two
  get confused in review (`meta::needs-context` on the card whose front doesn't say what sets it apart). Parallel cards
  that already state their difference clearly ("for Groovy" vs "for Kotlin") are fine: drop the finding.
- **`long-answer`**: more than one fact is `meta::needs-split`; one fact in too many words is `meta::needs-simplify`;
  a list the user asked for (an enumeration card) is fine.
- **`long-question`**: a front that asks two things is `meta::needs-split`; one that says more than the answer needs
  is `meta::needs-simplify`. A front that needs its length to stand alone is fine: drop the finding.
- **`leech`**: follow the Leech Protocol to choose the tag. A missing prerequisite gets no tag: recommend writing the
  foundation cards with `bim-flashcards` ("Let's learn <the foundation>").
- **Scope runs** (when the user asks for a review of a topic, not only the script's findings): read up to 25 notes in
  the scope and judge each against the card rules: one fact, an unambiguous question, the answer not given away on the
  front, enough context to survive a mixed review (the card rules'
  [Stand-alone test](../bim-flashcards/references/card-rules.md#stand-alone-test)), a `bloom::` level that matches the
  question. Propose the matching `meta::` tag.

Never guess from keywords across a batch. A finding you can't settle from the card's text alone gets
`meta::needs-review` with a reason, or is left out.

## 4. Map findings to proposals

| Finding                                                            | Proposal                                                                                         |
|--------------------------------------------------------------------|--------------------------------------------------------------------------------------------------|
| `pre-too-long`, `nbsp`, `markdown`, `cloze-syntax`                 | Add `meta::needs-layout`                                                                         |
| `empty-field`                                                      | Add `meta::needs-rewrite`                                                                        |
| `missing-source`                                                   | Add `meta::needs-source`; never invent the source                                                |
| `meta-unknown` with a clear closest match                          | Replace the tag with the closest one                                                             |
| `meta-unknown` with no clear match                                 | Name the intent you infer and the tag that expresses it; the user decides                        |
| `missing-topic`, `too-many-topics`, `bloom-count`, `bloom-unknown` | Recommend `/bim-retag nid:<ids>` (it is user-invoked); change nothing here                       |
| `topic-undefined`                                                  | Recommend `/bim-retag nid:<ids>`, or `/bim-taxonomy` when the topic file lacks a needed leaf     |
| `priority-tag`                                                     | Recommend `/bim-retag nid:<ids>`: it removes the tag (cards carry no priority)                   |
| `note-type`                                                        | Add `meta::needs-rewrite`; `bim-groom` asks whether to keep the fact, then writes `xbasic` cards |
| `delete-not-parked`, `delete-multi-reason`                         | Finish the soft delete (red flag, suspend) or keep one reason, as the user decides               |
| `delete-anchor`                                                    | List on its own and ask: keep the `anchor`, or confirm the deletion separately                   |
| Confirmed duplicate                                                | Soft-delete the weaker card as `meta::delete-candidate::duplicate`                               |
| `stale-meta`, `meta-legacy`                                        | Report only: these cards are already in `bim-groom`'s queue                                      |

Keep every other tag on the note. Never add or remove `anchor`. A note can get more than one `meta::` tag when it has
more than one problem, but prefer the single tag that covers the main one.

## 5. Preview and confirm

These are tag-only changes: follow `bim-retag`'s
[Change tags on existing notes › Preview and confirm](../bim-retag/references/tag-rules.md#preview-and-confirm), with
a **Finding** column after the Front. Keep [the tags that stay](../bim-retag/references/tag-rules.md#tags-that-stay);
never add or remove `anchor`.

List soft-delete proposals in a separate table with the reason and the note it duplicates; an `anchor` note is listed
on its own. Below the tables, list the recommendations for other skills (`/bim-retag`, `/bim-taxonomy`,
`bim-flashcards`) with the exact note IDs. They are part of the report, not of the question.

## 6. Apply

- Tags: [`tag-rules.md` › Apply](../bim-retag/references/tag-rules.md#apply) (`tag_batch`, the parent-tag rule, stop on
  failure).
- Soft deletes: steps 2–4 of
  [`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../docs/ANKI_SYSTEM.md#deleting-cards) (tag, red flag, suspend).

## 7. Report

In two or three lines: notes checked, tags added and removed, notes soft-deleted. Then name the next steps, each with
its command: `/bim-groom` for the new `meta::` tags (give the search, for example `tag:meta::needs-layout`), and the
`/bim-retag`, `/bim-taxonomy`, and `bim-flashcards` recommendations with their note IDs. Don't offer to sync with
AnkiWeb: the user syncs by hand.
