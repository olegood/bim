# Fix Playbook

How `bim-fix` reads its queue: which fix each `meta::` tag asks for, and which path from
[`docs/ANKI_SYSTEM.md` › Changing Cards](../../../../docs/ANKI_SYSTEM.md#changing-cards) applies it (edit + reset,
split, replace). The tags and their meanings are defined in
[`docs/ANKI_SYSTEM.md` › meta:: Tag Taxonomy](../../../../docs/ANKI_SYSTEM.md#meta-tag-taxonomy).

This file holds no card-writing or tagging rules of its own. The new text follows `bim-write`:
[`changing-cards.md`](../../bim-write/references/changing-cards.md) (what each fix does) and
[`card-rules.md`](../../bim-write/references/card-rules.md) (what every card must meet, including the
[Stand-alone test](../../bim-write/references/card-rules.md#stand-alone-test)). New tags follow `bim-tag`'s
[`tag-rules.md`](../../bim-tag/references/tag-rules.md).

## Current tags

| Tag                    | Fix in `changing-cards.md`                                                      | Usual path                 |
|------------------------|---------------------------------------------------------------------------------|----------------------------|
| `meta::needs-split`    | Split                                                                           | split                      |
| `meta::needs-simplify` | Simplify                                                                        | edit + reset               |
| `meta::needs-rewrite`  | Rewrite                                                                         | edit + reset               |
| `meta::needs-context`  | Add context                                                                     | edit + reset               |
| `meta::needs-example`  | Add example                                                                     | edit + reset               |
| `meta::ambiguous`      | Disambiguate                                                                    | edit + reset               |
| `meta::needs-layout`   | Fix layout                                                                      | edit + reset               |
| `meta::not-sure`       | Check a fact                                                                    | edit + reset               |
| `meta::needs-source`   | Find source                                                                     | tags only, or edit + reset |
| `meta::needs-review`   | None fixed: show the card with its stats (`cards_stats` if useful), ask (below) | any                        |

- **`needs-review`** has no fixed fix. Before proposing anything, give a one-line diagnosis (wording, a missing
  prerequisite, a wrong Bloom's level, low value) and ask the user whether it matches what they meant. A missing
  prerequisite is new cards, not a fix: suggest writing them with `bim-write` ("Let's learn <the foundation>").
- **Not worth fixing**, or a fact that can't be verified: follow `changing-cards.md` (soft delete, or keep the tag).

## Tags that come from a pair

`bim-check` also adds `needs-context` to a card that is confused with a look-alike (a leech, by the
[Leech Protocol](../../../../docs/ANKI_SYSTEM.md#leech-protocol)), and `needs-split` to a card that holds another
card's fact. The tag can't name the other card, so before drafting a TO BE for either tag, look the note's closest
cards up, from the repo root:

```bash
python3 .claude/skills/bim-check/scripts/anki_health.py --like <note ID>
```

It is read-only and lists up to five cards from `default` with what each shares with the note and the words that
differ between the two questions. Read the close ones with `notes_info`, then:

- **`needs-context`**: when a listed card asks a near-identical question, the new front states what sets this card
  apart from that one, and WHY names the other note. With no close card, the missing context is the setting or a
  term, as usual.
- **`needs-split`**: when a listed card already asks one of the facts (`its answer is part of this note's answer`),
  the split doesn't write that fact again. Say in WHY which existing note covers it.

## New cards of a split or a replace

A split and a replace add notes, and a note is added only when no card in Anki tests its fact yet. Before showing
the TO BE, write the new cards to a file in the scratchpad and compare them with the deck, as `bim-write` does for a
batch ([`overlap.md` › Run the script](../../bim-write/references/overlap.md#2-run-the-script)):

```bash
python3 .claude/skills/bim-check/scripts/anki_health.py --drafts <scratchpad>/drafts.json
```

The note being fixed is in the deck, so it shows up as close to its own new cards: leave it out of the judgment.
Read the other close notes and judge each pair under `bim-check`'s
[pair rules](../../bim-check/references/pair-rules.md):

- **A note already tests the fact** of a new card: leave that card out of the TO BE, and say in WHY which note covers
  it. A split that leaves one card this way is an edit, or a soft delete when no fact is left.
- **A look-alike**: the new card's front states what sets it apart from that note.
- **The existing note is the weaker card**: don't change it here. Name it in the report for `/bim-check nid:<id>`.

## Legacy tags

Read each as the closest current tag, and say which one in WHY.

| Legacy tag           | Read as                                                                       |
|----------------------|-------------------------------------------------------------------------------|
| `meta::error`        | Find the error: a wrong fact is `not-sure`, broken HTML is `needs-layout`     |
| `meta::experimental` | `needs-review`: keep and rewrite it, or propose `delete-candidate::low-value` |
| `meta::needs-cloze`  | `needs-rewrite` as a Q/A card (the system has no cloze cards)                 |
| `meta::needs-extra`  | `needs-example` or `needs-context`, whichever the card lacks                  |

## Unknown tags

A `meta::` tag that the taxonomy doesn't list is a typo or a tag the user invented on the spot.

1. **Typo**: the closest listed tag by spelling (`meta::needs-simplfy` → `meta::needs-simplify`). Treat it as that tag.
2. **Invented**: read the words for intent (`meta::too-long` → `needs-simplify` or `needs-split`;
   `meta::outdated` → `needs-rewrite` with the current version, or `delete-candidate::obsolete`;
   `meta::confusing` → `ambiguous` or `needs-context`). Check the guess against the card itself.
3. Say the interpretation in WHY: "`meta::too-long` read as `needs-split`: the answer holds two facts."
4. If the user skips the note, offer to replace the unknown tag with the listed one, so the queue stays searchable.

## Cloze and other non-`xbasic` notes

A cloze note (`xcloze`, `Cloze`) or any other non-`xbasic` note is never edited in place, whatever its `meta::` tag
says, and its note type can't be changed (`change_note_type` is blocked). Instead:

1. **Ask first** whether the user wants to keep the fact. Show the AS IS (every field, including `Description` or
   `Extra`, plus the tags) and give the fact in one plain sentence.
2. **Keep it**: draft the `xbasic` cards under
   [`changing-cards.md` › Cloze and other non-`xbasic` notes](../../bim-write/references/changing-cards.md#cloze-and-other-non-xbasic-notes),
   show them as `TO BE <n>` blocks, refine them with the user, then follow the replace path: add the new notes to
   `default`, and soft-delete the original as `meta::delete-candidate::superseded`.
3. **Drop it**: soft-delete the original with the reason that fits (`low-value`, `obsolete`, `wrong`).

The same holds when `bim-check` flags a non-`xbasic` note in `default`.

## Legacy cards moving into `default`

A card from `~~`, `gms`, or `bookbox` enters `default` only when it meets the rules there
([`docs/ANKI_SYSTEM.md` › Changing Cards](../../../../docs/ANKI_SYSTEM.md#changing-cards)):

- **Note type**: an `xbasic` note keeps its note ID. Any other note type follows
  [Cloze and other non-`xbasic` notes](#cloze-and-other-non-xbasic-notes): the new `xbasic` cards go to `default`, and
  the original never moves.
- **Tags**: choose `topic::`, `source::`, and `bloom::` under
  [`tag-rules.md` › Choose the tags](../../bim-tag/references/tag-rules.md#choose-the-tags), and keep
  [the tags that stay](../../bim-tag/references/tag-rules.md#tags-that-stay) (a legacy deck path such as
  `~~::#javase::OCP17::…` is listed in TO BE and kept unless the user says to drop it). With no `source::` tag, ask
  the user for the source; if they don't know it, the card stays in its deck with `meta::needs-source`.
- **Scheduling**: a change to Front or Back resets the card (it starts again as new); a move alone keeps its interval
  and due date. A suspended card stays suspended unless the user chooses to unsuspend it.
