# ANKI_MCP.md

> How to connect Claude Code to the local Anki collection through the AnkiMCP add-on, so the bim skills can work in it
> directly: `bim-write` compares new cards with your deck, adds the ones you pick, and brings back the suspended
> ones you choose, `bim-tag` changes tags,
> `bim-cram` builds cram decks, `bim-check` checks cards and tags what it finds, `bim-fix` fixes the tagged cards,
> `bim-stats` reports your progress, `bim-coverage` compares a topic's map with its cards, `bim-note-type` keeps the
> card templates the same as the repo's, `bim-anchor` looks after the `anchor` cards, `bim-fsrs` checks the FSRS
> settings against your reviews, `bim-retire` retires notes that have gone out of date, `bim-review` goes through a
> whole topic or an old file of cards in batches, `bim-revive` brings a suspended topic back a batch a day,
> `bim-quiz` asks your due cards in the chat and records the ratings you choose, and `bim-routine` runs the weekly
> and the monthly upkeep with them. `bim-topic` and `bim-preset` don't use it.

---

## What It Is

AnkiMCP is a free, open-source community project (not affiliated with Ankitects). Its Anki add-on runs an MCP server
inside the Anki desktop app. While Anki is open, any MCP client on the same machine can read and write the collection
at `http://127.0.0.1:3141/`. When Anki is closed, the server is gone. That's how the skills tell whether Anki is
running (see [How the skills check](#how-the-skills-check)).

| Item           | Value                                                                    |
|----------------|--------------------------------------------------------------------------|
| Add-on code    | `124672614` (https://ankiweb.net/shared/info/124672614)                  |
| Requires       | Anki desktop 25.07 or later. No AnkiConnect, no Node.js.                 |
| Server address | `http://127.0.0.1:3141/` (HTTP transport, local machine only by default) |
| Documentation  | https://ankimcp.ai/docs/get-started/                                     |

AnkiMCP also ships a separate CLI (`npx @ankimcp/anki-mcp-server`) and a Claude Desktop bundle. Both talk to the
AnkiConnect add-on (code `2055492159`) instead. This repository uses the add-on, not those.

---

## 1. Install the Add-on

1. Open Anki → `Tools → Add-ons → Get Add-ons…`.
2. Enter `124672614` → OK → restart Anki.
3. On first start, an "AnkiMCP Server - Setup" window may download `pydantic_core` (about 2 MB) from PyPI. This happens
   once. It needs `pypi.org` and `files.pythonhosted.org` to be reachable.
4. Check that the server is running: `Tools → AnkiMCP Server Settings…`.

The server starts automatically every time Anki opens.

---

## 2. Connect Claude Code

This repository already declares the server in `.mcp.json`:

```json
{
  "mcpServers": {
    "anki": {
      "type": "http",
      "url": "http://127.0.0.1:3141/"
    }
  }
}
```

Claude Code asks you to approve project-scoped servers the first time it starts in this folder. Approve `anki`.

To use Anki from other projects too, register it once for your user instead:

```bash
claude mcp add --scope user --transport http anki http://127.0.0.1:3141/
```

Keep the server name `anki`. The tools then appear in Claude Code as `mcp__anki__<tool>`.

---

## 3. Verify

1. Start Anki.
2. Run `claude mcp list` → `anki` shows as connected. Inside a session, `/mcp` shows the same.
3. Ask Claude: "List my Anki decks." It should answer from your collection.

### How the skills check

One script decides whether Anki can be reached: [`scripts/anki_mcp.py`](../scripts/anki_mcp.py). It reads the server
address from `.mcp.json`, calls the read-only `list_decks` tool, and, when nothing answers, asks macOS whether the Anki
app is running. Its first line is one of three states, and its second line (`Next:`) says what to do:

| State         | Meaning                                                         | What the skill does                         |
|---------------|-----------------------------------------------------------------|---------------------------------------------|
| `ANKI UP`     | The AnkiMCP server answered                                     | Loads its `mcp__anki__*` tools and goes on  |
| `ANKI CLOSED` | The Anki app isn't running                                      | Says "Start Anki to …" and stops            |
| `ANKI NO-MCP` | Anki is running, but nothing answers at the `.mcp.json` address | Says to check the add-on's server and stops |

The script can't see this session's own MCP connection, so on `ANKI UP` a skill whose `mcp__anki__*` tools don't load
says to reconnect `anki` from `/mcp` and stops.

`bim-tag`, `bim-cram`, `bim-check`, `bim-fix`, `bim-stats`, `bim-coverage`, `bim-note-type`, `bim-anchor`, `bim-fsrs`,
`bim-retire`, `bim-review`, `bim-revive`, `bim-quiz`, and `bim-routine` run the check as the skill loads (the
`` !`…` `` line in step 1 of each `SKILL.md`, allowed through the skill's `allowed-tools`), so the result is already
in front of Claude before it does anything else. `bim-cram` can instead give you the search to build the deck by
hand. `bim-write` writes its cards without Anki and runs the check once per batch, when the cards are drafted: to
compare them with the deck before it shows them, and then to add them. The scripts that read Anki
(`lint_taxonomy.py --anki`, `anki_health.py`, `groom_budget.py`, `anki_stats.py`, `anki_coverage.py`,
`anki_note_type.py`, `anki_anchor.py`, `anki_fsrs.py`, `anki_retire.py`, `anki_review.py`, `anki_revive.py`,
`anki_quiz.py`) call it through the same module, and `anki_preset.py` uses its "is Anki running" test.
`anki_routine.py` (`bim-routine`) runs those scripts one after another and reads what they report; its one call of
its own is the `find_notes` that lists the queued notes for the hand-off to `/bim-fix`. When Anki stops answering in the
middle of a run, it saves the run's state and stops, and the same command picks the run up.

The same module holds the one way to read what no add-on tool returns: `collection_path()` finds the profile's
collection file, and `copy_collection()` copies it (with its `-wal` file) into a temporary folder, which works while
Anki runs and never touches the open collection. `anki_preset.py` reads the deck preset from such a copy.
`read_revlog()` reads the review log from one and deletes it before it returns: `anki_stats.py` uses it for the
answers of a period, `anki_anchor.py` for each anchor's lapses, and `anki_fsrs.py check` for true retention and the
workload. `anki_fsrs.py optimize` opens such a copy with the `anki` package, as `anki_preset.py` does, and runs
Anki's optimizer and simulator on it. `anki_retire.py` reads every card's suspension, flag, and deck from such a
copy, because no add-on tool returns a card's flag ([The flag and suspension tools](#the-flag-and-suspension-tools)),
and checks what it read against `find_notes` before it relies on it. `anki_quiz.py` reads each card's deck,
queue, and lapses from such a copy when it plans a session, and the review log from another when the session
closes, to check the ratings that were recorded. The copy holds every card, so it is deleted when the script ends
and never enters the repo.

Run it yourself any time:

```bash
python3 scripts/anki_mcp.py check
python3 scripts/anki_mcp.py check --exit-code   # exit 0 when Anki answers, 2 when it doesn't
```

---

## Configuration

`Tools → Add-ons → AnkiMCP Server → Config` (JSON). Your changes are kept across add-on updates. Some keys apply
immediately and others need an Anki restart; the config page says which.

| Key                         | Default       | Meaning                                                                         |
|-----------------------------|---------------|---------------------------------------------------------------------------------|
| `http_enabled`              | `true`        | Serve over HTTP. With `false`, only the tunnel transport is available.          |
| `http_host`                 | `"127.0.0.1"` | Keep it. `"0.0.0.0"` exposes your collection to the network.                    |
| `http_port`                 | `3141`        | If you change it, change the URL in `.mcp.json` to match.                       |
| `http_path`                 | `""`          | Optional URL path, e.g. `"my-path"` → `http://127.0.0.1:3141/my-path/`.         |
| `http_api_key`              | `""`          | Empty means no auth. If set, clients must send `Authorization: Bearer <key>`.   |
| `disabled_tools`            | `[]`          | Hide a tool (`"sync"`) or one action (`"card_management:bury"`).                |
| `enabled_destructive_tools` | `[]`          | Opt in to `"change_note_type"` and `"model_fields:remove"` (hidden by default). |
| `max_notes_per_batch`       | `100`         | Upper limit for one `add_notes` call.                                           |
| `log_to_file`               | `false`       | Write `user_files/ankimcp.log`, with secrets redacted.                          |

If you set `http_api_key`, add the header to `.mcp.json`:

```json
"anki": {
  "type": "http",
  "url": "http://127.0.0.1:3141/",
  "headers": { "Authorization": "Bearer ${ANKI_MCP_KEY}" }
}
```

Then export `ANKI_MCP_KEY` in your shell. Never commit the key itself.

---

## Tools Used by the Skills

| Tool                    | Skill                                                                                                                                                                  | Used for                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
|-------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `list_decks`            | `anki_mcp.py`, `bim-cram`, `bim-write`                                                                                                                                 | The Anki check; deck names for `bim-cram`; the `default` deck for `bim-write`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| `model_field_names`     | `bim-write`, `bim-note-type`                                                                                                                                           | Confirming that `xbasic` has `Front` and `Back` fields; checking the fields a template refers to                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| `model_names`           | `bim-note-type`                                                                                                                                                        | The note types in Anki, to pair them with the folders in `note-types/` (read-only)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `model_templates`       | `bim-note-type`                                                                                                                                                        | The Front and Back of each card template of a note type (read-only)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| `model_styling`         | `bim-note-type`                                                                                                                                                        | A note type's CSS (read-only)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| `update_model_*`        | `bim-note-type`                                                                                                                                                        | `update_model_templates` (full replace) and `update_model_styling`: pushing the changed parts from `note-types/` after you approve the diff                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| `add_notes`             | `bim-write`, `bim-fix`, `bim-review`                                                                                                                                   | Adding the selected cards to `default` in one batch, with duplicate checking; the new cards of a split; `bim-review` adds the new notes of an approved batch (a split, a replaced note, an entry of a file)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| `find_notes`            | `bim-tag`, `bim-write`, `bim-cram`, `bim-check`, `bim-fix`, `bim-stats`, `bim-anchor`, `bim-fsrs`, `bim-retire`, `bim-review`, `bim-revive`, `bim-quiz`, `bim-routine` | Finding the notes that match a search; `bim-cram` and `bim-stats` use it to count notes; `bim-anchor` places each anchor in a recall band with `prop:r` searches; `bim-fsrs` counts the reviews already scheduled; `bim-retire` finds a topic's notes with it and checks its own reading of the cards against it; `bim-routine` lists the notes of the `meta::` queue with it, oldest first, for the hand-off to `/bim-fix`; `bim-write` and `bim-fix` read `default` through `anki_health.py --drafts` to compare new cards with it; `bim-review` finds the notes of its scope with it, and checks its reading of the cards' suspension against it; `bim-revive` finds a topic's notes with it, checks its reading of the cards against it, and checks its recall numbers against a `prop:r` search; `bim-quiz` finds the due cards of its scope with it (`is:due`), and asks it again before a rating is allowed |
| `notes_info`            | `bim-tag`, `bim-write`, `bim-check`, `bim-fix`, `bim-anchor`, `bim-retire`, `bim-review`, `bim-quiz`                                                                   | Reading each note's fields, current tags, and card IDs; `bim-write` reads the notes a new card overlaps; `bim-review` reads the notes of a batch for its AS IS, and again before and after it applies the batch; `bim-quiz` reads one field of one note at a time: the Front to ask, the Back only once you have answered                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| `tag_batch`             | `bim-tag`, `bim-check`, `bim-fix`, `bim-write`, `bim-anchor`, `bim-retire`, `bim-review`, `bim-quiz`                                                                   | Changing tags after you confirm the preview; `tag_replace`, `tag_add`, `tag_remove` too. `bim-write` adds only a `meta::` tag you chose for a note its new card overlaps; `bim-anchor` adds `meta::` tags and removes `anchor` from the notes you confirmed; `bim-retire` adds `meta::delete-candidate::obsolete` or `meta::not-sure`, and its undo removes the tag it added; `bim-review` changes the tags of an approved batch, from the calls its script prints; `bim-quiz` adds a `meta::` tag to a card you keep failing                                                                                                                                                                                                                                                                                                                                                                                      |
| `tag_list`              | `lint_taxonomy.py --anki`, `bim-stats`, `bim-coverage`                                                                                                                 | Reading every tag in the collection: to check card tags against `topic/` (`bim-coverage` runs the linter for its tag-drift check), and to list the `meta::` tags in use (read-only)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| `update_note_fields`    | `bim-fix`, `bim-write`                                                                                                                                                 | Rewriting a note's Front and Back after you approve the AS IS / TO BE preview; `bim-write` only for a suspended note that comes back with a new text                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| `update_notes`          | `bim-review`                                                                                                                                                           | Rewriting the Front and Back of the notes an approved batch rewrites, a few notes a call                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| `card_forget`           | `bim-fix`, `bim-review`, `bim-write`                                                                                                                                   | Resetting every card whose Front or Back changed, so it is learned again as new; `bim-review` resets the cards a batch rewrites; `bim-write` resets a suspended card it rewrote                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| `card_change_deck`      | `bim-fix`, `bim-review`                                                                                                                                                | Moving a fixed card from another deck into `default`, when you agree; moving it back on an undo; `bim-review` moves the kept notes of a batch into `default`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| `card_unsuspend`        | `bim-fix`, `bim-retire`, `bim-review`, `bim-revive`, `bim-write`                                                                                                       | Unsuspending a fixed card, when you agree; `bim-retire undo` unsuspends the cards that were active before the run, and no others; `bim-review` unsuspends the cards a review parked, only when you ask; `bim-revive` unsuspends the cards of the day's batch you approved; `bim-write` unsuspends the suspended cards you chose to bring back with a batch                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| `cards_stats`           | `bim-fix`, `bim-stats`, `bim-coverage`, `bim-fsrs`                                                                                                                     | Each card's state, interval, and tags (read-only): the review load for the daily reset budget (`groom_budget.py`), the progress report (`anki_stats.py`), the cards per tag of a topic (`anki_coverage.py`), and the cards on the `Default` preset (`anki_fsrs.py`)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| `get_card_memory_state` | `bim-anchor`                                                                                                                                                           | Each anchor card's state, interval, lapses, and FSRS stability and difficulty (read-only, `anki_anchor.py`). Its `retrievability` is not Anki's: see [The flag and suspension tools](#the-flag-and-suspension-tools)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| `get_fsrs_params`       | `bim-fsrs`                                                                                                                                                             | The `Default` preset's desired retention, weights, and decks (read-only, `anki_fsrs.py`); checking a change after it is applied. Its `max_interval` is not the one in force ([The FSRS tools](#the-fsrs-tools))                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| `set_fsrs_params`       | `bim-fsrs`                                                                                                                                                             | Changing the desired retention of the `Default` preset after you approve the proposal. Never the weights or the maximum interval                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| `filtered_deck_*`       | `bim-cram`                                                                                                                                                             | `upsert`, `get_info`, `rebuild`, `empty`, `delete` the no-reschedule cram deck                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| `card_set_flag`         | `bim-check`, `bim-fix`, `bim-retire`, `bim-review`, `bim-write`; Claude when you ask                                                                                   | Soft delete: red flag (`flag: 1`) on a deletion candidate; `flag: 0` clears it. `bim-retire undo` puts back the flag a card had before                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| `card_suspend`          | `bim-check`, `bim-fix`, `bim-retire`, `bim-review`, `bim-revive`, `bim-write`; Claude when you ask                                                                     | Soft delete: suspending a deletion candidate; `card_unsuspend` restores it. `bim-review` also suspends the cards a batch resets or adds, so a big review adds no reviews by itself. `bim-revive undo` suspends again the cards a batch brought back that were not answered since                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| `rate_card`             | `bim-quiz`                                                                                                                                                             | Recording the rating you chose for a due card, one card a call, after you answered its question in the chat. No other skill rates a card ([The review tools](#the-review-tools))                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| `gui_undo`              | `bim-quiz`, only when you ask                                                                                                                                          | Taking back a rating right after it was recorded: it undoes the last change in Anki, whatever that was                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| `sync`                  | any, only when you ask                                                                                                                                                 | Syncing with AnkiWeb; no skill offers it                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |

The add-on exposes about 40 more tools, covering review, card management, tags, FSRS, media, and
Anki's GUI windows. See https://ankimcp.ai/docs/reference/addon/tools/.

### Destructive tools are blocked

Claude never destroys anything in the collection. A note that should go is tagged `meta::delete-candidate::<reason>`,
red-flagged, and suspended, and you delete it by hand after review ([`ANKI_SYSTEM.md` › Deleting
Cards](ANKI_SYSTEM.md#deleting-cards)). Three layers enforce it:

1. **Guard hook** (deterministic): `.claude/settings.json` runs `.claude/hooks/anki_guard.py` before every
   `mcp__anki__*` call. It denies the tools below whatever their arguments, plus `sync` with `resolve: upload` or
   `download` (a full sync overwrites one side), and `update_notes` / `update_note_fields` calls that would empty a
   field: a value with no text and no media (markup such as `<br>` alone counts as empty), or a find-and-replace
   (`old_str` / `new_str`) that puts nothing in the text's place. It also denies the FSRS writes that go wrong
   ([The FSRS tools](#the-fsrs-tools)). Input it can't parse is blocked too.
2. **Deny rules**: the same tools in `permissions.deny` of `.claude/settings.json`.
3. **Skills**: every skill lists these tools in its `disallowed-tools` frontmatter. Every skill except `bim-fix` and
   `bim-review`, the two that edit the text of active cards, also blocks `update_notes` and `card_change_deck`, and
   every one except these and `bim-write`, which can rewrite a suspended card it brings back, blocks
   `update_note_fields` and `card_forget`. Claude Code applies a skill's `disallowed-tools` only until your next message
   after the turn that invokes the skill, so this layer backs up the skill's own rules; layers 1 and 2 hold for the
   whole session.

| Blocked tool         | Why                                                              |
|----------------------|------------------------------------------------------------------|
| `delete_notes`       | Deletes notes                                                    |
| `delete_media_file`  | Deletes a media file                                             |
| `model_field_remove` | Removes a field and its content from every note of the note type |
| `change_note_type`   | Can drop field content                                           |
| `tag_clear_unused`   | Deletes tags                                                     |

`filtered_deck_delete` stays allowed: it removes only a filtered deck and returns its cards home with their scheduling
untouched, so no data is lost.

`card_forget` stays allowed too: `bim-fix`, `bim-review`, and `bim-write` reset every card whose Front or Back they
change, because the card's memory state belongs to the old card. They reset only the cards you approved, back to new,
and the review log keeps their history ([`ANKI_SYSTEM.md` › Changing Cards](ANKI_SYSTEM.md#changing-cards)).
All three pass `restore_position: false`, so a reset card goes to the end of the new queue. The default puts it back at
the position it had when it was created, and a card created while Anki's new-card counter was wrong gets that
number back: over 1,000,000, which Check Database reports as "a due number >= 1,000,000".

When you add a tool to the list, change all three layers. To hide the tools from every client, not only Claude Code,
add them to the add-on's `disabled_tools` as well.

### The FSRS tools

The add-on has three FSRS tools. Not everything they offer works as it reads (checked on Anki 26.09, on a copy of
the collection), so `bim-fsrs` uses them narrowly and the guard hook blocks the rest:

| Tool                   | What it does                                                    | Here                                             |
|------------------------|-----------------------------------------------------------------|--------------------------------------------------|
| `get_fsrs_params`      | Reads each preset's weights, desired retention, and decks       | Used. Its `max_interval` is not the one in force |
| `set_fsrs_params`      | Writes the desired retention, the weights, the maximum interval | Desired retention only, after you approve it     |
| `optimize_fsrs_params` | Runs Anki's optimizer; `apply_results` saves the weights        | Not used. `apply_results: true` is blocked       |

- **Weights are saved in Anki, not through the add-on.** Both tools save weights with a plain write of the preset.
  Anki's own `Deck Options → FSRS → Optimize → Save` also recomputes every card's stored memory state (stability and
  difficulty) under the new weights; the plain write leaves them on the old weights until each card's next review.
  `set_fsrs_params` also checks for 19 weights where FSRS-6 has 21.
- **The maximum interval is set in Anki.** `set_fsrs_params` writes a top-level `maxIvl` key and `get_fsrs_params`
  reads it back, but Anki keeps the maximum interval elsewhere in the preset (`rev.maxIvl`) and ignores that key. The
  call reports success and changes nothing. The value in force is in `backup/anki-default-preset.json` and in
  `/bim-fsrs check`.
- **The dry run happens on a copy.** `optimize_fsrs_params` without `apply_results` leaves the collection as it was,
  but the add-on refreshes Anki's main window after it, and it doesn't say how well either set of weights fits.
  `anki_fsrs.py optimize` runs the same optimizer on a private copy of the collection, with the fit of both sets of
  weights and Anki's workload simulator.
- **The desired retention is safe to set.** It takes effect at each card's next review. Nothing is rescheduled, and
  no memory state depends on it.

The guard hook denies `optimize_fsrs_params` with `apply_results: true`, and `set_fsrs_params` with `fsrs_params` or
`max_interval`. These calls are not in the deny rules, which can't see arguments, and not among the destructive tools:
a preset change loses no card data, and `bim-preset` restores the whole preset from its backup.

### The review tools

The add-on has three tools for a review session outside Anki's window. `bim-quiz` uses one of them (read in the
add-on's source; what a rating does was checked on Anki 26.09, on a copy of the collection):

| Tool            | What it does                                                | Here                                              |
|-----------------|-------------------------------------------------------------|---------------------------------------------------|
| `get_due_cards` | Returns the next card of one deck, in the scheduler's order | Not used                                          |
| `present_card`  | Returns one side of a card as rendered HTML                 | Not used                                          |
| `rate_card`     | Answers a card with a rating, as the review screen does     | Used: a due card, with the rating you chose       |

- **`get_due_cards` knows one deck and no search.** It can't return a topic's due cards. It returns the same card
  again for as long as that card is unrated, so a quiz couldn't leave a card as practice. And it makes the deck the
  selected one in Anki as it reads. `anki_quiz.py` lists the due cards itself: Anki's own `is:due` search for the
  scope, and each card's state from a private copy of the collection file.
- **`present_card` sends the card template with every side.** For `xbasic` that is the whole stylesheet and the
  template's scripts: about 11 KB a call, twice a card. `anki_quiz.py` reads the one field it needs with
  `notes_info` (the Front to ask, the Back only once you have answered) and turns the card's HTML into chat text.
- **`rate_card` checks nothing.** It answers whatever card it is given. A card that is not due is rescheduled as an
  early review. A suspended card is unsuspended and rescheduled. A card in a filtered deck that doesn't reschedule
  is only sent home. So `bim-quiz` allows a rating only for a card that Anki calls due in its own deck, and asks
  Anki again just before it.
- **A filtered deck calls every card due.** `is:due` matches each card that sits in one, whatever its real due
  day, and `deck:default` matches it too, by its home deck. The script reads which cards sit in a filtered deck
  from the copy, and never lets one be rated.
- **A rating carries no answer time.** The tool starts the card's timer and answers at once, so the review log
  holds 0 seconds for it. The answer counts as a review everywhere; the time in `/bim-stats` and in Anki's
  statistics leaves quiz answers out. FSRS doesn't use the answer time.
- **Its `next_review` date can be a day early.** The tool adds the due day to the collection's creation time. This
  collection was created at 23:00, an hour before the day that Anki counts from, so the date it returns is the day
  before the real one. `new_interval` is right, and `bim-quiz` reports that.
- **Again starts relearning at once.** The card is due again within Anki's learn-ahead time, so a quiz started
  right afterwards may ask it again.
- **A rating is one undo step.** Anki's `Edit → Undo` takes back the last one. `gui_undo` does the same and
  undoes whatever was last, so it is called only when you ask, right after the rating. Rating a card again is not
  a correction: it records a second answer.
- **Not beside Anki's own review screen.** A card that is on screen there doesn't know it was rated from the
  chat, and answering it records a second answer. `bim-quiz` says so when a session with due cards starts.

None of the three is blocked: none destroys data, and a rating can be undone. Claude makes each `rate_card` call,
one card at a time, so the guard hook and the deny rules see it. `anki_quiz.py close` then compares the review
log with the session: each rating recorded is there once, and no other card of the session got an answer.

### The flag and suspension tools

The soft delete uses three card tools, and `bim-retire` uses them on whole groups, so what each really does
matters (read in the add-on's source, and checked on Anki 26.09 with a retirement and its undo):

- **No tool returns a card's flag.** `cards_stats` and `get_card_memory_state` give a card's queue, so whether it
  is suspended, but not its flag. `find_notes` with `flag:1` answers per note, not per card. `bim-retire`'s script
  reads both from a private copy of the collection file and checks them against `find_notes`. `bim-review`'s script
  reads each card's deck, suspension, and flag the same way.
- **A card has one flag.** `card_set_flag` replaces it: a red flag on a card that was orange loses the orange
  unless it was written down first. `bim-retire` records every card's flag before it sets one, and its undo puts
  that flag back.
- **`card_suspend` and `card_set_flag` report Anki's own count.** `bim-retire` sends each only the cards that need
  the change, so the count equals the number sent.
- **`card_unsuspend` reports the number of IDs it was sent,** whatever it changed. It calls Anki's "restore buried
  and suspended cards", so it also unburies a buried card. Never read its count as a result: `anki_retire.py
  verify` reads the cards back.
- **Suspending keeps everything else.** The card keeps its interval, due date, and memory state, and a card that
  sits in a filtered deck stays there. Unsuspending puts it back in the queue it came from.

- **A suspended card's due day is only in the collection file.** `is:due` and `prop:due` skip suspended cards, so
  a search for the overdue cards of a suspended topic finds none. `prop:r` works on them. `bim-revive`'s script
  reads each card's due day from a private copy of the collection file, works out Anki's day number from the
  collection's creation date (in the time zone it was created in) and the rollover hour, and checks the number
  against a `prop:due` search on a card in review.
- **`get_card_memory_state` returns a `retrievability` that is not Anki's.** On Anki 26.09 it read 0.58 for a card
  far past its due day where the `prop:r` search put the card at 0.77. `bim-anchor` uses the tool for stability
  only and places cards in recall bands with `prop:r` searches. `bim-revive` works recall out from the card's
  stored stability and decay and the time since its last answer, which reproduces `prop:r`, and checks it against
  that search.

None of the three is destructive, so none is blocked. They are the reason a retirement is recorded first: most of
a deck can be suspended for another reason (a recovery), and "unsuspend everything that was retired" would bring
those cards back too. Such cards come back in two ways, and never a deletion candidate: `bim-revive`, a topic at a
time and a batch a day, and `bim-write`, the suspended cards you choose with a batch of new ones.

### The one script that writes

Every script reads Anki through `anki_mcp.py`, and one of them also writes through it: `anki_note_type.py push`
(`bim-note-type`). A script's call goes straight to the add-on, so the guard hook and the deny rules don't see it. The
script holds its own limits instead:

- It calls two write tools only, `update_model_templates` and `update_model_styling`, and sends the files in
  `note-types/` character for character.
- It writes only with the token that its `diff` printed, so the push is the one you approved: if a file or Anki
  changed after the diff, it refuses.
- It never creates a note type and never adds, removes, or renames a card template or a field. It refuses an empty
  file, and a front template that shows no field (Anki offers blank cards for deletion).
- It saves the text it replaces to `backup/note-types/<timestamp>/` first, and reads the new text back to check.

`anki_retire.py` (`bim-retire`) is the opposite case: its changes touch many cards, and it writes none of them. It
writes the record of each card's state to `logs/retire/`, prints the calls, and reads Anki back afterwards.
Claude makes the calls with the tools above, so the guard hook and the deny rules see every one of them.
`anki_review.py` (`bim-review`) works the same way for a batch of a review: it writes each note's prior state to
`logs/groom/`, prints the calls, new card text included, and reads every note and card of the batch back.
`anki_revive.py` (`bim-revive`) does it for a day's batch of a revival: it writes the batch's cards and every
other suspended card to `logs/revive/`, prints the `card_unsuspend` calls, and reads back both the batch
and everything outside it, so a card that came back by a mistyped ID shows.
`anki_quiz.py` (`bim-quiz`) writes nothing to Anki either: it says for each card whether a rating is allowed,
Claude calls `rate_card` with the rating you chose, and the script reads the review log back when the session
closes ([The review tools](#the-review-tools)).

Both write tools report `will_force_full_sync`: whether the next sync will be a full one-way sync. Editing template
text doesn't cause one, but the flag is collection-wide, so the skill reports it after every push.

---

## Troubleshooting

| Symptom                                         | Fix                                                                                        |
|-------------------------------------------------|--------------------------------------------------------------------------------------------|
| `anki` shows as failed or not connected         | Start Anki, then reconnect from `/mcp` or restart Claude Code.                             |
| New tools missing after an add-on update        | Restart Claude Code. Clients read the tool list only when they connect.                    |
| A note edit reports success but nothing changes | The note is open in Anki's Browse window. Deselect it or close Browse, then retry.         |
| First-run setup download fails                  | Allow `pypi.org` and `files.pythonhosted.org`, then restart Anki (it retries each launch). |
| HTTP 421 "Invalid Host header"                  | Only when reaching Anki through a proxy or tunnel: add the host to `http_allowed_hosts`.   |

Logs: `Tools → AnkiMCP Server Settings…` → **Open log folder** or **Copy diagnostics**.

---

## Security Notes

- The server listens on `127.0.0.1` only, so nothing outside your machine can reach it unless you change `http_host`.
- There's no authentication by default. Any local process can read and change your collection while Anki is open. Set
  `http_api_key` if that matters to you.
- Destructive note-type changes are off until you opt in through `enabled_destructive_tools`.
- To reach Anki from claude.ai or mobile, the add-on offers a sign-in tunnel (`Tools → AnkiMCP Server Settings… →
  Connect Tunnel`). This setup doesn't need it.
