# Apply Tasks

How to write, grade, and learn from the tasks of an apply session (`SKILL.md` step 8). A card asks for one fact. A
task asks the user to **use** facts they already hold: several at once, in a situation no card describes. That is
Bloom's Apply and Analyze ([`docs/ANKI_BLOOMS.md`](../../../../docs/ANKI_BLOOMS.md)), and it is where recall turns
into skill.

The pool the script printed is the user's learned vocabulary. Everything a task needs comes from it.

## Contents

- [Read the pool first](#read-the-pool-first)
- [Task forms](#task-forms)
- [Writing a task](#writing-a-task)
- [The reference answer](#the-reference-answer)
- [Grading](#grading)
- [From a task to a card proposal](#from-a-task-to-a-card-proposal)

## Read the pool first

Choose the form from **what the cards' Backs hold**, not from the topic's name. A Kafka pool can be commands,
configuration keys, or delivery semantics, and each calls for another kind of task. A pool drawn from several
areas is usually of several kinds: decide per area.

| The Backs hold                                                     | Kind                     |
|--------------------------------------------------------------------|--------------------------|
| Commands, subcommands, flags, exit codes                           | Commands                 |
| Regex, globs, SQL, `jq`, cron, query or format expressions         | Patterns and expressions |
| Classes, functions, annotations, language features                 | Code and APIs            |
| Keys and values of a file: a manifest, `settings.json`, a pipeline | Configuration            |
| How a system behaves, and why: guarantees, limits, failure modes   | Concepts and mechanisms  |
| Phases, roles, artifacts, steps of a way of working                | Methods and processes    |
| Definitions, names, defaults, numbers                              | Terms and facts          |

## Task forms

The slug is what `tasks` records as the task's form. Use these; make a new slug (lowercase, hyphens) only when
none fits.

**Commands** (a CLI: `grep`, `git`, `kubectl`, `docker`, `ollama`, `sdk`, `claude`)

| Form            | The task gives                                            | The answer                          |
|-----------------|-----------------------------------------------------------|-------------------------------------|
| `combine-flags` | A goal that needs three things at once                    | One command                         |
| `pipeline`      | A question about a small input that one tool can't answer | Two or three commands, piped        |
| `sequence`      | A state now and a state wanted                            | The commands, in order              |
| `script`        | A decision a script has to make                           | The condition or loop, by exit code |
| `predict`       | A command and a short input                               | What it prints, or its exit code    |
| `repair`        | A command that doesn't do what its comment says           | The wrong part, and the fix         |

**Patterns and expressions** (regex, glob, SQL, `jq`, cron, PromQL)

| Form            | The task gives                                     | The answer                    |
|-----------------|----------------------------------------------------|-------------------------------|
| `write-pattern` | Strings to match and strings to leave out          | The expression                |
| `predict`       | An expression and six strings or rows              | Which of them it matches      |
| `translate`     | An expression in one dialect, when both have cards | The same in the other dialect |
| `repair`        | An expression that matches too much or too little  | The fix                       |

**Code and APIs** (a language, a framework, a library, an SDK)

| Form       | The task gives                                 | The answer                   |
|------------|------------------------------------------------|------------------------------|
| `snippet`  | A small job that needs two features together   | 3 to 10 lines                |
| `predict`  | A short snippet                                | Its output, or the exception |
| `find-bug` | A snippet with one defect that a card explains | The line, and why            |
| `refactor` | Lines written the long way                     | The same with the feature    |

**Configuration** (Kubernetes manifests, Compose, CI files, Claude Code settings, hooks, frontmatter)

| Form           | The task gives                                 | The answer                           |
|----------------|------------------------------------------------|--------------------------------------|
| `write-config` | A behavior that is wanted                      | The fragment: only the keys it needs |
| `predict`      | A fragment and an event                        | What happens                         |
| `find-bug`     | A fragment and a symptom                       | The key or value that is wrong       |
| `choose`       | A need that two or three mechanisms could meet | The one that fits, with its reason   |

**Concepts and mechanisms** (delivery guarantees, caching, consensus, scheduling, an LLM's context)

| Form        | The task gives                          | The answer                           |
|-------------|-----------------------------------------|--------------------------------------|
| `scenario`  | A concrete situation and a goal         | The decision, with its one reason    |
| `diagnose`  | A symptom, and what is known to be fine | The cause, where two mechanisms meet |
| `trace`     | An event                                | What happens, step by step, in order |
| `what-if`   | A working setup and one change          | The effect                           |
| `trade-off` | Two options and one constraint          | Which fits, and what it costs        |

**Methods and processes** (a methodology, a workflow, roles, a checklist, a review or release procedure)

| Form           | The task gives                 | The answer                          |
|----------------|--------------------------------|-------------------------------------|
| `next-step`    | A project in some state        | What comes next, by whom, with what |
| `assign`       | A piece of work                | The role, phase, or artifact it is  |
| `spot-the-gap` | An account of work done        | The step that was skipped           |
| `plan`         | A case, and steps out of order | The order for this case             |

**Terms and facts** (definitions, names, defaults, limits)

| Form         | The task gives             | The answer                           |
|--------------|----------------------------|--------------------------------------|
| `classify`   | Three or four cases        | The term each one is                 |
| `compute`    | A case with numbers        | The result, from the cards' defaults |
| `tell-apart` | Two neighbors and one case | The difference that decides the case |
| `explain`    | Two terms                  | Two sentences that link them rightly |

Some pools give no honest task: unrelated names, an acronym list, one-word facts with nothing to combine. Don't
force one. Write the tasks the pool does give, say how many that is, and offer a plain practice session
(`/bim-quiz <scope> practice`) for the rest.

## Writing a task

1. **Sources.** A task needs the facts of two to four pool cards. A task that one card answers is that card's
   question again. One exception: a principle put to a case the card doesn't describe (`scenario`, `diagnose`)
   may rest on one card. Keep those to a minority.
2. **Nothing beyond the pool.** The user is asked to combine what they learned, not to know more. A fact the
   answer needs and no pool card holds is either **given in the task** ("`sort | uniq -c` counts equal
   neighboring lines") or the task changes. This includes the second tool of a pipeline.
3. **A new surface.** Never reuse a card's own example, file name, or wording: recognizing a card is not applying
   it. [`docs/ANKI_BLOOMS.md`](../../../../docs/ANKI_BLOOMS.md#keeping-upper-level-cards-honest) says how a scenario
   decays into recall.
4. **Name the goal, not the means.** "How many lines of `app.log` mention a timeout, in any letter case?" and not
   "use `-c` and `-i`". The form's name doesn't appear in the task either when it would give the answer away.
5. **Checkable.** One goal, one question. Show the input when the answer depends on it, three to six lines of it.
   State the environment as the cards do (GNU `grep`, a product's version).
6. **Short.** Read in half a minute, answered in one to five lines of typing.
7. **Well-learned cards first.** Prefer cards with a long interval and few lapses, and cards the pool doesn't
   mark as used in an earlier task. A task built on a card that keeps lapsing tests the lapse.
8. **A mix.** Vary the forms. Start with a task of two cards and end with the ones of three or four. In a pool
   of several areas, most tasks stay inside one area; one may bridge two when the bridge is real.
9. **A card you think is wrong.** Don't build on it. Keep it for the session's end
   ([SKILL.md step 6](../SKILL.md#6-cards-that-keep-failing)).

## The reference answer

Solve every task yourself before you ask it, and keep the answer to yourself.

- Check each part of your answer against the Back of the card it comes from.
- Where the answer depends on behavior that no card states (does `-c` count lines when `-o` is given? which of
  two hooks runs first?), check it in the official documentation before the task is asked, or change the task.
  A task with a wrong reference answer teaches a wrong fact.
- Write down what else would be right: another flag order, a longer way, another tool the cards teach.

You may run your own answer to check it, on files you make in the scratchpad, when the tool on this machine is
the one the cards are about. Check that first (`grep --version`): a Mac's tools are often not the GNU ones the
cards describe.

## Grading

- **Against the goal, not against your answer.** Whatever reaches the goal is `right`: another order, another
  valid way, a longer way. Show the shorter one afterwards, as a remark.
- **`partial`**: the approach is right, and one part is missing or wrong. **`wrong`**: it would not reach the
  goal, or there is no approach. "I don't know" is `wrong`; an answer after a hint is `partial` at best.
- **A literal counts when it changes what happens** (`-r` for `-R`, `>` for `>>`). A typo that changes nothing
  doesn't: say you read it as a typo.
- **Unsure whether the user's answer works?** Check the documentation. Run it only when all of this holds: the
  tool here is the cards' tool, the command only reads, and it reads files you made in the scratchpad. Otherwise
  say you couldn't verify it, and don't mark it wrong. Never mark a user wrong on your own recollection.
- **Name the card behind each miss**: its question in a few words, and its Back from the pool. Those cards go
  after the grade in `mark` and `close` (`2=partial:8`).
- **A miss that no pool card holds** is not a miss by the cards: say so. It may be a gap (below).
- **Be honest.** A `partial` rounded up to `right` hides exactly what the session is for.

## From a task to a card proposal

Most tasks leave no card. A task the user solved proposes nothing: the cards work. From the misses, at most
**three** proposals a session, and none is normal:

- **Gap**: the answer needed a fact of the scope that no pool card holds. Propose that fact, as one card.
- **Idiom**: the user knew the parts and not how they combine, and the combination is a unit they would use
  again. Propose it as one `bloom::apply` card.
- **Distinction**: two pool cards were mixed up. Propose one `bloom::analyze` card that tells them apart, or
  `meta::needs-context` on the two (step 6), not both.
- **Nothing** for a part that was forgotten and that a pool card holds: the card exists, and comes up in its own
  reviews.
- **Nothing** for a combination that matters only in the task's own scenario.

A proposal is one line: the fact in a sentence, the task that showed it, its level, and the source notes. Write
no Front and no Back here: card text is `bim-write`'s, and so is the check that no card holds the fact already.
A card must still test one fact
([`card-rules.md`](../../bim-write/references/card-rules.md)): an idiom that needs two questions is two
proposals, or none.
