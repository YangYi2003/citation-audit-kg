#!/usr/bin/env python3
"""A3 - "Are the zero-overlap references typed as tools, or claimed as authority?"

    python build/05_a3.py

This script answers the *decidable* part and measures the part that is not.

What structure can see: for each zero-overlap reference, the work's research
field, its venue and its venue type. What structure cannot see: what the citing
sentence does with it (CiTO citesAsAuthority vs usesMethodIn). So the script:

  1. lists the zero-overlap references with their structured profile;
  2. makes the best guess those fields allow ("another field" -> tool-like);
  3. compares that guess with a hand assessment of the same 7 works and reports
     the agreement rate. The point is the rate, not the guess.

HAND_ASSESSED below is my own judgement, recorded here so the comparison can be
reproduced and argued with. It is not extracted text; Task 2 replaces it with a
CiTO annotation over 20 citation acts.

Writes results/a3_typing.csv.
"""
import csv
import pathlib
import sys as _sys
_sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "core"))
import paths as P
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import cite  # noqa: E402,F401
from rdflib import Graph, Namespace  # noqa: E402

MAP = Namespace("https://example.org/mapeg/")
SEED = P.seed()

# What each work actually is, decided by reading what it is about - not by the
# taxonomy. "tool" = machinery imported into a methods section;
# "peer" = a work from the same research area as the seed.
HAND_ASSESSED = {
    "Graph Attention Networks": "tool",
    "On the Continuity of Rotation Representations": "tool",
    "Google Vizier": "tool",
    "The Nelder-Mead Simplex Procedure": "tool",
    "On the Partition of Numbers": "tool",
    "Fast oriented bounding box optimization": "tool",
    "Multi-robot spot-welding cells": "peer",
}


def main():
    g = Graph()
    g.parse(str(P.graph_ttl()), format="turtle")
    seed_fields = {str(r[0]) for r in g.query(
        "SELECT ?f WHERE { <%s> mapeg:field ?f }" % SEED)}
    print("seed field(s): %s" % (", ".join(sorted(seed_fields)) or "(none)"))

    zero = list(g.query("""
        SELECT ?t ?y ?v ?vt ?f ?cb WHERE {
          ?c a cito:Citation ; cito:hasCitingEntity <%s> ; cito:hasCitedEntity ?w ;
             mapeg:topicOverlap ?ov .
          FILTER (?ov = 0)
          ?w skos:prefLabel ?t .
          OPTIONAL { ?w mapeg:year ?y } OPTIONAL { ?w mapeg:venue ?v }
          OPTIONAL { ?w mapeg:venueType ?vt } OPTIONAL { ?w mapeg:field ?f }
          OPTIONAL { ?w mapeg:citedBy ?cb }
        } ORDER BY DESC(?cb)""" % SEED))

    rows, agree = [], 0
    for t, y, v, vt, f, cb in zero:
        title = str(t)
        same_field = str(f) in seed_fields if f else None
        guess = "peer" if same_field else "tool"          # the field-based guess
        truth = next((v2 for k, v2 in HAND_ASSESSED.items() if title.startswith(k)), "?")
        ok = (guess == truth)
        agree += ok
        rows.append(dict(title=title, year=str(y or ""), field=str(f or ""),
                         venue=str(v or ""), venue_type=str(vt or ""),
                         cited_by=str(cb or 0),
                         field_based_guess=guess, hand_assessed=truth,
                         agrees="yes" if ok else "no"))

    dest = P.results_dir() / "a3_typing.csv"
    with dest.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print("\nzero-overlap references: %d\n" % len(rows))
    print("%-44s %-9s %-20s %-6s %-6s %-6s %s"
          % ("title", "field", "venue", "guess", "hand", "agree", ""))
    print("-" * 118)
    for r in rows:
        print("%-44s %-9s %-20s %-6s %-6s %-6s"
              % (r["title"][:44], r["field"][:9], r["venue"][:20],
                 r["field_based_guess"], r["hand_assessed"], r["agrees"]))

    print("\nfield-based guess vs hand assessment: %d/%d correct (%.0f%%)"
          % (agree, len(rows), 100.0 * agree / len(rows)))
    print("'claimed as authority': 0 measurable from structure - it needs the citing")
    print("sentence, i.e. Task 2. That is the finding, not a gap in the build.")
    print("\nwritten: results/a3_typing.csv")


if __name__ == "__main__":
    main()
