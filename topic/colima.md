# Colima Tag Taxonomy

Tag taxonomy for Colima (Containers on Lima), following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::colima` — all Colima knowledge lives under this single root.
Search with `tag:topic::colima*` to find every card in the ecosystem.

**Scope:** Colima as the everyday way to run containers on a Mac: what it is and how it relates to Lima and Docker,
the VM's lifecycle, its resources and configuration file, the Docker context and socket, profiles, the built-in
Kubernetes, reaching the VM, and upkeep. The map is small on purpose. It leaves out the Incus runtime, AI models
(`colima model`, krunkit), bridged networking, Lima overrides, and custom disk images.

**Version:** Colima 0.10.3 (checked 2026-12-15 against the CLI's own help, the v0.10.3 source and release notes, and the
[Colima FAQ](https://github.com/abiosoft/colima/blob/main/docs/FAQ.md)). Defaults are those of macOS 13 or newer.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
No area here needs a fourth level.

**Related files:**

- `docker.md` — `topic::docker::*` owns the `docker` CLI, images, volumes, Compose, `daemon.json` options, and
  `docker context` in general (`runtime::context`); this file keeps the context, socket, and mounts that Colima sets up
- `podman.md` — `topic::podman::machine::*` owns `podman machine`, Podman's own VM on macOS; this file keeps Colima's VM
- `kubernetes.md` — `topic::k8s::*` owns the Kubernetes objects and `kubectl`; this file keeps only how Colima starts,
  resets, and feeds images to its k3s cluster
- `kind.md` — `topic::kind::*` owns kind's clusters, also when their nodes run on Colima's Docker; this file keeps
  when to choose Colima's built-in Kubernetes over kind or minikube
- `minikube.md` — `topic::minikube::*` owns minikube's clusters and drivers, on the same terms as `kind.md`

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Lifecycle](#lifecycle)
- [Configuration](#configuration)
- [Docker Integration](#docker-integration)
- [Profiles](#profiles)
- [Kubernetes](#kubernetes)
- [Access and Networking](#access-and-networking)
- [Maintenance and Troubleshooting](#maintenance-and-troubleshooting)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

```
topic::colima::concepts::purpose            # what Colima is: an open-source (MIT) CLI that runs container runtimes on macOS and Linux with minimal setup; the name: Containers on Lima
topic::colima::concepts::vm                 # why a VM: containers need a Linux kernel, so Colima runs an Ubuntu VM through Lima; the docker client stays on the host, the daemon runs in the VM
topic::colima::concepts::runtimes           # --runtime docker (default), containerd, incus; colima nerdctl for containerd, colima nerdctl install for the alias script
topic::colima::concepts::vs-docker-desktop  # Colima vs Docker Desktop: CLI only, no GUI, free of Docker Desktop's subscription terms, client and plugins installed separately
```

---

## Lifecycle

```
topic::colima::lifecycle::install    # brew install colima docker: the docker client is a separate formula; docker-compose and docker-buildx are plugins, found through cliPluginsExtraDirs in ~/.docker/config.json
topic::colima::lifecycle::start      # colima start: creates the VM on first use, boots the existing one afterwards with its saved configuration; "already running, ignoring"
topic::colima::lifecycle::stop       # colima stop frees CPU and memory and keeps the VM's state, containers, and images; colima restart; --force skips the graceful shutdown
topic::colima::lifecycle::delete     # colima delete removes the VM and its settings but keeps the container data disk (since 0.9, not for Kubernetes); --data deletes the data too; --force skips the prompt
topic::colima::lifecycle::status     # colima status: runtime, arch, mount type, socket path; --extended, --json; colima list (ls): every instance with its status, CPUs, memory, disk
topic::colima::lifecycle::autostart  # brew services start colima: start at login; colima start --foreground keeps the process attached for a service manager
```

---

## Configuration

```
topic::colima::config::resources   # default VM: 2 CPUs, 2 GiB memory, 100 GiB disk; --cpus, --memory, --disk; signs of too little memory (OOM-killed containers and builds)
topic::colima::config::resize      # changing an existing VM: colima stop, then colima start --cpus 4 --memory 8; the disk can grow but never shrink
topic::colima::config::file        # ~/.colima/default/colima.yaml, colima start --edit; flags are saved to the file (--save-config, on by default); COLIMA_HOME moves the directory
topic::colima::config::template    # colima template: the defaults for new instances, ~/.colima/_templates/default.yaml; an existing instance keeps its own colima.yaml
topic::colima::config::fixed       # settings fixed at creation: arch, runtime, vmType, mountType; a new value is discarded with a warning, so delete and recreate the VM
topic::colima::config::vm-type     # --vm-type vz (Apple's Virtualization.framework, default on macOS 13+) vs qemu; the mount type that goes with each: virtiofs (fastest) vs sshfs or 9p
topic::colima::config::emulation   # running amd64 images on Apple Silicon: binfmt with QEMU (on by default) vs --vz-rosetta (needs vz, faster); --arch x86_64 emulates the whole VM
topic::colima::config::mounts      # $HOME is mounted writable by default; a bind mount from outside it shows up empty; --mount /path:w or mounts: replaces the default, so list $HOME again
```

---

## Docker Integration

```
topic::colima::docker::context        # colima start creates the docker context "colima" and makes it current; --activate=false; running beside Docker Desktop: docker context ls, docker context use
topic::colima::docker::socket         # ~/.colima/default/docker.sock instead of /var/run/docker.sock; tools that ignore contexts (Testcontainers, IDEs) need DOCKER_HOST or a symlink
topic::colima::docker::daemon-config  # the docker: section of colima.yaml becomes the VM's daemon.json: insecure-registries, registry-mirrors; restart to apply
```

---

## Profiles

```
topic::colima::profile::concept  # a profile is a separate VM with its own configuration, runtime, and data; the default one is "default"; use cases: a second runtime, an amd64 VM, testing an upgrade
topic::colima::profile::usage    # colima start dev or -p dev / --profile dev, COLIMA_PROFILE; the docker and kubectl context becomes colima-dev, the files go to ~/.colima/dev/
```

---

## Kubernetes

```
topic::colima::k8s::enable           # colima start --kubernetes: a single-node k3s in the same VM, --kubernetes-version, Traefik disabled by default (--k3s-arg); sets the kubectl context "colima"
topic::colima::k8s::manage           # colima kubernetes start / stop / reset / delete: act on the cluster and leave the VM running; reset deletes every object and keeps the images cached
topic::colima::k8s::images           # local images without a registry: with the docker runtime the cluster sees what docker build made; with containerd use the k8s.io namespace; imagePullPolicy
topic::colima::k8s::vs-kind-minikube # built-in k3s vs kind, k3d, or minikube on Colima's Docker: shared images and one command vs several or multi-node clusters
```

---

## Access and Networking

```
topic::colima::network::ssh              # colima ssh: a shell in the VM; colima ssh -- <command> runs one command; colima ssh-config for plain ssh
topic::colima::network::port-forwarding  # published ports (docker run -p 8080:80) reach localhost on the Mac automatically; --port-forwarder ssh (default, TCP only), grpc (TCP and UDP), none
topic::colima::network::vm-address       # the VM has no reachable IP by default; --network-address assigns one (macOS only), shown in the ADDRESS column of colima list
topic::colima::network::host-access      # from a container to a service on the Mac: host.docker.internal, mapped to host.lima.internal
topic::colima::network::dns              # no internet or failing lookups in the VM: --dns 1.1.1.1 --dns 8.8.8.8; check with colima ssh -- ping; custom names with --dns-host
```

---

## Maintenance and Troubleshooting

```
topic::colima::maintenance::upgrade     # brew upgrade colima updates the CLI only; delete and start again for the new VM image; try it first in a separate profile
topic::colima::maintenance::update      # colima update: a newer Docker or containerd inside the running VM, without upgrading Colima
topic::colima::maintenance::disk-space  # docker system prune in the VM, then a restart or colima ssh -- sudo fstrim -a returns the space to the Mac; colima prune empties the download cache only
topic::colima::maintenance::diagnose    # a VM that won't start: "Broken" in colima list after a reboot → colima stop --force; colima start --verbose; an x86_64 Homebrew on Apple Silicon; a test profile
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Colima

Colima has few commands, so decks stop at `bloom::remember` (which flag sets the memory) and miss the model behind them:
the daemon, the disk, and the mounts live in a VM, and the Mac only holds a client, a context, and a socket. Most real
trouble comes from that boundary: an empty bind mount, a tool that can't find the daemon, a setting that doesn't
change. Add `bloom::understand` cards on what lives where, and `bloom::analyze` cards that start from a symptom.

| Level               | Example card type                                                                                           |
|---------------------|-------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which CPU, memory, and disk sizes does Colima give a new VM by default?                                     |
| `bloom::understand` | Why does Colima need a virtual machine to run containers on macOS?                                          |
| `bloom::apply`      | Give an existing Colima VM 4 CPUs and 8 GiB of memory without losing its containers                         |
| `bloom::analyze`    | `docker ps` works, but Testcontainers reports it can't connect to the Docker daemon — what's the cause?     |
| `bloom::evaluate`   | Colima's built-in Kubernetes or kind on Colima's Docker for testing a Helm chart? Justify the choice        |
