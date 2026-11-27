# How to demo this (3 minutes)

## Zero: what you need

A terminal in this folder. No GPU, no database, no network, no install.
`rdflib` needs to be installed once (`pip install -r requirements.txt`); after that
nothing here touches the network.

## One: the whole thing in one command

```bash
python run.py
```

You get, in order: the graph build, seven checks, three queries, and a `READY`
block listing the four files to open. It takes about **0.1 s** — the joke to make
is that the expensive part happened offline, in the snapshot.

Worst case, if someone asks you to prove it is not hard-coded:

```bash
python run.py --clean && python run.py
```

Same sha1, same numbers. `C5` compares the hash and fails if they differ.

## Two: what to point at, in this order

| Step | File | What to say |
|---|---|---|
| 1 | `graph/stats.json` | "19 works, 29 topics, 23 citation acts, 509 triples." |
| 2 | `checks/report.md` | "Seven checks; six say *nothing to report*, and one is a gap I chose to publish." |
| 3 | `results/q1_citation_bands.csv` | "Four references at 0.52 — the field. Seven at 0.00 — borrowed machinery." |
| 4 | `results/q2_cocitation.csv` | "Two hops: five works in this ring cite RRT-Connect. That is the query that needs more than one relationship." |
| 5 | `checks/facts_sample.csv` | "Here is the manual part: 19 facts, `verified_by_human` still empty. I am not going to pretend a machine did that." |

## Three: the one artefact worth showing

Open `graph/graph.ttl`. It is a text file, and it reads like sentences:

```turtle
<https://openalex.org/W4413967980> a mapeg:Work ;
    skos:prefLabel "RoboBallet: Planning for multirobot reaching ..." ;
    mapeg:citedBy 21 .

<https://example.org/mapeg/citation/4f2b…> a cito:Citation ;
    cito:hasCitingEntity <https://openalex.org/W4413967980> ;
    cito:hasCitedEntity  <https://openalex.org/W1982346568> ;
    mapeg:topicOverlap 0.0 ;
    mapeg:band "borrowed" ;
    mapeg:derivation "max over shared OpenAlex topics of (citing score x cited score); …" .
```

That second block is the whole project in six lines: **the citation is a thing**,
it knows how far its two ends are apart, and it carries the rule that produced
the number.

## Four: the same demo inside DSH

Type the skill name, or any phrase its description lists:

- citation-audit
- "rebuild the Task 1 graph"
- "run the citation audit"

(The Chinese trigger phrases live in the skill's own description, not in this
repository, which is English throughout for the reviewer.)

The `citation-audit` skill runs the pipeline and reports from the files. That is
the difference from a slide: **the demo is the artefact being executed**, not a
screenshot of it.

## Five: if someone pushes

| Question | Answer |
|---|---|
| "Is 0.4 a real boundary?" | "No — it is a design choice, recorded in every node's `derivation`. Change one number, rebuild, the graph changes and I can diff it." |
| "Why is a robotics paper at distance 0?" | "OpenAlex files it under a welding topic. That false positive is why Task 2 reads the citing sentence." |
| "18 of 27 references — where are the other nine?" | "OpenAlex does not record them. They are counted as unresolved, not guessed. `C6` prints 67%." |
| "Is this your work or the API's?" | "The records are OpenAlex's. The model — citation as a node, the distance, the bands, the checks — is mine." |

## Fallback if the machine misbehaves

Everything is already generated and committed. If `python run.py` fails on stage,
just open `graph/graph.ttl`, `checks/report.md` and `results/*.csv` and walk the
same five steps — the numbers are identical, because the build is deterministic.
