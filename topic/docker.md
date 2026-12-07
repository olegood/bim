# Docker Tag Taxonomy

Tag taxonomy for Docker, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::docker` — all Docker knowledge lives under this single root.
Search with `tag:topic::docker*` to find every card in the ecosystem.

**Scope:** Docker as a container engine and toolchain: the container model and union filesystems, writing and
building images, running and managing containers, networking, storage, Docker Compose, registries, container
security, and the runtime underneath (containerd, runc, BuildKit). Orchestration lives in `kubernetes.md`; the
daemonless alternative lives in `podman.md`.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Images and networking each justify a third level; CLI commands stay at two.

**Related files:**

- `aws.md` — `topic::aws::containers::*` ECR, ECS, Fargate
- `linux.md` — `topic::linux::cont::*` owns the engine-neutral kernel and spec layer (namespaces, cgroups, OCI image
  and runtime specs); this file keeps how Docker uses them (architecture, storage drivers, runtime)
- `ollama.md` — `topic::ollama::install::docker*` owns the `ollama/ollama` image and its GPU run recipes; this file
  keeps volumes, port mapping, and container mechanics in general

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Images](#images)
- [Containers](#containers)
- [Networking](#networking)
- [Storage and Volumes](#storage-and-volumes)
- [Docker Compose](#docker-compose)
- [Registry](#registry)
- [Security](#security)
- [Runtime and Internals](#runtime-and-internals)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

```
topic::docker::concepts::architecture  # Docker daemon, client, REST API, containerd, runc separation
topic::docker::concepts::lifecycle     # image → container → running → stopped → removed
topic::docker::concepts::union-fs      # overlay filesystem, layer stacking, copy-on-write
```

---

## Images

```
topic::docker::images::dockerfile      # FROM, RUN, COPY, ADD, CMD, ENTRYPOINT, ENV, ARG, EXPOSE, WORKDIR
topic::docker::images::layers          # layer caching, cache invalidation order, layer reuse
topic::docker::images::build           # docker build, -t, --build-arg, build context, .dockerignore
topic::docker::images::multistage      # multi-stage builds: builder stage, --from, minimizing final image
topic::docker::images::cmd-entrypoint  # CMD vs ENTRYPOINT: exec vs shell form, override rules, combination
topic::docker::images::best-practices  # minimal base, non-root user, pin versions, one process per container
topic::docker::images::inspect         # docker inspect, docker history, docker image ls, image digest
topic::docker::images::size            # reducing size: alpine, distroless, multi-stage, layer squashing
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
```

---

## Networking

```
topic::docker::networking::drivers     # bridge, host, none, overlay, macvlan — when to use each
topic::docker::networking::bridge      # default bridge vs user-defined bridge, DNS resolution in user bridge
topic::docker::networking::host        # host networking, no isolation, port conflict implications
topic::docker::networking::overlay     # overlay network, Swarm mode requirement, VXLAN encapsulation
topic::docker::networking::port-mapping # -p hostPort:containerPort, EXPOSE vs -p, 0.0.0.0 binding
topic::docker::networking::dns         # embedded DNS server (127.0.0.11), container name resolution
topic::docker::networking::compose     # Compose-created networks, service name as hostname
```

---

## Storage and Volumes

```
topic::docker::storage::volumes        # named volumes, docker volume create/ls/inspect/rm
topic::docker::storage::bind-mounts    # bind mount, host path, -v vs --mount syntax
topic::docker::storage::tmpfs          # tmpfs mount, in-memory only, use cases (secrets, scratch)
topic::docker::storage::volume-drivers # volume plugins, NFS volumes, cloud storage drivers
topic::docker::storage::vs-bind        # volume vs bind mount: portability, permissions, use case guide
```

---

## Docker Compose

```
topic::docker::compose::basics         # compose file structure: version, services, networks, volumes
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
topic::docker::registry::content-trust # Docker Content Trust, Notary, signing and verifying images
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
```

---

## Runtime and Internals

```
topic::docker::runtime::containerd     # containerd as container runtime, snapshotter, CRI integration
topic::docker::runtime::runc           # runc, OCI runtime, spawning the container process
topic::docker::runtime::buildkit       # BuildKit, parallel builds, cache mounts, --mount=type=cache
topic::docker::runtime::context        # docker context, remote Docker daemons, switching contexts
topic::docker::runtime::daemon-config  # /etc/docker/daemon.json: log driver, storage driver, DNS, proxies
topic::docker::runtime::swarm          # Swarm mode, services, stacks, manager/worker, rolling update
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
