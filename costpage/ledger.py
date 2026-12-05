#!/usr/bin/env python3
"""costpage — the document cost ledger (Lab 11).

Documents are priced per page and per packet, and the
expensive line is never the reader — it is the human minute
and the escaped error. This lab prices both configurations
at the desk's real monthly volume from the exam's rates.
Run: python3 -m costpage
"""
import doccommon as dc


def monthly(config, cases=None):
    cases = cases if cases is not None else dc.GOLDEN
    r = dc.run_exam(cases, config)
    avg_pages = sum(c["pages"] for c in cases) / len(cases)
    scale = dc.MONTHLY_PACKETS
    ocr = scale * avg_pages * dc.RATE_CARD["ocr_per_page"]
    prep = scale * avg_pages * dc.RATE_CARD["preprocess_per_page"] \
        if config.preprocessing else 0.0
    review = scale * r["review_rate"] * dc.RATE_CARD["review_per_packet"]
    rework = scale * r["escaped_error_rate"] \
        * dc.RATE_CARD["rework_per_packet"]
    storage = scale * dc.RATE_CARD["storage_per_packet"]
    total = ocr + prep + review + rework + storage
    return {"ocr": ocr, "prep": prep, "review": review,
            "rework": rework, "storage": storage, "total": total,
            "per_packet": total / scale,
            "straight": r["straight_through_rate"]}


def main():
    print("lab 11: first, the failure — an estate with no prices")
    print(f"volume: {dc.MONTHLY_PACKETS:,} packets/month, "
          f"rates from the frozen exam (golden)")
    for label, cfg in (("unaided", dc.UNAIDED),
                       ("engineered", dc.ENGINEERED)):
        m = monthly(cfg)
        print(f"{label:<11} ocr ${m['ocr']:>8,.2f}  prep "
              f"${m['prep']:>7,.2f}  review ${m['review']:>8,.2f}  "
              f"rework ${m['rework']:>9,.2f}  storage "
              f"${m['storage']:>6,.2f}  total ${m['total']:>10,.2f}"
              f"  per packet ${m['per_packet']:.3f}")
    u, e = monthly(dc.UNAIDED), monthly(dc.ENGINEERED)
    print(f"reading: the reader costs cents; the escaped error "
          f"costs ${dc.RATE_CARD['rework_per_packet']:.2f} a packet. "
          f"Engineering cuts the bill by "
          f"${u['total'] - e['total']:,.2f}/month.")
    print("costpage demo complete")


if __name__ == "__main__":
    main()
