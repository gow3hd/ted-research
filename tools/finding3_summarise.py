r"""Summarise the Finding 3 sensitivity check into a GIT-TRACKED artifact.

`synthetic_dataset/` is not committed, so the sweep's eight JSONs cannot be the
sole basis for a number printed in the manuscript — nothing in git could restore
them. This writes `tools/finding3_pi050_measurement.json`, which IS tracked and
carries the fold means, the excess over the per-fold null, and the md5 of every
input file so the chain stays checkable.

Run from the repo root after the sweep:
    .\code\scripts\venv\Scripts\python.exe .\tools\finding3_summarise.py
"""
import hashlib
import json
import statistics as st
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
EFF = REPO / "synthetic_dataset" / "results" / "efficiency"
CANON = EFF / "calibration"
DIAG = EFF / "calibration_pi050_diagnostic"
OUT = REPO / "tools" / "finding3_pi050_measurement.json"

MODELS = ("baseline", "hubert")
STAGES = ("raw", "prior_corrected", "oracle_thresh")
METRICS = ("macro_f1", "error_f1", "error_recall")


def md5(p):
    return hashlib.md5(p.read_bytes()).hexdigest()


def load(d, expect_pi):
    files = sorted(d.glob("calibration_*_spk*.json"))
    if len(files) != 8:
        sys.exit(f"expected 8 files in {d}, found {len(files)}")
    out = {}
    for f in files:
        r = json.load(open(f, encoding="utf-8"))
        if r["pi_synth"] != expect_pi:
            sys.exit(f"{f.name}: pi_synth={r['pi_synth']}, expected {expect_pi}")
        out.setdefault(r["model"], {})[r["test_spk"]] = r
    return out, {f.name: md5(f) for f in files}


def fold_mean(byspk, stage, metric):
    return st.fmean([byspk[s][stage][metric] for s in sorted(byspk)])


def main():
    if not DIAG.exists():
        sys.exit(f"{DIAG} does not exist — run tools/sweep_pi050_diagnostic.py first.")
    canon, canon_md5 = load(CANON, 0.30)
    diag, diag_md5 = load(DIAG, 0.50)

    # Per-fold majority-class null (1-pi)/(2-pi), from the held-out speaker's own
    # prevalence. Identical in both sets — it depends on the labels, not on PI_SYNTH.
    nulls = {s: (1 - canon["baseline"][s]["pi_test"]) / (2 - canon["baseline"][s]["pi_test"])
             for s in sorted(canon["baseline"])}
    mean_null = st.fmean(nulls.values())

    res = {
        "what": "Statistics_Audit_Report.md Finding 3 sensitivity check",
        "canonical_pi_synth": 0.30,
        "diagnostic_pi_synth": 0.50,
        "per_fold_null": {k: round(v, 6) for k, v in nulls.items()},
        "mean_per_fold_null": round(mean_null, 6),
        "fold_means": {},
        "excess_over_mean_null": {},
        "raw_control": {},
        "inputs": {"canonical": canon_md5, "diagnostic": diag_md5},
    }

    for m in MODELS:
        res["fold_means"][m] = {}
        for stage in STAGES:
            res["fold_means"][m][stage] = {
                "pi030": {k: round(fold_mean(canon[m], stage, k), 6) for k in METRICS},
                "pi050": {k: round(fold_mean(diag[m], stage, k), 6) for k in METRICS},
            }
        res["excess_over_mean_null"][m] = {
            "prior_corrected_pi030": round(fold_mean(canon[m], "prior_corrected", "macro_f1") - mean_null, 6),
            "prior_corrected_pi050": round(fold_mean(diag[m], "prior_corrected", "macro_f1") - mean_null, 6),
            "oracle": round(fold_mean(canon[m], "oracle_thresh", "macro_f1") - mean_null, 6),
        }
        # THE CONTROL: `raw` is argmax@0.5 and cannot depend on PI_SYNTH. If it
        # moves, something other than the constant changed and nothing below is
        # interpretable.
        a = fold_mean(canon[m], "raw", "macro_f1")
        b = fold_mean(diag[m], "raw", "macro_f1")
        res["raw_control"][m] = {"pi030": round(a, 6), "pi050": round(b, 6),
                                 "identical": abs(a - b) < 1e-9}

    bad = [m for m in MODELS if not res["raw_control"][m]["identical"]]
    if bad:
        res["INVALID"] = (f"raw macro-F1 differs between the two runs for {bad}. "
                          f"raw does not depend on PI_SYNTH, so something other than "
                          f"that constant changed. Do not use these numbers.")

    OUT.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(f"{'arm':10s}{'stage':18s}{'mF1 .30':>9s}{'mF1 .50':>9s}"
          f"{'eF1 .30':>9s}{'eF1 .50':>9s}{'eRec .30':>10s}{'eRec .50':>10s}")
    for m in MODELS:
        for stage in STAGES:
            c = res["fold_means"][m][stage]["pi030"]
            d = res["fold_means"][m][stage]["pi050"]
            print(f"{m:10s}{stage:18s}{c['macro_f1']:9.4f}{d['macro_f1']:9.4f}"
                  f"{c['error_f1']:9.4f}{d['error_f1']:9.4f}"
                  f"{c['error_recall']:10.4f}{d['error_recall']:10.4f}")
    print(f"\nmean per-fold null = {mean_null:.4f}")
    for m in MODELS:
        e = res["excess_over_mean_null"][m]
        print(f"  {m:9s} excess over null: pi=.30 {e['prior_corrected_pi030']:+.4f} | "
              f"pi=.50 {e['prior_corrected_pi050']:+.4f} | oracle {e['oracle']:+.4f}")
    print(f"\nraw control: " + ", ".join(
        f"{m}={'IDENTICAL' if res['raw_control'][m]['identical'] else 'DIFFERS — INVALID'}"
        for m in MODELS))
    if bad:
        sys.exit("\n" + res["INVALID"])
    try:
        shown = OUT.relative_to(REPO)
    except ValueError:            # OUT overridden (test harness)
        shown = OUT
    print(f"\nwrote {shown}  (git-tracked)")


if __name__ == "__main__":
    main()
