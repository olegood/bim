# Spring Tag Taxonomy

Tag taxonomy for the Spring ecosystem, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::spring` — all Spring knowledge lives under this single root.
Search with `tag:topic::spring*` to find every card across all Spring projects.

**Scope:** Every Spring project, each under its own second-level namespace: the Framework itself (`core`, `aop`,
`mvc`, `jdbc`, `tx`), Boot, Security, Data, Data REST, Batch, Integration, AI, Cloud, the messaging integrations
(Kafka, AMQP, Pulsar), Spring Retry (`retry`: `RetryTemplate`, `@Retryable` / `@Recover`, the retry and backoff
policy SPIs, stateful retry, and how it compares with Resilience4j, Reactor, and broker redelivery), GraphQL, Session,
HATEOAS, Modulith, Shell, Statemachine, Vault, Web Flow, Web Services, gRPC, LDAP, REST Docs, and Authorization
Server, plus the cross-cutting test infrastructure (`test`, `testing`) and utility types (`util`). How Batch, AMQP,
and Kafka use Spring Retry stays with those projects. The libraries and specs Spring builds on own their depth in
their own files.

**Version:** no single version for the ecosystem. The `retry::*` tags target Spring Retry 2.x (Java 17 baseline,
`jakarta.*` namespace); where 1.x behavior differs (Java 8 baseline, `javax.*`), the tag notes the divergence.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Spring Security's filter chain, authentication, and authorization each justify
a fourth level. Spring Retry (`retry::*`) uses a fourth level throughout, and a fifth for the `@Retryable`
attributes and the composite and circuit-breaker retry policies. Elsewhere a tag gets a fourth level only for a
distinct part of its own subject (`boot::actuator::*`, `boot::autoconfiguration::*`, `boot::properties::*`,
`data::jpa::*`, `cloud::openfeign::*`, and single leaves such as `core::bean-scope::proxy`). Everything else stays
at three.

**Related files:**

- `jakarta.md` — `topic::jakarta::persistence::*` owns Jakarta Persistence (JPA / Hibernate) behind `data::jpa`
- `junit.md` — `topic::junit::*` owns test structure and lifecycle
- `mockito.md` — `topic::mockito::*` owns mocking and test doubles behind `test::mock-beans` and `testing::*`
- `observability.md` — `topic::obs::prometheus::instrumentation::java` owns the Micrometer Prometheus registry and
  scraping; this file keeps Actuator, custom meters (`boot::actuator::metrics`), and Micrometer Tracing in Spring
- `linux.md` — `topic::linux::cron::*` owns cron expressions, Spring's six-field dialect included; this file keeps
  `@Scheduled` itself (`core::scheduling`)

---

## Table of Contents

- [Spring Core (IoC, DI, Container)](#spring-core-ioc-di-container)
- [Aspect-Oriented Programming](#aspect-oriented-programming)
- [Spring Boot](#spring-boot)
- [Spring MVC and REST](#spring-mvc-and-rest)
- [Spring Security](#spring-security)
- [Spring Data](#spring-data)
- [Spring Data REST](#spring-data-rest)
- [Spring JDBC and Transactions](#spring-jdbc-and-transactions)
- [Spring Batch](#spring-batch)
- [Spring Integration](#spring-integration)
- [Spring AI](#spring-ai)
- [Spring Cloud](#spring-cloud)
- [Spring for Apache Kafka](#spring-for-apache-kafka)
- [Spring AMQP](#spring-amqp)
- [Spring Retry](#spring-retry)
- [Spring for GraphQL](#spring-for-graphql)
- [Spring Session](#spring-session)
- [Spring HATEOAS](#spring-hateoas)
- [Spring Modulith](#spring-modulith)
- [Spring Shell](#spring-shell)
- [Spring Statemachine](#spring-statemachine)
- [Spring Vault](#spring-vault)
- [Spring Web Flow](#spring-web-flow)
- [Spring Web Services](#spring-web-services)
- [Spring gRPC](#spring-grpc)
- [Spring LDAP](#spring-ldap)
- [Spring for Apache Pulsar](#spring-for-apache-pulsar)
- [Spring REST Docs](#spring-rest-docs)
- [Spring Authorization Server](#spring-authorization-server)
- [Spring Test Infrastructure](#spring-test-infrastructure)
- [Spring Util](#spring-util)
- [Bloom's Guidance](#blooms-guidance)

---

## Spring Core (IoC, DI, Container)

The container fundamentals: what a bean is, how it is wired, and the edge cases (ambiguous dependencies,
scoped proxies, lifecycle callbacks).

```
topic::spring::core::ioc                   # Inversion of Control, dependency injection as a form of IoC, who creates and wires objects, contrast with new and the Service Locator pattern
topic::spring::core::bean-definition       # BeanDefinition, bean name, aliases, class, scope
topic::spring::core::bean-lifecycle        # instantiation → populate properties → BeanPostProcessor → init → destroy
topic::spring::core::bean-scope            # singleton, prototype, request, session, application, websocket — when to use each
topic::spring::core::bean-scope::proxy     # scoped proxy: why prototype injected into singleton needs a proxy
topic::spring::core::component-scan        # @ComponentScan, basePackages, filters, @Component stereotypes
topic::spring::core::configuration         # @Configuration vs @Component for @Bean methods — CGLIB proxy difference
topic::spring::core::configuration::lite   # lite mode @Bean (on @Component): no CGLIB, inter-bean calls not intercepted
topic::spring::core::import                # @Import, @ImportResource, splitting configuration across several @Configuration classes
topic::spring::core::config-choices        # @Bean methods vs component scanning vs XML: when each fits, mixing them
topic::spring::core::autowiring            # @Autowired resolution order: type → qualifier → name
topic::spring::core::autowiring::ambiguity # NoUniqueBeanDefinitionException, @Primary, @Qualifier, @Resource
topic::spring::core::autowiring::optional  # @Autowired(required=false), Optional<T>, ObjectProvider<T>
topic::spring::core::constructor-inject    # constructor injection as default — why it enables immutability and testability
topic::spring::core::field-inject          # field injection anti-pattern — why it breaks testability and hides dependencies
topic::spring::core::setter-inject         # setter injection — when appropriate (optional dependencies)
topic::spring::core::lazy                  # @Lazy on bean definition vs @Lazy on injection point
topic::spring::core::depends-on            # @DependsOn — explicit ordering for non-obvious dependencies
topic::spring::core::creation-order        # dependency-driven singleton order, post-processors first, circular dependencies (BeanCurrentlyInCreationException)
topic::spring::core::factory-method        # @Bean factory methods, static @Bean, FactoryBean<T> contract
topic::spring::core::profile               # @Profile, spring.profiles.active, default profile, profile expressions
topic::spring::core::conditional           # @Conditional, Condition interface, @ConditionalOnProperty pattern
topic::spring::core::environment           # Environment, PropertySource, @PropertySource, property resolution order
topic::spring::core::spel                  # Spring Expression Language: #{...} in @Value, XML, @PreAuthorize
topic::spring::core::event                 # ApplicationEvent, ApplicationListener, @EventListener, async events
topic::spring::core::async                 # @Async, @EnableAsync, executor selection, return types, AsyncConfigurer, AsyncUncaughtExceptionHandler
topic::spring::core::scheduling            # @Scheduled, @EnableScheduling, fixedRate vs fixedDelay, initialDelay, ThreadPoolTaskScheduler
topic::spring::core::caching               # @Cacheable, @CachePut, @CacheEvict, @Caching, @EnableCaching, CacheManager, key and condition
topic::spring::core::resilience            # Framework 7 built-ins: RetryTemplate in core.retry, @Retryable, @ConcurrencyLimit, @EnableResilientMethods (not the Spring Retry project)
topic::spring::core::resource              # Resource abstraction, ResourceLoader, classpath: / file: / https: prefixes
topic::spring::core::beanfactory           # BeanFactory vs ApplicationContext — extra capabilities of AppCtx
topic::spring::core::application-context   # AnnotationConfigApplicationContext, getBean() variants, close(), registerShutdownHook()
topic::spring::core::beanpostprocessor     # BeanPostProcessor contract, postProcessBeforeInitialization / After
topic::spring::core::bfpp                  # BeanFactoryPostProcessor, PropertySourcesPlaceholderConfigurer
topic::spring::core::init-destroy          # @PostConstruct, @PreDestroy, InitializingBean, DisposableBean, init-method
topic::spring::core::parent-child-ctx      # parent-child ApplicationContext hierarchy, visibility rules
```

---

## Aspect-Oriented Programming

```
topic::spring::aop::concepts              # join point, pointcut, advice, aspect, weaving — definitions and relationships
topic::spring::aop::aspect                # @Aspect class: an aspect bean grouping pointcuts and advice, enabled by @EnableAspectJAutoProxy
topic::spring::aop::proxy-model           # Spring AOP uses JDK dynamic proxies (interface) or CGLIB (class) — proxy limitations
topic::spring::aop::proxy-limitation      # self-invocation bypass: calling a @Transactional / @Retryable / @Async method from the same bean skips the advice
topic::spring::aop::aspectj-syntax        # @Aspect, @Pointcut, execution(), within(), bean(), @annotation() expressions
topic::spring::aop::advice-types          # @Before, @After, @AfterReturning, @AfterThrowing, @Around — invocation order
topic::spring::aop::around-advice         # ProceedingJoinPoint, proceed(), altering return value, exception handling
topic::spring::aop::pointcut-combine      # &&, ||, ! combining pointcut expressions
topic::spring::aop::ordering              # @Order on aspects, Ordered interface, advice ordering within same joinpoint
topic::spring::aop::introduction          # @DeclareParents — adding interface implementation to existing beans
```

---

## Spring Boot

Core auto-configuration, application setup, and operational concerns shared across
all Spring Boot applications.

```
topic::spring::boot::autoconfiguration           # @EnableAutoConfiguration, @Conditional*, spring.factories / AutoConfiguration.imports
topic::spring::boot::autoconfiguration::order    # @AutoConfigureBefore / After, AutoConfigureOrder
topic::spring::boot::autoconfiguration::override # exclude / excludeName, spring.autoconfigure.exclude, defining your own @Bean, overriding through properties
topic::spring::boot::autoconfiguration::report   # why an auto-configuration did or did not apply: --debug, ConditionEvaluationReport, /actuator/conditions
topic::spring::boot::autoconfig                  # @AutoConfiguration classes: conditional beans that back off when the application defines its own
topic::spring::boot::starters                    # starter POMs, transitive dependency management, custom starters
topic::spring::boot::dependency-management       # spring-boot-starter-parent, spring-boot-dependencies BOM, overriding a managed version
topic::spring::boot::properties                  # application.yml, @ConfigurationProperties, @Value, relaxed binding
topic::spring::boot::properties::binding         # binding validation: @Validated on @ConfigurationProperties, @NotNull etc.
topic::spring::boot::properties::sources         # property source precedence, config file locations, spring.config.import, environment variables, command-line arguments
topic::spring::boot::profiles                    # spring.profiles.active, profile groups, profile-specific config files
topic::spring::boot::beans                       # @SpringBootApplication = @Configuration + @EnableAutoConfiguration + @ComponentScan
topic::spring::boot::lifecycle                   # ApplicationContext events, SpringApplicationRunListener, startup ordering
topic::spring::boot::actuator                    # /actuator endpoints, health, info, metrics, custom HealthIndicator
topic::spring::boot::actuator::security          # management.endpoints.web.exposure.include, securing /actuator
topic::spring::boot::actuator::endpoints         # per-endpoint access (formerly enabled), base-path, management.server.port, custom @Endpoint with @ReadOperation / @WriteOperation
topic::spring::boot::actuator::metrics           # custom metrics: MeterRegistry, Counter, Gauge, Timer, DistributionSummary, tags, @Timed, MeterBinder, /actuator/metrics
topic::spring::boot::actuator::health            # custom HealthIndicator, health groups, show-details, status order and HTTP mapping, liveness / readiness probes
topic::spring::boot::testing                     # @SpringBootTest, webEnvironment modes, TestRestTemplate (deprecated in Boot 4.2) and its successor RestTestClient
topic::spring::boot::testing::slices             # @WebMvcTest, @DataJpaTest, @JsonTest — what each loads and excludes
topic::spring::boot::devtools                    # LiveReload, restart, remote debugging
topic::spring::boot::packaging                   # executable JAR, layered JARs, GraalVM native image
topic::spring::boot::war-deployment              # WAR for an external container: SpringBootServletInitializer, configure(), provided-scope Tomcat
topic::spring::boot::embedded-server             # embedded Tomcat by default, swapping in Jetty, server.port (0 = random), server.ssl.*, server.* tuning
topic::spring::boot::logging                     # logback-spring.xml, log groups, LOG_LEVEL_PATTERN, structured logging
```

---

## Spring MVC and REST

```
topic::spring::mvc::dispatcher-servlet  # DispatcherServlet, HandlerMapping, HandlerAdapter, ViewResolver chain
topic::spring::mvc::config              # WebMvcConfigurer, @EnableWebMvc switching off Boot's MVC auto-configuration, static resources, view controllers
topic::spring::mvc::controller          # @Controller, @RestController, @RequestMapping and composed variants
topic::spring::mvc::request-mapping     # @GetMapping, @PostMapping, path variables, request params, consumes/produces
topic::spring::mvc::handler-method      # method arguments: @PathVariable, @RequestParam, @RequestHeader, @RequestBody
topic::spring::mvc::response            # @ResponseBody, @ResponseStatus, ResponseEntity<T>, 201 Created with Location (ServletUriComponentsBuilder)
topic::spring::mvc::views               # returning a view name, Model / ModelAndView, redirect: and forward: prefixes, template engines (Thymeleaf, FreeMarker, Mustache, Groovy), templates folder
topic::spring::mvc::content-negotiation # Accept header, produces, HttpMessageConverter, Jackson integration
topic::spring::mvc::validation          # @Valid, @Validated, BindingResult, ConstraintViolation, @ExceptionHandler
topic::spring::mvc::exception-handling  # @ExceptionHandler, @ControllerAdvice, @RestControllerAdvice, ProblemDetail
topic::spring::mvc::filter              # OncePerRequestFilter, Filter vs HandlerInterceptor differences
topic::spring::mvc::interceptor         # HandlerInterceptor, preHandle / postHandle / afterCompletion
topic::spring::mvc::cors                # @CrossOrigin, global CORS config via CorsRegistry
topic::spring::mvc::async               # DeferredResult, Callable, ResponseBodyEmitter, SseEmitter
topic::spring::mvc::rest-template       # RestTemplate: getForObject(), getForEntity(), postForLocation(), exchange(), ResponseErrorHandler; deprecated in Framework 7.1
topic::spring::mvc::rest-client         # RestClient: retrieve(), exchange(), onStatus(); choosing between RestClient, WebClient, RestTemplate; @HttpExchange interfaces
topic::spring::mvc::testing             # MockMvc, @WebMvcTest, perform(), andExpect(), ResultMatchers
```

---

## Spring Security

Four-level depth justified by 10+ cards per subtree.

### Architecture

The mental model layer — understand this before memorizing any configuration.

```
topic::spring::security::architecture::filter-chain       # SecurityFilterChain, DelegatingFilterProxy, filter ordering
topic::spring::security::architecture::concepts           # authentication vs authorization, principal, credentials, GrantedAuthority
topic::spring::security::architecture::exception-handling # ExceptionTranslationFilter, AuthenticationEntryPoint (401 or login redirect), AccessDeniedHandler (403)
topic::spring::security::architecture::security-context   # SecurityContextHolder, ThreadLocal strategy, async propagation
topic::spring::security::architecture::authentication     # Authentication object: getPrincipal(), getCredentials(), getAuthorities(), getDetails(), isAuthenticated(); token classes such as UsernamePasswordAuthenticationToken
topic::spring::security::architecture::authn-manager      # AuthenticationManager, ProviderManager, provider chain
topic::spring::security::architecture::authn-provider     # AuthenticationProvider, supports(), authenticate() contract
topic::spring::security::architecture::authz-manager      # AuthorizationManager (modern) vs AccessDecisionManager (legacy)
topic::spring::security::architecture::event-model        # AbstractAuthenticationEvent, security event publishing/listening
```

### Configuration

```
topic::spring::security::config::filter-chain         # @Bean SecurityFilterChain, http.authorizeHttpRequests()
topic::spring::security::config::http                 # csrf(), cors(), sessionManagement(), headers(), frameOptions()
topic::spring::security::config::password-encoder     # BCryptPasswordEncoder, PasswordEncoder contract, encoding vs hashing
topic::spring::security::config::crypto               # spring-security-crypto module: BytesEncryptor and TextEncryptor, AesGcmBytesEncryptor / AesCbcBytesEncryptor, the Encryptors and KeyGenerators factories, BytesKeyGenerator, StringKeyGenerator
topic::spring::security::config::user-details-service # UserDetailsService, UserDetails, InMemoryUserDetailsManager
topic::spring::security::config::method-security      # @EnableMethodSecurity (formerly @EnableGlobalMethodSecurity), @PreAuthorize, @PostAuthorize, @Secured, @RolesAllowed (jsr250Enabled)
topic::spring::security::config::multiple-chains      # multiple SecurityFilterChain beans, @Order, request matching
topic::spring::security::config::legacy-dsl           # Security 5 style: WebSecurityConfigurerAdapter, authorizeRequests(), antMatchers() / mvcMatchers(), and their replacements
```

### Authentication

```
topic::spring::security::authn::form-login             # formLogin(), loginPage(), defaultSuccessUrl(), failureUrl()
topic::spring::security::authn::http-basic             # httpBasic(), use with stateless APIs
topic::spring::security::authn::jwt                    # JWT filter, OncePerRequestFilter, token validation, claims extraction
topic::spring::security::authn::oauth2-client          # OAuth2 login, authorization code flow, ClientRegistration
topic::spring::security::authn::oauth2-resource-server # resource server config, JWT decoder, opaque token introspection
topic::spring::security::authn::remember-me            # rememberMe(), token-based vs persistent token strategy
topic::spring::security::authn::logout                 # logout(), LogoutHandler, LogoutSuccessHandler, invalidate session
topic::spring::security::authn::anonymous              # AnonymousAuthenticationFilter, anonymous principal, KEY
topic::spring::security::authn::custom                 # custom AuthenticationProvider, custom token types
```

### Authorization

```
topic::spring::security::authz::request-matching       # requestMatchers(), path patterns, HTTP method matching
topic::spring::security::authz::roles-authorities      # hasRole() vs hasAuthority(), ROLE_ prefix convention
topic::spring::security::authz::expressions            # SpEL in @PreAuthorize, #argument binding, @P, bean references
topic::spring::security::authz::method-level           # @PreAuthorize, @PostAuthorize, @PreFilter, @PostFilter
topic::spring::security::authz::domain-objects         # ACL module, ObjectIdentity, Acl, Permission masks
topic::spring::security::authz::hierarchical-roles     # RoleHierarchy, ROLE_ADMIN > ROLE_USER implication
```

### CSRF and CORS

```
topic::spring::security::csrf                          # CSRF token repository, SameSite cookies, when to disable
topic::spring::security::cors                          # CorsConfigurationSource, @CrossOrigin, preflight handling
```

### Session Management

```
topic::spring::security::session                       # SessionManagementFilter, session fixation protection
topic::spring::security::session::concurrency          # ConcurrentSessionControlAuthenticationStrategy, max sessions
topic::spring::security::session::stateless            # SessionCreationPolicy.STATELESS, JWT implications
```

### Testing

```
topic::spring::security::testing::annotations         # @WithMockUser, @WithAnonymousUser, @WithUserDetails
topic::spring::security::testing::custom-user         # @WithSecurityContext, SecurityContextFactory
topic::spring::security::testing::mock-mvc            # SecurityMockMvcRequestPostProcessors: user(), jwt(), csrf()
topic::spring::security::testing::webtest-client      # WebTestClient: mockUser(), jwt(), mutateWith()
topic::spring::security::testing::slice               # @WebMvcTest + security config, SecurityAutoConfiguration import
```

---

## Spring Data

```
topic::spring::data::repositories    # CrudRepository, JpaRepository, custom methods, @Query
topic::spring::data::derived-queries # query methods derived from names: findBy / existsBy / countBy / deleteBy, And / Or, Between, OrderBy, Top / First
topic::spring::data::jpa             # entity mapping, @Entity, @Id, @GeneratedValue, relationships
topic::spring::data::jpa::config     # spring-boot-starter-data-jpa, @EntityScan, @EnableJpaRepositories, spring.jpa.hibernate.ddl-auto, spring.jpa.open-in-view
topic::spring::data::jpa::queries    # JPQL, @Query, named queries, native queries, projections
topic::spring::data::jpa::relations  # @OneToMany, @ManyToMany, fetch types, orphanRemoval
topic::spring::data::jpa::auditing   # @CreatedDate, @LastModifiedBy, AuditorAware
topic::spring::data::transactions    # @Transactional, propagation, isolation, read-only
topic::spring::data::mongodb         # MongoRepository, @Document, @Field, aggregation pipeline
topic::spring::data::redis           # RedisRepository, @RedisHash, RedisTemplate, TTL
topic::spring::data::pagination      # Pageable, Page<T>, Slice<T>, sort expressions
topic::spring::data::specifications  # JPA Specification, Criteria API wrapper, dynamic queries
topic::spring::data::testing         # @DataJpaTest, @DataMongoTest, TestEntityManager, embedded DB, @AutoConfigureTestDatabase, rollback
```

---

## Spring Data REST

```
topic::spring::data-rest::basics      # @RepositoryRestResource, HAL format, self links
topic::spring::data-rest::exposure    # exported vs hidden repositories, path/collectionResourceRel
topic::spring::data-rest::projections # @Projection, @RepositoryRestController excerpts
topic::spring::data-rest::events      # @HandleBeforeCreate, @HandleAfterSave, RepositoryEventHandler
topic::spring::data-rest::validation  # @ValidatingRepositoryEventListener, validator registration
topic::spring::data-rest::security    # securing repository endpoints with Spring Security
```

---

## Spring JDBC and Transactions

```
topic::spring::jdbc::template            # JdbcTemplate, query(), update(), batchUpdate() — exception translation
topic::spring::jdbc::named-params        # NamedParameterJdbcTemplate, SqlParameterSource, BeanPropertySqlParameterSource
topic::spring::jdbc::row-mapper          # RowMapper<T>, ResultSetExtractor<T>, RowCallbackHandler, ColumnMapRowMapper: which callback fits which result
topic::spring::jdbc::exception-hierarchy # DataAccessException hierarchy — vendor-neutral checked → unchecked translation
topic::spring::jdbc::datasource          # DataSource, spring.datasource.*, connection pooling with HikariCP, EmbeddedDatabaseBuilder
topic::spring::jdbc::init-scripts        # schema.sql, data.sql, spring.sql.init.mode, platform-specific scripts, defer-datasource-initialization
topic::spring::tx::abstraction           # PlatformTransactionManager, TransactionDefinition, TransactionStatus
topic::spring::tx::declarative           # @Transactional, @EnableTransactionManagement, proxy-based interception
topic::spring::tx::programmatic          # TransactionTemplate, execute(), setRollbackOnly(), when to prefer it over @Transactional
topic::spring::tx::propagation           # REQUIRED, REQUIRES_NEW, SUPPORTS, NOT_SUPPORTED, MANDATORY, NEVER, NESTED
topic::spring::tx::isolation             # READ_UNCOMMITTED, READ_COMMITTED, REPEATABLE_READ, SERIALIZABLE
topic::spring::tx::rollback              # rollback rules: unchecked by default, rollbackFor / noRollbackFor
topic::spring::tx::readOnly              # readOnly=true: hint for optimization, flushing behavior in JPA
topic::spring::tx::event-listener        # @TransactionalEventListener, phases (AFTER_COMMIT default), fallbackExecution, writing to the DB after commit
topic::spring::tx::testing               # @Transactional on test: automatic rollback, @Commit to override
```

---

## Spring Batch

```
topic::spring::batch::core            # Job, Step, JobLauncher, JobRepository, JobExecution
topic::spring::batch::step-types      # Tasklet vs chunk-oriented processing
topic::spring::batch::chunk           # ItemReader, ItemProcessor, ItemWriter, chunk size, commit interval
topic::spring::batch::readers         # FlatFileItemReader, JpaPagingItemReader, JdbcCursorItemReader
topic::spring::batch::writers         # FlatFileItemWriter, JpaItemWriter, CompositeItemWriter
topic::spring::batch::flow            # Flow, Split, Decision, @JobScope, @StepScope
topic::spring::batch::retry-skip      # retry policy, skip policy, FaultTolerant step config; Spring Retry's RetryTemplate drives chunk retry
topic::spring::batch::partitioning    # Partitioner, PartitionHandler, remote partitioning
topic::spring::batch::testing         # @SpringBatchTest, JobLauncherTestUtils, JobRepositoryTestUtils
```

---

## Spring Integration

```
topic::spring::integration::core      # MessageChannel, Message<T>, MessageHandler, endpoint types
topic::spring::integration::channels  # DirectChannel, QueueChannel, PublishSubscribeChannel, interceptors
topic::spring::integration::endpoints # ServiceActivator, Transformer, Filter, Router, Splitter, Aggregator
topic::spring::integration::adapters  # inbound/outbound channel adapters, messaging gateways
topic::spring::integration::dsl       # IntegrationFlow DSL, .handle(), .transform(), .route()
topic::spring::integration::eip       # EIP patterns: pipes-and-filters, content-based router, scatter-gather
topic::spring::integration::error     # ErrorChannel, ExceptionTypeRouter, retry/recovery
topic::spring::integration::testing   # MockIntegrationContext, @SpringIntegrationTest
```

---

## Spring AI

```
topic::spring::ai::clients            # ChatClient, ChatModel, StreamingChatModel, model abstraction
topic::spring::ai::prompts            # PromptTemplate, SystemMessage, UserMessage, FunctionCallback
topic::spring::ai::embeddings         # EmbeddingModel, EmbeddingRequest, vector representation
topic::spring::ai::vector-store       # VectorStore, similarity search, metadata filtering
topic::spring::ai::rag                # ETL pipeline, DocumentReader, DocumentTransformer, QuestionAnswerAdvisor
topic::spring::ai::advisors           # Advisor SPI, MessageChatMemoryAdvisor, RetrievalAugmentationAdvisor
topic::spring::ai::function-calling   # @Description, FunctionCallback, tool execution flow
topic::spring::ai::multimodal         # image/audio input, Media class
topic::spring::ai::testing            # MockChatModel, observability, tracing AI calls
```

---

## Spring Cloud

Spring Cloud provides tools for distributed systems patterns: configuration management,
service discovery, circuit breakers, gateways, distributed tracing, etc.

```
topic::spring::cloud::config          # Spring Cloud Config: server/client, Git/Vault/JDBC backends, refresh scope
topic::spring::cloud::discovery       # service discovery: Eureka, Consul, Zookeeper, Kubernetes
topic::spring::cloud::gateway         # Spring Cloud Gateway: routes, predicates, filters, rate limiting
topic::spring::cloud::circuit-breaker # Spring Cloud Circuit Breaker: Resilience4j abstraction, fallback
topic::spring::cloud::loadbalancer    # Spring Cloud LoadBalancer: client-side load balancing, ServiceInstanceListSupplier
topic::spring::cloud::openfeign                    # Spring Cloud OpenFeign: declarative REST clients
topic::spring::cloud::openfeign::client            # @FeignClient: name, url, configuration class, contextId, qualifiers, primary
topic::spring::cloud::openfeign::auto-config       # @EnableFeignClients, FeignClientFactoryBean, FeignAutoConfiguration
topic::spring::cloud::openfeign::contract          # SpringMvcContract default; switch via configuration class to Default/JAX-RS
topic::spring::cloud::openfeign::config-properties # spring.cloud.openfeign.client.config.{name|default}.* — per-client tuning
topic::spring::cloud::openfeign::loadbalancer      # Spring Cloud LoadBalancer integration via service ID; replaced Ribbon
topic::spring::cloud::openfeign::circuit-breaker   # spring.cloud.openfeign.circuitbreaker.enabled + Resilience4j; fallback class
topic::spring::cloud::openfeign::http-client       # underlying client selection: feign.okhttp.enabled, feign.httpclient.hc5.enabled, java11
topic::spring::cloud::openfeign::interceptors      # RequestInterceptor beans auto-applied to all clients; ordering via @Order
topic::spring::cloud::openfeign::error-decoder     # ErrorDecoder bean per-client via Configuration class on @FeignClient
topic::spring::cloud::openfeign::oauth2            # OAuth2FeignRequestInterceptor for token propagation across services
topic::spring::cloud::openfeign::compression       # spring.cloud.openfeign.compression.* — request/response gzip
topic::spring::cloud::openfeign::testing           # @SpringBootTest with WireMock or @MockBean on the Feign client interface
topic::spring::cloud::openfeign::observability     # Micrometer Tracing propagation; feign-micrometer auto-wired in Boot 3
topic::spring::cloud::stream          # Spring Cloud Stream: binder abstraction, functional bindings, Kafka/Rabbit
topic::spring::cloud::function        # Spring Cloud Function: functional interfaces as beans, serverless deployment
topic::spring::cloud::task            # Spring Cloud Task: short-lived microservices, task execution
topic::spring::cloud::bus             # Spring Cloud Bus: broadcast config changes via messaging
topic::spring::cloud::kubernetes      # Spring Cloud Kubernetes: ConfigMap/Secret integration, discovery
topic::spring::cloud::vault           # Spring Cloud Vault: Vault config integration, credential generation
topic::spring::cloud::contract        # Spring Cloud Contract: consumer-driven contract testing, stubs
topic::spring::cloud::sleuth-micrometer # distributed tracing: Micrometer Tracing (successor to Sleuth), Brave/OTEL
```

---

## Spring for Apache Kafka

```
topic::spring::kafka::template        # KafkaTemplate, send(), ProducerRecord, ListenableFuture
topic::spring::kafka::listener        # @KafkaListener, MessageListenerContainer, concurrency
topic::spring::kafka::consumer-config # ConsumerFactory, consumer properties, deserialization
topic::spring::kafka::producer-config # ProducerFactory, producer properties, serialization
topic::spring::kafka::error-handling  # ErrorHandler, DeadLetterPublishingRecoverer, in-listener RetryTemplate retry, @RetryableTopic non-blocking retry topics (not Spring Retry)
topic::spring::kafka::transactions    # KafkaTransactionManager, exactly-once semantics, transactional producer
topic::spring::kafka::testing         # @EmbeddedKafka, EmbeddedKafkaBroker, ConsumerRecord assertions
```

---

## Spring AMQP

```
topic::spring::amqp::template         # RabbitTemplate, send(), convertAndSend(), message conversion
topic::spring::amqp::listener          # @RabbitListener, SimpleMessageListenerContainer, concurrency
topic::spring::amqp::exchanges        # DirectExchange, TopicExchange, FanoutExchange, HeadersExchange, binding
topic::spring::amqp::queues           # Queue, durable/exclusive/auto-delete, arguments, dead-letter config
topic::spring::amqp::error-handling   # ErrorHandler, RetryTemplate / StatefulRetryOperationsInterceptor per-message retry, RepublishMessageRecoverer to DLX
topic::spring::amqp::transactions     # RabbitTransactionManager, channel-transacted, publisher confirms
topic::spring::amqp::testing          # @RabbitListenerTest, RabbitListenerTestHarness
```

---

## Spring Retry

The standalone Spring Retry library (`org.springframework.retry:spring-retry`): programmatic `RetryTemplate`,
declarative `@Retryable` / `@Recover`, the policy SPIs, and how it compares with other retry layers. Four- and
five-level depth justified by the library's size. How Batch, AMQP, and Kafka use it lives in those projects'
`retry-skip` and `error-handling` leaves; the self-invocation bypass lives in `aop::proxy-limitation`.

### Core Concepts

```
topic::spring::retry::concepts::overview                     # Spring Retry: standalone retry library; programmatic + declarative APIs
topic::spring::retry::concepts::lineage                      # spring-projects/spring-retry; standalone JAR independent of Spring Framework / Boot version
topic::spring::retry::concepts::artefacts                    # org.springframework.retry:spring-retry — single JAR; spring-aspects required for annotations
topic::spring::retry::concepts::declarative-vs-programmatic  # @Retryable + AOP for transparent retry vs RetryTemplate.execute() for explicit retry
topic::spring::retry::concepts::standalone-usable            # RetryTemplate works without Spring DI; suitable for plain libraries
topic::spring::retry::concepts::stateless-default            # default model: each call is a fresh retry session — state held in memory across attempts only
topic::spring::retry::concepts::stateful-mode                # stateful: state held across separate calls keyed by id — required when each attempt is a new tx
topic::spring::retry::concepts::not-reactive                 # Spring Retry blocks the calling thread; for reactive code use Reactor retry / Resilience4j-Reactor
topic::spring::retry::concepts::vs-resilience4j              # vs Resilience4j Retry: simpler surface, stateful retry mode, no separate CircuitBreaker module
topic::spring::retry::concepts::vs-reactor-retry             # vs Reactor Mono.retry / .retryWhen: same intent for reactive flows; do not combine on one chain
topic::spring::retry::concepts::idempotency                  # only retry idempotent operations; non-idempotent retries cause duplicate writes / payments
topic::spring::retry::concepts::jakarta-migration            # 2.x uses jakarta.* (Boot 3); 1.x uses javax.* (Boot 2 line)
```

### Programmatic API — RetryTemplate

```
topic::spring::retry::prog::retry-template         # RetryTemplate: programmatic entry; configurable RetryPolicy + BackOffPolicy + listeners
topic::spring::retry::prog::execute                # RetryTemplate.execute(RetryCallback): retry the callback per the configured policy
topic::spring::retry::prog::execute-with-recovery  # execute(RetryCallback, RecoveryCallback): RecoveryCallback runs when retries exhausted
topic::spring::retry::prog::retry-callback         # RetryCallback<T,E>: lambda-friendly; throws E (checked); receives RetryContext
topic::spring::retry::prog::recovery-callback      # RecoveryCallback<T>: invoked once retries are exhausted; final fallback before throwing
topic::spring::retry::prog::builder                # RetryTemplate.builder(): fluent construction; returns a configured RetryTemplate
topic::spring::retry::prog::builder-fluent         # builder.maxAttempts(N).fixedBackoff(Duration).retryOn(Exception.class).build()
topic::spring::retry::prog::builder-defaults       # default builder: 3 attempts, no backoff, retry on all exceptions
topic::spring::retry::prog::throwability           # last exception is rethrown when retries exhausted (and no RecoveryCallback supplied)
topic::spring::retry::prog::usage-pattern          # typical pattern: build template once (singleton), reuse across many call sites
```

### Declarative API — Annotations

```
topic::spring::retry::decl::enable-retry                # @EnableRetry on a @Configuration class — turns on AOP processing for @Retryable / @Recover
topic::spring::retry::decl::aspectj-dep                 # requires spring-aspects on the classpath; AspectJ AOP under the hood
topic::spring::retry::decl::aop-proxy                   # uses Spring AOP proxies — same machinery as @Transactional / @Async
topic::spring::retry::decl::retryable                   # @Retryable: applied to a method or class; intercepts invocations
topic::spring::retry::decl::retryable::value            # retryFor (alias value): exception types that trigger retry
topic::spring::retry::decl::retryable::no-retry-for     # noRetryFor: exception types that should never retry — fail fast
topic::spring::retry::decl::retryable::not-recoverable  # notRecoverable: exceptions for which @Recover is not invoked even after exhaustion
topic::spring::retry::decl::retryable::max-attempts     # maxAttempts: total attempts including first call; default 3
topic::spring::retry::decl::retryable::backoff          # @Backoff: nested annotation defining backoff schedule
topic::spring::retry::decl::retryable::recover          # recover: explicit @Recover method name; otherwise resolved by exception-type matching
topic::spring::retry::decl::retryable::label            # label: identifier for stats / diagnostics, surfaces in listeners
topic::spring::retry::decl::retryable::stateful         # stateful: enable stateful retry; pairs with a key-generator pattern
topic::spring::retry::decl::retryable::interceptor      # interceptor: custom RetryOperationsInterceptor bean name override
topic::spring::retry::decl::backoff::delay              # @Backoff(delay=ms): fixed delay between attempts
topic::spring::retry::decl::backoff::max-delay          # maxDelay: cap on per-attempt delay (used with multiplier)
topic::spring::retry::decl::backoff::multiplier         # multiplier: exponential growth factor between attempts
topic::spring::retry::decl::backoff::random             # random=true: add jitter; combine with multiplier for exponential-with-jitter
topic::spring::retry::decl::backoff::expression         # delayExpression / maxDelayExpression / multiplierExpression: SpEL for dynamic config
topic::spring::retry::decl::placeholder-resolution      # delay supports `${property}` placeholder resolution against Environment
topic::spring::retry::decl::on-class                    # @Retryable on the class: applied to all public methods
topic::spring::retry::decl::on-meta-annotation          # @Retryable can compose into custom meta-annotations for shared retry profiles
```

### @Recover and Recovery

```
topic::spring::retry::recover::overview              # @Recover: invoked when retries exhausted; same return type as the @Retryable method
topic::spring::retry::recover::throwable-first       # first parameter is the failing Throwable; subsequent parameters mirror the @Retryable signature
topic::spring::retry::recover::method-resolution     # resolved by most-specific exception type matching the actual cause
topic::spring::retry::recover::overloaded            # multiple @Recover overloads: pick by exception specificity (subclass beats superclass)
topic::spring::retry::recover::context-param         # optional RetryContext parameter for last-attempt diagnostics
topic::spring::retry::recover::null-return           # null return is permitted; treated as the recovered value
topic::spring::retry::recover::checked-exception     # @Recover may rethrow checked exceptions if @Retryable declares them
topic::spring::retry::recover::vs-recovery-callback  # @Recover is for declarative API; RecoveryCallback for programmatic API — same intent
topic::spring::retry::recover::not-invoked           # not invoked when retries succeed, when notRecoverable types are thrown, or when no matching method exists
```

### RetryPolicy

```
topic::spring::retry::policy::overview                 # RetryPolicy SPI: decide whether to permit another attempt given a RetryContext
topic::spring::retry::policy::simple                   # SimpleRetryPolicy: maxAttempts + map of retryable exceptions → boolean
topic::spring::retry::policy::never                    # NeverRetryPolicy: never retry — useful for testing or wiring "off"
topic::spring::retry::policy::always                   # AlwaysRetryPolicy: retry forever — combine with TimeoutRetryPolicy via composite
topic::spring::retry::policy::timeout                  # TimeoutRetryPolicy: stop retrying once total elapsed exceeds timeout
topic::spring::retry::policy::max-attempts             # MaxAttemptsRetryPolicy: only attempt count limit
topic::spring::retry::policy::circuit-breaker          # CircuitBreakerRetryPolicy: opens after N failures within timeout; resets after reset-timeout
topic::spring::retry::policy::circuit-breaker::config  # openTimeout / resetTimeout / delegate policy configuration
topic::spring::retry::policy::composite                # CompositeRetryPolicy: combine multiple policies with optimistic OR pessimistic semantics
topic::spring::retry::policy::composite::optimistic    # optimistic=true: any policy permits → retry; pessimistic (default): all must permit
topic::spring::retry::policy::exception-classifier     # ExceptionClassifierRetryPolicy: per-exception-type policy via Classifier<Throwable, RetryPolicy>
topic::spring::retry::policy::custom                   # custom RetryPolicy: implement canRetry / open / close / registerThrowable
```

### BackOffPolicy

```
topic::spring::retry::backoff::overview               # BackOffPolicy SPI: how long to wait between attempts
topic::spring::retry::backoff::no-backoff             # NoBackOffPolicy: retry immediately — appropriate for tests; rarely correct in production
topic::spring::retry::backoff::fixed                  # FixedBackOffPolicy: identical wait every time
topic::spring::retry::backoff::exponential            # ExponentialBackOffPolicy: initialInterval * multiplier^attempt, capped at maxInterval
topic::spring::retry::backoff::exponential-random     # ExponentialRandomBackOffPolicy: exponential + jitter — anti-thundering-herd
topic::spring::retry::backoff::uniform-random         # UniformRandomBackOffPolicy: random delay in [minBackOff, maxBackOff]
topic::spring::retry::backoff::stateful-vs-stateless  # backoff state per attempt is held in BackOffContext; new context per RetryContext
topic::spring::retry::backoff::sleeper                # Sleeper SPI: pluggable sleep implementation; ThreadWaitSleeper default
topic::spring::retry::backoff::sleeper-test           # override Sleeper with a no-op or virtual-clock implementation in tests
topic::spring::retry::backoff::recommendation         # recommendation: ExponentialRandomBackOffPolicy at scale; FixedBackOffPolicy only at low concurrency
```

### RetryContext

```
topic::spring::retry::context::overview        # RetryContext: per-call state carried across attempts; passed to callbacks and listeners
topic::spring::retry::context::retry-count     # getRetryCount(): zero on first attempt; increments before each retry
topic::spring::retry::context::last-throwable  # getLastThrowable(): exception from the most recent attempt (null on first call)
topic::spring::retry::context::attributes      # setAttribute / getAttribute: arbitrary state shared across attempts and listeners
topic::spring::retry::context::set-exhausted   # setExhaustedOnly(): force the policy to stop retrying — useful in callbacks for permanent errors
topic::spring::retry::context::parent          # getParent(): nested retry contexts surface a parent chain
topic::spring::retry::context::usage-callback  # callbacks receive the context; use it for logging, custom abort logic, attribute passing
```

### RetryListener

```
topic::spring::retry::listener::overview       # RetryListener: open / close / onError hooks; cross-cutting observability or veto
topic::spring::retry::listener::open           # open(context, callback): before first attempt; return false to veto retry entirely
topic::spring::retry::listener::close          # close(context, callback, throwable): after last attempt — success or exhausted
topic::spring::retry::listener::on-error       # onError(context, callback, throwable): called once per failed attempt
topic::spring::retry::listener::on-success     # onSuccess: called on each successful attempt (added in 2.x)
topic::spring::retry::listener::ordering       # multiple listeners run in registration order; document inter-listener dependencies
topic::spring::retry::listener::observability  # use to publish metrics / logs / spans on retry events; integrate with Micrometer
topic::spring::retry::listener::registration   # programmatic via RetryTemplate.registerListener; declarative via custom RetryListener bean (and listeners config)
```

### Stateful Retry

```
topic::spring::retry::stateful::overview        # stateful retry: each "attempt" is a separate call; state held across calls keyed by an id
topic::spring::retry::stateful::vs-stateless    # stateless: all retries within one method call; stateful: re-enter from outside between attempts
topic::spring::retry::stateful::tx-rollback     # stateful is required when each attempt is wrapped in its own transaction (rollback then retry)
topic::spring::retry::stateful::retry-state     # RetryState: opaque key + isRollback / forceRefresh flags
topic::spring::retry::stateful::context-cache   # RetryContextCache: in-memory by default; pluggable for distributed coordination
topic::spring::retry::stateful::ttl             # bounded cache: state evicted after capacity / TTL — beware silent reset
topic::spring::retry::stateful::use-cases       # message listener retry across redelivery, JDBC tx retry on optimistic-lock conflict
topic::spring::retry::stateful::amqp-kafka-fit  # natural fit for Spring AMQP / Spring Kafka per-message retry where each redelivery is a new tx
topic::spring::retry::stateful::pitfalls        # in-memory cache + clustered consumer = retries reset on instance change; consider DLT pattern instead
```

### Classifier

```
topic::spring::retry::classifier::overview          # Classifier<C, T>: map a classifiable input to an outcome; SPI used in policies and recovery
topic::spring::retry::classifier::binary            # BinaryExceptionClassifier: classify exceptions as retryable / not-retryable
topic::spring::retry::classifier::subclass          # SubclassClassifier: walks the exception hierarchy to find the closest registered match
topic::spring::retry::classifier::exception-policy  # ExceptionClassifier in ExceptionClassifierRetryPolicy: per-type policy selection
topic::spring::retry::classifier::custom            # custom Classifier as a bean for fine-grained, dynamic rules (e.g. status-code-based)
```

### Spring Boot Integration

```
topic::spring::retry::boot::no-starter           # no dedicated starter; add spring-retry + spring-aspects manually
topic::spring::retry::boot::dependencies         # required: org.springframework.retry:spring-retry, org.springframework:spring-aspects
topic::spring::retry::boot::no-auto-config       # no auto-configuration; @EnableRetry must be present on a configuration class
topic::spring::retry::boot::placeholder-binding  # @Backoff delay supports ${property} placeholders against Environment for env-based tuning
topic::spring::retry::boot::no-actuator          # no Actuator endpoints; metrics via RetryListener + Micrometer
topic::spring::retry::boot::observability        # standard pattern: bind a RetryListener to MeterRegistry; tags by label / method / outcome
```

### Project Integrations

```
topic::spring::retry::integ::ws                          # Spring Web Services: WebServiceTemplate retry via RetryOperationsInterceptor
topic::spring::retry::integ::feign-stack-warning         # do NOT stack Spring Retry around an OpenFeign call that already has Feign Retryer enabled
topic::spring::retry::integ::resilience4j-stack-warning  # similarly: do NOT wrap a @Retry-annotated Resilience4j method with @Retryable — pick one
```

### Reactive Story

```
topic::spring::retry::reactive::not-reactive          # Spring Retry blocks; not for Mono / Flux pipelines
topic::spring::retry::reactive::reactor-retry         # Reactor Mono.retry(N) / .retryWhen(Retry.spec) for reactive retries
topic::spring::retry::reactive::reactor-spec          # Retry.backoff(maxAttempts, minBackoff).maxBackoff(...).jitter(...) — fluent reactor spec
topic::spring::retry::reactive::resilience4j-reactor  # use resilience4j-reactor for reactive retry with composable policies
topic::spring::retry::reactive::positioning           # Spring Retry remains the choice for blocking imperative code; reactive code uses other tools
```

### Testing

```
topic::spring::retry::test::unit                 # unit-test by feeding a controlled-failure RetryCallback; assert RetryContext after execute
topic::spring::retry::test::sleeper-override     # inject a no-op Sleeper in tests so backoff does not slow them down
topic::spring::retry::test::no-backoff-policy    # configure NoBackOffPolicy in tests to keep them deterministic and fast
topic::spring::retry::test::listener-spy         # attach a recording RetryListener to assert exact open/close/onError sequences
topic::spring::retry::test::recover-routing      # assert @Recover is selected for the right exception type by overload-resolution rules
topic::spring::retry::test::aop-self-invocation  # write at least one test that calls the method through the bean (not this) to verify advice fires
topic::spring::retry::test::wiremock             # for HTTP retries: WireMock + controlled-failure scenarios drive policy behavior end-to-end
topic::spring::retry::test::time-control         # for TimeoutRetryPolicy / CircuitBreakerRetryPolicy: virtual clock or fixed-clock injection
```

### Comparison with Alternatives

```
topic::spring::retry::vs::resilience4j-retry  # Resilience4j Retry: unified module set; Spring Retry: stateful retry + composite policies
topic::spring::retry::vs::reactor-retry       # Reactor retry: reactive only; Spring Retry: blocking only — choose by execution model
topic::spring::retry::vs::raw-try-catch       # raw try/catch lacks backoff, classifiers, listeners — non-trivial to roll yourself
topic::spring::retry::vs::feign-retryer       # Feign Retryer: at the HTTP-client layer; do not stack with Spring Retry
topic::spring::retry::vs::broker-redelivery   # broker redelivery (Kafka, AMQP, SQS): at the messaging layer; can replace in-process retry entirely
topic::spring::retry::vs::aws-sdk-retries     # AWS SDK has built-in retries; do not double-wrap with Spring Retry by default
topic::spring::retry::vs::circuit-breaker     # CircuitBreakerRetryPolicy is *not* a real circuit breaker — use Resilience4j CircuitBreaker for that
```

---

## Spring for GraphQL

```
topic::spring::graphql::schema         # schema-first development, .graphqls files, type system
topic::spring::graphql::controller     # @Controller with @QueryMapping, @MutationMapping, @SubscriptionMapping
topic::spring::graphql::data-fetching  # @SchemaMapping, @BatchMapping, DataLoader pattern
topic::spring::graphql::security       # @PreAuthorize on GraphQL methods, authentication context
topic::spring::graphql::error-handling # DataFetcherExceptionResolver, GraphQL error types
topic::spring::graphql::testing        # GraphQlTester, HttpGraphQlTester, @GraphQlTest slice
```

---

## Spring Session

```
topic::spring::session::basics         # HttpSession replacement, SessionRepository, @EnableRedisHttpSession
topic::spring::session::redis          # RedisSessionRepository, RedisIndexedSessionRepository, session events
topic::spring::session::jdbc           # JdbcIndexedSessionRepository, schema initialization
topic::spring::session::config         # session timeout, cookie config, header-based session resolution
topic::spring::session::security       # integration with Spring Security, FindByIndexNameSessionRepository
```

---

## Spring HATEOAS

```
topic::spring::hateoas::model          # RepresentationModel, EntityModel, CollectionModel, PagedModel
topic::spring::hateoas::links          # Link, WebMvcLinkBuilder, linkTo(), methodOn()
topic::spring::hateoas::affordances    # Affordance, input/output types, HAL-FORMS
topic::spring::hateoas::media-types    # HAL, HAL-FORMS, Collection+JSON, UBER
topic::spring::hateoas::assembler      # RepresentationModelAssembler, toModel(), toCollectionModel()
```

---

## Spring Modulith

```
topic::spring::modulith::modules       # @ApplicationModule, package-level modules, named interfaces
topic::spring::modulith::verification  # ApplicationModules.verify(), dependency rules, allowed dependencies
topic::spring::modulith::events        # ApplicationModuleListener, EventPublication, event externalization
topic::spring::modulith::documentation # Documenter, module canvas, PlantUML diagrams
topic::spring::modulith::testing       # @ApplicationModuleTest, bootstrap modes, module integration tests
topic::spring::modulith::observability # module-level observability, Micrometer integration
```

---

## Spring Shell

```
topic::spring::shell::basics           # @ShellComponent, @ShellMethod, command registration
topic::spring::shell::parameters       # @ShellOption, parameter types, default values, arity
topic::spring::shell::availability     # Availability, @ShellMethodAvailability, dynamic command enabling
topic::spring::shell::customization    # PromptProvider, custom banner, result handlers
topic::spring::shell::interactive      # interactive mode, non-interactive mode, script execution
```

---

## Spring Statemachine

```
topic::spring::statemachine::config    # StateMachineConfigurer, states, transitions, initial/end states
topic::spring::statemachine::actions   # Action, entry/exit/transition actions, error handling
topic::spring::statemachine::guards    # Guard interface, conditional transitions
topic::spring::statemachine::events    # events and triggers, event-driven transitions, deferred events
topic::spring::statemachine::persist   # StateMachinePersister, runtime persistence, recipe patterns
topic::spring::statemachine::regions   # orthogonal regions, sub-states, hierarchical state machines
```

---

## Spring Vault

```
topic::spring::vault::template         # VaultTemplate, read(), write(), delete(), list()
topic::spring::vault::authentication   # TokenAuthentication, AppRoleAuthentication, AWS-EC2, Kubernetes auth
topic::spring::vault::secrets          # KV secrets engine (v1/v2), dynamic secrets, credential rotation
topic::spring::vault::config           # @VaultPropertySource, PropertySource integration, secret backends
topic::spring::vault::pki              # PKI secrets engine, certificate issuance, ManagedCertificate
topic::spring::vault::repositories     # VaultRepository, @Secret annotation, CRUD on secrets
```

---

## Spring Web Flow

```
topic::spring::webflow::basics         # flow definition, flow-registry, flow-executor
topic::spring::webflow::states         # view-state, action-state, decision-state, end-state, subflow-state
topic::spring::webflow::scopes         # flow scope, view scope, request scope, conversation scope, flash scope
topic::spring::webflow::transitions    # transition, on, to, evaluate expressions
topic::spring::webflow::actions        # Action, evaluate, set, render actions, model binding
```

---

## Spring Web Services

```
topic::spring::ws::basics              # contract-first SOAP, WSDL, MessageDispatcherServlet
topic::spring::ws::endpoint            # @Endpoint, @PayloadRoot, @RequestPayload, @ResponsePayload
topic::spring::ws::client              # WebServiceTemplate, marshalling, WebServiceGatewaySupport
topic::spring::ws::security            # WS-Security, Wss4jSecurityInterceptor, XwsSecurityInterceptor
topic::spring::ws::testing             # MockWebServiceServer, MockWebServiceClient
```

---

## Spring gRPC

```
topic::spring::grpc::server            # @GrpcService, BindableService, server configuration, interceptors
topic::spring::grpc::client            # @ImportGrpcClients, StubFactory, channel configuration
topic::spring::grpc::protobuf          # .proto files, protoc compilation, code generation plugins
topic::spring::grpc::security          # gRPC + Spring Security, TLS, authentication interceptors
topic::spring::grpc::testing           # in-process gRPC server, GrpcChannelBuilderCustomizer, test stubs
```

---

## Spring LDAP

```
topic::spring::ldap::template          # LdapTemplate, search(), lookup(), bind(), unbind()
topic::spring::ldap::odm               # Object-Directory Mapping: @Entry, @Attribute, @Id, @DnAttribute
topic::spring::ldap::repositories      # LdapRepository, query methods, filter expressions
topic::spring::ldap::authentication    # AuthenticationSource, ContextSource, pooling
topic::spring::ldap::testing           # embedded LDAP server, UnboundID, @DataLdapTest
```

---

## Spring for Apache Pulsar

```
topic::spring::pulsar::template        # PulsarTemplate, send(), newMessage(), schema support
topic::spring::pulsar::listener        # @PulsarListener, message acknowledgment, subscription types
topic::spring::pulsar::reactive        # ReactivePulsarTemplate, ReactivePulsarListener
topic::spring::pulsar::config          # PulsarClient auto-configuration, producer/consumer properties
topic::spring::pulsar::testing         # @PulsarListenerTest, PulsarTestContainerSupport
```

---

## Spring REST Docs

```
topic::spring::restdocs::basics        # MockMvc/WebTestClient integration, document(), snippet generation
topic::spring::restdocs::snippets      # request/response fields, path parameters, request parameters, headers
topic::spring::restdocs::asciidoctor   # Asciidoctor integration, operation blocks, includes, custom templates
topic::spring::restdocs::constraints   # ConstraintDescriptions, documenting validation constraints
topic::spring::restdocs::config        # RestDocumentationExtension, configuration, preprocessors
```

---

## Spring Authorization Server

```
topic::spring::authorization-server::basics    # OAuth2AuthorizationServerConfiguration, provider settings
topic::spring::authorization-server::clients   # RegisteredClient, client authentication methods, redirect URIs
topic::spring::authorization-server::grants    # authorization_code, client_credentials, refresh_token, device_code
topic::spring::authorization-server::tokens    # JWT customization, token format, OAuth2TokenCustomizer
topic::spring::authorization-server::oidc      # OpenID Connect 1.0, UserInfo endpoint, ID token claims
topic::spring::authorization-server::consent   # consent page, OAuth2AuthorizationConsentService
topic::spring::authorization-server::federation # federated identity, social login integration
```

---

## Spring Test Infrastructure

Cross-cutting test support used across all Spring projects. Cards here don't belong
to any single Spring module — they're about how the test framework itself works.

```
topic::spring::test::context             # @SpringBootTest, @ContextConfiguration, ApplicationContext caching and its key, @DirtiesContext
topic::spring::test::context::modes      # webEnvironment: MOCK, RANDOM_PORT, DEFINED_PORT, NONE
topic::spring::test::spring-extension    # SpringExtension with JUnit Jupiter, @SpringJUnitConfig, @SpringJUnitWebConfig, injection into test classes
topic::spring::test::slices              # @WebMvcTest, @DataJpaTest, @JsonTest, @RestClientTest — what each loads
topic::spring::test::slices::custom      # @AutoConfigureXxx, custom slice with @ImportAutoConfiguration
topic::spring::test::mock-mvc            # MockMvc, perform(), andExpect(), ResultMatchers, print()
topic::spring::test::mock-mvc::setup     # standaloneSetup vs webAppContextSetup, MockMvcBuilders
topic::spring::test::webtest-client      # WebTestClient, .get().uri().exchange().expectStatus()
topic::spring::test::mock-beans          # replacing context beans: @MockitoBean, @MockitoSpyBean (@MockBean, @SpyBean before Boot 4.0), reset behavior
topic::spring::test::testcontainers      # @Testcontainers, @Container, @ServiceConnection, reuse mode
topic::spring::test::transactions        # @Transactional on tests, rollback by default, @Commit
topic::spring::test::sql                 # @Sql, @SqlGroup, executionPhase, @SqlConfig, @SqlMergeMode: scripts run around a test
topic::spring::test::properties          # @TestPropertySource, @DynamicPropertySource, application-test.yml
topic::spring::test::active-profiles     # @ActiveProfiles, profile-specific beans and properties in tests, ActiveProfilesResolver
topic::spring::test::events              # ApplicationEvents, @RecordApplicationEvents
topic::spring::test::rest-client         # @RestClientTest, MockRestServiceServer, WireMock integration
topic::spring::testing::mock-bean        # @MockBean (Boot): replace a context bean with a Mockito mock; deprecated since Boot 3.4, removed in 4.0
topic::spring::testing::mockito-bean     # @MockitoBean (Framework 6.2+): successor to @MockBean, bean overriding in the TestContext
topic::spring::testing::spy-bean         # @SpyBean (Boot): wrap a context bean in a Mockito spy; deprecated since Boot 3.4, removed in 4.0
topic::spring::testing::mockito-spy-bean # @MockitoSpyBean (Framework 6.2+): successor to @SpyBean
```

---

## Spring Util

Standalone utility types that ship with Spring Framework and Spring Boot.
Not tied to any single Spring project; they appear across auto-configuration,
configuration properties, MVC, and tests.

```
topic::spring::util::data-size    # DataSize, DataUnit — type-safe byte counts; @ConfigurationProperties binding
topic::spring::util::mime-type    # MimeType, MediaType — parsing, comparison, specificity rules
topic::spring::util::reflect      # ReflectionUtils, AnnotationUtils, MethodIntrospector — annotation scanning helpers
topic::spring::util::string       # StringUtils, AntPathMatcher, PathMatcher — string and path utilities
topic::spring::util::collection   # CollectionUtils, MultiValueMap, LinkedMultiValueMap — collection helpers
topic::spring::util::assert       # Assert (org.springframework.util) — precondition checks in framework code
topic::spring::util::concurrent   # ConcurrentReferenceHashMap, SimpleAsyncTaskExecutor — Spring concurrency helpers
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Spring

Spring decks lean on `bloom::remember` (annotation names) while the real gaps sit at `bloom::understand` and
`bloom::analyze`: how proxies, auto-configuration conditions, and transaction propagation actually behave, and
predicting what the framework will do: which advice fires for a call, why a starter's auto-configuration is not
active, whether a nested `@Transactional` call rolls back, whether a request gets 401, 403, or a redirect, or how
many SQL queries a Spring Data call produces, why `@Recover` is not selected for the exception you expected, or how
many attempts happen when Feign `Retryer`, `@Retryable`, and broker redelivery stack. Add `bloom::apply` cards that
write a filter chain, a RAG pipeline, a `@Retryable` with backoff, or a listener with error handling from scratch, and
`bloom::evaluate` cards on choices such as Filter vs HandlerInterceptor, `requestMatchers()` vs `@PreAuthorize`,
Specification vs `@Query`, in-process retry vs broker redelivery, or Spring Retry vs Resilience4j.

| Level               | Example card type                                                                                                                                       |
|---------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which annotation must be present on a `@Configuration` class to enable `@Retryable` processing?                                                         |
| `bloom::understand` | Why does a singleton bean injecting a prototype bean not get a new prototype per call?                                                                  |
| `bloom::apply`      | Write a `SecurityFilterChain` that permits `/public/**`, requires JWT auth for `/api/**`, and returns 401 (not a redirect) for unauthenticated requests |
| `bloom::analyze`    | Given two @Bean methods returning the same type with no @Primary, predict what happens at startup and how to resolve it                                 |
| `bloom::evaluate`   | Compare constructor injection, setter injection, and field injection: under what conditions would you choose each, and why?                             |
