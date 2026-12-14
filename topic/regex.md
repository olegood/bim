# Regular Expressions Tag Taxonomy

Tag taxonomy for regular expressions, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::regex` — all regular expression knowledge lives under this
single root. Search with `tag:topic::regex*` to find every card.

**Scope:** The regular expression language, for writing and reading patterns fluently in daily work, above all on the
command line: the mental model and matching semantics (leftmost-longest POSIX engines, leftmost-first Perl-style
engines, linear-time automaton engines), literals and escaping, classes, anchors, quantifiers, groups, alternation,
backreferences, flags, search and replace, lookaround, and the flavor differences between POSIX BRE and ERE, the GNU
extensions, PCRE2, the RE2 family, and the language engines. The command-line layer that every tool shares lives here
too (`cli::*`): shell quoting, which flavor each tool speaks, line-at-a-time matching, extracting a group, the Perl
one-liner as the PCRE fallback, and GNU against BSD/macOS. So do the method of building a pattern (`build::*`), the
everyday building blocks (`pattern::*`), and reading and debugging (`debug::*`). One tool's flags, commands, and
dialect notes stay in that tool's subtree in `linux.md`.

**Version:** POSIX.1-2024 (Issue 8) BRE and ERE; GNU grep 3.12, GNU sed 4.10, PCRE2 10.43+ (`{,n}`, bounded
variable-length lookbehind), ripgrep 16.0 (Rust `regex` crate), macOS grep 2.6.0-FreeBSD, ECMAScript 2025, Python 3.14.
Checked on 2026-12-14 against the GNU grep 3.12 manual and NEWS, the PCRE2 ChangeLog, the ripgrep CHANGELOG, the GNU
findutils manual, MDN, the Python 3.14 What's New, and macOS `re_format(7)`, with macOS grep and sed and ripgrep 15.2
run locally.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. Every area is one level deep:
`topic::regex::<area>::<leaf>`.

**Related files:**

- `linux.md` — `topic::linux::grep::*`, `sed::*`, `awk::*`, `ripgrep::*`, and `vim::search::*` own each tool's flags,
  commands, and dialect notes (grep's `bre::*`, `ere::*`, `pcre::*`, sed's `regex::*`, awk's `~` and `gsub()`); this
  file keeps the language and the layer the tools share under `cli::*`
- `linux.md` — `topic::linux::grep::pattern::*` owns the grep recipes (IPv4, email, blank lines, TODO comments), and
  `topic::linux::script::test::regex-match` owns bash `[[ =~ ]]` with `BASH_REMATCH`; this file keeps the building
  blocks under `pattern::*`
- `python.md` — `topic::python::stdlib::re` owns the `re` module's API (`search`, `fullmatch`, `sub`, flag constants);
  this file keeps the pattern syntax
- `java.md` — `topic::java::stdlib::regex` owns `Pattern` and `Matcher`; this file keeps the pattern syntax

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
- [Flavor Differences](#flavor-differences)
- [Regex on the Command Line](#regex-on-the-command-line)
- [Constructing a Regex](#constructing-a-regex)
- [Common Patterns](#common-patterns)
- [Reading and Debugging Regex](#reading-and-debugging-regex)
- [Lookaround and Advanced Constructs](#lookaround-and-advanced-constructs)
- [Bloom's Guidance](#blooms-guidance)

---

## Mental Model

The most important section. A correct mental model prevents the most common
mistakes and makes every other tag easier to learn.

```
topic::regex::model::what-it-is           # a pattern that describes a set of strings — not a program, not a grammar
topic::regex::model::left-to-right        # engine reads the pattern left to right, tries to match against input
topic::regex::model::first-match          # the match that starts earliest (leftmost) wins over a longer one further right — in every engine
topic::regex::model::leftmost-longest     # at the same start POSIX engines (grep, sed, awk) take the LONGEST match, Perl-style ones (PCRE, Python, JS, rg) the first alternative that works: echo abcd | grep -oE 'ab|abcd' → abcd, rg -o → ab
topic::regex::model::greedy-default       # quantifiers are greedy by default — they consume as much as possible
topic::regex::model::backtracking         # when a greedy match fails, engine backtracks and retries with less — can be slow
topic::regex::model::engine-types         # backtracking engines (PCRE, Perl, Python, Java, JS) offer backreferences and lookaround but can blow up; automaton engines (GNU grep's DFA, RE2, Go, Rust in rg) run in linear time without them
topic::regex::model::search-vs-match      # most tools search: the pattern may match anywhere (grep 'cat' hits "concat"); some match the whole subject: find -regex, Java matches(), Python fullmatch()
topic::regex::model::vs-glob              # globs (shell, find -name, case, .gitignore) are not regex: * any string vs zero-or-more of the previous, ? one char vs optional; *.log ≈ ^.*\.log$
topic::regex::model::limits               # regular languages: no balanced brackets, nesting, or counting — parse JSON with jq, HTML/XML with a parser, quoted CSV with a CSV tool
topic::regex::model::read-before-write    # read an existing regex before writing a new one — understanding beats memorization
topic::regex::model::incremental          # build complex patterns incrementally — test each piece before combining
```

---

## Literal Characters and Escaping

```
topic::regex::literal::plain              # most characters match themselves: cat matches "cat" anywhere in the string
topic::regex::literal::metacharacters     # special chars that must be escaped: . * + ? ^ $ { } [ ] ( ) | \
topic::regex::literal::escape             # \ before a metacharacter makes it literal: \. matches a dot, \* matches an asterisk
topic::regex::literal::escape-in-class    # inside [...] . * + ? ( ) | $ are literal and only ] ^ - stay special — \ escapes only outside POSIX: grep '[\t]' matches a backslash or a t
topic::regex::literal::double-escape      # in programming languages string literals: "\\d" sends \d to the regex engine
topic::regex::literal::stray-backslash    # \ before an ordinary letter is undefined in POSIX: GNU grep 3.8+ warns "stray \ before d" and matches a plain d — escape only metacharacters
topic::regex::literal::control-chars      # \t \n \xHH work in PCRE (grep -P), Perl, rg, awk, Python, JS, GNU sed — not in GNU grep -G/-E: use grep -P '\t', $'\t', or [[:blank:]]
topic::regex::literal::quote-span         # quote a whole literal: \Q…\E (PCRE, Perl, Java), re.escape(), Pattern.quote(); on the command line grep -F / rg -F
```

---

## The Dot

```
topic::regex::dot::matches-any            # . matches any single character except newline (in most flavors by default)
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
topic::regex::class::special-inside       # - is literal first or last, ^ literal unless first, ] literal first ([]a]); PCRE/JS/Python also take \] — POSIX has no escapes inside []
topic::regex::class::union                # [a-z0-9] is a union: matches anything in a-z OR 0-9 — no special operator needed
topic::regex::class::posix                # POSIX classes inside []: [:alpha:] [:digit:] [:alnum:] [:upper:] [:lower:] [:space:] [:blank:] [:punct:] [:xdigit:]
topic::regex::class::posix-usage          # POSIX usage requires double brackets: [[:alpha:]] — the outer [] is the class
topic::regex::class::locale               # classes and ranges follow the locale: in UTF-8 . and [[:alpha:]] match a multibyte é; LC_ALL=C makes matching bytewise (and grep faster)
```

---

## Shorthand Character Classes

```
topic::regex::shorthand::digit            # \d matches [0-9]; \D matches [^0-9] — any non-digit
topic::regex::shorthand::word             # \w matches [a-zA-Z0-9_]; \W matches [^\w] — word vs non-word character
topic::regex::shorthand::space            # \s matches [ \t\r\n\f\v]; \S matches [^\s] — whitespace vs non-whitespace
topic::regex::shorthand::flavour-note     # \d is PCRE-style only: GNU grep and sed know \w \W \s \S but not \d — grep -E '\d' warns and matches d; use [0-9] or [[:digit:]]
topic::regex::shorthand::negation-case    # uppercase is always the negation of the lowercase: \D = [^\d], \W = [^\w]
```

---

## Anchors

```
topic::regex::anchor::start               # ^ asserts position at the start of the string (or line in multiline mode)
topic::regex::anchor::end                 # $ asserts position at the end of the string (or before final \n in multiline)
topic::regex::anchor::word-boundary       # \b asserts position between a word character and a non-word character
topic::regex::anchor::word-boundary-not   # \B asserts position where \b does NOT match — inside a word
topic::regex::anchor::word-start-end      # \< word start and \> word end: GNU grep and sed, vim, macOS grep; [[:<:]] [[:>:]] on BSD/macOS; PCRE has only \b
topic::regex::anchor::string-anchors      # \A string start and \z string end, unaffected by the m flag: PCRE, Perl, Java, rg; Python \Z (3.14+ also \z); JS has neither
topic::regex::anchor::zero-width          # anchors match positions, not characters — they consume no input
topic::regex::anchor::multiline-flag      # with m flag: ^ and $ match start/end of each line, not just the whole string
topic::regex::anchor::full-line-match     # ^pattern$ matches the whole line — useful for validating exact format
topic::regex::anchor::crlf                # CRLF files: $ sits after the \r, so grep 'end$' misses — match end[[:space:]]*$ or strip the \r (dos2unix, tr -d '\r'); GNU grep has no \r escape
```

---

## Quantifiers

```
topic::regex::quantifier::star            # * zero or more of the preceding element — matches even if none present
topic::regex::quantifier::plus            # + one or more of the preceding element — requires at least one
topic::regex::quantifier::question        # ? zero or one — makes the preceding element optional
topic::regex::quantifier::exact           # {n} exactly n repetitions: \d{4} matches exactly four digits
topic::regex::quantifier::min             # {n,} at least n repetitions: \d{2,} matches two or more digits
topic::regex::quantifier::max             # {,n} at most n: GNU grep, Python, Perl 5.34+, PCRE2 10.43+; rg, JS, and macOS grep reject it or read it literally — portable form {0,n}
topic::regex::quantifier::range           # {n,m} between n and m repetitions (inclusive): \d{2,4} matches 2, 3, or 4 digits
topic::regex::quantifier::apply-to        # quantifiers apply to the single preceding element: ab+ means a then one-or-more b
topic::regex::quantifier::group-apply     # to quantify multiple chars, group them: (ab)+ means one or more "ab"
topic::regex::quantifier::bre-escaping    # in BRE: + ? {n} must be written \+ \? \{n\} — unescaped are literals
topic::regex::quantifier::empty-match     # a pattern that can match empty (x*, a?, (foo|)) matches every line: grep 'x*' prints all; s/x*/-/g puts - between every character
```

---

## Greedy vs Lazy

```
topic::regex::greedy::default             # all standard quantifiers (* + ? {n,m}) are greedy — consume as much as possible
topic::regex::greedy::example             # <.+> on "<a><b>" matches "<a><b>" not "<a>" — greedy takes the longest span
topic::regex::greedy::lazy-syntax         # add ? after quantifier to make it lazy: *? +? ?? {n,m}? — match as little as possible
topic::regex::greedy::lazy-example        # <.+?> on "<a><b>" matches "<a>" — stops at the first > it finds
topic::regex::greedy::vs-precise          # lazy is not always right — a precise character class beats lazy in correctness
topic::regex::greedy::posix-no-lazy       # GNU grep -E, sed, and awk have no lazy *?: use a negated class [^x]* or grep -P / perl / rg (POSIX 2024 made it optional; macOS grep -E has it, macOS sed rejects it)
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
topic::regex::group::repeated-capture     # a quantified group keeps only its last pass: (\d)+ on "123" captures 3 — put the quantifier inside: (\d+)
```

---

## Alternation

```
topic::regex::alt::syntax                 # | means OR: cat|dog matches "cat" or "dog"
topic::regex::alt::scope                  # | has the lowest precedence — cat|dog food means "cat" or "dog food", not "cat or dog" then " food"
topic::regex::alt::group-scope            # use grouping to limit scope: (cat|dog) food — now alternation is scoped inside the group
topic::regex::alt::anchor-scope           # ^a|b$ means (^a)|(b$): each anchor binds to one alternative — write ^(a|b)$ to anchor them all
topic::regex::alt::order                  # Perl-style engines (PCRE, Python, JS, rg) take the first alternative that matches, POSIX tools the longest — order matters in the former
topic::regex::alt::vs-class               # single characters belong in a class: [abc], not (a|b|c) — no group, no backtracking between branches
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
topic::regex::flag::inline                # flags inside the pattern where a tool has no flag syntax: (?i) at the start (PCRE, rg, Python, Go, Java) or scoped (?i:…); JS has only the scoped form (ES2025)
```

---

## Search and Replace

```
topic::regex::replace::concept            # replace uses the regex to find, then a replacement string to substitute
topic::regex::replace::group-insert       # insert captured group in replacement: s/(\w+)/[$1]/ wraps each word in brackets
topic::regex::replace::named-group        # named groups in the replacement: \g<name> (Python), ${name} (PCRE2, Java, rg -r), $<name> (JS), $+{name} (Perl)
topic::regex::replace::full-match         # $0 or \0 or & (tool-dependent) inserts the entire matched text
topic::regex::replace::literal-dollar     # to insert a literal $ in replacement, escape it: \$ or $$ depending on the tool
topic::regex::replace::global             # by default many tools replace only the first match — add g flag or /g for all
topic::regex::replace::delete             # replace with empty string to delete: s/pattern// removes all matches
topic::regex::replace::insert-at-anchor   # insert without deleting by matching a position: s/^/# / comments every line, s/$/;/ appends; lookaround places text mid-line
topic::regex::replace::case-modify        # some tools (vim, sed with GNU extension) support \u \l \U \L to change case in replacement
topic::regex::replace::tools-differ       # replacement syntax varies: sed s///, Python re.sub(), JS .replace(), vim :s///
```

---

## Flavor Differences

A card set for the most practically important cross-flavor differences.
The goal is not to memorize all flavors but to know where to look when
something works in one tool but not another.

```
topic::regex::flavour::bre-ere            # BRE (grep default): + ? | ( ) { } need backslash; ERE (-E): they do not
topic::regex::flavour::pcre               # PCRE: adds \d \w \s lookahead lookbehind non-greedy named groups
topic::regex::flavour::re2-family         # RE2 family — Go regexp, Rust regex (rg, fd), RE2: Perl-like syntax, linear time, no backreferences or lookaround; rg -P switches to PCRE2
topic::regex::flavour::posix-portable     # for maximum portability use POSIX BRE/ERE with [:alpha:] etc. — no \d \w \s
topic::regex::flavour::js                 # JS RegExp: /pattern/flags literal; no \A \Z; supports lookahead, named groups
topic::regex::flavour::python             # Python re: raw strings r'\d+'; re.search vs re.match vs re.fullmatch distinction
topic::regex::flavour::java               # Java Pattern: double-escape in strings "\\d+"; verbose but powerful
topic::regex::flavour::check-the-docs     # when a pattern behaves unexpectedly, the first step is to confirm the flavor in use
```

---

## Regex on the Command Line

What every tool shares once a pattern passes through the shell. Each tool's own flags stay in its `linux.md` subtree.

```
topic::regex::cli::shell-quoting          # single-quote every pattern: unquoted * ? [ are globbed, and $ ` \ ! still expand inside double quotes; a ' inside: 'it'\''s'
topic::regex::cli::tool-flavors           # default flavor per tool: grep and sed BRE (-E ERE), awk ERE, grep -P PCRE2, rg Rust regex (-P PCRE2), GNU find -regex Emacs (-regextype), bash [[ =~ ]] ERE, jq Oniguruma
topic::regex::cli::line-oriented          # tools match one line at a time without its \n, so no pattern spans lines; across lines takes grep -z, sed N, rg -U, perl -0777
topic::regex::cli::leading-dash           # a pattern that starts with - is read as an option: grep -e '-v' or grep -- '-v' (rg alike)
topic::regex::cli::variable-splice        # a shell variable spliced into a pattern brings its . * [ as metacharacters: use grep -F / rg -F, awk index(), or escape it first
topic::regex::cli::extract-group          # print only a captured part: grep -oP 'id=\K\d+', rg -o 'id=(\d+)' -r '$1', sed -n 's/.*id=\([0-9]*\).*/\1/p', perl -lne 'print $1 if /id=(\d+)/'
topic::regex::cli::perl-one-liner         # perl -ne 'print if /re/', perl -pe 's/re/x/g', -i to edit in place — full Perl regex (lazy, lookaround, \K) where grep and sed fall short
topic::regex::cli::gnu-vs-bsd             # macOS ships BSD grep (no -P, but \d \s \b and lazy *? in its enhanced mode) and BSD sed (none of those); brew install grep gnu-sed gives ggrep, gsed
```

---

## Constructing a Regex

The method; `model::incremental` and `model::read-before-write` hold the habits behind it.

```
topic::regex::build::samples-first        # collect lines that must match and near misses that must not before writing; rerun both sets after every change
topic::regex::build::compose              # build long patterns from named parts: shell variables (d='[0-9]'; re="^$d{4}-$d{2}"), (?x) with comments, named groups
topic::regex::build::good-enough          # only as strict as the input demands: grepping your own logs is not validating user input; where it matters, parse (date -d, a JSON parser)
```

---

## Common Patterns

Building blocks to write from memory and to recognize when reading someone else's regex. The grep recipes (IPv4,
email, blank lines) are `topic::linux::grep::pattern::*`.

```
topic::regex::pattern::delimited          # up to a closing delimiter with a negated class: "[^"]*", '[^']*', \[[^]]*\], <[^>]*> — no lazy quantifier needed
topic::regex::pattern::escaped-string     # a quoted string with escapes: "([^"\\]|\\.)*" — a backslash and the character after it are consumed as one unit
topic::regex::pattern::number             # integer -?[0-9]+, decimal -?[0-9]+(\.[0-9]+)?, exponent [eE][-+]?[0-9]+, hex 0x[0-9a-fA-F]+, grouped [0-9]{1,3}(,[0-9]{3})*
topic::regex::pattern::numeric-range      # regex compares characters, not values: 0–255 is 25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9]?[0-9], month 0[1-9]|1[0-2] — or match digits and compare in awk
topic::regex::pattern::date-time          # ISO date [0-9]{4}-[0-9]{2}-[0-9]{2}, time [0-9]{2}:[0-9]{2}(:[0-9]{2})?, ISO 8601 T separator with Z or ±hh:mm offset
topic::regex::pattern::key-value          # the value after a key: key=([^[:space:]&]*), "key": *"([^"]*)" — anchor on the key, capture up to the delimiter
topic::regex::pattern::whitespace         # trailing [[:space:]]+$, leading ^[[:space:]]+, runs [[:space:]]{2,}; whitespace-only lines ^[[:space:]]*$ (^$ misses lines with spaces)
topic::regex::pattern::identifiers        # hash \b[0-9a-f]{7,40}\b (git SHA), UUID [0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}, semver [0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.-]+)?
topic::regex::pattern::url-path           # URL https?://[^[:space:]"'<>]+, file extension \.(jpe?g|png)$, path segments (/[^/]+)+
topic::regex::pattern::all-of             # lines with a AND b in any order: a.*b|b.*a (ERE), ^(?=.*a)(?=.*b) (PCRE), or grep a | grep b
topic::regex::pattern::none-of            # lines without foo: grep -v foo; in one pattern only with lookahead, ^(?!.*foo).*$ — POSIX ERE has no practical form
```

---

## Reading and Debugging Regex

```
topic::regex::debug::read-left-right      # parse a regex left to right, naming each element: anchor, class, quantifier...
topic::regex::debug::chunk-it             # break a long regex into labeled chunks before trying to understand it whole
topic::regex::debug::test-tool            # test in a live tool with the right flavor selected: regex101.com (explanation pane), regexr.com, or the language REPL
topic::regex::debug::show-match           # see exactly what matched: grep --color=always or -o, rg -o, sed 's/re/[&]/g' brackets every match
topic::regex::debug::review-hits          # review a pattern's hits across a real file: grep -oE 're' file | sort | uniq -c | sort -rn — false positives stand out
topic::regex::debug::minimal-example      # reproduce the problem with the shortest possible input and pattern
topic::regex::debug::anchors-first        # unexpected extra matches often mean missing ^ or $ — add anchors and retest
topic::regex::debug::greedy-suspect       # if match is too long, a greedy .* or .+ is the usual suspect
topic::regex::debug::escape-check         # if a special char is not matching literally, check it is properly escaped
topic::regex::debug::invisible-chars      # a line that should match but doesn't: look for \r, tabs, non-breaking spaces, trailing blanks — cat -A (GNU) or cat -vet, od -c
topic::regex::debug::group-mismatch       # unbalanced parentheses are a top cause of errors — count opening vs closing
```

---

## Lookaround and Advanced Constructs

Lookaround, `\K`, atomic groups, and possessive quantifiers need a backtracking engine: `grep -P`, `perl`, `rg -P`,
Python, JS, Java. `grep -E`, `sed`, `awk`, and `rg` without `-P` have none of them.

```
topic::regex::adv::lookahead              # (?=...) positive lookahead; (?!...) negative — assert without consuming
topic::regex::adv::lookbehind             # (?<=...) positive lookbehind; (?<!...) negative — assert behind current position
topic::regex::adv::lookbehind-limits      # lookbehind width: Python re fixed only; Java, Perl, PCRE2 10.43+ bounded (255 by default) — grep -P '(?<=a+)' fails; JS and .NET allow any
topic::regex::adv::keep                   # \K drops everything matched so far from the result: grep -oP 'user=\K\w+' prints only the value — PCRE, Perl, rg -P; not Python re, JS, Java
topic::regex::adv::atomic-group           # (?>...) atomic group — no backtracking inside; prevents runaway backtracking
topic::regex::adv::possessive             # *+ ++ ?+ possessive quantifiers — like greedy but never give back
topic::regex::adv::conditional            # (?(1)yes|no) — conditional on whether a group matched: PCRE, Perl, Python; not JS or rg
topic::regex::adv::unicode                # \p{L} \p{N} Unicode category classes; \X grapheme cluster
topic::regex::adv::catastrophic           # catastrophic backtracking: (a+)+ on "aaab" — causes exponential time
```

---

## Bloom's Guidance

### Bloom's — the most common gap for regex

Regex decks over-produce `bloom::remember` (what `\d`, `\w`, `\s` match) and under-produce the levels that make a
pattern usable. The mental model needs `bloom::understand` (greedy-first matching, backtracking, leftmost-longest
against leftmost-first). The command line needs `bloom::analyze`: why `grep -E '\d+'` prints nothing, why `grep 'end$'`
misses lines of a CRLF file, why a pattern matches more lines than expected or runs slowly. Construction needs
`bloom::apply` from a sample line (a negated class instead of `.*?`, a group printed with `grep -oP` and `\K` or
`sed -n 's/…/\1/p'`), and reading needs cards that show an unfamiliar regex and ask what it matches. Choosing the tool
or engine for a job (`grep -F`, `-E`, `-P`, or `perl`; a regex or a parser) is `bloom::evaluate`.

| Level               | Example card type                                                                                                                      |
|---------------------|----------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What does `\w` match?                                                                                                                  |
| `bloom::understand` | Why does `<.+>` match `<a><b>` as a whole rather than just `<a>`?                                                                      |
| `bloom::apply`      | Write one command that prints only the numbers after `id=` in `app.log`, one per line.                                                 |
| `bloom::analyze`    | `grep -E 'id=\d+' app.log` prints nothing although the file has `id=42` lines. Why, and what are two fixes?                            |
| `bloom::evaluate`   | You need to replace the first word of every line with that word in uppercase. Compare using a capturing group vs a lookahead approach. |
