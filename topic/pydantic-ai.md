# Pydantic AI Tag Taxonomy

Tag taxonomy for Pydantic AI — the type-safe agent framework from the Pydantic team — following the
`topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::pydantic-ai` — all Pydantic AI knowledge lives under this single root. Search with
`tag:topic::pydantic-ai*` to find every card in the ecosystem.

**Scope:** Covers Pydantic AI as the framework you actually build agents with: the `Agent` object and its run methods,
models and providers, instructions and prompts, dependency injection through `RunContext`, tools and toolsets, MCP as
a client and a server, structured output and its three modes, streaming, message history, usage limits and model
settings, retries and error handling, multi-agent composition, `pydantic-graph`, durable execution, testing with
`TestModel` and `FunctionModel`, evaluation with `pydantic-evals`, observability through Logfire and OpenTelemetry,
deployment surfaces, the safety questions an agent raises, and the failures that only appear once a real model is on
the other end. LLM theory, prompt-engineering technique, RAG architecture, and the Pydantic validation library itself
are out of scope — see related files. `tag:topic::pydantic*` matches both this root and `topic::pydantic`; use
`tag:topic::pydantic-ai::*` for this framework alone and `tag:topic::pydantic::*` for the validation library alone. An
agent is an ordinary program with one slow, costly, non-deterministic component, so the file stresses the guards the
framework leaves to you: usage limits, retry caps, output validators, evals, and human approval.

**Version:** Tags target **Pydantic AI v1** (the API froze in 2025 after a fast-moving 0.x line) with **Pydantic v2**
underneath. Pre-1.0 material is common and misleading: `result_type` became `output_type`, `result.data` became
`result.output`, `@agent.result_validator` became `@agent.output_validator`, and usage fields were renamed. Provider
capabilities move independently of the framework — structured output, thinking parts, and built-in server-side tools
appear per model, and the abstraction reports what a model cannot do rather than emulating it. `pydantic-graph`,
`pydantic-evals`, and `clai` ship as separate packages on their own cadence.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. `tools::*`, `output::*`,
`gotchas::*`, and `messages::*` each earn their own subtree; individual providers stay inside `models::*` rather than
growing a fourth level.

**Related files:**

- `pydantic.md` — `topic::pydantic::*` — owns the validation library every output model, tool schema, and settings object is built from (a discriminated union is there; an `output_type` union is here)
- `ai.md` — `topic::ai::agent::*`, `topic::ai::prompt::*`, `topic::ai::rag::*` — owns agent theory (ReAct, planning loops, tool-use patterns), prompting technique, and RAG architecture; if a fact survives switching to LangGraph it belongs there
- `fastmcp.md` — `topic::fastmcp::*` — owns MCP server authorship; this file's `mcp::*` owns the client half (attaching a server, lifecycle, sampling, trust); they meet at `tag:topic::pydantic-ai::mcp* or tag:topic::fastmcp::tools*`
- `langgraph.md` / `langchain.md` — `topic::langgraph::*` / `topic::langchain::*` — the other Python agent stack; `langgraph.md` owns `StateGraph`, channels, reducers, checkpointers, and the Platform, while `graph::*` here owns `pydantic-graph` and `vs::langgraph` holds the comparison cards
- `ollama.md` — `topic::ollama::*` — owns the Ollama server and its `/v1` endpoints (and what they don't support); `models::openai-compatible` here keeps pointing an Agent at it

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [The Agent](#the-agent)
- [Models and Providers](#models-and-providers)
- [Instructions and Prompts](#instructions-and-prompts)
- [Dependencies and RunContext](#dependencies-and-runcontext)
- [Tools](#tools)
- [Toolsets](#toolsets)
- [MCP Integration](#mcp-integration)
- [Structured Output](#structured-output)
- [Streaming](#streaming)
- [Messages and History](#messages-and-history)
- [Usage, Limits, and Settings](#usage-limits-and-settings)
- [Errors and Retries](#errors-and-retries)
- [Multi-Agent Systems](#multi-agent-systems)
- [pydantic-graph](#pydantic-graph)
- [Durable Execution](#durable-execution)
- [Testing](#testing)
- [Evaluations](#evaluations)
- [Observability](#observability)
- [Deployment and Interfaces](#deployment-and-interfaces)
- [Safety and Trust](#safety-and-trust)
- [Pydantic AI vs the Alternatives](#pydantic-ai-vs-the-alternatives)
- [Gotchas and Common Pitfalls](#gotchas-and-common-pitfalls)
- [Ecosystem](#ecosystem)
- [Real-World Patterns](#real-world-patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

```
topic::pydantic-ai::concepts::what-is             # Pydantic AI: an agent framework from the Pydantic team — typed LLM applications with the validation library at the center
topic::pydantic-ai::concepts::fastapi-feeling     # the stated goal is "FastAPI for GenAI": type hints, dependency injection, editor support, and a small surface that stays out of the way
topic::pydantic-ai::concepts::model-agnostic      # one Agent API across OpenAI, Anthropic, Google, Groq, Bedrock, Mistral, Cohere, and local models — the provider is a string, not an architecture
topic::pydantic-ai::concepts::validation-core     # the model's answer is validated by Pydantic: it becomes a typed object or a retry, never a raw dict you hope is right
topic::pydantic-ai::concepts::python-control-flow # control flow is ordinary Python — if, for, try — instead of a graph DSL you must learn before writing anything
topic::pydantic-ai::concepts::agent-is-container  # an Agent is a reusable container of model, instructions, tools, dependency type, and output type — built once, like a FastAPI app
topic::pydantic-ai::concepts::generic-types       # Agent[DepsT, OutputT] is generic, so a mismatched dependency or output is a type error before a token is spent
topic::pydantic-ai::concepts::stateless-runs      # agents are stateless between runs: conversation state lives in the message history you pass in, never inside the agent object
topic::pydantic-ai::concepts::run-loop            # the loop is: call the model, run any tool calls it requested, feed the results back, repeat until it returns a final output
topic::pydantic-ai::concepts::v1                  # v1 (2025) froze the API after a fast-moving 0.x — older tutorials use result_type, result.data, and @agent.result_validator
topic::pydantic-ai::concepts::packages            # pydantic-ai bundles everything; pydantic-ai-slim takes per-provider extras — plus pydantic-graph, pydantic-evals, and the clai CLI
topic::pydantic-ai::concepts::durable-story       # the same agent code runs under Temporal, DBOS, Prefect, or Restate when a run must survive a process dying
topic::pydantic-ai::concepts::observability-first # instrumentation is part of the framework, not an add-on: an agent you cannot trace is an agent you cannot improve
topic::pydantic-ai::concepts::when-to-use         # right when you want typed outputs, real tools, and plain Python; wrong when you need a visual workflow runtime or a huge prebuilt-chain catalog
```

---

## The Agent

```
topic::pydantic-ai::agent::construct          # Agent('anthropic:claude-sonnet-5', instructions=..., deps_type=Deps, output_type=Answer) — everything the agent is, in one call
topic::pydantic-ai::agent::module-level       # define the agent at import time and reuse it; building one per request recompiles tool schemas on every call
topic::pydantic-ai::agent::run                # await agent.run(prompt): the async entry point, returning a result with .output, .usage(), and the messages
topic::pydantic-ai::agent::run-sync           # agent.run_sync(): the same run without an event loop — for scripts, notebooks, and tests
topic::pydantic-ai::agent::run-stream         # agent.run_stream(): an async context manager yielding output as it is produced
topic::pydantic-ai::agent::iter               # agent.iter(): step through the run node by node — the introspection hook when you need to see inside the loop
topic::pydantic-ai::agent::output-typed       # result.output is typed as OutputT, which is the entire payoff of declaring output_type
topic::pydantic-ai::agent::per-run-overrides  # model, output_type, deps, usage limits, and model settings can all be given per run — the agent's values are defaults
topic::pydantic-ai::agent::override           # agent.override(model=..., deps=...) as a context manager: the seam that makes testing and staging swaps trivial
topic::pydantic-ai::agent::name               # name= appears in traces and logs; an unnamed agent produces spans nobody can attribute
topic::pydantic-ai::agent::retries            # retries= sets the default retry budget shared by tools and output validation
topic::pydantic-ai::agent::toolsets           # toolsets= attaches whole collections of tools, including MCP servers, alongside the decorated ones
topic::pydantic-ai::agent::history-processors # history_processors= runs before every model call to trim, summarize, or redact the conversation
topic::pydantic-ai::agent::instrument         # instrument=True per agent, or Agent.instrument_all() globally, emits OpenTelemetry spans
topic::pydantic-ai::agent::context-manager    # use the agent as an async context manager when it owns MCP subprocesses or pooled clients, so they start and stop once
topic::pydantic-ai::agent::narrow-agents      # one agent per task with tight instructions and a short tool list beats a general-purpose agent with thirty tools
```

---

## Models and Providers

```
topic::pydantic-ai::models::string-names        # 'openai:gpt-4o', 'anthropic:claude-sonnet-5', 'google-gla:gemini-2.5-pro' — provider:model strings resolved into Model objects
topic::pydantic-ai::models::model-objects       # instantiate OpenAIChatModel, AnthropicModel, and friends directly when you need a custom client, base URL, or profile
topic::pydantic-ai::models::providers           # the Provider holds credentials, base URL, and the HTTP client — the split that lets one model class serve many gateways
topic::pydantic-ai::models::api-keys            # keys are read from environment variables by default; type them into a settings model rather than reading os.environ inline
topic::pydantic-ai::models::openai-compatible   # Ollama, OpenRouter, vLLM, Together, Azure: anything OpenAI-compatible is the OpenAI model class with a different base URL
topic::pydantic-ai::models::fallback            # FallbackModel tries models in order on failure — provider outage handling that stays out of your business logic
topic::pydantic-ai::models::settings            # ModelSettings(temperature, max_tokens, timeout, seed, parallel_tool_calls) applied per agent or per run
topic::pydantic-ai::models::profiles            # a model profile describes what the model supports — schema strictness, tool-call style — which is why the same code survives a provider swap
topic::pydantic-ai::models::capabilities-differ # structured output, thinking, and built-in tools are provider-specific; the abstraction reports the gap instead of faking the feature
topic::pydantic-ai::models::thinking            # reasoning models return ThinkingPart content: surfaced rather than discarded, billed rather than free
topic::pydantic-ai::models::builtin-tools       # WebSearchTool, CodeExecutionTool, UrlContextTool, ImageGenerationTool execute on the provider's side, outside your process and your credentials
topic::pydantic-ai::models::multimodal          # ImageUrl, AudioUrl, VideoUrl, DocumentUrl, and BinaryContent as user prompt parts — the input side of multimodality
topic::pydantic-ai::models::direct              # pydantic_ai.direct.model_request(): one typed model call with no agent, no tools, and no loop
topic::pydantic-ai::models::test-models         # TestModel and FunctionModel replace the provider entirely: no network, no key, no non-determinism
topic::pydantic-ai::models::choosing            # pick per task — a small fast model for routing and extraction, a large one for reasoning; the agent makes the swap a one-line change
topic::pydantic-ai::models::pin-versions        # pin model versions in production: a moving "latest" alias changes cost, latency, and tool-calling behavior without a deploy
```

---

## Instructions and Prompts

```
topic::pydantic-ai::prompt::instructions           # instructions= is the modern system prompt: applied to THIS run and deliberately not carried inside message history
topic::pydantic-ai::prompt::system-vs-instructions # system_prompt is preserved in history, instructions are not — the difference decides what a resumed conversation still believes
topic::pydantic-ai::prompt::dynamic                # @agent.instructions and @agent.system_prompt on a function: text built per run from RunContext and deps
topic::pydantic-ai::prompt::composition            # static strings and dynamic functions concatenate in declaration order, so the final prompt is assembled, not written in one place
topic::pydantic-ai::prompt::user-prompt            # the run's prompt argument is the user message: a string, or a sequence of parts when the input is multimodal
topic::pydantic-ai::prompt::volatile-facts         # today's date, the user's tier, the current feature flags belong in dynamic instructions — a hardcoded fact goes stale silently
topic::pydantic-ai::prompt::docstrings-are-prompt  # tool docstrings and output-model field descriptions are part of what the model reads: write them for the model, not only for colleagues
topic::pydantic-ai::prompt::schema-over-prose      # describe the shape in the output model, not in prose — the schema is enforced, the prose is a suggestion
topic::pydantic-ai::prompt::not-a-boundary         # instructions are not a security boundary: any text a tool returns can attempt to override them
topic::pydantic-ai::prompt::versioned-with-code    # keep prompts in the module beside the agent: a prompt edit is a behavior change and deserves review and an eval run
```

---

## Dependencies and RunContext

```
topic::pydantic-ai::deps::deps-type          # deps_type= declares the dependency type and makes the agent generic over it, so every use is type-checked
topic::pydantic-ai::deps::dataclass          # a dataclass holding the HTTP client, database session, settings, and current user — one object assembled per run
topic::pydantic-ai::deps::run-context        # RunContext[Deps] is handed to tools, dynamic instructions, and output validators; ctx.deps is the typed payload
topic::pydantic-ai::deps::context-fields     # RunContext also exposes model, usage, prompt, messages, run_step, tool_call_id, and retry — the run's own state
topic::pydantic-ai::deps::per-run            # deps are passed at run time, never baked into the agent — that is exactly what makes one agent object serve every request
topic::pydantic-ai::deps::not-globals        # injecting dependencies instead of reaching for module globals is what makes an agent testable without monkeypatching
topic::pydantic-ai::deps::override           # agent.override(deps=FakeDeps(...)) replaces the entire dependency graph inside a with block
topic::pydantic-ai::deps::lifespan-resources # create clients and pools in the application lifespan and pass them in; opening a connection inside a tool is a per-call cost
topic::pydantic-ai::deps::request-scope      # in a web service the deps object is request-scoped — usually the very object the framework already builds per request
topic::pydantic-ai::deps::authz-carrier      # deps carry the caller's identity and permissions, which is how a tool can authorize before it acts
```

---

## Tools

```
topic::pydantic-ai::tools::decorator             # @agent.tool for a tool that needs RunContext; @agent.tool_plain for one that does not
topic::pydantic-ai::tools::schema-from-signature # the signature becomes the JSON Schema, and arguments are validated by Pydantic before your function body runs
topic::pydantic-ai::tools::docstring-args        # the docstring's summary and argument descriptions are extracted into the schema the model reads when deciding what to call
topic::pydantic-ai::tools::return-values         # return anything serializable; returning a Pydantic model gives the next model call structure instead of prose
topic::pydantic-ai::tools::tools-arg             # tools=[...] and Tool(...) objects for tools defined elsewhere and shared between agents
topic::pydantic-ai::tools::prepare               # prepare= decides per step whether a tool is offered and with what schema — the hook for permissions and staged workflows
topic::pydantic-ai::tools::prepare-tools         # prepare_tools= filters or rewrites the entire tool list before each model request
topic::pydantic-ai::tools::model-retry           # raise ModelRetry inside a tool to send the model a corrective message and let it try again — cooperative failure, not an exception
topic::pydantic-ai::tools::retries               # retries= caps those attempts per tool and per agent; without a cap a confused model loops until something else stops it
topic::pydantic-ai::tools::exceptions            # an unhandled exception aborts the run: catch what the model could recover from and translate it into ModelRetry deliberately
topic::pydantic-ai::tools::async                 # async tools run on the event loop; blocking I/O inside a sync tool stalls everything else the run is doing
topic::pydantic-ai::tools::parallel              # a model can request several tool calls in one step and they execute concurrently — tools must be safe to run in parallel
topic::pydantic-ai::tools::granularity           # few coarse, well-named tools beat many fine-grained ones: every description competes for attention in the context window
topic::pydantic-ai::tools::naming                # the tool name and description ARE the documentation the model reads; vague naming produces confidently wrong calls
topic::pydantic-ai::tools::output-size           # a tool returning 50k tokens of JSON poisons the context — paginate, summarize, or return an identifier the model can look up
topic::pydantic-ai::tools::side-effects          # a writing tool must be idempotent or guarded: the model may call it twice, and a retry will call it again
topic::pydantic-ai::tools::builtin-vs-own        # provider built-in tools run server-side with the provider's access; your tools run in your process with your credentials
topic::pydantic-ai::tools::deferred              # deferred tools hand a call back to the caller — how a tool runs in the frontend, or waits for a human, without blocking the process
```

---

## Toolsets

```
topic::pydantic-ai::toolsets::concept             # a toolset is a collection of tools an agent can use — the unit of composition above the individual function
topic::pydantic-ai::toolsets::function-toolset    # FunctionToolset groups related functions so several agents can share one capability set
topic::pydantic-ai::toolsets::combined            # CombinedToolset merges several toolsets into the single flat list the model actually sees
topic::pydantic-ai::toolsets::adapters            # FilteredToolset, PrefixedToolset, and RenamedToolset adapt a third-party toolset without forking it
topic::pydantic-ai::toolsets::wrapper             # WrapperToolset intercepts every call: logging, metrics, caching, and rate limiting in one place instead of per tool
topic::pydantic-ai::toolsets::approval            # an approval-requiring toolset pauses on a dangerous call and resumes once a human has decided
topic::pydantic-ai::toolsets::external            # an external toolset describes tools executed somewhere else, so the schema and the execution can live in different processes
topic::pydantic-ai::toolsets::mcp                 # an MCP server is just another toolset, which is what makes a third-party tool catalog a one-line addition
topic::pydantic-ai::toolsets::scope               # scope toolsets per agent instead of giving every agent everything: a shorter tool list measurably improves tool choice
topic::pydantic-ai::toolsets::dynamic-composition # build the toolset from the caller's permissions at run time, so authorization happens before the model can even see the tool
```

---

## MCP Integration

```
topic::pydantic-ai::mcp::what           # Model Context Protocol: a standard for exposing tools, resources, and prompts to any client — this framework is both a client and a server
topic::pydantic-ai::mcp::stdio          # MCPServerStdio launches a local server as a subprocess and speaks over stdin and stdout
topic::pydantic-ai::mcp::http           # MCPServerStreamableHTTP (and the legacy SSE transport) connect to a remote server over HTTP
topic::pydantic-ai::mcp::attach         # pass servers in toolsets= and their tools appear beside your own, with no adapter code
topic::pydantic-ai::mcp::lifecycle      # the connection has a lifespan: use the agent's async context manager so subprocesses start and stop exactly once
topic::pydantic-ai::mcp::sampling       # an MCP server can ask the client's model for a completion — sampling is what lets a server stay model-agnostic
topic::pydantic-ai::mcp::as-server      # the agent itself can be exposed as an MCP server, making it callable from any MCP client including editors
topic::pydantic-ai::mcp::tool-explosion # attaching several servers can add dozens of tools; filter and prefix them or tool selection degrades noticeably
topic::pydantic-ai::mcp::trust          # a server's tool descriptions and results enter your prompt: a hostile or compromised server is a prompt-injection channel with a schema
topic::pydantic-ai::mcp::fastmcp        # FastMCP is the Python framework for writing those servers; this file is the client side of the same protocol
```

---

## Structured Output

```
topic::pydantic-ai::output::default-str        # with no output_type the agent returns a string — plain text is a legitimate answer shape, not a missing feature
topic::pydantic-ai::output::model              # output_type=Answer validates the reply into a Pydantic model, with the schema derived from the class you already wrote
topic::pydantic-ai::output::other-types        # dataclasses, TypedDicts, scalars, and lists work too: anything TypeAdapter can describe can be an output type
topic::pydantic-ai::output::unions             # output_type=[Success, Clarification, Refusal] lets the model pick the shape, and your code branches on the type it gets back
topic::pydantic-ai::output::tool-mode          # ToolOutput: the schema is offered as a tool call — the default, and the mode with the widest provider support
topic::pydantic-ai::output::native-mode        # NativeOutput uses the provider's own structured-output feature: stricter guarantees where it exists, unavailable elsewhere
topic::pydantic-ai::output::prompted-mode      # PromptedOutput puts the schema in the prompt and parses the reply — the fallback for models with neither capability
topic::pydantic-ai::output::functions          # an output function receives the model's arguments and returns the final object: validation and post-processing in one place
topic::pydantic-ai::output::validators         # @agent.output_validator for checks needing deps or I/O — does this row exist, is this SQL safe — raising ModelRetry to send it back
topic::pydantic-ai::output::retry-loop         # a validation failure is not an exception by default: the error text goes back to the model, which tries again
topic::pydantic-ai::output::output-retries     # output_retries caps that loop separately from tool retries, so a stubborn schema failure ends rather than spirals
topic::pydantic-ai::output::descriptions       # field descriptions in the output model steer the model as strongly as the prompt does, and they cannot drift from the code
topic::pydantic-ai::output::optional-fields    # make a field optional when the source may genuinely lack it: a required field the data cannot supply invites an invented value
topic::pydantic-ai::output::schema-complexity  # deep nesting, long enums, and exotic types raise failure rates — the schema is part of the prompt, and simpler schemas win
topic::pydantic-ai::output::text-escape        # including str in an output union gives the model somewhere to go instead of forcing a structure that does not fit the question
topic::pydantic-ai::output::partial-validation # structured output can be validated partially while streaming, so a UI renders fields as they arrive rather than after the last token
```

---

## Streaming

```
topic::pydantic-ai::stream::run-stream    # async with agent.run_stream(...) as result — the streaming counterpart of run(), and a context manager for a reason
topic::pydantic-ai::stream::text-deltas   # stream_text(delta=True) yields increments; without delta you receive cumulative snapshots of the whole text so far
topic::pydantic-ai::stream::structured    # streaming a structured output validates partial JSON as it arrives, so a half-finished object is still a typed object
topic::pydantic-ai::stream::events        # the event stream surfaces tool calls, tool returns, and thinking parts as they happen — what a real UI needs to show progress
topic::pydantic-ai::stream::final-usage   # usage and the complete message list only exist once the stream has been fully consumed
topic::pydantic-ai::stream::consume-fully # abandoning a stream halfway leaves the run incomplete and the history unusable — consume it or cancel it deliberately
topic::pydantic-ai::stream::ui-states     # map events onto UI states (thinking, calling a tool, writing) instead of pouring raw deltas into a chat bubble
topic::pydantic-ai::stream::transport     # streaming out of a web service means SSE or WebSockets, plus a client that can survive a disconnect mid-answer
topic::pydantic-ai::stream::cancel        # a cancelled request should cancel the model call; otherwise you keep paying for tokens nobody will ever read
topic::pydantic-ai::stream::not-always    # streaming is a UX feature with real complexity — a background job or an extraction pipeline does not need it
```

---

## Messages and History

```
topic::pydantic-ai::messages::history             # pass message_history= to continue a conversation: the agent itself remembers nothing between runs
topic::pydantic-ai::messages::all-vs-new          # all_messages() includes the history you supplied; new_messages() is only what this run added — the difference matters when you persist
topic::pydantic-ai::messages::parts               # a message is a list of parts: SystemPromptPart, UserPromptPart, TextPart, ToolCallPart, ToolReturnPart, ThinkingPart, RetryPromptPart
topic::pydantic-ai::messages::request-response    # ModelRequest and ModelResponse alternate — the provider-independent shape every vendor API is mapped onto
topic::pydantic-ai::messages::serialise           # ModelMessagesTypeAdapter dumps and loads history as JSON, which is how a conversation reaches a database and comes back
topic::pydantic-ai::messages::storage             # store the typed messages rather than a rendered transcript: the tool calls and retries are the part you will need when debugging
topic::pydantic-ai::messages::processors          # history processors run before each model call — summarize, drop old turns, or redact before anything leaves the process
topic::pydantic-ai::messages::window              # tool results fill a context window far faster than user turns do, so a trimming policy is a design decision, not an afterthought
topic::pydantic-ai::messages::summarise           # summarizing older turns with a cheap model keeps a long thread coherent at a fraction of the token cost
topic::pydantic-ai::messages::capture             # capture_run_messages() records everything a run sent and received — the first thing to reach for when an answer makes no sense
topic::pydantic-ai::messages::instructions-absent # instructions are re-applied per run and never stored, so editing them silently changes how every old conversation continues
topic::pydantic-ai::messages::cross-agent         # history is provider-independent and can be handed from one agent to another, which is what makes hand-off possible at all
```

---

## Usage, Limits, and Settings

```
topic::pydantic-ai::usage::result-usage # result.usage() reports tokens, requests, and tool calls for the run — the number that turns into a bill
topic::pydantic-ai::usage::limits       # UsageLimits(request_limit=..., total_tokens_limit=...) bounds a run, and is the only real guard against an infinite tool loop
topic::pydantic-ai::usage::exceeded     # exceeding a limit raises rather than truncating, so a runaway agent fails loudly and cheaply instead of quietly and expensively
topic::pydantic-ai::usage::whole-run    # limits apply across every model call the loop makes, not to a single request — that is what makes them a loop guard
topic::pydantic-ai::usage::cost-metric  # tokens per run, per user, and per feature is a product metric; treating it as a debugging detail is how margins disappear
topic::pydantic-ai::usage::max-tokens   # ModelSettings(max_tokens) caps one response; UsageLimits caps the run — different jobs, and both are needed
topic::pydantic-ai::usage::timeouts     # a per-request timeout belongs in ModelSettings; a deadline for the whole run belongs to the caller that started it
topic::pydantic-ai::usage::caching      # provider prompt caching rewards a stable prefix: put volatile content at the end of the prompt, not the beginning
topic::pydantic-ai::usage::streaming    # a streamed run reports usage only at the end, so cost accounting has to wait for the stream to finish
topic::pydantic-ai::usage::as-control   # a usage limit is a safety control as much as a cost control: it bounds any loop a confused or manipulated model can construct
```

---

## Errors and Retries

```
topic::pydantic-ai::errors::model-retry             # ModelRetry is the framework's cooperative failure: your message goes to the model and the loop continues
topic::pydantic-ai::errors::unexpected              # UnexpectedModelBehavior is raised when the model cannot produce a usable answer within the retry budget
topic::pydantic-ai::errors::user-error              # UserError points at your agent definition — a bad output type, a malformed tool — not at the model's behavior
topic::pydantic-ai::errors::http                    # ModelHTTPError carries the provider's status and body: rate limits, overload, and authentication failures all arrive here
topic::pydantic-ai::errors::rate-limits             # 429s need backoff and ideally a FallbackModel; an immediate retry storm makes a rate limit strictly worse
topic::pydantic-ai::errors::transport-retries       # HTTP-level retries with backoff belong in the client transport, underneath the agent, where they cannot multiply with tool retries
topic::pydantic-ai::errors::capture                 # wrap a run in capture_run_messages() so a failure leaves behind the exact conversation that produced it
topic::pydantic-ai::errors::validation-vs-exception # an output validation failure is a retry; the exception you eventually see means every retry was exhausted
topic::pydantic-ai::errors::non-determinism         # the same input can fail once and succeed on retry — alerts must tolerate it and incident reports must include the messages
topic::pydantic-ai::errors::fallback-answer         # decide what the caller gets when the agent gives up: a typed "could not answer" output beats a 500 in almost every product
```

---

## Multi-Agent Systems

```
topic::pydantic-ai::multi::single-first    # one agent with a few good tools solves most problems; add agents when instructions or tool lists genuinely conflict, not for tidiness
topic::pydantic-ai::multi::delegation      # agent delegation: a tool on one agent calls another agent's run() and returns its output as the tool result
topic::pydantic-ai::multi::usage-passing   # pass usage=ctx.usage when delegating so the child's tokens count against the same run limit instead of escaping it
topic::pydantic-ai::multi::deps-passing    # the child agent has its own deps type: give it what it needs rather than handing over the parent's entire dependency object
topic::pydantic-ai::multi::handoff         # programmatic hand-off: ordinary Python decides which agent runs next, which is usually clearer than letting a model route
topic::pydantic-ai::multi::history-sharing # pass message history when the next agent needs the conversation, and a summary when it only needs the conclusion
topic::pydantic-ai::multi::specialisation  # agents specialize by instructions, tools, and output type — a router choosing between them is just a classification problem
topic::pydantic-ai::multi::graph-when      # once the flow becomes a state machine with cycles, persistence, and pauses, that is pydantic-graph's job rather than nested calls
topic::pydantic-ai::multi::cost-multiplies # every extra agent is another model call: a three-agent chain triples latency and cost before it improves a single answer
topic::pydantic-ai::multi::observability   # name and instrument every agent, or a multi-agent failure is an unreadable trace with no idea which step went wrong
```

---

## pydantic-graph

```
topic::pydantic-ai::graph::package        # pydantic-graph is a separate, agent-agnostic package: a typed async state machine that knows nothing about LLMs
topic::pydantic-ai::graph::nodes          # a node is a BaseNode subclass whose run() returns the next node — the graph is written as classes, not assembled by a builder
topic::pydantic-ai::graph::end            # returning End(value) terminates the run and produces the graph's typed result
topic::pydantic-ai::graph::state          # GraphRunContext carries typed state that nodes read and update as the run progresses
topic::pydantic-ai::graph::typed-edges    # the return annotation of run() declares which nodes may follow, so the graph's shape is checked statically rather than at 3am
topic::pydantic-ai::graph::run-iter       # graph.run() and graph.iter(): the same execute-versus-step-through pair the agent exposes, for the same reasons
topic::pydantic-ai::graph::persistence    # state persistence — in memory, in a file, or in your own store — lets a run stop in one process and resume in another
topic::pydantic-ai::graph::interrupt      # pausing between nodes is the mechanism behind human-in-the-loop steps and workflows that span days
topic::pydantic-ai::graph::mermaid        # the graph renders itself as a Mermaid diagram: documentation that cannot drift away from the code
topic::pydantic-ai::graph::agent-is-graph # the agent's own run loop IS one of these graphs, which is exactly what agent.iter() lets you walk
topic::pydantic-ai::graph::when           # use it when control flow is genuinely a state machine; a linear pipeline is better written as a function
topic::pydantic-ai::graph::vs-langgraph   # same problem space as LangGraph, with typed node classes and Python control flow instead of a graph-building API
```

---

## Durable Execution

```
topic::pydantic-ai::durable::why           # an agent run lasts seconds to minutes and can fail anywhere; durable execution replays it without repeating the work that already succeeded
topic::pydantic-ai::durable::integrations  # Temporal, DBOS, Prefect, and Restate integrations wrap an existing agent rather than requiring it to be rewritten
topic::pydantic-ai::durable::determinism   # the workflow half must be deterministic, so model calls and tool I/O run as activities whose results are recorded and replayed
topic::pydantic-ai::durable::boundaries    # deciding what is workflow code and what is activity code is the real design work the integration forces into the open
topic::pydantic-ai::durable::serialisation # everything crossing that boundary must serialize, which makes deps and outputs part of a durable contract you cannot casually change
topic::pydantic-ai::durable::retries       # the platform's retry policy sits above the agent's own retries — two retry layers need one owner and one budget
topic::pydantic-ai::durable::human-in-loop # a durable run can wait days for an approval without holding a process, a connection, or a container open
topic::pydantic-ai::durable::observability # durable runs emit the same OpenTelemetry spans, correlated by workflow id, so the trace survives the replay
topic::pydantic-ai::durable::cost          # durability adds infrastructure, latency, and constraints: use it for long, expensive, or side-effecting runs, not for a chat endpoint
topic::pydantic-ai::durable::alternative   # a queue plus idempotent handlers is the simpler answer when the run is short and the work is safely repeatable
```

---

## Testing

```
topic::pydantic-ai::test::test-model           # TestModel calls every available tool with generated arguments and returns a canned output — a wiring smoke test with no network
topic::pydantic-ai::test::function-model       # FunctionModel takes a function that decides the response: scripted, deterministic model behavior for the case you actually care about
topic::pydantic-ai::test::allow-model-requests # set models.ALLOW_MODEL_REQUESTS = False so a stray real call fails the suite instead of quietly billing you
topic::pydantic-ai::test::override             # agent.override(model=..., deps=...) swaps the model and the whole dependency graph inside a with block
topic::pydantic-ai::test::assert-messages      # assert on the message list — this tool was called, with these arguments, in this order — never on the model's prose
topic::pydantic-ai::test::capture              # capture_run_messages() gives a test the same evidence a production failure would produce
topic::pydantic-ai::test::snapshot             # inline-snapshot and dirty-equals keep long message assertions readable and mechanically updatable
topic::pydantic-ai::test::tools-directly       # tools are ordinary functions: test them without a model at all, and keep the agent test thin
topic::pydantic-ai::test::unit-vs-eval         # deterministic tests check wiring and code paths; whether the agent is any GOOD is an evaluation, and no amount of unit tests answers it
topic::pydantic-ai::test::live-tests           # a small marked set of live-model tests, excluded from the default run, catches schema and provider drift that fakes cannot
topic::pydantic-ai::test::fixtures             # build deps as fixtures so one set of fakes serves every agent test in the suite
topic::pydantic-ai::test::flakiness            # never assert on exact wording: assert on structure, types, and tool behavior, which is what you actually depend on
```

---

## Evaluations

```
topic::pydantic-ai::evals::package         # pydantic-evals is a separate package for measuring agent quality — the counterpart to pytest, not a replacement for it
topic::pydantic-ai::evals::dataset-case    # a Dataset of Cases: inputs, optional expected output, and metadata — the unit of measurement for a non-deterministic system
topic::pydantic-ai::evals::evaluators      # built-in evaluators (IsInstance, EqualsExpected, Contains) plus your own subclass for the domain rules that actually matter
topic::pydantic-ai::evals::llm-judge       # LLMJudge scores an answer against a rubric with a model: useful, noisy, and itself a thing that needs validating
topic::pydantic-ai::evals::custom          # a custom evaluator is a class with an evaluate() method; a deterministic check beats a judged one wherever one exists
topic::pydantic-ai::evals::report          # evaluate() produces a report of per-case results, scores, assertions, and durations — the artifact you compare between runs
topic::pydantic-ai::evals::ci              # run a small fixed dataset in CI so a prompt, model, or tool change that degrades quality fails the build
topic::pydantic-ai::evals::from-production # build cases from real traffic and especially from real failures; a dataset assembled from imagination measures imagination
topic::pydantic-ai::evals::metrics         # increment_eval_metric() records custom numbers — retries, tool calls, cost — alongside correctness
topic::pydantic-ai::evals::baseline        # compare against a baseline: a score with nothing to compare it to is a number, not a signal
topic::pydantic-ai::evals::variance        # run each case more than once when the model is non-deterministic, and report variance rather than a single flattering number
topic::pydantic-ai::evals::vs-monitoring   # evals measure a candidate before release; observability measures behavior after it — a serious system needs both
```

---

## Observability

```
topic::pydantic-ai::obs::logfire         # Logfire is the first-party integration: logfire.configure() plus instrumentation, and runs appear as traces with no extra code
topic::pydantic-ai::obs::otel            # instrumentation follows the OpenTelemetry GenAI semantic conventions, so any OTel backend works and no vendor is required
topic::pydantic-ai::obs::spans           # each run, model request, and tool call is a span — latency and cost decompose by step without hand-written timing
topic::pydantic-ai::obs::instrument-all  # Agent.instrument_all() turns instrumentation on process-wide instead of remembering it per agent
topic::pydantic-ai::obs::settings        # InstrumentationSettings controls what is captured, including whether message content is recorded at all
topic::pydantic-ai::obs::content-capture # capturing prompts and responses is invaluable in development and a data-protection decision in production
topic::pydantic-ai::obs::pii             # model inputs and outputs are user data: redact before export, or keep traces in a system with the right controls
topic::pydantic-ai::obs::cost-metrics    # token usage on the span turns cost into an ordinary dashboard metric, per feature and per customer
topic::pydantic-ai::obs::triage          # a trace showing the tool call, its arguments, the result, and the retry prompt is what makes a bad answer diagnosable at all
topic::pydantic-ai::obs::correlate       # propagate the incoming request or trace id so an agent run joins the surrounding HTTP request instead of floating alone
```

---

## Deployment and Interfaces

```
topic::pydantic-ai::deploy::fastapi      # an agent behind a FastAPI endpoint: deps built per request, the output model as the response model, streaming over SSE
topic::pydantic-ai::deploy::lifespan     # create HTTP clients and MCP connections in the application lifespan and pass them through deps — never per request
topic::pydantic-ai::deploy::concurrency  # agent runs are I/O bound: concurrency is bounded by provider rate limits and token budgets, not by your CPU count
topic::pydantic-ai::deploy::long-running # a run that takes minutes belongs in a queue or a durable workflow, not inside an HTTP request with a proxy timeout
topic::pydantic-ai::deploy::clai         # clai, the bundled terminal client, runs an agent from the shell; agent.to_cli() does the same for your own agent
topic::pydantic-ai::deploy::a2a          # agent.to_a2a() exposes the agent over the Agent2Agent protocol as an ASGI application
topic::pydantic-ai::deploy::ag-ui        # the AG-UI integration wires an agent to a compatible frontend, including streamed tool and state events
topic::pydantic-ai::deploy::mcp-server   # exposing the agent as an MCP server makes it callable from any MCP client, editors and other agents included
topic::pydantic-ai::deploy::config       # model names, API keys, and limits are configuration: a settings model validated at startup, not strings read at call time
topic::pydantic-ai::deploy::gateway      # an LLM gateway in front of the providers centralizes keys, quotas, caching, and fallback for a fleet of services
```

---

## Safety and Trust

```
topic::pydantic-ai::safety::injection         # prompt injection is the core threat: tool results, retrieved documents, and MCP servers all inject text the model will read as instruction
topic::pydantic-ai::safety::untrusted-output  # treat every model output and every tool result as untrusted input to whatever consumes it next
topic::pydantic-ai::safety::authz-outside     # authorization lives in the tool's code and in the deps, never in the instructions — the model is not an access-control layer
topic::pydantic-ai::safety::least-privilege   # the agent's credentials get the narrowest scope that works: the model decides when to call, so the tool decides what is permitted
topic::pydantic-ai::safety::approval          # human approval on destructive actions, implemented as a deferred tool — not as a prompt asking the model to be careful
topic::pydantic-ai::safety::sandbox           # code execution and shell tools need a sandbox, resource limits, and no production credentials anywhere near them
topic::pydantic-ai::safety::output-handling   # never render model output as HTML or feed it to a shell, an eval, or a SQL string — the classic injection sinks are all still open
topic::pydantic-ai::safety::data-egress       # whatever reaches the prompt reaches the provider: classify the data before it becomes context
topic::pydantic-ai::safety::limits-as-control # usage limits, retry caps, and timeouts bound the blast radius of a confused or manipulated agent
topic::pydantic-ai::safety::logs              # prompts and traces contain everything the model saw, including whatever a tool happened to return — that is a secrets-management problem
```

---

## Pydantic AI vs the Alternatives

```
topic::pydantic-ai::vs::langchain       # LangChain is a large catalog of components with its own abstractions; this is a small typed core plus plain Python
topic::pydantic-ai::vs::langgraph       # LangGraph asks you to model the workflow as a graph up front; here control flow stays in Python, with pydantic-graph available when you want one
topic::pydantic-ai::vs::provider-sdk    # a provider SDK alone is fine for a single call; the agent adds tools, retries, validation, observability, and portability
topic::pydantic-ai::vs::instructor      # instructor also validates LLM output with Pydantic, with a narrower scope: no agent loop, no tools, no toolsets
topic::pydantic-ai::vs::crew-autogen    # role-playing multi-agent frameworks optimize for autonomy and emergent collaboration; this one optimizes for control and types
topic::pydantic-ai::vs::dspy            # DSPy optimizes prompts programmatically — a different axis, and complementary rather than competing
topic::pydantic-ai::vs::llamaindex      # LlamaIndex centers on retrieval and indexing; this framework has no opinion about your data layer and expects a tool
topic::pydantic-ai::vs::mcp             # MCP is a protocol, not a competitor: any framework can speak it, and this one is a client and a server
topic::pydantic-ai::vs::fastapi-analogy # the pitch mirrors FastAPI's — type hints, dependency injection, editor support, a surface that stays out of the way
topic::pydantic-ai::vs::when-not        # not for a single-shot classification, not for a UI-first workflow builder, and not worth a rewrite for a team already deep in another stack
```

---

## Gotchas and Common Pitfalls

```
topic::pydantic-ai::gotchas::v0-names           # result_type, result.data, and @agent.result_validator are pre-1.0 names: tutorials using them either fail or mislead
topic::pydantic-ai::gotchas::agent-per-request  # constructing an Agent inside a request handler rebuilds every tool schema on every call, for no benefit at all
topic::pydantic-ai::gotchas::history-not-kept   # an agent remembers nothing between runs; a "forgetful" agent is almost always a missing message_history argument
topic::pydantic-ai::gotchas::instructions-swap  # replacing system_prompt with instructions changes what a resumed conversation carries, silently and retroactively
topic::pydantic-ai::gotchas::unbounded-loop     # with no usage limit, a model that keeps calling tools keeps spending until a provider, a timeout, or a bill stops it
topic::pydantic-ai::gotchas::tool-exception     # only ModelRetry is a message to the model: any other exception in a tool aborts the run
topic::pydantic-ai::gotchas::retry-storm        # generous retries at the tool, output, and HTTP layers multiply into one very expensive failure
topic::pydantic-ai::gotchas::schema-too-complex # a deeply nested output model with long enums degrades accuracy — the schema is part of the prompt, and the model is reading it
topic::pydantic-ai::gotchas::invented-values    # a required field the source data cannot supply is an invitation to hallucinate; optional fields and unions are the honest encoding
topic::pydantic-ai::gotchas::no-text-option     # an output union with no text option forces the model to answer in a structure that may not fit the question it was asked
topic::pydantic-ai::gotchas::stream-unconsumed  # leaving a stream unconsumed loses the usage, the final messages, and any chance of storing the conversation
topic::pydantic-ai::gotchas::parallel-state     # tools can execute concurrently within one step, so shared mutable state in deps is a race waiting for load
topic::pydantic-ai::gotchas::mcp-lifecycle      # MCP servers started per run leave subprocesses behind; enter the agent's context manager once instead
topic::pydantic-ai::gotchas::thinking-tokens    # reasoning tokens are billed and count toward limits even when you never display a single one of them
topic::pydantic-ai::gotchas::provider-drift     # a model version change alters tool-calling behavior and answer quality — pin versions and keep an eval set to notice
topic::pydantic-ai::gotchas::tests-hit-network  # without ALLOW_MODEL_REQUESTS = False, a test suite can quietly make real provider calls with real money
```

---

## Ecosystem

```
topic::pydantic-ai::ecosystem::pydantic       # the validation library is the foundation: output models, tool schemas, and settings are all ordinary Pydantic
topic::pydantic-ai::ecosystem::logfire        # Logfire for traces, metrics, and cost — same team, one line of setup, and the reference OTel backend for this framework
topic::pydantic-ai::ecosystem::graph-package  # pydantic-graph stands alone: a typed async state machine usable with no LLM in sight
topic::pydantic-ai::ecosystem::evals-package  # pydantic-evals also stands alone and can evaluate anything callable, not only agents from this library
topic::pydantic-ai::ecosystem::fastmcp        # FastMCP for writing the MCP servers an agent consumes as toolsets
topic::pydantic-ai::ecosystem::clai           # clai as a terminal client, and to_cli() to give your own agent the same interface for free
topic::pydantic-ai::ecosystem::mcp-catalogue  # the growing catalog of third-party MCP servers is, in practice, the tool ecosystem
topic::pydantic-ai::ecosystem::otel-backends  # any OpenTelemetry backend works — Logfire, Grafana Tempo, Honeycomb, Datadog — because the spans are standard
topic::pydantic-ai::ecosystem::deps-libraries # httpx, SQLAlchemy, and a settings model are the usual contents of a real deps object
topic::pydantic-ai::ecosystem::examples       # the documented examples (bank support, SQL generation, RAG, chat app) are reference implementations worth reading before writing your own
```

---

## Real-World Patterns

```
topic::pydantic-ai::patterns::typed-extraction  # extraction as a typed function: unstructured text in, a validated model out, with the schema doing most of the instructing
topic::pydantic-ai::patterns::classify-route    # a small model with a Literal output as a router, then the expensive model only on the branch that needs it
topic::pydantic-ai::patterns::rag-tool          # retrieval as a tool the model may call, instead of context stuffed into every prompt whether it is relevant or not
topic::pydantic-ai::patterns::sql-generation    # generate a query, validate it against the real schema in an output validator, and execute it read-only — the validator is the gate
topic::pydantic-ai::patterns::support-agent     # the bank-support shape: deps for the customer and systems, tools for the lookups, a structured answer carrying a risk field
topic::pydantic-ai::patterns::propose-approve   # the agent returns a proposed action object, a human approves it, and the effect happens outside the model loop
topic::pydantic-ai::patterns::chat-service      # a chat endpoint that stores serialized message history per conversation and streams the reply back to the client
topic::pydantic-ai::patterns::background-job    # long agent work in a queue with a durable runner, writing the result somewhere the user can come back to
topic::pydantic-ai::patterns::fallback-chain    # FallbackModel plus a typed error output, so a provider outage degrades the answer instead of failing the request
topic::pydantic-ai::patterns::eval-loop         # ship, collect failures, turn them into eval cases, change the prompt or the tools, re-run the evals — the actual development loop
topic::pydantic-ai::patterns::cost-guardrails   # per-run usage limits, per-user quotas, and a cheaper model on the easy path — cost control designed in, not discovered
topic::pydantic-ai::patterns::prompt-versioning # prompts, tools, and output models are versioned together as code, with an eval run gating the change
topic::pydantic-ai::patterns::thin-agent        # tools that do one thing well and validate their own inputs, leaving the agent as a thin coordinator with little to get wrong
topic::pydantic-ai::patterns::instrument-first  # instrument before tuning: without traces, prompt engineering is guesswork with a very slow feedback loop
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Pydantic AI

Pydantic AI decks fill with `bloom::remember` cards because the API is small and pleasant — which decorator, which
run method, which exception. That knowledge is genuinely quick to acquire and it is not where agents go wrong. The
widest gap is `bloom::analyze`, and here it is unlike any other library in this collection: **the deciding component
is a model, so there is nothing to step through**. The agent returns a plausible, wrong answer and nothing raises.
Was it the instructions, a tool description the model misread, an output schema too complex to fill, a tool result
that quietly told it something false, a context window that dropped the relevant turn, or a model version that
changed last Tuesday? The evidence is not in the code — it is in the message list and the trace: which tools were
offered on that step, what arguments were sent, what came back, and what the retry prompt said. Learning to read that
transcript is the skill, and it is why `messages::capture`, `obs::triage`, and `gotchas::*` carry so much weight.
`bloom::evaluate` is unusually heavy here too, because the framework deliberately declines to decide the expensive
things: one agent or several, which model per step, retry budgets and usage limits, durable execution or a queue,
tests or evals for a given risk. `bloom::apply` is the assembly gap — a real agent is deps plus tools plus an output
type plus limits plus instrumentation, and each part alone looks trivial while the combination is the actual product.
`bloom::understand` stays narrow but load-bearing: the run loop, statelessness between runs, and the fact that a tool
result is just more text the model may or may not believe.

| Level               | Example card type                                                                                                                                                     |
|---------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What is the difference between `instructions` and `system_prompt`?                                                                                                    |
| `bloom::understand` | Why does an agent "forget" the previous turn unless `message_history` is passed back in?                                                                              |
| `bloom::apply`      | Build a support agent: typed deps, two tools, a structured output with a risk field, an output validator, and a usage limit                                           |
| `bloom::analyze`    | The agent answers a question correctly in tests and wrongly in production. Enumerate everything that differs between the two runs and how to tell which one caused it |
| `bloom::evaluate`   | A workflow could be three specialized agents or one agent with six tools. Choose, using cost, latency, and failure-mode criteria                                      |
