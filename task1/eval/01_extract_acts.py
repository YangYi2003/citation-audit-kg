#!/usr/bin/env python3
"""Extract the citation acts to be annotated.

    python eval/01_extract_acts.py --from <cached-article-text>

The article text is not committed (it is a third-party paper); only the 20
sentences we annotate are, each under 300 characters, with the source URL and
the fetch date recorded in eval/README.md.

An "act" is one sentence plus the reference number(s) it carries. The CiTO type
is a property of that act, so the annotation unit needs no [n] -> Work mapping;
that mapping is the mention-resolution step of Task 2.

Note the trap this script exists to survive: in this paper "[3]" is a figure,
"[2]" is a movie and "[1]" is an equation just as often as it is a reference.
Only links whose target is a bibliography entry (#bib.bibN) are citations.
"""
import argparse
import csv
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
# \[[3](#Sx6.F3 "Figure 3 ...")]  vs  \[[3](#bib.bib3)\]
LINK = re.compile(r"\\?\[\[?(\d+)\]?\]?\(([^)\s\"]+)[^)]*\)")
HEADING = re.compile(r"^#+\s*\w+\s*")


def strip_links(t):
    """Keep the visible number of a bibliography link, drop every other link."""
    def sub(m):
        return "[%s]" % m.group(1) if m.group(2).startswith("#bib.bib") else ""
    return LINK.sub(sub, t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="src", required=True)
    ap.add_argument("--out", default=str(HERE / "acts.csv"))
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--skip", type=int, default=0,
                    help="skip the first N acts, to take a held-out sample")
    a = ap.parse_args()

    raw = pathlib.Path(a.src).read_text(encoding="utf-8", errors="replace")
    body = raw.split("\nREFERENCES")[0]

    acts, seen = [], set()
    for sent in re.split(r"(?<=[.!?])\s+", body):
        if "#bib.bib" not in sent:
            continue
        s = HEADING.sub("", strip_links(sent))
        s = re.sub(r"\s+", " ", s).replace("\\", "").strip()
        s = re.sub(r"\]\]+", "]", s)
        if not (80 <= len(s) <= 320):
            continue
        # one row per (sentence, anchor): every cited work gets its own type,
        # so "welding [1], assembly [2]" is two acts, not one.
        for n in re.findall(r"\[(\d+)\]", s):
            key = (s[:70], n)
            if key in seen:
                continue
            seen.add(key)
            if len(seen) <= a.skip:      # the first N candidates are the tuning set
                continue
            acts.append((s, "[%s]" % n))
            if len(acts) >= a.n:
                break
        if len(acts) >= a.n:
            break

    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["act_id", "sentence", "anchor", "llm_type_run1", "llm_type_run2",
                    "gold_type", "annotator", "date", "note"])
        for i, (s, anc) in enumerate(acts, 1):
            w.writerow(["A%02d" % i, s, anc, "", "", "", "", "", ""])
    print("wrote %d acts to %s" % (len(acts), a.out))
    for i, (s, anc) in enumerate(acts, 1):
        print("A%02d %-12s %s" % (i, anc, s[:140]))


if __name__ == "__main__":
    main()
