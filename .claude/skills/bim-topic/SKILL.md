---
name: bim-topic
description: >
  Create a new Anki tag taxonomy file in topic/ for a technology, domain, book, or exam — the topic:: knowledge map plus Bloom's guidance that the bim-write skill tags cards from — or extend an existing file so it covers an exam's objectives. Use when the user wants a taxonomy, tag tree, or tag file for a topic, wants a topic file to cover an exam or interview syllabus, or when cards are requested for a topic that no file in topic/ covers yet.
argument-hint: "<topic> [--covers <exam or syllabus>]"
model: opus
effort: xhigh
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
  version: "3.1.1"
---

# BIM Topic

Create one tag taxonomy file in `topic/` for **$ARGUMENTS**, or extend an existing one. If no topic was given, ask for
one.

A taxonomy file is a **knowledge map**: every `topic::` tag allowed for the topic, and the contract the
`bim-write` skill tags cards against. A tag missing from the map can't be used: it is added to the map first
([Add one leaf to an existing file](#add-one-leaf-to-an-existing-file)). The map describes the subject
itself and holds **no priorities**: no tiers, no exams, no purposes. Why the user studies a topic changes from one
review to the next, so `bim-cram` works out the priorities for each goal when the user drills.

[`topic/kubernetes.md`](../../../topic/kubernetes.md) is the reference example. Read it before drafting. The exact
structure is in [references/template.md](references/template.md).

## 1. Check what already exists

1. List the files: `ls topic/`. Map them to their roots: `grep -m1 -H '^\*\*Root:\*\*' topic/*.md`.
2. **If a file already covers the topic** (same subject under another name, or the topic is a subtree of a broader
   file such as `asyncio` inside `python.md`), stop and tell the user which file and root cover it. Offer to extend that
   file instead. Don't create a second root for the same knowledge.
3. **If the request is an exam, interview, or project for a topic that has a file** ("CKS", "AWS SAA",
   `--covers`), don't create a file. Check that the existing files cover its objectives, and add the missing leaves
   (step 5).
4. Find the files that overlap with the new one: subjects where a fact could be tagged in either file. Those, and only
   those, go under **Related files** (see the template). List only files that exist.
5. Pick a root (`topic::<root>`): short, lowercase, hyphenated, and not already used by another file.

## 2. Establish the coverage

The knowledge map doesn't depend on why the user learns the topic, but its coverage does: an exam needs a leaf for
every exam objective, and work needs what the user will actually do. If the request doesn't make the scope clear, ask
**one** question before drafting: what the user wants to be able to do with the topic, and what it's measured against
(an exam and its code, a role, a product version, a book). Don't guess. Use the answer to decide which leaves the map
needs, and write it nowhere: not in the header, not in comments, not as a section.

## 3. Research the topic

For anything versioned (a product, tool, API, spec, or exam), check the current official documentation or exam guide
before naming tags. Names, flags, defaults, and exam domain weights change. Use the current stable version unless the
user named one, and state the version, sources, and the date checked in the **Version:** field.

## 4. Draft the knowledge map

Follow [references/template.md](references/template.md). The rules that matter most:

- **Header fields, in order:** Root, Scope, Version (optional), Depth rule, Related files. Nothing else. Boundary and
  overlap notes go into Scope or into the Related files entries.
- **Tags only inside code blocks**, one per line, with an aligned `#` comment saying what the card covers. Include
  concrete names in the comment (commands, flags, classes) so `bim-write` can match material to a leaf, and
  `bim-cram` can judge which leaves a goal needs. Comments describe content only: no exam codes, no "Relevant to"
  notes, no priority.
- **Naming**: lowercase, hyphens for spaces, `topic::<root>::<area>::<leaf>`. Keep to three levels below `topic::`,
  and go deeper only for a subtree that will hold 10+ cards.
- **Coverage**: one section per natural area of the topic. Leave out filler leaves.
- **Bloom's Guidance is mandatory** and is the last section. It has exactly one subsection,
  `### Bloom's — the most common gap for <Topic>`: one paragraph naming where decks for this topic go shallow, then a
  table with one example card front for each of the five levels.
- **No** tier tables, study purposes, exam mappings, changelog, version-history table, or links to files that don't
  exist.

## 5. Cover an exam or syllabus

Only when the user names one (`--covers`, or an exam in the request). Check the current official exam guide, list its
objectives, and make sure each one has a leaf in the map. Add the missing leaves, with content-only comments, to the
file of the root that owns them. Never rename or remove existing tags: cards already carry them. Don't record the exam
in the file: `bim-cram` reads the guide again when the user drills for it.

## 6. Check before saving

Run `python3 scripts/lint_taxonomy.py topic/<file>.md` and fix every error it reports. It checks the header fields
and their order, section order, the Table of Contents, plain code blocks, a comment on every tag, duplicate and
out-of-root tags, and that Related files exist. Then check by hand what it can't:

- Every objective of a named exam or syllabus has a leaf.
- Every comment names concrete content, so a goal can be matched to it.

## 7. Save and report

Save a new file as `topic/<root>.md`, or a clearer hyphenated name if the root is an abbreviation. Edit no other files.
If an existing file overlaps with the new one (a fact could be tagged in either), name it in the report as a candidate
for a **Related files** entry and leave the edit to the user.

Report in a few lines: the file path, root, number of tags, the leaves added for an exam or syllabus, and any facts
you couldn't verify. This skill never touches cards. When cards already in Anki belong on a new leaf (they carry a
broader tag, or a tag from another file), name the search and hand it to `/bim-tag <search>`; for cards the topic
still lacks, `bim-write` ("Let's learn <topic>").

## Add one leaf to an existing file

The smallest change to a map: one tag line, for a fact that a card needs to be tagged with and no tag covers. This
skill follows these rules when the user asks for a leaf, and `bim-write` and `bim-review` follow them when the user
approves a leaf they proposed with a batch
([`bim-tag`'s tag rules › A missing leaf](../bim-tag/references/tag-rules.md#a-missing-leaf)). No other skill edits
`topic/`.

**Check that the leaf really fits**, in this order. If one check fails, there is no leaf to add:

1. **The root owns the fact.** Read **Scope** and **Related files**: where a neighboring file owns it, the leaf, if
   any, belongs there.
2. **No tag covers it yet.** Read the comments of the whole area, not only the tag names: a sibling whose comment
   names the content is the tag to use.
3. **It is a part of the subject, not one card's fact.** The leaf names what the subject itself names (a command, an
   object, a mechanism, a concept), at the grain of its siblings, and more cards could sit on it. A card that is
   merely broader than a leaf takes the parent tag.
4. **The depth rule holds**: three levels below `topic::`, deeper only where the file's **Depth rule** allows it or
   the subtree holds 10+ cards.

**Write it** as one line in the code block of the area it belongs to, next to the siblings it is closest to:
`topic::<root>::<area>::<leaf>`, lowercase, hyphens for spaces, with a `#` comment that names concrete content and is
aligned with the block's other comments. For anything versioned, check the name against the current official
documentation first.

**Leave everything else as it is.** Never rename, move, or remove an existing tag. No new `##` section or area, no
change to the header fields or to Bloom's Guidance: a map that needs one of those, or more than five leaves at once,
gets a full run of this skill (steps 1–7). When the leaf comes from documentation newer than the **Version:** field,
say so and leave the field for that run.

**Nothing is written before the user approves the leaf**: the tag, its comment, the file, and the section. Then run
`python3 scripts/lint_taxonomy.py topic/<file>.md` and fix every error. The edit stays in the working tree; commit
only when asked. For cards already in Anki that belong on the new leaf, name the search and hand it to
`/bim-tag <search>`.
