# AWS Tag Taxonomy

Tag taxonomy for Amazon Web Services, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::aws` — all AWS knowledge lives under this single root.
Search with `tag:topic::aws*` to find every card in the ecosystem.

**Scope:** AWS services and concepts: the account model and IAM, architecture patterns, VPC and hybrid networking,
compute (EC2, containers, serverless), storage, databases, messaging, developer tools and CloudFormation, monitoring
and operations, resilience and disaster recovery, security, data and analytics, machine learning and AI, SAP on AWS,
end-user and IoT services, migration, and cost management. Tools that are not AWS-specific (Terraform, Kubernetes,
Docker) live in their own files; this file holds only the AWS-side view of them.

**Version:** AWS changes continuously; service availability was checked on 2026-12-12 against the
[AWS lifecycle lists](https://docs.aws.amazon.com/general/latest/gr/service-lifecycle.html). A comment says "closed to
new customers" where AWS has put a service or feature in maintenance.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
IAM, networking, compute, ML, and data each justify a third level throughout.

**Related files:**

- `ai.md` — `topic::ai::*` owns the vendor-neutral ML and generative AI concepts (metrics, prompt engineering, RAG,
  fine-tuning, agents); this file keeps the AWS services and the AWS side of those concepts (`ai::*`)
- `observability.md` — `topic::obs::*` owns Prometheus, Grafana, and OpenTelemetry; this file keeps the AWS-managed
  versions (`managed-grafana`, `adot`)
- `kubernetes.md` — `topic::k8s::*` owns Kubernetes itself; this file holds only the EKS side (`containers::eks`)

---

## Table of Contents

- [Cloud Concepts and Account Model](#cloud-concepts-and-account-model)
- [Architecture Patterns](#architecture-patterns)
- [IAM and Identity](#iam-and-identity)
- [Networking — VPC](#networking--vpc)
- [Networking — Advanced and Hybrid](#networking--advanced-and-hybrid)
- [Compute — EC2](#compute--ec2)
- [Compute — Containers](#compute--containers)
- [Compute — Serverless](#compute--serverless)
- [Storage](#storage)
- [Databases](#databases)
- [Messaging and Eventing](#messaging-and-eventing)
- [Developer Tools and CI/CD](#developer-tools-and-cicd)
- [Infrastructure as Code](#infrastructure-as-code)
- [Monitoring, Observability, and Operations](#monitoring-observability-and-operations)
- [Resilience and Disaster Recovery](#resilience-and-disaster-recovery)
- [Security and Compliance](#security-and-compliance)
- [Data Engineering and Analytics](#data-engineering-and-analytics)
- [Machine Learning and AI](#machine-learning-and-ai)
- [SAP on AWS](#sap-on-aws)
- [End-User, IoT, and Business Services](#end-user-iot-and-business-services)
- [Migration and Transfer](#migration-and-transfer)
- [Cost Management](#cost-management)
- [Bloom's Guidance](#blooms-guidance)

---

## Cloud Concepts and Account Model

```
topic::aws::core::regions             # regions, AZs, local zones, wavelength zones, edge locations
topic::aws::core::account             # root account, root-only tasks, root user protection (MFA, no access keys), account ID, management account
topic::aws::core::organizations       # OU structure, SCPs, tag and backup policies, consolidated billing, RI sharing, delegated admin
topic::aws::core::control-tower       # landing zone, Account Factory, preventive/detective/proactive controls, drift
topic::aws::core::service-quotas      # Service Quotas, default vs applied quota, increase requests, quota alarms, throttling
topic::aws::core::pricing             # on-demand, reserved, savings plans, spot, free tier
topic::aws::core::cloud-economics     # elasticity, agility, economies of scale, fixed vs variable cost, TCO, BYOL, cloud/hybrid/on-prem models
topic::aws::core::shared-responsibility # AWS vs customer responsibility boundary, compliance model
topic::aws::core::cli                 # aws CLI install, configure, profiles, --output, --query (JMESPath), CloudShell, Management Console
topic::aws::core::sdk                 # SDK clients, credential chain, retry/backoff, pagination
topic::aws::core::arns                # ARN format: arn:partition:service:region:account:resource
topic::aws::core::well-architected    # six pillars: OpEx, Security, Reliability, PerfEff, Cost, Sustainability; Well-Architected Tool, lenses
topic::aws::core::support-plans       # Basic, Business Support+, Enterprise, Unified Operations; Developer/Business/On-Ramp end 2027-01-01
topic::aws::core::technical-resources # re:Post, Knowledge Center, Prescriptive Guidance, Professional Services, Partner Network, Marketplace, Trust & Safety
topic::aws::core::license-manager     # License Manager, license rules, BYOL tracking, dedicated hosts
```

---

## Architecture Patterns

```
topic::aws::architecture::decoupling        # loose vs tight coupling, sync vs async, queues, pub/sub, stateless apps with external state, multi-tier
topic::aws::architecture::event-driven      # idempotency, ordering, delivery guarantees, fan-out, choosing SQS/SNS/EventBridge/Kinesis
topic::aws::architecture::fault-handling    # retry with exponential backoff and jitter, circuit breaker, bulkhead, rate limiting, graceful degradation
topic::aws::architecture::multi-tenancy     # silo vs pool vs bridge, tenant isolation, tenant context in Cognito, per-tenant keys, row-level security
topic::aws::architecture::modernization     # strangler fig, microservices decomposition, containerizing legacy apps, serverless adoption
topic::aws::architecture::service-selection # choosing compute, storage (object/block/file), and database type; managed vs self-hosted on EC2; caching layer
```

---

## IAM and Identity

```
topic::aws::iam::concepts             # identity vs resource policies, evaluation logic, explicit deny wins
topic::aws::iam::users-groups         # IAM user, group, access keys, password policy, MFA
topic::aws::iam::roles                # IAM role, trust policy, assume-role, STS, session duration
topic::aws::iam::cross-account        # cross-account role, external ID (confused deputy), session policies, role chaining
topic::aws::iam::roles-anywhere       # IAM Roles Anywhere, trust anchor, profile, X.509 certificates, workloads outside AWS
topic::aws::iam::policies             # inline vs managed policies, JSON: Effect/Action/Resource/Condition
topic::aws::iam::policies::conditions # Condition operators: StringEquals, IpAddress, aws:RequestedRegion, MFA
topic::aws::iam::abac                 # attribute-based access control, aws:PrincipalTag, aws:ResourceTag, session tags, RBAC vs ABAC
topic::aws::iam::permission-boundary  # permission boundary: max allowed, not a grant, delegation use cases
topic::aws::iam::service-roles        # EC2 instance profile, Lambda execution role, ECS task role
topic::aws::iam::federation           # SAML 2.0, OIDC federation, IAM Identity Center (SSO), Web Identity
topic::aws::iam::scp                  # Service Control Policy, org-wide guardrails, not a grant
topic::aws::iam::rcp                  # Resource Control Policy, limits on resource access org-wide, SCP vs RCP
topic::aws::iam::data-perimeter       # aws:PrincipalOrgID, aws:ResourceOrgID, aws:SourceVpce, VPC endpoint policies, trusted identities/resources/networks
topic::aws::iam::access-analyzer      # IAM Access Analyzer, unused access, external access findings
topic::aws::iam::cognito              # user pools (authn), identity pools (authz/federation), app clients
topic::aws::iam::cognito::advanced    # hosted UI, custom auth flows, user migration Lambda trigger
topic::aws::iam::verified-permissions # Amazon Verified Permissions, Cedar policies, policy store, application authorization
topic::aws::iam::verified-access      # AWS Verified Access, zero-trust application access without a VPN, trust providers
topic::aws::iam::directory-service    # Managed Microsoft AD, AD Connector, trust relationships, Simple AD (closed to new customers)
```

---

## Networking — VPC

```
topic::aws::vpc::basics               # VPC, CIDR block, default VPC, tenancy
topic::aws::vpc::subnets              # public vs private subnet, subnet CIDR, AZ placement
topic::aws::vpc::ipam                 # VPC IP Address Manager, pools, CIDR allocation, overlap detection, org-wide IP planning
topic::aws::vpc::routing              # route table, main vs custom, local route, internet gateway route
topic::aws::vpc::igw                  # Internet Gateway, attaching to VPC, public IP requirement
topic::aws::vpc::nat                  # NAT Gateway vs NAT Instance, Elastic IP, AZ consideration
topic::aws::vpc::security-groups      # stateful, inbound/outbound rules, referencing other SGs
topic::aws::vpc::nacl                 # stateless, numbered rules, allow/deny, ephemeral ports
topic::aws::vpc::sg-vs-nacl           # stateful vs stateless comparison, when each applies
topic::aws::vpc::peering              # VPC peering, non-transitive, cross-account, route tables required
topic::aws::vpc::transit-gateway      # TGW, hub-and-spoke, route tables, attachments, inter-region peering
topic::aws::vpc::endpoints            # interface endpoints (PrivateLink), gateway endpoints (S3/DynamoDB)
topic::aws::vpc::lattice              # VPC Lattice, service network, services, target groups, auth policies, cross-VPC service mesh
topic::aws::vpc::flow-logs            # VPC Flow Logs, S3/CW destination, ACCEPT/REJECT, troubleshooting
topic::aws::vpc::dns                  # Route 53 Resolver, inbound/outbound endpoints, forwarding rules, split-horizon DNS, enableDnsSupport/Hostnames, DHCP options
topic::aws::route53                   # hosted zones, record types (A/CNAME/ALIAS), health checks, routing policies
topic::aws::route53::routing          # simple, weighted, latency, failover, geolocation, geoproximity, multivalue
topic::aws::cloudfront                # distribution, origins, origin groups (failover), behaviors, cache policy, Origin Shield, OAC, Lambda@Edge
topic::aws::cloudfront::security      # geo-restriction, WAF integration, signed URLs/cookies, field-level encryption
topic::aws::cloudfront::functions     # CloudFront Functions vs Lambda@Edge, viewer vs origin events, URL rewrites, header changes
```

---

## Networking — Advanced and Hybrid

```
topic::aws::vpc::ipv6                 # dual-stack, egress-only IGW, IPv6 CIDR assignment
topic::aws::direct-connect            # dedicated/hosted connection, VIF types (public/private/transit), BGP
topic::aws::direct-connect::resilience # LAG, redundant connections, Direct Connect Gateway, SiteLink
topic::aws::vpn                       # Site-to-Site VPN, customer gateway, virtual private gateway, accelerated VPN
topic::aws::vpn::client               # Client VPN endpoint, mutual auth, SAML federation, split-tunnel
topic::aws::vpc::network-firewall     # AWS Network Firewall, stateful rules, Suricata-compatible, centralized inspection
topic::aws::globalaccelerator         # anycast IPs, endpoint groups, traffic dials, health-based routing
topic::aws::cloud-wan                 # AWS Cloud WAN, core network policy, segments, attachments, Cloud WAN vs Transit Gateway
topic::aws::elb::advanced             # TLS termination, ALB redirect rules, NLB static IPs, GWLB GENEVE
topic::aws::vpc::sharing              # Resource Access Manager (RAM), VPC sharing, shared subnets
topic::aws::vpc::private-nat          # private NAT Gateway, cross-VPC private routing, overlapping CIDRs
```

---

## Compute — EC2

```
topic::aws::ec2::instance-types       # families (C/M/R/T/P/G/Inf/Trn), generation, size, Graviton (Arm), burstable T-series credits
topic::aws::ec2::amis                 # AMI anatomy, EBS-backed vs instance-store, copy, sharing, Golden AMI pattern
topic::aws::ec2::image-builder        # EC2 Image Builder, pipeline, recipe, components, tests, AMI and container image distribution
topic::aws::ec2::storage              # EBS volumes, types (gp3/gp2/io2/st1/sc1), EBS vs instance store, IOPS/throughput, hibernation (RAM to root EBS)
topic::aws::ec2::networking           # ENI, Elastic IP, placement groups (cluster/spread/partition), EFA
topic::aws::ec2::user-data            # user-data scripts, cloud-init, run-once vs always
topic::aws::ec2::metadata             # IMDS v1 vs v2 (token-based), IMDSv2 enforcement, categories
topic::aws::ec2::auto-scaling         # ASG, launch template, scaling policies (target tracking/step/scheduled/predictive), health checks
topic::aws::ec2::auto-scaling::lifecycle # lifecycle hooks, warm pools, instance refresh, scale-in protection
topic::aws::ec2::auto-scaling::application # Application Auto Scaling: ECS services, DynamoDB, Aurora replicas, Lambda provisioned concurrency
topic::aws::ec2::load-balancing       # ALB (L7), NLB (L4), CLB (legacy), Gateway LB
topic::aws::ec2::load-balancing::alb  # listeners, rules, target groups, sticky sessions, WAF integration, Lambda targets
topic::aws::ec2::pricing              # on-demand, reserved (standard/convertible), savings plans, spot, dedicated hosts/instances, capacity reservations
topic::aws::ec2::spot                 # spot instances, spot fleets, interruption handling, mixed instances policy
topic::aws::ec2::systems-manager      # SSM Agent, Session Manager, Run Command, Patch Manager, Parameter Store
topic::aws::batch                     # AWS Batch, job definition, job queue, compute environment, array jobs, Batch vs Lambda
topic::aws::outposts                  # AWS Outposts racks and servers, local gateway, service link, on-premises low latency and residency
topic::aws::lightsail                 # Lightsail, bundled VPS with a fixed monthly price, Lightsail vs EC2
```

---

## Compute — Containers

```
topic::aws::containers::ecr           # ECR repositories, image URI, lifecycle policies, image scanning (Basic/Enhanced)
topic::aws::containers::ecs           # ECS cluster, task definition, service, Fargate vs EC2 launch type, rolling updates, Copilot CLI
topic::aws::containers::ecs::networking # awsvpc mode, task ENI, security groups per task, Service Connect
topic::aws::containers::ecs::iam      # task execution role vs task role, secrets injection from SSM/Secrets Manager
topic::aws::containers::ecs::scaling  # service auto scaling, capacity providers, Fargate Spot, managed scaling, task replacement
topic::aws::containers::eks           # EKS cluster, managed node groups, Fargate profiles, add-ons, control plane logging
topic::aws::containers::eks::networking # VPC CNI, pod IPs from subnet, security groups for pods, load balancer controller
topic::aws::containers::eks::iam      # IRSA (IAM Roles for Service Accounts), OIDC provider, pod identity
topic::aws::containers::eks::scaling  # Horizontal Pod Autoscaler, Cluster Autoscaler, Karpenter, Fargate profiles, multi-cluster
topic::aws::containers::anywhere      # ECS Anywhere, EKS Anywhere, EKS Distro, containers on on-premises hardware
topic::aws::containers::app-runner    # App Runner (closed to new customers) — deploy from container or source, auto-scaling, VPC connector
```

---

## Compute — Serverless

```
topic::aws::lambda::basics            # function, handler, runtime, deployment package, container image
topic::aws::lambda::invocation        # synchronous, asynchronous, event source mapping (SQS/Kinesis/DDB)
topic::aws::lambda::lifecycle         # cold start, init/restore/invoke phases, execution environment reuse, SnapStart
topic::aws::lambda::config            # memory (CPU scales with it), timeout, environment variables, concurrency, reserved/provisioned
topic::aws::lambda::versions          # versions, $LATEST, aliases, weighted aliases, traffic shifting, rollback
topic::aws::lambda::networking        # VPC config, ENI provisioning, internet access from VPC Lambda, endpoints
topic::aws::lambda::layers            # Lambda layers, shared libraries, version pinning, extensions
topic::aws::lambda::storage           # /tmp ephemeral storage, EFS mount, choosing between /tmp, EFS, S3, and layers
topic::aws::lambda::destinations      # async retries and event age, destinations, on-success/on-failure, DLQ vs destination
topic::aws::lambda::security          # resource-based policy, function URL auth, code signing, env var encryption
topic::aws::lambda::durable           # durable functions, steps, waits, checkpoint and replay, durable functions vs Step Functions
topic::aws::api-gateway               # REST API vs HTTP API vs WebSocket, stages, canary deployments, throttling
topic::aws::api-gateway::integrations # proxy vs non-proxy, mapping templates, request validation, mock integration, stage variables, custom domains, caching
topic::aws::api-gateway::auth         # Cognito authorizer, Lambda authorizer (token/request), IAM auth, mutual TLS
topic::aws::step-functions            # state machine, states (Task/Choice/Wait/Map/Parallel), Express vs Standard
topic::aws::step-functions::patterns  # saga pattern, parallel fan-out, wait-for-callback (.waitForTaskToken)
topic::aws::elastic-beanstalk         # PaaS, environments (web/worker), deployment policies, .ebextensions
topic::aws::elastic-beanstalk::deploy # all-at-once, rolling, rolling with additional batch, immutable, blue/green
```

---

## Storage

```
topic::aws::s3::basics                # bucket, object, key, region, global namespace uniqueness
topic::aws::s3::access                # bucket policy, ACL (legacy), Block Public Access, presigned URLs, Requester Pays
topic::aws::s3::access-points         # S3 Access Points, access point policy, VPC-only access points, Multi-Region Access Points
topic::aws::s3::storage-classes       # Standard, Intelligent-Tiering, Standard-IA, One Zone-IA, Glacier tiers
topic::aws::s3::lifecycle             # lifecycle rules, transition actions, expiration, version markers
topic::aws::s3::versioning            # versioning states, delete markers, MFA delete
topic::aws::s3::replication           # CRR vs SRR, replication rules, existing objects, ownership override
topic::aws::s3::encryption            # SSE-S3, SSE-KMS, SSE-C, client-side, default encryption, DSSE-KMS
topic::aws::s3::performance           # multipart upload, transfer acceleration, S3 prefix parallelism
topic::aws::s3::events                # event notifications → SNS/SQS/Lambda, EventBridge integration
topic::aws::s3::object-lock           # WORM, Compliance vs Governance mode, retention periods, legal hold
topic::aws::s3::tables                # S3 Tables, table buckets, Apache Iceberg, compaction, snapshots, schema evolution, time travel
topic::aws::s3::select                # S3 Select / Glacier Select (closed to new customers) — query object content in-place
topic::aws::ebs                       # EBS snapshots, snapshot lock, Data Lifecycle Manager, encryption, cross-region copy, fast snapshot restore
topic::aws::efs                       # EFS, NFS protocol, performance modes, throughput modes, lifecycle policies, access points
topic::aws::fsx                       # FSx for Windows (SMB/AD), FSx for Lustre (HPC/S3), FSx for NetApp ONTAP, FSx for OpenZFS
topic::aws::storage-gateway           # File GW (S3-backed NFS/SMB), Volume GW (iSCSI), Tape GW
topic::aws::datasync                  # scheduled transfers, agent deployment, NFS/SMB/S3/EFS/FSx
```

---

## Databases

```
topic::aws::rds::basics               # RDS engines, DB instance, Multi-AZ, read replicas, automated backups, storage auto scaling, reserved DB instances
topic::aws::rds::multi-az             # synchronous standby, automatic failover, DNS CNAME flip
topic::aws::rds::read-replicas        # asynchronous replication, cross-region, promote to standalone
topic::aws::rds::aurora               # Aurora cluster, writer/reader endpoints, Aurora Serverless v2, I/O-Optimized vs Standard
topic::aws::rds::aurora::global       # Aurora Global Database, RPO < 1s, RTO < 1 min, cross-region
topic::aws::rds::proxy                # RDS Proxy, connection pooling, IAM auth, failover improvement
topic::aws::rds::performance          # Performance Insights, Enhanced Monitoring, slow query log
topic::aws::dynamodb::basics          # table, item, attribute, partition key, sort key, on-demand capacity
topic::aws::dynamodb::indexes         # GSI vs LSI — key differences, sparse index pattern
topic::aws::dynamodb::reads           # eventually vs strongly consistent, GetItem, Query, Scan, projection
topic::aws::dynamodb::capacity        # RCU/WCU math, provisioned vs on-demand, auto-scaling, adaptive capacity
topic::aws::dynamodb::streams         # DynamoDB Streams, Lambda trigger, change data capture, shard iterator
topic::aws::dynamodb::transactions    # TransactWriteItems, TransactGetItems, all-or-nothing, 100-item limit, idempotency token
topic::aws::dynamodb::advanced        # DAX (in-memory cache), TTL, global tables (multi-region active-active)
topic::aws::elasticache               # Redis vs Memcached, cluster mode, Multi-AZ, lazy loading vs write-through
topic::aws::memorydb                  # Amazon MemoryDB, durable in-memory primary database, MemoryDB vs ElastiCache, vector search
topic::aws::redshift                  # columnar storage, cluster vs Serverless, distribution styles, sort keys, WLM, table locks, AQUA
topic::aws::redshift::loading         # COPY and UNLOAD, Redshift Spectrum, federated query, materialized views, Data API
topic::aws::redshift::data-sharing    # datashares across clusters and accounts, users/groups/roles, GRANT, row- and column-level security
topic::aws::neptune                   # graph database, property graph (Gremlin) vs RDF (SPARQL), use cases
topic::aws::opensearch                # OpenSearch Service, index, shard, replica, Dashboards, UltraWarm, k-NN vector search
topic::aws::documentdb                # MongoDB-compatible, cluster, instance types, change streams
topic::aws::keyspaces                 # Apache Cassandra-compatible, serverless, CQL, capacity modes
topic::aws::timestream                # time-series DB, memory/magnetic store, scheduled queries; LiveAnalytics (closed to new customers) vs InfluxDB
```

---

## Messaging and Eventing

```
topic::aws::sqs::basics               # Standard vs FIFO, message lifecycle, visibility timeout, long polling
topic::aws::sqs::dlq                  # DLQ, maxReceiveCount, redrive policy, DLQ redrive back
topic::aws::sqs::fifo                 # FIFO ordering, deduplication ID, message group ID, batching
topic::aws::sns::basics               # topic, subscriptions, fan-out pattern, message filtering, FIFO topics
topic::aws::sns::fanout               # SNS → multiple SQS queues, fan-out architecture pattern
topic::aws::kinesis::streams          # shard, partition key, sequence number, retention, KCL, enhanced fan-out
topic::aws::kinesis::firehose         # Amazon Data Firehose (formerly Kinesis Data Firehose), dynamic partitioning, buffering, S3/Redshift/OpenSearch
topic::aws::kinesis::analytics        # Managed Service for Apache Flink (formerly Kinesis Data Analytics); the SQL edition is shut down
topic::aws::msk                       # Amazon MSK (Managed Kafka), broker, topic, partition, MSK Connect, Serverless
topic::aws::mq                        # Amazon MQ, ActiveMQ vs RabbitMQ, broker types, AMQP/STOMP/MQTT
topic::aws::eventbridge               # event bus (default/custom/partner), rules, event pattern, targets
topic::aws::eventbridge::pipes        # EventBridge Pipes: source → filter → enrich → target
topic::aws::eventbridge::scheduler    # EventBridge Scheduler, rate/cron/one-time schedules, time zones, flexible window, Scheduler vs rules
topic::aws::eventbridge::cross-account # cross-account and cross-Region event routing, event bus policy, central bus, archive and replay
topic::aws::appflow                   # Amazon AppFlow, SaaS connectors (Salesforce, SAP), flow triggers, mapping, filtering, S3/Redshift targets
topic::aws::mwaa                      # Managed Workflows for Apache Airflow, DAGs in S3, environment class, MWAA vs Step Functions
```

---

## Developer Tools and CI/CD

```
topic::aws::codecommit                # Git repos, IAM/SSH/HTTPS auth, triggers, pull request approvals
topic::aws::codebuild                 # build project, buildspec.yml, phases, env variables, VPC support, caching
topic::aws::codebuild::testing        # test reports, code coverage, pull request builds, unit/integration/load/security test stages
topic::aws::codeartifact              # CodeArtifact, domain, repository, upstream repositories, auth token, npm/PyPI/Maven packages
topic::aws::codedeploy                # deployment groups, appspec.yml, lifecycle hooks, blue/green, rolling, canary
topic::aws::codepipeline              # pipeline stages, action types, artifact store, cross-account, manual approval
topic::aws::cdk                       # CDK constructs (L1/L2/L3), aspects, stacks, synth, deploy, CDK Pipelines
topic::aws::sam                       # SAM template, sam build/deploy, local invoke, test events, API Gateway/Lambda shorthand, Serverless Application Repository
topic::aws::codecatalyst              # CodeCatalyst (closed to new customers), spaces, projects, workflow, Dev Environments
topic::aws::appconfig                 # AWS AppConfig, feature flags, configuration profile, deployment strategy, validators, automatic rollback
topic::aws::amplify                   # AWS Amplify Hosting, branch deployments, backend environments, frontend and mobile apps
topic::aws::kiro                      # Kiro, spec-driven development, code generation and review, test generation, troubleshooting suggestions
```

---

## Infrastructure as Code

```
topic::aws::cloudformation::basics    # template anatomy: Parameters/Mappings/Conditions/Resources/Outputs
topic::aws::cloudformation::resources # resource types, DependsOn, DeletionPolicy, UpdateReplacePolicy
topic::aws::cloudformation::stack-ops # create/update/delete, changesets, drift detection, rollback triggers
topic::aws::cloudformation::advanced  # nested stacks, stack sets, modules, Hooks (proactive checks), custom resources (Lambda-backed), macros, transforms
topic::aws::cloudformation::cfn-init  # cfnhup, cfn-init, cfn-signal — bootstrapping EC2 from CloudFormation
topic::aws::service-catalog           # portfolios, products, constraints, self-service provisioning
```

---

## Monitoring, Observability, and Operations

```
topic::aws::cloudwatch::metrics       # namespaces, dimensions, statistics, high-resolution and custom metrics, embedded metrics, CloudWatch agent, metric streams
topic::aws::cloudwatch::logs          # log groups, log streams, retention, KMS encryption, metric filters, Logs Insights, Live Tail
topic::aws::cloudwatch::log-subscriptions # subscription filters to Kinesis/Firehose/Lambda/OpenSearch, cross-account log aggregation, S3 archive
topic::aws::cloudwatch::alarms        # alarm states (OK/ALARM/INSUFFICIENT_DATA), composite alarms, anomaly detection
topic::aws::cloudwatch::dashboards    # cross-account dashboards, automatic dashboards, custom widgets
topic::aws::cloudwatch::synthetics    # Canary scripts, heartbeat monitor, API canary, broken link checker
topic::aws::cloudwatch::container-insights # Container Insights for ECS and EKS, cluster/service/pod metrics, enhanced observability
topic::aws::cloudwatch::application-signals # Application Signals, SLOs, SLIs, error budget, real user monitoring (RUM)
topic::aws::xray                      # tracing, segments, subsegments, service map, sampling rules, SDK integration
topic::aws::adot                      # AWS Distro for OpenTelemetry, collector, instrumentation, export to X-Ray/CloudWatch/Prometheus
topic::aws::managed-grafana           # Amazon Managed Grafana, Amazon Managed Service for Prometheus, workspaces, data sources
topic::aws::cloudtrail                # management events, data events, insight events, log file integrity, Org trail
topic::aws::cloudtrail::lake          # CloudTrail Lake (closed to new customers), event data store, SQL queries over events
topic::aws::config                    # config rules, managed vs custom, remediation, conformance packs, aggregators
topic::aws::systems-manager::ops      # OpsCenter, OpsItems, change calendar, maintenance windows
topic::aws::systems-manager::automation # Automation runbooks, State Manager associations, Inventory, Distributor, remediation from Config/EventBridge
topic::aws::health                    # AWS Health Dashboard, personal health, event types, organizational view
topic::aws::trusted-advisor           # cost, performance, security, fault tolerance, limits checks
topic::aws::compute-optimizer         # EC2/ASG/Lambda/EBS recommendations, ML-based, savings plans
```

---

## Resilience and Disaster Recovery

```
topic::aws::resilience::dr-strategies             # backup and restore, pilot light, warm standby, active-active, RTO vs RPO, Multi-AZ vs multi-Region
topic::aws::resilience::elastic-disaster-recovery # AWS Elastic Disaster Recovery (DRS), continuous replication, staging area, failover, failback, drills
topic::aws::resilience::resilience-hub            # AWS Resilience Hub, resiliency policy, assessment, RTO/RPO targets, recommendations
topic::aws::resilience::fault-injection           # AWS Fault Injection Service, experiment template, actions, targets, stop conditions, steady-state hypothesis
topic::aws::resilience::recovery-controller       # Application Recovery Controller (ARC), zonal shift, zonal autoshift, routing control, Region switch
```

---

## Security and Compliance

```
topic::aws::kms                       # KMS keys (AWS owned/AWS managed/customer managed), key policy, grants, cross-account use, envelope encryption
topic::aws::kms::envelope             # data key + KMS key pattern, GenerateDataKey, encrypt/decrypt flow
topic::aws::kms::advanced             # multi-Region keys, key rotation, asymmetric keys, digital signing, post-quantum (ML-DSA, ML-KEM)
topic::aws::secrets-manager           # secret rotation, Lambda rotation function, versioning (AWSCURRENT/AWSPENDING)
topic::aws::ssm::parameter-store      # SecureString vs String/StringList, hierarchies, change notifications
topic::aws::waf                       # Web ACL, rule groups, managed rules, rate-based rules, scope (CF/ALB/API GW)
topic::aws::shield                    # Shield Standard (automatic) vs Advanced (Shield Response Team, cost protection, WAF credit)
topic::aws::firewall-manager          # AWS Firewall Manager, org-wide WAF/Shield/security group/Network Firewall policies
topic::aws::guardduty                 # threat detection: Flow Logs + DNS + CloudTrail, finding types, S3/EKS/RDS
topic::aws::security-hub              # aggregated findings, CSPM, standards (CIS, PCI DSS, FSBP), multi-account
topic::aws::inspector                 # vulnerability assessment: EC2, ECR images, Lambda functions
topic::aws::macie                     # S3 sensitive data discovery, PII detection, managed data identifiers
topic::aws::security-lake             # Amazon Security Lake, OCSF format, central security logs in S3, subscribers
topic::aws::detective                 # graph-based investigation, VPC Flow Logs + CloudTrail + GuardDuty sources
topic::aws::certificate-manager       # ACM public/private certs, DNS/email validation, auto-renewal, private CA
topic::aws::cloudhsm                  # AWS CloudHSM, dedicated single-tenant HSM, CloudHSM vs KMS, custom key store
topic::aws::security::incident        # incident response: isolate instance, snapshot forensics, GuardDuty triage
topic::aws::security::compliance      # AWS Artifact, compliance reports, evidence collection, threat modeling, regulated workloads
topic::aws::security::data-protection # encryption in transit (TLS), at rest (KMS/SSE), tokenization, masking, anonymization
topic::aws::security::data-residency  # Region restrictions (aws:RequestedRegion, SCPs), data sovereignty, limits on cross-Region copies and backups
topic::aws::ram                       # Resource Access Manager, shareable resources, OU-level sharing
```

---

## Data Engineering and Analytics

```
topic::aws::glue                      # ETL service, Data Catalog, crawlers, Glue jobs (Spark; Ray closed to new customers), DynamicFrames
topic::aws::glue::catalog             # Glue Data Catalog, databases, tables, crawlers, partition sync, Hive metastore, Lake Formation integration
topic::aws::glue::advanced            # Glue Studio, DataBrew, workflows, triggers, blueprints, job bookmarks, Glue Streaming ETL
topic::aws::glue::data-quality        # Glue Data Quality, DQDL rules, DataBrew profiling, sampling, empty fields, data skew
topic::aws::lake-formation            # data lake permissions, column/row-level security, cross-account access
topic::aws::athena                    # serverless SQL on S3, Parquet/ORC/Avro, partitioning, workgroups, cost control
topic::aws::athena::advanced          # Federated Query, connectors, CTAS, views, prepared statements, Spark notebooks
topic::aws::emr                       # Hadoop/Spark managed cluster, instance fleets, EMR Serverless, EMR on EKS
topic::aws::emr::storage              # EMRFS (S3-backed), HDFS for intermediate data, instance store for shuffle
topic::aws::quicksight                # Quick Sight in Amazon Quick (formerly QuickSight): dashboards, SPICE, row-level security, Q (NL queries)
topic::aws::data-exchange             # AWS Data Exchange, third-party data subscriptions, data sets and revisions
topic::aws::clean-rooms               # AWS Clean Rooms, collaborations, analysis rules, joint analysis without sharing raw data
topic::aws::sagemaker::catalog        # SageMaker Unified Studio, domains, domain units, projects, SageMaker Catalog (business catalog), data lineage
topic::aws::data::ingestion           # batch vs streaming, replayability, fan-in/fan-out, throttling, stateful vs stateless, volume/velocity/variety
topic::aws::data::modeling            # schema design, schema evolution, partitioning, compression, columnar formats, lakehouse, open table formats (Iceberg)
topic::aws::dms                       # Database Migration Service, replication instance, full load vs CDC
topic::aws::dms::patterns             # homogeneous vs heterogeneous migration, on-prem to cloud, SCT, DMS Schema Conversion
```

---

## Machine Learning and AI

```
topic::aws::ai::concepts              # supervised/unsupervised/reinforcement learning, training vs inference, overfitting
topic::aws::ai::use-cases             # when AI fits and when it does not, ML vs FM choice, ROI, cost per interaction, task completion rate
topic::aws::ai::responsible           # bias, fairness, explainability, model cards, legal risks (IP claims), responsible AI principles on AWS
topic::aws::ai::generative            # foundation models, LLMs, prompt engineering, RAG concepts, fine-tuning
topic::aws::ai::evaluation            # confusion matrix, precision/recall/F1, AUC-ROC, RMSE, BLEU score
topic::aws::ai::data-prep             # data labeling, feature engineering, class imbalance, train/val/test split
topic::aws::ai::infrastructure        # GPU instances (P/G/Inf/Trn families), EC2 UltraClusters, EFA for ML
topic::aws::ai::security              # prompt injection, data leakage, PII redaction, PrivateLink to AI services, log protection, output validation
topic::aws::ai::governance            # Generative AI Security Scoping Matrix, audit trail for model calls, human review, data lineage, retention
topic::aws::sagemaker::basics         # SageMaker AI: Studio, notebooks, training jobs, model registry, endpoints
topic::aws::sagemaker::training       # built-in algorithms, custom containers, distributed training, Spot training
topic::aws::sagemaker::inference      # real-time endpoints, batch transform, async inference, serverless inference
topic::aws::sagemaker::jumpstart      # SageMaker JumpStart, model hub, pre-trained models, one-click deploy and fine-tune
topic::aws::sagemaker::pipelines      # SageMaker Pipelines, ML workflow orchestration, steps, conditions
topic::aws::sagemaker::data           # Data Wrangler, Feature Store (online/offline), Ground Truth labeling (closed to new customers)
topic::aws::sagemaker::mlops          # approval workflow, A/B testing, drift; Model Monitor, Clarify (both closed to new customers)
topic::aws::bedrock                   # fully managed FMs, model catalog, Amazon Nova, model access, choosing a model
topic::aws::bedrock::inference        # InvokeModel vs Converse, temperature, token pricing, service tiers, batch, provisioned throughput, prompt caching, cross-Region inference
topic::aws::bedrock::knowledge-bases  # managed RAG, data sources, chunking, embeddings, vector stores (OpenSearch Serverless, Aurora pgvector), citations
topic::aws::bedrock::guardrails       # content filters, denied topics, word filters, sensitive information filters, contextual grounding check
topic::aws::bedrock::prompt-management # Prompt Management, prompt versions, variables, variants
topic::aws::bedrock::advanced         # model evaluation, custom model fine-tuning, distillation, invocation logging
topic::aws::bedrock::agents           # Bedrock Agents Classic (closed to new customers), action groups, Lambda integration, session context
topic::aws::bedrock::agentcore        # AgentCore: Runtime, Memory, Gateway (MCP tools), Identity, Policy, Browser, Code Interpreter, Observability
topic::aws::strands                   # Strands Agents SDK, model-driven agent loop, tools, MCP, multi-agent patterns
topic::aws::rekognition               # image/video analysis, object detection, face recognition, content moderation
topic::aws::comprehend                # NLP: entity recognition, sentiment analysis, PII detection, custom classifier; topic modeling closed to new customers
topic::aws::textract                  # document text/table/form extraction, Analyze Document, Queries feature
topic::aws::polly                     # text-to-speech, neural voices, SSML, custom lexicons
topic::aws::transcribe                # speech-to-text, custom vocabulary, speaker diarization, medical transcription
topic::aws::translate                 # neural machine translation, custom terminology, batch translation jobs
topic::aws::forecast                  # Forecast (closed to new customers), time-series forecasting, AutoML, predictor, backtest evaluation
topic::aws::personalize               # real-time recommendations, dataset groups, solution, campaign, event tracker
topic::aws::kendra                    # Kendra (closed to new customers), intelligent enterprise search, connectors, relevance tuning
topic::aws::lex                       # conversational AI, intents, slots, fulfillment Lambda, Lex V2
```

---

## SAP on AWS

```
topic::aws::sap::architecture         # HANA on EC2 (x1e/u-series), SAP application servers, S/4HANA on AWS
topic::aws::sap::networking           # VPC design for SAP, placement groups, enhanced networking, latency requirements
topic::aws::sap::storage              # EBS io2 for HANA data/log volumes, S3 for backups, FSx for shared FS
topic::aws::sap::ha                   # HANA System Replication (HSR), Pacemaker/SBD fencing, multi-AZ SAP
topic::aws::sap::migration            # AWS Application Migration Service, Launch Wizard for SAP, homogeneous copy
topic::aws::sap::operations           # Systems Manager for SAP, AWS Backup for SAP, HANA backup via Backint
topic::aws::sap::licensing            # BYOL, SAP license mobility, HANA licensing model, instance sizing rules
```

---

## End-User, IoT, and Business Services

```
topic::aws::workspaces # WorkSpaces, WorkSpaces Applications (formerly AppStream 2.0), Secure Browser (closed to new customers)
topic::aws::iot        # AWS IoT Core, device gateway, MQTT topics, rules engine, device shadow
topic::aws::ses        # Amazon SES, transactional and bulk email, domain identity, SES vs SNS
topic::aws::connect    # Amazon Connect, cloud contact center, contact flows
```

---

## Migration and Transfer

```
topic::aws::migration::strategy       # 7Rs: Retire, Retain, Rehost, Relocate, Replatform, Repurchase, Refactor; portfolio assessment, migration waves
topic::aws::migration::caf            # Cloud Adoption Framework, six perspectives, Envision/Align/Launch/Scale, business outcomes
topic::aws::migration::transform      # AWS Transform, agentic modernization of mainframe, VMware, and Windows/.NET workloads
topic::aws::migration::tools          # Migration Evaluator; Migration Hub, Application Discovery Service (both closed to new customers)
topic::aws::app-migration-service     # AWS Transform MGN (formerly Application Migration Service), agent-based lift-and-shift
topic::aws::snowball                  # offline transfer: Snow Family (Snowball Edge, Snowmobile shut down), Data Transfer Terminal
topic::aws::transfer-family           # AWS Transfer Family, SFTP/FTPS/FTP/AS2 to S3 and EFS
topic::aws::backup                    # AWS Backup, backup plans, vault lock, cross-account/cross-region
```

---

## Cost Management

```
topic::aws::cost::explorer            # Cost Explorer, usage graphs, savings plan recommendations, RI coverage, Pricing Calculator (estimates)
topic::aws::cost::budgets             # AWS Budgets, budget types (cost/usage/RI/savings), alerts, Budget Actions
topic::aws::cost::anomaly-detection   # Cost Anomaly Detection, monitors, alert subscriptions, thresholds
topic::aws::cost::savings-plans       # Compute SP vs EC2 Instance SP vs SageMaker AI SP vs Database SP, commitment flexibility
topic::aws::cost::tagging             # cost allocation tags, user-defined vs AWS-generated, Tag Editor, tag policies
topic::aws::cost::allocation          # Cost and Usage Report, cost categories, chargeback vs showback, split cost allocation
topic::aws::cost::data-transfer       # inbound vs outbound, inter-AZ and inter-Region charges, NAT Gateway vs VPC endpoint, CloudFront egress
topic::aws::cost::rightsizing         # Compute Optimizer integration, rightsizing recommendations
```

---

## Bloom's Guidance

### Bloom's — the most common gap for AWS

AWS decks are overwhelmingly `bloom::remember` (what does service X do?) and nearly
empty at `bloom::apply` (design the VPC for this requirement) and `bloom::analyze`
(why is this Lambda timing out, and which config knob fixes it?). The most valuable
cards are scenario-based — they mirror how real AWS work tests knowledge.

| Level               | Example card type                                                                                            |
|---------------------|--------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What is the difference between an NLB and an ALB?                                                            |
| `bloom::understand` | Why does NAT Gateway need to be in a public subnet while the instance using it is in a private subnet?       |
| `bloom::apply`      | Design the IAM policy that allows an EC2 instance to read from one specific S3 bucket and nothing else       |
| `bloom::analyze`    | A Lambda in a VPC cannot reach S3. Walk through the network path and identify the missing component          |
| `bloom::evaluate`   | Should this workload use SQS Standard, SQS FIFO, or Kinesis? Justify based on ordering, throughput, and cost |
