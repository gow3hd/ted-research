r"""LP-6 score recovery — persist the posteriors and measure discrimination + calibration.

Literature_Positioning_Audit.md LP-6: the manuscript's central Section 4.3 claim is a
calibration-vs-discrimination decomposition, yet it reports no threshold-free
discrimination metric (ROC-AUC / PR-AUC) and no calibration metric (ECE / Brier).
The reason is an artifact gap, not an oversight: every persisted prediction dump
stores hard labels (`pred_binary`, integers), and `03_calibrate_floor.py` computes
continuous scores, sweeps 19 thresholds over them, and then discards them.

This script closes that gap. It re-runs INFERENCE ONLY on the same checkpoints and
the same four LOSO folds, persists `p_err` so no future question about the scores
needs a GPU again, and derives the metrics that were previously unavailable.

WHAT THIS IS AND IS NOT
-----------------------
* NOT a new experiment. No training, no new data, no changed hyperparameters. The
  scoring functions are imported unmodified from the canonical
  `code/Step_4/03_calibrate_floor.py`.
* NOT diagnostic. These numbers are destined for the manuscript, so per CLAUDE.md
  they must be produced on Windows with `code/scripts/venv` on CUDA. The run
  REFUSES to start otherwise, rather than silently producing CPU floats that would
  be indistinguishable from CUDA ones on every recorded condition.
* The canonical calibration artifacts in `results/efficiency/calibration/` are
  READ (as a control) and never written.

THE CONTROL THIS RUN MUST PASS
------------------------------
The same checkpoints scored over the same folds must reproduce the published `raw`
and `prior_corrected` metrics exactly. If they do not, the referent has moved — a
different checkpoint, a different split, a different scaler — and the numbers are
NOT describing the published experiment. The run aborts instead of reporting.
This is the same discipline as the `raw`-identical control in finding3_summarise.py.

WHY AUC IS EXPECTED TO BE IDENTICAL BEFORE AND AFTER CORRECTION
---------------------------------------------------------------
Prior correction maps p -> pa / (pa + (1-p)b) with a, b > 0 fixed per fold, which is
strictly monotone increasing in p. It therefore cannot change the score RANKING, and
AUC — a functional of the ranking alone — is invariant by construction. That is not a
disappointing result; it is the paper's thesis in one line, and this run measures it
rather than asserting it. A departure beyond float tolerance means the correction was
misapplied, so it is enforced as an assertion.

Run from the repo root on Windows:
    $env:PYTHONIOENCODING='utf-8'; $env:PYTHONUTF8='1'
    .\code\scripts\venv\Scripts\python.exe .\tools\recover_scores.py
"""
import importlib.util as ilu
import json
import os
import sys
from pathlib import Path

import numpy as np

SPEAKERS = ("0010", "0011", "0012", "0013")
MODELS = ("baseline", "hubert")
N_ECE_BINS = 15
TOL = 1e-9

REPO = Path(__file__).resolve().parent.parent
STEP4 = REPO / "code" / "Step_4"
CALIB_SCRIPT = STEP4 / "03_calibrate_floor.py"
CANON_DIR = REPO / "synthetic_dataset" / "results" / "efficiency" / "calibration"
OUT_DIR = REPO / "synthetic_dataset" / "results" / "efficiency" / "scores"
SUMMARY = REPO / "tools" / "lp6_scores_measurement.json"


def require_cuda():
    """Fail closed rather than silently produce CPU numbers.

    These values enter the manuscript. CPU and CUDA differ in the last decimal
    places, and an artifact that matches on every recorded condition but differs by
    float noise is exactly the referent ambiguity that has generated false findings
    on this project before.
    """
    try:
        import torch
    except Exception as e:
        sys.exit(f"ABORT: torch not importable ({e}). Run this with "
                 f"code\\scripts\\venv\\Scripts\\python.exe on Windows.")
    if not (torch.cuda.is_available() and torch.cuda.device_count() > 0):
        sys.exit("ABORT: no CUDA device. These numbers are destined for the manuscript "
                 "and must match the canonical CUDA artifacts they are checked against. "
                 "Run this on the Windows box, not under WSL.")
    return f"cuda:{torch.cuda.current_device()} ({torch.cuda.get_device_name(0)})"


def ece(p, y, n_bins=N_ECE_BINS):
    """Expected calibration error, equal-width bins, gap weighted by bin mass.

    Returns the scalar plus the per-bin table, so the number in the manuscript can
    be audited without re-running anything.
    """
    p = np.asarray(p, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    total, table = 0.0, []
    for i in range(n_bins):
        lo, hi = edges[i], edges[i + 1]
        m = (p > lo) & (p <= hi) if i else (p >= lo) & (p <= hi)
        n = int(m.sum())
        if not n:
            table.append({"bin": [float(lo), float(hi)], "n": 0})
            continue
        conf, acc = float(p[m].mean()), float(y[m].mean())
        total += (n / len(p)) * abs(acc - conf)
        table.append({"bin": [float(lo), float(hi)], "n": n,
                      "mean_confidence": conf, "empirical_rate": acc,
                      "gap": float(acc - conf)})
    return float(total), table


def brier(p, y):
    return float(np.mean((np.asarray(p, dtype=np.float64) - np.asarray(y, dtype=np.float64)) ** 2))


def main():
    dev = require_cuda()
    print(f"device : {dev}")
    print(f"scores : {OUT_DIR}")
    print(f"summary: {SUMMARY}")
    if not CANON_DIR.is_dir():
        sys.exit(f"ABORT: canonical calibration dir not found: {CANON_DIR}. "
                 f"The control cannot run, so neither can this script.")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Step_4 imports `latic_split` by bare name and is documented to run from its own
    # directory; reproduce that invocation exactly rather than approximating it.
    sys.path.insert(0, str(STEP4))
    sys.path.insert(0, str(REPO / "code"))
    os.chdir(STEP4)

    spec = ilu.spec_from_file_location("calib_floor", CALIB_SCRIPT)
    CF = ilu.module_from_spec(spec)
    spec.loader.exec_module(CF)
    if CF.PI_SYNTH != 0.30:
        sys.exit(f"ABORT: 03_calibrate_floor.py has PI_SYNTH={CF.PI_SYNTH}, expected 0.30. "
                 f"The canonical constant has been changed; resolve that first.")

    from sklearn.metrics import roc_auc_score, average_precision_score
    import provenance

    items = CF.LS.load_items()
    results = {}

    for model in MODELS:
        for spk in SPEAKERS:
            print(f"\n=== {model} / spk{spk} ===", flush=True)
            test = [it for it in items if it["spk"] == spk]
            pool = [it for it in items if it["spk"] != spk]
            pool_lab = np.concatenate(
                [np.asarray(it["y_true"], dtype=np.int64) for it in pool if it["y_true"]])
            pi_pool = float(pool_lab.mean())

            scorer = CF.scores_baseline if model == "baseline" else CF.scores_hubert
            p_err, yt = scorer(test)
            p_err = np.asarray(p_err, dtype=np.float64)
            yt = np.asarray(yt, dtype=np.int64)

            # --- CONTROL: reproduce the published metrics or refuse to report -----
            canon_path = CANON_DIR / f"calibration_{model}_spk{spk}.json"
            if not canon_path.is_file():
                sys.exit(f"ABORT: missing canonical counterpart {canon_path.name}; "
                         f"the control cannot be evaluated.")
            canon = json.load(open(canon_path, encoding="utf-8"))
            if canon["n_test_tokens"] != len(yt):
                sys.exit(f"ABORT: {canon_path.name} has n_test_tokens="
                         f"{canon['n_test_tokens']}, this run scored {len(yt)}. "
                         f"Different token population — the referent has moved.")
            raw_m = CF.metrics(yt, (p_err >= 0.5).astype(int))
            for k, v in canon["raw"].items():
                if abs(raw_m[k] - v) > 1e-6:
                    sys.exit(f"ABORT: {model}/{spk} raw.{k} = {raw_m[k]:.8f}, published "
                             f"{v:.8f}. This run is not reproducing the published "
                             f"experiment; do NOT report these numbers.")

            # --- prior correction, as posteriors rather than decisions ------------
            se = p_err * (pi_pool / CF.PI_SYNTH)
            sc = (1 - p_err) * ((1 - pi_pool) / (1 - CF.PI_SYNTH))
            p_corr = se / (se + sc)
            corr_m = CF.metrics(yt, (se > sc).astype(int))
            for k, v in canon["prior_corrected"].items():
                if abs(corr_m[k] - v) > 1e-6:
                    sys.exit(f"ABORT: {model}/{spk} prior_corrected.{k} = {corr_m[k]:.8f}, "
                             f"published {v:.8f}. Correction path diverges from the "
                             f"published one.")

            # --- the metrics LP-6 says are missing --------------------------------
            if len(np.unique(yt)) < 2:
                sys.exit(f"ABORT: {model}/{spk} has a single class present; AUC undefined.")
            auc_raw = float(roc_auc_score(yt, p_err))
            auc_corr = float(roc_auc_score(yt, p_corr))
            if abs(auc_raw - auc_corr) > 1e-8:
                sys.exit(f"ABORT: {model}/{spk} ROC-AUC moved under a monotone "
                         f"correction ({auc_raw:.10f} -> {auc_corr:.10f}). The "
                         f"correction is not rank-preserving as implemented; the "
                         f"invariance argument in Section 4.3 would be wrong.")
            pr_raw = float(average_precision_score(yt, p_err))
            ece_raw, tbl_raw = ece(p_err, yt)
            ece_corr, tbl_corr = ece(p_corr, yt)

            row = {
                "model": model, "test_spk": spk,
                "n_test_tokens": int(len(yt)),
                "pi_test": float(yt.mean()), "pi_pool": pi_pool, "pi_synth": CF.PI_SYNTH,
                "roc_auc": auc_raw,
                "roc_auc_after_correction": auc_corr,
                "pr_auc": pr_raw,
                "pr_auc_baseline_is_prevalence": float(yt.mean()),
                "brier_raw": brier(p_err, yt),
                "brier_prior_corrected": brier(p_corr, yt),
                "ece_raw": ece_raw,
                "ece_prior_corrected": ece_corr,
                "mean_predicted_p_raw": float(p_err.mean()),
                "mean_predicted_p_corrected": float(p_corr.mean()),
                "raw": raw_m, "prior_corrected": corr_m,
                "control": "reproduced published raw and prior_corrected to 1e-6",
            }
            results[f"{model}/{spk}"] = row
            print(json.dumps({k: v for k, v in row.items()
                              if k not in ("raw", "prior_corrected")}, indent=2))

            # persist the scores themselves — the whole point of the exercise
            provenance.write_results(
                OUT_DIR / f"scores_{model}_spk{spk}.json",
                {"model": model, "test_spk": spk,
                 "p_err": [float(x) for x in p_err],
                 "p_err_prior_corrected": [float(x) for x in p_corr],
                 "y_true": [int(x) for x in yt],
                 "metrics": {k: v for k, v in row.items() if k not in ("raw", "prior_corrected")},
                 "ece_bins_raw": tbl_raw, "ece_bins_prior_corrected": tbl_corr},
                script=__file__, model=model,
                checkpoint=(CF.ev.BASELINE_CKPT if model == "baseline"
                            else CF.ev.HUBERT_BINARY_CKPT),
                batch_size=1, group_by_length=False, test_spk=spk,
                scaler=("synthetic" if model == "baseline" else None),
                purpose=("LP-6: recover and persist the posterior scores that "
                         "03_calibrate_floor.py discards, so ROC-AUC, PR-AUC, ECE and "
                         "Brier can be reported without another GPU pass."),
                sampler_note="inference only, one utterance at a time; no padding, no length grouping.",
                seed_note="no seed: inference is deterministic and the split is by speaker id.")

    # --- fold means, and the git-tracked summary -------------------------------
    # synthetic_dataset/ is not committed, so without this the manuscript's numbers
    # would rest on nothing git could restore.
    agg = {}
    for model in MODELS:
        rows = [results[f"{model}/{s}"] for s in SPEAKERS]
        agg[model] = {k: float(np.mean([r[k] for r in rows])) for k in
                      ("roc_auc", "pr_auc", "brier_raw", "brier_prior_corrected",
                       "ece_raw", "ece_prior_corrected", "pi_test")}
        agg[model]["n_folds"] = len(rows)
        agg[model]["per_fold"] = {r["test_spk"]: {
            "roc_auc": r["roc_auc"], "pr_auc": r["pr_auc"],
            "brier_raw": r["brier_raw"], "brier_prior_corrected": r["brier_prior_corrected"],
            "ece_raw": r["ece_raw"], "ece_prior_corrected": r["ece_prior_corrected"]}
            for r in rows}

    provenance.write_results(
        SUMMARY,
        {"purpose": "LP-6 remediation: threshold-free discrimination and calibration "
                    "metrics for the Section 4.3 decomposition.",
         "per_fold": results, "aggregate": agg,
         "auc_invariance": "ROC-AUC before and after prior correction agreed to <1e-8 on "
                           "all 8 cells; enforced as an assertion, not observed after the "
                           "fact. Prior correction is strictly monotone in p, so it cannot "
                           "change the ranking AUC depends on.",
         "control": "every cell reproduced the published raw and prior_corrected metrics "
                    "to 1e-6 before any new metric was computed",
         "ece_bins": N_ECE_BINS},
        script=__file__, model="both", checkpoint=None,
        batch_size=1, group_by_length=False,
        purpose="git-tracked summary of the LP-6 score recovery",
        sampler_note="inference only; see the per-fold artifacts for details.",
        seed_note="no seed: inference is deterministic.")

    print("\n" + "=" * 70)
    for model in MODELS:
        a = agg[model]
        print(f"{model:9s} ROC-AUC {a['roc_auc']:.4f}  PR-AUC {a['pr_auc']:.4f}  "
              f"Brier {a['brier_raw']:.4f}->{a['brier_prior_corrected']:.4f}  "
              f"ECE {a['ece_raw']:.4f}->{a['ece_prior_corrected']:.4f}")
    print(f"\nwrote {len(results)} score dumps to {OUT_DIR}")
    print(f"wrote git-tracked summary to {SUMMARY}")
    print("\nSend tools/lp6_scores_measurement.json back to the WSL session.")


if __name__ == "__main__":
    main()
