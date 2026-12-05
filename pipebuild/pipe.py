#!/usr/bin/env python3
"""pipebuild — the document pipeline and its contracts (Lab 3).

A pipeline is stages plus the contracts between them: every
packet accounted for, every stage output shaped as the next
stage expects, nothing filed that a rule has flagged. The
as-found pipeline breaks its contracts silently; the built
one checks them at every seam.
Run: python3 -m pipebuild
"""
from dataclasses import replace

import doccommon as dc

STAGES = ["intake", "image-prep", "read", "classify",
          "extract", "validate", "file-or-review"]


def run_pipeline(cases, config):
    """Returns (accounted, filed_clean, filed_dirty, reviewed,
    misrouted). A packet is filed_dirty when it leaves with a
    wrong field or a wrong desk and nobody was asked to look."""
    filed_clean = filed_dirty = reviewed = misrouted = 0
    for case in cases:
        r = dc.decide(case, config)
        if not r["routed_right"]:
            misrouted += 1
        if r["sent_to_review"]:
            reviewed += 1
        elif r["straight_through"]:
            filed_clean += 1
        else:
            filed_dirty += 1
    accounted = filed_clean + filed_dirty + reviewed
    return accounted, filed_clean, filed_dirty, reviewed, misrouted


def main():
    print("lab 3: first, the failure — a pipeline with no contracts")
    n = len(dc.GOLDEN)
    acc, clean, dirty, rev, mis = run_pipeline(dc.GOLDEN, dc.UNAIDED)
    print(f"as found: {acc}/{n} packets accounted, {clean} filed clean, "
          f"{dirty} filed dirty, {rev} reviewed, {mis} misrouted")
    print("contracts broken: dirty filings leave silently, "
          "misroutes are discovered by the wrong desk, days later")
    print(f"stages built: {' -> '.join(STAGES)}")
    acc, clean, dirty, rev, mis = run_pipeline(dc.GOLDEN, dc.ENGINEERED)
    print(f"built: {acc}/{n} packets accounted, {clean} filed clean, "
          f"{dirty} filed dirty, {rev} sent to review, {mis} misrouted")
    print("contract at every seam: packet count conserved, field")
    print("shape checked, rule flags block filing, low confidence")
    print("routes to a human — the pipeline says so, out loud.")
    print("pipebuild demo complete")


if __name__ == "__main__":
    main()
