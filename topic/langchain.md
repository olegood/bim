# LangChain and LangSmith Tag Taxonomy

Tag taxonomy for the LangChain ecosystem and LangSmith, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::langchain` — all LangChain and LangSmith knowledge lives under this single root. Search with
`tag:topic::langchain*` to find every card in the ecosystem, and `tag:topic::langchain::langsmith*` for LangSmith alone.

**Scope:** Covers the LangChain framework itself (Python): the 1.x agent framework — `create_agent`, middleware,
structured output, human-in-the-loop middleware, guardrails, runtime and context engineering, MCP — and the components
under it: models and messages with standard content blocks, tools, prompt templates, output parsers, loaders and
splitters, embeddings, vector stores and retrievers, RAG, short- and long-term memory, streaming and callbacks, testing,
and the Runnable/LCEL layer of `langchain-core`. Deprecated and legacy APIs (`langchain-classic`, `AgentExecutor`,
legacy chains, retrievers, parsers, and memory classes, LangServe) are out of scope. It also covers LangSmith end to end
under `langchain::langsmith`: the agent platform's concepts, agents and environments, tracing and the run data model,
organizations and access, the trace UI, monitoring and alerts, threads, Insights, feedback and annotation queues,
datasets, experiments and evaluators, online evaluation, the Prompt and Context Hub, the Playground, the SDK and CLI,
OpenTelemetry and integrations, Engine, Fleet, Sandboxes, the LLM and Tool Gateways, hosting and governance, and its
pitfalls. LangSmith is framework-agnostic and applies to plain provider-SDK code too, but it lives here. Anything you
compose is a LangChain card, anything you observe, score, or version is a LangSmith card; the LangGraph runtime,
multi-agent architectures, and LangSmith Agent Server deployment belong to LangGraph, and the Deep Agents harness and
Managed Agents to their own file. Search the whole stack with `tag:topic::langchain* or tag:topic::langgraph* or
tag:topic::deepagents*`.

**Version:** `langchain` 1.6.0 and `langchain-core` 1.9.4 (2026-12-10; Python 3.11+ since 1.5), `langsmith` SDK and LangSmith Cloud as of 2026-12-14. Sources: docs.langchain.com (oss/python/langchain, the
releases pages, and the LangSmith docs and changelog), reference.langchain.com, and the LangChain
Academy courses behind the LangChain Certified Agent Engineer exam, checked 2026-12-14. Renamed products keep their
old names in comments for search: Polly is LangSmith Chat, Agent Builder is Fleet. Prefer cards on the *mechanism* over cards on pricing, retention, or quota numbers.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. LCEL Runnables and retrieval each
justify a third level throughout. `langchain::langsmith::*` is the exception: it is a whole product nested under this
root, so its leaves sit at four levels (`langchain::langsmith::<area>::<leaf>`) and go no deeper.

**Related files:**

- `langgraph.md` — `topic::langgraph::*` owns the runtime (`StateGraph`, state and reducers, persistence, durable
  execution, `interrupt()`, streaming internals), multi-agent architectures, and LangSmith Agent Server deployment
  (formerly LangGraph Platform: `langgraph.json`, CLI, assistants, threads, runs, auth, hosting options, Studio); this
  file keeps the components and the `create_agent` framework a graph runs, and how graph runs, threads, and deployments
  appear in LangSmith (`langsmith::thread::*`, `langsmith::integration::langgraph*`)
- `deepagents.md` — `topic::deepagents::*` owns the Deep Agents harness (`create_deep_agent`, backends, subagents,
  skills, memory files, Deep Agents Code) and LangSmith Managed Agents (`deepagents::managed::*`); this file keeps the
  `create_agent` framework and middleware it is built from, and the Context Hub, Sandboxes, Fleet, and the gateways as
  LangSmith products
- `observability.md` — `topic::obs::otel::*` owns OpenTelemetry itself (spec, SDKs, OTLP, the Collector, export to
  backends); this file keeps LangSmith's OTLP ingest and export and its GenAI semantic-convention mapping
  (`langsmith::integration::otel-*`)
- `ai.md` — `topic::ai::eval-ai::*` owns vendor-neutral evaluation theory (LLM-as-judge, faithfulness, regression
  evals), `topic::ai::context-engineering` the neutral practice, and `topic::ai::sysdesign::*` LLM system design
  (observability, prompt versioning, feedback loops); this file owns the LangChain library and LangSmith's tooling in
  depth
- `mcp.md` — `topic::mcp::*` owns the Model Context Protocol itself (transports, primitives, auth flow); this file keeps
  LangChain's MCP adapter (`langchain.mcp`, `MCPAdapter`) and LangSmith's Remote MCP server
- `ai-security.md` — `topic::aisec::*` owns attacks and vendor-neutral controls (prompt injection, guardrail design,
  red teaming); this file keeps LangChain's guardrail middleware and LangSmith's security monitoring and Engine red
  teaming
- `ollama.md` — `topic::ollama::*` owns the Ollama server, its models, and its API; this file keeps `ChatOllama`
  and the `langchain-ollama` package (`models::ollama`)
- `langfuse.md` — `topic::langfuse::*` owns Langfuse, including its `CallbackHandler` for LangChain and LangGraph and the
  Langfuse-or-LangSmith choice; this file keeps LangSmith (`langsmith::*`, with the overview of its rivals in
  `langsmith::concepts::alternatives`) and LangChain's callback system (`callbacks::*`)

---

## Table of Contents

- [Core Concepts and Architecture](#core-concepts-and-architecture)
- [LangChain Expression Language (LCEL)](#langchain-expression-language-lcel)
- [Models — LLMs and Chat Models](#models--llms-and-chat-models)
- [Messages and Content Blocks](#messages-and-content-blocks)
- [Embeddings](#embeddings)
- [Prompt Templates](#prompt-templates)
- [Output Parsers](#output-parsers)
- [Document Loaders and Text Splitters](#document-loaders-and-text-splitters)
- [Vector Stores and Retrievers](#vector-stores-and-retrievers)
- [RAG Patterns](#rag-patterns)
- [Tools](#tools)
- [Building Agents](#building-agents)
- [Structured Output](#structured-output)
- [Middleware](#middleware)
- [Human-in-the-Loop Middleware](#human-in-the-loop-middleware)
- [Guardrails](#guardrails)
- [Runtime and Context Engineering](#runtime-and-context-engineering)
- [MCP](#mcp)
- [Memory and Chat History](#memory-and-chat-history)
- [Callbacks and Streaming](#callbacks-and-streaming)
- [Testing Agents](#testing-agents)
- [LangSmith — Platform, Agents, and Tracing](#langsmith--platform-agents-and-tracing)
- [LangSmith — Monitoring, Threads, and Insights](#langsmith--monitoring-threads-and-insights)
- [LangSmith — Feedback, Datasets, and Evaluation](#langsmith--feedback-datasets-and-evaluation)
- [LangSmith — Prompts, Context Hub, SDK, and Integrations](#langsmith--prompts-context-hub-sdk-and-integrations)
- [LangSmith — Engine, Fleet, and Sandboxes](#langsmith--engine-fleet-and-sandboxes)
- [LangSmith — Hosting, Governance, and Pitfalls](#langsmith--hosting-governance-and-pitfalls)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts and Architecture

```
topic::langchain::concepts::what-is           # LangChain 1.x: an agent framework (create_agent + middleware) over provider-neutral models, tools, and messages; Python and TypeScript
topic::langchain::concepts::v1                # LangChain 1.0 (Oct 2025): agent-first, slimmed langchain namespace, LTS with no breaking changes until 2.0; 0.3 in maintenance until Dec 2026
topic::langchain::concepts::packages          # package split: langchain (agents, messages, tools, chat_models, middleware), langchain-core, partner packages (langchain-openai…)
topic::langchain::concepts::runnable          # Runnable: base abstraction; any component with invoke/stream/batch/ainvoke
topic::langchain::concepts::runnable-protocol # Runnable Protocol: consistent interface across all LangChain components
topic::langchain::concepts::lcel              # LCEL (LangChain Expression Language): pipe operator | to compose Runnables into chains
topic::langchain::concepts::chain             # chain: composed sequence of Runnables built with LCEL
topic::langchain::concepts::schema            # messages: SystemMessage, HumanMessage, AIMessage, ToolMessage; imported from langchain.messages
topic::langchain::concepts::context-window    # context management: passing only relevant history or docs; avoid token overflow
topic::langchain::concepts::vs-llamaindex     # LangChain vs LlamaIndex: LangChain broader; LlamaIndex RAG-first with query engine focus
topic::langchain::concepts::vs-haystack       # LangChain vs Haystack: architecture differences; pipeline model vs composable Runnables
topic::langchain::concepts::agent-lifecycle   # Agent Development Lifecycle: build (create_agent, Deep Agents), test (evals), deploy (Agent Server), monitor (LangSmith)
```

---

## LangChain Expression Language (LCEL)

The Runnable layer still ships in `langchain-core` and underlies every component, but the 1.x docs no longer teach LCEL
as the way to build applications.

```
topic::langchain::lcel::pipe-operator             # | operator: chains Runnables; output of left becomes input of right
topic::langchain::lcel::invoke                    # invoke(input): synchronous single-call execution; returns final output
topic::langchain::lcel::stream                    # stream(input): yields chunks as they arrive; supports streaming responses
topic::langchain::lcel::batch                     # batch([inputs]): parallel execution of multiple inputs; max_concurrency option; batch_as_completed
topic::langchain::lcel::ainvoke                   # ainvoke: async version of invoke; required for FastAPI/async frameworks
topic::langchain::lcel::astream                   # astream: async streaming; async for chunk in chain.astream(input)
topic::langchain::lcel::abatch                    # abatch: async batch; runs inputs concurrently with asyncio
topic::langchain::lcel::runnable-passthrough      # RunnablePassthrough: passes input through unchanged; useful in parallel branches
topic::langchain::lcel::runnable-parallel         # RunnableParallel: runs multiple Runnables in parallel on same input; dict syntax
topic::langchain::lcel::runnable-lambda           # RunnableLambda: wraps a plain Python function as a Runnable
topic::langchain::lcel::runnable-map              # RunnableMap: alias for RunnableParallel; dict of named branches
topic::langchain::lcel::with-config               # .with_config(): attach runtime config (callbacks, tags, run_name, metadata)
topic::langchain::lcel::runnable-config           # RunnableConfig keys: run_name, tags, metadata, callbacks, max_concurrency, recursion_limit, configurable
topic::langchain::lcel::with-fallbacks            # .with_fallbacks([backup]): automatic fallback chain on exception
topic::langchain::lcel::with-retry                # .with_retry(stop_after_attempt=3): retry on transient errors
topic::langchain::lcel::bind                      # .bind(**kwargs): partially bind parameters to a Runnable at definition time
topic::langchain::lcel::configurable-fields       # .configurable_fields(): make certain parameters configurable at runtime via config
topic::langchain::lcel::configurable-alternatives # .configurable_alternatives(): swap entire Runnable at runtime (e.g., model selection)
topic::langchain::lcel::input-output-schema       # .input_schema, .output_schema: Pydantic models describing expected types
topic::langchain::lcel::get-graph                 # .get_graph(): returns a Graph object; visualize chain topology
```

---

## Models — LLMs and Chat Models

```
topic::langchain::models::chat-model        # BaseChatModel: messages-in, AIMessage-out; recommended interface
topic::langchain::models::init-chat-model   # init_chat_model("provider:model", model_provider=, configurable_fields=): one factory for every provider; extras like langchain[openai]
topic::langchain::models::invoke-vs-predict # invoke/stream/batch vs predict: predict was removed in 1.0; always use invoke/stream
topic::langchain::models::parameters        # standard params: model, temperature, max_tokens, timeout, max_retries, api_key, base_url
topic::langchain::models::openai            # ChatOpenAI: model, temperature, max_tokens, api_key, base_url; Responses API support
topic::langchain::models::anthropic         # ChatAnthropic: model, temperature, max_tokens; uses Anthropic Messages API
topic::langchain::models::google            # ChatGoogleGenerativeAI: Gemini integration
topic::langchain::models::bedrock           # ChatBedrock / ChatBedrockConverse: AWS Bedrock; model_id, region_name, credentials
topic::langchain::models::ollama            # ChatOllama: local LLM via Ollama; model name, base_url
topic::langchain::models::huggingface       # HuggingFaceEndpoint / HuggingFacePipeline: open-source model inference
topic::langchain::models::routers           # model routers and proxies: ChatOpenRouter, ChatLiteLLM, or base_url to an OpenAI-compatible endpoint
topic::langchain::models::fake              # GenericFakeChatModel / FakeListChatModel (langchain_core.language_models): deterministic responses for unit tests
topic::langchain::models::structured-output # .with_structured_output(schema, method="json_schema"|"function_calling"|"json_mode", include_raw=): JSON matching a schema
topic::langchain::models::bind-tools        # .bind_tools(tools, tool_choice=, parallel_tool_calls=): attaches tool schemas; enables tool-calling responses
topic::langchain::models::server-side-tools # server-side (built-in) provider tools: web search, code execution run by the provider; results as server_tool_* blocks
topic::langchain::models::profiles          # model .profile (from models.dev): context window, tool calling, structured output support — drives defaults like summarization triggers
topic::langchain::models::reasoning         # reasoning models: reasoning_effort standard param; reasoning content blocks in the response
topic::langchain::models::multimodal        # multimodal input: image, audio, video, and file content blocks (URL, base64, or provider file id)
topic::langchain::models::prompt-caching    # prompt caching: provider cache_control / prompt_cache_key; AnthropicPromptCachingMiddleware for agents
topic::langchain::models::rate-limiting     # rate_limiter=InMemoryRateLimiter(requests_per_second=…) (langchain.rate_limiters): client-side throttling
topic::langchain::models::exceptions        # standard exceptions (langchain_core.exceptions) with is_retryable: ModelRateLimitError, ModelTimeoutError, ContextOverflowError, …
topic::langchain::models::refusals          # model refusals: a refusal content block; ModelRefusalError / ModelRefusalMiddleware to act on it
topic::langchain::models::configurable      # configurable models: init_chat_model(configurable_fields=…) chooses provider and model per call via config
topic::langchain::models::caching           # InMemoryCache, SQLiteCache, RedisCache: avoid duplicate LLM calls (the latter two from community packages)
topic::langchain::models::token-counting    # get_num_tokens(text): count tokens before sending; usage_metadata for actual usage
topic::langchain::models::init-embeddings   # init_embeddings("provider:model") (langchain.embeddings): the embedding counterpart of init_chat_model
```

---

## Messages and Content Blocks

```
topic::langchain::messages::concept           # messages are the unit of model I/O: role, content, and metadata; plain dicts in OpenAI format also accepted
topic::langchain::messages::content-blocks    # .content_blocks: provider-neutral blocks — text, reasoning, image, audio, video, file, tool_call, server_tool_call, refusal, non_standard
topic::langchain::messages::output-version    # output_version="v1" / LC_OUTPUT_VERSION=v1: store standard content blocks in .content instead of provider format
topic::langchain::messages::text              # .text property (no longer a method): concatenated text of a message's content
topic::langchain::messages::tool-calls        # AIMessage.tool_calls: name, args, id; ToolMessage answers with the matching tool_call_id
topic::langchain::messages::chunks            # AIMessageChunk: streamed pieces that add (+) into a full message; tool_call_chunks; chunk_position
topic::langchain::messages::usage-metadata    # usage_metadata: input, output, total tokens with cache and reasoning details
topic::langchain::messages::response-metadata # response_metadata: provider fields such as finish_reason and normalized_finish_reason, model name
topic::langchain::messages::artifact          # ToolMessage.artifact: data kept for code (raw documents, objects) but not sent to the model
topic::langchain::messages::serialization     # dumpd / load: serialize messages; never load untrusted data
```

---

## Embeddings

```
topic::langchain::embeddings::concept         # Embeddings: dense vector representations of text; semantic similarity
topic::langchain::embeddings::openai          # OpenAIEmbeddings: text-embedding-3-small/large; dimensions param
topic::langchain::embeddings::bedrock         # BedrockEmbeddings: Titan Embeddings V2 via AWS Bedrock
topic::langchain::embeddings::huggingface     # HuggingFaceEmbeddings: sentence-transformers models; runs locally
topic::langchain::embeddings::google          # GoogleGenerativeAIEmbeddings: Gemini embedding models
topic::langchain::embeddings::embed-query     # embed_query(text): single query embedding; returns List[float]
topic::langchain::embeddings::embed-documents # embed_documents(texts): batch embedding; more efficient than embed_query loop
topic::langchain::embeddings::dimensions      # embedding dimensions: 1536 (text-embedding-3-small), 3072 (text-embedding-3-large), 384 (MiniLM)
```

---

## Prompt Templates

```
topic::langchain::prompts::prompt-template     # PromptTemplate: string template with {variables}; format(var=val) or invoke
topic::langchain::prompts::chat-prompt         # ChatPromptTemplate: list of (role, template) tuples; from_messages constructor
topic::langchain::prompts::from-messages       # from_messages([("system",…),("human",…)]): standard chat chain header
topic::langchain::prompts::message-placeholder # MessagesPlaceholder: injects a list of messages (e.g., chat_history) at a slot
topic::langchain::prompts::few-shot            # FewShotPromptTemplate: injects example input/output pairs before the question
topic::langchain::prompts::few-shot-chat       # FewShotChatMessagePromptTemplate: few-shot for chat models; example_selector support
topic::langchain::prompts::example-selector    # ExampleSelector: SemanticSimilarityExampleSelector, MaxMarginalRelevanceExampleSelector
topic::langchain::prompts::partial             # partial(): pre-bind some variables; useful for shared prompt components
topic::langchain::prompts::variables           # input_variables: declared input keys; validated at instantiation
topic::langchain::prompts::template-format     # template_format: f-string (default) vs mustache vs jinja2; jinja2 templates from untrusted sources are unsafe
```

---

## Output Parsers

Agents get structured output from `response_format` (`topic::langchain::structured::*`); parsers remain for chains.

```
topic::langchain::parsers::concept             # output parsers: transform raw model text into structured Python objects
topic::langchain::parsers::str-output          # StrOutputParser: extracts .content from AIMessage; passthrough for text chains
topic::langchain::parsers::pydantic            # PydanticOutputParser: wraps a Pydantic model; includes format instructions in prompt
topic::langchain::parsers::json                # JsonOutputParser: parses JSON from model output; tolerates markdown code fences
topic::langchain::parsers::list                # CommaSeparatedListOutputParser: splits comma-delimited model output into a list
topic::langchain::parsers::format-instructions # get_format_instructions(): inject into prompt to tell model the expected output format
```

---

## Document Loaders and Text Splitters

```
topic::langchain::loaders::concept          # Document: page_content (str) + metadata (dict); base class for all documents
topic::langchain::loaders::text-file        # TextLoader: reads .txt files; encoding param for non-ASCII files
topic::langchain::loaders::pdf              # PyPDFLoader, PDFMinerLoader, UnstructuredPDFLoader: extract text from PDF
topic::langchain::loaders::web              # WebBaseLoader: HTTP GET → BeautifulSoup parse; web_path list for multiple URLs
topic::langchain::loaders::html             # UnstructuredHTMLLoader: handles complex HTML with tables, images
topic::langchain::loaders::csv              # CSVLoader: row-per-Document; source metadata; column delimiter option
topic::langchain::loaders::json-loader      # JSONLoader: jq-style schema to extract fields; nested JSON support
topic::langchain::loaders::docx             # Docx2txtLoader, UnstructuredWordDocumentLoader: Word document ingestion
topic::langchain::loaders::directory        # DirectoryLoader: loads all files in a directory; glob pattern; recursive flag
topic::langchain::loaders::github           # GithubFileLoader: load files from a GitHub repo via API
topic::langchain::loaders::lazy-load        # lazy_load(): iterate Documents one at a time instead of loading everything into memory
topic::langchain::splitters::recursive-char # RecursiveCharacterTextSplitter: default; tries separators in order; best general splitter
topic::langchain::splitters::character      # CharacterTextSplitter: splits on a single separator; simpler but less intelligent
topic::langchain::splitters::token          # TokenTextSplitter: splits by tokens using tiktoken; respects model context limits
topic::langchain::splitters::markdown       # MarkdownHeaderTextSplitter: splits on headers; preserves section metadata
topic::langchain::splitters::code           # RecursiveCharacterTextSplitter.from_language(): language-aware code splitting
topic::langchain::splitters::semantic       # semantic chunking: split where embedding similarity between sentences drops (SemanticChunker)
topic::langchain::splitters::strategies     # chunking strategies: recursive, token-based, structure-aware, semantic, small-to-big, metadata-enriched chunks
topic::langchain::splitters::chunk-size     # chunk_size and chunk_overlap: key tuning params; overlap prevents context truncation at boundaries
```

---

## Vector Stores and Retrievers

```
topic::langchain::vectorstores::concept           # VectorStore: stores embeddings + metadata; supports similarity_search and as_retriever
topic::langchain::vectorstores::in-memory         # InMemoryVectorStore (langchain-core): zero-setup store for prototypes and tests
topic::langchain::vectorstores::chroma            # Chroma: local/embedded vector DB; persist_directory for disk storage
topic::langchain::vectorstores::faiss             # FAISS: Facebook AI Similarity Search; in-memory; fast for prototype scale
topic::langchain::vectorstores::pinecone          # Pinecone: managed vector DB; serverless and pod-based; namespace isolation
topic::langchain::vectorstores::pgvector          # PGVectorStore + PGEngine (langchain-postgres): pgvector column; hybrid search with SQL filters
topic::langchain::vectorstores::redis             # RedisVectorStore: Redis with RediSearch module; low-latency approximate NN
topic::langchain::vectorstores::elasticsearch     # ElasticsearchStore: dense_vector field; kNN search; hybrid BM25 + vector
topic::langchain::vectorstores::from-documents    # VectorStore.from_documents(docs, embedder): shortcut: embed + index in one call
topic::langchain::vectorstores::add-documents     # .add_documents(docs, ids=): incremental indexing after initial creation
topic::langchain::vectorstores::similarity-search # .similarity_search(query, k=4, filter=): top-k by vector distance; returns Documents
topic::langchain::vectorstores::similarity-score  # .similarity_search_with_score: returns (Document, float) pairs; filter by score
topic::langchain::vectorstores::mmr               # .max_marginal_relevance_search: balance relevance + diversity; fetch_k param
topic::langchain::retrievers::as-retriever        # .as_retriever(search_type, search_kwargs): wrap VectorStore as a Retriever Runnable
topic::langchain::retrievers::search-types        # search_type: "similarity" (default), "mmr", "similarity_score_threshold"
topic::langchain::retrievers::bm25                # BM25Retriever: keyword-based; no embeddings; useful for exact-match queries
```

---

## RAG Patterns

```
topic::langchain::rag::basic-chain           # basic RAG: loader → splitter → vectorstore → retriever | prompt | model | parser
topic::langchain::rag::two-step              # 2-step RAG: always retrieve, then generate — one model call, predictable latency, no agency
topic::langchain::rag::agentic               # agentic RAG: create_agent with a retrieval @tool decides when and what to search, possibly several times
topic::langchain::rag::hybrid-architecture   # hybrid RAG: fixed retrieval plus agent steps that validate, rewrite the query, or retrieve again
topic::langchain::rag::retrieval-tool        # retrieval tool: @tool(response_format="content_and_artifact") returns text for the model and Documents as artifact
topic::langchain::rag::query-transformation  # query transformation: rewrite or decompose the question (structured output) and extract metadata filters before search
topic::langchain::rag::conversational-rag    # conversational RAG: rephrase question using chat_history before retrieval
topic::langchain::rag::multi-hop             # multi-hop RAG: iterative retrieval; answer from first retrieval informs second query
topic::langchain::rag::hypothetical-document # HyDE (Hypothetical Document Embeddings): generate a hypothetical answer, embed it, retrieve
topic::langchain::rag::reranking             # post-retrieval reranking: CohereRerank, FlashrankRerank, cross-encoders; applied before context stuffing
topic::langchain::rag::citations             # returning sources: retrieval tool artifacts (formerly source_documents) carry the Documents behind an answer
topic::langchain::rag::streaming-rag         # streaming RAG: stream_mode="messages" streams tokens while retrieval tools run
topic::langchain::rag::grading               # RAG self-grading: LLM scores retrieval relevance; filters irrelevant docs (CRAG pattern)
```

---

## Tools

```
topic::langchain::tools::concept              # Tool: a named, described Python function that an agent can call
topic::langchain::tools::basetool             # BaseTool: base class; name, description, args_schema (Pydantic), _run/_arun
topic::langchain::tools::tool-decorator       # @tool decorator (langchain.tools): wraps any function; docstring becomes tool description; name= and description= overrides
topic::langchain::tools::structured-tool      # StructuredTool: multiple typed args; uses Pydantic model for validation
topic::langchain::tools::args-schema          # args_schema: Pydantic BaseModel or JSON schema defining tool input; enables structured tool calling
topic::langchain::tools::tool-runtime         # runtime: ToolRuntime param: .state, .context, .store, .stream_writer, .tool_call_id, .config — replaces InjectedState/InjectedStore
topic::langchain::tools::reserved-args        # reserved argument names: config and runtime are injected, never shown to the model
topic::langchain::tools::command-return       # tool returning Command(update={...}): update agent state; the update must include the matching ToolMessage
topic::langchain::tools::content-and-artifact # response_format="content_and_artifact": return (text for the model, artifact for code)
topic::langchain::tools::multimodal-return    # tools can return content blocks (images, files) as well as strings and objects
topic::langchain::tools::return-direct        # return_direct=True: agent stops and returns the tool output — only if every tool in the parallel batch has it
topic::langchain::tools::extras               # tool extras (1.2+): provider-specific parameters such as {"defer_loading": True} for provider tool search
topic::langchain::tools::headless             # headless tools: tool(name=, description=, args_schema=) with no body; calling it raises an interrupt for the client to fulfil
topic::langchain::tools::dynamic-selection    # dynamic tools: filter the tool list per call in wrap_model_call, or register tools at runtime with wrap_tool_call
topic::langchain::tools::tavily               # TavilySearch (langchain-tavily, formerly TavilySearchResults): web search returning snippets + URLs
topic::langchain::tools::error-handling       # tool errors: ToolErrorMiddleware / @wrap_tool_call return the error to the model
topic::langchain::tools::async-tools          # async tools: async def tools / _arun; required for use in async agent loops
```

---

## Building Agents

```
topic::langchain::agents::create-agent   # create_agent(model, tools, *, system_prompt, middleware, response_format, state_schema, context_schema, checkpointer, store, name)
topic::langchain::agents::returns-graph  # create_agent returns a CompiledStateGraph: invoke/stream/batch, checkpointing, and interrupts come from LangGraph
topic::langchain::agents::agent-loop     # the loop: model node → tools node → model … until the model answers without tool calls; streamed node names "model" and "tools"
topic::langchain::agents::model-param    # model=: a "provider:model" string or a BaseChatModel instance; a model pre-bound with tools is not accepted
topic::langchain::agents::system-prompt  # system_prompt=: a string or a SystemMessage
topic::langchain::agents::invoke         # agent.invoke({"messages": [HumanMessage(...)]}, config={"configurable": {"thread_id": ...}}, context=...)
topic::langchain::agents::agent-state    # AgentState: messages plus structured_response; custom state_schema must subclass it as a TypedDict
topic::langchain::agents::dynamic-model  # dynamic model: pick the model per call in wrap_model_call (by cost, task, or context length)
topic::langchain::agents::dynamic-prompt # @dynamic_prompt middleware: build the system prompt per call from state and runtime context
topic::langchain::agents::dynamic-tools  # dynamic tools: choose which tools the model sees per call (LLMToolSelectorMiddleware or wrap_model_call)
topic::langchain::agents::limits         # recursion_limit default 9,999 steps; bound loops with ModelCallLimitMiddleware and ToolCallLimitMiddleware
topic::langchain::agents::name           # name=: the agent's name, used when it runs as a subagent and surfaced as lc_agent_name in streams
topic::langchain::agents::concept        # agent: LLM decides which tools to call and in what order; loop until done
topic::langchain::agents::tool-calling   # tool-calling agent: model returns structured tool_calls; the only agent style in 1.x
topic::langchain::agents::react          # ReAct: reason + act — the model thinks, calls a tool, observes the result, repeats; the loop create_agent runs
```

---

## Structured Output

```
topic::langchain::structured::response-format     # response_format= on create_agent: final answer as a Pydantic model, dataclass, TypedDict, or JSON schema
topic::langchain::structured::tool-strategy       # ToolStrategy(schema, tool_message_content=, handle_errors=): structured output via an artificial tool call — works with any tool-calling model
topic::langchain::structured::provider-strategy   # ProviderStrategy(schema, strict=): the provider's native structured output — chosen automatically when the model profile supports it
topic::langchain::structured::structured-response # result["structured_response"]: where the parsed object lands in the agent's final state
topic::langchain::structured::errors              # StructuredOutputValidationError, MultipleStructuredOutputsError; handle_errors retries with the error fed back
topic::langchain::structured::union-schemas       # Union of schemas: the model picks which structure to return
```

---

## Middleware

```
topic::langchain::middleware::concept          # middleware: the main extension point of create_agent — code that runs around the model and tool calls
topic::langchain::middleware::node-hooks       # node-style hooks: before_agent, before_model, after_model, after_agent — run once per step, may return state updates
topic::langchain::middleware::wrap-hooks       # wrap-style hooks: wrap_model_call(request, handler), wrap_tool_call(request, handler) — retry, cache, swap, or short-circuit
topic::langchain::middleware::decorators       # decorator style: @before_model, @after_model, @wrap_model_call, @wrap_tool_call, @dynamic_prompt on plain functions
topic::langchain::middleware::class-style      # class style: subclass AgentMiddleware; class attributes state_schema and tools; several hooks in one class
topic::langchain::middleware::order            # execution order: before_* first to last, after_* last to first, wrap_* nested like onions
topic::langchain::middleware::jump-to          # jump_to: "end", "tools", or "model" from a node hook; declared with can_jump_to / @hook_config
topic::langchain::middleware::model-request    # ModelRequest: model, messages, system_message, tools, state, runtime; .override() returns a modified copy
topic::langchain::middleware::custom-state     # middleware state_schema: extra state keys a middleware reads and writes (e.g. counters)
topic::langchain::middleware::summarization    # SummarizationMiddleware(trigger=, keep=, summarizer=): summarize old messages when the context nears its limit
topic::langchain::middleware::model-call-limit # ModelCallLimitMiddleware(thread_limit, run_limit, exit_behavior): cap model calls per thread or run
topic::langchain::middleware::tool-call-limit  # ToolCallLimitMiddleware: cap calls of one tool or all tools; exit_behavior end or error
topic::langchain::middleware::model-fallback   # ModelFallbackMiddleware(fallback_on=): try alternative models when the primary fails
topic::langchain::middleware::retries          # ModelRetryMiddleware / ToolRetryMiddleware: retry failed calls with backoff
topic::langchain::middleware::tool-error       # ToolErrorMiddleware: turn tool exceptions into error ToolMessages the model can react to
topic::langchain::middleware::pii              # PIIMiddleware: email, credit_card, ip, mac_address, url or custom detectors; block, redact, mask, hash; input, output, tool results
topic::langchain::middleware::todo-list        # TodoListMiddleware: write_todos planning tool for multi-step tasks
topic::langchain::middleware::tool-selector    # LLMToolSelectorMiddleware: a small model picks the relevant tools before the main call
topic::langchain::middleware::tool-search      # ToolSearchMiddleware (beta, 1.6): searchable_tools found by embedding search and loaded on demand
topic::langchain::middleware::model-router     # ModelRouterMiddleware / AutoModeMiddleware (beta, 1.5): a classifier routes each request to a model choice
topic::langchain::middleware::context-editing  # ContextEditingMiddleware (ClearToolUsesEdit): clear old tool outputs when context grows
topic::langchain::middleware::shell-tool       # ShellToolMiddleware: a persistent shell session tool with execution policies; FilesystemFileSearchMiddleware for glob/grep
topic::langchain::middleware::tool-emulator    # LLMToolEmulator: an LLM fakes tool results — for testing without real side effects
topic::langchain::middleware::refusal          # ModelRefusalMiddleware: detect refusal blocks and stop or raise instead of passing them on
topic::langchain::middleware::provider         # provider middleware: AnthropicPromptCachingMiddleware, Claude bash/text-editor/memory tools, OpenAIModerationMiddleware, BedrockPromptCachingMiddleware
topic::langchain::middleware::trace-policy     # TracePolicy / configure_trace_policy: omit or transform what middleware and model calls send to tracing
topic::langchain::middleware::custom           # writing custom middleware: choose node vs wrap hook, keep it stateless or declare state_schema, test it in isolation
```

---

## Human-in-the-Loop Middleware

```
topic::langchain::hitl::middleware       # HumanInTheLoopMiddleware(interrupt_on={"tool": True | InterruptOnConfig}): pause before chosen tool calls; needs a checkpointer
topic::langchain::hitl::decisions        # decisions: approve, edit (change args), reject (with a message to the model), respond (answer instead of running the tool)
topic::langchain::hitl::interrupt-config # InterruptOnConfig: allowed_decisions, description, and a when= predicate deciding per call whether to interrupt
topic::langchain::hitl::interrupt-mode   # interrupt_mode="batched" (one interrupt, a list of decisions) vs "per_call" (one interrupt per tool call, dict by id; default in 2.0)
topic::langchain::hitl::resume           # resume with Command(resume=...): the decisions list (batched) or {interrupt_id: decision} (per_call), validated against response_schema
topic::langchain::hitl::hitl-request     # HITLRequest payload: action_requests (tool name, args, description) and review_configs the UI renders
```

---

## Guardrails

```
topic::langchain::guardrails::concept                # guardrails: checks that validate and filter content at key points of an agent's run
topic::langchain::guardrails::deterministic-vs-model # deterministic guardrails (regex, keyword lists, PII detectors: fast, cheap) vs model-based (an LLM judge: nuanced, slow)
topic::langchain::guardrails::before-agent           # input guardrail in before_agent: block or rewrite the request before any model call; jump_to="end"
topic::langchain::guardrails::after-agent            # output guardrail in after_agent: check the final answer for safety or policy before returning it
topic::langchain::guardrails::pii                    # PII guardrail: PIIMiddleware on input, output, and tool results with a strategy per type
topic::langchain::guardrails::hitl-guardrail         # human approval as a guardrail for high-stakes tool calls (HumanInTheLoopMiddleware)
topic::langchain::guardrails::layered                # layered guardrails: stack deterministic, model-based, and human checks; order middleware deliberately
```

---

## Runtime and Context Engineering

```
topic::langchain::runtime::concept                 # Runtime in create_agent: context, store, stream_writer, execution_info, server_info — available to tools and middleware
topic::langchain::runtime::context-schema          # context_schema= + invoke(..., context=Ctx(user_id=…)): static per-run data such as user id, db handles, API keys
topic::langchain::runtime::access                  # reading the runtime: ToolRuntime in tools, request.runtime / runtime param in middleware hooks
topic::langchain::context::concept                 # context engineering: giving the model the right information and tools at each step — the main lever of agent reliability
topic::langchain::context::model-context           # model context: what goes into a model call — system prompt, messages, tools, model, response format
topic::langchain::context::tool-context            # tool context: what tools read and write — state, store, runtime context
topic::langchain::context::lifecycle-context       # life-cycle context: what happens between steps — summarization, guardrails, logging (middleware)
topic::langchain::context::sources                 # data sources: runtime context (static per run), state (short-term), store (long-term)
topic::langchain::context::transient-vs-persistent # transient changes (wrap_model_call edits one call) vs persistent changes (hooks that update state)
```

---

## MCP

```
topic::langchain::mcp::adapter         # langchain.mcp (langchain[mcp] 1.4+, beta): async with MCPAdapter(target) as adapter; tools = await adapter.list_tools()
topic::langchain::mcp::targets         # MCPAdapter targets: a URL, a Path (stdio), an in-process FastMCP server, an mcpServers config dict, or a ClientGroup
topic::langchain::mcp::tool-conversion # as_langchain_tool: an MCP tool becomes a LangChain tool; structured_content in the artifact; isError → error ToolMessage
topic::langchain::mcp::tool-metadata   # metadata["mcp"]: destructive_hint, read_only_hint — e.g. as a HITL when= predicate
topic::langchain::mcp::elicitation     # MCP elicitation surfaces as an interrupt; resume with accept, decline, or cancel
topic::langchain::mcp::auth            # MCP auth: bearer tokens, OAuth 2.1 with dynamic client registration, per-user credentials
topic::langchain::mcp::connections     # connection lifecycle: session per call vs shared pool, caching tool lists, 300 s request timeout
topic::langchain::mcp::limitations     # not supported: MCP prompts, resources, sampling, roots — tools only
```

---

## Memory and Chat History

```
topic::langchain::memory::concept             # memory: persisting and injecting conversation history into the prompt
topic::langchain::memory::short-term          # short-term memory in create_agent: checkpointer= plus a thread_id; messages and custom state persist per thread
topic::langchain::memory::long-term           # long-term memory: create_agent(store=…) with InMemoryStore/PostgresStore; tools read and write via runtime.store
topic::langchain::memory::trim-in-middleware  # trimming for agents: @before_model with trim_messages, or RemoveMessage / REMOVE_ALL_MESSAGES to delete turns
topic::langchain::memory::in-memory-history   # InMemoryChatMessageHistory: list of messages in Python process; lost on restart
topic::langchain::memory::redis-history       # RedisChatMessageHistory: persist messages in Redis; session_id key; TTL support
topic::langchain::memory::postgres-history    # PostgresChatMessageHistory: store messages in Postgres; SQL-backed
topic::langchain::memory::mongo-history       # MongoDBChatMessageHistory: store in MongoDB; collection per session
topic::langchain::memory::runnablewithhistory # RunnableWithMessageHistory: wraps a chain; loads/saves history by session_id — agents use a checkpointer
topic::langchain::memory::get-session-history # get_session_history(session_id) factory: callable passed to RunnableWithMessageHistory
topic::langchain::memory::trim-messages       # trim_messages(messages, max_tokens, strategy="last", start_on="human", include_system=True): token-aware pruning
topic::langchain::memory::filter-messages     # filter_messages(messages, include_types): keep only human/ai messages; strip system
```

---

## Callbacks and Streaming

```
topic::langchain::callbacks::concept            # callbacks: hooks for logging, monitoring, streaming at each chain/tool step
topic::langchain::callbacks::base-handler       # BaseCallbackHandler: on_llm_start, on_llm_end, on_tool_start, on_tool_end, etc.
topic::langchain::callbacks::async-handler      # AsyncCallbackHandler: async variants on_llm_new_token, on_chain_end etc.
topic::langchain::callbacks::custom-handler     # custom handler: subclass BaseCallbackHandler; override relevant on_* methods
topic::langchain::callbacks::pass-in            # passing callbacks: invoke(input, config={"callbacks":[handler]}); or at chain construction
topic::langchain::callbacks::tags-metadata      # config={"tags":…, "metadata":…}: propagates to every child run; the hook any tracer consumes
topic::langchain::callbacks::token-usage        # token usage: usage_metadata on AIMessage; UsageMetadataCallbackHandler / get_usage_metadata_callback across calls
topic::langchain::callbacks::agent-stream-modes # agent.stream(stream_mode=): "updates" (per step), "messages" (tokens + metadata), "custom", "values", "tools"
topic::langchain::callbacks::custom-updates     # custom progress events: runtime.stream_writer / get_stream_writer() in a tool, read with stream_mode="custom"
topic::langchain::callbacks::stream-v2          # version="v2": StreamPart dicts (type, ns, data) from stream, GraphOutput from invoke — one shape for every mode
topic::langchain::callbacks::subagent-streams   # streaming nested agents: subgraphs=True and lc_agent_name tell which agent produced each token
topic::langchain::callbacks::reasoning-stream   # streaming reasoning tokens: reasoning content blocks in "messages" mode chunks
```

---

## Testing Agents

Trajectory evaluators and LangSmith test tracking are LangSmith cards (`topic::langchain::langsmith::evaluator::*`,
`topic::langchain::langsmith::eval::*`); graph-level testing is a LangGraph card.

```
topic::langchain::testing::unit           # unit tests: a fake chat model (GenericFakeChatModel with scripted AIMessages and tool_calls) + InMemorySaver
topic::langchain::testing::integration    # integration tests: real models, recorded HTTP with vcrpy cassettes (--record-mode=once) to stay fast and deterministic
topic::langchain::testing::trajectory     # testing the path, not only the answer: compare the agent's tool-call trajectory with a reference (agentevals)
topic::langchain::testing::tool-emulation # LLMToolEmulator: emulate expensive or dangerous tools with an LLM during tests
topic::langchain::testing::what-to-test   # what to test: routing and tool choice, state updates, middleware behavior, structured output parsing, failure paths
```

---

## LangSmith — Platform, Agents, and Tracing

LangSmith is framework-agnostic: these leaves apply equally to plain OpenAI or Anthropic SDK code traced with
`@traceable`. Cards favor the mechanism over quota, retention, or pricing numbers.

Core concepts — what LangSmith is for and why it is shaped this way:

```
topic::langchain::langsmith::concepts::what-is            # LangSmith: the agent platform from LangChain Inc. — observability, evaluation, deployment, and governance of LLM apps
topic::langchain::langsmith::concepts::agent-platform     # "LangSmith Agent Platform" (Nov 2026): Agent Runtime (Managed Agents, Agent Server, Fleet), Agent Improvement (eval, observability, Engine), Agent Governance
topic::langchain::langsmith::concepts::framework-agnostic # does NOT require LangChain — plain OpenAI/Anthropic SDK code traces just as well via @traceable
topic::langchain::langsmith::concepts::three-pillars      # the improvement loop's three pillars: tracing (what happened), evaluation (is it good), prompt management (what did we ask)
topic::langchain::langsmith::concepts::why-tracing        # LLM failures are probabilistic and prompt-dependent; a stack trace tells you nothing about *why* the output was wrong
topic::langchain::langsmith::concepts::run                # run: one traced unit of work — an LLM call, a chain step, a tool invocation, a retriever query
topic::langchain::langsmith::concepts::trace              # trace: the tree of runs produced by one top-level invocation; the unit you actually debug
topic::langchain::langsmith::concepts::project            # tracing project: the backing storage of an agent environment
topic::langchain::langsmith::concepts::dataset-experiment # dataset + experiment: the test-suite analog — fixed inputs, a target under test, and scored outputs
topic::langchain::langsmith::concepts::feedback           # feedback: any score or comment attached to a run — from a human, an evaluator, or an end user
topic::langchain::langsmith::concepts::inner-outer-loop   # inner loop: prompt → playground → eval; outer loop: production traces → dataset → regression test
topic::langchain::langsmith::concepts::vs-apm             # vs classic APM: same trace tree, but the payload (prompt and completion text) is the point, not just latency
topic::langchain::langsmith::concepts::alternatives       # alternatives: Langfuse (OSS), Phoenix/Arize, Weights & Biases Weave, W&B/OTel-native stacks
topic::langchain::langsmith::concepts::hosted-first       # hosted-first product (five cloud regions); BYOC and self-hosting exist for enterprises, not as the default
topic::langchain::langsmith::concepts::smithdb            # SmithDB (May 2026): LangSmith's trace database replacing ClickHouse; brought the v2 query SDK and faster search
```

Agents and environments — where traces go:

```
topic::langchain::langsmith::agent::registry      # Agent Registry: the list of an organization's agents; datasets, prompts, queues, and deployments link to an agent
topic::langchain::langsmith::agent::agent         # agent: the top-level container for one application's traces, environments, and linked resources; identifier vs display name
topic::langchain::langsmith::agent::environments  # four fixed environments per agent: Production, Staging, Development, Local — dashboards, alerts, retention set per environment
topic::langchain::langsmith::agent::env-vars      # LANGSMITH_AGENT_ID + LANGSMITH_AGENT_ENVIRONMENT: the destination of every trace from a process
topic::langchain::langsmith::agent::address       # in code: @traceable(address=ls.agent_address("checkout", "local")) routes one call to an agent environment
topic::langchain::langsmith::agent::migration     # projects to agents: each old project becomes an agent with a Production environment (self-hosted v0.18 migrates automatically)
topic::langchain::langsmith::agent::resource-link # the reserved Agent resource tag links datasets, prompts, annotation queues, and deployments to an agent
```

Setup and configuration:

```
topic::langchain::langsmith::setup::tracing-flag      # `LANGSMITH_TRACING=true` — the master switch; nothing is sent without it
topic::langchain::langsmith::setup::api-key           # `LANGSMITH_API_KEY` — a service key (`lsv2_sk_`), tracing key (`lsv2_tr_`), or personal token (`lsv2_pt_`)
topic::langchain::langsmith::setup::endpoint          # `LANGSMITH_ENDPOINT` — API host; set the regional host (EU, APAC…) or a self-hosted URL for data residency
topic::langchain::langsmith::setup::install           # `pip install langsmith` (Python) / `npm i langsmith` (JS); Go and Java/Kotlin SDKs too; bundled with langchain
topic::langchain::langsmith::setup::zero-code         # with LangChain or LangGraph, the env vars alone produce full traces — no code change at all
topic::langchain::langsmith::setup::verify            # verify by invoking once and checking the agent environment's trace list, or `client.runs.query(...)` for a scripted check
topic::langchain::langsmith::setup::disable-per-env   # keep tracing off in unit tests and local loops; enable per environment rather than globally in code
topic::langchain::langsmith::setup::sampling-rate     # `LANGSMITH_TRACING_SAMPLING_RATE=0.1` — trace a fraction of runs to control volume and cost at scale
topic::langchain::langsmith::setup::multi-destination # `LANGSMITH_RUNS_ENDPOINTS` (JSON) or a WriteReplica — fan traces out to several LangSmith instances
topic::langchain::langsmith::setup::tracing-mode      # `LANGSMITH_TRACING_MODE` = langsmith | otel | hybrid; LANGSMITH_OTEL_ENABLED / LANGSMITH_OTEL_ONLY
topic::langchain::langsmith::setup::workspace-id      # `LANGSMITH_WORKSPACE_ID` — required with organization-scoped keys (X-Tenant-Id header)
topic::langchain::langsmith::setup::profiles          # `langsmith auth login` writes ~/.langsmith/config.json; LANGSMITH_PROFILE selects a profile
```

Tracing instrumentation — how non-LangChain code gets into a trace:

```
topic::langchain::langsmith::trace::traceable       # `@traceable` decorator — wrap any function to make it a run; inputs/outputs captured automatically
topic::langchain::langsmith::trace::nesting         # nesting is implicit: a traceable function called inside another becomes its child run; no manual parenting
topic::langchain::langsmith::trace::run-type        # `@traceable(run_type="llm"|"chain"|"tool"|"retriever"|"prompt"|"parser")` — drives UI rendering and token accounting
topic::langchain::langsmith::trace::run-name        # `name=` overrides the function name in the UI; use domain names ("rerank"), not implementation names
topic::langchain::langsmith::trace::wrap-openai     # `wrap_openai(client)` from `langsmith.wrappers` — traces raw OpenAI SDK calls with token counts and cost
topic::langchain::langsmith::trace::wrap-anthropic  # `wrap_anthropic(client)` — same treatment for the Anthropic SDK; wrappers are per-provider
topic::langchain::langsmith::trace::llm-metadata    # logging LLM calls by hand: ls_provider, ls_model_name, ls_temperature, ls_invocation_params metadata enable cost and the chat view
topic::langchain::langsmith::trace::context-manager # `with trace(name=..., run_type=...) as rt:` — trace a block instead of a function; set outputs manually
topic::langchain::langsmith::trace::run-tree        # `RunTree` — construct and post runs by hand; the lowest-level API, used when decorators cannot reach
topic::langchain::langsmith::trace::tracing-context # `tracing_context(enabled=, project_name=, tags=, metadata=)` — override tracing config for a block
topic::langchain::langsmith::trace::conditional     # conditional tracing: ls.configure(enabled=...) at runtime, or tracing_context(enabled=False) around a block
topic::langchain::langsmith::trace::langsmith-extra # `langsmith_extra={"run_id":…, "tags":…, "metadata":…}` at call time — per-invocation overrides without changing the decorator
topic::langchain::langsmith::trace::get-current-run # `get_current_run_tree()` — reach the active run to attach metadata, or to capture its id for later feedback
topic::langchain::langsmith::trace::preset-run-id   # generate the run id yourself (UUID v7 via `from langsmith import uuid7`) so the app can attach feedback without a round trip
topic::langchain::langsmith::trace::tags-metadata   # tags (flat labels) vs metadata (key/value) — tags for coarse slicing, metadata for joins with your own ids
topic::langchain::langsmith::trace::metadata-keys   # useful metadata keys: user_id, tenant, request id, model name, prompt version, git SHA, feature flag
topic::langchain::langsmith::trace::process-io      # `process_inputs` / `process_outputs` — transform or redact payloads before they leave the process
topic::langchain::langsmith::trace::attachments     # attachments: upload files, images, audio, and PDFs with a run; multimodal traces render them
topic::langchain::langsmith::trace::streaming       # streamed responses are aggregated into the run's output; `reduce_fn` controls how chunks are combined; generators traced too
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
topic::langchain::langsmith::run::cost         # cost from token counts (cached, reasoning, multimodal) and an editable model price map; custom costs on any run (tools, retrieval)
topic::langchain::langsmith::run::status       # status: success, error, pending — a stuck `pending` root usually means the process died before flushing
topic::langchain::langsmith::run::error-field  # `error` holds the exception text; errored child runs surface up the tree so a failing trace is visible at the root
topic::langchain::langsmith::run::events       # `events` record intermediate signals (e.g. first-token time) used to compute time-to-first-token
topic::langchain::langsmith::run::session      # runs belong to exactly one agent environment (its backing project, `session_id` in the API) — they cannot be moved
topic::langchain::langsmith::run::immutability # runs are effectively append-only; feedback and annotations are attached alongside rather than editing the payload
topic::langchain::langsmith::run::trajectory   # trajectory: the flat, deduplicated message list of a thread's agent steps; ls_agent_type (root/subagent) metadata shapes it
topic::langchain::langsmith::run::limits       # limits: at most 25,000 runs per trace; oversized payloads are truncated — design spans accordingly
```

Organizations, workspaces, and access:

```
topic::langchain::langsmith::org::organization  # organization: the billing and identity boundary; contains workspaces and members
topic::langchain::langsmith::org::hierarchy     # hierarchy: organization → workspace → agent → environment; separate environments with agent environments, not workspaces
topic::langchain::langsmith::org::workspace     # workspace: the isolation unit for agents, datasets, prompts, and keys — the natural per-team boundary
topic::langchain::langsmith::org::project-scope # agents and their projects live inside a workspace; separate prod from dev by environment, and tenants by workspace
topic::langchain::langsmith::org::api-key       # service key (`lsv2_sk_`): scoped to one workspace, several, or the organization — the credential for a deployed service
topic::langchain::langsmith::org::tracing-key   # tracing key (`lsv2_tr_`, Oct 2026): can only submit traces — the least-privilege key for an app
topic::langchain::langsmith::org::pat           # personal access token (`lsv2_pt_`) — the user's own access; for scripts and local work, not services; admins can disable them
topic::langchain::langsmith::org::key-expiry    # API keys take optional expiration dates; rotate service keys and deactivate tokens of people who leave
topic::langchain::langsmith::org::rbac          # roles: organization (Admin, Operator, User, Viewer) and workspace (Admin, Editor, Viewer) plus custom roles
topic::langchain::langsmith::org::abac          # ABAC (Enterprise): access policies on resource tags and root-run metadata, e.g. a team sees only its tenant's traces
topic::langchain::langsmith::org::user-groups   # User Groups (formerly Teams): grant roles to groups instead of one user at a time
topic::langchain::langsmith::org::sso           # SSO (SAML/OIDC), SCIM provisioning, JIT provisioning on enterprise plans; the usual identity-integration path
topic::langchain::langsmith::org::resource-tags # resource tags group agents, datasets, and prompts for filtering, and drive ABAC policies and agent linking
topic::langchain::langsmith::org::secrets       # workspace secrets store model-provider keys so the Playground and online evaluators can call models
topic::langchain::langsmith::org::audit-logs    # audit logs of admin and access events, forwarded to a SIEM
```

Trace UI and filtering:

```
topic::langchain::langsmith::ui::trace-view           # trace view: run tree plus the selected run's inputs/outputs/metadata — the primary debugging screen
topic::langchain::langsmith::ui::trajectory-view      # thread-centric views: Trajectory (the agent's steps as messages), Turns, and Details
topic::langchain::langsmith::ui::waterfall            # waterfall/timeline: per-run latency bars that reveal serial calls that should have been parallel
topic::langchain::langsmith::ui::pretty-vs-raw        # rendered chat view vs raw JSON toggle — always check raw when the rendered view looks suspiciously clean
topic::langchain::langsmith::ui::search-syntax        # search bar syntax: field:value, -field:value, field:~value, field:*, ranges [10 TO 20], AND/OR/NOT
topic::langchain::langsmith::ui::search-scopes        # search scopes: Thread, Root run, Single run, Any run — which level a condition matches at
topic::langchain::langsmith::ui::ai-search            # AI search (beta): describe the traces you want in plain language; results carry a confidence column
topic::langchain::langsmith::ui::filter-builder       # filter chips (the older ClickHouse-era UI): conditions on name, run type, status, latency, tokens, tags, metadata, feedback
topic::langchain::langsmith::ui::query-language       # SDK/API filter language: `eq(name, "x")`, `and(...)`, `has(tags, "beta")`, `gt(latency, 5)` — no longer the UI's syntax
topic::langchain::langsmith::ui::metadata-filter      # filter on your own metadata keys to answer product questions ("all traces for tenant X that errored")
topic::langchain::langsmith::ui::trace-vs-tree-filter # SDK `filter` vs `trace_filter` vs `tree_filter`: matching the run, its root, or any run in its tree
topic::langchain::langsmith::ui::saved-views          # saved filters/views: pin the queries you re-run (errors today, slowest traces, thumbs-down) instead of retyping them
topic::langchain::langsmith::ui::full-text            # full-text search over inputs and outputs — the fastest route from a user complaint to the offending trace
topic::langchain::langsmith::ui::compare-runs         # open two runs side by side to diff prompts and completions when one succeeded and one failed
topic::langchain::langsmith::ui::share-trace          # public share links for a single trace — convenient for bug reports, and a data-leak risk worth governing
topic::langchain::langsmith::ui::add-to-dataset       # "add to dataset" from a trace — the single most valuable button: production failures become regression tests
topic::langchain::langsmith::ui::reading-traces       # reading a trace: start at the root's output, find the first wrong step (bad retrieval, wrong tool, bad args), check its inputs
```

---

## LangSmith — Monitoring, Threads, and Insights

Monitoring, dashboards, and alerts:

```
topic::langchain::langsmith::monitor::project-dashboard   # prebuilt dashboard per agent environment: trace volume, error rate, latency percentiles, tokens, cost, feedback
topic::langchain::langsmith::monitor::latency-percentiles # p50/p99 latency per run type — averages hide the tail that users actually complain about
topic::langchain::langsmith::monitor::first-token         # time-to-first-token vs total latency — the metric that matches perceived speed in streaming UIs
topic::langchain::langsmith::monitor::cost-tracking       # cost and token charts sliced by model, run type, and environment — the input to model-downgrade decisions
topic::langchain::langsmith::monitor::cost-attribution    # attributing cost: group by metadata (user_id, tenant, feature) to find who and what drives spend
topic::langchain::langsmith::monitor::users               # Users view: traces grouped by the user_id metadata key on the root run, with user traits
topic::langchain::langsmith::monitor::user-sentiment      # user sentiment: thumbs and comments as feedback, plus an LLM judge or Insights category for frustration in threads
topic::langchain::langsmith::monitor::feedback-charts     # feedback scores over time: the closest thing to a quality SLI for an LLM feature
topic::langchain::langsmith::monitor::group-by            # group charts by metadata (model, prompt version, tenant) to compare cohorts without exporting data
topic::langchain::langsmith::monitor::ab-testing          # A/B testing in production: tag each variant in metadata, then compare cost, latency, and feedback by group
topic::langchain::langsmith::monitor::custom-dashboards   # custom dashboards per agent assemble the charts and filters a team watches
topic::langchain::langsmith::monitor::alerts              # alerts per agent environment on Run Count, Cost, Errors, Feedback Score, Latency over a 1–60 min window; Slack, PagerDuty, webhook
topic::langchain::langsmith::monitor::alert-design        # alert on user-visible degradation (error rate, thumbs-down rate), not on individual bad generations
topic::langchain::langsmith::monitor::security            # security monitoring: online evaluators and alerts for prompt injection, PII leaks, and unsafe tool use in production traces
topic::langchain::langsmith::monitor::drift               # comparing this week's traces to last week's is how prompt/model drift and upstream API changes get noticed
topic::langchain::langsmith::monitor::coding-agents       # coding-agent tracing (Claude Code, Codex, Cursor…): cost and PR tracking for the "Coding" agent type
```

Threads and conversations:

```
topic::langchain::langsmith::thread::concept      # thread: several traces grouped as one conversation, so multi-turn behavior can be read end to end
topic::langchain::langsmith::thread::metadata-key # grouping is by a `session_id` or `thread_id` metadata key; UUID v7 recommended
topic::langchain::langsmith::thread::all-runs     # the thread key must be on every run, child runs included, or thread token and cost totals miss them
topic::langchain::langsmith::thread::view         # the thread view replays turns in order — the only sane way to debug "the bot forgot what I said three turns ago"
topic::langchain::langsmith::thread::langgraph    # LangGraph's thread id maps onto LangSmith threads, linking checkpointed state to the traces that produced it
topic::langchain::langsmith::thread::feedback     # attaching feedback at thread level captures conversation-level quality that per-turn scores miss
topic::langchain::langsmith::thread::design       # decide the thread key at the API boundary; retrofitting conversation grouping onto old traces is not possible
```

Insights:

```
topic::langchain::langsmith::insights::concept         # Insights (formerly Insights Agent): clusters traces into categories to show what users ask and where the agent fails
topic::langchain::langsmith::insights::categories      # categories and subcategories discovered from traces, with attributes you define (e.g. intent, sentiment, outcome)
topic::langchain::langsmith::insights::questions       # question-driven reports: start from a product question ("why do users abandon?") and let Insights categorize
topic::langchain::langsmith::insights::online          # Online Insights: continuous categorization of new traces through managed automation rules; batch reports for a window
topic::langchain::langsmith::insights::vs-online-evals # Insights vs online evaluators: unsupervised discovery of unknown patterns vs scoring a known criterion on each run
topic::langchain::langsmith::insights::sharing         # share reports and send updates to Slack; drill from a category into its traces
```

---

## LangSmith — Feedback, Datasets, and Evaluation

Feedback:

```
topic::langchain::langsmith::feedback::concept          # feedback: a keyed score, value, or comment attached to a run — from humans, evaluators, or end users
topic::langchain::langsmith::feedback::create           # `client.create_feedback(run_id, key="correctness", score=1, comment=...)` — session_id now required alongside the run id
topic::langchain::langsmith::feedback::keys             # feedback keys are your metric names; keep them stable, because charts and filters are built on the key
topic::langchain::langsmith::feedback::score-types      # continuous scores, booleans, and categorical values — pick one shape per key and never mix them
topic::langchain::langsmith::feedback::user-feedback    # end-user thumbs up/down wired to the run id captured at request time; the highest-signal feedback you can get
topic::langchain::langsmith::feedback::presigned-token  # presigned feedback tokens let a browser or email link submit feedback without holding an API key
topic::langchain::langsmith::feedback::correction       # a `correction` records the *right* answer alongside the score — the raw material for a golden dataset
topic::langchain::langsmith::feedback::update           # feedback can be updated by id (e.g. a human overriding an automated judge on the same key)
topic::langchain::langsmith::feedback::source           # feedback carries its source (api, model, app) so human and machine scores stay distinguishable in aggregates
topic::langchain::langsmith::feedback::extend-retention # feedback with extend_trace_retention=true upgrades the trace to extended retention
topic::langchain::langsmith::feedback::loop             # the loop that matters: user feedback → filter → dataset → experiment → prompt fix → verify on the same dataset
```

Annotation queues:

```
topic::langchain::langsmith::annotate::concept         # annotation queue: a review inbox where humans grade selected runs or threads, one at a time, with a defined rubric
topic::langchain::langsmith::annotate::populate        # populate queues manually from the trace view or automatically from an automation rule's filter + sample rate
topic::langchain::langsmith::annotate::rubric          # define the rubric (feedback criteria: continuous, categorical, freeform) up front — free-form review yields unaggregatable data
topic::langchain::langsmith::annotate::workflow        # reviewers see input/output plus context, score, comment, and can edit the output into a corrected version
topic::langchain::langsmith::annotate::pairwise        # pairwise annotation queues: reviewers pick the better of two outputs for the same input
topic::langchain::langsmith::annotate::thread-items    # queue items can be whole threads, so reviewers grade the conversation, not one turn
topic::langchain::langsmith::annotate::reservations    # several reviewers per queue: items are reserved while one person reviews them
topic::langchain::langsmith::annotate::custom-views    # custom queue views and assertions: tailored review layouts built with LangSmith Chat
topic::langchain::langsmith::annotate::to-dataset      # send reviewed runs (with corrections) straight to a dataset — the human-in-the-loop path to ground truth
topic::langchain::langsmith::annotate::agreement       # multiple reviewers per item surface disagreement; low inter-annotator agreement means the rubric is broken, not the model
topic::langchain::langsmith::annotate::judge-alignment # human annotations are the reference set used to check whether an LLM judge agrees with people at all
```

Datasets and examples:

```
topic::langchain::langsmith::dataset::concept            # dataset: a named collection of examples — the fixed inputs an experiment runs against
topic::langchain::langsmith::dataset::example            # example: `inputs`, optional `reference_outputs`, and metadata
topic::langchain::langsmith::dataset::reference-optional # reference outputs are optional — reference-free judges (hallucination, toxicity) score outputs on their own
topic::langchain::langsmith::dataset::add-examples       # ways to add examples: from a trace, an annotation queue, an automation rule, the Playground, CSV/JSONL, SDK, or AI generation
topic::langchain::langsmith::dataset::from-traces        # build datasets from production traces; real failures beat invented test cases every time
topic::langchain::langsmith::dataset::from-csv           # upload CSV/JSONL, or create examples in code with `client.create_examples(...)` — same object either way
topic::langchain::langsmith::dataset::types              # dataset schemas: JSON Schema for inputs and reference outputs, with prebuilt chat types; examples are validated against it
topic::langchain::langsmith::dataset::transformations    # transformations applied on add: remove_system_messages, convert_to_openai_message, convert_to_openai_tool, remove_extra_fields
topic::langchain::langsmith::dataset::attachments        # example attachments: images, audio, PDFs for multimodal evaluation
topic::langchain::langsmith::dataset::agent-link         # datasets attach to one or more agents (not to an environment)
topic::langchain::langsmith::dataset::splits             # splits partition one dataset (smoke, regression, hard cases) so you can run a fast subset in CI
topic::langchain::langsmith::dataset::versions           # datasets are versioned: every edit creates a version, and experiments record which version they ran against
topic::langchain::langsmith::dataset::version-tags       # tag a version (`prod`, `v1`) and pin experiments to it, so a dataset edit cannot silently invalidate a comparison
topic::langchain::langsmith::dataset::as-of              # `as_of=` reads a dataset at an earlier version — how you reproduce last month's experiment exactly
topic::langchain::langsmith::dataset::size               # start with 20–50 well-chosen examples; coverage of failure modes beats raw count, and every example costs money per run
topic::langchain::langsmith::dataset::curation           # curate deliberately: representative happy paths, known edge cases, past regressions, and adversarial inputs
topic::langchain::langsmith::dataset::few-shot           # a dataset as a few-shot source: curated examples fed back into prompts and judge prompts
topic::langchain::langsmith::dataset::synthetic          # AI-generated examples fill coverage gaps quickly but drift toward what the generator finds plausible — verify by hand
```

Evaluation and experiments:

```
topic::langchain::langsmith::eval::experiment         # experiment: one run of a target function over a dataset, producing scored results you can compare later
topic::langchain::langsmith::eval::evaluate           # `evaluate(target, data=..., evaluators=[...])` — the entry point; `aevaluate` for async targets
topic::langchain::langsmith::eval::target             # the target is any callable taking an example's `inputs` and returning outputs — a chain, an agent, or a bare API call
topic::langchain::langsmith::eval::prefix-metadata    # `experiment_prefix` and `metadata` (models, prompts, tools keys fill UI columns; git SHA) — experiments stay identifiable
topic::langchain::langsmith::eval::concurrency        # `max_concurrency` bounds parallel target calls; the practical limit is usually the provider's rate limit
topic::langchain::langsmith::eval::repetitions        # `num_repetitions` runs each example several times — the only way to see variance in a non-deterministic system
topic::langchain::langsmith::eval::comparison-view    # the comparison view diffs two or more experiments example by example, highlighting regressions and wins
topic::langchain::langsmith::eval::regression-detect  # per-example diffs matter more than the mean: an average can improve while your most important case breaks
topic::langchain::langsmith::eval::interpreting       # reading results: per-example scores, variance across repetitions, and the size of the change before calling a winner
topic::langchain::langsmith::eval::noise              # noise vs signal: a 2-point gain on 20 examples with temperature > 0 is usually noise — repeat, enlarge, or pair the comparison
topic::langchain::langsmith::eval::overfitting        # overfitting to the dataset: tuning a prompt to one fixed set of examples — hold out a split and refresh from production
topic::langchain::langsmith::eval::existing-runs      # evaluators can be applied to an existing experiment after the fact, without re-running the (expensive) target
topic::langchain::langsmith::eval::agent-evals        # evaluating agents: final response, a single step (right tool and args), and the full trajectory — each catches different bugs
topic::langchain::langsmith::eval::multi-turn         # multi-turn evaluation: simulate a user with openevals run_multiturn_simulation / create_llm_simulated_user, then score the thread
topic::langchain::langsmith::eval::multimodal         # multimodal evaluation: attachments in examples and judges that read images or audio
topic::langchain::langsmith::eval::backtesting        # backtesting: run a new version on past production inputs and compare against what the old version produced
topic::langchain::langsmith::eval::ci-integration     # run a small dataset in CI on every prompt change; gate the merge on score thresholds, not on eyeballing outputs
topic::langchain::langsmith::eval::pytest-integration # `@pytest.mark.langsmith` / the JS Vitest/Jest integration report assertions as LangSmith experiments
topic::langchain::langsmith::eval::pytest-logging     # `from langsmith import testing as t`: t.log_inputs, t.log_outputs, t.log_reference_outputs, t.log_feedback; LANGSMITH_TEST_CACHE
topic::langchain::langsmith::eval::baseline           # always keep a pinned baseline experiment: "better" is meaningless without the run you are comparing against
topic::langchain::langsmith::eval::cost-awareness     # every experiment costs tokens × examples × repetitions × evaluators — size datasets with that multiplication in mind
topic::langchain::langsmith::eval::offline-vs-online  # offline eval on curated datasets before shipping; online eval on live traces after — different questions, different tools
```

Evaluators:

```
topic::langchain::langsmith::evaluator::signature            # modern signature: `(inputs, outputs, reference_outputs) -> dict` returning `{"key":…, "score":…}`
topic::langchain::langsmith::evaluator::output               # evaluator output: key, score (numeric/boolean) or value (categorical), optional comment
topic::langchain::langsmith::evaluator::workspace-resource   # evaluators are workspace resources attached to agent environments and datasets, each attachment with its own sampling and filters
topic::langchain::langsmith::evaluator::code                 # code evaluators: deterministic checks — exact match, JSON validity, schema conformance, regex, latency budget
topic::langchain::langsmith::evaluator::advanced-code        # advanced code evaluators: run in a sandbox with packages, network, and secrets (e.g. execute generated code)
topic::langchain::langsmith::evaluator::prefer-code          # prefer a deterministic check whenever one exists; an LLM judge for "is this valid JSON" is waste and noise
topic::langchain::langsmith::evaluator::llm-judge            # LLM-as-judge: a model scores the output against a rubric — necessary for open-ended quality, unreliable if unvalidated
topic::langchain::langsmith::evaluator::openevals            # `openevals`: prebuilt judges (create_llm_as_judge with CORRECTNESS_PROMPT, hallucination, conciseness, RAG relevance)
topic::langchain::langsmith::evaluator::agentevals           # `agentevals`: create_trajectory_match_evaluator(trajectory_match_mode="strict"|"unordered"|"subset"|"superset", tool_args_match_mode=)
topic::langchain::langsmith::evaluator::trajectory-judge     # create_trajectory_llm_as_judge(TRAJECTORY_ACCURACY_PROMPT[_WITH_REFERENCE]): a judge reads the whole tool path
topic::langchain::langsmith::evaluator::rubric-design        # judge prompts need an explicit rubric, a bounded scale, and a reasoning field — "rate 1–10" produces noise
topic::langchain::langsmith::evaluator::judge-validation     # validate a judge against human annotations before trusting it; an unvalidated judge is an opinion with a number on it
topic::langchain::langsmith::evaluator::align                # Align Evaluator: label examples in an annotation queue, test the judge prompt against the labels, refine until they agree
topic::langchain::langsmith::evaluator::few-shot-corrections # few-shot corrections: human corrections of a judge's scores become few-shot examples in its prompt
topic::langchain::langsmith::evaluator::decision-model       # decision-model evaluators: typed questions answered by a decision model instead of a free-form judge (UI and API)
topic::langchain::langsmith::evaluator::tuned                # LangChain Tuned Evaluators: prebuilt judges tuned on labeled data, e.g. Perceived Error
topic::langchain::langsmith::evaluator::composite            # composite evaluators: weighted average or sum of other feedback keys into one score
topic::langchain::langsmith::evaluator::chained              # chained evaluators: run only on runs that already have a given feedback key (filter feedback.<key>:*)
topic::langchain::langsmith::evaluator::templates            # evaluator templates: Security, Safety, Quality, Conversation, Trajectory, Image, Voice
topic::langchain::langsmith::evaluator::summary              # summary evaluators score the *experiment*, not each example — precision/recall/F1 and pass rates live here
topic::langchain::langsmith::evaluator::pairwise             # pairwise: `evaluate(("exp-1", "exp-2"), evaluators=…, randomize_order=True)` — a judge picks the better output
topic::langchain::langsmith::evaluator::rag-metrics          # RAG-specific metrics: retrieval relevance, faithfulness/groundedness, answer correctness — score retrieval and generation separately
topic::langchain::langsmith::evaluator::trajectory           # agent trajectory evaluators score the *path* (tools chosen, order, loops), not only the final answer
topic::langchain::langsmith::evaluator::multiple             # attach several evaluators per experiment; one score per dimension beats one blended number nobody can act on
topic::langchain::langsmith::evaluator::feedback-key         # an evaluator's return key becomes a feedback key — keep names stable or historical charts break
topic::langchain::langsmith::evaluator::cheap-model          # judges can use a cheaper model than the system under test, but re-validate agreement when you downgrade
topic::langchain::langsmith::evaluator::spend-limits         # evaluator spend limits and sampling per attachment keep online judging costs bounded
```

Online evaluation and automations:

```
topic::langchain::langsmith::online::concept              # online evaluation: run evaluators against live production traces instead of a curated dataset
topic::langchain::langsmith::online::rules                # automation rule = item type (runs or threads) + filter + sampling rate + actions; backfill applies it to past runs
topic::langchain::langsmith::online::actions              # rule actions: add to an annotation queue, add to a dataset, trigger a webhook, extend data retention
topic::langchain::langsmith::online::evaluator-attach     # online evaluators: attach a workspace evaluator to an agent environment with a sampling rate and filter
topic::langchain::langsmith::online::thread-evaluators    # multi-turn online evaluators score whole threads once they have been idle for a set time
topic::langchain::langsmith::online::sampling             # sample a percentage rather than evaluating everything — online judging costs a model call per trace
topic::langchain::langsmith::online::filters              # scope rules with the same filters as the UI (errors only, one tenant, one prompt version)
topic::langchain::langsmith::online::no-reference         # production has no reference outputs, so online evaluators must be reference-free by construction
topic::langchain::langsmith::online::auto-dataset         # a rule that funnels thumbs-down traces into a dataset grows your regression suite without anyone remembering to
topic::langchain::langsmith::online::webhook              # webhook actions push matching traces (with a deep link) to your own systems — incident tooling, Slack, a data pipeline
topic::langchain::langsmith::online::guardrail-vs-monitor # online eval observes after the fact; it is monitoring, not a guardrail — blocking bad output needs an inline check
```

---

## LangSmith — Prompts, Context Hub, SDK, and Integrations

Prompt management and the Hub:

```
topic::langchain::langsmith::prompt::concept         # prompts as first-class versioned objects, stored outside the codebase so they can change without a deploy
topic::langchain::langsmith::prompt::push-pull       # `client.push_prompt("name", object=…)` and `client.pull_prompt("name:commit")` — the write and read halves
topic::langchain::langsmith::prompt::commits         # every push creates an immutable commit with a hash; pulling by hash is what makes a prompt version reproducible
topic::langchain::langsmith::prompt::tags            # commit tags move between commits — pull by tag to promote a prompt without a code change
topic::langchain::langsmith::prompt::environments    # prompt environments: reserved tags staging and production with Promote and Roll back in the UI
topic::langchain::langsmith::prompt::owners          # prompt owners: "Owners only" mode and the prompts:tag permission restrict who can promote
topic::langchain::langsmith::prompt::pin-in-prod     # pin production to a commit hash or a controlled tag; pulling `latest` means anyone can deploy to prod by clicking save
topic::langchain::langsmith::prompt::include-model   # `include_model=True` returns the prompt bound to its saved model configuration, not just the text
topic::langchain::langsmith::prompt::structured      # StructuredPrompt: a prompt that carries its output schema, so pulling it yields structured output
topic::langchain::langsmith::prompt::template-format # chat vs completion prompts; f-string vs mustache templates; tools and model configurations stored with the prompt
topic::langchain::langsmith::prompt::sdk-cache       # SDK prompt cache (on by default): pulled prompts cached and refreshed in the background; offline mode via export
topic::langchain::langsmith::prompt::webhooks        # webhook on prompt commit: trigger CI or sync the prompt to GitHub when it changes
topic::langchain::langsmith::prompt::hub             # the public Prompt Hub hosts shared prompts as `owner/prompt`; private prompts live in your workspace (Prompt & Context Hub)
topic::langchain::langsmith::prompt::canvas          # prompt canvas: AI-assisted rewriting of a prompt with quick actions; a Diff toggle compares commits
topic::langchain::langsmith::prompt::metadata-link   # record the prompt commit in run metadata, so any trace can be traced back to the exact prompt that produced it
topic::langchain::langsmith::prompt::tradeoff        # the tradeoff: prompt-as-config enables fast iteration but moves behavior outside code review — compensate with evals on merge
```

Context Hub:

```
topic::langchain::langsmith::contexthub::concept     # Context Hub: versioned repositories of agent context — instructions and skills — managed like prompts
topic::langchain::langsmith::contexthub::agent-repos # agent repos: AGENTS.md and tools.json for an agent, committed and promoted to environments
topic::langchain::langsmith::contexthub::skill-repos # skill repos: SKILL.md folders shared across agents and linked into agent repos
topic::langchain::langsmith::contexthub::sdk         # push, pull, list, and delete repos from the SDK; commit webhooks like prompts
topic::langchain::langsmith::contexthub::vs-store    # Context Hub (versioned, human-reviewed context) vs a runtime store backend (data the agent writes itself)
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

SDK, CLI, and API:

```
topic::langchain::langsmith::sdk::client       # `Client()` — the SDK entry point; reads env vars by default, accepts explicit api_key/api_url for multi-tenant scripts
topic::langchain::langsmith::sdk::v2-resources # SmithDB-era SDK: client.runs.query(), client.runs.retrieve(), client.threads.query(), client.datasets.experiment_runs.query()
topic::langchain::langsmith::sdk::pagination   # list endpoints return generators/pages; large exports need pagination and `limit`, not one giant request
topic::langchain::langsmith::sdk::datasets-api # dataset CRUD from code: create, list, upload examples, read at a version — how datasets get built in a pipeline
topic::langchain::langsmith::sdk::feedback-api # feedback CRUD from code — the integration point for your own review UI or a batch scoring job
topic::langchain::langsmith::sdk::rest-api     # a documented REST API sits under the SDKs; use it from languages without an official client
topic::langchain::langsmith::sdk::js-sdk       # the JS/TS SDK mirrors Python: `traceable()`, `wrapOpenAI()`, `Client`, `evaluate()`; Go and Java/Kotlin SDKs exist too
topic::langchain::langsmith::sdk::bulk-export  # bulk export ships runs to S3-compatible storage (Parquet), once or on a schedule, for warehouse-side analysis
topic::langchain::langsmith::sdk::rate-limits  # the ingest API is rate-limited per workspace; the SDK batches and retries, but bursty jobs still need concurrency limits
topic::langchain::langsmith::sdk::cli          # LangSmith CLI (`langsmith`, package langchain-langsmith-cli): trace, thread, dataset, experiment, insights, sandbox commands; --format json
topic::langchain::langsmith::sdk::remote-mcp   # LangSmith Remote MCP: hosted OAuth MCP server exposing threads, runs, prompts, datasets, experiments to coding agents
topic::langchain::langsmith::sdk::chat         # LangSmith Chat (formerly Polly): the in-app assistant on trace, thread, experiment, and evaluator pages
topic::langchain::langsmith::sdk::skills       # LangSmith skills (langchain-skills plugin): skills that teach coding agents to use LangSmith
topic::langchain::langsmith::sdk::custom-apps  # Custom Apps: small internal apps built inside LangSmith over its data
```

OpenTelemetry and integrations:

```
topic::langchain::langsmith::integration::langchain          # LangChain integration is automatic via callbacks — every Runnable, tool, and retriever becomes a run
topic::langchain::langsmith::integration::langgraph          # LangGraph traces nodes, edges, and tool calls; graph structure is legible in the trace tree
topic::langchain::langsmith::integration::langgraph-platform # Agent Server deployments (formerly LangGraph Platform) trace to LangSmith by default, linking deploys, threads, and runs
topic::langchain::langsmith::integration::otel-ingest        # LangSmith accepts OTLP spans (Langsmith-Agent-Id / Langsmith-Agent-Environment headers) — instrument vendor-neutrally, land in LangSmith
topic::langchain::langsmith::integration::otel-export        # LangSmith traces can also be emitted to your own OTel collector, so LLM spans join existing APM dashboards
topic::langchain::langsmith::integration::otel-semconv       # attribute mapping from GenAI semantic conventions, OpenInference, Traceloop, Logfire; mismatched names render as opaque spans
topic::langchain::langsmith::integration::vercel-ai          # the Vercel AI SDK: wrapAISDK (langsmith/experimental/vercel) is the primary path, the OTel exporter the older one
topic::langchain::langsmith::integration::openai-agents      # agent frameworks (OpenAI Agents SDK, Claude Agent SDK, Google ADK, CrewAI, PydanticAI, Strands) integrate through wrappers or OTel
topic::langchain::langsmith::integration::mcp-voice          # MCP server tracing and voice agents (OpenAI Realtime, Gemini Live, LiveKit, Pipecat)
topic::langchain::langsmith::integration::ci                 # CI integration: run evaluations as tests and publish experiment links on the pull request
topic::langchain::langsmith::integration::choose-path        # pick one instrumentation path per service (native SDK *or* OTel) — mixing them produces split, half-populated traces
```

---

## LangSmith — Engine, Fleet, and Sandboxes

Engine:

```
topic::langchain::langsmith::engine::concept         # LangSmith Engine (beta, May 2026): "the agent for agent engineering" — watches traces against goals and proposes fixes
topic::langchain::langsmith::engine::goals           # goals: what the agent should achieve, with metrics Engine tracks over production traces
topic::langchain::langsmith::engine::recommendations # recommendations: a diagnosis, evidence traces, and a fix opened as a pull request in a connected GitHub or GitLab repo
topic::langchain::langsmith::engine::fix-validation  # fix validation: replay the failing traces against the proposed change before you merge
topic::langchain::langsmith::engine::red-teaming     # red teaming: Engine probes the agent with adversarial inputs and reports what got through
topic::langchain::langsmith::engine::assertions      # proposed dataset examples and assertions turn a found failure into a regression test
topic::langchain::langsmith::engine::notifications   # notifications to Slack, Jira, or webhooks when Engine finds or fixes something
```

Fleet:

```
topic::langchain::langsmith::fleet::concept            # Fleet (formerly Agent Builder, renamed Mar 2026): no-code agents for teams, built by describing them in chat
topic::langchain::langsmith::fleet::templates          # templates and skills to start an agent; tools from integrations, remote MCP servers, Arcade
topic::langchain::langsmith::fleet::channels-schedules # channels (Slack, Gmail, Microsoft Teams) and schedules trigger Fleet agents
topic::langchain::langsmith::fleet::identity           # agent identity: the agent's own credentials or each user's, with access and oversight controls
topic::langchain::langsmith::fleet::endpoints          # each Fleet agent is callable from code and over MCP and A2A; export to Managed Agents when it outgrows no-code
```

Sandboxes:

```
topic::langchain::langsmith::sandbox::concept    # LangSmith Sandboxes (GA May 2026): hosted isolated environments where agents run code; the LangSmithSandbox backend of Deep Agents
topic::langchain::langsmith::sandbox::auth-proxy # auth proxy: credentials injected into outbound requests by the platform, never stored inside the sandbox
topic::langchain::langsmith::sandbox::snapshots  # snapshots, volumes, mounts, and service URLs: start from a prepared image and expose a running service
```

---

## LangSmith — Hosting, Governance, and Pitfalls

Hosting and data governance:

```
topic::langchain::langsmith::deploy::cloud                # SaaS at smith.langchain.com — the default; nothing to operate, data lives in LangChain's cloud
topic::langchain::langsmith::deploy::eu-region            # cloud regions: GCP US (default), EU, APAC, AWS US, Azure US — separate endpoints; data does not move between regions
topic::langchain::langsmith::deploy::byoc                 # BYOC: LangSmith runs in your own AWS, Azure, or GCP account, operated by LangChain
topic::langchain::langsmith::deploy::self-hosted          # self-hosted (Kubernetes/Helm) on an enterprise license — for regulated and air-gapped environments
topic::langchain::langsmith::deploy::dependencies         # self-hosted needs Postgres, Redis, blob storage, and SmithDB (replacing ClickHouse); running it is real operational work
topic::langchain::langsmith::deploy::private-connectivity # private connectivity: PrivateLink, Private Service Connect, Azure Private Link, IP allowlists
topic::langchain::langsmith::deploy::retention            # retention: base (14 days) vs extended (180 days on Cloud, 400 on BYOC/self-hosted), set per agent environment
topic::langchain::langsmith::deploy::retention-upgrade    # traces auto-upgrade to extended retention when they get API feedback, an online evaluator, a rule, or an experiment
topic::langchain::langsmith::deploy::retention-strategy   # keep everything briefly, keep curated datasets and feedback forever — datasets are the durable asset, raw traces are not
topic::langchain::langsmith::deploy::hide-io              # `hide_inputs` / `hide_outputs` on the Client, or LANGSMITH_HIDE_INPUTS / _OUTPUTS / _METADATA — redact before data leaves the process
topic::langchain::langsmith::deploy::anonymizer           # create_anonymizer / create_secret_anonymizer and LangSmithSecret: strip PII and secrets field by field
topic::langchain::langsmith::deploy::pii-risk             # traces contain raw user text by construction — treat a tracing project as a data store subject to your PII policy
topic::langchain::langsmith::deploy::compliance           # SOC 2 and enterprise compliance posture; self-hosting is the answer when data cannot leave your boundary at all
topic::langchain::langsmith::deploy::usage-limits         # usage limits per workspace, agent environment, and user; workspace and evaluator spend limits
topic::langchain::langsmith::deploy::pricing-model        # plans Developer, Plus, Enterprise; traces billed as base plus extended-retention upgrades; LSU units since Oct 2026
```

Gateways:

```
topic::langchain::langsmith::gateway::llm           # LLM Gateway (beta): one endpoint in OpenAI and Anthropic formats in front of many model providers
topic::langchain::langsmith::gateway::llm-policies  # LLM Gateway policies: spend and rate limits, model access, model fallbacks, header-based and data policies
topic::langchain::langsmith::gateway::tool          # Tool Gateway (beta): governed access to MCP servers and tool kits through connected accounts and profiles
topic::langchain::langsmith::gateway::tool-policies # Tool Gateway policies: block a tool or require approval; every call audited
```

Pitfalls and anti-patterns — the mistakes that make traces vanish or evaluations lie:

```
topic::langchain::langsmith::pitfall::no-traces             # nothing appears: tracing flag unset, wrong/missing API key, or the endpoint pointed at the wrong region — check in that order
topic::langchain::langsmith::pitfall::wrong-project         # wrong destination: an unknown project name silently creates a new agent; an unknown or archived agent id is rejected
topic::langchain::langsmith::pitfall::mixed-destinations    # LANGSMITH_PROJECT set alongside the agent variables: calls that name no destination in code are not traced
topic::langchain::langsmith::pitfall::serverless-loss       # background submission plus a process that exits immediately (Lambda, cron, tests) drops the last traces — flush explicitly
topic::langchain::langsmith::pitfall::pending-runs          # runs stuck in `pending` mean the end event never arrived: a crash, a killed container, or an unflushed buffer
topic::langchain::langsmith::pitfall::thread-key-gaps       # thread key only on the root run: thread cost and token totals silently miss the child runs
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

Decks for this stack cluster at `bloom::remember` (which message class carries a tool result, which env var enables
tracing) and `bloom::understand` (why `create_agent` returns a LangGraph graph), because both surfaces are API-shaped and
easy to quiz. The practitioner gap is at `bloom::apply` — add middleware that summarizes long conversations and caps
tool calls, give a tool access to the user id through `ToolRuntime`, instrument a non-LangChain service so its trace is
readable, turn a production complaint into a dataset example, wire an evaluation gate into CI — and at
`bloom::analyze`: an agent loops on one tool (a missing limit, a bad tool description, or a middleware that resets
state?), a waterfall shows a serial retrieval call eating the latency budget, traces stop arriving from a Lambda, a
thread's cost total misses the subagent runs. The most commonly shallow areas are middleware order and hooks
(engineers know the built-ins but cannot predict which `after_model` runs first or when `jump_to` skips the tools) and
evaluation validity (an LLM judge nobody aligned with human labels, or a two-point gain on twenty examples called a
win). `bloom::evaluate` lives wherever the decision is a trade-off: `ToolStrategy` vs `ProviderStrategy`, 2-step vs
agentic RAG, a code evaluator vs an LLM judge, online evaluators vs Insights for a production question, sampling rate
and retention, whether prompts belong in the Hub or the repo, and whether to couple to LangSmith's SDK or stay
OTel-portable.

| Level               | Example card type                                                                                                          |
|---------------------|----------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which six hooks can a LangChain `AgentMiddleware` implement?                                                               |
| `bloom::understand` | Why does a dataset version tag matter when comparing two LangSmith experiments run a month apart?                          |
| `bloom::apply`      | Write a `create_agent` call that pauses for approval before `send_email` and summarizes the conversation past 4,000 tokens |
| `bloom::analyze`    | Traces from a Lambda handler arrive in LangSmith for some invocations and not others. Diagnose the mechanism and fix it    |
| `bloom::evaluate`   | Support wants to know why users abandon chats. Choose between an online LLM-judge evaluator and Insights, and justify it   |
