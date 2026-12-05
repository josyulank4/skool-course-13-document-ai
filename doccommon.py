#!/usr/bin/env python3
"""Shared fixture for the Skool Course 13 companion repo.

One fictional claims back office — Meridian Mutual — and the
document desk at the heart of it. Everything the labs share
lives here: the frozen exam of document cases (the exam no
lab edit may study for), the routing desks as they were
found, the deterministic stand-in for the OCR reader, the
pipeline configurations, and the rate card.

The reader is deliberately a *stand-in*: a real OCR engine
is none of deterministic, shippable in a student repo, or
free of charge — and none of that is what the course teaches.
What the course teaches is the engineering around the reader
— imaging gates, classification contracts, extraction,
business rules, review queues, calibration, ledgers — and
every one of those mechanics is computed here for real, from
the frozen cases, at run time. Change a configuration and the
numbers move the way the course says they move; nothing is
printed that was not computed.

The simulation obeys one discipline the whole course leans
on: common random numbers. Every random draw belongs to a
case (seeded from the case id, the field and the character
position), never to a configuration. Two configurations read
the *same* case through the *same* draws, so any difference
in their scores is the configuration's doing, not luck's.

Stdlib only. Offline. Deterministic: same inputs, same
outputs, on any machine.
"""

import hashlib
import json
import random
import sys
from dataclasses import dataclass

# ------------------------------------------------------------------
# The frozen exam of document cases
# ------------------------------------------------------------------

DOC_TYPES = ["claim_form", "invoice", "medical_bill", "id_proof",
             "bank_statement", "police_report", "repair_estimate",
             "discharge_summary"]

# The desk each document type belongs at. Routing is a
# contract: a document at the wrong desk is work done twice.
ROUTE_DESK = {
    "claim_form": "claims-intake",
    "invoice": "accounts-payable",
    "medical_bill": "medical-review",
    "id_proof": "identity-verification",
    "bank_statement": "financial-review",
    "police_report": "claims-investigation",
    "repair_estimate": "auto-claims",
    "discharge_summary": "medical-review",
}
DESKS = sorted(set(ROUTE_DESK.values()))

DEFECTS = ["skew", "glare", "low_contrast", "handwriting",
           "stamp_over_text"]

# How much each defect, per severity point, raises the chance
# that any given character is misread before engine quality
# is applied. Handwriting is the heavy one; a stamp across
# the text is close behind.
DEFECT_WEIGHT = {
    "skew": 0.045,
    "glare": 0.055,
    "low_contrast": 0.050,
    "handwriting": 0.085,
    "stamp_over_text": 0.075,
}

_FIRST = ["Asha", "Ravi", "Meera", "Kiran", "Divya", "Arun",
          "Lakshmi", "Vikram", "Priya", "Nikhil", "Ananya",
          "Rohan", "Kavya", "Sanjay", "Ishita", "Manoj"]
_LAST = ["Sharma", "Patel", "Reddy", "Iyer", "Khan", "Das",
         "Menon", "Rao", "Gupta", "Nair", "Kulkarni", "Bose"]
_VENDORS = ["Northgate Supplies", "PixelWorks Ltd",
            "Crescent Logistics", "BluePeak Services",
            "Harbor Office Co", "Summit Print Group"]
_PROVIDERS = ["CityCare Hospital", "Sunrise Clinic",
              "Meridian Diagnostics", "Lakeview Medical"]
_SHOPS = ["AutoFix Garage", "Prime Motors Workshop",
          "City Auto Works", "RapidRepair Centre"]
_BANKS = ["Meridian Bank", "Union Trust Bank",
          "First National Bank"]
_DIAGNOSES = ["S22.3", "M54.5", "J18.9", "K35.8", "I10",
              "E11.9", "S83.5", "N39.0"]
_AUTHORITIES = ["UIDAI", "Passport Office", "Transport Dept",
                 "Electoral Commission"]


def _name(rng):
    return f"{rng.choice(_FIRST)} {rng.choice(_LAST)}"


def _date(rng, start_day, span):
    """A deterministic ISO date in 2025-2026."""
    day = start_day + rng.randrange(span)
    y = 2025 + day // 365
    d = day % 365
    m = d // 31 + 1
    dd = d % 28 + 1
    return f"{y:04d}-{m:02d}-{dd:02d}"


def _money(rng, lo, hi):
    return rng.randrange(lo, hi)


def _fields_for(doc_type, rng, idx):
    """Field-level ground truth, appropriate to the type."""
    if doc_type == "claim_form":
        inc = _date(rng, 10, 300)
        return {
            "claimant_name": _name(rng),
            "policy_number": f"MM-POL-{41000 + idx * 37}",
            "incident_date": inc,
            "claim_date": _date(rng, 320, 40),
            "claim_amount": str(_money(rng, 400, 48000)),
            "phone": f"98{rng.randrange(10000000, 99999999)}",
        }
    if doc_type == "invoice":
        total = _money(rng, 900, 90000)
        return {
            "vendor_name": rng.choice(_VENDORS),
            "invoice_number": f"INV-2025-{7000 + idx * 53}",
            "invoice_date": _date(rng, 20, 300),
            "due_date": _date(rng, 330, 30),
            "total_amount": str(total),
            "tax_amount": str(round(total * 0.18)),
        }
    if doc_type == "medical_bill":
        return {
            "patient_name": _name(rng),
            "patient_id": f"PAT-{22000 + idx * 41}",
            "provider_name": rng.choice(_PROVIDERS),
            "service_date": _date(rng, 30, 300),
            "diagnosis_code": rng.choice(_DIAGNOSES),
            "billed_amount": str(_money(rng, 600, 75000)),
        }
    if doc_type == "id_proof":
        return {
            "full_name": _name(rng),
            "id_number": f"ID-{rng.randrange(1000, 9999)}-"
                         f"{rng.randrange(1000, 9999)}",
            "date_of_birth": _date(rng, -9000, 4000).replace("2025", "19" + str(60 + idx % 40)).replace("2026", "19" + str(60 + idx % 40)) if False else f"19{60 + idx % 40:02d}-{idx % 12 + 1:02d}-{idx % 28 + 1:02d}",
            "expiry_date": f"203{idx % 6}-{idx % 12 + 1:02d}-{idx % 28 + 1:02d}",
            "issuing_authority": rng.choice(_AUTHORITIES),
        }
    if doc_type == "bank_statement":
        opening = _money(rng, 5000, 400000)
        closing = opening + rng.randrange(-20000, 60000)
        return {
            "account_holder": _name(rng),
            "account_number": f"AC-{rng.randrange(10**8, 10**9)}",
            "bank_name": rng.choice(_BANKS),
            "statement_date": _date(rng, 40, 300),
            "opening_balance": str(opening),
            "closing_balance": str(closing),
        }
    if doc_type == "police_report":
        return {
            "complainant_name": _name(rng),
            "report_number": f"PR-2025-{3100 + idx * 29}",
            "incident_date": _date(rng, 15, 300),
            "location": rng.choice(["MG Road", "Lake District",
                                    "Northgate Junction",
                                    "Old Town Market",
                                    "Harbor Bridge"]),
            "officer_name": _name(rng),
            "case_status": rng.choice(["filed", "under_review",
                                       "closed"]),
        }
    if doc_type == "repair_estimate":
        labour = _money(rng, 800, 18000)
        parts = _money(rng, 1200, 42000)
        return {
            "shop_name": rng.choice(_SHOPS),
            "estimate_number": f"EST-{5100 + idx * 31}",
            "estimate_date": _date(rng, 25, 300),
            "vehicle_plate": f"TS{idx % 30 + 1:02d}AB{rng.randrange(1000, 9999)}",
            "labour_cost": str(labour),
            "parts_cost": str(parts),
            "total_cost": str(labour + parts),
        }
    # discharge_summary
    adm = _date(rng, 20, 280)
    return {
        "patient_name": _name(rng),
        "patient_id": f"PAT-{22000 + idx * 41}",
        "admission_date": adm,
        "discharge_date": _date(rng, 330, 30),
        "diagnosis_code": rng.choice(_DIAGNOSES),
        "attending_doctor": "Dr " + _name(rng),
    }


def _defects_for(rng, idx):
    """Injected page-quality defects: flags + severity 1-3.

    Roughly a third of cases arrive clean; the rest carry one
    to three defects. The pattern is fixed by the case index,
    so the exam's difficulty is part of the exam.
    """
    defects = {}
    roll = rng.random()
    if roll < 0.34:
        return defects
    n = 1 if roll < 0.68 else (2 if roll < 0.90 else 3)
    for d in rng.sample(DEFECTS, n):
        defects[d] = rng.choice([1, 1, 2, 2, 3])
    return defects


def _build_cases():
    cases = []
    serial = 0
    for t_idx, doc_type in enumerate(DOC_TYPES):
        for i in range(12):
            serial += 1
            rng = random.Random(20261205 + t_idx * 1000 + i)
            cases.append({
                "case_id": f"MM-{serial:03d}",
                "doc_type": doc_type,
                "pages": 1 + (i * 7 + t_idx) % 6,
                "fields": _fields_for(doc_type, rng, i + 1),
                "defects": _defects_for(rng, i),
                "route_desk": ROUTE_DESK[doc_type],
                "split": "golden" if i < 8 else "held_back",
            })
    return cases


CASES = _build_cases()
GOLDEN = [c for c in CASES if c["split"] == "golden"]
HELD_BACK = [c for c in CASES if c["split"] == "held_back"]


def exam_canonical():
    return json.dumps(CASES, sort_keys=True,
                      separators=(",", ":"))


def exam_sha():
    return hashlib.sha256(exam_canonical().encode()).hexdigest()


# ------------------------------------------------------------------
# The desks as found (the estate the capstone must grade)
# ------------------------------------------------------------------

# desk -> (owner, redaction_enforced, retention_configured)
ESTATE = {
    "claims-intake": ("a.patel", True, True),
    "accounts-payable": ("r.iyer", True, True),
    "medical-review": ("s.menon", True, False),
    "identity-verification": (None, True, True),
    "financial-review": ("k.das", False, True),
    "claims-investigation": ("v.rao", True, True),
    "auto-claims": (None, False, False),
}

# Fields that must never be shown outside their owning desk.
PII_FIELDS = {"id_number", "date_of_birth", "account_number",
              "patient_id", "phone"}

# ------------------------------------------------------------------
# The deterministic reader (OCR stand-in) and pipeline configs
# ------------------------------------------------------------------

_CONFUSABLE = {"0": "O", "1": "l", "5": "S", "8": "B", "2": "Z",
               "6": "G", "9": "g", "O": "0", "l": "1", "S": "5"}


def _draw(case_id, *parts):
    """One uniform draw that belongs to the case, never the
    configuration (common random numbers)."""
    key = "|".join([case_id] + [str(p) for p in parts])
    seed = int(hashlib.sha256(key.encode()).hexdigest()[:12], 16)
    return random.Random(seed).random()


def _field_error_p(case, field, quality, preprocessing):
    """Chance the reader garbles one field of one case.

    OCR failures cluster: a field on a damaged page is read
    cleanly or garbled whole, rarely sprinkled. So the unit
    of failure here is the field, driven by the case's defect
    load and the engine's quality parameter."""
    p = 0.015 + 0.11 * (1.0 - quality)
    defect_part = 0.0
    for defect, sev in case["defects"].items():
        w = DEFECT_WEIGHT[defect]
        if defect == "handwriting" and not any(
                k in field for k in ("name", "location",
                                     "officer", "doctor", "holder")):
            w *= 0.45  # handwriting hurts hand-written fields most
        defect_part += w * sev
    if preprocessing:
        defect_part *= 0.38  # deskew / deglare / contrast pass
    return min(p + defect_part, 0.85)


def simulate_ocr(case, quality, preprocessing=False):
    """'Read' a case. Returns (extracted_fields, chars_wrong,
    chars_total). Whether a field fails is decided by a draw
    that belongs to the case and the field — never to the
    configuration — so a better engine fails on a subset of
    the fields a worse engine fails on (common random
    numbers), and a failed field is garbled at the same
    positions whoever reads it."""
    extracted = {}
    wrong = total = 0
    for field, truth in case["fields"].items():
        p = _field_error_p(case, field, quality, preprocessing)
        u = _draw(case["case_id"], field, "fieldfail")
        if u >= p or len(truth) < 2:
            extracted[field] = truth
            total += len(truth)
            continue
        sev = sum(case["defects"].values())
        k = 1 + int(_draw(case["case_id"], field, "howmany")
                    * 3) + (1 if sev >= 5 else 0)
        k = min(k, max(1, len(truth) // 2))
        chars = list(truth)
        positions = sorted(
            {int(_draw(case["case_id"], field, "pos", j)
                 * len(truth)) for j in range(k * 2)})[:k]
        for pos in positions:
            ch = chars[pos]
            if not ch.isalnum():
                continue
            total += 0  # counted below with the field
            if ch in _CONFUSABLE:
                chars[pos] = _CONFUSABLE[ch]
            else:
                pool = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
                pick = int(_draw(case["case_id"], field, pos,
                                 "pick") * len(pool))
                chars[pos] = pool[pick]
            wrong += 1
        total += len(truth)
        extracted[field] = "".join(chars)
    return extracted, wrong, total


@dataclass(frozen=True)
class EngineConfig:
    name: str
    quality: float = 0.45          # reader quality parameter
    preprocessing: bool = False    # imaging pass before reading
    routing: str = "naive"         # naive | trained
    rules: bool = False            # business-rule second reader
    confidence_threshold: float = 0.0  # below -> human review


UNAIDED = EngineConfig("unaided", quality=0.45)
ENGINEERED = EngineConfig("engineered", quality=0.88,
                          preprocessing=True, routing="trained",
                          rules=True, confidence_threshold=0.85)


def classify(case, config):
    """Route a case. The naive router is confused by damaged
    pages; the trained router reads layout, not just text, so
    defects cost it far less. The draw belongs to the case."""
    sev = sum(case["defects"].values())
    if config.routing == "trained":
        p_mis = 0.008 + 0.004 * sev
    else:
        p_mis = 0.055 + 0.030 * sev
    u = _draw(case["case_id"], "route")
    if u >= p_mis:
        return case["route_desk"], True
    others = [d for d in DESKS if d != case["route_desk"]]
    k = int(_draw(case["case_id"], "wrongdesk") * len(others))
    return others[k], False


def case_confidence(case, config, field_accuracy_case):
    """The reader's self-reported confidence for one case:
    mostly its measured accuracy, pulled down by defect load,
    through a draw that belongs to the case."""
    sev = sum(case["defects"].values())
    jitter = (_draw(case["case_id"], "conf") - 0.5) * 0.10
    conf = field_accuracy_case - 0.018 * sev + jitter
    if config.preprocessing:
        conf += 0.03
    return max(0.05, min(0.99, conf))


def decide(case, config):
    """Run one case through one configuration end to end."""
    extracted, wrong, total = simulate_ocr(
        case, config.quality, config.preprocessing)
    fields_total = len(case["fields"])
    fields_right = sum(1 for f, t in case["fields"].items()
                       if extracted[f] == t)
    fa = fields_right / fields_total
    desk, routed_right = classify(case, config)
    conf = case_confidence(case, config, fa)
    rule_flags = validate_rules(case, extracted) if config.rules else []
    # The review decision is made from what the system can
    # see — its own confidence and its rule flags — never
    # from the ground truth it cannot see.
    review = (config.confidence_threshold > 0
              and (conf < config.confidence_threshold
                   or bool(rule_flags)))
    straight = (fields_right == fields_total and routed_right
                and not review)
    return {
        "case_id": case["case_id"], "extracted": extracted,
        "fields_right": fields_right, "fields_total": fields_total,
        "field_accuracy": fa, "chars_wrong": wrong,
        "chars_total": total, "desk": desk,
        "routed_right": routed_right, "confidence": conf,
        "rule_flags": rule_flags, "straight_through": straight,
        "sent_to_review": review,
        # an error that leaves the building: auto-filed, wrong
        "escaped_error": (not straight and not review
                          and (fields_right < fields_total
                               or not routed_right)),
    }


def validate_rules(case, extracted):
    """Business rules — the second reader. Returns flag names.
    Rules read the *extracted* values, exactly as a production
    rule engine would, and compare them against each other."""
    flags = []
    f = extracted
    t = case["doc_type"]
    try:
        if t == "repair_estimate":
            if int(f["labour_cost"]) + int(f["parts_cost"]) \
                    != int(f["total_cost"]):
                flags.append("total_mismatch")
        if t == "bank_statement":
            if int(f["closing_balance"]) < 0:
                flags.append("negative_balance")
        if t == "claim_form":
            if f["incident_date"] > f["claim_date"]:
                flags.append("date_order")
            if int(f["claim_amount"]) <= 0:
                flags.append("amount_positive")
        if t == "invoice":
            if f["invoice_date"] > f["due_date"]:
                flags.append("date_order")
            if int(f["total_amount"]) <= 0:
                flags.append("amount_positive")
        if t == "discharge_summary":
            if f["admission_date"] > f["discharge_date"]:
                flags.append("date_order")
        if t == "id_proof":
            parts = f["id_number"].split("-")
            if len(parts) != 3 or parts[0] != "ID":
                flags.append("id_format")
    except (ValueError, KeyError):
        flags.append("unparseable")
    return flags


def run_exam(cases, config):
    rows = [decide(c, config) for c in cases]
    n = len(rows)
    chars_w = sum(r["chars_wrong"] for r in rows)
    chars_t = sum(r["chars_total"] for r in rows)
    fields_r = sum(r["fields_right"] for r in rows)
    fields_t = sum(r["fields_total"] for r in rows)
    return {
        "rows": rows, "n": n,
        "field_accuracy": round(fields_r / fields_t, 3),
        "cer": round(chars_w / chars_t, 3),
        "misroute_rate": round(
            sum(1 for r in rows if not r["routed_right"]) / n, 3),
        "straight_through_rate": round(
            sum(1 for r in rows if r["straight_through"]) / n, 3),
        "review_rate": round(
            sum(1 for r in rows if r["sent_to_review"]) / n, 3),
        "escaped_error_rate": round(
            sum(1 for r in rows if r["escaped_error"]) / n, 3),
        "mean_confidence": round(
            sum(r["confidence"] for r in rows) / n, 3),
    }


# ------------------------------------------------------------------
# The rate card (per packet, USD)
# ------------------------------------------------------------------

RATE_CARD = {
    "ocr_per_page": 0.011,        # reader, per page
    "preprocess_per_page": 0.004,  # imaging pass, per page
    "review_per_packet": 1.85,    # a human reads the packet
    "rework_per_packet": 6.40,    # an escaped error, found late
    "storage_per_packet": 0.02,
}
MONTHLY_PACKETS = 12000  # the desk's real monthly volume


def tour():
    print("doc-tour: one claims desk, one document estate, "
          "read honestly")
    print(f"frozen exam: {len(CASES)} cases "
          f"({len(GOLDEN)} golden + {len(HELD_BACK)} held-back), "
          f"{len(DOC_TYPES)} document types x 12")
    print(f"exam sha-256: {exam_sha()}")
    print(f"pages across the exam: {sum(c['pages'] for c in CASES)}")
    defective = sum(1 for c in CASES if c["defects"])
    print(f"cases carrying page defects: {defective}/{len(CASES)}")
    for d in DEFECTS:
        n = sum(1 for c in CASES if d in c["defects"])
        print(f"  defect {d:<16} {n} cases")
    print(f"routing desks: {len(DESKS)} ({', '.join(DESKS)})")
    unowned = [d for d, (o, _, _) in ESTATE.items() if o is None]
    print(f"desks with no named owner: {len(unowned)} {unowned}")
    base = run_exam(GOLDEN, UNAIDED)
    eng = run_exam(GOLDEN, ENGINEERED)
    print(f"unaided on the golden exam: straight-through "
          f"{base['straight_through_rate']:.3f}, field accuracy "
          f"{base['field_accuracy']:.3f}, CER {base['cer']:.3f}, "
          f"misroute {base['misroute_rate']:.3f}")
    print(f"engineered: straight-through "
          f"{eng['straight_through_rate']:.3f}, field accuracy "
          f"{eng['field_accuracy']:.3f}, CER {eng['cer']:.3f}, "
          f"misroute {eng['misroute_rate']:.3f}")
    print("doccommon demo complete")


def main(argv):
    if "--fingerprint" in argv:
        print(exam_sha())
        return 0
    tour()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
