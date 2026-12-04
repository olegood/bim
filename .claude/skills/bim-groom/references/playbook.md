# Groom Playbook

What each `meta::` tag asks for, and how `bim-groom` answers it. The tags and their meanings are defined in
[`docs/ANKI_SYSTEM.md` › meta:: Tag Taxonomy](../../../../docs/ANKI_SYSTEM.md#meta-tag-taxonomy); the card rules every
TO BE must meet are in [`card-rules.md`](../../bim-flashcards/references/card-rules.md), including its
[Stand-alone test](../../bim-flashcards/references/card-rules.md#stand-alone-test). The path names (edit + reset,
split, replace) are the rows of
[`docs/ANKI_SYSTEM.md` › Changing Cards](../../../../docs/ANKI_SYSTEM.md#changing-cards).

## Current tags

| Tag                    | What to do                                                                                        | Usual path                 |
|------------------------|---------------------------------------------------------------------------------------------------|----------------------------|
| `meta::needs-split`    | One atomic card per fact; each carries its own context (Stand-alone test)                         | split                      |
| `meta::needs-simplify` | Cut every word that doesn't change the meaning; plain words; keep the context                     | edit + reset               |
| `meta::needs-rewrite`  | Work out what the card is trying to test, then write it again from the card rules                 | edit + reset               |
| `meta::needs-context`  | Make it pass the Stand-alone test: name the setting, explain terms, set it apart                  | edit + reset               |
| `meta::needs-example`  | Add the smallest concrete example (a command, a value, a snippet in `<pre>`) to the back or front | edit + reset               |
| `meta::ambiguous`      | List the defensible answers; narrow the front until exactly one is right                          | edit + reset               |
| `meta::needs-layout`   | `<code>` / `<pre>` instead of Markdown, `<pre>` lines ≤ 35 characters, no `&nbsp;`                | edit + reset               |
| `meta::not-sure`       | Check the claim against the official docs; correct it if wrong, cite the page in WHY              | edit + reset               |
| `meta::needs-source`   | Find the source that supports the claim; propose the `source::` tag (an established slug)         | tags only, or edit + reset |
| `meta::needs-review`   | Show the card with its stats (`cards_stats` if useful) and ask what bothered the user             | any                        |

- **Accuracy tags** (`not-sure`, `needs-source`): verify on the web against the product's official documentation, not
  memory. Name the page and the version in WHY. If you can't verify the claim, say so and keep the tag; never present
  a guess as checked. If the card is wrong and not worth fixing, propose the soft delete as
  `meta::delete-candidate::wrong` instead of a TO BE.
- **`needs-review`** has no fixed fix. Before proposing anything, give a one-line diagnosis (wording, a missing
  prerequisite, a wrong Bloom's level, low value) and ask the user whether it matches what they meant.
- **Not worth fixing** (trivial, outgrown, obsolete): propose the soft delete with the matching
  `meta::delete-candidate::<reason>` instead of a TO BE.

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

Q/A on `xbasic` is the only card type the system keeps, so a cloze note (`xcloze`, `Cloze`) or any other note type is
never edited in place, whatever its `meta::` tag says. Its note type can't be changed either (`change_note_type` is
blocked). Instead:

1. **Ask first** whether the user wants to keep the fact in memory. Show the AS IS (every field, including
   `Description` or `Extra`, plus the tags) and give the fact in one plain sentence.
2. **Keep it**: write the fact as `xbasic` Q/A cards under the card rules. Each cloze deletion that tests a separate
   fact becomes its own card; the deletion's hint (`{{c1::answer::hint}}`) and an `Extra` / `Description` field are
   material for context on the front or a bracketed hint on the back, not text to copy. Show them as `TO BE <n>` blocks,
   refine them with the user, then follow the replace path: add the new notes to `default`, and soft-delete the
   original as `meta::delete-candidate::superseded`. A deletion leans on the sentence around it, so each new front
   states that context itself and passes the Stand-alone test.
3. **Drop it**: soft-delete the original with the reason that fits (`low-value`, `obsolete`, `wrong`).

The same holds when `bim-health` flags a non-`xbasic` note in `default`.

## Legacy cards moving into `default`

A card from `~~`, `gms`, or `bookbox` enters `default` only when it meets the rules there
([`docs/ANKI_SYSTEM.md` › Changing Cards](../../../../docs/ANKI_SYSTEM.md#changing-cards)):

- **Note type**: an `xbasic` note keeps its note ID. Any other note type follows
  [Cloze and other non-`xbasic` notes](#cloze-and-other-non-xbasic-notes): the new `xbasic` cards go to `default`, and
  the original never moves.
- **Tags**: pick `topic::` and `bloom::` from the taxonomy files, the way `bim-retag` does in Reassign mode: read the
  1–3 matching files in `topic/`, use only tags they define, and take `bloom::` from the card's real demand. Keep an
  existing `source::` tag. With none, ask the user for the source; if they don't know it, the card stays in its deck
  with `meta::needs-source`.
- **Other tags** (a legacy deck path such as `~~::#javase::OCP17::…`): list them in TO BE and keep them unless the
  user says to drop them.
- **Scheduling**: a change to Front or Back resets the card (it starts again as new); a move alone keeps its interval
  and due date. A suspended card stays suspended unless the user
  chooses to unsuspend it.
