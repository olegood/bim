# minikube Tag Taxonomy

Tag taxonomy for minikube, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::minikube` — all minikube knowledge lives under this single
root. Search with `tag:topic::minikube*` to find every card in the ecosystem.

**Scope:** Covers minikube as a local single-/multi-node Kubernetes for
development: cluster lifecycle (start/stop/delete), drivers (docker, podman,
hyperkit, kvm2, qemu, hyperv), profiles, addons, accessing services
(`service`, `tunnel`, port-forward, ingress), loading local images, mounting
host paths, multi-node clusters, configuration, and the everyday debugging
loop. The target audience is a developer who runs a throwaway cluster on their
laptop to test manifests, Helm charts, and images — not someone operating a
production Kubernetes cluster (that lives in `kubernetes.md`).

**Version:** minikube 1.39.0 (checked 2026-12-15 against the [changelog](https://github.com/kubernetes/minikube/blob/master/CHANGELOG.md),
the [minikube documentation](https://minikube.sigs.k8s.io/docs/), the v1.39.0 source, and the help of CLI 1.38.1).
Where a feature is driver-specific (e.g. `tunnel` for LoadBalancer) it is noted.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+
cards. Drivers, addons, and service access each justify a third level.

**Related files:**

- `kubernetes.md` — `topic::k8s::*` owns the Kubernetes objects and `kubectl`; this file owns only how minikube creates
  and configures the cluster
- `kind.md` — `topic::kind::concepts::vs-minikube` owns the kind vs minikube comparison; this file keeps
  minikube's own drivers, addons, and access model
- `colima.md` — `topic::colima::k8s::vs-kind-minikube` owns when to choose Colima's built-in Kubernetes over minikube;
  this file keeps minikube's own clusters, also when they run on Colima's Docker

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Cluster Lifecycle](#cluster-lifecycle)
- [Drivers](#drivers)
- [Profiles](#profiles)
- [Addons](#addons)
- [Accessing Services](#accessing-services)
- [Images](#images)
- [Mounts and Files](#mounts-and-files)
- [Multi-Node Clusters](#multi-node-clusters)
- [Configuration and Resources](#configuration-and-resources)
- [kubectl Integration](#kubectl-integration)
- [Debugging and Inspection](#debugging-and-inspection)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

```
topic::minikube::concepts::what          # minikube: tool that spins up a local Kubernetes cluster (in a VM or container) for development and learning
topic::minikube::concepts::install       # `brew install minikube`; needs 2 CPUs, 2 GB memory, 20 GB disk, and a container or VM manager; `minikube version`, `minikube update-check`
topic::minikube::concepts::vs-prod       # a dev cluster, not production: single host, no real HA, LoadBalancer needs `tunnel` — never run workloads for users on it
topic::minikube::concepts::node-as-container # with the docker/podman driver the "node" is a single container running the full control plane + kubelet
topic::minikube::concepts::host-vs-cluster # the host runs `minikube`/`kubectl`; the cluster runs inside the VM/container — networking between them needs explicit bridging
topic::minikube::concepts::isolation     # each cluster is isolated state under ~/.minikube; deleting it leaves the host clean — safe to recreate often
topic::minikube::concepts::kubernetes-version # `--kubernetes-version v1.30.0`: pin the K8s version to match a target cluster; defaults to a recent stable
```

---

## Cluster Lifecycle

```
topic::minikube::lifecycle::start        # `minikube start`: create or resume the cluster; bootstraps the control plane and configures kubectl context
topic::minikube::lifecycle::start-flags  # common start flags: --driver, --cpus, --memory, --kubernetes-version, --nodes, --addons, --profile
topic::minikube::lifecycle::stop         # `minikube stop`: shut down the VM/container but keep state — fast resume with `start`
topic::minikube::lifecycle::pause        # `minikube pause`: freeze the Kubernetes control-plane processes to free CPU without losing state
topic::minikube::lifecycle::delete       # `minikube delete`: destroy the cluster and its state; `--all` removes every profile
topic::minikube::lifecycle::status       # `minikube status`: show host, kubelet, apiserver, and kubeconfig health at a glance
topic::minikube::lifecycle::recreate     # the dev loop: `minikube delete && minikube start` to get a clean cluster when state is corrupted
topic::minikube::lifecycle::start-idempotent # `minikube start` on an existing cluster reconfigures/resumes it rather than erroring — safe to re-run
```

---

## Drivers

```
topic::minikube::driver::concept         # driver: how minikube hosts the node — a container runtime (docker/podman) or a hypervisor (kvm2/hyperkit/qemu/hyperv)
topic::minikube::driver::docker          # `--driver=docker`: run the node as a Docker container; fast, no separate VM; the common cross-platform default
topic::minikube::driver::podman          # `--driver=podman`: container node, experimental; runs Podman with `sudo` unless `minikube config set rootless true`; CRI-O recommended as the runtime, containerd when rootless
topic::minikube::driver::kvm2            # `--driver=kvm2`: Linux KVM hypervisor — a true VM, stronger isolation than the container drivers
topic::minikube::driver::hyperkit       # `--driver=hyperkit`: deprecated macOS hypervisor (Intel only), driver builds removed in 1.38; use vfkit, qemu, or docker instead
topic::minikube::driver::vfkit          # `--driver=vfkit`: the preferred VM driver on macOS; `--network vmnet-shared` (needs vmnet-helper) for multi-node clusters
topic::minikube::driver::qemu           # `--driver=qemu`: cross-platform VM driver, common on Apple Silicon macOS; often paired with the socket_vmnet network
topic::minikube::driver::hyperv         # `--driver=hyperv`: Windows hypervisor driver; alternative to the docker driver on Windows
topic::minikube::driver::none           # `--driver=none`: run components directly on the host (bare metal, as root); used in CI, no isolation
topic::minikube::driver::container-vs-vm # container drivers are faster and lighter but share the host kernel; VM drivers isolate fully and support more addons cleanly
topic::minikube::driver::default-pick    # `minikube start` auto-selects a driver; set a permanent default with `minikube config set driver docker`
```

---

## Profiles

```
topic::minikube::profile::concept        # profile: a named, independent cluster; the default profile is "minikube"; lets you run several clusters side by side
topic::minikube::profile::flag           # `-p name` / `--profile name`: target a specific cluster for any command (start, delete, kubectl context)
topic::minikube::profile::list           # `minikube profile list`: show all clusters with their driver, version, node count, and status
topic::minikube::profile::switch         # `minikube profile name`: set the active profile so later commands default to it
topic::minikube::profile::use-case       # use profiles to test two Kubernetes versions, or isolate projects, without tearing down one cluster for another
```

---

## Addons

```
topic::minikube::addons::concept         # addons: bundled cluster features minikube can enable/disable — ingress, registry, metrics-server, dashboard, etc.
topic::minikube::addons::list            # `minikube addons list`: show every addon and whether it is enabled
topic::minikube::addons::enable          # `minikube addons enable ingress`: turn on an addon; minikube deploys its manifests into the cluster
topic::minikube::addons::disable         # `minikube addons disable name`: remove an addon's resources
topic::minikube::addons::ingress         # `ingress` addon: installs the ingress-nginx controller so Ingress objects resolve on the minikube IP; upstream ingress-nginx was retired in March 2026 (no more fixes); 1.39 adds a Traefik addon
topic::minikube::addons::registry        # `registry` addon: in-cluster image registry — push local images for pods to pull without an external registry
topic::minikube::addons::metrics-server  # `metrics-server` addon: enables `kubectl top` and HPA by serving pod/node resource metrics
topic::minikube::addons::dashboard       # `dashboard` addon + `minikube dashboard` (`--url`): launch the Kubernetes web UI in a browser; the upstream Dashboard project is archived, the `headlamp` addon is an alternative
topic::minikube::addons::storage         # `storage-provisioner` / `default-storageclass`: dynamic PersistentVolume provisioning, enabled by default
topic::minikube::addons::start-with      # `minikube start --addons=ingress,metrics-server`: enable addons at cluster creation time
```

---

## Accessing Services

```
topic::minikube::access::service         # `minikube service name`: open a NodePort service in the browser and print its reachable URL
topic::minikube::access::service-url     # `minikube service name --url`: print the URL only — capture it in scripts instead of launching a browser
topic::minikube::access::tunnel          # `minikube tunnel`: run a privileged process that assigns real IPs to LoadBalancer services on the host
topic::minikube::access::tunnel-why      # LoadBalancer services stay `<pending>` locally; `tunnel` is what gives them an external IP on a dev cluster
topic::minikube::access::ip              # `minikube ip`: the cluster node's IP — the base address for NodePort/Ingress access
topic::minikube::access::nodeport        # NodePort reachable at `minikube ip`:nodePort (or via `minikube service`); the simplest external access path
topic::minikube::access::ingress-host    # with the ingress addon, map a hostname to `minikube ip` in /etc/hosts to hit Ingress rules by name; docker driver on macOS: run `minikube tunnel` and map it to 127.0.0.1
topic::minikube::access::port-forward    # `kubectl port-forward` works as on any cluster — driver-agnostic way to reach a single pod/service locally
topic::minikube::access::docker-driver-caveat # on the docker driver, `minikube ip` is often not directly routable from the host — prefer `minikube service`/tunnel
```

---

## Images

```
topic::minikube::image::problem          # the cluster can't see images in your host Docker daemon by default — pods would try to pull from a remote registry
topic::minikube::image::load             # `minikube image load myapp:tag`: push a locally built image into the cluster's runtime — skip an external registry
topic::minikube::image::build            # `minikube image build -t myapp:tag .`: build an image directly inside the cluster's container runtime
topic::minikube::image::ls               # `minikube image ls`: list images present inside the cluster node
topic::minikube::image::docker-env       # `eval $(minikube docker-env)`: point your host Docker CLI at the cluster's daemon so `docker build` lands inside it; needs `--container-runtime=docker` (containerd support is experimental); lasts for the current shell
topic::minikube::image::podman-env       # `eval $(minikube podman-env)`: point the host Podman client at the node's Podman service; works only with the CRI-O runtime, whatever the driver
topic::minikube::image::pull-policy      # set `imagePullPolicy: IfNotPresent` (or Never) so pods use the loaded local image instead of re-pulling
topic::minikube::image::registry-addon   # alternatively enable the `registry` addon and push to it as an in-cluster registry
```

---

## Mounts and Files

```
topic::minikube::mount::ssh             # `minikube ssh`: shell into the node VM/container to inspect the running cluster host directly
topic::minikube::mount::cp              # `minikube cp file node:/path`: copy a file from the host into the node filesystem
topic::minikube::mount::mount-cmd       # `minikube mount /host/dir:/cluster/dir`: bind a host directory into the node (long-running 9p mount process)
topic::minikube::mount::start-mount     # `minikube start --mount-string="/host:/guest"`: configure a single host mount at cluster start; `--mount` is ignored since 1.37; container volume (docker, podman) or virtiofs (vfkit), faster than the 9p of `minikube mount`
topic::minikube::mount::hostpath        # mounted host paths back hostPath volumes in pods — edit code on the host, see it live in the container
topic::minikube::mount::caveat         # the `minikube mount` process must stay running for the mount to persist; closing it unmounts the directory
```

---

## Multi-Node Clusters

```
topic::minikube::nodes::create          # `minikube start --nodes 3`: create a multi-node cluster on one host; the number is the total: 1 control plane + 2 workers
topic::minikube::nodes::add             # `minikube node add`: add a worker node to a running cluster
topic::minikube::nodes::delete          # `minikube node delete name`: remove a node from the cluster
topic::minikube::nodes::list            # `kubectl get nodes` shows them; `minikube node list` shows minikube's view with IPs
topic::minikube::nodes::why             # use multi-node to test scheduling, node affinity, DaemonSets, and drain/cordon behavior locally
topic::minikube::nodes::limits          # multi-node minikube approximates a real cluster but shares one host's resources — not a substitute for true HA testing
```

---

## Configuration and Resources

```
topic::minikube::config::set            # `minikube config set memory 8192`: persist defaults (driver, cpus, memory) across future `start` invocations
topic::minikube::config::view           # `minikube config view`: show the persisted configuration defaults
topic::minikube::config::cpus-memory    # `--cpus`, `--memory`: per-cluster resource allocation; the default is often too small for Helm-heavy workloads
topic::minikube::config::container-runtime # `--container-runtime=containerd|cri-o|docker`: choose the in-node runtime independent of the driver; the default is containerd since 1.39 (docker before)
topic::minikube::config::extra-config   # `--extra-config=kubelet.max-pods=200`: pass through component flags to apiserver/kubelet/scheduler
topic::minikube::config::feature-gates  # `--feature-gates=...`: enable alpha/beta Kubernetes features for testing
topic::minikube::config::home-dir       # MINIKUBE_HOME / ~/.minikube: where ISO/cache, profiles, and certs live; deleting it resets everything
```

---

## kubectl Integration

```
topic::minikube::kubectl::context       # `minikube start` sets the kubeconfig current-context to the cluster so `kubectl` targets it immediately
topic::minikube::kubectl::bundled       # `minikube kubectl -- get pods`: use the kubectl version minikube bundles, matched to the cluster's K8s version
topic::minikube::kubectl::update-context # `minikube update-context`: repair the kubeconfig if the context/IP drifts out of sync
topic::minikube::kubectl::multi-cluster # with profiles, each cluster gets its own context — `kubectl config use-context` to switch between them
```

---

## Debugging and Inspection

```
topic::minikube::debug::logs            # `minikube logs`: aggregate control-plane and kubelet logs from the node — first stop for a failed start
topic::minikube::debug::status          # `minikube status`: confirm apiserver/kubelet/host are all Running before debugging higher-level issues
topic::minikube::debug::ssh-inspect     # `minikube ssh` then inspect containers/journald inside the node when pods or the runtime misbehave
topic::minikube::debug::dashboard       # `minikube dashboard`: visual inspection of workloads, events, and logs in the browser
topic::minikube::debug::events          # `kubectl get events -A` inside the cluster surfaces scheduling/image-pull failures minikube itself won't show
topic::minikube::debug::start-fail      # a failed `start` is usually driver/resources: check the driver is installed, Docker is running, and memory is sufficient
topic::minikube::debug::tunnel-pending  # LoadBalancer stuck `<pending>` is expected without `minikube tunnel` — not a bug
topic::minikube::debug::image-pull-fail # ImagePullBackOff on a local image means it wasn't loaded — use `minikube image load` and IfNotPresent/Never policy
```

---

## Bloom's Guidance

### Bloom's — the most common gap for minikube

minikube decks skew to `bloom::remember` (what does `minikube start` do?) and
rarely reach `bloom::apply` (build an image locally, get it running in the
cluster without a remote registry, and expose it via Ingress on a hostname) or
`bloom::analyze` (a pod is `ImagePullBackOff` for an image you just built, or a
LoadBalancer service is stuck `<pending>` — reason from minikube's host/cluster
boundary to the fix). The deepest practical gaps are **the local-image
workflow** (the single most common beginner trap) and **service access** —
understanding why NodePort, LoadBalancer, and Ingress each need different
handling on a single-host dev cluster.

| Level               | Example card type                                                                                                                   |
|---------------------|-------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What does `minikube tunnel` do, and which service type needs it?                                                                    |
| `bloom::understand` | Why can't pods pull an image you just built with `docker build` on your host, and what does `minikube image load` change?           |
| `bloom::apply`      | Build a local image, load it into minikube, deploy it, and expose it through the ingress addon on a hostname mapped in /etc/hosts   |
| `bloom::analyze`    | A LoadBalancer service shows `EXTERNAL-IP <pending>` and a pod is `ImagePullBackOff`. Diagnose both from the host/cluster boundary  |
| `bloom::evaluate`   | For a CI pipeline that tests Helm charts, evaluate minikube (docker driver) vs kind — startup time, addons, and isolation tradeoffs |

The `bloom::apply` gap is sharpest across `image::*`, `access::*`, and
`addons::*` — the local-image-to-running-pod loop and exposing a service have no
single obvious command and trip up most beginners. The `bloom::analyze` gap
peaks in `debug::*` and `access::docker-driver-caveat` — mapping a `<pending>`
or `ImagePullBackOff` symptom to minikube's host-vs-cluster networking is the
skill that separates fluent users from people who reflexively `delete && start`.
