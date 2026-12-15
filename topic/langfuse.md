# Langfuse Tag Taxonomy

Tag taxonomy for Langfuse, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::langfuse` — all Langfuse knowledge lives under this single root.
Search with `tag:topic::langfuse*` to find every card in the ecosystem.

**Scope:** Langfuse end to end: the platform's concepts and observations-first data model, instrumentation with the
Python and JS/TS SDKs and with OpenTelemetry, framework integrations, token and cost tracking, the trace UI, dashboards
and alerts, scores and feedback, evaluators, annotation, datasets and experiments, prompt and skill management, the AI
Gateway, the API, CLI, and MCP server, administration, data protection, and self-hosting with its upgrades. Server v3
and the older SDK majors appear only as upgrade paths. Langfuse works with any framework, so a card about observing,
scoring, or versioning with Langfuse belongs here whatever the application is built with; the concepts behind it
(evaluation theory, OpenTelemetry, guardrail design) live in their own files (see Related files).

**Version:** Langfuse server v4 (v4.99.0), Python SDK v5 (5.3.0), and JS/TS SDK v6 (6.2.0), checked 2026-12-15 against
the [Langfuse documentation](https://langfuse.com/docs) and the GitHub, PyPI, and npm releases.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
No subtree here goes deeper yet; `evaluator::judge` and `prompt::labels` are the likeliest to need it.

**Related files:**

- `langchain.md` — `topic::langchain::langsmith::*` owns LangSmith, and `topic::langchain::*` LangChain's callback
  system; this file keeps Langfuse's `CallbackHandler` for LangChain and LangGraph (`integration::langchain`,
  `integration::langgraph`) and the Langfuse-or-LangSmith choice (`concepts::vs-langsmith`)
- `ai.md` — `topic::ai::eval-ai::*` owns vendor-neutral evaluation theory (LLM-as-judge, faithfulness, regression
  evals), `topic::ai::sysdesign::*` LLM system design (observability, prompt versioning, feedback loops), and
  `topic::ai::llm-gateways` the gateway pattern; this file owns how Langfuse implements them
- `observability.md` — `topic::obs::otel::*` owns OpenTelemetry itself (spans, context, sampling, OTLP, the Collector);
  this file keeps Langfuse's OTLP endpoint, its `langfuse.*` attribute mapping, and the SDK's span processor and filter
- `claude-ai.md` — `topic::claude::observability::*` and `topic::claude::eval::*` own what to instrument, alert on, and
  evaluate in a Claude application; this file keeps the Langfuse side, including its Claude Code plugin and the tracing
  of the Claude Agent SDK (`integration::claude-*`)
- `mcp.md` — `topic::mcp::*` owns the Model Context Protocol itself, including `traceparent` in `_meta`; this file keeps
  Langfuse's own MCP servers (`api::mcp-server`, `api::docs-mcp`) and its tracing of MCP calls (`integration::mcp`)
- `ai-security.md` — `topic::aisec::*` owns attacks and vendor-neutral controls (guardrail design, redaction, log
  sanitization); this file keeps Langfuse's masking hooks (`security::*`) and the gateway's guardrails

---

## Table of Contents

- [Concepts and Platform](#concepts-and-platform)
- [Data Model](#data-model)
- [Trace Attributes](#trace-attributes)
- [Instrumentation](#instrumentation)
- [SDK Operations](#sdk-operations)
- [OpenTelemetry](#opentelemetry)
- [Integrations](#integrations)
- [Token Usage and Cost](#token-usage-and-cost)
- [Trace UI and Analysis](#trace-ui-and-analysis)
- [Dashboards, Metrics, and Alerts](#dashboards-metrics-and-alerts)
- [Scores and Feedback](#scores-and-feedback)
- [Evaluators](#evaluators)
- [Annotation](#annotation)
- [Datasets](#datasets)
- [Experiments](#experiments)
- [Prompt Management](#prompt-management)
- [Skill Management](#skill-management)
- [AI Gateway](#ai-gateway)
- [API, CLI, and Agent Access](#api-cli-and-agent-access)
- [Administration](#administration)
- [Security and Data Protection](#security-and-data-protection)
- [Self-Hosting](#self-hosting)
- [Versions and Upgrades](#versions-and-upgrades)
- [Troubleshooting](#troubleshooting)
- [Bloom's Guidance](#blooms-guidance)

---

## Concepts and Platform

```
topic::langfuse::concepts::what-is       # open-source AI engineering platform: tracing, evaluation, prompts, datasets, gateway; owned by ClickHouse since January 2026
topic::langfuse::concepts::loop          # the AI engineering loop: trace → monitor → build datasets → experiment → evaluate → deploy; its production and development halves
topic::langfuse::concepts::vs-apm        # LLM observability vs classic APM: inspect and evaluate content, quality, and cost per step; ops logs and metrics stay in another backend
topic::langfuse::concepts::vs-langsmith  # Langfuse vs LangSmith: MIT core and free self-hosting vs proprietary, framework independence vs LangChain coupling, usage pricing vs seats
topic::langfuse::concepts::hierarchy     # organization → project → traces, prompts, datasets, evaluators; what is shared inside a project and what is isolated between projects
topic::langfuse::concepts::editions      # MIT core vs the Enterprise features behind LANGFUSE_EE_LICENSE_KEY vs the Cloud plans (Hobby, Core, Pro, Enterprise)
topic::langfuse::concepts::cloud-regions # EU cloud.langfuse.com (the default), us., jp., hipaa.; accounts and data are separate, so a key works in one region only
topic::langfuse::concepts::lite          # langfuse-lite (beta): one process and one SQLite file, no Docker or account; pytest fixtures, push --to a real server; no prompts or dashboards
```

---

## Data Model

Langfuse calls every OpenTelemetry span an *observation*; `span` is also the name of one observation type.

```
topic::langfuse::data-model::observation        # observation: one step of the work, with input, output, timing, level, and metadata; the unit that is filtered, scored, and billed
topic::langfuse::data-model::trace              # trace: the observations that share a trace_id; in v4 a grouping key, not a record with fields of its own
topic::langfuse::data-model::session            # session: an optional group of traces, such as one conversation, joined by session_id
topic::langfuse::data-model::observations-first # v4's observations-first model: one wide table, trace attributes copied onto every observation, no joins at query time
topic::langfuse::data-model::root-observation   # the root observation stands for the trace: isRootObservation (logical root) vs parentObservationId (physical parent)
topic::langfuse::data-model::trace-io           # trace input and output are read from the root observation; set_current_trace_io and setTraceIO were removed in Python v5 / JS v6
topic::langfuse::data-model::types              # the 10 observation types: event, span, generation, agent, tool, chain, retriever, evaluator, embedding, guardrail
topic::langfuse::data-model::generation         # generation: model, model parameters, usage, cost, prompt link, completion start time; usage and cost exist only here and on embedding
topic::langfuse::data-model::choosing-type      # which type a step gets and what it changes: the agent graph, the Messages tab, filters, evaluator targets
topic::langfuse::data-model::messages           # messages: the conversation derived from generation input and output, deduplicated into threads; other types create none
topic::langfuse::data-model::immutability       # ingested observations are final: a re-sent id gives duplicates or last-processed-wins, never a merge; add scores instead of updating
topic::langfuse::data-model::ids                # W3C IDs: 32-hex trace ID, 16-hex observation ID; only the trace ID can be chosen
```

---

## Trace Attributes

Attributes that describe a whole request and are copied onto its observations.

```
topic::langfuse::attribute::propagate              # propagate_attributes() / propagateAttributes(): sets user, session, tags, metadata, version, trace name for observations created inside it
topic::langfuse::attribute::propagate-early        # only observations started inside the block get the attributes: wrap the root early, or filters and per-user cost miss the others
topic::langfuse::attribute::baggage                # as_baggage=True / asBaggage carries the attributes to other services in HTTP headers; sent on all outbound calls, so nothing sensitive
topic::langfuse::attribute::user-id                # user_id: the Users view, cost and usage per user, filtering one customer's traces
topic::langfuse::attribute::session-id             # session_id: US-ASCII under 200 characters, otherwise dropped; groups turns into a session replay
topic::langfuse::attribute::metadata               # metadata: key-value context (tenant, request ID, feature flag); nested objects become dotted paths, numeric comparison works
topic::langfuse::attribute::tags                   # tags: a small stable label set, 200 characters at most, fixed at tracing time
topic::langfuse::attribute::tags-vs-others         # tag vs metadata vs score: known label at run time, free key-value context, or a judgment added afterwards
topic::langfuse::attribute::environment            # LANGFUSE_TRACING_ENVIRONMENT (default "default"): lowercase, 40 characters at most, no langfuse prefix, can't be renamed or deleted
topic::langfuse::attribute::environment-vs-project # environments share prompts, datasets, and evaluators; separate projects isolate access but need syncing
topic::langfuse::attribute::release-vs-version     # release (LANGFUSE_RELEASE: the whole app's semver or commit) vs version (one named component's change)
topic::langfuse::attribute::level                  # level DEBUG, DEFAULT, WARNING, ERROR with status_message: marking failed steps and filtering on them
```

---

## Instrumentation

```
topic::langfuse::instrument::choose-path             # integration first, then @observe or a context manager, then manual observations, then raw OTel; when each fits
topic::langfuse::instrument::context-manager         # start_as_current_observation(name=, as_type=, model=): makes the observation current, nests children, ends it on exit
topic::langfuse::instrument::observe-decorator       # @observe(name=, as_type=, capture_input=, capture_output=): traces a function; LANGFUSE_OBSERVE_DECORATOR_IO_CAPTURE_ENABLED
topic::langfuse::instrument::manual                  # start_observation(): doesn't become the current context, needs an explicit .end(), children come from the object's own methods
topic::langfuse::instrument::js-functions            # JS/TS: startActiveObservation, observe, startObservation from @langfuse/tracing, and which of them end on their own
topic::langfuse::instrument::js-setup                # instrumentation.ts with NodeSDK and LangfuseSpanProcessor, imported before everything else
topic::langfuse::instrument::nesting                 # nesting follows the active OpenTelemetry context: a call inside another observation becomes its child
topic::langfuse::instrument::update                  # .update() on the object, update_current_span(), update_current_generation(); add output, usage, and level before the observation ends
topic::langfuse::instrument::generation-fields       # logging an LLM call by hand: as_type="generation", model, model_parameters, usage_details, cost_details
topic::langfuse::instrument::ttft                    # time to first token: completion_start_time / completionStartTime on a streamed generation
topic::langfuse::instrument::deterministic-id        # create_trace_id(seed=) / createTraceId(seed): the same external ID gives the same trace ID, so a later score finds its trace
topic::langfuse::instrument::current-ids             # get_current_trace_id(), get_current_observation_id(), getActiveTraceId(): return the ID to the client for feedback
topic::langfuse::instrument::distributed             # joining a trace started upstream: trace_context= / parentSpanContext, W3C traceparent between services
topic::langfuse::instrument::media                   # images, audio, and PDFs: base64 data URIs are extracted and uploaded, LangfuseMedia wraps files, external URLs stay links, own S3 bucket (Enterprise)
topic::langfuse::instrument::granularity             # one trace = one unit of work (a chat turn, an agent run); the conversation is the session; split very long agent runs
topic::langfuse::instrument::one-generation-per-call # one generation per model call, tool calls as its siblings under the agent; not one generation around the whole agent loop
topic::langfuse::instrument::naming                  # observation names work like an API: verb-first, low-cardinality, no model names or IDs, because filters and evaluator rules rely on them
topic::langfuse::instrument::meaningful-io           # root input and output readable as request and answer; raw payloads go into metadata
```

---

## SDK Operations

```
topic::langfuse::sdk::client            # Python: pip install langfuse, get_client() singleton, LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY, LANGFUSE_BASE_URL
topic::langfuse::sdk::js-packages       # JS packages: @langfuse/tracing, otel, client, browser, openai, langchain, vercel-ai-sdk; released together, keep one major version
topic::langfuse::sdk::auth-check        # auth_check(): verifies keys and host at setup time; a blocking call, so not for production paths
topic::langfuse::sdk::fail-safe         # tracing runs in the background and SDK errors are logged, never raised: an outage loses traces, not requests
topic::langfuse::sdk::batching          # export every 5 seconds or 512 spans: flush_at, flush_interval, LANGFUSE_FLUSH_AT, LANGFUSE_FLUSH_INTERVAL
topic::langfuse::sdk::flush             # flush() vs shutdown() at the end of a script or notebook; the atexit hook and when it doesn't run
topic::langfuse::sdk::js-flush          # JS: langfuseSpanProcessor.forceFlush() exports spans, LangfuseClient.flush() only scores; exportMode: "immediate"
topic::langfuse::sdk::serverless        # Lambda, Vercel, Workers: flush before the handler returns, after() on Vercel, immediate export
topic::langfuse::sdk::sampling          # sample_rate / LANGFUSE_SAMPLE_RATE: client-side, per trace; the scores of an unsampled trace are dropped too
topic::langfuse::sdk::span-filter       # the default export filter: Langfuse SDK spans, spans with gen_ai.* attributes, known LLM instrumentation scopes
topic::langfuse::sdk::custom-filter     # should_export_span / shouldExportSpan replaces the default filter: compose it with is_default_export_span
topic::langfuse::sdk::isolated-provider # a TracerProvider of its own (tracer_provider=, setLangfuseTracerProvider): separates export, but still shares the OTel context
topic::langfuse::sdk::multi-project     # sending to several projects from one process: per-request processors, routing by public key, what isn't routed (experimental)
topic::langfuse::sdk::threads           # context across thread pools: ThreadingInstrumentor().instrument(); multiprocessing needs its own setup
topic::langfuse::sdk::debug             # LANGFUSE_DEBUG=True or debug=True in Python, LANGFUSE_LOG_LEVEL in JS: seeing dropped and exported spans
topic::langfuse::sdk::disable           # tracing_enabled=False / LANGFUSE_TRACING_ENABLED: turn tracing off in tests without touching the code
topic::langfuse::sdk::custom-ca         # a self-hosted server with a private CA: OTEL_EXPORTER_OTLP_TRACES_CERTIFICATE for spans plus an httpx client for the API calls
```

---

## OpenTelemetry

The Langfuse side only: the protocol, SDKs, and Collector are `topic::obs::otel::*` cards.

```
topic::langfuse::otel::foundation           # the SDKs are built on OpenTelemetry: a Langfuse span processor on the global TracerProvider, so third-party spans join the trace
topic::langfuse::otel::endpoint             # OTLP endpoint /api/public/otel (/v1/traces): HTTP with protobuf or JSON, no gRPC
topic::langfuse::otel::headers              # Authorization: Bearer sk-lf-…, langfuse-project-id, x-langfuse-ingestion-version: 4 in OTEL_EXPORTER_OTLP_HEADERS
topic::langfuse::otel::signals              # traces only: metrics are accepted and discarded, logs have no endpoint, span links are ignored
topic::langfuse::otel::attributes           # langfuse.observation.type, .input, .output, .usage_details, langfuse.trace.name, user.id, session.id: setting Langfuse fields from any language
topic::langfuse::otel::mapping              # how spans are read: langfuse.* wins over gen_ai.* and other conventions; unmapped attributes land in metadata.attributes
topic::langfuse::otel::trace-attributes     # trace attributes must sit on every span: propagate_attributes, or baggage with a BaggageSpanProcessor
topic::langfuse::otel::instrumentation-libs # OpenLLMetry, OpenInference, OpenLIT, MLflow: instrumentation libraries whose spans Langfuse understands
topic::langfuse::otel::other-languages      # Java, Go, .NET: an OTLP/HTTP exporter plus the langfuse.* attributes, no Langfuse SDK
topic::langfuse::otel::collector            # sending through an OTel Collector with an otlphttp exporter; filtering there can drop the root span and break the trace
topic::langfuse::otel::shared-provider      # next to Sentry, Datadog, or Logfire: one global TracerProvider, every processor sees every span, the first tool to register wins
```

---

## Integrations

```
topic::langfuse::integration::openai            # drop-in import: from langfuse.openai import openai; observeOpenAI() in JS; captures model, usage, cost, and streaming
topic::langfuse::integration::openai-compatible # Ollama, vLLM, and other OpenAI-compatible servers through the same wrapper with another base_url
topic::langfuse::integration::anthropic         # the Anthropic SDK through an OpenTelemetry instrumentor (opentelemetry-instrumentation-anthropic)
topic::langfuse::integration::langchain         # CallbackHandler from langfuse.langchain in config={"callbacks": [handler]}; chains, tools, and retrievers become typed observations
topic::langfuse::integration::langgraph         # the same CallbackHandler on a compiled graph: nodes appear in the agent graph; several graphs joined in one trace
topic::langfuse::integration::litellm           # LiteLLM SDK and Proxy: callbacks: ["langfuse_otel"], LANGFUSE_OTEL_HOST; tracing every team that calls the proxy
topic::langfuse::integration::pydantic-ai       # Pydantic AI: Agent.instrument_all() emits OTel spans that the Langfuse processor exports
topic::langfuse::integration::vercel-ai         # Vercel AI SDK: @langfuse/vercel-ai-sdk for AI SDK 7, experimental_telemetry for v6
topic::langfuse::integration::spring-ai         # Spring AI: Micrometer tracing bridged to OpenTelemetry and exported over OTLP
topic::langfuse::integration::claude-code       # the Langfuse plugin for Claude Code: a Stop hook reads the session transcript and sends turns and tool calls
topic::langfuse::integration::claude-agent-sdk  # Claude Agent SDK: openinference-instrumentation-claude-agent-sdk next to the Langfuse client
topic::langfuse::integration::no-code           # Dify, Flowise, n8n: built-in Langfuse settings or nodes; what they trace without code
topic::langfuse::integration::mcp               # tracing MCP: separate client and server traces, or one linked trace by passing the W3C context in _meta
topic::langfuse::integration::guardrail-libs    # LLM Guard, NeMo Guardrails, Lakera: trace the check as a guardrail observation and score it; Langfuse monitors, the library blocks
```

---

## Token Usage and Cost

```
topic::langfuse::cost::usage-details      # usage_details per usage type (input, output, cached, reasoning, audio): buckets must not overlap, keys must match the model definition
topic::langfuse::cost::cost-details       # cost_details in USD per usage type; an ingested cost always wins over an inferred one
topic::langfuse::cost::inferred           # inferred cost = usage × the matching model's prices; no usage sent means no cost, because Langfuse no longer tokenizes
topic::langfuse::cost::model-definition   # custom model definitions: a regex on the model name, a start date, prices per usage type; for fine-tuned or self-hosted models
topic::langfuse::cost::model-precedence   # project over organization over Langfuse's defaults, then the latest start date
topic::langfuse::cost::pricing-tiers      # pricing tiers: conditions on usage, model parameters, or metadata, checked by priority (long-context or batch prices)
topic::langfuse::cost::fixed-at-ingestion # cost is computed once at ingestion: a corrected price changes new data only
topic::langfuse::cost::optimize           # lowering agent cost: quality criteria first, then cheaper model, lower effort, caching, shorter context, each tested on a dataset
```

---

## Trace UI and Analysis

```
topic::langfuse::ui::trace-view         # the trace tree: input, output, latency, and cost per step; find the first wrong step, then read its input
topic::langfuse::ui::timeline           # the timeline view: serial calls that could be parallel, and the step that eats the latency
topic::langfuse::ui::agent-graph        # the agent graph, aggregated or expanded: appears with agent, tool, or similar types, or with LangGraph
topic::langfuse::ui::messages-tab       # the Messages tab: the deduplicated conversation with its threads; limits for very long traces
topic::langfuse::ui::sessions-users     # the Sessions view (replay of a conversation) and the Users view (activity and cost per user)
topic::langfuse::ui::observations-table # the Observations table opens with Is Root Observation = true, one row per trace; clear it to search inner steps
topic::langfuse::ui::filter-bar         # filter syntax: level:ERROR, latency:>2, name:*x*, -environment:production, tags:(a AND b), metadata.region:eu, scores.x:>0.8
topic::langfuse::ui::full-text          # full-text search in input and output: whole words, from a ClickHouse token index; the matches operator in the API
topic::langfuse::ui::saved-views        # saved views: shared filters and columns; the Table and Chart toggle on the same filter
topic::langfuse::ui::pulse              # the Pulse strip: spikes in count, cost, and p95 latency above the table
topic::langfuse::ui::topics             # Topics: summaries → embeddings → clusters, per facet (intent, sentiment, outcome, issues); finds patterns nobody defined
topic::langfuse::ui::topics-maps        # live map (new traces, updated daily) vs snapshot (one time window); sample size, unassigned traces, cost per facet result
topic::langfuse::ui::comments           # comments and @mentions on traces, observations, sessions, and prompts: reviewing a failure together
topic::langfuse::ui::corrections        # corrections: one better output per trace or observation, shown as a diff; a source of expected outputs
topic::langfuse::ui::web-callouts       # web callouts: a manual POST of IDs from the UI to your own endpoint, 5-second timeout, no retries
topic::langfuse::ui::share              # get_trace_url(), public trace links, and the leak risk of sharing raw prompts
topic::langfuse::ui::batch-actions      # batch actions on selected rows: add to a dataset or a queue, run evaluators, delete
topic::langfuse::ui::error-analysis     # error analysis: sample traces, open notes on the first failure, cluster into categories, label and count, then fix or build an evaluator
```

---

## Dashboards, Metrics, and Alerts

```
topic::langfuse::metrics::dashboards    # custom dashboards: widgets over observations and scores by model, user, environment, version; clone a managed one to edit it
topic::langfuse::metrics::formulas      # several queries (A–E) combined in a formula such as (B / A) * 100: error rate, cost per successful run
topic::langfuse::metrics::cardinality   # high-cardinality dimensions (user ID, session ID) only in top-N queries; metadata filters, but can't group
topic::langfuse::metrics::api           # Metrics API v2, GET /api/public/v2/metrics: view, dimensions, measures, filters, time range; 100 rows by default, 1,000 at most
topic::langfuse::metrics::what-to-track # goal metrics, guardrail metrics, operational metrics (volume, latency, cost); few enough to act on
topic::langfuse::alert::conditions      # an alert: data source (observations, scores, billable units), filter, window, operator, warning and alert thresholds
topic::langfuse::alert::states          # severities UNKNOWN, OK, WARNING, ALERT, NO_DATA, PAUSED, and which transitions notify
topic::langfuse::alert::noise           # renotify off by default; the no-data modes: notify, silence, keep the previous severity
topic::langfuse::alert::automations     # automations to Slack, PagerDuty, a signed webhook, or GitHub Actions; admins create them, members attach them to alerts
topic::langfuse::alert::quality         # alerting on evaluator scores: a drop in quality found without a deploy or an error
```

---

## Scores and Feedback

```
topic::langfuse::score::what-is           # a score: the one object every evaluation result becomes, whether from a judge, code, a person, or a user
topic::langfuse::score::data-types        # NUMERIC, CATEGORICAL, BOOLEAN (0 or 1), TEXT (1–500 characters, no analytics or experiments)
topic::langfuse::score::targets           # a score belongs to exactly one trace, observation, session, or dataset run; which level to choose
topic::langfuse::score::source            # source API, EVAL, or ANNOTATION: filtering human against automated scores of the same name
topic::langfuse::score::config            # score config: fixed name, type, range, or categories; immutable, only archived; required for annotation
topic::langfuse::score::create            # create_score(), span.score(), score_trace(), langfuse.score.create() in JS; a score can arrive before its trace
topic::langfuse::score::type-inference    # the data type inferred from the value, and the rejected mismatches: true as BOOLEAN, 0.9 as TEXT
topic::langfuse::score::idempotency       # score_id as an idempotency key: overwrites only when ID, name, and date all match, otherwise a duplicate
topic::langfuse::score::browser           # LangfuseBrowserClient with a scores-ingestion-only key: feedback sent from the front end without exposing the secret key
topic::langfuse::score::explicit-feedback # thumbs, stars, comments: unambiguous but rare, and skewed to strong reactions
topic::langfuse::score::implicit-feedback # behavior, conversation, and outcome signals: regenerate, copy, edit, rephrase, ask for a human; high coverage, needs interpretation
topic::langfuse::score::analytics         # Score Analytics: one score over time, or two compared in a heatmap or confusion matrix; matched vs all data
topic::langfuse::score::agreement         # agreement between two scorers: Pearson and Spearman, MAE and RMSE, Cohen's kappa, F1; which fits which data type
```

---

## Evaluators

An *evaluator* is the reusable scoring definition; a *rule* decides what it runs on.

```
topic::langfuse::evaluator::online-vs-offline # production traffic (a trend, no expected output) vs experiments (a comparison on fixed cases)
topic::langfuse::evaluator::rule              # a rule: filter + sampling rate + one or more evaluators; the evaluator itself is versioned and reused
topic::langfuse::evaluator::scope             # trace scope vs observation scope, fixed after creation: judging the whole run or one step such as retrieval
topic::langfuse::evaluator::idle-time         # a trace rule fires once the trace is quiet: 10 minutes by default, 60–3,600 seconds per project
topic::langfuse::evaluator::filter-match      # filters must all match on one observation, so tags and user IDs have to be propagated to it
topic::langfuse::evaluator::backfill          # batch evaluation: running an evaluator over past observations
topic::langfuse::evaluator::choose-kind       # code when the answer can be computed, a decision model for known options at volume, an LLM judge when the reason matters
topic::langfuse::evaluator::what-to-evaluate  # write evaluators for failures seen in traces, plus hard constraints from day one; catalog metrics only as a start
topic::langfuse::evaluator::judge             # LLM-as-a-judge: prompt with {{variables}}, a model with structured output, a score plus reasoning; managed templates
topic::langfuse::evaluator::judge-mapping     # mapping variables to input, output, expected output, or metadata with JSONPath, and to message threads ($[-1:].messages)
topic::langfuse::evaluator::judge-model       # the project's default evaluation model vs a dedicated one; runs through an LLM connection and costs tokens
topic::langfuse::evaluator::judge-prompt      # one narrow criterion per judge, binary or few categories with definitions and examples; no "God evaluator" on a 1–10 scale
topic::langfuse::evaluator::judge-calibration # checking a judge against human labels with Score Analytics before trusting its trend
topic::langfuse::evaluator::judge-execution   # every run is a trace in environment langfuse-llm-as-a-judge; statuses Pending, Delayed, Completed, Error, and the retries
topic::langfuse::evaluator::decision-model    # decision-model evaluators: typed choice, score, or yes/no questions; cheap enough for every trace, no reasoning text
topic::langfuse::evaluator::code              # code evaluators: evaluate(ctx) in Python or TypeScript returning EvaluationResult; ctx.observation, ctx.experiment, ctx.trace.threads
topic::langfuse::evaluator::code-limits       # the code sandbox: no third-party packages, no network; move such checks to the SDK or an external pipeline
topic::langfuse::evaluator::external-pipeline # your own pipeline: fetch observations through the API, evaluate, write scores back
```

---

## Annotation

```
topic::langfuse::annotation::manual       # scoring by hand in the UI on a trace, observation, or session, with a score config
topic::langfuse::annotation::queues       # annotation queues: score configs, bulk add, assigned reviewers, keyboard-driven work, API access
topic::langfuse::annotation::ground-truth # what human labels are for: calibrating judges, expected outputs, a failure taxonomy
topic::langfuse::annotation::sampling     # what to send to people: low scores, negative feedback, judge disagreement, and a random share
```

---

## Datasets

```
topic::langfuse::dataset::item            # dataset item: input, expectedOutput, metadata, sourceTraceId and sourceObservationId, status ACTIVE or ARCHIVED
topic::langfuse::dataset::create          # create_dataset(), create_dataset_item() (an upsert on id), CSV import, the UI; folders with / in the name
topic::langfuse::dataset::from-production # turning a failed trace into a test case: "Add to dataset", then a person corrects the expected output
topic::langfuse::dataset::batch-mapping   # adding many observations at once: whole fields, JSONPath, or custom objects mapped to item fields
topic::langfuse::dataset::versioning      # every change makes a timestamp version: get_dataset(version=) and experiments on a past state for a fair comparison
topic::langfuse::dataset::schema          # JSON Schema on input and expectedOutput: invalid items are rejected with the validation error
topic::langfuse::dataset::media           # items with images or PDFs: LangfuseMediaReference with fetch_bytes(); SDK experiments only
topic::langfuse::dataset::design          # one goal per dataset, 15–30 rows to start, slices that cover real inputs, end-to-end vs step-level items
topic::langfuse::dataset::synthetic       # synthetic items: filling gaps before production data exists, and why people should review them
```

---

## Experiments

In the API an experiment is still called a *dataset run*.

```
topic::langfuse::experiment::model             # an experiment: the task runs once per item, giving one trace per item with its scores
topic::langfuse::experiment::run-experiment    # run_experiment(name=, data=, task=, evaluators=, run_evaluators=, max_concurrency=) and langfuse.experiment.run() in JS
topic::langfuse::experiment::local-vs-hosted   # local data vs dataset.run_experiment() on a Langfuse dataset: what is stored and what can be compared in the UI
topic::langfuse::experiment::item-evaluators   # item-level evaluators: input, output, expected_output → Evaluation(name, value, comment)
topic::langfuse::experiment::run-evaluators    # run-level evaluators: item_results → one aggregate such as average accuracy, attached to the run
topic::langfuse::experiment::error-isolation   # a failing task or evaluator doesn't stop the run: check for missing scores before reading an average
topic::langfuse::experiment::metric-libs       # Ragas metrics and autoevals (create_evaluator_from_autoevals) as evaluator functions
topic::langfuse::experiment::prompt-experiment # experiments from the UI: a prompt version and a model over a dataset, no code; prompt variables must match the item's input keys
topic::langfuse::experiment::remote            # a webhook that lets the UI start your SDK experiment: answer 2xx at once, run in the background
topic::langfuse::experiment::otel              # experiments without an SDK: langfuse.experiment.* attributes on OTel spans
topic::langfuse::experiment::compare           # comparing runs with a baseline: the same dataset version and evaluators, score, cost, and latency deltas, side-by-side outputs
topic::langfuse::experiment::average-trap      # a better average can hide a regression on a critical case: read the items that got worse
topic::langfuse::experiment::ci-action         # langfuse/experiment-action in GitHub Actions: experiment(context), context.run_experiment(), a pull request comment with the results
topic::langfuse::experiment::ci-gate           # failing the build: RegressionError, should_fail_on_regression, a threshold vs "no approved pass may regress"
topic::langfuse::experiment::ci-baseline       # an approved baseline file in the repo: dataset version, evaluator version, a verdict per case, changed only by review
```

---

## Prompt Management

```
topic::langfuse::prompt::why               # prompts outside the code: change and roll back without a deploy, non-engineers edit, metrics per version; against keeping them in Git
topic::langfuse::prompt::types             # text prompt (a string) vs chat prompt (a list of messages); the type can't change later
topic::langfuse::prompt::versions          # immutable versions with a number, a commit message, and a diff
topic::langfuse::prompt::labels            # labels are movable pointers to a version: production is fetched by default, latest is set automatically, custom ones for staging or tenants
topic::langfuse::prompt::deploy-rollback   # deploying = moving the production label, rolling back = moving it to the old version; CI stays out of it
topic::langfuse::prompt::missing-label     # a label that doesn't exist gives 404: no silent fallback to another version
topic::langfuse::prompt::protected-labels  # protected labels: only admins and owners can move production (Teams add-on or Enterprise)
topic::langfuse::prompt::create            # create_prompt(name=, type=, prompt=, labels=, config=): the same name adds a version
topic::langfuse::prompt::fetch             # get_prompt(name, label=, version=, type=) and .compile(var=value)
topic::langfuse::prompt::variables         # {{variable}} syntax filled by compile(); Jinja or Liquid templates compiled by your own code
topic::langfuse::prompt::placeholders      # message placeholders in chat prompts: inserting the chat history or examples at a fixed position
topic::langfuse::prompt::composability     # @@@langfusePrompt:name=X|label=production@@@: shared snippets resolved when the prompt is fetched; only text prompts can be referenced
topic::langfuse::prompt::config            # config JSON versioned with the prompt: model, temperature, response_format, tools
topic::langfuse::prompt::client-cache      # SDK cache: 60-second TTL, stale-while-revalidate (two fetches until a change shows), cache_ttl_seconds=0 in development
topic::langfuse::prompt::availability      # surviving an outage: fallback= prompt, prefetch at startup; the fallback is marked and not linked to a version
topic::langfuse::prompt::link-generation   # linking the prompt to its generation (prompt= / langfuse_prompt=, metadata in LangChain): scores, cost, latency per version
topic::langfuse::prompt::ab-test           # A/B test: labels prod-a and prod-b, a random pick per request, compared by score and cost
topic::langfuse::prompt::webhooks          # webhooks on created, updated, deleted with an HMAC x-langfuse-signature; Slack messages
topic::langfuse::prompt::github            # GitHub: repository_dispatch to start CI on a prompt change, or a one-way sync of prompts to a repo
topic::langfuse::prompt::organize          # folders from / in the name, tags, search, and who may edit
topic::langfuse::prompt::playground        # the playground: prompts and models side by side, variables, tools, structured output; save as a prompt version
topic::langfuse::prompt::playground-replay # opening a generation from a trace in the playground to reproduce and fix a bad answer
```

---

## Skill Management

Versioned Agent Skills stored in Langfuse. What a skill is belongs to the agent's own file (`topic::claude::*` for Claude).

```
topic::langfuse::skill::concept        # a stored skill: SKILL.md plus supporting files, versioned as one set; when a skill fits better than a prompt
topic::langfuse::skill::labels         # production and staging labels on skill versions: promote and roll back as with prompts
topic::langfuse::skill::cli            # langfuse skills push ./x --label staging, installing into a folder, and the langfuse-skills.lock file
topic::langfuse::skill::runtime-load   # progressive loading at run time: list the manifest, fetch SKILL.md when chosen, other files on demand
topic::langfuse::skill::tracing        # langfuse.observation.skills_available and traced file reads: which versions the model could use, and which it used
topic::langfuse::skill::limits         # limits: 200 text files and 1,000,000 bytes per version, relative paths, lowercase-hyphen names
topic::langfuse::skill::vs-agent-skill # Skill Management vs the Langfuse Agent Skill (langfuse/skills), which teaches coding agents to use Langfuse
```

---

## AI Gateway

An optional proxy between applications and model providers. The gateway pattern itself is `topic::ai::llm-gateways`.

```
topic::langfuse::gateway::what-is           # one endpoint for keys, budgets, routing, guardrails, and tracing; what it adds over SDK tracing and what it costs (a hop, a dependency)
topic::langfuse::gateway::endpoints         # /openai/v1/responses, chat/completions, embeddings and /anthropic/v1/messages: the client changes its base URL; no conversion between formats
topic::langfuse::gateway::model-ids         # model IDs: connection:model for one provider connection, route:slug for a virtual model
topic::langfuse::gateway::keys              # provider key (stays in the gateway) vs user key vs service account key; revoking one client without rotating the provider key
topic::langfuse::gateway::access-policies   # model access policies: patterns such as route:* per group or key
topic::langfuse::gateway::fallbacks         # virtual model steps: the next step runs on 401, 402, 403, 408, 429, 5xx, or a timeout, not on 400, 404, 422
topic::langfuse::gateway::load-balancing    # weights within a step, pinned to the session ID so prompt caching stays warm
topic::langfuse::gateway::budgets           # budgets per key, user, group, or organization; daily to monthly; the first one reached blocks; models need a price
topic::langfuse::gateway::guardrails        # guardrail actions Block, Redact, Log and scopes last turn, entire input, output; built-in patterns or external providers
topic::langfuse::gateway::guardrail-failure # enforcing guardrails fail closed: 400 guardrail_blocked, and what an unreadable payload does
topic::langfuse::gateway::ingestion-modes   # FULL (content), USAGE (tokens and cost only, the default), NONE (self-hosted only)
topic::langfuse::gateway::join-trace        # traceparent joins the gateway's generation to the app's trace; langfuse-user-id and langfuse-session-id headers; avoiding double generations
topic::langfuse::gateway::self-host         # the langfuse/ai-gateway service: LANGFUSE_AI_GATEWAY_* settings, LANGFUSE_AI_GATEWAY_DEPLOYED on web, its own public host
```

---

## API, CLI, and Agent Access

```
topic::langfuse::api::auth             # /api/public with Authorization: Bearer sk-lf-… and langfuse-project-id; project, organization, and instance API groups
topic::langfuse::api::observations     # Observations API v2: fields=core,basic,usage, cursor pagination, fromStartTime and toStartTime always set; no get-by-ID
topic::langfuse::api::scores           # Scores API v3: reading scores by trace, name, source; batch create with accepted and rejected counts
topic::langfuse::api::via-sdk          # langfuse.api.observations.get_many, api.scores.get_many, api.metrics, and async_api: typed access to the same endpoints
topic::langfuse::api::removed          # what is gone on v4: /ingestion (except score-create), /traces, /sessions, the v1 reads; what replaces each
topic::langfuse::api::freshness        # new data is queryable in about 15–30 seconds, or 10–15 minutes without x-langfuse-ingestion-version: 4: wait before reading back
topic::langfuse::api::limits           # 5 MB per request, rate limits per organization and resource; prompt fetches aren't limited; 429 and backoff
topic::langfuse::api::cli              # npx @langfuse/cli api <resource> <action>: traces, prompts, datasets, scores from a terminal or a coding agent
topic::langfuse::api::mcp-server       # the Langfuse MCP server at /api/public/mcp: read and write tools on project data; a read-only key limits it
topic::langfuse::api::docs-mcp         # the docs MCP server https://langfuse.com/api/mcp: searches the documentation, no key
topic::langfuse::api::halo             # Halo, the in-app assistant: questions about traces, proposed changes that need approval; its own model settings when self-hosted
topic::langfuse::api::ui-export        # exports from the tables: CSV or JSON of the filtered rows with every column, for a one-off analysis or fine-tuning data
topic::langfuse::api::blob-export      # scheduled export to S3, GCS, or Azure in Parquet, CSV, or JSONL: the warehouse path
topic::langfuse::api::analytics-export # PostHog and Mixpanel integrations: LLM metrics next to product analytics
```

---

## Administration

```
topic::langfuse::admin::roles           # Owner, Admin, Member, Viewer, None: who can change prompts, keys, members, and labels
topic::langfuse::admin::project-roles   # a project role replaces the organization role on that project: None plus a project role = access to one project only
topic::langfuse::admin::groups          # groups, local or synced by SCIM: their roles only add access and never reduce it
topic::langfuse::admin::api-keys        # keys belong to a project, not a person: pk-lf-… and sk-lf-…, the secret shown once, optional expiry
topic::langfuse::admin::key-permissions # key presets Developer, Application, Viewer (read-only), Scores ingestion: the least privilege for an app or an agent
topic::langfuse::admin::org-keys        # organization API keys: all projects of the organization, project chosen by header; provisioning projects and members
topic::langfuse::admin::sso             # SSO through OIDC providers, enforced SSO per domain, what the free self-hosted version includes
topic::langfuse::admin::scim            # SCIM /api/public/scim: users and groups provisioned from Okta or Entra ID
topic::langfuse::admin::llm-connections # LLM connections: provider keys for the playground, judges, and Topics; a project one overrides the organization's; no effect on trace prices
topic::langfuse::admin::billable-units  # billable units = traces + observations + scores + facet results: estimating a bill from observations per trace
topic::langfuse::admin::reduce-bill     # cutting the bill: fewer observations per trace, span filters, sampling, evaluator sampling
topic::langfuse::admin::spend-alerts    # spend alerts: an email when the organization's Langfuse bill crosses a threshold; not a cap, not model cost
```

---

## Security and Data Protection

```
topic::langfuse::security::mask-otel-spans # mask_otel_spans: masking at export, third-party spans included; returns patches, synchronous, so keep it fast
topic::langfuse::security::mask-legacy     # the older mask function: only data set through the Langfuse SDK; in JS, mask on LangfuseSpanProcessor
topic::langfuse::security::server-masking  # server-side masking on ingestion through a callback (Enterprise, self-hosted): a safety net behind client masking
topic::langfuse::security::content-off     # tracing without content: capture_input=False, the gateway's USAGE mode, and what evaluation loses
topic::langfuse::security::retention       # data retention per project, 3 days at least: what it deletes and what stays (dataset items, audit logs)
topic::langfuse::security::access-window   # retention vs the Cloud plan's data access window (30 days, 90 days, 3 years): hidden isn't deleted
topic::langfuse::security::deletion        # deleting traces, a user's data, or a project: asynchronous, limited per day, a GDPR erasure request
topic::langfuse::security::audit-logs      # audit logs (Enterprise): who changed what, before and after, with export
topic::langfuse::security::encryption      # ENCRYPTION_KEY for stored provider keys, SALT for hashed API keys, TLS ended at a load balancer or a mesh
topic::langfuse::security::outbound        # limiting where user-set URLs may go: LANGFUSE_LLM_CONNECTION_ALLOWED_HOSTS, blocked private IPs, webhook and blob allowlists (SSRF)
topic::langfuse::security::hardening       # hardening a self-hosted server: no open sign-up, enforced SSO, no public sharing, limited organization creators, FIPS images
topic::langfuse::security::telemetry       # what a self-hosted server reports to Langfuse: aggregated usage, never traces or prompts
```

---

## Self-Hosting

```
topic::langfuse::selfhost::architecture         # Web and Worker containers with Postgres, ClickHouse, Redis, and blob storage: what each one holds
topic::langfuse::selfhost::ingestion-path       # Web writes the batch to blob storage → a reference in Redis → Worker → ClickHouse: why a ClickHouse outage loses nothing
topic::langfuse::selfhost::web-worker           # langfuse/langfuse (UI and API, port 3000) vs langfuse/langfuse-worker (ingestion, evaluations, exports)
topic::langfuse::selfhost::clickhouse           # ClickHouse: 25.12 or later for v4, the events tables, grants, UTC, disk growth and TTLs
topic::langfuse::selfhost::postgres             # Postgres 15+: users, projects, prompts, datasets, settings; transactional data only
topic::langfuse::selfhost::redis                # Redis 7+ or Valkey 8+: queue and cache; maxmemory-policy=noeviction, or jobs disappear
topic::langfuse::selfhost::blob-storage         # S3, GCS, Azure, or MinIO: raw events, media, exports; LANGFUSE_S3_EVENT_UPLOAD_* and LANGFUSE_S3_MEDIA_UPLOAD_*
topic::langfuse::selfhost::compose              # Docker Compose: seven services on one machine for local use or a test VM; no high availability, no backups
topic::langfuse::selfhost::helm                 # the langfuse-k8s Helm chart: bundled or external stores, cert-manager and the ClickHouse operator first (chart v2)
topic::langfuse::selfhost::terraform            # the Terraform modules for AWS, Azure, and GCP: managed stores around a Kubernetes deployment
topic::langfuse::selfhost::required-config      # DATABASE_URL, NEXTAUTH_URL, NEXTAUTH_SECRET, SALT, ENCRYPTION_KEY, the CLICKHOUSE_*, REDIS_*, and S3 settings; the same on Web and Worker
topic::langfuse::selfhost::headless-init        # LANGFUSE_INIT_ORG_ID, _PROJECT_ID, _PROJECT_PUBLIC_KEY, _USER_EMAIL: a ready project and keys at first start, for CI and demos
topic::langfuse::selfhost::health               # /api/public/health and /api/public/ready on Web, /api/health on the Worker: liveness vs readiness
topic::langfuse::selfhost::scaling              # 2 CPU and 4 GiB per container at least, two Web replicas; Workers scale on queue depth (langfuse.queue.ingestion.depth) or CPU
topic::langfuse::selfhost::split-ingestion      # separate Web deployments for ingestion and for the UI, so a traffic burst doesn't slow the users
topic::langfuse::selfhost::caching              # API key and prompt caches in Redis: 300 seconds by default, LANGFUSE_CACHE_PROMPT_ENABLED, LANGFUSE_CACHE_API_KEY_TTL_SECONDS
topic::langfuse::selfhost::code-eval-dispatcher # LANGFUSE_CODE_EVAL_DISPATCHER: aws-lambda, external, or insecure-local; where untrusted evaluator code runs
topic::langfuse::selfhost::network              # egress it needs: LLM providers from Web and Worker; running without internet access
topic::langfuse::selfhost::backups              # what to back up: Postgres, ClickHouse volumes, blob storage; why Redis isn't on the list
topic::langfuse::selfhost::monitoring           # observing Langfuse itself: its own OpenTelemetry traces, queue depth metrics through StatsD or CloudWatch, ClickHouse disk
topic::langfuse::selfhost::one-or-many          # one instance with projects and roles vs one per team: the recommended shape and when isolation wins
```

---

## Versions and Upgrades

```
topic::langfuse::upgrade::lifecycle             # semantic versioning of the server: infrastructure and API removals are major; Cloud runs ahead of self-hosted releases
topic::langfuse::upgrade::compatibility         # a server major supports the current and the previous SDK major; Python v5 and JS v6 need server v4.59.0 or later
topic::langfuse::upgrade::background-migrations # background migrations: run by the Worker after an upgrade, must finish before the next major; where to see a failed one
topic::langfuse::upgrade::v4-why                # why v4 changed the model: joins between traces and observations in v3 vs one immutable events table
topic::langfuse::upgrade::v4-steps              # v3 → v4: latest v3 and finished migrations, ClickHouse 25.12, backups, then the server, then the cutover
topic::langfuse::upgrade::v4-write-modes        # LANGFUSE_MIGRATION_V4_WRITE_MODE = legacy, dual, or events_only (the default): what each writes and which SDKs it accepts
topic::langfuse::upgrade::v4-backfill           # historic data: the automatic backfill (about 3× disk) or letting retention replace the old tables
topic::langfuse::upgrade::v4-rollback           # no automatic way back to v3: Postgres schemas stay compatible up to v4.82.0, later only a backup helps
topic::langfuse::upgrade::v4-consumers          # what breaks at the cutover: trace evaluators, export sources, removed API endpoints, old SDKs
topic::langfuse::upgrade::python-v3-to-v4       # Python v3 → v4: update_current_trace() becomes propagate_attributes(); only LLM spans are exported by default
topic::langfuse::upgrade::python-v4-to-v5       # Python v4 → v5: Python 3.11, openai 1.0, langchain-core 1; deprecated calls removed; api.scores.create takes a list
topic::langfuse::upgrade::js-v5-to-v6           # JS v5 → v6: Node.js 22, @langchain/core 1; LangfuseClient aliases such as getPrompt() and item.link() removed
```

---

## Troubleshooting

Symptoms with several possible causes. A card on one mechanism takes that mechanism's tag.

```
topic::langfuse::troubleshoot::no-traces        # no traces at all: wrong region or host, keys set after the import, no flush, another tool's TracerProvider, sampling
topic::langfuse::troubleshoot::empty-io         # empty trace input or output: not set on the root observation, capture turned off, root filtered out, unmapped OTel attributes
topic::langfuse::troubleshoot::broken-tree      # orphaned or split traces: a filtered parent, lost context in threads or async code, two providers
topic::langfuse::troubleshoot::unwanted-spans   # HTTP and database spans in LLM traces: a filter that exports everything, gen_ai.* on the wrong spans
topic::langfuse::troubleshoot::missing-cost     # no cost: type isn't generation, no usage, a model name without a match, usage keys that differ, streaming without usage
topic::langfuse::troubleshoot::double-count     # doubled generations or cost: two instrumentations for one call, SDK plus gateway, re-sent IDs
topic::langfuse::troubleshoot::evaluator-silent # an evaluator gives no scores: filters, attributes not propagated, low sampling, old SDK or endpoint, a broken LLM connection
topic::langfuse::troubleshoot::no-messages      # an empty Messages tab: no generation, input on the parent only, an unsupported format, too many observations
topic::langfuse::troubleshoot::stale-prompt     # an old prompt in production: the SDK cache, the label that wasn't moved, the fallback in use
topic::langfuse::troubleshoot::late-data        # traces arrive minutes late: an old SDK, the missing ingestion header, Worker queue backlog
topic::langfuse::troubleshoot::selfhost-errors  # self-hosted failures: heap out of memory, 502 and 504, Redis eviction, ClickHouse time zone, failed migrations
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Langfuse

Decks for Langfuse collect at `bloom::remember` (which environment variable sets the host, which label `get_prompt`
fetches) because the surface is an API with many names. The gap is at `bloom::apply` and `bloom::analyze`. Working with
Langfuse means instrumenting an agent so that its trace can be read, turning a production failure into a dataset item, and
gating a pull request on an experiment; and it means reading what is missing: traces that never arrive from a Lambda, a
generation without cost, an evaluator that stays silent because `user_id` was never propagated. Two areas go shallow most
often. One is the observations-first model: engineers learn "trace" and "span" and can't say why a trace attribute has to
sit on every observation. The other is evaluation validity: a judge nobody checked against human labels, or a better
average that hides a broken critical case. `bloom::evaluate` lives in the choices: code evaluator, decision model, or
LLM judge; environments or separate projects; SDK, OpenTelemetry, or gateway tracing; prompts in Langfuse or in Git;
Cloud or self-hosted.

| Level               | Example card type                                                                                                            |
|---------------------|------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which prompt version does `get_prompt("name")` return when no label and no version are given?                                |
| `bloom::understand` | Why does Langfuse v4 copy `user_id` and `session_id` onto every observation instead of storing them on the trace?            |
| `bloom::apply`      | Trace an agent run with one model call and one tool call so that the generation and the tool are siblings under the agent    |
| `bloom::analyze`    | An evaluator rule that filters on `tags` gives no scores, but the traces show the tag. List the causes and how to check each |
| `bloom::evaluate`   | Every support chat needs a "was it resolved?" check. Choose between a code evaluator, a decision model, and an LLM judge     |
