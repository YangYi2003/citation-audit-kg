# What was asked of the model, and what came back

The task sheet asks for the tools and models by name, their roles, versions, run
dates, settings and example prompts, plus the exact outputs kept so the graph can
be rebuilt without calling a model again. This file is that record.

## Model and roles

**DeepSeek (`deepseek-flash`), through the DeepSeek Harness agent, 5–6 November
2026.** Four roles, kept apart because they carry different risk:

| Role | Where it shows | What it produced |
|---|---|---|
| writing the code | `task1/build/`, `task2/build/` | the pipeline itself |
| two annotation passes over 20 citation acts | `eval/acts.csv`, columns `llm_type_run1`, `llm_type_run2` | the labels compared in `eval/score.py` |
| drafting prose | the READMEs, `QUALITY.md` | explanatory text only |
| reading nine new acts while building the held-out sample | `eval/acts_holdout.csv` | reference labels, unsigned |

The fourth role is the one to read carefully. Those labels are the model's, not a
person's, and the file marks them unsigned. They are the reference for
`task2/build/13_evaluate.py`, so the evaluation is provisional until someone
checks the nine rows by hand.

## Settings

- Temperature, system prompt and other sampling settings were not exposed to the
  agent and are therefore not recorded. What is recorded is the thing that
  matters for reproducibility: the exact labels, row by row, in the two CSVs.
- `rdflib 7.6.0`, Python 3.14, Windows 11. No model call happens inside the
  pipeline; the snapshot in `task1/data/snapshot/` is the input.

## The two prompts, as they were applied

Neither run is a chat prompt in the usual sense. Both are rules applied to a
sentence, and the rules are the prompt.

**Run 1, free judgement.** Instruction given to the model: *read the sentence,
choose one label from the five, explain nothing.* No decision order, no examples.

**Run 2, constrained.** Instruction: *apply this order, first match wins* — a use
verb (`we use`, `we train with`, `encoded using`) gives `usesMethodIn`; an
asserted property (`is …-Complete`, `scales exponentially`, `only suitable for`)
gives `citesAsAuthority`; membership of an enumeration (`such as`, `including`)
gives `citesForInformation`; otherwise `citesForInformation`.

The order is written out in `eval/annotation_guide.md`. `eval/02_fill_runs.py`
holds both runs as data, so either can be replayed without a model.

## Checking the model's output

Three checks, in increasing strength:

1. **Agreement between the two passes** (`eval/score.py`). 18 of 20, kappa 0.83.
   Both disagreements are the same case: a component named without a use verb.
2. **Agreement between the rules and the model** (`task2/out/task2_metrics.csv`).
   16 of 20, and the four differences are that same case again — two automatic
   methods failing in the same place is a statement about the task, not about
   either method.
3. **Held-out accuracy** (`task2/out/evaluation.md`). Nine acts never used while
   the rules were being written: baseline 5 of 9, the narrowed-window change 4 of
   9, matching 3 of 9. Small, and reported as small.

A person still has to sign the reference labels. Nothing in this repository
treats a model statement as a source of fact: every work node is an OpenAlex id,
every computed value carries its derivation, and every citation type carries the
sentence it came from.
