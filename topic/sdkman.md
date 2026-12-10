# SDKMAN Tag Taxonomy

Tag taxonomy for SDKMAN — the Software Development Kit Manager — following the
`topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::sdkman` — all SDKMAN knowledge lives under this single root.
Search with `tag:topic::sdkman*` to find every card in the ecosystem.

**Scope:** Covers installation, SDK management, version switching, configuration, offline use, and CI/CD integration.
SDKMAN is the primary tool for managing parallel JVM SDK versions (Java, Kotlin, Groovy, Scala, Maven, Gradle, and more)
on Unix-based systems; a single `.sdkmanrc` file replaces a page of environment-setup instructions for onboarding and
multi-JDK testing. Other SDK managers (nvm, pyenv, asdf) are out of scope.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.

**Related files:**

None.

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Installation and Bootstrap](#installation-and-bootstrap)
- [Candidate Management](#candidate-management)
- [Version Switching](#version-switching)
- [Project-Level Configuration](#project-level-configuration)
- [Offline and Air-Gapped Use](#offline-and-air-gapped-use)
- [CI/CD Integration](#cicd-integration)
- [SDKMAN Internals and Configuration](#sdkman-internals-and-configuration)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

The mental model layer. Cards here answer "what is SDKMAN" and "why does it work this way."

```
topic::sdkman::concepts::purpose           # what SDKMAN solves: parallel SDK versions, no manual PATH management, reproducible envs
topic::sdkman::concepts::candidate         # candidate: any SDK managed by SDKMAN (java, kotlin, maven, gradle, groovy, scala, …)
topic::sdkman::concepts::version           # version: a specific release of a candidate (e.g., 21.0.3-tem, 17.0.11-zulu)
topic::sdkman::concepts::vendor            # vendor suffix: identifies the JDK distribution (-tem = Temurin, -zulu, -graal, -ms, -amzn)
topic::sdkman::concepts::current           # current version: the version activated for the shell or set as default
topic::sdkman::concepts::shell-integration # shell init: SDKMAN injects itself via .bashrc / .zshrc to intercept PATH and JAVA_HOME
topic::sdkman::concepts::sdkman-dir        # SDKMAN_DIR: root install directory (~/.sdkman by default), holds all candidates
```

---

## Installation and Bootstrap

```
topic::sdkman::install::curl-install       # standard install: curl -s "https://get.sdkman.io" | bash — then source init script
topic::sdkman::install::source-init        # source ~/.sdkman/bin/sdkman-init.sh — required in every new shell session
topic::sdkman::install::verify             # sdk version — confirm SDKMAN is active and shows build version
topic::sdkman::install::help               # sdk help — list subcommands; sdk help install — usage of one subcommand
topic::sdkman::install::update-sdkman      # sdk selfupdate — upgrade SDKMAN CLI itself; sdk selfupdate force to override
topic::sdkman::install::uninstall          # remove SDKMAN: delete $SDKMAN_DIR and sourcing lines from shell config files
topic::sdkman::install::prerequisites      # prerequisites: bash 3.2+, curl, zip/unzip, sed — check before automating installs
```

---

## Candidate Management

```
topic::sdkman::candidates::list            # sdk list — all available candidates; sdk list java — all java versions with identifiers
topic::sdkman::candidates::install         # sdk install java 21.0.3-tem — download and install a specific version
topic::sdkman::candidates::install-default # sdk install java 21.0.3-tem — prompts to set as default if no default exists
topic::sdkman::candidates::uninstall       # sdk uninstall java 17.0.11-zulu — remove a specific installed version
topic::sdkman::candidates::current         # sdk current — show active version per candidate; sdk current java — specific candidate
topic::sdkman::candidates::home            # sdk home java 21.0.3-tem — print install path; useful for JAVA_HOME scripts
topic::sdkman::candidates::upgrade         # sdk upgrade — check for newer stable versions of installed candidates and upgrade
topic::sdkman::candidates::flush           # sdk flush candidates — clear local candidate list cache; force re-fetch from broker
```

---

## Version Switching

```
topic::sdkman::switch::use                 # sdk use java 17.0.11-zulu — switch version for current shell session only (temporary)
topic::sdkman::switch::default             # sdk default java 21.0.3-tem — set persistent default for all new shells
topic::sdkman::switch::use-vs-default      # use = session-scoped; default = global default — key distinction for workflows
topic::sdkman::switch::env-auto            # sdkman_auto_env=true in config: auto-switch version when entering a directory with .sdkmanrc
topic::sdkman::switch::env-manual          # sdk env — manually activate the version declared in .sdkmanrc in the current directory
topic::sdkman::switch::env-install         # sdk env install — install all candidates declared in .sdkmanrc if not already present
topic::sdkman::switch::env-clear           # sdk env clear — reset to default versions, deactivating any .sdkmanrc overrides
```

---

## Project-Level Configuration

```
topic::sdkman::project::sdkmanrc           # .sdkmanrc file: key=value pairs (java=21.0.3-tem) checked into VCS — team reproducibility
topic::sdkman::project::sdkmanrc-format    # format: one candidate=version per line; comments with #; no spaces around =
topic::sdkman::project::sdkmanrc-init      # sdk env init — generate a .sdkmanrc from currently active versions
topic::sdkman::project::sdkmanrc-vcs       # commit .sdkmanrc to source control: self-documenting SDK requirements for the repo
topic::sdkman::project::multi-candidate    # .sdkmanrc with multiple candidates: java + maven + gradle versions all pinned together
topic::sdkman::project::onboarding         # new developer onboarding: sdk env install reads .sdkmanrc and installs everything in one step
```

---

## Offline and Air-Gapped Use

```
topic::sdkman::offline::mode               # sdk offline enable / sdk offline disable — toggle offline mode when no internet
topic::sdkman::offline::local-install      # sdk install java 21.0.3-tem /path/to/archive.zip — install from local zip, bypass download
topic::sdkman::offline::archive-format     # archive format: zip file with a top-level directory — must match SDKMAN's expected layout
topic::sdkman::offline::pre-provisioning   # pre-download SDKs for corporate/air-gapped: install on one machine, copy ~/.sdkman/candidates
topic::sdkman::offline::ci-cache           # CI caching strategy: cache ~/.sdkman/candidates between pipeline runs to avoid re-download
```

---

## CI/CD Integration

```
topic::sdkman::ci::github-actions          # GitHub Actions: install SDKMAN in a step, source init, then sdk install java x.y.z-tem
topic::sdkman::ci::env-install-step        # sdk env install in CI: reads .sdkmanrc, installs declared versions — single command setup
topic::sdkman::ci::cache-strategy          # cache $SDKMAN_DIR/candidates: key on .sdkmanrc hash — skip download on cache hit
topic::sdkman::ci::non-interactive         # CI mode: SDKMAN detects non-interactive shell, skips prompts — set sdkman_auto_answer=true
topic::sdkman::ci::vs-toolchains           # SDKMAN in CI vs Maven/Gradle toolchains: SDKMAN manages system JDK, toolchains manage build JDK
topic::sdkman::ci::docker-alternative      # Docker with pre-baked JDK vs SDKMAN in CI: SDKMAN adds flexibility but startup cost
```

---

## SDKMAN Internals and Configuration

```
topic::sdkman::config::file                # config file: ~/.sdkman/etc/config — all sdkman_* settings live here
topic::sdkman::config::auto-answer         # sdkman_auto_answer=true — answer yes to all prompts (CI, scripted installs)
topic::sdkman::config::auto-env            # sdkman_auto_env=true — automatically load .sdkmanrc on directory change (cd hook)
topic::sdkman::config::colour-enable       # sdkman_colour_enable=true/false — disable ANSI colors in log-unfriendly terminals
topic::sdkman::config::rosetta             # sdkman_rosetta2_compatible=true — macOS: force x86_64 candidates under Rosetta 2
topic::sdkman::internals::directory-layout # layout: ~/.sdkman/candidates/<candidate>/<version>/; current/ symlink → active version
topic::sdkman::internals::current-symlink  # current symlink: ~/.sdkman/candidates/java/current → active version path; JAVA_HOME source
topic::sdkman::internals::broker-api       # broker API: SDKMAN fetches candidate metadata from api.sdkman.io — open REST API
topic::sdkman::internals::hooks            # pre/post hooks: place scripts in ~/.sdkman/ext/ — run before/after sdk commands
```

---

## Bloom's Guidance

### Bloom's — the most common gap for SDKMAN

SDKMAN cards cluster at `bloom::remember` (what command switches Java version?)
but the real value is `bloom::apply` (configure a Spring Boot project so that
every developer and the CI pipeline use the same Java 21 Temurin without any
manual setup) and `bloom::analyze` (a developer's local build passes but CI fails
with a different Java version — diagnose root cause and fix with SDKMAN tooling).

| Level               | Example card type                                                                                                                  |
|---------------------|------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What is the difference between `sdk use` and `sdk default`?                                                                        |
| `bloom::understand` | Why does `.sdkmanrc` improve team reproducibility more than documenting the required JDK version in a README?                      |
| `bloom::apply`      | Add SDKMAN-based Java version pinning to an existing Maven project so CI and local dev always use the same JDK                     |
| `bloom::analyze`    | A build fails on one developer's machine but not others. Diagnose whether a JDK version mismatch is the cause using SDKMAN tooling |
| `bloom::evaluate`   | Compare SDKMAN, asdf, and Docker-based JDK management for a polyglot team; state criteria and give a recommendation                |
