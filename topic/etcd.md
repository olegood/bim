# etcd Tag Taxonomy

Tag taxonomy for etcd (the distributed key-value store) and etcdctl (its CLI),
following the `topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::etcd` — all etcd and etcdctl knowledge lives under this single
root. Search with `tag:topic::etcd*` to find every card in the ecosystem.

**Scope:** Covers etcd as a strongly-consistent distributed key-value store and
etcdctl as its command-line client: the Raft-based architecture, the MVCC data
model and revisions, the v3 key-value/range/watch/lease/txn API surface, cluster
membership, snapshot backup and restore, maintenance (compaction, defrag,
alarms), TLS and RBAC security, performance tuning, etcd's role as the
Kubernetes backing store, and operational troubleshooting. The target audience is an operator who runs etcd (often under
Kubernetes) and uses etcdctl for backup, inspection, and recovery — not an etcd
or Raft implementation specialist. Does **not** cover the kubeadm bring-up flow
(see `kubeadm.md`), nor general Kubernetes objects (see `kubernetes.md`).

**Version:** etcd v3.7 and the v3 API (the only supported API line); v2 is noted only where it still matters. Since v3.6
`etcdctl` no longer has `snapshot status` and `snapshot restore`: both are `etcdutl` commands (checked 2026-12-12 against
the etcd changelogs).

**Depth rule:** don't go deeper than three levels unless a subtree has 10+
cards. The data model, cluster membership, snapshots, and maintenance each
justify a third level.

**Related files:**

- `kubeadm.md` — `topic::kubeadm::etcd::*` owns the stacked vs external topology and the etcd static Pod manifest of a
  kubeadm cluster; this file owns etcd itself (quorum, snapshots, security, troubleshooting) and how Kubernetes uses it
- `kubernetes.md` — `topic::k8s::*` the API server whose entire state lives in etcd; it keeps the overview
  (`arch::etcd`, `admin::etcd`) and defers etcd depth here
- `linux.md` — `topic::linux::systemd::*` running etcd as a service; `topic::linux::storage::*` disk latency that gates
  etcd

---

## Table of Contents

- [Mental Model](#mental-model)
- [Architecture and Raft](#architecture-and-raft)
- [Data Model and Revisions](#data-model-and-revisions)
- [etcdctl Basics](#etcdctl-basics)
- [Key-Value Operations](#key-value-operations)
- [Range and Prefix Queries](#range-and-prefix-queries)
- [Watch](#watch)
- [Leases](#leases)
- [Transactions](#transactions)
- [Cluster Membership](#cluster-membership)
- [Snapshots, Backup and Restore](#snapshots-backup-and-restore)
- [Maintenance](#maintenance)
- [Security: TLS and Auth](#security-tls-and-auth)
- [Performance and Tuning](#performance-and-tuning)
- [etcd in Kubernetes](#etcd-in-kubernetes)
- [Troubleshooting](#troubleshooting)
- [Practical Patterns](#practical-patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Mental Model

```
topic::etcd::model::what                      # etcd: distributed, strongly-consistent key-value store; the source of truth for cluster state
topic::etcd::model::raft                      # consensus via the Raft algorithm: a replicated log keeps every member's state machine identical
topic::etcd::model::cp-system                 # CP in CAP: under a partition etcd sacrifices availability (minority side) to preserve consistency
topic::etcd::model::linearizable              # default reads are linearizable: a read sees all writes acknowledged before it began
topic::etcd::model::use-cases                 # use cases: cluster coordination, service discovery, leader election, distributed locks, config
topic::etcd::model::k8s-backing-store         # Kubernetes stores ALL API objects in etcd; the API server is etcd's only client in a cluster
topic::etcd::model::v2-vs-v3                  # v3 API: gRPC, MVCC, leases, flat binary keys; v2 (legacy, deprecated) was a hierarchical REST tree
topic::etcd::model::not-a-database            # not a general DB: small values, modest dataset (GBs), high write amplification — store coordination data, not blobs
topic::etcd::model::quorum                    # writes need a quorum (majority) of members; this is why cluster size is odd (3, 5, 7)
```

---

## Architecture and Raft

```
topic::etcd::raft::roles                       # Raft roles: leader (handles writes), followers (replicate), candidate (during election)
topic::etcd::raft::leader-election             # one leader per term; followers start an election after the election timeout with no heartbeat
topic::etcd::raft::log-replication             # leader appends an entry, replicates to followers, commits once a majority persist it
topic::etcd::raft::commit-quorum               # an entry is committed only after a quorum acknowledges it; then it is applied to the state machine
topic::etcd::raft::quorum-math                 # quorum = floor(N/2)+1; 3 nodes tolerate 1 failure, 5 tolerate 2 — even counts add no fault tolerance
topic::etcd::raft::why-odd                     # odd member counts: 4 nodes tolerate the same 1 failure as 3 but cost more and widen the quorum
topic::etcd::raft::term                        # term: a logical clock that increments each election; higher term wins, stale leaders step down
topic::etcd::raft::heartbeat                   # leader sends periodic heartbeats (heartbeat-interval); absence triggers a new election
topic::etcd::raft::split-brain-prevention      # majority quorum prevents split-brain: a minority partition cannot elect a leader or commit writes
topic::etcd::raft::learner                     # learner member: non-voting replica that catches up before being promoted to a voting member
topic::etcd::raft::wal                         # the write-ahead log (WAL) persists entries to disk before commit; durability depends on fsync latency
```

---

## Data Model and Revisions

```
topic::etcd::data::key-value                  # flat key space of binary keys → binary values; keys are byte strings, sorted lexicographically
topic::etcd::data::mvcc                        # MVCC: every write creates a new version; old versions are kept until compaction
topic::etcd::data::revision                   # revision: a cluster-wide monotonically increasing counter bumped on every write (global logical clock)
topic::etcd::data::create-mod-version         # per-key metadata: create_revision, mod_revision, version (number of writes to that key)
topic::etcd::data::historical-read            # read a past state: etcdctl get key --rev=<N> returns the value as of revision N (if not compacted)
topic::etcd::data::range-end                  # a query is a [key, range_end) range; prefix and full-range are special cases of range_end
topic::etcd::data::tombstone                  # a delete writes a tombstone at a new revision; the key reappears in history until compaction
topic::etcd::data::no-hierarchy               # v3 has no real directories; "/" in keys is just a convention enabling prefix queries
topic::etcd::data::value-size-limit           # default max request/value size ~1.5 MiB (--max-request-bytes); etcd is for small values
```

---

## etcdctl Basics

```
topic::etcd::ctl::api-version                  # v3 is the default in modern etcdctl; older binaries needed ETCDCTL_API=3 in the environment
topic::etcd::ctl::endpoints                    # --endpoints=https://127.0.0.1:2379 — which member(s) to talk to; comma-separate several
topic::etcd::ctl::tls-flags                    # --cacert / --cert / --key — TLS client auth flags required against a secured etcd
topic::etcd::ctl::env-vars                     # ETCDCTL_ENDPOINTS, ETCDCTL_CACERT, ETCDCTL_CERT, ETCDCTL_KEY — env equivalents of the flags
topic::etcd::ctl::write-out                    # -w json / -w table / -w fields — output format; json for scripts, table for humans
topic::etcd::ctl::version                      # etcdctl version — client version and the API version it speaks
topic::etcd::ctl::endpoint-health              # etcdctl endpoint health — quick liveness check of each endpoint
topic::etcd::ctl::endpoint-status              # etcdctl endpoint status -w table — leader, raft term, DB size, version per endpoint
topic::etcd::ctl::utility-flag                 # etcdutl: separate tool for offline ops on a data dir or file (snapshot restore/status, defrag --data-dir, migrate, hashkv)
```

---

## Key-Value Operations

```
topic::etcd::kv::put                           # etcdctl put key value — write (or overwrite) a key; bumps the global revision
topic::etcd::kv::get                           # etcdctl get key — read a single key's current value and metadata
topic::etcd::kv::get-print-value-only          # etcdctl get key --print-value-only — emit just the value, no key/metadata; good for scripts
topic::etcd::kv::del                           # etcdctl del key — delete a key; returns the number of keys deleted
topic::etcd::kv::put-lease                      # etcdctl put key value --lease=<id> — attach a key to a lease so it expires with the lease
topic::etcd::kv::put-prev-kv                    # --prev-kv on put/del returns the previous value — useful for compare-and-act logic
topic::etcd::kv::get-rev                        # etcdctl get key --rev=N — read the value as it was at revision N (time travel within history)
topic::etcd::kv::get-keys-only                  # etcdctl get --prefix --keys-only path/ — list matching keys without their values
```

---

## Range and Prefix Queries

```
topic::etcd::range::prefix                     # etcdctl get --prefix /app/ — all keys under a prefix; the workhorse for namespaced data
topic::etcd::range::from-key                    # etcdctl get --from-key key — everything at or after a key in sort order
topic::etcd::range::explicit-range              # etcdctl get key1 key2 — keys in the half-open range [key1, key2)
topic::etcd::range::limit                       # --limit=N — cap the number of returned keys; pair with sort for pagination
topic::etcd::range::sort                        # --sort-by=KEY/CREATE/MOD/VERSION/VALUE and --order=ASCEND/DESCEND — order results
topic::etcd::range::count-only                  # etcdctl get --prefix --count-only -w fields — count keys under a prefix without fetching values
topic::etcd::range::del-prefix                  # etcdctl del --prefix /app/ — delete every key under a prefix (dangerous; double-check the prefix)
topic::etcd::range::pagination                  # paginate with --limit + --from-key starting after the last returned key
```

---

## Watch

```
topic::etcd::watch::basic                      # etcdctl watch key — stream create/update/delete events for a key as they happen
topic::etcd::watch::prefix                      # etcdctl watch --prefix /app/ — watch every key under a prefix in one stream
topic::etcd::watch::from-revision              # etcdctl watch key --rev=N — replay history from revision N, then stream live (catch-up watch)
topic::etcd::watch::prev-kv                     # watch --prev-kv — include the prior value in each event; diff old vs new
topic::etcd::watch::compacted-error            # watching from a revision older than the compaction point fails with a "compacted" error
topic::etcd::watch::use-cases                   # watches power controllers and informers: react to state changes instead of polling
topic::etcd::watch::interactive                 # etcdctl watch -i — interactive mode: issue multiple watch commands on one connection
```

---

## Leases

```
topic::etcd::lease::what                        # lease: a TTL-bound object; keys attached to it are deleted automatically when it expires
topic::etcd::lease::grant                       # etcdctl lease grant <ttl-seconds> — create a lease and get its hex lease ID
topic::etcd::lease::attach                       # etcdctl put key value --lease=<id> — bind a key's lifetime to the lease
topic::etcd::lease::keep-alive                  # etcdctl lease keep-alive <id> — periodically refresh so the lease (and its keys) survive
topic::etcd::lease::revoke                      # etcdctl lease revoke <id> — delete the lease now, removing all attached keys immediately
topic::etcd::lease::timetolive                  # etcdctl lease timetolive <id> --keys — remaining TTL and which keys are attached
topic::etcd::lease::use-cases                   # leases implement ephemeral keys: service registration, leader election, lock liveness
topic::etcd::lease::ttl-vs-keepalive            # without keep-alive the key vanishes at TTL; this is the liveness mechanism behind locks
```

---

## Transactions

```
topic::etcd::txn::what                          # txn: atomic compare-and-swap; guard conditions, then a then-branch or else-branch of ops
topic::etcd::txn::compare                        # compares on a key: value, create_revision, mod_revision, or version against a target
topic::etcd::txn::if-then-else                  # structure: IF <comparisons all true> THEN <ops> ELSE <ops> — executed atomically
topic::etcd::txn::interactive                   # etcdctl txn -i — interactive prompt to enter compares and the then/else operation lists
topic::etcd::txn::optimistic-concurrency        # compare on mod_revision implements optimistic locking: write only if unchanged since you read
topic::etcd::txn::atomicity                      # all ops in a chosen branch apply atomically at a single revision; partial application never happens
topic::etcd::txn::distributed-lock              # locks/elections are built on txn + leases: create key only if absent, hold via lease keep-alive
topic::etcd::txn::lock-command                   # etcdctl lock <name> [cmd] — convenience: acquire a lock, run a command, release on exit
topic::etcd::txn::elect-command                  # etcdctl elect <name> <proposal> — convenience leader-election primitive built on the same model
```

---

## Cluster Membership

```
topic::etcd::cluster::member-list               # etcdctl member list -w table — members, their IDs, peer/client URLs, and learner status
topic::etcd::cluster::member-add                # etcdctl member add NAME --peer-urls=URL — register a new voting member (start it with state=existing)
topic::etcd::cluster::member-add-learner        # etcdctl member add NAME --learner — add as a non-voting learner first, then promote
topic::etcd::cluster::member-promote            # etcdctl member promote <id> — promote a caught-up learner to a voting member
topic::etcd::cluster::member-remove             # etcdctl member remove <id> — cleanly remove a member; do this BEFORE shutting its node down
topic::etcd::cluster::member-update             # etcdctl member update <id> --peer-urls=URL — change a member's advertised peer URLs
topic::etcd::cluster::initial-cluster           # --initial-cluster / --initial-cluster-state new|existing — static bootstrap of a new cluster
topic::etcd::cluster::discovery                 # cluster bootstrap options: static config, DNS SRV discovery, or the discovery service
topic::etcd::cluster::grow-shrink-quorum        # adding/removing members shifts the quorum size; change membership one node at a time to keep quorum
topic::etcd::cluster::move-leader               # etcdctl move-leader <id> — transfer leadership before maintenance on the current leader
```

---

## Snapshots, Backup and Restore

```
topic::etcd::snapshot::save                     # etcdctl snapshot save backup.db — point-in-time snapshot of the keyspace; the canonical backup
topic::etcd::snapshot::save-needs-endpoint      # snapshot save reads from one live member via --endpoints; it is a consistent copy of that member
topic::etcd::snapshot::status                   # etcdutl snapshot status backup.db -w table — hash, revision, total keys, DB size of a snapshot file (etcdctl before v3.6)
topic::etcd::snapshot::restore                  # etcdutl snapshot restore backup.db --data-dir=DIR — rebuild a NEW data dir from a snapshot (etcdctl before v3.6)
topic::etcd::snapshot::restore-offline          # restore is an OFFLINE op: it writes a fresh data dir; you then start etcd pointed at it
topic::etcd::snapshot::restore-new-cluster      # restore creates a brand-new cluster (new member IDs); restore on all members with matching flags
topic::etcd::snapshot::restore-flags            # restore --name --initial-cluster --initial-cluster-token --initial-advertise-peer-urls must match the new topology
topic::etcd::snapshot::etcdutl                  # snapshot status/restore: deprecated in etcdctl since v3.5, removed in v3.6; etcdutl has them, etcdctl keeps snapshot save
topic::etcd::snapshot::regular-cadence          # back up on a schedule; the snapshot is the only true recovery point for cluster state
topic::etcd::snapshot::k8s-restore-flow         # k8s recovery: stop the apiserver, restore snapshot to a new data dir, point etcd at it, restart
```

---

## Maintenance

```
topic::etcd::maint::compaction                  # compaction discards MVCC history up to a revision, reclaiming logical space; required regularly
topic::etcd::maint::compact-command             # etcdctl compact <rev> — drop history before revision <rev>; reads below it then fail as "compacted"
topic::etcd::maint::auto-compaction             # --auto-compaction-mode=periodic/revision + --auto-compaction-retention — let etcd compact automatically
topic::etcd::maint::defrag                       # etcdctl defrag — release disk freed by compaction back to the filesystem; run per-member
topic::etcd::maint::defrag-blocking             # defrag blocks the member it runs on; defrag one member at a time and avoid the leader during load
topic::etcd::maint::space-quota                 # --quota-backend-bytes caps the DB size (default ~2 GiB); exceeding it raises a NOSPACE alarm
topic::etcd::maint::alarm-nospace               # NOSPACE alarm makes the cluster read-only to protect itself; clear it after compact+defrag
topic::etcd::maint::alarm-list-disarm           # etcdctl alarm list / alarm disarm — inspect and clear raised alarms (e.g. after freeing space)
topic::etcd::maint::recover-full-db             # full-DB recovery: alarm list → compact → defrag → alarm disarm → writes resume
topic::etcd::maint::hashkv                       # etcdctl endpoint hashkv — compare keyspace hashes across members to detect data divergence
```

---

## Security: TLS and Auth

```
topic::etcd::sec::peer-tls                       # peer TLS secures member-to-member (Raft) traffic on the 2380 port with --peer-* cert flags
topic::etcd::sec::client-tls                     # client TLS secures client↔server (2379) traffic; the apiserver authenticates with a client cert
topic::etcd::sec::cert-auth                      # --client-cert-auth requires clients to present a cert signed by the trusted CA (mTLS)
topic::etcd::sec::auth-enable                    # etcdctl auth enable — turn on RBAC; you must create a root user first or it refuses
topic::etcd::sec::users-roles                    # etcdctl user add / role add / user grant-role — RBAC users and roles
topic::etcd::sec::role-permissions               # etcdctl role grant-permission read/write/readwrite role key [range] — key-range-scoped grants
topic::etcd::sec::common-name-identity           # with cert auth, the client cert's CommonName is the etcd username for RBAC mapping
topic::etcd::sec::k8s-certs                      # in kubeadm clusters etcd certs live in /etc/kubernetes/pki/etcd; the apiserver has apiserver-etcd-client.crt
topic::etcd::sec::data-dir-permissions           # data dir hardening: /var/lib/etcd owned by etcd:etcd with mode 700; pki/etcd keys mode 600; snapshots hold every Secret
```

---

## Performance and Tuning

```
topic::etcd::perf::disk-bound                    # etcd is disk-latency bound: WAL fsync dominates write latency; use low-latency SSD/NVMe
topic::etcd::perf::wal-fsync-metric              # watch wal_fsync and backend_commit duration metrics; spikes mean the disk can't keep up
topic::etcd::perf::dedicated-disk                # give etcd a dedicated disk; competing I/O (logs, other pods) causes election timeouts
topic::etcd::perf::heartbeat-election            # tune --heartbeat-interval and --election-timeout for the network RTT; too low causes flapping leaders
topic::etcd::perf::network-rtt                   # cross-region members add RTT to every commit; keep voting members within a low-latency region
topic::etcd::perf::cluster-size-tradeoff         # bigger clusters tolerate more failures but make every write slower (wider quorum) — 3 or 5 is typical
topic::etcd::perf::keyspace-size                 # keep the keyspace small; large DBs slow snapshots, defrag, and member catch-up
topic::etcd::perf::serializable-read             # etcdctl get --consistency=s — serializable (local) read: faster, may be stale; skips quorum round-trip
topic::etcd::perf::metrics-endpoint              # /metrics Prometheus endpoint: has_leader, leader_changes, proposals_failed, db_total_size_in_bytes
```

---

## etcd in Kubernetes

```
topic::etcd::k8s::backing-store                  # etcd holds all Kubernetes state; an etcd loss without a backup is a total cluster-state loss
topic::etcd::k8s::apiserver-only-client          # only the API server talks to etcd; never write to a cluster's etcd directly under normal operation
topic::etcd::k8s::resource-prefix                # k8s keys live under the /registry/ prefix: etcdctl get /registry --prefix --keys-only lists objects
topic::etcd::k8s::events-ttl                     # k8s Events have a short etcd lease/TTL; they expire to keep the keyspace from growing unbounded
```

---

## Troubleshooting

```
topic::etcd::trouble::no-leader                  # has_leader=0 / "etcdserver: no leader" → quorum lost; restore quorum or recover from snapshot
topic::etcd::trouble::quorum-loss                # majority of members down → cluster is read-only/unavailable; bring members back or restore
topic::etcd::trouble::endpoint-status            # start triage with endpoint status/health -w table — find the leader, term, and DB size per member
topic::etcd::trouble::nospace                    # writes rejected with mvcc: database space exceeded → compact, defrag, then alarm disarm
topic::etcd::trouble::slow-disk                  # "apply entries took too long" / leader changes → disk too slow; move etcd to faster storage
topic::etcd::trouble::clock-skew                 # large clock skew across members disrupts leases and elections; keep NTP/chrony in sync
topic::etcd::trouble::member-mismatch            # "member count is unequal" / wrong peer URLs after a bad add — remove the stale member, re-add cleanly
topic::etcd::trouble::data-divergence            # endpoint hashkv differs across members → corruption/divergence; restore the affected member from a snapshot
topic::etcd::trouble::wal-corruption             # corrupt WAL/DB on one member → remove it and re-add as a fresh member to resync from the leader
topic::etcd::trouble::cert-expiry                # expired etcd certs break apiserver↔etcd; renew (kubeadm certs renew) and restart the etcd static Pod
```

---

## Practical Patterns

Real-world etcd/etcdctl workflows worth encoding as cards. Each is a reusable
operational sequence, not just a flag reference.

```
topic::etcd::pattern::snapshot-backup            # etcdctl --endpoints --cacert --cert --key snapshot save /backup/etcd-$(date).db — scheduled backup
topic::etcd::pattern::verify-snapshot            # etcdutl snapshot status backup.db -w table — confirm revision/keys/hash before trusting a backup
topic::etcd::pattern::restore-single             # snapshot restore --data-dir → point etcd at the new dir → start → verify endpoint health
topic::etcd::pattern::k8s-disaster-recovery      # stop apiserver → restore snapshot to new data dir → update etcd manifest → restart → verify cluster
topic::etcd::pattern::recover-nospace            # alarm list → compact <rev> → defrag → alarm disarm → confirm writes succeed again
topic::etcd::pattern::replace-failed-member      # member remove <id> → member add → start the fresh node with --initial-cluster-state existing and an empty data dir
topic::etcd::pattern::rolling-defrag             # defrag each member one at a time (followers first, leader last) to reclaim disk without an outage
topic::etcd::pattern::check-health               # endpoint health + endpoint status -w table across all endpoints as a routine cluster check
topic::etcd::pattern::list-k8s-keys              # etcdctl get /registry --prefix --keys-only — enumerate Kubernetes objects stored in etcd
topic::etcd::pattern::leader-failover            # move-leader <id> before patching/defragging the current leader to avoid an election storm
topic::etcd::pattern::watch-changes              # etcdctl watch --prefix /app/ -w json — observe config changes live for debugging a controller
topic::etcd::pattern::ephemeral-registration     # lease grant → put key --lease → lease keep-alive — register an ephemeral service entry
```

---

## Bloom's Guidance

### Bloom's — the most common gap for etcd

etcd decks skew to `bloom::remember` (what is a quorum? what does `snapshot save`
do?) with a thin layer of `bloom::apply` (write the full backup command with TLS
flags, or the disaster-recovery restore sequence) and almost no `bloom::analyze`
(the cluster is read-only and writes fail with a space error — determine whether
the fix is compaction, defrag, alarm disarm, or a quota bump, and in what order).
The sharpest practical gap is **multi-step recovery procedures**: the
compact→defrag→disarm space-recovery sequence and the stop-apiserver→restore→
restart Kubernetes DR flow, both done correctly under pressure. The second gap is
the **quorum/Raft model** — reasoning about how many failures a given cluster
size tolerates and why an even member count buys nothing.

| Level               | Example card                                                                                                                                        |
|---------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What is the quorum size for a 5-member etcd cluster, and how many member failures can it tolerate?                                                  |
| `bloom::understand` | Why does etcd require an odd number of members, and what does adding a 4th member to a 3-member cluster actually change?                            |
| `bloom::apply`      | Write the etcdctl command that takes a snapshot of a TLS-secured etcd, including all certificate and endpoint flags                                 |
| `bloom::analyze`    | Writes are being rejected with "mvcc: database space exceeded". Lay out the exact sequence of commands to recover the cluster and explain each step |
| `bloom::evaluate`   | For a Kubernetes cluster spanning two regions, evaluate placing etcd voting members in both regions vs one; address quorum, latency, and partitions |

The `bloom::apply` gap is sharpest across `snapshot::*`, `maint::*`, and
`pattern::*` — recalling that `snapshot save` exists is easy; reproducing the
full TLS-flagged backup or the restore-to-new-data-dir flow from memory is the
real skill. The `bloom::analyze` gap peaks in `trouble::*` (no leader, NOSPACE,
slow disk, data divergence) and `raft::quorum-math` — diagnosing availability
loss from the member math.
