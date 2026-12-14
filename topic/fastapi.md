# FastAPI Tag Taxonomy

Tag taxonomy for FastAPI — the Python framework for building HTTP APIs from type hints — following the
`topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::fastapi` — all FastAPI knowledge lives under this single root. Search with `tag:topic::fastapi*` to
find every card in the ecosystem.

**Scope:** Covers FastAPI as the framework you actually build and operate services with: the application object and
routers, path operations, every flavor of parameter (path, query, header, cookie, body, form, file), Pydantic models
as the validation and serialization layer, response models and status codes, the dependency injection system, `async
def` versus `def` and what each does to the event loop, error handling, middleware and CORS, authentication, database
session management, lifespan and background work, the generated OpenAPI schema, testing, project structure, deployment
behind a proxy, observability, WebSockets and streaming, the Starlette and Pydantic layers underneath, and the
pitfalls that only surface under load. The Python language itself, HTTP semantics, REST design theory, and Pydantic's
full API surface are out of scope — see related files. It is the framework layer above the language: FastAPI collapses
the route table, request parser, validation layer and API docs into one function signature, so most production
surprises come from not knowing which layer — Starlette, Pydantic, the DI system, or the event loop — is in charge.

**Version:** Tags target the **modern FastAPI line** (0.168.0, 2026-12-11; Python 3.11+), checked 2026-12-14 against
the FastAPI release notes: Pydantic **v2** only (v1 support was dropped in 0.126, the `pydantic.v1` namespace in
0.128), the `lifespan` context manager (since 0.93, replacing `@app.on_event`), OpenAPI **3.1** output (since 0.99),
the `Annotated` parameter style (recommended since 0.95), the `fastapi` CLI in the `fastapi[standard]` extra,
`Depends(scope=)` for dependency lifetimes, and native SSE and OpenTelemetry. FastAPI is still **0.x**: minor releases
have deprecated APIs and changed defaults, so pin it. Older material is easy to spot and will mislead — Pydantic v1
(`@validator`, `.dict()`, `orm_mode`), `@app.on_event("startup")`, `ORJSONResponse` for speed, and the pre-`Annotated`
`q: str = Query(None)` style. Where behavior changed across releases (dependency teardown moving before and back after
the response, strict JSON content types) it is called out on the card it affects.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. `deps::*`, `security::*`,
`gotchas::*`, and `params::*` each earn their own subtree; individual response classes stay inside `response::*`
rather than growing a fourth level.

**Related files:**

- `python.md` — `topic::python::*` — owns the language and its web substrate: `asyncio`, ASGI/WSGI as specifications (`topic::python::server::asgi`), `uvicorn` and `gunicorn`, Pydantic as a library, Flask and Django; if a fact would still be true in Litestar or Starlette it belongs there (search both with `tag:topic::fastapi* or tag:topic::python::server*`)
- `rest.md` — `topic::rest::*` — resource modeling and API design; FastAPI implements it, it does not teach it
- `oauth2.md` — `topic::oauth2::*` (including `oauth2::oidc::*`) — the protocols behind `security::*`; FastAPI only wires them up
- `sql.md` — `topic::sql::*` — the queries behind `db::*`
- `pydantic.md` — `topic::pydantic::*` — owns the library facts (`model_dump`, `ConfigDict`, aliases, unions, schema generation); this file keeps the framework's use of a model

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Application and Routers](#application-and-routers)
- [Path Operations](#path-operations)
- [Path, Query, Header, and Cookie Parameters](#path-query-header-and-cookie-parameters)
- [Request Bodies, Forms, and Files](#request-bodies-forms-and-files)
- [Validation with Pydantic Models](#validation-with-pydantic-models)
- [Responses and Status Codes](#responses-and-status-codes)
- [Dependency Injection](#dependency-injection)
- [Async, Threads, and the Event Loop](#async-threads-and-the-event-loop)
- [Errors and Exception Handling](#errors-and-exception-handling)
- [Middleware and CORS](#middleware-and-cors)
- [Security and Authentication](#security-and-authentication)
- [Databases and Sessions](#databases-and-sessions)
- [Lifespan and Background Work](#lifespan-and-background-work)
- [OpenAPI and Generated Documentation](#openapi-and-generated-documentation)
- [Testing](#testing)
- [Project Structure and Configuration](#project-structure-and-configuration)
- [Deployment and Operations](#deployment-and-operations)
- [Observability](#observability)
- [WebSockets and Streaming](#websockets-and-streaming)
- [Starlette Underneath](#starlette-underneath)
- [Pydantic Underneath](#pydantic-underneath)
- [FastAPI vs the Alternatives](#fastapi-vs-the-alternatives)
- [Gotchas and Common Pitfalls](#gotchas-and-common-pitfalls)
- [Tooling](#tooling)
- [Real-World Patterns](#real-world-patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

```
topic::fastapi::concepts::what-is         # FastAPI: Python framework for building HTTP APIs from type hints; by Sebastián Ramírez (tiangolo), also the author of Typer and SQLModel
topic::fastapi::concepts::type-hints      # type hints drive everything: parsing, validation, serialization, documentation, and editor completion all come from one declaration
topic::fastapi::concepts::two-shoulders   # built on two libraries: Starlette for the ASGI web layer, Pydantic for the data layer — FastAPI is the glue, the DI system, and the schema generator
topic::fastapi::concepts::asgi            # ASGI, not WSGI: async-native handling, long-lived connections, and WebSockets — the reason async endpoints exist at all
topic::fastapi::concepts::docs-are-code   # the OpenAPI schema is generated from the signatures, so documentation cannot drift from the implementation — the framework's strongest single claim
topic::fastapi::concepts::minimal-app     # minimal app: `app = FastAPI()` plus `@app.get("/")` — a validated, documented API in six lines, run with `fastapi dev main.py`
topic::fastapi::concepts::di-first        # Depends() is the central abstraction: auth, database sessions, pagination, and settings all arrive as declared dependencies, not imports
topic::fastapi::concepts::performance     # speed comes from ASGI + uvloop + Rust-backed Pydantic validation — and evaporates the moment a blocking call runs on the event loop
topic::fastapi::concepts::not-full-stack  # not full-stack: no ORM, no admin, no migrations, no user model, no session backend — you assemble those, which is the tradeoff for the small core
topic::fastapi::concepts::standards       # standards-based: OpenAPI, JSON Schema, OAuth2 flows, and ASGI — the framework surfaces existing specs rather than inventing conventions
topic::fastapi::concepts::pre-one-zero    # 0.x versioning: minor releases have deprecated APIs and changed defaults — pin the version in anything you ship
```

---

## Application and Routers

```
topic::fastapi::app::instantiate          # FastAPI(): the ASGI application object; calling it is what a server invokes per request
topic::fastapi::app::metadata             # title, version, summary, description, contact, license_info: constructor metadata that lands directly in the OpenAPI document
topic::fastapi::app::router               # APIRouter(): a routing group defined in its own module, registered later — how an app grows past one file
topic::fastapi::app::include-router       # app.include_router(router): registers the routes; the app is assembled in main.py, not scattered across imports
topic::fastapi::app::router-prefix        # APIRouter(prefix="/users"): path prefix applied to every route; must not end in a slash
topic::fastapi::app::router-tags          # tags= on the router: groups every route under one heading in the docs without repeating it per operation
topic::fastapi::app::router-dependencies  # dependencies= on the router: run for every route in the group — the natural home for "this whole section requires auth"
topic::fastapi::app::global-dependencies  # FastAPI(dependencies=[...]): app-wide dependencies; execution order is app → router → path operation
topic::fastapi::app::mount                # app.mount("/static", ...): attach any ASGI app under a path — StaticFiles, another framework, or a WSGI app via WSGIMiddleware
topic::fastapi::app::sub-apps             # sub-applications: mount a second FastAPI app to get an independently versioned surface with its own /docs
topic::fastapi::app::root-path            # root_path: the app is served under a prefix a proxy strips; FastAPI(root_path=) is deprecated (0.146) — use `fastapi run --root-path`
topic::fastapi::app::state                # app.state: a namespace for process-wide objects (clients, pools) set at startup; per-process, not shared across workers
topic::fastapi::app::openapi-tags         # openapi_tags=[{"name": ..., "description": ...}]: descriptions and ordering for the tag sections in the docs
topic::fastapi::app::redirect-slashes     # redirect_slashes (Starlette default True): /items/ redirects to /items — surprising behind proxies and in strict clients
```

---

## Path Operations

```
topic::fastapi::route::decorators         # @app.get / .post / .put / .patch / .delete / .head / .options: the decorator IS the route registration and the HTTP method
topic::fastapi::route::operation-function # path operation function: the decorated function; its parameters declare the entire request contract
topic::fastapi::route::path-order         # routes match in DEFINITION order, first match wins — /users/me must be declared before /users/{user_id} or it is unreachable
topic::fastapi::route::path-converter     # {file_path:path}: the converter that lets a parameter contain slashes; without it the match stops at the first /
topic::fastapi::route::status-code        # status_code=201 on the decorator: the success status; it is documented in OpenAPI as well as returned
topic::fastapi::route::tags               # tags=["users"]: docs grouping; also the conventional grouping key for generated clients
topic::fastapi::route::docstring          # the function docstring becomes the operation description in the docs, and supports Markdown
topic::fastapi::route::summary            # summary="Create a user": the one-line title shown in the docs list, independent of the docstring
topic::fastapi::route::response-desc      # response_description="The created user": documents the success response; defaults to "Successful Response"
topic::fastapi::route::deprecated         # deprecated=True: still routable, marked as deprecated in the schema and struck through in the docs
topic::fastapi::route::include-in-schema  # include_in_schema=False: keep the route working but out of the OpenAPI document — internal and legacy endpoints
topic::fastapi::route::operation-id       # operation_id: the stable identifier generated clients turn into a method name; set it explicitly or client method names churn
topic::fastapi::route::api-route-multi    # @app.api_route(path, methods=["GET", "POST"]): one function serving several methods, when splitting them would duplicate everything
topic::fastapi::route::name               # name=: used by url_path_for() for reverse URL generation, the way to avoid hardcoding paths in redirects
```

---

## Path, Query, Header, and Cookie Parameters

```
topic::fastapi::params::path              # path parameter: a name in the path that also appears in the signature; typed, converted, and validated before the body runs
topic::fastapi::params::path-validation   # Path(ge=1, le=1000): constraints on a path parameter; a violation is a 422, never a handler-level check
topic::fastapi::params::query             # query parameter: any scalar parameter NOT named in the path becomes a query parameter — no declaration needed
topic::fastapi::params::query-required    # required query parameter: declare it with no default; omitting it produces a 422 listing the missing field
topic::fastapi::params::query-optional    # optional: give a default (often None); the default also appears in the docs as the documented default
topic::fastapi::params::query-list        # Annotated[list[str], Query()]: repeated parameters — ?tag=a&tag=b collects into a list; without Query() it is read as a body
topic::fastapi::params::query-bool        # bool query parameters accept true/false, 1/0, yes/no, on/off — case-insensitive, courtesy of Pydantic coercion
topic::fastapi::params::query-model       # Annotated[FilterParams, Query()] (0.115+): a Pydantic model as the query parameter set — one reusable filter/pagination object
topic::fastapi::params::header            # Header(): read a request header as a typed parameter, documented in the schema like any other input
topic::fastapi::params::header-underscore # header names auto-convert: user_agent reads User-Agent; convert_underscores=False when the header genuinely has an underscore
topic::fastapi::params::cookie            # Cookie(): read a cookie by name; same declaration shape as Header and Query
topic::fastapi::params::alias             # alias="item-query": the wire name when it is not a valid Python identifier — the parameter keeps a Pythonic name
topic::fastapi::params::doc               # description=, examples=, title= on Query/Path/Header: the metadata that makes generated docs usable rather than merely present
topic::fastapi::params::deprecated        # deprecated=True on a parameter: keeps accepting it while marking it in the docs — how a query parameter is retired safely
topic::fastapi::params::include-schema    # include_in_schema=False on a parameter: functional but undocumented, for internal or transitional inputs
```

---

## Request Bodies, Forms, and Files

```
topic::fastapi::body::model               # a Pydantic model parameter IS the request body: parsed from JSON, validated, and turned into an object before the function runs
topic::fastapi::body::required            # a body model with no default is required; a malformed or missing body is a 422 with the failing field paths
topic::fastapi::body::multiple            # two model parameters: the body becomes an object keyed by PARAMETER NAME, one nested object each — often a surprise
topic::fastapi::body::embed               # Body(embed=True): nest a single model under its parameter name, so one model and two models have the same body shape
topic::fastapi::body::scalar              # Body(): a bare scalar as part of the body — the escape hatch when one extra field does not deserve a model
topic::fastapi::body::nested              # nested models: models containing models, lists of models, dicts — arbitrary depth, all validated and all documented
topic::fastapi::body::list-body           # list[Item] as the body type: a JSON array at the top level, for bulk create and batch endpoints
topic::fastapi::body::raw-request         # `request: Request`: the raw Starlette request for `await request.body()` / `.json()` — no validation, no schema; use deliberately
topic::fastapi::body::form                # Form(): application/x-www-form-urlencoded input; a form endpoint and a JSON endpoint cannot be the same endpoint
topic::fastapi::body::form-model          # Annotated[FormData, Form()] (0.113+): a Pydantic model for form fields, closing the gap with JSON bodies
topic::fastapi::body::file                # File(): the file bytes as `bytes` — the whole upload is held in memory, so only for small files
topic::fastapi::body::upload-file         # UploadFile: a spooled temporary file with async read/write, plus .filename, .content_type, and .size — the correct default for uploads
topic::fastapi::body::multiple-files      # list[UploadFile]: multi-file upload from one form field
topic::fastapi::body::multipart-dep       # Form and File need `python-multipart` installed — missing it is a startup error, not a request error
topic::fastapi::body::get-no-body         # GET with a body: technically expressible, rejected by proxies and clients in practice — use query parameters or POST a search
topic::fastapi::body::strict-content-type # JSON bodies require a JSON Content-Type by default (0.132); strict_content_type=False for sloppy clients
```

---

## Validation with Pydantic Models

```
topic::fastapi::validation::basemodel     # BaseModel subclass: fields are annotated attributes; the class is simultaneously the parser, the validator, and the JSON Schema
topic::fastapi::validation::field         # Field(): per-field default, description, examples, alias, and constraints — the model-level counterpart of Query()/Path()
topic::fastapi::validation::numeric       # numeric constraints: gt, ge, lt, le, multiple_of — enforced before your code sees the value
topic::fastapi::validation::string        # string constraints: min_length, max_length, pattern (regex) — cheap input hardening that also documents itself
topic::fastapi::validation::field-validator # @field_validator("x"): custom per-field logic; mode="before" sees the raw input, mode="after" the parsed value
topic::fastapi::validation::model-validator # @model_validator(mode="after"): cross-field rules — "end must be after start" belongs here, not in the endpoint
topic::fastapi::validation::computed      # @computed_field: a derived property included in the serialized output and in the response schema
topic::fastapi::validation::annotated-validator # Annotated[int, AfterValidator(fn)]: reusable validated types shared across models without inheritance
topic::fastapi::validation::enum          # Enum fields: a closed set of values, rendered as an enum in the schema and as a dropdown in the docs
topic::fastapi::validation::special-types # datetime, date, UUID, Decimal, Path, EmailStr: parsed and validated from strings; EmailStr needs `email-validator` installed
topic::fastapi::validation::optional      # Optional[X] means "may be null", NOT "may be omitted" — omission is controlled by whether there is a default
topic::fastapi::validation::strict-lax    # lax mode by default: "5" becomes 5 for an int field; Strict types or strict=True when silent coercion would hide a client bug
topic::fastapi::validation::extra         # model_config = ConfigDict(extra="forbid"): reject unknown fields instead of ignoring them — catches client typos at the boundary
topic::fastapi::validation::error-422     # validation failures return 422 Unprocessable Entity, not 400 — a deliberate choice that surprises clients expecting 400
topic::fastapi::validation::error-format  # error body: {"detail": [{"loc", "msg", "type", "input"}]} — machine-readable field paths, worth documenting for clients
topic::fastapi::validation::v1-v2         # Pydantic v1 vs v2: .dict()→.model_dump(), .parse_obj()→.model_validate(), @validator→@field_validator, orm_mode→from_attributes
```

---

## Responses and Status Codes

```
topic::fastapi::response::return-annotation       # the return type annotation IS the response model in modern FastAPI — validated, filtered, and documented from the signature
topic::fastapi::response::response-model          # response_model= on the decorator: the explicit form; still needed when the return annotation cannot express the wire shape
topic::fastapi::response::pydantic-serialization  # a declared response model or return type is serialized to JSON by Pydantic in Rust (0.130), about twice as fast
topic::fastapi::response::filtering               # the response model FILTERS the output: fields not on it are dropped, which is why it is a security boundary, not documentation
topic::fastapi::response::separate-models         # separate input and output models: UserCreate accepts a password, UserPublic cannot express one — the shape enforces the rule
topic::fastapi::response::exclude-unset           # response_model_exclude_unset=True: omit fields the handler never set, so defaults do not masquerade as real values
topic::fastapi::response::exclude-none            # response_model_exclude_none / _exclude_defaults / _include / _exclude: finer output shaping for one operation
topic::fastapi::response::status-code             # status_code on the decorator sets the success status; errors set theirs by raising, never by returning
topic::fastapi::response::status-constants        # `from fastapi import status` then status.HTTP_201_CREATED — readable and greppable instead of bare integers
topic::fastapi::response::no-content              # 204 No Content must have an empty body — return None; returning a value produces a malformed response
topic::fastapi::response::classes                 # Response classes: JSONResponse, PlainTextResponse, HTMLResponse, RedirectResponse, FileResponse, StreamingResponse
topic::fastapi::response::orjson                  # ORJSONResponse / UJSONResponse: deprecated since 0.131, because a declared response model is now serialized by Pydantic in Rust
topic::fastapi::response::streaming               # StreamingResponse(generator): stream a body that is not fully in memory — exports, proxied downloads, token streams
topic::fastapi::response::file                    # FileResponse(path): send a file with correct headers; the reverse proxy or object storage usually does this better
topic::fastapi::response::direct                  # returning a Response object BYPASSES the response model and serialization entirely — fast, and a silent way to leak fields
topic::fastapi::response::response-param          # `response: Response` parameter: set status_code, headers, or cookies while still returning a normal model
topic::fastapi::response::headers-cookies         # headers= / set_cookie(): response headers and cookies; cookies need Secure, HttpOnly, and SameSite set deliberately
topic::fastapi::response::extra-responses         # responses={404: {"model": Error}}: document error responses so generated clients and consumers know what to expect
topic::fastapi::response::default-class           # default_response_class on the app or router: change the serializer once instead of per route
topic::fastapi::response::jsonable-encoder        # jsonable_encoder(obj): convert models, datetimes, and UUIDs to JSON-safe primitives — needed when writing JSON yourself
```

---

## Dependency Injection

```
topic::fastapi::deps::depends               # Depends(callable): FastAPI calls it per request, resolves its parameters the same way, and injects the result
topic::fastapi::deps::annotated             # Annotated[Session, Depends(get_db)]: the recommended style — the default slot stays free and the function is still callable
topic::fastapi::deps::reusable-alias        # `DbSession = Annotated[Session, Depends(get_db)]`: a named type alias reused across every endpoint — the highest-leverage FastAPI idiom
topic::fastapi::deps::sub-dependencies      # dependencies can declare dependencies: a tree resolved depth-first before the path operation runs
topic::fastapi::deps::own-params            # a dependency's own parameters become part of the endpoint's contract — a dependency can add query parameters and docs to every route using it
topic::fastapi::deps::yield                 # `yield` dependencies: code before yield is setup, after yield is teardown — the sessions, files, and clients pattern
topic::fastapi::deps::yield-after-response  # yield teardown timing: 0.106 moved it before the response is sent, 0.118 moved it back to after; Depends(scope=) now chooses (see deps::scope)
topic::fastapi::deps::scope                 # Depends(scope="function" | "request" | "lifespan") (0.121, lifespan 0.166): teardown before the response, after it, or once per app
topic::fastapi::deps::caching               # per-request caching: the same dependency requested twice in one request is called ONCE — that is why get_current_user is cheap everywhere
topic::fastapi::deps::no-cache              # Depends(fn, use_cache=False): opt out when each call must produce a fresh value
topic::fastapi::deps::class-dependency      # a class as a dependency: FastAPI reads __init__'s signature, and the instance is what gets injected
topic::fastapi::deps::parameterised         # a callable INSTANCE as a dependency (__call__): the way to configure a dependency, e.g. RoleChecker(["admin"])
topic::fastapi::deps::side-effect-only      # dependencies=[Depends(verify_token)] on the decorator: run it for its effect when the return value is not needed
topic::fastapi::deps::levels                # three scopes: app-wide, router-wide, and per-operation — resolved outermost first
topic::fastapi::deps::async-vs-sync         # an `async def` dependency runs on the event loop, a `def` one in the threadpool — the same rule as path operations
topic::fastapi::deps::overrides             # app.dependency_overrides[get_db] = fake: substitute any dependency in tests — the reason DI matters here more than the indirection costs
topic::fastapi::deps::security-dep          # Security(fn, scopes=[...]): a Depends variant that also declares OAuth2 scopes in the OpenAPI security scheme
topic::fastapi::deps::global-state-alt      # DI vs module-level singletons: both work, only one is substitutable in a test without monkeypatching imports
topic::fastapi::deps::not-a-container       # not a general-purpose IoC container: request-scoped by default; Depends(scope="lifespan") (0.166) covers app-lifetime objects
topic::fastapi::deps::max-concurrency       # Depends(dep, max_concurrency=N) (0.163): cap concurrent executions of one dependency
```

---

## Async, Threads, and the Event Loop

```
topic::fastapi::async::def-vs-async-def   # `def` path operations run in an anyio THREADPOOL; `async def` ones run directly on the event loop — the single most important behavioral fact
topic::fastapi::async::blocking-call      # a blocking call inside `async def` (requests, time.sleep, a sync DB driver) stalls the whole loop and every concurrent request with it
topic::fastapi::async::choose             # the rule: pure async I/O → `async def`; blocking library with no async version → plain `def` and let the threadpool absorb it
topic::fastapi::async::threadpool-limit   # the threadpool is bounded (anyio defaults to 40 workers): enough `def` endpoints under load and requests queue behind it
topic::fastapi::async::run-in-threadpool  # anyio.to_thread.run_sync / starlette.concurrency.run_in_threadpool: push one blocking call off the loop inside an async endpoint
topic::fastapi::async::gather             # asyncio.gather / TaskGroup: fan out independent I/O within one request — the payoff async was adopted for
topic::fastapi::async::cpu-bound          # CPU-bound work belongs in neither: a process pool or a task queue, because threads do not escape the GIL
topic::fastapi::async::async-client       # httpx.AsyncClient for outbound HTTP; one client created at startup and reused, never one per request
topic::fastapi::async::async-db           # an async endpoint with a sync driver is a blocking endpoint — asyncpg/aiomysql/async SQLAlchemy or accept `def`
topic::fastapi::async::sync-deps          # a `def` dependency also goes to the threadpool, so a sync dependency on an async endpoint is safe but not free
topic::fastapi::async::contextvars        # contextvars for request-scoped context (request IDs, tenant) — they follow async tasks, unlike thread-locals
topic::fastapi::async::event-loop-metrics # measure it: event-loop lag and threadpool saturation explain latency that CPU and memory graphs do not
```

---

## Errors and Exception Handling

```
topic::fastapi::errors::http-exception    # raise HTTPException(status_code=404, detail="Not found"): the standard way to fail a request
topic::fastapi::errors::raise-not-return  # HTTPException must be RAISED — returning it serializes the exception object as a 200 response body
topic::fastapi::errors::detail            # detail accepts any JSON-serializable value, not just a string — a dict gives clients a structured error
topic::fastapi::errors::headers           # HTTPException(headers={"WWW-Authenticate": "Bearer"}): required for correct 401s, and useful for Retry-After on 429
topic::fastapi::errors::validation-error  # RequestValidationError: what a failed input validation raises; the default handler renders it as a 422
topic::fastapi::errors::custom-handler    # @app.exception_handler(MyError): map a domain exception to a response once, so endpoints raise domain errors and stay HTTP-free
topic::fastapi::errors::override-validation # override the RequestValidationError handler to reshape 422 bodies into the API's own error envelope
topic::fastapi::errors::starlette-exc     # StarletteHTTPException vs fastapi.HTTPException: FastAPI subclasses it, so a handler must be registered on the Starlette class to catch both
topic::fastapi::errors::unhandled         # an unhandled exception becomes a 500 with no detail, logged with a traceback by ServerErrorMiddleware — clients never see internals
topic::fastapi::errors::envelope          # error envelope: pick one shape for every failure and stick to it; the default `detail` and a validation array are already two shapes
topic::fastapi::errors::problem-details   # RFC 9457 problem+json is the standardized alternative to a bespoke envelope, worth adopting for public APIs
topic::fastapi::errors::leak              # never put exception text, SQL, or stack frames in `detail` — it is client-visible and gets indexed by log aggregators
topic::fastapi::errors::background        # exceptions in a BackgroundTask happen after the response: handlers do not run and the client already saw 200 — log them yourself
```

---

## Middleware and CORS

```
topic::fastapi::middleware::decorator     # @app.middleware("http"): a function wrapping call_next — the quick form for logging, timing, and request IDs
topic::fastapi::middleware::add           # app.add_middleware(Cls, **options): the class form, and the only form for the built-in Starlette middlewares
topic::fastapi::middleware::order         # ordering: the LAST middleware added is the OUTERMOST — it sees the request first and the response last
topic::fastapi::middleware::base-http     # BaseHTTPMiddleware: convenient, but it buffers, adds a task per request, and historically broke streaming and background tasks
topic::fastapi::middleware::pure-asgi     # pure ASGI middleware (scope/receive/send): more code, no buffering — the right form for hot paths and streaming responses
topic::fastapi::middleware::vs-deps       # middleware vs dependency: middleware sees every request including 404s and static files; a dependency has typed access to the route's data
topic::fastapi::middleware::exceptions    # an exception raised INSIDE middleware bypasses your exception handlers — they live further in, so it surfaces as a bare 500
topic::fastapi::middleware::cors          # CORSMiddleware: browsers enforce it, servers only declare it — a missing CORS header is a browser error, never a server one
topic::fastapi::middleware::cors-origins  # allow_origins must be an explicit list for anything real; allow_origin_regex for dynamic preview environments
topic::fastapi::middleware::cors-creds    # allow_credentials=True with allow_origins=["*"] is silently invalid — browsers reject the combination, so echo the origin instead
topic::fastapi::middleware::cors-preflight # preflight: the browser sends OPTIONS first; allow_methods and allow_headers must cover what the real request will send
topic::fastapi::middleware::gzip          # GZipMiddleware(minimum_size=...): response compression; skip it when the proxy or CDN already compresses
topic::fastapi::middleware::trusted-host  # TrustedHostMiddleware: reject requests with an unexpected Host header — cheap defense against host-header attacks
topic::fastapi::middleware::https-redirect # HTTPSRedirectMiddleware: only correct when the app terminates TLS itself; behind a proxy it causes redirect loops
topic::fastapi::middleware::request-id    # request ID middleware: read or generate a correlation ID, bind it to a contextvar, echo it in the response header
topic::fastapi::middleware::timing        # timing middleware: measure the handler, emit the duration as a metric labeled by route template — not by raw path
```

---

## Security and Authentication

```
topic::fastapi::security::oauth2-bearer   # OAuth2PasswordBearer(tokenUrl=...): a dependency that extracts the Bearer token and documents the scheme in OpenAPI
topic::fastapi::security::password-form   # OAuth2PasswordRequestForm: the standard username/password form dependency for the token endpoint — form-encoded, not JSON, by spec
topic::fastapi::security::hashing         # never store passwords: hash with bcrypt or argon2 (passlib / pwdlib), verify on login, and never log the plaintext
topic::fastapi::security::jwt-issue       # issuing a JWT: sign claims (sub, exp, iat, and scopes) with a server-side secret or private key — PyJWT or python-jose
topic::fastapi::security::jwt-verify      # verifying: decode with the expected algorithm, audience, and issuer — an unpinned algorithm is the classic JWT vulnerability
topic::fastapi::security::current-user    # get_current_user dependency: token in, User out; every protected endpoint declares it and gets 401 handling for free
topic::fastapi::security::active-user     # layered dependencies: get_current_user → get_current_active_user → require_role — authorization composed from small checks
topic::fastapi::security::scopes          # Security() + SecurityScopes: per-endpoint scope requirements that also appear in the docs' authorize dialog
topic::fastapi::security::http-bearer     # HTTPBearer: a scheme-only alternative when tokens are not OAuth2-issued; HTTPAuthorizationCredentials in, verification yours
topic::fastapi::security::http-basic      # HTTPBasic: for internal tooling only, and compare credentials with secrets.compare_digest to avoid timing leaks
topic::fastapi::security::api-key         # APIKeyHeader / APIKeyQuery / APIKeyCookie: service-to-service keys; a key in a query string ends up in access logs
topic::fastapi::security::oidc-jwks       # third-party IdP: validate the token against the provider's JWKS with caching and rotation — do not implement an OAuth2 server
topic::fastapi::security::401-vs-403      # 401 means "not authenticated" and requires WWW-Authenticate; 403 means "authenticated but not allowed" — conflating them breaks clients
topic::fastapi::security::authz-in-deps   # authorization belongs in dependencies, not in handler bodies: a forgotten `if` in one handler is an open endpoint
topic::fastapi::security::cors-not-auth   # CORS is not authorization: it constrains browsers only, and any non-browser client ignores it entirely
topic::fastapi::security::secrets         # secrets come from the environment via pydantic-settings, typed as SecretStr so they do not print in logs or tracebacks
topic::fastapi::security::rate-limiting   # rate limiting is NOT built in: the gateway, a Redis-backed middleware, or slowapi — an unprotected token endpoint is a brute-force target
topic::fastapi::security::docs-exposure   # /docs and /openapi.json describe every endpoint and shape — gate or disable them on internet-facing production deployments
```

---

## Databases and Sessions

```
topic::fastapi::db::agnostic              # FastAPI has no database layer: SQLAlchemy, SQLModel, Tortoise, or raw asyncpg — the framework only supplies the request scope
topic::fastapi::db::session-per-request   # session per request via a `yield` dependency: open before the handler, close after the response, one unit of work per request
topic::fastapi::db::never-share           # never share a Session across requests or store one on app.state — sessions are not thread-safe and hold connection state
topic::fastapi::db::sqlalchemy-2          # SQLAlchemy 2.0 style: select() statements and typed models; the ORM most FastAPI services actually use
topic::fastapi::db::async-session         # AsyncSession + an async driver (asyncpg): required for `async def` endpoints, otherwise every query blocks the loop
topic::fastapi::db::sqlmodel              # SQLModel: same author, one class as both SQLAlchemy table and Pydantic model — less duplication, and a leakier boundary
topic::fastapi::db::schemas-vs-models     # keep API schemas separate from ORM models: they change for different reasons, and a shared class leaks columns into responses
topic::fastapi::db::from-attributes       # model_config = ConfigDict(from_attributes=True): lets a response model be built from an ORM object (Pydantic v1's orm_mode)
topic::fastapi::db::transactions          # commit at the edge of the unit of work — usually the service call, not scattered through the handler; roll back on exception
topic::fastapi::db::migrations            # Alembic: schema changes are versioned migrations, applied by a job or an init container, never by the app at startup
topic::fastapi::db::pooling               # pool size × worker processes × replicas is the real connection count — the number that exhausts the database, not pool_size alone
topic::fastapi::db::n-plus-one            # N+1 queries: a response model touching a relationship per item issues a query per item — eager load with selectinload
topic::fastapi::db::async-lazy-load       # under AsyncSession, a lazy load outside the session context raises instead of quietly querying — relationships must be loaded explicitly
topic::fastapi::db::test-isolation        # test isolation: run each test in a transaction and roll back, or use a per-test schema — never against a shared dev database
topic::fastapi::db::pgbouncer             # a connection pooler in front (PgBouncer) changes what a "session" means — prepared statements and transaction pooling conflict
```

---

## Lifespan and Background Work

```
topic::fastapi::lifecycle::lifespan       # @asynccontextmanager lifespan(app), passed as FastAPI(lifespan=...): setup before yield, teardown after — the modern startup/shutdown hook
topic::fastapi::lifecycle::lifespan-state # yielding a dict from lifespan puts it on request.state — typed shared objects without module-level globals
topic::fastapi::lifecycle::on-event       # @app.on_event("startup"/"shutdown"): deprecated; still in most tutorials and older code — migrate it to lifespan
topic::fastapi::lifecycle::startup-clients # create expensive objects once at startup — HTTP clients, DB engines, model handles — and close them on shutdown
topic::fastapi::lifecycle::per-process    # lifespan runs once PER WORKER PROCESS: four workers means four pools, four caches, and four copies of any in-memory state
topic::fastapi::lifecycle::background-tasks # BackgroundTasks parameter: `tasks.add_task(fn, ...)` runs AFTER the response is sent, in the same process
topic::fastapi::lifecycle::background-limits # background tasks have no retries, no persistence, and no visibility — a restart loses them silently
topic::fastapi::lifecycle::task-queue     # when the work must survive a deploy: Celery, ARQ, Dramatiq, or a broker — the endpoint enqueues and returns 202
topic::fastapi::lifecycle::teardown-order # ordering: response sent → background tasks → `yield` dependency teardown; a task using the request's DB session is racing that teardown
topic::fastapi::lifecycle::graceful       # graceful shutdown: SIGTERM stops accepting, in-flight requests finish within the timeout — align it with the orchestrator's grace period
topic::fastapi::lifecycle::readiness      # do not serve traffic before startup finishes: gate the readiness probe on the lifespan completing
```

---

## OpenAPI and Generated Documentation

```
topic::fastapi::openapi::schema-endpoint  # /openapi.json: the generated document; everything else — docs UIs, clients, contract tests — is downstream of it
topic::fastapi::openapi::swagger-ui       # /docs: Swagger UI with an interactive "Try it out" client, authorization dialog included
topic::fastapi::openapi::redoc            # /redoc: ReDoc, a read-optimized rendering of the same schema — better for handing to consumers
topic::fastapi::openapi::version-31       # FastAPI emits OpenAPI 3.1 with JSON Schema 2020-12 (since 0.99) — older tooling that only reads 3.0 will choke
topic::fastapi::openapi::tags-metadata    # openapi_tags: descriptions and display order for tag groups, so a large API's docs have structure
topic::fastapi::openapi::examples         # Field(examples=[...]) and openapi_examples on parameters: named request examples that show up in the docs UI
topic::fastapi::openapi::extra-responses  # responses={}: document the error responses an operation can return, with models — otherwise clients only see the happy path
topic::fastapi::openapi::customise        # override app.openapi() to post-process the generated dict: add servers, vendor extensions, or shared security schemes
topic::fastapi::openapi::operation-ids    # generated operation IDs include the path and method and are ugly; set operation_id or normalize them once for stable client method names
topic::fastapi::openapi::client-gen       # generate typed clients from the schema (openapi-generator, openapi-ts, hey-api) — the frontend contract stops being hand-written
topic::fastapi::openapi::export           # export the schema in CI (`app.openapi()` dumped to a file) and diff it: an unintended breaking change becomes a failing check
topic::fastapi::openapi::disable          # docs_url=None, redoc_url=None, openapi_url=None: turn the documentation off per environment
topic::fastapi::openapi::security-schemes # security schemes are generated from Security dependencies — the docs' Authorize button reflects real code, not a hand-written block
topic::fastapi::openapi::contract         # the schema IS the contract: version it, publish it, and treat a diff as an API change — this is the payoff of generated docs
```

---

## Testing

```
topic::fastapi::test::test-client         # TestClient(app): Starlette's httpx-based client, runs the app IN-PROCESS with no server and no sockets
topic::fastapi::test::lifespan-context    # `with TestClient(app) as client:` — only the context manager form runs lifespan; without it startup never happened
topic::fastapi::test::async-client        # httpx.AsyncClient(transport=ASGITransport(app=app)): the async equivalent, needed when the test itself must await
topic::fastapi::test::anyio-pytest        # pytest-asyncio or the anyio plugin to run async tests; pick one convention per repo or fixtures fight each other
topic::fastapi::test::overrides           # app.dependency_overrides: swap the DB session, the current user, or a client for a fake — clear them between tests
topic::fastapi::test::assert-status       # assert response.status_code FIRST: asserting on the JSON body first turns a 422 into a confusing KeyError
topic::fastapi::test::validation-tests    # test the rejections too: a bad payload should be a 422 with the field path you promised clients
topic::fastapi::test::auth-fixtures       # an authenticated-client fixture (override the user dependency, or mint a real token) so auth is set up once, not per test
topic::fastapi::test::db-isolation        # transactional fixtures: each test runs inside a transaction that is rolled back, keeping tests order-independent
topic::fastapi::test::mock-outbound       # mock outbound HTTP with respx or a fake client injected as a dependency — never let a test suite reach a real third party
topic::fastapi::test::schemathesis        # Schemathesis: property-based tests generated from the OpenAPI schema — finds crashes on inputs nobody would write by hand
topic::fastapi::test::contract-diff       # snapshot the OpenAPI document in a test: an accidental response-shape change fails CI instead of the frontend
topic::fastapi::test::parametrize         # pytest.mark.parametrize over payloads and expected statuses: table-driven coverage of a validation surface
topic::fastapi::test::boundaries          # test your contract, not the framework: statuses, payload shapes, and side effects — FastAPI's parsing is already tested upstream
```

---

## Project Structure and Configuration

```
topic::fastapi::structure::single-file    # one main.py is correct until it isn't: the split happens when routes, models, and dependencies stop fitting in one screen each
topic::fastapi::structure::package-layout # conventional layout: app/main.py, app/api/routes/*, app/core/config.py, app/models/, app/schemas/, app/services/
topic::fastapi::structure::routers-domain # one router per domain, mounted in main.py — the module boundary that keeps imports acyclic
topic::fastapi::structure::schemas-module # schemas/ (Pydantic, the wire) vs models/ (ORM, the tables): the naming convention that keeps the two from merging
topic::fastapi::structure::service-layer  # endpoints as thin adapters over service functions: HTTP concerns in the route, business rules in code that can be called without a request
topic::fastapi::structure::deps-module    # a dependencies module exporting Annotated aliases (DbSession, CurrentUser) — imported by every router, defined once
topic::fastapi::structure::settings       # pydantic-settings BaseSettings: typed configuration from environment variables, validated at startup instead of failing at 3am
topic::fastapi::structure::settings-cache # @lru_cache on get_settings, injected with Depends: one instance, still overridable in tests
topic::fastapi::structure::env-file       # .env for local development only; in containers the environment IS the config — never ship a .env into an image
topic::fastapi::structure::versioning     # API versioning by router prefix (/v1, /v2): two routers, shared services, and an explicit deprecation window
topic::fastapi::structure::circular       # circular imports: the usual cause is models importing routers or a shared `app` object — routers must not import main
```

---

## Deployment and Operations

```
topic::fastapi::deploy::uvicorn           # uvicorn main:app: the ASGI server; FastAPI itself does not serve anything
topic::fastapi::deploy::fastapi-cli       # `fastapi run` (production) and `fastapi dev` (reload): the CLI from fastapi[standard], a thin wrapper over uvicorn
topic::fastapi::deploy::reload-dev-only   # --reload watches the filesystem and restarts: development only, and a common accidental production setting
topic::fastapi::deploy::workers           # multiple worker processes for CPU parallelism; ~one per core as a starting point, then measure
topic::fastapi::deploy::one-per-container # in Kubernetes prefer ONE process per container and scale with replicas — the orchestrator already does what --workers does, with health checks
topic::fastapi::deploy::gunicorn          # gunicorn -k uvicorn.workers.UvicornWorker: the older supervisor-plus-worker setup, still common outside orchestrated environments
topic::fastapi::deploy::docker            # container image: slim base, non-root user, dependencies installed as a separate layer, no --reload, explicit port
topic::fastapi::deploy::proxy-headers     # behind a proxy: --proxy-headers and --forwarded-allow-ips, or every client IP in the logs is the load balancer's
topic::fastapi::deploy::root-path         # root_path when the proxy strips a prefix — the fix for "the API works but /docs 404s and Try-it-out hits the wrong URL"
topic::fastapi::deploy::static-files      # StaticFiles works, but a CDN or the reverse proxy should serve assets — every static request otherwise consumes a worker
topic::fastapi::deploy::timeouts          # timeouts everywhere: client, proxy, server keep-alive, and outbound calls — an endpoint with no outbound timeout is an outage waiting for a slow dependency
topic::fastapi::deploy::uvloop            # uvloop and httptools (installed with the standard extra) replace the stdlib loop and parser for a measurable throughput gain
topic::fastapi::deploy::health            # /health (process alive) and /ready (dependencies reachable) as separate endpoints, both cheap and unauthenticated
topic::fastapi::deploy::config-env        # twelve-factor config: everything environment-driven, one image promoted across environments, no per-environment branches in code
```

---

## Observability

```
topic::fastapi::obs::structured-logs      # structured JSON logs: one event per line with fields, not formatted prose — the only form a log aggregator can query
topic::fastapi::obs::correlation-id       # correlation ID per request, propagated to downstream calls and included in every log line and error response
topic::fastapi::obs::access-logs          # uvicorn's access log is separate from your application logger: configure both, or half the picture is missing
topic::fastapi::obs::otel                 # OpenTelemetry FastAPI/ASGI instrumentation: automatic server spans, with the client libraries instrumented to continue the trace
topic::fastapi::obs::native-otel          # native OpenTelemetry (0.142); exporter auto-setup is opt-in: FASTAPI_OTEL_AUTO_CONFIGURE=true or telemetry={"auto_configure": True}
topic::fastapi::obs::metrics              # RED metrics per endpoint — request rate, error rate, duration histogram — as the default service dashboard
topic::fastapi::obs::route-labels         # label metrics and spans with the ROUTE TEMPLATE (/users/{id}), never the raw path — raw paths explode cardinality
topic::fastapi::obs::error-tracking       # exception tracking (Sentry or equivalent) with the request context attached; 500s should page, 422s should not
topic::fastapi::obs::health-vs-ready      # liveness restarts the process, readiness removes it from the load balancer — wiring them the same way causes restart storms
topic::fastapi::obs::pii                  # never log request bodies or Authorization headers wholesale: redact at the logging layer, not at each call site
topic::fastapi::obs::loop-lag             # event-loop lag and threadpool saturation are the FastAPI-specific signals — CPU and memory look fine while latency doubles
```

---

## WebSockets and Streaming

```
topic::fastapi::ws::endpoint              # @app.websocket("/ws"): a WebSocket route; the function receives a WebSocket object instead of returning a response
topic::fastapi::ws::lifecycle             # await websocket.accept(), then receive_text/receive_json in a loop, and handle WebSocketDisconnect as the normal ending
topic::fastapi::ws::deps                  # dependencies work in WebSocket routes, but query parameters and headers are the only auth channel — browsers cannot set headers on the handshake
topic::fastapi::ws::exceptions            # HTTPException does not apply once connected: reject before accept, or close with a code (WebSocketException / close(code=1008))
topic::fastapi::ws::connection-manager    # a connection manager holding active sockets: fine for one process, wrong the moment there are two replicas
topic::fastapi::ws::scaling               # scaling WebSockets needs an external bus (Redis pub/sub, NATS) plus sticky routing — the in-memory example does not survive a second pod
topic::fastapi::ws::streaming-response    # StreamingResponse over an async generator: chunked HTTP output for exports and proxied downloads
topic::fastapi::ws::sse                   # server-sent events, the hand-rolled form: StreamingResponse with text/event-stream; since 0.135 prefer EventSourceResponse (see ws::event-source-response)
topic::fastapi::ws::event-source-response # response_class=EventSourceResponse with yield; ServerSentEvent(data=, event=, id=, retry=) from fastapi.sse (0.135)
topic::fastapi::ws::llm-stream            # LLM token streaming: SSE or chunked responses, flush per token, and handle client disconnect so generation stops
topic::fastapi::ws::proxy-buffering       # proxies buffer and time out streams: disable buffering and raise read timeouts, or streaming works locally and stalls in production
```

---

## Starlette Underneath

```
topic::fastapi::starlette::subclass       # FastAPI subclasses Starlette's application: routing, middleware, responses, and the test client are all Starlette's
topic::fastapi::starlette::request        # Request: the raw request object — method, url, headers, client, and the awaitable body; declare it when you need what the signature cannot express
topic::fastapi::starlette::request-state  # request.state: per-request scratch space, the correct place for middleware to stash a correlation ID or a tenant
topic::fastapi::starlette::responses      # every Response class is Starlette's — FastAPI adds the response MODEL layer on top, not the responses themselves
topic::fastapi::starlette::middleware     # the middleware stack, CORS, GZip, and TrustedHost are Starlette's; FastAPI re-exports them unchanged
topic::fastapi::starlette::test-client    # TestClient is Starlette's httpx-based client — its behavior and quirks are documented there, not in the FastAPI docs
topic::fastapi::starlette::static         # StaticFiles and Jinja2Templates come from Starlette: FastAPI can render HTML, it just is not what it is for
topic::fastapi::starlette::background     # starlette.background.BackgroundTask attached to a Response, versus FastAPI's injected BackgroundTasks — two APIs, same mechanism
topic::fastapi::starlette::mount-asgi     # mount(): any ASGI app under a path, and WSGIMiddleware for a Flask or Django app — the incremental migration route
topic::fastapi::starlette::version-couple # FastAPI pins a Starlette range: an unexpected Starlette upgrade changes middleware and TestClient behavior under you
```

---

## Pydantic Underneath

```
topic::fastapi::pydantic::model-is-schema # one class is three things: the parser, the runtime type, and the JSON Schema FastAPI embeds in OpenAPI
```

---

## FastAPI vs the Alternatives

```
topic::fastapi::vs::flask                 # vs Flask: WSGI and synchronous, no validation, no schema, no DI — Flask needs extensions for what FastAPI does in the signature
topic::fastapi::vs::django                # vs Django/DRF: Django brings ORM, admin, auth, and migrations; FastAPI brings none of them and is faster to a typed JSON API
topic::fastapi::vs::starlette-raw         # vs raw Starlette: Starlette IS the layer underneath — drop to it when validation and docs are overhead rather than value
topic::fastapi::vs::litestar              # vs Litestar: same niche, more batteries (DI, DTOs, plugins), smaller community — a genuine alternative rather than a niche one
topic::fastapi::vs::spring                # vs Spring Boot: annotations and a container versus type hints and a function signature; both generate OpenAPI, only one starts in 200ms
topic::fastapi::vs::node                  # vs Express/NestJS: comparable I/O throughput, with validation and schema generation built in rather than assembled from packages
topic::fastapi::vs::performance-claim     # read the benchmarks honestly: the wins are I/O-bound and framework-overhead measurements — your database is still the bottleneck
topic::fastapi::vs::when-not              # when not to use it: server-rendered applications, CPU-heavy workloads, teams that need an admin and an ORM on day one
```

---

## Gotchas and Common Pitfalls

```
topic::fastapi::gotchas::blocking-async   # ONE blocking call in an `async def` endpoint degrades the entire process — the defining FastAPI production failure
topic::fastapi::gotchas::route-order      # /users/{id} declared before /users/me swallows "me" as an id — a 422 or a 404 that looks like a database problem
topic::fastapi::gotchas::direct-response  # returning a Response or a raw dict skips the response model: filtering, validation, and the security guarantee all disappear
topic::fastapi::gotchas::orm-leak         # returning an ORM object with a permissive response model exposes every column, including password hashes and internal flags
topic::fastapi::gotchas::422-not-400      # validation failures are 422, not 400 — client code and gateway rules written for 400 will not match
topic::fastapi::gotchas::optional-required # Optional[str] with no default is still REQUIRED — the annotation permits null, the missing default demands presence
topic::fastapi::gotchas::mutable-default  # a mutable default (list, dict, or a model instance) as a parameter default is shared across requests — the classic Python trap with a blast radius
topic::fastapi::gotchas::cors-wildcard    # allow_origins=["*"] with allow_credentials=True is rejected by browsers — the config looks permissive and blocks everything
topic::fastapi::gotchas::background-lost  # background tasks vanish on restart, deploy, or crash, with no retry and no record — they are not a job queue
topic::fastapi::gotchas::dep-cache        # per-request dependency caching means a dependency with side effects runs once, not per use — surprising when it was meant to run per call
topic::fastapi::gotchas::yield-after-response # code after `yield` in a dependency runs after the response is sent: exceptions there cannot change the status the client already got
topic::fastapi::gotchas::threadpool-exhaust # too many `def` endpoints under load saturate the 40-worker threadpool; requests queue while CPU sits idle
topic::fastapi::gotchas::pydantic-v1      # tutorials and Stack Overflow answers are full of Pydantic v1 (`@validator`, `.dict()`, `orm_mode`) — the code imports fine and behaves differently
topic::fastapi::gotchas::on-event         # @app.on_event is deprecated but still works, so nothing warns loudly — new code silently copies the old pattern
topic::fastapi::gotchas::multipart        # forms and uploads fail at startup without `python-multipart` — an install problem that reads like a code problem
topic::fastapi::gotchas::upload-memory    # File() reads the whole upload into memory; UploadFile spools to disk — the difference between a large upload and an OOM kill
topic::fastapi::gotchas::reload-prod      # --reload in production: a filesystem watcher, extra processes, and unpredictable restarts under load
topic::fastapi::gotchas::root-path        # a missing root_path behind an ingress: the API works, the docs 404, and every generated URL points at the wrong prefix
topic::fastapi::gotchas::testclient-lifespan # TestClient used without `with` never runs lifespan — tests fail on a None client that production would have created
topic::fastapi::gotchas::middleware-exc   # exception handlers do not catch exceptions raised inside middleware — the custom error envelope silently becomes a bare 500
topic::fastapi::gotchas::204-body         # returning a body with status_code=204 produces a malformed response — 204 means no content, literally
topic::fastapi::gotchas::global-state     # in-memory caches and counters are PER WORKER: with four workers a cached value is right a quarter of the time
topic::fastapi::gotchas::sync-db-async-ep # an async endpoint calling a sync ORM session is blocking, and load tests with one user will never reveal it
topic::fastapi::gotchas::annotated-mixing # mixing Annotated and default-value parameter styles in one codebase: both work, and the difference in required-ness is easy to misread
```

---

## Tooling

```
topic::fastapi::tools::fastapi-cli        # the `fastapi` command: `dev` for reload, `run` for production; it finds the app object itself
topic::fastapi::tools::standard-extra     # fastapi[standard]: bundles uvicorn, the CLI, httpx, jinja2, python-multipart, email-validator — the minimal `fastapi` install has none of them
topic::fastapi::tools::uvicorn            # uvicorn as the server, with uvloop and httptools; the flags that matter are workers, proxy-headers, and timeouts
topic::fastapi::tools::pydantic-settings  # pydantic-settings: typed configuration from environment, .env, and secrets directories, validated at import time
topic::fastapi::tools::sqlmodel-alembic   # SQLModel or SQLAlchemy plus Alembic: the persistence stack most services converge on
topic::fastapi::tools::httpx              # httpx: the async HTTP client for outbound calls AND the transport behind TestClient — one library on both sides
topic::fastapi::tools::pytest             # pytest with TestClient, fixtures for the app and database, and dependency_overrides for substitution
topic::fastapi::tools::schemathesis       # Schemathesis: contract and property-based testing driven by the generated schema
topic::fastapi::tools::client-gen         # OpenAPI client generators (openapi-ts, hey-api, openapi-generator): the frontend and the service stay in sync by construction
topic::fastapi::tools::ruff-mypy          # Ruff and mypy: the annotations FastAPI reads are the same ones the type checker verifies — cheap correctness
topic::fastapi::tools::otel-instrument    # opentelemetry-instrumentation-fastapi: traces without touching handler code
topic::fastapi::tools::typer-companion    # Typer for the service's admin CLI: same author, same type-hint model, sharing the service layer the endpoints use
```

---

## Real-World Patterns

```
topic::fastapi::patterns::thin-endpoints  # thin endpoints: parse, authorize, delegate, return — business logic in service functions that are testable without HTTP
topic::fastapi::patterns::current-user    # CurrentUser = Annotated[User, Depends(get_current_user)] imported everywhere: authentication as a type
topic::fastapi::patterns::pagination      # pagination as a dependency: limit/offset (or cursor) validated once, injected into every list endpoint
topic::fastapi::patterns::cursor          # cursor pagination for large or mutating collections — offset pagination drifts and gets slower as the offset grows
topic::fastapi::patterns::envelope        # one error envelope for every failure, including overridden validation errors, documented in `responses` and asserted in tests
topic::fastapi::patterns::idempotency     # Idempotency-Key on unsafe operations: store the key with the result so a retried POST does not double-charge
topic::fastapi::patterns::request-logging # request logging middleware: method, route template, status, duration, correlation ID — never the full body
topic::fastapi::patterns::health-split    # /health and /ready as separate endpoints with different checks, both excluded from the schema and from auth
topic::fastapi::patterns::crud-router     # a generic CRUD router factory: worth it for many identical resources, harmful the moment endpoints start diverging
topic::fastapi::patterns::fan-out         # fan-out endpoint: asyncio.gather over independent upstream calls with per-call timeouts and partial-failure handling
topic::fastapi::patterns::llm-stream      # LLM proxy endpoint: stream tokens over SSE, cancel generation on disconnect, and keep the upstream key server-side
topic::fastapi::patterns::upload-storage  # uploads go to object storage, ideally via a presigned URL — the API takes the metadata, not the bytes
topic::fastapi::patterns::webhook         # webhook receiver: verify the signature, enqueue the work, return 200 fast — providers retry on timeout and duplicate on slowness
topic::fastapi::patterns::bff             # backend-for-frontend: one FastAPI service aggregating internal APIs, shaping responses for one client, with a generated typed client
topic::fastapi::patterns::internal-service # internal service template: settings, lifespan clients, routers, health endpoints, structured logs, OTel — copied once, then reused
```

---

## Bloom's Guidance

### Bloom's — the most common gap for FastAPI

FastAPI decks fill with `bloom::remember` cards because the API is small and quotable — which decorator, which
parameter helper, which exception class. That half is nearly free, and it is also the half that stops helping after
week two. The widest gap is `bloom::analyze`, and for FastAPI it is almost always **layer diagnosis**: the framework
hides which of Starlette, Pydantic, the DI resolver, or the event loop is in charge at a given moment, so failures
show up somewhere other than their cause. One endpoint gets slow and every endpoint gets slow; a field that the
response model should have stripped appears in the payload; the docs 404 behind the ingress; a test passes because
`TestClient` was never used as a context manager. `bloom::apply` is the next gap — building a service with routers, a
session dependency, an auth dependency, an error envelope, and tests, which is where copying the tutorial stops
working. `bloom::understand` is narrower but load-bearing: knowing that `def` means threadpool and `async def` means
event loop explains most of the framework's production behavior. `bloom::evaluate` shows up in the choices FastAPI
deliberately leaves open — session strategy, background tasks versus a real queue, SQLModel versus separate schemas,
and how much of the response shape belongs in the type system.

| Level               | Example card type                                                                                                                                             |
|---------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What is the difference between `Depends()` and `Security()`?                                                                                                  |
| `bloom::understand` | Why does a `def` path operation not block the event loop, and what does it consume instead?                                                                   |
| `bloom::apply`      | Build a router with a session dependency, a `CurrentUser` dependency, a 201 create endpoint with separate input/output models, and a test that overrides both |
| `bloom::analyze`    | Under load, p99 latency on every endpoint rises together while CPU stays at 30%. List the FastAPI-specific causes and how to distinguish them                 |
| `bloom::evaluate`   | A service sends confirmation emails after signup. Evaluate `BackgroundTasks` against a task queue and recommend one with criteria                             |
