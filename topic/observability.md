# Observability Tag Taxonomy

Tag taxonomy for observability with Prometheus, Grafana, and OpenTelemetry, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::obs` — all observability knowledge lives under this single root.
Search with `tag:topic::obs*` to find every card in the ecosystem.

**Scope:** Observability with the Prometheus, Grafana, and OpenTelemetry stacks. Cross-tool concepts (signals,
observability vs monitoring, cardinality, sampling, exemplars) live once under `obs::concepts`. `obs::prometheus`
covers the data model, PromQL, scraping, rules, Alertmanager, storage, federation and remote storage, exporters,
and the Prometheus Operator; `obs::grafana` covers Grafana itself (dashboards, panels, variables, data sources and
expressions, the Drilldown apps, sharing, administration and authentication, unified alerting, provisioning as code,
deployment, and Grafana Cloud) and the Grafana backends: Loki and LogQL, Tempo and TraceQL, Mimir, Pyroscope, and
Grafana Alloy; `obs::otel` covers the specification and API/SDK split, traces, metrics, logs, baggage and context
propagation, SDK configuration, instrumentation, the Collector, export to backends, and the OTel Operator. Mimir as
one remote-storage choice beside Thanos stays at `obs::prometheus::remote::cortex-mimir`; its architecture and
operation are `obs::grafana::mimir`. Alloy's `otelcol.*` components wrap Collector components, whose behavior lives
under `obs::otel::collector`; eBPF auto-instrumentation (OBI, which Beyla vendors) is
`obs::otel::instrumentation::auto::ebpf`. Profiles as a signal are `obs::concepts::signals`; Pyroscope is
`obs::grafana::pyroscope`.

**Version:** Prometheus 3.17, Alertmanager 0.35, OpenTelemetry specification 1.63, semantic conventions 1.45, and
Collector 0.167, checked against prometheus.io, opentelemetry.io, and the projects' GitHub repositories on 2026-12-12.
Grafana 13.4, Loki 3.7 (4.0 is a release candidate), Tempo 3.1, Mimir 3.2, Alloy 1.22, and Pyroscope 2.5, checked
against grafana.com/docs and the projects' GitHub releases on 2026-12-13.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Each tool adds one level (`obs::<tool>::<area>::<leaf>`). Prometheus metric types, scrape relabeling, PromQL,
rules, LogQL, TraceQL, Alloy components, OTel spec, traces, metric instruments, SDK env vars, instrumentation, and the
Collector each keep a further level (`obs::<tool>::<area>::<sub>::<leaf>`).

**Related files:**

- `kubernetes.md` — `topic::k8s::observability::*` keeps the Kubernetes-side overview (kubectl logs and events,
  metrics-server and the Resource Metrics API, that tracing wires in via OTel) and `k8s::cncf::observability` the
  landscape view; this file owns the Prometheus Operator, ServiceMonitor scraping, the OTel Operator, and
  auto-instrumentation
- `istio.md` — `topic::istio::observability::*` owns mesh telemetry (scraping istiod and Envoy, the Istio dashboards);
  this file keeps Prometheus scraping and Grafana themselves
- `aws.md` — `topic::aws::managed-grafana` owns Amazon Managed Grafana and Amazon Managed Service for Prometheus; this
  file keeps Grafana and Prometheus themselves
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
- `langfuse.md` — `topic::langfuse::otel::*` owns Langfuse's OTLP endpoint, its `langfuse.*` attribute mapping, and its
  SDKs' span processor and export filter; this file keeps the OTel SDK, sampling, baggage, and the Collector in general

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
- [Grafana Sharing and Administration](#grafana-sharing-and-administration)
- [Loki and LogQL](#loki-and-logql)
- [Tempo and TraceQL](#tempo-and-traceql)
- [Mimir](#mimir)
- [Pyroscope and Profiling](#pyroscope-and-profiling)
- [Grafana Alloy](#grafana-alloy)
- [Grafana Alerting, as Code, and Deployment](#grafana-alerting-as-code-and-deployment)
- [Grafana Cloud](#grafana-cloud)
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
topic::obs::grafana::core::overview             # Grafana: open-source observability platform, connects to many data sources
topic::obs::grafana::core::lgtm                 # LGTM stack: Loki (logs) + Grafana (UI) + Tempo (traces) + Mimir (metrics); Pyroscope (profiles) and Alloy (collection) beside it
topic::obs::grafana::core::navigation           # navigating Grafana: main menu, Home, search by name and tag, starred dashboards, Shared with me, kiosk mode, keyboard shortcuts
topic::obs::grafana::core::data-sources         # data sources: Prometheus, Loki, Tempo, Elasticsearch, Jaeger, InfluxDB, PostgreSQL
topic::obs::grafana::core::explore              # Explore mode: ad-hoc query and correlation without a dashboard
topic::obs::grafana::core::drilldown            # Grafana Drilldown apps (formerly Explore Metrics/Logs/Traces/Profiles): queryless Metrics, Logs, Traces, Profiles Drilldown
topic::obs::grafana::core::inspect              # panel inspect: Data (download CSV), Stats, JSON, Query request and response — debugging a panel's query
topic::obs::grafana::core::correlations         # correlations: link from metric to logs, logs to traces — Grafana 9+
topic::obs::grafana::core::assistant            # Grafana Assistant: AI agent for queries, dashboards, investigations; Cloud, and OSS/Enterprise connected to a Cloud stack
topic::obs::grafana::core::organisations        # organizations: multi-tenancy in Grafana, separate dashboards and data sources
topic::obs::grafana::core::rbac                 # RBAC: basic roles Admin/Editor/Viewer/No basic role per org; fine-grained and custom roles in Enterprise and Cloud
topic::obs::grafana::dashboard::structure       # dashboard structure: rows, panels, variables, time range, refresh interval
topic::obs::grafana::dashboard::json-model      # JSON model: every dashboard is JSON — version-controlled, diffable
topic::obs::grafana::dashboard::schema-v2       # dashboard schema v2: Kubernetes-style kinds (dashboard.grafana.app), elements vs layout, migration of v1 JSON on open
topic::obs::grafana::dashboard::dynamic         # dynamic dashboards (GA 13.0): layouts Custom grid, Auto grid, Rows, Tabs; nested rows and tabs
topic::obs::grafana::dashboard::show-hide-rules # show/hide rules (conditional rendering): show a panel, row, or tab by variable value, data presence, time range size
topic::obs::grafana::dashboard::import-export   # import/export: Grafana.com community dashboards, JSON file, dashboard ID
topic::obs::grafana::dashboard::folders         # folders: organize dashboards, nested folders, assign permissions per folder
topic::obs::grafana::dashboard::time-range      # time range: relative (last 1h) vs absolute, time zone, global vs per-panel
topic::obs::grafana::dashboard::annotations     # annotations: mark events (deployments, incidents) on time axis
topic::obs::grafana::dashboard::links           # dashboard links and panel links: navigate between dashboards, open URLs
topic::obs::grafana::dashboard::library-panels  # library panels: one panel reused across dashboards, edit once and every dashboard changes, unlink
topic::obs::grafana::dashboard::versions        # version history: Versions tab, compare two versions as JSON diff, restore; Recently deleted dashboards
topic::obs::grafana::dashboard::playlists       # playlists: rotate dashboards on an interval, Normal vs Kiosk mode, auto fit for TV screens
topic::obs::grafana::dashboard::design          # good dashboard design: one question per dashboard, top-level summary + drill-down, golden signals per service
```

---

## Grafana Panels and Variables

```
topic::obs::grafana::panels::time-series        # time series panel: primary panel for metrics over time, multiple queries
topic::obs::grafana::panels::stat               # stat panel: single value with color threshold — current value, rate
topic::obs::grafana::panels::gauge              # gauge panel: arc or bar, min/max range, thresholds
topic::obs::grafana::panels::bar-gauge          # bar gauge: one bar per series, basic/gradient/LCD mode, compare current values
topic::obs::grafana::panels::bar-chart          # bar chart: categorical data, compare across dimensions
topic::obs::grafana::panels::pie-chart          # pie chart: share of a whole, pie vs donut, reduce each series to one value
topic::obs::grafana::panels::state-timeline     # state timeline and status history: discrete states over time, value mappings to text and color
topic::obs::grafana::panels::heatmap            # heatmap and histogram: value distribution over time, Prometheus le buckets vs calculate from data
topic::obs::grafana::panels::xy-chart           # XY chart (scatter, X not time), trend (any numeric X), candlestick (open/high/low/close)
topic::obs::grafana::panels::table              # table panel: multi-column, transform results, links from cells
topic::obs::grafana::panels::logs               # logs panel: Loki log stream, colored by level, filter
topic::obs::grafana::panels::traces             # traces panel (span waterfall from Tempo) and flame graph panel (profiles from Pyroscope)
topic::obs::grafana::panels::node-graph         # node graph panel: service topology, Tempo service map
topic::obs::grafana::panels::geomap             # geomap panel: geographic data, point or region layer
topic::obs::grafana::panels::canvas             # canvas: free-form elements (text, metric value, icons, connections) bound to data
topic::obs::grafana::panels::list-text          # text (Markdown/HTML), dashboard list, alert list, annotations list, news panels
topic::obs::grafana::panels::query-options      # multiple queries per panel (A, B, …), hide a query, max data points, min interval, relative time, time shift
topic::obs::grafana::panels::standard-options   # standard options: unit, min/max, decimals, display name, color scheme, no value
topic::obs::grafana::panels::value-mappings     # value mappings: value, range, regex, special (null, NaN, true/false) → display text and color
topic::obs::grafana::panels::thresholds         # thresholds: color panels by value (green/yellow/red), absolute or percentage
topic::obs::grafana::panels::overrides          # field overrides: per-series config (color, unit, alias) without separate panel
topic::obs::grafana::panels::data-links         # data links: per-field links with ${__field.labels.<name>}, ${__value.raw}, ${__url_time_range}; to Explore or another dashboard
topic::obs::grafana::panels::transformations    # transformations: join queries, filter, rename, calculate new fields — no PromQL needed
topic::obs::grafana::panels::repeat             # repeat options: one panel or row per value of a multi-value variable, direction, max per row
topic::obs::grafana::variables::types           # variable types: query, custom, textbox, constant, data source, interval, switch, Filter and Group by (formerly ad hoc filters)
topic::obs::grafana::variables::query           # query variable: execute PromQL/LogQL to populate list (e.g. all environments)
topic::obs::grafana::variables::chained         # chained variables: second variable filters based on first (region → cluster → namespace)
topic::obs::grafana::variables::multi-value     # multi-value: select multiple values, joins as regex for PromQL label matcher
topic::obs::grafana::variables::all-option      # All option: select all values, uses $__all or regex wildcard
topic::obs::grafana::variables::use-in-query    # using variables: ${var} or [[var]] in query, label_values(), datasource var
topic::obs::grafana::variables::format          # format options: ${var:csv}, ${var:regex}, ${var:pipe}, ${var:json}, ${var:queryparam}, ${var:raw}
topic::obs::grafana::variables::built-in        # built-in variables: $__from/$__to, $__range, $__dashboard, $__user, $__org, $__timeFilter in SQL
topic::obs::grafana::variables::interval        # interval variable: $__interval, $__rate_interval — auto-adjust to time range
topic::obs::grafana::variables::filter-group-by # Filter and Group by (ad hoc filters): label filters applied to every query of a data source, group by for Prometheus and Loki
topic::obs::grafana::variables::switch          # switch variable (GA 12.3): two values toggled on and off in the dashboard controls
topic::obs::grafana::variables::scopes          # variable scope: dashboard, section (row or tab), cross-dashboard Global or Folder variables at Dashboards > Variables
```

---

## Grafana Data Sources and PromQL

```
topic::obs::grafana::datasource::prometheus      # Prometheus datasource: scrape interval, query options, exemplars, Thanos/Mimir
topic::obs::grafana::datasource::loki            # Loki datasource: HTTP URL, derived fields for trace ID extraction
topic::obs::grafana::datasource::tempo           # Tempo datasource: query type (TraceQL/search/upload), service graph
topic::obs::grafana::datasource::sql             # SQL data sources (PostgreSQL, MySQL, MS SQL): $__timeFilter, $__timeGroup macros, Time series vs Table format
topic::obs::grafana::datasource::mixed           # mixed datasource: combine multiple data sources in one panel
topic::obs::grafana::datasource::expressions     # server-side expressions: Math, Reduce, Resample, Threshold, Classic condition across datasource results
topic::obs::grafana::datasource::sql-expressions # SQL expressions (GA 13.1): query results as tables, joined and filtered with SQL in Grafana
topic::obs::grafana::datasource::saved-queries   # saved queries (Cloud/Enterprise, GA 13.2): reusable query library across Explore and dashboards
topic::obs::grafana::promql::query-editor        # Prometheus query editor: Builder vs Code mode, metrics browser, Explain, Range vs Instant, Format time series/table/heatmap
topic::obs::grafana::promql::rate-interval       # $__rate_interval: use in rate() for correct interval with scrape alignment
topic::obs::grafana::promql::legend-format       # legend format: {{label_name}} to customize series legend
```

---

## Grafana Sharing and Administration

```
topic::obs::grafana::sharing::internal       # Share internally: link with locked time range, shortened URL, panel link, theme
topic::obs::grafana::sharing::external       # externally shared dashboards (formerly public dashboards): anyone with the link vs only specific people, [public_dashboards]
topic::obs::grafana::sharing::snapshots      # snapshots: point-in-time copy with its data, no live queries, local or external, expiry
topic::obs::grafana::sharing::embed          # Share embed: iframe of a dashboard or panel, allow_embedding, anonymous access for viewers
topic::obs::grafana::sharing::export         # Export as code (JSON, export for sharing externally with data source inputs), Export as PDF (Enterprise), Export as image
topic::obs::grafana::sharing::reporting      # reporting (Enterprise/Cloud): Schedule a report, PDF/CSV/image by email, recipients, schedule, time range
topic::obs::grafana::admin::config           # config: defaults.ini, custom.ini or /etc/grafana/grafana.ini, GF_<SECTION>_<KEY> env vars, __FILE suffix, $__env{} and $__file{}
topic::obs::grafana::admin::database         # [database] type sqlite3/mysql/postgres: SQLite not for production, shared database for HA; unified storage for dashboards
topic::obs::grafana::admin::users-teams      # users, teams (Member/Admin), org membership; Grafana server administrator vs org Admin role
topic::obs::grafana::admin::permissions      # dashboard and folder permissions View/Edit/Admin for user, team, or role; inherited through nested folders
topic::obs::grafana::admin::service-accounts # service accounts and service account tokens for automation; API keys deprecated and migrated to them
topic::obs::grafana::admin::plugins          # plugin types panel, data source, app; catalog, grafana cli plugins install, [plugins] preinstall, signing, AngularJS removed in 12.0
topic::obs::grafana::admin::cli              # grafana server and grafana cli (grafana-cli and grafana-server removed in 13.0): admin reset-admin-password, plugins
topic::obs::grafana::admin::http-api         # HTTP API: /api (deprecated in 13.0) vs Kubernetes-style /apis/<group>/<version>/namespaces/<ns>/<resource>; token auth
topic::obs::grafana::admin::ha               # high availability: several instances on one MySQL/Postgres behind a load balancer, alerting HA sends each notification once
topic::obs::grafana::admin::image-rendering  # Grafana Image Renderer service for PNG/PDF: [rendering] server_url, callback_url, renderer_token; plugin removed in 13.0
topic::obs::grafana::admin::advisor          # Grafana Advisor (GA 13.0): instance health checks of data sources, plugins, and configuration
topic::obs::grafana::auth::basic             # built-in login and basic auth, admin password, disable_login_form, anonymous access ([auth.anonymous] org and role)
topic::obs::grafana::auth::oauth             # OAuth/OIDC: Generic OAuth, GitHub, GitLab, Google, Okta, Entra ID; role_attribute_path maps claims to org roles
topic::obs::grafana::auth::ldap              # LDAP: ldap.toml, bind DN, search filter, group_mappings to org roles and Grafana Admin
topic::obs::grafana::auth::saml-scim         # SAML, Team Sync, and SCIM user and group provisioning (Enterprise/Cloud) with Entra ID or Okta
topic::obs::grafana::auth::proxy-jwt         # auth proxy (user from a reverse-proxy header, X-WEBAUTH-USER) and JWT auth (token header, jwk_set_url)
```

---

## Loki and LogQL

```
topic::obs::grafana::loki::architecture          # Loki architecture: index only labels, compressed chunks in object store (S3/GCS/Azure), no full-text index
topic::obs::grafana::loki::components            # distributor, ingester, querier, query frontend, query scheduler, index gateway, compactor, ruler, pattern ingester; hash ring
topic::obs::grafana::loki::deployment-modes      # monolithic (-target=all), simple scalable read/write/backend (deprecated, removed in 4.0), microservices
topic::obs::grafana::loki::schema                # schema_config: store tsdb, schema v13, index period 24h, a new period starts on a future date; boltdb-shipper deprecated
topic::obs::grafana::loki::storage               # storage_config and common.storage: S3, GCS, Azure, filesystem; chunks and TSDB index in the object store
topic::obs::grafana::loki::labels                # Loki labels: low cardinality, identify log streams — don't put dynamic values in labels
topic::obs::grafana::loki::structured-metadata   # structured metadata: per-line key-value pairs, not indexed, filtered after the stream selector; needs tsdb and v13
topic::obs::grafana::loki::log-pipeline          # Loki log pipeline: app → Alloy or OTel Collector → Loki (push API or /otlp) → Grafana
topic::obs::grafana::loki::otlp                  # OTLP ingestion at /otlp: default resource attributes → index labels (service.name → service_name), the rest structured metadata, otlp_config
topic::obs::grafana::loki::promtail              # Promtail: file-tailing agent, end of life since 2026-03-02 — replaced by Alloy, alloy convert --source-format=promtail
topic::obs::grafana::loki::logql::stream         # LogQL stream selector: {app="myapp", env="prod"}
topic::obs::grafana::loki::logql::filter         # LogQL filter: |= "error", != "debug", |~ "regex"
topic::obs::grafana::loki::logql::pattern-filter # pattern line filters: |> "<_> error <_>", !> — faster than a regex
topic::obs::grafana::loki::logql::parser         # LogQL parsers: | json (with expressions), | logfmt (--strict, --keep-empty), | pattern, | regexp, | unpack
topic::obs::grafana::loki::logql::label-filter   # label filter expressions after a parser: ==, !=, =~, >, <, duration and bytes values, and/or
topic::obs::grafana::loki::logql::formatting     # line_format and label_format templates ({{.label}}, __line__, __timestamp__), | drop, | keep, | decolorize
topic::obs::grafana::loki::logql::errors         # __error__ and __error_details__ labels from failed parsing, dropping them with | __error__=""
topic::obs::grafana::loki::logql::metric         # LogQL metric queries: rate(), count_over_time(), sum by() — create metrics from logs
topic::obs::grafana::loki::logql::unwrap         # unwrapped ranges: | unwrap latency, duration_seconds(), bytes(); sum/avg/max/quantile_over_time, rate_counter
topic::obs::grafana::loki::logql::aggregation    # sum, avg, min, max, topk, bottomk, sort by/without; offset; bytes_rate, bytes_over_time, absent_over_time
topic::obs::grafana::loki::logql::pipeline       # LogQL pipeline: stream | filter | parser | label_filter | line_format | label_format
topic::obs::grafana::loki::limits                # limits_config: ingestion_rate_mb, per_stream_rate_limit, max_label_names_per_series, max_global_streams_per_user, max_line_size; 429 errors
topic::obs::grafana::loki::multi-tenancy         # auth_enabled, X-Scope-OrgID tenant header, tenant fake when auth is off, per-tenant overrides in runtime_config
topic::obs::grafana::loki::retention             # Loki retention: by stream labels, configure per-tenant or global
topic::obs::grafana::loki::ruler                 # ruler: LogQL alerting and recording rules, recording rule results remote-written to Prometheus or Mimir
topic::obs::grafana::loki::cardinality           # cardinality: high-cardinality labels (trace ID, user ID) kill Loki — keep label count low
topic::obs::grafana::loki::patterns              # pattern ingester: detects log line patterns for Logs Drilldown; bloom filters (experimental) for structured-metadata queries
topic::obs::grafana::loki::logcli                # logcli: query, labels, series against the Loki API, --addr, --org-id; Loki canary for end-to-end ingest checks
```

---

## Tempo and TraceQL

```
topic::obs::grafana::tempo::architecture        # Tempo 3: distributor → Kafka → block-builder (blocks in object storage) and live-store (recent data); no ingesters
topic::obs::grafana::tempo::components          # query-frontend, querier, backend-scheduler and backend-worker (formerly compactor), optional metrics-generator
topic::obs::grafana::tempo::deployment          # monolithic (-target=all, no Kafka) vs microservices, tempo-distributed Helm chart; ingest via OTLP, Jaeger, Zipkin
topic::obs::grafana::tempo::block-format        # Parquet blocks: vParquet5 default from 3.1, vParquet4 supported; dedicated attribute columns
topic::obs::grafana::tempo::traceql             # TraceQL: Tempo's trace query language — spansets in braces, { resource.service.name = "api" && duration > 1s }
topic::obs::grafana::tempo::traceql::attributes # scoped attributes span., resource., event., link., instrumentation., unscoped ., nil checks
topic::obs::grafana::tempo::traceql::intrinsics # span:name, span:status, span:duration, span:kind, trace:rootService, trace:duration, event:name, link:traceID
topic::obs::grafana::tempo::traceql::structural # structural operators: >> descendant, > child, ~ sibling, << ancestor; union forms &>>, &>
topic::obs::grafana::tempo::traceql::aggregates # spanset combination && ||; pipelines with count(), avg(), min(), max(), sum(), by(), select()
topic::obs::grafana::tempo::traceql::metrics    # TraceQL metrics: rate(), count_over_time(), quantile_over_time(), histogram_over_time(), compare(), by(), topk
topic::obs::grafana::tempo::search              # tag-based search: search by service, duration, status — no full-text
topic::obs::grafana::tempo::metrics-generator   # metrics-generator: service-graphs and span-metrics processors, traces_spanmetrics_calls_total, remote write to Prometheus or Mimir
topic::obs::grafana::tempo::service-graph       # service graph: topology derived from spans, request rate + error rate + duration
topic::obs::grafana::tempo::trace-to-logs       # trace to logs correlation: click span in Tempo → jump to matching Loki logs
topic::obs::grafana::tempo::trace-to-metrics    # trace to metrics and trace to profiles links in the Tempo data source: span's labels into a PromQL query or Pyroscope
topic::obs::grafana::tempo::multi-tenancy       # multitenancy_enabled, X-Scope-OrgID tenant header, per-tenant overrides
```

---

## Mimir

```
topic::obs::grafana::mimir::architecture     # Mimir: horizontally scalable, multi-tenant long-term Prometheus storage; write path, read path, TSDB blocks in object storage
topic::obs::grafana::mimir::components       # distributor, ingester, querier, query-frontend, query-scheduler, store-gateway, compactor; optional ruler, alertmanager, overrides-exporter
topic::obs::grafana::mimir::ingest-storage   # ingest storage (3.0): Kafka between distributors and ingesters, partitions ring, eventual reads, X-Read-Consistency: strong
topic::obs::grafana::mimir::hash-ring        # hash ring over memberlist, replication_factor 3, zone-aware replication, shuffle sharding per tenant
topic::obs::grafana::mimir::deployment-modes # monolithic (-target=all) vs microservices, read-write mode removed in 3.0; mimir-distributed Helm chart
topic::obs::grafana::mimir::multi-tenancy    # X-Scope-OrgID tenant header, multitenancy_enabled, authentication in a gateway in front of Mimir
topic::obs::grafana::mimir::limits           # per-tenant limits and runtime overrides: ingestion_rate, max_global_series_per_user, max_label_names_per_series, out_of_order_time_window
topic::obs::grafana::mimir::query-engine     # Mimir Query Engine (MQE, default since 3.0), -querier.query-engine=prometheus; query sharding and results cache in the query-frontend
topic::obs::grafana::mimir::compactor        # compactor: merges and deduplicates blocks, split-and-merge, compactor_blocks_retention_period for retention
topic::obs::grafana::mimir::ruler            # Mimir ruler and Alertmanager: Prometheus recording and alerting rules per tenant, data source-managed rules in Grafana
topic::obs::grafana::mimir::mimirtool        # mimirtool: rules load/sync/diff/lint, alertmanager load, analyze grafana and analyze prometheus for unused metrics
```

---

## Pyroscope and Profiling

```
topic::obs::grafana::pyroscope::overview      # Pyroscope: continuous profiling database, profiles as the fourth signal, which code uses the CPU or memory
topic::obs::grafana::pyroscope::profile-types # profile types: CPU, wall time, alloc and in-use objects and space, goroutines, mutex, block, lock, exceptions
topic::obs::grafana::pyroscope::collection    # push with language SDKs vs pull with Alloy (pyroscope.scrape of pprof endpoints, pyroscope.ebpf, pyroscope.java)
topic::obs::grafana::pyroscope::architecture  # v2: distributor, segment-writer, metastore (Raft), compaction-worker, query-frontend, query-backend; v1 ingester-based
topic::obs::grafana::pyroscope::flame-graph   # reading a flame graph: width is the share of the resource, self vs total, top table, diff flame graph of two ranges
topic::obs::grafana::pyroscope::span-profiles # span profiles: span IDs in profile samples, traces to profiles from a Tempo span to the code that ran
```

---

## Grafana Alloy

```
topic::obs::grafana::alloy::overview              # Grafana Alloy: OTel Collector distribution with Prometheus pipelines; replaces Grafana Agent (EOL 2025-11-01) and Promtail
topic::obs::grafana::alloy::syntax                # Alloy syntax: blocks, attributes, labels, expressions, references to exports (prometheus.remote_write.default.receiver), alloy fmt
topic::obs::grafana::alloy::components            # components: name and label, arguments and exports, pipelines wired by references, stability levels, --stability.level
topic::obs::grafana::alloy::components::metrics   # prometheus.scrape, prometheus.relabel, prometheus.remote_write, prometheus.exporter.unix, prometheus.operator.servicemonitors
topic::obs::grafana::alloy::components::discovery # discovery.kubernetes, discovery.relabel, local.file_match: targets as label sets with __address__
topic::obs::grafana::alloy::components::logs      # loki.source.file, loki.source.kubernetes, loki.process stages, loki.relabel, loki.write
topic::obs::grafana::alloy::components::otel      # otelcol.receiver.otlp, otelcol.processor.batch, otelcol.processor.tail_sampling, otelcol.connector.spanmetrics, otelcol.exporter.otlp
topic::obs::grafana::alloy::components::profiles  # pyroscope.scrape, pyroscope.ebpf, pyroscope.java, pyroscope.write; beyla.ebpf and faro.receiver
topic::obs::grafana::alloy::modules               # custom components: declare, argument, export; import.file, import.git, import.http, import.string; foreach
topic::obs::grafana::alloy::run                   # alloy run: UI on --server.http.listen-addr (127.0.0.1:12345) with the component graph, livedebugging, /-/reload
topic::obs::grafana::alloy::clustering            # clustering: --cluster.enabled, scrape targets distributed among peers, horizontal scaling
topic::obs::grafana::alloy::convert               # alloy convert --source-format=prometheus|promtail|static|otelcol, --report, --bypass-errors; run --config.format
topic::obs::grafana::alloy::otel-engine           # OpenTelemetry Engine (public preview, 1.21): alloy otel --config= with OpenTelemetry Collector YAML
topic::obs::grafana::alloy::fleet-management      # Fleet Management: remotecfg block, configuration pipelines from Grafana Cloud assigned to collectors by attributes
topic::obs::grafana::alloy::k8s-monitoring        # k8s-monitoring Helm chart: Alloy collectors for cluster metrics, pod logs, events, and OTLP from apps; destinations
```

---

## Grafana Alerting, as Code, and Deployment

```
topic::obs::grafana::alerting::architecture             # unified alerting: Grafana manages alerts from all datasources; legacy dashboard alerts removed in 11.0
topic::obs::grafana::alerting::rule-types               # Grafana-managed vs data source-managed alert rules (Mimir/Loki ruler); Grafana-managed vs data source-managed recording rules
topic::obs::grafana::alerting::alert-rule               # alert rule: query + condition + evaluation interval + pending period
topic::obs::grafana::alerting::condition                # alert condition: threshold, reduce (last, avg, max), math expression
topic::obs::grafana::alerting::evaluation               # evaluation group and interval, keep firing for, one alert instance per series, multi-dimensional rules
topic::obs::grafana::alerting::pending-period           # pending period: alert must be in breach for this long before firing — avoid flapping
topic::obs::grafana::alerting::states                   # states Normal, Pending, Alerting, Recovering, No Data, Error; no data and error handling: Alerting, Normal, Keep last state
topic::obs::grafana::alerting::labels-annotations       # labels route and silence; annotations summary, description, runbook URL, dashboard and panel link; {{ $labels }}, {{ $values }}
topic::obs::grafana::alerting::contact-points           # contact points: email, Slack, PagerDuty, OpsGenie, webhook — where alerts go
topic::obs::grafana::alerting::templates                # notification templates: Go templating, {{ define }}, default.title and default.message, .Alerts, .CommonLabels
topic::obs::grafana::alerting::notification-policies    # notification policies: route alerts to contact points by label matchers
topic::obs::grafana::alerting::time-intervals           # mute timings and active time intervals on notification policies: no notifications outside or inside a window
topic::obs::grafana::alerting::silences                 # silences: mute alerts during maintenance, by label matcher, time-bounded
topic::obs::grafana::alerting::inhibition               # inhibition rules (13.0): suppress target alerts while a source alert with matching labels fires
topic::obs::grafana::alerting::alert-groups             # alert groups: group related alerts, reduce noise, group by label
topic::obs::grafana::alerting::state-history            # alert state history: track OK/Pending/Firing transitions, visible in UI
topic::obs::grafana::alerting::alertmanagers            # built-in Grafana Alertmanager vs Alertmanager data source (Mimir, Cortex, Prometheus), Receive Grafana Alerts
topic::obs::grafana::alerting::import                   # Import to Grafana-managed rules from Mimir, Loki, or Prometheus rule YAML; /api/convert/prometheus
topic::obs::grafana::alerting::recording-rules-alerting # recording rules for alerting: pre-aggregate, evaluate alert on lighter query
topic::obs::grafana::as-code::provisioning              # provisioning: YAML config files for datasources, dashboards, alert rules on startup
topic::obs::grafana::as-code::dashboard-json            # dashboard JSON in version control: export, commit, redeploy — single source of truth
topic::obs::grafana::as-code::git-sync                  # Git Sync (GA 13.0): dashboards and folders synced with a GitHub, GitLab, Bitbucket, or git repository; save as a pull request
topic::obs::grafana::as-code::foundation-sdk            # Foundation SDK: typed dashboard builders in Go, TypeScript, Python, Java, PHP
topic::obs::grafana::as-code::grafonnet                 # Grafonnet: Jsonnet library generating dashboard JSON, no longer officially supported
topic::obs::grafana::as-code::gcx                       # gcx (GA 2026, replaces grafanactl): CLI that manages Grafana resources as files through the /apis API
topic::obs::grafana::as-code::grafana-operator          # Grafana Operator (k8s): manage Grafana resources as Kubernetes CRDs
topic::obs::grafana::as-code::terraform-provider        # Grafana Terraform provider: manage datasources, dashboards, alerts as Terraform resources
topic::obs::grafana::deployment::docker                 # grafana/grafana image: volume for /var/lib/grafana, GF_ env vars, GF_PLUGINS_PREINSTALL, provisioning mounts
topic::obs::grafana::deployment::helm                   # Grafana Helm charts: kube-prometheus-stack includes Prometheus+Grafana+Alertmanager
topic::obs::grafana::deployment::backend-charts         # Helm charts for the backends: loki, tempo-distributed, mimir-distributed, pyroscope; one object storage bucket each
topic::obs::grafana::deployment::grafana-cloud          # Grafana Cloud: managed LGTM stack, free tier, OTLP push endpoint
topic::obs::grafana::deployment::sizing                 # sizing Loki/Tempo: chunk size, retention, query parallelism — object store scales
```

---

## Grafana Cloud

```
topic::obs::grafana::cloud::stack                # Cloud Portal, org and stacks per region, hosted Prometheus/Loki/Tempo/Pyroscope endpoints, access policies and tokens
topic::obs::grafana::cloud::cost                 # cost management: Adaptive Metrics, Adaptive Logs, Adaptive Traces, usage and cardinality dashboards; billing by active series and GB
topic::obs::grafana::cloud::slo                  # Grafana SLO: SLI ratio query, objective and window, error budget, generated multi-window burn-rate alert rules
topic::obs::grafana::cloud::synthetic-monitoring # Synthetic Monitoring: HTTP, ping, DNS, TCP, traceroute, MultiHTTP, scripted and browser checks from public or private probes
topic::obs::grafana::cloud::app-o11y             # Application Observability: services from OTel traces and span metrics, RED per service, service map, links to logs and profiles
topic::obs::grafana::cloud::frontend             # Frontend Observability: Faro Web SDK, real user monitoring, Web Vitals, errors and sessions; faro.receiver in Alloy
topic::obs::grafana::cloud::irm                  # Grafana IRM (OnCall + Incident): schedules, escalation chains, incidents; OnCall OSS archived 2026-03-24
topic::obs::grafana::cloud::k6                   # Grafana k6 and Grafana Cloud k6: JavaScript load tests, VUs, iterations, checks, thresholds; k6 run vs k6 cloud run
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
without a parent; why high-cardinality Loki labels cause ingestion rejection). LogQL and TraceQL have the same gap: a metric
query with `| unwrap` or a structural `>>` query is an apply card, not a recall one. PromQL, Collector config, and
context propagation are where the gap costs most: writing correct rate and aggregation queries and debugging pipelines under
pressure is the real skill, and dashboard design is an apply skill most practitioners cargo-cult from examples.

| Level               | Example card type                                                                                              |
|---------------------|----------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What is the difference between a Gauge and a Counter in Prometheus?                                            |
| `bloom::understand` | Why does Loki forbid high-cardinality labels, and what problem does storing them in log content instead solve? |
| `bloom::apply`      | Write a PromQL expression for the 99th percentile HTTP request latency per handler, over 5 minutes             |
| `bloom::analyze`    | Spans from service B show no parent span ID even though service A is calling B. Diagnose the propagation issue |
| `bloom::evaluate`   | Should this latency metric be a Prometheus Histogram or Summary? Justify based on aggregation requirements     |
