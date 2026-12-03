# AWS Tag Taxonomy

Tag taxonomy for Amazon Web Services, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::aws` — all AWS knowledge lives under this single root.
Search with `tag:topic::aws*` to find every card in the ecosystem.

**Scope:** AWS services and concepts: the account model and IAM, VPC and hybrid networking, compute (EC2, containers,
serverless), storage, databases, messaging, developer tools and CloudFormation, monitoring and operations, security,
data and analytics, machine learning and AI, SAP on AWS, migration, and cost management. Tools that are not
AWS-specific (Terraform, Kubernetes, Docker) live in their own files; this file holds only the AWS-side view of them.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
IAM, networking, compute, ML, and data each justify a third level throughout.

**Related files:**

- `kubernetes.md` — `topic::k8s::*` owns Kubernetes itself; this file holds only the EKS side (`containers::eks`)

---

## Table of Contents

- [Cloud Concepts and Account Model](#cloud-concepts-and-account-model)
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
- [Security and Compliance](#security-and-compliance)
- [Data Engineering and Analytics](#data-engineering-and-analytics)
- [Machine Learning and AI](#machine-learning-and-ai)
- [SAP on AWS](#sap-on-aws)
- [Migration and Transfer](#migration-and-transfer)
- [Cost Management](#cost-management)
- [Bloom's Guidance](#blooms-guidance)

---

## Cloud Concepts and Account Model

```
topic::aws::core::regions             # regions, AZs, local zones, wavelength zones, edge locations
topic::aws::core::account             # root account, account ID, Organizations, management account
topic::aws::core::organizations       # OU structure, SCPs, consolidated billing, delegated admin
topic::aws::core::pricing             # on-demand, reserved, savings plans, spot, free tier
topic::aws::core::shared-responsibility # AWS vs customer responsibility boundary, compliance model
topic::aws::core::cli                 # aws CLI install, configure, profiles, --output, --query (JMESPath)
topic::aws::core::sdk                 # SDK clients, credential chain, retry/backoff, pagination
topic::aws::core::arns                # ARN format: arn:partition:service:region:account:resource
topic::aws::core::well-architected    # six pillars: OpEx, Security, Reliability, PerfEff, Cost, Sustainability
topic::aws::core::support-plans       # Basic, Developer, Business, Enterprise On-Ramp/Enterprise
```

---

## IAM and Identity

```
topic::aws::iam::concepts             # identity vs resource policies, evaluation logic, explicit deny wins
topic::aws::iam::users-groups         # IAM user, group, access keys, password policy, MFA
topic::aws::iam::roles                # IAM role, trust policy, assume-role, STS, session duration
topic::aws::iam::policies             # inline vs managed policies, JSON: Effect/Action/Resource/Condition
topic::aws::iam::policies::conditions # Condition operators: StringEquals, IpAddress, aws:RequestedRegion, MFA
topic::aws::iam::permission-boundary  # permission boundary: max allowed, not a grant, delegation use cases
topic::aws::iam::service-roles        # EC2 instance profile, Lambda execution role, ECS task role
topic::aws::iam::federation           # SAML 2.0, OIDC federation, IAM Identity Center (SSO), Web Identity
topic::aws::iam::scp                  # Service Control Policy, org-wide guardrails, not a grant
topic::aws::iam::access-analyzer      # IAM Access Analyzer, unused access, external access findings
topic::aws::iam::cognito              # user pools (authn), identity pools (authz/federation), app clients
topic::aws::iam::cognito::advanced    # hosted UI, custom auth flows, user migration Lambda trigger
topic::aws::iam::directory-service    # Managed Microsoft AD, AD Connector, Simple AD, trust relationships
```

---

## Networking — VPC

```
topic::aws::vpc::basics               # VPC, CIDR block, default VPC, tenancy
topic::aws::vpc::subnets              # public vs private subnet, subnet CIDR, AZ placement
topic::aws::vpc::routing              # route table, main vs custom, local route, internet gateway route
topic::aws::vpc::igw                  # Internet Gateway, attaching to VPC, public IP requirement
topic::aws::vpc::nat                  # NAT Gateway vs NAT Instance, Elastic IP, AZ consideration
topic::aws::vpc::security-groups      # stateful, inbound/outbound rules, referencing other SGs
topic::aws::vpc::nacl                 # stateless, numbered rules, allow/deny, ephemeral ports
topic::aws::vpc::sg-vs-nacl           # stateful vs stateless comparison, when each applies
topic::aws::vpc::peering              # VPC peering, non-transitive, cross-account, route tables required
topic::aws::vpc::transit-gateway      # TGW, hub-and-spoke, route tables, attachments, inter-region peering
topic::aws::vpc::endpoints            # interface endpoints (PrivateLink), gateway endpoints (S3/DynamoDB)
topic::aws::vpc::flow-logs            # VPC Flow Logs, S3/CW destination, ACCEPT/REJECT, troubleshooting
topic::aws::vpc::dns                  # Route 53 Resolver, enableDnsSupport, enableDnsHostnames, DHCP options
topic::aws::route53                   # hosted zones, record types (A/CNAME/ALIAS), health checks, routing policies
topic::aws::route53::routing          # simple, weighted, latency, failover, geolocation, geoproximity, multivalue
topic::aws::cloudfront                # distribution, origins, behaviours, cache policy, OAC, Lambda@Edge
topic::aws::cloudfront::security      # geo-restriction, WAF integration, signed URLs/cookies, field-level encryption
```

---

## Networking — Advanced and Hybrid

```
topic::aws::vpc::ipv6                 # dual-stack, egress-only IGW, IPv6 CIDR assignment
topic::aws::direct-connect            # dedicated/hosted connection, VIF types (public/private/transit), BGP
topic::aws::direct-connect::resilience # LAG, redundant connections, Direct Connect Gateway, SiteLink
topic::aws::vpn                       # Site-to-Site VPN, customer gateway, virtual private gateway, accelerated VPN
topic::aws::vpn::client               # Client VPN endpoint, mutual auth, SAML federation, split-tunnel
topic::aws::vpc::network-firewall     # AWS Network Firewall, stateful rules, Suricata-compatible, centralised inspection
topic::aws::globalaccelerator         # anycast IPs, endpoint groups, traffic dials, health-based routing
topic::aws::elb::advanced             # TLS termination, ALB redirect rules, NLB static IPs, GWLB GENEVE
topic::aws::vpc::sharing              # Resource Access Manager (RAM), VPC sharing, shared subnets
topic::aws::vpc::private-nat          # private NAT Gateway, cross-VPC private routing, overlapping CIDRs
```

---

## Compute — EC2

```
topic::aws::ec2::instance-types       # families (C/M/R/T/P/G/Inf/Trn), generation, size, burstable T-series credits
topic::aws::ec2::amis                 # AMI anatomy, EBS-backed vs instance-store, copy, sharing, Golden AMI pattern
topic::aws::ec2::storage              # EBS volumes, types (gp3/io2/st1/sc1), EBS vs instance store, IOPS/throughput
topic::aws::ec2::networking           # ENI, Elastic IP, placement groups (cluster/spread/partition), EFA
topic::aws::ec2::user-data            # user-data scripts, cloud-init, run-once vs always
topic::aws::ec2::metadata             # IMDS v1 vs v2 (token-based), IMDSv2 enforcement, categories
topic::aws::ec2::auto-scaling         # ASG, launch template, scaling policies (target tracking/step/scheduled)
topic::aws::ec2::auto-scaling::lifecycle # lifecycle hooks, warm pools, instance refresh, scale-in protection
topic::aws::ec2::load-balancing       # ALB (L7), NLB (L4), CLB (legacy), Gateway LB
topic::aws::ec2::load-balancing::alb  # listeners, rules, target groups, sticky sessions, WAF integration, Lambda targets
topic::aws::ec2::pricing              # on-demand, reserved (standard/convertible), savings plans, spot, dedicated hosts
topic::aws::ec2::spot                 # spot instances, spot fleets, interruption handling, mixed instances policy
topic::aws::ec2::systems-manager      # SSM Agent, Session Manager, Run Command, Patch Manager, Parameter Store
```

---

## Compute — Containers

```
topic::aws::containers::ecr           # ECR repositories, image URI, lifecycle policies, image scanning (Basic/Enhanced)
topic::aws::containers::ecs           # ECS cluster, task definition, service, Fargate vs EC2 launch type
topic::aws::containers::ecs::networking # awsvpc mode, task ENI, security groups per task
topic::aws::containers::ecs::iam      # task execution role vs task role, secrets injection from SSM/Secrets Manager
topic::aws::containers::eks           # EKS cluster, managed node groups, Fargate profiles, add-ons, control plane logging
topic::aws::containers::eks::networking # VPC CNI, pod IPs from subnet, security groups for pods, load balancer controller
topic::aws::containers::eks::iam      # IRSA (IAM Roles for Service Accounts), OIDC provider, pod identity
topic::aws::containers::app-runner    # App Runner — deploy from container or source, auto-scaling, VPC connector
```

---

## Compute — Serverless

```
topic::aws::lambda::basics            # function, handler, runtime, deployment package, container image
topic::aws::lambda::invocation        # synchronous, asynchronous, event source mapping (SQS/Kinesis/DDB)
topic::aws::lambda::lifecycle         # cold start, init/restore/invoke phases, execution environment reuse, SnapStart
topic::aws::lambda::config            # memory (CPU scales with it), timeout, concurrency, reserved/provisioned
topic::aws::lambda::networking        # VPC config, ENI provisioning, internet access from VPC Lambda, endpoints
topic::aws::lambda::layers            # Lambda layers, shared libraries, version pinning, extensions
topic::aws::lambda::destinations      # async invocation destinations, on-success/on-failure, DLQ vs destination
topic::aws::lambda::security          # resource-based policy, function URL auth, code signing, env var encryption
topic::aws::api-gateway               # REST API vs HTTP API vs WebSocket, stages, canary deployments, throttling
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
topic::aws::s3::access                # bucket policy, ACL (legacy), Block Public Access, presigned URLs
topic::aws::s3::storage-classes       # Standard, Intelligent-Tiering, Standard-IA, One Zone-IA, Glacier tiers
topic::aws::s3::lifecycle             # lifecycle rules, transition actions, expiration, version markers
topic::aws::s3::versioning            # versioning states, delete markers, MFA delete
topic::aws::s3::replication           # CRR vs SRR, replication rules, existing objects, ownership override
topic::aws::s3::encryption            # SSE-S3, SSE-KMS, SSE-C, client-side, default encryption, DSSE-KMS
topic::aws::s3::performance           # multipart upload, transfer acceleration, S3 prefix parallelism
topic::aws::s3::events                # event notifications → SNS/SQS/Lambda, EventBridge integration
topic::aws::s3::object-lock           # WORM, Compliance vs Governance mode, retention periods, legal hold
topic::aws::s3::select                # S3 Select / Glacier Select — query object content in-place
topic::aws::ebs                       # EBS snapshots, encryption, cross-region copy, fast snapshot restore
topic::aws::efs                       # EFS, NFS protocol, performance modes, throughput modes, access points
topic::aws::fsx                       # FSx for Windows (SMB/AD), FSx for Lustre (HPC/S3), FSx for NetApp ONTAP
topic::aws::storage-gateway           # File GW (S3-backed NFS/SMB), Volume GW (iSCSI), Tape GW
topic::aws::datasync                  # scheduled transfers, agent deployment, NFS/SMB/S3/EFS/FSx
```

---

## Databases

```
topic::aws::rds::basics               # RDS engines, DB instance, Multi-AZ, read replicas, automated backups
topic::aws::rds::multi-az             # synchronous standby, automatic failover, DNS CNAME flip
topic::aws::rds::read-replicas        # asynchronous replication, cross-region, promote to standalone
topic::aws::rds::aurora               # Aurora cluster, writer/reader endpoints, Aurora Serverless v2
topic::aws::rds::aurora::global       # Aurora Global Database, RPO < 1s, RTO < 1 min, cross-region
topic::aws::rds::proxy                # RDS Proxy, connection pooling, IAM auth, failover improvement
topic::aws::rds::performance          # Performance Insights, Enhanced Monitoring, slow query log
topic::aws::dynamodb::basics          # table, item, attribute, partition key, sort key, on-demand capacity
topic::aws::dynamodb::indexes         # GSI vs LSI — key differences, sparse index pattern
topic::aws::dynamodb::reads           # eventually vs strongly consistent, GetItem, Query, Scan, projection
topic::aws::dynamodb::capacity        # RCU/WCU math, provisioned vs on-demand, auto-scaling, adaptive capacity
topic::aws::dynamodb::streams         # DynamoDB Streams, Lambda trigger, change data capture, shard iterator
topic::aws::dynamodb::transactions    # TransactWrite, TransactGet, 2-phase commit, 25-item limit
topic::aws::dynamodb::advanced        # DAX (in-memory cache), TTL, global tables (multi-region active-active)
topic::aws::elasticache               # Redis vs Memcached, cluster mode, Multi-AZ, lazy loading vs write-through
topic::aws::redshift                  # columnar storage, cluster vs Serverless, distribution styles, AQUA
topic::aws::redshift::loading         # COPY command, Redshift Spectrum, federated query, materialized views
topic::aws::neptune                   # graph database, property graph (Gremlin) vs RDF (SPARQL), use cases
topic::aws::opensearch                # OpenSearch Service, index, shard, replica, Dashboards, UltraWarm
topic::aws::documentdb                # MongoDB-compatible, cluster, instance types, change streams
topic::aws::keyspaces                 # Apache Cassandra-compatible, serverless, CQL, capacity modes
topic::aws::timestream                # time-series DB, memory/magnetic store, scheduled queries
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
topic::aws::kinesis::firehose         # delivery stream, dynamic partitioning, buffering, S3/Redshift/OpenSearch
topic::aws::kinesis::analytics        # Kinesis Data Analytics for Apache Flink, streaming SQL, managed Flink
topic::aws::msk                       # Amazon MSK (Managed Kafka), broker, topic, partition, MSK Connect, Serverless
topic::aws::mq                        # Amazon MQ, ActiveMQ vs RabbitMQ, broker types, AMQP/STOMP/MQTT
topic::aws::eventbridge               # event bus (default/custom/partner), rules, event pattern, targets
topic::aws::eventbridge::pipes        # EventBridge Pipes: source → filter → enrich → target
```

---

## Developer Tools and CI/CD

```
topic::aws::codecommit                # Git repos, IAM/SSH/HTTPS auth, triggers, pull request approvals
topic::aws::codebuild                 # build project, buildspec.yml, phases, env variables, VPC support, caching
topic::aws::codedeploy                # deployment groups, appspec.yml, lifecycle hooks, blue/green, rolling, canary
topic::aws::codepipeline              # pipeline stages, action types, artifact store, cross-account, manual approval
topic::aws::cdk                       # CDK constructs (L1/L2/L3), stacks, synth, deploy, CDK Pipelines
topic::aws::sam                       # SAM template, sam build/deploy, local invoke, API Gateway/Lambda shorthand
topic::aws::codecatalyst              # unified dev environment, spaces, projects, workflow, Dev Environments
```

---

## Infrastructure as Code

```
topic::aws::cloudformation::basics    # template anatomy: Parameters/Mappings/Conditions/Resources/Outputs
topic::aws::cloudformation::resources # resource types, DependsOn, DeletionPolicy, UpdateReplacePolicy
topic::aws::cloudformation::stack-ops # create/update/delete, changesets, drift detection, rollback triggers
topic::aws::cloudformation::advanced  # nested stacks, stack sets, custom resources (Lambda-backed), macros, transforms
topic::aws::cloudformation::cfn-init  # cfnhup, cfn-init, cfn-signal — bootstrapping EC2 from CloudFormation
topic::aws::service-catalog           # portfolios, products, constraints, self-service provisioning
```

---

## Monitoring, Observability, and Operations

```
topic::aws::cloudwatch::metrics       # namespaces, dimensions, statistics, high-resolution metrics, embedded metrics
topic::aws::cloudwatch::logs          # log groups, log streams, metric filters, Logs Insights, Live Tail
topic::aws::cloudwatch::alarms        # alarm states (OK/ALARM/INSUFFICIENT_DATA), composite alarms, anomaly detection
topic::aws::cloudwatch::dashboards    # cross-account dashboards, automatic dashboards, custom widgets
topic::aws::cloudwatch::synthetics    # Canary scripts, heartbeat monitor, API canary, broken link checker
topic::aws::xray                      # tracing, segments, subsegments, service map, sampling rules, SDK integration
topic::aws::cloudtrail                # management events, data events, insight events, log file integrity, Org trail
topic::aws::config                    # config rules, managed vs custom, remediation, conformance packs, aggregators
topic::aws::systems-manager::ops      # OpsCenter, OpsItems, change calendar, maintenance windows
topic::aws::health                    # AWS Health Dashboard, personal health, event types, organisational view
topic::aws::trusted-advisor           # cost, performance, security, fault tolerance, limits checks
topic::aws::compute-optimizer         # EC2/ASG/Lambda/EBS recommendations, ML-based, savings plans
```

---

## Security and Compliance

```
topic::aws::kms                       # CMK (AWS-managed vs customer-managed), key policy, grants, envelope encryption
topic::aws::kms::envelope             # DEK + CMK pattern, GenerateDataKey, encrypt/decrypt flow
topic::aws::kms::advanced             # multi-Region keys, key rotation, asymmetric keys, digital signing
topic::aws::secrets-manager           # secret rotation, Lambda rotation function, versioning (AWSCURRENT/AWSPENDING)
topic::aws::ssm::parameter-store      # SecureString vs String/StringList, hierarchies, change notifications
topic::aws::waf                       # Web ACL, rule groups, managed rules, rate-based rules, scope (CF/ALB/API GW)
topic::aws::shield                    # Shield Standard (automatic) vs Advanced (DRT, cost protection, WAF credit)
topic::aws::guardduty                 # threat detection: Flow Logs + DNS + CloudTrail, finding types, S3/EKS/RDS
topic::aws::security-hub              # aggregated findings, CSPM, standards (CIS, PCI DSS, FSBP), multi-account
topic::aws::inspector                 # vulnerability assessment: EC2, ECR images, Lambda functions
topic::aws::macie                     # S3 sensitive data discovery, PII detection, managed data identifiers
topic::aws::detective                 # graph-based investigation, VPC Flow Logs + CloudTrail + GuardDuty sources
topic::aws::certificate-manager       # ACM public/private certs, DNS/email validation, auto-renewal, private CA
topic::aws::security::incident        # incident response: isolate instance, snapshot forensics, GuardDuty triage
topic::aws::security::compliance      # AWS Artifact, compliance reports, shared responsibility for regulated workloads
topic::aws::security::data-protection # encryption in transit (TLS), at rest (KMS/SSE), tokenisation patterns
topic::aws::ram                       # Resource Access Manager, shareable resources, OU-level sharing
```

---

## Data Engineering and Analytics

```
topic::aws::glue                      # ETL service, Data Catalog, crawlers, Glue jobs (Spark/Ray), DynamicFrames
topic::aws::glue::catalog             # Glue Data Catalog, databases, tables, partitions, Lake Formation integration
topic::aws::glue::advanced            # Glue Studio, DataBrew, blueprints, job bookmarks, Glue Streaming ETL
topic::aws::lake-formation            # data lake permissions, column/row-level security, cross-account access
topic::aws::athena                    # serverless SQL on S3, Parquet/ORC/Avro, partitioning, workgroups, cost control
topic::aws::athena::advanced          # Federated Query, connectors, CTAS, views, prepared statements
topic::aws::emr                       # Hadoop/Spark managed cluster, instance fleets, EMR Serverless, EMR on EKS
topic::aws::emr::storage              # EMRFS (S3-backed), HDFS for intermediate data, instance store for shuffle
topic::aws::quicksight                # BI dashboards, SPICE in-memory engine, row-level security, Q (NL queries)
topic::aws::data-exchange             # AWS Data Exchange, third-party data subscriptions, data sets and revisions
topic::aws::dms                       # Database Migration Service, replication instance, full load vs CDC
topic::aws::dms::patterns             # homogeneous vs heterogeneous migration, on-prem to cloud, SCT
```

---

## Machine Learning and AI

```
topic::aws::ai::concepts              # supervised/unsupervised/reinforcement learning, training vs inference, overfitting
topic::aws::ai::responsible           # bias, fairness, explainability, model cards, responsible AI principles on AWS
topic::aws::ai::generative            # foundation models, LLMs, prompt engineering, RAG concepts, fine-tuning
topic::aws::ai::evaluation            # confusion matrix, precision/recall/F1, AUC-ROC, RMSE, BLEU score
topic::aws::ai::data-prep             # data labelling, feature engineering, class imbalance, train/val/test split
topic::aws::ai::infrastructure        # GPU instances (P/G/Inf/Trn families), EC2 UltraClusters, EFA for ML
topic::aws::sagemaker::basics         # Studio, notebooks, training jobs, model registry, endpoints
topic::aws::sagemaker::training       # built-in algorithms, custom containers, distributed training, Spot training
topic::aws::sagemaker::inference      # real-time endpoints, batch transform, async inference, serverless inference
topic::aws::sagemaker::pipelines      # SageMaker Pipelines, ML workflow orchestration, steps, conditions
topic::aws::sagemaker::data           # Data Wrangler, Feature Store (online/offline), Ground Truth labeling
topic::aws::sagemaker::mlops          # Model Monitor, Clarify (bias/explainability), approval workflow, A/B testing
topic::aws::bedrock                   # fully managed FMs, model catalog, Knowledge Bases (RAG), Agents
topic::aws::bedrock::advanced         # model evaluation, custom model fine-tuning, guardrails, invocation logging
topic::aws::bedrock::agents           # Bedrock Agents, action groups, Lambda integration, session context
topic::aws::rekognition               # image/video analysis, object detection, face recognition, content moderation
topic::aws::comprehend                # NLP: entity recognition, sentiment analysis, topic modelling, custom classifier
topic::aws::textract                  # document text/table/form extraction, Analyze Document, Queries feature
topic::aws::polly                     # text-to-speech, neural voices, SSML, custom lexicons
topic::aws::transcribe                # speech-to-text, custom vocabulary, speaker diarisation, medical transcription
topic::aws::translate                 # neural machine translation, custom terminology, batch translation jobs
topic::aws::forecast                  # time-series forecasting, AutoML, predictor, backtest evaluation
topic::aws::personalize               # real-time recommendations, dataset groups, solution, campaign, event tracker
topic::aws::kendra                    # intelligent enterprise search, connectors, relevance tuning
topic::aws::lex                       # conversational AI, intents, slots, fulfilment Lambda, Lex V2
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

## Migration and Transfer

```
topic::aws::migration::strategy       # 7Rs: Retire, Retain, Rehost, Relocate, Replatform, Repurchase, Refactor
topic::aws::migration::tools          # Migration Hub, Application Discovery Service, Migration Evaluator
topic::aws::app-migration-service     # AWS Application Migration Service (MGN), agent-based lift-and-shift
topic::aws::snowball                  # Snowball Edge (Compute/Storage), Snowcone, Snowmobile, offline transfer
topic::aws::transfer-family           # AWS Transfer Family, SFTP/FTPS/FTP/AS2 to S3 and EFS
topic::aws::backup                    # AWS Backup, backup plans, vault lock, cross-account/cross-region
```

---

## Cost Management

```
topic::aws::cost::explorer            # Cost Explorer, usage graphs, savings plan recommendations, RI coverage
topic::aws::cost::budgets             # AWS Budgets, budget types (cost/usage/RI/savings), alerts, Budget Actions
topic::aws::cost::savings-plans       # Compute SP vs EC2 Instance SP vs SageMaker SP, commitment flexibility
topic::aws::cost::tagging             # cost allocation tags, user-defined vs AWS-generated, Tag Editor, tag policies
topic::aws::cost::rightsizing         # Compute Optimizer integration, rightsizing recommendations, CUR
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
