---
title: "Contextual Retrieval: from naive RAG to contextualised chunks"
date: 2026-10-16
draft: false
description: "Two weeks of hands-on research into document retrieval for LLMs: BM25, hybrid search, a reranker and contextualised chunks measured one by one on 1,147 financial questions, then a fixed pipeline compared with an agent that runs its own search. What each layer brings, what it costs, and where the problem moves."
summary: "On financial reports, vector search alone gathers all the evidence for 67% of the questions; with three more layers, 94%. What I observed by measuring each layer, then by letting an agent search instead of the pipeline."
categories: ["Tech watch"]
featureImage: "cover.png"
tags: ["RAG", "information retrieval", "Contextual Retrieval", "BM25", "reranking", "agentic RAG", "evaluation", "FinQA", "LLM", "python"]
showTableOfContents: true
---

{{< katex >}}

{{< lead >}}
A documentation assistant can be wrong because its model reasons badly, or because it was never given
the right page. From the outside, the two failures look alike. What do we gain by repairing retrieval,
layer by layer, and what is left to repair afterwards?
{{< /lead >}}

{{< note-ia >}}

This post distils **two weeks of hands-on research** (15 to 29 July 2026, 31 commits) into
**information retrieval for RAG** (*Retrieval-Augmented Generation*: search for passages, paste them
into the prompt, let the model answer). I am comfortable with statistics and machine learning, but I
was close to a beginner in information retrieval. I had picked up the basics by studying Chip Huyen's
*AI Engineering*, and put my
[practical work online](https://github.com/gwils28/AI_Engineering__ByTheBook): BM25, hybrid search,
reranking, tried out on a small corpus of ten documents. I still had to test them on real reports, with
a measurement protocol. I worked in four stages: read the sources and rewrite the
building blocks, set up a benchmark on financial reports, plug in a generator and an agent, then
compare the whole with a literature survey. The code, protocols and results are in the
[contextual-retrieval](https://github.com/gwils28/contextual-retrieval) repository. The figures are
drawn from its result files and its notebooks, which I re-ran for this post.

{{< alert icon="lightbulb" >}}
**In short.** 380 pages of annual reports, 1,147 questions for retrieval, 100 for generation, an open
model with 7 billion parameters:

1. **Each retrieval layer brings a measurable gain.** The share of questions with all their evidence
   retrieved goes from 0.674 (dense search) to 0.726 (hybrid), 0.840 (reranker), then **0.944**
   (contextualised chunks).
2. **Contextualised chunks bring almost as much as the reranker**, and most of their cost is paid
   once, at indexing time.
3. **My intuition about tables was wrong.** One chunk per row, with its headers, does clearly worse
   than blind chunking.
4. **Once retrieval is repaired, the problem is elsewhere.** The fixed pipeline has all the evidence
   for 94 questions out of 100 and misses 67 of them.
5. **The agent showed no gain**: 0.18 accuracy against 0.28, for 7.6 times the cost. The gap is not
   significant on 100 questions.
6. **Its traces say why**: 97% of its chunk reads target passages it already had in front of it.
{{< /alert >}}

## 1. The problem: two failures that look alike

### Retrieval or generation

A so-called naive RAG takes four steps: **split** the documents into pieces (*chunks*), **encode** each
piece as a vector, **retrieve** the *k* closest to the question, **generate** the answer. A wrong
answer then has two possible origins, which call for opposite remedies.

| Failure | What happened | Where the remedy is |
|---|---|---|
| **Retrieval** | The useful passage was not in the top *k* | Chunking, representation, ranking |
| **Generation** | The passage was there, but the model misread it | Model, prompt, output format |

Looking only at the final answer, we cannot tell them apart, and we may end up reworking the prompt
when the right passage never reached the model. The whole project therefore follows one rule:
**retrieval is judged on the passages found, generation on the answer**, and the two are only crossed
at the end.

### A table cut in two

One example from the test set will serve as a running thread. The question is about Republic Services,
an American waste management company: *by what percentage did the allowance for doubtful accounts
decline in 2018?* The calculation is simple, (34.3 − 38.9) / 38.9, or about −11.8%. We still have to
find the two numbers.

![A table chunked in two ways](cut_table-en.webp "The same table, split into 200-token windows or row by row. On the left, the cut falls in the middle of the first row: the label stays in one chunk, the values go to the other, and the years are lost.")

Naive chunking cuts every 200 tokens, without looking at what it cuts. Chunk 335 contains the right
figures, but nothing says any more which year they date from, or which company they belong to. This is
not an isolated case: over the whole set, **9.9%** of the useful facts are cut between two chunks, and
**27%** of the useful table rows are separated from their header row.

## 2. The building blocks

### Dense search compares meanings

An **embedding model** turns a text into a vector, so that texts with similar meanings land close to
each other. Chunks are ranked by **cosine similarity** with the question:

$$
\cos(q, d) = \frac{q \cdot d}{\lVert q \rVert\,\lVert d \rVert}
$$

Question and document are encoded separately, so the document vectors can be computed once and for all.
That is also the limit of the method: all the nuance of a passage has to fit in a single vector.

### BM25 counts words

**BM25** ranks documents by the words they *literally* share with the question:

$$
\text{BM25}(q,d)=\sum_{t\in q}\text{IDF}(t)\cdot\frac{tf(t,d)\,(k_1+1)}{tf(t,d)+k_1\left(1-b+b\,\dfrac{|d|}{\text{avgdl}}\right)}
$$

The formula boils down to three ideas: a rare word weighs more than a common one (\(\text{IDF}\)),
repeating a word brings less and less (\(k_1\)), and a long document is penalised because it contains
more words by chance (\(b\)).

![Anatomy of BM25](bm25_anatomy-en.webp "On the left, the notebook's calculation, term by term: the word 4417 appears in only one document and carries most of the score. In the centre and on the right, the effect of the formula's two settings, at equal IDF.")

I rewrote BM25 from scratch, with the `rank-bm25` library as the reference for the tests. I learned a
detail missing from the textbooks I had read: when a word appears in more than half of the documents,
its IDF becomes negative, and the library replaces it with a floor value. My first tests were failing
for that reason.

### What each one misses

The first notebook compares the two engines on a toy corpus of twelve financial sentences.

![Scores of the two engines on a toy corpus](toy_heatmap-en.webp "Twelve sentences, five queries. Dense search gives everything a score, with small gaps. BM25 gives almost everything zero, with sharp gaps when a rare word matches.")

Three columns sum up the essentials:

- **"share buyback"**: the target sentence says *repurchased shares*. No word in common, so BM25 gives
  zero everywhere; dense search finds it through meaning;
- **"KX-4417"**: both engines are right, but dense search separates KX-4417 from KX-4471 by only 0.04,
  where BM25 separates them by a factor of 2.4;
- **"CECL"**: both fail. The text talks about *current expected credit loss* without ever writing the
  acronym. No combination of the two engines can recover this case.

I expected dense search to get near-identical identifiers wrong, and it did not happen. On twelve
sentences, a thin margin is enough. The supposed weakness still had to be demonstrated on a real corpus
(section 6).

### Merging two rankings

**Hybrid search** runs both engines and merges their lists. Their scores are not comparable (a cosine
is bounded, a BM25 score is not). **Reciprocal Rank Fusion** (RRF) gets around the difficulty by
keeping only the ranks:

$$
\text{RRF}(d)=\sum_{\text{lists }L} \frac{1}{k+\text{rank}_L(d)}\qquad(k=60\text{ by convention})
$$

![Reciprocal Rank Fusion](rrf-en.webp "A document present in both lists adds up two contributions and moves ahead. With k = 60, the first rank is worth only 1.15 times the tenth: what counts is being in both lists.")

One trap I met along the way: when BM25 gives every document zero, its "ranking" is just the order of
the corpus. Only documents with a positive score should be passed on to the fusion.

### Rereading with a cross-encoder

The **reranker** is a model that reads the question and a passage *together*. It can check that "2018"
in the question does match the 2018 column of the table, which comparing two vectors does not
guarantee.

![Bi-encoder and cross-encoder](two_encoders-en.webp "The bi-encoder summarises each text before comparing them. The cross-encoder relates every word of the question to every word of the chunk, at the price of one read per candidate and per query.")

Since nothing can be precomputed, it is only given a shortlist. Hence the two-stage organisation, which
is the one used in the benchmark:

![The retrieval pipeline](funnel-en.webp "The first stage aims for recall, the second for precision.")

## 3. What the sources say

### Contextual Retrieval, by Anthropic

The idea Anthropic published in 2024 acts earlier, on what gets indexed. Before indexing, an LLM
receives the whole document and one chunk, and writes **a short note that situates the chunk within its
document**. The note is placed in front of the chunk, then both indexes, dense and BM25, are built on
the enriched text. Here is what this gives on chunk 335, with the note that was actually produced:

![The chunk before and after contextualisation](context_card-en.webp "The note restores what the cut had lost: the subject, the date, the company. The chunk, missing from the top 10 of all four engines, enters it every time.")

Not one character of the chunk has changed; it has become *findable*. Rereading the note, I also saw a
mistake: it mentions "the year 2014" for a 2018 report. The explanation is in the data, where FinQA
often replaces a long dash with its Unicode code, "2014". The model took it for a year. The mistake has
no effect on this question, but a note written by an LLM is still generated data, to be spot-checked.

To reduce the cost, the whole document is cached and shared by all its chunks. Anthropic quotes about
1 dollar per million document tokens, paid once.

![Anthropic's results](anthropic-en.webp "The often-quoted reductions of 49% and 67% are relative, on a failure rate that was already low. In absolute terms, they are worth 2.8 and 3.8 points.")

Both readings are accurate. They do not say the same thing to someone who has to decide.

### A-RAG: letting the model search

Everything above is a **fixed pipeline**: the same steps for every question. **Agentic RAG** gives the
model search tools and lets it decide what to look for, then when to stop. A-RAG (Du et al., 2026)
offers three, at different granularities: keyword search, semantic search, and reading a chunk. The
searches only return snippets, and the model opens a chunk only if it looks promising.

The paper reports 74.1% correct answers on MuSiQue, a set of multi-step questions, against 52.8% for a
naive RAG with the same model (GPT-5-mini). It also observes that the remaining errors become mostly
reasoning errors: better search **moves** the problem. I will come back to this finding, in another
form, in section 7.

### What careful reading corrected

Reading the sources in full rather than their summaries brought down two ideas in my initial plan:
A-RAG's keyword tool is not BM25 but an exact match without an index, and the agent uses fewer tokens
than naive RAG on only two of the paper's five datasets.

## 4. The benchmark

### FinQA, repurposed as a retrieval set

**FinQA** (Chen et al., 2021) gathers calculation questions about American annual reports. Each question
is annotated with its **supporting facts**: the sentences or table rows that contain the numbers of the
calculation. My corpus brings together the 380 pages of the test set (100 companies) in a single index.
It is small, but full of **near-duplicates**: 71 companies have pages from several years in it, with
the same tables and the same wording.

The set was not designed for retrieval, and it had to be adapted. Its questions were written with the
page in view: only **7.6%** name their company. "What is the change in rent between 2015 and 2016?" has
no single answer in a shared index. The protocol therefore adds the company name in front of each
question, a piece of information an analyst always has.

### Two chunkings, one trap

I compare **naive** chunking (1,702 chunks) with **table-aware** chunking, where each table row becomes
a chunk with its headers (4,024 chunks). I thought the second would win.

One precaution is needed: naive chunks are twice as long (178 tokens on average against 80). Comparing
the two at equal *k* amounts to comparing two prompt sizes. The protocol therefore also measures success
**at an equal token budget**.

### The metric: all or nothing

A subtraction needs both of its numbers. The main metric is `pass_all@10`: 1 if **all** the evidence for
the question is in the first 10 chunks, 0 otherwise. It is stricter than the usual metrics, which are
satisfied with one useful passage.

### A protocol frozen before the first figure

Data, metrics, configurations and statistical tests were written in a YAML file before any result was
read. Three choices matter for what follows:

- **bootstrap intervals**: the questions are resampled 10,000 times to estimate how much the score would
  move with other questions;
- **paired tests** (McNemar): two configurations answer the same questions, and only those that switch
  sides count;
- **a Holm correction**: with ten tests, the risk of at least one false positive can reach 40%; the
  correction brings it back to 5%.

This protocol had a cost. While checking 25 questions by hand, I found that 38 tables out of 379 have no
header row, and that my code was taking their first data row for column titles. I fixed it and threw
away a first run, none of whose scores had been read.

The notes were written by **Qwen 2.5 7B**, on a laptop graphics card: 5,726 chunks, about an hour and a
half.

## 5. What each layer brings

![Results by layer](layers-en.webp "Each layer is added to the previous ones. All six gains are significant after Holm correction.")

With naive chunking, we go from two questions out of three to more than nine out of ten. BM25 alone, not
shown in the figure, gets 0.735: on these documents, counting words does better than dense search alone
(0.674). I did not expect that.

### Wins and losses

![Questions won and lost](won_lost-en.webp "Adding the reranker to the naive pipeline solves 141 questions and loses 11.")

No layer comes without regressions. Here the balance is heavily in favour of each addition, but the
average alone would have hidden it. This is the view I now look at first.

### The price in latency

![Quality and latency](latency-en.webp "Each arrow links a configuration to its contextualised version.")

The figure reads in two movements. The reranker moves things to the **right**: 11 points for about
350 ms per query. Context mostly moves things **up**: the work was done at indexing time. One caveat,
though: the enriched chunks are longer, and the reranker takes 91 ms more to read them.

The point that interests me most is `contextual_hybrid`, without a reranker: 0.892 in 9 ms, better than
the full pipeline without context (0.840 in 355 ms). This comparison was not among the planned tests, so
I give it as an observation.

## 6. Where retrieval still fails

### The finest chunking does worse

Table-aware chunking loses with all four configurations tested, by 13 to 23 points. This is not an
effect of equal *k*: with 2,000 tokens each, the gap narrows (0.926 against 0.848 for the full
configuration) without disappearing.

![Granularity and success](granularity-en.webp "On the left, chunking by row turns many one-chunk questions into several-chunk questions. On the right, each extra chunk to retrieve lowers the success rate.")

The running example illustrates the mechanism. The four annotated rows for Republic Services, gathered
in two neighbouring chunks with naive chunking, take up four with the other. The full configuration
finds three out of four: for `pass_all`, that is a failure. The engine almost always reaches the right
page (at least one piece of evidence in 95.8% of cases), then misses a row.

I only tested one variant, one chunk per row. One chunk per table, or a retrieved row expanded to its
whole table, could give a different result.

### Getting the company wrong

![Causes of failure](failure_modes-en.webp "Context almost eliminates confusion between companies: from 39 to 2 with naive chunking. What remains is mostly incomplete.")

In a corpus of twin documents, finding the right type of table at the wrong company is an easy mistake.
The notes largely correct it: by my own count, 68% of them name the company, against 30% of the raw
chunks. This suggests a more direct solution: filtering on metadata.

![Three ways to supply the company](entity-en.webp "Restricting the search to the right company gains 9.5 points for raw chunks, with no additional model.")

When the company is known, a simple **filter** brings raw chunks to 0.935, almost the level of
contextualised chunks without a filter (0.944). The two levers overlap: with the filter, context adds
only 3.5 points. On this corpus, a good part of its value therefore lies in telling similar documents
apart.

### When BM25 makes up for dense search

The demonstration that the toy corpus did not provide comes here: **148 questions** where BM25 gathers
all the evidence and dense search does not. One case at Adobe concerns the interest and penalties linked
to tax positions. BM25 ranks the right table second, thanks to rare words shared with the question. Dense
search puts a table of restructuring charges first: same company, same accounting vocabulary, wrong
table. It recognises the subject and blurs the exact line item.

## 7. And the answer? Fixed pipeline versus agent

Retrieval now finds all the evidence for 94% of the questions. I then plugged in a generator, and asked
the architecture question: should we read once what the search found, or let the model search for itself?

### Four systems compared

![The four systems compared](systems-en.webp "The oracle serves as a ceiling. The agent starts from the same top 10 as the fixed pipeline: it can only add evidence.")

- the **fixed pipeline** reads the 10 chunks of the best configuration once;
- the **agent** starts from the same 10 chunks and can search by keywords or by meaning, read a chunk or
  a whole page. It stops when it considers itself ready, or after 6 calls. Once its budget is spent, it
  declines to answer rather than guess;
- the **cascade** calls the agent only if the fixed pipeline's answer looks doubtful;
- the **oracle** receives exactly the right chunks. It cannot be deployed: it measures what the generator
  is worth when retrieval is perfect.

The generator is the same everywhere, Qwen 2.5 7B. It never calculates: it writes a small program in
which each number cites the chunk it comes from, and code runs it.

```json
{"status": "answer",
 "steps": [
  {"op": "subtract",
   "arg1": "5829", "arg1_chunk": 2,
   "arg2": "5735", "arg2_chunk": 2},
  {"op": "divide",
   "arg1": "#0", "arg1_chunk": 0,
   "arg2": "5735", "arg2_chunk": 2}]}
```

This format comes from four versions of the prompt, developed on 100 development questions. The 100
evaluation questions, separate from those, were used only once.

### The bottleneck has moved

![Question-by-question diagnosis](diagnosis-en.webp "The two stages crossed. The fixed pipeline fails 67 times with all the evidence in front of it, and only 5 times for lack of retrieval.")

This is the figure that most changed how I read the project. Improving retrieval further would only act
on the five dark squares of the fixed pipeline. Even the oracle, with the right chunks and nothing else,
tops out at 44 correct answers.

The gap between the oracle (0.44) and the fixed pipeline (0.28) is instructive too: the latter reads
about 2,500 tokens, the former 260. The evidence is almost always there in both cases, but buried among
other passages in the second. This is a plausible explanation, which I have not isolated.

### The agent costs more and shows no gain

![Accuracy and cost](cost-en.webp "Equivalent cost if the same model were called through an API (0.30 dollars per million tokens).")

| System | Complete evidence | Accuracy | Wrong answers | Refusals |
|---|---|---|---|---|
| Oracle | 1.00 | 0.44 [0.34, 0.54] | 0.34 | 0.12 |
| **Fixed pipeline** | 0.94 | **0.28** [0.19, 0.37] | 0.40 | 0.05 |
| Agent | 0.98 | 0.18 [0.11, 0.26] | 0.31 | 0.33 |
| Cascade | 0.98 | 0.21 [0.13, 0.29] | 0.32 | 0.21 |

*The remaining questions correspond to invalid programs, which do not run.*

The agent does find missing evidence (0.98 against 0.94), and answers correctly less often. The gap with
the fixed pipeline **is not significant**: 17 questions lost, 7 won, p = 0.38 after correction. A hundred
questions are therefore not enough to claim that the agent is worse. They show no gain either, while it
costs 7.6 times more and takes 2.7 times longer. It is on this basis that the repository's decision
record keeps the fixed pipeline.

### A cascade is worth what its signal is worth

The cascade relies mainly on a **grounding check**: does each number in the program actually appear in
the cited chunk? The idea seemed natural, since a badly sourced answer is suspicious.

![The escalation signal](signal-en.webp "A good signal fires on wrong answers and stays silent on right ones. The grounding check leaves the same proportion of right answers on both sides.")

Grounded answers are right in 31% of cases, the others in 28%. On the development questions, the fault
came mostly from wrong citations, not from invented numbers. The cascade therefore sends 65 questions out
of 100 to the agent, on a criterion that separates almost nothing. This flaw was visible on the
development questions; as the rule was already frozen, I kept it and report the result as it stands.

## 8. Reading the traces rather than the score

The last block is a reading: the survey by Singh et al. on agentic RAG (April 2026 version). It provides
a vocabulary, and a recommendation I applied straight away: evaluate the **process**, not just the
result.

### Six calls, only one useful

![The trace of a lost question](agent_trace-en.webp "A real trace, replayed from the notebook. Five calls out of six bring back nothing the agent did not already have.")

The fixed pipeline answers this question correctly in a single read. The agent, starting from the same
passages, checks what it already has, discovers something new only on the sixth call, and uses up its
budget.

### The same behaviour at scale

![Summary of the tool calls](tool_calls-en.webp "Searches surface something new three times out of four. Reads add nothing four times out of five.")

The agent searches properly, then does not open what it found: **97%** of its chunk reads target its
starting top 10. When it stops by itself (71 questions), it is level with the fixed pipeline. When it
uses up its budget (29 questions), it gets zero by construction, where the fixed pipeline gets 38% right.

The score said that the agent was losing. The traces suggest a lead: refuse to reread a passage that is
already in the context. This is a hypothesis I have not tested. Both of these analyses were also defined
after seeing the results: they explain, they do not rank.

### The survey against the measurements

| Lesson from the survey | What I observe here |
|---|---|
| Agentic RAG is not always the right default choice | Points the same way: no gain shown, for 7.6 times the cost |
| Retrieval remains the main bottleneck | Not here: once retrieval is repaired, the bottleneck is generation |
| Autonomy requires explicit limits | Yes, but they are not enough: bounding the loop does not teach it to stop |
| The process must be evaluated | Yes: that is what made the agent's defeat understandable |

The survey also makes a useful distinction between a **workflow**, whose path is written in the code (my
cascade), and an **agent**, which chooses its path (my loop). Its comparison tables, on the other hand,
are qualitative judgements: no architecture is run against another. I use it to name things, not to
choose.

## 9. Costs and limits

![Economics of the layers](layer_economics-en.webp "Retrieval layers are bought in milliseconds, the agent loop in seconds. Context also requires one LLM call per chunk, only once.")

These results should be read with their limits:

- **a small corpus**: 380 pages. A real document collection contains many more misleading passages, and
  the absolute scores would probably be lower;
- **a single model**, open and modest in size, for both the notes and the answers. The conclusion about
  the agent concerns this generator, not agentic RAG in general;
- **100 questions** for generation, or about ±9 points: only large gaps would be visible;
- **a set that favours the fixed pipeline**: FinQA asks for one or two facts from the same page. Agents
  are designed for multi-step searches, almost absent here;
- **a tolerant matching rule**: the allowed gap is 0.005 in absolute terms for answers below 1, so that a
  wrong rate of 2.7% was counted as right. The accuracies are therefore on the optimistic side.

## 10. What I take away

1. **Separating retrieval from generation clarified everything.** Without the oracle and the diagnosis
   table, I would have kept improving a retrieval stage that was no longer the problem.
2. **Context repairs what chunking damages.** On documents that look alike, saying where a passage comes
   from matters as much as ranking it better.
3. **A metadata filter deserves to be tried early** when the entity is known: it is the cheapest gain I
   measured.
4. **More careful chunking is not necessarily better.** It depends on what the questions need to bring
   together.
5. **An escalation signal should be checked before it is used**, on development questions.
6. **An agent is evaluated through its traces.** The score shows the gap, the trace gives the reason.

What I would do differently: plug in a generator and an oracle much earlier, even rough ones, to know
where the problem lies before optimising a stage; and choose a relative tolerance to compare numerical
answers. Still open are retrieving a row expanded to its table, an agent prevented from rereading what it
knows, and questions that require crossing several documents.

{{< alert icon="circle-question" >}}
**A question to check your understanding.** *Your assistant answers 30% of the questions correctly.
Someone suggests adding a reranker. What do you measure first?* The share of questions for which all the
evidence already reaches the model. If it is low, the reranker can help. If it is 94%, as here, it can
only act on the remaining 6%: it is the reading that needs work.
{{< /alert >}}

## Reproduce and go further

The next step is in the
[Armor Gestion Lab page]({{< relref "/projects/armor-gestion-chiffres-sources" >}}): a fictional client who
requires a source for every number, a stronger generator, and complete annual reports.

The code, the protocols and the question-by-question results are in the
[gwils28/contextual-retrieval](https://github.com/gwils28/contextual-retrieval) repository. `uv sync`
then `make test` check the installation, `make b2-data` downloads FinQA, and `make course` re-runs the
notebooks from the versioned results. Re-running the full benchmark (`make b2`, `make b3`) requires a
GPU, and an Ollama server for generation. Each block has its course in French and English, its revision
sheet and its exercises with solutions, along with a shared
[glossary](https://github.com/gwils28/contextual-retrieval/blob/main/GLOSSARY.md).

**Sources**

- Anthropic, [*Introducing Contextual Retrieval*](https://www.anthropic.com/engineering/contextual-retrieval), 2024.
- Du et al., [*A-RAG: Scaling Agentic RAG via Hierarchical Retrieval Interfaces*](https://arxiv.org/abs/2602.03442), arXiv, 2026.
- Singh, Ehtesham, Kumar, Talaei Khoei and Vasilakos, [*Agentic Retrieval-Augmented Generation: A Survey on Agentic RAG*](https://arxiv.org/abs/2501.09136), arXiv, version 4, April 2026.
- Young Gao, [*RAG Is Not Dead: Advanced Retrieval Patterns That Actually Work in 2026*](https://dev.to/young_gao/rag-is-not-dead-advanced-retrieval-patterns-that-actually-work-in-2026-2gbo), dev.to, 2026.
- Chen et al., *FinQA: A Dataset of Numerical Reasoning over Financial Data*, EMNLP, 2021.
- Cormack, Clarke and Büttcher, *Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods*, SIGIR, 2009.
