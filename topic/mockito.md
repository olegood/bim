# Mockito Tag Taxonomy

Tag taxonomy for Mockito, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::mockito` — all Mockito knowledge lives under this single root.
Search with `tag:topic::mockito*` to find every card in the ecosystem.

**Scope:** Covers Mockito for Java unit tests: creating mocks and spies, stubbing, argument matchers, verification, void
methods, argument captors, strictness, and integration with JUnit 5 and Spring test slices. Test structure and
assertions (JUnit and AssertJ) live in `junit.md`.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Most Mockito subtrees stay at two levels; the stubbing and verification areas
are large enough to warrant a third level in a few places.

**Related files:**

- `spring.md` — `topic::spring::test::mock-beans`, `topic::spring::testing::*` own `@MockitoBean` / `@MockBean` and mocks inside a
  Spring context; this file owns plain Mockito

---

## Table of Contents

- [Setup and Basics](#setup-and-basics)
- [Stubbing](#stubbing)
- [BDD Style (BDDMockito)](#bdd-style-bddmockito)
- [Verification](#verification)
- [Argument Matchers](#argument-matchers)
- [ArgumentCaptor](#argumentcaptor)
- [Spies](#spies)
- [Void Methods](#void-methods)
- [Advanced Mocking](#advanced-mocking)
- [Strict Mode](#strict-mode)
- [Patterns and Design](#patterns-and-design)
- [Bloom's Guidance](#blooms-guidance)

---

## Setup and Basics

```
topic::mockito::basics                # mock(), @Mock, MockitoAnnotations.openMocks(), test double roles
topic::mockito::basics::extension     # @ExtendWith(MockitoExtension.class), automatic mock injection
topic::mockito::basics::annotations   # @Mock, @Spy, @Captor, @InjectMocks — field injection rules
topic::mockito::basics::inject-mocks  # @InjectMocks: constructor / setter / field injection order, failure modes
```

---

## Stubbing

```
topic::mockito::stubbing              # when().thenReturn(), when().thenThrow(), chaining multiple returns
topic::mockito::stubbing::answer      # when().thenAnswer(), Answer<T>, InvocationOnMock
topic::mockito::stubbing::consecutive # chaining: thenReturn(a).thenReturn(b), varargs shortcut
topic::mockito::stubbing::default     # default return values for unstubbed calls: zero, empty, RETURNS_SMART_NULLS
topic::mockito::stubbing::do-family   # doReturn(), doThrow(), doAnswer(), doNothing(), doCallRealMethod()
```

---

## BDD Style (BDDMockito)

BDDMockito is a façade in `org.mockito.BDDMockito` that mirrors every Mockito
operation using Given/When/Then vocabulary. The underlying machinery is identical —
`given(mock.method()).willReturn(x)` compiles to the same bytecode as
`when(mock.method()).thenReturn(x)`. The value is purely expressive: the test reads
as a specification rather than a setup script, and the Given/When/Then structure
maps directly onto the test method's three AAA sections.

Use these tags for cards that are specifically about BDDMockito's API and idioms.
Cards about the broader GWT/AAA testing philosophy belong in
`topic::mockito::patterns::given-when-then`.

```
topic::mockito::bdd::import           # import static org.mockito.BDDMockito.*; — single static import replaces both Mockito and BDDMockito imports
topic::mockito::bdd::given            # given(mock.method()).willReturn(value) — BDD equivalent of when().thenReturn()
topic::mockito::bdd::given::throw     # given(mock.method()).willThrow(Ex.class) — BDD equivalent of when().thenThrow()
topic::mockito::bdd::given::answer    # given(mock.method()).willAnswer(inv -> ...) — BDD equivalent of when().thenAnswer()
topic::mockito::bdd::given::call-real # given(mock.method()).willCallRealMethod() — BDD equivalent of doCallRealMethod()
topic::mockito::bdd::given::nothing   # willDoNothing().given(mock).voidMethod() — BDD equivalent of doNothing()
topic::mockito::bdd::given::consecutive # given(mock.m()).willReturn(a).willReturn(b) — chaining multiple return values
topic::mockito::bdd::then             # then(mock).should(times(1)).method() — BDD equivalent of verify()
topic::mockito::bdd::then::modes      # then(mock).should(never()), should(atLeast(n)) — VerificationMode in BDD style
topic::mockito::bdd::then::no-more    # then(mock).shouldHaveNoMoreInteractions() — BDD equivalent of verifyNoMoreInteractions()
topic::mockito::bdd::then::no-interactions # then(mock).shouldHaveNoInteractions() — BDD equivalent of verifyNoInteractions()
topic::mockito::bdd::then::inorder    # BDDMockito.inOrder(mocks) + then(mock).should() — ordered BDD verification
topic::mockito::bdd::spy              # given(spy.method()).willReturn(x) vs doReturn(x).when(spy).method() — same spy pitfall applies
topic::mockito::bdd::captor           # ArgumentCaptor integration: given/then with capture(), getValue() in BDD style
topic::mockito::bdd::vs-classic       # BDDMockito vs classic Mockito: identical semantics, vocabulary choice, mixing within a test
topic::mockito::bdd::strict           # BDDMockito + STRICT_STUBS: UnnecessaryStubbingException fires the same way
```

---

## Verification

```
topic::mockito::verification          # verify(), default times(1), VerificationMode
topic::mockito::verification::times   # times(n), never(), atLeastOnce(), atLeast(n), atMost(n)
topic::mockito::verification::order   # InOrder, inOrder.verify(), ordered verification across multiple mocks
topic::mockito::verification::no-more # verifyNoMoreInteractions(), verifyNoInteractions()
topic::mockito::verification::timeout # timeout(ms) — verifying async interactions
```

---

## Argument Matchers

```
topic::mockito::matchers              # any(), anyString(), anyInt(), anyList(), eq(), isNull(), isNotNull()
topic::mockito::matchers::custom      # argThat(predicate), argThat(ArgumentMatcher<T>)
topic::mockito::matchers::rules       # all-or-nothing rule: mixing matchers and raw values
topic::mockito::matchers::hamcrest    # argThat with Hamcrest: MockitoHamcrest.argThat()
```

---

## ArgumentCaptor

```
topic::mockito::captor                # ArgumentCaptor<T>, @Captor, capture(), getValue()
topic::mockito::captor::multiple      # getAllValues() for multiple invocations, list indexing
topic::mockito::captor::vs-matchers   # when to use captor vs argThat — assertion style tradeoff
```

---

## Spies

```
topic::mockito::spy                   # spy(realObject), @Spy, partial mocking concept
topic::mockito::spy::stubbing         # doReturn() over when().thenReturn() with spies — why it matters
topic::mockito::spy::verification     # verifying real method calls on spies
topic::mockito::spy::vs-mock          # spy vs mock: when real behavior is needed in tests
```

---

## Void Methods

```
topic::mockito::void                  # doNothing(), doThrow() on void methods
topic::mockito::void::answer          # doAnswer() for void methods with side effects
topic::mockito::void::real            # doCallRealMethod() — invoke real implementation selectively
```

---

## Advanced Mocking

```
topic::mockito::static                # mockStatic(), MockedStatic<T>, try-with-resources scope
topic::mockito::static::patterns      # design signals: static mocking often reveals coupling issues
topic::mockito::constructor           # mockConstruction(), MockedConstruction<T>, factory interception
topic::mockito::deep-stubs            # RETURNS_DEEP_STUBS, mock().get().get() chains, when to avoid
topic::mockito::final                 # mocking final classes/methods, MockMaker configuration
topic::mockito::anonymous             # mocking anonymous classes and lambdas
```

---

## Strict Mode

```
topic::mockito::strict                # Strictness enum: LENIENT, WARN, STRICT_STUBS
topic::mockito::strict::unnecessary   # UnnecessaryStubbingException — what it reveals about test design
topic::mockito::strict::misuse        # PotentialStubbingProblem, argument mismatch detection
topic::mockito::strict::reset         # reset() — why it usually signals a structural test problem
```

---

## Patterns and Design

```
topic::mockito::patterns::doubles     # test double taxonomy: dummy, stub, spy, mock, fake — definitions
topic::mockito::patterns::over-mocking # over-mocking smell: mocking value objects, mocking what you own
topic::mockito::patterns::london      # London school (mockist) vs Detroit school (classicist) testing
topic::mockito::patterns::captors     # overuse of captors: when they reveal missing domain abstractions
topic::mockito::patterns::given-when-then # AAA / GWT alignment with Mockito setup → act → verify
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Mockito

Mockito decks are almost always overweight on `bloom::remember` (what method does X)
and dangerously light on `bloom::analyze` — understanding *why* a test is designed
the way it is, and what the mocking choices reveal about the production code.

| Level               | Example card type                                                                        |
|---------------------|------------------------------------------------------------------------------------------|
| `bloom::remember`   | What does `verify(mock, never()).method()` assert?                                       |
| `bloom::understand` | Why must `doReturn()` be used instead of `when().thenReturn()` when stubbing a spy?      |
| `bloom::apply`      | Write a test that captures the argument passed to a collaborator and asserts its state   |
| `bloom::analyze`    | This test uses `RETURNS_DEEP_STUBS` — what does that tell you about the production code? |
| `bloom::evaluate`   | This test mocks a `List` — is that appropriate? What does it signal about the design?    |

The `bloom::analyze` gap is most acute in `patterns::*` and `strict::*` — knowing
the rules of Mockito is much easier than recognising what a failing strict-mode
exception tells you about your test structure.
