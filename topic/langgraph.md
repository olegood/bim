# LangGraph Tag Taxonomy

Tag taxonomy for LangGraph — the stateful, cyclic graph framework for building controllable agents and multi-agent
workflows on top of LangChain. Follows the
`topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::langgraph` — all LangGraph knowledge lives under this single root. Search with
`tag:topic::langgraph*` to find every card in the ecosystem.

**Scope:** Covers LangGraph core (Python): the `StateGraph` and `Graph` APIs, state schemas and reducers, nodes and
edges, conditional and dynamic routing, the `Command` API, persistence and checkpointers, threads and memory store,
streaming modes, human-in-the-loop interrupts and time-travel, tool integration, prebuilt ReAct agents, multi-agent
architectures (supervisor, swarm, hierarchical), subgraphs, the Functional API (`entrypoint`/`task`), and the
LangGraph Platform (CLI, Server, Studio, SDK). LangChain primitives (models, tools, retrievers) are referenced where
used but defined in `langchain.md`; tracing and evaluation of graph runs live there too, under
`topic::langchain::langsmith::*`. Search the whole Lang* ecosystem with `tag:topic::langchain* or tag:topic::langgraph*`.
A model, tool, or retriever used by a node is a LangChain card; the node, edge, channel, or checkpoint that runs it is a
LangGraph card; the trace or evaluation of the run is a LangSmith card (`langchain::langsmith::*`).

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. State/reducers, persistence,
human-in-the-loop, and multi-agent each justify a third level throughout.

**Related files:**

- `langchain.md` — `topic::langchain::*` owns components and composition (LCEL, models, prompts, parsers, retrieval,
  RAG, tools, memory, LangServe) and, under `langchain::langsmith::*`, observability and evaluation (tracing, threads,
  runs, datasets, experiments, evaluators, Prompt Hub); this file is the only home for LangGraph tags
- `ai.md` — `topic::ai::agent::*` owns framework-neutral agent theory (ReAct, planning, multi-agent, HITL); this file
  keeps how LangGraph implements it

---

## Table of Contents

- [Core Concepts and Architecture](#core-concepts-and-architecture)
- [State and Schemas](#state-and-schemas)
- [Reducers and State Updates](#reducers-and-state-updates)
- [Nodes](#nodes)
- [Edges and Control Flow](#edges-and-control-flow)
- [The Command API](#the-command-api)
- [Graph Construction and Compilation](#graph-construction-and-compilation)
- [Tools and the Tool Node](#tools-and-the-tool-node)
- [Prebuilt Agents](#prebuilt-agents)
- [Persistence and Checkpointers](#persistence-and-checkpointers)
- [Memory and the Store](#memory-and-the-store)
- [Human-in-the-Loop](#human-in-the-loop)
- [Time Travel](#time-travel)
- [Streaming](#streaming)
- [Subgraphs](#subgraphs)
- [Multi-Agent Architectures](#multi-agent-architectures)
- [Functional API](#functional-api)
- [LangGraph Platform and Deployment](#langgraph-platform-and-deployment)
- [Observability and Debugging](#observability-and-debugging)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts and Architecture

```
topic::langgraph::concepts::what-is          # LangGraph: low-level orchestration framework for stateful, cyclic, multi-actor LLM apps
topic::langgraph::concepts::why              # why LangGraph: cycles, branching, persistence, human-in-the-loop that DAG chains can't express
topic::langgraph::concepts::vs-langchain     # LangGraph vs LangChain: LangChain = linear LCEL DAG; LangGraph = explicit graph with cycles and state
topic::langgraph::concepts::vs-agent-executor # LangGraph vs AgentExecutor: replaces the opaque agent loop with an inspectable, resumable graph
topic::langgraph::concepts::graph-as-runnable # CompiledGraph is a Runnable: exposes invoke/stream/batch/ainvoke; composes inside LCEL
topic::langgraph::concepts::pregel           # Pregel runtime: LangGraph's BSP (bulk synchronous parallel) execution engine under the hood
topic::langgraph::concepts::super-step       # super-step: one synchronous tick; all active nodes run, then state updates apply together
topic::langgraph::concepts::message-passing  # message passing: nodes communicate only via shared state channels, not direct calls
topic::langgraph::concepts::channels         # channels: typed state slots; reducers define how concurrent writes to a channel merge
topic::langgraph::concepts::actor-model      # actor model: each node is an actor reading/writing channels; inspired by Pregel and Apache Beam
topic::langgraph::concepts::deterministic    # determinism: same input + checkpoint replays identically; key to time-travel and debugging
topic::langgraph::concepts::low-level        # positioning: LangGraph is intentionally low-level; prebuilt agents are thin layers over it
```

---

## State and Schemas

```
topic::langgraph::state::concept             # state: a shared, typed object passed between nodes; each node reads it and returns partial updates
topic::langgraph::state::typeddict           # TypedDict schema: most common state definition; declares channel names and types
topic::langgraph::state::pydantic            # Pydantic BaseModel state: runtime validation of state at node boundaries; stricter than TypedDict
topic::langgraph::state::dataclass           # dataclass state: lightweight alternative; supports defaults and __post_init__ validation
topic::langgraph::state::messages-state      # MessagesState: prebuilt state with a single `messages` key reduced by add_messages
topic::langgraph::state::partial-updates     # nodes return partial dicts: only the keys they change; unset keys are left untouched
topic::langgraph::state::annotated           # Annotated[type, reducer]: attach a reducer to a channel so concurrent writes merge correctly
topic::langgraph::state::input-schema        # input schema: separate TypedDict defining the public input shape vs internal state
topic::langgraph::state::output-schema       # output schema: filter internal state down to a public output shape via output= on StateGraph
topic::langgraph::state::private-state       # private/internal channels: keys used between nodes but excluded from input/output schemas
topic::langgraph::state::multiple-schemas    # multiple schemas: nodes can declare their own input/output state subsets for type safety
topic::langgraph::state::context-vs-state    # state (mutable, checkpointed) vs runtime context/config (immutable per-run, e.g. user_id)
```

---

## Reducers and State Updates

```
topic::langgraph::reducers::concept          # reducer: function (current, update) -> merged; defines how a channel combines writes
topic::langgraph::reducers::default          # default reducer: last-write-wins overwrite; used when no reducer is annotated
topic::langgraph::reducers::add-messages     # add_messages: appends messages, dedupes/updates by message id, coerces dict to Message
topic::langgraph::reducers::operator-add     # operator.add: list concatenation reducer; accumulate items across nodes
topic::langgraph::reducers::custom           # custom reducer: any pure (a, b) -> c function; e.g. set union, max, dict merge
topic::langgraph::reducers::remove-message   # RemoveMessage: special object passed through add_messages to delete a message by id
topic::langgraph::reducers::message-id       # message ids: add_messages matches on id to update-in-place rather than append duplicates
topic::langgraph::reducers::concurrent-writes # concurrent writes: when parallel nodes write one channel, the reducer MUST be associative
topic::langgraph::reducers::invalid-update   # InvalidUpdateError: two nodes wrote a channel with no reducer to merge them — add a reducer
```

---

## Nodes

```
topic::langgraph::nodes::concept             # node: a Python callable (state, config) -> partial state update; the unit of work
topic::langgraph::nodes::add-node            # .add_node("name", fn): register a node; name defaults to fn.__name__ if omitted
topic::langgraph::nodes::sync-async          # sync vs async nodes: async def nodes enable concurrent I/O; mix freely in one graph
topic::langgraph::nodes::node-signature      # node signature: receives state (and optionally config/RunnableConfig, store, writer)
topic::langgraph::nodes::return-value        # return value: dict of channel updates, a Command, or None (no state change)
topic::langgraph::nodes::runnable-node       # a node can be any Runnable (a chain, a model, a tool) — not just a plain function
topic::langgraph::nodes::config-access       # config access: read thread_id, run metadata, and configurable values from the config arg
topic::langgraph::nodes::store-access        # store access: declare a `store` param to read/write long-term cross-thread memory
topic::langgraph::nodes::writer-access       # StreamWriter: declare a `writer` param to emit custom data via the "custom" stream mode
topic::langgraph::nodes::retry-policy        # RetryPolicy: per-node retries on exception; max_attempts, backoff, retry_on predicate
topic::langgraph::nodes::cache-policy        # CachePolicy: cache a node's output keyed by input; skip recomputation on identical state
topic::langgraph::nodes::defer               # deferred node (defer=True): wait until all other pending paths settle before running (fan-in)
```

---

## Edges and Control Flow

```
topic::langgraph::edges::concept             # edge: a transition declaring which node(s) run next after the current super-step
topic::langgraph::edges::add-edge            # .add_edge(src, dest): unconditional edge; always go src -> dest
topic::langgraph::edges::start-end           # START and END: sentinel nodes marking graph entry and termination; from langgraph.graph
topic::langgraph::edges::set-entry-point     # .set_entry_point("n") / add_edge(START, "n"): declare the first node to execute
topic::langgraph::edges::conditional         # .add_conditional_edges(src, router_fn, path_map): branch on router_fn's return value
topic::langgraph::edges::router-function     # router function: (state) -> next node name, list of names, END, or a Command
topic::langgraph::edges::path-map            # path_map dict: maps router return values to node names; also documents the graph topology
topic::langgraph::edges::parallel-fan-out    # fan-out: one node with edges to several nodes runs them in parallel in the next super-step
topic::langgraph::edges::fan-in              # fan-in: multiple branches converging on one node; that node runs once after all complete
topic::langgraph::edges::send                # Send(node, state): dynamically dispatch N parallel instances of a node with per-item state
topic::langgraph::edges::map-reduce          # map-reduce: router returns a list of Send objects to map work, then fan-in to reduce
topic::langgraph::edges::conditional-entry   # conditional entry: add_conditional_edges(START, fn) to pick the first node dynamically
topic::langgraph::edges::recursion-limit     # recursion_limit: max super-steps before GraphRecursionError; guards against infinite cycles
topic::langgraph::edges::cycle               # cycles: edges that loop back (e.g. agent -> tools -> agent); the core feature DAGs lack
```

---

## The Command API

```
topic::langgraph::command::concept           # Command: a node return value that combines a state update AND control flow in one object
topic::langgraph::command::update            # Command(update={...}): apply state changes; equivalent to returning a plain dict
topic::langgraph::command::goto              # Command(goto="node"): route to a node from inside the node body, replacing a conditional edge
topic::langgraph::command::update-and-goto   # Command(update={...}, goto="node"): mutate state and route in a single return
topic::langgraph::command::graph-parent      # Command(graph=Command.PARENT): navigate to a node in the parent graph from a subgraph
topic::langgraph::command::resume            # Command(resume=value): the object passed to invoke/stream to answer an interrupt()
topic::langgraph::command::send-in-goto      # goto can be a Send or list of Sends: dynamic parallel dispatch from within a node
topic::langgraph::command::vs-conditional    # Command vs conditional edges: Command co-locates routing with logic; edges keep them declarative
```

---

## Graph Construction and Compilation

```
topic::langgraph::build::stategraph          # StateGraph(StateSchema): the primary builder; add nodes/edges then compile
topic::langgraph::build::compile             # .compile(): validates the graph, wires channels, returns a runnable CompiledStateGraph
topic::langgraph::build::compile-checkpointer # compile(checkpointer=...): attach persistence so state survives across invocations
topic::langgraph::build::compile-store       # compile(store=...): attach a long-term memory store available to all nodes
topic::langgraph::build::interrupt-before    # compile(interrupt_before=["n"]): pause before a node for human review
topic::langgraph::build::interrupt-after     # compile(interrupt_after=["n"]): pause after a node to inspect its output
topic::langgraph::build::validation          # compile-time validation: dangling edges, unreachable nodes, missing reducers raise here
topic::langgraph::build::get-graph           # .get_graph(): returns the topology; .draw_mermaid_png() / draw_ascii() to visualise
topic::langgraph::build::config-schema       # config_schema: declare typed `configurable` fields (e.g. model name) for runtime config
topic::langgraph::build::invoke              # .invoke(input, config): run to completion; returns final state (or output schema)
topic::langgraph::build::stream              # .stream(input, config, stream_mode): iterate over execution; see Streaming section
topic::langgraph::build::batch               # .batch([inputs]): run multiple inputs; each needs its own thread_id when checkpointed
```

---

## Tools and the Tool Node

```
topic::langgraph::tools::tool-node           # ToolNode: prebuilt node that executes the tool_calls on the last AIMessage; returns ToolMessages
topic::langgraph::tools::tools-condition     # tools_condition: prebuilt router -> "tools" if the AIMessage has tool_calls, else END
topic::langgraph::tools::bind-tools          # llm.bind_tools(tools): attach tool schemas so the model emits structured tool_calls
topic::langgraph::tools::tool-message        # ToolMessage: carries a tool result back into state keyed by tool_call_id
topic::langgraph::tools::toolnode-errors     # ToolNode(handle_tool_errors=...): catch tool exceptions and feed the error back to the model as a ToolMessage
topic::langgraph::tools::injected-state      # InjectedState: inject graph state into a tool's args without exposing it to the model
topic::langgraph::tools::injected-store      # InjectedStore: give a tool access to the long-term store without it being a model-visible arg
topic::langgraph::tools::command-tool        # tool returning Command: a tool can update state or route the graph (e.g. handoff tools)
topic::langgraph::tools::tool-loop           # the agent loop: model -> tools_condition -> ToolNode -> back to model until no tool_calls
topic::langgraph::tools::parallel-tools      # parallel tool calls: ToolNode executes multiple tool_calls from one AIMessage concurrently
```

---

## Prebuilt Agents

```
topic::langgraph::prebuilt::create-react-agent # create_react_agent(model, tools): one-call ReAct agent compiled as a graph
topic::langgraph::prebuilt::react-loop       # built-in loop: reason -> act (tools) -> observe -> repeat until a final answer
topic::langgraph::prebuilt::prompt           # prompt arg: system prompt as string, SystemMessage, or callable(state) -> messages
topic::langgraph::prebuilt::response-format  # response_format: pass a schema to coerce the agent's final answer into structured output
topic::langgraph::prebuilt::pre-model-hook   # pre_model_hook: node run before the model each turn (e.g. trim/summarise messages)
topic::langgraph::prebuilt::post-model-hook  # post_model_hook: node run after the model (e.g. guardrails, human approval)
topic::langgraph::prebuilt::state-modifier   # custom state schema: extend create_react_agent with extra channels via state_schema
topic::langgraph::prebuilt::checkpointer-arg # create_react_agent(checkpointer=...): add memory to the prebuilt agent in one arg
topic::langgraph::prebuilt::when-to-drop     # when to drop prebuilts: switch to a hand-built StateGraph when you need custom control flow
```

---

## Persistence and Checkpointers

```
topic::langgraph::persistence::concept       # persistence: LangGraph snapshots state after every super-step so runs are durable and resumable
topic::langgraph::persistence::checkpoint     # checkpoint: an immutable snapshot of channel values + next nodes at one super-step
topic::langgraph::persistence::checkpointer   # checkpointer (BaseCheckpointSaver): the pluggable backend that reads/writes checkpoints
topic::langgraph::persistence::memory-saver   # InMemorySaver / MemorySaver: in-process checkpointer for development and tests; not durable
topic::langgraph::persistence::sqlite-saver   # SqliteSaver: file-backed checkpointer; good for local single-process apps
topic::langgraph::persistence::postgres-saver # PostgresSaver: production checkpointer; .setup() creates tables; supports connection pools
topic::langgraph::persistence::redis-saver    # RedisSaver: low-latency checkpointer backed by Redis; community/optional package
topic::langgraph::persistence::thread-id      # thread_id: the conversation key in config["configurable"]; isolates one run's checkpoint history
topic::langgraph::persistence::thread         # thread: the full ordered sequence of checkpoints sharing one thread_id
topic::langgraph::persistence::get-state      # graph.get_state(config): fetch the latest StateSnapshot for a thread
topic::langgraph::persistence::state-snapshot # StateSnapshot: values, next nodes, config, metadata, created_at, parent checkpoint
topic::langgraph::persistence::get-state-history # graph.get_state_history(config): all past checkpoints — the basis for time-travel
topic::langgraph::persistence::update-state   # graph.update_state(config, values, as_node): write a new checkpoint by hand
topic::langgraph::persistence::checkpoint-ns  # checkpoint_ns: namespace separating parent vs subgraph checkpoints within a thread
topic::langgraph::persistence::pending-writes # pending writes: partial node outputs persisted so a crashed super-step resumes cleanly
topic::langgraph::persistence::serde          # serialization: JsonPlusSerializer encodes messages/objects; custom serde for special types
```

---

## Memory and the Store

```
topic::langgraph::memory::short-vs-long       # short-term (thread-scoped state via checkpointer) vs long-term (cross-thread via Store)
topic::langgraph::memory::store-concept       # BaseStore: key-value store for memories shared across threads/users; separate from checkpoints
topic::langgraph::memory::in-memory-store     # InMemoryStore: dev store; supports optional embedding-based semantic search over items
topic::langgraph::memory::postgres-store      # PostgresStore: production long-term store; .setup() creates tables; vector search support
topic::langgraph::memory::namespaces          # namespaces: tuple keys (e.g. (user_id, "memories")) to scope and isolate stored items
topic::langgraph::memory::put-get             # store.put(namespace, key, value) / get / delete: CRUD over JSON memory items
topic::langgraph::memory::search              # store.search(namespace, query=...): semantic or filtered retrieval of stored memories
topic::langgraph::memory::semantic-memory     # semantic memory: facts about the user/world persisted and recalled across sessions
topic::langgraph::memory::episodic-memory     # episodic memory: past interaction summaries stored for few-shot recall later
topic::langgraph::memory::pre-model-trim      # where trimming hooks in: a pre_model_hook node caps thread tokens each turn (the trim utility itself is a LangChain card)
topic::langgraph::memory::summarisation       # running summary: collapse old messages into a summary channel to bound context growth
topic::langgraph::memory::delete-messages     # pruning history: emit RemoveMessage via add_messages to drop stale turns from state
```

---

## Human-in-the-Loop

```
topic::langgraph::hitl::concept              # human-in-the-loop: pause a run for a person to approve, edit, or supply input, then resume
topic::langgraph::hitl::interrupt-fn         # interrupt(value): dynamic interrupt called inside a node; surfaces value and halts the run
topic::langgraph::hitl::resume               # resume: invoke(Command(resume=answer), config) re-enters the node and returns the answer
topic::langgraph::hitl::static-interrupt     # static interrupts: interrupt_before/after at compile time; pause at fixed nodes
topic::langgraph::hitl::dynamic-interrupt    # dynamic interrupt(): pause conditionally from within node logic — more flexible than static
topic::langgraph::hitl::approve-reject       # approve/reject pattern: interrupt before a sensitive tool; resume with the human's decision
topic::langgraph::hitl::edit-state           # edit state: update_state to correct the agent's proposed action before resuming
topic::langgraph::hitl::review-tool-calls    # review tool calls: pause on tool_calls so a human can approve, edit args, or cancel
topic::langgraph::hitl::checkpointer-required # checkpointer is required: interrupts persist the paused state to a thread to resume later
topic::langgraph::hitl::multiple-interrupts  # multiple interrupts: a Command(resume=...) maps to the matching interrupt by order/id
topic::langgraph::hitl::interrupt-vs-input   # interrupt vs NodeInterrupt (deprecated): prefer the interrupt() function in current versions
```

---

## Time Travel

```
topic::langgraph::time-travel::concept       # time travel: rewind a thread to a past checkpoint and re-run from there
topic::langgraph::time-travel::replay        # replay: invoke with a past checkpoint_id in config to re-execute deterministically up to it
topic::langgraph::time-travel::fork          # fork: update_state at an old checkpoint to branch a new history (what-if exploration)
topic::langgraph::time-travel::checkpoint-id  # checkpoint_id: address a specific snapshot within a thread for replay or forking
topic::langgraph::time-travel::debugging     # debugging use: inspect get_state_history, find the bad step, edit state, and resume
```

---

## Streaming

```
topic::langgraph::streaming::concept         # streaming: observe a run incrementally instead of waiting for the final state
topic::langgraph::streaming::stream-modes    # stream_mode options: values, updates, messages, custom, debug — combinable as a list
topic::langgraph::streaming::values          # "values": emit the full state after each super-step
topic::langgraph::streaming::updates         # "updates": emit only the delta each node produced (keyed by node name) — most common
topic::langgraph::streaming::messages        # "messages": stream LLM tokens as (message_chunk, metadata) for chat-style UIs
topic::langgraph::streaming::custom          # "custom": stream arbitrary data a node emits via the StreamWriter (get_stream_writer)
topic::langgraph::streaming::debug           # "debug": emit detailed checkpoint and task events for tracing the run
topic::langgraph::streaming::astream-events  # .astream_events(version="v2"): granular event stream across nested chains and subgraphs
topic::langgraph::streaming::subgraph-stream # subgraphs=True: include events from nested subgraphs in the stream output
topic::langgraph::streaming::multiple-modes  # passing a list of modes yields (mode, chunk) tuples so a UI can route each stream type
```

---

## Subgraphs

```
topic::langgraph::subgraph::concept          # subgraph: a compiled graph used as a node inside a parent graph; enables composition/reuse
topic::langgraph::subgraph::shared-state      # shared-state subgraph: parent and child share channel keys; added directly as a node
topic::langgraph::subgraph::different-state   # different-state subgraph: wrap in a function that translates parent state in and out
topic::langgraph::subgraph::add-as-node      # add a compiled subgraph: builder.add_node("sub", compiled_subgraph)
topic::langgraph::subgraph::checkpoint-ns     # subgraph checkpoints: stored under a checkpoint namespace within the parent thread
topic::langgraph::subgraph::stream-subgraph   # streaming subgraphs: pass subgraphs=True to surface nested node updates
topic::langgraph::subgraph::command-parent    # subgraph -> parent navigation: Command(graph=Command.PARENT, goto="node")
topic::langgraph::subgraph::use-cases         # use cases: multi-agent teams, reusable skill modules, encapsulating complex sub-flows
```

---

## Multi-Agent Architectures

```
topic::langgraph::multiagent::concept        # multi-agent: decompose a system into specialised agents coordinated via a graph
topic::langgraph::multiagent::why            # why multi-agent: separation of concerns, focused tool sets, parallelism, easier evaluation
topic::langgraph::multiagent::network        # network architecture: every agent can hand off to every other agent (fully connected)
topic::langgraph::multiagent::supervisor     # supervisor: a router agent decides which worker agent runs next each turn
topic::langgraph::multiagent::supervisor-tools # supervisor-as-tools: workers exposed as tools the supervisor calls (langgraph-supervisor)
topic::langgraph::multiagent::hierarchical   # hierarchical teams: supervisors of supervisors; subgraph teams under a top supervisor
topic::langgraph::multiagent::handoff        # handoff: an agent transfers control (and optionally state) to another via a Command
topic::langgraph::multiagent::handoff-tool   # handoff tool: a tool returning Command(goto=agent, graph=PARENT) to transfer control
topic::langgraph::multiagent::swarm          # swarm: decentralised agents hand off peer-to-peer; the active agent is tracked in state
topic::langgraph::multiagent::shared-messages # shared message history vs scoped: decide whether agents see each other's full transcripts
topic::langgraph::multiagent::supervisor-lib  # langgraph-supervisor: prebuilt helper to build supervisor topologies quickly
topic::langgraph::multiagent::swarm-lib       # langgraph-swarm: prebuilt helper implementing the swarm handoff pattern
```

---

## Functional API

```
topic::langgraph::functional::concept        # Functional API: build durable workflows with decorators instead of an explicit graph
topic::langgraph::functional::entrypoint     # @entrypoint(checkpointer=...): marks the workflow's main function; gets persistence + streaming
topic::langgraph::functional::task           # @task: marks a unit of work; calls return futures, enabling parallelism and checkpointing
topic::langgraph::functional::vs-graph       # Functional vs Graph API: same runtime/features; functional suits linear code with control flow
topic::langgraph::functional::checkpointing  # automatic checkpointing: tasks resume from the last completed task after failure/interrupt
topic::langgraph::functional::interrupt      # interrupt() works inside an entrypoint for human-in-the-loop without a StateGraph
topic::langgraph::functional::entrypoint-final # entrypoint.final(value, save): return a value while persisting a different state
topic::langgraph::functional::when-to-use    # use when: imperative control flow is clearer than a graph; still want durability/HITL
```

---

## LangGraph Platform and Deployment

```
topic::langgraph::platform::concept          # LangGraph Platform: managed/self-hosted infra for deploying, scaling, and managing graphs
topic::langgraph::platform::server           # LangGraph Server: opinionated API server exposing assistants, threads, runs, store, crons
topic::langgraph::platform::cli              # langgraph-cli: `langgraph dev` (local), `langgraph build`, `langgraph up` (Docker)
topic::langgraph::platform::config-json      # langgraph.json: declares graphs, dependencies, env, and auth for the build
topic::langgraph::platform::assistants       # assistants: a graph + a saved configuration (model, prompt) that clients invoke by id
topic::langgraph::platform::threads-api      # threads API: create/list threads; the server manages checkpoint persistence for you
topic::langgraph::platform::runs-api         # runs API: background, streaming, and stateless runs against an assistant/thread
topic::langgraph::platform::sdk              # LangGraph SDK: Python/JS client (get_client) to call the server's assistants and runs
topic::langgraph::platform::remote-graph     # RemoteGraph: use a deployed graph as a Runnable/subgraph from another process
topic::langgraph::platform::studio          # LangGraph Studio: visual IDE to run, inspect state, edit, and time-travel through graphs
topic::langgraph::platform::double-texting   # double-texting: interrupt/rollback/reject/enqueue strategies when a new input arrives mid-run
topic::langgraph::platform::cron            # cron jobs: schedule recurring runs of an assistant on the server
topic::langgraph::platform::auth            # custom auth: @auth handlers to authenticate requests and authorize per-resource access
topic::langgraph::platform::deploy-options  # deployment options: Cloud SaaS, self-hosted (Lite/Enterprise), or standalone container
```

---

## Observability and Debugging

In-process debugging only. Trace collection, thread views, and evaluation of graph runs are LangSmith concerns and live
in `langchain.md` — start at
`topic::langchain::langsmith::integration::langgraph` and `topic::langchain::langsmith::thread::langgraph`.

```
topic::langgraph::observability::draw        # visualising topology: get_graph().draw_mermaid_png() or draw_ascii() for a quick diagram
topic::langgraph::observability::debug-mode  # debug stream mode: emit task/checkpoint events to trace what ran each super-step
topic::langgraph::observability::state-history # inspecting history: get_state_history to walk every checkpoint when diagnosing a bad run
topic::langgraph::observability::recursion-error # GraphRecursionError: a cycle never reached END; raise recursion_limit or fix the router
topic::langgraph::observability::invalid-update # InvalidUpdateError: concurrent writes without a reducer — add an Annotated reducer
topic::langgraph::observability::studio-debug # Studio debugging: step through nodes, edit state at a checkpoint, and resume interactively
```

---

## Bloom's Guidance

### Bloom's — the most common gap for LangGraph

LangGraph decks cluster at `bloom::remember` (what does `add_messages` do) and
`bloom::understand` (why a checkpointer is required for human-in-the-loop). The practitioner gap is at `bloom::apply`
(build a ReAct agent with a Postgres checkpointer and an approval interrupt before tool execution) and `bloom::analyze`
(a parallel fan-out raises `InvalidUpdateError` — diagnose whether the channel needs a reducer or the nodes should write
distinct keys). The multi-agent section demands
`bloom::evaluate` because choosing between a supervisor, a swarm, and a single ReAct agent involves genuine
architectural trade-offs. The most commonly shallow area is the execution model — engineers can wire nodes and edges but
cannot reason about super-steps, channel reducers, and deterministic replay without hands-on practice.

| Level               | Example card type                                                                                                                                  |
|---------------------|----------------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What are the five `stream_mode` values (values, updates, messages, custom, debug)?                                                                 |
| `bloom::understand` | Why does a dynamic `interrupt()` require a checkpointer to be configured on the compiled graph?                                                    |
| `bloom::apply`      | Build a ReAct agent that persists to Postgres and pauses for human approval before any tool call, then resumes with the human's decision           |
| `bloom::analyze`    | A parallel fan-out into one node raises `InvalidUpdateError`. Walk through the causes and decide between adding a reducer or writing separate keys |
| `bloom::evaluate`   | A team needs three cooperating agents. Should they use a supervisor, a swarm, or one ReAct agent with all tools? Justify with trade-offs           |
