# SQLAlchemy and Alembic Tag Taxonomy

Tag taxonomy for SQLAlchemy — the Python SQL toolkit and Object Relational Mapper — and Alembic, its migration tool,
following the `topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::sqlalchemy` — all SQLAlchemy and Alembic knowledge lives under this single root. Search with
`tag:topic::sqlalchemy*` to find every card in the ecosystem, or `tag:topic::sqlalchemy::alembic*` for Alembic alone.

**Scope:** Covers SQLAlchemy as the library you build persistence layers with — Engine and pooling, Core schema and
SQL expression language, declarative mapping, relationships, the Session and its unit of work, querying and loading
strategies, transactions, bulk writes, asyncio, inheritance, events, testing, and performance — and, under
`alembic::*`, Alembic as the tool you evolve a production schema with: `env.py`, revisions and the revision graph,
autogenerate and what it cannot see, `op.*` and batch mode, data migrations, DDL locking, zero-downtime sequencing,
deployment, and adoption. The boundary inside the file: schema *definition* (`MetaData`, `mapped_column`, naming
conventions) lives in `schema::*`, `map::*`, and `types::*`; schema *evolution* lives in `alembic::*`; the two meet at
`tag:topic::sqlalchemy::schema* or tag:topic::sqlalchemy::alembic::autogen*`. SQL itself — joins, index internals,
isolation semantics, what a DDL statement costs — belongs to `sql.md`. Most failures in both tools are non-local or
silent (a query fired from a template, a rename rendered as DROP plus ADD), so the file stresses which layer owns the
current behavior and which generated line to distrust.

**Version:** Tags target **SQLAlchemy 2.x** — 2.1 (2.1.10, 2026-12-04; Python 3.11+) with 2.0 still patched — checked
2026-12-14 against the 2.1 migration notes and the Alembic changelog: `DeclarativeBase`, `Mapped[]` annotations with
`mapped_column()`, `select()` executed through `session.execute()` / `session.scalars()`, and the fully typed API. 2.1
changes defaults (psycopg 3 for `postgresql://`, greenlet only with the `asyncio` extra, autoflush before every
execution) and adds t-string SQL and view DDL; those cards name 2.1. **1.4** was the transition release that
introduced the 2.0 style behind `future=True`; anything written for **1.3 or earlier** is a meaningfully different
library — `session.query()`, `declarative_base()`, implicit autocommit, and `Column()` without annotations. The legacy
`Query` API still works and still dominates search results, so cards flag it where the two styles diverge. **Alembic
1.x** (1.20.1) versions independently and requires SQLAlchemy 2.0+ since 1.20; pyproject configuration (1.16+), the
autogenerate plugin system (1.18), and `alembic check` (1.9+) are flagged where they matter.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. `session::*`, `rel::*`, `load::*`,
and `gotchas::*` each earn their own subtree; individual column types stay inside `types::*` rather than growing a
fourth level. The exception is `alembic::*`, a whole tool merged under this root: its tags take a fourth level
(`alembic::autogen::misses-rename`), and individual `alembic.ini` keys stay inside `alembic::ini::*` rather than
growing a fifth.

**Related files:**

- `sql.md` — `topic::sql::*` owns the language and engine: relational theory, joins, index internals, query plans,
  isolation levels, dialects, and what a given DDL statement costs ("REPEATABLE READ permits phantom reads" is there;
  "the Session begins a transaction lazily" is here); search both with `tag:topic::sqlalchemy* or tag:topic::sql::*`
- `python.md` — `topic::python::db::*` owns DB-API 2.0, drivers, and the language layer underneath; its
  `topic::python::sqlalchemy::*` leaves are summaries, and this file keeps the depth, migrations included
- `fastapi.md` — `topic::fastapi::db::*` owns the web-request half (session dependency, request scope, connection
  maths across workers, and `db::migrations`, where a migration runs in a service's deployment); this file owns what a
  Session is (states, flush vs commit, identity map, expiry) and how a migration is written and sequenced; they meet
  at `tag:topic::fastapi::db* or tag:topic::sqlalchemy::session*`

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Engine and Connections](#engine-and-connections)
- [Connection Pooling](#connection-pooling)
- [Schema, Metadata, and DDL](#schema-metadata-and-ddl)
- [Column Types](#column-types)
- [Core: The SQL Expression Language](#core-the-sql-expression-language)
- [Declarative Mapping](#declarative-mapping)
- [Relationships](#relationships)
- [The Session and Unit of Work](#the-session-and-unit-of-work)
- [Querying with the ORM](#querying-with-the-orm)
- [Loading Strategies](#loading-strategies)
- [Transactions, Locking, and Concurrency](#transactions-locking-and-concurrency)
- [Writes and Bulk Operations](#writes-and-bulk-operations)
- [Async SQLAlchemy](#async-sqlalchemy)
- [Inheritance and Polymorphic Mapping](#inheritance-and-polymorphic-mapping)
- [Advanced Mapping Constructs](#advanced-mapping-constructs)
- [The Event System](#the-event-system)
- [Testing](#testing)
- [Performance and Diagnosis](#performance-and-diagnosis)
- [SQLAlchemy vs the Alternatives](#sqlalchemy-vs-the-alternatives)
- [Gotchas and Common Pitfalls](#gotchas-and-common-pitfalls)
- [Tooling](#tooling)
- [Real-World Patterns](#real-world-patterns)
- [Alembic: Core Concepts](#alembic-core-concepts)
- [Alembic: Project Layout](#alembic-project-layout)
- [Alembic: alembic.ini Configuration](#alembic-alembicini-configuration)
- [Alembic: env.py](#alembic-envpy)
- [Alembic: Anatomy of a Revision](#alembic-anatomy-of-a-revision)
- [Alembic: Commands](#alembic-commands)
- [Alembic: The Revision Graph](#alembic-the-revision-graph)
- [Alembic: Autogenerate](#alembic-autogenerate)
- [Alembic: The Operations API](#alembic-the-operations-api)
- [Alembic: Batch Mode and SQLite](#alembic-batch-mode-and-sqlite)
- [Alembic: Data Migrations](#alembic-data-migrations)
- [Alembic: Transactions, DDL, and Locking](#alembic-transactions-ddl-and-locking)
- [Alembic: Zero-Downtime Schema Change](#alembic-zero-downtime-schema-change)
- [Alembic: CI/CD and Deployment](#alembic-cicd-and-deployment)
- [Alembic: Testing Migrations](#alembic-testing-migrations)
- [Adopting Alembic](#adopting-alembic)
- [Alembic: Multi-Database and Multi-Tenant](#alembic-multi-database-and-multi-tenant)
- [Alembic: Integrations](#alembic-integrations)
- [Alembic vs the Alternatives](#alembic-vs-the-alternatives)
- [Alembic: Gotchas and Common Pitfalls](#alembic-gotchas-and-common-pitfalls)
- [Alembic: Tooling](#alembic-tooling)
- [Alembic: Real-World Patterns](#alembic-real-world-patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

```
topic::sqlalchemy::concepts::what-is        # SQLAlchemy: Python SQL toolkit AND Object Relational Mapper, by Mike Bayer — two libraries under one name
topic::sqlalchemy::concepts::two-layers     # Core (schema + SQL expression language) and ORM (mapping + unit of work) — the ORM is built ON Core, and Core is usable alone
topic::sqlalchemy::concepts::not-hiding     # design philosophy: SQL is exposed, not hidden — the ORM maps objects to rows, it does not free you from relational thinking
topic::sqlalchemy::concepts::data-mapper    # Data Mapper pattern: the class and the table are separate, joined by a mapping — unlike Active Record, where the class IS the table
topic::sqlalchemy::concepts::unit-of-work   # Unit of Work: the Session accumulates changes and emits them as one ordered batch at flush — you never write the INSERT order
topic::sqlalchemy::concepts::identity-map   # Identity Map: one Python object per primary key per Session — fetching the same row twice returns the same object
topic::sqlalchemy::concepts::three-objects  # the three objects to keep straight: Engine (factory + pool), Connection (one DBAPI connection), Session (unit of work over a connection)
topic::sqlalchemy::concepts::declarative    # declarative mapping: a class with Mapped[] annotations describes the table, the Python types, and the mapping at once
topic::sqlalchemy::concepts::two-oh-style   # 2.0 style: select() built once, executed via session.execute() or session.scalars() — one statement API for Core and ORM
topic::sqlalchemy::concepts::dbapi          # sits on PEP 249 DB-API drivers; the dialect turns a statement into that database's SQL and types
topic::sqlalchemy::concepts::typing         # fully typed in 2.0: Mapped[int] tells mypy the attribute type and SQLAlchemy the column type from one annotation
topic::sqlalchemy::concepts::versions       # 1.4 was the transition, 2.0 the target, 2.1 (Sept 2026) the current release; pre-1.4 material (session.query, implicit autocommit) is a different library
```

---

## Engine and Connections

```
topic::sqlalchemy::engine::create             # create_engine(url): a lazy factory plus a connection pool — created ONCE per process, never per request
topic::sqlalchemy::engine::url                # URL form: dialect+driver://user:password@host:port/database — the driver half selects the DBAPI module
topic::sqlalchemy::engine::dialects           # a dialect is SQL generation plus type handling for one database — the reason one codebase targets Postgres and SQLite
topic::sqlalchemy::engine::drivers            # drivers are separate dependencies: psycopg (3), psycopg2, asyncpg, pymysql, aiosqlite — the URL must match what is installed
topic::sqlalchemy::engine::default-pg-driver  # 2.1: postgresql:// defaults to psycopg (3), not psycopg2 — write postgresql+psycopg2:// to keep the old driver
topic::sqlalchemy::engine::connect            # engine.connect(): a Connection in "commit as you go" mode — nothing is durable until you call commit()
topic::sqlalchemy::engine::begin              # engine.begin(): a context manager that commits on success and rolls back on exception — the "begin once" framing
topic::sqlalchemy::engine::execute            # conn.execute(stmt, params) → Result; parameters are always bound by the driver, never interpolated into the string
topic::sqlalchemy::engine::result             # Result and Row: .scalars() for single values, .mappings() for dict-like rows, .all()/.one()/.first() to consume
topic::sqlalchemy::engine::echo               # echo=True logs every emitted statement — the first diagnostic to reach for, and never enabled in production
topic::sqlalchemy::engine::exec-options       # execution_options(): isolation_level, stream_results, yield_per, schema_translate_map — per-connection or per-statement behavior
topic::sqlalchemy::engine::connect-args       # connect_args: driver-specific options (sslmode, statement_timeout, application_name) passed straight through
topic::sqlalchemy::engine::dispose            # engine.dispose(): discard pooled connections — mandatory after os.fork, and after a container resumes in some serverless runtimes
topic::sqlalchemy::engine::lazy-connect       # create_engine does NOT connect: the first connection happens on first use, so a bad URL fails at query time, not at startup
```

---

## Connection Pooling

```
topic::sqlalchemy::pool::why              # the pool keeps DBAPI connections open between uses — TCP setup, TLS, and authentication cost more than most queries
topic::sqlalchemy::pool::queuepool        # QueuePool (the default): pool_size connections held open, max_overflow more created under burst and discarded after
topic::sqlalchemy::pool::sizing           # the real connection count is (pool_size + max_overflow) × processes × replicas — the number that exhausts the database
topic::sqlalchemy::pool::timeout          # pool_timeout: how long a checkout waits before raising — the "QueuePool limit of size N overflow M reached" error
topic::sqlalchemy::pool::pre-ping         # pool_pre_ping=True: a cheap liveness check on checkout that eliminates stale-connection errors after a restart or idle timeout
topic::sqlalchemy::pool::recycle          # pool_recycle=N: retire connections older than N seconds — required under MySQL's wait_timeout and most managed proxies
topic::sqlalchemy::pool::nullpool         # NullPool: connect per use, no reuse — correct behind an external pooler, and in short-lived Lambda-style processes
topic::sqlalchemy::pool::staticpool       # StaticPool: one connection reused forever — the SQLite in-memory testing idiom, wrong for anything concurrent
topic::sqlalchemy::pool::async-pool       # async engines use AsyncAdaptedQueuePool by default: same knobs, an implementation aware of the event loop
topic::sqlalchemy::pool::fork             # a pooled connection must never cross a fork: dispose in the child, or several processes write down one socket
topic::sqlalchemy::pool::external         # PgBouncer or RDS Proxy in transaction mode breaks prepared statements and session-scoped state — configure the driver for it
topic::sqlalchemy::pool::events           # pool events (connect, checkout) are where per-connection settings belong: search_path, timezone, statement_timeout
```

---

## Schema, Metadata, and DDL

```
topic::sqlalchemy::schema::metadata           # MetaData: the in-memory catalog of Table objects — what create_all emits and what Alembic autogenerate diffs against
topic::sqlalchemy::schema::table              # Table("users", metadata, Column(...)): the Core schema object; a declarative class builds one of these underneath
topic::sqlalchemy::schema::column             # Column / mapped_column: type, primary_key, nullable, unique, index, default, server_default — the DDL in Python
topic::sqlalchemy::schema::create-all         # metadata.create_all(engine): correct for tests and prototypes, wrong for production — schema change is Alembic's job
topic::sqlalchemy::schema::create-view        # CreateView, CreateTableAs, select().into() (2.1): DDL from a SELECT, with a Table object generated for the result
topic::sqlalchemy::schema::drop-all           # metadata.drop_all(): the teardown counterpart; destructive by definition, so never point it at a shared database
topic::sqlalchemy::schema::naming-convention  # MetaData(naming_convention=...): deterministic constraint names — without it Alembic cannot generate a DROP for an unnamed constraint
topic::sqlalchemy::schema::constraints        # UniqueConstraint, CheckConstraint, ForeignKeyConstraint, PrimaryKeyConstraint — declared in __table_args__ for composite cases
topic::sqlalchemy::schema::index              # Index(): composite, functional, and partial (postgresql_where) indexes declared next to the table they serve
topic::sqlalchemy::schema::default-server     # default= runs in Python on INSERT; server_default= is DDL that also applies to rows written by anything else
topic::sqlalchemy::schema::onupdate           # onupdate= (Python) vs server_onupdate= (DDL): the same distinction for updated_at columns
topic::sqlalchemy::schema::qualified          # schema="analytics" on a Table, and schema_translate_map to retarget it at runtime — the multi-tenant hook
topic::sqlalchemy::schema::reflection         # Table(..., autoload_with=engine) and metadata.reflect(): build the schema objects from an existing database
topic::sqlalchemy::schema::automap            # automap_base(): generate mapped classes from reflection — good for scripts against a legacy schema, poor as an application's model layer
topic::sqlalchemy::schema::comment            # comment= on tables and columns: documentation that lives in the database and survives the codebase
```

---

## Column Types

```
topic::sqlalchemy::types::generic         # generic types (Integer, String, Text, Numeric, Boolean, Date, DateTime, Uuid, JSON) render to each dialect's native type
topic::sqlalchemy::types::string          # String(50) vs Text: some dialects require the length and some ignore it — declare it anyway, it is a constraint
topic::sqlalchemy::types::numeric         # Numeric/Decimal for money; Float is binary floating point and will eventually lose cents
topic::sqlalchemy::types::datetime-tz     # DateTime(timezone=True) and storing UTC: naive datetimes are the root of most timezone incidents
topic::sqlalchemy::types::enum            # Enum(PyEnum): a native enum on Postgres, VARCHAR + CHECK elsewhere — adding a value is a migration, not a code change
topic::sqlalchemy::types::json            # JSON (generic) vs postgresql.JSONB: only JSONB is indexable and operator-rich; the generic type is a text column with casting
topic::sqlalchemy::types::mutable         # an in-place mutation of a dict or list in a JSON column is NOT detected — use MutableDict.as_mutable or reassign the attribute
topic::sqlalchemy::types::array           # postgresql.ARRAY and other dialect types: deliberate portability loss in exchange for the database's real capability
topic::sqlalchemy::types::uuid            # the 2.0 generic Uuid type: native UUID on Postgres, CHAR(32) elsewhere, uuid.UUID in Python either way
topic::sqlalchemy::types::type-decorator  # TypeDecorator: a reusable custom type (encrypted string, money, domain wrapper) with bind and result processing
topic::sqlalchemy::types::annotation-map  # type_annotation_map on the DeclarativeBase: map Python types to SQL types once, project-wide, instead of per column
topic::sqlalchemy::types::binary          # LargeBinary and blobs: the database will store the file and then dominate your backup size — usually the wrong home
```

---

## Core: The SQL Expression Language

```
topic::sqlalchemy::core::select           # select(User, Address).where(...): the single statement constructor for Core and ORM alike in 2.0
topic::sqlalchemy::core::where            # .where(a, b) ANDs its arguments; and_() / or_() / ~ for explicit boolean structure
topic::sqlalchemy::core::python-operators # Python `and`, `or`, `not` do NOT work on columns — they evaluate truthiness and silently return one operand
topic::sqlalchemy::core::null             # `col == None` renders IS NULL (or is_(None)); `col is None` is a Python identity test that is always False
topic::sqlalchemy::core::join             # .join(target, onclause) and .join_from(): explicit joins, with the ON clause inferred from the FK when unambiguous
topic::sqlalchemy::core::outer-join       # .outerjoin() / isouter=True for LEFT OUTER JOIN — and a reminder that the NULL side changes aggregate results
topic::sqlalchemy::core::alias            # aliased(User): required to join a table to itself and for any self-referential or repeated-entity query
topic::sqlalchemy::core::func             # func.count(), func.now(), func.coalesce(), func.jsonb_agg(): any SQL function, generated rather than enumerated
topic::sqlalchemy::core::functions        # the `func` namespace in depth: generic functions with typed return values, `.over()` window functions, `.filter()`, `.within_group()`, and dialect-specific functions via `func.<name>`
topic::sqlalchemy::core::group-having     # .group_by() and .having(): the filter on an aggregate belongs in HAVING, the filter on a row in WHERE
topic::sqlalchemy::core::subquery         # .subquery() (a FROM-clause element) vs .scalar_subquery() (a value in an expression) — different objects for different positions
topic::sqlalchemy::core::cte              # .cte() and recursive CTEs: hierarchies and multi-step transformations without dropping to a string
topic::sqlalchemy::core::set-ops          # union(), union_all(), intersect(), except_(): set operations composed from statements
topic::sqlalchemy::core::exists           # exists() and the relationship-level .any() / .has(): EXISTS predicates, usually cheaper than IN over a large set
topic::sqlalchemy::core::dml              # insert(), update(), delete(): Core DML, dialect-aware, parameterized, and usable without any mapped class
topic::sqlalchemy::core::text             # text("... :param"): raw SQL with bound parameters — the escape hatch; an f-string here is an injection
topic::sqlalchemy::core::tstring          # tstring(t"... WHERE id = {user_id}") (2.1, Python 3.14+, PEP 750): interpolated values become bound parameters
topic::sqlalchemy::core::compile          # str(stmt) shows the SQL; stmt.compile(engine, compile_kwargs={"literal_binds": True}) inlines the values for pasting into a client
topic::sqlalchemy::core::composable       # statements are objects: build them in functions, pass them around, and add criteria conditionally — the reason Core beats string building
```

---

## Declarative Mapping

```
topic::sqlalchemy::map::base              # class Base(DeclarativeBase): the 2.0 declarative base; declarative_base() is the legacy function form
topic::sqlalchemy::map::mapped-column     # mapped_column(): the declarative column, with type, nullability, and defaults — the type is usually inferred from the annotation
topic::sqlalchemy::map::annotation        # Mapped[int] vs Mapped[int | None]: the annotation decides both the Python type and whether the column is NOT NULL
topic::sqlalchemy::map::tablename         # __tablename__ and __table_args__: the table name, plus constraints, indexes, and schema for the mapped class
topic::sqlalchemy::map::primary-key       # primary_key=True; surrogate integer or UUID keys versus natural keys, and composite primary keys via two flagged columns
topic::sqlalchemy::map::repr              # a real __repr__ on mapped classes: the difference between a readable traceback and a page of <User object at 0x7f…>
topic::sqlalchemy::map::mixins            # declarative mixins for id, created_at, updated_at: shared column definitions without a shared table
topic::sqlalchemy::map::declared-attr     # @declared_attr: columns and relationships in a mixin that need the concrete class to exist before they can be built
topic::sqlalchemy::map::abstract          # __abstract__ = True: a base that participates in mapping for its subclasses but has no table of its own
topic::sqlalchemy::map::dataclass         # MappedAsDataclass: dataclass semantics on mapped classes, with init=False on server-generated columns
topic::sqlalchemy::map::imperative        # imperative (classical) mapping: map an untouched domain class to a Table — the form that keeps the domain free of persistence
topic::sqlalchemy::map::registry          # the registry holds every mapping; configuration errors (a bad relationship string) surface at first use, not at import
topic::sqlalchemy::map::table-attr        # the class is not the table — __table__ is, and every Core operation works on that object directly
topic::sqlalchemy::map::constructor       # the generated constructor is keyword-only: User("alice") is a TypeError, User(name="alice") is the interface
```

---

## Relationships

```
topic::sqlalchemy::rel::relationship      # relationship(): an object-level link, NOT a column — the ForeignKey column is declared separately and does the real work
topic::sqlalchemy::rel::foreign-key       # ForeignKey("users.id") on the column makes the join possible and the constraint real; relationship() only navigates it
topic::sqlalchemy::rel::many-to-one       # many-to-one: the FK lives on this side, the attribute is a scalar — the cheapest relationship to load
topic::sqlalchemy::rel::one-to-many       # one-to-many: a collection on the parent, the FK on the child — the same FK seen from the other end
topic::sqlalchemy::rel::back-populates    # back_populates declared on BOTH sides: explicit bidirectional wiring, and the recommended form
topic::sqlalchemy::rel::backref           # backref: legacy shorthand that creates the reverse attribute implicitly — invisible when reading the other class
topic::sqlalchemy::rel::one-to-one        # one-to-one: a one-to-many with uselist=False, so the attribute is a scalar rather than a list
topic::sqlalchemy::rel::many-to-many      # secondary=association_table: a plain join table with no extra columns and no mapped class
topic::sqlalchemy::rel::association-object # association object: when the join table carries data (role, added_at), map it as a class and chain two relationships
topic::sqlalchemy::rel::cascade           # cascade="all, delete-orphan": ORM-level cascade; the DEFAULT is "save-update, merge" and does not delete anything
topic::sqlalchemy::rel::delete-orphan     # delete-orphan: removing a child from the collection deletes the row — the semantic that makes a collection an aggregate
topic::sqlalchemy::rel::passive-deletes   # passive_deletes=True with ON DELETE CASCADE: let the database delete children instead of loading them all to delete them
topic::sqlalchemy::rel::lazy-param        # lazy= on the relationship sets the DEFAULT loading strategy; any query can override it with loader options
topic::sqlalchemy::rel::self-referential  # self-referential relationships (trees, managers) need remote_side to say which end of the FK is the "one"
topic::sqlalchemy::rel::viewonly          # viewonly=True: a read-only, possibly filtered link that never participates in flush — good for derived views, a trap if you mutate it
topic::sqlalchemy::rel::order-by          # order_by= on a relationship: a deterministic collection order from the database instead of sorting in Python
topic::sqlalchemy::rel::write-only        # WriteOnlyMapped / lazy="write_only": a collection too large to load, queried explicitly — 2.0's replacement for lazy="dynamic"
topic::sqlalchemy::rel::string-refs       # relationships take class names as strings to break import cycles — a typo becomes a runtime configuration error
```

---

## The Session and Unit of Work

```
topic::sqlalchemy::session::what                # Session: the unit of work — it tracks objects, orders and batches changes, holds the identity map, and owns a transaction
topic::sqlalchemy::session::sessionmaker        # sessionmaker(engine): a configured factory; the module-level object application code imports and calls
topic::sqlalchemy::session::lifecycle           # `with Session(engine) as s:` — a Session is short-lived, scoped to one logical operation, then closed and discarded
topic::sqlalchemy::session::add                 # session.add(obj): the object becomes pending; nothing has reached the database and it has no primary key yet
topic::sqlalchemy::session::flush               # flush(): emits INSERT/UPDATE/DELETE inside the transaction, in dependency order — writes without committing
topic::sqlalchemy::session::commit              # commit(): flushes, then commits; afterwards every object in the session is expired by default
topic::sqlalchemy::session::rollback            # rollback(): reverts the transaction AND returns the Session to a usable state — required after any failed flush
topic::sqlalchemy::session::autoflush           # autoflush=True by default: a query flushes pending changes first (in 2.1 before every execution, text() and Core included), so the ORDER of add and query is observable
topic::sqlalchemy::session::autobegin           # the Session begins its transaction lazily on first use; there is no library-level autocommit mode any more
topic::sqlalchemy::session::expire-on-commit    # expire_on_commit=True: attribute access after commit re-SELECTs — turn it off knowingly, accepting possibly stale objects
topic::sqlalchemy::session::states              # object states: transient → pending → persistent → deleted / detached; almost every confusing ORM error names one of them
topic::sqlalchemy::session::detached            # DetachedInstanceError: touching an expired attribute on an object whose Session has been closed — the classic web-app failure
topic::sqlalchemy::session::identity-map        # the identity map: within one Session a primary key maps to exactly one object, so two queries return the same instance
topic::sqlalchemy::session::get                 # session.get(User, pk): primary-key lookup that checks the identity map before the database — the 2.0 replacement for Query.get()
topic::sqlalchemy::session::refresh             # refresh(obj) re-SELECTs now; expire(obj) marks it stale so the next attribute access re-loads it
topic::sqlalchemy::session::merge               # merge(detached_obj): copy state into a session-attached instance; a real tool, and often a signal the boundaries are wrong
topic::sqlalchemy::session::expunge-close       # expunge() detaches one object; close() releases the connection and detaches everything the session held
topic::sqlalchemy::session::scoped              # scoped_session / async_scoped_session: a registry keyed by thread or task — the machinery Flask-SQLAlchemy hides
topic::sqlalchemy::session::thread-safety       # a Session is NOT thread-safe or task-safe: one per thread, task, or request — a module-level shared Session is a bug
topic::sqlalchemy::session::no-session-in-view  # keep the session out of templates and serializers: lazy loads there are invisible queries in the render path
```

---

## Querying with the ORM

```
topic::sqlalchemy::query::execute             # session.execute(select(...)) → Result of Row objects: the universal 2.0 entry point for every statement type
topic::sqlalchemy::query::scalars             # session.scalars(select(User)) → ScalarResult of entities: what you want when the select has one entity column
topic::sqlalchemy::query::row-vs-entity       # select(User) yields Rows containing a User; select(User.name, User.id) yields value tuples — a constant source of confusion
topic::sqlalchemy::query::one-first           # .one() (exactly one, else raise), .one_or_none(), .first(), .all() — pick the one whose failure mode you want
topic::sqlalchemy::query::first-no-limit      # Result.first() returns the first row of an already-executed statement and does NOT add LIMIT 1 the way Query.first() did
topic::sqlalchemy::query::unique              # .unique() is REQUIRED on a Result when joined eager loading hit a collection, or the same parent appears once per child row
topic::sqlalchemy::query::where-vs-filter-by  # .where(User.name == x) takes expressions; .filter_by(name=x) takes keywords — the primary entity only before 2.1, every FROM entity since
topic::sqlalchemy::query::legacy-query        # session.query(User): the 1.x Query API — still functional, still most of the internet, no longer the documented path
topic::sqlalchemy::query::join-relationship   # .join(User.addresses): join along a relationship rather than restating the ON clause — shorter and refactor-safe
topic::sqlalchemy::query::rel-predicates      # filter by relationship with .any() and .has(): an EXISTS subquery, which does not multiply rows the way a join does
topic::sqlalchemy::query::count               # select(func.count()).select_from(User) is the honest count; legacy Query.count() wraps the whole query in a subquery
topic::sqlalchemy::query::limit-offset        # .limit()/.offset(): correct, and progressively slower at depth — keyset pagination once the table is large
topic::sqlalchemy::query::order-by            # .order_by(): results are unordered without it, and LIMIT over an unordered query returns arbitrary rows
topic::sqlalchemy::query::distinct            # .distinct(): interacts badly with joined eager loading and with ORDER BY on columns that are not selected
topic::sqlalchemy::query::yield-per           # .execution_options(yield_per=1000): stream in batches instead of materializing the whole result set
topic::sqlalchemy::query::populate-existing   # populate_existing(): overwrite identity-mapped objects with fresh database state instead of getting the cached instance
```

---

## Loading Strategies

```
topic::sqlalchemy::load::lazy-default     # lazy="select" is the default: touching a relationship emits a query, once per parent object
topic::sqlalchemy::load::n-plus-one       # N+1: one query for the list plus one per row for the relationship — the defining ORM performance bug, invisible in tests with three rows
topic::sqlalchemy::load::selectinload     # selectinload(): a second SELECT with IN (parent ids) — the best default for collections, and it does not multiply rows
topic::sqlalchemy::load::joinedload       # joinedload(): a LEFT OUTER JOIN in the same statement — best for many-to-one, and it duplicates parents across a collection
topic::sqlalchemy::load::subqueryload     # subqueryload(): the older batching strategy; selectinload superseded it for nearly every case
topic::sqlalchemy::load::raiseload        # raiseload(): make lazy loads raise instead of querying — the fastest way to find every N+1 in an existing codebase
topic::sqlalchemy::load::lazy-raise       # lazy="raise" on the relationship, then opt in per query: N+1 becomes impossible by default rather than merely discouraged
topic::sqlalchemy::load::contains-eager   # contains_eager(): populate a relationship from a join YOU wrote, so filtering and loading use the same join
topic::sqlalchemy::load::nested           # chained options — selectinload(A.bs).selectinload(B.cs) — load a whole object graph in a fixed, predictable number of queries
topic::sqlalchemy::load::load-only        # load_only() / defer() / undefer(): column-level loading for wide tables and large text columns
topic::sqlalchemy::load::noload           # noload() and lazy="noload": return empty rather than query — for serialization paths that must never touch the database
topic::sqlalchemy::load::loader-criteria  # with_loader_criteria(): apply a predicate (soft delete, tenant) to every load of an entity, including inside eager loads
topic::sqlalchemy::load::per-query        # the strategy is a per-QUERY decision: the relationship's lazy= is only the default, and one endpoint's needs are not another's
```

---

## Transactions, Locking, and Concurrency

```
topic::sqlalchemy::tx::session-owns       # the Session owns the transaction: commit and rollback are Session calls, not statements you emit
topic::sqlalchemy::tx::begin-once         # `with session.begin():` — begin once, commit on success, roll back on exception; the clearest transaction boundary
topic::sqlalchemy::tx::commit-as-you-go   # commit-as-you-go: call commit() when the unit of work ends — both styles are valid, mixing them in one function is not
topic::sqlalchemy::tx::nested             # session.begin_nested(): a SAVEPOINT — attempt-and-recover inside a larger transaction without losing the whole thing
topic::sqlalchemy::tx::flush-vs-commit    # flush writes, commit makes it durable and visible: a flushed row exists only inside this transaction and can still vanish
topic::sqlalchemy::tx::rollback-required  # after a failed flush the Session refuses further work until rollback() — the PendingRollbackError that hides the original error
topic::sqlalchemy::tx::isolation          # isolation_level on the engine or per connection: SQLAlchemy sets it, the database defines what it permits (see sql.md)
topic::sqlalchemy::tx::autocommit         # DBAPI autocommit is reached via isolation_level="AUTOCOMMIT"; the old library-level autocommit was removed in 1.4/2.0
topic::sqlalchemy::tx::optimistic         # version_id_col: optimistic locking — a concurrent update raises StaleDataError instead of silently overwriting
topic::sqlalchemy::tx::pessimistic        # with_for_update(): SELECT ... FOR UPDATE, with nowait and skip_locked for queue-style consumers
topic::sqlalchemy::tx::deadlock           # deadlocks and serialization failures are normal under load — retry the whole transaction, never re-issue the failed statement
topic::sqlalchemy::tx::retry              # a retry must rebuild the Session's state: retrying with the same Session after a rollback replays nothing
topic::sqlalchemy::tx::long-running       # a transaction held across an HTTP call or user think-time pins a pooled connection and holds locks — the outage nobody attributes to the ORM
topic::sqlalchemy::tx::integrity-error    # IntegrityError from a unique or FK constraint is the correct way to detect a conflict; check-then-insert races under concurrency
topic::sqlalchemy::tx::boundary-ownership # one component owns the transaction boundary — usually the service call; nested commit() calls from helpers make it unreasonable
```

---

## Writes and Bulk Operations

```
topic::sqlalchemy::dml::orm-insert        # session.add() / add_all(): the object path — the ORM works out insert order, defaults, and generated primary keys
topic::sqlalchemy::dml::returning         # RETURNING support: generated keys and server defaults come back on the INSERT instead of costing a second SELECT
topic::sqlalchemy::dml::insertmanyvalues  # 2.0's insertmanyvalues batches INSERT..RETURNING into few round trips — the change that made ORM bulk inserts fast
topic::sqlalchemy::dml::bulk-insert       # session.execute(insert(User), [dict, dict, ...]): ORM-enabled bulk insert that skips building instances
topic::sqlalchemy::dml::core-bulk         # Core insert with executemany for the largest loads, and the database's own loader (COPY, LOAD DATA) when even that is too slow
topic::sqlalchemy::dml::orm-update        # session.execute(update(User).where(...).values(...)): one UPDATE statement instead of loading and mutating every row
topic::sqlalchemy::dml::synchronize       # synchronize_session ("auto", "fetch", "evaluate", False): how in-memory objects are reconciled with a bulk UPDATE or DELETE
topic::sqlalchemy::dml::bulk-no-cascade   # a bulk delete() does NOT run ORM cascades or delete-orphan — children are orphaned unless the database cascades them
topic::sqlalchemy::dml::delete-object     # session.delete(obj): loads what it must, applies cascades correctly, and is the slow path for large deletions
topic::sqlalchemy::dml::upsert            # dialect upserts: postgresql.insert(...).on_conflict_do_update(), MySQL's on_duplicate_key_update — there is no portable spelling
topic::sqlalchemy::dml::defaults-refresh  # after a flush, server-generated values are present only if they were RETURNed or the object was refreshed
topic::sqlalchemy::dml::batching          # batch writes: one transaction per N thousand rows — not one per row, and not one transaction for the whole file
```

---

## Async SQLAlchemy

```
topic::sqlalchemy::async::ext               # the asyncio extension: create_async_engine, AsyncSession, async_sessionmaker — the same API, awaited
topic::sqlalchemy::async::greenlet          # implemented with a greenlet bridge, not a rewrite: the synchronous internals run inside a greenlet that yields to the loop
topic::sqlalchemy::async::asyncio-extra     # 2.1: greenlet is no longer installed by default — pip install "sqlalchemy[asyncio]"
topic::sqlalchemy::async::driver            # an async driver is mandatory (asyncpg, psycopg async, aiosqlite, aiomysql) — a sync driver blocks the event loop silently
topic::sqlalchemy::async::session-use       # `async with AsyncSession(engine) as s:` then `await s.execute(...)` and `await s.commit()` — awaits at every IO point
topic::sqlalchemy::async::lazy-load         # lazy loading raises MissingGreenlet under async: implicit IO cannot happen inside a plain attribute access
topic::sqlalchemy::async::eager-required    # async makes eager loading a requirement rather than an optimization — every relationship you touch must be loaded deliberately
topic::sqlalchemy::async::awaitable-attrs   # AsyncAttrs plus `await obj.awaitable_attrs.children`: the explicit escape hatch for one deferred load
topic::sqlalchemy::async::run-sync          # conn.run_sync(Base.metadata.create_all) and session.run_sync(): run sync-only APIs — including reflection — from async code
topic::sqlalchemy::async::no-concurrent     # an AsyncSession must not be used by two concurrent tasks: asyncio.gather over one session corrupts its state
topic::sqlalchemy::async::session-per-task  # one session per task: fan out with a session each, never share one across a gather
topic::sqlalchemy::async::scoped            # async_scoped_session with scopefunc=current_task, when a framework needs an implicit per-task session
topic::sqlalchemy::async::sync-in-async     # a synchronous Session inside an async handler blocks the loop — single-user testing will never reveal it
topic::sqlalchemy::async::worth-it          # async pays off for high-concurrency I/O-bound services; it costs eager-loading discipline and a narrower driver ecosystem
```

---

## Inheritance and Polymorphic Mapping

```
topic::sqlalchemy::inherit::single-table  # single table inheritance: one table, a discriminator, nullable subclass columns — fastest to query, least normalized
topic::sqlalchemy::inherit::joined-table  # joined table inheritance: a table per class joined on the primary key — normalized, at the cost of a join on every read
topic::sqlalchemy::inherit::concrete      # concrete inheritance: a full table per class with nothing shared — rarely the right answer, and awkward to query polymorphically
topic::sqlalchemy::inherit::discriminator # polymorphic_on plus polymorphic_identity: the column value that decides which Python class a row becomes
topic::sqlalchemy::inherit::with-polymorphic # with_polymorphic(): decide up front which subclass tables to join, instead of paying per instance
topic::sqlalchemy::inherit::lazy-subclass # polymorphic loading is an N+1 in disguise when subclass tables are loaded lazily per row
topic::sqlalchemy::inherit::choosing      # choose by shape: mostly shared columns → single table; genuinely different entities → joined; usually → separate tables or a JSON column
topic::sqlalchemy::inherit::abstract-concrete # AbstractConcreteBase: a polymorphic UNION over concrete tables when they must stay independent
topic::sqlalchemy::inherit::vs-mixin      # mapped inheritance versus a plain mixin: only inheritance is queryable polymorphically, only a mixin avoids the schema commitment
```

---

## Advanced Mapping Constructs

```
topic::sqlalchemy::adv::hybrid            # @hybrid_property: one definition that evaluates in Python on an instance AND compiles to SQL inside a query
topic::sqlalchemy::adv::hybrid-expression # @x.inplace.expression: the SQL half of a hybrid, for when the Python expression cannot be translated
topic::sqlalchemy::adv::association-proxy # association_proxy: expose user.tags as a flat collection through the association object in between
topic::sqlalchemy::adv::column-property   # column_property(scalar_subquery()): a computed read-only column — loaded on every SELECT of the entity unless deferred
topic::sqlalchemy::adv::deferred          # deferred() and query_expression(): keep expensive computed values out of the default load and request them where needed
topic::sqlalchemy::adv::composite         # composite(): map several columns onto one value object (Money, Address) — value semantics inside the ORM
topic::sqlalchemy::adv::comparator        # a custom Comparator: control how ==, ordering, and containment render for a custom type or a hybrid
topic::sqlalchemy::adv::validates         # @validates("email"): a cheap assignment-time check in Python — not a constraint, and not enforced for bulk statements
topic::sqlalchemy::adv::mutable-tracking  # MutableDict / MutableList: make in-place changes to JSON and array columns visible to the unit of work
topic::sqlalchemy::adv::lambda-stmt       # lambda_stmt and the compilation cache: cut statement construction overhead in genuinely hot loops, after measuring
topic::sqlalchemy::adv::sharding          # horizontal sharding and schema_translate_map: route the same mapped classes at different databases or schemas
```

---

## The Event System

```
topic::sqlalchemy::events::system         # the event system: hook Session, Mapper, Engine, and Pool lifecycles without subclassing anything
topic::sqlalchemy::events::listens-for    # @event.listens_for(Session, "before_flush"): the decorator registration form, usually at module import
topic::sqlalchemy::events::before-flush   # before_flush: the right place for derived fields and audit rows — objects are still mutable and the flush has not run
topic::sqlalchemy::events::after-commit   # after_commit: safe for publishing side effects, and far too late to change data or use the session for IO
topic::sqlalchemy::events::mapper-events  # before_insert / before_update: per-object hooks that do NOT fire for bulk or Core statements — a common correctness gap
topic::sqlalchemy::events::attribute      # attribute set and append events: change tracking, denormalized counters, and audit trails at the field level
topic::sqlalchemy::events::engine-events  # before_cursor_execute / after_cursor_execute: statement timing, slow-query logging, and query counting in tests
topic::sqlalchemy::events::do-orm-execute # do_orm_execute: intercept every ORM statement — the hook behind global soft-delete and tenant filtering
topic::sqlalchemy::events::connect        # connect and checkout pool events: per-connection settings such as search_path, timezone, and statement_timeout
topic::sqlalchemy::events::danger         # event handlers run inside the flush: an exception there breaks every write path, and a network call there stalls it
```

---

## Testing

```
topic::sqlalchemy::test::real-db          # test against the engine you deploy: SQLite passes things Postgres rejects, and rejects things Postgres allows — mappings, queries, and migrations alike
topic::sqlalchemy::test::containers       # testcontainers or a compose service: a real database per test session is cheap enough to be the default choice
topic::sqlalchemy::test::rollback-fixture # the transactional fixture: open a connection, begin, bind the Session to it, roll back after every test — no cleanup code
topic::sqlalchemy::test::savepoint        # join_transaction_mode and nested savepoints let application code call commit() inside a test's outer transaction that is rolled back
topic::sqlalchemy::test::fixture-layers   # layer the fixtures: session-scoped engine, function-scoped connection and Session — sharing the engine, isolating the data
topic::sqlalchemy::test::factories        # factory-boy or plain builder functions: tests construct a valid object graph, not hand-written INSERT statements
topic::sqlalchemy::test::query-count      # count emitted statements with an engine event: the only reliable regression test for an N+1 that was already fixed once
topic::sqlalchemy::test::echo             # echo=True or captured SQL logs when a test fails for reasons the assertion message cannot explain
topic::sqlalchemy::test::sqlite-memory    # SQLite in memory with StaticPool for the fastest unit tests, accepting explicitly that it is a different database
topic::sqlalchemy::test::isolation        # never share a Session or mutable fixture data between tests — order dependence surfaces weeks later as a flaky suite
topic::sqlalchemy::test::boundaries       # test your mappings and queries, not the library: assert on returned data and on the shape of the SQL, not on SQLAlchemy's internals
```

---

## Performance and Diagnosis

```
topic::sqlalchemy::perf::measure          # echo, SQL logs, and EXPLAIN come first: ORM performance work without seeing the actual statements is guesswork
topic::sqlalchemy::perf::query-count      # the count of queries is usually the problem, not the cost of any one — a bad loader turns one page into 500 round trips
topic::sqlalchemy::perf::round-trips      # latency × round trips dominates: collapsing ten queries into one beats making each of the ten faster
topic::sqlalchemy::perf::loader-lever     # the loading strategy is the single biggest performance lever available in application code
topic::sqlalchemy::perf::indexes          # the fix is often an index, which lives in the schema and not in the ORM — see sql.md; SQLAlchemy only chooses which query runs
topic::sqlalchemy::perf::bulk-path        # for large writes, drop to Core or the database's bulk loader: the ORM's per-object bookkeeping is the cost you are paying
topic::sqlalchemy::perf::streaming        # yield_per with stream_results / server-side cursors for result sets that do not fit in memory
topic::sqlalchemy::perf::compiled-cache   # the statement compilation cache (1.4+) makes repeated queries cheap; text() and some constructs bypass it entirely
topic::sqlalchemy::perf::session-size     # a Session holding 100k objects is a memory leak with a transaction attached — commit and expunge in batches
topic::sqlalchemy::perf::select-columns   # select the columns you need: loading full entities from wide tables costs bandwidth, memory, and instance construction
topic::sqlalchemy::perf::pool-tuning      # pool exhaustion presents as latency, not as errors, until pool_timeout fires — instrument checkout time, not just query time
topic::sqlalchemy::perf::orm-overhead     # the ORM's per-row overhead is real but usually a rounding error beside a bad query plan — measure before rewriting in Core
topic::sqlalchemy::perf::db-tools         # profile with the database's own tools (pg_stat_statements, EXPLAIN ANALYZE): the ORM cannot see the plan it caused
```

---

## SQLAlchemy vs the Alternatives

```
topic::sqlalchemy::vs::raw-dbapi          # vs raw psycopg/DBAPI: no dialect portability, no pooling, no unit of work — the right call for one-file scripts and ETL
topic::sqlalchemy::vs::django-orm         # vs Django ORM: Active Record with migrations built in; SQLAlchemy is Data Mapper with migrations bolted on and far more SQL reach
topic::sqlalchemy::vs::sqlmodel           # vs SQLModel: a thin Pydantic + SQLAlchemy wrapper — convenient in FastAPI, and it deliberately merges the API and table concerns
topic::sqlalchemy::vs::peewee-tortoise    # vs peewee / Tortoise: smaller and simpler; SQLAlchemy wins on complex schemas, dialect coverage, and having Core at all
topic::sqlalchemy::vs::hibernate          # vs Hibernate/JPA: the same three patterns (unit of work, identity map, lazy loading) and therefore the same three failure modes
topic::sqlalchemy::vs::jooq               # vs jOOQ: jOOQ's typed DSL is Core's counterpart; SQLAlchemy covers both the DSL and the ORM role in one library
topic::sqlalchemy::vs::query-builder      # vs a query builder: a builder returns rows, the ORM returns a tracked object graph — the choice is per use case, not per project
topic::sqlalchemy::vs::core-only          # Core WITHOUT the ORM is a legitimate architecture: composition, parameter safety, and portability with no identity map to reason about
topic::sqlalchemy::vs::when-not           # when not to use the ORM: analytics, reporting, and bulk pipelines — write the SQL and read the plan
```

---

## Gotchas and Common Pitfalls

```
topic::sqlalchemy::gotchas::n-plus-one    # the default lazy load makes N+1 the PATH OF LEAST RESISTANCE — it is a default, not a mistake you make
topic::sqlalchemy::gotchas::detached      # DetachedInstanceError in a serializer or template: the session closed, the attribute expired, and the render path tried to load it
topic::sqlalchemy::gotchas::autoflush     # autoflush fires a premature INSERT when you query mid-construction — half-built objects hit NOT NULL constraints
topic::sqlalchemy::gotchas::forgot-commit # no commit, no data: the code runs, the tests pass against the same session, and nothing was ever written
topic::sqlalchemy::gotchas::global-session # a module-level Session shared by every request accumulates objects, holds a connection, and leaks state between users
topic::sqlalchemy::gotchas::thread-shared # sharing a Session across threads or tasks corrupts its internal state in ways that look like random data errors
topic::sqlalchemy::gotchas::joined-duplicates # joinedload against a collection multiplies parent rows — without .unique() you get the same parent N times
topic::sqlalchemy::gotchas::python-and-or # `a == 1 and b == 2` on columns evaluates truthiness and returns the second clause — the first filter silently disappears
topic::sqlalchemy::gotchas::is-none       # `col is None` is a Python identity check that is always False; only `col == None` / is_(None) renders IS NULL
topic::sqlalchemy::gotchas::bulk-cascade  # bulk update/delete skips ORM cascades, events, and validators — the rows change and the object graph does not
topic::sqlalchemy::gotchas::cascade-default # the default cascade does NOT delete children: deleting a parent orphans rows or raises a FK error, depending on the schema
topic::sqlalchemy::gotchas::sqlite-fk     # SQLite ignores foreign keys unless PRAGMA foreign_keys=ON — tests pass with referential integrity that production would enforce
topic::sqlalchemy::gotchas::sqlite-vs-prod # SQLite in tests and Postgres in production: different types, different constraint enforcement, different concurrency behavior
topic::sqlalchemy::gotchas::json-mutation # mutating a dict inside a JSON column changes nothing on flush — the attribute was never marked dirty
topic::sqlalchemy::gotchas::decimal-float # Float for money accumulates binary rounding error; Numeric with an explicit scale is the only correct choice
topic::sqlalchemy::gotchas::naive-datetime # naive datetimes stored in a timezone-less column: correct locally, wrong the moment two regions write to it
topic::sqlalchemy::gotchas::create-all-prod # create_all() in production: it creates what is missing and silently ignores every difference in what already exists
topic::sqlalchemy::gotchas::pool-exhaustion # QueuePool limit reached: usually a leaked session or a transaction held across a slow call, not a pool that is too small
topic::sqlalchemy::gotchas::engine-per-request # creating an Engine per request builds a new pool per request — connection count explodes and pooling never happens
topic::sqlalchemy::gotchas::fork          # a forked worker inheriting live connections: two processes interleaving on one socket, producing corrupted protocol errors
topic::sqlalchemy::gotchas::missing-greenlet # MissingGreenlet under async is almost always an unloaded relationship, not a bug in the async extension
topic::sqlalchemy::gotchas::stale-identity # the identity map returns the object you already have, not the current row — populate_existing() or a fresh Session for fresh data
topic::sqlalchemy::gotchas::backref-mismatch # a back_populates pair that does not match leaves one side stale in memory until the objects are reloaded
topic::sqlalchemy::gotchas::cartesian     # SQLAlchemy warns about an implicit cartesian product — that warning is a bug report about the query you just wrote
topic::sqlalchemy::gotchas::text-injection # text() with an f-string is SQL injection; bound parameters are the only safe way to get a value into a statement
topic::sqlalchemy::gotchas::objects-escape # returning mapped objects past the session boundary makes lazy loads happen wherever they are serialized, or fail
topic::sqlalchemy::gotchas::expire-cost   # expire_on_commit makes every post-commit attribute access a query — the accidental N+1 that appears after a refactor to commit earlier
```

---

## Tooling

```
topic::sqlalchemy::tools::alembic         # Alembic for migrations (`alembic::*`): a separate package by the same author that reads MetaData and emits Core DDL — the tool this library assumes and does not include
topic::sqlalchemy::tools::echo-logging    # echo=True, or the sqlalchemy.engine logger at INFO — the same information without recreating the engine
topic::sqlalchemy::tools::sqlacodegen     # sqlacodegen: generate declarative models from an existing database — a starting point for a legacy schema, not a model layer
topic::sqlalchemy::tools::drivers         # psycopg (3), asyncpg, pymysql, aiosqlite: the driver is a real dependency choice with real behavioral differences
topic::sqlalchemy::tools::testcontainers  # testcontainers-python: a throwaway real database per test session, wired from the test suite itself
topic::sqlalchemy::tools::factory-boy     # factory-boy: declarative test data with relationships built in — the antidote to fixture files
topic::sqlalchemy::tools::pytest          # pytest fixtures for engine, connection, and Session, with the rollback pattern as the default test isolation
topic::sqlalchemy::tools::mypy            # 2.0 is natively typed: mypy verifies Mapped[] attributes with no plugin, unlike the 1.x mypy-plugin era
topic::sqlalchemy::tools::sqlmodel        # SQLModel: SQLAlchemy models that are also Pydantic models — a wrapper, so SQLAlchemy knowledge transfers directly
topic::sqlalchemy::tools::flask-ext       # Flask-SQLAlchemy: scoped sessions and config wired to the app; convenient, and it hides the session lifecycle you should know
topic::sqlalchemy::tools::pandas          # pandas.read_sql / to_sql accepts an Engine — the analytics escape hatch, and not a substitute for a real pipeline
topic::sqlalchemy::tools::db-clients      # psql/pgcli plus pg_stat_statements, EXPLAIN ANALYZE, and pg_locks: where ORM performance questions get answered and a running migration's locks become visible
```

---

## Real-World Patterns

```
topic::sqlalchemy::patterns::session-per-request # one Session per request, opened and closed by the framework — the default web architecture
topic::sqlalchemy::patterns::session-per-task # one Session per job, task, or CLI invocation: the same rule outside the web, where nothing scopes it for you
topic::sqlalchemy::patterns::uow-boundary # the transaction boundary belongs to the service layer: handlers and repositories participate, they do not commit
topic::sqlalchemy::patterns::repository   # a repository over the Session: queries named in domain terms, so call sites do not compose select() everywhere
topic::sqlalchemy::patterns::domain-split # domain models separate from mapped classes (imperative mapping) when the domain must not depend on persistence — a real cost, pay it deliberately
topic::sqlalchemy::patterns::dto-boundary # convert to DTOs at the edge: mapped objects must not reach the serializer, the template, or the API layer
topic::sqlalchemy::patterns::soft-delete  # soft delete with with_loader_criteria or do_orm_execute: the filter applies everywhere, including inside eager loads
topic::sqlalchemy::patterns::audit-columns # created_at/updated_at/updated_by populated in before_flush: one implementation instead of one per write path
topic::sqlalchemy::patterns::multi-tenant # multi-tenancy: a tenant column with loader criteria, or schema_translate_map per schema — decide before the second customer
topic::sqlalchemy::patterns::outbox       # transactional outbox: write the event row in the SAME transaction as the state change, publish it afterwards
topic::sqlalchemy::patterns::keyset-pagination # keyset pagination ordered by an indexed tiebreaker: constant cost at any depth, unlike OFFSET
topic::sqlalchemy::patterns::idempotent-upsert # idempotent ingestion: a natural key plus on_conflict_do_update, so a replayed message is not a duplicate row
topic::sqlalchemy::patterns::read-replica # read-replica routing with per-entity binds or two sessionmakers — plus the replication lag that follows a write
topic::sqlalchemy::patterns::batch-job    # batch jobs: chunk the work, commit and expunge per chunk, and make the job resumable rather than one giant transaction
```

---

## Alembic: Core Concepts

```
topic::sqlalchemy::alembic::concepts::what-is         # Alembic: the database migration tool for SQLAlchemy, by Mike Bayer — the same author, a separate package, versioned independently
topic::sqlalchemy::alembic::concepts::why             # schema change as reviewed, versioned code: replayable, ordered, and applied identically in every environment
topic::sqlalchemy::alembic::concepts::migration-script # a migration is a PYTHON module with upgrade() and downgrade() — conditionals, loops, and dialect branching are all available
topic::sqlalchemy::alembic::concepts::version-graph   # revisions form a directed graph linked by down_revision, not a numbered sequence — which is what makes branching and merging possible
topic::sqlalchemy::alembic::concepts::version-table   # alembic_version in the target database holds the revision(s) currently applied — one row per head, and the only state Alembic keeps
topic::sqlalchemy::alembic::concepts::intent-not-state # Alembic records INTENT: the operations you wrote and reviewed, replayed exactly — unlike a sync tool that diffs and reconciles at deploy time
topic::sqlalchemy::alembic::concepts::autogen-role    # autogenerate is a DRAFTING aid that diffs MetaData against a live database — it is never the source of truth
topic::sqlalchemy::alembic::concepts::core-not-orm    # migrations operate on SQLAlchemy Core (op.*, sa.Column, sa.text): the ORM is deliberately absent, and importing it is the classic mistake
topic::sqlalchemy::alembic::concepts::online-offline  # online mode connects and applies; offline mode (--sql) emits SQL text for a DBA or a change process to run
topic::sqlalchemy::alembic::concepts::scope           # Alembic manages the DDL you write plus any data migration you write — not seed data, grants, or extensions unless you say so
topic::sqlalchemy::alembic::concepts::forward-only    # in practice migrations are forward-only: downgrade() documents the inverse, and real recovery is a new revision plus a restore
topic::sqlalchemy::alembic::concepts::small-tool      # the tool is small and the risk is not: almost every Alembic incident is a correct migration applied at the wrong time or to the wrong volume
```

---

## Alembic: Project Layout

```
topic::sqlalchemy::alembic::layout::init              # alembic init alembic: creates alembic.ini, the script directory, env.py, script.py.mako, and versions/
topic::sqlalchemy::alembic::layout::templates         # init -t generic / -t async / -t multidb / -t pyproject: starting env.py variants for async engines, several databases, or config in pyproject.toml
topic::sqlalchemy::alembic::layout::ini-file          # alembic.ini: the configuration the CLI reads; script_location and the URL are the two settings that matter first
topic::sqlalchemy::alembic::layout::pyproject         # Alembic 1.16+: config in pyproject.toml [tool.alembic] (alembic init -t pyproject); alembic.ini keeps only the URL and logging
topic::sqlalchemy::alembic::layout::env-py            # env.py: the runtime entry point, executed for EVERY command — the connection and target_metadata come from here
topic::sqlalchemy::alembic::layout::script-mako       # script.py.mako: the template for generated revisions — edit it to add standard imports or a house docstring format
topic::sqlalchemy::alembic::layout::versions-dir      # versions/: revision scripts, which are ordinary Python modules and belong in version control like any other code
topic::sqlalchemy::alembic::layout::in-package        # keeping the migration directory inside the application package so migrations ship with the distribution and the image
topic::sqlalchemy::alembic::layout::sys-path          # prepend_sys_path so env.py can import the application's models — the usual cause of "no module named app" on a fresh checkout
topic::sqlalchemy::alembic::layout::committed         # nothing in versions/ is generated at deploy time: every revision is written, reviewed, committed, and immutable once merged
topic::sqlalchemy::alembic::layout::version-locations # version_locations: several directories of revisions merged into one graph, for independently versioned components
```

---

## Alembic: alembic.ini Configuration

```
topic::sqlalchemy::alembic::ini::script-location      # script_location: the path to the migration directory, relative to the ini file or as a package resource
topic::sqlalchemy::alembic::ini::url                  # sqlalchemy.url in the ini is a DEFAULT — real deployments override it from the environment in env.py and keep credentials out of the repo
topic::sqlalchemy::alembic::ini::file-template        # file_template with a date and slug: the difference between a versions/ directory you can read and 40 files of random hex
topic::sqlalchemy::alembic::ini::timezone             # timezone=: so Create Date headers and file names are not in whatever timezone the machine that ran the command happened to use
topic::sqlalchemy::alembic::ini::version-locations    # version_locations: the ini side of a multi-directory revision graph
topic::sqlalchemy::alembic::ini::logging              # the [loggers] section: raising sqlalchemy.engine to INFO prints every DDL statement a migration emits
topic::sqlalchemy::alembic::ini::sections             # named sections plus -n: several databases or environments described in one ini file
topic::sqlalchemy::alembic::ini::x-argument           # -x key=value, read with context.get_x_argument(): the clean way to pass a tenant, a schema, or a mode into env.py
topic::sqlalchemy::alembic::ini::alternate-config     # -c to select a different ini file entirely, for environment-specific configuration
topic::sqlalchemy::alembic::ini::slug-length          # truncate_slug_length and the revision id options: control over how generated file names and ids are formed
```

---

## Alembic: env.py

```
topic::sqlalchemy::alembic::env::role                 # env.py runs for EVERY command: it decides how Alembic connects, what it compares against, and how migrations are wrapped
topic::sqlalchemy::alembic::env::target-metadata      # target_metadata = Base.metadata: the single most important line in the project — everything autogenerate can see comes through it
topic::sqlalchemy::alembic::env::online               # run_migrations_online(): acquire a Connection, call context.configure(connection=...), and run inside a transaction
topic::sqlalchemy::alembic::env::offline              # run_migrations_offline(): no connection; context.configure(url=...) and the operations are emitted as SQL text
topic::sqlalchemy::alembic::env::configure-opts       # context.configure() is where compare_type, include_object, version_table, transaction_per_migration, and render_as_batch are set
topic::sqlalchemy::alembic::env::url-from-env         # read the database URL from the environment (or the app's settings module) instead of alembic.ini — twelve-factor, and no credentials in git
topic::sqlalchemy::alembic::env::shared-settings      # import the application's settings/engine module so there is ONE definition of how to reach the database
topic::sqlalchemy::alembic::env::async                # async env.py: asyncio.run over an AsyncEngine with connection.run_sync(do_run_migrations) — the migration body itself stays synchronous
topic::sqlalchemy::alembic::env::version-table        # version_table / version_table_schema: rename or relocate alembic_version, required when several components share one database
topic::sqlalchemy::alembic::env::include-object       # include_object / include_name: filter what autogenerate sees — the hook that stops it dropping tables another system owns
topic::sqlalchemy::alembic::env::include-schemas      # include_schemas=True to autogenerate across schemas, which is only usable together with an include_object filter
topic::sqlalchemy::alembic::env::process-directives   # process_revision_directives: post-process the generated migration — skip empty revisions, enforce naming, inject boilerplate
topic::sqlalchemy::alembic::env::render-item          # render_item: control how a custom or dialect-specific type is written into the revision file, including its import line
topic::sqlalchemy::alembic::env::multidb              # the multidb template: one command driving several engines, each with its own metadata and its own version table
```

---

## Alembic: Anatomy of a Revision

```
topic::sqlalchemy::alembic::revision::anatomy         # a revision module: docstring, revision, down_revision, branch_labels, depends_on, then upgrade() and downgrade()
topic::sqlalchemy::alembic::revision::id              # revision: a random 12-character hex id by default; --rev-id sets it explicitly when a convention is wanted
topic::sqlalchemy::alembic::revision::down-revision   # down_revision: the parent — None means this is the base, and a TUPLE means this revision is a merge
topic::sqlalchemy::alembic::revision::docstring       # the -m message becomes the docstring and the file slug: write what changed, not "update" or "fix"
topic::sqlalchemy::alembic::revision::create-date     # the Create Date header, and why the timezone setting matters when reading history months later
topic::sqlalchemy::alembic::revision::up-down         # upgrade() applies and downgrade() reverses — Alembic never infers the inverse, so an empty downgrade is a decision, not a default
topic::sqlalchemy::alembic::revision::branch-labels   # branch_labels: a name for this line of revisions, addressable afterwards as label@head
topic::sqlalchemy::alembic::revision::depends-on      # depends_on: an explicit ordering constraint across otherwise independent branches
topic::sqlalchemy::alembic::revision::immutable       # a merged revision is IMMUTABLE: editing one that has already run somewhere leaves two databases claiming the same version with different schemas
topic::sqlalchemy::alembic::revision::one-change      # one logical change per revision: a file that adds a table, backfills it, and drops a column cannot be reviewed or partially recovered
topic::sqlalchemy::alembic::revision::imports         # a revision imports sqlalchemy and alembic.op and nothing else — application models are the mistake this rule exists to prevent
```

---

## Alembic: Commands

```
topic::sqlalchemy::alembic::cmd::init                 # alembic init [-t template] <dir>: scaffold the migration environment once, then configure env.py
topic::sqlalchemy::alembic::cmd::revision             # alembic revision -m "...": an empty migration — the honest starting point for anything autogenerate cannot see
topic::sqlalchemy::alembic::cmd::autogenerate         # alembic revision --autogenerate -m "...": needs a live connection AND an accurate target_metadata, or the output is dangerous
topic::sqlalchemy::alembic::cmd::upgrade              # alembic upgrade head / <rev> / +1: apply forward and update alembic_version; "head" is the normal deploy target
topic::sqlalchemy::alembic::cmd::downgrade            # alembic downgrade -1 / <rev> / base: apply the inverse, as far as your downgrade() functions actually work
topic::sqlalchemy::alembic::cmd::current              # alembic current -v: which revision this database is really at — the first command to run when a deploy misbehaves
topic::sqlalchemy::alembic::cmd::history              # alembic history -v / -r<start>:<end> / -i: the revision graph as a readable log, with the current position marked
topic::sqlalchemy::alembic::cmd::heads                # alembic heads: more than one line means a branch, and a database that cannot be at both
topic::sqlalchemy::alembic::cmd::branches             # alembic branches: where the graph forked, and which revisions are the branch points
topic::sqlalchemy::alembic::cmd::show                 # alembic show <rev>: one revision's metadata without opening the file or guessing the filename
topic::sqlalchemy::alembic::cmd::stamp                # alembic stamp <rev>: set alembic_version WITHOUT running anything — correct for adopting a database, a footgun everywhere else
topic::sqlalchemy::alembic::cmd::merge                # alembic merge -m "merge" <rev1> <rev2>: a revision with two parents that rejoins the graph, usually with an empty upgrade()
topic::sqlalchemy::alembic::cmd::check                # alembic check (1.9+): exit non-zero when the models and the migrations have diverged — the CI guard worth adding first
topic::sqlalchemy::alembic::cmd::edit-ensure          # alembic edit <rev> opens a revision in $EDITOR; ensure_version creates alembic_version without applying anything
```

---

## Alembic: The Revision Graph

```
topic::sqlalchemy::alembic::graph::chain              # revisions chain through down_revision and are walked from base to head — the file system order is irrelevant
topic::sqlalchemy::alembic::graph::base-head          # "base" is the empty database and "head" is the tip; `upgrade head` is the only target most deploys ever need
topic::sqlalchemy::alembic::graph::multiple-heads     # two developers branching from the same revision produce two heads, and `upgrade head` fails because the target is ambiguous
topic::sqlalchemy::alembic::graph::merge-revision     # a merge revision has a tuple down_revision and rejoins the branches; its upgrade() is usually empty because the work already exists
topic::sqlalchemy::alembic::graph::why-branch         # branches are legitimate for independently versioned components and accidental every other time
topic::sqlalchemy::alembic::graph::label-addressing   # addressing a branch: <label>@head and <label>@base — required as soon as more than one line exists
topic::sqlalchemy::alembic::graph::splice             # --splice: attach a revision to an arbitrary parent, rewriting history — a repair tool, not a way to build a graph
topic::sqlalchemy::alembic::graph::relative           # relative identifiers (+2, -1, <rev>+1): convenient interactively, unsafe in a deploy script where "head" is the only stable target
topic::sqlalchemy::alembic::graph::git-analogy        # the graph is a git history for the schema: same parents, same merges, same class of conflict
topic::sqlalchemy::alembic::graph::hidden-conflict    # a git merge that resolves cleanly can still leave two Alembic heads — the conflict is in the graph, and git cannot see it
topic::sqlalchemy::alembic::graph::squash             # squashing old revisions into a new base: possible, and safe only once EVERY environment is past the squash point
topic::sqlalchemy::alembic::graph::ordering-truth     # only down_revision defines the order: a chronological file listing can be an outright lie about what runs when
```

---

## Alembic: Autogenerate

```
topic::sqlalchemy::alembic::autogen::how              # autogenerate diffs target_metadata against the live database and writes the operations that would close the gap
topic::sqlalchemy::alembic::autogen::needs-db         # it requires a connection to a database in a KNOWN state — pointed at an empty one it cheerfully generates a DROP for everything
topic::sqlalchemy::alembic::autogen::detects          # reliably detects added and removed tables and columns, nullability changes, and added and removed indexes and unique constraints
topic::sqlalchemy::alembic::autogen::misses-rename    # does NOT detect renames: a rename becomes DROP plus ADD, which applies without error and destroys the column's data
topic::sqlalchemy::alembic::autogen::misses-default   # server defaults are not compared unless compare_server_default is enabled
topic::sqlalchemy::alembic::autogen::misses-type      # type changes are not compared unless compare_type is enabled, and the comparison is dialect-dependent even then
topic::sqlalchemy::alembic::autogen::misses-objects   # views, triggers, functions, stored procedures, sequences, and most CHECK constraints are invisible; named CHECKs only via an opt-in plugin (1.19)
topic::sqlalchemy::alembic::autogen::plugins          # autogenerate plugin system (1.18): opt-in comparators such as alembic.ext.checkconstraint_byname for named CHECK constraints
topic::sqlalchemy::alembic::autogen::enum-values      # adding a value to a Postgres ENUM is not detected and needs a hand-written ALTER TYPE — a routine change autogenerate silently skips
topic::sqlalchemy::alembic::autogen::compare-type     # compare_type=True or a callable: catches more real drift at the cost of dialect false positives that churn migrations
topic::sqlalchemy::alembic::autogen::compare-default  # compare_server_default: the same tradeoff with a worse false-positive rate — enable it deliberately, not by default
topic::sqlalchemy::alembic::autogen::include-filter   # include_object to exclude what Alembic must not manage: another application's tables, PostGIS, extension-owned objects
topic::sqlalchemy::alembic::autogen::review           # ALWAYS read the generated file: it is a first draft, and it is confidently wrong about exactly the changes that lose data
topic::sqlalchemy::alembic::autogen::empty-result     # an empty autogenerated revision means no drift OR a broken target_metadata — establish which before believing it
topic::sqlalchemy::alembic::autogen::imports-needed   # every model module must be imported before autogenerate runs, or its tables look deleted and the migration drops them
topic::sqlalchemy::alembic::autogen::drift-check      # run autogenerate (or alembic check) in CI and fail on a non-empty diff — models edited without a migration caught at review time
```

---

## Alembic: The Operations API

```
topic::sqlalchemy::alembic::ops::op-module            # alembic.op: the operations proxy available inside upgrade() and downgrade() with no connection handling of your own
topic::sqlalchemy::alembic::ops::create-table         # op.create_table("t", sa.Column(...), ...): the full definition spelled out in the revision, frozen at this point in history
topic::sqlalchemy::alembic::ops::drop-table           # op.drop_table(): trivially reversible in the script and completely irreversible for the data
topic::sqlalchemy::alembic::ops::add-column           # op.add_column(): nullable is cheap; NOT NULL with a default may or may not rewrite the table, depending on the engine and version
topic::sqlalchemy::alembic::ops::drop-column          # op.drop_column(): the downgrade can restore the column but never its contents — treat it as a one-way door
topic::sqlalchemy::alembic::ops::alter-column         # op.alter_column(): type_, nullable, new_column_name, server_default — one call standing in for several distinct DDL statements
topic::sqlalchemy::alembic::ops::existing-args        # existing_type / existing_nullable / existing_server_default: required on several backends so the emitted ALTER is complete and reversible
topic::sqlalchemy::alembic::ops::rename-column        # renaming with alter_column(new_column_name=...): the operation autogenerate will never write for you, and the one that saves the data
topic::sqlalchemy::alembic::ops::rename-table         # op.rename_table(): cheap in the database and expensive in the deploy sequence, because running code still references the old name
topic::sqlalchemy::alembic::ops::indexes              # op.create_index / drop_index, including unique and dialect-specific options like postgresql_where and postgresql_concurrently
topic::sqlalchemy::alembic::ops::constraints          # op.create_unique_constraint / create_check_constraint / create_foreign_key / create_primary_key / drop_constraint
topic::sqlalchemy::alembic::ops::op-f                 # op.f("ix_users_email"): mark a name as already conforming to the naming convention so it is not transformed again
topic::sqlalchemy::alembic::ops::bulk-insert          # op.bulk_insert(table, rows): seed or reference data, against a lightweight local table() definition
topic::sqlalchemy::alembic::ops::execute              # op.execute(): raw SQL or a Core statement — the escape hatch for views, triggers, grants, and any dialect DDL Alembic has no verb for
topic::sqlalchemy::alembic::ops::get-bind             # op.get_bind(): the Connection, for queries inside a migration and for binding a Session in a data migration
topic::sqlalchemy::alembic::ops::custom               # custom operations registered with @Operations.register_operation: worth it for DDL a project repeats in every other migration
```

---

## Alembic: Batch Mode and SQLite

```
topic::sqlalchemy::alembic::batch::why                # SQLite cannot ALTER most things: no constraint changes, no type changes, and historically no DROP COLUMN
topic::sqlalchemy::alembic::batch::how                # op.batch_alter_table creates a new table, copies the rows, drops the original, and renames — a table rebuild in four statements
topic::sqlalchemy::alembic::batch::usage              # `with op.batch_alter_table("t") as batch_op:` then batch_op.alter_column(...) — the same operations inside a rebuild context
topic::sqlalchemy::alembic::batch::recreate           # recreate="auto" | "always" | "never": whether to rebuild or attempt the plain ALTER the backend might actually support
topic::sqlalchemy::alembic::batch::render-as-batch    # render_as_batch=True in env.py so autogenerate emits batch blocks for SQLite targets rather than ALTERs that will fail
topic::sqlalchemy::alembic::batch::copy-from          # copy_from=table: supply the table definition explicitly when reflection cannot reproduce it accurately
topic::sqlalchemy::alembic::batch::naming-required    # batch mode needs a naming convention to reconstruct constraints — unnamed ones do not survive the rebuild
topic::sqlalchemy::alembic::batch::data-risk          # anything the rebuild does not know about — triggers, unreflected indexes, extra constraints — is gone after the swap
topic::sqlalchemy::alembic::batch::other-backends     # batch mode works on every backend, but on Postgres and MySQL a plain ALTER is cheaper, safer, and does not rewrite the table
```

---

## Alembic: Data Migrations

```
topic::sqlalchemy::alembic::data::what                # a data migration changes ROWS rather than structure: a backfill, a normalization, a one-off correction
topic::sqlalchemy::alembic::data::no-orm              # never import ORM models: they describe the schema of the CURRENT code, which is not the schema at this point in history
topic::sqlalchemy::alembic::data::lightweight-table   # sa.table() / sa.column(): declare exactly the columns this migration needs — a frozen, local view of the schema that cannot drift
topic::sqlalchemy::alembic::data::execute-update      # op.execute(users.update().where(...).values(...)): Core statements against the migration's own table definition
topic::sqlalchemy::alembic::data::session             # a Session bound to op.get_bind() when the logic genuinely needs one — under the same rule that no application model may be imported
topic::sqlalchemy::alembic::data::separate            # separate schema migrations from data migrations where possible: different durations, different failure modes, different recovery
topic::sqlalchemy::alembic::data::chunked             # backfill in batches with commits, never as one statement inside the schema migration's transaction
topic::sqlalchemy::alembic::data::outside-migration   # for very large backfills, ship a resumable job and keep the migration to the schema change alone
topic::sqlalchemy::alembic::data::idempotent          # write data migrations to be re-runnable: on a non-transactional backend a partial failure will be re-run from the top
topic::sqlalchemy::alembic::data::verify              # every data migration needs a verification query, in the revision or in the deploy checklist — "it ran" is not "it worked"
topic::sqlalchemy::alembic::data::order               # backfill BEFORE the constraint: add the column nullable, fill it, then add NOT NULL as a separate step
```

---

## Alembic: Transactions, DDL, and Locking

```
topic::sqlalchemy::alembic::tx::default               # by default the whole `alembic upgrade` runs in ONE transaction on backends with transactional DDL — all revisions or none
topic::sqlalchemy::alembic::tx::per-migration         # transaction_per_migration=True: each revision commits separately, giving partial progress instead of all-or-nothing
topic::sqlalchemy::alembic::tx::transactional-ddl     # Postgres has transactional DDL; MySQL and Oracle do not, so a failed migration there leaves the schema half-changed
topic::sqlalchemy::alembic::tx::partial-recovery      # on a non-transactional backend recovery is a hand-written fix-forward revision, not a rollback — plan for it before you need it
topic::sqlalchemy::alembic::tx::autocommit-block      # `with op.get_context().autocommit_block():` for statements that cannot run in a transaction, such as CREATE INDEX CONCURRENTLY
topic::sqlalchemy::alembic::tx::locking               # DDL takes heavy locks: an ALTER waiting behind one long query blocks every subsequent query on that table, and the app stops
topic::sqlalchemy::alembic::tx::lock-timeout          # set lock_timeout and statement_timeout at the top of a migration so it fails fast instead of freezing the application behind it
topic::sqlalchemy::alembic::tx::concurrent-runners    # Alembic has NO built-in lock: two replicas migrating at once race on the same DDL, with results that depend on timing
topic::sqlalchemy::alembic::tx::advisory-lock         # take an advisory lock in env.py, or guarantee a single runner, so concurrency is impossible rather than merely unlikely
topic::sqlalchemy::alembic::tx::long-ddl              # table-rewriting operations hold their lock for the whole rewrite: minutes on a large table, and the queue behind them grows
topic::sqlalchemy::alembic::tx::retry-safety          # a re-run migration must be safe: IF NOT EXISTS or an explicit check on anything that may have partially applied
```

---

## Alembic: Zero-Downtime Schema Change

```
topic::sqlalchemy::alembic::zero::rolling-deploy      # during a rolling deploy old and new code run simultaneously — the schema must satisfy BOTH versions at the same time
topic::sqlalchemy::alembic::zero::expand-contract     # expand/contract (parallel change): add the new shape, migrate onto it, then remove the old — never one step
topic::sqlalchemy::alembic::zero::rename-sequence     # renaming a column: add, dual-write, backfill, switch reads, stop writing the old, drop — several releases, not one migration
topic::sqlalchemy::alembic::zero::add-column          # adding a nullable column is safe; NOT NULL with a default depends on whether the engine can avoid rewriting the table
topic::sqlalchemy::alembic::zero::drop-safety         # dropping a column is safe only after every running version has stopped selecting it — which is a release later, not this one
topic::sqlalchemy::alembic::zero::concurrent-index    # CREATE INDEX CONCURRENTLY avoids the write lock, cannot run inside a transaction, and leaves an INVALID index if it fails
topic::sqlalchemy::alembic::zero::not-valid           # add a constraint NOT VALID, then VALIDATE separately, so the full-table scan does not hold an exclusive lock
topic::sqlalchemy::alembic::zero::type-change         # a type change usually means a new column plus a backfill: an in-place ALTER TYPE rewrites the table and locks it throughout
topic::sqlalchemy::alembic::zero::backfill-separate   # backfills belong outside the DDL migration, in a job that can be paused, resumed, and monitored
topic::sqlalchemy::alembic::zero::deploy-order        # schema first and backwards-compatible, then code, then cleanup a release later — the ORDER is what makes it safe
topic::sqlalchemy::alembic::zero::feature-flag        # gate the read cutover behind a flag so switching back does not require another migration
topic::sqlalchemy::alembic::zero::measure-first       # check row count and traffic before writing the migration: the same DDL is instant on 10k rows and an outage on 100M
```

---

## Alembic: CI/CD and Deployment

```
topic::sqlalchemy::alembic::cicd::where               # migrations run as a deploy step, an init container, or a Job — never inside application startup with N replicas
topic::sqlalchemy::alembic::cicd::one-runner          # exactly one process applies migrations per deploy, and everything else waits for it to finish
topic::sqlalchemy::alembic::cicd::ordering            # schema changes deploy BEFORE the code that needs them; cleanup deploys after the code that stopped using them
topic::sqlalchemy::alembic::cicd::k8s-job             # a Kubernetes Job, Helm pre-upgrade hook, or ArgoCD PreSync hook running `alembic upgrade head`, with the rollout gated on success
topic::sqlalchemy::alembic::cicd::image               # migrations ship in the application image so the code and its schema version travel together and cannot be mismatched
topic::sqlalchemy::alembic::cicd::credentials         # the migration runner needs DDL privileges that the application's own database user should not have
topic::sqlalchemy::alembic::cicd::check-ci            # alembic check (or an autogenerate diff) in CI: a model change without a migration fails the build instead of the deploy
topic::sqlalchemy::alembic::cicd::heads-ci            # assert a SINGLE head in CI — the cheapest possible guard against a branch merged in git but not in the revision graph
topic::sqlalchemy::alembic::cicd::upgrade-test        # run base → head against an empty database on every build, so a broken revision is found before it reaches an environment
topic::sqlalchemy::alembic::cicd::roundtrip-test      # upgrade → downgrade → upgrade for new revisions, as far as your downgrade policy actually claims to support
topic::sqlalchemy::alembic::cicd::review              # migrations get a real review: look for renames, locks, table rewrites, unbounded backfills, and missing indexes
topic::sqlalchemy::alembic::cicd::rollback-plan       # the rollback plan is a fix-forward revision plus a tested restore — "run downgrade" is a hope, not a plan
```

---

## Alembic: Testing Migrations

```
topic::sqlalchemy::alembic::test::empty-to-head       # the baseline test: apply every migration to an empty database and assert it succeeds — cheap, and it catches most breakage
topic::sqlalchemy::alembic::test::compare-metadata    # after upgrading to head, assert autogenerate produces nothing: proof the migrations and the models actually agree
topic::sqlalchemy::alembic::test::roundtrip           # upgrade/downgrade/upgrade for the revisions you claim are reversible — the only thing that makes a downgrade real
topic::sqlalchemy::alembic::test::pytest-alembic      # pytest-alembic packages the standard checks: single head, upgrade, downgrade roundtrip, and model synchronization
topic::sqlalchemy::alembic::test::data-migration      # seed representative rows, run the migration, assert the transformation — the only way a backfill is ever verified before production
topic::sqlalchemy::alembic::test::build-by-migrating  # build the test database by RUNNING the migrations rather than create_all, so the tested schema is the deployed schema
topic::sqlalchemy::alembic::test::create-all-drift    # create_all in tests and migrations in production is two schemas: they drift, and the drift is discovered in production
topic::sqlalchemy::alembic::test::speed               # migrating from base per test is slow: migrate once per session, then isolate tests with transactional rollback
topic::sqlalchemy::alembic::test::prod-like-volume    # a migration that is instant on an empty test database can be an outage on production volume — rehearse the big ones on a restored copy
```

---

## Adopting Alembic

```
topic::sqlalchemy::alembic::adopt::existing-db        # adopting Alembic on an existing database: generate a baseline revision from the current schema, then stamp the database with it
topic::sqlalchemy::alembic::adopt::baseline           # the baseline revision is autogenerated against the existing schema and reviewed heavily — it is the entire schema in one file
topic::sqlalchemy::alembic::adopt::stamp-once         # alembic stamp head marks the database as current without executing anything: correct exactly once, dangerous as a habit
topic::sqlalchemy::alembic::adopt::ensure-version     # alembic ensure_version creates the alembic_version table without applying a revision
topic::sqlalchemy::alembic::adopt::exclude-first      # exclude what Alembic must not own (extensions, other applications' tables) with include_object BEFORE generating the baseline
topic::sqlalchemy::alembic::adopt::verify             # after stamping, run autogenerate: a non-empty diff means the baseline does not match reality and the adoption is not finished
topic::sqlalchemy::alembic::adopt::squash             # squashing history into a new base once every environment is past the cut point — keep the old revisions until that is true
topic::sqlalchemy::alembic::adopt::multiple-apps      # two applications sharing one database need separate version tables and disjoint include_object filters, agreed in advance
topic::sqlalchemy::alembic::adopt::from-other-tool    # migrating from raw SQL scripts or another tool: stamp at the equivalent point, then go forward with Alembic only
```

---

## Alembic: Multi-Database and Multi-Tenant

```
topic::sqlalchemy::alembic::multi::multidb            # the multidb template: one env.py driving several engines, each with its own metadata and its own version table
topic::sqlalchemy::alembic::multi::version-table-per  # version_table / version_table_schema so independent components never overwrite each other's version row
topic::sqlalchemy::alembic::multi::branch-per-component # branch labels plus version_locations: separately versioned schema streams living in one repository and one graph
topic::sqlalchemy::alembic::multi::tenant-schemas     # schema-per-tenant: loop the migration across schemas with schema_translate_map or a per-connection search_path
topic::sqlalchemy::alembic::multi::tenant-scale       # per-tenant migration time grows linearly: thousands of tenants need a batched, resumable, observable runner
topic::sqlalchemy::alembic::multi::shared-db          # several applications in one database: separate version tables, disjoint filters, and a written ownership agreement
topic::sqlalchemy::alembic::multi::cross-db-order     # cross-database ordering is yours: depends_on works within one graph, and anything between graphs needs orchestration
topic::sqlalchemy::alembic::multi::replicas           # migrations run against the primary; replicas receive the DDL through replication and can lag behind the code that expects it
```

---

## Alembic: Integrations

```
topic::sqlalchemy::alembic::integrate::flask-migrate  # Flask-Migrate wraps Alembic as `flask db` commands with env.py already wired to the Flask app and its config
topic::sqlalchemy::alembic::integrate::fastapi        # FastAPI has no migration story: run `alembic upgrade head` as a job or init container, never from the lifespan handler
topic::sqlalchemy::alembic::integrate::sqlmodel       # SQLModel: target_metadata = SQLModel.metadata, plus an import of every model module so nothing looks deleted
topic::sqlalchemy::alembic::integrate::async-app      # an async application still migrates synchronously, or through the async env.py template — the migration body never becomes async
topic::sqlalchemy::alembic::integrate::docker         # a container entrypoint running migrations before the server: the small-scale form of the one-runner rule, and it stops scaling at two replicas
topic::sqlalchemy::alembic::integrate::helm-argocd    # a Helm pre-upgrade hook or ArgoCD PreSync hook so the rollout cannot begin until the schema is ready
topic::sqlalchemy::alembic::integrate::runner-image   # the migration runner needs the models and the versions directory, not the whole application runtime
topic::sqlalchemy::alembic::integrate::observability  # log and export the applied revision: "which schema version is this environment on" is an operational question with no other answer
```

---

## Alembic vs the Alternatives

```
topic::sqlalchemy::alembic::vs::flyway                # vs Flyway: SQL files in a linear version sequence — simpler to reason about, with no branching and no Python logic
topic::sqlalchemy::alembic::vs::liquibase             # vs Liquibase: declarative changesets in XML/YAML/SQL with rollback as a first-class feature; Alembic is imperative Python
topic::sqlalchemy::alembic::vs::django                # vs Django migrations: far stronger autodetection because the ORM owns the schema; Alembic is looser and works with any schema
topic::sqlalchemy::alembic::vs::atlas-sqitch          # vs Atlas / Sqitch: declarative desired-state and dependency-ordered change management — different models, not newer versions of this one
topic::sqlalchemy::alembic::vs::raw-sql               # vs hand-numbered SQL files: you gain a version table, an enforced order, and a graph, and lose nothing worth keeping
topic::sqlalchemy::alembic::vs::sync-tools            # vs schema-sync tools: Alembic never guesses at deploy time — the operations were reviewed once and are replayed exactly
topic::sqlalchemy::alembic::vs::when-simple           # when a linear SQL-file tool is enough: one small service, one branch, no data migrations — Flyway-style simplicity genuinely wins
topic::sqlalchemy::alembic::vs::python-advantage      # Alembic's real edge is that a migration IS Python: conditionals, dialect branching, and data logic in the same reviewed file
```

---

## Alembic: Gotchas and Common Pitfalls

```
topic::sqlalchemy::alembic::gotchas::no-metadata      # target_metadata left as None: autogenerate produces an empty migration, or a DROP for every table it can see
topic::sqlalchemy::alembic::gotchas::wrong-db         # autogenerating against the wrong or empty database emits a migration that drops the schema — and it will apply cleanly
topic::sqlalchemy::alembic::gotchas::rename-loss      # a rename autogenerated as drop+add: reviewed, merged, applied, and the column's data is gone with no error anywhere
topic::sqlalchemy::alembic::gotchas::unimported-model # a model module never imported is a table autogenerate believes was deleted
topic::sqlalchemy::alembic::gotchas::unnamed-constraint # without a naming convention the migration cannot name the constraint it needs to drop, and autogenerate quietly omits it
topic::sqlalchemy::alembic::gotchas::multiple-heads   # two heads after parallel branches: `upgrade head` fails with a graph error that says nothing about the git merge that caused it
topic::sqlalchemy::alembic::gotchas::edited-applied   # editing a revision that has already run somewhere: two databases claim the same version with genuinely different schemas
topic::sqlalchemy::alembic::gotchas::startup-migrate  # migrating at application startup with several replicas: concurrent DDL, partial failures, and a race on every single deploy
topic::sqlalchemy::alembic::gotchas::version-num-len  # alembic_version.version_num is 32 characters — a longer custom revision id truncates and can silently collide
topic::sqlalchemy::alembic::gotchas::mysql-partial    # a failed migration on MySQL leaves the schema half-changed, because its DDL is not transactional and nothing rolls back
topic::sqlalchemy::alembic::gotchas::sqlite-alter     # SQLite rejects most ALTER operations outright unless the migration uses batch mode
topic::sqlalchemy::alembic::gotchas::batch-loss       # batch mode rebuilds the table: triggers and anything unreflected are gone after the swap, with no warning
topic::sqlalchemy::alembic::gotchas::enum-add         # adding a Postgres ENUM value needs a hand-written ALTER TYPE — autogenerate will not notice, and the insert fails in production
topic::sqlalchemy::alembic::gotchas::enum-create      # Postgres ENUM types are created and dropped by column operations in surprising ways — control it with create_type=False and explicit DDL
topic::sqlalchemy::alembic::gotchas::orm-in-migration # importing ORM models into a migration works today and breaks the day the models move ahead of that revision
topic::sqlalchemy::alembic::gotchas::untested-downgrade # a downgrade that has never been executed does not work: writing one is not testing one
topic::sqlalchemy::alembic::gotchas::stamp-misuse     # alembic stamp head to "fix" a failed deploy marks unapplied migrations as done and hides the drift permanently
topic::sqlalchemy::alembic::gotchas::compare-noise    # compare_type and compare_server_default false positives generate churn migrations that alter nothing and get merged anyway
topic::sqlalchemy::alembic::gotchas::long-lock        # an ALTER queued behind a long-running query blocks every later query on that table: the migration looks healthy and the app is down
topic::sqlalchemy::alembic::gotchas::concurrent-index-tx # CREATE INDEX CONCURRENTLY fails inside a transaction, and a failed attempt leaves an INVALID index that must be dropped by hand
topic::sqlalchemy::alembic::gotchas::backfill-in-ddl  # a backfill inside the schema migration holds the transaction and the lock for its entire duration — minutes or hours
topic::sqlalchemy::alembic::gotchas::file-order       # file names are not the execution order: only down_revision decides, and a sorted directory listing can mislead completely
topic::sqlalchemy::alembic::gotchas::squash-too-early # squashing revisions an environment has not yet reached leaves that environment permanently unable to upgrade
topic::sqlalchemy::alembic::gotchas::offline-limits   # offline mode cannot read the database: conditionals, data migrations, and anything reflective do not survive --sql
```

---

## Alembic: Tooling

```
topic::sqlalchemy::alembic::tools::cli                # the alembic CLI: revision, upgrade, current, history, and heads cover almost all daily use
topic::sqlalchemy::alembic::tools::pytest-alembic     # pytest-alembic: the standard migration tests as ready-made fixtures, including a single-head assertion
topic::sqlalchemy::alembic::tools::flask-migrate      # Flask-Migrate: Alembic behind `flask db`, with the app's config supplying the URL
topic::sqlalchemy::alembic::tools::alembic-utils      # alembic-utils: autogenerate support for views, functions, and triggers that core Alembic cannot see
topic::sqlalchemy::alembic::tools::enum-plugins       # plugins for the Postgres ENUM gap, so value additions become real migrations instead of production errors
topic::sqlalchemy::alembic::tools::ci                 # the pipeline as a tool: alembic check, a single-head assertion, and a base-to-head run on every build
topic::sqlalchemy::alembic::tools::schema-diff        # external schema-diff tools (migra, Atlas) as a review aid — independent confirmation that the migration says what you think
topic::sqlalchemy::alembic::tools::task-runner        # a Make or Task target wrapping the common invocations, so nobody points a migration at the wrong environment by hand
```

---

## Alembic: Real-World Patterns

```
topic::sqlalchemy::alembic::patterns::one-change      # one logical change per revision: reviewable, individually revertible, and comprehensible a year later
topic::sqlalchemy::alembic::patterns::review-checklist # a written migration review checklist: renames, locks, rewrites, backfills, indexes, and reversibility
topic::sqlalchemy::alembic::patterns::schema-first    # schema first and backwards-compatible, code second, cleanup a release later — the default sequence for every change
topic::sqlalchemy::alembic::patterns::rename-template # a written five-step template for renames, so the expand/contract sequence is followed rather than remembered
topic::sqlalchemy::alembic::patterns::guarded-ddl     # set lock_timeout and statement_timeout at the top of every migration: fail fast instead of taking the application down
topic::sqlalchemy::alembic::patterns::backfill-job    # schema change in Alembic, backfill in a resumable job, constraint in a later migration — three artifacts, three failure modes
topic::sqlalchemy::alembic::patterns::seed-separate   # reference and seed data as an idempotent seed step, not as a migration: it changes for different reasons and on a different cadence
topic::sqlalchemy::alembic::patterns::env-from-settings # env.py importing the application's settings module, so the database URL has exactly one definition
topic::sqlalchemy::alembic::patterns::naming-day-one  # adopt a MetaData naming convention on day one: retrofitting it renames every constraint in the database
topic::sqlalchemy::alembic::patterns::single-head-ci  # a CI check asserting one head, so branches are merged deliberately instead of discovered during a deploy
topic::sqlalchemy::alembic::patterns::version-visible # log and export the applied revision so every environment's schema version is observable without a database session
topic::sqlalchemy::alembic::patterns::runbook         # a runbook for the risky ones: expected duration, lock impact, abort criteria, and the fix-forward plan written before the deploy
topic::sqlalchemy::alembic::patterns::adoption        # the adoption sequence for an existing database: exclude, baseline, review, stamp, verify — in that order, once
```

---

## Bloom's Guidance

### Bloom's — the most common gap for SQLAlchemy and Alembic

SQLAlchemy and Alembic decks fill with `bloom::remember` cards because both surfaces are quotable — which loader
option, which cascade string, which session method, which CLI command, which `op.*` call. That knowledge is necessary
and almost useless on its own, because neither tool's difficulty is recall. The widest gap is `bloom::analyze`, and it
is specifically **diagnosis of behavior you did not write where it happened**: in the ORM it is temporal — a query
runs because an attribute was touched in a template, an INSERT because autoflush fired mid-construction, a SELECT
because commit expired everything — and in migrations it is silent — a rename that applied cleanly and lost a column,
two heads that git could not see, a migration that succeeded while the application timed out behind its lock.
`bloom::evaluate` is the gap that matters first for Alembic and last for the ORM: every dangerous migration is
syntactically perfect, so the question is "should this run, now, against this much data, while that code is still
deployed"; on the ORM side it shows up as ORM versus Core for a path, inheritance strategy, sync versus async, and how
much of the domain may know about persistence. `bloom::apply` is building a mapping, choosing loaders per query, owning
a transaction boundary, and sequencing a schema change — the five-step rename, the backfill split out, schema and code
ordered across releases. `bloom::understand` is narrow but carries everything above it: the unit of work, the identity
map, object states, the revision graph, and what autogenerate actually compares.

| Level               | Example card type                                                                                                                                      |
|---------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What is the difference between `flush()` and `commit()`?                                                                                               |
| `bloom::understand` | Why does `alembic upgrade head` fail when the project has two heads?                                                                                   |
| `bloom::apply`      | Map a parent/child pair with a delete-orphan cascade, then write a query that loads 100 parents and their children in exactly two statements           |
| `bloom::analyze`    | An endpoint emits 300 queries. The handler contains one `select()`. Enumerate the mechanisms that can produce the other 299 and how to tell them apart |
| `bloom::evaluate`   | A migration adds a NOT NULL column with a default to a 200M-row table. Evaluate the options and recommend a sequence with criteria                     |
