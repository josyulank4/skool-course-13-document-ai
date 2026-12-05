#!/usr/bin/env python3
"""rulecheck — run the second reader (Lab 8).

Models misread; rules arithmetic. Totals must add up, dates
must run in order, amounts must be positive, IDs must be
shaped like IDs. This lab runs the rule set over the
reader's extractions and counts what it catches — and what
it flags wrongly.
Run: python3 -m rulecheck
"""
from collections import Counter

import doccommon as dc


def rule_stats(cases, config):
    flagged = caught = false_alarms = dirty = 0
    kinds = Counter()
    for c in cases:
        ext, _, _ = dc.simulate_ocr(c, config.quality,
                                    config.preprocessing)
        flags = dc.validate_rules(c, ext)
        has_error = any(ext[f] != t for f, t in c["fields"].items())
        if has_error:
            dirty += 1
        if flags:
            flagged += 1
            kinds.update(flags)
            if has_error:
                caught += 1
            else:
                false_alarms += 1
    return {"flagged": flagged, "caught": caught,
            "false_alarms": false_alarms, "dirty": dirty,
            "kinds": kinds}


def main():
    print("lab 8: first, the failure — misreads filed without a check")
    u = rule_stats(dc.GOLDEN, dc.UNAIDED)
    print(f"unaided extractions: {u['dirty']}/{len(dc.GOLDEN)} packets "
          f"carry a wrong field; rules flag {u['flagged']}, catching "
          f"{u['caught']} of the dirty ones, {u['false_alarms']} false alarms")
    print(f"flags by kind (unaided): {dict(u['kinds'])}")
    e = rule_stats(dc.GOLDEN, dc.ENGINEERED)
    print(f"engineered extractions: {e['dirty']}/{len(dc.GOLDEN)} dirty; "
          f"rules flag {e['flagged']}, catching {e['caught']}, "
          f"{e['false_alarms']} false alarms")
    print("reading: rules cannot fix a misread — they can refuse")
    print("to file one. That refusal is the cheapest review in")
    print("the building.")
    print("rulecheck demo complete")


if __name__ == "__main__":
    main()
