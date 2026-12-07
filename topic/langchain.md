# LangChain and LangSmith Tag Taxonomy

Tag taxonomy for the LangChain ecosystem and LangSmith, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::langchain` — all LangChain and LangSmith knowledge lives under this single root. Search with
`tag:topic::langchain*` to find every card in the ecosystem, and `tag:topic::langchain::langsmith*` for LangSmith alone.

**Scope:** Covers the LangChain framework itself (Python): core abstractions and LCEL, chat models and embeddings,
prompt templates, output parsers, document loaders and splitters, vector stores and retrievers, RAG patterns, tools,
agents and `AgentExecutor`, memory and chat history, callbacks and streaming, and LangServe, with legacy chain patterns
where they still appear in production code and interviews. It also covers LangSmith end to end under
`langchain::langsmith`: tracing and the run data model, workspaces, the trace UI, monitoring, threads, feedback and
annotation queues, datasets, experiments and evaluators, online evaluation, the Prompt Hub and Playground, the SDK,
OpenTelemetry integration, deployment and data governance, and its pitfalls — LangSmith is framework-agnostic and
applies to plain provider-SDK code too, but it lives here. Anything you compose is a LangChain card, anything you
observe, score, or version is a LangSmith card, and graph orchestration with cycles and durable state belongs to
LangGraph; search the whole stack with `tag:topic::langchain* or tag:topic::langgraph*`.

**Version:** LangSmith is a continuously deployed SaaS product; UI details and limits change without notice. Two
migrations matter for older material: the environment prefix moved from `LANGCHAIN_*` to `LANGSMITH_*` (both still
work), and evaluators moved from the `(run, example)` signature and `LangChainStringEvaluator` to the `(inputs,
outputs, reference_outputs)` signature plus the separate `openevals` package. Prefer cards on the *mechanism* over
cards on pricing, retention, or quota numbers.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. LCEL Runnables and retrieval each
justify a third level throughout. `langchain::langsmith::*` is the exception: it is a whole product nested under this
root, so its leaves sit at four levels (`langchain::langsmith::<area>::<leaf>`) and go no deeper.

**Related files:**

- `langgraph.md` — `topic::langgraph::*` owns orchestration (`StateGraph`, state and reducers, persistence,
  human-in-the-loop, multi-agent, Platform), the layer that replaced `AgentExecutor`; this file keeps the components a
  node calls and how graph runs, threads, and Platform deployments appear in LangSmith (`langsmith::thread::*`,
  `langsmith::integration::langgraph*`)
- `observability.md` — `topic::obs::otel::*` owns OpenTelemetry itself (spec, SDKs, OTLP, the Collector, export to
  backends); this file keeps LangSmith's OTLP ingest and export and its GenAI semantic-convention mapping
  (`langsmith::integration::otel-*`)
- `ai.md` — `topic::ai::eval-ai::*` owns vendor-neutral evaluation theory (LLM-as-judge, faithfulness, regression
  evals) and `topic::ai::sysdesign::*` LLM system design (observability, prompt versioning, feedback loops); this
  file owns the LangChain library and LangSmith's tooling in depth
- `ollama.md` — `topic::ollama::*` owns the Ollama server, its models, and its API; this file keeps `ChatOllama`
  and the `langchain-ollama` package (`models::ollama`)

---

## Table of Contents

- [Core Concepts and Architecture](#core-concepts-and-architecture)
- [LangChain Expression Language (LCEL)](#langchain-expression-language-lcel)
- [Models — LLMs and Chat Models](#models--llms-and-chat-models)
- [Embeddings](#embeddings)
- [Prompt Templates](#prompt-templates)
- [Output Parsers](#output-parsers)
- [Document Loaders and Text Splitters](#document-loaders-and-text-splitters)
- [Vector Stores and Retrievers](#vector-stores-and-retrievers)
- [RAG Patterns](#rag-patterns)
- [Tools](#tools)
- [Agents and AgentExecutor](#agents-and-agentexecutor)
- [Memory and Chat History](#memory-and-chat-history)
- [Callbacks and Streaming](#callbacks-and-streaming)
- [LangServe](#langserve)
- [LangSmith — Tracing and Observability](#langsmith--tracing-and-observability)
- [LangSmith — Feedback, Datasets, and Evaluation](#langsmith--feedback-datasets-and-evaluation)
- [LangSmith — Prompts, SDK, and Operations](#langsmith--prompts-sdk-and-operations)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts and Architecture

```
topic::langchain::concepts::what-is          # LangChain: composable framework for building LLM-powered apps; Python and TypeScript
topic::langchain::concepts::packages         # package split: langchain-core, langchain, langchain-community, langchain-openai, etc.
topic::langchain::concepts::runnable         # Runnable: base abstraction; any component with invoke/stream/batch/ainvoke
topic::langchain::concepts::runnable-protocol # Runnable Protocol: consistent interface across all LangChain components
topic::langchain::concepts::lcel             # LCEL (LangChain Expression Language): pipe operator | to compose Runnables into chains
topic::langchain::concepts::chain            # chain: composed sequence of Runnables; legacy LLMChain vs LCEL chain
topic::langchain::concepts::schema          # schema: HumanMessage, AIMessage, SystemMessage, FunctionMessage, ToolMessage
topic::langchain::concepts::context-window  # context management: passing only relevant history or docs; avoid token overflow
topic::langchain::concepts::vs-llamaindex   # LangChain vs LlamaIndex: LangChain broader; LlamaIndex RAG-first with query engine focus
topic::langchain::concepts::vs-haystack     # LangChain vs Haystack: architecture differences; pipeline model vs composable Runnables
topic::langchain::concepts::migration-v02   # migration from 0.1 to 0.2/0.3: AgentExecutor → LangGraph; LLMChain → LCEL; deprecated APIs
```

---

## LangChain Expression Language (LCEL)

```
topic::langchain::lcel::pipe-operator        # | operator: chains Runnables; output of left becomes input of right
topic::langchain::lcel::invoke               # invoke(input): synchronous single-call execution; returns final output
topic::langchain::lcel::stream               # stream(input): yields chunks as they arrive; supports streaming responses
topic::langchain::lcel::batch                # batch([inputs]): parallel execution of multiple inputs; max_concurrency option
topic::langchain::lcel::ainvoke              # ainvoke: async version of invoke; required for FastAPI/async frameworks
topic::langchain::lcel::astream             # astream: async streaming; async for chunk in chain.astream(input)
topic::langchain::lcel::abatch              # abatch: async batch; runs inputs concurrently with asyncio
topic::langchain::lcel::runnable-passthrough # RunnablePassthrough: passes input through unchanged; useful in parallel branches
topic::langchain::lcel::runnable-parallel   # RunnableParallel: runs multiple Runnables in parallel on same input; dict syntax
topic::langchain::lcel::runnable-lambda     # RunnableLambda: wraps a plain Python function as a Runnable
topic::langchain::lcel::runnable-map        # RunnableMap: alias for RunnableParallel; dict of named branches
topic::langchain::lcel::with-config         # .with_config(): attach runtime config (callbacks, tags, run_name, metadata)
topic::langchain::lcel::with-fallbacks      # .with_fallbacks([backup]): automatic fallback chain on exception
topic::langchain::lcel::with-retry          # .with_retry(stop_after_attempt=3): retry on transient errors
topic::langchain::lcel::bind               # .bind(**kwargs): partially bind parameters to a Runnable at definition time
topic::langchain::lcel::configurable-fields # .configurable_fields(): make certain parameters configurable at runtime via config
topic::langchain::lcel::configurable-alternatives # .configurable_alternatives(): swap entire Runnable at runtime (e.g., model selection)
topic::langchain::lcel::input-output-schema # .input_schema, .output_schema: Pydantic models describing expected types
topic::langchain::lcel::get-graph          # .get_graph(): returns a Graph object; visualize chain topology
```

---

## Models — LLMs and Chat Models

```
topic::langchain::models::llm                # BaseLLM: text-in, text-out; predict(text) interface; largely deprecated
topic::langchain::models::chat-model         # BaseChatModel: messages-in, AIMessage-out; recommended interface
topic::langchain::models::invoke-vs-predict  # invoke(messages) vs predict (deprecated); always use invoke/stream in new code
topic::langchain::models::openai             # ChatOpenAI: model, temperature, max_tokens, api_key, base_url params
topic::langchain::models::anthropic          # ChatAnthropic: model, temperature, max_tokens; uses Anthropic Messages API
topic::langchain::models::google             # ChatGoogleGenerativeAI / ChatVertexAI: Gemini integration
topic::langchain::models::bedrock            # ChatBedrock: AWS Bedrock; model_id, region_name, credentials
topic::langchain::models::ollama             # ChatOllama: local LLM via Ollama; model name, base_url
topic::langchain::models::huggingface        # HuggingFaceEndpoint / HuggingFacePipeline: open-source model inference
topic::langchain::models::fake               # FakeListLLM / FakeListChatModel: deterministic responses for unit testing
topic::langchain::models::structured-output  # .with_structured_output(schema): forces JSON output matching a Pydantic model
topic::langchain::models::bind-tools         # .bind_tools(tools): attaches tool schemas to model; enables tool-calling responses
topic::langchain::models::caching            # InMemoryCache, SQLiteCache, RedisCache: avoid duplicate LLM calls
topic::langchain::models::token-counting     # get_num_tokens(text): count tokens before sending; avoid context overflow
```

---

## Embeddings

```
topic::langchain::embeddings::concept        # Embeddings: dense vector representations of text; semantic similarity
topic::langchain::embeddings::openai         # OpenAIEmbeddings: text-embedding-3-small/large; dimensions param
topic::langchain::embeddings::bedrock        # BedrockEmbeddings: Titan Embeddings V2 via AWS Bedrock
topic::langchain::embeddings::huggingface    # HuggingFaceEmbeddings: sentence-transformers models; runs locally
topic::langchain::embeddings::google         # GoogleGenerativeAIEmbeddings: text-embedding-004 model
topic::langchain::embeddings::embed-query    # embed_query(text): single query embedding; returns List[float]
topic::langchain::embeddings::embed-documents # embed_documents(texts): batch embedding; more efficient than embed_query loop
topic::langchain::embeddings::dimensions     # embedding dimensions: 1536 (OpenAI ada-002), 3072 (text-embedding-3-large), 384 (MiniLM)
topic::langchain::embeddings::caching        # CacheBackedEmbeddings: wrap embedder + document store; skip re-embedding identical docs
```

---

## Prompt Templates

```
topic::langchain::prompts::prompt-template   # PromptTemplate: string template with {variables}; format(var=val) or invoke
topic::langchain::prompts::chat-prompt       # ChatPromptTemplate: list of (role, template) tuples; from_messages constructor
topic::langchain::prompts::from-messages     # from_messages([("system",…),("human",…)]): standard chat chain header
topic::langchain::prompts::message-placeholder # MessagesPlaceholder: injects a list of messages (e.g., chat_history) at a slot
topic::langchain::prompts::few-shot          # FewShotPromptTemplate: injects example input/output pairs before the question
topic::langchain::prompts::few-shot-chat     # FewShotChatMessagePromptTemplate: few-shot for chat models; example_selector support
topic::langchain::prompts::example-selector  # ExampleSelector: SemanticSimilarityExampleSelector, MaxMarginalRelevanceExampleSelector
topic::langchain::prompts::partial           # partial(): pre-bind some variables; useful for shared prompt components
topic::langchain::prompts::pipeline-prompt   # PipelinePromptTemplate: compose multiple named sub-prompts into one
topic::langchain::prompts::variables         # input_variables: declared input keys; validated at instantiation
```

---

## Output Parsers

```
topic::langchain::parsers::concept           # output parsers: transform raw model text into structured Python objects
topic::langchain::parsers::str-output        # StrOutputParser: extracts .content from AIMessage; passthrough for text chains
topic::langchain::parsers::pydantic          # PydanticOutputParser: wraps a Pydantic model; includes format instructions in prompt
topic::langchain::parsers::json              # JsonOutputParser: parses JSON from model output; tolerates markdown code fences
topic::langchain::parsers::structured        # StructuredOutputParser: list of ResponseSchema fields; older alternative to Pydantic
topic::langchain::parsers::list              # CommaSeparatedListOutputParser: splits comma-delimited model output into a list
topic::langchain::parsers::datetime          # DatetimeOutputParser: parses natural language dates to datetime objects
topic::langchain::parsers::enum              # EnumOutputParser: constrains model output to a predefined Python Enum
topic::langchain::parsers::auto-fix          # OutputFixingParser: wraps another parser; re-prompts model if parsing fails
topic::langchain::parsers::retry             # RetryWithErrorOutputParser: re-runs the full chain on parse failure with error context
topic::langchain::parsers::format-instructions # get_format_instructions(): inject into prompt to tell model the expected output format
```

---

## Document Loaders and Text Splitters

```
topic::langchain::loaders::concept           # Document: page_content (str) + metadata (dict); base class for all documents
topic::langchain::loaders::text-file         # TextLoader: reads .txt files; encoding param for non-ASCII files
topic::langchain::loaders::pdf               # PyPDFLoader, PDFMinerLoader, UnstructuredPDFLoader: extract text from PDF
topic::langchain::loaders::web               # WebBaseLoader: HTTP GET → BeautifulSoup parse; web_path list for multiple URLs
topic::langchain::loaders::html              # UnstructuredHTMLLoader: handles complex HTML with tables, images
topic::langchain::loaders::csv               # CSVLoader: row-per-Document; source metadata; column delimiter option
topic::langchain::loaders::json-loader       # JSONLoader: jq-style schema to extract fields; nested JSON support
topic::langchain::loaders::docx              # Docx2txtLoader, UnstructuredWordDocumentLoader: Word document ingestion
topic::langchain::loaders::directory         # DirectoryLoader: loads all files in a directory; glob pattern; recursive flag
topic::langchain::loaders::github            # GithubFileLoader: load files from a GitHub repo via API
topic::langchain::splitters::recursive-char  # RecursiveCharacterTextSplitter: default; tries separators in order; best general splitter
topic::langchain::splitters::character       # CharacterTextSplitter: splits on a single separator; simpler but less intelligent
topic::langchain::splitters::token          # TokenTextSplitter: splits by tokens using tiktoken; respects model context limits
topic::langchain::splitters::markdown        # MarkdownHeaderTextSplitter: splits on headers; preserves section metadata
topic::langchain::splitters::code            # RecursiveCharacterTextSplitter.from_language(): language-aware code splitting
topic::langchain::splitters::chunk-size      # chunk_size and chunk_overlap: key tuning params; overlap prevents context truncation at boundaries
```

---

## Vector Stores and Retrievers

```
topic::langchain::vectorstores::concept      # VectorStore: stores embeddings + metadata; supports similarity_search and as_retriever
topic::langchain::vectorstores::chroma       # Chroma: local/embedded vector DB; persist_directory for disk storage
topic::langchain::vectorstores::faiss        # FAISS: Facebook AI Similarity Search; in-memory; fast for prototype scale
topic::langchain::vectorstores::pinecone     # Pinecone: managed vector DB; serverless and pod-based; namespace isolation
topic::langchain::vectorstores::pgvector     # PGVector: PostgreSQL extension; pgvector column; hybrid search with SQL filters
topic::langchain::vectorstores::redis        # RedisVectorStore: Redis with RediSearch module; low-latency approximate NN
topic::langchain::vectorstores::elasticsearch # ElasticsearchStore: dense_vector field; kNN search; hybrid BM25 + vector
topic::langchain::vectorstores::from-documents # VectorStore.from_documents(docs, embedder): shortcut: embed + index in one call
topic::langchain::vectorstores::add-documents # .add_documents(docs): incremental indexing after initial creation
topic::langchain::vectorstores::similarity-search # .similarity_search(query, k=4): top-k by cosine distance; returns Documents
topic::langchain::vectorstores::similarity-score # .similarity_search_with_score: returns (Document, float) pairs; filter by score
topic::langchain::vectorstores::mmr          # .max_marginal_relevance_search: balance relevance + diversity; fetch_k param
topic::langchain::retrievers::as-retriever   # .as_retriever(search_type, search_kwargs): wrap VectorStore as a Retriever Runnable
topic::langchain::retrievers::search-types   # search_type: "similarity" (default), "mmr", "similarity_score_threshold"
topic::langchain::retrievers::multi-query    # MultiQueryRetriever: generates N query variants; unions results; reduces lexical gaps
topic::langchain::retrievers::contextual-compression # ContextualCompressionRetriever: extract relevant passages from retrieved docs
topic::langchain::retrievers::bm25           # BM25Retriever: keyword-based; no embeddings; useful for exact-match queries
topic::langchain::retrievers::ensemble       # EnsembleRetriever: RRF fusion of BM25 + vector results; hybrid search
topic::langchain::retrievers::parent-document # ParentDocumentRetriever: embeds small chunks; retrieves parent full-size chunk
topic::langchain::retrievers::self-query     # SelfQueryRetriever: LLM generates structured filters + semantic query from natural language
topic::langchain::retrievers::time-weighted  # TimeWeightedVectorStoreRetriever: recency decay on top of similarity score
```

---

## RAG Patterns

```
topic::langchain::rag::basic-chain           # basic RAG: loader → splitter → vectorstore → retriever | prompt | model | parser
topic::langchain::rag::create-retrieval-chain # create_retrieval_chain helper: wraps retriever + combine_docs_chain
topic::langchain::rag::create-stuff-chain    # create_stuff_documents_chain: formats docs into context; passes to model
topic::langchain::rag::conversational-rag    # conversational RAG: rephrase question using chat_history before retrieval
topic::langchain::rag::history-aware         # create_history_aware_retriever: uses LLM to rewrite standalone question from history
topic::langchain::rag::multi-hop             # multi-hop RAG: iterative retrieval; answer from first retrieval informs second query
topic::langchain::rag::hypothetical-document # HyDE (Hypothetical Document Embeddings): generate a hypothetical answer, embed it, retrieve
topic::langchain::rag::reranking             # post-retrieval reranking: CohereRerank, FlashrankRerank; applied before context stuffing
topic::langchain::rag::citations             # returning source documents: chain returns both answer and source_documents
topic::langchain::rag::streaming-rag         # streaming RAG: astream_events to stream tokens while retrieval runs
topic::langchain::rag::grading               # RAG self-grading: LLM scores retrieval relevance; filters irrelevant docs (CRAG pattern)
```

---

## Tools

```
topic::langchain::tools::concept             # Tool: a named, described Python function that an agent can call
topic::langchain::tools::basetool            # BaseTool: base class; name, description, args_schema (Pydantic), _run/_arun
topic::langchain::tools::tool-decorator      # @tool decorator: wraps any function; docstring becomes tool description
topic::langchain::tools::structured-tool     # StructuredTool: multiple typed args; uses Pydantic model for validation
topic::langchain::tools::args-schema         # args_schema: Pydantic BaseModel defining tool input; enables structured tool calling
topic::langchain::tools::return-direct       # return_direct=True: agent returns tool output directly without additional LLM call
topic::langchain::tools::tavily              # TavilySearchResults: built-in web search; returns snippets + URLs
topic::langchain::tools::wikipedia           # WikipediaQueryRun: search Wikipedia; returns page summaries
topic::langchain::tools::python-repl         # PythonREPLTool: execute Python code in a subprocess; returns stdout
topic::langchain::tools::bash                # ShellTool: run shell commands; use with caution in production
topic::langchain::tools::retriever-tool      # create_retriever_tool: wrap a Retriever as a tool for RAG-in-agent patterns
topic::langchain::tools::file-management     # FileManagementToolkit: read_file, write_file, list_directory tools as a set
topic::langchain::tools::error-handling      # ToolException, handle_tool_error: catch errors; return message rather than crash
topic::langchain::tools::async-tools         # _arun: async tool method; required for use in async agent loops
```

---

## Agents and AgentExecutor

```
topic::langchain::agents::concept            # agent: LLM decides which tools to call and in what order; loop until done
topic::langchain::agents::react              # ReAct: Reason + Act; Thought/Action/Observation loop; older pattern
topic::langchain::agents::tool-calling       # tool-calling agent (OpenAI/Anthropic tools): model returns structured tool_calls; preferred
topic::langchain::agents::create-tool-agent  # create_tool_calling_agent(llm, tools, prompt): LCEL agent runnable factory
topic::langchain::agents::agent-executor     # AgentExecutor: runs agent loop; max_iterations, handle_parsing_errors, verbose; legacy — new code uses a graph
topic::langchain::agents::executor-legacy    # AgentExecutor as LegacyChain: invoke({input}); returns {output, intermediate_steps}
topic::langchain::agents::intermediate-steps # intermediate_steps: list of (AgentAction, ToolOutput); full trace of reasoning
topic::langchain::agents::max-iterations     # max_iterations / max_execution_time: safety guards against infinite loops
topic::langchain::agents::handle-errors      # handle_parsing_errors=True: re-prompts agent on output parse failure
topic::langchain::agents::early-stopping     # early_stopping_method: "force" (generate final answer) vs "generate" (free-form stop)
topic::langchain::agents::structured-chat    # create_structured_chat_agent: for models without native tool calling (older)
topic::langchain::agents::openai-functions   # create_openai_functions_agent: uses OpenAI function-calling; deprecated in favor of tool-calling agent
topic::langchain::agents::self-ask           # Self-Ask with Search: decomposes multi-hop questions; uses search tool for sub-questions
topic::langchain::agents::plan-and-execute   # Plan-and-Execute agent: separate planner and executor; better for long-horizon tasks
```

The AgentExecutor-vs-graph decision is a LangGraph card (`topic::langgraph::concepts::vs-agent-executor`) — it is not
duplicated here.

---

## Memory and Chat History

```
topic::langchain::memory::concept            # memory: persisting and injecting conversation history into the prompt
topic::langchain::memory::in-memory-history  # InMemoryChatMessageHistory: list of messages in Python process; lost on restart
topic::langchain::memory::redis-history      # RedisChatMessageHistory: persist messages in Redis; session_id key; TTL support
topic::langchain::memory::postgres-history   # PostgresChatMessageHistory: store messages in Postgres; SQL-backed
topic::langchain::memory::mongo-history      # MongoDBChatMessageHistory: store in MongoDB; collection per session
topic::langchain::memory::file-history       # FileChatMessageHistory: JSON file per session; simple local persistence
topic::langchain::memory::runnablewithhistory # RunnableWithMessageHistory: wraps any chain; auto-loads/saves history by session_id
topic::langchain::memory::get-session-history # get_session_history(session_id) factory: callable passed to RunnableWithMessageHistory
topic::langchain::memory::buffer-memory      # ConversationBufferMemory (legacy): keeps full history; grows unbounded
topic::langchain::memory::window-memory      # ConversationBufferWindowMemory (legacy): keeps last k turns; simple truncation
topic::langchain::memory::summary-memory     # ConversationSummaryMemory (legacy): LLM summarizes old history; reduces tokens
topic::langchain::memory::trim-messages      # trim_messages(messages, max_tokens): LCEL-native trimming; token-aware history pruning
topic::langchain::memory::filter-messages    # filter_messages(messages, include_types): keep only human/ai messages; strip system
```

---

## Callbacks and Streaming

```
topic::langchain::callbacks::concept         # callbacks: hooks for logging, monitoring, streaming at each chain/tool step
topic::langchain::callbacks::base-handler    # BaseCallbackHandler: on_llm_start, on_llm_end, on_tool_start, on_tool_end, etc.
topic::langchain::callbacks::streaming-handler # StreamingStdOutCallbackHandler: prints tokens as they arrive; simplest streaming
topic::langchain::callbacks::async-handler   # AsyncCallbackHandler: async variants on_llm_new_token, on_chain_end etc.
topic::langchain::callbacks::custom-handler  # custom handler: subclass BaseCallbackHandler; override relevant on_* methods
topic::langchain::callbacks::pass-in         # passing callbacks: invoke(input, config={"callbacks":[handler]}); or at chain construction
topic::langchain::callbacks::tags-metadata   # config={"tags":…, "metadata":…}: propagates to every child run; the hook any tracer consumes
topic::langchain::callbacks::astream-events  # .astream_events(input, version="v2"): granular async event stream; on_llm_stream, on_tool_end
topic::langchain::callbacks::token-usage     # token usage callback: extract usage_metadata from AIMessage; track costs
```

---

## LangServe

```
topic::langchain::langserve::concept         # LangServe: deploy any LCEL chain as a REST API with FastAPI; OpenAPI docs included
topic::langchain::langserve::add-routes      # add_routes(app, chain, path="/chain"): mounts invoke, batch, stream endpoints
topic::langchain::langserve::endpoints       # auto-generated endpoints: POST /invoke, /batch, /stream, GET /input_schema, /output_schema
topic::langchain::langserve::playground      # playground: GET /playground; browser UI for testing chain with streaming output
topic::langchain::langserve::remote-runnable # RemoteRunnable: client-side proxy; call a LangServe API exactly like a local chain
topic::langchain::langserve::auth            # authentication: LangServe is a FastAPI app; add OAuth2/API key middleware as normal
topic::langchain::langserve::per-request-config # per_req_config_modifier: inject user-specific config (e.g., session_id) from HTTP request
topic::langchain::langserve::deployment      # deployment: Docker + uvicorn; cloud-agnostic; behind reverse proxy for TLS
```

---

## LangSmith — Tracing and Observability

LangSmith is framework-agnostic: these leaves apply equally to plain OpenAI or Anthropic SDK code traced with
`@traceable`. Cards favor the mechanism over quota, retention, or pricing numbers.

Core concepts — what LangSmith is for and why it is shaped this way:

```
topic::langchain::langsmith::concepts::what-is            # LangSmith: hosted observability + evaluation platform for LLM apps, from LangChain Inc.
topic::langchain::langsmith::concepts::framework-agnostic # does NOT require LangChain — plain OpenAI/Anthropic SDK code traces just as well via @traceable
topic::langchain::langsmith::concepts::three-pillars      # three pillars: tracing (what happened), evaluation (is it good), prompt management (what did we ask)
topic::langchain::langsmith::concepts::why-tracing        # LLM failures are probabilistic and prompt-dependent; a stack trace tells you nothing about *why* the output was wrong
topic::langchain::langsmith::concepts::run                # run: one traced unit of work — an LLM call, a chain step, a tool invocation, a retriever query
topic::langchain::langsmith::concepts::trace              # trace: the tree of runs produced by one top-level invocation; the unit you actually debug
topic::langchain::langsmith::concepts::project            # tracing project: the bucket traces are written to; the axis for separating dev, staging, and prod
topic::langchain::langsmith::concepts::dataset-experiment # dataset + experiment: the test-suite analog — fixed inputs, a target under test, and scored outputs
topic::langchain::langsmith::concepts::feedback           # feedback: any score or comment attached to a run — from a human, an evaluator, or an end user
topic::langchain::langsmith::concepts::inner-outer-loop   # inner loop: prompt → playground → eval; outer loop: production traces → dataset → regression test
topic::langchain::langsmith::concepts::vs-apm             # vs classic APM: same trace tree, but the payload (prompt and completion text) is the point, not just latency
topic::langchain::langsmith::concepts::alternatives       # alternatives: Langfuse (OSS), Phoenix/Arize, Weights & Biases Weave, W&B/OTel-native stacks
topic::langchain::langsmith::concepts::hosted-first       # hosted-first product (US and EU clouds); self-hosting exists but is an enterprise deployment, not the default
```

Setup and configuration:

```
topic::langchain::langsmith::setup::tracing-flag      # `LANGSMITH_TRACING=true` — the master switch; nothing is sent without it
topic::langchain::langsmith::setup::api-key           # `LANGSMITH_API_KEY` — workspace-scoped key (`lsv2_pt_…`); required for every write
topic::langchain::langsmith::setup::project-var       # `LANGSMITH_PROJECT` — target project name; defaults to `default` when unset
topic::langchain::langsmith::setup::endpoint          # `LANGSMITH_ENDPOINT` — API host; switch to the EU host or a self-hosted URL for data residency
topic::langchain::langsmith::setup::legacy-prefix     # legacy `LANGCHAIN_TRACING_V2` / `LANGCHAIN_API_KEY` / `LANGCHAIN_PROJECT` still work — same knobs, older names
topic::langchain::langsmith::setup::install           # `pip install langsmith` (Python) / `npm i langsmith` (JS); bundled as a dependency of langchain
topic::langchain::langsmith::setup::zero-code         # with LangChain or LangGraph, the env vars alone produce full traces — no code change at all
topic::langchain::langsmith::setup::verify            # verify by invoking once and checking the project view; `client.list_runs(project_name=...)` for a scripted check
topic::langchain::langsmith::setup::disable-per-env   # keep tracing off in unit tests and local loops; enable per environment rather than globally in code
topic::langchain::langsmith::setup::sampling-rate     # `LANGSMITH_TRACING_SAMPLING_RATE=0.1` — trace a fraction of runs to control volume and cost at scale
topic::langchain::langsmith::setup::multi-destination # `LANGSMITH_RUNS_ENDPOINTS` — fan traces out to several LangSmith instances (e.g. cloud + self-hosted)
```

Tracing instrumentation — how non-LangChain code gets into a trace:

```
topic::langchain::langsmith::trace::traceable       # `@traceable` decorator — wrap any function to make it a run; inputs/outputs captured automatically
topic::langchain::langsmith::trace::nesting         # nesting is implicit: a traceable function called inside another becomes its child run; no manual parenting
topic::langchain::langsmith::trace::run-type        # `@traceable(run_type="llm"|"chain"|"tool"|"retriever"|"prompt"|"parser")` — drives UI rendering and token accounting
topic::langchain::langsmith::trace::run-name        # `name=` overrides the function name in the UI; use domain names ("rerank"), not implementation names
topic::langchain::langsmith::trace::wrap-openai     # `wrap_openai(client)` from `langsmith.wrappers` — traces raw OpenAI SDK calls with token counts and cost
topic::langchain::langsmith::trace::wrap-anthropic  # `wrap_anthropic(client)` — same treatment for the Anthropic SDK; wrappers are per-provider
topic::langchain::langsmith::trace::context-manager # `with trace(name=..., run_type=...) as rt:` — trace a block instead of a function; set outputs manually
topic::langchain::langsmith::trace::run-tree        # `RunTree` — construct and post runs by hand; the lowest-level API, used when decorators cannot reach
topic::langchain::langsmith::trace::tracing-context # `tracing_context(enabled=, project_name=, tags=, metadata=)` — override tracing config for a block
topic::langchain::langsmith::trace::langsmith-extra # `langsmith_extra={"run_id":…, "tags":…, "metadata":…}` at call time — per-invocation overrides without changing the decorator
topic::langchain::langsmith::trace::get-current-run # `get_current_run_tree()` — reach the active run to attach metadata, or to capture its id for later feedback
topic::langchain::langsmith::trace::preset-run-id   # generate the run id yourself before invoking, so the app can attach user feedback without a round trip
topic::langchain::langsmith::trace::tags-metadata   # tags (flat labels) vs metadata (key/value) — tags for coarse slicing, metadata for joins with your own ids
topic::langchain::langsmith::trace::metadata-keys   # useful metadata keys: user id, tenant, request id, model name, prompt version, git SHA, feature flag
topic::langchain::langsmith::trace::process-io      # `process_inputs` / `process_outputs` — transform or redact payloads before they leave the process
topic::langchain::langsmith::trace::streaming       # streamed responses are aggregated into the run's output; `reduce_fn` controls how chunks are combined
topic::langchain::langsmith::trace::distributed     # distributed tracing across services: propagate headers from `run_tree.to_headers()`, rebuild with `RunTree.from_headers()`
topic::langchain::langsmith::trace::background      # runs are submitted on a background thread so tracing does not block the request path
topic::langchain::langsmith::trace::flush           # short-lived processes (Lambda, CLI, tests) must flush — `client.flush()` / `wait_for_all_tracers()` — or lose the tail
topic::langchain::langsmith::trace::errors          # exceptions are recorded on the run and the trace is marked errored; the partial tree is still written
topic::langchain::langsmith::trace::selective       # trace what has diagnostic value: model calls, retrieval, tool use — not every helper function in the call stack
```

The run data model:

```
topic::langchain::langsmith::run::identity     # every run has `id`, `trace_id` (root run's id), and `parent_run_id` — the tree is built from these three
topic::langchain::langsmith::run::dotted-order # `dotted_order`: timestamp-prefixed path string encoding position in the tree; makes ordering and subtree queries cheap
topic::langchain::langsmith::run::types        # run types: llm, chain, tool, retriever, prompt, parser, embedding — the type decides how the UI renders the payload
topic::langchain::langsmith::run::io           # `inputs` and `outputs` are free-form JSON; for llm runs they follow a message schema so the UI can render a chat view
topic::langchain::langsmith::run::timing       # `start_time`, `end_time`, and derived latency per run — the waterfall exposes where the time actually went
topic::langchain::langsmith::run::tokens       # token counts propagate from llm runs up to the trace total; wrappers and LangChain integrations populate them automatically
topic::langchain::langsmith::run::cost         # cost is derived from token counts and a model price table; custom or self-hosted models need their pricing configured
topic::langchain::langsmith::run::status       # status: success, error, pending — a stuck `pending` root usually means the process died before flushing
topic::langchain::langsmith::run::error-field  # `error` holds the exception text; errored child runs surface up the tree so a failing trace is visible at the root
topic::langchain::langsmith::run::events       # `events` record intermediate signals (e.g. first-token time) used to compute time-to-first-token
topic::langchain::langsmith::run::session      # runs belong to exactly one project (`session_id` in the API) — a run cannot be moved between projects after the fact
topic::langchain::langsmith::run::immutability # runs are effectively append-only; feedback and annotations are attached alongside rather than editing the payload
```

Projects, workspaces, and access:

```
topic::langchain::langsmith::org::organization   # organization: the billing and identity boundary; contains workspaces and members
topic::langchain::langsmith::org::workspace      # workspace: the isolation unit for projects, datasets, prompts, and API keys — the natural per-team or per-env boundary
topic::langchain::langsmith::org::project-scope  # tracing projects live inside a workspace; separate prod from dev by project, and tenants by workspace
topic::langchain::langsmith::org::project-naming # name projects by service + environment (`checkout-agent-prod`); an unrecognized name silently creates a new project
topic::langchain::langsmith::org::api-key        # workspace API key (`lsv2_pt_…`) — scoped to one workspace; the right credential for a deployed service
topic::langchain::langsmith::org::pat            # personal access token — carries the user's own access across workspaces; for scripts and local work, not for services
topic::langchain::langsmith::org::rbac           # role-based access control: admin/editor/viewer-style roles per workspace, with custom roles on enterprise plans
topic::langchain::langsmith::org::sso            # SSO/SAML and SCIM provisioning on enterprise plans; the usual identity-integration path
topic::langchain::langsmith::org::resource-tags  # resource tags group projects and datasets for organization-wide filtering and billing attribution
topic::langchain::langsmith::org::secrets        # workspace secrets store model-provider keys so the Playground and online evaluators can call models
```

Trace UI and filtering:

```
topic::langchain::langsmith::ui::trace-view           # trace view: run tree on the left, selected run's inputs/outputs/metadata on the right — the primary debugging screen
topic::langchain::langsmith::ui::waterfall            # waterfall/timeline: per-run latency bars that reveal serial calls that should have been parallel
topic::langchain::langsmith::ui::pretty-vs-raw        # rendered chat view vs raw JSON toggle — always check raw when the rendered view looks suspiciously clean
topic::langchain::langsmith::ui::filter-builder       # filter builder: compose conditions on name, run type, status, latency, tokens, tags, metadata, and feedback
topic::langchain::langsmith::ui::query-language       # filter query language: `eq(name, "x")`, `and(...)`, `or(...)`, `has(tags, "beta")`, `gt(latency, 5)` — same syntax in UI and SDK
topic::langchain::langsmith::ui::metadata-filter      # filter on your own metadata keys to answer product questions ("all traces for tenant X that errored")
topic::langchain::langsmith::ui::trace-vs-tree-filter # root-run filters vs `tree_filter` — "traces whose *any* child matched" is a different question from "roots that matched"
topic::langchain::langsmith::ui::saved-views          # saved filters/views: pin the queries you re-run (errors today, slowest traces, thumbs-down) instead of retyping them
topic::langchain::langsmith::ui::full-text            # full-text search over inputs and outputs — the fastest route from a user complaint to the offending trace
topic::langchain::langsmith::ui::compare-runs         # open two runs side by side to diff prompts and completions when one succeeded and one failed
topic::langchain::langsmith::ui::share-trace          # public share links for a single trace — convenient for bug reports, and a data-leak risk worth governing
topic::langchain::langsmith::ui::add-to-dataset       # "add to dataset" from a trace — the single most valuable button: production failures become regression tests
```

Monitoring, dashboards, and alerts:

```
topic::langchain::langsmith::monitor::project-dashboard   # each project has a built-in dashboard: trace volume, error rate, latency percentiles, tokens, cost, feedback
topic::langchain::langsmith::monitor::latency-percentiles # p50/p99 latency per run type — averages hide the tail that users actually complain about
topic::langchain::langsmith::monitor::first-token         # time-to-first-token vs total latency — the metric that matches perceived speed in streaming UIs
topic::langchain::langsmith::monitor::cost-tracking       # cost and token charts sliced by model and project — the input to build-vs-buy and model-downgrade decisions
topic::langchain::langsmith::monitor::feedback-charts     # feedback scores over time: the closest thing to a quality SLI for an LLM feature
topic::langchain::langsmith::monitor::group-by            # group charts by metadata (model, prompt version, tenant) to compare cohorts without exporting data
topic::langchain::langsmith::monitor::custom-dashboards   # custom dashboards assemble the charts and filters a given team watches; one per feature beats one per org
topic::langchain::langsmith::monitor::alerts              # alert rules on error rate, latency, and feedback thresholds, delivered by webhook/PagerDuty-style integrations
topic::langchain::langsmith::monitor::alert-design        # alert on user-visible degradation (error rate, thumbs-down rate), not on individual bad generations
topic::langchain::langsmith::monitor::drift               # comparing this week's traces to last week's is how prompt/model drift and upstream API changes get noticed
```

Threads and conversations:

```
topic::langchain::langsmith::thread::concept      # thread: several traces grouped as one conversation, so multi-turn behavior can be read end to end
topic::langchain::langsmith::thread::metadata-key # grouping is by a metadata key (`session_id` / `thread_id` / `conversation_id`) set on the root run
topic::langchain::langsmith::thread::view         # the thread view replays turns in order — the only sane way to debug "the bot forgot what I said three turns ago"
topic::langchain::langsmith::thread::langgraph    # LangGraph's thread id maps onto LangSmith threads, linking checkpointed state to the traces that produced it
topic::langchain::langsmith::thread::feedback     # attaching feedback at thread level captures conversation-level quality that per-turn scores miss
topic::langchain::langsmith::thread::design       # decide the thread key at the API boundary; retrofitting conversation grouping onto old traces is not possible
```

---

## LangSmith — Feedback, Datasets, and Evaluation

Feedback:

```
topic::langchain::langsmith::feedback::concept         # feedback: a keyed score, value, or comment attached to a run — from humans, evaluators, or end users
topic::langchain::langsmith::feedback::create          # `client.create_feedback(run_id, key="correctness", score=1, comment=...)` — the one call every feedback path uses
topic::langchain::langsmith::feedback::keys            # feedback keys are your metric names; keep them stable, because charts and filters are built on the key
topic::langchain::langsmith::feedback::score-types     # continuous scores, booleans, and categorical values — pick one shape per key and never mix them
topic::langchain::langsmith::feedback::user-feedback   # end-user thumbs up/down wired to the run id captured at request time; the highest-signal feedback you can get
topic::langchain::langsmith::feedback::presigned-token # presigned feedback tokens let a browser or email link submit feedback without holding an API key
topic::langchain::langsmith::feedback::correction      # a `correction` records the *right* answer alongside the score — the raw material for a golden dataset
topic::langchain::langsmith::feedback::update          # feedback can be updated by id (e.g. a human overriding an automated judge on the same key)
topic::langchain::langsmith::feedback::source          # feedback carries its source (api, model, app) so human and machine scores stay distinguishable in aggregates
topic::langchain::langsmith::feedback::loop            # the loop that matters: user feedback → filter → dataset → experiment → prompt fix → verify on the same dataset
```

Annotation queues:

```
topic::langchain::langsmith::annotate::concept         # annotation queue: a review inbox where humans grade selected runs, one at a time, with a defined rubric
topic::langchain::langsmith::annotate::populate        # populate queues manually from the trace view or automatically from an automation rule's filter + sample rate
topic::langchain::langsmith::annotate::rubric          # define the rubric (which feedback keys, which scales) up front — free-form review yields unaggregatable data
topic::langchain::langsmith::annotate::workflow        # reviewers see input/output plus context, score, comment, and can edit the output into a corrected version
topic::langchain::langsmith::annotate::to-dataset      # send reviewed runs (with corrections) straight to a dataset — the human-in-the-loop path to ground truth
topic::langchain::langsmith::annotate::agreement       # multiple reviewers per item surface disagreement; low inter-annotator agreement means the rubric is broken, not the model
topic::langchain::langsmith::annotate::judge-alignment # human annotations are the reference set used to check whether an LLM judge agrees with people at all
```

Datasets and examples:

```
topic::langchain::langsmith::dataset::concept            # dataset: a named collection of examples — the fixed inputs an experiment runs against
topic::langchain::langsmith::dataset::example            # example: `inputs`, optional `outputs` (the reference/expected answer), and metadata
topic::langchain::langsmith::dataset::reference-optional # reference outputs are optional — reference-free judges (hallucination, toxicity) score outputs on their own
topic::langchain::langsmith::dataset::from-traces        # build datasets from production traces; real failures beat invented test cases every time
topic::langchain::langsmith::dataset::from-csv           # upload CSV/JSONL, or create examples in code with `client.create_examples(...)` — same object either way
topic::langchain::langsmith::dataset::types              # dataset types (kv, chat, llm) describe the input/output shape and drive Playground and evaluator defaults
topic::langchain::langsmith::dataset::splits             # splits partition one dataset (smoke, regression, hard cases) so you can run a fast subset in CI
topic::langchain::langsmith::dataset::versions           # datasets are versioned: every edit creates a version, and experiments record which version they ran against
topic::langchain::langsmith::dataset::version-tags       # tag a version (`prod`, `v1`) and pin experiments to it, so a dataset edit cannot silently invalidate a comparison
topic::langchain::langsmith::dataset::as-of              # `as_of=` reads a dataset at an earlier version — how you reproduce last month's experiment exactly
topic::langchain::langsmith::dataset::size               # start with 20–50 well-chosen examples; coverage of failure modes beats raw count, and every example costs money per run
topic::langchain::langsmith::dataset::curation           # curate deliberately: representative happy paths, known edge cases, past regressions, and adversarial inputs
topic::langchain::langsmith::dataset::few-shot           # datasets can index examples for few-shot retrieval, feeding the same curated data back into prompts
topic::langchain::langsmith::dataset::synthetic          # synthetic examples fill coverage gaps quickly but drift toward what the generator model finds plausible — verify by hand
```

Evaluation and experiments:

```
topic::langchain::langsmith::eval::experiment         # experiment: one run of a target function over a dataset, producing scored results you can compare later
topic::langchain::langsmith::eval::evaluate           # `evaluate(target, data=..., evaluators=[...])` — the entry point; `aevaluate` for async targets
topic::langchain::langsmith::eval::target             # the target is any callable taking an example's `inputs` and returning outputs — a chain, an agent, or a bare API call
topic::langchain::langsmith::eval::prefix-metadata    # `experiment_prefix` and `metadata` (git SHA, model, prompt version) — how experiments stay identifiable months later
topic::langchain::langsmith::eval::concurrency        # `max_concurrency` bounds parallel target calls; the practical limit is usually the provider's rate limit
topic::langchain::langsmith::eval::repetitions        # `num_repetitions` runs each example several times — the only way to see variance in a non-deterministic system
topic::langchain::langsmith::eval::comparison-view    # the comparison view diffs two or more experiments example by example, highlighting regressions and wins
topic::langchain::langsmith::eval::regression-detect  # per-example diffs matter more than the mean: an average can improve while your most important case breaks
topic::langchain::langsmith::eval::existing-runs      # evaluators can be applied to an existing experiment after the fact, without re-running the (expensive) target
topic::langchain::langsmith::eval::ci-integration     # run a small dataset in CI on every prompt change; gate the merge on score thresholds, not on eyeballing outputs
topic::langchain::langsmith::eval::pytest-integration # `@pytest.mark.langsmith` / the JS Vitest integration report assertions as LangSmith experiments
topic::langchain::langsmith::eval::baseline           # always keep a baseline experiment: "better" is meaningless without the run you are comparing against
topic::langchain::langsmith::eval::cost-awareness     # every experiment costs tokens × examples × repetitions × evaluators — size datasets with that multiplication in mind
topic::langchain::langsmith::eval::offline-vs-online  # offline eval on curated datasets before shipping; online eval on live traces after — different questions, different tools
```

Evaluators:

```
topic::langchain::langsmith::evaluator::signature        # modern signature: `(inputs, outputs, reference_outputs) -> dict` returning `{"key":…, "score":…}`; legacy form was `(run, example)`
topic::langchain::langsmith::evaluator::code             # code evaluators: deterministic checks — exact match, JSON validity, schema conformance, regex, latency budget
topic::langchain::langsmith::evaluator::prefer-code      # prefer a deterministic check whenever one exists; an LLM judge for "is this valid JSON" is waste and noise
topic::langchain::langsmith::evaluator::llm-judge        # LLM-as-judge: a model scores the output against a rubric — necessary for open-ended quality, unreliable if unvalidated
topic::langchain::langsmith::evaluator::openevals        # `openevals`: the prebuilt evaluator package (correctness, hallucination, conciseness, RAG relevance, agent trajectory)
topic::langchain::langsmith::evaluator::rubric-design    # judge prompts need an explicit rubric, a bounded scale, and a reasoning field — "rate 1–10" produces noise
topic::langchain::langsmith::evaluator::judge-validation # validate a judge against human annotations before trusting it; an unvalidated judge is an opinion with a number on it
topic::langchain::langsmith::evaluator::summary          # summary evaluators score the *experiment*, not each example — precision/recall/F1 and pass rates live here
topic::langchain::langsmith::evaluator::pairwise         # `evaluate_comparative` — a judge picks the better of two experiments' outputs; easier and more reliable than absolute scoring
topic::langchain::langsmith::evaluator::rag-metrics      # RAG-specific metrics: retrieval relevance, faithfulness/groundedness, answer correctness — score retrieval and generation separately
topic::langchain::langsmith::evaluator::trajectory       # agent trajectory evaluators score the *path* (tools chosen, order, loops), not only the final answer
topic::langchain::langsmith::evaluator::multiple         # attach several evaluators per experiment; one score per dimension beats one blended number nobody can act on
topic::langchain::langsmith::evaluator::feedback-key     # an evaluator's return key becomes a feedback key — keep names stable or historical charts break
topic::langchain::langsmith::evaluator::cheap-model      # judges can use a cheaper model than the system under test, but re-validate agreement when you downgrade
```

Online evaluation and automations:

```
topic::langchain::langsmith::online::concept              # online evaluation: run evaluators against live production traces instead of a curated dataset
topic::langchain::langsmith::online::rules                # automation rule = filter + sampling rate + action; the automation engine behind everything in this section
topic::langchain::langsmith::online::actions              # rule actions: run an online evaluator, add to a dataset, push to an annotation queue, or call a webhook
topic::langchain::langsmith::online::sampling             # sample a percentage rather than evaluating everything — online judging costs a model call per trace
topic::langchain::langsmith::online::filters              # scope rules with the same filter language as the UI (errors only, one tenant, one prompt version)
topic::langchain::langsmith::online::no-reference         # production has no reference outputs, so online evaluators must be reference-free by construction
topic::langchain::langsmith::online::auto-dataset         # a rule that funnels thumbs-down traces into a dataset grows your regression suite without anyone remembering to
topic::langchain::langsmith::online::webhook              # webhook actions push matching traces to your own systems — incident tooling, Slack, or a data pipeline
topic::langchain::langsmith::online::guardrail-vs-monitor # online eval observes after the fact; it is monitoring, not a guardrail — blocking bad output needs an inline check
```

---

## LangSmith — Prompts, SDK, and Operations

Prompt management and the Hub:

```
topic::langchain::langsmith::prompt::concept       # prompts as first-class versioned objects, stored outside the codebase so they can change without a deploy
topic::langchain::langsmith::prompt::push-pull     # `client.push_prompt("name", object=…)` and `client.pull_prompt("name:commit")` — the write and read halves
topic::langchain::langsmith::prompt::commits       # every push creates an immutable commit with a hash; pulling by hash is what makes a prompt version reproducible
topic::langchain::langsmith::prompt::tags          # commit tags (`prod`, `staging`) move between commits — pull by tag to promote a prompt without a code change
topic::langchain::langsmith::prompt::pin-in-prod   # pin production to a commit hash or a controlled tag; pulling `latest` means anyone can deploy to prod by clicking save
topic::langchain::langsmith::prompt::include-model # `include_model=True` returns the prompt bound to its saved model and parameters, not just the text
topic::langchain::langsmith::prompt::hub           # the public Prompt Hub hosts shared prompts as `owner/prompt`; private prompts live in your workspace
topic::langchain::langsmith::prompt::canvas        # prompt canvas / editor: iterate on a prompt in the UI with diffing against previous commits
topic::langchain::langsmith::prompt::metadata-link # record the prompt commit in run metadata, so any trace can be traced back to the exact prompt that produced it
topic::langchain::langsmith::prompt::tradeoff      # the tradeoff: prompt-as-config enables fast iteration but moves behavior outside code review — compensate with evals on merge
```

Playground:

```
topic::langchain::langsmith::playground::concept        # playground: run a prompt against a model interactively, with variables, tools, and full parameter control
topic::langchain::langsmith::playground::from-trace     # open any traced LLM run in the playground — the fastest debug loop: reproduce, tweak, re-run, compare
topic::langchain::langsmith::playground::compare-models # side-by-side comparison across models/providers with the same prompt; the honest way to pick a model
topic::langchain::langsmith::playground::over-dataset   # run a playground prompt over an entire dataset to produce a real experiment without writing code
topic::langchain::langsmith::playground::secrets        # provider keys come from workspace secrets; nothing runs until the workspace can authenticate to the model
topic::langchain::langsmith::playground::custom-model   # custom/self-hosted models via an OpenAI-compatible endpoint — covers local Ollama/vLLM deployments
topic::langchain::langsmith::playground::tools          # define tool schemas in the playground to test tool-calling behavior before wiring it into the app
topic::langchain::langsmith::playground::save-back      # save a tuned prompt back as a new commit — the loop from debugging to a versioned artifact stays inside the tool
```

SDK and API:

```
topic::langchain::langsmith::sdk::client       # `Client()` — the SDK entry point; reads env vars by default, accepts explicit api_key/api_url for multi-tenant scripts
topic::langchain::langsmith::sdk::list-runs    # `client.list_runs(project_name=…, filter=…, is_root=True)` — the programmatic version of the UI's filter view
topic::langchain::langsmith::sdk::read-run     # `client.read_run(run_id, load_child_runs=True)` — pull one trace for offline analysis or a regression fixture
topic::langchain::langsmith::sdk::pagination   # list endpoints return generators/pages; large exports need pagination and `limit`, not one giant request
topic::langchain::langsmith::sdk::datasets-api # dataset CRUD from code: create, list, upload examples, read at a version — how datasets get built in a pipeline
topic::langchain::langsmith::sdk::feedback-api # feedback CRUD from code — the integration point for your own review UI or a batch scoring job
topic::langchain::langsmith::sdk::rest-api     # a documented REST API sits under both SDKs; use it from languages without an official client
topic::langchain::langsmith::sdk::js-sdk       # the JS/TS SDK mirrors Python: `traceable()`, `wrapOpenAI()`, `Client`, `evaluate()` — same concepts, idiomatic API
topic::langchain::langsmith::sdk::bulk-export  # bulk export ships runs to S3-compatible storage (Parquet) for warehouse-side analysis beyond the UI's reach
topic::langchain::langsmith::sdk::rate-limits  # the ingest API is rate-limited per workspace; the SDK batches and retries, but bursty jobs still need concurrency limits
```

OpenTelemetry and integrations:

```
topic::langchain::langsmith::integration::langchain          # LangChain integration is automatic via callbacks — every Runnable, tool, and retriever becomes a run
topic::langchain::langsmith::integration::langgraph          # LangGraph traces nodes, edges, and tool calls; graph structure is legible in the trace tree
topic::langchain::langsmith::integration::langgraph-platform # LangGraph Platform deployments trace to LangSmith by default, linking deploys, threads, and runs
topic::langchain::langsmith::integration::otel-ingest        # LangSmith accepts OTLP spans at an OTel endpoint — instrument with vendor-neutral SDKs and still land in LangSmith
topic::langchain::langsmith::integration::otel-export        # LangSmith traces can also be emitted to your own OTel collector, so LLM spans join existing APM dashboards
topic::langchain::langsmith::integration::otel-semconv       # GenAI semantic conventions map OTel attributes to LangSmith's run fields; mismatched attribute names render as opaque spans
topic::langchain::langsmith::integration::vercel-ai          # the Vercel AI SDK exports traces to LangSmith via an OTel exporter — the standard path for Next.js apps
topic::langchain::langsmith::integration::openai-agents      # provider agent frameworks (OpenAI Agents SDK, Instructor, LiteLLM) integrate through wrappers or OTel
topic::langchain::langsmith::integration::ci                 # CI integration: run evaluations as tests and publish experiment links on the pull request
topic::langchain::langsmith::integration::choose-path        # pick one instrumentation path per service (native SDK *or* OTel) — mixing them produces split, half-populated traces
```

Deployment and data governance:

```
topic::langchain::langsmith::deploy::cloud              # SaaS at smith.langchain.com — the default; nothing to operate, data lives in LangChain's cloud
topic::langchain::langsmith::deploy::eu-region          # EU region with a separate endpoint and separate accounts; data does not move between regions
topic::langchain::langsmith::deploy::self-hosted        # self-hosted (Kubernetes/Helm or Docker) on an enterprise license — for regulated and air-gapped environments
topic::langchain::langsmith::deploy::hybrid             # hybrid: control plane in the cloud, trace data in your own infrastructure — a middle option on enterprise plans
topic::langchain::langsmith::deploy::dependencies       # self-hosted needs Postgres, Redis, ClickHouse, and blob storage; running it is real operational work
topic::langchain::langsmith::deploy::retention          # retention tiers: a short base window versus long extended retention, priced differently — check current numbers before designing
topic::langchain::langsmith::deploy::retention-strategy # keep everything briefly, keep curated datasets and feedback forever — datasets are the durable asset, raw traces are not
topic::langchain::langsmith::deploy::hide-io            # `hide_inputs` / `hide_outputs` on the Client, or the matching env vars — redact payloads before they leave the process
topic::langchain::langsmith::deploy::anonymizer         # a custom anonymizer/redactor lets you strip PII field by field instead of dropping the whole payload
topic::langchain::langsmith::deploy::pii-risk           # traces contain raw user text by construction — treat a tracing project as a data store subject to your PII policy
topic::langchain::langsmith::deploy::compliance         # SOC 2 and enterprise compliance posture; self-hosting is the answer when data cannot leave your boundary at all
topic::langchain::langsmith::deploy::pricing-model      # priced on traces ingested (with a retention multiplier) plus seats — sampling and retention are the two cost levers
```

Pitfalls and anti-patterns — the mistakes that make traces vanish or evaluations lie:

```
topic::langchain::langsmith::pitfall::no-traces             # nothing appears: tracing flag unset, wrong/missing API key, or the endpoint pointed at the wrong region — check in that order
topic::langchain::langsmith::pitfall::wrong-project         # a typo in the project name creates a *new* project instead of erroring; traces are fine, you are just looking in the wrong place
topic::langchain::langsmith::pitfall::serverless-loss       # background submission plus a process that exits immediately (Lambda, cron, tests) drops the last traces — flush explicitly
topic::langchain::langsmith::pitfall::pending-runs          # runs stuck in `pending` mean the end event never arrived: a crash, a killed container, or an unflushed buffer
topic::langchain::langsmith::pitfall::pii-leak              # PII lands in traces by default; retrofitting redaction does not clean what was already ingested
topic::langchain::langsmith::pitfall::share-link-leak       # public share links bypass workspace access control — a convenient debugging habit that leaks customer data
topic::langchain::langsmith::pitfall::trace-everything      # tracing every function turns the tree into noise and inflates cost; instrument boundaries, not internals
topic::langchain::langsmith::pitfall::cost-surprise         # unsampled high-volume production tracing plus extended retention is the classic bill shock — decide sampling before launch
topic::langchain::langsmith::pitfall::judge-unvalidated     # shipping an LLM judge without checking it against human labels: you get confident numbers that correlate with nothing
topic::langchain::langsmith::pitfall::judge-self-preference # a judge from the same model family tends to prefer its own style; cross-check with a different model or humans
topic::langchain::langsmith::pitfall::tiny-dataset          # a 5-example dataset makes every change look significant; a bad small dataset is worse than no dataset
topic::langchain::langsmith::pitfall::dataset-drift         # editing a dataset mid-comparison invalidates it — pin a version tag when comparing experiments over time
topic::langchain::langsmith::pitfall::mean-score-blindness  # optimizing the average score while a critical example regresses; always read the per-example diff
topic::langchain::langsmith::pitfall::no-repetitions        # single-run experiments on a temperature>0 system measure luck; use repetitions before declaring a winner
topic::langchain::langsmith::pitfall::eval-in-prod-only     # relying solely on online evaluation means users find your regressions first — keep an offline gate before deploy
topic::langchain::langsmith::pitfall::prompt-latest         # pulling prompts by `latest` in production: an edit in the UI becomes an unreviewed production deploy
topic::langchain::langsmith::pitfall::env-prefix-mix        # mixing `LANGCHAIN_*` and `LANGSMITH_*` variables across a codebase — one set wins and the other silently does nothing
topic::langchain::langsmith::pitfall::feedback-key-churn    # renaming feedback keys breaks every historical chart and saved filter that referenced them
topic::langchain::langsmith::pitfall::vendor-coupling       # tracing coupled tightly to LangSmith APIs is hard to migrate; OTel instrumentation keeps the exit door open
```

---

## Bloom's Guidance

### Bloom's — the most common gap for LangChain and LangSmith

Decks for this stack cluster at `bloom::remember` (what does `RunnablePassthrough` do, which env var enables tracing)
and `bloom::understand` (why LCEL replaced `LLMChain`), because both surfaces are API-shaped and easy to quiz. The
practitioner gap is at `bloom::apply` — build a conversational RAG chain with streaming and session history, instrument
a non-LangChain service so its trace is readable, turn a production complaint into a dataset example, wire an
evaluation gate into CI — and at `bloom::analyze`: a chain returns irrelevant context (chunking, retrieval, or the
prompt?), a waterfall shows a serial retrieval call eating the latency budget, traces stop arriving from a Lambda;
`langsmith::trace::*`, `langsmith::run::*`, and `langsmith::pitfall::*` all have mechanical explanations a
recall-level deck cannot reach. The most
commonly shallow areas are the LCEL Runnable Protocol (engineers know the `|` syntax but cannot reason about batch,
async, fallback, and retry semantics) and evaluation validity (an LLM judge nobody checked against human labels
produces confident numbers that mean nothing). `bloom::evaluate` lives wherever the decision is a trade-off: choosing a
splitter, retriever, and re-ranking strategy (recall vs latency vs token cost), choosing judges, sampling rate,
retention, and deployment topology, whether prompts belong in the Hub or the repo, and whether to couple to LangSmith's
SDK or stay OTel-portable.

| Level               | Example card type                                                                                                                        |
|---------------------|------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What are the five methods all Runnables expose (invoke, stream, batch, ainvoke, astream)?                                                |
| `bloom::understand` | Why does a dataset version tag matter when comparing two LangSmith experiments run a month apart?                                        |
| `bloom::apply`      | Build a conversational RAG chain that rephrases the question using chat history before retrieval and streams the answer token by token   |
| `bloom::analyze`    | Traces from a Lambda handler arrive in LangSmith for some invocations and not others. Diagnose the mechanism and fix it                  |
| `bloom::evaluate`   | A corpus of technical docs is retrieving poorly. Choose between MMR, an ensemble with BM25, and a parent-document retriever — justify it |
