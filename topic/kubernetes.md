# Kubernetes Tag Taxonomy

Tag taxonomy for Kubernetes, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::k8s` — all Kubernetes knowledge lives under this single root.
Search with `tag:topic::k8s*` to find every card in the ecosystem.

**Scope:** Kubernetes itself: architecture, `kubectl`, the core API objects, configuration, networking, storage,
scheduling, cluster administration, security, observability, extension points, Kustomize, and the cloud
native ecosystem around it. Deep dives into neighboring tools live in their own files (see Related files);
this file holds only the Kubernetes-side view of them.

**Version:** Kubernetes v1.37, the version the CKAD, CKA, and CKS exam environments run (checked 2026-12-12
against the [CNCF curriculum](https://github.com/cncf/curriculum) and the Kubernetes documentation), with Gateway API
v1.7.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Networking, security, and storage each justify a third level throughout.

**Related files:**

- `helm.md` — `topic::helm::*` owns all Helm leaves; this file defines no `topic::k8s::helm::*`
- `kubeadm.md` — `topic::kubeadm::*` owns cluster bootstrap and upgrade depth behind `admin::install` and `admin::upgrade`
- `etcd.md` — `topic::etcd::*` owns etcd and `etcdctl` depth behind `arch::etcd` and `admin::etcd`
- `argocd.md` — `topic::argocd::*` owns the GitOps depth behind `cncf::gitops`
- `argo-workflows.md` — `topic::argo-workflows::*` owns the `Workflow` resource, its templates, and `CronWorkflow`; this
  file keeps Jobs, CronJobs, and the CI/CD overview (`cncf::ci-cd`)
- `argo-rollouts.md` — `topic::argo-rollouts::*` owns the `Rollout` resource and its canary, blue-green, and analysis;
  this file keeps the Deployment's own strategies (`workloads::deployment::*`)
- `docker.md` — `topic::docker::*` owns container images, image builds, and Swarm mode
- `istio.md` — `topic::istio::*` owns service mesh depth behind `cncf::service-mesh`: mTLS, AuthorizationPolicy, the
  egress gateway, and multicluster; this file keeps the CNI-level side (`security::pod-encryption`, `network::egress`)
- `aws.md` — `topic::aws::containers::*` EKS, ECR, Fargate integration
- `linux.md` — `topic::linux::proxy::*` Nginx Ingress Controller, cert-manager, Envoy as sidecar; `topic::linux::net::*`,
  `sec::firewall::*`, and `tcpdump::*` own the tools (`ip`, iptables, nftables, tcpdump), `sec::apparmor::*` and
  `sec::seccomp` the kernel mechanisms; this file keeps their use on nodes and Pods
- `observability.md` — `topic::obs::*` owns Prometheus, Grafana, and OpenTelemetry (including `obs::otel::k8s::*`)
  behind `observability::tracing` and `cncf::observability`; this file keeps the `kubectl`-level observability

---

## Table of Contents

- [Architecture and Core Concepts](#architecture-and-core-concepts)
- [kubectl](#kubectl)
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
topic::k8s::arch::garbage-collection  # ownerReferences, finalizers, cascading deletion: --cascade=background/foreground/orphan
topic::k8s::arch::labels              # labels and selectors: equality vs set-based selectors, kubectl -l, label vs annotation
topic::k8s::arch::namespaces          # namespace isolation, default/kube-system/kube-public, resource scoping
topic::k8s::arch::context             # kubeconfig, contexts, clusters, users, kubectl config
topic::k8s::arch::api-deprecations    # API versions (alpha/beta/GA), deprecation policy, removed APIs, kubectl convert, kubectl api-resources
topic::k8s::arch::extension-interfaces # pluggable interfaces: CRI (containerd, CRI-O), CNI (network), CSI (storage)
topic::k8s::arch::limits              # scalability limits: 110 pods per node, 5,000 nodes, 150,000 pods, 300,000 containers
```

---

## kubectl

```
topic::k8s::kubectl::imperative # kubectl run/create/expose/autoscale/set image, --dry-run=client -o yaml to generate a manifest
topic::k8s::kubectl::apply      # declarative management: kubectl apply, diff, last-applied annotation, server-side apply, field managers
topic::k8s::kubectl::edit       # changing live objects: edit, patch (strategic/merge/json), replace --force, label, annotate; immutable fields
topic::k8s::kubectl::output     # -o wide/yaml/json/name, jsonpath, custom-columns, --sort-by, --field-selector, --show-labels, -A
topic::k8s::kubectl::explain    # finding a field or a resource: kubectl explain --recursive, api-resources, api-versions, short names
topic::k8s::kubectl::access     # reaching a workload from a workstation: kubectl port-forward, proxy, cp, attach
topic::k8s::kubectl::delete     # removing objects: kubectl delete by type and name, -f, -l, --all, the all category; --now and --force on a Pod are pod::termination
topic::k8s::kubectl::wait       # kubectl wait --for=condition/jsonpath/delete, --timeout, get --watch
topic::k8s::kubectl::client     # the client itself: kubectl version (--client, -o yaml), kubectl options (global flags), --help, shell completion, plugins (krew)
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
topic::k8s::workloads::pod::command   # command and args overriding the image's ENTRYPOINT and CMD, sh -c, $(VAR) expansion
topic::k8s::workloads::pod::image-pull # image references and digests, imagePullPolicy defaults, imagePullSecrets, ErrImagePull
topic::k8s::workloads::pod::termination # graceful shutdown: SIGTERM, terminationGracePeriodSeconds, postStart and preStop hooks
topic::k8s::workloads::pod::resize    # in-place Pod resize: kubectl patch --subresource resize, resizePolicy, NotRequired vs RestartContainer
topic::k8s::workloads::deployment     # Deployment, rollout, rollback, strategy: RollingUpdate (maxSurge, maxUnavailable) vs Recreate, revisionHistoryLimit
topic::k8s::workloads::deployment::scaling # replicas, HPA, manual scale, kubectl rollout
topic::k8s::workloads::deployment::strategies # blue/green and canary with plain primitives: two Deployments, label switch on the Service, replica ratios
topic::k8s::workloads::replicaset     # ReplicaSet, selector matching, relationship to Deployment
topic::k8s::workloads::statefulset    # StatefulSet, stable network IDs, ordered pod management, headless service
topic::k8s::workloads::daemonset      # DaemonSet, node-local agents, tolerations for system daemons
topic::k8s::workloads::job            # Job, completions, parallelism, backoffLimit, ttlSecondsAfterFinished
topic::k8s::workloads::cronjob        # CronJob, schedule syntax, concurrencyPolicy, startingDeadlineSeconds
topic::k8s::workloads::hpa            # HorizontalPodAutoscaler, metrics-server, CPU/memory/custom metrics, behavior and stabilizationWindowSeconds
topic::k8s::workloads::vpa            # VerticalPodAutoscaler, update modes: Off, Initial, Recreate, InPlaceOrRecreate (Auto is deprecated), minAllowed/maxAllowed
topic::k8s::workloads::pdb            # PodDisruptionBudget: minAvailable, maxUnavailable, voluntary disruptions, a blocked kubectl drain, the Eviction API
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
topic::k8s::network::cni::config      # installing a CNI plugin: /etc/cni/net.d conflists, /opt/cni/bin, ADD/DEL/CHECK calls, plugin chaining, MTU
topic::k8s::network::cni::datapath    # overlay (VXLAN, Geneve, IP-in-IP) vs native routing: encapsulation cost, MTU, node reachability
topic::k8s::network::cni::multi-interface # Pods with several interfaces: Multus, NetworkAttachmentDefinition, k8s.v1.cni.cncf.io/networks, macvlan, SR-IOV
topic::k8s::network::ipam             # Pod CIDR per node (--cluster-cidr, --node-cidr-mask-size), host-local vs cluster-pool IPAM, ServiceCIDR, address exhaustion
topic::k8s::network::dual-stack       # IPv4/IPv6 dual-stack: ipFamilies, ipFamilyPolicy, two Pod and Service CIDRs
topic::k8s::network::service          # Service types: ClusterIP, NodePort, LoadBalancer, ExternalName
topic::k8s::network::service::dns     # CoreDNS, svc.cluster.local, pod DNS, ndots, search domains
topic::k8s::network::service::headless # headless Service, clusterIP: None, direct pod addressing
topic::k8s::network::service::load-balancer # type LoadBalancer: cloud provider vs bare metal (MetalLB, Cilium LB IPAM), loadBalancerClass, L2 vs BGP announcement
topic::k8s::network::service::traffic-policy # externalTrafficPolicy and internalTrafficPolicy Local vs Cluster, source IP, sessionAffinity, trafficDistribution
topic::k8s::network::endpoints        # EndpointSlices and the older Endpoints API (deprecated since v1.33), how a Service selector fills them
topic::k8s::network::endpoints::availability # when a Pod receives traffic: readiness gates, ready/serving/terminating conditions, publishNotReadyAddresses
topic::k8s::network::kube-proxy       # kube-proxy: per-node Service routing, iptables / nftables modes (IPVS deprecated since v1.35), DaemonSet
topic::k8s::network::kube-proxy::alternatives # replacing kube-proxy with an eBPF datapath: Cilium kubeProxyReplacement, Calico eBPF, why it scales better than iptables
topic::k8s::network::ingress          # Ingress resource, IngressClass, path rules, TLS termination
topic::k8s::network::ingress::controllers # traefik, contour, F5 NGINX — ingress controller install and config; community ingress-nginx retired in March 2026
topic::k8s::network::network-policy   # NetworkPolicy, pod/namespace selectors (AND vs OR in one from entry), ipBlock, ingress/egress rules, default deny
topic::k8s::network::network-policy::patterns # deny-all baseline, allow-same-namespace, allow-specific-port patterns
topic::k8s::network::network-policy::cni-policies # policies beyond the core API: CiliumNetworkPolicy (L7, toFQDNs, entities), Calico GlobalNetworkPolicy (order, deny)
topic::k8s::network::network-policy::cluster-wide # ClusterNetworkPolicy (policy.networking.k8s.io): Admin and Baseline tiers, Accept/Deny/Pass, precedence over NetworkPolicy
topic::k8s::network::gateway-api      # Gateway API as the successor to Ingress: GatewayClass, Gateway, and Route roles, CRD channels standard vs experimental
topic::k8s::network::gateway-api::gateway # GatewayClass and Gateway: listeners, port, protocol, hostname, allowedRoutes, ListenerSet, status conditions
topic::k8s::network::gateway-api::httproute # HTTPRoute: parentRefs, matches, filters (redirect, rewrite, headers, mirror), weighted backendRefs, timeouts, retries
topic::k8s::network::gateway-api::other-routes # GRPCRoute, TLSRoute, TCPRoute, UDPRoute: which protocol each serves and what it can match on
topic::k8s::network::gateway-api::tls # listener TLS: certificateRefs, Terminate vs Passthrough, ReferenceGrant for a Secret in another namespace, BackendTLSPolicy
topic::k8s::network::gateway-api::inference # LLM traffic: InferencePool, endpoint picker (EPP), routing on KV cache, queue depth, and LoRA adapter instead of round robin
topic::k8s::network::gateway-api::migration # moving from Ingress to Gateway API: field mapping, annotations with no equivalent, ingress2gateway
topic::k8s::network::dns              # CoreDNS config, stubDomains, upstream nameservers, custom zones
topic::k8s::network::egress           # traffic leaving the cluster: node SNAT/masquerade, stable source IP through an egress gateway, CiliumEgressGatewayPolicy
topic::k8s::network::bgp              # advertising Pod, Service, and LoadBalancer IPs over BGP: CiliumBGPClusterConfig, Calico BGPPeer, MetalLB BGPAdvertisement
topic::k8s::network::multi-cluster    # cross-cluster discovery and load balancing: Multi-Cluster Services API (ServiceExport/ServiceImport, clusterset.local), Cilium Cluster Mesh
topic::k8s::network::troubleshooting  # working from the Pod outward: Pod IP, Service, DNS, ingress; which layer fails first
topic::k8s::network::troubleshooting::pod # pod-to-pod failures: CNI Pods, routes, MTU mismatch, NetworkPolicy drops, same node vs across nodes
topic::k8s::network::troubleshooting::service # a Service that doesn't answer: empty EndpointSlices, selector or targetPort mismatch, unready Pods, kube-proxy rules
topic::k8s::network::troubleshooting::dns # failing lookups: nslookup from a test Pod, resolv.conf, CoreDNS logs and Corefile, kube-dns endpoints, port 53 egress policy
topic::k8s::network::troubleshooting::packet-capture # packet-level work on a node or Pod: nsenter -n, kubectl debug with netshoot, tcpdump on the veth, conntrack, KUBE-SVC chains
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
topic::k8s::storage::ephemeral        # ephemeral storage: emptyDir medium: Memory and sizeLimit, generic ephemeral volumes, CSI ephemeral volumes
topic::k8s::storage::projected        # projected volumes: Secret, ConfigMap, downwardAPI, serviceAccountToken, and clusterTrustBundle in one mount
topic::k8s::storage::local            # local PersistentVolume: required nodeAffinity, no dynamic provisioning, WaitForFirstConsumer, vs hostPath
topic::k8s::storage::expansion        # growing a PVC: allowVolumeExpansion, online vs offline resize, FileSystemResizePending, no shrinking
topic::k8s::storage::snapshots        # VolumeSnapshot, VolumeSnapshotClass, VolumeSnapshotContent, restoring or cloning through a PVC dataSource
topic::k8s::storage::troubleshooting  # PVC Pending, PV Released and not rebound, Multi-Attach error, FailedMount, access mode or class mismatch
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
topic::k8s::scheduling::multiple-schedulers # a second scheduler: schedulerName, KubeSchedulerConfiguration, profiles and plugins
topic::k8s::scheduling::troubleshooting # a Pod stuck in Pending: FailedScheduling events, insufficient resources, untolerated taints, unmatched affinity, unbound PVC
```

---

## Cluster Administration

```
topic::k8s::admin::install            # kubeadm init/join, control plane bootstrap, certificate generation
topic::k8s::admin::upgrade            # kubeadm upgrade plan/apply, node drain/uncordon, version skew policy
topic::k8s::admin::etcd               # etcd backup (etcdctl snapshot save), restore procedure, member management
topic::k8s::admin::kubeconfig         # kubeconfig file, merging configs, service account kubeconfig
topic::k8s::admin::nodes              # kubectl drain, cordon, uncordon, node conditions, node lifecycle
topic::k8s::admin::kubelet-config     # kubelet configuration: KubeletConfiguration, /var/lib/kubelet/config.yaml, kubeadm-flags.env, systemd drop-in, restart after a change
topic::k8s::admin::node-autoscaling   # adding and removing nodes: Cluster Autoscaler node groups, Karpenter NodePools, unschedulable Pods as the trigger
topic::k8s::admin::certificates       # PKI structure, kubeadm certs, certificate renewal, CA rotation
topic::k8s::admin::certificates::csr  # CertificateSigningRequest API: a client certificate for a new user, signerName, kubectl certificate approve/deny
topic::k8s::admin::high-availability  # stacked vs external etcd, load balancer for API server, HA kubeadm
topic::k8s::admin::troubleshooting    # kubectl describe/logs/events, CrashLoopBackOff, ImagePullBackOff
topic::k8s::admin::troubleshooting::cluster # broken API server, etcd failure, kubelet not starting, CNI issues
topic::k8s::admin::troubleshooting::node # a NotReady node: kubelet status, journalctl -u kubelet, crictl ps/logs, containerd socket, Memory/Disk/PIDPressure
topic::k8s::admin::resource-mgmt     # kubectl top, metrics-server, resource pressure, eviction
```

---

## Security

```
topic::k8s::security::rbac            # Role, ClusterRole, RoleBinding, ClusterRoleBinding, subjects
topic::k8s::security::rbac::patterns  # least-privilege design, aggregated ClusterRoles, view/edit/admin
topic::k8s::security::rbac::checking  # kubectl auth can-i, --list, --as and --as-group impersonation, auth whoami, finding over-broad bindings
topic::k8s::security::authentication  # who is calling: X.509 client certificates (CN, O), ServiceAccount tokens, OIDC, AuthenticationConfiguration, users aren't API objects
topic::k8s::security::authorization   # what the caller may do: Node, RBAC, and Webhook authorizers, their order, AuthorizationConfiguration, SubjectAccessReview
topic::k8s::security::service-account # ServiceAccount, automountServiceAccountToken, bound tokens: kubectl create token, TokenRequest, projected volumes
topic::k8s::security::admission       # admission chain: mutating → validating webhooks, built-in controllers
topic::k8s::security::admission::psa  # Pod Security Admission, privileged/baseline/restricted standards, labels
topic::k8s::security::admission::webhook # MutatingWebhookConfiguration, ValidatingWebhookConfiguration, caBundle
topic::k8s::security::admission::cel-policy # in-process CEL policies: ValidatingAdmissionPolicy, MutatingAdmissionPolicy, their bindings, params, validationActions
topic::k8s::security::admission::image-policy # ImagePolicyWebhook: AdmissionConfiguration, webhook kubeconfig, defaultAllow: false, ImageReview
topic::k8s::security::secrets-mgmt    # keeping secrets out of plain Secrets: external secrets (Vault, ESO), sealed secrets
topic::k8s::security::secrets-at-rest # EncryptionConfiguration, --encryption-provider-config, aescbc/aesgcm/KMS providers, re-encrypting existing Secrets, checking the stored value in etcd
topic::k8s::security::image-security  # image signing (cosign), admission policy for signed images, registries
topic::k8s::security::registry        # artifact repository security: private registries, allowlists of permitted registries, scan on push, immutable tags, pull credentials
topic::k8s::security::runtime         # Falco, seccomp profiles, AppArmor, audit logging
topic::k8s::security::runtime::seccomp # seccomp profile types: RuntimeDefault, Localhost, Unconfined
topic::k8s::security::runtime::apparmor # securityContext.appArmorProfile (annotations before v1.30): RuntimeDefault, Localhost, Unconfined; enforce vs complain; loading a profile on the node
topic::k8s::security::runtime::falco  # Falco rules: condition, output fields, priority, macros, lists, falco_rules.local.yaml, reading alerts in journald
topic::k8s::security::runtime::immutability # immutable containers: readOnlyRootFilesystem, emptyDir for writable paths, no shell in the image, enforcing it by policy
topic::k8s::security::audit           # audit policy, log levels (None/Metadata/Request/RequestResponse), log backend
topic::k8s::security::supply-chain    # SBOM (SPDX, CycloneDX; bom, Syft, Trivy), image provenance, Sigstore, policy enforcement (OPA/Gatekeeper)
topic::k8s::security::opa             # OPA Gatekeeper, ConstraintTemplate, Constraint, deny/warn policies
topic::k8s::security::kyverno         # Kyverno: validate, mutate, generate, and verifyImages rules, Audit vs Enforce, policy reports, vs OPA Gatekeeper
topic::k8s::security::api-server      # anonymous auth, --authorization-mode, --enable-admission-plugins
topic::k8s::security::control-plane-components # controller-manager and scheduler hardening: --bind-address=127.0.0.1, --profiling=false, --use-service-account-credentials
topic::k8s::security::kubelet         # kubelet hardening: anonymous auth off, authorization mode Webhook, readOnlyPort 0, NodeRestriction, port 10250, file permissions
topic::k8s::security::kube-proxy      # kube-proxy exposure: kubeconfig ownership and permissions, metrics and healthz bind addresses (10249, 10256)
topic::k8s::security::container-runtime # container runtime exposure: access to the CRI socket, mounted docker.sock or containerd.sock, runc escapes, patching
topic::k8s::security::client          # client security: protecting kubeconfig files, exec credential plugins, untrusted kubeconfigs, kubectl proxy exposure, short-lived credentials
topic::k8s::security::storage         # storage security: hostPath risks, fsGroup and volume ownership, encrypted volumes, who may create a PersistentVolume
topic::k8s::security::cis-benchmark   # CIS Kubernetes Benchmark, kube-bench: checking etcd, kubelet, API server configuration
topic::k8s::security::node-metadata   # protecting node metadata and endpoints: cloud metadata API (169.254.169.254) blocked by NetworkPolicy
topic::k8s::security::binary-verification # verifying kubeadm/kubelet/kubectl binaries against published sha512 checksums before install
topic::k8s::security::host-hardening  # minimizing host OS footprint: remove packages and services, close ports, least-privilege host IAM
topic::k8s::security::infrastructure  # cloud provider and infrastructure security: shared responsibility, node IAM roles, private API endpoint, disk encryption, firewalls
topic::k8s::security::sandboxing      # RuntimeClass, sandboxed runtimes (gVisor runsc, Kata Containers), multi-tenant isolation
topic::k8s::security::user-namespaces # user namespaces for Pods: hostUsers: false, container root mapped to an unprivileged host UID, runtime and kernel requirements
topic::k8s::security::multi-tenancy   # soft vs hard multi-tenancy: namespaces with RBAC, quotas, and NetworkPolicy; dedicated nodes; virtual clusters; separate clusters
topic::k8s::security::workload-identity # identity for workloads: SPIFFE/SPIRE, Cilium mutual authentication, ServiceAccount token exchange for cloud IAM
topic::k8s::security::pod-encryption  # pod-to-pod encryption: Cilium (WireGuard/IPsec), Istio mTLS — depth in istio.md
topic::k8s::security::static-analysis # static analysis of manifests and images: kubesec, KubeLinter, Trivy
topic::k8s::security::code            # application code security: dependency scanning, SAST and DAST, secrets in source, TLS between services, distroless images
topic::k8s::security::four-cs         # the 4Cs of cloud native security: Cloud, Cluster, Container, Code; defense in depth, zero trust, least privilege
topic::k8s::security::incident-response # investigating a compromised workload: attack phases in audit logs and Falco alerts, isolating the Pod by policy, preserving evidence
topic::k8s::security::threat-model::trust-boundaries # trust boundaries and data flow: client, API server, etcd, kubelet, Pod, node; which crossing is authenticated and encrypted
topic::k8s::security::threat-model::persistence # how an attacker stays: CronJobs, static Pods, hostPath writes, malicious admission webhooks, extra ServiceAccount tokens, backdoored images
topic::k8s::security::threat-model::denial-of-service # exhausting a cluster: missing limits, fork bombs, API server floods, etcd filled with objects; quotas, API Priority and Fairness
topic::k8s::security::threat-model::malicious-code # code execution in a container: vulnerable application, kubectl exec, cryptominers, stolen ServiceAccount token, lateral movement
topic::k8s::security::threat-model::network-attacker # attacker on the network: sniffing and spoofing between Pods, exposed kubelet or etcd ports, metadata API, missing default deny
topic::k8s::security::threat-model::sensitive-data # access to sensitive data: RBAC get/list/watch on secrets, etcd backups, logs, environment variables, mounted volumes
topic::k8s::security::threat-model::privilege-escalation # escalating privileges: privileged Pods, hostPID, hostPath, RBAC verbs escalate/bind/impersonate, creating Pods to borrow a ServiceAccount
topic::k8s::security::compliance::frameworks # compliance frameworks: PCI DSS, HIPAA, GDPR, SOC 2, NIST SP 800-190, NSA/CISA Kubernetes Hardening Guide, CIS Controls
topic::k8s::security::compliance::threat-modeling # threat modeling frameworks: STRIDE, MITRE ATT&CK for Containers, Microsoft threat matrix for Kubernetes, attack trees, kill chain
topic::k8s::security::compliance::supply-chain # supply chain frameworks: SLSA levels, in-toto attestations, NIST SSDF, CNCF software supply chain best practices
topic::k8s::security::compliance::automation # compliance automation: kube-bench, Kubescape, Trivy Operator, policy as code in CI and admission, PolicyReport
```

---

## Observability

```
topic::k8s::observability::logs       # kubectl logs, -c flag, --previous, multi-container pods
topic::k8s::observability::logging-architecture # where container logs go: /var/log/pods, kubelet rotation (containerLogMaxSize), node agent DaemonSet vs sidecar, Fluent Bit
topic::k8s::observability::events     # kubectl get events, --sort-by, warning events, event TTL
topic::k8s::observability::metrics    # metrics-server, Resource Metrics API, custom metrics API
topic::k8s::observability::probes     # liveness/readiness/startup probe diagnosis (also in workloads)
topic::k8s::observability::debugging  # kubectl exec, kubectl debug, ephemeral containers, node shell
topic::k8s::observability::tracing    # that tracing on K8s exists & wires in via OTel — spans, propagation & Collector depth in observability.md (topic::obs::otel::*)
topic::k8s::observability::network-metrics # network health in metrics: CoreDNS latency and SERVFAIL, kube-proxy sync time, CNI drops, conntrack usage, TCP retransmits
topic::k8s::observability::flow-logs  # auditing traffic: Hubble (hubble observe, --verdict DROPPED, Hubble UI), Calico flow logs, NetworkPolicy verdicts
```

---

## Extending Kubernetes

```
topic::k8s::extend::crd               # CustomResourceDefinition: group/version/kind, schema, scope, kubectl get on custom resources
topic::k8s::extend::crd::schema       # openAPIV3Schema, CEL validation rules, additionalPrinterColumns, status and scale subresources, served/storage versions
topic::k8s::extend::operators         # operator pattern: CRD + custom controller; installing and configuring an operator
```

---

## Package Management

Helm is delegated: every Helm card is tagged under `topic::helm::*` in `helm.md`. This section holds Kustomize, which
is built into `kubectl`.

```
topic::k8s::packaging::kustomize      # kustomization.yaml, resources, kubectl apply -k, kubectl kustomize
topic::k8s::packaging::kustomize::overlays # bases and overlays per environment, patches (strategic merge, JSON 6902), images, namePrefix
topic::k8s::packaging::kustomize::generators # configMapGenerator, secretGenerator, the content-hash name suffix and the rollout it triggers, disableNameSuffixHash
topic::k8s::packaging::kustomize::components # Component: an optional feature shared by several overlays, vs a base
```

---

## Cloud Native Ecosystem

```
topic::k8s::cncf::landscape           # CNCF project maturity: sandbox/incubating/graduated
topic::k8s::cncf::containers          # OCI spec, container vs VM, image layers, runtime (containerd, CRI-O)
topic::k8s::cncf::service-mesh        # Istio/Linkerd concepts: sidecar proxy, mTLS, traffic management
topic::k8s::cncf::gitops              # CNCF-landscape awareness: GitOps exists, ArgoCD / Flux as the tools — principles & depth in argocd.md (topic::argocd::gitops::*)
topic::k8s::cncf::ci-cd               # CI vs continuous delivery vs continuous deployment, pipeline stages (Tekton, Argo Workflows), progressive delivery (Argo Rollouts, Flagger)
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
