#!/usr/bin/env python3
"""Score the promised check, and say what it can and cannot certify.

    python eval/score.py

Three things are printed, in this order:

1. GOLD - the human reference. If `gold_type` is not filled for every act, the
   metric is reported as BLOCKED. It is never estimated, interpolated or
   replaced by a model's opinion.
2. AGREEMENT between the two LLM passes. This is self-consistency of one model,
   which is useful and is *not* an accuracy figure.
3. POWER - what n = 20 can support. This is the answer to "does this check tell
   us whether the model can be trusted": the sample size bounds the claim far
   more tightly than the observed agreement does.
"""
import csv
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
LABELS = ["usesMethodIn", "citesAsDataSource", "citesAsAuthority",
          "extends", "citesForInformation", "other"]


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 1.0
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    s = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - s) / d, (c + s) / d


def kappa(a, b):
    n = len(a)
    obs = sum(1 for x, y in zip(a, b) if x == y) / n
    cats = sorted(set(a) | set(b))
    exp = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return (obs - exp) / (1 - exp) if exp < 1 else 1.0, obs


def min_n_for(double_sided=True, target=0.90, z=1.96):
    """Smallest n such that ZERO errors still certifies `target` at the lower bound."""
    for n in range(5, 4000):
        lo, _ = wilson(n, n, 1.96 if double_sided else 1.645)
        if lo >= target:
            return n
    return None


def main():
    rows = list(csv.DictReader((HERE / "acts.csv").open(encoding="utf-8")))
    n = len(rows)
    gold = [r["gold_type"].strip() for r in rows]
    r1 = [r["llm_type_run1"].strip() for r in rows]
    r2 = [r["llm_type_run2"].strip() for r in rows]

    print("acts: %d\n" % n)

    # ---- 1. gold
    filled = sum(1 for g in gold if g)
    if filled < n:
        print("GOLD      : BLOCKED - %d/%d gold labels present" % (filled, n))
        print("            a person must fill gold_type in eval/acts.csv (annotation_guide.md,")
        print("            'What a human must do'). No accuracy figure is reported until then.")
        acc = None
    else:
        correct = sum(1 for g, a in zip(gold, r1) if g == a)
        lo, hi = wilson(correct, n)
        print("GOLD      : %d/%d correct = %.0f%%  (95%% CI %.0f%%-%.0f%%)"
              % (correct, n, 100.0 * correct / n, 100 * lo, 100 * hi))
        acc = correct / n
        print("\n            per label")
        for lab in LABELS:
            tp = sum(1 for g, a in zip(gold, r1) if g == lab and a == lab)
            fp = sum(1 for g, a in zip(gold, r1) if g != lab and a == lab)
            fn = sum(1 for g, a in zip(gold, r1) if g == lab and a != lab)
            sup = sum(1 for g in gold if g == lab)
            if sup + fp + fn == 0:
                continue
            p = tp / (tp + fp) if tp + fp else 0.0
            r = tp / (tp + fn) if tp + fn else 0.0
            print("            %-22s n=%-3d P=%.2f R=%.2f F1=%.2f"
                  % (lab, sup, p, r, 2 * p * r / (p + r) if p + r else 0.0))
        print("\n            confusions (gold -> predicted)")
        pairs = {}
        for g, a in zip(gold, r1):
            if g != a:
                pairs[(g, a)] = pairs.get((g, a), 0) + 1
        for (g, a), c in sorted(pairs.items(), key=lambda kv: -kv[1]):
            print("            %-22s -> %-22s %d" % (g, a, c))

    # ---- 2. inter-run agreement
    k, obs = kappa(r1, r2)
    lo2, hi2 = wilson(round(obs * n), n)
    print("\nINTER-RUN : %d/%d agree = %.0f%%  (95%% CI %.0f%%-%.0f%%)  kappa = %.2f"
          % (round(obs * n), n, 100 * obs, 100 * lo2, 100 * hi2, k))
    diffs = [(rows[i]["act_id"], r1[i], r2[i]) for i in range(n) if r1[i] != r2[i]]
    for act, a, b in diffs:
        print("            %s  run1=%s  run2=%s" % (act, a, b))
    print("            agreement is SELF-CONSISTENCY of one model, not accuracy.")

    # ---- 3. power
    print("\nPOWER     : what n = %d can support (Wilson 95%% interval)" % n)
    for kk in (n, n - 1, n - 2):
        lo3, hi3 = wilson(kk, n)
        print("            %2d/%2d correct -> %.0f%%  [%.0f%%, %.0f%%]  width %.0f pp"
              % (kk, n, 100.0 * kk / n, 100 * lo3, 100 * hi3, 100 * (hi3 - lo3)))
    print("            zero errors at n=%d still cannot certify 90%%:" % n)
    print("              lower bound of %d/%d = %.0f%% < 90%%" % (n, n, 100 * wilson(n, n)[0]))
    need90 = min_n_for(target=0.90)
    need95 = min_n_for(target=0.95)
    print("            n needed for a 90%% lower bound with zero errors: %s" % need90)
    print("            n needed for a 95%% lower bound with zero errors: %s" % need95)
    need_pm5 = math.ceil((1.96 ** 2) * 0.9 * 0.1 / (0.05 ** 2))
    need_pm10 = math.ceil((1.96 ** 2) * 0.9 * 0.1 / (0.10 ** 2))
    print("            n for +/-5 pp at p=0.90: %d ;  for +/-10 pp: %d" % (need_pm5, need_pm10))
    print("\nVERDICT   : %s" % ("cannot be reported yet - gold labels missing"
                                if acc is None else "reported above, with its interval"))
    print("            n=20 answers 'did we look carefully at 20 acts'; it does not")
    print("            answer 'is the model reliable'. The interval is the answer to")
    print("            the second question, and at n=20 it is about +/-13 pp wide.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
