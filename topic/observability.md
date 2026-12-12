# Observability Tag Taxonomy

Tag taxonomy for observability with Prometheus, Grafana, and OpenTelemetry, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::obs` — all observability knowledge lives under this single root.
Search with `tag:topic::obs*` to find every card in the ecosystem.

**Scope:** Observability with the Prometheus, Grafana, and OpenTelemetry stacks. Cross-tool concepts (signals,
observability vs monitoring, cardinality, sampling, exemplars) live once under `obs::concepts`. `obs::prometheus`
covers the data model, PromQL, scraping, rules, Alertmanager, storage, federation and remote storage, exporters,
and the Prometheus Operator; `obs::grafana` covers dashboards, panels, variables, data sources, Loki and LogQL,
Tempo and TraceQL, unified alerting, provisioning as code, and deploying the LGTM stack; `obs::otel` covers the
specification and API/SDK split, traces, metrics, logs, baggage and context propagation, SDK configuration,
instrumentation, the Collector, export to backends, and the OTel Operator.

**Version:** Prometheus 3.17, Alertmanager 0.35, OpenTelemetry specification 1.63, semantic conventions 1.45, and
Collector 0.167, checked against prometheus.io, opentelemetry.io, and the projects' GitHub repositories on 2026-12-12.
The Grafana, Loki, and Tempo sections were not rechecked.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Each tool adds one level (`obs::<tool>::<area>::<leaf>`). Prometheus metric types, scrape relabeling, PromQL,
rules, LogQL, OTel spec, traces, metric instruments, SDK env vars, instrumentation, and the Collector each keep a
further level (`obs::<tool>::<area>::<sub>::<leaf>`).

**Related files:**

- `kubernetes.md` — `topic::k8s::observability::*` keeps the Kubernetes-side overview (kubectl logs and events,
  metrics-server and the Resource Metrics API, that tracing wires in via OTel) and `k8s::cncf::observability` the
  landscape view; this file owns the Prometheus Operator, ServiceMonitor scraping, the OTel Operator, and
  auto-instrumentation
- `istio.md` — `topic::istio::observability::*` owns mesh telemetry (scraping istiod and Envoy, the Istio dashboards);
  this file keeps Prometheus scraping and Grafana themselves
- `argocd.md` — `topic::argocd::observe::*` owns Argo CD's own metrics and dashboards; this file keeps Grafana itself
- `argo-rollouts.md` — `topic::argo-rollouts::analysis::*` owns metric checks in an `AnalysisTemplate`; this file keeps
  Prometheus and the PromQL in them
- `kafka.md` — `topic::kafka::ops::prometheus` owns Kafka's metrics, kafka-exporter, and Kafka dashboards; this file
  keeps the generic jmx_exporter
- `spring.md` — `topic::spring::boot::actuator` and `topic::spring::cloud::sleuth-micrometer` own Actuator metrics and
  Micrometer Tracing in Spring; this file keeps the Micrometer Prometheus registry and the OTel Java agent
- `fastapi.md` — `topic::fastapi::obs::otel` owns FastAPI/ASGI instrumentation; this file keeps the OTel SDK and the
  instrumentation model
- `langchain.md` — `topic::langchain::langsmith::integration::*` owns LangSmith's OTLP ingest and export and its GenAI
  semantic-convention mapping; this file keeps OTLP and semantic conventions in general

---

## Table of Contents

- [Observability Concepts](#observability-concepts)
- [Prometheus Core, Data Model, and Metric Types](#prometheus-core-data-model-and-metric-types)
- [Prometheus Instrumentation and Scraping](#prometheus-instrumentation-and-scraping)
- [PromQL](#promql)
- [Prometheus Rules and Alertmanager](#prometheus-rules-and-alertmanager)
- [Prometheus Storage, Federation, and Remote Storage](#prometheus-storage-federation-and-remote-storage)
- [Prometheus Exporters, Operator, and Operations](#prometheus-exporters-operator-and-operations)
- [Grafana Core and Dashboards](#grafana-core-and-dashboards)
- [Grafana Panels and Variables](#grafana-panels-and-variables)
- [Grafana Data Sources and PromQL](#grafana-data-sources-and-promql)
- [Loki and LogQL](#loki-and-logql)
- [Tempo and TraceQL](#tempo-and-traceql)
- [Grafana Alerting, as Code, and Deployment](#grafana-alerting-as-code-and-deployment)
- [OpenTelemetry Specification and API Model](#opentelemetry-specification-and-api-model)
- [OpenTelemetry Traces](#opentelemetry-traces)
- [OpenTelemetry Metrics and Logs](#opentelemetry-metrics-and-logs)
- [OpenTelemetry Baggage and Context Propagation](#opentelemetry-baggage-and-context-propagation)
- [OpenTelemetry SDK and Instrumentation](#opentelemetry-sdk-and-instrumentation)
- [OpenTelemetry Collector](#opentelemetry-collector)
- [OpenTelemetry Debugging](#opentelemetry-debugging)
- [OpenTelemetry Export and Kubernetes](#opentelemetry-export-and-kubernetes)
- [Bloom's Guidance](#blooms-guidance)

---

## Observability Concepts

Cross-tool ideas; each tool's own mechanics live in its subtree.

```
topic::obs::concepts::three-pillars       # three pillars: traces, metrics, logs — and why pillars is a simplification
topic::obs::concepts::signals             # telemetry signals: traces, metrics, logs, baggage; profiles (alpha)
topic::obs::concepts::instrumentation     # adding telemetry to code: manual, library, automatic; white-box vs black-box monitoring
topic::obs::concepts::o11y-vs-monitoring  # observability vs monitoring: known unknowns vs unknown unknowns
topic::obs::concepts::logs-events         # logs vs events, structured vs unstructured logs, when a log answers what a metric can't
topic::obs::concepts::slo                 # SLI, SLO, SLA and how they nest; error budget, burn rate, choosing a good SLI
topic::obs::concepts::methods             # RED (rate, errors, duration), USE (utilization, saturation, errors), the four golden signals; which fits what
topic::obs::concepts::alerting            # when, what, why to alert: symptoms over causes, actionable pages, severity, alert fatigue, metamonitoring
topic::obs::concepts::analysis            # from telemetry to outcome: metrics detect, traces locate, logs explain; correlation, root cause, MTTD and MTTR
topic::obs::concepts::distributed-tracing # request flow across services, latency attribution, service dependencies
topic::obs::concepts::cardinality         # label cardinality explosion, high-cardinality anti-patterns, tracing vs metrics tradeoff
topic::obs::concepts::sampling            # why sampling: volume, cost; head-based (SDK, at the root span) vs tail-based (Collector) overview
topic::obs::concepts::exemplars           # exemplars: a metric data point carries a trace/span ID; Grafana shows them as dots linking a spike to the Tempo trace
```

---

## Prometheus Core, Data Model, and Metric Types

```
topic::obs::prometheus::concepts::architecture      # pull model, scrape intervals, Prometheus server components
topic::obs::prometheus::concepts::pull-vs-push      # pull model rationale, Pushgateway as escape hatch, tradeoffs
topic::obs::prometheus::concepts::time-series       # time series identity: metric name + label set, sample = (timestamp, float64)
topic::obs::prometheus::concepts::scrape-cycle      # scrape_interval vs evaluation_interval, jitter, timeouts
topic::obs::prometheus::concepts::limitations       # not for 100% accuracy (per-request billing), logs, or traces; single-node local storage, no clustering, cardinality
topic::obs::prometheus::concepts::agent-mode        # --agent: scrape, WAL, remote_write only; no local queries, rules, or alerting
topic::obs::prometheus::model::metric-name          # __name__ label, naming conventions: namespace_subsystem_name_unit
topic::obs::prometheus::model::labels               # key=value pairs, immutable identity, internal labels (__*)
topic::obs::prometheus::model::label-best-practice  # label naming: low cardinality, no PII, no IDs as label values
topic::obs::prometheus::model::samples              # float64 value + millisecond timestamp, staleness markers
topic::obs::prometheus::model::stale-markers        # stale NaN sentinel, how Prometheus handles target disappearance
topic::obs::prometheus::types::counter              # monotonically increasing, resets on restart, rate() over counter
topic::obs::prometheus::types::gauge                # arbitrary up/down value, memory usage, current connections
topic::obs::prometheus::types::histogram            # bucketed observations, _bucket/_sum/_count, configuring buckets
topic::obs::prometheus::types::histogram::native    # native histograms (Prometheus 2.40+), exponential buckets, sparse
topic::obs::prometheus::types::summary              # client-side quantiles, _sum/_count, no server-side aggregation
topic::obs::prometheus::types::summary-vs-histogram # when to use each: aggregation ability, accuracy, cost tradeoff
```

---

## Prometheus Instrumentation and Scraping

```
topic::obs::prometheus::instrumentation::client-libs     # official clients: Go, Java (Micrometer/simpleclient), Python, Ruby
topic::obs::prometheus::instrumentation::java            # Micrometer + Prometheus registry, @Timed, MeterRegistry
topic::obs::prometheus::instrumentation::naming          # snake_case, base units (seconds not milliseconds), _total suffix
topic::obs::prometheus::instrumentation::default-metrics # process_, go_, jvm_ default metrics from client libraries
topic::obs::prometheus::instrumentation::what-to-measure # online-serving, offline-processing, batch jobs: which metrics each needs; timestamps, not time since; init missing series
topic::obs::prometheus::instrumentation::info-metrics    # _info metrics with value 1 (build_info, target_info), joined by group_left or info()
topic::obs::prometheus::instrumentation::pushgateway     # Pushgateway: batch jobs, push vs pull, grouping key, no TTL (stale groups stay until deleted)
topic::obs::prometheus::scrape::config                   # scrape_configs, job_name, static_configs, targets
topic::obs::prometheus::scrape::target-labels            # job and instance labels, honor_labels and the exported_ prefix, honor_timestamps
topic::obs::prometheus::scrape::health-metrics           # up, scrape_duration_seconds, scrape_samples_scraped, scrape_series_added; up == 0 alerts
topic::obs::prometheus::scrape::limits                   # sample_limit, label_limit, body_size_limit: a scrape over the limit fails as a whole
topic::obs::prometheus::scrape::relabeling               # relabel_configs: source_labels, regex, replacement, action types
topic::obs::prometheus::scrape::relabeling::actions      # keep, drop, replace, labelmap, labeldrop, labelkeep, hashmod
topic::obs::prometheus::scrape::metric-relabeling        # metric_relabel_configs: applied after scrape, drop expensive series
topic::obs::prometheus::scrape::tls                      # tls_config, ca_file, cert_file, insecure_skip_verify
topic::obs::prometheus::scrape::auth                     # basic_auth, bearer_token, authorization block
topic::obs::prometheus::sd::static                       # static_configs, simple target list
topic::obs::prometheus::sd::concepts                     # why service discovery in a pull model, __meta_* labels, __address__, turning them into target labels by relabeling
topic::obs::prometheus::sd::file                         # file_sd_configs, JSON/YAML files, refresh_interval
topic::obs::prometheus::sd::http                         # http_sd_configs: JSON target groups from an HTTP endpoint, refresh_interval, vs file SD
topic::obs::prometheus::sd::dns                          # dns_sd_configs: A, AAAA, SRV, MX, NS records, port for A records
topic::obs::prometheus::sd::kubernetes                   # kubernetes_sd_configs: role node/pod/service/endpointslice/ingress (endpoints is superseded)
topic::obs::prometheus::sd::consul                       # consul_sd_configs, service filtering, tags
topic::obs::prometheus::sd::ec2                          # ec2_sd_configs, tag-based filtering, IAM requirements
```

---

## PromQL

```
topic::obs::prometheus::promql::basics                      # instant vector, range vector, scalar, string — four expression types
topic::obs::prometheus::promql::selectors                   # metric name selector, label matchers: =, !=, =~, !~
topic::obs::prometheus::promql::range-vectors               # [5m] range vector, staleness window, lookback delta
topic::obs::prometheus::promql::offset                      # offset modifier, @ modifier for fixed timestamps
topic::obs::prometheus::promql::aggregation                 # sum, avg, min, max, count, stddev — by/without clause
topic::obs::prometheus::promql::aggregation::advanced       # topk, bottomk, count_values, quantile, group
topic::obs::prometheus::promql::functions::rate             # rate() vs irate(): smoothing, sensitivity, counter resets
topic::obs::prometheus::promql::functions::increase         # increase() — total increase over range, extrapolation caveat
topic::obs::prometheus::promql::functions::resets           # resets(), changes(): counter restarts, flapping gauges
topic::obs::prometheus::promql::functions::delta            # delta(), idelta() for gauges, deriv() for linear regression
topic::obs::prometheus::promql::functions::predict          # predict_linear(), capacity planning queries
topic::obs::prometheus::promql::functions::over-time        # avg_, min_, max_, sum_, count_, quantile_, last_, present_over_time(): per series over a range, vs sum/avg by
topic::obs::prometheus::promql::functions::histogram        # histogram_quantile(φ, le buckets), accuracy, bucket selection
topic::obs::prometheus::promql::functions::native-histogram # histogram_quantile() without le, histogram_count(), _sum(), _avg(), _fraction()
topic::obs::prometheus::promql::functions::label            # label_replace(), label_join() — manipulating labels in queries
topic::obs::prometheus::promql::functions::math             # abs(), ceil(), floor(), round(), clamp(), scalar(), vector(), sort(), sort_desc()
topic::obs::prometheus::promql::functions::time             # time(), timestamp(), minute(), hour(), day_of_week()
topic::obs::prometheus::promql::functions::absent           # absent(), absent_over_time() — alerting on missing series
topic::obs::prometheus::promql::operators                   # arithmetic, comparison, logical (and/or/unless), vector matching
topic::obs::prometheus::promql::matching                    # on(), ignoring(), group_left(), group_right() — many-to-one joins
topic::obs::prometheus::promql::subquery                    # subquery syntax [range:resolution], use cases and cost
topic::obs::prometheus::promql::pitfalls                    # counter resets, extrapolation errors, high-cardinality joins
```

---

## Prometheus Rules and Alertmanager

```
topic::obs::prometheus::rules::recording                # recording rules: precomputing expensive queries, naming convention, faster Grafana panels
topic::obs::prometheus::rules::recording::naming        # level:metric:operations naming convention for recording rules
topic::obs::prometheus::rules::alerting                 # alerting rules: expr, for, labels, annotations
topic::obs::prometheus::rules::alerting::for            # inactive, pending, firing states, for duration, keep_firing_for, flap prevention, the ALERTS series
topic::obs::prometheus::rules::groups                   # rule groups, interval override, group evaluation ordering
topic::obs::prometheus::rules::templating               # Go templating in annotations: $labels, $value, humanize functions
topic::obs::prometheus::rules::testing                  # promtool check rules, promtool test rules: input_series, alert_rule_test, promql_expr_test
topic::obs::prometheus::alertmanager::concepts          # Alertmanager role: routing, grouping, inhibition, silencing, dedup
topic::obs::prometheus::alertmanager::prometheus-config # alerting: block in prometheus.yml, alertmanagers, alert_relabel_configs; rules live in Prometheus, routing here
topic::obs::prometheus::alertmanager::routing           # route tree, matchers, receiver, continue flag
topic::obs::prometheus::alertmanager::grouping          # group_by, group_wait, group_interval, repeat_interval
topic::obs::prometheus::alertmanager::receivers         # receiver types: email, Slack, PagerDuty, webhook, OpsGenie
topic::obs::prometheus::alertmanager::inhibition        # inhibit_rules: source match suppresses target match
topic::obs::prometheus::alertmanager::silences          # silence matchers, time-bounded, API-managed
topic::obs::prometheus::alertmanager::time-intervals    # time_intervals, mute_time_intervals, active_time_intervals on a route, vs silences
topic::obs::prometheus::alertmanager::templates         # notification templates: templates files, .Alerts, .CommonLabels, .GroupLabels, vs annotation templating in rules
topic::obs::prometheus::alertmanager::amtool            # amtool: alert query, silence add/expire, config routes test, check-config
topic::obs::prometheus::alertmanager::ha                # HA cluster: mesh gossip, --cluster.peer, dedup via Alertmanager mesh
```

---

## Prometheus Storage, Federation, and Remote Storage

```
topic::obs::prometheus::storage::tsdb           # TSDB: head block (in-memory), persisted blocks on disk
topic::obs::prometheus::storage::blocks         # 2h block files, compaction, tombstones, retention
topic::obs::prometheus::storage::wal            # WAL (Write-Ahead Log), recovery on crash, WAL corruption
topic::obs::prometheus::storage::retention      # --storage.tsdb.retention.time, --storage.tsdb.retention.size
topic::obs::prometheus::storage::compaction     # block compaction, chunk alignment, series churn impact
topic::obs::prometheus::storage::sizing         # bytes/sample estimate (~1-2 bytes), capacity planning formula
topic::obs::prometheus::federation::basics      # /federate endpoint, match[] parameter, hierarchical federation
topic::obs::prometheus::federation::cross-shard # fan-out federation pattern, global Prometheus reading shards
topic::obs::prometheus::remote::write           # remote_write config, queue parameters, WAL-backed reliability
topic::obs::prometheus::remote::read            # remote_read config, local fallback, URL, required_matchers
topic::obs::prometheus::remote::thanos          # Thanos sidecar, Store Gateway, Querier, Compactor, Ruler
topic::obs::prometheus::remote::cortex-mimir    # Cortex/Grafana Mimir: multi-tenant, long-term, horizontally scalable, Prometheus-compatible
```

---

## Prometheus Exporters, Operator, and Operations

```
topic::obs::prometheus::exporters::node           # node_exporter: CPU, memory, disk, network — key metrics
topic::obs::prometheus::exporters::blackbox       # blackbox_exporter: HTTP/TCP/ICMP probing, probe_success
topic::obs::prometheus::exporters::jmx            # jmx_exporter: JVM metrics, config YAML, agent vs standalone
topic::obs::prometheus::exporters::postgres       # postgres_exporter, pg_stat_* metrics, query config
topic::obs::prometheus::exporters::redis          # redis_exporter, keyspace metrics, connected_clients
topic::obs::prometheus::exporters::custom         # writing a custom exporter: /metrics HTTP endpoint, text format
topic::obs::prometheus::exporters::concepts       # exporter vs direct instrumentation, one exporter beside each instance, the multi-target pattern (__param_target)
topic::obs::prometheus::exporters::kubernetes     # kube-state-metrics (object state) vs cAdvisor/kubelet (container usage) vs node_exporter
topic::obs::prometheus::exporters::text-format    # Prometheus text exposition format: # HELP, # TYPE, label encoding
topic::obs::prometheus::exporters::openmetrics    # OpenMetrics: # EOF, # UNIT, exemplars, _total required; protobuf format, scrape_protocols, Content-Type negotiation
topic::obs::prometheus::operator::crds            # CRDs: Prometheus, Alertmanager, ServiceMonitor, PodMonitor, PrometheusRule
topic::obs::prometheus::operator::service-monitor # ServiceMonitor: selector, namespaceSelector, endpoints spec
topic::obs::prometheus::operator::pod-monitor     # PodMonitor: direct pod scraping without Service
topic::obs::prometheus::operator::prometheus-rule # PrometheusRule CRD for recording and alerting rules
topic::obs::prometheus::operator::rbac            # RBAC for Prometheus scraping k8s SD, ClusterRole requirements
topic::obs::prometheus::ops::web-config           # web.yml: TLS, basic auth for /metrics endpoints (Prometheus 2.24+)
topic::obs::prometheus::ops::api                  # HTTP API: /api/v1/query, /query_range, /series, /labels, /targets
topic::obs::prometheus::ops::tsdb-admin           # TSDB Admin API: delete_series, clean_tombstones, snapshot
topic::obs::prometheus::ops::lifecycle            # /-/reload, /-/quit HTTP endpoints, SIGHUP reload
topic::obs::prometheus::ops::flags                # key startup flags: --config.file, --storage.tsdb.path, --web.listen-address
topic::obs::prometheus::ops::config-file          # prometheus.yml top level: global, external_labels, rule_files, scrape_configs, alerting, remote_write
topic::obs::prometheus::ops::promtool             # promtool: check config, check metrics, query instant/range, tsdb analyze, create-blocks-from
topic::obs::prometheus::ops::web-ui               # web UI: expression browser (table vs graph), targets, service discovery, rules, alerts pages; console templates
topic::obs::prometheus::ops::otlp-receiver        # --web.enable-otlp-receiver, /api/v1/otlp/v1/metrics, translation_strategy, promoted resource attributes
```

---

## Grafana Core and Dashboards

```
topic::obs::grafana::core::overview           # Grafana: open-source observability platform, connects to many data sources
topic::obs::grafana::core::lgtm               # LGTM stack: Loki (logs) + Grafana (UI) + Tempo (traces) + Mimir (metrics)
topic::obs::grafana::core::data-sources       # data sources: Prometheus, Loki, Tempo, Elasticsearch, Jaeger, InfluxDB, PostgreSQL
topic::obs::grafana::core::explore            # Explore mode: ad-hoc query and correlation without a dashboard
topic::obs::grafana::core::correlations       # correlations: link from metric to logs, logs to traces — Grafana 9+
topic::obs::grafana::core::organisations      # organizations: multi-tenancy in Grafana, separate dashboards and data sources
topic::obs::grafana::core::rbac               # RBAC: roles (Admin/Editor/Viewer), fine-grained with Grafana Enterprise
topic::obs::grafana::dashboard::structure     # dashboard structure: rows, panels, variables, time range, refresh interval
topic::obs::grafana::dashboard::json-model    # JSON model: every dashboard is JSON — version-controlled, diffable
topic::obs::grafana::dashboard::import-export # import/export: Grafana.com community dashboards, JSON file, dashboard ID
topic::obs::grafana::dashboard::folders       # folders: organize dashboards, assign permissions per folder
topic::obs::grafana::dashboard::time-range    # time range: relative (last 1h) vs absolute, time zone, global vs per-panel
topic::obs::grafana::dashboard::annotations   # annotations: mark events (deployments, incidents) on time axis
topic::obs::grafana::dashboard::links         # dashboard links and panel links: navigate between dashboards, open URLs
topic::obs::grafana::dashboard::design        # good dashboard design: one question per dashboard, top-level summary + drill-down
```

---

## Grafana Panels and Variables

```
topic::obs::grafana::panels::time-series     # time series panel: primary panel for metrics over time, multiple queries
topic::obs::grafana::panels::stat            # stat panel: single value with color threshold — current value, rate
topic::obs::grafana::panels::gauge           # gauge panel: arc or bar, min/max range, thresholds
topic::obs::grafana::panels::bar-chart       # bar chart: categorical data, compare across dimensions
topic::obs::grafana::panels::table           # table panel: multi-column, transform results, links from cells
topic::obs::grafana::panels::logs            # logs panel: Loki log stream, colored by level, filter
topic::obs::grafana::panels::node-graph      # node graph panel: service topology, Tempo service map
topic::obs::grafana::panels::geomap          # geomap panel: geographic data, point or region layer
topic::obs::grafana::panels::thresholds      # thresholds: color panels by value (green/yellow/red), absolute or percentage
topic::obs::grafana::panels::overrides       # field overrides: per-series config (color, unit, alias) without separate panel
topic::obs::grafana::panels::transformations # transformations: join queries, filter, rename, calculate new fields — no PromQL needed
topic::obs::grafana::variables::types        # variable types: query, custom, constant, datasource, interval, textbox, adhoc
topic::obs::grafana::variables::query        # query variable: execute PromQL/LogQL to populate list (e.g. all environments)
topic::obs::grafana::variables::chained      # chained variables: second variable filters based on first (region → cluster → namespace)
topic::obs::grafana::variables::multi-value  # multi-value: select multiple values, joins as regex for PromQL label matcher
topic::obs::grafana::variables::all-option   # All option: select all values, uses $__all or regex wildcard
topic::obs::grafana::variables::use-in-query # using variables: ${var} or [[var]] in query, label_values(), datasource var
topic::obs::grafana::variables::interval     # interval variable: $__interval, $__rate_interval — auto-adjust to time range
```

---

## Grafana Data Sources and PromQL

```
topic::obs::grafana::datasource::prometheus  # Prometheus datasource: scrape interval, query options, exemplars, Thanos/Mimir
topic::obs::grafana::datasource::loki        # Loki datasource: HTTP URL, derived fields for trace ID extraction
topic::obs::grafana::datasource::tempo       # Tempo datasource: query type (TraceQL/search/upload), service graph
topic::obs::grafana::datasource::mixed       # mixed datasource: combine multiple data sources in one panel
topic::obs::grafana::datasource::expressions # server-side expressions: math, reduce, resample across datasource results
topic::obs::grafana::promql::rate-interval   # $__rate_interval: use in rate() for correct interval with scrape alignment
topic::obs::grafana::promql::legend-format   # legend format: {{label_name}} to customize series legend
```

---

## Loki and LogQL

```
topic::obs::grafana::loki::architecture    # Loki architecture: index-free, chunks in object store (S3/GCS), no full-text index
topic::obs::grafana::loki::labels          # Loki labels: low cardinality, identify log streams — don't put dynamic values in labels
topic::obs::grafana::loki::log-pipeline    # Loki log pipeline: log → Promtail/OTel collector → Loki → Grafana
topic::obs::grafana::loki::promtail        # Promtail: log scraper agent, tails files, forwards to Loki with labels
topic::obs::grafana::loki::logql::stream   # LogQL stream selector: {app="myapp", env="prod"}
topic::obs::grafana::loki::logql::filter   # LogQL filter: |= "error", != "debug", |~ "regex"
topic::obs::grafana::loki::logql::parser   # LogQL parsers: | json, | logfmt, | pattern, | regexp
topic::obs::grafana::loki::logql::metric   # LogQL metric queries: rate(), count_over_time(), sum by() — create metrics from logs
topic::obs::grafana::loki::logql::pipeline # LogQL pipeline: stream | filter | parser | label_filter | line_format | label_format
topic::obs::grafana::loki::retention       # Loki retention: by stream labels, configure per-tenant or global
topic::obs::grafana::loki::cardinality     # cardinality: high-cardinality labels (trace ID, user ID) kill Loki — keep label count low
```

---

## Tempo and TraceQL

```
topic::obs::grafana::tempo::architecture  # Tempo architecture: object storage backend (S3), ingest via OTLP/Jaeger/Zipkin, Grafana datasource
topic::obs::grafana::tempo::traceql       # TraceQL: Tempo's trace query language — {service.name="api"} | select(duration > 1s)
topic::obs::grafana::tempo::search        # tag-based search: search by service, duration, status — no full-text
topic::obs::grafana::tempo::service-graph # service graph: topology derived from spans, request rate + error rate + duration
topic::obs::grafana::tempo::trace-to-logs # trace to logs correlation: click span in Tempo → jump to matching Loki logs
```

---

## Grafana Alerting, as Code, and Deployment

```
topic::obs::grafana::alerting::architecture             # unified alerting: Grafana manages alerts from all datasources, replaces per-datasource alerts
topic::obs::grafana::alerting::alert-rule               # alert rule: query + condition + evaluation interval + pending period
topic::obs::grafana::alerting::condition                # alert condition: threshold, reduce (last, avg, max), math expression
topic::obs::grafana::alerting::pending-period           # pending period: alert must be in breach for this long before firing — avoid flapping
topic::obs::grafana::alerting::contact-points           # contact points: email, Slack, PagerDuty, OpsGenie, webhook — where alerts go
topic::obs::grafana::alerting::notification-policies    # notification policies: route alerts to contact points by label matchers
topic::obs::grafana::alerting::silences                 # silences: mute alerts during maintenance, by label matcher, time-bounded
topic::obs::grafana::alerting::alert-groups             # alert groups: group related alerts, reduce noise, group by label
topic::obs::grafana::alerting::state-history            # alert state history: track OK/Pending/Firing transitions, visible in UI
topic::obs::grafana::alerting::recording-rules-alerting # recording rules for alerting: pre-aggregate, evaluate alert on lighter query
topic::obs::grafana::as-code::provisioning              # provisioning: YAML config files for datasources, dashboards, alert rules on startup
topic::obs::grafana::as-code::dashboard-json            # dashboard JSON in version control: export, commit, redeploy — single source of truth
topic::obs::grafana::as-code::grafonnet                 # Grafonnet: Jsonnet library for generating Grafana dashboard JSON programmatically
topic::obs::grafana::as-code::grafana-operator          # Grafana Operator (k8s): manage Grafana resources as Kubernetes CRDs
topic::obs::grafana::as-code::terraform-provider        # Grafana Terraform provider: manage datasources, dashboards, alerts as Terraform resources
topic::obs::grafana::deployment::helm                   # Grafana Helm charts: kube-prometheus-stack includes Prometheus+Grafana+Alertmanager
topic::obs::grafana::deployment::grafana-cloud          # Grafana Cloud: managed LGTM stack, free tier, OTLP push endpoint
topic::obs::grafana::deployment::sizing                 # sizing Loki/Tempo: chunk size, retention, query parallelism — object store scales
```

---

## OpenTelemetry Specification and API Model

```
topic::obs::otel::spec::api-vs-sdk                      # API: stable contracts for library authors; SDK: implementation for apps
topic::obs::otel::spec::signals                         # signal maturity: traces (stable), metrics (stable), logs (stable)
topic::obs::otel::spec::semantic-conventions            # resource, span, metric semantic conventions: attribute naming rules
topic::obs::otel::spec::semantic-conventions::areas     # HTTP, database, messaging, RPC, exceptions: key attributes (http.request.method, url.path), span names
topic::obs::otel::spec::semantic-conventions::stability # stable vs development conventions, OTEL_SEMCONV_STABILITY_OPT_IN, migrating renamed attributes
topic::obs::otel::spec::schema-url                      # telemetry schemas: schema URL on resource and scope, versioned transformations, the Collector's schema processor
topic::obs::otel::spec::otlp                            # OTLP protocol: gRPC and HTTP/protobuf transports, encoding
topic::obs::otel::spec::otlp::encoding                  # Protobuf (default) vs JSON encoding, Content-Type negotiation
topic::obs::otel::spec::otlp::structure                 # OTLP data model: ResourceSpans/Metrics/Logs, then Scope*, then records; partial success, retryable errors
topic::obs::otel::spec::resource                        # Resource: set of attributes describing the entity producing telemetry
topic::obs::otel::spec::resource::attributes            # service.name, service.version, deployment.environment.name (formerly deployment.environment), host.name
topic::obs::otel::spec::instrumentation-scope           # InstrumentationScope (formerly InstrumentationLibrary): name + version
topic::obs::otel::spec::compatibility                   # OTel ↔ OpenTracing / OpenCensus shims, migration path
```

---

## OpenTelemetry Traces

```
topic::obs::otel::traces::concepts         # trace = DAG of spans, causal relationships, trace ID uniqueness
topic::obs::otel::traces::span             # span: name, trace ID, span ID, parent ID, start/end time, status
topic::obs::otel::traces::span::kind       # SpanKind: SERVER, CLIENT, PRODUCER, CONSUMER, INTERNAL — semantics
topic::obs::otel::traces::span::status     # SpanStatus: UNSET, OK, ERROR — when to set each
topic::obs::otel::traces::span::attributes # span attributes: key-value metadata, attribute limits
topic::obs::otel::traces::span::events     # span events: timestamped log-like records within a span
topic::obs::otel::traces::span::links      # span links: associating spans across traces (async, fan-out)
topic::obs::otel::traces::tracer-provider  # TracerProvider: root of the tracing SDK, configured once at startup
topic::obs::otel::traces::tracer           # Tracer obtained from provider, scoped to instrumentation scope
topic::obs::otel::traces::context          # Context object: immutable carrier of span and baggage entries
topic::obs::otel::traces::propagation      # W3C TraceContext (traceparent/tracestate), B3; the Jaeger and OT Trace propagators are deprecated
topic::obs::otel::traces::propagation::w3c # traceparent header: version-traceId-spanId-flags format
topic::obs::otel::traces::sampling         # Sampler SPI: AlwaysOn, AlwaysOff, ParentBased, TraceIdRatioBased (deprecated for ProbabilitySampler)
topic::obs::otel::traces::sampling::head   # head sampling: decision at root span, propagated downstream
topic::obs::otel::traces::sampling::tail   # tail sampling: decision after full trace, Collector tail processor
topic::obs::otel::traces::span-processor   # SpanProcessor: SimpleSpanProcessor vs BatchSpanProcessor
topic::obs::otel::traces::exporter         # SpanExporter: OTLP, console; the Zipkin exporter is deprecated, the Jaeger one gone (use OTLP)
```

---

## OpenTelemetry Metrics and Logs

```
topic::obs::otel::metrics::concepts                 # metric signal: measurements aggregated over time, push-based to collector
topic::obs::otel::metrics::data-model               # point kinds: Sum (monotonic, temporality), Gauge, Histogram, ExponentialHistogram, Summary (legacy); event to stream to timeseries
topic::obs::otel::metrics::instruments              # instrument types overview: synchronous vs asynchronous
topic::obs::otel::metrics::instruments::counter     # Counter: monotonic, add(), use for request counts, bytes sent
topic::obs::otel::metrics::instruments::updown      # UpDownCounter: non-monotonic add(), queue depth, active connections
topic::obs::otel::metrics::instruments::histogram   # Histogram: record(), latency/size distribution, configurable boundaries
topic::obs::otel::metrics::instruments::gauge       # ObservableGauge (async): callback, CPU usage, memory
topic::obs::otel::metrics::instruments::sync-gauge  # Gauge (sync): record() the current value on a change event, vs ObservableGauge, vs UpDownCounter
topic::obs::otel::metrics::instruments::obs-counter # ObservableCounter (async): callback for monotonic counters
topic::obs::otel::metrics::instruments::obs-updown  # ObservableUpDownCounter (async): callback for non-monotonic
topic::obs::otel::metrics::meter-provider           # MeterProvider: root of metrics SDK, Views, readers, exporters
topic::obs::otel::metrics::meter                    # Meter obtained from provider, scoped to instrumentation scope
topic::obs::otel::metrics::views                    # View API: rename metrics, filter attributes, change aggregation
topic::obs::otel::metrics::aggregation              # default aggregations per instrument; Sum, LastValue, ExplicitBucketHistogram
topic::obs::otel::metrics::aggregation::exponential # Base2 exponential histogram: scale, max_size, automatic rescaling, vs explicit buckets, maps to native histograms
topic::obs::otel::metrics::cardinality-limits       # SDK limit per instrument (default 2000), otel.metric.overflow=true, reducing attributes with a View
topic::obs::otel::metrics::temporality              # Cumulative vs Delta temporality — what each means for backends
topic::obs::otel::metrics::vs-prometheus            # OTel metrics vs Prometheus: naming, temporality, push vs pull, conversion
topic::obs::otel::logs::concepts                    # log signal: existing logs correlated with traces via trace/span IDs
topic::obs::otel::logs::log-record                  # LogRecord fields: timestamp, severity, body, attributes, trace/span IDs
topic::obs::otel::logs::events                      # an event is a LogRecord with an EventName; event semantic conventions, vs span events
topic::obs::otel::logs::severity                    # severity number vs severity text, mapping from log4j/SLF4J levels
topic::obs::otel::logs::bridge-api                  # Logs API (formerly Log Bridge API): for log appenders, also callable by instrumentation and apps
topic::obs::otel::logs::appenders                   # Log4j2 OTel appender, Logback OTel appender, structured log emission
topic::obs::otel::logs::correlation                 # injecting trace_id / span_id into log context (MDC, structlog)
topic::obs::otel::logs::vs-events                   # OTel logs vs span events: when to use each signal
```

---

## OpenTelemetry Baggage and Context Propagation

```
topic::obs::otel::baggage::concepts      # Baggage: key-value pairs propagated across process boundaries
topic::obs::otel::baggage::api           # Baggage.set(), Baggage.getEntry(), propagation via W3C baggage header
topic::obs::otel::baggage::vs-attributes # Baggage vs span attributes: propagation scope and performance cost
topic::obs::otel::propagation::api       # TextMapPropagator: inject() and extract() on carriers
topic::obs::otel::propagation::composite # CompositePropagator: running multiple propagators simultaneously
topic::obs::otel::propagation::custom    # implementing a custom TextMapPropagator, use cases
```

---

## OpenTelemetry SDK and Instrumentation

```
topic::obs::otel::sdk::tracer-provider          # TracerProvider setup: sampler, resource, span processors, exporters
topic::obs::otel::sdk::meter-provider           # MeterProvider setup: readers (periodic/manual), views, exporters
topic::obs::otel::sdk::metric-reader            # PeriodicExportingMetricReader (OTEL_METRIC_EXPORT_INTERVAL) vs a pull reader (Prometheus); temporality preference
topic::obs::otel::sdk::logger-provider          # LoggerProvider setup: processors, exporters
topic::obs::otel::sdk::log-processor            # Simple vs Batch LogRecordProcessor, OTEL_BLRP_* defaults, log exporters
topic::obs::otel::sdk::lifecycle                # ForceFlush and Shutdown on the providers: telemetry lost at exit, short-lived jobs, serverless
topic::obs::otel::sdk::error-handling           # never throw into the app, no-op fallbacks, global error handler, OTEL_LOG_LEVEL, self-diagnostics
topic::obs::otel::sdk::extension-points         # custom Sampler, SpanProcessor, exporter, ResourceDetector, IdGenerator; order and composition of processors
topic::obs::otel::sdk::resource-detection       # resource detectors: OTEL_RESOURCE_ATTRIBUTES env, cloud, process
topic::obs::otel::sdk::env-vars                 # OTEL_SERVICE_NAME, OTEL_EXPORTER_OTLP_ENDPOINT, OTEL_TRACES_SAMPLER
topic::obs::otel::sdk::env-vars::general        # OTEL_SDK_DISABLED, OTEL_PROPAGATORS, OTEL_TRACES_EXPORTER, OTEL_METRICS_EXPORTER, OTEL_LOGS_EXPORTER
topic::obs::otel::sdk::env-vars::exporter       # OTEL_EXPORTER_OTLP_HEADERS, OTEL_EXPORTER_OTLP_PROTOCOL, per-signal overrides
topic::obs::otel::sdk::env-vars::sampling       # OTEL_TRACES_SAMPLER, OTEL_TRACES_SAMPLER_ARG values
topic::obs::otel::sdk::batch-processor          # BatchSpanProcessor: max_queue_size, schedule_delay, max_export_batch_size
topic::obs::otel::sdk::limits                   # attribute count limits, value length limits, span event/link limits
topic::obs::otel::sdk::autoconfigure            # SDK autoconfigure module: zero-code provider setup from env vars
topic::obs::otel::sdk::declarative-config       # OTEL_CONFIG_FILE: YAML SDK config; other env vars are ignored except ${VAR} substitutions
topic::obs::otel::instrumentation::auto         # zero-code auto-instrumentation: Java agent, Node.js, Python
topic::obs::otel::instrumentation::auto::java   # -javaagent flag, OTEL_JAVAAGENT_* config, supported frameworks
topic::obs::otel::instrumentation::auto::python # opentelemetry-bootstrap -a install, opentelemetry-instrument, distro, disabling instrumentations
topic::obs::otel::instrumentation::auto::nodejs # @opentelemetry/auto-instrumentations-node/register, --require, NODE_OPTIONS
topic::obs::otel::instrumentation::auto::ebpf   # OpenTelemetry eBPF Instrumentation (OBI): no code or restart change, RED metrics and spans, Linux only, vs agents
topic::obs::otel::instrumentation::manual       # manual instrumentation: creating spans, adding attributes, recording metrics
topic::obs::otel::instrumentation::library      # library instrumentation: instrumenting shared libraries using the API only
topic::obs::otel::instrumentation::contrib      # OTel contrib repos: community instrumentation for common frameworks
topic::obs::otel::instrumentation::annotations  # @WithSpan, @SpanAttribute (Java) — declarative span creation
```

---

## OpenTelemetry Collector

```
topic::obs::otel::collector::concepts                       # Collector role: receive, process, export — vendor-agnostic pipeline
topic::obs::otel::collector::distributions                  # core (otelcol), contrib, k8s, vendor and custom builds (ocb, manifest); otelcol components
topic::obs::otel::collector::deployment                     # deployment modes: agent (DaemonSet), gateway (Deployment), no-collector
topic::obs::otel::collector::components                     # receivers, processors, exporters, connectors, extensions — component model
topic::obs::otel::collector::config                         # config.yaml: service pipelines, component references, multiple pipelines
topic::obs::otel::collector::config::sources                # --config file:/env:/yaml:/http:, merging files, --set, ${env:VAR:-default}, $$, otelcol validate
topic::obs::otel::collector::config::service                # service section: pipelines per signal, type/name IDs, extensions, fan-out to several exporters; defined but unused
topic::obs::otel::collector::receivers                      # OTLP receiver, Prometheus receiver, Jaeger receiver, Zipkin receiver
topic::obs::otel::collector::receivers::host                # hostmetrics receiver: CPU, memory, disk, network scraping
topic::obs::otel::collector::receivers::prometheus          # prometheus receiver: embedded scrape_configs, $$ escaping, replacing a Prometheus server's scraping
topic::obs::otel::collector::receivers::filelog             # file_log receiver (formerly filelog): include, start_at, operators, multiline, checkpoints
topic::obs::otel::collector::processors::batch              # batch processor: send_batch_size, timeout; deprecated (2026-11) for sending_queue.batch and queue_batch
topic::obs::otel::collector::processors::memory-limiter     # memory_limiter: first in the pipeline, limit_mib, spike_limit_mib, check_interval, soft vs hard limit, refusing data
topic::obs::otel::collector::processors::order              # why order matters: memory_limiter, then sampling and filtering, then enrichment and transformation, batching last
topic::obs::otel::collector::processors::resource           # resource processor: add/update/delete resource attributes
topic::obs::otel::collector::processors::attributes         # attributes processor: insert, update, upsert, delete, hash, extract on spans, logs, metrics; vs resource
topic::obs::otel::collector::processors::resource-detection # resource_detection processor: env, system, ec2, eks, gcp detectors, override
topic::obs::otel::collector::processors::redaction          # redaction processor: allowed_keys, blocked_values; removing PII vs attributes delete or hash
topic::obs::otel::collector::processors::filter             # filter processor: drop spans/metrics/logs by attribute or OTTL condition
topic::obs::otel::collector::processors::transform          # transform processor: OTTL statements to mutate telemetry fields
topic::obs::otel::collector::processors::ottl               # OTTL: statements and conditions, contexts (resource, scope, span, metric, datapoint, log), set(), error_mode
topic::obs::otel::collector::processors::tail-sampling      # tail_sampling processor: policy-based, requires all spans in memory
topic::obs::otel::collector::processors::probabilistic      # probabilistic_sampler processor: sampling_percentage, hash_seed, consistent across Collectors, vs tail_sampling
topic::obs::otel::collector::exporters::otlp                # otlp_grpc and otlp_http exporters (formerly otlp, otlphttp): retry, timeout, compression
topic::obs::otel::collector::exporters::queue-retry         # sending_queue (queue_size, num_consumers, batch), retry_on_failure (max_elapsed_time): what is dropped, and when
topic::obs::otel::collector::exporters::prometheus          # Prometheus exporter: exposing OTel metrics as a scrape endpoint
topic::obs::otel::collector::exporters::debug               # debug exporter (replaced the removed logging exporter): verbosity basic, normal, detailed
topic::obs::otel::collector::connectors                     # connector: output of one pipeline feeds input of another (e.g. span-to-metrics)
topic::obs::otel::collector::extensions                     # health_check, pprof, zpages, file_storage, auth extensions (memory_ballast was removed)
topic::obs::otel::collector::scaling                        # load balancing exporter, trace-ID-based routing to tail-sampling gateway
topic::obs::otel::collector::scaling::when                  # when to scale: refused data, queue near 60-70%; when not: a slow backend; stateless vs stateful vs scrapers
topic::obs::otel::collector::resilience                     # surviving restarts: file_storage WAL for the queue, Kafka between tiers, circumstances of data loss
topic::obs::otel::collector::internal-telemetry             # service::telemetry, port 8888, otelcol_receiver_accepted/refused, exporter_sent/send_failed, queue_size
topic::obs::otel::collector::opamp                          # OpAMP: remote management of Collector fleets, the Supervisor
topic::obs::otel::collector::security                       # auth extensions, TLS on receivers, token-based auth, scrubbing PII
```

---

## OpenTelemetry Debugging

```
topic::obs::otel::debugging::pipelines     # hop-by-hop checklist: dropped, not received, not processed, not exported; debug exporter, network policies
topic::obs::otel::debugging::broken-traces # orphan spans and split traces: mismatched propagators, headers stripped by a proxy, context lost across threads or async
topic::obs::otel::debugging::missing-data  # no telemetry at all: wrong endpoint or port (4317 gRPC, 4318 HTTP), protocol, sampler, SDK not registered, no flush
topic::obs::otel::debugging::tools         # telemetrygen, zpages (/debug/tracez, port 55679), pprof (1777), otelcol validate, OTEL_LOG_LEVEL=debug
```

---

## OpenTelemetry Export and Kubernetes

```
topic::obs::otel::export::otlp-endpoint         # OTLP endpoint config: base URL, per-signal paths (/v1/traces etc.)
topic::obs::otel::export::jaeger                # Jaeger backend: OTel native OTLP ingestion (Jaeger 1.35+)
topic::obs::otel::export::zipkin                # Zipkin: v2 JSON spans to /api/v2/spans, port 9411; the SDK exporter is deprecated, use OTLP or the Collector
topic::obs::otel::export::prometheus            # Prometheus remote write from Collector, pull via Prometheus exporter
topic::obs::otel::export::vendor                # vendor backends: Honeycomb, Datadog, New Relic — OTLP compatibility
topic::obs::otel::k8s::operator                 # OTel Operator: manages Collector CRD, auto-instrumentation injection
topic::obs::otel::k8s::collector-crd            # OpenTelemetryCollector CRD: DeploymentMode (Deployment/DaemonSet/StatefulSet/Sidecar)
topic::obs::otel::k8s::target-allocator         # Target Allocator: spreads scrape targets over Collectors, reads ServiceMonitor and PodMonitor, serves http_sd
topic::obs::otel::k8s::receivers                # k8s_cluster (one replica), kubelet_stats (per node), k8s_objects: DaemonSet vs Deployment
topic::obs::otel::k8s::auto-instrumentation-crd # Instrumentation CRD: inject Java/Node/Python agents into pods automatically
topic::obs::otel::k8s::resource-attributes      # k8s.pod.name, k8s.namespace.name, k8s.node.name from downward API / kubelet
topic::obs::otel::k8s::k8sattributes-processor  # k8s_attributes processor (formerly k8sattributes): pod/namespace metadata, pod_association, RBAC
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Observability

Observability decks are overwhelmingly `bloom::remember` (what does a Counter do, what is a stat panel, what is a
SpanKind) and nearly empty at `bloom::apply` (write a PromQL query for p95 latency per service; configure a Collector
pipeline that receives OTLP, adds resource attributes, batches, and exports to two backends; build a RED dashboard
with a Loki link per panel) and `bloom::analyze` (why an alert with `for: 5m` fired late or never; why spans arrive
without a parent; why high-cardinality Loki labels cause ingestion rejection). PromQL, Collector config, and context
propagation are where the gap costs most: writing correct rate and aggregation queries and debugging pipelines under
pressure is the real skill, and dashboard design is an apply skill most practitioners cargo-cult from examples.

| Level               | Example card type                                                                                              |
|---------------------|----------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What is the difference between a Gauge and a Counter in Prometheus?                                            |
| `bloom::understand` | Why does Loki forbid high-cardinality labels, and what problem does storing them in log content instead solve? |
| `bloom::apply`      | Write a PromQL expression for the 99th percentile HTTP request latency per handler, over 5 minutes             |
| `bloom::analyze`    | Spans from service B show no parent span ID even though service A is calling B. Diagnose the propagation issue |
| `bloom::evaluate`   | Should this latency metric be a Prometheus Histogram or Summary? Justify based on aggregation requirements     |
