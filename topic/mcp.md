# Model Context Protocol Tag Taxonomy

Tag taxonomy for the Model Context Protocol (MCP), following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::mcp` — all Model Context Protocol knowledge lives under this single root.
Search with `tag:topic::mcp*` to find every card in the ecosystem.

**Scope:** The Model Context Protocol itself, independent of any vendor: its purpose and governance, the host, client,
and server architecture, the JSON-RPC base protocol and its message patterns, server features (tools, resources,
prompts) and client features (elicitation, sampling, roots), utilities, transports, the authorization profile,
security threats and controls, deployment and operations, SDKs and tooling, and the extensions and ecosystem around
it. One fact, one home: a fact that holds for any MCP host or server lives here; how a particular host or framework
uses MCP (Claude Code's `.mcp.json`, FastMCP's decorators, PydanticAI toolsets) lives in that product's file.

**Version:** MCP specification revision **2026-07-28**, the latest. Sources: `modelcontextprotocol.io` — the
2026-07-28 specification (changelog, base protocol, server and client features, transports, authorization, security
best practices), the extensions overview, governance and SEP guidelines, and the SDK page; checked 2026-12-03. The
2026-07-28 revision removed the initialize handshake, sessions, and `ping`, so material written for 2025 revisions is
often stale: put the revision in the Extra field of version-sensitive cards.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Every area stays at `topic::mcp::<area>::<leaf>`.

**Related files:**

- `claude-ai.md` — `topic::claude::*` owns how Claude products use MCP (Claude Code `code::mcp::*`, connectors, the
  Messages API MCP connector, Agent SDK in-process servers, Managed Agents vaults); this file keeps the protocol
- `fastmcp.md` — `topic::fastmcp::*` owns the FastMCP Python framework; if a fact would still be true in a TypeScript
  server it belongs here
- `pydantic-ai.md` — `topic::pydantic-ai::mcp::*` owns attaching MCP servers to PydanticAI agents; this file keeps the
  protocol those servers speak
- `oauth2.md` — `topic::oauth2::*` owns OAuth 2.1, PKCE, and OpenID Connect themselves; this file keeps MCP's
  authorization profile (Protected Resource Metadata, the resource parameter, client registration order)

---

## Table of Contents

- [Fundamentals](#fundamentals)
- [Architecture](#architecture)
- [Messages and Base Protocol](#messages-and-base-protocol)
- [Server Features](#server-features)
- [Client Features](#client-features)
- [Transports](#transports)
- [Authorization](#authorization)
- [Security](#security)
- [Deployment and Operations](#deployment-and-operations)
- [Building and Testing](#building-and-testing)
- [Extensions and Ecosystem](#extensions-and-ecosystem)
- [Bloom's Guidance](#blooms-guidance)

---

## Fundamentals

What MCP is for, how it compares, and how it is governed.

```
topic::mcp::fundamentals::concept             # open standard connecting AI applications to tools, data, and workflows; N×M integrations become N+M
topic::mcp::fundamentals::history             # introduced by Anthropic in November 2024; contributed to the Agentic AI Foundation (Linux Foundation) in December 2025
topic::mcp::fundamentals::interoperability    # one server works in any compliant host; vendor-neutral; value for tool builders, app builders, and users
topic::mcp::fundamentals::vs-alternatives     # MCP vs direct API or CLI calls vs vendor function calling vs agent-to-agent (A2A) protocols
topic::mcp::fundamentals::build-vs-reuse      # community servers for standard systems; custom servers for team-specific needs
topic::mcp::fundamentals::spec-versions       # date-stamped revisions 2024-11-05, 2025-03-26, 2025-06-18, 2025-11-25, 2026-07-28; what each changed
topic::mcp::fundamentals::deprecation-policy  # feature lifecycle Active → Deprecated → Removed; ≥12-month deprecation window
topic::mcp::fundamentals::governance          # a Series of LF Projects; lead maintainers, core maintainers, and maintainers form the steering group
topic::mcp::fundamentals::sep-process         # Specification Enhancement Proposals: Standards/Informational/Process/Extensions Track; sponsor; Core Maintainer vote; draft → final
```

---

## Architecture

```
topic::mcp::arch::participants         # host (the AI application), client (one per server connection, inside the host), server (exposes capabilities)
topic::mcp::arch::layers               # data layer (JSON-RPC messages, primitives, capabilities) vs transport layer (stdio, Streamable HTTP, auth headers)
topic::mcp::arch::interaction-flow     # end to end: user prompt → host → model picks a tool → client tools/call → server → result back to the model
topic::mcp::arch::capabilities         # ServerCapabilities (tools, resources, prompts, completions, logging), ClientCapabilities (elicitation, sampling, roots), extensions; -32021
topic::mcp::arch::schema               # TypeScript schema is authoritative; inputSchema/outputSchema default to JSON Schema 2020-12; resultType on every result
topic::mcp::arch::meta-field           # _meta keys: io.modelcontextprotocol/protocolVersion, clientCapabilities, clientInfo, logLevel; progressToken; traceparent
topic::mcp::arch::stateless-protocol   # 2026-07-28: no initialize handshake; protocolVersion and clientCapabilities ride in every request's _meta
topic::mcp::arch::server-discover      # server/discover RPC, required on servers: supported versions, capabilities, identity
topic::mcp::arch::version-negotiation  # protocolVersion in every request's _meta and header; server/discover lists supported versions; -32022 UnsupportedProtocolVersion
topic::mcp::arch::legacy-lifecycle     # before 2026-07-28: initialize → notifications/initialized → operation → shutdown; Mcp-Session-Id; ping
```

---

## Messages and Base Protocol

```
topic::mcp::protocol::json-rpc          # JSON-RPC 2.0: requests carry an id, results and errors answer them, notifications carry no id
topic::mcp::protocol::message-patterns  # request/response, multi round-trip, subscribe-and-notify; resultType complete vs input_required
topic::mcp::protocol::mrtr              # multi round-trip requests: InputRequiredResult with inputRequests, inputResponses, requestState; replaces server-to-client requests
topic::mcp::protocol::subscriptions     # subscriptions/listen long-lived stream; replaces the HTTP GET stream and resources/subscribe
topic::mcp::protocol::notifications     # one-way messages with no response: list-changed, progress, log messages
topic::mcp::protocol::progress          # _meta.progressToken opts in; notifications/progress with progress, total, message; progress must increase
topic::mcp::protocol::cancellation      # notifications/cancelled (requestId, reason) on stdio; on Streamable HTTP closing the response stream cancels
topic::mcp::protocol::pagination        # opaque cursor → nextCursor on tools/list, prompts/list, resources/list, resources/templates/list; bad cursor → -32602
topic::mcp::protocol::caching           # ttlMs and cacheScope (public/private) on list and read results
topic::mcp::protocol::error-handling    # protocol errors (JSON-RPC error) vs tool execution errors (result with isError: true) passed back to the model
topic::mcp::protocol::error-codes       # JSON-RPC -32700/-32600/-32601/-32602/-32603; MCP range -32020…-32099: HeaderMismatch, UnsupportedProtocolVersion; not found → -32602
```

---

## Server Features

The three server primitives and the server utilities.

```
topic::mcp::server::primitives          # tools (model-controlled), resources (application-controlled), prompts (user-controlled)
topic::mcp::server::when-to-use-each    # tool vs resource vs prompt: who decides to use it and whether it has side effects
topic::mcp::server::tools               # tools/list and tools/call; name, description, inputSchema, outputSchema, structuredContent
topic::mcp::server::tool-lifecycle      # tools/list (paginated, deterministic order) → model selects → user consent → tools/call → content or isError → list refresh
topic::mcp::server::tool-annotations    # readOnlyHint, destructiveHint, idempotentHint, openWorldHint; untrusted hints, not security controls
topic::mcp::server::content-types       # content blocks: text, image, audio, resource_link, embedded resource (type "resource"); annotations; JSON text fallback
topic::mcp::server::resources           # application-controlled content addressed by URI; resources/list, resources/read; mimeType
topic::mcp::server::resource-templates  # parameterised resources as URI templates (RFC 6570); resources/templates/list
topic::mcp::server::resource-catalogs   # expose catalogs (schemas, doc trees) as resources to cut exploration calls
topic::mcp::server::prompts             # user-controlled templates with arguments surfaced as commands; prompts/list, prompts/get
topic::mcp::server::completion          # completion/complete autocompletes prompt and resource-template arguments; ref/prompt, ref/resource; ≤100 values, hasMore
topic::mcp::server::logging             # notifications/message, RFC 5424 levels; level per request via _meta logLevel; logging/setLevel removed; deprecated for OTel
```

---

## Client Features

```
topic::mcp::client::elicitation  # server asks the user for input: form mode (JSON Schema) and URL mode; requested through input_required in 2026-07-28
topic::mcp::client::sampling     # server asks the client's model for a completion; human approval in the loop; deprecated in 2026-07-28
topic::mcp::client::roots        # filesystem boundaries the client exposes to servers; deprecated in 2026-07-28
```

---

## Transports

```
topic::mcp::transport::stdio            # server runs as a local subprocess; JSON-RPC over stdin/stdout; stdout carries protocol only, logs go to stderr
topic::mcp::transport::streamable-http  # remote transport: HTTP POST to one endpoint; the response is JSON or an SSE stream
topic::mcp::transport::legacy-sse       # HTTP+SSE transport of 2024-11-05 with separate SSE and POST endpoints; deprecated
topic::mcp::transport::http-headers     # MCP-Protocol-Version must match _meta (else 400, -32020); Mcp-Method, Mcp-Name, Mcp-Param-*; GET/DELETE → 405; Mcp-Session-Id ignored
topic::mcp::transport::selection        # stdio for local, single-user servers; Streamable HTTP for remote, shared, multi-user servers
```

---

## Authorization

MCP's OAuth profile. OAuth itself is in `oauth2.md`.

```
topic::mcp::auth::overview             # OAuth 2.1 for HTTP transports; the MCP server is a resource server; PKCE; stdio servers take credentials from the environment
topic::mcp::auth::discovery            # 401 + WWW-Authenticate resource_metadata → Protected Resource Metadata (RFC 9728) → AS metadata (RFC 8414 or OIDC Discovery)
topic::mcp::auth::audience-validation  # resource parameter (RFC 8707) in authorization and token requests; server accepts only tokens issued for its canonical URI
topic::mcp::auth::status-codes         # 401 missing, invalid, or expired token; 403 insufficient_scope or permissions; 400 malformed authorization request
topic::mcp::auth::scopes               # scope from the WWW-Authenticate challenge, else scopes_supported; start minimal; step-up requests the union of scopes
topic::mcp::auth::client-registration  # order: pre-registered, Client ID Metadata Documents (HTTPS client_id URL), Dynamic Client Registration (deprecated), ask the user
topic::mcp::auth::extensions           # official auth extensions: OAuth client credentials (machine-to-machine), Enterprise-Managed Authorization
```

---

## Security

Trust, consent, and the attacks named in the specification's security best practices.

```
topic::mcp::security::trust-boundaries        # host enforces boundaries: servers isolated from each other and the full conversation; server descriptions and annotations untrusted
topic::mcp::security::consent                 # key principles: user consent and control, data privacy, tool safety; explicit consent before invoking tools or sharing data
topic::mcp::security::tool-safety             # servers validate inputs, control access, rate limit, sanitize outputs; clients confirm sensitive calls, show inputs, time out
topic::mcp::security::prompt-injection        # tool results and descriptions as injection vectors; tool poisoning; definitions that change after approval; least privilege
topic::mcp::security::token-passthrough       # never accept or forward tokens not issued to this server; breaks audit and audience checks
topic::mcp::security::confused-deputy         # proxy server with a static client ID at a third-party AS: per-client consent, exact redirect_uri match, state check
topic::mcp::security::oauth-client-hardening  # RFC 9207 iss check against mix-up attacks; http/https-only authorization URLs; CIMD domain trust policies
topic::mcp::security::ssrf                    # OAuth metadata URLs as an SSRF vector: HTTPS only, block private IP ranges, validate redirects, egress proxy
topic::mcp::security::handle-hijacking        # state handles are not credentials: verify every request; random, user-bound, expiring handles; replaces session hijacking
topic::mcp::security::local-server-risks      # one-click install shows the full command and asks approval; sandbox local servers; stdio proxies restrict spawned processes
topic::mcp::security::dns-rebinding           # Streamable HTTP: validate Origin (403 if invalid), bind to 127.0.0.1, authenticate local connections
topic::mcp::security::server-vetting          # third-party servers: provenance, version pinning, review, allowlists, least-privilege credentials
topic::mcp::security::audit                   # log tool calls, arguments, approvals, and scope elevation for audit
```

---

## Deployment and Operations

```
topic::mcp::ops::stateful-vs-stateless  # session state vs horizontal scale; 2026-07-28 drops Mcp-Session-Id for explicit state handles
topic::mcp::ops::scaling                # load balancing, stateless deploys, horizontal scale of remote servers
topic::mcp::ops::observability          # OpenTelemetry traceparent, tracestate, baggage in _meta; the deprecated logging utility gives way to OTel
topic::mcp::ops::gateways               # MCP gateway or proxy: central auth, server allowlist, tool filtering, rate limits, audit logs
```

---

## Building and Testing

```
topic::mcp::dev::sdks                   # official SDKs: TypeScript, Python, C#, Go, Rust, Ruby, Java, Swift, PHP, Kotlin; decorator-based servers
topic::mcp::dev::sdk-tiers              # Tier 1 TypeScript, Python, C#, Go, Rust, Ruby; Tier 2 Java; Tier 3 Swift, PHP, Kotlin
topic::mcp::dev::server-implementation  # building a server: declare capabilities, register tools, resources, prompts, choose a transport, answer server/discover
topic::mcp::dev::client-implementation  # building a client: connect, discover, list tools, route the model's tool calls, answer input_required
topic::mcp::dev::inspector              # MCP Inspector (npx @modelcontextprotocol/inspector): call a server's tools, resources, and prompts interactively
```

---

## Extensions and Ecosystem

```
topic::mcp::ecosystem::extensions   # opt-in, declared in the extensions capability, reverse-DNS identifiers; Skills over MCP, Server Cards, Events (beta)
topic::mcp::ecosystem::tasks        # io.modelcontextprotocol/tasks extension: long-running work polled with tasks/get, updated with tasks/update
topic::mcp::ecosystem::mcp-apps     # MCP Apps (io.modelcontextprotocol/ui): servers ship interactive UI that the host renders
topic::mcp::ecosystem::registry     # MCP Registry: server.json metadata, reverse-DNS server names, sub-registries
topic::mcp::ecosystem::bundles      # MCP Bundles (.mcpb): a local server packaged with manifest.json for one-click install
topic::mcp::ecosystem::roles        # who owns what: host builders (consent UI, isolation), server authors (validation, auth), platform teams (hosting, registry, gateway)
topic::mcp::ecosystem::adoption     # adoption path: wrap an existing API, read-only tools first, local stdio pilot, then remote Streamable HTTP with OAuth
topic::mcp::ecosystem::use-cases    # operational use: developer tools (IDE, git, CI), data access (databases, docs), SaaS (tickets, CRM, chat), ops (cloud, Kubernetes)
topic::mcp::ecosystem::portability  # one server across hosts (Claude, ChatGPT, VS Code, Cursor); feature support differs by host; check capabilities, degrade gracefully
```

---

## Bloom's Guidance

### Bloom's — the most common gap for MCP

MCP decks fill up with `bloom::remember` cards on method names, headers, and error codes, and miss the judgment the
protocol demands: choosing a tool, resource, or prompt for a capability; choosing a transport; tracing an
authorization failure through Protected Resource Metadata to the authorization server; spotting a confused deputy or a
token passthrough in a proxy design. Write `bloom::analyze` cards that start from a broken exchange or a risky
architecture, and `bloom::evaluate` cards that choose between designs. Because 2026-07-28 removed the handshake and
sessions, `bloom::understand` cards on *why* the protocol went stateless age better than recall of the old lifecycle.

| Level               | Example card                                                                                                     |
|---------------------|------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which header must every Streamable HTTP request carry, and what must its value match?                            |
| `bloom::understand` | Why must an MCP server reject a valid token whose audience is another service?                                   |
| `bloom::apply`      | Write the `WWW-Authenticate` header a server returns when a call needs a `files:write` scope the token lacks     |
| `bloom::analyze`    | A client gets 401 from a remote server and never reaches a login page. Trace the discovery steps and the failure |
| `bloom::evaluate`   | A read-only database must reach several hosts. Choose stdio or Streamable HTTP, tool or resource, and justify    |
