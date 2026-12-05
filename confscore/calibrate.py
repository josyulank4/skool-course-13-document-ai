#!/usr/bin/env python3
"""confscore — calibrate confidence and audit (Lab 10).

A confidence score is a promise. This lab checks whether
the reader's promises are kept (calibration), sweeps the
gate threshold to choose an operating point under an escaped
-error ceiling, and audits what already shipped straight
through — by sampling it.
Run: python3 -m confscore
"""
from dataclasses import replace

import doccommon as dc

ESCAPED_CEILING = 0.12


def sweep(cases):
    out = []
    for thr in (0.70, 0.75, 0.80, 0.85, 0.90, 0.95):
        cfg = replace(dc.ENGINEERED, confidence_threshold=thr)
        r = dc.run_exam(cases, cfg)
        out.append((thr, r["straight_through_rate"],
                    r["escaped_error_rate"], r["review_rate"]))
    return out


def choose_operating_point(cases):
    ok = [row for row in sweep(cases) if row[2] <= ESCAPED_CEILING]
    return max(ok, key=lambda row: row[1]) if ok else None


def main():
    print("lab 10: first, the failure — confidence nobody had checked")
    rows = [dc.decide(c, dc.ENGINEERED) for c in dc.GOLDEN]
    bins = {}
    for r in rows:
        b = round(min(r["confidence"], 0.99) // 0.1 * 0.1, 1)
        good, tot = bins.get(b, (0, 0))
        perfect = (r["fields_right"] == r["fields_total"]
                   and r["routed_right"])
        bins[b] = (good + perfect, tot + 1)
    print("calibration (confidence bin -> packets fully correct):")
    for b in sorted(bins):
        good, tot = bins[b]
        print(f"  {b:.1f}-{b + 0.1:.1f}: {good}/{tot} ({good / tot:.3f})")
    print(f"threshold sweep (ceiling: escaped <= {ESCAPED_CEILING}):")
    for thr, st, esc, rev in sweep(dc.GOLDEN):
        print(f"  gate {thr:.2f}: straight-through {st:.3f}  "
              f"escaped {esc:.3f}  review {rev:.3f}")
    op = choose_operating_point(dc.GOLDEN)
    print(f"operating point chosen: gate {op[0]:.2f} — "
          f"straight-through {op[1]:.3f} at escaped {op[2]:.3f}")
    shipped = [r for r in rows if r["straight_through"]
               or (not r["sent_to_review"])]
    sample = shipped[:: max(1, len(shipped) // 20)][:20]
    bad = sum(1 for r in sample
              if r["fields_right"] < r["fields_total"]
              or not r["routed_right"])
    print(f"audit: sampled {len(sample)} auto-filed packets, "
          f"{bad} carried an error — the shipped error rate is "
          f"measured, not assumed")
    print("confscore demo complete")


if __name__ == "__main__":
    main()
