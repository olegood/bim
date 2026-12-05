# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

`bim` ("bear in mind") is a personal Anki knowledge system, not an application. It has no build and no test suite.
The repo holds:

- `topic/*.md`: tag taxonomies, one per technology or domain. Each is a "knowledge map" of `topic::` tags.
- `.claude/skills/`: the skills that use those maps: `bim-write`, `bim-topic`, `bim-cram`, `bim-tag`, the
  two maintenance skills `bim-check` (finds problems, proposes `meta::` tags) and `bim-fix` (fixes the tagged cards),
  and `bim-stats` (a read-only progress report).
- `docs/ANKI_*.md`: the system's conventions. `docs/ANKI_SYSTEM.md` is the core one, and the other docs link to it.
- `note-types/<type>/{front.html,back.html,styling.css}`: Anki card templates. The repo is the source of truth for them.
- `scripts/lint_taxonomy.py`, `scripts/anki_mcp.py` (the shared Anki check, the AnkiMCP client, and the private copy
  of the collection file), `.claude/hooks/anki_guard.py`, `.claude/skills/bim-check/scripts/anki_health.py` (read-only
  card checks), `.claude/skills/bim-fix/scripts/groom_budget.py` (today's reset budget), and
  `.claude/skills/bim-stats/scripts/anki_stats.py` (the numbers of the progress report): Python standard library only.
- `backup/`: backup artifacts only, such as `anki-default-preset.json` (Anki's `Default` deck-options preset). The
  `bim-preset` skill makes and restores it with `.claude/skills/bim-preset/scripts/anki_preset.py`
  (`diff` / `dump` / `restore`), which runs under the `anki` package that matches Anki.app (through `uv`). `restore`
  needs Anki closed.
- `reports/`: what the skills report, not committed. `reports/stats/YYYY-MM-DD.json` is `bim-stats`'s snapshot of the
  day. Reports never go into `backup/`.

Claude reaches the user's Anki collection through the `anki` MCP server in `.mcp.json` (AnkiMCP add-on at
`http://127.0.0.1:3141/`). It is only up while Anki is running locally. Setup is in `docs/ANKI_MCP.md`.

## Commands

```bash
python3 scripts/lint_taxonomy.py                    # all topic/ files, summary (exit 1 if any file has errors)
python3 scripts/lint_taxonomy.py topic/git.md       # one file, every finding
python3 scripts/lint_taxonomy.py -v                 # all files, every finding
python3 scripts/lint_taxonomy.py --anki             # also check that every topic:: tag on a card exists in a file (needs Anki running)
python3 scripts/lint_taxonomy.py --anki-tags f.txt  # same check, tags read from a file
```

Run the linter after every edit to a file in `topic/`.

## Core model

- **Cards are plain Q/A `xbasic` notes in the `default` deck, classified only by tags.** Every card carries exactly
  these required namespaces: `topic::` (1–3 tags), `source::`, and `bloom::` (exactly one). `meta::` (card health) and
  the standalone `anchor` tag are optional. See `docs/ANKI_SYSTEM.md` › Required Tag Namespaces for the `source::`
  patterns and slugs.
- **No priorities anywhere.** No priority tags, no tiers, no exam or purpose notes, neither on cards nor
  in `topic/`. Priorities depend on the goal of each review, so `bim-cram` works them out on the spot and stores them
  only in a `#cram-*` filtered deck's search (`reschedule: false`). Don't reintroduce priority material. The linter
  rejects its usual forms: exam-map sections and `Relevant to:` notes.
- **Tags come only from `topic/` files.** Never invent a `topic::` tag. If no file covers a subject, the answer is
  `/bim-topic <topic>`, not a guessed tag.
- **One root per file, one home per fact.** Each `topic/` file has a single `**Root:** \`topic::<root>\``, and no two
  files share a root. Where two files could both tag a fact, the **Related files** header says which root owns it.
  Find a file's root with `grep -m1 -H '^\*\*Root:\*\*' topic/*.md`.
- **Never rename or remove an existing tag in `topic/`.** Cards in Anki already carry them. Add leaves instead.
  Moving tags on existing cards is `bim-tag`'s job.

## Taxonomy file structure

The structure is in `.claude/skills/bim-topic/references/template.md`. `topic/kubernetes.md` is the reference
example. What the linter enforces:

- Line 1 is `# <Topic> Tag Taxonomy`.
- The header fields are, once each and in this order: Root, Scope, Version (optional), Depth rule, Related files.
  Nothing else.
- `## Table of Contents` comes first, and its anchors match the `##` headings exactly (GitHub-style anchors).
- `## Bloom's Guidance` comes last, with exactly one `### Bloom's — …` subsection.
- Tags go one per line inside plain fenced code blocks (no language), each with a `# comment`. They have no
  duplicates and stay under the file's root.

By convention, not linted: align the `#` comments within a block, and make each comment name concrete content
(commands, flags, classes).

Keep to three levels below `topic::` unless a subtree holds 10+ cards. Never wrap a tag line or a table row. Some files
are very large (`linux.md` is about 480 KB). List their areas with `grep -n '^## ' topic/<file>.md` and read only the
sections you need.

## Skills and Anki safety

- `topic/` and `docs/` are read-only while running `bim-write`, `bim-cram`, `bim-tag`, `bim-check`, `bim-fix`, or
  `bim-stats`. Only `bim-topic` (or an explicit user request) edits `topic/`.
- **Never delete an Anki note**, not even when the user asks: no `delete_notes` (the guard hook blocks it too), and no
  workaround such as emptying fields. Soft-delete instead: after the user confirms the list, tag the note
  `meta::delete-candidate::<reason>`, flag its cards red (`card_set_flag`, `flag: 1`), and suspend them
  (`card_suspend`). The user deletes by hand after review. See `docs/ANKI_SYSTEM.md` › Deleting Cards.
- **Destructive Anki tools are blocked**: `.claude/hooks/anki_guard.py` (a PreToolUse hook in `.claude/settings.json`),
  `permissions.deny`, and each skill's `disallowed-tools` frontmatter. The list is in `docs/ANKI_MCP.md` › Destructive
  tools are blocked; keep the three layers in sync. Every skill except `bim-fix` also lists the field and scheduling
  tools there (`update_note_fields`, `update_notes`, `card_forget`, `card_change_deck`); a new skill does the same
  unless it edits card text. Don't work around a denial.
- **Every change to an existing note needs approval first.** A field change is shown per note as AS IS / TO BE /
  WHY, and refined until the user approves it; tag-only changes go in one table. See `docs/ANKI_SYSTEM.md` › Changing
  Cards.
- Change only the Anki notes, decks, and tags the user asked for. `bim-cram` only creates or changes `#cram-*` filtered
  decks. `bim-tag` changes tags only, never fields or scheduling, and is user-invoked only. `bim-check` changes
  tags only (and soft-deletes duplicates). `bim-fix` is the only skill that edits fields, is user-invoked only, logs
  each note's prior state to `backup/groom-log/` (not committed), and is the only user of `card_forget`: every approved
  change to a card's Front or Back resets the card. It paces itself with a daily budget and never pushes to finish its
  queue. `bim-stats` changes nothing in Anki: it reads the review log from a temporary copy of the collection file,
  which is deleted when the script ends and never enters the repo. Never offer to sync with AnkiWeb: the user syncs by
  hand. Call `sync` only when asked.
- Q/A on `xbasic` is the only card type. A cloze or other non-`xbasic` note is never fixed in place: ask whether to
  keep the fact, write it as `xbasic` cards if so, and soft-delete the original.
- **Each kind of rule lives in one skill; the others delegate.** Card text (new or changed): `bim-write`
  (`references/card-rules.md`, `references/changing-cards.md`). Choosing and changing `topic::` / `source::` /
  `bloom::` tags, and the preview/apply steps for any tag change: `bim-tag` (`references/tag-rules.md`). Other skills
  read those files instead of restating them, and hand notes that need another skill's work to it (`/bim-tag`,
  `/bim-fix`, `/bim-topic`, `bim-write`). The table is in `docs/ANKI_SYSTEM.md` › Changing Cards.
- **The `meta::` tags are defined in one place and mirrored in five.** `docs/ANKI_SYSTEM.md` › `meta::` Tag Taxonomy
  is the definition, and `anki_health.py` reads the tags from it: keep that heading, the `### Legacy` subheading, and
  the backticked tag names. When you add or retire a tag, also update `bim-write`'s `changing-cards.md` (the fix),
  `bim-fix`'s `playbook.md` (the path), `bim-check`'s `SKILL.md` (the check that proposes it), the presets and monthly
  workflow in `docs/ANKI_SEARCH.md`, and `META_CATEGORIES` in `note-types/xbasic/back.html` (the pill's category).
- Card text is HTML, not Markdown (`<code>`, `<pre>` with lines of 35 characters or fewer, no `&nbsp;`). The full rules
  are in `.claude/skills/bim-write/references/card-rules.md`.

## Note types

When a template changes, edit the files in `note-types/` and tell the user to paste them into Anki
(`Tools → Manage Note Types → Cards`). Never leave a template change only in Anki.
