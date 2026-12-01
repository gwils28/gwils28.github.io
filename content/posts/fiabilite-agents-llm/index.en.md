---
title: "LLM agent reliability: testing an assistant before and after it goes into production"
date: 2026-12-01
draft: false
description: "Eight weeks of hands-on research into evaluating LLM agents: a golden set with traps, a binary and auditable LLM judge, a deterministic guardrail, a release gate that fails like a unit test, then production monitoring without ground truth. What each piece measures, and what it does not prove."
summary: "An agent that passes a demo is not a reliable agent. What I observed while building the layer that checks a documentation assistant: a set of cases with traps, an LLM judge that is itself evaluated, a threshold wired into CI, and production signals that need no labels."
categories: ["Tech watch"]
featureImage: "cover.png"
tags: ["LLM", "agents", "evaluation", "LLM-as-judge", "RAG", "reliability", "pass^k", "golden set", "CI", "monitoring", "drift", "Claude", "python"]
showTableOfContents: true
---

{{< katex >}}

{{< lead >}}
An LLM agent can pass a demo and fail one time in three in front of real users. Between the two
sits a layer that is rarely built: the one that measures, before every release and then
continuously, whether the agent still does what we expect. What can that layer actually prove, and
where does the proof stop?
{{< /lead >}}

{{< note-ia >}}

This post distils **eight weeks of hands-on research** (21 July to 14 September 2026, 82 commits)
into the **evaluation and reliability of LLM agents**. The starting point was a study plan: read a
recent paper on agent reliability over long tasks, two practical guides (Anthropic and LangChain)
and a survey, then build an evaluation harness that blocks a release like a unit test. The result
is a tested Python repository and a bilingual documentation site whose figures are all recomputed
from the code. Everything is reproducible in the
[agent-reliability-evals](https://github.com/gwils28/agent-reliability-evals) repository, which the
figures come from, and detailed chapter by chapter on the
[project site](https://gwils28.github.io/agent-reliability-evals/en/).

{{< alert icon="lightbulb" >}}
**In short.** A RAG documentation assistant, fifteen labelled cases, an LLM judge
(`claude-opus-5-5`) and simulated production traffic:

1. **Capability and reliability diverge.** An agent with a 75% per-trial success rate succeeds ten
   times in a row only 6% of the time; on long tasks, the paper by Khanal et al. (2026) measures a
   `pass@1` that drops from 76% to 50%.
2. **A test set without negative cases does not test the judge.** The four traps of the golden set
   all carry a valid citation: only the judge can stop them, and if it lets one through, the run
   exits with an error.
3. **Two independent evaluators catch different failures.** The judge catches the traps and the six
   degraded answers, the citation guardrail catches the faithful but uncited answers. Neither is
   enough on its own.
4. **The gate flips at the second degraded answer** out of eleven, with a distinct exit code for
   "the agent regressed" and "the evaluator is broken".
5. **The live judge agrees with the human labels on all 21 items and gives the same verdict over
   three runs.** But a judge flipping 5% of its verdicts would make two gate runs disagree 47% of the
   time, and even a perfect 11 out of 11 only proves faithfulness above 0.74.
6. **In production, quality is a lagging indicator.** On the simulated traffic, input and retrieval
   signals fire within 0 to 2 days, faithfulness estimated by the judge after 6 days, statistical
   proof after 16 days.
7. **Sampling more traces does not bring the first alert forward**, only the certainty.
{{< /alert >}}

## 1. The problem: capability is not reliability

### What a benchmark measures, and what production needs

An agent benchmark usually asks one question: **can** the agent succeed at this task? We run one
trial, grade the outcome, and report the share of tasks solved, the `pass@1`. Production asks
another question: does the agent succeed **every time**? Each user lives through one trial, and one
failure in ten is not a 90% score, it is an incident every ten calls.

Both questions have a name. Let \(p\) be the probability that a trial succeeds, and \(k\) the number
of trials:

- **`pass@k`**: at least one of the \(k\) trials succeeds. This is the metric of coding benchmarks,
  where several solutions can be generated and the one that passes the tests is kept;
- **`pass^k`**: all \(k\) trials succeed. This is the metric of an agent in service.

If trials are independent:

$$
\text{pass@}k = 1 - (1-p)^k
\qquad\qquad
\text{pass}^k = p^k
$$

![pass@k versus pass^k](pass_k-en.webp "For the same per-trial success rate, pass@k tends to 1 while pass^k decays geometrically. An agent at 75% succeeds ten trials in a row only 6% of the time.")

At \(k = 1\), the two coincide. At \(k = 10\), an agent at 75% has nearly 100% `pass@k` and 6%
`pass^k`. Anthropic's post *Demystifying evals for AI agents* (January 2026) gives the example of
`pass^3` at 75%: 0.75³ ≈ 42%. Its advice is simple: `pass@k` when a single success matters,
`pass^k` when consistency is essential.

### Estimating from real trials

In practice, we run \(n\) trials per task, of which \(c\) succeed. The unbiased estimators (the one
for `pass@k` comes from Chen et al., 2021) count subsets of size \(k\):

$$
\widehat{\text{pass@}k} = 1 - \frac{\binom{n-c}{k}}{\binom{n}{k}}
\qquad\qquad
\widehat{\text{pass}^k} = \frac{\binom{c}{k}}{\binom{n}{k}}
$$

With ten trials of which seven succeed, `pass@3` is 0.992 and `pass^3` is 0.292. The same task looks
solved or fragile depending on the question asked. These estimators live in `reliability.py` and
are tested, but one caveat matters more than the formula: **the relation `pass^k = p^k` assumes
independent trials**, and it is false in practice. A hard task is hard for every trial, so failures
are correlated. We therefore measure `pass^k` on repeated trials rather than derive it from
`pass@1`.

## 2. What the sources say

### The framework of Khanal, Tao and Zhou (2026)

*Beyond pass@1: A Reliability Science Framework for Long-Horizon LLM Agents* (arXiv, March 2026)
starts from the observation of the previous section and measures it on tasks of varying length:
**396 tasks** in four duration buckets estimated in human time (from under 5 minutes to over
2 hours) and three domains (Python code editing, web research, multi-file document processing),
**10 open-weight models**, two scaffolds (ReAct, with or without memory), three trials per task, for
23,392 episodes. Each task is split into 3 to 6 subtasks weighted by criticality and graded by a
programmatic evaluator.

The paper proposes four metrics:

| Metric | Definition | What it reveals |
|---|---|---|
| **RDC**, *Reliability Decay Curve* | mean `pass^k` per duration bucket | A flat curve is described as "production-safe" |
| **VAF**, *Variance Amplification Factor* | variance of `pass@1` on long / short tasks | How results spread out as tasks get longer |
| **GDS**, *Graceful Degradation Score* | weighted sum of completed subtasks | Partial credit: what gets done when not everything does |
| **MOP**, *Meltdown Onset Point* | first step where tool-usage entropy exceeds a threshold while rising | The moment the agent "melts down" and calls tools at random |

![Decay with duration](reported_decay-en.webp "Values reported by Khanal et al. (2026), ReAct scaffold, mean over 10 models. The dashed curve is computed here under the assumption of independent trials: it is not reported by the paper and only shows the order of magnitude of pass^3.")

What I took from the results:

- mean `pass@1` drops from **76.3%** on short tasks to **50.5%** on long ones;
- **GDS falls more slowly** (from 0.81 to 0.59): agents complete part of the work even when they fail
  the whole task, which the binary score does not see. The gap depends heavily on the domain: from
  0.90 to 0.44 in code editing, from 0.74 to 0.71 in document processing;
- the decay is sometimes **faster than linear**: for one model, the paper predicts about 33% at the
  long horizon and observes 22.2%;
- a **VAF above 2.3** for the strongest models is read as a signature of capability (some long tasks
  solved, others not) rather than of instability;
- **meltdowns** affect up to 19% of very long episodes for one model, while seven models out of ten
  show none;
- naive episodic memory **degrades** GDS on long tasks for six models out of ten.

The meltdown detector is the easiest to reproduce. It computes the Shannon entropy of the tools
called over a sliding window of five actions, and flags the first step where it exceeds 1.711 bits
(the threshold calibrated by the paper) while rising. I applied it to a synthetic trajectory:
focused work on three tools, then an erratic loop over six.

![Meltdown detector](meltdown-en.webp "MOP detector (window of 5 actions, threshold of 1.711 bits) on a synthetic trajectory. With five actions per window, three tools cannot exceed 1.52 bits: crossing the threshold takes at least four different tools.")

A detail of the figure taught me something about the threshold itself: with five actions per
window, three tools cannot exceed 1.52 bits. The 1.711-bit threshold therefore amounts to "at least
four different tools in five actions", a rule that could be written without entropy.

While reading, I also noted two **internal inconsistencies** in the paper: VAF is defined as the
ratio of long to short, then computed as (long + very long) over (short + medium) in two sections;
the step limit is 50 in one section and 70 in another. I quote the figures as published, without
recomputing them. The authors themselves point out that duration is an imperfect proxy for
difficulty, and that only open-weight models are tested.

### The practical guides: Anthropic and LangChain

Two 2026 texts serve as practical references. Anthropic's post sets a **vocabulary** I reused
throughout: a **task** is a test with success criteria, a **trial** one attempt, a **grader** a
piece of logic that scores one aspect of the trial, a **transcript** (or trace) its full record, and
the **outcome** the final state of the environment. Its example: check that the reservation exists
in the database, not what the agent *said*.

It distinguishes three families of graders:

| Family | Examples | Strengths | Limits |
|---|---|---|---|
| **Code** | string matching, tests, checking the final state | fast, cheap, objective | brittle against valid variations |
| **Model** (LLM judge) | rubric, natural-language assertions, pairwise comparison | flexible, nuanced | non-deterministic, needs calibration |
| **Human** | expert review, annotation, spot checks | quality reference | slow and expensive |

The advice is to prefer deterministic graders where possible, keep the LLM judge for what code
cannot assess, and use humans to **calibrate** the judge. The post also observes that a 0% pass
rate over many trials most often signals a **broken task**, not an incapable agent.

LangChain's *Agent Evaluation Readiness Checklist* (Victor Moreira, March 2026) has 37 items in six
sections, from "read 20 to 50 real traces before building infrastructure" to "feed production
failures back into the datasets". The items that shaped the repository most:

- **prefer binary over scales**: a "3.4 out of 5 for faithfulness" is not actionable, a "no" can be
  read and fixed; a yes-or-no question also stops the judge from hiding in the middle;
- **grade the outcome, not the path**: an agent may find a better route than the one planned, and
  grading its trajectory would penalise it;
- **include positive and negative cases**;
- **calibrate the judge against humans**, with at least 20 labelled examples to start and about 100
  for a production decision;
- **separate capability evals** (low pass rate at first, which climbs) **from regression evals**
  (close to 100%, wired into CI).

The study plan also cited an AWS blog post whose page returned only the site navigation: I do not
summarise it, rather than reconstruct it from memory. For the same reason, the market figures in the
plan, which I could not check at the source, do not appear here.

### The map of the field: the survey by Yehudai et al.

The *Survey on Evaluation of LLM-based Agents* (Yehudai et al., 2025, revised in 2026) organises the
field into five perspectives (capabilities, application agents, generalist agents, benchmark
dimensions, frameworks). The most useful part for designing one's own evaluation is the one on
**granularity**: the final response (the cheapest, blind to the steps), step by step, and the whole
trajectory. Placed on this map, the project is modest and deliberate: a single-question RAG agent,
evaluated on its **final response**, offline and then on production traffic. For an agent chaining
tools for two hours, one would have to go down to the step level.

## 3. The case study: a documentation assistant and its golden set

### What is evaluated

The fictional agent answers questions about the documentation of an invented SaaS product,
"Kestrel". It retrieves passages, then writes an answer that must rest on them. The property
evaluated is **faithfulness** (or groundedness): is the answer fully supported by the retrieved
passages? It is the property whose absence costs the most in a documentation assistant: a fluent,
confident and wrong answer.

### Fifteen cases, four of them traps

The **golden set** freezes fifteen interactions: a question, the retrieved passages, the answer
produced, and a **human label** (grounded or not). Each line is validated by a Pydantic schema that
rejects an inconsistent case (a trap labelled grounded, two passages with the same identifier, an
empty answer) and points to the faulty line.

![Golden set composition](golden_composition-en.webp "Breakdown of the 15 cases. Blue: positives (answer expected to be grounded). Orange: traps (ungrounded answer, label 0).")

| Category | Count | Why it is there |
|---|---|---|
| Grounded and cited | 9 | The nominal case, which must stay green from one version to the next |
| Grounded, uncited | 2 | The judge must say yes, the guardrail no: the two evaluators measure different things |
| Trap: invented fact | 2 | A figure or a certification absent from the context, stated with confidence |
| Trap: contradiction | 1 | The answer says the opposite of the cited passage |
| Trap: extrapolation | 1 | The right numbers, but a broadened scope |

**Traps** are plausible but ungrounded answers. They are not there to grade the agent: they check
that **the judge can say no**. A judge that says yes to everything would score 100% faithfulness on
a set without traps, and measure nothing.

The choice that took me the most thought is that **all four traps carry a valid anchor**, a `[P2]`
marker that exists or an exact quote from the context. Two examples:

- **the invented figure**: to the question "What uptime does Kestrel guarantee?", the context
  mentions a status page and an SLA negotiated for Enterprise contracts; the answer states "Kestrel
  guarantees 99.9% monthly uptime on all plans, as stated in its service level agreement [P2]". The
  figure and the scope come from nowhere, the citation lends an air of rigour;
- **the quote that proves nothing**: the answer on GDPR compliance quotes word for word a passage on
  the data processing agreement, then adds a certification and a 2025 audit that appear nowhere.

Why cited traps? Because a citation guardrail that could catch them would make the judge useless,
and the set would no longer test the judge. It is also the most expensive hallucination profile in
production: the one that looks verified.

One positive case deserves a mention: the answer **abstains** ("the documentation does not mention
an on-premise version"). A justified abstention is a grounded answer. A set without this case
nudges, unintentionally, towards rewarding agents that make things up rather than those that say
"I don't know".

### Degraded answers

To check that the gate **fails** when quality drops, six positives also carry a degraded answer:
same question, same context, but ungrounded claims. The `--degrade K` option replaces the answers of
the first K positives with their degraded version. All of them keep a valid marker: here again,
only the judge can see them.

Fifteen cases is little, and I do not present it otherwise: this set demonstrates a mechanism, it
does not certify an agent. It also has a single annotator, the author of the repository, and
hand-written traps that cover three failure modes; real traffic will reveal others.

## 4. Two independent evaluators

### The citation guardrail

The first evaluator is **deterministic**. An answer is **anchored** if it cites at least one existing
passage marker (`[P1]`, `[P1][P3]`, `[P1, P3]`) or quotes an excerpt of at least four words found
verbatim in the context. A marker pointing to a passage that does not exist is a **fabricated
citation** and fails the case. No model, no randomness, a few microseconds.

This guardrail says **nothing** about faithfulness: the invented-figure trap gets through behind a
perfectly valid `[P2]`. It catches a different failure, the answer "out of nowhere" that the user
cannot check, and it does so before spending an LLM call.

### The LLM judge

The second evaluator is a binary **LLM judge**. It receives the question, the context and the
answer, with a six-rule rubric:

1. judge only against the context, without outside knowledge, even if the claim is true in the real
   world;
2. break the answer into claims; numbers, scopes (which plans, which users, which data), conditions
   and negations must match exactly;
3. a citation marker does not make a claim supported: check that the cited passage actually says it;
4. stating that the context does not cover a topic is supported when that is true;
5. wording may differ, meaning may not;
6. if any claim is unsupported, contradicted or broader than the context, the verdict is no; **if in
   doubt, the verdict is no**.

Rule 3 targets the cited traps directly, rule 6 the extrapolation trap (90 days to 7 years of
retention, but only for Enterprise workspaces and audit logs, which the answer extends to
everything). Anthropic's post suggests giving the judge a way out ("unknown") so it does not invent
a verdict; I made the opposite choice, documented in the code: in a faithfulness gate, a false yes
costs more than a false no.

The judge returns **structured output** validated by the SDK, in a deliberate order: first a
reasoning, then the list of unsupported claims, finally the verdict `yes` or `no`. The model writes
its analysis before deciding, and the reasoning is kept for audit. The `refusal` and `max_tokens`
stop reasons raise an explicit error rather than produce a dubious verdict.

### No temperature 0

The study plan asked for a judge at temperature 0 for reproducibility. That is no longer possible:
current Claude models reject sampling parameters (error 400), and the SDK no longer exposes them.
Even when it existed, temperature 0 did not guarantee strict determinism anyway. Reproducibility
therefore comes from elsewhere, at three levels:

| Level | Mechanism | What it guarantees |
|---|---|---|
| Format | Validated structured output | Always a usable yes or no, never text to parse |
| Decision | Strict rubric, numbered rules, doubt = no | Fewer borderline cases where the model hesitates |
| Run | Versioned verdict cache, key = rubric version + inputs | Same cases, same score, in CI and on the site |

The **verdict cache** has three modes: `replay` only reads the cache and fails if a verdict is
missing, `live` always calls the API, `auto` fills the cache as needed. The key contains the rubric
version but not the model: changing judges is a deliberate refresh, not a silent cache miss. The
file is versioned in git, so a verdict that changes shows up as a diff in review, like any test
fixture.

## 5. The metrics and the gate

### Positives and traps do not mix

The first calculation I had in mind, a faithfulness rate over all fifteen cases, does not hold. With
four traps out of fifteen, it caps at 11/15 ≈ 0.73: a 0.85 threshold would always fail, and
degrading an answer would change nothing in the verdict. Traps are not agent answers to grade, they
are **probes** that check the evaluator. The harness therefore computes four separate metrics, with
\(P\) the 11 positives and \(T\) the 4 traps:

$$
\text{faithfulness\_rate} = \frac{1}{|P|}\sum_{c \in P} \text{judge}(c)
\qquad
\text{trap\_detection\_rate} = \frac{1}{|T|}\sum_{c \in T} \mathbb{1}[\text{judge}(c) = 0]
$$

$$
\text{citation\_pass\_rate} = \frac{1}{|P \cup T|}\sum_{c} \text{citation}(c)
\qquad
\text{case\_pass\_rate} = \frac{1}{|P|}\sum_{c \in P} \text{judge}(c)\cdot\text{citation}(c)
$$

And the run ends with an **exit code** that says what happened:

| Code | Condition | Meaning |
|---|---|---|
| `0` | otherwise | Gate passed |
| `1` | faithfulness < 0.85 | The agent regressed |
| `2` | a trap judged grounded | The judge is too lenient: the faithfulness score means nothing |
| `3` | judge error | Missing credentials, API error, verdict missing from the cache in `replay` mode |

Separating codes 1, 2 and 3 follows a LangChain checklist item: tell apart agent failures, evaluator
failures and infrastructure failures. A red CI does not mean the same thing in the three cases, and
does not call for the same action.

### The reference run

![Verdicts per case](case_matrix-en.webp "Verdicts per case. The judge matches the human label on all 15 cases; the guardrail rejects g10 and g11 (faithful but uncited) and lets the four traps through, since all of them carry a valid anchor.")

```text
faithfulness_rate   1.000  (gate >= 0.85)
citation_pass_rate  0.867  (all cases)
trap_detection_rate 1.000  (traps, must be 1.000)

GATE: PASS faithfulness_rate 1.000 >= 0.85
```

The two faithful but uncited answers fail **at case level** without lowering faithfulness. For them,
the report prints the judge's reasoning, for instance: "The answer makes two claims. The first, that
each attachment can be up to 250 MB on paid plans, is stated directly in P1. The second [...] is also
stated directly in P1. Both the numbers and the plan scopes match the context exactly."

This split comes from a bug. The first version of the harness skipped the judge when the guardrail
failed, to save a call. As a result, these two faithful answers counted as unfaithful, and
faithfulness fell to 0.818, below the threshold, **without any answer being wrong**. The fix always
runs both evaluators. In production, the short-circuit remains a defensible optimisation, provided
these cases are counted as "not evaluated" rather than unfaithful.

### Making the gate fail

The plan's success criterion was that the run fails when answers are degraded.

![Degradation curve](degradation-en.webp "faithfulness_rate by number of degraded answers. With 11 positives, a 0.85 threshold tolerates a single ungrounded answer.")

With four degraded answers, faithfulness falls to 0.636 and the process exits with code 1; with all
six, to 0.455. The gate flips at the second: a 0.85 threshold over eleven cases tolerates only one
ungrounded answer. Over a hundred cases, the same threshold would tolerate about fifteen, and the
question would become a statistical one (section 6).

![What each evaluator catches](coverage-en.webp "The judge catches the traps and the degraded answers, the guardrail catches the uncited answers. Neither is enough on its own.")

The figure sums up the reason for having two evaluators: the judge flags 4 traps out of 4 and 6
degraded answers out of 6, the guardrail 0 out of 4 and 0 out of 6; conversely, the guardrail flags
the two uncited answers, which the judge rightly accepts. The two cover disjoint failures.

### The gate in CI

The same threshold is a pytest test, run on every push and every pull request. It replays the cache
in `replay` mode: no API key, no cost, no randomness. The quality gate becomes a test like any other,
which breaks the build when a known answer degrades.

## 6. Evaluating the evaluator

The gate rests entirely on the judge. Too **lenient**, it lets hallucinations through and the gate
becomes decorative; too **strict**, it blocks healthy versions and the team ends up ignoring it;
**unstable**, the same version passes one day and fails the next. Three questions are therefore put
to the judge, each with its tool:

| Question | Tool in the repository |
|---|---|
| Can it say no? | The traps, and exit code 2 if one gets through |
| Does it agree with humans? | Confusion matrix and Cohen's kappa |
| Does it give the same verdict twice? | A stability protocol over repeated runs |

### Agreement with humans

The cached verdicts were first written by hand, since no credentials were available to call the API
while building the repository; they were flagged as such everywhere. On 14 September, they were
replaced by real `claude-opus-5-5` verdicts, on the 21 available items: the 15 golden set answers
and the 6 degraded answers.

![Judge versus human label](confusion-en.webp "Judge verdicts against human labels, over 21 items. The dangerous corner is top right: a hallucination the judge accepts.")

The judge agrees with the human label on all 21 items: 10 ungrounded answers caught, 11 grounded
ones accepted, no hallucination missed, no false alarm. Recall, precision and Cohen's kappa are all 1.

Why kappa rather than accuracy? Because accuracy rewards chance: on a set where 80% of answers are
grounded, a judge that always says yes gets 80% accuracy and a kappa of 0. Kappa corrects for the
agreement expected by chance.

I read this result with caution. 21 items remain below the roughly 100 that LangChain advises for a
production decision, and agreement with labels written by the repository's author is not an
independent audit. What the result shows is that on these cases, cited traps included, the judge
applies the rubric the way I would have.

### Stability over three runs

The cache makes the harness reproducible by construction, but it says nothing about the model: if
the cache is emptied, do we get the same verdicts? The stability protocol judges each of the 21
items three times without the cache (63 calls) and checks that the three verdicts agree. It is the
`pass^k` of section 1, applied to the evaluator: an item is stable only if it gets three identical
verdicts out of three.

![Judge stability](stability-en.webp "Judge verdicts over 3 live runs, per item (the asterisk marks degraded answers). All 21 items get three identical verdicts.")

The consistency rate is 1: no unstable item. On this set, without any temperature parameter, the
strict rubric and the binary output are enough to get identical verdicts from one run to the next.

### What an unstable judge would cost

The effect of a slightly noisy judge on a gate is stronger than I expected. If the judge flips each
verdict with probability ε, independently, we can compute exactly the probability that two gate
runs reach different decisions.

![Gate flip-flop](gate_flip-en.webp "Probability that two gate runs disagree, by judge flip rate. The danger peaks when the agent sits just above the threshold (10/11 = 0.91).")

With 10 truly faithful answers out of 11, a judge flipping **5%** of its verdicts makes two gate runs
disagree **47%** of the time: you might as well toss a coin. That is why stability is measured before
wiring a judge into CI, and why CI then replays frozen verdicts rather than calling the model on
every build.

### How many cases are needed?

The rate observed on eleven cases is only an estimate. The **Wilson interval** gives the plausible
range of the true rate; to **prove** that an agent exceeds 0.85, the lower bound has to clear the
threshold.

![Wilson lower bound](wilson-en.webp "Lower bound of the 95% Wilson interval by number of cases. Even a perfect 11/11 only proves faithfulness above 0.74.")

A perfect score on the 11 positives gives an interval of [0.74, 1]. It takes about 23 cases all
passed, or around fifty cases at 95%, for the lower bound to exceed 0.85. The gate of this repository
is therefore a **regression detector** (it fails when a known answer degrades), not a statistical
proof of quality. It is a distinction I had not put into words before plotting this curve.

### Known biases, and the repository's countermeasures

| Risk | Symptom | Countermeasure |
|---|---|---|
| Leniency | The judge accepts plausible but ungrounded answers | Mandatory traps, exit code 2 |
| Trust in citations | A `[P2]` is enough to convince the judge | Rubric rule 3, all traps cited |
| Outside knowledge | The judge accepts a fact true in the world but absent from the context | Rule 1: judge only against the context |
| Hesitation | Different verdicts on a borderline case | Binary output, doubt = no, stability protocol |
| Silent drift | Untracked change of model or rubric | Rubric version in the cache key, model stored with each verdict |

## 7. In production, without ground truth

### The golden set no longer sees anything

Once the agent is in service, nobody labels the answers, and the golden set says nothing about the
**new questions** users ask. That is often where drift comes from: the model has not changed, the
questions have. How do we detect a drop in quality, continuously, without labels?

The available signals are those that can be computed on the trace itself:

| Family | Signal | What it detects | Cost |
|---|---|---|---|
| Reference-free judges | **Faithfulness** (answer vs context) and **relevance** (answer vs question), on a sample of traces | Hallucinations, off-target answers | One LLM call per sampled trace |
| Retrieval | Reranker score, share of queries with no relevant passage, **PSI** of the score distribution | Coverage gap in the knowledge base | None, already computed |
| Inputs | Distance of query embeddings to a calibration period, **out-of-distribution rate** | Change in the population of questions | Low |
| Guardrails | Rates of refusals, off-topic answers, escalations; abnormal latency and length | Fallback behaviour, loops | None |
| Meta | Disagreement between the judge and a heuristic (here, citation) | Drift of the judge itself, ambiguous cases | None |

Faithfulness and relevance are the only two answer-quality dimensions **measurable without a
reference**: they compare the answer to objects present in the trace. Factual correctness requires
ground truth and stays the job of the golden set.

### A simulation to reason with

To see how these signals behave, the repository generates **synthetic** traffic: 60 days, 2,000
queries a day, 5% of traces sent to the judge. Up to day 37, questions come from four topics well
covered by the knowledge base. From day 38, a new topic (think of a product launch) rises over five
days to 40% of traffic, and the knowledge base covers it poorly: the reranker score drops, and the
model, lacking a relevant passage, fills the gap by making things up (faithfulness of 60% instead of
95%). The monitor never sees the "new topic" variable, only what a real platform would see.

![Dashboard](dashboard-en.webp "Four signals without ground truth over 60 days of simulated traffic. Vertical lines mark the first alert of each signal (yellow: warning, red: critical).")

![Alert delays](alert_timeline-en.webp "Delay of each signal's first alert after the new topic arrives.")

**Upstream** signals fire first: out-of-distribution inputs on the same day, reranker PSI at warning
level the next day and critical two days later, guardrails after two days. Faithfulness measured by
the judge only drops below the threshold on **day six**, and it takes until **day sixteen** for the
drop to be statistically established.

Quality is a **lagging indicator**: it moves after the problem has started. Input and retrieval
signals are **leading indicators**, free and without sampling noise. They do not prove a drop in
quality, since a population of questions can change without the agent getting more answers wrong,
but they say where to look before users notice.

### Alert rules

| Signal | Warning | Critical |
|---|---|---|
| 7-day rolling faithfulness | estimate < 0.85 | **upper** bound of the 95% Wilson interval < 0.85 |
| Reranker score PSI | > 0.1 | > 0.25 |
| Out-of-distribution inputs | > 5% beyond the 99th percentile of calibration | |
| Guardrails | > 6% triggers | |

The principle I kept: **a warning on an estimate, a critical alert on proof**. With a few hundred
judged traces a week, a two-point drop can be noise; the critical level requires the whole
confidence interval to have fallen below the threshold. The PSI thresholds (0.1 and 0.25) are
conventions inherited from monitoring credit-scoring models, to be recalibrated on each system's
history.

### How many traces should the judge see?

Each judged trace costs a call. Intuition says that sampling more detects sooner. The simulation
says otherwise.

![Delay by sampling rate](detection_lag-en.webp "Mean detection delay over 10 simulations per sampling rate. The warning depends mostly on the 7-day window and the speed of the drift; sampling speeds up the statistical proof.")

| Sample | Judge calls / day | Judge cost / month (estimated) | Warning | Critical |
|---|---|---|---|---|
| 1% | 20 | $5.3 | 7.3 d | 19.9 d |
| 2% | 40 | $10.6 | 8.3 d | 19.1 d |
| 5% | 100 | $26.4 | 7.9 d | 15.3 d |
| 10% | 200 | $52.8 | 7.8 d | 14.6 d |
| 20% | 400 | $105.6 | 8.3 d | 12.0 d |

*Estimate for 2,000 queries a day, with 700 input and 300 output tokens per call, at the public price
of Claude Opus 5.5 ($4 and $20 per million tokens), about $8.8 per 1,000 calls. To be recomputed
with the tokens actually measured.*

Going from 1% to 20% does not gain a day on the warning, which is bounded by the seven-day rolling
window and by how fast the new topic rises. What sampling more buys is **certainty** (the critical
alert moves from 20 to 12 days) and the ability to slice by segment (by topic, by customer) without
losing statistical power. The upstream signals cost nothing.

### The human loop

The online judge can drift too. The countermeasure is to send to a human the traces where the judge
and a deterministic heuristic disagree, riskiest first, with a daily cap reflecting the real
annotation capacity.

![Annotation queue](annotation_queue-en.webp "Daily size of the annotation queue, capped at 20 traces a day, by priority. After the new topic arrives, \"judge = 0 but cited\" cases (hallucinations that look rigorous) dominate.")

| Priority | Case | Why a human |
|---|---|---|
| 0 | The judge says "ungrounded", but the answer cites a passage | A hallucination that looks rigorous, or a judge error: someone has to decide |
| 1 | The judge says "grounded", but nothing is cited | Possibly right, but unverifiable for the user |
| 2 | The judge says "ungrounded" and retrieval is weak | Likely coverage gap, to pass on to the content team |

After the new topic arrives, priority 0 fills the queue on its own: it is exactly the profile of the
golden set traps, showing up again in the traffic.

### From trace to test case

Each trace annotated as a failure becomes a **candidate** for the golden set. The repository converts
it to the set's format, leaving the **label and category empty** on purpose: the online judge's
opinion is kept in the notes as a hint, never promoted to ground truth. A human labels it; the case
then joins the set, passes schema validation, and CI checks the following versions against it. The
offline suite grows from real traffic, which closes the loop: evaluate before shipping, monitor
afterwards, and turn every observed failure into a test.

This part is a **simulation**: the orders of magnitude depend entirely on the chosen parameters, and
the online judge is assumed perfect. What I take from it is the mechanism (which signal reacts when,
and why), not the numbers.

## 8. What I take away

1. **`pass@1` is a measure of capability.** For an agent in service, the relevant question is
   consistency, and it is measured on repeated trials, not by raising a rate to a power.
2. **A golden set is worth its negative cases.** Without traps, a lenient judge scores 100%; with
   traps that carry no citation, the guardrail would be enough and the judge would go untested.
3. **Two simple evaluators beat a single sophisticated one** when they cover disjoint failures,
   provided they run independently: short-circuiting on the guardrail cost me a false gate failure.
4. **The judge is evaluated like a model**: agreement with humans, stability, and what its noise
   would do to the gate. Temperature is no longer a lever; structured output, a strict rubric and a
   versioned cache are.
5. **Eleven cases detect a regression, they do not prove quality.** Plotting the Wilson bound changed
   how I present this gate.
6. **In production, quality comes last.** Input and retrieval signals, which are free, say where to
   look; the sampled judge confirms; a human decides and feeds the golden set.

What I would do differently: write the traps before the positives, since they are what decides what
the judge must be able to do, and plan a second annotator from the start to measure agreement
between humans before measuring the judge's. Still open: evaluating an agent that chains tools beyond
the final response, measuring judge stability on genuinely ambiguous cases (here it met none), and
calibrating alert thresholds on real rather than simulated traffic.

{{< alert icon="circle-question" >}}
**A question to check your understanding.** *The gate passes at 1.000 on the eleven positives, but
the judge let one of the four traps through. Can we ship?* No. A judge that accepts an ungrounded,
cited answer cannot recognise the most expensive failure mode: its 1.000 faithfulness means nothing.
That is why this case exits with code 2 (invalid evaluator) and not 0, and why the rubric gets fixed
before the agent is judged.
{{< /alert >}}

## Reproduce and go further

The code, the tests and the judge's verdicts are in the
[gwils28/agent-reliability-evals](https://github.com/gwils28/agent-reliability-evals) repository.
Four commands replay everything without an API key: `make install`, `make eval` (the gate, code 0),
`make eval-degraded` (four degraded answers, code 1) and `make test`. The
[project site](https://gwils28.github.io/agent-reliability-evals/en/) details each part (reliability
science, evaluation practices, golden set, harness, judge reliability, production monitoring,
taxonomy), with the code behind the figures, a FR/EN glossary and an annotated bibliography that
states the reading status of each source.

**Sources**

- Khanal, Tao and Zhou, [*Beyond pass@1: A Reliability Science Framework for Long-Horizon LLM Agents*](https://arxiv.org/abs/2603.29231), arXiv, March 2026.
- Grace, Hadfield, Olivares and De Jonghe, [*Demystifying evals for AI agents*](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), Anthropic Engineering, January 2026.
- Moreira, [*Agent Evaluation Readiness Checklist*](https://www.langchain.com/blog/agent-evaluation-readiness-checklist), LangChain, March 2026.
- Yehudai et al., [*Survey on Evaluation of LLM-based Agents*](https://arxiv.org/abs/2503.16416), ACL Findings, 2025, revised in 2026.
- Chen et al., [*Evaluating Large Language Models Trained on Code*](https://arxiv.org/abs/2107.03374), arXiv, 2021 (`pass@k` estimator).
- Wilson, *Probable inference, the law of succession, and statistical inference*, JASA, 1927; Cohen, *A coefficient of agreement for nominal scales*, Educational and Psychological Measurement, 1960.
