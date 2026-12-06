---
name: bim-retire
description: >
  Retire knowledge that is out of date: the cards of an old framework version, a replaced book edition, a course or a tool the user has moved on from. Finds the notes by topic:: or source::, groups them, checks the current version or edition in the official documentation, and recommends one of three things per group, which the user decides: soft-delete it as meta::delete-candidate::obsolete, queue it with meta::not-sure for bim-fix to check against the current version, or keep it. Records every card's suspension and flag before it changes anything, so undo brings a run back exactly: the tag removed, each card's own flag restored, and only the cards that were active unsuspended. Use when the user says a topic, version, book, edition, or course is outdated, obsolete, deprecated, or replaced, wants to retire, archive, or clear out old cards by topic or source, asks which of a topic's cards are still current, or wants to bring retired cards back.
argument-hint: "<topic | source:: tag | anki search> | undo [run]"
effort: high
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
  version: "1.0.2"
---

# BIM Retire

Handle knowledge that has gone out of date, a group of notes at a time. The user names what is outdated (a topic, a
`source::`, a search); this skill finds the notes, groups them, brings the evidence, and recommends. **The user
decides each group.** There are three outcomes and no fourth: the collection has no "historical" marker.

| Decision   | What it means                           | What changes, after approval                                                  |
|------------|-----------------------------------------|-------------------------------------------------------------------------------|
| `obsolete` | The thing is gone or replaced           | The soft delete: `meta::delete-candidate::obsolete`, a red flag, a suspension |
| `not-sure` | It still exists; details may have moved | `meta::not-sure`: `bim-fix` checks each card. The cards stay in review        |
| `keep`     | It doesn't depend on the version        | Nothing                                                                       |

The user deletes a soft-deleted note by hand, after review
([`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../docs/ANKI_SYSTEM.md#deleting-cards)).

This skill's script finds, groups, records, and verifies. It makes no write to Anki: you make the writes, with four
tools (`tag_batch`, `card_set_flag`, `card_suspend`, and for an undo `card_unsuspend`), from the calls the script
prints, and only after the user approved the preview.

It never changes a note's fields, note type, deck, or scheduling, never adds or removes `anchor`, and **never
deletes a note**. Everything else goes to the skill that owns it, by naming the command for the user to run:

- checking and correcting the queued cards → `/bim-fix`, which paces itself with its daily budget;
- the knowledge map → `/bim-topic <topic>`, with the list of [step 8](#8-report);
- cards on the current version → `bim-write` ("Let's learn <topic>");
- an anchor that should stop being one → `/bim-anchor audit`.

`topic/` and `docs/` are read-only reference material. Never edit them while using this skill.

## 1. Check Anki

!`python3 ${CLAUDE_PROJECT_DIR}/scripts/anki_mcp.py check --for "retire cards"`

Do what the `Next:` line above says before anything else: don't read files, run scripts, or ask questions until it
says go on. Every skill that needs Anki runs this same check
([`docs/ANKI_MCP.md` › How the skills check](../../../docs/ANKI_MCP.md#how-the-skills-check)). If no `ANKI` line
appears above, run `python3 scripts/anki_mcp.py check --for "retire cards"` from the repo root and follow its
output.

The tools to load with ToolSearch: `notes_info`, `tag_batch`, `card_set_flag`, `card_suspend`, `card_unsuspend`.
Add `tag_list` and `find_notes` when a source has to be found first (step 2).

## 2. Mode and scope

From `$ARGUMENTS` or the user's message:

| Argument                             | Meaning                           | Script                                    |
|--------------------------------------|-----------------------------------|-------------------------------------------|
| a topic (`spring`, `topic::k8s`)     | Every note under the topic's root | `--query 'tag:topic::<root>' --by source` |
| a branch (`topic::spring::security`) | The notes under that tag          | `--query 'tag:<tag>' --by source`         |
| a source (`source::book::…`)         | Every note with that source       | `--query 'tag:<source>' --by topic`       |
| an Anki search                       | What it matches, passed as given  | `--query '<search>'`                      |
| `undo`, `undo <run>`                 | Bring a run back (step 9)         | `runs`, `undo <run>`                      |

With no argument, ask what is out of date. Never plan the whole collection.

Find a topic's root in its file, never from memory:

```bash
grep -m1 -H '^\*\*Root:\*\*' topic/*.md
```

A tag search matches the tag and everything under it, so `tag:topic::spring` needs no `::*`. A source is given as
its full tag; when the user names a book or a course loosely, find the tag with `tag_list` or a `find_notes` count
and confirm it. The search covers every deck, not only `default`: knowledge is out of date wherever its card sits,
and the plan says which decks hold the notes.

Read once per conversation: [`docs/ANKI_SYSTEM.md`](../../../docs/ANKI_SYSTEM.md) (`meta::` Tag Taxonomy, anchor,
Changing Cards, Deleting Cards) and `bim-tag`'s
[Change tags on existing notes](../bim-tag/references/tag-rules.md#change-tags-on-existing-notes).

## 3. Find and group

From the repo root:

```bash
python3 .claude/skills/bim-retire/scripts/anki_retire.py plan --query '<search>' --by <topic|source|both> \
  --json <scratchpad>/retire-plan.json
```

It takes about a second and changes nothing. It finds the notes with `find_notes`, and reads every note's tags and
every card's suspension, flag, and deck from a copy of the collection file that it makes in a temporary folder and
deletes before it ends. Never copy the collection yourself. It checks that copy against Anki and refuses to go on
when the two disagree.

**A group** is the set of notes you decide together:

- `--by source` (a topic scope): one group per source. A note with two `source::` tags, a book and its docs, is in
  the group of that pair, so every note is in exactly one group.
- `--by topic` (a source scope): one group per topic area, `topic::<root>::<area>`. `--depth 2` goes a level deeper,
  `--depth 0` stops at the root. A note with tags in two areas is in the group of that pair.
- `--by both`: one group per source and area. Use it to split a group that turned out mixed, on a narrower search.

How to read the output:

- **The state line**: how many cards are active and suspended, how many carry a flag of their own, how many notes
  are anchors, and how many are already deletion candidates or already carry `meta::not-sure`.
- **The topic files**: each root in the scope, the file that owns it, and the file's `**Version:**` line: what the
  map says it was written for.
- **The table**: one row per group, largest first. `Added` is when its notes were written. `--limit 0` prints every
  group; the JSON holds them all, with each note's first field.
- **Notes to read per group**: up to eight note IDs spread over the group, for step 4.

More than about 15 groups is too many to decide: plan again with a coarser grouping, or narrow the search and take
the scope in parts.

## 4. Gather the evidence

The user decides; you make the decision easy. For each group, bring three things.

**What the cards were written against.** The `source::` tag (an edition, a course, a product's docs), the topic
file's Version line, and the `Added` dates.

**What is current.** Check the official source, never memory: the product's release notes or version and
end-of-life page, the publisher's page for a book's edition, the course's own page. Group the lookups by product,
so one page serves several groups. Note the URL and the date for the report. What you can't confirm, say so.

**Whether the group depends on the version.** Read the group's sample notes with `notes_info`; in a group of 25
notes or fewer, read them all. Sort what you see:

- the card is about something removed or replaced wholesale (a deleted class, a retired command, a superseded
  spec) → `obsolete`;
- the thing still exists and its details changed (a renamed flag, a new default, a deprecated API with a
  successor) → `not-sure`;
- concepts, mechanisms, and stable commands that read the same in the current version → `keep`.

Then recommend one decision per group, with the reason in a line. Rules for the recommendation:

- **When a sample is mixed, say so.** Offer to split the group (`--by both`, a deeper `--depth`, a narrower search)
  or to go note by note, instead of forcing one answer on it.
- **In doubt between `obsolete` and `not-sure`, recommend `not-sure`.** It loses nothing: `bim-fix` reads each card.
- **`not-sure` has a cost: say it.** Every note joins `bim-fix`'s queue, each corrected card is reset, and the
  daily budget fixes a few a day. For a large group that is months. When most of a group would be rewritten anyway,
  `obsolete` plus fresh cards from the current documentation (`bim-write`) is the cheaper path: say which you would
  choose and why.
- **A new edition doesn't make a card wrong.** A book's replacement retires the cards whose content changed, not
  every card that came from the old edition. `source::` is permanent, so the tag stays whatever is decided.
- **Never recommend from the tag name alone**, and never from keywords across a group: read the cards.

## 5. Decide

Show the plan's table with three more columns: your recommendation, the reason, and the current version with its
link. Under it, the anchors (below). Then ask with `AskUserQuestion`:

- **Go with the recommendations**, **Decide group by group**, or **Cancel**.
- **Decide group by group**: one question per group, headed with its ID, with the three decisions as options, the
  recommended one first. Put the group's label, counts, and two or three sample fronts in the option preview. Up to
  4 groups per call.
- If the user types in "Other", follow what they wrote: a split, a narrower scope, single notes.

**Anchors are decided apart.** A note tagged `anchor` never follows its group: the system's rule is that an anchor
is not deleted or suspended without an explicit review
([`docs/ANKI_SYSTEM.md` › anchor](../../../docs/ANKI_SYSTEM.md#anchor)). When a group that is not kept holds
anchors, list them in a table of their own (note ID, the first ~60 characters of the Front, the group) and ask one
more question: **Keep them as they are**, **Queue them with `meta::not-sure`**, or **Soft-delete them too**. Say
with it:

- the `anchor` tag stays on the note whatever the answer. This skill never removes it; `/bim-anchor audit` is where
  an anchor stops being one;
- a soft-deleted anchor is one more suspended anchor, and `/bim-check` will list it until the user deletes the
  note or brings it back.

Recommend `not-sure` for an anchor in an `obsolete` group unless the card is plainly about something that no longer
exists: an anchor is knowledge the user relies on, so a wrong one is worth a check before it is worth deleting.

## 6. Preview and confirm

```bash
python3 .claude/skills/bim-retire/scripts/anki_retire.py preview --plan <scratchpad>/retire-plan.json \
  --set G1=obsolete --set G2=not-sure --rest keep --anchors <decision> \
  --reason 'G1=<what replaced it, in a few words>' \
  --out <scratchpad>/retire-preview.json --list <scratchpad>/retire-notes.md
```

`--set` gives a group's decision and `--rest` the decision for the groups it doesn't name. `--anchors` is the
answer of step 5 (default `keep`; it applies to the anchors of the groups that are not kept). `--note <id>=<decision>`
gives one note its own decision. It changes nothing, and it reads the notes again, so the numbers are of this moment.

How to read the output:

- **The table**: per group, the notes that get the tag, the cards that get a red flag, and the cards that get
  suspended. `Left` counts notes the run leaves alone.
- **Left alone**: a note that is already a deletion candidate, for any reason, keeps its one reason. A note that
  already carries `meta::not-sure` needs no second tag.
- **Already suspended**: these cards are recorded as suspended, so an undo leaves them suspended.
- **Flags the red flag replaces**: a card has one flag. The card's own flag is recorded, and an undo puts it back.
- **Cards in a filtered deck**: suspended there, they stay in that deck and out of its drill.
- **Tags left with no live card**: for step 8.
- **The token** stands for exactly this change. The preview file carries it to `record`.

Show the user, before asking:

1. the table, with the script's numbers unchanged, and the totals;
2. the notes that change. With 25 notes or fewer, list them all, as
   [`docs/ANKI_SYSTEM.md` › Deleting Cards](../../../docs/ANKI_SYSTEM.md#deleting-cards) step 1 and `bim-tag`'s
   [Preview and confirm](../bim-tag/references/tag-rules.md#preview-and-confirm) lay out: note ID, the first ~60
   characters of the Front, the tag added, and for a soft delete the reason. With more, show the first 10 of each
   group and give the path of the `--list` file, which holds every note;
3. the anchors and their decision, in their own table;
4. what is recorded and how it comes back: `/bim-retire undo`.

Then ask with one `AskUserQuestion` call: **Apply**, **Review one by one** (offer it for 25 notes or fewer), or
**Cancel**. **Review one by one** follows `bim-tag`'s rules: one question per note with the card in the option
preview, up to 4 notes per call; each skipped note becomes `--note <id>=keep`, and the preview is run and shown
again. Apply nothing until the user has confirmed the final preview.

## 7. Record, apply, verify

Only what the user approved, in this order.

**Record.** The record comes before the first write:

```bash
python3 .claude/skills/bim-retire/scripts/anki_retire.py record --preview <scratchpad>/retire-preview.json
```

It reads the notes once more and refuses if anything changed since the preview: then run the preview again and
show it again. Otherwise it writes `backup/retire-log/<run>.json` and prints the calls. The record holds, for
every note that changes, its tags and whether the run adds the tag, and for every card its queue, flag, and deck:
IDs and states, no card text. The folder is not committed. Never edit a record by hand.

**Apply.** Make the printed calls in their order: the tags (`tag_batch`), then the red flags (`card_set_flag`),
then the suspensions (`card_suspend`), which is the order of Deleting Cards steps 2–4.

- Copy each call's arguments exactly as printed. Never retype, reorder, or merge the ID lists, and never build
  one from memory or from an earlier output.
- After each call, compare the count it reports with the `expect:` line under the call.
- A long run prints its calls in slices: `anki_retire.py calls <run> --from 1 --to 3`.
- If a call fails or a count differs, stop. Make no further call and don't retry: go to verify and report.

**Verify.** Always, also after a failure:

```bash
python3 .claude/skills/bim-retire/scripts/anki_retire.py verify <run>
```

It reads Anki again and checks every note and card of the run against what the record expects. It also checks
that nothing **outside** the run changed since the record: a card suspended, unsuspended, or flagged, or a note
that gained or lost one of the two tags. That is how a mistyped ID shows.

- `is as recorded`: the run is applied. Go on to the report.
- Differences inside the run: report them as printed. The user decides between finishing the run and
  `/bim-retire undo <run>`, which works from whatever was applied.
- A change outside the run: report the IDs and ask. If the user made that change in Anki in the meantime, run
  verify again with `--accept-outside`. If not, it is a stray write: show the user the card or note, and undo it
  only on their word.

## 8. Report

Lead with the answer in two or three lines: what was retired, what was queued, what was kept, and the run ID. Then:

1. **What was applied**, per group: the decision, the notes tagged, the cards flagged and suspended, with the
   script's numbers. The searches to look at them: `tag:meta::delete-candidate::obsolete` and
   `tag:meta::not-sure`, each with the scope's own tag.
2. **The evidence**: the current version or edition per product, with the link and the date checked.
3. **The way back**: `/bim-retire undo <run>`, and the record's path. Deleting a note is final: until then
   everything comes back.
4. **Next steps**, each with its command or browser search, and only those that apply:
   - the deletion candidates: review and delete by hand in the browser
     ([Deleting Cards › Review](../../../docs/ANKI_SYSTEM.md#deleting-cards));
   - the queued notes: `/bim-fix "tag:meta::not-sure <the scope's tag>"`. The tag can't say what to check against,
     so give the line to paste with it: the current version and its documentation;
   - cards on the current version: `bim-write`, with the `source::` tag the new edition or version would take
     under the patterns of [Required Tag Namespaces](../../../docs/ANKI_SYSTEM.md#required-tag-namespaces). Never
     invent a pattern;
   - soft-deleted anchors: `/bim-anchor audit`.
5. **The taxonomy.** `topic/` is not edited here. Hand `/bim-topic <topic>` a list it can act on:
   - **The Version line**: what the file states and what is current, when they differ.
   - **Leaves the retirement emptied**: the preview's "Tags left with no live card". For each, say whether its
     content still exists in the current version. The tag stays either way: tags in `topic/` are never renamed or
     removed, and deletion candidates still carry them. A leaf whose content is gone needs its comment to say what
     replaced it, or `/bim-coverage` will rank it as a gap to write cards for.
   - **Leaves that are missing**: what replaced the retired content and has no tag yet, as far as step 4 showed
     it. This is not a full audit of the map: `/bim-coverage <topic>` is.

   Say "nothing to change in `topic/`" when that is the case.

Don't start `/bim-fix`, `/bim-topic`, or `/bim-anchor` yourself: name the command and let the user run it. Don't
offer to sync with AnkiWeb: the user syncs by hand.

## 9. Undo: bring a run back

An undo works from a record, and undoes **only what that run did, and only where it still stands**:

| The run did                      | The undo                                                        |
|----------------------------------|-----------------------------------------------------------------|
| Added the tag                    | Removes it. A note that carried the tag before the run keeps it |
| Set a red flag                   | Puts back the flag the card had: none, or its own color         |
| Suspended a card that was active | Unsuspends it                                                   |
| Found a card already suspended   | Leaves it suspended                                             |

What the user changed since is left as it is and listed: a flag set to another color, a card unsuspended by hand,
a tag already removed, a note deleted. A run that was never verified, or only partly applied, is undone the same
way, from what is in Anki now.

1. **Find the run.** `anki_retire.py runs` lists the records, newest first, with their scope and status. With a
   run ID, use it. With a topic or a source, pick the runs whose scope matches, and ask when more than one does.
2. **Preview**: `anki_retire.py undo <run>`. Add `--group G2` or `--note <id>` (each may repeat) to bring back only
   part of a run. It changes nothing. Show its numbers: the tags removed, the flags restored and to which color,
   the cards unsuspended, the cards that **stay suspended because they were suspended before the run**, and
   everything left alone, with the reason.
3. **Say what comes back.** Every unsuspended card returns to review with the due date it had, so cards retired
   long ago come back overdue. Give the count.
4. **Ask**: **Bring back**, or **Cancel**. An anchor in the run comes back with the rest; name it.
5. **Record and apply**: `anki_retire.py undo <run> --token <token>`, with the same `--group` and `--note`. It
   refuses if anything changed since the preview. It writes the undo into the record and prints the calls: the tag
   removals, the flags (one call per color), and `card_unsuspend`. Make them under the rules of step 7.
   `card_unsuspend` reports the number of IDs it was sent, whatever it changed: only verify says what happened.
6. **Verify**: `anki_retire.py verify <run>`, as in step 7. The record stays, marked `undone` or `partly undone`.

### No record

A note that carries `meta::delete-candidate::obsolete` and is in no record was soft-deleted by hand or by another
skill, or its record is lost. Then nothing says which cards were suspended or flagged before, so don't guess. On
request, follow the Keep path of
[Deleting Cards › Review](../../../docs/ANKI_SYSTEM.md#deleting-cards) for the notes the user names: remove the
tag and clear the red flag. Leave the suspension as it is unless the user says which cards to unsuspend: most of a
deck can be suspended for other reasons (a recovery), and unsuspending them all would bring them back at once.

## Errors

- `Can't reach Anki`: the script's message says whether to start Anki or to check the add-on. Report it and stop.
- `Anki reported an error`: usually a search Anki can't parse. Fix the search; quote a tag that holds special
  characters.
- `No note matches`: check the tag with a `find_notes` count, and the topic's root with the grep of step 2.
- `Anki and the copy of its collection file disagree`: a change was in flight. Run the command again; nothing was
  recorded.
- `The notes changed since the preview`: run the preview again and show it again. The approval was for another
  state.
- `pass --profile`: more than one Anki profile has a collection. Ask which one, then add `--profile <name>` before
  the command (`anki_retire.py --profile <name> plan …`).
- A denied tool call: the guard hook or a permission rule refused it. Report which, and don't work around it.
