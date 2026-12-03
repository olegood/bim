# Keycloak Tag Taxonomy

Tag taxonomy for Keycloak, the open-source Identity and Access Management
server, following the `topic::domain::subdomain` convention from
`ANKI_SYSTEM.md`.

**Root:** `topic::keycloak` — all Keycloak knowledge lives under this single
root. Search with `tag:topic::keycloak*` to find every card in the ecosystem.

**Scope:** Keycloak as a deployable IAM platform: server architecture and the Quarkus-based distribution,
configuration model, realms, clients, users, roles, groups, authentication flows, identity brokering with external
IdPs, user federation (LDAP, Kerberos, custom storage SPI), fine-grained authorization services, the supported
protocols (OIDC, OAuth 2.0, SAML 2.0), token customization via protocol mappers, sessions and token lifecycle, themes,
events and audit, security hardening, SPIs and extensions, the admin REST API and CLI, high availability and
clustering, application integration patterns, multi-tenancy, and migration and upgrade concerns. This file covers what
Keycloak does with the protocols; protocol-level knowledge lives in the protocol files (see Related files).

**Version:** Keycloak 24.x+ (Quarkus distribution). Behaviour and flags that differ from the legacy WildFly
distribution (Keycloak < 17) are noted explicitly. The headline change is the move from the WildFly server to Quarkus,
with `kc.sh` replacing `standalone.sh` and `conf/keycloak.conf` replacing `standalone.xml`.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Authentication flows, authorization services, OIDC protocol, and SPIs each justify a third level.

**Related files:**

- `oauth2.md` — `topic::oauth2::*` owns the OAuth 2.0 grants, tokens, and scopes and the OpenID Connect protocol (`oauth2::oidc::*`) that Keycloak implements; this file keeps Keycloak's endpoints and configuration
- `http.md` — `topic::http::tls::*` owns TLS and certificate internals behind `config::https-cert` and `client::auth-mtls`
- `spring.md` — `topic::spring::security::authn::oauth2-resource-server` and `oauth2-client` integrate with Keycloak

---

## Table of Contents

- [Core Concepts and Architecture](#core-concepts-and-architecture)
- [Distribution and Deployment](#distribution-and-deployment)
- [Configuration](#configuration)
- [Realms](#realms)
- [Clients](#clients)
- [Users and Sessions](#users-and-sessions)
- [Roles and Groups](#roles-and-groups)
- [Authentication Flows](#authentication-flows)
- [Identity Brokering](#identity-brokering)
- [User Federation](#user-federation)
- [Authorization Services](#authorization-services)
- [OIDC Protocol Support](#oidc-protocol-support)
- [SAML Protocol Support](#saml-protocol-support)
- [Token Customization](#token-customization)
- [Themes](#themes)
- [Events and Audit](#events-and-audit)
- [Security Hardening](#security-hardening)
- [SPIs and Extensions](#spis-and-extensions)
- [Admin REST API and CLI](#admin-rest-api-and-cli)
- [High Availability and Clustering](#high-availability-and-clustering)
- [Application Integration](#application-integration)
- [Migration and Upgrades](#migration-and-upgrades)
- [Multi-Tenancy Patterns](#multi-tenancy-patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts and Architecture

```
topic::keycloak::concepts::what            # Keycloak: open-source IAM server; authn/authz; OIDC, OAuth2, SAML; under CNCF (donated by Red Hat)
topic::keycloak::concepts::iam             # IAM scope: identity store, authentication, federation, SSO, fine-grained authorization, audit
topic::keycloak::concepts::sso             # SSO model: browser cookie binds session to realm; clients receive tokens after redirect
topic::keycloak::concepts::realm           # realm: an isolated tenant — its own users, clients, roles, sessions, and configuration
topic::keycloak::concepts::master-realm    # master realm: built-in admin realm; manages other realms; never delete or expose to users
topic::keycloak::concepts::client          # client: an application or service requesting authentication for users — confidential or public
topic::keycloak::concepts::user            # user: an authenticated principal; lives in a realm; can come from internal store or federation
topic::keycloak::concepts::role            # role: a named permission marker; realm-level or client-level; assigned to users/groups
topic::keycloak::concepts::group           # group: a collection of users; can carry role mappings and attributes that apply to members
topic::keycloak::concepts::idp             # identity provider (IdP): external authentication source brokered through Keycloak
topic::keycloak::concepts::user-federation # user federation: external user storage (LDAP, Kerberos) read by Keycloak as if local
topic::keycloak::concepts::vs-okta-auth0   # Keycloak vs Okta vs Auth0: self-hosted free vs hosted SaaS; on-prem control vs zero-ops
```

---

## Distribution and Deployment

```
topic::keycloak::dist::quarkus             # current distribution: Quarkus-based; fast startup, low memory; native image option
topic::keycloak::dist::legacy-wildfly      # legacy distribution (Keycloak < 17): WildFly-based; standalone.sh; deprecated
topic::keycloak::dist::kc-sh               # kc.sh: main launcher; subcommands start, start-dev, build, export, import, show-config
topic::keycloak::dist::start-dev           # `kc.sh start-dev`: development mode — HTTP enabled, no hostname check, in-memory dev DB
topic::keycloak::dist::start-production    # `kc.sh start`: production mode — HTTPS required, hostname check enforced, optimized
topic::keycloak::dist::build               # `kc.sh build`: Quarkus augmentation — bakes in build-time options (db kind, features, providers)
topic::keycloak::dist::auto-build          # `kc.sh start --auto-build` (legacy) / automatic build detection — runs build if needed
topic::keycloak::dist::optimized           # --optimized flag: skip build re-evaluation at start; faster startup; assumes prior build is current
topic::keycloak::dist::docker-image        # quay.io/keycloak/keycloak — official OCI image; entrypoint runs kc.sh
topic::keycloak::dist::docker-build        # multi-stage Docker build: stage 1 runs `kc.sh build` with providers; stage 2 runs `kc.sh start`
topic::keycloak::dist::operator            # Keycloak Operator: Kubernetes CRDs (Keycloak, KeycloakRealmImport); declarative cluster management
topic::keycloak::dist::native-image        # GraalVM native image: smallest footprint; trade-off — limited reflection, longer build
topic::keycloak::dist::js-policy-warning   # native image: JS policy engine for authz services not supported; use built-in policies
```

---

## Configuration

```
topic::keycloak::config::sources           # config sources: CLI args > env vars (KC_*) > conf/keycloak.conf > defaults
topic::keycloak::config::file              # conf/keycloak.conf: line-oriented key=value; keys are kebab-case (db, hostname, http-enabled)
topic::keycloak::config::env-vars          # env vars: KC_<KEY> with underscores (e.g. KC_DB=postgres, KC_HOSTNAME=auth.example.com)
topic::keycloak::config::cli-flags         # CLI flags: --db=postgres --hostname=auth.example.com — passed to kc.sh start
topic::keycloak::config::build-vs-runtime  # build-time vs runtime options: db kind/features/providers are build-time; secrets/URLs are runtime
topic::keycloak::config::show-config       # `kc.sh show-config`: prints effective config and source — first stop for "why is X not applied?"
topic::keycloak::config::db                # --db=postgres|mariadb|mysql|mssql|oracle|h2-file|h2-mem; hint required at build time
topic::keycloak::config::db-url            # --db-url, --db-username, --db-password, --db-pool-min/max-size — JDBC connection
topic::keycloak::config::hostname          # --hostname=auth.example.com: required in production; controls token issuer + cookie domain
topic::keycloak::config::hostname-strict   # --hostname-strict=true (default): server refuses requests with mismatched Host header
topic::keycloak::config::proxy             # --proxy-headers=xforwarded|forwarded — required when behind reverse proxy / load balancer
topic::keycloak::config::http-enabled      # --http-enabled=true: allow plain HTTP (only for prod behind TLS-terminating proxy; never direct)
topic::keycloak::config::https-cert        # --https-certificate-file, --https-certificate-key-file — direct TLS termination
topic::keycloak::config::log-level         # --log-level=info / per-category --log-level="root:info,org.keycloak:debug"
topic::keycloak::config::features          # --features=admin-fine-grained-authz,token-exchange,...: enable preview/experimental features
topic::keycloak::config::cache             # --cache=ispn|local: clustered Infinispan vs single-node local cache
```

---

## Realms

```
topic::keycloak::realm::isolation          # realm isolation: users, sessions, clients, roles do not cross realms
topic::keycloak::realm::master-vs-app      # master realm for admins managing the server; application realms for end users
topic::keycloak::realm::settings::general  # display name, frontend URL, HTML display name, user-managed access (UMA), default locale
topic::keycloak::realm::settings::login    # login settings: register/forget password/remember me/email-as-username/edit username toggles
topic::keycloak::realm::settings::email    # SMTP settings: host, port, from, auth, encryption — required for password reset, verify email
topic::keycloak::realm::settings::tokens   # access token lifespan, SSO session lifespan, refresh token reuse, offline session timeout
topic::keycloak::realm::settings::sessions # SSO session idle / max, offline session idle, client session idle / max
topic::keycloak::realm::settings::keys     # signing keys: RSA/EC/HMAC; rotation; active vs passive; key providers as ordered list
topic::keycloak::realm::keys::rotation     # key rotation: add new active key; old kept passive long enough to verify outstanding tokens
topic::keycloak::realm::settings::themes   # per-realm themes: login, account, email, admin
topic::keycloak::realm::settings::localization # localization: enable + supported locales; bundles loaded from theme messages_<lang>.properties
topic::keycloak::realm::settings::events   # event configuration toggle (login events, admin events) and listeners
topic::keycloak::realm::export-import      # `kc.sh export` / `kc.sh import` — JSON dump of realm config; --users full|same-file|different-files
topic::keycloak::realm::partial-import     # admin console partial import: users, clients, roles from a JSON file
topic::keycloak::realm::default-realm      # `default` realm — example template; usually deleted or renamed in production deployments
```

---

## Clients

```
topic::keycloak::client::types             # client types: confidential (server-side, has secret), public (browser/mobile, no secret), bearer-only (token-validator)
topic::keycloak::client::access-type       # legacy access type field (pre 19.0); modern: clientAuthenticatorType + publicClient flag
topic::keycloak::client::id                # client ID: per-realm identifier; used in token aud claim and authorization endpoint
topic::keycloak::client::secret            # client secret: only for confidential clients; rotate via Credentials tab
topic::keycloak::client::auth-jwt          # client authenticator: signed-jwt — client signs assertion with its private key; mTLS alternative
topic::keycloak::client::auth-mtls         # client authenticator: x509 — mutual TLS replaces secret; FAPI requirement
topic::keycloak::client::redirect-uri      # valid redirect URIs: exact or wildcard (* allowed only at end of path); critical for OAuth2 code flow
topic::keycloak::client::web-origins       # web origins: CORS-allowed origins; + propagates from redirect URIs
topic::keycloak::client::root-url          # root URL: base for relative redirect URIs and admin URL; supports ${KEYCLOAK_FRONTEND_URL}
topic::keycloak::client::admin-url         # admin URL: backchannel from Keycloak to the client (logout notifications, push revocation)
topic::keycloak::client::scopes            # client scopes: shared scope definitions; default scopes applied always, optional scopes by request
topic::keycloak::client::default-scopes    # default client scopes (per realm): roles, profile, email, web-origins, microprofile-jwt
topic::keycloak::client::optional-scopes   # optional scopes: requested via OAuth2 `scope` parameter; offline_access, address, phone
topic::keycloak::client::service-account   # service accounts: confidential client + service-accounts-enabled → can do client_credentials grant
topic::keycloak::client::full-scope        # full scope allowed (default): client tokens contain all user roles; disable to restrict per-client
topic::keycloak::client::scope-mappings    # scope mappings: when full-scope disabled, explicitly list which roles tokens may contain
topic::keycloak::client::flows-overrides   # authentication flow overrides per client: browser flow / direct grant flow / etc.
topic::keycloak::client::client-policies   # client policies: enforce client configuration constraints (FAPI compliance, redirect URI patterns)
topic::keycloak::client::dynamic-reg       # dynamic client registration via OIDC Dynamic Client Registration spec; controlled by initial access tokens
topic::keycloak::client::registration-policies # registration policies: limit dynamic registration (URL, scope, signing-alg restrictions)
topic::keycloak::client::pkce-required     # PKCE: required for public clients; configurable per client; S256 method preferred over plain
```

---

## Users and Sessions

```
topic::keycloak::user::lifecycle           # user lifecycle: created → email verify → active; can be disabled, blocked (brute force), deleted
topic::keycloak::user::attributes          # user attributes: typed (UPConfig) or free-form; mapped to tokens via protocol mappers
topic::keycloak::user::credentials         # credentials: password, OTP (TOTP/HOTP), WebAuthn, recovery codes; multiple credentials per user
topic::keycloak::user::required-actions    # required actions: VERIFY_EMAIL, UPDATE_PASSWORD, CONFIGURE_TOTP, terms-and-conditions
topic::keycloak::user::email-verification  # email verification: triggered by required action; verifies via signed link
topic::keycloak::user::self-registration   # realm setting + login theme: users register themselves; can require email verification
topic::keycloak::user::profile-config      # User Profile (UPConfig): JSON schema for attributes; required, validation, permissions per-attribute
topic::keycloak::user::impersonation       # impersonation: admin starts session as a user; requires impersonation role; audited as event
topic::keycloak::session::sso-session      # SSO session: realm-level cookie; outlives client sessions; idle and max lifespans
topic::keycloak::session::client-session   # client session: per-client child of SSO session; tracks tokens issued to each client
topic::keycloak::session::offline          # offline session: created when offline_access scope requested; survives SSO logout; refreshable indefinitely
topic::keycloak::session::limits           # session limits: maxSessions per realm/client; oldest session evicted when limit reached
topic::keycloak::session::storage          # session storage: in-memory clustered cache (Infinispan); persistent sessions in DB optional
topic::keycloak::session::revocation       # revocation: end-session endpoint, admin "logout all sessions", per-user logout, push to clients via admin URL
```

---

## Roles and Groups

```
topic::keycloak::role::realm-role          # realm role: scoped to realm; assignable to any user/group/composite role in the realm
topic::keycloak::role::client-role         # client role: scoped to a specific client; appears in token only if client mapped or full-scope on
topic::keycloak::role::composite           # composite role: a role that includes other realm/client roles; resolves transitively in tokens
topic::keycloak::role::default-roles       # default roles via `default-roles-<realm>` composite — auto-assigned to new users
topic::keycloak::role::admin-roles         # admin roles: realm-admin, manage-users, view-realm, manage-clients — for managing the realm itself
topic::keycloak::role::ui-vs-token         # roles in UI vs roles in token: visibility depends on client scope, full scope, and protocol mapper
topic::keycloak::group::hierarchy          # groups support hierarchy: parent → child → grandchild; permissions inherited downward
topic::keycloak::group::role-mapping       # group role mapping: roles attached to a group propagate to all members
topic::keycloak::group::attributes         # group attributes: arbitrary key/value; can be mapped into tokens via group-attribute mapper
topic::keycloak::group::membership-mapper  # group membership protocol mapper: emit user's groups into token claim (default name "groups")
topic::keycloak::group::path-vs-name       # group path (/parent/child) vs name (child); membership mapper "Full group path" toggle controls format
```

---

## Authentication Flows

Authentication flows are Keycloak's most powerful and most misunderstood
feature. Each flow is a tree of executions and sub-flows; each execution has
a Requirement (REQUIRED, ALTERNATIVE, OPTIONAL/CONDITIONAL, DISABLED).

```
topic::keycloak::flow::concept             # auth flow: ordered tree of executions (steps) and sub-flows; binds inputs → identity decision
topic::keycloak::flow::built-in            # built-in flows: browser, direct grant, registration, reset credentials, client authentication, first broker login, post broker login
topic::keycloak::flow::browser             # browser flow: cookie SSO check → identity provider redirector → forms (username+password) → OTP
topic::keycloak::flow::direct-grant        # direct grant flow: ROPC (Resource Owner Password Credentials) — username+password directly to token
topic::keycloak::flow::registration        # registration flow: form (firstName, lastName, email, username, password) → password validation → recaptcha
topic::keycloak::flow::reset-credentials   # reset credentials flow: choose user → email reset link → update password
topic::keycloak::flow::first-broker-login  # first broker login flow: invoked after first auth via external IdP; account linking, profile review
topic::keycloak::flow::post-broker-login   # post broker login flow: runs after every broker login; rare — usually empty
topic::keycloak::flow::executions          # executions: discrete steps (Cookie, Username Password Form, OTP Form, IdP Redirector, Conditional sub-flow)
topic::keycloak::flow::requirement::required # REQUIRED: must succeed; failure aborts flow
topic::keycloak::flow::requirement::alternative # ALTERNATIVE: succeed any one of siblings; first success short-circuits the alternatives
topic::keycloak::flow::requirement::conditional # CONDITIONAL: sub-flow that runs only if its conditions all pass; otherwise treated as DISABLED
topic::keycloak::flow::requirement::disabled # DISABLED: skipped entirely; preserved in flow but inert
topic::keycloak::flow::conditions          # condition executions: Condition - User Role, Condition - User Attribute, Condition - User Configured
topic::keycloak::flow::custom              # custom flow: copy a built-in flow (cannot edit built-in directly), modify, bind to realm or client
topic::keycloak::flow::bind                # bind a flow at realm level (default for all clients) or override per client in client settings
topic::keycloak::flow::otp-conditional     # conditional OTP: sub-flow with Condition - User Configured (OTP credential present) → OTP form REQUIRED
topic::keycloak::flow::webauthn            # WebAuthn execution: passwordless or 2FA via FIDO2 authenticators; passwordless flow available
topic::keycloak::flow::recaptcha           # reCAPTCHA execution: bot protection in registration / reset; requires v2 keys
topic::keycloak::flow::idp-detection       # Identity Provider Redirector with hint detection (kc_idp_hint) routes user to specific IdP automatically
topic::keycloak::flow::custom-spi          # custom Authenticator SPI: implement Authenticator + AuthenticatorFactory; package as JAR provider
```

---

## Identity Brokering

```
topic::keycloak::idp::concept              # identity brokering: Keycloak as proxy IdP — user authenticates at external IdP, Keycloak issues local tokens
topic::keycloak::idp::oidc                 # OIDC IdP: configure issuer URL or import via "Use discovery endpoint"; client ID/secret from external
topic::keycloak::idp::saml                 # SAML IdP: import metadata XML; configure NameID format, signature requirements
topic::keycloak::idp::social               # social IdPs: Google, GitHub, Microsoft, Facebook, Twitter, LinkedIn — pre-configured templates
topic::keycloak::idp::keycloak-as-idp      # Keycloak realm acting as IdP for another Keycloak realm — federation between realms
topic::keycloak::idp::first-broker-login   # first broker login flow handles the very first redirect from external IdP: account linking decision
topic::keycloak::idp::account-linking      # account linking: existing user can attach their external IdP credential; controlled by the broker login flow
topic::keycloak::idp::trust-email          # "Trust Email" flag: skip email verification when external IdP asserts email — security-critical
topic::keycloak::idp::sync-mode            # sync mode: import (one-time, profile editable in Keycloak) vs force (always overwrite from IdP)
topic::keycloak::idp::mappers              # IdP mappers: copy attributes from external assertion → user/role/group; e.g. attribute import, hardcoded role
topic::keycloak::idp::hint                 # kc_idp_hint URL parameter: pre-select an IdP; combined with Identity Provider Redirector execution
topic::keycloak::idp::store-tokens         # store-tokens flag: persist external IdP access/refresh tokens; user tokens can be retrieved via broker token endpoint
topic::keycloak::idp::token-exchange       # token exchange against external IdP token: use Keycloak as a token broker (preview feature)
topic::keycloak::idp::backchannel-logout   # backchannel logout from external IdP: requires logout URL configured; revokes Keycloak SSO session
```

---

## User Federation

```
topic::keycloak::federation::concept       # user federation: external user store read by Keycloak; users appear local; LDAP and Kerberos out of the box
topic::keycloak::federation::ldap          # LDAP federation: directory-style; vendor presets (AD, RHDS, Tivoli, Novell, OpenLDAP, other)
topic::keycloak::federation::ldap::edit-mode # edit mode: READ_ONLY / WRITABLE / UNSYNCED; controls whether changes flow back to LDAP
topic::keycloak::federation::ldap::sync    # sync settings: import users on first login vs full periodic sync; import strategy IMPORT vs READ_ONLY
topic::keycloak::federation::ldap::mappers # LDAP mappers: user-attribute, group-ldap, role-ldap, full-name, hardcoded-attribute
topic::keycloak::federation::ldap::group-mapping # group-ldap mapper: import LDAP groups as Keycloak groups; LDAP_ONLY/READ_ONLY/IMPORT modes
topic::keycloak::federation::ldap::role-mapping # role-ldap mapper: map LDAP groups → Keycloak roles directly (no group object)
topic::keycloak::federation::ldap::ad      # Active Directory: account expiry, password policies, msDS-User-Account-Control mapper
topic::keycloak::federation::kerberos      # Kerberos federation: SPNEGO/GSSAPI; usually paired with LDAP for user attributes
topic::keycloak::federation::custom-spi    # User Storage SPI: implement UserStorageProvider for non-LDAP stores (legacy DB, REST API)
topic::keycloak::federation::priority      # provider priority: numeric ordering when multiple federation providers configured; first-match wins
topic::keycloak::federation::cache         # federation cache: NO_CACHE / EVICT_DAILY / EVICT_WEEKLY / MAX_LIFESPAN — control sync window
```

---

## Authorization Services

Fine-grained authorization for confidential clients. Distinct from realm/client
roles — provides resource-based and scope-based decisions evaluated at runtime
via the Authorization API or PEP token.

```
topic::keycloak::authz::concept            # authorization services: per-resource, policy-driven access control beyond simple role checks
topic::keycloak::authz::client-config      # enable on client: Authorization Enabled toggle; reveals Authorization tab; only confidential clients
topic::keycloak::authz::resource           # resource: a protected entity (URI, type, scopes); attributes available to policies via context
topic::keycloak::authz::scope              # scope: action or aspect of a resource (read, write, delete, view-comments)
topic::keycloak::authz::permission::resource-based # resource-based permission: ties policies to a specific resource (or all-of-type)
topic::keycloak::authz::permission::scope-based # scope-based permission: ties policies to a (resource, scope) pair — recommended for fine-grained
topic::keycloak::authz::policy::role       # role policy: requires user to have specified realm/client roles
topic::keycloak::authz::policy::user       # user policy: lists specific users; useful for owner-only resources
topic::keycloak::authz::policy::group      # group policy: requires membership in specified groups; can include sub-groups
topic::keycloak::authz::policy::client     # client policy: requires the request to come from specific clients
topic::keycloak::authz::policy::time       # time policy: allowed only within date range or daily/weekly window
topic::keycloak::authz::policy::js         # JavaScript policy (Nashorn): script returns grant/deny; powerful but disabled by default in Keycloak 24+
topic::keycloak::authz::policy::regex      # regex policy: match a user attribute against a regex
topic::keycloak::authz::policy::aggregated # aggregated policy: combine other policies with logic AFFIRMATIVE / UNANIMOUS / CONSENSUS
topic::keycloak::authz::decision-strategy  # decision strategy at permission and aggregate levels: AFFIRMATIVE (any), UNANIMOUS (all), CONSENSUS (more grant than deny)
topic::keycloak::authz::evaluate           # admin "Evaluate" tool: simulate decisions for a user against resources/scopes — debugging without server traffic
topic::keycloak::authz::pep-uma            # PEP via UMA 2.0: client requests RPT from token endpoint (grant_type=urn:ietf:params:oauth:grant-type:uma-ticket)
topic::keycloak::authz::pep-jwt-claims     # alternative: enforce policies in app via JWT permissions claim (authorization=permissions in token)
topic::keycloak::authz::client-token       # token endpoint with audience parameter: client requests authorization-bearing token for a target client
topic::keycloak::authz::adapters           # policy enforcement adapters: keycloak.json with policy-enforcer block (legacy adapters); modern apps use libraries
topic::keycloak::authz::export-import      # authz config export-import: JSON file separate from realm; use during dev → prod promotion
```

---

## OIDC Protocol Support

```
topic::keycloak::oidc::endpoints           # well-known endpoints: /realms/<r>/protocol/openid-connect/{auth,token,userinfo,logout,certs,introspect,revoke}
topic::keycloak::oidc::hybrid              # hybrid flow: response_type=code id_token; combines code + immediate id_token
topic::keycloak::oidc::ciba                # CIBA (Client-Initiated Backchannel Auth): out-of-band approval on second device; preview/optional feature
topic::keycloak::oidc::par                 # Pushed Authorization Requests (RFC 9126): client POSTs auth params, gets request_uri; mitigates URL tampering
topic::keycloak::oidc::token-exchange      # token exchange (RFC 8693): exchange one token for another (subject_token, audience, requested_token_type) — preview
topic::keycloak::oidc::introspect          # token introspection (RFC 7662): /introspect endpoint; resource servers validate opaque tokens or check revocation
topic::keycloak::oidc::revoke              # token revocation (RFC 7009): /revoke endpoint; revoke refresh tokens for explicit logout
topic::keycloak::oidc::logout::frontchannel # front-channel logout: redirect chain through each client's frontchannel_logout_uri
topic::keycloak::oidc::logout::backchannel # back-channel logout: server-to-server POST to each client's backchannel_logout_uri
topic::keycloak::oidc::logout::id-token-hint # end-session endpoint with id_token_hint: avoids confirmation prompt if signed token presented
topic::keycloak::oidc::access-token        # access token: Keycloak's default is JWT (signed RS256); claims include realm_access.roles, resource_access.<client>.roles
topic::keycloak::oidc::fapi                # FAPI 1.0/2.0 compliance: client policies enforce mTLS, signed-jwt, PAR, PKCE, signed userinfo
topic::keycloak::oidc::dpop                # DPoP (RFC 9449): proof-of-possession for tokens; preview feature; binds tokens to client key
topic::keycloak::oidc::jwt-bearer-grant    # JWT bearer grant (RFC 7523): token endpoint accepts signed JWT assertion as authorization grant
```

---

## SAML Protocol Support

```
topic::keycloak::saml::role                # Keycloak as SAML IdP for external SPs; or SAML SP for external IdP via brokering
topic::keycloak::saml::endpoints           # /realms/<r>/protocol/saml — the SAML 2.0 endpoint (binding-aware HTTP POST/Redirect)
topic::keycloak::saml::metadata            # IdP metadata: /realms/<r>/protocol/saml/descriptor — XML for SPs to import
topic::keycloak::saml::client              # SAML client setup: import SP metadata XML or fill manually; entity ID, ACS URL, NameID format
topic::keycloak::saml::nameid              # NameID formats: persistent, transient, email, username — choose to match SP expectations
topic::keycloak::saml::signing             # signature settings: client requires assertion signed / requires response signed; signing key per realm
topic::keycloak::saml::encryption          # assertion encryption: encrypt assertions with SP public key; required by some SPs (Salesforce, etc.)
topic::keycloak::saml::mappers             # SAML protocol mappers: User Attribute, Role List, Group Membership, Hardcoded Attribute, Hardcoded Role
topic::keycloak::saml::idp-initiated       # IdP-initiated SSO: realms/<r>/protocol/saml/clients/<alias> — bookmark-style entry into SP
topic::keycloak::saml::ecp                 # ECP (Enhanced Client or Proxy) profile: SOAP-based SAML; rarely used outside research/eduGAIN
topic::keycloak::saml::artifact            # artifact binding: small reference token + SOAP back-channel resolution; supported but uncommon
topic::keycloak::saml::vs-oidc             # SAML vs OIDC in Keycloak: OIDC for modern web/mobile; SAML when integrating legacy enterprise SPs
```

---

## Token Customization

```
topic::keycloak::mapper::concept           # protocol mapper: transforms claims into access/id tokens or SAML assertions
topic::keycloak::mapper::scope-vs-client   # mapper location: client scope (reusable across clients) vs client (specific to one)
topic::keycloak::mapper::oidc::user-attribute # User Attribute mapper: copy single user attribute to a token claim (string or array)
topic::keycloak::mapper::oidc::user-property # User Property mapper: emailVerified, sub, preferred_username — built-in user properties
topic::keycloak::mapper::oidc::group-membership # Group Membership mapper: emit user's groups; full path toggle; default claim "groups"
topic::keycloak::mapper::oidc::role-list   # Realm Role / Client Role mapper: emit roles into realm_access.roles or resource_access.<client>.roles
topic::keycloak::mapper::oidc::audience    # Audience mapper: add additional aud claim — required when service-to-service tokens target a different client
topic::keycloak::mapper::oidc::audience-resolve # Audience Resolve mapper: auto-add aud entries based on client roles in token
topic::keycloak::mapper::oidc::session-id  # SessionID mapper: emit Keycloak session_state claim
topic::keycloak::mapper::oidc::hardcoded   # Hardcoded Claim mapper: static value into token; useful for tagging environments, regions
topic::keycloak::mapper::oidc::script      # Script mapper (JS): compute claim from user context; disabled by default in modern Keycloak
topic::keycloak::mapper::token-claim-name  # token claim name: dot-separated path supports nested objects (e.g. "company.dept" → {"company":{"dept":"..."}})
topic::keycloak::mapper::add-to-token      # toggles per mapper: add to ID token / access token / userinfo / SAML assertion
topic::keycloak::mapper::custom-spi        # custom mapper SPI: implement OIDCAccessTokenMapper / OIDCIDTokenMapper / SAMLProtocolMapper
topic::keycloak::mapper::lightweight-token # Lightweight Access Token (Keycloak 25+): include only minimum claims; UserInfo for the rest
```

---

## Themes

```
topic::keycloak::theme::types              # four theme types: login, account, email, admin — each independently configurable
topic::keycloak::theme::location           # themes live in providers/ as JARs or themes/<name>/<type>/ as exploded directories
topic::keycloak::theme::parent             # parent theme: inheritance chain — base → keycloak → custom; override only what's needed
topic::keycloak::theme::login              # login theme: HTML forms (login.ftl, register.ftl, info.ftl); FreeMarker templates
topic::keycloak::theme::account-v2         # Account Console v2 (default 24+): React SPA; old Account Console v1 deprecated
topic::keycloak::theme::email              # email theme: subject + html/text body templates per event (email-verification, password-reset)
topic::keycloak::theme::admin              # admin theme: Admin Console UI; React; rebrand via theme.properties + custom resources
topic::keycloak::theme::messages           # messages_<lang>.properties: i18n strings; loaded per realm locale
topic::keycloak::theme::resources          # resources/ directory: CSS, JS, fonts, images served at /resources/<theme-name>/<type>/
topic::keycloak::theme::cache              # theme cache: enabled by default; --spi-theme-cache-themes=false for development hot reload
topic::keycloak::theme::keycloakify        # community Keycloakify project: build login themes in React/Storybook → exports compatible JAR
```

---

## Events and Audit

```
topic::keycloak::events::login             # login events: LOGIN, LOGIN_ERROR, LOGOUT, REFRESH_TOKEN, CODE_TO_TOKEN, CLIENT_LOGIN, CLIENT_LOGIN_ERROR
topic::keycloak::events::admin             # admin events: CREATE/UPDATE/DELETE on USER, REALM, CLIENT, ROLE; with full representation by default off
topic::keycloak::events::config            # event config per realm: enable login events / admin events; expiration in seconds; selected event types
topic::keycloak::events::listeners         # event listeners (SPI-based): jboss-logging (default), email (password-reset notify), custom listeners
topic::keycloak::events::email-listener    # email listener: send email to user on selected events (LOGIN_ERROR, UPDATE_PASSWORD, REMOVE_TOTP)
topic::keycloak::events::custom-listener   # custom EventListenerProviderFactory: forward events to Kafka/SIEM/webhook
topic::keycloak::events::storage           # event storage: in DB by default; expiration purges old events; consider external store for high volume
topic::keycloak::events::admin-rep-toggle  # "Include Representation" admin event toggle: stores full JSON of changes — verbose, useful for forensics
topic::keycloak::events::vs-monitoring     # events vs monitoring: events are functional/audit; monitoring metrics via /metrics endpoint (Micrometer)
```

---

## Security Hardening

```
topic::keycloak::sec::password-policy      # password policy DSL: length(8) and digits(1) and upperCase(1) and notUsername and passwordHistory(5)
topic::keycloak::sec::brute-force          # brute force detection: lock user after N failed logins; configurable wait/retry; permanent lockout option
topic::keycloak::sec::brute-force::tuning  # tuning: maxLoginFailures, waitIncrementSeconds, quickLoginCheckMilliSeconds, maxFailureWaitSeconds
topic::keycloak::sec::otp                  # OTP: TOTP (default) and HOTP; configure period, digits, algorithm, lookahead window
topic::keycloak::sec::webauthn             # WebAuthn / FIDO2: passwordless or 2FA; per-realm policies for attestation and user verification
topic::keycloak::sec::credential-types     # credential types: password, otp, webauthn, recovery-codes; ordered priority decides default in flow
topic::keycloak::sec::tls                  # TLS: terminate at proxy with proxy-headers OR direct (https-certificate-file/key); never plain HTTP in prod
topic::keycloak::sec::hostname-strict      # hostname-strict avoids host header injection; use FRONTEND_URL env when behind proxy with different external host
topic::keycloak::sec::content-security     # security headers: X-Frame-Options, Content-Security-Policy — set via realm "Security defenses" tab
topic::keycloak::sec::cookie-flags         # session cookies: HttpOnly + Secure (when HTTPS); SameSite=None for cross-site iframe SSO
topic::keycloak::sec::client-secrets       # rotate client secrets regularly; use Vault SPI for secrets externalization in production
topic::keycloak::sec::vault-spi            # Vault SPI: ${vault.<key>} placeholders in conf/keycloak.conf resolve from external secret store
topic::keycloak::sec::admin-fine-grained   # admin-fine-grained-authz feature: per-client / per-group admin permissions; preview, opt-in
topic::keycloak::sec::client-policies-fapi # client policies: enforce FAPI profiles; restrict allowed redirect URIs, signing algorithms, PAR usage
```

---

## SPIs and Extensions

Keycloak's extensibility model. SPIs let you replace or augment nearly every
component — authenticators, mappers, user storage, event listeners, themes,
password hashing, key resolution, and more.

```
topic::keycloak::spi::concept              # SPI = Service Provider Interface; Keycloak loads providers via Java ServiceLoader from classpath/providers
topic::keycloak::spi::provider             # provider deployment: drop JAR into providers/ directory; rerun `kc.sh build`
topic::keycloak::spi::factory              # provider pattern: ProviderFactory creates Provider instances per request/session; Provider does work
topic::keycloak::spi::ids                  # each SPI has a unique ID; configure default + per-realm via --spi-<spi-id>-<provider-id>-<key>=value
topic::keycloak::spi::authenticator        # Authenticator SPI: custom auth steps in flows (CAPTCHA, risk score, federated step-up)
topic::keycloak::spi::user-storage         # UserStorageProvider SPI: external user store; legacy DBs, REST APIs, custom directories
topic::keycloak::spi::event-listener       # EventListenerProvider SPI: forward login/admin events to external systems (Kafka, webhook, syslog)
topic::keycloak::spi::protocol-mapper      # ProtocolMapper SPI: custom claim transformations; OIDC and SAML variants
topic::keycloak::spi::password-hash        # PasswordHashProvider SPI: custom hashing algorithms; e.g. for legacy migration
topic::keycloak::spi::policy               # PolicyProviderFactory SPI: custom authorization policy types (e.g. external HTTP policy decision point)
topic::keycloak::spi::theme                # ThemeProvider SPI: dynamic themes (rare); usually themes are static JARs
topic::keycloak::spi::key                  # KeyProvider SPI: custom key sources (HSM, external KMS) for realm signing keys
topic::keycloak::spi::user-profile         # UserProfileProvider SPI: declarative attribute schema; UPConfig is built-in default impl
topic::keycloak::spi::required-action      # RequiredAction SPI: custom required actions (e.g. accept-terms-version)
topic::keycloak::spi::vault                # Vault SPI: external secret resolution backing ${vault.<key>} placeholders
topic::keycloak::spi::identity-provider    # IdentityProvider SPI: custom external IdP integrations beyond OIDC/SAML
topic::keycloak::spi::quarkus-extensions   # quarkus-keycloak-spi modules: keycloak-spi-public + spi-private; package vs Quarkus distribution
topic::keycloak::spi::admin-rest           # custom RealmResourceProvider SPI: extend admin REST API with custom endpoints
topic::keycloak::spi::testing              # Keycloak Testsuite Framework: arquillian-keycloak; modern alternative is Testcontainers + REST
```

---

## Admin REST API and CLI

```
topic::keycloak::admin-api::base           # admin REST base: /admin/realms/<realm>/...; auth via Bearer token from master realm admin
topic::keycloak::admin-api::auth           # auth: token from token endpoint with admin-cli client; client_credentials grant for service automation
topic::keycloak::admin-api::resources      # resources: /users, /clients, /roles, /groups, /authentication, /events, /identity-provider — REST endpoints
topic::keycloak::admin-api::pagination     # pagination via first / max query params; max defaults to 100; user search supports exact / search params
topic::keycloak::admin-api::user-search    # GET /users?search=foo&first=0&max=20 — partial match across username/email/firstName/lastName
topic::keycloak::admin-api::client-find    # GET /clients?clientId=app — filter by exact clientId; returns array (clientId is unique per realm)
topic::keycloak::admin-api::role-by-name   # GET /roles/<name> — by name, not by id; ids are server-generated
topic::keycloak::admin-cli::kcadm          # kcadm.sh: official admin CLI; subcommands: config credentials, get, create, update, delete, get-users
topic::keycloak::admin-cli::kcadm-config   # kcadm.sh config credentials --server URL --realm master --user admin: stores token in ~/.keycloak/kcadm.config
topic::keycloak::admin-cli::kcreg          # kcreg.sh: client registration CLI; uses initial access tokens or Bearer token
topic::keycloak::admin-cli::scripting      # scripting kcadm: combine with jq for JSON manipulation; idempotency requires get-or-create patterns
topic::keycloak::admin-api::java-client    # Keycloak admin Java client (org.keycloak:keycloak-admin-client): typed wrapper over REST API
topic::keycloak::admin-api::operator-bootstrap # Operator: KeycloakRealmImport CRD imports realm JSON declaratively — the Kubernetes-native alternative to kcadm
topic::keycloak::admin-api::terraform      # terraform-provider-keycloak (mrparkers): community provider; declarative realm+client+role+flow as IaC
```

---

## High Availability and Clustering

```
topic::keycloak::ha::concept               # HA goal: multiple Keycloak nodes share state for SSO sessions, authentication state, login failures, realm cache
topic::keycloak::ha::infinispan            # Infinispan caches: sessions, authenticationSessions, offlineSessions, loginFailures, work — distributed across nodes
topic::keycloak::ha::cache-modes           # cache mode: distributed (owners=2 typical) — partial replication; replicated would not scale
topic::keycloak::ha::external-infinispan   # external Infinispan (Keycloak 24+): remote cache cluster for cross-site DR; dedicated cluster lifecycle
topic::keycloak::ha::sticky-sessions       # sticky sessions at LB: not strictly required but reduces cache misses; AUTH_SESSION_ID cookie helps
topic::keycloak::ha::db-pool               # DB connection pool tuning per node; total = nodes × max-pool-size; size DB connection limit accordingly
topic::keycloak::ha::active-active         # active-active across data centres: external Infinispan cross-site replication; complex but supported
topic::keycloak::ha::active-passive        # active-passive: simpler; standby cluster takes over via DNS / LB failover; cold session loss possible
topic::keycloak::ha::operator-statefulset  # Operator deploys StatefulSet; ordered startup; each pod registers with Infinispan cluster on boot
topic::keycloak::ha::startup-time          # cold start: Quarkus distribution boots in seconds; native image faster; preheat caches via warmup requests
topic::keycloak::ha::blue-green            # blue-green upgrade: run two clusters on shared DB; switch LB; complicated by online schema migrations
topic::keycloak::ha::session-persistence   # persistent sessions feature (Keycloak 25+): persist sessions to DB → survives full cluster restart
```

---

## Application Integration

```
topic::keycloak::integration::oidc-libraries # modern integration: standard OIDC libraries (oidc-client-ts, MSAL, Spring Security, Quarkus OIDC) point at realm
topic::keycloak::integration::spring-boot  # Spring Boot: spring-boot-starter-oauth2-resource-server / -client; configure issuer-uri to Keycloak realm
topic::keycloak::integration::quarkus-oidc # Quarkus: quarkus-oidc extension; auth-server-url + client-id; service vs web-app vs hybrid
topic::keycloak::integration::spa-pkce     # SPA: authorization code + PKCE; redirect URI; silent renew via iframe (legacy) or refresh token in memory
topic::keycloak::integration::js-adapter   # keycloak-js: official JavaScript adapter; init({onLoad, pkceMethod}); deprecated for new SPAs in favor of generic libs
topic::keycloak::integration::gatekeeper   # Keycloak Gatekeeper / Louketo: deprecated reverse proxy; use OAuth2 Proxy (oauth2-proxy) instead today
topic::keycloak::integration::oauth2-proxy # oauth2-proxy: sidecar reverse proxy; offloads OIDC from non-OIDC apps; common Kubernetes pattern
topic::keycloak::integration::adapters     # legacy Java/JS/Node adapters: deprecated since Keycloak 17; use generic OIDC libraries instead
topic::keycloak::integration::saml-keycloak-adapter # SAML adapters (Tomcat, WildFly, Jetty): keycloak-saml libraries — maintained, not deprecated
topic::keycloak::integration::backchannel-logout # backchannel logout integration: client implements POST /backchannel-logout; verify logout_token JWT
topic::keycloak::integration::token-introspection # introspection at resource server: validate opaque tokens; necessary if access tokens are not JWTs
topic::keycloak::integration::testcontainers # testcontainers-keycloak: ephemeral Keycloak for integration tests; KeycloakContainer with realm import
```

---

## Migration and Upgrades

```
topic::keycloak::migration::wildfly-to-quarkus # Keycloak 17 cutover: WildFly → Quarkus distribution; standalone.xml replaced by conf/keycloak.conf
topic::keycloak::migration::config-migration # config migration: standalone-ha.xml settings → CLI/conf/env equivalents; many no longer apply
topic::keycloak::migration::adapters-deprecated # Java adapters deprecated in 17; SAML adapters still maintained; OIDC apps migrate to standard libraries
topic::keycloak::migration::nashorn        # Nashorn JS removed (JDK 17 default); Script SPI must opt-in; legacy JS providers may need reimplementation
topic::keycloak::migration::feature-flags  # --features=foo,-bar to enable/disable; many former defaults moved to opt-in / preview
topic::keycloak::migration::db-schema      # Liquibase changesets; auto-applied on first startup of new version; backup DB before upgrades
topic::keycloak::migration::test-upgrade   # test upgrade path on a copy: import realm/users, run new version against DB clone, verify SSO/logins
topic::keycloak::migration::version-policy # supported versions: only latest major; skipped major upgrades may require sequential intermediate steps
topic::keycloak::migration::admin-console-v2 # Admin Console v2 (React) replaces v1 (AngularJS); URL paths changed; bookmarks break
topic::keycloak::migration::realm-export-portability # realm JSON export: stable across versions but new features may not appear; round-trip via UI is safer
topic::keycloak::migration::breaking-changes # check release notes per upgrade: every minor can deprecate or remove behaviour; document as ADRs
```

---

## Multi-Tenancy Patterns

```
topic::keycloak::tenancy::realm-per-tenant # one realm per tenant: strong isolation; per-tenant admin delegation; scales to ~hundreds of realms
topic::keycloak::tenancy::shared-realm     # one realm, tenant attribute on user/group: simpler; weaker isolation; suits multi-tenant SaaS with shared roles
topic::keycloak::tenancy::client-per-tenant # one realm, one client per tenant: in between; clean per-tenant configuration without realm overhead
topic::keycloak::tenancy::realm-scaling-limit # realm count practical limit: thousands; cache memory and admin UI usability degrade beyond
topic::keycloak::tenancy::idp-per-tenant   # tenant-specific external IdP: each realm brokers a different upstream IdP (Azure AD, Okta, Google Workspace)
topic::keycloak::tenancy::onboarding-automation # automation: kcadm + scripts or Operator + KeycloakRealmImport CRD for tenant onboarding
topic::keycloak::tenancy::role-strategy    # role strategy: shared role definitions in shared-realm vs duplicated per-realm in realm-per-tenant
topic::keycloak::tenancy::audit-segmentation # audit segmentation: per-realm event listeners ship to per-tenant SIEM streams; harder in shared-realm
topic::keycloak::tenancy::theme-per-tenant # per-tenant branding: per-realm login/email theme; supports tenant-specific colour, logo, copy
topic::keycloak::tenancy::self-service     # self-service tenant admin: realm-admin role on a per-realm composite; tenant manages users without master-realm access
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Keycloak

Keycloak decks tend to over-index on `bloom::remember` (which endpoint? which
flag?) and severely under-index on `bloom::analyze` (this client gets 401 even
though the token verifies — diagnose whether it's audience, scope mapping,
client roles, or client scope) and `bloom::evaluate` (realm-per-tenant vs
shared realm for a 5000-tenant SaaS). Authentication flows, the difference
between SSO/client/offline sessions, audience and scope mapping in tokens, and
the Quarkus-distribution configuration model are the four areas where shallow
knowledge bites hardest in production.

| Level               | Example card type                                                                                                                                                                                                                |
|---------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What is the Keycloak well-known discovery endpoint URL pattern?                                                                                                                                                                  |
| `bloom::understand` | Why does setting "Full Scope Allowed" to OFF on a client require explicit role mappings, and what failure mode does that prevent?                                                                                                |
| `bloom::apply`      | Configure a confidential client for `client_credentials` grant that emits a custom `tenant_id` claim from a user attribute, with the audience claim correctly set for a downstream resource server                               |
| `bloom::analyze`    | A user's token verifies successfully but the resource server returns 401 with `aud` mismatch. Walk through which mapper, scope, or client setting is responsible and how to fix it without disabling audience checks             |
| `bloom::evaluate`   | A SaaS will have 5,000 tenants with their own login branding and admin staff. Evaluate realm-per-tenant vs shared-realm-with-attribute vs client-per-tenant on isolation, performance, onboarding cost, and per-tenant analytics |

The `bloom::analyze` gap is sharpest across `oidc::*`, `mapper::*`,
`authz::*`, and `flow::*` — token-shape problems are diagnosed by tracing
data flow across realm → client → scope → mapper → flow, and most engineers
cannot do that under pressure. The `bloom::evaluate` gap peaks in
`tenancy::*`, `ha::*`, and `migration::*` — judgement calls with multi-year
consequences.
