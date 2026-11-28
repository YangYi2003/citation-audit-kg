---
name: citation-audit
description: >-
  Run the citation-audit knowledge graph project: stage one builds an RDF graph from
  OpenAlex records and answers three questions with saved results; stage two types
  citation acts from their sentences, resolves mentions to works, and scores a
  held-out sample. Use when asked to rebuild the graph, list the checks, answer the
  five project questions, or report how well the extraction did. Triggers: citation
  audit, rebuild the graph, Task 1, Task 2, citation bands, topic overlap, CiTO,
  annotation agreement, kappa.
metadata:
  version: 2.1.0
  entry: python run_all.py
  emits: task1/graph/graph.ttl, task1/checks/report.md, task1/results/*.csv, task1/out/*
---

# citation-audit

Run the pipeline, then report from the files rather than from this description.

## Run

```bash
cd <repository root>          # the folder containing run_all.py
pip install -r requirements.txt   # once, rdflib only
python run_all.py             # both stages, about one second, no network
```

`--task 1` or `--task 2` runs one stage. `--paper <OPENALEX_ID> --fetch` runs
another paper; it needs network and writes `papers/<id>/`.

## Read, in this order

1. `task1/graph/stats.json` — 19 works, 29 topics, 23 citation acts, 664 triples.
2. `task1/checks/report.md` — `C1`–`C7`, with the counts beside each verdict.
3. `task1/results/q1_citation_bands.csv` — the seed's 18 references by topic
   distance: four at 0.51–0.52, seven at exactly 0.00, seven between.
4. `task1/results/q2_cocitation.csv`, `q3_topic_bands.csv` — the multi-hop queries.
5. `task1/out/evaluation.md` — nine held-out acts: baseline 5, change 4, matching
   3 correct.
6. `task1/QUALITY.md` — which file backs each claim in the presentation.

## Answering

- Quote numbers from the files; every row of the README check table names a file
  and a line.
- `C6` is a published gap, not an error: 18 of 27 references recorded.
- `topicOverlap` errs both ways: a robotics paper filed under a welding topic reads
  as borrowed, a physics engine reads as adjacent.
- A4 is lexical only and A5 has no hand-made reading order yet. Never report them
  as finished.

## Do not

- Do not edit `task1/graph/`, `task1/checks/`, `task1/results/`, `task1/out/` by
  hand; they are generated. Change a script and re-run.
- Do not treat the two model passes as accuracy. They measure agreement, and the
  gold column is the one thing a person has to sign.
