# HTTP Tag Taxonomy

Tag taxonomy for the HTTP protocol — the wire-level protocol itself, all
versions including HTTP/2 and HTTP/3 — following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::http` — all protocol-level HTTP knowledge lives under this
single root. Search with `tag:topic::http*` to find every card in the ecosystem.

**Scope:** The HTTP protocol stack from the wire up: URI structure, message format, methods, status codes, header
semantics, content negotiation, caching, conditional and range requests, compression, redirects, authentication
schemes, cookies, CORS, security headers, connection management, HTTP/0.9 through HTTP/3 (binary framing,
multiplexing, HPACK / QPACK, server push and its deprecation), proxy behaviour, performance tuning, and debugging on
the wire. The file also owns TLS under `tls::*`: the HTTPS-facing side (HTTPS, ALPN, HSTS, mixed content, 0-RTT) and
TLS itself — what it guarantees, cipher suites and forward secrecy, the TLS 1.2 and 1.3 handshakes, session resumption
and mutual TLS, X.509 certificates and PKI, revocation, server configuration, and the classic attacks. The file is
protocol-focused: where the protocol crosses into API design (e.g. RFC 7807 Problem Details), the subject is co-owned
with `rest.md`, so pick the file that matches the card's emphasis.

**Version:** the current HTTP RFC stack: RFC 9110 (Semantics), RFC 9111 (Caching), RFC 9112 (HTTP/1.1), RFC 9113
(HTTP/2), and RFC 9114 (HTTP/3), published 2022 and replacing the earlier 7230–7235 series. Tags reference the
canonical RFCs where useful. TLS covers TLS 1.2 and TLS 1.3 (RFC 8446); SSL 2.0/3.0 only as history.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Methods, status codes, headers, caching, HTTP/2, HTTP/3, and TLS each justify a third level. Exception: the
TLS internals go one level deeper, to four counting the root — `tls::concepts`, `tls::handshake`, `tls::cert`,
`tls::pki`, `tls::config`, and `tls::attack` (`topic::http::tls::handshake::tls13`).

**Related files:**

- `rest.md` — `topic::rest::*` owns the REST architectural style and API design idioms (HATEOAS, resource URLs,
  versioning); co-owns Problem Details
- `oauth2.md` — `topic::oauth2::*` owns OAuth 2.0 and OpenID Connect mechanics above HTTP; this file keeps the
  `Authorization` header schemes and mutual TLS as a transport mechanism
- `linux.md` — `topic::linux::proxy::*` owns the nginx, Envoy, and HAProxy implementations, `topic::linux::curl::*`
  the primary HTTP debugging tool, and `topic::linux::openssl::*` the `openssl` command (keys, CSRs, CA workflow, TLS
  debugging); this file keeps the protocol, TLS, and PKI concepts

---

## Table of Contents

- [Fundamentals](#fundamentals)
- [URIs and URLs](#uris-and-urls)
- [Message Format](#message-format)
- [Methods](#methods)
- [Status Codes](#status-codes)
- [Headers](#headers)
- [Content Negotiation](#content-negotiation)
- [Caching](#caching)
- [Conditional Requests](#conditional-requests)
- [Range Requests](#range-requests)
- [Compression](#compression)
- [Redirects](#redirects)
- [Authentication](#authentication)
- [Cookies](#cookies)
- [CORS](#cors)
- [Security Headers](#security-headers)
- [Connection Management](#connection-management)
- [HTTP/0.9 and HTTP/1.0](#http09-and-http10)
- [HTTP/1.1](#http11)
- [HTTP/2](#http2)
- [HTTP/3](#http3)
- [HTTPS and TLS](#https-and-tls)
- [Proxies and Intermediaries](#proxies-and-intermediaries)
- [Performance](#performance)
- [Debugging and Tooling](#debugging-and-tooling)
- [Bloom's Guidance](#blooms-guidance)

---

## Fundamentals

```
topic::http::fundamentals::overview         # HTTP: stateless, request-response, application-layer protocol; runs over TCP (1.x/2) or QUIC (3)
topic::http::fundamentals::layer            # OSI layer 7 application protocol; below it: TCP/QUIC transport, IP network, TLS optionally
topic::http::fundamentals::stateless        # each request independent; state pushed to client (cookies) or resource (server DB)
topic::http::fundamentals::request-response # client initiates request; server returns response; one round trip per pair (1.x)
topic::http::fundamentals::client-server    # asymmetric model: clients drive, servers respond; servers do not initiate (until WebSocket / SSE / push)
topic::http::fundamentals::text-vs-binary   # HTTP/1.x is text-on-wire; HTTP/2 and HTTP/3 are binary-framed
topic::http::fundamentals::rfc-9110         # RFC 9110: HTTP Semantics — version-independent definition of methods, codes, headers
topic::http::fundamentals::rfc-stack        # RFC 9110 (Semantics), 9111 (Caching), 9112 (HTTP/1.1), 9113 (HTTP/2), 9114 (HTTP/3)
topic::http::fundamentals::iana-registry    # IANA registries: methods, status codes, header field names, media types — extensible
topic::http::fundamentals::idempotent       # idempotent: GET, HEAD, OPTIONS, PUT, DELETE — repeated calls produce same observable result
topic::http::fundamentals::safe             # safe: GET, HEAD, OPTIONS — no observable side effects (intent, not enforcement)
topic::http::fundamentals::cacheable        # cacheable: GET, HEAD by default; POST cacheable when explicitly marked
```

---

## URIs and URLs

```
topic::http::uri::structure                 # scheme://userinfo@host:port/path?query#fragment — RFC 3986 generic syntax
topic::http::uri::scheme                    # http vs https; case-insensitive; ws/wss for WebSocket; future schemes via IANA
topic::http::uri::authority                 # authority component: host + optional port; user:pass@ deprecated for HTTP
topic::http::uri::host                      # host: registered name, IPv4 dotted-quad, or [IPv6] in brackets
topic::http::uri::port                      # default ports: 80 (http), 443 (https); explicit port overrides default
topic::http::uri::path                      # path: hierarchical; %-encoded for reserved characters; case-sensitive (servers may relax)
topic::http::uri::query                     # query string: key=value pairs joined by &; encoding rules for reserved characters
topic::http::uri::fragment                  # fragment (#...): never sent to server; client-side anchor / SPA route
topic::http::uri::percent-encoding          # %-encoding: %XX hex; reserved characters delimited per component
topic::http::uri::reserved                  # reserved set: gen-delims (:/?#[]@) + sub-delims (!$&'()*+,;=)
topic::http::uri::idn                       # internationalised domain names: Punycode (xn--) on the wire
topic::http::uri::iri                       # IRI (RFC 3987): allows Unicode; converted to URI for HTTP transport
topic::http::uri::normalisation             # case normalisation, percent-encoding normalisation, path /./ and /../ resolution
topic::http::uri::relative-vs-absolute      # absolute (https://host/path) vs relative (/path or ../path) reference resolution
topic::http::uri::vs-uri-vs-url-vs-urn      # URI is the umbrella; URL = URI with locator; URN = URI with name (urn:isbn:...)
topic::http::uri::length-limit              # no spec limit but practical limits: 8 KiB common server cap; browser limits ~2000 bytes
```

---

## Message Format

```
topic::http::msg::structure                 # request: start-line + headers + CRLF + body; response: status-line + headers + CRLF + body
topic::http::msg::request-line              # method SP request-target SP HTTP-version CRLF
topic::http::msg::status-line               # HTTP-version SP status-code SP reason-phrase CRLF
topic::http::msg::header-syntax             # field-name ":" OWS field-value OWS CRLF; case-insensitive name; ASCII value (with encoding rules)
topic::http::msg::crlf                      # line endings are CRLF (\r\n); strict in HTTP/1.1; binary-framed in 2/3
topic::http::msg::body-framing              # how the body is delimited: Content-Length, Transfer-Encoding: chunked, or close
topic::http::msg::content-length            # Content-Length: byte length of body; required when chunked not used and body present
topic::http::msg::chunked                   # Transfer-Encoding: chunked — size-prefixed chunks, terminated by 0-length chunk + trailers
topic::http::msg::trailers                  # trailer fields after chunked body; signalled via TE: trailers and Trailer header
topic::http::msg::field-folding             # obsolete header line folding (CR LF SP/HTAB); rejected by modern parsers
topic::http::msg::request-target            # forms: origin-form (/path), absolute-form (full URL — proxies), authority-form (CONNECT), asterisk-form (OPTIONS *)
topic::http::msg::reason-phrase             # reason-phrase is informational only; HTTP/2 and HTTP/3 omit it entirely
topic::http::msg::pseudo-headers            # HTTP/2/3 pseudo-headers: :method, :scheme, :authority, :path, :status — must precede regular headers
topic::http::msg::request-smuggling         # CL.TE / TE.CL request smuggling: when front-end and back-end disagree on body framing — security class
```

---

## Methods

```
topic::http::method::get                    # GET: retrieve representation; safe, idempotent, cacheable; no body conventionally
topic::http::method::head                   # HEAD: same as GET without body; for metadata, cache validation, link checks
topic::http::method::post                   # POST: process request entity; non-idempotent, not safe; conditionally cacheable
topic::http::method::put                    # PUT: replace target resource with request body; idempotent, not safe
topic::http::method::patch                  # PATCH (RFC 5789): partial update; not idempotent by default; not safe
topic::http::method::delete                 # DELETE: remove target resource; idempotent, not safe
topic::http::method::options                # OPTIONS: communicate options for the resource; safe, idempotent, used for CORS preflight
topic::http::method::connect                # CONNECT: establish tunnel via proxy (mainly for HTTPS-through-HTTP-proxy)
topic::http::method::trace                  # TRACE: loopback test; reflects received request; widely disabled (XST attack vector)
topic::http::method::extension              # custom methods (PROPFIND, MKCOL — WebDAV); IANA registry for new methods
topic::http::method::idempotency-key        # Idempotency-Key header for safe POST retries; convention not in core HTTP spec
```

---

## Status Codes

```
topic::http::status::families               # 1xx informational, 2xx success, 3xx redirect, 4xx client error, 5xx server error
topic::http::status::1xx                    # 100 Continue, 101 Switching Protocols, 102 Processing, 103 Early Hints
topic::http::status::100-continue           # 100 Continue: response to Expect: 100-continue; lets client withhold body until server agrees
topic::http::status::101-switching          # 101 Switching Protocols: response to Upgrade header (e.g. WebSocket handshake)
topic::http::status::103-early-hints        # 103 Early Hints (RFC 8297): preload hints before final response — H2/H3 friendly alternative to push
topic::http::status::2xx                    # 200 OK, 201 Created, 202 Accepted, 204 No Content, 205 Reset, 206 Partial Content, 207 Multi-Status
topic::http::status::200                    # 200 OK: success with body; the universal default success
topic::http::status::201                    # 201 Created: new resource created; Location header points to it
topic::http::status::202                    # 202 Accepted: accepted for processing; outcome async, often paired with polling
topic::http::status::204                    # 204 No Content: success, no body; common for DELETE and PUT
topic::http::status::206                    # 206 Partial Content: response to Range request; Content-Range header required
topic::http::status::3xx                    # 300, 301, 302, 303, 304, 307, 308 — distinct semantics; do not conflate
topic::http::status::301-308                # 301 Moved Permanently vs 308 Permanent Redirect — 308 preserves method/body
topic::http::status::302-307                # 302 Found vs 307 Temporary Redirect — 307 preserves method/body; 302 historically degrades to GET
topic::http::status::303                    # 303 See Other: PRG pattern — POST + 303 redirect → GET on the new resource
topic::http::status::304                    # 304 Not Modified: response to conditional GET; no body; cache validates against ETag/Last-Modified
topic::http::status::4xx                    # client errors: 400, 401, 403, 404, 405, 406, 408, 409, 410, 411, 413, 414, 415, 422, 425, 428, 429, 431, 451
topic::http::status::400                    # 400 Bad Request: malformed request; catch-all when nothing more specific applies
topic::http::status::401                    # 401 Unauthorized (misnamed): authentication required or failed; WWW-Authenticate header required
topic::http::status::403                    # 403 Forbidden: authenticated but not authorised; do not invite re-authentication
topic::http::status::404                    # 404 Not Found: resource does not exist (or is hidden by 403/401 leakage policy)
topic::http::status::405                    # 405 Method Not Allowed: method not supported on this resource; Allow header required
topic::http::status::406                    # 406 Not Acceptable: cannot satisfy Accept-* preferences; rare in practice
topic::http::status::409                    # 409 Conflict: resource state conflict (concurrent edit, duplicate key)
topic::http::status::410                    # 410 Gone: resource intentionally removed; signals to crawlers more strongly than 404
topic::http::status::413                    # 413 Content Too Large: request entity exceeds server limit (renamed from "Payload Too Large")
topic::http::status::415                    # 415 Unsupported Media Type: content type not accepted by the resource
topic::http::status::422                    # 422 Unprocessable Content: well-formed request but semantically invalid (validation errors)
topic::http::status::425                    # 425 Too Early: refuses to risk processing replayed early data (TLS 1.3 0-RTT)
topic::http::status::428                    # 428 Precondition Required: server requires conditional request to prevent lost-update
topic::http::status::429                    # 429 Too Many Requests: rate limited; Retry-After header signals back-off
topic::http::status::431                    # 431 Request Header Fields Too Large
topic::http::status::451                    # 451 Unavailable For Legal Reasons (Fahrenheit 451)
topic::http::status::5xx                    # server errors: 500, 501, 502, 503, 504, 505, 507, 508, 511
topic::http::status::500                    # 500 Internal Server Error: unhandled exception; never expose stack traces
topic::http::status::501                    # 501 Not Implemented: method or feature not implemented; rare on production APIs
topic::http::status::502                    # 502 Bad Gateway: upstream returned invalid response to the gateway/proxy
topic::http::status::503                    # 503 Service Unavailable: overloaded or under maintenance; Retry-After encouraged
topic::http::status::504                    # 504 Gateway Timeout: upstream did not respond within gateway's deadline
topic::http::status::511                    # 511 Network Authentication Required: captive portals
topic::http::status::extension              # registering new status codes via IANA; clients should fall back to class semantics
```

---

## Headers

```
topic::http::header::categories             # general, request, response, entity (representation) — RFC 9110 preferred grouping
topic::http::header::case                   # field names case-insensitive; HTTP/2 and HTTP/3 require lowercase on the wire
topic::http::header::comma-list             # multi-value headers: comma-separated list; folded order preserved by intermediaries
topic::http::header::structured-fields      # RFC 8941 Structured Fields: typed values (Item, List, Dictionary) — modern header design
topic::http::header::host                   # Host: required in HTTP/1.1; absent or duplicate → 400; replaced by :authority in HTTP/2/3
topic::http::header::user-agent             # User-Agent: client identification; abused for sniffing; freezing on the platform side
topic::http::header::referer                # Referer (sic): URL of the referring page; controlled by Referrer-Policy
topic::http::header::accept                 # Accept: media types preferred for response body; q-values for preference order
topic::http::header::accept-language        # Accept-Language: language preference; locale fallback rules
topic::http::header::accept-encoding        # Accept-Encoding: compression algorithms client supports (gzip, br, zstd, deflate)
topic::http::header::content-type           # Content-Type: media type of the body; charset parameter for text types
topic::http::header::content-length         # Content-Length: byte count of body; mutually exclusive with Transfer-Encoding: chunked
topic::http::header::content-disposition    # Content-Disposition: inline vs attachment; filename for downloads
topic::http::header::content-language       # Content-Language: natural language of the representation
topic::http::header::content-encoding       # Content-Encoding: end-to-end encoding of the body (gzip, br, zstd)
topic::http::header::transfer-encoding      # Transfer-Encoding: hop-by-hop encoding (chunked, identity); HTTP/1.1 only
topic::http::header::location               # Location: target URL for redirects (3xx) and resource creation (201)
topic::http::header::date                   # Date: server-side timestamp for the response; required on most responses
topic::http::header::server                 # Server: identification string; often suppressed for security
topic::http::header::expect                 # Expect: 100-continue — opt-in handshake before body upload
topic::http::header::link                   # Link (RFC 8288): typed relations to other resources (next, prev, preload)
topic::http::header::retry-after            # Retry-After: HTTP-date or seconds; paired with 429, 503, 3xx redirects sometimes
topic::http::header::allow                  # Allow: methods accepted on the resource; required on 405 responses
topic::http::header::vary                   # Vary: response varies on these request headers; key for caching correctness
topic::http::header::warning                # Warning header: deprecated in RFC 9110; do not use
topic::http::header::custom-x-prefix        # X- prefix custom headers: discouraged since RFC 6648; prefer registered names or vendor-specific
topic::http::header::forwarded              # Forwarded (RFC 7239): standard replacement for X-Forwarded-* (For, By, Proto, Host)
topic::http::header::x-forwarded            # X-Forwarded-For / -Proto / -Host: legacy proxy headers; trust only from known proxies
topic::http::header::server-timing          # Server-Timing: latency metrics from server stages; visible in browser devtools
topic::http::header::accept-ranges          # Accept-Ranges: bytes — declares range request support
topic::http::header::age                    # Age: time in seconds since cache stored the response; cache-relative
topic::http::header::via                    # Via: appended by each intermediary; trace request path through proxies
```

---

## Content Negotiation

```
topic::http::neg::concept                   # content negotiation: client and server agree on representation; server-driven (Accept) is dominant
topic::http::neg::server-driven             # server-driven: client sends Accept-*; server picks best representation; signals via Vary
topic::http::neg::agent-driven              # agent-driven (300 Multiple Choices): server returns options, client chooses — rarely used
topic::http::neg::reactive                  # reactive negotiation: same as agent-driven (RFC 9110 terminology)
topic::http::neg::transparent               # transparent negotiation: combines server-driven with cache participation; rare
topic::http::neg::quality                   # quality values (q=): 0.0–1.0; Accept: text/html;q=0.9, */*;q=0.5
topic::http::neg::media-type                # MIME media type: type/subtype + parameters (charset, boundary)
topic::http::neg::language                  # language tags: BCP 47 (en-US, zh-Hant); fallback by truncation
topic::http::neg::charset                   # charset parameter on Content-Type; UTF-8 the universal default
topic::http::neg::vary-correctness          # Vary header: caches must key on listed request headers; missing Vary causes wrong cache hits
topic::http::neg::client-hints              # Client Hints (RFC 8942): Sec-CH-* headers for opt-in negotiation; replaces UA sniffing
topic::http::neg::accept-patch              # Accept-Patch: server advertises supported PATCH document formats (json-patch, merge-patch)
topic::http::neg::accept-post               # Accept-Post: media types accepted in POST request bodies
```

---

## Caching

```
topic::http::cache::overview                # caching: store responses for reuse; reduce latency, bandwidth, server load — RFC 9111
topic::http::cache::shared-vs-private       # shared cache (CDN, proxy) vs private cache (browser); Cache-Control: public/private
topic::http::cache::freshness               # freshness lifetime: max-age, Expires, or heuristic (≈10% of Last-Modified age)
topic::http::cache::staleness               # response stale once age > freshness lifetime; may still serve stale per directive
topic::http::cache::cache-control           # Cache-Control: directive list; primary cache control mechanism
topic::http::cache::cc::max-age             # max-age=N: freshness lifetime in seconds; overrides Expires
topic::http::cache::cc::s-maxage            # s-maxage=N: shared caches only; overrides max-age and Expires
topic::http::cache::cc::no-cache            # no-cache: must revalidate before using cached copy (not "do not cache")
topic::http::cache::cc::no-store            # no-store: do not store the response anywhere; the strongest no-cache directive
topic::http::cache::cc::public-private      # public: any cache may store; private: shared caches must not store
topic::http::cache::cc::must-revalidate     # must-revalidate: once stale, must validate; cannot serve stale on origin error
topic::http::cache::cc::proxy-revalidate    # proxy-revalidate: like must-revalidate but only for shared caches
topic::http::cache::cc::immutable           # immutable: representation will not change during freshness lifetime; suppress revalidation
topic::http::cache::cc::stale-while-revalidate # stale-while-revalidate=N (RFC 5861): serve stale up to N seconds while revalidating
topic::http::cache::cc::stale-if-error      # stale-if-error=N: serve stale on origin error within N seconds
topic::http::cache::cc::no-transform        # no-transform: forbid intermediaries from transforming the body (e.g. recompression)
topic::http::cache::cc::only-if-cached      # only-if-cached: client wants response only from cache; 504 if miss
topic::http::cache::expires                 # Expires header: HTTP-date freshness deadline; superseded by Cache-Control: max-age
topic::http::cache::pragma                  # Pragma: no-cache — HTTP/1.0 backward compatibility; ignore on responses
topic::http::cache::heuristic               # heuristic freshness: when no explicit freshness; typically 10% of (Date - Last-Modified)
topic::http::cache::vary-impact             # Vary header partitions cache by listed request headers; missing Vary risks wrong returns
topic::http::cache::poisoning               # cache poisoning: attacker manipulates cache key to serve attacker-controlled content
topic::http::cache::deception               # web cache deception: cacheable URL pattern returns sensitive private data
```

---

## Conditional Requests

```
topic::http::conditional::overview          # conditional requests: act only if precondition holds; underpins efficient cache validation
topic::http::conditional::etag              # ETag: validator token; opaque to clients; strong vs weak (W/"...")
topic::http::conditional::last-modified     # Last-Modified: HTTP-date validator; one-second resolution limits precision
topic::http::conditional::if-none-match     # If-None-Match: skip if ETag matches; 304 on match for GET, 412 for unsafe methods
topic::http::conditional::if-match          # If-Match: act only if ETag matches; 412 Precondition Failed on mismatch — lost-update prevention
topic::http::conditional::if-modified-since # If-Modified-Since: 304 if not modified since date; weaker than ETag
topic::http::conditional::if-unmodified-since # If-Unmodified-Since: complement; lost-update prevention via timestamp
topic::http::conditional::if-range          # If-Range: range request only if validator matches; otherwise full 200 response
topic::http::conditional::strong-vs-weak    # strong validator: byte-for-byte equality; weak validator: semantic equivalence
topic::http::conditional::lost-update       # lost-update problem; If-Match + ETag is the canonical fix
topic::http::conditional::optimistic-locking # ETag-based optimistic concurrency control: read-validate-write loop
```

---

## Range Requests

```
topic::http::range::overview                # Range requests: fetch byte ranges of a representation; resumable downloads, video seek
topic::http::range::request                 # Range header: bytes=START-END (inclusive), bytes=-N (suffix), comma-separated for multi-range
topic::http::range::response                # 206 Partial Content; Content-Range header indicates byte range and total length
topic::http::range::multipart               # multi-range: multipart/byteranges body with one part per requested range
topic::http::range::accept-ranges           # Accept-Ranges: bytes (server supports) or none (server does not)
topic::http::range::416                     # 416 Range Not Satisfiable: requested range outside resource length
topic::http::range::if-range                # If-Range: pair with ETag/Last-Modified; ensures range applies to expected version
topic::http::range::resumable-uploads       # resumable uploads (tus.io draft); RFC for resumable uploads in progress
```

---

## Compression

```
topic::http::compression::overview          # body compression: reduce bytes-on-wire; agreed via Accept-Encoding / Content-Encoding
topic::http::compression::gzip              # gzip (RFC 1952): DEFLATE + checksum; near-universal support
topic::http::compression::deflate           # deflate: raw or zlib-wrapped DEFLATE; ambiguity caused interop bugs; gzip preferred
topic::http::compression::brotli            # br (Brotli): better ratio than gzip; static dictionary tuned for web text
topic::http::compression::zstd              # zstd (RFC 8478 / IANA): faster compression with comparable ratio; growing adoption
topic::http::compression::identity          # identity: no compression; explicit no-compression option
topic::http::compression::transfer-vs-content # Transfer-Encoding (hop-by-hop) vs Content-Encoding (end-to-end) — compression usually Content-Encoding
topic::http::compression::breach            # BREACH attack: compression + secret + reflected input → length oracle; mitigations
topic::http::compression::tradeoffs         # CPU vs bandwidth; small bodies often hurt by compression overhead
```

---

## Redirects

```
topic::http::redirect::overview             # 3xx + Location header tells client to fetch alternate URL
topic::http::redirect::method-preservation  # 301/302 historically downgrade to GET; 307/308 preserve method and body
topic::http::redirect::301-vs-308           # 301 Moved Permanently (legacy, may degrade method); 308 Permanent Redirect (preserves)
topic::http::redirect::302-vs-307           # 302 Found vs 307 Temporary Redirect — same distinction
topic::http::redirect::303-prg              # 303 See Other: POST → 303 → GET — Post-Redirect-Get pattern avoids re-submission
topic::http::redirect::loop                 # redirect loop detection: clients limit follow count (typically 20)
topic::http::redirect::cross-origin         # cross-origin redirect: cookies, Authorization, Referer behaviour
topic::http::redirect::open-redirect        # open redirect vulnerability: untrusted Location → phishing vector
topic::http::redirect::http-to-https        # HTTP→HTTPS redirect via 301/308; combine with HSTS to prevent downgrade
```

---

## Authentication

Wire-level HTTP authentication schemes. OAuth2 / OIDC flows belong in `oauth2.md` — only the surface tied to the
HTTP `Authorization` and `WWW-Authenticate` headers is here.

```
topic::http::auth::framework                # RFC 7235: 401 + WWW-Authenticate challenge; client retries with Authorization header
topic::http::auth::www-authenticate         # WWW-Authenticate header: scheme + parameters (realm, nonce, scope)
topic::http::auth::authorization-header     # Authorization: <scheme> <credentials>
topic::http::auth::proxy-authenticate       # Proxy-Authenticate / Proxy-Authorization: 407 from proxy; mirrors WWW-Authenticate
topic::http::auth::basic                    # Basic (RFC 7617): base64(user:pass); requires HTTPS — credentials trivially decoded
topic::http::auth::digest                   # Digest (RFC 7616): challenge-response with hashed nonce; obsolete vs modern alternatives
topic::http::auth::bearer                   # Bearer (RFC 6750): Authorization: Bearer <token> — opaque or JWT; OAuth2-aligned
topic::http::auth::dpop                     # DPoP (RFC 9449): proof-of-possession bound to a key; mitigates token theft
topic::http::auth::mutual-tls               # mutual TLS: certificate-based authentication at the TLS layer; below HTTP
topic::http::auth::api-key                  # API keys: convention not in HTTP spec; pass via Authorization or custom header (not query string)
topic::http::auth::session-cookie           # session cookie: server stores state; HttpOnly + Secure + SameSite mandatory
topic::http::auth::401-vs-403               # 401: missing/invalid credentials (challenge follows); 403: authorised user denied
topic::http::auth::credential-leak          # never log Authorization header; redact in observability tools and proxies
```

---

## Cookies

```
topic::http::cookie::set-cookie             # Set-Cookie response header (one cookie per header); attributes follow name=value
topic::http::cookie::cookie                 # Cookie request header (semicolon-separated name=value pairs)
topic::http::cookie::attributes             # attributes: Domain, Path, Expires/Max-Age, Secure, HttpOnly, SameSite, Partitioned
topic::http::cookie::secure                 # Secure attribute: only sent over HTTPS; required for SameSite=None
topic::http::cookie::httponly               # HttpOnly: not accessible via document.cookie — XSS mitigation
topic::http::cookie::samesite               # SameSite: Strict, Lax (default), None — controls cross-site sending
topic::http::cookie::samesite-strict        # Strict: never sent on cross-site requests; breaks login redirects
topic::http::cookie::samesite-lax           # Lax: sent on top-level GET cross-site navigation; default in modern browsers
topic::http::cookie::samesite-none          # None: cross-site allowed; requires Secure; needed for embedded iframes / CDN auth
topic::http::cookie::partitioned            # Partitioned (CHIPS): top-level-site-keyed third-party cookie storage
topic::http::cookie::domain-path            # Domain attribute scope: parent domain matching; Path: prefix matching
topic::http::cookie::expires-vs-max-age     # Expires (HTTP-date) vs Max-Age (seconds); Max-Age takes precedence; both omitted = session cookie
topic::http::cookie::session-cookie         # session cookie: no Expires/Max-Age; lives for browser session
topic::http::cookie::rfc-6265               # RFC 6265 (and 6265bis draft): canonical cookie spec, attribute precedence
topic::http::cookie::prefix                 # __Host- and __Secure- name prefixes: enforce attribute combinations server-side
topic::http::cookie::size-limits            # ~4 KB per cookie, ~50 cookies per domain — practical browser limits
topic::http::cookie::vs-localstorage        # cookies (auto-sent, server-readable) vs localStorage (client-only, larger, manual send)
```

---

## CORS

```
topic::http::cors::overview                 # CORS (RFC and Fetch standard): controlled cross-origin reads from JS — SOP relaxation
topic::http::cors::origin                   # Origin header: scheme://host:port — the security boundary; sent on cross-origin requests
topic::http::cors::same-origin-policy       # SOP: scripts can read only same-origin responses; CORS opts in to cross-origin reads
topic::http::cors::simple-request           # simple request: GET/HEAD/POST + safelisted headers + safelisted Content-Type → no preflight
topic::http::cors::preflight                # preflight: OPTIONS with Access-Control-Request-Method/Headers; precedes non-simple requests
topic::http::cors::headers::request         # request: Origin, Access-Control-Request-Method, Access-Control-Request-Headers
topic::http::cors::headers::response        # response: Access-Control-Allow-Origin, -Methods, -Headers, -Credentials, -Expose-Headers, -Max-Age
topic::http::cors::credentials              # withCredentials: cookies/Authorization sent only when Allow-Credentials: true; Allow-Origin must be exact
topic::http::cors::wildcard                 # Allow-Origin: * forbidden when credentials are sent; must echo specific origin
topic::http::cors::max-age                  # Access-Control-Max-Age: seconds the preflight result may be cached
topic::http::cors::expose-headers           # Access-Control-Expose-Headers: which response headers JS can read
topic::http::cors::vs-csrf                  # CORS does not prevent CSRF (forms can still POST cross-origin); SameSite cookies do
topic::http::cors::private-network-access   # Private Network Access: extra preflight for public→private network requests (browser draft)
topic::http::cors::common-pitfalls          # mismatched Allow-Credentials + wildcard, missing OPTIONS, Vary: Origin missing on caches
```

---

## Security Headers

```
topic::http::sec-headers::strict-transport-security # HSTS: Strict-Transport-Security; max-age, includeSubDomains, preload
topic::http::sec-headers::content-security-policy   # CSP: directive list (default-src, script-src, etc.); nonces, hashes, strict-dynamic
topic::http::sec-headers::csp-report-only           # Content-Security-Policy-Report-Only: monitor without enforcement; report-uri / report-to
topic::http::sec-headers::x-content-type-options    # X-Content-Type-Options: nosniff — disable MIME sniffing
topic::http::sec-headers::x-frame-options           # X-Frame-Options: DENY/SAMEORIGIN — clickjacking; superseded by CSP frame-ancestors
topic::http::sec-headers::referrer-policy           # Referrer-Policy: no-referrer, same-origin, strict-origin-when-cross-origin (default)
topic::http::sec-headers::permissions-policy        # Permissions-Policy: gate browser features (geolocation, camera, etc.) per origin
topic::http::sec-headers::cross-origin-opener-policy # COOP: same-origin to isolate browsing context (Spectre mitigation)
topic::http::sec-headers::cross-origin-embedder-policy # COEP: require-corp; required for SharedArrayBuffer; with COOP enables crossOriginIsolated
topic::http::sec-headers::cross-origin-resource-policy # CORP: same-origin / same-site / cross-origin — opt-out of cross-origin loads
topic::http::sec-headers::clear-site-data           # Clear-Site-Data: cache, cookies, storage — wipe on logout
topic::http::sec-headers::expect-ct                 # Expect-CT: deprecated; CT now baked into Chrome/Firefox roots
topic::http::sec-headers::report-to                 # Report-To / Reporting-Endpoints: aggregate browser violation reports
```

---

## Connection Management

```
topic::http::conn::tcp                      # HTTP/1.x runs over TCP; connection lifecycle tightly coupled to TCP socket
topic::http::conn::handshake                # TCP 3-way handshake (SYN/SYN-ACK/ACK); +TLS handshake adds 1–2 RTTs
topic::http::conn::keep-alive               # persistent connections: HTTP/1.1 default; Connection: keep-alive (HTTP/1.0 explicit)
topic::http::conn::close                    # Connection: close — close after current response; signals end of body when no Content-Length
topic::http::conn::pipelining                # HTTP/1.1 pipelining: send multiple requests without waiting; HOL blocking → effectively dead
topic::http::conn::head-of-line             # HOL blocking: HTTP/1.1 single request per connection; HTTP/2 multiplexes within stream; QUIC eliminates TCP HOL
topic::http::conn::concurrency              # browsers cap ~6 connections per origin (HTTP/1.1); HTTP/2/3 multiplex over one
topic::http::conn::pool                     # connection pool: reuse open connections; tune idle timeout, max-size in clients
topic::http::conn::upgrade                  # Upgrade header + 101: switch protocols over the same TCP connection (WebSocket, h2c)
topic::http::conn::100-continue             # Expect: 100-continue: avoid sending body if server will reject; rare in practice
topic::http::conn::nagle-delayed-ack        # interaction of Nagle's algorithm and TCP delayed ACK can delay small POSTs
```

---

## HTTP/0.9 and HTTP/1.0

```
topic::http::v09::overview                  # HTTP/0.9 (1991): one-line GET; response is body only; historical interest
topic::http::v10::overview                  # HTTP/1.0 (RFC 1945): added headers, status codes, methods (POST/HEAD), versioning
topic::http::v10::no-host                   # no Host header: one server per IP; virtual hosts impossible — fixed in 1.1
topic::http::v10::connection-per-request    # one TCP connection per request by default — slow under modern conditions
topic::http::v10::keep-alive-extension      # Connection: keep-alive non-standard extension to v1.0 — became default in v1.1
```

---

## HTTP/1.1

```
topic::http::v11::rfc                       # RFC 9112 (2022): current HTTP/1.1 spec; obsoletes RFC 7230
topic::http::v11::host-required             # Host header mandatory; absent → 400 Bad Request
topic::http::v11::persistent-default        # connections persistent by default; close requires explicit Connection: close
topic::http::v11::chunked                   # Transfer-Encoding: chunked enables streaming without Content-Length
topic::http::v11::pipelining                # request pipelining defined but unusable in practice; superseded by HTTP/2 multiplexing
topic::http::v11::cache-validators          # ETag and Last-Modified introduced for conditional requests
topic::http::v11::content-negotiation       # full Accept/Accept-* negotiation framework
topic::http::v11::ranges                    # Range / Content-Range / 206 Partial Content / 416 — resumable downloads
topic::http::v11::method-extensions         # OPTIONS, TRACE, CONNECT introduced; PATCH later (RFC 5789)
topic::http::v11::trailer-headers           # trailer fields after chunked body; rarely used in HTTP/1.x; common in HTTP/2 (gRPC)
topic::http::v11::wire-vulnerabilities      # request smuggling family: CL.TE, TE.CL — back-end / front-end framing disagreement
```

---

## HTTP/2

```
topic::http::v2::rfc                        # RFC 9113 (2022): HTTP/2 — current spec; obsoletes RFC 7540
topic::http::v2::motivations                # head-of-line blocking, parallelism caps, header verbosity in HTTP/1.1
topic::http::v2::binary-framing             # binary framing layer; nine frame types; fixed 9-byte frame header
topic::http::v2::frame-types                # DATA, HEADERS, PRIORITY (deprecated), RST_STREAM, SETTINGS, PUSH_PROMISE, PING, GOAWAY, WINDOW_UPDATE, CONTINUATION
topic::http::v2::streams                    # stream: bidirectional sequence of frames in a connection; integer ID; client odd, server even
topic::http::v2::multiplexing               # multiplex many streams on one connection; eliminates HTTP/1.1 HOL at app layer
topic::http::v2::stream-states              # idle, reserved (local/remote), open, half-closed, closed — per-stream state machine
topic::http::v2::flow-control               # WINDOW_UPDATE per stream and per connection; default initial window 65 535 bytes
topic::http::v2::priority                   # original priority (PRIORITY frame) deprecated; replaced by RFC 9218 priority signalling header
topic::http::v2::settings                   # SETTINGS frame: HEADER_TABLE_SIZE, MAX_CONCURRENT_STREAMS, INITIAL_WINDOW_SIZE, MAX_FRAME_SIZE
topic::http::v2::hpack                      # HPACK (RFC 7541): header compression; static + dynamic table + Huffman
topic::http::v2::pseudo-headers             # :method, :scheme, :authority, :path (request); :status (response) — must precede regular headers
topic::http::v2::header-case                # header field names must be lowercase on the wire
topic::http::v2::server-push                # PUSH_PROMISE: server pre-sends resources; deprecated in browsers (Chrome removed); use 103 Early Hints instead
topic::http::v2::tcp-hol                    # TCP-level HOL blocking remains: one packet loss stalls all streams sharing the TCP connection
topic::http::v2::alpn                       # ALPN identifier "h2" negotiated in TLS handshake
topic::http::v2::h2c                        # h2c: HTTP/2 over cleartext (RFC 9113 §3.4 says use prior knowledge or h2 over TLS); Upgrade is removed
topic::http::v2::connection-coalescing      # browsers may coalesce connections to multiple hosts that share certificate + IP
topic::http::v2::settings-flood             # vulnerabilities: rapid SETTINGS / HEADERS floods (CVE-2023-44487 Rapid Reset); mitigations
topic::http::v2::trailers                   # trailers heavily used by gRPC for status codes after streaming response
topic::http::v2::vs-http1                   # contrasts: binary vs text, multiplexed vs serial, compressed headers vs verbose, mandatory TLS in browsers
```

---

## HTTP/3

```
topic::http::v3::rfc                        # RFC 9114 (2022): HTTP/3 over QUIC (RFC 9000)
topic::http::v3::quic                       # QUIC: UDP-based, encrypted (TLS 1.3 baked in), independent streams, low-latency handshake
topic::http::v3::eliminates-tcp-hol         # QUIC streams independent at transport; packet loss on one stream does not stall others
topic::http::v3::handshake                  # 1-RTT handshake (vs 2–3 for TCP+TLS); 0-RTT for resumed sessions (replay-risky)
topic::http::v3::0-rtt                      # 0-RTT: replayable; only safe for idempotent requests; 425 Too Early signals reject
topic::http::v3::connection-id              # connection ID: identifies QUIC session; survives IP/port change (NAT rebinding, network switch)
topic::http::v3::frame-types                # HTTP/3 frame types: DATA, HEADERS, CANCEL_PUSH, SETTINGS, PUSH_PROMISE, GOAWAY, MAX_PUSH_ID
topic::http::v3::qpack                      # QPACK (RFC 9204): header compression; HPACK adapted for out-of-order stream delivery
topic::http::v3::streams                    # bidirectional and unidirectional streams; control / push / encoder / decoder unidirectional streams
topic::http::v3::alt-svc                    # Alt-Svc header (RFC 7838): server advertises HTTP/3 endpoint; client upgrades on next request
topic::http::v3::happy-eyeballs             # Happy Eyeballs v2: race HTTP/3 against HTTP/2 for first-time connections
topic::http::v3::masque                     # MASQUE working group: tunnelling other protocols over HTTP/3 (CONNECT-UDP, CONNECT-IP)
topic::http::v3::deployment                 # deployment: requires UDP allowed in path, server cert valid, 443/UDP open; firewall risk
topic::http::v3::server-push                # server push exists in spec but disabled in major browsers (Chrome); use 103 Early Hints
topic::http::v3::vs-http2                   # HTTP/3 vs HTTP/2: QUIC vs TCP; eliminates TCP HOL; faster handshake; better mobility
```

---

## HTTPS and TLS

HTTPS-facing behaviour first, then TLS itself: what it guarantees, the handshake, certificates and PKI, server
configuration, and the classic attacks. The `openssl` command that inspects all of this lives in `linux.md`.

### HTTPS

```
topic::http::tls::https                     # HTTPS: HTTP over TLS; default port 443; the modern web's universal default
topic::http::tls::sni                       # SNI: TLS extension carrying the hostname in ClientHello; required for virtual hosts on a shared IP
topic::http::tls::esni-ech                  # ECH (Encrypted Client Hello): hides SNI from passive observers
topic::http::tls::alpn                      # ALPN: negotiates application protocol in TLS handshake (h2, http/1.1, h3)
topic::http::tls::tls12-vs-tls13            # TLS 1.3: 1-RTT, fewer RTTs, simpler cipher list, mandatory PFS; TLS 1.2 obsolete for new
topic::http::tls::0-rtt                     # TLS 1.3 0-RTT (early data): replay-safe only for idempotent requests; 425 Too Early
topic::http::tls::hsts                      # HSTS: Strict-Transport-Security forbids HTTP downgrade; max-age >= 1 year; preload list eliminates trust-on-first-use risk
topic::http::tls::cert-validation           # certificate validation: chain, expiry, hostname (SAN), revocation (CRL/OCSP/CT)
topic::http::tls::ct                        # Certificate Transparency: public logs of issued certs expose misissuance; SCTs in cert / OCSP / TLS extension; required by browsers
topic::http::tls::ocsp-stapling             # OCSP stapling: server includes signed status; avoids client-OCSP RTT
topic::http::tls::mtls                      # mutual TLS: client also presents a cert in the handshake — both sides authenticated at the transport layer; common in service meshes
topic::http::tls::ssl-history               # SSL 2.0/3.0 broken, deprecated and removed; TLS 1.2 and 1.3 are current; "SSL" colloquially means TLS today
topic::http::tls::redirect-https            # 301/308 from http://* to https://*; pair with HSTS to prevent downgrade
topic::http::tls::mixed-content             # HTTPS page loading HTTP subresources: blocked or upgraded by browsers
```

### TLS Concepts

```
topic::http::tls::concepts::purpose               # TLS: provides confidentiality (encryption), integrity (MAC), and authentication (certificates)
topic::http::tls::concepts::symmetric-asymmetric  # TLS uses asymmetric crypto to establish session; then symmetric crypto for bulk data
topic::http::tls::concepts::forward-secrecy       # Perfect Forward Secrecy (PFS): ephemeral key exchange (ECDHE) — past traffic safe if key compromised later
topic::http::tls::concepts::cipher-suite          # cipher suite: key exchange + authentication + cipher + MAC: TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384
```

### Handshake

```
topic::http::tls::handshake::tls12               # TLS 1.2 handshake: ClientHello → ServerHello+Cert → KeyExchange → Finished (2 round trips)
topic::http::tls::handshake::tls13               # TLS 1.3 handshake: 1 round trip (0-RTT resumption possible); removed weak cipher suites
topic::http::tls::handshake::client-hello        # ClientHello: TLS version, random bytes, cipher suites, SNI, supported groups
topic::http::tls::handshake::server-hello        # ServerHello: chosen cipher suite, server random, session ID or PSK
topic::http::tls::handshake::certificate         # server sends certificate chain; client validates against trusted CAs
topic::http::tls::handshake::key-exchange        # ECDHE key exchange: both parties compute shared secret; never transmitted
topic::http::tls::handshake::finished            # Finished message: hash of entire handshake — confirms no tampering
topic::http::tls::handshake::session-resumption  # session resumption: session tickets (TLS 1.2) or PSK (TLS 1.3) — skip full handshake
```

### Certificates and PKI

```
topic::http::tls::cert::x509             # X.509: certificate format — subject, issuer, public key, validity period, signature
topic::http::tls::cert::ca               # CA (Certificate Authority): trusted third party that signs certificates
topic::http::tls::cert::chain            # certificate chain: end-entity → intermediate CA(s) → root CA; browser trusts root
topic::http::tls::cert::self-signed      # self-signed: no CA vouches for it — valid for internal/dev; browsers warn
topic::http::tls::cert::san              # SAN (Subject Alternative Name): list of hostnames/IPs the cert is valid for; replaces CN
topic::http::tls::cert::wildcard         # wildcard cert: *.example.com — covers one level of subdomain
topic::http::tls::cert::validity-period  # validity period: max 398 days (browser policy); automate renewal (Let's Encrypt / ACME)
topic::http::tls::cert::ocsp             # OCSP (Online Certificate Status Protocol): ask the CA's responder whether a cert is revoked; stapling is the server-side variant
topic::http::tls::cert::crl              # CRL (Certificate Revocation List): list of revoked serial numbers; large, less common now
topic::http::tls::cert::pinning          # certificate pinning: accept only specific cert or public key — risk: rotation breaks app
topic::http::tls::pki::root-store        # root store: OS/browser-maintained list of trusted root CAs
topic::http::tls::pki::intermediate      # intermediate CAs: root CAs sign intermediates offline; intermediates sign end-entity certs
```

### Configuration and Attacks

```
topic::http::tls::config::min-version       # disable TLS 1.0 and 1.1; require TLS 1.2 minimum; prefer TLS 1.3
topic::http::tls::config::cipher-selection  # prefer AEAD ciphers (AES-GCM, ChaCha20-Poly1305); disable RC4, 3DES, CBC for TLS 1.2
topic::http::tls::config::hpkp-deprecated   # HPKP deprecated — too risky; use Certificate Transparency instead
topic::http::tls::config::grade-a           # SSL Labs A grade: TLS 1.2+, PFS, HSTS, no weak ciphers, valid chain
topic::http::tls::attack::beast             # BEAST: CBC mode vulnerability in TLS 1.0 — mitigated by TLS 1.1+ or RC4 (RC4 now broken too)
topic::http::tls::attack::heartbleed        # Heartbleed: OpenSSL buffer over-read — leaked private keys; patch immediately
topic::http::tls::attack::poodle            # POODLE: SSL 3.0 CBC padding oracle — disable SSL 3.0
topic::http::tls::attack::downgrade         # downgrade attacks: MITM forces weaker protocol — mitigated by TLS_FALLBACK_SCSV and TLS 1.3
```

---

## Proxies and Intermediaries

```
topic::http::proxy::types                   # forward proxy (client-side) vs reverse proxy (server-side) vs gateway vs tunnel
topic::http::proxy::forward                 # forward proxy: corporate, caching, content filtering; client-configured
topic::http::proxy::reverse                 # reverse proxy: nginx/Envoy/HAProxy in front of apps; TLS termination, load balancing
topic::http::proxy::gateway                 # API gateway: protocol translation, auth, rate limiting; "smart" reverse proxy
topic::http::proxy::tunnel                  # tunnel via CONNECT: opaque byte stream; proxy cannot read encrypted body
topic::http::proxy::hop-by-hop              # hop-by-hop headers: Connection, Keep-Alive, Transfer-Encoding, TE, Trailer, Upgrade, Proxy-Authenticate, Proxy-Authorization — stripped at each hop
topic::http::proxy::end-to-end              # end-to-end headers: forwarded through every proxy unchanged
topic::http::proxy::via                     # Via header: each proxy appends a token; trace request path through chain
topic::http::proxy::forwarded-spec          # Forwarded (RFC 7239): standardised replacement for X-Forwarded-*
topic::http::proxy::x-forwarded             # X-Forwarded-For/-Proto/-Host: legacy non-standard; trust only from known proxies
topic::http::proxy::trust-boundary          # only trust forwarded info from your own proxies; spoofed by clients otherwise
topic::http::proxy::tls-termination         # TLS termination at proxy: re-encrypt to backend or plain HTTP inside trust zone
topic::http::proxy::request-smuggling       # CL.TE / TE.CL: front-end and back-end framing disagreement → request smuggling
topic::http::proxy::caching                 # shared HTTP caches at proxies; honour Cache-Control: public/private/no-store
```

---

## Performance

```
topic::http::perf::rtt                      # latency dominated by RTT × handshake count; HTTP/3 minimises RTT
topic::http::perf::tls-handshake            # TLS 1.2: 2 RTT; TLS 1.3: 1 RTT; resumed: 0 RTT (early data)
topic::http::perf::keep-alive               # persistent connections amortise TCP/TLS handshake across requests
topic::http::perf::multiplexing             # HTTP/2/3 multiplexing eliminates per-connection limits; one connection per origin
topic::http::perf::compression-cost         # CPU vs bytes-on-wire; small bodies often hurt; pre-compressed assets cheap
topic::http::perf::caching-impact           # 304 Not Modified saves body transfer; immutable / long max-age maximises hit rate
topic::http::perf::preload                  # 103 Early Hints + Link: preload — start subresource fetches before main response
topic::http::perf::resource-hints           # browser resource hints: preconnect, dns-prefetch, prefetch, preload — Link header equivalents
topic::http::perf::warmup                   # connection warmup: keep-alive ping, slow-start congestion window growth
topic::http::perf::server-push-deprecated   # H2 server push deprecated — measured to harm performance more than help
topic::http::perf::happy-eyeballs           # racing connection attempts (IPv4 vs IPv6, HTTP/3 vs HTTP/2) — minimise tail latency
topic::http::perf::tail-latency             # p99 latency dominated by retries, congestion, slow paths; not by mean
```

---

## Debugging and Tooling

```
topic::http::debug::curl                    # curl -v / --trace-ascii: full headers; --resolve, --http2, --http3 flags
topic::http::debug::devtools                # browser devtools Network panel: timing waterfall, headers, response bodies, initiator
topic::http::debug::har                     # HAR (HTTP Archive): JSON dump of a session; share / replay; PII redaction first
topic::http::debug::wireshark               # Wireshark / tshark: packet-level capture; HTTPS needs SSLKEYLOGFILE for decryption
topic::http::debug::sslkeylogfile           # SSLKEYLOGFILE env var: browsers/clients log keys; Wireshark decrypts TLS 1.2/1.3
topic::http::debug::mitmproxy               # mitmproxy: intercepting proxy with Python plugins; debug HTTPS by trusting MITM cert
topic::http::debug::nghttp                  # nghttp/nghttpd: HTTP/2 client/server reference; -v for binary frame log
topic::http::debug::httpie                  # httpie: human-friendly curl alternative; auto-formats JSON
topic::http::debug::ab-wrk                  # ab / wrk / vegeta: HTTP load testing; care with default keep-alive and connection limits
topic::http::debug::trace-context           # W3C Trace Context: traceparent / tracestate headers — distributed tracing propagation
```

---

## Bloom's Guidance

### Bloom's — the most common gap for HTTP

HTTP and TLS decks accumulate at `bloom::remember` (status code numerics, header names, handshake message names) and
shallow `bloom::understand` (what is keep-alive? what is the TLS 1.3 handshake sequence?). The practitioner gap is at
`bloom::analyze`, sharpest in `cache::*`, `cors::*`, `cookie::*`, `proxy::*`, `v2::*`, and `tls::*`: explaining why a
response was cached or not under Vary + Authorization, why a CORS preflight failed despite seemingly correct headers,
why an HTTP/2 reset triggered a 502, why a redirect downgraded the method, recognising a request smuggling vector,
reading a Wireshark HTTPS trace with `SSLKEYLOGFILE`, or locating the broken step of a failed TLS handshake. The
hardest `bloom::evaluate` cards weigh tradeoffs: HTTP/2 vs HTTP/3 in a given deployment, server push vs 103 Early
Hints, ETag vs Last-Modified validators, cookie SameSite settings under cross-site requirements, Bearer vs DPoP vs mTLS
for a given threat model, or the minimum TLS version and cipher suites for a new service against client compatibility.

| Level               | Example card type                                                                                                                |
|---------------------|----------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What does the `s-maxage` Cache-Control directive control?                                                                        |
| `bloom::understand` | Why does ephemeral ECDHE give forward secrecy when RSA key exchange does not?                                                    |
| `bloom::apply`      | Write a Cache-Control header for a public asset that should be cached for 1 year, immutable, and force revalidation if stale     |
| `bloom::analyze`    | Clients report 'unable to get local issuer certificate' for your server. Trace the chain and locate the fault                    |
| `bloom::evaluate`   | A client team is debating HTTP/2 server push vs 103 Early Hints for preloading subresources. Which would you recommend, and why? |
