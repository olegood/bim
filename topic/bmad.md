# BMad Method Tag Taxonomy

Tag taxonomy for the BMad Method — the open-source, skills-based method for agile AI-driven development — following the
`topic::domain::subdomain` convention from
`ANKI_SYSTEM.md`.

**Root:** `topic::bmad` — all BMad knowledge lives under this single root. Search with `tag:topic::bmad*` to find
every card in the ecosystem.

**Scope:** Covers BMad as a product and as a process: the delivery loop and its right-sizing rule, installation and
the `bmad` hub, the skills-and-agents model and the six named agents, choosing a planning path, the idea and research
skills (brainstorming, Forge Idea, Deep Recon, advanced elicitation), product brief, PRFAQ and PRD, Sofia the Product
Owner and the initiative / epic / story ticket tree, the architecture spine and UX documents, `bmad-build` and its
review-and-triage loop, unattended `bmad-build-auto` runs, standalone and guided review, generated tests, the
evidence-based epic retrospective, project context in `AGENTS.md`, party mode, the TOML customization model, team and
organization adoption, ecosystem modules, the v6 / v7 split and the migration from v6 to v7, and the pitfalls that
turn the method into ceremony. General agile practice, requirements engineering, and the coding agents themselves are out of scope — see related
files. BMad treats AI-assisted delivery as a document-ownership problem (every fact has one writer) with human
attention as the scarce resource, which makes it a process-architecture decision whether or not you adopt the tool.

**Version:** two lines, checked 2026-12-14 against the v7 docs (docs.bmad-method.org), the docs of the `V6.12`
branch, and the v6.12.0–v7.2.1 release notes on GitHub. **v7** (7.0.0 on 2026-11-29; 7.2.1 of 2026-12-07 is current)
is the line new work lands on. **v6** means **v6.12**, the last v6 line: bug fixes only, on the `V6.12` branch,
installed with `npx bmad-method@6 install`. Older versions are out of scope. How the map tells the two apart: a leaf
with no version mark holds what both lines share, and its comment names the v6 and the v7 detail where they differ;
`legacy::v6-*` holds what only v6.12 has; the bmad Hub, Sofia, the Ticket Tree, and Initiatives are v7 only; and
`migrate::*` covers moving a project from v6 to v7. A card whose answer differs between the lines names "v6.12" or
"v7" on its front.

| v6.12                                                                           | v7                                                                                                         |
|---------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------|
| `npx bmad-method@6 install` (Node.js 20.12+)                                    | `npx bmad-method` (wraps the skills CLI), `npx skills add …`, or a plugin; then `bmad setup` (Node.js 22+) |
| `bmad-help`                                                                     | the `bmad` hub (also runs `setup`, `status`, `migrate method`)                                             |
| two-letter menu codes on agents (`BD`, `PRD`, `CA`)                             | no two-letter codes: skills by name, or word codes such as Sofia's `SPEC`                                  |
| `bmad-prd`, `bmad-product-brief`, `bmad-prfaq`, `bmad-ux`, `bmad-architecture`  | the same documents through the agents and `bmad-facilitate`                                                |
| `bmad-spec` → `SPEC.md` + `stories.yaml`                                        | Sofia (`bmad-agent-po`) → `tickets/tickets.toml`                                                           |
| `bmad-create-epics-and-stories` + `bmad-sprint-planning` → `sprint-status.yaml` | Sofia slices the work; status lives in each plan                                                           |
| `bmad-correct-course` sprint change proposal                                    | Sofia's replan: requirements first, stable ids, dated `Decision:` lines                                    |
| `_bmad-output/implementation-artifacts/`, `specs/spec-<slug>/`                  | `<type>-<slug>/` folders in the active initiative                                                          |
| `bmad-code-review` layer `acceptance-auditor`                                   | thorough-review lens Intent Alignment Auditor                                                              |
| CIS (v0.3.2), TEA pinned at v1.27.2, BMad Builder                               | Creative, current TEA, Toolsmith; Founder is new                                                           |

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. `topic::bmad::build::triage` is
justified; `topic::bmad::build::review::triage` is not.

**Related files:**

None.

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Versions](#versions)
- [Installation and Setup](#installation-and-setup)
- [The bmad Hub](#the-bmad-hub)
- [Skills Model](#skills-model)
- [Agents](#agents)
- [Choosing a Planning Path](#choosing-a-planning-path)
- [Ideas and Research](#ideas-and-research)
- [Brief, PRFAQ, and PRD](#brief-prfaq-and-prd)
- [Sofia the Product Owner](#sofia-the-product-owner)
- [The Ticket Tree](#the-ticket-tree)
- [Initiatives and the Store](#initiatives-and-the-store)
- [Architecture Spine and UX](#architecture-spine-and-ux)
- [Build](#build)
- [Build Auto and Loops](#build-auto-and-loops)
- [Review](#review)
- [Testing](#testing)
- [Retrospective](#retrospective)
- [Project Context](#project-context)
- [Party Mode](#party-mode)
- [Customization](#customization)
- [Working Inside an Organization](#working-inside-an-organization)
- [Modules](#modules)
- [v6.12 Only](#v612-only)
- [Migrating from v6 to v7](#migrating-from-v6-to-v7)
- [Pitfalls and Anti-Patterns](#pitfalls-and-anti-patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

The mental model layer. Cards here answer "what is BMad" and "why is the process shaped this way."

```
topic::bmad::concepts::what-it-is           # BMad Method: open-source (MIT) method plus skill set that turns an idea or change request into working software through named agents and workflow skills inside your coding tool
topic::bmad::concepts::name                 # BMAD began as "Breakthrough Method for Agile AI-Driven Development", was rebranded "Build More Architect Dreams", and now pitches itself as agile AiDD
topic::bmad::concepts::aidd                 # AI-driven development (AiDD) covers the whole effort, not only code: what to build, how it holds together, and how it changes as you learn
topic::bmad::concepts::right-sized          # the process sizes itself to the work — trivial edit directly, small change straight to Build, bigger work gets more planning
topic::bmad::concepts::delivery-loop        # the delivery loop: Clarify (vague notion) → Plan (big clear idea) → Build and verify (small change) → Learn and adjust → back to Plan
topic::bmad::concepts::same-unit            # every path reuses one implementation unit — the Build session; larger work adds shared context around it and repeats it
topic::bmad::concepts::session-unit         # one Build session ≈ one goal, roughly 500 changed lines (tests excluded) in a small handful of files
topic::bmad::concepts::not-stages           # planning tools are independent, not stages — pick the ones the gap calls for, in any order, and condense what they produce
topic::bmad::concepts::thinking-vs-building # thinking skills (explore, research, challenge, record) are usable without ever asking BMad to write code
topic::bmad::concepts::durable-context      # each document becomes context for the next; decisions stay explicit and carry forward instead of being re-explained in every chat
topic::bmad::concepts::one-writer           # every document has exactly one skill that writes it and one owner — the property that keeps PRD, spine, and tickets agreeing
topic::bmad::concepts::attention-economics  # human attention is the bottleneck: "ten seconds of your attention cost more than ten minutes of inference"
topic::bmad::concepts::evidence-over-memory # skills read evidence — code, git history, plans — rather than recollection; findings and claims carry source references
topic::bmad::concepts::code-is-truth        # in an existing codebase the source is the primary knowledge; prose restating it adds contradiction and context bloat
topic::bmad::concepts::free-open            # free and open source, no paywalled workflows or gated community; official modules extend the core
```

---

## Versions

```
topic::bmad::versions::v6-0              # v6.0 (early 2026) opened the v6 line: the `_bmad/` folder, the BMM module, and the phase framing that v6.12 still uses
topic::bmad::versions::v6-11-build       # within the v6 line Quick Dev became `bmad-build`, the one official implementation path; v7 dropped the old name
topic::bmad::versions::v6-12-stable      # v6 = v6.12, the last v6 line: bug fixes only, on the `V6.12` branch, installed with `npx bmad-method@6 install`
topic::bmad::versions::v7                # v7 (7.0.0, Nov 2026; 7.2.1 current): rebuilt on Agent Skills — the `bmad` hub, Sofia, the ticket tree, `bmad-facilitate`; plain `npx bmad-method` installs it
topic::bmad::versions::migrate           # `bmad migrate method`, run by the hub after `bmad setup`, moves a v6.12 project onto the v7 layout — steps and traps under `migrate::*`
topic::bmad::versions::forwarders        # v6.12 keeps forwarding shims for renamed skills (`bmad-create-prd`, `bmad-market-research`, `bmad-checkpoint-preview`); v7 removed every v6 shim
topic::bmad::versions::shims-opt-in      # v6.12 fresh installs get the deprecated shims only with `--shims`
topic::bmad::versions::stable-vs-preview # stay on v6.12 or move to v7: v6.12 gets only bug fixes; new skills and modules land on v7, and moving rewrites the planning layout
```

---

## Installation and Setup

```
topic::bmad::install::npm-installer      # `npx bmad-method` — v7: wraps the skills CLI (`install -m method -t claude-code -y` headless); v6.12: `npx bmad-method@6 install`
topic::bmad::install::skills-cli         # v7: `npx skills add bmad-code-org/BMAD-METHOD/skills/core-tools --skill '*'`, then `…/skills/method`; Core Tools goes into every install
topic::bmad::install::selective          # a selective v7 install must include `bmad` plus the module records `bmod-core-tools` and `bmod-method` for the skills you choose
topic::bmad::install::plugin-marketplace # v7: `/plugin marketplace add bmad-code-org/bmad-plugins` in Claude Code, then `bmad-core-tools` plus modules (`bmad-method`, `bmad-tea`, `bmad-loop`, …)
topic::bmad::install::one-method         # use one installation method per skill — the skills CLI plus a marketplace install yields duplicate commands
topic::bmad::install::uv-required        # uv: v7 needs it (Python 3.11+) for `bmad setup` and every helper script; in v6.12 only Build and Build Auto need it, and a missing uv is a warning
topic::bmad::install::setup              # v7: after installing skills, run `bmad setup` in chat — it installs the shared runtime and module scripts under `_bmad/` and runs any migration
topic::bmad::install::status             # v7: `bmad status` in chat or `npx bmad-method status` in a terminal verifies installation and versions, names missing modules, and says what to run next
topic::bmad::install::update             # update — v7: `bmad setup` again or `npx bmad-method update` (new config questions, renamed overrides moved, retired skills offered for deletion); v6.12: rerun the installer
topic::bmad::install::skills-dirs        # skills land per tool: `.claude/skills/` (Claude Code), `.agents/skills/` (Cursor, Codex, Windsurf, most others), `.cline/skills/`, `.agent/skills/` (Antigravity)
topic::bmad::install::output-folder      # documents and tickets go to `_bmad-output/` by default (`output_folder`); v7 puts them inside the active initiative's folder, v6.12 into its artifact folders
topic::bmad::install::bmad-dir           # `_bmad/` holds shared config and scripts, `_bmad/custom/` the overrides that survive every update; since v7.1 everything is project-local (`~/.bmad/` is gone)
topic::bmad::install::workspace-root     # for work spanning repositories, install at the workspace root so one session reaches the output folder and every repo
topic::bmad::install::security-scan      # scanner risk ratings flag deliberate behavior — uv scripts, custom activation steps, reading tickets and PR text — so add only trusted customizations
topic::bmad::install::stale-skills       # v6.12's installer never deletes old skill directories; v7 setup offers to delete the retired skills each module lists in `retired.toml`
topic::bmad::install::restart            # some tools need a restart, window reload, or a settings toggle before newly installed skills appear
```

---

## The bmad Hub

v7 only; v6.12 has `bmad-help` in its place.

```
topic::bmad::hub::bmad              # `bmad` — the hub: answers questions from the installed modules and recommends the next skill, in priority order, with its command
topic::bmad::hub::reads-state       # it reads the active initiative and the `<type>-<slug>/` folders already written to decide what comes next
topic::bmad::hub::commands          # the hub also runs `bmad setup`, `bmad status`, `bmad migrate method`, adds and removes modules, and shows, switches, creates, or clears the active initiative
topic::bmad::hub::when-unsure       # "when unsure, ask `bmad`" is the documented answer to "how much planning does this change need?"
topic::bmad::hub::bmad-help         # `bmad-help` — the v6.12 guide: inspects artifacts and installed modules and lists next steps in priority order; v7 renamed it `bmad`
topic::bmad::hub::invocation-prefix # plain `bmad` works everywhere; some platforms also accept `/bmad` or `$bmad`
```

---

## Skills Model

```
topic::bmad::skills::what-it-is     # a skill is a named command placed in your AI tool — one directory holding `SKILL.md`, and the directory name is the skill name
topic::bmad::skills::three-kinds    # a skill does one of three things: loads an agent persona, runs a multi-step workflow, or runs a single task
topic::bmad::skills::menu-triggers  # two ways in: invoke a skill directly, or load an agent and pick from its menu — two-letter codes in v6.12 (`BD`), word codes in v7 (`SPEC`)
topic::bmad::skills::codes-scoped   # menu codes are scoped to their agent: in v6.12 `CR` is a competitive teardown for Mary and a code review for Amelia
topic::bmad::skills::core-module    # v7 Core Tools, usable in any project with no agent: `bmad`, advanced-elicitation, review, customize, brainstorming, deep-recon, forge-idea, facilitate, party-mode, shard-pro, ingest
topic::bmad::skills::facilitate     # `bmad-facilitate` (v7): agents run their document work — PRD, brief, PRFAQ, UX, architecture — through it, replacing v6.12's `bmad-prd`, `bmad-ux`, `bmad-architecture`, …
topic::bmad::skills::method-module  # BMM: v7 = six agents plus project-context, build, build-auto, code-review, walkthrough, qa-generate-e2e-tests, retrospective; v6.12 = five agents plus planning and sprint skills
topic::bmad::skills::naming         # every skill uses the `bmad-` prefix: `bmad-agent-*` for personas, descriptive names for workflows (`bmad-prd`, `bmad-build`)
topic::bmad::skills::fresh-chat     # start each workflow in a fresh chat — reusing a session from another workflow mixes contexts and confuses the run
topic::bmad::skills::step-files     # workflows ship as a `workflow.md` plus sequenced step files (`step-01-…md`) loaded progressively, not all at once
topic::bmad::skills::customize-toml # every customizable skill ships a `customize.toml` — the schema of what can be overridden
topic::bmad::skills::bmod           # v7: `bmod.toml` is a skill's module record; a module's `retired.toml` lets setup clean up renamed and removed skills
topic::bmad::skills::subagents      # Build, Build Auto, code review, and recon work best where subagents can spawn; without them lenses run serially or in the main session
```

---

## Agents

```
topic::bmad::agent::roster             # v7 BMM agents: Mary (Analyst), John (PM), Sofia (PO), Winston (Architect), Amelia (Developer), Sally (UX Designer); v6.12 has the same five without Sofia
topic::bmad::agent::analyst            # Mary (`bmad-agent-analyst`): brainstorming, research, tech selection, competitive teardown, user voice, brief, PRFAQ, project context; v6.12 codes `BP` `MR` `DR` `TR` `TS` `CR` `UV` `CB` `WB` `PC`
topic::bmad::agent::pm                 # John (`bmad-agent-pm`): the PRD — create, update, validate; v6.12 adds `CE` epics and stories, `IR` readiness, `CC` correct course, which Sofia took over in v7
topic::bmad::agent::po                 # Sofia (`bmad-agent-po`, v7, was `bmad-ticket`): writes ticket requirements and slices work; menu codes such as `SPEC` and `BOARD`
topic::bmad::agent::architect          # Winston (`bmad-agent-architect`): the architecture spine; v6.12 codes `CA` and `IR` (readiness)
topic::bmad::agent::dev                # Amelia (`bmad-agent-dev`): build, QA test generation, code review, epic retrospective; v6.12 codes `BD` `QA` `CR` `SP` `ER`, v7 `TESTS` among others
topic::bmad::agent::ux                 # Sally (`bmad-agent-ux-designer`): UX design; v6.12 code `CU`
topic::bmad::agent::identity-vs-custom # an agent = a fixed identity (name, title, domain) plus a customizable layer (role, style, principles, icon, menu, facts, hooks)
topic::bmad::agent::name-readonly      # `agent.name` and `agent.title` are read-only metadata — a differently named agent means copying the skill as a custom skill
topic::bmad::agent::paige              # Paige the Technical Writer is on hiatus; her project-context job moved to `bmad-project-context` (Mary's `PC` code)
topic::bmad::agent::legacy-roster      # retired agents older material still names: Bob (Scrum Master), Quinn (QA), Barry (Quick Flow solo dev), the tech writer — none in v6.12's five, all removed in v7
topic::bmad::agent::murat              # Murat — Master Test Architect and quality advisor of the separate TEA module
topic::bmad::agent::smithy             # Smithy (`bmad-toolsmith`) — the Toolsmith agent that builds skills, agents, and modules
```

---

## Choosing a Planning Path

```
topic::bmad::path::key-question   # one question decides the path: is the intent already well defined? Yes → Build, or plan with Sofia (v7) / `bmad-spec` (v6.12); no → explore, research, or document first
topic::bmad::path::well-defined   # a well-defined intent says what must be true when done, what must not change, and what is out of scope — buildable by someone else without guessing
topic::bmad::path::four-paths     # four nested paths: edit directly → one Build → a Build per story across an epic → epic paths across a project (same in v6.12 and v7)
topic::bmad::path::epic-size      # an epic is one coherent outcome that needs several Build sessions
topic::bmad::path::project-size   # a project spans several epics or roughly 20+ Build sessions — the full flow
topic::bmad::path::risk-signals   # scope is only one signal; add planning for high risk, unclear requirements, broad architectural reach, cross-system effects, or coordination
topic::bmad::path::input-ceiling  # planning input tops out at a few tens of thousands of tokens (~40 pages) — beyond that parts silently drop, so condense first
topic::bmad::path::prd-when       # a PRD is needed only when more than one person must agree on what the product is, or more than one epic must not diverge
topic::bmad::path::skip-bmad      # an obvious low-risk edit you will review yourself needs no BMad; if a bug could escape to production, Build is likely worth it
topic::bmad::path::attended-first # build foundational and risky stories attended — they set the patterns later stories copy; automate only after decisions stabilize
topic::bmad::path::v6-phases      # v6 framing: analysis, planning, and solutioning before any code, then implementation — the phases v6.12 material still uses
```

---

## Ideas and Research

```
topic::bmad::explore::brainstorming      # `bmad-brainstorming`: facilitated session aiming past 100 ideas, shifting creative domain to avoid clustering; `brainstorm.html` + `brainstorm-<topic>.md`
topic::bmad::explore::brainstorm-stances # three stances: Facilitator (never supplies ideas), Creative Partner (trades ideas with you), Ideate for me (runs the session itself)
topic::bmad::explore::forge-idea         # `bmad-forge-idea`: pressure-tests a half-formed idea one question at a time, with persona voices, until it hardens or dies
topic::bmad::explore::forge-outcomes     # a forge ends Hardened (`forge-<slug>.md`), Killed (the report says why), or Clearer (nothing to hand off) — all three are valid
topic::bmad::explore::forge-moves        # steer with "attack this", "defend this", "switch roles"; each turn pairs an installed persona with one generated for the topic
topic::bmad::explore::let-it-kill        # finding out cheaply that an idea doesn't hold is the win — don't steer the forge toward a yes
topic::bmad::explore::elicitation        # `bmad-advanced-elicitation`: re-examine the latest output through a named method — pre-mortem, first principles, inversion, red/blue team — instead of "try again"
topic::bmad::explore::pre-mortem         # pre-mortem analysis is the recommended first elicitation pick for any spec or plan
topic::bmad::explore::deep-recon         # `bmad-deep-recon`: decision-grade research — the decision shapes questions, sources, and recommendation; output is a cited `research-<topic>.md`
topic::bmad::explore::recon-modes        # three modes: Draft (prompt for your own deep-research tool), Process (file and check a finished report), Run (research here, in session)
topic::bmad::explore::recon-types        # types: `market`, `domain`, `technical`, `competitive`, `user-voice`, `academic-lit`; Explore (default) builds understanding, Select chooses between candidates
topic::bmad::explore::recon-effort       # Run effort `quick` / `standard` / `deep` and verification `normal` / `high` / `max`; one plan gate before it proceeds
topic::bmad::explore::recon-freshness    # every claim carries publisher, date, citation; a figure past its freshness window is history — Refresh re-checks fast-aging claims, Deepen drills one area
topic::bmad::explore::recon-codebase     # codebase recon turns your ask into intent-free factual questions you approve; researchers never see the goal, so they report what the code does, citing file:line
topic::bmad::explore::recon-adr          # when git history shows an unrecorded, hard-to-reverse trade-off, recon proposes an ADR written beside the code it governs
```

---

## Brief, PRFAQ, and PRD

```
topic::bmad::req::brain-dump       # brief, PRD, and UX skills open with a brain dump: tell it everything and point it at any files you have
topic::bmad::req::fast-vs-coaching # Fast path drafts the whole document with `[ASSUMPTION]` tags for you to correct; Coaching path works section by section and pushes back on thin answers
topic::bmad::req::product-brief    # product brief: a one- to two-page account of the concept, rigor calibrated to the stakes; `brief-<slug>.md` + `addendum.md` (v6.12 skill `bmad-product-brief`)
topic::bmad::req::addendum         # `addendum.md` holds depth that belongs later — rejected alternatives, options, technical constraints, sizing — and the PRD reads it
topic::bmad::req::prfaq            # PRFAQ: Amazon's Working Backwards as a challenge — press release first, then the hardest customer and internal questions (v6.12 skill `bmad-prfaq`)
topic::bmad::req::prfaq-stages     # five stages: customer/problem/stakes/concept → press release → customer FAQ → internal FAQ → verdict on concept strength
topic::bmad::req::brief-vs-prfaq   # brief = collaborative discovery; PRFAQ = the harder, customer-first challenge; neither is required before a PRD
topic::bmad::req::prd-intents      # the PRD has three intents: Create (discovery then draft), Update (reconcile a change, conflicts first), Validate (findings, no edits); v6.12 skill `bmad-prd`
topic::bmad::req::prd-content      # a PRD describes capabilities, not implementation: grouped features, FRs under stable IDs, NFRs in their own section; tech choices go to the addendum
topic::bmad::req::prd-what-why     # the PRD answers what and why — how belongs to UX and architecture, and dividing into stories belongs to the Product Owner
topic::bmad::req::prd-entry-points # Coaching-path PRD entry points: Vision + Features (capability-first, internal tools) or Journey-led (consumer products, named protagonist)
topic::bmad::req::length-scales    # PRD length scales with stakes: about two pages for a hobby project, as long as needed for a launch
topic::bmad::req::headless         # `-H` runs PRFAQ (given customer, problem, stakes, concept) or a retrospective unattended
```

---

## Sofia the Product Owner

v7 only; in v6.12 the PM and `bmad-spec` cover this work.

```
topic::bmad::po::role              # Sofia turns intent into tickets a coding agent can build from — she writes requirements; she does not help you figure out what you want
topic::bmad::po::r-ids             # each requirement line has a stable `R<n>` id naming its source: `R1 (FR-2, FR-5)` on an initiative, `R1 (parent R3)` on an epic
topic::bmad::po::sections          # she writes Requirements and Constraints; non-goals go to Boundaries, open questions to Notes, and tables or other docs are named in References
topic::bmad::po::sole-writer       # Sofia is the only writer of Requirements and Constraints — derived from `.memlog.md`, so a hand edit is overwritten on the next run
topic::bmad::po::input-quality     # rich input is extracted without questions; sparse input gets a gap-marked draft or a guided walk; too-thin input is sent to `bmad-prd`
topic::bmad::po::assumptions       # each run ends with `Assumption:` and `Open question:` lines to resolve — read the `R` lines yourself before anything is cut from them
topic::bmad::po::verbs             # her verbs: distill (PRD → requirements), slice (initiative → epics), refine (epic → requirements), incept (epic → ordered stories)
topic::bmad::po::replan            # "this changed, what now": requirements updated first with ids kept stable, stale entries named, epics re-sliced, a dated `Decision:` line recorded
topic::bmad::po::nothing-rewritten # a replan writes no proposal file and never rewrites work already built
topic::bmad::po::source-conflict   # when a source contradicts the code she records a `Source conflict:` line in Notes and offers to log the correction
topic::bmad::po::spec-model        # v7.2 spec model: requirements in EARS patterns and ASD-STE100 wording, checked by `spec_lint.py`; capabilities in a Capabilities Matrix (`CAP-N`)
topic::bmad::po::replaces          # in v7 Sofia replaces `bmad-spec`, `bmad-create-epics-and-stories`, sprint planning and status, implementation readiness, and `bmad-correct-course`
```

---

## The Ticket Tree

v7 only; v6.12 tracks work in `sprint-status.yaml` and `stories.yaml`.

```
topic::bmad::tickets::levels               # altitudes: program → initiative → epic → leaf stories, spikes, and bugs; each program, initiative, or epic file *is* the spec at its level
topic::bmad::tickets::tickets-toml         # each container keeps its breakdown in `tickets/tickets.toml` (`[[initiative]]`, `[[epic]]`, `[[entry]]`) — children in build order, each with a stable id
topic::bmad::tickets::entry-fields         # an entry records what it delivers, its `Verify:` check, what it waits on (`after`), what is still uncertain (`unknown`), and `hitl`
topic::bmad::tickets::no-story-file        # an entry needs no story file to be built — Build writes acceptance criteria at build time, so detail isn't written months early
topic::bmad::tickets::leaf-file            # a story gets its own file only when refined or published to a tracker; from then the file is the truth
topic::bmad::tickets::epic-cut             # an epic is one capability (or tightly coupled pair) delivered and deployed together; a module is an epic only if it is also a deployment boundary
topic::bmad::tickets::touch-point          # a unit the work only consumes or configures gets no epic — it is a touch point named in the initiative's Boundaries
topic::bmad::tickets::thin-epic            # new epics start thin (`refined: false`): outcome, boundaries, done-when — no requirements until refined
topic::bmad::tickets::refine               # refining an epic: Sofia states what is settled and each open point with her pick — settle now, spike first, or leave it to the stories
topic::bmad::tickets::cross-epic-decisions # after epics are agreed she lists decisions several epics must adopt and offers `bmad-architecture`; declined, each becomes an opening-epic story others wait on
topic::bmad::tickets::refactor-sweep       # by default an epic's last entry is a "Refactor sweep" story for cleanup found along the way
topic::bmad::tickets::backlog              # standalone stories and bugs live in `backlog/` without an invented epic ("file a bug: checkout ignores discounts")
topic::bmad::tickets::parent-initiative    # work bigger than one initiative goes under a program (`program-<slug>/`, altitude 0) listing child initiatives — never deeper nesting
topic::bmad::tickets::status-in-plan       # status lives in the build's plan, not the entry: Build stops at `built`, and only you or an orchestrator mark `done`
topic::bmad::tickets::plan-statuses        # plan statuses: `draft`, `ready-for-dev`, `in-progress`, `in-review`, `built`, `done`, `blocked`, `dropped`
topic::bmad::tickets::keep-plans           # keep completed plans — they are the state and evidence later builds, reviews, and retrospectives read
topic::bmad::tickets::trackers             # stores: Repo (default, markdown in the output folder) or publish to GitHub Issues, Jira, Linear, Notion, Trello — markdown stays the working copy
topic::bmad::tickets::no-sync              # no hooks yet: tracker and files reconcile only when you run the skill; `tracker_status` is mirrored and never makes Build skip planning
topic::bmad::tickets::tickets-py           # `_bmad/method/scripts/tickets.py` (`next`, `status`, `trace`, `find`, `body`, `pull`, `mark`, `mirror`, `note`, `add`, `move`) is the tree's machine interface
topic::bmad::tickets::checkpoints          # `plan_checkpoint` and `done_checkpoint` are orchestrator fields on an entry; Build Auto never reads them
```

---

## Initiatives and the Store

v7 only.

```
topic::bmad::initiative::concept         # an initiative is one body of work — a product, major feature, or migration — with its planning documents and tickets in one folder
topic::bmad::initiative::store           # the initiative store is the output folder: one folder per initiative plus `backlog/` for standalone tickets
topic::bmad::initiative::active          # `[core] active_initiative` in `_bmad/custom/config.user.toml` — personal and uncommitted; decides where documents and tickets land
topic::bmad::initiative::doc-layout      # every planning document lands as `<type>-<slug>/<type>-<slug>.md` in the active initiative (e.g. `prd-checkout/prd-checkout.md`)
topic::bmad::initiative::own-repo        # in a multi-repo workspace, `git init` the store separately so planning history stays apart from code history
topic::bmad::initiative::agents-md-rule  # in a workspace of unrelated projects, an `AGENTS.md` rule keyed on `active_initiative` keeps the agent out of the wrong repos
topic::bmad::initiative::epic-companions # a PRD, UX, architecture, or recon run on an epic lands in the epic's folder and becomes its companion
```

---

## Architecture Spine and UX

```
topic::bmad::arch::when             # architecture is needed when several epics could be built by different agents or people; a local change with established patterns rarely needs it
topic::bmad::arch::conflict-problem # without shared decisions agents diverge predictably — REST vs GraphQL, snake_case vs camelCase, cookies vs JWT — each defensible, together broken
topic::bmad::arch::spine            # the architect writes a short spine holding only decisions that would conflict if two units made them independently (v6.12 skill `bmad-architecture`)
topic::bmad::arch::inclusion-test   # the inclusion test: could two units choose incompatibly, is the call non-obvious, and is it a real trade-off? Otherwise leave it to the code
topic::bmad::arch::stable-ids       # each spine decision has a stable ID that tickets and stories cite
topic::bmad::arch::starting-points  # stack, folder tree, and full data shape are starting points — the code owns them once they exist
topic::bmad::arch::epic-spine       # an epic spine inherits the parent's decisions and records only what the parent left open
topic::bmad::arch::brownfield       # on an existing system the architect reads the code and records the conventions already there instead of proposing new ones
topic::bmad::arch::starter          # for a new project it recommends a current, well-known starter — a good one already decides much of the architecture
topic::bmad::arch::mistakes         # three failure modes: deciding API style "as we go", documenting every minor choice, writing the spine once and never updating it
topic::bmad::ux::two-docs           # UX writes two peer documents — `DESIGN.md` (how it looks) and `EXPERIENCE.md` (IA, states, accessibility, flows) — which win over any mock (v6.12 skill `bmad-ux`)
topic::bmad::ux::records-vision     # the UX facilitator records your vision; it never volunteers colors, patterns, or design directions
topic::bmad::ux::modes              # three UX modes: Fast path, Coaching path (themes, directions, wireframes, mocks), or a handoff prompt for an external design tool
topic::bmad::ux::skip               # skip UX for back-end work, internal tools with no real interface, and changes to UIs whose patterns are already established
```

---

## Build

```
topic::bmad::build::what-it-is          # `bmad-build`: any intent → investigate → plan → implement → review → fix; the one official way BMad implements code
topic::bmad::build::intent-forms        # input can be a ramble, an issue link, a file, a ticket ref (`/bmad-build 2.3`), or nothing — then it resumes a plan or takes the next ready ticket
topic::bmad::build::evidence-first      # it settles intent from the codebase and planning docs first; only what evidence cannot settle becomes an open question on a finished design
topic::bmad::build::three-facts         # routing reports three facts: intent gaps, irreversible actions, footprint — clean on all three takes the light path; anything flagged gets a full plan
topic::bmad::build::light-path          # light path: a minimal plan and implementation in one session, reviewed afterwards — ceremony decided after investigating, not before
topic::bmad::build::approve-plan        # approve the plan only when it describes the right thing to build — fixing the plan is cheaper than fixing the code
topic::bmad::build::open-questions      # answer open questions carefully — a wrong call there is the most expensive kind of mistake to find later
topic::bmad::build::layer-regression    # wrong code from a weak plan, or a wrong plan from a wrong goal, goes back to that layer and regenerates instead of patching the diff
topic::bmad::build::triage              # in-scope findings get fixed, unrelated pre-existing issues are deferred — review is triage, not a dump of every possible note
topic::bmad::build::commits-locally     # it commits locally with a conventional commit message; pushing and opening the PR stay with you
topic::bmad::build::deferred-work       # independent extra goals and unrelated pre-existing findings go to `deferred-work.md` (v6.12: in the implementation artifacts folder), a backlog for later Build runs
topic::bmad::build::plan-file           # each run leaves a plan — v7: `<type>-<slug>-plan.md` in the container's `tickets/` or `plan-<slug>.md`, with `baseline_revision`; v6.12: status synced to `sprint-status.yaml`
topic::bmad::build::follows-conventions # Build matches the codebase's existing patterns without asking; to break one, say so and record why in the spec
topic::bmad::build::vs-plan-mode        # vs "plan mode and code": similar time to plan and implement, plus review, triage, and auto-fixing that plan mode never does
topic::bmad::build::one-shot            # for throwaway work you can tell Build to take the one-shot route and/or skip review
topic::bmad::build::revert              # if a pushed change breaks things: `git revert HEAD`, start a fresh chat, run Build again with a different approach
```

---

## Build Auto and Loops

```
topic::bmad::auto::worker               # `bmad-build-auto` (both lines): the unattended worker for exactly one unit — clarify, plan, implement, review, then write a terminal status
topic::bmad::auto::no-dispatch          # it never picks the next ticket, loops over a backlog, coordinates epics, or runs a retrospective — an orchestrator owns dispatch
topic::bmad::auto::invocation           # dispatch a tree ticket as `ticket <ref>` (a bare ref is not taken as a ticket); also free-form intent, an intent file, or a plan path
topic::bmad::auto::prerequisites        # it halts `blocked` with `no subagents` when they can't spawn; with VCS, the working tree must be clean
topic::bmad::auto::resume               # resumes by plan status: `draft` → plan, `ready-for-dev` / `in-progress` → implement, `in-review` → review, `built` / `done` → fresh review, `blocked` → halt
topic::bmad::auto::halt-after-planning  # "Halt after planning." stops at `ready-for-dev` so a person can approve the plan before the next dispatch
topic::bmad::auto::blocked-signal       # `blocked` is a routing signal, not just a failure — unattended execution became unsafe and a human or another workflow should take over
topic::bmad::auto::blocking-conditions  # e.g. `unclear intent`, `intent gap`, `no subagents`, `ticket not resolved`, verification failed, review repair loop past 5 iterations
topic::bmad::auto::intent-gap-patch     # on an intent gap during review it reverts, but saves the attempted change as a patch beside the plan — evidence for repairing the intent
topic::bmad::auto::result-fields        # a `built` plan records summary, files, findings, verification, residual risks, `followup_review_recommended`, `baseline_revision`, `risk`, `deferred`
topic::bmad::auto::deferred-not-backlog # frontmatter `deferred:` is machine-readable review output, not a backlog — the orchestrator decides what to do with it
topic::bmad::auto::no-push-no-done      # it commits but never pushes and never marks `done` — `tickets.py mark <ref> done` is the orchestrator's call
topic::bmad::auto::orchestrators        # orchestrators: an AI coding session dispatching one worker per ticket, or BMad Loop; parallel epic streams need explicit boundaries and owners
topic::bmad::auto::quick-review         # inside the loop review defaults to one `quick` lens — pass `thorough` or pin it in `_bmad/custom/bmad-build-auto.toml`
```

---

## Review

```
topic::bmad::review::agent-first          # code an agent just wrote should be reviewed and cleaned up by an agent before any human looks at it
topic::bmad::review::code-review          # `bmad-code-review`: several independent reviewers in parallel, then triage — aimed at a PR, branch, commit, file, or the current git state
topic::bmad::review::code-review-layers   # its reviewers — v6.12 layers `blind-hunter`, `edge-case-hunter`, `verification-gap`, `acceptance-auditor`; v7 thorough: Blind Hunter, Edge Case Hunter, Verification Gap Reviewer, Intent Alignment Auditor
topic::bmad::review::intent-needed        # review quality depends on intent: with no plan or spec it runs in no-plan mode, judging the diff against itself
topic::bmad::review::triage               # per finding: verify the consequence past the hunk, assign `low` / `medium` / `high`, dismiss noise with a recorded reason, route the rest
topic::bmad::review::routes               # routes: patch (one clear fix), defer (real but pre-existing — never a problem this change caused), decision needed (several fixes, one recommended)
topic::bmad::review::depth                # `quick` = one reviewer (Build's default); `thorough` = several lenses (code-review's default) — thorough for anything with production consequences
topic::bmad::review::depth-strategy       # common compromise: quick inside the personal loop, but every PR eventually passes `thorough`, e.g. through a review bot
topic::bmad::review::re-review            # re-run Build on a `built` plan to go straight to review again; stop when findings are mostly exotic corner cases
topic::bmad::review::third-pass           # non-trivial findings on a third agentic pass point upstream — weak design, contradiction, ambiguous rules — fix that, not the diff
topic::bmad::review::non-interactive      # for bots and CI say "don't ask questions": it applies patches and lists decisions first; `no-code` emits findings only
topic::bmad::review::appends-plan         # with a plan, each run appends a dated `## Code Review` block; review never changes a ticket's status
topic::bmad::review::lenses               # `bmad-review` lenses (both lines): Adversarial, Edge case, Verification gap (code), Structure and Prose (documents)
topic::bmad::review::zero-findings        # zero findings is a valid outcome — the old minimum-issue rule caused infinite review loops and hallucinated findings
topic::bmad::review::editorial-sacrosanct # editorial lenses hold content sacrosanct: they critique organization and expression only, and propose rather than apply
topic::bmad::review::custom-lenses        # add, replace, or disable lenses — or run one on another model — through `bmad-customize`
topic::bmad::review::why-slow             # slow reviews: exhaustive by design, too many `AGENTS.md` rules or huge files, or a platform running lenses serially
topic::bmad::review::walkthrough          # `bmad-walkthrough` (was `bmad-checkpoint-preview` before v6.12): guided *human* review — a narrative in blocks; a block ends only when you say so
topic::bmad::review::walkthrough-moves    # walkthrough moves: Thoughts, Second opinion, Formal review, Test, Drive, Wrap-up — no severities and no verdict
```

---

## Testing

```
topic::bmad::testing::qa-e2e         # `bmad-qa-generate-e2e-tests` (Amelia's `QA`): API and E2E tests for implemented features — the main path plus user-visible errors
topic::bmad::testing::run-steps      # it fixes scope, lists one-sentence scenarios for confirmation, learns the project's test style, writes one test per scenario, runs them twice
topic::bmad::testing::no-loosening   # a real bug is reported and its test kept as a known failure — no test is ever loosened to make it pass
topic::bmad::testing::not-review     # generated coverage is not code review and not a walkthrough; it never judges the implementation
topic::bmad::testing::tea            # Test Architect (TEA): Murat plus test design, ATDD, automate, trace, test review, NFR, CI, gates; P0–P3; v6.12 pins TEA v1.27.2, newer releases target v7
topic::bmad::testing::builtin-vs-tea # start with built-in QA; reach for `bmad-testarch-automate` for heavier generation — fixtures, more levels, knowledge-base patterns
topic::bmad::testing::atdd           # ATDD is for features that don't exist yet; test design (before) and trace (after) are optional around automate
```

---

## Retrospective

```
topic::bmad::retro::what-it-is     # `bmad-retrospective` closes an epic from its evidence — epic, plans, diff, commits; v7 writes `epic-<slug>-retrospective.md`, v6.12 reads the spec folder's `stories.yaml`
topic::bmad::retro::why            # every ticket passed review in isolation; the bugs left are the ones isolation hides — a twice-written helper, drifted architecture, a file grown every session
topic::bmad::retro::checks         # it checks aggregate defects, the diff at ticket seams, spec reconciliation, end-to-end behavior, last epic's action items, and acceptance
topic::bmad::retro::verdict        # verdict `accepted`, `accepted-with-open-items`, or `rejected` in frontmatter; unfinished tickets mean `rejected` unless a human overrides
topic::bmad::retro::source-refs    # every finding carries a source reference — a claim it can't point at doesn't make the report
topic::bmad::retro::proposes-only  # it proposes; it writes only the retro document and approved ADRs, never marks anything done, never edits specs
topic::bmad::retro::behavior-check # passing tests do not substitute for running the system — changed flows are exercised end to end
topic::bmad::retro::options        # `/bmad-retrospective 3` or a slug; "discuss it as a team" convenes party mode over the real findings; `-H` runs unattended
```

---

## Project Context

```
topic::bmad::context::what-it-is           # `bmad-project-context` writes a small verified block into `AGENTS.md` between `<!-- bmad:context -->` markers, after approval, and never commits
topic::bmad::context::intents              # intents: Setup, Adopt (keep and improve existing instructions), Refresh (code changed), Record (an agent just erred), Audit (stale or bloated)
topic::bmad::context::what-earns           # a line earns its place for policy, catches config can't express, non-default conventions, observed pitfalls, cross-component rules, versions, pointers
topic::bmad::context::left-out             # left out: what code already says, repo trees, overviews, ecosystem defaults, linter-enforceable style, history narration, aspirational state
topic::bmad::context::removal-test         # the test for every line: would removing it change agent behavior?
topic::bmad::context::evidence             # derivable `AGENTS.md` content showed no success gain and ~20% more inference cost; an in-context docs index for unknown APIs reached 100%
topic::bmad::context::skipped-retrieval    # agents often skip retrieval they must choose — what must be followed goes in `AGENTS.md`, and pointers need observable triggers
topic::bmad::context::working-rule-stays   # a rule leaves only when its subject is gone, a tool enforces it, or a human removes it — "nothing broke lately" is never grounds
topic::bmad::context::observed-pitfalls    # pitfalls enter only from observed failure; a trap-looking scan finding becomes a question, not a line
topic::bmad::context::negative-constraints # prohibitions measured better than positive guidance, so each one names the permitted alternative
topic::bmad::context::audit-shrinks        # an audit ends smaller or equal, never larger
topic::bmad::context::claude-md-import     # for Claude Code it proposes a one-line `@AGENTS.md` import in `CLAUDE.md` rather than a second copy
topic::bmad::context::two-kinds            # implementation context (repo, tiny, stale per commit) vs planning context (initiative, rationale, stale in months) — one file can't serve both
topic::bmad::context::replaced             # it replaces `bmad-document-project` and `bmad-generate-project-context` — forwarders in v6.12, removed in v7
topic::bmad::context::archive-greenfield   # in an existing codebase, archive the original greenfield PRD where ordinary changes can't stumble onto it
```

---

## Party Mode

```
topic::bmad::party::what-it-is      # `bmad-party-mode`: installed agents or custom personas in one conversation, in character, with you steering
topic::bmad::party::good-for        # good for decisions with real trade-offs, "what are we missing?", post-mortems, and pressure-testing a plan
topic::bmad::party::modes           # modes: `session` (default, one model voices all), `auto`, `subagent` (one agent per persona per round), `agent-team` (persistent team, Claude Code only)
topic::bmad::party::independence    # one model voicing five personas drifts toward agreement — use `subagent` when voices must stay independent, as in reviews and focus groups
topic::bmad::party::fallback        # an unavailable mode falls back `agent-team` → `subagent` → `session`; `--non-interactive "…"` runs to a natural close
topic::bmad::party::custom-cast     # casts are built from personas (how they talk, value, argue) and scenes; fictional agents need only a roster descriptor
topic::bmad::party::shipped-parties # shipped parties: Code Review Crew (Vex, Grumbal, Boundary, Yui, Dana) and Anti-Consensus Club (Wildcard, Level, Killjoy, Splinter)
topic::bmad::party::crew-is-debate  # the Code Review Crew argues; it doesn't verify or triage — for ranked, verified findings use `bmad-code-review`
topic::bmad::party::memory          # a remembered party keeps dynamics and open threads, not a transcript; wrap-up offers a `party-<slug>.html` keepsake
```

---

## Customization

```
topic::bmad::customize::no-edit-installed  # never edit installed files — write sparse override files under `_bmad/custom/`, which updates never touch
topic::bmad::customize::skill              # `bmad-customize` writes and verifies per-skill overrides from a plain-language request; central config is hand-authored
topic::bmad::customize::three-layers       # per-skill priority: `<skill>.user.toml` (personal, gitignored) > `<skill>.toml` (team, committed) > the shipped `customize.toml`
topic::bmad::customize::merge-rules        # merge by shape: scalar → override wins; table → deep merge; array of tables keyed by `code` or `id` → merge by key; other arrays → append
topic::bmad::customize::no-removal         # an override cannot delete a base item — neutralize a menu item by its `code`, or fork the skill
topic::bmad::customize::sparse             # never copy the whole `customize.toml` — a full copy freezes today's defaults and silently shadows every later update
topic::bmad::customize::persistent-facts   # `persistent_facts`: literal sentences, `file:` references (globs allowed), or `skill:` references loaded as context for the whole run
topic::bmad::customize::activation-hooks   # `activation_steps_prepend` runs before the greeting; `activation_steps_append` after the greeting, before the menu
topic::bmad::customize::on-complete        # `on_complete` runs once after the workflow writes its output — the hook for publishing to Confluence or opening a Jira epic
topic::bmad::customize::menu               # `[[agent.menu]]` is keyed by `code`: a matching code replaces, a new code appends; each item has exactly one of `skill` or `prompt`
topic::bmad::customize::central-config     # central config — v7: `_bmad/config.toml` → `_bmad/custom/config.toml` → `_bmad/custom/config.user.toml`; v6.12 adds an installer-owned `_bmad/config.user.toml`
topic::bmad::customize::rules              # v7.1+: `_bmad/custom/rules.toml` and `rules.user.toml` hold rules that apply across every skill
topic::bmad::customize::validation         # v7 halts rendering on an override key the skill's `customize.toml` doesn't declare — a typo fails loudly instead of being ignored
topic::bmad::customize::roster-descriptors # `[agents.<code>]` descriptors change how party mode, retrospective, and elicitation introduce an agent — not how it behaves
topic::bmad::customize::advanced-fields    # some workflows expose `external_sources`, `external_handoffs`, `doc_standards`, and template or checklist scalars
topic::bmad::customize::review-depth       # `review = "thorough"` in `_bmad/custom/bmad-build.toml` raises every build's review depth
topic::bmad::customize::resolver           # `uv run _bmad/scripts/resolve_customization.py --skill <dir> --key agent` prints the merged result as JSON
topic::bmad::customize::per-invocation     # `render_skill.py --set key=value` or `--overrides file.toml` changes one run without touching persistent files
topic::bmad::customize::reset              # delete the override file to fall back to shipped defaults; a broken update usually means an over-copied override
```

---

## Working Inside an Organization

```
topic::bmad::org::prd-owned       # in an organization the PRD is the document the org owns; everything after it is derived and nothing downstream reinterprets it
topic::bmad::org::edit-the-source # put a requested change where it belongs — PRD (what the product is), spine (cross-epic compatibility), epic requirements (that epic only) — then re-run later skills
topic::bmad::org::ticket-wins     # when a ticket's Requirements and the PRD disagree, the ticket wins and the PRD is a source; Sofia surfaces the contradiction for you to decide
topic::bmad::org::sign-offs       # five sign-off moments: PRFAQ verdict, PRD validate, spine review, ticket-breakdown approval, retrospective verdict — each blocks something specific
topic::bmad::org::roles           # roles: PM owns the PRD, designer the UX docs, tech lead the spine, one engineer per epic, one tracker-owner for the tree — roles, not headcount
topic::bmad::org::bring-documents # existing PRDs, design systems, trackers, and review cadences stay; what changes is only where an edit goes
topic::bmad::org::change-flow     # mid-flight change: `bmad-prd` Update → tell Sofia → update the spine if cross-epic → re-slice affected epics, keeping history
topic::bmad::org::team-recipes    # team rollout = committed overrides: dev-agent facts for all dev work, workflow facts/templates for one workflow, central config for roster and paths
topic::bmad::org::ide-file        # BMad customizations load only when a skill activates — restate short universal rules in `CLAUDE.md` / `AGENTS.md` too
```

---

## Modules

```
topic::bmad::module::ecosystem        # v7: BMM (`method`), Core Tools, Toolsmith, Founder, Creative, TEA, BMad Loop; GDS stays on v6.12; v6.12: BMM, Builder, CIS, TEA, Loop, GDS
topic::bmad::module::builder          # BMad Builder (`bmb`, v6.12) became Toolsmith in v7: `bmad-toolsmith` builds skills, agents, workflows, and modules; `bmad-eval` benchmarks whether a skill works
topic::bmad::module::loop             # BMad Loop (installed with `uv tool install`): builds, verifies, and retros a whole epic unattended by dispatching Build Auto workers
topic::bmad::module::cis              # CIS (v6.12, last release v0.3.2): innovation strategist, design-thinking and brainstorming coaches, storyteller; v7 replaces it with Creative
topic::bmad::module::gds              # GDS (v6.12; v7 support announced): GDD generation, narrative design, and engine-aware planning (Unity, Unreal, Godot, Phaser) feeding Build
topic::bmad::module::custom-source    # custom and community modules install from a Git URL or local path (`--custom-source`) behind an "unverified module" warning
topic::bmad::module::discovery-direct # installer discovery mode reads `.claude-plugin/marketplace.json`; direct mode scans for `SKILL.md` directories as one module
topic::bmad::module::smithy-cut       # Smithy's cut mode rewrites a skill's prose into the fewest words that steer as far, then checks no rule was lost
```

---

## v6.12 Only

What only v6.12 has. v7 replaced each of these; the Migrating section says how a project moves across.

```
topic::bmad::legacy::story-file           # a v6.12 story is a file in the implementation artifacts, listed in `sprint-status.yaml`; v7 entries need no story file until refined
topic::bmad::legacy::v6-sprint-status     # `bmad-sprint-planning` gates readiness (PASS / CONCERNS / FAIL) and writes `sprint-status.yaml`; Build syncs statuses, review moves stories, retros add action items
topic::bmad::legacy::v6-epics-and-stories # `bmad-create-epics-and-stories` (John's `CE`): after the architecture, the PRD's requirements become epic files with stories
topic::bmad::legacy::v6-output-layout     # v6.12 `_bmad-output/` folders: planning artifacts (PRD, architecture, UX, epics), `implementation-artifacts/` (sprint status, stories), test artifacts, `specs/`
topic::bmad::legacy::v6-readiness         # `bmad-check-implementation-readiness` forwards to sprint planning in v6.12; `IR` on John's and Winston's menus runs the same gate
topic::bmad::legacy::v6-correct-course    # `bmad-correct-course` (John's `CC`) writes a sprint change proposal; apply it, then rerun Story Breakdown or sprint planning — v7 uses Sofia's replan
topic::bmad::legacy::project-context-md   # `project-context.md`, the old auto-loaded rules file: v6.12 ships `persistent_facts` empty, so it loads only if an override adds it back
topic::bmad::legacy::v6-12-spec           # `bmad-spec` writes `SPEC.md` (Why, Capabilities, Constraints, Non-goals, Success signal) and companions in `specs/spec-<slug>/`; Story Breakdown adds `stories.yaml`
topic::bmad::legacy::web-bundles          # v6.12 web bundles package workflows as Gemini Gems and ChatGPT Custom GPTs; removed in v7
```

---

## Migrating from v6 to v7

```
topic::bmad::migrate::backup          # back up `_bmad/` and `_bmad-output/` (or commit both) first; setup also writes `.v6-v7-migration-backup-<datetime>/` folders, and no undo is documented
topic::bmad::migrate::steps           # install v7 (`npx bmad-method`), then `bmad setup`: it detects v6 leftovers, stale config, retired skills, and module moves, shows the plan, and asks
topic::bmad::migrate::guard           # `npx bmad-method` in a v6 project (`_bmad/_config/manifest.yaml`) stops before upgrading and points to `npx bmad-method@6 install`
topic::bmad::migrate::ticket-tree     # `epics.md`, `sprint-status.yaml`, and `stories.yaml` become `tickets/` folders with `tickets.toml`; plans `<type>-<slug>-plan.md`, retros `epic-<slug>-retrospective.md`
topic::bmad::migrate::spec-folding    # v6 spec folders are folded into tickets (`migrate_v6.py --fold-specs`), refused when a companion file matches the target ticket's name
topic::bmad::migrate::min-version     # migrate with v7.2.1 or later — earlier builds could lose data while folding spec folders and handling the backup folders
topic::bmad::migrate::config          # v6 YAML config (`_bmad/core/config.yaml`, `_bmad/bmm/config.yaml`) is no longer read; keys like `user_name` and `planning_artifacts` are backed up and removed
topic::bmad::migrate::overrides       # one-to-one renamed overrides move when no target file exists; `preferences` became `persistent_facts`; `bmad-ticket` facts move from `[workflow]` to `[agent]`
topic::bmad::migrate::override-breaks # overrides that halt or stop matching: undeclared keys, `review_layers`, menu items keyed by two-letter codes, a hand-written `_bmad/config.user.toml`
topic::bmad::migrate::renamed-skills  # renamed in v7: `bmad-help` → `bmad`, `bmad-quick-dev` → `bmad-build`, `bmad-dev-auto` → `bmad-build-auto`, `bmad-ticket` → `bmad-agent-po`, `bmad-eval-runner` → `bmad-eval`
topic::bmad::migrate::removed-skills  # removed with no shim: `bmad-spec`, sprint planning and status, epics-and-stories, readiness, correct course, the document skills, the SM / QA / solo-dev agents, `bmad-bmm-*`
topic::bmad::migrate::frontmatter     # an unquoted frontmatter value (`title: Fix: login`) now halts setup, naming file and line — quote it; `--clean` halts before writing on invalid YAML
topic::bmad::migrate::memlog          # `_bmad/scripts/memlog.py` is gone in v7 — a custom skill that calls it needs its own copy
```

---

## Pitfalls and Anti-Patterns

```
topic::bmad::pitfall::reused-session           # running a workflow in a chat already used by another — mixed context confuses the run; start fresh
topic::bmad::pitfall::raw-pile                 # handing Sofia or a planning skill a pile of raw documents well beyond ~40 pages — the important parts silently drop
topic::bmad::pitfall::hand-edited-requirements # hand-editing Sofia's Requirements section — the next run regenerates it from `.memlog.md` and your edit is gone
topic::bmad::pitfall::editing-downstream       # fixing a PRD problem inside an epic's requirements — the documents stop agreeing and nobody knows which to trust
topic::bmad::pitfall::doc-bloat                # generating repo overviews and source trees for agents — measured to make them worse, and stale on arrival
topic::bmad::pitfall::ceremony                 # running the full planning flow for a one-session change — too much planning costs documents nobody reads
topic::bmad::pitfall::vague-idea               # skipping idea work on a vague idea — every later document inherits the vagueness
topic::bmad::pitfall::auto-too-early           # running `bmad-build-auto` before foundational decisions are stable — automation repeats whatever patterns it finds
topic::bmad::pitfall::intentless-review        # running a review bot without the PR description or plan — no-plan mode cannot tell a deliberate choice from a mistake
topic::bmad::pitfall::unreviewed-llm-code      # letting teammates or production see LLM-generated code no agent has reviewed
topic::bmad::pitfall::endless-review           # pass after pass on exotic corner cases — accidental complexity, not quality; a third-pass finding means fix upstream
topic::bmad::pitfall::full-override-copy       # copying the whole `customize.toml` into an override — it shadows every future default
topic::bmad::pitfall::deleting-plans           # deleting completed plans — destroys the status and evidence later builds and retrospectives read
topic::bmad::pitfall::hoping-for-modernization # expecting Build to modernize a pattern unasked — it matches the code; one changed file leaves two standards and no record of which wins
topic::bmad::pitfall::spine-sprawl             # documenting every minor choice in the spine, or writing it once and never updating it
topic::bmad::pitfall::single-voice-panel       # running a review panel or focus group in `session` mode — one model voicing everyone converges
topic::bmad::pitfall::expecting-done           # expecting Build or Build Auto to mark tickets done or push — both stop at `built` and a local commit
topic::bmad::pitfall::double-install           # installing the same skills through both the skills CLI and a plugin marketplace — duplicate commands
topic::bmad::pitfall::tutorial-drift           # following a v6.12 tutorial against v7, or a v7 one against v6.12 — commands, files, and agents differ; check which line the material describes
```

---

## Bloom's Guidance

### Bloom's — the most common gap for BMad

BMad decks fill up with `bloom::remember` cards (which agent is Winston? what file does `bmad-ux` write? what is
Amelia's `BD` code?) because the roster, menu codes, and file names are vivid and
trivially quizzable. That is the least valuable half: the names have changed twice in a year and `bmad` will tell you
the next command anyway. The real gaps sit at `bloom::understand`, where the *reasons* live: why Build decides how much
ceremony a change needs *after* investigating it, why a defer route may never hold a problem this change caused, why an
`AGENTS.md` full of derivable facts makes agents worse. And they sit at `bloom::apply`: writing a well-defined intent,
turning a paragraph into `R<n>` lines someone would defend to a stakeholder, cutting epics along deployment boundaries.

With v6.12 and v7 both in study, the cheap cards are the rename pairs (`bmad-help` → `bmad`, `bmad-spec` → Sofia). The
valuable ones ask why v7 changed a mechanism: why status moved from `sprint-status.yaml` into each plan, why Sofia
replaced `bmad-spec` and sprint planning, what a migration breaks in a team's overrides. Such a card carries the
`legacy::v6-*` leaf and its v7 counterpart together, and names both lines on its front.

`bloom::analyze` is the diagnosis skill: reading a retrospective's findings and naming which document should have caught
each, or explaining why a third review pass keeps producing real issues. The most underrepresented idea is the
**single-writer model** — the PRD, the spine, a ticket's requirements, and a plan each have exactly one skill that
writes them, and nearly every failure in the docs is an edit made in the wrong one. People who keep a "the agent just
needs better prompts" mental model are the ones who hand-patch Sofia's requirements and are surprised when the next run
erases the fix.

| Level               | Example card type                                                                                                           |
|---------------------|-----------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which plan status does `bmad-build` stop at, and who moves a ticket past it?                                                |
| `bloom::understand` | Why does a story entry need no story file before `bmad-build` runs it?                                                      |
| `bloom::apply`      | Rewrite a one-paragraph feature request as a well-defined intent: done-when, must-not-change, and out of scope              |
| `bloom::analyze`    | A retrospective finds the same helper written in three stories. Explain why per-ticket review missed it and what catches it |
| `bloom::evaluate`   | For a two-person team on one repo, judge whether a PRD and architecture spine earn their cost — and what replaces them      |

The `bloom::analyze` gap is sharpest across `review::*`, `auto::*`, and `tickets::*` — triage routes, blocked-status
semantics, and where status actually lives are where mental models fail silently. The `bloom::evaluate` gap peaks in
`path::*`, `org::*`, `context::*`, and `migrate::*`: how much planning a change deserves, where sign-off belongs, which
lines an `AGENTS.md` should hold, and when a project should leave v6.12 are judgment calls with real reversal costs.
