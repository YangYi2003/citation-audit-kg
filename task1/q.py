#!/usr/bin/env python3
"""Run one query and print the whole result.

    python q.py q1        # references outside the seed's own topic set
    python q.py q2        # co-citation (two hops)
    python q.py q3        # topics by distance band (three hops)

The same query is in queries/<name>.rq — this script only formats it for a
terminal, so nothing is hidden behind the printer.
"""
import pathlib
import sys as _sys
_sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "core"))
import paths as P
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import cite  # noqa: E402,F401
from rdflib import Graph  # noqa: E402

WIDTH = 52


def cell(v):
    s = "" if v is None else str(v)
    s = " ".join(s.split())
    return s if len(s) <= WIDTH else s[: WIDTH - 3] + "..."


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    name = sys.argv[1].lower()
    qfile = next((p for p in sorted(P.queries_dir().glob("*.rq")) if p.name.startswith(name)), None)
    if qfile is None:
        print("no query starting with %r in queries/" % name)
        return 2

    g = Graph()
    g.parse(str(P.graph_ttl()), format="turtle")
    rows = list(g.query(qfile.read_text(encoding="utf-8").lstrip("\ufeff").replace("{{SEED}}", P.seed())))
    if not rows:
        print("0 rows")
        return 0

    labels = [str(x) for x in rows[0].labels]
    table = [[cell(v) for v in r] for r in rows]
    widths = [max(len(labels[i]), *(len(r[i]) for r in table)) for i in range(len(labels))]

    print("\n%s\n%s" % (qfile.name, "-" * len(qfile.name)))
    print("  ".join(labels[i].ljust(widths[i]) for i in range(len(labels))))
    print("  ".join("-" * widths[i] for i in range(len(labels))))
    for r in table:
        print("  ".join(r[i].ljust(widths[i]) for i in range(len(labels))))
    print("\n%d rows\n" % len(table))
    return 0


if __name__ == "__main__":
    sys.exit(main())

