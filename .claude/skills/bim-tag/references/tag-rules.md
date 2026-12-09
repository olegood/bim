# Tag Rules

The one home for how cards get their tags: which taxonomy to read, how to choose `topic::`, `source::`, and `bloom::`,
which tags never change, and how a tag change on a note already in Anki is previewed and applied. `bim-tag` follows
all of it. The other skills follow the sections they need instead of keeping their own copy:

| Skill        | Sections                                                                               |
|--------------|----------------------------------------------------------------------------------------|
| `bim-write`  | [Find the taxonomy](#find-the-taxonomy), [Choose the tags](#choose-the-tags)           |
|              | (with [A missing leaf](#a-missing-leaf): it is the one skill that adds the leaf)       |
| `bim-fix`    | All, for the tags of a split, a replacement, or a legacy card moving into `default`    |
| `bim-check`  | [Change tags on existing notes](#change-tags-on-existing-notes), for its `meta::` tags |
| `bim-anchor` | The same section, for its `meta::` tags and the `anchor` tags the user lets go         |
| `bim-retire` | The same section, for `meta::not-sure` and the tag of its soft deletes                 |
| `bim-tag`    | All                                                                                    |

The vocabulary itself is defined in [`docs/ANKI_SYSTEM.md` › Required Tag
Namespaces](../../../../docs/ANKI_SYSTEM.md#required-tag-namespaces) (the `source::` patterns and established slugs)
and [`docs/ANKI_BLOOMS.md` › Tagging Rules](../../../../docs/ANKI_BLOOMS.md#tagging-rules) (how to pick the `bloom::`
level).

## Find the taxonomy

`topic/` holds one Markdown taxonomy per technology or domain (`git.md`, `kafka.md`, `fastapi.md`, …). Choose the files
from what the cards are actually about. Don't load all of them.

1. List the file names: `ls topic/`. The names usually identify the domain straight away.
2. If the name alone doesn't settle it (synonyms, umbrella topics like `kubernetes.md` vs `kind.md`, or concepts with
   no obvious file), map each file to its tag root, and read the **Scope:** lines when roots look alike:
   ```bash
   grep -m1 -H '^\*\*Root:\*\*' topic/*.md
   ```
   Every file has exactly one root, and no two files share one.
3. Read the 1–3 best-matching files in full, including **Bloom's Guidance**. **Related files** lists only ownership
   boundaries: which neighboring file owns which facts. When the material crosses into a neighboring domain (FastAPI +
   Pydantic, Kubernetes + Helm), read that file too and tag each card under the file the entry says owns the fact.
4. Read [`docs/ANKI_SYSTEM.md` › Required Tag Namespaces](../../../../docs/ANKI_SYSTEM.md#required-tag-namespaces).
5. Tell the user in one line which taxonomy files you used, e.g. *"Taxonomy: `topic/git.md`"*.

**Once per conversation.** A session usually stays on one topic. If the matching files and `docs/ANKI_SYSTEM.md` were
already read in full earlier in this conversation, use them as they are for the next batch or run: don't list, grep, or
read them again. Look up and read again only when:

- the material moves to a domain that the files you read don't cover (then read just the new file);
- a file you read has changed since, for example after `/bim-topic` or an edit by the user (a leaf you added
  yourself under [A missing leaf](#a-missing-leaf) needs no new read);
- the earlier read is no longer in your context, for example after the conversation was summarized. A summary or a
  remembered tag is not enough: tags must come from the file itself.

**If no taxonomy fits**, say so plainly and offer to create one with `/bim-topic <topic>`. Don't make up `topic::`
tags: a guessed tag looks valid but silently breaks the user's hierarchy. For new cards the user wants now, use the
closest existing tag only if it truly covers the material, and say that you did. For notes already in Anki, leave
their tags unchanged and flag them.

## Choose the tags

Decide each card's tags one card at a time, from what its Front and Back actually say. Don't guess from keywords across
the batch.

- **`topic::`**: 1–3 tags, only as many as genuinely fit. One precise tag beats three loose ones. Use only tags that
  appear in the files you read. A card broader than the deepest leaf takes the parent tag that exists, never a new
  leaf. A card narrower than every tag that fits is [a missing leaf](#a-missing-leaf).
- **`source::`**: exactly where the knowledge came from.
  - If the user supplies a fully formed `source::…` tag (or `Source: source::…`), apply it **verbatim** to every card
    in the batch, without remapping or reformatting.
  - Otherwise pick the most accurate source per card from the patterns in `docs/ANKI_SYSTEM.md`. For official
    documentation, use the established `source::docs::` slug when the doc lists one for the product, else the
    product's short lowercase name (`source::docs::kafka`). A second spelling for the same docs splits the user's
    searches.
  - On a note already in Anki, never invent a source: a note without one stays without one and is flagged
    (`meta::needs-source`).
  - The source lives only in the tag: never a `Source:` line on the card.
- **`bloom::`**: exactly one, the primary cognitive demand of the question
  ([`docs/ANKI_BLOOMS.md` › Tagging Rules](../../../../docs/ANKI_BLOOMS.md#tagging-rules)). On a first pass most cards
  are `bloom::remember` or `bloom::understand`; use `apply`, `analyze`, and `evaluate` sparingly. The level follows the
  question: a deeper understanding gets a new card, not a retagged old one.
- **No priority tags**: never add a priority tag. Cards carry no priority; `bim-cram` works it out per goal.

### A missing leaf

A file owns the fact, but none of its tags covers it: the card is narrower than the deepest tag that fits, and that
tag's comment doesn't name the card's content. Don't make the tag up, and don't settle for the parent without a word.
A tag exists only once it is in its file, so until then the card carries the parent tag.

Check the leaf against `bim-topic`'s
[Add one leaf to an existing file](../../bim-topic/SKILL.md#add-one-leaf-to-an-existing-file) first: most cards that
seem to need a leaf fit an existing one whose comment was not read, or are one fact, not a part of the subject. When
the leaf really fits, what happens next depends on the skill:

- **`bim-write`** proposes it with the batch: the tag, its `#` comment, the file and section it goes in, and why no
  existing tag covers the card. The user answers per leaf. On **Add the leaf**, `bim-write` adds the line under
  `bim-topic`'s rules, runs the linter on the file, and only then tags the batch's cards with it. On **Use the parent
  tag**, the card keeps the parent, and nothing in `topic/` changes.
- **`bim-fix`** and **`bim-tag`** don't edit `topic/`. They keep or choose the parent tag, name the leaf they would
  add and the notes it is for, and hand it to `/bim-topic <topic>`; `/bim-tag nid:<ids>` moves the notes afterwards.

A batch that needs more than five leaves, or a whole new area, is not a missing leaf: the map lacks coverage, and
that is `/bim-topic <topic>`.

### Tags that stay

On a note already in Anki:

- **`source::`** is permanent: keep it.
- **`anchor`** (matched as a whole tag, not a prefix): never add it, never remove it. The user tags an anchor by
  hand, and only `bim-anchor` removes the tag, from the notes the user confirmed in its audit.
- **`meta::`** tags belong to the maintenance queue: `bim-check` and the other skills that find a problem add them,
  and `bim-fix` removes them with the fix.
  Don't remove one while retagging. A content problem you notice (a card that needs a split, a rewrite, context) may
  be proposed as its `meta::` tag in the same preview, so `bim-fix` picks it up.
- **Anki's own** `leech` and `marked`: leave them.
- **Any other tag** outside these namespaces (a legacy deck path, say): keep it, and list it in the preview so the user
  can decide.

### Flag instead of guessing

List these with the reason instead of changing them:

- a note with no `source::` tag (propose `meta::needs-source`, never a source);
- a note that no taxonomy tag genuinely fits (suggest `/bim-topic <topic>`);
- a note that looks worth deleting (name the likely `meta::delete-candidate::<reason>`; the soft delete is a separate
  step, [`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../../docs/ANKI_SYSTEM.md#deleting-cards)).

## Change tags on existing notes

Tag-only changes are approved as one batch
([`docs/ANKI_SYSTEM.md` › Changing Cards](../../../../docs/ANKI_SYSTEM.md#changing-cards)).

### Preview and confirm

Show one table, leaving out notes whose tags don't change. A skill may add a column (`bim-check` adds **Finding**):

| Note ID | Front (first ~60 characters) | Removed | Added |
|---------|------------------------------|---------|-------|

Below it, list the flagged notes with the reason for each, then the totals: notes matched, to change, unchanged, and
flagged.

Then ask with `AskUserQuestion`: **Apply all**, **Review one by one**, or **Cancel**.

- **Review one by one**: one question per note, headed `Note <n>`, with **Apply** and **Skip** options. Put the note's
  Front, Back, and tag change (removed and added tags) in the option preview. Up to 4 notes per call.
- If the user types in the "Other" field instead of choosing, follow what they wrote.
- Apply nothing until the user has confirmed.

### Apply

- **Per-note changes**: `tag_batch`, with a `remove` and an `add` operation for each confirmed note (up to 50
  operations per call).
- **A rename** of one tag or subtree on many notes: `tag_replace` (old tag → new tag on the given notes), or
  `tag_remove` and `tag_add`, limited to the tags being renamed.

`tag_replace` and `tag_remove` also strip the removed tag's children (`old::…`). Before removing a parent tag from a
note, check whether the note keeps a child of it; if so, add that child back in the same `tag_batch` call, after the
removal.

Never call tools that change fields, note types, decks, or scheduling for a tag change. If a call fails, stop, report
what was and wasn't applied, and don't retry on your own.
