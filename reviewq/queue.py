#!/usr/bin/env python3
"""reviewq — build the review queue (Lab 9).

The review queue is a feature, not an admission of failure —
but it is priced in human minutes, so its size is an
engineering decision. Four policies, one exam: review
nothing, review everything, review on confidence alone,
review on confidence plus rules. Burden counts every human
touch: queue reviews and the rework escaped errors cause.
Run: python3 -m reviewq
"""
from dataclasses import replace

import doccommon as dc

REVIEW_MINUTES = 4     # a reviewer reads one packet
REWORK_MINUTES = 25    # an escaped error, found downstream


def policy_stats(cases, config):
    r = dc.run_exam(cases, config)
    queue = sum(1 for row in r["rows"] if row["sent_to_review"])
    escaped = sum(1 for row in r["rows"] if row["escaped_error"])
    touches = queue + escaped
    minutes = queue * REVIEW_MINUTES + escaped * REWORK_MINUTES
    return {"queue": queue, "escaped": escaped,
            "touches": touches, "minutes": minutes,
            "straight": r["straight_through_rate"]}


def policies():
    return [
        ("review nothing (as found)", dc.UNAIDED),
        ("review everything",
         replace(dc.ENGINEERED, confidence_threshold=1.01)),
        ("confidence gate only",
         replace(dc.ENGINEERED, rules=False)),
        ("confidence + rules (built)", dc.ENGINEERED),
    ]


def main():
    print("lab 9: first, the failure — every error a surprise, downstream")
    n = len(dc.GOLDEN)
    for name, cfg in policies():
        s = policy_stats(dc.GOLDEN, cfg)
        print(f"{name:<28} queue {s['queue']:>2}/{n}  escaped "
              f"{s['escaped']:>2}  human touches {s['touches']:>2}  "
              f"minutes {s['minutes']:>3}  straight-through "
              f"{s['straight']:.3f}")
    print("reading: reviewing everything is safe and unaffordable;")
    print("reviewing nothing is cheap and wrong. The built queue")
    print("spends its minutes where the errors actually are.")
    print("reviewq demo complete")


if __name__ == "__main__":
    main()
