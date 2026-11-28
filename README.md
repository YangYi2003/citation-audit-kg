# Citation audit — knowledge graph project

Two stages, one repository. Stage one builds a graph from structured records and
answers three questions about it; stage two reads twenty citing sentences,
attaches a citation type to the acts it can resolve, and measures the extraction.

## Check that it runs

**By hand, two commands.** Nothing else is needed — no database, no GPU, no key.

```bash
pip install -r requirements.txt
python run_all.py
```

The run ends with these lines. If you see them, every stage executed:

```
C1 … C7   PASS      the seven graph checks
56 rows written     the three queries
held-out acts : 9   the evaluation sample
READY
```

**By asking an assistant.** The five questions the project promised are the five
things worth asking for. Each row names the file and the line that answers it, so
an answer can be checked without reading the code. Two of the five are partly
answered, and say so.

| # | say this | it should open | the value found there |
|---|---|---|---|
| A1 | "Which references fall outside the seed's own topic set, and is that borrowing or drift?" | `task1/results/q1_citation_bands.csv:2-5` (core), `:6-12` (adjacent), `:13-19` (borrowed) | **4** rows at 0.5136–0.5158, **7** at exactly `0.0`, **7** in between; line 14 is Graph Attention at 0.0, line 19 the mis-filed welding paper |
| A2 | "Which cited works carry integrity signals, and how strong is each?" | `task1/graph/stats.json:12` (`retracted_works`), `:13` (`no_abstract`), `task1/QUALITY.md:10` | 0 retracted, 0 without a venue, 2 without an abstract, lowest in-ring in-degree 1 |
| A3 | "Are the zero-overlap references typed as tools, or claimed as authority?" | `task1/eval/acts_holdout.csv:6,9,10` (the three zero-overlap works), `task1/out/evaluation.md:22` | all three carry `gold_type=usesMethodIn` — Vizier, oriented bounding boxes, Nelder–Mead — and the rule reproduces **2 of 5** use-type acts; no zero-overlap act is labelled authority |
| A4 | "Does the citing sentence's claim match what the cited work's abstract says?" | `task1/out/evaluation.md:34` (section), `:43-45` (rows) | three acts checked lexically, all `supported`; the semantic half is stated open |
| A5 | "Per seed, what share of the list is core, borrowed and unresolved, and in what order should I read?" | `task1/results/q1_citation_bands.csv:13-19`, `task1/checks/report.md:12` | the seed's own 18 split **4 / 7 / 7**; line 12 of the report gives 18 of the article's 27 references recorded; the reading order is **not** in the repository and is marked open |

Two of the five are deliberately unfinished. A4 needs the full text of the cited
works for a semantic comparison, and A5 needs a person to write a reading order
before looking at the output — the deck says that is the metric, so it cannot be
produced by the same tool that is being measured.

**Signs that something is wrong.** An answer that quotes a number no file
contains; a claim that all checks pass without naming `C1`–`C7`; a citation
"traced" to a sentence rather than to a work id; both A4 and A5 reported as
finished. Three numbers are fixed by the data and cannot be argued with: 664
triples, 18 of 27 references recorded, and five of nine correct on the held-out
sample.

```bash
python run_all.py            # both stages, about one second, no network needed
python run_all.py --task 1   # stage one only
python run_all.py --task 2   # stage two only
```

Scope: one paper at a time, one ring of references, and sentence work only when
the citing sentences have been chosen and stored by hand. A new paper is one
command away.

```bash
python run_all.py --paper W2741809807 --fetch
```

That writes `papers/<id>/` and runs the same stages against it. Two files have to
come from a person: `data/external/bibliography_counts.json` (the article's own
reference count, used by check `C6`) and `eval/acts.csv` (the citation sentences
for stage two). Without them `C6` reports coverage as not annotated and stage two
is skipped with a message, rather than either number being invented.

Two bilingual guides sit alongside the code, plus the usage notice:

| file | covers |
|---|---|
| `docs/evaluation_bilingual.md` | the evaluation procedure, with the command and the file behind every number |
| `docs/defense_bilingual.md` | what to show, in which order, for the submission and the defence |
| `NOTICE.md` | the interface, the example run on another paper, and what is not open to modification |

## What each stage produces

Stage one writes 19 work nodes, 29 topics, 57 work-topic assignments, 23 citation
acts and 664 triples, checked by seven rules. Stage two writes a citation type
onto twelve of the twenty acts it reads, extends the graph with
`mapeg:citationFunction` and `mapeg:functionSource`, and scores a nine-act
held-out sample.

## Layout

| Path | Contents |
|---|---|
| `run_all.py` | the only entry point: `--paper`, `--task`, `--fetch` |
| `core/paths.py` | where a paper's data lives and how the seed is found |
| `task1/build/` | fetch, build, check, query, the A3 analysis |
| `task1/queries/` | three `.rq` files, the seed injected at run time |
| `task1/eval/` | annotated acts, two model passes, the scoring, the prompt record |
| `task2/build/` | typing, the mention resolver, measurement, held-out evaluation |
| `task1/viz/`, `task2/viz/` | the four figures, each generated by a script |
| `out/` inside the paper folder | typed acts, the extended graph, metrics, `evaluation.md` |
| `examples/task1/`, `examples/task2/` | one frozen instance of each stage, with a checksum table, for reading without running anything |
| `skill/` | an optional instruction file so an assistant can run the pipeline; see `skill/README.md` |

Each stage has its own README with the method, the numbers and the limits:
`task1/README.md` and `task2/README.md`.

## Requirements

Python 3.10 or newer and `rdflib`, installed from `requirements.txt`. No
database, no GPU, no service. The network is used only by `--fetch`; the OpenAlex
response is stored in `task1/data/snapshot/` and every build starts from it.
