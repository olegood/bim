# SQL and Relational Database Theory Tag Taxonomy

Tag taxonomy for SQL and relational database internals, following the
`topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::sql` — all relational database and SQL knowledge lives under
this single root. Search with `tag:topic::sql*` to find every card in the
ecosystem.

**Scope:** This file deliberately covers *theory and internals* as well as the
SQL language — B-tree structures, index internals, query execution plans, and
relational algebra belong here just as much as SELECT syntax. The goal is deep
understanding, not surface-level syntax memorisation.

**Version:** Most tags are dialect-neutral. Where behaviour differs
meaningfully across engines, a `::postgres`, `::mysql`, or `::oracle` suffix is
added. Generic SQL stays unqualified.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Indexes, query execution, and relational theory each justify a third level.

**Related files:**

- `jakarta.md` — `topic::jakarta::persistence::*` ORM layer that generates SQL; entity mapping, JPQL, caching

---

## Table of Contents

- [Relational Theory](#relational-theory)
- [SQL Language — DDL](#sql-language--ddl)
- [SQL Language — DML](#sql-language--dml)
- [SQL Language — Queries](#sql-language--queries)
- [SQL Language — Advanced Queries](#sql-language--advanced-queries)
- [Indexes](#indexes)
- [Query Execution and Optimiser](#query-execution-and-optimiser)
- [Transactions and Concurrency](#transactions-and-concurrency)
- [Constraints and Integrity](#constraints-and-integrity)
- [Schema Design](#schema-design)
- [Stored Procedures and Functions](#stored-procedures-and-functions)
- [PostgreSQL Specifics](#postgresql-specifics)
- [MySQL / MariaDB Specifics](#mysql--mariadb-specifics)
- [Bloom's Guidance](#blooms-guidance)

---

## Relational Theory

```
topic::sql::theory::relational-model   # Codd's relational model, relation, tuple, attribute, domain
topic::sql::theory::keys               # superkey, candidate key, primary key, alternate key, foreign key
topic::sql::theory::functional-deps    # functional dependency X → Y, Armstrong's axioms, closure of attributes
topic::sql::theory::normalization      # normalisation goal: eliminate redundancy and update anomalies
topic::sql::theory::1nf                # 1NF: atomic values, no repeating groups, each row unique
topic::sql::theory::2nf                # 2NF: 1NF + no partial dependency on a composite PK
topic::sql::theory::3nf                # 3NF: 2NF + no transitive dependency (non-key → non-key)
topic::sql::theory::bcnf               # Boyce-Codd NF: every determinant is a candidate key
topic::sql::theory::4nf                # 4NF: no multi-valued dependencies
topic::sql::theory::5nf                # 5NF / PJNF: join dependencies
topic::sql::theory::denormalization    # intentional denormalisation: read performance vs write complexity
topic::sql::theory::relational-algebra # selection σ, projection π, join ⋈, union ∪, difference −, Cartesian ×
topic::sql::theory::null               # three-valued logic (TRUE/FALSE/UNKNOWN), NULL propagation in expressions
topic::sql::theory::acid               # Atomicity, Consistency, Isolation, Durability — definitions and guarantees
```

---

## SQL Language — DDL

```
topic::sql::ddl::create-table          # CREATE TABLE, column definitions, inline constraints
topic::sql::ddl::alter-table           # ALTER TABLE: ADD/DROP/MODIFY/RENAME COLUMN, ADD CONSTRAINT
topic::sql::ddl::drop                  # DROP TABLE, DROP INDEX, CASCADE vs RESTRICT
topic::sql::ddl::sequences             # CREATE SEQUENCE, NEXTVAL, CURRVAL, cycle, increment, cache
topic::sql::ddl::views                 # CREATE VIEW, updatable views, WITH CHECK OPTION
topic::sql::ddl::materialized-views    # CREATE MATERIALIZED VIEW, REFRESH MATERIALIZED VIEW (PostgreSQL)
topic::sql::ddl::schemas               # CREATE SCHEMA, search_path, schema namespacing
```

---

## SQL Language — DML

```
topic::sql::dml::insert                # INSERT INTO, multi-row insert, INSERT ... SELECT
topic::sql::dml::upsert                # INSERT ... ON CONFLICT DO UPDATE (PostgreSQL), MERGE statement
topic::sql::dml::update                # UPDATE ... SET, WHERE clause, correlated update
topic::sql::dml::delete                # DELETE FROM, WHERE, correlated delete, TRUNCATE vs DELETE
topic::sql::dml::truncate              # TRUNCATE: no WHERE, resets auto-increment, faster than DELETE, DDL in PostgreSQL
topic::sql::dml::returning             # RETURNING clause (PostgreSQL), OUTPUT clause (SQL Server)
```

---

## SQL Language — Queries

```
topic::sql::query::select              # SELECT list, *, column aliases, DISTINCT, FROM
topic::sql::query::where               # WHERE predicates, AND/OR/NOT, operator precedence
topic::sql::query::joins               # INNER JOIN, LEFT/RIGHT/FULL OUTER JOIN, CROSS JOIN, self join
topic::sql::query::joins::lateral      # LATERAL join (PostgreSQL), CROSS APPLY (SQL Server)
topic::sql::query::aggregation         # GROUP BY, HAVING, COUNT/SUM/AVG/MIN/MAX, COUNT(*) vs COUNT(col)
topic::sql::query::order-limit         # ORDER BY, NULLS FIRST/LAST, LIMIT/OFFSET, FETCH FIRST
topic::sql::query::subqueries          # correlated vs uncorrelated subqueries, EXISTS, IN vs JOIN tradeoff
topic::sql::query::set-operations      # UNION, UNION ALL, INTERSECT, EXCEPT — distinct vs all semantics
topic::sql::query::null-handling       # IS NULL, IS NOT NULL, COALESCE, NULLIF, NVL
topic::sql::query::case                # CASE WHEN simple and searched, COALESCE pattern
topic::sql::query::string-functions    # CONCAT, LIKE, ILIKE, TRIM, UPPER/LOWER, SUBSTRING, POSITION
topic::sql::query::date-functions      # DATE_TRUNC, EXTRACT, AGE, interval arithmetic, time zones
topic::sql::query::casting             # CAST, :: (PostgreSQL), implicit vs explicit conversion
```

---

## SQL Language — Advanced Queries

```
topic::sql::advanced::cte              # WITH clause (CTE), readability, scope, non-recursive CTE
topic::sql::advanced::recursive-cte    # recursive CTE: anchor + recursive member, UNION ALL, termination
topic::sql::advanced::window-functions # OVER(), PARTITION BY, ORDER BY in window, frame clause
topic::sql::advanced::window::ranking  # ROW_NUMBER, RANK, DENSE_RANK, NTILE — differences and use cases
topic::sql::advanced::window::agg      # SUM/AVG/COUNT as window functions, running total, moving average
topic::sql::advanced::window::offset   # LAG, LEAD, FIRST_VALUE, LAST_VALUE, NTH_VALUE
topic::sql::advanced::pivot            # PIVOT / crosstab, conditional aggregation as portable alternative
topic::sql::advanced::json             # JSON functions: json_extract_path, ->, ->>, jsonb_set (PostgreSQL)
topic::sql::advanced::full-text        # full-text search: tsvector, tsquery, GIN index, ranking (PostgreSQL)
topic::sql::advanced::lateral-join     # (also in query::joins) — use with functions, row_number per group
```

---

## Indexes

```
topic::sql::indexes::concepts          # index purpose: avoid full table scan, trade read speed for write cost
topic::sql::indexes::btree             # B-tree structure: height, branching factor, leaf pages, sibling links
topic::sql::indexes::btree::ops        # B-tree supports: =, <, >, BETWEEN, LIKE 'prefix%', ORDER BY
topic::sql::indexes::btree::internals  # page splits, fill factor, page size, WAL on split (PostgreSQL)
topic::sql::indexes::hash              # hash index: O(1) equality only, not ordered, no range scan
topic::sql::indexes::bitmap            # bitmap index: low-cardinality columns, bitmap AND/OR, OLAP workloads
topic::sql::indexes::gin               # GIN (inverted index): arrays, JSONB, full-text — PostgreSQL
topic::sql::indexes::gist              # GiST: geometric types, range types, PostGIS — PostgreSQL
topic::sql::indexes::brin              # BRIN (Block Range INdex): huge tables with natural sort (timestamps)
topic::sql::indexes::composite         # multi-column index, column order rule, leftmost prefix rule
topic::sql::indexes::composite::selectivity # high-selectivity column first vs query pattern — when they conflict
topic::sql::indexes::covering          # covering index (index-only scan), INCLUDE columns (PostgreSQL 11+)
topic::sql::indexes::partial           # partial index: WHERE clause, smaller size, expression index
topic::sql::indexes::expression        # expression / functional index: lower(email), date_trunc('month', ...)
topic::sql::indexes::unique            # UNIQUE index, NULLs in unique indexes (dialect differences)
topic::sql::indexes::clustered         # clustered index (SQL Server / MySQL InnoDB PK), heap-organized tables
topic::sql::indexes::bloat             # index bloat, dead tuples, VACUUM, REINDEX (PostgreSQL)
topic::sql::indexes::maintenance       # REINDEX, ANALYZE, autovacuum, fill_factor tuning
```

---

## Query Execution and Optimiser

```
topic::sql::execution::plan            # EXPLAIN, EXPLAIN ANALYZE — reading the plan tree
topic::sql::execution::nodes           # Seq Scan, Index Scan, Index Only Scan, Bitmap Heap Scan, cost model
topic::sql::execution::joins::algos    # nested loop, hash join, merge join — when the planner chooses each
topic::sql::execution::statistics      # table statistics: pg_statistic, n_distinct, histogram, correlation
topic::sql::execution::planner-hints   # pg_hint_plan (PostgreSQL), USE INDEX (MySQL), optimizer hints
topic::sql::execution::cost-model      # seq_page_cost, random_page_cost, cpu_tuple_cost — planner knobs
topic::sql::execution::parameterised   # prepared statements, plan caching, parameter sniffing problem
topic::sql::execution::parallel        # parallel query: max_parallel_workers, gather node, when used
topic::sql::execution::partitioning    # table partitioning: range/list/hash, partition pruning, constraint exclusion
```

---

## Transactions and Concurrency

```
topic::sql::tx::isolation-levels       # READ UNCOMMITTED, READ COMMITTED, REPEATABLE READ, SERIALIZABLE
topic::sql::tx::anomalies              # dirty read, non-repeatable read, phantom read, serialisation anomaly
topic::sql::tx::mvcc                   # MVCC: row versioning, snapshots, no read-write blocking (PostgreSQL/Oracle)
topic::sql::tx::locking                # row-level locks, table locks, advisory locks, lock escalation
topic::sql::tx::deadlock               # deadlock detection, victim selection, lock ordering prevention
topic::sql::tx::savepoint              # SAVEPOINT, ROLLBACK TO SAVEPOINT, nested transaction simulation
topic::sql::tx::two-phase-commit       # 2PC: PREPARE TRANSACTION, distributed transactions, XA protocol
topic::sql::tx::postgres-isolation     # PostgreSQL: READ COMMITTED (default), REPEATABLE READ uses SSI, no dirty reads
```

---

## Constraints and Integrity

```
topic::sql::constraints::pk            # PRIMARY KEY: unique + not null, clustered (MySQL InnoDB), physical order
topic::sql::constraints::fk            # FOREIGN KEY, ON DELETE CASCADE/SET NULL/RESTRICT/NO ACTION
topic::sql::constraints::unique        # UNIQUE constraint vs UNIQUE index, partial unique (PostgreSQL)
topic::sql::constraints::check         # CHECK constraint, row-level validation, deferrable checks
topic::sql::constraints::not-null      # NOT NULL, application vs DB enforcement, default values
topic::sql::constraints::deferrable    # DEFERRABLE INITIALLY DEFERRED vs IMMEDIATE — within-transaction FK
topic::sql::constraints::exclusion     # EXCLUDE USING (PostgreSQL) — no overlapping ranges/intervals
```

---

## Schema Design

```
topic::sql::design::data-types         # choosing types: int vs bigint, varchar vs text, numeric vs float
topic::sql::design::surrogate-vs-natural # surrogate (sequential/UUID) vs natural PK tradeoffs
topic::sql::design::uuid               # UUID as PK: random UUID fragmentation vs UUIDv7/ULID sequential
topic::sql::design::soft-delete        # deleted_at pattern, partial index on active rows, implications
topic::sql::design::audit-tables       # audit/history tables, trigger-based, CDC-based, append-only log
topic::sql::design::partitioning       # (also in execution) — design-time: range by date, list by tenant
topic::sql::design::erd                # entity-relationship diagram: entities, attributes, cardinality notation
topic::sql::design::anti-patterns      # EAV (entity-attribute-value), polymorphic FK, SELECT *, implicit casts
```

---

## Stored Procedures and Functions

```
topic::sql::procs::functions           # CREATE FUNCTION, volatility (IMMUTABLE/STABLE/VOLATILE), RETURNS
topic::sql::procs::procedures          # CREATE PROCEDURE (SQL:2003), CALL, vs functions
topic::sql::procs::plpgsql             # PL/pgSQL: DECLARE, BEGIN/EXCEPTION/END, IF, LOOP, RETURN QUERY
topic::sql::procs::triggers            # BEFORE/AFTER triggers, FOR EACH ROW/STATEMENT, NEW/OLD records
topic::sql::procs::triggers::pitfalls  # trigger ordering, cascading, performance cost, audit pattern
```

---

## PostgreSQL Specifics

```
topic::sql::postgres::architecture     # process model, shared buffers, WAL, bgwriter, autovacuum daemons
topic::sql::postgres::vacuum           # VACUUM, AUTOVACUUM, VACUUM FULL, dead tuple bloat, visibility map
topic::sql::postgres::wal              # WAL: write-ahead log, fsync, wal_level, pg_wal, recovery
topic::sql::postgres::replication      # streaming replication, WAL sender/receiver, hot standby, logical replication
topic::sql::postgres::jsonb            # jsonb vs json, GIN indexing, operators: ->, ->>, #>, @>, ?
topic::sql::postgres::arrays           # array type, array operators, unnest(), GIN index on arrays
topic::sql::postgres::ctid             # ctid (physical row location), heap page structure
topic::sql::postgres::extensions       # pg_stat_statements, pgcrypto, PostGIS, pg_partman, uuid-ossp
topic::sql::postgres::lock-types       # ACCESS SHARE, ROW EXCLUSIVE, SHARE ROW EXCLUSIVE, ACCESS EXCLUSIVE
topic::sql::postgres::connections      # max_connections, connection pooling (PgBouncer), connection overhead
```

---

## MySQL / MariaDB Specifics

```
topic::sql::mysql::innodb              # InnoDB: clustered PK index, buffer pool, redo/undo logs, row formats
topic::sql::mysql::isolation           # default REPEATABLE READ, gap locks, next-key locks, phantom prevention
topic::sql::mysql::replication         # binlog-based replication, GTID, semi-sync, Group Replication
topic::sql::mysql::explain             # EXPLAIN FORMAT=JSON, type column (ALL/index/range/ref/eq_ref/const)
topic::sql::mysql::json                # JSON data type, JSON_EXTRACT, ->, generated columns for indexing
```

---

## Bloom's Guidance

### Bloom's — the most common gap for SQL

SQL decks are overwhelmingly `bloom::remember` (write a SELECT with a GROUP BY) and
almost empty at `bloom::analyze` (read this EXPLAIN plan and explain the bottleneck)
and `bloom::evaluate` (is a B-tree index the right choice for this query? justify it).
The most valuable cards connect theory to practice: why does the planner choose a
sequential scan here, and what index design would change that?

| Level               | Example card type                                                                                               |
|---------------------|-----------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What isolation level is the PostgreSQL default?                                                                 |
| `bloom::understand` | Why does MVCC allow readers to never block writers in PostgreSQL?                                               |
| `bloom::apply`      | Write a window function query that computes a running total of sales per customer, reset each month             |
| `bloom::analyze`    | Read this EXPLAIN ANALYZE output — why is the planner choosing a sequential scan instead of the index?          |
| `bloom::evaluate`   | Should this query use a composite B-tree index (a, b) or two separate indexes? Justify using the access pattern |
