# Python Tag Taxonomy

Tag taxonomy for Python and its ecosystem, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::python` — all Python knowledge lives under this single root. Search with `tag:topic::python*` to find
every card in the ecosystem.

**Scope:** Python the language and its ecosystem: the core language, standard library, typing, conventions, testing
(pytest, unittest, mock, doctest), packaging, design patterns, concurrency and IPC, networking, databases, debugging
and profiling, and the applied areas built on Python: data analysis, machine learning and AI, security, automation,
and web development (Django, Flask, FastAPI). It is organized by topic area, not by exam. Libraries, tools, and theory
with their own files keep their depth there (see Related files); this file holds the Python-side view. Where two
leaves here overlap, the one whose comment reads `(see …)` gives way to the leaf it names.

**Version:** Python 3.15 (3.15.0 released 2026-10-09). Comments date features added since 3.11 by version and PEP, so a
card can say which interpreter it needs. Checked 2026-12-14 against the What's New pages for 3.11–3.15 on
`docs.python.org`.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
`django::orm::*`, `pandas::index::*`, `viz::matplotlib::*`, `viz::seaborn::*`, `data::cleaning::*`, the `ai::*`,
`sklearn::*`, `sec::*`, `web::*` subtrees, and `flask::ext::*` justify a third level; `sec::vuln::injection::*` and
`sec::crypto::*` a fourth. Most leaves stay at two levels (`functions::closures`, not `core::functions::closures`).

**Related files:**

- `asyncio.md` — `topic::asyncio::*` owns asyncio depth behind `stdlib::asyncio` and `concurrency::async`
- `uv.md` — `topic::uv::*` owns uv (projects, `uv.lock`, managed interpreters, `uvx`) behind `tooling::venv` and
  `tooling::lockfiles`; this file keeps pip, venv, Poetry, conda, and the packaging standards (`dist::*`)
- `tox.md` — `topic::tox::*` owns tox depth behind `testing::tox`
- `typer.md` — `topic::typer::*` owns Typer; this file keeps `cli::argparse` and the `click` summary leaf
- `fastapi.md`, `pydantic.md`, `sqlalchemy.md` — own those libraries (Alembic lives in `sqlalchemy.md`); `fastapi::*`,
  `pydantic`, `sqlalchemy::*` here are summary leaves
- `ai.md` — `topic::ai::*` owns framework-neutral AI theory behind `ai::*` and `nn::*`, and `topic::ai::pytorch::*` owns
  PyTorch depth behind `nn::pytorch-intro` and `nn::transfer-learning`
- `langchain.md`, `langgraph.md` — `topic::langchain::*`, `topic::langgraph::*` RAG and agent depth behind
  `ai::genai::*`
- `security.md` — `topic::security::*` owns vendor-neutral security concepts for new cards (principles, threats,
  compliance, hardening, IAM, cloud models); this file keeps security in Python code (`sec::vuln::*`, `sec::coding::*`,
  `sec::crypto::*`, `sec::defensive::*`), and its older `sec::fundamentals`, `threats`, `compliance`, `systems`,
  `authn`, and `cloud` leaves give way to it
- `ai-security.md` — `topic::aisec::*` owns attacks on AI systems and AI misuse behind `ai::genai::prompt-injection`
  and `ai::responsible::safety-security`
- `git.md` — `topic::git::*` owns branching, pull requests, review etiquette, and team workflows; this file keeps the
  Python-side conventions (`conventions::*`, `pep::*`)
- `observability.md` — `topic::obs::*` owns OpenTelemetry and metrics; this file keeps the `logging` module
  (`io::logging`, `logging::*`)
- `oauth2.md`, `http.md` — `topic::oauth2::*`, `topic::http::tls::*` protocol theory behind `sec::*`
  and `web::auth::*`
- `http.md`, `rest.md` — `topic::http::*`, `topic::rest::*` behind `web::*`,
  `api::*`, `net::rest-client`
- `regex.md` — `topic::regex::*` pattern syntax behind `stdlib::re`
- `sql.md` — `topic::sql::*` owns SQL itself, including analyst queries; `db::*` here is the Python-side view (DB-API,
  drivers, `db::type-mapping`)
- `redis.md` — `topic::redis::*` behind `db::nosql` and `web::perf::caching`
- `toml.md` — `topic::toml::*` the format behind `io::toml`
- `linux.md` — `topic::linux::cron::*` owns cron expression syntax and crontab behind `scheduling::cron`
- `playwright.md` — `topic::playwright::*` browser automation behind `scraping::dynamic-js`
- `docker.md` — `topic::docker::*` containers behind `web::deploy::docker`

---

## Table of Contents

- [Fundamentals and Runtime](#fundamentals-and-runtime)
- [Operators, Types, and Literals](#operators-types-and-literals)
- [Control Flow](#control-flow)
- [Data Collections](#data-collections)
- [Strings](#strings)
- [Functions](#functions)
- [Exceptions](#exceptions)
- [Modules and Packages](#modules-and-packages)
- [Object-Oriented Programming](#object-oriented-programming)
- [Advanced OOP](#advanced-oop)
- [Functional Style](#functional-style)
- [File I/O](#file-io)
- [Standard Library](#standard-library)
- [Typing and Type Checking](#typing-and-type-checking)
- [Coding Conventions and Best Practices](#coding-conventions-and-best-practices)
- [GUI Programming](#gui-programming)
- [Network Programming](#network-programming)
- [Concurrency and the GIL](#concurrency-and-the-gil)
- [Pytest](#pytest)
- [Django](#django)
- [Other Libraries](#other-libraries)
- [Tooling](#tooling)
- [Packaging and Distribution](#packaging-and-distribution)
- [Design Patterns](#design-patterns)
- [Interprocess Communication](#interprocess-communication)
- [Advanced Network Programming](#advanced-network-programming)
- [Database Access](#database-access)
- [Debugging and Profiling](#debugging-and-profiling)
- [Testing Discipline](#testing-discipline)
- [unittest and Mocking](#unittest-and-mocking)
- [doctest](#doctest)
- [Data Analysis Foundations](#data-analysis-foundations)
- [NumPy](#numpy)
- [pandas](#pandas)
- [Visualization](#visualization)
- [Statistics](#statistics)
- [Machine Learning and AI](#machine-learning-and-ai)
- [scikit-learn](#scikit-learn)
- [Neural Networks and Deep Learning](#neural-networks-and-deep-learning)
- [AI Subfields](#ai-subfields)
- [Responsible AI and Projects](#responsible-ai-and-projects)
- [Security Fundamentals](#security-fundamentals)
- [Secure Coding and Vulnerabilities](#secure-coding-and-vulnerabilities)
- [Cryptography](#cryptography)
- [Security Operations and Automation](#security-operations-and-automation)
- [Automation Foundations and CLI](#automation-foundations-and-cli)
- [Filesystem, Data, and Document Automation](#filesystem-data-and-document-automation)
- [Scraping, HTTP, and API Automation](#scraping-http-and-api-automation)
- [Scheduling, Notifications, and Infrastructure](#scheduling-notifications-and-infrastructure)
- [Web Fundamentals and Servers](#web-fundamentals-and-servers)
- [Flask and Jinja2](#flask-and-jinja2)
- [Web APIs, Auth, Security, and Deployment](#web-apis-auth-security-and-deployment)
- [Bloom's Guidance](#blooms-guidance)

---

## Fundamentals and Runtime

```
topic::python::runtime::interpreter      # interpreting vs. compiling; CPython execution model; bytecode
topic::python::runtime::implementations  # CPython vs PyPy, MicroPython, GraalPy, Pyodide; sys.implementation; Python 2 vs 3
topic::python::runtime::release-cycle    # annual October feature releases (PEP 602), 2 years of bugfixes then security fixes to 5 years; sys.version_info
topic::python::runtime::repl             # interactive mode, _ last result, help(); PyREPL (3.13): multiline editing, F1/F2/F3, exit; highlighting (3.14); python -i
topic::python::runtime::cli-options      # python -c, -m, -i, -O, -B, -u, -I, -P, -W, -X dev / importtime; PYTHONPATH, PYTHONSAFEPATH, PYTHONDONTWRITEBYTECODE
topic::python::runtime::memory           # private heap; reference counting, sys.getrefcount(); cyclic gc (gc.collect(), generations); __del__; immortal objects (PEP 683)
topic::python::runtime::specializing     # specializing adaptive interpreter (PEP 659, 3.11), zero-cost try, inlined comprehensions (PEP 709); tail-call interpreter (3.14)
topic::python::runtime::jit              # experimental copy-and-patch JIT (PEP 744, 3.13+): --enable-experimental-jit build, PYTHON_JIT=1
topic::python::runtime::structure        # keywords, instructions, indentation rules, comments
topic::python::runtime::lexis            # lexis (alphabet, keywords, tokens), syntax, semantics; expressions vs statements
topic::python::runtime::numeral-sys      # binary (0b), octal (0o), hex (0x), decimal; int literals in each base
topic::python::runtime::pep8-basics      # basic PEP 8: naming conventions, indentation, max line length
```

---

## Operators, Types, and Literals

```
topic::python::ops::numeric             # ** * / % // + - ; unary vs binary operators; precedence and associativity (** is right-associative)
topic::python::ops::precedence          # full precedence: ** > unary > * / // % > + - > shifts > & > ^ > | > comparisons, in, is > not > and > or > if-else > :=
topic::python::ops::string              # * (repetition), + (concatenation)
topic::python::ops::bitwise             # ~ & ^ | << >> ; when to use each
topic::python::ops::boolean             # not and or; short-circuit evaluation; Boolean expressions
topic::python::ops::truthiness          # falsy: None, False, 0, 0.0, "", [], {}, set(); __bool__ then __len__; if not seq; and/or return an operand
topic::python::ops::relational          # == != > >= < <= ; chained comparisons
topic::python::ops::identity            # is / is not vs ==; x is None; id(); small-int and string interning caveat
topic::python::ops::membership          # in / not in: __contains__, falling back to __iter__; O(1) for set and dict vs O(n) for list
topic::python::ops::assignment          # = and augmented assignments (+=, -=, **=, etc.)
topic::python::ops::walrus              # assignment expression := (PEP 572, 3.8): while (line := f.readline()), in if and comprehensions; binds in the enclosing scope
topic::python::ops::conditional-expr    # conditional expression x if cond else y (PEP 308); low precedence; vs the cond and x or y pitfall
topic::python::basics::unpacking        # iterable unpacking: a, b = b, a; starred targets (first, *rest); nested and loop unpacking
topic::python::basics::unpacking-merge  # [*a, *b], {**d1, **d2} (PEP 448); dict | and |= (PEP 584); unpacking in comprehensions (3.15, PEP 798)
topic::python::types::literals          # Boolean, int, float, scientific notation, str; None; type()
topic::python::types::casting           # int(), float(), str(), bool(); accuracy of floating-point numbers
topic::python::types::numeric-model     # int arbitrary precision (4300-digit str limit); float IEEE 754, 0.1 + 0.2, math.isclose(); complex 1+2j, .real/.imag; bool subclasses int
topic::python::types::variables         # variable naming rules, PEP 8 conventions, dynamic typing
topic::python::types::mutability        # names reference objects; mutable vs immutable types; aliasing (b = a); call by object reference; += on list vs tuple
topic::python::types::io                # print() with sep= and end=; input(); int()/float() on input
topic::python::types::dict              # dict as a type: mutable mapping, hashable keys, insertion order kept (3.7+), {} literal
topic::python::types::tuple             # tuple as a type: immutable sequence, packing, hashable if its items are, (x,) for one item
topic::python::types::slicing           # slice syntax seq[start:stop:step]; negative indices and steps; slice objects; copies
```

---

## Control Flow

```
topic::python::flow::if               # if, if-else, if-elif-else; nested conditionals; multiple branches
topic::python::flow::while            # while loop, while-else; break and continue; pass
topic::python::flow::for              # for loop, for-else; range(); iterating sequences; nested loops
topic::python::flow::range            # range(stop), range(start, stop, step); lazy evaluation
topic::python::flow::break-continue   # break exits loop, continue skips iteration; interaction with else
topic::python::flow::match            # match-case structural pattern matching (Python 3.10+)
```

---

## Data Collections

```
topic::python::collections::list        # construction, indexing, slicing, len(), copy/clone
topic::python::collections::list-ops    # append(), extend(), insert(), index(), count(), remove(), pop(), clear(), sort(), reverse()
topic::python::collections::list-iter   # iterating with for; in / not in; del instruction
topic::python::collections::list-2d     # lists inside lists; matrices and 3-D lists; nested indexing; [[0]*3]*3 shared-row pitfall
topic::python::collections::tuple       # immutability; indexing and slicing; building; one-element tuple; tuples vs lists; lists inside tuples and tuples inside lists
topic::python::collections::dict        # construction; indexing; adding/removing keys; nested dicts
topic::python::collections::dict-ops    # keys(), values(), items(); iterating; key existence checks
topic::python::collections::set         # set literals, set(), add(), remove() vs discard(), clear(), membership; unordered, hashable items only (algebra: collections::sets)
topic::python::collections::sets        # set algebra: | & - ^ and their methods; subset/superset tests; frozenset
topic::python::collections::frozendict  # frozendict (PEP 814, 3.15): immutable, hashable mapping, not a dict subclass; vs types.MappingProxyType
topic::python::collections::bytes       # bytes and bytearray; encoding/decoding; use in I/O
topic::python::collections::memoryview  # memoryview: zero-copy slices of bytes/bytearray/array; buffer protocol, __buffer__ (PEP 688, 3.12); array.array typed arrays
```

---

## Strings

```
topic::python::strings::encoding      # ASCII, Unicode, UTF-8; code points; ord() and chr()
topic::python::strings::unicode       # unicodedata.normalize('NFC'/'NFKC'), combining marks; casefold() + normalize for caseless matching
topic::python::strings::operations    # indexing, slicing, immutability; * and + operators; in / not in
topic::python::strings::escaping      # \n \t \\ \' \"; multi-line strings; raw strings r"…"
topic::python::strings::formatting    # f-strings; str.format(); %-formatting (legacy)
topic::python::strings::fstrings      # f-strings: f'{expr}', format specs {x:>8.2f}, conversions !r/!s, {x=} debugging; PEP 701 grammar (3.12): same quotes inside, nesting, comments
topic::python::strings::templates     # string.Template $-substitution, safe_substitute(); t-strings t'...' (PEP 750, 3.14): string.templatelib Template, Interpolation
topic::python::strings::methods       # .upper() .lower() .casefold() .capitalize() .title() .swapcase() .strip() .lstrip() .rstrip() .center() .ljust() .rjust() .zfill()
topic::python::strings::search        # .find() .rfind() .index() .rindex() .count() .startswith() .endswith(); start/end arguments
topic::python::strings::transform     # .replace() .split() .rsplit() .splitlines() .join() .partition() .removeprefix()/.removesuffix() vs strip(chars); translate() with str.maketrans()
topic::python::strings::classify      # .isalpha() .isdigit() .isdecimal() .isnumeric() .isalnum() .isspace() .isupper() .islower(); isdigit vs isdecimal vs isnumeric
topic::python::strings::sorting       # sorted() on strings; lexicographic order; comparisons
```

---

## Functions

```
topic::python::functions::basics             # def, return, None; calling; docstrings at function level
topic::python::functions::first-class        # functions as objects: assigned, passed, returned; higher-order functions; __name__, __doc__, __defaults__, __annotations__
topic::python::functions::params             # parameters vs arguments; positional, keyword, mixed argument passing; parameter order rules
topic::python::functions::param-kinds        # positional-only / (PEP 570) and keyword-only after * (PEP 3102): def f(a, /, b, *, c, **kw); inspect.signature()
topic::python::functions::defaults           # default parameter values; mutable default pitfall
topic::python::functions::scope              # LEGB rule; global keyword; nonlocal keyword; name hiding
topic::python::functions::recursion          # base case, recursive case; stack depth; factorial/fibonacci examples
topic::python::functions::args-kwargs        # *args and **kwargs; forwarding; unpacking with * and **
topic::python::functions::lambdas            # lambda syntax; limitations; use with map(), filter(), sorted()
topic::python::functions::closures           # closure definition; captured variables; nonlocal in closures
topic::python::functions::generators         # yield; yield from; generator expressions; lazy evaluation
topic::python::functions::generator-methods  # gen.send(), throw(), close(), GeneratorExit; return value in StopIteration.value; yield from forwards send/throw
topic::python::functions::decorators         # @decorator syntax; functools.wraps; decorator stacking; arguments
topic::python::functions::decorators-adv     # class decorators; decorating functions with classes; __call__
```

---

## Exceptions

```
topic::python::exceptions::hierarchy       # BaseException → Exception tree; SystemExit; KeyboardInterrupt
topic::python::exceptions::error-kinds     # SyntaxError/IndentationError at parse time vs runtime exceptions vs logic errors (wrong result, no error)
topic::python::exceptions::builtins        # (see exceptions::builtin)
topic::python::exceptions::builtin         # built-in exception classes and when each is raised: ValueError vs TypeError, KeyError, IndexError, NameError, ZeroDivisionError, AttributeError, StopIteration; ArithmeticError, LookupError bases
topic::python::exceptions::handling        # try/except; ordering except branches; except ... as e; e.args; except (A, B) and, since 3.14, except A, B without parentheses (PEP 758)
topic::python::exceptions::else-finally    # else (no exception) and finally (always); cleanup pattern
topic::python::exceptions::finally-flow    # return/break/continue in finally swallows the exception; SyntaxWarning since 3.14 (PEP 765)
topic::python::exceptions::raise           # raise; raise ExceptionType(msg); re-raise with bare raise
topic::python::exceptions::assert          # assert expression, message; stripped under python -O (__debug__ is False); use cases and caveats
topic::python::exceptions::custom          # defining custom exception classes; inheriting from Exception
topic::python::exceptions::chaining        # __cause__ (explicit) vs __context__ (implicit); raise X from Y; raise X from None suppresses the context
topic::python::exceptions::groups          # ExceptionGroup/BaseExceptionGroup, except* (PEP 654, 3.11): .exceptions, subgroup(), split(); unmatched members re-raised
topic::python::exceptions::notes           # e.add_note(), __notes__ (PEP 678, 3.11): add context and re-raise; notes shown in the traceback
topic::python::exceptions::traceback       # __traceback__ attribute; analyzing traceback objects
topic::python::exceptions::error-messages  # reading tracebacks: ^^^ locations (PEP 657, 3.11), "Did you mean" hints, colored tracebacks (3.13)
topic::python::exceptions::propagation     # propagating through function boundaries; delegation pattern
```

---

## Modules and Packages

```
topic::python::modules::import             # import X; from X import Y; import as; from X import *
topic::python::modules::dir-syspath        # dir() to inspect namespace; sys.path search order
topic::python::modules::import-system      # sys.modules cache, module body runs once; circular imports; ModuleNotFoundError/ImportError; a local random.py shadows the stdlib
topic::python::modules::importlib          # importlib.import_module(), reload(); importlib.resources.files() for package data; importlib.metadata.version(), entry_points()
topic::python::modules::lazy-imports       # lazy import x / lazy from m import y (PEP 810, 3.15), -X lazy_imports; function-local imports; python -X importtime
topic::python::modules::module-getattr     # module __getattr__/__dir__ (PEP 562): lazy attributes, deprecation shims
topic::python::modules::attributes         # module attributes: __name__, __file__, __doc__, __dict__, __all__; module objects at runtime
topic::python::modules::name-main          # (see modules::main-guard)
topic::python::modules::main-guard         # if __name__ == "__main__": guard; code that runs only when executed as a script
topic::python::modules::run-module         # python -m pkg.mod; __main__.py in packages and zipapps; runpy; sys.path[0] differs from running a script
topic::python::modules::pycache            # __pycache__, .pyc files; bytecode compilation
topic::python::modules::site-startup       # site module: site-packages, .pth files, sitecustomize/usercustomize; .start files (PEP 829, 3.15)
topic::python::modules::stdlib-math        # math: ceil(), floor(), trunc(), factorial(), hypot(), sqrt(), pow(), fabs(), log(), dist(); pi, e, inf
topic::python::modules::stdlib-random      # (see stdlib::random)
topic::python::modules::stdlib-platform    # platform: platform(), machine(), processor(), system(), version(), python_implementation(), python_version_tuple()
topic::python::packages::structure         # package = directory + __init__.py; nested packages; tree layout
topic::python::packages::init              # __init__.py purpose; controlling public API; __all__
topic::python::packages::relative-imports  # from . import x, from ..pkg import y; only inside packages; "attempted relative import with no known parent package"
topic::python::packages::namespace         # namespace packages (PEP 420): no __init__.py, one package split across directories
topic::python::packages::visibility        # public vs private names; underscore convention; name mangling
```

---

## Object-Oriented Programming

```
topic::python::oop::concepts          # class, object, instance, attribute, method; the pillars: encapsulation, inheritance, polymorphism, abstraction
topic::python::oop::class-def         # class statement; __init__(); self; calling methods
topic::python::oop::instance-vars     # instance variables declared in __init__; __dict__
topic::python::oop::class-vars        # class variables; shared state; class vs instance resolution
topic::python::oop::methods           # instance methods; the self parameter; method calls
topic::python::oop::classmethod       # @classmethod: cls parameter, alternative constructors, class-level state; vs @staticmethod
topic::python::oop::introspection     # hasattr(); __name__, __module__, __bases__; isinstance(); issubclass()
topic::python::oop::inheritance       # single inheritance; overriding methods; super()
topic::python::oop::multiple-inh      # multiple inheritance; MRO; diamond problem; C3 linearization
topic::python::oop::polymorphism      # overriding __str__(); polymorphic calls; duck typing
topic::python::oop::constructor       # __init__() as constructor; __new__() distinction
```

---

## Advanced OOP

```
topic::python::oop-adv::dunder                # magic methods: __eq__, __lt__, __hash__, __len__, __bool__, __repr__, __str__, __format__, __bytes__
topic::python::oop-adv::dunder-num            # numeric dunder: __abs__, __add__, __mul__, __int__, __float__
topic::python::oop-adv::operator-overloading  # return NotImplemented; reflected __radd__/__rmul__; in-place __iadd__ with fallback; subclass-first reflected rule
topic::python::oop-adv::dunder-access         # attribute access: __getattr__, __setattr__, __delattr__, __getattribute__
topic::python::oop-adv::dunder-iter           # container/iterator dunder: __getitem__, __setitem__, __iter__, __next__, __contains__
topic::python::oop-adv::iterator-protocol     # iterable (__iter__) vs iterator (__iter__ returns self + __next__); StopIteration; one-pass exhaustion; iter(callable, sentinel)
topic::python::oop-adv::context-managers      # with protocol: __enter__/__exit__(exc_type, exc, tb), truthy return suppresses; setup-body-teardown "code sandwich"; several managers in one with
topic::python::oop-adv::static-class          # @staticmethod: no self or cls, a utility function in the class namespace; when to prefer a module function (cls: oop::classmethod)
topic::python::oop-adv::abstract              # ABC, @abstractmethod, abstract properties; abstract classes as interfaces; ABC.register() virtual subclasses
topic::python::oop-adv::encapsulation         # attribute encapsulation: _protected convention, __private name mangling to _Class__name; (accessors: oop-adv::properties)
topic::python::oop-adv::properties            # @property getter, @x.setter, @x.deleter; computed and read-only attributes
topic::python::oop-adv::descriptors           # __get__/__set__/__delete__, __set_name__; data vs non-data descriptors and lookup precedence; property and methods as descriptors
topic::python::oop-adv::subclass-builtins     # inheriting from list, dict, str, etc.; safe extension patterns
topic::python::oop-adv::copy                  # shallow vs deep copy; copy.copy() vs copy.deepcopy(); id() and is
topic::python::oop-adv::replace               # copy.replace(obj, **changes) / __replace__ (3.13) for namedtuple, dataclass, datetime; vs dataclasses.replace()
topic::python::oop-adv::serialization         # pickle: dumps()/loads(); shelve for keyed persistence; security risks
topic::python::oop-adv::metaclasses           # type() as metaclass; custom metaclasses: __new__ vs __init__ order, __prepare__, __instancecheck__; metaclass conflicts; __class__, __bases__, __dict__
topic::python::oop-adv::init-subclass         # __init_subclass__ (PEP 487) for registries and plugins, __class_getitem__ (PEP 560); vs metaclasses and class decorators
topic::python::oop-adv::composition           # composition vs inheritance; "has a" vs "is a"; design guidelines
topic::python::oop-adv::slots                 # __slots__; memory layout; restricting dynamic attributes
topic::python::oop-adv::dataclasses           # @dataclass; field() with default_factory and metadata; frozen; slots; kw_only; __post_init__; vs typing.NamedTuple
```

---

## Functional Style

```
topic::python::fp::comprehensions     # (see comprehensions::list)
topic::python::fp::dict-set-comp      # (see comprehensions::dict, comprehensions::set)
topic::python::fp::genexps            # generator expressions (x for x in …); memory efficiency vs list
topic::python::fp::map-filter         # map(func, iterable); filter(func, iterable); contrast with comprehensions
topic::python::fp::lambdas            # (see functions::lambdas)
topic::python::fp::closures           # (see functions::closures)
topic::python::fp::stdlib-functools   # partial(), reduce(), wraps(); lru_cache()/cache (maxsize, cache_info(), unhashable args); cached_property; total_ordering; singledispatch; Placeholder (3.14)
topic::python::fp::stdlib-itertools   # chain(), product(), combinations(), permutations(), groupby() (needs sorted input), islice(), batched() (3.12), pairwise(), accumulate(), starmap(), zip_longest(), tee()
topic::python::comprehensions::list   # list comprehensions [expr for x in it if cond]; x if c else y in the expression vs a trailing if filter; nested loops; [*xs for xs in lists] (3.15, PEP 798)
topic::python::comprehensions::dict   # dict comprehensions {k: v for …}; inverting and filtering mappings
topic::python::comprehensions::set    # set comprehensions {x for …}; deduplication while transforming
```

---

## File I/O

```
topic::python::io::modes              # r, w, a, x (exclusive create), b, t, +; text vs binary mode; predefined streams (stdin/stdout/stderr)
topic::python::io::open-close         # open(), errno values; close(); context manager with statement
topic::python::io::text-encoding      # open(encoding=, errors=, newline=); locale default before 3.15, UTF-8 default since (PEP 686); -X utf8, PYTHONUTF8; EncodingWarning
topic::python::io::read-write         # .read(), .readline(), .readlines(), .write(); bytearray as buffer
topic::python::io::in-memory-streams  # io.StringIO / io.BytesIO: getvalue(), seek(0); file-like objects; TextIOWrapper over BufferedReader over FileIO
topic::python::io::csv                # csv.reader(), csv.writer(), DictReader, DictWriter; quoting
topic::python::io::xml                # XML structure/syntax, namespaces; ElementTree; find()/findall(); building with Element/SubElement
topic::python::io::json               # json.load()/dump() for files, json.loads()/dumps() for strings; indent=, sort_keys=; Python and JSON type mapping; custom encoders
topic::python::io::sqlite             # sqlite3: connect(), cursor, execute(), executemany(), fetchone(), fetchall()
topic::python::io::sqlite-ops         # CREATE TABLE, INSERT, SELECT, UPDATE, DELETE; transaction commit/rollback
topic::python::io::logging            # logging levels; loggers, handlers, formatters; LogRecord; custom handlers
topic::python::io::configparser       # ConfigParser; .ini file format; get(), sections(); value interpolation
topic::python::io::pathlib            # Path; relative vs absolute, resolve(); glob, iterdir, mkdir; read_text/write_text, read_bytes/write_bytes; cross-platform paths
topic::python::io::os                 # os.path, os.environ, os.getcwd(), os.listdir(), os.walk()
topic::python::io::exists-delete      # os.path.exists()/isfile(), os.remove()/os.unlink(), Path.unlink(missing_ok=True); check-then-act race
```

---

## Standard Library

Stdlib modules plus the built-in functions (`builtins::*`).

```
topic::python::stdlib::collections        # deque, Counter, defaultdict, OrderedDict, namedtuple
topic::python::stdlib::collections-abc    # collections.abc: Iterable, Iterator, Sequence, Mapping, MutableMapping, Hashable, Callable; isinstance checks; mixin methods
topic::python::stdlib::enum               # Enum, IntEnum, StrEnum (3.11), Flag/IntFlag, auto(), @unique; .name/.value; Color["RED"] vs Color(1); iteration
topic::python::stdlib::heapq              # heappush/heappop/heapify, nlargest/nsmallest, heapreplace; (priority, item) tuples; max-heap functions (3.14)
topic::python::stdlib::bisect             # bisect_left/bisect_right, insort on sorted lists, key= (3.10); binary-search lookups
topic::python::stdlib::operator           # itemgetter, attrgetter, methodcaller as key=; operator.add/mul with reduce()
topic::python::stdlib::contextlib         # contextlib: @contextmanager, suppress(), ExitStack, closing(), nullcontext()
topic::python::stdlib::datetime           # date, time, datetime, timedelta, timezone, strptime/strftime
topic::python::stdlib::zoneinfo           # ZoneInfo('Europe/Berlin') (PEP 615), tzdata; aware vs naive datetimes, astimezone(); datetime.UTC; utcnow() deprecated
topic::python::stdlib::time               # time.time() vs monotonic() vs perf_counter() vs process_time(); sleep(); *_ns variants; struct_time
topic::python::stdlib::decimal-fractions  # Decimal('0.1'), getcontext().prec, quantize(), ROUND_HALF_UP vs ROUND_HALF_EVEN; fractions.Fraction; when to use instead of float
topic::python::stdlib::statistics         # statistics: mean(), median(), mode(), multimode(), stdev()/pstdev(), variance(); StatisticsError on empty data
topic::python::stdlib::random             # random: random(), randint(), choice(), shuffle(), sample(), seed(); not for secrets
topic::python::stdlib::uuid               # uuid4() random, uuid7() time-ordered (3.14), uuid1/3/5; UUID.hex, .version; RFC 9562
topic::python::stdlib::re                 # compile(), search(), match()/fullmatch(), prefixmatch() (3.15), findall(), finditer(), sub(), split(); named (?P<n>) and non-capturing groups; flags
topic::python::stdlib::sys                # sys.argv, exit(), path, modules, stdin/stdout/stderr, version/version_info, platform, getsizeof(), getrecursionlimit()
topic::python::stdlib::weakref            # weakref.ref(), WeakValueDictionary, WeakKeyDictionary, WeakSet, finalize(); caches and observers that do not keep objects alive
topic::python::stdlib::inspect            # inspect.signature(), getsource(), getmembers(), isfunction()/isgeneratorfunction(), stack()
topic::python::stdlib::signals            # signal.signal(SIGTERM, handler), KeyboardInterrupt from SIGINT, atexit.register(); graceful shutdown
topic::python::stdlib::subprocess         # run(), Popen(), pipes, capture_output, check=True
topic::python::stdlib::compression        # compression package (PEP 784, 3.14): compression.zstd, gzip, bz2, lzma, zlib; zstd in tarfile/zipfile
topic::python::stdlib::threading          # Thread, Lock, Event, Condition, queue.Queue
topic::python::stdlib::multiprocessing    # Process, Pool, shared memory, Queue, Pipe
topic::python::stdlib::asyncio            # event loop, coroutines (async/await), tasks, gather(), streams
topic::python::stdlib::socket             # (see net::sockets)
topic::python::stdlib::removed-modules    # removed modules: distutils (PEP 632, 3.12), asyncore/asynchat/imp (3.12), cgi/telnetlib/crypt and other dead batteries (PEP 594, 3.13)
topic::python::builtins::len              # len() on sequences and collections; the __len__ protocol; O(1) for built-in types
topic::python::builtins::range            # range objects: start/stop/step, lazy and immutable, membership, indexing, len()
topic::python::builtins::enumerate        # enumerate(iterable, start=0): index-value pairs instead of range(len(…))
topic::python::builtins::iteration        # iter(), next(), zip(), reversed(), sorted(), any(), all() over iterables
topic::python::builtins::sorting          # sorted() vs list.sort(): key=, reverse=; stable Timsort; multi-key tuples; operator.itemgetter; functools.cmp_to_key
topic::python::builtins::numeric          # abs(), round() (banker's rounding), divmod(), pow(), min(), max(), sum()
topic::python::builtins::introspection    # type(), id(), dir(), vars(), globals(), locals(), help(), callable(), getattr()/hasattr()
topic::python::builtins::eval-exec        # eval(), exec(), compile(); globals/locals namespaces; locals() snapshot semantics in functions (PEP 667, 3.13); ast.literal_eval()
topic::python::builtins::sentinel         # sentinel('MISSING') (PEP 661, 3.15): a unique marker distinct from None; keeps identity across copy and pickle
```

---

## Typing and Type Checking

```
topic::python::typing::annotations           # variable annotations (PEP 526); __annotations__; from __future__ import annotations (PEP 563), legacy since deferred evaluation (3.14)
topic::python::typing::deferred-annotations  # deferred evaluation (PEP 649/749, 3.14): __annotate__, annotationlib.get_annotations(format=VALUE/FORWARDREF/STRING); forward refs unquoted
topic::python::typing::builtin-generics      # list[int], dict[str, int], tuple[int, ...] (PEP 585); collections.abc types in annotations
topic::python::typing::unions                # X | Y (PEP 604); Optional[X] == X | None; Union is types.UnionType (3.14); isinstance(x, int | str)
topic::python::typing::special-forms         # Any, Literal (PEP 586), Final (PEP 591), ClassVar, Annotated (PEP 593), NewType, cast(), TYPE_CHECKING
topic::python::typing::never                 # Never / NoReturn; assert_never() for exhaustive match and if chains
topic::python::typing::literalstring         # LiteralString (PEP 675): accept only literal strings to block SQL and shell injection
topic::python::typing::generics              # Generic[T], TypeVar, constraints, bounds
topic::python::typing::type-params           # def f[T](x: T), class Box[T], bounds [T: Hashable], constraints [T: (int, str)], [**P], [*Ts] (PEP 695, 3.12); defaults [T = int] (PEP 696)
topic::python::typing::type-alias            # type Vector = list[float] (PEP 695, 3.12): TypeAliasType, lazy value, generic aliases; vs TypeAlias (PEP 613)
topic::python::typing::variance              # invariant list[T], covariant Sequence[T], contravariant Callable parameters; inferred variance in PEP 695 syntax
topic::python::typing::callables             # Callable[[int], str]; ParamSpec, Concatenate (PEP 612) for typed decorators; callback Protocols
topic::python::typing::variadic-generics     # TypeVarTuple, *Ts / Unpack (PEP 646): tuple[int, *Ts], array shape typing
topic::python::typing::self                  # Self (PEP 673, 3.11): fluent methods, alternative constructors, __enter__ -> Self
topic::python::typing::typeddict             # TypedDict; Required/NotRequired (PEP 655); ReadOnly (PEP 705); closed/extra_items (PEP 728, 3.15); **kwargs: Unpack[TD] (PEP 692)
topic::python::typing::protocols             # Protocol; structural subtyping; runtime_checkable
topic::python::typing::dataclass-transform   # @dataclass_transform (PEP 681): how checkers type Pydantic, attrs, and SQLAlchemy models
topic::python::typing::narrowing             # narrowing by isinstance(), is None, ==, match; TypeGuard (one-way, PEP 647); cast(); type: ignore[code]
topic::python::typing::typeis                # TypeIs[T] (PEP 742, 3.13): narrows both branches; vs one-way TypeGuard
topic::python::typing::overload              # @overload for multiple call signatures
topic::python::typing::override              # @typing.override (PEP 698, 3.12): checker error when the method overrides nothing
topic::python::typing::deprecated            # @warnings.deprecated("msg") (PEP 702, 3.13): checker diagnostic plus a runtime DeprecationWarning
topic::python::typing::typeform              # TypeForm[T] (PEP 747, 3.15): parameters that accept a type expression such as int | None
topic::python::typing::pep484                # type hints rationale; PEP 484 conventions
topic::python::typing::mypy                  # mypy config, error codes, --strict mode
topic::python::typing::checkers              # type checkers compared: mypy, pyright, ty, pyrefly; strictness levels; reveal_type(), assert_type()
```

---

## Coding Conventions and Best Practices

```
topic::python::pep::pep1                        # PEP concept; types (Standards/Informational/Process); purpose
topic::python::pep::pep8                        # code layout: indentation, line length, blank lines, continuation; block vs inline comments; source encoding; programming recommendations (is None, isinstance() over type())
topic::python::pep::pep8-imports                # import ordering (stdlib → third-party → local); absolute vs relative
topic::python::pep::pep8-naming                 # (see conventions::naming)
topic::python::conventions::naming              # naming conventions: snake_case, PascalCase classes, UPPER_CASE constants, _private, __mangled
topic::python::conventions::decision-records    # architecture decision records: context, decision, alternatives, consequences; tracking risks, assumptions, blockers
topic::python::conventions::ai-assisted-coding  # coding assistants and agents: prompts with requirements, context, examples, constraints; draft, explain, refactor, document, test
topic::python::conventions::ai-code-validation  # validating generated code: human review, run and test before use, verify that modules and APIs exist, no secrets or PII in prompts
topic::python::conventions::ai-governance       # AI governance in development: licensing, IP and provenance, data leakage, org policy on external AI services, approval before commit or deploy
topic::python::pep::pep8-whitespace             # whitespace around operators/commas/colons; trailing commas
topic::python::pep::pep8-strings                # consistent quote style; string concatenation recommendations
topic::python::pep::pep20                       # Zen of Python (import this); 19 aphorisms and their meaning
topic::python::pep::pep257                      # docstring rationale; one-line vs multi-line; closing """ placement
topic::python::pep::pep257-standards            # documentation linters/fixers; pydocstyle; auto-generated docs
```

---

## GUI Programming

```
topic::python::gui::concepts          # event-driven vs classical programming; widgets/controls terminology
topic::python::gui::tkinter-basics    # import tkinter; Tk(); mainloop(); title; root window
topic::python::gui::widgets           # Label, Button, Entry, Radiobutton, Frame, Canvas; widget properties
topic::python::gui::geometry          # place() with x/y coordinates; grid() rows/cols; pack()
topic::python::gui::events            # bind(); event handlers/callbacks; destroy(); dialog boxes
topic::python::gui::input-validation  # validating Entry input; error handling in callbacks
topic::python::gui::observable        # observable variables (StringVar, IntVar); observer pattern in tkinter
```

---

## Network Programming

```
topic::python::net::concepts          # REST; domains, addresses, ports, protocols; connection-oriented vs connectionless
topic::python::net::sockets           # socket module; creating sockets; TCP/UDP; AF_INET, SOCK_STREAM
topic::python::net::socket-ops        # connect(); send(); recv(); close(); exception handling
topic::python::net::json-xml          # json.dumps()/loads(); XML syntax; DTD; processing XML as tree
topic::python::net::rest-client       # requests module; GET, POST, PUT, DELETE; CRUD; status codes
topic::python::net::rest-client-adv   # headers, auth, session, timeout, retry; analyzing response bodies
```

---

## Concurrency and the GIL

```
topic::python::concurrency::gil              # Global Interpreter Lock; implications for threading vs multiprocessing; optional in the free-threaded build (see concurrency::free-threading)
topic::python::concurrency::free-threading   # free-threaded build (PEP 703, 3.13; supported PEP 779, 3.14): python3.14t, PYTHON_GIL=0, sys._is_gil_enabled(); thread-safety of builtins
topic::python::concurrency::threads          # Thread creation; Lock, RLock; Event; thread-safe queues; deadlocks and lock ordering
topic::python::concurrency::futures          # concurrent.futures: ThreadPoolExecutor, ProcessPoolExecutor, InterpreterPoolExecutor (3.14); submit() returns Future, map(), as_completed()
topic::python::concurrency::async            # async def / await; event loop; Task; asyncio.gather(); when to use
topic::python::concurrency::contextvars      # contextvars: ContextVar get()/set()/reset(token), copy_context(); per-task context vs threading.local per thread
topic::python::concurrency::process          # multiprocessing.Process; Pool.map(); IPC; shared state risks
topic::python::concurrency::subinterpreters  # concurrent.interpreters (PEP 734, 3.14): create(), exec(), call(), Queue; per-interpreter GIL (PEP 684)
```

---

## Pytest

```
topic::python::pytest::basics         # test discovery; assert rewriting; pytest.raises; -v, -x flags
topic::python::pytest::fixtures       # @pytest.fixture; scope (function/class/module/session); yield fixtures
topic::python::pytest::conftest       # conftest.py; fixture sharing across files and packages
topic::python::pytest::parametrize    # @pytest.mark.parametrize; ids; indirect; combining params
topic::python::pytest::marks          # skip, skipif, xfail, custom marks; mark registration
topic::python::pytest::mocking        # monkeypatch; pytest-mock; MagicMock; patch() context manager
topic::python::pytest::coverage       # pytest-cov; branch coverage; .coveragerc; coverage reports
topic::python::pytest::plugins        # pytest-anyio, pytest-django, pytest-httpx, plugin discovery
topic::python::pytest::patterns       # AAA (Arrange-Act-Assert); test isolation; factory fixtures; parametrized fixtures
```

---

## Django

```
topic::python::django::orm             # models, querysets, managers, annotations
topic::python::django::orm::queries    # filter(), exclude(), Q objects, F expressions, values(), only()
topic::python::django::orm::relations  # FK, M2M, OneToOne; select_related; prefetch_related
topic::python::django::orm::migrations # makemigrations, migrate, squash; RunPython; state
topic::python::django::views           # FBVs, CBVs, mixins; request/response cycle
topic::python::django::urls            # urlpatterns, path(), include(), reverse(), namespaces
topic::python::django::templates       # DTL syntax, filters, tags, template inheritance
topic::python::django::forms           # Form, ModelForm; validation; cleaned_data; error handling
topic::python::django::auth            # User model, permissions, login/logout, decorators
topic::python::django::middleware      # request/response cycle; custom middleware
topic::python::django::signals         # pre/post_save, receiver, dispatch_uid
topic::python::django::settings        # BASE_DIR, INSTALLED_APPS, environment-based config split
topic::python::django::admin           # ModelAdmin, list_display, list_filter, actions, inline
topic::python::django::rest            # DRF: serializers, viewsets, routers, permissions, throttling
topic::python::django::testing         # TestCase, Client, RequestFactory, pytest-django
topic::python::django::caching         # cache framework, per-view cache, low-level cache API
topic::python::django::async           # async views, sync_to_async, ASGI, channels
```

---

## Other Libraries

Summary leaves; `fastapi.md`, `pydantic.md`, and `sqlalchemy.md` hold the depth. Add subtrees as needed, with the same
three-level pattern.

```
topic::python::pydantic               # BaseModel, validators, model_config, settings management
topic::python::fastapi                # routes, dependency injection, Pydantic integration, OpenAPI
topic::python::fastapi::routing       # APIRouter, path params, query params, response models
topic::python::fastapi::deps          # Depends(); dependency injection patterns; lifespan
topic::python::fastapi::testing       # TestClient; pytest-anyio; async test patterns
topic::python::sqlalchemy             # Core vs ORM; session; engine; mapped classes
topic::python::sqlalchemy::queries    # select(), filter(), join(); relationship loading
topic::python::sqlalchemy::migrations # Alembic: env.py, revision, upgrade, downgrade
topic::python::celery                 # tasks, beat scheduler, brokers, result backends
topic::python::celery::patterns       # chord, chain, group, canvas primitives
topic::python::httpx                  # async HTTP client; same API shape as requests
topic::python::click                  # CLI: commands, options, arguments, groups, context
```

---

## Tooling

```
topic::python::tooling::packaging           # pyproject.toml; setuptools; wheel; hatch; src layout
topic::python::tooling::venv                # python -m venv .venv, activate/deactivate, virtualenv, pip-tools; uv depth in uv.md
topic::python::tooling::pip                 # python -m pip install/uninstall/list/show/freeze; -r requirements.txt, -c constraints; specifiers ==, >=, ~=; --upgrade; pip check
topic::python::tooling::externally-managed  # PEP 668 externally-managed environment: pip refuses the system Python; use a venv or pipx; --break-system-packages
topic::python::tooling::lockfiles           # lockfiles: pip-compile --generate-hashes, poetry.lock, uv.lock, pylock.toml (PEP 751); environment markers; universal vs per-platform
topic::python::tooling::poetry              # Poetry: poetry add/install/lock, poetry.lock, dependency groups, [tool.poetry] vs PEP 621
topic::python::tooling::conda               # conda: environments, environment.yml, channels (conda-forge), non-Python binary dependencies, mixing conda and pip
topic::python::tooling::linting             # ruff, flake8, pylint — rules and config; PEP 8 checkers
topic::python::tooling::lint-suppression    # # noqa: E501, # pylint: disable=..., # type: ignore[code]; inline vs per-file-ignores config; suppress vs fix
topic::python::tooling::formatting          # black, isort, ruff format; auto-enforcement in CI
topic::python::tooling::pre-commit          # hooks, .pre-commit-config.yaml, CI integration
topic::python::tooling::pydoc               # python -m pydoc name, -w writes HTML, -b opens a browser; help() renders docstrings
```

---

## Packaging and Distribution

The publishing workflow; extends `tooling::packaging` (what exists).

```
topic::python::dist::pypi             # PyPI + TestPyPI: registering, uploading, the package index
topic::python::dist::setuppy          # setup.py setup(): name, version, packages, install_requires
topic::python::dist::pyproject-build  # pyproject.toml [build-system]; PEP 517/518 build backends
topic::python::dist::sdist-wheel      # source dist (.tar.gz) vs built wheel (.whl); when each is used
topic::python::dist::wheel-tags       # wheel tags python-abi-platform: py3-none-any, cp313-cp313-manylinux_2_28_x86_64, musllinux; purelib vs platlib; METADATA, RECORD
topic::python::dist::build-tool       # python -m build; generating sdist and wheel artifacts; flit build, hatch build
topic::python::dist::twine            # twine check/upload; secure PyPI upload; API tokens
topic::python::dist::release-signing  # PyPI Trusted Publishing (OIDC), attestations and Sigstore provenance (PEP 740); CI release pipeline
topic::python::dist::versioning       # semantic versioning MAJOR.MINOR.PATCH; bump strategy
topic::python::dist::metadata         # [project] table (PEP 621): name, version, classifiers, keywords, authors, readme; dynamic metadata
topic::python::dist::manifest         # MANIFEST.in; bundling non-code files (data, docs) into sdist
topic::python::dist::entry-points     # console_scripts entry points; exposing CLI commands
topic::python::dist::deps             # install_requires, extras_require, pinning vs version ranges
topic::python::dist::license          # choosing/declaring a license; LICENSE file + classifier
topic::python::dist::docs             # packaging docs; README as long_description; Sphinx basics
topic::python::dist::install-modes    # pip install ., editable -e install; user vs venv install
```

---

## Design Patterns

Python-idiomatic implementations of the classic design patterns.
`patterns::observer` also relates to `gui::observable` (tkinter).

```
topic::python::patterns::design-principles # OO design principles behind patterns (SOLID, DRY) in Python
topic::python::patterns::singleton         # one instance: module-level, __new__, metaclass, Borg idioms
topic::python::patterns::factory-method    # factory method via subclass override or callables returning objects
topic::python::patterns::abstract-factory  # families of related objects; ABC-based factories
topic::python::patterns::builder           # stepwise construction; fluent builders vs kwargs/dataclasses
topic::python::patterns::prototype         # cloning via copy.copy/deepcopy; __copy__/__deepcopy__
topic::python::patterns::facade            # simplified interface over a subsystem/module
topic::python::patterns::proxy             # access control/lazy load; __getattr__ delegation proxies
topic::python::patterns::adapter           # interface adaptation; duck typing lessens need; wrapper classes
topic::python::patterns::decorator-pattern # wrapping objects to add behavior (vs @decorator syntax)
topic::python::patterns::observer          # publish/subscribe; callbacks; notify on state change
topic::python::patterns::command           # request as object; callables/partials as commands; undo
topic::python::patterns::template-method   # skeleton algorithm in base class; overridable hook methods
topic::python::patterns::strategy          # interchangeable algorithms; first-class functions as strategies
topic::python::patterns::state             # state-dependent behavior; state objects vs enum/dispatch
topic::python::patterns::chain-of-resp     # chain of handlers; each handles or forwards the request
topic::python::patterns::mvc               # Model-View-Controller separation of concerns
```

---

## Interprocess Communication

Per-mechanism cards that extend the `stdlib::multiprocessing` and `concurrency::*` one-liners.
`ipc::thread-vs-process` relates to `concurrency::gil`.

```
topic::python::ipc::process-model     # multiprocessing.Process; start/join; spawn, fork, forkserver start methods (forkserver default on POSIX except macOS since 3.14)
topic::python::ipc::pool              # multiprocessing.Pool map/apply/starmap; ProcessPoolExecutor
topic::python::ipc::queue             # multiprocessing.Queue / JoinableQueue for process-safe messaging
topic::python::ipc::pipe              # multiprocessing.Pipe; duplex connection between two processes
topic::python::ipc::shared-mem        # Value, Array, shared_memory module; sharing state across processes
topic::python::ipc::manager           # multiprocessing.Manager; proxied shared dict/list/Namespace
topic::python::ipc::sync              # cross-process Lock, RLock, Semaphore, Event, Condition, Barrier
topic::python::ipc::mmap              # mmap memory-mapped files; shared memory + fast file access
topic::python::ipc::subprocess-ipc    # subprocess PIPE stdin/stdout/stderr; communicate()
topic::python::ipc::thread-vs-process # threads vs processes; GIL impact on CPU-bound work
```

---

## Advanced Network Programming

Server-side and low-level networking, extending the client-side `net::*` leaves in
[Network Programming](#network-programming).

```
topic::python::net::socket-server     # server socket: bind(), listen(), accept(); handling connections
topic::python::net::socket-methods    # general socket methods: sendall, settimeout, setsockopt, shutdown
topic::python::net::udp               # UDP datagram sockets (SOCK_DGRAM); sendto()/recvfrom()
topic::python::net::client-server-p2p # client-server vs peer-to-peer architecture trade-offs
topic::python::net::nonblocking       # non-blocking sockets; selectors module; select() multiplexing
topic::python::net::internet-modules  # socketserver, http.client, urllib, ftplib, smtplib
topic::python::net::binary-protocol   # struct pack/unpack; byte order; framing messages over sockets
topic::python::net::sdn               # automating network configs; software-defined networking concepts
topic::python::net::security          # network security: ssl/TLS module, wrapping secure sockets
```

---

## Database Access

DB-API 2.0 and external connectors. `io::sqlite*` covers SQLite file I/O; `sqlalchemy` and `django::orm` cover
full ORMs.

```
topic::python::db::dbapi              # DB-API 2.0 (PEP 249): connect, cursor, execute, fetch, commit
topic::python::db::paramstyle         # parameter styles (qmark/format/named); SQL-injection-safe queries
topic::python::db::transactions       # commit/rollback; autocommit; isolation via DB-API
topic::python::db::crud               # CRUD mapped to SQL INSERT/SELECT/UPDATE/DELETE
topic::python::db::type-mapping       # SQL to Python types: INTEGER int, REAL float, NUMERIC Decimal, TEXT str, BLOB bytes, NULL None, DATE/TIMESTAMP datetime; sqlite3 adapters and converters
topic::python::db::mysql              # MySQL connectors: mysql-connector-python, PyMySQL; connect params
topic::python::db::postgres           # PostgreSQL connectors: psycopg2 / psycopg3; connection strings
topic::python::db::pool               # connection pooling; reusing connections; resource cleanup
topic::python::db::orm-concepts       # ORM concepts; classes↔tables, instances↔rows, identity map
topic::python::db::nosql              # NoSQL access: MongoDB via pymongo, Redis via redis-py; doc/kv models
topic::python::db::errors             # DB-API exception tree: Error, DatabaseError, IntegrityError, OperationalError (connection failures)
```

---

## Debugging and Profiling

Interactive debugging and performance measurement.

```
topic::python::debug::pdb               # pdb commands: break/tbreak, condition, continue, step, next, return, jump, list, p/pp, where/up/down, interact, quit
topic::python::debug::breakpoint        # breakpoint() builtin; PYTHONBREAKPOINT env var
topic::python::debug::post-mortem       # pdb.post_mortem()/pm(); debugging after an exception
topic::python::debug::remote-attach     # python -m pdb -p PID, sys.remote_exec(pid, script) (PEP 768, 3.14); PYTHON_DISABLE_REMOTE_DEBUG
topic::python::debug::frames-tracing    # frame objects f_locals/f_back, inspect.stack(), sys.last_traceback; sys.settrace() vs sys.monitoring (PEP 669, 3.12)
topic::python::debug::dis               # dis.dis() bytecode listing, code objects; dis --specialized (3.14)
topic::python::debug::faulthandler      # faulthandler for fatal errors/segfaults and stack dumps
topic::python::debug::warnings          # warnings module: filters, categories, -W flag
topic::python::perf::cprofile           # cProfile (profiling.tracing in 3.15): call counts and cumulative time; profile module deprecated
topic::python::perf::pstats             # pstats.Stats: sort_stats, print_stats; reading profiler output
topic::python::perf::sampling-profiler  # profiling.sampling (Tachyon, PEP 799, 3.15): attach by PID, wall/cpu/gil modes, flame graphs; py-spy; -X perf
topic::python::perf::flamegraphs        # reading call graphs and flame graphs: snakeviz, gprof2dot over cProfile output, py-spy record, memray for memory
topic::python::perf::timeit             # timeit micro-benchmarking; -n/-r control; wall vs CPU time
topic::python::perf::tracemalloc        # tracemalloc: memory allocation tracking and snapshots
topic::python::perf::optimization       # optimize by measurement: data-structure choice, hotspots
topic::python::perf::native-extensions  # speeding up hot paths natively: ctypes, cffi, C extensions, Cython, pybind11, PyO3/maturin
```

---

## Testing Discipline

Test theory, static analysis, and debugging from the Python side. Pytest is in [Pytest](#pytest).

```
topic::python::testing::definition               # testing verifies software meets requirements: finds defects, prevents failures, gives quality feedback; cannot prove absence of all defects
topic::python::testing::tester-role              # tester's role: automated and manual tests, flag high-risk areas; challenges (time, changing requirements); work with analysts, devs, POs
topic::python::testing::error-defect-failure     # chain: error (human mistake) → defect/bug (code) → failure (runtime)
topic::python::testing::principles               # seven testing principles (defect presence, exhaustive impossible, early testing, clustering, pesticide paradox, context-dependent, absence-of-errors fallacy)
topic::python::testing::in-sdlc                  # testing across Waterfall vs Agile vs DevOps; shift-left; continuous testing
topic::python::testing::levels                   # test levels: unit, integration, system, acceptance; scope, who runs each, which defects each catches
topic::python::testing::test-pyramid             # test pyramid: many fast unit tests, fewer integration, fewest end-to-end; cost and speed trade-off; ice-cream-cone anti-pattern
topic::python::testing::risk-based               # risk-based prioritization; cost of early vs late defect detection; consequences of not testing (financial, reputation, legal, safety)
topic::python::testing::start-stop               # test entry/start and exit/stop criteria; "done enough"
topic::python::testing::manual-vs-auto           # manual (exploratory) vs automated (regression) testing; selection criteria
topic::python::testing::functional-nonfunctional # functional vs non-functional testing distinction
topic::python::testing::process-phases           # test process: planning, design, environment, execution, reporting, closure
topic::python::testing::documentation            # test plan, test case, test scenario, test report; steps/expected/actual
topic::python::testing::blackbox                 # black-box: verify behavior without knowledge of internals
topic::python::testing::equivalence-partitioning # equivalence partitioning: valid and invalid input classes, one representative value per class
topic::python::testing::boundary-value           # boundary value analysis: min, min-1, min+1, max, max-1, max+1; off-by-one defects
topic::python::testing::decision-table           # decision tables: condition and action combinations as rules; one test per rule
topic::python::testing::state-transition         # state transition testing: states, events, transitions; valid and invalid transition tests
topic::python::testing::experience-based         # experience-based testing: error guessing, exploratory testing (charters, time-boxed sessions), checklists
topic::python::testing::whitebox                 # white-box/glass-box: test internal logic and structure
topic::python::testing::coverage-statement       # statement/line coverage: every line executed at least once
topic::python::testing::coverage-branch          # branch/decision coverage: each branch taken true and false
topic::python::testing::coverage-path            # path coverage: all independent execution paths
topic::python::testing::coverage-loop            # loop testing: zero / one / many iterations, boundaries
topic::python::testing::coverage-method          # method/function coverage: every function invoked
topic::python::testing::static-testing           # static testing: reviews, walkthroughs, inspections — no execution
topic::python::testing::dynamic-testing          # dynamic testing: validate functionality during execution
topic::python::testing::linters                  # pylint / flake8 find syntax errors, dead code, PEP 8 issues (see tooling::linting)
topic::python::testing::static-analysis          # static-analysis workflow: run tool → interpret → refactor
topic::python::testing::coverage-tools           # coverage.py: line/branch coverage, HTML/term reports, .coveragerc (see pytest::coverage)
topic::python::testing::refactoring              # refactoring: improve internal structure without changing behavior; test, refactor, re-run loop; technical debt
topic::python::testing::dry-kiss                 # DRY and KISS applied to test and production code
topic::python::testing::debugging                # debugging methodology: print vs debugger, isolate & fix (see debug::pdb)
topic::python::testing::automation               # test-automation purpose/benefits: speed, regression safety, repeatability
topic::python::testing::tdd                      # test-driven development: red (failing test), green (minimal code to pass), refactor; benefits and costs
topic::python::testing::bdd                      # behavior-driven development: Given/When/Then scenarios, Gherkin feature files; behave, pytest-bdd
topic::python::testing::tox                      # tox: multi-env test matrix, tox.ini envlist, isolated virtualenvs
topic::python::testing::nox                      # nox: Python-configured sessions; imperative tox alternative
topic::python::testing::ci                       # CI: run suite in pipeline, coverage gates, JUnit-XML artifacts
topic::python::testing::page-object              # Page Object Model: encapsulate UI interaction for maintainable E2E
topic::python::testing::architecture             # test architecture: layering, test-data management, fixture strategy, flaky-test control
```

---

## unittest and Mocking

The stdlib `unittest` framework and `unittest.mock`. `mock::*` is distinct from `pytest::mocking` (monkeypatch,
pytest-mock).

```
topic::python::unittest::testcase              # unittest.TestCase subclassing; test_* methods; unittest.main()
topic::python::unittest::xunit                 # xUnit architecture: test case, suite, fixture, runner
topic::python::unittest::first                 # FIRST principles: Fast, Independent, Repeatable, Self-validating, Timely
topic::python::unittest::assertions            # assertEqual, assertTrue/False, assertIs, assertIn, assertIsNone; custom messages
topic::python::unittest::assertions-numeric    # assertAlmostEqual, assertGreater/Less and *Equal variants
topic::python::unittest::assert-raises         # assertRaises (call + context-manager forms), assertRaisesRegex, assertWarns
topic::python::unittest::setup-teardown        # setUp / tearDown per-test method-level fixtures
topic::python::unittest::class-module-fixtures # setUpClass/tearDownClass, setUpModule/tearDownModule
topic::python::unittest::addcleanup            # addCleanup() / doCleanups(); cleanup stack vs tearDown ordering
topic::python::unittest::skipping              # @skip, @skipIf, @skipUnless, @expectedFailure
topic::python::unittest::subtests              # subTest() context manager: parameterized assertions in one method
topic::python::unittest::parameterized         # data-driven tests via loop + subTest (see pytest::parametrize)
topic::python::unittest::suite                 # TestSuite, TestLoader.loadTestsFromTestCase, addTest
topic::python::unittest::runner                # TextTestRunner, TestResult, verbosity; running programmatically
topic::python::unittest::discovery             # test discovery: python -m unittest discover (-s, -p); tests/ folder apart from production code; test_<module>.py naming
topic::python::unittest::cli                   # python -m unittest by module/class/method; -k pattern selection; selective runs
topic::python::unittest::as-docs               # unit tests as living documentation of expected behavior
topic::python::mock::basics                    # unittest.mock basics: replacing a dependency with a Mock to isolate the unit under test
topic::python::mock::mock                      # Mock: auto-created attributes, call recording, configuring behavior
topic::python::mock::magicmock                 # MagicMock: Mock plus dunder support; when it's required
topic::python::mock::return-value              # return_value: canned value returned when the mock is called
topic::python::mock::side-effect               # side_effect: raise, iterate a sequence, or delegate to a callable
topic::python::mock::patch                     # patch() as decorator/context manager; "patch where it's used" rule
topic::python::mock::patch-object              # patch.object, patch.dict, patch.multiple; stacking order
topic::python::mock::assert-called             # assert_called(_once)(_with) and assert_not_called
topic::python::mock::call-inspection           # call_args, call_args_list, call_count, mock_calls, called
topic::python::mock::spec                      # spec / spec_set / create_autospec: restrict mock API to the real object
topic::python::mock::special-mocks             # PropertyMock, AsyncMock: mocking properties and async callables
topic::python::mock::doubles-map               # test doubles: dummy, stub, spy, mock, fake; mapping Mock/MagicMock onto them
topic::python::mock::vs-monkeypatch            # unittest.mock.patch vs pytest monkeypatch / pytest-mock (see pytest::mocking)
```

---

## doctest

Executable docstring examples that double as documentation.

```
topic::python::doctest::basics        # >>> examples in docstrings executed as tests; keeps docs correct
topic::python::doctest::running       # doctest.testmod(), testfile(), python -m doctest -v
topic::python::doctest::directives    # +SKIP, +ELLIPSIS, +NORMALIZE_WHITESPACE, +IGNORE_EXCEPTION_DETAIL
topic::python::doctest::exceptions    # testing tracebacks: expected exception line matching
topic::python::doctest::limitations   # brittleness, output-format sensitivity; when to prefer unittest/pytest
```

---

## Data Analysis Foundations

`data::` holds domain-general concepts; library APIs are in the NumPy, pandas, and Visualization sections. ML
basics for analysts (train/test split, fitting, metrics) are the shared leaves in
[Machine Learning and AI](#machine-learning-and-ai) and [scikit-learn](#scikit-learn).

```
topic::python::data::what-is-data                # data vs information vs knowledge; raw → insight
topic::python::data::data-types                  # quantitative vs qualitative; nominal/ordinal/interval/ratio
topic::python::data::structure-levels            # structured, semi-structured, unstructured data
topic::python::data::sources                     # APIs, databases, IoT, surveys, logs, web pages
topic::python::data::collection-methods          # surveys, interviews, observation, web scraping
topic::python::data::sampling                    # representative sampling and sampling bias
topic::python::data::formats                     # CSV, JSON, XML, Excel, TXT file formats
topic::python::data::storage                     # data lakes, warehouses, relational/cloud DBs, metadata
topic::python::data::lifecycle                   # collection→storage→processing→analysis→archiving→deletion
topic::python::data::analytics-types             # descriptive, diagnostic, predictive, prescriptive
topic::python::data::analysis-vs-science         # data analysis vs analytics vs data science; roles
topic::python::data::ecosystem                   # Python data stack and when to use each: NumPy, pandas, matplotlib, seaborn, SciPy, statsmodels, scikit-learn, Jupyter
topic::python::data::workflow                    # end-to-end analytics workflow steps
topic::python::data::ethics                      # transparency, consent, privacy, fairness, accountability
topic::python::data::legal                       # GDPR, HIPAA, CCPA compliance frameworks
topic::python::data::anonymization               # anonymization and encryption techniques
topic::python::data::cleaning::missing-values    # detect and handle null/missing values
topic::python::data::cleaning::missingness-types # MCAR, MAR, MNAR mechanisms
topic::python::data::cleaning::imputation        # mean/median/mode and model-based imputation
topic::python::data::cleaning::duplicates        # detect and remove duplicate records
topic::python::data::cleaning::outliers          # detect/handle outliers (IQR, z-score, rules)
topic::python::data::cleaning::type-conversion   # int/float/str/bool casting and coercion
topic::python::data::cleaning::string-cleaning   # strip/lower/upper/replace/title, chaining
topic::python::data::cleaning::datetime-parsing  # strptime/strftime parsing and formatting
topic::python::data::cleaning::normalization     # min-max normalization/scaling
topic::python::data::cleaning::standardization   # z-score standardization; format standardizing
topic::python::data::cleaning::validation        # type/range/cross-field validation rules
topic::python::data::encoding                    # one-hot/label/ordinal encoding of categoricals
topic::python::data::binning                     # discretization/binning of continuous variables
topic::python::data::integration                 # aggregate/integrate data from multiple sources
topic::python::data::eda                         # exploratory data analysis workflow and goals
topic::python::data::profiling                   # summarize distributions, uniques, frequencies, trends
topic::python::jupyter::notebooks                # notebook cells, execution model, kernels
topic::python::jupyter::magics                   # magic commands and inline plotting
topic::python::jupyter::workflow                 # reproducible EDA workflow in notebooks
```

---

## NumPy

`ndarray` feature matrices also underpin the AI sections.

```
topic::python::numpy::ndarray         # array creation: array(), zeros, ones, full
topic::python::numpy::vs-list         # list vs ndarray vs Series/DataFrame: homogeneous dtype, contiguous memory, vectorized speed, labeled index; to_numpy(), tolist()
topic::python::numpy::dtypes          # numeric dtypes and type casting
topic::python::numpy::arange-linspace # arange() and linspace() sequence generation
topic::python::numpy::indexing        # indexing, slicing, boolean/fancy indexing
topic::python::numpy::reshape         # reshape, ravel, transpose, axis semantics
topic::python::numpy::broadcasting    # broadcasting rules for element-wise ops
topic::python::numpy::vectorization   # vectorized arithmetic vs Python loops
topic::python::numpy::aggregations    # mean/median/std/sum/min/max along axes
topic::python::numpy::unique-sort     # unique(), sort() for EDA
topic::python::numpy::corrcoef        # corrcoef() correlation matrix
topic::python::numpy::linalg          # dot product, matrix multiply, linalg basics
topic::python::numpy::random          # random number generation and sampling
```

---

## pandas

`pandas::index::*` uses a third level.

```
topic::python::pandas::series           # Series creation, index, vectorized ops
topic::python::pandas::dataframe        # DataFrame creation and structure
topic::python::pandas::dtypes           # column dtypes, astype, categoricals
topic::python::pandas::inspect          # head/tail/info/describe/shape
topic::python::pandas::index::loc       # label-based selection with .loc
topic::python::pandas::index::iloc      # position-based selection with .iloc
topic::python::pandas::index::slicing   # row/column slicing, at/iat
topic::python::pandas::index::boolean   # boolean masks / conditional selection
topic::python::pandas::index::set-reset # set_index/reset_index, MultiIndex basics
topic::python::pandas::filtering        # filter/query rows by condition
topic::python::pandas::sorting          # sort_values / sort_index
topic::python::pandas::missing          # isna/fillna/dropna missing-data handling
topic::python::pandas::apply-map        # apply/map/applymap transforms
topic::python::pandas::string-methods   # .str accessor vectorized string ops
topic::python::pandas::datetime         # to_datetime, .dt accessor
topic::python::pandas::groupby          # groupby split-apply-combine aggregation
topic::python::pandas::pivot            # pivot_table / pivot summarization; pd.crosstab() frequency tables
topic::python::pandas::reshape          # wide vs long format; melt, pivot, stack/unstack reshaping
topic::python::pandas::merge            # merge/join on keys
topic::python::pandas::concat           # concat combining frames
topic::python::pandas::io-csv           # read_csv / to_csv
topic::python::pandas::io-excel-json    # read_excel/read_json and exports
topic::python::pandas::io-sql           # read_sql / to_sql database IO
topic::python::pandas::timeseries       # datetime index, resample, rolling windows
topic::python::pandas::performance      # chunking, dtype downcasting, scaling to large data
```

---

## Visualization

Chart literacy plus matplotlib and seaborn coding; `viz::matplotlib::*` and `viz::seaborn::*` use a third level.

```
topic::python::viz::principles                # chart types (bar/line/pie/scatter), when to use
topic::python::viz::interpretation            # read trends/comparisons; spot misleading charts
topic::python::viz::chart-selection           # match chart type to data and goal
topic::python::viz::storytelling              # narrative: intro, insight, conclusion
topic::python::viz::reporting                 # concise reports; audience-tailored delivery
topic::python::viz::presentation              # presenting insights: one message per slide, labeled charts, no clutter, colorblind-safe palette, answering with evidence
topic::python::viz::matplotlib::pyplot        # pyplot interface and basic plotting
topic::python::viz::matplotlib::figure-axes   # figure/axes object model, subplots
topic::python::viz::matplotlib::line-scatter  # line and scatter plots
topic::python::viz::matplotlib::bar-hist      # bar charts and histograms
topic::python::viz::matplotlib::boxplot       # boxplots for distribution/outliers
topic::python::viz::matplotlib::customization # titles, labels, legends (loc, fontsize), colors, ticks; annotate() and text()
topic::python::viz::matplotlib::save-export   # savefig, formats, dpi
topic::python::viz::seaborn::distribution     # histplot/kdeplot distribution plots
topic::python::viz::seaborn::relational       # scatterplot/lineplot relationships
topic::python::viz::seaborn::categorical      # boxplot/barplot/countplot
topic::python::viz::seaborn::heatmap          # correlation heatmaps
topic::python::viz::seaborn::styling          # themes, palettes, aesthetics
```

---

## Statistics

`stats::` is theory; SciPy and statsmodels hold the library leaves, and scikit-learn implementations are in
[scikit-learn](#scikit-learn).

```
topic::python::stats::central-tendency      # mean, median, mode
topic::python::stats::dispersion            # variance, std dev, range, IQR
topic::python::stats::quantiles             # percentiles, quartiles, five-number summary
topic::python::stats::distributions         # normal/Gaussian, uniform; skew/shape
topic::python::stats::correlation           # Pearson r, covariance, correlation matrix
topic::python::stats::sampling-distribution # sampling distributions and standard error
topic::python::stats::bootstrapping         # bootstrap resampling for estimates: numpy.random.choice(replace=True) loop, scipy.stats.bootstrap, percentile CI
topic::python::stats::confidence-intervals  # confidence interval interpretation
topic::python::stats::hypothesis-testing    # null/alt hypotheses, p-value, significance
topic::python::stats::t-tests               # t-tests and chi-square basics
topic::python::stats::linear-regression     # linear regression theory, assumptions, coefficients
topic::python::stats::logistic-regression   # logistic regression concepts and use cases
topic::python::stats::model-fit             # R², residuals, model-fit interpretation
topic::python::scipy::stats                 # scipy.stats distributions and statistical tests
topic::python::scipy::optimize              # curve fitting / optimization basics
topic::python::scipy::interpolate           # interpolation utilities
topic::python::statsmodels::ols             # OLS regression and summary output
topic::python::statsmodels::logit           # logistic regression (Logit) models
topic::python::statsmodels::diagnostics     # residual/model diagnostics and tests
```

---

## Machine Learning and AI

The canonical ML home, shared with the data sections. Data cleaning and encoding leaves live under `data::`.

```
topic::python::ai::definition                     # AI, agent, environment, inference
topic::python::ai::components                     # components of an AI system: data, algorithm, model; input, processing, output flow
topic::python::ai::narrow-vs-general              # weak/narrow vs strong/general AI
topic::python::ai::subfields                      # ML, DL, NLP, CV, robotics map
topic::python::ai::ai-vs-ml-vs-dl                 # nesting AI ⊃ ML ⊃ DL
topic::python::ai::applications                   # search, recsys, assistants, navigation
topic::python::ai::capabilities-limits            # classification/prediction vs hallucination
topic::python::ai::learning-from-data             # training vs inference, features/labels
topic::python::ai::feedback-loops                 # feedback loops: outputs and user feedback re-enter training data; retraining; self-reinforcing bias
topic::python::ai::ml::supervised                 # labeled data, classification & regression
topic::python::ai::ml::unsupervised               # unlabeled, clustering & dim-reduction
topic::python::ai::ml::reinforcement              # agent, reward, environment
topic::python::ai::ml::workflow                   # collect→clean→train→evaluate→infer lifecycle
topic::python::ai::ml::deployment                 # deploying a model: serve inference from a trained model in an app or API; train once, predict many
topic::python::ai::ml::train-test-split           # hold-out train/validation/test partition; stratify=; data leakage
topic::python::ai::ml::overfitting                # memorizing noise, poor generalization
topic::python::ai::ml::underfitting               # model too simple, high error
topic::python::ai::ml::algorithm-families         # linear/trees/kNN/clustering/naive-bayes map
topic::python::ai::ml::from-scratch               # rule-based & kNN-style classifiers in pure Python
topic::python::ai::data-prep::feature-scaling     # standardization (z-score) vs min-max for models
topic::python::ai::data-prep::feature-selection   # choosing relevant features
topic::python::ai::data-prep::feature-extraction  # deriving new features vs selection
topic::python::ai::data-prep::feature-engineering # constructing/transforming features (see data::encoding, data::binning)
topic::python::ai::data-prep::imbalanced-data     # resampling, class weights
topic::python::ai::data-prep::distance-metrics    # Euclidean, Manhattan, cosine similarity
topic::python::ai::data-prep::vectors             # number lists as feature vectors
topic::python::ai::data-prep::data-quality        # data quality for AI: noise, gaps, duplicates, label errors, too small or low-diversity sets; garbage in, garbage out
topic::python::ai::eval::accuracy                 # correct / total predictions
topic::python::ai::eval::precision                # TP / (TP+FP)
topic::python::ai::eval::recall                   # TP / (TP+FN), sensitivity
topic::python::ai::eval::f1-score                 # harmonic mean of precision & recall
topic::python::ai::eval::confusion-matrix         # TP/FP/FN/TN table
topic::python::ai::eval::false-positive-negative  # error types, cost trade-offs
topic::python::ai::eval::roc-auc                  # ROC curve and AUC
topic::python::ai::eval::regression-metrics       # MSE, MAE, RMSE
topic::python::ai::eval::r2                       # coefficient of determination
topic::python::ai::eval::bias-variance            # bias-variance tradeoff
topic::python::ai::eval::over-under-diagnosis     # train vs val gap, learning curves
```

---

## scikit-learn

```
topic::python::sklearn::estimator-api                     # fit/predict/transform/score contract
topic::python::sklearn::fit-predict                       # training vs inference calls
topic::python::sklearn::transformers                      # transform / fit_transform preprocessing
topic::python::sklearn::preprocessing                     # StandardScaler, OneHotEncoder
topic::python::sklearn::pipeline                          # chain transformers + estimator
topic::python::sklearn::column-transformer                # per-column preprocessing
topic::python::sklearn::regression::linear                # LinearRegression / OLS
topic::python::sklearn::regression::logistic              # LogisticRegression (classifier)
topic::python::sklearn::regression::regularised           # Ridge / Lasso
topic::python::sklearn::classification::knn               # KNeighborsClassifier
topic::python::sklearn::classification::svm               # SVC, kernels, margins
topic::python::sklearn::classification::decision-tree     # DecisionTreeClassifier
topic::python::sklearn::classification::random-forest     # bagging ensemble
topic::python::sklearn::classification::naive-bayes       # Gaussian / Multinomial NB
topic::python::sklearn::clustering::k-means               # KMeans, inertia, choosing k
topic::python::sklearn::clustering::hierarchical          # agglomerative, dendrogram
topic::python::sklearn::clustering::dbscan                # density-based, eps/min_samples
topic::python::sklearn::dim-reduction::pca                # principal component analysis
topic::python::sklearn::model-selection::train-test-split # train_test_split helper
topic::python::sklearn::model-selection::cross-validation # k-fold CV
topic::python::sklearn::model-selection::grid-search      # GridSearchCV tuning
topic::python::sklearn::model-selection::hyperparameters  # params vs hyperparameters
```

---

## Neural Networks and Deep Learning

Concepts plus framework intros. Keras/TensorFlow has no sibling file, so `nn::keras-tensorflow` is its home.

```
topic::python::nn::perceptron           # single neuron: weighted sum + activation
topic::python::nn::neuron               # weights, bias, weighted sum
topic::python::nn::layers               # input/hidden/output, dense layers
topic::python::nn::activation-functions # relu, sigmoid, tanh, softmax
topic::python::nn::feedforward          # forward signal propagation
topic::python::nn::backpropagation      # weight update to reduce error
topic::python::nn::gradient-descent     # optimization, learning rate
topic::python::nn::loss-functions       # MSE, cross-entropy
topic::python::nn::shallow-vs-deep      # network depth distinction
topic::python::nn::ml-vs-dl             # classical ML vs DL, data/compute cost
topic::python::nn::training-loop        # epochs, batches, iterations
topic::python::nn::keras-tensorflow     # Keras Sequential intro
topic::python::nn::pytorch-intro        # tensors, nn.Module, loop (see ai.md)
topic::python::nn::pretrained-models    # inference without training from scratch
topic::python::nn::transfer-learning    # reuse pre-trained models (see ai.md)
```

---

## AI Subfields

NLP, computer vision, and generative AI at concept level.

```
topic::python::ai::nlp::tokenization         # splitting text into tokens/sequences
topic::python::ai::nlp::embeddings           # vector text representation (see ai.md)
topic::python::ai::nlp::tasks                # sentiment, translation, summarization
topic::python::ai::nlp::context              # context influences language output
topic::python::ai::nlp::rule-vs-ml           # rule-based vs learned approaches
topic::python::ai::nlp::transformers         # attention/transformer (see ai.md)
topic::python::ai::cv::image-arrays          # pixels & color channels as arrays
topic::python::ai::cv::tasks                 # classification, detection, segmentation
topic::python::ai::cv::cnn                   # convolution basics (see ai.md)
topic::python::ai::cv::applications          # face recognition, OCR, autonomous
topic::python::ai::genai::concept            # generative vs predictive/classical models
topic::python::ai::genai::llm                # next-token prediction, context window
topic::python::ai::genai::modalities         # text/image/audio/code generation
topic::python::ai::genai::prompt-engineering # context→task prompts, refinement
topic::python::ai::genai::prompt-injection   # unsafe prompts, safety handling
topic::python::ai::genai::hallucination      # fabricated output, verification need
topic::python::ai::genai::rag                # retrieval-augmented (see ai.md, langchain.md)
topic::python::ai::genai::agents             # tool-using agents (see ai.md, langgraph.md)
```

---

## Responsible AI and Projects

Ethics, safety, and the AI project lifecycle.

```
topic::python::ai::responsible::bias              # data/algorithmic bias, discrimination
topic::python::ai::responsible::fairness          # unfair outcomes, harmful stereotypes
topic::python::ai::responsible::privacy           # data collection, use, storage
topic::python::ai::responsible::safety-security   # sensitive data, misuse prevention, escalation
topic::python::ai::responsible::explainability    # transparency & interpretability
topic::python::ai::responsible::accountability    # responsibility & oversight
topic::python::ai::responsible::human-in-the-loop # human oversight & verification
topic::python::ai::responsible::ethics            # ethical principles overview
topic::python::ai::responsible::social-impact     # jobs, reskilling, digital divide
topic::python::ai::responsible::critical-thinking # verify outputs, detect errors/contradictions
topic::python::ai::project::feasibility           # AI-suitable vs traditional/human-judgment problems
topic::python::ai::project::requirements          # AI project requirements: problem definition, objectives, data availability, stakeholders, success metrics
topic::python::ai::project::cost                  # compute, API limits, budgeting, cost-benefit
topic::python::ai::project::lifecycle             # gather→prep→implement→evaluate→iterate
topic::python::ai::project::collaboration         # roles, version control, code review, reproducibility
topic::python::ai::project::communication         # reporting, audience adaptation
```

---

## Security Fundamentals

Conceptual security knowledge: principles, threats, compliance, systems, access control, and cloud.

```
topic::python::sec::fundamentals::cia-triad          # confidentiality, integrity, availability — three core pillars
topic::python::sec::fundamentals::authenticity       # authenticity: proof data/identity is genuine, extends CIA
topic::python::sec::fundamentals::accountability     # accountability: actions traceable to an actor (non-repudiation)
topic::python::sec::fundamentals::security-usability # security-vs-usability trade-off
topic::python::sec::fundamentals::least-privilege    # grant minimum permissions needed, always
topic::python::sec::fundamentals::defence-in-depth   # layered defense: multiple independent controls
topic::python::sec::fundamentals::limited-trust      # limited/zero-trust model reduces insider threat
topic::python::sec::fundamentals::attack-surface     # attack surface: minimize exposed entry points
topic::python::sec::fundamentals::threat-modeling    # threat modeling (e.g. STRIDE) before implementation
topic::python::sec::fundamentals::risk               # risk = likelihood x impact; classify threats and risks
topic::python::sec::fundamentals::continuous-process # security is a continuous process, not one-off
topic::python::sec::fundamentals::env-isolation      # isolate production from testing environments
topic::python::sec::threats::malware-virus           # virus: self-replicating code attached to host files
topic::python::sec::threats::malware-worm            # worm: self-propagating malware, no host needed
topic::python::sec::threats::malware-trojan          # trojan: malicious code disguised as legitimate
topic::python::sec::threats::malware-ransomware      # ransomware: encrypts data, demands payment
topic::python::sec::threats::malware-spyware         # spyware: covertly collects user data
topic::python::sec::threats::phishing                # phishing & social engineering: trick users into disclosure
topic::python::sec::threats::dos-ddos                # DoS/DDoS: overwhelm a service to force unavailability
topic::python::sec::threats::threat-actors           # threat-actor motivations: financial, disruption, espionage
topic::python::sec::threats::data-loss               # consequences of data loss/theft (PII, IP, reputation)
topic::python::sec::threats::data-manipulation       # unauthorized data modification: operational/safety impact
topic::python::sec::threats::system-unavailability   # downtime losses: revenue, safety, reputation
topic::python::sec::compliance::gdpr                 # GDPR: EU data protection, breach-reporting duties
topic::python::sec::compliance::ccpa                 # CCPA: California consumer privacy
topic::python::sec::compliance::hipaa                # HIPAA: US healthcare data protection
topic::python::sec::compliance::breach-reporting     # breach-notification obligations and timelines
topic::python::sec::compliance::nda-trade-secret     # NDAs, trade secrets, contractual confidentiality
topic::python::sec::compliance::incident-response    # IRT roles, escalation chains, incident documentation
topic::python::sec::compliance::reporting-comms      # communicate to technical vs non-technical audiences
topic::python::sec::systems::hardening               # system hardening: remove services, patch, secure config
topic::python::sec::systems::patching                # patch management: unpatched systems are vulnerable
topic::python::sec::systems::firewall                # firewall: block unauthorized network access
topic::python::sec::systems::ids                     # IDS: detect/alert on suspicious activity
topic::python::sec::systems::ips                     # IPS: actively block detected threats
topic::python::sec::systems::vpn                     # VPN: secure remote/encrypted communication
topic::python::sec::systems::ports-protocols         # common ports/protocols: HTTP, HTTPS, SSH, FTP
topic::python::sec::systems::open-ports              # open-port exposure; disable unused services
topic::python::sec::systems::segmentation            # network segmentation and isolation
topic::python::sec::systems::anonymization           # data anonymization for logs/internet use
topic::python::sec::systems::device-restrictions     # approved-device restrictions, endpoint control
topic::python::sec::authn::authn-vs-authz            # authentication (who you are) vs authorization (what you can do)
topic::python::sec::authn::password-policy           # password policy: complexity, expiry, history
topic::python::sec::authn::mfa                       # MFA: SMS, authenticator apps, hardware tokens
topic::python::sec::authn::access-control            # access-control models, least-privilege grants (see oauth2.md)
topic::python::sec::authn::password-storage          # store passwords as salted hashes, never plaintext
topic::python::sec::cloud::misconfiguration          # misconfigured storage buckets, public exposure
topic::python::sec::cloud::shared-responsibility     # cloud shared-responsibility model
topic::python::sec::cloud::saas-best-practices       # SaaS security best practices
topic::python::sec::cloud::remote-hardening          # remote-worker device hardening, VPN use
```

---

## Secure Coding and Vulnerabilities

Python vulnerability classes and countermeasures (`sec::vuln::injection::*` uses a fourth level). Web-context
XSS, CSRF, and SQLi also appear under `web::security::*`.

```
topic::python::sec::vuln::injection::sql          # SQL injection: untrusted input in query; use parameterized queries
topic::python::sec::vuln::injection::command      # OS command injection via shell=True; pass arg lists
topic::python::sec::vuln::injection::code         # code injection via eval/exec on untrusted input
topic::python::sec::vuln::injection::template     # server-side template injection (SSTI)
topic::python::sec::vuln::xss                     # cross-site scripting: escape HTML/JS output
topic::python::sec::vuln::csrf                    # cross-site request forgery: anti-CSRF tokens
topic::python::sec::vuln::path-traversal          # path traversal: sanitize/normalize file paths
topic::python::sec::vuln::ssrf                    # SSRF: server fetches attacker-controlled URL
topic::python::sec::vuln::deserialization         # insecure deserialization: pickle/yaml RCE
topic::python::sec::vuln::insecure-randomness     # insecure randomness: random vs secrets for tokens
topic::python::sec::vuln::hardcoded-secrets       # hardcoded secrets/credentials in source
topic::python::sec::vuln::info-disclosure         # info leakage: tracebacks/system paths shown to users
topic::python::sec::vuln::owasp-top10             # OWASP Top 10 overview
topic::python::sec::coding::input-validation      # validate & sanitize all external input (allowlist)
topic::python::sec::coding::output-encoding       # output encoding/escaping for HTML, XML, JSON
topic::python::sec::coding::parameterized-queries # parameterized SQL queries / ORM binding
topic::python::sec::coding::safe-subprocess       # subprocess: arg list, avoid shell=True
topic::python::sec::coding::avoid-eval-exec       # avoid eval/exec/compile on untrusted data
topic::python::sec::coding::safe-deserialization  # avoid pickle; use json / yaml.safe_load
topic::python::sec::coding::path-sanitization     # sanitize paths; pathlib/os.path normalize
topic::python::sec::coding::exception-handling    # secure exception handling; hide tracebacks
topic::python::sec::coding::integer-issues        # integer overflow / type-confusion pitfalls
topic::python::sec::coding::format-string         # format-string / f-string injection with user input
topic::python::sec::coding::env-secrets           # read secrets from env vars, not source
topic::python::sec::coding::no-secrets-in-vcs     # never commit secrets to version control
```

---

## Cryptography

Cryptography as used from Python: `hashlib`, `hmac`, `secrets`, `ssl`, and `cryptography` (`sec::crypto::*` uses a
fourth level).

```
topic::python::sec::crypto::hashing::hashlib          # hashlib: SHA-256+ for integrity/checksums
topic::python::sec::crypto::hashing::md5-weak         # MD4/MD5 insecure: collision vulnerabilities
topic::python::sec::crypto::hashing::hmac             # hmac: keyed hash for message authentication; hmac.compare_digest() against timing attacks
topic::python::sec::crypto::hashing::checksum-verify  # verify downloads against published checksums
topic::python::sec::crypto::passwords::bcrypt         # bcrypt: adaptive password hashing
topic::python::sec::crypto::passwords::argon2         # argon2: memory-hard password hashing (PHC winner)
topic::python::sec::crypto::passwords::scrypt         # scrypt: memory-hard KDF
topic::python::sec::crypto::passwords::pbkdf2         # PBKDF2 via hashlib.pbkdf2_hmac; salt+iterations
topic::python::sec::crypto::passwords::salting        # salting/peppering to defeat rainbow tables
topic::python::sec::crypto::symmetric::fernet         # cryptography Fernet: authenticated symmetric encryption
topic::python::sec::crypto::symmetric::aes            # AES-GCM via cryptography (pyca)
topic::python::sec::crypto::asymmetric::rsa           # RSA encrypt/sign via cryptography
topic::python::sec::crypto::asymmetric::ecc           # elliptic-curve keys (Ed25519/ECDSA)
topic::python::sec::crypto::keys::generation          # key generation: Fernet.generate_key / os.urandom
topic::python::sec::crypto::keys::management          # key management, storage, rotation
topic::python::sec::crypto::random::secrets-module    # secrets module: cryptographically strong tokens
topic::python::sec::crypto::random::random-vs-secrets # random is NOT secure; use secrets/os.urandom
topic::python::sec::crypto::tls::ssl-module           # ssl module: TLS context, cert verification
topic::python::sec::crypto::tls::cert-validation      # check SSL/TLS cert validity & expiry (ssl+socket)
topic::python::sec::crypto::tls::requests-verify      # requests: keep verify=True; validate certs
```

---

## Security Operations and Automation

Using Python for security work: assessment, monitoring, hardening, reporting. Every `sec::offensive::*` tag is
scoped strictly to authorized, written-permission, educational or defensive testing.

```
topic::python::sec::offensive::authorized-testing # written authorization required before any testing
topic::python::sec::offensive::port-scan-socket   # port scanning with the socket library
topic::python::sec::offensive::port-scan-nmap     # python-nmap for service/port discovery
topic::python::sec::offensive::banner-grabbing    # banner grabbing to identify software versions
topic::python::sec::offensive::whois              # WHOIS domain-registration lookups
topic::python::sec::offensive::weak-passwords     # detect weak/default passwords in a test env
topic::python::sec::offensive::outdated-software  # identify outdated/vulnerable software versions
topic::python::sec::offensive::scapy              # scapy: craft/sniff packets (authorized)
topic::python::sec::offensive::requests-probing   # requests-based web probing/fuzzing (authorized)
topic::python::sec::offensive::password-cracking  # password/hash cracking basics (authorized/educational)
topic::python::sec::defensive::psutil-processes   # psutil: list processes & resource usage
topic::python::sec::defensive::anomaly-detection  # spot unusual CPU/memory/network patterns
topic::python::sec::defensive::firewall-check     # verify firewall service is running
topic::python::sec::defensive::update-check       # check for pending system updates/patches
topic::python::sec::defensive::av-scan-subprocess # run antivirus scans via subprocess
topic::python::sec::defensive::service-restart    # auto-restart stopped services
topic::python::sec::defensive::admin-notify       # notify admins via email/messaging APIs
topic::python::sec::defensive::log-management     # log archiving, cleanup, rotation
topic::python::sec::defensive::event-correlation  # correlate firewall/server/auth logs for patterns
topic::python::sec::defensive::file-integrity     # file-integrity monitoring via hashing
topic::python::sec::automation::backups           # automate & validate backups and recovery
topic::python::sec::automation::task-chaining     # chain security tasks (scan, backup, report)
topic::python::sec::reporting::csv-json-pdf       # export findings to CSV/JSON/PDF
topic::python::sec::reporting::report-content     # include timestamps, IPs, threat types, recommendations
topic::python::sec::documents::pdf-pypdf2         # PyPDF2: password-protect/encrypt & extract PDF text
topic::python::sec::documents::docx-sanitize      # python-docx: strip metadata/hidden comments in Word
topic::python::sec::documents::xlsx-sanitize      # openpyxl: remove hidden sheets/sensitive formulas
topic::python::sec::documents::macro-validation   # detect embedded malicious macros/scripts
topic::python::sec::documents::secure-transfer    # paramiko SSH/SFTP for secure file transfer
topic::python::sec::analysis::pylint-flake8       # pylint/flake8: find insecure/inefficient code (see tooling::linting)
topic::python::sec::analysis::bandit              # bandit: Python security-focused SAST
topic::python::sec::analysis::pip-audit           # pip-audit: scan deps for known CVEs
topic::python::sec::analysis::safety              # safety: dependency vulnerability scanning
topic::python::sec::analysis::sbom                # SBOM & software-supply-chain risk awareness
topic::python::sec::secrets::env-vars             # store secrets in environment variables
topic::python::sec::secrets::dotenv               # .env files kept out of version control
topic::python::sec::secrets::vault                # centralized secret vaults (e.g. HashiCorp Vault)
topic::python::sec::secrets::rotation             # secret rotation & least-exposure practices
```

---

## Automation Foundations and CLI

The scripting mindset, command-line execution, and run-time logging. `logging::*` is the automation-framed view
of `io::logging`.

```
topic::python::automation::what-to-automate     # identify repetitive, rule-based tasks worth automating
topic::python::automation::what-not-to-automate # creative/judgment tasks unsuitable for automation
topic::python::automation::benefits             # consistency, accuracy, speed, scalability
topic::python::automation::limitations          # setup cost, script errors, dependencies, maintenance
topic::python::automation::levels               # scripting vs process-automation vs orchestration
topic::python::automation::roi                  # ROI metrics: time saved, error/cost reduction
topic::python::automation::python-fit           # why Python: readability, stdlib, cross-platform, ecosystem
topic::python::automation::exit-codes           # sys.exit/return codes signal success/failure to callers
topic::python::automation::idempotency          # safe re-runs yield same result regardless of count
topic::python::automation::dry-run              # --dry-run preview before destructive operations
topic::python::automation::error-strategy       # fail-loud, retry, rollback patterns in scripts
topic::python::automation::privacy              # sensitive data in automation: temp-file exposure, os.chmod 0o600, tempfile.mkstemp(), secure deletion, privacy by design
topic::python::cli::run-script                  # execute `python script.py`, cross-directory runs, common errors
topic::python::cli::sys-argv                    # read positional args via sys.argv
topic::python::cli::shebang                     # #!/usr/bin/env python3 + chmod +x for direct execution
topic::python::cli::redirection                 # stdout >, stderr 2>, combined 2>&1 / &> redirection for logs
topic::python::cli::env-vars                    # read/set env vars via os.environ (PATH, HOME, USERNAME)
topic::python::cli::venv                        # virtual environments for dependency isolation/portability
topic::python::cli::argparse                    # declarative arg parsing: flags, options, subcommands, help
topic::python::cli::exit-status                 # emit proper exit codes for shell chaining/CI
topic::python::subprocess::run-command          # subprocess.run: capture output & return code
topic::python::subprocess::pipelines            # chain commands / pipe stdout→stdin via Popen
topic::python::subprocess::streaming            # stream live output from long-running commands
topic::python::subprocess::shell-safety         # avoid shell=True injection; pass arg lists
topic::python::subprocess::remote-exec          # run commands on remote hosts (see infra::paramiko-ssh)
topic::python::logging::why-logging             # logging vs print; debug/monitor/audit role
topic::python::logging::basicconfig             # logging.basicConfig: console & file output
topic::python::logging::levels                  # DEBUG/INFO/WARNING/ERROR/CRITICAL usage
topic::python::logging::formatting              # timestamps, level, message via Formatter
topic::python::logging::file-ops-logging        # log file read/write events & processed counts
topic::python::logging::monitoring              # record start/end times, tracked items, errors
topic::python::logging::debug-workflow          # read logs to diagnose failed backups/timeouts
topic::python::logging::sensitive-data          # keep secrets/PII out of log output
topic::python::logging::rotation                # RotatingFileHandler/TimedRotating for long runs
topic::python::logging::hierarchy               # logger hierarchy: dotted names, getLogger(__name__), root logger, propagate, NullHandler in libraries
topic::python::logging::structured              # structured logging: JSON events, structlog bind() context and JSONRenderer, contextvars, exc_info
topic::python::logging::performance             # logging cost: lazy %-style args vs f-strings, isEnabledFor(); QueueHandler/QueueListener for blocking handlers
```

---

## Filesystem, Data, and Document Automation

Bulk file operations and Office/PDF documents. CSV and JSON reuse `io::csv` and `io::json`.

```
topic::python::filesystem::list-scan        # os.listdir/os.walk/os.path.exists to scan trees
topic::python::filesystem::create-delete    # mkdir/makedirs and remove dirs programmatically
topic::python::filesystem::shutil-copy-move # shutil.copy/move/rename to organize files
topic::python::filesystem::file-errors      # try/except for missing files & permission issues
topic::python::filesystem::robust-input     # empty or corrupt input files: os.path.getsize() == 0, catch json.JSONDecodeError, csv.Error, UnicodeDecodeError; log and continue
topic::python::filesystem::overwrite-guard  # guarding against overwrite and delete: exists() check, open(p, "x"), timestamped or versioned names, confirm before delete
topic::python::filesystem::backup-script    # timestamped backup + rotation patterns
topic::python::filesystem::pathlib-bulk     # pathlib Path globbing & bulk transforms
topic::python::filesystem::glob             # glob wildcard patterns to select files
topic::python::filesystem::bulk-rename      # batch-rename files by pattern/counter
topic::python::filesystem::archiving-zip    # zipfile: create/extract .zip archives
topic::python::filesystem::archiving-tar    # tarfile: create/extract .tar/.tar.gz
topic::python::filesystem::tempfile         # tempfile for safe scratch files/dirs
topic::python::filesystem::watching         # watchdog: react to filesystem events
topic::python::io::yaml                     # parse/emit YAML config with PyYAML (extends File I/O)
topic::python::io::toml                     # read TOML via tomllib; write via tomli-w (extends File I/O)
topic::python::automation::templating       # render text/report output via Jinja2 / string.Template
topic::python::openpyxl::read-cells         # read worksheet cells/ranges from .xlsx
topic::python::openpyxl::write-cells        # write values/formulas across multiple sheets
topic::python::openpyxl::styling            # fonts, fills, number formats, column widths
topic::python::openpyxl::charts             # embed native Excel charts
topic::python::xlsxwriter::write            # write-only .xlsx generation, fast/large output
topic::python::spreadsheet::csv-to-excel    # aggregate CSV data into workbooks
topic::python::pypdf::extract-text          # pull text/metadata from PDF files
topic::python::pypdf::merge-split           # merge, split, rotate PDF pages
topic::python::reportlab::generate-pdf      # build PDF reports/invoices programmatically
topic::python::docx::read-write             # python-docx read/generate Word documents
topic::python::documents::mail-merge        # fill doc templates with data rows
```

---

## Scraping, HTTP, and API Automation

Extracting data from the web and driving REST APIs. Client-side `requests::*` extends `net::rest-client`.

```
topic::python::scraping::scrape-vs-api     # raw HTML scraping vs structured API access
topic::python::scraping::ethics            # robots.txt, rate limits, captchas, consent
topic::python::scraping::bs4-find          # BeautifulSoup find/find_all to select elements
topic::python::scraping::bs4-extract       # extract text/attrs, loop over element sets
topic::python::scraping::bs4-css-selectors # select() with CSS selectors
topic::python::scraping::lxml-xpath        # lxml + XPath for fast/precise extraction
topic::python::scraping::pagination        # follow next-page links / crawl multi-page
topic::python::scraping::scrapy            # Scrapy spiders/pipelines for large crawls
topic::python::scraping::dynamic-js        # JS-rendered pages via Selenium/Playwright (see playwright.md)
topic::python::requests::get               # requests.get: inspect status & response (see net::rest-client)
topic::python::requests::json-response     # response.json() parse & extract values
topic::python::requests::error-handling    # raise_for_status, timeouts, retries
topic::python::requests::post-put          # send data with POST/PUT bodies
topic::python::requests::sessions          # Session for connection reuse & shared headers
topic::python::api::rest-basics            # REST methods, status codes, JSON payloads (see rest.md)
topic::python::api::public-vs-private      # keys, auth, rate limits distinguish APIs
topic::python::api::auth                   # API keys, Bearer tokens, OAuth2 flows
topic::python::api::pagination             # cursor/offset paging to fetch all results
topic::python::api::rate-limiting          # backoff/retry to respect rate limits
topic::python::api::webhooks               # receive/consume webhook callbacks
```

---

## Scheduling, Notifications, and Infrastructure

Unattended execution, alerting, reporting, and infrastructure automation. `automation::gui-*` is desktop GUI
automation, distinct from the tkinter `gui::*` leaves.

```
topic::python::scheduling::why-schedule     # why schedule: backups, cleanup, reports
topic::python::scheduling::schedule-lib     # `schedule` module + time.sleep loop
topic::python::scheduling::cron             # cron jobs for unattended execution
topic::python::scheduling::task-scheduler   # Windows Task Scheduler equivalents
topic::python::scheduling::system-vs-python # trade-offs: system vs in-process scheduling
topic::python::scheduling::apscheduler      # APScheduler persistent/cron-style jobs
topic::python::scheduling::task-queues      # Celery/RQ for distributed async jobs (see celery)
topic::python::scheduling::orchestration    # multi-step / DAG workflow orchestration
topic::python::email::smtplib-send          # SMTP connect & send plain-text alerts
topic::python::email::credentials           # secure SMTP/IMAP credential handling
topic::python::email::mime-attachments      # build MIME multipart messages with attachments
topic::python::email::imaplib-read          # imaplib: search/read inbox and process mail
topic::python::notifications::desktop       # plyer cross-platform desktop notifications
topic::python::notifications::chat-webhook  # Slack/Teams/Telegram webhook messages
topic::python::reporting::text-report       # summarize results to plain-text files
topic::python::reporting::html-report       # HTML reports: headings, tables, lists
topic::python::reporting::timestamped       # daily/weekly timestamped report files
topic::python::reporting::report-logging    # log report-generation success/failure
topic::python::infra::paramiko-ssh          # paramiko SSH exec & SFTP transfers
topic::python::infra::netmiko               # netmiko multi-vendor network-device CLI
topic::python::infra::fabric                # Fabric high-level remote task runner
topic::python::infra::ansible               # drive Ansible playbooks from Python
topic::python::infra::cloud-apis            # boto3/cloud SDKs to automate infra
topic::python::infra::api-infra             # requests to cloud REST APIs for provisioning
topic::python::automation::gui-input        # pyautogui click/type to drive desktop UIs
topic::python::automation::gui-locate       # screenshot + image-locate on screen
topic::python::automation::gui-safety       # failsafes/delays for unattended GUI bots
topic::python::config::env-config           # configure script behavior via env vars
topic::python::config::dotenv               # python-dotenv load .env files
topic::python::config::secrets              # keyring/secret stores; never hardcode creds
topic::python::packaging::pipx              # install/distribute CLI tools via pipx
topic::python::packaging::click-cli         # package a script as a CLI with click (see Other Libraries)
```

---

## Web Fundamentals and Servers

Framework-agnostic web fundamentals and the WSGI/ASGI server layer; Django and FastAPI have their own leaves
above.

```
topic::python::web::http-cycle          # request→handler→response cycle in a Python app (see http.md)
topic::python::web::methods             # GET/POST/PUT/PATCH/DELETE semantics as seen by view handlers
topic::python::web::status-codes        # returning 2xx/3xx/4xx/5xx from views (see http.md)
topic::python::web::headers             # reading/setting request & response headers; content negotiation
topic::python::web::cookies             # Set-Cookie; attributes HttpOnly/Secure/SameSite/Max-Age
topic::python::web::sessions            # server-side vs signed-cookie sessions; how state is kept
topic::python::web::statelessness       # HTTP is stateless; reconstructing state per request
topic::python::web::routing             # URL routing, path vs query params, route converters
topic::python::web::query-string        # parsing query strings & application/x-www-form-urlencoded bodies
topic::python::web::mime-types          # Content-Type, MIME types, charset, Accept
topic::python::web::redirects           # 301/302, Location header, POST-redirect-GET pattern
topic::python::server::wsgi             # WSGI/PEP 3333: app callable, environ, start_response
topic::python::server::asgi             # ASGI: async apps, scope/receive/send, lifespan
topic::python::server::asgi-middleware  # pure ASGI middleware wrapping (scope, receive, send): header changes, request-context propagation
topic::python::server::gunicorn         # gunicorn WSGI server: workers, threads, bind, app:app
topic::python::server::uvicorn          # uvicorn ASGI server: workers, --reload, behind proxy
topic::python::server::split            # app-server vs web-server (nginx) responsibility split
topic::python::server::dev-vs-prod      # werkzeug/Flask dev server vs production WSGI server
```

---

## Flask and Jinja2

`jinja::*` is also reused by `automation::templating`.

```
topic::python::flask::app             # Flask() object, __name__, WSGI callable, app.run()
topic::python::flask::routing         # @app.route, methods=, <converter:var>, url_for()
topic::python::flask::request         # request proxy: args, form, json, files, headers, cookies
topic::python::flask::response        # return str/tuple, make_response, Response, status codes
topic::python::flask::templates       # render_template(), render_template_string, context
topic::python::flask::config          # app.config, from_object/from_envvar, config classes
topic::python::flask::errors          # @errorhandler, abort(), custom error pages
topic::python::flask::static          # static folder, url_for('static'), send_from_directory
topic::python::flask::sessions        # session proxy, signed cookies, SECRET_KEY
topic::python::flask::flash           # flash()/get_flashed_messages(), message categories
topic::python::flask::context         # app/request context, g, current_app, context locals
topic::python::flask::blueprints      # Blueprint, url_prefix, modular app structure
topic::python::flask::app-factory     # create_app() factory, extension.init_app(app)
topic::python::flask::hooks           # before_request/after_request/teardown callbacks
topic::python::flask::cli             # flask run, FLASK_APP, custom click CLI commands
topic::python::jinja::syntax          # {{ expr }}, {% stmt %}, {# comment #}
topic::python::jinja::control         # if/elif/else, for loops, loop.* variable, tests
topic::python::jinja::filters         # built-in filters, chaining, custom filters
topic::python::jinja::inheritance     # extends, {% block %}, include, super()
topic::python::jinja::escaping        # autoescape, |safe, Markup, XSS-safe output
topic::python::jinja::macros          # {% macro %}, import, reusable snippets
topic::python::jinja::context         # context processors, globals injected into templates
topic::python::web::forms::wtforms    # WTForms: field types, validators, rendering
topic::python::web::forms::validation # server-side validation, custom validators, error display
topic::python::web::forms::uploads    # multipart/form-data, secure_filename, MAX_CONTENT_LENGTH
topic::python::flask::ext::wtf        # Flask-WTF: FlaskForm, validate_on_submit(), CSRF, hidden_tag()
topic::python::flask::ext::sqlalchemy # Flask-SQLAlchemy: db, models, query, paginate (see sqlalchemy)
topic::python::flask::ext::migrate    # Flask-Migrate (Alembic): db migrate/upgrade/downgrade
topic::python::flask::ext::login      # Flask-Login: UserMixin, login_user, @login_required, current_user
topic::python::flask::ext::cors       # Flask-CORS: cross-origin config for browser APIs
topic::python::flask::ext::restful    # Flask-RESTful / MethodView resources for REST endpoints
```

---

## Web APIs, Auth, Security, and Deployment

The production concerns of a Python web app, framework-agnostic under `web::*`.

```
topic::python::web::db::orm-patterns       # model layer, session-per-request (see sqlalchemy)
topic::python::web::db::migrations         # schema migrations in web apps (Alembic/Flask-Migrate)
topic::python::web::db::pooling            # connection pooling, session lifecycle, teardown_appcontext
topic::python::web::db::transactions       # commit/rollback per request, scoped_session
topic::python::web::auth::sessions         # session-cookie login state, server-side sessions
topic::python::web::auth::passwords        # password hashing (werkzeug/bcrypt/passlib), salting
topic::python::web::auth::jwt              # JWT bearer auth for APIs (see oauth2.md)
topic::python::web::auth::oauth            # OAuth2/OIDC social login (Authlib/flask-dance)
topic::python::web::auth::rbac             # roles/permissions, access control in views
topic::python::web::api::design            # resource modeling, REST conventions (see rest.md)
topic::python::web::api::serialization     # JSON in/out, marshmallow/pydantic
topic::python::web::api::versioning        # URL vs header API versioning strategies
topic::python::web::api::pagination        # limit/offset & cursor pagination, page metadata
topic::python::web::api::cors              # preflight, allowed origins/methods/headers
topic::python::web::api::errors            # error envelopes, problem+json, status mapping
topic::python::web::api::content-neg       # Accept negotiation, JSON vs form representations
topic::python::web::realtime::websockets   # Flask-SocketIO / ASGI websockets
topic::python::web::realtime::sse          # Server-Sent Events, EventSource, streamed responses
topic::python::web::realtime::long-poll    # long polling vs websockets trade-offs
topic::python::web::security::xss          # XSS via templates, autoescaping, output encoding
topic::python::web::security::csrf         # CSRF attacks & token defense in web forms
topic::python::web::security::sqli         # SQL injection; parameterized queries / ORM
topic::python::web::security::cookies      # secure cookie flags HttpOnly/Secure/SameSite
topic::python::web::security::https        # TLS/HTTPS, HSTS, TLS-terminating reverse proxy
topic::python::web::security::headers      # CSP, X-Frame-Options, X-Content-Type-Options
topic::python::web::security::secrets      # SECRET_KEY, env-based secrets, no secrets in VCS
topic::python::web::deploy::gunicorn-nginx # gunicorn behind nginx reverse proxy
topic::python::web::deploy::docker         # containerizing a Flask app (see docker.md)
topic::python::web::deploy::env-config     # 12-factor env config, python-dotenv
topic::python::web::deploy::static-files   # serving static/media via web server or CDN
topic::python::web::deploy::reverse-proxy  # ProxyFix, X-Forwarded-* header handling
topic::python::web::deploy::wsgi-servers   # gunicorn/uwsgi/waitress worker models
topic::python::web::testing::client        # Flask test_client(), simulating requests
topic::python::web::testing::fixtures      # app/client fixtures, test config (see pytest)
topic::python::web::testing::db            # test database, per-test transaction rollback
topic::python::web::testing::auth          # authenticated requests, login helpers in tests
topic::python::web::perf::caching          # response/view caching, Flask-Caching, Redis (see redis.md)
topic::python::web::perf::async-views      # async def views on ASGI, concurrency model
topic::python::web::perf::static-cache     # Cache-Control, ETags, static-asset caching
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Python

Most Python decks are overweight on `bloom::remember` (syntax facts, what a function returns) and underweight on
`bloom::apply` and `bloom::analyze`. For every subtopic, aim to have at least one card at each level:

| Level               | Example card type                                              |
|---------------------|----------------------------------------------------------------|
| `bloom::remember`   | What does `dict.setdefault(k, v)` return?                      |
| `bloom::understand` | Why does `list` use amortized O(1) append?                     |
| `bloom::apply`      | Write a decorator that retries a function N times on exception |
| `bloom::analyze`    | Given this queryset, how many SQL queries does it produce?     |
| `bloom::evaluate`   | When would you use `select_related` vs `prefetch_related`?     |

The Apply gap is especially common for stdlib, OOP dunder methods, and Django ORM — it's easy to know what
`itertools.groupby` does and hard to use it correctly under pressure. Each applied area has its own easy-to-skip
Apply/Analyze card: the pandas `groupby`/`merge` that produces a report, precision and recall from a confusion matrix,
the equivalence classes and boundary cases for a function, the injection in a snippet and its safe rewrite, an
idempotent rename-and-backup script, a request traced through routing → view → template → response.
