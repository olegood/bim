# Redis Tag Taxonomy

Tag taxonomy for Redis, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::redis` — all Redis knowledge lives under this single root.
Search with `tag:topic::redis*` to find every card in the ecosystem.

**Scope:** Covers the Redis data model, all major data structures,
persistence, replication, cluster, Sentinel, pub/sub, Lua scripting,
transactions, and common application patterns. Redis Stack extensions
(Search, JSON, TimeSeries) are included as a stub.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+
cards. Data structures and cluster each justify a third level throughout.

**Related files:**

- `aws.md` — `topic::aws::elasticache` (managed Redis on AWS)
- `spring.md` — `topic::spring::data::redis` (Spring Data Redis repositories)

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Data Structures](#data-structures)
- [Commands and CLI](#commands-and-cli)
- [Expiry and Eviction](#expiry-and-eviction)
- [Persistence](#persistence)
- [Replication](#replication)
- [Sentinel](#sentinel)
- [Cluster](#cluster)
- [Pub/Sub and Streams](#pubsub-and-streams)
- [Transactions and Scripting](#transactions-and-scripting)
- [Security](#security)
- [Performance and Operations](#performance-and-operations)
- [Application Patterns](#application-patterns)
- [Redis Stack Extensions](#redis-stack-extensions)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

```
topic::redis::concepts::data-model          # key-value store, key namespace, binary-safe keys, 512MB value limit
topic::redis::concepts::single-thread       # single-threaded command execution, why it avoids lock complexity
topic::redis::concepts::io-threading        # I/O threads (Redis 6+): network vs command execution separation
topic::redis::concepts::memory-model        # all data in RAM, virtual memory removed, OS page cache role
topic::redis::concepts::keyspace            # global keyspace, logical databases (SELECT n), db 0 default
```

---

## Data Structures

### Strings

```
topic::redis::strings::basics               # SET, GET, MSET, MGET, STRLEN, APPEND — binary-safe
topic::redis::strings::numeric              # INCR, INCRBY, INCRBYFLOAT, DECR, DECRBY — atomic counter pattern
topic::redis::strings::options              # SET EX/PX, SET NX/XX, SET GET (Redis 6.2), GETEX
topic::redis::strings::encoding             # int, embstr (≤44 bytes), raw — internal encoding choices
```

### Lists

```
topic::redis::lists::basics                 # LPUSH, RPUSH, LPOP, RPOP, LRANGE, LLEN, LINDEX
topic::redis::lists::blocking               # BLPOP, BRPOP, BLMOVE — blocking pops, timeout 0 = wait forever
topic::redis::lists::manipulation           # LINSERT, LSET, LREM, LTRIM — list modification
topic::redis::lists::encoding               # listpack (small lists) vs quicklist (large lists) internal encoding
topic::redis::lists::patterns               # queue (LPUSH+RPOP), stack (LPUSH+LPOP), capped list (LTRIM)
```

### Hashes

```
topic::redis::hashes::basics                # HSET, HGET, HMSET, HMGET, HGETALL, HKEYS, HVALS, HLEN
topic::redis::hashes::numeric               # HINCRBY, HINCRBYFLOAT — per-field counters
topic::redis::hashes::encoding              # listpack (small) vs hashtable (large), ziplist (legacy)
topic::redis::hashes::patterns              # object representation, session storage, counters per entity
```

### Sets

```
topic::redis::sets::basics                  # SADD, SREM, SMEMBERS, SISMEMBER, SCARD, SPOP, SRANDMEMBER
topic::redis::sets::operations              # SUNION, SINTER, SDIFF, SUNIONSTORE, SINTERSTORE, SDIFFSTORE
topic::redis::sets::encoding                # intset (small integer sets) vs hashtable
topic::redis::sets::patterns                # unique visitor counting, tag systems, follow/follower graphs
```

### Sorted Sets

```
topic::redis::zsets::basics                 # ZADD, ZRANGE, ZRANGEBYSCORE, ZRANK, ZSCORE, ZCARD, ZREM
topic::redis::zsets::range                  # ZRANGE with REV, BYSCORE, BYLEX, LIMIT (Redis 6.2 unified)
topic::redis::zsets::operations             # ZUNIONSTORE, ZINTERSTORE, ZDIFFSTORE, ZUNION, ZINTER (Redis 6.2)
topic::redis::zsets::lex                    # ZRANGEBYLEX, lexicographic ordering when scores are equal
topic::redis::zsets::encoding               # listpack (small) vs skiplist+hashtable (large)
topic::redis::zsets::patterns               # leaderboards, rate limiting sliding window, priority queues, time-series index
```

### Other Structures

```
topic::redis::bitmaps                       # SETBIT, GETBIT, BITCOUNT, BITOP, BITPOS — bit-level operations on strings
topic::redis::bitmaps::patterns             # feature flags, user activity bitmaps, daily active users
topic::redis::hyperloglogs                  # PFADD, PFCOUNT, PFMERGE — probabilistic cardinality estimation
topic::redis::hyperloglogs::accuracy        # 0.81% standard error, memory ~12KB regardless of cardinality
topic::redis::geospatial                    # GEOADD, GEODIST, GEOPOS, GEOSEARCH, GEOSEARCHSTORE
```

---

## Commands and CLI

```
topic::redis::cli::basics                   # redis-cli, -h/-p/-a flags, inline commands, pipe mode
topic::redis::cli::info                     # INFO [section]: server, clients, memory, stats, replication, keyspace
topic::redis::cli::debug                    # DEBUG SLEEP, DEBUG OBJECT, OBJECT ENCODING, OBJECT IDLETIME
topic::redis::cli::scan                     # SCAN cursor count match type — non-blocking key iteration
topic::redis::cli::scan::hscan-sscan        # HSCAN, SSCAN, ZSCAN — cursor iteration over hash/set/zset fields
topic::redis::cli::monitor                  # MONITOR: real-time command stream, performance cost, debug use only
topic::redis::cli::slowlog                  # SLOWLOG GET/LEN/RESET, slowlog-log-slower-than config
```

---

## Expiry and Eviction

```
topic::redis::expiry::commands              # EXPIRE, PEXPIRE, EXPIREAT, PEXPIREAT, TTL, PTTL, PERSIST
topic::redis::expiry::expireat-options      # EXPIREAT NX/XX/GT/LT flags (Redis 7.0)
topic::redis::expiry::lazy-vs-active        # lazy expiry (on access) + active expiry (background sampling)
topic::redis::eviction::policies            # noeviction, allkeys-lru, volatile-lru, allkeys-lfu, volatile-lfu, allkeys-random, volatile-random, volatile-ttl
topic::redis::eviction::lru-lfu             # LRU approximation (sampled), LFU with decay — implementation details
topic::redis::eviction::maxmemory           # maxmemory config, maxmemory-policy, memory pressure behavior
```

---

## Persistence

```
topic::redis::persistence::rdb              # RDB: point-in-time snapshot, SAVE/BGSAVE, save schedule config
topic::redis::persistence::rdb::fork        # fork() + copy-on-write for BGSAVE, memory overhead, latency spike
topic::redis::persistence::aof              # AOF: append-only log, fsync policies: always/everysec/no
topic::redis::persistence::aof::rewrite     # AOF rewrite: BGREWRITEAOF, auto-rewrite thresholds, rewrite-in-place
topic::redis::persistence::hybrid           # RDB+AOF (Redis 4+): AOF on top of RDB snapshot, recommended setup
topic::redis::persistence::rdb-vs-aof       # RDB vs AOF: startup time, data loss window, disk I/O comparison
topic::redis::persistence::no-persistence   # pure cache mode: no save, no appendonly — acceptable data loss
```

---

## Replication

```
topic::redis::replication::basics           # primary-replica, asynchronous replication, replication ID + offset
topic::redis::replication::handshake        # PSYNC2: full resync vs partial resync, replication backlog
topic::redis::replication::replica-config   # replica-read-only, replica-lazy-flush, min-replicas-to-write
topic::redis::replication::lag              # replication lag, INFO replication: master_repl_offset vs slave offset
topic::redis::replication::diskless         # repl-diskless-sync: primary streams RDB directly without saving to disk
```

---

## Sentinel

```
topic::redis::sentinel::concepts            # Sentinel: monitoring, notification, automatic failover, config provider
topic::redis::sentinel::quorum              # quorum for failure detection, majority for failover authorization
topic::redis::sentinel::failover            # failover steps: elect new primary, reconfigure replicas, update clients
topic::redis::sentinel::client-config       # clients discover primary through Sentinel, SENTINEL get-master-addr-by-name
topic::redis::sentinel::limitations         # Sentinel limitations: not a cluster solution, single shard, split-brain risk
```

---

## Cluster

```
topic::redis::cluster::concepts             # Redis Cluster: automatic sharding, 16384 hash slots, no proxies
topic::redis::cluster::hash-slots           # CRC16(key) % 16384, slot assignment per node, CLUSTER KEYSLOT
topic::redis::cluster::hash-tags            # {tag} hash tags: force keys to same slot for multi-key operations
topic::redis::cluster::topology             # primary+replica per shard, minimum 3 primaries for HA
topic::redis::cluster::replication          # cluster replication: per-shard async replication, automatic failover
topic::redis::cluster::commands             # CLUSTER INFO, CLUSTER NODES, CLUSTER MEET, CLUSTER ADDSLOTS
topic::redis::cluster::resharding           # online resharding: CLUSTER SETSLOT, migrating slots, redis-cli --cluster
topic::redis::cluster::limitations          # multi-key ops restricted to same slot, SELECT not supported, WATCH limits
topic::redis::cluster::clients              # cluster-aware client requirements, MOVED/ASK redirects
topic::redis::cluster::vs-sentinel          # Cluster vs Sentinel+replication: scalability vs operational simplicity
```

---

## Pub/Sub and Streams

```
topic::redis::pubsub::basics                # SUBSCRIBE, PUBLISH, UNSUBSCRIBE, PSUBSCRIBE (pattern), message format
topic::redis::pubsub::limitations           # fire-and-forget, no persistence, no consumer groups, missed messages
topic::redis::streams::basics               # XADD, XREAD, XRANGE, XLEN — append-only log structure
topic::redis::streams::id                   # stream entry ID: millseconds-sequenceNumber, * auto-generation
topic::redis::streams::consumer-groups      # XREADGROUP, XACK, XPENDING, XCLAIM — at-least-once delivery
topic::redis::streams::consumer-groups::pel # Pending Entry List (PEL), XAUTOCLAIM, idle time, delivery count
topic::redis::streams::trimming             # MAXLEN, MINID trimming options, ~ approximate trimming
topic::redis::streams::vs-pubsub            # Streams vs Pub/Sub: persistence, consumer groups, replay capability
topic::redis::streams::vs-kafka             # Redis Streams vs Kafka: simplicity vs throughput, retention limits
```

---

## Transactions and Scripting

```
topic::redis::transactions::multi-exec      # MULTI, EXEC, DISCARD — all-or-nothing batch, not truly atomic
topic::redis::transactions::watch           # WATCH: optimistic locking, CAS pattern, DISCARD on conflict
topic::redis::transactions::errors          # command error during EXEC: other commands still run (not SQL rollback)
topic::redis::scripting::lua                # EVAL, EVALSHA, script atomicity, KEYS/ARGV convention
topic::redis::scripting::lua::load          # SCRIPT LOAD, SCRIPT EXISTS, EVALSHA for network efficiency
topic::redis::scripting::lua::limits        # script timeout, SCRIPT KILL, lua-time-limit config
topic::redis::functions                     # Redis Functions (Redis 7.0+): stored Lua functions, FUNCTION LOAD/CALL
```

---

## Security

```
topic::redis::security::auth                # requirepass, AUTH command, ACL vs legacy single password
topic::redis::security::acl                 # ACL LIST, ACL SETUSER, ACL WHOAMI — user+password+permissions
topic::redis::security::acl::rules          # ACL rules: on/off, passwords, key patterns (~*), command permissions
topic::redis::security::tls                 # TLS support (Redis 6+): tls-port, tls-cert-file, tls-key-file
topic::redis::security::network             # bind config, protected-mode, rename-command, disable dangerous commands
```

---

## Performance and Operations

```
topic::redis::ops::memory                   # used_memory vs used_memory_rss, memory fragmentation ratio
topic::redis::ops::memory::analysis         # MEMORY USAGE key, MEMORY DOCTOR, MEMORY STATS
topic::redis::ops::latency                  # latency monitoring: LATENCY HISTORY, LATENCY RESET, latency spikes
topic::redis::ops::pipeline                 # pipelining: batch commands, reduce RTT, not atomic
topic::redis::ops::pipeline-vs-multi        # pipeline vs MULTI/EXEC vs Lua: atomicity and round-trip comparison
topic::redis::ops::keyspace-notifications   # keyspace vs keyevent notifications, notify-keyspace-events config
topic::redis::ops::config                   # CONFIG GET/SET, CONFIG REWRITE, CONFIG RESETSTAT at runtime
topic::redis::ops::backup                   # BGSAVE for snapshot, AOF copy, Redis Cluster backup considerations
```

---

## Application Patterns

```
topic::redis::patterns::cache-aside         # cache-aside: app reads cache → miss → load DB → write cache
topic::redis::patterns::read-through        # read-through: cache fills itself on miss (library/proxy does it)
topic::redis::patterns::write-through       # write-through: write to cache + DB synchronously
topic::redis::patterns::write-behind        # write-behind (write-back): async DB flush, risk of data loss
topic::redis::patterns::session             # session storage: HSET per session ID, EXPIRE for TTL
topic::redis::patterns::rate-limiting       # rate limiter: INCR+EXPIRE, sliding window with sorted set or streams
topic::redis::patterns::distributed-lock    # Redlock algorithm, SET NX PX, expiry, single-instance lock tradeoffs
topic::redis::patterns::distributed-lock::redlock # Redlock: N independent nodes, majority acquisition, safety critique
topic::redis::patterns::leaderboard         # sorted set leaderboard: ZADD scores, ZREVRANK, ZREVRANGE top-N
topic::redis::patterns::pub-sub-fanout      # fan-out notifications, presence systems, live dashboards
topic::redis::patterns::queue               # reliable queue: BRPOPLPUSH / LMOVE with processing list
topic::redis::patterns::bloom-filter        # probabilistic membership: Redis Bloom (RedisBloom module / Redis Stack)
```

---

## Redis Stack Extensions

> **Status: stub** — expand when adding Redis Stack / module cards.

```
topic::redis::stack::json                   # RedisJSON: JSON.SET, JSON.GET, JSONPath, nested document storage
topic::redis::stack::search                 # RediSearch: FT.CREATE, FT.SEARCH, full-text + numeric + geo indexes
topic::redis::stack::timeseries             # RedisTimeSeries: TS.ADD, TS.RANGE, compaction rules, labels
topic::redis::stack::bloom                  # RedisBloom: BF.ADD, BF.EXISTS, CF (cuckoo filter), Count-Min Sketch
topic::redis::stack::graph                  # RedisGraph (EOL): Cypher queries on property graphs
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Redis

Redis decks cluster around `bloom::remember` (what does ZADD do) and almost never
reach `bloom::apply` (implement a sliding window rate limiter using sorted sets) or
`bloom::analyze` (explain why this Redis Cluster command fails with CROSSSLOT and
how hash tags fix it). The patterns section is where the bloom gap matters most —
knowing commands doesn't mean knowing when and why to use them.

| Level               | Example card type                                                                                |
|---------------------|--------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What command atomically increments a hash field?                                                 |
| `bloom::understand` | Why does Redis's single-threaded model not make it slow for most workloads?                      |
| `bloom::apply`      | Implement a fixed-window rate limiter for 100 req/min per user using INCR and EXPIRE             |
| `bloom::analyze`    | A multi-key MGET fails in Redis Cluster with CROSSSLOT. Explain why and how to resolve it        |
| `bloom::evaluate`   | Should this job queue use Redis Lists, Streams, or Pub/Sub? Justify based on delivery guarantees |
