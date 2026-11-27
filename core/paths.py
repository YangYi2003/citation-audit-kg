"""Where a paper's data lives.

The code is shared; the data is per paper. A paper folder holds

    data/snapshot/   OpenAlex responses, verbatim
    data/external/   numbers a person transcribed (reference counts)
    graph/           graph.ttl, nodes.csv, edges.csv, stats.json
    checks/          report.md, facts_sample.csv
    results/         query output
    out/             Task 2 output
    eval/            acts.csv - the sentences, when someone has prepared them
    seeds.txt        one OpenAlex work id per line

With no MAPEG_PAPER set, the folder is task1/ itself: that is the RoboBallet
run this repository ships. With MAPEG_PAPER=W123, the folder is papers/W123.
"""
import json
import os
import pathlib

KG = pathlib.Path(__file__).resolve().parent.parent
DEFAULT = KG / "task1"


def paper_id():
    return os.environ.get("MAPEG_PAPER") or None


def paper_dir():
    pid = paper_id()
    return (KG / "papers" / pid) if pid else DEFAULT


def _p(*parts):
    d = paper_dir().joinpath(*parts)
    d.mkdir(parents=True, exist_ok=True)
    return d


def snapshot_dir():
    return _p("data", "snapshot")


def external_dir():
    return _p("data", "external")


def graph_dir():
    return _p("graph")


def checks_dir():
    return _p("checks")


def results_dir():
    return _p("results")


def out_dir():
    return _p("out")


def eval_dir():
    return _p("eval")


def queries_dir():
    return KG / "task1" / "queries"


def graph_ttl():
    return graph_dir() / "graph.ttl"


def stats():
    p = graph_dir() / "stats.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def seed():
    """The seed work id: from stats, else from the single snapshot file."""
    s = stats().get("seed")
    if s:
        return s
    snap = sorted(snapshot_dir().glob("seed_*.json"))
    if not snap:
        raise SystemExit(
            "no snapshot in %s\n"
            "  run:  python run_all.py --paper <OPENALEX_ID> --fetch" % snapshot_dir())
    return "https://openalex.org/" + snap[0].stem.replace("seed_", "")
