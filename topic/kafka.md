# Kafka Tag Taxonomy

Tag taxonomy for Apache Kafka, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::kafka` — all Kafka knowledge lives under this single root.
Search with `tag:topic::kafka*` to find every card in the ecosystem.

**Scope:** Covers the Kafka core architecture, producers, consumers, consumer
groups, the broker and cluster model, replication, storage internals,
Kafka Streams, Kafka Connect, Schema Registry, and operational concerns.
Confluent-specific features are noted where they differ from Apache Kafka.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+
cards. Producers, consumers, and broker internals each justify a third level
throughout.

**Related files:**

- `redis.md` — `topic::redis::streams::vs-kafka` contrast tag
- `spring.md` — `topic::spring::kafka::*` owns Spring for Apache Kafka (`KafkaTemplate`, `@KafkaListener`); this file
  keeps the Kafka client and broker semantics
- `argo-events.md` — `topic::argo-events::*` owns Kafka as an event source, a trigger, and an EventBus in Argo Events;
  this file keeps Kafka itself

---

## Table of Contents

- [Core Concepts and Architecture](#core-concepts-and-architecture)
- [Topics and Partitions](#topics-and-partitions)
- [Producers](#producers)
- [Consumers and Consumer Groups](#consumers-and-consumer-groups)
- [Broker and Cluster](#broker-and-cluster)
- [Replication and Durability](#replication-and-durability)
- [Storage and Log Internals](#storage-and-log-internals)
- [Kafka Streams](#kafka-streams)
- [Kafka Connect](#kafka-connect)
- [Schema Registry](#schema-registry)
- [Security](#security)
- [Operations and Monitoring](#operations-and-monitoring)
- [Kafka Ecosystem and Comparisons](#kafka-ecosystem-and-comparisons)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts and Architecture

```
topic::kafka::concepts::event-streaming     # event streaming: append-only log, immutable events, replay
topic::kafka::concepts::log                 # the log abstraction: ordered, durable, partitioned commit log
topic::kafka::concepts::broker              # broker: Kafka server process, stores partitions, serves clients
topic::kafka::concepts::zookeeper           # ZooKeeper (legacy): metadata, controller election, being replaced
topic::kafka::concepts::kraft               # KRaft mode (Kafka 3.3+ GA): built-in Raft, no ZooKeeper dependency
topic::kafka::concepts::cluster             # cluster: multiple brokers, topics span brokers via partitions
topic::kafka::concepts::record              # record (message): key, value, headers, timestamp, offset
topic::kafka::concepts::delivery-semantics  # at-most-once, at-least-once, exactly-once — definitions and tradeoffs
```

---

## Topics and Partitions

```
topic::kafka::topics::basics                # topic: named stream, logical grouping of related events
topic::kafka::topics::partitions            # partition: ordered immutable log, unit of parallelism and storage
topic::kafka::topics::partition-count       # choosing partition count: parallelism, consumer scalability, can only increase
topic::kafka::topics::offsets               # offset: record position within a partition, monotonically increasing
topic::kafka::topics::retention             # retention.ms, retention.bytes: time and size-based log retention
topic::kafka::topics::compaction            # log compaction: retain latest record per key, tombstone records
topic::kafka::topics::compaction::tombstone # null value = tombstone, triggers deletion after compaction
topic::kafka::topics::cleanup-policy        # cleanup.policy: delete, compact, delete,compact combination
topic::kafka::topics::replication-factor    # replication.factor per topic, minimum ISR, durability guarantee
topic::kafka::topics::config                # topic-level configs: segment.ms, max.message.bytes, min.insync.replicas
```

---

## Producers

```
topic::kafka::producer::basics              # KafkaProducer, send(ProducerRecord), fire-and-forget vs callback
topic::kafka::producer::serialization       # key.serializer, value.serializer: StringSerializer, ByteArraySerializer
topic::kafka::producer::partitioning        # partition selection: key hash (murmur2), round-robin (null key), custom Partitioner
topic::kafka::producer::acks                # acks: 0 (no ack), 1 (leader only), all/-1 (all ISR) — durability tradeoff
topic::kafka::producer::retries             # retries, retry.backoff.ms, delivery.timeout.ms — retry storm risk
topic::kafka::producer::idempotent          # enable.idempotence=true: exactly-once per partition, sequence numbers
topic::kafka::producer::transactions        # initTransactions, beginTransaction, commitTransaction, abortTransaction
topic::kafka::producer::batching            # batch.size, linger.ms — buffering records for throughput
topic::kafka::producer::compression         # compression.type: none, gzip, snappy, lz4, zstd — throughput vs CPU
topic::kafka::producer::buffer              # buffer.memory, max.block.ms — producer buffer, backpressure
topic::kafka::producer::ordering            # ordering guarantee: within a partition, key-based routing required
topic::kafka::producer::record-headers      # ProducerRecord headers: tracing context, metadata propagation
```

---

## Consumers and Consumer Groups

```
topic::kafka::consumer::basics              # KafkaConsumer, subscribe(), poll() loop, ConsumerRecord
topic::kafka::consumer::deserialization     # key.deserializer, value.deserializer matching producer serializers
topic::kafka::consumer::groups              # consumer group: group.id, each partition consumed by one member
topic::kafka::consumer::rebalance           # rebalance: partition reassignment on join/leave/crash, stop-the-world
topic::kafka::consumer::rebalance::protocol # eager vs cooperative-sticky (CooperativeStickyAssignor) rebalance
topic::kafka::consumer::partition-assign    # partition assignors: RangeAssignor, RoundRobinAssignor, StickyAssignor
topic::kafka::consumer::offsets             # offset management: auto-commit vs manual commitSync/commitAsync
topic::kafka::consumer::offsets::storage    # __consumer_offsets topic: internal, compacted, committed offsets
topic::kafka::consumer::offsets::reset      # auto.offset.reset: earliest, latest, none — on missing offset
topic::kafka::consumer::seek                # seek(partition, offset), seekToBeginning, seekToEnd — replay
topic::kafka::consumer::fetch               # fetch.min.bytes, fetch.max.wait.ms, max.poll.records — throughput tuning
topic::kafka::consumer::poll-timeout        # max.poll.interval.ms: heartbeat vs poll separation, session.timeout.ms
topic::kafka::consumer::exactly-once        # read-process-commit pattern, transactional producer + consumer
topic::kafka::consumer::independent         # consumers outside a group: assign() directly to partitions
```

---

## Broker and Cluster

```
topic::kafka::broker::controller            # controller: elected broker, handles partition leadership, ISR changes
topic::kafka::broker::kraft-controller      # KRaft: controller quorum, active vs standby controllers
topic::kafka::broker::leader-follower       # leader: serves reads and writes; follower: replicates from leader
topic::kafka::broker::isr                   # ISR (In-Sync Replicas): caught-up replicas, shrinks on lag
topic::kafka::broker::config                # broker configs: log.dirs, num.io.threads, num.network.threads
topic::kafka::broker::quotas                # producer/consumer quotas: bytes/sec per client, throttling
```

---

## Replication and Durability

```
topic::kafka::replication::basics           # replication: each partition has one leader and N-1 follower replicas
topic::kafka::replication::isr              # ISR: replica.lag.time.max.ms controls ISR membership
topic::kafka::replication::acks-isr         # acks=all + min.insync.replicas: minimum ISR before ack, NOT all replicas
topic::kafka::replication::unclean-leader   # unclean.leader.election.enable: availability vs durability tradeoff
topic::kafka::replication::preferred-leader # preferred leader election: restoring original leader after recovery
topic::kafka::replication::data-loss        # when data loss happens: acks=1 + leader crash before follower sync
```

---

## Storage and Log Internals

```
topic::kafka::storage::segment              # log segment: segment.bytes, segment.ms — rolling segment files
topic::kafka::storage::index               # offset index (.index) and timestamp index (.timeindex) per segment
topic::kafka::storage::retention-cleanup    # retention: LogCleaner thread, DeletionRetentionStrategy
topic::kafka::storage::compaction-internals # compaction: dirty ratio, cleaner threads, in-progress marker
topic::kafka::storage::tiered              # tiered storage (Kafka 3.6+): offload old segments to object storage
topic::kafka::storage::page-cache          # OS page cache: Kafka avoids in-process cache, relies on kernel
topic::kafka::storage::zero-copy           # sendfile() zero-copy: data path from page cache to network socket
```

---

## Kafka Streams

```
topic::kafka::streams::concepts             # Kafka Streams: client library, stream processing without separate cluster
topic::kafka::streams::topology            # StreamsBuilder, topology: sources, processors, sinks
topic::kafka::streams::kstream             # KStream: unbounded stream of records, stateless and stateful ops
topic::kafka::streams::ktable              # KTable: changelog stream, materialized view of latest value per key
topic::kafka::streams::globalktable        # GlobalKTable: fully replicated on every instance, used for lookups
topic::kafka::streams::operations          # map, filter, flatMap, peek, groupBy, aggregate, reduce, count
topic::kafka::streams::joins               # stream-stream, stream-table, table-table joins, windowed joins
topic::kafka::streams::windowing           # tumbling, hopping, sliding, session windows — semantics and use cases
topic::kafka::streams::state-stores        # RocksDB-backed state stores, changelog topic, fault tolerance
topic::kafka::streams::interactive-queries # queryable state store: expose local state via REST
topic::kafka::streams::processing-time     # event time vs processing time, timestamp extractor, late arrivals
topic::kafka::streams::exactly-once        # exactly-once semantics (EOS): processing.guarantee=exactly_once_v2
topic::kafka::streams::testing             # TopologyTestDriver: unit testing topologies without a real broker
```

---

## Kafka Connect

```
topic::kafka::connect::concepts             # Connect: scalable, fault-tolerant data integration framework
topic::kafka::connect::modes                # standalone vs distributed mode: single process vs cluster
topic::kafka::connect::source              # source connector: external system → Kafka topic
topic::kafka::connect::sink                # sink connector: Kafka topic → external system
topic::kafka::connect::config              # connector config: tasks.max, topics, key/value converter
topic::kafka::connect::converters          # converters: JsonConverter, AvroConverter, ProtobufConverter
topic::kafka::connect::transforms          # Single Message Transforms (SMTs): routing, masking, timestamp
topic::kafka::connect::error-handling      # error tolerance, dead letter queue (DLQ) config
topic::kafka::connect::rest-api            # Connect REST API: deploy, pause, resume, status, restart connectors
topic::kafka::connect::popular-connectors  # Debezium (CDC), JDBC source/sink, S3 sink, Elasticsearch sink
```

---

## Schema Registry

```
topic::kafka::schema::concepts             # Schema Registry: centralized schema store, schema evolution
topic::kafka::schema::avro                 # Avro: binary format, schema embedded as ID reference in message
topic::kafka::schema::compatibility        # compatibility modes: BACKWARD, FORWARD, FULL, NONE — semantics
topic::kafka::schema::compatibility::rules # what each allows: adding/removing fields, changing types
topic::kafka::schema::subjects            # subject naming: TopicNameStrategy, RecordNameStrategy, TopicRecordNameStrategy
topic::kafka::schema::evolution            # schema evolution: adding optional fields with defaults (BACKWARD safe)
topic::kafka::schema::protobuf-json        # Protobuf and JSON Schema support in addition to Avro
```

---

## Security

```
topic::kafka::security::auth               # authentication protocols: PLAINTEXT (dev only), SSL, SASL
topic::kafka::security::sasl               # SASL mechanisms: PLAIN, SCRAM-SHA-256/512, GSSAPI (Kerberos), OAUTHBEARER
topic::kafka::security::ssl                # TLS encryption: keystore, truststore, inter-broker TLS
topic::kafka::security::acl               # ACLs: kafka-acls.sh, principal, resource, operation, ALLOW/DENY
topic::kafka::security::rbac              # RBAC (Confluent): role bindings, cluster-level vs resource-level roles
```

---

## Operations and Monitoring

```
topic::kafka::ops::cli                      # kafka-topics.sh, kafka-console-producer/consumer, kafka-consumer-groups.sh
topic::kafka::ops::consumer-lag             # consumer group lag: kafka-consumer-groups.sh --describe, LAG column
topic::kafka::ops::metrics                  # JMX metrics: UnderReplicatedPartitions, ISRShrinkRate, ConsumerLag
topic::kafka::ops::prometheus               # Prometheus JMX exporter, kafka-exporter, key dashboards in Grafana
topic::kafka::ops::log-dirs                 # kafka-log-dirs.sh: disk usage per partition, size-based rebalancing
topic::kafka::ops::reassignment             # kafka-reassign-partitions.sh: move partitions, throttle replication traffic
topic::kafka::ops::mirror-maker            # MirrorMaker 2: cross-cluster replication, offset translation
topic::kafka::ops::upgrade                 # rolling upgrade procedure: broker by broker, protocol version bump
topic::kafka::ops::retention-mgmt          # modifying retention at runtime: kafka-configs.sh --alter
```

---

## Kafka Ecosystem and Comparisons

```
topic::kafka::ecosystem::ksqldb            # ksqlDB: SQL over Kafka Streams, persistent queries, pull vs push queries
topic::kafka::ecosystem::confluent         # Confluent Platform: Schema Registry, Control Center, Connectors, Tiered Storage
topic::kafka::ecosystem::vs-rabbitmq       # Kafka vs RabbitMQ: log vs queue, retention, ordering, throughput
topic::kafka::ecosystem::vs-kinesis        # Kafka vs Kinesis: open source vs managed, shard vs partition model
topic::kafka::ecosystem::vs-pulsar         # Kafka vs Pulsar: architecture differences, multi-tenancy, geo-replication
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Kafka

Kafka decks are heavily `bloom::remember` (what does acks=all mean) and rarely
reach `bloom::apply` (design the producer config for exactly-once transactional
writes) or `bloom::analyze` (consumer lag is growing despite healthy brokers —
walk through the diagnosis). The delivery semantics and replication durability
areas are where shallow knowledge is most dangerous.

| Level               | Example card type                                                                                                                 |
|---------------------|-----------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What does `auto.offset.reset=earliest` do when a consumer group has no committed offset?                                          |
| `bloom::understand` | Why does `acks=all` not guarantee zero data loss unless `min.insync.replicas` is also configured correctly?                       |
| `bloom::apply`      | Configure a producer for idempotent exactly-once delivery to a single topic, listing every required property                      |
| `bloom::analyze`    | Consumer lag on partition 3 is growing while other partitions are caught up. List the possible causes and how to investigate each |
| `bloom::evaluate`   | Should this use case use a KStream or a KTable? The requirement is to count events per user in the last 1 hour                    |
