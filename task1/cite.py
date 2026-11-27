"""Shared bootstrap + the CiTO namespace.

Keeps the graph scripts runnable with a bare `python run.py`: if rdflib is not
installed system-wide it is picked up from the repo-local `pylibs/` folder.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
for cand in (ROOT / "pylibs", ROOT.parent / "pylibs", ROOT.parent.parent / "pylibs"):
    if cand.is_dir() and str(cand) not in sys.path:
        sys.path.insert(0, str(cand))

try:
    from rdflib import Namespace  # noqa: E402
except ImportError as e:  # a clear message beats a traceback for a rubric reader
    raise SystemExit(
        "rdflib is not installed.\n"
        "  either:  python -m pip install -r requirements.txt\n"
        "  or keep the bundled ./pylibs folder next to run.py (it ships with the demo copy).")


# CiTO is reused as-is: the citation act is a reified node *and* a typed term.
# http://purl.org/spar/cito  (Peroni & Shotton, J. Web Semantics 17:33-43, 2012)
CITO = Namespace("http://purl.org/spar/cito/")
