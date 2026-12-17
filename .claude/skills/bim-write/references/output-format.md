# Output Format

## Order of the reply

1. Every warning of the fact check, in one or two sentences each: what is wrong or outdated, in the request or on a
   card in Anki, what is right now, since which version, and the page. Then the answer to any question the request
   asks besides the cards.
2. The taxonomy line, e.g. *"Taxonomy: `topic/git.md`"*, and a one-line explanation of the topic if it helps.
3. The cards that are offered: the new ones, and the ones that replace a note in Anki (shown with that note).
4. **Already in Anki**: the cards that are not offered because a note holds their fact, each with its verdict and
   that note (see [overlap.md › Show the verdicts](overlap.md#5-show-the-verdicts)). With no overlap, the one line
   "Compared with the <n> notes in `default`: no overlap." Without Anki, the one line that the cards were not
   compared, and why.
5. **Suspended, on this subject**: the other suspended cards worth bringing back, as they are or with a new text
   (see [bring-back.md › Show them](bring-back.md#3-show-them)). Then, in one line each, how many more there are,
   with `/bim-revive <branch>`, and the held ones with their command. With none of these, leave the heading out.
6. **Proposed leaves**, when a card needs a tag its taxonomy lacks: per leaf, the tag line with its `#` comment, the
   file and section, the numbers of the cards it is for, and why no existing tag covers them (see
   [SKILL.md › Tag every card](../SKILL.md#5-tag-every-card)).
7. The total and the Bloom distribution of the new cards, e.g. "Total: 8 cards (2 more already in Anki, 5 to bring
   back). Bloom's distribution: remember: 5, understand: 2, apply: 1."
8. Short notes, only where they help: which facts are version-sensitive or unverified, which tags stand in for a
   missing taxonomy, two notes in Anki that duplicate each other, and an alternative front for any card that bends a
   rule.
9. **Sources**: the pages you actually fetched.
10. The leaf question, if any. Then the Anki dialog (see `add-to-anki.md`) or, when Anki isn't reachable, the copy
    hint (see below).

A single-card request ("rewrite #4") gets only the changed card with its tags, followed by one or two sentences on what
changed and why.

## Cards

Return each card wrapped in its own triple-backtick fenced code block (no language identifier). This is required even
though the card content itself contains HTML tags like `<code>` and `<pre>`: the fence is what makes those tags display
as visible literal markup instead of being rendered as live HTML. Never use an artifact, widget, or any other rendering
tool to display a card. The fenced block in the normal chat response is the only correct output format.

Number each card in bold above its block. Group cards under `##`/`###` subheadings when the topic has natural sections.
The numbers run through the whole batch, the cards under **Already in Anki** and **Suspended, on this subject**
included. A card about an outdated fact says so beside its number, `**4** · OUTDATED (removed in 1.25)`, and so does a
suspended card that was never right, `**9** · WRONG`.

**1**
```
Q: [question]
A: [answer]
Tags: topic::... bloom::...
```

The format is the same whether or not Anki is reachable. When it isn't, end the batch with this copy hint, in one line:
"Anki isn't reachable from here, so add the cards by hand: paste the text after `Q:` and `A:` into Front and Back
using each field's HTML editor (open it with the `<>` toggle beside the field name), and the text after `Tags:` into
the tags field. Fix what the Anki check reported to add cards from here instead (see `docs/ANKI_MCP.md`)."

## Optional Modifiers

The user may append any of these to a request to steer output:

| Modifier            | Example                                                                 |
|---------------------|-------------------------------------------------------------------------|
| Difficulty level    | `Difficulty level: beginner`                                            |
| Target card count   | `Target card count: ~20` (new cards; those already in Anki come on top) |
| Focus on a subtopic | `Focus on: indexing strategies`                                         |
