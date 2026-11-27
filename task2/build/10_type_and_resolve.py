#!/usr/bin/env python3
"""Task 2, step 1: read the citing sentences, type the citation, resolve the pointer.

    python task2/build/10_type_and_resolve.py

Three outputs per act, kept apart on purpose:

  rule_type   what a deterministic rule set says. Reproducible, auditable, and
              wrong in ways that are visible in the code.
  llm_type    what the model said, taken from eval/acts.csv run 1.
  gold_type   what a person says. Empty until someone fills it in.

Pointer resolution is the part the bibliography would have made easy. It was not
retrievable (Semantic Scholar 403, OpenAlex carries no reference order, the
ar5iv fetch stops before the reference list), so each pointer is resolved from
what the sentence itself names. That is a weaker signal and it is recorded as
such: every resolution carries the phrase it was based on.
"""
import csv
import pathlib
import sys as _sys
_sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "core"))
import paths as P
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
TASK1 = P.KG / "task1"
sys.path.insert(0, str(TASK1))

import cite  # noqa: E402
from rdflib import Graph, Namespace  # noqa: E402

MAP = Namespace("https://example.org/mapeg/")
OUT = P.out_dir()

# Methods and tools the sentences name, matched against corpus titles.
EVIDENCE = {
    "A01": ("welding", "Multi-robot spot-welding"),
    "A02": ("assembly", None),
    "A03": ("painting", None),
    "A04": ("construction", "Long-Horizon Multi-Robot Rearrangement"),
    "A05": ("object manipulation", None),
    "A06": ("rapidly exploring random trees", "Rapidly-Exploring Random Trees"),
    "A07": ("rapidly exploring random trees", "Rapidly-Exploring Random Trees"),
    "A08": ("runtime scales exponentially", "complexity of kinodynamic planning"),
    "A09": ("2 or fewer robots", "Closed-Chain Manipulation"),
    "A10": ("PSPACE", "PSPACE-Complete"),
    "A11": ("PSPACE", "PSPACE-Complete"),
    "A12": ("breaking the problem down", None),
    "A13": ("design by hand", "Multi-robot spot-welding"),
    "A14": ("RRT-Connect", "RRT-connect"),
    "A15": ("graph attention", "Graph Attention Networks"),
    "A16": ("graph neural network", None),
    "A17": ("TD3", None),
    "A18": ("6D representation of the rotation", "Continuity of Rotation Representations"),
    "A19": ("Hindsight experience replay", None),
    "A20": ("Polyak averaging", None),
}

USE = re.compile(r"\bwe (use[ds]?|train(?:ed)? (?:with|using)?|apply|encode[ds]?|adopt)\b", re.I)
PROP = re.compile(r"\bis\b[^.]{0,40}(complete|intractable|exponential|only suitable)|"
                  r"scales (exponentially|polynomially)|takes? (hundreds|thousands)", re.I)
LIST = re.compile(r"\b(such as|e\.g\.|including)\b", re.I)


def rule_type(sentence, anchor_pos):
    """The deterministic baseline. Rules applied in the order of annotation_guide.md."""
    if USE.search(sentence):
        return "usesMethodIn"
    if PROP.search(sentence):
        return "citesAsAuthority"
    if LIST.search(sentence):
        return "citesForInformation"
    return "citesForInformation"


def resolve(act, corpus):
    evidence, target = EVIDENCE.get(act, ("", None))
    if target:
        hit = [w for w in corpus if target.lower() in corpus[w].lower()]
        if len(hit) == 1:
            return evidence, "resolved", hit[0]
        if len(hit) > 1:
            return evidence, "ambiguous", ""
    if evidence:
        return evidence, "outside corpus", ""
    return "", "unresolved", ""


def main():
    acts = list(csv.DictReader((P.eval_dir() / "acts.csv").open(encoding="utf-8")))
    g = Graph()
    g.parse(str(P.graph_ttl()), format="turtle")
    corpus = {str(r[0]): str(r[1]) for r in g.query(
        "SELECT ?w ?l WHERE { ?w a mapeg:Work ; skos:prefLabel ?l }")}

    OUT.mkdir(exist_ok=True)
    rows = []
    for a in acts:
        rt = rule_type(a["sentence"], a["anchor"])
        ev, status, wid = resolve(a["act_id"], corpus)
        rows.append(dict(act_id=a["act_id"], anchor=a["anchor"],
                         rule_type=rt, llm_type=a["llm_type_run1"],
                         gold_type=a["gold_type"], agree_rule_llm=str(rt == a["llm_type_run1"]).lower(),
                         evidence=ev, resolution=status, work=wid))

    with (OUT / "typed_citations.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # extend the Task 1 graph: the citation node now carries a real CiTO type
    g2 = Graph()
    g2.parse(str(P.graph_ttl()))
    for r in rows:
        if r["work"]:
            q = ("SELECT ?c WHERE { ?c cito:hasCitedEntity <%s> ; cito:hasCitingEntity ?s . }"
                 % r["work"])
            for (c,) in g2.query(q):
                from rdflib import Literal, URIRef
                from cite import CITO
                g2.add((URIRef(str(c)), MAP.citationFunction, Literal(r["llm_type"])))
                g2.add((URIRef(str(c)), MAP.functionSource, Literal("sentence " + r["act_id"])))
    g2.serialize(destination=str(OUT / "graph_task2.ttl"), format="turtle")

    from collections import Counter
    print("acts            : %d" % len(rows))
    print("rule vs llm     : %d agree (%.0f%%)"
          % (sum(r["agree_rule_llm"] == "true" for r in rows),
             100.0 * sum(r["agree_rule_llm"] == "true" for r in rows) / len(rows)))
    for key in ("rule_type", "llm_type"):
        print("%-16s: %s" % (key, dict(Counter(r[key] for r in rows))))
    print("resolution      : %s" % dict(Counter(r["resolution"] for r in rows)))
    print("wrote out/typed_citations.csv (%d rows) and out/graph_task2.ttl" % len(rows))


if __name__ == "__main__":
    main()
