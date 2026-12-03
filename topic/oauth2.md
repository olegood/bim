# OAuth 2.0 and OpenID Connect Tag Taxonomy

Tag taxonomy for OAuth 2.0 and OpenID Connect, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::oauth2` — all OAuth 2.0 and OpenID Connect knowledge lives under this single root.
Search with `tag:topic::oauth2*` to find every card in the ecosystem.

**Scope:** The OAuth 2.0 and OAuth 2.1 authorisation framework: roles, grant types, access and refresh tokens, scopes,
token introspection and revocation, and client-side security (state, PKCE, redirect URIs, token storage). JWT access
tokens (structure, claims, signing keys, validation, attacks) have their own area under `jwt::*`. OpenID Connect 1.0,
the identity layer on top of OAuth, lives under `oidc::*`: the ID Token, UserInfo, flows, discovery, scopes and
standard claims, nonce, provider and relying party roles, logout, and OIDC versus SAML. The ID Token is a JWT, so its
structure and signing are tagged under `jwt::*`; PKCE is tagged under `security::pkce` for OAuth and OIDC alike.

**Version:** OAuth 2.0 (RFC 6749) and the OAuth 2.1 consolidation draft; JWT (RFC 7519), the JWT access token profile
(RFC 9068), and JWT best current practices (RFC 8725); OpenID Connect Core 1.0.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Every subtree, OpenID Connect included, stays at two levels (`topic::oauth2::grant::auth-code-pkce`,
`topic::oauth2::oidc::id-token`).

**Related files:**

- `http.md` — `topic::http::tls::*` owns TLS handshake, certificates and PKI
- `spring.md` — `topic::spring::security::authn::oauth2-*` owns Spring Security's OAuth 2.0 client and resource server
  support; this file keeps the protocol
- `keycloak.md` — `topic::keycloak::oidc::*` owns Keycloak's endpoints, flow settings and configuration; this file keeps
  the OAuth 2.0 and OpenID Connect protocols themselves

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Grant Types](#grant-types)
- [Tokens and Scopes](#tokens-and-scopes)
- [JWT Access Tokens](#jwt-access-tokens)
- [Security](#security)
- [OpenID Connect](#openid-connect)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

```
topic::oauth2::concepts::what-it-is       # OAuth 2.0: authorisation framework — delegates access without sharing credentials
topic::oauth2::concepts::roles            # four roles: Resource Owner, Client, Authorisation Server, Resource Server
topic::oauth2::concepts::resource-owner   # Resource Owner: the user (or system) who owns the protected resource
topic::oauth2::concepts::client           # Client: application requesting access on behalf of Resource Owner
topic::oauth2::concepts::auth-server      # Authorisation Server: issues tokens after authenticating/authorising the Resource Owner
topic::oauth2::concepts::resource-server  # Resource Server: hosts the protected API; validates access tokens
topic::oauth2::concepts::authn-vs-authz   # OAuth 2.0 is authorisation NOT authentication — it does not tell you who the user is
topic::oauth2::concepts::oauth21          # OAuth 2.1: consolidation draft — removes implicit and ROPC, mandates PKCE and exact redirect URIs
```

---

## Grant Types

```
topic::oauth2::grant::auth-code            # Authorization Code: user redirected to AS, code returned to client, code exchanged for tokens
topic::oauth2::grant::auth-code-pkce       # Auth Code + PKCE: code_verifier + code_challenge — protects public clients (SPAs, mobile)
topic::oauth2::grant::client-credentials   # Client Credentials: no user involved; machine-to-machine; client authenticates with client_secret
topic::oauth2::grant::device-code          # Device Code (Device Authorization): for input-constrained devices; polling until user approves
topic::oauth2::grant::refresh-token        # Refresh Token: exchange for new access token without re-auth; longer-lived, store securely
topic::oauth2::grant::implicit-deprecated  # Implicit Grant: deprecated in OAuth 2.1 — returns token in fragment, no code exchange
topic::oauth2::grant::ropc-deprecated      # Resource Owner Password Credentials: deprecated — client handles username/password directly
```

---

## Tokens and Scopes

```
topic::oauth2::token::access-token   # access token: credential to access Resource Server; short-lived (minutes to hours)
topic::oauth2::token::refresh-token  # refresh token: long-lived; used to obtain new access tokens; revocable
topic::oauth2::token::opaque         # opaque token: random string; Resource Server introspects at Authorisation Server
topic::oauth2::token::jwt-access     # JWT access token: self-contained; Resource Server validates signature locally
topic::oauth2::token::introspection  # token introspection (RFC 7662): POST to AS to check token validity and metadata
topic::oauth2::token::revocation     # token revocation (RFC 7009): POST to revoke access or refresh token
topic::oauth2::token::scope          # scope: space-separated list of requested permissions e.g. "read:users write:orders"
topic::oauth2::token::audience       # audience (aud): intended recipient of the token — Resource Server must check this
```

---

## JWT Access Tokens

What a Resource Server needs to know about JWTs; `token::jwt-access` is the umbrella tag for the token type itself.

```
topic::oauth2::jwt::structure          # header.payload.signature: three Base64url sections joined by dots; signed (JWS), not encrypted
topic::oauth2::jwt::header             # JOSE header: alg (signing algorithm), typ (at+jwt for access tokens), kid (signing key ID)
topic::oauth2::jwt::claims             # registered claims: iss, sub, aud, exp, nbf, iat, jti; access tokens add client_id and scope
topic::oauth2::jwt::rfc9068            # RFC 9068 JWT access token profile: typ at+jwt; required iss, exp, aud, sub, client_id, iat, jti
topic::oauth2::jwt::signing-algs       # HS256 (shared secret) vs RS256 / ES256 / EdDSA (private key signs, public key verifies)
topic::oauth2::jwt::jwks               # JWKS: AS publishes public keys at jwks_uri; RS picks the key by kid, caches it, refetches on rotation
topic::oauth2::jwt::validation         # RS checks: signature with an allowlisted alg, then iss, aud, exp/nbf, then scope for the endpoint
topic::oauth2::jwt::alg-attacks        # alg:none and RS256→HS256 confusion (public key used as HMAC secret): pin the expected algorithms
topic::oauth2::jwt::revocation         # self-contained tokens can't be recalled: short exp, introspection, or a jti denylist
topic::oauth2::jwt::no-sensitive-data  # the payload is only Base64url-encoded and readable by anyone; use JWE if claims must be confidential
```

---

## Security

```
topic::oauth2::security::state           # state parameter: random value in auth request, verified in callback — CSRF protection
topic::oauth2::security::pkce            # PKCE (RFC 7636): S256 challenge — prevents auth code interception; required for public clients in OAuth 2.1 and OIDC
topic::oauth2::security::redirect-uri    # redirect_uri must be pre-registered and exactly matched — prevents open redirect attacks
topic::oauth2::security::secret-storage  # client_secret must never appear in browser-side code; use confidential server-side clients
topic::oauth2::security::token-storage   # SPA token storage: memory preferred; avoid localStorage (XSS); use httpOnly cookie for refresh
topic::oauth2::security::bearer-risk     # bearer tokens: possession = access; protect in transit (TLS) and at rest
```

---

## OpenID Connect

The identity layer on top of OAuth 2.0. The ID Token's JWT structure, signing and keys are tagged under `jwt::*`.

```
topic::oauth2::oidc::overview   # OIDC: identity layer on top of OAuth 2.0 — adds authentication, not just authorisation
topic::oauth2::oidc::id-token   # ID Token: JWT issued by OP; contains user identity claims; consumed by client, not API
topic::oauth2::oidc::userinfo   # UserInfo endpoint: resource server returning additional claims when called with access token
topic::oauth2::oidc::flows      # OIDC flows: Authorization Code (server apps), Implicit (deprecated), Hybrid
topic::oauth2::oidc::discovery  # Discovery: /.well-known/openid-configuration — provider metadata endpoint (OAuth counterpart: RFC 8414)
topic::oauth2::oidc::scopes     # OIDC scopes: openid (required), profile, email, address, phone — request standard claims
topic::oauth2::oidc::claims     # OIDC standard claims: sub, name, email, email_verified, picture, locale, updated_at
topic::oauth2::oidc::nonce      # nonce: random value in auth request, echoed in ID Token — prevents replay attacks
topic::oauth2::oidc::op-rp      # OP (OpenID Provider) = Authorisation Server with identity; RP (Relying Party) = client
topic::oauth2::oidc::vs-saml    # OIDC vs SAML: OIDC JSON/REST/mobile-friendly; SAML XML/enterprise/legacy SSO
topic::oauth2::oidc::logout     # RP-Initiated Logout: redirect to OP end_session_endpoint; clear local session first
```

---

## Bloom's Guidance

### Bloom's — the most common gap for OAuth 2.0 and OpenID Connect

OAuth and OIDC decks tend to stop at `bloom::remember` (grant type names and their use cases) and
`bloom::understand` (the difference between an ID Token and an access token), and rarely reach `bloom::apply`
(choose the correct grant for a public SPA and explain why PKCE is needed), `bloom::analyze` (trace why an
authorisation code was intercepted, or why a relying party rejects an ID Token) or `bloom::evaluate` (opaque versus
JWT access tokens, OIDC versus SAML for a given SSO landscape).

| Level               | Example card type                                                                                                                    |
|---------------------|--------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which OAuth 2.0 grant type involves no user at all?                                                                                  |
| `bloom::understand` | Why should an API never accept an ID Token in place of an access token?                                                              |
| `bloom::apply`      | A public SPA needs to call your API on behalf of a user. Which grant do you use, and which parameters protect it?                    |
| `bloom::analyze`    | A relying party rejects a freshly issued ID Token. Given the token and the request, determine whether nonce, aud, or iss is at fault |
| `bloom::evaluate`   | Opaque tokens with introspection or JWT access tokens validated locally: choose one for a 40-service platform and justify            |
