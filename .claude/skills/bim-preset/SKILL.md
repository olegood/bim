---
name: bim-preset
description: >
  Back up, compare, or restore Anki's Default deck-options preset (daily limits, new cards, lapses, display order, FSRS, burying, timers, auto advance, easy days, advanced) with the backup file in backup/. Use when the user wants to restore the default preset or deck options from the backup, undo deck-option changes, see what changed in the Default preset since the backup, or refresh/update the preset backup.
argument-hint: "restore | diff | backup"
effort: low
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
  version: "1.0.3"
---

# BIM Preset

Keep Anki's `Default` deck-options preset restorable from `backup/anki-default-preset.json`. `backup/` holds backup
artifacts only. All work goes through this skill's script, run from the repo root:

```bash
python3 .claude/skills/bim-preset/scripts/anki_preset.py <diff|dump|restore>
```

The script runs itself under the `anki` package that matches the installed Anki.app (fetched with `uv` when needed).
The Anki MCP is not used: it can't read or write a whole preset.

The backup covers the preset itself, the collection-wide switches on the Deck Options page, and the decks on the
preset with their "This deck" limits. Nothing else in the collection is read or written.

## Restore

1. Run the script with `diff` (works while Anki is running). Show the user the settings that will change, as
   `setting: current → backup`. If nothing differs, say so and stop.
2. Ask the user to confirm and to **quit Anki themselves** (Cmd+Q). Don't quit Anki yourself: closing can start an
   AnkiWeb sync, and syncing happens only when the user chooses to.
3. Once the user confirms that Anki is closed, run the script with `restore`. It refuses to run while Anki is open.
   Don't work around that: writing to an open collection can corrupt it.
4. Report what the script printed, including the path of the pre-restore snapshot, which is the undo. Tell the user to
   reopen Anki. The changes reach AnkiWeb with their next normal sync.

To undo a restore, copy the pre-restore snapshot over `backup/anki-default-preset.json` with the user's consent,
restore again, then `git checkout backup/anki-default-preset.json`.

## Diff

Run the script with `diff`. Show the differences and change nothing.

## Back up (refresh)

The backup is the user's restore point, so overwriting it needs consent:

1. Run `diff` and show what the new backup would change.
2. After the user agrees, run the script with `dump` (works while Anki is running).
3. Show `git diff --stat backup/`. Commit only if the user asks to.

## Errors

- `Anki is running`: ask the user to quit Anki, then retry.
- `pass --profile`: more than one Anki profile has a collection. Ask which one, then add `--profile <name>` before
  the command.
- `uv` failing to fetch `anki==<version>`: report the error. Don't fall back to an `anki` package of another version.
  An older one silently drops preset settings it doesn't know about.
