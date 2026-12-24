# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

`bim` ("bear in mind") is a skill library built around Anki, not an application: Claude Code skills that work on the
user's Anki collection, and the maps, conventions, templates, and scripts they work from. It has no build and no
test suite. The repo holds:

- `.claude/skills/`: the library, one folder per skill: `bim-write`, `bim-topic`, `bim-cram`, `bim-tag`, the
  two skills of the `meta::` queue `bim-check` (finds problems, proposes `meta::` tags) and `bim-fix` (fixes the
  tagged cards),
  the two read-only reports `bim-stats` (study progress) and `bim-coverage` (a topic's map against its cards),
  `bim-anchor` (the `anchor` cards: which are at risk, and the audit of the set), `bim-fsrs` (the FSRS settings
  of the `Default` preset: a read-only check against the reviews, and a tuning proposal), `bim-retire`
  (out-of-date knowledge by topic: a soft delete, a `meta::not-sure`, or nothing per group, and the undo),
  `bim-review` (a whole topic, an Anki search, or an old file of cards gone through in batches: one file per batch
  for the user to read and answer in the chat, and one progress file per review),
  `bim-revive` (a topic's suspended cards brought back into study a day's batch at a time: the day's amount from
  the user's usual day, an order by a goal's tiers when one is named, and one record and one progress file per
  revival),
  `bim-quiz` (a quiz in the chat on the due cards of `default`: a typed answer graded against the card's Back, a
  rating recorded only when the user chooses one for that card, and one record per session; and its `apply` mode:
  tasks built from the cards the user has learned in a scope, graded and never rated, with proposals for new
  cards),
  and `bim-routine` (the weekly and the monthly upkeep: the other skills' steps in the order of the Refactoring
  Schedule, and one dated report). `bim-note-type` and `bim-preset` are described below, with the folders they
  keep.
- `topic/*.md`: tag taxonomies, one per technology or domain. Each is a "knowledge map" of `topic::` tags, and the
  skills take every `topic::` tag from these files.
- `docs/ANKI_*.md`: the conventions the skills share, and the methods they apply. `docs/ANKI_SYSTEM.md` is the core
  one, and the other docs link to it.
  `docs/ANKI_SKILLS.md` is the exception: the user's playbook for the skills (how to call each one, with examples).
  It holds no rules, so keep it in step when a skill's arguments, modes, or approval steps change. `README.md` ›
  The Skills lists every skill in one line: a new skill gets a line there too.
- `note-types/<type>/{front.html,back.html,styling.css}`: Anki card templates. The repo is the source of truth for them.
  The `bim-note-type` skill compares them with Anki and pushes or pulls them with
  `.claude/skills/bim-note-type/scripts/anki_note_type.py` (`diff` / `push` / `pull`).
- `scripts/lint_taxonomy.py`, `scripts/anki_mcp.py` (the shared Anki check, the AnkiMCP client, the private copy of the
  collection file, and the review log read from it), `.claude/hooks/anki_guard.py`,
  `.claude/skills/bim-check/scripts/anki_health.py` (read-only card checks; `--drafts` compares cards that are not in
  Anki yet with the deck, for `bim-write`, `bim-fix`, and `bim-review`; `--suspended` adds the suspended notes on
  their tags, for `bim-write`),
  `.claude/skills/bim-fix/scripts/groom_budget.py` (today's reset budget),
  `.claude/skills/bim-stats/scripts/anki_stats.py` (the numbers of the progress report),
  `.claude/skills/bim-coverage/scripts/anki_coverage.py` (cards per tag of one `topic/` file, read with the linter's
  parser), `.claude/skills/bim-anchor/scripts/anki_anchor.py` (read-only: the anchors at risk and the audit's facts),
  `.claude/skills/bim-fsrs/scripts/anki_fsrs.py` (read-only: retention against the desired value and the workload),
  `.claude/skills/bim-retire/scripts/anki_retire.py` (the groups of a topic, the record of each card's
  state, and the check after a retirement or its undo; it writes nothing to Anki),
  `.claude/skills/bim-review/scripts/anki_review.py` (the batches of a review, each batch's file and the progress
  file, the undo-log entries and the calls of an approved batch, and the check afterwards; it writes nothing to
  Anki),
  `.claude/skills/bim-revive/scripts/anki_revive.py` (a topic's suspended cards by state, the day's batch, the
  record of each batch, and the check after it or its undo; it writes nothing to Anki),
  `.claude/skills/bim-quiz/scripts/anki_quiz.py` (a quiz session's cards, each side of a card as chat text, the
  session's record, and the check of every recorded rating against the review log; the pool of an apply session
  and the record of its tasks; it writes nothing to Anki),
  `.claude/skills/bim-routine/scripts/anki_routine.py` (runs the other skills' read-only scripts in order and reads
  their output, keeps a run's state, and works out the carry-over, the month's health score, and the hand-off; it
  measures nothing itself and writes nothing to Anki),
  and `anki_note_type.py`: Python standard library only. The exception is `anki_fsrs.py optimize`, which runs Anki's
  optimizer and simulator on a private copy of the collection under the `anki` package, as `anki_preset.py` does.
- `backup/`: backup artifacts only, such as `anki-default-preset.json` (Anki's `Default` deck-options preset). The
  `bim-preset` skill makes and restores it with `.claude/skills/bim-preset/scripts/anki_preset.py`
  (`diff` / `dump` / `restore`), which runs under the `anki` package that matches Anki.app (through `uv`). `restore`
  needs Anki closed. One folder there is not committed: `note-types/` (the template text each `bim-note-type` push
  replaced).
- `logs/`: the records the skills write before they change Anki, and undo from; not committed. `logs/groom/` is the
  undo log of `bim-fix`, which `bim-review` and `bim-write` write to as well (these entries hold card text).
  `logs/retire/` is `bim-retire`'s record of each card's tags, flag, and suspension before a retirement, and
  `logs/revive/` `bim-revive`'s record of a revival: its scope, its goal's tiers, and the cards of each batch (IDs
  and numbers, no card text).
- `reports/`: what the skills report, not committed. `reports/stats/YYYY-MM-DD.json` is `bim-stats`'s snapshot of the
  day, and `reports/anchor/YYYY-MM-DD.json` the anchor set at a `bim-anchor` audit (IDs and numbers, no card text).
  `reports/routine/YYYY-MM-DD-<week|month>.json` is a `bim-routine` run (its steps and their numbers, no card text,
  and what the next run reads for its carry-over), and the `.md` beside it the report to read.
  `reports/review/<name>/` is one `bim-review` review: `README.md` (its progress, written by the script),
  `<batch>.md` (a batch for the user to read: every note AS IS / TO BE / WHY, so these hold card text), and
  `batches/` (each batch's decisions, AS IS, and plan as JSON).
  `reports/revive/<name>.md` is the progress file of one `bim-revive` revival, written by the script from its
  record.
  `reports/quiz/<session>.json` is the record of one `bim-quiz` session: its scope, its cards, and each card's
  grade and rating; for an apply session its pool, and each task's form, source cards, and grade (IDs and numbers,
  no card text and no task text).
  Reports and logs never go into `backup/`.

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
  these required namespaces: `topic::` (1–3 tags) and `bloom::` (exactly one). `meta::` (card health) and the
  standalone `anchor` tag are optional. See `docs/ANKI_SYSTEM.md` › Required Tag Namespaces.
- **No priorities anywhere.** No priority tags, no tiers, no exam or purpose notes, neither on cards nor
  in `topic/`. Priorities depend on the goal of each review, so `bim-cram` works them out on the spot and stores them
  only in a `#cram-*` filtered deck's search (`reschedule: false`). `bim-revive` works a goal's tiers out the same
  way, by `bim-cram`'s steps, and keeps them only in that revival's record in `logs/revive/`. Don't
  reintroduce priority material. The linter rejects its usual forms: exam-map sections and `Relevant to:` notes.
- **Tags come only from `topic/` files.** Never invent a `topic::` tag. If no file covers a subject, the answer is
  `/bim-topic <topic>`, not a guessed tag. If a file covers it and lacks the leaf, the leaf is proposed first and
  used only once it is in the file: the card carries the parent tag until then (`tag-rules.md` › A missing leaf).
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

- `topic/` and `docs/` are read-only while running `bim-write`, `bim-cram`, `bim-tag`, `bim-check`, `bim-fix`,
  `bim-stats`, `bim-coverage`, `bim-note-type`, `bim-anchor`, `bim-fsrs`, `bim-retire`, `bim-review`,
  `bim-revive`, `bim-quiz`, or `bim-routine`. Only `bim-topic` (or an explicit user request) edits `topic/`. One
  exception in `topic/`: `bim-write` and `bim-review` add a leaf they proposed for a card of a batch, one tag line
  per leaf the user approved, under `bim-topic`'s *Add one leaf to an existing file*, and run the linter. `bim-fix`
  and `bim-tag` only name a missing leaf and hand it to `/bim-topic`.
  One exception in `docs/`: after a preset change, `bim-fsrs` offers to bring the "This collection" values of
  `docs/ANKI_TUNING.md` in line with the preset, and edits those values, and nothing else, when the user says yes.
- **Never delete an Anki note**, not even when the user asks: no `delete_notes` (the guard hook blocks it too), and no
  workaround such as emptying fields. Soft-delete instead: after the user confirms the list, tag the note
  `meta::delete-candidate::<reason>`, flag its cards red (`card_set_flag`, `flag: 1`), and suspend them
  (`card_suspend`). The user deletes by hand after review. See `docs/ANKI_SYSTEM.md` › Deleting Cards.
- **Destructive Anki tools are blocked**: `.claude/hooks/anki_guard.py` (a PreToolUse hook in `.claude/settings.json`),
  `permissions.deny`, and each skill's `disallowed-tools` frontmatter. The list is in `docs/ANKI_MCP.md` › Destructive
  tools are blocked; keep the three layers in sync. Every skill except `bim-fix` and `bim-review` also lists the field
  and scheduling tools there (`update_note_fields`, `update_notes`, `card_forget`, `card_change_deck`); a new skill
  does the same unless it edits card text. `bim-write` lists only `update_notes` and `card_change_deck` of these: it
  rewrites a suspended note that it brings back. The hook also blocks the FSRS writes the add-on gets wrong: saving
  weights, and setting the maximum interval (`docs/ANKI_MCP.md` › The FSRS tools). Don't work around a denial.
- **Every change to an existing note needs approval first.** A field change is shown per note as AS IS / TO BE /
  WHY, and refined until the user approves it; tag-only changes go in one table. A `bim-review` batch shows the
  same per-note blocks in its batch file, and the user's reply to that file is the approval. See
  `docs/ANKI_SYSTEM.md` › Changing Cards.
- Change only the Anki notes, decks, and tags the user asked for. `bim-write` adds notes, and offers a card as new
  only when no note in `default` tests its fact yet: before a batch is shown it compares each draft with the deck
  (`anki_health.py --drafts`, read-only). Where a note already holds the fact it proposes a fix to that note or a
  replacement instead of a second card. Where that note is suspended, it offers to bring the card back into study
  instead, and it offers the other suspended cards on the subject too, at most 20 a batch and never one that
  `bim-revive` would hold back. It checks every fact of a batch and of each suspended card it offers, and warns about
  every problem; an outdated card is added or brought back only on the user's explicit yes for that card. It makes
  three changes to an existing note, each chosen by the user for that note: a `meta::` tag that queues the fix for
  `bim-fix`, the soft delete (`superseded`) of a note the new card replaces, never of an `anchor` note, and the
  unsuspension of a card that comes back. It edits a note's text in one case only: a suspended note that comes back
  with a new text the user approved, logged to `logs/groom/` first and reset, with no daily budget. An active note's
  text is never its to change. `bim-cram` only creates or
  changes `#cram-*` filtered decks. `bim-tag` changes tags only, never fields or scheduling, and is user-invoked
  only. `bim-check` changes tags only (and soft-deletes duplicates). `bim-fix` and `bim-review` are the only skills
  that edit the fields of active notes. Both are user-invoked only. They and `bim-write` (for the suspended notes it
  brings back) log each note's prior state to `logs/groom/` (not committed), and are the only users of
  `card_forget`: every approved change to a card's Front or Back resets the card.
  `bim-fix` works on the `meta::` queue one note at a time, paces itself with a daily budget, and never pushes to
  finish its queue. `bim-stats` changes nothing in Anki: it reads the review log from a temporary copy of the
  collection file, which is deleted when the script ends and never enters the repo.
  `bim-coverage` changes nothing either, in Anki or in
  `topic/`, and keeps no file: it hands its gap list to `bim-write` and its map findings to `/bim-topic` and `/bim-tag`
  by naming the command. `bim-anchor lapsed` changes nothing; `bim-anchor audit` changes tags only: it adds `meta::`
  tags and removes `anchor`, each from an approved list of its own. It is the only skill that removes `anchor`, and no
  skill adds it: the user tags an anchor by hand. `bim-note-type` changes only the text of card templates and styling,
  never a note, a field, or a note type's structure, and writes to Anki only through its script, after the user approves
  the diff. `bim-fsrs check` changes nothing. `bim-fsrs optimize` runs Anki's optimizer and simulator on a private
  copy of the collection, and makes one write to Anki, after the user approves it and only when the preset backup
  matches Anki: the desired retention of the `Default` preset (`set_fsrs_params`). It is the only skill that changes
  a deck option. It never writes weights or the maximum interval: the user runs Optimize and sets the other deck
  options in Anki. `bim-retire` changes tags, flags, and suspension only, per group and after approval: it
  soft-deletes notes as `meta::delete-candidate::obsolete` or adds `meta::not-sure`. It writes each card's state to
  `logs/retire/` before the first write, and its undo works from that record: it removes only the tag the run
  added, puts back each card's own flag, and unsuspends only the cards that were active. Claude makes its writes
  with the MCP tools, from the calls its script prints; the script writes nothing to Anki and verifies afterwards.
  It decides `anchor` notes apart from their group and never removes the tag. `bim-review` goes through a scope
  (a topic, a search, or a file's entries) a batch at a time. It writes each batch to a file in
  `reports/review/<name>/` with a decision per note, and writes to Anki only the batch the user approved in their
  reply to that file: fields with the reset, tags, the soft delete, new `xbasic` notes (a split, a note that isn't
  `xbasic`, an entry of a file), and a move into `default`. It is not paced by the daily budget: the cards it
  resets or adds end suspended unless the user chose otherwise at the start, and it unsuspends them only when
  asked. Claude makes its writes with the MCP tools, from the calls its script prints; the script writes nothing
  to Anki, refuses a batch whose notes changed since its file was written, and verifies afterwards. It never
  changes a note outside the review's scope, never adds or removes `anchor`, and soft-deletes an `anchor` note
  only on the user's own yes for that note. `bim-revive` changes suspension only: it unsuspends the cards of
  the day's batch the user approved, and its undo suspends again the cards of a batch that were not answered
  since, never an anchor. It never unsuspends a `meta::delete-candidate` card, and holds back, suspended, the
  cards that wait for another skill: any other `meta::` tag, a leech, a note in an open `bim-review` batch, a card
  outside `default`. It never resets a card, changes a tag or a flag, or touches a deck option. The day's amount
  is the script's (the user's usual day of answers less what is due now, never-studied cards within
  `groom_budget.py`'s budget, one batch per Anki day), and only the user raises it. Claude makes its writes with
  the MCP tools, from the calls its script prints; the script writes nothing to Anki, records each batch in
  `logs/revive/` before the write, and verifies the batch and everything outside it afterwards. Asked for a
  topic that is in study, it reports that and starts nothing. `bim-quiz` asks cards in the chat and grades the
  user's typed answers. It is the only skill that rates a card (`rate_card`), and it rates only a card that Anki
  calls due in its own deck, only with the rating the user chose in that card's own dialog, and once. Every other
  answer is practice and changes nothing: a card the user left unrated, a card that is not due, and a card that
  sits in a filtered deck, where a rating would not reschedule it. Its script picks the session's cards, hands out
  one side of a card at a time (the Back only after the user answered), records the session in `reports/quiz/`,
  and checks every recorded rating against the review log; it writes nothing to Anki. Its one other change is a
  `meta::` tag on a card the user keeps failing, from one approved preview under `bim-tag`'s rules; it hands the
  card to `/bim-fix` by name. It never uses `get_due_cards` or `present_card`
  (`docs/ANKI_MCP.md` › The review tools). Its `apply` mode asks no card: Claude writes tasks from the scope's
  answered cards (in study, with an interval of a day or more), each task needing several of them, and grades the
  answers. An apply session rates nothing and writes nothing to Anki. It ends with at most three proposals for
  new cards, as facts and not as card text: the cards are `bim-write`'s, started when the user asks for them.
  `bim-routine` changes nothing in Anki itself: its script reads, and writes only its report. It starts `bim-check`,
  `bim-fsrs optimize`, and `bim-anchor audit` at their place in the order, each under its own rules and its own
  approval, stops at each one as it comes, and records a declined step as skipped. It never starts `bim-fix`,
  `bim-tag`, `bim-retire`, or `bim-revive`: it ends by naming `/bim-fix` (the oldest queued notes, with today's
  budget) and `/bim-tag`, and only lists the topics left untouched. Its next steps and its health score are advice in
  a report, never a tag. Never offer to sync with AnkiWeb: the user syncs by hand. Call `sync` only when asked.
- Q/A on `xbasic` is the only card type. A cloze or other non-`xbasic` note is never fixed in place: ask whether to
  keep the fact, write it as `xbasic` cards if so, and soft-delete the original.
- **Each kind of rule lives in one skill; the others delegate.** Card text (new or changed): `bim-write`
  (`references/card-rules.md`, `references/changing-cards.md`). Choosing and changing `topic::` / `bloom::`
  tags, and the preview/apply steps for any tag change: `bim-tag` (`references/tag-rules.md`). Whether two
  cards test the same fact, and which of the two is the better one: `bim-check` (`references/pair-rules.md`). Adding
  a leaf to a map: `bim-topic` (*Add one leaf to an existing file*). `bim-review` owns only its procedure
  (the batches, the batch file as the place of approval, the progress file) and holds no card, tag, or pair rules.
  `bim-quiz` owns how a typed answer is graded, when a rating is recorded, and how an apply task is written and
  graded (`references/apply-tasks.md`), and no card or tag rules either.
  Other skills read those files instead of restating them, and hand notes that need another skill's work to it
  (`/bim-tag`, `/bim-fix`, `/bim-topic`, `bim-write`). The table is in `docs/ANKI_SYSTEM.md` › Changing Cards.
- **The `meta::` tags are defined in one place and mirrored in five.** `docs/ANKI_SYSTEM.md` › `meta::` Tag Taxonomy
  is the definition, and `anki_health.py` reads the tags from it: keep that heading and the backticked tag names.
  When you add or retire a tag, also update `bim-write`'s `changing-cards.md` (the fix), `bim-fix`'s `playbook.md`
  (the path), `bim-check`'s `SKILL.md` (the check that proposes it), the presets and monthly workflow in
  `docs/ANKI_SEARCH.md`, and `META_CATEGORIES` in `note-types/xbasic/back.html` (the pill's category).
- Card text is HTML, not Markdown (`<code>`, `<pre>` with lines of 35 characters or fewer, no `&nbsp;`). The full rules
  are in `.claude/skills/bim-write/references/card-rules.md`.

## Note types

The repo is the source of truth for the card templates, and `bim-note-type` keeps Anki in step with it:

- **A template change starts in the repo.** Edit the files in `note-types/`, then push them with `bim-note-type`
  (`push <type>`): it shows the diff between Anki and the repo and writes only after the user approves it. Never
  paste a template into an Anki tool call by hand; the script sends the files character for character.
- **A change made in Anki comes back with `pull`**, as a working-tree change to review and commit. Never leave a
  template change only in Anki.
- **Text only.** The skill never creates or renames a note type, and never adds, removes, or renames a card template
  or a field. The user makes such a change by hand in Anki (`Tools → Manage Note Types`), then pulls.
- A folder's name is the note type's name in Anki, and its `front.html` / `back.html` are the one card template. A
  `note-type.json` in the folder says otherwise (`gio`: another name in Anki, and two card templates).
