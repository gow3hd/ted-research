#!/usr/bin/env python3
"""
08_aggregate_seeds.py  —  Multi-seed aggregation (reviewer issue #3)
====================================================================
Reads the per-seed metrics written by the trainers (synthetic domain) and by
Step_3/07_evaluate_real_latic.py (real domain), computes mean +/- standard
deviation across seeds for every model and domain, prints a paste-ready table,
and saves `synthetic_dataset/results/multiseed/aggregate_summary.json`.

WHEN TO RUN
-----------
After you have, for each seed in {42, 123, 456}:
  python Step_2/01_train_baseline_model.py --seed <S>
  python Step_2/03_train_hubert.py        --seed <S>
  (optional) python Step_2/02_train_lora_w2v2.py --seed <S>
  python Step_3/07_evaluate_real_latic.py --seed <S>

Then:
  python 08_aggregate_seeds.py

Each input file is a small JSON with keys:
  model, domain ('synthetic'|'real'), seed, accuracy, macro_f1, error_f1,
  error_precision, error_recall
The aggregator is tolerant: it summarises whatever seed files exist, so a
single-seed model (e.g. an unstable Wav2Vec2) is reported as mean with std=0.
"""

import json
import statistics
from pathlib import Path
from collections import defaultdict

# ---- Locate the project root (dir containing 'synthetic_dataset') -----------
SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR
for _ in range(5):
    if (BASE_DIR / "synthetic_dataset").exists():
        break
    BASE_DIR = BASE_DIR.parent

MULTISEED_DIR = BASE_DIR / "synthetic_dataset" / "results" / "multiseed"
METRIC_KEYS = ["accuracy", "macro_f1", "error_f1", "error_precision", "error_recall"]


def collect():
    """Return {(domain, model): [record, ...]} from all per-seed JSON files."""
    groups = defaultdict(list)
    if not MULTISEED_DIR.exists():
        return groups
    for fp in sorted(MULTISEED_DIR.rglob("*.json")):
        if fp.name == "aggregate_summary.json":
            continue
        try:
            with open(fp, encoding="utf-8") as f:
                rec = json.load(f)
        except Exception as e:
            print(f"⚠️  Skipping unreadable file {fp}: {e}")
            continue
        if not all(k in rec for k in ("model", "domain")):
            continue
        groups[(rec["domain"], rec["model"])].append(rec)
    return groups


def summarise(records):
    """mean/std/n per metric across a list of per-seed records."""
    seeds = sorted({r.get("seed") for r in records if r.get("seed") is not None})
    out = {"n_seeds": len(records), "seeds": seeds}
    for k in METRIC_KEYS:
        vals = [float(r[k]) for r in records if k in r and r[k] is not None]
        if not vals:
            continue
        mean = statistics.mean(vals)
        std = statistics.pstdev(vals) if len(vals) > 1 else 0.0
        out[k] = {"mean": round(mean, 4), "std": round(std, 4), "n": len(vals)}
    return out


def main():
    groups = collect()
    if not groups:
        print(f"❌ No per-seed metric files found under {MULTISEED_DIR}")
        print("   Train each model with --seed and run 07 with --seed first.")
        return

    summary = defaultdict(dict)
    for (domain, model), records in groups.items():
        summary[domain][model] = summarise(records)

    # ---- Pretty print -------------------------------------------------------
    for domain in ("synthetic", "real"):
        if domain not in summary:
            continue
        print("\n" + "=" * 86)
        print(f"  {domain.upper()} DOMAIN  —  mean ± std across seeds")
        print("=" * 86)
        print(f"{'Model':<24}{'seeds':>6}{'Accuracy':>16}{'Macro-F1':>16}"
              f"{'Error-F1':>16}")
        for model, s in sorted(summary[domain].items()):
            def cell(k):
                if k not in s:
                    return f"{'—':>16}"
                return f"{s[k]['mean']:.3f}±{s[k]['std']:.3f}".rjust(16)
            print(f"{model:<24}{s['n_seeds']:>6}"
                  f"{cell('accuracy')}{cell('macro_f1')}{cell('error_f1')}")
        # error-class P/R line
        print("-" * 86)
        for model, s in sorted(summary[domain].items()):
            if "error_precision" in s and "error_recall" in s:
                print(f"  {model:<22} "
                      f"Error P = {s['error_precision']['mean']:.3f}±{s['error_precision']['std']:.3f}   "
                      f"Error R = {s['error_recall']['mean']:.3f}±{s['error_recall']['std']:.3f}")

    out_path = MULTISEED_DIR / "aggregate_summary.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print("\n" + "=" * 86)
    print(f"✅ Aggregate summary saved: {out_path}")
    print("   → Send me this file and I'll insert mean ± std into Tables 1 & 3.")


if __name__ == "__main__":
    main()
