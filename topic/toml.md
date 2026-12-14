# TOML Tag Taxonomy

Tag taxonomy for TOML (Tom's Obvious Minimal Language) as it is used in the Python ecosystem, following the
`topic::domain::subdomain` convention from
`ANKI_SYSTEM.md`.

**Root:** `topic::toml` — all TOML knowledge lives under this single root. Search with `tag:topic::toml*` to find
every card in the ecosystem.

**Scope:** Covers the TOML v1.0.0 specification as a working Python engineer meets it: key/value pairs and dotted
keys, the four string forms, integers and floats, first-class date-time types, arrays, table headers, inline tables,
and arrays of tables. On top of the format sits the Python layer — `tomllib` (stdlib 3.11+, read-only), the `tomli`
backport, `tomli-w` for writing, `tomlkit` for style-preserving round trips, and the exact type mapping TOML values
get on the Python side. The third layer is the file every Python project now has: `pyproject.toml` — `[build-system]`,
`[project]`, `[dependency-groups]`, and the `[tool.*]` sections for Ruff, mypy, pytest, coverage, setuptools, and uv.
Format comparison, gotchas, and tooling round it out. TOML in non-Python ecosystems (Cargo, Hugo, Netlify) is
mentioned only as contrast. Most `pyproject.toml` breakage is TOML breakage (an inline table that cannot be extended,
a header the tool ignores, a mangled Windows path), so knowing the format's rules turns "the config is not being
picked up" into a short diagnosis.

**Version:** Tags target **TOML v1.1.0** (released 2025-12-18), checked 2026-12-14 against the TOML changelog and the
`tomllib` docs. v1.1 is backward-compatible with **v1.0.0** (January 2021): it adds multi-line inline tables with
trailing commas, the `\e` and `\xHH` escapes, and optional seconds. Most parsers still speak 1.0, so 1.1-only syntax
is labeled on its cards. Where v0.5.0 behavior differs (homogeneous-only arrays being the big one) it is called out,
because older parsers and old answers still describe it. The Python layer targets **`tomllib`**: TOML 1.0 in CPython
3.11–3.14 and 1.1 from 3.15; `tomli` is the backport for 3.10 and below, and `tomli>=2.4` the TOML 1.1 path on
3.11–3.14.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. `topic::toml::python::*` and
`topic::toml::pyproject::*` each earn their own subtree; individual `[tool.*]` sections stay at
`topic::toml::toolcfg::*` rather than growing a fourth level.

**Related files:**

- `python.md` — `topic::python::io::toml`, `topic::python::tooling::packaging`, `topic::python::dist::*` the language and packaging layer
- `uv.md` — `topic::uv::pyproject::*` and `topic::uv::config::uv-toml` own uv's behavior (`[tool.uv]`, default
  groups, virtual projects); this file owns the standard `pyproject.toml` schema (`[project]`, extras,
  `[dependency-groups]`, `[build-system]`, `[project.scripts]`)
- `linux.md` — `topic::linux::yq::format::toml-in` yq's experimental TOML input/output

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Keys and Key/Value Pairs](#keys-and-keyvalue-pairs)
- [Strings](#strings)
- [Numbers and Booleans](#numbers-and-booleans)
- [Date and Time Types](#date-and-time-types)
- [Arrays](#arrays)
- [Tables](#tables)
- [Inline Tables](#inline-tables)
- [Arrays of Tables](#arrays-of-tables)
- [Python — Reading TOML](#python--reading-toml)
- [Python — Writing and Editing TOML](#python--writing-and-editing-toml)
- [Python Type Mapping](#python-type-mapping)
- [pyproject.toml — Project Metadata](#pyprojecttoml--project-metadata)
- [pyproject.toml — Build System](#pyprojecttoml--build-system)
- [Tool Configuration](#tool-configuration)
- [TOML vs YAML, JSON, and INI](#toml-vs-yaml-json-and-ini)
- [Gotchas and Common Pitfalls](#gotchas-and-common-pitfalls)
- [Tooling](#tooling)
- [Real-World Patterns](#real-world-patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

```
topic::toml::concepts::what-is            # TOML: minimal configuration file format designed to map unambiguously to a hash table; created by Tom Preston-Werner
topic::toml::concepts::design-goals       # design goals: obvious to read, unambiguous types, easy to parse; a config format, NOT a data-interchange format
topic::toml::concepts::hash-table-model   # data model: a TOML document is exactly one hash table (dict) — keys mapping to values, tables, or arrays
topic::toml::concepts::root-table         # root table: key/value pairs before the first [header] belong to the top-level table; there is no explicit root marker
topic::toml::concepts::spec-version       # TOML v1.1.0 (Dec 2025) is the current spec, v1.0.0 (Jan 2021) the one most parsers speak; v0.5.0 and earlier differ (homogeneous arrays)
topic::toml::concepts::v1-1               # TOML v1.1.0 (2025-12-18): backward-compatible — multi-line inline tables with trailing commas, \e and \xHH escapes, optional seconds
topic::toml::concepts::file-format        # file format: must be valid UTF-8; newline LF or CRLF; extension .toml; MIME type application/toml
topic::toml::concepts::whitespace         # whitespace: tab or space, insignificant — indentation is purely cosmetic; nesting comes from headers and dots, not indentation
topic::toml::concepts::case-sensitive     # case sensitivity: keys and literals are case-sensitive; `true` is a boolean, `True` is a parse error
topic::toml::concepts::comments           # comments: # to end of line; allowed after a value, inside arrays, on their own line; not inside a single-line string
topic::toml::concepts::no-null            # no null type: TOML has no null/nil/None — an absent setting is an absent key, not a key with an empty value
topic::toml::concepts::no-interpolation   # no variable interpolation: no ${VAR}, no anchors, no includes — TOML is deliberately not a template language
topic::toml::concepts::why-python         # why Python chose TOML: PEP 518 needed a typed, comment-friendly, dependency-free format for build config — YAML too complex, JSON too rigid
```

---

## Keys and Key/Value Pairs

```
topic::toml::keys::pair                   # key/value pair: `key = value`; one pair per line; a value is mandatory (`key =` is a parse error)
topic::toml::keys::one-line               # single-line rule: a pair must fit on one line, except when the value itself spans lines (multi-line string, array, or nested)
topic::toml::keys::bare                   # bare key: A-Z a-z 0-9 _ - only; `line-length`, `requires_python`, `2024` are all valid bare keys
topic::toml::keys::numeric-bare           # numeric bare key: `1234 = "x"` is legal; the key is the STRING "1234", not an integer — keys are always strings
topic::toml::keys::quoted                 # quoted key (basic): "127.0.0.1" = ... — double quotes allow any character and full escape sequences in the key
topic::toml::keys::literal-quoted         # quoted key (literal): 'tests/*' = ... — single quotes take the key verbatim; the usual choice for globs and paths
topic::toml::keys::dotted                 # dotted key: `a.b.c = 1` defines nested tables implicitly; equivalent to `[a.b]` with `c = 1` underneath
topic::toml::keys::dotted-whitespace      # dotted key whitespace: whitespace around the dots is ignored — `a . b = 1` equals `a.b = 1`, but don't write it that way
topic::toml::keys::duplicate              # duplicate keys: defining the same key twice is an ERROR (unlike YAML/JSON, which silently keep the last one)
topic::toml::keys::empty-key              # empty key: `"" = "blank"` is technically valid; a bare empty key is not; discouraged either way
topic::toml::keys::ordering               # key order: the spec makes no ordering guarantee, but Python parsers build ordinary dicts, so file order is preserved in practice
```

---

## Strings

```
topic::toml::string::basic                  # basic string ("..."): supports escape sequences; the default choice for ordinary values
topic::toml::string::escapes                # escapes in basic strings: \b \t \n \f \r \" \\ plus \uXXXX and \UXXXXXXXX; v1.1 adds \e and \xHH; any other backslash sequence is an error
topic::toml::string::unicode-escape         # unicode escape: \u00E9 (4 hex digits) and \U0001F600 (8 hex digits); or just write the character — the file is UTF-8
topic::toml::string::escapes-v1-1           # v1.1 adds \e (ESC, U+001B) and \xHH (codepoints up to 255) to basic strings
topic::toml::string::literal                # literal string ('...'): NO escaping at all; every character is taken verbatim; cannot contain a single quote
topic::toml::string::multiline-basic        # multi-line basic ("""..."""): spans lines, keeps escapes; the form used for long descriptions and embedded scripts
topic::toml::string::multiline-literal      # multi-line literal ('''...'''): spans lines with no escaping; the safe form for regex blocks and shell snippets
topic::toml::string::first-newline          # opening-delimiter newline: a newline immediately after """ or ''' is trimmed, so content can start on the next line
topic::toml::string::line-ending-backslash  # line-ending backslash: in a multi-line BASIC string, a trailing \ eats the newline and following whitespace — reflow long text without adding newlines
topic::toml::string::quotes-inside          # quotes inside multi-line: one or two adjacent quotes are fine; three must be escaped (\"\"\") or split
topic::toml::string::control-chars          # control characters: raw control chars (except tab) are forbidden in strings; use escapes in basic strings
topic::toml::string::windows-paths          # Windows paths: use a literal string — 'C:\Users\dev' is correct; "C:\Users\dev" fails on the invalid \U escape
topic::toml::string::regex                  # regex values: always a literal string — '\d+\.\d+' avoids doubling every backslash
topic::toml::string::choosing               # choosing a form: literal unless you need escapes; multi-line only when the value genuinely spans lines
```

---

## Numbers and Booleans

```
topic::toml::number::integer              # integer: optional +/- and decimal digits; 64-bit signed range must be handled losslessly or the parser errors
topic::toml::number::underscores          # digit separators: underscores between digits for readability — 1_000_000, 0xdead_beef; never leading, trailing, or doubled
topic::toml::number::radix                # non-decimal integers: 0x1F (hex), 0o755 (octal), 0b1101 (binary); prefixes are lowercase and the value is unsigned
topic::toml::number::leading-zeros        # leading zeros forbidden: `07` is a parse error; file modes must be written 0o755 or as a string
topic::toml::number::float                # float: IEEE 754 binary64; needs a fractional part, an exponent, or both — `1.` and `.5` are both errors
topic::toml::number::float-exponent       # exponent form: 5e+22, 1e06, -2E-2; the part before `e` may be an integer or a fraction
topic::toml::number::float-special        # special floats: inf, +inf, -inf, nan, +nan, -nan — lowercase only; nan never compares equal to itself
topic::toml::number::int-vs-float         # int vs float are distinct types: `version = 1` parses to int 1, `version = 1.0` to float 1.0 — they are not interchangeable
topic::toml::number::version-strings      # version-like values must be quoted: `1.10` is the float 1.1; write "1.10" and ">=3.11" as strings
topic::toml::bool::literals               # boolean: `true` and `false`, lowercase only; no yes/no/on/off — TOML has no Norway problem
```

---

## Date and Time Types

```
topic::toml::datetime::first-class        # first-class dates: TOML has native date/time types written unquoted — neither JSON nor plain INI can do this
topic::toml::datetime::offset             # offset date-time: 1979-05-27T07:32:00Z or 1979-05-27T00:32:00-07:00 — RFC 3339, an unambiguous instant
topic::toml::datetime::local-datetime     # local date-time: 1979-05-27T07:32:00 — a wall-clock date and time with NO offset; not a fixed instant
topic::toml::datetime::local-date         # local date: 1979-05-27 — a calendar day with no time and no zone
topic::toml::datetime::local-time         # local time: 07:32:00 or 00:32:00.999999 — a time of day with no date
topic::toml::datetime::space-separator    # separator: a space may replace the T (1979-05-27 07:32:00Z); both forms parse identically
topic::toml::datetime::precision          # fractional seconds: any number of digits accepted; parsers may truncate beyond their precision (Python: microseconds)
topic::toml::datetime::optional-seconds   # v1.1: 2010-02-03 14:15 and 14:15 are valid; the seconds may be omitted
topic::toml::datetime::python-mapping     # Python mapping: offset → aware datetime, local date-time → naive datetime, date → date, time → time (see pytypes::*)
topic::toml::datetime::when-quote         # quote it when you want a string: a build tag or version date read back as a datetime object usually is not what you want
```

---

## Arrays

```
topic::toml::array::basic                 # array: [1, 2, 3] — an ordered list of values, mapping to a Python list
topic::toml::array::heterogeneous         # mixed types ALLOWED in TOML 1.0.0: [1, "two", 3.0] is valid; v0.5.0 required homogeneous arrays — old parsers reject it
topic::toml::array::multiline             # multi-line arrays: newlines may appear anywhere between brackets; the standard shape for long dependency lists
topic::toml::array::trailing-comma        # trailing comma ALLOWED in arrays: ["a", "b",] parses fine — the opposite of JSON and of TOML 1.0 inline tables
topic::toml::array::comments-inside       # comments inside arrays: # comments may sit between elements of a multi-line array — useful for annotating pinned deps
topic::toml::array::nested                # nested arrays: [[1, 2], [3, 4]] is an array of arrays — do NOT confuse with the [[header]] array-of-tables syntax
topic::toml::array::empty                 # empty array: [] is valid and distinct from an absent key
topic::toml::array::no-append             # arrays cannot be extended: once defined, a key's array is complete; there is no += and no second definition
```

---

## Tables

```
topic::toml::table::header                # table header: [table] on its own line; every pair after it belongs to that table until the next header
topic::toml::table::dotted-header         # nested header: [tool.ruff.lint] — dots in the header create nesting; the header names the whole path
topic::toml::table::implicit-super        # implicit super-tables: writing [a.b.c] creates a and a.b automatically; you need not declare parents
topic::toml::table::no-redefine           # no redefinition: defining the same table twice — or defining with a header what dotted keys already defined — is an error
topic::toml::table::ordering              # header order is free: [b] may precede [a] and out-of-order sub-tables are legal, but readers expect source order
topic::toml::table::scope                 # scoping rule: a bare `key = value` always attaches to the MOST RECENT header — a misplaced pair silently lands in the wrong table
topic::toml::table::header-vs-dotted      # [a] + `b = 1` vs `a.b = 1`: identical result; headers scale for many keys, dotted keys for one or two
topic::toml::table::empty-table           # empty table: a header with no pairs under it is valid and produces an empty dict
topic::toml::table::quoted-segment        # quoted header segment: [project.entry-points."my.plugin.group"] — quote a segment whose name contains dots
```

---

## Inline Tables

```
topic::toml::inline::syntax               # inline table: { key = "v", other = 1 } — a table written on one line, mapping to a Python dict
topic::toml::inline::single-line          # single-line rule in TOML 1.0.0: no newlines between the braces; lifted in v1.1 (see inline::multiline), so 1.0 parsers still reject it
topic::toml::inline::no-trailing-comma    # no trailing comma in TOML 1.0 inline tables: {a = 1,} is a parse error there; valid in v1.1
topic::toml::inline::multiline            # v1.1: newlines and a trailing comma are allowed between the braces; TOML 1.0 parsers (tomllib 3.11–3.14) reject it
topic::toml::inline::self-contained       # inline tables are self-contained and immutable: you cannot add a key later with [x.y] or a dotted key
topic::toml::inline::nested               # nesting: inline tables may contain arrays and other inline tables; readability degrades fast beyond one level
topic::toml::inline::array-of-inline      # array of inline tables: authors = [{name = "A", email = "a@x"}] — the standard pyproject shape for short records
topic::toml::inline::when-to-use          # when to use: 1–3 short keys that read as one value; anything longer belongs in a [header] table
```

---

## Arrays of Tables

```
topic::toml::aot::syntax                  # array of tables: [[products]] — double brackets; maps to a Python LIST of dicts
topic::toml::aot::append-semantics        # append semantics: each repeated [[name]] header appends a new table to the array; this is the one repeatable header
topic::toml::aot::vs-table                # [[x]] vs [x]: single brackets define one table and repeating them is an error; double brackets build a list
topic::toml::aot::nested                  # nested: [[a.b]] appends to the array a.b; sub-tables written after it attach to the most recent element
topic::toml::aot::python-shape            # Python shape: data["products"] is a list; index it — a single [[x]] still yields a one-element list, not a dict
topic::toml::aot::vs-inline-array         # vs array of inline tables: [[x]] for multi-key records that need comments; [{...}] for short one-line records
topic::toml::aot::mypy-overrides          # real example: [[tool.mypy.overrides]] with module = ["legacy.*"] — repeat the header per override group
```

---

## Python — Reading TOML

```
topic::toml::python::tomllib              # tomllib: TOML parser in the standard library since Python 3.11 (PEP 680); READ-ONLY by design, no writer
topic::toml::python::tomllib-v1-1         # tomllib parses TOML 1.1 from Python 3.15; 3.11–3.14 parse 1.0 only — tomli>=2.4 is the 1.1 path there
topic::toml::python::load-binary          # tomllib.load(fp) requires a BINARY file: open(path, "rb") — text mode raises TypeError; the parser owns UTF-8 decoding
topic::toml::python::loads                # tomllib.loads(s): parse a str already in memory; the text-mode path when you read the file yourself
topic::toml::python::decode-error         # tomllib.TOMLDecodeError: subclass of ValueError; raised on any syntax error, including duplicate keys
topic::toml::python::error-attrs          # error attributes (3.14+): TOMLDecodeError carries msg, doc, and pos like JSONDecodeError, for precise error reporting
topic::toml::python::tomli-backport       # tomli: the backport tomllib was derived from; same API — the dependency for Python 3.10 and older, and tomli>=2.4 for TOML 1.1 on 3.11–3.14
topic::toml::python::conditional-import   # conditional import: `if sys.version_info >= (3, 11): import tomllib else: import tomli as tomllib` — pair with an environment marker in the dependency
topic::toml::python::parse-float          # parse_float hook: tomllib.load(f, parse_float=Decimal) to avoid binary-float rounding on money or precise thresholds
topic::toml::python::no-parse-int         # no parse_int hook: integers are always Python ints (arbitrary precision), so no override is needed
topic::toml::python::read-recipe          # reading pyproject: `with open("pyproject.toml", "rb") as f: cfg = tomllib.load(f)` then cfg["project"]["dependencies"]
topic::toml::python::vs-json-api          # vs the json module: same load/loads names, but binary-mode input, no dump/dumps, and no object_hook
topic::toml::python::rtoml                # rtoml / tomli-w alternatives: Rust-backed parsers exist for speed; stdlib tomllib is fast enough for config-sized files
```

---

## Python — Writing and Editing TOML

```
topic::toml::python::no-stdlib-writer     # no writer in the stdlib: PEP 680 deliberately shipped reading only; serializing requires a third-party package
topic::toml::python::tomli-w              # tomli-w: minimal writer; tomli_w.dumps(obj) → str, tomli_w.dump(obj, fp) with fp opened "wb"
topic::toml::python::tomli-w-binary       # tomli_w.dump also wants BINARY mode — the same "rb"/"wb" rule as tomllib, for the same encoding reason
topic::toml::python::tomli-w-options      # tomli_w options: multiline_strings=True to emit """ blocks; output formatting is otherwise not configurable
topic::toml::python::none-unrepresentable # None cannot be written: TOML has no null — drop the key (`{k: v for k, v in d.items() if v is not None}`) before dumping
topic::toml::python::round-trip-loss      # load + dump loses everything cosmetic: comments, blank lines, key order, and inline-vs-header choices are all gone
topic::toml::python::tomlkit              # tomlkit: style-preserving TOML library — parse, edit one value, dump, and the rest of the file is byte-identical
topic::toml::python::tomlkit-api          # tomlkit API: doc = tomlkit.parse(text); doc["tool"]["ruff"]["line-length"] = 100; tomlkit.dumps(doc) — dict-like with formatting attached
topic::toml::python::tomlkit-when         # when to use tomlkit: any program that EDITS a user's file (Poetry does); tomllib+tomli-w when you generate a file you own
topic::toml::python::legacy-toml-pkg      # the old `toml` package (uiri): implements TOML 0.5 only and is effectively unmaintained — don't add it to new projects
```

---

## Python Type Mapping

```
topic::toml::pytypes::table-dict          # table → dict: both [header] tables and inline tables become plain dicts
topic::toml::pytypes::array-list          # array → list; array of tables → list of dicts
topic::toml::pytypes::string-str          # string → str: all four string forms produce the same str; the quoting style is not preserved
topic::toml::pytypes::int-float           # integer → int (arbitrary precision), float → float; the TOML int/float distinction survives into Python
topic::toml::pytypes::bool                # boolean → bool
topic::toml::pytypes::datetime-aware      # offset date-time → timezone-AWARE datetime.datetime (tzinfo set from the offset or Z)
topic::toml::pytypes::naive-datetime      # local date-time → NAIVE datetime.datetime (tzinfo is None) — comparing it with an aware one raises TypeError
topic::toml::pytypes::date-time-objects   # local date → datetime.date, local time → datetime.time; not strings, so json.dumps() on the result fails
topic::toml::pytypes::no-none             # no None appears from parsing: an absent key is simply missing — use dict.get() with a default, not a null check
topic::toml::pytypes::keys-are-str        # keys are always str, even numeric-looking ones — data["2024"], never data[2024]
```

---

## pyproject.toml — Project Metadata

```
topic::toml::pyproject::purpose           # pyproject.toml: the standard, tool-agnostic config file of a Python project — build config, metadata, and tool settings in one place
topic::toml::pyproject::three-tables      # three top-level tables: [build-system] (how to build), [project] (what it is), [tool.*] (per-tool settings); plus [dependency-groups]
topic::toml::pyproject::project-table     # [project] (PEP 621): standardized static metadata — name and version are the minimum for a buildable package
topic::toml::pyproject::requires-python   # requires-python = ">=3.11" — a quoted specifier string; controls which interpreters resolvers and installers accept
topic::toml::pyproject::dependencies      # dependencies = ["httpx>=0.27", "rich"] — an array of PEP 508 requirement STRINGS, not tables
topic::toml::pyproject::optional-deps     # [project.optional-dependencies]: each key is an extra name mapping to an array — installed via package[extra]; published in metadata
topic::toml::pyproject::dependency-groups # [dependency-groups] (PEP 735): a TOP-LEVEL table, not under [project]; dev-only groups that are never published in wheel metadata
topic::toml::pyproject::group-includes    # group include: dev = ["pytest", {include-group = "lint"}] — an inline table composing one group into another
topic::toml::pyproject::authors           # authors = [{name = "...", email = "..."}] — an array of inline tables; the canonical example of that shape
topic::toml::pyproject::readme-license    # readme = "README.md"; license = "MIT" as an SPDX expression (PEP 639), replacing the older license = {text = "MIT"} table
topic::toml::pyproject::classifiers       # classifiers = [...] — an array of Trove classifier strings; must match PyPI's registered list exactly
topic::toml::pyproject::urls              # [project.urls]: a table of label → URL (Homepage, Repository, Issues) rendered on the PyPI project page
topic::toml::pyproject::scripts           # [project.scripts]: mycli = "pkg.cli:main" — generates a console entry point on install
topic::toml::pyproject::entry-points      # [project.entry-points."group.name"]: plugin registration; the group name is a quoted header segment
topic::toml::pyproject::dynamic           # dynamic = ["version"]: declares a field the BACKEND computes; listing it statically as well is an error
```

---

## pyproject.toml — Build System

```
topic::toml::pyproject::build-system      # [build-system] (PEP 518): requires = [...] build dependencies, build-backend = "..." the PEP 517 entry point
topic::toml::pyproject::backends          # common backends: setuptools.build_meta, hatchling.build, flit_core.buildapi, poetry.core.masonry.api, uv_build
topic::toml::pyproject::missing-build     # no [build-system]: tools fall back to legacy setuptools behavior — always declare it explicitly
topic::toml::pyproject::setuptools-find   # [tool.setuptools.packages.find] where = ["src"] — the src-layout discovery block
topic::toml::pyproject::dynamic-version   # [tool.setuptools.dynamic] version = {attr = "pkg.__version__"} — the backend half of dynamic = ["version"]
topic::toml::pyproject::pep-lineage       # PEP lineage: 518 [build-system] → 517 backends → 621 [project] → 660 editables → 735 dependency groups → 639 SPDX license
topic::toml::pyproject::not-a-lockfile    # pyproject declares INTENT (ranges); lockfiles (uv.lock, poetry.lock — themselves TOML) record the resolution
```

---

## Tool Configuration

```
topic::toml::toolcfg::tool-namespace      # [tool.<name>]: the spec-reserved namespace where any tool may keep settings; the name should be the PyPI project name
topic::toml::toolcfg::ruff                # [tool.ruff]: line-length, target-version; [tool.ruff.lint] select/ignore; [tool.ruff.format] quote-style — nested headers per area
topic::toml::toolcfg::ruff-per-file       # [tool.ruff.lint.per-file-ignores] with 'tests/*' = ["S101"] — literal-quoted glob keys mapping to arrays
topic::toml::toolcfg::mypy                # [tool.mypy]: strict = true, python_version = "3.12"; note underscore keys here vs Ruff's dashes — each tool picks its own style
topic::toml::toolcfg::mypy-overrides      # [[tool.mypy.overrides]]: an array of tables, each with module = ["pkg.*"] plus the relaxations for that module set
topic::toml::toolcfg::pytest              # [tool.pytest.ini_options]: pytest reads ONLY this table name — [tool.pytest] alone is silently ignored
topic::toml::toolcfg::pytest-types        # pytest key types: addopts = "-q" (string), testpaths = ["tests"] (array), minversion = "7.0" (string, not float)
topic::toml::toolcfg::coverage            # [tool.coverage.run] branch = true, source = ["src"]; [tool.coverage.report] exclude_lines = [...]
topic::toml::toolcfg::uv                  # [tool.uv]: uv's project-scoped settings (index config, sources, dev groups) traveling with the repo — see uv.md
topic::toml::toolcfg::poetry              # [tool.poetry]: Poetry's own metadata format; Poetry 2.x also reads standard [project], so both shapes exist in the wild
topic::toml::toolcfg::standalone-files    # standalone alternatives: ruff.toml, uv.toml, hatch.toml — same keys WITHOUT the [tool.x] prefix, and they take precedence
topic::toml::toolcfg::no-pyproject-support # holdouts: flake8 still refuses pyproject.toml (setup.cfg or tox.ini only) — a live reason legacy INI files persist
topic::toml::toolcfg::discovery           # discovery: tools walk up from the working directory to the nearest pyproject.toml; the file's location defines the project root
```

---

## TOML vs YAML, JSON, and INI

```
topic::toml::vs::yaml                     # vs YAML: TOML is explicit and boring — no significant indentation, no anchors, no implicit type surprises; more verbose when deeply nested
topic::toml::vs::json                     # vs JSON: TOML has comments, trailing commas in arrays, native dates, and unquoted keys; JSON wins for machine-to-machine payloads
topic::toml::vs::ini                      # vs INI: TOML is INI with a real spec and real types — [section] headers look familiar, but values are typed and nesting is defined
topic::toml::vs::no-anchors               # no reuse mechanism: TOML has no anchors/aliases/merge keys — repetition is intentional; generate the file if you need DRY
topic::toml::vs::nesting-weakness         # weakness: deeply nested structures get verbose and repetitive; that is the main argument for YAML in Kubernetes-style configs
topic::toml::vs::not-interchange          # not a data-interchange format: no streaming, no schema ecosystem, awkward for large or dynamic data — use JSON there
topic::toml::vs::when-to-use              # decision rule: hand-edited project/tool config → TOML; deeply nested declarative manifests → YAML; APIs and logs → JSON
```

---

## Gotchas and Common Pitfalls

```
topic::toml::gotchas::text-mode              # "File must be opened in binary mode" — tomllib.load() on a text handle; fix with open(path, "rb") or use loads()
topic::toml::gotchas::inline-extend          # extending an inline table: after `a = {x = 1}` you cannot write [a.y] or a.y = 2 — convert to a [header] table
topic::toml::gotchas::inline-trailing-comma  # a trailing comma in an inline table fails every TOML 1.0 parser (tomllib before 3.15), while in an array it is fine
topic::toml::gotchas::v1-1-portability       # 1.1-only syntax in a shared pyproject.toml breaks tools reading it with tomllib on 3.11–3.14 — keep shared files 1.0-compatible
topic::toml::gotchas::duplicate-table        # "cannot declare table twice": a repeated [header], or a [header] over a path already built with dotted keys
topic::toml::gotchas::wrong-table-scope      # pairs landing in the wrong table: a key added after a [header] joins that table — check what header precedes it before debugging the tool
topic::toml::gotchas::backslash              # backslash in a basic string: "C:\new" contains a newline; \U starts a Unicode escape — use a literal 'C:\new' string
topic::toml::gotchas::float-version          # `version = 1.10` is the float 1.1; every version, specifier, and Python version must be a quoted string
topic::toml::gotchas::capitalised-bool       # True/False/yes/no are not booleans; True parses as an invalid bare value and errors out
topic::toml::gotchas::datetime-surprise      # unquoted 2026-01-15 becomes a datetime.date, which then breaks json.dumps() or a string comparison downstream
topic::toml::gotchas::no-null                # no way to express "explicitly unset": omit the key, or agree on a sentinel like "" — a config schema must define the difference
topic::toml::gotchas::comment-loss           # tomllib → tomli-w round trip destroys comments and layout; use tomlkit whenever you rewrite a file a human maintains
topic::toml::gotchas::pytest-table           # [tool.pytest] instead of [tool.pytest.ini_options]: silently ignored, no warning — settings just never apply
topic::toml::gotchas::heterogeneous-array    # mixed-type arrays are valid in 1.0.0 but rejected by 0.5-era parsers (the old `toml` package) — a portability trap
topic::toml::gotchas::aot-vs-nested-array    # [[x]] is an array of TABLES; [[1,2]] inside a value is a nested array — same brackets, unrelated meanings
topic::toml::gotchas::env-vars               # no ${ENV_VAR} expansion: layer environment variables over parsed config in code, or the tool must implement it itself
topic::toml::gotchas::leading-zero           # file modes and zero-padded numbers: 0644 is a parse error; write 0o644 or "0644"
```

---

## Tooling

```
topic::toml::tools::taplo                 # Taplo: the general-purpose TOML toolkit — `taplo fmt`, `taplo lint`, `taplo check` with JSON Schema, plus an LSP for editors
topic::toml::tools::pyproject-fmt         # pyproject-fmt: normalizes and sorts pyproject.toml (table order, dependency sorting); available as a pre-commit hook
topic::toml::tools::validate-pyproject    # validate-pyproject: validates [build-system]/[project] against the packaging standards; catches invalid classifiers and bad specifiers
topic::toml::tools::precommit-check-toml  # pre-commit `check-toml` hook (pre-commit-hooks): parses every .toml file so syntax errors never reach main
topic::toml::tools::python-oneliner       # quick validation: `python -c "import tomllib,sys;tomllib.load(open(sys.argv[1],'rb'))" pyproject.toml`
topic::toml::tools::yq-dasel              # CLI querying: `yq -p toml -o json` (experimental) or dasel; there is no jq-equivalent native TOML query language
topic::toml::tools::schema-store          # SchemaStore: JSON Schemas for pyproject.toml and friends; editors use them for completion and inline validation
topic::toml::tools::ide                   # IDE support: PyCharm parses pyproject.toml natively; VS Code uses Even Better TOML (Taplo) for formatting and schemas
topic::toml::tools::converters            # converters: `pipenv`/`poetry`-to-pyproject migrators, and yq/dasel for TOML↔YAML↔JSON one-offs; review the output, don't trust it
```

---

## Real-World Patterns

```
topic::toml::patterns::pep-723            # PEP 723 inline script metadata: a `# /// script` comment block whose body is TOML (requires-python, dependencies) — run by uv
topic::toml::patterns::lockfiles          # lockfiles are TOML too: uv.lock and poetry.lock are TOML documents — readable in a diff, but never hand-edited
topic::toml::patterns::app-config         # application config: ship config.toml, read it with tomllib at startup, and keep the parsed dict behind one accessor
topic::toml::patterns::config-layering    # layering: defaults in code → project TOML → user TOML → environment variables → CLI flags; TOML supplies no merging, so you write it
topic::toml::patterns::validate-into-model # validate on load: feed the parsed dict into a dataclass or pydantic model so a typo fails at startup, not at first use
topic::toml::patterns::pydantic-settings  # pydantic-settings: TomlConfigSettingsSource reads a TOML file as one settings source among env vars and dotenv
topic::toml::patterns::no-secrets         # no secrets in TOML: config files are committed — keep tokens in environment variables or a secret store
topic::toml::patterns::single-source-version # single-source versioning: dynamic = ["version"] plus a backend attr hook, so the version lives in exactly one place
topic::toml::patterns::monorepo           # monorepo: one pyproject.toml per package plus a workspace table at the root (uv/hatch/poetry each spell this differently)
topic::toml::patterns::ci-read            # CI reading pyproject: parse with tomllib to derive the matrix (requires-python) instead of duplicating versions in the workflow
topic::toml::patterns::other-ecosystems   # beyond Python: Cargo.toml (Rust), libs.versions.toml (Gradle), Hugo and Netlify configs — the same spec, different keys
```

---

## Bloom's Guidance

### Bloom's — the most common gap for TOML

TOML decks stall at `bloom::remember` because the syntax genuinely is small — listing the four string forms or the four
date types makes an easy card, and that is where most study stops. The practitioner gaps are elsewhere. The widest is
`bloom::analyze`: a tool "ignores its configuration" and the cause is structural, not semantic — a `[tool.pytest]` table
pytest never reads, a pair that drifted under the wrong header, an inline table someone tried to extend. The second is
`bloom::apply` on the **Python API**, where the binary-mode requirement, the missing writer, and the tomllib-vs-tomlkit
choice decide whether a config-editing script corrupts a user's file. The third is
`bloom::evaluate` at the format boundary: TOML's refusal to offer anchors, interpolation, or deep nesting is a design
position, and choosing TOML over YAML for a given config is a judgment with real consequences.

| Level               | Example card type                                                                                                                                             |
|---------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which Python version added `tomllib` to the standard library, and what can it NOT do?                                                                         |
| `bloom::understand` | Why does `tomllib.load()` require a file opened in binary mode when `json.load()` does not?                                                                   |
| `bloom::apply`      | Write the `pyproject.toml` for a src-layout package: hatchling backend, `requires-python >=3.11`, one runtime dependency, a console script, and a `dev` group |
| `bloom::analyze`    | A team's Ruff settings are ignored in CI but applied locally. Give three TOML-level causes and the check that distinguishes them                              |
| `bloom::evaluate`   | A service needs 200 lines of nested configuration with shared blocks. Evaluate TOML vs YAML and justify a choice against maintainability and error criteria   |
