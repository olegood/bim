# asyncio Tag Taxonomy

Tag taxonomy for asyncio — Python's standard-library framework for single-threaded concurrent I/O — following the
`topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::asyncio` — all asyncio knowledge lives under this single root. Search with `tag:topic::asyncio*` to
find every card in the ecosystem.

**Scope:** Covers asyncio as the runtime you actually write concurrent I/O against: coroutines and awaitables, the
event loop and its entry points, tasks and futures, task groups and structured concurrency, cancellation, timeouts,
the waiting combinators, exception groups, synchronization primitives, queues, streams, transports and protocols,
subprocesses, the thread and process escape hatches, async iteration and context managers, context variables, graceful
shutdown, debugging and introspection, testing, performance, the third-party ecosystem, the version history that
decides which idioms are available, the patterns that recur in real services, and the failures that make an async
service slower than the threaded one it replaced. The Python language and its threading/multiprocessing APIs,
cross-language concurrency theory, and a web framework's request machinery are out of scope — see related files.
asyncio's two contributions are cheap waiting and explicit suspension points, and both are easily lost (one blocking
call, one unbounded `gather`, one swallowed `CancelledError`), so the file stresses which work belongs on the loop at
all.

**Version:** this taxonomy targets **Python 3.11+**, where `TaskGroup`, `asyncio.timeout`, and `ExceptionGroup`
changed how correct concurrent code is written rather than merely how it looks. Cards should teach the 3.11 idiom
first and mention the older `gather`/`wait_for` form as the compatibility path. Anything written against
`@asyncio.coroutine`, a `loop=` parameter, or manual `get_event_loop()` predates the current API; the `versions::*`
subtree exists so that material can be dated rather than trusted. Checked 2026-12-14 against the What's New pages
through Python 3.15 (`TaskGroup.cancel()`); the policy system is removed in 3.16.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. `topic::asyncio::cancel::shield` is
justified; `topic::asyncio::task::cancel::shield::nested` is not.

**Related files:**

- `python.md` — `topic::python::concurrency::*` threads, the GIL, and multiprocessing; `functions::generators`, `oop-adv::context-managers`, and `concurrency::contextvars` the language machinery asyncio is built from
- `fastapi.md` — `topic::fastapi::*` the framework that runs your coroutines, and its threadpool fallback for `def` handlers
- `sqlalchemy.md` — `topic::sqlalchemy::async::*` the async engine and session, and why a driver must be async all the way down

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Coroutines and Awaitables](#coroutines-and-awaitables)
- [The Event Loop](#the-event-loop)
- [Running asyncio Code](#running-asyncio-code)
- [Tasks](#tasks)
- [Futures](#futures)
- [Task Groups and Structured Concurrency](#task-groups-and-structured-concurrency)
- [Cancellation](#cancellation)
- [Timeouts](#timeouts)
- [Waiting on Many Awaitables](#waiting-on-many-awaitables)
- [Errors and Exception Groups](#errors-and-exception-groups)
- [Synchronization Primitives](#synchronization-primitives)
- [Queues](#queues)
- [Streams](#streams)
- [Transports and Protocols](#transports-and-protocols)
- [Subprocesses](#subprocesses)
- [Bridging Blocking Code](#bridging-blocking-code)
- [Async Iteration and Context Managers](#async-iteration-and-context-managers)
- [Context Variables](#context-variables)
- [Lifecycle, Signals, and Shutdown](#lifecycle-signals-and-shutdown)
- [Debugging and Introspection](#debugging-and-introspection)
- [Testing Async Code](#testing-async-code)
- [Performance](#performance)
- [The Async Ecosystem](#the-async-ecosystem)
- [Version History](#version-history)
- [Real-World Patterns](#real-world-patterns)
- [Pitfalls and Anti-Patterns](#pitfalls-and-anti-patterns)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

The mental model layer. Cards here answer "what is asyncio" and "why is it shaped this way."

```
topic::asyncio::concepts::what-it-is         # asyncio: the stdlib framework for concurrent I/O in one thread, built from coroutines driven by an event loop
topic::asyncio::concepts::problem            # the problem it solves: a thread blocked on I/O costs an OS thread and its stack; asyncio holds thousands of waiting operations in one
topic::asyncio::concepts::cooperative        # cooperative multitasking: a coroutine runs until it awaits — nothing preempts it, so a slow computation stalls everything
topic::asyncio::concepts::not-parallelism    # asyncio gives concurrency on one core, never parallelism; CPU-bound work still needs processes
topic::asyncio::concepts::io-bound-only      # the payoff exists only where tasks spend their time waiting — sockets, sleeps, other processes, disk via threads
topic::asyncio::concepts::event-loop         # the event loop: a queue of ready callbacks plus a selector over file descriptors, iterated until nothing is left
topic::asyncio::concepts::single-thread      # one loop per thread, and everything in it runs on that thread — the reason state between awaits needs no lock
topic::asyncio::concepts::await-is-a-yield   # `await` is a suspension point: control returns to the loop and other tasks run — the only place interleaving happens
topic::asyncio::concepts::colored-functions  # async is infectious: an async call needs an async caller, so the split propagates up through the whole call graph
topic::asyncio::concepts::vs-threads         # vs threads: no preemption and no locks for between-await invariants, but also no protection from a blocking call
topic::asyncio::concepts::vs-multiprocessing # vs multiprocessing: shared memory and one core, against real parallelism paid for with IPC and serialization
topic::asyncio::concepts::layers             # two layers: the high-level API (run, tasks, streams, queues) for applications, the loop API for framework authors
topic::asyncio::concepts::when-not           # not worth it for a script making ten requests, for CPU-heavy work, or in a codebase whose libraries are all blocking
```

---

## Coroutines and Awaitables

```
topic::asyncio::coro::async-def         # `async def` defines a coroutine function; calling it builds a coroutine object and executes none of the body
topic::asyncio::coro::await             # `await` drives an awaitable to completion, suspending the current coroutine and handing control back to the loop
topic::asyncio::coro::awaitable         # three awaitables: coroutines, Tasks, and Futures — `__await__` is the protocol underneath all of them
topic::asyncio::coro::never-awaited     # an un-awaited coroutine never runs and warns "coroutine ... was never awaited" only at garbage collection
topic::asyncio::coro::not-concurrent    # `await a(); await b()` is sequential — awaiting in turn is not concurrency, that requires tasks
topic::asyncio::coro::sleep             # `asyncio.sleep(delay)` suspends without blocking; `asyncio.sleep(0)` is the explicit "let other tasks run" yield
topic::asyncio::coro::return-value      # a coroutine returns normally; the value is what `await` evaluates to, or what `task.result()` yields
topic::asyncio::coro::single-use        # a coroutine object is single-use — awaiting it twice raises RuntimeError; call the function again instead
topic::asyncio::coro::detect            # `inspect.iscoroutinefunction` distinguishes an `async def` from a plain callable returning a coroutine; `asyncio.iscoroutinefunction` is deprecated (3.14), removed in 3.16
topic::asyncio::coro::generator-history # pre-3.5 coroutines were generators with `yield from` and `@asyncio.coroutine` — the syntax is gone, the execution model is not
```

---

## The Event Loop

```
topic::asyncio::loop::get-running        # `asyncio.get_running_loop()` is the correct accessor inside a coroutine — it raises rather than inventing a loop
topic::asyncio::loop::get-event-loop     # `asyncio.get_event_loop()` is the legacy accessor: deprecated outside a running loop, and in 3.14 it raises instead of creating one
topic::asyncio::loop::iteration          # one iteration: run every ready callback, poll the selector with a timeout taken from the earliest timer, schedule what became ready
topic::asyncio::loop::call-soon          # `loop.call_soon(cb, *args)` queues a plain callback for the next iteration — the primitive tasks are built on
topic::asyncio::loop::call-later         # `loop.call_later(delay, cb)` and `call_at(when, cb)` schedule against the loop clock and return a cancellable handle
topic::asyncio::loop::time               # `loop.time()` is monotonic and unrelated to wall time, so timers survive a system clock change
topic::asyncio::loop::run-until-complete # `loop.run_until_complete(aw)` and `loop.run_forever()` are the low-level entry points `asyncio.run` wraps
topic::asyncio::loop::implementations    # SelectorEventLoop (epoll/kqueue/select) on Unix, ProactorEventLoop (IOCP) as the Windows default since 3.8
topic::asyncio::loop::windows            # Windows caveats: the Proactor loop has no `add_reader` and no signal handlers, and some libraries still require the Selector loop
topic::asyncio::loop::policy-deprecated  # the event-loop policy system is deprecated in 3.14 and removed in 3.16 — pass `loop_factory` to `run`/`Runner` instead of installing a policy
topic::asyncio::loop::one-per-thread     # a loop belongs to the thread running it; other threads must go through `call_soon_threadsafe` or `run_coroutine_threadsafe`
topic::asyncio::loop::no-reentry         # a running loop cannot be re-entered — `asyncio.run` inside a coroutine raises, and `nest_asyncio` only patches around it
topic::asyncio::loop::fd-watchers        # `loop.add_reader`/`add_writer` register raw file descriptors — how a C library or an exotic transport joins the loop
topic::asyncio::loop::exception-handler  # `loop.set_exception_handler` receives what nothing awaited: unretrieved task exceptions, callback errors, transport failures
```

---

## Running asyncio Code

```
topic::asyncio::run::asyncio-run      # `asyncio.run(main())` is the entry point: it creates a loop, runs the coroutine, cancels what is left, and closes the loop
topic::asyncio::run::single-call      # call it once at the top of the program — a per-operation `asyncio.run` pays loop setup each time and discards connection pools
topic::asyncio::run::runner           # `asyncio.Runner` (3.11) is a context manager over the same machinery when several runs must share one loop
topic::asyncio::run::loop-factory     # `asyncio.run(main(), loop_factory=uvloop.new_event_loop)` (3.12) swaps the loop implementation without touching policies
topic::asyncio::run::debug-flag       # `asyncio.run(main(), debug=True)` turns on debug mode for that run — the cheapest way to surface slow callbacks
topic::asyncio::run::cleanup          # on exit it cancels remaining tasks, awaits them, shuts down async generators and the default executor, then closes the loop
topic::asyncio::run::repl             # `python -m asyncio` opens a REPL with a running loop, so `await` works directly at the prompt
topic::asyncio::run::library-boundary # a library exposes coroutines and lets the application own `asyncio.run`; a library that starts a loop cannot be embedded in one
```

---

## Tasks

```
topic::asyncio::task::create-task      # `asyncio.create_task(coro)` schedules a coroutine to run concurrently and returns a Task handle immediately
topic::asyncio::task::is-a-future      # a Task is a Future wrapping a coroutine: the loop steps it forward and stores the result or exception it ends with
topic::asyncio::task::starts-later     # the coroutine does not begin at `create_task` — it begins the next time the creating coroutine suspends
topic::asyncio::task::eager-factory    # `asyncio.eager_task_factory` (3.12) runs the coroutine synchronously until its first real suspension, saving a loop trip
topic::asyncio::task::eager-start      # create_task(coro, eager_start=True) (3.14): one eager task without installing a task factory
topic::asyncio::task::strong-reference # keep a reference to every task you create: a fire-and-forget task can be garbage-collected mid-flight and simply stop
topic::asyncio::task::background-set   # the idiom: hold tasks in a module-level `set` and `discard` them from a done callback — bounded, and collectible when finished
topic::asyncio::task::name             # `create_task(coro, name="poller")` with `get_name`/`set_name` — names are what make a task dump readable
topic::asyncio::task::result           # `task.result()` returns the value or re-raises the exception; calling it before completion raises InvalidStateError
topic::asyncio::task::done-callback    # `add_done_callback` fires on the loop after completion — the hook for logging the failure of a task nobody awaits
topic::asyncio::task::introspection    # `asyncio.current_task()` and `asyncio.all_tasks()` are the basis of every "what is this process doing" dump
topic::asyncio::task::ensure-future    # `asyncio.ensure_future` accepts a coroutine *or* an existing future; for a coroutine, `create_task` says what it means
topic::asyncio::task::exception-lost   # a failed task whose exception is never retrieved logs "Task exception was never retrieved" at collection — and nothing else
topic::asyncio::task::factory          # `loop.set_task_factory` intercepts task creation — how a framework attaches tracing, context, or eager execution
```

---

## Futures

```
topic::asyncio::future::what          # a Future is a placeholder for a result that arrives later — the loop-side end of a callback-driven API
topic::asyncio::future::create        # `loop.create_future()` (not `Future()`) binds it to the running loop, letting an alternative loop supply its own implementation
topic::asyncio::future::set-result    # `set_result` / `set_exception` complete it and wake every awaiter; a second call raises InvalidStateError
topic::asyncio::future::bridge        # the bridge pattern: hand a future to a callback-based library, await the future — how a non-async API becomes awaitable
topic::asyncio::future::vs-task       # a Task drives its own coroutine forward; a bare Future waits for someone else's code to complete it
topic::asyncio::future::vs-concurrent # `concurrent.futures.Future` is thread-based and blocking — `asyncio.wrap_future` converts one into an awaitable
topic::asyncio::future::state         # `done()`, `cancelled()`, `exception()` inspect a future without awaiting it, and without raising
```

---

## Task Groups and Structured Concurrency

```
topic::asyncio::taskgroup::what              # `async with asyncio.TaskGroup() as tg:` (3.11) — the block does not exit until every task created inside it is finished
topic::asyncio::taskgroup::create-task       # `tg.create_task(coro)` is the only entrance; the group owns the task's lifetime, so nothing outlives the block
topic::asyncio::taskgroup::error-propagation # the first failure cancels the surviving siblings, and the block raises an ExceptionGroup holding everything that failed
topic::asyncio::taskgroup::structured        # structured concurrency: task lifetimes nest inside blocks, so "what is still running" is answered by reading the source
topic::asyncio::taskgroup::vs-gather         # prefer it to `gather`: gather leaves siblings running after a failure and surfaces only the first exception
topic::asyncio::taskgroup::no-late-add       # adding a task once the group has started shutting down raises — the boundary is enforced, not advisory
topic::asyncio::taskgroup::cancellation      # cancelling the enclosing task cancels the group, which cancels its children and waits for them before propagating
topic::asyncio::taskgroup::cancel-method     # tg.cancel() (3.15): early exit without an error — cancels unfinished tasks and the body, the block exits without CancelledError
topic::asyncio::taskgroup::results           # the group returns nothing: keep the Task objects, or write into a list, and read results after the block exits
topic::asyncio::taskgroup::nursery-origin    # the design comes from trio's nurseries by way of anyio — asyncio adopted the model, not merely the spelling
```

---

## Cancellation

```
topic::asyncio::cancel::mechanism        # `task.cancel()` arranges for CancelledError to be raised at the task's *next* suspension point — a request, not a kill
topic::asyncio::cancel::base-exception   # since 3.8 CancelledError inherits from BaseException, so a broad `except Exception` no longer swallows a cancellation
topic::asyncio::cancel::never-swallow    # catching CancelledError to clean up is correct; not re-raising it produces a task that ignores shutdown
topic::asyncio::cancel::cleanup          # cleanup belongs in `finally` — but an `await` inside that `finally` can itself be cancelled unless it is shielded
topic::asyncio::cancel::shield           # `asyncio.shield(aw)` protects an operation from outer cancellation: the awaiting side is cancelled, the work continues
topic::asyncio::cancel::uncancel         # `task.uncancel()` (3.11) decrements the cancellation count — the mechanism that lets nested `timeout` blocks attribute correctly
topic::asyncio::cancel::cancelling       # `task.cancelling()` reports outstanding cancel requests, distinguishing "my timeout fired" from "the process is shutting down"
topic::asyncio::cancel::message          # `cancel(msg="deadline exceeded")` attaches a reason that travels with the raised CancelledError
topic::asyncio::cancel::uninterruptible  # a coroutine that never awaits cannot be cancelled, and a blocking call inside one cannot be interrupted at all
topic::asyncio::cancel::await-after      # cancellation is asynchronous: after `cancel()`, await the task to learn that it actually finished
topic::asyncio::cancel::gather-asymmetry # cancelling a `gather` cancels its children, but a failing child does not cancel its siblings — the asymmetry that surprises people
```

---

## Timeouts

```
topic::asyncio::timeout::context-manager # `async with asyncio.timeout(5):` (3.11) puts a deadline on a whole block, cancelling it and raising TimeoutError
topic::asyncio::timeout::timeout-at      # `asyncio.timeout_at(loop.time() + 5)` sets an absolute deadline — the right form when one budget spans several steps
topic::asyncio::timeout::reschedule      # the object returned by the context manager can `reschedule()` its deadline mid-flight, e.g. after each heartbeat
topic::asyncio::timeout::wait-for        # `asyncio.wait_for(aw, timeout)` is the single-awaitable form, reimplemented on top of `asyncio.timeout` in 3.12
topic::asyncio::timeout::builtin-error   # `asyncio.TimeoutError` has been an alias of the builtin `TimeoutError` since 3.11 — catch the builtin
topic::asyncio::timeout::cancel-based    # a timeout is cancellation with a deadline: the block receives CancelledError and the manager converts it to TimeoutError
topic::asyncio::timeout::nesting         # nested timeouts attribute correctly — the innermost expired deadline raises while an outer one keeps waiting
topic::asyncio::timeout::not-a-kill      # a timeout cannot interrupt a blocking call or a tight loop; it fires only where the code was going to suspend anyway
topic::asyncio::timeout::layering        # a library timeout (httpx, asyncpg) fails with a protocol-aware error; an asyncio timeout is the blunt outer guarantee around it
```

---

## Waiting on Many Awaitables

```
topic::asyncio::wait::gather             # `asyncio.gather(*aws)` runs awaitables concurrently and returns results in argument order, not completion order
topic::asyncio::wait::gather-exceptions  # by default the first exception propagates while siblings keep running; `return_exceptions=True` returns them as values instead
topic::asyncio::wait::gather-silent-risk # `return_exceptions=True` with an uninspected result list is exactly how failures become invisible
topic::asyncio::wait::wait               # `asyncio.wait(tasks, return_when=FIRST_COMPLETED)` returns `(done, pending)` and never raises the tasks' exceptions itself
topic::asyncio::wait::wait-tasks-only    # since 3.11 `asyncio.wait` takes tasks or futures, not bare coroutines — wrap them first
topic::asyncio::wait::as-completed       # `asyncio.as_completed(aws)` yields each awaitable as it finishes — the streaming form of "handle results as they land"
topic::asyncio::wait::race               # the race pattern is FIRST_COMPLETED plus an explicit cancel of the pending set — `wait` will not clean up for you
topic::asyncio::wait::bounded            # an unbounded `gather` over a large iterable opens every connection at once; bound it with a Semaphore or a worker pool
topic::asyncio::wait::choose             # TaskGroup for "all must succeed", `wait` for partial results, `as_completed` for streaming, `gather` for compatibility
```

---

## Errors and Exception Groups

```
topic::asyncio::errors::exception-group # ExceptionGroup (PEP 654, 3.11) carries several exceptions raised concurrently — the natural outcome of a failed TaskGroup
topic::asyncio::errors::except-star     # `except* ValueError:` handles matching members of a group and re-raises the rest; a plain `except` cannot see inside one
topic::asyncio::errors::propagation     # an exception stays inside its task until something retrieves the result — nothing reaches the caller on its own
topic::asyncio::errors::never-retrieved # an unretrieved task exception surfaces only at garbage collection, through the loop's exception handler
topic::asyncio::errors::traceback       # an async traceback shows the awaiting chain rather than a thread stack; the frames come from whoever awaited
topic::asyncio::errors::invalid-state   # InvalidStateError means a result was read or written at the wrong time — usually a future completed twice
topic::asyncio::errors::loop-errors     # "no running event loop", "attached to a different loop", and "event loop is closed" are three distinct lifecycle mistakes
topic::asyncio::errors::logging         # install a loop exception handler and log task failures deliberately; the default handler prints once and continues
```

---

## Synchronization Primitives

```
topic::asyncio::sync::not-thread-safe   # asyncio primitives coordinate coroutines on one loop; they and `threading` primitives are not interchangeable
topic::asyncio::sync::why-needed        # nothing can change between two statements without an await, so these locks protect invariants held *across* awaits — nothing else
topic::asyncio::sync::lock              # `asyncio.Lock` used as `async with` — mutual exclusion for a critical section that suspends in the middle
topic::asyncio::sync::event             # `asyncio.Event` — one flag, many waiters; `set()` releases all of them, `clear()` re-arms it
topic::asyncio::sync::condition         # `asyncio.Condition` — a lock plus `wait()`/`notify()` for "wait until this predicate holds"
topic::asyncio::sync::semaphore         # `asyncio.Semaphore(n)` bounds concurrency — the standard way to cap in-flight requests to a dependency
topic::asyncio::sync::bounded-semaphore # BoundedSemaphore raises when released more often than acquired, catching an imbalance instead of silently widening the limit
topic::asyncio::sync::barrier           # `asyncio.Barrier` (3.11) releases its waiters only once a fixed number of them have arrived
topic::asyncio::sync::fairness          # waiters wake in arrival order; a lock held across a slow await serializes the whole service behind that one operation
topic::asyncio::sync::deadlock          # two coroutines taking the same locks in opposite orders deadlock exactly as threads do — cooperative scheduling does not save you
```

---

## Queues

```
topic::asyncio::queue::what            # `asyncio.Queue` is the pipe between producers and consumers, and the idiomatic way to hand work between tasks
topic::asyncio::queue::maxsize         # `maxsize` is backpressure: `put` suspends when the queue is full, so a fast producer cannot exhaust memory
topic::asyncio::queue::get-put         # `await q.get()` / `await q.put(item)` suspend; `get_nowait`/`put_nowait` raise QueueEmpty/QueueFull instead of waiting
topic::asyncio::queue::join-task-done  # `join()` returns when every item has been marked by `task_done()` — miss one call and it waits forever
topic::asyncio::queue::sentinel        # the classic shutdown: push one sentinel per worker, or `join()` first and then cancel the workers
topic::asyncio::queue::shutdown        # `Queue.shutdown()` (3.13) wakes every waiter with QueueShutDown — a first-class replacement for sentinel values
topic::asyncio::queue::variants        # `LifoQueue` and `PriorityQueue` share the API; priority items are tuples whose first element must be comparable
topic::asyncio::queue::worker-pool     # N worker tasks draining one bounded queue is the canonical concurrency structure: explicit, cancellable, observable
topic::asyncio::queue::not-thread-safe # `asyncio.Queue` is not thread-safe — crossing a thread boundary needs `janus` or `call_soon_threadsafe`
```

---

## Streams

```
topic::asyncio::streams::what            # streams are the high-level socket API — `StreamReader`/`StreamWriter` instead of writing a transport and a protocol
topic::asyncio::streams::open-connection # `reader, writer = await asyncio.open_connection(host, port)` opens a client connection in one call
topic::asyncio::streams::start-server    # `await asyncio.start_server(handler, host, port)` runs `handler(reader, writer)` as its own task per connection
topic::asyncio::streams::read-methods    # `read(n)`, `readexactly(n)`, `readline()`, `readuntil(sep)` — framing is your responsibility, and `read` may return short
topic::asyncio::streams::write-drain     # `writer.write(data)` only buffers; `await writer.drain()` is where backpressure is applied, and skipping it grows the buffer without bound
topic::asyncio::streams::close           # `writer.close()` followed by `await writer.wait_closed()` — closing without awaiting can discard buffered data
topic::asyncio::streams::close-clients   # Server.close_clients() / abort_clients() (3.13): close or abort every connected client, which server.close() leaves open
topic::asyncio::streams::eof             # an empty `read()` and `reader.at_eof()` mean the peer closed; `readexactly` raises IncompleteReadError in the same situation
topic::asyncio::streams::tls             # pass `ssl=` to open_connection/start_server, or call `writer.start_tls()` to upgrade a connection already established
topic::asyncio::streams::unix-sockets    # `open_unix_connection` / `start_unix_server` for local IPC without paying for the TCP stack
topic::asyncio::streams::limit           # the reader's `limit` caps how much is buffered while looking for a separator; exceeding it raises LimitOverrunError
```

---

## Transports and Protocols

```
topic::asyncio::transport::layer        # the low-level API: a Transport moves bytes, a Protocol receives callbacks — no coroutines and no task per connection
topic::asyncio::transport::callbacks    # the protocol contract is `connection_made`, `data_received`, `eof_received`, `connection_lost`
topic::asyncio::transport::create       # `loop.create_connection(protocol_factory, host, port)` and `loop.create_server(...)` build the pair
topic::asyncio::transport::udp          # `loop.create_datagram_endpoint` — UDP has no stream abstraction, so datagram code means protocols
topic::asyncio::transport::flow-control # `pause_writing`/`resume_writing` and the transport's high-water mark are the machinery `drain()` is built on
topic::asyncio::transport::pipes        # `connect_read_pipe`/`connect_write_pipe` attach the same machinery to pipes and terminals
topic::asyncio::transport::when         # reach for it for custom protocols and maximum throughput; use streams for everything else
```

---

## Subprocesses

```
topic::asyncio::subprocess::exec          # `await asyncio.create_subprocess_exec(*args)` takes an argument list and no shell — the safe default
topic::asyncio::subprocess::shell         # `create_subprocess_shell(cmd)` runs a shell string: pipes and redirection, plus every injection risk that implies
topic::asyncio::subprocess::communicate   # `stdout, stderr = await proc.communicate(input)` reads both pipes concurrently and waits — the only safe pattern with PIPE
topic::asyncio::subprocess::pipe-deadlock # `await proc.wait()` with a full PIPE deadlocks: the child blocks writing while the parent blocks waiting
topic::asyncio::subprocess::streams       # `proc.stdout` is a StreamReader — read it line by line to consume output while the child is still producing it
topic::asyncio::subprocess::returncode    # check `proc.returncode` after waiting; a non-zero exit raises nothing by itself
topic::asyncio::subprocess::terminate     # `proc.terminate()` then `kill()`, each followed by an awaited `wait()` under a timeout — SIGTERM first, SIGKILL as fallback
topic::asyncio::subprocess::vs-to-thread  # for one blocking command `asyncio.to_thread(subprocess.run, ...)` is simpler; the async API earns its keep for streaming and many children
```

---

## Bridging Blocking Code

```
topic::asyncio::blocking::the-rule                 # never call a blocking function from a coroutine: it stalls every other task on the loop, however fast it feels in isolation
topic::asyncio::blocking::to-thread                # `await asyncio.to_thread(fn, *args)` (3.9) runs it on the default thread pool and awaits the result — the one-line escape hatch
topic::asyncio::blocking::run-in-executor          # `loop.run_in_executor(pool, fn, *args)` when the pool must be your own — a bounded ThreadPoolExecutor per dependency
topic::asyncio::blocking::process-pool             # a ProcessPoolExecutor passed to `run_in_executor` is how CPU-bound work leaves the loop's thread entirely
topic::asyncio::blocking::gil                      # threads help because blocking I/O releases the GIL; they do nothing for CPU-bound work in a standard build
topic::asyncio::blocking::default-executor         # the default pool is shared and sized from the CPU count, so an unbounded workload queues behind unrelated work
topic::asyncio::blocking::run-coroutine-threadsafe # `asyncio.run_coroutine_threadsafe(coro, loop)` submits work from another thread and returns a `concurrent.futures.Future`
topic::asyncio::blocking::call-soon-threadsafe     # `loop.call_soon_threadsafe(cb)` is the only loop method that may be called from another thread
topic::asyncio::blocking::file-io                  # there is no async file I/O in the stdlib — `aiofiles` and friends are thread pools wearing an await-shaped API
topic::asyncio::blocking::sync-libraries           # a synchronous driver or `requests` inside a coroutine is the commonest reason an async service is slower than a threaded one
topic::asyncio::blocking::detect                   # debug mode's "Executing ... took 0.2 seconds" warning finds the blocking call instead of leaving you to guess
```

---

## Async Iteration and Context Managers

```
topic::asyncio::agen::async-for           # `async for` drives `__aiter__`/`__anext__` — the protocol behind streaming responses, database cursors, and consumers
topic::asyncio::agen::async-generator     # an `async def` containing `yield` is an async generator, the readable way to stream pages, lines, or events
topic::asyncio::agen::async-with          # `async with` drives `__aenter__`/`__aexit__` — connections, transactions, and locks that must await to acquire or release
topic::asyncio::agen::asynccontextmanager # `@contextlib.asynccontextmanager` turns a one-yield async generator into a context manager
topic::asyncio::agen::asyncexitstack      # `contextlib.AsyncExitStack` composes a number of async context managers decided at runtime
topic::asyncio::agen::finalisation        # async generators need explicit finalization: `asyncio.run` shuts them down at exit, and `contextlib.aclosing` does it per use
topic::asyncio::agen::comprehension       # `[x async for x in agen()]` and `await` inside comprehensions are concise, but they still run one item at a time
topic::asyncio::agen::no-sharing          # an async generator serves one consumer at a time; fanning it out to several tasks needs a queue, not a shared generator
```

---

## Context Variables

```
topic::asyncio::contextvars::what        # `contextvars.ContextVar` carries per-task state — the async replacement for thread-locals
topic::asyncio::contextvars::task-copy   # a Task runs in a *copy* of the creating context, so a value set inside the task does not leak back to the parent
topic::asyncio::contextvars::use-cases   # request id, tenant, user, and trace context — what logging and tracing need without threading a parameter through every call
topic::asyncio::contextvars::token       # `set()` returns a Token for `reset()`; middleware that sets without resetting corrupts state on the next request
topic::asyncio::contextvars::executor    # context does not cross into `run_in_executor` automatically — pass values explicitly or run under `copy_context()`
topic::asyncio::contextvars::correlation # the practical payoff: one variable bound at request entry makes every downstream log line correlatable
```

---

## Lifecycle, Signals, and Shutdown

```
topic::asyncio::lifecycle::graceful          # graceful shutdown: stop accepting work, let in-flight tasks finish under a deadline, then cancel whatever remains
topic::asyncio::lifecycle::signal-handler    # `loop.add_signal_handler(SIGTERM, cb)` is the async-safe way to catch signals — Unix only, and not on the Proactor loop
topic::asyncio::lifecycle::sigint            # KeyboardInterrupt during `asyncio.run` cancels the main task; a `try/finally` around the body is what makes cleanup run
topic::asyncio::lifecycle::cancel-remaining  # at shutdown take `asyncio.all_tasks()` minus the current one, cancel them, and gather with `return_exceptions=True`
topic::asyncio::lifecycle::event-flag        # an `asyncio.Event` set from the signal handler is the simplest way to tell long-running loops to wind down
topic::asyncio::lifecycle::executor-shutdown # `loop.shutdown_default_executor()` waits for thread-pool work that the loop has no way to cancel
topic::asyncio::lifecycle::container         # in a container SIGTERM arrives with a grace period — the shutdown deadline must be shorter than the orchestrator's
```

---

## Debugging and Introspection

```
topic::asyncio::debug::mode                # debug mode via `asyncio.run(debug=True)`, `PYTHONASYNCIODEBUG=1`, or `-X dev` — off by default because it costs
topic::asyncio::debug::slow-callback       # it logs any callback or task step longer than `loop.slow_callback_duration` (0.1s) — the blocking-call detector
topic::asyncio::debug::never-awaited       # debug mode attaches the creation traceback to "coroutine was never awaited", turning a vague warning into a location
topic::asyncio::debug::task-dump           # `asyncio.all_tasks()` with `task.get_coro()` and `get_stack()` prints what every task is currently waiting on
topic::asyncio::debug::ps-pstree           # `python -m asyncio ps <pid>` and `pstree <pid>` (3.14) inspect the tasks of a *running* process from outside it
topic::asyncio::debug::call-graph          # `asyncio.print_call_graph()` (3.14) renders the chain of awaits that led to the current task
topic::asyncio::debug::capture-call-graph  # asyncio.capture_call_graph() (3.14): the await graph as data, the programmatic twin of print_call_graph()
topic::asyncio::debug::names               # naming tasks is the difference between a readable dump and forty lines of `Task-17`
topic::asyncio::debug::hang                # a hung service is usually one awaited future that nothing will ever complete — dump tasks before reaching for a profiler
topic::asyncio::debug::tools               # `aiomonitor` opens a live console into a running loop; loop-lag metrics turn the same information into a dashboard
```

---

## Testing Async Code

```
topic::asyncio::test::pytest-asyncio # `pytest-asyncio` runs `async def` tests; `asyncio_mode = "auto"` removes the per-test marker
topic::asyncio::test::anyio-plugin   # anyio's pytest plugin does the same job and can run each test against both asyncio and trio
topic::asyncio::test::isolated-case  # `unittest.IsolatedAsyncioTestCase` (3.8) with `asyncSetUp`/`asyncTearDown` is the stdlib option
topic::asyncio::test::async-mock     # `unittest.mock.AsyncMock` returns awaitables; patching an async function with a plain Mock fails at the await, not at the call
topic::asyncio::test::loop-scope     # the event-loop fixture's scope decides whether pools and clients survive between tests — the usual source of "attached to a different loop"
topic::asyncio::test::deterministic  # sleeps make async tests slow and flaky; drive them with events, queues, or a controllable clock instead
topic::asyncio::test::timeouts       # wrap hang-prone tests in `asyncio.timeout` so a deadlock fails the suite instead of stalling CI until it is killed
topic::asyncio::test::real-server    # test against a real `start_server` on port 0 rather than mocking sockets — the protocol is what you want to assert on
topic::asyncio::test::cancellation   # cancellation paths need their own tests: cancel mid-operation and assert the cleanup actually ran
```

---

## Performance

```
topic::asyncio::perf::where-it-wins         # thousands of mostly-idle connections in one process — proxies, chat, crawlers, and fan-out services
topic::asyncio::perf::task-cost             # a task costs a coroutine frame rather than a megabytes-wide thread stack: 10k tasks are routine, 10k threads are not
topic::asyncio::perf::latency-vs-throughput # asyncio raises throughput per process; one request is no faster, and often marginally slower
topic::asyncio::perf::uvloop                # uvloop replaces the loop with a libuv implementation — commonly 2–4× on socket-heavy workloads, and one line to adopt
topic::asyncio::perf::eager-tasks           # the eager task factory removes a loop iteration per task, which matters when most tasks finish without ever suspending
topic::asyncio::perf::batching              # per-item awaits dominate at scale — batch database and network calls rather than gathering thousands of tiny ones
topic::asyncio::perf::pooling               # one connection pool per process, created inside the loop: pools amortize handshakes and bound concurrency at the same time
topic::asyncio::perf::backpressure          # without a bounded queue or a semaphore, load becomes memory — the loop accepts work faster than it can finish it
topic::asyncio::perf::cpu-work              # every CPU-bound stretch is a stall for every other task; move it to a process pool or out of the service entirely
topic::asyncio::perf::scale-out             # one loop uses one core — scale with a process per core behind a load balancer, not by creating more tasks
topic::asyncio::perf::measure               # measure p99 under concurrency and watch loop lag; a single-request benchmark hides exactly the stalls that matter
```

---

## The Async Ecosystem

```
topic::asyncio::ecosystem::anyio         # anyio: a structured-concurrency API (task groups, cancel scopes) running on asyncio or trio — what Starlette and httpx use
topic::asyncio::ecosystem::trio          # trio: the alternative runtime whose nurseries and cancel scopes shaped what asyncio later adopted
topic::asyncio::ecosystem::uvloop        # uvloop: a drop-in faster loop, installed through `loop_factory` or `uvloop.run`
topic::asyncio::ecosystem::http-clients  # `aiohttp` (client and server) and `httpx` (requests-shaped, sync and async) — never `requests` inside a coroutine
topic::asyncio::ecosystem::databases     # `asyncpg`, `aiosqlite`, `motor`, and SQLAlchemy's asyncio extension — the driver must be async all the way down
topic::asyncio::ecosystem::messaging     # `aiokafka`, `aio-pika`, and redis-py's asyncio client for brokers and caches
topic::asyncio::ecosystem::asgi          # ASGI is the async WSGI: a `scope`/`receive`/`send` contract that makes servers and frameworks interchangeable
topic::asyncio::ecosystem::servers       # uvicorn and hypercorn run your coroutines; FastAPI, Starlette, and Litestar sit on top of them
topic::asyncio::ecosystem::sync-fallback # a framework's threadpool fallback for `def` handlers is what keeps blocking third-party code from stalling the loop
topic::asyncio::ecosystem::resilience    # `tenacity`, `aiolimiter`, and circuit-breaker libraries supply retry, rate limiting, and tripping with async-aware waits
topic::asyncio::ecosystem::janus         # `janus` provides a queue with a synchronous side and an async side — the correct thread-to-loop hand-off
```

---

## Version History

```
topic::asyncio::versions::3-4            # 3.4 introduced asyncio with generators, `yield from`, and `@asyncio.coroutine` — the model survives, the syntax does not
topic::asyncio::versions::3-5            # 3.5 added the `async`/`await` syntax along with `async with` and `async for`
topic::asyncio::versions::3-7            # 3.7 delivered today's high-level API: `asyncio.run`, `create_task`, `get_running_loop`, and contextvars
topic::asyncio::versions::3-8            # 3.8 made CancelledError a BaseException and added `python -m asyncio`, AsyncMock, and the Proactor loop as the Windows default
topic::asyncio::versions::3-9            # 3.9 added `asyncio.to_thread`, the blocking-call escape hatch that needs no executor plumbing
topic::asyncio::versions::3-10           # 3.10 removed the long-deprecated `loop=` parameter from most APIs, ending a decade of stale examples
topic::asyncio::versions::3-11           # 3.11 is the watershed: TaskGroup, `asyncio.timeout`, ExceptionGroup and `except*`, Runner, Barrier, `uncancel`, and large speedups
topic::asyncio::versions::3-12           # 3.12 added `loop_factory` to `run`, the eager task factory, and deprecated `get_event_loop` outside a running loop
topic::asyncio::versions::3-13           # 3.13 added `Queue.shutdown` and made `as_completed` usable as an async iterator over the original awaitables
topic::asyncio::versions::3-14           # 3.14 added external introspection (`python -m asyncio ps`/`pstree`, call graphs) and deprecated the event-loop policy system
topic::asyncio::versions::3-15           # 3.15 added TaskGroup.cancel(); the policy system and asyncio.iscoroutinefunction are removed in 3.16
topic::asyncio::versions::target         # target 3.11+ where you can: TaskGroup and `timeout` change how correct code is written, not merely how it reads
topic::asyncio::versions::free-threading # the free-threaded build removes the GIL but not the one-loop-per-thread model — asyncio and threads stay complementary
```

---

## Real-World Patterns

```
topic::asyncio::patterns::bounded-fanout    # a Semaphore inside the worker and a TaskGroup around it — concurrent fan-out that cannot open ten thousand sockets
topic::asyncio::patterns::worker-pool       # fixed workers draining a bounded queue: predictable memory, natural backpressure, and trivial cancellation
topic::asyncio::patterns::producer-consumer # a producer filling the queue while consumers drain it, coordinated by `join()` and an explicit shutdown
topic::asyncio::patterns::periodic          # `while True: await asyncio.sleep(interval)` started at startup and cancelled at shutdown — the async cron job
topic::asyncio::patterns::retry-backoff     # retry with exponential backoff and jitter around an awaited call, bounded by an outer `asyncio.timeout`
topic::asyncio::patterns::circuit-breaker   # trip after N failures and fail fast for a cooldown, so a dead dependency stops consuming the whole task budget
topic::asyncio::patterns::single-flight     # deduplicate concurrent identical requests by caching the in-flight Task and awaiting it from every caller
topic::asyncio::patterns::timeout-budget    # one deadline per request, carved up across downstream calls with `timeout_at` so the total is genuinely bounded
topic::asyncio::patterns::streaming         # an async generator over a paginated API turns "fetch everything" into an `async for` that streams
topic::asyncio::patterns::heartbeat         # a keepalive task living beside a connection, cancelled with it, with a rescheduled timeout as the liveness check
topic::asyncio::patterns::supervisor        # restart-on-failure supervision around a long-lived task, with backoff and a cap so a crash loop stays visible
topic::asyncio::patterns::sync-facade       # a thin `asyncio.run` wrapper exposing an async library to synchronous callers — one loop per call, and documented as such
```

---

## Pitfalls and Anti-Patterns

```
topic::asyncio::pitfall::blocking-call     # the defining failure: one blocking call in one coroutine freezes every task on the loop
topic::asyncio::pitfall::time-sleep        # `time.sleep` in a coroutine blocks the loop — `asyncio.sleep` is not a stylistic preference
topic::asyncio::pitfall::missing-await     # a forgotten `await` yields a coroutine object that is truthy, never runs, and warns only when collected
topic::asyncio::pitfall::sequential-awaits # awaiting inside a `for` loop when the calls are independent: the code is async and the latency is serial
topic::asyncio::pitfall::fire-and-forget   # `create_task` without keeping the reference and without a done callback loses both the task and its exception
topic::asyncio::pitfall::swallowed-cancel  # catching CancelledError without re-raising it breaks shutdown, timeouts, and task groups at once
topic::asyncio::pitfall::unbounded-tasks   # one task per input over an unbounded stream is a memory leak locally and a thundering herd at the other end
topic::asyncio::pitfall::gather-silent     # `gather(..., return_exceptions=True)` whose results are never inspected converts every failure into a success
topic::asyncio::pitfall::run-inside-loop   # calling `asyncio.run` from inside a coroutine raises — the fix is to await, not to patch the loop
topic::asyncio::pitfall::run-per-call      # `asyncio.run` per operation rebuilds the loop and discards pools, which is why "async made it slower"
topic::asyncio::pitfall::loop-at-import    # creating a client, lock, or queue at import time binds it to the wrong loop — build them inside `main`
topic::asyncio::pitfall::cross-loop        # "attached to a different loop" is almost always a module-level object shared between loops, most often in tests
topic::asyncio::pitfall::thread-unsafe     # calling loop or queue methods from another thread without `call_soon_threadsafe` corrupts state without an error
topic::asyncio::pitfall::no-drain          # writing without `await writer.drain()` buffers without bound as soon as the peer is slower than the producer
topic::asyncio::pitfall::async-init        # `__init__` cannot await — use a classmethod factory or an async context manager instead of a half-built object
topic::asyncio::pitfall::nest-asyncio      # `nest_asyncio` makes re-entrancy appear to work by patching CPython internals; it is a workaround, not a design
topic::asyncio::pitfall::async-everywhere  # marking every function `async def` when nothing awaits adds overhead and color without adding concurrency
topic::asyncio::pitfall::assumed-atomic    # "single-threaded, so it is safe" holds only between awaits — a read-modify-write spanning an await is a race
```

---

## Bloom's Guidance

### Bloom's — the most common gap for asyncio

asyncio decks fill with `bloom::remember` cards — what `gather` returns, which version added `TaskGroup`, the argument
order of `wait_for` — because the API surface is large and easy to quiz. That is the least useful half. The real gap is
`bloom::understand` on the two ideas that make the whole model work: that **`await` is the only place anything else
runs**, and that **cancellation is a request delivered at a suspension point**, not an interruption. Someone who has not
internalized the first writes a coroutine with a blocking call in it and cannot explain why throughput collapsed under
load; someone who has not internalized the second writes cleanup that never runs and a service that will not shut down.

`bloom::apply` is where most of the work lives: bounding fan-out, wiring a worker pool with real backpressure, splitting
a deadline across downstream calls, moving blocking code to a thread without leaking the executor. `bloom::analyze` is
the sharpest gap of all, because asyncio's characteristic failures are *silent and non-local* — the symptom appears in a
task that did nothing wrong. A stalled loop shows up as latency in every endpoint, not in the coroutine that blocked. A
dropped fire-and-forget task shows up as work that never happened, with no exception anywhere. A `gather` with
`return_exceptions=True` shows up as a green run. Diagnosis cards for `pitfall::*`, `blocking::*`, and `cancel::*` are
worth more than any amount of API recall.

| Level               | Example card type                                                                                                               |
|---------------------|---------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which call schedules a coroutine to run concurrently and returns a handle immediately?                                          |
| `bloom::understand` | Why does a single blocking call stall tasks that have nothing to do with it?                                                    |
| `bloom::apply`      | Fetch 5,000 URLs with at most 20 concurrent requests, a per-request timeout, and a total deadline                               |
| `bloom::analyze`    | A background refresh task stops running after a few hours with no error in the logs. Give the mechanism and the fix             |
| `bloom::evaluate`   | For a service doing 200 rps against one Postgres database, evaluate asyncio versus a threaded WSGI server — state your criteria |
