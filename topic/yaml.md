# YAML Tag Taxonomy

Tag taxonomy for YAML (YAML Ain't Markup Language), following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::yaml` — all YAML knowledge lives under this single root.
Search with `tag:topic::yaml*` to find every card in the ecosystem.

**Scope:** YAML the language, kept small: how a file is structured, the block scalars `|` and `>` with their chomping
and indentation indicators, quoting, how an unquoted value gets its type, anchors and merge keys, and what differs
between YAML 1.1 and 1.2. It covers no linters, libraries, or tools, and no tool's own schema: what a key means in a
Kubernetes manifest, a Helm chart, or a Taskfile belongs to that tool's file.

**Version:** YAML 1.2.2 (published 2021-10-01, the current revision), checked 2026-12-23 against the
[specification](https://yaml.org/spec/1.2.2/). Many parsers still follow YAML 1.1, so comments name the 1.1 behavior
where it differs, from the 1.1 type pages for [bool](https://yaml.org/type/bool.html),
[int](https://yaml.org/type/int.html), and [merge](https://yaml.org/type/merge.html).

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
No area is expected to need a fourth level.

**Related files:**

- `linux.md` — `topic::linux::yq::*` owns `yq`: its operators and how it reads, writes, and converts YAML
  (`yq::yaml::explode`, `yq::yaml::comment-head`); this file keeps what the syntax itself means
- `helm.md` — `topic::helm::tmpl::*` owns producing YAML from templates (`quote`, `toYaml`, `nindent`); this file keeps
  the quoting and indentation rules behind them
- `kyverno.md` — `topic::kyverno::fundamentals::yaml-manifests` owns YAML as Kyverno policies use it; this file keeps
  the general rules for `---`, `|`, `>`, and quoting
- `taskfile.md` — `topic::taskfile::*` owns YAML features inside a Taskfile (`schema::yaml-anchors`, `cmd::multiline`,
  `pitfall::yaml-coercion`); this file keeps the features themselves
- `python.md` — `topic::python::io::yaml` owns reading and writing YAML with PyYAML
- `toml.md` — `topic::toml::vs::yaml` owns the comparison of the two formats

---

## Table of Contents

- [Structure](#structure)
- [Block Scalars](#block-scalars)
- [Quoting and Types](#quoting-and-types)
- [Reuse](#reuse)
- [Versions](#versions)
- [Bloom's Guidance](#blooms-guidance)

---

## Structure

```
topic::yaml::structure::mapping      # key: value pairs; the space after the colon is required; keys are unique and have no order
topic::yaml::structure::sequence     # "- item" lists; list of mappings (- name: x); the dash may align with the parent key
topic::yaml::structure::indentation  # nesting by leading spaces: tabs forbidden, any width, siblings align; a less indented line ends the block
topic::yaml::structure::flow         # inline style: {a: 1, b: 2} and [x, y]; JSON is valid YAML
topic::yaml::structure::comment      # "#" at line start or after white space; no multi-line comment; inside a block scalar "#" is text
topic::yaml::structure::documents    # several documents in one file: --- starts a document, ... ends one
```

---

## Block Scalars

Multi-line strings. The header is the style (`|` or `>`), then an optional chomping and indentation indicator.

```
topic::yaml::block::literal           # | keeps every line break as written: scripts, certificates, embedded config files
topic::yaml::block::folded            # > joins lines with a space; an empty line becomes a line break; more-indented lines are not folded
topic::yaml::block::chomping          # end of the string: default (clip) keeps one line break, - (strip) removes all, + (keep) keeps all; |- |+ >- >+
topic::yaml::block::indent-indicator  # |2 or >2: sets the content indentation by hand when the first line starts with extra spaces
topic::yaml::block::choosing          # which style fits a text: | vs > vs a quoted string; block scalars have no escapes, \n stays two characters
```

---

## Quoting and Types

```
topic::yaml::scalar::plain    # unquoted strings: can't contain ": " or " #", or start with most indicators (* & ! % @ ` { [ | >)
topic::yaml::scalar::quoted   # "double" processes escapes (\n, \t, \"); 'single' takes text literally, '' is one quote
topic::yaml::scalar::typing   # an unquoted value is typed by its form: int, float, bool, null, else string; quotes always give a string
topic::yaml::scalar::boolean  # 1.2: only true/false; 1.1 also yes/no/on/off (the Norway problem: country: no becomes false)
topic::yaml::scalar::null     # null, ~, and an empty value are null; "" is an empty string
topic::yaml::scalar::number   # 1.10 becomes the float 1.1, so quote versions; octal is 0o14 in 1.2 and 014 in 1.1; 1.1 reads 22:22 as base 60
topic::yaml::scalar::tag      # explicit type: !!str 123, !!int "3"; !name is an application's own tag (CloudFormation !Ref)
```

---

## Reuse

```
topic::yaml::reuse::anchor-alias  # &name marks a node, *name repeats it later in the same document; an alias can't change the content
topic::yaml::reuse::merge-key     # <<: *base copies a mapping's keys; the mapping's own keys win; <<: [*a, *b] gives the earlier one priority
```

---

## Versions

```
topic::yaml::spec::versions  # 1.1 (2005) vs 1.2 (2009, revision 1.2.2 in 2021): fewer implicit types, JSON superset; << is a 1.1 type; %YAML directive
```

---

## Bloom's Guidance

### Bloom's — the most common gap for YAML

YAML decks stop at `bloom::remember` (which character starts a literal block?), while YAML mistakes come from not
seeing what a parser makes of the text. The missing cards show a few lines of YAML and ask for the resulting string or
type (`bloom::apply`), or show a wrong value and ask for the cause (`bloom::analyze`): a script joined onto one line
because it was written with `>`, or a version `1.10` that arrived as `1.1`.

| Level               | Example card type                                                                              |
|---------------------|------------------------------------------------------------------------------------------------|
| `bloom::remember`   | In YAML, which indicator starts a block scalar that keeps its line breaks?                     |
| `bloom::understand` | In YAML, why does an unquoted `1.10` lose its last zero?                                       |
| `bloom::apply`      | In YAML, write the key `run` with a two-line shell script and no line break at the end         |
| `bloom::analyze`    | A shell script in a YAML value runs as one long line: which block scalar indicator caused it?  |
| `bloom::evaluate`   | A long description in a YAML file must stay readable in the editor: `>` or a quoted string?    |
