# Ollama Tag Taxonomy

Tag taxonomy for Ollama, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::ollama` — all Ollama knowledge lives under this single root.
Search with `tag:topic::ollama*` to find every card in the ecosystem.

**Scope:** Ollama as a tool: installing and running the server, the `ollama` CLI and its interactive session, model
names and the registry, the Modelfile, importing GGUF and Safetensors models, the native REST API, the OpenAI- and
Anthropic-compatible APIs, capabilities (tool calling, structured outputs, thinking, vision, embeddings), the official
Python and JavaScript libraries, configuration through `OLLAMA_*` environment variables, memory and model scheduling,
GPU support, Ollama's cloud models and web search, and troubleshooting. The theory behind the knobs (what temperature
or a KV cache does, how quantization works) and the client classes other frameworks wrap around Ollama live in their
own files (see Related files).

**Version:** Ollama v0.40.21, the latest stable release (checked 2026-12-07 against
[docs.ollama.com](https://docs.ollama.com), the [GitHub repository](https://github.com/ollama/ollama) and its
releases, and the [ollama-python](https://github.com/ollama/ollama-python) and
[ollama-js](https://github.com/ollama/ollama-js) READMEs).

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
No area needs a third level yet; `api::*` and `config::*` are the first candidates.

**Related files:**

- `ai.md` — `topic::ai::llm::infer::*` owns the theory behind the parameters (temperature, top-k, top-p, repetition
  penalty, KV cache, quantization methods, speculative decoding), and `topic::ai::sysdesign::*` owns self-hosting vs
  a hosted API and the OpenAI-compatible-client pattern in general; this file keeps Ollama's own parameter names,
  defaults, endpoints, and commands
- `langchain.md` — `topic::langchain::models::ollama` owns `ChatOllama` and the `langchain-ollama` package; this file
  keeps the server it calls
- `pydantic-ai.md` — `topic::pydantic-ai::models::openai-compatible` owns pointing an Agent at Ollama; this file keeps
  Ollama's `/v1` endpoints and what they don't support
- `claude-ai.md` — `topic::claude::code::llm-gateway` owns Claude Code's `ANTHROPIC_BASE_URL` setting; this file keeps
  Ollama's `/v1/messages` endpoint and `ollama launch claude`
- `docker.md` — `topic::docker::*` owns volumes, port mapping, and container mechanics in general; this file keeps the
  `ollama/ollama` image and its GPU run recipes

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Install and Run](#install-and-run)
- [CLI](#cli)
- [Interactive Session](#interactive-session)
- [Models and the Registry](#models-and-the-registry)
- [Modelfile](#modelfile)
- [Importing and Quantization](#importing-and-quantization)
- [Native REST API](#native-rest-api)
- [Compatible APIs](#compatible-apis)
- [Capabilities](#capabilities)
- [Client Libraries](#client-libraries)
- [Configuration](#configuration)
- [Memory, Context, and Scheduling](#memory-context-and-scheduling)
- [GPU and Hardware](#gpu-and-hardware)
- [Cloud and Web Search](#cloud-and-web-search)
- [Troubleshooting](#troubleshooting)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

```
topic::ollama::concepts::what-it-is       # a local LLM runtime: one server process that pulls, stores, loads, and serves models over HTTP
topic::ollama::concepts::client-server    # every `ollama` command except `serve` is a client of the server on 127.0.0.1:11434
topic::ollama::concepts::model-layers     # a model is a manifest plus content-addressed blobs (weights, template, params, license), shared between models
topic::ollama::concepts::engines          # runners: Ollama's own engine on GGML, the llama.cpp runner for GGUF (v0.30+), MLX on Apple silicon
topic::ollama::concepts::vs-alternatives  # Ollama vs vLLM, llama.cpp server, LM Studio: single-user simplicity vs batched throughput
```

---

## Install and Run

```
topic::ollama::install::linux-script  # curl -fsSL https://ollama.com/install.sh | sh; OLLAMA_VERSION pins a version
topic::ollama::install::linux-manual  # ollama-linux-amd64.tar.zst (and -rocm, arm64) extracted into /usr; user and group ollama
topic::ollama::install::systemd       # /etc/systemd/system/ollama.service; overrides in override.conf via systemctl edit ollama.service
topic::ollama::install::macos         # Ollama.app from Ollama.dmg (Sonoma 14+); the app starts the server and adds the CLI
topic::ollama::install::windows       # OllamaSetup.exe (/DIR=), irm https://ollama.com/install.ps1 | iex, standalone zip as an NSSM service
topic::ollama::install::docker        # ollama/ollama image: -v ollama:/root/.ollama -p 11434:11434; docker exec -it ollama ollama run
topic::ollama::install::docker-gpu    # --gpus=all with the NVIDIA Container Toolkit; :rocm tag with --device /dev/kfd --device /dev/dri
topic::ollama::install::upgrade       # rerun the install script or installer; models in the models directory survive an upgrade
topic::ollama::install::uninstall     # stop and disable the service, remove the binary, the models directory, and the ollama user
```

---

## CLI

```
topic::ollama::cli::serve        # ollama serve (alias start): run the server in the foreground; ollama serve --help lists the env vars
topic::ollama::cli::run          # ollama run MODEL [PROMPT]: pull if missing, load, then chat or answer one prompt; stdin as input
topic::ollama::cli::run-flags    # run --format json, --keepalive, --verbose (timings), --nowordwrap, --insecure
topic::ollama::cli::think-flags  # run --think (true/false/high/medium/low), --hidethinking
topic::ollama::cli::pull-push    # ollama pull MODEL downloads or updates; ollama push NAMESPACE/MODEL uploads; --insecure
topic::ollama::cli::create       # ollama create MODEL -f Modelfile; -q/--quantize, --force
topic::ollama::cli::show         # ollama show MODEL: --modelfile, --parameters, --template, --system, --license, -v
topic::ollama::cli::list         # ollama list (ls): local models with ID, SIZE, MODIFIED
topic::ollama::cli::ps           # ollama ps: loaded models with SIZE, PROCESSOR (CPU/GPU split), CONTEXT, UNTIL
topic::ollama::cli::stop         # ollama stop MODEL: unload a model now instead of waiting for keep_alive
topic::ollama::cli::cp-rm        # ollama cp SOURCE DESTINATION (a new name, shared blobs), ollama rm MODEL...
topic::ollama::cli::signin       # ollama signin / signout: link the install to an ollama.com account (cloud models, push)
topic::ollama::cli::launch       # ollama launch [INTEGRATION]: start Claude Code, Codex, opencode, VS Code and others on an Ollama model; -m, --config
```

---

## Interactive Session

```
topic::ollama::repl::slash-commands  # /? and /help, /bye (/exit), /clear (drop the context), /? shortcuts
topic::ollama::repl::set             # /set system, /set parameter NAME VALUE, /set format json, /set verbose, /set think, /set nohistory
topic::ollama::repl::show            # /show info, /show modelfile, /show parameters, /show system, /show template, /show license
topic::ollama::repl::save-load       # /save NAME stores the session's system prompt and parameters as a new model; /load NAME switches
topic::ollama::repl::multiline       # """ starts and ends multi-line input; Ctrl+G opens $OLLAMA_EDITOR
topic::ollama::repl::images          # pass an image file path in the prompt to a vision model
```

---

## Models and the Registry

```
topic::ollama::models::naming        # [namespace/]model[:tag]; the tag defaults to latest; library models have no namespace
topic::ollama::models::tags          # tags encode size, variant, and quantization: llama3.2:3b, :70b, :3b-instruct-q8_0
topic::ollama::models::library       # ollama.com/library: the model library, its sizes, capabilities, and tags
topic::ollama::models::storage       # models directory: ~/.ollama/models (macOS), /usr/share/ollama/.ollama/models (Linux), %USERPROFILE%\.ollama\models
topic::ollama::models::digest        # model ID is a digest; pull skips layers already present; NOPRUNE keeps unused blobs
topic::ollama::models::push          # sign up, add ~/.ollama/id_ed25519.pub at ollama.com/settings/keys, cp to user/model, push
topic::ollama::models::capabilities  # capabilities a model declares: completion, tools, thinking, vision, insert, embedding; shown by ollama show
topic::ollama::models::size-choice   # parameter count and quantization drive memory: roughly bytes per weight × parameters plus the KV cache
```

---

## Modelfile

```
topic::ollama::modelfile::syntax            # INSTRUCTION arguments, case-insensitive, any order; # comments; """ for multi-line values
topic::ollama::modelfile::from              # FROM (required): a library model, a GGUF file, or a Safetensors directory (FROM .)
topic::ollama::modelfile::parameter         # PARAMETER name value: num_ctx, temperature, top_k, top_p, min_p, seed, stop, num_predict
topic::ollama::modelfile::param-defaults    # defaults: temperature 0.8, top_k 40, top_p 0.9, min_p 0.0, repeat_penalty 1.0, repeat_last_n 64, num_predict -1
topic::ollama::modelfile::stop              # PARAMETER stop is repeatable; one stop sequence per line
topic::ollama::modelfile::template          # TEMPLATE: a Go text/template that renders the prompt; .System, .Prompt, .Response, .Messages, .Tools
topic::ollama::modelfile::system            # SYSTEM: the default system prompt baked into the model
topic::ollama::modelfile::message           # MESSAGE role content: seed the conversation with system, user, and assistant turns (few-shot)
topic::ollama::modelfile::license-requires  # LICENSE text; REQUIRES a minimum Ollama version; CAPABILITY declares one (decision)
topic::ollama::modelfile::adapter           # ADAPTER: a LoRA adapter on top of FROM; accepted by the parser but no longer documented
topic::ollama::modelfile::inspect           # ollama show --modelfile MODEL as the starting point for a derived Modelfile
```

---

## Importing and Quantization

```
topic::ollama::import::gguf           # FROM ./model.gguf; split shards with FROM ./model-*.gguf or several FROM lines
topic::ollama::import::safetensors    # FROM a Safetensors directory of a supported architecture
topic::ollama::import::quantize       # ollama create -q / --quantize for Safetensors imports: nvfp4, mxfp8, mxfp4, int4, int8
topic::ollama::import::gguf-quant     # GGUF is imported as is; quantize it first with llama.cpp llama-quantize (q4_K_M, q8_0)
topic::ollama::import::chat-template  # an imported model needs the right TEMPLATE, or it answers with garbled or run-on text
topic::ollama::import::draft-model    # a draft model for speculative decoding: draft_num_predict, --draft-quantize
```

---

## Native REST API

```
topic::ollama::api::generate    # POST /api/generate: model, prompt, suffix, system, images, raw, template; one-shot completion
topic::ollama::api::chat        # POST /api/chat: model, messages (role, content, images, tool_calls, tool_name, thinking), tools
topic::ollama::api::stream      # streaming is the default: application/x-ndjson chunks ending with done: true; stream: false for one object
topic::ollama::api::options     # options object: per-request num_ctx, temperature, seed, stop, num_predict, num_gpu, num_thread
topic::ollama::api::keep-alive  # keep_alive: a duration string or seconds; 0 unloads now, a negative value keeps the model loaded
topic::ollama::api::metrics     # done_reason, total_duration, load_duration, prompt_eval_count, eval_count, eval_duration (nanoseconds)
topic::ollama::api::embed       # POST /api/embed: input as a string or array, truncate, dimensions; L2-normalized embeddings; /api/embeddings is legacy
topic::ollama::api::models      # GET /api/tags, POST /api/show, GET /api/ps, POST /api/copy, DELETE /api/delete, GET /api/version
topic::ollama::api::pull-push   # POST /api/pull and /api/push: streamed status, digest, total, completed
topic::ollama::api::create      # POST /api/create (from, files, system, parameters, quantize) with HEAD/POST /api/blobs/:digest uploads
topic::ollama::api::logprobs    # logprobs and top_logprobs on generate and chat
topic::ollama::api::errors      # errors come back as {"error": "..."} with an HTTP status; 503 when the queue is full
```

---

## Compatible APIs

```
topic::ollama::compat::openai            # /v1/chat/completions, /v1/completions, /v1/embeddings, /v1/models: the openai client with base_url .../v1
topic::ollama::compat::openai-responses  # /v1/responses: stateless only, no previous_response_id
topic::ollama::compat::openai-limits     # not supported: tool_choice, logit_bias, n, logprobs; reasoning_effort maps to think
topic::ollama::compat::openai-audio      # /v1/audio/speech, /v1/audio/transcriptions, /v1/audio/translations for speech models
topic::ollama::compat::anthropic         # /v1/messages: ANTHROPIC_BASE_URL=http://localhost:11434, ANTHROPIC_AUTH_TOKEN=ollama
topic::ollama::compat::anthropic-limits  # tools, thinking, vision, streaming work; count_tokens, batches, cache_control, tool_choice don't
topic::ollama::compat::native-vs-compat  # what only the native API offers: keep_alive, options such as num_ctx, raw, model management
```

---

## Capabilities

```
topic::ollama::cap::tools            # tool calling: tools array of JSON-schema functions, tool_calls in the reply, a tool message with tool_name
topic::ollama::cap::tool-loop        # the agent loop: call, run the tool, append the result, call again; parallel tool calls; streaming tool calls
topic::ollama::cap::structured       # format: "json" or a JSON schema (Model.model_json_schema()); set temperature 0 and describe the schema in the prompt
topic::ollama::cap::thinking         # think: true/false or a level; the reasoning arrives in a separate thinking field
topic::ollama::cap::vision           # images: base64 strings in a message (API) or file paths (CLI) for a vision model
topic::ollama::cap::embeddings       # embedding models (embeddinggemma, nomic-embed-text, all-minilm) behind /api/embed; for RAG and search
topic::ollama::cap::fim              # suffix on /api/generate for fill-in-the-middle code completion with an insert-capable model
topic::ollama::cap::speech-decision  # speech models (run --voice, /v1/audio/*) and decision models (run --ask, /v1/systemone)
```

---

## Client Libraries

```
topic::ollama::sdk::python         # pip install ollama: chat, generate, embed, list, show, pull, ps; dict or attribute access to responses
topic::ollama::sdk::python-client  # Client(host=, headers=) for a remote or authenticated server; AsyncClient for asyncio
topic::ollama::sdk::python-stream  # stream=True returns a generator (an async generator on AsyncClient) of chunks
topic::ollama::sdk::python-tools   # Python functions passed straight as tools; the schema comes from the signature and docstring
topic::ollama::sdk::python-errors  # ResponseError with .error and .status_code; catch it to pull a missing model
topic::ollama::sdk::javascript     # npm i ollama; new Ollama({ host, headers }); ollama/browser for the browser; abort() cancels streams
```

---

## Configuration

```
topic::ollama::config::set-env         # macOS: launchctl setenv then restart the app; Linux: systemctl edit (Environment=), daemon-reload, restart; Windows: user env vars
topic::ollama::config::host            # OLLAMA_HOST: bind address, default 127.0.0.1:11434; 0.0.0.0 exposes the server to the network
topic::ollama::config::origins         # OLLAMA_ORIGINS: extra allowed browser origins (CORS) beyond localhost
topic::ollama::config::models-dir      # OLLAMA_MODELS: move the models directory; the ollama user on Linux needs access to it
topic::ollama::config::keep-alive      # OLLAMA_KEEP_ALIVE: how long an idle model stays loaded, default 5m
topic::ollama::config::context-length  # OLLAMA_CONTEXT_LENGTH: the default num_ctx; scales with VRAM (4k, 32k, 256k)
topic::ollama::config::concurrency     # OLLAMA_NUM_PARALLEL, OLLAMA_MAX_LOADED_MODELS (3 × GPUs), OLLAMA_MAX_QUEUE (512, then 503)
topic::ollama::config::kv-cache        # OLLAMA_FLASH_ATTENTION, OLLAMA_KV_CACHE_TYPE (f16, q8_0, q4_0) to shrink the KV cache
topic::ollama::config::proxy           # HTTPS_PROXY for pulls (not HTTP_PROXY), NO_PROXY; reverse proxy with proxy_set_header Host localhost:11434
topic::ollama::config::other-vars      # OLLAMA_DEBUG, OLLAMA_NOPRUNE, OLLAMA_NOHISTORY, OLLAMA_LOAD_TIMEOUT, OLLAMA_NO_CLOUD, OLLAMA_SCHED_SPREAD
topic::ollama::config::security        # no authentication on the API: keep it on localhost or put an authenticating reverse proxy in front
```

---

## Memory, Context, and Scheduling

```
topic::ollama::sched::loading         # a request loads the model if needed; keep_alive decides when it unloads; load_duration shows the cost
topic::ollama::sched::num-ctx         # num_ctx sets the context window per load; a prompt past it is truncated without an error
topic::ollama::sched::context-memory  # a bigger num_ctx grows the KV cache and VRAM use, and a changed num_ctx reloads the model
topic::ollama::sched::parallel        # NUM_PARALLEL requests share one loaded model; each slot multiplies the context memory
topic::ollama::sched::multi-model     # several models stay loaded while memory allows; the scheduler evicts idle ones; MAX_LOADED_MODELS caps it
topic::ollama::sched::queue           # requests over capacity wait in a queue of OLLAMA_MAX_QUEUE; beyond it the server answers 503
topic::ollama::sched::cpu-offload     # a model larger than VRAM splits layers between GPU and CPU (ollama ps PROCESSOR 48%/52%), and slows down
```

---

## GPU and Hardware

```
topic::ollama::gpu::nvidia     # NVIDIA compute capability 5.0+, driver 550+ (570+ for CC 5.0–6.2)
topic::ollama::gpu::amd        # AMD through ROCm v7 on Linux and Windows; HSA_OVERRIDE_GFX_VERSION for unsupported cards
topic::ollama::gpu::apple      # Apple silicon: Metal, unified memory; the MLX runner
topic::ollama::gpu::vulkan     # Vulkan backend for other GPUs; GGML_VK_VISIBLE_DEVICES, OLLAMA_VULKAN=0 turns it off
topic::ollama::gpu::select     # CUDA_VISIBLE_DEVICES (UUIDs from nvidia-smi -L), ROCR_VISIBLE_DEVICES; -1 forces the CPU
topic::ollama::gpu::multi-gpu  # a model stays on one GPU if it fits, otherwise spreads across GPUs; OLLAMA_SCHED_SPREAD forces spreading
topic::ollama::gpu::num-gpu    # num_gpu: the number of layers offloaded to the GPU; 0 runs on the CPU only
topic::ollama::gpu::cpu-only   # CPU inference: num_thread, AVX/AVX2 builds (OLLAMA_LLM_LIBRARY), memory bandwidth bounds tokens per second
```

---

## Cloud and Web Search

```
topic::ollama::cloud::models      # cloud models: the :cloud tag (and the older -cloud suffix) run on ollama.com through the local CLI and API
topic::ollama::cloud::auth        # ollama signin for the local server; OLLAMA_API_KEY as Authorization: Bearer for https://ollama.com/api
topic::ollama::cloud::disable     # OLLAMA_NO_CLOUD=1 or disable_ollama_cloud in ~/.ollama/server.json keeps everything local
topic::ollama::cloud::usage       # GET /api/usage and /api/balance; plans and usage limits on ollama.com
topic::ollama::cloud::web-search  # web_search (query, max_results up to 10) and web_fetch (url → title, content, links); as tools for a model
```

---

## Troubleshooting

```
topic::ollama::debug::logs               # logs: ~/.ollama/logs/server.log (macOS), journalctl -u ollama (Linux), %LOCALAPPDATA%\Ollama\server.log, docker logs
topic::ollama::debug::debug-mode         # OLLAMA_DEBUG=1 for verbose server logs; OLLAMA_DEBUG_LOG_REQUESTS to log request bodies
topic::ollama::debug::gpu-not-used       # GPU not used: ollama ps shows 100% CPU; check the driver, the logs' GPU discovery, the container GPU flags
topic::ollama::debug::slow               # slow answers: CPU offload, a model too large, a large num_ctx, cold loads; measure with run --verbose
topic::ollama::debug::truncated-context  # forgetful or ignored instructions in long chats: the prompt exceeded num_ctx and was cut
topic::ollama::debug::connection         # connection refused: the server isn't running, OLLAMA_HOST differs between client and server, a container port isn't published
topic::ollama::debug::oom                # out-of-memory or load failures: a smaller quantization, a smaller num_ctx, a quantized KV cache, fewer parallel slots
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Ollama

Ollama decks fill up on `bloom::remember`: endpoint paths, CLI subcommands, environment variable names, and the
default port. They miss what running models locally actually demands: `bloom::apply` (write a Modelfile that bakes
in a system prompt and a larger context, call `/api/chat` with a JSON schema) and `bloom::analyze` (why is generation
slow, why does the model forget the start of a long chat, why does a remote client get connection refused). Most
real problems are memory problems, so cards that link `num_ctx`, quantization, and `ollama ps` output to speed and
quality transfer best.

| Level               | Example card type                                                                                      |
|---------------------|--------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What does `keep_alive: 0` do in an `/api/generate` request?                                            |
| `bloom::understand` | Why does raising `num_ctx` increase VRAM use even when the prompts stay short?                         |
| `bloom::apply`      | Write a Modelfile that derives from `llama3.2`, sets a system prompt, and raises the context to 16k    |
| `bloom::analyze`    | `ollama ps` shows `45%/55% CPU/GPU` and answers are slow — what is happening and what are three fixes? |
| `bloom::evaluate`   | For an app already on the `openai` client, should it call Ollama's `/v1` or the native API? Justify    |
