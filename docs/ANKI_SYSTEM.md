# ANKI_SYSTEM.md

> Core conventions for the bim system — tag namespaces, deck structure, card design, leech protocol, and the
> maintenance schedule. Other documents link here rather than repeat these rules.

---

## Tag Naming Convention

Use a **hierarchical namespace** with `::` as separator (Anki's native hierarchy delimiter):

```
namespace::domain::subdomain::qualifier
```

**Rules:**

- All lowercase; hyphens for spaces (`data-structures`, not `dataStructures`)
- Maximum 3–4 levels deep — deeper becomes unmanageable
- Each namespace has a distinct purpose; never mix them

---

## Required Tag Namespaces

Every card carries at least one tag from each of these three namespaces. `bim-flashcards` assigns them when it writes
the card.

### `topic::` — What the Card Is About

```
topic::<domain>::<subdomain>::<concept>
```

Examples, all from files in `topic/` (a card may only use tags that a taxonomy file defines):

```
topic::sql::indexes::btree
topic::etcd::raft::leader-election
topic::kafka::replication::isr
topic::http::conn::handshake
```

### `source::` — Where the Knowledge Came From

Source tags are **permanent** — they describe a card's origin, which never changes. See full taxonomy below.

```
source::book::<author-lastname>::<short-title>
source::course::<platform>::<slug>
source::paper::<author-lastname>::<year>
source::web::<domain>
source::docs::<product>
source::exam-guide::<exam-code>
source::video::<channel>
source::podcast::<show>
source::experience::<domain>
source::self
source::self::inference
source::self::synthesis
```

For **GNU man pages**, use `source::docs::gnu-<package>` where `<package>` is the GNU package name, not the
individual command. This distinguishes GNU documentation from BSD variants or third-party guides.

```
source::docs::gnu-grep          # man grep  (GNU grep package)
source::docs::gnu-coreutils     # man ls, man cp, man mv, man chmod, etc.
source::docs::gnu-sed           # man sed
source::docs::gnu-awk           # man awk  (gawk)
source::docs::gnu-make          # man make
source::docs::gnu-bash          # man bash
source::docs::gnu-tar           # man tar
source::docs::gnu-findutils     # man find, man xargs, man locate
```

Established `source::docs::` slugs whose name differs from the obvious product name. Reuse them exactly, so one set
of docs never ends up under two spellings:

```
source::docs::claude-platform   # Claude API docs (platform.claude.com)
source::docs::claude-code       # Claude Code docs (code.claude.com)
source::docs::mcp-spec          # Model Context Protocol spec (modelcontextprotocol.io)
source::docs::bmad-method       # BMad Method docs and repositories
```

Examples:

```
source::book::kleppmann::ddia
source::course::coursera::ml-andrew-ng
source::paper::vaswani::2017
source::web::mdn
source::docs::postgres
source::docs::gnu-grep
source::docs::gnu-coreutils
source::video::3blue1brown
source::experience::work
source::self::inference
```

### `bloom::` — Cognitive Level (Bloom's Taxonomy)

Exactly one `bloom::` tag per card. Tag the **primary cognitive demand** of the card — the highest level it genuinely
requires to answer correctly. See [`ANKI_BLOOMS.md`](ANKI_BLOOMS.md) for the full integration guide.

```
bloom::remember      Level 1 — recall a fact or definition
bloom::understand    Level 2 — explain a mechanism or concept
bloom::apply         Level 3 — use knowledge in a scenario
bloom::analyze       Level 4 — compare, distinguish, diagnose
bloom::evaluate      Level 5 — judge under competing criteria
```

### No priority tags

Cards carry **no priority** tag (there is no `cram::` namespace). The collection is a knowledge base, and what matters in
it depends on the goal of the moment: an exam, an interview, a project, a recovery after a break. `bim-cram` works out
the priorities for each goal when you drill, from the `topic::` knowledge maps in `topic/`, and stores them only in the
filtered deck's search. A new goal never means retagging cards.

---

## `meta::` Tag Taxonomy

`meta::` tags are **transient** — they signal that a card needs attention. Remove them once the problem is resolved.
Never use `meta::` to describe what a card is about; only how it is functioning. The `xbasic` note type shows a
"NEEDS WORK" ribbon on any card with a `meta::` tag.

Most cards should have zero `meta::` tags. A growing `meta::` count is a signal that maintenance has been deferred too
long.

### 🔴 Structural Problems

| Tag                    | Meaning                                               |
|------------------------|-------------------------------------------------------|
| `meta::needs-split`    | Contains more than one fact; must be broken up        |
| `meta::needs-simplify` | Wording too complex, verbose, or convoluted           |
| `meta::needs-rewrite`  | Fundamentally poorly written; not just simplification |
| `meta::needs-context`  | Front too decontextualized; answer feels arbitrary    |
| `meta::needs-example`  | Abstract claim needs a concrete example               |
| `meta::ambiguous`      | Question has more than one defensible answer          |

### 🟡 Accuracy

| Tag                  | Meaning                        |
|----------------------|--------------------------------|
| `meta::not-sure`     | You doubt the factual accuracy |
| `meta::needs-source` | Claim unverified or unsourced  |

### ⚪ Workflow

| Tag                  | Meaning                                                       |
|----------------------|---------------------------------------------------------------|
| `meta::needs-review` | Look at it in the next maintenance session (weak area, doubt) |

### ⚫ Deletion Review

A note proposed for deletion carries exactly one of these tags, and its cards are red-flagged and suspended (see
[Deleting Cards](#deleting-cards)). `tag:meta::delete-candidate` finds every reason at once.

| Tag                                   | Meaning                                                          |
|---------------------------------------|------------------------------------------------------------------|
| `meta::delete-candidate::duplicate`   | Another card already tests the same fact                         |
| `meta::delete-candidate::superseded`  | A newer or corrected card replaces it                            |
| `meta::delete-candidate::obsolete`    | Outdated (old version, removed feature) or no longer relevant    |
| `meta::delete-candidate::wrong`       | Factually wrong and not worth fixing                             |
| `meta::delete-candidate::low-value`   | Outgrown, trivial, or a leech not worth rescuing                 |

### Legacy

A handful of old notes carry `meta::error`, `meta::experimental`, `meta::needs-cloze`, `meta::needs-extra`, or
`meta::needs-layout`. No new card gets these. When you fix such a card, remove the tag.

No `meta::` tag rates a card's importance. A card you can't afford to forget gets `anchor`; what matters for a goal is
worked out by `bim-cram` (see [No priority tags](#no-priority-tags)).

---

## Standalone Tags

Standalone tags carry no namespace and stand apart from the three classification axes (`topic::`, `source::`,
`bloom::`) and from `meta::`. They are **permanent designations**, not transient signals — never auto-removed by
maintenance scripts. Keep the set tiny; each standalone tag must earn its place.

Anki adds two standalone tags of its own: `leech` (when a card reaches the leech threshold, see *Leech Protocol*) and
`marked` (the Mark Note command). Leave them to Anki.

### `anchor`

Knowledge you rely on in daily work and cannot afford to forget. The `anchor` tag marks load-bearing cards — the ones
whose quiet failure would be structurally expensive.

| Property     | Rule                                                                                  |
|--------------|---------------------------------------------------------------------------------------|
| Lifecycle    | Permanent. Never removed by any cleanup pass.                                         |
| Size         | Deliberately small. A short, trusted list — not another tier.                         |
| Deletion     | Never delete or suspend an `anchor` card without explicit review.                     |
| Relationship | The only importance marker on cards. Distinct from a cram tier 1 (a goal's priority). |

**Review pattern.** Drill `anchor` cards on your own schedule via a filtered deck with **Reschedule cards based on my
answers turned OFF**. Reviews then reassure without disturbing the card's real FSRS intervals.

```
tag:anchor                    # the filtered-deck search
tag:anchor prop:ivl>21        # mature anchors only, for a confidence pass
```

**Maintenance.** Check the `anchor` count monthly (`tag:anchor`). If the count creeps upward, the tag is losing its
meaning — prune it back to genuinely critical cards.

---

## Deck Structure

Keep decks **shallow and broad**. Tags filter content; decks control scheduling. The cards of this system live in the
`default` deck, and `bim-flashcards` adds every new card there. A card is checked before it enters Anki, in the Add /
Skip dialog of `bim-flashcards`, so there is no staging deck. The older regular decks (`~~`, `gms`, `bookbox`) sit
outside this workflow: the skills never add to them.

Temporary **filtered decks** pull cards out of `default` for a drill: `#cram-*` decks from `bim-cram`, `anchor` drills,
leech triage. Delete or empty them when the drill ends.

Never create a deck per topic — that is what `topic::` tags are for. A separate deck makes sense only when material
needs its own daily limits (for example professional vs personal).

---

## Card Design Rules

The full rules, with worked examples, are in
[`card-rules.md`](../.claude/skills/bim-flashcards/references/card-rules.md) of the `bim-flashcards` skill: one atomic
fact per card, context on the front, Q/A only (Front/Back `xbasic` notes, no cloze), a short answer, and HTML for code.
Whether a card tests a fact, a mechanism, or a tradeoff shows in how the question is phrased, not in the note type.

**Never create a card you don't understand.** Encoding confusion produces permanent confusion.

---

## Leech Protocol

When a card hits the leech threshold ([`ANKI_TUNING.md` › Leech Threshold](ANKI_TUNING.md#leech-threshold)), Anki
tags it `leech` (with the leech action set to Tag Only). Diagnose before suspending:

1. **Too complex?** → `meta::needs-split` — break into atomic cards
2. **Poorly worded?** → `meta::needs-rewrite`
3. **Not worth knowing?** → Delete (Claude marks it `meta::delete-candidate::low-value` instead, see
   [Deleting Cards](#deleting-cards))
4. **Missing prerequisite?** → create the foundation cards first
5. **Wrong Bloom's level?** → Check [`ANKI_BLOOMS.md` › Bloom's and the Leech
   Diagnosis](ANKI_BLOOMS.md#blooms-and-the-leech-diagnosis)

---

## Deleting Cards

**Only you delete notes**, by hand in Anki's browser. Claude never deletes a note: it never calls the Anki MCP
`delete_notes` tool (the guard hook blocks it as well, see [`ANKI_MCP.md` › Destructive tools are
blocked](ANKI_MCP.md#destructive-tools-are-blocked)) and never gets the same effect another way, such as emptying a
note's fields or moving it to a throwaway deck. When a card should go (you ask to delete it, a skill finds a duplicate,
or a new card replaces it), Claude **soft-deletes** it:

1. **List and confirm.** Show the notes (note ID, the first ~60 characters of the Front, the reason) and apply nothing
   until you confirm. An `anchor` note is listed on its own and needs its own confirmation (see [anchor](#anchor)).
2. **Tag** each note `meta::delete-candidate::<reason>`, with one reason from
   [Deletion Review](#-deletion-review) (`tag_add` or `tag_batch`). Every other tag stays.
3. **Flag red** every card of the note: `card_set_flag` with `flag: 1`. The card IDs are in the `cards` field of
   `notes_info`.
4. **Suspend** the same cards: `card_suspend`.
5. **Report** the note IDs and the review search `tag:meta::delete-candidate`.

The red flag (`flag:1`) means "deletion candidate" in this system. Don't use it for anything else.

**Review.** In the browser, search `tag:meta::delete-candidate` and decide per note:

- **Delete:** `Notes → Delete`.
- **Keep:** remove the `meta::delete-candidate::…` tag (`Notes → Remove Tags…`), clear the red flag
  (`Cards → Flag → Red` toggles it), and unsuspend (`Cards → Toggle Suspend`). Claude can do the same on request:
  `tag_remove`, `card_set_flag` with `flag: 0`, and `card_unsuspend`.

Suspended cards stay out of reviews and out of every filtered deck, so a candidate costs nothing while it waits.

---

## Refactoring Schedule

The one maintenance calendar for the system. Other documents link here.

### Weekly

- Browse `tag:leech` and `tag:meta::needs-split` — fix or delete (see *Leech Protocol*)
- Browse `tag:meta::delete-candidate` — delete or keep each note (see *Deleting Cards*)

### Monthly (about 30 minutes)

1. Anki stats: true retention (target: close to the desired 0.95), average daily reviews, mature card count, leech count
   ([`ANKI_BEST_PRACTICES.md` › Measure Retention, Not Card
   Count](ANKI_BEST_PRACTICES.md#measure-retention-not-card-count))
2. Run the maintenance search workflow in [`ANKI_SEARCH.md`](ANKI_SEARCH.md)
3. Check the `anchor` count (`tag:anchor`)
4. Check card tags against the taxonomies: `python3 scripts/lint_taxonomy.py --anki`
5. Run FSRS Optimize ([`ANKI_TUNING.md` › Optimize](ANKI_TUNING.md#optimize))
6. Export a collection backup (`File → Export → Anki Collection Package`)

### Quarterly

- Audit Bloom's coverage per topic ([`ANKI_BLOOMS.md` › Bloom's Coverage Audit
  Checklist](ANKI_BLOOMS.md#blooms-coverage-audit-checklist))
- Check deck parameters: true retention against desired retention, leech trend, maximum interval
  ([`ANKI_TUNING.md`](ANKI_TUNING.md))
- Review the tag taxonomies in `topic/` — merge or extend them. Never rename or remove a tag that cards use; when a card
  tag is missing from a taxonomy, add it to the file
