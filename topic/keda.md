# KEDA Tag Taxonomy

Tag taxonomy for KEDA (Kubernetes Event-driven Autoscaling), following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::keda` — all KEDA knowledge lives under this single root.
Search with `tag:topic::keda*` to find every card in the ecosystem.

**Scope:** KEDA, the event-driven autoscaler for Kubernetes: its architecture and how it drives the HPA, the
`ScaledObject` and `ScaledJob` resources, activation and scale to zero, scaling modifiers, fallback and pausing,
authentication (`TriggerAuthentication`, `ClusterTriggerAuthentication`, pod identity, secret stores), the scalers in
common use and external scalers, the HTTP add-on, installation and operations, KEDA's own metrics and events,
troubleshooting, and the patterns for scaling a workload with it. The systems a scaler reads (Kafka, Redis,
Prometheus, AWS services) and the HPA itself have their own files (see Related files); this file holds what KEDA reads
from them and how.

**Version:** KEDA v2.21 (latest patch v2.21.1), tested on Kubernetes 1.34–1.36, and the KEDA HTTP add-on v0.16
(beta) (checked 2026-12-13 against the [KEDA v2.21 documentation](https://keda.sh/docs/2.21/), the
[kedacore/keda release notes](https://github.com/kedacore/keda/releases) for v2.19–v2.21, and the
[HTTP add-on v0.16 documentation](https://keda.sh/http-add-on/0.16/)).

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Scalers is the likeliest to need a fourth level (a scaler's authentication and modes).

**Related files:**

- `kubernetes.md` — `topic::k8s::workloads::hpa` owns the HPA itself (its algorithm, metric types, `behavior`,
  stabilization), `observability::metrics` the metrics-server and the metrics APIs, `admin::node-autoscaling` node
  autoscaling, and `cncf::serverless` the one-line ecosystem view of KEDA; this file keeps the HPA that KEDA generates
  and the settings it passes to it
- `kafka.md` — `topic::kafka::*` owns consumer groups, partitions, offsets, and lag (`ops::consumer-lag`); this file
  keeps the `kafka` scaler's metadata and its partition cap
- `redis.md` — `topic::redis::lists::*` and `streams::*` own lists, streams, consumer groups, and the PEL; this file
  keeps the `redis` and `redis-streams` scalers
- `observability.md` — `topic::obs::*` owns Prometheus, PromQL, and the OpenTelemetry Collector; this file keeps the
  `prometheus` trigger and the metrics KEDA exposes about itself
- `aws.md` — `topic::aws::*` owns SQS, CloudWatch, Kinesis, and IRSA and EKS Pod Identity (`containers::eks::iam`);
  this file keeps the AWS scalers and the `aws` pod identity provider
- `hashicorp.md` — `topic::hashicorp::vault::auth::kubernetes` owns Vault's Kubernetes auth method; this file keeps the
  `hashiCorpVault` source of a `TriggerAuthentication`
- `argo-rollouts.md` — `topic::argo-rollouts::rollout::hpa` owns how a `Rollout` splits the replicas the HPA sets;
  this file keeps a `ScaledObject` that targets a `Rollout`
- `argocd.md` — `topic::argocd::app::ignore-differences` owns `ignoreDifferences`; this file keeps why the replicas of
  a KEDA-scaled workload drift from Git

---

## Table of Contents

- [Fundamentals and Architecture](#fundamentals-and-architecture)
- [ScaledObject](#scaledobject)
- [Scaling Behavior](#scaling-behavior)
- [ScaledJob](#scaledjob)
- [Authentication](#authentication)
- [Scalers](#scalers)
- [HTTP Add-on](#http-add-on)
- [Installation and Operations](#installation-and-operations)
- [Observability](#observability)
- [Troubleshooting](#troubleshooting)
- [Patterns](#patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Fundamentals and Architecture

```
topic::keda::arch::what-is          # event-driven autoscaling for any workload: scale on queue depth, lag, or a query result, to and from zero; CNCF graduated; works with the HPA, not instead of it
topic::keda::arch::vs-hpa           # what KEDA adds over a plain HPA: external event sources, scale to zero, 70+ built-in scalers, authentication to the sources, a Job per event
topic::keda::arch::alternatives     # Prometheus Adapter, Datadog Cluster Agent, Knative Serving autoscaler, VPA: what each scales on and when KEDA fits better
topic::keda::arch::components       # keda-operator (controller, scalers, gRPC metrics service on 9666), keda-operator-metrics-apiserver, keda-admission-webhooks; namespace keda
topic::keda::arch::scaling-loop     # two phases: KEDA activates 0↔1 itself from each scaler's IsActive, the generated HPA scales 1↔N on the external metric
topic::keda::arch::external-metrics # the metrics server as provider of external.metrics.k8s.io/v1beta1 (APIService v1beta1.external.metrics.k8s.io): HPA → metrics server → operator → scaler
topic::keda::arch::crds             # keda.sh/v1alpha1: ScaledObject (so), ScaledJob (sj), TriggerAuthentication, ClusterTriggerAuthentication; eventing.keda.sh CloudEventSource
```

---

## ScaledObject

```
topic::keda::scaledobject::spec          # ScaledObject: one scale target, its triggers, replica bounds; the HPA keda-hpa-<name> it creates; one ScaledObject per target
topic::keda::scaledobject::target        # scaleTargetRef: name (same namespace), apiVersion and kind (default apps/v1 Deployment), StatefulSet, a custom resource with a /scale subresource, envSourceContainerName
topic::keda::scaledobject::replicas      # minReplicaCount (default 0), maxReplicaCount (default 100), idleReplicaCount (only 0, below minReplicaCount)
topic::keda::scaledobject::timing        # pollingInterval (default 30s) vs the HPA sync period (15s), cooldownPeriod (default 300s, scaling to zero only), initialCooldownPeriod (default 0)
topic::keda::scaledobject::triggers      # triggers[]: type, metadata, name, authenticationRef, metricType, useCachedMetrics; one HPA metric per trigger, the HPA takes the highest result
topic::keda::scaledobject::metric-type   # metricType: AverageValue (default, target per Pod) vs Value (target for the whole metric) vs Utilization (cpu and memory only)
topic::keda::scaledobject::hpa-config    # advanced.horizontalPodAutoscalerConfig: name, behavior passed to the HPA (scaleUp and scaleDown policies, stabilizationWindowSeconds, tolerance)
topic::keda::scaledobject::hpa-ownership # adopting an existing HPA: scaledobject.keda.sh/transfer-hpa-ownership, validations.keda.sh/hpa-ownership, scaledobject.keda.sh/hpa-excluded-labels
topic::keda::scaledobject::deletion      # deleting a ScaledObject: the HPA is removed, replicas stay where they are unless advanced.restoreToOriginalReplicaCount: true
topic::keda::scaledobject::status        # kubectl get so: Ready, Active, Fallback, Paused, Triggers, Authentications; status.hpaName, originalReplicaCount, lastActiveTime, externalMetricNames
```

---

## Scaling Behavior

```
topic::keda::scaling::activation        # activation thresholds: the activation* parameters (activationLagThreshold, activationThreshold), strictly greater than, default 0; ignored when minReplicaCount ≥ 1
topic::keda::scaling::scale-to-zero     # minReplicaCount: 0, cooldownPeriod after the last active poll, idleReplicaCount; impossible with cpu or memory as the only triggers
topic::keda::scaling::scaling-modifiers # advanced.scalingModifiers: formula over named triggers (expr: ternary, ??, count), target, activationTarget, metricType; one composite metric
topic::keda::scaling::fallback          # fallback: failureThreshold, replicas, behavior static / currentReplicas / currentReplicasIfHigher / currentReplicasIfLower / scalingModifiers; ScaledObject only, not cpu or memory
topic::keda::scaling::pausing           # annotations autoscaling.keda.sh/paused, paused-replicas, paused-scale-in, paused-scale-out, force-activation; unpausing; ScaledObject and ScaledJob
topic::keda::scaling::caching           # useCachedMetrics: answer the HPA from the last poll instead of querying the source again; not for cpu, memory, or cron
```

---

## ScaledJob

```
topic::keda::scaledjob::model             # one Job per event: each Job takes one item, runs to completion, and exits; no HPA, no scale-in of running work
topic::keda::scaledjob::job-target        # jobTargetRef: a batch/v1 JobSpec: template, parallelism, completions, activeDeadlineSeconds, backoffLimit (default 6); job-excluded-labels
topic::keda::scaledjob::replicas          # pollingInterval (default 30s), minReplicaCount, maxReplicaCount (default 100) as the cap on Jobs per poll after the running ones
topic::keda::scaledjob::history           # successfulJobsHistoryLimit and failedJobsHistoryLimit (default 100 each): finished Jobs kept and cleaned up
topic::keda::scaledjob::scaling-strategy  # scalingStrategy.strategy: default (maxScale minus running Jobs), custom (customScalingQueueLengthDeduction, customScalingRunningJobPercentage), accurate, eager
topic::keda::scaledjob::pending-jobs      # what counts as pending: scalingStrategy.pendingPodConditions, accurate subtracting pending Jobs, queues that hide locked messages
topic::keda::scaledjob::multiple-triggers # scalingStrategy.multipleScalersCalculation: max (default), min, avg, sum over the triggers' queue lengths
topic::keda::scaledjob::rollout           # changing a ScaledJob: rollout.strategy default (running Jobs replaced) vs gradual (kept), rollout.propagationPolicy background or foreground; rolloutStrategy deprecated
topic::keda::scaledjob::long-running      # long-running work: a ScaledJob vs a ScaledObject with terminationGracePeriodSeconds and a preStop hook; what scale-in does to a busy Pod
```

---

## Authentication

```
topic::keda::auth::trigger-auth         # TriggerAuthentication: namespaced, referenced by authenticationRef.name, maps a scaler parameter to a source; same namespace only
topic::keda::auth::cluster-trigger-auth # ClusterTriggerAuthentication: authenticationRef.kind, secrets read from KEDA_CLUSTER_OBJECT_NAMESPACE (default keda), the filePath source
topic::keda::auth::parameters           # where a scaler parameter comes from: trigger metadata, *FromEnv (the target container's env, envSourceContainerName), or a TriggerAuthentication
topic::keda::auth::secrets              # secretTargetRef (parameter, name, key), configMapTargetRef, env (parameter, name, containerName)
topic::keda::auth::pod-identity         # podIdentity.provider: none, aws (roleArn, identityOwner keda or workload), aws-eks (deprecated), azure-workload (identityId), gcp; the operator's own identity
topic::keda::auth::vault                # hashiCorpVault: address, authentication token or kubernetes, role, mount, secrets[] (parameter, key, path), the audience of KEDA's token
topic::keda::auth::secret-stores        # azureKeyVault, awsSecretManager, gcpSecretManager: secrets[] mapped to parameters, the store's own credentials or pod identity
topic::keda::auth::bound-sa-token       # boundServiceAccountToken: a short-lived token of a named ServiceAccount; audience enforcement (enforce-audience vs legacy) since v2.21
```

---

## Scalers

```
topic::keda::scalers::catalog             # the built-in scalers by family and those without a leaf here: Azure Service Bus, GCP Pub/Sub, NATS JetStream, ActiveMQ, Pulsar, MongoDB, Elasticsearch, Datadog, Loki, Temporal
topic::keda::scalers::cpu-memory          # cpu and memory: metricType Utilization or AverageValue, value, containerName; need requests and metrics-server; no scale to zero alone; not for ScaledJob
topic::keda::scalers::cron                # cron: timezone, start, end, desiredReplicas; an active window, not a task runner; a replica floor when combined with other triggers
topic::keda::scalers::prometheus          # prometheus: serverAddress, query (one value), threshold, activationThreshold, ignoreNullValues, authModes bearer/basic/tls/custom, OAuth2, managed Prometheus through pod identity
topic::keda::scalers::kafka               # kafka: bootstrapServers, consumerGroup, topic, lagThreshold, activationLagThreshold, offsetResetPolicy, scaleToZeroOnInvalidOffset, excludePersistentLag
topic::keda::scalers::kafka-partitions    # replicas capped at the partition count: allowIdleConsumers, limitToPartitionsWithLag, ensureEvenDistributionOfPartitions, partitionLimitation
topic::keda::scalers::kafka-auth          # sasl plaintext/scram_sha256/scram_sha512/gssapi/oauthbearer, saslTokenProvider aws_msk_iam, tls, TriggerAuthentication keys; the experimental apache-kafka scaler
topic::keda::scalers::aws-sqs             # aws-sqs-queue: queueURL, queueLength (default 5), activationQueueLength, scaleOnInFlight (default true), scaleOnDelayed, awsRegion; ApproximateNumberOfMessages
topic::keda::scalers::aws-cloudwatch      # aws-cloudwatch: namespace, metricName, dimensionName and dimensionValue or expression (Metrics Insights), metricStat, metricStatPeriod, targetMetricValue, minMetricValue
topic::keda::scalers::aws-streams         # aws-kinesis-stream (streamName, shardCount) and aws-dynamodb-streams: the shard count as the measure, one consumer per shard
topic::keda::scalers::redis-lists         # redis: address or host and port, listName, listLength (default 5), activationListLength, databaseIndex, enableTLS; redis-cluster and redis-sentinel variants
topic::keda::scalers::redis-streams       # redis-streams: stream, consumerGroup; pendingEntriesCount (XPENDING) vs streamLength (XLEN) vs lagCount (Redis 7+, the only mode that scales to zero)
topic::keda::scalers::rabbitmq            # rabbitmq: host, queueName, protocol auto/amqp/http, mode QueueLength or MessageRate (http only), value, activationValue, useRegex, excludeUnacknowledged
topic::keda::scalers::sql                 # postgresql (query, targetQueryValue), mysql (query, queryValue), mssql: a query that returns one number; the connection from env or a TriggerAuthentication
topic::keda::scalers::metrics-api         # metrics-api: url, format json/xml/yaml/prometheus, valueLocation (GJSON path), targetValue, authMode apiKey/basic/tls/bearer, aggregateFromKubeServiceEndpoints
topic::keda::scalers::kubernetes-workload # kubernetes-workload: podSelector, value, groupByNode; scale one workload on the Pod count of another
topic::keda::scalers::kubernetes-resource # kubernetes-resource (v2.19+): a number in a ConfigMap or Secret key: resourceKind, resourceName, key, format, valueLocation, targetValue
topic::keda::scalers::github-runner       # github-runner: owner, runnerScope org/ent/repo, repos, labels, targetWorkflowQueueLength; PAT or GitHub App; self-hosted runners as ScaledJobs
topic::keda::scalers::external            # external and external-push: scalerAddress, the ExternalScaler gRPC service (IsActive, StreamIsActive, GetMetricSpec, GetMetrics), writing your own scaler
```

---

## HTTP Add-on

```
topic::keda::http::what-is           # why HTTP needs an add-on: no queue to read, requests arriving at zero replicas must be held; beta, its own Helm chart keda-add-ons-http
topic::keda::http::architecture      # interceptor (reverse proxy that routes and counts pending requests), external scaler (reports to KEDA), operator; traffic must pass through the interceptor Service
topic::keda::http::interceptor-route # InterceptorRoute (http.keda.sh/v1beta1): target service and port, rules (hosts, paths, headers), and your own ScaledObject whose trigger names the route
topic::keda::http::scaling-metric    # scalingMetric: concurrency.targetValue (in-flight requests) vs requestRate (targetValue, window, granularity)
topic::keda::http::cold-start        # scaling from zero: requests held until a Pod is ready, timeouts.readiness, coldStart.fallback service, placeholder response, maxPendingRequests, overflow
topic::keda::http::httpscaledobject  # HTTPScaledObject (http.keda.sh/v1alpha1, deprecated): hosts, pathPrefixes, replicas, scaledownPeriod; migrating to InterceptorRoute with the orphan-scaledobject annotation
```

---

## Installation and Operations

```
topic::keda::ops::install            # Helm chart kedacore/keda in namespace keda, YAML manifests applied --server-side (-core without webhooks), OperatorHub KedaController; the CRDs
topic::keda::ops::upgrade            # upgrading: the migration guide's breaking changes (v2.21 token audiences, v2.20 events.k8s.io RBAC), N-2 Kubernetes support, v1 keda.k8s.io → keda.sh
topic::keda::ops::metrics-server     # one external metrics provider per cluster: the v1beta1.external.metrics.k8s.io APIService, conflict with Prometheus Adapter or Datadog; one active replica
topic::keda::ops::high-availability  # operator: 2 replicas with leader election (KEDA_OPERATOR_LEADER_ELECTION_*); metrics server: one active, --enable-aggregator-routing; resource requests
topic::keda::ops::admission-webhooks # what the webhook rejects: a target already scaled by another ScaledObject or HPA, cpu or memory without requests, cpu or memory only with min 0, duplicate trigger names; failurePolicy Ignore
topic::keda::ops::scope              # limiting what KEDA watches: WATCH_NAMESPACE, WATCH_LABEL_SELECTOR, sharding by label selector, KEDA_RESTRICT_SECRET_ACCESS, RBAC for custom scale targets
topic::keda::ops::security           # service account token audiences (--service-account-token-mode enforce-audience), own TLS certificates (kedaorg-certs, cert rotation), KEDA_HTTP_MIN_TLS_VERSION, the outbound filter
topic::keda::ops::tuning             # KEDA_HTTP_DEFAULT_TIMEOUT, HTTP_PROXY and NO_PROXY, --kube-api-qps and --kube-api-burst, KEDA_SCALEDOBJECT_CTRL_MAX_RECONCILES, KEDA_KUBERNETES_API_TIMEOUT, --zap-log-level
```

---

## Observability

```
topic::keda::observe::prometheus       # /metrics on port 8080 of each component: keda_scaler_metrics_value, keda_scaler_active, keda_scaler_detail_errors_total, keda_scaled_object_errors_total, keda_internal_scale_loop_latency_seconds; Grafana dashboard
topic::keda::observe::opentelemetry    # pushing the same metrics over OTLP: --enable-opentelemetry-metrics, OTEL_EXPORTER_OTLP_ENDPOINT; experimental
topic::keda::observe::events           # Kubernetes events (events.k8s.io since v2.20): ScaledObjectReady, KEDAScalerFailed, KEDAScaleTargetActivated and Deactivated, ScaledObjectFallbackActivated, KEDAJobsCreated
topic::keda::observe::cloudevents      # CloudEventSource (eventing.keda.sh/v1alpha1): destination http or Azure Event Grid, eventSubscription includedEventTypes and excludedEventTypes, keda.scaledobject.failed.v1; experimental
topic::keda::observe::external-metrics # what the HPA sees: kubectl get --raw /apis/external.metrics.k8s.io/v1beta1/namespaces/<ns>/<metric>?labelSelector=scaledobject.keda.sh/name=<so>, status.externalMetricNames, kubectl describe hpa
```

---

## Troubleshooting

```
topic::keda::troubleshoot::not-scaling   # replicas don't move: Active False, activation threshold not exceeded, a paused annotation, a second HPA on the target, maxReplicaCount or the partition cap reached
topic::keda::troubleshoot::not-to-zero   # never scales to zero: minReplicaCount above 0, a cpu or memory trigger, cooldownPeriod not over, a source that never reports 0 (persistent lag, unacked messages)
topic::keda::troubleshoot::scaler-errors # Ready False and KEDAScalerFailed: unreachable source, wrong metadata, failed auth (NoCredentialProviders, a missing secret key); replicas frozen unless fallback is set
topic::keda::troubleshoot::metrics-api   # the HPA shows <unknown>: APIService FailedDiscoveryCheck, Address is not allowed (hostNetwork), Client.Timeout (no_proxy), firewall 443 or 6443 to the metrics server
topic::keda::troubleshoot::operator      # reading KEDA itself: kubectl logs -n keda -c keda-operator, --zap-log-level=debug, webhook timeouts on port 9443, client-side throttling, profiling ports
```

---

## Patterns

```
topic::keda::patterns::choosing-metric  # leading vs lagging signals: queue depth, lag, or request rate vs CPU; a metric that falls as replicas rise; Value vs AverageValue
topic::keda::patterns::sizing           # a target from per-Pod throughput: lagThreshold or queueLength = what one Pod drains within the acceptable delay; maxReplicaCount as a guard for the source
topic::keda::patterns::scale-to-zero    # when zero pays off: cost vs cold-start latency, idle consumers, dependents that expect a running Pod, the HTTP add-on for HTTP traffic
topic::keda::patterns::multi-trigger    # combining triggers: cron as a floor, cpu as a backstop to a queue trigger, scalingModifiers for weighted or conditional scaling
topic::keda::patterns::node-autoscaling # KEDA with Cluster Autoscaler or Karpenter: new Pods Pending until nodes arrive, burst limits in the HPA behavior, overprovisioning
topic::keda::patterns::gitops           # KEDA under Argo CD or Flux: no spec.replicas in Git for a scaled target, ignoreDifferences on replicas, the ScaledObject shipped with the app
```

---

## Bloom's Guidance

### Bloom's — the most common gap for KEDA

KEDA decks stop at `bloom::remember` (the default `cooldownPeriod`, the name of a scaler's threshold field). What goes
wrong at work is the behavior over time: why a `ScaledObject` never reaches zero, why a Kafka consumer stops at twelve
replicas while lag grows, what happens to the replicas when the source is unreachable, why a second autoscaler on the
same Deployment is rejected. That needs `bloom::apply` cards (write the `ScaledObject` and `TriggerAuthentication` for
an SQS queue with pod identity), `bloom::analyze` cards (the HPA shows `<unknown>` for the external metric: trace it
from the APIService to the scaler), and `bloom::evaluate` cards that weigh a `ScaledJob` against a `ScaledObject`, or a
queue trigger against CPU.

| Level               | Example card type                                                                                                            |
|---------------------|------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What is the default `cooldownPeriod` of a ScaledObject, and which scaling does it govern?                                    |
| `bloom::understand` | Why does KEDA scale a Deployment from 0 to 1 itself instead of leaving it to the HPA?                                        |
| `bloom::apply`      | Write a ScaledObject that scales a consumer from 0 to 20 replicas on SQS queue depth, 10 messages per Pod, with pod identity |
| `bloom::analyze`    | A Kafka consumer scaled by KEDA stays at 12 replicas while lag keeps growing. List the causes and how to check each          |
| `bloom::evaluate`   | Each task takes 40 minutes. ScaledObject or ScaledJob? Justify the choice                                                    |
