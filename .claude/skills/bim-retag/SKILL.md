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
  version: "1.1.0"
---

# BIM Retag

Change the tags on notes that are already in Anki, using the user's tag taxonomies in `topic/`. Work only through the
Anki MCP tools (`mcp__anki__*`). Tags are the only thing this skill changes: never fields, note type, deck, or
scheduling.

**Never delete a note**, and never call `delete_notes`. If a note looks like it should go (a duplicate, obsolete,
wrong), list it among the flagged notes with the reason, and leave it as it is. Removing it is a separate step, done
only when the user asks: the soft delete in
[`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../docs/ANKI_SYSTEM.md#deleting-cards).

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

## 4. Read the taxonomy

In Reassign mode, and in Rename mode when the target tags come from a taxonomy:

1. List `topic/` and pick the files that match the notes' subject. If the file names don't settle it, map files to
   their roots with `grep -m1 -H '^\*\*Root:\*\*' topic/*.md`.
2. Read the 1–3 best-matching files in full, including **Bloom's Guidance**.
3. Read [`docs/ANKI_SYSTEM.md` › Required Tag Namespaces](../../../docs/ANKI_SYSTEM.md#required-tag-namespaces) for the
   `bloom::` vocabulary.
4. Tell the user in one line which taxonomy files you used.

Do this once per conversation. For the next run of up to 100 notes on the same topic, reuse the files already read
instead of reading them again. Read again only for a domain they don't cover, after a file has changed, or when the
earlier read is no longer in your context (for example after the conversation was summarized).

Use only `topic::` tags that appear in the files you read. Never invent a tag. In Rename mode, check that every target
tag exists in the taxonomy. If one doesn't, say so before going further.

## 5. Work out the new tags

Read the notes with `notes_info`. In Reassign mode, decide each note's tags one note at a time, from what its Front and
Back actually say. Don't guess from keywords across the batch.

- **Keep unchanged**: every `source::` tag, the standalone `anchor` tag, and every `meta::` tag. Match `anchor` as a
  whole tag, not as a prefix. Never add `anchor` to a note that doesn't have it.
- **Replace** in Reassign mode:
  - `topic::`: 1–3 tags, only as many as genuinely fit. One precise tag beats three loose ones. A card may use a parent
    tag that exists rather than a deeper leaf.
  - `bloom::`: exactly one, the primary cognitive demand of the card.
- **Never add** a `cram::` tag or any other priority tag: cards carry no priority, and `bim-cram` works it out per
  goal. If a note still has a `cram::` tag, remove it in the same change and say so in the preview.
- **Other tags** outside these namespaces: keep them, and list them in the preview so the user can decide.
- **Flag instead of guessing**:
  - A note with no `source::` tag: leave the source missing, never invent one.
  - A note that no taxonomy tag genuinely fits: leave its tags unchanged.
  - A note that looks worth deleting: leave its tags unchanged and name the likely `meta::delete-candidate::<reason>`.

## 6. Preview and confirm

Show one table, leaving out notes whose tags don't change:

| Note ID | Front (first ~60 characters) | Removed | Added |
|---------|------------------------------|---------|-------|

Below it, list the flagged notes with the reason for each, then give the totals: notes matched, to change, unchanged,
and flagged.

Then ask with `AskUserQuestion`: **Apply all**, **Review one by one**, or **Cancel**.

- **Review one by one**: one question per note, headed `Note <n>`, with **Apply** and **Skip** options. Put the
  note's Front and its tag change (removed and added tags) in the option preview. Ask about up to 4 notes per call.
- If the user types in the "Other" field instead of choosing, follow what they wrote.
- Apply nothing until the user has confirmed.

## 7. Apply

Use these Anki MCP tools, following their descriptions for parameters:

- **Reassign**: `tag_batch`, with a `remove` and an `add` operation for each confirmed note (up to 50
  operations per call).
- **Rename**: `tag_replace` (old tag → new tag on the given notes), or `tag_remove` and `tag_add`, limited to the tags
  being renamed.

`tag_replace` and `tag_remove` also strip the removed tag's children (`old::…`). Before removing a parent tag from a
note, check whether the note keeps a child of it; if so, add that child back in the same `tag_batch` call, after the
removal.

Never call tools that change fields, note types, decks, or cards, and never `delete_notes`. If a call fails, stop,
report what was and wasn't applied, and don't retry on your own.

## 8. Report

In one or two lines, give the number of notes changed, skipped, flagged, and failed, with the note IDs of the flagged
and failed ones. Don't offer to sync with AnkiWeb: the user syncs by hand.
