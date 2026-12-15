# Claude Ecosystem Tag Taxonomy

Tag taxonomy for the full Claude and Anthropic ecosystem, following the
`topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::claude` — all Claude knowledge lives under this single root.
Search with `tag:topic::claude*` to find every card in the ecosystem.

**Scope:** Anthropic's models, products, and platform: the Claude apps and their administration, model selection,
prompting, structured output, context engineering, the Messages API and its features, tool use, RAG on Claude, how
Claude products use MCP, agent architecture, the Agent SDK, Managed Agents, Claude Code, Agent Skills, evaluation,
production operations (observability, incident response, reliability, scale, releases), security, governance, safety,
deployment platforms, solution delivery, and the Claude Certification Program itself. One fact, one home: if a fact is
specific to Anthropic's models, products, API, or protocol, or to running an application built on them, it lives here;
if it would be equally true for any LLM vendor, it belongs in `ai.md`; the MCP protocol itself is in `mcp.md`.

**Version:** facts reflect the documentation as of 2026-10-02; the model lineup was re-checked on 2026-12-03: current
models are Fable 5.2, Opus 5.5, Sonnet 5.5, and Haiku 5.5. Sources: `platform.claude.com/docs` (models, Messages API,
tools, caching, thinking, Managed Agents, admin, prompting, evals), `code.claude.com/docs` (Claude Code and the Agent
SDK), `claude.com/docs` and `support.claude.com` (claude.ai, Cowork, connectors, Claude Tag, M365, Team/Enterprise
admin), Anthropic Academy, and the Claude Certification exam guides (checked 2026-12-03, including the revisions
effective 2026-12-07). The platform moves weekly: write version-sensitive cards (`models::*`,
`tools::tool-choice::new-models`) with the date in the Extra field, and re-verify them before relying on them.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Claude Code, the API, and tools justify a third level; most areas stay at two.

**Related files:**

- `ai.md` — `topic::ai::*` owns vendor-neutral LLM, ML, and agent theory in depth (transformer, sampling, RAG,
  agents, evaluation metrics, red teaming); `claude::genai::*`, `claude::rag::*`, and `claude::eval::*` here are
  summaries applied to Claude applications
- `observability.md` — `topic::obs::*` owns tracing, sampling, metrics, and alerting mechanics (OTel spans, head vs
  tail sampling, Alertmanager, Grafana alerting); `claude::observability::*` here keeps what to instrument and alert on
  in a Claude application
- `mcp.md` — `topic::mcp::*` owns the Model Context Protocol (architecture, primitives, transports, authorization,
  security, ecosystem); this file keeps how Claude products use it: Claude Code `code::mcp::*`, connectors, the
  Messages API MCP connector, Agent SDK in-process servers, Managed Agents vaults
- `pydantic-ai.md` — `topic::pydantic-ai::*` owns the PydanticAI agent framework
- `langgraph.md` — `topic::langgraph::*` owns the LangGraph agent framework
- `ollama.md` — `topic::ollama::*` owns Ollama's Anthropic-compatible `/v1/messages` endpoint and
  `ollama launch claude`; `code::llm-gateway` here keeps Claude Code's `ANTHROPIC_BASE_URL` setting
- `langfuse.md` — `topic::langfuse::*` owns Langfuse, including its Claude Code plugin and its tracing of the Claude
  Agent SDK; this file keeps Claude Code's own hooks, plugins, and telemetry, and what to instrument and evaluate in a
  Claude application (`claude::observability::*`, `claude::eval::*`)

---

## Table of Contents

- [Certification Program](#certification-program)
- [LLM Foundations](#llm-foundations)
- [AI Fluency — The 4D Framework](#ai-fluency--the-4d-framework)
- [Claude Apps (claude.ai, Desktop, Cowork)](#claude-apps-claudeai-desktop-cowork)
- [Team and Enterprise Administration](#team-and-enterprise-administration)
- [Models and Selection](#models-and-selection)
- [Prompt Engineering](#prompt-engineering)
- [Structured Output and Validation](#structured-output-and-validation)
- [Context Engineering](#context-engineering)
- [Claude API Fundamentals](#claude-api-fundamentals)
- [Extended and Adaptive Thinking](#extended-and-adaptive-thinking)
- [Prompt Caching and Cost](#prompt-caching-and-cost)
- [Multimodal and Grounding Features](#multimodal-and-grounding-features)
- [Tool Use](#tool-use)
- [Retrieval-Augmented Generation](#retrieval-augmented-generation)
- [Agent Architecture and Orchestration](#agent-architecture-and-orchestration)
- [Claude Agent SDK](#claude-agent-sdk)
- [Claude Managed Agents](#claude-managed-agents)
- [Claude Code](#claude-code)
- [Agent Skills](#agent-skills)
- [Evaluation and Testing](#evaluation-and-testing)
- [Debugging and Troubleshooting](#debugging-and-troubleshooting)
- [Production Observability](#production-observability)
- [Incident Response](#incident-response)
- [Reliability and Resilience](#reliability-and-resilience)
- [Scale, Latency, and Capacity](#scale-latency-and-capacity)
- [Release and Change Management](#release-and-change-management)
- [Security](#security)
- [Governance, Risk, and Responsible Use](#governance-risk-and-responsible-use)
- [Safety and Alignment](#safety-and-alignment)
- [Deployment Platforms](#deployment-platforms)
- [Platform Administration](#platform-administration)
- [Solution Design and Delivery](#solution-design-and-delivery)
- [Bloom's Guidance](#blooms-guidance)

---

## Certification Program

The Claude Certification Program itself: registration, format, renewal, retakes. Small on purpose — one or two
cards each.

```
topic::claude::cert::program           # four proctored exams; partner-network email required to register in 2026; Pearson VUE delivery
topic::claude::cert::exam-format       # 120 min; multiple-choice + multiple-response; scaled 100–1000; pass 720; criterion-referenced
topic::claude::cert::ccar-f-scenarios  # 4 scenarios drawn from a bank of 6: support agent, Claude Code codegen, multi-agent research, dev productivity, CI, extraction
topic::claude::cert::renewal           # valid 12 months; free non-proctored renewal if on time; lapsed = full retake
topic::claude::cert::retake-policy     # waits of 14 / 30 / 90 days; max 4 attempts per rolling 12 months per exam
topic::claude::cert::out-of-scope-arf  # CCAR-F excludes fine-tuning, auth/billing, embeddings, vision, computer use, streaming, rate limits, token counting
```

---

## LLM Foundations

Claude-flavored model mechanics. Vendor-neutral theory lives in `ai.md`.

```
topic::claude::genai::definition             # generative AI: models that produce novel text, code, images from learned patterns
topic::claude::genai::llm-basics             # next-token prediction; transformer; weights fixed at inference
topic::claude::genai::training-vs-inference  # what training shapes vs what the application layer must enforce at runtime
topic::claude::genai::four-properties        # "four properties of generative AI" used to split work between Claude, systems, and humans
topic::claude::genai::capabilities           # summarize, draft, analyze, code, reason, translate, extract
topic::claude::genai::limitations            # hallucination, knowledge cutoff, no live state, context limits, sycophancy
topic::claude::genai::hallucination          # confident fabrication; why fluent citations and self-rated confidence are not evidence
topic::claude::genai::knowledge-cutoff       # training cutoff vs reliable-knowledge date; web search to bridge it
topic::claude::genai::tokens                 # tokenization; cost and limits are in tokens; 4.7+ tokenizer yields ~30% more tokens for the same text
topic::claude::genai::context-window         # fixed token budget for input + output; 1M on 4.6+ models and Haiku 5.5, 200K on Haiku 4.5
topic::claude::genai::non-determinism        # same prompt, different outputs; consequences for testing and evals
topic::claude::genai::sampling               # temperature, top-p, top-k as concepts — and that 4.7+ models reject non-default values
topic::claude::genai::lost-in-the-middle     # content mid-context is attended to less; put key facts at start/end with headers
topic::claude::genai::shot-prompting         # zero-, one-, multi-shot as cost/quality trade-off
```

---

## AI Fluency — The 4D Framework

The *AI Fluency: Framework & Foundations* course from Anthropic Academy.

```
topic::claude::fluency::4d-framework              # Delegation, Description, Discernment, Diligence
topic::claude::fluency::delegation                # deciding what to hand to AI vs keep human; automation vs augmentation vs agency
topic::claude::fluency::delegation::planning      # project planning with deliberate delegation
topic::claude::fluency::delegation::criteria      # delegate by reversibility, stakes, need for empathy, accountability; signs of over-delegation
topic::claude::fluency::delegation::workflow-map  # label each workflow step AI-executed, human-retained, or human-reviewed
topic::claude::fluency::delegation::handover      # hand an AI-assisted workflow to the colleague who will own it: instructions, sources, review points written down
topic::claude::fluency::description               # product, process, and performance description in prompts
topic::claude::fluency::description::loop         # the Description–Discernment iterative loop
topic::claude::fluency::discernment               # critically evaluating outputs, process, and behavior
topic::claude::fluency::discernment::loop         # feeding discernment back into better descriptions
topic::claude::fluency::discernment::triage       # classify an output as ready, needs revision, or needs human correction
topic::claude::fluency::discernment::standards    # internal draft vs external delivery: verification depth, tone, attribution
topic::claude::fluency::diligence                 # creation, transparency, and deployment responsibility
topic::claude::fluency::ethics                    # bias, fairness, transparency, accountability
topic::claude::fluency::safety                    # human oversight; avoiding harmful outputs
```

---

## Claude Apps (claude.ai, Desktop, Cowork)

The user-facing surfaces, and which one fits a need.

```
topic::claude::product::what-is-claude            # Claude vs other assistants; Anthropic's mission
topic::claude::product::surfaces                  # web, desktop, mobile, Cowork, Chrome, M365, Slack, Claude Code — which fits which job
topic::claude::product::model-families            # model families offered in the apps: Haiku, Sonnet, Opus, Fable; the model picker
topic::claude::product::chat-basics               # starting, renaming, sharing chats; incognito chats are not saved to memory
topic::claude::product::projects                  # projects: shared instructions + knowledge across chats
topic::claude::product::projects::instructions    # project instructions as standing system-level guidance
topic::claude::product::projects::knowledge       # uploaded knowledge; RAG mode when knowledge exceeds context
topic::claude::product::projects::maintenance     # keeping instructions and knowledge current; stale config as a failure cause
topic::claude::product::projects::sharing         # project visibility and sharing in Team/Enterprise
topic::claude::product::artifacts                 # artifacts: standalone documents, code, visuals; when to use vs inline answer
topic::claude::product::files                     # uploading files; creating and editing docx/xlsx/pptx/pdf via code execution
topic::claude::product::exact-computation         # code execution for exact figures on data files instead of in-text arithmetic
topic::claude::product::memory                    # chat search and memory; categorized memory (2026); import/export; when memory persists
topic::claude::product::memory::controls          # view, edit, and delete memory entries; pause or reset memory
topic::claude::product::memory::scoping           # project-scoped memory keeps work streams and clients apart
topic::claude::product::context-management        # when to restart, summarize, or persist context in a long chat
topic::claude::product::web-search                # web search for current info vs model knowledge
topic::claude::product::research-mode             # Research: multi-step agentic research with citations; vs web search vs extended thinking
topic::claude::product::extended-thinking-toggle  # the thinking/effort toggle in the app; when deeper reasoning helps
topic::claude::product::skills                    # Skills in claude.ai: enabling, using, creating; built-in document skills
topic::claude::product::connectors                # connectors: Google Drive, Gmail, Calendar, M365, GitHub, Slack; directory vs custom remote MCP
topic::claude::product::mcp-tunnels               # MCP tunnels to private servers (preview 2026)
topic::claude::product::upload-vs-connector       # uploaded snapshot vs live connector: freshness, permissions, what Claude can reach
topic::claude::product::config-choice             # instruction vs knowledge source vs Skill: standing behavior, reference material, repeatable procedure
topic::claude::product::plugins                   # plugins bundle skills, connectors, commands; unified directory (2026)
topic::claude::product::enterprise-search         # search across connected org knowledge
topic::claude::product::cowork                    # Cowork: agentic task execution on files and apps; desktop, web, mobile (2026)
topic::claude::product::cowork::dispatch          # Dispatch: assign Cowork tasks from anywhere
topic::claude::product::cowork::scheduled-tasks   # recurring Cowork tasks
topic::claude::product::computer-use              # computer use in Cowork/desktop: Claude operates apps via screenshots
topic::claude::product::chrome                    # Claude in Chrome extension: browsing agent; site permissions; safety
topic::claude::product::office-agents             # Claude for Excel, PowerPoint, Word, Outlook (M365)
topic::claude::product::claude-tag                # Claude Tag: Claude in Slack (2026); channels, personal connectors, routines
topic::claude::product::design-and-docs           # Claude Design and Claude Docs: designs, decks, docs in conversation (2026)
topic::claude::product::desktop-app               # desktop app; quick entry; desktop extensions (MCPB) and local MCP
topic::claude::product::mobile                    # mobile app; voice mode; dictation
topic::claude::product::visuals                   # inline charts and interactive visuals in chat
topic::claude::product::plans-and-limits          # Free/Pro/Max/Team/Enterprise; usage limits and resets
topic::claude::product::plans                     # subscription plans: Free, Pro, Max, Team, Enterprise — what each includes
topic::claude::product::use-cases-by-role         # marketing, legal, ops, HR, engineering workflows
topic::claude::product::task-type-strategy        # analysis vs research vs drafting vs brainstorming — different prompt and feature choices
```

---

## Team and Enterprise Administration

Org-level controls in claude.ai, from the member's and the admin's view.

```
topic::claude::org::roles-and-rbac             # roles, custom roles, RBAC groups (2026)
topic::claude::org::sso-scim                   # SSO, JIT and SCIM provisioning; domain claim
topic::claude::org::org-instructions           # organization-wide instructions and default model
topic::claude::org::model-entitlements         # restricting which models members can use (2026)
topic::claude::org::spend-limits               # group and pooled spend limits; usage bundles
topic::claude::org::connector-governance       # org-wide connector authorization; connector permissions in custom roles
topic::claude::org::skill-plugin-provisioning  # provisioned skills and plugins; security scanning (2026)
topic::claude::org::analytics                  # usage analytics, smart reports, Analytics API
topic::claude::org::audit-and-compliance       # audit logs, Compliance API, data export
topic::claude::org::data-retention             # custom retention; HIPAA-ready plans; US-only inference
topic::claude::org::network-controls           # IP allowlisting, tenant restrictions, CMEK, inference hooks
```

---

## Models and Selection

Picking a model for a task. Facts here go stale fastest.

```
topic::claude::models::families            # Haiku = fast/cheap, Sonnet = balanced, Opus = most capable, Fable = frontier tier
topic::claude::models::current-lineup      # Fable 5.2, Opus 5.5 (default recommendation), Sonnet 5.5, Haiku 5.5 (Dec 2026)
topic::claude::models::model-ids           # dateless IDs from 4.6 on (claude-opus-5-5) are still pinned snapshots; aliases on older models
topic::claude::models::choosing            # match tier to task: volume/latency → Haiku; agentic coding → Opus/Sonnet
topic::claude::models::selection-strategy  # efficiency-first (start small) vs capability-first (start large); evals gate any swap
topic::claude::models::effort-vs-model     # raising effort is often a better lever than switching models
topic::claude::models::combining           # advisor and orchestrator patterns: cheap executor + strong advisor
topic::claude::models::pricing             # per-MTok input/output; Haiku $1/$5 … Fable $10/$50; batch −50%
topic::claude::models::fast-mode           # speed:"fast" up to 2.5× output speed at a premium; Opus only; API only
topic::claude::models::lifecycle           # Active → Legacy → Deprecated → Retired; ≥60 days notice
topic::claude::models::version-pinning     # pin model IDs in prod; migration guides; breaking behavior changes between releases
topic::claude::models::breaking-changes    # 2026 models: forced tool_choice and prefill return 400; sampling params rejected
topic::claude::models::knowledge-cutoff    # per-model training cutoffs and reliable knowledge dates
topic::claude::models::model-cards         # system cards, model cards, published app system prompts
```

---

## Prompt Engineering

The docs merged all technique pages into one *Prompting best practices* page plus
per-model pages. Tag by technique, not by page.

```
topic::claude::prompting::components                 # building blocks of a prompt: task, context, role, examples, input data, output format
topic::claude::prompting::clear-and-direct           # explicit instructions; say what to do, not what to avoid
topic::claude::prompting::context-and-motivation     # explaining why a rule exists improves adherence
topic::claude::prompting::explicit-criteria          # concrete criteria beat "be conservative" or "high confidence only"
topic::claude::prompting::examples                   # few-shot: 3–5 varied examples in <example> tags; most reliable route to consistent format
topic::claude::prompting::examples::ambiguous-cases  # examples that show *why* one action beats the alternatives
topic::claude::prompting::xml-tags                   # separating instructions, context, and data with tags
topic::claude::prompting::role-prompting             # system-prompt role for domain expertise
topic::claude::prompting::system-prompt              # what goes in system vs user turn; placement across components
topic::claude::prompting::long-context               # documents first, question last (~30% better); quote-then-answer
topic::claude::prompting::chain-of-thought           # reasoning before answering; superseded by adaptive thinking on new models
topic::claude::prompting::output-format              # format, length, verbosity, and style control
topic::claude::prompting::prefill-deprecated         # prefilling the assistant turn returns 400 on 4.6+; use structured outputs or instructions
topic::claude::prompting::task-decomposition         # breaking a complex request into steps
topic::claude::prompting::prompt-chaining            # fixed sequential pipeline: each step's output feeds the next
topic::claude::prompting::iterative-refinement       # test → observe → adjust cycle; turn recurring corrections into persistent fixes
topic::claude::prompting::templates                  # prompt templates with variables; modular, reusable prompts
topic::claude::prompting::versioning                 # prompt versioning so changes don't silently break production
topic::claude::prompting::agentic-prompts            # default-to-action vs conservative; overeagerness; investigate before answering
topic::claude::prompting::keyword-sensitivity        # system-prompt wording that creates unintended tool associations
topic::claude::prompting::interview-pattern          # have Claude ask clarifying questions before building
topic::claude::prompting::per-model                  # per-model prompting guides; effort calibration; verbosity and stop-early quirks
topic::claude::prompting::input-sanitization         # cleaning and delimiting user-supplied input before it reaches the prompt
```

---

## Structured Output and Validation

Getting machine-readable output from Claude and checking it.

```
topic::claude::output::json-outputs        # output_config.format {type:"json_schema"}: grammar-constrained JSON (GA 2026)
topic::claude::output::strict-tools        # strict:true on a tool: inputs guaranteed to match the schema
topic::claude::output::via-tool-use        # extraction tool whose input_schema is the target structure
topic::claude::output::schema-limits       # additionalProperties:false required; no recursion, no min/max; limits on strict tools
topic::claude::output::schema-design       # required vs optional; nullable to prevent fabrication; enum + "other" + detail; "unclear"
topic::claude::output::syntax-vs-semantic  # schemas stop syntax errors, not wrong values or totals that don't add up
topic::claude::output::validation-retry    # retry with the document, failed output, and specific errors
topic::claude::output::retry-limits        # retries can't recover information absent from the source
topic::claude::output::self-checks         # calculated_total vs stated_total; conflict_detected flags
topic::claude::output::defensive-parsing   # validate every response; never trust confident output
topic::claude::output::normalization       # format-normalization rules in the prompt (dates, units, codes)
topic::claude::output::citations-conflict  # structured outputs are incompatible with citations
```

---

## Context Engineering

How information enters, persists, and leaves the window across long runs.

```
topic::claude::context::budget                  # context as a fixed budget shared by instructions, history, tools, output
topic::claude::context::drift-and-bloat         # instructions decay as tool output accumulates
topic::claude::context::tool-output-trimming    # return only relevant fields (5 of 40)
topic::claude::context::summarization-loss      # progressive summarization drops numbers, dates, commitments
topic::claude::context::case-facts-block        # persistent facts block kept outside summarized history
topic::claude::context::compaction              # server-side compaction: threshold (compact_20260112) and on-demand (2026)
topic::claude::context::context-editing         # clear_tool_uses and clear_thinking edits; trigger, keep, exclude_tools
topic::claude::context::subagent-isolation      # delegate verbose work to subagents; return a summary
topic::claude::context::scratchpad-files        # write findings to files to survive context limits
topic::claude::context::progressive-disclosure  # load on demand vs monolithic context; tool search, skills, resources
topic::claude::context::memory-tool             # memory_20250818: client-side /memories file store across sessions
topic::claude::context::multi-window-work       # tests.json + progress.txt pattern for work across many context windows
topic::claude::context::structured-handoff      # structured summaries between phases or agents beat raw transcripts
topic::claude::context::context-awareness       # budget tags that let some models see remaining context
topic::claude::context::strategy-choice         # context editing vs memory tool vs compaction: what each keeps, drops, and costs
```

---

## Claude API Fundamentals

The Messages API and its envelope. Cards here answer "what does the request look like."

```
topic::claude::api::overview                    # base URL; anthropic-version header; x-api-key or Bearer; request IDs
topic::claude::api::api-key                     # personal, service-account, legacy workspace keys; key expiry (2026)
topic::claude::api::messages-endpoint           # POST /v1/messages: model, max_tokens, messages, system
topic::claude::api::message-roles               # user/assistant alternation; content blocks
topic::claude::api::stateless                   # the API keeps no history — resend the full conversation each call
topic::claude::api::multi-turn                  # maintaining and trimming history
topic::claude::api::system-prompt               # top-level system field
topic::claude::api::mid-conversation-system     # role:"system" messages inside messages[]; turn-scoped clear_at (2026)
topic::claude::api::max-tokens                  # output cap; hard stop vs natural end
topic::claude::api::stop-reasons                # end_turn, max_tokens, stop_sequence, tool_use, pause_turn, refusal, model_context_window_exceeded
topic::claude::api::streaming                   # SSE: message_start → content_block_* → message_delta → message_stop
topic::claude::api::streaming::deltas           # text_delta, input_json_delta, thinking_delta; rebuilding blocks
topic::claude::api::streaming::recovery         # handling interrupted streams; continue from partial output
topic::claude::api::streaming::terminal-events  # message_stop is terminal; content_block_stop closes one block; stop_reason and usage arrive in message_delta
topic::claude::api::sampling-params             # temperature/top_p/top_k deprecated — 400 on 4.7+ models
topic::claude::api::token-counting              # POST /v1/messages/count_tokens; free; an estimate
topic::claude::api::errors                      # 400/401/403/404/413/429/500/529; overloaded vs rate-limited
topic::claude::api::retries                     # retriable (429, 5xx, 529) vs terminal (4xx); exponential backoff; SDKs retry twice
topic::claude::api::timeouts                    # SDK default 10-minute timeout; stream long requests; per-step and end-to-end deadlines in loops
topic::claude::api::rate-limits                 # RPM, ITPM, OTPM; cache-aware input limits; tiers
topic::claude::api::service-tiers               # service_tier auto/standard_only; Priority Tier no longer sold
topic::claude::api::batch-api                   # Message Batches: −50%, ≤24h, no latency SLA; up to 100k requests
topic::claude::api::batch-api::custom-id        # custom_id correlates results; resubmit only failures
topic::claude::api::batch-api::when             # batch for overnight/latency-tolerant; sync for blocking (pre-merge)
topic::claude::api::batch-api::limits           # no multi-turn tool loop inside a batch request; results kept 29 days
topic::claude::api::batch-api::cadence          # submission cadence vs SLA: up to 24 h processing, so a 30 h SLA needs a batch every 6 h or less; refine the prompt on a sample first
topic::claude::api::files-api                   # upload once, reference by file_id; GA 2026
topic::claude::api::files-api::faults           # file_id in the wrong block (document, image, container_upload); PDF and text as documents, docx/csv/xlsx only via code execution; size limits
topic::claude::api::models-api                  # list models with limits and capabilities
topic::claude::api::refusals                    # stop_reason "refusal" with stop_details category
topic::claude::api::fallbacks                   # server-side fallback models; fallback credit for retries (2026)
topic::claude::api::task-budgets                # advisory token countdown for agent loops (beta)
topic::claude::api::beta-headers                # anthropic-beta header gating; features graduating to GA
topic::claude::api::sdks                        # Python, TypeScript, Java, Go, C#, Ruby, PHP; sync vs async clients
topic::claude::api::sdk-vs-rest                 # what SDKs add over raw REST: retries, types, streaming helpers
topic::claude::api::async-patterns              # async/concurrent calls for high volume
topic::claude::api::ant-cli                     # the ant CLI; ant apply resources-as-code
topic::claude::api::openai-compat               # OpenAI SDK compatibility endpoint — for testing only
```

---

## Extended and Adaptive Thinking

```
topic::claude::thinking::concept          # visible reasoning phase before the answer; billed as output tokens
topic::claude::thinking::adaptive         # thinking type "adaptive": model decides how much to think; default on 2026 models
topic::claude::thinking::extended-budget  # legacy enabled + budget_tokens (≥1024); deprecated on 4.6+
topic::claude::thinking::effort           # output_config.effort low|medium|high|xhigh|max; per-model defaults
topic::claude::thinking::model-vs-mode    # choosing a model ≠ enabling a reasoning mode
topic::claude::thinking::when-to-use      # complex reasoning, math, multi-step code; not for simple lookups
topic::claude::thinking::with-tools       # interleaved thinking; pass thinking blocks back unchanged in tool loops
topic::claude::thinking::display          # summarized vs omitted (default on new models) vs updates
topic::claude::thinking::preserved        # thinking blocks bound to model/org/prefix; editing history drops them (2026)
topic::claude::thinking::not-a-reviewer   # extended thinking does not replace an independent reviewer instance
```

---

## Prompt Caching and Cost

```
topic::claude::caching::concept        # reuse a processed prefix; cuts cost and time-to-first-token
topic::claude::caching::breakpoints    # cache_control on blocks; up to 4 breakpoints; 20-block lookback
topic::claude::caching::automatic      # top-level cache_control for automatic caching (2026)
topic::claude::caching::ttl            # 5-minute default; 1-hour option at higher write cost
topic::claude::caching::pricing        # write 1.25× (5 min) or 2× (1 h); read 0.1×
topic::claude::caching::prefix-order   # stable content first: tools → system → messages
topic::claude::caching::invalidation   # what breaks the cache: model, tools, system, thinking settings
topic::claude::caching::minimums       # minimum cacheable length varies by model (512–4096 tokens)
topic::claude::caching::diagnostics    # cache_miss_reason explains a miss (GA 2026)
topic::claude::caching::checkpointing  # cache checkpointing across long agent loops
topic::claude::caching::layering       # breakpoints ordered by change cadence: tools → system → documents → a rolling breakpoint on the latest turn
topic::claude::caching::stable-prefix  # change instructions mid-run by appending a mid-conversation system message, not by editing system or tools
topic::claude::cost::token-tracking    # usage fields; per-call instrumentation
topic::claude::cost::modeling          # estimate volume × tokens × price; feasibility before build
topic::claude::cost::levers            # model tier, effort, caching, batching, output length, tool output trimming
topic::claude::cost::multi-agent       # multi-agent runs multiply tokens; use parallel agents only when it pays
topic::claude::cost::model-cascades    # route easy requests to Haiku, escalate to Sonnet or Opus on low confidence or failed validation
topic::claude::cost::tenant-budgets    # per-tenant and per-feature token budgets; hard caps; degrade or block on overrun; workspace spend limits
```

---

## Multimodal and Grounding Features

```
topic::claude::features::vision          # image input via base64, URL, file; token cost by size
topic::claude::features::pdf-support     # PDFs as text + page images; page and size limits
topic::claude::features::multimodal      # mixing text, images, PDFs in one request
topic::claude::features::citations       # citations:{enabled:true} on documents; char/page/block locations
topic::claude::features::search-results  # search_result blocks give RAG output native citations
topic::claude::features::multilingual    # performance across languages relative to English
topic::claude::features::code-execution  # sandboxed Python/bash server tool; files in, artifacts out
```

---

## Tool Use

Defining, calling, and returning tools, and designing a toolset.

```
topic::claude::tools::concept                  # Claude requests, your code executes, result returns; when tools beat prompting
topic::claude::tools::kinds                    # client tools vs Anthropic-schema client tools vs server tools
topic::claude::tools::definition               # name, description, input_schema, input_examples
topic::claude::tools::descriptions             # descriptions drive selection: purpose, inputs, outputs, when to use, edge cases
topic::claude::tools::overlap                  # overlapping descriptions misroute; rename or split generic tools
topic::claude::tools::tool-choice              # auto, any, tool (forced), none
topic::claude::tools::tool-choice::new-models  # any/tool return 400 on Opus 5.5, Sonnet 5.5, Fable 5.1
topic::claude::tools::message-blocks           # tool_use blocks in the response; stop_reason tool_use
topic::claude::tools::sending-results          # tool_result with tool_use_id; results first in the user turn
topic::claude::tools::is-error                 # is_error:true so the model can recover
topic::claude::tools::multi-turn-with-tools    # the tool loop across turns
topic::claude::tools::parallel                 # multiple tool_use blocks in one turn; return all results together
topic::claude::tools::tool-count               # 18 tools degrade selection vs 4–5; capability bloat
topic::claude::tools::scoping                  # restrict each agent's tools to its role; constrained tools beat generic ones
topic::claude::tools::structured-errors        # errorCategory, isRetryable, description; access failure vs valid empty result
topic::claude::tools::approval-patterns        # human confirmation for irreversible or high-impact tools
topic::claude::tools::toolset-design           # best practices for a coherent toolset
topic::claude::tools::tool-runner              # SDK tool runner automates the loop (beta)
topic::claude::tools::fine-grained-streaming   # eager_input_streaming streams tool inputs
topic::claude::tools::tool-search              # defer_loading + tool search (regex/BM25) for large toolsets
topic::claude::tools::programmatic-calling     # Claude calls tools from code execution; fewer round-trips
topic::claude::tools::web-search               # server tool; max_uses, domain filters; billed per search
topic::claude::tools::web-fetch                # server tool; fetches URLs already in context
topic::claude::tools::code-execution           # server sandbox; no internet; container reuse
topic::claude::tools::mcp-connector            # MCP connector: mcp_servers in a Messages API request reaches remote MCP servers without a client
topic::claude::tools::advisor                  # advisor tool: executor consults a stronger model mid-request (beta)
topic::claude::tools::memory                   # memory tool: client-side persistent file store
topic::claude::tools::bash                     # bash tool schema; you execute the commands
topic::claude::tools::text-editor              # text editor tool: view, str_replace, create, insert
topic::claude::tools::computer-use             # computer_toolset: screenshot–action loop; GA 2026
topic::claude::tools::browser-use              # browser_toolset: DOM-ref or coordinate actions (2026)
topic::claude::tools::computer-use::safety     # sandboxed VM, least privilege, injection via screen content
```

---

## Retrieval-Augmented Generation

Retrieval pipelines in front of Claude. Vendor-neutral retrieval theory lives in `ai.md`.

```
topic::claude::rag::concept               # ground answers in retrieved documents
topic::claude::rag::when-not              # retrieval should not do the job of live state or a tool call
topic::claude::rag::chunking              # fixed, sentence, semantic chunking; size trade-offs
topic::claude::rag::embeddings            # Voyage embeddings recommended; semantic similarity
topic::claude::rag::vector-store          # storing and querying embeddings
topic::claude::rag::indexing              # index build and refresh; stale or broken re-index as a failure mode
topic::claude::rag::retrieval-strategy    # match strategy to data shape and query pattern
topic::claude::rag::full-flow             # query → retrieve → augment → generate
topic::claude::rag::bm25                  # lexical retrieval
topic::claude::rag::hybrid-search         # vector + BM25 fusion
topic::claude::rag::reranking             # reranker over candidate chunks
topic::claude::rag::contextual-retrieval  # prepend chunk context before embedding
topic::claude::rag::grounding             # restrict answers to provided sources; allow "I don't know"
topic::claude::rag::debugging             # confident wrong answers after refresh → check retrieval and index first
topic::claude::rag::stage-diagnosis       # localize a failure: query rewrite, chunking, embedding, recall@k, reranking, context assembly, generation
topic::claude::rag::agentic-search        # Claude searches iteratively with tools (grep, search APIs) vs a precomputed vector index: freshness, cost, latency
topic::claude::rag::full-context          # whole corpus in a 1M context with caching vs retrieval: corpus size, cost per query, freshness
topic::claude::rag::confidence-signals    # retrieval scores, citation coverage, an explicit not_found answer; declare uncertainty instead of guessing
```

---

## Agent Architecture and Orchestration

Agent loops, workflow patterns, multi-agent orchestration, and human handoff.

```
topic::claude::agents::concept                   # LLM using tools in a loop toward a goal
topic::claude::agents::augmented-llm             # LLM + retrieval + tools + memory as the building block
topic::claude::agents::vs-workflows              # predefined code paths vs model-directed control; cost of autonomy
topic::claude::agents::agentic-loop              # send → check stop_reason → run tools → append results → repeat
topic::claude::agents::loop-anti-patterns        # parsing text for "done", iteration caps as primary stop, text as completion signal
topic::claude::agents::chaining                  # fixed sequential steps
topic::claude::agents::routing                   # classify then dispatch to specialized handlers
topic::claude::agents::parallelization           # sectioning and voting; parallel subagents
topic::claude::agents::orchestrator-workers      # coordinator decomposes, delegates, aggregates
topic::claude::agents::evaluator-optimizer       # generator + critic loop
topic::claude::agents::hub-and-spoke             # all inter-agent traffic through the coordinator for observability
topic::claude::agents::subagents                 # isolated context; no inherited history; pass context explicitly
topic::claude::agents::decomposition             # dynamic vs fixed decomposition; overly narrow splits leave gaps
topic::claude::agents::context-passing           # full prior findings + metadata (sources, dates) in the subagent prompt
topic::claude::agents::coordinator-prompts       # state goals and quality criteria, not step-by-step procedures
topic::claude::agents::iterative-refinement      # evaluate synthesis for gaps, re-delegate, re-synthesize
topic::claude::agents::multi-pass-review         # per-file passes + cross-file integration pass
topic::claude::agents::independent-review        # a separate instance reviews better than self-review
topic::claude::agents::enforcement               # deterministic gates (hooks, prerequisites) vs probabilistic prompt guidance
topic::claude::agents::escalation                # explicit triggers: human requested, policy gap, no progress
topic::claude::agents::escalation-anti-patterns  # sentiment and self-rated confidence are poor escalation signals
topic::claude::agents::handoff                   # structured human handoff: ID, root cause, amount, recommended action
topic::claude::agents::disambiguation            # several records match → ask for another identifier; never pick one heuristically
topic::claude::agents::agent-to-agent            # handoff between agents across systems: task contract, context package, A2A protocol vs MCP
topic::claude::agents::human-in-the-loop         # checkpoints before irreversible actions; review routing
topic::claude::agents::error-propagation         # recover locally, propagate unresolvable errors with partial results
topic::claude::agents::silent-failure            # empty result reported as success; killing the whole run on one failure
topic::claude::agents::provenance                # claim–source mappings; annotate conflicts instead of picking one
topic::claude::agents::synthesis-output          # synthesis keeps source dates, renders data as tables and narrative as prose, marks coverage gaps
topic::claude::agents::crash-recovery            # each agent exports state; coordinator resumes from a manifest
topic::claude::agents::memory                    # persistent memory and scoping across sessions
topic::claude::agents::observability             # traces, per-call instrumentation, cost/latency budgets
topic::claude::agents::customization-tradeoffs   # built-in tools vs custom tools vs Skills vs MCP
topic::claude::agents::capability-placement      # where a capability lives (API tool, MCP server, Skill, app code), who maintains it, how it is discovered
topic::claude::agents::frameworks                # Strands, LangGraph, PydanticAI vs Agent SDK vs custom loop
topic::claude::agents::self-hosted-vs-managed    # self-hosted harness vs Anthropic-hosted Managed Agents
topic::claude::agents::computer-use-agents       # UI automation as an agent pattern
```

---

## Claude Agent SDK

The Claude Code harness as a library (`claude-agent-sdk` / `@anthropic-ai/claude-agent-sdk`).
Docs live at `code.claude.com/docs/en/agent-sdk/*`.

```
topic::claude::agent-sdk::overview            # same agent loop and tools as Claude Code; vs Client SDK vs Managed Agents
topic::claude::agent-sdk::install             # pip install claude-agent-sdk; npm @anthropic-ai/claude-agent-sdk; API key auth
topic::claude::agent-sdk::query               # query(): one-shot async iterator of messages
topic::claude::agent-sdk::client              # ClaudeSDKClient: interactive sessions, interrupt, set model/permission mode
topic::claude::agent-sdk::options             # ClaudeAgentOptions: allowed_tools, system_prompt, max_turns, mcp_servers, cwd
topic::claude::agent-sdk::allowed-tools       # allowedTools must include the subagent tool for delegation to work
topic::claude::agent-sdk::agent-definition    # AgentDefinition: description, prompt, tool restrictions, model
topic::claude::agent-sdk::subagents           # programmatic subagents; parallel spawn via multiple calls in one turn
topic::claude::agent-sdk::hooks               # callback hooks; PreToolUse to block, PostToolUse to transform results
topic::claude::agent-sdk::permissions         # evaluation order: hooks → deny → ask → mode → allow → canUseTool
topic::claude::agent-sdk::sessions            # resume, fork_session, session storage
topic::claude::agent-sdk::structured-outputs  # output_format json_schema → structured_output
topic::claude::agent-sdk::custom-tools        # tool() + create_sdk_mcp_server: in-process MCP tools
topic::claude::agent-sdk::setting-sources     # user/project/local control loading of CLAUDE.md, skills, settings
topic::claude::agent-sdk::system-prompt       # preset claude_code prompt vs custom vs append
topic::claude::agent-sdk::result-messages     # ResultMessage subtypes: success, error_max_turns, error_max_budget_usd
topic::claude::agent-sdk::cost-tracking       # usage per message; max_budget_usd
topic::claude::agent-sdk::hosting             # ephemeral vs long-running containers; multi-tenant isolation
topic::claude::agent-sdk::migration           # renamed from Claude Code SDK
```

---

## Claude Managed Agents

Anthropic-hosted agents with a managed sandbox (public beta April 2026).

```
topic::claude::managed::concept              # Anthropic runs the loop and sandbox; you define agent, environment, session
topic::claude::managed::agents               # versioned agent configs: model, system, tools, MCP servers, skills
topic::claude::managed::environments         # cloud or self-hosted sandboxes; packages; network allowlists
topic::claude::managed::sessions-events      # sessions stream events over SSE; custom tools pause for your result
topic::claude::managed::permission-policies  # always_allow, always_ask, auto
topic::claude::managed::multiagent           # coordinator roster; one level of delegation
topic::claude::managed::outcomes             # define an outcome with a rubric; grader evaluates
topic::claude::managed::vaults               # credential vaults for MCP OAuth and secrets
topic::claude::managed::memory               # memory stores mounted into sessions
topic::claude::managed::deployments          # scheduled deployments and webhooks
topic::claude::managed::budgets              # per-session cost budgets
```

---

## Claude Code

The CLI agentic coding tool and its surfaces.

```
topic::claude::code::what-is         # agentic coding tool in terminal, IDE, desktop, web
topic::claude::code::cli             # the claude command: interactive session vs one-shot query, keyboard shortcuts; slash command (in a session) vs CLI command vs CLI flag (shell)
topic::claude::code::cli::commands   # CLI commands run from the shell: claude doctor, claude update, claude mcp add|list|get|remove|serve
topic::claude::code::cli::flags      # CLI flags on claude: -p, -c/--continue, -r/--resume, --fork-session, --tools, --allowedTools, --permission-mode, --bare, --version
topic::claude::code::install         # native installer (recommended), Homebrew, WinGet, npm
topic::claude::code::auth            # /login subscription vs API key vs cloud provider; credential precedence
topic::claude::code::config-files    # settings.json levels: managed > CLI > local > project > user
topic::claude::code::settings-merge  # arrays (permissions, hooks) merge across levels
topic::claude::code::project-setup   # /init generates CLAUDE.md; repository initialization
```

### Memory and context

```
topic::claude::code::context::claude-md        # CLAUDE.md: always-loaded project instructions
topic::claude::code::context::hierarchy        # managed policy, user ~/.claude/CLAUDE.md, project, CLAUDE.local.md, subdirectories
topic::claude::code::context::user-level-gap   # user-level instructions are not shared via git — teammates miss them
topic::claude::code::context::imports          # @path imports; modular per-package instructions
topic::claude::code::context::rules            # .claude/rules/*.md instead of one monolithic file
topic::claude::code::context::path-rules       # paths: globs in rule frontmatter load only for matching files
topic::claude::code::context::rules-vs-subdir  # rules for cross-cutting conventions; subdirectory CLAUDE.md for one directory
topic::claude::code::context::memory-command   # /memory shows loaded memory files
topic::claude::code::context::auto-memory      # auto memory in ~/.claude/projects/<p>/memory/MEMORY.md
topic::claude::code::context::agents-md        # AGENTS.md read when no CLAUDE.md exists
topic::claude::code::context::adding           # @-mentions of files, folders, URLs
topic::claude::code::context::controlling      # /clear, /compact, /context; when to clear vs compact
topic::claude::code::context::visual-input     # screenshots and images as context
```

### Sessions and workflow

```
topic::claude::code::sessions::resume            # --continue, --resume <name>; tell a resumed session what changed
topic::claude::code::sessions::fork              # --fork-session / /fork: branch to compare approaches
topic::claude::code::sessions::fresh-vs-resume   # start fresh with a summary when tool results are stale
topic::claude::code::sessions::checkpoints       # /rewind (Esc Esc): restore code, conversation, or both
topic::claude::code::plan-mode                   # read-only planning for multi-file, architectural, ambiguous changes
topic::claude::code::plan-vs-direct              # direct execution for small, well-scoped fixes
topic::claude::code::explore-plan-code           # explore → plan → code → commit loop
topic::claude::code::workflows::tdd              # write tests first, then iterate on failures
topic::claude::code::workflows::io-examples      # 2–3 concrete input/output examples beat prose
topic::claude::code::workflows::batching-issues  # interacting issues in one message; independent ones in sequence
topic::claude::code::workflows::large-codebases  # subagents for focused questions; scratchpads; summarize per phase
topic::claude::code::calibrated-trust            # review gates for AI-generated code
topic::claude::code::accountability              # a named human owns AI-generated code: review, attribution, responsibility for what merges
topic::claude::code::parallelizing               # worktrees and multiple sessions in parallel
```

### Permissions and safety

```
topic::claude::code::permissions                 # allow / ask / deny rules; deny always wins
topic::claude::code::permissions::rule-syntax    # Tool(specifier): Bash(npm run *), Read(./src/**), mcp__server__tool
topic::claude::code::permissions::modes          # default, acceptEdits, plan, auto, dontAsk, bypassPermissions
topic::claude::code::modes                       # operating modes in a session: normal, auto-accept edits, plan; Shift+Tab cycles them
topic::claude::code::permissions::auto-mode      # auto mode: a classifier approves safe actions (2026)
topic::claude::code::permissions::risk-matching  # match permission mode to task risk
topic::claude::code::sandboxing                  # OS-level filesystem and network sandbox for Bash
topic::claude::code::managed-settings            # org-enforced settings, managed MCP, managed hooks
```

### Commands, subagents, and extensions

```
topic::claude::code::commands::built-in     # slash commands typed in a session: /init, /clear, /compact, /memory, /model, /permissions, /hooks, /agents, /mcp
topic::claude::code::custom-commands        # .claude/commands/ (team, in git) vs ~/.claude/commands/ (personal)
topic::claude::code::custom-commands::args  # $ARGUMENTS, $1…; argument-hint
topic::claude::code::subagents              # .claude/agents/*.md: name, description, tools, model, permissionMode
topic::claude::code::subagents::built-in    # Explore (read-only discovery), Plan, general-purpose
topic::claude::code::subagents::explore     # Explore isolates verbose discovery output from the main context
topic::claude::code::agent-teams            # experimental teams with a shared task list
topic::claude::code::dynamic-workflows      # JS scripts orchestrating many subagents: /workflows view, ultracode, .claude/workflows/, workflowSizeGuideline, disableWorkflows
topic::claude::code::plugins                # plugins bundle commands, skills, agents, hooks, MCP servers
topic::claude::code::plugins::marketplaces  # marketplace.json; org-approved marketplaces
topic::claude::code::plugins::dependencies  # plugin dependencies and versioning
topic::claude::code::output-styles          # Default, Explanatory, Learning, custom styles
topic::claude::code::statusline             # custom status line fed session JSON
```

### Hooks

```
topic::claude::code::hooks::concept              # deterministic shell/HTTP/prompt handlers at lifecycle events
topic::claude::code::hooks::event-types          # PreToolUse, PostToolUse*, PostToolBatch, Permission*, Session*, Setup, UserPrompt*, Stop*, Subagent*, Task*, TeammateIdle, *Compact, *ModelSwitch, Elicitation*, Worktree*, ConfigChange, InstructionsLoaded, CwdChanged, FileChanged, DirectoryAdded, Notification, MessageDisplay, PreSkillShellCommand
topic::claude::code::hooks::defining             # hooks in settings: event → matcher → handlers
topic::claude::code::hooks::matchers             # exact names, | lists, or regex on tool_name
topic::claude::code::hooks::exit-codes           # 0 success; 2 blocks and feeds stderr to Claude; other = non-blocking error
topic::claude::code::hooks::json-output          # permissionDecision allow/deny/ask; updatedInput; additionalContext
topic::claude::code::hooks::guardrails           # block destructive commands; enforce policy deterministically
topic::claude::code::hooks::post-tool-transform  # PostToolUse normalizes tool output before the model sees it
topic::claude::code::hooks::handler-types        # command, http, prompt, agent, mcp_tool
topic::claude::code::hooks::gotchas              # blocking all tools; stdout vs stderr; slow hooks
```

### MCP in Claude Code

```
topic::claude::code::mcp-integration         # connecting MCP servers to Claude Code: what they add and how their tools appear
topic::claude::code::mcp::scopes             # local (default), project (.mcp.json, shared), user (~/.claude.json)
topic::claude::code::mcp::env-expansion      # ${VAR} expansion keeps secrets out of .mcp.json
topic::claude::code::mcp::adding             # claude mcp add --transport http|stdio
topic::claude::code::mcp::discovery          # tools from all servers available at once; rich descriptions avoid fallback to Grep
topic::claude::code::mcp::tool-search        # deferred MCP tools loaded on demand; ENABLE_TOOL_SEARCH (auto, auto:N, false); alwaysLoad per server; anthropic/alwaysLoad in a tool's _meta
topic::claude::code::mcp::resources-prompts  # @-mention resources; prompts as /mcp__server__prompt
topic::claude::code::mcp::serve              # claude mcp serve exposes Claude Code as an MCP server
```

### Built-in tools

```
topic::claude::code::tools::overview                 # Read, Write, Edit, Bash, Grep, Glob, WebFetch, WebSearch, subagent tool
topic::claude::code::tools::grep-vs-glob             # Grep searches contents; Glob matches path patterns
topic::claude::code::tools::edit-fallback            # Edit needs a unique match; fall back to Read + Write
topic::claude::code::tools::incremental-exploration  # Grep entry points → Read imports; don't read everything first
```

### Headless, CI/CD, and surfaces

```
topic::claude::code::headless                 # -p / --print non-interactive; prevents CI hangs
topic::claude::code::headless::output-format  # --output-format json|stream-json; --json-schema for structured results
topic::claude::code::headless::flags          # --max-turns, --allowedTools, --permission-mode, --append-system-prompt
topic::claude::code::sdk::overview            # Claude Code SDK: running Claude Code programmatically from scripts and apps (now the Agent SDK)
topic::claude::code::github-actions           # anthropics/claude-code-action; @claude mentions; PR review
topic::claude::code::ci-review                # post inline comments; report only new issues; feed prior findings
topic::claude::code::review-precision         # dismissal rate per finding category; a detected_pattern field; pause high-false-positive categories
topic::claude::code::ci-test-generation       # give existing tests to avoid duplicates; standards in CLAUDE.md
topic::claude::code::session-isolation        # the session that wrote the code reviews it poorly
topic::claude::code::gitlab-ci                # GitLab CI/CD integration
topic::claude::code::ide                      # VS Code and JetBrains integrations
topic::claude::code::cloud                    # Claude Code on the web: cloud sessions, teleport, routines
topic::claude::code::desktop                  # desktop app Code tab; remote control
topic::claude::code::mobile                   # Claude Code from the mobile app: start and steer cloud sessions; Remote Control of a local session
```

### Models, cost, and enterprise

```
topic::claude::code::model-config     # /model, /effort, fast mode, model pinning via env vars
topic::claude::code::costs            # /cost, /usage; spend controls for teams
topic::claude::code::monitoring       # OpenTelemetry metrics and events
topic::claude::code::providers        # Bedrock, Vertex, Foundry via CLAUDE_CODE_USE_* env vars
topic::claude::code::llm-gateway      # routing through an LLM gateway; ANTHROPIC_BASE_URL
topic::claude::code::team-rollout     # shared config in git, plugin distribution, onboarding
topic::claude::code::security         # prompt-injection safeguards, workspace trust, network isolation
topic::claude::code::troubleshooting  # /doctor, /debug, install issues
```

### Agent fleets and automation

```
topic::claude::code::fleet::merge-strategy    # parallel agents in separate worktrees: partition tasks to avoid conflicts, merge order, integration checks
topic::claude::code::fleet::telemetry         # fleet metrics: cost per task, success and revert rates, time to merge, per-agent OpenTelemetry
topic::claude::code::fleet::shadow-review     # AI review in shadow mode, compared with human reviewers; gate merges only once its precision is proven
topic::claude::code::fleet::unattended        # scheduled, goal-, or event-triggered agents (CI failure first response): checkpoints, notifications, escalation
topic::claude::code::fleet::central-controls  # what the org enforces (managed settings, MCP allowlists, gateway, telemetry) vs what teams choose
topic::claude::code::fleet::asset-governance  # ownership, review, and versioning of shared prompts, Skills, plugins, and MCP servers
```

---

## Agent Skills

Folders of instructions, scripts, and resources Claude loads when relevant. One format
across claude.ai, the API, the Agent SDK, and Claude Code.

```
topic::claude::skills::concept                 # packaged expertise loaded on demand; an open standard
topic::claude::skills::portability             # author once; runs in claude.ai, API, Agent SDK, Claude Code
topic::claude::skills::anatomy                 # SKILL.md + optional scripts, references, assets
topic::claude::skills::skill-md-frontmatter    # name (≤64 chars), description (≤1024), allowed-tools, argument-hint, context
topic::claude::skills::description-matching    # the description decides when the skill triggers
topic::claude::skills::progressive-disclosure  # metadata → SKILL.md body → linked files; three loading levels
topic::claude::skills::context-fork            # context: fork runs the skill in an isolated subagent
topic::claude::skills::allowed-tools           # restrict tools while the skill runs
topic::claude::skills::invocation-control      # disable-model-invocation; user-invocable
topic::claude::skills::scripts                 # scripts run outside context; only output costs tokens
topic::claude::skills::dynamic-context         # !`command` and ```! blocks: shell output inlined before Claude sees the skill; disableSkillShellExecution
topic::claude::skills::locations               # enterprise > personal ~/.claude/skills > project .claude/skills; plugin skills
topic::claude::skills::vs-claude-md            # skills on demand vs CLAUDE.md always on vs commands vs subagents vs hooks vs MCP
topic::claude::skills::as-architecture         # one general agent plus a Skill library instead of many specialized agents; loaded on demand
topic::claude::skills::api                     # skills in the API: container.skills; Anthropic skills pptx/xlsx/docx/pdf; needs code execution
topic::claude::skills::best-practices          # concise, under 500 lines, concrete examples, evaluate before sharing
topic::claude::skills::sharing                 # commit to the repo; distribute via plugins
topic::claude::skills::enterprise              # org-provisioned skills; security scanning
topic::claude::skills::security                # only install trusted skills — scripts execute
topic::claude::skills::troubleshooting         # not triggering, conflicts, wrong skill chosen
```

---

## Evaluation and Testing

```
topic::claude::eval::why-evals                # evals define "done"; gut feel doesn't scale
topic::claude::eval::success-criteria         # specific, measurable, achievable, relevant
topic::claude::eval::workflow                 # dataset → run → grade → iterate
topic::claude::eval::test-dataset-generation  # edge cases; real traffic; synthetic data
topic::claude::eval::golden-sets              # curated, versioned input/expected pairs; held out from prompt tuning; grown from production failures
topic::claude::eval::from-business-process    # derive cases and metrics from the business process: SOP steps, acceptance criteria, cost of each error
topic::claude::eval::code-based-grading       # exact match, string checks, schema checks — fastest and most reliable
topic::claude::eval::model-based-grading      # LLM-as-judge with rubric; thinking on for graders
topic::claude::eval::judge-calibration        # calibrate LLM judges against human-labeled cases
topic::claude::eval::judge-bias               # position, verbosity, and self-preference bias; swap answer order, control length, use a different judge model
topic::claude::eval::judge-drift              # judge–human agreement (Cohen's kappa); recalibrate when the judge model or rubric changes
topic::claude::eval::human-grading            # slowest; reserve for calibration and high-stakes
topic::claude::eval::metrics                  # accuracy, latency, cost, safety, security
topic::claude::eval::quality-gates            # evals as gates before shipping or swapping models
topic::claude::eval::ci-gates                 # the eval suite runs in CI on every prompt, tool, or model change; per-metric thresholds fail the build
topic::claude::eval::release-criteria         # per-segment thresholds, no regressions on critical cases, a safety floor, cost and latency ceilings
topic::claude::eval::behavioral-checks        # invariants checked across paraphrases: always cites, calls tool X before Y, never reveals the system prompt
topic::claude::eval::trials-and-variance      # several trials per case; pass rate and run-to-run variance; pass@k vs pass^k
topic::claude::eval::rag-metrics              # groundedness, retrieval precision and recall@k, citation accuracy
topic::claude::eval::suite-health             # contamination, saturation (everything passes), coverage gaps by intent, segment, and metric dimension
topic::claude::eval::ab-testing               # hypothesis, metrics, sample size, interpretation
topic::claude::eval::test-pyramid             # unit, functional, integration, E2E tests plus tracing
topic::claude::eval::segment-accuracy         # aggregate accuracy hides weak document types or fields
topic::claude::eval::stratified-sampling      # sample high-confidence outputs for verification
topic::claude::eval::confidence-calibration   # field-level confidence calibrated on labeled sets
topic::claude::eval::review-routing           # route low-confidence or contradictory items to humans
topic::claude::eval::production-monitoring    # logging, drift detection, ongoing quality checks
topic::claude::eval::online-eval              # score sampled live traffic asynchronously with graders; metrics per task type
topic::claude::eval::user-feedback            # thumbs, edits, retries, escalations as signals; labeled failures feed back into golden sets
topic::claude::eval::iterative-improvement    # systematic prompt refinement from results
```

---

## Debugging and Troubleshooting

```
topic::claude::debug::root-causes           # under-specification, context overload, wrong feature/model, stale configuration
topic::claude::debug::persistent-fixes      # promote recurring corrections into Projects, Skills, instructions
topic::claude::debug::integration-vs-model  # isolate whether the failure is your code or the model's output
topic::claude::debug::error-types           # API errors, tool errors, validation errors, refusals
topic::claude::debug::trace-analysis        # read traces to find the failing step
topic::claude::debug::tool-misselection     # model calls the wrong tool → fix descriptions first
topic::claude::debug::stuck-loops           # loops that never end or end early
topic::claude::debug::prompt-failure        # diagnose prompt failure vs hallucination vs model mismatch
topic::claude::debug::optimization          # faster, cheaper workflows once quality is right
topic::claude::debug::behavior-failures     # under-acting, format drift, context loss, inconsistent output: symptom → fix
topic::claude::debug::config-layers         # attribute degradation to a layer: instructions, knowledge freshness, Skill version, accumulated memory
```

---

## Production Observability

What to instrument and watch in a Claude application. Tracing, sampling, and alerting mechanics live in
`observability.md`.

```
topic::claude::observability::span-design      # one trace per request; spans per model call, tool call, subagent, retrieval; model, tokens, stop_reason, request-id
topic::claude::observability::token-metrics    # input, output, cache-read, cache-write tokens and cost from usage, by feature, tenant, and model
topic::claude::observability::structured-logs  # queryable fields per call: request-id, model, stop_reason, latency, tool, error class
topic::claude::observability::content-capture  # prompts and completions vs metadata only: redaction, sampling, retention, ZDR and privacy commitments
topic::claude::observability::slos             # SLIs for an LLM feature: availability, TTFT and p95 latency, error and refusal rate, quality score
topic::claude::observability::alerting         # what to alert on: SLO burn, 429/529 spikes, cost anomalies, quality-score drops; dashboards per feature
topic::claude::observability::usage-anomalies  # token spikes, runaway agent loops, abuse patterns, leaked-key signals
topic::claude::observability::failure-cohorts  # cluster failing traces by input type, tool, stop_reason, segment before reading single transcripts
```

---

## Incident Response

```
topic::claude::incident::failure-classes  # provider outage (5xx, 529), rate limiting (429), quality regression, refusal spike, injection, cost runaway
topic::claude::incident::triage           # blast radius by tenant, feature, and model; provider status vs your own change; severity
topic::claude::incident::mitigation       # roll back the prompt or model pin, fail over, disable a feature, shed load, tighten tool permissions
topic::claude::incident::communication    # updates to users and stakeholders: impact, workaround, what is disabled, time of next update
topic::claude::incident::postmortem       # blameless review; every incident becomes regression eval cases and new monitors
```

---

## Reliability and Resilience

```
topic::claude::reliability::retry-branching       # branch on cause: 429 → back off per retry-after; 529 → back off or fail over; max_tokens → continue; refusal → no blind retry
topic::claude::reliability::circuit-breakers      # trip on repeated 5xx/529, fail fast to the fallback, half-open probe before closing
topic::claude::reliability::graceful-degradation  # smaller model, cached or retrieval-only answer, queue for later, human handoff; tell the user
topic::claude::reliability::platform-failover     # fail over across model, region, or platform (API, Bedrock, Vertex, Foundry); feature parity, separate quotas
topic::claude::reliability::idempotency           # idempotency keys on side-effecting tools so retries and replayed steps don't act twice
topic::claude::reliability::durable-execution     # persist loop state after each step; resume on another worker; pin the model for the run's lifetime
```

---

## Scale, Latency, and Capacity

```
topic::claude::scale::binding-constraint  # find the limit that binds first (RPM, ITPM, OTPM, latency, cost) before optimizing
topic::claude::scale::capacity-planning   # peak RPM/ITPM/OTPM vs tier limits; cache-aware ITPM; limit increases; batch to flatten peaks
topic::claude::scale::queueing            # request queues and worker pools; backpressure as 429s rise; interactive work ahead of background work
topic::claude::scale::multi-tenancy       # per-tenant quotas and rate limits; noisy-neighbor protection; tenant data never mixed in prompts, memory, or indexes
topic::claude::scale::latency             # TTFT vs total latency; output length dominates; streaming, caching, smaller model, lower effort, fast mode, parallel tools
```

---

## Release and Change Management

```
topic::claude::release::progressive-rollout  # canary or percentage rollout of prompt, model, or tool changes; compare to control; automatic rollback criteria
topic::claude::release::rollback             # prior prompt, tool schemas, and model pin kept deployable; switch back by config, not a redeploy
topic::claude::release::schema-versioning    # versioned tool and MCP schemas; additive changes; deprecate fields before removing them
topic::claude::release::model-migration      # a new model version: pin, re-tune prompts, re-baseline evals, or defer; shadow traffic; retirement dates
```

---

## Security

Application security for systems that use Claude.

```
topic::claude::security::prompt-injection      # direct and indirect injection; hidden text in web pages or documents
topic::claude::security::untrusted-content     # keep retrieved content separate from instructions; treat it as data
topic::claude::security::injection-non-fixes   # temperature, polite system prompts, bigger models don't stop injection
topic::claude::security::jailbreaks            # jailbreak defense; harmlessness screens
topic::claude::security::prompt-leak           # reducing system-prompt leakage
topic::claude::security::data-leakage          # preventing sensitive data exfiltration
topic::claude::security::pii                   # anonymize before upload; asking Claude not to retain it is not a control
topic::claude::security::least-privilege       # remove tools an agent doesn't need; logging is only compensating
topic::claude::security::guardrail-layering    # input screening, output screening, tool-call authorization
topic::claude::security::deterministic-checks  # deterministic vs model-based checks; fail closed
topic::claude::security::destructive-actions   # hooks and approvals block destructive actions
topic::claude::security::secrets               # API keys out of code and prompts; env vars, vaults, rotation
topic::claude::security::identity              # authn/authz; scoped identity; access approval and monitoring
topic::claude::security::auth-gaps             # analyze authn/authz requirements for gaps
topic::claude::security::sandboxing            # isolate code execution and agent environments
topic::claude::security::threat-modeling       # entry points, tools, data stores, trust boundaries; rank threats by likelihood × impact
topic::claude::security::owasp-llm-top10       # OWASP Top 10 for LLM Applications (2025): prompt injection, excessive agency, improper output handling, unbounded consumption, …
topic::claude::security::lethal-trifecta       # private data + untrusted content + external communication in one agent = an exfiltration path; remove one leg
topic::claude::security::memory-poisoning      # injected content saved to memory or a knowledge store resurfaces in later sessions
topic::claude::security::supply-chain          # third-party Skills, plugins, and connectors in Claude products: provenance, pinned versions, review, allowlists
topic::claude::security::resource-exhaustion   # token and quota exhaustion: oversized inputs, runaway loops; max_tokens, per-user limits, loop budgets
topic::claude::security::pii-redaction         # redact before sending or logging: patterns plus NER, free-text fields included, reversible tokens
topic::claude::security::filter-tuning         # false positives vs false negatives in input and output screens; thresholds set per risk on labeled sets
topic::claude::security::red-team-exercises    # plan an exercise: threat model, attack library (direct and indirect injection, tool abuse), success criteria, findings → evals
topic::claude::security::agent-audit-logs      # log every agent action: identity, tool, arguments, approval, result; tamper-evident and retained
topic::claude::security::key-architecture      # server-side proxy, never keys in client apps; workspace keys vs Admin API keys; a key per environment; usage monitoring
```

---

## Governance, Risk, and Responsible Use

```
topic::claude::governance::use-case-fit           # classify a use case: appropriate, appropriate with safeguards, inappropriate
topic::claude::governance::org-policy             # following organizational AI policies
topic::claude::governance::data-sensitivity       # what can be shared with Claude; data classification
topic::claude::governance::regulation             # privacy and regulatory constraints
topic::claude::governance::compliance-frameworks  # GDPR, HIPAA, FedRAMP implications
topic::claude::governance::compliance-mapping     # each obligation → control → owner → evidence
topic::claude::governance::verification           # fact-check claims against primary sources before acting
topic::claude::governance::human-review           # when human review is required
topic::claude::governance::risk-tiering           # route review by confidence, reversibility, cost of error
topic::claude::governance::failure-modes          # LLM risks, limitations, and failure modes
topic::claude::governance::bias-fairness          # where unequal outcomes arise
topic::claude::governance::transparency           # explanations for users, regulators, and debuggers
topic::claude::governance::usage-policy           # Anthropic Usage Policy
topic::claude::governance::nist-ai-rmf            # NIST AI RMF 1.0: Govern, Map, Measure, Manage; Generative AI Profile (NIST AI 600-1)
topic::claude::governance::gap-diagnosis          # misuse traced to a policy gap (no rule exists) vs a training gap (the rule is unknown or unclear)
```

---

## Safety and Alignment

How Anthropic builds Claude to be safe, and what training covers versus what the app must still enforce.

```
topic::claude::safety::constitutional-ai      # principle-based self-critique training
topic::claude::safety::rlhf                   # reinforcement learning from human feedback
topic::claude::safety::harmlessness           # avoiding harmful output
topic::claude::safety::helpfulness            # safety balanced with real usefulness
topic::claude::safety::honesty                # calibration and non-deception
topic::claude::safety::refusals               # when and why Claude declines; refusal categories
topic::claude::safety::responsible-scaling    # Responsible Scaling Policy; ASL levels
topic::claude::safety::red-teaming            # adversarial testing before release
topic::claude::safety::training-vs-app-layer  # what training reduces vs what the app must enforce
topic::claude::safety::human-oversight        # humans informed and in control
```

---

## Deployment Platforms

```
topic::claude::cloud::options                 # Claude API, Claude Platform on AWS, Bedrock, Google Cloud Vertex AI, Microsoft Foundry
topic::claude::cloud::selection-criteria      # latency, compliance, data residency, procurement, cost
topic::claude::cloud::feature-gaps            # some features ship on the first-party API first
topic::claude::cloud::bedrock::overview       # Amazon Bedrock; Messages API vs legacy InvokeModel/Converse
topic::claude::cloud::bedrock::auth           # IAM roles; SigV4
topic::claude::cloud::bedrock::model-ids      # anthropic.claude-… IDs; inference profiles
topic::claude::cloud::bedrock::vs-direct-api  # feature and billing differences
topic::claude::cloud::vertex::overview        # Google Cloud Vertex AI ("Agent Platform"); rawPredict
topic::claude::cloud::vertex::auth            # ADC; service accounts
topic::claude::cloud::vertex::vs-direct-api   # feature differences
topic::claude::cloud::foundry                 # Microsoft Foundry; Azure billing
topic::claude::cloud::platform-on-aws         # Anthropic-operated platform with AWS IAM and billing (2026)
topic::claude::cloud::regional-pricing        # regional endpoints cost +10%
```

---

## Platform Administration

Developer Platform (console) org management.

```
topic::claude::admin::workspaces         # workspaces separate keys, limits, and caches
topic::claude::admin::admin-api          # programmatic users, invites, workspaces, keys
topic::claude::admin::usage-cost-api     # usage and cost reports
topic::claude::admin::workload-identity  # Workload Identity Federation instead of static keys
topic::claude::admin::data-residency     # inference_geo; workspace geo settings
topic::claude::admin::zdr                # zero data retention eligibility per feature
topic::claude::admin::compliance-api     # activity feed and content access for audit
topic::claude::admin::spend-limits       # spend limits and alerts
```

---

## Solution Design and Delivery

The architect and business layer: framing, designing, and delivering Claude solutions with stakeholders.

```
topic::claude::solution::problem-framing                 # turn a business problem into a Claude solution
topic::claude::solution::work-split                      # what Claude does, what systems do, what humans do
topic::claude::solution::value-pillars                   # efficiency, transformation, productivity, cost, SLAs
topic::claude::solution::end-to-end                      # input → processing → output → feedback loop
topic::claude::solution::pattern-choice                  # augmented call vs workflow vs agent — each costs more
topic::claude::solution::entry-points                    # claude.ai, API, SDK, Claude Code, MCP — which layer to customize
topic::claude::solution::interpretation-across-surfaces  # how instructions apply across Claude Code, Desktop, claude.ai, API
topic::claude::solution::requirements                    # functional and infrastructure requirements
topic::claude::solution::sdlc                            # lifecycle frameworks; version control; code review
topic::claude::solution::production-readiness            # retries, fallbacks, circuit breakers, latency budgets
topic::claude::solution::accuracy-latency                # justify accuracy vs latency settings
topic::claude::solution::observability                   # monitoring at scale
topic::claude::solution::workflow-integration            # augment vs redesign existing workflows
topic::claude::solution::individual-to-team              # from individual use to team use
topic::claude::solution::accelerators                    # reusable agent templates, MCP servers, eval suites
topic::claude::solution::surface-runtime-fit             # surface (API, Bedrock, Vertex, Foundry) × runtime (own loop, Agent SDK, headless Claude Code, Managed Agents): state ownership, sandbox, feature lag
topic::claude::solution::first-failure                   # which component fails first under load or adversarial input: rate limits, context, tool latency, injection surface
topic::claude::solution::llm-gateway                     # a central gateway in front of Claude calls: key custody, routing, quotas, logging, provider failover
topic::claude::delivery::discovery                       # structured discovery with non-technical stakeholders
topic::claude::delivery::tradeoff-communication          # present trade-offs as cost, risk, effort to reverse
topic::claude::delivery::expectations                    # value and limits explained to stakeholders
topic::claude::delivery::feedback-loops                  # stakeholder feedback; SLA breach triggers
topic::claude::delivery::documentation                   # architecture docs; implementation guidance
topic::claude::delivery::lifecycle                       # discovery → design → handoff → monitoring → iteration
topic::claude::delivery::team-enablement                 # team config, rollout, skills distribution, spend controls
topic::claude::delivery::multi-deployment                # several deployments with separate data and identity boundaries
topic::claude::delivery::sla-commitments                 # SLAs you can't back: latency on batch work, 100% accuracy, uptime above the provider's, identical outputs
topic::claude::delivery::decision-records                # ADRs: context, decision, alternatives, consequences for model, runtime, and data choices
topic::claude::delivery::operational-handoff             # runbooks, dashboards, alert owners, escalation paths, and eval suites handed to the operating team
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Claude

Working with Claude well is judgment-heavy: the hard questions are rarely "what is X" and almost always "which fix
comes *first*" or "which option is *most* appropriate", so a deck of `bloom::remember` cards doesn't transfer. One
pattern recurs across the docs and real failures: the **deterministic, structural** fix beats the **prompt-level**
fix (hooks over instructions, scoped tools over warnings, explicit criteria over "be careful", an independent reviewer
over self-review). Write `bloom::evaluate` cards that make you choose between the two, and `bloom::analyze` cards that
locate the failing stage: a misrouted tool, a lossy summary, a stale index, a narrow decomposition.

| Level               | Example card                                                                                                                                |
|---------------------|---------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which `stop_reason` tells an agentic loop to run tools and continue?                                                                        |
| `bloom::understand` | Why does a prompt instruction to verify identity before refunds still fail sometimes, when a hook never does?                               |
| `bloom::apply`      | Write a path-scoped rule that applies test conventions to every `**/*.test.tsx` file                                                        |
| `bloom::analyze`    | A research system's report misses whole subtopics, though each subagent did its job. Find the root cause                                    |
| `bloom::evaluate`   | Agents call `get_customer` and `lookup_order` interchangeably. Choose the first fix: descriptions, few-shot, a router, or merging the tools |
