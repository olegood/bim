# kind Tag Taxonomy

Tag taxonomy for the kind CLI (Kubernetes IN Docker), following the
`topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::kind` — all kind knowledge lives under this single root.
Search with `tag:topic::kind*` to find every card in the ecosystem.

**Scope:** Covers kind as a tool for running local Kubernetes clusters using
Docker (or Podman) containers as nodes: cluster lifecycle, the cluster
configuration file (multi-node, port mappings, extra mounts, control-plane
patches), loading local images, kubeconfig handling, ingress/LoadBalancer
access on a container-node cluster, CI usage, and debugging. The target
audience is a developer or CI author who needs a fast, disposable, config-file
driven cluster — especially for testing in pipelines. Production Kubernetes
operations live in `kubernetes.md`; the VM/addon-rich local alternative is
`minikube.md`.

**Version:** Tags target **kind 0.33** with **Kubernetes 1.37** node images
(checked 2026-12-12 against the kind release notes). Where behavior depends on the Docker vs Podman provider, or on the
`kindest/node` image tag, it is noted.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+
cards. Cluster config, images, and networking each justify a third level.

**Related files:**

- `kubernetes.md` — `topic::k8s::*` owns the Kubernetes objects and `kubectl`; this file owns only how kind creates and
  configures the cluster
- `colima.md` — `topic::colima::k8s::vs-kind-minikube` owns when to choose Colima's built-in Kubernetes over kind; this
  file keeps kind's own clusters, also when their nodes run on Colima's Docker

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Cluster Lifecycle](#cluster-lifecycle)
- [Cluster Configuration](#cluster-configuration)
- [Multi-Node Clusters](#multi-node-clusters)
- [Images](#images)
- [Networking and Access](#networking-and-access)
- [kubeconfig and Context](#kubeconfig-and-context)
- [Provider and Runtime](#provider-and-runtime)
- [CI Usage](#ci-usage)
- [Debugging and Inspection](#debugging-and-inspection)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

```
topic::kind::concepts::what            # kind = Kubernetes IN Docker: runs a cluster where each node is a Docker/Podman container running the control plane + kubelet
topic::kind::concepts::purpose         # built for testing Kubernetes itself and for CI; a fast, disposable, scriptable cluster — not for production workloads
topic::kind::concepts::node-image      # `kindest/node`: the container image bundling kubeadm, kubelet, and a container runtime; its tag pins the Kubernetes version
topic::kind::concepts::nodes-as-containers # `docker ps` shows one container per node; the cluster lives entirely inside Docker — `kind delete` leaves no residue
topic::kind::concepts::vs-minikube     # vs minikube: kind is container-only, config-file driven, lighter, CI-focused; minikube has drivers, addons, dashboard, tunnel
topic::kind::concepts::config-driven   # cluster shape (nodes, ports, mounts, patches) comes from a YAML config file — reproducible, version-controllable clusters
topic::kind::concepts::kubeadm         # kind bootstraps the cluster with kubeadm inside the node container — close to a "real" cluster's bootstrap path
```

---

## Cluster Lifecycle

```
topic::kind::lifecycle::create         # `kind create cluster`: create a single-node cluster named "kind" and set the kubeconfig context
topic::kind::lifecycle::create-named    # `kind create cluster --name dev`: name the cluster; the context becomes `kind-dev` — run several in parallel
topic::kind::lifecycle::create-config   # `kind create cluster --config kind.yaml`: build the cluster from a config file (multi-node, ports, mounts)
topic::kind::lifecycle::create-version  # `--image kindest/node:v1.30.0`: pin the Kubernetes version via the node image tag
topic::kind::lifecycle::delete          # `kind delete cluster --name dev`: tear down the cluster and remove its node containers
topic::kind::lifecycle::get-clusters    # `kind get clusters`: list all kind clusters by name
topic::kind::lifecycle::wait            # `--wait 60s`: block until the control plane is ready before returning — useful in scripts/CI
topic::kind::lifecycle::recreate        # disposable by design: `kind delete cluster && kind create cluster` is the normal way to reset state
topic::kind::lifecycle::no-stop         # kind has no start/stop/pause — clusters are create-or-delete; the node containers can be restarted by Docker but it's unsupported
```

---

## Cluster Configuration

```
topic::kind::config::kind-field        # config file: `kind: Cluster`, `apiVersion: kind.x-k8s.io/v1alpha4` — the schema kind validates against
topic::kind::config::nodes-list        # `nodes:` list — each entry is a node with a `role:` of control-plane or worker
topic::kind::config::port-mappings     # `extraPortMappings`: map a containerPort on a node to a hostPort — how you reach NodePort/ingress from the host
topic::kind::config::extra-mounts      # `extraMounts`: bind a host directory into a node container (hostPath) — share code or test data
topic::kind::config::kubeadm-patches   # `kubeadmConfigPatches`: patch the kubeadm config to tweak apiserver/kubelet flags, feature gates, labels
topic::kind::config::node-labels       # label nodes (via kubeadm patches) to test nodeSelector/affinity scheduling locally
topic::kind::config::networking        # `networking:` block — podSubnet, serviceSubnet, disableDefaultCNI, apiServerAddress/Port, ipFamily (ipv4/ipv6/dual)
topic::kind::config::disable-cni       # `disableDefaultCNI: true`: skip kindnet so you can install Calico/Cilium and test a real CNI
topic::kind::config::feature-gates     # enable alpha/beta Kubernetes feature gates through kubeadm patches for testing
topic::kind::config::registry-config   # `containerdConfigPatches`: point containerd at a local registry mirror (the local-registry pattern)
```

---

## Multi-Node Clusters

```
topic::kind::nodes::multi              # add multiple `role: worker` entries under `nodes:` to create a multi-node cluster — each is one container
topic::kind::nodes::ha                 # multiple `role: control-plane` nodes create an HA control plane (kind adds a load-balancer container in front)
topic::kind::nodes::lb-container       # the HA load-balancer is a separate container kind runs to front the control-plane nodes: Envoy since 0.32, HAProxy before
topic::kind::nodes::why                # use multi-node to test DaemonSets, anti-affinity, taints/tolerations, and drain/cordon behavior locally
topic::kind::nodes::version-skew       # all nodes share one node image — kind doesn't model version skew between control plane and workers
topic::kind::nodes::resource-share     # every node is a container on one host — multi-node shares host CPU/memory; it tests topology, not real capacity
```

---

## Images

```
topic::kind::image::problem            # nodes have their own containerd; images in your host Docker daemon are invisible to the cluster — pods would pull remotely
topic::kind::image::load-docker        # `kind load docker-image myapp:tag`: copy an image from the host Docker daemon into every node's containerd
topic::kind::image::load-archive       # `kind load image-archive img.tar`: load an image from a `docker save` tar — handy in CI where the image is an artifact
topic::kind::image::specific-nodes     # `--nodes node1,node2`: load an image onto only the named nodes instead of all of them
topic::kind::image::pull-policy        # set `imagePullPolicy: IfNotPresent` (or Never) so pods use the loaded image rather than re-pulling from a registry
topic::kind::image::tag-caveat         # `:latest` defaults to Always pull — tag images explicitly (and use IfNotPresent) so `kind load` actually takes effect
topic::kind::image::local-registry     # local-registry pattern: run a registry container, push to it, and patch containerd — scales better than `kind load` for fast loops
```

---

## Networking and Access

```
topic::kind::net::kindnet             # kindnet: kind's default minimal CNI, enforces NetworkPolicy since 0.24; replace it (disableDefaultCNI) to test Calico/Cilium
topic::kind::net::port-mapping        # reach services by mapping node ports to host ports via `extraPortMappings` in the config — set before create
topic::kind::net::ingress             # ingress on kind: cloud-provider-kind 0.9+ serves Ingress itself; older pattern: map ports 80/443 and install an ingress controller
topic::kind::net::loadbalancer        # LoadBalancer services stay `<pending>` by default; install Cloud Provider KIND (or MetalLB) to assign external IPs
topic::kind::net::cloud-provider-kind # `cloud-provider-kind`: a companion binary that watches LoadBalancer services and assigns reachable IPs on the host
topic::kind::net::gateway-api         # Gateway API on kind: cloud-provider-kind implements it next to Ingress, so Gateway and HTTPRoute work without another controller
topic::kind::net::nodeport-access     # NodePort is reachable only if that port is in `extraPortMappings` — kind doesn't expose node ports to the host automatically
topic::kind::net::api-server-address  # `networking.apiServerAddress/Port`: bind the API server to a specific host address/port (e.g. for remote access)
topic::kind::net::dual-stack          # `ipFamily: dual`: IPv4/IPv6 dual-stack cluster for testing dual-stack networking locally
```

---

## kubeconfig and Context

```
topic::kind::kubeconfig::context      # `kind create cluster` adds a `kind-<name>` context and makes it current; `kubectl` targets it immediately
topic::kind::kubeconfig::export       # `kind export kubeconfig --name dev`: (re)write the cluster's entry into your kubeconfig
topic::kind::kubeconfig::get          # `kind get kubeconfig --name dev`: print the kubeconfig to stdout — pipe to a file or a tool in CI
topic::kind::kubeconfig::internal     # `--internal`: emit a kubeconfig using the node's container-network address — for access from another container, not the host
topic::kind::kubeconfig::cleanup      # `kind delete cluster` removes the cluster's context/user/entry from the kubeconfig automatically
```

---

## Provider and Runtime

```
topic::kind::provider::docker         # Docker is the default provider hosting the node containers; kind talks to the Docker daemon
topic::kind::provider::podman         # `KIND_EXPERIMENTAL_PROVIDER=podman`: use Podman instead of Docker to host nodes (rootless needs cgroups v2 setup)
topic::kind::provider::nerdctl        # nerdctl/containerd provider is also experimental — same KIND_EXPERIMENTAL_PROVIDER mechanism
topic::kind::provider::containerd-in-node # each node container runs containerd internally as its Kubernetes runtime — independent of the host's runtime
topic::kind::provider::rootless       # rootless kind: extra host setup (cgroup v2 delegation, kernel modules) is required and documented separately
```

---

## CI Usage

```
topic::kind::ci::why                  # kind is the standard CI Kubernetes: fast startup, no VM, scriptable, ephemeral — ideal for pipeline integration tests
topic::kind::ci::github-action        # `helm/kind-action` (or a direct install) spins up kind in GitHub Actions; the runner already has Docker
topic::kind::ci::wait-ready           # use `--wait` plus `kubectl wait --for=condition=Ready nodes --all` so tests don't start before the cluster is up
topic::kind::ci::load-then-test       # CI loop: build image → `kind load docker-image` → apply manifests → run tests → `kind delete cluster`
topic::kind::ci::artifact-archive     # pass an image between CI jobs as a `docker save` tar, then `kind load image-archive` in the test job
topic::kind::ci::ephemeral            # create a uniquely named cluster per job and always delete it in a cleanup step to avoid leaking node containers
```

---

## Debugging and Inspection

```
topic::kind::debug::export-logs       # `kind export logs ./logs --name dev`: dump all node and Kubernetes logs to a directory — the first CI failure artifact
topic::kind::debug::docker-exec       # `docker exec -it <node> bash`: shell into a node container to inspect kubelet, containerd, and journald
topic::kind::debug::crictl            # inside a node, use `crictl ps`/`crictl logs` to inspect containerd-managed containers (not `docker`)
topic::kind::debug::get-nodes         # `kubectl get nodes` shows the node containers as Kubernetes nodes; NotReady usually means a CNI or resource issue
topic::kind::debug::image-pull-fail   # ImagePullBackOff on a local image means it wasn't loaded — `kind load docker-image` and use IfNotPresent/Never
topic::kind::debug::lb-pending        # LoadBalancer stuck `<pending>` is expected without cloud-provider-kind/MetalLB — not a bug
topic::kind::debug::create-fail       # a failed `create` is usually Docker not running, too little memory, or inotify/file-descriptor limits on the host
topic::kind::debug::inotify-limits    # many pods can exhaust `fs.inotify.max_user_*` sysctls on the host — a classic kind "pods stuck" root cause
```

---

## Bloom's Guidance

### Bloom's — the most common gap for kind

kind decks lean on `bloom::remember` (what does `kind create cluster` do?) and
rarely reach `bloom::apply` (write a cluster config with one control-plane and
two workers, map host port 80 to the ingress node, then load a locally built
image and expose it) or `bloom::analyze` (a pod is `ImagePullBackOff` for an
image you just built, or `LoadBalancer` is `<pending>`, or nodes are `NotReady`
after disabling the default CNI — reason from kind's container-node model to the
fix). The deepest practical gaps are **the config file** (kind's whole value is
declarative cluster shape, yet most users only ever run the bare `create`) and
**the local-image + access story**, which behaves differently from a normal
cluster because the nodes are containers with their own containerd.

| Level               | Example card type                                                                                                                       |
|---------------------|-----------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What is a `kindest/node` image and what does its tag determine?                                                                         |
| `bloom::understand` | Why can't a pod pull an image you just built on the host, and what does `kind load docker-image` change?                                |
| `bloom::apply`      | Write a kind config with 1 control-plane + 2 workers, an ingress-ready node mapping ports 80/443, then load a local image and deploy it |
| `bloom::analyze`    | LoadBalancer is `<pending>`, a pod is `ImagePullBackOff`, and nodes went `NotReady` after `disableDefaultCNI`. Diagnose all three       |
| `bloom::evaluate`   | For CI integration tests of a Helm chart, evaluate kind vs minikube — startup time, config reproducibility, ingress/LoadBalancer effort |

The `bloom::apply` gap is sharpest across `config::*`, `image::*`, and
`net::*` — writing a correct multi-node config with port mappings and getting a
local image exposed is the real kind skill, and none of it is a single obvious
command. The `bloom::analyze` gap peaks in `debug::*` and `net::loadbalancer` —
mapping `<pending>`, `ImagePullBackOff`, or `NotReady` to kind's container-node
and CNI model is what separates fluent users from people who only `delete &&
create`.
