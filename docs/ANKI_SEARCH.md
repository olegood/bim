# ANKI_SEARCH.md

> Search syntax reference, general saved presets, filtered deck recipes, and the monthly maintenance search workflow.
> Presets for one area live with that area: Bloom's coverage in [`ANKI_BLOOMS.md`](ANKI_BLOOMS.md), abandoned decks in
> [`ANKI_RECOVERY.md`](ANKI_RECOVERY.md).

---

## Why Search Matters

Anki's browser search is the primary interface for collection maintenance — finding cards to fix, auditing tags,
building filtered decks, and triaging leeches. A well-understood search syntax turns a large collection from an opaque
blob into a navigable, queryable system.

---

## Search Syntax Reference

### Basic Syntax

| Syntax           | Matches                                    |
|------------------|--------------------------------------------|
| `dog`            | Any field containing "dog"                 |
| `"dog cat"`      | Exact phrase "dog cat"                     |
| `tag:topic::sql` | Notes with this tag or any tag below it    |
| `tag:topic::*`   | Notes with any tag starting with `topic::` |
| `deck:default`   | Cards in the deck named default            |
| `note:xbasic`    | Notes using the `xbasic` note type         |

### Field-Specific Search

```
front:*index*          Notes where the Front field contains "index"
back:*O(log n)*        Notes where the Back field contains "O(log n)"
front:""               Notes where the Front field is empty
```

Field names must match your note type's field names.

### Boolean Operators

```
tag:leech tag:topic::sql                 AND (both must match)
tag:leech or tag:meta::not-sure          OR (either matches)
tag:leech -tag:topic::sql                AND NOT
(tag:leech or tag:meta::not-sure) -is:suspended    grouped logic
```

### Wildcards

```
tag:topic::*                All tags starting with topic::
tag:topic::sql::*           All subtags under sql, not sql itself
tag:bloom::*                All bloom:: tags (any level)
"*replication*"             Any field containing "replication"
```

### Card State and Queue

```
is:new                  Cards never reviewed
is:learn                Cards in learning or relearning steps
is:review               Graduated review cards
is:due                  Cards due today
is:suspended            Suspended cards
is:buried               Buried cards
```

### Scheduling Properties

```
prop:ivl>=21            Interval of 21 days or more (mature cards)
prop:due<-7             Overdue by more than a week
prop:lapses>=4          Lapsed 4 or more times
prop:reps=0             Never reviewed
```

### FSRS Properties

```
prop:r<0.8              Retrievability below 80% (likely forgotten right now)
prop:s>365              Stability above a year
prop:d>0.9              Difficulty above 0.9 (scale 0–1: the hardest cards)
```

FSRS has no ease factor, so `prop:ease` searches mean nothing in this collection.

### Time-Based Search

```
rated:1                 Reviewed today
rated:7                 Reviewed in the last 7 days
rated:1:1               Reviewed today with "Again" (1=Again, 2=Hard, 3=Good, 4=Easy)
added:7                 Added in the last 7 days
edited:7                Note edited in the last 7 days
```

### Flag Search

```
is:flagged              Any flagged card
flag:1 … flag:7         Red, orange, green, blue, pink, turquoise, purple
```

Flag a card during review (`More → Flag Card` → a color) to deal with it later without breaking the session, then
search `is:flagged`. Give each color one meaning and keep it. Red (`flag:1`) is taken: it marks deletion candidates
([`ANKI_SYSTEM.md` › Deleting Cards](ANKI_SYSTEM.md#deleting-cards)).

---

## Operator Precedence

Anki parses left to right. Use parentheses to group explicitly:

```
(tag:leech or tag:meta::not-sure) -is:suspended
```

Without parentheses, `or` may bind differently than expected. When in doubt, parenthesize.

---

## Saved Search Presets

Save these in Anki's browser (the sidebar's *Saved Searches*).

### 🔴 Maintenance Queue

**All unresolved meta:: tags**

```
tag:meta::*
```

**Cards needing structural fixes**

```
tag:meta::needs-split or tag:meta::needs-rewrite or tag:meta::needs-simplify
or tag:meta::needs-context or tag:meta::needs-example or tag:meta::ambiguous
or tag:meta::needs-layout
```

**Accuracy concerns**

```
tag:meta::not-sure or tag:meta::needs-source
```

**Deletion candidates (delete or keep each one)**

```
tag:meta::delete-candidate
```

### 🔵 Leech Management

**All leeches**

```
tag:leech
```

**Cards approaching the leech threshold**

```
prop:lapses=3
```

**Suspended cards that are not deletion candidates (parked, or deferred in a recovery)**

```
is:suspended -tag:meta::delete-candidate
```

### 🟢 Scheduling Health

**Hardest cards (candidates for rewriting)**

```
prop:d>0.9 is:review
```

**Mature cards lapsed recently**

```
prop:ivl>=21 rated:14:1
```

### 🟣 Bloom's Coverage

The Bloom's presets (cards per level, topics stuck at Level 1, upper-level cards to verify) are in [`ANKI_BLOOMS.md` ›
Useful Bloom's Search Presets](ANKI_BLOOMS.md#useful-blooms-search-presets).

### 🟤 Source and Coverage

**All cards from a specific book**

```
tag:source::book::kleppmann::ddia
```

**Cards with no source tag**

```
tag:topic::* -tag:source::*
```

### ⚪ Collection Hygiene

**Notes with no tags at all**

```
tag:none
```

**Cards added this week**

```
added:7
```

---

## Filtered Deck Recipes

Filtered decks pull cards matching a search into a temporary study deck. A new filtered deck reschedules cards based on
your answers. Untick that for any drill that repeats cards outside their schedule.

### Drill a Topic or Goal

```
/bim-cram <topic and/or goal>
```

Cards carry no priority tag, so a drill's search is built per goal: `bim-cram` works out the goal's tier 1 and tier 2
tags and creates a no-reschedule filtered deck from them (see [`ANKI_CRAMMING.md`](ANKI_CRAMMING.md)).

### Leech Triage Deck

```
tag:leech
```

Review the leeches, then diagnose each one with the [`ANKI_SYSTEM.md` › Leech
Protocol](ANKI_SYSTEM.md#leech-protocol): `/bim-check tag:leech` proposes the `meta::` tag and `/bim-fix` fixes the
card, or do both by hand in the browser.

### Daily Failed Cards Re-drill

```
rated:1:1
```

Re-drill everything you failed today, with rescheduling off. Effective as a short evening session.

### Overdue Backlog

```
is:due prop:due<-7
```

Cards overdue by more than a week. Work through oldest first.

---

## Monthly Maintenance Search Workflow

The weekly and the monthly maintenance pass (see [`ANKI_SYSTEM.md` › Refactoring
Schedule](ANKI_SYSTEM.md#refactoring-schedule)) run `/bim-check` from `/bim-routine`: it runs these checks on
`default` and tags what it finds, and `/bim-fix` fixes the tagged cards. Run the searches yourself for cards outside
`default`, or to work in Anki's browser. Each step produces a finite list of cards to act on. Work top-down — earlier
steps reduce noise in later ones.

```
Step 1    tag:meta::delete-candidate
          → Delete each note, or keep it: remove the tag, clear the red flag, unsuspend

Step 2    tag:meta::needs-rewrite or tag:meta::needs-simplify or tag:meta::ambiguous
          or tag:meta::needs-context or tag:meta::needs-example or tag:meta::needs-layout
          → Fix or delete each card; remove the tag (/bim-fix)

Step 3    tag:meta::needs-split
          → Split into atomic cards (/bim-fix)

Step 4    tag:meta::not-sure or tag:meta::needs-source
          → Verify accuracy; update or delete (/bim-fix)

Step 5    tag:leech
          → Diagnose with the Leech Protocol (/bim-check proposes the tag)

Step 6    tag:meta::needs-review
          → Act on the weak areas, then remove the tag (/bim-fix)

Step 7    tag:none
          → Assign topic:: and bloom:: tags (/bim-tag); a missing source is step 8

Step 8    tag:topic::* -tag:source::*
          → Add missing sources (/bim-check tags them meta::needs-source; /bim-fix finds the source)

Step 9    tag:topic::* -tag:bloom::*
          → Tag cards with no bloom:: level (/bim-tag)

Step 10   is:suspended -tag:meta::delete-candidate
          → Delete the parked cards you no longer miss; unsuspend the ones you want back, a batch at a time
```

---

## Recovery Search Presets

The searches for triaging and recovering an abandoned deck are in [`ANKI_RECOVERY.md`](ANKI_RECOVERY.md), next to the
mode that uses each one.
