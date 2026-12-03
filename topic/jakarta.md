# Jakarta EE Tag Taxonomy

Tag taxonomy for the Jakarta EE platform, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::jakarta` — all Jakarta EE specification knowledge lives under
this single root. Search with `tag:topic::jakarta*` to find every card across
every spec.

**Scope:** Each Jakarta specification gets its own second-level namespace (`annotations`, `cdi`, `config`,
`validation`, `jsonp`, `jsonb`, `xmlb`, `servlet`, `rest`, `websocket`, `mvc`, `transactions`, `persistence`, `data`,
`query`, `nosql`, `messaging`, `batch`, `authentication`, `authorization`). The taxonomy covers the spec surface
(annotations, types, contracts) and the behaviour vendor implementations are required to provide. Where Hibernate,
EclipseLink, RESTEasy, or any other implementation extends the spec, those extensions are tagged under the
corresponding `*::vendor::*` subtree. Jakarta Persistence (JPA), formerly its own `jpa.md`, keeps its full depth
under `persistence::*`.

**Version:** the `jakarta.*` namespace of Jakarta EE 9 and later (EE 9 renamed `javax.*`). Cards comparing the
legacy `javax.*` API still belong under the same Jakarta tag: the `javax.*` history is content, not taxonomy.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Persistence (entity mapping, relationships, fetching, JPQL, criteria) and CDI
(scopes, producers, events) each justify a third level. Most other specs stay
at three.

**Related files:**

None.

---

## Table of Contents

- [Common Annotations](#common-annotations)
- [Contexts and Dependency Injection (CDI)](#contexts-and-dependency-injection-cdi)
- [Jakarta Config](#jakarta-config)
- [Bean Validation](#bean-validation)
- [JSON Processing (JSON-P)](#json-processing-json-p)
- [JSON Binding (JSON-B)](#json-binding-json-b)
- [XML Binding (JAXB)](#xml-binding-jaxb)
- [Servlet](#servlet)
- [RESTful Web Services (JAX-RS)](#restful-web-services-jax-rs)
- [WebSocket](#websocket)
- [Jakarta MVC](#jakarta-mvc)
- [Jakarta Transactions (JTA)](#jakarta-transactions-jta)
- [Jakarta Persistence (JPA)](#jakarta-persistence-jpa)
- [Jakarta Data](#jakarta-data)
- [Jakarta Query](#jakarta-query)
- [Jakarta NoSQL](#jakarta-nosql)
- [Jakarta Messaging (JMS)](#jakarta-messaging-jms)
- [Jakarta Batch](#jakarta-batch)
- [Jakarta Authentication](#jakarta-authentication)
- [Jakarta Authorization](#jakarta-authorization)
- [Bloom's Guidance](#blooms-guidance)

---

## Common Annotations

The `jakarta.annotation` package — small annotations reused across nearly every
other spec.

```
topic::jakarta::annotations::resource         # @Resource — inject managed resources (DataSource, EJB, env entry)
topic::jakarta::annotations::resources        # @Resources — group multiple @Resource declarations on one class
topic::jakarta::annotations::post-construct   # @PostConstruct — lifecycle callback after dependency injection
topic::jakarta::annotations::pre-destroy      # @PreDestroy — lifecycle callback before bean removal
topic::jakarta::annotations::generated        # @Generated — mark code as machine-generated (excluded from coverage)
topic::jakarta::annotations::priority         # @Priority — ordering for interceptors, decorators, alternatives
topic::jakarta::annotations::managed-bean     # @ManagedBean (deprecated) — superseded by CDI @Named/@Inject
topic::jakarta::annotations::nullability      # @Nonnull / @Nullable (Jakarta proposal) — nullness contracts
topic::jakarta::annotations::security         # @RolesAllowed, @PermitAll, @DenyAll, @RunAs, @DeclareRoles
topic::jakarta::annotations::sql              # @DataSourceDefinition, @SqlResultSetMapping references
```

---

## Contexts and Dependency Injection (CDI)

Jakarta CDI (`jakarta.enterprise.inject` + `jakarta.inject`) is the dependency
injection backbone of Jakarta EE. The `jakarta.inject` package is the JSR-330
common DI annotations (`@Inject`, `@Qualifier`, `@Named`, `@Scope`, `@Singleton`,
`@Provider<T>`); `jakarta.enterprise.*` adds the contextual lifecycle, events,
interceptors, and decorators.

### Beans and Scopes

```
topic::jakarta::cdi::concepts                 # bean, contextual instance, dependency injection, type-safe resolution
topic::jakarta::cdi::beans                    # @Named, @Inject — bean discovery, managed beans, bean classes
topic::jakarta::cdi::scopes::dependent        # @Dependent — default scope, instance per injection point
topic::jakarta::cdi::scopes::application      # @ApplicationScoped — proxied, lazy, one per application
topic::jakarta::cdi::scopes::request          # @RequestScoped — per HTTP request / async invocation
topic::jakarta::cdi::scopes::session          # @SessionScoped — per HTTP session, must be Serializable
topic::jakarta::cdi::scopes::conversation     # @ConversationScoped — between request and session, manual begin/end
topic::jakarta::cdi::scopes::singleton        # @Singleton — eager, no proxy, one per application
topic::jakarta::cdi::scopes::pseudo-vs-normal # pseudo-scopes (@Dependent/@Singleton — no proxy) vs normal scopes (proxied)
topic::jakarta::cdi::scopes::custom           # custom scopes via @NormalScope, Context SPI implementation
```

### Injection and Resolution

```
topic::jakarta::cdi::inject::field            # @Inject on field — anti-pattern but common
topic::jakarta::cdi::inject::constructor      # @Inject on constructor — preferred for immutability and testability
topic::jakarta::cdi::inject::setter           # @Inject on setter — for optional dependencies
topic::jakarta::cdi::inject::instance         # Instance<T> — programmatic lookup, iterate qualified beans
topic::jakarta::cdi::inject::provider         # Provider<T> — deferred / on-demand resolution
topic::jakarta::cdi::inject::ambiguity        # AmbiguousResolutionException — multiple beans, no qualifier
topic::jakarta::cdi::inject::unsatisfied      # UnsatisfiedResolutionException — no bean for the type
topic::jakarta::cdi::qualifiers               # @Qualifier custom annotations, @Default, @Any
topic::jakarta::cdi::alternatives             # @Alternative + beans.xml selection — swap implementations
topic::jakarta::cdi::stereotypes              # @Stereotype — bundle scope + qualifiers + interceptors
```

### Producers, Disposers, and Events

```
topic::jakarta::cdi::producers::method        # @Produces method — programmatic bean creation
topic::jakarta::cdi::producers::field         # @Produces field — expose existing instance as a bean
topic::jakarta::cdi::disposers                # @Disposes — release resources from producer methods
topic::jakarta::cdi::events::observe          # @Observes — synchronous event observers
topic::jakarta::cdi::events::async            # @ObservesAsync — asynchronous event observers
topic::jakarta::cdi::events::event-bus        # Event<T>.fire() — programmatic event firing
topic::jakarta::cdi::events::transactional    # @TransactionalObserver — observe at AFTER_SUCCESS, BEFORE_COMPLETION
topic::jakarta::cdi::events::ordering         # @Priority on observers — control firing order
```

### Lifecycle, Interceptors, and Decorators

```
topic::jakarta::cdi::lifecycle::callbacks     # @PostConstruct, @PreDestroy on managed beans
topic::jakarta::cdi::lifecycle::startup       # @Initialized(ApplicationScoped.class) — eager startup observer
topic::jakarta::cdi::interceptors::binding    # @InterceptorBinding annotation, @Interceptor class
topic::jakarta::cdi::interceptors::around-invoke # @AroundInvoke method, InvocationContext, proceed()
topic::jakarta::cdi::interceptors::around-construct # @AroundConstruct — intercept bean construction
topic::jakarta::cdi::decorators               # @Decorator + @Delegate — alternative to interceptors for type-aware
topic::jakarta::cdi::extension                # SPI: Extension, ProcessAnnotatedType, AfterBeanDiscovery
topic::jakarta::cdi::beans-xml                # beans.xml: bean-discovery-mode (annotated/all/none), alternatives, decorators
topic::jakarta::cdi::built-in                 # built-in beans: BeanManager, Event, InjectionPoint, Conversation, HttpServletRequest
```

---

## Jakarta Config

Jakarta Config (formerly MicroProfile Config) — type-safe externalised
configuration. The package `jakarta.config` provides ordered `ConfigSource`
discovery, type conversion, and dynamic refresh.

```
topic::jakarta::config::concepts              # ConfigValue, Config, ConfigBuilder — programmatic API
topic::jakarta::config::sources               # ConfigSource SPI: properties files, env vars, system properties
topic::jakarta::config::ordinal               # ConfigSource ordinal — higher overrides lower; conventions per source
topic::jakarta::config::injection             # @ConfigProperty(name=, defaultValue=) — CDI-bound injection
topic::jakarta::config::types                 # supported conversions: primitives, Duration, URL, List<T>, Map<K,V>
topic::jakarta::config::optional              # Optional<T> — graceful handling of missing keys
topic::jakarta::config::converter             # Converter<T> SPI — register custom type converters
topic::jakarta::config::expressions           # ${other.key}, ${env.HOME:default} — expression expansion
topic::jakarta::config::profiles              # %dev, %test, %prod profile prefixes; mp.config.profile property
topic::jakarta::config::mapping               # @ConfigMapping interfaces — grouped, nested, type-safe config
topic::jakarta::config::vs-mp-config          # Jakarta Config vs MicroProfile Config — provenance, divergence
```

---

## Bean Validation

Jakarta Validation (`jakarta.validation`, formerly Bean Validation / JSR 380) —
declarative constraint validation. Hibernate Validator is the reference
implementation.

```
topic::jakarta::validation::concepts          # constraint, validator, ConstraintViolation, Validator API
topic::jakarta::validation::built-in::null    # @NotNull, @Null — distinct from @NotEmpty/@NotBlank
topic::jakarta::validation::built-in::size    # @Size(min, max) — strings, collections, arrays, maps
topic::jakarta::validation::built-in::numeric # @Min, @Max, @Positive, @Negative, @PositiveOrZero, @NegativeOrZero
topic::jakarta::validation::built-in::decimal # @DecimalMin, @DecimalMax, @Digits — BigDecimal precision
topic::jakarta::validation::built-in::string  # @NotEmpty, @NotBlank, @Pattern, @Email
topic::jakarta::validation::built-in::date    # @Past, @Future, @PastOrPresent, @FutureOrPresent
topic::jakarta::validation::built-in::collection # @NotEmpty on Collection, container element validation
topic::jakarta::validation::container         # @Valid on container elements: List<@NotBlank String>
topic::jakarta::validation::cascading         # @Valid on field — cascade validation into associated objects
topic::jakarta::validation::groups            # validation groups: Default, Create, Update — partial validation
topic::jakarta::validation::group-sequence    # @GroupSequence — ordered group validation, short-circuit
topic::jakarta::validation::custom-constraint # @Constraint(validatedBy=...) — custom annotation + validator
topic::jakarta::validation::custom-validator  # ConstraintValidator<A,T> — initialize, isValid, CDI injection
topic::jakarta::validation::class-level       # class-level constraint vs property-level — when each
topic::jakarta::validation::cross-field       # cross-field constraints on the class itself
topic::jakarta::validation::method            # @Valid on parameters, @ConstraintValidator on methods, executable validation
topic::jakarta::validation::message           # ValidationMessages.properties, {min}, {value} placeholders, locale
topic::jakarta::validation::payload           # constraint payload — carry metadata to violation handlers
topic::jakarta::validation::violation         # ConstraintViolation: getMessage, getInvalidValue, getPropertyPath
topic::jakarta::validation::integration::jpa  # auto-validation pre-persist, pre-update, pre-remove via lifecycle
topic::jakarta::validation::integration::rest # @Valid on JAX-RS parameters, ConstraintViolationException → 400
```

---

## JSON Processing (JSON-P)

Jakarta JSON Processing (`jakarta.json`) — low-level JSON streaming and object
model API. Ships in every Jakarta server; predates Jackson and JSON-B.

```
topic::jakarta::jsonp::concepts               # streaming model vs object model — when to use each
topic::jakarta::jsonp::object::value          # JsonValue, JsonObject, JsonArray, JsonString, JsonNumber
topic::jakarta::jsonp::object::builder        # Json.createObjectBuilder, Json.createArrayBuilder — immutable build
topic::jakarta::jsonp::object::reader         # JsonReader.readObject(), readArray() — DOM-style parse
topic::jakarta::jsonp::object::writer         # JsonWriter, JsonGenerator config (PRETTY_PRINTING)
topic::jakarta::jsonp::stream::parser         # JsonParser — token-by-token streaming reads
topic::jakarta::jsonp::stream::generator      # JsonGenerator — token-by-token streaming writes
topic::jakarta::jsonp::pointer                # JSON Pointer (RFC 6901) — JsonPointer.getValue(target)
topic::jakarta::jsonp::patch                  # JSON Patch (RFC 6902), JSON Merge Patch (RFC 7396)
topic::jakarta::jsonp::vs-jackson             # JSON-P low-level vs Jackson — when each is appropriate
```

---

## JSON Binding (JSON-B)

Jakarta JSON Binding (`jakarta.json.bind`) — POJO ↔ JSON via annotations.
Yasson is the reference implementation. Sits on top of JSON-P.

```
topic::jakarta::jsonb::concepts               # Jsonb, JsonbBuilder, default mapping rules
topic::jakarta::jsonb::field::property        # @JsonbProperty — rename, mark required, customise serialization
topic::jakarta::jsonb::field::transient       # @JsonbTransient — exclude field from serialization
topic::jakarta::jsonb::field::nillable        # @JsonbNillable — emit null fields explicitly
topic::jakarta::jsonb::field::date-format     # @JsonbDateFormat — locale-aware date formatting
topic::jakarta::jsonb::field::number-format   # @JsonbNumberFormat — locale-aware number formatting
topic::jakarta::jsonb::config                 # JsonbConfig: PROPERTY_NAMING_STRATEGY, FORMATTING, NULL_VALUES
topic::jakarta::jsonb::naming-strategy        # naming strategies: IDENTITY, LOWER_CASE_WITH_DASHES, UPPER_CAMEL_CASE
topic::jakarta::jsonb::adapter                # JsonbAdapter<Original,Adapted> — bidirectional type adapter
topic::jakarta::jsonb::serializer             # JsonbSerializer/JsonbDeserializer — full streaming control
topic::jakarta::jsonb::polymorphic            # @JsonbTypeInfo, @JsonbSubtype — polymorphic JSON (Jakarta JSON-B 3.0+)
topic::jakarta::jsonb::vs-jackson             # JSON-B vs Jackson — feature parity, performance, ecosystem
```

---

## XML Binding (JAXB)

Jakarta XML Binding (`jakarta.xml.bind`) — POJO ↔ XML via annotations. JAXB
under the new package name. Used heavily in SOAP, configuration files, and
legacy integration.

```
topic::jakarta::xmlb::concepts                # JAXBContext, Marshaller, Unmarshaller — context per package
topic::jakarta::xmlb::root                    # @XmlRootElement — top-level XML element binding
topic::jakarta::xmlb::access                  # @XmlAccessorType: FIELD, PROPERTY, PUBLIC_MEMBER, NONE
topic::jakarta::xmlb::element                 # @XmlElement — name, namespace, required, nillable
topic::jakarta::xmlb::attribute               # @XmlAttribute vs @XmlElement — when each
topic::jakarta::xmlb::transient               # @XmlTransient — exclude from XML
topic::jakarta::xmlb::elements                # @XmlElements — choice of element types under one wrapper
topic::jakarta::xmlb::wrapper                 # @XmlElementWrapper — wrap a List<X> in <items><item>...</item></items>
topic::jakarta::xmlb::see-also                # @XmlSeeAlso — register subclasses for polymorphic marshalling
topic::jakarta::xmlb::namespace               # @XmlNs, @XmlSchema, package-info.java — namespace declarations
topic::jakarta::xmlb::adapter                 # XmlAdapter<ValueType,BoundType> — custom type conversion
topic::jakarta::xmlb::id-idref                # @XmlID, @XmlIDREF — graph references in XML
topic::jakarta::xmlb::xjc                     # xjc tool — generate JAXB classes from XSD
topic::jakarta::xmlb::schemagen               # schemagen tool — generate XSD from annotated classes
topic::jakarta::xmlb::moxy                    # EclipseLink MOXy: virtual properties, JSON via JAXB, dynamic JAXB
```

---

## Servlet

Jakarta Servlet (`jakarta.servlet`) — the foundational HTTP request/response
contract. Every Jakarta web framework (JSF, JAX-RS, MVC) ultimately runs on a
Servlet container.

```
topic::jakarta::servlet::concepts             # Servlet, ServletContext, ServletConfig — container contract
topic::jakarta::servlet::http                 # HttpServlet — doGet, doPost, doPut, doDelete, doOptions
topic::jakarta::servlet::request              # HttpServletRequest — parameters, headers, attributes, parts
topic::jakarta::servlet::response             # HttpServletResponse — status, headers, writer/output stream
topic::jakarta::servlet::session              # HttpSession — getAttribute, setAttribute, invalidate, timeout
topic::jakarta::servlet::lifecycle            # init, service, destroy — instance count, thread-safety implications
topic::jakarta::servlet::filter               # Filter — chain.doFilter(), pre/post-processing, ordering
topic::jakarta::servlet::filter::dispatcher   # filter dispatcher types: REQUEST, FORWARD, INCLUDE, ERROR, ASYNC
topic::jakarta::servlet::listener             # ServletContextListener, HttpSessionListener, ServletRequestListener
topic::jakarta::servlet::config               # web.xml vs annotation config, @WebServlet, @WebFilter, @WebListener
topic::jakarta::servlet::async                # AsyncContext, startAsync(), complete() — non-blocking servlet
topic::jakarta::servlet::async::timeout       # async timeout, AsyncListener, error handling
topic::jakarta::servlet::multipart            # @MultipartConfig, Part, getParts() — file upload
topic::jakarta::servlet::push                 # HTTP/2 server push (servlet 4.0+) — PushBuilder
topic::jakarta::servlet::error-page           # web.xml <error-page>, @WebServlet error pages, status vs exception
topic::jakarta::servlet::security             # web.xml security-constraint, @ServletSecurity, @HttpConstraint
topic::jakarta::servlet::cookies              # Cookie API — name, value, maxAge, path, domain, secure, httpOnly
topic::jakarta::servlet::dispatcher           # RequestDispatcher.forward vs include — server-side composition
topic::jakarta::servlet::context-path         # context path, servlet path, path info — URL resolution rules
```

---

## RESTful Web Services (JAX-RS)

Jakarta REST (`jakarta.ws.rs`, formerly JAX-RS) — annotation-driven REST API.
RESTEasy and Jersey are the dominant implementations.

```
topic::jakarta::rest::resource                # @Path on resource class, sub-resources, root vs sub-resource
topic::jakarta::rest::http-methods            # @GET, @POST, @PUT, @DELETE, @PATCH, @HEAD, @OPTIONS
topic::jakarta::rest::params::path            # @PathParam — segment binding, regex constraints
topic::jakarta::rest::params::query           # @QueryParam — query string binding, default values, lists
topic::jakarta::rest::params::header          # @HeaderParam — request header binding
topic::jakarta::rest::params::cookie          # @CookieParam — cookie binding by name
topic::jakarta::rest::params::form            # @FormParam — application/x-www-form-urlencoded body
topic::jakarta::rest::params::matrix          # @MatrixParam — URI matrix parameters (rare in practice)
topic::jakarta::rest::params::bean            # @BeanParam — group multiple params into a single object
topic::jakarta::rest::params::default-value   # @DefaultValue — default for missing parameters
topic::jakarta::rest::params::encoded         # @Encoded — preserve URL encoding instead of auto-decoding
topic::jakarta::rest::media-type              # @Produces, @Consumes — content negotiation by Accept/Content-Type
topic::jakarta::rest::response                # Response.ok(), Response.status(), ResponseBuilder, GenericEntity
topic::jakarta::rest::context                 # @Context — UriInfo, HttpHeaders, SecurityContext, Request, Providers
topic::jakarta::rest::providers::body-reader  # MessageBodyReader<T> — request body deserialization
topic::jakarta::rest::providers::body-writer  # MessageBodyWriter<T> — response body serialization
topic::jakarta::rest::providers::exception    # ExceptionMapper<E extends Throwable> — exception → response
topic::jakarta::rest::providers::context      # ContextResolver<T> — provide context-specific instances (e.g. ObjectMapper)
topic::jakarta::rest::providers::param-converter # ParamConverterProvider — custom @PathParam/@QueryParam types
topic::jakarta::rest::filter::container       # ContainerRequestFilter, ContainerResponseFilter — server-side
topic::jakarta::rest::filter::client          # ClientRequestFilter, ClientResponseFilter — client-side
topic::jakarta::rest::filter::name-binding    # @NameBinding — apply filter only to annotated resources
topic::jakarta::rest::filter::pre-matching    # @PreMatching — filter runs before resource matching
topic::jakarta::rest::interceptor             # ReaderInterceptor, WriterInterceptor — body transformation
topic::jakarta::rest::async                   # @Suspended AsyncResponse, ManagedAsync, CompletionStage<T> return
topic::jakarta::rest::sse::server             # SseEventSink, OutboundSseEvent — Server-Sent Events
topic::jakarta::rest::sse::client             # SseEventSource — client-side SSE subscription
topic::jakarta::rest::client                  # JAX-RS Client API — Client, WebTarget, Invocation
topic::jakarta::rest::client::reactive        # rx().get() — CompletionStage / RxJava reactive invokers
topic::jakarta::rest::application             # Application class — getClasses, getSingletons, ApplicationPath
topic::jakarta::rest::uri-builder             # UriBuilder.fromUri(), .path(), .queryParam(), .build()
topic::jakarta::rest::link                    # Link, Link.fromMethod() — HATEOAS link headers
topic::jakarta::rest::cors                    # CORS via container filter — Origin, preflight, credentials
topic::jakarta::rest::validation              # @Valid on resource parameters, ConstraintViolationException → 400
topic::jakarta::rest::testing                 # JerseyTest, RESTEasy ArquillianTest, in-memory server
```

---

## WebSocket

Jakarta WebSocket (`jakarta.websocket`) — bidirectional full-duplex messaging
over a single TCP connection. Annotation-driven endpoints + a programmatic
endpoint API.

```
topic::jakarta::websocket::concepts           # WebSocket protocol (RFC 6455), upgrade handshake, frames
topic::jakarta::websocket::server             # @ServerEndpoint — path, subprotocols, encoders, decoders
topic::jakarta::websocket::client             # @ClientEndpoint, ContainerProvider, ClientEndpointConfig
topic::jakarta::websocket::lifecycle          # @OnOpen, @OnClose, @OnMessage, @OnError lifecycle
topic::jakarta::websocket::session            # Session API — getId, getBasicRemote, getAsyncRemote
topic::jakarta::websocket::path-params        # @PathParam — segment binding on @ServerEndpoint
topic::jakarta::websocket::messages::text     # text frames — String message handler
topic::jakarta::websocket::messages::binary   # binary frames — ByteBuffer / InputStream
topic::jakarta::websocket::messages::pong     # ping/pong control frames — keepalive handling
topic::jakarta::websocket::messages::partial  # partial messages — boolean isLast parameter
topic::jakarta::websocket::encoders           # Encoder.Text<T>, Encoder.Binary<T> — outbound conversion
topic::jakarta::websocket::decoders           # Decoder.Text<T>, Decoder.Binary<T> — inbound conversion
topic::jakarta::websocket::config             # ServerEndpointConfig.Configurator — modify handshake
topic::jakarta::websocket::broadcast          # iterating Session list, sendText to all — broadcasting pattern
topic::jakarta::websocket::security           # auth via HTTP handshake, principal propagation, origin check
topic::jakarta::websocket::scaling            # session affinity, distributing across nodes — Redis pub/sub patterns
topic::jakarta::websocket::vs-sse             # WebSocket vs SSE — bidirectional vs unidirectional, browser support
```

---

## Jakarta MVC

Jakarta MVC (`jakarta.mvc`) — action-based MVC framework built on top of
JAX-RS. Distinct from JSF (component-based). Krazo is the reference
implementation.

```
topic::jakarta::mvc::concepts                 # action-based MVC vs component-based JSF — when to use MVC
topic::jakarta::mvc::controller               # @Controller — marker on JAX-RS resource methods/classes
topic::jakarta::mvc::view                     # view name returned from controller — template engine resolution
topic::jakarta::mvc::view-engine              # ViewEngine SPI — JSP, Facelets, Thymeleaf, Mustache adapters
topic::jakarta::mvc::models                   # Models — request-scoped key-value bag for view data
topic::jakarta::mvc::binding                  # @MvcBinding — opt-in binding error handling vs default 400
topic::jakarta::mvc::redirect                 # @RedirectScoped — flash scope across redirects
topic::jakarta::mvc::csrf                     # @CsrfProtected, csrf token generation, x-www-form-urlencoded
topic::jakarta::mvc::events                   # @BeforeController, @AfterController, AfterProcessViewEvent
topic::jakarta::mvc::i18n                     # locale resolution, @Named messages bundle
topic::jakarta::mvc::testing                  # MVC slice tests, MockMvc-style approaches with Krazo
```

---

## Jakarta Transactions (JTA)

Jakarta Transactions (`jakarta.transaction`) — programmatic and declarative
transaction demarcation. Spans JDBC, JMS, JPA. JTA managers: Narayana, Atomikos.

```
topic::jakarta::transactions::concepts        # ACID, two-phase commit (2PC), XA, transaction manager role
topic::jakarta::transactions::user-tx         # UserTransaction — programmatic begin/commit/rollback
topic::jakarta::transactions::transactional   # @Transactional — declarative transactions on managed beans
topic::jakarta::transactions::tx-types        # @Transactional.TxType: REQUIRED, REQUIRES_NEW, MANDATORY, SUPPORTS, NOT_SUPPORTED, NEVER
topic::jakarta::transactions::rollback-on     # rollbackOn, dontRollbackOn — exception classes triggering rollback
topic::jakarta::transactions::sync            # Synchronization — beforeCompletion / afterCompletion callbacks
topic::jakarta::transactions::tx-sync-registry # TransactionSynchronizationRegistry — registry-based sync, resources
topic::jakarta::transactions::xa              # XAResource, XID — XA two-phase commit protocol
topic::jakarta::transactions::status          # Status constants: STATUS_ACTIVE, STATUS_MARKED_ROLLBACK, STATUS_COMMITTED
topic::jakarta::transactions::distributed     # distributed transactions across JMS + JDBC + JPA — XA pitfalls
topic::jakarta::transactions::vs-spring-tx    # JTA @Transactional vs Spring @Transactional — differences in semantics
```

---

## Jakarta Persistence (JPA)

Jakarta Persistence (`jakarta.persistence`) — the ORM specification. Hibernate,
EclipseLink, and OpenJPA are the dominant providers. Spring Data JPA integrates
with this layer (`spring.md::topic::spring::data::jpa`).

### Core Concepts

```
topic::jakarta::persistence::concepts::spec-vs-impl    # JPA spec vs Hibernate/EclipseLink as the provider
topic::jakarta::persistence::concepts::persistence-unit # persistence.xml, persistence unit, provider config, datasource binding
topic::jakarta::persistence::concepts::entity          # @Entity, @Table, managed vs detached vs transient vs removed states
topic::jakarta::persistence::concepts::lifecycle       # entity lifecycle: new → managed → detached → removed
topic::jakarta::persistence::concepts::orm             # ORM mapping model: object graph ↔ relational schema
```

### Entity Mapping

```
topic::jakarta::persistence::mapping::basic            # @Column: name, nullable, length, unique, insertable, updatable
topic::jakarta::persistence::mapping::types            # @Basic, @Enumerated (ORDINAL vs STRING), @Temporal (legacy), @Lob
topic::jakarta::persistence::mapping::embedded         # @Embeddable, @Embedded, @AttributeOverride — value objects in entities
topic::jakarta::persistence::mapping::converter        # @Convert, AttributeConverter<X,Y>, autoApply, encrypted fields
topic::jakarta::persistence::mapping::transient        # @Transient — exclude field from persistence
topic::jakarta::persistence::mapping::formula          # @Formula (Hibernate) — read-only computed SQL column
topic::jakarta::persistence::mapping::column-def       # columnDefinition, custom DDL, DB-specific types
topic::jakarta::persistence::mapping::generated        # @Generated, @GeneratedValue vs database-generated columns
```

### Relationships

```
topic::jakarta::persistence::relations::one-to-one     # @OneToOne, shared PK vs FK, optional, orphanRemoval
topic::jakarta::persistence::relations::many-to-one    # @ManyToOne, @JoinColumn, FK column name, nullable
topic::jakarta::persistence::relations::one-to-many    # @OneToMany, mappedBy (bidirectional), orphanRemoval, cascade
topic::jakarta::persistence::relations::many-to-many   # @ManyToMany, @JoinTable, join columns, owning side
topic::jakarta::persistence::relations::bidirectional  # owning side vs inverse side, mappedBy contract, helper methods
topic::jakarta::persistence::relations::cascade        # CascadeType: PERSIST, MERGE, REMOVE, REFRESH, DETACH, ALL — pitfalls
topic::jakarta::persistence::relations::orphan-removal # orphanRemoval=true, difference from CascadeType.REMOVE
topic::jakarta::persistence::relations::join-column    # @JoinColumn, @JoinColumns (composite FK), foreignKey constraint
topic::jakarta::persistence::relations::join-table     # @JoinTable, name, joinColumns, inverseJoinColumns
```

### Identifier Generation

```
topic::jakarta::persistence::id::strategies            # GenerationType: AUTO, IDENTITY, SEQUENCE, TABLE, UUID (JPA 3.1)
topic::jakarta::persistence::id::sequence              # @SequenceGenerator, allocationSize (batching), initialValue
topic::jakarta::persistence::id::identity              # IDENTITY: no batch insert, post-insert SELECT
topic::jakarta::persistence::id::composite             # @EmbeddedId, @IdClass — composite primary keys
topic::jakarta::persistence::id::uuid                  # UUID PK: @UuidGenerator (Hibernate 6), type considerations
topic::jakarta::persistence::id::natural               # natural vs surrogate keys, @NaturalId (Hibernate), cache lookup
```

### Inheritance Mapping

```
topic::jakarta::persistence::inheritance::single-table # SINGLE_TABLE: discriminator column, nullable columns, one table
topic::jakarta::persistence::inheritance::joined       # JOINED: one table per class, FK join to parent, clean schema
topic::jakarta::persistence::inheritance::table-per    # TABLE_PER_CLASS: no joins, duplicated columns, polymorphic queries costly
topic::jakarta::persistence::inheritance::mapped-super # @MappedSuperclass: shared fields, no polymorphic queries
topic::jakarta::persistence::inheritance::discriminator # @DiscriminatorColumn, @DiscriminatorValue, formula discriminator
topic::jakarta::persistence::inheritance::tradeoffs    # performance vs schema normalization comparison
```

### EntityManager and Persistence Context

```
topic::jakarta::persistence::em::operations            # persist, merge, remove, find, getReference, flush, refresh, detach
topic::jakarta::persistence::em::find-vs-reference     # find() vs getReference() — entity vs proxy, when each is appropriate
topic::jakarta::persistence::em::flush                 # FlushModeType: AUTO vs COMMIT, when SQL is sent, dirty checking
topic::jakarta::persistence::em::dirty-checking        # automatic dirty checking on flush, snapshot comparison
topic::jakarta::persistence::em::identity-map          # first-level cache (identity map), repeated finds return same instance
topic::jakarta::persistence::em::detach-merge          # detach then merge, merge semantics, copy vs update
topic::jakarta::persistence::em::clear                 # em.clear(), memory management for batch operations
```

### JPQL and Criteria API

```
topic::jakarta::persistence::jpql::basics              # entity-centric syntax, FROM Entity e, case sensitivity rules
topic::jakarta::persistence::jpql::select              # SELECT e, SELECT e.field, SELECT NEW dto(...), constructor expressions
topic::jakarta::persistence::jpql::where               # WHERE, BETWEEN, IN, LIKE, IS NULL, IS EMPTY, MEMBER OF
topic::jakarta::persistence::jpql::joins               # INNER JOIN, LEFT JOIN, JOIN FETCH, path expressions vs explicit join
topic::jakarta::persistence::jpql::aggregation         # GROUP BY, HAVING, COUNT, SUM, MIN, MAX, AVG
topic::jakarta::persistence::jpql::named-query         # @NamedQuery, @NamedNativeQuery — compiled at startup, reuse
topic::jakarta::persistence::jpql::parameters          # positional (?1) vs named (:name) parameters, type safety
topic::jakarta::persistence::criteria::basics          # CriteriaBuilder, CriteriaQuery, Root<T>, Predicate — type-safe queries
topic::jakarta::persistence::criteria::predicates      # cb.equal, cb.like, cb.between, cb.and, cb.or, cb.not
topic::jakarta::persistence::criteria::joins           # join(), fetch() in Criteria API
topic::jakarta::persistence::criteria::metamodel       # JPA static metamodel, Entity_.field, annotation processor generation
```

### Native SQL and Stored Procedures

```
topic::jakarta::persistence::native::query             # createNativeQuery, @SqlResultSetMapping, ColumnResult/EntityResult
topic::jakarta::persistence::native::named             # @NamedNativeQuery, result set mappings
topic::jakarta::persistence::native::stored-proc       # @NamedStoredProcedureQuery, StoredProcedureQuery, IN/OUT params
```

### Fetching Strategy

```
topic::jakarta::persistence::fetch::eager-lazy         # FetchType.EAGER vs LAZY, per-relationship defaults
topic::jakarta::persistence::fetch::n-plus-one         # N+1 problem: what it is, how to diagnose (SQL logging, statistics)
topic::jakarta::persistence::fetch::join-fetch         # JOIN FETCH in JPQL — solve N+1 for to-one and to-many
topic::jakarta::persistence::fetch::entity-graph       # @EntityGraph, @NamedEntityGraph, attributePaths — dynamic fetch plan
topic::jakarta::persistence::fetch::batch-size         # @BatchSize (Hibernate), batch loading for collections
topic::jakarta::persistence::fetch::subselect          # @Fetch(FetchMode.SUBSELECT) — single subquery to load all collections
topic::jakarta::persistence::fetch::dto-projection     # SELECT NEW / interface projection — avoid loading full entity graph
topic::jakarta::persistence::fetch::cartesian-product  # multiple JOIN FETCH on collections: Cartesian product and MultipleBagFetchException
```

### Caching

```
topic::jakarta::persistence::cache::first-level        # first-level cache = persistence context / EntityManager scope
topic::jakarta::persistence::cache::second-level       # second-level cache, shared across sessions, provider-specific
topic::jakarta::persistence::cache::region             # cache regions, @Cache (Hibernate), @Cacheable (JPA), region config
topic::jakarta::persistence::cache::strategies         # CacheConcurrencyStrategy: READ_ONLY, NONSTRICT_READ_WRITE, READ_WRITE, TRANSACTIONAL
topic::jakarta::persistence::cache::query-cache        # query cache, caching JPQL result sets, dependency on table regions
topic::jakarta::persistence::cache::invalidation       # when second-level cache is invalidated, write operations, clustering
```

### Locking

```
topic::jakarta::persistence::locking::optimistic       # @Version, OptimisticLockException, version column types
topic::jakarta::persistence::locking::optimistic::modes # OPTIMISTIC vs OPTIMISTIC_FORCE_INCREMENT LockModeType
topic::jakarta::persistence::locking::pessimistic      # PESSIMISTIC_READ (shared lock), PESSIMISTIC_WRITE (exclusive lock)
topic::jakarta::persistence::locking::pessimistic::timeout # lock timeout hint, PESSIMISTIC_FORCE_INCREMENT
topic::jakarta::persistence::locking::deadlock         # deadlock risks with pessimistic locking, lock ordering pattern
```

### Auditing

```
topic::jakarta::persistence::auditing::jpa             # @PrePersist, @PostPersist, @PreUpdate, @PostUpdate lifecycle callbacks
topic::jakarta::persistence::auditing::entity-listener  # @EntityListeners, separate listener class, reuse across entities
topic::jakarta::persistence::auditing::spring          # Spring Data @CreatedDate, @LastModifiedDate, @CreatedBy, AuditorAware
topic::jakarta::persistence::auditing::envers          # Hibernate Envers: @Audited, revision table, AuditReader, history queries
```

### Schema Generation and Migrations

```
topic::jakarta::persistence::schema::ddl-auto          # hibernate.hbm2ddl.auto: none/validate/update/create/create-drop
topic::jakarta::persistence::schema::validation        # validate mode: column type mismatches, missing tables caught at startup
topic::jakarta::persistence::schema::flyway            # Flyway integration with JPA, sql migrations, callbacks
topic::jakarta::persistence::schema::liquibase         # Liquibase changeset, XML/YAML/SQL formats, rollback support
topic::jakarta::persistence::schema::import-sql        # import.sql (Hibernate) — data seeding on create/create-drop
```

### Hibernate Vendor Specifics

```
topic::jakarta::persistence::hibernate::session        # Session extends EntityManager, Hibernate-specific methods
topic::jakarta::persistence::hibernate::types          # Hibernate types: @Type, custom UserType, JSON columns, array types
topic::jakarta::persistence::hibernate::filters        # @Filter, @FilterDef — dynamic WHERE clause applied globally
topic::jakarta::persistence::hibernate::soft-delete    # @SoftDelete (Hibernate 6.4+), @SQLDelete, @Where (legacy)
topic::jakarta::persistence::hibernate::multi-tenancy  # multi-tenancy strategies: SCHEMA, DATABASE, DISCRIMINATOR
topic::jakarta::persistence::hibernate::statistics     # Hibernate Statistics API, second-level cache hit ratio, query count
topic::jakarta::persistence::hibernate::batch-insert   # hibernate.jdbc.batch_size, ordered inserts, sequence vs identity impact
topic::jakarta::persistence::hibernate::proxy          # Hibernate proxy class, LazyInitializationException, initialize()
topic::jakarta::persistence::hibernate::hql            # HQL extensions over JPQL: TREAT, TYPE, KEY/VALUE in map collections
```

---

## Jakarta Data

Jakarta Data (`jakarta.data`) — repository abstraction across relational
(JPA), document, key-value, column, and graph databases. Modelled on Spring
Data and Quarkus Panache.

```
topic::jakarta::data::concepts                # repository abstraction over multiple persistence stores
topic::jakarta::data::repository              # @Repository — interface-driven CRUD; CrudRepository, BasicRepository
topic::jakarta::data::derived-queries         # method-name derivation: findByLastNameAndStatus
topic::jakarta::data::annotations::find       # @Find — explicit query method, parameter binding by name
topic::jakarta::data::annotations::query      # @Query — JDQL string queries (see Jakarta Query)
topic::jakarta::data::annotations::insert     # @Insert — explicit insert semantics, return row count or entities
topic::jakarta::data::annotations::update     # @Update — explicit update semantics
topic::jakarta::data::annotations::delete     # @Delete — explicit delete semantics
topic::jakarta::data::annotations::save       # @Save — upsert semantics
topic::jakarta::data::pagination              # PageRequest, Page<T>, CursoredPage<T> — keyset/offset pagination
topic::jakarta::data::sort                    # Sort<T>, Order<T>, dynamic ordering
topic::jakarta::data::limit                   # Limit, slice — bounded result count
topic::jakarta::data::projection              # interface and record projections
topic::jakarta::data::data-source             # @DataSourceDefinition — choose persistence store per repository
topic::jakarta::data::vs-spring-data          # Jakarta Data vs Spring Data — surface overlap and divergences
topic::jakarta::data::vs-panache              # Jakarta Data vs Quarkus Panache — repository style, active record
```

---

## Jakarta Query

Jakarta Query (JDQL) — query language extracted from JPQL into its own spec
to support Jakarta Data over non-relational stores. Subset of JPQL with
extensions for portability.

```
topic::jakarta::query::concepts               # JDQL: subset of JPQL portable across JPA / NoSQL / Document stores
topic::jakarta::query::syntax::select         # SELECT entity vs SELECT field — projections
topic::jakarta::query::syntax::where          # WHERE — operators, logical combination
topic::jakarta::query::syntax::order-by       # ORDER BY — combined with Sort<T> from Jakarta Data
topic::jakarta::query::syntax::like           # LIKE patterns — % and _ wildcards
topic::jakarta::query::syntax::in             # IN clause — collection / parameter binding
topic::jakarta::query::syntax::null           # IS NULL, IS NOT NULL — null semantics
topic::jakarta::query::parameters             # named (:name) parameters; positional banned in JDQL
topic::jakarta::query::vs-jpql                # JDQL vs JPQL — what's removed (JOIN FETCH, native SQL, etc.)
topic::jakarta::query::vs-cypher              # JDQL vs vendor query languages — when JDQL is too restrictive
```

---

## Jakarta NoSQL

Jakarta NoSQL (`jakarta.nosql`) — abstraction over document, key-value, column,
and graph databases. Eclipse JNoSQL is the reference implementation.

```
topic::jakarta::nosql::concepts               # four NoSQL families: document, key-value, column, graph
topic::jakarta::nosql::api::document          # DocumentTemplate — insert, find, query, delete on document stores
topic::jakarta::nosql::api::key-value         # KeyValueTemplate — get, put, delete on K/V stores
topic::jakarta::nosql::api::column            # ColumnTemplate — wide-column DBs (Cassandra, HBase)
topic::jakarta::nosql::api::graph             # GraphTemplate — graph DBs (Neo4j, JanusGraph)
topic::jakarta::nosql::mapping::entity        # @Entity — distinct from JPA's @Entity, NoSQL package
topic::jakarta::nosql::mapping::id            # @Id — document id / partition key — semantics per store
topic::jakarta::nosql::mapping::column        # @Column — field-level naming
topic::jakarta::nosql::mapping::convert       # AttributeConverter — type adaptation
topic::jakarta::nosql::repositories           # repository interfaces — works with Jakarta Data over NoSQL
topic::jakarta::nosql::vs-jpa                 # Jakarta NoSQL vs Jakarta Persistence — when each fits
```

---

## Jakarta Messaging (JMS)

Jakarta Messaging (`jakarta.jms`, formerly JMS) — point-to-point and
publish/subscribe messaging API. ActiveMQ, Artemis, IBM MQ, OpenMQ implement.

```
topic::jakarta::messaging::concepts           # Connection, Session, Destination, Producer, Consumer model
topic::jakarta::messaging::queue              # PTP messaging — Queue, MessageProducer, MessageConsumer
topic::jakarta::messaging::topic              # Pub/Sub messaging — Topic, durable subscribers, retained messages
topic::jakarta::messaging::message-types      # TextMessage, BytesMessage, MapMessage, ObjectMessage, StreamMessage
topic::jakarta::messaging::headers            # JMSMessageID, JMSCorrelationID, JMSReplyTo, JMSExpiration, JMSPriority
topic::jakarta::messaging::properties         # JMS properties — application-defined, used for selectors
topic::jakarta::messaging::ack-mode           # AUTO_ACKNOWLEDGE, CLIENT_ACKNOWLEDGE, DUPS_OK_ACKNOWLEDGE, SESSION_TRANSACTED
topic::jakarta::messaging::transactions       # local JMS tx vs JTA — XA across JMS + JDBC
topic::jakarta::messaging::selectors          # message selectors — SQL92-like predicate syntax
topic::jakarta::messaging::durable-subscriber # durable subscriber — survives client disconnect (topics only)
topic::jakarta::messaging::context            # JMSContext — simplified API (JMS 2.0+) replacing Connection+Session
topic::jakarta::messaging::mdb                # @MessageDriven, @ActivationConfigProperty — MDBs in Jakarta EE
topic::jakarta::messaging::request-reply      # request-reply pattern: temporary queue or correlation ID
topic::jakarta::messaging::redelivery         # redelivery delay, max delivery attempts, dead-letter queue
topic::jakarta::messaging::priority           # message priority 0–9, broker-dependent ordering guarantees
topic::jakarta::messaging::poison-message     # poison messages — failures repeating, DLQ routing
topic::jakarta::messaging::vs-amqp            # JMS vs AMQP — protocol layer vs API layer comparison
topic::jakarta::messaging::vs-kafka           # JMS vs Kafka — semantics of consumption, retention, ordering
```

---

## Jakarta Batch

Jakarta Batch (`jakarta.batch`, JSR 352) — declarative batch processing model
with checkpoint, restart, and partitioning support. JBeret is the reference
implementation.

```
topic::jakarta::batch::concepts               # Job, Step, JobInstance, JobExecution, StepExecution
topic::jakarta::batch::jsl                    # Job Specification Language — XML in META-INF/batch-jobs/
topic::jakarta::batch::operator               # JobOperator — start, restart, stop, abandon job operations
topic::jakarta::batch::repository             # JobRepository — persistence of batch metadata, history
topic::jakarta::batch::step::chunk            # chunk-oriented step: ItemReader, ItemProcessor, ItemWriter
topic::jakarta::batch::step::batchlet         # batchlet step — single-task processing without chunking
topic::jakarta::batch::reader                 # ItemReader<T> — open, readItem, checkpointInfo, close
topic::jakarta::batch::processor              # ItemProcessor<T,R> — transform/filter items, return null to skip
topic::jakarta::batch::writer                 # ItemWriter<T> — open, writeItems, checkpointInfo, close
topic::jakarta::batch::checkpoint             # checkpoint policy: item count, time, custom CheckpointAlgorithm
topic::jakarta::batch::restart                # restart semantics — resume from last checkpoint, persist state
topic::jakarta::batch::skip                   # skip-limit, skippable-exception-classes — item-level recovery
topic::jakarta::batch::retry                  # retry-limit, retryable-exception-classes — item-level retry
topic::jakarta::batch::flow                   # <flow>, <split>, <decision> — composite step orchestration
topic::jakarta::batch::partition              # <partition> — parallel step execution, PartitionMapper, PartitionReducer
topic::jakarta::batch::listener               # JobListener, StepListener, ItemReadListener, ChunkListener, RetryListener
topic::jakarta::batch::context                # JobContext, StepContext — transient/persistent user data
topic::jakarta::batch::properties             # @BatchProperty — inject job/step properties into artifacts
topic::jakarta::batch::vs-spring-batch        # Jakarta Batch vs Spring Batch — feature parity, ecosystem
```

---

## Jakarta Authentication

Jakarta Authentication (`jakarta.security.auth.message`, JASPIC) — pluggable
authentication SPI for HTTP and SOAP. Layer below `jakarta.security.enterprise`
(Jakarta Security) — defines how containers integrate authentication modules.

```
topic::jakarta::authentication::concepts      # JASPIC: pluggable authn for HTTP/SOAP layer
topic::jakarta::authentication::sam           # ServerAuthModule — validateRequest, secureResponse, cleanSubject
topic::jakarta::authentication::auth-config   # AuthConfigProvider, AuthConfigFactory — module registration
topic::jakarta::authentication::auth-status   # AuthStatus.SUCCESS, SEND_CONTINUE, SEND_FAILURE, SEND_SUCCESS
topic::jakarta::authentication::http-mech     # HttpAuthenticationMechanism (Jakarta Security) — modern facade
topic::jakarta::authentication::built-in      # @BasicAuthenticationMechanismDefinition, @FormAuthenticationMechanismDefinition
topic::jakarta::authentication::custom        # custom HttpAuthenticationMechanism for OAuth2/OIDC/JWT integration
topic::jakarta::authentication::identity-store # IdentityStore SPI — validate credentials, look up groups
topic::jakarta::authentication::identity-store::built-in # @DatabaseIdentityStoreDefinition, @LdapIdentityStoreDefinition
topic::jakarta::authentication::credential    # Credential, UsernamePasswordCredential, CallerPrincipal, GroupPrincipal
topic::jakarta::authentication::security-context # SecurityContext — getCallerPrincipal, isCallerInRole, authenticate
topic::jakarta::authentication::auto-apply    # @AutoApplySession, @RememberMe — session and remember-me semantics
topic::jakarta::authentication::vs-jaas       # Jakarta Authentication vs JAAS — relationship and overlap
```

---

## Jakarta Authorization

Jakarta Authorization (`jakarta.security.jacc`, JACC) — pluggable authorization
SPI. Defines how container security constraints map to Java SE Permissions
and how Policy providers evaluate them.

```
topic::jakarta::authorization::concepts       # JACC: pluggable authz, Permission-based contract
topic::jakarta::authorization::policy         # PolicyConfiguration, PolicyConfigurationFactory — module hooks
topic::jakarta::authorization::permissions    # WebResourcePermission, WebUserDataPermission, WebRoleRefPermission
topic::jakarta::authorization::permissions::ejb # EJBMethodPermission, EJBRoleRefPermission — module-specific permissions
topic::jakarta::authorization::context-id     # PolicyContext, context-id — link permission check to deployment
topic::jakarta::authorization::context-handler # PolicyContextHandler — supply runtime data (HttpServletRequest, Subject)
topic::jakarta::authorization::role-mapping   # @DeclareRoles, @RolesAllowed, role-link mapping in deployment descriptors
topic::jakarta::authorization::declarative    # security-constraint, auth-constraint in web.xml — what JACC translates
topic::jakarta::authorization::programmatic   # SecurityContext.isCallerInRole — programmatic role check
topic::jakarta::authorization::vs-spring-sec  # JACC vs Spring Security — declarative model, authorization manager
topic::jakarta::authorization::vs-opa         # JACC vs OPA / external authz — when to externalise policy
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Jakarta EE

Jakarta EE decks have two systemic Bloom's gaps. CDI / Persistence cards skew
heavily to `bloom::remember` (annotation names, lifecycle phases) when the
real-world cost of missing knowledge is at `bloom::analyze` and
`bloom::evaluate` (predicting bean removal, diagnosing N+1 queries, choosing
fetching strategies). Servlet / JAX-RS / WebSocket cards drift in the opposite
direction — too many `bloom::apply` cards on small features without enough
`bloom::understand` cards on the underlying request lifecycle.

| Level               | Example card type                                                                                                    |
|---------------------|----------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What are the four entity lifecycle states in Jakarta Persistence?                                                    |
| `bloom::understand` | Why does `@OneToMany` default to LAZY while `@ManyToOne` defaults to EAGER?                                          |
| `bloom::apply`      | Write a JPQL query that fetches `Order` with its `OrderItems` without an N+1 problem                                 |
| `bloom::analyze`    | Enable SQL logging — this code produces 51 queries for 50 orders. Identify the cause and fix it                      |
| `bloom::evaluate`   | Should this bidirectional `@OneToMany` use orphanRemoval or CascadeType.REMOVE? What is the difference in behaviour? |
