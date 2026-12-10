# Pair Rules

The one home for judging two cards against each other: whether they test the same fact, whether one holds the other,
whether they only look alike, and which of two cards is the better one. The script
(`.claude/skills/bim-check/scripts/anki_health.py`) finds the candidates by their words; this file says how to read
them. What follows from the judgment depends on where the two cards are, and belongs to the skill that acts on it:

| Skill        | The pair                                                    | What it does with the judgment                                                            |
|--------------|-------------------------------------------------------------|-------------------------------------------------------------------------------------------|
| `bim-check`  | Two notes in Anki                                           | A `meta::` tag or a soft delete ([SKILL.md § 4](../SKILL.md#4-map-findings-to-proposals)) |
| `bim-write`  | A draft and a note in Anki, or two drafts                   | A verdict per draft ([overlap.md](../../bim-write/references/overlap.md))                 |
| `bim-fix`    | A new card of a split or a replace, and a note              | The card is left out, or its front sharpened ([playbook.md][fix])                         |
| `bim-review` | A note of a batch and any other note; a new card and a note | A decision in the batch file ([SKILL.md][review])                                         |

[fix]: ../../bim-fix/references/playbook.md#new-cards-of-a-split-or-a-replace
[review]: ../../bim-review/SKILL.md#decide-each-note

Read both cards in full before judging: the script compares words, and two cards can share every word and ask
different things, or share none and ask the same. Never judge a pair from its score, or from keywords across a batch.

## What the script reports

| Relation in the output                                         | Meaning                                                             |
|----------------------------------------------------------------|---------------------------------------------------------------------|
| `same question` (`duplicate-exact`)                            | The two fronts read the same                                        |
| `same answer` (`same-answer`)                                  | The same answer and a similar question: likely one fact asked twice |
| `same answer, parallel questions`                              | The same answer to questions that differ only in the code they name |
| `its answer contains …` / `its answer is part of …` (`subset`) | One card's fact sits inside a card that asks for several things     |
| `answers differ` at a high score (`look-alike`)                | Most words shared, different answers: the two may be confused       |

Each row also gives the words each question has that the other lacks (`questions differ: … / …`). A `—` on one side
means that front states no difference.

## The same fact

Two cards test the same fact when knowing the answer to one is knowing the answer to the other: the same recall, in
other words, with another example, or under another topic. These are **duplicates**:

- the same question in other words ("which command lists …" and "how do you list …", one answer);
- a plain card and an example or scenario card that ask for the same command, value, or name;
- the same command written two ways (`k get pods -A` and `kubectl get pods -A`).

These are **different facts**, and no finding:

- two facts that happen to share an answer ("which event fires …" and "which mechanism asks …", both `Elicitation`);
- parallel cards that state their difference ("for Groovy" and "for Kotlin", `thenThrow` and `doThrow`);
- a card that builds on a shorter one (the same command with one more flag): it asks a different question;
- another angle on the same subject, where the answer is other knowledge: why it behaves so against what it is called,
  when to choose it against how to write it, a decision between two options against the definition of one. Such a
  card usually sits at another `bloom::` level
  ([`docs/ANKI_BLOOMS.md` › Tagging Rules](../../../../docs/ANKI_BLOOMS.md#tagging-rules)).

Expect about half of the script's `same-answer` pairs to be duplicates.

## One card holds the other

Read both cards of a `subset` pair:

- The larger card holds **several facts**, and the smaller one asks one of them: the larger card is the problem (it
  isn't atomic), and the smaller one is right.
- The larger card is **one fact** that fully covers the smaller card: the smaller one is a duplicate.

## Look-alikes

A look-alike tests a different fact in near-identical words, so the two get confused in a mixed review. The card at
fault is the one whose front doesn't say what sets it apart
([card rules › Stand-alone test](../../bim-write/references/card-rules.md#stand-alone-test), *Told apart from its
neighbors*). Parallel cards that already state their difference clearly are fine.

## Which card is the better one

When two cards test the same fact, one stays. In this order:

1. **The card with the concrete example or scenario** stays over the plain statement of the same fact. Two rewordings
   with no example between them are equal on this point.
2. **The card that meets the [card rules](../../bim-write/references/card-rules.md)** (one fact, a self-contained
   front, an answer that isn't given away, the layout) stays over one that breaks them.
3. **The card already in Anki** stays over a draft that is no better: it has its review history.
4. Between two notes that are equal so far, keep either, and say which and why.

An `anchor` note is never the one proposed to go without its own explicit confirmation, whatever the order above
says. When the card that stays should also carry the other card's topic, that is a tag change for
`/bim-tag nid:<id>`.
