# Card Rules

The full card-writing rules. Read this before writing the first card of a session. The worked examples at the end show
the exact HTML formatting expected.

## Card structure

- One atomic fact per card — never combine multiple facts. Violating this is the primary cause of leeches.
- Each card must be fully self-contained: include enough context on the question side so the card makes sense during
  random review without relying on surrounding cards or session order. Write as if the reviewer last saw this topic 8
  months ago.
- Card type is strictly Q/A (front/back). Never produce cloze deletions, reverse cards, or any other note type.
- The card must be answerable in under 5–7 seconds — if it takes longer, the card is too complex and must be split.

## Question quality

- Question must be unambiguous with exactly one correct answer.
- Open with the product or setting so the card stands alone: "In Kafka, …", "In Python 3.12, …", "In a Dockerfile,
  which instruction …", "In Gradle, …".
- Say what kind of answer is expected: "which subcommand", "which exact flag", "which XML element", "which three
  states", "what exact command".
- Never put the answer, or an obvious part of it, on the front. If the answer is `--dry-run`, don't write "do a dry
  run"; if the answer is `git stash`, don't write "stash". Describe the purpose or behaviour instead.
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
- Add a brief hint in square brackets after the answer when it aids recall: a mnemonic, the letter-to-word decoding of a
  flag, or the one detail that prevents a common confusion. Keep hints to a few words, e.g. `[LIFO: last in, first out]`,
  `[two underscores, twice]`, `[deny beats allow]`.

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

## Versions, dates, and sources

- When a fact depends on a version, name the version on the front ("In Python 3.12", "Since Kubernetes v1.29").
  Don't put calendar dates ("As of Oct 2026") on the front.
- Write for the current stable release. When a taxonomy's **Version:** field names both a stable line and a preview
  or beta, cover the preview only when the user asks for it, and name it on the front.
- Follow the current official docs, even where a taxonomy's version note is older; point out the discrepancy after the
  cards.
- When the user gives no source, tag official documentation as `source::docs::<product>`. If [`docs/ANKI_SYSTEM.md` ›
  source::](../../../../docs/ANKI_SYSTEM.md#source--where-the-knowledge-came-from) lists an established slug for the
  product, use exactly that slug; otherwise use the product's short lowercase name (`source::docs::kafka`). A second
  spelling for the same docs splits the user's searches.

## Batch shape

- Cover the topic from several angles: what it is, its exact name or syntax, how it differs from its nearest neighbour,
  and when to use it.
- For exam or interview topics, add one or two scenario cards per batch, at the level the format tests
  ([`docs/ANKI_BLOOMS.md` › Which Levels Matter](../../../../docs/ANKI_BLOOMS.md#which-levels-matter)), since
  `bim-cram` drills only those levels:
    - **Hands-on exam** (CKAD, CKA, RHCSA): `bloom::apply`, a task on the front, the one command or value on the back.
    - **Scenario-based exam or interview** (system design): `bloom::analyze` or `bloom::evaluate`, a symptom or
      requirement on the front, the best fix on the back.
    - Favour the fix the official exam guide or docs recommend, and a fix that removes the cause over one that works
      around it.
- Keep most cards at `bloom::remember` or `bloom::understand`.

## Enumeration cards

Only when the user asks for them ("one card listing all", "one card for the four values"):

- Put the items in a `<pre>` block, one per line, aligned, with a few words of meaning per item.
- Order the items by a principle the reader can reconstruct (least to most restrictive, lifecycle order, layer order)
  and say what it is in the hint.
- End with a compact mnemonic in brackets.
- Mention after the card that it is a deliberate exception to the atomicity rule.

## Alias cards

When two names do the same thing (`docker ps` and `docker container ls`, `kubectl get po` and `kubectl get pods`),
make one card whose front avoids both names and whose answer is `<code>/a</code> = <code>/b</code>` with a mnemonic linking them.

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
- Make explicit when exact syntax is expected: "What exact command …", "Write the YAML frontmatter that …".
- For CLI flags, name the tool and the goal on the front — "In Gradle, what flag skips test execution during a build?",
  not "What does `<code>-x test</code>` do?"
- When the answer is a terse flag, option, key, or symbol, append a short mnemonic in square brackets that decodes the
  letter into the word it stands for — e.g. `<code>-s</code> [-s = "has size"]`. Place it immediately after the closing
  `</code>` or `</pre>`.
- For tag or syntax cards, the answer may be the exact name in `<code>`, followed by the smallest possible example in
  `<pre>`.

## Examples

Note the HTML tags on both sides, the 35-character line cap inside `<pre>`, the `\` continuation, the escaped angle
brackets, and the bracketed hints.

```
Q: In Gradle, what flag do you pass to <code>gradle build</code> to skip test execution?
A: <code>-x test</code> [-x = "exclude" a task]

Q: What <code>docker run</code> command starts a detached nginx container named web, mapping host port 8080 to container port 80?
A: <pre>docker run -d \
  --name web \
  -p 8080:80 \
  nginx:latest</pre>[-d = "detached"]

Q: Write a bash <code>if</code> statement that prints "empty" when the file <code>out.log</code> has a size of zero bytes or does not exist.
A: <pre>if [[ ! -s out.log ]]; then
  echo "empty"
fi</pre>[-s = "has size" (true when non-empty)]

Q: In this query, which clause filters rows before grouping?<pre>SELECT dept, COUNT(*)
FROM emp
WHERE active = 1
GROUP BY dept;</pre>
A: <code>WHERE active = 1</code> [WHERE filters rows; HAVING filters groups]

Q: In git, which <code>git push</code> flag overwrites the remote branch only if nobody has pushed to it since your last fetch?
A: <code>--force-with-lease</code> [lease = the remote ref you last saw]

Q: In a Maven <code>pom.xml</code>, which child element of <code>&lt;dependency&gt;</code> limits a library to compiling and running tests?
A: <code>&lt;scope&gt;</code><pre>&lt;scope&gt;test&lt;/scope&gt;</pre>

Q: Write the <code>kubectl</code> command that creates a Deployment named web from image <code>nginx:1.27</code> with 3 replicas.
A: <pre>kubectl create deployment web \
  --image=nginx:1.27 \
  --replicas=3</pre>

Q: In Docker, which classic command and its management-command equivalent both list running containers?
A: <code>docker ps</code> = <code>docker container ls</code> [ps = Unix "process status"]
```
