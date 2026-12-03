# FastMCP Tag Taxonomy

Tag taxonomy for FastMCP — the Pythonic framework for building Model Context
Protocol servers and clients. Follows the `topic::domain::subdomain` convention
from `ANKI_SYSTEM.md`.

**Root:** `topic::fastmcp` — all FastMCP knowledge lives under this single root. Search with `tag:topic::fastmcp*` to
find every card in the ecosystem.

**Scope:** Covers the FastMCP framework itself (Python): the `FastMCP` server object and its lifecycle, the `@tool` /
`@resource` / `@prompt` decorators, schema generation from type hints and docstrings, tool transformation, the
`Context` object and the server-initiated interactions it unlocks (sampling, elicitation, progress, logging),
transports and ASGI deployment, authentication providers, middleware, server composition and proxying, generating
servers from OpenAPI and FastAPI, the client library and its in-memory testing transport, the `fastmcp` CLI and
`fastmcp.json`, and the pitfalls that break a server in production. **The MCP protocol itself is not in this file** —
see `claude-ai.md` in Related files. MCP is the integration surface between LLM hosts and internal systems, so the
choices FastMCP forces (tool versus resource, docstrings that shape model behaviour, statelessness behind a load
balancer, auth) are API-design decisions.

**Version:** This taxonomy targets **FastMCP 2.x** (`jlowin/fastmcp`, `pip install fastmcp`). FastMCP **1.0 was
donated to the official MCP Python SDK** and still ships there as `mcp.server.fastmcp` — that copy has only the server
decorators, none of the v2 client, auth, middleware, proxying, or OpenAPI features. Material that imports `from
mcp.server.fastmcp import FastMCP` is v1; v2 is `from fastmcp import FastMCP`. The project moves fast and pre-2.0
material is frequently stale — SSE is legacy in favour of Streamable HTTP, and the auth provider API has been
reorganised more than once.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. Tools, the client, and auth each
justify a third level; most areas stay at two.

**Related files:**

- `claude-ai.md` — `topic::claude::mcp::*` — owns the MCP protocol ("a resource is app-controlled data addressed by a URI" is there; "`@mcp.resource("data://{key}")` turns URI segments into parameters" is here); if a fact would still be true in a TypeScript server it belongs there; search both with `tag:topic::fastmcp* or tag:topic::claude::mcp*`

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [The Server Object](#the-server-object)
- [Tools](#tools)
- [Schemas and Type Handling](#schemas-and-type-handling)
- [Tool Transformation](#tool-transformation)
- [Resources and Templates](#resources-and-templates)
- [Prompts](#prompts)
- [The Context Object](#the-context-object)
- [Server-Initiated Interaction](#server-initiated-interaction)
- [Transports](#transports)
- [ASGI Integration and Deployment](#asgi-integration-and-deployment)
- [Authentication and Authorization](#authentication-and-authorization)
- [Middleware](#middleware)
- [Server Composition](#server-composition)
- [Proxying](#proxying)
- [Generating Servers from OpenAPI and FastAPI](#generating-servers-from-openapi-and-fastapi)
- [The Client Library](#the-client-library)
- [Testing](#testing)
- [CLI and Configuration](#cli-and-configuration)
- [Pitfalls and Anti-Patterns](#pitfalls-and-anti-patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

The mental model layer. Cards here answer "what is FastMCP" and "why is it shaped this way."

```
topic::fastmcp::concepts::what-is           # FastMCP: Python framework for building MCP servers and clients; decorator-driven, batteries included
topic::fastmcp::concepts::v1-vs-v2          # v1 was donated to the official MCP SDK (`mcp.server.fastmcp`); v2 (`fastmcp`) is the actively developed superset
topic::fastmcp::concepts::v2-additions      # v2 adds what v1 lacks: a client library, auth, middleware, composition, proxying, OpenAPI generation, CLI, deployment
topic::fastmcp::concepts::vs-raw-sdk        # vs the raw MCP SDK: FastMCP hides JSON-RPC framing, schema authoring, and session plumbing behind decorators
topic::fastmcp::concepts::decorator-model   # the core idea: a decorated Python function *is* the MCP component; no separate schema file to keep in sync
topic::fastmcp::concepts::schema-from-types # signatures and docstrings compile to JSON Schema automatically — the type hint is the contract
topic::fastmcp::concepts::three-primitives  # FastMCP exposes MCP's three primitives as three decorators: @tool, @resource, @prompt
topic::fastmcp::concepts::server-and-client # symmetric library: the same package builds servers *and* consumes them, which is what makes testing cheap
topic::fastmcp::concepts::docstring-is-api  # the docstring is read by the model, not by humans first — prompt engineering happens in your source code
topic::fastmcp::concepts::async-first       # built on async Python and ASGI; sync functions are supported but the runtime is async underneath
topic::fastmcp::concepts::pydantic          # Pydantic underpins validation and serialisation on both sides of every call
topic::fastmcp::concepts::when-to-use       # use MCP when a *host application* should discover your capability; a plain REST API is still right for code-to-code calls
```

---

## The Server Object

```
topic::fastmcp::server::instantiate      # `mcp = FastMCP(name="My Server")` — the single object every component attaches to
topic::fastmcp::server::instructions     # `instructions=` — server-level guidance shown to the client/model; the place to explain how your tools fit together
topic::fastmcp::server::run              # `mcp.run()` — blocking entry point; defaults to the STDIO transport
topic::fastmcp::server::main-guard       # keep `mcp.run()` inside `if __name__ == "__main__":` so imports (and the CLI) don't start a server
topic::fastmcp::server::run-async        # `run_async()` — for embedding the server in an existing event loop
topic::fastmcp::server::add-programmatic # `add_tool` / `add_resource` / `add_prompt` — register components at runtime instead of by decorator
topic::fastmcp::server::lifespan         # lifespan handler: async context manager for startup/shutdown (DB pools, clients) shared by every request
topic::fastmcp::server::dependencies     # declare runtime dependencies on the server so the CLI and config can provision an environment
topic::fastmcp::server::tags             # `tags=` on any component: freeform labels used for filtering and for grouping in composed servers
topic::fastmcp::server::tag-filtering    # `include_tags` / `exclude_tags` on the server — expose different tool subsets to different audiences from one code-base
topic::fastmcp::server::enable-disable   # components can be disabled (`enabled=False`) or toggled at runtime — hide a tool without deleting it
topic::fastmcp::server::list-changed     # enabling/disabling emits a list-changed notification so connected clients refresh their view
topic::fastmcp::server::custom-route     # `@mcp.custom_route("/health", methods=["GET"])` — plain HTTP endpoints alongside MCP, e.g. for load-balancer probes
topic::fastmcp::server::mask-errors      # `mask_error_details=True` — return generic errors to clients so internals never leak through a tool failure
```

---

## Tools

```
topic::fastmcp::tools::decorator                # `@mcp.tool` — turn a function into a model-callable tool; works bare or with arguments
topic::fastmcp::tools::naming                   # tool name defaults to the function name; override with `name=` — this string is what the model reasons about
topic::fastmcp::tools::description              # description comes from the docstring unless `description=` overrides it; both are sent to the model
topic::fastmcp::tools::async                    # async tools are first-class — use them for any I/O so one slow call doesn't stall the server
topic::fastmcp::tools::return-values            # return anything serialisable: str, dict, Pydantic model, dataclass, list — FastMCP handles the content encoding
topic::fastmcp::tools::structured-output        # structured results: modern MCP returns both human-readable content and a machine-readable structured payload
topic::fastmcp::tools::output-schema            # `output_schema=` declares the result shape so clients can validate and destructure it
topic::fastmcp::tools::media-types              # `Image`, `Audio`, and `File` helpers wrap binary returns with the right MIME handling
topic::fastmcp::tools::tool-result              # `ToolResult` — return content and structured data explicitly when the automatic mapping isn't what you want
topic::fastmcp::tools::error                    # raise `ToolError` to send a deliberate, client-visible failure message; other exceptions are masked when configured
topic::fastmcp::tools::annotations              # tool annotations (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`, `title`) — behavioural hints for the host UI
topic::fastmcp::tools::annotations-not-security # annotations are *hints*, not enforcement — a client may ignore them; never rely on them for safety
topic::fastmcp::tools::exclude-args             # `exclude_args=` hides a parameter from the model's schema while your code still receives it (e.g. injected ids)
topic::fastmcp::tools::from-function            # `Tool.from_function(...)` — build a tool object directly for dynamic registration
topic::fastmcp::tools::granularity              # design granularity: a few task-shaped tools beat a wrapper per REST endpoint; the model must choose among them
topic::fastmcp::tools::naming-clarity           # name and describe for a reader with no context — the model has no access to your code, only to the schema
```

---

## Schemas and Type Handling

```
topic::fastmcp::schema::from-hints        # parameter JSON Schema is derived from type hints; an unhinted parameter degrades to a permissive schema
topic::fastmcp::schema::docstring-args    # argument descriptions are parsed out of the docstring and attached to the schema properties
topic::fastmcp::schema::annotated-field   # `Annotated[int, Field(description=..., ge=1, le=100)]` — the idiomatic way to add constraints and docs to one arg
topic::fastmcp::schema::pydantic-models   # a Pydantic model parameter becomes a nested object schema; the standard way to accept structured input
topic::fastmcp::schema::optional-defaults # optional parameters and defaults map to non-required schema properties — defaults are visible to the model
topic::fastmcp::schema::literal-enum      # `Literal[...]` and `Enum` become schema enums, which constrain the model far better than a prose description
topic::fastmcp::schema::validation        # incoming arguments are validated before your function runs; a validation failure returns an error, not a crash
topic::fastmcp::schema::coercion          # JSON types are coerced to your annotations (str → datetime, UUID, Path) so handlers receive real Python objects
topic::fastmcp::schema::complex-types     # unions, lists, dicts, and nested models are supported; deeply nested schemas confuse models more than they help
topic::fastmcp::schema::constraints-guide # schema constraints are cheap guardrails: a range or enum prevents a class of bad calls before any code runs
```

---

## Tool Transformation

```
topic::fastmcp::transform::concept       # tool transformation: derive a new tool from an existing one without editing the original — adapt, don't fork
topic::fastmcp::transform::from-tool     # `Tool.from_tool(base, name=…, description=…, transform_args=…)` — the entry point
topic::fastmcp::transform::arg-transform # `ArgTransform` renames an argument, rewrites its description, gives it a default, or hides it entirely
topic::fastmcp::transform::hide-args     # hiding an argument (with a fixed value supplied by you) shrinks the model's decision surface and locks down inputs
topic::fastmcp::transform::forward       # `forward()` inside a custom transform function calls the parent tool with the transformed arguments
topic::fastmcp::transform::forward-raw   # `forward_raw()` bypasses the transformation and calls the parent with its original argument names
topic::fastmcp::transform::use-cases     # use cases: simplify a generated OpenAPI tool, hard-code a tenant id, or rewrite a vague description for the model
topic::fastmcp::transform::vs-wrapper    # transformation vs hand-writing a wrapper: transformation keeps one source of truth and survives upstream changes
```

---

## Resources and Templates

```
topic::fastmcp::resources::decorator       # `@mcp.resource("uri://path")` — expose read-only data addressed by a URI
topic::fastmcp::resources::uri-scheme      # you choose the URI scheme (`data://`, `config://`, `file://`) — it is an identifier, not a network address
topic::fastmcp::resources::template        # templated resources: `@mcp.resource("users://{user_id}/profile")` turns URI segments into function parameters
topic::fastmcp::resources::wildcard        # a trailing wildcard segment captures a whole path, which is how file-tree style resources are exposed
topic::fastmcp::resources::mime-type       # `mime_type=` tells the client how to render the payload; dicts are serialised to JSON by default
topic::fastmcp::resources::return-types    # return str, bytes, or any JSON-serialisable object; large payloads are exactly what resources are for
topic::fastmcp::resources::lazy            # resource functions run on read, not at registration — listing a resource is cheap even if producing it is not
topic::fastmcp::resources::builtin-classes # prebuilt resource classes wrap files, directories, static text, and HTTP endpoints without writing a function
topic::fastmcp::resources::vs-tool         # resource vs tool: resources are app-controlled context the host chooses to load; tools are model-controlled actions
topic::fastmcp::resources::discovery-gap   # many hosts surface resources weakly or not at all — if the model must be able to *fetch* it, also expose a tool
```

---

## Prompts

```
topic::fastmcp::prompts::decorator       # `@mcp.prompt` — expose a reusable, parameterised prompt template the user can invoke
topic::fastmcp::prompts::arguments       # prompt parameters become declared arguments the host collects from the user before rendering
topic::fastmcp::prompts::return-types    # return a string, a single message, or a list of messages to seed a multi-turn conversation
topic::fastmcp::prompts::message-helper  # message helpers set the role explicitly when a bare string's default role isn't what you want
topic::fastmcp::prompts::user-controlled # prompts are *user*-controlled: they appear as slash commands or menu entries, not as something the model triggers
topic::fastmcp::prompts::use-cases       # use cases: canned review/summarise workflows, and encoding house style so users don't retype it
```

---

## The Context Object

```
topic::fastmcp::context::injection            # add a `ctx: Context` parameter and FastMCP injects it — it never appears in the tool's public schema
topic::fastmcp::context::available-everywhere # tools, resources, and prompts can all take a Context; it is the handle to the active session
topic::fastmcp::context::get-context          # `get_context()` reaches the active context from a helper function that isn't itself decorated
topic::fastmcp::context::request-metadata     # the context exposes request id, client id, and session id — the join keys for correlating your logs with a session
topic::fastmcp::context::state                # per-request state (`get_state`/`set_state`) passes data from middleware into a tool without global variables
topic::fastmcp::context::read-resource        # `ctx.read_resource(uri)` lets a tool consume the server's own resources instead of duplicating the loading logic
topic::fastmcp::context::server-access        # the context exposes the `FastMCP` instance, which is how a tool reaches server-level configuration
topic::fastmcp::context::http-request         # in HTTP deployments the underlying request (headers, auth) is reachable — the bridge to per-user behaviour
```

---

## Server-Initiated Interaction

The capabilities that make MCP bidirectional: the server calls back into the client mid-request.

```
topic::fastmcp::interact::logging              # `ctx.debug/info/warning/error` sends structured log messages to the client instead of into a local logfile
topic::fastmcp::interact::progress             # `ctx.report_progress(progress, total)` drives a progress bar in the host for a long-running tool
topic::fastmcp::interact::sampling             # `ctx.sample(...)` asks the *client* to run an LLM completion — the server gets model access without holding an API key
topic::fastmcp::interact::sampling-params      # `ctx.sample` takes messages, a system prompt, and model preferences — you request a class of model, not a specific one
topic::fastmcp::interact::sampling-support     # sampling requires client support and a registered handler — always degrade gracefully when it is unavailable
topic::fastmcp::interact::elicitation          # `ctx.elicit(message, response_type)` pauses mid-tool to ask the user for structured input, then resumes
topic::fastmcp::interact::elicitation-response # elicitation returns accept/decline/cancel — handle all three, because "the user said no" is a normal outcome
topic::fastmcp::interact::elicitation-uses     # use elicitation for confirmation of a destructive action or a missing parameter, not as a general input channel
topic::fastmcp::interact::roots-access         # reading the client's roots from the context, and supplying them from a FastMCP client — the API around the protocol's boundary
topic::fastmcp::interact::stdio-only-caveat    # these callbacks need a session; stateless HTTP deployments cannot support server-initiated requests
```

---

## Transports

```
topic::fastmcp::transport::stdio         # STDIO: the default; the host launches your server as a subprocess and speaks JSON-RPC over stdin/stdout
topic::fastmcp::transport::stdio-when    # STDIO fits local, single-user, desktop-host integrations — no ports, no auth, lifecycle owned by the host
topic::fastmcp::transport::http          # Streamable HTTP: `mcp.run(transport="http")` — the current standard for remote and multi-client servers
topic::fastmcp::transport::http-path     # HTTP servers expose a single MCP endpoint path (default `/mcp`); host, port, and path are configurable
topic::fastmcp::transport::sse-legacy    # SSE is the legacy HTTP transport, kept for old clients — use Streamable HTTP for anything new
topic::fastmcp::transport::stateless     # `stateless_http=True` drops per-session state so any replica can serve any request — the price is losing session features
topic::fastmcp::transport::session       # stateful HTTP keeps a session id across requests, which is what sampling, elicitation, and progress need
topic::fastmcp::transport::selection     # choosing: STDIO for local single-user, stateful HTTP for interactive remote, stateless HTTP for scale-out and serverless
topic::fastmcp::transport::stdout-sacred # under STDIO, stdout *is* the protocol channel — a stray `print()` corrupts the stream; log to stderr instead
```

---

## ASGI Integration and Deployment

```
topic::fastmcp::deploy::http-app        # `mcp.http_app()` returns a Starlette ASGI app — the seam for mounting MCP inside an existing service
topic::fastmcp::deploy::uvicorn         # run the ASGI app under uvicorn like any other Python web app: workers, reloads, and signals behave normally
topic::fastmcp::deploy::mount-fastapi   # mounting into FastAPI/Starlette puts MCP on a sub-path beside your REST API, sharing middleware and TLS termination
topic::fastmcp::deploy::lifespan-wiring # when mounting, the MCP app's lifespan must be passed to the parent app or sessions fail at runtime — the classic mounting bug
topic::fastmcp::deploy::path-prefix     # mounting under a prefix changes the client's endpoint URL; keep it in the server's published connection instructions
topic::fastmcp::deploy::docker          # containerising: bind `0.0.0.0`, expose the port, and prefer stateless HTTP unless you have sticky sessions
topic::fastmcp::deploy::scaling         # horizontal scaling needs either stateless HTTP or session affinity at the load balancer; there is no third option
topic::fastmcp::deploy::health-check    # expose a plain HTTP health route so orchestrators can probe the process without speaking MCP
topic::fastmcp::deploy::env-config      # `FASTMCP_*` environment variables configure host, port, log level, and error masking without touching code
topic::fastmcp::deploy::cloud           # FastMCP Cloud offers managed hosting for a repo; the trade is convenience against control over the runtime
topic::fastmcp::deploy::reverse-proxy   # behind a reverse proxy, forward the streaming response correctly and don't buffer — a buffering proxy breaks streaming
```

---

## Authentication and Authorization

```
topic::fastmcp::auth::why               # a remote MCP server is a public, model-callable API surface — unauthenticated deployment is the default mistake
topic::fastmcp::auth::param             # `FastMCP(auth=...)` installs an auth provider; all MCP requests then require a valid credential
topic::fastmcp::auth::token-verifier    # token verification: the server validates a bearer token it did not issue — the simplest useful posture
topic::fastmcp::auth::jwt               # JWT verification against a JWKS endpoint, issuer, and audience — the standard integration with an existing IdP
topic::fastmcp::auth::static-token      # static/dev tokens exist for local testing; treat any hard-coded token as a development-only shortcut
topic::fastmcp::auth::remote-oauth      # remote OAuth: the server points clients at an external authorization server and validates the tokens it issues
topic::fastmcp::auth::oauth-proxy       # OAuth Proxy bridges providers that lack Dynamic Client Registration (GitHub, Google, Azure) into MCP's OAuth flow
topic::fastmcp::auth::dcr               # Dynamic Client Registration lets an MCP client register itself; its absence is exactly what OAuth Proxy works around
topic::fastmcp::auth::full-oauth        # FastMCP can also act as the authorization server itself — the most control and the most responsibility
topic::fastmcp::auth::access-token      # the verified token and its claims are reachable inside a tool, which is how you key work to a real user
topic::fastmcp::auth::scopes            # required scopes gate individual components; scope checks are the difference between authentication and authorization
topic::fastmcp::auth::client-side       # on the client, pass a bearer token or use `auth="oauth"` to run the interactive flow and cache the result
topic::fastmcp::auth::token-passthrough # anti-pattern: forwarding the client's token to a downstream API unchanged — the confused-deputy hole in MCP deployments
topic::fastmcp::auth::least-privilege   # scope the server's own downstream credentials narrowly; a tool the model can call inherits whatever the server can do
```

---

## Middleware

```
topic::fastmcp::middleware::concept        # middleware wraps every MCP message, giving one place for cross-cutting behaviour instead of per-tool boilerplate
topic::fastmcp::middleware::hooks          # hooks target message classes: all messages, tool calls, resource reads, listing operations — override only what you need
topic::fastmcp::middleware::call-next      # each hook receives the context and a `call_next` continuation; the chain is an onion, exactly like ASGI middleware
topic::fastmcp::middleware::add            # `mcp.add_middleware(...)` registers it; registration order defines the nesting order of the onion
topic::fastmcp::middleware::builtin        # built-ins cover timing, logging, error handling, and rate limiting — read them before writing your own
topic::fastmcp::middleware::listing-filter # listing hooks can filter what a caller sees, which is how per-user or per-tenant tool visibility is implemented
topic::fastmcp::middleware::state-handoff  # middleware writes to per-request state; the tool reads it — the clean way to pass an authenticated identity inward
topic::fastmcp::middleware::use-cases      # use cases: audit logging every tool call, enforcing quotas, injecting tenant context, normalising errors
```

---

## Server Composition

```
topic::fastmcp::compose::why             # composition builds one server from several — split a large surface into modules without shipping many endpoints
topic::fastmcp::compose::mount           # `mcp.mount(sub_server, prefix="x")` — a live link; changes in the sub-server are visible immediately
topic::fastmcp::compose::import          # `import_server(...)` — a one-time static copy of components; later changes in the source are not picked up
topic::fastmcp::compose::mount-vs-import # mount for a living composition and dynamic sub-servers; import to snapshot components into a standalone build
topic::fastmcp::compose::prefixes        # a prefix namespaces mounted tool names and resource URIs, which is what keeps two sub-servers from colliding
topic::fastmcp::compose::no-prefix       # mounting without a prefix is allowed and is the usual cause of silent name collisions between modules
topic::fastmcp::compose::modularity      # one module per domain (billing, search, admin), composed at the top — the same instinct as routers in a web framework
topic::fastmcp::compose::context-sharing # a mounted sub-server participates in the parent's session, so context, auth, and middleware still apply
```

---

## Proxying

```
topic::fastmcp::proxy::concept            # `FastMCP.as_proxy(target)` — stand up a server that forwards every request to another MCP server
topic::fastmcp::proxy::transport-bridge   # the classic use: expose a remote HTTP server over local STDIO for a host that only speaks STDIO
topic::fastmcp::proxy::any-client         # the proxy target is anything the client library can reach: a URL, a config, a subprocess, or an in-process server
topic::fastmcp::proxy::add-behaviour      # a proxy is a normal server, so you can layer auth, middleware, and tool transformation over someone else's tools
topic::fastmcp::proxy::session-isolation  # proxies isolate sessions per client so concurrent callers don't share one upstream connection's state
topic::fastmcp::proxy::compose-with-proxy # mounting a proxy into a local server merges a remote surface into your own under a prefix
topic::fastmcp::proxy::latency            # every proxied call adds a network hop; proxy for capability and control, not for performance
```

---

## Generating Servers from OpenAPI and FastAPI

```
topic::fastmcp::openapi::from-spec        # `FastMCP.from_openapi(spec, client)` — generate an MCP server from an existing OpenAPI description
topic::fastmcp::openapi::from-fastapi     # `FastMCP.from_fastapi(app)` — turn a FastAPI application into an MCP server without restating its routes
topic::fastmcp::openapi::route-maps       # route maps decide what each endpoint becomes: a tool, a resource, a resource template, or nothing
topic::fastmcp::openapi::default-mapping  # by default endpoints become tools; mapping read-only GETs to resources usually matches MCP's intent better
topic::fastmcp::openapi::exclude          # excluding routes matters more than including them — an auto-generated server usually exposes far too much
topic::fastmcp::openapi::naming           # generated names come from operation ids and are often unreadable; rename them or the model will misuse them
topic::fastmcp::openapi::customise        # component and route callbacks let you rewrite descriptions, tags, and schemas as the server is built
topic::fastmcp::openapi::auth-passthrough # the supplied HTTP client carries credentials, so auth to the upstream API is configured once, not per tool
topic::fastmcp::openapi::curation-warning # generation is a starting point, not a product: 200 auto-generated tools is a worse interface than 8 curated ones
```

---

## The Client Library

```
topic::fastmcp::client::concept             # `Client` — the async client for talking to any MCP server; the same package that builds servers consumes them
topic::fastmcp::client::async-context       # used as an async context manager; the connection lifecycle is tied to the `async with` block
topic::fastmcp::client::transport-inference # the transport is inferred from what you pass: a URL, a script path, a config dict, or a `FastMCP` object
topic::fastmcp::client::in-memory           # passing a server instance connects in memory — no subprocess, no sockets; the foundation of fast tests
topic::fastmcp::client::call-tool           # `call_tool(name, arguments)` — invoke a tool and get a result object back
topic::fastmcp::client::result-data         # the result exposes both the raw content blocks and a deserialised `.data` view; prefer `.data` for typed access
topic::fastmcp::client::error-handling      # tool failures raise by default; `raise_on_error=False` returns the error result instead, which tests need
topic::fastmcp::client::discovery           # `list_tools`, `list_resources`, `list_prompts` — discovery is a protocol operation, not documentation you write
topic::fastmcp::client::read-resource       # `read_resource(uri)` and `get_prompt(name, args)` complete the client's coverage of the three primitives
topic::fastmcp::client::handlers            # client handlers implement the server's callbacks: sampling, elicitation, logging, progress, and roots
topic::fastmcp::client::sampling-handler    # without a sampling handler the client cannot answer `ctx.sample` — the server's LLM calls fail, not degrade silently
topic::fastmcp::client::auth                # client auth: a bearer token, or `auth="oauth"` to run the browser flow and cache tokens for later runs
topic::fastmcp::client::multi-server        # one client can front several servers from a config, with each server's components namespaced by prefix
topic::fastmcp::client::transports          # explicit transport classes exist when inference isn't enough: stdio for scripts, HTTP for remote, npx for Node servers
topic::fastmcp::client::as-agent-tool       # the client is how a non-host application (an agent, a script, a test) uses MCP servers as a plugin system
```

---

## Testing

```
topic::fastmcp::testing::in-memory      # test against `Client(mcp_server)` — direct in-memory transport, no process spawning, millisecond round trips
topic::fastmcp::testing::why-in-memory  # this is FastMCP's best feature for engineers: MCP servers become as testable as any other Python object
topic::fastmcp::testing::async-tests    # tests are async; use pytest with an async plugin and await the client calls like any coroutine
topic::fastmcp::testing::assert-schema  # assert on `list_tools` output — schema drift is a breaking API change for every connected model
topic::fastmcp::testing::assert-errors  # assert failure paths with `raise_on_error=False`, checking the error result rather than catching an exception
topic::fastmcp::testing::fixtures       # a session-scoped server fixture plus a per-test client keeps suites fast without leaking state between tests
topic::fastmcp::testing::mock-handlers  # supply stub sampling/elicitation handlers so tools that call back into the client are testable in isolation
topic::fastmcp::testing::integration    # keep a thin integration test over a real transport — in-memory tests never exercise serialisation or session setup
topic::fastmcp::testing::inspector      # the MCP Inspector gives an interactive browser UI for manual exploration when a test is not what you want
topic::fastmcp::testing::prompt-testing # the docstring is part of the contract: review description changes as carefully as signature changes
```

---

## CLI and Configuration

```
topic::fastmcp::cli::run            # `fastmcp run server.py` — run a server without writing an entry point; transport and options come from flags
topic::fastmcp::cli::dev            # `fastmcp dev` — run with the Inspector attached for interactive testing during development
topic::fastmcp::cli::install        # `fastmcp install claude-code|claude-desktop|cursor|mcp-json` — register the server with a host's config for you
topic::fastmcp::cli::mcp-json       # the `mcp-json` target prints the standard config block, which is what you paste into any host that has no installer
topic::fastmcp::cli::inspect        # `fastmcp inspect` reports a server's tools, resources, and prompts — a fast way to review the surface you are shipping
topic::fastmcp::cli::uv-integration # the CLI shells out to uv, so dependencies can be supplied per-run without a pre-built virtual environment
topic::fastmcp::cli::config-file    # `fastmcp.json` declares the server's source, environment, and deployment options in one committed file
topic::fastmcp::cli::config-benefit # a config file makes "how do I run this server" reproducible across machines and hosts instead of tribal knowledge
topic::fastmcp::cli::env-vars       # `FASTMCP_*` env vars override log level, host/port, and error masking — the CI and container configuration path
topic::fastmcp::cli::host-config    # host config blocks name a command, args, and env; a wrong interpreter path is the most common install failure
```

---

## Pitfalls and Anti-Patterns

```
topic::fastmcp::pitfall::stdout-print          # printing to stdout under STDIO corrupts the JSON-RPC stream and the host disconnects with a parse error
topic::fastmcp::pitfall::run-at-import         # calling `mcp.run()` at import time breaks the CLI, tests, and ASGI mounting — always guard it
topic::fastmcp::pitfall::missing-lifespan      # mounting `http_app()` without wiring its lifespan produces session errors that look like client bugs
topic::fastmcp::pitfall::too-many-tools        # exposing hundreds of tools floods the model's context and degrades selection accuracy — curate and filter by tags
topic::fastmcp::pitfall::vague-docstrings      # a vague docstring is a vague API: the model has only the name, description, and schema to decide with
topic::fastmcp::pitfall::blocking-io           # a synchronous blocking call inside an async server stalls the event loop and every concurrent session with it
topic::fastmcp::pitfall::huge-returns          # returning a megabyte of JSON from a tool burns the host's context window — return a summary plus a resource URI
topic::fastmcp::pitfall::leaky-errors          # unmasked exceptions leak stack traces, paths, and connection strings to whoever is talking to the server
topic::fastmcp::pitfall::no-auth-remote        # deploying an HTTP server without auth because "only our agent knows the URL" — it is a public API the moment it is reachable
topic::fastmcp::pitfall::token-passthrough     # forwarding client tokens downstream unchanged breaks the audit trail and enables confused-deputy attacks
topic::fastmcp::pitfall::destructive-unguarded # a destructive tool with no confirmation: annotations are hints, so gate it with elicitation or a dry-run parameter
topic::fastmcp::pitfall::prompt-injection      # tool output flows back into the model's context — untrusted content returned by a tool is an injection vector
topic::fastmcp::pitfall::stateful-behind-lb    # stateful HTTP behind a round-robin load balancer drops sessions on the second request; use stateless or sticky routing
topic::fastmcp::pitfall::sampling-assumed      # assuming `ctx.sample` works: many clients don't implement sampling, so a tool that requires it fails for most users
topic::fastmcp::pitfall::schema-breaking       # renaming a tool or tightening a parameter is a breaking change for every agent that learned the old shape
topic::fastmcp::pitfall::mount-collision       # mounting sub-servers without prefixes silently shadows same-named tools; the loser simply disappears
topic::fastmcp::pitfall::v1-v2-confusion       # mixing v1 (`mcp.server.fastmcp`) imports with v2 docs — features appear to be missing because you are on the other library
topic::fastmcp::pitfall::resource-only         # exposing data solely as a resource when the model needs to fetch it on demand; many hosts never load resources at all
```

---

## Bloom's Guidance

### Bloom's — the most common gap for FastMCP

FastMCP decks fill with `bloom::remember` cards (which decorator makes a tool? what
is the default transport?) because the API is small and quizzable. That is the
least valuable half — the decorators are easy and the docs are one search away. The
gap opens at `bloom::understand`: why schema derivation from type hints makes the
signature a published contract, why resources and tools are controlled by different
parties, and why stateless HTTP silently removes sampling and elicitation. It
widens at `bloom::apply`, which is where the actual work lives — mounting a server
into an existing FastAPI app with its lifespan wired, putting JWT auth in front of
a remote deployment, or converting a sprawling OpenAPI spec into a curated handful
of tools. `bloom::analyze` is the diagnosis skill: a host that disconnects on
startup, a tool the model never selects, sessions that die behind a load balancer.

The single most underrepresented idea is that **a tool's description is executable
interface design**. Engineers treat the docstring as documentation and the schema as
plumbing, when both are the entire basis on which a model decides whether, when, and
how to call the thing. A correct tool with a vague description is a broken tool.

`bloom::evaluate` shows up wherever MCP forces a real decision: tool versus resource,
STDIO versus stateful versus stateless HTTP, generated-from-OpenAPI versus
hand-curated, and how much authority to hand a model-callable interface at all.

| Level               | Example card type                                                                                                               |
|---------------------|---------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which decorator exposes model-callable behaviour, and what is the default transport?                                            |
| `bloom::understand` | Why does setting `stateless_http=True` break `ctx.sample` and `ctx.elicit`?                                                     |
| `bloom::apply`      | Mount an MCP server into an existing FastAPI app under `/mcp`, with the lifespan wired and a health route for the load balancer |
| `bloom::analyze`    | A host shows the server as failed immediately after launch, with a JSON parse error. Diagnose the cause                         |
| `bloom::evaluate`   | A 60-endpoint internal REST API needs an MCP surface. Choose between OpenAPI generation and hand-written tools; justify it      |

The `bloom::analyze` gap is sharpest across `transport::*`, `deploy::*`, and
`pitfall::*` — stdout corruption, missing lifespans, and lost sessions all have
mechanical explanations a recall-level deck cannot reach. The `bloom::evaluate` gap
peaks in `auth::*` and `openapi::*`, where the decisions are about authority and
interface surface rather than syntax.
