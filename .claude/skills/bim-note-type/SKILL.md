---
name: bim-note-type
description: >
  Keep the Anki note-type templates (front, back, styling) in note-types/ and in Anki the same: show the differences, push the repo's templates to Anki after the diff is approved, or pull changes made in Anki back into the repo files. Use when the user asks whether the card templates are in sync or have drifted, wants to push, apply, deploy, or install a template or styling change in Anki, wants to pull, import, or save templates from Anki into the repo, or has just changed a file in note-types/ and wants it in Anki.
argument-hint: "[diff | push | pull] [xbasic | gio | all]"
effort: medium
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
  version: "1.0.1"
---

# BIM Note Type

Keep the card templates in `note-types/` and in Anki the same. The repo is the source of truth: a template change is
made in the repo's files and pushed to Anki, and a change made in Anki is pulled back so it can be reviewed and
committed. All work goes through this skill's script, run from the repo root:

```bash
python3 .claude/skills/bim-note-type/scripts/anki_note_type.py <diff|push|pull> [<type>|all]
```

What this skill changes, and what it never does:

- **Only template text**: the Front and Back of a note type's card templates and its styling. Never a note, a card, a
  field, a tag, a deck, or scheduling, and never the LaTeX preamble or a media file (a font, for example).
- **Nothing structural.** It never creates or renames a note type, and never adds, removes, or renames a card template
  or a field: those can delete cards or field content. When the two sides don't pair up, the script says so and pushes
  nothing; the user makes such a change by hand in Anki (`Tools → Manage Note Types`), then pulls.
- **`push` writes to Anki only after the user approves the diff**, and only through the script. Never call
  `update_model_templates`, `update_model_styling`, `create_model`, or a `model_field_*` tool yourself: the script
  sends the files character for character, which a retyped tool call can't promise.
- **`pull` writes only repo files.** It changes nothing in Anki and deletes no file.

`topic/` and `docs/` are read-only reference material. Never edit them while using this skill.

## 1. Check Anki

!`python3 ${CLAUDE_PROJECT_DIR}/scripts/anki_mcp.py check --for "compare the note types"`

Do what the `Next:` line above says before anything else: don't read files, run scripts, or ask questions until it
says go on. Every skill that needs Anki runs this same check
([`docs/ANKI_MCP.md` › How the skills check](../../../docs/ANKI_MCP.md#how-the-skills-check)). If no `ANKI` line
appears above, run `python3 scripts/anki_mcp.py check --for "compare the note types"` from the repo root and follow
its output.

The script makes every Anki call itself, so this skill needs no `mcp__anki__*` tool: skip the ToolSearch that the
`Next:` line asks for.

## 2. Mode and note type

From `$ARGUMENTS` or the user's message:

| Argument          | Meaning                                                               |
|-------------------|-----------------------------------------------------------------------|
| `diff`, or none   | Show what differs. Change nothing.                                    |
| `push`            | Repo → Anki, after the user approves the diff                         |
| `pull`            | Anki → repo files                                                     |
| a type, or `all`  | A folder in `note-types/` or a note type's name. `all` is the default |

**How a folder maps to a note type.** `note-types/<folder>/` holds `front.html`, `back.html`, and `styling.css`. The
folder's name is the note type's name in Anki, and the two HTML files are its one card template. A `note-type.json`
in the folder says otherwise, as for `gio`:

```json
{"name": "gio (and reversed card)", "templates": {"Card 1": ".", "Card 2": "card-2"}}
```

`name` is the note type's name in Anki. `templates` maps each card template to the folder that holds its
`front.html` and `back.html` (`"."` is the note type's own folder). `pull` writes this file when it is needed.

`all` means the folders in `note-types/`. A note type that only Anki has (a legacy one, such as `xcloze`) is listed
by `diff` and left alone: `pull <name>` brings it into the repo only when the user names it.

## 3. Diff

```bash
python3 .claude/skills/bim-note-type/scripts/anki_note_type.py diff [<type>|all]
```

It changes nothing. The comparison is exact, character for character, so a trailing newline counts. Per note type it
prints the state of each part, then a unified diff of each part that differs, read as a push would apply it:

- `-` lines are in Anki now (a push removes them, a pull brings them into the repo);
- `+` lines are in the repo (a push writes them, a pull replaces them).

Other lines to read:

- **`can't push: …`**: the note type is blocked. The card templates don't pair up, a file is missing or empty, or a
  front template shows no field (every card would come out blank, and Anki offers blank cards for deletion in
  `Tools → Empty Cards`). The line says what resolves it: usually `pull`, or a change by hand.
- **`warning: …`**: a template refers to a field the note type doesn't have, or a front template shows other fields
  than before. Repeat every warning to the user before asking for approval.
- **`In Anki, not in the repo: …`**: note types with no folder. Report them; do nothing about them.
- **`Push token: …`**: printed when a push is possible. `push` needs it (step 4).

Show the user the differences as printed, with the file and the direction. Say which side looks newer when the text
makes it clear (`git log -3 -- note-types/<folder>/` shows when the repo side last changed), and name the next step:
`push`, `pull`, or nothing. For a plain `diff`, stop here.

## 4. Push

1. **Diff** the selection (step 3). If nothing differs, say so and stop. If the note type is blocked, explain the
   `can't push` lines and stop: don't edit the files to get past a block unless the user asks for that edit.
2. **Show** every part that will change, and every warning. Point out the `-` lines that would be lost: text that is
   in Anki and not in the repo. If it looks like a change made in Anki on purpose (not an older version of the repo's
   text), say so and offer `pull` instead. Git has no copy of it.
3. **Ask**: Push, or Cancel (or Pull instead, when step 2 found Anki-only work). Ask the user to close Anki's card
   template window (`Manage Note Types → Cards`) if it is open: it keeps its own copy of the text and writes it back
   when saved.
4. **Push**, once the user approves, with the token from the diff they saw:

   ```bash
   python3 .claude/skills/bim-note-type/scripts/anki_note_type.py push <type> --token <token>
   ```

   The script writes only the parts that differ, reads them back to check, and first saves the text it replaces to
   `backup/note-types/<timestamp>/` (not committed). If it answers `The token doesn't match`, a file or Anki changed
   after the diff: run the diff again, show the new one, and ask again. Never reuse an old token and never make one
   up. With `all`, one blocked note type stops the whole push: push the others one at a time.
5. **Report**: the parts pushed, the backup folder, and the `will_force_full_sync` line. When it is `true`, say that
   the next sync will be a full one-way sync, that the flag is collection-wide and may come from an earlier change,
   and that the user picks the direction in Anki. Then run `diff` once more and confirm that nothing differs.

Cards show the new template the next time they are displayed. The change reaches AnkiWeb with the user's next normal
sync. Don't offer to sync: the user syncs by hand.

If the pushed files have uncommitted changes, say so: the repo is the source of truth only once they are committed.
Commit only if the user asks to.

**Undo a push.** With the user's consent, copy the saved files from `backup/note-types/<timestamp>/<folder>/` over
the repo's files, push again (diff, approval, token), then restore the repo's files with
`git checkout -- note-types/<folder>/` if the repo's version should stay.

## 5. Pull

1. **Diff** the selection and say what the pull brings in: the `-` lines replace the `+` lines in the repo's files.
2. **Pull**:

   ```bash
   python3 .claude/skills/bim-note-type/scripts/anki_note_type.py pull [<type>|all]
   ```

   It writes Anki's text into the files, adds a card template's folder and the `note-type.json` when Anki has more
   than one template, and prints each file it wrote. A file whose card template is not in Anki is left alone and
   listed.
3. If it answers `uncommitted changes`, the pull would replace work that git can't bring back. Show the user that
   work (`git diff -- <files>`), and add `--overwrite` only after they agree to lose it.
4. **Report** with `git status --short note-types/` and `git diff --stat note-types/`: the files changed and added,
   and what changed in one or two lines. The pulled text is now a working-tree change to review. Commit only if the
   user asks to.

A note type with no folder is pulled by its name in Anki (`pull xcloze`): the script creates the folder, named after
the note type in lowercase with hyphens. Do it only when the user names the note type.

## 6. Changing a template

When the user asks for a change to a template or its styling, the edit is an ordinary repo edit in `note-types/`,
made before this skill pushes anything:

1. Run `diff` first. If Anki holds changes the repo lacks, settle them (pull, or agree to overwrite them) before
   editing, so the edit starts from one version.
2. Edit the files in `note-types/`.
3. Push (step 4). Never leave a template change only in Anki, and never only in an unpushed file without saying so.

## Errors

- `Can't reach Anki`: the script's own message says whether to start Anki or to check the add-on. Report it and stop.
- `Anki reported an error`: the add-on refused a call. Report the message. Don't retry a write.
- `Refused: …`: nothing was written. The message says why and what to do next.
- `Anki doesn't hold the text that was sent`: the write went through, but Anki stored something else. Run `diff`, show
  it, and tell the user where the earlier text was saved. Don't push again without asking.
