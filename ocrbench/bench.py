#!/usr/bin/env python3
"""ocrbench — benchmark recognition on hard pages (Lab 5).

Recognition is a measurement, not a vibe. Four reader
quality settings, with and without the imaging pass, scored
on the frozen exam; then the same two readers scored per
defect, so 'hard pages' stops being one number.
Run: python3 -m ocrbench
"""
import doccommon as dc


def _score(cases, quality, prep):
    w = t = fr = ft = 0
    for c in cases:
        ext, cw, ct = dc.simulate_ocr(c, quality, prep)
        w += cw; t += ct
        fr += sum(1 for f, v in c["fields"].items() if ext[f] == v)
        ft += len(c["fields"])
    return round(w / t, 3), round(fr / ft, 3)


def main():
    print("lab 5: first, the failure — one reader, every page, no questions")
    cer, fa = _score(dc.GOLDEN, 0.45, False)
    print(f"as found (quality 0.45, no pass): CER {cer:.3f}, "
          f"field accuracy {fa:.3f}")
    print("reader quality sweep on the golden exam (CER / field acc):")
    for q in (0.45, 0.65, 0.80, 0.88):
        cer_r, fa_r = _score(dc.GOLDEN, q, False)
        cer_p, fa_p = _score(dc.GOLDEN, q, True)
        print(f"  quality {q:.2f}: raw {cer_r:.3f} / {fa_r:.3f}   "
              f"with imaging pass {cer_p:.3f} / {fa_p:.3f}")
    print("CER by defect (cases carrying the defect, golden):")
    for d in dc.DEFECTS:
        sub = [c for c in dc.GOLDEN if d in c["defects"]]
        cer_r, _ = _score(sub, 0.45, False)
        cer_p, _ = _score(sub, 0.88, True)
        print(f"  {d:<16} {len(sub):>2} cases   unaided {cer_r:.3f} "
              f"-> engineered {cer_p:.3f}")
    print("reading: quality buys accuracy everywhere; the pass")
    print("buys it exactly where the damage is.")
    print("ocrbench demo complete")


if __name__ == "__main__":
    main()
