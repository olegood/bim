# Podman Tag Taxonomy

Tag taxonomy for Podman, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::podman` — all Podman knowledge lives under this single root.
Search with `tag:topic::podman*` to find every card in the ecosystem.

**Scope:** Covers Podman as a daemonless, rootless-first container engine and
its CLI: images and builds (Containerfile), container lifecycle, pods,
rootless networking (netavark / pasta / slirp4netns), volumes, systemd
integration via Quadlet, Kubernetes YAML generation, `podman machine` on
macOS/Windows, the sibling tools (Buildah, Skopeo), and migration from Docker.
The emphasis is on what makes Podman **different from Docker** — the same CLI
surface is assumed known via `docker.md` and only re-stated where behavior
diverges.

**Version:** Tags target **Podman 5.x / 6.x** (netavark + aardvark-dns,
`pasta` as the rootless network default, Quadlet GA). Podman 6 removed CNI,
slirp4netns, cgroups v1, and iptables support; where an older version differs
(`podman generate systemd`) it is noted. Checked 2026-12-12 against the Podman
release notes.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+
cards. Pods, rootless, and systemd integration each justify a third level; the
Docker-compatible CLI verbs stay at two.

**Related files:**

- `linux.md` — `topic::linux::systemd::*` the init system Quadlet generates units for; `topic::linux::cont::*` owns
  namespaces, cgroups, and the OCI image and runtime specs; this file keeps Podman's use of them
- `colima.md` — `topic::colima::*` owns Colima's VM on macOS; this file keeps `podman machine`, Podman's own VM

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Images and Builds](#images-and-builds)
- [Containers](#containers)
- [Pods](#pods)
- [Networking](#networking)
- [Storage and Volumes](#storage-and-volumes)
- [Rootless Containers](#rootless-containers)
- [Systemd Integration](#systemd-integration)
- [Kubernetes Integration](#kubernetes-integration)
- [Podman Machine](#podman-machine)
- [Compose and Ecosystem](#compose-and-ecosystem)
- [Registry](#registry)
- [Security](#security)
- [Docker Compatibility and Migration](#docker-compatibility-and-migration)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

```
topic::podman::concepts::daemonless    # no central daemon: each `podman` invocation is a short-lived process; no single point of failure or root daemon
topic::podman::concepts::fork-exec     # fork/exec model: podman launches conmon, which execs the OCI runtime (crun/runc); container is a child, not a daemon grandchild
topic::podman::concepts::conmon        # conmon: per-container monitor holding the pty, logging, and exit status — keeps containers alive after podman exits
topic::podman::concepts::vs-docker     # vs Docker: daemonless, rootless-by-default, native pods, no socket-as-root; CLI is otherwise command-compatible
topic::podman::concepts::crun          # crun: default OCI runtime — C-based, lower memory, supports cgroups v2 and rootless cleanly; runc still selectable
topic::podman::concepts::cgroups-v2    # Podman is built around cgroups v2 — required for full rootless resource limits; cgroups v1 support was removed in 6.0
topic::podman::concepts::rootful-vs-rootless # rootful (run as root) vs rootless (run as user): separate image/container stores; `sudo podman` ≠ `podman`
topic::podman::concepts::storage-conf  # storage.conf + containers.conf: TOML config; per-user under ~/.config/containers, system under /etc/containers
topic::podman::concepts::libpod        # libpod: the library underneath; Podman, Buildah, Skopeo share containers/* libraries (image, storage, common)
```

---

## Images and Builds

```
topic::podman::images::containerfile   # Containerfile: Podman's name for a Dockerfile — identical syntax (FROM, RUN, COPY, CMD, ENTRYPOINT); both names accepted
topic::podman::images::build           # `podman build -t name .`: uses Buildah under the hood; no daemon, builds run as your user
topic::podman::images::buildah         # Buildah: standalone image-build tool; `buildah bud` ≈ podman build, plus scriptable `buildah from`/`run`/`commit` without a Dockerfile
topic::podman::images::pull-policy     # `--pull=newer|always|missing|never`: control re-pull behavior; short-name resolution may prompt for the registry
topic::podman::images::short-names     # short-name aliases: unqualified `alpine` resolves via registries.conf; can prompt interactively or be locked to a registry
topic::podman::images::list-trees      # `podman images --tree`: show layer/parent relationships
topic::podman::images::mount           # `podman image mount img`: mount an image's rootfs on the host (rootless via unshare) for inspection or patching
topic::podman::images::save-load       # `podman save --format oci-archive|docker-archive -o img.tar`, `podman load -i`: an image as a file; vs `podman export` of a container
topic::podman::images::commit          # `podman commit`: an image from a changed container, `--change`; `podman tag` for the new name
topic::podman::images::sbom-scan       # scan with Trivy/Grype; no built-in scout — image is OCI so any OCI scanner works
```

---

## Containers

```
topic::podman::containers::run         # `podman run` flags mirror Docker: -d, -p, -v, -e, --name, --rm, --network; aliasing `docker=podman` usually just works
topic::podman::containers::lifecycle   # create/start/stop/kill/pause/unpause/restart/rm — identical verbs to Docker
topic::podman::containers::logs        # `podman logs --follow --tail`: conmon writes the logs; k8s-file or journald log drivers
topic::podman::containers::resources   # `--memory`, `--cpus`, `--pids-limit`: rootless resource limits require cgroups v2 + systemd
topic::podman::containers::restart     # `--restart=always|on-failure|unless-stopped`: honored only while podman/conmon runs — for boot persistence use systemd/Quadlet
topic::podman::containers::healthcheck # `--health-cmd`, `--health-interval`; `podman healthcheck run` — health state visible in `podman ps`
topic::podman::containers::auto-update # `--label io.containers.autoupdate=registry`: enables `podman auto-update` to pull+restart on new image digests
topic::podman::containers::checkpoint  # `podman container checkpoint/restore` (CRIU): live-migrate or snapshot a running container's memory state
```

---

## Pods

```
topic::podman::pods::what              # pod: a group of containers sharing namespaces (net, ipc, uts) — the Kubernetes pod concept, native in Podman, absent in Docker
topic::podman::pods::create            # `podman pod create --name p -p 8080:80`: ports are published on the pod, not the individual container
topic::podman::pods::infra             # infra container: the pause-like container that holds the shared namespaces alive for the pod
topic::podman::pods::add-container     # `podman run --pod p ...` or `--pod-id-file`: add containers into an existing pod; they share localhost
topic::podman::pods::shared-namespaces # containers in a pod reach each other over 127.0.0.1 — same as a Kubernetes pod's shared network namespace
topic::podman::pods::lifecycle         # `podman pod start/stop/rm`, `podman pod ps`: manage all containers in the pod as a unit
topic::podman::pods::vs-compose        # pods model "containers that must run together"; Compose/services model "stack of related services on a network" — different granularity
```

---

## Networking

```
topic::podman::net::netavark          # netavark: default network backend in 4.x+ (replaced CNI); Rust-based, paired with aardvark-dns
topic::podman::net::aardvark-dns      # aardvark-dns: per-network DNS so containers resolve each other by name on user-defined networks
topic::podman::net::cni-legacy        # CNI: the pre-4.x network backend, deprecated in favor of netavark and removed in 6.0
topic::podman::net::create            # `podman network create mynet`: user-defined network with automatic DNS between attached containers/pods
topic::podman::net::drivers           # drivers: bridge (default rootful), macvlan, ipvlan; rootless uses a host-side bridge plus pasta/slirp
topic::podman::net::port-mapping      # `-p host:ctr`: rootless ports <1024 need either privileged binding config or a higher port — kernel restriction
topic::podman::net::rootless-overview # rootless has no real bridge to the host stack; egress goes through a userspace network helper (pasta or slirp4netns)
topic::podman::net::pasta             # pasta (passt): default rootless network in 5.x — faster, preserves source IP, supports IPv6 better than slirp4netns
topic::podman::net::slirp4netns       # slirp4netns: the rootless userspace networking before pasta; removed in 6.0, so old `--network slirp4netns` options must go
topic::podman::net::host              # `--network host`: share the host network namespace; rootless host mode still cannot bind privileged ports as non-root
topic::podman::net::pod-network       # all containers in a pod share one network namespace — they cannot have conflicting published ports
```

---

## Storage and Volumes

```
topic::podman::storage::volumes       # `podman volume create/ls/inspect/rm`: named volumes stored under the user's graphroot when rootless
topic::podman::storage::bind-mounts   # `-v /host:/ctr`: bind mounts; rootless maps host UIDs through the user namespace — watch ownership
topic::podman::storage::selinux-z     # `:z` / `:Z` mount suffix: relabel bind mount for SELinux; `Z` = private label, `z` = shared — needed on Fedora/RHEL
topic::podman::storage::idmap         # `--uidmap`/`--gidmap` and `:idmap` volume option: remap ownership so files appear owned by the in-container user
topic::podman::storage::overlay-driver # overlay storage driver with fuse-overlayfs (rootless) or native overlay (rootful, kernel ≥ 5.13)
topic::podman::storage::graphroot     # graphroot: where images/containers live — ~/.local/share/containers/storage rootless, /var/lib/containers rootful
topic::podman::storage::volume-import # `podman volume import/export`: move volume contents as a tar — backup/migration
```

---

## Rootless Containers

```
topic::podman::rootless::default      # rootless is the default: Podman runs containers as your unprivileged user — no root daemon, smaller attack surface
topic::podman::rootless::subuid       # /etc/subuid + /etc/subgid: range of subordinate UIDs/GIDs your user may map into containers; required for rootless
topic::podman::rootless::userns       # user namespace: container root (UID 0) maps to your host UID; other container UIDs map into the subuid range
topic::podman::rootless::newuidmap    # newuidmap/newgidmap (from shadow-utils): setuid helpers that apply the subuid mapping; must be installed
topic::podman::rootless::migrate      # `podman system migrate`: re-create the rootless user-namespace config after changing subuid/subgid ranges
topic::podman::rootless::limitations  # limits: privileged ports <1024, some `--cap-add`, certain mounts, and full cgroup limits need cgroups v2 + systemd
topic::podman::rootless::ping         # ping in rootless needs net.ipv4.ping_group_range sysctl; otherwise ICMP is blocked for the unprivileged user
topic::podman::rootless::storage-perms # files written in rootless containers are owned by mapped subuids on the host — `podman unshare` to manipulate them
topic::podman::rootless::unshare      # `podman unshare`: enter the rootless user namespace to chown/edit volume files as the container sees them
```

---

## Systemd Integration

```
topic::podman::systemd::quadlet       # Quadlet: declarative `.container`/`.pod`/`.volume`/`.network` unit files in ~/.config/containers/systemd; generated into systemd services
topic::podman::systemd::quadlet-container # a `.container` Quadlet file ([Container] Image=, PublishPort=, Volume=) becomes a managed systemd service at daemon-reload
topic::podman::systemd::generate-legacy # `podman generate systemd`: the pre-Quadlet way to emit a .service unit; deprecated in 5.x in favor of Quadlet
topic::podman::systemd::user-service  # `systemctl --user` runs rootless containers as services; needs `loginctl enable-linger` to survive logout
topic::podman::systemd::linger        # `loginctl enable-linger $USER`: keep the user manager (and thus rootless services) running without an active login session
topic::podman::systemd::auto-update   # `podman-auto-update.timer`: systemd timer that runs `podman auto-update` to pull+restart labeled containers
topic::podman::systemd::sdnotify      # `--sdnotify=conmon|container`: integrate with systemd Type=notify so the unit is "ready" only when the container is
topic::podman::systemd::boot-persist  # for "start on boot" prefer a Quadlet/systemd unit over `--restart=always` — daemonless Podman has nothing running at boot otherwise
```

---

## Kubernetes Integration

```
topic::podman::kube::generate         # `podman kube generate pod/ctr > pod.yaml`: export running pods/containers as a Kubernetes YAML manifest (was `podman generate kube`)
topic::podman::kube::play             # `podman kube play pod.yaml`: create pods+containers from a Kubernetes YAML — a local "kubectl apply" without a cluster
topic::podman::kube::play-down        # `podman kube play --down file.yaml`: tear down the resources a manifest created
topic::podman::kube::supported-kinds  # supports Pod, Deployment, Service, PVC, ConfigMap — a useful subset, not the full Kubernetes API
topic::podman::kube::dev-loop         # workflow: prototype with `kube play` locally, then take the same YAML to a real cluster — closes the dev→prod gap
topic::podman::kube::systemd-kube     # Quadlet `.kube` files run a `kube play` manifest as a systemd-managed service
```

---

## Podman Machine

```
topic::podman::machine::what          # `podman machine`: manages a lightweight Linux VM so Podman runs on macOS/Windows (containers need a Linux kernel)
topic::podman::machine::init-start    # `podman machine init` then `podman machine start`: create and boot the VM; CLI on the host talks to Podman inside it
topic::podman::machine::provider      # VM provider: applehv (macOS), Hyper-V/WSL2 (Windows), QEMU; 5.x uses native hypervisors by default
topic::podman::machine::rootful-flag  # `podman machine set --rootful`: switch the VM's default connection between rootless and rootful
topic::podman::machine::volume-mount  # host directories are shared into the VM (virtiofs/9p); only mounted paths are visible to containers
topic::podman::machine::ssh           # `podman machine ssh`: shell into the VM to inspect the actual Linux container host
topic::podman::machine::vs-desktop    # Podman Desktop: optional GUI; `podman machine` is the underlying CLI-managed VM either way
```

---

## Compose and Ecosystem

```
topic::podman::compose::socket        # `podman system service` exposes a Docker-compatible API socket; point docker-compose's DOCKER_HOST at it to run unmodified
topic::podman::compose::podman-compose # podman-compose: a separate Python tool reimplementing Compose; less complete than docker-compose-over-the-socket
topic::podman::compose::native        # `podman compose`: thin wrapper that delegates to an installed Compose provider (docker-compose or podman-compose)
topic::podman::eco::buildah           # Buildah: build OCI images without a Dockerfile or daemon; finer control of layers and mounts than `podman build`
topic::podman::eco::skopeo           # Skopeo: copy/inspect/sign images between registries and local stores without pulling into a container store
topic::podman::eco::skopeo-copy       # `skopeo copy docker://src oci-archive:out.tar`: move images across transports (registry, docker-archive, oci, dir)
topic::podman::eco::skopeo-inspect    # `skopeo inspect docker://image`: read tags/labels/digest from a remote registry without downloading the image
topic::podman::eco::crun-runc         # crun vs runc: both OCI runtimes; crun is the Podman default for speed and clean cgroups-v2/rootless support
```

---

## Registry

```
topic::podman::registry::login        # `podman login registry`: stores creds in ${XDG_RUNTIME_DIR}/containers/auth.json (not ~/.docker/config.json by default)
topic::podman::registry::push-pull    # `podman push` / `podman pull`: OCI images; interoperable with Docker Hub, Quay, GHCR, ECR
topic::podman::registry::registries-conf # registries.conf: configured registries, search order, short-name aliases, and insecure/blocked registries
topic::podman::registry::insecure     # mark a registry insecure (HTTP/self-signed) in registries.conf [[registry]] insecure=true — avoid in production
topic::podman::registry::mirror       # registry mirrors and `location`/`mirror` blocks: pull-through caches and air-gapped mirroring
topic::podman::registry::sigstore     # image signing/verification via sigstore (cosign) policies in policy.json — enforce trusted sources
topic::podman::registry::quay         # Quay.io: Red Hat's registry, common in the Podman ecosystem; supports robot accounts and signing
```

---

## Security

```
topic::podman::security::rootless     # rootless is the headline security win: a container breakout lands as your unprivileged user, not host root
topic::podman::security::no-socket    # no always-on root socket: removes the `/var/run/docker.sock`-as-root privilege-escalation path Docker has
topic::podman::security::userns-keep  # `--userns=keep-id`: map your host UID into the container so bind-mounted files keep correct ownership
topic::podman::security::capabilities # `--cap-add`/`--cap-drop`: rootless starts with a reduced capability set; some caps simply cannot be added without root
topic::podman::security::seccomp      # default seccomp profile filters dangerous syscalls; `--security-opt seccomp=profile.json` to customize
topic::podman::security::selinux      # SELinux confinement (container_t); `:z`/`:Z` volume relabels and `--security-opt label=disable` escape hatch
topic::podman::security::secrets      # `podman secret create/ls`; `--secret` mounts at /run/secrets — not baked into the image or visible in `inspect`
topic::podman::security::read-only    # `--read-only` root fs + `--tmpfs` for writable paths: immutable-container hardening pattern
topic::podman::security::no-new-privs # `--security-opt no-new-privileges`: block setuid binaries from gaining privileges inside the container
```

---

## Docker Compatibility and Migration

```
topic::podman::compat::alias          # `alias docker=podman`: most Docker commands work unchanged; the CLI is intentionally argument-compatible
topic::podman::compat::socket-api     # `podman system service --time=0`: emulate the Docker API so docker-compose, Testcontainers, and SDKs work against Podman
topic::podman::compat::testcontainers # Testcontainers + Podman: set DOCKER_HOST to the Podman socket and ryuk privileged settings; common CI migration step
topic::podman::compat::differences    # key gaps: no Swarm, different default network/DNS, rootless port/cap limits, no build cache mounts identical to BuildKit
topic::podman::compat::restart-vs-systemd # Docker relies on the daemon for `--restart=always`; Podman needs systemd/Quadlet because there is no daemon at boot
topic::podman::compat::compose-path   # migrating Compose: easiest path is docker-compose against the Podman socket; podman-compose for daemonless but partial support
topic::podman::compat::dockerfile     # Dockerfiles build unchanged; `Containerfile` is just the preferred filename — no syntax differences
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Podman

Podman decks lean on `bloom::remember` (what's the rootless default network?)
and rarely reach `bloom::apply` (write a Quadlet `.container` unit that runs a
rootless service, publishes a port, and survives reboot via linger) or
`bloom::analyze` (a rootless container can't bind port 80 and a bind-mounted
file shows as owned by `nobody` — explain both from the user-namespace
mapping). Because Podman shares Docker's CLI, the real learning is in the
**divergences**: daemonless/rootless consequences, pods, systemd-as-supervisor,
and Kubernetes YAML — not the `run`/`build` verbs already known from Docker.

| Level               | Example card type                                                                                                                            |
|---------------------|----------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What is the default OCI runtime Podman uses, and what replaced CNI for networking in Podman 4?                                               |
| `bloom::understand` | Why does `--restart=always` not start a container at boot under Podman the way it does under Docker?                                         |
| `bloom::apply`      | Write a Quadlet `.container` unit for a rootless web service that publishes 8080, mounts a named volume, and starts on boot via linger       |
| `bloom::analyze`    | A rootless container cannot bind port 443 and bind-mounted files appear owned by `nobody`. Explain both using the subuid/userns mapping      |
| `bloom::evaluate`   | A team wants daemonless containers managed by systemd on RHEL. Evaluate Quadlet vs `podman generate systemd` vs Docker Compose for this case |

The `bloom::apply` gap is sharpest across `systemd::*`, `pods::*`, and
`kube::*` — these have no Docker equivalent, so there's no transferable muscle
memory. The `bloom::analyze` gap peaks in `rootless::*` and `net::*` — reasoning
from the user-namespace and userspace-networking model to a concrete symptom is
the skill that separates Podman users from Docker users who merely aliased the
binary.
