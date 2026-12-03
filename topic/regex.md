# Regular Expressions Tag Taxonomy

Tag taxonomy for regular expressions, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::regex` — all regular expression knowledge lives under this
single root. Search with `tag:topic::regex*` to find every card.

**Scope:** Covers the mental model, construction fundamentals, character
classes, quantifiers, anchors, grouping, alternation, backreferences, and
basic search/replace operations. The goal is fluent reading and writing of
everyday regex — not memorising complex expressions. Advanced topics
(lookahead, lookbehind, atomic groups, possessive quantifiers, conditionals)
are stubbed at the bottom for future expansion only.

**Depth rule:** Maximum three levels. This taxonomy is intentionally shallow —
one level of depth covers most of the content.

**Related files:**

- `linux.md` — `topic::linux::grep::*` applying regex on the command line
- `linux.md` — `topic::linux::vim::search::*` Vim's BRE/very-magic search
- `python.md` — `topic::python::stdlib::re` Python `re` module

---

## Table of Contents

- [Mental Model](#mental-model)
- [Literal Characters and Escaping](#literal-characters-and-escaping)
- [The Dot](#the-dot)
- [Character Classes](#character-classes)
- [Shorthand Character Classes](#shorthand-character-classes)
- [Anchors](#anchors)
- [Quantifiers](#quantifiers)
- [Greedy vs Lazy](#greedy-vs-lazy)
- [Grouping and Capturing](#grouping-and-capturing)
- [Alternation](#alternation)
- [Backreferences](#backreferences)
- [Flags and Modifiers](#flags-and-modifiers)
- [Search and Replace](#search-and-replace)
- [Flavour Differences](#flavour-differences)
- [Reading and Debugging Regex](#reading-and-debugging-regex)
- [Advanced — Stub](#advanced--stub)
- [Bloom's Guidance](#blooms-guidance)

---

## Mental Model

The most important section. A correct mental model prevents the most common
mistakes and makes every other tag easier to learn.

```
topic::regex::model::what-it-is           # a pattern that describes a set of strings — not a program, not a grammar
topic::regex::model::left-to-right        # engine reads the pattern left to right, tries to match against input
topic::regex::model::first-match          # most engines return the first (leftmost) match, not the longest or best
topic::regex::model::greedy-default       # quantifiers are greedy by default — they consume as much as possible
topic::regex::model::backtracking         # when a greedy match fails, engine backtracks and retries with less — can be slow
topic::regex::model::read-before-write    # read an existing regex before writing a new one — understanding beats memorisation
topic::regex::model::incremental          # build complex patterns incrementally — test each piece before combining
```

---

## Literal Characters and Escaping

```
topic::regex::literal::plain              # most characters match themselves: cat matches "cat" anywhere in the string
topic::regex::literal::metacharacters     # special chars that must be escaped: . * + ? ^ $ { } [ ] ( ) | \
topic::regex::literal::escape             # \ before a metacharacter makes it literal: \. matches a dot, \* matches an asterisk
topic::regex::literal::escape-in-class    # inside [...] most metacharacters lose special meaning — only ] \ ^ - are special
topic::regex::literal::double-escape      # in programming languages string literals: "\\d" sends \d to the regex engine
```

---

## The Dot

```
topic::regex::dot::matches-any            # . matches any single character except newline (in most flavours by default)
topic::regex::dot::not-newline            # . does NOT match \n by default — common source of bugs in multiline input
topic::regex::dot::dotall-flag            # DOTALL / s flag makes . match newline too: useful for matching across lines
topic::regex::dot::overused               # . is overused — [a-z] or \w is almost always more precise and correct
```

---

## Character Classes

```
topic::regex::class::syntax               # [...] matches any one character listed inside: [aeiou] matches any vowel
topic::regex::class::range                # [a-z] matches any lowercase letter; [0-9] any digit; [A-Za-z0-9] alphanumeric
topic::regex::class::negation             # [^...] matches any character NOT in the class: [^aeiou] matches a consonant
topic::regex::class::special-inside       # inside a class: - is literal if first or last; ^ is literal if not first; ] must be escaped
topic::regex::class::union                # [a-z0-9] is a union: matches anything in a-z OR 0-9 — no special operator needed
topic::regex::class::posix                # POSIX classes inside []: [:alpha:] [:digit:] [:alnum:] [:space:] [:upper:] [:lower:]
topic::regex::class::posix-usage          # POSIX usage requires double brackets: [[:alpha:]] — the outer [] is the class
```

---

## Shorthand Character Classes

```
topic::regex::shorthand::digit            # \d matches [0-9]; \D matches [^0-9] — any non-digit
topic::regex::shorthand::word             # \w matches [a-zA-Z0-9_]; \W matches [^\w] — word vs non-word character
topic::regex::shorthand::space            # \s matches [ \t\r\n\f\v]; \S matches [^\s] — whitespace vs non-whitespace
topic::regex::shorthand::flavour-note     # \d \w \s are PCRE/ERE extensions — not available in POSIX BRE/ERE natively
topic::regex::shorthand::negation-case    # uppercase is always the negation of the lowercase: \D = [^\d], \W = [^\w]
```

---

## Anchors

```
topic::regex::anchor::start               # ^ asserts position at the start of the string (or line in multiline mode)
topic::regex::anchor::end                 # $ asserts position at the end of the string (or before final \n in multiline)
topic::regex::anchor::word-boundary       # \b asserts position between a word character and a non-word character
topic::regex::anchor::word-boundary-not   # \B asserts position where \b does NOT match — inside a word
topic::regex::anchor::zero-width          # anchors match positions, not characters — they consume no input
topic::regex::anchor::multiline-flag      # with m flag: ^ and $ match start/end of each line, not just the whole string
topic::regex::anchor::full-line-match     # ^pattern$ matches the whole line — useful for validating exact format
```

---

## Quantifiers

```
topic::regex::quantifier::star            # * zero or more of the preceding element — matches even if none present
topic::regex::quantifier::plus            # + one or more of the preceding element — requires at least one
topic::regex::quantifier::question        # ? zero or one — makes the preceding element optional
topic::regex::quantifier::exact           # {n} exactly n repetitions: \d{4} matches exactly four digits
topic::regex::quantifier::min             # {n,} at least n repetitions: \d{2,} matches two or more digits
topic::regex::quantifier::range           # {n,m} between n and m repetitions (inclusive): \d{2,4} matches 2, 3, or 4 digits
topic::regex::quantifier::apply-to        # quantifiers apply to the single preceding element: ab+ means a then one-or-more b
topic::regex::quantifier::group-apply     # to quantify multiple chars, group them: (ab)+ means one or more "ab"
topic::regex::quantifier::bre-escaping    # in BRE: + ? {n} must be written \+ \? \{n\} — unescaped are literals
```

---

## Greedy vs Lazy

```
topic::regex::greedy::default             # all standard quantifiers (* + ? {n,m}) are greedy — consume as much as possible
topic::regex::greedy::example             # <.+> on "<a><b>" matches "<a><b>" not "<a>" — greedy takes the longest span
topic::regex::greedy::lazy-syntax         # add ? after quantifier to make it lazy: *? +? ?? {n,m}? — match as little as possible
topic::regex::greedy::lazy-example        # <.+?> on "<a><b>" matches "<a>" — stops at the first > it finds
topic::regex::greedy::vs-precise          # lazy is not always right — a precise character class beats lazy in correctness
```

---

## Grouping and Capturing

```
topic::regex::group::syntax               # (...) groups a sub-expression: (ab)+ repeats the whole "ab" unit
topic::regex::group::capturing            # (...) also captures the matched text — stored as group 1, 2, 3...
topic::regex::group::non-capturing        # (?:...) groups without capturing — use when you don't need the match stored
topic::regex::group::numbered             # groups are numbered left to right by opening parenthesis: (a)(b(c)) → 1=a, 2=bc, 3=c
topic::regex::group::nested               # nested groups are allowed — outer group number is always lower than inner
topic::regex::group::named                # (?P<name>...) or (?<name>...) — named capture group; referenced by name not number
topic::regex::group::prefer-non-capturing # prefer (?:...) unless you need the captured text — cleaner and slightly faster
```

---

## Alternation

```
topic::regex::alt::syntax                 # | means OR: cat|dog matches "cat" or "dog"
topic::regex::alt::scope                  # | has the lowest precedence — cat|dog food means "cat" or "dog food", not "cat or dog" then " food"
topic::regex::alt::group-scope            # use grouping to limit scope: (cat|dog) food — now alternation is scoped inside the group
topic::regex::alt::order                  # in most engines the first alternative that matches wins — order matters for ambiguous patterns
topic::regex::alt::bre-escape             # in BRE alternation requires escaping: cat\|dog — unescaped | is literal
```

---

## Backreferences

```
topic::regex::backref::syntax             # \1 refers to the text captured by group 1 — matches the same text, not the same pattern
topic::regex::backref::use-case           # find repeated words: \b(\w+)\s+\1\b matches "the the" or "is is"
topic::regex::backref::numbered           # \1 through \9 (and beyond in most engines) — numbered by opening paren order
topic::regex::backref::named              # \k<name> (PCRE) or \k'name' — backreference to a named group
topic::regex::backref::in-replace         # in replacement strings: $1 or \1 (tool-dependent) inserts the captured group text
topic::regex::backref::not-in-class       # backreferences do not work inside character classes [...]
```

---

## Flags and Modifiers

```
topic::regex::flag::case-insensitive      # i flag — makes the match case-insensitive: /cat/i matches "CAT", "Cat", "cat"
topic::regex::flag::multiline             # m flag — ^ and $ match start/end of each line, not just the whole string
topic::regex::flag::dotall                # s flag (DOTALL) — . matches newline too; useful for matching across lines
topic::regex::flag::global                # g flag (JS, sed, etc.) — find all matches, not just the first
topic::regex::flag::extended              # x flag — allows whitespace and comments in pattern for readability
topic::regex::flag::tool-syntax           # flags are applied differently: /pat/gi in JS, (?i) inline, grep -i, re.IGNORECASE in Python
```

---

## Search and Replace

```
topic::regex::replace::concept            # replace uses the regex to find, then a replacement string to substitute
topic::regex::replace::group-insert       # insert captured group in replacement: s/(\w+)/[$1]/ wraps each word in brackets
topic::regex::replace::full-match         # $0 or \0 or & (tool-dependent) inserts the entire matched text
topic::regex::replace::literal-dollar     # to insert a literal $ in replacement, escape it: \$ or $$ depending on the tool
topic::regex::replace::global             # by default many tools replace only the first match — add g flag or /g for all
topic::regex::replace::delete             # replace with empty string to delete: s/pattern// removes all matches
topic::regex::replace::case-modify        # some tools (vim, sed with GNU extension) support \u \l \U \L to change case in replacement
topic::regex::replace::tools-differ       # replacement syntax varies: sed s///, Python re.sub(), JS .replace(), vim :s///
```

---

## Flavour Differences

A card set for the most practically important cross-flavour differences.
The goal is not to memorise all flavours but to know where to look when
something works in one tool but not another.

```
topic::regex::flavour::bre-ere            # BRE (grep default): + ? | ( ) { } need backslash; ERE (-E): they do not
topic::regex::flavour::pcre               # PCRE: adds \d \w \s lookahead lookbehind non-greedy named groups
topic::regex::flavour::posix-portable     # for maximum portability use POSIX BRE/ERE with [:alpha:] etc. — no \d \w \s
topic::regex::flavour::js                 # JS RegExp: /pattern/flags literal; no \A \Z; supports lookahead, named groups
topic::regex::flavour::python             # Python re: raw strings r'\d+'; re.search vs re.match vs re.fullmatch distinction
topic::regex::flavour::java               # Java Pattern: double-escape in strings "\\d+"; verbose but powerful
topic::regex::flavour::check-the-docs     # when a pattern behaves unexpectedly, the first step is to confirm the flavour in use
```

---

## Reading and Debugging Regex

```
topic::regex::debug::read-left-right      # parse a regex left to right, naming each element: anchor, class, quantifier...
topic::regex::debug::chunk-it             # break a long regex into labelled chunks before trying to understand it whole
topic::regex::debug::test-tool            # always test in a live tool: regex101.com, regexr.com, or your language's REPL
topic::regex::debug::minimal-example      # reproduce the problem with the shortest possible input and pattern
topic::regex::debug::anchors-first        # unexpected extra matches often mean missing ^ or $ — add anchors and retest
topic::regex::debug::greedy-suspect       # if match is too long, a greedy .* or .+ is the usual suspect
topic::regex::debug::escape-check         # if a special char is not matching literally, check it is properly escaped
topic::regex::debug::group-mismatch       # unbalanced parentheses are a top cause of errors — count opening vs closing
```

---

## Advanced — Stub

> Expand these sections when deeper regex knowledge becomes a study goal.
> For the current scope (construction fundamentals + basic search/replace)
> these are reference stubs only.

```
topic::regex::adv::lookahead              # (?=...) positive lookahead; (?!...) negative — assert without consuming
topic::regex::adv::lookbehind             # (?<=...) positive lookbehind; (?<!...) negative — assert behind current position
topic::regex::adv::atomic-group           # (?>...) atomic group — no backtracking inside; prevents runaway backtracking
topic::regex::adv::possessive             # *+ ++ ?+ possessive quantifiers — like greedy but never give back
topic::regex::adv::conditional            # (?(condition)yes|no) — conditional regex (PCRE only)
topic::regex::adv::unicode                # \p{L} \p{N} Unicode category classes; \X grapheme cluster
topic::regex::adv::catastrophic           # catastrophic backtracking: (a+)+ on "aaab" — causes exponential time
```

---

## Bloom's Guidance

### Bloom's — the most common gap for regex

Regex decks over-produce `bloom::remember` (what `\d`, `\w`, `\s` match) and under-produce the levels that make a
pattern usable. The mental model needs `bloom::understand` (greedy-first matching and backtracking) and `bloom::analyze`
(explaining why a regex matches more than expected or runs slowly). Quantifiers and grouping need `bloom::apply`
(`{n,m}`, capturing vs non-capturing groups, `$1` in a replacement), and replace operations need `bloom::evaluate`
(choosing the right tool and flag).

| Level               | Example card type                                                                                                                      |
|---------------------|----------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What does `\w` match?                                                                                                                  |
| `bloom::understand` | Why does `<.+>` match `<a><b>` as a whole rather than just `<a>`?                                                                      |
| `bloom::apply`      | Write a regex that matches a date in `YYYY-MM-DD` format where month is 01–12 and day is 01–31                                         |
| `bloom::analyze`    | A pattern `.*foo` is very slow on a long string with no "foo". Explain why and propose a fix.                                          |
| `bloom::evaluate`   | You need to replace the first word of every line with that word in uppercase. Compare using a capturing group vs a lookahead approach. |
