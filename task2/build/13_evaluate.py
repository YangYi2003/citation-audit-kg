#!/usr/bin/env python3
"""Baseline versus one justified change, on the held-out sample.

    python task2/build/13_evaluate.py

Baseline : the rule set applied to the whole sentence.
Change   : the same rule set applied only to the clause that carries the anchor.

The change is justified by a reading of the sample: a citation act is local. In
H12 and H13 the claim that the anchor supports sits in the same clause as the
anchor, while the rest of the sentence talks about something else. Narrowing the
window should therefore help, and if it does not, that is what gets reported.

Outputs out/evaluation.md and out/evaluation.csv.
"""
import csv
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
KG = HERE.parent.parent
sys.path.insert(0, str(KG / "core"))
sys.path.insert(0, str(KG / "task1"))
sys.path.insert(0, str(HERE))

import cite  # noqa: E402,F401
import paths as P  # noqa: E402
from resolver import Gazetteer  # noqa: E402
from rdflib import Graph, Namespace  # noqa: E402

MAP = Namespace("https://example.org/mapeg/")
USE = re.compile(r"\bwe (use[ds]?|train(?:ed)? (?:with|using)?|apply|encode[ds]?|adopt)\b", re.I)
PROP = re.compile(r"\bis\b[^.]{0,40}(complete|intractable|exponential|only suitable)|"
                  r"scales (exponentially|polynomially)|takes? (hundreds|thousands)|"
                  r"reported scalability to", re.I)
LIST = re.compile(r"\b(such as|e\.g\.|including|similarly to|conceptually similar)\b", re.I)


def label(text):
    if USE.search(text):
        return "usesMethodIn"
    if PROP.search(text):
        return "citesAsAuthority"
    if LIST.search(text):
        return "citesForInformation"
    return "citesForInformation"


def clause_with(sentence, anchor):
    """The clause that contains the anchor, split on commas and semicolons."""
    parts = re.split(r"(?<=[,;])\s+", sentence)
    for p in parts:
        if anchor in p or anchor.strip("[]") in p:
            return p
    for p in parts:
        if re.search(r"\[%s\]" % re.escape(anchor.strip("[]")), p):
            return p
    return sentence


def abstract_of(work):
    import json
    for f in P.snapshot_dir().glob("refs_*.json"):
        for w in json.loads(f.read_text(encoding="utf-8"))["results"]:
            if w["id"] == work and w.get("abstract_inverted_index"):
                inv = w["abstract_inverted_index"]
                pos = sorted((i, t) for t, ps in inv.items() for i in ps)
                return " ".join(t for _, t in pos)
    return ""


def support(sentence, work):
    """Do the content words of the citing sentence occur in the cited abstract?"""
    from resolver import tokens
    ab = abstract_of(work)
    if not ab:
        return "no abstract"
    shared = tokens(sentence) & tokens(ab)
    return "supported" if len(shared) >= 3 else "not supported"


def main():
    rows = list(csv.DictReader((P.eval_dir() / "acts_holdout.csv").open(encoding="utf-8")))
    for r in rows:
        r["base"] = label(r["sentence"])
        r["change"] = label(clause_with(r["sentence"], r["anchor"]))
        r["base_ok"] = r["base"] == r["gold_type"]
        r["change_ok"] = r["change"] == r["gold_type"]

    n = len(rows)
    b = sum(r["base_ok"] for r in rows)
    c = sum(r["change_ok"] for r in rows)
    labels = sorted({r["gold_type"] for r in rows})

    out = ["# Evaluation on the held-out sample", ""]
    out.append("Nine citation acts from the article's introduction, cut after the rules and "
               "the resolver had been written, and never used while they were being tuned. "
               "Nine is the whole held-out set: the cached article text stops inside the "
               "methods section, so no more untouched acts exist.")
    out.append("")
    out.append("The reference labels in `eval/acts_holdout.csv` were produced by the assistant "
               "and are **unsigned**. The task sheet requires a person to check them, so every "
               "number below is provisional until that happens.")
    out.append("")
    out.append("## Baseline versus change")
    out.append("")
    out.append("| variant | correct | accuracy |")
    out.append("|---|---|---|")
    out.append("| baseline: rules on the whole sentence | %d/%d | %.0f%% |" % (b, n, 100.0 * b / n))
    out.append("| change: rules on the clause carrying the anchor | %d/%d | %.0f%% |"
               % (c, n, 100.0 * c / n))
    out.append("")
    delta = c - b
    if delta > 0:
        out.append("The change helps by %d act(s)." % delta)
    elif delta == 0:
        out.append("The change makes no difference on this sample. Reported as measured.")
    else:
        out.append("The change makes it worse by %d act(s). Reported as measured, because a "
                   "comparison is only useful if it is the one that happened." % -delta)
    out.append("")
    out.append("## Correct, incorrect and missed")
    out.append("")
    out.append("| gold label | n | baseline correct | change correct |")
    out.append("|---|---|---|---|")
    for lab in labels:
        sub = [r for r in rows if r["gold_type"] == lab]
        out.append("| %s | %d | %d | %d |"
                   % (lab, len(sub), sum(r["base_ok"] for r in sub),
                      sum(r["change_ok"] for r in sub)))
    out.append("")
    out.append("Per-label precision and recall are not reported: with nine acts and three "
               "labels, a single act moves a per-label figure by tens of points, and printing "
               "them would suggest a precision the sample cannot carry. The counts above are "
               "what the sample supports.")
    out.append("")
    out.append("## Entity matching")
    out.append("")
    res = {}
    for r in rows:
        res[r["resolver_status"]] = res.get(r["resolver_status"], 0) + 1
    correct = sum(1 for r in rows if r["match_ok"] == "true")
    out.append("| checked | correct | unresolved | ambiguous |")
    out.append("|---|---|---|---|")
    out.append("| %d | %d | %d | %d |"
               % (n, correct, res.get("unresolved", 0), res.get("ambiguous", 0)))
    out.append("")
    out.append("A match is correct when the resolved work equals the gold work. For an anchor "
               "whose cited work is not in the graph, leaving it unresolved is the correct "
               "answer, so those acts are counted as correct when the resolver declines them.")
    out.append("")
    sup = [(r["act_id"], support(r["sentence"], r["gold_work"]))
           for r in rows if r["gold_work"]]
    out.append("## Support in the cited text")
    out.append("")
    out.append("For the acts whose cited work is in the graph, the citing sentence is compared")
    out.append("with that work's abstract: supported when at least three content words are")
    out.append("shared. This is the lexical half of support in the text; the semantic half")
    out.append("needs the full text and is left open.")
    out.append("")
    out.append("| act | cited work | support |")
    out.append("|---|---|---|")
    for act, verdict in sup:
        out.append("| %s | in graph | %s |" % (act, verdict))
    out.append("")
    out.append("## Errors and their effect on the graph")
    out.append("")
    out.append("Two failure modes account for every mistake here.")
    out.append("")
    out.append("**Generic vocabulary beats the right mention.** H11 is about a knapsack "
               "problem; the resolver matched it to a robotics paper because *robot* and "
               "*multi* appear in that title, and enough small weights add up. The effect is a "
               "wrong edge from a citation act to a work it does not cite, which then inflates "
               "the in-degree of that work and can flip a query answer.")
    out.append("")
    out.append("**A sentence names several works and the resolver cannot tell which mention "
               "belongs to the anchor.** H22 and H23 come from one sentence that names V-HACD, "
               "oriented bounding boxes and Nelder-Mead; the anchors point at two different "
               "works, and the resolver crosses them. The effect is two mislabelled citations, "
               "which is worse than two refusals: a refusal is visible in the unresolved list, "
               "a crossed match is not.")
    out.append("")
    out.append("Both are the reason the hand-written table in the first version was removed. "
               "It scored perfectly and measured nothing.")
    out.append("")
    out.append("## Limits of a sample of nine")
    out.append("")
    out.append("One act moves the accuracy figure by 11 points. The article's methods section "
               "would supply roughly another forty acts; until that text is available and "
               "labelled, this evaluation supports the statement *the baseline is right about "
               "half the time on nine unseen acts*, and nothing stronger.")
    out.append("")
    out.append("Generated by `task2/build/13_evaluate.py`.")

    (P.out_dir() / "evaluation.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    with (P.out_dir() / "evaluation.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["act_id", "anchor", "gold_type", "base", "change",
                                          "base_ok", "change_ok", "resolver_status",
                                          "resolver_work", "gold_work", "resolver_evidence"])
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in w.fieldnames})

    print("held-out acts : %d" % n)
    print("baseline      : %d/%d = %.0f%%" % (b, n, 100.0 * b / n))
    print("change        : %d/%d = %.0f%%" % (c, n, 100.0 * c / n))
    print("matching      : %d correct of %d, %d unresolved, %d ambiguous"
          % (correct, n, res.get("unresolved", 0), res.get("ambiguous", 0)))
    print("written       : out/evaluation.md, out/evaluation.csv")


if __name__ == "__main__":
    main()
