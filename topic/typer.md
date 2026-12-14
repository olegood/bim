# Typer Tag Taxonomy

Tag taxonomy for Typer — the Python CLI framework built on type hints — following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::typer` — all Typer knowledge lives under this single root. Search with `tag:topic::typer*` to find
every card in the ecosystem.

**Scope:** Covers Typer as the library you actually build command-line tools with: the app object and entry point, the
`Annotated` parameter style, CLI arguments versus options, the type system that drives parsing (enums, paths, files,
dates, lists, tuples), commands and mounted sub-applications, group callbacks and `typer.Context`, terminal output and
prompts, Rich integration, exits and exit codes, shell completion, testing with `CliRunner`, packaging as a console
script, Click interoperability, and the pitfalls that bite in real tools. The Python language itself, Click's own API
surface, and general CLI design theory are out of scope — see related files. In Typer the function signature is the
CLI contract, so a type-hint change is an interface change; it is a thin, opinionated layer over its own vendored copy
of Click, and the file stresses where that layer leaks.

**Version:** Typer is **pre-1.0** and still moving. Tags target the **0.2x line (0.29.3, 2026-11-26)**, checked
2026-12-14 against the Typer release notes and PyPI. `Annotated` is the recommended parameter style; Typer needs
Python 3.11+, vendors Click since 0.26 (no Click plugins, no adding a Typer app to an external Click group), validates
parameters with Pydantic since 0.29 (`click_type=` removed), supports `Literal` choices since 0.19, and ships only as
`typer` (`typer-slim` and `typer-cli` were discontinued in 0.24.1). Older material shows the default-value style
(`name: str = typer.Option(...)`), still supported and no longer recommended, and Click-interop recipes that no longer
work. Behavior that changed across minor releases is called out on the cards it affects.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. `topic::typer::opt::*` and
`topic::typer::types::*` earn their own subtrees; individual helper functions stay inside `topic::typer::out::*`
rather than growing a fourth level.

**Related files:**

- `python.md` — `topic::python::click`, `topic::python::cli::argparse`, `topic::python::dist::entry-points` the language and stdlib layer underneath
- `uv.md` — `topic::uv::tool*` and `topic::uv::script*` how a Typer CLI is installed and run (`uvx`, PEP 723)
- `toml.md` — `topic::toml::pyproject::scripts` the `[project.scripts]` entry point that turns an app into a command

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Application Structure](#application-structure)
- [Parameter Declaration](#parameter-declaration)
- [CLI Arguments](#cli-arguments)
- [CLI Options](#cli-options)
- [Parameter Types](#parameter-types)
- [Commands and Sub-Applications](#commands-and-sub-applications)
- [Callbacks and Context](#callbacks-and-context)
- [Output, Prompts, and Rich](#output-prompts-and-rich)
- [Errors, Exits, and Tracebacks](#errors-exits-and-tracebacks)
- [Shell Completion](#shell-completion)
- [Testing](#testing)
- [Packaging and Distribution](#packaging-and-distribution)
- [Click Interoperability](#click-interoperability)
- [Advanced Patterns](#advanced-patterns)
- [Typer vs the Alternatives](#typer-vs-the-alternatives)
- [Gotchas and Common Pitfalls](#gotchas-and-common-pitfalls)
- [Tooling](#tooling)
- [Real-World Patterns](#real-world-patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

```
topic::typer::concepts::what-is           # Typer: Python library for building CLIs from type hints; by Sebastián Ramírez (tiangolo), the FastAPI author
topic::typer::concepts::type-hints        # type hints drive everything: parameter types become parsers, validators, help text, and completion
topic::typer::concepts::declarative       # the function signature IS the CLI contract — changing an annotation changes the command-line interface
topic::typer::concepts::built-on-click    # built on Click: Typer generates Click commands; since 0.26 it vendors Click inside the package instead of depending on it
topic::typer::concepts::vendored-click    # since 0.26 Typer vendors Click: no click dependency, no Click plugins, no adding Typer apps to external Click groups
topic::typer::concepts::args-vs-options   # arguments vs options: a parameter with no `--name` is positional (Argument); a `--flag` form is an Option
topic::typer::concepts::minimal-app       # minimal app: `def main(name: str): print(name)` plus `typer.run(main)` — a complete CLI with help and validation
topic::typer::concepts::typer-run         # typer.run(func): one-shot helper that wraps a single function; fine for scripts, replaced by a Typer app when it grows
topic::typer::concepts::app-object        # app object: `app = typer.Typer()` then `@app.command()` — the form every non-trivial CLI uses
topic::typer::concepts::help-generated    # help is generated, not written: docstring → command help, type + default → parameter help, all for free
topic::typer::concepts::packages          # packages: `typer` always brings Rich and shellingham; `typer-slim` and `typer-cli` were discontinued in 0.24.1
topic::typer::concepts::pre-one-zero      # pre-1.0: 0.x versions have shipped behavior changes (command naming, Click majors) — pin the version in real tools
```

---

## Application Structure

```
topic::typer::app::instantiate            # typer.Typer(): the application object; accepts help, name, no_args_is_help, add_completion, and Rich settings
topic::typer::app::entry-guard            # entry point: `if __name__ == "__main__": app()` — calling the app object runs the CLI
topic::typer::app::single-command         # ONE @app.command() and no callback: the command becomes the whole CLI — invoked as `tool --opt`, with no command name
topic::typer::app::multi-command          # TWO or more commands: each becomes a subcommand — `tool create`, `tool delete`; the CLI surface changes shape
topic::typer::app::help-text              # typer.Typer(help="..."): top-level help; also read from the callback's docstring when one exists
topic::typer::app::no-args-is-help        # no_args_is_help=True: print help instead of an error when the tool is run bare — near-mandatory for multi-command CLIs
topic::typer::app::context-settings       # context_settings={"help_option_names": ["-h", "--help"]}: pass Click settings through, e.g. to add -h
topic::typer::app::add-completion-false   # add_completion=False: hide --install-completion / --show-completion from help for tools that don't need them
topic::typer::app::rich-markup-mode       # rich_markup_mode="rich" | "markdown" | None: how help strings are rendered; controls whether [bold] is markup or text
topic::typer::app::pretty-exceptions      # pretty_exceptions_enable / _show_locals / _short: constructor flags controlling Typer's Rich traceback behavior
topic::typer::app::typer-cli-run          # `typer app.py run`: run any Typer app without an entry guard; handy during development
```

---

## Parameter Declaration

```
topic::typer::param::annotated            # Annotated style (recommended): `name: Annotated[str, typer.Option(help="...")] = "x"` — metadata in the type, default stays a default
topic::typer::param::why-annotated        # why Annotated wins: the function stays callable from Python, defaults are real values, and type checkers understand it
topic::typer::param::legacy-default       # legacy style: `name: str = typer.Option("x", help="...")` — still supported; the default is an OptionInfo object, not your value
topic::typer::param::required-annotated   # required (Annotated): omit the default — `name: Annotated[str, typer.Argument()]` with no `= ...` is required
topic::typer::param::required-ellipsis    # required (legacy): `= typer.Option(...)` — the Ellipsis literal means "no default, must be supplied"
topic::typer::param::optional-default     # optional: give the parameter a normal Python default; that value also shows in --help as the default
topic::typer::param::help                 # help="...": the per-parameter help line; the single highest-value thing to write on every option
topic::typer::param::docstring-help       # docstring → command help: the function docstring becomes the command description in --help
topic::typer::param::metavar              # metavar="PATH": the placeholder shown in usage instead of the inferred type name
topic::typer::param::show-default         # show_default=False (or a string): hide or override the "[default: ...]" fragment, e.g. for secrets
topic::typer::param::hidden               # hidden=True: keep a parameter functional but out of --help — for internal or deprecated flags
topic::typer::param::rich-help-panel      # rich_help_panel="Advanced": group parameters (and commands) into named sections in Rich-rendered help
topic::typer::param::envvar               # envvar="APP_TOKEN": read the value from an environment variable when the flag is absent
topic::typer::param::callback-validation  # callback=fn: run a validator after parsing; raise typer.BadParameter for a clean usage error
topic::typer::param::parser-custom        # parser=fn: convert the raw string into a custom type; click_type= was removed in 0.29
topic::typer::param::name-conversion      # name conversion: a `max_size` parameter becomes `--max-size`; pass an explicit name to control it
```

---

## CLI Arguments

```
topic::typer::arg::positional             # typer.Argument(): a positional parameter; order in the signature is order on the command line
topic::typer::arg::required               # required argument: no default; omitting it is a usage error with exit code 2
topic::typer::arg::optional               # optional argument: give it a default (often None); optional positionals must follow required ones
topic::typer::arg::variadic               # variadic argument: `files: List[Path]` consumes all remaining positionals — the `tool cmd a b c` shape
topic::typer::arg::variadic-rules         # variadic rules: at most one, and it must come last; a second variadic positional is unresolvable
topic::typer::arg::envvar                 # envvar on an argument: works, but reads oddly at the call site — prefer options for environment-supplied values
topic::typer::arg::path-validation        # path validation on arguments: `typer.Argument(exists=True)` fails before your code runs — no manual check needed
topic::typer::arg::when-vs-option         # argument vs option: required, obvious, and central → argument; modifier, boolean, or rarely used → option
```

---

## CLI Options

```
topic::typer::opt::declare                # typer.Option(): produces a --flag; the parameter name becomes the flag name with underscores turned into dashes
topic::typer::opt::custom-names           # custom names: typer.Option("--output", "-o") — first the long form, then any short aliases
topic::typer::opt::bool-flag              # bool option: Typer generates the pair automatically — `--force / --no-force` from a single bool parameter
topic::typer::opt::flag-custom            # custom flag pair: typer.Option("--force/--no-force") in ONE string; "--force/ " suppresses the negative form
topic::typer::opt::short-flag             # short flags: "-v"; several boolean shorts can be combined by the parser as -vf
topic::typer::opt::count                  # count=True with an int parameter: -vvv gives 3 — the standard verbosity dial
topic::typer::opt::multiple               # repeatable option: `List[str]` collects every occurrence — `--tag a --tag b` becomes ["a", "b"]
topic::typer::opt::tuple                  # multi-value option: `Tuple[str, int]` consumes two values per flag — `--user alice 30`
topic::typer::opt::prompt                 # prompt=True: ask interactively when the flag is missing; prompt="Your name" customizes the question
topic::typer::opt::password               # secret input: hide_input=True and confirmation_prompt=True for password-style entry
topic::typer::opt::envvar                 # envvar: environment fallback; precedence is CLI flag > environment variable > default
topic::typer::opt::show-envvar            # show_envvar=True: document the environment variable in --help so users can discover it
topic::typer::opt::numeric-bounds         # numeric constraints: min=, max=, and clamp=True to clip instead of erroring
topic::typer::opt::required               # required option: an Annotated option with no default — legal, but reconsider whether it should be an argument
topic::typer::opt::eager                  # is_eager=True: process this option before the others — the mechanism behind --version and --config
topic::typer::opt::version-pattern        # --version pattern: an eager bool option whose callback prints the version and raises typer.Exit()
topic::typer::opt::hidden                 # hidden=True: keep the flag working but undocumented — useful for deprecation windows
```

---

## Parameter Types

```
topic::typer::types::primitives           # str, int, float, bool: parsed and validated from the annotation; a bad value is a usage error, not a traceback
topic::typer::types::optional             # Optional[X] = None: the portable spelling for "may be absent"; `X | None` works on modern Python
topic::typer::types::enum                 # Enum: becomes a fixed choice set; --help lists the alternatives and invalid input is rejected
topic::typer::types::enum-value           # enums use VALUES on the CLI, not member names — subclass `str, Enum` so the value is what users type and what you compare
topic::typer::types::enum-case            # case_sensitive=False: accept `--level INFO` and `--level info` for the same enum member
topic::typer::types::path                 # pathlib.Path: parsed into a Path object rather than a str — no manual conversion in the command body
topic::typer::types::path-checks          # path validation: exists, file_okay, dir_okay, readable, writable, resolve_path — declarative preconditions on the filesystem
topic::typer::types::file                 # typer.FileText / FileTextWrite / FileBinaryRead: lazily opened file handles managed and closed by Click
topic::typer::types::datetime             # datetime: parsed from ISO-like inputs; formats=["%Y-%m-%d"] restricts or extends the accepted patterns
topic::typer::types::uuid                 # uuid.UUID: validated and converted; malformed IDs fail at the boundary
topic::typer::types::list                 # List[X]: a variadic argument or a repeatable option, depending on where it is declared
topic::typer::types::tuple                # Tuple[X, Y]: a fixed-arity group of values consumed together
topic::typer::types::bool                 # bool: always a flag, never a value — `--flag true` is not the interface Typer builds
topic::typer::types::custom-parser        # custom types: parser=fn for a conversion; click_type= is gone since 0.29, so full Click ParamTypes no longer plug in
topic::typer::types::unsupported          # unsupported shapes: dicts and nested models have no CLI mapping — take a string and parse it yourself (Literal is supported, see types::literal)
topic::typer::types::literal              # Literal["dev", "prod"] (0.19): a fixed choice set without defining an Enum
topic::typer::types::pydantic-validation  # since 0.29 parameter values are validated by Pydantic: stricter conversion, Pydantic datetime parsing; click_type= removed
```

---

## Commands and Sub-Applications

```
topic::typer::cmd::decorator              # @app.command(): registers a function as a command; the function body is the command implementation
topic::typer::cmd::name-default           # default name: derived from the function name; recent versions (0.13+) convert underscores to dashes
topic::typer::cmd::name-explicit          # explicit name: @app.command("list-users") — version-proof and decoupled from the Python identifier
topic::typer::cmd::help-source            # command help: taken from the docstring; the first line is the short help shown in the parent listing
topic::typer::cmd::short-help             # short_help="...": override the one-line summary independently of the full docstring
topic::typer::cmd::epilog                 # epilog="...": trailing text under the help body — the place for examples and links
topic::typer::cmd::hidden                 # hidden=True: keep the command callable but out of the listing
topic::typer::cmd::deprecated             # deprecated=True: marks the command in help; announce the replacement in the docstring
topic::typer::cmd::typo-suggestions       # a mistyped command name gets "did you mean" suggestions, on by default since 0.20
topic::typer::cmd::rich-help-panel        # rich_help_panel="Management": group commands into sections so a large CLI's help stays readable
topic::typer::cmd::add-typer              # app.add_typer(sub_app, name="users"): mount a whole Typer app as a command group — `tool users list`
topic::typer::cmd::sub-app-help           # sub-app help: pass help= to add_typer or give the sub-app a callback with a docstring
topic::typer::cmd::nested-groups          # nesting: sub-apps can mount sub-apps; two levels is usually the practical readability limit
topic::typer::cmd::module-per-command     # layout: one module per command group, each exposing its own `app`, assembled in a thin main module
topic::typer::cmd::return-ignored         # return values are ignored: a command's return value goes nowhere — signal outcome with typer.Exit(code=...)
```

---

## Callbacks and Context

```
topic::typer::ctx::app-callback           # @app.callback(): a function that runs before any subcommand — where group-level options belong
topic::typer::ctx::global-options         # global options: --verbose, --config, --profile declared on the callback apply to every subcommand
topic::typer::ctx::callback-docstring     # the callback's docstring becomes the app's help text, replacing typer.Typer(help=...)
topic::typer::ctx::forces-subcommand      # adding a callback to a single-command app makes the command name REQUIRED — a breaking change for users
topic::typer::ctx::invoke-without-command # invoke_without_command=True: let the callback run when no subcommand was given (default behavior, e.g. a status view)
topic::typer::ctx::invoked-subcommand     # ctx.invoked_subcommand: None when no subcommand ran — the branch point for default behavior
topic::typer::ctx::typer-context          # typer.Context: declare a `ctx: typer.Context` parameter to receive Click's context object
topic::typer::ctx::obj-state              # ctx.obj: the canonical place to hand parsed global state from the callback down to subcommands
topic::typer::ctx::module-state           # module-state alternative: a module-level dict or dataclass set in the callback — simpler, but global and harder to test
topic::typer::ctx::resilient-parsing      # ctx.resilient_parsing: True during completion — return early from callbacks so completion never runs side effects
topic::typer::ctx::extra-args             # allow_extra_args + ignore_unknown_options: collect unparsed arguments in ctx.args to forward to another tool
topic::typer::ctx::param-order            # execution order: eager parameter callbacks → remaining parameter callbacks → group callback → command body
```

---

## Output, Prompts, and Rich

```
topic::typer::out::echo                   # typer.echo(): Click's print — handles encoding and strips color when the stream is not a terminal
topic::typer::out::secho                  # typer.secho("done", fg=typer.colors.GREEN, bold=True): style and print in one call
topic::typer::out::style                  # typer.style(): return a styled string to compose into a larger message
topic::typer::out::colors                 # typer.colors: the named color constants (GREEN, RED, BRIGHT_BLUE, ...) accepted by style/secho
topic::typer::out::stderr                 # err=True: send the message to stderr — diagnostics there, data on stdout, so pipes stay usable
topic::typer::out::prompt                 # typer.prompt("Name", default="x", type=int): interactive input with parsing and re-ask on failure
topic::typer::out::confirm                # typer.confirm("Delete?", abort=True): yes/no gate; abort=True raises typer.Abort on "no"
topic::typer::out::progressbar            # typer.progressbar(items, label="..."): a context-managed progress bar over an iterable
topic::typer::out::pager                  # typer.echo_via_pager(): page long output through the user's PAGER
topic::typer::out::misc-helpers           # typer.clear(), typer.launch(url), typer.edit(text): screen clear, open in browser, open in $EDITOR
topic::typer::out::app-dir                # typer.get_app_dir("myapp"): the platform-correct config directory — do not hand-roll ~/.myapp
topic::typer::out::rich-print             # rich.print: colors, markup, and pretty containers; the usual companion for anything more than a line of text
topic::typer::out::rich-table             # rich.table.Table: the standard way to render list output; keep a plain or --json mode alongside it
topic::typer::out::rich-progress          # rich.progress: multi-task progress with spinners and ETA, beyond typer.progressbar
topic::typer::out::rich-markup-help       # Rich markup in help: with rich_markup_mode set, docstrings may use [bold] and Markdown formatting
topic::typer::out::no-color               # color discipline: respect NO_COLOR and non-TTY output; Click already strips styles when piping
```

---

## Errors, Exits, and Tracebacks

```
topic::typer::errors::exit                # raise typer.Exit(): stop the command cleanly; it is control flow, not an error — never `return` it
topic::typer::errors::exit-code           # raise typer.Exit(code=1): the deliberate failure signal; the exit code is the CLI's API for scripts and CI
topic::typer::errors::abort               # raise typer.Abort(): prints "Aborted." and exits 1 — the shape used for user-declined confirmations
topic::typer::errors::bad-parameter       # raise typer.BadParameter("..."): a validation failure inside a callback, rendered as a usage error
topic::typer::errors::exit-codes-map      # exit codes: 0 success, 1 abort or unhandled exception, 2 usage error (bad flag, missing argument) from Click
topic::typer::errors::usage-error         # usage errors print usage plus the message and exit 2 — CI scripts that only check `!= 0` are fine, `== 1` are not
topic::typer::errors::unhandled           # unhandled exception: Typer prints a Rich traceback and exits 1 — catch expected failures and convert them to messages
topic::typer::errors::pretty-exceptions   # pretty exceptions: Rich-formatted tracebacks are on by default; readable locally, noisy in logs
topic::typer::errors::show-locals         # pretty_exceptions_show_locals: off by default since 0.23 (True before) — when on, tracebacks can print tokens and passwords
topic::typer::errors::disable-pretty      # pretty_exceptions_enable=False: plain Python tracebacks; the right choice for tools whose output is collected by machines
topic::typer::errors::env-standard-tb     # TYPER_STANDARD_TRACEBACK=1: environment escape hatch to get the plain traceback without changing code
topic::typer::errors::use-rich-env        # TYPER_USE_RICH=0 disables Rich output entirely; TYPER_STANDARD_TRACEBACK gives plain tracebacks
topic::typer::errors::message-vs-trace    # error UX rule: expected failures get a one-line stderr message and a non-zero exit; only bugs deserve a traceback
```

---

## Shell Completion

```
topic::typer::completion::install         # --install-completion: writes the completion script into the user's shell configuration
topic::typer::completion::show            # --show-completion: prints the script instead of installing it — for dotfiles and system packaging
topic::typer::completion::shellingham     # shellingham: detects the running shell so the right script is generated; bundled with the full `typer` package
topic::typer::completion::shells          # supported shells: bash, zsh, fish, and PowerShell; coverage and quality vary, Windows least of all
topic::typer::completion::disable         # add_completion=False: remove both completion flags from the interface
topic::typer::completion::custom-callback # autocompletion=fn: a function returning candidate values for one parameter — dynamic completion from your own data
topic::typer::completion::help-tuples     # completion with help: yield (value, help) tuples and shells that support it show a description per candidate
topic::typer::completion::incomplete      # the callback receives the incomplete string: filter your candidates by prefix, don't return everything
topic::typer::completion::needs-script    # completion needs an installed console script: `python app.py` cannot be completed — install the package or use uv tool
topic::typer::completion::side-effects    # keep completion cheap and side-effect free: it runs on every Tab press; guard expensive callbacks with ctx.resilient_parsing
```

---

## Testing

```
topic::typer::test::cli-runner            # typer.testing.CliRunner: invokes the app in-process — no subprocess, no shell, fast enough for unit tests
topic::typer::test::invoke                # runner.invoke(app, ["users", "create", "--name", "a"]): arguments as a LIST of strings, exactly as argv would hold them
topic::typer::test::exit-code             # assert result.exit_code == 0 first: it catches failures that a stdout assertion would silently pass
topic::typer::test::stdout                # result.stdout / result.output: captured text; assert on stable fragments, not on full Rich-formatted layout
topic::typer::test::stderr                # stderr capture: CliRunner keeps result.stderr separate from result.output; mix_stderr was removed in 0.16
topic::typer::test::input                 # input="y\n": drive interactive prompts and confirmations from a test
topic::typer::test::env                   # env={"APP_TOKEN": "x"}: exercise envvar-backed options without touching the real environment
topic::typer::test::exception             # result.exception and result.exc_info: inspect what actually blew up when exit_code is unexpectedly 1
topic::typer::test::direct-call           # call the function directly: with the Annotated style the command is an ordinary function — the fastest test of pure logic
topic::typer::test::parametrize           # pytest.mark.parametrize over argument lists: table-driven coverage of flag combinations
topic::typer::test::isolated-fs           # runner.isolated_filesystem(): run a command in a temp cwd for tools that read or write files
topic::typer::test::boundaries            # test the boundary, not the framework: assert on exit codes, messages, and side effects — Typer's parsing is already tested
```

---

## Packaging and Distribution

```
topic::typer::dist::entry-point           # [project.scripts] mytool = "mypkg.main:app" — the console script points at the Typer app object itself
topic::typer::dist::app-is-callable       # why that works: a Typer app is callable, so the generated wrapper calling `app()` runs the CLI
topic::typer::dist::main-module           # __main__.py with `app()` enables `python -m mypkg` — a useful fallback when the script is not on PATH
topic::typer::dist::pipx                  # pipx install: the classic way to install a CLI into its own isolated environment
topic::typer::dist::uv-tool               # uv tool install / uvx: the modern equivalent; `uvx mytool` runs it without installing anything permanently
topic::typer::dist::pep-723               # PEP 723 script: inline `# /// script` metadata declaring typer as a dependency, run with `uv run tool.py`
topic::typer::dist::version-metadata      # version reporting: importlib.metadata.version("mypkg") — read the installed version, never hardcode a second copy
topic::typer::dist::pin-typer             # pin the dependency: Typer is pre-1.0, so `typer>=0.15,<0.16`-style bounds prevent a minor release changing your CLI
topic::typer::dist::slim-dependency       # typer-slim was discontinued in 0.24.1; when install size matters, argparse is the lighter choice
topic::typer::dist::startup-time          # startup cost: import time is user-visible on every invocation — see advanced::lazy-imports before adding heavy dependencies
```

---

## Click Interoperability

```
topic::typer::click::relationship         # Typer builds Click objects: every Typer decorator ends up as a Click Command or Group at runtime
topic::typer::click::get-command          # typer.main.get_command(app): the underlying command object; since 0.26 it is the vendored Click, so external Click tooling does not accept it
topic::typer::click::mix-into-group       # mixing a Typer app into an external click.Group stopped working in 0.26 (vendored Click); migrate the legacy CLI instead
topic::typer::click::exceptions           # typer.Exit/Abort/BadParameter wrap Click's equivalents — Click-based advice about exceptions applies directly
topic::typer::click::helpers-reexported   # echo, secho, style, prompt, confirm, progressbar are Click functions re-exported by Typer, not reimplementations
topic::typer::click::params-passthrough   # passthrough: context_settings= and callback= expose features Typer has no shorthand for; click_type= was removed in 0.29
topic::typer::click::version-compat       # Click is vendored since 0.26, so its version no longer floats under you; pin Typer itself, which still changes behavior in minors
topic::typer::click::ecosystem            # Click ecosystem: Click plugins and extension packages do not work with Typer since 0.26 (vendored Click)
```

---

## Advanced Patterns

```
topic::typer::advanced::async             # no native async commands: define the command as sync and call asyncio.run(...) inside, or subclass Typer with an async-aware decorator
topic::typer::advanced::shared-annotations # shared parameter aliases: `Verbose = Annotated[bool, typer.Option("--verbose", "-v")]` reused across commands — DRY that Annotated makes possible
topic::typer::advanced::dynamic-commands  # dynamic registration: register commands in a loop or from entry points to build a plugin-style CLI
topic::typer::advanced::plugin-entry-points # plugin discovery: importlib.metadata entry points let third-party packages add sub-apps to your tool
topic::typer::advanced::config-file       # config file support: read a TOML config in the callback and use it as the default layer under the flags
topic::typer::advanced::config-precedence # precedence contract: CLI flag > environment variable > config file > built-in default — document it, since Typer only gives you the first two
topic::typer::advanced::logging-setup     # logging: configure handlers and level in the group callback from --verbose, so every subcommand inherits it
topic::typer::advanced::lazy-imports      # lazy imports: import heavy dependencies inside the command body so --help and completion stay instant
topic::typer::advanced::state-dataclass   # typed state: put global options into a dataclass stored on ctx.obj instead of loose module globals
topic::typer::advanced::testable-core     # separate core from CLI: commands stay thin adapters over library functions, which are tested without any runner
topic::typer::advanced::forwarding        # wrapping another tool: ignore_unknown_options + ctx.args to pass a trailing argument list straight through
```

---

## Typer vs the Alternatives

```
topic::typer::vs::argparse                # vs argparse: argparse is stdlib and dependency-free but imperative and verbose; Typer trades a dependency for the signature-as-interface model
topic::typer::vs::click                   # vs Click: Typer started as Click with a type-hint front end; since 0.26 it carries its own copy, so the Click plugin ecosystem is out of reach
topic::typer::vs::fire                    # vs Fire: Fire exposes objects automatically with no declaration; Typer's interface is explicit, reviewable, and stable
topic::typer::vs::task-runners            # vs Make/Task/just: task runners orchestrate project commands; Typer is for a program you ship and version
topic::typer::vs::dependency-weight       # dependency weight: `typer` pulls Rich, shellingham, and Pydantic (0.29); argparse when the install budget is tight
topic::typer::vs::when-not                # when not to use it: a ten-line script (sys.argv), a plugin for a Click-based host, or an environment that forbids dependencies
topic::typer::vs::migration               # migrating from argparse: port one command at a time behind the same entry point; the CLI contract is what must not change
```

---

## Gotchas and Common Pitfalls

```
topic::typer::gotchas::legacy-call        # legacy-style function called directly returns OptionInfo objects as defaults, not values — the reason Annotated is recommended
topic::typer::gotchas::single-to-multi    # adding a second command silently changes the interface: `tool --name x` becomes `tool cmd --name x` and every user script breaks
topic::typer::gotchas::callback-required  # adding @app.callback() to a one-command app has the same effect — the command name becomes mandatory
topic::typer::gotchas::enum-name-value    # enum member NAME vs VALUE: users type the value; a non-str Enum makes comparisons in the body surprising
topic::typer::gotchas::bool-negative      # bool flags get an auto-generated --no-x; overriding names with a plain "--force" removes it unless you write "--force/--no-force"
topic::typer::gotchas::optional-required  # Optional[str] does NOT mean optional on the CLI — without a default it is still required; the annotation only allows None
topic::typer::gotchas::list-default       # list-valued parameters: default to None and normalize inside the body; a mutable [] default is a lint error and a shared-state trap
topic::typer::gotchas::underscore-rename  # command name churn: underscore-to-dash conversion changed across 0.x releases — always pass an explicit command name
topic::typer::gotchas::prompt-in-ci       # prompt=True hangs or fails in CI: always pair an interactive option with an envvar and a non-interactive flag
topic::typer::gotchas::locals-leak        # Rich tracebacks with show_locals print variable contents — including tokens — into logs; leave it off (the default since 0.23)
topic::typer::gotchas::rich-markup        # Rich markup eats text: with rich_markup_mode set, a literal [tag] in help or output disappears — escape it or turn markup off
topic::typer::gotchas::exit-code-two      # usage errors exit with 2, not 1: shell wrappers testing for exactly 1 misclassify bad-flag failures as success
topic::typer::gotchas::return-vs-exit     # returning a value does nothing and `return typer.Exit(1)` exits 0 — Exit must be RAISED
topic::typer::gotchas::completion-missing # completion silently absent when the tool is run as a .py file, or when the shell config was not reloaded after install
topic::typer::gotchas::annotated-import   # Annotated comes from typing; Typer needs Python 3.11+ and dropped its typing_extensions dependency (0.21.2)
topic::typer::gotchas::docstring-format   # the whole docstring becomes help text: a long implementation-detail docstring turns into user-facing noise
topic::typer::gotchas::stdout-piping      # Rich output detects non-TTY and drops styling and table borders — never let scripts parse the human format
topic::typer::gotchas::version-pinning    # pre-1.0 upgrades have changed defaults and naming; an unpinned Typer means a CLI that can change under your users
```

---

## Tooling

```
topic::typer::tools::typer-cli            # the `typer` command: run apps (`typer app.py run`) and inspect them without an entry guard
topic::typer::tools::docs-generation      # `typer app.py utils docs --output CLI.md`: generate Markdown reference docs from the app — docs that cannot drift
topic::typer::tools::help-inspection      # `--help` at every level: the fastest check that a refactor did not reshape the CLI surface
topic::typer::tools::mypy                 # mypy: the Annotated style type-checks cleanly, so the CLI signature is verified like any other function
topic::typer::tools::pytest               # pytest + CliRunner: the standard test stack; parametrize over argument lists rather than writing near-duplicate tests
topic::typer::tools::rich-traceback       # Rich tracebacks: excellent locally, disable for production tools that log; TYPER_STANDARD_TRACEBACK toggles per run
topic::typer::tools::shell-testing        # end-to-end check: install with `uv tool install .` and run the real console script before releasing
```

---

## Real-World Patterns

```
topic::typer::patterns::single-file-tool  # single-file tool: one function plus typer.run, PEP 723 metadata at the top, executed with `uv run` — no packaging at all
topic::typer::patterns::app-layout        # grown-up layout: cli/main.py assembling per-domain sub-apps, each command a thin adapter over the library
topic::typer::patterns::global-verbose    # --verbose / --quiet on the callback, mapped to logging levels once, inherited by every subcommand
topic::typer::patterns::dry-run           # --dry-run: print the intended actions and exit 0 without side effects — the default for anything destructive
topic::typer::patterns::yes-flag          # --yes / -y: skip the confirmation prompt so the tool is usable from scripts while staying safe interactively
topic::typer::patterns::json-output       # --json (or --output=json): a stable machine format alongside the pretty one; scripts must never parse the Rich table
topic::typer::patterns::exit-contract     # exit-code contract: document what 0, 1, and 2 mean for your tool and test them — this is the CLI's public API
topic::typer::patterns::version-flag      # --version: eager option printing importlib.metadata.version(); the first thing a bug report asks for
topic::typer::patterns::config-option     # --config PATH: an eager option loading defaults before other parameters resolve
topic::typer::patterns::env-first         # environment-first config: envvar= on every option that a container or CI would set — twelve-factor for CLIs
topic::typer::patterns::progress-long-job # long jobs: a progress bar on stdout, results on stdout, diagnostics on stderr, and a summary line at the end
topic::typer::patterns::api-client        # API client CLI: token via envvar, base URL via option, HTTP errors converted to messages and non-zero exits
topic::typer::patterns::internal-tooling  # internal tooling: ship ops scripts as one Typer app installed with uv tool, so the team gets help and completion for free
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Typer

Typer decks fill with `bloom::remember` cards because the API is small and quotable — which decorator, which helper,
which exception. That half is cheap. The real gaps sit higher. The widest is `bloom::apply`: building a multi-command
app with a group callback, shared state, an exit-code contract, and tests — the point where copying the README stops
working. Next is `bloom::analyze`, which for Typer is almost always **structural** diagnosis: adding a second command
reshaped the CLI, a callback made the command name mandatory, an option never appears because it was declared in the
wrong function, completion works locally but not for users. The `bloom::understand` gap is narrower but load-bearing —
knowing that Typer *is* Click explains exit code 2, the CliRunner, and half the behavior changes between releases.
`bloom::evaluate` shows up when choosing Typer over argparse or Click at all, and when deciding how much Rich output a
tool that will be piped and scripted should have.

| Level               | Example card type                                                                                                                                        |
|---------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What is the difference between raising `typer.Exit()` and raising `typer.Abort()`?                                                                       |
| `bloom::understand` | Why does a bad flag exit with code 2 rather than 1, and where does that behavior come from?                                                              |
| `bloom::apply`      | Build a two-group CLI with a `--verbose` callback option, a `--dry-run` flag on the destructive command, and a `--version` eager option                  |
| `bloom::analyze`    | A tool invoked as `mytool --name x` broke for every user after a release, though no command was renamed. Explain what changed and how to detect it in CI |
| `bloom::evaluate`   | A team ships a CLI consumed mostly by scripts. Evaluate Rich-formatted output versus plain output and recommend a policy with criteria                   |
