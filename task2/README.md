# Task 2 — what the sentences add to the graph

Task 1 could say how far two papers sit apart. It could not say what a citation
does. This step reads the twenty citing sentences, attaches a CiTO type to the
corresponding citation act, and measures how well that went.

```bash
cd task2
python build/10_type_and_resolve.py     # sentences -> type + pointer resolution
python build/11_measure.py              # agreement, resolution, before/after
python viz/figures.py                   # the figure
```

## Data

Twenty citation acts cut from the author's version of *RoboBallet* (arXiv
2509.05397, `ar5iv` rendering, fetched 2026-11-05), introduction and methods.
An act is one sentence plus one reference number, so a sentence that carries
five anchors counts as five acts. Sentences are stored at or under 300
characters in `../task1/eval/acts.csv`; the rest of the paper is not
redistributed.

The article's reference list was not obtainable. Semantic Scholar returns 403 for
this arXiv id, OpenAlex stores no reference order, and the ar5iv fetch stops
inside the methods section. Pointer resolution therefore rests on what the
sentence itself names, which is a weaker signal and is recorded as such: every
resolved act carries the phrase it was resolved from.

## What was done

Each act gets two independent labels. The **rule baseline** applies the decision
order in `../task1/eval/annotation_guide.md` with regular expressions, so it is
deterministic and its mistakes can be read in the source. The **model pass**
judges the sentence directly; the labels used are those recorded in
`../task1/eval/acts.csv` as `llm_type_run1`.

Pointers are then resolved against the Task 1 graph by matching the named
component to a work title. Three outcomes are kept apart: resolved to a node,
outside the corpus, and unresolved.

`10_type_and_resolve.py` writes the type onto the citation node in
`../task1/out/graph_task2.ttl` as `mapeg:citationFunction`, together with
`mapeg:functionSource`, so any type can be traced back to the sentence that
produced it.

## Results

The two passes agree on 16 of 20 acts, 80%. The four differences share one
pattern: a sentence names a component without a verb of use. "The trained policy
network is a graph neural network [19]" and "we also decoupled critic and policy
Polyak averaging [27]" both describe machinery; the model reads them as used,
the rule requires an explicit "we use" and falls back to background. Neither is
obviously wrong, which is the point of keeping the gold column empty.

The rule baseline labels 14 acts background, 4 authority and 2 used as method.
The model labels 10, 5 and 5.

Resolution is the more interesting number. Eleven of the twenty pointers land on a
work in the graph. Nine do not, and they are not a random nine: assembly,
painting, object manipulation, breaking the problem into sub-problems, hand
design, graph neural network, TD3, hindsight experience replay and Polyak
averaging. These are the methods the paper runs on. This is the same nine that
Task 1 reported missing when it counted 18 recorded references against 27 in the
article, and the sentences now say what they are. A graph built from structured
records cannot see them at all, because their content lives in prose.

Of the seven zero-overlap references from Task 1, three resolve and can therefore
be typed. The rotation representation is used (`usesMethodIn`, "encoded using a
6D representation"). Graph attention is background (`citesForInformation`, "may
also improve training"). The spot-welding paper, the one the taxonomy misfiled, is
background too. None of the three is claimed as authority. That is the answer to
A3, and its scope is three of seven, not seven of seven.

![two passes and the typed borrowed references](viz/figures/fig4_task2.png)

## The held-out evaluation

Nine acts that were never touched while the rules were written, scored in
out/evaluation.md: baseline 5 of 9, the narrowed-window change 4 of 9, matching
3 of 9 correct with one refusal and one ambiguity. The change made it worse, and
that is what the file says. Nine is the whole held-out set, because the cached
article text stops inside the methods section; one act moves the figure by 11
points.

## What the numbers do and do not support

`python ../task1/eval/score.py` still reports the human reference as blocked: no
gold labels exist yet, so no accuracy is reported. The 80% above is agreement
between two automatic passes, which measures stability, not correctness. At
twenty acts the confidence interval around any accuracy estimate is roughly ±13
points wide, and even a perfect twenty would leave the lower bound at 84%. A
reliability claim needs about 35 perfect acts for a 90% lower bound, or 139 acts
for a ±5 point estimate.

The resolution step is a semantic match, not a bibliography lookup. It is right
about TD3, HER and Polyak averaging because the sentences name them; it would be
wrong about any pointer whose sentence names nothing identifiable, and four acts
are in exactly that position. Treat the eleven resolved pointers as a matched
subset and the nine others as an open list, not as a failure rate.

## How the LLM was used

The task sheet allows LLM use for planning, coding, extraction, matching, queries
and report editing, provided the tools and their roles are named. This is that
record.

Model: DeepSeek (`deepseek-flash`), through the DeepSeek Harness agent, on
2026-11-05 and 2026-11-06. Roles: writing the extraction and measurement code,
producing the two annotation passes over the twenty acts, and editing this
README. The two passes are stored row by row in `../task1/eval/acts.csv` and are
regenerated by `../task1/eval/02_fill_runs.py`; the decision order they were
tested against is in `../task1/eval/annotation_guide.md`.

Every graph fact comes from the OpenAlex snapshot in `../task1/data/snapshot/`,
and every citation type is tied to a sentence by `mapeg:functionSource`. No fact
in this repository rests on a model statement alone. The human gold column in
`../task1/eval/acts.csv` is empty and is meant to stay empty until a person fills
it.
