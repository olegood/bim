# JUnit 5 and AssertJ Tag Taxonomy

Tag taxonomy for JUnit 5 and AssertJ, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::junit` — all JUnit 5 and AssertJ knowledge lives under this single root.
Search with `tag:topic::junit*` to find every card in the ecosystem.

**Scope:** Covers JUnit 5 (Jupiter): the test lifecycle and annotations, JUnit's own assertions, parametrized and nested
tests, extensions, conditions, temporary directories, ordering, and the Platform. Also covers the AssertJ fluent
assertion library under `topic::junit::assertj::*`: core and type-specific assertions, soft and BDD-style assertions,
recursive comparison, extracting and filtering, conditions, custom assertion classes, and configuration. Mocking is in
`mockito.md`, and Spring's test support in `spring.md`.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
`topic::junit::parametrized::providers` is justified because argument sources
are numerous and distinct; everything else stays at two levels. Exception: the
AssertJ subtree `topic::junit::assertj::*` uses four levels (`assertj::<area>::<leaf>`),
because its API is large and splits cleanly by subject type and feature.

**Related files:**

- `mockito.md` — `topic::mockito::*` owns mocking, stubbing, verification, and `MockitoExtension`; this file keeps the
  JUnit extension model and AssertJ checks on exceptions thrown through mocks
- `spring.md` — `topic::spring::test::*` owns Spring's test support (context caching, slices, MockMvc and its result
  assertions, `@MockitoBean`); this file owns JUnit and AssertJ themselves, including AssertJ's bundling in
  `spring-boot-starter-test`

---

## Table of Contents

- [Basics](#basics)
- [Assertions](#assertions)
- [AssertJ Basics](#assertj-basics)
- [AssertJ Type-Specific Assertions](#assertj-type-specific-assertions)
- [AssertJ Advanced Features](#assertj-advanced-features)
- [Lifecycle](#lifecycle)
- [Annotations](#annotations)
- [Parametrized Tests](#parametrized-tests)
- [Nested Tests](#nested-tests)
- [Extensions](#extensions)
- [Conditions](#conditions)
- [Ordering](#ordering)
- [Utilities](#utilities)
- [Platform](#platform)
- [Migration from JUnit 4](#migration-from-junit-4)
- [Bloom's Guidance](#blooms-guidance)

---

## Basics

```
topic::junit::basics             # @Test, @DisplayName, test class structure, method visibility
topic::junit::basics::discovery  # test discovery rules: class name patterns, @TestClassOrder
topic::junit::basics::naming     # @DisplayName, @DisplayNameGeneration, naming strategies
```

---

## Assertions

```
topic::junit::assertions              # assertEquals, assertNotEquals, assertTrue, assertNull
topic::junit::assertions::exceptions  # assertThrows, assertDoesNotThrow, assertThrowsExactly
topic::junit::assertions::grouped     # assertAll — grouped assertions, all failures reported
topic::junit::assertions::timeout     # assertTimeout, assertTimeoutPreemptively
topic::junit::assertions::arrays      # assertArrayEquals, assertIterableEquals, assertLinesMatch
topic::junit::assertions::hamcrest    # assertThat with Hamcrest matchers, is(), hasItem()
topic::junit::assertions::assertj     # AssertJ fluent API: assertThat().isEqualTo(), soft assertions (overview; detail under assertj::*)
```

---

## AssertJ Basics

The AssertJ entry point and fluent chain, then object, string, numeric, and boolean assertions.

```
topic::junit::assertj::core::entry-point            # assertThat(actual): overloaded factory method; returns typed Assert object
topic::junit::assertj::core::fluent-chain           # fluent API: each assertion method returns this; chain multiple checks on one line
topic::junit::assertj::core::as-description         # as("description"): label the assertion; message shown on failure; call before the assertion
topic::junit::assertj::core::described-as           # describedAs() alias for as(); same behaviour
topic::junit::assertj::core::overriding-error       # withFailMessage("msg"): override default failure message; lazy form: withFailMessage(() -> …)
topic::junit::assertj::core::import-style           # static import: import static org.assertj.core.api.Assertions.*; or BDDAssertions.*

topic::junit::assertj::object::is-equal-to          # isEqualTo(expected): equals()-based comparison; use usingRecursiveComparison for deep equality
topic::junit::assertj::object::is-not-equal-to      # isNotEqualTo(other): negation of equals()
topic::junit::assertj::object::is-null              # isNull() / isNotNull(): null checks; most assertions throw NullPointerException on null subject
topic::junit::assertj::object::is-same-as           # isSameAs(obj): reference identity check (==); not equals()
topic::junit::assertj::object::is-instance-of       # isInstanceOf(Class) / isInstanceOfAny(): type checks without casting
topic::junit::assertj::object::has-no-null-fields   # hasNoNullFields(): verify all fields of an object are non-null
topic::junit::assertj::object::returns              # returns(value, from(obj::method)): shorthand for getter-based assertion
topic::junit::assertj::object::satisfies            # satisfies(Consumer): run arbitrary checks on the subject inline
topic::junit::assertj::object::matches              # matches(Predicate): assert subject satisfies a predicate; custom message variant

topic::junit::assertj::string::contains             # contains("substring"): substring presence check; varargs for multiple
topic::junit::assertj::string::starts-ends-with     # startsWith("prefix") / endsWith("suffix")
topic::junit::assertj::string::matches              # matches("regex"): full match; containsPattern("regex"): partial match
topic::junit::assertj::string::is-empty             # isEmpty() / isNotEmpty() / isBlank() / isNotBlank()
topic::junit::assertj::string::has-size             # hasSize(n): exact length; hasSizeGreaterThan, hasSizeLessThan
topic::junit::assertj::string::ignoring-case        # containsIgnoringCase / isEqualToIgnoringCase / startsWithIgnoringCase
topic::junit::assertj::string::ignoring-whitespace  # isEqualToIgnoringWhitespace / containsIgnoringWhitespaces

topic::junit::assertj::numeric::is-between          # isBetween(low, high): inclusive bounds; isStrictlyBetween: exclusive
topic::junit::assertj::numeric::comparisons         # isGreaterThan / isGreaterThanOrEqualTo / isLessThan / isLessThanOrEqualTo
topic::junit::assertj::numeric::is-close-to         # isCloseTo(expected, offset(delta)) / withPrecision(delta): floating-point comparison
topic::junit::assertj::numeric::is-zero             # isZero() / isNotZero() / isPositive() / isNegative()

topic::junit::assertj::boolean::is-true             # isTrue() / isFalse(): simple boolean checks
```

---

## AssertJ Type-Specific Assertions

AssertJ assertions for collections, maps, optionals, exceptions, dates and times, and files.

```
topic::junit::assertj::collection::contains                    # contains(e1, e2): elements present in any order; exact values
topic::junit::assertj::collection::contains-exactly            # containsExactly(e1, e2): same elements in same order; no extras
topic::junit::assertj::collection::contains-exactly-any-order  # containsExactlyInAnyOrder: same elements, order irrelevant
topic::junit::assertj::collection::contains-only               # containsOnly(e1, e2): collection has exactly these elements (any order, any count)
topic::junit::assertj::collection::does-not-contain            # doesNotContain(e1, e2): none of these elements are present
topic::junit::assertj::collection::has-size                    # hasSize(n) / hasSizeGreaterThan / hasSizeLessThan / hasSizeBetween
topic::junit::assertj::collection::is-empty                    # isEmpty() / isNotEmpty()
topic::junit::assertj::collection::contains-sequence           # containsSequence(e1, e2): elements appear consecutively in order
topic::junit::assertj::collection::any-match                   # anyMatch(Predicate) / allMatch / noneMatch: stream-like predicate assertions
topic::junit::assertj::collection::first-last                  # first() / last() / element(i): navigate to element then chain more assertions
topic::junit::assertj::collection::single-element              # singleElement(): assert exactly one element and return an Assert for it
topic::junit::assertj::collection::as-list                     # asList(): convert subject to ListAssert for list-specific methods

topic::junit::assertj::map::contains-key                       # containsKey(key) / containsKeys(k1, k2) / doesNotContainKey(key)
topic::junit::assertj::map::contains-value                     # containsValue(val) / doesNotContainValue(val)
topic::junit::assertj::map::contains-entry                     # containsEntry(key, val): checks both key and value together
topic::junit::assertj::map::contains-only-keys                 # containsOnlyKeys(k1, k2): map has exactly these keys and no others
topic::junit::assertj::map::has-size                           # hasSize(n) / isEmpty() / isNotEmpty()
topic::junit::assertj::map::extracting-by-key                  # extractingByKey(key): navigate to value then chain assertions

topic::junit::assertj::optional::is-present                    # isPresent() / isEmpty() (or isNotPresent()): presence checks
topic::junit::assertj::optional::has-value                     # hasValue(expected): present and equals expected value
topic::junit::assertj::optional::contains                      # contains(expected): alias for hasValue
topic::junit::assertj::optional::get                           # get(): navigate into the Optional's value and chain more assertions

topic::junit::assertj::exception::assert-that-thrown-by        # assertThatThrownBy(() -> code): captures and inspects thrown exception
topic::junit::assertj::exception::assert-that-code             # assertThatCode(() -> code).doesNotThrowAnyException(): verify no exception
topic::junit::assertj::exception::is-instance-of               # .isInstanceOf(MyException.class): assert exception type after capture
topic::junit::assertj::exception::has-message                  # hasMessage("msg") / hasMessageContaining("fragment") / hasMessageMatching("regex")
topic::junit::assertj::exception::has-cause                    # hasCause(Throwable) / hasCauseInstanceOf(Class) / hasRootCauseInstanceOf(Class)
topic::junit::assertj::exception::assert-that-exception        # assertThatExceptionOfType(Class).isThrownBy(() -> code): typed fluent form
topic::junit::assertj::exception::with-message                 # .withMessage / withMessageContaining: constraint on the typed exception shorthand

topic::junit::assertj::datetime::is-before-after               # isBefore(other) / isAfter(other) / isBetween(start, end): temporal ordering
topic::junit::assertj::datetime::is-equal-to                   # isEqualTo("2024-01-15"): parse from string; isEqualToIgnoringTime
topic::junit::assertj::datetime::has-field                     # hasYear(y) / hasMonth(m) / hasDayOfMonth(d) / hasHour(h): field-level checks
topic::junit::assertj::datetime::within                        # isCloseTo(other, within(2, ChronoUnit.SECONDS)): approximate temporal comparison

topic::junit::assertj::file::exists                            # exists() / doesNotExist()
topic::junit::assertj::file::has-content                       # hasContent("text") / hasContentEqualTo(file): text comparison
topic::junit::assertj::file::is-directory                      # isDirectory() / isRegularFile() / isReadable() / isWritable()
topic::junit::assertj::file::has-extension                     # hasExtension("json"): file name extension check
```

---

## AssertJ Advanced Features

Soft and BDD-style assertions, recursive comparison, extracting and filtering, conditions, custom assertion classes, and configuration.

```
topic::junit::assertj::soft::concept                    # SoftAssertions: collect all failures instead of stopping at first; call assertAll() at end
topic::junit::assertj::soft::usage                      # SoftAssertions sa = new SoftAssertions(); sa.assertThat(…); sa.assertAll()
topic::junit::assertj::soft::auto-closeable             # try-with-resources form: assertAll() called automatically on close
topic::junit::assertj::soft::junit5-extension           # @ExtendWith(SoftAssertionsExtension.class): inject SoftAssertions into test params
topic::junit::assertj::soft::bdd-soft                   # BDDSoftAssertions: then(…) methods with soft failure collection

topic::junit::assertj::bdd::then                        # BDDAssertions.then(actual): drop-in replacement for assertThat; BDD vocabulary
topic::junit::assertj::bdd::import                      # import static org.assertj.core.api.BDDAssertions.*; vs Assertions.*
topic::junit::assertj::bdd::and-chain                   # BDDAssertions.and: alias for fluent readability — "and.then(result).isEqualTo(…)"

topic::junit::assertj::recursive::concept               # usingRecursiveComparison(): deep field-by-field comparison; ignores equals()
topic::junit::assertj::recursive::ignoring-fields       # ignoringFields("fieldName") / ignoringFieldsMatchingRegexes(".*id"): skip specific fields
topic::junit::assertj::recursive::ignoring-nulls        # ignoringActualNullFields() / ignoringExpectedNullFields(): skip null fields
topic::junit::assertj::recursive::with-comparator       # withComparatorForType(comparator, Class): override comparison for specific types
topic::junit::assertj::recursive::for-collection        # usingRecursiveFieldByFieldElementComparator(): recursive element comparison in lists

topic::junit::assertj::extract::extracting              # extracting("fieldName") / extracting(MyClass::getField): pull field then assert
topic::junit::assertj::extract::extracting-tuple        # extracting("f1", "f2"): multiple fields → tuple list; combinedWith tuple()
topic::junit::assertj::extract::flat-extracting         # flatExtracting(MyClass::getList): flatten nested collections before asserting
topic::junit::assertj::extract::filtering-by            # filteredOn("field", value) / filteredOn(Predicate): narrow collection then assert
topic::junit::assertj::extract::filtering-on-assertion  # filteredOnAssertions(a -> a.hasFieldOrPropertyWithValue(…)): predicate using assertions

topic::junit::assertj::conditions::concept              # Condition<T>: reusable predicate with a description; use with is() / has() / areAtLeast()
topic::junit::assertj::conditions::defining             # new Condition<>(predicate, "description"): create a named condition
topic::junit::assertj::conditions::is-has               # is(condition) / has(condition): apply single condition to subject
topic::junit::assertj::conditions::collection           # are(condition), areAtLeast(n, condition), areExactly(n, condition): collection-level

topic::junit::assertj::custom::abstract-assert          # extend AbstractAssert<SELF, ACTUAL>: typed custom assertion class pattern
topic::junit::assertj::custom::self-type                # SELF type parameter: return type of chained methods; always return myself()
topic::junit::assertj::custom::entry-point              # static factory method assertThat(MyClass actual): matches core API convention
topic::junit::assertj::custom::assertions-class         # bundle multiple custom assertThat() overloads in one Assertions class
topic::junit::assertj::custom::generator                # AssertJ assertions generator (Maven/Gradle plugin): auto-generate from pojos

topic::junit::assertj::config::configuration-class      # Configuration class: override default representation, failure message style
topic::junit::assertj::config::representation           # Representation: control how objects are printed in failure messages
topic::junit::assertj::config::junit5                   # assertj-core works out of the box with JUnit 5; no extra bridge needed
topic::junit::assertj::config::mockito                  # assertThatThrownBy + Mockito: verify exception thrown during mock interaction
topic::junit::assertj::config::spring-boot              # spring-boot-starter-test includes assertj-core; no explicit dependency needed
```

---

## Lifecycle

```
topic::junit::lifecycle            # @BeforeEach, @AfterEach, @BeforeAll, @AfterAll
topic::junit::lifecycle::instance  # @TestInstance(PER_CLASS) — shared instance, mutable state
topic::junit::lifecycle::order     # interaction between lifecycle methods and @Nested classes
```

---

## Annotations

```
topic::junit::annotations::disabled  # @Disabled, disabling tests and classes with reason
topic::junit::annotations::tag       # @Tag, filtering by tag in build tools
topic::junit::annotations::timeout   # @Timeout, global timeout config, ThreadMode
topic::junit::annotations::repeated  # @RepeatedTest, RepetitionInfo, display name templates
topic::junit::annotations::meta      # composed annotations: @Target, @Retention, custom meta-annotations
```

---

## Parametrized Tests

```
topic::junit::parametrized              # @ParameterizedTest, @ValueSource, @NullSource, @EmptySource
topic::junit::parametrized::csv         # @CsvSource, @CsvFileSource, quoting, null values
topic::junit::parametrized::method      # @MethodSource, Stream<Arguments>, factory method rules
topic::junit::parametrized::providers   # @ArgumentsSource, ArgumentsProvider, custom providers
topic::junit::parametrized::enum        # @EnumSource, mode, names filter
topic::junit::parametrized::conversion  # implicit type conversion, @ConvertWith, TypedArgumentConverter
topic::junit::parametrized::display     # display name templates: {index}, {0}, {arguments}
```

---

## Nested Tests

```
topic::junit::nesting            # @Nested, inner classes, describe/context pattern
topic::junit::nesting::setup     # outer @BeforeEach runs before inner @BeforeEach
topic::junit::nesting::patterns  # BDD-style nesting: describe → context → it equivalent
```

---

## Extensions

```
topic::junit::extensions                # @ExtendWith, Extension interface overview
topic::junit::extensions::lifecycle     # BeforeEachCallback, AfterEachCallback, AroundAllCallback
topic::junit::extensions::params        # ParameterResolver — injecting custom params into test methods
topic::junit::extensions::conditions    # ExecutionCondition — custom @Enabled/@Disabled logic
topic::junit::extensions::exception     # TestExecutionExceptionHandler — intercept test failures
topic::junit::extensions::store         # ExtensionContext.Store — sharing state between extension callbacks
topic::junit::extensions::registration  # declarative (@ExtendWith), programmatic, auto-registration via ServiceLoader
```

---

## Conditions

```
topic::junit::conditions::os        # @EnabledOnOs, @DisabledOnOs
topic::junit::conditions::jre       # @EnabledOnJre, @DisabledOnJre, @EnabledForJreRange
topic::junit::conditions::env       # @EnabledIfEnvironmentVariable, @DisabledIfEnvironmentVariable
topic::junit::conditions::property  # @EnabledIfSystemProperty, @DisabledIfSystemProperty
topic::junit::conditions::custom    # ExecutionCondition SPI for custom logic
```

---

## Ordering

```
topic::junit::ordering::methods  # @TestMethodOrder: Alphanumeric, Random, OrderAnnotation
topic::junit::ordering::classes  # @TestClassOrder, ClassOrderer
topic::junit::ordering::order    # @Order annotation on methods and classes
```

---

## Utilities

```
topic::junit::temp-dir  # @TempDir, Path and File injection, cleanup behavior
topic::junit::capture   # output capture with OutputCaptureExtension (Spring Boot)
```

---

## Platform

```
topic::junit::platform               # JUnit Platform Launcher API, test engines
topic::junit::platform::suite        # @Suite, @SelectPackages, @SelectClasses, @IncludeTags
topic::junit::platform::reporting    # test reports, --details, legacy XML output
topic::junit::platform::build-tools  # Maven Surefire / Failsafe config, Gradle useJUnitPlatform()
```

---

## Migration from JUnit 4

```
topic::junit::migration               # JUnit Vintage engine, running JUnit 4 tests on Platform
topic::junit::migration::annotations  # @RunWith → @ExtendWith, @Rule → Extension, @ClassRule
topic::junit::migration::assertions   # Assert → Assertions, Assume → Assumptions
topic::junit::migration::categories   # Categories → @Tag + tag filtering
```

---

## Bloom's Guidance

### Bloom's — the most common gap for JUnit 5 and AssertJ

JUnit and AssertJ decks tend to be heavy on `bloom::remember` (which annotation or assertion method does X) and light on
`bloom::apply` (write a test, or a fluent assertion chain, that actually covers this scenario) and `bloom::analyze`
(explain why this test design is fragile, or why `isEqualTo` fails on two objects with the same data and when
`usingRecursiveComparison` is the fix). Soft assertions, `assertAll`, and custom assertion classes are where
`bloom::evaluate` questions arise naturally.

| Level               | Example card type                                                                                                  |
|---------------------|--------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What does AssertJ's `containsExactly` check that `contains` does not?                                              |
| `bloom::understand` | Why does `@BeforeAll` require a static method unless `@TestInstance(PER_CLASS)` is used?                           |
| `bloom::apply`      | Write a `@ParameterizedTest` that covers valid, null, and empty inputs for a validator                             |
| `bloom::analyze`    | This `@Nested` test fails intermittently — what does the setup order imply about the bug?                          |
| `bloom::evaluate`   | When should you create a custom AssertJ assertion class vs using `satisfies()` with a lambda? Justify the tradeoff |
