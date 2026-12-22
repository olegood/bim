# Card Rules

The full card-writing rules, for new cards and changed ones alike (the fixes for an existing card are in
[changing-cards.md](changing-cards.md)). Read this before writing the first card of a session. The worked examples at
the end show the exact HTML formatting expected.

## Card structure

- One atomic fact per card — never combine multiple facts. Violating this is the primary cause of leeches.
- Each card must be fully self-contained: include enough context on the question side so the card makes sense during
  random review without relying on surrounding cards or session order. Write as if the reviewer last saw this topic 8
  months ago. Every card, new or changed, passes the [Stand-alone test](#stand-alone-test).
- Card type is strictly Q/A (front/back). Never produce cloze deletions, reverse cards, or any other note type.
- The card must be answerable in under 5–7 seconds — if it takes longer, the card is too complex and must be split.

## Stand-alone test

A card comes up months later, in random order, between cards from unrelated topics, without its batch, its source,
or the cards written next to it. Before a card is final, whether it is new or changed, read it cold, as if it were
the only card of the day, and check:

- **Setting:** the front names the product, tool, language, or domain (and the version when the fact depends on it).
  A card that could belong to two topics ("which flag runs it in the background?") names the one it belongs to.
- **No outside references:** nothing points outside the card: "this", "it", "the above", "the previous card", "as
  before", "in the example", "in this chapter", "the author", "option B", "our service". "In this query" is fine only
  when the query is on the card.
- **Every term is known or explained:** a term the reader wouldn't know cold (a book's toy example, a variable from the
  source, a project's own name) is replaced by a generic one or explained on the card.
- **Told apart from its neighbors:** when another card asks a parallel question (Groovy vs Kotlin DSL, `--soft` vs
  `--mixed`, Kafka vs RabbitMQ retention), the front states the detail that tells them apart. Otherwise the two
  interfere in mixed reviews. Look at the rest of the batch, and at the cards in Anki when you can search them.
- **The back stands alone too:** no "see above", "same as card 3", or "yes, as before"; a hint reads without the batch.
- **Tags don't count:** the answer side's footer shows the `topic::` path, but the text alone must carry the context.

The context must not give the answer away. If the needed context makes the card too long, narrow the question or split
it; never drop the context. When a card is changed (rewritten, made compact, simplified, split), the context is the
last thing to cut, and each card of a split carries its own: the original's opening sentence doesn't carry over.

## Question quality

- Question must be unambiguous with exactly one correct answer.
- Keep the front to about 25 words, not counting a `<pre>` block. It's a soft cap: the context the
  [Stand-alone test](#stand-alone-test) needs comes first. A front well over it usually asks two questions (split it)
  or explains more than the answer needs (narrow it).
- Open with the product or setting so the card stands alone: "In Kafka, …", "In Python 3.12, …", "In a Dockerfile,
  which instruction …", "In Gradle, …".
- Say what kind of answer is expected: "which subcommand", "which flag", "which XML element", "which three states",
  "what command". Leave out "exact": the code on the back is the answer, so the word adds nothing. Keep it only
  where it is part of the fact or of the task:

  | Front                                                                                 | "exact"                                                 |
  |---------------------------------------------------------------------------------------|---------------------------------------------------------|
  | In Vim, which ~~exact~~ key undoes the last change?                                   | Drop: the key is the answer                             |
  | In Vagrant, what ~~exact~~ command shuts down the machine gracefully?                 | Drop: the command is the answer                         |
  | In LangChain, which ~~exact~~ message class represents the model's reply turn?        | Drop: the class name is the answer                      |
  | In a Deployment's selector, which field lists exact key/value pairs a pod must carry? | Keep: exact match against operators is the fact         |
  | In `grep` BRE, what is the exact-count quantifier?                                    | Keep: a term                                            |
  | In a uv project, which file records the exact resolved version of every package?      | Keep: what the lockfile pins is the fact                |
  | In jq, … Given `data.json` … Produce this exact output: `<pre>…</pre>`                | Keep: the quotes and spacing of the output are the task |

- Never put the answer, or an obvious part of it, on the front. If the answer is `--dry-run`, don't write "do a dry
  run"; if the answer is `git stash`, don't write "stash". Describe the purpose or behavior instead.
- Disambiguate overloaded words: "container image", not "image", when a disk image could be meant; "Kubernetes
  Service", not "service", when a systemd unit could be meant.
- Prefer plain words over jargon the reader would have to guess ("keeps running after you close the terminal", not
  "daemonized").
- Phrase positively. Avoid "don't", "never", and "Which is NOT…" on the front; state the goal and ask what achieves it.
- Avoid yes/no questions. When the misconception is a wrong "yes", ask "what happens when…" instead.
- Use concrete, specific prompts — never vague ("Tell me about X").
- Prefer "why" and "when" questions over "what" questions where they fit — they produce deeper, more durable recall.

## Answer quality

- Answer must be a single word or short phrase (under 10 words). Exceptions: code and CLI answers (see **Code and CLI
  cards**), and enumeration cards the user asked for.
- Never require multi-step reasoning or computation.
- A hint in square brackets may follow the answer, only when it adds something the card lacks: see [Hints](#hints).

## Hints

A hint is a few words in square brackets at the very end of the back. The card shows it as a muted line under the
answer. It is optional, and it has one job: to give the reader something that the question and the answer don't, so
that the answer is easier to remember next time.

- **It adds, and never repeats.** Read the front, then the answer, then the hint. A hint that says again what one of
  them said, in the same or in other words, is cut: the question turned into a decoding, the answer shortened, the
  answer's rule stated once more.
- **It is not obvious.** If the reader sees it on the card without being told, it is noise. A letter is decoded only
  when the card doesn't already say the word: under "which flag streams new output?" `[-f = follow]` gives the word;
  under "which flag limits entries to the current boot?" `[-b = boot]` gives nothing.
- **No hint is better than a filler.** Most cards need none. When nothing below fits, leave the hint out.
- **A few words, one idea, one line.** A hint supports the card's fact and is not graded. A second fact worth
  knowing is a second card.
- **It reads without the batch** ([Stand-alone test](#stand-alone-test)), and it comes last on the back, right after
  the answer's closing `</code>` or `</pre>` when there is one. A square bracket inside a hint has its pair there
  too: the card finds the hint by its brackets.

What a good hint does. Pick the one that helps this card most:

| The hint                   | Gives                                                            | Example                                                   |
|----------------------------|------------------------------------------------------------------|-----------------------------------------------------------|
| Decodes an opaque name     | The word behind a letter or abbreviation, new to the card        | `<code>ss</code> [socket statistics]`                     |
| Is a mnemonic              | An image, a pattern, or a link to something the reader knows     | `<code>tac</code> [cat spelled backwards]`                |
| Names the nearest neighbor | The look-alike the answer gets confused with, and how it differs | `<code>2380</code> [clients use 2379]`                    |
| Gives the reason           | The rule or mechanism the answer follows from                    | `2000 [container overrides pod]`                          |
| Shows it once              | The smallest example, or the shape of the value                  | `<code>/etc/group</code> [name:x:GID:members]`            |
| Marks the edge             | The default, the catch, or the step that follows                 | `<code>git reset --soft HEAD~3</code> [then commit once]` |

Hints that fail, and what replaces them:

| Front (short)                                    | Answer and hint that fails                     | Why it fails             | Better                                 |
|--------------------------------------------------|------------------------------------------------|--------------------------|----------------------------------------|
| In Vim, which key opens a new line below …?      | `<code>o</code> [o = open a new line below]`   | Repeats the question     | `[capital O opens above]`              |
| In `journalctl`, which flag … current boot?      | `<code>-b</code> [-b = "boot"]`                | The word is on the front | `[-b -1 = the previous boot]`          |
| In Claude, what are packaged workflows … called? | `Agent Skills [skills]`                        | Shortens the answer      | `[each is a folder with a SKILL.md]`   |
| When `allow` and `deny` both match, which wins?  | `<code>deny</code> [deny always wins]`         | States the answer again  | `[checked in order: deny, ask, allow]` |
| In uv, which flag adds to the `dev` group?       | `<code>--dev</code> [dev = development group]` | Obvious                  | `[same as --group dev]`                |
| Which command changes the current directory?     | `<code>cd</code> [change directory]`           | Repeats the question     | `[no argument = your home directory]`  |

To test a hint, cover it and ask what the card lost. Nothing: cut it.

## Content quality

- Reformulate in plain language — never copy-paste source text verbatim. Exception: code, identifiers, and CLI.
- Prefer concrete examples over abstract definitions.
- If a concept has multiple facets, split into multiple cards.
- Each card should connect to a broader knowledge framework, not float as an isolated fact.
- Never create a card that tests material the reader would need to half-guess — every card must encode a clear, fully
  understood fact. If a fact can't be verified, say so after the cards rather than presenting it as certain.
- Every word on a card must earn its place: if removing a word doesn't break the card, remove it. But never sacrifice
  clarity for brevity — a card too short to be unambiguous is worse than one slightly longer. The goal is precise
  minimum, not just minimum.
- Never use `&nbsp;` or any non-breaking space entity. Use regular spaces only. Non-breaking spaces break search, cause
  invisible formatting bugs, and render inconsistently across Anki clients.

## Versions and dates

- When a fact depends on a version, name the version on the front ("In Python 3.12", "Since Kubernetes v1.29").
  Don't put calendar dates ("As of Oct 2026") on the front.
- Write for the current stable release. When a taxonomy's **Version:** field names both a stable line and a preview
  or beta, cover the preview only when the user asks for it, and name it on the front.
- Follow the current official docs, even where a taxonomy's version note is older; point out the discrepancy after the
  cards.

## Batch shape

- Cover the topic from several angles: what it is, its exact name or syntax, how it differs from its nearest neighbor,
  and when to use it.
- For exam or interview topics, add one or two scenario cards per batch, at the level the format tests
  ([`docs/ANKI_BLOOMS.md` › Which Levels Matter](../../../../docs/ANKI_BLOOMS.md#which-levels-matter)), since
  `bim-cram` drills only those levels:
    - **Hands-on exam** (CKAD, CKA, RHCSA): `bloom::apply`, a task on the front, the one command or value on the back.
    - **Scenario-based exam or interview** (system design): `bloom::analyze` or `bloom::evaluate`, a symptom or
      requirement on the front, the best fix on the back.
    - Favor the fix the official exam guide or docs recommend, and a fix that removes the cause over one that works
      around it.
- Keep most cards at `bloom::remember` or `bloom::understand`, but don't let a subject stop at recall. A batch of 5 or
  more new cards on one subject moves it toward
  [the minimum per tag](../../../../docs/ANKI_BLOOMS.md#the-minimum-per-tag):
    - At least one `bloom::understand` card: why it works that way, or what goes wrong without it.
    - At least one `bloom::apply` card when the subject is something the user does (a command, a config, an API) and
      this isn't their first pass: the request says so, or the deck already holds recall cards on it.
    - The level comes from the question. Never reword a recall question to look like a higher level, and never go over
      a card count the user set. When the material holds no honest card for a level, or the deck already has one,
      leave it out and say so in one line of the notes.

## Enumeration cards

Only when the user asks for them ("one card listing all", "one card for the four values"):

- Put the items in a `<pre>` block, one per line, aligned, with a few words of meaning per item.
- Order the items by a principle the reader can reconstruct (least to most restrictive, lifecycle order, layer order)
  and say what it is in the hint.
- End with a compact mnemonic in brackets.
- Mention after the card that it is a deliberate exception to the atomicity rule.

## Alias cards

When two names do the same thing (`docker ps` and `docker container ls`, `k get po` and `k get pods`),
make one card whose front avoids both names and whose answer gives both
(`<code>docker ps</code> = <code>docker container ls</code>`), with a mnemonic linking them.

## Code and CLI cards

- When the answer is a command, flag, syntax pattern, identifier, or code snippet, reproduce it exactly — verbatim
  precision is the point. The "reformulate in plain language" rule does not apply to code.
- Anki renders HTML, not Markdown. Never use Markdown backticks or fenced code blocks *inside card content*:
    - Wrap inline code — commands, options, parameters, file names, config keys, values, tool names — in `<code>` tags,
      on both sides of the card.
    - Wrap multi-line code, commands, or output in `<pre>` tags.
- Format the front exactly like the back: code on the question side is never left as plain, unwrapped text.
- Escape angle brackets that should appear as text: write `&lt;` and `&gt;` for placeholders such as
  `git push origin &lt;branch&gt;` and for XML tags shown as examples, so Anki doesn't treat them as HTML.
- Inside `<pre>`, keep every line to a maximum of 35 characters so the card renders without horizontal scrolling on
  narrow screens. If a line must be longer (a long identifier), let it run ragged rather than break the identifier.
- If a single CLI command is longer than 35 characters, split it across lines with a trailing backslash `\`, breaking
  at flag or argument boundaries. In JSON, wrap a long string value onto the next line and say so after the card.
- The answer may exceed 10 words if it is a single command or one-liner, but never more than one logical command per
  card. If a workflow requires multiple commands, split into separate cards.
- Break complex commands into layers: one card for the base command, separate cards for important flags. For example,
  `<code>mvn clean install</code>` is one card; `<code>-DskipTests</code>` is another.
- Make explicit that syntax is expected: "What command …", "Write the YAML frontmatter that …".
- For CLI flags, name the tool and the goal on the front — "In Gradle, what flag skips test execution during a build?",
  not "What does `<code>-x test</code>` do?"
- Write every `kubectl` command with the alias `k`, on both sides of the card: `<code>k get pods</code>`, not
  `<code>kubectl get pods</code>`. The tool's name in prose stays `kubectl` ("In `kubectl`, which flag …"), so the
  front still names its setting. A card in Anki that differs only in `kubectl` or `k` holds the same fact: never add a
  second card, replace the card, or queue a fix for the alias alone.
- When the answer is a terse flag, option, key, or symbol whose letter stands for a word the card doesn't say, add
  that word as the hint: `<code>-x test</code> [-x = "exclude" a task]`. When the front already says the word, the
  letter is obvious: give the neighboring flag, the long form, or no hint ([Hints](#hints)).
- For tag or syntax cards, the answer may be the exact name in `<code>`, followed by the smallest possible example in
  `<pre>`.

## Examples

Note the HTML tags on both sides, the 35-character line cap inside `<pre>`, the `\` continuation, the escaped angle
brackets, and the bracketed hints: each adds a word, a neighbor, or a reason its card doesn't state, and two cards
have none.

```
Q: In Gradle, what flag do you pass to <code>gradle build</code> to skip test execution?
A: <code>-x test</code> [-x = "exclude" a task]

Q: What <code>docker run</code> command starts an nginx container named web in the background, mapping host port 8080 to container port 80?
A: <pre>docker run -d \
  --name web \
  -p 8080:80 \
  nginx:latest</pre>[-d = "detached"]

Q: Write a bash <code>if</code> statement that prints "empty" when the file <code>out.log</code> has a size of zero bytes or does not exist.
A: <pre>if [[ ! -s out.log ]]; then
  echo "empty"
fi</pre>[-s is true for a non-empty file; ! flips it]

Q: In this query, which clause filters rows before grouping?<pre>SELECT dept, COUNT(*)
FROM emp
WHERE active = 1
GROUP BY dept;</pre>
A: <code>WHERE active = 1</code> [HAVING filters the groups, after GROUP BY]

Q: In git, which <code>git push</code> flag overwrites the remote branch only if nobody has pushed to it since your last fetch?
A: <code>--force-with-lease</code> [lease = the remote ref you last saw]

Q: In a Maven <code>pom.xml</code>, which child element of <code>&lt;dependency&gt;</code> limits a library to compiling and running tests?
A: <code>&lt;scope&gt;</code><pre>&lt;scope&gt;test&lt;/scope&gt;</pre>

Q: Write the <code>kubectl</code> command that creates a Deployment named web from image <code>nginx:1.27</code> with 3 replicas.
A: <pre>k create deployment web \
  --image=nginx:1.27 \
  --replicas=3</pre>

Q: In Docker, which classic command and its management-command equivalent both list running containers?
A: <code>docker ps</code> = <code>docker container ls</code> [ps = Unix "process status"]
```
