#!/usr/bin/env python3
"""Record the two LLM passes over eval/acts.csv.

    python eval/02_fill_runs.py

Run 1 is free judgement; run 2 applies the decision order in annotation_guide.md.
Both are this model's output from the sentence alone, recorded here so that the
exact labels used downstream can be inspected and argued with. They are NOT a
substitute for the human gold column - see eval/README.md.
"""
import csv
import pathlib

HERE = pathlib.Path(__file__).resolve().parent

# run 1: read the sentence, pick a label, no rules applied.
RUN1 = {
    "A01": "citesForInformation", "A02": "citesForInformation",
    "A03": "citesForInformation", "A04": "citesForInformation",
    "A05": "citesForInformation", "A06": "citesForInformation",
    "A07": "citesForInformation", "A08": "citesAsAuthority",
    "A09": "citesAsAuthority",   "A10": "citesAsAuthority",
    "A11": "citesAsAuthority",   "A12": "citesForInformation",
    "A13": "citesAsAuthority",   "A14": "usesMethodIn",
    "A15": "citesForInformation", "A16": "usesMethodIn",
    "A17": "usesMethodIn",       "A18": "usesMethodIn",
    "A19": "citesForInformation", "A20": "usesMethodIn",
}

# run 2: the decision order from annotation_guide.md, applied mechanically.
RUN2 = {
    "A01": "citesForInformation", "A02": "citesForInformation",
    "A03": "citesForInformation", "A04": "citesForInformation",
    "A05": "citesForInformation", "A06": "citesForInformation",
    "A07": "citesForInformation", "A08": "citesAsAuthority",
    "A09": "citesAsAuthority",   "A10": "citesAsAuthority",
    "A11": "citesAsAuthority",   "A12": "citesForInformation",
    "A13": "citesAsAuthority",   "A14": "usesMethodIn",
    "A15": "citesForInformation", "A16": "citesForInformation",
    "A17": "usesMethodIn",       "A18": "usesMethodIn",
    "A19": "citesForInformation", "A20": "citesForInformation",
}

NOTE = {
    "A16": "run1 reads the GNN as used; run2 sees no use verb -> default label",
    "A20": "run1 reads Polyak averaging as used; run2 sees no use verb -> default",
}


def main():
    p = HERE / "acts.csv"
    rows = list(csv.DictReader(p.open(encoding="utf-8")))
    for r in rows:
        r["llm_type_run1"] = RUN1[r["act_id"]]
        r["llm_type_run2"] = RUN2[r["act_id"]]
        r["note"] = NOTE.get(r["act_id"], r["note"])
    if "signed" not in rows[0]:
        for r in rows:
            r.setdefault("signed", "")
    cols = list(rows[0].keys())
    if "signed" not in cols:
        cols.append("signed")
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print("filled run1/run2 for %d acts -> %s" % (len(rows), p.name))


if __name__ == "__main__":
    main()
