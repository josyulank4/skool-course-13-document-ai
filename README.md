# Document AI in Production — companion code

The companion repository for **Skool Course 13: Document AI
in Production** (AISoltrics Technologies). Every hands-on
lab in the course runs against this code, on one shared
fixture: the Meridian Mutual document desk — a claims back
office receiving document packets all day — with its frozen
exam of document cases: the exam no lab edit is allowed to
study for.

Stdlib-only Python. No network, no API keys, no OCR vendor:
the reader in `doccommon.py` is a deterministic stand-in, so
every number the course quotes reproduces exactly, on any
machine, forever. What is being taught is the engineering
*around* the reader — imaging gates, routing contracts,
extraction, business rules, review queues, calibration,
ledgers — and all of that is computed for real.

## The frozen exam

- 96 document cases: 64 golden + 32 held-back,
  8 document types × 12 (claim forms, invoices, medical
  bills, ID proofs, bank statements, police reports,
  repair estimates, discharge summaries).
- Each case carries field-level ground truth, injected
  page-quality defects (skew, glare, low contrast,
  handwriting, stamp over text — as flags with severity),
  and its correct routing desk.
- SHA-256 of the canonical case data:
  `52cd9da947c07d63d899f25d774ae3819394ee15f31bcfc0b55ae9547ada2dbd`
  (verify: `python3 doccommon.py --fingerprint`)

## Layout

- `doccommon.py` — the shared fixture: the frozen exam,
  the desks as found, the deterministic reader, the
  pipeline configurations, the business rules, the rate
  card. Lab 1 tours it: `python3 doccommon.py`.
- Eleven packages, one per mechanic: `docgap` (measure
  the gap), `pipebuild` (the pipeline and its contracts),
  `imageprep` (the image-quality gate), `ocrbench`
  (recognition benchmarks), `classroute` (classification
  and routing), `extractlab` (fields and tables),
  `rulecheck` (the second reader), `reviewq` (the review
  queue), `confscore` (calibration and audit), `costpage`
  (the cost ledger), `docstack` (the capstone, Labs 12–13).
- `labs/lab-01` … `labs/lab-13` — the thirteen lab
  programs, in course order. Each shows its failure first,
  then the fix.
- `validate.py` — runs everything and checks the taught
  numbers against the produced numbers (47 checks).
- `RUNS.md` — the pinned measurements the course narration
  is written from, captured from real runs of this code.

## Run it

```bash
python3 validate.py            # the whole repo, checked
python3 doccommon.py           # Lab 1: tour the estate
python3 -m docgap              # any package demo
python3 -m docstack review     # Lab 13: the capstone review
python3 labs/lab-01/demo.py    # any lab, in course order
```

Every program is deterministic: run it twice, get the same
numbers. The simulation uses common random numbers — every
draw belongs to a case, never to a configuration — so two
configurations are always compared on identical draws.

## Tags

Each lab has two checkpoints: `lab-NN-start` (the repo as
the lab begins) and `lab-NN` (the lab's finished state).
Work a lab at its start tag; check your result at its
finish tag.

© 2026 AISoltrics Technologies Inc. All rights reserved.
