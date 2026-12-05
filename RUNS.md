# RUNS — pinned measurements for Course 13 narration

Every number below was produced by a real run of this repo's
code (captured 2026-12-05, from the tree `validate.py`
passes 47/47). The course narration is written from these
figures and no others: nothing may be narrated that was not
executed.

## The frozen exam

- 96 document cases: 64 golden + 32 held-back,
  8 document types × 12; 336 pages across the exam
  (218 on the golden set).
- SHA-256: `52cd9da947c07d63d899f25d774ae3819394ee15f31bcfc0b55ae9547ada2dbd`
- 63 of 96 cases carry page defects. Defect census (all 96):
  skew 19, glare 19, low contrast 20, handwriting 21,
  stamp over text 24.
- 7 routing desks; 2 have no named owner
  (identity-verification, auto-claims).

## Lab 1 — doccommon (tour of the estate)

- Unaided on the golden exam: straight-through 0.297,
  field accuracy 0.820, CER 0.036, misroute 0.125.
- Engineered: straight-through 0.656, field accuracy
  0.938, CER 0.013, misroute 0.031.

## Lab 2 — docgap (the gap, golden exam)

- Unaided: straight-through 0.297, field acc 0.820,
  CER 0.036, misroute 0.125, escaped 0.703.
- Engineered: straight-through 0.656, field acc 0.938,
  CER 0.013, misroute 0.031, escaped 0.109.
  Gap: straight-through +0.359.
- Ablations of engineered: minus imaging pass →
  straight-through 0.484, CER 0.028; minus trained routing
  → misroute 0.125, escaped 0.203; minus rules + gating →
  escaped 0.344; minus reader quality → straight-through
  0.578, field acc 0.914.

## Lab 3 — pipebuild (pipeline contracts, golden)

- As found: 64/64 accounted, 19 filed clean, 45 filed
  dirty, 0 reviewed, 8 misrouted.
- Built: 64/64 accounted, 42 filed clean, 7 filed dirty,
  15 sent to review, 2 misrouted.

## Lab 4 — imageprep (the image gate, golden)

- CER raw 0.028 → 0.013 after the imaging pass (reader
  quality 0.88 throughout this lab).
- Gate at weighted load 0.34: 5 of 64 packets rejected for
  rescan; the rejected packets' raw CER was 0.116 alone.
- Accepted packets after the pass: CER 0.012.

## Lab 5 — ocrbench (recognition, golden)

- Quality sweep (CER / field accuracy, raw → with pass):
  0.45: 0.036/0.820 → 0.023/0.885; 0.65: 0.033/0.839 →
  0.018/0.914; 0.80: 0.030/0.852 → 0.013/0.932;
  0.88: 0.028/0.867 → 0.013/0.938.
- CER by defect (unaided → engineered): skew 0.046 →
  0.020; glare 0.073 → 0.015; low contrast 0.049 → 0.027;
  handwriting 0.057 → 0.020; stamp over text 0.070 → 0.018.

## Lab 6 — classroute (classification and routing)

- Golden: naive misroutes 8/64 (0.125), trained 2/64
  (0.031). Held-back: naive 3/32 (0.094), trained 1/32
  (0.031).
- Damaged packets (41): naive 5, trained 2. Clean packets
  (23): naive 3, trained 0.

## Lab 7 — extractlab (fields and tables, golden)

- Field accuracy by kind, unaided → engineered: amounts
  61/72 (0.847) → 68/72 (0.944); dates 81/96 (0.844) →
  92/96 (0.958); ids 73/88 (0.830) → 83/88 (0.943);
  names 100/128 (0.781) → 117/128 (0.914).
- Repair tables that add up: unaided 6/8, engineered 8/8.

## Lab 8 — rulecheck (the second reader, golden)

- Unaided extractions: 42/64 packets carry a wrong field;
  rules flag 14, catching 14 of the dirty packets, 0 false
  alarms. Flags: date_order 5, unparseable 7, id_format 2.
- Engineered extractions: 21/64 dirty; rules flag 4,
  catching 4, 0 false alarms.

## Lab 9 — reviewq (the review queue, golden)

- Review nothing: queue 0, escaped 45, 45 human touches,
  1,125 minutes, straight-through 0.297.
- Review everything: queue 64, escaped 0, 64 touches,
  256 minutes, straight-through 0.000.
- Confidence gate only: queue 14, escaped 8, 22 touches,
  256 minutes. Confidence + rules (built): queue 15,
  escaped 7, 22 touches, 235 minutes, straight-through
  0.656.

## Lab 10 — confscore (calibration and audit, golden)

- Calibration: confidence 0.9–1.0 bin → 41/42 packets
  fully correct (0.976); lower bins fall away steeply.
- Threshold sweep (straight-through / escaped): gate 0.70
  → 0.656/0.266; 0.80 → 0.656/0.203; 0.85 → 0.656/0.109;
  0.90 → 0.641/0.016; 0.95 → 0.594/0.016.
- Operating point chosen under the 0.12 escaped ceiling:
  gate 0.85 — straight-through 0.656 at escaped 0.109.
- Audit: sampled 20 auto-filed packets, 2 carried an error.

## Lab 11 — costpage (the cost ledger, 12,000 packets/month)

- Unaided: OCR $449.62, review $0.00, rework $53,990.40,
  storage $240.00 — total $54,680.03, $4.557 per packet.
- Engineered: OCR $449.62, imaging pass $163.50, review
  $5,194.80, rework $8,371.20, storage $240.00 — total
  $14,419.12, $1.202 per packet.
- Engineering cuts the bill by $40,260.90/month.

## Lab 12 — docstack (the full build)

- Golden: straight-through 0.656 (unaided 0.297), field
  accuracy 0.938, CER 0.013, misroute 0.031, escaped
  0.109. Held-back: straight-through 0.562, field
  accuracy 0.917, misroute 0.031.
- Image gate: 5 of 64 rejected for rescan; accepted CER
  0.012. Ledger: $14,419.12/month engineered against
  $54,680.03 as found.

## Lab 13 — docstack review (the capstone verdict)

- Grades: correctness PASS (straight-through 0.656 over
  unaided 0.297; field accuracy 0.938); routing PASS
  (misroute 0.031 against 0.125); cost PASS ($1.202 a
  packet against $4.557); compliance MID (retention
  unconfigured at medical-review and auto-claims;
  redaction off at financial-review and auto-claims);
  lifecycle MID (2 of 7 desks unowned:
  identity-verification, auto-claims).
- READINESS VERDICT: HOLD — computed from the grades,
  never asserted. The engineering passes; the estate
  does not — yet.
