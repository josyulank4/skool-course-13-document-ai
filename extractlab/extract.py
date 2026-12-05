#!/usr/bin/env python3
"""extractlab — extract fields and tables (Lab 7).

Fields are not all equal: a garbled date breaks a timeline,
a garbled amount breaks money. This lab scores extraction
per field kind, then checks the one table the exam carries —
repair estimates, whose rows must add up.
Run: python3 -m extractlab
"""
import doccommon as dc

KINDS = {
    "names": ("name", "holder", "officer", "doctor", "vendor",
              "shop", "provider", "bank"),
    "dates": ("date", "birth", "expiry"),
    "amounts": ("amount", "cost", "balance"),
    "ids": ("number", "id", "plate", "code"),
}


def kind_of(field):
    for kind, needles in KINDS.items():
        if any(n in field for n in needles):
            return kind
    return "names"


def field_stats(cases, config):
    per = {}
    for c in cases:
        ext, _, _ = dc.simulate_ocr(c, config.quality,
                                    config.preprocessing)
        for f, truth in c["fields"].items():
            k = kind_of(f)
            r, t = per.get(k, (0, 0))
            per[k] = (r + (ext[f] == truth), t + 1)
    return per


def table_stats(cases, config):
    ok = tot = 0
    for c in cases:
        if c["doc_type"] != "repair_estimate":
            continue
        ext, _, _ = dc.simulate_ocr(c, config.quality,
                                    config.preprocessing)
        tot += 1
        try:
            if int(ext["labour_cost"]) + int(ext["parts_cost"]) \
                    == int(ext["total_cost"]):
                ok += 1
        except ValueError:
            pass
    return ok, tot


def main():
    print("lab 7: first, the failure — amounts read like words")
    for label, cfg in (("unaided", dc.UNAIDED),
                       ("engineered", dc.ENGINEERED)):
        per = field_stats(dc.GOLDEN, cfg)
        line = "  ".join(f"{k} {r}/{t} ({r / t:.3f})"
                          for k, (r, t) in sorted(per.items()))
        print(f"{label:<11} {line}")
    ok_u, tot = table_stats(dc.GOLDEN, dc.UNAIDED)
    ok_e, _ = table_stats(dc.GOLDEN, dc.ENGINEERED)
    print(f"repair tables that add up: unaided {ok_u}/{tot}, "
          f"engineered {ok_e}/{tot}")
    print("reading: where a number sits matters — the imaging")
    print("pass and the stronger reader earn their keep on the")
    print("amount columns first.")
    print("extractlab demo complete")


if __name__ == "__main__":
    main()
