#!/usr/bin/env python3
"""docgap — measure the document gap (Lab 2).

Runs the desk's unaided reader against the engineered
configuration on the frozen golden exam, then ablates the
engineered pipeline one stage at a time so each stage's
contribution is a measured number, not a claim.
Run: python3 -m docgap
"""
from dataclasses import replace

import doccommon as dc


def _row(name, s):
    return (f"{name:<26} straight-through {s['straight_through_rate']:.3f}  "
            f"field acc {s['field_accuracy']:.3f}  CER {s['cer']:.3f}  "
            f"misroute {s['misroute_rate']:.3f}  "
            f"escaped {s['escaped_error_rate']:.3f}")


def main():
    print("lab 2: first, the failure, measured")
    print(f"golden exam: {len(dc.GOLDEN)} packets, "
          f"{sum(c['pages'] for c in dc.GOLDEN)} pages")
    unaided = dc.run_exam(dc.GOLDEN, dc.UNAIDED)
    eng = dc.run_exam(dc.GOLDEN, dc.ENGINEERED)
    print(_row("unaided (as found)", unaided))
    print(_row("engineered", eng))
    print(f"the gap: straight-through "
          f"{eng['straight_through_rate'] - unaided['straight_through_rate']:+.3f}, "
          f"field accuracy {unaided['field_accuracy']:.3f} -> "
          f"{eng['field_accuracy']:.3f}, misroutes "
          f"{unaided['misroute_rate']:.3f} -> {eng['misroute_rate']:.3f}")
    print("ablations of the engineered pipeline (one stage removed):")
    variants = [
        ("minus imaging pass", replace(dc.ENGINEERED, preprocessing=False)),
        ("minus trained routing", replace(dc.ENGINEERED, routing="naive")),
        ("minus rules + gating",
         replace(dc.ENGINEERED, rules=False, confidence_threshold=0.0)),
        ("minus reader quality", replace(dc.ENGINEERED, quality=0.65)),
    ]
    for name, cfg in variants:
        print("  " + _row(name, dc.run_exam(dc.GOLDEN, cfg)))
    print("reading: the imaging pass carries the characters,")
    print("the trained router carries the desks, and the rules")
    print("plus the gate carry what leaves the building.")
    print("docgap demo complete")


if __name__ == "__main__":
    main()
