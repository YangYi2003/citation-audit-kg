# Task 1 — initial knowledge graph (citation audit)

A knowledge graph built **only from structured records**: OpenAlex works, their
topics, and the citation acts between them. Each citation becomes a node, so a
distance computed on purpose (`topicOverlap`) and the band it implies can be
attached to the act itself instead of to a paper.

Nothing in this repository reads a sentence. Text, CiTO typing from the citing
sentence, and the evaluation are Task 2.

## Quickstart

```bash
python run.py            # build -> check -> query   (~0.1 s, no network)
python run.py --fetch    # same, but refresh the snapshot from OpenAlex first
python run.py --clean    # delete generated files
```

`python run.py` prints a four-line summary and ends with `READY`. There is no
database to start and no GPU involved; the only dependency is `rdflib`.

## What you get

| File | What it is |
|---|---|
| `graph/graph.ttl` | **the saved graph** — 626 triples, the deliverable |
| `graph/nodes.csv`, `graph/edges.csv` | the same graph as flat tables, for a quick look |
| `graph/stats.json` | counts + the graph hash (used by the idempotence check) |
| `checks/report.md` | the seven checks, their verdict and their evidence |
| `checks/facts_sample.csv` | 19 facts to confirm by hand against the source |
| `results/q1..q3.csv` | saved results of the three queries |
| `queries/*.rq` | the queries themselves — runnable, no code required |

## How it works

1. **fetch** (`build/01_fetch.py`) — OpenAlex works for every seed in `seeds.txt`
   plus its reference ring; written to `data/snapshot/`. Offline-first: an
   existing snapshot is reused, so the rest of the pipeline needs no network.
2. **build** (`build/02_graph.py`) — snapshot → RDF. One node per work, one node
   per topic, and **one node per citation act**, reified with CiTO
   (`cito:hasCitingEntity`, `cito:hasCitedEntity`), carrying the computed
   `topicOverlap` and `band`.
3. **check** (`build/03_checks.py`) — uniqueness, required properties, endpoint
   types, self-citation, idempotent re-import, reference coverage against the
   article's own list, and the manual sample.
4. **query** (`build/04_query.py`) — runs every `.rq` file and saves the result
   tables.

## Requirements

- Python 3.10+ (developed on 3.14), no GPU, no database, no services.
- `rdflib`, installed from `requirements.txt`.
- Network only for `--fetch`. Everything else runs offline.

## Rebuild from scratch

```bash
python run.py --clean
python run.py                 # offline, from data/snapshot/
# or, to re-download the source records first:
python run.py --clean && python run.py --fetch
```

The rebuild is byte-identical: `C5` rebuilds the graph and compares the SHA-1,
and the check fails if the two differ.

## Data, provenance, licensing

- Source: **OpenAlex** (`api.openalex.org`), CC0 metadata. Snapshot files in
  `data/snapshot/` are stored verbatim, with the fetch date recorded in
  `data/snapshot/README.txt`.
- The one external number we did not fetch — the article's reference count
  (27) — lives in `data/external/bibliography_counts.json` with its own note.
- No PDF, no full text, no abstract text is redistributed here. Task 2 will add
  quoted spans (≤300 characters) with character offsets.

## Known limitations (stated, not hidden)

- **One seed, one ring.** `seeds.txt` holds one work; adding more seeds and
  running `--fetch` grows the corpus. The pipeline does not assume a single seed.
- **Ring-1 only.** 479 references point outside the corpus and are counted, not
  followed. Two rings would multiply the fetch, not the method.
- **9 references are missing** from OpenAlex: the article numbers 27, the API
  records 18 (67%). They are reported as a counted gap; their identities are
  deliberately *not* guessed. `C6` prints the number.
- **Band thresholds are a design choice** (`core ≥ 0.40`, `borrowed = 0`), not a
  measured natural boundary. They are recorded in every citation node's
  `mapeg:derivation` so a reviewer can change one number and rebuild.
- **`topicOverlap` is a proxy.** It compares OpenAlex topic scores, and the
  worked example already contains a false positive (a robotics paper filed under
  a welding topic). Task 2 corrects for it by reading the citing sentence.

## Not here yet (Task 2)

Extraction from the citing sentences, CiTO typing read from the text, the
support check against the cited abstract, the human-checked evaluation sample,
and the baseline/change comparison.
