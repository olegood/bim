# Argo Workflows Tag Taxonomy

Tag taxonomy for Argo Workflows, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::argo-workflows` — all Argo Workflows knowledge lives under this single root.
Search with `tag:topic::argo-workflows*` to find every card in the ecosystem.

**Scope:** Argo Workflows, the container-native workflow engine for Kubernetes: its architecture, the `Workflow` spec,
the template types, steps and DAGs, parameters, variables and expressions, artifacts and artifact repositories, loops
and data processing, failure handling, concurrency control, reusable and scheduled workflows, cleanup and storage,
security, the `argo` CLI, and running the controller.

**Version:** Argo Workflows v4.1 (checked 2026-12-12 against the v4.1.7 documentation at
[argo-workflows.readthedocs.io](https://argo-workflows.readthedocs.io/)). v4.0 removed the singular `schedule`, `mutex`,
and `semaphore` fields, which older material still shows; `legacy::*` holds what changed.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Template types and artifacts are the likeliest to need a fourth.

**Related files:**

- `argo-events.md` — `topic::argo-events::*` owns event sources, sensors, and the trigger that submits a workflow; this
  file keeps the Argo Server's own event endpoint (`reuse::event-binding`)
- `argocd.md` — `topic::argocd::hooks::*` owns resource hooks, including a `Workflow` used as one; this file keeps the
  workflow itself
- `kubernetes.md` — `topic::k8s::*` owns Jobs, CronJobs, RBAC objects, volumes, and Pod scheduling, and the CI/CD
  overview (`k8s::cncf::ci-cd`); this file keeps how a workflow uses them

---

## Table of Contents

- [Fundamentals and Architecture](#fundamentals-and-architecture)
- [Workflow Spec](#workflow-spec)
- [Template Types](#template-types)
- [Steps and DAGs](#steps-and-dags)
- [Parameters, Variables, and Expressions](#parameters-variables-and-expressions)
- [Artifacts](#artifacts)
- [Loops and Data Processing](#loops-and-data-processing)
- [Failure Handling and Lifecycle](#failure-handling-and-lifecycle)
- [Concurrency Control](#concurrency-control)
- [Reusable and Scheduled Workflows](#reusable-and-scheduled-workflows)
- [Cleanup and Storage](#cleanup-and-storage)
- [Security and Access](#security-and-access)
- [CLI and UI](#cli-and-ui)
- [Operations](#operations)
- [Version Changes](#version-changes)
- [Bloom's Guidance](#blooms-guidance)

---

## Fundamentals and Architecture

```
topic::argo-workflows::arch::what-is     # container-native workflow engine: each step runs as a Pod; workflows are Kubernetes custom resources
topic::argo-workflows::arch::use-cases   # use cases: CI/CD, data and batch processing, machine learning pipelines, infrastructure automation
topic::argo-workflows::arch::crds        # CRDs: Workflow, WorkflowTemplate, ClusterWorkflowTemplate, CronWorkflow, WorkflowEventBinding; WorkflowTaskSet, WorkflowTaskResult
topic::argo-workflows::arch::live-object # a Workflow is definition and state in one: spec (what to run) plus status.nodes (what happened)
topic::argo-workflows::arch::controller  # workflow-controller: watches Workflows and Pods, creates the Pods, updates status; runs without the Argo Server
topic::argo-workflows::arch::server      # argo-server: REST/gRPC API and web UI on port 2746; optional, does no reconciling
topic::argo-workflows::arch::pod-anatomy # a workflow Pod: init container (fetches artifacts), main (the user's image), wait (saves outputs, cleanup)
topic::argo-workflows::arch::executor    # argoexec, the emissary executor: the only one since v3.4; runs the user's command as a subprocess, no privileged access
topic::argo-workflows::arch::agent       # agent Pod: one per workflow, runs HTTP and plugin templates; talks to the controller through WorkflowTaskSet
topic::argo-workflows::arch::vs-jobs     # vs Kubernetes Job and CronJob: dependencies, passing data between steps, conditions, retries per step
topic::argo-workflows::arch::phases      # workflow phases Pending, Running, Succeeded, Failed, Error; node phases add Skipped and Omitted; Failed vs Error
```

---

## Workflow Spec

```
topic::argo-workflows::spec::structure         # minimal Workflow: apiVersion argoproj.io/v1alpha1, kind, metadata, spec.entrypoint, spec.templates
topic::argo-workflows::spec::entrypoint        # spec.entrypoint: the name of the template that runs first ("main" function)
topic::argo-workflows::spec::generate-name     # metadata.generateName vs name: a new object per submission; kubectl create, not apply
topic::argo-workflows::spec::arguments         # spec.arguments: workflow-level parameters and artifacts; overridden on submit
topic::argo-workflows::spec::template-defaults # spec.templateDefaults: values for every template (timeout, retryStrategy); the template's own value wins
topic::argo-workflows::spec::pod-settings      # nodeSelector, tolerations, affinity, podMetadata, securityContext: workflow level, overridden per template
topic::argo-workflows::spec::pod-spec-patch    # podSpecPatch: strategic merge patch on the Pod spec; parameterized resource limits
topic::argo-workflows::spec::suspend           # spec.suspend: true creates or holds a workflow paused
topic::argo-workflows::spec::volumes           # volumes and volumeClaimTemplates: share files between steps without artifacts; PVC per workflow
topic::argo-workflows::spec::secrets           # secrets in a template: env valueFrom.secretKeyRef or a mounted volume, same syntax as a Pod
```

---

## Template Types

```
topic::argo-workflows::template::concept       # a template is a function: inputs, outputs, one unit of work; definitions (do work) vs invocators (steps and dag, which call other templates)
topic::argo-workflows::template::container     # container template: image, command, args; the same spec as a Kubernetes container
topic::argo-workflows::template::script        # script template: container plus source: an inline script; stdout becomes outputs.result
topic::argo-workflows::template::resource      # resource template: action get, create, apply, delete, replace, patch on any manifest; successCondition, failureCondition
topic::argo-workflows::template::suspend       # suspend template: wait for a duration or a manual argo resume; approval gates, intermediate inputs
topic::argo-workflows::template::container-set # containerSet: several containers in one Pod with dependencies; shared emptyDir, fewer Pods
topic::argo-workflows::template::http          # HTTP template: request from the agent, no Pod per call; url, method, headers, successCondition
topic::argo-workflows::template::plugin        # plugin template: custom executor plugins over RPC; off by default, ARGO_EXECUTOR_PLUGINS
topic::argo-workflows::template::data          # data template: one source (artifactPaths) plus serial transformations (expression)
topic::argo-workflows::template::inline        # inline templates: a template body written inside a step or a DAG task; one level only
topic::argo-workflows::template::sidecars      # sidecars: containers next to main in the same Pod (nginx, Docker-in-Docker); stopped when main ends
topic::argo-workflows::template::daemon        # daemon containers (daemon: true): run in the background across steps; reached by steps.<name>.ip
```

---

## Steps and DAGs

```
topic::argo-workflows::flow::steps-syntax            # steps is a list of lists: outer items run in sequence, inner items in parallel ("- -" vs "-")
topic::argo-workflows::flow::dag-syntax              # dag.tasks with dependencies: [A, B]; tasks without dependencies start at once; multiple roots
topic::argo-workflows::flow::steps-vs-dag            # steps vs DAG: simple ordered stages vs maximum parallelism for complex graphs; either can call the other
topic::argo-workflows::flow::diamond                 # diamond pattern: A, then B and C in parallel, then D; fan-out and fan-in
topic::argo-workflows::flow::depends                 # depends: boolean logic on task results, "A && (B.Succeeded || B.Skipped) && !C.Failed"
topic::argo-workflows::flow::depends-results         # task results in depends: Succeeded, Failed, Errored, Skipped, Omitted, Daemoned; AnySucceeded, AllFailed for loops
topic::argo-workflows::flow::depends-vs-dependencies # depends vs dependencies: not both in one DAG; a bare name means Succeeded || Skipped || Daemoned
topic::argo-workflows::flow::fail-fast               # dag.failFast (default true): no new tasks after a failure; false lets every branch finish
topic::argo-workflows::flow::target                  # dag.target: run only the named tasks and what they depend on
topic::argo-workflows::flow::when                    # when: run a step or task only if the condition holds ("{{steps.flip.outputs.result}} == heads"); Skipped otherwise
topic::argo-workflows::flow::nesting                 # nested templates: steps or a DAG that calls another steps or DAG template
topic::argo-workflows::flow::recursion               # recursion: a template that calls itself until a when condition stops it
```

---

## Parameters, Variables, and Expressions

```
topic::argo-workflows::param::inputs               # inputs.parameters: declare in the template, pass with arguments, read as {{inputs.parameters.x}}; default, enum
topic::argo-workflows::param::outputs              # outputs.parameters with valueFrom.path: a file's content becomes a parameter; valueFrom.default
topic::argo-workflows::param::result               # outputs.result: stdout of a script, container, or HTTP template as {{steps.x.outputs.result}}
topic::argo-workflows::param::step-vs-task-scope   # {{steps.x…}} in a steps template vs {{tasks.x…}} in a DAG
topic::argo-workflows::param::global               # global values: workflow.parameters, workflow.name, workflow.uid, workflow.namespace; globalName exports an output
topic::argo-workflows::param::simple-vs-expression # simple tag {{x}} (text substitution) vs expression tag {{=x}} (evaluated with expr)
topic::argo-workflows::param::expression-functions # expression helpers: asInt, asFloat, string, toJson, jsonpath, filter, map, sprig.*; ['my-param'] for hyphens
topic::argo-workflows::param::conditional-output   # conditional outputs: valueFrom.expression and fromExpression choose between branches
topic::argo-workflows::param::skipped-output       # outputs of a skipped or omitted node are absent, not empty: valueFrom.default, input default, ?? operator
topic::argo-workflows::param::passing              # overriding on submit: argo submit -p name=value, --parameter-file; submit-time value beats the spec
topic::argo-workflows::param::vs-artifact          # parameter (small string in the Workflow object) vs artifact (file or directory in external storage)
```

---

## Artifacts

```
topic::argo-workflows::artifact::concept        # artifacts: files or directories a step saves and a later step loads; need an artifact repository
topic::argo-workflows::artifact::output         # generating: outputs.artifacts with name and path; the wait container uploads it
topic::argo-workflows::artifact::input          # consuming: inputs.artifacts with name and path; the init container unpacks it there; mode, optional
topic::argo-workflows::artifact::passing        # passing: arguments.artifacts with from: "{{steps.gen.outputs.artifacts.x}}" (tasks.* in a DAG)
topic::argo-workflows::artifact::repository     # artifact repository: S3, MinIO, GCS, Azure Blob, OSS; artifactRepository in workflow-controller-configmap
topic::argo-workflows::artifact::repository-ref # artifactRepositoryRef: repositories in a ConfigMap (artifact-repositories) per namespace; a default key
topic::argo-workflows::artifact::key-only       # key-only artifacts: give only the key; bucket and credentials come from the configured repository
topic::argo-workflows::artifact::hardwired      # built-in artifact sources: git, http, s3, gcs, raw; load a repo or a file without a generating step
topic::argo-workflows::artifact::archive        # archive strategy: tar + gzip by default; none: {} uploads as is; tar.compressionLevel
topic::argo-workflows::artifact::gc             # artifactGC: OnWorkflowCompletion, OnWorkflowDeletion, Never; per workflow or artifact; finalizer, forceFinalizerRemoval
topic::argo-workflows::artifact::naming         # artifact keys: parameterize with {{workflow.uid}} so concurrent workflows don't overwrite each other
topic::argo-workflows::artifact::credentials    # access to the store: accessKeySecret/secretKeySecret, IAM roles for service accounts (IRSA), workload identity
topic::argo-workflows::artifact::vs-volume      # artifacts vs a shared volume: transfer cost and durability vs speed and access mode (ReadWriteOnce)
topic::argo-workflows::artifact::plugins        # artifact plugins: custom storage drivers for a store that isn't built in
```

---

## Loops and Data Processing

```
topic::argo-workflows::data::with-items     # withItems: a static list in the spec; {{item}} for values, {{item.key}} for objects; iterations run in parallel
topic::argo-workflows::data::with-param     # withParam: a JSON array from a parameter or an earlier step's output; loops sized at run time
topic::argo-workflows::data::with-sequence  # withSequence: a range of numbers; count, or start and end, with format
topic::argo-workflows::data::aggregate      # results of a loop: outputs.parameters as one JSON array; each iteration must print valid JSON
topic::argo-workflows::data::fan-out-fan-in # map-reduce: split the input, process parts with withParam, join the results in one step
topic::argo-workflows::data::artifact-paths # artifactPaths source: list the files in a bucket, filter and map them, loop over the result
topic::argo-workflows::data::batch-limits   # running many Pods: parallelism, resource requests, spot nodes by nodeSelector; resource duration as a cost hint
topic::argo-workflows::data::external-jobs  # external jobs: a resource template that creates a Job or SparkApplication and waits on successCondition
topic::argo-workflows::data::memoize        # memoize: key, maxAge, cache ConfigMap; skips a step whose output is cached; 1 MB ConfigMap limit
topic::argo-workflows::data::work-avoidance # work avoidance: marker files on a PVC or in an artifact; a step exits early if its work is done
topic::argo-workflows::data::backfill       # backfill: argo cron backfill runs a schedule for past dates; workflow.scheduledTime
```

---

## Failure Handling and Lifecycle

```
topic::argo-workflows::failure::retry-strategy    # retryStrategy: limit, backoff (duration, factor, maxDuration), affinity; per template or workflow
topic::argo-workflows::failure::retry-policy      # retryPolicy: OnFailure (default), OnError, OnTransientError, Always; failure (exit code) vs error (infrastructure)
topic::argo-workflows::failure::retry-expression  # retryStrategy.expression with lastRetry.exitCode, status, duration, message; default policy becomes Always
topic::argo-workflows::failure::pod-restarts      # automatic Pod restarts: eviction or disk pressure before main starts; separate from retryStrategy
topic::argo-workflows::failure::timeout           # activeDeadlineSeconds on the workflow or a template; timeout in a template
topic::argo-workflows::failure::continue-on       # continueOn: failed or error, so the next step runs anyway; depends is the DAG's way
topic::argo-workflows::failure::exit-handler      # onExit: a template that always runs at the end; workflow.status, workflow.failures; cleanup and notifications
topic::argo-workflows::failure::lifecycle-hooks   # hooks: a template run when an expression holds (workflow.status == "Running"); a hook named exit is an exit handler
topic::argo-workflows::failure::retry-vs-resubmit # argo retry (same workflow, reruns failed nodes) vs argo resubmit (a new workflow; --memoized)
topic::argo-workflows::failure::stop-vs-terminate # argo stop (exit handlers still run) vs argo terminate (ends at once, no exit handlers)
```

---

## Concurrency Control

```
topic::argo-workflows::concurrency::parallelism       # parallelism: max Pods at once in a workflow or a template
topic::argo-workflows::concurrency::controller-limits # controller limits: parallelism and namespaceParallelism in the controller ConfigMap; workflows wait in Pending
topic::argo-workflows::concurrency::mutex             # synchronization.mutexes: one holder at a time, for a workflow or a template
topic::argo-workflows::concurrency::semaphore         # synchronization.semaphores: up to N holders; the size comes from a ConfigMap key
topic::argo-workflows::concurrency::database-locks    # database locks: mutexes and semaphores shared by several controllers or clusters through SQL
topic::argo-workflows::concurrency::priority          # spec.priority orders waiting workflows; podPriorityClassName is the Pods' scheduling priority
```

---

## Reusable and Scheduled Workflows

```
topic::argo-workflows::reuse::workflow-template     # WorkflowTemplate: a workflow definition stored in a namespace; a library of templates; takes any WorkflowSpec field
topic::argo-workflows::reuse::template-naming       # WorkflowTemplate (a CRD) vs template (one entry under spec.templates)
topic::argo-workflows::reuse::cluster-template      # ClusterWorkflowTemplate: cluster-scoped, usable from every namespace; clusterScope: true in the reference
topic::argo-workflows::reuse::template-ref          # templateRef: call one template of a WorkflowTemplate from a step or DAG task (name, template)
topic::argo-workflows::reuse::workflow-template-ref # workflowTemplateRef: run a whole WorkflowTemplate as a Workflow; arguments merge, entrypoint can change
topic::argo-workflows::reuse::workflow-of-workflows # workflow of workflows: a resource template creates child Workflows and waits for them
topic::argo-workflows::reuse::cron-workflow         # CronWorkflow: schedules (a list), timezone, workflowSpec, workflowMetadata, suspend
topic::argo-workflows::reuse::cron-concurrency      # CronWorkflow concurrencyPolicy: Allow (default), Forbid, Replace
topic::argo-workflows::reuse::cron-missed           # startingDeadlineSeconds: run a schedule missed during a controller crash; daylight saving skips and repeats
topic::argo-workflows::reuse::cron-stop             # CronWorkflow history and stopping: successfulJobsHistoryLimit, failedJobsHistoryLimit, stopStrategy.expression, when
topic::argo-workflows::reuse::event-binding         # WorkflowEventBinding and the Argo Server's /api/v1/events endpoint: submit a template on a webhook; not Argo Events
topic::argo-workflows::reuse::gitops                # WorkflowTemplates and CronWorkflows kept in Git and applied by Argo CD
```

---

## Cleanup and Storage

```
topic::argo-workflows::cleanup::ttl          # ttlStrategy: secondsAfterCompletion, secondsAfterSuccess, secondsAfterFailure; deletes the Workflow object
topic::argo-workflows::cleanup::pod-gc       # podGC strategy: OnPodCompletion, OnPodSuccess, OnWorkflowCompletion, OnWorkflowSuccess; unset keeps the Pods
topic::argo-workflows::cleanup::volume-gc    # volumeClaimGC: OnWorkflowSuccess (default) or OnWorkflowCompletion for the workflow's PVCs
topic::argo-workflows::cleanup::archive      # workflow archive: finished workflows in PostgreSQL, MySQL, or MariaDB (persistence.archive); no Pod logs
topic::argo-workflows::cleanup::archive-logs # archiveLogs: Pod logs saved to the artifact repository; controller, workflow, and template levels
topic::argo-workflows::cleanup::offload      # large workflows: the 1 MB object limit, compressedNodes, nodeStatusOffLoad to a database
topic::argo-workflows::cleanup::defaults     # workflowDefaults in the controller ConfigMap: cleanup and other values for every workflow; the workflow's value wins
```

---

## Security and Access

```
topic::argo-workflows::security::service-account # serviceAccountName: the identity of the workflow's Pods; the namespace default one is not for production
topic::argo-workflows::security::executor-rbac   # minimum executor RBAC: create and patch on workflowtaskresults; resource templates need more
topic::argo-workflows::security::auth-mode       # argo-server --auth-mode: client (default since v3.0), server, sso; several at once
topic::argo-workflows::security::sso-rbac        # SSO with RBAC: OIDC groups mapped to service accounts by the workflows.argoproj.io/rbac-rule annotation
topic::argo-workflows::security::access-token    # API access: a service account token as a Bearer token; argo auth token
topic::argo-workflows::security::restrictions    # workflowRestrictions templateReferencing: Strict or Secure, so users run only approved WorkflowTemplates
topic::argo-workflows::security::pod-security    # running as non-root: securityContext on the workflow; emptyDir for outputs
```

---

## CLI and UI

```
topic::argo-workflows::cli::submit      # argo submit: --watch, --wait, --log, -p, --serviceaccount, --entrypoint, --dry-run
topic::argo-workflows::cli::submit-from # argo submit --from workflowtemplate/<name>, clusterworkflowtemplate/<name>, cronwf/<name>
topic::argo-workflows::cli::inspect     # argo list, get, logs, watch, wait; @latest for the last workflow
topic::argo-workflows::cli::control     # argo suspend, resume, node set; delete
topic::argo-workflows::cli::lint        # argo lint: check manifests offline or against the server; argo convert for old syntax
topic::argo-workflows::cli::templates   # argo template, cluster-template, cron: create, list, get, update, delete, suspend, resume
topic::argo-workflows::cli::artifacts   # argo cp: copy a workflow's artifacts to the local disk; argo archive for archived workflows
topic::argo-workflows::cli::vs-kubectl  # argo vs kubectl: syntax checks and readable output vs plain CRUD on the custom resources
topic::argo-workflows::cli::ui          # web UI: graph and timeline views, logs, artifacts, submit from a template
```

---

## Operations

```
topic::argo-workflows::ops::install           # install scopes: cluster (default), namespace, managed namespace (--namespaced, --managed-namespace); Helm chart
topic::argo-workflows::ops::controller-config # workflow-controller-configmap: artifactRepository, persistence, parallelism, workflowDefaults, links
topic::argo-workflows::ops::instance-id       # instanceID: several controllers in one cluster, each handling the workflows with its label
topic::argo-workflows::ops::ha                # controller HA: leader election, one active replica and hot standbys; argo-server scales out
topic::argo-workflows::ops::scaling           # scaling: the controller only scales up (CPU, memory, --workflow-workers, --qps); sharding by namespace or instance
topic::argo-workflows::ops::metrics           # metrics: controller metrics on port 9090 /metrics; custom metrics in a workflow or template (gauge, counter, histogram)
topic::argo-workflows::ops::troubleshoot      # diagnosing: a stuck Pending workflow, missing RBAC, an artifact upload error in wait, a Pod that can't schedule
```

---

## Version Changes

```
topic::argo-workflows::legacy::singular-fields # removed in v4.0: schedule, mutex, semaphore; now the lists schedules, mutexes, semaphores; argo convert
topic::argo-workflows::legacy::executors       # docker, kubelet, k8sapi, and pns executors: removed in v3.4 in favor of emissary
topic::argo-workflows::legacy::full-crds       # v4.0 ships CRDs with full validation: too large for client-side apply, so use server-side apply
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Argo Workflows

Argo Workflows decks over-produce `bloom::remember` cards that list things (the template types, the three loop fields,
the retry policies) and `bloom::understand` cards on steps against DAG. The work itself is writing and debugging
specs, so the missing cards are `bloom::apply` (write the `arguments` block that hands one task's artifact to the
next, or a `depends` expression that tolerates a skipped task) and `bloom::analyze` (a `withParam` loop fails although
the generating step succeeded: is the output valid JSON, and is the tag `steps` or `tasks`?). Similar pairs need
contrast cards: `templateRef` and `workflowTemplateRef`, retry and resubmit, stop and terminate.

| Level               | Example card type                                                                                      |
|---------------------|--------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which field of a `Workflow` spec names the template that runs first?                                   |
| `bloom::understand` | Why does `argo stop` still run the exit handler, but `argo terminate` does not?                        |
| `bloom::apply`      | In a DAG, task `report` must run if `test` failed or was skipped. Write its `depends`.                 |
| `bloom::analyze`    | A step uploads its artifact, but the next step's input path is empty. Which three places do you check? |
| `bloom::evaluate`   | A pipeline passes 50 GB between ten steps. Artifacts in S3 or one shared volume? Justify the choice.   |
