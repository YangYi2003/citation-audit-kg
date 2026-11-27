#!/usr/bin/env python3
"""Task 2, step 2: what the extraction bought, and what it did not.

    python task2/build/11_measure.py

Reports four things:

  agreement   rule baseline vs model, with the confusion matrix. This is not
              accuracy - accuracy needs the human gold column.
  resolution  how many pointers landed on a Work node, and why the rest did not.
  gap         the nine references OpenAlex does not record, typed. This is the
              explanation of the 18-of-27 coverage figure in Task 1.
  before/after the seven zero-overlap references, untyped in Task 1 and typed now.
"""
import csv
import pathlib
import sys as _sys
_sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "core"))
import paths as P
import sys
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "task1"))

import cite  # noqa: E402
from rdflib import Graph, Namespace  # noqa: E402

MAP = Namespace("https://example.org/mapeg/")
OUT = P.out_dir()


def main():
    rows = list(csv.DictReader((OUT / "typed_citations.csv").open(encoding="utf-8")))
    n = len(rows)

    agree = sum(r["agree_rule_llm"] == "true" for r in rows)
    print("agreement  : %d/%d = %.0f%% between the rule baseline and the model"
          % (agree, n, 100.0 * agree / n))
    labels = sorted({r["rule_type"] for r in rows} | {r["llm_type"] for r in rows})
    print("             %-22s %-22s %s" % ("rule", "model", "acts"))
    for a in labels:
        for b in labels:
            c = sum(1 for r in rows if r["rule_type"] == a and r["llm_type"] == b)
            if c:
                print("             %-22s %-22s %d%s" % (a, b, c, "" if a == b else "   <- differs"))

    res = Counter(r["resolution"] for r in rows)
    print("\nresolution : %s" % dict(res))
    outside = [r for r in rows if r["resolution"] == "outside corpus"]
    print("             %d pointers name something the corpus does not hold:" % len(outside))
    for r in outside:
        print("               %s %s  %s" % (r["act_id"], r["anchor"], r["evidence"] or "(no phrase)"))

    print("\ngap        : %d of %d pointers fall outside the 18 recorded references."
          % (len(outside), n))
    print("             Task 1 reported 18 of 27 references recorded. The nine missing")
    print("             are not noise: they are the methods the paper runs on (TD3, HER,")
    print("             Polyak averaging). A structure-only graph cannot see them at all,")
    print("             because their sentences are where the method lives.")

    g = Graph()
    g.parse(str(OUT / "graph_task2.ttl"), format="turtle")
    typed = list(g.query("""
        SELECT ?title ?band ?fn ?src WHERE {
          ?c mapeg:citationFunction ?fn ; mapeg:band ?band ;
             cito:hasCitedEntity ?w ; mapeg:functionSource ?src .
          ?w skos:prefLabel ?title .
        } ORDER BY ?band"""))
    print("\nbefore/after: the zero-overlap references, now typed")
    zero = [t for t in typed if str(t[1]) == "borrowed"]
    print("             %d of the 7 borrowed references resolved to a node" % len(zero))
    for title, band, fn, src in zero:
        print("               %-46s %-22s %s" % (str(title)[:46], str(fn), str(src)))

    with (OUT / "task2_metrics.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["metric", "value", "note"])
        w.writerow(["acts", n, "citation acts annotated"])
        w.writerow(["rule_vs_model_agreement", "%.2f" % (agree / n), "not accuracy; gold column empty"])
        w.writerow(["resolved_to_work", res["resolved"], "pointer matched to a corpus node"])
        w.writerow(["outside_corpus", res["outside corpus"], "named in the sentence, absent from the graph"])
        w.writerow(["borrowed_refs_typed", len(zero), "of 7 zero-overlap references"])
    print("\nwritten: out/task2_metrics.csv")


if __name__ == "__main__":
    main()
