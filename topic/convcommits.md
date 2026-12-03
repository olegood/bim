# Conventional Commits Tag Taxonomy

Tag taxonomy for Conventional Commits, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::convcommits` — all Conventional Commits knowledge lives under
this single root. Search with `tag:topic::convcommits*` to find every card.

**Scope:** Covers the Conventional Commits 1.0.0 specification — commit message
structure, type vocabulary, scope, breaking changes, footers, the relationship
with Semantic Versioning, automated tooling (commitlint, commitizen, release-please,
semantic-release, standard-version), and team adoption practices.

**Depth rule:** This is a focused, shallow topic. Most knowledge lives at two
levels. A third level is used only for tooling, where multiple tools each have
distinct configuration concerns.

**Related files:**

None.

---

## Table of Contents

- [Mental Model and Purpose](#mental-model-and-purpose)
- [Commit Message Structure](#commit-message-structure)
- [Types](#types)
- [Scope](#scope)
- [Breaking Changes](#breaking-changes)
- [Footers](#footers)
- [Semantic Versioning Relationship](#semantic-versioning-relationship)
- [Automated Changelog Generation](#automated-changelog-generation)
- [Tooling — commitlint](#tooling--commitlint)
- [Tooling — commitizen](#tooling--commitizen)
- [Tooling — Release Automation](#tooling--release-automation)
- [Team Adoption](#team-adoption)
- [Bloom's Guidance](#blooms-guidance)

---

## Mental Model and Purpose

```
topic::convcommits::model::what-it-is     # Conventional Commits: a lightweight specification for commit message structure — machine and human readable
topic::convcommits::model::why            # enables automated changelog generation, semantic versioning, and release automation
topic::convcommits::model::human-first    # the spec serves humans too: skim a log and immediately understand what changed and why
topic::convcommits::model::contract       # a commit message is a contract: type declares intent; breaking change flag signals impact
topic::convcommits::model::history-signal # structured history as a signal: `git log --oneline` becomes a readable project narrative
topic::convcommits::model::not-enough-alone # Conventional Commits describes format, not process — tooling enforces it; reviews reinforce it
```

---

## Commit Message Structure

```
topic::convcommits::structure::full-form  # full form: <type>[optional scope]: <description>\n\n[optional body]\n\n[optional footer(s)]
topic::convcommits::structure::header     # header: the single required line — type, optional scope in parens, colon-space, description
topic::convcommits::structure::type       # type: lowercase word declaring the category of change — feat, fix, docs, etc.
topic::convcommits::structure::colon-space # colon followed by a single space is mandatory — "feat: " not "feat :" or "feat:"
topic::convcommits::structure::description # description: imperative present tense, no capital first letter, no trailing period
topic::convcommits::structure::imperative  # imperative mood: "add feature" not "added feature" or "adds feature" — mirrors Git's own convention
topic::convcommits::structure::body        # body: free-form prose after a blank line; explains the *why*, not the *what*
topic::convcommits::structure::blank-line  # blank line required between header and body, and between body and footers
topic::convcommits::structure::72-char    # body lines wrapped at 72 characters — keeps readable in terminal and Git log viewers
topic::convcommits::structure::length     # header line: aim for 72 chars max; hard limit varies by team — 100 is common
```

---

## Types

The type vocabulary is the most frequently tested area. Each type has a precise
meaning; using the wrong one erodes the value of the structured log.

```
topic::convcommits::type::feat            # feat: a new feature visible to the user or API consumer — triggers MINOR bump
topic::convcommits::type::fix             # fix: a bug fix visible to the user or API consumer — triggers PATCH bump
topic::convcommits::type::docs            # docs: documentation only — README, inline comments, API docs; no code change
topic::convcommits::type::style           # style: formatting, whitespace, semicolons — no logic change; not CSS styling
topic::convcommits::type::refactor        # refactor: code restructuring — neither a new feature nor a bug fix
topic::convcommits::type::test            # test: adding or correcting tests — no production code change
topic::convcommits::type::chore           # chore: maintenance tasks — dependency updates, build scripts, config files
topic::convcommits::type::perf            # perf: performance improvement — a specialised refactor; triggers PATCH by convention
topic::convcommits::type::build           # build: changes to build system or external dependencies (maven, gradle, npm, docker)
topic::convcommits::type::ci              # ci: changes to CI configuration — GitHub Actions, Jenkins, GitLab CI pipeline files
topic::convcommits::type::revert          # revert: reverts a previous commit; body should reference the reverted commit SHA
topic::convcommits::type::feat-vs-fix     # feat vs fix: feat adds new capability; fix corrects existing broken behaviour
topic::convcommits::type::chore-vs-build  # chore vs build: build targets the build system specifically; chore is broader maintenance
topic::convcommits::type::style-vs-refactor # style: no semantic change; refactor: semantic restructuring with no behaviour change
topic::convcommits::type::custom          # teams may add custom types (e.g. security, deps) — document in CONTRIBUTING.md
```

---

## Scope

```
topic::convcommits::scope::purpose        # scope: optional noun in parentheses narrowing the area of change — feat(auth): add OAuth2 login
topic::convcommits::scope::examples       # common scopes: component name, module, layer, service — feat(payments):, fix(api):, docs(readme):
topic::convcommits::scope::consistency    # scopes must be consistent across the team — define and document the allowed scope vocabulary
topic::convcommits::scope::optional       # scope is optional per the spec; omit rather than invent a vague scope
topic::convcommits::scope::multi          # no official multi-scope syntax — if a commit spans many scopes, consider splitting it
topic::convcommits::scope::asterisk       # some tools accept scope * to mean "all" — team convention, not part of the spec
```

---

## Breaking Changes

```
topic::convcommits::breaking::exclamation # ! after type/scope signals breaking change: feat!: or feat(api)!: — triggers MAJOR bump
topic::convcommits::breaking::footer      # BREAKING CHANGE: token in footer — full description of what broke and how to migrate
topic::convcommits::breaking::both        # ! and BREAKING CHANGE footer can coexist — ! for visibility; footer for detail
topic::convcommits::breaking::any-type    # breaking change can appear with any type — fix!: is valid if the fix breaks compatibility
topic::convcommits::breaking::description # BREAKING CHANGE footer value must be non-empty — describe what changed and migration path
topic::convcommits::breaking::semver      # breaking change → MAJOR version bump regardless of type — overrides feat (MINOR) and fix (PATCH)
```

---

## Footers

```
topic::convcommits::footer::format        # footer token: value — token is word or BREAKING CHANGE; value follows after ": " or " #"
topic::convcommits::footer::breaking-token # BREAKING CHANGE: must be the exact token string (uppercase, space not hyphen)
topic::convcommits::footer::issue-ref     # Closes #123 or Fixes #456 — issue tracker references; GitHub closes issues on merge
topic::convcommits::footer::reviewed-by   # Reviewed-by: Name <email> — co-author attribution in footer
topic::convcommits::footer::co-authored   # Co-authored-by: Name <email> — GitHub recognises this token for co-author credit
topic::convcommits::footer::multiple      # multiple footers allowed — one per line, each with token: value format
topic::convcommits::footer::git-trailers  # footers follow Git trailer conventions — git interpret-trailers can parse them
```

---

## Semantic Versioning Relationship

```
topic::convcommits::semver::overview      # Conventional Commits maps directly to SemVer: fix→PATCH, feat→MINOR, BREAKING CHANGE→MAJOR
topic::convcommits::semver::patch         # PATCH: fix, perf, and any non-breaking type; bug fixes that don't change the API
topic::convcommits::semver::minor         # MINOR: feat — new backward-compatible capability; API grows but old callers still work
topic::convcommits::semver::major         # MAJOR: BREAKING CHANGE (via ! or footer) — API contract broken; callers must update
topic::convcommits::semver::pre-1.0       # below 1.0.0: PATCH for any change; MINOR for breaking — pre-release rules vary by tool
topic::convcommits::semver::chore-no-bump # chore, docs, style, test, ci, refactor: no version bump — invisible to end consumers
topic::convcommits::semver::automatic     # with tooling: git log since last tag → parse commits → compute next version automatically
```

---

## Automated Changelog Generation

```
topic::convcommits::changelog::what       # changelog: human-readable record of notable changes per version — generated from commit history
topic::convcommits::changelog::sections   # changelog sections map to types: Features (feat), Bug Fixes (fix), BREAKING CHANGES
topic::convcommits::changelog::omitted    # chore, style, test, ci, refactor typically omitted from changelog — noise for consumers
topic::convcommits::changelog::keep-a-changelog # Keep a Changelog format (keepachangelog.com): Added, Changed, Deprecated, Removed, Fixed, Security
topic::convcommits::changelog::auto-vs-manual # auto-generated changelog is accurate but mechanical; curate before release for readability
topic::convcommits::changelog::unreleased # UNRELEASED section: accumulates changes since last release; becomes versioned on release
```

---

## Tooling — commitlint

```
topic::convcommits::commitlint::what      # commitlint: lints commit messages against Conventional Commits spec (and custom rules)
topic::convcommits::commitlint::config    # commitlint.config.js: extends @commitlint/config-conventional; add custom rules
topic::convcommits::commitlint::husky     # husky commit-msg hook: runs commitlint on every local commit — catches violations early
topic::convcommits::commitlint::ci        # run commitlint in CI on PR title or all commits — last line of defence before merge
topic::convcommits::commitlint::rules     # rules: type-enum, scope-enum, header-max-length, subject-case — enable/warn/disable per rule
topic::convcommits::commitlint::scope-enum # scope-enum rule: enforce allowed scope vocabulary — prevents drift
```

---

## Tooling — commitizen

```
topic::convcommits::commitizen::what      # commitizen (cz-cli): interactive CLI prompt that builds a conformant commit message
topic::convcommits::commitizen::cz-git    # cz-git adapter: customisable, fast, integrates with commitlint config
topic::convcommits::commitizen::cz-conventional # cz-conventional-changelog: default adapter; prompts for type, scope, description, breaking
topic::convcommits::commitizen::workflow  # git cz (or cz) instead of git commit — prompts guide the developer step by step
topic::convcommits::commitizen::vs-commitlint # commitizen: guides at write time; commitlint: validates after writing — complementary
```

---

## Tooling — Release Automation

```
topic::convcommits::release::semantic-release # semantic-release: fully automated; analyses commits, bumps version, publishes, tags, generates changelog
topic::convcommits::release::release-please   # release-please (Google): opens a PR with bumped version and changelog; human merges to release
topic::convcommits::release::standard-version # standard-version: local CLI; bumps package.json version, generates changelog, creates tag
topic::convcommits::release::changelog-gen    # conventional-changelog-cli: generate changelog only, no version bump — use standalone
topic::convcommits::release::ci-integration   # release automation runs in CI on merge to main/master — no human version decisions
topic::convcommits::release::tag-format       # tags: v1.2.3 by convention; some tools emit 1.2.3 — configure consistently
topic::convcommits::release::dry-run          # dry-run mode: preview next version and changelog without committing or publishing
```

---

## Team Adoption

```
topic::convcommits::adopt::contributing   # document type/scope vocabulary in CONTRIBUTING.md — canonical reference for the team
topic::convcommits::adopt::hook-early     # add commitlint + husky on day one — easier than retrofitting after bad habits form
topic::convcommits::adopt::pr-title       # squash-merge workflow: PR title becomes commit message — enforce Conventional Commits on PR titles
topic::convcommits::adopt::squash-vs-merge # squash: one clean commit per PR; merge commit: preserves full feature branch history
topic::convcommits::adopt::rebase-workflow # rebase workflow: all commits on branch must conform — requires more discipline but richer history
topic::convcommits::adopt::retrofit       # retrofitting on existing repos: establish a "from this commit forward" baseline; don't rewrite history
topic::convcommits::adopt::monorepo       # monorepos: use scope to identify package — feat(ui): or fix(api):; tools like Nx integrate natively
topic::convcommits::adopt::vs-free-form   # structured messages take more time per commit; the investment pays off at changelog/release time
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Conventional Commits

Conventional Commits decks over-produce `bloom::remember` cards on the type vocabulary and the SemVer mapping, and
under-produce the levels that matter in daily use. Breaking changes need `bloom::understand` (`!` versus the `BREAKING
CHANGE:` footer) and `bloom::apply` (writing a footer that describes the migration path). SemVer needs `bloom::analyze`
(deriving the next version from a list of commits since the last tag). Types need `bloom::evaluate` (choosing between two
plausible types for an ambiguous change), and tooling needs `bloom::evaluate` too (semantic-release versus
release-please). Any card that asks you to write a commit message is `bloom::apply`.

| Level               | Example card                                                                                                                                                            |
|---------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What commit type do you use for a change that restructures code without adding features or fixing bugs?                                                                 |
| `bloom::understand` | Why does a `fix!:` commit trigger a MAJOR version bump rather than a PATCH?                                                                                             |
| `bloom::apply`      | Write a complete Conventional Commit message for a change that adds OAuth2 login, breaks the existing `POST /auth` request format, and closes #88                       |
| `bloom::analyze`    | Given these four commits since v1.3.0 — `feat: add CSV export`, `fix: correct null check`, `chore: update deps`, `feat!: rename report API` — what is the next version? |
| `bloom::evaluate`   | Your team squash-merges all PRs. Should you enforce Conventional Commits on individual commits, PR titles, or both? What are the tradeoffs?                             |
