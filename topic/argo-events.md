# Argo Events Tag Taxonomy

Tag taxonomy for Argo Events, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::argo-events` — all Argo Events knowledge lives under this single root.
Search with `tag:topic::argo-events*` to find every card in the ecosystem.

**Scope:** Argo Events, the event-driven automation framework for Kubernetes: its components and the path of an event,
`EventSource`, `EventBus`, and `Sensor` resources, dependencies, filters and transformations, triggers and their
parameters, service accounts, high availability, and troubleshooting.

**Version:** Argo Events v1.9 (checked 2026-12-12 against the v1.9.13 documentation at
[argoproj.github.io/argo-events](https://argoproj.github.io/argo-events/)). NATS Streaming (STAN) is deprecated as an
EventBus, though many examples still use it.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
No area needs a fourth level yet.

**Related files:**

- `argo-workflows.md` — `topic::argo-workflows::*` owns the workflow a trigger submits, and the Argo Server's own event
  endpoint (`WorkflowEventBinding`); this file keeps the trigger (`trigger::argo-workflow`)
- `kafka.md` — `topic::kafka::*` owns Kafka itself; this file keeps Kafka as an event source, a trigger, and an EventBus

---

## Table of Contents

- [Fundamentals and Architecture](#fundamentals-and-architecture)
- [Event Sources](#event-sources)
- [EventBus](#eventbus)
- [Sensors and Dependencies](#sensors-and-dependencies)
- [Filters and Transformations](#filters-and-transformations)
- [Triggers](#triggers)
- [Security and Operations](#security-and-operations)
- [Bloom's Guidance](#blooms-guidance)

---

## Fundamentals and Architecture

```
topic::argo-events::arch::what-is            # event-driven automation for Kubernetes: 20+ event sources start workflows, Kubernetes objects, HTTP calls, and more
topic::argo-events::arch::components         # four components: EventSource, EventBus, Sensor, Trigger; which are CRDs (a trigger is part of a Sensor)
topic::argo-events::arch::event-flow         # path of an event: external system → EventSource → EventBus → Sensor (dependencies, filters) → trigger
topic::argo-events::arch::controller         # controller-manager: creates a Deployment per EventSource and Sensor and a StatefulSet for the bus; one controller since v1.7
topic::argo-events::arch::cloudevents        # CloudEvents format: context (id, source, type, subject, time) and data; what each component adds
topic::argo-events::arch::decoupling         # why a bus: sources and sensors don't know each other; many sensors can use one event
topic::argo-events::arch::vs-workflow-events # Argo Events vs the event endpoint of Argo Workflows: many sources and triggers vs one webhook that submits a template
topic::argo-events::arch::use-cases          # use cases: a Git push starts CI, a new file in a bucket starts a pipeline, a schedule, a message from a queue
```

---

## Event Sources

```
topic::argo-events::source::spec            # EventSource spec: one map per type (webhook, kafka, …); each key under it is one event
topic::argo-events::source::naming          # eventSourceName (the resource's name) vs eventName (the map key); both must match the Sensor's dependency
topic::argo-events::source::multiple-events # several events in one EventSource, of the same type or of mixed types
topic::argo-events::source::webhook         # webhook: an HTTP server with port, endpoint, method; data.body and data.header
topic::argo-events::source::webhook-auth    # authSecret: a Bearer token that protects a webhook endpoint
topic::argo-events::source::service         # spec.service: a ClusterIP Service for testing; use your own Service or Ingress for outside traffic
topic::argo-events::source::calendar        # calendar: a cron schedule or an interval; persistence.catchup replays missed events from a ConfigMap
topic::argo-events::source::resource        # resource: ADD, UPDATE, DELETE of Kubernetes objects; needs a service account with list and watch
topic::argo-events::source::object-storage  # minio: S3-compatible bucket notifications (object created, removed); prefix and suffix filter
topic::argo-events::source::git-hosting     # github, gitlab, bitbucket: repository webhooks; the source can register the hook with an API token
topic::argo-events::source::messaging       # message sources: kafka, nats, amqp, mqtt, pulsar, redis; aws-sns, aws-sqs, gcp pubsub, azure
topic::argo-events::source::generic         # generic: your own source behind a gRPC contract (StartEventSource)
topic::argo-events::source::filter          # filter.expression in the EventSource: drop events before they reach the bus
topic::argo-events::source::ha              # replicas > 1: active-active (webhook, github, sqs) vs active-passive with leader election (kafka, calendar, resource)
```

---

## EventBus

```
topic::argo-events::bus::role         # EventBus: the transport between EventSources and Sensors; one is needed in each namespace
topic::argo-events::bus::default-name # the name default: used when eventBusName is not set in the EventSource and the Sensor
topic::argo-events::bus::jetstream    # jetstream: NATS JetStream as a StatefulSet (3 replicas); version, persistence, streamConfig
topic::argo-events::bus::kafka        # kafka: needs an existing Kafka cluster; sensors scale out; extra topics per sensor
topic::argo-events::bus::stan         # nats (NATS Streaming, STAN): deprecated; native and exotic; seen in older examples
topic::argo-events::bus::choosing     # JetStream vs Kafka: quick start and little to run vs high volume and horizontal scaling of sensors
topic::argo-events::bus::durability   # keeping events: persistent volumes, 3 or more replicas, message age limits; what a bus without them loses
```

---

## Sensors and Dependencies

```
topic::argo-events::sensor::spec              # Sensor spec: dependencies (inputs), triggers (outputs), template (service account, Pod settings)
topic::argo-events::sensor::dependency        # dependency: name, eventSourceName, eventName; the event the sensor waits for
topic::argo-events::sensor::conditions        # trigger conditions: a boolean expression on dependency names, "(dep01 || dep02) && dep03"
topic::argo-events::sensor::default-condition # without conditions every dependency must arrive (&&); the latest event of each is used, earlier ones are dropped
topic::argo-events::sensor::conditions-reset  # conditionsReset.byTime: clear half-met conditions on a cron schedule
topic::argo-events::sensor::replicas          # sensor replicas: active-passive with leader election; a Kafka bus lets them scale out
```

---

## Filters and Transformations

```
topic::argo-events::filter::types     # filter types: expr, data, script, context, time; a false filter means no trigger
topic::argo-events::filter::logic     # filtersLogicalOperator: and (default) or or between filter types; an error in a filter counts as false
topic::argo-events::filter::data      # data filter: path, type, comparator, value on the event's data; a string value is a regular expression
topic::argo-events::filter::expr      # expr filter: an expression over named fields taken from paths
topic::argo-events::filter::script    # script filter: a Lua script that returns true or false
topic::argo-events::filter::context   # context filter: type, source, subject of the CloudEvents context; seldom useful, as the source sets them
topic::argo-events::filter::time      # time filter: start, stop, timezone (UTC by default); only events inside the window pass
topic::argo-events::filter::transform # transform: a jq command or a Lua script that changes the event's data before the filters run
```

---

## Triggers

```
topic::argo-events::trigger::concept             # trigger: what the sensor runs when its conditions are met; a template per trigger, several per sensor
topic::argo-events::trigger::argo-workflow       # argoWorkflow trigger: operation submit (default), submit-from, resubmit, retry, resume, suspend, stop, terminate
topic::argo-events::trigger::workflow-template   # start an existing WorkflowTemplate: submit a Workflow that has only a workflowTemplateRef
topic::argo-events::trigger::k8s                 # k8s trigger: create (default), update, patch, delete on any Kubernetes object; source.resource
topic::argo-events::trigger::http                # http trigger: url, method, payload; serverless functions and REST APIs
topic::argo-events::trigger::messaging           # message triggers: kafka, nats, pulsar, Azure Event Hubs; publish an event onward
topic::argo-events::trigger::other               # other triggers: AWS Lambda, Slack, OpenWhisk, and log for debugging
topic::argo-events::trigger::custom              # custom trigger: a gRPC server with FetchResource, Execute, ApplyPolicy
topic::argo-events::trigger::parameters          # parameters: src (dependencyName, dataKey or contextKey) to dest, a path in the resource; the event's values in a manifest
topic::argo-events::trigger::parameter-details   # parameter details: value as default, dataTemplate, useRawData, operation overwrite, append, prepend
topic::argo-events::trigger::template-parameters # trigger template parameters (change the trigger itself) vs resource parameters (change the object it creates)
topic::argo-events::trigger::policy              # policy: how success is judged, by resource labels (k8s.labels with backoff) or by response status codes
topic::argo-events::trigger::retry               # retryStrategy (no retry by default), rateLimit; dlqTrigger runs when the retries are used up, with atLeastOnce only
topic::argo-events::trigger::delivery            # delivery: at most once by default; atLeastOnce: true, so the triggered work must be idempotent
```

---

## Security and Operations

```
topic::argo-events::ops::install            # install: install.yaml (cluster-wide) vs namespace-install.yaml; --namespaced, --managed-namespace; then create an EventBus
topic::argo-events::ops::sensor-rbac        # sensor service account (spec.template.serviceAccountName): needed for k8s and argoWorkflow triggers; create on workflows
topic::argo-events::ops::service-accounts   # three accounts: EventSource (only resource), Sensor (creates objects), and the triggered Workflow's own
topic::argo-events::ops::validating-webhook # validating webhook and argo-events lint: find spec errors before or at apply
topic::argo-events::ops::metrics            # Prometheus metrics of the EventSource, Sensor, and EventBus Pods; events sent, actions triggered
topic::argo-events::ops::troubleshoot       # no trigger: is there an EventBus, do the names match, does a filter reject it, has the sensor the RBAC? Pod logs, log trigger
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Argo Events

Argo Events decks collect `bloom::remember` lists (event source types, trigger types, the four components) that say
little about making an event arrive. The practical knowledge is how the names and paths connect: which `eventName` a
dependency must use, which `dataKey` reaches a field of the webhook's body, which service account creates the object.
Write `bloom::apply` cards for that wiring (map `body.message` to the first workflow parameter) and `bloom::analyze`
cards for the silent failures (the webhook returns 200 and no workflow appears). The default of `&&` between
dependencies also deserves cards of its own.

| Level               | Example card type                                                                                             |
|---------------------|---------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which Argo Events resource carries events from an EventSource to a Sensor?                                    |
| `bloom::understand` | Why can one `EventSource` feed several Sensors without knowing about them?                                    |
| `bloom::apply`      | Write the trigger parameter that copies `message` from a webhook's body into the first workflow argument.     |
| `bloom::analyze`    | A webhook returns 200, but no Workflow is created. List the causes in the order you would check them.         |
| `bloom::evaluate`   | Nightly jobs need a schedule only. Argo Events with a calendar source, or a CronWorkflow? Justify the choice. |
