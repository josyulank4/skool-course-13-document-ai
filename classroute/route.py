#!/usr/bin/env python3
"""classroute — classify and route the packets (Lab 6).

Document types are a contract and routing is where the
contract is kept or broken. The naive router keys on the
first page's text, so damaged pages wander; the trained
router reads layout and survives the damage.
Run: python3 -m classroute
"""
from collections import Counter

import doccommon as dc


def route_stats(cases, routing):
    cfg = dc.EngineConfig("probe", routing=routing)
    wrong = []
    for c in cases:
        desk, ok = dc.classify(c, cfg)
        if not ok:
            wrong.append((c["route_desk"], desk, c["case_id"]))
    return wrong


def main():
    print("lab 6: first, the failure — packets at the wrong desk")
    for label, cases in (("golden", dc.GOLDEN),
                         ("held-back", dc.HELD_BACK)):
        naive = route_stats(cases, "naive")
        trained = route_stats(cases, "trained")
        print(f"{label}: naive misroutes {len(naive)}/{len(cases)} "
              f"({len(naive) / len(cases):.3f}), trained "
              f"{len(trained)}/{len(cases)} "
              f"({len(trained) / len(cases):.3f})")
    wrong = route_stats(dc.GOLDEN, "naive")
    conf = Counter((a, b) for a, b, _ in wrong)
    print("naive router's favourite mistakes (true -> sent):")
    for (a, b), n in conf.most_common(3):
        print(f"  {a} -> {b}: {n}")
    defective = [c for c in dc.GOLDEN if c["defects"]]
    clean = [c for c in dc.GOLDEN if not c["defects"]]
    print(f"on damaged packets ({len(defective)}): naive misroutes "
          f"{len(route_stats(defective, 'naive'))}, trained "
          f"{len(route_stats(defective, 'trained'))}; on clean "
          f"packets ({len(clean)}): naive "
          f"{len(route_stats(clean, 'naive'))}, trained "
          f"{len(route_stats(clean, 'trained'))}")
    print("reading: a misroute is not a small error — it is the")
    print("whole packet, done twice, by two desks.")
    print("classroute demo complete")


if __name__ == "__main__":
    main()
