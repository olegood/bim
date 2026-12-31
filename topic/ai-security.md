# AI Security Tag Taxonomy

Tag taxonomy for AI security, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::aisec` — all AI security knowledge lives under this single root.
Search with `tag:topic::aisec*` to find every card in the ecosystem.

**Scope:** Vendor-neutral security of AI systems and AI in security work: the secure AI life cycle, AI threat-modeling
resources, attacks on AI systems and the evidence they leave, model and gateway controls, access and data security
for AI, monitoring and auditing, AI-enabled tools and use cases for defenders, how attackers use AI, security
automation with AI, and the governance, risk, and compliance of AI (roles, risks, frameworks, regulations, corporate
policies). How models work and are built (ML types, training, prompting, RAG, evaluation, alignment) stays in `ai.md`,
and a fact specific to one vendor's product stays in that product's file.

**Version:** OWASP Top 10 for LLM Applications v1.1 (2023), 2025, and 2026 (released 2026-08-04); OWASP Machine
Learning Security Top 10 (2023 draft); OWASP Top 10 for Agentic Applications 2026 (released 2025-12-09); MITRE ATLAS
(16 tactics); NIST AI 100-1 (AI RMF 1.0), AI 600-1, and AI 100-2 E2025; MIT AI Risk Repository v4 (December 2025);
the EU AI Act as amended by the Digital Omnibus (Regulation (EU) 2026/1744). Checked 2026-12-13 against
`genai.owasp.org`, `atlas.mitre.org`, `csrc.nist.gov`, `airisk.mit.edu`, and the Omnibus coverage. The
laws outside the EU AI Act, and its Articles 5, 17, 27, 72, 73, and 99, were checked 2026-12-31 against
`artificialintelligenceact.eu`, `leg.colorado.gov`, and legal commentary; they change often, so recheck before writing
a card. The OWASP lists renumber with every edition: put the edition in the Extra field of a card that cites an ID.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Every area stays at `topic::aisec::<area>::<leaf>`; the EU AI Act is an area of its own (`eu-ai-act::*`), not a level
under `compliance::`.

**Related files:**

- `ai.md` — `topic::ai::*` owns how models work and are built, and keeps its model-side safety leaves: prompt injection
  and jailbreaks (`prompt::prompt-injection`, `prompt::jailbreak`, `prompt::delimiters`), adversarial examples, which
  are input manipulation (`safety::adversarial`), guardrails (`safety::guardrails`, `nvidia::nemo::guardrails`),
  prompt templates (`prompt::template`), memorization, differential privacy, and federated learning
  (`safety::privacy`), red teaming, bias and fairness, explainability (`safety::interpretability`), responsible AI
  principles, and the agent's approval pause (`agent::hitl`); this file keeps the other attacks, the controls around a
  deployed AI system, AI in security operations, and governance, risk, and compliance
- `claude-ai.md` — `topic::claude::security::*` and `governance::*` keep the Claude-application view of these
  subjects, as summaries (`security::owasp-llm-top10`, `security::threat-modeling`, `governance::nist-ai-rmf`); this
  file owns the vendor-neutral frameworks, attacks, controls, and regulations in depth
- `mcp.md` — `topic::mcp::security::*` owns the protocol's own threats and controls (tool poisoning, token passthrough,
  confused deputy, server vetting); this file keeps MCP servers as tools for security work (`tool::mcp-server`)
- `oauth2.md` — `topic::oauth2::*` owns OAuth 2.x, token exchange, and OpenID Connect themselves; this file keeps which
  identities, scopes, and credentials an AI system's users, services, and agents get (`access::*`)

---

## Table of Contents

- [Secure AI Life Cycle](#secure-ai-life-cycle)
- [Threat Modeling](#threat-modeling)
- [Attacks on AI Systems](#attacks-on-ai-systems)
- [Model and Gateway Controls](#model-and-gateway-controls)
- [Access Control](#access-control)
- [Data Security](#data-security)
- [Monitoring and Auditing](#monitoring-and-auditing)
- [AI-enabled Security Tools](#ai-enabled-security-tools)
- [AI Security Use Cases](#ai-security-use-cases)
- [AI-enabled Attacks](#ai-enabled-attacks)
- [Security Automation with AI](#security-automation-with-ai)
- [AI Governance](#ai-governance)
- [AI Risk](#ai-risk)
- [AI Compliance](#ai-compliance)
- [EU AI Act](#eu-ai-act)
- [Bloom's Guidance](#blooms-guidance)

---

## Secure AI Life Cycle

```
topic::aisec::lifecycle::stages           # AI life cycle stages: business use case → data collection → data preparation → model development or selection → evaluation → deployment → validation → monitoring and maintenance → feedback and iteration
topic::aisec::lifecycle::secure-by-design # security at every stage (MLSecOps): threat model at the use case, vetted sources at collection, scans and signing at build, eval gates before deployment, monitoring after
topic::aisec::lifecycle::use-case         # business use case: alignment with corporate objectives, AI vs a deterministic tool, risk and impact assessment before anything is built
topic::aisec::lifecycle::data-collection  # data collection: trustworthiness (reliable, representative sources) and authenticity (data is what it claims to be, untampered); consent, licensing, scraping terms
topic::aisec::lifecycle::model-selection  # model development or selection: build vs fine-tune vs buy, open vs closed weights, license, provenance, hosted API vs self-hosted risk
topic::aisec::lifecycle::validation       # evaluation (pre-deployment tests on held-out and adversarial sets) vs validation (the deployed system meets its requirements in production: acceptance tests, shadow mode)
topic::aisec::lifecycle::deployment       # secure deployment: hardened serving endpoint, secrets in a vault, network isolation, signed artifacts, staged rollout with rollback
topic::aisec::lifecycle::maintenance      # monitoring and maintenance: drift, retraining cadence, patching frameworks and dependencies, model retirement and decommissioning
topic::aisec::lifecycle::deactivation     # deactivating or localizing a live system: kill switch, triggers (regulator order, performance or safety breach), who may pull it, switching off or restricting by region, the fallback process
topic::aisec::lifecycle::feedback         # feedback and iteration: user ratings and corrections feed retraining — review and filter feedback before it trains the model (skewing, poisoning)
topic::aisec::lifecycle::human-centric    # human-centric design: human-in-the-loop (a human approves each decision), human oversight (humans monitor and can intervene or stop), human validation (a human checks output before use)
```

---

## Threat Modeling

```
topic::aisec::threat::attack-surface         # AI attack surface: training data, model artifacts and weights, inference API, prompts and context, RAG stores, plug-ins and tools, agents, the AI supply chain
topic::aisec::threat::frameworks             # threat-modeling frameworks applied to AI: STRIDE per component (spoofed endpoint, tampered training data, repudiated prompts, model or data disclosure, model DoS, agent privilege escalation), PASTA, attack trees
topic::aisec::threat::maestro                # MAESTRO (Cloud Security Alliance, 2025): threat modeling for agentic AI across seven layers, from foundation models to the agent ecosystem, plus cross-layer threats
topic::aisec::threat::owasp-llm-2023         # OWASP Top 10 for LLM Applications v1.1 (2023): prompt injection, insecure output handling, training data poisoning, model DoS, supply chain, sensitive information disclosure, insecure plugin design, excessive agency, overreliance, model theft
topic::aisec::threat::owasp-llm-2025         # OWASP Top 10 for LLM Applications 2025: prompt injection, sensitive information disclosure, supply chain, data and model poisoning, improper output handling, excessive agency, system prompt leakage, vector and embedding weaknesses, misinformation, unbounded consumption
topic::aisec::threat::owasp-llm-2026         # OWASP Top 10 for LLM Applications 2026: prompt injection, sensitive information disclosure, excessive agency, supply chain, data and model poisoning, unbounded consumption, misinformation, hidden context exposure, vector and embedding weaknesses, improper output handling
topic::aisec::threat::owasp-ml-top10         # OWASP Machine Learning Security Top 10: input manipulation, data poisoning, model inversion, membership inference, model theft, AI supply chain, transfer learning, model skewing, output integrity, model poisoning (ML01–ML10)
topic::aisec::threat::owasp-agentic          # OWASP Top 10 for Agentic Applications 2026: agent goal hijack, tool misuse, identity and privilege abuse, agentic supply chain, unexpected code execution, memory and context poisoning, insecure inter-agent communication, cascading failures, human-agent trust exploitation, rogue agents (ASI01–ASI10)
topic::aisec::threat::mitre-atlas            # MITRE ATLAS: ATT&CK-style matrix of adversary tactics (16) and techniques (AML.Txxxx) against AI systems, with mitigations (AML.Mxxxx) and real-world case studies
topic::aisec::threat::nist-aml-taxonomy      # NIST AI 100-2 E2025 adversarial ML taxonomy: predictive AI (evasion, poisoning, privacy attacks), generative AI (adds supply chain, direct and indirect prompt injection, misuse, agents); attacker goals, capabilities, knowledge
topic::aisec::threat::mit-ai-risk-repository # MIT AI Risk Repository: living database of 1,700+ AI risks from 74 frameworks; Causal Taxonomy (entity, intent, timing) and Domain Taxonomy (7 domains, 24 subdomains)
topic::aisec::threat::cve-ai                 # CVE and AI: the CVE AI Working Group scopes which AI flaws get a CVE ID (flaws in AI software and systems, not every model misbehavior) and guides CNAs; CWE names the underlying weakness
```

---

## Attacks on AI Systems

Prompt injection, jailbreaks, and input manipulation (adversarial examples) are tagged in `ai.md` (Related files).

```
topic::aisec::attack::indirect-prompt-injection # indirect prompt injection: instructions hidden in content the model reads (web pages, emails, documents, RAG chunks, tool output), often invisible text — no access to the chat needed
topic::aisec::attack::system-prompt-leakage     # system prompt leakage (prompt extraction): "repeat the text above", translation and encoding tricks reveal instructions, filter rules, and any secrets in the prompt
topic::aisec::attack::guardrail-evasion         # circumventing guardrails: Base64 and other encodings, homoglyphs and invisible Unicode, low-resource languages, payload splitting, many-shot and Crescendo multi-turn escalation
topic::aisec::attack::data-poisoning            # data poisoning: tainted training, fine-tuning, or feedback data — label flipping, clean-label, split-view and frontrunning poisoning of web-scale datasets; goals: lower accuracy, introduce bias, plant a backdoor
topic::aisec::attack::model-poisoning           # model poisoning: tampering with weights or parameters directly — malicious federated-learning updates, edited weights in a shared model, a compromised training pipeline
topic::aisec::attack::backdoor                  # backdoor (trojan) attack: a hidden trigger (pixel patch, rare token, phrase) makes the model give attacker-chosen output while it behaves normally otherwise — BadNets, sleeper agents
topic::aisec::attack::rag-poisoning             # RAG and vector store weaknesses: poisoned documents in the corpus (PoisonedRAG), embedding inversion recovering text from vectors, cross-tenant leakage, retrieval that ignores document permissions
topic::aisec::attack::model-inversion           # model inversion: reconstruct sensitive training features or samples (faces, medical records) from model outputs and confidence scores
topic::aisec::attack::membership-inference      # membership inference: decide whether a record was in the training set from confidence differences — shadow models; overfitting raises the risk
topic::aisec::attack::training-data-extraction  # training data extraction: make an LLM emit memorized verbatim text (PII, keys, copyrighted passages) — divergence attacks such as repeating one word forever
topic::aisec::attack::sensitive-info-disclosure # sensitive information disclosure: the application reveals PII, credentials, proprietary data, or another user's data from training data, context, RAG results, or logs
topic::aisec::attack::session-hijacking         # AI session hijacking: taking over a user's or an agent's session with an AI application — stolen session tokens or API keys, guessable conversation IDs, one user's session or cached context leaking into another's, an agent's delegated session reused
topic::aisec::attack::model-theft               # model theft: extraction by querying an API to train a surrogate (distillation), exfiltration of weights from storage or a registry, side channels
topic::aisec::attack::supply-chain              # AI supply chain attacks: backdoored pre-trained models on hubs, pickle files that run code on load, typosquatted or hallucinated packages (slopsquatting), tampered datasets and adapters
topic::aisec::attack::transfer-learning         # transfer learning attack: a poisoned or backdoored base model whose behavior survives fine-tuning, or attacks crafted on the public base that transfer to the fine-tuned model
topic::aisec::attack::model-skewing             # model skewing: manipulating production data or feedback loops (fake ratings, crafted traffic) so retraining shifts the model toward attacker-favored decisions
topic::aisec::attack::output-integrity          # output integrity attack: tampering with predictions between the model and their consumer (man-in-the-middle, compromised post-processing)
topic::aisec::attack::insecure-output-handling  # insecure (improper) output handling: model output passed unvalidated to a browser, shell, SQL, or interpreter → XSS, SSRF, SQL injection, remote code execution
topic::aisec::attack::insecure-plugin-design    # insecure plug-in design: tools that accept free-text parameters, skip input validation, lack per-user authorization, or run with broad permissions
topic::aisec::attack::integration-manipulation  # manipulating application integrations: steering the model into misusing connected tools and APIs — sending email, changing records, exfiltrating data through rendered Markdown image URLs or links
topic::aisec::attack::excessive-agency          # excessive agency: too much functionality, permission, or autonomy in an LLM agent turns a manipulated output into a damaging action
topic::aisec::attack::overreliance              # overreliance (misinformation): users or systems act on hallucinated or wrong output without checking it — fabricated citations, insecure suggested code, invented packages
topic::aisec::attack::model-dos                 # model denial of service (unbounded consumption): resource-heavy or oversized prompts, context flooding, recursive agent loops, denial of wallet through token costs
topic::aisec::attack::indicators                # evidence of AI attacks: query bursts from one key (extraction), near-duplicate probing prompts (inversion, membership inference), sudden accuracy drop on one class (poisoning), outputs carrying external URLs (exfiltration), unexpected tool calls
```

---

## Model and Gateway Controls

```
topic::aisec::control::model-vs-gateway       # where controls sit: model controls (evaluation, alignment, guardrails, prompt templates around the model) vs gateway controls (a proxy in front of it: prompt firewall, rate, token, input, and modality limits, endpoint access)
topic::aisec::control::compensating           # compensating control: an alternative safeguard that brings the risk down when the primary fix isn't possible — a prompt firewall in front of a third-party model you can't retrain
topic::aisec::control::prompt-firewall        # prompt firewall (AI firewall): inspects prompts and responses at the gateway — injection and jailbreak classifiers (Llama Prompt Guard, Lakera Guard, Azure Prompt Shields), DLP, topic and URL filters
topic::aisec::control::rate-limit             # rate limits: requests per user, key, or IP per window (token bucket, HTTP 429) — slows model extraction, probing, and DoS
topic::aisec::control::token-limit            # token limits: caps on input context and output (max_tokens), per-user and per-key token budgets — bound cost and unbounded consumption
topic::aisec::control::input-quota            # input quotas: data size (characters, file size, pages) and quantity (files, images, requests per period) per user or tenant
topic::aisec::control::modality-limit         # modality limits: accept only the modalities a use case needs (text only; no images, audio, or files) — images and audio can carry hidden instructions
topic::aisec::control::endpoint-access        # endpoint access controls: authenticated model endpoints (API keys, OAuth tokens, mTLS), private endpoints, IP allowlists, no anonymous inference
topic::aisec::control::output-validation      # output handling: treat model output as untrusted — schema validation, HTML encoding before rendering, parameterized queries, allowlisted commands
topic::aisec::control::guardrail-testing      # guardrail testing and validation: adversarial prompt suites and scanners (garak, PyRIT, promptfoo), attack success rate vs false-positive rate, rerun on every model or prompt change
topic::aisec::control::security-evaluation    # model evaluation as a control: pre-deployment safety and jailbreak benchmarks (HarmBench), bias tests, model file scans, a sign-off gate before release
topic::aisec::control::poisoning-defenses     # poisoning defenses: vetted data sources, provenance checks, outlier and duplicate filtering, robust aggregation in federated learning (Krum, trimmed mean), holdout validation
topic::aisec::control::adversarial-robustness # defenses against input manipulation: adversarial training (PGD), input preprocessing and transformation, detection of perturbed inputs, certified robustness (randomized smoothing)
topic::aisec::control::model-signing          # model integrity: hashes and signatures on model artifacts (OpenSSF Model Signing, Sigstore), immutable versioned registries, verify before load
topic::aisec::control::model-provenance       # model provenance: trusted registries, pinned revisions, safetensors instead of pickle, model scanners (ModelScan, picklescan), AI-BOM (CycloneDX ML-BOM, SPDX 3.0 AI profile)
topic::aisec::control::sandboxing             # sandboxing: run AI-generated code and agents in isolated containers or microVMs (gVisor, Firecracker) with no secrets, a restricted file system, and egress allowlists
```

---

## Access Control

```
topic::aisec::access::model           # model access: who may query, fine-tune, download, deploy, or delete a model — registry RBAC, inference vs training permissions, weights in private storage
topic::aisec::access::data            # data access: training sets, fine-tuning data, and RAG corpora — retrieval enforces each document's ACL for the requesting user (permission-aware RAG), not the service account's
topic::aisec::access::agent           # agent access: each agent gets its own non-human identity with short-lived scoped credentials (OAuth token exchange, workload identity) and acts for a user only within that user's rights
topic::aisec::access::api             # network and API access: API keys vs OAuth tokens, key rotation and a key per environment, private endpoints in a VPC, NACLs and security groups, WAF, mTLS
topic::aisec::access::identity        # user identity for AI platforms: SSO through the IdP (SAML, OIDC), MFA, SCIM provisioning, groups mapped to roles (RBAC) or attributes (ABAC)
topic::aisec::access::least-privilege # least privilege for AI: a model, plug-in, or agent gets only the tools, data scopes, and permissions its task needs; read-only by default; approval for destructive actions
```

---

## Data Security

```
topic::aisec::data::encryption-in-transit # encryption in transit: TLS 1.2+ (1.3 preferred) for API calls and data pipelines, mTLS between services, no plaintext model endpoints
topic::aisec::data::encryption-at-rest    # encryption at rest: training data, model weights, vector databases, prompt logs — AES-256, KMS-managed keys, envelope encryption, key rotation
topic::aisec::data::encryption-in-use     # encryption in use: confidential computing — TEEs (Intel TDX, AMD SEV-SNP, NVIDIA H100 confidential computing), enclaves, homomorphic encryption, secure multi-party computation
topic::aisec::data::classification        # data classification labels: public, internal, confidential, restricted — labels (such as Microsoft Purview sensitivity labels) decide what may enter prompts, training, or RAG
topic::aisec::data::minimization          # data minimization: collect, send to the model, and keep only the fields a purpose needs — strip identifiers before prompting; GDPR Art. 5(1)(c)
topic::aisec::data::anonymization         # anonymization (irreversible: remove or generalize identifiers, k-anonymity) vs pseudonymization (reversible tokens — still personal data under GDPR)
topic::aisec::data::redaction             # redaction: remove sensitive values from prompts, outputs, documents, and logs — regex plus NER detectors (Microsoft Presidio), free-text fields included
topic::aisec::data::masking               # data masking: replace values with realistic substitutes that keep the format (static for test and training copies, dynamic at query time), tokenization
topic::aisec::data::dlp                   # data loss prevention for AI: inspect prompts, uploads, and responses for PII, secrets, and source code; browser and endpoint DLP, CASB/SSE policies for AI sites
topic::aisec::data::verification          # data verification: validate data before training — schema and range checks (Great Expectations, TFDV), deduplication, label audits, source authenticity
topic::aisec::data::integrity             # data integrity: detect tampering with datasets — hashes, signed and immutable dataset versions, access-controlled storage, change logs
topic::aisec::data::lineage               # data lineage: every transformation a dataset went through from source to model (ETL steps, versions) — OpenLineage, DVC; reproducibility and audit
topic::aisec::data::provenance            # data provenance: where data originated and its chain of custody (source, collection method, license, consent) — vs lineage, what was done to it
topic::aisec::data::watermarking          # watermarking: imperceptible marks in AI output (SynthID, green-list token watermarks for text) or in models and datasets to prove origin; robustness to paraphrase and edits
topic::aisec::data::content-credentials   # content provenance: C2PA Content Credentials — signed metadata recording how media was created and edited, AI generation included
```

---

## Monitoring and Auditing

```
topic::aisec::monitor::prompts          # prompt monitoring: log and inspect queries and responses — injection attempts, jailbreak patterns, policy violations, PII, refusals; alert on matches
topic::aisec::monitor::logs             # log monitoring: gateway, authentication, tool-call, and error logs from AI systems into the SIEM, correlated with user and key identity
topic::aisec::monitor::log-sanitization # log sanitization: redact PII and secrets from prompt and response logs before storage; neutralize injected control characters (log injection)
topic::aisec::monitor::log-protection   # log protection: restricted access, encryption, tamper evidence (WORM storage, hash chaining), retention limits — prompt logs hold sensitive data
topic::aisec::monitor::confidence       # response confidence level: token log-probabilities, calibrated scores, self-consistency agreement — low confidence routes to human review; exposing raw scores helps inversion
topic::aisec::monitor::rate             # rate monitoring: requests and tokens per user, key, and IP over time — spikes flag extraction, scraping, DoS, or a leaked key
topic::aisec::monitor::cost             # AI cost monitoring: prompts (input tokens), responses (output tokens), storage (vector DB, logs, datasets), processing (GPU hours, fine-tuning) — budgets, alerts, denial of wallet
topic::aisec::monitor::drift            # drift monitoring: data drift (input distribution, PSI), concept drift (input-to-label relation), prediction drift — sudden shifts can signal poisoning or skewing
topic::aisec::monitor::quality-audit    # auditing for quality and compliance: sampled outputs checked for hallucinations, accuracy against ground truth, bias and fairness metrics; evidence kept for auditors
topic::aisec::monitor::access-audit     # access auditing: who used which model, data, and prompts; periodic access reviews; revoke unused keys and stale agent credentials
```

---

## AI-enabled Security Tools

```
topic::aisec::tool::ide-plugin         # IDE plug-ins: AI coding assistants (GitHub Copilot, Cursor) for secure code review, vulnerability explanations, and fixes (Copilot Autofix) — review generated code
topic::aisec::tool::browser-plugin     # browser plug-ins: AI extensions that summarize pages, flag phishing, or assist investigations — they can read every page, so vet permissions and data flows
topic::aisec::tool::cli-plugin         # CLI plug-ins: AI in the terminal (Claude Code, Gemini CLI, GitHub Copilot CLI) — log triage, command and script generation, explaining output; confirm before running
topic::aisec::tool::chatbot            # chatbots and security copilots: Microsoft Security Copilot, Gemini in Google Security Operations, CrowdStrike Charlotte AI, SentinelOne Purple AI — natural-language hunting, triage, summaries
topic::aisec::tool::personal-assistant # personal assistants: Microsoft 365 Copilot, Gemini in Workspace — they search everything the user can open, so overshared permissions become data exposure
topic::aisec::tool::mcp-server         # MCP servers as security tooling: connect an assistant to the SIEM, EDR, ticketing, threat-intel feeds, and scanners; scope each server's credentials and actions
```

---

## AI Security Use Cases

```
topic::aisec::use::signature-matching     # signature matching with AI: draft YARA, Sigma, and Snort rules from samples or reports, ML similarity (fuzzy hashing) for variants — still bound to known patterns
topic::aisec::use::code-quality           # code quality and linting: AI review of pull requests for bugs and insecure patterns, secure-fix suggestions — false positives and hallucinated fixes need human review
topic::aisec::use::vulnerability-analysis # vulnerability analysis: summarize and prioritize CVEs (EPSS, reachability, asset context), explain exploitability, AI-assisted fuzzing and bug finding (Big Sleep)
topic::aisec::use::automated-pentest      # automated penetration testing: AI agents run recon, chain exploits, and report (PentestGPT, XBOW) — written scope and authorization, human oversight
topic::aisec::use::anomaly-detection      # anomaly detection: unsupervised baselines of normal behavior (isolation forest, autoencoders, UEBA) flag deviations in logins, traffic, processes — tuned against false positives
topic::aisec::use::pattern-recognition    # pattern recognition: supervised classifiers for known-bad patterns — malware families, phishing emails, C2 beaconing, credential stuffing — vs anomaly detection for unknowns
topic::aisec::use::predictive-analysis    # predictive analysis: forecasting from historical data which assets are likely targets, which vulnerabilities are likely to be exploited (EPSS), and coming alert or capacity peaks — acting before the incident
topic::aisec::use::incident-management    # incident management: alert triage and deduplication, enrichment, correlation into incidents, timeline building, drafted reports — SOAR plus an LLM
topic::aisec::use::threat-modeling        # AI-assisted threat modeling: generate STRIDE threats and mitigations from architecture descriptions or diagrams (STRIDE GPT) — a draft for experts to review
topic::aisec::use::fraud-detection        # fraud detection: real-time transaction scoring, behavioral biometrics, graph analysis of fraud rings (Neo4j); heavy class imbalance, adaptive adversaries
topic::aisec::use::translation            # translation: foreign-language phishing, threat-intel reports, malware strings, and forum chatter translated for analysts — verify the critical passages
topic::aisec::use::summarization          # summarization: condense logs, alerts, incident threads, and threat-intel feeds for analysts and executives — check against the sources for omissions and hallucinations
```

---

## AI-enabled Attacks

How attackers use AI. Attacks on AI systems themselves are under Attacks on AI Systems.

```
topic::aisec::offense::deepfake             # deepfake impersonation: cloned voices and synthetic video of executives or relatives for fraud (Arup, 2024: about US$25M after a deepfake video call), vishing, KYC bypass
topic::aisec::offense::disinformation       # misinformation (false, spread without intent to deceive) vs disinformation (deliberately false, to deceive) — AI generates both at scale: fake articles, images, bot personas
topic::aisec::offense::deepfake-defense     # countering deepfakes: out-of-band callback verification, code words, liveness detection, deepfake detectors, C2PA provenance, awareness training
topic::aisec::offense::adversarial-networks # adversarial networks in attacks: GANs generate synthetic faces and identities, malware variants that evade classifiers (MalGAN), password guesses (PassGAN)
topic::aisec::offense::reconnaissance       # AI reconnaissance: automated OSINT — scrape and summarize staff, org charts, tech stack, and exposed services; an LLM ranks likely entry points
topic::aisec::offense::social-engineering   # AI social engineering: fluent, personalized spear phishing at scale in any language, chatbots that hold the conversation, malicious LLMs (WormGPT, FraudGPT)
topic::aisec::offense::obfuscation          # AI obfuscation: rewrite malware and phishing to evade signatures, polymorphic code regenerated on every run, obfuscated scripts
topic::aisec::offense::data-correlation     # automated data correlation: link breach dumps, social media, and public records to profile targets, de-anonymize users, and choose credentials to try
topic::aisec::offense::vector-discovery     # attack vector discovery: AI-driven fuzzing and code analysis find vulnerabilities and exposed paths faster than defenders patch
topic::aisec::offense::payload-generation   # payload generation: exploit code, phishing kits, and injection payloads generated and varied automatically to slip past filters
topic::aisec::offense::ai-malware           # AI-generated and AI-powered malware: LLM-written code lowers the skill bar; malware that calls a model at runtime to write its actions (PromptLock, 2025: Lua scripts from gpt-oss-20b through Ollama)
topic::aisec::offense::honeypot             # AI and honeypots: LLM-driven honeypots that emulate shells and services convincingly; attackers using ML to fingerprint and avoid decoys
topic::aisec::offense::ddos                 # AI-driven DDoS: botnets that adapt traffic patterns to evade mitigation, AI-chosen targets and timing, floods that mimic real users
```

---

## Security Automation with AI

```
topic::aisec::automate::low-code           # low-code and no-code automation: SOAR playbooks and workflows built from natural language (Tines, Torq, n8n) — governance for citizen-built automations
topic::aisec::automate::query-generation   # scripting with AI: natural language to detection queries (KQL, SPL, Sigma) and scripts (Python, PowerShell) — review and test before running
topic::aisec::automate::document-synthesis # document synthesis and summarization: draft policies, incident reports, post-mortems, and audit evidence from many sources
topic::aisec::automate::ticket-management  # incident response ticket management: auto-classify, deduplicate, enrich, prioritize, route, and update tickets in the ITSM (ServiceNow, Jira)
topic::aisec::automate::change-management  # change management with AI-assisted approvals: risk-score change requests, auto-approve low-risk standard changes, escalate the rest to the CAB (ITIL)
topic::aisec::automate::deploy-rollback    # automated deployment and rollback: canary or staged releases that roll back on their own when health checks or evals fail
topic::aisec::automate::ai-agents          # AI agents in security operations: triage-to-containment workflows with bounded autonomy — approval gates before destructive actions such as isolating a host
topic::aisec::automate::code-scanning      # CI/CD code scanning: SAST, DAST, and secret scanning with AI triage of findings and AI-proposed fixes on pull requests
topic::aisec::automate::sca                # software composition analysis: dependency vulnerabilities and licenses, SBOM generation, reachability — and checks for hallucinated package names
topic::aisec::automate::test-generation    # unit and regression testing: AI-generated tests in the pipeline, regression suites rerun on every change — review the generated assertions
topic::aisec::automate::model-testing      # model testing in CI/CD: eval suites, safety and red-team regression, model file scans, and bias checks gate the promotion of a model or prompt
```

---

## AI Governance

```
topic::aisec::gov::why-governance  # why AI needs its own governance: complexity, opacity, autonomy, speed and scale, data dependency, potential for misuse, probabilistic rather than deterministic output
topic::aisec::gov::coe             # AI Center of Excellence: cross-functional body that sets AI standards, approves use cases, shares patterns, and keeps the AI inventory
topic::aisec::gov::operating-model # governance operating models: centralized, federated (hub and spoke), decentralized — chosen by company size, maturity, industry, products, objectives, and risk tolerance
topic::aisec::gov::stakeholders    # governance stakeholders: board and executive sponsor, AI governance committee, legal, privacy, compliance, risk, security, HR, procurement, business owner — RACI, three lines model
topic::aisec::gov::policies        # AI policies and procedures: acceptable use, approved-tools list, data handling in prompts, model approval, AI incident reporting, exceptions
topic::aisec::gov::inventory       # AI inventory: register of AI systems, models, and use cases with owner, data, and risk tier — the base for governance and audits
topic::aisec::gov::incidents       # AI incident management: what counts as an AI incident, triage, rollback or shutdown, root cause (brittleness, poor data, insufficient testing, drift), records, external communication plan
topic::aisec::gov::build-roles     # AI build roles: data scientist (models, experiments), data engineer (pipelines), ML engineer (training to production), MLOps engineer (deployment, monitoring), platform engineer (infrastructure), AI architect (system design)
topic::aisec::gov::assurance-roles # AI assurance roles: AI security architect (secure design and controls), AI governance engineer (policy as code, control checks), AI risk analyst (risk assessment), AI auditor (independent compliance review)
```

---

## AI Risk

Responsible AI principles, bias and fairness, explainability, and differential privacy are tagged in `ai.md`.

```
topic::aisec::risk::assessment         # AI risk assessment: identify, rate likelihood × impact, record in a risk register, treat (mitigate, transfer, avoid, accept)
topic::aisec::risk::impact-assessment  # AI impact assessment: purpose, affected people, severity and likelihood of harm, mitigations, sign-off, review on change; fundamental rights impact assessment (FRIA, EU AI Act Art. 27) vs DPIA
topic::aisec::risk::harms              # who AI harms: individuals (rights, safety, livelihood), groups (discrimination), organizations (legal, financial, reputational), society (democracy, jobs, environment)
topic::aisec::risk::secondary-use      # secondary and unintended uses: function creep, foreseeable misuse, dual use, downstream harms — forecast them, then limit by intended-use statements, usage terms, technical limits, monitoring
topic::aisec::risk::data-leakage       # accidental data leakage: staff paste source code or PII into public chatbots (Samsung, 2023), providers train on inputs, assistants surface overshared files
topic::aisec::risk::reputational       # reputational and liability risk: offensive or wrong output in public — a company is bound by its chatbot's answers (Moffatt v. Air Canada, 2024)
topic::aisec::risk::model-performance  # accuracy and performance risk: hallucination, drift, degradation, uneven accuracy across groups — the impact grows with the stakes of the decision
topic::aisec::risk::ip                 # intellectual property risks: training on copyrighted or licensed data, infringing output, model license terms, trade secrets in prompts, unclear ownership of AI output
topic::aisec::risk::autonomous-systems # autonomous system risks: actions without human review, cascading errors across agents, unclear accountability — match autonomy to reversibility
topic::aisec::risk::shadow-ai          # shadow AI: unsanctioned AI tools and accounts outside IT (a form of shadow IT) — found through CASB, proxy, and DNS logs; answered with sanctioned alternatives, policy, DLP
topic::aisec::risk::transparency-docs  # transparency artifacts: model cards, datasheets for datasets, system cards, AI use disclosed to users
topic::aisec::risk::awareness-training # AI awareness training: acceptable use, data handling in prompts, spotting deepfakes and AI phishing, checking output — the AI literacy duty of the EU AI Act
```

---

## AI Compliance

```
topic::aisec::compliance::nist-ai-rmf        # NIST AI RMF 1.0 (AI 100-1, 2023): Govern, Map, Measure, Manage; trustworthy AI is valid and reliable, safe, secure and resilient, accountable and transparent, explainable and interpretable, privacy-enhanced, fair
topic::aisec::compliance::nist-genai-profile # NIST AI 600-1 Generative AI Profile (2024): 12 risks such as confabulation, information integrity, information security, data privacy, harmful bias, intellectual property, value chain
topic::aisec::compliance::iso-42001          # ISO/IEC 42001:2023: certifiable AI management system (AIMS) — policy, roles, risk and impact assessment, Annex A controls, Plan-Do-Check-Act
topic::aisec::compliance::iso-ai-standards   # other ISO/IEC AI standards: 23894 (AI risk management, built on ISO 31000), 42005 (AI system impact assessment), 22989 (concepts and terminology), 23053 (ML system framework)
topic::aisec::compliance::oecd-principles    # OECD AI Principles (2019, updated 2024): inclusive growth; human rights and democratic values, fairness and privacy included; transparency and explainability; robustness, security and safety; accountability — and the OECD definition of an AI system
topic::aisec::compliance::gdpr               # GDPR and AI: lawful basis for training on personal data, Art. 22 limits on solely automated decisions, DPIA for high-risk processing, erasure requests against trained models
topic::aisec::compliance::special-categories # special categories of data: GDPR Art. 9 bans processing without an exception such as explicit consent (health, ethnicity, beliefs, biometrics used to identify a person); Illinois BIPA (written release, private right of action)
topic::aisec::compliance::nondiscrimination  # nondiscrimination law and AI in hiring, credit, housing, insurance: disparate treatment vs disparate impact; Title VII, ADEA, ADA, ECOA (Regulation B without the effects test since July 2026), Fair Housing Act; NYC Local Law 144 bias audits; Mobley v. Workday
topic::aisec::compliance::consumer-law       # consumer protection law and AI: unfair or deceptive acts or practices under FTC Act Section 5 — exaggerated AI claims (AI washing, Operation AI Comply), undisclosed AI, fake reviews
topic::aisec::compliance::product-liability  # product liability and AI: design, manufacturing, and warning defects; Directive (EU) 2024/2853 treats software and AI as products under strict liability, for products placed on the market from 9 Dec 2026; the AI Liability Directive proposal was withdrawn
topic::aisec::compliance::us-ai-laws         # US AI laws: Colorado SB 26-189 (automated decisions; replaced SB 24-205, duties from 1 Jan 2027), Texas TRAIGA, Illinois HB 3773 (employment), California SB 53 (frontier developers); Executive Order 14365 vs federal preemption by statute
topic::aisec::compliance::korea-ai-basic-act # South Korea's AI Basic Act (in force 22 Jan 2026): high-impact AI, safety duties for high-performance AI, labels on generative AI output, domestic representative for foreign providers, fines deferred for at least a year
topic::aisec::compliance::sanctioned-tools   # sanctioned vs unsanctioned AI: approved tools with enterprise terms, SSO, and logging vs personal or unknown tools; the policy names which data each may receive
topic::aisec::compliance::private-vs-public  # private vs public models: self-hosted or private-tenant models with no training on inputs and controlled retention vs public consumer services
topic::aisec::compliance::sensitive-data     # sensitive data governance: which classes (PII, PHI, cardholder data under PCI DSS, secrets, source code) may reach which models, with approvals and records
topic::aisec::compliance::third-party        # third-party compliance evaluations: AI vendor due diligence — SOC 2 reports, ISO/IEC 42001 and 27001 certificates, questionnaires, contract terms on training, retention, subprocessors
topic::aisec::compliance::data-sovereignty   # data sovereignty: data stays subject to the laws where it is stored or processed — regional processing and residency options of AI services, GDPR cross-border transfer rules
```

---

## EU AI Act

```
topic::aisec::eu-ai-act::risk-tiers   # risk tiers: unacceptable (prohibited: social scoring, manipulative techniques, most real-time remote biometric identification; from 2 Dec 2026 non-consensual intimate imagery and child sexual abuse material), high-risk, limited (transparency duties), minimal
topic::aisec::eu-ai-act::high-risk    # high-risk systems (Annex III uses such as hiring, credit, education, critical infrastructure; Annex I product safety components): risk management, data governance, documentation, logging, human oversight, accuracy and cybersecurity, conformity assessment
topic::aisec::eu-ai-act::qms          # quality management system (Art. 17): a high-risk provider's documented policies and procedures — compliance strategy, design and test controls, data management, post-market monitoring, incident reporting, accountability; scaled to provider size
topic::aisec::eu-ai-act::post-market  # after release: provider's post-market monitoring system and plan (Art. 72); serious incident reports to the market surveillance authority (Art. 73) within 15 days, 10 for a death, 2 for a widespread infringement or critical infrastructure disruption
topic::aisec::eu-ai-act::transparency # transparency duties (Art. 50): tell people they are dealing with an AI, mark synthetic content in a machine-readable way, label deepfakes
topic::aisec::eu-ai-act::gpai         # general-purpose AI models: technical documentation, copyright policy, training-content summary; models with systemic risk (over 10^25 training FLOPs) add evaluations, incident reporting, cybersecurity; GPAI Code of Practice
topic::aisec::eu-ai-act::roles        # operator roles: provider (develops it or places it on the market), deployer (uses it professionally), importer, distributor — duties differ by role; reaches non-EU firms whose AI is used in the EU
topic::aisec::eu-ai-act::enforcement  # who enforces: the AI Office (general-purpose AI models), national market surveillance authorities (AI systems), notified bodies (third-party conformity assessment), the European AI Board (coordination)
topic::aisec::eu-ai-act::timeline     # timeline and penalties: in force August 2024; prohibitions and AI literacy from 2 Feb 2025; GPAI from 2 Aug 2025; high-risk from 2 Dec 2027 (Annex III) and 2 Aug 2028 (Annex I) after the Digital Omnibus; fines up to €35M or 7% of turnover (prohibited practices), €15M or 3% (other duties), €7.5M or 1% (misleading information)
```

---

## Bloom's Guidance

### Bloom's — the most common gap for AI Security

AI security decks drift to `bloom::remember`: list the OWASP entries, define membership inference, name the four
functions of the NIST AI RMF. The subject is used at `bloom::apply` and above: pick the controls for a described
deployment (a public chatbot that can read a customer database), match an attack to its compensating control, or place
a use case in the EU AI Act's risk tiers. `bloom::analyze` cards read evidence: gateway logs with a burst of
near-identical queries from one API key, a model whose accuracy fell on one class after retraining, a chatbot answer
that carries an external image URL. Which attack is it, and what would confirm it? `bloom::evaluate` cards weigh a
prompt firewall against model guardrails, a private model against a public service for sensitive data, or a
human in the loop against human oversight for an agent's actions.

| Level               | Example card                                                                                                                                                                            |
|---------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What are the four functions of the NIST AI Risk Management Framework?                                                                                                                   |
| `bloom::understand` | Why does overfitting make a model more exposed to membership inference?                                                                                                                 |
| `bloom::apply`      | A support chatbot can read order history and call a refund API. Which access controls and gateway controls should it get, and why?                                                      |
| `bloom::analyze`    | Gateway logs show 40,000 near-identical queries from one API key in a day, each requesting full confidence scores. Which attack is this, and which compensating controls would you add? |
| `bloom::evaluate`   | Legal contracts must be summarized by an LLM. Choose between a public chatbot, a private-tenant API, and a self-hosted open-weight model, and justify the choice.                       |
