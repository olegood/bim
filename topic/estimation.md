# Estimation Tag Taxonomy

Tag taxonomy for software estimation, following the
`topic::domain::subdomain` convention from `ANKI_SYSTEM.md`.

**Root:** `topic::estimation` — all estimation knowledge lives under this
single root. Search with `tag:topic::estimation*` to find every card.

**Scope:** Covers the full landscape of software estimation: classical techniques
(PERT, analogous, parametric), agile estimation (story points, planning poker,
T-shirt sizing), forecasting with probabilistic models (Monte Carlo, percentiles),
uncertainty management (cone of uncertainty, confidence intervals), and the
meta-skill of knowing *when* to estimate and *what level of precision* is
appropriate. The goal is the senior engineer or tech lead who must produce,
communicate, and challenge estimates under real conditions.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards. All tags here stay at two levels.

**Related files:**

None.

---

## Table of Contents

- [Mental Models and Foundations](#mental-models-and-foundations)
- [Classical Techniques](#classical-techniques)
- [PERT](#pert)
- [Agile Estimation](#agile-estimation)
- [Probabilistic Forecasting](#probabilistic-forecasting)
- [Uncertainty and Confidence](#uncertainty-and-confidence)
- [Estimation Anti-Patterns](#estimation-anti-patterns)
- [Communication and Commitments](#communication-and-commitments)
- [Capacity and Back-of-Envelope](#capacity-and-back-of-envelope)
- [Bloom's Guidance](#blooms-guidance)

---

## Mental Models and Foundations

```
topic::estimation::foundations::what-is-an-estimate   # estimate vs target vs commitment: three distinct things; conflating them is the root of most estimation failure
topic::estimation::foundations::estimate-vs-target    # estimate: likely outcome given current knowledge; target: desired outcome; commitment: promise to deliver
topic::estimation::foundations::why-estimate          # purposes of estimation: planning, prioritisation, communication, risk management — not a contract
topic::estimation::foundations::cone-of-uncertainty   # cone of uncertainty: ±4x at project start, narrows as unknowns are resolved — Barry Boehm's model
topic::estimation::foundations::estimation-accuracy   # accuracy vs precision: a wide range can be accurate; a narrow range that misses is harmful
topic::estimation::foundations::effort-vs-duration    # effort (person-days) vs duration (calendar time): effort / parallelism ≠ duration due to coordination overhead
topic::estimation::foundations::complexity-factors    # what drives estimates: complexity, risk, uncertainty, novelty, team familiarity — all different dimensions
topic::estimation::foundations::unknown-unknowns      # unknown unknowns: risks you haven't identified yet — the main reason estimates fail
topic::estimation::foundations::optimism-bias         # planning fallacy / optimism bias: humans systematically underestimate effort and duration — Kahneman
topic::estimation::foundations::reference-class       # reference class forecasting: use outcomes of similar past projects, not bottom-up decomposition alone
```

---

## Classical Techniques

```
topic::estimation::classical::analogous               # analogous estimation: use a comparable past project as the anchor — fast, requires good historical data
topic::estimation::classical::parametric              # parametric estimation: use a scaling variable (lines of code, function points) × a calibrated rate
topic::estimation::classical::bottom-up               # bottom-up (micro-estimation): decompose work into tasks, estimate each, sum — accurate but slow and brittle
topic::estimation::classical::top-down                # top-down estimation: start from total budget or deadline, allocate to components — fast but hides gaps
topic::estimation::classical::three-point             # three-point estimation: O (optimistic), M (most likely), P (pessimistic) — basis of PERT
topic::estimation::classical::wideband-delphi         # Wideband Delphi: structured expert elicitation, anonymous rounds, facilitator-driven convergence
topic::estimation::classical::function-points         # function points: language-agnostic size metric based on inputs, outputs, queries, files, interfaces
topic::estimation::classical::use-case-points         # use-case points: extend function points to use case models — actors × complexity weight
topic::estimation::classical::lines-of-code           # lines of code (LOC): simple parametric metric, highly language-dependent, often misleading
```

---

## PERT

```
topic::estimation::pert::what-is-pert                 # PERT: Program Evaluation and Review Technique — probabilistic network-based scheduling, 1950s US Navy
topic::estimation::pert::three-point-inputs           # three inputs: O = optimistic (best case), M = most likely (modal), P = pessimistic (worst case)
topic::estimation::pert::expected-value-formula       # PERT expected value: E = (O + 4M + P) / 6 — weighted average, weights M most heavily
topic::estimation::pert::standard-deviation-formula   # PERT std deviation: σ = (P − O) / 6 — range divided by 6, assumes beta distribution
topic::estimation::pert::variance-formula             # PERT variance: σ² = ((P − O) / 6)² — used to compute path variance in network analysis
topic::estimation::pert::critical-path                # critical path: longest-duration path through task dependency network — determines project duration
topic::estimation::pert::path-variance                # path variance: sum of variances of tasks on the critical path — used for confidence intervals
topic::estimation::pert::confidence-interval          # PERT confidence: E ± σ covers ~68%; E ± 2σ covers ~95% — assumes normal distribution at path level
topic::estimation::pert::pert-vs-cpm                  # PERT vs CPM: PERT is probabilistic (uncertainty), CPM (Critical Path Method) is deterministic (known durations)
topic::estimation::pert::beta-distribution            # beta distribution assumption: PERT assumes task durations follow a beta distribution — asymmetric, bounded
topic::estimation::pert::pert-chart                   # PERT chart (network diagram): nodes = tasks or milestones, edges = dependencies — visualises critical path
topic::estimation::pert::limitations                  # PERT limitations: subjective 3-point inputs, assumes independence of tasks, underestimates risk via merge bias
topic::estimation::pert::merge-bias                   # merge bias (path merge bias): PERT underestimates duration when multiple paths converge — parallel risk accumulates
```

---

## Agile Estimation

```
topic::estimation::agile::story-points                # story points: relative effort unit, Fibonacci-scaled (1,2,3,5,8,13,21) — not hours, not days
topic::estimation::agile::why-relative                # why relative: humans are better at comparing than absolute measurement — "this is twice as big as that"
topic::estimation::agile::planning-poker              # planning poker: independent estimate, simultaneous reveal, discuss outliers, re-estimate, converge
topic::estimation::agile::t-shirt-sizing              # T-shirt sizing: XS/S/M/L/XL — coarser than points, good for roadmap-level prioritisation
topic::estimation::agile::fibonacci-rationale         # Fibonacci rationale: increasing gaps reflect growing uncertainty — you can't reliably distinguish 6 from 7
topic::estimation::agile::velocity                    # velocity: story points completed per sprint — used for forecasting, not a performance metric
topic::estimation::agile::velocity-vs-throughput      # velocity vs throughput: velocity uses estimated size; throughput counts items — throughput is more stable
topic::estimation::agile::invest-criteria             # INVEST: Independent, Negotiable, Valuable, Estimable, Small, Testable — criteria for a well-formed story
topic::estimation::agile::definition-of-ready         # definition of ready: criteria a story must meet before entering a sprint — reduces mid-sprint replanning
topic::estimation::agile::splitting-stories           # splitting stories: vertical slice (user-visible value), not horizontal (technical layer) — keeps stories estimable
topic::estimation::agile::spike                       # spike: time-boxed investigation to reduce uncertainty before committing to an estimate
topic::estimation::agile::no-estimates                # #NoEstimates movement: use cycle time and throughput history instead of point estimates — eliminate estimation overhead
topic::estimation::agile::relative-vs-absolute        # relative vs absolute debate: points vs ideal-days vs hours — tradeoffs in precision, communication, gaming
topic::estimation::agile::team-calibration            # team calibration: points are team-specific; velocity is not comparable across teams
```

---

## Probabilistic Forecasting

```
topic::estimation::forecast::monte-carlo              # Monte Carlo simulation: sample historical throughput distributions to forecast delivery date with probability
topic::estimation::forecast::percentile-forecasts     # percentile forecasts: "85% likely by date X" — not single-point; communicates uncertainty explicitly
topic::estimation::forecast::throughput-distribution  # throughput distribution: histogram of stories/sprint from history — input to Monte Carlo
topic::estimation::forecast::sample-size              # sample size for Monte Carlo: need ≥ 10 sprints of throughput data for reliable forecasts
topic::estimation::forecast::story-count-vs-points    # story count over story points: count is a more stable Monte Carlo input than variable-sized points
topic::estimation::forecast::when-to-commit           # when to commit: use cone of uncertainty — don't commit to a date on the wide end of the cone
topic::estimation::forecast::cycle-time-percentiles   # cycle time percentiles: P50/P85/P95 per work type — use P85 for planning, P95 for commitments
topic::estimation::forecast::flow-based-forecasting   # flow-based forecasting: combine throughput + cycle time distribution to forecast scope and date
topic::estimation::forecast::confidence-vs-precision  # confidence vs precision tradeoff: narrower range = lower confidence; wide range = honest but hard to commit to
```

---

## Uncertainty and Confidence

```
topic::estimation::uncertainty::sources               # sources of uncertainty: requirements volatility, technical unknowns, team capacity, external dependencies
topic::estimation::uncertainty::aleatory-vs-epistemic # aleatory uncertainty: inherent randomness (can't eliminate); epistemic: knowledge gaps (can be reduced)
topic::estimation::uncertainty::risk-vs-uncertainty   # risk vs uncertainty: risk is quantifiable probability; uncertainty is unknown distribution — Frank Knight
topic::estimation::uncertainty::buffer-management     # buffer management: project buffer vs feeding buffers (Critical Chain PM) — protect the critical path
topic::estimation::uncertainty::contingency           # contingency reserve: explicit time/cost buffer for identified risks — not padding hidden in task estimates
topic::estimation::uncertainty::management-reserve    # management reserve: buffer for unknown unknowns — held by management, not the team
topic::estimation::uncertainty::confidence-intervals  # confidence intervals: express estimates as ranges (P50–P85) not single points — forces honest communication
topic::estimation::uncertainty::sensitivity-analysis  # sensitivity analysis: which tasks/assumptions have the highest impact on total estimate — focus precision there
```

---

## Estimation Anti-Patterns

```
topic::estimation::antipatterns::anchoring            # anchoring bias: first number heard distorts subsequent estimates — Wideband Delphi and poker mitigate this
topic::estimation::antipatterns::student-syndrome     # student syndrome: work expands to fill time allocated; late start consumes all buffer
topic::estimation::antipatterns::parkinson-law        # Parkinson's Law: work expands to fill the time available — hidden slack is absorbed, never returned
topic::estimation::antipatterns::padding-hiding       # hidden padding: estimates padded at task level hide real risk; better to make buffers explicit
topic::estimation::antipatterns::estimate-as-target   # treating estimate as target: creates perverse incentives, kills psychological safety, produces bad data
topic::estimation::antipatterns::false-precision      # false precision: estimating to hours when uncertainty is weeks — misleads stakeholders
topic::estimation::antipatterns::heroics              # heroics dependency: estimates that only work if someone works weekends — unsustainable, masks systemic problems
topic::estimation::antipatterns::multitasking         # multi-tasking tax: context switching adds 20–40% overhead — affects capacity estimates significantly
topic::estimation::antipatterns::scope-creep          # scope creep: unestimated additions erode the original estimate — track and re-estimate explicitly
topic::estimation::antipatterns::integration-tax      # integration and merge tax: underestimated in bottom-up estimates — especially in distributed teams
```

---

## Communication and Commitments

```
topic::estimation::comms::estimate-communication      # communicating estimates: always include range + confidence level, never a single number without context
topic::estimation::comms::range-vs-point              # range vs point estimate: ranges are honest; stakeholders prefer points but points mislead — negotiate the framing
topic::estimation::comms::escalation-language         # escalation language: "our best estimate is 6–10 weeks at 80% confidence" — specific, bounded, honest
topic::estimation::comms::re-estimation-triggers      # re-estimation triggers: scope change, new information, team change, discovered technical risk — not calendar time alone
topic::estimation::comms::estimation-in-proposals     # estimation in proposals/RFPs: use wide ranges early; document assumptions; cap time/materials exposure
topic::estimation::comms::cost-vs-schedule-tradeoff   # cost vs schedule tradeoff: Brooks' Law — adding people to a late project makes it later; explain why
topic::estimation::comms::fixed-vs-variable           # fixed price vs time and materials: estimation risk transfer; each requires different estimate confidence
topic::estimation::comms::stakeholder-expectations    # managing expectations: align on what the estimate is (not a commitment) before the number is given
```

---

## Capacity and Back-of-Envelope

```
topic::estimation::capacity::team-capacity            # team capacity planning: available person-days minus meetings, leave, support duties — not 100% of headcount
topic::estimation::capacity::focus-factor             # focus factor (efficiency factor): effective productive hours / scheduled hours — typically 60–80%
topic::estimation::capacity::sprint-capacity          # sprint capacity: team members × sprint days × focus factor − known absences
topic::estimation::capacity::back-of-envelope         # back-of-envelope estimation: order-of-magnitude reasoning to sanity-check detailed estimates
topic::estimation::capacity::powers-of-ten            # powers of ten: 1, 10, 100, 1000 — the right granularity for back-of-envelope capacity estimates
topic::estimation::capacity::napkin-math-patterns     # napkin math patterns: requests/sec → QPS, storage sizing, bandwidth — standard back-of-envelope building blocks
topic::estimation::capacity::throughput-ceiling       # throughput ceiling: Amdahl's Law — parallelism has diminishing returns; used to estimate scalability limits
```

---

## Bloom's Guidance

### Bloom's — the most common gap for estimation

Estimation decks are heavily weighted toward `bloom::remember` (what is PERT's formula) while the skills that matter
most in practice are `bloom::apply` (produce a 3-point PERT estimate for a given scenario) and `bloom::evaluate` (given
this project context, which estimation technique would you choose and why). The `bloom::analyze` level is critical for
anti-pattern recognition, such as spotting anchoring bias or hidden padding in an estimate. The `bloom::evaluate` gap is
most acute in `comms::*` and `antipatterns::*`: recognising dysfunctional estimation dynamics and reframing them takes
experience that cards can only partially substitute for.

| Level               | Example card type                                                                                          |
|---------------------|------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | What is the PERT expected value formula?                                                                   |
| `bloom::understand` | Why does PERT weight the most-likely estimate by 4?                                                        |
| `bloom::apply`      | Given O=3, M=5, P=15 days, compute PERT expected value, σ, and the 95% confidence interval                 |
| `bloom::analyze`    | This team's velocity has been 20, 8, 22, 6, 19 — what does the variance tell you about their forecasts?    |
| `bloom::evaluate`   | The project manager wants a single delivery date. You have a Monte Carlo 85th percentile. What do you say? |
