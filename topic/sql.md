# SQL and Relational Database Theory Tag Taxonomy

Tag taxonomy for SQL and relational database internals, following the
`topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::sql` — all relational database and SQL knowledge lives under
this single root. Search with `tag:topic::sql*` to find every card in the
ecosystem.

**Scope:** This file deliberately covers *theory and internals* as well as the
SQL language — B-tree structures, index internals, query execution plans, and
relational algebra belong here just as much as SELECT syntax. The goal is deep
understanding, not surface-level syntax memorization. PostgreSQL is covered in depth, from its internals
(`postgres::*` in PostgreSQL Specifics) to running a server (PostgreSQL Administration: setup, configuration,
authentication, backup, recovery, failover, upgrades); MySQL and MariaDB get the facts where they differ
(`mysql::*`). Generic SQL stays in the language areas, and a fact true of one engine only goes to that engine's
area or names the engine in its comment. Database privileges and row-level security live in `access::*`. Schema
design covers transactional (OLTP) and analytical (dimensional) modeling, and sharding as a design choice.

**Version:** Language tags follow the SQL standard, ISO/IEC 9075:2023 (SQL:2023), and stay dialect-neutral unless
a comment names an engine. Engine facts target PostgreSQL 19 (19.0, released 2026-11-19), MySQL 9.7 LTS (8.4 LTS
still supported), and MariaDB 12.3 LTS; a comment names the release that introduced a recent feature. Checked
2026-12-14 against the PostgreSQL 18 and 19 release notes, the MySQL 9.7 LTS announcement, and the MariaDB 12.3
LTS release notes.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. Fourth-level tags exist under
`query::joins`, `advanced::window`, `indexes::btree`, `indexes::composite`, `execution::joins`, and
`procs::triggers`; a new fourth level goes only under those, or under a subtree that holds 10+ cards.

**Related files:**

- `jakarta.md` — `topic::jakarta::persistence::*` ORM layer that generates SQL; entity mapping, JPQL, caching
- `sqlalchemy.md` — `topic::sqlalchemy::*` owns the Python toolkit (Engine, pooling, Session, ORM loading) and how
  an Alembic migration is written and sequenced (`alembic::tx::*`, `alembic::zero::*`); this file owns what the SQL
  does: isolation semantics, index internals, and what a DDL statement locks and rewrites (`ddl::online-changes`)
- `python.md` — `topic::python::db::*` owns DB-API 2.0, paramstyles, the drivers (psycopg, PyMySQL), and SQL-to-Python
  type mapping; this file owns the SQL they send and how the database runs it
- `java.md` — `topic::java::jdbc::*` owns the JDBC API (Connection, PreparedStatement, ResultSet); this file owns
  the SQL and the database's behavior
- `spring.md` — `topic::spring::tx::*` owns `@Transactional`, propagation, and Spring's `Isolation` enum; this file
  owns what each isolation level permits (`tx::isolation-levels`, `tx::anomalies`)
- `security.md` — `topic::security::app-attack::sql-injection` owns SQL injection as an attack and its defenses; this
  file keeps database privileges and row-level security (`access::*`) and safe dynamic SQL (`procs::dynamic-sql`)
- `aws.md` — `topic::aws::rds::*` owns RDS and Aurora as managed services (Multi-AZ, read replicas, RDS Proxy,
  Performance Insights); this file owns PostgreSQL and MySQL replication, pooling, and tuning themselves
- `fastapi.md` — `topic::fastapi::db::*` owns the request-scoped session and the connection count across workers;
  this file owns the queries and the database behind them
- `observability.md` — `topic::obs::prometheus::exporters::postgres` owns postgres_exporter and its metrics; this
  file owns the `pg_stat_*` views they are read from (`postgres::stat-views`)

---

## Table of Contents

- [Relational Theory](#relational-theory)
- [SQL Language — DDL](#sql-language--ddl)
- [SQL Language — DML](#sql-language--dml)
- [SQL Language — Queries](#sql-language--queries)
- [SQL Language — Advanced Queries](#sql-language--advanced-queries)
- [Indexes](#indexes)
- [Query Execution and Optimizer](#query-execution-and-optimizer)
- [Transactions and Concurrency](#transactions-and-concurrency)
- [Constraints and Integrity](#constraints-and-integrity)
- [Schema Design](#schema-design)
- [Stored Procedures and Functions](#stored-procedures-and-functions)
- [Access Control](#access-control)
- [PostgreSQL Specifics](#postgresql-specifics)
- [PostgreSQL Administration](#postgresql-administration)
- [MySQL / MariaDB Specifics](#mysql--mariadb-specifics)
- [Bloom's Guidance](#blooms-guidance)

---

## Relational Theory

```
topic::sql::theory::relational-model   # Codd's relational model, relation, tuple, attribute, domain; where SQL departs from it (bags with duplicates, NULL, column order)
topic::sql::theory::keys               # superkey, candidate key, primary key, alternate key, foreign key
topic::sql::theory::functional-deps    # functional dependency X → Y, Armstrong's axioms, closure of attributes
topic::sql::theory::normalization      # normalization goal: eliminate redundancy and update anomalies
topic::sql::theory::1nf                # 1NF: atomic values, no repeating groups, each row unique
topic::sql::theory::2nf                # 2NF: 1NF + no partial dependency on a composite PK
topic::sql::theory::3nf                # 3NF: 2NF + no transitive dependency (non-key → non-key)
topic::sql::theory::bcnf               # Boyce-Codd NF: every determinant is a candidate key
topic::sql::theory::4nf                # 4NF: no multi-valued dependencies
topic::sql::theory::5nf                # 5NF / PJNF: join dependencies
topic::sql::theory::denormalization    # intentional denormalization: read performance vs write complexity
topic::sql::theory::relational-algebra # selection σ, projection π, join ⋈, union ∪, difference −, Cartesian ×
topic::sql::theory::null               # three-valued logic (TRUE/FALSE/UNKNOWN), NULL propagation in expressions
topic::sql::theory::acid               # Atomicity, Consistency, Isolation, Durability — definitions and guarantees
topic::sql::theory::sql-standard       # ISO/IEC 9075 editions: SQL-92 baseline, 1999 recursive CTE and triggers, 2003 window functions and MERGE, 2011 temporal, 2016 JSON, 2023 SQL/PGQ; conformance vs dialect
topic::sql::theory::row-vs-column      # row store (OLTP: PostgreSQL heap, InnoDB) vs column store (OLAP: compression, vectorized scans, reading only the columns used)
```

---

## SQL Language — DDL

```
topic::sql::ddl::create-table          # CREATE TABLE, column definitions, inline constraints, CREATE TABLE AS, temporary tables
topic::sql::ddl::alter-table           # ALTER TABLE: ADD/DROP/MODIFY/RENAME COLUMN, ADD CONSTRAINT
topic::sql::ddl::drop                  # DROP TABLE, DROP INDEX, CASCADE vs RESTRICT
topic::sql::ddl::sequences             # CREATE SEQUENCE, NEXTVAL, CURRVAL, cycle, increment, cache, gaps after rollback
topic::sql::ddl::identity-columns      # GENERATED ALWAYS / BY DEFAULT AS IDENTITY (standard) vs SERIAL (PostgreSQL) vs AUTO_INCREMENT (MySQL); OVERRIDING SYSTEM VALUE
topic::sql::ddl::generated-columns     # GENERATED ALWAYS AS (expr) VIRTUAL vs STORED — VIRTUAL computed on read and the default since PostgreSQL 18
topic::sql::ddl::views                 # CREATE VIEW, updatable views, WITH CHECK OPTION
topic::sql::ddl::materialized-views    # CREATE MATERIALIZED VIEW, REFRESH MATERIALIZED VIEW (PostgreSQL)
topic::sql::ddl::schemas               # CREATE SCHEMA, search_path, schema namespacing
topic::sql::ddl::online-changes        # what a DDL statement locks and rewrites: ACCESS EXCLUSIVE and the lock queue behind it, table rewrites, fast ADD COLUMN default (PostgreSQL 11+), CREATE INDEX CONCURRENTLY, MySQL ALGORITHM=INSTANT/INPLACE
```

---

## SQL Language — DML

```
topic::sql::dml::insert                # INSERT INTO, multi-row insert, INSERT ... SELECT
topic::sql::dml::upsert                # INSERT ... ON CONFLICT DO UPDATE / DO NOTHING / DO SELECT (PostgreSQL 19), MERGE (PostgreSQL 15+), ON DUPLICATE KEY UPDATE (MySQL)
topic::sql::dml::update                # UPDATE ... SET, WHERE clause, correlated update, UPDATE ... FROM (PostgreSQL)
topic::sql::dml::delete                # DELETE FROM, WHERE, correlated delete, DELETE ... USING (PostgreSQL)
topic::sql::dml::truncate              # TRUNCATE vs DELETE: no WHERE, no row triggers; PostgreSQL: transactional, keeps sequences unless RESTART IDENTITY; MySQL: DDL with implicit commit, resets AUTO_INCREMENT
topic::sql::dml::returning             # RETURNING (PostgreSQL: OLD and NEW since 18, MERGE ... RETURNING since 17; MariaDB), OUTPUT clause (SQL Server)
topic::sql::dml::bulk-load             # COPY FROM/TO (server files) vs psql \copy (client files), COPY ON_ERROR, batched multi-row INSERT, LOAD DATA INFILE (MySQL)
```

---

## SQL Language — Queries

```
topic::sql::query::select              # SELECT list, *, column aliases, DISTINCT, FROM
topic::sql::query::logical-order       # logical processing order: FROM → WHERE → GROUP BY → HAVING → window functions → SELECT → DISTINCT → ORDER BY → LIMIT; why a SELECT alias fails in WHERE
topic::sql::query::where               # WHERE predicates, AND/OR/NOT, operator precedence
topic::sql::query::joins               # INNER JOIN, LEFT/RIGHT/FULL OUTER JOIN, CROSS JOIN, self join
topic::sql::query::joins::lateral      # LATERAL join (PostgreSQL), CROSS APPLY (SQL Server)
topic::sql::query::aggregation         # GROUP BY, HAVING, COUNT/SUM/AVG/MIN/MAX, COUNT(*) vs COUNT(col), aggregate FILTER (WHERE ...), string_agg, array_agg
topic::sql::query::grouping-sets       # GROUP BY ROLLUP, CUBE, GROUPING SETS — subtotals in one query; GROUPING() tells a subtotal NULL from a data NULL
topic::sql::query::order-limit         # ORDER BY, NULLS FIRST/LAST, LIMIT/OFFSET, FETCH FIRST ... WITH TIES
topic::sql::query::pagination          # OFFSET pagination reads and discards the skipped rows; keyset (seek) pagination WHERE (created_at, id) > (...) with a matching index
topic::sql::query::subqueries          # correlated vs uncorrelated subqueries, EXISTS, IN vs JOIN tradeoff, anti-join: NOT EXISTS vs NOT IN (one NULL returns no rows)
topic::sql::query::set-operations      # UNION, UNION ALL, INTERSECT, EXCEPT — distinct vs all semantics
topic::sql::query::null-handling       # IS NULL, IS NOT NULL, IS DISTINCT FROM, COALESCE, NULLIF, NVL
topic::sql::query::case                # CASE WHEN simple and searched, CASE inside aggregates and ORDER BY, GREATEST/LEAST
topic::sql::query::string-functions    # CONCAT and ||, LIKE (% and _), ILIKE, TRIM, UPPER/LOWER, SUBSTRING, POSITION, SIMILAR TO, ~, regexp_replace
topic::sql::query::date-functions      # DATE_TRUNC, EXTRACT, AGE, interval arithmetic, time zones, AT TIME ZONE, generate_series over dates
topic::sql::query::casting             # CAST, :: (PostgreSQL), implicit vs explicit conversion
```

---

## SQL Language — Advanced Queries

```
topic::sql::advanced::cte              # WITH clause (CTE), readability, scope, non-recursive CTE; inlined since PostgreSQL 12 unless MATERIALIZED
topic::sql::advanced::recursive-cte    # recursive CTE: anchor + recursive member, UNION ALL, termination
topic::sql::advanced::window-functions # OVER(), PARTITION BY, ORDER BY in window, named WINDOW clause; rows kept, unlike GROUP BY
topic::sql::advanced::window::ranking  # ROW_NUMBER, RANK, DENSE_RANK, NTILE — differences and use cases
topic::sql::advanced::window::agg      # SUM/AVG/COUNT as window functions, running total, moving average
topic::sql::advanced::window::offset   # LAG, LEAD, FIRST_VALUE, LAST_VALUE, NTH_VALUE, IGNORE NULLS / RESPECT NULLS (PostgreSQL 19)
topic::sql::advanced::window::frames   # frame clause: ROWS vs RANGE vs GROUPS, BETWEEN ... PRECEDING AND ... FOLLOWING, EXCLUDE; the default frame ends at the current row (the LAST_VALUE trap)
topic::sql::advanced::top-n-per-group  # top-N per group: ROW_NUMBER() in a subquery, DISTINCT ON (PostgreSQL), LATERAL ... LIMIT — which one an index serves
topic::sql::advanced::gaps-and-islands # gaps and islands: consecutive runs by the difference of two ROW_NUMBERs or by LAG, missing values by generate_series and an anti-join
topic::sql::advanced::ordered-set-agg  # ordered-set aggregates: percentile_cont vs percentile_disc, mode() WITHIN GROUP (ORDER BY ...), the median
topic::sql::advanced::pivot            # PIVOT / crosstab, conditional aggregation as portable alternative
topic::sql::advanced::json             # standard SQL/JSON: JSON_VALUE, JSON_QUERY, JSON_EXISTS, JSON_TABLE (PostgreSQL 17), IS JSON, JSON_OBJECT, JSON_ARRAYAGG, jsonpath
topic::sql::advanced::full-text        # full-text search: tsvector, tsquery, to_tsquery vs websearch_to_tsquery, @@, ts_rank, text search configurations (PostgreSQL)
topic::sql::advanced::lateral-join     # LATERAL uses: a set-returning function per row (unnest, jsonb_array_elements), a correlated subquery returning several columns
```

---

## Indexes

```
topic::sql::indexes::concepts          # index purpose: avoid full table scan, trade read speed for write cost
topic::sql::indexes::sargability       # sargable predicates: a function or implicit cast on the column, a leading wildcard, or a mismatched collation stops index use
topic::sql::indexes::btree             # B-tree structure: height, branching factor, leaf pages, sibling links
topic::sql::indexes::btree::ops        # B-tree supports: =, <, >, BETWEEN, LIKE 'prefix%' (C collation or text_pattern_ops), ORDER BY
topic::sql::indexes::btree::internals  # page splits, fill factor, page size, WAL on split (PostgreSQL)
topic::sql::indexes::btree::skip-scan  # skip scan: a multicolumn B-tree used without the leading column, cheap when it has few distinct values (PostgreSQL 18, MySQL 8.0.13+)
topic::sql::indexes::hash              # hash index: O(1) equality only, not ordered, no range scan
topic::sql::indexes::bitmap            # bitmap index (Oracle; PostgreSQL has none and builds bitmaps at run time): low-cardinality columns, bitmap AND/OR, OLAP
topic::sql::indexes::gin               # GIN (inverted index): arrays, JSONB, full-text — PostgreSQL
topic::sql::indexes::gist              # GiST: geometric types, range types, PostGIS — PostgreSQL
topic::sql::indexes::brin              # BRIN (Block Range INdex): huge tables with natural sort (timestamps)
topic::sql::indexes::composite         # multi-column index, column order rule, leftmost prefix rule and where skip scan relaxes it
topic::sql::indexes::composite::selectivity # high-selectivity column first vs query pattern — when they conflict
topic::sql::indexes::covering          # covering index (index-only scan), INCLUDE columns (PostgreSQL 11+)
topic::sql::indexes::partial           # partial index: CREATE INDEX ... WHERE, smaller size, used only by queries whose WHERE implies the predicate
topic::sql::indexes::expression        # expression / functional index: lower(email), date_trunc('month', ...)
topic::sql::indexes::unique            # UNIQUE index, NULLs in unique indexes (dialect differences), NULLS NOT DISTINCT (PostgreSQL 15)
topic::sql::indexes::clustered         # clustered index (SQL Server / MySQL InnoDB PK), heap-organized tables
topic::sql::indexes::bloat             # index bloat: dead entries and half-empty pages after updates and deletes, measuring it (pgstattuple)
topic::sql::indexes::maintenance       # REINDEX (CONCURRENTLY), ANALYZE, fill_factor tuning, unused and duplicate indexes (pg_stat_user_indexes)
```

---

## Query Execution and Optimizer

```
topic::sql::execution::plan            # EXPLAIN, EXPLAIN ANALYZE, BUFFERS (on by default with ANALYZE since PostgreSQL 18) — reading the plan tree, estimated vs actual rows
topic::sql::execution::nodes           # Seq Scan, Index Scan, Index Only Scan, Bitmap Heap Scan, cost model
topic::sql::execution::joins::algos    # nested loop, hash join, merge join — when the planner chooses each
topic::sql::execution::statistics      # table statistics: pg_statistic, n_distinct, histogram, correlation, CREATE STATISTICS for correlated columns
topic::sql::execution::planner-hints   # pg_hint_plan extension and pg_plan_advice module (PostgreSQL 19), USE INDEX (MySQL), optimizer hints
topic::sql::execution::cost-model      # seq_page_cost, random_page_cost, cpu_tuple_cost — planner knobs
topic::sql::execution::parameterised   # prepared statements, plan caching, parameter sniffing problem
topic::sql::execution::parallel        # parallel query: max_parallel_workers, gather node, when used
topic::sql::execution::partitioning    # partitioned queries: partition pruning at plan and run time, constraint exclusion, partition-wise joins
topic::sql::execution::slow-queries    # finding slow queries: pg_stat_statements, auto_explain, log_min_duration_statement; MySQL slow query log, performance_schema
```

---

## Transactions and Concurrency

```
topic::sql::tx::isolation-levels       # READ UNCOMMITTED, READ COMMITTED, REPEATABLE READ, SERIALIZABLE
topic::sql::tx::anomalies              # dirty read, non-repeatable read, phantom read, lost update, read skew, write skew, serialization anomaly
topic::sql::tx::mvcc                   # MVCC: row versions and snapshots, readers never block writers; PostgreSQL keeps old versions in the heap, InnoDB and Oracle in undo
topic::sql::tx::locking                # row-level vs table locks, advisory locks (pg_advisory_lock), lock escalation (SQL Server)
topic::sql::tx::row-locks              # SELECT ... FOR UPDATE / FOR NO KEY UPDATE / FOR SHARE / FOR KEY SHARE, NOWAIT, SKIP LOCKED (a work queue)
topic::sql::tx::optimistic-locking     # optimistic locking: version column, UPDATE ... WHERE id = ? AND version = ?, zero rows updated = conflict; vs pessimistic FOR UPDATE
topic::sql::tx::deadlock               # deadlock detection, victim selection, lock ordering prevention
topic::sql::tx::timeouts               # statement_timeout, lock_timeout, idle_in_transaction_session_timeout, transaction_timeout (PostgreSQL 17), innodb_lock_wait_timeout
topic::sql::tx::savepoint              # SAVEPOINT, ROLLBACK TO SAVEPOINT, nested transaction simulation
topic::sql::tx::two-phase-commit       # 2PC: PREPARE TRANSACTION, distributed transactions, XA protocol
topic::sql::tx::postgres-isolation     # PostgreSQL: READ COMMITTED (default), READ UNCOMMITTED acts as READ COMMITTED, REPEATABLE READ is snapshot isolation, SERIALIZABLE uses SSI and can fail with serialization errors
```

---

## Constraints and Integrity

```
topic::sql::constraints::pk            # PRIMARY KEY: unique + not null, one per table; physical row order only in clustered engines (InnoDB, SQL Server), not in a PostgreSQL heap
topic::sql::constraints::fk            # FOREIGN KEY, ON DELETE CASCADE/SET NULL/RESTRICT/NO ACTION
topic::sql::constraints::unique        # UNIQUE constraint vs UNIQUE index: deferrable, usable as an ON CONFLICT target; partial unique (PostgreSQL)
topic::sql::constraints::check         # CHECK constraint, row-level validation, cannot see other rows or tables
topic::sql::constraints::not-null      # NOT NULL, application vs DB enforcement, default values
topic::sql::constraints::deferrable    # DEFERRABLE INITIALLY DEFERRED vs IMMEDIATE, SET CONSTRAINTS; in PostgreSQL only UNIQUE, PRIMARY KEY, EXCLUDE, and FOREIGN KEY can defer
topic::sql::constraints::exclusion     # EXCLUDE USING (PostgreSQL) — no overlapping ranges/intervals
topic::sql::constraints::temporal      # temporal constraints (SQL:2011 application time): PRIMARY KEY / UNIQUE ... WITHOUT OVERLAPS, FOREIGN KEY ... PERIOD (PostgreSQL 18)
topic::sql::constraints::validation    # ADD CONSTRAINT ... NOT VALID then VALIDATE CONSTRAINT, NOT VALID NOT NULL and NOT ENFORCED CHECK / FOREIGN KEY (PostgreSQL 18)
```

---

## Schema Design

```
topic::sql::design::data-types         # choosing types: int vs bigint, varchar vs text, numeric vs float for money, timestamp vs timestamptz, enum vs lookup table
topic::sql::design::surrogate-vs-natural # surrogate (sequential/UUID) vs natural PK tradeoffs
topic::sql::design::uuid               # UUID as PK: random UUIDv4 index fragmentation vs time-ordered UUIDv7 (uuidv7() in PostgreSQL 18) or ULID
topic::sql::design::soft-delete        # deleted_at pattern, partial index on active rows, implications
topic::sql::design::audit-tables       # audit/history tables, trigger-based, CDC-based, append-only log, system-versioned tables (MariaDB)
topic::sql::design::partitioning       # choosing a partitioning scheme: range by date, list by tenant, hash; partition key in the PK, retention by DETACH PARTITION
topic::sql::design::erd                # entity-relationship diagram: entities, attributes, cardinality notation
topic::sql::design::anti-patterns      # EAV (entity-attribute-value), polymorphic FK, SELECT *, implicit casts
topic::sql::design::hierarchies        # trees in SQL: adjacency list + recursive CTE, materialized path (ltree), nested sets, closure table — read vs write cost
topic::sql::design::multi-tenancy      # shared tables with tenant_id (+ row-level security) vs schema per tenant vs database per tenant — isolation, migrations, noisy neighbours
topic::sql::design::sharding           # sharding: rows split across servers by a shard key, cross-shard joins and transactions, resharding, Citus; vs partitioning and read replicas
topic::sql::design::dimensional        # dimensional modeling: star vs snowflake schema, fact vs dimension tables, grain, slowly changing dimensions (SCD type 1, 2, 3)
```

---

## Stored Procedures and Functions

```
topic::sql::procs::functions           # CREATE FUNCTION, volatility (IMMUTABLE/STABLE/VOLATILE), RETURNS
topic::sql::procs::procedures          # CREATE PROCEDURE (SQL/PSM; PostgreSQL 11+), CALL, COMMIT and ROLLBACK inside a procedure, vs functions
topic::sql::procs::plpgsql             # PL/pgSQL: DECLARE, BEGIN/EXCEPTION/END, IF, LOOP, RETURN QUERY
topic::sql::procs::dynamic-sql         # dynamic SQL: EXECUTE format('%I', '%L') ... USING in PL/pgSQL, quote_ident, PREPARE/EXECUTE (MySQL) — identifiers vs values
topic::sql::procs::cursors             # cursors: DECLARE ... CURSOR, FETCH, MOVE, WITH HOLD, refcursor in PL/pgSQL — streaming a large result
topic::sql::procs::triggers            # BEFORE/AFTER triggers, FOR EACH ROW/STATEMENT, NEW/OLD records
topic::sql::procs::triggers::pitfalls  # trigger ordering, cascading, performance cost, audit pattern
```

---

## Access Control

```
topic::sql::access::roles              # CREATE ROLE vs CREATE USER (LOGIN), membership and INHERIT, SET ROLE, superuser, predefined roles (pg_read_all_data, pg_monitor)
topic::sql::access::grants             # GRANT/REVOKE on tables, columns, schemas, sequences, functions; WITH GRANT OPTION, PUBLIC, the owner's rights, \dp
topic::sql::access::default-privileges # ALTER DEFAULT PRIVILEGES for future objects, schema USAGE vs CREATE, CREATE on schema public revoked from PUBLIC (PostgreSQL 15)
topic::sql::access::row-level-security # ENABLE / FORCE ROW LEVEL SECURITY, CREATE POLICY ... USING vs WITH CHECK, permissive vs restrictive policies, BYPASSRLS
topic::sql::access::security-definer   # SECURITY DEFINER functions and a fixed search_path against hijacking; views run as their owner unless security_invoker (PostgreSQL 15)
```

---

## PostgreSQL Specifics

```
topic::sql::postgres::architecture     # process model, shared buffers, WAL, bgwriter, autovacuum daemons, asynchronous I/O (io_method, PostgreSQL 18)
topic::sql::postgres::vacuum           # VACUUM, AUTOVACUUM, dead tuple bloat, visibility map; VACUUM FULL and CLUSTER vs REPACK (CONCURRENTLY) (PostgreSQL 19)
topic::sql::postgres::wraparound       # transaction ID wraparound: 32-bit XIDs, freezing, autovacuum_freeze_max_age, anti-wraparound vacuum, the server refusing writes
topic::sql::postgres::hot-updates      # HOT (heap-only tuple) updates: no index change when no indexed column changes and the page has room — fillfactor
topic::sql::postgres::toast            # TOAST: values over about 2 kB compressed and stored out of line, PLAIN/EXTENDED/EXTERNAL/MAIN, lz4 default (PostgreSQL 19)
topic::sql::postgres::wal              # WAL: write-ahead log, fsync, wal_level, pg_wal, checkpoints, crash recovery
topic::sql::postgres::replication      # streaming replication, WAL sender/receiver, hot standby, synchronous vs asynchronous, logical replication (publications, subscriptions)
topic::sql::postgres::jsonb            # jsonb vs json, GIN indexing, operators: ->, ->>, #>, @>, ?, jsonb_set
topic::sql::postgres::arrays           # array type, array operators, unnest(), GIN index on arrays
topic::sql::postgres::ctid             # ctid (physical row location), heap page structure
topic::sql::postgres::extensions       # pg_stat_statements, pgcrypto, PostGIS, pg_partman, uuid-ossp
topic::sql::postgres::lock-types       # ACCESS SHARE, ROW EXCLUSIVE, SHARE ROW EXCLUSIVE, ACCESS EXCLUSIVE
topic::sql::postgres::connections      # max_connections, connection pooling (PgBouncer), connection overhead
topic::sql::postgres::psql             # psql: \l, \dt, \d+, \di, \df, \x, \timing, \e, \i, \set ON_ERROR_STOP on, .psqlrc
topic::sql::postgres::stat-views       # pg_stat_activity (state, wait_event, idle in transaction), pg_locks, pg_blocking_pids(), pg_stat_user_tables, pg_stat_io, pg_stat_lock (19)
```

---

## PostgreSQL Administration

```
topic::sql::postgres::cluster-setup    # a cluster: initdb, the data directory (PGDATA), pg_ctl start/stop/reload and shutdown modes, template0 and template1
topic::sql::postgres::config           # postgresql.conf, ALTER SYSTEM, pg_settings context (reload vs restart), shared_buffers, work_mem per sort/hash node, effective_cache_size, logging
topic::sql::postgres::pg-hba           # pg_hba.conf: type, database, user, address, method, first match wins; scram-sha-256, peer, cert, trust; md5 deprecated (18), OAuth (18)
topic::sql::postgres::tablespaces      # CREATE TABLESPACE, default_tablespace, temp_tablespaces, ALTER TABLE ... SET TABLESPACE and its lock
topic::sql::postgres::catalogs         # system catalogs vs information_schema: pg_class, pg_namespace, pg_attribute, pg_index, pg_roles, OIDs, regclass
topic::sql::postgres::backup           # pg_dump formats (plain, custom, directory, tar), pg_dumpall for roles and globals, pg_restore -j and --list; pg_basebackup
topic::sql::postgres::pitr             # point-in-time recovery: WAL archiving (archive_command, archive_library), base backup, restore_command, recovery_target_time, recovery.signal
topic::sql::postgres::failover         # standby promotion: standby.signal, pg_promote(), synchronous_standby_names, pg_rewind, timelines, WAIT for read-your-writes (19), Patroni
topic::sql::postgres::replication-slots # physical vs logical slots, WAL kept for a lagging slot, max_slot_wal_keep_size, logical decoding (pgoutput), change data capture
topic::sql::postgres::upgrade          # major upgrade: pg_upgrade (--check, --link, statistics kept since 18), dump and restore, logical replication; minor release = restart
```

---

## MySQL / MariaDB Specifics

```
topic::sql::mysql::innodb              # InnoDB: clustered PK index, buffer pool, redo/undo logs, row formats
topic::sql::mysql::isolation           # default REPEATABLE READ, gap locks, next-key locks, phantom prevention
topic::sql::mysql::replication         # binlog-based replication, GTID, semi-sync, Group Replication
topic::sql::mysql::explain             # EXPLAIN FORMAT=JSON, EXPLAIN ANALYZE, type column (ALL/index/range/ref/eq_ref/const)
topic::sql::mysql::json                # JSON data type, JSON_EXTRACT, ->, generated columns for indexing
topic::sql::mysql::sql-mode            # sql_mode: STRICT_TRANS_TABLES (reject vs silently truncate bad values), ONLY_FULL_GROUP_BY
topic::sql::mysql::charset             # character sets and collations: utf8mb4 vs utf8mb3 (the old utf8), utf8mb4_0900_ai_ci, case-insensitive comparison by default
```

---

## Bloom's Guidance

### Bloom's — the most common gap for SQL

SQL decks are overwhelmingly `bloom::remember` (which clause filters groups?) and
almost empty at `bloom::analyze` (read this EXPLAIN plan and explain the bottleneck)
and `bloom::evaluate` (is a B-tree index the right choice for this query? justify it).
The most valuable cards connect theory to practice: why does the planner choose a
sequential scan here, and what index design would change that? Administration cards
stall at recall too (which file holds client authentication?) when the useful card
is a procedure: restore this cluster to 14:05 yesterday, in order.

| Level               | Example card type                                                                                               |
|---------------------|-----------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What isolation level is the PostgreSQL default?                                                                 |
| `bloom::understand` | Why does MVCC allow readers to never block writers in PostgreSQL?                                               |
| `bloom::apply`      | Write a window function query that computes a running total of sales per customer, reset each month             |
| `bloom::analyze`    | Read this EXPLAIN ANALYZE output — why is the planner choosing a sequential scan instead of the index?          |
| `bloom::evaluate`   | Should this query use a composite B-tree index (a, b) or two separate indexes? Justify using the access pattern |
