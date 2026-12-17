# Changing Cards

How to rewrite, simplify, split, or otherwise fix a card that already exists. This file holds the rules for the new
text. Who applies the text depends on where the card is:

- **A card in this conversation's batch** ("rewrite #4", "make it compact"): `bim-write` shows the changed card
  and offers it through the Add / Skip dialog again.
- **A note already in Anki**: `bim-fix` applies the change. It drafts the TO BE under this file and
  [`card-rules.md`](card-rules.md), and adds what only it does: the AS IS / TO BE approval, the undo log, the reset,
  and the daily budget. `bim-write` never edits an active note. When the user asks it to, it says the change goes
  through `/bim-fix nid:<id>`, and offers to tag the note with the matching `meta::` tag below so the change waits in
  the queue (a tag-only change, previewed as in
  [`bim-tag`'s tag rules](../../bim-tag/references/tag-rules.md#change-tags-on-existing-notes)).
- **A suspended note that comes back with a batch**: `bim-write` applies the change itself, with `bim-fix`'s undo log
  and reset, once the user approved that text ([bring-back.md](bring-back.md#5-apply)). There is no daily budget: the
  user chooses each card.
- **A pile of notes in a card review**: `bim-review` drafts the TO BE of every note it rewrites or replaces under
  this file and [`card-rules.md`](card-rules.md), in a batch file the user answers, and applies an approved batch
  with `bim-fix`'s undo log and reset. There is no daily budget: the cards it resets end suspended.
- **An active note that a new card overlaps**: `bim-write` finds it when it compares a batch with the deck
  ([overlap.md](overlap.md)). Where the note should be enhanced, merged with the draft, or split, it proposes the
  `meta::` tag below and `bim-fix` applies the fix; the draft is where the TO BE starts. Where the new card replaces
  the note, the note is soft-deleted as `meta::delete-candidate::superseded` once the card is added.

Every changed card meets the card rules and passes the
[Stand-alone test](card-rules.md#stand-alone-test). The context is the last thing to cut: making a card compact or
simpler never drops the setting, and each card of a split carries its own.

## Fixes

Each `meta::` tag in the table ([`docs/ANKI_SYSTEM.md` › meta:: Tag
Taxonomy](../../../../docs/ANKI_SYSTEM.md#meta-tag-taxonomy)) names one fix. A request in plain words ("too long",
"confusing") maps to the same fixes. `meta::needs-review` names none: the card is looked at first, and the fix is
whichever of these it turns out to need.

| Fix          | Tag                    | What to do                                                                                                            |
|--------------|------------------------|-----------------------------------------------------------------------------------------------------------------------|
| Split        | `meta::needs-split`    | One atomic card per fact. Each card gets its own opening context; the original's opening sentence doesn't carry over. |
| Simplify     | `meta::needs-simplify` | Cut every word that doesn't change the meaning; plain words instead of jargon. Keep the context.                      |
| Rewrite      | `meta::needs-rewrite`  | Work out what the card is trying to test, then write it again from the card rules.                                    |
| Add context  | `meta::needs-context`  | Make it pass the Stand-alone test: name the setting, explain terms, state what sets it apart from parallel cards.     |
| Add example  | `meta::needs-example`  | Add the smallest concrete example (a command, a value, a snippet in `<pre>`) to the back, or to the front if needed.  |
| Disambiguate | `meta::ambiguous`      | List the defensible answers; narrow the front until exactly one is right.                                             |
| Fix layout   | `meta::needs-layout`   | `<code>` / `<pre>` instead of Markdown, `<pre>` lines of 35 characters or fewer, no `&nbsp;`.                         |
| Check a fact | `meta::not-sure`       | Verify the claim (below); correct it if wrong.                                                                        |

While fixing one problem, fix any other rule the card breaks, and say so.

A hint that repeats the question or the answer, or says the obvious, breaks [Hints](card-rules.md#hints). The fix
is a Simplify: write a hint that adds something, or cut it. The front and the answer stay as they are.

## Checking facts

The same rule as for new cards ([SKILL.md › Check the facts](../SKILL.md#3-check-the-facts)): verify against the
product's current official documentation on the web, not memory. Name the page and the version in the reason for the
change. If the claim can't be verified, say so and change nothing; never present a guess as checked. A card that is
wrong and not worth fixing is proposed for the soft delete as `meta::delete-candidate::wrong` instead.

## Not worth fixing

A card that is trivial, outgrown, obsolete, or wrong gets no new text. Propose the soft delete with the matching
`meta::delete-candidate::<reason>` ([`docs/ANKI_SYSTEM.md` › Deleting
Cards](../../../../docs/ANKI_SYSTEM.md#deleting-cards)).

## Cloze and other non-`xbasic` notes

Q/A on `xbasic` is the only card type, so a cloze note or any other note type is never fixed in place. First ask
whether the user wants to keep the fact, given in one plain sentence. If so, write it as new `xbasic` cards:

- Each cloze deletion that tests a separate fact becomes its own card.
- The deletion's hint (`{{c1::answer::hint}}`) and an `Extra` / `Description` field are material for the context on
  the front or a bracketed hint on the back, not text to copy.
- A deletion leans on the sentence around it, so each new front states that context itself.

The new cards replace the original, which is soft-deleted as `meta::delete-candidate::superseded`. If the fact isn't
worth keeping, propose the soft delete with the reason that fits (`low-value`, `obsolete`, `wrong`).

## Tags of the changed card

A change to the text doesn't change the classification by itself. When it does (a split card covers a narrower topic,
a rewrite changes the Bloom's level), choose the tags under
[`bim-tag`'s tag rules](../../bim-tag/references/tag-rules.md#choose-the-tags). The `bloom::` level follows the
question: a split card may sit at a different level than the original.
