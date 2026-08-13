"""
99_plot_comparison.py
Generates:
  1. final_model_comparison_3way.png  — grouped bar chart (Baseline, Wav2Vec2, HuBERT)
  2. Professional_Radar_Chart.png     — radar chart with ALL THREE models (was missing Wav2Vec2)
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import json
from pathlib import Path
from sklearn.metrics import f1_score, accuracy_score, precision_recall_fscore_support

# ==============================================================================
# CONFIGURATION
# ==============================================================================
SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent.parent / "synthetic_dataset"

RESULTS_DIR = BASE_DIR / "results"
EVAL_DIR = BASE_DIR / "evaluation_data"
METADATA_PATH = BASE_DIR / "metadata" / "test_metadata.json"

BASELINE_METRICS_PATH = RESULTS_DIR / "baseline_sequence_tagger" / "metrics_final_weighted.json"
LORA_PREDS_PATH  = EVAL_DIR / "predicted_tones_lora.json"
HUBERT_PREDS_PATH = EVAL_DIR / "predicted_tones_hubert.json"

OUTPUT_BAR   = RESULTS_DIR / "final_model_comparison_3way.png"
OUTPUT_RADAR = SCRIPT_DIR.parent.parent / "Professional_Radar_Chart.png"

# ==============================================================================
# HELPERS
# ==============================================================================

def get_metrics_from_preds(pred_path, truth_binary, ref_tones, model_name):
    """Load raw tone predictions, convert to binary, return [MacroF1, ErrorF1, Acc, Precision, Recall]."""
    if not pred_path.exists():
        print(f"⚠️  {pred_path.name} not found for {model_name}. Returning zeros.")
        return [0.0] * 5

    with open(pred_path, 'r') as f:
        pred_tones = json.load(f)

    min_len = min(len(truth_binary), len(pred_tones))
    y_true = truth_binary[:min_len]
    y_pred_tones = np.array(pred_tones[:min_len])
    ref_trunc = np.array(ref_tones[:min_len])

    y_pred_binary = (y_pred_tones != ref_trunc).astype(int)

    macro   = f1_score(y_true, y_pred_binary, average='macro', zero_division=0)
    acc     = accuracy_score(y_true, y_pred_binary)
    prec, rec, class_f1, _ = precision_recall_fscore_support(
        y_true, y_pred_binary, average=None, labels=[0, 1], zero_division=0
    )
    error_f1  = class_f1[1]
    # Use error-class precision and recall for radar
    error_prec = prec[1]
    error_rec  = rec[1]

    print(f"✅ {model_name}: Macro F1={macro:.4f}, Error F1={error_f1:.4f}, Acc={acc:.4f}")
    return [macro, error_f1, acc, error_prec, error_rec]


# ==============================================================================
# MAIN DATA LOADING
# ==============================================================================
print("Loading Ground Truth...")
with open(METADATA_PATH, 'r', encoding='utf-8') as f:
    test_metadata = json.load(f)

ref_tones, prod_tones = [], []
for entry in test_metadata:
    ref_tones.extend([int(t) if str(t).isdigit() else 5 for t in entry.get('ref_tones', [])])
    prod_tones.extend([int(t) if str(t).isdigit() else 5 for t in entry.get('prod_tones', [])])

y_true_binary = (np.array(prod_tones) != np.array(ref_tones)).astype(int)
print(f"Total Tokens: {len(y_true_binary)}")

print("\nCalculating SSL Scores...")
lora_scores   = get_metrics_from_preds(LORA_PREDS_PATH,   y_true_binary, ref_tones, "Wav2Vec2 (LoRA)")
hubert_scores = get_metrics_from_preds(HUBERT_PREDS_PATH, y_true_binary, ref_tones, "HuBERT (LoRA)")

print("\nLoading Baseline Results...")
try:
    with open(BASELINE_METRICS_PATH, 'r') as f:
        base = json.load(f)
    if 'confusion_matrix' in base:
        cm = np.array(base['confusion_matrix'])
        base_acc = float(np.trace(cm) / np.sum(cm))
    else:
        base_acc = float(base.get('accuracy', 0.0))
    err_f1 = float(base.get('test_f1_error', base.get('test_f1_error_class', 0.0)))
    macro_f1 = float(base['test_macro_f1'])
    # Derive precision/recall from confusion matrix if available
    if 'confusion_matrix' in base:
        cm = np.array(base['confusion_matrix'])
        tp = cm[1, 1]; fp = cm[0, 1]; fn = cm[1, 0]
        base_prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        base_rec  = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    else:
        base_prec = base_rec = 0.0
    baseline_scores = [macro_f1, err_f1, base_acc, base_prec, base_rec]
    print(f"✅ Baseline: Macro F1={macro_f1:.4f}, Error F1={err_f1:.4f}, Acc={base_acc:.4f}")
except FileNotFoundError:
    print("❌ Baseline metrics missing. Using zeros.")
    baseline_scores = [0.0] * 5


# ==============================================================================
# PLOT 1 — Grouped Bar Chart
# ==============================================================================
bar_labels  = ['Macro F1', 'Error Class F1', 'Accuracy']
bar_scores  = {
    'Baseline (CNN-LSTM)':  baseline_scores[:3],
    'Wav2Vec2 (LoRA)':      lora_scores[:3],
    'HuBERT (LoRA)':        hubert_scores[:3],
}
colors = ['#2c7bb6', '#fdae61', '#d7191c']

x = np.arange(len(bar_labels))
width = 0.25

fig, ax = plt.subplots(figsize=(12, 7))
for i, (model, scores) in enumerate(bar_scores.items()):
    rects = ax.bar(x + (i - 1) * width, scores, width,
                   label=model, color=colors[i], edgecolor='black', zorder=3)
    for rect in rects:
        h = rect.get_height()
        ax.annotate(f'{h:.3f}',
                    xy=(rect.get_x() + rect.get_width() / 2, h),
                    xytext=(0, 3), textcoords='offset points',
                    ha='center', va='bottom', fontweight='bold', fontsize=9)

ax.set_ylabel('Score (0.0 – 1.0)', fontsize=12)
ax.set_title('Final Model Comparison: Tone Error Detection (Synthetic LATIC)',
             fontsize=15, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(bar_labels, fontsize=12)
ax.legend(fontsize=11, loc='upper left')
ax.set_ylim(0, 1.15)
ax.grid(axis='y', linestyle='--', alpha=0.5, zorder=0)
plt.tight_layout()
plt.savefig(str(OUTPUT_BAR), dpi=300)
plt.close()
print(f"\n✅ 3-Way Comparison Bar Chart saved to: {OUTPUT_BAR}")


# ==============================================================================
# PLOT 2 — Radar Chart (ALL THREE models)
# ==============================================================================
radar_labels = ['Macro F1', 'Error F1', 'Accuracy', 'Precision\n(Error)', 'Recall\n(Error)']
N = len(radar_labels)
angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
angles += angles[:1]   # close the polygon

model_data = {
    'Baseline (CNN-LSTM)': baseline_scores,
    'Wav2Vec2 (LoRA)':     lora_scores,
    'HuBERT (LoRA)':       hubert_scores,
}
radar_colors = ['#2c7bb6', '#fdae61', '#d7191c']

fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))
ax.set_facecolor('#FAFAFA')
fig.patch.set_facecolor('#FAFAFA')

for (model, scores), color in zip(model_data.items(), radar_colors):
    vals = scores + scores[:1]   # close polygon
    ax.plot(angles, vals, color=color, lw=2, label=model)
    ax.fill(angles, vals, color=color, alpha=0.12)

ax.set_thetagrids(np.degrees(angles[:-1]), radar_labels, fontsize=11)
ax.set_ylim(0, 1)
ax.set_yticks([0.2, 0.4, 0.6, 0.8])
ax.set_yticklabels(['0.2', '0.4', '0.6', '0.8'], fontsize=8, color='grey')
ax.grid(color='grey', linestyle='--', linewidth=0.5, alpha=0.6)

ax.set_title('Model Performance Profile\n(All Three Systems)', fontsize=13,
             fontweight='bold', pad=20)
ax.legend(loc='upper right', bbox_to_anchor=(1.35, 1.15), fontsize=10)

plt.tight_layout()
plt.savefig(str(OUTPUT_RADAR), dpi=200, bbox_inches='tight')
plt.close()
print(f"✅ Corrected Radar Chart (3 models) saved to: {OUTPUT_RADAR}")
