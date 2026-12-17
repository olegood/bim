# Overlap Check

Before a batch is shown, compare every draft with the cards already in Anki. A card is offered as new only when no
card tests its fact yet, or when it tests another side of the subject. Where a card in Anki already holds the fact,
the batch says so and proposes what serves the collection better than a second card: nothing, a fix to the card in
Anki, a replacement, or, when that card is suspended, bringing it back into study.

This step reads Anki and changes nothing. What it proposes is applied in the Add step
([add-to-anki.md](add-to-anki.md)), after the user has answered for each card.

## 1. Detect Anki

Run the shared Anki check, the same one every skill that needs Anki runs
([`docs/ANKI_MCP.md` › How the skills check](../../../../docs/ANKI_MCP.md#how-the-skills-check)):

```bash
python3 scripts/anki_mcp.py check --for "compare these cards with your deck and add them from here"
```

- `ANKI UP`: load the Anki tools this skill uses (`notes_info`, `list_decks`, `model_field_names`, `add_notes`, and,
  when a proposal needs them, `tag_batch`, `card_set_flag`, `card_suspend`, and the tools of
  [bring-back.md › Apply](bring-back.md#5-apply)) with ToolSearch and go on. If they don't load, say
  the check's "isn't connected" message and treat Anki as unreachable.
- Anything else: skip the rest of this file. Show the batch as drafted, say in one line that the cards were **not
  compared with the cards in Anki** and why (the check's message), and end with the copy hint (see
  `output-format.md`).

Run the check once per batch, after the cards are drafted and tagged. Never before, because the cards matter more
than the check. Don't retry it. The Add step uses this result and doesn't run the check again.

## 2. Run the script

Write the drafts to `<scratchpad>/drafts.json`, a JSON list with one object per card: `n` (the card's number in the
batch), `front` and `back` (the HTML exactly as it will be stored), and `tags` (the `Tags:` line as a list). Then,
from the repo root:

```bash
python3 .claude/skills/bim-check/scripts/anki_health.py --drafts <scratchpad>/drafts.json --suspended
```

It is read-only and takes about a second. It compares each draft with every note in `deck:default`, whatever the
note's topic and whether or not its cards are suspended: a fact with a suspended card has a card. Notes tagged
`meta::delete-candidate` are left out, and so are notes in other decks. For each draft it prints:

- **`rule`**: a rule the draft itself breaks (an undefined `topic::` tag, a missing namespace, a `<pre>` line over
  35 characters, `&nbsp;`, Markdown, a long question or answer). Fix the draft before anything else, and run the
  script again if its text changed. A long question or answer is a candidate, judged as the card rules say.
- **`close`**: up to five cards that share words with the draft, the closest first, each with how alike the two are,
  what its answer is to the draft's, and the words each question has that the other lacks. A row may name another
  draft of the batch (`draft 3`).
- **`same tag`**: how many notes sit on the draft's own `topic::` tags, and the ten nearest of them that are not
  already listed as close. The same fact in other words usually sits here.

A note whose cards are all suspended is marked: `[suspended, never studied]` or `[suspended, studied before]`, with
`held: <reason>, <command>` when another skill has to deal with it first. After the drafts, `--suspended` lists the
other suspended notes on the drafts' `topic::` tags, each once, the closest first (40 are printed; `--json` has all).

## 3. Read and judge

The script finds candidates by their words; the judgment is yours. For every draft with a `close` or a `same tag`
row, read the candidate notes in full with `notes_info` (one call for the batch): every close one, and the same-tag
ones whose front is about the draft's subject, and from the list of suspended notes those on what the user is
learning ([bring-back.md](bring-back.md#1-which-cards-to-offer)). Then judge each pair under `bim-check`'s
[pair rules](../../bim-check/references/pair-rules.md): the same fact, one card holding the other, a look-alike, or
different facts, and which of two cards is the better one. Never judge from the score: `k get pods -A` and
`kubectl get pods -A` score as different answers and are one fact.

Two drafts of the batch that test the same fact: keep the better one and drop the other before the output.

## 4. Give each draft a verdict

| Verdict          | When                                                                                        | What happens                                                                                 |
|------------------|---------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------|
| **New**          | No note tests the fact                                                                      | Offered: **Add** / **Skip**                                                                  |
| **Another side** | A note is on the same subject, and the draft tests a different fact                         | Offered. The draft's front states what sets it apart from that note                          |
| **Duplicate**    | A note tests the same fact, and is the better card or as good                               | Not offered. Listed with the note                                                            |
| **Bring back**   | The same fact, and the note is suspended and not held                                       | Not added. The note comes back into study, with a new text first if it needs one             |
| **Enhance**      | The same fact. The note is a sound card and stays the base, and the draft has what it lacks | Not added. Proposes the `meta::` tag of the fix on the note, then `/bim-fix nid:<id>`        |
| **Replace**      | The same fact. The note breaks the card rules or is wrong, and the draft is the better card | Offered with the note it replaces. Once added, the note is soft-deleted as `superseded`      |
| **Merge**        | The draft and a note each hold a piece of one fact, and one card should hold it             | One card remains: as **Enhance** when the note is the base, as **Replace** when the draft is |
| **Split first**  | A note that holds several facts has the draft's fact among them                             | Not added. Proposes `meta::needs-split` on the note; the split writes the draft's card       |

How to choose among them:

- **The note is suspended**: **Bring back** takes the place of **Duplicate**, **Enhance**, **Replace**, and **Merge**.
  Nobody is studying the card, so its text can be put right on the spot, and one card remains with no old copy to
  delete. **Split first** stays what it is. The exceptions (a held note, an active note with the same fact) and the
  procedure are in [bring-back.md](bring-back.md#1-which-cards-to-offer). The verdicts below are for active notes.
- **Enhance, and with which tag.** What the draft has and the note lacks names the fix
  ([changing-cards.md › Fixes](changing-cards.md#fixes)): a concrete example is `meta::needs-example`, the setting or
  the detail that tells it apart is `meta::needs-context`, a value the current documentation gives differently is
  `meta::not-sure`, fewer words for the same fact is `meta::needs-simplify`. `bim-write` never edits an
  active note: `bim-fix` does, and its fix resets the card. So propose an enhancement only when it changes what the
  card teaches or how well it stands alone, never for wording taste. A draft that is only worded differently is a
  **Duplicate**.
- **Merge**: say which piece comes from the draft and which from the note, then go on as **Enhance** or **Replace**.
- **Replace** only when the note isn't worth keeping as the base: it breaks a card rule throughout, or the draft
  differs from it in question and answer. An **`anchor`** note is never replaced: its verdict is **Enhance**, because
  no skill can put `anchor` on the new card.
- **Another side** is the answer to "is this a different area?": the draft's answer is other knowledge than the
  note's ([pair rules › The same fact](../../bim-check/references/pair-rules.md#the-same-fact), *different facts*).
  When the draft and the note read alike, the draft's front carries the contrast. When the note's front doesn't,
  the dialog also offers to queue the note with `meta::needs-context`.
- **A note in Anki that turns out wrong** while you compare (the fact check of this batch contradicts it) is an
  **Enhance** with `meta::not-sure`, or a **Replace** when the draft is the corrected card. The user is
  studying that card now, so warn them and explain what is wrong
  ([SKILL.md › Check the facts](../SKILL.md#3-check-the-facts)), and name the page checked.
- **Two notes in Anki that duplicate each other**, seen while reading: not this skill's to settle. Name
  `/bim-check 'nid:<a>,<b>'` in the notes after the batch.

## 5. Show the verdicts

The output ([output-format.md](output-format.md)) keeps the offered cards (**New**, **Another side**, **Replace**) in
the batch as usual, and lists the rest under **Already in Anki**. Every card that overlaps a note shows both cards,
so the user can judge the verdict:

````
**7** · Enhance note 1779885994091 (`meta::needs-example`)
```
Q: <the draft's Front>
A: <the draft's Back>
Tags: <the draft's tags>
```
In Anki:
```
Q: <the note's Front, verbatim>
A: <the note's Back, verbatim>
Tags: <the note's tags>
```
Why: <one line: what the two share, and what the draft has that the note lacks>
````

Keep the batch's numbering across both groups, so "add 7 anyway" names one card. When no draft overlaps anything, one
line is enough: "Compared with the <n> notes in `default`: no overlap."

**Bring back** and the related suspended cards are shown as [bring-back.md](bring-back.md#3-show-them) says.

## 6. What the user decides

The Add step asks about every card ([add-to-anki.md](add-to-anki.md#2-show-each-card-and-ask)), and the verdict
sets its options:

| Verdict                                             | Options                                                                             |
|-----------------------------------------------------|-------------------------------------------------------------------------------------|
| **New**                                             | **Add**, **Skip**                                                                   |
| **Another side**                                    | **Add**, **Skip**; plus **Add, and queue the old card** when the note needs context |
| **Replace**                                         | **Add and retire the old card**, **Add and keep both**, **Skip**                    |
| **Enhance**, **Merge** on the note, **Split first** | **Queue the fix**, **Add as a new card anyway**, **Skip**                           |
| **Bring back**, and a related suspended card        | See [bring-back.md › Options](bring-back.md#4-options)                              |
| **Duplicate**                                       | Not asked. The user adds it by saying so ("add 7 anyway")                           |

A new card that the fact check found outdated has options of its own. **Skip** comes first, because the first option
reads as the recommended one:

| Verdict of the outdated card                        | Options, in this order                                                               |
|-----------------------------------------------------|--------------------------------------------------------------------------------------|
| **New**                                             | **Skip**, **Add outdated, as it is**                                                 |
| **Another side**                                    | The same; plus **Add outdated, and queue the old card** when the note needs context  |
| **Replace**                                         | **Skip**, **Add outdated, and keep both**, **Add outdated, and retire the old card** |
| **Enhance**, **Merge** on the note, **Split first** | **Skip**, **Queue the fix**, **Add outdated, as a new card**                         |

The user's answer is the approval for the change to the note in Anki: the question shows the note's Front
and Back and the tag it gets, as **Review one by one** does in
[`bim-tag`'s tag rules](../../bim-tag/references/tag-rules.md#preview-and-confirm). Nothing is changed on a note
whose question wasn't answered that way.

## Single cards and later batches

A card rewritten later in the conversation ("rewrite #4") is compared again when its fact changed, with a one-card
drafts file. A rewrite that only changes the wording keeps its verdict. Each new batch gets its own run: the deck has
changed since the last one, by the cards just added.
