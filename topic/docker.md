# Docker Tag Taxonomy

Tag taxonomy for Docker, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::docker` — all Docker knowledge lives under this single root.
Search with `tag:topic::docker*` to find every card in the ecosystem.

**Scope:** Docker as a container engine and toolchain: the container model and union filesystems, installing and
configuring the engine, writing and building images, running and managing containers, networking, storage, Docker
Compose, registries, container security, the runtime underneath (containerd, runc, BuildKit), Swarm mode, and the
Mirantis enterprise platform around the engine (MKE, formerly UCP, and MSR, formerly DTR). Kubernetes orchestration
lives in `kubernetes.md`; the daemonless alternative lives in `podman.md`.

**Version:** Docker Engine 29 (containerd image store by default on new installations), MKE 3.8 (the line that runs
Swarm; MKE 4 is Kubernetes only), and MSR 3.1 (the DTR line; MSR 4 is built on Harbor). Checked 2026-12-12 against
docs.docker.com and docs.mirantis.com.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Images and networking each justify a third level; CLI commands stay at two.

**Related files:**

- `aws.md` — `topic::aws::containers::*` ECR, ECS, Fargate
- `kubernetes.md` — `topic::k8s::*` owns Pods, Services, ConfigMaps, Secrets, and persistent volumes, on MKE as well,
  and image signing with cosign (`k8s::security::image-security`); this file owns Swarm's own services, configs, and
  secrets
- `linux.md` — `topic::linux::cont::*` owns the engine-neutral kernel and spec layer (namespaces, cgroups, OCI image
  and runtime specs); this file keeps how Docker uses them (architecture, storage drivers, runtime)
- `ollama.md` — `topic::ollama::install::docker*` owns the `ollama/ollama` image and its GPU run recipes; this file
  keeps volumes, port mapping, and container mechanics in general
- `colima.md` — `topic::colima::*` owns the VM that runs the daemon on a Mac and the context, socket, and mounts Colima
  sets up; this file keeps the `docker` CLI, `daemon.json` options, and `docker context` in general

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Installation and Configuration](#installation-and-configuration)
- [Images](#images)
- [Containers](#containers)
- [Networking](#networking)
- [Storage and Volumes](#storage-and-volumes)
- [Docker Compose](#docker-compose)
- [Registry](#registry)
- [Security](#security)
- [Runtime and Internals](#runtime-and-internals)
- [Swarm Mode](#swarm-mode)
- [Enterprise Platform (MKE and MSR)](#enterprise-platform-mke-and-msr)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

```
topic::docker::concepts::architecture  # Docker daemon, client, REST API, containerd, runc separation
topic::docker::concepts::lifecycle     # image → container → running → stopped → removed
topic::docker::concepts::union-fs      # overlay filesystem, layer stacking, copy-on-write
```

---

## Installation and Configuration

```
topic::docker::install::requirements    # sizing a host: supported distributions, 64-bit kernel and cgroups, CPU, memory, and disk for /var/lib/docker
topic::docker::install::engine          # installing the engine: apt/dnf repository, docker-ce, docker-ce-cli, containerd.io, convenience script, Docker Desktop, pinning a version
topic::docker::install::post-install    # starting on boot (systemctl enable docker containerd), the docker group and why it equals root, docker run hello-world
topic::docker::install::troubleshooting # a daemon that won't start: journalctl -u docker, dockerd --debug, docker info, daemon.json vs flag conflicts, socket permission denied
topic::docker::install::upgrade         # upgrading and uninstalling the engine, live-restore, what happens to /var/lib/docker
```

---

## Images

```
topic::docker::images::dockerfile      # FROM, RUN, COPY, ADD, CMD, ENTRYPOINT, ENV, ARG, EXPOSE, WORKDIR, VOLUME, USER, LABEL, ONBUILD, SHELL
topic::docker::images::layers          # layer caching, cache invalidation order, layer reuse
topic::docker::images::build           # docker build, -t, --build-arg, build context, .dockerignore
topic::docker::images::multistage      # multi-stage builds: builder stage, --from, minimizing final image
topic::docker::images::cmd-entrypoint  # CMD vs ENTRYPOINT: exec vs shell form, override rules, combination
topic::docker::images::best-practices  # minimal base, non-root user, pin versions, one process per container
topic::docker::images::inspect         # docker inspect, docker history, docker image ls, image digest
topic::docker::images::size            # reducing size: alpine, distroless, multi-stage, layer squashing
topic::docker::images::filter-format   # reporting attributes: --filter (dangling, label, since, reference), --format Go templates, docker image ls --digests
topic::docker::images::prune           # deleting images: docker rmi, image prune and -a, dangling vs unused, docker system df, docker system prune
topic::docker::images::save-load       # docker save/load (image with layers) vs export/import (container filesystem), flattening an image to a single layer
topic::docker::images::commit          # docker commit: an image from a changed container, --change, why a Dockerfile is preferred
topic::docker::images::multi-platform  # docker buildx, --platform linux/amd64,linux/arm64, manifest lists, QEMU vs native builders
```

---

## Containers

```
topic::docker::containers::run         # docker run flags: -d, -p, -v, -e, --name, --rm, --network
topic::docker::containers::lifecycle   # create/start/stop/kill/pause/unpause/restart/remove
topic::docker::containers::exec        # docker exec -it, entering running containers, debugging
topic::docker::containers::logs        # docker logs, --follow, --tail, --since, log driver config
topic::docker::containers::inspect     # docker inspect container, state, mounts, network settings
topic::docker::containers::resources   # --memory, --cpus, --pids-limit, OOM killer behavior
topic::docker::containers::copy        # docker cp, copying files in/out of running containers
topic::docker::containers::restart-policy # --restart no, on-failure[:max], always, unless-stopped: behavior after a manual stop and a daemon restart
topic::docker::containers::healthcheck # HEALTHCHECK and --health-cmd, interval, timeout, retries, start period; starting/healthy/unhealthy states
topic::docker::containers::monitoring  # docker stats, docker top, docker events, docker port, docker diff
```

---

## Networking

```
topic::docker::networking::drivers     # bridge, host, none, overlay, macvlan — when to use each
topic::docker::networking::bridge      # default bridge vs user-defined bridge, DNS resolution in user bridge
topic::docker::networking::host        # host networking, no isolation, port conflict implications
topic::docker::networking::overlay     # overlay network, Swarm mode requirement, VXLAN encapsulation
topic::docker::networking::port-mapping # -p hostPort:containerPort, -P, EXPOSE vs -p, 0.0.0.0 binding, docker port to find the published IP and port
topic::docker::networking::dns         # embedded DNS server (127.0.0.11), container name resolution, external DNS: --dns and the dns key of daemon.json
topic::docker::networking::compose     # Compose-created networks, service name as hostname
topic::docker::networking::cnm         # Container Network Model: sandbox, endpoint, network; libnetwork; network drivers and IPAM drivers; vs CNI
topic::docker::networking::macvlan     # macvlan and ipvlan: a container with its own address on the physical network, parent interface, reaching legacy systems
topic::docker::networking::publish-modes # publishing a Swarm service: ingress mode (routing mesh on every node) vs mode=host, ports 2377, 7946, 4789
topic::docker::networking::ipam        # docker network create --subnet, --gateway, --ip-range, default-address-pools, overlapping subnets
topic::docker::networking::troubleshooting # containers that can't connect: container and engine logs, docker network inspect, netshoot in the container's namespace, iptables rules
```

---

## Storage and Volumes

```
topic::docker::storage::volumes        # named volumes, docker volume create/ls/inspect/rm
topic::docker::storage::bind-mounts    # bind mount, host path, -v vs --mount syntax
topic::docker::storage::tmpfs          # tmpfs mount, in-memory only, use cases (secrets, scratch)
topic::docker::storage::volume-drivers # volume plugins, NFS volumes, cloud storage drivers; sharing storage across the nodes of a cluster
topic::docker::storage::vs-bind        # volume vs bind mount: portability, permissions, use case guide
topic::docker::storage::drivers        # storage (graph) drivers: containerd overlayfs snapshotter, overlay2, btrfs, zfs, vfs; choosing one per distribution, docker info
topic::docker::storage::devicemapper   # devicemapper, removed in Engine 25: loop-lvm vs direct-lvm, dm.thinpooldev, block-level copy-on-write vs overlay2
topic::docker::storage::layers-on-disk # where layers live: /var/lib/docker/overlay2 (diff, merged, work, lower), /var/lib/containerd, the container's writable layer
topic::docker::storage::object-vs-block # object vs block vs file storage: access pattern, consistency, which one backs a registry, a database, or a shared volume
topic::docker::storage::backup         # backing up and migrating a volume: a helper container with --volumes-from or -v and tar, docker volume prune
```

---

## Docker Compose

```
topic::docker::compose::basics         # compose.yaml structure: services, networks, volumes, configs, secrets; the top-level version key is obsolete
topic::docker::compose::services       # image, build, ports, environment, depends_on, restart
topic::docker::compose::depends-on     # depends_on, healthcheck condition, service_healthy
topic::docker::compose::networking     # default network, named networks, external networks
topic::docker::compose::commands       # up, down, build, ps, logs, exec, run, pull, stop
topic::docker::compose::profiles       # profiles, --profile flag, conditional service start
topic::docker::compose::override       # docker-compose.override.yml, -f flag, config merging
topic::docker::compose::env            # .env file, variable substitution, env_file key
```

---

## Registry

```
topic::docker::registry::basics        # Docker Hub, image naming: registry/namespace/repo:tag
topic::docker::registry::push-pull     # docker push/pull, login, credential helpers
topic::docker::registry::private       # running private registry, auth config, TLS requirements
topic::docker::registry::tags          # tagging strategy, :latest pitfall, semantic versioning, digest pinning
topic::docker::registry::content-trust # Docker Content Trust: DOCKER_CONTENT_TRUST=1, docker trust sign/inspect, Notary v1 keys (root, targets); being retired, notary.docker.io shutdown set for 2026-12-08
topic::docker::registry::search        # docker search, --filter is-official/stars, --limit, the registry HTTP API: /v2/_catalog, tags/list
topic::docker::registry::delete        # deleting from a registry: manifest by digest, REGISTRY_STORAGE_DELETE_ENABLED, registry garbage-collect
topic::docker::registry::certificates  # trusting a registry: /etc/docker/certs.d/<host:port>/ca.crt, client.cert and client.key, insecure-registries
topic::docker::registry::mirror        # pull-through cache: registry-mirrors in daemon.json, proxy.remoteurl, Docker Hub rate limits
```

---

## Security

```
topic::docker::security::non-root      # USER instruction, running as non-root, UID/GID mapping
topic::docker::security::capabilities  # Linux capabilities, --cap-add, --cap-drop, CAP_NET_ADMIN
topic::docker::security::seccomp       # seccomp profiles, default profile, custom JSON profiles
topic::docker::security::apparmor      # AppArmor profiles, --security-opt apparmor flag
topic::docker::security::secrets       # Docker Swarm secrets vs env vars, tmpfs mount, secret file
topic::docker::security::scanning      # docker scout, Trivy, image vulnerability scanning workflow
topic::docker::security::socket        # Docker socket (/var/run/docker.sock) as privilege escalation risk
topic::docker::security::rootless      # rootless Docker, user namespace remapping, limitations
topic::docker::security::engine-defaults # what a container gets by default: namespaces, reduced capabilities, default seccomp and docker-default AppArmor profiles; --privileged removes them
topic::docker::security::daemon-tls    # remote access to the daemon: --tlsverify, port 2376, CA plus server and client certificates, DOCKER_HOST, ssh:// instead
topic::docker::security::build-secrets # secrets at build time: RUN --mount=type=secret, --mount=type=ssh, why ARG and ENV leak through docker history
```

---

## Runtime and Internals

```
topic::docker::runtime::containerd     # containerd as container runtime, snapshotter, CRI integration
topic::docker::runtime::runc           # runc, OCI runtime, spawning the container process
topic::docker::runtime::buildkit       # BuildKit, parallel builds, cache mounts, --mount=type=cache
topic::docker::runtime::context        # docker context, remote Docker daemons, switching contexts
topic::docker::runtime::daemon-config  # /etc/docker/daemon.json: log driver, storage driver, DNS, proxies
topic::docker::runtime::swarm          # Swarm mode as a part of the engine: SwarmKit inside dockerd, docker info, vs Kubernetes; using it is docker::swarm::*
topic::docker::runtime::logging-drivers # json-file, local, journald, syslog, fluentd, splunk, awslogs; log-driver and log-opts (max-size, max-file), blocking vs non-blocking, docker logs support
topic::docker::runtime::namespaces-cgroups # how the engine uses them: --pid, --ipc, --uts, --userns, --cgroupns, userns-remap, systemd vs cgroupfs cgroup driver
```

---

## Swarm Mode

```
topic::docker::swarm::setup           # docker swarm init --advertise-addr, join, join-token worker/manager and --rotate, leave
topic::docker::swarm::nodes           # docker node ls/inspect/ps/promote/demote/rm, availability active/pause/drain, manager vs worker
topic::docker::swarm::quorum          # Raft among managers: majority (N/2+1), odd numbers, 3 tolerate 1 and 5 tolerate 2, losing quorum, --force-new-cluster
topic::docker::swarm::services        # docker service create/ls/ps/inspect/update/rm; service vs task vs container, desired state, docker run vs docker service create
topic::docker::swarm::modes           # replicated vs global services, replicated-job and global-job, when a service needs one task per node
topic::docker::swarm::scaling         # docker service scale, --replicas, how tasks are spread and rescheduled after a node failure
topic::docker::swarm::placement       # node labels and --constraint, --placement-pref spread, --replicas-max-per-node, --reserve-cpu and --reserve-memory
topic::docker::swarm::updates         # rolling updates: --update-parallelism, --update-delay, --update-order, --update-failure-action, docker service rollback
topic::docker::swarm::stacks          # docker stack deploy -c compose.yaml, stack ls/ps/services/rm, the deploy key, options Compose honors and a stack ignores
topic::docker::swarm::templates       # Go templates in docker service create: {{.Node.Hostname}}, {{.Service.Name}}, {{.Task.Slot}} in --hostname, --mount, --env
topic::docker::swarm::networking      # overlay networks for services, --attachable, --opt encrypted, VIP vs dnsrr endpoint mode, adding a network to a running service
topic::docker::swarm::storage         # --mount in a service: local volumes are per node, NFS and volume plugins for tasks that move, bind mounts and missing paths
topic::docker::swarm::configs         # docker config create, --config source/target/mode, rotating a config, config vs secret
topic::docker::swarm::security        # mutual TLS between nodes by default, node certificates and --cert-expiry, docker swarm ca --rotate, external CA, encrypted Raft log
topic::docker::swarm::autolock        # docker swarm init/update --autolock, docker swarm unlock, unlock-key --rotate, what restarting a locked manager needs
topic::docker::swarm::backup          # backing up /var/lib/docker/swarm with the engine stopped on one manager, restoring with --force-new-cluster, the unlock key
topic::docker::swarm::troubleshooting # a service that won't deploy: docker service ps --no-trunc, pending tasks, unmet constraints, image or registry auth (--with-registry-auth), service logs
```

---

## Enterprise Platform (MKE and MSR)

Mirantis Kubernetes Engine was Docker Universal Control Plane (UCP), and Mirantis Secure Registry was Docker Trusted
Registry (DTR). The old names are still in use, so the comments give both.

```
topic::docker::enterprise::mke               # MKE (UCP): what it adds to the engine, web UI and API, managers vs workers, Swarm and Kubernetes orchestrators on one cluster
topic::docker::enterprise::install           # installing the engine (MCR), MKE, and MSR on premises or on AWS: Launchpad, the ucp install container, sizing managers and workers
topic::docker::enterprise::high-availability # HA: 3 or 5 managers across availability zones, 3 MSR (DTR) replicas, the load balancers in front, node failures tolerated
topic::docker::enterprise::ports             # traffic between engine, MKE, and MSR: 443, 2376, 2377, 4789, 6443, 7946, 12376-12392, 10250
topic::docker::enterprise::users-teams       # users, organizations, and teams in MKE, administrators, resetting a password
topic::docker::enterprise::rbac              # MKE access control: a grant joins a subject, a role, and a collection or namespace; None, View Only, Restricted Control, Scheduler, Full Control
topic::docker::enterprise::ldap              # LDAP/Active Directory integration: reader DN, user and group search, team sync, just-in-time provisioning
topic::docker::enterprise::client-bundle     # client bundle: user certificates and env.sh for docker and kubectl against MKE, downloading and revoking one
topic::docker::enterprise::certificates      # external certificates for MKE and MSR: SANs, ca.pem/cert.pem/key.pem, making the engine and MKE trust the registry's CA
topic::docker::enterprise::layer7-routing    # Interlock: HTTP/HTTPS routing by host name for Swarm services, com.docker.lb.hosts and com.docker.lb.port labels, NGINX or HAProxy extension
topic::docker::enterprise::msr               # MSR (DTR): repositories and permissions, storage backends, tag immutability, promotion and mirroring policies, webhooks
topic::docker::enterprise::msr-scanning      # image scanning in MSR: vulnerability database, scan on push, reading and overriding results, running only signed images
topic::docker::enterprise::msr-cleanup       # freeing registry space: tag pruning policies, garbage collection schedule, why deleting a tag frees nothing by itself
topic::docker::enterprise::backup            # backing up in order: Swarm, MKE (the ucp backup command), MSR metadata, and MSR image storage separately; restoring
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Docker

Docker decks cluster around `bloom::remember` (what does `-d` flag do) and almost
never reach `bloom::apply` (write a multi-stage Dockerfile that reduces a Spring Boot
image from 800MB to under 200MB) or `bloom::analyze` (explain why this container can
reach the internet but not the database container).

| Level               | Example card type                                                                                             |
|---------------------|---------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What is the difference between CMD and ENTRYPOINT?                                                            |
| `bloom::understand` | Why does changing a `RUN` instruction early in a Dockerfile invalidate all subsequent layer cache?            |
| `bloom::apply`      | Write a multi-stage Dockerfile for a Java app that produces a minimal runtime image                           |
| `bloom::analyze`    | Two containers on the default bridge cannot reach each other by name. Explain why and how to fix it           |
| `bloom::evaluate`   | Should this data use a bind mount or a named volume? Justify the tradeoff for a dev vs production environment |
