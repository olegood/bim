# Istio Tag Taxonomy

Tag taxonomy for Istio, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::istio` — all Istio knowledge lives under this single root.
Search with `tag:topic::istio*` to find every card in the ecosystem.

**Scope:** Covers Istio architecture and control plane, installation and
upgrade, the full traffic management API (VirtualService, DestinationRule,
Gateway, ServiceEntry, Sidecar), resilience patterns and fault injection,
mTLS and zero-trust security, observability, multicluster, ambient mesh
(sidecarless, GA since 1.24), the Envoy extension model, and troubleshooting
the control and data planes (istioctl diagnostics, Envoy's admin API, istiod).

**Version:** Istio 1.32 (1.32.1), checked against istio.io (docs, istioctl reference, supported releases) on
2026-12-13.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+
cards. Traffic management and security each justify a third level throughout.

**Related files:**

- `kubernetes.md` — `topic::k8s::*` Istio runs on Kubernetes; RBAC, namespaces,
  Services, and NetworkPolicy interact directly with mesh behavior. It owns the generic Gateway API
  (`k8s::network::gateway-api`) and the service-mesh overview (`k8s::cncf::service-mesh`)
- `argo-rollouts.md` — `topic::argo-rollouts::traffic::istio` owns how the Rollouts controller changes route weights
  during a canary; this file keeps VirtualService and DestinationRule themselves

---

## Table of Contents

- [Architecture and Core Concepts](#architecture-and-core-concepts)
- [Installation and Upgrade](#installation-and-upgrade)
- [Traffic Management — Routing](#traffic-management--routing)
- [Traffic Management — Load Balancing](#traffic-management--load-balancing)
- [Traffic Management — Gateways](#traffic-management--gateways)
- [Traffic Management — Service Discovery](#traffic-management--service-discovery)
- [Resilience and Fault Injection](#resilience-and-fault-injection)
- [Security — mTLS and Peer Authentication](#security--mtls-and-peer-authentication)
- [Security — Authorization](#security--authorization)
- [Security — JWT and End-User Auth](#security--jwt-and-end-user-auth)
- [Observability](#observability)
- [Sidecar and Proxy Configuration](#sidecar-and-proxy-configuration)
- [Multicluster](#multicluster)
- [Ambient Mesh](#ambient-mesh)
- [Egress and External Services](#egress-and-external-services)
- [Extensibility](#extensibility)
- [Troubleshooting](#troubleshooting)
- [Bloom's Guidance](#blooms-guidance)

---

## Architecture and Core Concepts

```
topic::istio::arch::what-is              # Istio: service mesh; adds traffic management, security, observability without app changes
topic::istio::arch::service-mesh         # service mesh: dedicated infrastructure layer for service-to-service communication
topic::istio::concepts::mesh             # the mesh as a whole: which workloads are in it, what it adds, and what joining it costs
topic::istio::arch::control-plane        # control plane: istiod (Pilot + Citadel + Galley merged); manages config and certificates
topic::istio::arch::data-plane           # data plane: Envoy sidecar proxies intercept all inbound/outbound pod traffic
topic::istio::arch::istiod               # istiod: single binary; xDS API server, CA, config validator, mesh discovery
topic::istio::arch::pilot                # Pilot (inside istiod): service discovery → Envoy xDS config (LDS/RDS/CDS/EDS)
topic::istio::arch::citadel              # Citadel (inside istiod): certificate authority; issues SVID (SPIFFE) certs to workloads
topic::istio::arch::galley               # Galley (inside istiod): config validation and distribution
topic::istio::arch::envoy                # Envoy proxy: C++ L4/L7 proxy; sidecar in each pod; handles all mesh traffic
topic::istio::arch::xds                  # xDS: Envoy's dynamic config API — LDS (listeners), RDS (routes), CDS (clusters), EDS (endpoints)
topic::istio::arch::spiffe               # SPIFFE/SVID: identity standard; each workload gets a X.509 cert with SPIFFE URI SAN
topic::istio::arch::mtls-identity        # mTLS identity: SPIFFE URI encodes trust domain, namespace, service account
topic::istio::arch::config-resources     # core CRDs: VirtualService, DestinationRule, Gateway, ServiceEntry, Sidecar, PeerAuthentication, AuthorizationPolicy
topic::istio::arch::traffic-flow         # traffic flow: app → iptables redirect → Envoy (outbound) → Envoy (inbound) → app
topic::istio::arch::iptables             # iptables interception: istio-init container sets up REDIRECT rules; intercepting all TCP
topic::istio::arch::ports                # ports: Envoy 15000 admin, 15001 outbound, 15006 inbound, 15008 HBONE, 15020 merged metrics, 15021 health, 15053 DNS, 15090 Envoy metrics; istiod 15010/15012 xDS+CA, 15014 monitoring, 15017 webhook
```

---

## Installation and Upgrade

```
topic::istio::install::istioctl          # istioctl: official CLI; install, verify, analyze, debug, proxy-config
topic::istio::install::profiles          # installation profiles: default, demo, minimal, remote, ambient, empty, preview — feature sets
topic::istio::install::profiles::default # default profile: production-ready; Ingress Gateway + istiod
topic::istio::install::profiles::demo    # demo profile: all features enabled; not for production; used in tutorials
topic::istio::install::profiles::minimal # minimal: istiod only; no gateways; bring-your-own gateway pattern
topic::istio::install::profiles::ambient # ambient profile: istiod, istio-cni, ztunnel; no gateways; istioctl install --set profile=ambient, Helm --set profile=ambient
topic::istio::install::iop               # IstioOperator CRD: declarative mesh configuration; meshConfig, components, values
topic::istio::install::k8s-settings      # components.<name>.k8s: resources, replicaCount, hpaSpec, nodeSelector, tolerations; k8s.overlays patch a rendered resource (kind, name, path, value)
topic::istio::install::manifest          # istioctl manifest generate (render YAML without installing), istioctl manifest translate (IstioOperator → Helm values)
topic::istio::install::helm              # Helm install: base + istiod + gateway charts, plus cni + ztunnel for ambient; GitOps-friendly alternative
topic::istio::install::istio-cni         # istio-cni node agent (DaemonSet): sets up pod traffic redirection in place of the istio-init container; required for ambient
topic::istio::install::operator          # in-cluster Istio Operator: deprecated in 1.23, removal announced for 1.24; istioctl install -f IstioOperator still works
topic::istio::install::namespace-label   # istio-injection=enabled label on namespace: auto-inject sidecars into new pods
topic::istio::install::injection-webhook # MutatingWebhookConfiguration: intercepts pod creation, injects Envoy + istio-init
topic::istio::install::injection-annotation # sidecar.istio.io/inject: "false" annotation: opt-out specific pods from injection
topic::istio::install::kube-inject       # istioctl kube-inject -f <file> [--revision]: manual sidecar injection into a manifest, no webhook involved
topic::istio::install::precheck          # istioctl x precheck [--from-version, --revision]: checks the cluster for install and upgrade problems
topic::istio::install::verify            # verifying an install: istioctl install --verify, istioctl upgrade --verify (verify-install is not in istioctl 1.32)
topic::istio::install::analyze           # istioctl analyze: lints mesh config; finds misconfigurations, missing resources
topic::istio::install::upgrade           # upgrade: in-place (istioctl upgrade) vs canary (dual control planes, revision-based)
topic::istio::install::canary-upgrade    # canary upgrade: install new istiod with --revision tag; migrate namespaces gradually
topic::istio::install::revision          # revision: named control plane instance (istio.io/rev label); supports canary upgrades
topic::istio::install::revision-tags     # revision tags: istioctl tag set <tag> --revision <rev>, tag list, tag remove; namespaces label istio.io/rev=<tag>
topic::istio::install::uninstall         # istioctl uninstall --purge (every revision) or --revision <rev>; Helm: delete the gateway, istiod, base releases, then the CRDs
topic::istio::install::meshconfig        # meshConfig: global mesh settings — outboundTrafficPolicy, defaultConfig, extensionProviders
```

---

## Traffic Management — Routing

```
topic::istio::traffic::virtualservice            # VirtualService: defines routing rules for traffic to a service; applied at Envoy
topic::istio::traffic::virtualservice::hosts     # hosts: which service(s) the VS applies to; FQDN, short name, or wildcard
topic::istio::traffic::virtualservice::gateways  # gateways field: list of Gateways VS applies to; mesh = all sidecars (default)
topic::istio::traffic::virtualservice::http      # http routes: match conditions + route destinations; evaluated top-to-bottom
topic::istio::traffic::virtualservice::match     # match: uri, headers, method, queryParams, port, sourceLabels — AND within, OR across
topic::istio::traffic::virtualservice::route     # route: destination host + subset + weight; multi-destination for traffic splitting
topic::istio::traffic::virtualservice::weight    # traffic splitting: weights sum to 100; canary: 90/10 split across subsets
topic::istio::traffic::virtualservice::rewrite   # rewrite: uri prefix rewrite, authority rewrite before forwarding
topic::istio::traffic::virtualservice::redirect  # redirect: HTTP 301/302; redirect to different host/uri; terminates in proxy
topic::istio::traffic::virtualservice::mirror    # mirroring: send copy of traffic to a second destination; -shadow suffix; async
topic::istio::traffic::virtualservice::headers   # header manipulation: request/response add, set, remove header operations
topic::istio::traffic::virtualservice::delegate  # delegate: compose multiple VirtualServices; root VS delegates to child VS
topic::istio::traffic::virtualservice::tcp-tls   # tcp and tls routes: match on port, sniHosts, destinationSubnets; L4 routing and weighted TCP traffic shifting
topic::istio::traffic::destinationrule           # DestinationRule: post-routing policies — subsets, TLS, load balancing, connection pools
topic::istio::traffic::destinationrule::subsets  # subsets: named groups of endpoints by label selector (e.g. version: v1)
topic::istio::traffic::destinationrule::tls      # trafficPolicy.tls: DISABLE, SIMPLE, MUTUAL, ISTIO_MUTUAL — upstream TLS mode
topic::istio::traffic::destinationrule::scope    # exportTo: controls which namespaces see the DestinationRule (. = own ns, * = all)
topic::istio::traffic::destinationrule::traffic-policy # trafficPolicy levels: DR-wide, portLevelSettings (override, not inherited), subset trafficPolicy (inherits, overrides per setting)
topic::istio::traffic::protocol-selection        # protocol selection: Service port name prefix (http-, http2-, grpc-, tcp-, tls-) or appProtocol; else HTTP auto-detect or plain TCP
topic::istio::traffic::gateway-api-mesh          # Gateway API inside the mesh: HTTPRoute with parentRefs to a Service, applied by sidecars or the waypoint; HTTPRoute fields in kubernetes.md
```

---

## Traffic Management — Load Balancing

```
topic::istio::lb::algorithms                     # load balancing algorithms: LEAST_REQUEST (default; LEAST_CONN is its deprecated name), ROUND_ROBIN, RANDOM, PASSTHROUGH
topic::istio::lb::consistent-hash                # consistent hash LB: hashOn (header, cookie, sourceIP, query param) — sticky sessions
topic::istio::lb::locality                       # locality load balancing: prefer endpoints in same region/zone; failover order
topic::istio::lb::locality::failover             # locality failover: exhausted local endpoints → failover priority list of regions
topic::istio::lb::locality::failover-priority    # failoverPriority: ordered labels (topology.istio.io/network, topology.kubernetes.io/region, zone) rank endpoints; needs outlierDetection
topic::istio::lb::locality::distribute           # distribute: weights from a source locality (region/zone/subzone, * wildcard) to target localities; only one of distribute, failover, failoverPriority
topic::istio::lb::warm-up                        # warmupDurationSecs: ramp up new endpoints gradually; avoid cold-start overload
topic::istio::lb::connection-pool                # connectionPool: TCP/HTTP connection limits per upstream; circuit breaker at connection level
topic::istio::lb::connection-pool::tcp           # tcp connectionPool: maxConnections, connectTimeout, tcpKeepalive
topic::istio::lb::connection-pool::http          # http connectionPool: http1MaxPendingRequests, http2MaxRequests, maxRequestsPerConnection
```

---

## Traffic Management — Gateways

```
topic::istio::gateway::concept                   # Gateway: configures L4–L6 load balancer at mesh edge; selects gateway proxy pod
topic::istio::gateway::selector                  # selector: matches gateway proxy pod labels (e.g. istio: ingressgateway)
topic::istio::gateway::servers                   # servers: port, protocol (HTTP, HTTPS, GRPC, TCP, TLS), hosts, tls config
topic::istio::gateway::vs-binding                # binding VS to Gateway: set gateways field in VirtualService to the Gateway name
topic::istio::gateway::tls::simple              # TLS simple mode: HTTPS termination at gateway; credentialName → K8s Secret
topic::istio::gateway::tls::passthrough         # TLS passthrough mode: SNI-based routing; TLS terminated at the backend service
topic::istio::gateway::tls::mutual              # TLS mutual mode (mTLS): gateway validates client certificate; credentialName for CA
topic::istio::gateway::tls::credential           # credentialName Secret: tls.crt + tls.key (or cert + key), ca.crt or a <name>-cacert Secret for MUTUAL; in the gateway's namespace; served over SDS
topic::istio::gateway::tls::https-redirect       # tls.httpsRedirect: true on an HTTP server: 301 redirect of every http request to HTTPS
topic::istio::gateway::ingress                   # ingress gateway: entry point for external → mesh traffic; istio-ingressgateway pod
topic::istio::gateway::egress                    # egress gateway: controlled exit point for mesh → external traffic
topic::istio::gateway::install                   # gateway deployment: istio/gateway Helm chart, IstioOperator ingressGateways/egressGateways, inject.istio.io/templates: gateway, Gateway API auto-deploy
topic::istio::gateway::multi-gateway             # multiple gateways: separate gateway pods per team or use-case via selector labels
topic::istio::gateway::k8s-ingress               # Kubernetes Ingress served by Istio: ingressClassName: istio, IngressClass controller istio.io/ingress-controller; fewer features than Gateway
topic::istio::gateway::kubernetes-gateway-api    # Istio's implementation of the Gateway API as an alternative to its own CRDs — generic standard (GatewayClass/HTTPRoute) in kubernetes.md (topic::k8s::network::gateway-api)
```

---

## Traffic Management — Service Discovery

```
topic::istio::service-entry::concept             # ServiceEntry: add external services to mesh registry; enables mesh-level policies
topic::istio::service-entry::location            # location: MESH_INTERNAL (k8s services) vs MESH_EXTERNAL (outside cluster)
topic::istio::service-entry::resolution          # resolution: NONE, STATIC, DNS, DNS_ROUND_ROBIN — how to resolve endpoints
topic::istio::service-entry::endpoints           # workloadSelector or endpoints list: static IPs / DNS names for external hosts
topic::istio::service-entry::use-cases           # use cases: external DB, SaaS API, VM workload, cross-cluster service
topic::istio::service-entry::egress-control      # egress control: REGISTRY_ONLY outbound policy + ServiceEntry = allowlist approach
topic::istio::service-entry::dns-proxy           # DNS proxying: ISTIO_META_DNS_CAPTURE (sidecars, off by default; on in ambient since 1.25); address auto-allocation (networking.istio.io/enable-autoallocate-ip)
topic::istio::workload-entry                     # WorkloadEntry: VM/bare-metal workload registration; paired with ServiceEntry
topic::istio::workload-group                     # WorkloadGroup: template for auto-registering VM WorkloadEntry instances
```

---

## Resilience and Fault Injection

```
topic::istio::resilience::timeout                # timeout: VirtualService http[].timeout (e.g. "5s"); proxy-enforced request timeout
topic::istio::resilience::retry                  # retry: attempts, perTryTimeout, retryOn — what triggers a retry
topic::istio::resilience::retry::conditions      # retryOn values: 5xx, gateway-error, connect-failure, retriable-4xx, reset, envoy-ratelimited
topic::istio::resilience::retry::idempotency     # retrying non-idempotent requests: risk of duplicate side-effects; use retryOn carefully
topic::istio::resilience::circuit-breaker        # circuit breaker: outlierDetection in DestinationRule; ejects unhealthy endpoints
topic::istio::resilience::outlier-detection      # outlierDetection: consecutive5xxErrors, interval, baseEjectionTime, maxEjectionPercent
topic::istio::resilience::outlier-detection::fields # consecutiveGatewayErrors, consecutive5xxErrors, minHealthPercent — key fields
topic::istio::resilience::outlier-vs-cb          # outlierDetection IS the circuit breaker in Istio; no separate CB resource
topic::istio::resilience::fault-injection        # fault injection: deliberately introduce failures to test resilience; VirtualService fault
topic::istio::resilience::fault::delay           # delay fault: fixedDelay + percentage; e.g. inject 5s delay for 50% of requests
topic::istio::resilience::fault::abort           # abort fault: httpStatus + percentage; inject HTTP 503 for 10% of requests
topic::istio::resilience::fault::vs-retry        # fault injection + retry interaction: abort faults bypass retries (intentional)
topic::istio::resilience::fault::testing         # fault injection use cases: chaos testing, SLO validation, dependency failure simulation
topic::istio::resilience::timeout-retry-order    # interaction: timeout is per-attempt; retries multiply total max wait time
```

---

## Security — mTLS and Peer Authentication

```
topic::istio::security::mtls::concept            # mTLS: mutual TLS between sidecars; encrypts + authenticates service-to-service traffic
topic::istio::security::mtls::auto-mtls          # auto mTLS: enabled by default (1.5+); Pilot detects sidecar presence, upgrades to mTLS
topic::istio::security::mtls::strict             # STRICT mode: only mTLS allowed; plaintext connections rejected
topic::istio::security::mtls::permissive         # PERMISSIVE mode: accept both mTLS and plaintext; migration / legacy compatibility
topic::istio::security::mtls::disable            # DISABLE mode: turn off mTLS for a workload; use only for special cases
topic::istio::security::peer-auth                # PeerAuthentication: configures mTLS mode per namespace or workload
topic::istio::security::peer-auth::scope         # scope: mesh-wide (root ns), namespace-wide, workload-specific (selector)
topic::istio::security::peer-auth::portlevel     # portLevelMtls: override mTLS mode per port within a PeerAuthentication
topic::istio::security::peer-auth::mesh-policy   # mesh-wide policy: PeerAuthentication in istio-system namespace without selector
topic::istio::security::cert-rotation            # certificate rotation: istiod rotates workload certs automatically (default 24h)
topic::istio::security::cert-rotation::config    # workloadCertTtl, maxWorkloadCertTtl: configuring cert lifetime in meshConfig
topic::istio::security::cacerts                  # custom CA: plug in external CA by mounting cacerts Secret into istiod
topic::istio::security::spiffe-trust-domain      # trust domain: trustDomain in meshConfig; part of SPIFFE URI; cross-cluster peering
```

---

## Security — Authorization

```
topic::istio::security::authz::concept           # AuthorizationPolicy: L4/L7 access control; replaces K8s NetworkPolicy for mesh traffic
topic::istio::security::authz::action            # action: ALLOW, DENY, AUDIT, CUSTOM — what the policy does on match
topic::istio::security::authz::default           # default behavior: no policy = allow all; any ALLOW policy = deny-by-default for that workload
topic::istio::security::authz::deny-all          # deny-all: empty AuthorizationPolicy with no rules; blocks everything; explicit baseline
topic::istio::security::authz::allow-all         # allow-all: AuthorizationPolicy with rules: [{}]; passthrough; useful during migration
topic::istio::security::authz::selector          # selector: workload selector; absent = namespace-wide; in root ns = mesh-wide
topic::istio::security::authz::target-refs       # targetRefs: attach to a Gateway, GatewayClass, Service (waypoints only) or ServiceEntry; exclusive with selector; L7 policy on a waypoint
topic::istio::security::authz::ingress           # authorization at the ingress gateway: policy selecting the gateway pods; remoteIpBlocks, client IP from XFF via gatewayTopology.numTrustedProxies
topic::istio::security::authz::rules             # rules: list of {from, to, when} blocks; OR across rules, AND within a rule
topic::istio::security::authz::from              # from: source.principals, source.namespaces, source.ipBlocks, source.remoteIpBlocks
topic::istio::security::authz::to                # to: operation.hosts, operation.ports, operation.methods, operation.paths
topic::istio::security::authz::when              # when: conditions on request attributes — headers, JWT claims, source IP
topic::istio::security::authz::principal         # principal: SPIFFE URI pattern; cluster.local/ns/<ns>/sa/<sa>; wildcard supported
topic::istio::security::authz::namespace-isolation # namespace isolation pattern: allow only same-ns + ingress gateway principals
topic::istio::security::authz::layer             # layered authz: DENY policies checked first, then ALLOW; AUDIT always applies
topic::istio::security::authz::custom            # CUSTOM action: delegate to external authorizer (OPA, ext_authz); extensionProvider config
```

---

## Security — JWT and End-User Auth

```
topic::istio::security::jwt::request-auth        # RequestAuthentication: validates JWT in Authorization header or custom location
topic::istio::security::jwt::jwks                # jwks / jwksUri: JSON Web Key Set; Istio fetches and caches public keys for validation
topic::istio::security::jwt::claims              # JWT claims available in AuthorizationPolicy when conditions; e.g. request.auth.claims[iss]
topic::istio::security::jwt::forwarding          # forwardOriginalToken: pass validated JWT to upstream; false = strip after validation
topic::istio::security::jwt::invalid-token       # invalid token: 401 returned by Envoy; missing token: request still proceeds (use AuthzPolicy to enforce)
topic::istio::security::jwt::require             # require JWT: RequestAuthentication alone does NOT block missing tokens; add AuthzPolicy with notValues
topic::istio::security::jwt::combo               # end-user authN pattern: RequestAuthentication (validate) + AuthorizationPolicy (enforce)
topic::istio::security::jwt::audiences           # audiences: validate aud claim; restrict which service a token is valid for
```

---

## Observability

```
topic::istio::observability::metrics             # standard Envoy metrics: request count, duration, size; exported as Prometheus histograms
topic::istio::observability::metrics::labels     # metric labels: reporter, source/destination workload/namespace/principal, response_code
topic::istio::observability::metrics::standard   # standard metrics: istio_requests_total, istio_request_duration_milliseconds, istio_tcp_*
topic::istio::observability::prometheus           # Prometheus scraping: PodMonitor or ServiceMonitor; istiod and Envoy /stats/prometheus
topic::istio::observability::grafana             # Grafana dashboards: Istio Workload, Service, Control Plane, Mesh dashboards
topic::istio::observability::kiali               # Kiali: service graph, traffic flow, validation of Istio config; namespace-scoped views
topic::istio::observability::tracing             # distributed tracing: Envoy propagates B3/W3C trace headers; sends spans to collector
topic::istio::observability::tracing::providers  # trace backends: Jaeger, Zipkin, Tempo; configured as extensionProvider in meshConfig
topic::istio::observability::tracing::sampling   # trace sampling: tracing.sampling in meshConfig (0–100); 1% default in production
topic::istio::observability::tracing::headers    # trace header propagation: app MUST forward x-b3-traceid, x-request-id etc. to maintain trace
topic::istio::observability::access-logs         # access logs: Envoy logs each request; disabled by default; enable in meshConfig or Telemetry API
topic::istio::observability::telemetry-api       # Telemetry API: per-workload/namespace overrides for metrics, tracing, access logging
topic::istio::observability::telemetry-api::tracing # Telemetry tracing: override sampling rate, custom tags, disable tracing per workload
topic::istio::observability::telemetry-api::metrics # Telemetry metrics: add/drop labels, disable metrics selectively per workload
```

---

## Sidecar and Proxy Configuration

```
topic::istio::sidecar::resource                  # Sidecar resource: scope Envoy's config to reduce overhead; limit egress hosts visible
topic::istio::sidecar::egress-hosts              # egress hosts: limit which services a workload's sidecar knows about; performance optimization
topic::istio::sidecar::ingress-listener          # ingressListener: override Envoy listener config for inbound traffic on a specific port
topic::istio::sidecar::outbound-policy           # outboundTrafficPolicy: REGISTRY_ONLY blocks unknown external traffic; ALLOW_ANY is default
topic::istio::sidecar::proxy-config              # ProxyConfig (annotation / meshConfig): override per-pod Envoy config (concurrency, tracing, etc.)
topic::istio::sidecar::resource-limits           # sidecar resource requests/limits: set in meshConfig defaultConfig or pod annotation
topic::istio::sidecar::iptables-exclusion        # traffic.sidecar.istio.io/excludeOutboundPorts: bypass proxy for specific ports
topic::istio::sidecar::startup-order             # holdApplicationUntilProxyStarts (values.global.proxy or proxy.istio.io/config): app waits for Envoy; native sidecars (sidecar.istio.io/nativeSidecar)
topic::istio::sidecar::istioctl-proxy-config     # istioctl proxy-config: inspect Envoy listeners/routes/clusters/endpoints for a pod
topic::istio::sidecar::istioctl-proxy-status     # istioctl proxy-status: sync state (Synced/Stale/NOT SENT) between istiod and each Envoy
```

---

## Multicluster

```
topic::istio::multicluster::models               # deployment models: single-network vs multi-network; single-control-plane vs multi-primary
topic::istio::multicluster::primary-remote       # primary-remote: one istiod controls remote cluster; simpler but single point of control
topic::istio::multicluster::multi-primary        # multi-primary: istiod in each cluster; HA; requires shared root CA or trust domain peering
topic::istio::multicluster::network-models       # single-network: pods routable across clusters; multi-network: requires east-west gateway
topic::istio::multicluster::east-west-gateway    # east-west gateway: routes cross-cluster service traffic in multi-network model
topic::istio::multicluster::service-discovery    # cross-cluster discovery: istiod reads remote cluster's K8s API for endpoint discovery
topic::istio::multicluster::trust                # cross-cluster trust: shared root CA or certificate chaining; SPIFFE trust domain federation
topic::istio::multicluster::serviceentry-use     # ServiceEntry for cross-cluster in primary-remote: manually wire remote services
```

---

## Ambient Mesh

```
topic::istio::ambient::concept                   # ambient mesh: sidecarless data plane (GA in Istio 1.24); no Envoy in pod
topic::istio::ambient::ztunnel                   # ztunnel: per-node L4 proxy (DaemonSet); handles mTLS + basic L4 policies for ambient
topic::istio::ambient::waypoint                  # waypoint proxy: per-namespace/service L7 Envoy proxy; opt-in for L7 features
topic::istio::ambient::waypoint-deploy           # istioctl waypoint apply -n <ns> [--name, --for, --enroll-namespace, --wait]: a Gateway of gatewayClassName istio-waypoint; waypoint list, status, delete
topic::istio::ambient::use-waypoint              # istio.io/use-waypoint=<name> on a namespace, Service, pod, or ServiceEntry; istio.io/waypoint-for: service (default), workload, all, none
topic::istio::ambient::l4-vs-l7                  # ztunnel handles L4 (mTLS, authz); waypoint handles L7 (routing, retries, JWT) — opt-in
topic::istio::ambient::enrollment                # namespace enrollment: istio.io/dataplane-mode=ambient label; no pod restart needed
topic::istio::ambient::vs-sidecar               # ambient vs sidecar: no per-pod overhead, no restart on inject; fewer resources; less isolation
topic::istio::ambient::hbone                     # HBONE (HTTP-Based Overlay Network Encapsulation): tunneling protocol between ztunnels
topic::istio::ambient::waypoint-traffic          # routing via waypoint: HTTPRoute or VirtualService targeting a waypoint-enabled service
```

---

## Egress and External Services

```
topic::istio::egress::outbound-policy            # outboundTrafficPolicy: REGISTRY_ONLY = block unknown; ALLOW_ANY = passthrough (default)
topic::istio::egress::service-entry              # ServiceEntry: register external service in mesh; apply VirtualService + DestinationRule to it
topic::istio::egress::egress-gateway             # egress gateway: funnel all external traffic through a dedicated gateway pod
topic::istio::egress::egress-gateway::pattern    # egress pattern: VirtualService routes to egressgateway; DR sets TLS origination; SE for external
topic::istio::egress::tls-origination            # TLS origination: proxy upgrades HTTP → HTTPS to external; SIMPLE or MUTUAL in DR tls config
topic::istio::egress::sni-passthrough            # SNI passthrough: TLS not terminated; SNI routing via VS tcp routes + SE resolution=DNS
```

---

## Extensibility

```
topic::istio::extensibility::envoyfilter         # EnvoyFilter: low-level Envoy config patch; last resort; version-sensitive; powerful but fragile
topic::istio::extensibility::envoyfilter::ops    # EnvoyFilter operations: ADD, REMOVE, REPLACE, INSERT_BEFORE, INSERT_AFTER, MERGE
topic::istio::extensibility::wasm                # Wasm plugins: portable Envoy extensions; safer than EnvoyFilter; WasmPlugin CRD (1.12+)
topic::istio::extensibility::wasm-plugin         # WasmPlugin CRD: url (OCI image or HTTP), phase (AUTHN/AUTHZ/STATS), pluginConfig
topic::istio::extensibility::ext-authz           # External authorization: CUSTOM AuthorizationPolicy + extensionProvider (ext_authz gRPC/HTTP)
topic::istio::extensibility::rate-limit          # Rate limiting: external rate limit service (e.g. Envoy rate limit) via EnvoyFilter or WASM
topic::istio::extensibility::lua-filter          # Lua HTTP filter via EnvoyFilter: inline script; avoid in production (prefer WASM)
```

---

## Troubleshooting

Config linting (`install::analyze`) and `istioctl proxy-config` / `proxy-status` (`sidecar::*`) keep their homes above.

```
topic::istio::troubleshoot::describe             # istioctl x describe pod|service <name>: the Service, VirtualService, DestinationRule, and mTLS/PeerAuthentication that apply
topic::istio::troubleshoot::validation-webhook   # validating webhook: istiod rejects a malformed Istio resource at kubectl apply; semantic errors (missing subset, host) pass, analyze finds them
topic::istio::troubleshoot::injection            # sidecar missing: namespace not labeled, pod created before the label (restart it), inject=false, webhook unreachable; istioctl x check-inject
topic::istio::troubleshoot::istiod               # control plane: kubectl logs deploy/istiod, istioctl admin log --level, ControlZ on 9876 (istioctl dashboard controlz), /debug/syncz on 15014, istioctl x internal-debug syncz
topic::istio::troubleshoot::istiod-metrics       # istiod metrics: pilot_xds (connected proxies), pilot_xds_pushes, pilot_xds_push_time, pilot_proxy_convergence_time, pilot_total_xds_rejects
topic::istio::troubleshoot::envoy-admin          # Envoy admin API on localhost:15000: config_dump, clusters, listeners, stats; pilot-agent request GET <path>; istioctl dashboard proxy <pod>
topic::istio::troubleshoot::envoy-logs           # istio-proxy container logs; istioctl proxy-config log <pod> --level rbac:debug, --reset; sidecar.istio.io/logLevel annotation
topic::istio::troubleshoot::response-flags       # Envoy access-log response flags: UH no healthy upstream, UF connect failure, UO overflow (circuit breaker), NR no route, URX retries exhausted, UT timeout, FI/DI fault
topic::istio::troubleshoot::traffic              # traffic problems: 503 after a DestinationRule (subset or TLS mismatch), VS ignored at the ingress gateway, 503 on headless services, double TLS, fault with retry
topic::istio::troubleshoot::security             # security problems: 403 RBAC: access denied, HTTP-only fields on TCP ports, policy on the wrong target; rbac debug "enforced denied"; istioctl x authz check <pod>
topic::istio::troubleshoot::certs                # istioctl proxy-config secret <pod>: workload cert (default) and ROOTCA, validity dates; decode with openssl x509; root CA mismatch
topic::istio::troubleshoot::ambient              # ambient data plane: istioctl ztunnel-config workload|service|certificate|policy|connections, kubectl logs ds/ztunnel, istioctl waypoint status
topic::istio::troubleshoot::bug-report           # istioctl bug-report: an archive of cluster state, Istio resources, istiod and proxy logs and config; --include/--exclude namespaces
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Istio

Istio decks are heavily `bloom::remember` (list the four traffic management CRDs)
and `bloom::understand` (what does PERMISSIVE mTLS mean). Day-to-day Istio work is
mostly debugging: given a broken or incomplete config, identify the problem and fix
it. That demands `bloom::apply` (write a VirtualService that routes 20% of traffic
to v2) and `bloom::analyze` (traffic is bypassing the retry policy — trace through
which resource is misconfigured). STRICT mTLS + AuthorizationPolicy interaction and
the VirtualService/DestinationRule split of responsibilities are the highest-density
failure areas.

| Level               | Example card type                                                                                                                             |
|---------------------|-----------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What are the three mTLS modes in PeerAuthentication?                                                                                          |
| `bloom::understand` | Why does RequestAuthentication alone not block requests with missing JWTs?                                                                    |
| `bloom::apply`      | Write the VirtualService and DestinationRule to split traffic 90/10 between v1 and v2 subsets of the `reviews` service                        |
| `bloom::analyze`    | A service is rejecting all requests with 403 after enabling STRICT mTLS — list the possible causes and the istioctl commands to diagnose each |
| `bloom::evaluate`   | Should this namespace use a Sidecar resource to scope egress, or rely on the default ALLOW_ANY policy? Justify based on blast-radius concerns |
