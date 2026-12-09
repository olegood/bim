# Kubernetes Tag Taxonomy

Tag taxonomy for Kubernetes, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::k8s` — all Kubernetes knowledge lives under this single root.
Search with `tag:topic::k8s*` to find every card in the ecosystem.

**Scope:** Kubernetes itself: architecture, the core API objects, configuration, networking, storage,
scheduling, cluster administration, security, observability, extension points, Kustomize, and the cloud
native ecosystem around it. Deep dives into neighboring tools live in their own files (see Related files);
this file holds only the Kubernetes-side view of them.

**Version:** Kubernetes v1.37, the version the CKAD, CKA, and CKS exam environments run (checked 2026-12-03
against the [CNCF curriculum](https://github.com/cncf/curriculum)).

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Networking, security, and storage each justify a third level throughout.

**Related files:**

- `helm.md` — `topic::helm::*` owns all Helm leaves; this file defines no `topic::k8s::helm::*`
- `kubeadm.md` — `topic::kubeadm::*` owns cluster bootstrap and upgrade depth behind `admin::install` and `admin::upgrade`
- `etcd.md` — `topic::etcd::*` owns etcd and `etcdctl` depth behind `arch::etcd` and `admin::etcd`
- `argocd.md` — `topic::argocd::*` owns the GitOps depth behind `cncf::gitops`
- `docker.md` — `topic::docker::*` owns container images and image builds
- `istio.md` — `topic::istio::*` owns service mesh depth behind `cncf::service-mesh`
- `aws.md` — `topic::aws::containers::*` EKS, ECR, Fargate integration
- `linux.md` — `topic::linux::proxy::*` Nginx Ingress Controller, Envoy as sidecar
- `observability.md` — `topic::obs::*` owns Prometheus, Grafana, and OpenTelemetry (including `obs::otel::k8s::*`)
  behind `observability::tracing` and `cncf::observability`; this file keeps the `kubectl`-level observability

---

## Table of Contents

- [Architecture and Core Concepts](#architecture-and-core-concepts)
- [Workloads](#workloads)
- [Configuration](#configuration)
- [Networking](#networking)
- [Storage](#storage)
- [Scheduling](#scheduling)
- [Cluster Administration](#cluster-administration)
- [Security](#security)
- [Observability](#observability)
- [Extending Kubernetes](#extending-kubernetes)
- [Package Management](#package-management)
- [Cloud Native Ecosystem](#cloud-native-ecosystem)
- [Bloom's Guidance](#blooms-guidance)

---

## Architecture and Core Concepts

```
topic::k8s::arch::control-plane       # API server, etcd, scheduler, controller-manager — roles and interactions
topic::k8s::arch::node                # kubelet, kube-proxy, container runtime — node components
topic::k8s::arch::api-server          # REST API, admission chain, watch mechanism, aggregation layer
topic::k8s::arch::etcd                # key-value store, quorum, backup/restore, etcdctl
topic::k8s::arch::scheduler           # default scheduler, scheduling cycle, filter/score phases
topic::k8s::arch::controller-manager  # reconciliation loop, controller pattern, informers/listers
topic::k8s::arch::cloud-controller    # CCM, cloud provider integration, node/route/service controllers
topic::k8s::arch::objects             # desired state, spec vs status, metadata, labels, annotations
topic::k8s::arch::labels              # labels and selectors: equality vs set-based selectors, kubectl -l, label vs annotation
topic::k8s::arch::namespaces          # namespace isolation, default/kube-system/kube-public, resource scoping
topic::k8s::arch::context             # kubeconfig, contexts, clusters, users, kubectl config
topic::k8s::arch::api-deprecations    # API versions (alpha/beta/GA), deprecation policy, removed APIs, kubectl convert, kubectl api-resources
topic::k8s::arch::extension-interfaces # pluggable interfaces: CRI (containerd, CRI-O), CNI (network), CSI (storage)
topic::k8s::arch::limits              # scalability limits: 110 pods per node, 5,000 nodes, 150,000 pods, 300,000 containers
```

---

## Workloads

```
topic::k8s::workloads::pod            # pod spec, containers, init containers, sidecar containers
topic::k8s::workloads::pod::lifecycle # pending/running/succeeded/failed/unknown, restart policy
topic::k8s::workloads::pod::probes    # liveness, readiness, startup probes — httpGet/exec/tcpSocket
topic::k8s::workloads::pod::resources # requests vs limits, CPU/memory units, QoS classes
topic::k8s::workloads::pod::security  # securityContext, runAsUser, readOnlyRootFilesystem, capabilities
topic::k8s::workloads::pod::multi-container # multi-container patterns: init, sidecar (restartPolicy: Always init container), ambassador, adapter
topic::k8s::workloads::deployment     # Deployment, rollout, rollback, strategy: RollingUpdate vs Recreate
topic::k8s::workloads::deployment::scaling # replicas, HPA, manual scale, kubectl rollout
topic::k8s::workloads::deployment::strategies # blue/green and canary with plain primitives: two Deployments, label switch on the Service, replica ratios
topic::k8s::workloads::replicaset     # ReplicaSet, selector matching, relationship to Deployment
topic::k8s::workloads::statefulset    # StatefulSet, stable network IDs, ordered pod management, headless service
topic::k8s::workloads::daemonset      # DaemonSet, node-local agents, tolerations for system daemons
topic::k8s::workloads::job            # Job, completions, parallelism, backoffLimit, ttlSecondsAfterFinished
topic::k8s::workloads::cronjob        # CronJob, schedule syntax, concurrencyPolicy, startingDeadlineSeconds
topic::k8s::workloads::hpa            # HorizontalPodAutoscaler, metrics-server, CPU/memory/custom metrics
topic::k8s::workloads::vpa            # VerticalPodAutoscaler, update modes, Off/Auto/Recreate
```

---

## Configuration

```
topic::k8s::config::configmap         # ConfigMap: envFrom, env.valueFrom, volume mount, immutable
topic::k8s::config::secret            # Secret types, base64 encoding, envFrom, volume mount, immutable
topic::k8s::config::secret::types     # Opaque, kubernetes.io/tls, kubernetes.io/dockerconfigjson, service-account-token
topic::k8s::config::env               # env, envFrom, fieldRef (downward API), resourceFieldRef
topic::k8s::config::downward-api      # Downward API: pod name/namespace/IP/labels via env or volume
topic::k8s::config::resource-quota    # ResourceQuota: CPU/memory/object count limits per namespace
topic::k8s::config::limit-range       # LimitRange: default requests/limits, min/max per container/pod
```

---

## Networking

```
topic::k8s::network::pod-networking   # pod-to-pod communication, flat network model, CNI contract
topic::k8s::network::cni              # CNI plugins: Calico, Flannel, Cilium — what each provides
topic::k8s::network::service          # Service types: ClusterIP, NodePort, LoadBalancer, ExternalName
topic::k8s::network::service::dns     # CoreDNS, svc.cluster.local, pod DNS, ndots, search domains
topic::k8s::network::service::headless # headless Service, clusterIP: None, direct pod addressing
topic::k8s::network::endpoints        # Endpoints / EndpointSlices, kube-proxy, iptables vs IPVS
topic::k8s::network::kube-proxy       # kube-proxy: per-node Service routing, iptables / IPVS / nftables modes, DaemonSet
topic::k8s::network::ingress          # Ingress resource, IngressClass, path rules, TLS termination
topic::k8s::network::ingress::controllers # nginx, traefik, contour — ingress controller install and config
topic::k8s::network::network-policy   # NetworkPolicy, pod/namespace selectors, ingress/egress rules, default deny
topic::k8s::network::network-policy::patterns # deny-all baseline, allow-same-namespace, allow-specific-port patterns
topic::k8s::network::gateway-api      # Gateway API, GatewayClass, HTTPRoute — next-gen ingress model
topic::k8s::network::dns              # CoreDNS config, stubDomains, upstream nameservers, custom zones
```

---

## Storage

```
topic::k8s::storage::volumes          # emptyDir, hostPath, configMap/secret as volume, downwardAPI volume
topic::k8s::storage::pv               # PersistentVolume, capacity, accessModes (RWO/ROX/RWX/RWOP), reclaimPolicy
topic::k8s::storage::pvc              # PersistentVolumeClaim, storageClassName, static vs dynamic provisioning
topic::k8s::storage::storageclass     # StorageClass, provisioner, parameters, reclaimPolicy, volumeBindingMode
topic::k8s::storage::dynamic          # dynamic provisioning flow: PVC → StorageClass → provisioner → PV
topic::k8s::storage::csi              # CSI driver architecture, node/controller plugins, CSI migration
topic::k8s::storage::statefulset-pvcs # volumeClaimTemplates, per-pod PVC lifecycle, manual cleanup
```

---

## Scheduling

```
topic::k8s::scheduling::node-selector # nodeSelector, node labels, simple scheduling constraint
topic::k8s::scheduling::affinity      # nodeAffinity, podAffinity, podAntiAffinity — required vs preferred
topic::k8s::scheduling::node-affinity # nodeAffinity rules: requiredDuringScheduling vs preferredDuringScheduling, operators In/NotIn/Exists
topic::k8s::scheduling::taints        # taint effects: NoSchedule, PreferNoSchedule, NoExecute
topic::k8s::scheduling::tolerations   # toleration matching: key/operator/value/effect/tolerationSeconds
topic::k8s::scheduling::priority      # PriorityClass, preemption, system-cluster-critical
topic::k8s::scheduling::topology      # topologySpreadConstraints, maxSkew, whenUnsatisfiable
topic::k8s::scheduling::manual        # nodeName, static pods, DaemonSet scheduling bypass
topic::k8s::scheduling::resource-fit  # requests-based bin-packing, overcommit, scheduler extender
```

---

## Cluster Administration

```
topic::k8s::admin::install            # kubeadm init/join, control plane bootstrap, certificate generation
topic::k8s::admin::upgrade            # kubeadm upgrade plan/apply, node drain/uncordon, version skew policy
topic::k8s::admin::etcd               # etcd backup (etcdctl snapshot save), restore procedure, member management
topic::k8s::admin::kubeconfig         # kubeconfig file, merging configs, service account kubeconfig
topic::k8s::admin::nodes              # kubectl drain, cordon, uncordon, node conditions, node lifecycle
topic::k8s::admin::certificates       # PKI structure, kubeadm certs, certificate renewal, CA rotation
topic::k8s::admin::high-availability  # stacked vs external etcd, load balancer for API server, HA kubeadm
topic::k8s::admin::troubleshooting    # kubectl describe/logs/events, CrashLoopBackOff, ImagePullBackOff
topic::k8s::admin::troubleshooting::cluster # broken API server, etcd failure, kubelet not starting, CNI issues
topic::k8s::admin::resource-mgmt     # kubectl top, metrics-server, resource pressure, eviction
```

---

## Security

```
topic::k8s::security::rbac            # Role, ClusterRole, RoleBinding, ClusterRoleBinding, subjects
topic::k8s::security::rbac::patterns  # least-privilege design, aggregated ClusterRoles, view/edit/admin
topic::k8s::security::service-account # ServiceAccount, automountServiceAccountToken, projected volumes
topic::k8s::security::admission       # admission chain: mutating → validating webhooks, built-in controllers
topic::k8s::security::admission::psa  # Pod Security Admission, privileged/baseline/restricted standards, labels
topic::k8s::security::admission::webhook # MutatingWebhookConfiguration, ValidatingWebhookConfiguration, caBundle
topic::k8s::security::secrets-mgmt    # keeping secrets out of plain Secrets: external secrets (Vault, ESO), sealed secrets
topic::k8s::security::secrets-at-rest # EncryptionConfiguration, --encryption-provider-config, aescbc/aesgcm/KMS providers, re-encrypting existing Secrets
topic::k8s::security::image-security  # image signing (cosign), admission policy for signed images, registries
topic::k8s::security::runtime         # Falco, seccomp profiles, AppArmor, audit logging
topic::k8s::security::runtime::seccomp # seccomp profile types: RuntimeDefault, Localhost, Unconfined
topic::k8s::security::runtime::apparmor # AppArmor annotation, profile modes: enforce/complain
topic::k8s::security::audit           # audit policy, log levels (None/Metadata/Request/RequestResponse), log backend
topic::k8s::security::supply-chain    # SBOM, image provenance, Sigstore, policy enforcement (OPA/Gatekeeper)
topic::k8s::security::opa             # OPA Gatekeeper, ConstraintTemplate, Constraint, deny/warn policies
topic::k8s::security::api-server      # anonymous auth, --authorization-mode, --enable-admission-plugins
topic::k8s::security::cis-benchmark   # CIS Kubernetes Benchmark, kube-bench: checking etcd, kubelet, API server configuration
topic::k8s::security::node-metadata   # protecting node metadata and endpoints: cloud metadata API (169.254.169.254) blocked by NetworkPolicy
topic::k8s::security::binary-verification # verifying kubeadm/kubelet/kubectl binaries against published sha512 checksums before install
topic::k8s::security::host-hardening  # minimizing host OS footprint: remove packages and services, close ports, least-privilege host IAM
topic::k8s::security::sandboxing      # RuntimeClass, sandboxed runtimes (gVisor runsc, Kata Containers), multi-tenant isolation
topic::k8s::security::pod-encryption  # pod-to-pod encryption: Cilium (WireGuard/IPsec), Istio mTLS — depth in istio.md
topic::k8s::security::static-analysis # static analysis of manifests and images: kubesec, KubeLinter, Trivy
```

---

## Observability

```
topic::k8s::observability::logs       # kubectl logs, -c flag, --previous, multi-container pods
topic::k8s::observability::events     # kubectl get events, --sort-by, warning events, event TTL
topic::k8s::observability::metrics    # metrics-server, Resource Metrics API, custom metrics API
topic::k8s::observability::probes     # liveness/readiness/startup probe diagnosis (also in workloads)
topic::k8s::observability::debugging  # kubectl exec, kubectl debug, ephemeral containers, node shell
topic::k8s::observability::tracing    # that tracing on K8s exists & wires in via OTel — spans, propagation & Collector depth in observability.md (topic::obs::otel::*)
```

---

## Extending Kubernetes

```
topic::k8s::extend::crd               # CustomResourceDefinition: group/version/kind, schema, scope, kubectl get on custom resources
topic::k8s::extend::operators         # operator pattern: CRD + custom controller; installing and configuring an operator
```

---

## Package Management

Helm is delegated: every Helm card is tagged under `topic::helm::*` in `helm.md`. This section holds Kustomize, which
is built into `kubectl`.

```
topic::k8s::packaging::kustomize      # kustomization.yaml, resources, kubectl apply -k, kubectl kustomize
topic::k8s::packaging::kustomize::overlays # bases and overlays per environment, patches (strategic merge, JSON 6902), images, namePrefix
```

---

## Cloud Native Ecosystem

```
topic::k8s::cncf::landscape           # CNCF project maturity: sandbox/incubating/graduated
topic::k8s::cncf::containers          # OCI spec, container vs VM, image layers, runtime (containerd, CRI-O)
topic::k8s::cncf::service-mesh        # Istio/Linkerd concepts: sidecar proxy, mTLS, traffic management
topic::k8s::cncf::gitops              # CNCF-landscape awareness: GitOps exists, ArgoCD / Flux as the tools — principles & depth in argocd.md (topic::argocd::gitops::*)
topic::k8s::cncf::serverless          # Knative, KEDA, event-driven scaling concepts
topic::k8s::cncf::observability       # CNCF-landscape awareness: the observability stack (OTel, Prometheus, Grafana, Jaeger) — depth in observability.md
topic::k8s::cncf::cloud-native-def    # 12-factor app, immutable infrastructure, microservices vs monolith
topic::k8s::cncf::community           # CNCF governance: TOC, SIGs, KEPs, Kubernetes release cadence, open standards
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Kubernetes

Kubernetes decks are almost always overweight on `bloom::remember` (what field does X)
and severely underweight on `bloom::apply` (write this manifest from scratch) and
`bloom::analyze` (why is this pod stuck in Pending?). Working with Kubernetes is
hands-on: knowing field names without being able to write and debug the manifest
doesn't transfer.

| Level               | Example card type                                                                            |
|---------------------|----------------------------------------------------------------------------------------------|
| `bloom::remember`   | What are the three Pod QoS classes?                                                          |
| `bloom::understand` | Why does a Deployment create a ReplicaSet rather than Pods directly?                         |
| `bloom::apply`      | Write a NetworkPolicy that allows ingress only from pods labeled `app=frontend` on port 8080 |
| `bloom::analyze`    | A pod is stuck in `Pending` — list the possible causes and the commands to diagnose each     |
| `bloom::evaluate`   | Should this workload use a Deployment or a StatefulSet? Justify based on its requirements    |
