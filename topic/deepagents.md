# Deep Agents and Managed Agents Tag Taxonomy

Tag taxonomy for Deep Agents — LangChain's open-source agent harness for long-running, planning, file-using agents —
and for LangSmith Managed Agents, the hosted product that runs the same harness, following the
`topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::deepagents` — all Deep Agents and Managed Agents knowledge lives under this single root. Search with
`tag:topic::deepagents*` to find every card in the ecosystem, and `tag:topic::deepagents::managed*` for Managed Agents
alone.

**Scope:** Covers the Deep Agents harness (Python `deepagents`): what a harness adds over `create_agent`,
`create_deep_agent` and its parameters, models and harness profiles, planning, the filesystem tools and permissions,
backends, sandboxes, code interpreters, subagents (sync, async, dynamic), context management for long-running agents,
memory through `AGENTS.md`, skills through `SKILL.md`, human-in-the-loop, rubrics, browser use, streaming and the
frontend, retrieval, the ACP and AG-UI protocols, production concerns, and Deep Agents Code, the coding-agent CLI. It
also covers LangSmith Managed Agents end to end under `deepagents::managed`: the agent definition and project, Context
Hub sync, connections, MCP and tools, memory layers, the managed sandbox and browser, subagents, caller identity, the
managed runtime, channels, schedules, patterns, the `mda` CLI, deployment, and evals. The `create_agent` framework and
LangChain's built-in middleware are LangChain cards; the LangGraph runtime under the harness (checkpointers, store,
`interrupt()`) and Agent Server itself are LangGraph cards; LangSmith's tracing, evaluation, Context Hub, Sandboxes,
and gateways as products are LangSmith cards (`langchain::langsmith::*`).

**Version:** `deepagents` 0.7.49 (2026-12-10; Python 3.11+), `deepagents-code` 0.2.25, `managed-deepagents` 0.11.2
(beta; 2026-12-13). Sources: docs.langchain.com/oss/python/deepagents, docs.langchain.com/oss/deepagents/code,
docs.langchain.com/langsmith/python/managed-agents-*, reference.langchain.com, PyPI, and the LangChain Academy courses
"Introduction to Deep Agents" and "Building and Deploying Managed Agents", checked 2026-12-14.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. `deepagents::managed::*` is the
exception: it is a whole product nested under this root, so its leaves sit at four levels
(`deepagents::managed::<area>::<leaf>`) and go no deeper.

**Related files:**

- `langchain.md` — `topic::langchain::*` owns `create_agent`, the middleware framework and LangChain's built-in
  middleware (`HumanInTheLoopMiddleware`, `TodoListMiddleware`, `ModelFallbackMiddleware`), the `langchain.mcp`
  adapter, and under `langchain::langsmith::*` tracing, evaluation, the Context Hub, Sandboxes, Fleet, and the
  gateways as LangSmith products; this file keeps what the harness configures and adds, and how Managed Agents uses
  those products
- `langgraph.md` — `topic::langgraph::*` owns the runtime (checkpointers, store, `interrupt()`, streaming modes),
  multi-agent architectures in general, and Agent Server deployment; this file keeps how the harness and Managed
  Agents use them
- `claude-ai.md` — `topic::claude::skills::*` owns the Agent Skills format itself and Claude's own use of skill
  and memory files; this file keeps how Deep Agents and Managed Agents load them
- `ai.md` — `topic::ai::context-engineering` and `topic::ai::agent::*` own vendor-neutral context engineering and
  agent theory; this file keeps the harness's mechanisms

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Creating a Deep Agent](#creating-a-deep-agent)
- [Models and Harness Profiles](#models-and-harness-profiles)
- [Planning](#planning)
- [Filesystem Tools and Permissions](#filesystem-tools-and-permissions)
- [Backends](#backends)
- [Sandboxes](#sandboxes)
- [Code Interpreters](#code-interpreters)
- [Subagents](#subagents)
- [Context Management](#context-management)
- [Memory](#memory)
- [Skills](#skills)
- [Human-in-the-Loop](#human-in-the-loop)
- [Rubrics and Browser Use](#rubrics-and-browser-use)
- [Streaming and Frontend](#streaming-and-frontend)
- [Retrieval and Protocols](#retrieval-and-protocols)
- [Going to Production](#going-to-production)
- [Deep Agents Code](#deep-agents-code)
- [Managed Agents — Definition and Context](#managed-agents--definition-and-context)
- [Managed Agents — Capabilities](#managed-agents--capabilities)
- [Managed Agents — Identity, Runtime, Channels, and Schedules](#managed-agents--identity-runtime-channels-and-schedules)
- [Managed Agents — Patterns, Development, and Deployment](#managed-agents--patterns-development-and-deployment)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

```
topic::deepagents::concepts::what-is             # Deep Agents: an agent harness — a create_agent agent preloaded with a filesystem, subagents, and context management
topic::deepagents::concepts::harness             # harness = model + system prompt + tools + middleware + backend chosen for long-running work; "Agent = Model + Harness"
topic::deepagents::concepts::capability-layers   # what the harness gives: an execution environment (file tools, permissions, code execution), context management, delegation, steering
topic::deepagents::concepts::vs-create-agent     # create_agent is a bare loop you assemble; create_deep_agent ships the filesystem, subagents, summarization, and prompt caching by default
topic::deepagents::concepts::when-to-use         # use Deep Agents for long, multi-step research or coding tasks that outgrow one context window; create_agent for narrow tool loops
topic::deepagents::concepts::built-on            # built on LangChain's create_agent and middleware, running on the LangGraph runtime: a deep agent is a CompiledStateGraph
topic::deepagents::concepts::default-stack       # default middleware: Filesystem, SubAgent, Summarization, PatchToolCalls, prompt caching, UnsupportedContent, ModelRefusal; optional Skills, Memory, HITL, AsyncSubAgent
topic::deepagents::concepts::from-scratch        # the same harness assembled by hand on create_agent: FilesystemMiddleware + SummarizationMiddleware + SkillsMiddleware + SubAgentMiddleware
topic::deepagents::concepts::managed             # Managed Agents (LangSmith) runs the same harness hosted; the open-source package is for self-hosting
topic::deepagents::concepts::vs-claude-agent-sdk # vs Claude Agent SDK: any model, both sandbox patterns, harness profiles, and Agent Server or Managed Agents for hosting
topic::deepagents::concepts::benchmarks          # benchmark page: default create_deep_agent vs Claude Code, Codex on Terminal-Bench and others; under 5 points is noise
```

---

## Creating a Deep Agent

```
topic::deepagents::api::create-deep-agent  # create_deep_agent(model, tools, *, system_prompt, middleware, subagents, skills, memory, permissions, backend, interrupt_on, ...)
topic::deepagents::api::signature          # also response_format, context_schema, state_schema, checkpointer, store, name, debug, cache; subagents take SubAgent | CompiledSubAgent | AsyncSubAgent
topic::deepagents::api::model              # model: a "provider:model" string (init_chat_model) or a chat model instance; any tool-calling model
topic::deepagents::api::system-prompt      # system_prompt (str or SystemMessage): your instructions, prepended to the harness's prompt; subagent specs take strings only
topic::deepagents::api::prompt-assembly    # prompt order: your system_prompt, base prompt, memory, skills catalog, filesystem, subagent, custom middleware, HITL sections
topic::deepagents::api::tools              # tools: your own tools added beside the built-in file and task tools; MCP tools loaded with langchain.mcp MCPAdapter
topic::deepagents::api::multimodal-tools   # tools may return content blocks; for large media, save to the backend and return a path instead
topic::deepagents::api::middleware         # middleware= merged by .name: a same-named instance replaces the built-in in place (fully configured); others go after PatchToolCalls
topic::deepagents::api::middleware-rules   # middleware must not mutate self in hooks — subagents and parallel tools run concurrently; keep data in graph state
topic::deepagents::api::response-format    # response_format: structured final answer in state["structured_response"], as in create_agent
topic::deepagents::api::state              # DeepAgentState: messages plus files; a custom state_schema must subclass it; todos exist only with TodoListMiddleware
topic::deepagents::api::runtime-context    # context_schema= + invoke(context=...): read in tools via ToolRuntime.context; propagates to subagents, with namespaced keys per subagent
topic::deepagents::api::checkpointer-store # checkpointer= for threads and HITL, store= for StoreBackend and long-term memory
topic::deepagents::api::invoke             # invoke({"messages": [...]}, config={"configurable": {"thread_id": ...}}) and stream like any LangGraph graph
topic::deepagents::api::recursion-limit    # default recursion_limit 10,000 steps — long runs are expected, so bound them with call limits instead
topic::deepagents::api::refusals           # ModelRefusalMiddleware raises ModelRefusalError; add ModelFallbackMiddleware to retry on another model; subagent refusals return a short result
topic::deepagents::api::multimodal         # multimodal input and output: images, audio, video, PDFs, and slides in messages and from read_file
```

---

## Models and Harness Profiles

```
topic::deepagents::models::model-strings      # model strings go through init_chat_model; any tool-calling chat model works, or pass an instance
topic::deepagents::models::suggested          # the docs' tested model list and the eval suite behind it (file ops, retrieval, tool use, memory, summarization)
topic::deepagents::models::openai-responses   # openai: strings use the Responses API via the provider profile; pass an instance with use_responses_api=False for Chat Completions
topic::deepagents::models::openai-compatible  # OpenAI-compatible proxies: the system prompt is sent as content blocks; flatten it for string-only servers
topic::deepagents::models::runtime-selection  # swap the model per run: context_schema + @wrap_model_call with request.override(model=...)
topic::deepagents::models::retries            # transient model errors: max_retries and timeout on the chat model
topic::deepagents::profiles::harness-profile  # HarnessProfile: base_system_prompt, system_prompt_suffix, tool_description_overrides, excluded_tools, excluded_middleware, extra_middleware
topic::deepagents::profiles::registration     # register_harness_profile("openai") for a provider or ("openai:model") for one model; register before create_deep_agent
topic::deepagents::profiles::merge            # re-registering merges; a model profile overrides its provider's; excluded_* lists are unioned
topic::deepagents::profiles::general-purpose  # GeneralPurposeSubagentProfile: the built-in subagent's prompt and tools; enabled=False removes it
topic::deepagents::profiles::provider-profile # ProviderProfile(init_kwargs, pre_init, init_kwargs_factory) + register_provider_profile: model construction defaults per provider
topic::deepagents::profiles::plugins          # ship profiles as packages via entry points deepagents.harness_profiles / deepagents.provider_profiles
```

---

## Planning

```
topic::deepagents::planning::write-todos # write_todos: the planning tool that keeps a todo list in state; opt-in via TodoListMiddleware
topic::deepagents::planning::why         # why plan: long tasks stay on track, weaker models get structure, and a UI can stream progress
topic::deepagents::planning::todo-states # todo items carry a status (pending, in_progress, completed) that the agent rewrites as it works
```

---

## Filesystem Tools and Permissions

```
topic::deepagents::fs::tools                 # built-in tools: ls, read_file, write_file, edit_file, delete, glob, grep — backed by the configured backend
topic::deepagents::fs::middleware            # FilesystemMiddleware: adds the file tools and routes them to the backend; usable with plain create_agent
topic::deepagents::fs::tools-allowlist       # FilesystemMiddleware(tools=[...]) passed by name restricts the file tools; read_file is mandatory
topic::deepagents::fs::read-file             # read_file: offset/limit paging (default 1,000 lines); images, PDFs, audio, video, slides return as content blocks
topic::deepagents::fs::edit-file             # edit_file: exact string replacement, replace_all for every match; write_file overwrites existing files
topic::deepagents::fs::grep-glob             # grep and glob return partial results with a truncated flag; grep caps at 1,000 matches
topic::deepagents::fs::execute               # execute: shell command tool, present only when the backend supports execution (sandbox or LocalShellBackend)
topic::deepagents::fs::internal-paths        # harness-written paths: /large_tool_results/ (offloads) and /conversation_history/ (summarized turns)
topic::deepagents::fs::binary-offload        # offload_binary_content=True: base64 and data: URLs saved to /blobs/<sha256> instead of staying in messages
topic::deepagents::fs::scratchpad            # the filesystem as working memory: the agent writes notes and intermediate results to files instead of holding them in context
topic::deepagents::fs::permissions           # permissions=[FilesystemPermission(operations, paths, mode)]: allow, deny, or interrupt; the first matching rule wins; no match allows
topic::deepagents::fs::permission-operations # operations: "read" = ls, read_file, glob, grep; "write" = write_file, edit_file, delete; paths take ** and {a,b} globs
topic::deepagents::fs::permission-scope      # permissions cover the built-in file tools only — not custom tools, MCP tools, or sandbox execute
topic::deepagents::fs::subagent-permissions  # subagents inherit the parent's rules; a spec's own permissions replace them entirely
```

---

## Backends

```
topic::deepagents::backends::concept           # backend: where the filesystem tools read and write — pluggable via backend=
topic::deepagents::backends::state             # StateBackend (default): files live in graph state, scoped to one thread, shared by the agent and its subagents
topic::deepagents::backends::filesystem        # FilesystemBackend(root_dir, virtual_mode=True): real files on disk; only virtual_mode confines paths to root_dir
topic::deepagents::backends::local-shell       # LocalShellBackend: host filesystem plus an unsandboxed execute (timeout 120 s, max_output_bytes) — trusted local development only
topic::deepagents::backends::store             # StoreBackend(namespace=...): files in the LangGraph store, persistent across threads
topic::deepagents::backends::namespace-factory # namespace=lambda rt: (...): build the store namespace per run from rt.context, rt.server_info, or rt.execution_info
topic::deepagents::backends::context-hub       # ContextHubBackend(repo): a durable read/write filesystem on a LangSmith Context Hub repo; writes become commits
topic::deepagents::backends::composite         # CompositeBackend(default, routes={"/memories/": StoreBackend(...)}): route path prefixes to different backends
topic::deepagents::backends::composite-routing # routing: the longest prefix wins and is stripped before forwarding; listings show the full paths
topic::deepagents::backends::protocol          # custom backend: implement BackendProtocol; methods return result objects with an error field and never raise
topic::deepagents::backends::policy-wrapper    # wrap or subclass a backend to enforce policy: block prefixes, audit writes, rate limit
topic::deepagents::backends::upload-download   # backend.upload_files([(path, bytes)]) / download_files(paths): move files in and out from application code
topic::deepagents::backends::choose            # choosing a backend: per-thread scratch (state), local dev (filesystem), durable memory (store), code execution (sandbox)
```

---

## Sandboxes

```
topic::deepagents::sandbox::concept          # sandbox backend: an isolated machine that holds the files and runs execute, so agent code never touches the host
topic::deepagents::sandbox::why              # why sandbox: untrusted model-written code, credential exposure, and host damage — isolation is the control
topic::deepagents::sandbox::providers        # LangSmithSandbox, ModalSandbox, DaytonaSandbox, RunloopSandbox, VercelSandbox, E2BSandbox, DatabricksSandbox, AgentCoreSandbox, OpenShellSandbox
topic::deepagents::sandbox::base-sandbox     # BaseSandbox: a provider implements only execute(); the file operations are built on top of it
topic::deepagents::sandbox::vs-local-shell   # sandbox vs LocalShellBackend: the same execute tool, but LocalShell runs on your machine with your permissions
topic::deepagents::sandbox::patterns         # agent-in-sandbox (the whole agent runs inside, keys inside) vs sandbox-as-tool (agent outside, keys stay outside)
topic::deepagents::sandbox::scope            # thread-scoped (default: one per thread, found again by id, removed after an idle TTL) vs assistant-scoped (shared, accumulates state)
topic::deepagents::sandbox::file-transfer    # seed and collect files with upload_files / download_files; sync skills in a before_agent or after_agent hook
topic::deepagents::sandbox::secrets          # keep credentials out of the sandbox: tools that need secrets run outside it, or an auth proxy injects them
topic::deepagents::sandbox::isolation-limits # a sandbox does not stop prompt injection or network exfiltration — block the network where the provider allows
topic::deepagents::sandbox::with-permissions # FilesystemPermission rules don't reach a sandbox; with a sandbox as the composite default, rules must sit under a route
```

---

## Code Interpreters

```
topic::deepagents::interpreters::concept     # interpreter: an in-loop JavaScript workspace for computation and orchestration — no filesystem, network, or shell by default
topic::deepagents::interpreters::middleware  # CodeInterpreterMiddleware (langchain-quickjs, deepagents[quickjs]): an eval tool running QuickJS compiled to WASM
topic::deepagents::interpreters::vs-sandbox  # interpreter (fast, in-process, JS only) vs sandbox (a real OS with packages, tests, and a shell)
topic::deepagents::interpreters::ptc         # programmatic tool calling: ptc=[allowlist] exposes await tools.camelName() in code; off by default; bypasses interrupt_on
topic::deepagents::interpreters::fs          # fs=True: fs.readFile, writeFile, readdir, rm against the backend; bypasses permissions and interrupt_on
topic::deepagents::interpreters::persistence # mode="thread" (default) keeps variables across turns; "turn" or "call" resets them; values must be serializable
topic::deepagents::interpreters::limits      # memory_limit, timeout, max_ptc_calls, max_result_chars: bounds on each eval
```

---

## Subagents

```
topic::deepagents::subagents::task-tool           # the task tool: the main agent delegates a subtask to a named subagent and gets back only its final answer
topic::deepagents::subagents::context-isolation   # why subagents: each runs in a fresh context, so its tool calls and reading never bloat the main agent's window
topic::deepagents::subagents::parallel            # several task calls in one turn run in parallel — fan out research, then combine
topic::deepagents::subagents::general-purpose     # built-in general-purpose subagent: the parent's tools, model, and skills with its own default prompt; replace by naming yours general-purpose
topic::deepagents::subagents::spec                # SubAgent dict: name, description (how the parent picks it), system_prompt, tools, model, middleware, skills, interrupt_on, permissions, response_format
topic::deepagents::subagents::compiled            # CompiledSubAgent: plug any prebuilt LangGraph graph or agent in as a subagent
topic::deepagents::subagents::structured-output   # response_format on a spec: the subagent returns JSON in its ToolMessage
topic::deepagents::subagents::skills-inheritance  # the general-purpose subagent inherits the main agent's skills; custom subagents need their own skills=
topic::deepagents::subagents::fork                # mode="fork" (beta): the subagent starts from a copy of the parent's conversation instead of a blank context
topic::deepagents::subagents::async               # AsyncSubAgent: background work via start_async_task, check_async_task, update_async_task, cancel_async_task, list_async_tasks
topic::deepagents::subagents::async-spec          # async spec: name, description, graph_id, url (none = in-process ASGI, set = HTTP to another server), headers, notify_parent
topic::deepagents::subagents::async-lifecycle     # async task id = thread id on an Agent Protocol server; update interrupts or enqueues; statuses persist in an async_tasks channel
topic::deepagents::subagents::async-notifications # on Agent Server an async subagent notifies its supervisor when done, arriving as a message the parent reacts to
topic::deepagents::subagents::async-topology      # topologies: single deployment (in-process), split (HTTP between servers), hybrid; size the worker pool for concurrent tasks
topic::deepagents::subagents::dynamic             # dynamic subagents: interpreter code dispatches configured subagents with task(description, subagentType) inside eval
topic::deepagents::subagents::dynamic-patterns    # workflows in code: classify-and-act, fan-out, adversarial verification, tournament, loop-until-done
topic::deepagents::subagents::dynamic-safety      # task() inside eval bypasses the parent's interrupt_on — gate the eval tool itself
topic::deepagents::subagents::middleware          # SubAgentMiddleware: adds the task tool; usable on a plain create_agent
topic::deepagents::subagents::tracing             # subagent runs carry lc_agent_name and lc_subagent_tool_call_id metadata, so traces and streams show who did what
topic::deepagents::subagents::design              # designing subagents: narrow role, clear description, minimal tools, and a concise result format the parent can use
```

---

## Context Management

```
topic::deepagents::context::long-running         # context engineering for long-running agents: keep the window small and relevant over hundreds of steps
topic::deepagents::context::types                # context types: input (prompt), runtime (context_schema), compression, isolation (subagents), long-term (memory)
topic::deepagents::context::offloading           # offloading: tool results and inputs over 20,000 tokens go to a file, replaced by a path and a 10-line preview
topic::deepagents::context::summarization        # summarization at 85% of the model's max_input_tokens (or on ContextOverflowError): old turns summarized, 10% kept, originals saved to files
topic::deepagents::context::summarization-config # override SummarizationMiddleware by name: trigger and keep as ("fraction" | "tokens" | "messages", n), a summarizer model
topic::deepagents::context::compact-tool         # create_summarization_tool_middleware: a compact_conversation tool the agent calls itself; automatic summarization stays on
topic::deepagents::context::prompt-caching       # prompt caching on by default for ChatAnthropic and Bedrock Claude/Nova (TTL 5m): a stable prefix cuts cost and latency
topic::deepagents::context::tool-schemas         # shrink the tool prompt: excluded_tools and tool_description_overrides; skill-gated tools stay hidden until needed
topic::deepagents::context::dangling-calls       # PatchToolCallsMiddleware: repairs tool calls left without results (after an interrupt) before the next model call
topic::deepagents::context::multimodal           # offloading counts text tokens only and summarization drops media — keep large media as files, pass paths
topic::deepagents::context::techniques           # the toolkit: offload to files, summarize, isolate in subagents, load skills on demand, cache the prefix
```

---

## Memory

```
topic::deepagents::memory::agents-md      # memory=: AGENTS.md files loaded into the system prompt every run by MemoryMiddleware — standing instructions and learned conventions
topic::deepagents::memory::scopes         # memory scope comes from the StoreBackend namespace: (assistant_id,) per agent, a user id per user, an org id per organization
topic::deepagents::memory::long-term      # long-term memory: route /memories/ to a StoreBackend via CompositeBackend so files survive across threads
topic::deepagents::memory::self-updating  # the agent edits its own AGENTS.md with edit_file to remember preferences and corrections
topic::deepagents::memory::read-only      # read-only memory (e.g. org policy): deny writes with permissions; fill it from the application through the store API
topic::deepagents::memory::types          # memory types: semantic (facts in files), procedural (skills and instructions), episodic (past threads)
topic::deepagents::memory::episodic       # episodic memory: past checkpointed threads made searchable by a tool (threads.search with a metadata filter)
topic::deepagents::memory::consolidation  # background consolidation: a separate deep agent on a cron rewrites memory files; its lookback window must match the interval
topic::deepagents::memory::concurrency    # concurrent writes to one memory file are last-write-wins — split files per writer or consolidate later
topic::deepagents::memory::injection-risk # shared writable memory is a prompt-injection surface: one user's text becomes every user's instructions
topic::deepagents::memory::vs-skills      # AGENTS.md (always in context, short) vs skills (only names in context, bodies loaded on demand)
```

---

## Skills

```
topic::deepagents::skills::skill-md               # skill: a folder with SKILL.md (name and description frontmatter + instructions), optional scripts and references
topic::deepagents::skills::progressive-disclosure # progressive disclosure: names and descriptions sit in the prompt; the body is read with read_file when a task matches; resources on demand
topic::deepagents::skills::skills-param           # skills=: source directories that contain skill folders, relative to the backend root; a later source wins on a name clash
topic::deepagents::skills::frontmatter            # frontmatter: name (must match the folder), description (≤1,024 chars), optional license, compatibility, metadata, allowed-tools
topic::deepagents::skills::skill-tools            # skill-gated tools: metadata include_tools + SkillsMiddleware(tools=...) keep a skill's tools hidden until the skill is read
topic::deepagents::skills::pinned                 # pinned_skills=[...] in the run input (e.g. the user typed /skill-name): the body is injected for that run
topic::deepagents::skills::reload                 # skills load once per thread; reset skills_metadata to None to reload them
topic::deepagents::skills::state-backend          # with StateBackend, pass skill files in the input: invoke(files={...}) built with create_file_data()
topic::deepagents::skills::availability           # per-request skill sets: choose paths per run, isolate libraries with a namespaced StoreBackend, read-only vs writable routes
topic::deepagents::skills::vs-tools               # skills vs tools vs subagents: instructions loaded on demand vs callable functions vs isolated workers
topic::deepagents::skills::authoring              # writing a skill: a description precise enough to trigger, one job per skill, long material in referenced files
```

---

## Human-in-the-Loop

```
topic::deepagents::hitl::interrupt-on          # interrupt_on={"tool": True | InterruptOnConfig}: pause before chosen tools; requires a checkpointer
topic::deepagents::hitl::decisions             # decisions: approve, edit (change the arguments), reject (with a message), respond (answer for ask-user tools)
topic::deepagents::hitl::when-predicate        # InterruptOnConfig(allowed_decisions, when=fn): interrupt only for calls the predicate selects
topic::deepagents::hitl::resume                # resume on the same thread_id with Command(resume={"decisions": [...]}), one decision per action request, in order
topic::deepagents::hitl::streaming             # interrupts appear as __interrupt__ in "updates" streams; subagent interrupts surface without subgraphs=True
topic::deepagents::hitl::subagents             # interrupt_on per subagent, and interrupt() inside a subagent's own tool
topic::deepagents::hitl::permissions-interrupt # FilesystemPermission(mode="interrupt"): ask before a file operation on matching paths
```

---

## Rubrics and Browser Use

```
topic::deepagents::rubric::middleware    # RubricMiddleware: a grader subagent judges the agent's output against a rubric; the agent revises until it passes
topic::deepagents::rubric::params        # RubricMiddleware(model, system_prompt, tools, max_iterations=3, on_evaluation)
topic::deepagents::rubric::invoke        # pass {"messages": [...], "rubric": "..."} in the input; no rubric means no grading; it persists on the thread
topic::deepagents::rubric::verdicts      # verdicts: satisfied, needs_revision (feedback as a message), max_iterations_reached, failed, grader_error
topic::deepagents::browser::stagehand    # StagehandMiddleware (langchain-stagehand): browser tools snapshot (accessibility tree), run (actions or JS), screenshot
topic::deepagents::browser::alternatives # other browser routes: Playwright MCP, or a browser CLI run with execute in a sandbox; local Chrome vs Browserbase
topic::deepagents::browser::security     # run executes model-written JavaScript and pages are untrusted text: isolate the browser, require approval for purchases
```

---

## Streaming and Frontend

```
topic::deepagents::streaming::subgraphs          # stream(subgraphs=True, version="v2"): parts carry type, ns, data from the main agent and every subagent
topic::deepagents::streaming::namespaces         # namespace () = main agent, ("tools:<task_id>",) = a subagent; lc_agent_name tags each token
topic::deepagents::streaming::modes              # stream modes for agents: updates, messages, custom (get_stream_writer), combinable as a list
topic::deepagents::streaming::subagent-lifecycle # derive each subagent's pending → running → complete status from stream events
topic::deepagents::streaming::async-runs         # async subagent runs stream on their own threads and can be rejoined
topic::deepagents::frontend::use-stream          # useStream (@langchain/react): stream.messages for the coordinator, stream.subagents, stream.values
topic::deepagents::frontend::subagent-cards      # subagent cards: discovery snapshots (id, name, status, output) and per-subagent messages and tool calls
topic::deepagents::frontend::todo-list           # todo-list UI from stream.values.todos (with TodoListMiddleware): pending, in_progress, completed
topic::deepagents::frontend::sandbox-ide         # sandbox IDE pattern: file tree, diff, and chat; custom routes in langgraph.json http.app serve the files
topic::deepagents::frontend::reconnect           # runs continue on the server when the browser drops; rejoin by thread id with reconnect attempts
```

---

## Retrieval and Protocols

```
topic::deepagents::rag::patterns         # retrieval patterns with a deep agent: skills-guided retrieval, rubric-checked grounding, todo-driven research, retrieve-offload-delegate
topic::deepagents::rag::offload-delegate # retrieve-offload-delegate: a search tool writes chunks to files and returns paths; an analyst subagent reads each
topic::deepagents::rag::injection        # retrieved text can carry instructions: treat it as data and validate citations against sources
topic::deepagents::protocols::acp        # ACP (deepagents-acp): AgentServerACP serves a deep agent over stdio to editors such as Zed, JetBrains, VS Code, Neovim
topic::deepagents::protocols::ag-ui      # AG-UI: @ag-ui/langgraph LangGraphAgent streams run, text, tool-call, and state-delta events to a UI
topic::deepagents::protocols::choose     # which protocol: AG-UI agent↔UI, ACP agent↔editor, MCP agent→tools, A2A agent↔agent
```

---

## Going to Production

```
topic::deepagents::production::checklist        # going to production: durable checkpointer and store, scoped memory, sandboxed execution, auth, tracing, limits
topic::deepagents::production::backends         # FilesystemBackend and LocalShellBackend are for local use only; avoid large files in StateBackend
topic::deepagents::production::memory-scoping   # memory namespaces per user (default), per assistant, and a read-only org scope
topic::deepagents::production::multi-tenancy    # multi-tenancy on Agent Server: custom authentication and authorization handlers, per-user store namespaces
topic::deepagents::production::user-credentials # per-user credentials: Tool Gateway OAuth, a sandbox auth proxy, workspace secrets — never in prompts or files
topic::deepagents::production::durability       # per-step checkpoints: a resumed run never redoes finished subagent work; time travel for debugging
topic::deepagents::production::fault-tolerance  # match each failure to a fix: ModelRetry/ToolRetry middleware, ToolErrorMiddleware, ModelFallbackMiddleware, call limits
```

---

## Deep Agents Code

```
topic::deepagents::code::concept             # Deep Agents Code (dcode, package deepagents-code): a terminal coding agent built on the harness
topic::deepagents::code::install             # install script via uv tool (binaries dcode and deepagents-code); auto-update, /update, dcode update
topic::deepagents::code::interactive-input   # interactive input: @file mentions, ! shell mode, history search, /editor; slash commands /model, /goal, /rubric, /skill:<name>, /offload, /cost
topic::deepagents::code::approval-modes      # approval modes: Manual (default), Auto (-y, a classifier decides), YOLO (--yolo); Shift+Tab cycles them
topic::deepagents::code::gated-actions       # gated actions: write_file, edit_file, delete, execute, web_search, fetch_url, task; reads are never gated
topic::deepagents::code::auto-mode           # Auto mode's classifier model approves or escalates each gated call; a --sandbox run forces Manual; not a security boundary
topic::deepagents::code::non-interactive     # non-interactive: -n "task", piped stdin, -q, --no-stream; the agent assumes instead of asking; shell off unless -S
topic::deepagents::code::run-budgets         # run budgets: --max-turns, --timeout, --recursion-limit, --max-retries
topic::deepagents::code::shell-allow-list    # -S "pytest,git" | recommended | all: which shell commands may run without approval
topic::deepagents::code::named-agents        # -a/--agent: separate agents with their own AGENTS.md, skills, memories, subagents under ~/.deepagents/<agent>/
topic::deepagents::code::threads             # threads: -r/--resume, /threads, dcode threads list|delete
topic::deepagents::code::models              # --model provider:model; precedence --model > [models].default > recent > env auto-detect; --model-params; separate summarization model
topic::deepagents::code::providers           # any tool-calling chat model: provider extras, Ollama discovery, custom [models.providers.<name>] base_url and api_key_env; ChatGPT sign-in
topic::deepagents::code::credentials         # /auth and dcode auth: stored keys; precedence DEEPAGENTS_CODE_<NAME> > stored > environment
topic::deepagents::code::config-file         # ~/.deepagents/config.toml sections ([models], [startup], [interpreter], [mcp], [sandboxes], [skills], [memory]…); dcode config show|get
topic::deepagents::code::settings-precedence # precedence: managed_config.toml (admin, fail-closed) > DEEPAGENTS_CODE_ env > env > config.toml > default; .env files
topic::deepagents::code::project-memory      # memory files: ~/.deepagents/<agent>/AGENTS.md (global), .deepagents/AGENTS.md and root AGENTS.md (project), combined in that order
topic::deepagents::code::auto-memory         # auto-saved memories in ~/.deepagents/<agent>/memories/; /remember; [memory].auto_save
topic::deepagents::code::skills              # skills from ~/.deepagents/<agent>/skills/, ~/.agents/skills/, .deepagents/skills/, .agents/skills/; /skill:<name>; dcode skills
topic::deepagents::code::custom-subagents    # custom subagents: <name>/AGENTS.md (name, description, model) under agents/; the general-purpose subagent forks by default
topic::deepagents::code::workflows           # workflows: the agent writes a js_eval script that calls task() for many subagents, shown in a live panel
topic::deepagents::code::mcp                 # MCP: .mcp.json in ~/.deepagents/ and the project (stdio, sse, http); OAuth via dcode mcp login; project servers need trust
topic::deepagents::code::hooks               # hooks.json: SessionStart, UserPromptSubmit, PreToolUse, PostToolUse, PreCompact, Stop, Subagent events; exit 2 blocks, JSON stdout decides
topic::deepagents::code::plugins             # plugins: a bundle of skills, MCP servers, hooks, and Python extensions (plugin.json); /plugins, dcode plugin, marketplaces
topic::deepagents::code::extensions          # Python extensions (experimental): extension(d: ExtensionAPI) registers tools, middleware, and backend routes
topic::deepagents::code::remote-sandbox      # --sandbox langsmith|agentcore|daytona|modal|runloop|vercel: dcode stays local, every tool call runs in the sandbox
topic::deepagents::code::goals               # /goal <objective>: the agent drafts acceptance criteria for review and keeps the goal across turns (amend, pause, resume, clear)
topic::deepagents::code::rubrics             # /rubric set|file|show|clear and --rubric with -n: criteria you already know, graded before the agent finishes
topic::deepagents::code::context-commands    # /offload archives old turns to files, /context shows the window, /cost the spend
topic::deepagents::code::tracing             # LangSmith tracing via /auth with redaction on by default; /trace opens the current trace
topic::deepagents::code::acp-server          # dcode --acp: serve the CLI agent to an editor over ACP
```

---

## Managed Agents — Definition and Context

```
topic::deepagents::managed::concepts::what-is             # LangSmith Managed Agents (beta): LangSmith hosts the Deep Agents harness and adds sandbox, memory, channels, schedules, connections, identity
topic::deepagents::managed::concepts::vs-open-source      # vs open-source Deep Agents: mda deploy instead of your hosting; one managed sandbox, memory by a file, OAuth connections, channels, managed cron
topic::deepagents::managed::concepts::vs-agent-server     # choose Agent Server instead when you need custom routes, custom auth, or application code around the agent
topic::deepagents::managed::concepts::vs-fleet            # Fleet / Studio no-code agents vs Managed Agents in code; mda init --from exports a Studio agent to a project
topic::deepagents::managed::definition::define-deep-agent # define_deep_agent(name=, model=, tools=, middleware=, subagents=, ...) returns a definition the runtime compiles, not a compiled agent
topic::deepagents::managed::definition::name              # name: required, static; it is the graph id, default deployment name, and assistant_id — renaming starts a new agent with empty memory
topic::deepagents::managed::definition::runtime-owned     # owned by the runtime, so not accepted: system_prompt, skills, memory, backend, store, checkpointer, state_schema
topic::deepagents::managed::definition::project-structure # project: agent.py (the definition), instructions.md, skills/, tools/, middleware/, pyproject.toml, .env, evals/
topic::deepagents::managed::definition::declaration-files # declarations by file: memory.py, identity.py, browser.py, sandbox/__init__.py, tools/mcp.py, channels/<name>.py, schedules/<name>.py
topic::deepagents::managed::definition::routes            # routes={"/prefix/": backend}: mount your own backends for the file tools; cannot overlap /instructions.md, /skills/, /memories/
topic::deepagents::managed::definition::graph-factory     # graph factory agent(runtime: ManagedServerRuntime): choose instructions, skills, MCP, sandbox, memory, browser per run; must be pure
topic::deepagents::managed::definition::cached-agent      # @cached_agent(keyed_by=fn): compile one graph per key instead of per run
topic::deepagents::managed::definition::gateway-model     # model="langsmith:provider/model" routes through the LLM Gateway (Gateway Credits); "provider:model" calls the provider directly
topic::deepagents::managed::context::instructions         # instructions.md: the always-on system prompt, read-only to the agent, synced to Context Hub on deploy
topic::deepagents::managed::context::skills               # skills/<name>/SKILL.md: progressive disclosure, read-only at runtime; deploy syncs them and removes skills deleted locally
topic::deepagents::managed::context::hub-sync             # deploy owns instructions and skills in Context Hub; memory stays agent-writable and is never overwritten; tools are not synced
topic::deepagents::managed::context::conflicts            # a Context Hub edit since the last sync: prompt, or --context-strategy overwrite|keep-hub in CI; mda pull brings hub edits back
```

---

## Managed Agents — Capabilities

```
topic::deepagents::managed::tools::custom               # custom tools ship with the code in tools/; fixed config in .env, credentials in connections; HITL via interrupt_on
topic::deepagents::managed::tools::mcp                  # define_mcp(servers={...}) in tools/mcp.py: http or sse only (no stdio); include_tools/exclude_tools; tools prefixed <server>_
topic::deepagents::managed::tools::tool-gateway         # auth="langsmith" on an MCP server: reach Tool Gateway kits and servers without managing keys
topic::deepagents::managed::tools::web-search           # web search: built-in Parallel search through Tool Gateway, or provider tools such as {"type": "web_search"}
topic::deepagents::managed::tools::middleware           # custom middleware must use async hooks, because the runtime calls ainvoke/astream
topic::deepagents::managed::connections::concept        # connections: workspace-level credentials under a slug, read in tools with await connections.get(slug, {"type": "agent" | "user"})
topic::deepagents::managed::connections::owners         # agent-owned: one credential per deployment; user-owned: each caller's own OAuth grant
topic::deepagents::managed::connections::create-modes   # mda connections create: opaque secret, OAuth from a catalog or custom endpoints, client_credentials grant, MCP OAuth with dynamic registration
topic::deepagents::managed::connections::auth-interrupt # a missing user grant raises a credential_authorization_required interrupt with a connect_url; resume once the user has connected
topic::deepagents::managed::connections::local-dev      # in mda dev a connection is read from MDA_DEV_<SLUG>; user-owned connections need a deployment
topic::deepagents::managed::memory::layers              # define_memory(agent=MemoryLayer(), assistant=..., user=...): mounts /memories/agent/, /memories/assistant/, /memories/user/
topic::deepagents::managed::memory::hot-cold            # each mount's AGENTS.md is hot (in every model call); other memory files are cold, read when needed
topic::deepagents::managed::memory::access              # user memory only for a verified person (Slack DM, verified Studio user); channel and direct API runs get agent and assistant memory
topic::deepagents::managed::memory::write-approval      # approve memory writes with FilesystemPermission(operations=["write"], paths=["/memories/**"], mode="interrupt")
topic::deepagents::managed::memory::trust               # agent memory is shared and writable by every caller — a trust boundary, not a private notebook
topic::deepagents::managed::sandbox::declaration        # define_sandbox(idle_ttl_seconds, default_timeout, vcpus, mem_bytes, ...): one LangSmith sandbox per thread, never replaced
topic::deepagents::managed::sandbox::image              # sandbox image: sandbox/setup.sh or a Dockerfile baked into a snapshot on deploy; or snapshot_name, snapshot_id, docker_image
topic::deepagents::managed::sandbox::proxy              # proxy_config rules inject workspace secrets or connection headers (bearer, basic) on outbound requests; host allow lists
topic::deepagents::managed::sandbox::resolve            # resolve=: choose sandbox options per run; new options apply only to new threads
topic::deepagents::managed::sandbox::backend-api        # runtime.backend in tools: read, write, execute, upload_files, download_files against the thread's sandbox
topic::deepagents::managed::browser::declaration        # browser.py: define_browser(scope="thread" | "user", idle_ttl_seconds, allow_list)
topic::deepagents::managed::browser::tools              # browser tools: browser_snapshot, browser_run, browser_screenshot, browser_record (video, needs a sandbox)
topic::deepagents::managed::browser::handoff            # browser_handoff: give a person control for a login, CAPTCHA, or 2FA through a 15-minute link, then hand back
topic::deepagents::managed::subagents::async-graphs     # an async subagent is built as its own graph <agent>--<sub> in the same deployment; every agent also gets an async general-purpose
topic::deepagents::managed::subagents::inheritance      # subagents inherit model, tools, permissions, interrupt_on; skills only if listed; no memory except in fork mode; they share the sandbox
topic::deepagents::managed::subagents::mcp-selection    # per-subagent mcp=[...] narrows which MCP servers (and credentials) a subagent gets
```

---

## Managed Agents — Identity, Runtime, Channels, and Schedules

```
topic::deepagents::managed::identity::concept                # identity = who is calling (caller authentication), separate from connections (what the agent may access)
topic::deepagents::managed::identity::providers              # define_identity(auth=...): auth.langsmith_api_key() (default), auth.supabase(), a generic JWT issuer, or a trusted backend
topic::deepagents::managed::identity::backend-ingress        # trusted backend: MDA_INGRESS_SECRET with x-mda-ingress-secret and x-mda-user-id headers — server-side only
topic::deepagents::managed::identity::privacy-limits         # no custom auth handlers; tenants via the user id or JWT claims; workspace members can read all threads
topic::deepagents::managed::identity::persons                # a personal access token or a verified JWT user counts as a person; service keys do not, so they get no user memory
topic::deepagents::managed::runtime::types                   # ManagedServerRuntime (factory), ManagedToolRuntime (tools), ManagedRuntime (middleware): add server_info, thread, backend
topic::deepagents::managed::runtime::principal               # runtime.server_info.principal: id, kind (person, service, channel), claims — trusted, unlike the caller's context
topic::deepagents::managed::runtime::thread-origin           # runtime.thread.origin.channel: the channel, event type (message, schedule, user_prompt_response, interrupt_resume), address, post()
topic::deepagents::managed::runtime::hosting                 # runs on a LangSmith Agent Server: Serverless (default, scales to zero) or Dedicated
topic::deepagents::managed::channels::concept                # channels: inbound events are verified, normalized, and run, and the reply is posted back — Slack, HTTP, Studio, MCP
topic::deepagents::managed::channels::slack                  # channels.slack(...): name, icon, trigger_mode mention | thread | all, allow_bot_triggers; one Slack app per deployment
topic::deepagents::managed::channels::slack-ux               # Slack UX: reactions, status with plan steps and a Stop button, [quiet] replies post nothing, approve/reject buttons for HITL
topic::deepagents::managed::channels::slack-files            # Slack files need a sandbox: uploads land in /workspace/attachments/, attach_file sends files back
topic::deepagents::managed::channels::http                   # channels.http(provider, verify, parse, post, on_error): POST /channels/<name>/events; verify is the only auth
topic::deepagents::managed::channels::steering               # steering (beta): a message from the same user mid-run joins the active run at its next model call
topic::deepagents::managed::channels::agent-owned-interrupts # agent-owned interrupts: a tool posts a Slack form and calls interrupt(); the click returns as a user_prompt_response
topic::deepagents::managed::schedules::declared              # schedules/<name>.py: define_schedule(cron, timezone, prompt | input, thread, deliver_to); static values, reconciled after deploy
topic::deepagents::managed::schedules::runtime-api           # runtime.schedules.create(owner=user | agent, cron= | at=, prompt, new_thread, key, if_exists=), list, update, delete
topic::deepagents::managed::schedules::idempotent            # key + if_exists="do_nothing" creates a schedule once; a cap of 20 runtime schedules per owner
```

---

## Managed Agents — Patterns, Development, and Deployment

```
topic::deepagents::managed::patterns::watch-mode    # watch mode: trigger on every thread message, no reactions or status, [quiet] unless it has something to add
topic::deepagents::managed::patterns::heartbeat     # heartbeat: middleware creates a per-user keyed cron on the first DM; the agent checks in on its own
topic::deepagents::managed::patterns::goals         # goal-oriented: goal files in /memories/user/goals/ advanced by a heartbeat until done
topic::deepagents::managed::patterns::dreaming      # dreaming: notes appended to a buffer file during the day, consolidated into AGENTS.md by a nightly cron
topic::deepagents::managed::patterns::playbooks     # playbooks: Playbook: skills users adopt, with per-user settings files and a keyed user cron
topic::deepagents::managed::patterns::swarm         # swarm: parallel async tasks to general-purpose, worker, judge, and forked clone subagents
topic::deepagents::managed::dev::mda-cli            # mda CLI (managed-deepagents): init, dev, chat, build, deploy, pull, logs, delete, connections, channels, evals
topic::deepagents::managed::dev::init               # mda init <name>: scaffolds agent.py, instructions.md, identity.py, sandbox/, AGENTS.md; --channel slack, --memory, --from AGENT_ID
topic::deepagents::managed::dev::local              # mda dev: local server with a mocked Context Hub and Studio; mda chat to talk to it from the terminal
topic::deepagents::managed::dev::studio-builder     # Studio: describe the agent and LangSmith Chat drafts it; test without code, then export with mda init --from
topic::deepagents::managed::dev::migrate            # from open-source Deep Agents: rewrite the call in agent.py, move system_prompt to instructions.md, skills to skills/, memory to memory.py, drop store and checkpointer
topic::deepagents::managed::deploy::pipeline        # mda deploy: validate, authenticate, upload non-reserved .env values as secrets, sync Context Hub, build remotely, wait for DEPLOYED, reconcile crons
topic::deepagents::managed::deploy::server-types    # --agent-server-type serverless (default) | dedicated; BYOC and self-hosted need --push-to and Dedicated
topic::deepagents::managed::deploy::region          # the deployment region follows LANGSMITH_ENDPOINT (US, EU, APAC, AWS US, Azure US) and the workspace id
topic::deepagents::managed::deploy::github          # deploy from GitHub: mark the repo a Managed Agent project; pushes update the deployment
topic::deepagents::managed::deploy::mcp-endpoint    # every managed agent is an MCP tool at <deployment>/mcp (streamable HTTP, x-api-key, sessionless)
topic::deepagents::managed::deploy::custom-frontend # custom frontend: useStream with assistantId = name, or langgraph_sdk; never put an API key in browser code
topic::deepagents::managed::evals::harbor           # evals: Harbor tasks (instruction, environment, tests that write a reward), scaffolded by mda evals init, results in LangSmith
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Deep Agents and Managed Agents

Deep Agents decks cluster at `bloom::remember` (which tools a deep agent gets by default, what `StateBackend` stores,
which file declares a schedule) because the harness and the managed product are lists of parts. The gap is at
`bloom::understand` and `bloom::analyze`: why a subagent's isolated context keeps the main agent coherent, why a
40k-token tool result ends up in a file, why files written on one thread vanish on the next (`StateBackend` scope),
why a Slack channel run sees no user memory, and which layer — permissions, sandbox, or identity — a given risk
belongs to. `bloom::apply` cards build a real configuration: a `CompositeBackend` that sends `/memories/` to the
store, a sandbox with permissions that interrupt writes outside the workspace, a managed agent with a user-owned
connection and a nightly schedule. `bloom::evaluate` lives in the choices: a harness vs a bare `create_agent`,
`AGENTS.md` vs a skill, a sandbox vs `LocalShellBackend` vs an interpreter, and Managed Agents vs Agent Server vs a
self-hosted deep agent.

| Level               | Example card type                                                                                                              |
|---------------------|--------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which built-in Deep Agents tool delegates a subtask to a subagent?                                                             |
| `bloom::understand` | Why do only a skill's name and description sit in a deep agent's system prompt, and not the body of its `SKILL.md`?            |
| `bloom::apply`      | Configure a deep agent whose `/memories/` files persist across threads while all other files stay per-thread                   |
| `bloom::analyze`    | A managed agent remembers a user's preferences in Slack DMs but not when called over the API. Trace the cause                  |
| `bloom::evaluate`   | A team wants a Slack assistant with OAuth to GitHub and nightly reports. Choose Managed Agents or Agent Server, and justify it |
