# Security Tag Taxonomy

Tag taxonomy for information security, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::security` — all vendor-neutral information security knowledge lives under this single root.
Search with `tag:topic::security*` to find every card in the ecosystem.

**Scope:** Vendor-neutral information security as a security administrator practices it: security principles and
control types, change management, cryptography and PKI concepts, threat actors and threat intelligence, threat vectors,
vulnerabilities, attacks and their indicators, security architecture (cloud, Zero Trust, network, wireless, mobile,
physical, deception), data protection, resilience and recovery, security operations (hardening, application and email
security, asset and vulnerability management, monitoring, identity and access, automation, incident response,
forensics, logs), and the security program (governance, risk, third parties, compliance, privacy, laws, frameworks,
audits, penetration testing, awareness). A product, protocol, or tool with its own file keeps its depth there, and the
security of AI systems and AI in security operations live in `ai-security.md` and `ai.md` (see Related files).

**Version:** Mostly timeless concepts; the versioned standards as of 2026-12-13: NIST CSF 2.0, SP 800-61r3,
SP 800-63B-4, SP 800-88r2, and SP 800-207; ISO/IEC 27001:2022; PCI DSS v4.0.1; CIS Controls v8.1; CVSS v4.0; OWASP
Top 10:2025; MITRE ATT&CK v19 (Enterprise: 15 tactics); DMARC as RFC 9989 (May 2026); FIPS 203, 204, and 205 for
post-quantum cryptography. Checked 2026-12-13 against NIST (`csrc.nist.gov`, `pages.nist.gov`), `owasp.org`,
`attack.mitre.org`, `dmarc.org`, and PCI SSC sources; the CIS Controls, CVSS, ISO/IEC 27001, and FIPS versions were not
rechecked.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Every area stays at `topic::security::<area>::<leaf>`. Attacks are split into areas by kind (`malware::`, `social::`,
`net-attack::`, `app-attack::`, `cred-attack::`), not nested under one `attack::` level.

**Related files:**

- `ai-security.md` — `topic::aisec::*` owns attacks on AI systems (poisoning, model manipulation, sensitive information
  disclosure, insecure output handling), AI-enabled attacks (deepfakes, misinformation and disinformation), and AI in
  security operations (chatbots, agents, AI baselines and anomaly detection, UEBA); this file keeps the attacks,
  controls, and operations that don't depend on AI
- `ai.md` — `topic::ai::*` owns prompt injection, jailbreaks, adversarial evasion, hallucination, bias, explainability,
  AI privacy, and responsible AI principles (`prompt::*`, `safety::*`)
- `http.md` — `topic::http::*` owns TLS and X.509 certificates (`tls::*`: chain, CA, self-signed, wildcard, SAN, CRL,
  OCSP, pinning, validity periods, TLS attacks and downgrades), HTTP authentication schemes, cookie attributes (Secure,
  HttpOnly, SameSite), CORS, and security headers (HSTS, CSP); this file keeps PKI beyond the web (`pki::*`),
  cryptographic primitives (`crypto::*`), and the attack classes in general (`app-attack::*`, `net-attack::downgrade`)
- `linux.md` — `topic::linux::*` owns the Linux tools: firewalls (`sec::firewall::*`), SELinux and AppArmor, auditd,
  AIDE, fail2ban, GPG, `openssl` and `ssh-keygen` (CSR commands, FIDO keys), OpenVPN, WireGuard, strongSwan, nmap,
  tcpdump, syslog and rsyslog, and PAM; this file keeps the vendor-neutral concepts behind them (firewall types,
  mandatory access control, file integrity monitoring, VPN and IPsec, the CSR)
- `oauth2.md` — `topic::oauth2::*` owns OAuth 2.x, OpenID Connect, JWTs, and OIDC versus SAML; this file keeps SAML,
  LDAP, Kerberos, RADIUS and TACACS+, federation, and SSO (`iam::*`)
- `keycloak.md` — `topic::keycloak::*` owns Keycloak's SAML, LDAP and Kerberos federation, OTP, and WebAuthn
  configuration; this file keeps the protocols and the authenticator types (`iam::*`, `authn::*`)
- `aws.md` — `topic::aws::*` owns AWS services (KMS, CloudHSM, WAF, Shield, GuardDuty, Security Hub) and AWS's own
  shared responsibility model and DR strategies; this file keeps the vendor-neutral models (`arch::shared-responsibility`,
  `resilience::*`)
- `hashicorp.md` — `topic::hashicorp::*` owns Vault (secrets engines, the PKI engine, transit encryption); this file
  keeps secrets and key management as concepts (`crypto::kms`, `vuln::hardcoded-secrets`)
- `python.md` — `topic::python::sec::*` keeps security in Python code: secure coding (`sec::vuln::*`, `sec::coding::*`)
  and cryptography with hashlib, secrets, and cryptography (`sec::crypto::*`); its vendor-neutral leaves
  (`sec::fundamentals`, `threats`, `compliance`, `systems`, `authn`, `cloud`) predate this file, which owns those
  concepts for new cards
- `kubernetes.md` — `topic::k8s::security::*` owns Kubernetes security, the cluster threat model, and the frameworks as
  applied to clusters; this file keeps the general frameworks (STRIDE, ATT&CK, the Kill Chain in `threat::*`)
- `rest.md` — `topic::rest::security::*` owns API boundary security (401 vs 403, API keys, 429 rate limiting, input
  validation at the API); this file keeps input validation in general (`appsec::input-validation`) and WAF rate rules
  (`netsec::waf`)

---

## Table of Contents

- [Security Principles](#security-principles)
- [Security Controls](#security-controls)
- [Change Management](#change-management)
- [Cryptography](#cryptography)
- [Public Key Infrastructure](#public-key-infrastructure)
- [Threat Actors and Intelligence](#threat-actors-and-intelligence)
- [Threat Vectors and Attack Surfaces](#threat-vectors-and-attack-surfaces)
- [Vulnerabilities](#vulnerabilities)
- [Malware](#malware)
- [Social Engineering](#social-engineering)
- [Network Attacks](#network-attacks)
- [Application Attacks](#application-attacks)
- [Credential Attacks](#credential-attacks)
- [Indicators of Compromise](#indicators-of-compromise)
- [Architecture Models](#architecture-models)
- [Zero Trust Architecture](#zero-trust-architecture)
- [Network Security](#network-security)
- [Wireless Security](#wireless-security)
- [Mobile Device Security](#mobile-device-security)
- [Physical Security](#physical-security)
- [Deception Technology](#deception-technology)
- [Data Protection](#data-protection)
- [Resilience and Recovery](#resilience-and-recovery)
- [Endpoint Security](#endpoint-security)
- [Application Security](#application-security)
- [Email Security](#email-security)
- [Asset Management](#asset-management)
- [Vulnerability Management](#vulnerability-management)
- [Security Monitoring](#security-monitoring)
- [Identity and Accounts](#identity-and-accounts)
- [Authentication](#authentication)
- [Access Control](#access-control)
- [Security Automation](#security-automation)
- [Incident Response](#incident-response)
- [Digital Forensics](#digital-forensics)
- [Logs and Data Sources](#logs-and-data-sources)
- [Security Governance](#security-governance)
- [Risk Management](#risk-management)
- [Third-Party Risk](#third-party-risk)
- [Compliance](#compliance)
- [Privacy](#privacy)
- [Laws and Regulations](#laws-and-regulations)
- [Frameworks and Standards](#frameworks-and-standards)
- [Audits and Assessments](#audits-and-assessments)
- [Penetration Testing](#penetration-testing)
- [Security Awareness](#security-awareness)
- [Bloom's Guidance](#blooms-guidance)

---

## Security Principles

```
topic::security::principle::cia-triad            # confidentiality, integrity, availability: the controls behind each (encryption, hashes and signatures, redundancy) and the opposite of each (disclosure, alteration, denial — DAD)
topic::security::principle::aaa                  # authentication (prove an identity), authorization (grant rights), accounting (record actions); authenticating people vs systems and devices; AAA servers
topic::security::principle::non-repudiation      # non-repudiation: a sender can't deny a message or action — digital signatures with a private key only they hold, signed audit trails; a MAC or shared key gives integrity without it
topic::security::principle::defense-in-depth     # defense in depth: layered, independent controls (perimeter, network, host, application, data, people) so one failure isn't a breach; control and vendor diversity
topic::security::principle::least-privilege      # least privilege: the minimum rights for the task and no longer than needed — standard vs admin accounts, scoped service accounts, JIT elevation
topic::security::principle::zero-trust           # Zero Trust principles: never trust, always verify; assume breach; verify every request explicitly (identity, device health, context); no implicit trust from network location (NIST SP 800-207)
topic::security::principle::separation-of-duties # separation of duties: no one person completes a sensitive task alone (request vs approve a payment, write vs deploy code); dual control, two-person integrity; job rotation and mandatory vacations expose fraud
topic::security::principle::implicit-deny        # implicit (default) deny: whatever isn't explicitly allowed is blocked — the last rule of a firewall ACL, allow lists over deny lists
topic::security::principle::secure-by-design     # secure by design and by default: security in requirements and architecture, secure defaults, minimal attack surface, failing securely
```

---

## Security Controls

```
topic::security::control::technical    # technical (logical) controls: implemented in systems — firewalls, encryption, ACLs, MFA, EDR, DLP
topic::security::control::managerial   # managerial (administrative) controls: decisions and documents that direct security — policies, risk assessments, security plans, vendor reviews
topic::security::control::operational  # operational controls: carried out by people day to day — awareness training, guards, log review, change reviews, running backups
topic::security::control::physical     # physical (environmental) controls: protect sites and hardware — fences, locks, badges, access vestibules, CCTV, fire suppression, HVAC
topic::security::control::preventive   # preventive controls: stop an incident before it happens — firewall rules, MFA, locks, input validation, account lockout
topic::security::control::deterrent    # deterrent controls: discourage an attacker without stopping one — warning banners, visible cameras, lighting, signs, sanctions in policy
topic::security::control::detective    # detective controls: find an incident during or after it — IDS, SIEM alerts, log review, motion sensors, audits, file integrity monitoring
topic::security::control::corrective   # corrective controls: limit the damage and restore — restoring from backup, patching an exploited flaw, reimaging, quarantining malware
topic::security::control::compensating # compensating controls: an alternative when the required control isn't feasible — segmenting an unpatchable system, extra monitoring in place of separation of duties; documented and approved
topic::security::control::directive    # directive controls: tell people what to do — policies, procedures, the AUP, "authorized personnel only" signs; they rely on compliance
topic::security::control::classifying  # classifying a control on both axes: category (technical, managerial, operational, physical) is how it is implemented, type (preventive, deterrent, detective, corrective, compensating, directive) is what it does; one control can have several types
```

---

## Change Management

```
topic::security::change::process               # change management process: request, impact analysis, approval, test, schedule, implement, verify, document; standard vs normal vs emergency changes
topic::security::change::cab                   # change advisory board (CAB): reviews and approves normal changes, the approval process, an emergency CAB for urgent fixes
topic::security::change::ownership             # ownership and stakeholders: the change owner who manages it and answers for it, the stakeholders who are affected and consulted
topic::security::change::impact-analysis       # impact analysis: what the change touches, its risk, the cost of doing it vs not doing it, the systems and users affected
topic::security::change::test-results          # test results: the change validated in a sandbox or staging environment before production, the evidence attached to the request
topic::security::change::backout-plan          # backout (rollback) plan: how to return to the last known good state if the change fails — snapshots, backups, previous versions
topic::security::change::fail-forward          # fail forward: fixing a failed change with a further change instead of rolling back — when a rollback is impossible (schema or data migrations) or riskier
topic::security::change::maintenance-window    # maintenance window: an agreed time of least business impact for changes, announced to users and stakeholders
topic::security::change::sop                   # standard operating procedures for changes: repeatable, pre-approved steps for standard changes
topic::security::change::allow-deny-lists      # allow and deny lists in a change: application, firewall, and filter lists that must be updated so the changed system still runs and nothing extra is opened
topic::security::change::restricted-activities # restricted activities: what the implementer may and may not do within the approved scope of a change
topic::security::change::downtime              # downtime and restarts: planned outage, service restart vs application restart, the effect on availability and on users
topic::security::change::legacy-applications   # legacy applications in a change: undocumented, fragile, unsupported systems that may break and need extra testing
topic::security::change::dependencies          # dependencies: services, libraries, and systems that rely on the changed component and must be changed, tested, or restarted with it
topic::security::change::documentation         # documentation: updating network diagrams, policies, and procedures after a change; the change record as an audit trail
topic::security::change::version-control       # version control: tracked versions of code, configuration, and documents (Git), rollback to a known version, who changed what
```

---

## Cryptography

```
topic::security::crypto::symmetric         # symmetric encryption: one shared secret key, fast, for bulk data — AES-128/256, ChaCha20; the key distribution problem; DES, 3DES, and RC4 deprecated
topic::security::crypto::asymmetric        # asymmetric encryption: a public/private key pair — encrypt with the recipient's public key, sign with your own private key; RSA, ECC; slow, so used to exchange keys or sign
topic::security::crypto::hybrid            # hybrid encryption: asymmetric crypto exchanges or wraps a symmetric session key that encrypts the data — TLS, PGP, envelope encryption
topic::security::crypto::block-stream      # block ciphers (AES on 128-bit blocks) vs stream ciphers (ChaCha20, RC4); modes: ECB leaks patterns, CBC needs a random IV, GCM is authenticated (AEAD)
topic::security::crypto::algorithms        # choosing algorithms: AES, ChaCha20, RSA, ECDSA and Ed25519, DH and ECDH, SHA-2 and SHA-3; deprecated DES, 3DES, RC4, MD5, SHA-1; FIPS 140-3 validated modules
topic::security::crypto::key-length        # key length and strength: AES-128 vs AES-256, RSA 2048/3072/4096, ECC P-256 about as strong as RSA 3072; longer keys raise brute-force cost
topic::security::crypto::key-exchange      # key exchange: Diffie-Hellman and ECDH derive a shared secret over an open channel; ephemeral DHE/ECDHE for forward secrecy; in-band vs out-of-band key distribution
topic::security::crypto::hashing           # hashing algorithms: one-way, fixed-length digests for integrity — SHA-256, SHA-3; MD5 and SHA-1 broken by collisions; hashing vs encryption (no key, not reversible)
topic::security::crypto::hmac              # HMAC: a hash keyed with a shared secret — integrity and the sender's authenticity, no non-repudiation; HMAC-SHA256 in APIs and JWTs
topic::security::crypto::salting           # salting: a unique random value per password before hashing defeats rainbow tables and reveals no identical passwords; a pepper as a server-side secret
topic::security::crypto::key-stretching    # key stretching: make each guess expensive — PBKDF2 iterations, the bcrypt cost factor, memory-hard scrypt and Argon2id; for stored passwords and keys derived from passphrases
topic::security::crypto::digital-signature # digital signatures: hash the message, sign the hash with the private key, verify with the public key — integrity, authentication, non-repudiation; RSA-PSS, ECDSA, Ed25519
topic::security::crypto::encryption-levels # encryption levels: full disk (BitLocker, FileVault, LUKS), partition, volume, file (EFS), database (TDE), record or column — what each protects against (a stolen disk vs a logged-in attacker)
topic::security::crypto::transport         # transport and communication encryption: TLS, IPsec, SSH, WPA3 — data in transit; end-to-end vs hop-by-hop encryption
topic::security::crypto::obfuscation       # obfuscation: hiding data or code without relying on a key — steganography (data in images or audio), code obfuscation and packing, encoding; obscurity, not secrecy
topic::security::crypto::tpm               # Trusted Platform Module: a chip that holds keys and boot measurements (PCRs) — sealing BitLocker keys, measured boot, device attestation, hardware root of trust; TPM 2.0
topic::security::crypto::hsm               # hardware security module: tamper-resistant appliance or card that generates, stores, and uses keys without exposing them — CA keys, payment PINs, FIPS 140-3 level 3, cloud HSMs
topic::security::crypto::kms               # key management system: central creation, storage, rotation, access control, and audit of keys; key hierarchy (KEK and DEK), envelope encryption, BYOK and HYOK
topic::security::crypto::secure-enclave    # secure enclaves and TEEs: isolated processor areas for keys and biometric data (Apple Secure Enclave, Intel SGX and TDX, ARM TrustZone) — protect data in use
topic::security::crypto::key-lifecycle     # key management life cycle: generation, distribution, storage, rotation, revocation, archival, destruction; crypto-periods, split knowledge between key custodians
topic::security::crypto::blockchain        # blockchain and the open public ledger: append-only chain of hashed blocks replicated across nodes — tamper evidence by consensus; uses beyond currency
topic::security::crypto::post-quantum      # post-quantum cryptography: Shor's algorithm breaks RSA and ECC; FIPS 203 ML-KEM, FIPS 204 ML-DSA, FIPS 205 SLH-DSA (2024); harvest now, decrypt later; crypto agility
topic::security::crypto::collision         # collision and birthday attacks: two inputs with the same digest — the birthday paradox halves a hash's effective strength (2^(n/2)); forged certificates on MD5 and SHA-1
topic::security::crypto::randomness        # randomness: CSPRNG vs PRNG, entropy sources, nonces and IVs that must never repeat; weak random numbers break keys (Debian OpenSSL, 2008)
```

---

## Public Key Infrastructure

```
topic::security::pki::components     # PKI components: certificate authority, registration authority (RA), certificate repository, revocation services, key pairs, certificate policy (CP) and practice statement (CPS)
topic::security::pki::key-roles      # which key does what in a PKI: the public key in the certificate encrypts to and verifies its owner; the private key never leaves the owner or the HSM, decrypts and signs
topic::security::pki::key-escrow     # key escrow: a trusted third party or internal escrow holds copies of private keys so encrypted data can be recovered; key recovery agents; the risk of a central key store
topic::security::pki::ca-models      # public third-party CA vs private enterprise CA vs self-signed: who trusts it, cost, use cases (public websites vs internal devices, users, code); offline root, issuing intermediates
topic::security::pki::root-of-trust  # root of trust: the anchor every trust decision chains back to — root CA certificates in trust stores, hardware roots (TPM, HSM, secure enclave); its compromise breaks everything below it
topic::security::pki::csr            # certificate signing request (CSR): generate the key pair, put the public key and subject (CN, SANs) into a CSR signed with the private key, send it to the CA; the CA never sees the private key
topic::security::pki::cert-types     # certificate types by use: TLS server, client (user or machine), code signing, email (S/MIME), CA certificates; domain (DV), organization (OV), and extended validation (EV)
topic::security::pki::cert-lifecycle # certificate life cycle management: issuance, inventory, expiry monitoring, automated renewal (ACME), revocation on key compromise or change of affiliation, short-lived certificates
```

---

## Threat Actors and Intelligence

```
topic::security::threat::nation-state    # nation-state (state-sponsored) actors: highest resources and sophistication, espionage and sabotage, APT campaigns (APT28, Lazarus Group), long dwell time
topic::security::threat::organized-crime # organized crime and crime syndicates: financially motivated — ransomware-as-a-service affiliates, extortion, fraud; well funded
topic::security::threat::unskilled       # unskilled attackers (script kiddies): run tools and exploits they didn't write; low sophistication, notoriety or curiosity
topic::security::threat::hacktivist      # hacktivists: ideological or political motives — DDoS, defacement, doxxing, leaks
topic::security::threat::insider         # malicious insiders: employees, contractors, or partners abusing legitimate access — data theft, sabotage, revenge; detected by monitoring and least privilege
topic::security::threat::accidental      # accidental and unintentional threats: well-meaning staff who misconfigure systems, misdirect email, or fall for a lure — reduced by training, guardrails, and DLP
topic::security::threat::competitor      # competitors: corporate espionage, theft of intellectual property, disruption of a rival
topic::security::threat::terrorist       # terrorists: attacks on critical infrastructure and OT for fear and chaos
topic::security::threat::motivations     # motivations: financial gain, extortion and blackmail, espionage, data exfiltration and IP theft, disruption and chaos, notoriety, revenge, ideological and political beliefs, ethical (white hat), curiosity, war, influence
topic::security::threat::attributes      # actor attributes: internal vs external, resources and funding, sophistication and capability — how they shape likelihood and the controls you need
topic::security::threat::apt             # advanced persistent threat: well-resourced, stealthy, long-term intrusion with a specific objective — living off the land, custom malware, slow exfiltration
topic::security::threat::intel-sources   # threat intelligence sources: OSINT, proprietary and commercial feeds, information-sharing communities (ISACs), government advisories (CISA), the dark web, internal telemetry
topic::security::threat::feeds           # threat feeds: machine-readable indicators shared as STIX over TAXII; reputation lists; feed quality (timeliness, accuracy, relevance, confidence), aging out old indicators
topic::security::threat::intel-lifecycle # threat intelligence life cycle: requirements, collection, processing, analysis, dissemination, feedback; strategic vs operational vs tactical intelligence
topic::security::threat::mitre-attack    # MITRE ATT&CK: matrices of adversary tactics (the why) and techniques and sub-techniques (the how, T-IDs) from real intrusions; Enterprise has 15 tactics since v19 split Defense Evasion into Stealth and Defense Impairment; Mobile and ICS matrices
topic::security::threat::kill-chain      # Cyber Kill Chain (Lockheed Martin): reconnaissance, weaponization, delivery, exploitation, installation, command and control, actions on objectives — break the chain early
topic::security::threat::diamond-model   # Diamond Model of Intrusion Analysis: adversary, capability, infrastructure, and victim for each event; pivoting between the vertices links events into activity threads
topic::security::threat::modeling        # threat modeling: STRIDE (spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege), PASTA, attack trees, DREAD scoring; data-flow diagrams and trust boundaries
```

---

## Threat Vectors and Attack Surfaces

```
topic::security::vector::attack-surface        # threat vector (the path an attack takes) vs attack surface (every point exposed to attack); reducing the surface: fewer services, ports, accounts, and integrations
topic::security::vector::message               # message-based vectors: email, SMS, RCS, instant messaging, collaboration tools (Teams, Slack) — malicious links and files, spoofed senders, external-tenant chats
topic::security::vector::image                 # image-based vectors: QR codes hiding URLs, embedded content (remote images, tracking pixels), malicious image files; fake CAPTCHA pages that trick users into pasting commands (ClickFix)
topic::security::vector::attachment            # attachment- and file-based vectors: Office documents with embedded macros, RTF exploits, malicious PDFs (scripts, launch actions), archives and ISO or LNK files that bypass Mark of the Web
topic::security::vector::browser               # browser-based vectors: malicious or hijacked extensions, malicious JavaScript, saved passwords in browser password managers, stolen cookies and session tokens that bypass MFA
topic::security::vector::network               # network-based vectors: exposed infrastructure devices (edge VPN gateways, firewalls, routers), virtualized network devices, stolen session keys; unsecured wired and wireless networks
topic::security::vector::remote-access         # remote access vectors: RDP, VNC, and VPN gateways exposed to the internet — brute force, stolen credentials, unpatched appliances
topic::security::vector::endpoint              # endpoint-based vectors: mobile devices, tablets, workstations, servers, and trusted devices whose trust an attacker inherits
topic::security::vector::living-off-the-land   # living off the land: abusing built-in tools (PowerShell, WMI, certutil, rundll32, PsExec, bash, curl) — LOLBins blend into admin activity and need no dropped malware
topic::security::vector::supply-chain-provider # supply chain through providers: managed service providers and their RMM tools, SaaS providers, contractors, logistics and hardware providers — one compromise reaches many customers (Kaseya VSA)
topic::security::vector::supply-chain-software # software supply chain: compromised build systems and signed updates (SolarWinds), malicious or typosquatted dependencies, compromised maintainers (the xz Utils backdoor)
topic::security::vector::removable-media       # external media: malicious USB drives dropped for victims, keystroke-injection devices (BadUSB, Rubber Ducky), malicious charging cables, autorun
topic::security::vector::human                 # human-based vectors: impersonation, contractors and visitors with physical access, spoofed biometrics, help-desk pretexting
topic::security::vector::iot                   # IoT-based vectors: cameras, sensors, printers, smart devices — default credentials, no patching, flat networks; IoT botnets (Mirai)
topic::security::vector::ot                    # OT-based vectors: ICS, SCADA, and PLCs reached through IT/OT convergence and remote vendor access; insecure industrial protocols (Modbus, DNP3); physical-world impact (Stuxnet)
topic::security::vector::default-credentials   # default and unchanged credentials: vendor admin passwords and SNMP community strings published online and never changed
```

---

## Vulnerabilities

```
topic::security::vuln::unsupported-legacy    # unsupported, obsolete, and legacy systems: end-of-life (EOL) and end-of-service-life products get no patches — isolate, compensate, plan the replacement
topic::security::vuln::unpatched             # unpatched systems: known CVEs left open — patch latency, the window between disclosure and exploitation
topic::security::vuln::unmanaged             # unmanaged systems: devices outside the asset inventory, EDR, and patching — no visibility, no updates
topic::security::vuln::rogue-devices         # rogue devices: unauthorized hardware on the network — rogue access points, personal routers, implants; found by NAC, scanning, and WIPS
topic::security::vuln::shadow-it             # shadow IT: systems and SaaS adopted without IT approval — unmanaged data, unvetted vendors, no logging; discovery through a CASB
topic::security::vuln::ports-services        # open ports and unnecessary services: every listening service is attack surface — disable what isn't needed, restrict the rest with host firewalls and ACLs
topic::security::vuln::race-condition        # race conditions: time-of-check to time-of-use (TOCTOU) — state changes between the check and the use (symlink swaps, double spending)
topic::security::vuln::malicious-update      # malicious updates: a tampered or hijacked update channel pushes malware as a trusted update — verify signatures, pin update sources
topic::security::vuln::hardcoded-secrets     # hardcoded secrets: passwords, API keys, and private keys in source code, configuration, or container images — extracted from repositories and binaries; use a secrets manager
topic::security::vuln::exception-handling    # unsafe exception handling: stack traces and verbose errors that leak internals; unhandled errors that fail open, crash, or skip checks
topic::security::vuln::os                    # OS-based vulnerabilities: kernel and privilege-escalation flaws, insecure default services, weak file permissions, missing OS updates
topic::security::vuln::firmware-hardware     # firmware and hardware vulnerabilities: outdated BIOS/UEFI and device firmware that is rarely patched, CPU side channels (Spectre, Meltdown), end-of-life hardware
topic::security::vuln::virtualization        # virtualization vulnerabilities: VM escape to the hypervisor, resource reuse (memory or disk not cleared between tenants), VM sprawl, hypervisor flaws
topic::security::vuln::zero-day              # zero-day: a vulnerability the vendor doesn't know about or hasn't patched, exploited before a fix — met with behavior-based detection, least privilege, segmentation
topic::security::vuln::cryptographic         # cryptographic vulnerabilities: weak or deprecated algorithms and protocols, short keys, poor key management, expired certificates, predictable random numbers
topic::security::vuln::stale-credentials     # unmanaged and stale credentials: orphaned accounts of former staff, unused service accounts, keys and tokens never rotated, shared accounts
topic::security::vuln::identity-provider     # identity provider weaknesses: a compromised IdP or stolen token-signing key forges access to every federated app (Golden SAML); weak IdP admin security, misconfigured trusts
topic::security::vuln::misconfiguration      # misconfiguration: default settings, open admin consoles, permissive ACLs, security groups open to 0.0.0.0/0, debug modes in production
topic::security::vuln::public-repository     # public repositories: secrets, internal code, and infrastructure details pushed to public Git repositories or package registries; history and forks keep them after deletion
topic::security::vuln::public-object-storage # public object storage: buckets and blob containers left public or listable (S3, Azure Blob Storage, Google Cloud Storage) — mass data exposure; block public access by default
```

---

## Malware

```
topic::security::malware::ransomware # ransomware: encrypts data and demands payment; double extortion (steal, then encrypt), ransomware-as-a-service; indicators: mass file renames, deleted shadow copies (vssadmin)
topic::security::malware::trojan     # trojan: malware disguised as legitimate software; remote access trojans (RATs) give the attacker control and a backdoor
topic::security::malware::worm       # worm: spreads across networks by itself, exploiting a service flaw without user action (WannaCry through SMBv1 EternalBlue)
topic::security::malware::virus      # virus: attaches to a host file and needs a user to run it to spread — file infector, boot sector, macro, polymorphic
topic::security::malware::spyware    # spyware: covertly collects activity, credentials, and data; stalkerware; infostealers harvesting browser passwords and session cookies
topic::security::malware::adware     # adware and bloatware: unwanted advertising and preinstalled software — attack surface and data collection; potentially unwanted programs (PUPs)
topic::security::malware::rootkit    # rootkit: hides itself and other malware at kernel, bootloader, or firmware level — detected from outside the running OS; secure boot as prevention
topic::security::malware::keylogger  # keylogger: software or hardware that records keystrokes to capture credentials
topic::security::malware::logic-bomb # logic bomb: code planted to fire on a condition or date (often by an insider), deleting or corrupting data
topic::security::malware::fileless   # fileless malware: runs in memory through PowerShell, WMI, or the registry without writing an executable to disk — evades file scanning; found by EDR behavior and memory analysis
topic::security::malware::botnet     # bots and botnets: infected hosts controlled through command and control (C2) for DDoS, spam, and credential stuffing; IoT botnets
topic::security::malware::analysis   # malware analysis: static (hashes, strings, imports, without running it) vs dynamic (detonation in a sandbox, observed behavior); signature vs heuristic detection
```

---

## Social Engineering

Deepfakes and AI-generated misinformation and disinformation are tagged in `ai-security.md` (Related files).

```
topic::security::social::principles     # why social engineering works: authority, urgency, scarcity, intimidation, familiarity, social proof (consensus), trust
topic::security::social::phishing       # phishing: fraudulent email luring users to malicious links or attachments — credential-harvesting pages, adversary-in-the-middle kits (Evilginx) that steal session cookies
topic::security::social::spear-phishing # spear phishing: phishing aimed at one person or group with researched details — names, projects, vendors
topic::security::social::whaling        # whaling: spear phishing aimed at executives — fake legal, board, or tax matters, wire transfer approvals
topic::security::social::vishing        # vishing: voice phishing — fake help desk, bank, or IT support calls, caller-ID spoofing, cloned voices; password and MFA resets through the help desk
topic::security::social::smishing       # smishing: phishing by SMS and RCS — fake delivery, toll, and bank texts with links
topic::security::social::quishing       # quishing: phishing through QR codes in email, PDFs, posters, or parking meters — leads to credential pages and slips past URL filters
topic::security::social::impersonation  # impersonation and pretexting: posing as IT, a vendor, an executive, or a colleague with an invented scenario (the pretext) to obtain information or access
topic::security::social::bec            # business email compromise: a compromised or spoofed executive or vendor mailbox asks for wire transfers, gift cards, or changed bank details; verify through a known channel
topic::security::social::watering-hole  # watering hole attack: compromising a website a target group visits so it infects its visitors
topic::security::social::typosquatting  # typosquatting and brand impersonation: look-alike domains (paypa1.com, homoglyphs), fake sites and apps that copy a brand
```

---

## Network Attacks

```
topic::security::net-attack::ddos            # DDoS: volumetric floods, protocol attacks (SYN flood), application-layer floods (HTTP); botnets; mitigation by scrubbing services, CDNs, anycast, rate limits
topic::security::net-attack::amplification   # reflected and amplified DDoS: spoofed source addresses and small requests to open DNS, NTP, memcached, or CLDAP servers send large replies to the victim
topic::security::net-attack::dns             # DNS attacks: DNS hijacking (changed registrar or resolver records), domain hijacking, DNS tunneling for C2 and exfiltration, NXDOMAIN floods
topic::security::net-attack::cache-poisoning # DNS cache poisoning: forged answers planted in a resolver's cache redirect every user of it (the Kaminsky attack); source-port randomization, DNSSEC validation
topic::security::net-attack::downgrade       # protocol downgrade: forcing a weaker protocol or setting — SSL stripping to plain HTTP, NTLMv1 or SMBv1 fallback, WPA3 transition mode to WPA2
topic::security::net-attack::on-path         # on-path (man-in-the-middle) attacks: intercepting and altering traffic between two parties — ARP poisoning, rogue DHCP or Wi-Fi, proxy insertion; man-in-the-browser; mitigated by encryption with authenticated endpoints
topic::security::net-attack::sniffing        # sniffing: capturing traffic in promiscuous mode or from a mirror port, reading cleartext protocols (Telnet, FTP, HTTP, SNMPv1); MAC flooding to make a switch flood frames
topic::security::net-attack::spoofing        # spoofing: forged IP source addresses, MAC addresses, ARP replies, or caller ID to impersonate a trusted source or get past filters
topic::security::net-attack::rogue           # rogue network services: rogue DHCP servers handing out an attacker's gateway and DNS, rogue switches; countered by DHCP snooping, dynamic ARP inspection, port security
```

---

## Application Attacks

```
topic::security::app-attack::sql-injection        # SQL injection: untrusted input changes a query's meaning (' OR 1=1 --, UNION, blind and time-based); parameterized queries, least-privilege database accounts, WAF
topic::security::app-attack::injection            # other injection: OS command injection through shell metacharacters (; | &&), LDAP injection, XML injection and XXE — avoid the shell, validate and encode input
topic::security::app-attack::xss                  # cross-site scripting: attacker script runs in the victim's browser — stored, reflected, DOM-based; output encoding, input validation, CSP, HttpOnly cookies
topic::security::app-attack::csrf                 # cross-site request forgery: the victim's browser sends an authenticated request the attacker crafted — anti-CSRF tokens, SameSite cookies, re-authentication
topic::security::app-attack::ssrf                 # server-side request forgery: the server fetches an attacker-chosen URL — internal services, cloud metadata endpoints (169.254.169.254); outbound allow lists, IMDSv2
topic::security::app-attack::buffer-overflow      # buffer overflow: writing past a buffer overwrites adjacent memory (stack, heap) to crash or run code; bounds checking, DEP/NX, ASLR, stack canaries, memory-safe languages
topic::security::app-attack::memory-injection     # memory injection: code injected into another process's memory (DLL injection, process hollowing) to run inside a trusted process
topic::security::app-attack::replay               # application replay: captured requests or session tokens resent to repeat a transaction or take over a session — nonces, timestamps, short-lived tokens, TLS
topic::security::app-attack::session-hijacking    # session hijacking: stolen or predicted session IDs (sniffing, XSS, infostealer cookies, session fixation) take over a logged-in session; new session ID at login, token binding
topic::security::app-attack::privilege-escalation # privilege escalation: vertical (user to admin or root through a flaw or misconfiguration) vs horizontal (another user's data at the same level, IDOR)
topic::security::app-attack::directory-traversal  # directory (path) traversal: ../ sequences and encodings (%2e%2e%2f) read files outside the web root (/etc/passwd); canonicalize paths, allow lists, chroot
topic::security::app-attack::deserialization      # insecure deserialization: untrusted serialized objects run code when loaded (Java, PHP, Python pickle) — avoid native serialization or sign the data
```

---

## Credential Attacks

```
topic::security::cred-attack::brute-force         # brute force: trying every combination — online against a login (slowed by lockout and rate limits) vs offline against stolen hashes (GPU cracking, Hashcat); dictionary and hybrid variants
topic::security::cred-attack::password-spraying   # password spraying: a few common passwords tried against many accounts to stay under lockout thresholds; one or two failures on many accounts from one source
topic::security::cred-attack::credential-stuffing # credential stuffing: username and password pairs from other breaches replayed at scale; defeated by MFA, breached-password checks, bot detection
topic::security::cred-attack::rainbow-tables      # rainbow tables: precomputed hash chains that reverse unsalted hashes quickly; why salts make them useless
topic::security::cred-attack::user-enumeration    # user enumeration: telling valid from invalid usernames by error messages, timing, or password-reset responses; generic errors, uniform timing
topic::security::cred-attack::replay              # credential replay: captured NTLM hashes (pass-the-hash) or Kerberos tickets (pass-the-ticket, golden and silver tickets) reused without cracking; Kerberoasting
topic::security::cred-attack::mfa-bypass          # MFA bypass: push fatigue (MFA bombing), SIM swapping to receive SMS codes, adversary-in-the-middle proxies stealing session cookies, help-desk resets; phishing-resistant MFA (FIDO2)
```

---

## Indicators of Compromise

```
topic::security::ioc::atomic               # atomic indicators: file hashes, IP addresses, domains, and URLs — cheap for an attacker to change (the Pyramid of Pain), so detecting TTPs lasts longer
topic::security::ioc::malicious-process    # malicious processes: unknown or misnamed binaries (svch0st.exe), odd parent-child chains (Word starting PowerShell), processes running from temp folders
topic::security::ioc::file-artifacts       # file system artifacts: new files in startup and temp locations, dropped tools, modified system files, new scheduled tasks and services
topic::security::ioc::plaintext-strings    # plaintext strings: credentials, URLs, IP addresses, or commands readable in binaries, memory, or traffic (the strings command)
topic::security::ioc::timestamps           # timestamp indicators: activity outside working hours, timestomping (altered file times), gaps and out-of-cycle entries in log timelines
topic::security::ioc::log-manipulation     # log manipulation: cleared event logs (Windows event 1102), missing logs, disabled auditing — an attacker covering tracks
topic::security::ioc::resource-consumption # excessive resource consumption: CPU spikes (cryptominers), bandwidth surges (exfiltration, DDoS bots), full disks, unusual memory use
topic::security::ioc::inaccessibility      # resource inaccessibility and blocked content: files encrypted or locked, services down, security updates and vendor sites blocked by malware
topic::security::ioc::account-lockout      # account lockout: many accounts or one privileged account locked by failed guesses — brute force or spraying in progress
topic::security::ioc::impossible-travel    # impossible travel: logins from places too far apart for the time between them — stolen credentials or tokens
topic::security::ioc::concurrent-sessions  # concurrent sessions: one account active from several devices or locations at once — a shared or stolen credential or session
topic::security::ioc::published            # published or documented compromise: stolen data or credentials posted on leak and paste sites, a ransom note, a researcher's report — often the first sign
```

---

## Architecture Models

```
topic::security::arch::cloud-deployment          # cloud deployment models: public, private, community, hybrid — trade-offs in control, cost, isolation, and compliance
topic::security::arch::cloud-service             # cloud service models: IaaS, PaaS, SaaS — what the customer still secures in each
topic::security::arch::shared-responsibility     # shared responsibility (responsibility matrix): the provider secures the cloud, the customer what it puts in it; the split shifts across IaaS, PaaS, SaaS; data and identities stay the customer's
topic::security::arch::multicloud                # multicloud: workloads across several providers — resilience and no lock-in vs inconsistent controls, more attack surface, harder IAM
topic::security::arch::serverless                # serverless (FaaS): no servers to patch; risk moves to function permissions, event injection, dependencies, and short-lived logs
topic::security::arch::microservices             # microservices: many small services behind APIs — a larger internal attack surface, service-to-service authentication (mTLS), API gateways, independent patching
topic::security::arch::iac                       # infrastructure as code: declarative, version-controlled infrastructure (Terraform, CloudFormation) — consistent baselines, review and scanning before deployment, drift detection; secrets in templates
topic::security::arch::virtualization-containers # virtualization vs containerization: VMs isolated by a hypervisor vs containers sharing the host kernel — escape risk, image provenance, patching base images
topic::security::arch::on-premises               # on-premises infrastructure: full control of and responsibility for physical security, patching, capacity, and staff
topic::security::arch::centralized-decentralized # centralized vs decentralized architecture: one point of control and failure vs distributed resilience that is harder to manage consistently
topic::security::arch::air-gap                   # air-gapped networks: no connection to other networks — for classified and OT systems; bridged by removable media and insiders
topic::security::arch::segmentation              # physical vs logical segmentation: separate hardware and cabling vs VLANs, subnets, ACLs, and SDN on shared hardware — isolation strength, cost, flexibility
topic::security::arch::sdn                       # software-defined networking: separated control and data planes with central, programmable policy — consistent segmentation, and a controller worth protecting
topic::security::arch::ot-ics                    # OT, ICS, and SCADA: safety and availability first, decades-long life cycles, PLCs that can't be patched, insecure industrial protocols; the Purdue model, IT/OT segmentation
topic::security::arch::iot-embedded              # IoT, embedded systems, and RTOS: constrained devices, fixed firmware, weak defaults, no patching path — isolate them on their own segments
topic::security::arch::technical-considerations  # technical considerations: availability, resilience, ease of recovery, compute and power requirements, patch availability and the inability to patch, usability, proprietary vs open source
topic::security::arch::business-considerations   # business considerations: cost, scalability, ease of deployment, ownership and responsibility, risk transference, environmental requirements
```

---

## Zero Trust Architecture

```
topic::security::zero-trust::control-plane      # control plane: decides on access — policy engine, policy administrator, adaptive identity, threat scope reduction, policy-driven access control
topic::security::zero-trust::data-plane         # data plane: carries the traffic — the subject or system asking for access, the policy enforcement point, the implicit trust zone behind it
topic::security::zero-trust::policy-engine      # policy engine (PE) and policy administrator (PA): the PE decides grant or deny from policy and signals (identity, device posture, threat intelligence, behavior); the PA sets up or tears down the session and tells the PEP
topic::security::zero-trust::pep                # policy enforcement point (PEP): the gateway or agent that enables, monitors, and ends a connection on the PA's command
topic::security::zero-trust::adaptive-identity  # adaptive identity: authentication strength and decisions change with context — location, device, time, behavior, risk score (conditional access)
topic::security::zero-trust::device-trust       # device management in Zero Trust: device inventory and health (patch level, EDR running, disk encryption) checked before and during access
topic::security::zero-trust::application-access # application access control: per-application, per-session access instead of network access — ZTNA replacing the flat VPN, microsegmentation, threat scope reduction
```

---

## Network Security

```
topic::security::netsec::zones             # security zones and trust levels: internet, screened subnet, internal, restricted, management; rules for traffic between zones
topic::security::netsec::screened-subnet   # screened subnet (DMZ): public-facing servers between two firewalls or on a third leg of one; no direct inbound path to the internal network
topic::security::netsec::device-placement  # device placement: firewalls at zone boundaries, IPS inline behind the firewall, sensors at chokepoints, load balancers before server pools, jump servers in the management zone
topic::security::netsec::device-attributes # device attributes: active vs passive; inline (can block, adds a point of failure) vs tap or monitor (SPAN or TAP copies, can't block)
topic::security::netsec::failure-modes     # failure modes: fail-open (traffic keeps flowing unprotected) vs fail-closed (protection holds, availability is lost) — chosen per device and risk
topic::security::netsec::firewall-types    # firewall types: packet filter, stateful (layer 4), next-generation (layer 7 application awareness, user identity, built-in IPS); network vs host-based
topic::security::netsec::firewall-rules    # rule-based firewall policy: ordered ACL rules by source, destination, port, and protocol; first match wins; implicit deny at the end; rule review and cleanup
topic::security::netsec::waf               # web application firewall: inspects HTTP for injection, XSS, and bots — OWASP Core Rule Set, virtual patching, rate-limiting rules against floods and credential stuffing
topic::security::netsec::utm               # unified threat management: one appliance combining firewall, IPS, antivirus, content filtering, and VPN — simple, but a single point of failure and a bottleneck
topic::security::netsec::ids-ips           # IDS vs IPS: detect and alert (passive) vs block inline (active); network-based (NIDS, NIPS) vs host-based (HIDS, HIPS); signature vs anomaly detection; false positives vs false negatives
topic::security::netsec::content-filter    # content filtering: URL categories and reputation, DNS filtering, file-type blocking; agent-based on the endpoint vs a centralized proxy; TLS inspection
topic::security::netsec::proxy             # proxies: forward proxy for outbound user traffic (filtering, caching, logging) vs reverse proxy in front of servers; transparent vs explicit
topic::security::netsec::jump-server       # jump server (bastion host): a hardened, monitored host for administrative access into a secure zone; privileged access workstations
topic::security::netsec::nac               # network access control: 802.1X port-based authentication (supplicant, authenticator, RADIUS server, EAP), endpoint posture and compliance checks, captive portals, quarantine VLANs; agent vs agentless
topic::security::netsec::port-security     # switch port security: MAC address limits and sticky MACs, BPDU guard, DHCP snooping, dynamic ARP inspection, disabled unused ports
topic::security::netsec::vlan              # VLANs for segmentation: ACLs between VLANs, VLAN hopping (double tagging, switch spoofing) and its prevention
topic::security::netsec::vpn               # VPNs: remote access vs site-to-site, full vs split tunnel, always-on VPN, TLS-based vs IPsec VPNs, VPN concentrators
topic::security::netsec::ipsec             # IPsec: AH (integrity, no encryption) vs ESP (encryption and integrity), transport vs tunnel mode, IKE negotiating keys and security associations
topic::security::netsec::tunneling         # tunneling: one protocol encapsulated in another — GRE, L2TP over IPsec, SSH and TLS tunnels; abused as covert channels (DNS, ICMP)
topic::security::netsec::remote-access     # secure remote access: VPN, ZTNA, RD Gateway, SSH with keys, VDI; MFA on every remote entry point; no RDP exposed to the internet
topic::security::netsec::out-of-band       # out-of-band management: a separate network or channel (console servers, iLO, iDRAC, IPMI on a management VLAN) to administer devices when the production network is down or untrusted
topic::security::netsec::secure-protocols  # secure protocol choices: SSH over Telnet, SFTP or FTPS over FTP, HTTPS, LDAPS, SNMPv3, SRTP, DNSSEC, DNS over HTTPS or TLS — and their ports
topic::security::netsec::file-transfer     # secure file transfer: SFTP (over SSH) vs FTPS (FTP over TLS) vs managed file transfer platforms; integrity checks and audit trails
topic::security::netsec::e2e-messaging     # end-to-end encrypted messaging: only the endpoints hold the keys (Signal protocol) vs encryption in transit to a provider; archiving and compliance trade-offs
topic::security::netsec::sd-wan            # SD-WAN: software-defined WAN over internet links — central policy, direct internet breakout from branches, security from the same platform or from SASE
topic::security::netsec::sase-sse          # Security Service Edge (SSE): SWG, CASB, ZTNA, and FWaaS delivered from the cloud near users; SASE = SSE plus SD-WAN networking
topic::security::netsec::load-balancer     # load balancers: active-active vs active-passive, TLS termination and offload, health checks, persistence, absorbing load spikes
topic::security::netsec::diversity         # diversity: different vendors, technologies, and controls across layers so one flaw or vendor failure doesn't defeat all of them
```

---

## Wireless Security

```
topic::security::wireless::wpa3            # WPA3: SAE (Dragonfly) replaces the pre-shared key handshake — resists offline dictionary attacks, forward secrecy; WPA3-Enterprise 192-bit mode; WPA2's crackable handshake, broken WEP and WPA
topic::security::wireless::enterprise-auth # WPA2/WPA3-Enterprise: 802.1X with RADIUS — EAP-TLS (certificates on both sides), PEAP and EAP-TTLS (server certificate, inner password), EAP-FAST
topic::security::wireless::site-survey     # site surveys and heat maps: access point placement, channel overlap, signal leaking outside the building, rogue AP discovery; Wi-Fi analyzers
topic::security::wireless::rogue-ap        # rogue access points and evil twins: unauthorized APs plugged into the network vs attacker APs copying a real SSID to capture credentials; deauthentication to force reconnects
topic::security::wireless::wips            # wireless intrusion prevention (WIPS, WIDS): detects rogue and evil-twin APs, deauthentication floods, and misassociations, and contains rogue APs
topic::security::wireless::rf              # radio frequency attacks: jamming and interference as denial of service, eavesdropping, replaying captured signals (key fobs, garage and gate openers); spectrum analysis to find the source
topic::security::wireless::bluetooth       # Bluetooth attacks: bluejacking (unsolicited messages), bluesnarfing (data theft), bluebugging (control), insecure pairing; non-discoverable mode
topic::security::wireless::nfc-rfid        # NFC and RFID: contactless cards and badges — skimming, relay attacks, badge cloning; shielding, mutual authentication
topic::security::wireless::low-power       # low-power wireless: Zigbee, Z-Wave, Bluetooth Low Energy, LoRaWAN — weak or default keys, sniffable pairing, no updates
```

---

## Mobile Device Security

```
topic::security::mobile::mdm                # mobile device management: enrollment, enforced passcodes and encryption, app policies, remote lock and wipe, geofencing, containers separating work data; UEM
topic::security::mobile::deployment-models  # deployment models: BYOD (user-owned), COPE (corporate-owned, personally enabled), CYOD (choose your own from an approved list), COBO — control vs privacy vs cost
topic::security::mobile::sideloading        # sideloading: installing apps from outside the official store — unvetted and malicious apps; blocked by MDM policy
topic::security::mobile::jailbreak-root     # jailbreaking (iOS) and rooting (Android): removing OS restrictions and the app sandbox — breaks the security model and updates; detected and blocked by MDM
topic::security::mobile::connection-methods # connection methods and their risks: cellular, Wi-Fi, Bluetooth, NFC, tethering and hotspots; public Wi-Fi without a VPN
```

---

## Physical Security

```
topic::security::physical::bollards         # bollards and barricades: stop vehicles from reaching buildings and entrances while letting people through
topic::security::physical::access-vestibule # access control vestibule (mantrap): two interlocking doors that let one person through at a time — stops tailgating
topic::security::physical::fencing          # fencing and the perimeter: deters and delays, marks the boundary; height, barbed wire, gates
topic::security::physical::surveillance     # video surveillance (CCTV): detects, deters, records; camera placement, motion and object detection; footage as evidence
topic::security::physical::guards           # security guards and reception: human judgment, two-person integrity, visitor logs and escorts
topic::security::physical::badges           # access badges: proximity and smart cards (RFID, NFC), photo ID, badge readers that log each entry; badge cloning
topic::security::physical::locks            # locks: key locks (picking, bumping), electronic and keypad locks, biometric locks; key control
topic::security::physical::lighting         # lighting: deters intruders and lets cameras see; dark areas as weak points
topic::security::physical::sensors          # sensors: infrared (body heat and motion), pressure (weight on a floor or object), microwave (motion, through walls), ultrasonic (reflected sound) — chosen for the space
topic::security::physical::tailgating       # tailgating (following without consent) vs piggybacking (with consent); stopped by vestibules, turnstiles, guards, training
topic::security::physical::shoulder-surfing # shoulder surfing: watching screens and keypads; privacy screens, screen placement, awareness
topic::security::physical::skimming         # skimming: card readers or overlays copying card data on ATMs, payment terminals, and badge readers
topic::security::physical::forced-entry     # forced entry and other physical attacks: breaking doors, windows, and locks; attacks on power, HVAC, and fire systems
topic::security::physical::dumpster-diving  # dumpster diving: recovering documents and media from trash; shredding, locked disposal bins
```

---

## Deception Technology

```
topic::security::deception::honeypot       # honeypot: a decoy system that draws attackers in to detect them and study their methods; low vs high interaction; any traffic to it is suspicious
topic::security::deception::honeynet       # honeynet: a network of honeypots that imitates a realistic environment
topic::security::deception::honeyfile      # honeyfile: a decoy file (passwords.xlsx) that raises an alert when it is opened
topic::security::deception::honeytoken     # honeytoken: fake data or credentials (cloud access keys, database records, API tokens) whose use signals a breach (Canarytokens)
topic::security::deception::canary-account # canary account: a privileged-looking fake account that is never used legitimately — any logon or query against it is an alert
topic::security::deception::dns-sinkhole   # DNS sinkhole: answering queries for malicious domains with a controlled address — blocks C2 and identifies infected hosts
```

---

## Data Protection

```
topic::security::data::types                # data types: regulated, trade secret, intellectual property, legal, financial; structured (databases) vs unstructured (documents, email); human- vs machine-readable
topic::security::data::classification       # classification levels: public, sensitive, private, confidential, restricted, critical; government levels top secret, secret, confidential — the label drives handling
topic::security::data::states               # data states: at rest (disks, databases, backups), in transit (networks), in use (memory, CPU) — the protection for each; confidential computing for data in use
topic::security::data::sovereignty          # data sovereignty and location: data is subject to the laws of the country where it is stored; residency requirements, data placement, cross-border transfers
topic::security::data::geofencing           # geographic restrictions and geofencing: allow access or storage only in permitted regions — location-based policy, geo-IP blocking
topic::security::data::masking              # data masking: hiding part of a value (****-1234) for display or test data — static vs dynamic masking; not reversible by the viewer
topic::security::data::tokenization         # tokenization: replacing sensitive data (card numbers) with random tokens mapped in a secure vault — shrinks PCI DSS scope; no mathematical link, unlike encryption
topic::security::data::deidentification     # de-identification: anonymization (irreversible) vs pseudonymization (reversible, still personal data); re-identification risk from combined attributes
topic::security::data::transpose-filtering  # data transposition and filtering: shuffling or rearranging values, filtering sensitive fields out before data is shared, exported, or logged
topic::security::data::roles                # data roles: owner (accountable, sets the classification), custodian (applies the controls, backups), steward (quality and metadata), operator (handles it day to day)
topic::security::data::controller-processor # data controller (decides the purposes and means of processing) vs processor and subprocessor (process on the controller's behalf under contract) — who carries which duties
topic::security::data::marking-labeling     # marking and labeling: classification labels on documents, email, and media (headers, footers, sensitivity labels in metadata) so people and DLP handle them correctly
topic::security::data::lifecycle            # data management life cycle: creation, storage and management, use, distribution, retention, archival, disposal — controls at each stage
topic::security::data::retention            # data retention: keep data only as long as law or business requires, then dispose; retention schedules, minimum vs maximum periods
topic::security::data::regulated-categories # regulated data categories: health data (PHI), personal information (PII), financial and payment data, children's data, intellectual property, legal data — the rules each one triggers
topic::security::data::dlp                  # data loss prevention: finding and stopping sensitive data on endpoints, the network, email, and cloud apps (CASB) — content inspection by patterns, fingerprints, and labels; block, alert, or encrypt
topic::security::data::endpoints            # data on endpoints: local copies, removable media, sync clients, screenshots — endpoint DLP, disk encryption, device control
```

---

## Resilience and Recovery

```
topic::security::resilience::sites                     # recovery sites: hot (fully equipped, current data, fastest, costliest), warm (hardware ready, data restored), cold (space and power only); mobile and cloud sites — matched to RTO and budget
topic::security::resilience::geographic-dispersion     # geographic dispersion: sites far enough apart that one disaster can't hit both; cloud regions vs availability zones
topic::security::resilience::environmental             # environmental considerations: power, HVAC, fire suppression (clean agents vs sprinklers), flood and earthquake risk, site location
topic::security::resilience::platform-diversity        # platform diversity: different vendors, hardware, operating systems, and virtualization platforms so one flaw or outage doesn't hit everything — against added complexity
topic::security::resilience::high-availability         # high availability: redundant components with no single point of failure, measured in nines (99.999%); active-active vs active-passive
topic::security::resilience::load-balancing-clustering # load balancing (spreading requests across servers) vs clustering (servers sharing state so one takes over on failure); autoscaling with demand
topic::security::resilience::power                     # power resilience: UPS (bridges short outages, conditions power), generators (long outages), redundant power supplies, surge protectors, PDUs, dual utility feeds
topic::security::resilience::storage                   # storage redundancy: RAID 1, 5, 6, and 10 (redundancy, not backup), replication, storage snapshots
topic::security::resilience::backup-types              # backup types: full, incremental, differential, snapshots, replication, journaling — restore time vs storage; on-site vs off-site
topic::security::resilience::backup-practices          # backup practices: frequency, retention, scope, encryption, the 3-2-1 rule, immutable and offline copies against ransomware, restoration testing
topic::security::resilience::testing                   # resilience testing: tabletop exercises, failover tests, simulations, parallel processing (run both sites and compare results); lessons fed back into the plans
topic::security::resilience::bcp                       # business continuity planning: keep critical business functions running during a disruption — continuity of operations (COOP), manual workarounds, people and suppliers, not only IT
topic::security::resilience::drp                       # disaster recovery planning: restore IT systems and data after a disaster — recovery order, roles, runbooks, activating the recovery site
topic::security::resilience::capacity-planning         # capacity planning: people (cross-training, succession), technology, and infrastructure to absorb growth and disruption
topic::security::resilience::rto-rpo                   # recovery objectives: RTO (the longest acceptable time to restore a service) vs RPO (the most data loss acceptable, measured in time) — they drive site and backup choices
topic::security::resilience::mttr-mtbf                 # reliability metrics: MTBF (average time between failures) vs MTTR (average time to repair); availability computed from them
```

---

## Endpoint Security

```
topic::security::endpoint::hardening        # hardening: remove unneeded software and services, close ports, change default passwords, disable unused accounts, update; targets: workstations, servers, switches, routers, cloud, ICS, embedded, IoT
topic::security::endpoint::secure-baseline  # secure baselines: establish (CIS Benchmarks, DISA STIGs, vendor guides), deploy (Group Policy, configuration management), maintain and detect drift
topic::security::endpoint::patch-management # patch management: inventory, test, prioritize by risk, deploy, verify; OS, application, and firmware patches; out-of-band emergency patches
topic::security::endpoint::edr-xdr          # EDR vs XDR: endpoint telemetry, behavior detection, isolation, and rollback on each host vs correlation across endpoints, network, email, identity, and cloud; MDR as a managed service
topic::security::endpoint::antivirus        # antivirus: signature, heuristic, and behavior-based detection; next-generation antivirus; its limits against fileless and new malware
topic::security::endpoint::host-protection  # host-based protection: HIDS and HIPS, host firewalls, file integrity monitoring (FIM) of system files and configuration
topic::security::endpoint::app-control      # application control: allow lists (only approved executables run — AppLocker, WDAC) vs block lists; hash, path, and publisher rules
topic::security::endpoint::sandboxing       # sandboxing: running untrusted code or files in isolation — browser sandboxes, detonation sandboxes for attachments, application containers
topic::security::endpoint::group-policy     # Group Policy: Active Directory GPOs push security settings to Windows hosts — password and lockout policy, software restrictions, firewall, audit policy; OU scope and precedence
topic::security::endpoint::secure-boot      # secure boot and measured boot: UEFI verifies bootloader signatures, the TPM records measurements for attestation — protection against bootkits and rootkits
```

---

## Application Security

```
topic::security::appsec::input-validation # input validation: server-side, allow list (expected type, length, format) over deny list, canonicalize first; client-side checks only help usability
topic::security::appsec::output-encoding  # output encoding and escaping for each context (HTML, JavaScript, URL, SQL) to neutralize injected content
topic::security::appsec::sast             # static code analysis (SAST): scanning source without running it — injection, hardcoded secrets, unsafe functions; false positives; in the IDE and the CI pipeline
topic::security::appsec::dast             # dynamic analysis (DAST) and fuzzing: testing the running application with crafted and random input (OWASP ZAP, Burp Suite); finds runtime and configuration flaws
topic::security::appsec::code-review      # source code review: manual secure code review, checklists, peer review before merge
topic::security::appsec::code-signing     # code signing: executables, scripts, and packages signed with a code-signing certificate so users and the OS can verify publisher and integrity; signing keys in HSMs; Sigstore
topic::security::appsec::secrets-scanning # secrets scanning: detecting keys and passwords in commits and history (gitleaks, TruffleHog, push protection), then rotating every exposed secret
topic::security::appsec::sca-sbom         # software composition analysis and SBOMs: inventory of third-party dependencies (SPDX, CycloneDX) matched to CVEs, package monitoring, license risk
topic::security::appsec::sdlc             # secure SDLC: security requirements, threat modeling, secure coding standards, security testing gates in CI/CD, shift left
topic::security::appsec::owasp-top10      # OWASP Top 10:2025: broken access control (now with SSRF), security misconfiguration, software supply chain failures, cryptographic failures, injection, insecure design, authentication failures, integrity failures, logging and alerting failures, mishandling of exceptional conditions
topic::security::appsec::error-handling   # secure error handling and logging: generic messages to users, details to logs, failing closed; no secrets or personal data in logs
topic::security::appsec::environments     # environment separation: development, test, staging, production — no production data in test, separate credentials, promotion through stages
```

---

## Email Security

```
topic::security::email::spf        # SPF: a DNS TXT record listing the servers allowed to send for a domain (v=spf1 ... -all); checks the envelope sender; 10-DNS-lookup limit; breaks on forwarding
topic::security::email::dkim       # DKIM: the sending server signs headers and body, receivers verify with the public key in DNS (selector._domainkey); proves domain and integrity, survives forwarding
topic::security::email::dmarc      # DMARC: a policy (p=none, quarantine, reject) for mail failing SPF and DKIM alignment with the From domain, published at _dmarc.<domain>; aggregate (rua) and failure (ruf) reports; RFC 9989 replaced RFC 7489 in 2026
topic::security::email::bimi       # BIMI: shows the brand's logo in supporting inboxes for mail that passes DMARC at an enforcing policy (quarantine or reject); verified mark certificates (VMC)
topic::security::email::gateway    # secure email gateway: spam and malware filtering, attachment sandboxing, URL rewriting, impersonation and look-alike detection, external-sender banners
topic::security::email::encryption # email encryption: S/MIME (certificates) and PGP end to end; STARTTLS and MTA-STS for transport between mail servers
```

---

## Asset Management

```
topic::security::asset::lifecycle       # asset management life cycle: planning and scoping, acquisition, assignment, monitoring, disposal — the security duties at each stage
topic::security::asset::procurement     # acquisition and procurement: security requirements in purchasing, approved vendors and products, hardware provenance and supply chain checks
topic::security::asset::assignment      # assignment and accounting: an owner and a classification for every asset, the person responsible, CMDB records
topic::security::asset::inventory       # monitoring and asset tracking: inventory and enumeration (agents, network discovery, CMDB), asset tags, finding unmanaged and rogue assets
topic::security::asset::sanitization    # media sanitization: clear (overwrite), purge (degauss, cryptographic erase, secure erase commands), destroy (shred, pulverize, incinerate) — NIST SP 800-88r2; certificates of destruction
topic::security::asset::decommissioning # disposal and decommissioning: sanitize or destroy media, keep data the retention rules require, remove the asset from inventory, DNS, monitoring, and accounts
```

---

## Vulnerability Management

```
topic::security::vulnmgmt::lifecycle       # vulnerability management life cycle: identify, analyze and prioritize, remediate, verify, report — continuous, not a one-off
topic::security::vulnmgmt::scanning        # vulnerability scanning: network, host, application, container, and cloud scans; credentialed vs non-credentialed, agent vs agentless, intrusive vs non-intrusive
topic::security::vulnmgmt::false-positives # confirming findings: false positives vs false negatives (and true results), validating before acting, tuning the scanner
topic::security::vulnmgmt::cve             # CVE: unique IDs for publicly known vulnerabilities (CVE-2021-44228) assigned by CNAs, enriched in the NVD; CWE names the weakness type behind a CVE
topic::security::vulnmgmt::cvss            # CVSS v4.0: base (exploitability, impact), threat, environmental, and supplemental metric groups; scores 0–10 in low, medium, high, critical bands; a base score is severity, not risk
topic::security::vulnmgmt::prioritization  # prioritization: severity plus exploitation (CISA KEV, EPSS), asset criticality, exposure factor, environmental variables, organizational impact, risk tolerance — not CVSS alone
topic::security::vulnmgmt::remediation     # remediation options: patching, configuration changes, compensating controls, segmentation, insurance, exceptions and exemptions with an owner and an expiry date
topic::security::vulnmgmt::verification    # verification: rescanning, audits, and evidence that a fix works; remediation SLAs tracked
topic::security::vulnmgmt::reporting       # vulnerability reporting: internal (dashboards, trends, SLA compliance for management) vs external (customers, regulators, coordinated advisories)
topic::security::vulnmgmt::disclosure      # external disclosure programs: bug bounties, vulnerability disclosure policies (scope, safe harbor, security.txt), coordinated disclosure timelines
topic::security::vulnmgmt::ipam            # IP address management in identification: authoritative records of addresses and their owners — finding unknown hosts, scoping scans
topic::security::vulnmgmt::cspm            # cloud security posture management: continuous checks of cloud accounts against benchmarks — public buckets, open security groups, missing encryption, unused keys
topic::security::vulnmgmt::pentest-report  # penetration test report review: findings with severity, evidence, and remediation, folded into the vulnerability backlog
```

---

## Security Monitoring

```
topic::security::monitor::scope               # what to monitor: systems, applications, and infrastructure against a baseline of normal activity
topic::security::monitor::log-aggregation     # log aggregation: collecting and normalizing logs from many sources centrally (syslog forwarding, agents), with synchronized time (NTP)
topic::security::monitor::siem                # SIEM: aggregates and correlates events — correlation rules, alerts, dashboards, retention, compliance reports; SIEM vs SOAR
topic::security::monitor::alerting            # alerting and alert response: automated alerts, triage, escalation, quarantine, remediation, validation; alert fatigue
topic::security::monitor::alert-tuning        # alert tuning: fewer false positives through thresholds, exclusions, and context — without creating false negatives
topic::security::monitor::archiving-reporting # archiving and reporting: log retention for investigations and compliance, cold storage, reports to management
topic::security::monitor::agents              # agent-based vs agentless monitoring: depth and real-time data vs nothing to install and maintain on the host
topic::security::monitor::scap                # SCAP: automated configuration and vulnerability checking in standard formats — XCCDF checklists, OVAL tests, CVE, CPE, CCE, CVSS
topic::security::monitor::snmp                # SNMP: managers poll agents (UDP 161) and receive traps (UDP 162), data described by MIBs; v1/v2c community strings in cleartext vs SNMPv3 authentication and encryption
topic::security::monitor::netflow             # NetFlow and IPFIX: flow records (who talked to whom, ports, bytes, time) without payloads — exfiltration, beaconing, and scanning detection
topic::security::monitor::packet-capture      # packet analyzers and full packet capture (Wireshark, tcpdump), fed by port mirroring (SPAN) or network TAPs
topic::security::monitor::dashboards-nms      # dashboards and network management systems: real-time views of security status, device availability, and performance
```

---

## Identity and Accounts

```
topic::security::iam::provisioning      # provisioning and deprovisioning: accounts created with role-based access at onboarding, changed on a move, disabled promptly at offboarding (joiner-mover-leaver); SCIM automation
topic::security::iam::identity-proofing # identity proofing: verifying that a person is who they claim before issuing credentials — documents, in-person or remote checks; identity assurance levels (NIST SP 800-63A)
topic::security::iam::permissions       # permission assignments: group-based vs direct, inheritance, effective permissions; the implications of over-provisioning
topic::security::iam::privilege-creep   # privilege creep: rights that pile up as people change roles; found by access reviews, prevented by role-based provisioning
topic::security::iam::account-types     # account types: user, privileged (global vs local admin), service, shared or generic, guest, third-party, emergency access — the controls for each
topic::security::iam::service-accounts  # service accounts: non-interactive identities for services — least privilege, no interactive logon, rotated credentials; group Managed Service Accounts (gMSAs) rotate their passwords automatically in Active Directory
topic::security::iam::break-glass       # emergency access (break-glass) accounts: for outages of the IdP or MFA — long random credentials stored securely, excluded from conditional access, every use monitored
topic::security::iam::access-review     # access reviews and attestation: owners periodically recertify who has what access; stale rights removed; account auditing and usage reports
topic::security::iam::federation        # federation: trust between an identity provider (IdP) and service providers or relying parties in other domains so one identity works across them; interoperability between protocols
topic::security::iam::sso               # single sign-on: authenticate once to the IdP for many applications — convenience and central control vs a single point of compromise
topic::security::iam::saml              # SAML 2.0: XML assertions signed by the IdP; SP-initiated vs IdP-initiated SSO; redirect and POST bindings; enterprise web SSO
topic::security::iam::ldap              # LDAP: directory access protocol (TCP 389, LDAPS 636) — distinguished names, entries, binds; Active Directory; anonymous binds and LDAP injection as risks
topic::security::iam::kerberos          # Kerberos: ticket-based authentication — KDC, ticket-granting ticket, service tickets, mutual authentication, clock sync; Active Directory's default, NTLM as the legacy fallback
topic::security::iam::radius-tacacs     # AAA protocols: RADIUS (UDP, encrypts only the password, network access and 802.1X) vs TACACS+ (TCP 49, encrypts the whole payload, separates the three A's, device administration); Diameter
```

---

## Authentication

```
topic::security::authn::factors                 # authentication factors: something you know, have, are, and somewhere you are; MFA needs two different factor types, not two passwords
topic::security::authn::hard-token              # hard tokens and security keys: hardware OTP fobs, smart cards (PIV, CAC), FIDO2 security keys — phishing-resistant when bound to the site's origin
topic::security::authn::soft-token              # soft tokens: authenticator apps with TOTP codes, push approvals with number matching; SMS codes as the weakest option
topic::security::authn::otp                     # one-time passwords: HOTP (counter-based) vs TOTP (time-based, 30-second window, shared seed); backup codes for recovery, stored like passwords
topic::security::authn::biometrics              # biometrics: fingerprint, face, iris, retina, voice, vein; false acceptance rate (FAR), false rejection rate (FRR), crossover error rate (CER); spoofing and liveness detection
topic::security::authn::passkeys                # passkeys (FIDO2/WebAuthn): a key pair per site, the private key on the device (device-bound) or synced between devices; bound to the origin, so phishing-resistant; unlocked by biometric or PIN
topic::security::authn::passwordless            # passwordless authentication: passkeys, Windows Hello for Business, smart cards, magic links — no shared secret to phish or reuse
topic::security::authn::password-policy         # password best practices: length over complexity, no reuse, no scheduled expiration without evidence of compromise, minimum age against cycling; NIST SP 800-63B-4: at least 15 characters for single-factor use, breached passwords blocked
topic::security::authn::password-managers       # password managers: unique random passwords per site, autofill only on the matching origin, enterprise vaults; the master password and vault breaches as risks
topic::security::authn::compromised-credentials # compromised credential monitoring: checking passwords against breach corpora (Have I Been Pwned), dark web monitoring, forced resets; password policy reports
topic::security::authn::lockout                 # account lockout and throttling: lock after a number of failures, progressive delays, CAPTCHA — balanced against lockout used as denial of service
```

---

## Access Control

```
topic::security::access::dac          # discretionary access control: the owner sets the permissions (NTFS ACLs, Unix rwx) — flexible, prone to over-sharing
topic::security::access::mac          # mandatory access control: the system enforces labels and clearances (top secret, secret) that users can't change — SELinux, military systems
topic::security::access::rbac         # role-based access control: permissions to roles, users to roles — follows job functions, scales, eases reviews; role explosion
topic::security::access::rule-based   # rule-based access control: system-wide rules apply to everyone regardless of identity (firewall ACLs, IP ranges, time windows)
topic::security::access::abac         # attribute-based access control: decisions from attributes of the user, resource, action, and environment (department, classification, location, time) — fine-grained policy
topic::security::access::time-based   # time-based access: access only in working hours (time-of-day restrictions) or for a fixed period
topic::security::access::jit          # just-in-time access: privileges granted on request for a limited time, then removed automatically — no standing admin rights
topic::security::access::pam          # privileged access management: password vaulting with checkout, session recording, ephemeral credentials, JIT elevation, privileged access workstations
topic::security::access::policies     # access management policies: logical or technical (enforced by systems: conditional access, ACLs) vs administrative or business (rules people follow: approvals, need to know)
topic::security::access::need-to-know # need to know: access to specific information only when the job requires it, even within the user's clearance level
```

---

## Security Automation

AI capabilities in security operations (agents, chatbots, predictive analysis, AI baselines) are tagged in `ai-security.md`.

```
topic::security::automation::use-cases      # automation use cases: user and resource provisioning, guardrails, security group changes, anomaly detection, ticket creation and escalation, enabling and disabling services and access, CI testing, integrations through APIs
topic::security::automation::desired-state  # desired state management: declaring the target configuration and letting tools enforce it and correct drift (Ansible, Puppet, PowerShell DSC, IaC)
topic::security::automation::soar           # SOAR: security orchestration, automation, and response — playbooks that enrich, triage, and contain alerts across tools; orchestration vs automation
topic::security::automation::playbooks      # playbooks vs runbooks: a playbook guides the response to a kind of incident with decision points, a runbook lists the steps of one procedure, often automated
topic::security::automation::benefits       # intended outcomes: efficiency and time saving, enforced baselines, standard configurations, scaling securely, faster reaction and more proactivity, fewer outages, productivity, continuous improvement, a workforce multiplier, staff retention
topic::security::automation::considerations # considerations: complexity, cost, single points of failure, technical debt, ongoing supportability, process risks, process engineering before automating, guardrails and automation logic (errors repeat at scale), controlled deployment
topic::security::automation::devsecops      # security in CI/CD: pipeline gates (SAST, dependency and secret scanning, image signing), automated deployment with approvals, policy as code
topic::security::automation::ticketing      # ticket management automation: tickets created, enriched, assigned, and escalated from alerts; ITSM integration
```

---

## Incident Response

```
topic::security::ir::process              # incident response process: preparation, detection, analysis, containment, eradication, recovery, post-incident activity; NIST SP 800-61r3 maps it to the CSF 2.0 functions
topic::security::ir::preparation          # preparation: IR plan and policy, team roles (CSIRT, incident commander, communications, legal), contact lists, tools and jump kits, training
topic::security::ir::exercises            # IR testing: tabletop exercises (discussion), walkthroughs, simulations (live drills), full-scale tests
topic::security::ir::playbooks            # IR playbooks: steps for each incident type (ransomware, BEC, data breach) with decision points and owners
topic::security::ir::detection            # detection and identification: alerts, user reports, internal and external advisories (CISA, vendors, law enforcement), triage and severity; event vs incident vs breach
topic::security::ir::threat-hunting       # threat hunting: hypothesis-driven searches for threats that evaded detection, guided by threat intelligence and ATT&CK techniques; findings become new detections
topic::security::ir::analysis             # analysis and investigation: scope, timeline, affected assets, entry point, attacker TTPs
topic::security::ir::containment          # containment: quarantine and isolate hosts, disable accounts, block indicators, segment — short-term vs long-term; preserving evidence while containing
topic::security::ir::eradication-recovery # eradication and recovery: remove malware and persistence, close the entry point, rebuild from known-good images, restore data, monitor for reinfection
topic::security::ir::negotiation          # ransomware negotiation: specialist negotiators, sanctions screening (OFAC), law enforcement involvement, no guarantee of decryption or deletion; paying as a business decision
topic::security::ir::notification         # notification and external reporting: stakeholders, customers, regulators, law enforcement; mandatory deadlines (GDPR 72 hours, SEC Form 8-K four business days, state breach laws)
topic::security::ir::post-incident        # post-incident activity: lessons learned, root cause analysis (5 whys, fishbone), the post-incident report (PIR), updated controls and playbooks
```

---

## Digital Forensics

```
topic::security::forensics::process             # digital forensics process: identification, preservation, collection, analysis, reporting — forensically sound, repeatable methods
topic::security::forensics::chain-of-custody    # chain of custody: the documented record of who handled the evidence, when, and why, with seals and hashes — keeps it admissible
topic::security::forensics::order-of-volatility # order of volatility: collect the most volatile first — CPU registers and cache, RAM, network state and running processes, disk, logs, backups and archives
topic::security::forensics::acquisition         # acquisition: memory dumps, bit-level disk images through a write blocker, VM and cloud snapshots; hashes before and after to prove integrity
topic::security::forensics::preservation        # preservation: keeping evidence unchanged — write blockers, working copies, hashing, secure storage, access logs
topic::security::forensics::e-discovery         # e-discovery: identifying, preserving, and producing electronically stored information (ESI) for legal proceedings
topic::security::forensics::integrity           # file and log integrity: hashes, signed or WORM log storage, synchronized time — so the evidence can be trusted
topic::security::forensics::reporting           # forensic reporting: findings, timeline, methods, and evidence references written for technical, management, and legal readers
topic::security::forensics::stakeholders        # investigation stakeholders: HR (insider cases), legal (privilege, holds), accounts and finance, management, law enforcement — when to involve each
```

---

## Logs and Data Sources

```
topic::security::logs::firewall      # firewall logs: allowed and denied connections, rule hits, source, destination, port — scanning, blocked exfiltration, policy gaps
topic::security::logs::application   # application logs: errors, authentication events, transactions; web server access logs (status codes, user agents, URLs) showing injection attempts and abuse
topic::security::logs::endpoint      # endpoint and OS security logs: Windows Security log (4624 logon, 4625 failed logon, 4688 process creation, 1102 log cleared), Linux auth logs, EDR telemetry
topic::security::logs::network       # network and device logs: switches, routers, VPN concentrators, wireless controllers, DNS, DHCP, and proxy logs
topic::security::logs::ids-ips       # IDS and IPS logs: signature matches, severity, source and target — correlated with firewall and endpoint data
topic::security::logs::access        # access and accounting logs: logical access (logons, MFA events, privilege use) and physical access (badge readers, visitor logs)
topic::security::logs::audit         # audit logs: who changed what — administrative actions, configuration changes, cloud control plane logs (CloudTrail, Azure Activity Log)
topic::security::logs::communication # communication logs: email gateway, chat, VoIP, and call records — phishing delivery, exfiltration by message
topic::security::logs::metadata      # metadata: email headers, file properties, image EXIF, call and location records — context without the content
topic::security::logs::data-sources  # investigation data sources: vulnerability scans, automated reports, dashboards, NetFlow and IPFIX, packet captures, surveillance footage, security tool consoles — what each can and can't show
topic::security::logs::parsing       # log-parsing techniques: filtering by field, regex and grep, normalizing time zones, building a timeline, correlating by user, IP address, or session ID across sources
```

---

## Security Governance

```
topic::security::gov::document-hierarchy      # policies (mandatory, high-level intent) vs standards (mandatory, specific requirements) vs procedures (step-by-step how) vs guidelines (recommended, optional)
topic::security::gov::infosec-policy          # information security policy: management's top-level statement of security goals, scope, roles, and authority, with subordinate policies (access control, incident response, change management, SDLC)
topic::security::gov::aup                     # acceptable use policy: what users may do with company systems, internet access, and email; a signed acknowledgment; notice of monitoring
topic::security::gov::byod-policy             # BYOD policy: which personal devices may connect, the required controls (MDM enrollment, encryption, passcode), the company's rights to wipe or inspect
topic::security::gov::clean-desk              # clean desk policy: no sensitive papers, media, or unlocked screens left unattended; locked drawers and shredding
topic::security::gov::data-policies           # data policies: data classification and retention, data disposal, privacy — what each requires and who enforces it
topic::security::gov::standards               # standards: password, access control, physical security, and encryption standards; configuration baselines; RFCs as technical standards
topic::security::gov::procedures              # procedures: standard operating procedures, onboarding and offboarding, change management procedures
topic::security::gov::guidelines              # guidelines: benchmarks, security advisories, implementation guides, reference architectures — recommended practice
topic::security::gov::external-considerations # external considerations: regulatory, legal, industry, local or regional, national, and global requirements that shape the program
topic::security::gov::structures              # governance structures: boards, committees, government entities; centralized vs decentralized governance
topic::security::gov::roles                   # security roles: board and executive oversight, CISO, security steering committee, system owners and administrators — who decides and who answers
topic::security::gov::monitoring-revision     # monitoring and revision: scheduled policy reviews, updates after incidents and law changes, exception process, version control of documents
```

---

## Risk Management

```
topic::security::risk::concepts           # risk concepts: asset, threat, vulnerability, likelihood, impact; risk as likelihood × impact
topic::security::risk::identification     # risk identification: assets identified and valued, threats and vulnerabilities per asset, a stakeholder owner for each risk
topic::security::risk::assessment-types   # assessment types by cadence: ad hoc, one-time, recurring, continuous
topic::security::risk::scoring            # risk scoring and categorization: likelihood × impact matrices (heat maps); categories such as operational, financial, compliance, strategic, reputational
topic::security::risk::qualitative        # qualitative analysis: likelihood and impact rated low, medium, high by expert judgment — fast, subjective
topic::security::risk::quantitative       # quantitative analysis: SLE = asset value × exposure factor, ALE = SLE × ARO, ARO as expected occurrences per year; a control is worth it when it costs less per year than the ALE it removes
topic::security::risk::register           # risk register: each risk with owner, likelihood, impact, current mitigations, treatment, status, and key risk indicators; communicated and reviewed regularly
topic::security::risk::appetite-tolerance # risk appetite (how much risk the organization will pursue: expansionary, conservative, neutral) vs risk tolerance (acceptable deviation) vs risk threshold
topic::security::risk::treatment          # risk treatment: transfer (insurance, outsourcing), accept (by exception or exemption, signed by the owner), avoid (stop the activity), mitigate (add controls)
topic::security::risk::residual           # inherent vs residual risk: risk before vs after controls; residual risk must sit within appetite or be accepted by management
topic::security::risk::bia                # business impact analysis: critical functions, impact of downtime over time, dependencies, maximum tolerable downtime — sets RTO and RPO
topic::security::risk::oversight          # business-level considerations: management oversight, stakeholder involvement, regulatory and legal drivers, risk reporting to the board
topic::security::risk::kri                # key risk indicators: metrics that warn a risk is rising (patch latency, phishing click rate) vs key performance indicators
```

---

## Third-Party Risk

```
topic::security::vendor::selection     # vendor selection: RFI (gather information), RFP (request proposals), RFQ (request prices), EOI (expressions of interest); conflict of interest checks
topic::security::vendor::due-diligence # due diligence: security questionnaires, financial stability, certifications and reports (SOC 2, ISO 27001), breach history, subcontractors, supply chain analysis
topic::security::vendor::sla-slo       # SLA (contracted service level with penalties) vs SLO (the target metric behind it); uptime, response, and resolution times
topic::security::vendor::agreements    # agreement types: MOU (intent, usually non-binding), MOA (binding terms of cooperation), MSA (master terms for future work), SOW or work order (specific deliverables), NDA (confidentiality), BPA (partnership)
topic::security::vendor::monitoring    # vendor monitoring: right-to-audit clauses, service-level monitoring, periodic assessments and questionnaires, compliance attestation, penetration tests, a vendor registry
topic::security::vendor::constraints   # limitations and constraints: staffing and resources, environment, legal and regulatory factors, geography and jurisdiction, ROI, vendor lock-in, assurance mechanisms
topic::security::vendor::supply-chain  # supply chain risk management: the providers' own suppliers (fourth parties), hardware and software provenance, SBOMs from vendors
```

---

## Compliance

```
topic::security::compliance::reporting    # compliance reporting: internal (to management and the audit committee) vs external (regulators, customers, certifying bodies)
topic::security::compliance::monitoring   # compliance monitoring: due diligence vs due care, attestations and acknowledgments, internal and external checks, automated compliance tools
topic::security::compliance::consequences # consequences of non-compliance: fines, sanctions, reputational damage, loss of license, contractual impacts, legal liability
topic::security::compliance::training     # compliance training: data handling, anti-money laundering and counter-terrorism financing (AML/CTF), anti-bribery and corruption — with tracked acknowledgments
topic::security::compliance::legal-hold   # legal hold: suspending deletion and preserving relevant data once litigation is reasonably expected; it overrides retention schedules
topic::security::compliance::legal-orders # legal orders: subpoenas, search warrants, court orders, and government data requests — verifying them, their scope, and who responds
```

---

## Privacy

```
topic::security::privacy::principles     # privacy principles: purpose limitation, data minimization, lawful basis and consent, transparency, accuracy, storage limitation, accountability; privacy by design and by default
topic::security::privacy::subject-rights # data subject rights: access, rectification (data correction), erasure (right to be forgotten), restriction of processing, objection (processing prevention), portability
topic::security::privacy::consent        # opt-in vs opt-out: explicit consent before processing vs processing until the person objects (opt-out of sale or sharing); withdrawing consent
topic::security::privacy::data-inventory # data inventory and records of processing: what personal data is held, where, why, and for how long; privacy impact assessments (DPIA)
topic::security::privacy::ownership      # data ownership in privacy: the individual's rights over their data vs the organization's accountability for it
topic::security::privacy::jurisdiction   # legal implications by jurisdiction: local, regional, national, and global laws that apply by where the data subject lives, not only where the data is stored
```

---

## Laws and Regulations

```
topic::security::law::gdpr              # GDPR (EU): lawful bases, data subject rights, DPO, DPIA, breach notification to the authority within 72 hours, fines up to 4% of global turnover or EUR 20M, transfers outside the EU
topic::security::law::ccpa              # CCPA as amended by CPRA (California): rights to know, delete, correct, and opt out of sale or sharing; sensitive personal information; the California Privacy Protection Agency
topic::security::law::hipaa             # HIPAA (US healthcare): Privacy, Security, and Breach Notification Rules for PHI; covered entities and business associate agreements (BAAs)
topic::security::law::sox               # Sarbanes-Oxley (SOX): integrity of public companies' financial reporting — internal controls, IT general controls, audit trails
topic::security::law::glba              # Gramm-Leach-Bliley Act (GLBA): the Safeguards Rule and privacy notices for financial institutions' customer data
topic::security::law::children-students # children's and students' data: COPPA (parental consent online for children under 13), FERPA (student education records)
topic::security::law::fisma-fedramp     # FISMA and FedRAMP: security programs of US federal agencies built on NIST standards; FedRAMP authorization for cloud services agencies use
topic::security::law::sec-disclosure    # SEC cybersecurity disclosure rules: Form 8-K Item 1.05 within four business days of deciding an incident is material; annual disclosure of risk management and governance
topic::security::law::nis2              # NIS2 Directive (EU): essential and important entities, risk management measures, management liability, incident reporting (24-hour early warning, 72-hour notification, one-month final report)
topic::security::law::dora              # DORA (EU, applies since January 2025): digital operational resilience of financial entities — ICT risk management, incident reporting, resilience testing (TLPT), ICT third-party risk
```

---

## Frameworks and Standards

```
topic::security::framework::types           # framework types: industry-based (PCI DSS, HITRUST), international (ISO/IEC), region-specific (NIST, EU and national rules); regulatory vs voluntary; frameworks vs benchmarks vs standards
topic::security::framework::nist-csf        # NIST Cybersecurity Framework 2.0 (2024): functions Govern, Identify, Protect, Detect, Respond, Recover; current and target profiles, tiers
topic::security::framework::nist-rmf        # NIST Risk Management Framework (SP 800-37): prepare, categorize, select, implement, assess, authorize, monitor; the authority to operate (ATO)
topic::security::framework::nist-800-53     # NIST SP 800-53 Rev. 5: catalog of security and privacy controls in families (AC, AU, IR, ...), low, moderate, and high baselines (SP 800-53B)
topic::security::framework::iso-27001       # ISO/IEC 27001:2022: certifiable requirements for an information security management system (ISMS); Annex A's 93 controls in four themes; ISO/IEC 27002 as the control guidance
topic::security::framework::iso-27701-31000 # ISO/IEC 27701 (privacy information management, extending an ISMS) and ISO 31000 (risk management guidelines)
topic::security::framework::cis-controls    # CIS Critical Security Controls v8.1: 18 prioritized controls with safeguards in implementation groups IG1–IG3; vs CIS Benchmarks for configurations
topic::security::framework::soc             # SOC reports (SSAE 18): SOC 1 (financial reporting controls), SOC 2 (Trust Services Criteria: security, availability, processing integrity, confidentiality, privacy), Type I (design at a point in time) vs Type II (operation over a period), SOC 3 (public)
topic::security::framework::pci-dss         # PCI DSS v4.0.1: 12 requirements for the cardholder data environment; merchant levels, SAQ vs ROC by a QSA, scope reduced by segmentation and tokenization
topic::security::framework::cmmc            # CMMC 2.0: US Department of Defense contractor levels 1–3 built on NIST SP 800-171 for federal contract information and CUI; self-assessment vs C3PAO assessment
```

---

## Audits and Assessments

```
topic::security::audit::internal           # internal audits and assessments: compliance checks, the audit committee's oversight, self-assessments — independence from the audited function
topic::security::audit::external           # external audits and assessments: regulatory examinations, independent third-party audits, certification audits — evidence of compliance for outsiders
topic::security::audit::attestation        # attestation: a formal statement that controls are in place and effective (management assertion, auditor's opinion, SOC report)
topic::security::audit::gap-analysis       # gap analysis: comparing current controls with a framework or target state, listing the gaps, planning remediation
topic::security::audit::benchmarking       # benchmarking: comparing security posture or metrics with peers, standards, or industry data
topic::security::audit::data-gathering     # data gathering: sampling, questionnaires and surveys, interviews, assertions, document review, reference sources (ATT&CK, the Kill Chain, the Diamond Model)
topic::security::audit::scoping            # scoping: the audit charter (authority, purpose, responsibilities), scope and boundaries, frequency and timing
topic::security::audit::functional-testing # functional testing: checking that a control does what it should (the firewall blocks the port, the backup restores)
topic::security::audit::behavioral-testing # behavioral testing: checking that people follow procedures (phishing simulations, clean desk walk-throughs, tailgating tests)
```

---

## Penetration Testing

```
topic::security::pentest::environments        # known (white box), partially known (gray box), and unknown (black box) environment tests — what the tester is given and what each simulates
topic::security::pentest::teams               # offensive (red team), defensive (blue team), and integrated (purple team) exercises; the white team as referee
topic::security::pentest::physical            # physical penetration testing: tailgating, lock picking, badge cloning, on-site social engineering — under written authorization
topic::security::pentest::recon               # reconnaissance: passive (OSINT, DNS records, public data, no contact with the target) vs active (scanning, banner grabbing, probing)
topic::security::pentest::methodology         # pentest phases: planning, reconnaissance, scanning, gaining access, privilege escalation and lateral movement, persistence, cleanup, reporting
topic::security::pentest::rules-of-engagement # rules of engagement: scope, in- and out-of-scope systems, allowed techniques, testing windows, contacts, data handling, emergency stop — signed authorization first
topic::security::pentest::vs-scan             # penetration test vs vulnerability scan vs vulnerability assessment vs red team exercise: depth, exploitation, frequency, cost
```

---

## Security Awareness

```
topic::security::awareness::training-types     # training types: initial (onboarding), ongoing (recurring), targeted (high-risk roles), corrective (after a failure such as a clicked phish)
topic::security::awareness::delivery           # delivery mechanisms: learning management system (LMS), self-service portals, one-to-one coaching, one-to-many sessions
topic::security::awareness::phishing-campaigns # phishing simulations: simulated campaigns, recognizing phishing attempts, a report button, responses to reported messages; click and report rates
topic::security::awareness::effectiveness      # measuring effectiveness: metrics (completion, click, and report rates), managerial reports, personnel behavior risk scoring, trends over time
topic::security::awareness::anomalous-behavior # recognizing anomalous behavior: risky, unexpected, and unintentional actions; insider threat signs and how to report them
topic::security::awareness::topics             # common training topics: social engineering, business email compromise, password and credential management, removable media and cables, remote and hybrid work, BYOD, situational awareness, operational security, emerging threats
topic::security::awareness::program            # program development and execution: needs analysis, content per audience, schedule, policy handbooks, initial and recurring reporting
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Security

Security decks over-produce `bloom::remember`: acronym expansions (SLE, RPO, DMARC), port numbers, and one-line
definitions of every attack and control. What they miss is choosing and reading evidence: which category and type a
control is, which control fits a scenario, which attack a set of indicators points to, how to compute risk (SLE, ALE)
and compare it with a control's cost, and which treatment, recovery site, or failure mode a business should pick. Add
`bloom::apply` cards that hand over a short scenario and ask for the control, the calculation, or the next incident
response step; `bloom::analyze` cards that give log lines, an email header, or a set of indicators and ask what
happened; and `bloom::evaluate` cards that weigh two defensible options (hot vs warm site, accept vs mitigate,
fail-open vs fail-closed) against stated constraints.

| Level               | Example card type                                                                                                                                 |
|---------------------|---------------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Under which DNS name does a domain publish its DMARC policy, and in which record type?                                                            |
| `bloom::understand` | Why does a unique salt per password defeat rainbow tables but not slow down cracking one stolen hash?                                             |
| `bloom::apply`      | An asset worth $120,000 loses 25% of its value in each flood, and floods come once every five years: what are SLE and ALE?                        |
| `bloom::analyze`    | One source IP fails a single login on 400 different accounts within ten minutes: which attack is this, and why did nothing lock out?              |
| `bloom::evaluate`   | A PLC that runs a production line can't be patched for a known flaw: which compensating controls would you choose, and why over replacing it now? |
