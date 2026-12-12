# kubeadm Tag Taxonomy

Tag taxonomy for kubeadm, the Kubernetes cluster bootstrapping tool, following
the `topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::kubeadm` — all kubeadm knowledge lives under this single root.
Search with `tag:topic::kubeadm*` to find every card in the ecosystem.

**Scope:** Covers kubeadm as the tool that bootstraps and maintains conformant
Kubernetes clusters: prerequisites and node prep, `kubeadm init` control-plane
bootstrap, the kubeadm config API, worker and control-plane joins, the
token/discovery model, PKI and certificate management, the phase model,
version upgrades, reset/teardown, admin kubeconfig, the add-ons kubeadm does and
does not install (CNI, kube-proxy, CoreDNS), stacked vs external etcd, and
troubleshooting bootstrap failures. The target audience is an operator standing
up and maintaining clusters by hand, not a control-plane-internals
or cloud-managed-cluster specialist. Does **not** cover day-2 workload
operations via kubectl (see `kubernetes.md` `topic::k8s::*`), nor local dev
clusters (see `kind.md`, `minikube.md`).

**Version:** kubeadm v1.37 with the `kubeadm.k8s.io/v1beta4` config API; version numbers in the comments are examples
(checked 2026-12-12 against the Kubernetes documentation).

**Depth rule:** don't go deeper than three levels unless a subtree has 10+
cards. init, certificates, upgrade, and config each justify a third level.

**Related files:**

- `kubernetes.md` — `topic::k8s::*` cluster objects and kubectl day-2 operations on the cluster kubeadm builds; it
  defers install and upgrade depth (`admin::install`, `admin::upgrade`) here
- `etcd.md` — `topic::etcd::*` owns etcd and `etcdctl` depth (quorum, snapshot backup and restore, quorum-loss
  recovery); this file covers only the stacked vs external topology and the etcd static Pod manifest
- `linux.md` — `topic::linux::systemd::*` kubelet as a systemd service; `topic::linux::svc::*` node prep;
  `topic::linux::systemctl::*` managing the kubelet unit kubeadm drives

---

## Table of Contents

- [Mental Model](#mental-model)
- [Prerequisites and Node Preparation](#prerequisites-and-node-preparation)
- [Cluster Initialization (init)](#cluster-initialization-init)
- [Configuration API](#configuration-api)
- [Joining Nodes](#joining-nodes)
- [Tokens and Discovery](#tokens-and-discovery)
- [Certificates and PKI](#certificates-and-pki)
- [Phases](#phases)
- [Upgrades](#upgrades)
- [Reset and Teardown](#reset-and-teardown)
- [Admin Access and kubeconfig](#admin-access-and-kubeconfig)
- [Add-ons and Networking](#add-ons-and-networking)
- [etcd Topology](#etcd-topology)
- [Inspection and Maintenance](#inspection-and-maintenance)
- [Troubleshooting](#troubleshooting)
- [Practical Patterns](#practical-patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Mental Model

```
topic::kubeadm::model::what                   # kubeadm: tool that bootstraps a minimum-viable, conformant Kubernetes cluster
topic::kubeadm::model::scope                  # scope: kubeadm builds the control plane and joins nodes; it is not a provisioner or a CNI
topic::kubeadm::model::not-included           # NOT included: infra (VMs/networking), CNI plugin, kubectl install, storage, monitoring
topic::kubeadm::model::three-binaries         # kubeadm (bootstrap), kubelet (node agent, runs everywhere), kubectl (client) — installed separately
topic::kubeadm::model::kubelet-relationship   # kubeadm configures and drives the kubelet but does not manage it long-term; kubelet is a systemd service
topic::kubeadm::model::static-pods            # control-plane components run as static Pods from /etc/kubernetes/manifests, managed by the kubelet
topic::kubeadm::model::declarative-config     # kubeadm is driven by a versioned config API (ClusterConfiguration etc.), not just flags
topic::kubeadm::model::idempotent-phases      # work is split into phases; each phase is runnable on its own for customization and recovery
topic::kubeadm::model::vs-managed             # vs managed (EKS/GKE/AKS): kubeadm = you own the control plane; managed = provider owns it
topic::kubeadm::model::version-skew           # version skew: kubelet up to three minors older than the API server, never newer; controller-manager and scheduler at most one older
```

---

## Prerequisites and Node Preparation

```
topic::kubeadm::prereq::swap-off              # the kubelet fails to start with swap on by default: swapoff -a and /etc/fstab, or failSwapOn: false with swapBehavior
topic::kubeadm::prereq::container-runtime     # a CRI runtime is required: containerd, CRI-O, or cri-dockerd — Docker Engine alone is not CRI
topic::kubeadm::prereq::cri-socket            # --cri-socket=unix:///run/containerd/containerd.sock — needed when multiple runtimes are present
topic::kubeadm::prereq::cgroup-driver         # kubelet and runtime must agree on cgroup driver (systemd recommended on systemd hosts)
topic::kubeadm::prereq::kernel-modules        # load overlay and br_netfilter modules (modprobe + /etc/modules-load.d) for the container network
topic::kubeadm::prereq::sysctl                # net.bridge.bridge-nf-call-iptables=1 and net.ipv4.ip_forward=1 via sysctl for pod networking
topic::kubeadm::prereq::ports                 # open ports: 6443 (API), 2379-2380 (etcd), 10250 (kubelet), 10259/10257 (sched/cm); 30000-32767 NodePort
topic::kubeadm::prereq::packages              # install kubelet, kubeadm, kubectl from the pkgs.k8s.io repo; hold them (apt-mark hold) to control upgrades
topic::kubeadm::prereq::unique-identity       # each node needs a unique hostname, MAC address, and product_uuid (/sys/class/dmi/id/product_uuid)
topic::kubeadm::prereq::time-sync             # clocks must be in sync (chrony/ntp); cert validity and etcd depend on accurate time
topic::kubeadm::prereq::kubelet-enabled       # systemctl enable --now kubelet — it crash-loops until kubeadm writes its config (this is expected)
topic::kubeadm::prereq::load-balancer         # HA needs one stable API address first: TCP load balancer or virtual IP on 6443 (HAProxy with keepalived, kube-vip), health checks
```

---

## Cluster Initialization (init)

```
topic::kubeadm::init::basic                   # kubeadm init — bootstrap the first control-plane node; prints the join command on success
topic::kubeadm::init::pod-network-cidr        # --pod-network-cidr=10.244.0.0/16 — must match the CNI plugin (e.g. Flannel expects this range)
topic::kubeadm::init::service-cidr            # --service-cidr=10.96.0.0/12 — ClusterIP range for Services (default shown)
topic::kubeadm::init::apiserver-advertise     # --apiserver-advertise-address=IP — which node IP the API server advertises (multi-NIC hosts)
topic::kubeadm::init::control-plane-endpoint  # --control-plane-endpoint=lb.example.com:6443 — REQUIRED for HA; a stable DNS/LB for the API
topic::kubeadm::init::endpoint-for-ha         # set --control-plane-endpoint at init even for a single CP if you might add control planes later
topic::kubeadm::init::image-repository        # --image-repository=my.registry/k8s — pull control-plane images from a mirror/air-gapped registry
topic::kubeadm::init::kubernetes-version      # --kubernetes-version=v1.30.0 — pin the control-plane version instead of latest stable
topic::kubeadm::init::upload-certs            # --upload-certs — store CP certs as a Secret so additional control planes can pull them on join
topic::kubeadm::init::output                  # on success: admin.conf path, mkdir ~/.kube hint, and the kubeadm join command with token + CA hash
topic::kubeadm::init::dry-run                 # kubeadm init --dry-run — render what would happen without changing the node
topic::kubeadm::init::ignore-preflight        # --ignore-preflight-errors=Swap,NumCPU — bypass specific preflight checks (use sparingly)
```

---

## Configuration API

```
topic::kubeadm::config::file                  # kubeadm init --config kubeadm.yaml — declarative bootstrap instead of long flag lists
topic::kubeadm::config::init-configuration    # InitConfiguration — node-specific init data: bootstrap token, nodeRegistration, localAPIEndpoint
topic::kubeadm::config::cluster-configuration # ClusterConfiguration — cluster-wide: networking, etcd, certSANs, apiServer/controllerManager extraArgs
topic::kubeadm::config::kubelet-configuration # KubeletConfiguration — embeds kubelet settings (cgroupDriver, etc.) applied to all nodes
topic::kubeadm::config::kube-proxy-config     # KubeProxyConfiguration — mode (iptables/nftables; ipvs deprecated since v1.35) and proxy tuning shipped with the cluster
topic::kubeadm::config::join-configuration    # JoinConfiguration — declarative form of kubeadm join (discovery, controlPlane block)
topic::kubeadm::config::extra-args            # apiServer.extraArgs / controllerManager.extraArgs — inject flags into control-plane static Pods (a name/value list in v1beta4)
topic::kubeadm::config::cert-sans             # apiServer.certSANs — extra DNS/IP SANs in the API server cert (LB hostname, floating IP)
topic::kubeadm::config::print-default         # kubeadm config print init-defaults / join-defaults — scaffold a config file to edit
topic::kubeadm::config::migrate               # kubeadm config migrate --old-config old.yaml --new-config new.yaml — upgrade a config to a newer API version
topic::kubeadm::config::api-version           # kubeadm.k8s.io/v1beta4: UpgradeConfiguration, ResetConfiguration, extraEnvs, timeouts, certificateValidityPeriod, encryptionAlgorithm
topic::kubeadm::config::patches               # --patches DIR / patches.directory — per-node patches for static Pods, kubeletconfiguration, corednsdeployment (target+patchtype.yaml)
topic::kubeadm::config::images-list           # kubeadm config images list / pull — list or pre-pull required control-plane images (air-gap prep)
```

---

## Joining Nodes

```
topic::kubeadm::join::worker                  # kubeadm join <endpoint> --token <t> --discovery-token-ca-cert-hash sha256:<h> — add a worker
topic::kubeadm::join::command-source          # the exact join command (token + CA hash) is printed by kubeadm init and by token create --print-join-command
topic::kubeadm::join::control-plane           # kubeadm join ... --control-plane --certificate-key <k> — add an additional control-plane node (HA)
topic::kubeadm::join::certificate-key         # --certificate-key matches --upload-certs; lets a joining CP decrypt and pull the shared certs
topic::kubeadm::join::apiserver-bind          # --apiserver-advertise-address on a joining control plane sets which IP its API server advertises
topic::kubeadm::join::cri-socket-join         # --cri-socket on join — same multi-runtime disambiguation as on init
topic::kubeadm::join::what-happens            # join performs TLS bootstrap: kubelet gets a CSR signed, downloads cluster info, registers the Node
topic::kubeadm::join::reusing-after-expiry    # tokens expire (24h default); regenerate with kubeadm token create before joining late
```

---

## Tokens and Discovery

```
topic::kubeadm::token::what                   # bootstrap token: short-lived credential (format abcdef.0123456789abcdef) authorizing a node to join
topic::kubeadm::token::ttl                     # default token TTL is 24h; --ttl=0 makes it non-expiring (avoid in production)
topic::kubeadm::token::list                   # kubeadm token list — show tokens, TTL, and usages
topic::kubeadm::token::create                 # kubeadm token create — mint a new token; --print-join-command emits the full ready-to-run join line
topic::kubeadm::token::delete                 # kubeadm token delete <id> — revoke a token before its TTL expires
topic::kubeadm::token::ca-cert-hash           # --discovery-token-ca-cert-hash sha256:<hex> — pins the cluster CA so the joiner trusts the right API
topic::kubeadm::token::compute-hash           # derive the CA hash from ca.crt with openssl (pubkey → DER → sha256) when the printed one is lost
topic::kubeadm::token::discovery-file         # --discovery-file=cluster-info.yaml — alternative discovery via a kubeconfig instead of token+hash
topic::kubeadm::token::unsafe-skip-verify     # --discovery-token-unsafe-skip-ca-verification — skips CA pinning; insecure, for testing only
```

---

## Certificates and PKI

```
topic::kubeadm::certs::location               # PKI lives in /etc/kubernetes/pki: ca.crt/key, apiserver*, front-proxy*, etcd/, sa.key/pub
topic::kubeadm::certs::ca                      # kubeadm generates a self-signed cluster CA at init; all component certs chain to it
topic::kubeadm::certs::validity               # leaf certs are valid 1 year; the CA is valid 10 years (defaults; certificateValidityPeriod) — renewal is a recurring operational task
topic::kubeadm::certs::check-expiration       # kubeadm certs check-expiration — table of every cert, expiry date, and residual time
topic::kubeadm::certs::renew-all              # kubeadm certs renew all — renew all managed certs; restart control-plane static Pods afterward
topic::kubeadm::certs::renew-on-upgrade       # kubeadm upgrade renews all certificates automatically by default — upgrades double as cert renewal
topic::kubeadm::certs::restart-after-renew    # after manual renew, move/restart static Pod manifests so the API server reloads the new certs
topic::kubeadm::certs::external-ca            # external CA mode: place only ca.crt (no key) and pre-signed certs; kubeadm skips generating them
topic::kubeadm::certs::upload-certs-cmd       # kubeadm init phase upload-certs --upload-certs — (re)upload CP certs and print a fresh certificate-key
topic::kubeadm::certs::certificate-key-ttl    # the uploaded-cert Secret and its certificate-key expire after 2 hours — generate just before a CP join
topic::kubeadm::certs::sa-keys                # sa.key/sa.pub sign ServiceAccount tokens; losing them invalidates all issued SA tokens
topic::kubeadm::certs::kubeconfig-certs       # admin.conf/controller-manager.conf/scheduler.conf embed client certs that also expire and renew
topic::kubeadm::certs::kubelet-certs          # kubelet certificates renew outside kubeadm: kubelet-client-current.pem rotates itself; serving certs need serverTLSBootstrap and CSR approval
```

---

## Phases

```
topic::kubeadm::phase::concept                # kubeadm splits init/join/reset into discrete phases; run the whole flow or one phase at a time
topic::kubeadm::phase::init-phases-list       # kubeadm init phase --help — preflight, certs, kubeconfig, control-plane, etcd, upload-config, mark-control-plane, bootstrap-token, addon
topic::kubeadm::phase::run-single             # kubeadm init phase <name> — execute just one phase for customization or recovery
topic::kubeadm::phase::skip-phases            # kubeadm init --skip-phases=addon/kube-proxy — omit phases (e.g. to install your own kube-proxy)
topic::kubeadm::phase::certs-phase            # kubeadm init phase certs all — (re)generate the PKI without redoing the rest of init
topic::kubeadm::phase::kubeconfig-phase       # kubeadm init phase kubeconfig all — regenerate admin/scheduler/controller-manager kubeconfigs
topic::kubeadm::phase::control-plane-phase    # kubeadm init phase control-plane all — rewrite the static Pod manifests for apiserver/cm/scheduler
topic::kubeadm::phase::addon-phase            # kubeadm init phase addon coredns / kube-proxy — install just the cluster add-ons
topic::kubeadm::phase::join-phases            # kubeadm join phase — preflight, control-plane-prepare, kubelet-start, control-plane-join
```

---

## Upgrades

```
topic::kubeadm::upgrade::plan                 # kubeadm upgrade plan — show current versions and available target versions with component preview
topic::kubeadm::upgrade::order                # upgrade order: control plane first (one CP at a time), then workers; never skip a minor version
topic::kubeadm::upgrade::package-first        # bump the kubeadm package itself (apt-mark unhold + install) BEFORE running kubeadm upgrade apply
topic::kubeadm::upgrade::package-repo         # pkgs.k8s.io has one repository per minor version: change v1.36 to v1.37 in the apt/dnf source before a minor upgrade
topic::kubeadm::upgrade::apply                # kubeadm upgrade apply v1.30.1 — upgrade the first control plane's components and etcd
topic::kubeadm::upgrade::node                 # kubeadm upgrade node — on additional control planes and on workers, after the first CP is done
topic::kubeadm::upgrade::kubelet-kubectl      # after kubeadm upgrade, separately upgrade the kubelet+kubectl packages and restart kubelet
topic::kubeadm::upgrade::drain-uncordon       # drain the node (kubectl drain) before upgrading the kubelet, then kubectl uncordon afterward
topic::kubeadm::upgrade::skew-rule            # one minor at a time: 1.36→1.37 ok, 1.35→1.37 not; a kubelet may trail the API server by up to three minors, never lead it
topic::kubeadm::upgrade::diff                 # kubeadm upgrade diff — preview the changes an upgrade would make to the static Pod manifests
topic::kubeadm::upgrade::etcd-backup-first    # back up etcd (etcdctl snapshot save) before any upgrade — the documented safety step
```

---

## Reset and Teardown

```
topic::kubeadm::reset::reset                  # kubeadm reset — undo what init/join did on this node; best-effort revert to a clean state
topic::kubeadm::reset::what-it-removes        # removes /etc/kubernetes, the local etcd member, static Pod manifests, and kubelet config it wrote
topic::kubeadm::reset::leftovers              # reset does NOT clean iptables/ipvs rules or CNI config — flush them manually (iptables -F, rm /etc/cni/net.d)
topic::kubeadm::reset::drain-delete-first     # proper node removal: kubectl drain then kubectl delete node, THEN kubeadm reset on the node
topic::kubeadm::reset::cri-socket-reset       # kubeadm reset --cri-socket=... — needed so reset can clean up the right runtime's containers
topic::kubeadm::reset::cleanup-mount          # unmount leftover /var/lib/kubelet mounts; remove $HOME/.kube/config to avoid stale admin creds
```

---

## Admin Access and kubeconfig

```
topic::kubeadm::kubeconfig::admin-conf        # /etc/kubernetes/admin.conf — the cluster-admin kubeconfig kubeadm generates at init
topic::kubeadm::kubeconfig::setup-home        # mkdir -p ~/.kube && cp admin.conf ~/.kube/config && chown $(id -u):$(id -g) — the standard post-init step
topic::kubeadm::kubeconfig::component-confs    # kubelet.conf, controller-manager.conf, scheduler.conf — per-component kubeconfigs in /etc/kubernetes
topic::kubeadm::kubeconfig::admin-is-superuser # admin.conf embeds a cert in the system:masters group — full cluster-admin; treat it as a root credential
topic::kubeadm::kubeconfig::regenerate        # kubeadm init phase kubeconfig admin — regenerate admin.conf if it is lost or its cert expired
topic::kubeadm::kubeconfig::super-admin       # newer kubeadm also writes super-admin.conf (RBAC-bypassing) for break-glass recovery
```

---

## Add-ons and Networking

```
topic::kubeadm::addon::coredns                # kubeadm installs CoreDNS as the cluster DNS add-on during init's addon phase
topic::kubeadm::addon::kube-proxy             # kubeadm installs kube-proxy (DaemonSet) to program Service load-balancing rules
topic::kubeadm::addon::no-cni                 # kubeadm does NOT install a CNI plugin — nodes stay NotReady until you apply one (Calico/Flannel/Cilium)
topic::kubeadm::addon::cni-after-init         # apply the CNI manifest right after init (kubectl apply -f); CoreDNS Pods stay Pending until pod networking works
topic::kubeadm::addon::cidr-match             # the CNI's pod CIDR must match --pod-network-cidr (or be configured to agree) or routing breaks
topic::kubeadm::addon::node-notready          # a node is NotReady with "cni plugin not initialized" until a CNI is installed — expected post-init state
topic::kubeadm::addon::proxy-mode             # kube-proxy mode iptables (default), nftables, or ipvs (deprecated since v1.35) — set via KubeProxyConfiguration before init
```

---

## etcd Topology

```
topic::kubeadm::etcd::stacked                 # stacked etcd (default): etcd runs as a static Pod on each control-plane node, co-located with the API
topic::kubeadm::etcd::external                # external etcd: point ClusterConfiguration etcd.external at an existing etcd cluster; kubeadm won't manage it
topic::kubeadm::etcd::stacked-tradeoff        # stacked is simpler but couples etcd to CP nodes; losing a CP node loses an etcd member — quorum risk
topic::kubeadm::etcd::manifest               # stacked etcd config is the static Pod at /etc/kubernetes/manifests/etcd.yaml; data in /var/lib/etcd
```

---

## Inspection and Maintenance

```
topic::kubeadm::inspect::config-view          # kubeadm config view (older) / the kubeadm-config ConfigMap in kube-system — the cluster's stored config
topic::kubeadm::inspect::cluster-info-cm      # the cluster-info ConfigMap in kube-public holds the data joiners use for discovery
topic::kubeadm::inspect::version              # kubeadm version — the kubeadm binary version (independent of the cluster's Kubernetes version)
topic::kubeadm::inspect::manifests-dir        # /etc/kubernetes/manifests — static Pod manifests for apiserver, controller-manager, scheduler, etcd
topic::kubeadm::inspect::kubelet-config-cm    # kubelet-config ConfigMap in kube-system — the cluster-wide kubelet config kubeadm distributes
topic::kubeadm::inspect::upload-config        # kubeadm init phase upload-config — re-store the kubeadm/kubelet config into cluster ConfigMaps
```

---

## Troubleshooting

```
topic::kubeadm::trouble::preflight            # preflight errors block init/join; read them — swap, ports, runtime, and cgroup driver are the usual causes
topic::kubeadm::trouble::kubelet-logs         # journalctl -u kubelet -f — the kubelet's own logs are where init/join failures actually surface
topic::kubeadm::trouble::kubelet-crashloop    # kubelet crash-looping before init is NORMAL; after init it indicates a real config/runtime problem
topic::kubeadm::trouble::cgroup-mismatch      # runtime/kubelet cgroup-driver mismatch → kubelet won't run pods; align both on systemd
topic::kubeadm::trouble::api-not-up           # if init hangs at "waiting for the kubelet to boot the control plane", inspect static Pod and runtime logs
topic::kubeadm::trouble::node-notready-cni    # NotReady nodes almost always mean no CNI installed or a misapplied CNI manifest
topic::kubeadm::trouble::token-expired        # join fails with auth errors → the bootstrap token expired; create a fresh one
topic::kubeadm::trouble::ca-hash-mismatch     # join fails on CA hash → wrong/old hash or wrong endpoint; recompute the hash from the live ca.crt
topic::kubeadm::trouble::cert-expired         # API calls fail with x509 expiry after ~1 year → run kubeadm certs renew all and restart CP pods
topic::kubeadm::trouble::crictl               # crictl ps / logs (against the CRI socket) inspects control-plane containers when kubectl is unavailable
```

---

## Practical Patterns

Real-world kubeadm workflows worth encoding as cards. Each is a reusable
operational sequence, not just a flag reference.

```
topic::kubeadm::pattern::single-cp-bring-up   # init → set up ~/.kube/config → apply CNI → wait for CoreDNS Ready → join workers
topic::kubeadm::pattern::ha-bring-up          # init --control-plane-endpoint --upload-certs → join other CPs with --control-plane --certificate-key
topic::kubeadm::pattern::regen-join-command   # kubeadm token create --print-join-command — recover a usable worker join line at any time
topic::kubeadm::pattern::regen-cp-join        # kubeadm init phase upload-certs --upload-certs (fresh key) + token create — rebuild a control-plane join
topic::kubeadm::pattern::add-worker           # prep node (swap/runtime/sysctl) → kubeadm join → verify Ready with kubectl get nodes
topic::kubeadm::pattern::remove-node          # kubectl drain --ignore-daemonsets → kubectl delete node → kubeadm reset on the node → flush iptables
topic::kubeadm::pattern::cp-upgrade           # upgrade kubeadm pkg → upgrade plan → upgrade apply → upgrade kubelet/kubectl pkgs → restart kubelet
topic::kubeadm::pattern::worker-upgrade       # drain → upgrade kubeadm pkg → kubeadm upgrade node → upgrade kubelet pkg → restart kubelet → uncordon
topic::kubeadm::pattern::cert-renewal         # certs check-expiration → certs renew all → restart static Pods → refresh ~/.kube/config from admin.conf
topic::kubeadm::pattern::air-gap-init         # config images pull from a mirror → init --image-repository --config → apply offline CNI
topic::kubeadm::pattern::etcd-backup          # etcdctl snapshot save before upgrades/risky changes; rehearse snapshot restore for DR
topic::kubeadm::pattern::custom-apiserver-flag # kubeadm config (apiServer.extraArgs) → init/upgrade → flag lands in the apiserver static Pod manifest
```

---

## Bloom's Guidance

### Bloom's — the most common gap for kubeadm

kubeadm decks skew to `bloom::remember` (what does `kubeadm init` do? where do
certs live?) with a thin layer of `bloom::apply` (write the full HA bring-up
sequence, or recover an expired worker-join command) and almost no
`bloom::analyze` (nodes are NotReady and CoreDNS is Pending after a clean init —
determine whether the cause is a missing CNI, a CIDR mismatch, a cgroup-driver
mismatch, or a firewalled port). The sharpest practical gap is **sequencing
multi-step procedures correctly** — the upgrade order (package → apply → kubelet
→ workers), the node-removal order (drain → delete → reset), and the HA
init/join handshake (upload-certs → certificate-key → control-plane join). The
second gap is the **token/CA-hash/cert-expiry model**: knowing why a join or an
API call suddenly fails after time has passed.

| Level               | Example card                                                                                                                                      |
|---------------------|---------------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Where does kubeadm store the cluster PKI, and what is the default validity of a leaf certificate?                                                 |
| `bloom::understand` | Why are nodes NotReady and CoreDNS Pending immediately after a successful `kubeadm init`, even though no command failed?                          |
| `bloom::apply`      | Your printed worker-join command was lost and its token expired. Write the commands to produce a new, ready-to-run join command                   |
| `bloom::analyze`    | After ~13 months a cluster's `kubectl` calls fail with an x509 certificate-expired error. Diagnose the cause and give the exact remediation steps |
| `bloom::evaluate`   | For a 3-node control plane, evaluate stacked vs external etcd: state the failure modes, quorum implications, and when you would choose each       |

The `bloom::apply` gap is sharpest across `pattern::*`, `upgrade::*`, and
`join::*` — recalling single subcommands is easy; reproducing the upgrade
sequence or the HA join handshake from memory under time pressure is the real
skill. The `bloom::analyze` gap peaks in `trouble::*` (NotReady/CNI, expired
token, expired cert, cgroup mismatch) and `etcd::*` (quorum loss and recovery).
