# uv Tag Taxonomy

Tag taxonomy for uv — the Rust-based Python package and project manager from
Astral — following the `topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::uv` — all uv knowledge lives under this single root. Search with `tag:topic::uv*` to find every card
in the ecosystem.

**Scope:** Covers uv as a single binary that replaces a stack of Python tools: the project interface (`uv
init`/`add`/`sync`/`run`/`lock`), `pyproject.toml` and dependency groups, the universal `uv.lock` file, virtual
environment management, Python interpreter installation and pinning, the resolver and its strategies, dependency
sources and alternative indexes, the pip-compatible interface (`uv pip`), ephemeral and installed tools (`uvx`), PEP
723 single-file scripts, Cargo-style workspaces, building and publishing distributions, the global cache and why uv is
fast, configuration files and `UV_*` environment variables, credentials (`uv auth`), the preview `uv format`/`uv
check`/`uv audit` wrappers around Ruff, ty, and OSV, CI and container usage, migration from
pip/pip-tools/Poetry/pipx/pyenv, and the pitfalls that bite in practice. The Python language itself, packaging
standards theory, and generic dependency-management strategy are out of scope — see related files. uv collapses pip,
pip-tools, virtualenv, pyenv, pipx, poetry, and twine into one tool with one lockfile, so the file stresses where its
model differs from pip's: universal locking, `uv run` instead of activation, managed interpreters, and a global linked
(clone or hardlink) cache.

**Version:** uv is pre-1.0 and moves fast. The taxonomy targets the **0.13.x** line (0.13.15, released 2026-12-12),
checked 2026-12-14 against the uv changelogs for 0.10.x–0.13.x and the CLI and settings references at
`docs.astral.sh/uv`. Breaking changes land in minor releases: 0.10 (`uv venv` needs `--clear` to replace an env, one
`default` index, `uv python upgrade` and `extra-build-dependencies` stable), 0.11 (certificates verified through the OS,
`--system-certs`), 0.12 (`uv init` makes a packaged `src/` project, `--prerelease if-necessary` is the default, stricter
hashes and archives), 0.13 (Python 3.15 is the default download, a new cache format). `uv format`, `uv check`,
`uv audit`, and `pylock.toml` installs are still preview. Older material may still show `--index-url`/`extra-index-url`,
`[tool.uv] dev-dependencies`, `--native-tls`, and a flat `main.py` from `uv init`. Cards on fast-moving surfaces
(preview flags, defaults) should note the version they describe.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. `topic::uv::resolve::strategy` is
justified; `topic::uv::project::commands::add` is not — use `topic::uv::project::add` instead.

**Related files:**

- `python.md` — `topic::python::*` the language and ecosystem uv manages; `topic::python::tooling::venv` and `::packaging` are the parent concepts
- `toml.md` — `topic::toml::pyproject::*` owns the standard `pyproject.toml` schema (`[project]` dependencies,
  extras, `[dependency-groups]` and group includes, `[build-system]`); this file keeps how uv reads and acts on it

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Installation and Updates](#installation-and-updates)
- [Project Interface](#project-interface)
- [pyproject.toml and Metadata](#pyprojecttoml-and-metadata)
- [The Lockfile](#the-lockfile)
- [Virtual Environments](#virtual-environments)
- [Python Version Management](#python-version-management)
- [Dependency Resolution](#dependency-resolution)
- [Dependency Sources](#dependency-sources)
- [Indexes and Authentication](#indexes-and-authentication)
- [The pip Interface](#the-pip-interface)
- [Tools and uvx](#tools-and-uvx)
- [Scripts and Inline Metadata](#scripts-and-inline-metadata)
- [Workspaces](#workspaces)
- [Building and Publishing](#building-and-publishing)
- [Cache and Performance](#cache-and-performance)
- [Configuration and Environment Variables](#configuration-and-environment-variables)
- [CI/CD and Containers](#cicd-and-containers)
- [Migration and Tool Comparison](#migration-and-tool-comparison)
- [Pitfalls and Anti-Patterns](#pitfalls-and-anti-patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

The mental model layer. Cards here answer "what is uv" and "why is it shaped this way."

```
topic::uv::concepts::what-it-is         # uv: single-binary Python package and project manager from Astral (the Ruff vendor), written in Rust
topic::uv::concepts::one-tool           # replaces pip + pip-tools + virtualenv + pyenv + pipx + poetry + build/twine with one CLI and one lockfile
topic::uv::concepts::single-binary      # ships as a static binary with no Python bootstrap — uv itself does not need a Python interpreter to run
topic::uv::concepts::two-interfaces     # two layers: the high-level project interface (uv add/sync/run) and the low-level pip interface (uv pip)
topic::uv::concepts::three-workflows    # three ways to work: projects (pyproject.toml), scripts (PEP 723 inline metadata), tools (uvx)
topic::uv::concepts::project            # project: a directory with pyproject.toml, a uv.lock, and a managed .venv that uv keeps in sync
topic::uv::concepts::declarative        # declarative model: pyproject.toml states intent, uv.lock records the resolution, .venv is derived and disposable
topic::uv::concepts::not-a-pip-wrapper  # uv is a reimplementation, not a pip wrapper — pip is never invoked; behavior is compatible, not identical
topic::uv::concepts::universal-lock     # uv resolves for all platforms at once (universal resolution), unlike pip-tools' per-platform requirements.txt
topic::uv::concepts::speed-claim        # 10–100× faster than pip in Astral's benchmarks; the practical effect is that installs stop being a build stage
topic::uv::concepts::pre-one-zero       # pre-1.0: breaking changes land in minor releases; pin uv's own version in CI and Docker images
topic::uv::concepts::standards-based    # built on PEPs (517/518/621/723/735) not a bespoke format — pyproject.toml stays portable to other tools
```

---

## Installation and Updates

```
topic::uv::install::standalone          # standalone installer: `curl -LsSf https://astral.sh/uv/install.sh | sh` (Windows: irm ... | iex) — no Python needed
topic::uv::install::homebrew            # `brew install uv` on macOS/Linux; managed by Homebrew, so `uv self update` is disabled
topic::uv::install::pipx-pip            # `pipx install uv` / `pip install uv` — works, but bootstraps uv inside a Python env you also want uv to manage
topic::uv::install::version-pin         # pin a specific uv version in the installer URL (`.../uv/0.13.15/install.sh`) for reproducible CI images; the installer verifies checksums
topic::uv::install::self-update         # `uv self update` — upgrades the binary in place; only for standalone installs, not package-manager installs
topic::uv::install::self-version        # `uv self version` reports uv's own version; `uv version` reports the *project's* version — distinct commands
topic::uv::install::shell-completion    # `uv generate-shell-completion <shell>` — source the output from .zshrc/.bashrc for tab completion
topic::uv::install::uninstall           # `uv cache clean` + `uv tool dir`/`uv python dir` removal, then delete the binary — cache and tools outlive uninstall
topic::uv::install::docker-image        # official images at `ghcr.io/astral-sh/uv` (distroless binary-only, python:*-based, and hardened `*-dhi` variants); tags for retired distros/Pythons are dropped
topic::uv::install::binary-copy         # `COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv` — the standard way to add uv to any Dockerfile
```

---

## Project Interface

The high-level, lockfile-driven workflow. This is the layer to reach for by default.

```
topic::uv::project::init                # `uv init [name]` — scaffold pyproject.toml, README, .python-version, a git repo, and (since 0.12) a packaged `src/<pkg>/` with a `uv_build` `[build-system]` and `[project.scripts]`
topic::uv::project::init-flavours       # `uv init --app` (default, packaged since 0.12), `--no-package` (flat `main.py`, virtual project), `--lib`, `--script`, `--bare`, `--build-backend` — pick the layout up front
topic::uv::project::add                 # `uv add <pkg>` — add to pyproject.toml, update uv.lock, and sync .venv in one step
topic::uv::project::add-groups          # `uv add --dev <pkg>` / `--group <name>` / `--optional <extra>` — target a dependency group instead of the main list
topic::uv::project::add-constraints     # `uv add "httpx>=0.27,<1"` — a typed constraint lands in pyproject.toml as written; with none, uv writes `>=<latest>` (see `project::add-bounds`)
topic::uv::project::add-bounds          # `uv add --bounds lower|major|minor|exact`, `[tool.uv] add-bounds = "major"` — the bound uv writes when you type no constraint (`>=<latest>` by default)
topic::uv::project::remove              # `uv remove <pkg>` — drop from pyproject.toml, re-lock, and prune the environment
topic::uv::project::sync                # `uv sync` — make .venv match uv.lock exactly; installs, upgrades, AND removes extraneous packages
topic::uv::project::sync-selection      # `uv sync --no-dev`, `--group docs`, `--all-groups`, `--extra gpu`, `--all-extras` — control what enters the environment
topic::uv::project::sync-check          # `uv sync --check` / `--dry-run` — report whether uv.lock or .venv would change, modify nothing, exit 1 when stale
topic::uv::project::lock                # `uv lock` — resolve and write uv.lock without touching the environment; the "plan" half of add/sync
topic::uv::project::run                 # `uv run <cmd>` — sync if needed, then execute inside .venv; no activation, always up to date
topic::uv::project::run-with            # `uv run --with rich script.py` — inject an extra dependency for this invocation only, leaving pyproject.toml untouched
topic::uv::project::run-no-sync         # `uv run --no-sync` / `--frozen` — skip the implicit sync/lock when startup latency matters or the lock is intentionally stale
topic::uv::project::tree                # `uv tree` — render the resolved dependency graph; `--depth`, `--package`, `--invert` to trace why something is present
topic::uv::project::export              # `uv export --format requirements.txt` (alias `requirements-txt`) — emit a requirements file for tools that cannot read uv.lock
topic::uv::project::export-formats      # `uv export --format requirements.txt|pylock.toml|cyclonedx1.5` (SBOM, preview); format inferred from `-o`; `--emit-index-url`
topic::uv::project::format              # `uv format` (preview) — run the Ruff formatter over the project; `--check`, `--diff`, `-- --line-length 100` passes Ruff options
topic::uv::project::check               # `uv check` (preview) — type-check with ty in the synced env; `--no-sync`, `--all-packages`, `--script`
topic::uv::project::audit               # `uv audit` (preview) — check locked deps against OSV advisories; `--ignore`, `[tool.uv.audit]`, `--output-format json|sarif`; `uv tool audit` for tools
topic::uv::project::version             # `uv version` reads the project version; `uv version --bump minor` edits pyproject.toml and re-locks
topic::uv::project::discovery           # uv walks up from the cwd to find pyproject.toml; `uv run dir/script.py` starts from the script's directory (0.12); `--project <dir>` / `--directory` target a root
topic::uv::project::lifecycle           # canonical loop: init → add → run → lock → sync; `add` and `run` implicitly lock and sync, so explicit calls are rare
```

---

## pyproject.toml and Metadata

```
topic::uv::pyproject::project-table     # `[project]` (PEP 621): name, version, description, readme, requires-python, dependencies — standard, not uv-specific
topic::uv::pyproject::requires-python   # `requires-python = ">=3.11"` — drives both interpreter discovery and the resolution's lower bound; set it deliberately
topic::uv::pyproject::groups-vs-extras  # extras are for consumers of your package; groups are for you and CI — the split pip/Poetry blurred
topic::uv::pyproject::dev-group         # `dev` is the default group: `uv add --dev` targets it and `uv sync` includes it unless `--no-dev` is passed
topic::uv::pyproject::tool-uv           # `[tool.uv]` — uv-specific settings that other tools ignore: sources, index config, resolution knobs, build behavior
topic::uv::pyproject::package-false     # `[tool.uv] package = false` — treat the project as a virtual/non-installable app; skip building and installing itself
topic::uv::pyproject::build-system      # `[build-system]` presence decides whether the project is installed into its own venv; absent ⇒ virtual project
topic::uv::pyproject::scripts-entry     # `[project.scripts]` — console entry points; installed into .venv/bin and runnable via `uv run <name>`
topic::uv::pyproject::default-groups    # `[tool.uv] default-groups = [...]` — change which groups `uv sync` installs by default
topic::uv::pyproject::required-version  # `[tool.uv] required-version = ">=0.13"` — fail fast when a contributor's uv is too old for the project's features
```

---

## The Lockfile

```
topic::uv::lock::what-it-is             # uv.lock: TOML file recording the exact resolved version, source, and hashes of every package in the graph
topic::uv::lock::universal              # universal (cross-platform) lock: one file covers every OS/arch/Python version allowed by requires-python and markers
topic::uv::lock::vs-requirements        # unlike pip-tools requirements.txt (one file per platform), uv.lock encodes conditional edges via environment markers
topic::uv::lock::commit-policy          # commit uv.lock for applications and for any repo with CI; libraries commit it too — it locks the dev env, not consumers
topic::uv::lock::not-published          # uv.lock is never part of the built wheel/sdist; consumers resolve against your `[project] dependencies` instead
topic::uv::lock::pylock                 # PEP 751 `pylock.toml`: `uv export --format pylock.toml`, `uv pip compile --format pylock.toml`, `uv pip sync pylock.toml`; strict file naming
topic::uv::lock::human-readable         # the lock is reviewable TOML: package name, version, source, wheel/sdist hashes, and resolution markers per entry
topic::uv::lock::locked-flag            # `--locked` — assert the lockfile is already up to date with pyproject.toml; error instead of re-locking (CI gate)
topic::uv::lock::frozen-flag            # `--frozen` — use the lockfile as-is without checking or updating it; fastest, but tolerates drift silently
topic::uv::lock::locked-vs-frozen       # `--locked` verifies then proceeds; `--frozen` skips verification — `--locked` in CI, `--frozen` in runtime images; `UV_LOCKED`/`UV_FROZEN` set it, `--no-locked`/`--no-frozen` override
topic::uv::lock::upgrade                # `uv lock --upgrade` — re-resolve everything to the newest versions allowed by the declared constraints
topic::uv::lock::upgrade-package        # `uv lock --upgrade-package httpx` — bump one package (and only what it forces) instead of the whole graph
topic::uv::lock::upgrade-group          # `uv lock --upgrade-group docs` — re-resolve one dependency group only; an unknown group is an error (0.12)
topic::uv::lock::check                  # `uv lock --check` — non-mutating "is the lock current?" check, suitable for a pre-commit hook
topic::uv::lock::conflict-resolution    # merge conflicts in uv.lock: take either side, then re-run `uv lock` — never hand-merge the resolution
topic::uv::lock::environments           # `[tool.uv] environments = [...]` — narrow the universal resolution to the platforms you actually target
topic::uv::lock::required-environments  # `required-environments` — force the lock to include wheels for platforms even when they're only conditionally needed
```

---

## Virtual Environments

```
topic::uv::venv::create                 # `uv venv [path]` — create a virtual environment in milliseconds; defaults to `.venv`; refuses to replace an existing env (see `venv::clear`)
topic::uv::venv::clear                  # `uv venv --clear` / `UV_VENV_CLEAR=1` replaces an env (error otherwise since 0.10); `--allow-existing` keeps it; `--force` for a non-venv dir
topic::uv::venv::python-flag            # `uv venv --python 3.12` — pick the interpreter; uv downloads a managed build if none is installed
topic::uv::venv::implicit               # the project interface creates and maintains `.venv` automatically — `uv venv` is rarely needed by hand
topic::uv::venv::no-activation          # `uv run` and `uv sync` locate `.venv` themselves; activating the venv is optional and mostly a habit from pip
topic::uv::venv::activation             # activation still works (`source .venv/bin/activate`) and is useful for editors, REPLs, and non-uv tooling
topic::uv::venv::seed                   # `uv venv --seed` — install pip/setuptools into the new env for legacy tools that shell out to pip
topic::uv::venv::project-environment    # `UV_PROJECT_ENVIRONMENT` — point the project's env somewhere else (e.g. a container's system site-packages)
topic::uv::venv::active-detection       # `VIRTUAL_ENV` set to a different env makes uv warn; `--active` opts in to using the activated env instead of `.venv`
topic::uv::venv::disposable             # treat `.venv` as build output: gitignored, deletable, and reconstructible from uv.lock with one `uv sync`
topic::uv::venv::relocatable            # venvs contain absolute paths — recreate rather than copy between machines or Docker stages unless built for it
```

---

## Python Version Management

```
topic::uv::python::install              # `uv python install 3.12` — download and manage a standalone CPython build; no pyenv, no compiler, no system package manager
topic::uv::python::build-standalone     # managed builds come from python-build-standalone (maintained by Astral) — portable, prebuilt, not the system Python
topic::uv::python::list                 # `uv python list` — show installed and downloadable interpreters, including system ones uv discovered
topic::uv::python::find                 # `uv python find` — print the interpreter path uv would select for the current context; the debugging command
topic::uv::python::pin                  # `uv python pin 3.12` — write `.python-version`, which uv reads for every project command in that directory
topic::uv::python::global-pin           # `uv python pin --global 3.13` — user-wide default interpreter; honored by `uvx` and `uv tool install` unless `--python` is given
topic::uv::python::python-version-file  # `.python-version`: commit it so contributors and CI get the same interpreter; pyenv reads it too
topic::uv::python::uninstall            # `uv python uninstall 3.11` — remove a managed interpreter; system Pythons are never touched
topic::uv::python::dir                  # `uv python dir` — where managed interpreters live (`~/.local/share/uv/python`); useful for cache and image sizing
topic::uv::python::update-shell         # `uv python update-shell` puts the managed `python3.x` executables dir on PATH; `uv python install --default` (preview) adds `python`/`python3`
topic::uv::python::request-syntax       # request forms: `3.12`, `3.12.4`, `cpython@3.12`, `pypy@3.10`, or an explicit path — same syntax across `--python` flags
topic::uv::python::downloads-policy     # `UV_PYTHON_DOWNLOADS=never` / `python-downloads = "manual"` — forbid implicit downloads in locked-down or air-gapped setups
topic::uv::python::preference           # `python-preference = "managed" | "system" | "only-managed" | "only-system"` — who wins when both are available
topic::uv::python::default-version      # nothing requested or pinned ⇒ uv picks its default stable Python: 3.15 since 0.13.0 — pin with `.python-version` to keep an older one
topic::uv::python::requires-python-link # `requires-python` in pyproject.toml constrains which interpreters uv will accept, independent of `.python-version`
topic::uv::python::upgrade              # `uv python upgrade` / `uv python install 3.12 --upgrade` — move managed installs to the latest patch of the same minor; stable since 0.10
topic::uv::python::venv-auto-upgrade    # venvs on a managed minor (`-p 3.12`) follow `uv python upgrade` through a minor-version link; not when created with an exact patch (`-p 3.12.8`)
topic::uv::python::vs-pyenv             # replaces pyenv without compiling from source; the tradeoff is prebuilt binaries with slightly different build options
```

---

## Dependency Resolution

```
topic::uv::resolve::pubgrub             # uv uses a PubGrub-style resolver — it backtracks and reports *why* a resolution is impossible, not just that it failed
topic::uv::resolve::error-messages      # conflict errors name the two conflicting requirement chains; read them bottom-up to find the package to relax
topic::uv::resolve::universal-forking   # when one resolution can't satisfy all platforms, uv forks the resolution and records marker-gated alternatives in the lock
topic::uv::resolve::markers             # environment markers (`sys_platform`, `python_version`, `platform_machine`) gate which locked entries apply where
topic::uv::resolve::strategy            # `--resolution highest` (default), `lowest`, `lowest-direct` — controls which end of each range is chosen
topic::uv::resolve::lowest-direct       # `lowest-direct` in a CI matrix job proves your declared lower bounds actually work; the cheapest way to catch stale floors
topic::uv::resolve::prerelease          # `--prerelease if-necessary` (default since 0.12: stable first, prereleases only when nothing else fits), `disallow`, `allow`, `explicit`; `--prerelease-package pkg=MODE`
topic::uv::resolve::exclude-newer       # `--exclude-newer 2026-01-01` — ignore releases published after a date (time-travel resolution); changing it keeps locked versions inside the cutoff (0.10)
topic::uv::resolve::cooldown            # `exclude-newer = "7 days"` / `"P7D"` — rolling dependency cooldown against freshly published malicious releases; `exclude-newer-package` per package
topic::uv::resolve::constraints         # `[tool.uv] constraint-dependencies` — cap a transitive dependency without adding it as a direct dependency
topic::uv::resolve::overrides           # `[tool.uv] override-dependencies` — force a version in violation of declared metadata; the escape hatch for wrong bounds
topic::uv::resolve::constraint-vs-override # constraints narrow within what's declared; overrides ignore what's declared — reach for overrides last
topic::uv::resolve::exclusions          # `[tool.uv] exclude-dependencies = ["werkzeug"]` — drop a package from the resolution even when something requires it transitively
topic::uv::resolve::conflicts           # `[tool.uv] conflicts` — declare extras/groups that must never resolve together (e.g. cpu vs gpu torch builds)
topic::uv::resolve::metadata-only       # uv resolves from wheel metadata and PEP 658 index metadata, avoiding package downloads — a main source of its speed
topic::uv::resolve::build-isolation     # sdists build in isolation by default; prefer `extra-build-dependencies` (see `resolve::extra-build-deps`) over `--no-build-isolation` for torch/numpy-at-build-time packages
topic::uv::resolve::extra-build-deps    # `extra-build-dependencies = { flash-attn = [{ requirement = "torch", match-runtime = true }] }` — add a build dependency and keep isolation
topic::uv::resolve::no-binary-no-build  # `--no-binary` forces building from sdist; `--no-build` forbids it — pin the tradeoff between provenance and speed
topic::uv::resolve::yanked              # yanked releases are skipped unless already pinned in the lockfile, mirroring PEP 592 semantics
```

---

## Dependency Sources

```
topic::uv::sources::table               # `[tool.uv.sources]` — redirect a declared dependency to git/path/URL/workspace while `[project]` keeps a normal requirement
topic::uv::sources::dev-only-redirect   # the `[project]` requirement is what consumers see; the source override applies only to local development and the lock
topic::uv::sources::git                 # `uv add "pkg @ git+https://..."` or `{ git = "...", branch/tag/rev = "..." }` — pin to a rev for reproducibility
topic::uv::sources::git-subdirectory    # `subdirectory = "packages/foo"` — install one package out of a monorepo checkout
topic::uv::sources::path                # `{ path = "../lib" }` — depend on a sibling directory; add `editable = true` for live edits without reinstall
topic::uv::sources::editable            # `uv add --editable ../lib` — the modern equivalent of `pip install -e`; changes are picked up without re-syncing
topic::uv::sources::url                 # `{ url = "https://.../pkg-1.0-py3-none-any.whl" }` — pin a direct artifact URL, hashed in the lock
topic::uv::sources::workspace           # `{ workspace = true }` — resolve to a sibling workspace member instead of the index
topic::uv::sources::index-pin           # `{ index = "pytorch" }` — bind one package to one named index; the clean fix for PyTorch-style split hosting
topic::uv::sources::marker-gated        # sources accept markers, so a package can come from git on Linux and the index elsewhere
topic::uv::sources::multiple            # a list of sources with markers/extras acts as a conditional source table for one dependency
```

---

## Indexes and Authentication

```
topic::uv::index::default               # PyPI is the default index; nothing needs configuring for the common case
topic::uv::index::table                 # `[[tool.uv.index]]` with `name`, `url`, `default`, `explicit` — the current way to declare alternative indexes
topic::uv::index::explicit              # `explicit = true` — the index is used only by packages that name it in `[tool.uv.sources]`, never as a fallback; it must have a `name` (error since 0.10)
topic::uv::index::default-replace       # `default = true` replaces PyPI entirely (private mirror); omit it to add an index alongside PyPI; only one index may set it (error since 0.10)
topic::uv::index::strategy              # `--index-strategy first-index` (default), `unsafe-first-match`, `unsafe-best-match` — how far uv looks past the first hit
topic::uv::index::confusion-attack      # `first-index` exists to prevent dependency confusion: a public package can't shadow a private one by version number
topic::uv::index::legacy-flags          # `--index-url` / `--extra-index-url` still work but are superseded by `[[tool.uv.index]]` and `UV_INDEX`
topic::uv::index::auth-url              # credentials embedded in the index URL — simplest, but leaks into logs and files; prefer env vars or keyring
topic::uv::index::auth-env              # `UV_INDEX_<NAME>_USERNAME` / `_PASSWORD` — per-index credentials from the environment, the CI-friendly form
topic::uv::index::keyring               # `--keyring-provider subprocess` — fetch credentials from the system keyring (e.g. for Artifactory, CodeArtifact, GAR)
topic::uv::index::uv-auth               # `uv auth login <host>` (`--username`, `--password`, `--token`), `uv auth token`, `uv auth logout`, `uv auth dir` — uv's own credential store
topic::uv::index::system-certs          # `--system-certs` / `UV_SYSTEM_CERTS` (replaces deprecated `--native-tls`, 0.11) — OS trust store; `SSL_CERT_FILE` replaces the roots; `uv pip --cert`
topic::uv::index::find-links            # `--find-links` — resolve from a flat directory or HTML page of wheels; used for air-gapped and vendored artifacts
topic::uv::index::offline               # `--offline` — resolve and install from the cache only; fails rather than reaching the network
```

---

## The pip Interface

```
topic::uv::pip::purpose                 # `uv pip` — a drop-in, pip-compatible CLI for existing workflows; no lockfile, no pyproject.toml, no project model
topic::uv::pip::install                 # `uv pip install <pkg>` / `-r requirements.txt` — same flags as pip, resolved and installed by uv's engine
topic::uv::pip::compile                 # `uv pip compile requirements.in -o requirements.txt` — the pip-tools replacement; pin a full graph to a flat file
topic::uv::pip::compile-hashes          # `--generate-hashes` — emit `--hash=sha256:...` entries for hash-checked installs in regulated environments
topic::uv::pip::require-hashes          # `--require-hashes` (also inside requirements.txt and `-c` constraints files) is enforced; MD5-only hashes are rejected (0.12)
topic::uv::pip::sync                    # `uv pip sync requirements.txt` — make the env exactly match the file, uninstalling anything extra
topic::uv::pip::install-vs-sync         # `install` is additive and tolerant of drift; `sync` is declarative and destructive — CI should use `sync`
topic::uv::pip::install-check           # `uv pip install --check` / `uv pip sync --check` — report planned changes, exit 1, modify nothing; `--output-format json`
topic::uv::pip::uninstall               # `uv pip uninstall <pkg>` — remove a package; does not remove its now-orphaned dependencies
topic::uv::pip::list-freeze             # `uv pip list` / `uv pip freeze` — inspect the current environment in pip's familiar formats
topic::uv::pip::show-tree               # `uv pip show <pkg>` and `uv pip tree` — metadata and dependency graph of what is actually installed
topic::uv::pip::check                   # `uv pip check` — report installed packages with unsatisfied or conflicting requirements
topic::uv::pip::system                  # `--system` / `UV_SYSTEM_PYTHON=1` — target the interpreter's site-packages instead of a venv; needed in containers and CI
topic::uv::pip::no-venv-guard           # without `--system` uv refuses to install outside a virtual environment — a deliberate guard pip does not have
topic::uv::pip::compatibility-gaps      # intentional divergences from pip: stricter metadata validation, different `--user` support, no `setup.py develop`
topic::uv::pip::when-to-use             # use `uv pip` for legacy repos, one-off envs, and CI shims; use the project interface for anything you own
```

---

## Tools and uvx

```
topic::uv::tool::concept                # tools: CLI applications (ruff, black, httpie) run from isolated environments, independent of any project
topic::uv::tool::uvx                    # `uvx <tool>` — alias for `uv tool run`; creates an ephemeral env, runs the tool, and caches it for next time
topic::uv::tool::ephemeral              # `uvx` environments are cached, not permanent — nothing is added to PATH and nothing pollutes the project venv
topic::uv::tool::install                # `uv tool install ruff` — persistent install with an executable on PATH; the pipx replacement
topic::uv::tool::from                   # `uvx --from httpx[cli] http` — when the package name and the command name differ, `--from` names the package
topic::uv::tool::with                   # `uvx --with mkdocs-material mkdocs build` — add plugins/extras to a tool's environment for this run
topic::uv::tool::version-pin            # `uvx ruff@0.6.0 check .` — run an exact version on demand; the reproducible form for CI one-liners
topic::uv::tool::list-upgrade           # `uv tool list` (`--outdated`), `uv tool upgrade <name>` / `--all` — inspect and maintain persistent tool installs
topic::uv::tool::uninstall              # `uv tool uninstall <name>` — remove the tool env and its shim
topic::uv::tool::dir                    # `uv tool dir` and `uv tool update-shell` — where tool envs and shims live, and how to get the bin dir on PATH
topic::uv::tool::python-flag            # `uv tool install --python 3.11 <tool>` — pin a tool's interpreter; without it, tools follow `uv python pin --global` (0.10)
topic::uv::tool::vs-pipx                # vs pipx: same isolation model, faster, and `uvx` adds zero-install ephemeral runs that pipx only approximates
topic::uv::tool::vs-project-dep         # linters and formatters belong in a tool env or a dependency group — not in `[project] dependencies`
```

---

## Scripts and Inline Metadata

```
topic::uv::script::run                  # `uv run script.py` — execute a standalone script in an env uv builds from the script's own metadata
topic::uv::script::pep-723              # PEP 723 inline metadata: a `# /// script` … `# ///` comment block declaring `requires-python` and `dependencies`
topic::uv::script::add                  # `uv add --script script.py rich` — add a dependency to the inline block instead of hand-editing the comment
topic::uv::script::run-with             # `uv run --with pandas script.py` — one-off dependencies for a script that has no metadata block
topic::uv::script::no-project           # `--no-project` (implied for scripts with metadata) — ignore any surrounding pyproject.toml and resolve standalone
topic::uv::script::shebang              # `#!/usr/bin/env -S uv run --script` — a chmod +x file becomes a self-installing, dependency-declaring executable
topic::uv::script::lock                 # `uv lock --script script.py` — write `script.py.lock` for reproducible single-file scripts
topic::uv::script::stdin                # `uv run -` and `uv run --script -` execute from stdin — handy for piping generated code with dependencies
topic::uv::script::use-case             # the sweet spot: automation, one-off analysis, and shareable snippets that would otherwise need a repo and a venv
```

---

## Workspaces

```
topic::uv::workspace::concept           # workspace: several packages in one repo sharing one lockfile and one virtual environment — modeled on Cargo
topic::uv::workspace::members           # `[tool.uv.workspace] members = ["packages/*"]`, `exclude = [...]` — glob-declared membership from the root pyproject.toml
topic::uv::workspace::root              # the root may be a real package or a virtual project (`package = false`) that exists only to hold members together
topic::uv::workspace::single-lock       # one uv.lock for the whole workspace: every member resolves against the same versions, so drift is impossible
topic::uv::workspace::cross-deps        # members depend on each other via `{ workspace = true }` sources — symlinked/editable, never fetched from an index
topic::uv::workspace::sync-package      # `uv sync --package api` — install just one member's dependencies; `--all-packages` for everything
topic::uv::workspace::run-package       # `uv run --package api <cmd>` — run inside a specific member's context without leaving the root
topic::uv::workspace::list-dir          # `uv workspace list` (`--paths`), `uv workspace dir --package api` — enumerate members and their paths for scripting
topic::uv::workspace::shared-env        # one `.venv` at the root serves all members — a deliberate simplification, and the main constraint to understand
topic::uv::workspace::when-not          # not for members with conflicting dependency versions or independent release cadence — use path sources or separate repos
topic::uv::workspace::vs-npm            # vs npm workspaces: same monorepo goal, but uv shares a single env instead of hoisting per-package node_modules
```

---

## Building and Publishing

```
topic::uv::build::command               # `uv build` — build sdist and wheel into `dist/`; `--sdist` / `--wheel` to build just one
topic::uv::build::package-flag          # `uv build --package foo` / `--all-packages` — build a specific workspace member or the whole workspace
topic::uv::build::backend-agnostic      # uv builds via PEP 517: hatchling, setuptools, flit, poetry-core all work — the backend is your choice
topic::uv::build::uv-build              # `uv_build` — uv's own fast build backend for pure-Python packages; `uv init` writes `requires = ["uv_build>=0.13,<0.14"]`, so raise the bound with each uv minor
topic::uv::build::backend-choice        # pick `uv_build` for pure Python and speed; hatchling for plugins/hooks; setuptools for C extensions and legacy needs
topic::uv::build::publish               # `uv publish` — upload `dist/*` to PyPI; the twine replacement, with the same credentials model
topic::uv::build::publish-token         # `uv publish --token <pypi-token>` or `UV_PUBLISH_TOKEN` — API tokens, not passwords
topic::uv::build::trusted-publishing    # trusted publishing (OIDC) from GitHub Actions — uv detects the ambient token, so no long-lived secret is stored
topic::uv::build::publish-url           # `--publish-url` / `[[tool.uv.index]] publish-url` — target TestPyPI or a private index
topic::uv::build::check-url             # `--check-url` — skip files already present on the index, making re-runs of a failed publish idempotent
topic::uv::build::release-flow          # release loop: bump with `uv version --bump`, `uv build`, verify the artifacts, `uv publish`, tag
```

---

## Cache and Performance

```
topic::uv::cache::global                # one global cache shared by every project, tool, and script env: `$XDG_CACHE_HOME/uv` or `~/.cache/uv` on macOS/Linux, `%LOCALAPPDATA%\uv\cache` on Windows
topic::uv::cache::hardlink              # installs link from the cache into the venv — `clone` (copy-on-write) by default on macOS/Linux, `hardlink` on Windows, falling back to copy — so venvs are cheap to recreate
topic::uv::cache::link-mode             # `UV_LINK_MODE=copy|hardlink|clone|symlink` — set `copy` when cache and venv are on different filesystems (Docker mounts)
topic::uv::cache::dir                   # `uv cache dir` prints the location; `UV_CACHE_DIR` relocates it (CI caching, container layers, disk pressure)
topic::uv::cache::clean-prune           # `uv cache clean` wipes everything; `uv cache prune` removes only unreachable entries — prefer prune in CI images
topic::uv::cache::size                  # `uv cache size` (preview) — how much disk the cache uses; `uv cache clear` is an alias of `uv cache clean`
topic::uv::cache::no-cache              # `--no-cache` / `UV_NO_CACHE` — skip cache reads and writes; useful for one-shot container builds
topic::uv::cache::why-fast-rust         # speed sources: Rust implementation, aggressive parallelism, and no per-package Python subprocess
topic::uv::cache::why-fast-metadata     # metadata-only resolution (PEP 658 / range requests) avoids downloading sdists just to read their requirements
topic::uv::cache::why-fast-install      # zero-copy installs plus a warm global cache turn "install 200 packages" from minutes into a second or two
topic::uv::cache::compile-bytecode      # `--compile-bytecode` / `UV_COMPILE_BYTECODE=1` — precompile .pyc at build time so container cold starts don't pay for it
topic::uv::cache::ci-restore            # cache `~/.cache/uv` keyed on uv.lock's hash in CI; `astral-sh/setup-uv` does this with `enable-cache: true`
```

---

## Configuration and Environment Variables

```
topic::uv::config::pyproject-tool-uv    # `[tool.uv]` in pyproject.toml — project-scoped configuration that travels with the repo
topic::uv::config::uv-toml              # `uv.toml` — same settings without the `[tool.uv]` prefix; takes precedence over pyproject.toml when both exist
topic::uv::config::user-global          # user config at `~/.config/uv/uv.toml` (XDG) — machine-wide defaults like index URLs and python-preference
topic::uv::config::hierarchy            # precedence: CLI flags > environment variables > project uv.toml > pyproject `[tool.uv]` > user config > system config
topic::uv::config::no-config            # `--no-config` / `UV_NO_CONFIG` — ignore all config files; the way to reproduce a clean-machine failure
topic::uv::config::env-prefix           # `UV_*` environment variables mirror most settings — the mechanism for configuring uv in CI without files
topic::uv::config::env-common           # common vars: `UV_PYTHON`, `UV_CACHE_DIR`, `UV_LINK_MODE`, `UV_LOCKED`, `UV_FROZEN`, `UV_NO_SYNC`, `UV_SYSTEM_PYTHON`, `UV_INDEX`
topic::uv::config::verbosity            # `-v` / `-vv` and `UV_LOG` — see resolution decisions, index requests, and cache hits when diagnosing behavior
topic::uv::config::no-progress          # `--no-progress` / `UV_NO_PROGRESS` — clean, non-interactive output for CI logs
topic::uv::config::managed-flag         # `[tool.uv] managed = false` — tell uv not to manage this project's environment (e.g. it's a conda-managed repo)
topic::uv::config::preview              # `--preview`, `--preview-features a,b`, `UV_PREVIEW`, `[tool.uv] preview-features = [...]` — opt in to unstable commands and behaviors
```

---

## CI/CD and Containers

```
topic::uv::ci::setup-uv-action          # `astral-sh/setup-uv` GitHub Action — installs uv, pins its version, and restores the cache in one step
topic::uv::ci::pin-uv-version           # pin uv's own version in CI; a pre-1.0 tool that auto-updates is a reproducibility hole
topic::uv::ci::sync-locked              # `uv sync --locked` in CI — fails if pyproject.toml and uv.lock disagree, catching "forgot to commit the lock"
topic::uv::ci::run-in-ci                # `uv run pytest` — no activation step, no PATH juggling; the environment is guaranteed to match the lock
topic::uv::ci::no-dev-runtime           # `uv sync --no-dev --no-editable` for runtime images — ship only what production needs
topic::uv::ci::matrix-python            # `uv python install` + `--python` in a matrix job tests several interpreters without pyenv or setup-python
topic::uv::ci::lowest-direct-job        # an extra matrix job with `--resolution lowest-direct` verifies the lower bounds you claim to support
topic::uv::ci::docker-two-stage         # Docker: `uv sync --frozen --no-install-project` first (deps layer), then copy source and sync again — caches deps across code edits
topic::uv::ci::docker-mount-cache       # `RUN --mount=type=cache,target=/root/.cache/uv` with `UV_LINK_MODE=copy` — BuildKit cache mount for warm installs
topic::uv::ci::docker-no-cache-final    # in the final image use `--no-cache` or prune; the uv cache is build-time weight, not runtime weight
topic::uv::ci::path-venv                # add `/app/.venv/bin` to PATH in the runtime image so entry points work without uv present
topic::uv::ci::pre-commit               # pre-commit hooks: `uv-lock` / `uv-export` from `astral-sh/uv-pre-commit` keep the lock and any exports current
```

---

## Migration and Tool Comparison

```
topic::uv::migrate::from-pip            # from pip: `uv pip install -r requirements.txt` works immediately; adopt the project interface incrementally
topic::uv::migrate::from-pip-tools      # from pip-tools: `uv pip compile` is a near drop-in for `pip-compile`, then move to uv.lock when ready
topic::uv::migrate::from-poetry         # from Poetry: keep `[project]`, translate `[tool.poetry.dependencies]` to PEP 621, map groups to `[dependency-groups]`
topic::uv::migrate::from-pipenv         # from Pipenv: Pipfile/Pipfile.lock have no direct import path — regenerate from the declared dependencies
topic::uv::migrate::from-pipx           # from pipx: `uv tool install` for each pipx package; `uvx` covers the run-once cases pipx needed installs for
topic::uv::migrate::from-pyenv          # from pyenv: `uv python install` + `.python-version` (the same file pyenv uses) covers most workflows
topic::uv::migrate::requirements-bridge # `uv export --format requirements.txt` keeps requirements.txt alive for scanners, Dockerfiles, and platforms that need it
topic::uv::migrate::incremental         # migrate in stages: pip interface → uv.lock → uv run everywhere → tools and Python management last
topic::uv::migrate::vs-poetry           # vs Poetry: uv is faster, standards-first (PEP 621/735), and manages interpreters; Poetry has a longer plugin ecosystem
topic::uv::migrate::vs-conda            # vs conda: uv handles PyPI wheels only — conda still wins where non-Python system libraries must be resolved
topic::uv::migrate::lock-in-risk        # lock-in is limited: pyproject.toml stays standard, uv.lock is the only uv-specific artifact and is regenerable
topic::uv::migrate::adoption-risk       # adoption risks to weigh: pre-1.0 velocity, a single vendor, and VC-backed licensing questions vs the productivity gain
```

---

## Pitfalls and Anti-Patterns

```
topic::uv::pitfall::pip-in-uv-venv      # running plain `pip install` inside a uv-managed venv adds a package the lock doesn't know about; the next `uv sync` deletes it
topic::uv::pitfall::sync-removes        # `uv sync` uninstalls anything not in the lock — surprising the first time it wipes a hand-installed debugging package
topic::uv::pitfall::frozen-drift        # `--frozen` in CI hides an out-of-date lock; use `--locked` where correctness matters and `--frozen` only for speed
topic::uv::pitfall::uv-pip-ignores-lock # `uv pip install` does not read or update uv.lock — mixing the two interfaces silently desynchronizes the project
topic::uv::pitfall::requires-python-wide # a too-broad `requires-python` (e.g. `>=3.8`) forces the resolver to satisfy ancient interpreters and downgrades everything
topic::uv::pitfall::no-upper-bound      # uv adds only a lower bound (`>=<latest>`) unless `--bounds` / `add-bounds` says otherwise, so dependencies stay unbounded above by default
topic::uv::pitfall::lock-not-committed  # forgetting to commit uv.lock after `uv add` — CI resolves fresh and reproducibility is gone; enforce with `--locked`
topic::uv::pitfall::link-mode-warning   # "failed to clone/hardlink" warnings in Docker mean cache and venv are on different filesystems — set `UV_LINK_MODE=copy`
topic::uv::pitfall::cache-in-image      # leaving `~/.cache/uv` in the final image adds hundreds of MB; prune it or use a mount cache in the build stage
topic::uv::pitfall::system-flag-local   # `--system` outside a container writes into the system interpreter — the one flag that can break the OS Python
topic::uv::pitfall::activated-mismatch  # with a different venv activated, `uv run` still uses `.venv` unless `--active` is passed; the resulting confusion is common
topic::uv::pitfall::run-script-project  # since 0.12 `uv run other/script.py` uses `other/`'s project, not the cwd's; `uv run --project . other/script.py` restores the old behavior
topic::uv::pitfall::tool-vs-dep         # installing a linter as a project dependency instead of a tool bloats the runtime env and couples versions unnecessarily
topic::uv::pitfall::dev-deps-shipped    # dependency groups are local-only — anything a consumer needs must be in `[project] dependencies` or an extra
topic::uv::pitfall::no-build-isolation  # packages needing torch/numpy at build time fail under isolation; fix with `extra-build-dependencies` + `match-runtime = true`, `--no-build-isolation` last
topic::uv::pitfall::version-churn       # pre-1.0 releases change defaults and deprecate flags; an unpinned uv in CI can break a build that changed nothing
```

---

## Bloom's Guidance

### Bloom's — the most common gap for uv

uv decks fill up with `bloom::remember` cards (which command adds a dev
dependency? where does the cache live?) because the CLI surface is large and
easy to quiz. That is the least valuable half. The real gaps are at
`bloom::understand` — why a *universal* lockfile is a different object from a
`requirements.txt`, and why `uv run` makes activation obsolete — and at
`bloom::apply`, where the work actually happens: writing the Dockerfile that
caches dependency layers correctly, wiring a private index without leaking
credentials, or converting a Poetry project without breaking consumers.
`bloom::analyze` is the diagnosis skill: reading a resolver conflict and naming
the constraint to relax, or explaining why a package that is installed locally
vanished after `uv sync`. The most underrepresented idea is the **declarative
environment model** — pyproject.toml is intent, uv.lock is the resolution, and
`.venv` is disposable output. People who keep pip's imperative mental model are
the ones surprised when `uv sync` deletes their manual install.

| Level               | Example card type                                                                                                       |
|---------------------|-------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which flag makes `uv sync` fail instead of re-locking when `pyproject.toml` and `uv.lock` disagree?                     |
| `bloom::understand` | Why can one `uv.lock` serve Linux, macOS, and Windows when a `requirements.txt` generally cannot?                       |
| `bloom::apply`      | Write a two-stage Dockerfile where dependency installation is cached independently of application source changes        |
| `bloom::analyze`    | A `uv sync` fails with a resolution conflict between two extras. Trace the two requirement chains and name the fix      |
| `bloom::evaluate`   | For a team on Poetry with a working CI, evaluate migrating to uv: what breaks, what improves, and what would justify it |

The `bloom::analyze` gap is sharpest across `resolve::*`, `lock::*`, and
`index::*` — resolver errors, lockfile staleness, and index precedence are where
mental models fail silently. The `bloom::evaluate` gap peaks in `migrate::*` and
`workspace::*`: adopting uv, and choosing a workspace over separate projects, are
architecture decisions with real reversal costs.
