#!/usr/bin/env python3
"""imageprep — gate the image quality (Lab 4).

The scan is the first model. This lab scores every page's
defect load, runs the imaging pass (deskew, deglare,
contrast), and puts a gate in front of the reader: packets
whose pages are too damaged are rejected for rescan at
intake — cheaply — instead of being misread expensively.
Run: python3 -m imageprep
"""
import doccommon as dc

GATE_THRESHOLD = 0.34  # weighted defect load at/above -> rescan


def defect_load(case):
    return round(sum(dc.DEFECT_WEIGHT[d] * s
                     for d, s in case["defects"].items()), 3)


def gate_stats(cases, quality=0.88):
    accepted = [c for c in cases if defect_load(c) < GATE_THRESHOLD]
    rejected = [c for c in cases if defect_load(c) >= GATE_THRESHOLD]
    def cer(sub, prep):
        w = t = 0
        for c in sub:
            _, cw, ct = dc.simulate_ocr(c, quality, prep)
            w += cw; t += ct
        return round(w / t, 3) if t else 0.0
    return {
        "accepted": len(accepted), "rejected": len(rejected),
        "cer_raw_all": cer(cases, False),
        "cer_prep_all": cer(cases, True),
        "cer_prep_accepted": cer(accepted, True),
        "cer_raw_rejected": cer(rejected, False),
    }


def main():
    print("lab 4: first, the failure — damaged pages read as-is")
    s = gate_stats(dc.GOLDEN)
    print(f"golden exam: CER raw {s['cer_raw_all']:.3f} -> "
          f"after imaging pass {s['cer_prep_all']:.3f}")
    print(f"gate at load {GATE_THRESHOLD}: {s['rejected']} of "
          f"{s['accepted'] + s['rejected']} packets rejected for rescan")
    print(f"the rejected packets were the poison: raw CER "
          f"{s['cer_raw_rejected']:.3f} on them alone")
    print(f"accepted packets after the pass: CER "
          f"{s['cer_prep_accepted']:.3f}")
    print("reading: reject early, at intake prices — a rescan")
    print("costs a minute; a misread total costs a claim.")
    print("imageprep demo complete")


if __name__ == "__main__":
    main()
