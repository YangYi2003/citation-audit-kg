"""Generic mention resolution: sentence -> work, with no per-act table.

A gazetteer is built from the corpus titles. Each token is weighted by inverse
title frequency, so a word that appears in one title counts fully and a word that
appears in five counts little. A sentence resolves when one work scores highest
and the score clears a floor; a tie is ambiguous; nothing above the floor is
unresolved.

This replaces the hand-written map the first version used. That map encoded the
answer for each act, so the resolution rate measured the author, not the method.
"""
import math
import re
from collections import Counter

TOKEN = re.compile(r"[a-z][a-z\-]{2,}")
STOP = set("""the and for with from that this these those using used use based into
their there which were was are has have had its can may also such than then only
over more most some each both other others between during under about after
before they them our we you it is be to of in on at by as or an a not no all any
review design development general efficient automated framework large objects
optimal sampling algorithms approach systems system planning motion task tasks
paper section figure table results methods work""".split())
FLOOR = 0.9          # one unique title word, or two moderately rare ones


def tokens(text):
    out = set()
    for t in TOKEN.findall(text.lower().replace("–", "-")):
        t = t.strip("-")
        if len(t) >= 4 and t not in STOP:
            out.add(t)
            for part in t.split("-"):
                if len(part) >= 4 and part not in STOP:
                    out.add(part)
    return out


class Gazetteer:
    def __init__(self, corpus):
        self.by_work = {w: tokens(l) for w, l in corpus.items()}
        df = Counter()
        for toks in self.by_work.values():
            for t in toks:
                df[t] += 1
        self.weight = {t: 1.0 / df[t] for t in df}

    def resolve(self, sentence):
        st = tokens(sentence)
        scored = {}
        for wid, toks in self.by_work.items():
            common = st & toks
            if not common:
                continue
            scored[wid] = (sum(self.weight[t] for t in common), common)
        if not scored:
            return {"status": "unresolved", "work": "", "score": 0.0, "evidence": ""}
        best = max(v[0] for v in scored.values())
        winners = [w for w, v in scored.items() if v[0] == best]
        if best < FLOOR:
            return {"status": "unresolved", "work": "", "score": round(best, 3),
                    "evidence": " ".join(sorted(scored[winners[0]][1])[:4])}
        if len(winners) > 1:
            return {"status": "ambiguous", "work": "", "score": round(best, 3),
                    "evidence": " | ".join("/".join(sorted(scored[w][1])[:3]) for w in winners[:2])}
        # tie-break on the token itself: a set has no order, so without this the
        # evidence string changes between runs and the output stops being byte-stable
        ev = sorted(scored[winners[0]][1], key=lambda t: (-self.weight[t], t))[:4]
        return {"status": "resolved", "work": winners[0], "score": round(best, 3),
                "evidence": " ".join(ev)}
