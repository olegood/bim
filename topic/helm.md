# Helm Tag Taxonomy

Tag taxonomy for Helm (the Kubernetes package manager, v3 and v4), following the
`topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::helm` — all Helm knowledge lives under this single root.
Search with `tag:topic::helm*` to find every card in the ecosystem.

**Scope:** Helm v3 and v4 end to end: architecture and the Tiller-less model, chart structure (`Chart.yaml`, `values.yaml`,
`templates/`), the Go template + Sprig engine (built-in objects, functions, pipelines, flow control, scope, named
templates, `_helpers.tpl`), the values system and overrides, release lifecycle (`install`/`upgrade`/`rollback`/
`uninstall`) and revision storage, lifecycle hooks, subcharts and dependency management, chart repositories and OCI
registries, packaging and provenance, testing and linting, and the plugin system. This file is the sole home of Helm
leaves: every Helm card is tagged under `topic::helm::*`.

**Version:** Helm v4 (4.3) and v3 (OCI registry support stable since v3.8); charts with `apiVersion: v2` work in both.
Comments note where v4 differs from v3 (renamed flags, server-side apply) and v3 from v2 (no Tiller, three-way merge).
Checked 2026-12-12 against the Helm 4 overview and command reference.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+
cards. Templating and release lifecycle each justify a third level throughout.

**Related files:**

- `kubernetes.md` — `topic::k8s::*` Helm renders and applies K8s manifests; it defines no `topic::k8s::helm::*` leaves
  and defers Helm depth here, owns Kustomize (`k8s::packaging::kustomize`), the templating-free alternative

---

## Table of Contents

- [Architecture and Core Concepts](#architecture-and-core-concepts)
- [Chart Structure](#chart-structure)
- [Values](#values)
- [Templating — Built-in Objects](#templating--built-in-objects)
- [Templating — Functions and Pipelines](#templating--functions-and-pipelines)
- [Templating — Flow Control and Scope](#templating--flow-control-and-scope)
- [Named Templates and Helpers](#named-templates-and-helpers)
- [Release Lifecycle Commands](#release-lifecycle-commands)
- [Release Management and Revisions](#release-management-and-revisions)
- [Hooks](#hooks)
- [Dependencies and Subcharts](#dependencies-and-subcharts)
- [Repositories and OCI Registries](#repositories-and-oci-registries)
- [Packaging and Provenance](#packaging-and-provenance)
- [Testing and Linting](#testing-and-linting)
- [Plugins](#plugins)
- [Bloom's Guidance](#blooms-guidance)

---

## Architecture and Core Concepts

```
topic::helm::arch::what-is               # Helm: package manager for Kubernetes; bundles manifests as versioned, configurable charts
topic::helm::arch::chart                 # chart: a packaged Helm unit — templates + default values + metadata
topic::helm::arch::release               # release: a chart deployed into a cluster with a specific config; named, versioned instance
topic::helm::arch::repository            # repository: HTTP server or OCI registry hosting packaged charts (index.yaml + .tgz)
topic::helm::arch::values                # values: configuration that parameterizes a chart's templates at render time
topic::helm::arch::cli                   # helm CLI basics: helm version, helm env, global flags --debug, -n, --kube-context, --kubeconfig
topic::helm::arch::client-only           # Helm v3 is client-only: no Tiller; uses kubeconfig + RBAC like kubectl
topic::helm::arch::v2-vs-v3              # v3 vs v2: removed Tiller, release info in Secrets, three-way merge, namespaced releases
topic::helm::arch::v3-vs-v4              # v4 vs v3: server-side apply by default for new releases, renamed flags, kstatus waiting, Wasm plugins, same v2 charts
topic::helm::arch::render-pipeline       # render flow: load chart → coalesce values → render templates → produce K8s manifests
topic::helm::arch::three-way-merge       # three-way strategic merge: old manifest, new manifest, live state → reconciles drift on upgrade
topic::helm::arch::release-storage       # release state stored as Secrets (type helm.sh/release.v1) in the release namespace
topic::helm::arch::namespaced-releases   # release names are scoped per namespace in v3 (vs cluster-global in v2)
```

---

## Chart Structure

```
topic::helm::chart::layout               # chart dir layout: Chart.yaml, values.yaml, templates/, charts/, crds/, README, .helmignore
topic::helm::chart::chart-yaml           # Chart.yaml: name, version, apiVersion, appVersion, type, dependencies, kubeVersion
topic::helm::chart::api-version          # apiVersion: v2 (Helm 3 charts) vs v1 (legacy); v2 moves dependencies into Chart.yaml
topic::helm::chart::version-vs-appversion # version (chart SemVer, must bump on change) vs appVersion (the app being shipped)
topic::helm::chart::type                 # chart type: application (default, installable) vs library (shared helpers, not installable)
topic::helm::chart::templates-dir        # templates/: files rendered through the template engine into K8s manifests
topic::helm::chart::crds-dir             # crds/: CRDs installed before templates; NOT templated, NOT upgraded/deleted by Helm
topic::helm::chart::helmignore           # .helmignore: patterns excluded when packaging (like .gitignore)
topic::helm::chart::notes-txt            # templates/NOTES.txt: rendered post-install message shown to the user
topic::helm::chart::create               # helm create: scaffold a starter chart with conventional structure
topic::helm::chart::starter              # starter charts: scaffolding templates in $HELM_DATA_HOME/starters
```

---

## Values

```
topic::helm::values::default             # values.yaml: default configuration; the documented surface of a chart's knobs
topic::helm::values::set                 # --set / --set-string / --set-file / --set-json: override values on the CLI; dotted paths
topic::helm::values::values-file         # -f / --values: supply one or more override YAML files; later files win
topic::helm::values::precedence          # precedence: --set > -f files (right-most) > parent values > subchart values.yaml
topic::helm::values::coalescing          # value coalescing: deep-merge of value sources; nil/null deletes a key
topic::helm::values::schema              # values.schema.json: JSON Schema validation of supplied values at install/template time
topic::helm::values::subchart-scope      # subchart values: keyed under the subchart name; parent overrides child
topic::helm::values::global              # .Values.global: values shared down into all subcharts
topic::helm::values::reference           # accessing values in templates: .Values.<path>; missing keys render empty (use required/default)
```

---

## Templating — Built-in Objects

```
topic::helm::tmpl::objects               # built-in objects: top-level data available in every template
topic::helm::tmpl::values-obj            # .Values: the coalesced values tree from values.yaml + overrides
topic::helm::tmpl::release               # .Release: .Name, .Namespace, .IsInstall, .IsUpgrade, .Revision, .Service
topic::helm::tmpl::chart                 # .Chart: contents of Chart.yaml (.Chart.Name, .Chart.Version, .Chart.AppVersion)
topic::helm::tmpl::capabilities          # .Capabilities: .KubeVersion, .APIVersions.Has — gate templates on cluster features
topic::helm::tmpl::template-meta         # .Template: .Name (current file path), .BasePath of the template being rendered
topic::helm::tmpl::files                 # .Files: access non-template files in the chart (.Get, .GetBytes, .Glob, .AsConfig, .AsSecrets)
topic::helm::tmpl::files-lines           # .Files.Lines / .Files.AsConfig / .AsSecrets: embed file contents into ConfigMaps/Secrets
```

---

## Templating — Functions and Pipelines

```
topic::helm::tmpl::pipeline              # pipeline: chain expressions with | — output of one feeds the next (like a shell pipe)
topic::helm::tmpl::quote                 # quote / squote: wrap a value in double / single quotes; avoid YAML type coercion bugs
topic::helm::tmpl::default               # default: supply a fallback when a value is empty/absent — default "x" .Values.y
topic::helm::tmpl::required              # required: fail the render with a message if a value is missing — enforce mandatory input
topic::helm::tmpl::sprig                 # Sprig library: ~70 helper functions Helm includes (string, math, list, dict, date, crypto)
topic::helm::tmpl::strings               # string funcs: upper, lower, title, trim, trunc, replace, printf, contains, hasPrefix
topic::helm::tmpl::trunc-trimsuffix      # trunc 63 | trimSuffix "-": the canonical name-length-safe idiom for K8s names
topic::helm::tmpl::lists-dicts           # collection funcs: list, dict, get, set, hasKey, keys, append, concat, index
topic::helm::tmpl::tostring-toyaml       # toString, toYaml, toJson, fromYaml, fromJson — serialize/parse structured data
topic::helm::tmpl::toyaml-nindent        # toYaml | nindent N: the idiom for embedding a values subtree as a manifest block
topic::helm::tmpl::indent-nindent        # indent vs nindent: nindent prepends a newline before indenting; indent does not
topic::helm::tmpl::tpl                   # tpl: render a string from values as a template — late template evaluation
topic::helm::tmpl::lookup                # lookup: query live cluster objects at render time (empty during helm template / dry-run)
topic::helm::tmpl::sha-genaca            # sha256sum / genCA / genSignedCert / randAlphaNum — checksums and cert/secret generation
topic::helm::tmpl::checksum-annotation   # checksum/config annotation: sha256sum of a ConfigMap to force pod rollout on change
```

---

## Templating — Flow Control and Scope

```
topic::helm::flow::if-else               # if / else if / else / end: conditional rendering; empty values are falsy
topic::helm::flow::with                  # with: rescope . to a subtree; shortens deep paths but rebinds the dot
topic::helm::flow::with-scope-gotcha     # with scope gotcha: inside with, . is the subtree — use $ to reach root objects
topic::helm::flow::range                 # range: iterate lists/maps; rebinds . to each element; range $k, $v for maps
topic::helm::flow::range-index           # range with index: range $index, $element := .Values.list
topic::helm::flow::root-context          # $ : the root context; always reaches top-level objects regardless of with/range scope
topic::helm::flow::whitespace            # whitespace control: {{- trims preceding, -}} trims trailing whitespace/newlines
topic::helm::flow::comments              # template comments: {{/* ... */}} (stripped) vs YAML # comments (kept in output)
topic::helm::flow::variables             # template variables: {{ $name := .Values.x }}; scoped to the block
topic::helm::flow::fail                  # fail / required: deliberately abort rendering with a clear error message
```

---

## Named Templates and Helpers

```
topic::helm::helpers::helpers-tpl        # _helpers.tpl: convention for shared named templates; underscore files are not rendered as manifests
topic::helm::helpers::define             # define / end: declare a named template (a reusable partial)
topic::helm::helpers::template-action    # template "name" . : insert a named template; output is NOT pipeline-able
topic::helm::helpers::include            # include "name" . : like template but returns a string — pipe-able (include ... | nindent 4)
topic::helm::helpers::include-vs-template # include vs template: use include when you need to pipe output (e.g. into indent/nindent)
topic::helm::helpers::naming-convention  # naming: chartname.fullname, chartname.labels, chartname.selectorLabels (helm create defaults)
topic::helm::helpers::passing-scope      # passing scope: most helpers take . (root); pass a dict for multiple args
topic::helm::helpers::library-chart      # library chart: type: library; exports named templates only; consumed via dependencies
```

---

## Release Lifecycle Commands

```
topic::helm::lifecycle::install          # helm install <name> <chart>: create a new release; --generate-name, --namespace, --create-namespace
topic::helm::lifecycle::upgrade          # helm upgrade: apply changes to an existing release; bumps revision
topic::helm::lifecycle::upgrade-install  # helm upgrade --install (-i): install if absent, upgrade if present — idempotent CI pattern
topic::helm::lifecycle::uninstall        # helm uninstall: remove a release; --keep-history retains revision records
topic::helm::lifecycle::atomic           # --rollback-on-failure (v3: --atomic, deprecated in v4): auto-rollback the release if install/upgrade fails
topic::helm::lifecycle::wait             # --wait / --wait-for-jobs: block until resources are Ready before reporting success; v4 strategies watcher, hookOnly, legacy
topic::helm::lifecycle::timeout          # --timeout: how long to wait for resources / hooks before failing (default 5m)
topic::helm::lifecycle::dry-run          # --dry-run=client|server: simulate without applying; client avoids the cluster, server validates against it; --hide-secret
topic::helm::lifecycle::template-cmd     # helm template: render manifests locally to stdout; no cluster, no release recorded
topic::helm::lifecycle::install-vs-template # install (records release, runs hooks) vs template (pure render — used by Argo CD/GitOps)
topic::helm::lifecycle::force            # --force-replace (v3: --force, deprecated in v4): replace resources via delete/recreate on upgrade (immutable-field changes)
topic::helm::lifecycle::server-side-apply # v4 --server-side=true|false|auto, --force-conflicts, --take-ownership; a release created by v3 stays on client-side apply
topic::helm::lifecycle::reuse-reset-values # --reuse-values vs --reset-values: keep prior overrides or reset to chart defaults on upgrade
```

---

## Release Management and Revisions

```
topic::helm::release::list               # helm list (ls): show releases; -A all namespaces, --all includes failed/uninstalled
topic::helm::release::status             # helm status <release>: current state, notes, and resources of a release
topic::helm::release::history            # helm history <release>: list revisions with status, chart version, description
topic::helm::release::rollback           # helm rollback <release> <revision>: revert to a previous revision; itself a new revision
topic::helm::release::revision           # revision: monotonically increasing counter; each upgrade/rollback increments it
topic::helm::release::get                # helm get values/manifest/notes/hooks/all: inspect what was actually deployed
topic::helm::release::get-values         # helm get values: show user-supplied values; --all includes computed defaults
topic::helm::release::storage-backend    # storage backend: Secret (default), ConfigMap, or SQL; one record per revision
topic::helm::release::history-max        # --history-max: cap stored revisions (default 10) to avoid Secret accumulation
topic::helm::release::pending-state      # pending-install/pending-upgrade: interrupted op leaves release stuck; rollback or uninstall to recover
```

---

## Hooks

```
topic::helm::hooks::concept              # hooks: intervene in the release lifecycle by annotating resources with helm.sh/hook
topic::helm::hooks::events               # hook events: pre-install, post-install, pre-upgrade, post-upgrade, pre/post-delete, pre/post-rollback, test
topic::helm::hooks::weight               # helm.sh/hook-weight: ordering within an event; lower runs first; ties broken by name/kind
topic::helm::hooks::delete-policy        # helm.sh/hook-delete-policy: before-hook-creation (default), hook-succeeded, hook-failed
topic::helm::hooks::use-cases            # use cases: DB migration Job (pre-upgrade), backup, secret generation, smoke test
topic::helm::hooks::not-tracked          # hook resources are not tracked as part of the release; not deleted on uninstall unless policy set
topic::helm::hooks::vs-argo              # Helm hooks vs Argo CD: Argo translates Helm hook annotations to its own sync phases
```

---

## Dependencies and Subcharts

```
topic::helm::deps::declaration           # dependencies in Chart.yaml: name, version, repository (URL, alias, or file://)
topic::helm::deps::update                # helm dependency update: fetch deps into charts/, write Chart.lock
topic::helm::deps::build                 # helm dependency build: rebuild charts/ from the locked versions in Chart.lock
topic::helm::deps::lock                  # Chart.lock: pins resolved dependency versions for reproducible builds
topic::helm::deps::condition             # condition: enable/disable a subchart via a boolean value (e.g. redis.enabled)
topic::helm::deps::tags                  # tags: group multiple subcharts and toggle them together
topic::helm::deps::alias                 # alias: install the same subchart multiple times under different names
topic::helm::deps::import-values         # import-values: promote a subchart's exported values into the parent scope
topic::helm::deps::subchart-values       # configuring subcharts: parent values keyed under the subchart (or alias) name
topic::helm::deps::global-values         # .Values.global: the only values automatically visible to all subcharts
topic::helm::deps::vendored              # vendored subcharts: pre-packaged .tgz committed under charts/ vs fetched on demand
```

---

## Repositories and OCI Registries

```
topic::helm::repo::add                   # helm repo add <name> <url>: register a chart repository locally
topic::helm::repo::list                  # helm repo list, helm repo remove: show and drop registered chart repositories
topic::helm::repo::update                # helm repo update: refresh cached index.yaml from all registered repos
topic::helm::repo::index                 # index.yaml: repo metadata — chart names, versions, digests, download URLs
topic::helm::repo::search                # helm search repo / helm search hub: find charts locally or on Artifact Hub
topic::helm::repo::pull                  # helm pull: download a chart .tgz without installing; --untar to extract
topic::helm::repo::generate-index        # helm repo index: generate/merge index.yaml for a static chart repository
topic::helm::repo::oci::concept          # OCI support (v3.8+ stable): store/distribute charts in OCI registries (oci:// URLs)
topic::helm::repo::oci::push             # helm push <chart.tgz> oci://registry/repo: publish a packaged chart to an OCI registry
topic::helm::repo::oci::login            # helm registry login / logout: authenticate to an OCI registry
topic::helm::repo::oci::install          # install from OCI: helm install name oci://registry/repo --version x, or @sha256:<digest> in v4 (no repo add needed)
```

---

## Packaging and Provenance

```
topic::helm::package::package            # helm package: bundle a chart directory into a versioned .tgz archive
topic::helm::package::version-bump       # packaging requires the Chart.yaml version to be bumped for each release
topic::helm::package::provenance         # .prov file: provenance record — signature + digest for integrity/authenticity
topic::helm::package::sign               # helm package --sign: GnuPG-sign the chart; produces the .prov provenance file
topic::helm::package::verify             # helm verify / install --verify: validate the chart against its provenance signature
topic::helm::package::show               # helm show chart/values/readme/all: inspect a packaged or remote chart before install
```

---

## Testing and Linting

```
topic::helm::test::lint                  # helm lint: static analysis of a chart for structural and templating problems
topic::helm::test::lint-strict           # helm lint --strict: treat warnings as errors; CI gate for chart quality
topic::helm::test::template-debug        # helm template --debug / install --dry-run --debug: inspect rendered output and errors
topic::helm::test::test-hook             # helm test: run resources annotated helm.sh/hook: test (typically a Job/Pod) against a release
topic::helm::test::test-success          # test success = the test pod exits 0; failure surfaces logs for diagnosis
topic::helm::test::unittest-plugin       # helm-unittest plugin: assertion-based unit tests for rendered templates (no cluster)
topic::helm::test::ct                    # chart-testing (ct): lint + install charts across changes; common in chart-repo CI
```

---

## Plugins

```
topic::helm::plugin::concept             # plugins: extend the helm CLI with external subcommands (any executable + plugin.yaml)
topic::helm::plugin::install             # helm plugin install <url>: add a plugin from a Git repo or local path
topic::helm::plugin::manage              # helm plugin list / update / uninstall: manage installed plugins
topic::helm::plugin::common              # common plugins: helm-diff (preview upgrade diffs), helm-secrets (SOPS), helm-git, helm-unittest
topic::helm::plugin::diff                # helm-diff: show a kubectl-style diff of what an upgrade would change before applying
topic::helm::plugin::secrets             # helm-secrets: decrypt SOPS-encrypted values files at install time (secret management)
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Helm

Helm decks pile up at `bloom::remember` (what does `helm upgrade --install` do?
what is in `Chart.yaml`?) and `bloom::understand` (why is the chart `version`
separate from `appVersion`?). The skill that actually matters is authoring:
`bloom::apply` (write a template that embeds a values subtree with
`toYaml | nindent`, or a named helper piped through `include`) and
`bloom::analyze` (a rendered manifest has the wrong indentation / an empty value
— trace whether it's a `with`-scope, whitespace-chomp, or `template`-vs-`include`
problem). The `include` vs `template` distinction, `with`/`$` scope rules, and
whitespace control (`{{-`/`-}}`) are the highest-density failure areas.

| Level               | Example card type                                                                                                          |
|---------------------|----------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What are the three default hook-delete-policy values?                                                                      |
| `bloom::understand` | Why must you use `include` rather than `template` when piping a named template into `nindent`?                             |
| `bloom::apply`      | Write a template snippet that renders `.Values.podAnnotations` under a Deployment's pod template using `toYaml \| nindent` |
| `bloom::analyze`    | A subchart's values are being ignored — trace whether it's value-key scoping, a missing alias, or `global` misuse          |
| `bloom::evaluate`   | Should this app be packaged as a Helm chart or plain Kustomize overlays? Justify based on templating need and audience     |
