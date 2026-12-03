# Argo CD Tag Taxonomy

Tag taxonomy for Argo CD, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::argocd` — all Argo CD knowledge lives under this single root.
Search with `tag:topic::argocd*` to find every card in the ecosystem.

**Scope:** Covers Argo CD architecture and components, the GitOps reconciliation
model, the `Application` and `AppProject` CRDs, sync operations (strategies,
options, waves, resource hooks), config-management tools (Helm, Kustomize,
directory, plugins), `ApplicationSet` generators, multi-cluster management,
repository and credential management, RBAC and SSO, health assessment,
notifications, and the `argocd` CLI. Where Argo CD's pull-based model
contrasts with push-based CI/CD, comments note the comparison.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+
cards. Sync and security each justify a third level throughout.

**Related files:**

- `kubernetes.md` — `topic::k8s::*` Argo CD runs on Kubernetes and reconciles
  K8s manifests; CRDs, RBAC, and namespaces interact directly. It keeps the GitOps overview (`k8s::cncf::gitops`)
  and defers GitOps depth here

---

## Table of Contents

- [Architecture and Core Concepts](#architecture-and-core-concepts)
- [GitOps Principles](#gitops-principles)
- [Application Resource](#application-resource)
- [Sync — Strategies and Options](#sync--strategies-and-options)
- [Sync — Waves and Resource Hooks](#sync--waves-and-resource-hooks)
- [Health and Status](#health-and-status)
- [Application Sources](#application-sources)
- [Projects (AppProject)](#projects-appproject)
- [ApplicationSet](#applicationset)
- [Multi-cluster Management](#multi-cluster-management)
- [Repositories and Credentials](#repositories-and-credentials)
- [RBAC and Security](#rbac-and-security)
- [Notifications](#notifications)
- [Observability](#observability)
- [CLI and Operations](#cli-and-operations)
- [Bloom's Guidance](#blooms-guidance)

---

## Architecture and Core Concepts

```
topic::argocd::arch::what-is              # Argo CD: declarative GitOps continuous delivery tool for Kubernetes
topic::argocd::arch::pull-model           # pull-based delivery: agent in cluster pulls desired state from Git (vs CI pushing kubectl apply)
topic::argocd::arch::application-controller # application-controller: core reconciler; compares live vs desired state, drives sync
topic::argocd::arch::repo-server          # repo-server: clones Git repos, renders manifests (helm template, kustomize build), caches
topic::argocd::arch::api-server           # argocd-server: gRPC/REST API + Web UI + auth; serves CLI and UI, does not reconcile
topic::argocd::arch::redis                # Redis: ephemeral cache for repo-server manifests and live state; not source of truth
topic::argocd::arch::dex                  # Dex: optional OIDC provider for SSO federation (LDAP, SAML, GitHub, etc.)
topic::argocd::arch::applicationset-controller # ApplicationSet controller: generates Application resources from generators
topic::argocd::arch::notifications-controller # notifications-controller: watches app state, sends alerts via triggers + templates
topic::argocd::arch::crds                 # CRDs: Application, ApplicationSet, AppProject — all namespaced in argocd namespace
topic::argocd::arch::reconciliation-loop  # reconciliation: poll Git (default 3m) or webhook → render → diff → report/sync
topic::argocd::arch::declarative-vs-imperative # declarative setup (apply CRDs to argocd ns) vs imperative (argocd CLI app create)
topic::argocd::arch::core-mode            # Argo CD Core: headless install, no API server/UI/SSO; CLI talks to K8s API directly
```

---

## GitOps Principles

```
topic::argocd::gitops::definition         # GitOps: operating model using Git as single source of truth for declarative infra + apps
topic::argocd::gitops::declarative        # principle 1 — declarative: entire system described declaratively (the "what", not "how")
topic::argocd::gitops::versioned          # principle 2 — versioned & immutable: desired state stored in Git; full history, rollback
topic::argocd::gitops::pulled             # principle 3 — pulled automatically: agents pull approved changes from the source
topic::argocd::gitops::reconciled         # principle 4 — continuously reconciled: agents detect drift and converge live → desired
topic::argocd::gitops::single-source      # single source of truth: Git, not the cluster; cluster is a derived, replaceable artifact
topic::argocd::gitops::drift              # configuration drift: live state diverges from Git; GitOps detects (OutOfSync) and corrects
topic::argocd::gitops::push-vs-pull       # push (CI runs kubectl) vs pull (in-cluster agent reconciles) — credentials & blast radius
topic::argocd::gitops::benefits           # benefits: auditability, easy rollback, disaster recovery, least-privilege (no cluster creds in CI)
topic::argocd::gitops::repo-structure     # repo layout: app-of-apps, monorepo vs polyrepo, env-per-branch vs env-per-directory
topic::argocd::gitops::env-per-dir        # environments as directories/overlays (preferred) vs long-lived per-env branches (anti-pattern)
```

---

## Application Resource

```
topic::argocd::app::concept               # Application CRD: pairs a source (Git path) with a destination (cluster + namespace)
topic::argocd::app::spec-source           # spec.source: repoURL, targetRevision, path (or chart) — where desired state lives
topic::argocd::app::spec-destination      # spec.destination: server (or name) + namespace — where to deploy
topic::argocd::app::target-revision       # targetRevision: branch, tag, commit SHA, or HEAD; semver ranges for Helm charts
topic::argocd::app::sources-multi         # spec.sources (plural): multiple sources in one app; ref + value files across repos
topic::argocd::app::sync-policy           # spec.syncPolicy: manual vs automated; controls when sync happens
topic::argocd::app::ignore-differences    # spec.ignoreDifferences: jsonPointers/jqPathExpressions to ignore (e.g. mutated replicas)
topic::argocd::app::info                  # spec.info: arbitrary key/value links shown in UI (runbooks, dashboards)
topic::argocd::app::finalizer             # resources-finalizer.argocd.argoproj.io: cascade-delete child resources on app deletion
topic::argocd::app::status-conditions     # status.conditions: warnings/errors (e.g. ComparisonError, OutOfSync) surfaced on the app
topic::argocd::app::app-of-apps           # app-of-apps pattern: a parent Application whose source is a dir of child Application manifests
topic::argocd::app::tracking-label        # app instance tracking: app.kubernetes.io/instance label vs argocd.argoproj.io/tracking-id annotation
```

---

## Sync — Strategies and Options

```
topic::argocd::sync::manual               # manual sync: app shows OutOfSync; operator triggers via UI/CLI; safe default
topic::argocd::sync::automated            # automated sync: controller syncs automatically when live drifts from Git
topic::argocd::sync::automated::prune     # automated prune: delete resources removed from Git; off by default (safety)
topic::argocd::sync::automated::self-heal # selfHeal: revert manual cluster changes back to Git state on detected drift
topic::argocd::sync::apply-vs-hook        # apply strategy: kubectl apply (default); hook strategy for ordered phases
topic::argocd::sync::option-validate      # syncOption Validate=false: skip kubectl schema validation (CRDs not yet installed)
topic::argocd::sync::option-create-ns     # syncOption CreateNamespace=true: auto-create the destination namespace
topic::argocd::sync::option-prune-last    # syncOption PruneLast=true: prune resources only after all others synced healthy
topic::argocd::sync::option-apply-oob     # syncOption ApplyOutOfSyncOnly=true: only apply resources that are OutOfSync
topic::argocd::sync::option-replace       # syncOption Replace=true: kubectl replace instead of apply (large/immutable resources)
topic::argocd::sync::option-server-side   # syncOption ServerSideApply=true: server-side apply; avoids last-applied annotation bloat
topic::argocd::sync::selective            # selective sync: sync only chosen resources; bypasses hooks; use with care
topic::argocd::sync::retry                # syncPolicy.retry: limit, backoff (duration, factor, maxDuration) for failed syncs
topic::argocd::sync::diffing              # diff computation: repo-server renders manifests; controller diffs vs live + normalizes
topic::argocd::sync::diff-normalization   # diff normalization: built-in + custom; ignore controller-mutated fields to avoid false OutOfSync
topic::argocd::sync::status               # sync status: Synced / OutOfSync / Unknown — live vs desired comparison result
```

---

## Sync — Waves and Resource Hooks

```
topic::argocd::hooks::sync-wave           # argocd.argoproj.io/sync-wave annotation: integer order; lower waves apply first
topic::argocd::hooks::wave-ordering       # within a sync: phases run in order; within a phase, resources ordered by wave then kind
topic::argocd::hooks::phases              # hook phases: PreSync → Sync → PostSync; plus SyncFail on failure
topic::argocd::hooks::presync             # PreSync hook: runs before sync (e.g. DB migration Job) — must complete before main apply
topic::argocd::hooks::sync                # Sync hook: runs alongside the main resources during the Sync phase
topic::argocd::hooks::postsync            # PostSync hook: runs after all resources healthy (e.g. smoke test, notification)
topic::argocd::hooks::syncfail            # SyncFail hook: runs only when the sync operation fails; cleanup/alerting
topic::argocd::hooks::skip                # Skip hook: marks a resource to be skipped during apply
topic::argocd::hooks::annotation          # argocd.argoproj.io/hook annotation: declares a resource as a hook of a given phase
topic::argocd::hooks::delete-policy       # argocd.argoproj.io/hook-delete-policy: HookSucceeded / HookFailed / BeforeHookCreation
topic::argocd::hooks::vs-helm-hooks       # Argo hooks vs Helm hooks: Argo translates Helm hook annotations to Argo phases
```

---

## Health and Status

```
topic::argocd::health::statuses           # health states: Healthy, Progressing, Degraded, Suspended, Missing, Unknown
topic::argocd::health::builtin            # built-in health checks: Deployment, StatefulSet, Service, Ingress, PVC, Job, etc.
topic::argocd::health::custom-lua         # custom health checks: Lua scripts in argocd-cm for CRDs without built-in logic
topic::argocd::health::aggregation        # app health = aggregate of resource healths; worst child status bubbles up
topic::argocd::health::progressing        # Progressing: rollout in flight (e.g. Deployment not yet at desired replicas)
topic::argocd::health::degraded           # Degraded: resource failed (e.g. pod CrashLoopBackOff, failed Job)
topic::argocd::health::vs-sync-status     # health (is it working?) vs sync status (does it match Git?) — orthogonal axes
```

---

## Application Sources

```
topic::argocd::source::directory          # plain directory: raw YAML/JSON manifests; recurse, include/exclude globs
topic::argocd::source::helm               # Helm source: chart from repo path or remote chart; renders via helm template
topic::argocd::source::helm::values       # Helm values: valueFiles, inline values, valuesObject, parameters, fileParameters
topic::argocd::source::helm::release-name # Helm releaseName + no Tiller; Argo CD runs helm template, not helm install
topic::argocd::source::helm::repo         # Helm chart from an OCI/HTTP chart repo: chart + targetRevision (chart version)
topic::argocd::source::kustomize          # Kustomize source: runs kustomize build on the path; overlays per environment
topic::argocd::source::kustomize::images  # kustomize images override: pin/replace image tags without editing base
topic::argocd::source::kustomize::patches # kustomize patches, nameSuffix, commonLabels via Application spec
topic::argocd::source::plugin             # config management plugin (CMP): custom tool (jsonnet, ytt, cue) via sidecar
topic::argocd::source::plugin::sidecar    # CMP sidecar: plugin.yaml in repo-server sidecar; discover + generate commands
topic::argocd::source::jsonnet            # Jsonnet support: tlas (top-level args) and ext vars for parameterization
topic::argocd::source::tool-detection     # tool auto-detection order: plugin → Helm (Chart.yaml) → Kustomize (kustomization.yaml) → directory
```

---

## Projects (AppProject)

```
topic::argocd::project::concept           # AppProject: logical grouping of Applications with shared restrictions; multi-tenancy boundary
topic::argocd::project::default           # default project: created automatically; permissive (any repo/cluster/namespace)
topic::argocd::project::source-repos      # spec.sourceRepos: allowlist of Git repos apps in this project may deploy from
topic::argocd::project::destinations      # spec.destinations: allowlist of cluster + namespace pairs apps may deploy to
topic::argocd::project::cluster-whitelist # clusterResourceWhitelist / Blacklist: which cluster-scoped kinds are allowed
topic::argocd::project::namespace-whitelist # namespaceResourceWhitelist / Blacklist: which namespaced kinds are allowed
topic::argocd::project::roles             # project roles: scoped RBAC + JWT tokens for CI to sync apps within the project
topic::argocd::project::sync-windows      # syncWindows: allow/deny time windows (cron) to gate when syncs may run
topic::argocd::project::orphaned          # orphanedResources: warn about resources in a namespace not tracked by any app
topic::argocd::project::signature-keys    # signatureKeys: require GnuPG-signed commits for sources in this project
```

---

## ApplicationSet

```
topic::argocd::appset::concept            # ApplicationSet: templating controller that generates many Applications from generators
topic::argocd::appset::template           # template: Application spec with {{placeholders}} filled per generator element
topic::argocd::appset::gen-list           # List generator: static list of key/value elements → one app each
topic::argocd::appset::gen-cluster        # Cluster generator: one app per registered cluster (secret-based); deploy fleet-wide
topic::argocd::appset::gen-git-dirs       # Git directory generator: one app per subdirectory matching a path glob in a repo
topic::argocd::appset::gen-git-files      # Git file generator: one app per config file (JSON/YAML) discovered in a repo
topic::argocd::appset::gen-matrix         # Matrix generator: Cartesian product of two child generators (e.g. clusters × dirs)
topic::argocd::appset::gen-merge          # Merge generator: combine generators, overriding parameters by merge keys
topic::argocd::appset::gen-scm            # SCM Provider generator: one app per repo in a GitHub/GitLab org
topic::argocd::appset::gen-pr             # Pull Request generator: ephemeral preview app per open PR; auto-cleanup on close
topic::argocd::appset::go-template        # goTemplate: enable Go templating (sprig functions) instead of fasttemplate
topic::argocd::appset::strategy           # progressive rollout strategy (rolling sync across app groups by step)
topic::argocd::appset::preserve           # preserveResourcesOnDeletion + applicationsSync policies: control destructive ops
```

---

## Multi-cluster Management

```
topic::argocd::cluster::registration      # argocd cluster add <context>: creates a ServiceAccount + cluster Secret in argocd ns
topic::argocd::cluster::secret            # cluster Secret: labeled argocd.argoproj.io/secret-type=cluster; holds API URL + creds
topic::argocd::cluster::in-cluster        # in-cluster (https://kubernetes.default.svc): the cluster Argo CD itself runs on
topic::argocd::cluster::destination-by-name # destination.name vs destination.server: reference cluster by friendly name
topic::argocd::cluster::scoped            # cluster-scoped vs namespaced install; project-scoped clusters for multi-tenancy
topic::argocd::cluster::hub-spoke         # hub-spoke topology: one central Argo CD manages many remote clusters
topic::argocd::cluster::sharding          # controller sharding: distribute clusters across application-controller replicas
```

---

## Repositories and Credentials

```
topic::argocd::repo::register             # repo registration: argocd repo add; stored as Secret (repository type) in argocd ns
topic::argocd::repo::https-creds          # HTTPS credentials: username + password/token for private repos
topic::argocd::repo::ssh-creds            # SSH credentials: private key for git@ URLs; known_hosts config
topic::argocd::repo::cred-templates       # repository-creds template: shared credentials matched by URL prefix
topic::argocd::repo::helm-repo            # Helm/OCI repo registration: type helm; for charts pulled as a source
topic::argocd::repo::webhook              # Git webhook: push event triggers immediate reconcile (vs 3m polling)
topic::argocd::repo::gpg                  # GnuPG verification: trusted keys for signed-commit enforcement per project
topic::argocd::repo::private-cert         # custom TLS / self-signed CA for in-house Git servers (argocd-tls-certs-cm)
```

---

## RBAC and Security

```
topic::argocd::security::rbac-model       # Argo CD RBAC: subjects (users/groups/roles) → actions on objects (apps, repos, clusters)
topic::argocd::security::rbac-policy      # policy.csv in argocd-rbac-cm: p, <subject>, <resource>, <action>, <object>, <effect>
topic::argocd::security::rbac-resources   # resources: applications, projects, repositories, clusters, logs, exec, accounts
topic::argocd::security::rbac-actions     # actions: get, create, update, delete, sync, override, action/*
topic::argocd::security::rbac-object-scope # object scope: <project>/<app> patterns; wildcards for app/cluster matching
topic::argocd::security::rbac-default     # policy.default: fallback role (e.g. role:readonly) for unmatched requests
topic::argocd::security::builtin-roles    # built-in roles: role:admin (full), role:readonly (view-only)
topic::argocd::security::groups           # g, <user/group>, <role>: bind OIDC/SSO groups to Argo CD roles
topic::argocd::security::sso-oidc         # SSO via OIDC: configure issuer/clientID in argocd-cm; group claims drive RBAC
topic::argocd::security::dex-connectors   # Dex connectors: GitHub, GitLab, LDAP, SAML federation when IdP lacks native OIDC
topic::argocd::security::local-accounts   # local accounts: admin + extra accounts in argocd-cm; apiKey vs login capabilities
topic::argocd::security::project-roles    # AppProject roles + JWT tokens: scoped automation creds for CI pipelines
topic::argocd::security::admin-disable    # disable built-in admin (admin.enabled=false) once SSO is configured — hardening
topic::argocd::security::secrets          # secrets handling: Argo CD does NOT manage secrets; integrate SOPS / Sealed Secrets / ESO / Vault
topic::argocd::security::app-in-any-ns    # apps-in-any-namespace: allow Application CRs outside argocd ns; tenant isolation
```

---

## Notifications

```
topic::argocd::notify::triggers           # triggers: when to notify (on-sync-succeeded, on-health-degraded, on-sync-failed)
topic::argocd::notify::templates          # templates: message body rendered with app context; per-service formatting
topic::argocd::notify::services           # services: Slack, email, webhook, Telegram, etc. configured in argocd-notifications-cm
topic::argocd::notify::subscriptions      # subscriptions: notifications.argoproj.io/subscribe annotation on Application
topic::argocd::notify::state-dedup        # notification state: annotations track sent alerts to avoid duplicate sends
```

---

## Observability

```
topic::argocd::observe::metrics           # Prometheus metrics: per-controller and per-application sync/health gauges & counters
topic::argocd::observe::app-metrics       # application metrics: argocd_app_info, sync status, health status, reconcile durations
topic::argocd::observe::api-metrics       # API/server metrics: gRPC request counts, latencies; repo-server git fetch metrics
topic::argocd::observe::events            # Kubernetes Events emitted on sync/health changes; surfaced in app timeline
topic::argocd::observe::audit             # audit trail: Git history + Argo CD events + sync history (rollback points)
topic::argocd::observe::grafana           # Grafana dashboards: official Argo CD dashboards for controller + app fleet health
```

---

## CLI and Operations

```
topic::argocd::cli::login                 # argocd login <server>: authenticate CLI; --sso, --core, context management
topic::argocd::cli::app-create            # argocd app create: imperative app creation (prefer declarative manifests in prod)
topic::argocd::cli::app-sync              # argocd app sync <app>: trigger sync; --prune, --resource, --revision flags
topic::argocd::cli::app-diff              # argocd app diff <app>: show live vs desired diff before syncing
topic::argocd::cli::app-history           # argocd app history / rollback: list sync history, roll back to a prior revision
topic::argocd::cli::app-get               # argocd app get <app>: show sync/health status and resource tree
topic::argocd::cli::app-wait              # argocd app wait: block until app reaches Synced + Healthy (CI gating)
topic::argocd::cli::app-set               # argocd app set: patch app spec params (image tags, value files) from CLI
topic::argocd::cli::repo-cluster          # argocd repo add / cluster add: manage repos and clusters imperatively
topic::argocd::cli::admin                 # argocd admin: backup/restore (export/import), settings validation, dashboard
topic::argocd::cli::context               # argocd context: switch between multiple Argo CD server contexts
topic::argocd::ops::ha                    # HA install: controller/repo-server/server replicas + Redis HA; resource tuning
topic::argocd::ops::backup                # disaster recovery: export Applications/Projects/Settings; Git remains source of truth
topic::argocd::ops::declarative-setup     # declarative install: kustomize/helm install + apps-of-apps to bootstrap itself
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Argo CD

Argo CD decks skew heavily toward `bloom::remember` (which controller renders
manifests? what does `selfHeal` do?) and `bloom::understand` (why is pull-based
delivery safer than push?). Real operations are scenario-based:
an app is stuck `OutOfSync` despite Git matching the cluster, or a sync applies
resources in the wrong order. That demands `bloom::apply` (write an Application
with automated sync + prune + a PreSync migration hook) and `bloom::analyze`
(an app shows Healthy but OutOfSync forever — trace which `ignoreDifferences` or
diff-normalization rule is missing). The sync-status-vs-health distinction and
sync-wave/hook ordering are the highest-density failure areas.

| Level               | Example card type                                                                                                  |
|---------------------|--------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What are the four GitOps principles?                                                                               |
| `bloom::understand` | Why does enabling `selfHeal` revert manual `kubectl edit` changes?                                                 |
| `bloom::apply`      | Write an Application manifest with automated sync, prune, CreateNamespace, and a PreSync DB-migration Job hook     |
| `bloom::analyze`    | An app is permanently `OutOfSync` though the Deployment is Healthy — list the causes and how to diagnose each      |
| `bloom::evaluate`   | Should this team use an `ApplicationSet` cluster generator or app-of-apps for fleet rollout? Justify the tradeoffs |
