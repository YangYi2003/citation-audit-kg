"""Step 4 - run every query in queries/ and save the results.

Each .rq file is run against graph/graph.ttl; the result goes to
results/<name>.csv and a short preview is printed.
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
from rdflib import Graph  # noqa: E402

QDIR = P.queries_dir()
OUT = P.results_dir()


def main():
    g = Graph()
    g.parse(str(P.graph_ttl()), format="turtle")
    OUT.mkdir(exist_ok=True)
    total = 0
    for q in sorted(QDIR.glob("*.rq")):
        rows = list(g.query(q.read_text(encoding="utf-8").lstrip("\ufeff").replace("{{SEED}}", P.seed())))
        dest = OUT / (q.stem + ".csv")
        cols = [str(c) for c in (rows[0].labels if rows else [])]
        with dest.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(cols)
            for r in rows:
                w.writerow(["" if v is None else str(v) for v in r])
        total += len(rows)
        print("  %-28s %3d rows -> results/%s" % (q.name, len(rows), dest.name))
        for r in rows[:3]:
            print("      " + " | ".join(str(v)[:44] for v in r if v is not None))
        if len(rows) > 3:
            print("      ... %d more" % (len(rows) - 3))
    print("  %d rows written in total" % total)


if __name__ == "__main__":
    main()
