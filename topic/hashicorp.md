# HashiCorp Tag Taxonomy

Tag taxonomy for the HashiCorp ecosystem (Vault, Terraform, Consul, Nomad, Packer,
Boundary, Vagrant), following the `topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::hashicorp` — all HashiCorp product knowledge lives under this root.
Each product also has its own sub-root, e.g. `topic::hashicorp::vault`,
`topic::hashicorp::terraform`. Search with `tag:topic::hashicorp*` to find every
card across the entire ecosystem, or `tag:topic::hashicorp::vault*` to scope to one tool.

**Scope:** Covers the six core HashiCorp tools (Vault, Terraform, Consul, Nomad, Packer, Boundary) plus Vagrant:
the Vagrantfile DSL, boxes, providers (VirtualBox, VMware Desktop, Parallels, libvirt, Hyper-V, Docker, QEMU),
networking, synced folders, provisioners, the CLI, plugins, and Apple Silicon / ARM specifics. HCP (HashiCorp Cloud
Platform) managed versions are noted where they differ significantly from self-hosted; Terraform Cloud / Enterprise
live under Terraform, and Vagrant Cloud / the HCP Vagrant Box Registry under Vagrant. Packer owns building images in
general (including its `vagrant` post-processor); Vagrant's packaging area keeps the box format and box hosting.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Vault secret engines and Terraform state management each justify a third level throughout.
`hashicorp::vagrant::*` is the four-level exception (`vagrant::<area>::<leaf>`), with a fifth level only under
providers and networking (`vagrant::providers::virtualbox::vmx`, `vagrant::network::private::dhcp`).

**Related files:**

- `kubernetes.md` — `topic::k8s::security::secrets-mgmt` (Vault integration via ESO / CSI)

---

## Table of Contents

- [Vault — Core Concepts](#vault--core-concepts)
- [Vault — Authentication Methods](#vault--authentication-methods)
- [Vault — Secret Engines](#vault--secret-engines)
- [Vault — Policies and Access Control](#vault--policies-and-access-control)
- [Vault — Operations](#vault--operations)
- [Terraform — Fundamentals](#terraform--fundamentals)
- [Terraform — Providers and Resources](#terraform--providers-and-resources)
- [Terraform — State Management](#terraform--state-management)
- [Terraform — Modules](#terraform--modules)
- [Terraform — Workspaces and Collaboration](#terraform--workspaces-and-collaboration)
- [Terraform — Advanced Features](#terraform--advanced-features)
- [Consul — Core Concepts](#consul--core-concepts)
- [Consul — Service Mesh](#consul--service-mesh)
- [Consul — Operations](#consul--operations)
- [Nomad — Core Concepts](#nomad--core-concepts)
- [Nomad — Job Specification](#nomad--job-specification)
- [Nomad — Operations](#nomad--operations)
- [Packer](#packer)
- [Vagrant — Core Concepts](#vagrant--core-concepts)
- [Vagrant — Vagrantfile](#vagrant--vagrantfile)
- [Vagrant — Boxes](#vagrant--boxes)
- [Vagrant — Providers](#vagrant--providers)
- [Vagrant — Networking](#vagrant--networking)
- [Vagrant — Synced Folders](#vagrant--synced-folders)
- [Vagrant — Provisioning](#vagrant--provisioning)
- [Vagrant — Multi-Machine Environments](#vagrant--multi-machine-environments)
- [Vagrant — CLI Commands](#vagrant--cli-commands)
- [Vagrant — SSH and Access](#vagrant--ssh-and-access)
- [Vagrant — Plugins](#vagrant--plugins)
- [Vagrant — Apple Silicon / ARM](#vagrant--apple-silicon--arm)
- [Vagrant — Packaging and Distribution](#vagrant--packaging-and-distribution)
- [Vagrant — Cloud and Box Registry](#vagrant--cloud-and-box-registry)
- [Vagrant — Troubleshooting](#vagrant--troubleshooting)
- [Vagrant — Patterns and Best Practices](#vagrant--patterns-and-best-practices)
- [Boundary](#boundary)
- [HashiCorp Cloud Platform (HCP)](#hashicorp-cloud-platform-hcp)
- [Cross-Product Patterns](#cross-product-patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Vault — Core Concepts

```
topic::hashicorp::vault::concepts::what-is       # Vault: secrets management, encryption as a service, identity-based access
topic::hashicorp::vault::concepts::architecture   # server, storage backend, barrier, audit device, UI/CLI/API
topic::hashicorp::vault::concepts::seal           # seal/unseal: Shamir's secret sharing, auto-unseal via KMS/HSM
topic::hashicorp::vault::concepts::init           # vault operator init: root token, unseal keys, key shares/threshold
topic::hashicorp::vault::concepts::token          # token: accessor, TTL, policies, renewable, orphan vs child token
topic::hashicorp::vault::concepts::lease          # lease: TTL, renewable, revocable — lifecycle of a dynamic secret
topic::hashicorp::vault::concepts::dynamic-secrets # dynamic credentials: generated on demand, short-lived, auto-revoked
topic::hashicorp::vault::concepts::secret-path    # path-based routing: auth, secret engines, sys — understanding the namespace
topic::hashicorp::vault::concepts::storage-backends # integrated (Raft), Consul, etcd, S3 — HA implications
topic::hashicorp::vault::concepts::audit-devices  # file, syslog, socket audit devices; every request logged
```

---

## Vault — Authentication Methods

```
topic::hashicorp::vault::auth::token             # token auth: root token, periodic tokens, creating tokens manually
topic::hashicorp::vault::auth::userpass          # username/password: simple human auth, enable and configure
topic::hashicorp::vault::auth::approle           # AppRole: role_id + secret_id, machine-to-machine auth, pull vs push
topic::hashicorp::vault::auth::kubernetes        # Kubernetes auth: service account JWT, bound SA / namespace / audiences
topic::hashicorp::vault::auth::aws               # AWS auth: EC2/IAM methods, instance identity document
topic::hashicorp::vault::auth::ldap              # LDAP/AD auth: group mappings, bind credentials
topic::hashicorp::vault::auth::oidc              # OIDC auth: external IdP, JWT claims to Vault policies
topic::hashicorp::vault::auth::github            # GitHub auth: personal access token, org/team mapping
topic::hashicorp::vault::auth::tls-cert          # TLS certificate auth: client cert, CA bundle, role binding
topic::hashicorp::vault::auth::gcp               # GCP auth: GCE / IAM sub-methods, service account binding
```

---

## Vault — Secret Engines

```
topic::hashicorp::vault::engines::kv             # KV secrets engine: key/value store for static secrets
topic::hashicorp::vault::engines::kv::v1         # KV v1: no versioning, simple read/write/delete
topic::hashicorp::vault::engines::kv::v2         # KV v2: versioning, soft delete, metadata, check-and-set
topic::hashicorp::vault::engines::database        # database engine: dynamic credentials for Postgres, MySQL, MongoDB, etc.
topic::hashicorp::vault::engines::database::roles # static vs dynamic roles: rotation schedules, creation statements
topic::hashicorp::vault::engines::aws             # AWS secrets engine: dynamic IAM creds, assumed role, federation token
topic::hashicorp::vault::engines::pki             # PKI engine: CA hierarchy, issuing TLS certs, ACME support (1.14+)
topic::hashicorp::vault::engines::pki::roles      # PKI roles: allowed_domains, TTL, key type, allowed_uri_sans
topic::hashicorp::vault::engines::ssh             # SSH secrets engine: signed certificates, OTP — replacing long-lived keys
topic::hashicorp::vault::engines::transit         # transit engine: encryption-as-a-service, BYOK, signing, HMAC
topic::hashicorp::vault::engines::transit::ops    # encrypt/decrypt/rewrap/rotate — key rotation without re-fetching data
topic::hashicorp::vault::engines::totp            # TOTP engine: generating/validating time-based OTP codes
topic::hashicorp::vault::engines::gcp             # GCP secrets engine: dynamic service account keys and OAuth tokens
topic::hashicorp::vault::engines::azure           # Azure secrets engine: dynamic service principal credentials
topic::hashicorp::vault::engines::cubbyhole       # cubbyhole: per-token private storage, default for response wrapping
topic::hashicorp::vault::engines::identity        # identity secrets engine: entities, aliases, groups, identity tokens
```

---

## Vault — Policies and Access Control

```
topic::hashicorp::vault::policy::hcl             # HCL policy: path blocks, capabilities list: read write update delete list
topic::hashicorp::vault::policy::capabilities    # create, read, update, delete, list, patch, sudo, deny — semantics
topic::hashicorp::vault::policy::root            # root policy: what it grants, why root tokens must be minimised
topic::hashicorp::vault::policy::default         # default policy: attached to all tokens unless explicitly excluded
topic::hashicorp::vault::policy::deny            # deny capability overrides allow; path precedence rules
topic::hashicorp::vault::policy::glob            # glob patterns in paths: * vs + wildcard behaviour
topic::hashicorp::vault::policy::response-wrapping # wrap_ttl: one-use tokens for secure secret delivery (cubbyhole pattern)
topic::hashicorp::vault::policy::namespaces      # Vault Enterprise namespaces: multi-tenancy, policy isolation
topic::hashicorp::vault::policy::sentinel        # Vault Enterprise Sentinel: policy-as-code, MFA, CIDR enforcement
```

---

## Vault — Operations

```
topic::hashicorp::vault::ops::ha                 # Vault HA: active/standby nodes, Raft integrated storage, leader election
topic::hashicorp::vault::ops::raft               # Raft storage: quorum, snapshot, join/remove peers, autopilot
topic::hashicorp::vault::ops::auto-unseal        # AWS KMS, GCP CKMS, Azure Key Vault, HSM auto-unseal configuration
topic::hashicorp::vault::ops::replication        # Vault Enterprise replication: performance vs DR, primary/secondary
topic::hashicorp::vault::ops::agent              # Vault Agent: auto-auth, caching, template rendering, PID 1 pattern
topic::hashicorp::vault::ops::agent-injector     # Kubernetes mutating webhook: sidecar injection, init/sidecar containers
topic::hashicorp::vault::ops::csi-provider       # CSI secrets store driver: mounting secrets as volumes in pods
topic::hashicorp::vault::ops::seal-migration     # migrating between seal types (Shamir → auto-unseal) without downtime
topic::hashicorp::vault::ops::backup-restore     # Raft snapshot save/restore; backup strategy for storage backends
topic::hashicorp::vault::ops::telemetry          # Prometheus, statsd, dogstatsd metrics; key metrics to monitor
topic::hashicorp::vault::ops::cli                # vault login, read, write, kv get, lease revoke, operator commands
```

---

## Terraform — Fundamentals

```
topic::hashicorp::terraform::concepts::iac       # Infrastructure as Code: declarative, idempotent, version-controlled infra
topic::hashicorp::terraform::concepts::workflow  # write → init → plan → apply → destroy; the core loop
topic::hashicorp::terraform::concepts::init      # terraform init: provider download, backend init, module fetch
topic::hashicorp::terraform::concepts::plan      # terraform plan: diff execution plan, exit codes, -out flag
topic::hashicorp::terraform::concepts::apply     # terraform apply: -auto-approve, partial apply, error handling
topic::hashicorp::terraform::concepts::destroy   # terraform destroy: targeted destroy, dependency ordering
topic::hashicorp::terraform::concepts::hcl       # HCL syntax: blocks, arguments, expressions, built-in functions
topic::hashicorp::terraform::concepts::variables # input variables: type constraints, defaults, validation, sensitive
topic::hashicorp::terraform::concepts::outputs   # output values: depends_on, sensitive flag, cross-module use
topic::hashicorp::terraform::concepts::locals    # local values: intermediate expressions, DRY principle
topic::hashicorp::terraform::concepts::data      # data sources: read-only external data fetched at plan time
topic::hashicorp::terraform::concepts::meta-args # count, for_each, depends_on, lifecycle, provider meta-arguments
topic::hashicorp::terraform::concepts::lifecycle # lifecycle: create_before_destroy, prevent_destroy, ignore_changes, replace_triggered_by
topic::hashicorp::terraform::concepts::expressions # references, conditionals, for expressions, splat, dynamic blocks
topic::hashicorp::terraform::concepts::functions # built-in: toset, merge, lookup, file, templatefile, cidrsubnet, etc.
```

---

## Terraform — Providers and Resources

```
topic::hashicorp::terraform::providers::basics   # provider: plugin, registry address, version constraints
topic::hashicorp::terraform::providers::config   # provider block: alias, assume_role, credential chain
topic::hashicorp::terraform::providers::lock     # .terraform.lock.hcl: provider version pinning, h1 hashes
topic::hashicorp::terraform::providers::registry # Terraform Registry: official, partner, community providers
topic::hashicorp::terraform::providers::aws      # AWS provider: authentication, region, assume_role, default_tags
topic::hashicorp::terraform::providers::kubernetes # kubernetes / helm providers: kubeconfig, exec auth
topic::hashicorp::terraform::providers::vault    # Vault provider: mounting secrets and policies from Terraform
topic::hashicorp::terraform::resources::basics   # resource block: type, name, arguments, attributes
topic::hashicorp::terraform::resources::dependencies # implicit vs explicit dependencies, depends_on ordering
topic::hashicorp::terraform::resources::import   # terraform import / import block (1.5+): bringing existing infra under management
topic::hashicorp::terraform::resources::moved    # moved block: rename/move resources without destroy-recreate
topic::hashicorp::terraform::resources::checks   # check block (1.5+): post-apply assertions on infrastructure state
```

---

## Terraform — State Management

```
topic::hashicorp::terraform::state::purpose      # state file: resource mapping, metadata, performance, dependency graph
topic::hashicorp::terraform::state::remote       # remote backends: S3+DynamoDB, GCS, Azure Blob, Terraform Cloud
topic::hashicorp::terraform::state::locking      # state lock: DynamoDB, GCS condition, preventing concurrent apply
topic::hashicorp::terraform::state::sensitive    # sensitive values stored in state; encryption at rest requirements
topic::hashicorp::terraform::state::manipulation # terraform state list/show/mv/rm/pull/push — when and why
topic::hashicorp::terraform::state::taint        # terraform taint (deprecated) / -replace flag: force resource recreation
topic::hashicorp::terraform::state::workspaces   # workspace state isolation: terraform.tfstate.d/, naming convention
topic::hashicorp::terraform::state::drift        # configuration drift: plan detects divergence, refresh-only mode
topic::hashicorp::terraform::state::split        # splitting state: bounded contexts, cross-state data sources
```

---

## Terraform — Modules

```
topic::hashicorp::terraform::modules::basics     # module: reusable configuration unit, source argument
topic::hashicorp::terraform::modules::sources    # local path, Git URL, Terraform Registry, S3 archive
topic::hashicorp::terraform::modules::versioning # version constraint on registry modules; tag-based Git refs
topic::hashicorp::terraform::modules::structure  # recommended layout: main.tf, variables.tf, outputs.tf, README.md
topic::hashicorp::terraform::modules::inputs-outputs # passing variables in, reading outputs; module attribute references
topic::hashicorp::terraform::modules::root-vs-child # root module (entry point) vs child modules; nesting depth
topic::hashicorp::terraform::modules::composition # assembling root modules from multiple purpose-built child modules
```

---

## Terraform — Workspaces and Collaboration

```
topic::hashicorp::terraform::cloud::basics       # Terraform Cloud: remote runs, VCS-triggered, API-driven workflows
topic::hashicorp::terraform::cloud::workspace    # workspace: state storage, variables, run history, locking
topic::hashicorp::terraform::cloud::vcs          # VCS-triggered runs: PR speculative plans, merge-triggered apply
topic::hashicorp::terraform::cloud::policies     # Sentinel and OPA policies: cost, security, compliance guardrails
topic::hashicorp::terraform::cloud::teams        # teams and permissions: read/plan/apply/admin per workspace
topic::hashicorp::terraform::cloud::registry     # private module registry: publishing, versioning, consumption
topic::hashicorp::terraform::cloud::run-tasks    # run tasks: third-party integrations at plan or apply phase
topic::hashicorp::terraform::cloud::drift-detect # drift detection: scheduled runs in plan-only mode
```

---

## Terraform — Advanced Features

```
topic::hashicorp::terraform::advanced::provisioners # local-exec, remote-exec, file: last-resort escape hatch
topic::hashicorp::terraform::advanced::null-resource # null_resource + triggers: side-effects without a real resource
topic::hashicorp::terraform::advanced::templatefile  # templatefile() function: generating config files from templates
topic::hashicorp::terraform::advanced::testing   # terraform test (1.6+): module unit tests with .tftest.hcl files
topic::hashicorp::terraform::advanced::cdktf     # CDK for Terraform: synthesising HCL from TypeScript/Python/Go code
topic::hashicorp::terraform::advanced::stacks    # Terraform Stacks (HCP, 2024): orchestrating multiple configurations
topic::hashicorp::terraform::advanced::debugging # TF_LOG, TF_LOG_PATH, provider crash logs, plan trace
topic::hashicorp::terraform::advanced::performance # parallelism flag, partial refresh, provider plugin cache
```

---

## Consul — Core Concepts

```
topic::hashicorp::consul::concepts::what-is      # Consul: service discovery, health checking, KV store, service mesh
topic::hashicorp::consul::concepts::architecture # server agents (Raft quorum), client agents, gossip (Serf), gRPC xDS
topic::hashicorp::consul::concepts::datacenter   # datacenter: administrative boundary, WAN federation vs peering
topic::hashicorp::consul::concepts::catalog       # service catalog: services, nodes, health checks registered by agents
topic::hashicorp::consul::concepts::health-checks # TCP, HTTP, gRPC, script checks; TTL checks; deregister_critical
topic::hashicorp::consul::concepts::kv-store      # key/value store: PUT/GET/DELETE, ACL-protected, watch API
topic::hashicorp::consul::concepts::sessions       # sessions: ephemeral keys, leader election pattern, TTL expiry
topic::hashicorp::consul::concepts::watches        # watches: long-polling on services/nodes/KV keys; handler scripts
topic::hashicorp::consul::concepts::dns-interface  # DNS interface: service.consul, tag-based filtering, SRV records
topic::hashicorp::consul::concepts::http-api       # HTTP API: /v1/catalog, /v1/health, /v1/kv, /v1/agent endpoints
```

---

## Consul — Service Mesh

```
topic::hashicorp::consul::mesh::connect          # Consul Connect: sidecar proxy (Envoy), mTLS by default, intentions
topic::hashicorp::consul::mesh::intentions       # intentions: L4 allow/deny rules between services, precedence order
topic::hashicorp::consul::mesh::l7-traffic        # L7 traffic management: service-splitter, service-router, service-resolver
topic::hashicorp::consul::mesh::envoy-proxy       # Envoy as data plane: bootstrapping, xDS API, admin interface
topic::hashicorp::consul::mesh::ingress-gateway   # ingress gateway: external → mesh, listener config, TLS termination
topic::hashicorp::consul::mesh::terminating-gateway # terminating gateway: mesh → external services, SNI passthrough
topic::hashicorp::consul::mesh::mesh-gateway      # mesh gateway: WAN federation traffic, peering, SNI routing
topic::hashicorp::consul::mesh::transparent-proxy # transparent proxy: iptables redirect, no app changes needed
topic::hashicorp::consul::mesh::peering           # cluster peering (Consul 1.13+): cross-datacenter mesh without WAN join
topic::hashicorp::consul::mesh::k8s-integration   # consul-k8s Helm chart, pod annotations, sidecar injection
```

---

## Consul — Operations

```
topic::hashicorp::consul::ops::ha                # HA: 3 or 5 server agents, Raft quorum, leader election
topic::hashicorp::consul::ops::acl               # ACL system: tokens, policies, roles, auth methods, default deny
topic::hashicorp::consul::ops::gossip-encryption # gossip encryption key: consul keygen, config encrypt field
topic::hashicorp::consul::ops::tls               # RPC/HTTPS TLS: CA, server, client certs; verify_incoming/outgoing
topic::hashicorp::consul::ops::snapshot          # consul snapshot save/restore; scheduled snapshot agent (Enterprise)
topic::hashicorp::consul::ops::federation        # WAN federation: server-to-server, datacenter routing for queries
topic::hashicorp::consul::ops::telemetry         # Prometheus /v1/agent/metrics, statsd, key metrics (raft, rpc)
topic::hashicorp::consul::ops::cli               # consul members, info, catalog services, kv get/put, watch, debug
```

---

## Nomad — Core Concepts

```
topic::hashicorp::nomad::concepts::what-is       # Nomad: workload orchestrator for containers, binaries, VMs, Java
topic::hashicorp::nomad::concepts::architecture  # server (Raft quorum, scheduler), client agents, regions/datacenters
topic::hashicorp::nomad::concepts::scheduler     # scheduler types: service, batch, system, sysbatch — placement strategies
topic::hashicorp::nomad::concepts::bin-packing   # bin-packing vs spread scheduling: utilisation vs resilience
topic::hashicorp::nomad::concepts::evaluation    # evaluation: triggered on job submit/change, produces allocations
topic::hashicorp::nomad::concepts::allocation    # allocation: assignment of task group to a client node
topic::hashicorp::nomad::concepts::federation    # multi-region federation: region routing, global namespaces
topic::hashicorp::nomad::concepts::acl           # ACL: tokens, policies, roles, namespaces, sentinel (Enterprise)
```

---

## Nomad — Job Specification

```
topic::hashicorp::nomad::jobspec::job            # job block: type, datacenters, namespace, priority, constraints
topic::hashicorp::nomad::jobspec::group          # group block: count, restart, reschedule, ephemeral_disk, network
topic::hashicorp::nomad::jobspec::task           # task block: driver, config, resources (cpu/memory), env, template
topic::hashicorp::nomad::jobspec::drivers        # task drivers: docker, exec, java, raw_exec, podman, qemu
topic::hashicorp::nomad::jobspec::docker-driver  # docker driver: image, ports, volumes, auth, devices, privileged
topic::hashicorp::nomad::jobspec::resources      # resources: cpu (MHz), memory (MB), memory_max, cores
topic::hashicorp::nomad::jobspec::services       # service block: Consul integration, checks, tags, connect (mesh)
topic::hashicorp::nomad::jobspec::network        # network mode: host, bridge, cni; port labels, static vs dynamic
topic::hashicorp::nomad::jobspec::template       # template block: Consul-Template, Vault secrets injection, env rendering
topic::hashicorp::nomad::jobspec::vault          # Vault integration: policies, change_mode, namespace
topic::hashicorp::nomad::jobspec::constraints    # constraints: kernel, attribute, meta, device; affinity; spread
topic::hashicorp::nomad::jobspec::update         # update stanza: rolling deploy, canary, max_parallel, health_check
topic::hashicorp::nomad::jobspec::migrate        # migrate stanza: draining allocs when nodes are drained
topic::hashicorp::nomad::jobspec::lifecycle      # lifecycle hooks: prestart, poststart, poststop sidecar tasks
topic::hashicorp::nomad::jobspec::scaling        # scaling block (Enterprise / OSS 1.0+): min, max, policy for autoscaling
```

---

## Nomad — Operations

```
topic::hashicorp::nomad::ops::deploy             # nomad job run/plan/stop/revert; canary promotion; -check-index
topic::hashicorp::nomad::ops::node-drain         # node drain: eligibility, deadline, migrate-policy, force flag
topic::hashicorp::nomad::ops::gc                 # garbage collection: job/eval/alloc GC; nomad system gc
topic::hashicorp::nomad::ops::raft               # Raft quorum, server join/leave, autopilot, snapshot
topic::hashicorp::nomad::ops::variables          # Nomad Variables (1.4+): encrypted key-value store, job-scoped
topic::hashicorp::nomad::ops::telemetry          # Prometheus metrics, key signals: pending allocs, unplaced evals
topic::hashicorp::nomad::ops::cli                # nomad job/node/alloc/status/logs/exec commands
topic::hashicorp::nomad::ops::csi               # CSI storage plugins: external volumes, lifecycle, plugin jobs
```

---

## Packer

```
topic::hashicorp::packer::concepts::what-is      # Packer: immutable image builder for cloud, VMs, containers
topic::hashicorp::packer::concepts::workflow     # build template → run builders → provision → post-process → artifact
topic::hashicorp::packer::hcl::template          # HCL2 template: packer block, source block, build block
topic::hashicorp::packer::builders               # builders: amazon-ebs, googlecompute, azure-arm, docker, vsphere-iso
topic::hashicorp::packer::provisioners           # provisioners: shell, ansible, chef, puppet, file — in-image config
topic::hashicorp::packer::post-processors        # post-processors: compress, manifest, vagrant, docker-tag/push
topic::hashicorp::packer::variables              # variable blocks, var files, PKR_VAR_ env vars, sensitive
topic::hashicorp::packer::parallel-builds        # running multiple source blocks in parallel within one build
topic::hashicorp::packer::plugins                # plugin architecture (1.7+): packer init, packer.required_plugins
topic::hashicorp::packer::debugging              # PACKER_LOG, on_error=ask, breakpoint provisioner
```

---

## Vagrant — Core Concepts

```
topic::hashicorp::vagrant::concepts::what-is       # Vagrant: reproducible dev/test VM environments declared in code
topic::hashicorp::vagrant::concepts::philosophy    # one VM definition → identical environment for every dev, every CI run
topic::hashicorp::vagrant::concepts::architecture  # Ruby DSL → provider plugin → hypervisor; box artifact + Vagrantfile
topic::hashicorp::vagrant::concepts::lifecycle     # init → up → provision → suspend/halt → destroy
topic::hashicorp::vagrant::concepts::vs-docker     # full-VM isolation (kernel, syscalls) vs container; when each fits
topic::hashicorp::vagrant::concepts::vs-cloud-init # local-first iterative dev vs cloud-init's one-shot first-boot model
topic::hashicorp::vagrant::concepts::project-dir   # project dir = working directory + .vagrant/ machine state + Vagrantfile
topic::hashicorp::vagrant::concepts::dotvagrant    # .vagrant/: machines/<name>/<provider>/id, action_*, private_key
topic::hashicorp::vagrant::concepts::home-dir      # ~/.vagrant.d/: boxes cache, plugins, insecure key, global config
topic::hashicorp::vagrant::concepts::env-vars      # VAGRANT_HOME, VAGRANT_DEFAULT_PROVIDER, VAGRANT_LOG, VAGRANT_NO_PARALLEL
```

---

## Vagrant — Vagrantfile

```
topic::hashicorp::vagrant::file::structure         # Vagrant.configure("2") block; config object; v2 API
topic::hashicorp::vagrant::file::ruby-dsl          # it's real Ruby: loops, conditionals, helper methods, requires
topic::hashicorp::vagrant::file::config-vm         # config.vm.box, .hostname, .boot_timeout, .post_up_message, .guest
topic::hashicorp::vagrant::file::config-ssh        # config.ssh.username, .password, .private_key_path, .insert_key, .forward_agent
topic::hashicorp::vagrant::file::config-winrm      # config.winrm.username, .password, .transport, .port (for Windows guests)
topic::hashicorp::vagrant::file::config-vbguest    # vagrant-vbguest plugin: auto-install VirtualBox Guest Additions
topic::hashicorp::vagrant::file::trigger           # config.trigger.before/.after: hooks around up/halt/destroy/reload
topic::hashicorp::vagrant::file::vagrant-version   # Vagrant.require_version: pin minimum Vagrant version for the project
topic::hashicorp::vagrant::file::box-check-update  # config.vm.box_check_update = false: skip on-up version check
topic::hashicorp::vagrant::file::usable-port-range # config.vm.usable_port_range: bounds for auto-correct port forwarding
```

---

## Vagrant — Boxes

```
topic::hashicorp::vagrant::boxes::what-is          # box: a packaged base image (.box file) — provider-specific tarball
topic::hashicorp::vagrant::boxes::naming           # convention: namespace/name (e.g. hashicorp/bionic64, bento/ubuntu-22.04)
topic::hashicorp::vagrant::boxes::bento            # bento boxes (Chef): multi-arch, frequently updated, popular default
topic::hashicorp::vagrant::boxes::hashicorp-bionic # hashicorp/bionic64 — legacy default, x86-only
topic::hashicorp::vagrant::boxes::generic          # generic/* boxes: multi-provider support from one namespace
topic::hashicorp::vagrant::boxes::versioning       # box versions: semver; vagrant box update; config.vm.box_version pin
topic::hashicorp::vagrant::boxes::list             # vagrant box list --box-info: see installed boxes per provider
topic::hashicorp::vagrant::boxes::add              # vagrant box add <name>: download from registry or URL or file path
topic::hashicorp::vagrant::boxes::remove           # vagrant box remove <name> --box-version --provider; cleanup workflow
topic::hashicorp::vagrant::boxes::outdated         # vagrant box outdated [--global]: detect upstream updates
topic::hashicorp::vagrant::boxes::prune            # vagrant box prune: keep only the latest version per box/provider
topic::hashicorp::vagrant::boxes::repackage        # vagrant box repackage <name> <provider> <version>: re-export a box
topic::hashicorp::vagrant::boxes::metadata-json    # metadata.json schema: name, versions, providers, url; for hosting your own
topic::hashicorp::vagrant::boxes::box-url          # config.vm.box_url: direct URL when box not on registry
topic::hashicorp::vagrant::boxes::checksum         # config.vm.box_download_checksum / _type: integrity verification
```

---

## Vagrant — Providers

```
topic::hashicorp::vagrant::providers::concepts        # provider = plugin that drives a hypervisor; --provider flag, default lookup
topic::hashicorp::vagrant::providers::default         # VAGRANT_DEFAULT_PROVIDER env var; config.vm.provider precedence
topic::hashicorp::vagrant::providers::virtualbox      # VirtualBox: free, x86-only, the historical default
topic::hashicorp::vagrant::providers::virtualbox::vmx # v.customize ["modifyvm", :id, ...] — raw VBoxManage flags
topic::hashicorp::vagrant::providers::virtualbox::gui # v.gui = true/false: headless vs visible window
topic::hashicorp::vagrant::providers::vmware-desktop  # vmware_desktop: VMware Fusion (mac) / Workstation (linux/win); paid plugin
topic::hashicorp::vagrant::providers::vmware-fusion   # legacy provider name (Fusion <= 11); replaced by vmware_desktop
topic::hashicorp::vagrant::providers::vmware::vmx     # v.vmx["numvcpus"], v.vmx["memsize"], v.vmx["ethernet0.virtualDev"]
topic::hashicorp::vagrant::providers::parallels       # parallels: macOS, ARM-native, paid; vagrant-parallels plugin
topic::hashicorp::vagrant::providers::libvirt         # libvirt: KVM/QEMU on Linux hosts; vagrant-libvirt plugin
topic::hashicorp::vagrant::providers::hyperv          # hyperv: Windows hosts; differential disks, switch selection
topic::hashicorp::vagrant::providers::docker          # docker provider: run a container as the "VM"; no kernel isolation
topic::hashicorp::vagrant::providers::qemu            # vagrant-qemu: lightweight QEMU, useful on macOS Apple Silicon
topic::hashicorp::vagrant::providers::comparison      # picking a provider: cost, arch, host OS, performance, networking model
topic::hashicorp::vagrant::providers::provider-block  # config.vm.provider "<name>" do |v| ... end — per-provider tuning
topic::hashicorp::vagrant::providers::override        # provider-specific override block: synced-folder type, box per provider
```

---

## Vagrant — Networking

```
topic::hashicorp::vagrant::network::concepts        # three modes: forwarded_port, private_network, public_network
topic::hashicorp::vagrant::network::forwarded-port  # config.vm.network "forwarded_port", guest:, host:, host_ip:, protocol:
topic::hashicorp::vagrant::network::auto-correct    # auto_correct: true — bump host port if already in use
topic::hashicorp::vagrant::network::private         # config.vm.network "private_network", ip: "192.168.56.10" — host-only
topic::hashicorp::vagrant::network::private::dhcp   # private_network with type: "dhcp" — provider-assigned IP
topic::hashicorp::vagrant::network::private::static # private_network with explicit ip — VM-to-VM and host-to-VM only
topic::hashicorp::vagrant::network::public          # config.vm.network "public_network" — bridged onto a physical NIC
topic::hashicorp::vagrant::network::public::bridge  # bridge: "<adapter name>" — pin the host NIC to avoid prompt
topic::hashicorp::vagrant::network::host-only-range # 192.168.56.0/21 (VBox 7+) — addresses outside need vboxnet config
topic::hashicorp::vagrant::network::ip-conflicts    # two VMs with the same private IP → silent failure; pick disjoint /24s
topic::hashicorp::vagrant::network::hostname        # config.vm.hostname = "name" — also sets /etc/hostname, /etc/hosts
topic::hashicorp::vagrant::network::hosts-plugin    # vagrant-hostmanager / vagrant-hosts: sync VM hostnames across guests
topic::hashicorp::vagrant::network::dns             # guest DNS via host resolver vs provider; problems behind corporate proxies
topic::hashicorp::vagrant::network::nat-default     # eth0 is always NAT (provider rule) — used for SSH + outbound traffic
topic::hashicorp::vagrant::network::ssh-port        # forwarded port 22→2222 default; vagrant ssh-config to inspect
```

---

## Vagrant — Synced Folders

```
topic::hashicorp::vagrant::sync::default-vagrant # /vagrant ↔ project dir, mounted by default unless disabled
topic::hashicorp::vagrant::sync::disable-default # config.vm.synced_folder ".", "/vagrant", disabled: true
topic::hashicorp::vagrant::sync::custom          # config.vm.synced_folder "src/", "/srv/app", type:, owner:, group:, mount_options:
topic::hashicorp::vagrant::sync::vboxsf          # VirtualBox shared folders: requires Guest Additions; slow on large trees
topic::hashicorp::vagrant::sync::vmware-shared   # VMware shared folders (HGFS): requires open-vm-tools / VMware Tools
topic::hashicorp::vagrant::sync::nfs             # type: "nfs" — fast on macOS/Linux hosts; needs sudo to edit /etc/exports
topic::hashicorp::vagrant::sync::nfs-mac         # NFS on macOS: only over a private host-only network; performance gain
topic::hashicorp::vagrant::sync::nfsv4-options   # nfs_udp: false, nfs_version: 4, mount_options: ["actimeo=2"]
topic::hashicorp::vagrant::sync::smb             # type: "smb" — default on Windows hosts; needs credentials
topic::hashicorp::vagrant::sync::rsync           # type: "rsync" — one-way push; pair with vagrant rsync-auto for live sync
topic::hashicorp::vagrant::sync::rsync-auto      # vagrant rsync-auto: file-watcher → rsync on change
topic::hashicorp::vagrant::sync::rsync-exclude   # rsync__exclude / args: skip node_modules, build artifacts
topic::hashicorp::vagrant::sync::sshfs           # type: "sshfs" via vagrant-sshfs plugin; reverse mount from guest
topic::hashicorp::vagrant::sync::owner-group     # owner:, group: numeric or username; permissions for non-root processes
topic::hashicorp::vagrant::sync::performance     # mount_options tuning; NFS vs vboxsf benchmarks on big codebases
topic::hashicorp::vagrant::sync::pitfalls        # file watchers (Node/Webpack) on vboxsf miss events — use rsync or NFS
```

---

## Vagrant — Provisioning

```
topic::hashicorp::vagrant::provision::concepts          # provisioner: runs once on first up, again with `vagrant provision`
topic::hashicorp::vagrant::provision::run-modes         # run: "once" (default) | "always" | "never" — control re-execution
topic::hashicorp::vagrant::provision::shell-inline      # config.vm.provision "shell", inline: "apt-get update && ..."
topic::hashicorp::vagrant::provision::shell-path        # config.vm.provision "shell", path: "scripts/bootstrap.sh"
topic::hashicorp::vagrant::provision::shell-args        # args: ["arg1", "arg2"] — passed as $1, $2 to the script
topic::hashicorp::vagrant::provision::shell-env         # env: { "FOO" => "bar" } — exported env vars for the script
topic::hashicorp::vagrant::provision::shell-privileged  # privileged: true/false — sudo vs vagrant user execution
topic::hashicorp::vagrant::provision::shell-keep-color  # keep_color: true — preserve ANSI output in vagrant up logs
topic::hashicorp::vagrant::provision::shell-reboot      # reboot: true — provisioner-initiated reboot, continues afterward
topic::hashicorp::vagrant::provision::file              # config.vm.provision "file", source:, destination: — small file copy
topic::hashicorp::vagrant::provision::ansible           # config.vm.provision "ansible" — runs from host against guest over SSH
topic::hashicorp::vagrant::provision::ansible-local     # "ansible_local" — installs Ansible on guest, runs there (no host install)
topic::hashicorp::vagrant::provision::ansible-inventory # auto-generated inventory; groups via ansible.groups
topic::hashicorp::vagrant::provision::chef-solo         # chef_solo / chef_zero — cookbooks, run_list, node attributes
topic::hashicorp::vagrant::provision::chef-client       # chef_client — joins a real Chef server, validation_key_path
topic::hashicorp::vagrant::provision::puppet            # puppet (apply) / puppet_server — manifests, modules_path
topic::hashicorp::vagrant::provision::salt              # salt provisioner — masterless or master, minion config
topic::hashicorp::vagrant::provision::docker            # docker provisioner — installs Docker on guest; pull, run images
topic::hashicorp::vagrant::provision::compose           # docker_compose plugin / shell wrapper: bring up stack inside guest
topic::hashicorp::vagrant::provision::ordering          # provisioners run top-down in Vagrantfile order; multi-machine ordering
topic::hashicorp::vagrant::provision::provision-with    # vagrant up --provision-with shell — run specific provisioner only
topic::hashicorp::vagrant::provision::no-provision      # vagrant up --no-provision — skip provisioning entirely
topic::hashicorp::vagrant::provision::reprovision       # vagrant provision; vagrant reload --provision — re-run after edit
topic::hashicorp::vagrant::provision::idempotency       # write scripts that are safe to re-run — guard installs, use --update
```

---

## Vagrant — Multi-Machine Environments

```
topic::hashicorp::vagrant::multi::define           # config.vm.define "name" do |vm| ... end — per-VM config block
topic::hashicorp::vagrant::multi::iteration        # looping NODES.each in Ruby to define N VMs from a data structure
topic::hashicorp::vagrant::multi::primary          # primary: true on define — vagrant ssh with no args targets the primary
topic::hashicorp::vagrant::multi::autostart        # autostart: false — exclude from `vagrant up` without a name argument
topic::hashicorp::vagrant::multi::parallel         # --parallel default; --no-parallel for serialised provisioning
topic::hashicorp::vagrant::multi::dependency-order # provisioner shared via /vagrant; control plane writes join → workers consume
topic::hashicorp::vagrant::multi::shared-state     # /vagrant as cheap shared volume between VMs; gotchas with private NFS
topic::hashicorp::vagrant::multi::cli-targeting    # vagrant <cmd> <name> | <regex> | --all — operate on a subset
topic::hashicorp::vagrant::multi::status-all       # vagrant status: per-VM state; global-status for cross-project listing
topic::hashicorp::vagrant::multi::cluster-pattern  # kubeadm/Cassandra/etcd clusters: define roles via metadata in NODES array
```

---

## Vagrant — CLI Commands

```
topic::hashicorp::vagrant::cli::init             # vagrant init [box-name] — scaffold a Vagrantfile in the cwd
topic::hashicorp::vagrant::cli::up               # vagrant up [name] [--provider=] [--provision] — start/create + provision
topic::hashicorp::vagrant::cli::halt             # vagrant halt [name] [--force] — graceful shutdown vs hard power off
topic::hashicorp::vagrant::cli::reload           # vagrant reload [--provision] — halt + up; needed after Vagrantfile edits
topic::hashicorp::vagrant::cli::suspend          # vagrant suspend — pause VM (save state); faster resume than halt+up
topic::hashicorp::vagrant::cli::resume           # vagrant resume — restore from suspended state
topic::hashicorp::vagrant::cli::destroy          # vagrant destroy [-f] — remove VM and provider state; keep box cache
topic::hashicorp::vagrant::cli::status           # vagrant status — state of VMs in this project
topic::hashicorp::vagrant::cli::global-status    # vagrant global-status [--prune] — every known VM on the host
topic::hashicorp::vagrant::cli::ssh              # vagrant ssh [name] [-c "cmd"] — interactive or one-shot remote command
topic::hashicorp::vagrant::cli::ssh-config       # vagrant ssh-config — print OpenSSH-format block; pipe to ~/.ssh/config
topic::hashicorp::vagrant::cli::provision        # vagrant provision [--provision-with shell] — re-run on running VM
topic::hashicorp::vagrant::cli::reload-provision # vagrant reload --provision — reboot + provisioner re-run
topic::hashicorp::vagrant::cli::snapshot         # vagrant snapshot save/list/restore/delete — provider-backed snapshots
topic::hashicorp::vagrant::cli::package          # vagrant package --output mybox.box — turn current VM into a box
topic::hashicorp::vagrant::cli::box              # vagrant box add/list/update/remove/outdated/prune — box management
topic::hashicorp::vagrant::cli::plugin           # vagrant plugin install/list/update/uninstall
topic::hashicorp::vagrant::cli::validate         # vagrant validate — syntax-check Vagrantfile without booting
topic::hashicorp::vagrant::cli::version          # vagrant -v / vagrant version — installed and latest version
topic::hashicorp::vagrant::cli::login            # vagrant cloud auth login — token for Vagrant Cloud
topic::hashicorp::vagrant::cli::port             # vagrant port — list forwarded ports for the running VM
topic::hashicorp::vagrant::cli::powershell       # vagrant powershell — interactive PowerShell into a Windows guest
topic::hashicorp::vagrant::cli::rdp              # vagrant rdp — launch RDP client to Windows guest
```

---

## Vagrant — SSH and Access

```
topic::hashicorp::vagrant::ssh::insecure-key      # ~/.vagrant.d/insecure_private_key — default key, replaced on first up
topic::hashicorp::vagrant::ssh::insert-key        # config.ssh.insert_key = false — keep using insecure key (lab use only)
topic::hashicorp::vagrant::ssh::forward-agent     # config.ssh.forward_agent = true — push host SSH agent into guest
topic::hashicorp::vagrant::ssh::forward-x11       # config.ssh.forward_x11 = true — GUI app forwarding
topic::hashicorp::vagrant::ssh::username          # default "vagrant" user; sudoers NOPASSWD entry; UID 1000
topic::hashicorp::vagrant::ssh::extra-keys        # config.ssh.private_key_path = ["a", "b"] — multi-key fallback
topic::hashicorp::vagrant::ssh::config-export     # vagrant ssh-config >> ~/.ssh/config — use plain `ssh <name>` and scp
topic::hashicorp::vagrant::ssh::config-host-alias # ssh_config Host alias pattern for multi-VM clusters
topic::hashicorp::vagrant::ssh::known-hosts       # destroying + recreating VMs collides host keys; rm from known_hosts
```

---

## Vagrant — Plugins

```
topic::hashicorp::vagrant::plugins::install        # vagrant plugin install <name> [--plugin-version]
topic::hashicorp::vagrant::plugins::vbguest        # vagrant-vbguest: auto-update Guest Additions to match VirtualBox version
topic::hashicorp::vagrant::plugins::vmware-desktop # vagrant-vmware-desktop: required for VMware Fusion / Workstation provider
topic::hashicorp::vagrant::plugins::parallels      # vagrant-parallels: Parallels Desktop provider
topic::hashicorp::vagrant::plugins::libvirt        # vagrant-libvirt: KVM/QEMU provider on Linux hosts
topic::hashicorp::vagrant::plugins::hostmanager    # vagrant-hostmanager: edits host + guest /etc/hosts for cluster DNS
topic::hashicorp::vagrant::plugins::hosts          # vagrant-hosts: simpler hosts-file updater alternative
topic::hashicorp::vagrant::plugins::sshfs          # vagrant-sshfs: SSHFS-based synced folder
topic::hashicorp::vagrant::plugins::disksize       # vagrant-disksize: resize the primary disk beyond box default
topic::hashicorp::vagrant::plugins::reload         # vagrant-reload: trigger reload as a provisioner step
topic::hashicorp::vagrant::plugins::cachier        # vagrant-cachier: cache apt/yum/gem packages across boxes (legacy)
topic::hashicorp::vagrant::plugins::env            # vagrant-env: load .env files into Vagrantfile scope
topic::hashicorp::vagrant::plugins::list           # vagrant plugin list — installed plugins and versions
topic::hashicorp::vagrant::plugins::repair         # vagrant plugin repair / vagrant plugin expunge — rescue broken plugins
```

---

## Vagrant — Apple Silicon / ARM

```
topic::hashicorp::vagrant::arm::context          # M1/M2/M3/M4 macs are arm64 — VirtualBox is unsupported pre-7.0; alternatives needed
topic::hashicorp::vagrant::arm::vmware-fusion    # VMware Fusion + vagrant-vmware-desktop: most stable ARM path
topic::hashicorp::vagrant::arm::parallels        # Parallels Desktop + vagrant-parallels: paid; mature ARM support
topic::hashicorp::vagrant::arm::qemu             # vagrant-qemu: free, slower; useful for CI / lightweight labs
topic::hashicorp::vagrant::arm::utm              # UTM (QEMU front-end): no first-class Vagrant provider; manual orchestration
topic::hashicorp::vagrant::arm::box-availability # boxes must ship arm64 — bento/* multi-arch; many older boxes amd64-only
topic::hashicorp::vagrant::arm::multi-arch-box   # bento/ubuntu-22.04 serves arm64 image on Apple Silicon automatically
topic::hashicorp::vagrant::arm::rosetta          # avoid running x86 boxes under Rosetta — performance + virtualisation conflict
topic::hashicorp::vagrant::arm::ip-range-vbox    # VirtualBox 7 host-only restricted to 192.168.56.0/21; affects custom IPs
topic::hashicorp::vagrant::arm::performance      # native virtualisation via Hypervisor.framework is fast; vboxsf gone → use NFS
```

---

## Vagrant — Packaging and Distribution

```
topic::hashicorp::vagrant::package::concepts       # build a box: provision base VM → vagrant package → distribute .box
topic::hashicorp::vagrant::package::packer         # Packer (HashiCorp) is the supported way to author boxes from scratch
topic::hashicorp::vagrant::package::sysprep        # cleanup before packaging: zero free space, remove logs, clear bash history
topic::hashicorp::vagrant::package::metadata       # boxname-metadata.json: versions, providers, checksums for an HTTPS-hosted box
topic::hashicorp::vagrant::package::s3-hosting     # static metadata.json on S3 + signed URLs: roll your own private registry
topic::hashicorp::vagrant::package::checksum-types # checksum: + checksum_type: sha256 — protect against corrupted downloads
topic::hashicorp::vagrant::package::reseal         # rebuilding key/host-id state when re-packaging an already-Vagrant box
```

---

## Vagrant — Cloud and Box Registry

```
topic::hashicorp::vagrant::cloud::what-is      # app.vagrantup.com: hosted box registry, public + private
topic::hashicorp::vagrant::cloud::organisation # orgs, members, access tokens; private box visibility
topic::hashicorp::vagrant::cloud::publish      # vagrant cloud publish <user/box> <version> <provider> <file>
topic::hashicorp::vagrant::cloud::auth         # vagrant cloud auth login → ~/.vagrant.d/data/vagrant_login_token
topic::hashicorp::vagrant::cloud::download     # private box pull resolves token automatically; box_url override possible
topic::hashicorp::vagrant::cloud::deprecation  # Vagrant Cloud → HCP Vagrant Box Registry transition (2024) — auth/URL changes
```

---

## Vagrant — Troubleshooting

```
topic::hashicorp::vagrant::trouble::log-level          # VAGRANT_LOG=debug|info|warn — full provider/SSH trace
topic::hashicorp::vagrant::trouble::ssh-timeout        # waited for SSH but nothing came: bad box, wrong key, network down
topic::hashicorp::vagrant::trouble::vboxguest-mismatch # Guest Additions vs VirtualBox version skew — vagrant-vbguest fix
topic::hashicorp::vagrant::trouble::stuck-up           # 'default: SSH auth method: private key' loop — keys rotated, force rebuild
topic::hashicorp::vagrant::trouble::orphaned-state     # .vagrant/ dir out of sync with actual VM — vagrant global-status --prune
topic::hashicorp::vagrant::trouble::provider-conflicts # one VM, two providers in .vagrant/ — explicit --provider on every command
topic::hashicorp::vagrant::trouble::ports-in-use       # forwarded port collision — auto_correct or change host port
topic::hashicorp::vagrant::trouble::nfs-stale          # NFS stale handle after host sleep — vagrant reload, or restart nfsd
topic::hashicorp::vagrant::trouble::time-drift         # guest clock drifts during host sleep — chrony / vbox time-sync setting
topic::hashicorp::vagrant::trouble::box-not-found      # provider-specific image missing in box — check `vagrant box list`
topic::hashicorp::vagrant::trouble::disk-full          # box disk full → resize via vagrant-disksize plugin + growpart inside guest
topic::hashicorp::vagrant::trouble::dns-flakiness      # guest cannot resolve apt/yum mirrors — host DNS proxy, MTU mismatch
topic::hashicorp::vagrant::trouble::macos-firewall     # macOS firewall prompts on every Ruby run — sign vagrant binary or accept once
```

---

## Vagrant — Patterns and Best Practices

```
topic::hashicorp::vagrant::patterns::data-driven           # define NODES = [{...}, {...}]; iterate to define VMs — keep config DRY
topic::hashicorp::vagrant::patterns::role-routing          # node[:role] dispatches provisioner choice (control vs worker vs db)
topic::hashicorp::vagrant::patterns::shared-folder-handoff # writers (control plane) → /vagrant → readers (workers) for tokens
topic::hashicorp::vagrant::patterns::idempotent-shell      # guard installs with `command -v` or `dpkg -l`; safe re-provision
topic::hashicorp::vagrant::patterns::env-overrides         # ENV.fetch in Vagrantfile lets devs override CPU/RAM without editing file
topic::hashicorp::vagrant::patterns::workspace-iso         # one project dir per lab — never share .vagrant/ between unrelated VMs
topic::hashicorp::vagrant::patterns::ci-usage              # CI runners: short-lived VMs, --no-parallel, --no-tty, vagrant destroy -f
topic::hashicorp::vagrant::patterns::snapshot-loops        # snapshot save → experiment → snapshot restore — fast inner loop
topic::hashicorp::vagrant::patterns::secret-handling       # avoid hardcoded secrets in Vagrantfile; use ENV or Vault Agent provisioner
topic::hashicorp::vagrant::patterns::version-pin           # pin box_version + Vagrant.require_version — reproducible builds
topic::hashicorp::vagrant::patterns::kubeadm-lab           # 1 control + N workers; private network; shared /vagrant for join token
topic::hashicorp::vagrant::patterns::air-gapped            # offline provisioning: pre-baked box with images preloaded
```

---

## Boundary

```
topic::hashicorp::boundary::concepts::what-is    # Boundary: identity-based access to hosts and services, no VPN needed
topic::hashicorp::boundary::concepts::architecture # controllers, workers, upstream/downstream topology
topic::hashicorp::boundary::concepts::orgs-projects # org → project → target hierarchy; IAM boundary
topic::hashicorp::boundary::concepts::targets    # targets: address, default_port, worker_filter, credential libraries
topic::hashicorp::boundary::concepts::sessions   # session: user authenticates → worker proxies → target; session recording
topic::hashicorp::boundary::auth                 # auth methods: password, LDAP, OIDC, LDAP group mapping
topic::hashicorp::boundary::credentials          # credential stores: Vault (dynamic), static; brokered vs injected creds
topic::hashicorp::boundary::concepts::workers    # workers: egress vs ingress, PKI workers (HCP Boundary), tag filters
topic::hashicorp::boundary::desktop-client       # Boundary Desktop: GUI for session management, target discovery
```

---

## HashiCorp Cloud Platform (HCP)

```
topic::hashicorp::hcp::what-is                   # HCP: managed HashiCorp products on AWS (Vault, Consul, Boundary, Waypoint)
topic::hashicorp::hcp::vault                     # HCP Vault: cluster tiers (dev/starter/plus), private peering, admin tokens
topic::hashicorp::hcp::consul                    # HCP Consul: managed servers, self-managed clients, peering gateway
topic::hashicorp::hcp::boundary                  # HCP Boundary: managed controllers, self-hosted workers, PKI worker auth
topic::hashicorp::hcp::terraform                 # HCP Terraform (Terraform Cloud): managed runs, private registry, policies
topic::hashicorp::hcp::network                   # HVN (HashiCorp Virtual Network): private peering to AWS/Azure VPCs
topic::hashicorp::hcp::iam                       # HCP IAM: service principals, groups, role assignments, SSO
```

---

## Cross-Product Patterns

```
topic::hashicorp::patterns::vault-terraform      # Terraform Vault provider: managing secrets engines, policies, auth methods as code
topic::hashicorp::patterns::vault-nomad          # Vault + Nomad: template stanza injecting dynamic secrets into task env
topic::hashicorp::patterns::vault-kubernetes     # Vault + K8s: Agent Injector vs CSI provider vs ESO — tradeoffs
topic::hashicorp::patterns::consul-nomad         # Consul + Nomad: service registration, health checks, Connect mesh
topic::hashicorp::patterns::consul-terraform     # Consul provider: registering services, managing KV, intentions as code
topic::hashicorp::patterns::packer-terraform     # Packer builds AMI/image → Terraform references artifact ID as data source
topic::hashicorp::patterns::boundary-vault       # Boundary + Vault: brokering dynamic SSH/DB credentials at session start
topic::hashicorp::patterns::zero-trust           # full stack zero-trust: Boundary (access) + Vault (credentials) + mTLS (Consul)
```

---

## Bloom's Guidance

### Bloom's — the most common gap for HashiCorp

HashiCorp decks tend to cluster at `bloom::remember` (what does a Vault auth method do, what does `vagrant up` do)
and `bloom::understand` (why use dynamic secrets, why is `/vagrant` mounted by default). The dangerous gaps are at
`bloom::apply` (write the actual policy HCL, the jobspec, the Terraform module, a Vagrantfile for a 3-node kubeadm lab
with private networking on Apple Silicon) and `bloom::analyze` (why is Vault returning a 403, why is a Nomad
allocation failing to place, why is a VM stuck at "Waiting for SSH"). Treat each tool's CLI and config syntax as the
`bloom::apply` layer — knowing a concept but not being able to write the config under a real constraint set (host OS,
provider arch support, network mode) is the most common interview failure.

| Level               | Example card type                                                                                                                        |
|---------------------|------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What are the five Vault token capabilities?                                                                                              |
| `bloom::understand` | Why do dynamic database credentials reduce credential exposure compared to long-lived passwords?                                         |
| `bloom::apply`      | Write a Vault HCL policy that allows `read` on `secret/data/app/*` and `list` on `secret/metadata/app/`                                  |
| `bloom::analyze`    | A Vagrant worker VM hangs at "Waiting for SSH" — list the diagnostic steps across network, key insertion, and box image                  |
| `bloom::evaluate`   | On an M3 MacBook, choose between VMware Fusion, Parallels, and QEMU as the Vagrant provider for a Kubernetes lab — justify the tradeoffs |
