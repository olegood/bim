# Pydantic Tag Taxonomy

Tag taxonomy for Pydantic — the Python data validation library built on standard type hints — following the
`topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::pydantic` — all Pydantic knowledge lives under this single root. Search with `tag:topic::pydantic*`
to find every card in the ecosystem.

**Scope:** Covers Pydantic as the library you actually validate and serialize data with: models and fields, coercion
and strict mode, the type system it understands, constraints, validators in all four modes, serialization and its
filters, model configuration, nested models, unions and discriminated unions, generic models, aliases, JSON Schema
generation, the error model, `TypeAdapter` and the non-model APIs, custom types, `pydantic-settings`, performance, the
v1→v2 migration, testing, and the failures that produce wrong data instead of an exception. The Python type system
itself, JSON Schema as a specification, and FastAPI's request/response machinery are out of scope — see related files.
Pydantic is where untrusted data becomes typed data and its characteristic failure is silence (a dropped field, lax
coercion, a missing `by_alias`) rather than an exception, so the file stresses which layer — annotation, config,
validator, or serializer — decided the outcome. A fact that is still true in a script with no web framework belongs
here rather than to `fastapi.md`.

**Version:** Tags target **Pydantic v2** — `model_validate` / `model_dump`, `@field_validator` and `@model_validator`,
`model_config = ConfigDict(...)`, `Annotated` metadata, smart unions, and the Rust `pydantic-core` engine. **v1** is a
different library wearing the same import: `.dict()`, `@validator`, `class Config`, `Optional` implying a default, and
`str` accepting an `int`. It is still everywhere in tutorials and answers, the code imports cleanly under v2, and it
behaves differently — which is the worst kind of incompatibility. Features added mid-2.x are flagged on the cards that
carry them (callable discriminators in 2.5, `Field(deprecated=)` and serialization context in 2.7, data-aware
`default_factory` in 2.10, `validate_by_name` in 2.11). `pydantic-settings` is versioned separately and ships its own
release cadence. Checked 2026-12-14 against the Pydantic history: 2.14.4 is current (2.12 added `exclude_if` and
the `MISSING` sentinel, 2.13 polymorphic serialization, 2.14 Python 3.15 support), V1 reached end of life with
1.10.27, and V3 is not released.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. `validators::*`, `serialize::*`,
`config::*`, and `gotchas::*` each earn their own subtree; individual field types stay inside `types::*` rather than
growing a fourth level.

**Related files:**

- `python.md` — `topic::python::*` — owns the language: type hints and `typing`, `Annotated`, `Protocol`, dataclasses, `Enum`, and the object model underneath (`Annotated[T, meta]` is there; Pydantic reading `Field(gt=0)` out of it is here); search the pair with `tag:topic::pydantic* or tag:topic::python::typing*`
- `fastapi.md` — `topic::fastapi::*` — owns what the framework does with a model: `body::model`, `response::model`, `validation::*` as the 422 contract, `db::from-attributes`; `topic::fastapi::pydantic::*` predates this file and holds library facts (`model_dump`, `ConfigDict`, aliases, unions, schema) that belong under `topic::pydantic::*`; they meet at `tag:topic::pydantic* or tag:topic::fastapi::validation*`

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Models](#models)
- [Fields](#fields)
- [Coercion and Strictness](#coercion-and-strictness)
- [The Type System](#the-type-system)
- [Constraints](#constraints)
- [Validators](#validators)
- [Serialization](#serialization)
- [Model Configuration](#model-configuration)
- [Nested Models and Composition](#nested-models-and-composition)
- [Unions and Discriminated Unions](#unions-and-discriminated-unions)
- [Generic Models](#generic-models)
- [Aliases](#aliases)
- [JSON Schema](#json-schema)
- [Validation Errors](#validation-errors)
- [TypeAdapter and Non-Model Validation](#typeadapter-and-non-model-validation)
- [Custom Types and Extension](#custom-types-and-extension)
- [Settings Management](#settings-management)
- [Performance](#performance)
- [Migrating from v1 to v2](#migrating-from-v1-to-v2)
- [Testing](#testing)
- [Pydantic vs the Alternatives](#pydantic-vs-the-alternatives)
- [Gotchas and Common Pitfalls](#gotchas-and-common-pitfalls)
- [Tooling and Ecosystem](#tooling-and-ecosystem)
- [Real-World Patterns](#real-world-patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

```
topic::pydantic::concepts::what-is             # Pydantic: runtime validation and serialization driven by standard type hints — the annotation IS the schema, not a comment on one
topic::pydantic::concepts::parse-dont-validate # a model is a parser: untrusted input goes in, a typed object comes out — after construction the types are guaranteed, not hoped for
topic::pydantic::concepts::core                # v2's engine is pydantic-core, written in Rust — the validation loop runs outside Python, which is where the order-of-magnitude speedup came from
topic::pydantic::concepts::compiled-once       # the schema is compiled at class creation, not per call: defining models is the expensive step, validating with them is the cheap one
topic::pydantic::concepts::boundary            # validation belongs at the system boundary — HTTP, queue, file, environment — and not sprinkled through the call graph; parse once, then trust
topic::pydantic::concepts::three-jobs          # one class does three jobs: validate input, carry typed data at runtime, and emit JSON Schema — the reason it spread across the ecosystem
topic::pydantic::concepts::not-a-type-checker  # it enforces types at runtime at the edge; mypy enforces them statically everywhere — complementary tools, neither replaces the other
topic::pydantic::concepts::coercion            # lax by default: "3" becomes 3, because the input usually comes from a format with fewer types than Python has
topic::pydantic::concepts::entry-points        # BaseModel is the main entry point; TypeAdapter, @validate_call, and pydantic dataclasses cover the shapes that are not models
topic::pydantic::concepts::v1-v2               # v2 (2023) is a rewrite, not an upgrade: new method names, new validator decorators, new union semantics, and a different coercion table
topic::pydantic::concepts::ecosystem           # FastAPI, SQLModel, Typer, LangChain, and most MCP and LLM tooling stand on it — Pydantic knowledge transfers to all of them
topic::pydantic::concepts::schema-out          # every model emits JSON Schema 2020-12, which is what OpenAPI 3.1 embeds and what LLM tool calling consumes
topic::pydantic::concepts::still-mutable       # a validated model is an ordinary mutable Python object: validation happened at construction, and assignment afterwards is unchecked by default
```

---

## Models

```
topic::pydantic::model::define           # class User(BaseModel) with annotated attributes: the annotation gives the type, the presence of a default gives optionality
topic::pydantic::model::init             # User(name="alice"): the generated __init__ is keyword-only and validates — positional arguments are a TypeError, not a shortcut
topic::pydantic::model::validate         # model_validate(obj): the classmethod for validating a dict, a mapping, or (with from_attributes) any attribute-bearing object
topic::pydantic::model::validate-extra   # Model.model_validate(data, extra="forbid") (2.12): per-call override of the model's extra setting
topic::pydantic::model::validate-json    # model_validate_json(raw): parse and validate straight from JSON bytes inside Rust — one pass, no intermediate Python objects
topic::pydantic::model::validate-strings # model_validate_strings(data): every value arrives as a string (env, query string, CSV) and is coerced per the annotation
topic::pydantic::model::construct        # model_construct(): build WITHOUT validation — a deliberate fast path for data already known good, and a foot-gun everywhere else
topic::pydantic::model::copy             # model_copy(update=..., deep=False): the default shallow copy shares nested models, which is rarely what "copy" was meant to imply
topic::pydantic::model::fields           # model_fields (the FieldInfo map) and model_fields_set (what the caller actually supplied) — the introspection that generic tooling is built on
topic::pydantic::model::post-init        # model_post_init(): the hook that runs after validation completes — where derived values and private attributes get set
topic::pydantic::model::equality         # two models are equal when their class and field values match, which turns most test assertions into a single ==
topic::pydantic::model::frozen           # model_config frozen=True: assignment raises and instances become hashable — immutability that stops at the first mutable field
topic::pydantic::model::private-attrs    # PrivateAttr and underscore-prefixed attributes: per-instance state that is not a field — invisible to validation, serialization, and the schema
topic::pydantic::model::computed-field   # @computed_field on a property: appears in model_dump and in the serialization schema, and can never be supplied as input
topic::pydantic::model::inheritance      # subclassing adds and overrides fields; config, validators, and field order are inherited and merged along the MRO
topic::pydantic::model::rebuild          # model_rebuild(): resolve forward references that were not importable at class creation — the fix for "class is not fully defined"
topic::pydantic::model::rootmodel        # RootModel[list[Item]]: a model whose entire body is one value — v2's replacement for v1's __root__
```

---

## Fields

```
topic::pydantic::fields::required            # x: int is required; x: int = 0 is optional — the presence of a default decides, and nothing else does
topic::pydantic::fields::optional-required   # x: int | None is a NULLABLE REQUIRED field in v2 — Optional no longer implies a None default the way it did in v1
topic::pydantic::fields::missing-sentinel    # x: int | MISSING = MISSING (experimental 2.12, stable 2.14): left out of dumps and the JSON Schema, so absent differs from None
topic::pydantic::fields::field               # Field(): default, description, constraints, aliases, examples, exclusion, and schema extras — everything about one field in one call
topic::pydantic::fields::annotated           # Annotated[int, Field(gt=0)] is the modern form: metadata rides on the type, so it composes, gets a name, and is reusable
topic::pydantic::fields::default-factory     # default_factory=list for anything mutable or computed per instance; since 2.10 the factory can take the already-validated data
topic::pydantic::fields::default-copied      # a plain mutable default is deep-copied per instance rather than shared — the dataclass foot-gun that Pydantic does not have
topic::pydantic::fields::default-unvalidated # defaults are NOT validated: a default that violates its own constraints passes silently until validate_default=True
topic::pydantic::fields::description         # description and title feed the JSON Schema, and therefore the API docs and the LLM tool schema — documentation with a runtime consumer
topic::pydantic::fields::examples            # examples=[...] and json_schema_extra: everything the contract needs that the type cannot express
topic::pydantic::fields::exclude             # Field(exclude=True): validated and held in memory, never serialized — the internal-only attribute
topic::pydantic::fields::repr                # Field(repr=False): keep tokens and blobs out of the repr, which is the path by which secrets reach logs and tracebacks
topic::pydantic::fields::frozen-field        # Field(frozen=True) on one field: an immutable id on an otherwise mutable model
topic::pydantic::fields::strict-field        # Field(strict=True): per-field strictness, so one identifier refuses coercion while the rest of the model stays lax
topic::pydantic::fields::deprecated          # Field(deprecated="use x instead") (2.7+): a DeprecationWarning on access and a deprecated flag in the generated schema
topic::pydantic::fields::ordering            # field order is declaration order — it decides serialization order and what earlier validators can see in info.data
```

---

## Coercion and Strictness

```
topic::pydantic::coerce::lax-default      # lax mode is the default: numeric strings become numbers, integral floats become ints, "yes"/"on"/"1" become True
topic::pydantic::coerce::str-not-coerced  # a str field REJECTS an int in v2 — the single most common surprise for v1 code, and a deliberate change
topic::pydantic::coerce::conversion-table # the documented conversion table is the authority on what lax mode accepts, and it differs between Python input and JSON input
topic::pydantic::coerce::strict-mode      # strict=True on a field, on the model config, or on one model_validate call — three scopes, one meaning: no conversion, only exact types
topic::pydantic::coerce::strict-types     # StrictInt / StrictStr / StrictBool are Annotated aliases for the same switch, and they are what makes a union unambiguous
topic::pydantic::coerce::strict-json      # strict mode still parses ISO strings into datetime and UUID from JSON — JSON has no such types, so there is nothing to be strict about
topic::pydantic::coerce::numbers          # int accepts integral floats and Decimals and rejects 1.5; float accepts int; bool is accepted as an int in lax mode and surprises people
topic::pydantic::coerce::bool             # bool accepts 1/0, "true"/"false", "yes"/"no", "on"/"off" case-insensitively — and rejects "maybe" and 2
topic::pydantic::coerce::datetime         # datetime accepts ISO 8601 strings AND bare numbers as Unix timestamps — a stray integer becomes 1970 rather than an error
topic::pydantic::coerce::decimal          # Decimal built from a float inherits the float's binary error; validate from the string "0.10" and the money stays exact
topic::pydantic::coerce::collections      # list accepts tuples and generators, set accepts lists — collection coercion is structural, and str is never treated as a sequence of characters
topic::pydantic::coerce::enum-literal     # an Enum field accepts the member's value; Literal accepts only exactly what is listed — the cheapest closed set in the language
topic::pydantic::coerce::strings-source   # str-to-anything coercion is what makes environment variables and query parameters typed with no hand-written parsing
```

---

## The Type System

```
topic::pydantic::types::stdlib             # str, int, float, bool, bytes, list, dict, set, tuple, frozenset — the annotation does all the work, with no library-specific type to learn
topic::pydantic::types::datetime           # datetime, date, time, timedelta with ISO 8601 parsing; AwareDatetime and NaiveDatetime when the presence of a tzinfo is the requirement
topic::pydantic::types::uuid-path          # UUID, Path, and the filesystem-checking FilePath / DirectoryPath / NewPath variants that validate against the actual disk
topic::pydantic::types::decimal            # Decimal with max_digits and decimal_places: the money type, matching a NUMERIC(12,2) column — float is not that type
topic::pydantic::types::enum               # Enum and IntEnum fields validate to members; use_enum_values swaps them for raw values at validation time and changes the runtime type
topic::pydantic::types::literal            # Literal["a", "b"]: a closed set without an Enum class, and the tag type that discriminated unions are built on
topic::pydantic::types::containers         # list[T], dict[K, V], tuple[int, str], set[T] — validated element by element, with the index or key in the error location
topic::pydantic::types::sequence-iterable  # Sequence is not list and Iterable stays lazy: a lazily validated field raises when it is consumed, not when the model was built
topic::pydantic::types::any-skip           # Any accepts anything unchecked; SkipValidation[T] keeps the annotation and the schema for readers while skipping the runtime check
topic::pydantic::types::json-type          # Json[Model]: the field arrives as a JSON *string* and is parsed then validated — the double-encoded payload handled declaratively
topic::pydantic::types::url                # AnyUrl / HttpUrl / PostgresDsn are parsed Url objects, NOT str — str(url) to get text back, and expect a normalizing trailing slash
topic::pydantic::types::email              # EmailStr and NameEmail require the email-validator extra; they check syntax, and syntax is not deliverability
topic::pydantic::types::secret             # SecretStr / SecretBytes: repr and dumps show '**********', and get_secret_value() is the only way out — so every leak is deliberate
topic::pydantic::types::shortcuts          # PositiveInt, NonNegativeInt, and the legacy conint/constr callables — Annotated constraints are the form to write today
topic::pydantic::types::string-constraints # Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True, pattern=...)]: normalization carried by the type itself
topic::pydantic::types::bytesize           # ByteSize parses "2GiB" into an int and formats it back — the config-file type nobody should write twice
topic::pydantic::types::network            # IPvAnyAddress, IPvAnyNetwork, and MacAddress for infrastructure-shaped configuration that is usually validated by hand
topic::pydantic::types::extra-types        # pydantic-extra-types: Color, PhoneNumber, CountryAlpha2, PaymentCardNumber — deliberately kept out of the core package
topic::pydantic::types::arbitrary          # arbitrary_types_allowed with InstanceOf[T]: hold a non-Pydantic object (a client, a DataFrame) as an isinstance check with no schema
```

---

## Constraints

```
topic::pydantic::constraints::numeric               # gt, ge, lt, le, multiple_of — numeric bounds enforced in Rust and reflected in the generated JSON Schema
topic::pydantic::constraints::length                # min_length and max_length on strings and collections; a bounded string is an input-size defense, not only documentation
topic::pydantic::constraints::pattern               # pattern=r"...": the regex runs in Rust, and catastrophic backtracking on hostile input is still a real denial-of-service risk
topic::pydantic::constraints::decimal               # max_digits and decimal_places for Decimal — the constraint that mirrors the column definition instead of drifting from it
topic::pydantic::constraints::inner-vs-outer        # Annotated[list[Annotated[int, Field(gt=0)]], Field(max_length=10)]: item constraints and container constraints live in different positions
topic::pydantic::constraints::allow-inf-nan         # allow_inf_nan=False rejects inf and NaN, which JSON cannot represent and most downstream consumers mishandle
topic::pydantic::constraints::in-type-not-validator # a rule expressible as a constraint belongs in the type: it is faster, it appears in the schema, and it needs no unit test
topic::pydantic::constraints::schema-visible        # constraints become JSON Schema keywords (minimum, maxLength, pattern) that clients and LLMs can read; validator logic is invisible to them
topic::pydantic::constraints::reusable              # UserId = Annotated[int, Field(gt=0)]: name the constrained type once and import it, instead of repeating the constraint per model
```

---

## Validators

```
topic::pydantic::validators::field-validator # @field_validator("x"): a classmethod running for one or more named fields — v2's replacement for @validator
topic::pydantic::validators::modes           # four modes: "after" (typed value, the default), "before" (raw input), "plain" (replaces validation entirely), "wrap" (both sides, with a handler)
topic::pydantic::validators::after           # an after validator receives a value that already matches the annotation — the place for business rules, never for parsing
topic::pydantic::validators::before          # a before validator receives whatever arrived — the place to normalize, rename, unwrap, or repair a legacy payload shape
topic::pydantic::validators::wrap            # mode="wrap": call handler(value) inside a try to substitute a fallback or re-raise with a message that names the domain concept
topic::pydantic::validators::must-return     # a validator MUST return the value; forgetting the return sets the field to None and nothing warns
topic::pydantic::validators::raise-what      # raise ValueError or AssertionError to produce a ValidationError — any other exception propagates raw and escapes the error report
topic::pydantic::validators::model-before    # @model_validator(mode="before"): the entire raw input before any field is validated — cross-field defaults and legacy shape translation
topic::pydantic::validators::model-after     # @model_validator(mode="after"): an instance method on the finished model returning self — where cross-field invariants belong
topic::pydantic::validators::info            # ValidationInfo carries info.data (fields validated so far), info.field_name, and info.context — and info.data depends on declaration order
topic::pydantic::validators::context         # model_validate(data, context={...}): pass request-scoped facts into validators without a global or a thread local
topic::pydantic::validators::annotated       # AfterValidator / BeforeValidator / WrapValidator / PlainValidator inside Annotated: reusable across models with no class involved
topic::pydantic::validators::all-fields      # @field_validator("*"): one rule across every field, for normalization passes such as trimming or empty-string-to-None
topic::pydantic::validators::assignment      # validators re-run on assignment only when validate_assignment=True — off by default, so a valid model can be made invalid afterwards
topic::pydantic::validators::defaults        # validate_default=True makes validators run on defaults too; it is off because defaults come from the developer, not the caller
topic::pydantic::validators::no-io           # no database or HTTP calls inside a validator: validation must stay pure, fast, and reproducible — uniqueness is the service layer's job
topic::pydantic::validators::decorator-order # @field_validator goes above @classmethod, and the method must not be an instance method — the ordering mistake produces a confusing error
```

---

## Serialization

```
topic::pydantic::serialize::model-dump           # model_dump(): a dict of PYTHON objects — datetime stays datetime and Decimal stays Decimal, so the result is not JSON-safe
topic::pydantic::serialize::mode-json            # model_dump(mode="json"): the same structure with JSON-safe primitives — the version that can be handed to json.dumps or a driver
topic::pydantic::serialize::dump-json            # model_dump_json(): serialize directly in Rust with no intermediate dict — the fastest path, and the one that honors every serializer
topic::pydantic::serialize::filters              # include and exclude select fields; exclude_unset, exclude_defaults, and exclude_none shrink the payload by different rules
topic::pydantic::serialize::exclude-unset        # exclude_unset=True is the PATCH idiom: only the fields the client actually sent are emitted, so "absent" and "null" stay distinct
topic::pydantic::serialize::exclude-if           # Field(exclude_if=lambda v: v == 0) (2.12; computed fields 2.13): conditional per-field exclusion at dump time
topic::pydantic::serialize::by-alias             # aliases apply on output ONLY with by_alias=True — forgetting it is why a camelCase contract silently ships in snake_case
topic::pydantic::serialize::field-serializer     # @field_serializer("x"): custom output for one field — money as a string, an enum as its label, a datetime in a legacy format
topic::pydantic::serialize::model-serializer     # @model_serializer: take over the whole output shape, with mode="wrap" to post-process the default result rather than replace it
topic::pydantic::serialize::annotated-serializer # PlainSerializer and WrapSerializer inside Annotated: the serialization half of a reusable domain type
topic::pydantic::serialize::subclass-dropped     # a field annotated as the parent serializes ONLY the parent's fields even when the value is a subclass — v1 duck-typed here, v2 does not
topic::pydantic::serialize::serialize-as-any     # SerializeAsAny[T] opts back into duck-typed serialization for the cases where the subclass's extra fields really are the payload
topic::pydantic::serialize::polymorphic          # model_dump(polymorphic_serialization=True) (2.13): include subclass fields; narrower than serialize_as_any
topic::pydantic::serialize::warnings             # a value that does not match its declared type serializes with a UserWarning rather than an error — treat those warnings as bugs and fail on them
topic::pydantic::serialize::round-trip           # round_trip=True keeps the output re-validatable, which matters for unions and custom serializers that would otherwise be lossy
topic::pydantic::serialize::context              # serialization context (2.7+): pass a flag such as "redact PII" into serializers instead of maintaining a second model
topic::pydantic::serialize::secrets              # SecretStr serializes as '**********', which is what makes dumping a settings object into a log safe by construction
topic::pydantic::serialize::computed             # computed fields appear in the output and in the serialization schema — a derived value that never needs a place in the input contract
```

---

## Model Configuration

```
topic::pydantic::config::model-config         # model_config = ConfigDict(...): the class attribute that replaced class Config, inherited and merged down the hierarchy
topic::pydantic::config::extra                # extra="ignore" (the default) / "forbid" / "allow" — ignore silently drops a misspelled key, which is why a public API sets forbid
topic::pydantic::config::frozen               # frozen=True: immutable and hashable instances — the config that turns a model into a value object usable as a dict key
topic::pydantic::config::validate-assignment  # validate_assignment=True runs validators on every attribute set, at the cost of a validation pass per assignment
topic::pydantic::config::from-attributes      # from_attributes=True builds from any object's attributes — the ORM-to-wire bridge, and what v1 called orm_mode
topic::pydantic::config::populate-by-name     # populate_by_name (joined by validate_by_name / validate_by_alias in 2.11) accepts the field name as well as its alias
topic::pydantic::config::alias-generator      # alias_generator=to_camel: a whole model's wire casing in one line instead of an alias on every field
topic::pydantic::config::str-config           # str_strip_whitespace, str_to_lower, str_max_length: normalization applied to every string field on the model at once
topic::pydantic::config::use-enum-values      # use_enum_values=True stores the raw value instead of the Enum member — convenient for dumps, and it changes what your code holds
topic::pydantic::config::arbitrary-types      # arbitrary_types_allowed=True to hold objects Pydantic cannot describe; they are isinstance-checked and cannot appear in a schema
topic::pydantic::config::strict               # strict=True at model level: every field refuses coercion unless it opts back out — the right default for internal service-to-service messages
topic::pydantic::config::revalidate           # revalidate_instances="never" is the DEFAULT: an existing model instance passed into another model is trusted and never re-checked
topic::pydantic::config::protected-namespaces # fields starting with model_ collide with the API surface and warn — configure protected_namespaces when the domain genuinely uses that prefix
topic::pydantic::config::defer-build          # defer_build=True postpones schema construction until first use, which is how a large model package stops dominating import time
topic::pydantic::config::hide-input           # hide_input_in_errors=True keeps the offending value out of the error report — the switch to flip before any error crosses a boundary
topic::pydantic::config::json-encoders        # json_encoders survives from v1 as a legacy hook; field serializers and Annotated serializers are the v2 answer
topic::pydantic::config::temporal             # ser_json_temporal and val_temporal_unit="milliseconds" (2.12): how dates and timestamps cross JSON
```

---

## Nested Models and Composition

```
topic::pydantic::nested::models                     # a model used as a field type validates recursively, and the error carries the full path — the message points at the leaf, not the root
topic::pydantic::nested::collections                # list[Item] and dict[str, Item] validate every element and index the errors, which is the shape most real payloads actually have
topic::pydantic::nested::forward-refs               # forward references and self-referencing models resolve automatically when the name is importable, and need model_rebuild() when it is not
topic::pydantic::nested::recursive                  # recursive structures (a tree, an expression node) are ordinary models; the recursion limit is the only thing standing between you and a hostile payload
topic::pydantic::nested::from-attributes            # from_attributes traverses nested attributes too — an ORM object graph becomes a wire model in one call, lazy loads and all
topic::pydantic::nested::instance-trusted           # an already-built model instance passed in as a nested value skips validation entirely unless revalidate_instances says otherwise
topic::pydantic::nested::composition                # compose small models instead of writing one wide one: the sub-model is reusable, and errors localize to it
topic::pydantic::nested::inheritance-vs-composition # inheritance shares fields and config, composition shares shape — inheritance between wire models tends to leak fields into the public schema
topic::pydantic::nested::partial-update             # a PATCH model of all-optional fields plus exclude_unset is the standard way to express "only what was sent"
topic::pydantic::nested::circular-imports           # models split across modules with TYPE_CHECKING imports produce unresolved refs; model_rebuild() at the bottom of the module is the fix
```

---

## Unions and Discriminated Unions

```
topic::pydantic::unions::smart                  # smart mode (the v2 default): try every member strictly, then leniently, and prefer an exact type match over the leftmost one
topic::pydantic::unions::left-to-right          # union_mode="left_to_right" restores v1's first-match-wins behavior, for the cases where member order encodes intent
topic::pydantic::unions::discriminated          # Field(discriminator="type") with a Literal tag on each member: one dispatch instead of N attempts, and one error instead of N
topic::pydantic::unions::literal-tag            # every member needs a distinct Literal tag field — that is what makes the union tagged rather than guessed
topic::pydantic::unions::callable-discriminator # Discriminator with a callable plus Tag (2.5+): dispatch on a shape that is not a single literal field
topic::pydantic::unions::errors                 # an untagged union reports every member's failure, so one bad field produces a wall of errors — the strongest practical argument for tagging
topic::pydantic::unions::optional               # T | None is just a union with NoneType, and it is the one union whose smart-mode behavior never surprises anyone
topic::pydantic::unions::perf                   # discriminated unions are dramatically faster on large payloads: no speculative validation and no error accumulation
topic::pydantic::unions::envelope               # event and message envelopes are the canonical use — one Annotated union type validates every kind and version of message on the topic
```

---

## Generic Models

```
topic::pydantic::generics::model        # class Page(BaseModel, Generic[T]): the pagination or envelope wrapper written once instead of once per payload type
topic::pydantic::generics::parametrise  # Page[User] builds a real, distinct, cached model class — repeated parametrization does not repeat the schema-building work
topic::pydantic::generics::bounds       # a TypeVar bound constrains what can be substituted, and the bound is enforced at validation, not only by the type checker
topic::pydantic::generics::schema-names # the generated schema title is derived from the parametrization (Page_User_) — rename it when it is part of a published contract
topic::pydantic::generics::nested       # generics compose: Page[Response[User]] works, and every layer keeps its own validation and its own schema
topic::pydantic::generics::when         # a generic model earns its place when the wrapper repeats across many payload types; two uses is not yet a pattern
```

---

## Aliases

```
topic::pydantic::alias::alias                    # Field(alias="userId"): the wire name — and, by default, the ONLY name accepted on input once it is set
topic::pydantic::alias::validation-serialization # validation_alias and serialization_alias split the two directions: read one name, write another
topic::pydantic::alias::populate-by-name         # populate_by_name accepts both the field name and the alias, which is nearly always what tests and internal callers need
topic::pydantic::alias::choices                  # AliasChoices("user_id", "userId", "id"): accept several historical spellings on input while emitting exactly one
topic::pydantic::alias::path                     # AliasPath("data", 0, "id"): pull a field out of a nested payload without modeling the wrapper you do not care about
topic::pydantic::alias::generator                # alias_generator on the config applies a naming function to the whole model — camelCase in, snake_case internally, one line of code
topic::pydantic::alias::by-alias-dump            # the asymmetry to memorize: aliases are automatic on input and opt-in on output, which is how camelCase bugs survive to integration
topic::pydantic::alias::priority                 # alias_priority decides whether an explicit per-field alias or the model's generator wins when both are present
```

---

## JSON Schema

```
topic::pydantic::schema::generate     # model_json_schema(): JSON Schema 2020-12 generated from the model — the artifact OpenAPI 3.1, form builders, and LLM tool calls consume
topic::pydantic::schema::two-modes    # mode="validation" and mode="serialization" produce DIFFERENT schemas: computed fields, defaults, and read-only fields do not appear on both sides
topic::pydantic::schema::defs-refs    # nested models become $defs entries referenced by $ref — the reason a generated schema looks flatter than the models that produced it
topic::pydantic::schema::ref-template # ref_template rewrites those references, which is how FastAPI relocates them to #/components/schemas/…
topic::pydantic::schema::extras       # Field(title, description, examples) and json_schema_extra put the human and machine documentation in the same declaration as the type
topic::pydantic::schema::customise    # a GenerateJsonSchema subclass changes generation globally: naming, nullability style, and how unsupported types are handled
topic::pydantic::schema::per-type     # __get_pydantic_json_schema__ and WithJsonSchema[...] describe a custom type that the generator cannot infer on its own
topic::pydantic::schema::type-adapter # TypeAdapter(list[User]).json_schema(): a schema for a shape that is not a model, without inventing a wrapper model to hold it
topic::pydantic::schema::contract     # the schema is a published contract: snapshot it in CI and diff it, or a rename you thought was internal breaks every client
topic::pydantic::schema::llm-tools    # LLM tool and structured-output APIs consume exactly this schema — field descriptions and constraints become part of the model's instructions
```

---

## Validation Errors

```
topic::pydantic::errors::validation-error # ValidationError collects EVERY failure in one exception instead of raising on the first — one round trip tells the client everything
topic::pydantic::errors::errors-list      # .errors() returns dicts with type, loc, msg, input, ctx, and url — the structured form to map onto an API error payload
topic::pydantic::errors::loc              # loc is a tuple path such as ("items", 0, "price") — the field pointer that lets a UI highlight the input that failed
topic::pydantic::errors::type-codes       # error type codes (missing, int_parsing, string_too_short) are stable identifiers; msg is prose and changes between releases — branch on type
topic::pydantic::errors::json-output      # .json() and error_count(): the exception serializes itself, which is enough for most 422 responses without a translation layer
topic::pydantic::errors::input-leak       # the offending input is included by default, so a bad password field puts the password in the error and then in the log
topic::pydantic::errors::custom-error     # PydanticCustomError gives a custom rule a stable type code and a templated message, so clients can branch on it like a built-in
topic::pydantic::errors::messages         # user-facing wording belongs in the client or a message table keyed by type code — not inside the validator that raised it
topic::pydantic::errors::assertion        # AssertionError from a bare assert works, and vanishes under python -O — use raise ValueError in anything that ships
topic::pydantic::errors::union-noise      # a union multiplies errors by member count; a discriminated union collapses them back to the one error that matters
```

---

## TypeAdapter and Non-Model Validation

```
topic::pydantic::adapter::type-adapter     # TypeAdapter(T): validation, serialization, and JSON Schema for ANY type — list[User], dict[str, int], a TypedDict, an Annotated alias
topic::pydantic::adapter::reuse            # build the adapter once at module level: construction compiles a schema, and rebuilding it per call throws away the reason to use Pydantic
topic::pydantic::adapter::api              # .validate_python(), .validate_json(), .dump_python(), .dump_json(), .json_schema() — the model API without a model class
topic::pydantic::adapter::when             # reach for it when the shape is not yours to own: a bare list of items, a third-party TypedDict, a function's return type
topic::pydantic::adapter::validate-call    # @validate_call validates a function's arguments from its signature — the entry-point decorator for scripts and internal APIs
topic::pydantic::adapter::validate-return  # validate_call(validate_return=True) also checks the return value: valuable at a trust boundary, wasteful inside a hot loop
topic::pydantic::adapter::dataclasses      # @pydantic.dataclasses.dataclass: a dataclass-shaped class that validates — for code that must keep the dataclass interface
topic::pydantic::adapter::stdlib-dataclass # a plain stdlib dataclass used as a field type is validated too, without changing its definition or its imports
topic::pydantic::adapter::typeddict        # TypedDict and NamedTuple annotations validate as structures — how dict-shaped legacy payloads get typed without being rewritten
topic::pydantic::adapter::model-vs-adapter # a model when the shape has an identity, methods, and a name worth saying; a TypeAdapter when it is a transient container
```

---

## Custom Types and Extension

```
topic::pydantic::custom::annotated-alias   # the primary extension point is a named Annotated alias: type, constraints, validators, and serializer bundled and imported everywhere
topic::pydantic::custom::after-validator   # Annotated[str, AfterValidator(normalize)]: attach behavior to the TYPE rather than to every model that happens to use it
topic::pydantic::custom::core-schema       # __get_pydantic_core_schema__ on your own class: teach Pydantic how to validate a type it has never seen, including third-party ones
topic::pydantic::custom::json-schema-hook  # __get_pydantic_json_schema__ and WithJsonSchema: the schema half of the same job, so a custom type does not break OpenAPI generation
topic::pydantic::custom::instance-of       # InstanceOf[T]: accept an existing object by isinstance with no attempt to coerce or construct it
topic::pydantic::custom::skip-validation   # SkipValidation[T]: keep the annotation and the schema, pay nothing at runtime — a targeted escape hatch, not a default
topic::pydantic::custom::wrap-handler      # a wrap validator receives the handler: run the standard validation, then extend it, replace it, or recover from its failure
topic::pydantic::custom::generic-container # a custom generic container needs a core schema per parametrization — usually the point at which a plain model is the better answer
topic::pydantic::custom::core-internals    # __pydantic_core_schema__ is inspectable: the compiled description of a model, and the thing every plugin and code generator reads
```

---

## Settings Management

```
topic::pydantic::settings::package         # pydantic-settings is a SEPARATE package in v2 — BaseSettings moved out of pydantic itself and is versioned independently
topic::pydantic::settings::basesettings    # class Settings(BaseSettings): fields are populated from the environment and validated the moment the object is constructed
topic::pydantic::settings::config          # SettingsConfigDict(env_prefix=, env_file=, case_sensitive=, extra=): the settings-specific half of the model configuration
topic::pydantic::settings::sources         # default precedence: init arguments > environment > dotenv file > secrets directory > field defaults
topic::pydantic::settings::customise       # settings_customise_sources(): reorder, add, or remove sources — how Vault, a TOML file, or a config service joins the chain
topic::pydantic::settings::nested          # env_nested_delimiter="__": APP__DB__HOST populates a nested settings model, so structure survives the flat environment
topic::pydantic::settings::complex         # list and dict fields are parsed as JSON from the environment, which is why a "simple" list setting fails with a quoting error
topic::pydantic::settings::secrets-dir     # secrets_dir reads Docker and Kubernetes file-mounted secrets, one file per field, with no change to the model
topic::pydantic::settings::secretstr       # type every secret as SecretStr so a settings dump in a log, a traceback, or an error report stays redacted
topic::pydantic::settings::fail-fast       # invalid configuration raises at startup instead of at 3am on the first request that touches it — the entire point of typed config
topic::pydantic::settings::single-instance # construct Settings once and inject it; a module-level lru_cache is the usual shape, and re-reading os.environ per call is the anti-pattern
topic::pydantic::settings::file-sources    # TomlConfigSettingsSource / YamlConfigSettingsSource / JsonConfigSettingsSource for file-based configuration layers
topic::pydantic::settings::cli             # CLI sources and CliApp (pydantic-settings 2.3+): one model backing environment variables and command-line flags together
topic::pydantic::settings::twelve-factor   # config from the environment, validated into a typed object — the twelve-factor rule with something enforcing it
```

---

## Performance

```
topic::pydantic::perf::rust-core     # validation itself is Rust; what shows up in a profile is Python-side object construction and attribute access around it
topic::pydantic::perf::validate-json # model_validate_json beats json.loads followed by model_validate: one pass, and no intermediate Python objects to throw away
topic::pydantic::perf::adapter-reuse # a model or TypeAdapter built inside a hot function pays schema construction on every call — hoist it to module level
topic::pydantic::perf::validate-once # revalidating the same object at every layer is the most common self-inflicted cost: validate at the edge and pass typed objects inward
topic::pydantic::perf::construct     # model_construct skips validation for data already known good, such as a row you just wrote — measure before reaching for it, and never on input
topic::pydantic::perf::discriminated # tag your unions: speculative validation across members dominates the profile long before field count does
topic::pydantic::perf::defer-build   # defer_build and lazy imports address import time, which is what actually hurts CLIs, serverless cold starts, and test collection
topic::pydantic::perf::exclude-cost  # include/exclude filtering is computed on every call; a second purpose-built model is often cheaper than a complex exclude tree
topic::pydantic::perf::large-lists   # a million-row list of models is a million Python objects — TypeAdapter does not change that, and streaming or msgspec might
topic::pydantic::perf::measure       # measure with the real payload: nesting depth, union width, and coercion work matter far more than the number of fields
```

---

## Migrating from v1 to v2

```
topic::pydantic::v1v2::rename        # .dict()→model_dump(), .json()→model_dump_json(), parse_obj()→model_validate(), parse_raw()→model_validate_json(), .copy()→model_copy()
topic::pydantic::v1v2::config        # class Config → model_config = ConfigDict(...), with keys renamed along the way (orm_mode → from_attributes, allow_mutation → frozen)
topic::pydantic::v1v2::validators    # @validator → @field_validator, @root_validator → @model_validator, pre=True → mode="before", and allow_reuse is gone
topic::pydantic::v1v2::optional      # Optional[int] no longer implies a None default — the change that quietly turns previously optional fields into required ones
topic::pydantic::v1v2::str-coercion  # str no longer accepts int, and several other lax coercions were removed: a behavior change, not an import error
topic::pydantic::v1v2::unions        # smart union is the default; v1's left-to-right first match must now be requested explicitly
topic::pydantic::v1v2::root          # __root__ → RootModel[T], with a different API for getting the value back out
topic::pydantic::v1v2::errors        # .errors() entries changed shape: type is a string code, ctx replaced ad-hoc keys, and every message was rewritten
topic::pydantic::v1v2::shim          # import pydantic.v1 to run v1 models beside v2 during a migration — unsupported since V1 end of life and removed in V3; never mix the two inside one model tree
topic::pydantic::v1v2::v1-eol        # V1 end of life: 1.10.27 is the last release; the pydantic.v1 namespace is unsupported and removed in V3
topic::pydantic::v1v2::bump-pydantic # the bump-pydantic codemod handles the mechanical renames; the semantic changes (Optional, coercion, unions) are the manual part
topic::pydantic::v1v2::deprecations  # v1-style methods still exist in v2 and emit DeprecationWarning — turn warnings into errors in CI or the migration never actually finishes
topic::pydantic::v1v2::tutorial-lag  # most tutorials and answers online are still v1: the code imports cleanly under v2 and behaves differently, which is the worst failure mode
```

---

## Testing

```
topic::pydantic::test::what-to-test       # test YOUR constraints and validators, not the library — a test asserting that "3" becomes 3 is a test of Pydantic
topic::pydantic::test::raises             # pytest.raises(ValidationError) plus an assertion on errors()[0]["type"] and ["loc"] — assert the code, never the prose
topic::pydantic::test::boundary-cases     # every constraint deserves the value at the boundary and the value just past it; that is exactly where gt versus ge lives
topic::pydantic::test::round-trip         # validate → dump → validate must return an equal model, which catches alias, serializer, and union mistakes in a single assertion
topic::pydantic::test::equality           # model equality collapses an assertion to one line: assert result == Expected(...) instead of comparing field by field
topic::pydantic::test::factories          # polyfactory builds valid instances from the model itself, so adding a required field does not break fifty hand-written fixtures
topic::pydantic::test::hypothesis         # property-based testing over a model: generated input either validates or raises ValidationError, and never anything else
topic::pydantic::test::schema-snapshot    # snapshot model_json_schema() in a test so an accidental rename or a removed field fails CI instead of a client
topic::pydantic::test::construct-fixtures # model_construct in fixtures is fast and skips validation — which also lets a fixture hold a shape production could never produce
topic::pydantic::test::warnings-as-errors # promote serializer and deprecation warnings to errors in the test configuration; both are silent bugs otherwise
```

---

## Pydantic vs the Alternatives

```
topic::pydantic::vs::dataclasses             # dataclasses give you __init__ and __eq__ and nothing else: no coercion, no validation, no schema, no serialization rules
topic::pydantic::vs::attrs                   # attrs has converters and validators but no type-driven parsing and no schema generation — a class builder, not a boundary
topic::pydantic::vs::marshmallow             # marshmallow keeps the schema separate from the class: more explicit, more duplication, slower, and largely superseded by v2
topic::pydantic::vs::msgspec                 # msgspec is faster and stricter with a far smaller surface — the right call for raw throughput, the wrong one for rich validation
topic::pydantic::vs::typeddict-static        # TypedDict plus mypy checks code, not data; a JSON payload off the network is unchecked by definition
topic::pydantic::vs::cattrs                  # cattrs structures and unstructures with converters — the mental model is transformation, not validation
topic::pydantic::vs::jsonschema-lib          # the jsonschema library validates data against a schema document; Pydantic generates the document from code — opposite directions of authority
topic::pydantic::vs::jackson-bean-validation # Java splits the job: Jackson binds, Bean Validation constrains — Pydantic merges both into one type declaration
topic::pydantic::vs::zod                     # Zod is the closest analog in TypeScript: declare the schema, infer the type from it, validate at the edge
topic::pydantic::vs::when-not                # not for internal-only data structures, not inside a tight loop, and not as a domain model whose invariants have outgrown field validation
```

---

## Gotchas and Common Pitfalls

```
topic::pydantic::gotchas::optional-required        # x: int | None with no default is REQUIRED — the v1 habit that produces "field required" on every request
topic::pydantic::gotchas::validator-return         # a validator that forgets to return sets the field to None, and nothing warns about it
topic::pydantic::gotchas::extra-ignored            # extra="ignore" is the default: a misspelled key is dropped in silence and the caller believes it was applied
topic::pydantic::gotchas::no-assignment-validation # assignment is unvalidated by default, so a model can end up holding values it could never have been constructed with
topic::pydantic::gotchas::instance-not-revalidated # a nested model instance is trusted: mutate it after construction and the parent will never notice
topic::pydantic::gotchas::subclass-fields-lost     # returning a subclass where the parent is annotated silently drops the extra fields at serialization time
topic::pydantic::gotchas::dump-not-json            # model_dump() leaves datetime, UUID, and Decimal as Python objects, so json.dumps fails on output you assumed was JSON
topic::pydantic::gotchas::url-not-str              # HttpUrl is a Url object, not a str: comparisons, .startswith, and driver calls all need str(url)
topic::pydantic::gotchas::timestamp-int            # an int in a datetime field is read as a Unix timestamp — a stray 1 becomes 1970-01-01 instead of an error
topic::pydantic::gotchas::decimal-float            # Decimal validated from a float carries the float's binary error straight into the money; validate from the string
topic::pydantic::gotchas::frozen-shallow           # frozen=True blocks assignment but not mutation: the list inside a frozen model is still appendable
topic::pydantic::gotchas::model-prefix             # a field named model_id or model_name collides with the protected model_ namespace and warns at class creation
topic::pydantic::gotchas::forward-ref              # a model referring to a class defined later fails at first use rather than at import — call model_rebuild() where the name becomes available
topic::pydantic::gotchas::custom-exception         # a KeyError or a custom exception raised inside a validator escapes as itself: only ValueError and AssertionError become ValidationError
topic::pydantic::gotchas::error-input-leak         # errors include the offending input, so for a password field the password is now in the response and the log
topic::pydantic::gotchas::v1-in-v2                 # a pydantic.v1 model nested inside a v2 model is not a model at all — two universes that fail confusingly at the seam
topic::pydantic::gotchas::alias-blocks-name        # setting alias without populate_by_name means the field's own name is rejected, which is usually discovered by a failing test
topic::pydantic::gotchas::use-enum-values          # use_enum_values changes the attribute's runtime type to the raw value, so downstream isinstance and .name checks stop working
topic::pydantic::gotchas::mutable-default-copied   # Pydantic deep-copies mutable defaults per instance, so the dataclass rule does not apply — knowing which library you are in matters
topic::pydantic::gotchas::model-in-loop            # defining a model or a TypeAdapter inside a function recompiles the schema on every call, which is invisible until it is the profile
topic::pydantic::gotchas::validation-is-not-authz  # validation is not authorization: a perfectly well-formed payload from the wrong caller is still valid
topic::pydantic::gotchas::iterable-lazy            # an Iterable field validates lazily, so its errors surface when it is consumed — long after the try/except that wrapped construction
```

---

## Tooling and Ecosystem

```
topic::pydantic::tools::mypy-pyright      # v2 models are understood natively by pyright and by mypy with the bundled plugin — static and runtime types finally agree
topic::pydantic::tools::pydantic-settings # pydantic-settings: typed configuration from environment, dotenv, secrets files, TOML/YAML, and the command line
topic::pydantic::tools::extra-types       # pydantic-extra-types: the domain types (phone number, color, country, payment card) kept out of the core package on purpose
topic::pydantic::tools::datamodel-codegen # datamodel-code-generator turns an OpenAPI spec or a JSON Schema into models — the client half of a schema-first workflow
topic::pydantic::tools::bump-pydantic     # bump-pydantic: the v1→v2 codemod, and the only sane way to start on a large codebase
topic::pydantic::tools::polyfactory       # polyfactory generates valid instances from a model, for tests and for load data
topic::pydantic::tools::logfire           # Pydantic Logfire, from the same authors: OpenTelemetry-based instrumentation with validation-level visibility
topic::pydantic::tools::devtools          # devtools' debug() and model_dump_json(indent=2): reading a deep model without printing a wall of text
topic::pydantic::tools::fastapi           # FastAPI is Pydantic's largest consumer — request bodies, response models, and the OpenAPI document all come from these classes
topic::pydantic::tools::sqlmodel          # SQLModel fuses a Pydantic model and a SQLAlchemy table into one class: less duplication, and one class serving two boundaries that usually differ
topic::pydantic::tools::llm-libs          # LangChain, LangGraph, FastMCP, and the tool-calling APIs use models as their structured-output contract
topic::pydantic::tools::email-validator   # EmailStr needs the email-validator extra: an optional dependency that fails at import time rather than at validation time
```

---

## Real-World Patterns

```
topic::pydantic::patterns::edge-validation       # one validation boundary per process: parse at ingress, then pass typed objects inward and never re-check them
topic::pydantic::patterns::wire-vs-domain        # keep wire models separate from domain and database models — they change for different reasons and on different schedules
topic::pydantic::patterns::in-out-pair           # UserCreate / UserUpdate / UserPublic: the input and output shapes of one resource are different types, not one type with optional flags
topic::pydantic::patterns::domain-types          # domain types as Annotated aliases (Email, UserId, Money): the constraint is declared once and enforced in every model that uses it
topic::pydantic::patterns::normalise-early       # normalize in a before validator (trim, empty→None, uppercase the code) so that no caller has to remember to do it
topic::pydantic::patterns::settings-object       # one Settings model built at startup and injected — no os.environ reads scattered through the code, and no untyped strings
topic::pydantic::patterns::error-mapping         # map ValidationError.errors() onto the API's error format once, in one handler, keyed by loc and type code
topic::pydantic::patterns::message-contract      # a queue or event payload as a model with a Literal version tag; its JSON Schema is the contract you publish to producers
topic::pydantic::patterns::llm-structured-output # send model_json_schema() as the tool schema, validate the reply with model_validate_json, and retry with the errors as feedback
topic::pydantic::patterns::etl-partition         # validate rows one at a time and partition good from bad, collecting the errors — a bad batch loses one row rather than the whole file
topic::pydantic::patterns::orm-boundary          # from_attributes at the ORM-to-wire seam with an explicit response model, so a lazy relationship never serializes itself by accident
topic::pydantic::patterns::schema-in-ci          # export the schema in CI and diff it against the committed copy: contract drift becomes a failing build instead of a support ticket
topic::pydantic::patterns::versioned-models      # API versions as separate model modules with adapters between them, rather than optional fields accumulating forever in one class
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Pydantic

Pydantic decks fill with `bloom::remember` cards because the API is small and quotable — which method replaced
`.dict()`, which config key replaced `orm_mode`, which decorator replaced `@validator`. That half is nearly free, and it
stops paying after the first week. The widest gap is `bloom::analyze`, and here it is specifically **silent**:
Pydantic's characteristic failure raises nothing at all. A key was dropped because `extra` defaults to `ignore`. A
string became an integer because lax mode is the default. An alias was declared and `by_alias` was never passed. A
subclass was returned where the parent was annotated and half the payload disappeared on the way out. A validator forgot
its `return` and the field is now `None`. There is no traceback to read, so diagnosing it means reasoning about *which
layer decided* — the annotation, the model config, the validator, or the serializer — and in which direction data was
moving at the time. `bloom::apply` is the next gap: designing the model set for a real boundary, with input and output
shapes that differ, reusable constrained types, a tagged union for the polymorphic payload, and errors mapped onto the
API's own format. `bloom::understand` is narrow but load-bearing — lax coercion, and the fact that validation happens at
construction and nowhere else, explain most of the surprising behavior above it.
`bloom::evaluate` shows up in the choices the library deliberately leaves open: strict or lax, `forbid` or `ignore`, one
model or a pair, validate again at the next layer or trust what was already parsed.

| Level                 | Example card type                                                                                                                                                        |                                         |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |                                         |
| `bloom::remember`     | What is the difference between `model_dump()` and `model_dump_json()`?                                                                                                   |                                         |
| `bloom::understand`   | Why is `x: int \                                                                                                                                                         | None` with no default a required field? |
| `bloom::apply`        | Model a webhook payload: a discriminated union over three event types, a trimmed and lowercased email, and camelCase aliases in both directions                          |                                         |
| `bloom::analyze`      | A response is missing three fields the model clearly declares, and nothing raised. Enumerate every mechanism that can remove a field between validation and the wire     |                                         |
| `bloom::evaluate`     | A service consumes messages from an internal queue. Evaluate strict mode with `extra="forbid"` against lax mode with `extra="ignore"`, and recommend one with criteria   |                                         |
