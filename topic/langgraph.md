# LangGraph Tag Taxonomy

Tag taxonomy for LangGraph — the low-level runtime for stateful, durable, cyclic agents and workflows that LangChain's
`create_agent` and Deep Agents run on — and for LangSmith Agent Server, the deployment runtime that serves graphs.
Follows the `topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::langgraph` — all LangGraph knowledge lives under this single root. Search with
`tag:topic::langgraph*` to find every card in the ecosystem.

**Scope:** Covers LangGraph core (Python): the Graph API (`StateGraph`, state schemas, reducers and channels, nodes,
edges, `Send`, the `Command` API), the runtime and context (`Runtime`, `context_schema`), persistence and checkpointers,
durable execution and fault tolerance (durability modes, retries, timeouts, error handlers, graceful shutdown), the
long-term memory store, interrupts and time travel, streaming, subgraphs, the Functional API (`entrypoint`/`task`),
testing graphs, keeping graphs compatible across deploys, and error codes. It also owns multi-agent architectures in
every form the docs name (subagents, handoffs, skills, router, custom workflow, supervisor, swarm), and the deployment
runtime formerly called LangGraph Platform: LangSmith Deployment / Agent Server, the LangGraph CLI, `langgraph.json`,
the Agent Server API (assistants, threads, runs, crons, store), auth, hosting options, LangSmith Studio, the SDK, and the
`useStream` frontend. The docs file the Agent Server under LangSmith, but it serves graphs and its tooling keeps
LangGraph names, so its cards live here. The agent built with `create_agent` and its middleware is a LangChain card; the
Deep Agents harness is a `deepagents` card; the trace or evaluation of a run is a LangSmith card
(`langchain::langsmith::*`). Search the whole stack with
`tag:topic::langchain* or tag:topic::langgraph* or tag:topic::deepagents*`.

**Version:** `langgraph` 1.3.3 (2026-12-12; Python 3.11+ since 1.3.0), `langgraph-checkpoint` 4.3, `langgraph-cli` 0.5,
`langgraph-sdk` 0.4, Agent Server (`langgraph-api`) 0.20. Sources: docs.langchain.com/oss/python/langgraph, the Agent
Server pages under docs.langchain.com/langsmith, reference.langchain.com/python/langgraph, and the GitHub release notes,
checked 2026-12-14. Deprecated APIs (the prebuilt `create_react_agent`, `config_schema`, `NodeInterrupt`, event
streaming) are out of scope. LangGraph Platform is now LangSmith Agent Server and LangGraph Studio is LangSmith Studio;
comments keep the old names for search.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. State/reducers, persistence,
human-in-the-loop, multi-agent, and the platform each justify a third level throughout.

**Related files:**

- `langchain.md` — `topic::langchain::*` owns components and the agent framework (`create_agent`, middleware including
  `HumanInTheLoopMiddleware`, models, messages, tools and `ToolRuntime`, retrieval) and, under
  `langchain::langsmith::*`, observability, evaluation, and the LangSmith products other than Agent Server and Managed
  Agents (Agent Registry, Fleet, Engine, Insights, Context Hub, Sandboxes); this file is the only home for LangGraph
  and Agent Server tags, and for multi-agent architectures
- `deepagents.md` — `topic::deepagents::*` owns the Deep Agents harness (`create_deep_agent`, backends, subagents,
  skills, memory files) and LangSmith Managed Agents (`deepagents::managed::*`); this file keeps the runtime they run
  on and how a deep agent is deployed on Agent Server
- `ai.md` — `topic::ai::agent::*` owns framework-neutral agent theory (ReAct, planning, multi-agent, HITL); this file
  keeps how LangGraph implements it
- `mcp.md` — `topic::mcp::*` owns the Model Context Protocol itself; this file keeps Agent Server's `/mcp` endpoint

---

## Table of Contents

- [Core Concepts and Architecture](#core-concepts-and-architecture)
- [State and Schemas](#state-and-schemas)
- [Reducers and Channels](#reducers-and-channels)
- [Runtime and Context](#runtime-and-context)
- [Nodes](#nodes)
- [Edges and Control Flow](#edges-and-control-flow)
- [The Command API](#the-command-api)
- [Graph Construction and Compilation](#graph-construction-and-compilation)
- [Tools and the Tool Node](#tools-and-the-tool-node)
- [Persistence and Checkpointers](#persistence-and-checkpointers)
- [Durable Execution and Fault Tolerance](#durable-execution-and-fault-tolerance)
- [Memory and the Store](#memory-and-the-store)
- [Human-in-the-Loop](#human-in-the-loop)
- [Time Travel](#time-travel)
- [Streaming](#streaming)
- [Subgraphs](#subgraphs)
- [Multi-Agent Architectures](#multi-agent-architectures)
- [Functional API](#functional-api)
- [Testing Graphs](#testing-graphs)
- [Backward Compatibility](#backward-compatibility)
- [LangSmith Agent Server and Deployment](#langsmith-agent-server-and-deployment)
- [Observability, Errors, and Debugging](#observability-errors-and-debugging)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts and Architecture

```
topic::langgraph::concepts::what-is            # LangGraph: low-level orchestration runtime for stateful, durable, cyclic, multi-actor LLM apps
topic::langgraph::concepts::why                # why LangGraph: cycles, branching, persistence, durable execution, and human-in-the-loop that DAG chains can't express
topic::langgraph::concepts::vs-langchain       # LangGraph vs LangChain 1.x: create_agent is an agent framework built on LangGraph; drop to LangGraph for custom control flow
topic::langgraph::concepts::stack-layers       # runtime (LangGraph) vs framework (LangChain create_agent + middleware) vs harness (Deep Agents): which layer to reach for
topic::langgraph::concepts::v1-stability       # LangGraph 1.0 (Oct 2025): stability release; core API unchanged, no breaking changes until 2.0
topic::langgraph::concepts::graph-as-runnable  # CompiledStateGraph is a Runnable: exposes invoke/stream/batch/ainvoke; composes inside LCEL
topic::langgraph::concepts::pregel             # Pregel runtime: LangGraph's BSP (bulk synchronous parallel) execution engine under the hood
topic::langgraph::concepts::super-step         # super-step: one synchronous tick; all active nodes run, then state updates apply together
topic::langgraph::concepts::transactional-step # a super-step is transactional: if one parallel branch raises, none of that step's updates are applied
topic::langgraph::concepts::message-passing    # message passing: nodes communicate only via shared state channels, not direct calls
topic::langgraph::concepts::channels           # channels: typed state slots; reducers define how concurrent writes to a channel merge
topic::langgraph::concepts::actor-model        # actor model: each node is an actor reading/writing channels; inspired by Pregel and Apache Beam
topic::langgraph::concepts::deterministic      # determinism requirement: resume re-runs nodes and matches tasks and interrupts by order, so code between checkpoints must not branch on time or randomness
topic::langgraph::concepts::thinking-in-graphs # Thinking in the Graph API: map steps to nodes, keep raw data (not formatted prompts) in state, then pick edges
topic::langgraph::concepts::low-level          # positioning: LangGraph is intentionally low-level; create_agent and Deep Agents are layers over it
```

---

## State and Schemas

```
topic::langgraph::state::concept          # state: a shared, typed object passed between nodes; each node reads it and returns partial updates
topic::langgraph::state::typeddict        # TypedDict schema: most common state definition; declares channel names and types
topic::langgraph::state::pydantic         # Pydantic BaseModel state: validates only the input to the first node; output is a model instance only with version="v2"
topic::langgraph::state::dataclass        # dataclass state: lightweight alternative; supports defaults and __post_init__ validation
topic::langgraph::state::messages-state   # MessagesState: prebuilt state with a single `messages` key reduced by add_messages
topic::langgraph::state::partial-updates  # nodes return partial dicts: only the keys they change; unset keys are left untouched
topic::langgraph::state::annotated        # Annotated[type, reducer]: attach a reducer to a channel so concurrent writes merge correctly
topic::langgraph::state::input-schema     # input_schema= on StateGraph : the public input shape vs internal state
topic::langgraph::state::output-schema    # output_schema= on StateGraph : filter internal state down to a public output shape
topic::langgraph::state::private-state    # private/internal channels: keys used between nodes but excluded from input/output schemas; still visible in "values" streams
topic::langgraph::state::multiple-schemas # multiple schemas: nodes can declare their own input/output state subsets for type safety
topic::langgraph::state::context-vs-state # state (mutable, checkpointed) vs runtime context (context_schema: immutable per run, e.g. user_id, a db connection)
topic::langgraph::state::overwrite        # Overwrite(value) / {"__overwrite__": value}: bypass a channel's reducer for one write
```

---

## Reducers and Channels

```
topic::langgraph::reducers::concept           # reducer: function (current, update) -> merged; defines how a channel combines writes
topic::langgraph::reducers::default           # default reducer: last-write-wins overwrite; used when no reducer is annotated
topic::langgraph::reducers::add-messages      # add_messages: appends messages, dedupes/updates by message id, coerces dict to Message
topic::langgraph::reducers::operator-add      # operator.add: list concatenation reducer; accumulate items across nodes
topic::langgraph::reducers::custom            # custom reducer: any pure (a, b) -> c function; e.g. set union, max, dict merge
topic::langgraph::reducers::remove-message    # RemoveMessage (from langchain.messages): passed through add_messages to delete a message by id
topic::langgraph::reducers::remove-all        # REMOVE_ALL_MESSAGES (langgraph.graph.message): RemoveMessage(id=REMOVE_ALL_MESSAGES) clears the whole history
topic::langgraph::reducers::message-id        # message ids: add_messages matches on id to update-in-place rather than append duplicates
topic::langgraph::reducers::concurrent-writes # concurrent writes: when parallel nodes write one channel, the reducer MUST be associative
topic::langgraph::reducers::invalid-update    # InvalidUpdateError: two nodes wrote a channel with no reducer to merge them — add a reducer
topic::langgraph::channels::last-value        # LastValue: the default channel behind a plain key; accepts one write per super-step
topic::langgraph::channels::binary-operator   # BinaryOperatorAggregate: the channel behind Annotated[type, reducer]; folds every write through the reducer
topic::langgraph::channels::topic             # Topic: pub/sub channel that collects many values per step (optionally accumulating across steps)
topic::langgraph::channels::ephemeral         # EphemeralValue: a value visible only to the next step, then cleared — not kept in state
topic::langgraph::channels::untracked         # UntrackedValue: a state value that is never checkpointed (e.g. a client handle)
topic::langgraph::channels::delta             # DeltaChannel (beta, 1.2): stores deltas with periodic snapshots (snapshot_frequency) to shrink checkpoints of long histories; bulk reducer must be associative
topic::langgraph::channels::transcript        # TranscriptChannel (beta, 1.3): message transcript kept outside the checkpoint blob; needs a checkpointer with get_transcript
```

---

## Runtime and Context

```
topic::langgraph::runtime::concept        # Runtime: injected into nodes as `runtime: Runtime[Ctx]`; carries context, store, stream_writer, previous, execution_info, server_info
topic::langgraph::runtime::context-schema # StateGraph(State, context_schema=Ctx) + invoke(..., context={...}); read runtime.context; config["configurable"] keeps only thread_id and checkpoint_id
topic::langgraph::runtime::execution-info # runtime.execution_info: thread_id, run_id, checkpoint_id, checkpoint_ns, task_id, node_attempt
topic::langgraph::runtime::server-info    # runtime.server_info (on Agent Server only): assistant_id, graph_id, and the authenticated user
topic::langgraph::runtime::get-runtime    # get_runtime(), get_config(), get_store(), get_stream_writer(): reach the runtime from helper code that has no parameter for it
topic::langgraph::runtime::callbacks      # GraphCallbackHandler on_interrupt/on_resume, passed in config["callbacks"]: lifecycle hooks for a graph run
topic::langgraph::runtime::trace-policy   # add_node(trace_policy=TracePolicy(process_inputs, process_outputs)): redact or trim what a node sends to tracing
```

---

## Nodes

```
topic::langgraph::nodes::concept        # node: a Python callable (state[, runtime][, config]) -> partial state update; the unit of work
topic::langgraph::nodes::add-node       # .add_node("name", fn): register a node; name defaults to fn.__name__ if omitted
topic::langgraph::nodes::add-sequence   # .add_sequence([a, b, c]): add several nodes and chain them with edges in one call
topic::langgraph::nodes::sync-async     # sync vs async nodes: async def nodes enable concurrent I/O; mix freely in one graph
topic::langgraph::nodes::node-signature # node signature: receives state, and optionally runtime (Runtime[Ctx]) and config (RunnableConfig)
topic::langgraph::nodes::return-value   # return value: dict of channel updates, a Command, or None (no state change)
topic::langgraph::nodes::runnable-node  # a node can be any Runnable (a chain, a model, a tool) — not just a plain function
topic::langgraph::nodes::config-access  # config access: thread_id and run metadata from config; per-run values now come from runtime.context
topic::langgraph::nodes::store-access   # store access: runtime.store reads/writes long-term cross-thread memory
topic::langgraph::nodes::writer-access  # custom stream data: runtime.stream_writer or get_stream_writer() emits to the "custom" stream mode
topic::langgraph::nodes::retry-policy   # RetryPolicy(max_attempts=3, initial_interval, backoff_factor, jitter, retry_on): default_retry_on skips ValueError/TypeError etc., retries only 5xx HTTP
topic::langgraph::nodes::cache-policy   # CachePolicy(key_func, ttl) + compile(cache=InMemoryCache()/SqliteCache): skip recomputation on identical input
topic::langgraph::nodes::timeout        # timeout= seconds/timedelta/TimeoutPolicy(run_timeout, idle_timeout): async nodes only; raises retryable NodeTimeoutError; runtime.heartbeat() resets idle
topic::langgraph::nodes::error-handler  # error_handler=: runs after retries are exhausted, receives NodeError, may return a Command (compensation); interrupt() bypasses it
topic::langgraph::nodes::node-defaults  # set_node_defaults(retry_policy, timeout, cache_policy, error_handler): graph-wide defaults; per-node values win; subgraphs don't inherit
topic::langgraph::nodes::destinations   # destinations= or a Command[Literal["a", "b"]] return annotation: declare where a Command-routing node can go so the graph renders
topic::langgraph::nodes::defer          # deferred node (defer=True): wait until all other pending paths settle before running (fan-in)
```

---

## Edges and Control Flow

```
topic::langgraph::edges::concept           # edge: a transition declaring which node(s) run next after the current super-step
topic::langgraph::edges::add-edge          # .add_edge(src, dest): unconditional edge; always go src -> dest
topic::langgraph::edges::start-end         # START and END: sentinel nodes marking graph entry and termination; from langgraph.graph
topic::langgraph::edges::set-entry-point   # .set_entry_point("n") / add_edge(START, "n"): declare the first node to execute
topic::langgraph::edges::conditional       # .add_conditional_edges(src, router_fn, path_map): branch on router_fn's return value
topic::langgraph::edges::router-function   # router function: (state) -> next node name, list of names, END, or Send objects
topic::langgraph::edges::path-map          # path_map dict: maps router return values to node names; also documents the graph topology
topic::langgraph::edges::parallel-fan-out  # fan-out: one node with edges to several nodes runs them in parallel in the next super-step
topic::langgraph::edges::fan-in            # fan-in: add_edge(["b", "c"], "d") or defer=True runs d once after all branches; separate edges run d once per finishing step
topic::langgraph::edges::send              # Send(node, state[, timeout=]): dynamically dispatch N parallel instances of a node with per-item state
topic::langgraph::edges::map-reduce        # map-reduce: router returns a list of Send objects to map work, then fan-in to reduce
topic::langgraph::edges::conditional-entry # conditional entry: add_conditional_edges(START, fn) to pick the first node dynamically
topic::langgraph::edges::recursion-limit   # recursion_limit: max super-steps before GraphRecursionError; default 10,007 since 1.1.4 (was 25); LANGGRAPH_DEFAULT_RECURSION_LIMIT
topic::langgraph::edges::remaining-steps   # RemainingSteps managed value / config["metadata"]["langgraph_step"]: let a node wind down before the recursion limit hits
topic::langgraph::edges::max-concurrency   # max_concurrency config key: cap how many nodes or Sends run in parallel within a super-step
topic::langgraph::edges::no-mixing         # never combine a static edge with Command or conditional routing out of the same node — both paths fire
topic::langgraph::edges::cycle             # cycles: edges that loop back (e.g. agent -> tools -> agent); the core feature DAGs lack
```

---

## The Command API

```
topic::langgraph::command::concept           # Command: a node return value that combines a state update AND control flow in one object
topic::langgraph::command::update            # Command(update={...}): apply state changes; equivalent to returning a plain dict
topic::langgraph::command::goto              # Command(goto="node"): route to a node from inside the node body, replacing a conditional edge
topic::langgraph::command::update-and-goto   # Command(update={...}, goto="node"): mutate state and route in a single return
topic::langgraph::command::graph-parent      # Command(graph=Command.PARENT): navigate to a node in the parent graph from a subgraph
topic::langgraph::command::parent-reducer    # a key updated through Command.PARENT needs a reducer in the parent state, or parallel writers collide
topic::langgraph::command::resume            # Command(resume=value): the object passed to invoke/stream to answer an interrupt()
topic::langgraph::command::input-antipattern # only Command(resume=) is meant as invoke input; Command(update=) as input resumes from the latest checkpoint — use update_state
topic::langgraph::command::send-in-goto      # goto can be a Send or list of Sends: dynamic parallel dispatch from within a node
topic::langgraph::command::vs-conditional    # Command vs conditional edges: Command co-locates routing with logic; edges keep them declarative
```

---

## Graph Construction and Compilation

```
topic::langgraph::build::stategraph           # StateGraph(State, context_schema=, input_schema=, output_schema=): the primary builder; add nodes/edges then compile
topic::langgraph::build::compile              # .compile(): validates the graph, wires channels, returns a runnable CompiledStateGraph
topic::langgraph::build::compile-checkpointer # compile(checkpointer=...): attach persistence so state survives across invocations
topic::langgraph::build::compile-store        # compile(store=...): attach a long-term memory store available to all nodes
topic::langgraph::build::compile-cache        # compile(cache=InMemoryCache()): the cache backend that node CachePolicy entries use
topic::langgraph::build::interrupt-before     # interrupt_before=["n"] at compile or per invoke: a debugging breakpoint before a node — not for HITL
topic::langgraph::build::interrupt-after      # interrupt_after=["n"] at compile or per invoke: a debugging breakpoint after a node; resume with invoke(None)
topic::langgraph::build::validation           # compile-time validation: entry point from START and edges to existing nodes; a missing reducer only shows at runtime
topic::langgraph::build::get-graph            # .get_graph(xray=True): the topology; .draw_mermaid() / .draw_mermaid_png() to visualize
topic::langgraph::build::invoke               # .invoke(input, config, context=): run to completion; returns final state (or output schema)
topic::langgraph::build::invoke-v2            # invoke(..., version="v2") -> GraphOutput(.value, .interrupts); coerces output to the Pydantic/dataclass schema
topic::langgraph::build::stream               # .stream(input, config, stream_mode): iterate over execution; see Streaming section
topic::langgraph::build::batch                # .batch([inputs]): run multiple inputs; each needs its own thread_id when checkpointed
```

---

## Tools and the Tool Node

```
topic::langgraph::tools::tool-node       # ToolNode: prebuilt node that executes the tool_calls on the last AIMessage; returns ToolMessages
topic::langgraph::tools::tools-condition # tools_condition: prebuilt router -> "tools" if the AIMessage has tool_calls, else END
topic::langgraph::tools::bind-tools      # llm.bind_tools(tools): attach tool schemas so the model emits structured tool_calls
topic::langgraph::tools::tool-message    # ToolMessage: carries a tool result back into state keyed by tool_call_id
topic::langgraph::tools::toolnode-errors # ToolNode(handle_tool_errors=...): catch tool exceptions and feed the error back to the model as a ToolMessage
topic::langgraph::tools::injected-state  # InjectedState: inject graph state into a tool's args (ToolRuntime gives state, store, and context together)
topic::langgraph::tools::command-tool    # tool returning Command: a tool can update state or route the graph; its update must include a matching ToolMessage
topic::langgraph::tools::tool-loop       # the agent loop: model -> tools_condition -> ToolNode -> back to model until no tool_calls
topic::langgraph::tools::parallel-tools  # parallel tool calls: ToolNode executes multiple tool_calls from one AIMessage concurrently
```

---

## Persistence and Checkpointers

```
topic::langgraph::persistence::concept               # persistence: LangGraph snapshots state after every super-step so runs are durable and resumable
topic::langgraph::persistence::checkpoint            # checkpoint: an immutable snapshot of channel values + next nodes at one super-step
topic::langgraph::persistence::checkpointer          # checkpointer (BaseCheckpointSaver): the pluggable backend that reads/writes checkpoints
topic::langgraph::persistence::memory-saver          # InMemorySaver (MemorySaver alias): in-process checkpointer for development and tests; not durable
topic::langgraph::persistence::sqlite-saver          # SqliteSaver: file-backed checkpointer (langgraph-checkpoint-sqlite); good for local single-process apps
topic::langgraph::persistence::postgres-saver        # PostgresSaver: production checkpointer; .setup() creates tables; supports connection pools
topic::langgraph::persistence::redis-saver           # RedisSaver: low-latency checkpointer backed by Redis (langgraph-checkpoint-redis, by Redis)
topic::langgraph::persistence::async-savers          # AsyncSqliteSaver / AsyncPostgresSaver / AsyncRedisSaver: required with ainvoke/astream
topic::langgraph::persistence::other-savers          # MongoDBSaver, DynamoDBSaver/ValkeySaver/BedrockSessionSaver (langgraph-checkpoint-aws), OracleSaver, CosmosDBSaver
topic::langgraph::persistence::thread-id             # thread_id: the conversation key in config["configurable"]; isolates one run's checkpoint history
topic::langgraph::persistence::thread                # thread: the full ordered sequence of checkpoints sharing one thread_id
topic::langgraph::persistence::get-state             # graph.get_state(config[, subgraphs=True]): fetch the latest StateSnapshot for a thread
topic::langgraph::persistence::state-snapshot        # StateSnapshot: values, next, config, metadata (source, writes, step), created_at, parent_config, tasks (with interrupts)
topic::langgraph::persistence::get-state-history     # graph.get_state_history(config): all past checkpoints — the basis for time-travel
topic::langgraph::persistence::update-state          # graph.update_state(config, values, as_node): write a new checkpoint by hand
topic::langgraph::persistence::bulk-update           # bulk_update_state: apply several updates as successive checkpoints in one call
topic::langgraph::persistence::continue-thread       # continuing a thread: new input invoke(input); after an error invoke(None); answer an interrupt Command(resume=); replay invoke(None, snapshot.config)
topic::langgraph::persistence::first-checkpoint      # a crash before the first checkpoint on a new thread leaves nothing to resume; invoke(None, config) then raises EmptyInputError
topic::langgraph::persistence::checkpoint-ns         # checkpoint_ns: "" for the root, "node:uuid" for a subgraph, joined with "|" when nested
topic::langgraph::persistence::subgraph-checkpointer # subgraph compile(checkpointer=None|True|False): inherit per invocation (default), keep per-thread memory, or stateless
topic::langgraph::persistence::pending-writes        # pending writes: partial node outputs persisted so a crashed super-step resumes cleanly
topic::langgraph::persistence::serde                 # serialization: JsonPlusSerializer encodes messages/objects; pickle_fallback=True for other types; custom serde
topic::langgraph::persistence::encryption            # EncryptedSerializer.from_pycryptodome_aes() with LANGGRAPH_AES_KEY: encrypt checkpoints at rest
topic::langgraph::persistence::thread-cleanup        # thread lifecycle: checkpointer.list(None) lists all threads, delete_thread(id), PostgresSaver.prune() trims history
topic::langgraph::persistence::custom-saver          # custom BaseCheckpointSaver: put, put_writes, get_tuple, list, delete_thread (+ async); test with the conformance suite
```

---

## Durable Execution and Fault Tolerance

Retry, timeout, cache, and error-handler settings are node options (`topic::langgraph::nodes::*`).

```
topic::langgraph::durable::concept             # durable execution: progress saved at checkpoints so a run resumes after a crash, interrupt, or redeploy without redoing finished work
topic::langgraph::durable::durability-modes    # durability="exit"|"async"(default)|"sync" on invoke/stream: when checkpoints are written — speed vs crash safety
topic::langgraph::durable::at-least-once       # a node re-runs from its first line after a retry, interrupt, or crash: at-least-once execution
topic::langgraph::durable::idempotency         # side effects must be idempotent: derive idempotency keys from state that is already durable; treat a missing ack as unknown
topic::langgraph::durable::task-side-effects   # wrap side effects and non-determinism (API calls, time, random) in @task, even inside a Graph API node, so resume reuses the result
topic::langgraph::durable::unit-of-work        # choosing the unit of work: plain function vs task vs subgraph vs node as the checkpoint and retry boundary
topic::langgraph::durable::recovery-strategies # recovery by failure: RetryPolicy for transient errors, timeout for hangs, error_handler for compensation, interrupt for a human fix
topic::langgraph::durable::graceful-shutdown   # RunControl passed as control= + request_drain() -> GraphDrained at a step boundary; resume later with invoke(None, config)
```

---

## Memory and the Store

```
topic::langgraph::memory::short-vs-long          # short-term (thread-scoped state via checkpointer) vs long-term (cross-thread via Store)
topic::langgraph::memory::store-concept          # BaseStore: key-value store for memories shared across threads/users; separate from checkpoints
topic::langgraph::memory::in-memory-store        # InMemoryStore: dev store; supports optional embedding-based semantic search over items
topic::langgraph::memory::postgres-store         # PostgresStore / AsyncPostgresStore: production long-term store; .setup() creates tables; vector search support
topic::langgraph::memory::other-stores           # RedisStore, MongoDBStore, OracleStore integrations; type hints use BaseStore so backends swap freely
topic::langgraph::memory::namespaces             # namespaces: tuple keys (e.g. (user_id, "memories")) to scope and isolate stored items
topic::langgraph::memory::put-get                # store.put(namespace, key, value) / get / delete: CRUD over JSON memory items
topic::langgraph::memory::item                   # Item: value, key, namespace, created_at, updated_at — what get and search return
topic::langgraph::memory::search                 # store.search(namespace_prefix, query=, filter=, limit=10, offset=): prefix match plus semantic or filtered retrieval
topic::langgraph::memory::list-namespaces        # store.list_namespaces(prefix=, max_depth=): discover which memory namespaces exist
topic::langgraph::memory::store-index            # semantic search config: index={"embed", "dims", "fields"} on the store; index= on put picks fields per item
topic::langgraph::memory::store-ttl              # TTLConfig; put(ttl=); get/search(refresh_ttl=); store.ttl in langgraph.json on Agent Server
topic::langgraph::memory::semantic-memory        # semantic memory: facts about the user/world persisted and recalled across sessions
topic::langgraph::memory::profile-vs-collection  # semantic memory as a profile (one document updated in place) vs a collection (many small items)
topic::langgraph::memory::episodic-memory        # episodic memory: past interaction summaries stored for few-shot recall later
topic::langgraph::memory::procedural-memory      # procedural memory: the agent's own instructions, rewritten from feedback and stored for later runs
topic::langgraph::memory::hot-path-vs-background # writing memories in the hot path (a tool call during the turn) vs in the background (after the turn)
topic::langgraph::memory::pre-model-trim         # where trimming hooks in: pre_model_hook is gone — trim in a before_model middleware or inside the model node
topic::langgraph::memory::summarisation          # running summary: collapse old messages into a summary channel (langmem SummarizationNode) to bound context growth
topic::langgraph::memory::delete-messages        # pruning history: emit RemoveMessage via add_messages to drop stale turns from state
```

---

## Human-in-the-Loop

The `HumanInTheLoopMiddleware` of `create_agent` is a LangChain card (`topic::langchain::hitl::*`); this area is the
`interrupt()` mechanism it is built on.

```
topic::langgraph::hitl::concept               # human-in-the-loop: pause a run for a person to approve, edit, or supply input, then resume
topic::langgraph::hitl::interrupt-fn          # interrupt(value): dynamic interrupt called inside a node; surfaces value and halts the run
topic::langgraph::hitl::interrupt-object      # Interrupt(value, id): returned in result["__interrupt__"] (v1) or GraphOutput.interrupts (v2)
topic::langgraph::hitl::resume                # resume: invoke(Command(resume=answer), config) re-runs the node from its start; interrupt() returns the answer
topic::langgraph::hitl::static-interrupt      # static interrupts: interrupt_before/after are debugging breakpoints, not recommended for HITL
topic::langgraph::hitl::dynamic-interrupt     # dynamic interrupt(): pause conditionally from within node logic — the recommended HITL mechanism
topic::langgraph::hitl::approve-reject        # approve/reject pattern: interrupt before a sensitive tool; resume with the human's decision
topic::langgraph::hitl::edit-state            # edit state: update_state to correct the agent's proposed action before resuming
topic::langgraph::hitl::review-tool-calls     # review tool calls: pause on tool_calls so a human can approve, edit args, or cancel
topic::langgraph::hitl::checkpointer-required # checkpointer is required: interrupts persist the paused state to a thread to resume later
topic::langgraph::hitl::multiple-interrupts   # several interrupts: within one node matched by order; across parallel nodes resume with Command(resume={interrupt.id: answer})
topic::langgraph::hitl::response-schema       # interrupt(value, response_schema=Model): validate the resume value; a bad answer raises ValidationError
topic::langgraph::hitl::strict-resume         # strict resume: an answer for an unknown interrupt id raises UnknownInterruptError instead of being ignored
topic::langgraph::hitl::rules                 # rules of interrupt(): no bare try/except around it, no reordering or conditional skipping, JSON-serializable payloads
topic::langgraph::hitl::side-effects-before   # code before interrupt() runs again on resume: put side effects after it or make them idempotent
topic::langgraph::hitl::validation-loop       # re-asking on bad input: route back through a conditional edge, not a while True loop around interrupt()
```

---

## Time Travel

```
topic::langgraph::time-travel::concept       # time travel: rewind a thread to a past checkpoint and re-run from there
topic::langgraph::time-travel::replay        # replay: invoke(None, past_snapshot.config) skips nodes before it and re-executes the rest — LLM calls and interrupts fire again
topic::langgraph::time-travel::fork          # fork: update_state at an old checkpoint to branch a new history; the original thread is never rolled back
topic::langgraph::time-travel::checkpoint-id # checkpoint_id: address a specific snapshot within a thread for replay or forking
topic::langgraph::time-travel::subgraphs     # time travel with subgraphs: get_state(subgraphs=True), checkpoint_ns, and when update_state needs as_node
topic::langgraph::time-travel::debugging     # debugging use: inspect get_state_history, find the bad step, edit state, and resume
```

---

## Streaming

```
topic::langgraph::streaming::concept           # streaming: observe a run incrementally instead of waiting for the final state
topic::langgraph::streaming::stream-modes      # stream_mode: values, updates, messages, custom, checkpoints, tasks, debug, tools — combinable as a list
topic::langgraph::streaming::values            # "values": emit the full state after each super-step
topic::langgraph::streaming::updates           # "updates": emit only the delta each node produced (keyed by node name) — most common
topic::langgraph::streaming::messages          # "messages": stream LLM tokens as (message_chunk, metadata) for chat-style UIs
topic::langgraph::streaming::custom            # "custom": stream arbitrary data a node emits via the stream writer (get_stream_writer)
topic::langgraph::streaming::checkpoints-tasks # "checkpoints" and "tasks": checkpoint saves and task start/finish events
topic::langgraph::streaming::debug             # "debug": checkpoints + tasks combined, for tracing the run step by step
topic::langgraph::streaming::tools             # "tools" (langgraph 1.2.25+): tool-started, tool-output-delta, tool-finished, tool-error events
topic::langgraph::streaming::v2-format         # stream(..., version="v2"): StreamPart dicts with type, ns, data, interrupts — one shape for every mode
topic::langgraph::streaming::message-filtering # filter streamed tokens by metadata["langgraph_node"], by tags, or with the nostream tag on a model
topic::langgraph::streaming::subgraph-stream   # subgraphs=True: include events from nested subgraphs; v1 yields (namespace, chunk), v2 sets part["ns"]
topic::langgraph::streaming::multiple-modes    # several modes: v1 yields (mode, chunk) tuples, v2 parts carry part["type"], so a UI can route each stream
```

---

## Subgraphs

```
topic::langgraph::subgraph::concept         # subgraph: a compiled graph used as a node inside a parent graph; enables composition/reuse
topic::langgraph::subgraph::shared-state    # shared-state subgraph: parent and child share channel keys; added directly as a node
topic::langgraph::subgraph::different-state # different-state subgraph: wrap in a function that translates parent state in and out
topic::langgraph::subgraph::add-as-node     # add a compiled subgraph: builder.add_node("sub", compiled_subgraph)
topic::langgraph::subgraph::checkpoint-ns   # subgraph checkpoints: stored under a checkpoint namespace within the parent thread
topic::langgraph::subgraph::stream-subgraph # streaming subgraphs: pass subgraphs=True to surface nested node updates
topic::langgraph::subgraph::command-parent  # subgraph -> parent navigation: Command(graph=Command.PARENT, goto="node")
topic::langgraph::subgraph::use-cases       # use cases: multi-agent teams, reusable skill modules, encapsulating complex sub-flows
```

---

## Multi-Agent Architectures

The docs moved multi-agent to the LangChain section and name five patterns (subagents, handoffs, skills, router, custom
workflow); every multi-agent architecture is tagged here, whichever API builds it.

```
topic::langgraph::multiagent::concept          # multi-agent: decompose a system into specialized agents coordinated via a graph
topic::langgraph::multiagent::why              # why multi-agent: context isolation, focused tool sets, parallelism, distributed development, easier evaluation
topic::langgraph::multiagent::choose-pattern   # choosing a pattern: model calls, tokens, latency, and context isolation compared across subagents, handoffs, skills, router
topic::langgraph::multiagent::subagents        # subagents: a main create_agent calls workers wrapped as @tool (one per agent or one dispatch tool); sync or async
topic::langgraph::multiagent::handoff          # handoffs: state-driven active agent; Command(goto=, graph=Command.PARENT) between subgraphs, or middleware in one agent
topic::langgraph::multiagent::handoff-tool     # handoff tool: a tool returning Command(goto=agent, graph=Command.PARENT) plus a ToolMessage to transfer control
topic::langgraph::multiagent::skills           # skills pattern: one agent loads specialized prompts on demand through a load_skill tool (progressive disclosure)
topic::langgraph::multiagent::router           # router: classify the input, fan out to specialist agents with Send, synthesize the results; stateless or stateful
topic::langgraph::multiagent::custom-workflow  # custom workflow: a hand-built StateGraph mixing deterministic steps and agents as nodes
topic::langgraph::multiagent::network          # network architecture: every agent can hand off to every other agent (fully connected)
topic::langgraph::multiagent::supervisor       # supervisor: a router agent decides which worker agent runs next each turn
topic::langgraph::multiagent::supervisor-tools # supervisor-as-tools: workers exposed as tools the supervisor calls (the subagents pattern)
topic::langgraph::multiagent::hierarchical     # hierarchical teams: supervisors of supervisors; subgraph teams under a top supervisor
topic::langgraph::multiagent::swarm            # swarm: decentralized agents hand off peer-to-peer; the active agent is tracked in state (now "handoffs")
topic::langgraph::multiagent::shared-messages  # shared message history vs scoped: decide whether agents see each other's full transcripts
```

---

## Functional API

```
topic::langgraph::functional::concept          # Functional API: durable workflows from decorated Python functions instead of an explicit graph
topic::langgraph::functional::entrypoint       # @entrypoint(checkpointer=, store=, context_schema=, retry_policy=, timeout=): the workflow's main function
topic::langgraph::functional::task             # @task(retry_policy=, cache_policy=, timeout=): a unit of work whose result is checkpointed
topic::langgraph::functional::task-futures     # task calls return futures: .result() or await; launch several first, then gather, for parallelism
topic::langgraph::functional::previous         # previous: injected last return value of the entrypoint on this thread — memory without a state schema
topic::langgraph::functional::vs-graph         # Functional vs Graph API: same runtime; the docs now prefer the Graph API for new agents (no visualization in functional)
topic::langgraph::functional::checkpointing    # checkpointing: resume replays the entrypoint from the top and restores completed task results
topic::langgraph::functional::serialization    # entrypoint inputs/outputs and task results must be JSON-serializable to be checkpointed
topic::langgraph::functional::interrupt        # interrupt() works inside an entrypoint for human-in-the-loop without a StateGraph
topic::langgraph::functional::entrypoint-final # entrypoint.final(value=, save=): return one value while saving a different one as `previous`
topic::langgraph::functional::when-to-use      # use when: wrapping existing code or another framework's agent for durability and deployment
topic::langgraph::functional::wrap-frameworks  # wrap a Claude Agent SDK, CrewAI, Strands, or AutoGen agent in an entrypoint to deploy it on Agent Server
```

---

## Testing Graphs

Fake chat models and trajectory evaluators are LangChain and LangSmith cards (`topic::langchain::testing::*`,
`topic::langchain::langsmith::evaluator::*`).

```
topic::langgraph::testing::concept            # testing graphs: unit-test nodes and routers as plain functions, then the compiled graph end to end
topic::langgraph::testing::fresh-checkpointer # compile the graph inside each test with a fresh InMemorySaver and a unique thread_id
topic::langgraph::testing::single-node        # test one node: compiled.nodes["name"].invoke(state) — bypasses the checkpointer
topic::langgraph::testing::partial-execution  # run a slice: update_state(config, values, as_node="prev") then invoke(None, config, interrupt_after=["last"])
```

---

## Backward Compatibility

```
topic::langgraph::compat::concept          # backward compatibility: paused and long-lived threads resume on the new code after a deploy
topic::langgraph::compat::topology-changes # topology changes: adding nodes and edges is safe; renaming or removing a node a paused thread will enter breaks it
topic::langgraph::compat::state-changes    # state changes: adding or removing keys is safe; renaming one drops its saved value — add, migrate, then remove
topic::langgraph::compat::not-required     # new state fields as NotRequired so checkpoints written before the field existed still load
topic::langgraph::compat::flow-version     # business compatibility: stamp a flow_version on state and branch on it for threads started under old logic
topic::langgraph::compat::functional       # Functional API: changing task order or count between deploys breaks the resume of in-flight threads
```

---

## LangSmith Agent Server and Deployment

Formerly LangGraph Platform, renamed LangSmith Deployment (October 2025) and now LangSmith Agent Server. LangSmith's own
hosting (its regions, self-hosting LangSmith itself) is `topic::langchain::langsmith::deploy::*`.

```
topic::langgraph::platform::concept              # LangSmith Deployment / Agent Server hosting (formerly LangGraph Platform): runtime that serves agents as stateful APIs
topic::langgraph::platform::terminology          # deployment terms: graph (code named in langgraph.json), deployment (a hosted Agent Server), revision (one build), assistant, thread, run
topic::langgraph::platform::server               # Agent Server (formerly LangGraph Server, package langgraph-api): API servers + queue workers over Postgres and Redis
topic::langgraph::platform::control-plane        # control plane: UI and API that create deployments, revisions, and listeners
topic::langgraph::platform::data-plane           # data plane: the Agent Servers with their Postgres, Redis, and listener — where runs and state live
topic::langgraph::platform::deploy-options       # hosting options: Cloud (Serverless or dedicated), BYOC, Hybrid, Self-hosted with control plane, Standalone server
topic::langgraph::platform::cloud                # Cloud: deploy from a GitHub repo; Serverless or dedicated, sizes, *.langgraph.app URL, custom domain, IP allowlist
topic::langgraph::platform::self-hosted          # self-hosted: control plane in your Kubernetes (Enterprise), or Hybrid — LangChain's control plane, your data plane
topic::langgraph::platform::standalone           # standalone server: run the Agent Server image with Docker, Compose, or Kubernetes; no control plane; license key required
topic::langgraph::platform::revisions            # revisions: every build of a deployment is a revision; roll back to an earlier one; preview builds for pull requests
topic::langgraph::platform::multi-region         # regions: a deployment lives in its organization's data region (US, EU, APAC…) and cannot move; one deployment per region to serve several
topic::langgraph::platform::agent-registry-link  # bind a deployment to a registered LangSmith agent and environment: --agent-id / --agent-environment
topic::langgraph::platform::cli                  # langgraph-cli: new, dev (in-memory, port 2024, hot reload), up (Docker + Postgres/Redis, port 8123), build, dockerfile, deploy
topic::langgraph::platform::deploy-cli           # langgraph deploy (beta): build, push, and create or update a Serverless or dedicated Agent Server; list, logs, revisions
topic::langgraph::platform::local-dev            # local development: langgraph dev (langgraph-cli[inmem]) + Studio; langgraph up to test the production stack
topic::langgraph::platform::config-json          # langgraph.json: dependencies, graphs, env, auth, store, checkpointer, http, webhooks, ui, python_version, base_image
topic::langgraph::platform::graph-factory        # graph factory in langgraph.json: build the graph per run from config or ServerRuntime (per-user tools or models)
topic::langgraph::platform::secrets              # secrets: environment variables set on the deployment (or .env locally) and workspace secrets — never in langgraph.json or the repo
topic::langgraph::platform::assistants           # assistants: a graph + a saved configuration (model, prompt) that clients invoke by id
topic::langgraph::platform::assistant-versions   # assistant versions: each update creates a version; set the latest to promote or roll back
topic::langgraph::platform::threads-api          # threads API: create, copy, prune, and search threads; the server manages checkpoint persistence for you
topic::langgraph::platform::thread-status        # thread status: idle, busy, interrupted, error — at most one run executes per thread at a time
topic::langgraph::platform::runs-api             # runs API: background, streaming, and wait runs against an assistant on a thread
topic::langgraph::platform::background-runs      # background runs: create, then join or poll; stateless runs (no thread) and batch runs
topic::langgraph::platform::run-cancel           # cancel a run with interrupt (keep its progress) or rollback (delete the run and its checkpoints)
topic::langgraph::platform::run-priority         # run priority (beta): priority key or @priority.assign from -5 to 5 orders queued runs
topic::langgraph::platform::double-texting       # double-texting: reject, enqueue (default), interrupt, rollback when new input arrives mid-run — server only
topic::langgraph::platform::cron                 # cron jobs: schedule recurring runs of an assistant on one thread or on a new thread each time
topic::langgraph::platform::webhooks             # webhook= on a run: the server POSTs the result when the run finishes
topic::langgraph::platform::storage-durability   # storage durability: Postgres holds threads, checkpoints, store, and runs; Redis is ephemeral (stream and queue signals); dev is in-memory
topic::langgraph::platform::checkpointer-backend # server checkpointer and store backends: Postgres default, MongoDB, or custom; configured in langgraph.json
topic::langgraph::platform::ttl                  # TTLs: checkpointer.ttl with strategy delete or keep_latest, store.ttl for items, sweep interval
topic::langgraph::platform::encryption           # encryption at rest of checkpoints and store: AES via LANGGRAPH_AES_KEY or custom encryption handlers
topic::langgraph::platform::auth                 # custom auth: a langgraph_sdk.Auth instance referenced by auth.path in langgraph.json
topic::langgraph::platform::authn                # authentication: @auth.authenticate verifies the request (token, API key) and returns the user identity — who is calling
topic::langgraph::platform::authz                # authorization: @auth.on / @auth.on.threads.create handlers allow or deny per resource and action — what the caller may touch
topic::langgraph::platform::private-threads      # per-user isolation: stamp owner metadata on create and return a filter dict, so users see only their threads and store items
topic::langgraph::platform::auth-user            # the authenticated user inside a graph: config["configurable"]["langgraph_auth_user"] or runtime.server_info.user
topic::langgraph::platform::mcp-endpoint         # /mcp endpoint: deployed agents exposed as MCP tools over streamable HTTP, with HITL through elicitation
topic::langgraph::platform::a2a-endpoint         # /a2a/{assistant_id}: Agent2Agent protocol (JSON-RPC) endpoint for each assistant
topic::langgraph::platform::custom-routes        # http.app: mount a Starlette/FastAPI app for custom routes, middleware, and lifespan beside the server API
topic::langgraph::platform::scaling              # scaling: API servers and queue workers scale separately; N_JOBS_PER_WORKER (default 10); split API/queue mode
topic::langgraph::platform::other-frameworks     # deploy non-LangGraph agents (Google ADK, Claude Agent SDK, CrewAI, Strands) by wrapping them with the Functional API
topic::langgraph::platform::sdk                  # langgraph-sdk: get_client / get_sync_client; client.assistants, .threads, .runs, .crons, .store; runs.stream
topic::langgraph::platform::remote-graph         # RemoteGraph: use a deployed graph as a Runnable or subgraph from another process — not to call the same deployment
topic::langgraph::platform::studio               # LangSmith Studio (formerly LangGraph Studio): web IDE against langgraph dev or a deployment; Graph and Chat modes
topic::langgraph::platform::use-stream           # frontend: useStream (@langchain/react) streams a thread's state and messages, handles interrupts, branching, and rejoining
topic::langgraph::platform::generative-ui        # generative UI: push_ui_message from a node + the ui key in langgraph.json render React components in the client
```

---

## Observability, Errors, and Debugging

In-process debugging and error codes only. Trace collection, thread views, and evaluation of graph runs are LangSmith
concerns and live in `langchain.md` — start at `topic::langchain::langsmith::integration::langgraph` and
`topic::langchain::langsmith::thread::langgraph`.

```
topic::langgraph::observability::draw                 # visualizing topology: get_graph(xray=True).draw_mermaid() or draw_mermaid_png() for a diagram
topic::langgraph::observability::debug-mode           # debug stream mode: emit task/checkpoint events to trace what ran each super-step
topic::langgraph::observability::state-history        # inspecting history: get_state_history to walk every checkpoint when diagnosing a bad run
topic::langgraph::observability::error-codes          # lc_error_code / ErrorCode: each error links a docs page explaining the cause and the fix
topic::langgraph::observability::recursion-error      # GRAPH_RECURSION_LIMIT / GraphRecursionError: a cycle never reached END; fix the router before raising recursion_limit
topic::langgraph::observability::invalid-update       # INVALID_CONCURRENT_GRAPH_UPDATE / InvalidUpdateError: concurrent writes without a reducer — add an Annotated reducer
topic::langgraph::observability::invalid-return       # INVALID_GRAPH_NODE_RETURN_VALUE: a node returned something other than a dict, a Command, or None
topic::langgraph::observability::multiple-subgraphs   # MULTIPLE_SUBGRAPHS: a per-thread subgraph (checkpointer=True) called more than once in one node
topic::langgraph::observability::invalid-chat-history # INVALID_CHAT_HISTORY: an AIMessage with tool_calls lacks matching ToolMessages (often after an interrupt)
topic::langgraph::observability::missing-checkpointer # MISSING_CHECKPOINTER: interrupts, get_state, or threads used on a graph compiled without a checkpointer
topic::langgraph::observability::studio-debug         # Studio debugging: step through nodes, edit state at a checkpoint, and resume interactively
```

---

## Bloom's Guidance

### Bloom's — the most common gap for LangGraph

LangGraph decks cluster at `bloom::remember` (what does `add_messages` do) and `bloom::understand` (why a checkpointer
is required for human-in-the-loop). The practitioner gap is at `bloom::apply` (build a graph that persists to Postgres
and pauses with `interrupt()` for approval before a refund node, then resume it) and `bloom::analyze` (a parallel fan-out
raises `InvalidUpdateError` — does the channel need a reducer, or should the nodes write distinct keys; a resumed thread
charged a card twice — which side effect ran before the interrupt). The execution model is the most commonly shallow
area: engineers wire nodes and edges but cannot reason about super-steps, at-least-once node execution, durability
modes, or what replay re-runs without hands-on practice. `bloom::evaluate` lives in architecture and deployment choices:
subagents vs handoffs vs router for a multi-agent system, which durability mode a workload can afford, and which
hosting option and auth model a multi-tenant deployment needs.

| Level               | Example card type                                                                                                                     |
|---------------------|---------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What are the three `durability` modes of a LangGraph run, from least to most durable?                                                 |
| `bloom::understand` | Why does code placed before an `interrupt()` call run a second time when the thread is resumed?                                       |
| `bloom::apply`      | Build a graph that checkpoints to Postgres and pauses with `interrupt()` before a refund node, then resume it with the human's answer |
| `bloom::analyze`    | A parallel fan-out into one node raises `InvalidUpdateError`. Walk through the causes and choose between a reducer and separate keys  |
| `bloom::evaluate`   | Three specialist agents must cooperate on support tickets. Choose between subagents, handoffs, and a router, and justify it           |
