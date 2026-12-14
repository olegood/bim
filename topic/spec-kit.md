# GitHub Spec Kit Tag Taxonomy

Tag taxonomy for GitHub Spec Kit — the open-source toolkit for Spec-Driven Development — following the
`topic::domain::subdomain` convention from
`ANKI_SYSTEM.md`.

**Root:** `topic::speckit` — all Spec Kit knowledge lives under this single root. Search with `tag:topic::speckit*` to
find every card in the ecosystem.

**Scope:** Covers Spec Kit as a product and as a process: the Spec-Driven Development (SDD) model and the two other
ready-made processes (bug fixing and idea assessment), the `specify` CLI (init, integrations, extensions, presets,
workflows, bundles, catalogs, artifact introspection, the MCP server, self-upgrade), the agent-run `/speckit.*` command
chain from constitution through converge, the artifact set under `specs/<NNN-slug>/` and what belongs in each file, the
constitution and its gates, the template resolution stack and its composition strategies, the bundled `git` / `bug` /
`assess` / `agent-context` / `github` extensions, the YAML workflow engine with its overlays, slots, and step packages,
catalog trust and authentication, feature and project state resolution, monorepo and large-feature strategies, spec
persistence models for brownfield work, upgrade mechanics, and the pitfalls that turn the process into ceremony.
General requirements engineering, agile story practice, and the coding agents themselves are out of scope. Spec Kit
puts a reviewable governance layer (a spec, a plan, and a versioned constitution that gates every plan) between a
prompt and a codebase, which makes it a process-architecture decision whether or not you adopt the tool.

**Version:** Spec Kit 1.5.0 (released 2026-12-09), checked 2026-12-14 against the docs at `github.github.io/spec-kit`,
the `github/spec-kit` README and core command templates, and the CHANGELOG from 0.11 through 1.5.0. Spec Kit reached
1.0.0 on 2026-08-21 and still ships several releases a week. Older material shows the forms it replaced: bare
`/specify`, `/plan`, `/tasks`; `specify init --ai <agent>`; a git repository and feature branch created by `init`; the
active feature read from the checked-out branch; `memory/constitution.md` at the repository root; and
`/speckit.taskstoissues` in core (moved to the `github` extension, removed from core in 1.3.0). Cards on fast-moving
surfaces (flags, command names, defaults) should note the version they describe.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. `topic::speckit::chain::specify` is
justified; `topic::speckit::chain::commands::specify` is not.

**Related files:**

None.

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Installation and the CLI](#installation-and-the-cli)
- [Project Initialization](#project-initialization)
- [Agent Integrations](#agent-integrations)
- [The Constitution](#the-constitution)
- [The SDD Command Chain](#the-sdd-command-chain)
- [Specification Craft](#specification-craft)
- [Planning and Design Artifacts](#planning-and-design-artifacts)
- [Tasks and Implementation](#tasks-and-implementation)
- [Quality Gates](#quality-gates)
- [Feature Directories and State](#feature-directories-and-state)
- [Extensions](#extensions)
- [Presets and Template Resolution](#presets-and-template-resolution)
- [Workflows](#workflows)
- [Bundles](#bundles)
- [Catalogs and Authentication](#catalogs-and-authentication)
- [Scripts and Automation](#scripts-and-automation)
- [Git Integration](#git-integration)
- [Monorepos and Large Features](#monorepos-and-large-features)
- [Spec Persistence and Brownfield](#spec-persistence-and-brownfield)
- [Upgrades and Maintenance](#upgrades-and-maintenance)
- [Pitfalls and Anti-Patterns](#pitfalls-and-anti-patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

The mental model layer. Cards here answer "what is Spec Kit" and "why is the process shaped this way."

```
topic::speckit::concepts::what-it-is            # Spec Kit: GitHub's open-source toolkit for Spec-Driven Development — a `specify` CLI plus agent-run `/speckit.*` commands
topic::speckit::concepts::sdd                   # Spec-Driven Development: the specification is the primary artifact and code is its generated expression, not the reverse
topic::speckit::concepts::executable-spec       # "executable specification": precise and complete enough to *generate* a working implementation, not merely guide one
topic::speckit::concepts::what-vs-how           # the spec owns *what* and *why*; the plan owns *how* — collapsing the two is the most common process error
topic::speckit::concepts::multi-step-refinement # SDD is multi-step refinement, not one-shot prompting: each command removes a class of ambiguity before the next runs
topic::speckit::concepts::agent-agnostic        # Spec Kit is a process, not an agent — 40+ integrations render the same commands into whichever coding agent you use
topic::speckit::concepts::two-layers            # two layers: the `specify` CLI (installs and manages files) and the `/speckit.*` slash commands (executed inside the agent)
topic::speckit::concepts::project-is-directory  # a Spec Kit "project" is any directory containing `.specify/` — no global registry, no daemon, no account
topic::speckit::concepts::discovery-vs-delivery # discovery ("is this worth building?" — the assess extension) sits in front of delivery ("how do we build it?" — the core chain)
topic::speckit::concepts::three-processes       # three ready-made processes, each an independent entry point: SDD (core), bug fixing (`bug` extension), idea assessment (`assess` extension)
topic::speckit::concepts::primitives            # the primitives behind any process: integration (agent), extension (new commands), preset (changed templates), workflow (automation), step, bundle, catalog
topic::speckit::concepts::three-modes           # three usage modes: 0-to-1 greenfield, creative exploration (parallel implementations from one spec), iterative brownfield enhancement
topic::speckit::concepts::context-budget        # much of the process exists to keep each agent run inside its context window — scope control is a first-class concern, not a workaround
topic::speckit::concepts::not-a-framework       # Spec Kit ships Markdown templates and shell scripts, not a runtime — nothing it produces is imported or linked by your application
topic::speckit::concepts::vs-vibe-coding        # vs vibe coding: comparable speed, but with reviewable intent artifacts and a governance layer between the prompt and the merge
topic::speckit::concepts::provenance            # the `specs/` tree is the audit trail — what was asked, what was decided, what was deferred, and why
```

---

## Installation and the CLI

```
topic::speckit::install::uv-tool        # `uv tool install specify-cli` — the recommended persistent install; Python 3.11+, published to PyPI
topic::speckit::install::from-git       # `uv tool install specify-cli --from git+https://github.com/github/spec-kit.git@vX.Y.Z` — pin a release tag, keeping the leading `v`
topic::speckit::install::prerequisites  # Python 3.11+, `uv` or `pipx`, Git only for `git+https` installs or the `git` extension, PowerShell 7+ for `--script ps` (5.1 deprecated in 1.5.0)
topic::speckit::install::uvx-oneshot    # one-time `uvx` run — enough to scaffold a project and look around; awkward as an ongoing setup
topic::speckit::install::pipx           # `pipx install specify-cli` — the non-uv alternative; same CLI, same commands, same isolation model
topic::speckit::install::air-gapped     # air-gapped: `pip download` a wheel bundle on a matching OS/Python, transfer `dist/`, then `pip install --no-index --find-links=./dist`
topic::speckit::install::offline-assets # `specify init` uses bundled assets by default, so scaffolding needs no network — only catalog operations reach out
topic::speckit::cli::check              # `specify check` — verify the CLI-based coding agents present on this machine; offline, and IDE-based agents are skipped
topic::speckit::cli::version            # `specify version` (or `-V`) prints CLI/Python/platform; `specify version --features --json` reports capabilities for scripts and agents
topic::speckit::cli::self-check         # `specify self check` — the command that asks the network whether the installed CLI is behind the latest release
topic::speckit::cli::self-upgrade       # `specify self upgrade` with `--dry-run` / `--tag vX.Y.Z`; `SPECIFY_UPGRADE_TIMEOUT_SECS` caps the installer subprocess
topic::speckit::cli::command-groups     # the CLI is grouped by primitive: `init`, `check`, `version`, `integration`, `extension`, `preset`, `workflow`, `bundle`, `artifact`, `mcp`, `self`
topic::speckit::cli::json-output        # most inspection commands accept `--json` — the machine contract for CI and for agents that must branch on project state
topic::speckit::cli::mcp-server         # `specify mcp` — experimental stdio-only MCP server; read-only tools `specify_version`, `specify_artifact_list`, `specify_artifact_info`, `specify_workflow_list`
```

---

## Project Initialization

```
topic::speckit::init::command            # `specify init <name>` scaffolds a new project; `specify init .` or `--here` initializes the current directory instead
topic::speckit::init::integration-flag   # `--integration <key>` (replaced `--ai`) selects the coding agent (`claude`, `copilot`, `gemini`, …); interactive runs prompt, non-interactive runs fall back to `copilot`
topic::speckit::init::non-interactive    # `--non-interactive` — take documented defaults instead of blocking on an arrow-key picker; required in CI and inside agent harnesses
topic::speckit::init::script-flag        # `--script sh|ps|py` — which flavor of the automation scripts to install: bash/zsh, PowerShell, or Python
topic::speckit::init::force              # `--force` — merge into a non-empty directory without confirmation; also the mechanism for refreshing managed files later
topic::speckit::init::ignore-agent-tools # `--ignore-agent-tools` — skip the check that the chosen agent's CLI is actually installed
topic::speckit::init::preset-flag        # `--preset <id>` — install a preset during initialization rather than as a second step
topic::speckit::init::extension-flag     # `--extension <name|path|url>` (repeatable) installs extensions during init; `--trust-extension-urls` pre-authorizes URL installs in non-interactive runs
topic::speckit::init::allow-symlinks     # `--allow-symlinks` records `allow_symlinks: true` in `.specify/init-options.json`; without it symlinks are denied — only `init` sets the policy
topic::speckit::init::specify-dir        # `.specify/` — the project marker and home of memory, templates, scripts, extension state, and workflow runs
topic::speckit::init::agent-dirs         # the integration also writes agent-native files outside `.specify/` (e.g. `.claude/skills/`, `.github/skills/`, `.github/prompts/`)
topic::speckit::init::managed-gitignore  # init writes a managed `.specify/.gitignore` excluding machine-local state (`feature.json`, extension `local-config.yml`) and sharing the rest
topic::speckit::init::no-git-by-default  # git initialization and feature branches are no longer part of `init` — they come from the opt-in `git` extension
topic::speckit::init::default-env        # `SPECKIT_INTEGRATION_DEFAULT` — change the fallback integration used for the prompt default and non-interactive runs
topic::speckit::init::init-dir-env       # `SPECIFY_INIT_DIR` — point project-scoped commands at another project root without `cd`; a bad path errors rather than silently falling back
```

---

## Agent Integrations

```
topic::speckit::integration::concept             # an integration is the adapter that renders Spec Kit's commands into one agent's native format; exactly one is active per project
topic::speckit::integration::keys                # keys name the agent: `claude`, `copilot`, `codex`, `gemini`, `cursor-agent`, `opencode`, `qwen`, `zed`, `generic`, `none`, and ~30 more
topic::speckit::integration::invocation-forms    # invocation differs by agent and mode: `/speckit.specify` (dotted, the docs' notation), `/speckit-specify` (Copilot skills, Claude), `$speckit-specify` (Codex), `/skill:speckit-specify` (Kimi)
topic::speckit::integration::install             # `specify integration install <key>` — add an integration to a project that already exists
topic::speckit::integration::switch-use          # `specify integration switch <key>` swaps agents; `specify integration use <key>` changes the default among already-installed ones
topic::speckit::integration::status              # `specify integration status [--json]` — what is installed, which is active, and which managed files have local modifications
topic::speckit::integration::upgrade             # `specify integration upgrade [<key>]` — refresh that agent's command files after a CLI upgrade; the supported way to get new commands
topic::speckit::integration::uninstall           # `specify integration uninstall [<key>]` — removes that agent's own files only; shared `.specify/` infrastructure is left in place
topic::speckit::integration::generic             # the `generic` integration plus `--integration-options="--commands-dir …"` supports any agent that reads Markdown command files
topic::speckit::integration::none                # `--integration none` — shared `.specify/` scaffolding only: no agent commands, skills, or hooks; multi-install safe, no coding agent needed
topic::speckit::integration::no-model-invocation # `--integration-options="--no-model-invocation"` (Claude, Copilot, Droid, Vibe) — core skills run only when the user invokes them, and stay out of context
topic::speckit::integration::events              # event-capable integrations write native agent hooks; `--integration-options="--events false"` turns them off; `.specify/integration-events.yml` replaces an event map
topic::speckit::integration::external-adapters   # catalog-installed adapters are Python code: install asks for trust before downloading; `--trust-integration` authorizes reviewed code in automation
topic::speckit::integration::dispatch            # workflow steps run the agent's own CLI (`claude -p …`); `SPECKIT_INTEGRATION_<KEY>_EXECUTABLE` / `_EXTRA_ARGS`; Copilot dispatch adds `--yolo` by default
topic::speckit::integration::multi-install       # several integrations coexist only when declared multi-install safe; otherwise `--force` is required to opt in
topic::speckit::integration::catalog             # `specify integration catalog add|list|remove` — community integrations live in catalogs beyond the built-in set
topic::speckit::integration::scaffold            # `specify integration scaffold <key> --type markdown|skills|toml|yaml` — start an integration for an agent nobody has wired up yet
```

---

## The Constitution

```
topic::speckit::constitution::what-it-is          # `.specify/memory/constitution.md` — the project's non-negotiable principles, which every later phase is evaluated against
topic::speckit::constitution::command             # `/speckit.constitution <principles>` — create or update it; run once up front and again whenever the principles genuinely change
topic::speckit::constitution::seeding             # `init` seeds `constitution.md` once from the resolved `constitution-template` (a preset may supply it) and never overwrites an existing one
topic::speckit::constitution::principles          # principles are named, numbered, and written to be *checkable* — a principle no plan could ever violate is decoration
topic::speckit::constitution::example-articles    # the reference articles: Library-First, CLI Interface, Test-First (non-negotiable), Integration Testing, Simplicity, Anti-Abstraction
topic::speckit::constitution::sections            # beyond principles: an additional-constraints section (stack, security, performance) and a development-workflow / quality-gate section
topic::speckit::constitution::governance          # a Governance section declares that the constitution supersedes other practices and states how amendments are proposed and approved
topic::speckit::constitution::versioning          # the footer carries `Version`, `Ratified`, and `Last Amended` — the constitution is itself a versioned, dated artifact
topic::speckit::constitution::sync-report         # `/speckit.constitution` emits a Sync Impact Report describing what changed and what downstream material it touches
topic::speckit::constitution::runtime-resolution  # the command now edits only its own file; `plan`, `tasks`, and `analyze` read the live constitution on every run instead of a copy
topic::speckit::constitution::pointer-in-template # `plan-template.md` ships the pointer `[Gates determined based on constitution file]`, filled in per run — never a frozen gate list
topic::speckit::constitution::sync-preset         # `specify preset add constitution-sync` — opt back into the old behavior of propagating the constitution into templates
topic::speckit::constitution::per-project         # each `.specify/` has its own constitution and there is no inheritance mechanism — monorepos duplicate or sync it by hand
```

---

## The SDD Command Chain

The commands, in the order they are meant to run. This is the layer to know cold.

```
topic::speckit::chain::order                 # full chain: constitution → specify → clarify → plan → checklist → tasks → analyze → implement → converge
topic::speckit::chain::short-path            # short path for small features: specify → plan → tasks → implement → converge; the gates are what you add for production work
topic::speckit::chain::only-specify-required # only `/speckit.specify` is strictly required before `/speckit.plan` — clarify, checklist, and analyze are opt-in quality gates
topic::speckit::chain::specify               # `/speckit.specify <description>` — turn a natural-language description into `spec.md` inside a new numbered feature directory
topic::speckit::chain::clarify               # `/speckit.clarify [focus]` — up to five targeted questions whose answers are written back into `spec.md`; run it repeatedly on different areas
topic::speckit::chain::plan                  # `/speckit.plan <stack and constraints>` — generate the design artifacts; this is the first command where technology belongs
topic::speckit::chain::checklist             # `/speckit.checklist [focus]` — generate "unit tests for your requirements": is the spec complete, clear, unambiguous, consistent?
topic::speckit::chain::tasks                 # `/speckit.tasks` — derive a dependency-ordered `tasks.md` from spec, plan, data model, and contracts
topic::speckit::chain::analyze               # `/speckit.analyze` — read-only cross-artifact consistency and coverage analysis over spec/plan/tasks; it reports, it never edits
topic::speckit::chain::implement             # `/speckit.implement [scope]` — execute the tasks in dependency order, honoring `[P]` parallel markers
topic::speckit::chain::converge              # `/speckit.converge` — assess the codebase against spec/plan/tasks; append-only, its sole possible write is new tasks in `tasks.md`
topic::speckit::chain::converge-loop         # converge → implement → converge until it reports converged; each pass finds fewer gaps than the last
topic::speckit::chain::taskstoissues         # `/speckit.taskstoissues` — tasks to GitHub issues; deprecated in 1.1.3, removed from core in 1.3.0, now `/speckit.github.taskstoissues` in the `github` extension
topic::speckit::chain::fix-at-source         # when a gate flags a problem, fix it in the artifact that owns it and re-run — patching the downstream file guarantees the drift returns
```

---

## Specification Craft

What actually goes in `spec.md`. The highest-leverage section in the taxonomy.

```
topic::speckit::spec::file                    # `specs/<NNN-slug>/spec.md` — mandatory sections: User Scenarios & Testing, Requirements, Success Criteria
topic::speckit::spec::no-stack                # the spec must not name a language, framework, or database — that omission is what lets the stack change without rewriting intent
topic::speckit::spec::user-stories            # user stories are prioritized journeys (P1, P2, P3…), each independently testable, deployable, and demonstrable
topic::speckit::spec::mvp-slice               # P1 is the MVP: implementing only that one story must still leave something that delivers value on its own
topic::speckit::spec::independent-test        # every story carries an explicit "Independent Test" line stating how to verify it without the others
topic::speckit::spec::acceptance-scenarios    # acceptance scenarios in Given/When/Then form — the concrete, checkable behavior behind an abstract story
topic::speckit::spec::functional-requirements # `FR-001`, `FR-002`, … written as "System MUST …"; stable ids that tasks, checklists, and analysis all trace back to
topic::speckit::spec::success-criteria        # `SC-001`, … measurable and technology-agnostic outcomes ("account creation under 2 minutes"), never implementation targets
topic::speckit::spec::key-entities            # Key Entities describe data conceptually — what it represents and how it relates — with no schemas, types, or storage decisions
topic::speckit::spec::edge-cases              # an explicit Edge Cases section forces boundary and error behavior to be decided in the spec instead of improvised in code
topic::speckit::spec::assumptions             # the Assumptions section records defaults chosen where the description was silent — the place scope quietly leaks if unread
topic::speckit::spec::needs-clarification     # `[NEEDS CLARIFICATION: specific question]` — the marker that forces an ambiguity to be named rather than guessed
topic::speckit::spec::clear-before-plan       # clarification markers should be resolved before planning; designing on top of ambiguity is the expensive version of the mistake
topic::speckit::spec::requirements-checklist  # `checklists/requirements.md` — the built-in spec-quality checklist created by `/speckit.specify` and re-evaluated by `/speckit.clarify`
```

---

## Planning and Design Artifacts

```
topic::speckit::plan::file                   # `plan.md` — technical context, constitution gates, chosen project structure, and the rationale behind each decision
topic::speckit::plan::technical-context      # Technical Context fields: language/version, primary dependencies, storage, testing, target platform, project type, performance, constraints, scale
topic::speckit::plan::needs-clarification    # an unknown Technical Context field is written as `NEEDS CLARIFICATION`, not filled with a plausible-looking guess
topic::speckit::plan::constitution-check     # the Constitution Check gate: must pass before Phase 0 research, and must be re-checked after Phase 1 design
topic::speckit::plan::phase-zero             # Phase 0 produces `research.md` — library comparisons, benchmarks, security implications, organizational constraints
topic::speckit::plan::phase-one              # Phase 1 produces `data-model.md`, `contracts/`, and `quickstart.md` — entities, interfaces, and validation scenarios
topic::speckit::plan::contracts              # `contracts/` holds the interface commitments: REST endpoints, event schemas, service contracts — what other code will depend on
topic::speckit::plan::contract-ownership     # one side owns each cross-component contract; consumers pin a published version or keep a read-only synced copy and propose changes at the source
topic::speckit::plan::quickstart             # `quickstart.md` distils the validation scenarios: the shortest path to proving the feature actually works
topic::speckit::plan::structure-decision     # the plan must commit to a concrete source layout (single project / web / mobile+API) with real paths — not leave the template's options in place
topic::speckit::plan::complexity-tracking    # Complexity Tracking: every constitution violation needs a written justification and the simpler alternative that was rejected, with reasons
topic::speckit::plan::simplicity-gate        # the Simplicity gate (≤3 projects, no speculative future-proofing) is where most honest plans first fail
topic::speckit::plan::anti-abstraction-gate  # the Anti-Abstraction gate: use the framework directly, keep one representation of each model, justify every wrapper
topic::speckit::plan::integration-first-gate # the Integration-First gate: contracts defined and contract tests required before implementation, against real dependencies where possible
topic::speckit::plan::tasks-not-here         # `plan.md` never contains the task list — `tasks.md` is Phase 2 output and is created only by `/speckit.tasks`
```

---

## Tasks and Implementation

```
topic::speckit::tasks::file                    # `tasks.md` — the dependency-ordered work breakdown derived from plan, spec, data model, and contracts
topic::speckit::tasks::format                  # task line format `[ID] [P?] [Story] Description`, with an exact file path in every description
topic::speckit::tasks::parallel-marker         # `[P]` marks tasks touching different files with no dependency between them — the ones safe to run concurrently
topic::speckit::tasks::story-tag               # `[US1]`, `[US2]` bind each task to the user story it serves, so one story can be driven to completion end to end
topic::speckit::tasks::field-citations         # `data-model.md` is canonical for field constraints: tasks cite `Entity.field` instead of copying the rule, and `/speckit.analyze` flags uncited fields
topic::speckit::tasks::phases                  # phase order: Setup → Foundational (blocking) → one phase per user story in priority order → Polish (cross-cutting)
topic::speckit::tasks::foundational-gate       # no user-story phase may begin until Foundational is complete — the one genuinely hard barrier in the task list
topic::speckit::tasks::checkpoints             # each story phase ends with a Checkpoint stating that the story should now be fully functional and independently testable
topic::speckit::tasks::tests-optional          # test tasks are generated only when the spec asked for them, and they live inside the story's own phase rather than a separate test phase
topic::speckit::tasks::completion-markers      # `/speckit.implement` marks finished tasks `[X]`, which is exactly what lets the next invocation resume where the last one stopped
topic::speckit::implement::phased              # for a large feature, scope each run ("only Setup and Foundational, then stop and report") and verify the result before continuing
topic::speckit::implement::subagents           # instruct `/speckit.implement` to delegate `[P]` tasks to sub-agents so each gets one task's context instead of the whole feature's
topic::speckit::implement::checklist-gate      # before executing, `/speckit.implement` counts unchecked checklist items and asks before proceeding — it never edits a marker
topic::speckit::implement::context-degradation # the signature failure is context exhaustion mid-run: the agent starts ignoring tasks or hallucinating right around compaction
```

---

## Quality Gates

```
topic::speckit::gates::why                       # clarify, checklist, and analyze exist to make ambiguity visible while fixing it is still cheap — before code exists
topic::speckit::gates::clarify-limit             # `/speckit.clarify` asks at most five questions per run by design — run it several times, each targeting a different area
topic::speckit::gates::clarify-coverage          # clarify ends with a coverage table — Resolved, Deferred, Clear, Outstanding — and what is Deferred or Outstanding decides: plan now, or clarify again
topic::speckit::gates::checklist-purpose         # a custom checklist tests the *requirements*, not the code: "are drag-and-drop rules defined for every column?"
topic::speckit::gates::checklist-ownership       # custom checklists are reviewer-owned: `[x]` means a human judged the requirement quality satisfied, not that the agent finished something
topic::speckit::gates::checklist-vs-requirements # `checklists/requirements.md` (built-in, agent-maintained) is a different artifact with a different lifecycle from custom `/speckit.checklist` output
topic::speckit::gates::analyze-readonly          # `/speckit.analyze` is strictly read-only: it produces a report and may suggest remediations for you to approve, but edits nothing
topic::speckit::gates::analyze-findings          # typical findings: a task with no matching requirement, a plan choice contradicting the spec, a requirement no task covers, an unresolved ambiguity
topic::speckit::gates::analyze-twice             # run analyze before implementing, and optionally again afterwards as a cheap post-implementation review
topic::speckit::gates::converge-outcomes         # converge resolves to exactly two outcomes: converged (`tasks.md` byte-for-byte unchanged) or N tasks appended under a Convergence section
```

---

## Feature Directories and State

```
topic::speckit::feature::directory             # one directory per feature under `specs/` (e.g. `specs/001-photo-albums/`) holding every artifact for that feature
topic::speckit::feature::numbering             # features are numbered sequentially (`001-`, `002-`) with a semantic slug derived from the description
topic::speckit::feature::active-pointer        # the active feature is recorded in `.specify/feature.json`, not inferred from the checked-out branch — `git checkout` alone does not switch it
topic::speckit::feature::feature-directory-env # `SPECIFY_FEATURE_DIRECTORY` overrides the active feature directory and takes precedence over `feature.json`
topic::speckit::feature::feature-env           # `SPECIFY_FEATURE=001-photo-albums` overrides only the feature *label* the helpers report — it never selects the directory; use `SPECIFY_FEATURE_DIRECTORY` or `feature.json`
topic::speckit::feature::no-persist-env        # `SPECIFY_FEATURE_NO_PERSIST=1` stops the scripts writing `feature.json` — for several agents on one checkout, each with its own feature directory
topic::speckit::feature::two-axes              # two independent axes: `SPECIFY_INIT_DIR` selects the project, `SPECIFY_FEATURE_DIRECTORY` selects the feature inside it
topic::speckit::feature::gitignored-state      # `feature.json` is machine-local and gitignored — it is a per-checkout pointer, never shared team state
topic::speckit::feature::specs-not-managed     # `specs/` belongs to you: it is not part of the template package and is never overwritten by a re-init
topic::speckit::feature::artifact-set          # the full set: `spec.md`, `plan.md`, `research.md`, `data-model.md`, `quickstart.md`, `contracts/`, `tasks.md`, `checklists/`
topic::speckit::feature::traceability          # the traceability chain: user story → `FR-xxx` → task id → commit; each layer names the one above it
```

---

## Extensions

```
topic::speckit::extension::concept        # extensions add capabilities — new `/speckit.*` commands, templates, scripts, and lifecycle hooks; several can be installed at once
topic::speckit::extension::add-remove     # `specify extension add <name>` / `remove <name>`, with `--dev <path>` and `--from <url>` for local development and out-of-catalog sources
topic::speckit::extension::bundled        # five bundled, opt-in extensions ship with Spec Kit: `git`, `bug`, `assess`, `agent-context`, and `github` (since 1.0.13)
topic::speckit::extension::bug            # the `bug` extension: `/speckit.bug.assess` → `.fix` → `.test`, one directory per bug under `.specify/bugs/<slug>/`
topic::speckit::extension::bug-roles      # only `/speckit.bug.fix` may edit source; assess and test are read-only and write only their own Markdown report
topic::speckit::extension::bug-verdicts   # `/speckit.bug.test` records `verified`, `partial`, or `failed` — an unexercised reproduction is downgraded to `partial`, never reported as verified
topic::speckit::extension::assess         # the `assess` extension adds the discovery track: intake → research → define → shape → decide, under `.specify/assessments/<slug>/`
topic::speckit::extension::assess-funnel  # assessment is a funnel — killing an idea with a documented reason is a successful outcome; only a `go` verdict hands off to `/speckit.specify`
topic::speckit::extension::agent-context  # the `agent-context` extension keeps agent instruction files (CLAUDE.md, copilot-instructions.md) in sync with the current plan
topic::speckit::extension::github         # the `github` extension: `/speckit.github.taskstoissues` turns `tasks.md` into GitHub issues; needs the `origin` remote and the GitHub MCP server
topic::speckit::extension::hooks          # extensions register hooks on `before_*` / `after_*` events of core commands; `optional: true` prompts first, `optional: false` runs automatically
topic::speckit::extension::hooks-config   # hook state lives in `.specify/extensions.yml`: `extension`, `command`, `enabled`, `optional`, `priority`, `prompt`, `description`, `condition`
topic::speckit::extension::runtime-events # `events:` in `extension.yml` reacts to the agent's lifecycle (`session_start`, `pre_tool_use`, `stop`, …) by running a script — unlike a hook, no prompt
topic::speckit::extension::priority       # `--priority <N>` and `set-priority` decide who wins when two extensions provide the same file — lower numbers take precedence
topic::speckit::extension::enable-disable # `specify extension enable|disable <name>` — turn one off without losing its configuration or reinstalling it
topic::speckit::extension::catalog-trust  # extension and preset catalogs are discovery-only when added; `--install-allowed` marks one a trusted install source — never grant it to an unvetted public catalog
topic::speckit::extension::manifest       # `extension.yml`: `requires.speckit_version` and `tools`, `provides.commands` / `templates` / `scripts`, `hooks`, `events`; `.extensionignore` drops dev files
topic::speckit::extension::command-tokens # `__SPECKIT_COMMAND_<NAME>__` in a command body renders another command in the agent's form: `__SPECKIT_COMMAND_BUG_FIX__` → `/speckit-bug-fix`
```

---

## Presets and Template Resolution

```
topic::speckit::preset::concept                      # a preset overrides command, template, and script files without adding capabilities — the mechanism for house style and domain terminology
topic::speckit::preset::vs-extension                 # extensions add behavior; presets change behavior that already exists — extend with one, standardize with the other
topic::speckit::preset::stacking                     # several presets stack via `--priority`, lower numbers winning — how org, team, and project layers compose
topic::speckit::preset::composition-strategies       # `strategy: replace | prepend | append | wrap` per provided file — scripts allow only `replace` and `wrap`; composing needs a lower `replace` base
topic::speckit::preset::replace-section              # `strategy: replace-section` with `selector: requirements` swaps one heading's body; exactly one heading must match, or composition fails
topic::speckit::preset::bundled                      # bundled presets include `lean` (shorter core commands) and `constitution-sync` (restores propagation into templates)
topic::speckit::preset::resolve                      # `specify preset resolve <name>` prints which file actually wins for a given name — the debugging command for a stacked setup
topic::speckit::preset::enable-disable               # `specify preset enable|disable|remove <id>` — disabling keeps the install and its config, removing deletes it
topic::speckit::preset::update                       # `specify preset update <id>` removes, then reinstalls and re-enables the preset — destructive if the reinstall fails; it takes no `--version`
topic::speckit::preset::manifest                     # `preset.yml`: `requires.speckit_version`, extension dependencies, `provides.templates` entries (`type`, `name`, `file`, `strategy`); `.presetignore`
topic::speckit::resolution::stack                    # resolution order: project overrides → presets → extensions → core Spec Kit; the first layer that provides a file wins
topic::speckit::resolution::artifact-inventory       # `specify artifact list --json` / `info <kind:name> --json` — every command, template, script, and hook with its full composition stack
topic::speckit::resolution::overrides-dir            # `.specify/templates/overrides/` — project-local template overrides, the highest-precedence layer
topic::speckit::resolution::templates-dir            # `.specify/templates/` holds the core templates; the agent-facing command files live in the integration's own directory
topic::speckit::resolution::composition-over-editing # Spec Kit governs shared assets by composition, not in-place edits — an edited core file is invisible to the layer that owns it
topic::speckit::resolution::customization-preserved  # a modified managed file diverges from its recorded hash, so a non-forced refresh preserves it; `--force` restores the managed content
```

---

## Workflows

```
topic::speckit::workflow::concept         # a workflow automates a multi-step SDD process in YAML: commands, prompts, shell steps, and human gates in one repeatable sequence
topic::speckit::workflow::run             # `specify workflow run <catalog-id|url|file> -i key=value` — declared inputs are prompted for when not supplied
topic::speckit::workflow::builtin-speckit # the built-in `speckit` workflow: specify → review gate → plan → review gate → tasks → implement
topic::speckit::workflow::bundled         # bundled workflows `speckit` (input `spec`), `bugfix` (`report`), and `assess` (`idea`); `specify workflow add <id>` installs one, `run` starts it
topic::speckit::workflow::step-types      # step types: `command` (default), `prompt`, `shell`, `github`, `init`, `slot`, `gate`, `if`, `switch`, `while`, `do-while`, `fan-out`, `fan-in`, `workflow`
topic::speckit::workflow::slots           # a `slot` step is a named extension point, skipped until an overlay fills it — how a workflow author invites customization
topic::speckit::workflow::composition     # a `workflow` step runs another installed workflow as a private scope of the same run, passing only declared inputs and outputs
topic::speckit::workflow::capture         # `capture: true` on `command` / `prompt` steps keeps stdout and stderr in the step result instead of streaming them (`capture_max_bytes`, 1 MiB)
topic::speckit::workflow::step-settings   # per-step `integration`, `model`, `integration_args`, `reasoning_effort`, `context_size` — an integration that can't translate one fails the step
topic::speckit::workflow::shell-safety    # `strict: true` rejects `{{ }}` in a shell step's `run`; audit every `run` and `env`, including overlays, before running a workflow
topic::speckit::workflow::gate            # a `gate` step pauses for human approval with `options` and `on_reject: abort | retry | skip`
topic::speckit::workflow::verdict-input   # `verdict_input` binds a gate's verdict to a declared input, so a run can be approved non-interactively on resume
topic::speckit::workflow::state           # each run persists `state.json`, `inputs.json`, and `log.jsonl` under `.specify/workflows/runs/<run_id>/`
topic::speckit::workflow::resume          # `specify workflow resume <run_id> [-i key=value]` — continue from the exact step that paused or failed, with corrected inputs merged in
topic::speckit::workflow::status          # run states: `created`, `running`, `completed`, `paused`, `failed`, `aborted`; `specify workflow status [--json]` reports them
topic::speckit::workflow::definition      # `specify workflow definition <run_id> --json` — the frozen definition a run started with, overlays applied; updating the workflow never changes it
topic::speckit::workflow::expressions     # interpolation: `{{ inputs.x }}`, `{{ steps.<id>.output.<field> }}`, `{{ item }}`, `{{ context.run_id }}`, `{{ context.workflow_dir }}`
topic::speckit::workflow::overlays        # overlays under `.specify/workflows/overlays/<id>/*.yml` edit an installed workflow (`insert_after`, `insert_before`, `replace`, `remove`) without touching the installed file
topic::speckit::workflow::custom-steps    # custom step types are Python packages (`specify workflow step add <id> --dev|--from`), listed in step catalogs; loading one runs its code
topic::speckit::workflow::functions       # `specify workflow function add <id>` — Python callables exposed as pipe filters in expressions; loaded before validation, so review them
topic::speckit::workflow::requires        # a workflow declares `requires.speckit_version` and the integrations it supports, so an incompatible project fails fast instead of halfway through
```

---

## Bundles

```
topic::speckit::bundle::concept     # a bundle composes existing extensions, presets, workflows, and steps into one versioned installable stack — it adds no behavior of its own
topic::speckit::bundle::role-based  # a bundle is a curated setup for one role or team — community ones ship tool lifecycles (Jira, Azure DevOps) and governance stacks; the docs' role examples went in 1.3.1
topic::speckit::bundle::first-party # first-party bundles from `builtin://default`: `bugfix` (`bug` extension + `bugfix` workflow) and `assess` (`assess` extension + workflow)
topic::speckit::bundle::install     # `specify bundle install <id|path>` (alias `add`); `specify bundle init <id>` initializes a project and installs the whole stack in one step
topic::speckit::bundle::manifest    # `bundle.yml` declares the pinned component versions; `specify bundle validate` checks every reference before publishing
topic::speckit::bundle::provenance  # installs are recorded with provenance so `bundle update` and `bundle remove` know exactly which files they own
topic::speckit::bundle::build       # `specify bundle build --path . --output dist/` produces the distributable artifact for a catalog
topic::speckit::bundle::catalogs    # `specify bundle catalog add <url> --policy install-allowed|discovery-only` — bundle sources are install-allowed unless restricted, unlike extension and preset catalogs
```

---

## Catalogs and Authentication

Where components come from, and which sources may install them. The trust default differs by family.

```
topic::speckit::catalog::families       # six catalog families, each with `catalog list|add|remove`: integrations, extensions, presets, workflows, workflow steps, bundles
topic::speckit::catalog::default-policy # a source added for integrations, workflows, steps, or bundles may install at once; extension and preset sources start discovery-only
topic::speckit::catalog::vetting        # a catalog listing or install permission is not a code review — maintainers check submissions for form; you review the source
topic::speckit::catalog::exact-version  # `info <id> --versions` lists a component's releases; `add <id> --version <v>` installs that exact release from the winning catalog
topic::speckit::catalog::url-override   # `SPECKIT_CATALOG_URL`, `SPECKIT_PRESET_CATALOG_URL`, … replace a family's whole catalog stack with one install-allowed URL (none for bundles)
topic::speckit::catalog::private        # a private catalog: approved entries as JSON at an internal HTTPS URL, added with `catalog add`, its policy confirmed with `catalog list`
topic::speckit::catalog::authentication # `~/.specify/auth.json` — opt-in per-host credentials (`github`, `azure-devops`, `bitbucket`; `bearer` or `github-cli`); nothing sent unless configured
```

---

## Scripts and Automation

```
topic::speckit::scripts::three-flavours      # every automation script ships three ways — `scripts/bash`, `scripts/powershell`, `scripts/python` — chosen by `--script sh|ps|py`
topic::speckit::scripts::check-prerequisites # `check-prerequisites.sh --json [--require-tasks] [--require-spec] [--include-tasks] [--paths-only]` — how commands locate the feature directory and its available docs
topic::speckit::scripts::create-new-feature  # `create-new-feature.sh [--json] [--short-name N] [--number N] [--timestamp] <description>` — allocate the next feature number and scaffold its directory
topic::speckit::scripts::setup-plan-tasks    # `setup-plan.sh` and `setup-tasks.sh` resolve the right template and prepare the feature directory for those phases
topic::speckit::scripts::resolve-template    # `resolve-template.sh` walks the resolution stack to determine which version of a template actually applies
topic::speckit::scripts::common              # `common.sh` holds shared root and feature resolution — `get_repo_root` in Bash, `Get-RepoRoot` in PowerShell, honoring `SPECIFY_INIT_DIR`
topic::speckit::scripts::frontmatter         # each command template's front matter names the script to run per flavor and the tools the command may use
topic::speckit::scripts::json-contract       # commands consume the scripts' `--json` output — that stable contract is why one command file works across every agent
```

---

## Git Integration

```
topic::speckit::git::extension        # git support is an opt-in extension (`specify extension add git`), not part of `init` — Spec Kit works in a directory with no repository at all
topic::speckit::git::commands         # `/speckit.git.initialize`, `.feature`, `.validate`, `.remote`, `.commit` — repo init, branch creation, naming validation, remote detection, auto-commit
topic::speckit::git::numbering        # `branch_numbering: sequential | timestamp` — `001-feature-name` or `20260319-143022-feature-name`
topic::speckit::git::branch-template  # `branch_template` / `branch_prefix` with `{author}`, `{app}`, `{number}`, `{slug}` tokens for team or monorepo branch namespaces
topic::speckit::git::branch-name-env  # `GIT_BRANCH_NAME` — with the `git` extension, use this exact branch name instead of a generated one (at most 244 UTF-8 bytes)
topic::speckit::git::auto-commit      # per-command auto-commit hooks (`after_specify`, `after_plan`, …) configured in `.specify/extensions/git/git-config.yml`, all disabled by default
topic::speckit::git::commit-style     # `commit_style: fixed | conventional` — canned messages, or a Conventional Commit the agent generates from the diff
topic::speckit::git::branch-not-state # the branch organizes work; it does not select the feature — `.specify/feature.json` still decides what the commands act on
topic::speckit::git::what-to-commit   # commit `specs/` and the shared parts of `.specify/`; the managed `.gitignore` already excludes the machine-local state
topic::speckit::git::review-surface   # the artifact diff is the review surface — a PR that changes behavior should change `spec.md`, not only code
```

---

## Monorepos and Large Features

```
topic::speckit::scale::monorepo-layout         # a monorepo holds several Spec Kit projects, each with its own `.specify/`, `specs/`, constitution, and independent feature numbering
topic::speckit::scale::nearest-specify         # root resolution prefers the nearest `.specify/` over the git toplevel, so commands run inside a member resolve to that member
topic::speckit::scale::init-dir                # `SPECIFY_INIT_DIR=apps/web` targets a member project from the repo root without `cd`; a wrong path errors instead of writing into the wrong project
topic::speckit::scale::shared-branch-namespace # spec directories are per-project but git branches are per-repository — the branch namespace is shared unless you split repos
topic::speckit::scale::scope-per-run           # first remedy for a degrading implement run is scope: "only execute T001–T010, then stop and report progress"
topic::speckit::scale::subagent-delegation     # second remedy is delegation: hand each `[P]` task to a sub-agent so no single context has to hold the whole feature
topic::speckit::scale::spec-of-specs           # last resort is decomposition: a roadmap pass splits an epic into independently specifiable sub-features, each with its own full cycle
topic::speckit::scale::roadmap-artifact        # the roadmap is plain Markdown (`specs/<epic>/roadmap.md` or `ROADMAP.md`): stable id, intent, scope boundary, dependencies, status, sub-spec link
topic::speckit::scale::slice-boundaries        # a good slice is independently testable with an explicit "in / deferred" boundary — sharp boundaries are what keep each sub-spec small
topic::speckit::scale::parallel-worktrees      # build independent slices in parallel using separate worktrees, since active-feature state is per-checkout
topic::speckit::scale::escalation-order        # escalate in order — scope, then sub-agents, then both, then decomposition; each step costs more overhead than the last
```

---

## Spec Persistence and Brownfield

```
topic::speckit::persistence::question              # after requirements change, what happens to `spec.md`, `plan.md`, and `tasks.md`? Spec Kit deliberately refuses to decide for you
topic::speckit::persistence::spec-lifecycle        # the temporal axis: spec-first (discard after coding), spec-anchored (keep for future change), spec-as-source (regenerate everything from it)
topic::speckit::persistence::flow-back             # flow-back: edit whichever artifact the insight lands in, then reconcile the set — fast, but risks silent divergence
topic::speckit::persistence::flow-forward          # flow-forward: completed feature directories are immutable; a change means a new directory — auditability bought with duplication
topic::speckit::persistence::living-spec           # living spec: `spec.md` is the contract and `plan.md`/`tasks.md` are disposable derivations regenerated from it
topic::speckit::persistence::constitution-only     # constitution-only: only the constitution stays in the repo; feature artifacts serve delivery, then retire once enduring knowledge has another home
topic::speckit::persistence::choose-explicitly     # the model is a team convention, not a CLI setting — record the choice in the constitution or onboarding notes or it will not hold
topic::speckit::brownfield::two-loops              # existing projects run two separate maintenance loops: refreshing Spec Kit's managed files, and evolving the feature artifacts
topic::speckit::brownfield::adoption               # adopting in an existing repo: commit a baseline, `specify init --here --force`, review the diff, capture guardrails, then pick a bounded first change
topic::speckit::brownfield::defect-vs-intent       # decide first: a defect against agreed intent, or a change to that intent? The code is evidence, never the source of requirements
topic::speckit::brownfield::protect-before-refresh # before `specify init --here --force`, protect `.specify/memory/constitution.md` and any customized templates or scripts
topic::speckit::brownfield::analyze-first          # after brownfield edits, run `/speckit.analyze` before resuming implementation to catch artifacts that now disagree with each other
topic::speckit::brownfield::no-core-reconcile      # no core command reconciles `spec.md`, `plan.md`, and `tasks.md` — analyze reports the drift; you, or an extension, fix it
```

---

## Upgrades and Maintenance

```
topic::speckit::upgrade::two-parts           # upgrading has two parts: the CLI itself (`specify self upgrade`) and the project's managed files (`integration upgrade`, `extension update`)
topic::speckit::upgrade::integration-upgrade # `specify integration upgrade <key>` for each installed integration — the supported route to new slash commands
topic::speckit::upgrade::stored-options      # `--integration-options` on `integration upgrade` replaces every stored setup option — repeat the ones to keep (`--events false --no-model-invocation`)
topic::speckit::upgrade::extension-update    # `specify extension update [<name>]` — refresh installed extensions after a CLI upgrade
topic::speckit::upgrade::reinit-fallback     # `specify init --here --force --integration <key>` is the fallback refresh; it overwrites managed files, so back up customizations first
topic::speckit::upgrade::what-stays-safe     # `specs/` and files you modified survive a normal refresh; `--refresh-shared-infra` is the flag that deliberately overrides that protection
topic::speckit::upgrade::duplicate-commands  # IDE-based agents can end up with duplicate slash commands after a rename — delete the stale files and restart the IDE
topic::speckit::upgrade::pin-in-ci           # pin the CLI version in CI (`--tag vX.Y.Z`): a tool that ships several releases a week and self-updates is a reproducibility hole
topic::speckit::upgrade::namespace-migration # commands moved from bare `/specify` to the `/speckit.*` namespace — most tutorials and blog posts still show the old form
```

---

## Pitfalls and Anti-Patterns

```
topic::speckit::pitfall::stack-in-spec              # naming the framework in `/speckit.specify` — the technology decision lands in the artifact that was supposed to outlive it
topic::speckit::pitfall::skipping-clarify           # planning on top of unresolved `[NEEDS CLARIFICATION]` markers; the ambiguity comes back as rework during implement
topic::speckit::pitfall::one-shot-implement         # running `/speckit.implement` once on a large feature — it degrades around context compaction and starts ignoring the plan
topic::speckit::pitfall::checklist-self-approval    # letting the agent tick its own custom checklist items; `[x]` is a reviewer's judgment, not a progress bar
topic::speckit::pitfall::checkbox-meaning           # reading a checked custom checklist item as "implemented" — it means the requirement quality was reviewed, nothing more
topic::speckit::pitfall::branch-is-not-feature      # assuming `git checkout` switches the active feature; only `.specify/feature.json` (or its env overrides) does
topic::speckit::pitfall::editing-core-templates     # editing a core template in place instead of using an override or preset — the change is invisible to composition and fragile across upgrades
topic::speckit::pitfall::force-init-overwrite       # running `specify init --here --force` without first protecting the constitution and customized templates and scripts
topic::speckit::pitfall::untrusted-catalog          # marking a public catalog `--install-allowed`: extension and preset catalogs default to discovery-only for exactly this reason
topic::speckit::pitfall::unvetted-workflow          # running a catalog workflow unread: shell steps, overlays, step and function packages all execute code, and Copilot dispatch auto-approves tools
topic::speckit::pitfall::constitution-as-decoration # a constitution of unfalsifiable principles — if no plan could ever fail a gate, the Constitution Check is theater
topic::speckit::pitfall::analyze-patching           # fixing an analyze finding in `tasks.md` instead of in the artifact that caused it; the drift returns on the next regeneration
topic::speckit::pitfall::converge-before-implement  # running `/speckit.converge` before `/speckit.implement` has run against the current `tasks.md`
topic::speckit::pitfall::artifact-drift             # merging code without updating `spec.md` — the artifacts stop being trustworthy and nobody can tell which one to believe
topic::speckit::pitfall::constitution-as-spec-store # under constitution-only, pasting feature requirements into the constitution — it governs principles; feature knowledge needs another home
topic::speckit::pitfall::ceremony-for-trivia        # running the full nine-command chain on a one-line change; the process cost exceeds the ambiguity it removes
topic::speckit::pitfall::decompose-too-early        # reaching for a spec of specs before trying scoped runs and sub-agents — the highest-overhead option chosen first
topic::speckit::pitfall::unpinned-cli               # an unpinned `specify` in CI: a tool that ships several releases a week and changes defaults can break a build in which nothing changed
topic::speckit::pitfall::generated-not-reviewed     # treating generated artifacts as read-only output — nobody reviews the spec, and the agent's assumptions ship unexamined
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Spec Kit

Spec Kit decks fill up with `bloom::remember` cards (which command generates
`tasks.md`? where does the constitution live?) because the command surface is small, ordered, and trivially quizzable.
That is the least valuable half — the chain is printed in the README and you will run it daily anyway. The real gaps sit
at `bloom::understand`, where the *reasons* live: why the spec forbids naming a framework, why `/speckit.analyze` is
read-only, why an agent must not tick its own checklist. And they sit at `bloom::apply`, where the work actually
happens:
writing a P1 story that is genuinely independently testable, turning a vague request into `FR-` statements with no
hidden assumptions, and choosing what a constitution should forbid.

`bloom::analyze` is the diagnosis skill: reading an analyze report and naming which artifact owns each finding, or
explaining why an implement run started hallucinating at task T031. The most underrepresented idea is the **artifact
ownership model** — each fact has exactly one home (intent in `spec.md`, technology in `plan.md`, sequencing in
`tasks.md`, non-negotiables in the constitution), and nearly every process failure is a fact written into the wrong one.
People who keep a "prompt harder" mental model are the ones who patch
`tasks.md` to silence a finding and are surprised when it reappears.

| Level               | Example card type                                                                                                        |
|---------------------|--------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which command is append-only and may only add tasks to `tasks.md`?                                                       |
| `bloom::understand` | Why does `/speckit.specify` forbid naming the tech stack when the team already knows what it will use?                   |
| `bloom::apply`      | Rewrite a one-paragraph feature request as three prioritized user stories with independent tests and `SC-` criteria      |
| `bloom::analyze`    | An `/speckit.analyze` report lists five findings. Assign each to the artifact that owns it and order the fixes           |
| `bloom::evaluate`   | For a team shipping small changes daily, judge whether the full nine-command chain earns its overhead — and where to cut |

The `bloom::analyze` gap is sharpest across `spec::*`, `gates::*`, and
`resolution::*` — requirement ambiguity, gate semantics, and template precedence are where mental models fail silently.
The `bloom::evaluate` gap peaks in
`persistence::*`, `concepts::*`, and `catalog::*`: choosing a spec persistence model, deciding how much process a given
change deserves, and deciding which catalog sources may install code are governance decisions with real reversal
costs.
