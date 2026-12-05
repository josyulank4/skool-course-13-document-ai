#!/usr/bin/env python3
"""validate.py — the companion repo's own checker.

Runs every package and every lab program for real, and
checks the numbers the course teaches against the numbers
the code produces. If a check fails, the course and the
code disagree, and one of them is wrong — that is the point
of running it. Usage: python3 validate.py (from the repo
root). Exit code 0 only when every check passes.
"""

import ast
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CHECKS = 0
FAILURES = []

EXAM_SHA = ("52cd9da947c07d63d899f25d774ae3819394ee15"
            "f31bcfc0b55ae9547ada2dbd")

PACKAGES = ["docgap", "pipebuild", "imageprep", "ocrbench",
            "classroute", "extractlab", "rulecheck", "reviewq",
            "confscore", "costpage", "docstack"]

LOCAL_MODULES = set(PACKAGES) | {"doccommon", "validate"}


def check(name, ok, detail=""):
    global CHECKS
    CHECKS += 1
    print(f"[{'PASS' if ok else 'FAIL'}] {name}"
          + (f" — {detail}" if detail else ""))
    if not ok:
        FAILURES.append(name)


def run(args):
    r = subprocess.run([sys.executable] + args,
                       capture_output=True, text=True, cwd=ROOT)
    return r.returncode, r.stdout


def last_line(out):
    lines = [l for l in out.splitlines() if l.strip()]
    return lines[-1] if lines else ""


def main():
    import doccommon as dc

    # --- the frozen exam -------------------------------------
    check("frozen exam: 96 cases in total", len(dc.CASES) == 96)
    check("frozen exam: 64 golden cases", len(dc.GOLDEN) == 64)
    check("frozen exam: 32 held-back cases",
          len(dc.HELD_BACK) == 32)
    check("frozen exam: 8 document types x 12 cases",
          all(sum(1 for c in dc.CASES if c["doc_type"] == t) == 12
              for t in dc.DOC_TYPES))
    check("frozen exam: sha-256 pinned", dc.exam_sha() == EXAM_SHA,
          dc.exam_sha()[:12])
    rc, out = run(["doccommon.py", "--fingerprint"])
    check("fingerprint: --fingerprint run prints the pinned sha",
          rc == 0 and out.strip() == EXAM_SHA)
    check("cases: fields, route desk and page counts are sound",
          all(c["fields"] and 1 <= c["pages"] <= 6
              and c["route_desk"] == dc.ROUTE_DESK[c["doc_type"]]
              for c in dc.CASES))
    check("cases: defect flags and severities are valid",
          all(set(c["defects"]) <= set(dc.DEFECTS)
              and all(1 <= s <= 3 for s in c["defects"].values())
              for c in dc.CASES))

    def failed_fields(case, config):
        ext, _, _ = dc.simulate_ocr(case, config.quality,
                                    config.preprocessing)
        return {f for f, t in case["fields"].items()
                if ext[f] != t}

    check("common random numbers: engineered failures are a "
          "subset of unaided failures, case by case",
          all(failed_fields(c, dc.ENGINEERED)
              <= failed_fields(c, dc.UNAIDED) for c in dc.GOLDEN))

    unaided = dc.run_exam(dc.GOLDEN, dc.UNAIDED)
    eng = dc.run_exam(dc.GOLDEN, dc.ENGINEERED)
    check("the gap is real (engineered field accuracy higher)",
          eng["field_accuracy"] > unaided["field_accuracy"],
          f"{unaided['field_accuracy']} -> {eng['field_accuracy']}")
    check("the gap is real (engineered CER lower)",
          eng["cer"] < unaided["cer"],
          f"{unaided['cer']} -> {eng['cer']}")
    check("the gap is real (engineered straight-through higher)",
          eng["straight_through_rate"]
          > unaided["straight_through_rate"],
          f"{unaided['straight_through_rate']} -> "
          f"{eng['straight_through_rate']}")
    check("the gap is real (engineered misroute lower)",
          eng["misroute_rate"] < unaided["misroute_rate"],
          f"{unaided['misroute_rate']} -> {eng['misroute_rate']}")
    check("the gap is real (engineered escaped errors lower)",
          eng["escaped_error_rate"] < unaided["escaped_error_rate"],
          f"{unaided['escaped_error_rate']} -> "
          f"{eng['escaped_error_rate']}")

    # --- the labs' pinned comparisons -------------------------
    from imageprep.prep import gate_stats
    g = gate_stats(dc.GOLDEN)
    check("image gate: rejects the poison and cleans the rest",
          g["rejected"] > 0
          and g["cer_raw_rejected"] > g["cer_prep_all"]
          and g["cer_prep_accepted"] < g["cer_raw_all"],
          f"rejected {g['rejected']}, accepted CER "
          f"{g['cer_prep_accepted']}")
    from classroute.route import route_stats
    check("routing: trained misroutes fewer than naive (golden)",
          len(route_stats(dc.GOLDEN, "trained"))
          < len(route_stats(dc.GOLDEN, "naive")),
          f"{len(route_stats(dc.GOLDEN, 'naive'))} -> "
          f"{len(route_stats(dc.GOLDEN, 'trained'))}")
    from rulecheck.rules import rule_stats
    ru, re_ = rule_stats(dc.GOLDEN, dc.UNAIDED), \
        rule_stats(dc.GOLDEN, dc.ENGINEERED)
    check("rules: catch real errors on unaided reads, no false "
          "alarms, fewer flags once the reader improves",
          ru["caught"] >= 10 and ru["false_alarms"] == 0
          and re_["flagged"] < ru["flagged"],
          f"caught {ru['caught']}, flags {ru['flagged']} -> "
          f"{re_['flagged']}")
    from reviewq.queue import policy_stats, policies
    stats = {name: policy_stats(dc.GOLDEN, cfg)
             for name, cfg in policies()}
    built = stats["confidence + rules (built)"]
    check("review queue: built policy spends fewer human "
          "touches than both extremes",
          built["touches"] < stats["review nothing (as found)"]["touches"]
          and built["touches"] < stats["review everything"]["touches"],
          f"touches {built['touches']}")
    from confscore.calibrate import choose_operating_point
    op = choose_operating_point(dc.GOLDEN)
    check("calibration: an operating point exists under the "
          "escaped-error ceiling",
          op is not None and op[2] <= 0.12 and op[1] >= 0.60,
          f"gate {op[0]:.2f}, straight-through {op[1]:.3f}, "
          f"escaped {op[2]:.3f}" if op else "none")
    from costpage.ledger import monthly
    check("ledger: engineered costs less per packet than unaided",
          monthly(dc.ENGINEERED)["per_packet"]
          < monthly(dc.UNAIDED)["per_packet"],
          f"${monthly(dc.UNAIDED)['per_packet']:.3f} -> "
          f"${monthly(dc.ENGINEERED)['per_packet']:.3f}")
    from docstack.stack import build_report
    rep = build_report()
    check("capstone: report supports the computed verdict "
          "(engineering up, 2 desks unowned)",
          rep["exam"]["straight_through_rate"]
          > rep["unaided"]["straight_through_rate"]
          and len(rep["unowned"]) == 2)

    # --- every package runs -----------------------------------
    outputs = {}
    for pkg in PACKAGES:
        rc, out = run(["-m", pkg])
        outputs[pkg] = out
        check(f"package {pkg} runs, ends 'demo complete'",
              rc == 0 and last_line(out) == f"{pkg} demo complete")
    # --- determinism: identical second runs -------------------
    for pkg in PACKAGES:
        rc, out = run(["-m", pkg])
        check(f"package {pkg} is deterministic (run twice, "
              f"identical output)", rc == 0 and out == outputs[pkg])

    # --- capstone review, the tour, the lab programs ----------
    rc, out = run(["-m", "docstack", "review"])
    check("capstone review computes READINESS VERDICT: HOLD",
          rc == 0 and "READINESS VERDICT: HOLD" in out
          and last_line(out) == "docstack review complete")
    rc, out = run(["doccommon.py"])
    check("lab 1 tour runs and prints the fingerprint",
          rc == 0 and last_line(out) == "doccommon demo complete"
          and EXAM_SHA in out)
    labs_ok = True
    for n in range(1, 14):
        rc, out = run([f"labs/lab-{n:02d}/demo.py"])
        want = "docstack review complete" if n == 13 else \
            ("doccommon demo complete" if n == 1 else None)
        if rc != 0 or (want and last_line(out) != want) \
                or (not want and not last_line(out).endswith(
                        "demo complete")):
            labs_ok = False
    check("all 13 lab programs run end to end", labs_ok)

    # --- repo hygiene ------------------------------------------
    hygiene = True
    for fname in ("README.md", "RUNS.md"):
        path = os.path.join(ROOT, fname)
        if not os.path.exists(path) \
                or EXAM_SHA not in open(path).read():
            hygiene = False
    stdlib = set(sys.stdlib_module_names) | LOCAL_MODULES
    for dirpath, _, files in os.walk(ROOT):
        if "__pycache__" in dirpath:
            continue
        for f in files:
            if not f.endswith(".py"):
                continue
            tree = ast.parse(open(os.path.join(dirpath, f)).read())
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    mods = [a.name.split(".")[0] for a in node.names]
                elif isinstance(node, ast.ImportFrom):
                    if node.level:  # relative import: local
                        continue
                    mods = [(node.module or "").split(".")[0]]
                else:
                    continue
                if any(m and m not in stdlib for m in mods):
                    hygiene = False
    check("hygiene: README and RUNS carry the fingerprint; "
          "stdlib-only imports everywhere", hygiene)

    print(f"CHECKS: {CHECKS}, FAILURES: {len(FAILURES)}")
    if FAILURES:
        print("OVERALL: FAIL —", "; ".join(FAILURES))
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
