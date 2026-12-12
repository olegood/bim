# Java Tag Taxonomy

Tag taxonomy for the Java language, JVM, and standard library, following the
`topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::java` — all Java language knowledge lives under this single root.
Search with `tag:topic::java*` to find every card in the language.

**Scope:** The Java language, the JVM, and the standard library: syntax and types, OOP, generics, lambdas and
streams, collections, exceptions, I/O and NIO.2, concurrency, modules, JDBC, date/time, localization, annotations,
secure coding, and JVM internals, plus a `v<N>::*` area recording which release finalized each modern feature. This
file is the hub of the Java ecosystem: frameworks, build tools, and test libraries each own their own root (see
Related files) and this file holds none of their leaves.

**Version:** Java SE 8 through Java SE 25; the `v8::*` … `v24::*` tags name the release that finalized a feature.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Concurrency, generics, and the streams API each justify a third level throughout.

**Related files:**

- `junit.md` — `topic::junit::*` owns JUnit 5: test structure, lifecycle, parameterized tests, extensions, platform
- `mockito.md` — `topic::mockito::*` owns mocking: stubbing, verification, spies, static mocking, strict mode
- `spring.md` — `topic::spring::*` owns all Spring projects: Boot, Security, Data, Batch, Integration, AI, Test
- `jakarta.md` — `topic::jakarta::*` owns the Jakarta EE platform: Persistence (JPA / Hibernate), CDI, JAX-RS, JTA, …
- `maven.md` — `topic::maven::*` owns the build lifecycle, dependency management, plugins, multi-module projects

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
topic::java::basics::structure         # class structure, main(), package declarations
topic::java::basics::imports           # import statements, static imports, wildcard imports
topic::java::basics::scope             # variable scope rules, shadowing, local vs instance vs static
topic::java::basics::gc                # object lifecycle, dereference by reassignment, GC eligibility
topic::java::basics::init-order        # static initializer, instance initializer, field init order, constructor chain
```

---

## Data Types, Variables and Operators

```
topic::java::types::primitives         # byte/short/int/long/float/double/boolean/char, sizes, defaults
topic::java::types::wrappers           # Boolean/Integer/Double etc., autoboxing, unboxing, caching (-128..127)
topic::java::types::casting            # widening, narrowing, casting primitives and references
topic::java::types::strings            # String immutability, intern pool, switch on String, text blocks (11+)
topic::java::types::strings::api       # charAt, substring, indexOf, split, join, repeat, strip, formatted, indent
topic::java::types::stringbuilder      # StringBuilder: append, insert, delete, reverse, capacity
topic::java::types::var                # local variable type inference (var), restrictions, lambda params (11+)
topic::java::types::operators          # arithmetic, bitwise, shift, relational, logical, ternary, precedence
topic::java::types::math-api           # Math.abs/floor/ceil/round/min/max/pow/random, StrictMath
```

---

## Control Flow

```
topic::java::flow::if-else             # if/else, nested if, dangling else rule
topic::java::flow::switch-stmt         # classic switch statement, fall-through, default, switch on String/enum
topic::java::flow::switch-expr         # switch expression with arrow labels, yield (Java 14+)
topic::java::flow::loops               # while, do-while, for, enhanced for
topic::java::flow::break-continue      # break, continue, labeled break/continue
```

---

## Arrays

```
topic::java::arrays::one-dim           # declaration, instantiation, initialization, default values
topic::java::arrays::multi-dim         # rectangular and jagged arrays, index access
topic::java::arrays::algorithms        # Arrays.sort, Arrays.binarySearch, Arrays.copyOf, System.arraycopy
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
topic::java::oop::classes              # class declaration, constructors, this(), super(), constructor chaining
topic::java::oop::inheritance          # extends, method overriding, covariant return, hiding vs overriding
topic::java::oop::polymorphism         # dynamic dispatch, reference type vs object type, casting, ClassCastException
topic::java::oop::instanceof           # classic instanceof check and cast
topic::java::oop::instanceof-pattern   # pattern matching instanceof (Java 16+), binding variable, flow scope
topic::java::oop::abstract             # abstract class and abstract methods, partial implementation
topic::java::oop::interfaces           # interface contract, default methods, static methods, private methods (9+)
topic::java::oop::functional-iface     # @FunctionalInterface identification, SAM type
topic::java::oop::enums                # enum fields/methods/constructors, values()/ordinal()/valueOf()
topic::java::oop::object-methods       # equals()/hashCode() contract, toString(), clone() — from Object
topic::java::oop::inner-classes        # static nested, inner (non-static), local, anonymous — scoping rules
topic::java::oop::records              # record declaration, canonical/compact constructors, accessor methods (16+)
topic::java::oop::records-patterns     # record deconstruction patterns in switch (Java 21+)
topic::java::oop::sealed               # sealed class/interface, permits clause, exhaustive switch (17+)
topic::java::oop::immutable            # immutable class design, defensive copying, final fields
topic::java::oop::singleton            # singleton pattern (eager, lazy, enum-based), thread safety
topic::java::oop::design-patterns      # factory, builder, strategy, observer, decorator — GoF patterns
```

---

## Generics

```
topic::java::generics::basics          # type parameters, generic classes and methods, type inference (<>)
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
topic::java::functional::composition   # andThen, compose, Predicate.and/or/negate, Function chaining
topic::java::functional::optional      # Optional: of/ofNullable/empty, map/flatMap/filter, orElse/ifPresent
topic::java::functional::unnamed-vars  # unnamed variables _ in lambdas and catch clauses (finalized Java 22)
```

---

## Collections and Data Structures

```
topic::java::collections::interfaces   # Iterable, Collection, List, Set, Queue, Deque, Map hierarchy
topic::java::collections::list         # ArrayList, LinkedList — time complexity, when to prefer each
topic::java::collections::set          # HashSet, LinkedHashSet, TreeSet — ordering and complexity
topic::java::collections::map          # HashMap, LinkedHashMap, TreeMap — iteration, entry access
topic::java::collections::map::impl    # HashMap internals, treeify threshold, load factor
topic::java::collections::deque        # ArrayDeque as stack/queue, Deque operations
topic::java::collections::queue        # PriorityQueue, natural ordering, Comparator-based ordering
topic::java::collections::immutable    # List.of, Map.of, Set.of, Collections.unmodifiableXxx, copyOf
topic::java::collections::sequenced    # SequencedCollection, SequencedMap, reversed() view (Java 21+)
topic::java::collections::comparator   # Comparator.comparing, thenComparing, reversed, naturalOrder
topic::java::collections::comparable   # Comparable.compareTo contract, natural ordering
topic::java::collections::algorithms   # Collections.sort, binarySearch, shuffle, frequency
```

---

## Streams API

```
topic::java::streams::pipeline         # source → intermediate → terminal; lazy evaluation, short-circuit
topic::java::streams::creation         # Stream.of, Arrays.stream, IntStream.range, Collection.stream
topic::java::streams::intermediate     # map, filter, flatMap, sorted, distinct, limit, skip, peek
topic::java::streams::intermediate::v9 # takeWhile, dropWhile, iterate(seed, hasNext, step) (Java 9+)
topic::java::streams::terminal         # collect, reduce, count, findFirst/findAny, anyMatch/allMatch/noneMatch
topic::java::streams::terminal::tolist # Stream.toList() shorthand (Java 16+)
topic::java::streams::collectors       # Collectors.groupingBy, partitioningBy, joining, toMap, counting, teeing
topic::java::streams::primitive        # IntStream, LongStream, DoubleStream, sum/average/range, boxed()
topic::java::streams::optional         # Optional integration: stream(), or(), ifPresentOrElse (9+)
topic::java::streams::parallel         # parallel(), ForkJoinPool, reduction associativity, thread safety
topic::java::streams::gatherers        # Stream.gather(), Gatherer API for custom intermediate ops (Java 24+)
```

---

## Exception Handling and Assertions

```
topic::java::exceptions::hierarchy     # Throwable → Error vs Exception → checked vs unchecked
topic::java::exceptions::try-catch     # try/catch/finally, multi-catch, exception flow rules
topic::java::exceptions::try-with-res  # try-with-resources, AutoCloseable, suppressed exceptions
topic::java::exceptions::custom        # custom exception classes, checked vs unchecked design choice
topic::java::exceptions::common        # NullPointerException, ArrayIOOBE, ClassCastException, ArithmeticException
topic::java::exceptions::assertions    # assert statement, -ea flag, when NOT to use assertions
```

---

## Java I/O — Classic Streams

```
topic::java::io::streams               # InputStream/OutputStream, Reader/Writer — byte vs character
topic::java::io::buffered              # BufferedReader/Writer, BufferedInputStream/OutputStream, flush()
topic::java::io::file-streams          # FileReader/FileWriter, FileInputStream/FileOutputStream
topic::java::io::print-streams         # PrintWriter, System.out/err, console read/write
topic::java::io::serialization         # Serializable, serialVersionUID, transient, ObjectInputStream/ObjectOutputStream
topic::java::io::serialization::custom # readObject/writeObject customization, Externalizable
topic::java::io::console-api           # Console class methods; format with Locale (Console.readLine, Java 23+)
```

---

## Java File I/O — NIO.2

```
topic::java::nio::path                 # Path interface, Path.of, Paths.get, absolute vs relative, normalize
topic::java::nio::files                # Files utility: exists, copy, move, delete, readAllBytes/String, writeString
topic::java::nio::attributes           # BasicFileAttributes, FileTime, isDirectory, isRegularFile, size
topic::java::nio::directory            # Files.list, Files.walk, Files.find, maxDepth, DirectoryStream
topic::java::nio::stream-api           # NIO.2 + Streams: Files.lines, Files.walk as Stream<Path>
```

---

## Concurrency

```
topic::java::concurrency::threads      # Thread, Runnable, Callable, start/run distinction, daemon threads
topic::java::concurrency::lifecycle    # thread states: NEW/RUNNABLE/BLOCKED/WAITING/TIMED_WAITING/TERMINATED
topic::java::concurrency::problems     # deadlock, starvation, livelock, race condition — identification
topic::java::concurrency::sync         # synchronized keyword, intrinsic lock, wait/notify/notifyAll
topic::java::concurrency::volatile     # volatile visibility guarantee, happens-before, NOT atomic
topic::java::concurrency::atomic       # AtomicInteger, AtomicReference, AtomicLong, CAS operation
topic::java::concurrency::locks        # Lock, ReentrantLock, ReadWriteLock, tryLock, StampedLock
topic::java::concurrency::executor     # ExecutorService, Executors factory, ThreadPoolExecutor, shutdown
topic::java::concurrency::future       # Future, Callable.call, get(), cancel(), isDone()
topic::java::concurrency::completable  # CompletableFuture: thenApply, thenCompose, exceptionally, allOf
topic::java::concurrency::collections  # ConcurrentHashMap, CopyOnWriteArrayList, BlockingQueue
topic::java::concurrency::barriers     # CountDownLatch, CyclicBarrier, Semaphore, Phaser
topic::java::concurrency::fork-join    # ForkJoinPool, RecursiveTask, RecursiveAction, work-stealing
topic::java::concurrency::parallel-streams # parallel streams, reduction requirements, performance tradeoffs
topic::java::concurrency::virtual      # virtual threads, Thread.ofVirtual(), structured concurrency (Java 21+)
topic::java::concurrency::virtual::pinning # virtual thread pinning on synchronized (Java 21)
topic::java::concurrency::virtual::unpinned # pinning eliminated with synchronized (Java 24+)
topic::java::concurrency::memory-model # JMM happens-before rules, visibility, reordering
```

---

## Java Platform Module System (JPMS)

```
topic::java::modules::basics           # module-info.java, requires, exports, opens directives
topic::java::modules::types            # named, unnamed, automatic modules — migration scenarios
topic::java::modules::services         # provides…with, uses — ServiceLoader pattern
topic::java::modules::reflection       # opens for deep reflection, open modules, qualified opens
topic::java::modules::cli              # --module-path, --add-modules, --add-exports, --add-opens flags
topic::java::modules::packaging        # modular jars, runtime images via jlink, jmods
topic::java::modules::migration        # classpath vs module path, split packages, unnamed module
```

---

## JDBC — Database Applications

```
topic::java::jdbc::core-interfaces     # Driver, Connection, Statement, PreparedStatement, ResultSet
topic::java::jdbc::connection          # DriverManager, JDBC URL format, getConnection()
topic::java::jdbc::queries             # executeQuery, executeUpdate, execute(); iterating ResultSet
topic::java::jdbc::resources           # closing Connection/Statement/ResultSet; try-with-resources
```

---

## Date and Time API

```
topic::java::datetime::basics          # LocalDate, LocalTime, LocalDateTime, ZonedDateTime, Instant
topic::java::datetime::creation        # of(), now(), parse(), with() modifier methods
topic::java::datetime::periods         # Period (date-based), Duration (time-based), arithmetic
topic::java::datetime::temporal        # TemporalUnit, ChronoUnit, TemporalAmount, plus/minus operations
topic::java::datetime::formatting      # DateTimeFormatter, predefined constants, custom pattern strings
topic::java::datetime::timezones       # ZoneId, ZoneOffset, daylight saving transitions
topic::java::datetime::instant         # Instant, epoch second/nano, Instant.until(Instant) (Java 23+)
```

---

## Localization

```
topic::java::i18n::locale              # Locale class, constructors, IETF tags, setDefault, Locale.Builder
topic::java::i18n::resource-bundles    # ResourceBundle, ListResourceBundle, PropertyResourceBundle, lookup chain
topic::java::i18n::properties-file     # .properties file format, reading via ResourceBundle or Properties
topic::java::i18n::number-format       # NumberFormat, getCurrencyInstance, getPercentInstance, DecimalFormat
topic::java::i18n::date-format         # DateTimeFormatter with Locale, FormatStyle constants
topic::java::i18n::message-format      # MessageFormat, argument placeholders, compound messages
```

---

## Annotations

```
topic::java::annotations::basics       # @interface syntax, element types, default values
topic::java::annotations::meta         # @Retention, @Target, @Documented, @Inherited, @Repeatable
topic::java::annotations::standard     # @Override, @Deprecated, @SuppressWarnings, @FunctionalInterface, @SafeVarargs
topic::java::annotations::processing   # reflection access: getAnnotation, getDeclaredAnnotations, AnnotatedElement
```

---

## Secure Coding

```
topic::java::security::threats         # denial of service, code injection, input validation principles
topic::java::security::data-integrity  # avoiding mutable exposure, defensive copies, StringBuilder misuse
topic::java::security::policies        # SecurityManager context (deprecated post-17), privilege model overview
topic::java::security::filesystems     # restricting file access, Path traversal prevention
topic::java::security::keystore        # java.security.KeyStore, JKS vs PKCS12 (default type since Java 9), .jks / .p12 / .pfx files, private key and trusted certificate entries, truststore and cacerts, keytool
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

Cross-reference tags for what each Java release finalized. Use them alongside the topical tags to filter
by the release that introduced a feature.

```
topic::java::v8::lambdas               # lambda expressions — headline Java 8 feature
topic::java::v8::streams               # Stream API introduction
topic::java::v8::datetime              # java.time package (JSR 310)
topic::java::v8::default-methods       # default/static interface methods
topic::java::v8::optional              # Optional<T> introduction

topic::java::v9::modules               # JPMS (Project Jigsaw)
topic::java::v9::interface-private     # private interface methods
topic::java::v9::stream-api            # takeWhile, dropWhile, Stream.iterate/ofNullable
topic::java::v9::optional              # Optional.stream(), or(), ifPresentOrElse

topic::java::v10::var                  # local variable type inference (var)
topic::java::v11::string-api           # isBlank, strip, repeat, lines, stripLeading/Trailing
topic::java::v11::files-api            # Files.readString, Files.writeString
topic::java::v11::var-lambdas          # var in lambda parameters (for annotation support)

topic::java::v14::switch-expr          # switch expressions finalized (arrow labels, yield)
topic::java::v15::text-blocks          # text blocks finalized (triple quotes, indent stripping)
topic::java::v16::records              # record classes finalized
topic::java::v16::instanceof-pattern   # pattern matching instanceof finalized
topic::java::v16::stream-tolist        # Stream.toList() added

topic::java::v17::sealed               # sealed classes and interfaces finalized

topic::java::v21::pattern-switch       # switch pattern matching with guards finalized
topic::java::v21::record-patterns      # record deconstruction patterns in switch finalized
topic::java::v21::sequenced            # SequencedCollection, SequencedMap finalized
topic::java::v21::virtual-threads      # virtual threads finalized (Project Loom)
topic::java::v21::structured-concurrency # StructuredTaskScope, structured concurrency API

topic::java::v22::unnamed-vars         # unnamed variables and patterns (_) finalized
topic::java::v23::console-locale       # Console.readLine/format with Locale parameter
topic::java::v23::instant-until        # Instant.until(Instant) added
topic::java::v24::stream-gatherers     # Stream.gather() with Gatherer API finalized
topic::java::v24::virtual-unpinned     # virtual threads no longer pin on synchronized
```

---

## Standard Library Extras

```
topic::java::stdlib::math              # Math, BigDecimal, BigInteger, rounding modes
topic::java::stdlib::regex             # Pattern, Matcher, groups, named groups, lookahead/lookbehind
topic::java::stdlib::reflection        # Class<T>, Method, Field, Constructor, getAnnotation, setAccessible
topic::java::stdlib::logging           # java.util.logging: Logger, Level, Handler, Formatter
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
