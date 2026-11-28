#!/usr/bin/env python3
"""Build the held-out evaluation sample and score everything on it.

    python task2/build/12_holdout.py --from <cached-article-text>

Facts about this sample that must be stated with the numbers:

  * it is nine acts, not the twenty the plan promised. The cached article text
    stops inside the methods section, so only nine citation acts exist that were
    never touched while the rules and the resolver were being written.
  * the reference labels were written by the model that produced the run, recorded in
    marked unsigned. The task sheet requires a person to check them; until that
    happens the figures are provisional and are labelled so.

Nothing in this file tunes anything. It reads the sample, applies the resolver
and the rule set exactly as they stand, and reports what comes out.
"""
import argparse
import csv
import pathlib
import re
import sys
from collections import Counter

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
LINK = re.compile(r"\\?\[\[?(\d+)\]?\]?\(([^)\s\"]+)[^)]*\)")

# The nine acts, keyed by anchor. GOLD_TYPE is a reading of the sentence;
# GOLD_WORK is the corpus node the anchor points at, or "" when the work is not
# in the graph. Both are provisional until a person signs them.
SAMPLE = {
    "11": ("Finding an allocation of tasks to robots that minimizes the total execution "
           "time is conceptually similar to a multi-container variant of the classical "
           "knapsack problem[11], except we do not know the marginal cost of allocating "
           "an additional task to a robot without solving the entire planning problem.",
           "citesForInformation", ""),
    "12": ("As a result of the high asymptotic complexity of each of the sub-problems, it "
           "has not been computationally feasible to combine existing algorithms with "
           "completeness guarantees to jointly solve high-density multi-robot planning "
           "on real world problem sizes, due to their exponential scaling[12].",
           "citesAsAuthority", ""),
    "13": ("However, this approach sacrifices potential solution optimality for "
           "computational feasibility, and still does not scale to environment "
           "complexities of real world applications, as the current state of the art "
           "reported scalability to only five robots and 10 tasks[13].",
           "citesAsAuthority", ""),
    "14": ("GNNs use weight sharing to allow for scaling the graph size without scaling "
           "the model complexity, similarly to how convolutional neural networks "
           "(CNN)[14] have fixed kernel sizes independent of image sizes.",
           "citesForInformation", ""),
    "16": ("In this experiment, we trained the model on fully randomized environments as "
           "described above, and used the Google Vizier[16] black-box optimizer to find "
           "the best placement of robots to achieve the shortest execution time.",
           "usesMethodIn", "https://openalex.org/W2732547613"),
    "17": ("We used the Google Vizier black-box optimizer with a modified Gaussian process "
           "bandit algorithm[17] to find the best placement of robots.",
           "usesMethodIn", ""),
    "21": ("The approximate convex decomposition is performed using the V-HACD "
           "library[21].",
           "usesMethodIn", ""),
    "22": ("The oriented bounding box search uses our implementation of the algorithm "
           "described in [22], which consists of a combination of genetic and "
           "Nelder-Mead algorithms to efficiently find the best rotation for minimum "
           "volume bounding boxes.",
           "usesMethodIn", "https://openalex.org/W1968027100"),
    "23": ("A combination of genetic and Nelder-Mead[23] algorithms efficiently finds the "
           "best rotation for minimum volume bounding boxes through unconstrained "
           "optimization on the 3D rotation group SO(3).",
           "usesMethodIn", "https://openalex.org/W2075299521"),
}

USE = re.compile(r"\bwe (use[ds]?|train(?:ed)? (?:with|using)?|apply|encode[ds]?|adopt)\b", re.I)
PROP = re.compile(r"\bis\b[^.]{0,40}(complete|intractable|exponential|only suitable)|"
                  r"scales (exponentially|polynomially)|takes? (hundreds|thousands)", re.I)
LIST = re.compile(r"\b(such as|e\.g\.|including|similarly to)\b", re.I)


def rule_type(s):
    if USE.search(s):
        return "usesMethodIn"
    if PROP.search(s):
        return "citesAsAuthority"
    if LIST.search(s):
        return "citesForInformation"
    return "citesForInformation"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="write eval/acts_holdout.csv")
    a = ap.parse_args()

    g = Graph()
    g.parse(str(P.graph_ttl()), format="turtle")
    corpus = {str(w): str(l) for w, l in
              g.query("SELECT ?w ?l WHERE { ?w a mapeg:Work ; skos:prefLabel ?l }")}
    gaz = Gazetteer(corpus)

    rows = []
    for anchor, (sentence, gold_type, gold_work) in SAMPLE.items():
        res = gaz.resolve(sentence)
        rt = rule_type(sentence)
        rows.append(dict(act_id="H" + anchor, anchor="[%s]" % anchor, sentence=sentence,
                         gold_type=gold_type, gold_work=gold_work,
                         rule_type=rt, resolver_status=res["status"],
                         resolver_work=res["work"], resolver_score=res["score"],
                         resolver_evidence=res["evidence"],
                         type_ok=str(rt == gold_type).lower(),
                         match_ok=str((res["work"] or "") == gold_work).lower()
                         if res["status"] == "resolved" else str(gold_work == "").lower()))

    if a.write:
        dest = P.eval_dir() / "acts_holdout.csv"
        # a human signature must survive regenerating the file
        keep = {}
        if dest.exists():
            for r in csv.DictReader(dest.open(encoding="utf-8")):
                keep[r["act_id"]] = {k: r.get(k, "") for k in ("annotator", "date", "signed")}
        for r in rows:
            r.update(keep.get(r["act_id"], {"annotator": "", "date": "", "signed": ""}))
        with dest.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print("wrote %s (%d acts)" % (dest, len(rows)))

    n = len(rows)
    print("\nheld-out sample: %d acts" % n)
    print("%-4s %-22s %-22s %-13s %s" % ("act", "gold", "rule", "resolver", "evidence"))
    print("-" * 100)
    for r in rows:
        print("%-4s %-22s %-22s %-13s %s" % (r["act_id"], r["gold_type"], r["rule_type"],
                                             r["resolver_status"], r["resolver_evidence"][:34]))

    ok_t = sum(1 for r in rows if r["type_ok"] == "true")
    print("\ntype extraction : %d/%d correct = %.0f%%" % (ok_t, n, 100.0 * ok_t / n))
    print("  per gold label:")
    for lab in sorted({r["gold_type"] for r in rows}):
        sub = [r for r in rows if r["gold_type"] == lab]
        tp = sum(1 for r in sub if r["rule_type"] == lab)
        print("    %-22s n=%-2d correct=%d" % (lab, len(sub), tp))

    res = Counter(r["resolver_status"] for r in rows)
    print("\nmatching       : %s" % dict(res))
    correct = sum(1 for r in rows if r["match_ok"] == "true")
    print("  correct matches: %d of %d checked, unresolved %d, ambiguous %d"
          % (correct, n, res.get("unresolved", 0), res.get("ambiguous", 0)))
    print("  definition: a match is correct when the resolved work equals the gold work;")
    print("  for an anchor whose work is outside the graph, unresolved is correct.")

    rejected = [r["act_id"] for r in rows if r["resolver_status"] == "unresolved"]
    print("\nrejected / left unresolved: %s" % (", ".join(rejected) if rejected else "none"))


if __name__ == "__main__":
    main()
