# -*- coding: utf-8 -*-
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

ORANGE, BLUE, PURPLE, GREEN = "#C0504D", "#2E75B6", "#7030A0", "#1E7145"
ORANGE = "#C55A11"

# NOTE (2026-08-16): figure numbering shifted when the pitch-contour figure was moved
# into Section 3 and became Figure 1. Old F1-F5 are now F2-F6; F7 is unchanged.
# Output filenames below match the CURRENT manuscript numbering.
# ---------------------------------------------------------------------------
# DATA SOURCES (rewired 2026-08-15).
# This script previously HARD-CODED every metric and confusion matrix, so
# "regenerating" it reproduced whatever numbers were typed in — it was a
# hand-drawn figure wearing a script's clothes, in violation of the project rule
# that figures come from code/data. All values below are now READ from the
# canonical results JSONs. If a number is wrong, fix the experiment, not this file.
# ---------------------------------------------------------------------------
import json, statistics
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
RES  = BASE / "synthetic_dataset" / "results"
OUT  = Path(__file__).resolve().parent          # write into figures/, not /tmp

def _mean(paths, key):
    vals = []
    for fp in paths:
        with open(fp) as f:
            vals.append(json.load(f)[key])
    return statistics.mean(vals)

_base_seeds = sorted((RES / "multiseed" / "baseline").glob("metrics_seed*.json"))
_hub_seeds  = sorted((RES / "multiseed" / "hubert_batch1").glob("metrics_seed*.json"))
if not _hub_seeds:
    raise SystemExit(
        "FATAL: results/multiseed/hubert_batch1/ is empty.\n"
        "       The legacy results/multiseed/hubert/ files are SUPERSEDED (they carry the\n"
        "       group_by_length padding bias). Run:\n"
        "         python code/Step_2/08_recompute_tables.py --emit-multiseed\n")

with open(RES / "final_ted" / "recomputed_tables.json") as f:
    _rt = json.load(f)
_w2v2 = _rt["table1"]["wav2vec2"]
with open(RES / "baseline_sequence_tagger" / "metrics_final_weighted.json") as f:
    _base_cm = json.load(f)["confusion_matrix"]
with open(RES / "multiseed" / "hubert_batch1" / "metrics_seed42.json") as f:
    _hub_cm = json.load(f)["confusion_matrix"]

BASE_ACC = _mean(_base_seeds, "accuracy");  BASE_F1 = _mean(_base_seeds, "macro_f1")
BASE_EF1 = _mean(_base_seeds, "error_f1")
HUB_ACC  = _mean(_hub_seeds,  "accuracy");  HUB_F1  = _mean(_hub_seeds,  "macro_f1")
HUB_EF1  = _mean(_hub_seeds,  "error_f1")
W2_ACC, W2_F1, W2_EF1 = _w2v2["accuracy"], _w2v2["macro_f1"], _w2v2["error_f1"]
W2_CM = _w2v2["confusion_matrix"]

def _pr(cm):
    tn, fp = cm[0]; fn, tp = cm[1]
    return tp / (tp + fp), tp / (tp + fn)

# ================= FIG 5: performance =================
fig, ax = plt.subplots(figsize=(13.61, 5.88), dpi=100)
metrics = ["Accuracy", "Macro F1", "Error-class F1"]
vals = {
    "CNN-LSTM Baseline": ([BASE_ACC, BASE_F1, BASE_EF1], ORANGE),
    "Wav2Vec2 (XLSR-53, CTC)": ([W2_ACC, W2_F1, W2_EF1], BLUE),
    "LoRA-HuBERT-Binary": ([HUB_ACC, HUB_F1, HUB_EF1], PURPLE),
}
x = np.arange(3); w = 0.25
for i, (name, (v, c)) in enumerate(vals.items()):
    bars = ax.bar(x + (i-1)*w, v, w, label=name, color=c, zorder=3)
    for b, val in zip(bars, v):
        ax.text(b.get_x()+b.get_width()/2, val+0.012, f"{val:.3f}", ha="center",
                fontsize=10, fontweight="bold", color=c)
# (annotation removed 2026-08-15: it read "Artifact-overfitting collapse (CTC)" and
#  pointed at Wav2Vec2's 0.388 bar. That collapse was a prediction-alignment
#  artifact, not a result — Wav2Vec2 is the strongest synthetic model at 0.766.)
ax.set_xticks(x); ax.set_xticklabels(metrics, fontsize=12)
ax.set_ylim(0, 0.85); ax.set_ylabel("Score", fontsize=12)
ax.set_title("Performance Comparison on the Synthetic Test Set (24,965 tokens, TER 30.0%)",
             fontsize=13, fontweight="bold")
ax.legend(fontsize=10, loc="upper left"); ax.grid(axis="y", alpha=0.3, zorder=0)
ax.spines[["top","right"]].set_visible(False)
plt.tight_layout(); plt.savefig(OUT / "fig5_performance_v2.png", dpi=100); plt.close()

# ================= FIG 6: confusion matrices =================
fig = plt.figure(figsize=(9.89, 7.37), dpi=100)
gs = fig.add_gridspec(2, 3, height_ratios=[1, 1.35], hspace=0.5, wspace=0.35)
cms = [
    ("CNN-LSTM\nBaseline", _base_cm, ORANGE,
     f"Acc={BASE_ACC:.3f} · F1={BASE_EF1:.3f} · P={_pr(_base_cm)[0]:.3f} · R={_pr(_base_cm)[1]:.3f}"),
    ("Wav2Vec2\n(XLSR-53, CTC)", W2_CM, BLUE,
     f"Acc={W2_ACC:.3f} · F1={W2_EF1:.3f} · P={_pr(W2_CM)[0]:.3f} · R={_pr(W2_CM)[1]:.3f}"),
    ("LoRA-HuBERT-\nBinary", _hub_cm, PURPLE,
     f"Acc={HUB_ACC:.3f} · F1={HUB_EF1:.3f} · P={_pr(_hub_cm)[0]:.3f} · R={_pr(_hub_cm)[1]:.3f}"),
]
for k, (name, cm, color, foot) in enumerate(cms):
    ax = fig.add_subplot(gs[0, k])
    cm = np.array(cm); tot = cm.sum()
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("c", ["#FFFFFF", color])
    ax.imshow(cm/tot, cmap=cmap, vmin=0, vmax=0.62)
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{cm[i,j]:,}\n({100*cm[i,j]/tot:.1f}%)", ha="center", va="center",
                    fontsize=9, fontweight="bold",
                    color="white" if cm[i,j]/tot > 0.35 else "#333333")
    ax.set_title(name, fontsize=10, fontweight="bold", color=color)
    ax.set_xticks([0,1]); ax.set_xticklabels(["Pred.\nCorrect","Pred.\nError"], fontsize=8)
    ax.set_yticks([0,1]); ax.set_yticklabels(["Actual\nCorrect","Actual\nError"], fontsize=8)
    ax.set_xlabel(foot, fontsize=7)
ax5 = fig.add_subplot(gs[1, :])
M = json.load(open(BASE / "synthetic_dataset" / "tone_confusion_matrix.json"))
lab = ["T1\n(Flat)","T2\n(Rising)","T3\n(Dipping)","T4\n(Falling)","Neutral"]
mat = np.array([[M[str(i)][str(j)] for j in range(1,6)] for i in range(1,6)])
off = mat.copy(); np.fill_diagonal(off, np.nan)
ax5.imshow(np.where(np.isnan(off), 0, off), cmap="Reds", vmin=0, vmax=0.05)
for i in range(5):
    for j in range(5):
        if i == j:
            ax5.add_patch(plt.Rectangle((j-0.5, i-0.5), 1, 1, color="#1F4E79"))
            ax5.text(j, i, f"{mat[i,j]:.3f}", ha="center", va="center", color="white",
                     fontsize=9, fontweight="bold")
        else:
            ax5.text(j, i, f"{mat[i,j]:.3f}", ha="center", va="center", fontsize=8, color="#333333")
ax5.set_xticks(range(5)); ax5.set_xticklabels(lab, fontsize=9)
ax5.set_yticks(range(5)); ax5.set_yticklabels(lab, fontsize=9)
ax5.set_xlabel("Produced Tone", fontsize=10); ax5.set_ylabel("Intended Tone", fontsize=10)
ax5.set_title("Tone-Class Confusion Matrix (LATIC Empirical · 5×5)", fontsize=11, fontweight="bold")
fig.suptitle("Binary Confusion Matrices — Tone Error Detection (Synthetic Test Set)",
             fontsize=12, fontweight="bold", y=0.99)
plt.savefig(OUT / "fig6_confusion_v2.png", dpi=100, bbox_inches="tight"); plt.close()

# ================= FIG 4: architecture =================
fig, ax = plt.subplots(figsize=(14.25, 7.95), dpi=100)
ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")

def box(x, y, w, h, title, sub, color, tfs=10, sfs=8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3",
                 facecolor=color, edgecolor="none"))
    ax.text(x+w/2, y+h*0.72, title, ha="center", va="center", color="white",
            fontsize=tfs, fontweight="bold")
    if sub:
        ax.add_patch(FancyBboxPatch((x, y-h*0.9), w, h*0.8, boxstyle="round,pad=0.3",
                     facecolor="white", edgecolor=color, linewidth=1.2))
        ax.text(x+w/2, y-h*0.5, sub, ha="center", va="center", color="#333333", fontsize=sfs)

def arrow(x, y1, y2):
    ax.add_patch(FancyArrowPatch((x, y1), (x, y2), arrowstyle="-|>", mutation_scale=14, color="#555555"))

cols = [
    (2.5, ORANGE, "CNN-LSTM Baseline", [
        ("Audio Input", "22,050 Hz"),
        ("MFCC + F0 Feature Extraction", "13 MFCC + F0 + Δ + ΔΔ = 42 / frame\nn_fft 2,048 · hop 512 · F0 80–400 Hz"),
        ("Segmental Pooling", "3 regions × (mean, σ) → 252-dim / syllable\nglobal z-score (fit on train)"),
        ("2× Conv1D (64, 128, k=3)\n+ BiLSTM (2×128, dropout 0.3)", ""),
        ("Binary Head: Correct / Error", "weighted cross-entropy · Adam 1e-4"),
    ]),
    (35.5, BLUE, "Wav2Vec2 (XLSR-53, large)", [
        ("Audio Input", "16,000 Hz raw waveform"),
        ("CNN Feature Encoder", "pre-trained · frozen"),
        ("Transformer Encoder ×24", "LoRA r=32 α=64 on q,k,v,out projections\nlast 2 layers unfrozen"),
        ("CTC Head (5 tones + blank)", "greedy decode · AdamW 1e-4 · 10 epochs"),
    ]),
    (68.5, PURPLE, "HuBERT-Binary (Tencent, base)", [
        ("Audio Input", "16,000 Hz raw waveform"),
        ("CNN Feature Encoder", "pre-trained · frozen"),
        ("Transformer Encoder ×12", "LoRA r=8 α=16 on q,k,v,out projections\nlast 2 layers unfrozen"),
        ("Per-Syllable Binary Head (768→2)", "uniform segment mean-pooling\nweighted CE (1.0 / 2.33) · AdamW 2e-5 · 15 epochs"),
    ]),
]
for x0, color, header, blocks in cols:
    W = 29
    ax.add_patch(FancyBboxPatch((x0, 91), W, 6, boxstyle="round,pad=0.3", facecolor=color, edgecolor="none"))
    ax.text(x0+W/2, 94, header, ha="center", va="center", color="white", fontsize=12, fontweight="bold")
    n = len(blocks)
    span = 70; step = span/n
    y = 84
    for k, (t, s) in enumerate(blocks):
        h = 5 if "\n" not in t else 7
        box(x0, y, W, h, t, s, color, tfs=9.5, sfs=7.5)
        drop = step
        if k < n-1:
            arrow(x0+W/2, y - (h*0.9 if s else 0) - 1.2, y - drop + h*0.4)
        y -= drop
ax.add_patch(FancyBboxPatch((8, 2), 84, 9, boxstyle="round,pad=0.4",
             facecolor="#EAF3EA", edgecolor=GREEN, linewidth=1.6))
ax.text(50, 8.2, "Binary Tone-Error Decision", ha="center", fontsize=12, fontweight="bold", color=GREEN)
ax.text(50, 4.6, "Baseline & HuBERT-Binary: direct per-syllable binary output   ·   "
                 "Wav2Vec2: greedily decoded tone ≠ reference tone → Error (positional alignment)",
        ha="center", fontsize=9.5, color="#333333")
for xc in (17, 50, 83):
    arrow(xc, 13.2, 11.6)
plt.savefig(OUT / "fig4_architecture_v2.png", dpi=100, bbox_inches="tight"); plt.close()
print("figures written")
