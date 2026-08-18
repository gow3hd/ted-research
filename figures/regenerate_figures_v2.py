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
        ("Transformer Encoder ×24", "LoRA r=32 α=64 on q,k,v,out projections\nencoder frozen · adapters + head only"),
        ("CTC Head (5 tones + blank)", "greedy decode · AdamW 1e-4 · 10 epochs"),
    ]),
    (68.5, PURPLE, "HuBERT-Binary (Tencent, base)", [
        ("Audio Input", "16,000 Hz raw waveform"),
        ("CNN Feature Encoder", "pre-trained · frozen"),
        ("Transformer Encoder ×12", "LoRA r=8 α=16 on q,k,v,out projections\nencoder frozen · adapters + head only"),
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
                 "Wav2Vec2: greedily decoded tone ≠ reference tone → Error (per-utterance positional alignment)",
        ha="center", fontsize=9.5, color="#333333")
for xc in (17, 50, 83):
    arrow(xc, 13.2, 11.6)
plt.savefig(OUT / "fig4_architecture_v2.png", dpi=100, bbox_inches="tight"); plt.close()
print("figures written")

# ===========================================================================
# FIGURE 3 — tone distributions (ported into this script 2026-08-18).
# Previously the .docx carried a Figure 3 with NO generator anywhere in the
# repo, in violation of the figures-from-code rule. Data sources:
#   left  : LATIC  = 1 - diagonal of synthetic_dataset/tone_confusion_matrix.json
#           synth  = per-tone realized error rate over ALL splits (all_metadata.json)
#   right : reference vs produced tone distribution over the TEST split only
# The two panels deliberately use different populations (all splits vs test);
# that is what the previous figure showed and it is stated in the figure note.
# ===========================================================================
import collections

META = BASE / "synthetic_dataset" / "metadata"
TONE_NAMES = {1: "T1\n(Flat)", 2: "T2\n(Rising)", 3: "T3\n(Dipping)",
              4: "T4\n(Falling)", 5: "Neutral"}

with open(BASE / "synthetic_dataset" / "tone_confusion_matrix.json") as f:
    _latic_cm = json.load(f)
_latic_err = [100.0 * (1.0 - _latic_cm[str(t)][str(t)]) for t in range(1, 6)]

def _per_tone_error(path):
    tot, err = collections.Counter(), collections.Counter()
    with open(path) as f:
        for r in json.load(f):
            for ref, prod in zip(r["ref_tones"], r["prod_tones"]):
                tot[ref] += 1
                if ref != prod:
                    err[ref] += 1
    return [100.0 * err[t] / tot[t] for t in range(1, 6)], sum(tot.values())

_synth_err, _n_all = _per_tone_error(META / "all_metadata.json")

_ref_c, _prod_c = collections.Counter(), collections.Counter()
with open(META / "test_metadata.json") as f:
    for r in json.load(f):
        _ref_c.update(r["ref_tones"]); _prod_c.update(r["prod_tones"])
_n_test = sum(_ref_c.values())
_ref_pct  = [100.0 * _ref_c[t]  / _n_test for t in range(1, 6)]
_prod_pct = [100.0 * _prod_c[t] / _n_test for t in range(1, 6)]

fig, (axL, axR) = plt.subplots(1, 2, figsize=(10.83, 5.18), dpi=100)
x = np.arange(5); w = 0.38

axL.bar(x - w/2, _latic_err, w, label="LATIC Corpus\n(Empirical)", color="#4878A8")
axL.bar(x + w/2, _synth_err, w, label="Synthetic Corpus\n(Generated)", color="#C55A11")
for xi, v in zip(x - w/2, _latic_err):
    axL.text(xi, v + 0.6, f"{v:.1f}%", ha="center", fontsize=8, color="#4878A8", fontweight="bold")
for xi, v in zip(x + w/2, _synth_err):
    axL.text(xi, v + 0.6, f"{v:.1f}%", ha="center", fontsize=8, color="#C55A11", fontweight="bold")
axL.set_title("Per-Tone Error Rate: LATIC vs Synthetic", fontsize=11, fontweight="bold")
axL.set_ylabel("Error Rate (%)"); axL.set_ylim(0, 40)
axL.set_xticks(x); axL.set_xticklabels([TONE_NAMES[t] for t in range(1, 6)], fontsize=8)
axL.legend(fontsize=8, loc="upper left"); axL.grid(axis="y", alpha=0.3)

axR.bar(x - w/2, _ref_pct,  w, label="Reference Tones\n(Ground Truth)", color="#3EA08C")
axR.bar(x + w/2, _prod_pct, w, label="Produced Tones\n(Synthetic)",     color="#7030A0")
for xi, v in zip(x - w/2, _ref_pct):
    axR.text(xi, v + 0.6, f"{v:.1f}%", ha="center", fontsize=8, color="#3EA08C", fontweight="bold")
for xi, v in zip(x + w/2, _prod_pct):
    axR.text(xi, v + 0.6, f"{v:.1f}%", ha="center", fontsize=8, color="#7030A0", fontweight="bold")
axR.set_title("Tone-Class Distribution: Reference vs Produced\n(Test Set)", fontsize=11, fontweight="bold")
axR.set_ylabel("Proportion (%)"); axR.set_ylim(0, 40)
axR.set_xticks(x); axR.set_xticklabels([TONE_NAMES[t] for t in range(1, 6)], fontsize=8)
axR.legend(fontsize=8, loc="upper left"); axR.grid(axis="y", alpha=0.3)

fig.text(0.5, 0.015,
         f"Left: per-tone error rates (LATIC = empirical confusion diagonal; Synthetic = realized rate "
         f"over all {_n_all:,} generated syllables).  Right: tone-class distribution over the "
         f"{_n_test:,} test syllables (reference vs produced).",
         ha="center", fontsize=7.5, color="#555555", style="italic")
plt.tight_layout(rect=[0, 0.035, 1, 1])
plt.savefig(OUT / "fig3_distribution_v2.png", dpi=100)
plt.close()
print(f"fig3: LATIC err {[f'{v:.1f}' for v in _latic_err]} | "
      f"synth err {[f'{v:.1f}' for v in _synth_err]} (n={_n_all:,}) | test n={_n_test:,}")

# ===========================================================================
# FIGURE 1 — pitch-contour comparison (ported into this script 2026-08-18).
#
# WHY THIS IS NOT A PORT OF THE OLD FIGURE. The Figure 1 previously embedded in
# the .docx had no generator, and its panel titles are FALSE against the
# metadata (verified 2026-08-18 by enumerating all 20 s0368 variations):
#   - it claimed "v00: ground truth Correct for all syllables", but NO s0368
#     variation is error-free; 0010_s0368_v00 has errors at positions 4 and 7;
#   - it claimed "T3->T2 error injected at syllable 1 (v01)", but
#     0010_s0368_v01's errors are pos 2 (T4->T1) and pos 4 (T3->T1) - it
#     contains no T3->T2 error at all.
# This generator therefore SELECTS A REAL PAIR from the metadata rather than
# reproducing an unsupported illustration, and prints the ids it used.
#
# Selection rule (deterministic): among all (sentence, voice-profile) groups,
# find a syllable whose intended tone is T3 whereproduced tone is T3 in one
# variation and T2 in another - same sentence, same speaker profile, so the
# contrast isolates the injected error rather than the voice.  Ties broken by
# (fewest syllables, fewest total errors, sentence_idx, syllable index).
#
# Syllable boundaries are NOT force-aligned; the shaded band is a uniform
# proportional segment, the same approximation the HuBERT head uses for
# segment mean-pooling. It is labelled as approximate in the figure.
# ===========================================================================
try:
    import librosa
except ImportError:
    raise SystemExit(
        "FATAL: Figure 1 needs librosa (F0 extraction).\n"
        "       Run this script with the Windows venv: code\\scripts\\venv\\Scripts\\python.exe")

with open(META / "all_metadata.json") as f:
    _all = json.load(f)

_groups = collections.defaultdict(list)
for _r in _all:
    _groups[(_r["source_file"], _r["sentence_idx"],
             _r["voice_model"], _r["pitch_shift"], _r["speed_factor"])].append(_r)

_cands = []
for _key, _rs in _groups.items():
    if len(_rs) < 2:
        continue
    for _p in range(_rs[0]["num_syllables"]):
        if _rs[0]["ref_tones"][_p] != 3:
            continue
        _ok  = [r for r in _rs if r["prod_tones"][_p] == 3]
        _bad = [r for r in _rs if r["prod_tones"][_p] == 2]
        if _ok and _bad:
            _c, _e = _ok[0], _bad[0]
            _cands.append((_c["num_syllables"], _c["num_errors"] + _e["num_errors"],
                           _key[1], _p, _c["id"], _e["id"]))
if not _cands:
    raise SystemExit("FATAL: no T3-correct / T3->T2 pair found in all_metadata.json")
_cands.sort()
_nsyl, _, _sidx, _pos, _cid, _eid = _cands[0]
_byid = {r["id"]: r for r in _all}
_crec, _erec = _byid[_cid], _byid[_eid]
_syl = _crec["original_pinyin"].split()[_pos]

def _f0_semitones(rec):
    y, sr = librosa.load(rec["audio_path"].replace("\\", "/"), sr=22050)
    f0 = librosa.yin(y, fmin=80, fmax=400, sr=sr)          # autocorrelation-family
    t = librosa.times_like(f0, sr=sr)
    st = 12.0 * np.log2(np.clip(f0, 1e-6, None) / 100.0)   # semitones re 100 Hz
    st[(f0 < 80) | (f0 > 400)] = np.nan
    return t, st, len(y) / sr

_tc, _sc, _durc = _f0_semitones(_crec)
_te, _se, _dure = _f0_semitones(_erec)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.62, 5.84), dpi=100)
for _ax, (_t, _s, _dur, _rec, _color, _shade, _title, _note) in zip(
    (ax1, ax2),
    [(_tc, _sc, _durc, _crec, "#2E75B6", "#D6E4F2",
      f"(a) Correct T3 production — syllable {_pos+1} ({_syl})",
      f"{_crec['id']}: intended T3 produced as T3"),
     (_te, _se, _dure, _erec, "#C0392B", "#F5D6D2",
      f"(b) T3→T2 error injected at syllable {_pos+1} ({_syl})",
      f"{_erec['id']}: Phase Vocoder reshapes the F0 trajectory")]):
    _ax.plot(_t, _s, color=_color, lw=2.0)
    _seg = _dur / _rec["num_syllables"]
    _ax.axvspan(_pos * _seg, (_pos + 1) * _seg, color=_shade, alpha=0.85, zorder=0)
    for _lbl, _hz, _c in (("T1", 200, "#7030A0"), ("T2", 168, "#1E7145"),
                          ("T3", 133, "#2E75B6"), ("T4", 112, "#C0392B")):
        _y = 12.0 * np.log2(_hz / 100.0)
        _ax.axhline(_y, color=_c, ls=":", lw=0.9, alpha=0.55)
        _ax.text(_dur * 1.005, _y, _lbl, fontsize=8, color=_c, va="center")
    _ax.set_title(_title + f"\n{_note}", fontsize=11, fontweight="bold")
    _ax.set_xlabel("Time (s)"); _ax.set_xlim(0, _dur * 1.03)
    _ax.grid(axis="y", alpha=0.25)
ax1.set_ylabel("F0 (semitones re 100 Hz)")
fig.text(0.5, 0.015,
         f"Same sentence (index {_sidx}) and identical speaker profile "
         f"({_crec['voice_model']}, pitch {_crec['pitch_shift']:+g} st, speed {_crec['speed_factor']:g}) "
         f"in both panels, so the contrast isolates the injected tone error. "
         f"F0 via YIN (80–400 Hz). Shaded band = uniform proportional segment for syllable "
         f"{_pos+1} of {_rec['num_syllables']} (approximate; not force-aligned).",
         ha="center", fontsize=7.5, color="#555555", style="italic")
plt.tight_layout(rect=[0, 0.035, 1, 1])
plt.savefig(OUT / "fig1_pitch_contour_v2.png", dpi=100)
plt.close()
print(f"fig1: correct={_cid} error={_eid} syllable={_pos+1}/{_nsyl} ({_syl}) "
      f"profile={_crec['voice_model']}")
