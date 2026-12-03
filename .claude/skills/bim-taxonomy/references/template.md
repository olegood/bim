# Taxonomy File Template

The structure every file in `topic/` follows. Text in `<angle brackets>` is a placeholder. Everything else is fixed
wording or fixed layout. [`topic/kubernetes.md`](../../../../topic/kubernetes.md) is the complete reference example.
`python3 scripts/lint_taxonomy.py topic/<file>.md` checks a file against this template.

## A knowledge map, nothing else

A file describes the subject itself: the `topic::` tree, the same whoever is learning it and why. Cards are tagged
only from it. It holds **no priorities**: no `cram::` tiers, no exams, no study purposes. A goal changes from one review
to the next, so `bim-cram` works out the priorities for each goal from the tag comments when the user drills.

So tag comments describe content only: no exam codes, no "Relevant to" notes, no importance ratings.

````markdown
# <Topic Name> Tag Taxonomy

Tag taxonomy for <Topic Name>, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::<root>` — all <Topic Name> knowledge lives under this single root.
Search with `tag:topic::<root>*` to find every card in the ecosystem.

**Scope:** <what the file covers and what it leaves to other files, in a few sentences>.

**Version:** <target version, the sources checked, and the date checked>. <Omit this field for timeless concepts.>

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
<Which areas, if any, justify a third level.>

**Related files:**

- `<file>.md` — `topic::<their-root>::<subtree>::*` owns <the overlapping facts>; this file keeps <its side>

---

## Table of Contents

- [<Area One>](#<area-one>)
- [<Area Two>](#<area-two>)
- [Bloom's Guidance](#blooms-guidance)

---

## <Area One>

<Optional one-line note on what this area is for.>

```
topic::<root>::<area>::<leaf>          # <what the card covers: concrete names, flags, rules>
topic::<root>::<area>::<leaf>          # <…>
```

---

## <Area Two>

```
topic::<root>::<area>::<leaf>          # <…>
```

---

## Bloom's Guidance

### Bloom's — the most common gap for <Topic Name>

<One paragraph: which levels decks for this topic over-produce (usually `bloom::remember`) and which they miss, with
concrete examples of the missing card kinds.>

| Level               | Example card type                  |
|---------------------|------------------------------------|
| `bloom::remember`   | <a recall question>                |
| `bloom::understand` | <a why/how question>               |
| `bloom::apply`      | <a do-this-in-a-scenario question> |
| `bloom::analyze`    | <a diagnose/compare question>      |
| `bloom::evaluate`   | <a choose-and-justify question>    |
````

## Layout rules

- Put `---` between every two sections, and between the header block and the Table of Contents.
- The header has exactly these fields, in this order: Root, Scope, Version (optional), Depth rule, Related files.
  Notes on boundaries and overlaps ("one fact, one home") go into Scope or into the Related files entries.
- **Related files lists only ownership boundaries**: files where a fact could plausibly be tagged under either root.
  Each entry says which file owns which facts ("`sql.md` — `topic::sql::*` owns isolation levels; this file keeps the
  Session's transaction behaviour"). Don't list files that are merely related, background, or alternatives without
  shared facts. A file with no such overlap writes `None.` under the heading.
- `## Bloom's Guidance` comes after the last knowledge area and is the last section.
- Use plain fenced code blocks (no language) for tag lists. Align the `#` comments within a block.
- Make Table of Contents anchors GitHub-style: lowercase, spaces to hyphens, punctuation dropped
  (`Bloom's Guidance` → `#blooms-guidance`).
- Pad Markdown tables so their columns line up.
- Wrap prose at about 80–120 characters. Never wrap a tag line or a table row.
- Make Bloom example fronts specific to the topic, phrased the way a real card would be (see `topic/kubernetes.md`).
