---
title: "Financial RAG: an assistant that cites the source of every number, or declines to answer"
date: 2026-12-23
draft: false
nature: "labo"
description: "Applying the Contextual Retrieval research to a fictional asset management client: a guardrail without an LLM that brings unsourced numbers down to zero, two generators compared on the same questions, then the full chain on 20 annual reports, 5,486 pages."
summary: "A fictional client requires \"zero unsourced numbers\". A deterministic guardrail keeps the promise, on 100 questions and then on 20 complete annual reports. It guarantees provenance, not correctness: one answer in five is still wrong, and properly sourced."
tags: ["RAG", "LLM", "guardrail", "evaluation", "FinQA", "Claude", "Docling", "pgvector", "OpenSearch", "FastAPI", "python", "finance"]
featureImage: "cover.png"
showTableOfContents: true
---

{{< lead >}}
In an answer to a financial analyst, an invented number is worse than no answer at all. Can we guarantee
that every number comes from a document, and what is that guarantee worth once we have it?
{{< /lead >}}

{{< fiche-projet
    statut="Completed · study on 100 questions, then a local application"
    periode="31 July – 10 August 2026"
    stack="Python, Claude Sonnet 5.5, Qwen 2.5 7B, Docling, PostgreSQL + pgvector, OpenSearch, LangGraph, FastAPI, Docker, GitHub Actions"
    code="https://github.com/gwils28/contextual-retrieval/tree/main/deliverable-2-armor-gestion" >}}

{{< stats >}}
{{< stat value="0" label="unsourced numbers served" >}}with the guardrail; without it, 47 questions out of 100 with the small local model, 2 with Sonnet{{< /stat >}}
{{< stat value="37 → 75" label="right answers out of 100" >}}by changing only the generator, behind the same guardrail{{< /stat >}}
{{< stat value="1 in 5" label="wrong, but sourced" >}}the limit of the guardrail: it checks provenance, not reasoning{{< /stat >}}
{{< /stats >}}

{{< note-ia >}}

This page applies the post
[Contextual Retrieval: from naive RAG to contextualised chunks]({{< relref "/posts/contextual-retrieval" >}})
to a client case. The post measured document retrieval layer by layer, and showed that once retrieval is
repaired, the problem moves to generation. I pick up here where it stops.

## The goal

**Armor Gestion** is an invented regional asset manager. Its analysts spend about 30% of their time
searching annual reports, and a first RAG pilot served them invented figures. The request fits in one
sentence: **zero unsourced numbers**, every number must cite the table cell or the sentence it comes from.

The client is fictional, the documents are real: American annual reports, and the calculation questions of
the **FinQA** dataset. I wanted to learn three things:

- how to turn a demand for trust into a **rule that code can check**;
- how to measure **what this rule costs**, in lost answers, time and money;
- whether choices made on short pages **hold on complete reports**.

## Provenance is not correctness

The model never calculates anything itself. It writes a small calculation, in which each number states the
passage (*chunk*) it comes from, and code runs it. Checking provenance then becomes mechanical: is the
number written in the cited passage?

Three real answers show what this question catches, and what it lets through.

![Three real answers facing the guardrail](cases-en.webp "The first two answers come from the local model, the third from Claude Sonnet 5.5.")

- **On the left**, the calculation is right but the address is wrong. Correcting the address is enough.
- **In the centre**, the model multiplied by 100 to get a percentage. This 100 is written nowhere: the
  answer is refused, although it was right. That is the price of a strict rule.
- **On the right**, everything is sourced and everything is wrong: the model read the balance at the
  *start* of 2015 instead of the one at the *end*. The guardrail has no way to see it.

## The approach

{{< steps >}}
{{< step number="1" title="A frozen protocol" >}}
Questions, metrics, statistical tests and targets are written before any run. Tuning is done on 100
development questions; the evaluation questions are used only once.
{{< /step >}}
{{< step number="2" title="One guardrail, two generators" >}}
An open model with 7 billion parameters on my machine, and Claude Sonnet 5.5 through an API. Same
questions, same passages, same prompt: only the generator changes.
{{< /step >}}
{{< step number="3" title="A design dossier" >}}
Target architecture, service objectives, costs, data protection, one-month plan and risks, written from
the measurements.
{{< /step >}}
{{< step number="4" title="The full chain" >}}
Twenty complete annual reports, from the PDF page to the API, with a new evaluation on 145 questions.
{{< /step >}}
{{< /steps >}}

### The guardrail, step by step

![The guardrail in three steps](gate-en.webp "On 100 questions, the local model cites wrongly almost half the time; moving the citation is usually enough. Sonnet rarely gets the address wrong.")

The second step is the most useful. When a number is not in the cited passage but appears in another
passage given to the model, code moves the citation. No number changes, no model is called. The initial
request also included a fourth step: asking the model for a new answer while pointing out its mistakes.

## The results on 100 questions

### The cost of the guardrail depends on the generator

![Outcome of the 100 questions by guardrail](variants-en.webp "\"Invalid calculation\": the model answered, but its calculation does not run. A refused answer goes to an analyst.")

As soon as a guardrail is in place, no unsourced number is served any more. What remains is its cost:

- with the **local model**, refusing without repairing takes right answers from 40 down to 16. Re-citation
  brings them back to 37;
- with **Sonnet**, the guardrail costs no right answer;
- **regenerating brought nothing**. During development, a more insistent instruction even led to nine more
  answers being served, all nine wrong. I removed this step.

### The generator matters more than the rest

![Comparison of the two generators](generators-en.webp "The same guardrail, with re-citation, sits behind both models.")

This is the only difference that the statistical tests confirm in this study. The post located the
bottleneck in generation; here is its size: 38 points.

I also asked the question of the **agent** again, which searches for itself instead of reading once what it
is given. With a stronger model, it still shows no gain (74 right answers against 75) and costs 1.9 times
more. It stops almost at once, judging the starting passages sufficient.

### When the reference is wrong

Sonnet gives 19 answers counted as wrong. Rereading them for this page, I found at least five where the
**reference answer** is the problem. Asked for the percentage change in royalty fees between 8.4 and 9.3
million, for example, the model answers 10.7%, FinQA also displays 10.7%, but the reference calculation
used for scoring gives 9.3. I did not correct the scores: the rules were frozen. They are therefore
probably a little harsh.

## Moving to real reports

Those 100 questions were about pages already extracted and cleanly split. A client sends whole PDFs, 270
pages long on average here. So I built the full chain.

![Architecture of the full chain](architecture-en.webp "At the top, the work done once per report. At the bottom, the path of a question, up to the answer with its source cells or sentences.")

Each chunk receives a simple header (company, year, section) taken from the metadata, since only 12% of the
chunks contain the name of their company. I gave up having an LLM write a note for each chunk, as in the
post: about 11.5 hours of computation were left. In a partial trial, the header already brought most of the
gain.

### Retrieval gets harder

![Evidence retrieval by chunking](chunking-en.webp "With the best chunking, 18% of the questions still do not have all their evidence in the first 20 chunks.")

The client asked for chunking that respects tables. It does worse than naive chunking, as in the post. A
plausible explanation, seen on a few examples and not tested: isolating a table separates it from the
sentence that introduces it, whose words the questions often reuse.

### What becomes of the answers

![Outcome of the 145 questions](outcomes-en.webp "When evidence is missing, the system declines half the time. When it has everything, it is still wrong in almost one case out of five.")

| Target set before the results | Measurement | Met |
|---|---|---|
| No unsourced number served | 0 | yes |
| All the evidence in the first 10 chunks, for 80% of questions | 76% | **no** |
| 95% of answers in under 10 seconds | 3.5 s through the API, on the development questions | yes |
| 40% less research time | not measured | to be tested with analysts |

The system answers **66%** of the questions correctly, for about $19 per 1,000. The agent reaches 63%, at
$40: again, no gain shown. Among the numbers served that come from a table, 98% are linked to their exact
cell.

## What got in the way

- **One comma was enough to refuse good answers.** A number copied as "1,120" was split at the comma, and
  therefore could not be found in its source. The guardrail was right, its way of reading numbers was not.
- **Linking the questions to the reports.** FinQA provides excerpts, not positions in a PDF. A manual check
  showed a row matched to an unrelated table; after the fix, 90% of the 1,090 questions could be fully
  linked.
- **The agent was not reading whole tables.** Its tool returned only one chunk. The flaw was fixed during
  development, before the evaluation.
- **The retrieval target is missed.** 76% instead of 80%: I had set it before seeing the results, and I
  report it as it stands.

## What I take away

- **A promise of trust is better as a simple rule.** "Zero unsourced numbers" can be checked without any
  model, and holds on both sets of questions.
- **This rule does not replace review.** Answers should be presented as sourced drafts, with the cited cell
  next to each number.
- **Repairing the citation works better than asking for a new answer.** The repair is free and creates no
  new number.
- **A client's request should be tested too.** Table chunking, the agent and regeneration were in the
  brief; none of them showed a gain here.
- **Reading the errors one by one** taught me more than the score, including about the flaws of the test
  set.

**The limits.** The samples are small (100 and 145 questions, or about ±8 to 9 points) and FinQA questions
are about a single page, which favours the fixed pipeline. Only one model was tested through an API.
Finally, sending documents to an external API requires a compliance review, which the dossier lists without
settling.

The logical next step would be to add to each table the sentence that introduces it, and to have real
analysts try the tool: the time saved is the only promise in the brief that I could not measure.

## Reproduce

```bash
git clone https://github.com/gwils28/contextual-retrieval && cd contextual-retrieval
uv sync --all-packages --all-extras
make l2             # study on 100 questions, from the stored answers
make armor-report   # tables for the complete reports, without any API call
make armor-gate     # retrieval check, also run by the CI
```

Re-running the chain from the PDFs requires Docker, an NVIDIA graphics card and an API key. The
[design dossier](https://github.com/gwils28/contextual-retrieval/tree/main/deliverable-2-armor-gestion)
contains the study on 100 questions and the decision on the guardrail; the
[application](https://github.com/gwils28/contextual-retrieval/tree/main/armor-gestion) and its evaluation on
the complete reports are in a neighbouring folder.
