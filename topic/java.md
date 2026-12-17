# Java Tag Taxonomy

Tag taxonomy for the Java language, JVM, and standard library, following the
`topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::java` — all Java language knowledge lives under this single root.
Search with `tag:topic::java*` to find every card in the language.

**Scope:** The Java language, the JVM, and the standard library: syntax and types, OOP, generics, lambdas and
streams, collections, exceptions, I/O and NIO.2, concurrency, modules, JDBC, date/time, localization, annotations,
secure coding, and JVM internals, plus `v<N>::*` areas recording which release finalized each feature since Java 8. This
file is the hub of the Java ecosystem: frameworks, build tools, and test libraries each own their own root (see
Related files) and this file holds none of their leaves.

**Version:** Java SE 8 through Java SE 25, with the LTS releases 8, 11, 17, 21, and 25 as the targets. The `v8::*` …
`v25::*` tags name the release that finalized a feature; [Modern Java Features by
Version](#modern-java-features-by-version) says how to tag with them and how to select one release. Checked against
the OpenJDK JEP lists and the JDK 25 compiler (`javac --release 8` to `25`), 2026-12-17.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Concurrency, generics, and the streams API each justify a third level throughout.

**Related files:**

- `junit.md` — `topic::junit::*` owns JUnit 5: test structure, lifecycle, parameterized tests, extensions, platform
- `mockito.md` — `topic::mockito::*` owns mocking: stubbing, verification, spies, static mocking, strict mode
- `spring.md` — `topic::spring::*` owns all Spring projects: Boot, Security, Data, Batch, Integration, AI, Test
- `jakarta.md` — `topic::jakarta::*` owns the Jakarta EE platform: Persistence (JPA / Hibernate), CDI, JAX-RS, JTA, …
- `maven.md` — `topic::maven::*` owns the build lifecycle, dependency management, plugins, multi-module projects
- `sql.md` — `topic::sql::*` owns the SQL and the database's behavior, isolation levels included; this file keeps the
  JDBC API, with its transaction calls (`jdbc::*`)
- `regex.md` — `topic::regex::*` owns the pattern syntax; this file keeps `Pattern` and `Matcher` (`stdlib::regex`)
- `security.md` — `topic::security::app-attack::*` owns injection and deserialization as attacks; this file keeps how
  Java code is written against them (`security::*`)

---

## Table of Contents

- [Java Basics and Platform](#java-basics-and-platform)
- [Data Types, Variables and Operators](#data-types-variables-and-operators)
- [Control Flow](#control-flow)
- [Arrays](#arrays)
- [Methods and Encapsulation](#methods-and-encapsulation)
- [Object-Oriented Programming](#object-oriented-programming)
- [Generics](#generics)
- [Functional Programming and Lambdas](#functional-programming-and-lambdas)
- [Collections and Data Structures](#collections-and-data-structures)
- [Streams API](#streams-api)
- [Exception Handling and Assertions](#exception-handling-and-assertions)
- [Java I/O — Classic Streams](#java-io--classic-streams)
- [Java File I/O — NIO.2](#java-file-io--nio2)
- [Concurrency](#concurrency)
- [Java Platform Module System (JPMS)](#java-platform-module-system-jpms)
- [JDBC — Database Applications](#jdbc--database-applications)
- [Date and Time API](#date-and-time-api)
- [Localization](#localization)
- [Annotations](#annotations)
- [Secure Coding](#secure-coding)
- [JVM Internals](#jvm-internals)
- [Modern Java Features by Version](#modern-java-features-by-version)
- [Standard Library Extras](#standard-library-extras)
- [Bloom's Guidance](#blooms-guidance)

---

## Java Basics and Platform

```
topic::java::basics::platform          # JVM, JDK, JRE; bytecode, WORA
topic::java::basics::structure         # class structure, main(String[] args), package declarations, one public type per file
topic::java::basics::compile-run       # javac -d and -cp, java with a class name and args, class path, packages as directories
topic::java::basics::jar               # non-modular jars: jar --create, MANIFEST.MF Main-Class, java -jar, jars on the class path
topic::java::basics::source-launch     # java File.java without javac: single-file (11+), multi-file source programs (22+)
topic::java::basics::compact-source    # compact source files: no class declaration, implicitly declared class, implicit java.base import (25+)
topic::java::basics::instance-main     # instance main methods, main without args, which main the launcher picks (25+)
topic::java::basics::imports           # import statements, static imports, wildcard imports
topic::java::basics::module-import     # import module java.base: all exported packages on demand, ambiguous names (25+)
topic::java::basics::scope             # variable scope rules, shadowing, local vs instance vs static
topic::java::basics::gc                # object lifecycle, dereference by reassignment, GC eligibility
topic::java::basics::init-order        # static initializer, instance initializer, field init order, constructor chain
```

---

## Data Types, Variables and Operators

```
topic::java::types::primitives         # byte/short/int/long/float/double/boolean/char, sizes, defaults
topic::java::types::variables          # identifiers, declaring and initializing, definite assignment of locals, field defaults, primitive vs reference
topic::java::types::literals           # numeric literals: 0b, 0x, octal 0, underscores, L/f/d suffixes; char literals and escapes
topic::java::types::wrappers           # Boolean/Integer/Double etc., autoboxing, unboxing, caching (-128..127)
topic::java::types::casting            # widening, narrowing, numeric promotion in expressions, compound-assignment casts, casting references
topic::java::types::equality           # == vs equals() for Strings, wrappers, and other objects
topic::java::types::strings            # String immutability, intern pool, concatenation, switch on String
topic::java::types::strings::api       # charAt, substring, indexOf, split, join, format, strip/isBlank/repeat/lines (11+), indent/transform (12+), formatted (15+)
topic::java::types::text-blocks        # text blocks: """ delimiters, incidental whitespace, \ and \s escapes (15+)
topic::java::types::stringbuilder      # StringBuilder: append, insert, delete, reverse, capacity, repeat (21+)
topic::java::types::var                # local variable type inference (var, 10+), restrictions, lambda params (11+)
topic::java::types::operators          # arithmetic, bitwise, shift, relational, logical, ternary, precedence
topic::java::types::math-api           # Math.abs/floor/ceil/round/min/max/pow/random, clamp (21+), StrictMath
```

---

## Control Flow

```
topic::java::flow::if-else             # if/else, nested if, dangling else rule
topic::java::flow::switch-stmt         # classic switch statement, fall-through, default, switch on String/enum
topic::java::flow::switch-expr         # switch expression with arrow labels, yield (Java 14+)
topic::java::flow::switch-pattern      # type patterns in switch, when guards, case null, dominance, exhaustiveness (Java 21+)
topic::java::flow::loops               # while, do-while, for, enhanced for
topic::java::flow::break-continue      # break, continue, labeled break/continue
```

---

## Arrays

```
topic::java::arrays::one-dim           # declaration, instantiation, initialization, default values
topic::java::arrays::multi-dim         # rectangular and jagged arrays, index access
topic::java::arrays::algorithms        # Arrays.sort, binarySearch, copyOf, equals, compare and mismatch (9+), System.arraycopy
topic::java::arrays::covariance        # array covariance, ArrayStoreException, relation to generics
```

---

## Methods and Encapsulation

```
topic::java::methods::declaration      # return types, parameter passing, method signature
topic::java::methods::overloading      # overload resolution, widening vs boxing vs varargs priority
topic::java::methods::varargs          # varargs syntax, array under the hood, only one per method, last position
topic::java::methods::static           # static methods and fields, static blocks, class-level state
topic::java::methods::access           # private, default, protected, public — access rules cross-package
topic::java::methods::encapsulation    # encapsulation principle, getters/setters, immutable objects
topic::java::methods::pass-by-value    # primitives copied, references copied (not objects); effect on callers
```

---

## Object-Oriented Programming

```
topic::java::oop::classes               # class declaration, instance fields, constructors, default constructor, this(), super(), constructor chaining
topic::java::oop::flexible-constructors # statements before super()/this(), what they may not reference, validating arguments first (25+)
topic::java::oop::final                 # final classes, methods, fields, and variables; blank finals; effectively final
topic::java::oop::inheritance           # extends, override rules (access, covariant return, checked exceptions), hiding vs overriding
topic::java::oop::composition           # composition vs inheritance, has-a vs is-a, delegation
topic::java::oop::polymorphism          # dynamic dispatch, reference type vs object type, casting, ClassCastException
topic::java::oop::instanceof            # classic instanceof check and cast
topic::java::oop::instanceof-pattern    # pattern matching instanceof (Java 16+), binding variable, flow scope
topic::java::oop::abstract              # abstract class and abstract methods, partial implementation
topic::java::oop::interfaces            # interface contract, default methods, static methods, private methods (9+)
topic::java::oop::functional-iface      # @FunctionalInterface identification, SAM type
topic::java::oop::enums                 # enum fields/methods/constructors, values()/ordinal()/valueOf()
topic::java::oop::object-methods        # equals()/hashCode() contract, toString(), clone() — from Object
topic::java::oop::inner-classes         # static nested, inner (non-static), local, anonymous — scoping rules; static members in inner classes (16+)
topic::java::oop::records               # record declaration, canonical/compact constructors, accessor methods (16+)
topic::java::oop::records-patterns      # record deconstruction patterns in instanceof and switch, nested patterns (Java 21+)
topic::java::oop::sealed                # sealed class/interface, permits clause, exhaustive switch (17+)
topic::java::oop::immutable             # immutable class design, defensive copying, final fields
topic::java::oop::singleton             # singleton pattern (eager, lazy, enum-based), thread safety
topic::java::oop::design-patterns       # factory, builder, strategy, observer, decorator — GoF patterns
```

---

## Generics

```
topic::java::generics::basics          # type parameters, generic classes and methods, type inference (<>), <> with anonymous classes (9+)
topic::java::generics::bounds          # upper bounded <? extends T>, lower bounded <? super T>, PECS
topic::java::generics::wildcards       # unbounded ?, wildcard capture, usage restrictions
topic::java::generics::erasure         # type erasure, raw types, reifiable types, heap pollution
topic::java::generics::variance        # invariance of generics, covariant arrays pitfall
topic::java::generics::recursive       # recursive bounds <T extends Comparable<T>>
```

---

## Functional Programming and Lambdas

```
topic::java::functional::lambdas       # lambda syntax, target typing, effectively final capture
topic::java::functional::method-ref    # static, instance, constructor, arbitrary-instance method references
topic::java::functional::interfaces    # Function, Predicate, Consumer, Supplier, UnaryOperator, BinaryOperator
topic::java::functional::primitive     # IntFunction, LongPredicate, DoubleConsumer, ToIntFunction etc.
topic::java::functional::binary        # BiFunction, BiPredicate, BiConsumer
topic::java::functional::composition   # andThen, compose, Predicate.and/or/negate, Predicate.not (11+), Function chaining
topic::java::functional::optional      # Optional: of/ofNullable/empty, map/flatMap/filter, orElse/orElseGet/orElseThrow, ifPresent, isEmpty (11+)
topic::java::functional::unnamed-vars  # unnamed variables and patterns _ in lambdas, catch clauses, loops, record patterns (finalized Java 22)
```

---

## Collections and Data Structures

```
topic::java::collections::interfaces   # Iterable, Collection, List, Set, Queue, Deque, Map hierarchy
topic::java::collections::iteration    # Iterator, ListIterator, forEach, removeIf, replaceAll, ConcurrentModificationException
topic::java::collections::list         # ArrayList, LinkedList — time complexity, when to prefer each; remove(int) vs remove(Object), subList, Arrays.asList
topic::java::collections::set          # HashSet, LinkedHashSet, TreeSet — ordering and complexity
topic::java::collections::map          # HashMap, LinkedHashMap, TreeMap — iteration, entry access
topic::java::collections::map::impl    # HashMap internals, treeify threshold, load factor
topic::java::collections::map::ops     # getOrDefault, putIfAbsent, merge, compute, computeIfAbsent, computeIfPresent
topic::java::collections::navigable    # NavigableSet and NavigableMap: floor, ceiling, higher, lower, headSet/tailSet, descending views
topic::java::collections::deque        # ArrayDeque as stack/queue, Deque operations
topic::java::collections::queue        # PriorityQueue, natural ordering, Comparator-based ordering
topic::java::collections::immutable    # List.of, Map.of, Set.of (9+), copyOf (10+), Collections.unmodifiableXxx; null and duplicate handling
topic::java::collections::sequenced    # SequencedCollection, SequencedMap, reversed() view (Java 21+)
topic::java::collections::comparator   # Comparator.comparing, thenComparing, reversed, naturalOrder
topic::java::collections::comparable   # Comparable.compareTo contract, natural ordering
topic::java::collections::algorithms   # Collections.sort, binarySearch, shuffle, frequency
```

---

## Streams API

```
topic::java::streams::pipeline         # source → intermediate → terminal; lazy evaluation, short-circuit
topic::java::streams::creation         # Stream.of, Arrays.stream, IntStream.range, Collection.stream, generate, iterate, Stream.concat
topic::java::streams::intermediate     # map, filter, flatMap, sorted, distinct, limit, skip, peek, mapMulti (16+)
topic::java::streams::intermediate::v9 # takeWhile, dropWhile, iterate(seed, hasNext, step) (Java 9+)
topic::java::streams::terminal         # collect, reduce (three forms), count, min/max, forEach, findFirst/findAny, anyMatch/allMatch/noneMatch
topic::java::streams::terminal::tolist # Stream.toList() shorthand (Java 16+)
topic::java::streams::collectors       # Collectors.groupingBy, partitioningBy, joining, toMap, counting, filtering/flatMapping (9+), teeing (12+)
topic::java::streams::primitive        # IntStream, LongStream, DoubleStream, sum/average/range, mapToInt/mapToObj, boxed(), summaryStatistics()
topic::java::streams::optional         # Optional integration: stream(), or(), ifPresentOrElse (9+)
topic::java::streams::parallel         # parallel(), ForkJoinPool, reduction associativity, thread safety
topic::java::streams::gatherers        # Stream.gather(), Gatherers.windowFixed/windowSliding/fold/scan/mapConcurrent, custom Gatherer (Java 24+)
```

---

## Exception Handling and Assertions

```
topic::java::exceptions::hierarchy     # Throwable → Error vs Exception → checked vs unchecked
topic::java::exceptions::try-catch     # try/catch/finally, multi-catch, exception flow rules
topic::java::exceptions::throw         # throw vs throws, handle-or-declare rule, rethrowing, stack traces
topic::java::exceptions::try-with-res  # try-with-resources, AutoCloseable vs Closeable, close order, suppressed exceptions, existing variables as resources (9+)
topic::java::exceptions::custom        # custom exception classes, checked vs unchecked design choice
topic::java::exceptions::common        # NullPointerException and its helpful messages (14+), ArrayIOOBE, ClassCastException, ArithmeticException
topic::java::exceptions::assertions    # assert statement, -ea flag, when NOT to use assertions
```

---

## Java I/O — Classic Streams

```
topic::java::io::streams               # InputStream/OutputStream, Reader/Writer — byte vs character; read() returning -1, mark/reset/skip
topic::java::io::buffered              # BufferedReader/Writer, BufferedInputStream/OutputStream, flush()
topic::java::io::file-class            # java.io.File: exists, isDirectory, mkdirs, listFiles, renameTo, delete, toPath
topic::java::io::file-streams          # FileReader/FileWriter, FileInputStream/FileOutputStream; default charset (UTF-8 since 18)
topic::java::io::print-streams         # PrintStream, PrintWriter, System.out/err/in; println, printf, format specifiers
topic::java::io::serialization         # Serializable, serialVersionUID, transient, ObjectInputStream/ObjectOutputStream
topic::java::io::serialization::custom # readObject/writeObject customization, Externalizable
topic::java::io::console-api           # System.console(), Console.readLine/readPassword/printf, Locale overloads (23+), java.lang.IO (25+)
```

---

## Java File I/O — NIO.2

```
topic::java::nio::path                 # Path interface, Path.of (11+), Paths.get, absolute vs relative, resolve, relativize, normalize, subpath, toRealPath
topic::java::nio::files                # Files utility: exists, createDirectories, copy, move, delete, readAllLines/readAllBytes, readString/writeString (11+), mismatch (12+)
topic::java::nio::options              # StandardCopyOption, StandardOpenOption, LinkOption.NOFOLLOW_LINKS, FileVisitOption.FOLLOW_LINKS
topic::java::nio::attributes           # BasicFileAttributes, attribute views, FileTime, isDirectory, isRegularFile, size
topic::java::nio::directory            # Files.list, Files.walk, Files.find, maxDepth, DirectoryStream, walkFileTree and FileVisitor
topic::java::nio::stream-api           # NIO.2 + Streams: Files.lines, Files.walk as Stream<Path>
```

---

## Concurrency

```
topic::java::concurrency::threads           # Thread, Runnable, Callable, start/run distinction, daemon threads
topic::java::concurrency::lifecycle         # thread states: NEW/RUNNABLE/BLOCKED/WAITING/TIMED_WAITING/TERMINATED; sleep, join, interrupt
topic::java::concurrency::problems          # deadlock, starvation, livelock, race condition — identification
topic::java::concurrency::sync              # synchronized keyword, intrinsic lock, wait/notify/notifyAll
topic::java::concurrency::volatile          # volatile visibility guarantee, happens-before, NOT atomic
topic::java::concurrency::atomic            # AtomicInteger, AtomicReference, AtomicLong, CAS operation
topic::java::concurrency::locks             # Lock, ReentrantLock, ReadWriteLock, tryLock, StampedLock
topic::java::concurrency::executor          # ExecutorService, Executors factory, ThreadPoolExecutor, submit, invokeAll/invokeAny, ScheduledExecutorService, shutdown, close() (19+)
topic::java::concurrency::future            # Future, Callable.call, get(), cancel(), isDone(), resultNow() and state() (19+)
topic::java::concurrency::completable       # CompletableFuture: thenApply, thenCompose, exceptionally, allOf
topic::java::concurrency::collections       # ConcurrentHashMap, ConcurrentSkipListMap, CopyOnWriteArrayList, BlockingQueue, Collections.synchronizedXxx
topic::java::concurrency::barriers          # CountDownLatch, CyclicBarrier, Semaphore, Phaser
topic::java::concurrency::fork-join         # ForkJoinPool, RecursiveTask, RecursiveAction, work-stealing
topic::java::concurrency::parallel-streams  # parallel streams, reduction requirements, performance tradeoffs
topic::java::concurrency::virtual           # virtual threads, Thread.ofVirtual(), newVirtualThreadPerTaskExecutor() (Java 21+); structured concurrency (preview)
topic::java::concurrency::virtual::pinning  # virtual thread pinning on synchronized (Java 21 to 23)
topic::java::concurrency::virtual::unpinned # pinning eliminated with synchronized (Java 24+)
topic::java::concurrency::scoped-values     # ScopedValue.where(...).run/call, immutable context for callees, vs ThreadLocal (Java 25+)
topic::java::concurrency::memory-model      # JMM happens-before rules, visibility, reordering
```

---

## Java Platform Module System (JPMS)

```
topic::java::modules::basics           # module-info.java, requires, requires transitive/static, exports, exports … to, opens directives
topic::java::modules::jdk              # the modular JDK: java.base, java.se, java.sql, jdk.* modules; what is required implicitly
topic::java::modules::types            # named, unnamed, automatic modules — migration scenarios
topic::java::modules::services         # provides…with, uses — ServiceLoader pattern
topic::java::modules::reflection       # opens for deep reflection, open modules, qualified opens
topic::java::modules::cli              # --module-path, --module, --add-modules, --add-exports, --add-opens flags
topic::java::modules::inspect          # jdeps, --list-modules, --describe-module, jmod describe
topic::java::modules::packaging        # modular jars, runtime images via jlink, jmods
topic::java::modules::migration        # classpath vs module path, split packages, cyclic dependencies, top-down vs bottom-up
```

---

## JDBC — Database Applications

```
topic::java::jdbc::core-interfaces     # Driver, Connection, Statement, PreparedStatement, ResultSet
topic::java::jdbc::connection          # DriverManager, JDBC URL format, getConnection()
topic::java::jdbc::queries             # executeQuery, executeUpdate, execute(); iterating ResultSet, reading columns
topic::java::jdbc::prepared            # PreparedStatement: ? parameters from index 1, setXxx, setNull, reuse, addBatch/executeBatch
topic::java::jdbc::callable            # CallableStatement: {call ...} syntax, IN, OUT, and INOUT parameters, registerOutParameter
topic::java::jdbc::transactions        # setAutoCommit(false), commit, rollback, Savepoint
topic::java::jdbc::resources           # closing Connection/Statement/ResultSet; try-with-resources
```

---

## Date and Time API

```
topic::java::datetime::basics          # LocalDate, LocalTime, LocalDateTime, ZonedDateTime, Instant
topic::java::datetime::creation        # of(), now(), parse(), with() modifier methods
topic::java::datetime::periods         # Period (date-based), Duration (time-based), arithmetic
topic::java::datetime::temporal        # TemporalUnit, ChronoUnit, TemporalAmount, plus/minus operations
topic::java::datetime::formatting      # DateTimeFormatter, predefined constants, custom pattern strings, parsing
topic::java::datetime::timezones       # ZoneId, ZoneOffset, daylight saving transitions
topic::java::datetime::instant         # Instant, epoch second/nano, Instant.until(Instant) (Java 23+)
```

---

## Localization

```
topic::java::i18n::locale              # Locale.of (19+) and the older constructors, IETF tags, setDefault, Locale.Category, Locale.Builder
topic::java::i18n::resource-bundles    # ResourceBundle, ListResourceBundle, PropertyResourceBundle, lookup chain
topic::java::i18n::properties-file     # .properties file format, reading via ResourceBundle or Properties
topic::java::i18n::number-format       # NumberFormat, getCurrencyInstance, getPercentInstance, parse, DecimalFormat, compact (12+), setStrict (23+)
topic::java::i18n::date-format         # DateTimeFormatter with Locale, FormatStyle constants, ofLocalizedPattern (19+)
topic::java::i18n::message-format      # MessageFormat, argument placeholders, compound messages, ListFormat (22+)
```

---

## Annotations

```
topic::java::annotations::basics       # @interface syntax, element types, default values, value() and array elements, constants
topic::java::annotations::meta         # @Retention, @Target, @Documented, @Inherited, @Repeatable
topic::java::annotations::standard     # @Override, @Deprecated and its since/forRemoval (9+), @SuppressWarnings, @FunctionalInterface, @SafeVarargs
topic::java::annotations::processing   # reflection access: getAnnotation, getDeclaredAnnotations, AnnotatedElement
```

---

## Secure Coding

```
topic::java::security::threats             # denial of service (unclosed resources, oversized input, overflow), code and SQL injection, input validation
topic::java::security::data-integrity      # avoiding mutable exposure, defensive copies, StringBuilder misuse
topic::java::security::confidential        # sensitive data: char[] for passwords, clearing memory, nothing secret in logs, exceptions, or toString
topic::java::security::object-construction # sensitive objects: final classes and methods, private constructors, no overridable calls in constructors
topic::java::security::serialization       # serialPersistentFields, readResolve/writeReplace, validation in readObject, ObjectInputFilter
topic::java::security::policies            # SecurityManager, policy files, AccessController.doPrivileged; deprecated for removal in 17, disabled in 24
topic::java::security::filesystems         # restricting file access, Path traversal prevention
topic::java::security::keystore            # java.security.KeyStore, JKS vs PKCS12 (default type since Java 9), .jks / .p12 / .pfx files, private key and trusted certificate entries, truststore and cacerts, keytool
```

---

## JVM Internals

Background for performance tuning and debugging: how the JVM loads, stores, collects, and compiles code.

```
topic::java::jvm::class-loading        # bootstrap/platform/app classloader, delegation model
topic::java::jvm::memory               # heap, metaspace, stack, PC register, native method stack
topic::java::jvm::gc                   # GC roots, reachability, generational hypothesis
topic::java::jvm::gc::collectors       # Serial, Parallel, G1, ZGC, Shenandoah — pause goals
topic::java::jvm::jit                  # JIT, tiered compilation, C1/C2, method inlining, deopt
topic::java::jvm::bytecode             # .class format, javap, instrumentation basics
topic::java::jvm::performance          # JMH, JFR, GC tuning principles, heap sizing
```

---

## Modern Java Features by Version

Cross-reference tags for the release that finalized each feature; a preview does not count. The long-term support
releases are 8, 11, 17, 21, and 25, and the blocks below follow them: each one lists what is new since the LTS
release before it.

**A card about something newer than Java 8 carries two kinds of tags**: its topical tag (`topic::java::oop::records`)
and the `v<N>` tag of the release that finalized it (`topic::java::v16::records`). When no leaf fits, it takes the
release alone (`topic::java::v16`). A card with no `v9` or later tag holds for Java 8 too.

**To select the cards of one release**, take the topical tags and leave out the `v<N>` tags of every later release.
The topical tags alone are not enough: `types::strings::api` holds methods from 8, 11, 12, and 15.

| Java release | Add to the search                                                                                                                                                                 |
|--------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 8            | `-tag:topic::java::v9 -tag:topic::java::v1* -tag:topic::java::v2*`                                                                                                                |
| 11           | `-tag:topic::java::v12 -tag:topic::java::v14 -tag:topic::java::v15 -tag:topic::java::v16 -tag:topic::java::v17 -tag:topic::java::v18 -tag:topic::java::v19 -tag:topic::java::v2*` |
| 17           | `-tag:topic::java::v18 -tag:topic::java::v19 -tag:topic::java::v2*`                                                                                                               |
| 21           | `-tag:topic::java::v22 -tag:topic::java::v23 -tag:topic::java::v24 -tag:topic::java::v25`                                                                                         |
| 25           | nothing: every release up to 25 belongs                                                                                                                                           |

Some content stops at a later release instead, and its comment says so: `concurrency::virtual::pinning` (21 to 23) and
`security::policies` (disabled in 24). Leave those tags out for a release where they no longer hold.

### Java 8

```
topic::java::v8::lambdas         # lambda expressions — headline Java 8 feature
topic::java::v8::streams         # Stream API introduction
topic::java::v8::datetime        # java.time package (JSR 310)
topic::java::v8::default-methods # default/static interface methods
topic::java::v8::optional        # Optional<T> introduction
```

### Java 9 to 11

```
topic::java::v9::modules              # JPMS (Project Jigsaw)
topic::java::v9::interface-private    # private interface methods
topic::java::v9::stream-api           # takeWhile, dropWhile, Stream.iterate/ofNullable, Collectors.filtering/flatMapping
topic::java::v9::optional             # Optional.stream(), or(), ifPresentOrElse
topic::java::v9::collection-factories # List.of, Set.of, Map.of, Map.ofEntries
topic::java::v9::try-with-res         # effectively final variables as resources in try-with-resources
topic::java::v9::diamond-anonymous    # diamond operator with anonymous classes
topic::java::v9::safevarargs-private  # @SafeVarargs on private methods
topic::java::v9::underscore           # _ alone is no longer a legal identifier
topic::java::v9::arrays-compare       # Arrays.compare, Arrays.mismatch, range versions of Arrays.equals
topic::java::v9::io-api               # InputStream.readAllBytes, readNBytes, transferTo
topic::java::v9::time-api             # LocalDate.datesUntil, Duration.toXxxPart
topic::java::v9::completable          # CompletableFuture.orTimeout, completeOnTimeout
topic::java::v9::i18n-defaults        # CLDR locale data by default, .properties bundles read as UTF-8
topic::java::v9::deprecated-attrs     # since and forRemoval on @Deprecated
topic::java::v9::deprecations         # wrapper constructors (new Integer(5)) and Object.finalize() deprecated

topic::java::v10::var                 # local variable type inference (var)
topic::java::v10::copy-of             # List.copyOf, Set.copyOf, Map.copyOf, Collectors.toUnmodifiableList/Set/Map
topic::java::v10::optional            # Optional.orElseThrow() without arguments

topic::java::v11::string-api          # isBlank, strip, repeat, lines, stripLeading/Trailing
topic::java::v11::files-api           # Files.readString, Files.writeString, Path.of
topic::java::v11::var-lambdas         # var in lambda parameters (for annotation support)
topic::java::v11::source-launch       # running a single source file with java File.java
topic::java::v11::predicate-not       # Predicate.not
topic::java::v11::optional            # Optional.isEmpty
topic::java::v11::to-array            # Collection.toArray(String[]::new)
```

### Java 12 to 17

```
topic::java::v12::teeing               # Collectors.teeing
topic::java::v12::string-api           # String.indent, String.transform
topic::java::v12::number-compact       # NumberFormat.getCompactNumberInstance, CompactNumberFormat
topic::java::v12::files-mismatch       # Files.mismatch

topic::java::v14::switch-expr          # switch expressions finalized (arrow labels, yield)
topic::java::v14::helpful-npe          # NullPointerException messages that name what was null

topic::java::v15::text-blocks          # text blocks finalized (triple quotes, indent stripping)
topic::java::v15::string-api           # String.formatted, stripIndent, translateEscapes

topic::java::v16::records              # record classes finalized
topic::java::v16::instanceof-pattern   # pattern matching instanceof finalized
topic::java::v16::stream-tolist        # Stream.toList() added
topic::java::v16::stream-mapmulti      # Stream.mapMulti
topic::java::v16::inner-static         # static members in inner classes; local interfaces, enums, and records

topic::java::v17::sealed               # sealed classes and interfaces finalized
topic::java::v17::strong-encapsulation # JDK internals strongly encapsulated, --illegal-access no longer works
topic::java::v17::security-manager     # Security Manager deprecated for removal
```

### Java 18 to 21

```
topic::java::v18::utf8-default           # UTF-8 is the default charset on every platform
topic::java::v18::finalization           # finalization deprecated for removal

topic::java::v19::locale-of              # Locale.of added, Locale constructors deprecated
topic::java::v19::executor-close         # ExecutorService is AutoCloseable: close() waits for its tasks
topic::java::v19::future-state           # Future.state, resultNow, exceptionNow
topic::java::v19::thread-duration        # Thread.sleep(Duration), Thread.join(Duration)
topic::java::v19::localized-pattern      # DateTimeFormatter.ofLocalizedPattern

topic::java::v21::pattern-switch         # switch pattern matching with guards finalized
topic::java::v21::record-patterns        # record deconstruction patterns in instanceof and switch finalized
topic::java::v21::sequenced              # SequencedCollection, SequencedMap finalized
topic::java::v21::virtual-threads        # virtual threads finalized (Project Loom)
topic::java::v21::structured-concurrency # StructuredTaskScope: preview API since 21, still not final in 25
topic::java::v21::string-api             # String.splitWithDelimiters, indexOf with a range, StringBuilder.repeat
topic::java::v21::math-clamp             # Math.clamp
```

### Java 22 to 25

```
topic::java::v22::unnamed-vars          # unnamed variables and patterns (_) finalized
topic::java::v22::source-launch         # running a program of several source files with java Main.java
topic::java::v22::list-format           # java.text.ListFormat

topic::java::v23::console-locale        # Console.readLine/format with Locale parameter
topic::java::v23::instant-until         # Instant.until(Instant) added
topic::java::v23::number-strict         # NumberFormat.setStrict: strict parsing

topic::java::v24::stream-gatherers      # Stream.gather() with Gatherer API finalized
topic::java::v24::virtual-unpinned      # virtual threads no longer pin on synchronized
topic::java::v24::security-manager      # Security Manager permanently disabled

topic::java::v25::scoped-values         # ScopedValue finalized
topic::java::v25::module-import         # module import declarations (import module java.base) finalized
topic::java::v25::compact-source        # compact source files finalized
topic::java::v25::instance-main         # instance main methods and the new launch rules finalized
topic::java::v25::flexible-constructors # flexible constructor bodies: statements before super()/this() finalized
topic::java::v25::io-class              # java.lang.IO: println, print, readln
```

---

## Standard Library Extras

```
topic::java::stdlib::math              # Math, BigDecimal, BigInteger, rounding modes
topic::java::stdlib::regex             # Pattern, Matcher, groups, named groups, lookahead/lookbehind
topic::java::stdlib::reflection        # Class<T>, Method, Field, Constructor, getAnnotation, setAccessible
topic::java::stdlib::logging           # java.util.logging: Logger, Level, Handler, Formatter, logging.properties
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Java

Java decks tend to be overweight on `bloom::remember` and underweight on
`bloom::apply` and `bloom::analyze`. Concurrency, generics, and the newer
pattern matching features are where shallow knowledge is most dangerous, and
predicting the output of tricky code (shadowing, initialization order, overload
resolution) is the analysis skill decks most often miss.

| Level               | Example card type                                                                                        |
|---------------------|----------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What is the contract between `equals()` and `hashCode()`?                                                |
| `bloom::understand` | Why does type erasure prevent `List<String>` from being distinguishable from `List<Integer>` at runtime? |
| `bloom::apply`      | Implement a thread-safe counter without `synchronized`, using `AtomicLong`                               |
| `bloom::analyze`    | Identify the race condition in this code and explain which JMM rule it violates                          |
| `bloom::evaluate`   | Should this shared state use `volatile`, `AtomicReference`, or `synchronized`? Justify the tradeoffs     |
