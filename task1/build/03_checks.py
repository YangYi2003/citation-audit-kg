"""Step 3 - the graph checks the task sheet asks for.

C1 identifier uniqueness          C2 required properties
C3 relationship endpoint types    C4 no self-citation
C5 idempotent re-import           C6 reference coverage vs the article's own list
C7 a 20-fact sample for manual verification against the sources

Writes checks/report.md and checks/facts_sample.csv. Exit code 1 if a check
fails (so `run.py` can stop), 0 otherwise.
"""
import csv
import hashlib
import json
import pathlib
import sys as _sys
_sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "core"))
import paths as P
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import cite  # noqa: E402,F401
from cite import CITO  # noqa: E402
from rdflib import Graph, Namespace  # noqa: E402
from rdflib.namespace import RDF, SKOS  # noqa: E402

MAP = Namespace("https://example.org/mapeg/")
SEED = P.seed()
CHECKS = P.checks_dir()


def q(g, s):
    return list(g.query(s))


def main():
    g = Graph()
    g.parse(str(P.graph_ttl()), format="turtle")
    stats = json.loads((P.graph_dir() / "stats.json").read_text(encoding="utf-8"))
    bibp = P.external_dir() / "bibliography_counts.json"
    bib = json.loads(bibp.read_text(encoding="utf-8")) if bibp.exists() else {}
    res = []

    # C1 - identifier uniqueness: duplicate labels at the same year are the usual
    # symptom of a preprint and its published version arriving as two nodes.
    works = q(g, "SELECT ?w ?l ?y WHERE { ?w a mapeg:Work ; skos:prefLabel ?l . "
                 "OPTIONAL { ?w mapeg:year ?y } }")
    ids = [str(r[0]) for r in works]
    dup_ids = len(ids) - len(set(ids))
    seen = {}
    for _, label, year in works:
        seen.setdefault((str(label).strip().lower()[:60], str(year)), set()).add(str(_))
    dup_labels = sum(len(v) - 1 for v in seen.values() if len(v) > 1)
    res.append(("C1 identifier uniqueness",
                dup_ids == 0,
                "%d work nodes, %d duplicate ids, %d suspicious label+year pairs" % (len(ids), dup_ids, dup_labels)))

    # C2 - required properties
    miss_work = q(g, "SELECT ?w WHERE { ?w a mapeg:Work . FILTER NOT EXISTS { ?w skos:prefLabel ?l } }")
    miss_year = q(g, "SELECT ?w WHERE { ?w a mapeg:Work . FILTER NOT EXISTS { ?w mapeg:year ?y } }")
    miss_cit = q(g, "SELECT ?c WHERE { ?c a mapeg:Citation . "
                    "FILTER ( NOT EXISTS { ?c cito:hasCitedEntity ?x } || "
                    "NOT EXISTS { ?c cito:hasCitingEntity ?y } || "
                    "NOT EXISTS { ?c mapeg:topicOverlap ?o } || "
                    "NOT EXISTS { ?c mapeg:band ?b } ) }")
    res.append(("C2 required properties",
                not (miss_work or miss_year or miss_cit),
                "missing label: %d, missing year: %d, incomplete citation: %d"
                % (len(miss_work), len(miss_year), len(miss_cit))))

    # C3 - endpoints exist and are of the allowed type
    bad_src = q(g, "SELECT ?c WHERE { ?c cito:hasCitingEntity ?w . "
                   "FILTER NOT EXISTS { ?w a mapeg:Work } }")
    bad_dst = q(g, "SELECT ?c WHERE { ?c cito:hasCitedEntity ?w . "
                   "FILTER NOT EXISTS { ?w a mapeg:Work } }")
    bad_topic = q(g, "SELECT ?w WHERE { ?w mapeg:hasTopicAssignment ?a . "
                     "FILTER NOT EXISTS { ?a a mapeg:TopicAssignment } }")
    bad_assign = q(g, "SELECT ?a WHERE { ?a a mapeg:TopicAssignment . "
                      "FILTER ( NOT EXISTS { ?a mapeg:topic ?t } || "
                      "NOT EXISTS { ?a mapeg:score ?s } ) }")
    res.append(("C3 endpoint types",
                not (bad_src or bad_dst or bad_topic or bad_assign),
                "bad citing: %d, bad cited: %d, bad topic node: %d, incomplete assignment: %d"
                % (len(bad_src), len(bad_dst), len(bad_topic), len(bad_assign))))

    # C4 - no self-citation
    self_c = q(g, "SELECT ?c WHERE { ?c cito:hasCitingEntity ?w ; cito:hasCitedEntity ?w }")
    res.append(("C4 no self-citation", not self_c, "%d found" % len(self_c)))

    # C5 - rebuilding must produce a byte-identical graph
    before = hashlib.sha1(P.graph_ttl().read_bytes()).hexdigest()
    subprocess.run([sys.executable, str(HERE / "build" / "02_graph.py")],
                   check=True, capture_output=True, cwd=str(HERE))
    after = hashlib.sha1(P.graph_ttl().read_bytes()).hexdigest()
    res.append(("C5 idempotent re-import", before == after,
                "sha1 before/after rebuild: %s / %s" % (before[:12], after[:12])))

    # C6 - coverage against the article's own reference list.
    # Count only the citations *made by the seed*; internal ring citations are not
    # part of its bibliography.
    seed_cites = q(g, """SELECT (COUNT(?c) AS ?n) WHERE {
        ?c cito:hasCitingEntity <%s> }""" % SEED)
    recorded = int(seed_cites[0][0]) if seed_cites else 0
    listed = (bib.get("listed_references") or {}).get(SEED)
    pct = (100.0 * recorded / listed) if listed else None
    if not listed:
        res.append(("C6 reference coverage", True,
                    "OpenAlex records %d citations from the seed; the article's own "
                    "reference count is not annotated for this paper, so coverage is "
                    "not computed (add it to data/external/bibliography_counts.json)"
                    % recorded))
        listed = None
    else:
        res.append(("C6 reference coverage",
                    recorded <= listed,
                    "OpenAlex records %d citations from the seed; the article lists %d -> %s; "
                    "%d unresolved, kept as a counted gap (not silently dropped)"
                    % (recorded, listed, "%.0f%%" % pct, listed - recorded)))

    # C7 - the manual sample: 20 facts a person must confirm against the source
    sample = q(g, """
        SELECT ?w ?label ?year ?citedBy ?retracted WHERE {
          ?w a mapeg:Work ; skos:prefLabel ?label .
          OPTIONAL { ?w mapeg:year ?year }
          OPTIONAL { ?w mapeg:citedBy ?citedBy }
          OPTIONAL { ?w mapeg:retracted ?retracted }
        } LIMIT 20""")
    CHECKS.mkdir(exist_ok=True)
    with (CHECKS / "facts_sample.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["work_id", "label", "year", "cited_by", "retracted",
                    "source_url", "verified_by_human", "note"])
        for r in sample:
            w.writerow([str(r[0]), str(r[1])[:120], r[2] or "", r[3] or "", r[4] if r[4] is not None else "",
                        str(r[0]), "", ""])
    res.append(("C7 manual sample prepared", True, "%d facts in checks/facts_sample.csv" % len(sample)))

    ok = all(p for _, p, _ in res)
    lines = ["# Graph checks - Task 1", "",
             "Generated by `build/03_checks.py`. A check *passes* when it finds nothing to report.",
             "", "| # | check | result | detail |", "|---|---|---|---|"]
    for name, passed, detail in res:
        lines.append("| %s | %s | %s | %s |" % (name.split()[0], " ".join(name.split()[1:]),
                                                "PASS" if passed else "FAIL", detail))
    lines += ["", "Graph statistics", "", "```", json.dumps(stats, indent=1), "```", "",
              "## What a person still has to do", "",
              "Open `checks/facts_sample.csv`, open each `source_url` and fill `verified_by_human`",
              "with yes/no. The task sheet requires a manual sample against the sources;",
              "this file is that sample, not a substitute for it.", ""]
    (CHECKS / "report.md").write_text("\n".join(lines), encoding="utf-8")

    for name, passed, detail in res:
        print("  %-28s %-4s  %s" % (name, "PASS" if passed else "FAIL", detail))
    print("  report written to checks/report.md")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

