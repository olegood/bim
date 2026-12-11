# Apache Maven Tag Taxonomy

Tag taxonomy for Apache Maven, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::maven` — all Maven knowledge lives under this single root.
Search with `tag:topic::maven*` to find every card in the ecosystem.

**Scope:** Apache Maven as a build tool: the POM and coordinates, dependency resolution, the build lifecycles, the
common plugins, multi-module builds, repositories, profiles, and build tooling around Maven. The Java language itself
lives in `java.md`.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
The plugin and lifecycle areas are large enough to justify a third level in places.

**Related files:**

None.

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [POM](#pom)
- [Dependencies](#dependencies)
- [Lifecycle and Phases](#lifecycle-and-phases)
- [Plugins](#plugins)
- [Multi-module Projects](#multi-module-projects)
- [Repositories](#repositories)
- [Profiles](#profiles)
- [Build Tooling and CI](#build-tooling-and-ci)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

```
topic::maven::concepts::build-model   # what Maven is: convention over configuration, build lifecycle
topic::maven::concepts::coordinates   # groupId, artifactId, version — the GAV triple
topic::maven::concepts::pom           # Project Object Model, pom.xml as the source of truth
topic::maven::concepts::reactor       # multi-module reactor, build order, --projects, --also-make
topic::maven::concepts::super-pom     # super POM defaults, effective POM, mvn help:effective-pom
```

---

## POM

```
topic::maven::pom::structure          # required elements, packaging types (jar/war/pom/ear)
topic::maven::pom::properties         # <properties>, ${project.version}, ${java.version}, custom props
topic::maven::pom::inheritance        # parent POM, <parent>, relativePath, BOM inheritance
topic::maven::pom::bom                # Bill of Materials, <dependencyManagement>, import scope
topic::maven::pom::aggregation        # <modules>, aggregator vs parent POM, combined vs separate
```

---

## Dependencies

```
topic::maven::deps::scopes            # compile, provided, runtime, test, system, import — each scope's classpath
topic::maven::deps::transitive        # transitive resolution, dependency graph, mvn dependency:tree
topic::maven::deps::conflict          # nearest-wins rule, explicit override, dependency mediation
topic::maven::deps::exclusions        # <exclusions>, excluding transitive deps, why it's needed
topic::maven::deps::optional         # <optional>true</optional> — not transitively inherited
topic::maven::deps::version-ranges    # [1.0,2.0), (,1.5], version range syntax and gotchas
topic::maven::deps::bom               # importing BOM: spring-boot-dependencies, enforced versions
topic::maven::deps::snapshot          # SNAPSHOT semantics, update policy, -U flag, release vs snapshot repos
```

---

## Lifecycle and Phases

```
topic::maven::lifecycle::default      # validate → compile → test → package → verify → install → deploy
topic::maven::lifecycle::clean        # pre-clean → clean → post-clean
topic::maven::lifecycle::site         # site lifecycle, site:site, site:deploy
topic::maven::lifecycle::binding      # plugin goal binding to phases, default bindings per packaging
topic::maven::lifecycle::skip         # -DskipTests, -Dmaven.test.skip, skipping specific goals
```

---

## Plugins

```
topic::maven::plugins::compiler       # maven-compiler-plugin: source/target, release flag, annotation processors
topic::maven::plugins::surefire       # maven-surefire-plugin: test execution, includes/excludes, forkCount
topic::maven::plugins::failsafe       # maven-failsafe-plugin: integration tests, verify phase, IT naming
topic::maven::plugins::jar            # maven-jar-plugin: manifest, Main-Class, classifier
topic::maven::plugins::shade          # maven-shade-plugin: uber-jar, relocation, ManifestResourceTransformer
topic::maven::plugins::resources      # maven-resources-plugin: filtering, encoding, extra resource dirs
topic::maven::plugins::dependency     # dependency:tree, dependency:copy, dependency:analyze
topic::maven::plugins::enforcer       # maven-enforcer-plugin: requireJavaVersion, bannedDependencies, rules
topic::maven::plugins::versions       # versions-maven-plugin: set, update-parent, display-dependency-updates
topic::maven::plugins::release        # maven-release-plugin: prepare, perform, release versions workflow
topic::maven::plugins::wrapper        # Maven Wrapper (mvnw), .mvn/wrapper, pinning Maven version in CI
topic::maven::plugins::gpg            # maven-gpg-plugin: sign artifacts with GPG before deploy; <gpg.keyname>, <gpg.passphrase>, verify phase binding
topic::maven::plugins::spotless       # spotless-maven-plugin: code formatting enforcement, check vs apply goals, format configs
topic::maven::plugins::checkstyle     # maven-checkstyle-plugin: check goal, configLocation, failOnViolation, binding to validate
topic::maven::plugins::sonar          # sonar-maven-plugin: mvn sonar:sonar, sonar.host.url and token, analysis after verify
topic::maven::plugins::custom         # writing a plugin: Mojo, @Parameter, AbstractMojo, lifecycle
```

---

## Multi-module Projects

```
topic::maven::multimodule::structure  # flat vs nested layout, parent-child POM relationship
topic::maven::multimodule::reactor    # reactor build order, topological sort, --pl, --am, --amd
topic::maven::multimodule::dep-mgmt   # centralizing versions in parent <dependencyManagement>
topic::maven::multimodule::bom-module # dedicated BOM module pattern, releasing BOM independently
topic::maven::multimodule::profiles   # activating profiles per module, profile inheritance
```

---

## Repositories

```
topic::maven::repos::local            # ~/.m2/repository, local cache, manual install
topic::maven::repos::central          # Maven Central, search.maven.org, checksums
topic::maven::repos::remote           # <repositories>, <pluginRepositories>, mirror config
topic::maven::repos::nexus-artifactory # Nexus / Artifactory: proxy, hosted, virtual repos
topic::maven::repos::settings         # settings.xml: mirrors, servers, proxies, activeProfiles
topic::maven::repos::deploy           # distributionManagement, mvn deploy, credentials via settings.xml
```

---

## Profiles

```
topic::maven::profiles::basics        # <profiles>, <activation>, profile id
topic::maven::profiles::activation    # activeByDefault, OS, JDK, property, file-based activation
topic::maven::profiles::ci            # CI profile pattern: env variable activation, -P flag
topic::maven::profiles::settings      # profiles in settings.xml vs pom.xml — scope and portability
```

---

## Build Tooling and CI

```
topic::maven::tooling::wrapper        # mvnw, .mvn/wrapper/maven-wrapper.properties, offline mode
topic::maven::tooling::daemon         # Maven Daemon (mvnd), performance comparison
topic::maven::tooling::extensions     # .mvn/extensions.xml, core extensions, custom lifecycle
topic::maven::tooling::ci             # caching ~/.m2 in CI, --batch-mode, --no-transfer-progress
topic::maven::tooling::cli            # mvn options: -X, -e, -q, -o, -T, -fae, -fn, -l, -f, -s, -v
topic::maven::tooling::gradle-compare # Maven vs Gradle: declarative vs scripted, when to prefer each
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Maven

Maven decks tend to be heavy on `bloom::remember` (what does `-DskipTests` do)
and light on `bloom::analyze` (explain why this dependency conflict happened and
which resolution rule Maven applied) and `bloom::evaluate` (should this project
use a BOM or a parent POM for version management?).

| Level               | Example card type                                                                                 |
|---------------------|---------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What is the default local repository location?                                                    |
| `bloom::understand` | Why does Maven's nearest-wins rule sometimes pull in an older transitive version?                 |
| `bloom::apply`      | Add a BOM import to a multi-module project so all submodules share Spring Boot's managed versions |
| `bloom::analyze`    | Given this `dependency:tree` output, identify which version conflict is causing the runtime error |
| `bloom::evaluate`   | Should version management live in a parent POM or a dedicated BOM module? Justify the tradeoff    |
