#!/usr/bin/env python3
"""One command for Task 1.

    python run.py            build the graph, run the checks, run the queries
    python run.py --fetch    refresh the snapshot from OpenAlex first (needs network)
    python run.py --clean    delete everything this script generates

Nothing here needs a GPU, a database or a running service. The only dependency
is rdflib, and a copy of it ships in ./pylibs, so a bare `python run.py` works.
"""
import argparse
import pathlib
import runpy
import shutil
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cite  # noqa: F401  (puts ./pylibs on sys.path)

GENERATED = ["graph/graph.ttl", "graph/nodes.csv", "graph/edges.csv", "graph/stats.json",
             "checks/report.md", "checks/facts_sample.csv"]


def banner(t):
    print("\n" + t)
    print("-" * len(t))


def step(title, script, *args):
    t0 = time.time()
    banner(title)
    sys.argv = [str(HERE / "build" / script)] + list(args)
    try:
        runpy.run_path(str(HERE / "build" / script), run_name="__main__")
    except SystemExit as e:          # a step may end with sys.exit(); keep going
        if e.code not in (0, None):
            raise
    print("  (%.2f s)" % (time.time() - t0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true", help="refresh the OpenAlex snapshot first")
    ap.add_argument("--clean", action="store_true", help="delete generated files")
    a = ap.parse_args()

    if a.clean:
        for rel in GENERATED:
            p = HERE / rel
            if p.exists():
                p.unlink()
        for p in (HERE / "results").glob("*.csv"):
            p.unlink()
        print("cleaned: graph/, checks/, results/")
        return 0

    if a.fetch:
        step("1/3  FETCH   snapshot from OpenAlex", "01_fetch.py")

    step("2/3  BUILD   snapshot -> graph", "02_graph.py")
    step("3/3  CHECK   the checks the task sheet asks for", "03_checks.py")
    step("BONUS QUERY    three questions, saved results", "04_query.py")

    banner("READY")
    print("  open these:")
    print("    graph/graph.ttl            the saved graph (this is the deliverable)")
    print("    checks/report.md           what was checked and what failed")
    print("    checks/facts_sample.csv   20 facts to confirm by hand  <-- the only manual step")
    print("    results/q*.csv             saved query results")
    print("\n  rebuild from scratch:  python run.py --clean && python run.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
