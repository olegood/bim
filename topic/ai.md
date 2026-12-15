# AI Tag Taxonomy

Tag taxonomy for Artificial Intelligence — fundamentals, deep learning theory,
LLMs, RAG, prompt engineering, agents, and the applied AI engineering stack.
Follows the `topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::ai` — all AI knowledge lives under this single root. Search with `tag:topic::ai*` to find every card
in the ecosystem.

**Scope:** Covers AI from first principles through production engineering: machine learning theory, data analysis
and feature engineering, deep learning, neural network architectures, classical NLP, large language models (training,
alignment, inference), retrieval-augmented generation, prompt engineering, fine-tuning, AI agents,
Hugging Face libraries, vector databases, evaluation, safety and responsible AI, and applied AI system design. The
PyTorch framework lives under `ai::pytorch`: tensors, autograd, `nn` modules, losses, optimizers, the training loop,
data loading, devices, serialization, PyTorch Lightning, distributed training, and deployment — the code-level API,
while the theory behind it (why batch norm works, what attention computes) stays in the general areas. It also covers
the hardware side: vendor-neutral GPU and parallelism concepts, and NVIDIA's AI stack (CUDA, NeMo, Triton, TensorRT,
RAPIDS) under `ai::nvidia`. Cloud ML services live in `aws.md`.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. `eval::metrics`, `feat::encoding`,
`dl::activation-functions`, `agent::memory`, the `llm::` areas, the NVIDIA product subtrees (`nvidia::nemo`,
`nvidia::triton`, `nvidia::rapids`), and every `pytorch::` area (`pytorch::tensor`, `pytorch::train`, …) use a third
level.

**Related files:**

- `spring.md` — `topic::spring::ai::*` owns Spring AI integration; this file keeps the vendor-neutral concepts behind it
- `python.md` — `topic::python::*` owns the Python language and its `python::ai::*` and `python::nn::*` overviews (`nn::pytorch-intro`, `nn::transfer-learning`); this file owns the AI concepts, the LLM library APIs, and PyTorch depth under `ai::pytorch::*`
- `langchain.md`, `langgraph.md` — `topic::langchain::*` owns the LangChain library in depth (models, loaders, splitters, vector stores, retrievers), `topic::langgraph::*` owns LangGraph; this file keeps vendor-neutral RAG and agent architecture
- `docker.md` — `topic::docker::*` owns containers and the Docker CLI; this file keeps NVIDIA's GPU-optimized NGC images
- `ollama.md` — `topic::ollama::*` owns Ollama itself (CLI, Modelfile, REST and compatible APIs, `OLLAMA_*` config, GPU and memory); this file keeps the theory behind its parameters (`llm::infer::*`) and self-hosting vs hosted APIs (`sysdesign::self-hosted`, `sysdesign::openai-compat`)
- `langfuse.md` — `topic::langfuse::*` owns Langfuse itself (tracing, evaluators, datasets and experiments, prompt management, AI Gateway); this file keeps the vendor-neutral side: evaluation theory (`eval-ai::*`), LLM system design (`sysdesign::observability`, `sysdesign::prompt-versioning`), and the gateway pattern (`llm-gateways`)

---

## Table of Contents

- [Machine Learning Fundamentals](#machine-learning-fundamentals)
- [Model Evaluation and Selection](#model-evaluation-and-selection)
- [Exploratory Data Analysis](#exploratory-data-analysis)
- [Feature Engineering](#feature-engineering)
- [Classical Algorithms](#classical-algorithms)
- [Deep Learning Fundamentals](#deep-learning-fundamentals)
- [Neural Network Architectures](#neural-network-architectures)
- [Training Dynamics](#training-dynamics)
- [Regularization and Generalization](#regularization-and-generalization)
- [Large Language Models — Architecture](#large-language-models--architecture)
- [Large Language Models — Training](#large-language-models--training)
- [Large Language Models — Inference](#large-language-models--inference)
- [Tokenization](#tokenization)
- [Classical NLP and Text Preprocessing](#classical-nlp-and-text-preprocessing)
- [Embeddings](#embeddings)
- [Prompt Engineering](#prompt-engineering)
- [Fine-tuning and Alignment](#fine-tuning-and-alignment)
- [Retrieval-Augmented Generation (RAG)](#retrieval-augmented-generation-rag)
- [Vector Databases](#vector-databases)
- [AI Agents](#ai-agents)
- [PyTorch — Tensors and Autograd](#pytorch--tensors-and-autograd)
- [PyTorch — Modules, Layers, and Losses](#pytorch--modules-layers-and-losses)
- [PyTorch — Optimizers and Training Loop](#pytorch--optimizers-and-training-loop)
- [PyTorch — Data, Devices, and Serialization](#pytorch--data-devices-and-serialization)
- [PyTorch — Transfer Learning, Vision, and Sequence Models](#pytorch--transfer-learning-vision-and-sequence-models)
- [PyTorch — Lightning, Distributed Training, and Deployment](#pytorch--lightning-distributed-training-and-deployment)
- [Hugging Face Libraries](#hugging-face-libraries)
- [AI Evaluation](#ai-evaluation)
- [AI Safety and Alignment](#ai-safety-and-alignment)
- [AI System Design](#ai-system-design)
- [Multimodal Models](#multimodal-models)
- [Accelerated Computing and Parallelism](#accelerated-computing-and-parallelism)
- [NVIDIA AI Stack](#nvidia-ai-stack)
- [Bloom's Guidance](#blooms-guidance)

---

## Machine Learning Fundamentals

```
topic::ai::ml::supervised               # supervised learning: labeled (X, y) pairs, learn f: X → y — classification, regression
topic::ai::ml::unsupervised             # unsupervised learning: no labels, find structure — clustering, dimensionality reduction, density estimation
topic::ai::ml::semi-supervised          # semi-supervised: few labeled + many unlabeled — self-training, pseudo-labels
topic::ai::ml::self-supervised          # self-supervised: labels derived from data itself — masked prediction, contrastive — pretraining paradigm
topic::ai::ml::reinforcement            # RL: agent, environment, state, action, reward, policy, value function
topic::ai::ml::ai-types                 # AI types and how they nest: AI ⊃ machine learning ⊃ deep learning ⊃ generative AI; rule-based systems vs learned models; statistical learning (linear and logistic regression, Naive Bayes, HMMs) vs deep learning
topic::ai::ml::generative-models        # generative vs discriminative models: discriminative learn p(y|x) to classify (spam, malware, fraud classifiers); generative learn p(x) or p(x, y) and sample new data (GANs, VAEs, diffusion models, LLMs)
topic::ai::ml::bias-variance            # bias-variance tradeoff: high bias = underfitting, high variance = overfitting — irreducible error
topic::ai::ml::no-free-lunch            # No Free Lunch theorem: no algorithm is best on all problems — domain knowledge matters
topic::ai::ml::curse-of-dimensionality # curse of dimensionality: distance metrics fail in high dims, data sparsity, volume grows exponentially
topic::ai::ml::iid-assumption           # i.i.d. assumption: train/test from same distribution — distribution shift breaks this
topic::ai::ml::inductive-bias           # inductive bias: assumptions built into model — CNN assumes spatial locality, Transformer assumes attention
topic::ai::ml::parametric-vs-nonpara   # parametric (fixed params, e.g. linear) vs non-parametric (params grow with data, e.g. KNN)
```

---

## Model Evaluation and Selection

```
topic::ai::eval::train-val-test         # train/val/test split: never touch test until final evaluation, val for hyperparameter search
topic::ai::eval::cross-validation       # k-fold CV: k splits, train on k-1, val on 1, average — better estimate for small datasets
topic::ai::eval::metrics::accuracy      # accuracy: (TP+TN)/total — misleading for imbalanced classes
topic::ai::eval::metrics::precision     # precision: TP/(TP+FP) — of all predicted positives, how many are correct?
topic::ai::eval::metrics::recall        # recall (sensitivity): TP/(TP+FN) — of all actual positives, how many found?
topic::ai::eval::metrics::f1            # F1: harmonic mean of precision and recall — single metric for precision-recall tradeoff
topic::ai::eval::metrics::auc-roc       # AUC-ROC: area under TPR vs FPR curve — threshold-independent classification quality
topic::ai::eval::metrics::rmse          # RMSE: root mean squared error — regression, penalizes large errors more than MAE
topic::ai::eval::metrics::map           # mAP (mean average precision): information retrieval, object detection evaluation
topic::ai::eval::metrics::averaging     # multi-class averaging of precision/recall/F1: macro (classes equal), micro (samples equal), weighted
topic::ai::eval::confusion-matrix       # confusion matrix: TP, TN, FP, FN — full picture of classifier performance
topic::ai::eval::calibration            # calibration: predicted probability = actual frequency — reliability diagram, Platt scaling, temperature scaling
topic::ai::eval::hyperparameter-search  # hyperparameter search: grid search, random search, Bayesian optimization (Optuna)
topic::ai::eval::learning-curve         # learning curve: plot train/val loss vs training size or epochs — diagnose bias/variance
topic::ai::eval::ablation              # ablation study: remove one component at a time to measure its contribution — required in research
topic::ai::eval::baseline               # baseline: compare against a simple model or the un-fine-tuned LLM first
topic::ai::eval::hypothesis             # hypothesis-driven experiments: define a specific, falsifiable question before running
topic::ai::eval::experiment-tracking    # experiment tracking: MLflow, Weights & Biases — log hyperparameters, metrics, artifacts; compare runs
```

---

## Exploratory Data Analysis

```
topic::ai::eda::concept            # EDA: inspect distributions, relationships, and anomalies before modeling
topic::ai::eda::data-types         # data types: structured (tables, fixed schema), semi-structured (JSON, XML, logs — tagged, flexible schema), unstructured (text, images, audio, video) — each needs its own preparation
topic::ai::eda::descriptive-stats  # descriptive statistics: mean, median, mode, std, percentiles — describe() in pandas/cuDF
topic::ai::eda::correlation        # correlation: Pearson (linear), Spearman (rank) — correlation matrix, multicollinearity check
topic::ai::eda::histogram          # histogram: distribution of a single feature — bin choice changes the interpretation
topic::ai::eda::scatter            # scatter plot: relationship between two numeric features — spot non-linear relationships
topic::ai::eda::matplotlib-seaborn # matplotlib / seaborn: core Python plotting — sns.pairplot for multi-feature EDA, heatmaps
topic::ai::eda::profiling          # ydata-profiling (formerly pandas-profiling): auto-generate a full EDA report from a DataFrame
```

---

## Feature Engineering

```
topic::ai::feat::normalisation          # normalization: min-max to [0,1]; standardization (z-score): zero mean, unit variance
topic::ai::feat::encoding::one-hot      # one-hot encoding: categorical → binary vector, no ordinal relationship assumed
topic::ai::feat::encoding::ordinal      # ordinal encoding: categorical → integer when order exists (cold=0, warm=1, hot=2)
topic::ai::feat::encoding::target       # target encoding: replace category with mean target value — leakage risk, use CV
topic::ai::feat::missing-values         # missing value strategies: drop, mean/median/mode imputation, model-based, flag missing
topic::ai::feat::feature-selection      # feature selection: filter (correlation), wrapper (RFE), embedded (L1 regularization)
topic::ai::feat::dimensionality         # PCA: linear projection maximizing variance, eigendecomposition, explained variance ratio
topic::ai::feat::class-imbalance        # class imbalance: oversample minority (SMOTE), undersample majority, class weights, change metric
topic::ai::feat::preprocessing          # preprocessing: handle missing values and outliers, encode categoricals, scale numerics
topic::ai::feat::outliers               # outliers: detect with IQR or z-score; clip, remove, or transform
topic::ai::feat::encoding               # categorical encoding choice: one-hot, ordinal, label; high cardinality → target encoding or embeddings
```

---

## Classical Algorithms

```
topic::ai::classical::linear-reg        # linear regression: OLS, gradient descent, closed form β = (X^T X)^{-1} X^T y
topic::ai::classical::logistic-reg      # logistic regression: sigmoid, binary cross-entropy, decision boundary, regularization (C)
topic::ai::classical::svm               # SVM: maximum margin hyperplane, kernel trick (RBF, polynomial), soft margin (C), SVR
topic::ai::classical::decision-tree     # decision tree: information gain (entropy), Gini impurity, max_depth, pruning
topic::ai::classical::random-forest     # random forest: bagging + feature subset, reduces variance, OOB error, feature importance
topic::ai::classical::gradient-boosting # gradient boosting: sequential trees on residuals, XGBoost/LightGBM/CatBoost — often best tabular
topic::ai::classical::knn               # KNN: k nearest neighbors, distance metric, lazy learner, scales poorly
topic::ai::classical::naive-bayes       # Naive Bayes: conditional independence assumption, fast, good baseline for text
topic::ai::classical::k-means           # k-means clustering: assign → update centroids, k choice (elbow, silhouette), sensitivity to init
topic::ai::classical::pca               # PCA: principal component analysis, linear dimensionality reduction, orthogonal components
topic::ai::classical::xgboost           # XGBoost: regularized gradient boosting, tree pruning, second-order gradients, column subsampling
```

---

## Deep Learning Fundamentals

```
topic::ai::dl::neuron                   # artificial neuron: weighted sum + bias → activation function → output — the perceptron uses a step activation
topic::ai::dl::universal-approximation  # universal approximation theorem: single hidden layer with enough neurons can approximate any function
topic::ai::dl::backpropagation          # backpropagation: chain rule applied to computational graph — reverse-mode autodiff
topic::ai::dl::chain-rule               # chain rule: ∂L/∂W = ∂L/∂y · ∂y/∂W — the mathematical foundation of backprop
topic::ai::dl::gradient-descent         # gradient descent: W ← W - η∇L — step in direction of steepest descent
topic::ai::dl::sgd-vs-batch             # full batch (stable, slow), mini-batch (noisy, efficient), stochastic (very noisy) — mini-batch standard
topic::ai::dl::learning-rate            # learning rate η: most important hyperparameter — too high = diverge, too low = slow
topic::ai::dl::vanishing-gradient       # vanishing gradient: gradients → 0 in deep nets with sigmoid/tanh — solved by ReLU, BatchNorm, ResNet
topic::ai::dl::exploding-gradient       # exploding gradient: gradients → ∞ — solved by gradient clipping, careful init
topic::ai::dl::weight-init              # weight initialization: Xavier (tanh), He (ReLU) — prevents vanishing/exploding at init
topic::ai::dl::activation-functions     # activations: ReLU, GELU, SiLU (Swish), Mish — GELU standard in Transformers
topic::ai::dl::activation-functions::relu # ReLU: max(0, x) — dying ReLU problem; fixed by LeakyReLU, ELU, GELU
topic::ai::dl::activation-functions::gelu # GELU (Gaussian Error Linear Unit): smooth non-linearity — default in Transformers (BERT, GPT)
topic::ai::dl::depth-vs-width           # depth vs width: deep networks extract hierarchical features, wide networks have more capacity per layer
topic::ai::dl::loss-functions             # loss functions: MSE (regression), cross-entropy (classification, next-token prediction), KL divergence (distributions)
```

---

## Neural Network Architectures

```
topic::ai::arch::mlp                    # MLP (Multi-Layer Perceptron): fully connected layers, tabular data, baseline
topic::ai::arch::cnn                    # CNN: local receptive field, weight sharing, translation invariance — images, audio
topic::ai::arch::rnn                    # RNN: sequential, vanishing gradient — replaced by Transformers for most tasks
topic::ai::arch::lstm                   # LSTM: long short-term memory, forget/input/output gates, cell state highway
topic::ai::arch::transformer            # Transformer: attention is all you need, encoder-decoder, scales with data and compute
topic::ai::arch::encoder-only           # encoder-only (BERT): bidirectional context, NLU tasks — classification, NER, Q&A
topic::ai::arch::decoder-only           # decoder-only (GPT): causal/autoregressive, NLG tasks — text generation, LLMs
topic::ai::arch::encoder-decoder        # encoder-decoder (T5, BART): seq2seq — translation, summarization, Q&A
topic::ai::arch::unet                   # U-Net: encoder-decoder with skip connections, segmentation — pixel-level predictions
topic::ai::arch::gan                    # GAN: generator + discriminator adversarial training, mode collapse problem
topic::ai::arch::vae                    # VAE: encoder → latent distribution, decoder samples → reconstruction + KL loss
topic::ai::arch::diffusion              # diffusion model: forward noise → reverse denoise (U-Net + noise schedule) — DALL-E, Stable Diffusion
topic::ai::arch::vit                    # Vision Transformer (ViT): patches as tokens, positional embedding, attention on image
topic::ai::arch::resnet                 # ResNet: skip connections, F(x)+x — enables 100+ layer training, ImageNet dominant
topic::ai::arch::moe                    # Mixture of Experts (MoE): sparse routing, only k experts activated per token — GPT-4, Mixtral
topic::ai::arch::choosing               # architecture choice: MLP (tabular), CNN (images), RNN/LSTM (short sequences, legacy), Transformer (sequences at scale, LLMs)
topic::ai::arch::encoder-vs-decoder     # encoder vs decoder stacks: bidirectional attention (BERT, understanding) vs causal attention (GPT, generation)
```

---

## Training Dynamics

```
topic::ai::training::loss-landscape     # loss landscape: convex (linear) vs non-convex (DL) — local minima, saddle points
topic::ai::training::momentum           # momentum: accumulate gradient history, escape local minima, smooth updates — β=0.9 typical
topic::ai::training::adaptive-lr        # adaptive LR: Adam, AdaGrad, RMSProp — per-parameter learning rates
topic::ai::training::lr-schedule        # LR schedules: constant, step decay, cosine annealing, warmup + decay — cosine standard for LLMs
topic::ai::training::batch-size         # batch size: larger = more stable gradients, less noise, more memory — diminishing returns past ~1024
topic::ai::training::epoch              # epoch: one full pass over the training set; iterations per epoch = samples / batch size; more epochs fit the training data closer until validation loss turns up — early stopping
topic::ai::training::warmup             # learning rate warmup: start small, ramp up — stabilizes Transformer training, prevents early divergence
topic::ai::training::gradient-flow      # gradient flow: healthy gradients — neither vanishing nor exploding — monitor via grad norm
topic::ai::training::loss-curves        # reading loss curves: train/val diverge = overfitting, both high = underfitting, spikes = LR issue
topic::ai::training::checkpointing      # checkpointing: save model at best val loss, enables resume — essential for long runs
topic::ai::training::optimisers         # optimizers: SGD, SGD + momentum, Adam, AdamW — update rules, and which is the default where
```

---

## Regularization and Generalization

```
topic::ai::reg::l1-l2                   # L1 (sparse weights, feature selection) vs L2 (small weights, weight decay) — L1 = lasso, L2 = ridge
topic::ai::reg::dropout                 # dropout: randomly zero p fraction of neurons during training — implicit ensemble
topic::ai::reg::early-stopping          # early stopping: stop when val loss stops improving — patience parameter
topic::ai::reg::data-augmentation       # data augmentation: random transforms, mixup, cutmix; text: back-translation, paraphrasing — effectively increase dataset size
topic::ai::reg::batch-normalisation     # batch norm: normalize activations per batch, learnable shift/scale — training stabilizer
topic::ai::reg::layer-normalisation     # layer norm: normalize per sample over features — preferred in Transformers (no batch dependency)
topic::ai::reg::weight-decay            # weight decay: L2 penalty in optimizer, AdamW decoupled — shrink weights toward zero
topic::ai::reg::mixup                   # mixup: interpolate (x_a, x_b) and (y_a, y_b) — smooth decision boundaries, reduces overconfidence
topic::ai::reg::concept                 # regularization: constrain the model to reduce overfitting — penalties (L1/L2), dropout, normalization, early stopping
topic::ai::reg::overfitting             # overfitting: train loss falls while validation loss rises — remedies: more data, regularization, early stopping, smaller model
```

---

## Large Language Models — Architecture

```
topic::ai::llm::arch::transformer-core  # Transformer: token embeddings + positional encoding → stacked decoder blocks → output logits
topic::ai::llm::arch::attention-maths   # scaled dot-product attention: softmax(QK^T/√d_k)V — why √d_k (prevents softmax saturation)
topic::ai::llm::arch::multihead         # multi-head attention: h parallel attention heads, concat + project — diverse relationship types
topic::ai::llm::arch::causal-mask       # causal (autoregressive) mask: token i can only attend to tokens ≤ i — prevents future leakage
topic::ai::llm::arch::kv-cache          # KV cache: cache Key and Value tensors from previous tokens during inference — O(n) memory cost
topic::ai::llm::arch::positional-enc    # positional encoding: absolute (sin/cos), relative, rotary (RoPE), ALiBi — LLMs mostly use RoPE
topic::ai::llm::arch::ffn              # feed-forward network in Transformer: 2-layer MLP, 4× expansion, applied per-token — stores factual knowledge
topic::ai::llm::arch::layer-norm-pos    # pre-norm vs post-norm: pre-LayerNorm (x + SubLayer(LN(x))) more stable — modern LLMs use pre-norm
topic::ai::llm::arch::context-window    # context window: max tokens model can attend to — 4K (GPT-3.5) to 1M+ (Gemini 1.5)
topic::ai::llm::arch::moe-llm          # MoE in LLMs: sparse expert routing, Mixtral 8×7B — parameters vs active parameters distinction
topic::ai::llm::arch::gqa              # Grouped Query Attention (GQA): fewer KV heads than Q heads, MQA = one KV head — reduce KV cache memory (Llama 2, Mistral)
topic::ai::llm::arch::self-attention    # self-attention: every token attends to every other token of the same sequence — long-range dependencies, O(n²) cost
topic::ai::llm::arch::cross-attention   # cross-attention: decoder queries attend to encoder keys/values — encoder-decoder (seq2seq) models
topic::ai::llm::arch::residual          # residual connections: x + SubLayer(x) around attention and FFN — gradient highway that keeps deep stacks trainable
topic::ai::llm::arch::parameter-count   # parameter count: 7B, 13B, 70B — weights memory ≈ params × bytes per param (BF16 = 2 bytes); drives GPU count
topic::ai::llm::families                # LLM families: open (Llama, Mistral, Falcon, Gemma, Phi) vs commercial (GPT-4, Claude, Gemini)
topic::ai::llm::slm                     # small language models (SLMs): a few billion parameters or fewer (Phi, Gemma, Llama 3.2 1B/3B) — run on-device or on one GPU, cheap to fine-tune and serve, narrower knowledge than LLMs
topic::ai::llm::context-vs-params       # in-context vs parametric knowledge: facts in the prompt vs facts in the weights — RAG bridges the gap
```

---

## Large Language Models — Training

```
topic::ai::llm::train::pretraining      # pretraining: next-token prediction on web-scale text, billions of tokens, massive compute
topic::ai::llm::train::scaling-laws     # scaling laws: loss falls predictably with params, data, compute (Kaplan); Chinchilla: scale params and data equally — N_opt ∝ C^{0.5}
topic::ai::llm::train::compute-budget   # compute budget: FLOPs ≈ 6 × N × D (params × tokens) — plan training before starting
topic::ai::llm::train::data-quality     # data quality: filtering, deduplication, domain mixing ratios — more important than quantity
topic::ai::llm::train::instruct-tuning  # instruction tuning (SFT): fine-tune on (instruction, response) pairs — makes model follow instructions
topic::ai::llm::train::rlhf            # RLHF: SFT → reward model from human preferences → PPO/REINFORCE to align LLM — ChatGPT approach
topic::ai::llm::train::dpo             # DPO (Direct Preference Optimization): no reward model, optimize preference pairs directly — simpler than RLHF
topic::ai::llm::train::constitutional-ai # Constitutional AI (CAI): model critiques itself using a constitution, less human labeling
topic::ai::llm::train::data-mixture    # data mixture: web (CommonCrawl), books, code, Wikipedia — recipe affects capabilities
topic::ai::llm::train::objectives         # pretraining objectives: causal LM, next-token prediction (GPT) vs masked LM (BERT)
topic::ai::llm::train::emergent-abilities # emergent abilities: capabilities that appear abruptly at scale (few-shot learning, arithmetic)
topic::ai::llm::train::reward-model       # reward model: trained on human preference rankings, predicts a scalar reward for a response — RLHF stage 2
topic::ai::llm::train::ppo                # PPO (Proximal Policy Optimization): RLHF stage 3 — update the policy LLM to maximize reward while staying close to SFT
topic::ai::llm::train::kl-penalty         # KL penalty: divergence from the SFT reference model subtracted from the reward — limits drift and reward hacking
topic::ai::llm::train::preference-data    # preference data: (prompt, chosen, rejected) responses ranked by humans — its quality caps reward model accuracy
topic::ai::llm::train::dpo-vs-ppo         # DPO vs PPO: DPO has no reward model or RL loop, simpler and stabler; PPO more expressive but costly to tune
```

---

## Large Language Models — Inference

```
topic::ai::llm::infer::temperature      # temperature: scale logits before softmax — T→0 greedy, T→∞ uniform, T=0.7 creative writing
topic::ai::llm::infer::top-k           # top-k sampling: sample from k most likely tokens — truncates long tail
topic::ai::llm::infer::top-p           # top-p (nucleus sampling): sample from smallest set whose cumulative probability ≥ p
topic::ai::llm::infer::greedy          # greedy decoding: argmax at each step — deterministic, often suboptimal (local maxima)
topic::ai::llm::infer::beam-search     # beam search: keep top-k hypotheses at each step — better than greedy, slower than sampling
topic::ai::llm::infer::repetition-penalty # repetition penalty: reduce probability of already-generated tokens — prevents loops
topic::ai::llm::infer::kv-cache        # KV cache during inference: store past keys/values, only process new token each step — O(1) per step
topic::ai::llm::infer::speculative     # speculative decoding: small draft model generates tokens, large model verifies in parallel — 2-3× speedup
topic::ai::llm::infer::quantisation    # quantization: INT8, INT4 weights — reduce memory/latency, slight quality loss (bitsandbytes, GGUF)
topic::ai::llm::infer::batching        # continuous batching (iteration-level): add new requests mid-generation — vLLM's contribution
topic::ai::llm::infer::vllm            # vLLM: PagedAttention — virtual memory for KV cache, eliminates fragmentation, high throughput
topic::ai::llm::infer::throughput-vs-latency # throughput (tokens/sec/batch) vs latency (time to first token) — different optimization targets
topic::ai::llm::infer::autoregressive       # autoregressive generation: predict a token, append it, repeat until a stop token or max_new_tokens
topic::ai::llm::infer::sampling             # choosing a decoding strategy: greedy, beam search, top-k, top-p — quality and determinism vs diversity
topic::ai::llm::infer::quantisation-methods # quantization methods: PTQ (post-training) vs QAT (quantization-aware training); GPTQ, AWQ for LLM weights
topic::ai::llm::infer::pruning          # pruning: remove low-magnitude weights (unstructured sparsity) or whole heads, neurons, or layers (structured) — smaller, faster model; SparseGPT, Wanda; fine-tune afterwards to recover accuracy
topic::ai::llm::infer::constrained-decoding # constrained decoding: mask tokens so output follows a grammar or JSON schema (outlines, guidance)
```

---

## Tokenization

```
topic::ai::tokenise::subword            # subword tokenization: balance between character (too long) and word (OOV) — BPE, WordPiece, SentencePiece
topic::ai::tokenise::bpe                # BPE (Byte Pair Encoding): merge most frequent adjacent pair iteratively — GPT tokenizer
topic::ai::tokenise::wordpiece          # WordPiece: like BPE but maximizes likelihood — BERT tokenizer, ## prefix for subwords
topic::ai::tokenise::sentencepiece      # SentencePiece: language-agnostic, treats text as raw bytes — T5, LLaMA
topic::ai::tokenise::vocab-size         # vocabulary size: 32K-100K tokens typical — tradeoff: large vocab = shorter sequences = more embedding params
topic::ai::tokenise::special-tokens     # special tokens: [CLS], [SEP], [PAD], [MASK] (BERT), <|im_start|> (ChatML), <eos> — model-specific
topic::ai::tokenise::tokenisation-issues # tokenization gotchas: space before word, digits split, non-English inefficiency, adversarial tokens
```

---

## Classical NLP and Text Preprocessing

Pre-LLM text processing; subword tokenization for LLMs is under Tokenization.

```
topic::ai::nlp::tokenisation      # word tokenization: split text into words and punctuation before classical NLP processing (NLTK, spaCy)
topic::ai::nlp::lowercasing       # lowercasing: shrinks the vocabulary, loses case signals (proper nouns, acronyms) — task-dependent
topic::ai::nlp::stop-words        # stop-word removal: drop high-frequency low-information words (the, is, at)
topic::ai::nlp::stemming          # stemming: rule-based suffix stripping (Porter, Snowball) — fast but crude (running → run, studies → studi)
topic::ai::nlp::lemmatisation     # lemmatization: morphological analysis to the dictionary form (better → good) — slower, more accurate
topic::ai::nlp::stemming-vs-lemma # stemming vs lemmatization: stemming for speed and recall, lemmatization for precision and quality
topic::ai::nlp::pos-tagging       # POS tagging: part-of-speech labels (noun, verb, adjective) — needed for lemmatization and parsing
topic::ai::nlp::ner               # NER (named entity recognition): find people, organizations, dates, locations in text
topic::ai::nlp::tfidf             # TF-IDF: term frequency × inverse document frequency — classic sparse feature for text classification
```

---

## Embeddings

```
topic::ai::embed::concept               # embedding: dense vector representation of discrete token — captures semantic relationships
topic::ai::embed::word2vec              # Word2Vec: skip-gram (word → context) and CBOW (context → word); GloVe, FastText — static, pre-Transformer era
topic::ai::embed::contextual            # contextual embeddings: BERT — same word has different vector depending on context
topic::ai::embed::sentence              # sentence embeddings: encode entire sentence to fixed vector — SentenceTransformers, E5, BGE
topic::ai::embed::similarity            # cosine similarity: dot product / (|a| × |b|) — measure semantic similarity, range [-1, 1]
topic::ai::embed::dimensions            # embedding dimensions: 768 (BERT), 1536 (text-embedding-3-small), 3072 (text-embedding-3-large)
topic::ai::embed::matryoshka            # Matryoshka Representation Learning (MRL): truncate embedding to any size — flexibility/cost tradeoff
topic::ai::embed::biencoder-crossencoder # bi-encoder (fast, approximate) vs cross-encoder (slow, accurate) — retrieval vs reranking
```

---

## Prompt Engineering

```
topic::ai::prompt::zero-shot            # zero-shot: task description only, no examples — relies on pretraining and instruction tuning
topic::ai::prompt::few-shot             # few-shot: include examples in prompt (one-shot = one example), implicit in-context learning — order of examples matters
topic::ai::prompt::chain-of-thought     # Chain-of-Thought (CoT): "think step by step" — elicits reasoning, improves complex tasks
topic::ai::prompt::zero-shot-cot        # zero-shot CoT: just add "Let's think step by step" — surprisingly effective
topic::ai::prompt::self-consistency     # self-consistency: sample multiple CoT paths, majority vote — more accurate than single sample
topic::ai::prompt::tree-of-thought      # Tree of Thought (ToT): explore multiple reasoning paths, backtrack — for complex planning
topic::ai::prompt::role                 # role prompting: "You are an expert in..." — sets persona, improves domain performance
topic::ai::prompt::system-message       # system message: persistent instructions before conversation — personality, constraints, format
topic::ai::prompt::message-roles        # message roles: system (operator instructions), user (end-user input), assistant (model turns), tool (tool results) — the role sets how far the model trusts the text
topic::ai::prompt::template             # prompt template: fixed instructions with placeholders for user input and context (f-strings, Jinja) — consistent prompts, user input confined to a slot
topic::ai::prompt::output-format        # output format: specify JSON/XML/markdown, give schema — improves parsability
topic::ai::prompt::negative-prompting   # negative instructions: "Do not..." — less reliable than positive framing, better to redirect
topic::ai::prompt::prompt-injection     # prompt injection: malicious input overrides system prompt — sanitize user input, use delimiters
topic::ai::prompt::jailbreak            # jailbreak: circumvent safety guidelines via roleplay, hypotheticals — adversarial robustness
topic::ai::prompt::context-stuffing     # context stuffing: fill context window with relevant info — brute-force RAG alternative for short docs
topic::ai::prompt::delimiters           # delimiters: use XML tags, triple backticks to separate instructions from user input — prevent injection
topic::ai::prompt::structured-output    # structured output / JSON mode: force JSON-parseable output — OpenAI response_format, outlines library
topic::ai::context-engineering          # context engineering: curate everything in the context window — system prompt, tools, retrieved documents, memory, message history — not just the prompt wording
topic::ai::prompt::clear-instructions   # clear instructions: action verbs, explicit constraints, format specification — what instruction-following needs
```

---

## Fine-tuning and Alignment

```
topic::ai::finetune::sft                # Supervised Fine-Tuning (SFT): train on (instruction, response) pairs, low learning rate
topic::ai::finetune::lora               # LoRA (Low-Rank Adaptation): freeze base model, train small A×B matrices — 90% fewer params
topic::ai::finetune::qlora              # QLoRA: 4-bit quantized base + LoRA adapters — fine-tune 70B on consumer GPU
topic::ai::finetune::peft               # PEFT (Parameter-Efficient Fine-Tuning): LoRA, prefix tuning, prompt tuning, adapter layers
topic::ai::finetune::full-finetune      # full fine-tuning: update all weights, expensive, catastrophic forgetting risk
topic::ai::finetune::catastrophic-forgetting # catastrophic forgetting: fine-tuning erases general capabilities — mix general + specific data
topic::ai::finetune::when-to-finetune   # when to fine-tune: when prompt engineering + RAG insufficient — format/style/domain specialization
topic::ai::finetune::data-requirements  # fine-tuning data: 100s to 1000s examples often sufficient for SFT — quality >> quantity
topic::ai::finetune::rlhf               # RLHF: Reward Model from human preferences + PPO to maximize reward — alignment technique
topic::ai::finetune::dpo                # DPO: chosen/rejected response pairs, implicit reward — simpler, often comparable to RLHF
topic::ai::finetune::orpo               # ORPO: SFT + preference alignment in single loss — no reference model needed
topic::ai::finetune::merge              # model merging: merge fine-tuned LoRA into base (merge_and_unload), SLERP for model soup
topic::ai::finetune::lora-rank          # LoRA rank r: low r = few parameters, r = 4–16 typical; higher r captures more adaptation capacity
topic::ai::finetune::lora-alpha         # LoRA alpha: ΔW scaled by α/r — controls the adapter's effective learning rate
topic::ai::finetune::prompt-tuning      # prompt tuning: learn continuous soft-prompt embeddings; only the prompt embeddings are updated
topic::ai::finetune::prefix-tuning      # prefix tuning: trainable prefix vectors prepended to K, V in every layer — more expressive than prompt tuning
topic::ai::finetune::adapter            # adapter layers: small bottleneck MLPs inserted between Transformer sub-layers; base weights frozen
topic::ai::finetune::hyperparams        # fine-tuning hyperparameters: learning rate (1e-5–5e-5), batch size, epochs (1–3), warmup steps
topic::ai::finetune::overfitting        # overfitting in fine-tuning: validation loss rises while train loss falls — fewer epochs, more or augmented data
```

---

## Retrieval-Augmented Generation (RAG)

```
topic::ai::rag::why                     # why RAG: LLMs have stale knowledge, hallucinate facts — ground answers in retrieved documents
topic::ai::rag::pipeline               # basic RAG pipeline: query → embed → vector search → retrieve chunks → augment prompt → generate
topic::ai::rag::chunking               # chunking: fixed-size, sentence, semantic, recursive — chunk size vs overlap tradeoffs
topic::ai::rag::chunk-size             # chunk size: too small = no context, too large = noise — 256-1024 tokens typical, overlap 10-20%
topic::ai::rag::embedding-model        # embedding model choice: domain-specific > general, multilingual if needed, dimension tradeoff
topic::ai::rag::retrieval              # retrieval: dense (vector similarity) + sparse (BM25 keyword) + hybrid (reciprocal rank fusion)
topic::ai::rag::reranking              # reranking: cross-encoder rerank top-K results — more accurate than bi-encoder, slower
topic::ai::rag::query-rewriting        # query rewriting: HyDE (hypothetical document embeddings), multi-query, step-back prompting
topic::ai::rag::contextual-compression # contextual compression: extract only relevant parts of retrieved chunks before injecting
topic::ai::rag::parent-child           # parent-child chunking: retrieve small child chunks, pass large parent for context
topic::ai::rag::metadata-filtering     # metadata filtering: filter by date, source, author before vector search — reduce search space
topic::ai::rag::self-rag              # Self-RAG: model decides whether to retrieve, critiques own output — more dynamic than fixed pipeline
topic::ai::rag::corrective-rag         # Corrective RAG (CRAG): assess retrieval quality, web search fallback if low confidence
topic::ai::rag::graphrag               # GraphRAG: extract entity-relation graph, community detection, graph traversal for context
topic::ai::rag::evaluation             # RAG evaluation: context relevance, faithfulness (answer grounded in context), answer relevance — RAGAS
topic::ai::rag::hallucination          # hallucination in RAG: model ignores retrieved context, fabricates — faithfulness metric, citation prompting
```

---

## Vector Databases

```
topic::ai::vectordb::purpose           # vector database: store and similarity-search high-dimensional embeddings efficiently
topic::ai::vectordb::ann               # ANN (Approximate Nearest Neighbor): exact NN is O(n), ANN trades accuracy for speed
topic::ai::vectordb::hnsw              # HNSW (Hierarchical Navigable Small World): graph-based ANN, high recall, high memory — Qdrant, Weaviate
topic::ai::vectordb::ivf               # IVF (Inverted File Index): cluster centroids, search nearby clusters — Faiss default
topic::ai::vectordb::pq                # Product Quantization: compress vectors, reduces memory significantly, recall tradeoff
topic::ai::vectordb::similarity-metrics # cosine similarity, dot product (normalized = cosine), Euclidean (L2) — choose at index creation time
topic::ai::vectordb::filtering         # metadata filtering: pre-filter (exact, slow on big filter) vs post-filter (may return < k) vs inline
topic::ai::vectordb::options           # vector DB options: Pinecone (managed), Qdrant (OSS, Rust), Weaviate (hybrid), Milvus, pgvector (Postgres), Chroma (local), FAISS (library)
topic::ai::vectordb::sparse-dense      # sparse+dense hybrid: BM25 sparse index + dense vectors, reciprocal rank fusion — best retrieval quality
topic::ai::vectordb::embedding-update  # re-embedding on model change: invalidate all embeddings when switching embedding model
```

---

## AI Agents

```
topic::ai::agent::concept              # AI agent: LLM + tools + memory + planning loop — acts on environment, not just responds
topic::ai::agent::react               # ReAct (Reasoning + Acting): Thought → Action → Observation loop — grounded, interpretable
topic::ai::agent::tool-use            # tool calling (function calling): LLM selects tool + args, runtime executes, result returned
topic::ai::agent::tool-definition     # tool definition: name, description, JSON schema for arguments — description quality determines use
topic::ai::agent::planning            # planning: task decomposition, subtask sequencing — ReAct, Plan-and-Execute, LLM+P
topic::ai::agent::memory::types       # agent memory types: in-context (working), external (RAG), episodic (past interactions), semantic (knowledge)
topic::ai::agent::memory::external    # external memory: store past actions/results in vector DB, retrieve relevant history
topic::ai::agent::multi-agent         # multi-agent: orchestrator + specialized subagents — parallelism, specialization, peer review
topic::ai::agent::reflection          # reflection: agent reviews its own output, critiques, revises — Reflexion framework
topic::ai::agent::self-critique       # self-critique prompt: "Review your answer. Is it correct? What could be improved?" — metacognition
topic::ai::agent::hitl                # Human-in-the-Loop (HITL): pause for human approval on irreversible actions — safe autonomy
topic::ai::agent::failure-modes       # agent failure modes: tool misuse, infinite loops, hallucinated tool args, scope creep
topic::ai::agent::evaluation          # agent evaluation: task completion rate, tool call accuracy, cost per task, trajectory analysis
topic::ai::agents::adlc               # ADLC (agent development lifecycle): scope, build, evaluate, deploy, monitor, iterate — evals and guardrails gate every release
```

---

## PyTorch — Tensors and Autograd

The PyTorch framework API: how to code it. The concepts behind it live in the general areas above.

```
topic::ai::pytorch::tensor::creation         # torch.tensor(), zeros(), ones(), rand(), randn(), arange(), linspace(), eye()
topic::ai::pytorch::tensor::dtype            # dtype: float32 (default), float16, bfloat16, int64, bool — .to(dtype), .float(), .long()
topic::ai::pytorch::tensor::shape            # .shape, .size(), .ndim, .numel() — inspecting tensor dimensions
topic::ai::pytorch::tensor::reshape          # .view() (contiguous required), .reshape() (always works), .contiguous()
topic::ai::pytorch::tensor::squeeze          # .squeeze() (remove dim=1), .unsqueeze(dim) (add dim=1), .flatten(), .ravel()
topic::ai::pytorch::tensor::indexing         # indexing: basic [], slice, boolean mask, fancy index, gather, index_select
topic::ai::pytorch::tensor::ops              # element-wise: +, -, *, /, torch.add, torch.mul, torch.pow, torch.sqrt
topic::ai::pytorch::tensor::matmul           # matrix multiply: torch.mm (2D), torch.bmm (batched), @ operator, torch.matmul (broadcast)
topic::ai::pytorch::tensor::reduction        # reduction: .sum(), .mean(), .max(), .min(), .std(), .var(), dim and keepdim args
topic::ai::pytorch::tensor::cat-stack        # torch.cat (concatenate along existing dim), torch.stack (create new dim)
topic::ai::pytorch::tensor::numpy-bridge     # .numpy() (CPU tensor → ndarray, shares memory), torch.from_numpy() — zero copy
topic::ai::pytorch::tensor::contiguous       # contiguous memory: .is_contiguous(), .contiguous() — required before .view()
topic::ai::pytorch::tensor::clone-detach     # .clone() (deep copy, keeps grad_fn), .detach() (no grad), .clone().detach() (safe copy)
topic::ai::pytorch::autograd::requires-grad  # requires_grad=True: tensor participates in autograd graph
topic::ai::pytorch::autograd::backward       # loss.backward(): compute gradients via reverse-mode auto-differentiation
topic::ai::pytorch::autograd::grad           # tensor.grad: accumulated gradient after backward, += on repeated calls — zero_grad() first
topic::ai::pytorch::autograd::no-grad        # torch.no_grad(): disable gradient tracking — inference, reduces memory
topic::ai::pytorch::autograd::inference      # torch.inference_mode(): stronger than no_grad, no version tracking — fastest inference
topic::ai::pytorch::autograd::retain-graph   # loss.backward(retain_graph=True): keep graph for multiple backward passes
topic::ai::pytorch::autograd::grad-fn        # tensor.grad_fn: the function that created this tensor — trace computational graph
topic::ai::pytorch::autograd::custom-grad    # torch.autograd.Function: custom forward/backward, ctx.save_for_backward
```

---

## PyTorch — Modules, Layers, and Losses

```
topic::ai::pytorch::nn::module              # nn.Module: base class, __init__ registers parameters, forward() defines computation
topic::ai::pytorch::nn::parameters          # model.parameters(): generator of all learnable tensors — pass to optimizer
topic::ai::pytorch::nn::named-parameters    # model.named_parameters(): (name, param) pairs — inspect/freeze by name
topic::ai::pytorch::nn::state-dict          # model.state_dict(): OrderedDict of parameter tensors — save/load
topic::ai::pytorch::nn::load-state-dict     # model.load_state_dict(state_dict, strict=True) — strict=False for partial load
topic::ai::pytorch::nn::sequential          # nn.Sequential: ordered container, forward passes through each module in sequence
topic::ai::pytorch::nn::module-list-dict    # nn.ModuleList, nn.ModuleDict: containers that register submodules — use instead of plain list
topic::ai::pytorch::nn::buffer              # register_buffer(): non-parameter tensor (e.g. running mean) — moves with .to(device)
topic::ai::pytorch::nn::forward             # forward(): never call directly, use model(x) which triggers hooks + forward
topic::ai::pytorch::nn::hooks               # register_forward_hook, register_backward_hook — inspect activations and gradients
topic::ai::pytorch::layer::linear           # nn.Linear(in, out, bias=True): y = xW^T + b — fully connected layer
topic::ai::pytorch::layer::conv2d           # nn.Conv2d(in_channels, out_channels, kernel_size, stride, padding) — 2D convolution
topic::ai::pytorch::layer::convtranspose    # nn.ConvTranspose2d: upsampling convolution, used in decoders/GANs
topic::ai::pytorch::layer::batchnorm        # nn.BatchNorm1d/2d: normalize over batch, learnable γ/β, different train vs eval behavior
topic::ai::pytorch::layer::layernorm        # nn.LayerNorm(normalized_shape): normalize over features — preferred in Transformers
topic::ai::pytorch::layer::dropout          # nn.Dropout(p=0.5): randomly zero elements during training, no-op at eval — always use model.eval()
topic::ai::pytorch::layer::embedding        # nn.Embedding(num_embeddings, embedding_dim): lookup table, used in NLP
topic::ai::pytorch::layer::rnn-lstm-gru     # nn.RNN, nn.LSTM, nn.GRU: recurrent layers, batch_first param, hidden state
topic::ai::pytorch::layer::multihead-attn   # nn.MultiheadAttention(embed_dim, num_heads): self/cross attention, key_padding_mask
topic::ai::pytorch::layer::transformer      # nn.Transformer, nn.TransformerEncoderLayer, nn.TransformerDecoderLayer
topic::ai::pytorch::activation::softmax     # nn.Softmax(dim=...), F.softmax(): probability distribution, dim is critical
topic::ai::pytorch::activation::sigmoid     # nn.Sigmoid(): binary classification output, vanishing gradient in deep nets
topic::ai::pytorch::activation::leaky-relu  # nn.LeakyReLU(negative_slope=0.01): fix dying ReLU, used in GANs
topic::ai::pytorch::loss::cross-entropy     # nn.CrossEntropyLoss: combines LogSoftmax + NLLLoss, raw logits input, reduction param
topic::ai::pytorch::loss::bce               # nn.BCELoss: binary cross-entropy, sigmoid output required; BCEWithLogitsLoss (preferred)
topic::ai::pytorch::loss::mse               # nn.MSELoss: mean squared error — regression, sensitive to outliers
topic::ai::pytorch::loss::mae               # nn.L1Loss: mean absolute error — regression, robust to outliers
topic::ai::pytorch::loss::huber             # nn.HuberLoss (SmoothL1): MSE for small errors, MAE for large — best of both
topic::ai::pytorch::loss::nll               # nn.NLLLoss: negative log-likelihood, input must be log-probabilities (after LogSoftmax)
topic::ai::pytorch::loss::kl-div            # nn.KLDivLoss: KL divergence, input is log-probabilities — used in VAE, distillation
topic::ai::pytorch::loss::reduction         # reduction: "mean" (default), "sum", "none" — "none" gives per-sample loss
topic::ai::pytorch::loss::class-weights     # weight param in CrossEntropyLoss: handle class imbalance, tensor of per-class weights
topic::ai::pytorch::loss::ignore-index      # ignore_index in CrossEntropyLoss: exclude padding tokens — essential for NLP
```

---

## PyTorch — Optimizers and Training Loop

```
topic::ai::pytorch::optim::sgd              # torch.optim.SGD(lr, momentum, weight_decay, nesterov) — baseline, good with scheduling
topic::ai::pytorch::optim::adam             # torch.optim.Adam(lr=1e-3, betas=(0.9, 0.999), eps, weight_decay) — adaptive, fast convergence
topic::ai::pytorch::optim::adamw            # torch.optim.AdamW: Adam with decoupled weight decay — correct L2 for Transformers
topic::ai::pytorch::optim::rmsprop          # torch.optim.RMSprop: adaptive LR, good for RNNs — less common now
topic::ai::pytorch::optim::step             # optimizer.step(): update parameters using accumulated gradients
topic::ai::pytorch::optim::zero-grad        # optimizer.zero_grad(set_to_none=True) or model.zero_grad(): clear accumulated grads before backward, set_to_none saves memory
topic::ai::pytorch::optim::param-groups     # param_groups: different lr/wd per layer group — used in fine-tuning (lower lr for pretrained)
topic::ai::pytorch::optim::lr-scheduler     # lr_scheduler: StepLR, CosineAnnealingLR, OneCycleLR, ReduceLROnPlateau — call after step
topic::ai::pytorch::train::loop             # canonical loop: for epoch → for batch → zero_grad → forward → loss → backward → step
topic::ai::pytorch::train::train-eval-mode  # model.train() vs model.eval(): affects Dropout (random vs identity) and BatchNorm (batch vs running stats)
topic::ai::pytorch::train::gradient-accum   # gradient accumulation: accumulate over N batches, divide loss by N — simulate large batch
topic::ai::pytorch::train::amp              # torch.cuda.amp.autocast(): mixed precision (fp16/bf16), GradScaler for loss scaling
topic::ai::pytorch::train::grad-clipping    # torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0) — after backward, before step; prevents exploding gradients
topic::ai::pytorch::train::checkpoint       # checkpointing: save dict {"model": state_dict, "optimizer": optim_state, "epoch", "best_loss"} — resume training
topic::ai::pytorch::train::reproducibility  # reproducibility: torch.manual_seed(), numpy.random.seed(), PYTHONHASHSEED, torch.use_deterministic_algorithms
topic::ai::pytorch::reg::label-smoothing    # label_smoothing in CrossEntropyLoss: soften targets, improve calibration
topic::ai::pytorch::reg::gradient-noise     # gradient noise injection: small Gaussian noise added to gradients — helps escape sharp minima
```

---

## PyTorch — Data, Devices, and Serialization

```
topic::ai::pytorch::data::dataset         # torch.utils.data.Dataset: implement __len__ and __getitem__ — base class
topic::ai::pytorch::data::tensor-dataset  # TensorDataset: wrap tensors, zip indexed — simple baseline
topic::ai::pytorch::data::dataloader      # DataLoader(dataset, batch_size, shuffle, num_workers, pin_memory, drop_last)
topic::ai::pytorch::data::num-workers     # num_workers: parallel data loading subprocesses, 0 = main process — tune to CPU cores
topic::ai::pytorch::data::pin-memory      # pin_memory=True: page-locked RAM → faster GPU transfer — enable when using GPU
topic::ai::pytorch::data::collate-fn      # collate_fn: custom batch assembly — variable-length sequences, padding
topic::ai::pytorch::data::sampler         # Sampler, WeightedRandomSampler, DistributedSampler — control sample order/weights
topic::ai::pytorch::data::augmentation    # torchvision.transforms: Compose, Normalize, RandomHorizontalFlip, RandomCrop, ToTensor
topic::ai::pytorch::data::prefetch        # prefetch_factor: number of batches prefetched per worker — reduce data loading bottleneck
topic::ai::pytorch::device::check         # torch.cuda.is_available(), torch.backends.mps.is_available() — check device
topic::ai::pytorch::device::device-obj    # device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
topic::ai::pytorch::device::to-device     # model.to(device), tensor.to(device) — move to GPU/CPU
topic::ai::pytorch::device::cuda-memory   # torch.cuda.memory_allocated(), torch.cuda.empty_cache() — manage GPU memory
topic::ai::pytorch::device::multi-gpu     # DataParallel (simple, less efficient) vs DistributedDataParallel (preferred, multi-process)
topic::ai::pytorch::device::mps           # MPS (Metal Performance Shaders): Apple Silicon GPU backend — torch.device("mps")
topic::ai::pytorch::serial::save-weights  # torch.save(model.state_dict(), path) — preferred: save only weights
topic::ai::pytorch::serial::load-weights  # model.load_state_dict(torch.load(path, map_location=device)) — load weights
topic::ai::pytorch::serial::save-whole    # torch.save(model, path) — saves whole model + architecture, fragile to code changes
topic::ai::pytorch::serial::map-location  # map_location: torch.load(path, map_location="cpu") — load GPU model on CPU
```

---

## PyTorch — Transfer Learning, Vision, and Sequence Models

```
topic::ai::pytorch::transfer::pretrained       # torchvision.models.resnet50(pretrained=True) or weights=ResNet50_Weights.IMAGENET1K_V2
topic::ai::pytorch::transfer::freeze           # freeze layers: param.requires_grad = False — train only new head initially
topic::ai::pytorch::transfer::replace-head     # replace final layer: model.fc = nn.Linear(model.fc.in_features, num_classes)
topic::ai::pytorch::transfer::differential-lr  # param_groups with different lr: lower lr for pretrained layers, higher for new head
topic::ai::pytorch::transfer::unfreeze         # gradual unfreezing: train head → unfreeze last block → unfreeze full model — fine-tuning schedule
topic::ai::pytorch::cv::conv-mechanics         # convolution: kernel slides over input, output_size = (input + 2*padding - kernel) / stride + 1
topic::ai::pytorch::cv::padding                # padding: "valid" (no padding), "same" (output = input size), explicit padding value
topic::ai::pytorch::cv::pooling                # MaxPool2d, AvgPool2d, AdaptiveAvgPool2d(1,1) — spatial downsampling
topic::ai::pytorch::cv::architectures          # ResNet, VGG, EfficientNet, ViT — available in torchvision.models
topic::ai::pytorch::cv::data-transforms        # transforms.Compose: Resize, CenterCrop, ToTensor, Normalize([mean], [std])
topic::ai::pytorch::cv::imagefolder            # ImageFolder(root, transform): auto-label from directory structure, used with DataLoader
topic::ai::pytorch::rnn::batch-first           # batch_first=True: input shape (batch, seq, features) vs default (seq, batch, features)
topic::ai::pytorch::rnn::pack-padded           # pack_padded_sequence + pad_packed_sequence: handle variable-length sequences efficiently
topic::ai::pytorch::rnn::hidden-init           # hidden state initialization: zeros by default, detach on each batch to prevent backprop across batches
topic::ai::pytorch::rnn::bidirectional         # bidirectional=True: doubles hidden size, concatenates forward + backward — output shape changes
topic::ai::pytorch::attn::mask                 # attention mask: key_padding_mask (ignore padding), attn_mask (causal, prevent future attention)
topic::ai::pytorch::attn::flash-attention      # FlashAttention: memory-efficient attention, O(n) memory vs O(n²), available via scaled_dot_product_attention
topic::ai::pytorch::attn::sdpa                 # F.scaled_dot_product_attention(): fused kernel, auto-selects FlashAttention — PyTorch 2.0+
```

---

## PyTorch — Lightning, Distributed Training, and Deployment

```
topic::ai::pytorch::lightning::module       # LightningModule: training_step, validation_step, configure_optimizers — structured training
topic::ai::pytorch::lightning::trainer      # Trainer(max_epochs, accelerator, devices, precision, callbacks, logger)
topic::ai::pytorch::lightning::datamodule   # LightningDataModule: setup(), train_dataloader(), val_dataloader() — portable data pipeline
topic::ai::pytorch::lightning::callbacks    # ModelCheckpoint, EarlyStopping, LearningRateMonitor — plug-in training behaviors
topic::ai::pytorch::lightning::logging      # self.log("val_loss", loss, prog_bar=True, on_epoch=True) — automatic aggregation
topic::ai::pytorch::lightning::accelerator  # accelerator: "cpu", "gpu", "mps", "tpu" — hardware abstraction, devices= count
topic::ai::pytorch::lightning::precision    # precision="16-mixed" or "bf16-mixed": mixed precision, automatic loss scaling
topic::ai::pytorch::lightning::cli          # LightningCLI: YAML config + CLI args, hyperparameter management without argparse
topic::ai::pytorch::dist::ddp               # DistributedDataParallel: one process per GPU, gradient all-reduce, preferred approach
topic::ai::pytorch::dist::launch            # torchrun --nproc_per_node=N script.py — replaces deprecated torch.distributed.launch
topic::ai::pytorch::dist::sampler           # DistributedSampler: ensure each process sees different data — required with DDP
topic::ai::pytorch::dist::all-reduce        # all-reduce: sum/average gradients across all workers — synchronization step in DDP
topic::ai::pytorch::dist::fsdp              # FullyShardedDataParallel (FSDP): shard model parameters + gradients — billion-param models
topic::ai::pytorch::deploy::torchscript     # TorchScript: torch.jit.script(model) or torch.jit.trace(model, example) — static graph, no Python runtime, .pt file
topic::ai::pytorch::deploy::onnx            # torch.onnx.export(): cross-platform format — ONNX Runtime for CPU inference, TensorRT for NVIDIA
topic::ai::pytorch::deploy::quantisation    # quantization: dynamic (weight-only), static (weight+activation), QAT — reduce model size/latency
topic::ai::pytorch::deploy::compile         # torch.compile(): PyTorch 2.0+, JIT compilation via Triton — 1.5-2× speedup on training
topic::ai::pytorch::deploy::serve           # TorchServe: model serving, REST API, batching, model versioning
topic::ai::pytorch::deploy::benchmark       # torch.utils.benchmark.Timer: accurate micro-benchmarks, warm-up, number of runs
topic::ai::pytorch::debug::anomaly          # torch.autograd.set_detect_anomaly(True): detect NaN/Inf in backward, slow but diagnostic
topic::ai::pytorch::debug::shape-errors     # shape mismatch debugging: print tensor.shape at each step, use einops for clarity
topic::ai::pytorch::debug::grad-check       # torch.autograd.gradcheck(): verify custom autograd Function numerically
topic::ai::pytorch::debug::profiler         # torch.profiler.profile(): CPU/GPU op timing, memory, export Chrome trace
topic::ai::pytorch::debug::tensorboard      # SummaryWriter: log scalars, histograms, images, graph — torch.utils.tensorboard
topic::ai::pytorch::debug::nan-detection    # NaN in loss: check learning rate (too high), check loss function input range, use anomaly detection
```

---

## Hugging Face Libraries

```
topic::ai::huggingface::transformers # transformers library: AutoModelForCausalLM, AutoTokenizer, pipeline() — standard open-model interface
topic::ai::huggingface::tokenizer    # tokenizer: encode(text), decode(ids), batch encoding, padding, truncation, attention_mask
topic::ai::huggingface::model-load   # loading models: from_pretrained(model_id), device_map="auto", torch_dtype=torch.bfloat16
topic::ai::huggingface::generate     # model.generate(): max_new_tokens, do_sample, temperature, top_p, repetition_penalty
topic::ai::huggingface::pipeline     # pipeline("text-generation", model=…): high-level convenience wrapper
topic::ai::huggingface::datasets     # datasets library: load_dataset(), Dataset.map(), DataCollatorWithPadding
topic::ai::huggingface::peft         # PEFT library: LoraConfig, get_peft_model(), PeftModel — wraps a base model with adapters
topic::ai::huggingface::trl          # TRL (Transformer Reinforcement Learning): SFTTrainer, PPOTrainer, DPOTrainer for alignment
```

---

## AI Evaluation

```
topic::ai::eval-ai::automated          # automated evaluation: LLM-as-judge, ROUGE/BLEU (translation), pass@k (code), exact match
topic::ai::eval-ai::human              # human evaluation: preferred for open-ended quality, slow and expensive — A/B preference
topic::ai::eval-ai::llm-as-judge       # LLM-as-judge: use LLM to score outputs — reference-based or reference-free, prompt matters
topic::ai::eval-ai::ragas              # RAGAS: RAG evaluation framework — context precision, context recall, faithfulness, answer relevance
topic::ai::eval-ai::faithfulness       # faithfulness: is the answer supported by the retrieved context? (hallucination detection)
topic::ai::eval-ai::relevance          # relevance: is the retrieved context relevant to the query? — retrieval quality metric
topic::ai::eval-ai::benchmarks         # LLM benchmarks: MMLU (knowledge), HumanEval (code), GSM8K (math), MT-Bench (instruction following)
topic::ai::eval-ai::evals-framework    # evals (OpenAI), promptfoo, deepeval — automated test suites for LLM applications
topic::ai::eval-ai::regression         # regression testing: run eval suite on every model/prompt change — detect quality regressions
topic::ai::eval-ai::red-teaming        # red teaming: adversarial probing — jailbreaks, prompt injection, harmful outputs
topic::ai::eval-ai::perplexity         # perplexity: exp(mean negative log-likelihood) on held-out text — lower is better
topic::ai::eval-ai::bleu               # BLEU: n-gram precision against references — machine translation standard, weak for creative text
topic::ai::eval-ai::rouge              # ROUGE: recall-oriented n-gram overlap (ROUGE-1, ROUGE-2, ROUGE-L) — summarization
```

---

## AI Safety and Alignment

```
topic::ai::safety::alignment-problem   # alignment problem: AI systems pursue stated objectives, not intended objectives — specification gaming
topic::ai::safety::reward-hacking      # reward hacking: optimize proxy metric in unintended way — Goodhart's Law: measure becomes the target
topic::ai::safety::hallucination       # hallucination: confident generation of false information — causes: data gaps, no grounding; mitigation: RAG, citation, calibration
topic::ai::safety::bias-fairness       # bias: models reflect training data biases — demographic parity, equalized odds, individual fairness
topic::ai::safety::interpretability    # interpretability: attention visualization, probing classifiers, SHAP, LIME — partial understanding only
topic::ai::safety::adversarial         # adversarial examples: imperceptible input perturbations fool models — FGSM, PGD attack
topic::ai::safety::content-moderation  # content moderation: classifiers for harmful content — OpenAI Moderation API, custom classifiers
topic::ai::safety::privacy             # privacy: training data memorization, PII leakage, differential privacy, federated learning
topic::ai::safety::red-team            # red teaming: systematic adversarial testing before deployment — required for production LLM apps
topic::ai::safety::guardrails          # guardrails: output filtering, topic restriction, PII detection — NeMo Guardrails, Guardrails AI
topic::ai::safety::hallucination-types # hallucination types: factual (wrong world facts) vs faithfulness (contradicts the input or context)
topic::ai::safety::bias-mitigation     # bias mitigation: balanced datasets, adversarial debiasing, fairness constraints, diverse evaluators
topic::ai::safety::responsible-ai      # responsible AI principles: transparency, accountability, fairness, privacy, safety — e.g. NVIDIA Trustworthy AI
```

---

## AI System Design

```
topic::ai::sysdesign::llm-api          # LLM API: OpenAI, Anthropic, Google — latency, cost per token, context window, rate limits
topic::ai::sysdesign::self-hosted       # self-hosted LLMs: Ollama, vLLM, LMDeploy — control, privacy, cost at scale
topic::ai::sysdesign::caching          # LLM response caching: semantic cache (GPTCache, Redis), exact match — cost reduction
topic::ai::sysdesign::streaming        # streaming responses: token-by-token via SSE — improves perceived latency, UX
topic::ai::sysdesign::cost-estimation  # cost estimation: input tokens + output tokens × price — context window dominates cost
topic::ai::sysdesign::context-management # context management: summarize old turns, sliding window, compress — fit in context window
topic::ai::sysdesign::observability    # AI observability: trace LLM calls, token usage, latency, prompt versions — LangSmith, Langfuse
topic::ai::sysdesign::prompt-versioning # prompt versioning: treat prompts as code, version control, A/B test — LangSmith Hub
topic::ai::sysdesign::model-selection  # model selection: capability vs cost vs latency vs context size — start with best, optimize down
topic::ai::sysdesign::fallback         # fallback strategy: primary model fails → retry → cheaper model → cached response — resilience
topic::ai::sysdesign::feedback-loop    # feedback loop: user thumbs up/down → dataset → improve retrieval or prompts — continuous improvement
topic::ai::llm-gateways                # LLM gateway: a proxy in front of model providers (LiteLLM, Portkey) for routing, fallback, key management, rate limits, caching, and cost tracking
topic::ai::sysdesign::serving-patterns # serving patterns: REST/gRPC APIs, streaming (SSE), batch offline inference, edge deployment
topic::ai::sysdesign::fastapi-serving  # model behind FastAPI: async POST /generate endpoint, streaming response
topic::ai::sysdesign::openai-compat    # OpenAI-compatible APIs: NVIDIA-hosted endpoints, vLLM, Ollama accept the openai client with another base_url
topic::ai::sysdesign::async-inference  # async inference: asyncio + httpx for concurrent LLM API calls — throughput vs latency
```

---

## Multimodal Models

```
topic::ai::multimodal::vision-language # vision-language models (VLMs): image + text input — GPT-4V, Claude 3, Gemini, LLaVA
topic::ai::multimodal::image-gen       # image generation: diffusion models — Stable Diffusion, DALL-E 3, Midjourney
topic::ai::multimodal::clip            # CLIP: contrastive image-text pretraining — image and text in same embedding space
topic::ai::multimodal::speech-to-text  # speech-to-text: Whisper (OpenAI) — end-to-end transformer, multilingual
topic::ai::multimodal::text-to-speech  # text-to-speech: TTS models, ElevenLabs, Coqui — voice cloning, naturalness
topic::ai::multimodal::video           # video models: image generation extended to temporal — Sora, video understanding
topic::ai::multimodal::patch-embed     # patch embedding: split image into patches → linear projection → treat as tokens (ViT, VLM)
```

---

## Accelerated Computing and Parallelism

Vendor-neutral GPU, numeric-format, and multi-GPU concepts; NVIDIA products are under NVIDIA AI Stack.

```
topic::ai::compute::gpu-vs-cpu          # GPU vs CPU: thousands of small cores vs dozens of large ones — massive parallelism for matrix ops
topic::ai::compute::memory-hierarchy    # GPU memory: HBM (data-center GPUs) vs GDDR (consumer) — bandwidth vs capacity tradeoff
topic::ai::compute::bfloat16            # BF16 (Brain Float 16): FP32's exponent range in 16 bits — more stable training than FP16
topic::ai::compute::parallelism         # parallelism: data (split the batch), tensor (split weight matrices), pipeline (split layers across devices)
topic::ai::compute::tensor-parallel     # tensor parallelism: split weight matrices across GPUs (Megatron) — reduces per-GPU memory
topic::ai::compute::pipeline-parallel   # pipeline parallelism: layer groups on different GPUs, micro-batch pipelining
topic::ai::compute::memory-optimisation # memory optimization: gradient checkpointing, mixed precision (BF16/FP16), offloading to CPU/NVMe
```

---

## NVIDIA AI Stack

NVIDIA hardware and software products: GPUs and systems, NeMo, Triton, TensorRT, RAPIDS.

```
topic::ai::nvidia::cuda                  # CUDA: NVIDIA parallel computing platform — kernels run on GPU threads in a grid/block/thread hierarchy
topic::ai::nvidia::tensor-cores          # Tensor Cores: matrix multiply-accumulate units — mixed-precision (FP16/BF16/FP8/INT8) throughput
topic::ai::nvidia::nvlink                # NVLink: high-bandwidth GPU-to-GPU interconnect, faster than PCIe — critical for multi-GPU training
topic::ai::nvidia::dgx                   # DGX systems: NVIDIA reference AI servers (DGX A100, DGX H100) — multiple GPUs, NVLink, NVMe
topic::ai::nvidia::nvaie                 # NVIDIA AI Enterprise (NVAIE): supported, security-maintained software stack for NeMo, Triton, RAPIDS
topic::ai::nvidia::ngc                   # NGC (NVIDIA GPU Cloud): container registry of GPU-optimized images per CUDA version
topic::ai::nvidia::nemo::framework       # NeMo Framework: LLM training and customization (Megatron) — pretraining, SFT, LoRA, RLHF
topic::ai::nvidia::nemo::sft             # NeMo SFT: YAML-configured supervised fine-tuning, multi-GPU through Megatron
topic::ai::nvidia::nemo::rlhf            # NeMo RLHF: reward model and PPO trainer components, multi-GPU through Megatron
topic::ai::nvidia::nemo::guardrails      # NeMo Guardrails: programmable topical, safety, and jailbreak rails around an LLM
topic::ai::nvidia::nemo::colang          # Colang: NeMo Guardrails scripting language — dialogue flows and canonical forms
topic::ai::nvidia::triton                # Triton Inference Server: model serving over HTTP/gRPC — multiple backends, dynamic batching
topic::ai::nvidia::triton::backends      # Triton backends: TensorRT, PyTorch, ONNX Runtime, Python — one server, many model types
topic::ai::nvidia::triton::batching      # Triton dynamic batching: queue requests and batch them for higher GPU utilization
topic::ai::nvidia::triton::client        # tritonclient: Python HTTP/gRPC client — InferInput, InferRequestedOutput
topic::ai::nvidia::tensorrt              # TensorRT: inference optimizer — layer fusion, kernel auto-tuning, quantization
topic::ai::nvidia::tensorrt-llm          # TensorRT-LLM: optimized LLM inference library — in-flight batching, FP8/INT8 quantization
topic::ai::nvidia::langchain-endpoints   # langchain-nvidia-ai-endpoints: ChatNVIDIA, NVIDIAEmbeddings for NVIDIA-hosted models
topic::ai::nvidia::rapids::concept       # RAPIDS: GPU-accelerated data science — drop-in counterparts of pandas, scikit-learn, NetworkX
topic::ai::nvidia::rapids::cudf          # cuDF: GPU DataFrame library — pandas-like API, columnar storage in GPU memory
topic::ai::nvidia::rapids::cuml          # cuML: GPU ML algorithms — k-NN, k-means, SVM, linear regression, PCA
topic::ai::nvidia::rapids::cugraph       # cuGraph: GPU graph analytics — PageRank, betweenness centrality, community detection
topic::ai::nvidia::rapids::cusignal      # cuSignal: GPU signal processing for time-series pipelines
topic::ai::nvidia::rapids::vs-pandas     # cuDF vs pandas: same API surface; cuDF wins at millions of rows; falls back for unsupported ops
topic::ai::nvidia::rapids::interop       # interop: cuDF ↔ PyTorch via __cuda_array_interface__ — zero-copy tensor conversion
topic::ai::nvidia::rapids::data-pipeline # end-to-end GPU pipeline: ingest (cuDF) → features (cuML) → train (PyTorch) on the same GPU
```

---

## Bloom's Guidance

### Bloom's — the most common gap for AI

AI cards cluster at `bloom::remember` (what is backpropagation? list the three RLHF stages; what does
`requires_grad=True` do?) and `bloom::understand` (why does batch norm help? why does LoRA need far less GPU memory?).
The real engineering value is at `bloom::apply`: build a RAG pipeline for a given domain, write a PyTorch training loop
with AMP, gradient clipping, and checkpointing, or pick the fine-tuning strategy, prompt pattern, or evaluation metric
for a described setup. `bloom::analyze` cards diagnose why a model hallucinates, overfits, produces biased output, or
returns a NaN loss after three epochs given its setup and metrics; `bloom::evaluate` cards weigh fine-tuning against
RAG, DPO against PPO, freezing a pretrained backbone against full fine-tuning, or one guardrail approach against
another for a deployment.

| Level               | Example card                                                                                                                                                                               |
|---------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | In PyTorch, what changes when you switch from `model.train()` to `model.eval()`?                                                                                                           |
| `bloom::understand` | Why does LoRA require far less GPU memory than full fine-tuning, and what trade-off does it make?                                                                                          |
| `bloom::apply`      | A team wants to fine-tune a 13B model on a single 80 GB GPU with 5,000 instruction–response pairs. Which fine-tuning strategy should they choose, and why?                                 |
| `bloom::analyze`    | A RAG system has high context relevance but low faithfulness scores. Diagnose why and propose two fixes.                                                                                   |
| `bloom::evaluate`   | A team must add domain-specific product knowledge to an LLM assistant. Compare (A) fine-tuning, (B) RAG, (C) few-shot prompting. Choose one for a 10,000-product catalog updated weekly.   |
