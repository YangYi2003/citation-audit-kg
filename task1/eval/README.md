# The promised check, delivered — and what it can certify

The proposal promised, for A3: *"Hand-annotate 20 citation acts; report type
agreement and the confusions."* This folder is that check, running.

```bash
python eval/score.py
```

## What is here

| File | Role |
|---|---|
| `acts.csv` | the 20 acts: sentence, anchor, two LLM passes, and an **empty gold column** |
| `annotation_guide.md` | the 5-label CiTO subset and the decision order that makes a run reproducible |
| `01_extract_acts.py` | how the 20 acts were cut from the article text |
| `02_fill_runs.py` | the two LLM passes, recorded row by row |
| `score.py` | agreement, Cohen's κ, per-label P/R/F1, confusions, and the power analysis |

Source of the sentences: the author's version of *RoboBallet* on arXiv
(`ar5iv.labs.arxiv.org/html/2509.05397`), fetched 2026-11-05, introduction and
methods. The full text is not redistributed; the 20 quoted sentences are ≤300
characters each and are the annotation data.

## The three results

**1. Gold is blocked, by design.** `score.py` prints `BLOCKED - 0/20` and refuses
to report an accuracy figure. The task sheet requires that a *person* checks the
evaluation reference annotations; until `gold_type` is filled and `signed=yes`,
there is no accuracy to report. This is deliberate: the alternative — letting the
model's own label stand in for the gold — would make the number meaningless.

**2. The two LLM passes agree 18/20 (90%, 95% CI 70–97%, κ = 0.83).** The two
disagreements are the same failure mode twice: a sentence that describes a
component without a use verb ("the policy network *is* a graph neural network
[19]"; "we decoupled … Polyak averaging [27]"). Free judgement reads that as use;
the decision order demands an explicit use verb and defaults to
`citesForInformation`. **This is self-consistency of one model, not accuracy.**

**3. n = 20 cannot certify reliability.** From the same run:

```
20/20 correct -> 100%  [84%, 100%]   width 16 pp
18/20 correct ->  90%  [70%,  97%]   width 27 pp
zero errors at n=20: lower bound 84% < 90%
n for a 90% lower bound with zero errors: 35
n for a 95% lower bound with zero errors: 73
n for ±5 pp at p=0.90: 139
```

## The answer to "does this show the LLM is reliable?"

**No — and the sample size, not the observed percentage, is why.**

- At n = 20 the confidence interval is ±13–16 pp wide. Observing 18/20 tells you
  the model is somewhere between 70% and 97%.
- Even a perfect 20/20 leaves the lower bound at 84%, below any defensible
  "reliable" threshold.
- To certify 90% at the lower bound you need **35 perfect acts**; 95% needs **73**;
  a ±5 pp estimate needs **139**.

So the honest claim this check supports is narrow and useful: *"two independent
passes of the same model agree on 18 of 20 citation types (κ = 0.83), and both
confusions are the same missing-verb case."* That is a statement about
**consistency and about where the model is unstable** — which is what an error
analysis needs — and it is **not** a statement that the model types citations
reliably.

## What would change the verdict

1. Fill `gold_type` (30–40 minutes for one person, 20 acts).
2. Add a second human annotator and report inter-annotator κ. If human κ is close
   to the model's self-consistency, the task is genuinely ambiguous at this
   granularity and no model can be scored on it.
3. If a reliability claim is required, annotate **139 acts** rather than 20. The
   cost is per-act minutes; the 20-act promise was a sample, not a measurement.
