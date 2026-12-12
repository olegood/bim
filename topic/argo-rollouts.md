# Argo Rollouts Tag Taxonomy

Tag taxonomy for Argo Rollouts, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::argo-rollouts` — all Argo Rollouts knowledge lives under this single root.
Search with `tag:topic::argo-rollouts*` to find every card in the ecosystem.

**Scope:** Argo Rollouts, the progressive delivery controller for Kubernetes: its architecture, the `Rollout` resource,
the blue-green and canary strategies, traffic management, analysis (`AnalysisTemplate`, `AnalysisRun`, metric
providers), experiments, promotion and rollback, migrating from a Deployment, the kubectl plugin, and operating the
controller.

**Version:** Argo Rollouts v1.11 (checked 2026-12-12 against the v1.11.0 documentation at
[argo-rollouts.readthedocs.io](https://argo-rollouts.readthedocs.io/)).

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Canary and analysis are the likeliest to need a fourth.

**Related files:**

- `argocd.md` — `topic::argocd::*` owns Argo CD's health checks, sync, and its own rollback; this file keeps how a
  `Rollout` behaves under Argo CD (`ops::argocd`)
- `kubernetes.md` — `topic::k8s::workloads::deployment::*` owns the Deployment, its rolling update, and blue-green and
  canary built from plain Deployments and Services; this file keeps what the `Rollout` resource adds
- `istio.md` — `topic::istio::traffic::*` owns VirtualService and DestinationRule; this file keeps how the controller
  changes them
- `observability.md` — `topic::obs::*` owns Prometheus and PromQL; this file keeps their use in an analysis metric

---

## Table of Contents

- [Fundamentals and Architecture](#fundamentals-and-architecture)
- [Rollout Resource](#rollout-resource)
- [Blue-Green Strategy](#blue-green-strategy)
- [Canary Strategy](#canary-strategy)
- [Traffic Management](#traffic-management)
- [Analysis](#analysis)
- [Experiments](#experiments)
- [Promotion, Abort, and Rollback](#promotion-abort-and-rollback)
- [Migration](#migration)
- [Kubectl Plugin](#kubectl-plugin)
- [Operations and Integration](#operations-and-integration)
- [Bloom's Guidance](#blooms-guidance)

---

## Fundamentals and Architecture

```
topic::argo-rollouts::arch::what-is              # controller and CRDs for blue-green, canary, analysis, and experiments; works without Argo CD or a service mesh
topic::argo-rollouts::arch::progressive-delivery # progressive delivery: release to a growing share of users, measure, then promote or roll back automatically
topic::argo-rollouts::arch::strategies-compared  # strategies: RollingUpdate, Recreate, blue-green, canary; downtime, cost, blast radius, traffic control
topic::argo-rollouts::arch::choosing             # blue-green vs canary: can two versions run together? queue workers, shared files, need for a traffic manager
topic::argo-rollouts::arch::deployment-limits    # what a Deployment lacks: traffic control, checks against metrics, automatic abort and rollback
topic::argo-rollouts::arch::controller           # argo-rollouts controller: acts only on Rollout resources, ignores Deployments; one controller per cluster
topic::argo-rollouts::arch::crds                 # CRDs: Rollout, AnalysisTemplate, ClusterAnalysisTemplate, AnalysisRun, Experiment
topic::argo-rollouts::arch::replicasets          # ReplicaSets: stable and canary, or active and preview; rollouts-pod-template-hash label; managed by the controller
topic::argo-rollouts::arch::limits               # scope limits: one application and one cluster per Rollout; short releases (minutes to hours), not preview environments
```

---

## Rollout Resource

```
topic::argo-rollouts::rollout::spec               # Rollout spec: a Deployment's fields plus spec.strategy.blueGreen or spec.strategy.canary; apiVersion argoproj.io/v1alpha1
topic::argo-rollouts::rollout::first-deploy       # the first deploy skips the strategy: full scale at once, no steps or analysis, until a stable version exists
topic::argo-rollouts::rollout::update-trigger     # what starts an update: a change of spec.template; changing replicas or the strategy does not
topic::argo-rollouts::rollout::phases             # phases: Progressing, Paused, Healthy, Degraded; an aborted rollout is Degraded
topic::argo-rollouts::rollout::progress-deadline  # progressDeadlineSeconds (default 600) and progressDeadlineAbort: report a stuck update or abort it
topic::argo-rollouts::rollout::paused             # spec.paused: a manual pause at any time; scaling by the HPA still works
topic::argo-rollouts::rollout::revision-history   # revisionHistoryLimit (default 10): old ReplicaSets kept for rollback
topic::argo-rollouts::rollout::restart            # restart: spec.restartAt recreates the Pods without a new update; evicts up to maxUnavailable, honors PDBs
topic::argo-rollouts::rollout::hpa                # autoscaling: the HPA targets the Rollout through its /scale subresource and sets spec.replicas, the controller splits them between versions; VPA
topic::argo-rollouts::rollout::ephemeral-metadata # ephemeral metadata: canaryMetadata, stableMetadata, activeMetadata, previewMetadata; labels only while in that role
topic::argo-rollouts::rollout::anti-affinity      # antiAffinity: keep new Pods off the old version's nodes, so autoscaler scale-down doesn't restart them
```

---

## Blue-Green Strategy

```
topic::argo-rollouts::bluegreen::concept          # blue-green: both versions at full scale, one switch of all traffic; instant rollback, double the resources
topic::argo-rollouts::bluegreen::services         # activeService (required) and previewService: the controller changes the Services' selectors
topic::argo-rollouts::bluegreen::sequence         # sequence: new ReplicaSet, preview, pre-promotion analysis, pause, switch, post-promotion analysis, scale down
topic::argo-rollouts::bluegreen::auto-promotion   # autoPromotionEnabled (default true) and autoPromotionSeconds: promote at once, after a delay, or by hand
topic::argo-rollouts::bluegreen::preview-replicas # previewReplicaCount: a small preview stack for tests, scaled to full size before the switch
topic::argo-rollouts::bluegreen::pre-promotion    # prePromotionAnalysis: checks before the switch; a failure aborts and traffic never moves
topic::argo-rollouts::bluegreen::post-promotion   # postPromotionAnalysis: checks after the switch; a failure moves traffic back to the previous version
topic::argo-rollouts::bluegreen::scale-down       # scaleDownDelaySeconds (default 30) and scaleDownDelayRevisionLimit: keep the old version up for a quick way back
```

---

## Canary Strategy

```
topic::argo-rollouts::canary::concept          # canary: a small share of traffic to the new version, raised step by step
topic::argo-rollouts::canary::set-weight       # setWeight step: percentage for the canary; without a traffic router it is approximated by Pod counts
topic::argo-rollouts::canary::pause            # pause step: duration (s by default, m, h) or {} until a manual promote
topic::argo-rollouts::canary::basic-vs-routed  # basic canary (replica ratio, coarse) vs canary with trafficRouting (exact weights, any replica count)
topic::argo-rollouts::canary::surge            # maxSurge and maxUnavailable (25% each): Pod counts of a basic canary; not used for them with trafficRouting
topic::argo-rollouts::canary::no-steps         # a canary without steps behaves like a rolling update
topic::argo-rollouts::canary::services         # canaryService and stableService: one Service per version; required for most traffic routers
topic::argo-rollouts::canary::set-canary-scale # setCanaryScale step: replicas, weight, or matchTrafficWeight; Pod count apart from the weight, its overload trap
topic::argo-rollouts::canary::dynamic-stable   # dynamicStableScale: shrink the stable ReplicaSet as traffic moves; saves Pods, slows an abort
topic::argo-rollouts::canary::header-route     # setHeaderRoute step: send requests with a given header to the canary; needs managedRoutes
topic::argo-rollouts::canary::mirror-route     # setMirrorRoute step: copy a share of requests to the canary and ignore its answers; Istio only
topic::argo-rollouts::canary::ping-pong        # pingPong: two fixed Services swap the stable role, so no selector changes at promotion (ALB, Istio)
topic::argo-rollouts::canary::step-types       # other steps: analysis, experiment, plugin, replicaProgressThreshold; steps run in order
```

---

## Traffic Management

```
topic::argo-rollouts::traffic::concept        # trafficRouting: the controller edits the router's resources to match the step; weight, header, mirror
topic::argo-rollouts::traffic::why-router     # why a Service isn't enough: kube-proxy spreads by Pod, so 1% needs 100 Pods; a mesh or ingress splits by request
topic::argo-rollouts::traffic::istio          # Istio: VirtualService route weights; host-level (two Services) or subset-level (DestinationRule) splitting
topic::argo-rollouts::traffic::nginx          # NGINX Ingress: stableIngress; the controller creates a canary Ingress with canary-weight annotations
topic::argo-rollouts::traffic::alb            # AWS ALB: weighted target groups through the Ingress action annotation; rootService, servicePort
topic::argo-rollouts::traffic::gateway-api    # Gateway API: HTTPRoute weights through a traffic router plugin; new routers come only as plugins
topic::argo-rollouts::traffic::other-routers  # other routers: Traefik, Ambassador, APISIX, SMI, HAProxy, Kong, Google Cloud; several at once
topic::argo-rollouts::traffic::managed-routes # managedRoutes: route names the controller may add or remove; their order sets the precedence
```

---

## Analysis

```
topic::argo-rollouts::analysis::concept            # analysis: metric queries decide whether an update goes on, aborts, or pauses for a person
topic::argo-rollouts::analysis::template-vs-run    # AnalysisTemplate (what to measure) vs AnalysisRun (one execution with its results, like a Job)
topic::argo-rollouts::analysis::cluster-template   # ClusterAnalysisTemplate: shared by all namespaces; clusterScope: true in the reference
topic::argo-rollouts::analysis::background         # background analysis: canary.analysis runs beside the steps; startingStep delays it; a failure aborts
topic::argo-rollouts::analysis::inline             # inline analysis: an analysis step blocks the rollout until the run completes
topic::argo-rollouts::analysis::metric-fields      # metric fields: name, interval, count, initialDelay, provider; no interval means one measurement
topic::argo-rollouts::analysis::conditions         # successCondition and failureCondition: expressions on result, such as result[0] >= 0.95
topic::argo-rollouts::analysis::failure-limit      # failureLimit (default 0): failed measurements allowed before the run fails; -1 turns it off
topic::argo-rollouts::analysis::success-limit      # consecutiveSuccessLimit: succeed after N good measurements in a row; how it combines with failureLimit
topic::argo-rollouts::analysis::inconclusive       # Inconclusive: neither condition met, or none defined; the rollout pauses for a decision; inconclusiveLimit
topic::argo-rollouts::analysis::error-vs-failure   # error (the measurement couldn't be taken) vs failure (bad value); consecutiveErrorLimit (default 4)
topic::argo-rollouts::analysis::args               # args: passed from the Rollout, {{args.service-name}}; valueFrom secretKeyRef, podTemplateHashValue, fieldRef
topic::argo-rollouts::analysis::prometheus         # Prometheus provider: address and query; result is a vector, so result[0]; NaN and empty results
topic::argo-rollouts::analysis::job                # Job provider: run a Kubernetes Job such as a smoke test; its exit status is the result
topic::argo-rollouts::analysis::web                # Web provider: call an HTTP endpoint and read the JSON answer with jsonPath
topic::argo-rollouts::analysis::other-providers    # other providers: Datadog, New Relic, CloudWatch, Graphite, InfluxDB, Wavefront, SkyWalking, Kayenta; plugins
topic::argo-rollouts::analysis::multiple-templates # several templates in one run: metrics merged, names must be unique; templates that reference templates
topic::argo-rollouts::analysis::dry-run            # dryRun: measure a metric without letting it affect the rollout
topic::argo-rollouts::analysis::retention          # keeping results: measurementRetention, ttlStrategy, successfulRunHistoryLimit, unsuccessfulRunHistoryLimit
```

---

## Experiments

```
topic::argo-rollouts::experiment::concept   # Experiment: temporary ReplicaSets, with analysis, for a set duration; baseline vs canary, A/B tests
topic::argo-rollouts::experiment::spec      # Experiment spec: templates, duration, analyses, requiredForCompletion, progressDeadlineSeconds
topic::argo-rollouts::experiment::step      # experiment step in a canary: specRef stable or canary; weight sends traffic to it, with a traffic router
topic::argo-rollouts::experiment::lifecycle # when an Experiment ends: duration over, required analyses done, a failure, or spec.terminate
```

---

## Promotion, Abort, and Rollback

```
topic::argo-rollouts::release::promote            # promote: continue past a pause; --full skips the remaining steps, pauses, and analysis
topic::argo-rollouts::release::abort              # abort: traffic back to stable, phase Degraded; spec.template still holds the new version
topic::argo-rollouts::release::after-abort        # after an abort: retry the same version, or set the old image so the Rollout is Healthy again
topic::argo-rollouts::release::abort-scale-down   # abortScaleDownDelaySeconds (default 30): when the failed version's Pods go away; 0 keeps them
topic::argo-rollouts::release::automatic-rollback # automatic rollback: a failed AnalysisRun aborts the update; nothing is written to Git
topic::argo-rollouts::release::undo               # undo: go back to an earlier revision; runs the steps again unless a fast path applies
topic::argo-rollouts::release::rollback-window    # rollbackWindow.revisions: rolling back to a recent revision skips steps and analysis
topic::argo-rollouts::release::hotfix             # a new version during an update: the canary restarts from the first step; stable stays the last promoted version
```

---

## Migration

```
topic::argo-rollouts::migrate::convert      # convert a Deployment: change apiVersion and kind, replace the strategy; run both side by side before deleting
topic::argo-rollouts::migrate::workload-ref # workloadRef: the Rollout takes the Pod template from an existing Deployment; updates are made in the Deployment
topic::argo-rollouts::migrate::scale-down   # workloadRef.scaleDown: never, onsuccess, progressively; what happens to the Deployment's Pods
topic::argo-rollouts::migrate::traffic      # moving live traffic: Services switch only when the new Pods are ready; test with a temporary Service
topic::argo-rollouts::migrate::back         # back to a Deployment: the same two ways in reverse
```

---

## Kubectl Plugin

```
topic::argo-rollouts::cli::overview  # kubectl argo rollouts: optional plugin; it only reads and patches the resources, there is no separate API
topic::argo-rollouts::cli::get       # get rollout <name> --watch: a live tree of revisions, ReplicaSets, Pods, and AnalysisRuns
topic::argo-rollouts::cli::set-image # set image <rollout> <container>=<image>: start an update
topic::argo-rollouts::cli::control   # promote, abort, retry, pause, restart, undo: the command for each situation
topic::argo-rollouts::cli::status    # status <rollout>: wait until the rollout is healthy or fails; exit code for CI
topic::argo-rollouts::cli::lint      # lint -f: validate a Rollout manifest before applying it
topic::argo-rollouts::cli::terminate # terminate analysisrun or experiment; list; create
topic::argo-rollouts::cli::dashboard # dashboard: the local web UI for watching, promoting, and aborting rollouts
```

---

## Operations and Integration

```
topic::argo-rollouts::ops::install         # install: install.yaml (cluster-wide) vs namespace-install.yaml (CRDs apart); the argo-rollouts namespace
topic::argo-rollouts::ops::ha              # controller HA: several replicas with leader election
topic::argo-rollouts::ops::argocd          # with Argo CD: a paused Rollout shows as Suspended, an aborted one as Degraded; resume and restart actions
topic::argo-rollouts::ops::argocd-rollback # rollback in Rollouts (back to stable in the cluster) vs in Argo CD (an earlier Git revision); why they don't loop
topic::argo-rollouts::ops::helm-kustomize  # Helm works as is; Kustomize needs rollout-transform.yaml or an OpenAPI schema to patch a Rollout
topic::argo-rollouts::ops::metrics         # controller metrics on port 8090 /metrics: rollout_info, replicas, reconcile errors; Grafana dashboard
topic::argo-rollouts::ops::notifications   # notifications: triggers and templates in argo-rollouts-notification-configmap; subscribe by annotation
topic::argo-rollouts::ops::best-practices  # good practice: check that two versions can coexist, automate with metrics, keep releases short, skip infrastructure apps
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Argo Rollouts

Argo Rollouts decks stop at `bloom::remember` (which CRDs exist, what `setWeight` does) and `bloom::understand` (how
canary differs from blue-green). What people get wrong is the behavior over time: what the controller does after a
failed analysis, why the first deploy ignores every step, why 5% of traffic is impossible with four Pods and no
traffic router. That needs `bloom::apply` cards (write the steps for 10%, a ten-minute pause, an analysis, then 50%)
and `bloom::analyze` cards (a rollout is Degraded although every Pod is healthy: what happened, and what brings it back
to Healthy?).

| Level               | Example card type                                                                                      |
|---------------------|--------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which step pauses a canary until someone promotes it?                                                  |
| `bloom::understand` | Why does a `Rollout` ignore its canary steps on the very first deploy?                                 |
| `bloom::apply`      | Write a metric that fails the run after three measurements below a 95% success rate, one every minute. |
| `bloom::analyze`    | A canary is paused and its AnalysisRun says Inconclusive. Which metric definitions lead to that?       |
| `bloom::evaluate`   | A queue worker must be released with the least risk. Blue-green or canary? Justify the choice.         |
