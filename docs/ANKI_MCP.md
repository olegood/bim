# ANKI_MCP.md

> How to connect Claude Code to the local Anki collection through the AnkiMCP add-on, so the bim skills can work in it
> directly: `bim-write` adds the cards you pick, `bim-tag` changes tags, `bim-cram` builds cram decks,
> `bim-check` checks cards and tags what it finds, `bim-fix` fixes the tagged cards, `bim-stats` reports your
> progress, `bim-coverage` compares a topic's map with its cards, and `bim-note-type` keeps the card templates the
> same as the repo's. `bim-topic` and `bim-preset` don't use it.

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

`bim-tag`, `bim-cram`, `bim-check`, `bim-fix`, `bim-stats`, `bim-coverage`, `bim-note-type`, and `bim-anchor` run the
check as the skill loads (the `` !`…` `` line in step 1 of each `SKILL.md`, allowed through the skill's
`allowed-tools`), so the result is already in front of Claude before it does anything else. `bim-cram` can instead give
you the search to build the deck by hand. `bim-write` writes its cards without Anki and runs the check only when it
offers to add them. The scripts that read Anki (`lint_taxonomy.py --anki`, `anki_health.py`, `groom_budget.py`,
`anki_stats.py`, `anki_coverage.py`, `anki_note_type.py`, `anki_anchor.py`) call it through the same module, and
`anki_preset.py` uses its "is Anki running" test.

The same module holds the one way to read what no add-on tool returns: `collection_path()` finds the profile's
collection file, and `copy_collection()` copies it (with its `-wal` file) into a temporary folder, which works while
Anki runs and never touches the open collection. `anki_preset.py` reads the deck preset from such a copy.
`read_revlog()` reads the review log from one and deletes it before it returns: `anki_stats.py` uses it for the
answers of a period, and `anki_anchor.py` for each anchor's lapses. The copy holds every card, so it is deleted when
the script ends and never enters the repo.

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

| Tool                    | Skill                                                                    | Used for                                                                                                                                                                                                                       |
|-------------------------|--------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `list_decks`            | `anki_mcp.py`, `bim-cram`, `bim-write`                                   | The Anki check; deck names for `bim-cram`; the `default` deck for `bim-write`                                                                                                                                                  |
| `model_field_names`     | `bim-write`, `bim-note-type`                                             | Confirming that `xbasic` has `Front` and `Back` fields; checking the fields a template refers to                                                                                                                               |
| `model_names`           | `bim-note-type`                                                          | The note types in Anki, to pair them with the folders in `note-types/` (read-only)                                                                                                                                             |
| `model_templates`       | `bim-note-type`                                                          | The Front and Back of each card template of a note type (read-only)                                                                                                                                                            |
| `model_styling`         | `bim-note-type`                                                          | A note type's CSS (read-only)                                                                                                                                                                                                  |
| `update_model_*`        | `bim-note-type`                                                          | `update_model_templates` (full replace) and `update_model_styling`: pushing the changed parts from `note-types/` after you approve the diff                                                                                    |
| `add_notes`             | `bim-write`, `bim-fix`                                                   | Adding the selected cards to `default` in one batch, with duplicate checking; the new cards of a split                                                                                                                         |
| `find_notes`            | `bim-tag`, `bim-cram`, `bim-check`, `bim-fix`, `bim-stats`, `bim-anchor` | Finding the notes that match a search; `bim-cram` and `bim-stats` use it to count notes; `bim-anchor` places each anchor in a recall band with `prop:r` searches                                                               |
| `notes_info`            | `bim-tag`, `bim-check`, `bim-fix`, `bim-anchor`                          | Reading each note's fields, current tags, and card IDs                                                                                                                                                                         |
| `tag_batch`             | `bim-tag`, `bim-check`, `bim-fix`, `bim-write`, `bim-anchor`             | Changing tags after you confirm the preview; `tag_replace`, `tag_add`, `tag_remove` too. `bim-write` adds only a `meta::` tag you agreed to; `bim-anchor` adds `meta::` tags and removes `anchor` from the notes you confirmed |
| `tag_list`              | `lint_taxonomy.py --anki`, `bim-stats`, `bim-coverage`                   | Reading every tag in the collection: to check card tags against `topic/` (`bim-coverage` runs the linter for its tag-drift check), and to list the `meta::` tags in use (read-only)                                            |
| `update_note_fields`    | `bim-fix`                                                                | Rewriting a note's Front and Back after you approve the AS IS / TO BE preview                                                                                                                                                  |
| `card_forget`           | `bim-fix`                                                                | Resetting every card whose Front or Back changed, so it is learned again as new                                                                                                                                                |
| `card_change_deck`      | `bim-fix`                                                                | Moving a fixed card from a legacy deck into `default`, when you agree; moving it back on an undo                                                                                                                               |
| `card_unsuspend`        | `bim-fix`                                                                | Unsuspending a fixed card, when you agree                                                                                                                                                                                      |
| `cards_stats`           | `bim-fix`, `bim-stats`, `bim-coverage`                                   | Each card's state, interval, and tags (read-only): the review load for the daily reset budget (`groom_budget.py`), the progress report (`anki_stats.py`), and the cards per tag of a topic (`anki_coverage.py`)                |
| `get_card_memory_state` | `bim-anchor`                                                             | Each anchor card's state, interval, lapses, and FSRS stability and difficulty (read-only, `anki_anchor.py`)                                                                                                                    |
| `filtered_deck_*`       | `bim-cram`                                                               | `upsert`, `get_info`, `rebuild`, `empty`, `delete` the no-reschedule cram deck                                                                                                                                                 |
| `card_set_flag`         | `bim-check`, `bim-fix`; any on request                                   | Soft delete: red flag (`flag: 1`) on a deletion candidate; `flag: 0` clears it                                                                                                                                                 |
| `card_suspend`          | `bim-check`, `bim-fix`; any on request                                   | Soft delete: suspending a deletion candidate; `card_unsuspend` restores it                                                                                                                                                     |
| `sync`                  | any, only when you ask                                                   | Syncing with AnkiWeb; no skill offers it                                                                                                                                                                                       |

The add-on exposes about 40 more tools, covering review, card management, tags, FSRS, media, and
Anki's GUI windows. See https://ankimcp.ai/docs/reference/addon/tools/.

### Destructive tools are blocked

Claude never destroys anything in the collection. A note that should go is tagged `meta::delete-candidate::<reason>`,
red-flagged, and suspended, and you delete it by hand after review ([`ANKI_SYSTEM.md` › Deleting
Cards](ANKI_SYSTEM.md#deleting-cards)). Three layers enforce it:

1. **Guard hook** (deterministic): `.claude/settings.json` runs `.claude/hooks/anki_guard.py` before every
   `mcp__anki__*` call. It denies the tools below whatever their arguments, plus `sync` with `resolve: upload` or
   `download` (a full sync overwrites one side), and `update_notes` / `update_note_fields` calls that set a field to an
   empty value. Input it can't parse is blocked too.
2. **Deny rules**: the same tools in `permissions.deny` of `.claude/settings.json`.
3. **Skills**: every skill lists these tools in its `disallowed-tools` frontmatter. Every skill except `bim-fix`, the
   only one that edits card text or resets cards, also blocks `update_note_fields`, `update_notes`, `card_forget`, and
   `card_change_deck`. Claude Code applies a skill's `disallowed-tools` only until your next message after the turn
   that invokes the skill, so this layer backs up the skill's own rules; layers 1 and 2 hold for the whole session.

| Blocked tool         | Why                                                              |
|----------------------|------------------------------------------------------------------|
| `delete_notes`       | Deletes notes                                                    |
| `delete_media_file`  | Deletes a media file                                             |
| `model_field_remove` | Removes a field and its content from every note of the note type |
| `change_note_type`   | Can drop field content                                           |
| `tag_clear_unused`   | Deletes tags                                                     |

`filtered_deck_delete` stays allowed: it removes only a filtered deck and returns its cards home with their scheduling
untouched, so no data is lost.

`card_forget` stays allowed too: `bim-fix` resets every card whose Front or Back it changes, because the card's
memory state belongs to the old card. It resets only the cards you approved, back to new, and the review log keeps
their history ([`ANKI_SYSTEM.md` › Changing Cards](ANKI_SYSTEM.md#changing-cards)).

When you add a tool to the list, change all three layers. To hide the tools from every client, not only Claude Code,
add them to the add-on's `disabled_tools` as well.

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
