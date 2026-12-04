# RESTful API Tag Taxonomy

Tag taxonomy for RESTful API design, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::rest` — all REST and HTTP API design knowledge lives under
this single root. Search with `tag:topic::rest*` to find every card in the
ecosystem.

**Scope:** Covers REST architectural constraints, the Richardson Maturity Model,
resource and URL design, request/response conventions, versioning, error handling,
API security, pagination, HATEOAS, and API design best practices.
This is deliberately design-focused and technology-neutral — implementation details
(Spring MVC, JAX-RS, Express) live in their respective framework files. HTTP method,
status code, header, and caching semantics live in `http.md`; this file keeps only
how an API design uses them.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
URL design and design principles each justify a third level.

**Related files:**

- `http.md` — `topic::http::*` owns the wire-level protocol (methods, status codes, headers, content negotiation,
  caching, TLS, CORS); co-owns Problem Details; this file keeps the API-design view of them
- `oauth2.md` — `topic::oauth2::*` owns OAuth 2.0 flows and bearer tokens; this file keeps API-level security
  practices (API keys, rate limiting, input validation, secrets in URLs)
- `spring.md` — `topic::spring::mvc::*` Spring MVC, `@RestController`, `@RequestMapping`, exception handling

---

## Table of Contents

- [REST Fundamentals](#rest-fundamentals)
- [Richardson Maturity Model](#richardson-maturity-model)
- [Resource and URL Design](#resource-and-url-design)
- [Request and Response Design](#request-and-response-design)
- [Error Handling](#error-handling)
- [Versioning](#versioning)
- [Pagination, Filtering, Sorting](#pagination-filtering-sorting)
- [HATEOAS and Hypermedia](#hateoas-and-hypermedia)
- [Security](#security)
- [Documentation and Contracts](#documentation-and-contracts)
- [API Design Best Practices](#api-design-best-practices)
- [Beyond REST — Alternatives](#beyond-rest--alternatives)
- [Bloom's Guidance](#blooms-guidance)

---

## REST Fundamentals

```
topic::rest::fundamentals::constraints      # Fielding's 6 constraints: client-server, stateless, cacheable, uniform interface, layered, code-on-demand
topic::rest::fundamentals::stateless        # no server-side session, state in client or resource, scalability benefit
topic::rest::fundamentals::uniform-interface # uniform interface: resource ID, manipulation via representations, self-descriptive, HATEOAS
topic::rest::fundamentals::resource         # resource as the fundamental abstraction, not operations
topic::rest::fundamentals::representation   # resource representation vs resource identity, content negotiation
topic::rest::fundamentals::layered-system   # proxies, gateways, load balancers as transparent layers
topic::rest::fundamentals::rest-vs-rpc      # REST (resource-centric) vs RPC (action-centric), when each fits
```

---

## Richardson Maturity Model

```
topic::rest::rmm::overview                  # Richardson Maturity Model: progressive REST adoption levels 0–3
topic::rest::rmm::level0                    # Level 0: HTTP as transport, single endpoint, SOAP/XML-RPC style
topic::rest::rmm::level1                    # Level 1: individual resources, multiple URIs, still POST-only
topic::rest::rmm::level2                    # Level 2: HTTP verbs used correctly, status codes, idempotency
topic::rest::rmm::level3                    # Level 3: HATEOAS — hypermedia controls, self-describing responses
topic::rest::rmm::glory-of-rest             # "Glory of REST" = Level 3; practical APIs often stop at Level 2
topic::rest::rmm::critique                  # RMM limitations: doesn't address versioning, security, or performance
```

---

## Resource and URL Design

```
topic::rest::urls::nouns-not-verbs          # /orders not /getOrders — resources are nouns, HTTP methods are verbs
topic::rest::urls::plural                   # /users not /user — plural nouns for collections
topic::rest::urls::hierarchy                # /users/{id}/orders — hierarchy for owned sub-resources
topic::rest::urls::hierarchy::depth         # max 2–3 levels of nesting; flatten with query params beyond that
topic::rest::urls::identifiers              # opaque IDs, avoid exposing DB surrogate keys, UUIDs vs sequential
topic::rest::urls::actions                  # controller resources for actions: /orders/{id}/cancel — POST to verb-noun
topic::rest::urls::case                     # kebab-case for URLs (/order-items), snake_case in JSON bodies
topic::rest::urls::query-params             # filters, sort, fields, pagination as query params, not in path
topic::rest::urls::versioning               # URL versioning: /v1/users — pros, cons, browser/cache friendly
```

---

## Request and Response Design

```
topic::rest::req-res::content-type          # always set Content-Type, use application/json, application/problem+json
topic::rest::req-res::request-body          # POST/PUT/PATCH bodies, avoid GET bodies
topic::rest::req-res::response-envelope     # flat response vs envelope ({data:, meta:, errors:}) — tradeoffs
topic::rest::req-res::null-vs-absent        # null field vs omitted field: explicit absence vs unknown absence
topic::rest::req-res::dates                 # ISO 8601 (RFC 3339) for dates: 2024-01-15T10:30:00Z, timezone in response
topic::rest::req-res::collection-response   # collection: array vs wrapper object, total count, links
topic::rest::req-res::partial-response      # fields param: GET /users?fields=id,name,email — sparse fieldsets
topic::rest::req-res::idempotency-key       # Idempotency-Key header: safe POST retries, payment APIs
```

---

## Error Handling

```
topic::rest::errors::problem-details        # RFC 7807 / RFC 9457 Problem Details: type, title, status, detail, instance
topic::rest::errors::structure              # consistent error body, machine-readable type, human-readable detail
topic::rest::errors::validation             # 400 + validation errors per field, errors array with field + message
topic::rest::errors::4xx-vs-5xx            # 4xx: client fault (fix your request); 5xx: server fault (retry)
topic::rest::errors::dont-expose-internals # no stack traces, no DB error messages, no internal IDs in 5xx
topic::rest::errors::idempotent-errors      # how to handle duplicate POST with Idempotency-Key, 200 vs 201 on replay
```

---

## Versioning

```
topic::rest::versioning::strategies         # URL path, query param, custom header, Accept header (content negotiation)
topic::rest::versioning::url-path           # /v1/users — explicit, bookmarkable, simple, but URL stability concern
topic::rest::versioning::header             # API-Version: 2 custom header, or Accept: application/vnd.api.v2+json
topic::rest::versioning::content-type       # vendor media type versioning: application/vnd.company.resource-v2+json
topic::rest::versioning::breaking-changes   # what constitutes a breaking change: removed fields, type changes, required fields
topic::rest::versioning::non-breaking       # non-breaking: add optional fields, add endpoints, relax validation
topic::rest::versioning::sunset             # Sunset header (RFC 8594), deprecation notice, migration timeline
```

---

## Pagination, Filtering, Sorting

```
topic::rest::pagination::offset             # offset + limit: ?offset=20&limit=10 — simple, count query needed
topic::rest::pagination::page-number        # ?page=3&size=10 — human-friendly, same consistency issues as offset
topic::rest::pagination::cursor             # cursor-based: opaque token, consistent under inserts/deletes, no random access
topic::rest::pagination::keyset             # keyset pagination: WHERE id > last_id ORDER BY id, DB-efficient
topic::rest::pagination::response           # pagination metadata: total, page, size, links (first/prev/next/last)
topic::rest::pagination::link-header        # Link header (RFC 5988): rel="next", rel="prev" — hypermedia pagination
topic::rest::filtering::query-params        # ?status=active&role=admin — simple equality filters
topic::rest::filtering::rsql-fiql           # RSQL/FIQL for complex filters: name==John;age=gt=18
topic::rest::sorting                        # ?sort=createdAt,desc — single or multi-column sort, direction notation
```

---

## HATEOAS and Hypermedia

```
topic::rest::hateoas::concepts              # HATEOAS: server drives application state via links in responses
topic::rest::hateoas::links                 # link: rel, href, method, type — communicating available actions
topic::rest::hateoas::hal                   # HAL (Hypertext Application Language): _links, _embedded, hal+json
topic::rest::hateoas::hal-forms             # HAL-Forms: _templates for describing form semantics
topic::rest::hateoas::siren                 # Siren: entities, actions, links — richer than HAL
topic::rest::hateoas::json-api              # JSON:API spec: type, id, attributes, relationships, links
topic::rest::hateoas::collection-json       # Collection+JSON: queries, templates, items
topic::rest::hateoas::practical             # practical HATEOAS: when it adds value vs when it adds ceremony
```

---

## Security

```
topic::rest::security::authentication       # 401 vs 403, WWW-Authenticate header, AuthN vs AuthZ
topic::rest::security::api-key              # API key in header (X-API-Key) vs query param — header preferred
topic::rest::security::rate-limiting        # 429 Too Many Requests, Retry-After header, token bucket / leaky bucket
topic::rest::security::input-validation     # validate at API boundary, reject unexpected fields, length/type limits
topic::rest::security::sensitive-in-url     # never put secrets/tokens in URL path or query — logged by proxies
```

---

## Documentation and Contracts

```
topic::rest::docs::openapi                  # OpenAPI 3.x spec: paths, components, schemas, responses, parameters
topic::rest::docs::openapi::schemas         # JSON Schema in OAS: type, format, required, enum, $ref, oneOf/anyOf
topic::rest::docs::swagger-ui               # Swagger UI, Redoc, Stoplight — rendering OpenAPI specs
topic::rest::docs::contract-first           # contract-first vs code-first: API design before implementation
topic::rest::docs::consumer-driven          # consumer-driven contract testing (Pact): provider vs consumer contracts
```

---

## API Design Best Practices

```
topic::rest::best-practices::consistency    # consistent naming, casing, error format, pagination across all endpoints
topic::rest::best-practices::granularity    # chatty vs chunky APIs: payload size vs round trips, composite resources
topic::rest::best-practices::idempotency    # design for retries: idempotent mutations, Idempotency-Key, safe retries
topic::rest::best-practices::async          # long-running operations: 202 Accepted + polling, webhooks, callbacks
topic::rest::best-practices::async::polling # 202 + Location header for status, final 200/303 on completion
topic::rest::best-practices::async::webhook # webhook: server pushes to client URL, delivery guarantees, retries
topic::rest::best-practices::bulk           # bulk endpoints: POST /users/bulk, trade-offs vs individual calls
topic::rest::best-practices::deprecation    # deprecation headers, sunset policy, client migration guidance
topic::rest::best-practices::backward-compat # Postel's law for consumers; be strict in what you send
topic::rest::best-practices::design-process # outside-in design: start with use cases, not database schema
```

---

## Beyond REST — Alternatives

```
topic::rest::alternatives::graphql          # GraphQL: single endpoint, client-specified queries, N+1 problem, subscriptions
topic::rest::alternatives::grpc             # gRPC: protobuf, HTTP/2, streaming, code generation, not browser-native
topic::rest::alternatives::websocket        # WebSocket: full-duplex, persistent, vs SSE for server push
topic::rest::alternatives::sse              # Server-Sent Events: server push over HTTP, auto-reconnect, text only
topic::rest::alternatives::tradeoffs        # REST vs GraphQL vs gRPC: discoverability, tooling, performance, coupling
```

---

## Bloom's Guidance

### Bloom's — the most common gap for REST

REST decks are dominated by `bloom::remember` (what HTTP status code means X)
and almost empty at `bloom::evaluate` (design the URL structure and verb choices
for this resource hierarchy) and `bloom::analyze` (this API design breaks the
stateless constraint — explain why and how to fix it). Design judgment cards are
the hardest to write but the most valuable.

| Level               | Example card type                                                                                                              |
|---------------------|--------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What HTTP status code should a successful POST that creates a resource return?                                                 |
| `bloom::understand` | Why does REST's stateless constraint make horizontal scaling easier?                                                           |
| `bloom::apply`      | Design the URL structure, verbs, and status codes for a REST API that manages Orders with line items                           |
| `bloom::analyze`    | This API stores the user's shopping cart in a server-side session. Which REST constraint does it violate, and what is the fix? |
| `bloom::evaluate`   | Should this "cancel order" operation be modeled as DELETE /orders/{id} or POST /orders/{id}/cancellations? Argue both sides    |
