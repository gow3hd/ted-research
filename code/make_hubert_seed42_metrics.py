#!/usr/bin/env python3
"""
make_hubert_seed42_metrics.py
=============================================================================
Emit the standardized seed-42 SYNTHETIC metrics file for LoRA-HuBERT-Binary
from your EXISTING results JSON, so you can reuse the already-trained seed-42
checkpoint (the one that produced the reported Macro-F1 0.703) instead of
retraining it. The multi-seed aggregator (08_aggregate_seeds.py) then counts
seed 42 alongside the freshly-trained seeds 123 and 456.

The seed-42 REAL-domain point comes for free when you run
    python Step_3/07_evaluate_real_latic.py --seed 42 --models baseline hubert_binary
because that loads the same existing lora_hubert_binary/final_best checkpoint.

Run from anywhere inside the project:
    python make_hubert_seed42_metrics.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE
for _ in range(5):
    if (BASE / "synthetic_dataset").exists():
        break
    BASE = BASE.parent

results_dir = BASE / "synthetic_dataset" / "results"
src = results_dir / "final_ted" / "results_ted_hubert_binary.json"

if not src.exists():
    raise SystemExit(
        f"[X] Could not find {src}\n"
        f"    Your original HuBERT seed-42 results JSON is missing, so there is\n"
        f"    nothing to reuse. Just retrain that one seed instead:\n"
        f"        python Step_2/03_train_hubert.py --seed 42"
    )

s = json.loads(src.read_text(encoding="utf-8"))
need = ["accuracy", "macro_f1", "error_f1", "error_precision", "error_recall"]
missing = [k for k in need if k not in s]
if missing:
    raise SystemExit(f"[X] {src} is missing keys {missing}; retrain seed 42 instead.")

out = {
    "model": "LoRA-HuBERT-Binary", "domain": "synthetic", "seed": 42,
    "accuracy": s["accuracy"], "macro_f1": s["macro_f1"], "error_f1": s["error_f1"],
    "error_precision": s["error_precision"], "error_recall": s["error_recall"],
}
dst_dir = results_dir / "multiseed" / "hubert"
dst_dir.mkdir(parents=True, exist_ok=True)
dst = dst_dir / "metrics_seed42.json"
dst.write_text(json.dumps(out, indent=2), encoding="utf-8")
print(f"[OK] Wrote {dst}")
print(f"     macro_f1={out['macro_f1']:.4f}  (reused from your existing seed-42 run)")
