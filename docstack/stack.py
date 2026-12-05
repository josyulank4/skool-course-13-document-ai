#!/usr/bin/env python3
"""docstack — the capstone (Labs 12 and 13).

Lab 12 composes the course's own stages into one document
system and prints its report: census, exam, gate, ledger.
Lab 13 (review()) grades that report line by line and
computes the readiness verdict from the grades — the
verdict is never asserted.
Run: python3 -m docstack          (Lab 12)
     python3 -m docstack review   (Lab 13)
"""
import sys

import doccommon as dc
from costpage.ledger import monthly
from imageprep.prep import gate_stats


def census():
    unowned = [d for d, (o, _, _) in dc.ESTATE.items() if o is None]
    no_redact = [d for d, (_, r, _) in dc.ESTATE.items() if not r]
    no_retain = [d for d, (_, _, t) in dc.ESTATE.items() if not t]
    return unowned, no_redact, no_retain


def build_report():
    unowned, no_redact, no_retain = census()
    unaided = dc.run_exam(dc.GOLDEN, dc.UNAIDED)
    eng = dc.run_exam(dc.GOLDEN, dc.ENGINEERED)
    held = dc.run_exam(dc.HELD_BACK, dc.ENGINEERED)
    gate = gate_stats(dc.GOLDEN)
    return {
        "desks": len(dc.ESTATE), "unowned": unowned,
        "no_redact": no_redact, "no_retain": no_retain,
        "unaided": unaided, "exam": eng, "held": held,
        "gate": gate,
        "cost_unaided": monthly(dc.UNAIDED),
        "cost_eng": monthly(dc.ENGINEERED),
    }


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "review":
        review()
        return
    print("lab 12: the whole course in one running build")
    r = build_report()
    print(f"census: {r['desks']} desks; unowned: {r['unowned']}; "
          f"redaction off: {r['no_redact']}; retention unconfigured: "
          f"{r['no_retain']}")
    e, u = r["exam"], r["unaided"]
    print(f"the built system on the golden exam: straight-through "
          f"{e['straight_through_rate']:.3f} (unaided "
          f"{u['straight_through_rate']:.3f}), field accuracy "
          f"{e['field_accuracy']:.3f}, CER {e['cer']:.3f}, misroute "
          f"{e['misroute_rate']:.3f}, escaped "
          f"{e['escaped_error_rate']:.3f}")
    h = r["held"]
    print(f"held-back exam, unseen until now: straight-through "
          f"{h['straight_through_rate']:.3f}, field accuracy "
          f"{h['field_accuracy']:.3f}, misroute "
          f"{h['misroute_rate']:.3f}")
    g = r["gate"]
    print(f"image gate: {g['rejected']} of "
          f"{g['accepted'] + g['rejected']} packets rejected for "
          f"rescan; accepted CER {g['cer_prep_accepted']:.3f}")
    print(f"ledger at {dc.MONTHLY_PACKETS:,} packets/month: "
          f"${r['cost_eng']['total']:,.2f} engineered against "
          f"${r['cost_unaided']['total']:,.2f} as found — "
          f"${r['cost_eng']['per_packet']:.3f} a packet")
    print("the report names its own blemishes: two desks have no")
    print("owner, redaction is off at two, retention unconfigured")
    print("at two. Those are estate findings, still open.")
    print("docstack demo complete")


def review():
    """Lab 13: grade the built system; compute the verdict."""
    print("lab 13: the review — every grade earned from evidence")
    r = build_report()
    e, u = r["exam"], r["unaided"]
    grades = {}
    grades["correctness"] = (
        "PASS" if (e["straight_through_rate"]
                   > u["straight_through_rate"]
                   and e["field_accuracy"] > u["field_accuracy"])
        else "FAIL",
        f"straight-through {e['straight_through_rate']:.3f} over "
        f"unaided {u['straight_through_rate']:.3f}; field accuracy "
        f"{e['field_accuracy']:.3f}")
    grades["routing"] = (
        "PASS" if e["misroute_rate"] < u["misroute_rate"] else "FAIL",
        f"misroute {e['misroute_rate']:.3f} against unaided "
        f"{u['misroute_rate']:.3f}")
    grades["cost"] = (
        "PASS" if r["cost_eng"]["per_packet"]
        < r["cost_unaided"]["per_packet"] else "FAIL",
        f"${r['cost_eng']['per_packet']:.3f} a packet against "
        f"${r['cost_unaided']['per_packet']:.3f} as found")
    grades["compliance"] = (
        "MID" if (r["no_retain"] or r["no_redact"]) else "PASS",
        f"retention unconfigured at {r['no_retain']}; redaction "
        f"off at {r['no_redact']} — PII fields "
        f"({', '.join(sorted(dc.PII_FIELDS))}) are concentrated "
        f"in these packets")
    grades["lifecycle"] = (
        "MID" if r["unowned"] else "PASS",
        f"{len(r['unowned'])} of {r['desks']} desks have no named "
        f"owner: {r['unowned']}")
    for name, (grade, why) in grades.items():
        print(f"  {name:<12} {grade:<4} {why}")
    if any(g == "FAIL" for g, _ in grades.values()):
        verdict = "DO NOT SHIP"
    elif any(g == "MID" for g, _ in grades.values()):
        verdict = "HOLD"
    else:
        verdict = "SHIP"
    print(f"READINESS VERDICT: {verdict}")
    print("the engineering passes; the estate does not — yet.")
    print("Ownership, redaction and retention are one sprint of")
    print("work, and the honest gate holds the launch for them.")
    print("docstack review complete")


if __name__ == "__main__":
    main()
