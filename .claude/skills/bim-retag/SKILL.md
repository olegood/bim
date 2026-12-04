---
name: bim-retag
description: >
  Retag existing Anki notes against the tag taxonomies in topic/ through the Anki MCP. Renames or moves tags in bulk, or re-reads notes and reassigns their topic:: and bloom:: tags. Changes tags only, never fields or scheduling.
argument-hint: "[anki search query]"
model: opus
effort: high
disable-model-invocation: true
disallowed-tools:
  - mcp__anki__delete_notes
  - mcp__anki__delete_media_file
  - mcp__anki__model_field_remove
  - mcp__anki__change_note_type
  - mcp__anki__tag_clear_unused
metadata:
  version: "1.2.0"
---

# BIM Retag

Change the tags on notes that are already in Anki, using the user's tag taxonomies in `topic/`. Work only through the
Anki MCP tools (`mcp__anki__*`). Tags are the only thing this skill changes: never fields, note type, deck, or
scheduling.

This skill owns the tag rules of the whole system, in [`references/tag-rules.md`](references/tag-rules.md). The other
skills read that file when they choose or change tags; when a run of theirs finds notes whose `topic::`, `bloom::`, or
priority tags are wrong, they hand those notes to `/bim-retag`.

**Never delete a note**, and never call `delete_notes`. If a note looks like it should go (a duplicate, obsolete,
wrong), list it among the flagged notes with the reason, and leave it as it is. A note whose text needs fixing is
`bim-groom`'s job, never this skill's.

`topic/` and `docs/` are read-only reference material. Never edit them while using this skill.

## 1. Check Anki

Do this first: don't read files, run scripts, or ask questions until it passes. Call `list_decks`. The `mcp__anki__*`
tools may be deferred, so load them with ToolSearch first. Calling one also retries a server that failed to connect
when the session started.

- **It answers:** go on.
- **The tools are missing or the call fails:** probe the port with
  `curl -s -o /dev/null -m 2 -w '%{http_code}' http://127.0.0.1:3141/`.
  - `000` (nothing is listening): Anki is closed. Say "Start Anki to retag from here (see `docs/ANKI_MCP.md`)" and stop.
  - Any other code: Anki is running, but this session isn't connected to it. Say "Anki is running, but the `anki` MCP
    server isn't connected: reconnect it from `/mcp`, then try again" and stop.

## 2. Set the scope

The scope is an Anki search query, taken from `$ARGUMENTS` or from the user's message, for example
`tag:topic::sqlalchemy::alembic::*` or `deck:default added:7`.

- If no query was given, ask for one. Never retag the whole collection by default.
- Run `find_notes` with the query and report how many notes matched.
- If more than 100 notes match, suggest narrowing the query or working through it in runs of up to 100 notes. Every
  note in a run has to be read properly, not skimmed.

## 3. Pick the mode

Work out the mode from the request. Ask only if it's unclear.

- **Rename**: one tag or tag subtree becomes another, for example `topic::spring-retry::*` → `topic::spring::retry::*`.
  This is mechanical: don't read the notes' fields, and change only the tags being renamed.
- **Reassign**: read each note's Front and Back and choose fresh `topic::` and `bloom::` tags from the taxonomy.

## 4. Read the rules

Read [`references/tag-rules.md`](references/tag-rules.md) once per conversation: it holds the tag rules for every
skill, and this skill follows all of it. Then, in Reassign mode, and in Rename mode when the target tags come from a
taxonomy, find and read the taxonomy files as its [Find the taxonomy](references/tag-rules.md#find-the-taxonomy) says.

In Rename mode, check that every target tag exists in the taxonomy. If one doesn't, say so before going further.

## 5. Work out the new tags

Read the notes with `notes_info`.

- **Reassign**: choose each note's `topic::` and `bloom::` tags under
  [Choose the tags](references/tag-rules.md#choose-the-tags), one note at a time.
- **Rename**: change only the tags being renamed.

In both modes, keep [the tags that stay](references/tag-rules.md#tags-that-stay), remove any `cram::` tag, and
[flag instead of guessing](references/tag-rules.md#flag-instead-of-guessing).

## 6. Preview, confirm, and apply

Follow [Change tags on existing notes](references/tag-rules.md#change-tags-on-existing-notes): one preview table, the
**Apply all** / **Review one by one** / **Cancel** question, then `tag_batch` (Reassign) or `tag_replace` (Rename).
Never call tools that change fields, note types, decks, or cards, and never `delete_notes`.

## 7. Report and hand off

In one or two lines, give the number of notes changed, skipped, flagged, and failed, with the note IDs of the flagged
and failed ones. Then name the next step for each kind of flagged note, with the exact note IDs; don't do it here:

- no taxonomy tag fits: `/bim-taxonomy <topic>`, then `/bim-retag nid:<ids>` again;
- a `meta::` tag was added for a content problem: `/bim-groom nid:<ids>`;
- worth deleting: the soft delete, once the user confirms the list
  ([`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../docs/ANKI_SYSTEM.md#deleting-cards)).

Don't offer to sync with AnkiWeb: the user syncs by hand.
