# Taskfile Tag Taxonomy

Tag taxonomy for Task (go-task, the YAML-based task runner / build tool, v3+),
following the `topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::taskfile` — all Task / Taskfile knowledge lives under this
single root. Search with `tag:topic::taskfile*` to find every card in the
ecosystem.

**Scope:** Covers Task v3 end to end: the `Taskfile.yml` schema, task
definition, command execution, variable system and Go-template/sprig
templating, dependency graph (`deps`, `cmds`, `defer`), up-to-date checks
(`sources`/`generates`/`status`/`fingerprinting`), conditional execution
(`preconditions`, `requires`, `if`, `prompt`), includes and namespacing (local,
OS-specific, and remote Taskfiles), environment and dotenv integration,
special/built-in variables, watch mode, looping (`for`), wildcard and matrix
tasks, the CLI and its flags, configuration (`.taskrc.yml`, `TASK_*`
environment variables, experiments), editor and CI tooling, and common
automation patterns for CI/CD, Docker, and polyglot repos. Where Task's
behavior deliberately parallels or diverges from GNU make, comments note the
comparison. The target audience is a developer who uses Task daily as a
cross-platform project task runner.

**Version:** Task v3.55.0 (released 2026-12-01), schema `version: '3'`; checked 2026-12-14 against the taskfile.dev
guide, the CLI, schema, templating, environment, and config references, `schema.json`, and the changelog. A release in a
comment (v3.32+) is the one that added the key, flag, or variable. Task ships as a single static Go binary, which is its
main advantage over make for cross-platform teams.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+
cards. Variables, templating, and up-to-date checks each justify a third level.

**Related files:**

- `linux.md` — `topic::linux::script::*` shell language that `cmds` execute under (Task
  uses an embedded shell interpreter, `mvdan/sh`)

---

## Table of Contents

- [Core Concepts and Identity](#core-concepts-and-identity)
- [Taskfile Structure](#taskfile-structure)
- [Tasks](#tasks)
- [Commands and Execution](#commands-and-execution)
- [Variables](#variables)
- [Templating](#templating)
- [Dependencies and Ordering](#dependencies-and-ordering)
- [Up-to-Date Checks](#up-to-date-checks)
- [Preconditions and Requirements](#preconditions-and-requirements)
- [Includes and Composition](#includes-and-composition)
- [Environment and Dotenv](#environment-and-dotenv)
- [Special and Built-in Variables](#special-and-built-in-variables)
- [Looping and Matrix](#looping-and-matrix)
- [Watch Mode](#watch-mode)
- [CLI and Invocation](#cli-and-invocation)
- [Configuration and Tooling](#configuration-and-tooling)
- [Make vs Task and Alternatives](#make-vs-task-and-alternatives)
- [Common Patterns and Idioms](#common-patterns-and-idioms)
- [Pitfalls and Anti-Patterns](#pitfalls-and-anti-patterns)
- [Style and Conventions](#style-and-conventions)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts and Identity

```
topic::taskfile::concepts::what            # Task: a task runner / build tool driven by a YAML `Taskfile.yml`; single Go binary, cross-platform
topic::taskfile::concepts::go-task         # project name is "Task"; CLI binary and repo are "go-task" (taskfile.dev); avoid confusion with OS tasks
topic::taskfile::concepts::yaml-based      # configuration is YAML — declarative task list, not an imperative script; contrast with make's tab-recipe syntax
topic::taskfile::concepts::cross-platform  # single static binary runs on Linux/macOS/Windows; no make/sh dependency — key selling point over make
topic::taskfile::concepts::embedded-shell  # cmds run under an embedded POSIX shell interpreter (mvdan/sh), not the system shell — consistent across OSes
topic::taskfile::concepts::default-file    # default file discovered: Taskfile.yml / Taskfile.yaml / Taskfile.dist.yml (and lowercase variants); walks up parent dirs
topic::taskfile::concepts::override-file   # `Taskfile.override.yml` beside the root Taskfile (v3.55+): a local, gitignored layer that adds or replaces tasks, vars, env
topic::taskfile::concepts::version-key     # `version: '3'` required at top of every Taskfile; declares schema version; v3 is current
topic::taskfile::concepts::invocation      # `task <name>` runs a task; `task` with no args runs the `default` task if defined
topic::taskfile::concepts::vs-make         # positioned as a make alternative: no tab traps, real variables, built-in up-to-date checks, cross-platform
topic::taskfile::concepts::idempotent-default # by default a task with up-to-date `sources`/`generates` is skipped; make-like incremental behavior, opt-in
topic::taskfile::install::homebrew         # install via Homebrew: `brew install go-task`; other routes are a Go install, npm, a script, or a release binary
topic::taskfile::install::version-pin      # pin Task per repo: `go get -tool …/v3/cmd/task` + `go tool task`, a `@go-task/cli` devDependency, `mise use task@…`, brew `go-task@3.55`
```

---

## Taskfile Structure

```
topic::taskfile::schema::version           # `version: '3'` — required schema version; the string `'3'` and the number `3` both validate; missing → exit 107
topic::taskfile::schema::tasks             # `tasks:` — top-level map of task name → task definition; the core of every Taskfile
topic::taskfile::schema::vars              # `vars:` — top-level variables shared by all tasks in the file
topic::taskfile::schema::env               # `env:` — top-level environment variables exported to every task's commands
topic::taskfile::schema::dotenv            # `dotenv:` — list of .env files to load into the environment (e.g. `['.env', '.env.local']`)
topic::taskfile::schema::includes          # `includes:` — map of namespace → other Taskfile to compose; enables modular task files
topic::taskfile::schema::output            # `output:` — global output mode: interleaved (default), group, or prefixed
topic::taskfile::schema::output-group      # `output: { group: { begin: '::group::{{.TASK}}', end: '::endgroup::', error_only: true } }` — CI log folding, output only on failure
topic::taskfile::schema::silent            # `silent: true` — global: suppress echoing of command lines for all tasks
topic::taskfile::schema::method            # `method:` global default for up-to-date method: checksum (default), timestamp, or none
topic::taskfile::schema::use-gitignore     # `use_gitignore: true` (root or task, v3.52+) — `sources`, `generates`, and watch skip files matched by .gitignore
topic::taskfile::schema::run               # `run:` global concurrency policy: always (default), once, when_changed — controls duplicate task runs
topic::taskfile::schema::interval          # `interval:` — global debounce interval for watch mode (e.g. '500ms')
topic::taskfile::schema::set-shopt         # `set:` / `shopt:` — global shell options passed to the embedded interpreter (e.g. errexit, pipefail, globstar)
topic::taskfile::schema::yaml-anchors      # YAML anchors/aliases work in Taskfiles for DRY config; e.g. shared env blocks via &anchor / *alias
```

---

## Tasks

```
topic::taskfile::task::definition          # a task is a named map under `tasks:` with keys like cmds, deps, desc, vars, sources
topic::taskfile::task::short-syntax        # short form: `build: go build ./...` or a list of commands; the map form is needed for `desc`, `vars`, `env`, `silent`
topic::taskfile::task::default             # `default:` task runs when `task` is invoked with no task name; often aliased to a help listing
topic::taskfile::task::desc                # `desc:` — short one-line description shown by `task --list`
topic::taskfile::task::summary             # `summary:` — long multi-line description shown by `task --summary <name>`
topic::taskfile::task::aliases             # `aliases: [b, build]` — alternative names for a task; invoke by any alias
topic::taskfile::task::cmds                # `cmds:` — ordered list of shell commands (or task calls) the task runs
topic::taskfile::task::deps                # `deps:` — list of tasks to run (in parallel) before this task's cmds
topic::taskfile::task::label               # `label:` — override the display name used in output (useful with templated/looped tasks)
topic::taskfile::task::internal            # `internal: true` — hide task from --list and forbid direct CLI invocation; callable only via deps/cmds
topic::taskfile::task::dir                 # `dir:` — working directory for the task's commands; relative to the Taskfile
topic::taskfile::task::silent              # task-level `silent: true` — suppress command echo for this task only
topic::taskfile::task::ignore-error        # `ignore_error: true` — continue even if a command exits non-zero (task-level or per-command)
topic::taskfile::task::prefix              # `prefix:` — label prepended to output lines when `output: prefixed`
topic::taskfile::task::run                 # task-level `run:` — once / always / when_changed; dedupe identical task invocations within a run
topic::taskfile::task::interactive         # `interactive: true` — task needs a TTY (e.g. an editor, REPL); disables output capture/grouping
topic::taskfile::task::wildcard            # wildcard task name: `build-*:` matches `build-foo`; the match is exposed via `{{.MATCH}}` / `.MATCH` list
topic::taskfile::task::namespacing         # included tasks are namespaced: `docker:build` calls `build` in the `docker` include
```

---

## Commands and Execution

```
topic::taskfile::cmd::shell-string         # simplest command: a plain string under `cmds:` run by the embedded shell
topic::taskfile::cmd::multiline            # multi-line command via YAML block scalar (`|`); whole block runs in one shell invocation
topic::taskfile::cmd::task-call            # `- task: other` — invoke another task as a command (sequential, unlike deps which are parallel)
topic::taskfile::cmd::task-call-vars       # `- task: other` with `vars:` — pass variables into the called task
topic::taskfile::cmd::defer                # `- defer: cleanup` or `defer: { task: x }` — run a command/task on task exit, even on failure (LIFO)
topic::taskfile::cmd::defer-cleanup        # defer is the teardown mechanism: temp-file removal, container stop — runs after cmds regardless of error
topic::taskfile::cmd::silent-cmd           # per-command silencing: `- cmd: echo hi` with `silent: true`; also on `- task:` calls and `defer:` entries
topic::taskfile::cmd::ignore-error-cmd     # per-command `ignore_error: true` — like make's `-` prefix; continue on non-zero exit
topic::taskfile::cmd::platforms            # `platforms: [linux, darwin]` on a command/task — run only on matching OS/arch; cross-platform branching
topic::taskfile::cmd::set-shopt-cmd        # per-command `set:`/`shopt:` — enable shell options (errexit, pipefail, globstar) for that command
topic::taskfile::cmd::exit-on-error        # by default a non-zero command aborts the task (errexit-like); opt out with ignore_error
topic::taskfile::cmd::timeout              # `timeout: 30s` on a command, `- task:` call, `defer`, or dep (v3.53.1+) — kills it; `EXIT_CODE` 124, Task exit 208
topic::taskfile::cmd::echo-default         # Task echoes each command before running it unless `silent` is set (compare make's `@` prefix)
topic::taskfile::cmd::shell-interpreter    # commands run under mvdan/sh — POSIX shell in Go; most bashisms work, but it is not bash; no system shell call
```

---

## Variables

```
topic::taskfile::var::scope               # precedence (high→low): task `vars:`, call vars (CLI `VAR=x`, `- task:` vars), included file's vars, include `vars:`, global `vars:`, `env:`, specials, OS env
topic::taskfile::var::file-level          # `vars:` at top level — shared across all tasks; templated when referenced
topic::taskfile::var::task-level          # task-level `vars:` — local to the task; override file-level vars of the same name
topic::taskfile::var::static              # static var: `FOO: bar` — a literal or templated string value
topic::taskfile::var::dynamic-sh         # dynamic var: `FOO: { sh: git rev-parse HEAD }` — value is the trimmed stdout of a shell command
topic::taskfile::var::dynamic-eval       # `sh:` results are cached for the whole run, keyed by the command string: an identical `sh:` runs once; nothing persists across runs
topic::taskfile::var::secret             # `TOKEN: { value: '…', secret: true }` (v3.52+) — masked as ***** in echoed commands, `--summary`, and logs
topic::taskfile::var::ref                # `ref: .VAR` — pass a variable by reference, keeping its type (map/list) instead of a string; template functions allowed (v3.38+)
topic::taskfile::var::map-list           # vars hold bool, int, and lists natively, and maps via the `map:` key; index or loop over them; pass by `ref:` to keep the type
topic::taskfile::var::cli-override       # `task build VERSION=1.2.3` — CLI `KEY=value` args set/override variables for that run
topic::taskfile::var::positional         # `task mytask -- arg1 arg2` — everything after `--` is available via `{{.CLI_ARGS}}`
topic::taskfile::var::reference-syntax    # reference a var in commands/keys with Go template `{{.VARNAME}}`
topic::taskfile::var::required           # `requires: { vars: [VERSION] }` — fail fast if a required variable is unset; documents inputs
topic::taskfile::var::default-fn         # provide a fallback with sprig `default`: `{{.TAG | default "latest"}}`
topic::taskfile::var::env-as-var          # the OS environment is the lowest-priority variable source, so `{{.HOME}}` resolves; `vars:` are not exported to `cmds` — only `env:` is
```

---

## Templating

```
topic::taskfile::tmpl::engine             # templating uses Go `text/template`; expressions live in `{{ }}`; evaluated before the shell sees the command
topic::taskfile::tmpl::dot-var            # `{{.VAR}}` — access a Task variable; `.` is the data context (the variable map)
topic::taskfile::tmpl::sprig              # the sprig function library is bundled: string, list, math, date, encoding, default, etc.
topic::taskfile::tmpl::pipeline           # template pipelines: `{{.NAME | upper | trim}}` — chain functions left to right like a shell pipe
topic::taskfile::tmpl::if                 # `{{if .DEBUG}}...{{end}}` — conditional template sections; combine with `else`
topic::taskfile::tmpl::comparison         # Go template operators `eq`, `ne`, `lt`, `gt`, `and`, `or`, `not`, `len`, `empty` — for `{{if}}` and `if:` expressions
topic::taskfile::tmpl::range              # `{{range .ITEMS}}{{.}}{{end}}` — iterate inside a template (distinct from task-level `for`)
topic::taskfile::tmpl::os-func            # Task-specific funcs: `OS`, `ARCH`, `numCPU`, `catLines`, `splitLines`, `fromSlash`, `toSlash`, `exeExt`
topic::taskfile::tmpl::os-funcs-path      # path helpers: `joinPath`, `relPath`, `absPath`, `joinEnv`, `fromSlash`/`toSlash`, `exeExt`; vars `FILE_PATH_SEPARATOR`, `PATH_LIST_SEPARATOR`
topic::taskfile::tmpl::shellquote         # `shellQuote` (alias `q`) — quote a value for the shell: `{{.MSG | q}}`; avoids word splitting and injection
topic::taskfile::tmpl::default            # `{{.VAR | default "x"}}` — fallback when a var is empty/unset; the idiomatic optional-input pattern
topic::taskfile::tmpl::ternary            # sprig `ternary`: `{{ternary "a" "b" .COND}}` — inline conditional value
topic::taskfile::tmpl::map-access         # access map/list vars: `{{.CONFIG.host}}`, `{{index .LIST 0}}` — works when var passed by `ref:`
topic::taskfile::tmpl::encoding           # `fromJson`/`toJson`/`toPrettyJson`, `fromYaml`/`toYaml` (v3.44+), `b64enc`/`b64dec` — parse a tool's JSON output from an `sh:` var
topic::taskfile::tmpl::escaping           # to emit literal braces or `$`, mind YAML quoting and template syntax; quote strings to avoid YAML coercion
```

---

## Dependencies and Ordering

```
topic::taskfile::deps::parallel           # `deps:` run in PARALLEL by default — key difference from make prereqs being order-driven
topic::taskfile::deps::wait-before-cmds   # all deps complete before the task's own `cmds:` start; cmds run sequentially after
topic::taskfile::deps::failfast           # since v3.46.1 all deps run to the end even when one fails; `failfast: true` on the task (or `-F`) cancels the rest
topic::taskfile::deps::with-vars          # `deps: [{ task: build, vars: { TARGET: x } }]` — pass variables into a dependency
topic::taskfile::deps::sequential         # need sequential pre-steps? use `cmds:` with `- task:` entries instead of `deps:` (cmds are ordered)
topic::taskfile::deps::dedupe-run-once     # `run: once` ensures a dep shared by many tasks executes a single time per invocation (like a once-only setup)
topic::taskfile::deps::when-changed        # `run: when_changed` — re-run a dep only when its variable set differs; dedupe by var fingerprint
topic::taskfile::deps::no-fingerprint      # deps themselves don't gate on sources; up-to-date skipping is per-task via sources/generates/status
topic::taskfile::deps::diamond            # diamond dependency (A→B, A→C, B→D, C→D): use `run: once` so D runs only once
topic::taskfile::deps::cycle-detection    # Task detects dependency cycles and errors out rather than looping forever
topic::taskfile::deps::deferred-vs-deps    # `deps` run before cmds; `defer` runs after cmds — opposite ends of a task's lifecycle
```

---

## Up-to-Date Checks

```
topic::taskfile::uptodate::concept         # Task can skip a task whose outputs are already current — incremental builds without writing mtime logic
topic::taskfile::uptodate::sources         # `sources:` — glob list of input files; changes here mark the task out of date
topic::taskfile::uptodate::generates       # `generates:` — glob list of output files the task produces; their absence forces a run
topic::taskfile::uptodate::method-checksum # `method: checksum` (default) — hash sources; rerun when the checksum changes; order-independent, robust
topic::taskfile::uptodate::method-timestamp # `method: timestamp` — compare newest source mtime to oldest generated mtime; make-like semantics
topic::taskfile::uptodate::method-none     # `method: none` — never skip; always run the task regardless of sources/generates
topic::taskfile::uptodate::checksum-file   # checksums stored under `.task/` in the project; add `.task/` to .gitignore
topic::taskfile::uptodate::status          # `status:` — list of shell commands; if ALL exit 0, the task is considered up to date and skipped
topic::taskfile::uptodate::status-vs-sources # `status:` is a custom up-to-date probe (e.g. `test -f built`); `sources` is file-change based — combine or choose
topic::taskfile::uptodate::force           # `task --force` / `-f` overrides up-to-date checks and runs the task anyway
topic::taskfile::uptodate::globstar        # `sources: ['**/*.go']` — double-star globs are supported for recursive source matching
topic::taskfile::uptodate::exclude         # `- exclude: <glob>` entries in `sources:`/`generates:` (v3.32+) drop generated or vendored files from the match
topic::taskfile::uptodate::checksum-vs-timestamp # checksum is correct across clones/CI (no mtime trust); timestamp is faster but mtime-fragile — prefer checksum
```

---

## Preconditions and Requirements

```
topic::taskfile::precond::preconditions    # `preconditions:` — shell checks that must pass; on failure the task ABORTS (unlike status which skips)
topic::taskfile::precond::sh-and-msg       # `preconditions: [{ sh: 'command -v go', msg: 'install Go' }]` — custom failure message
topic::taskfile::precond::vs-status        # precondition FAIL = error/abort; status SUCCESS = up-to-date skip — opposite intents, easy to confuse
topic::taskfile::precond::if               # `if:` on a task, command, or `- task:` call (v3.47+) — shell command or template test; false skips quietly, checked per `for` item
topic::taskfile::precond::requires-vars     # `requires: { vars: [TOKEN] }` — abort with a clear error if required variables are unset
topic::taskfile::precond::requires-allowed  # `requires: { vars: [{ name: ENV, enum: [dev, prod] }] }` (v3.40+); `enum: { ref: .LIST }` reads the values from a var (v3.50+); exit 207
topic::taskfile::precond::interactive-vars # `task --interactive` / `interactive: true` in .taskrc (v3.47+) — prompt for missing `requires` vars, a menu for `enum`; no TTY → exit 206
topic::taskfile::precond::prompt           # `prompt:` (string or list) — confirm after deps, before `cmds`; no → exit 205; `--yes` / `TASK_ASSUME_YES` accepts; fails without a TTY
topic::taskfile::precond::tool-guard       # common use: guard that required CLIs (docker, kubectl, go) exist before running a workflow
topic::taskfile::precond::env-guard        # guard required env: precondition `test -n "$TOKEN"` or `requires.vars` for a secret
```

---

## Includes and Composition

```
topic::taskfile::include::basic            # `includes: { docker: ./docker/Taskfile.yml }` — mount another Taskfile under the `docker:` namespace
topic::taskfile::include::os-specific      # templated include path: `build: ./Taskfile_{{OS}}.yml` loads `Taskfile_linux.yml` / `_darwin` / `_windows` per platform
topic::taskfile::include::namespace        # included tasks are called namespaced: `task docker:build`; avoids name collisions across modules
topic::taskfile::include::flatten          # `flatten: true` — add the included tasks without a namespace prefix; a name clash with an existing task is an error (v3.39+)
topic::taskfile::include::optional         # `optional: true` — don't error if the included Taskfile is missing; for conditional modules
topic::taskfile::include::internal         # `internal: true` on an include — its tasks are callable internally but hidden from --list
topic::taskfile::include::dir              # `dir:` on an include — set the working directory for that namespace's tasks (their own folder)
topic::taskfile::include::vars             # pass `vars:` into an include to parameterize a reusable Taskfile across namespaces
topic::taskfile::include::aliases          # `aliases:` on an include — shorter namespace prefixes (e.g. `d:build` for docker)
topic::taskfile::include::remote           # remote Taskfiles (GA in v3.53.1): include or `-t` an https URL, or a git repo `https://host/repo.git//path?ref=v1` / `git@…`
topic::taskfile::include::remote-cache     # remote files cache in `.task/remote`: `--download` refreshes, `--offline` uses the cache, `--expiry 1h`, `--clear-cache`
topic::taskfile::include::remote-trust     # first fetch asks to trust the source (no → exit 104); in CI pass `--yes` or `--trusted-hosts`, or set `remote.trusted-hosts` in .taskrc
topic::taskfile::include::checksum         # `checksum: <sha256>` on an include (v3.44+) pins its content; mismatch → exit 111; a pinned remote skips the trust prompt
topic::taskfile::include::taskfile-var     # `TASKFILE_DIR` / `ROOT_DIR` / `TASKFILE` specials help included tasks resolve their own location
topic::taskfile::include::reuse-pattern    # composition pattern: a thin root Taskfile that includes per-concern files (docker, db, ci, lint)
topic::taskfile::include::excludes         # `excludes: [foo, 'ns:*']` on an include — leave named tasks, or a whole nested namespace with `ns:*`, out of it (v3.41+)
```

---

## Environment and Dotenv

```
topic::taskfile::env::task-env             # `env:` on a task — environment variables for that task's commands; templated values allowed
topic::taskfile::env::global-env           # top-level `env:` — environment exported to every task in the file
topic::taskfile::env::dynamic-env          # env values can be dynamic: `env: { COMMIT: { sh: git rev-parse HEAD } }`
topic::taskfile::env::dotenv-file          # `dotenv: ['.env']` — load key=value pairs from .env files (missing files are skipped); not allowed inside an included Taskfile
topic::taskfile::env::dotenv-precedence    # dotenv fills only names `env:` doesn't set; the first listed dotenv file wins a key; an exported OS variable beats both
topic::taskfile::env::os-precedence        # an exported OS variable beats a Taskfile `env:` value for `$VAR` in cmds; `TASK_X_ENV_PRECEDENCE=1` makes `env:` win
topic::taskfile::env::dotenv-per-task      # `dotenv:` can be set per task (v3 supports task-level dotenv) for environment-specific configs
topic::taskfile::env::env-vs-vars          # `vars` are template-time values (`{{.X}}`); `env` are process environment (`$X` in the shell) — different namespaces
topic::taskfile::env::os-getenv            # read OS env in templates via sprig `env "NAME"` / Task funcs when a value isn't a declared var
topic::taskfile::env::secret-handling      # keep secrets in dotenv/CI env, reference via `env:`; avoid committing them in `vars:`
```

---

## Special and Built-in Variables

```
topic::taskfile::special::cli-args         # `CLI_ARGS` — everything after `--` on the command line; forward to a wrapped tool
topic::taskfile::special::cli-args-list    # `CLI_ARGS_LIST` (v3.44+) — the arguments after `--` as a shell-parsed list; loop or index them, unlike the `CLI_ARGS` string
topic::taskfile::special::cli-flag-vars    # `CLI_FORCE`, `CLI_SILENT`, `CLI_VERBOSE`, `CLI_OFFLINE`, `CLI_ASSUME_YES` — booleans for the flags given; forward them to wrapped tools
topic::taskfile::special::task             # `TASK` — the name of the currently running task
topic::taskfile::special::alias            # `ALIAS` (v3.39+) — the alias the task was called by; equals `TASK` when called by its name
topic::taskfile::special::task-exe         # `TASK_EXE` (v3.38+) — name or path of the running Task binary; use it instead of a hard-coded `task` in nested calls
topic::taskfile::special::root-dir         # `ROOT_DIR` — absolute path of the directory containing the root Taskfile
topic::taskfile::special::taskfile-dir     # `TASKFILE_DIR` — directory of the Taskfile defining the current task (differs for includes)
topic::taskfile::special::taskfile         # `TASKFILE` / `ROOT_TASKFILE` — absolute path of the current (maybe included) Taskfile / of the root Taskfile
topic::taskfile::special::task-dir         # `TASK_DIR` (v3.41+) — absolute directory the task runs in, after its `dir:` is resolved
topic::taskfile::special::user-working-dir # `USER_WORKING_DIR` — directory the user invoked `task` from; useful with `dir:` overrides
topic::taskfile::special::match            # `MATCH` — captured segments from a wildcard task name (`build-*`); a list of matched parts
topic::taskfile::special::checksum-vars    # `CHECKSUM` / `TIMESTAMP` — checksum or newest mtime of `sources`, in `status:` and `cmds:`; set per the effective `method`
topic::taskfile::special::item             # `ITEM` — current element inside a `for` loop (default loop variable name)
topic::taskfile::special::task-exit-code   # `EXIT_CODE` — in `defer:` only, set when a command failed (non-zero); 124 when a command hit its `timeout`
topic::taskfile::special::os-arch-builtins # template builtins `OS` and `ARCH` expose runtime platform; pair with `platforms:` for branching
```

---

## Looping and Matrix

```
topic::taskfile::loop::for-list            # `for: [a, b, c]` on a command — run it once per list item; item exposed as `{{.ITEM}}`
topic::taskfile::loop::for-sources         # `for: sources` / `for: generates` — loop a command over each file matched by the task's `sources:` or `generates:`
topic::taskfile::loop::for-var             # `for: { var: LIST }` — loop over a list-typed variable; split a string var with `split:`
topic::taskfile::loop::for-split           # `for: { var: ITEMS, split: ',' }` — split a delimited string var into loop items
topic::taskfile::loop::for-as              # `as:` renames the loop variable: `for: { var: X, as: NAME }` → reference `{{.NAME}}`
topic::taskfile::loop::for-task            # loop a `- task:` call: fan out the same task across many inputs in one command list
topic::taskfile::loop::matrix             # `for: { matrix: { OS: [linux, darwin], ARCH: [amd64, arm64] } }` — every combination; read `{{.ITEM.OS}}` (v3.39+)
topic::taskfile::loop::matrix-use         # matrix use: build for {linux,darwin} × {amd64,arm64} in one task without four hand-written commands
topic::taskfile::loop::for-parallel        # `deps: [{ for: [a, b], task: build }]` — `for` on deps fans out in parallel (v3.36+); `for` in `cmds:` runs items one by one
```

---

## Watch Mode

```
topic::taskfile::watch::flag               # `task --watch <name>` / `-w` — re-run the task when its `sources:` change
topic::taskfile::watch::sources-required   # watch keys off `sources:` globs; a task with no sources has nothing to watch
topic::taskfile::watch::interval           # `--interval` / `-I` or `interval:` — wait that merges duplicate file events; default 100ms since the v3.43.1 fsnotify watcher (was 5s)
topic::taskfile::watch::task-watch-key     # `watch: true` on a task — make watching its default behavior without the CLI flag
topic::taskfile::watch::use-cases          # use cases: live test re-run, asset rebuild, hot reload of generated code or docs
topic::taskfile::watch::vs-entr            # built-in watch replaces external `entr`/`fswatch`/`nodemon` wiring you'd need with make
```

---

## CLI and Invocation

```
topic::taskfile::cli::run                  # `task <name>` — run a task; multiple names run in sequence: `task lint test`
topic::taskfile::cli::default              # `task` (no args) runs the `default` task; common convention is to list available tasks
topic::taskfile::cli::list                 # `task --list` / `-l` — list tasks that have a `desc:`; the discoverable help surface
topic::taskfile::cli::list-all             # `task --list-all` / `-a` — list ALL tasks including those without a description
topic::taskfile::cli::json                 # `task --list --json` — the task list as JSON for scripts and editors; `--nested` groups namespaces, `--no-status` skips up-to-date checks
topic::taskfile::cli::summary              # `task --summary <name>` — show `summary:` (else `desc:`), deps, cmds, and since v3.46.1 vars, env, requires; runs nothing
topic::taskfile::cli::force                # `task --force` / `-f` — ignore up-to-date checks and run anyway
topic::taskfile::cli::dry                  # `task --dry` / `-n` — print what would run without executing; make's `-n` analog
topic::taskfile::cli::watch                # `task --watch` / `-w` — re-run on source changes
topic::taskfile::cli::parallel             # `task --parallel` / `-p` — run the named tasks concurrently instead of sequentially
topic::taskfile::cli::concurrency          # `task --concurrency N` / `-C N` — cap the number of concurrently running tasks
topic::taskfile::cli::taskfile             # `task --taskfile <path>` / `-t` — use a specific Taskfile instead of discovery
topic::taskfile::cli::dir                  # `task --dir <path>` / `-d` — set the working/entry directory for the run
topic::taskfile::cli::output              # `task --output group|prefixed|interleaved` — override output mode at the CLI
topic::taskfile::cli::silent              # `task --silent` / `-s` — suppress command echoing for the run
topic::taskfile::cli::verbose             # `task --verbose` / `-v` — show internal detail (skips, up-to-date decisions, var resolution)
topic::taskfile::cli::status              # `task --status <name>` — exit non-zero if the task is NOT up to date; CI gate without running it
topic::taskfile::cli::cli-args            # `task run -- --flag arg` — pass-through args after `--` land in `{{.CLI_ARGS}}`
topic::taskfile::cli::init                # `task --init` / `-i` — scaffold a starter Taskfile.yml; takes a file name or a directory (v3.42+); exit 101 if one exists
topic::taskfile::cli::global             # `task --global` / `-g` — run from a Taskfile in the user's home dir for personal cross-project tasks
topic::taskfile::cli::completion          # `task --completion bash|zsh|fish|powershell|nu` — print the completion script: `eval "$(task --completion zsh)"`
topic::taskfile::cli::exit-codes           # `task --exit-code` / `-x` — pass through a failed command's code; otherwise Task's own: 100–111 Taskfile, 200–208 task (201 command failed)
topic::taskfile::cli::failfast             # `task --failfast` / `-F` — stop other parallel `deps` as soon as one fails instead of letting them finish
topic::taskfile::cli::yes                  # `task --yes` / `-y` — answer yes to `prompt:` confirmations; needed to run prompted tasks non-interactively in CI
```

---

## Configuration and Tooling

```
topic::taskfile::config::taskrc            # `.taskrc.yml` in the project, its parents, `$HOME`, or `$XDG_CONFIG_HOME/task/taskrc.yml`; all are merged, the nearest wins
topic::taskfile::config::options           # taskrc keys: `verbose`, `silent`, `color`, `concurrency`, `failfast`, `interactive`, `disable-fuzzy`, `temp-dir`, `remote:`
topic::taskfile::config::env-overrides     # every taskrc option has a `TASK_*` env var, e.g. `TASK_CONCURRENCY`, `TASK_OUTPUT` (v3.49+); flag > env var > taskrc
topic::taskfile::config::experiments       # opt in with `TASK_X_<NAME>=1`, a `.env` beside the root Taskfile, or `experiments:` in .taskrc.yml; e.g. `ENV_PRECEDENCE`, `GENTLE_FORCE`
topic::taskfile::config::temp-dir          # `--temp-dir` / `TASK_TEMP_DIR` / `temp-dir:` — move `.task/` (checksums, remote cache) out of the project (flag v3.52+)
topic::taskfile::config::color             # `--color=false`, `NO_COLOR=1`, `FORCE_COLOR=1`; on automatically when `CI=true`; `TASK_COLOR_*` set the ANSI codes
topic::taskfile::config::coreutils         # built-in `cp`, `mv`, `mkdir`, … so POSIX-style cmds run on Windows; `coreutils:` / `TASK_COREUTILS`, default `auto`
topic::taskfile::tooling::json-schema      # `# yaml-language-server: $schema=https://taskfile.dev/schema.json` — completion and validation of the Taskfile in the editor
topic::taskfile::tooling::vscode           # VS Code extension `task.vscode-task` — list and run tasks from the editor; needs Task v3.45.3+
```

---

## Make vs Task and Alternatives

```
topic::taskfile::compare::no-tabs          # Task: YAML, no tab-vs-space recipe trap that plagues Makefiles
topic::taskfile::compare::variables        # Task has real typed variables + Go templating + sprig; make has string-only macros and ~100 functions
topic::taskfile::compare::cross-platform   # Task: one binary, embedded shell — runs identically on Windows; make needs gmake + a POSIX shell
topic::taskfile::compare::deps-parallel    # Task deps default to parallel; make prereqs are dependency-ordered and parallel only with -j
topic::taskfile::compare::up-to-date       # both can skip up-to-date work: make uses mtime; Task defaults to checksums (clone/CI-safe)
topic::taskfile::compare::ubiquity         # make is preinstalled almost everywhere; Task must be installed — the main argument for sticking with make
topic::taskfile::compare::ecosystem        # make has decades of build-system integration (autotools, kernel); Task targets app/dev task running
topic::taskfile::alt::just                 # `just`: command runner with make-like syntax, no YAML, no up-to-date checks; closest competitor to Task
topic::taskfile::alt::mage                 # `mage`: task runner where tasks are Go functions; full language power, but Go-only and compiled
topic::taskfile::alt::npm-scripts          # npm/pnpm scripts: fine for JS repos; no dependency graph or up-to-date checks; Task is language-agnostic
topic::taskfile::alt::make                 # GNU make: incumbent; pick Task for cross-platform + readability, make for ubiquity + build-system depth
topic::taskfile::alt::evaluation           # choosing: Task for cross-platform dev automation; make for portability/zero-install; just for simple runners; mage for Go shops
topic::taskfile::alt::why-task             # Task wins when: Windows devs in the team, you want readable YAML, and you value built-in checksums + watch
```

---

## Common Patterns and Idioms

```
topic::taskfile::idiom::default-help       # `default:` task runs `task --list` so bare `task` prints available tasks; mirrors the Makefile help idiom
topic::taskfile::idiom::ci-pipeline        # a `ci:` task with `deps: [lint, test, build]` as the single CI entry point; CI calls `task ci`
topic::taskfile::idiom::ci-setup-task      # GitHub Actions: `go-task/setup-task@v2` with a pinned `version:`; under Actions, Task adds `::error` annotations on failure
topic::taskfile::idiom::docker-build       # `docker:build` task templating image tag from a git-describe dynamic var; orchestrate compose up/down
topic::taskfile::idiom::version-from-git   # `VERSION: { sh: git describe --tags --always --dirty }` — derive build version once per run
topic::taskfile::idiom::env-per-stage      # per-environment dotenv: `dotenv: ['.env.{{.ENV}}']` to load dev/staging/prod config by a var
topic::taskfile::idiom::cross-os-cmd       # `platforms:` + `OS` template func to branch a command across Windows and POSIX cleanly
topic::taskfile::idiom::wrap-tool          # wrap a CLI: `cmds: [go test {{.CLI_ARGS}}]` so `task test -- -run Foo` forwards flags
topic::taskfile::idiom::setup-once         # `setup:` task with `run: once` as a shared dep so expensive bootstrap runs a single time per invocation
topic::taskfile::idiom::generate-guard     # codegen task with `sources:`/`generates:` so it only regenerates when inputs change
topic::taskfile::idiom::namespaced-modules # split a big Taskfile into includes (docker, db, lint, ci) mounted under namespaces for maintainability
topic::taskfile::idiom::matrix-build       # `matrix:` to cross-compile across OS/arch in one task instead of a combinatorial list of commands
topic::taskfile::idiom::watch-test         # `task --watch test` (or `watch: true`) for a fast edit→test loop without external file watchers
topic::taskfile::idiom::global-tasks       # a `~/Taskfile.yml` + `task -g` for personal cross-project shortcuts (cleanup, scaffolding)
topic::taskfile::idiom::defer-teardown     # `defer:` to guarantee container/temp-file cleanup even when the task's commands fail midway
topic::taskfile::idiom::debug-task         # debug a task: `--dry` prints rendered cmds, `--verbose` shows skip reasons, `--summary` resolved vars, `{{spew .X}}` dumps a value
```

---

## Pitfalls and Anti-Patterns

```
topic::taskfile::pitfall::version-number   # a missing `version:` fails (exit 107) and `version: 2` is gone since v3.34; `3` and `'3'` both parse — quote it by convention
topic::taskfile::pitfall::deps-are-parallel # assuming `deps:` run in order — they run in PARALLEL; use ordered `cmds: [- task:]` for sequencing
topic::taskfile::pitfall::env-vs-vars      # confusing `{{.VAR}}` (template var) with `$VAR` (shell env); they're separate namespaces and resolve at different times
topic::taskfile::pitfall::cli-var-ignored  # a task's own `vars: { ENV: dev }` beats `task deploy ENV=prod`; write `ENV: '{{.ENV | default "dev"}}'` so the caller wins
topic::taskfile::pitfall::shell-out-to-task # `task other` inside `cmds` starts a new process: no `run: once` dedupe, no CLI flags; use `- task: other` instead
topic::taskfile::pitfall::shell-not-bash   # embedded shell is mvdan/sh, not bash; some bashisms (arrays, process substitution) may not behave identically
topic::taskfile::pitfall::dollar-timing    # `{{...}}` is expanded by Task BEFORE the shell runs; `$(...)`/`$VAR` are evaluated by the shell AFTER — mind ordering
topic::taskfile::pitfall::status-vs-precond # `status:` success SKIPS the task; `preconditions:` failure ABORTS it — swapping them inverts the logic
topic::taskfile::pitfall::checksum-dir     # forgetting to gitignore `.task/` commits machine-specific checksums; add `.task/` to .gitignore
topic::taskfile::pitfall::sources-missing  # a task with `generates` but no `sources` may always re-run or never skip as expected; declare both for incremental builds
topic::taskfile::pitfall::dynamic-var-cost # `{{.X}}` from a `sh:` dynamic var runs a command each invocation; expensive in hot/looped tasks — cache or simplify
topic::taskfile::pitfall::cli-args-quoting # `CLI_ARGS` is one raw string; `CLI_ARGS_LIST` (v3.44+) or `splitArgs` gives the shell-parsed arguments as a list
topic::taskfile::pitfall::run-once-scope    # `run: once` dedupes within a SINGLE `task` invocation, not across separate CLI runs; not a persistent cache
topic::taskfile::pitfall::include-cwd      # included tasks run relative to the root unless `dir:` is set on the include; surprising path bugs otherwise
topic::taskfile::pitfall::yaml-coercion    # YAML coerces `yes/no/on/off` to booleans and bare numbers to ints; quote string values that look like those
topic::taskfile::pitfall::silent-debugging # over-using `silent: true` hides the commands; drop it (or `--verbose`) when debugging why a task misbehaves
topic::taskfile::pitfall::not-make-replacement # Task is a task runner, not a full build system — large C/C++ DAGs with header deps still favor make/ninja
```

---

## Style and Conventions

```
topic::taskfile::style::namespace-colon    # namespace tasks with a colon: `docker:build`, `db:migrate` — matches how includes name their tasks
topic::taskfile::style::scripts-over-multiline # move long multi-line `cmds` shell blocks into script files and call them from the task
topic::taskfile::style::section-order      # conventional top-level key order: `version`, `includes`, `vars`, `env`, `dotenv`, `tasks`
topic::taskfile::style::task-kebab-case    # task names in lowercase kebab-case (`build-image`), with `:` only as the namespace separator
topic::taskfile::style::template-no-spaces # write template references without inner spaces: `{{.VAR}}`, not `{{ .VAR }}`
topic::taskfile::style::uppercase-vars     # variable names in UPPER_SNAKE_CASE (`IMAGE_TAG`) to tell them apart from task names
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Taskfile

Taskfile decks over-index on `bloom::remember` (which key declares
dependencies? what does `silent:` do?) and shallow `bloom::understand` (why are
`deps` parallel?). The practitioner gap is at `bloom::apply` — wiring a real
task with `sources`/`generates` checksum skipping, a `requires` guard on a
required variable, and a `defer` for teardown, all parameterized through
templating. The most underrepresented area is the **up-to-date model**: most
users treat Task as a plain command launcher and never configure
`sources`/`generates`/`status`, missing the incremental-build feature that
distinguishes it from a shell script. The `bloom::analyze` gap is sharpest
around the difference between `status` (skip-on-success), `if`
(skip-on-failure), and `preconditions` (abort-on-failure), and around the
template-time vs shell-time evaluation ordering of `{{...}}` versus `$(...)`.
The `bloom::evaluate` gap appears when choosing Task vs make vs just for a
given repo.

| Level               | Example card type                                                                                                                                                                                              |
|---------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which Taskfile key lists tasks that must run before a task's own commands?                                                                                                                                     |
| `bloom::understand` | Why do `deps:` run in parallel while a list of `- task:` entries under `cmds:` runs sequentially?                                                                                                              |
| `bloom::apply`      | Write a `build` task that compiles only when `src/**/*.go` changed (checksum method), reads the version from `git describe` via a dynamic var, requires a `TARGET` variable, and removes a temp dir on exit    |
| `bloom::analyze`    | A task with `status:` defined runs every time even though nothing changed. Walk the diagnostic: status command exit codes, checksum dir gitignored away, `method: none`, or `--force` left in a wrapper script |
| `bloom::evaluate`   | A polyglot team with Windows and macOS developers currently uses a Makefile that breaks on Windows. Evaluate migrating to Task vs just vs keeping make with gmake — justify on portability and maintenance     |

The `bloom::analyze` gap is sharpest across `uptodate::*`, `precond::*`, and
the templating-timing family (`tmpl::*`, `pitfall::dollar-timing`) — incorrect
mental models of when `{{...}}` expands versus when the shell runs produce
subtle bugs. The `bloom::evaluate` gap peaks in `compare::*` and `alt::*` —
choosing Task over make/just/mage for a codebase is a multi-year judgment.
