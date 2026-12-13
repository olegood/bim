# Kyverno Tag Taxonomy

Tag taxonomy for Kyverno, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::kyverno` — all Kyverno knowledge lives under this single root.
Search with `tag:topic::kyverno*` to find every card in the ecosystem.

**Scope:** Kyverno, the policy engine for Kubernetes: its architecture and controllers, installation, configuration,
RBAC, and upgrades, the `kyverno` CLI, how a policy selects resources, and both of its policy models. The legacy
`kyverno.io` policies (`ClusterPolicy`, `Policy`, `CleanupPolicy`, the v2 `PolicyException`), with their validate,
mutate, generate, and verifyImages rules, JMESPath variables, context, preconditions, and autogen, are deprecated since
v1.19 and no longer executed from v1.20; the CEL-based `policies.kyverno.io` types (`ValidatingPolicy`,
`MutatingPolicy`, `GeneratingPolicy`, `ImageValidatingPolicy`, `DeletingPolicy`) replace them. Also policy exceptions,
policy reports, metrics, troubleshooting, and the patterns Kyverno is used for. The Kubernetes admission chain, Pod
Security Admission, the native CEL admission policies, image signing in general, Helm, and Prometheus have their own
files (see Related files); this file holds Kyverno's side of them.

**Version:** Kyverno v1.20.0 (Helm chart 3.10.0), supporting Kubernetes 1.34–1.37, and the legacy `kyverno.io` policy
fields as of v1.19, the last release that runs them (checked 2026-12-13 against the
[Kyverno documentation](https://kyverno.io/docs/), the [v1.19 documentation](https://release-1-19-0.kyverno.io/docs/),
and the release announcements of [v1.17](https://kyverno.io/blog/2026/02/02/announcing-kyverno-release-1.17/),
[v1.19](https://kyverno.io/blog/2026/08/20/announcing-kyverno-release-1.19/), and
[v1.20](https://kyverno.io/blog/2026/11/12/announcing-kyverno-release-1.20/)).

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
CEL Policies is the likeliest to need a fourth level (one subtree per policy type).

**Related files:**

- `kubernetes.md` — `topic::k8s::security::admission::*` owns the admission chain, webhook configurations in general,
  Pod Security Admission (`admission::psa`), and the native ValidatingAdmissionPolicy and MutatingAdmissionPolicy
  (`admission::cel-policy`); `security::image-security` and `security::supply-chain` own cosign, Sigstore, and SBOMs in
  general; `security::kyverno` is the one-leaf ecosystem view (Kyverno vs Gatekeeper); this file keeps Kyverno's own
  webhooks, policies, image verification, and operations
- `docker.md` — `topic::docker::registry::tags` owns tagging and digest pinning in general, `images::inspect` image
  digests; this file keeps how Kyverno reads an image reference and replaces a tag with a digest
- `linux.md` — `topic::linux::cont::oci-image` owns the OCI image spec (manifest, config, layers); this file keeps the
  OCI artifacts Kyverno reads (signatures, attestations, policy bundles)
- `helm.md` — `topic::helm::*` owns Helm itself (`lifecycle::upgrade`, values and overrides); this file keeps the
  `kyverno` and `kyverno-policies` charts' values and the upgrade gate
- `observability.md` — `topic::obs::prometheus::operator::*` owns ServiceMonitor and PrometheusRule, `obs::otel::*`
  the OpenTelemetry Collector; this file keeps the metrics Kyverno exposes and its telemetry flags

---

## Table of Contents

- [Fundamentals and Architecture](#fundamentals-and-architecture)
- [Installation and Upgrades](#installation-and-upgrades)
- [Configuration](#configuration)
- [Kyverno CLI](#kyverno-cli)
- [Applying Policies](#applying-policies)
- [Variables and API Calls](#variables-and-api-calls)
- [Preconditions](#preconditions)
- [Validation Rules](#validation-rules)
- [Mutation Rules](#mutation-rules)
- [Generation Rules](#generation-rules)
- [Image Verification Rules](#image-verification-rules)
- [Autogen](#autogen)
- [Background Scans](#background-scans)
- [Cleanup](#cleanup)
- [CEL Policies](#cel-policies)
- [Policy Exceptions](#policy-exceptions)
- [Policy Reports](#policy-reports)
- [Metrics and Monitoring](#metrics-and-monitoring)
- [Troubleshooting](#troubleshooting)
- [Patterns](#patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Fundamentals and Architecture

```
topic::kyverno::fundamentals::what-is         # Kyverno: Kubernetes-native policy engine (CNCF) that validates, mutates, generates, verifies images, and deletes resources; policies are Kubernetes resources in YAML, no new language
topic::kyverno::fundamentals::vs-alternatives # Kyverno vs OPA Gatekeeper (Rego, ConstraintTemplate) vs native ValidatingAdmissionPolicy and MutatingAdmissionPolicy (CEL in the API server; no generation, image verification, or reports)
topic::kyverno::fundamentals::policy-types    # the two policy families: legacy kyverno.io (ClusterPolicy, Policy, CleanupPolicy, PolicyException v2) and CEL-based policies.kyverno.io/v1 (ValidatingPolicy, MutatingPolicy, GeneratingPolicy, ImageValidatingPolicy, DeletingPolicy); which replaces which
topic::kyverno::fundamentals::rules           # legacy policy anatomy: spec.rules[], each with name, match, exclude, context, preconditions, and exactly one of validate, mutate, generate, verifyImages
topic::kyverno::fundamentals::yaml-manifests  # YAML manifests: apiVersion, kind, metadata, spec; multi-document files (---), lists of maps, block scalars | and >, quoting values such as "true" and "*"; policies and resources applied with kubectl
topic::kyverno::fundamentals::admission       # Kyverno as a dynamic admission controller: the API server sends an AdmissionReview to its webhooks after authentication and authorization; mutating, then validating; allowed, denied, or warnings
topic::kyverno::fundamentals::controllers     # the four controllers: admission (webhooks, required), background (generate, mutate existing, UpdateRequests), reports (background scans, policy reports), cleanup (DeletingPolicy, CleanupPolicy, TTL label)
topic::kyverno::fundamentals::oci-images      # image references registry/repository:tag@sha256:digest, docker.io as the default registry, tag vs digest, OCI artifacts stored beside an image (signatures, attestations, SBOMs as referrers)
```

---

## Installation and Upgrades

```
topic::kyverno::install::helm              # helm repo add kyverno https://kyverno.github.io/kyverno/, helm install kyverno kyverno/kyverno -n kyverno --create-namespace --version; a dedicated namespace, not kube-system
topic::kyverno::install::helm-values       # chart values per controller (admissionController, backgroundController, reportsController, cleanupController: replicas, resources, rbac, extra args), config.*, metricsConfig, crds.install, reportsServer.enabled
topic::kyverno::install::manifests         # YAML install: kubectl create -f https://github.com/kyverno/kyverno/releases/download/<version>/install.yaml; tagged releases only; no in-place upgrade (uninstall, then install the new manifest)
topic::kyverno::install::crds              # Kyverno's CRDs by API group: kyverno.io (ClusterPolicy, Policy, CleanupPolicy, ClusterCleanupPolicy, PolicyException, UpdateRequest, GlobalContextEntry), policies.kyverno.io, reports.kyverno.io, wgpolicyk8s.io; the kyverno-api chart (1.19+)
topic::kyverno::install::versions          # chart vs app version (chart 3.10.0 = Kyverno 1.20.0), the Kubernetes range of each release (1.20: 1.34–1.37), about three months of patch support per minor, pinning --version
topic::kyverno::install::policies-chart    # kyverno/kyverno-policies: the Pod Security Standards as policies, podSecurityStandard baseline (default) / restricted / custom, validationFailureAction Audit (default) / Enforce, policyType ValidatingPolicy or ClusterPolicy
topic::kyverno::install::high-availability # replicas: admission controller 3 (active-active webhook serving; leader election only for certificates and webhook configuration), background, reports, and cleanup 2 (leader-elected standby); anti-affinity
topic::kyverno::install::upgrade           # upgrading: read the notes of every skipped minor, helm upgrade with --reset-then-reuse-values, CRDs from the chart, kyverno migrate to the new storage version, the 1.20 gate upgrade.acknowledgeLegacyPoliciesNotEnforced=true
topic::kyverno::install::uninstall         # removing Kyverno safely: webhook configurations left behind with failurePolicy Fail block the API server; deleting kyverno-resource-validating-webhook-cfg and kyverno-resource-mutating-webhook-cfg
```

---

## Configuration

```
topic::kyverno::config::configmap        # the kyverno ConfigMap, reloaded at runtime: defaultRegistry (docker.io), enableDefaultRegistryMutation, generateSuccessEvents, updateRequestThreshold, webhookAnnotations, webhookLabels; Helm config.*
topic::kyverno::config::resource-filters # resourceFilters [Kind,Namespace,Name] with * wildcards (Events, Nodes, kube-system skipped), excludeGroups (system:nodes), excludeUsernames (! negates), excludeRoles, excludeClusterRoles; background scans ignore them by default
topic::kyverno::config::webhooks         # the webhook configurations Kyverno manages: rules built from policies (--autoUpdateWebhooks), namespaceSelector excluding kube-system and kyverno (ConfigMap webhooks), matchConditions, --webhookTimeout (10s, 1–30), --forceFailurePolicyIgnore
topic::kyverno::config::flags            # container flags per controller, set through the chart's extra args: --backgroundScan, --backgroundScanInterval, --admissionReports, --enablePolicyException, --exceptionNamespace, --protectManagedResources, --clientRateLimitQPS, --maxAPICallResponseLength, --v, --loggingFormat
topic::kyverno::config::certificates     # the CA (1 year) and TLS pair (150 days) Kyverno generates and renews (--renewBefore), --tlsKeyAlgorithm RSA/ECDSA/Ed25519, Secrets kyverno-svc.kyverno.svc.kyverno-tls-pair and -tls-ca, --caSecretName and --tlsSecretName for your own
topic::kyverno::config::rbac             # controller ClusterRoles kyverno:admission-controller, :background-controller, :reports-controller, :cleanup-controller (each aggregating :core); extended with labels rbac.kyverno.io/aggregate-to-<controller>: "true" for the kinds a policy generates, mutates, or deletes
topic::kyverno::config::rbac-users       # roles for people: who may create ClusterPolicy (cluster-wide) vs Policy and PolicyException (namespaced RBAC), the ClusterRole kyverno:rbac:admin:policyreports bound per namespace; the controllers' binding to the built-in view role
topic::kyverno::config::security         # hardening: --protectManagedResources (only Kyverno edits the resources it generated), exceptions limited to --exceptionNamespace, CEL HTTP calls limited by --httpAllowlist and --httpBlocklist, Kyverno's own namespace excluded from its webhooks
topic::kyverno::config::registry         # registry access for images: --imagePullSecrets, credential helpers (default, google, amazon, azure, github), --allowInsecureRegistry, defaultRegistry, HTTP_PROXY and NO_PROXY on the containers
```

---

## Kyverno CLI

```
topic::kyverno::cli::install       # installing the CLI: brew install kyverno, kubectl krew install kyverno (then kubectl kyverno), a release tarball from GitHub, the kyverno-cli-installer GitHub Action, make build-cli; kyverno version
topic::kyverno::cli::apply         # kyverno apply <policies> --resource <files> or --cluster (-n namespace): evaluate offline or against live objects; -o for mutated and generated output, --detailed-results, --table, --exception, --generate-exceptions
topic::kyverno::cli::apply-values  # inputs for variables: -f values file (policies[].rules[].values, globalValues, namespaceSelector, subresources), --set key=value, -u user-info file (request.userInfo, roles, clusterRoles), --context-file
topic::kyverno::cli::apply-results # apply results in CI: -p / --policy-report (a ClusterPolicyReport on stdout), --audit-warn (Audit failures as warnings), --warn-exit-code, --warn-no-pass, --continue-on-fail; the exit code on failure
topic::kyverno::cli::test          # kyverno test <dir or git URL>: runs every kyverno-test.yaml it finds (-f file name), --fail-only, --detailed-results, --test-case-selector policy=*,rule=*,resource=*, --require-tests, -b git branch, -o junit
topic::kyverno::cli::test-file     # kyverno-test.yaml (cli.kyverno.io/v1alpha1 Test): policies, resources, variables, userinfo, exceptions, context, apiCallResponses, globalContextEntries, results (policy, rule, resources, kind, result pass/fail/skip, patchedResource(s), generatedResource)
topic::kyverno::cli::jp            # kyverno jp: query (evaluate a JMESPath expression on YAML or JSON input), function (list Kyverno's JMESPath functions), parse (show the expression's AST); debugging the variables of legacy policies
topic::kyverno::cli::create        # kyverno create test, values, user-info, exception, metrics-config, cluster-role: skeleton files to fill in
topic::kyverno::cli::migrate       # kyverno migrate --resource <plural.group>: rewrite stored objects to the CRD's current storage version after an upgrade (policies.kyverno.io v1beta1 → v1 in 1.20)
topic::kyverno::cli::oci           # policies as OCI artifacts: the experimental kyverno oci push and pull (KYVERNO_EXPERIMENTAL=true), 1.20 OCI bundles of CEL policy sets that apply and test read directly
topic::kyverno::cli::json          # non-Kubernetes payloads: kyverno apply --json <file> with a ValidatingPolicy in evaluation.mode JSON or a MutatingPolicy in JSON mode; the removed kyverno json scan (kyverno-json)
topic::kyverno::cli::explain       # kyverno apply --explain (1.20, alpha): a decision log of each CEL expression; not with --policy-report, --generate-exceptions, or --stdin
```

---

## Applying Policies

```
topic::kyverno::policy::in-cluster        # applying a policy: kubectl apply, kubectl get cpol / pol and the Ready status (conditions, rule count), the webhooks reconfigured; new requests are checked, existing resources only by the background scan
topic::kyverno::policy::scope             # ClusterPolicy vs Policy: a Policy matches and generates only in its own namespace; the Namespaced* CEL kinds likewise; when to choose each
topic::kyverno::policy::match-exclude     # match and exclude: any (OR) vs all (AND) of filters, exclude wins over match; resources.kinds (Kind, Group/Version/Kind, Pod/exec subresources, wildcards), names, namespaces, operations CREATE/UPDATE/DELETE/CONNECT
topic::kyverno::policy::selectors         # resources.selector and namespaceSelector (matchLabels, matchExpressions), annotations, * and ? wildcards; subjects, roles, clusterRoles (admission only, not in background scans)
topic::kyverno::policy::match-constraints # selecting in the CEL types: matchConstraints.resourceRules (apiGroups, apiVersions, operations, resources, scope), excludeResourceRules, namespaceSelector, matchPolicy Exact/Equivalent, matchConditions
topic::kyverno::policy::failure-action    # Audit vs Enforce: spec.validationFailureAction (deprecated) → validate.failureAction per rule, per-namespace validate.failureActionOverrides, spec.emitWarning; CEL validationActions Deny, Audit, Warn
topic::kyverno::policy::settings          # common spec settings: background (default true), admission (default true), applyRules One/All (default All), failurePolicy Fail/Ignore and webhookTimeoutSeconds (now under webhookConfiguration), useServerSideApply
topic::kyverno::policy::annotations       # policy annotations: policies.kyverno.io/title, category, severity, subject, description, minversion; kyverno.io/kubernetes-version, kyverno.io/kyverno-version; policies.kyverno.io/scored "false" turns fail into warn
topic::kyverno::policy::library           # the kyverno/policies sample library (pod-security, best-practices, and other categories), adapting a sample, the Pod Security Standards set applied with kustomize
```

---

## Variables and API Calls

```
topic::kyverno::vars::syntax           # variables {{ }} holding JMESPath, nested variables, escaping \{{ }}, defaults with ||, variables in keys, substituting a whole object, the order of context entries
topic::kyverno::vars::request          # request.object, request.oldObject, request.operation, request.userInfo (username, groups), request.roles, request.clusterRoles, request.namespace, serviceAccountName, serviceAccountNamespace
topic::kyverno::vars::builtins         # built-in variables: images (images.containers.<name>.registry, .path, .name, .tag, .digest; initContainers, ephemeralContainers), element and elementIndex in foreach, @, target in mutate existing
topic::kyverno::vars::jmespath         # JMESPath in policies: paths, projections [*], filters [?], pipes |, length, contains, join, keys, to_string, starts_with, multiselect; testing with kyverno jp query
topic::kyverno::vars::custom-functions # Kyverno's JMESPath functions: base64_decode, to_upper, truncate, split, regex_match, pattern_match, label_match, semver_compare, parse_json, parse_yaml, items, lookup, x509_decode, time_since, random, divide
topic::kyverno::vars::context          # rule context entries: variable (value or jmesPath, default) and configMap (name, namespace), each named and read as {{ name }}; scoped to the rule, evaluated in order
topic::kyverno::vars::api-call         # context apiCall: urlPath to the Kubernetes API (GET a list or an object, POST with data such as a SubjectAccessReview), jmesPath, default; service.url, caBundle, headers for an external service; --maxAPICallResponseLength; RBAC
topic::kyverno::vars::image-registry   # context imageRegistry: reference, jmesPath over the image config and manifest, registry credentials; e.g. refusing images whose config runs as root
topic::kyverno::vars::global-context   # GlobalContextEntry (kyverno.io/v2): kubernetesResource or apiCall data cached and refreshed (refreshInterval), projections (jmesPath; a CEL expression from 1.20); read by context globalReference and by globalContext.Get
```

---

## Preconditions

```
topic::kyverno::conditions::preconditions     # rule.preconditions any/all of key, operator, value: whether a rule applies after match and exclude; a false precondition skips the rule, unlike deny, which fails the resource
topic::kyverno::conditions::operators         # condition operators: Equals, NotEquals, AnyIn, AllIn, AnyNotIn, AllNotIn, GreaterThan, GreaterThanOrEquals, LessThan, LessThanOrEquals, DurationGreaterThan (and the other Duration* forms); wildcards in values
topic::kyverno::conditions::cel-preconditions # rule.celPreconditions: CEL expressions (name, expression) checked before a validate.cel rule, like a webhook's matchConditions
```

---

## Validation Rules

```
topic::kyverno::validate::pattern      # validate.pattern: an overlay the resource must match; wildcards * and ?, value operators !, |, >, <, >=, <=, - (range), "?*" for a non-empty value; arrays checked element by element
topic::kyverno::validate::any-pattern  # validate.anyPattern: a list of patterns, the resource passes when one matches; one message for all
topic::kyverno::validate::anchors      # anchors: conditional (key), equality =(key), negation X(key), global <(key), existence ^(key); when an anchor that doesn't match skips the rule and when it fails it
topic::kyverno::validate::deny         # validate.deny.conditions any/all with key, operator, value: checks a pattern can't express (the operation, request.object vs request.oldObject, values from context)
topic::kyverno::validate::foreach      # validate.foreach: list (a JMESPath expression), element, elementIndex, per-element preconditions, then pattern, anyPattern, or deny per element; nested foreach, elementScope
topic::kyverno::validate::message      # validate.message with variables: how it appears in the denied request and in policy reports, with the policy and rule names
topic::kyverno::validate::pod-security # validate.podSecurity: level baseline/restricted, version (latest or v1.x), exclude by controlName, images, restrictedField, values; the Pod Security Standards without namespace labels
topic::kyverno::validate::cel          # validate.cel in a ClusterPolicy: expressions (expression, message, messageExpression), variables, paramKind and paramRef, auditAnnotations; --generateValidatingAdmissionPolicy turns it into a native VAP
topic::kyverno::validate::manifests    # validate.manifests: verifying signed YAML manifests (sigstore) with attestors, ignoreFields, dryRun
topic::kyverno::validate::existing     # existing violations: an UPDATE of a resource that already violates (validate.allowExistingViolations; set false to block), DELETE requests, results for existing resources only from the background scan
```

---

## Mutation Rules

```
topic::kyverno::mutate::strategic-merge # mutate.patchStrategicMerge: an overlay patch; lists of maps merged by name, add-if-not-present +(key), conditional anchors (key) inside a patch
topic::kyverno::mutate::json-patch      # mutate.patchesJson6902: RFC 6902 operations add, remove, replace, copy, move, test; paths with ~1 for / and ~0 for ~ in keys, /- to append; when to use it instead of a strategic merge
topic::kyverno::mutate::foreach         # mutate.foreach: list, order Ascending/Descending (Descending for removals by index), patchStrategicMerge or patchesJson6902 per element, element and elementIndex
topic::kyverno::mutate::existing        # mutating existing resources: mutate.targets (apiVersion, kind, namespace, name, selector, preconditions on target.*), mutate.mutateExistingOnPolicyUpdate, the background controller and its RBAC
topic::kyverno::mutate::order           # mutation order: rules within a policy in order, each seeing the previous patch; mutation before validation; idempotent patches; the result shown by kubectl apply --dry-run=server -o yaml
topic::kyverno::mutate::common          # typical mutations: default labels, securityContext, and resources, imagePullPolicy, rewriting images to a mirror registry, defaultRegistry on short image names
```

---

## Generation Rules

```
topic::kyverno::generate::data        # generate.data: apiVersion, kind, name, namespace, and an inline resource, e.g. a default-deny NetworkPolicy, ResourceQuota, or RoleBinding for each new Namespace
topic::kyverno::generate::clone       # generate.clone (namespace, name) copies one source; cloneList (namespace, kinds such as v1/Secret, selector) copies several, e.g. a registry pull Secret into new namespaces
topic::kyverno::generate::foreach     # generate.foreach: one generated resource per element of a list
topic::kyverno::generate::synchronize # synchronize: true keeps the downstream in step (edits reverted, deletes recreated, source changes propagated), false generates once; generate.orphanDownstreamOnPolicyDelete (default false)
topic::kyverno::generate::existing    # generate.generateExisting (default false): also generate for triggers that existed before the policy; spec.generateExisting deprecated
topic::kyverno::generate::processing  # how generation runs: an UpdateRequest per trigger (kubectl get updaterequests -n kyverno) handled by the background controller, retries, what deleting the trigger or the policy does
topic::kyverno::generate::permissions # the RBAC the background controller needs for each generated kind (aggregate-to-background-controller), a policy refused at creation when it lacks them, --protectManagedResources
```

---

## Image Verification Rules

```
topic::kyverno::verify-images::rule         # verifyImages: imageReferences and skipImageReferences (wildcards), type (Cosign, SigstoreBundle, Notary), required (default true), failureAction, repository; containers, initContainers, ephemeralContainers checked
topic::kyverno::verify-images::keys         # attestors[].entries[].keys: publicKeys (PEM, a Secret, or KMS), signatureAlgorithm, rekor (url, ignoreTlog), ctlog (ignoreSCT); count of attestors that must verify
topic::kyverno::verify-images::keyless      # keyless: subject or subjectRegExp, issuer or issuerRegExp (e.g. https://token.actions.githubusercontent.com), additionalExtensions, rekor; Fulcio certificates and the Rekor transparency log
topic::kyverno::verify-images::certificates # certificates attestors (cert, certChain, rekor, ctlog) for X.509 signatures; Notary (notation) signatures with type Notary and a trusted certificate
topic::kyverno::verify-images::attestations # attestations: type or predicateType (an in-toto predicate: SLSA provenance, CycloneDX SBOM, vulnerability scan), attestors, conditions on the predicate; signed metadata about an image
topic::kyverno::verify-images::digest       # mutateDigest (replace the tag with the verified digest, default true), verifyDigest (default true), the annotation that records a verified image; why a tag is not enough
topic::kyverno::verify-images::credentials  # private registries and performance: imageRegistryCredentials (helpers, secrets), --imagePullSecrets, the verification cache (--imageVerifyCacheEnabled, --imageVerifyCacheTTLDuration), TUF roots (--tufRoot) for a private Sigstore
```

---

## Autogen

```
topic::kyverno::autogen::pod-controllers # autogen: rules written for Pods also applied to Deployment, DaemonSet, StatefulSet, Job, CronJob, ReplicaSet, ReplicationController; generated rules autogen-<rule> and autogen-cronjob-<rule> in status.autogen.rules
topic::kyverno::autogen::control         # the annotation pod-policies.kyverno.io/autogen-controllers (a list such as Deployment,Job, or none); skipped when match or exclude uses names, selector, or annotations; CEL spec.autogen.podControllers; custom workload CRDs (1.20)
topic::kyverno::autogen::effects         # what autogen changes: a Pod rule rejects the Deployment at creation, not its Pods later; exceptions and tests must name the autogen-* rules too; reports on the controller, not the Pod
```

---

## Background Scans

```
topic::kyverno::background::scan     # background scans: the reports controller re-evaluates existing resources when a policy or resource changes and every --backgroundScanInterval (1h); results go to reports, nothing is blocked or changed
topic::kyverno::background::settings # spec.background (default true) vs spec.admission, --backgroundScan, --backgroundScanWorkers, --skipResourceFilters; CEL evaluation.background.enabled
topic::kyverno::background::limits   # what a background scan can't see: there is no admission request, so request.userInfo, roles, clusterRoles, and serviceAccountName are missing; rules that use them need background: false
```

---

## Cleanup

```
topic::kyverno::cleanup::cleanup-policy  # CleanupPolicy and ClusterCleanupPolicy (kyverno.io/v2): schedule (cron), match, exclude, conditions, context, deletionPropagationPolicy; not executed from 1.20
topic::kyverno::cleanup::ttl-label       # the cleanup.kyverno.io/ttl label: a duration (5m, 4h, 1d) or an ISO 8601 time on any resource; removed by the cleanup controller, --ttlReconciliationInterval (1m), cleanup.kyverno.io/propagation-policy
topic::kyverno::cleanup::deleting-policy # DeletingPolicy (policies.kyverno.io/v1): schedule (cron, 1-minute granularity), matchConstraints, conditions (CEL), variables, deletionPropagationPolicy Orphan/Background/Foreground; NamespacedDeletingPolicy
topic::kyverno::cleanup::permissions     # the cleanup controller needs get, list, watch, and delete for each kind it removes: a ClusterRole labelled rbac.kyverno.io/aggregate-to-cleanup-controller; the same for the TTL label
```

---

## CEL Policies

```
topic::kyverno::cel::language                # CEL in Kyverno: object, oldObject, request, namespaceObject, variables; has(), all, exists, exists_one, map, filter, optional ?. and orValue, string and list functions; type errors at admission
topic::kyverno::cel::validating-policy       # ValidatingPolicy: matchConstraints, matchConditions, variables (variables.<name>), validations (expression, message, messageExpression, reason), auditAnnotations, validationActions Deny/Audit/Warn, failurePolicy
topic::kyverno::cel::evaluation              # spec.evaluation: admission.enabled, background.enabled, mode Kubernetes or JSON (non-Kubernetes payloads, evaluated through the CLI); webhookConfiguration.timeoutSeconds (10, 1–30)
topic::kyverno::cel::mutating-policy         # MutatingPolicy: mutations[].patchType ApplyConfiguration (applyConfiguration.expression returning Object{…}) or JSONPatch (jsonPatch.expression, JSONPatch{op, path, value}, jsonpatch.escapeKey), reinvocationPolicy Never/IfNeeded, JSON mode (1.20)
topic::kyverno::cel::mutate-existing         # a MutatingPolicy for existing resources: evaluation.mutateExisting.enabled, targetMatchConstraints (resourceRules, namespaceSelector, expression), targetMatchConditions, subresource targets such as pods/resize
topic::kyverno::cel::generating-policy       # GeneratingPolicy: generate[].expression with generator.Apply(namespace, [objects]) or template (value, interpolate cel, (( )) placeholders), evaluation.synchronize and generateExisting, orphanDownstreamOnPolicyDelete; cloning with resource.Get
topic::kyverno::cel::image-validating-policy # ImageValidatingPolicy: matchImageReferences (glob, expression), images for custom resources, validationConfigurations (mutateDigest, verifyDigest, required), credentials (providers, secrets)
topic::kyverno::cel::image-verification      # verifying in an ImageValidatingPolicy: attestors (cosign key, keyless identities, certificate, ctlog, tuf; notary certs, tsaCerts), attestations (intoto type, referrer type), verifyImageSignatures, verifyAttestationSignatures, extractPayload
topic::kyverno::cel::libraries               # Kyverno's CEL libraries: resource.Get/List/Post, http.Get/Post/Client, image() and isImage, image.GetMetadata, globalContext.Get, parseServiceAccount, hash, math.round, random, listObjToMap, json, yaml, time, x509.decode
topic::kyverno::cel::namespaced              # the Namespaced* kinds (NamespacedValidatingPolicy, NamespacedMutatingPolicy, …): only resources in their own namespace, generation only there, HTTP calls off unless --allowHTTPInNamespacedPolicies
topic::kyverno::cel::native-policies         # spec.autogen.validatingAdmissionPolicy.enabled and mutatingAdmissionPolicy.enabled: generate a native VAP or MAP from the policy, exclusive with podControllers; reports on native VAPs (--validatingAdmissionPolicyReports)
topic::kyverno::cel::migration               # moving a ClusterPolicy to CEL: validate → ValidatingPolicy, mutate → MutatingPolicy, generate → GeneratingPolicy, verifyImages → ImageValidatingPolicy, cleanup → DeletingPolicy, match → matchConstraints, preconditions → matchConditions, JMESPath → CEL
```

---

## Policy Exceptions

```
topic::kyverno::exceptions::enable       # PolicyExceptions are off by default: --enablePolicyException and --exceptionNamespace (required; "*" for any namespace); RBAC on who may create them
topic::kyverno::exceptions::legacy       # kyverno.io/v2 PolicyException: exceptions[] (policyName, ruleNames, including autogen-* names), match any/all, conditions, podSecurity (controlName, images, restrictedField, values); not executed from 1.20
topic::kyverno::exceptions::cel          # policies.kyverno.io/v1 PolicyException: policyRefs (name, kind), matchConditions, images (exceptions.allowedImages), allowedValues (exceptions.allowedValues), reportResult pass instead of skip
topic::kyverno::exceptions::compensating # compensating controls (1.20): spec.validations that must all hold before the exception applies, ValidatingPolicy only; no native VAP generated for a policy they reference
topic::kyverno::exceptions::governance   # exceptions as a process: one namespace for them, reviewed in Git, visible as skip in reports, kyverno apply --generate-exceptions with --generated-exception-ttl; an exception vs an exclude block
```

---

## Policy Reports

```
topic::kyverno::reports::policy-report   # PolicyReport (namespaced, polr) and ClusterPolicyReport (cpolr) in wgpolicyk8s.io/v1alpha2: results per resource and rule, summary pass/fail/warn/error/skip; kubectl get polr -A -o wide
topic::kyverno::reports::sources         # where results come from: admission (Audit results, --admissionReports; requests denied in Enforce are not reported) and background scans; EphemeralReport and ClusterEphemeralReport (reports.kyverno.io/v1) aggregated by the reports controller
topic::kyverno::reports::config          # --policyReports, --allowedResults, --enableReporting, --aggregateReports, the reports.kyverno.io/disabled label on a policy, reports-server (reportsServer.enabled) for large clusters
topic::kyverno::reports::openreports     # OpenReports: openreports.io/v1alpha1 Report and ClusterReport, enabled with --openreportsEnabled or openreports.enabled (default off), the successor of the wgpolicyk8s API
topic::kyverno::reports::policy-reporter # Policy Reporter: a UI over PolicyReports, Prometheus metrics, and notifications (Slack and others)
topic::kyverno::reports::events          # Kubernetes events Kyverno emits: PolicyViolation, PolicyApplied, PolicySkipped, PolicyError; --omitEvents (default PolicyApplied,PolicySkipped), generateSuccessEvents
```

---

## Metrics and Monitoring

```
topic::kyverno::metrics::endpoint    # /metrics on port 8000 (--metricsPort) of each controller, the metrics Services (<controller>.metricsService.create), a ServiceMonitor (serviceMonitor.enabled), --disableMetrics
topic::kyverno::metrics::policy      # policy metrics: kyverno_policy_results (label rule_result), kyverno_policy_execution_duration_seconds, kyverno_policy_rule_info_total, kyverno_policy_changes_total; kyverno_validating_policy_results_total and the other per-type names (1.20)
topic::kyverno::metrics::admission   # kyverno_admission_requests_total and kyverno_admission_review_duration_seconds: labels request_allowed, resource_request_operation, resource_kind; a p99 latency alert
topic::kyverno::metrics::controllers # kyverno_controller_reconcile_total, _requeue_total, _drop_total, kyverno_client_queries_total, kyverno_http_requests_total, kyverno_ttl_controller_deletedobjects, kyverno_info
topic::kyverno::metrics::labels      # result labels: policy_name, policy_validation_mode (Audit/Deny), policy_background_mode, execution_cause (admission_request/background_scan), result pass/fail/warning/error/skip; label cardinality
topic::kyverno::metrics::config      # metricsConfig and the kyverno-metrics ConfigMap: namespaces include and exclude, bucketBoundaries, metricsExposure per metric (enabled, disabledLabelDimensions)
topic::kyverno::metrics::otel        # --otelConfig prometheus (default) or grpc to an OpenTelemetry collector (--otelCollector, --transportCreds); tracing --enableTracing, --tracingAddress, --tracingPort; the Grafana dashboard (grafana.enabled), prometheusRule
```

---

## Troubleshooting

```
topic::kyverno::troubleshoot::api-blocked # the API server blocked by an unavailable Kyverno (failurePolicy Fail, webhook timeouts): delete Kyverno's webhook configurations, keep kube-system excluded, scale the admission controller back up
topic::kyverno::troubleshoot::not-applied # a policy that does nothing: not Ready, match or exclude off, resourceFilters, the webhook rules, an exception, Audit instead of Enforce, autogen skipped, a legacy policy left NotReady under 1.20
topic::kyverno::troubleshoot::debugging   # reading Kyverno: kubectl logs of each controller, --v=4 and higher, --dumpPayload, events on the resource and the policy, the policy status, kyverno apply against the same resource
topic::kyverno::troubleshoot::performance # slow admission: webhook latency and timeouts, the cost of apiCall and context entries, admission replicas and resources, --clientRateLimitQPS, report volume and reports-server
```

---

## Patterns

```
topic::kyverno::patterns::rollout        # introducing a policy: Audit first, read the reports, fix the violators, then Enforce; failurePolicy Ignore at first; per-namespace overrides; Warn to announce a change
topic::kyverno::patterns::pod-security   # the Pod Security Standards with Kyverno vs Pod Security Admission: exemptions per image and per control, reports on existing Pods, mutating Pods into compliance
topic::kyverno::patterns::multi-tenancy  # namespace defaults on creation (NetworkPolicy, ResourceQuota, LimitRange, RoleBinding), labels required on Namespaces, limits on what tenants may create, Policy vs ClusterPolicy for tenants
topic::kyverno::patterns::supply-chain   # signed images only, required attestations (SBOM, SLSA provenance, vulnerability scan), digest pinning, allowed registries
topic::kyverno::patterns::policy-as-code # policies in Git: kyverno test in CI, kyverno apply against rendered manifests (helm template, kustomize build), policies and exceptions delivered by GitOps
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Kyverno

Kyverno decks stop at `bloom::remember`: the symbol of each anchor, a flag's default, the API group of a kind. What
goes wrong at work is predicting what a policy does to a given resource: whether a rule passes, fails, or is skipped,
why a policy that looks right never fires, why a `generate` rule stopped creating resources, why a Deployment is
rejected by a rule written for Pods. That needs `bloom::apply` cards (write the rule or the `ValidatingPolicy` that
enforces a requirement), `bloom::analyze` cards (given a policy and a resource, say the result and why; trace a broken
`generate` rule through its UpdateRequests and the background controller's RBAC), and `bloom::evaluate` cards that
weigh a pattern against `deny` against CEL, Audit against Enforce, a `ClusterPolicy` against its CEL replacement, and
Kyverno against the native ValidatingAdmissionPolicy.

| Level               | Example card type                                                                                                                                     |
|---------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which anchor in a Kyverno `patchStrategicMerge` adds a field only when the resource doesn't already have it?                                          |
| `bloom::understand` | Why can't a Kyverno rule that reads `request.userInfo` run in a background scan?                                                                      |
| `bloom::apply`      | Write a ValidatingPolicy that denies Pods whose containers use the `latest` tag or no tag                                                             |
| `bloom::analyze`    | A `generate` rule with `synchronize: true` no longer creates the NetworkPolicy in new namespaces. List the causes and how to check each               |
| `bloom::evaluate`   | Allowed registries are listed in a ConfigMap. A `deny` rule with a `configMap` context, or a ValidatingPolicy with `resource.Get`? Justify the choice |
