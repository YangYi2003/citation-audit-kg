#!/usr/bin/env python3
"""Run the pipeline for one paper.

    python run_all.py                             the RoboBallet run that ships here
    python run_all.py --paper W4413967980          same paper, addressed by id
    python run_all.py --paper W2741809807 --fetch  a different paper, from the API
    python run_all.py --task 1                     one stage only

This file is the entry point: --paper, --task, --fetch. Every step it runs is a
script under task1/build or task2/build that can be run on its own.
"""
import argparse
import os
import pathlib
import runpy
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "core"))


def banner(t):
    print("\n" + t)
    print("=" * len(t))


def run(path, title):
    banner(title)
    sys.argv = [str(path)]          # a step must not see run_all's own flags
    try:
        runpy.run_path(str(path), run_name="__main__")
    except SystemExit as e:
        if e.code not in (0, None):
            raise


def setup_paper(pid, fetch):
    """Create papers/<id>/ and make sure it has a seed list and a snapshot."""
    d = HERE / "papers" / pid
    (d / "data" / "snapshot").mkdir(parents=True, exist_ok=True)
    (d / "data" / "external").mkdir(parents=True, exist_ok=True)
    seedfile = d / "seeds.txt"
    rid = pid if pid.startswith("https://") else "https://openalex.org/" + pid
    if not seedfile.exists():
        seedfile.write_text("# one OpenAlex work id per line\n%s\n" % rid, encoding="utf-8")
    if not fetch and not list((d / "data" / "snapshot").glob("seed_*.json")):
        fetch = True
    return d, fetch


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paper", help="OpenAlex work id, e.g. W2741809807")
    ap.add_argument("--fetch", action="store_true", help="download the snapshot first")
    ap.add_argument("--task", choices=["1", "2", "all"], default="all")
    a = ap.parse_args()

    if a.paper:
        pid = a.paper.rstrip("/").split("/")[-1]
        d, need_fetch = setup_paper(pid, a.fetch)
        os.environ["MAPEG_PAPER"] = pid
        print("paper : %s" % pid)
        print("data  : %s" % d)
        if need_fetch:
            run(HERE / "task1" / "build" / "01_fetch.py", "FETCH   snapshot from OpenAlex")
    else:
        print("paper : the run stored in task1/ (RoboBallet)")

    sys.path.insert(0, str(HERE / "core"))
    import paths as P  # noqa: E402

    if a.task in ("1", "all"):
        run(HERE / "task1" / "run.py", "TASK 1  build, check, query")
    if a.task in ("2", "all"):
        acts = P.eval_dir() / "acts.csv"
        if not acts.exists():
            banner("TASK 2  skipped")
            print("  no %s" % acts)
            print("  Task 2 needs citation sentences chosen and stored by a person;")
            print("  see task1/eval/annotation_guide.md for the contract.")
        else:
            run(HERE / "task2" / "build" / "10_type_and_resolve.py", "TASK 2  type and resolve")
            run(HERE / "task2" / "build" / "11_measure.py", "TASK 2  measure")
            if (P.eval_dir() / "acts_holdout.csv").exists():
                run(HERE / "task2" / "build" / "13_evaluate.py", "TASK 2  held-out evaluation")

    run(HERE / "build" / "quality.py", "QUALITY  what the checks can and cannot certify")
    print("\noutputs under %s" % P.paper_dir())
    return 0


if __name__ == "__main__":
    sys.exit(main())
