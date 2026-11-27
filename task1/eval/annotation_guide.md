# Annotation guide — citation function (A3's check)

The promised check: *"Hand-annotate 20 citation acts; report type agreement and
the confusions."* This file is the rule sheet that makes two annotators, or one
annotator twice, comparable.

## Unit of annotation

One **act** = one sentence + one reference number in it. "welding [1], assembly
[2]" is two acts; the type of the act is the type of *that* anchor.

The sentence is quoted whole (≤300 characters). Nothing outside the sentence is
consulted: not the abstract of the cited paper, not the section title. That is
deliberate — the claim under test is "the model can type a citation from its
sentence", so the sentence is the only input.

## Labels (CiTO subset, 5 + other)

| Label | Means | Signal in the sentence |
|---|---|---|
| `usesMethodIn` | the citing paper runs the cited method, tool, representation or algorithm | an explicit use: "we use", "we train with", "encoded using", "we apply" |
| `citesAsDataSource` | the cited work supplies data, measurements or a dataset | "dataset", "we collected", "measured in" |
| `citesAsAuthority` | the cited work is invoked to establish a fact, property or bound | a property claim attached to the anchor: "is PSPACE-Complete", "scales exponentially", "only suitable for", "takes thousands of hours" |
| `extends` | the citing paper builds on or modifies it | "we extend", "building on", "we adapt" |
| `citesForInformation` | background, motivation, an example, or a pointer to related work | enumerations ("such as … [n]"), "existing approaches", "may also", "as proposed in" |
| `other` | none of the above, and say why in `note` | — |

## Decision order (this is what makes a run reproducible)

Apply in order; the first rule that fires wins.

1. **Explicit use** — the anchored clause contains a use verb ("we use/used",
   "we train with", "encoded using", "we apply", "we run") → `usesMethodIn`.
2. **Property claim** — the anchored clause asserts something that can be true or
   false about the world ("is …-Complete", "scales …", "is only suitable for",
   "takes … hours") → `citesAsAuthority`.
3. **Enumeration** — the anchor sits inside a "such as / e.g. / including" list →
   `citesForInformation`.
4. Otherwise → `citesForInformation`, with `note` saying why.

Rule 4 is the default and it is a decision, not a residual: when a sentence
merely points at prior work, "information" is the correct CiTO type.

## Two runs, and why both are recorded

- `llm_type_run1` — free judgement: read the sentence, pick a label, no rules.
- `llm_type_run2` — the decision order above applied mechanically.

Run 2 exists to make the model's behaviour *auditable*: when the two disagree,
the disagreement is the finding (see `eval/README.md`).

## What a human must do

Fill `gold_type` for all 20 acts, put your name in `annotator`, the date, and
`yes` in the `signed` column. The task sheet is explicit that a person checks the
evaluation reference annotations; until then `eval/score.py` reports the metric
as **blocked**, not as a result.
