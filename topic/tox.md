# tox Tag Taxonomy

Tag taxonomy for tox — the Python test-automation and virtualenv management CLI — following the
`topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::tox` — all tox knowledge lives under this single root. Search with `tag:topic::tox*` to find every
card in the ecosystem.

**Scope:** Covers tox 4 as both a matrix test runner and a task runner: installation and auto-provisioning, the CLI
and its subcommands, the three config formats (`tox.ini`, `tox.toml`, `[tool.tox]` in `pyproject.toml`), the
`[testenv]` section and its inheritance, dependency declaration, commands and their execution model, the substitution
language, environment-variable isolation, generative environments and factor conditionals, PEP 517 packaging of the
project under test, interpreter discovery, parallel runs, labels, the plugin ecosystem (tox-uv above all), CI
integration, the standard environment recipes, the tox 3 → tox 4 migration, the comparison with nox/hatch/uv/make, and
the pitfalls that make a matrix pass while testing nothing. pytest itself, testing strategy, and packaging theory are
out of scope — see related files. tox is where a library's support matrix becomes something CI proves, through
isolation (a scrubbed environment and a built distribution) and one definition for laptop and pipeline.

**Version:** this taxonomy targets the **tox 4.x** line (4.68.4, 2026-12-13; Python 3.11+), checked 2026-12-14 against
the tox changelog and configuration reference. tox 4 (December 2022) was a ground-up rewrite: the plugin API changed
completely, config parsing became strict, and PEP 517 isolated builds became the default. Native TOML configuration
(`tox.toml` and a real `[tool.tox]` table) arrived in the 4.2x line, and since 4.59 INI (`tox.ini`, `setup.cfg`,
`legacy_tox_ini`) is deprecated and frozen: new features such as `product` env lists, `env_base` templates, and
`pylock` inputs land in TOML only. Config keys carry both a tox 3 and a tox 4 spelling (`setenv`/`set_env`); cards
should use the tox 4 name and mention the alias.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. `topic::tox::config::pyproject` is
justified; `topic::tox::config::files::pyproject` is not.

**Related files:**

- `python.md` — `topic::python::pytest::*` the runner tox invokes; `topic::python::tooling::*` and `::dist::*` the packaging concepts tox automates
- `toml.md` — `topic::toml::pyproject::*` the file `[tool.tox]` lives in and the build backend metadata tox reads

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Installation and Provisioning](#installation-and-provisioning)
- [Command Line Interface](#command-line-interface)
- [Configuration Files](#configuration-files)
- [Environments and Inheritance](#environments-and-inheritance)
- [Dependencies](#dependencies)
- [Commands](#commands)
- [Substitutions](#substitutions)
- [Environment Variables](#environment-variables)
- [Generative Environments and Factors](#generative-environments-and-factors)
- [Packaging the Project Under Test](#packaging-the-project-under-test)
- [Interpreter Discovery](#interpreter-discovery)
- [Parallel Execution](#parallel-execution)
- [Labels and Grouping](#labels-and-grouping)
- [Plugins](#plugins)
- [tox with uv](#tox-with-uv)
- [CI Integration](#ci-integration)
- [Environment Recipes](#environment-recipes)
- [tox 3 to tox 4 Migration](#tox-3-to-tox-4-migration)
- [Alternatives and Comparison](#alternatives-and-comparison)
- [Pitfalls and Anti-Patterns](#pitfalls-and-anti-patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

The mental model layer. Cards here answer "what is tox" and "why is it shaped this way."

```
topic::tox::concepts::what-it-is         # tox: a generic virtualenv management and test-automation CLI that runs a command set across many isolated Python environments
topic::tox::concepts::problem            # the problem: proving a package installs and passes on every interpreter and dependency combination it claims to support
topic::tox::concepts::matrix             # matrix testing: one config produces N environments (py311, py312, lint, docs), each built and run independently
topic::tox::concepts::four-steps         # per-environment lifecycle: create the venv → install deps → build and install the package → run commands
topic::tox::concepts::package-under-test # tox builds and installs *your project* into each env — it tests the distribution, not the source directory
topic::tox::concepts::isolation          # every env is a separate virtualenv under `.tox/<env_name>` with its own interpreter, dependencies, and variables
topic::tox::concepts::env-var-isolation  # the ambient environment is scrubbed: only an allowlist reaches commands, so a local shell cannot mask a CI failure
topic::tox::concepts::declarative        # the config declares environments; the CLI selects and runs them — the same file drives laptop and pipeline
topic::tox::concepts::task-runner        # second life as a task runner: lint, type, docs, build, and release envs sit beside the test matrix
topic::tox::concepts::frontend           # tox is a frontend, not a test runner: pytest/mypy/sphinx do the work, tox owns the environment they run in
topic::tox::concepts::ci-parity          # the payoff: `tox` is the whole CI test step, and developers run that exact definition locally
topic::tox::concepts::tox4-rewrite       # tox 4 (Dec 2022) is a rewrite — new internals, new plugin API, stricter config parsing, largely compatible INI
topic::tox::concepts::when-not           # overkill for a single-version app with one environment; `uv run pytest` suffices until a matrix or task envs appear
```

---

## Installation and Provisioning

```
topic::tox::install::pipx                # `pipx install tox` — the recommended install: tox lives in its own environment, not in the one it manages
topic::tox::install::uv-tool             # `uv tool install tox --with tox-uv` (or `uvx --with tox-uv tox`) — tox as a managed tool with its plugins attached
topic::tox::install::pip                 # `pip install tox` into a project venv works, but couples the runner to the environment it is supposed to create
topic::tox::install::requires            # `requires = ["tox>=4.21", "tox-uv"]` — tox auto-provisions a matching tox when the running one is too old or lacks plugins
topic::tox::install::min-version         # `min_version` (`minversion`) fails fast on an old tox; deprecated since 4.28 in favor of `requires = ["tox>=4.x"]`
topic::tox::install::provision-env       # the provisioned tox lives in `.tox/.tox`; `--no-provision` turns auto-provisioning into an error (and can dump the requirements)
topic::tox::install::pin-in-ci           # pin tox's own version in CI — strictness and defaults do move across 4.x releases
topic::tox::install::version-plugins     # `tox --version` prints tox's version *and* every loaded plugin — the first step when a plugin key is "unknown"
```

---

## Command Line Interface

```
topic::tox::cli::bare                    # bare `tox` runs every env in `env_list` in order and ends with a summary table of per-env result and duration
topic::tox::cli::run                     # tox 4 subcommands: `run` (`r`), `run-parallel` (`p`), `list` (`l`), `config` (`c`), `exec` (`e`), `devenv`, `depends`, `schema`, `quickstart`
topic::tox::cli::select                  # `-e py311` / `-e py311,lint` runs only the named envs; `-e ALL` expands to every defined env regardless of `env_list`
topic::tox::cli::factor-select           # `-f lint` / `-f py311 django42` selects by factor instead of exact name — the matrix-friendly filter
topic::tox::cli::list                    # `tox list` shows envs with descriptions; `-a`/`--listenvs-all` includes those not in `env_list`
topic::tox::cli::posargs                 # everything after `--` becomes `{posargs}`: `tox -e py311 -- -k test_login -x` forwards arguments into the command
topic::tox::cli::recreate                # `-r`/`--recreate` rebuilds environments from scratch — the fix when an env has drifted from its declaration
topic::tox::cli::notest                  # `--notest` builds and installs but skips `commands` — warms environments, or checks packaging alone
topic::tox::cli::devenv                  # `tox devenv -e py311 .venv` materializes a testenv as a normal editable venv an IDE can point at
topic::tox::cli::override                # `-x testenv:py311.deps+=pytest-xdist` overrides any config key from the command line without editing the file
topic::tox::cli::verbosity               # `-v`/`-vv` reveal install commands and env decisions; `-q` quiets output; `--result-json` writes a machine-readable report
topic::tox::cli::exit-code               # exit status is non-zero if any environment fails; the summary marks each env OK / FAIL / SKIP with its runtime
topic::tox::cli::config-dump             # `tox config -e <env>` prints the fully resolved configuration — inheritance applied and substitutions expanded
topic::tox::cli::depends-cmd             # `tox depends` renders the dependency graph between environments declared with `depends`
```

---

## Configuration Files

```
topic::tox::config::tox-ini              # `tox.ini` with `[tox]` and `[testenv*]` sections — the original format, still the most widely seen; INI is deprecated and frozen
topic::tox::config::pyproject            # `pyproject.toml` under `[tool.tox]` — native TOML config from the 4.2x line; keeps all project config in one file
topic::tox::config::tox-toml             # `tox.toml` — standalone TOML with the same keys as the INI, but typed values instead of parsed strings
topic::tox::config::legacy-ini-in-toml   # `[tool.tox] legacy_tox_ini = """..."""` — the older bridge embedding INI text inside pyproject.toml
topic::tox::config::setup-cfg            # `setup.cfg` `[tox:tox]` is still read by tox 4 but deprecated with the rest of INI; move it to `tox.toml` or `[tool.tox]`
topic::tox::config::discovery            # discovery order: tox.ini → setup.cfg → pyproject `[tool.tox]` → pyproject `legacy_tox_ini` → tox.toml, walking up from the cwd; `-c` targets another file
topic::tox::config::root-section         # `[tox]` (`[tool.tox]`) holds globals: `env_list`, `requires`, `skip_missing_interpreters`, `labels`; `min_version` is deprecated
topic::tox::config::env-list             # `env_list` (`envlist`) is the default set and order of environments a bare `tox` runs — not the set of envs that exist
topic::tox::config::tox-root             # `tox_root` is the config file's directory; every relative path in the config resolves against it
topic::tox::config::work-dir             # `work_dir` (default `{tox_root}/.tox`) holds the environments; `TOX_WORK_DIR` relocates it for containers or read-only trees
topic::tox::config::ini-vs-toml          # INI values are strings tox parses; TOML values carry real types — TOML removes a class of quoting and list-splitting mistakes
topic::tox::config::ini-deprecated       # INI (tox.ini, setup.cfg, legacy_tox_ini) is deprecated and frozen (4.59) — new features land in TOML only
topic::tox::config::gitignore            # `.tox/` is build output: gitignore it, never ship it, and expect it to be reconstructible from config alone
```

---

## Environments and Inheritance

```
topic::tox::testenv::base                # `[testenv]` is the base section every environment inherits — shared deps and commands belong here
topic::tox::testenv::specific            # `[testenv:lint]` overrides the base for one env; keys it does not set still fall back to `[testenv]`
topic::tox::testenv::generative-section  # `[testenv:py{311,312}-django{42,50}]` defines a whole block of environments in one section header
topic::tox::testenv::description         # `description` is what `tox list` prints — the cheapest documentation a repository can carry
topic::tox::testenv::env-dir             # `env_dir` (default `{work_dir}/{env_name}`) can be shared between envs to avoid building an identical environment twice
topic::tox::testenv::env-name            # `{env_name}` names the current environment — used in coverage file names, report paths, and per-env temp directories
topic::tox::testenv::skip-install        # `skip_install = true` for envs that don't need the package (lint, format, docs) — removes a build from the critical path
topic::tox::testenv::usedevelop          # `usedevelop = true` (tox 3 spelling) equals `package = editable`: install the project editable instead of building a wheel
topic::tox::testenv::change-dir          # `change_dir` (`changedir`) runs commands from another directory — necessary for docs builds, hazardous for tests
topic::tox::testenv::section-reuse       # `{[testenv:lint]deps}` copies a value from another section — the INI mechanism for sharing a list
topic::tox::testenv::base-key            # `base = testenv:integration` makes an env inherit from another named env instead of from `[testenv]`
topic::tox::testenv::runner              # `runner` picks the environment implementation — `virtualenv` by default, `uv-venv-runner` with tox-uv installed
topic::tox::testenv::recreate-key        # `recreate = true` rebuilds this env on every run — a blunt fix for environments holding unmanaged state
```

---

## Dependencies

```
topic::tox::deps::list                   # `deps` lists what to install *before* the package — PEP 508 requirement strings, pinned or ranged
topic::tox::deps::requirements-file      # `deps = -r requirements/test.txt` reuses an existing requirements file instead of duplicating pins in tox config
topic::tox::deps::constraints            # `deps = -c constraints.txt` applies constraints without adding requirements — how transitive versions get pinned
topic::tox::deps::extras                 # `extras = test,docs` installs the project's own optional-dependency groups rather than restating them
topic::tox::deps::dependency-groups      # `dependency_groups = ["test"]` consumes PEP 735 `[dependency-groups]` from pyproject.toml (recent 4.x)
topic::tox::deps::pylock                 # pylock = "pylock.toml" (4.44): a PEP 751 lock file as input, exclusive with deps, filtered by extras, groups, markers
topic::tox::deps::factor-conditional     # `django42: Django>=4.2,<5` — a factor prefix limits a dependency to environments carrying that factor
topic::tox::deps::negated-factor         # `!py39: tomli-w` applies to every environment *without* the factor — the "everything except" form
topic::tox::deps::change-detection       # tox re-installs when `deps` values change, but not when a referenced requirements file's contents change — `-r` is the fix
topic::tox::deps::install-command        # `install_command` replaces the default `python -I -m pip install {opts} {packages}` — the hook for another installer or index
topic::tox::deps::pip-pre                # `pip_pre = true` allows pre-release versions when resolving this environment
topic::tox::deps::download               # `download = true` upgrades pip/setuptools/wheel inside the fresh env before anything else is installed
topic::tox::deps::pin-philosophy         # libraries test against ranges to catch upstream breakage early; applications test against pins — tox serves both, the repo must choose
```

---

## Commands

```
topic::tox::commands::basic              # `commands` is a newline-separated list; each line is one process, run in order, with the env's bin directory first on PATH
topic::tox::commands::failure            # a non-zero exit marks the environment FAIL and stops it — later command lines do not run
topic::tox::commands::ignore-prefix      # a leading `-` ignores that line's exit code (`- coverage report`); keep it rare, it hides real failures
topic::tox::commands::pre-post           # `commands_pre` and `commands_post` bracket `commands`; `commands_post` still runs after a failure, which is what makes cleanup reliable
topic::tox::commands::lifecycle-hooks    # extra_setup_commands (4.37), recreate_commands (4.42), commands_retry (4.40), interrupt_post_commands (4.50)
topic::tox::commands::posargs            # `pytest {posargs}` forwards CLI arguments; `{posargs:tests}` supplies a default when none were given
topic::tox::commands::allowlist          # `allowlist_externals` permits commands from outside the env (`git`, `make`, `docker`) — without it tox warns about the escape
topic::tox::commands::envpython          # invoke `python` (resolved to the env's interpreter), never a system path — running inside the env is the entire point
topic::tox::commands::ignore-outcome     # `ignore_outcome = true` reports the env's failure as a warning — for experimental or allowed-to-fail environments
topic::tox::commands::no-shell           # commands are not run through a shell: no pipes, `&&`, redirection, or globbing — call a script instead
topic::tox::commands::quoting            # arguments are split shell-like; quote values containing spaces, and remember substitutions expand *before* the split
topic::tox::commands::multiline          # a single command can span lines with a trailing backslash — used for long pytest or mypy invocations
topic::tox::commands::result-propagation # every failing env is reported, not just the first; the run's exit code is the aggregate
```

---

## Substitutions

```
topic::tox::subst::tox-root              # `{tox_root}` (`{toxinidir}`) — the config file's directory, and the anchor for relative paths in commands
topic::tox::subst::env-dir               # `{env_dir}` is this environment's directory; `{env_tmp_dir}` is per-run scratch space tox clears for you
topic::tox::subst::env-python            # `{env_python}` and `{env_bin_dir}` — the env's interpreter and script directory, correct on Windows and POSIX alike
topic::tox::subst::posargs               # `{posargs}` expands to the arguments after `--`; `{posargs:default}` supplies a fallback value
topic::tox::subst::env-var               # `{env:NAME}` reads an environment variable, `{env:NAME:fallback}` defaults it; missing with no default is a config error
topic::tox::subst::section-key           # `{[section]key}` pulls a value from another section — the INI answer to shared lists
topic::tox::subst::path-sep              # `{/}` is the OS path separator and `{:}` the path-list separator — how one config stays cross-platform
topic::tox::subst::package               # `{package}` is the built distribution's path; `{work_dir}` and `{env_name}` complete the everyday set
topic::tox::subst::tty                   # `{tty:on:off}` chooses a value depending on whether tox has a terminal — typically for `--color` flags
topic::tox::subst::escaping              # `\{` escapes a literal brace; unescaped braces inside a regex or format string are the usual substitution error
topic::tox::subst::toml-if               # { replace = "if", condition = "factor.linux and env.CI", then = ..., else = ... } — TOML's factor conditionals
topic::tox::subst::lazy-resolution       # substitutions resolve per environment and recursively — `tox config -e <env>` is how you see the final value
```

---

## Environment Variables

```
topic::tox::envvars::isolation           # commands see a scrubbed environment: a small default set plus whatever `pass_env` allows — deliberate, not a bug
topic::tox::envvars::pass-env            # `pass_env` (`passenv`) forwards named variables from the caller; glob patterns like `AWS_*` are supported
topic::tox::envvars::defaults-passed     # PATH, LANG, PIP_*, CI, and a handful of platform essentials pass through without being listed
topic::tox::envvars::set-env             # `set_env` (`setenv`) defines variables for the env: `PYTHONPATH=`, `COVERAGE_FILE={env_dir}/.coverage`, settings modules
topic::tox::envvars::set-env-file        # `set_env = file|{tox_root}/.env` loads variables from a dotenv-style file instead of listing them inline
topic::tox::envvars::factor-conditional  # `set_env` and `pass_env` accept factor prefixes, so one base section varies correctly per matrix cell
topic::tox::envvars::pythonhashseed      # tox randomizes `PYTHONHASHSEED` per run to expose hash-order dependence; `--hashseed` pins it to reproduce a failure
topic::tox::envvars::tox-env-vars        # tox's own knobs: `TOX_WORK_DIR`, `TOX_SKIP_ENV`, `TOX_OVERRIDE`, `TOX_PARALLEL_NO_SPINNER`, legacy `TOXENV`
topic::tox::envvars::exported-names      # tox exports `TOX_ENV_NAME` and `TOX_ENV_DIR` into commands — how a script learns which matrix cell it is in
topic::tox::envvars::pythonpath-trap     # a `PYTHONPATH` leaking in from the shell lets tests import the source tree and quietly defeats installed-package testing
topic::tox::envvars::secrets             # never inline secrets in `set_env`; forward them from the CI secret store with `pass_env`
```

---

## Generative Environments and Factors

```
topic::tox::factors::what                # an environment name is a `-`-separated list of factors: `py311-django42-postgres` carries three
topic::tox::factors::generative-env-list # `env_list = py{310,311,312}-django{42,50}` expands to the cross product — the whole matrix in one line
topic::tox::factors::py-factor           # a `pyXY` factor implies the interpreter: `py312` means CPython 3.12; `pypy311` and free-threaded builds follow the same rule
topic::tox::factors::conditional-values  # factor-prefixed `deps`, `set_env`, and `commands` lines let a single `[testenv]` serve the entire matrix
topic::tox::factors::negation            # `!django50: ...` applies to every env lacking the factor — how "all but the newest" is expressed
topic::tox::factors::multi-factor        # `py311-django42: ...` requires *both* factors present, narrowing a value to specific matrix cells
topic::tox::factors::exclusion           # INI has no "minus" operator — enumerate `env_list`; in TOML, `product` takes an `exclude` list (4.43)
topic::tox::factors::toml-product        # env_list = [{ product = [["3.13", "3.14"], ["django42", "django50"]], exclude = [...] }] (4.43); range dicts { prefix, start, stop }
topic::tox::factors::env-base            # [env_base.test] with factors = [...] (4.46): a named template generating test-3.13, test-3.14; lookup env → env_base → env_run_base
topic::tox::factors::readability-limit   # three generative dimensions produce dozens of envs; past that, explicit sections or a CI-side matrix read better
topic::tox::factors::naming-convention   # factor names become CI job names and `-f` filter keys — choose short, stable, meaningful ones
```

---

## Packaging the Project Under Test

```
topic::tox::package::why                 # tox builds and installs a distribution so tests catch missing package data, bad entry points, and broken metadata
topic::tox::package::pep517              # PEP 517/518 isolated builds are the tox 4 default; tox 3's `isolated_build` opt-in is now a no-op key
topic::tox::package::modes               # `package = wheel` (default), `sdist`, `sdist-wheel`, `editable`, `editable-legacy`, `deps-only`, `skip`, `external` — chosen per environment
topic::tox::package::wheel-vs-sdist      # an `sdist` env proves the source archive is complete (MANIFEST, build files); wheels are faster and what consumers install
topic::tox::package::pkg-env             # the build runs in a hidden `.pkg` environment holding the backend's build requirements, shared across test envs
topic::tox::package::wheel-build-env     # `wheel_build_env` shares one built wheel between compatible environments instead of rebuilding per env
topic::tox::package::installpkg          # `--installpkg dist/pkg-1.0-py3-none-any.whl` installs a prebuilt artifact — the "build once, test everywhere" CI pattern
topic::tox::package::src-layout          # a `src/` layout plus tox is the strongest guarantee that tests import the installed package, not the working directory
topic::tox::package::no-build            # `package = skip` / `skip_install` for lint and docs envs — building the project there is pure latency
topic::tox::package::external            # `package = external` with `package_env` lets another environment or an external step produce the artifact tox installs
topic::tox::package::backend-agnostic    # setuptools, hatchling, flit, poetry-core, uv_build — tox reads `[build-system]` and is indifferent to the backend
```

---

## Interpreter Discovery

```
topic::tox::interp::basepython             # `base_python` (`basepython`) names the interpreter: `python3.12`, an absolute path, or a spec tox resolves
topic::tox::interp::default-base-python    # default_base_python (4.42) and base_python_file = ".python-version" (4.51): the interpreter when no factor names one
topic::tox::interp::implicit               # the `pyXY` factor sets `base_python` implicitly — setting it in `[testenv]` pins the whole matrix to one interpreter, usually by mistake
topic::tox::interp::conflict               # `ignore_base_python_conflict = true` lets the env name win over a conflicting `base_python` rather than erroring out
topic::tox::interp::discovery              # discovery runs through virtualenv: PATH, the running interpreter, the Windows `py` launcher, and (with tox-uv) uv's managed builds
topic::tox::interp::skip-missing           # `skip_missing_interpreters = true` turns "3.9 not installed" into SKIP instead of FAIL — reasonable locally
topic::tox::interp::ci-strict              # set `skip_missing_interpreters = false` in CI so a missing interpreter fails the build instead of quietly passing
topic::tox::interp::multiple-installed     # every interpreter in the matrix must already exist on the machine — pyenv, uv, deadsnakes, or one CI job per version supplies them
topic::tox::interp::other-implementations  # `pypy311`, `graalpy`, and free-threaded CPython are addressable as factors; the matrix is not CPython-only
topic::tox::interp::not-a-version-manager  # tox does not install interpreters itself (tox-uv aside) — provisioning them belongs to the environment around it
```

---

## Parallel Execution

```
topic::tox::parallel::run                # `tox run-parallel` (`tox p`, or `-p`) runs environments concurrently; `-p auto` sizes the pool from the CPU count
topic::tox::parallel::output             # parallel output is buffered and flushed per env at the end; `--parallel-show-output` streams it live while debugging
topic::tox::parallel::depends            # `depends = py311, py312` orders one env after others (typically a `coverage` env) — ordering only, not data passing
topic::tox::parallel::no-spinner         # `--parallel-no-spinner` (or `TOX_PARALLEL_NO_SPINNER=1`) keeps CI logs readable
topic::tox::parallel::shared-state       # parallel envs share one filesystem: coverage files, temp dirs, databases, and ports must be namespaced per environment
topic::tox::parallel::not-free           # parallelism multiplies installs, memory, and network use; on a two-core runner it is often slower than sequential
topic::tox::parallel::ci-alternative     # in CI, one environment per job usually beats tox's own parallelism — better isolation, clearer per-version reporting
```

---

## Labels and Grouping

```
topic::tox::labels::define               # `labels = {test = ["py311","py312"], static = ["lint","type"]}` groups environments by purpose in the root section
topic::tox::labels::per-env              # an environment can declare its own `labels = ["fast"]`, letting groups be composed from the env side
topic::tox::labels::run                  # `tox -m static` runs every environment carrying that label
topic::tox::labels::vs-env-list          # `env_list` is what a bare `tox` runs; labels are named subsets for humans and CI steps — complementary, not alternatives
topic::tox::labels::vs-factors           # `-f` filters by factor (a matrix dimension), `-m` by label (a curated group) — two different selection axes
```

---

## Plugins

```
topic::tox::plugins::model               # plugins are pluggy hooks discovered through entry points; `requires` makes tox provision them automatically
topic::tox::plugins::tox-uv              # tox-uv: replaces virtualenv and pip with uv for env creation and installs — usually the single largest speedup available
topic::tox::plugins::tox-gh              # tox-gh (and the older tox-gh-actions): maps the CI job's Python version onto the right tox environments
topic::tox::plugins::tox-docker          # tox-docker: starts container-backed services for an env's lifetime and exports their host ports as variables
topic::tox::plugins::tox-current-env     # tox-current-env: run testenv commands in the current interpreter with no venv — how distribution packagers reuse a tox config
topic::tox::plugins::tox-ini-fmt         # tox-ini-fmt: formats and orders tox.ini; a pre-commit hook rather than a runtime plugin
topic::tox::plugins::ecosystem           # tox-extra, tox-conda, tox-pdm, tox-ansible — check for an existing plugin before writing custom glue
topic::tox::plugins::api-break           # tox 4 replaced the tox 3 plugin API outright — a plugin without a 4.x release simply does not load
topic::tox::plugins::write-your-own      # a local plugin is a small pluggy module registered by entry point; hooks cover config, env setup, and reporting
```

---

## tox with uv

```
topic::tox::uv::why                      # tox's wall-clock cost is dominated by creating envs and installing deps — uv shrinks both, turning minutes into seconds
topic::tox::uv::venv-runner              # `runner = uv-venv-runner` (tox-uv's default once installed) creates envs with `uv venv` and installs with `uv pip`
topic::tox::uv::lock-runner              # `runner = uv-venv-lock-runner` runs `uv sync` against `uv.lock`, so the env matches the project's locked resolution exactly
topic::tox::uv::sync-flags               # `uv_sync_flags = --no-editable, --group test` tunes what the lock runner installs into the environment
topic::tox::uv::resolution               # `uv_resolution = lowest-direct` builds a "minimum supported versions" env — the check that catches missing lower bounds
topic::tox::uv::python-download          # tox-uv can fetch a managed CPython for a missing interpreter, removing the "install every Python first" prerequisite
topic::tox::uv::env-passthrough          # `UV_*` variables (index URLs, tokens, cache dir) must be listed in `pass_env` before they reach the installer
topic::tox::uv::vs-uv-alone              # uv alone gives one locked env; tox plus uv keeps the matrix and the task environments while borrowing uv's speed
```

---

## CI Integration

```
topic::tox::ci::same-config              # the whole CI test step is `tox` — no install logic duplicated between the workflow file and the repository
topic::tox::ci::matrix-per-job           # the standard shape: a CI matrix over Python versions, `setup-python`, then one tox env per job
topic::tox::ci::py-shortcut              # `tox -e py` uses whichever interpreter is running tox — the trick that lets one workflow step serve every matrix cell
topic::tox::ci::tox-gh-mapping           # tox-gh maps `3.12 = py312, type` so a job runs its test env plus its share of the static envs
topic::tox::ci::static-jobs              # run lint, type, and docs environments in their own fast job instead of inside every matrix cell
topic::tox::ci::coverage-combine         # each env writes `COVERAGE_FILE={env_dir}/.coverage`; a `coverage` env with `depends` combines them and enforces a threshold
topic::tox::ci::cache                    # cache the package or uv cache, not `.tox` itself — a restored environment directory is a hard-to-debug source of stale results
topic::tox::ci::fail-fast-off            # `fail-fast: false` on the CI matrix: you want to see every interpreter that broke, not just the first
topic::tox::ci::build-once               # build the distribution once, then `tox --installpkg dist/*.whl` everywhere — every job tests the artifact you will publish
topic::tox::ci::pre-commit-split         # formatting belongs in pre-commit; a `lint` env that calls `pre-commit run --all-files` keeps a single entry point
```

---

## Environment Recipes

```
topic::tox::recipes::test                # `[testenv]` with `deps = pytest` and `commands = pytest {posargs}` — the base every other recipe extends
topic::tox::recipes::lint                # `[testenv:lint]` with `skip_install = true` and `commands = ruff check .` — no build, fastest possible feedback
topic::tox::recipes::type                # `[testenv:type]` runs mypy against the *installed* package with stub packages in `deps`, so checking matches runtime
topic::tox::recipes::docs                # `[testenv:docs]` with `change_dir = docs` and a Sphinx build; `-W` promotes warnings to failures
topic::tox::recipes::coverage            # a `coverage` env that `depends` on the matrix, combines per-env data files, and fails under a threshold
topic::tox::recipes::integration         # a separate env with `pass_env` for service URLs and `commands = pytest -m integration`, so unit runs stay fast
topic::tox::recipes::build-release       # `[testenv:build]` with `skip_install = true` running `python -m build` and `twine check dist/*`
topic::tox::recipes::dev                 # `tox devenv -e dev .venv` builds the IDE's environment from the same declarations CI uses
topic::tox::recipes::lowest              # a `lowest` env pinning minimum versions (or `uv_resolution = lowest-direct`) to prove the declared floors are real
```

---

## tox 3 to tox 4 Migration

```
topic::tox::migrate::mostly-compatible   # most tox 3 configs run unchanged on tox 4; breakage clusters in plugins, exotic substitutions, and previously ignored keys
topic::tox::migrate::key-renames         # keys gained snake_case names — `setenv`→`set_env`, `passenv`→`pass_env`, `changedir`→`change_dir`; the old spellings still work
topic::tox::migrate::allowlist           # `whitelist_externals` became `allowlist_externals` — a rename that must actually be applied
topic::tox::migrate::isolated-build      # `isolated_build = true` is the tox 4 default and the key is inert; PEP 517 builds are no longer opt-in
topic::tox::migrate::setup-cfg           # `[tox:tox]` in `setup.cfg` still works in tox 4 but is deprecated INI; migrate it to `tox.toml` or `[tool.tox]`
topic::tox::migrate::strict-config       # tox 4 errors on unknown or malformed keys tox 3 ignored — the first run after upgrading is where they all surface
topic::tox::migrate::plugin-rewrite      # tox 3 plugins do not load on tox 4; verify every plugin has a 4.x release before upgrading a repository's CI
topic::tox::migrate::parallel-flags      # `--parallel--safe-build` is gone — parallel builds are safe by default in tox 4
topic::tox::migrate::env-var-changes     # `TOXENV` still selects environments, but `-e` and `TOX_OVERRIDE` are the tox 4 idioms
topic::tox::migrate::checklist           # upgrade order: pin tox 4 → `tox config` to inspect resolution → fix reported errors → verify plugins → only then rewrite config
```

---

## Alternatives and Comparison

```
topic::tox::vs::nox                      # nox: the same job configured in Python (`noxfile.py`) — full expressiveness and debuggability instead of a declarative file
topic::tox::vs::nox-choose               # choose nox when environment logic needs branching or reuse; choose tox when a declarative matrix and its plugins suffice
topic::tox::vs::hatch                    # hatch environments: matrix and scripts inside the packaging tool — one tool fewer if you use hatch, a smaller plugin ecosystem
topic::tox::vs::uv-run                   # `uv run` gives one fast locked env with no matrix and no task envs — the right choice until a second combination is needed
topic::tox::vs::make                     # make/just/Task orchestrate commands but do not create or isolate environments — they usually call tox rather than replace it
topic::tox::vs::ci-matrix                # a CI-only matrix duplicates environment logic in YAML and cannot be run locally; tox keeps one definition for both
topic::tox::vs::pytest-alone             # pytest runs tests in whatever environment you are in; tox decides *which* environment — complements, not competitors
topic::tox::vs::decision                 # decision rule: several interpreters or dependency sets, or several isolated task envs ⇒ tox/nox; otherwise one locked env
```

---

## Pitfalls and Anti-Patterns

```
topic::tox::pitfall::testing-source      # tests importing the source tree instead of the installed package — a flat layout, a leaked PYTHONPATH, or `change_dir` to the root
topic::tox::pitfall::missing-posargs     # `commands = pytest` without `{posargs}` makes `tox -- -k foo` silently ignore the filter — the most common omission
topic::tox::pitfall::skip-missing-ci     # `skip_missing_interpreters = true` in CI turns an uninstalled Python into a green build that ran nothing
topic::tox::pitfall::stale-env           # drift tox cannot detect (requirements file contents, transitive updates) — `-r` or an explicit recreate policy is the fix
topic::tox::pitfall::broad-passenv       # `pass_env = *` restores exactly the isolation problem tox exists to solve; forward specific variables instead
topic::tox::pitfall::shell-syntax        # pipes, `&&`, redirection, and globs in `commands` do not work — there is no shell; move them into a script
topic::tox::pitfall::external-commands   # calling `git`/`make`/`docker` without `allowlist_externals` reaches outside the env and makes results machine-dependent
topic::tox::pitfall::slow-matrix         # a full local matrix costs minutes of environment creation; answer with `-e`, `-p`, and tox-uv rather than abandoning tox
topic::tox::pitfall::duplicate-ci-logic  # re-implementing install steps in the workflow beside tox — the two drift and local runs stop matching CI
topic::tox::pitfall::coverage-clobber    # parallel envs writing one `.coverage` file overwrite each other; set `COVERAGE_FILE` per env and combine deliberately
topic::tox::pitfall::deps-vs-extras      # restating the project's own extras inside `deps` lets the two drift — use `extras`/`dependency_groups` for one source of truth
topic::tox::pitfall::everything-in-tox   # using tox as a general script runner (deploys, git operations) builds Python environments for tasks that need none
topic::tox::pitfall::tox-in-project-env  # installing tox into the project's own venv makes the runner a dependency of the thing it is supposed to test
topic::tox::pitfall::unpinned-tox        # an unpinned tox in CI lets a 4.x release change config strictness and break a build that changed nothing
```

---

## Bloom's Guidance

### Bloom's — the most common gap for tox

tox decks fill with `bloom::remember` cards — which key renamed to what, what `-r` does, where `.tox` lives — because the
config surface is a finite list and easy to quiz. That is the least useful half. The real gap is `bloom::understand` on
the two ideas that justify the tool at all: that tox tests a *built distribution* rather than the working tree, and that
the environment is *scrubbed* rather than inherited. Someone who has not internalized those two writes a config that runs
green and proves nothing. `bloom::apply` is where the work is — a matrix with factor-conditional dependencies, a coverage
env that combines under parallel execution, a CI workflow that builds once and installs everywhere. `bloom::analyze` is
the diagnosis skill and the sharpest gap of all, because tox's characteristic failure is silent: the suite passed, but
against the source tree, or against an interpreter that was never installed, or with a stale environment nothing
invalidated.

| Level               | Example card type                                                                                                          |
|---------------------|----------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which config key allows a command that does not live inside the environment?                                               |
| `bloom::understand` | Why does tox build and install the project instead of running tests directly against the source directory?                 |
| `bloom::apply`      | Write a matrix testing three Python versions against two Django versions, with the Django pin varying by factor            |
| `bloom::analyze`    | CI is green on py39 but the interpreter is not installed on the runner. Name the setting responsible and its correct value |
| `bloom::evaluate`   | For a single-version internal service already using uv, evaluate adopting tox versus keeping `uv run` — state criteria     |
