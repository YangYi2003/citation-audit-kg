# Interface

This is a limited version. It runs one paper at a time, reads one ring of
references, and only does sentence-level work when someone has prepared the
sentences. The interface below is what it guarantees, and it is frozen: the
author does not authorise changes to it. That is not a formality. Every number
in the two task reports is produced by this exact contract, so changing the
contract silently invalidates the reports.

## Entry point

```
python run_all.py [--paper <OPENALEX_ID>] [--task 1|2|all] [--fetch]
```

| Flag | Meaning |
|---|---|
| `--paper` | OpenAlex work id, `W…`. Omit it to run the copy stored in `task1/` |
| `--task` | `1` builds and checks the graph, `2` reads sentences, `all` is the default |
| `--fetch` | download the snapshot before building; implied when no snapshot exists |

Exit code 0 means every step that ran succeeded. A failing check returns 1 and
stops the pipeline, which is deliberate: `C1`–`C5` failing means the graph is
wrong, and reporting on a wrong graph is worse than not reporting.

## What a paper folder holds

With `--paper X` the folder is `papers/X/`; without it, `task1/`.

| Path | Written by | Required |
|---|---|---|
| `data/snapshot/seed_<id>.json`, `refs_<id>.json` | `01_fetch.py` | yes |
| `data/external/bibliography_counts.json` | a person | no |
| `seeds.txt` | `run_all.py --paper`, or a person | yes |
| `eval/acts.csv` | a person | only for Task 2 |
| `graph/graph.ttl`, `nodes.csv`, `edges.csv`, `stats.json` | `02_graph.py` | generated |
| `checks/report.md`, `facts_sample.csv` | `03_checks.py` | generated |
| `results/q1..q3.csv`, `a3_typing.csv` | `04_query.py`, `05_a3.py` | generated |
| `out/typed_citations.csv`, `graph_task2.ttl`, `task2_metrics.csv` | Task 2 | generated |

Two files are supplied by a person rather than by the code, and both are
optional in the sense that the pipeline reports their absence instead of
inventing them:

- `bibliography_counts.json` holds the article's own reference count, keyed by
  work id. Without it `C6` prints "not annotated" and coverage is not computed.
- `eval/acts.csv` holds the citation sentences. Without it Task 2 is skipped with
  a message pointing at `task1/eval/annotation_guide.md`. The column contract is
  in that guide, and it is the same contract the scoring script reads.

## Adding a paper

```
python run_all.py --paper W2741809807 --fetch
```

That is the whole procedure. The run in `papers/W2741809807/` was produced
exactly this way: 40 works, 12 topics, 126 citation acts, 1995 triples, checks
`C1`–`C7` pass, and `C6` reports coverage as not annotated because nobody has
transcribed its reference count. Task 2 is skipped because nobody has prepared
its sentences.

Two things do not travel with a new paper. The sentence table and the reference
count are per-paper human input, and no code change makes them automatic. The
`EVIDENCE` map in `task2/build/10_type_and_resolve.py` is the same kind of input:
it holds the phrase that identifies each pointer for the RoboBallet run, and a
new paper needs its own.

## What the interface deliberately does not do

It does not resolve `[n]` against a bibliography. That needs an ordered
reference list, which OpenAlex does not store and Semantic Scholar would not
serve for this arXiv id. A paper whose sentences name the cited component will
resolve; one whose sentences only say "as shown in [7]" will not, and the run
reports it as unresolved rather than guessing.

It does not merge preprint and published records, does not follow two rings of
references, and does not fill the human gold column. Each of those is a decision
that changes what the numbers mean, so each is left to a person.
