"""
07_evaluate_real_latic.py — Sim-to-Real evaluation on the REAL LATIC corpus.

Evaluates the three trained models (CNN-LSTM baseline, Wav2Vec2-LoRA, HuBERT-LoRA)
on real L2 learner speech from LATIC, using the SAME ground-truth construction as
the synthetic pipeline:

    reference tone  = Original_Notations  (what the learner SHOULD have said)
    produced tone   = Testing_Notations   (what annotators heard the learner say)
    error label     = 1  iff  produced != reference   (per tone-bearing syllable)

Models predict on the real AUDIO; predictions are converted to binary error
decisions exactly as in the synthetic evaluation (05_evaluate_tonal_error_detection.py):
    - Baseline: direct binary output per syllable (uniform temporal partition).
    - SSL: greedy CTC decode -> positional alignment with reference tones ->
      error iff decoded tone != reference tone.

Outputs:
    synthetic_dataset/results/real_latic/results_real_latic.json
    synthetic_dataset/results/real_latic/figure_real_latic.png   (bar chart + CMs)
    A console table ready to paste into the paper.

USAGE
-----
    python Step_3/07_evaluate_real_latic.py                # evaluate all models
    python Step_3/07_evaluate_real_latic.py --inspect      # just list LATIC layout
    python Step_3/07_evaluate_real_latic.py --models baseline w2v2

REQUIREMENTS
------------
    - LATIC corpus at <project_root>/LATIC/ (see README).
    - Trained checkpoints:
        synthetic_dataset/models/baseline_sequence_tagger/best_model.pt
        synthetic_dataset/models/lora_unfrozen/final_best          (Wav2Vec2 PEFT)
        synthetic_dataset/models/hubert_lora/final_best            (HuBERT PEFT)
      (adjust MODEL paths below if yours differ)
    - Synthetic train features+metadata present (the baseline scaler is fitted on
      the synthetic TRAIN split — this is deliberate: the sim-to-real question is
      whether models trained purely on synthetic data transfer to real speech).

NOTE ON AUDIO MAPPING
---------------------
LATIC names each audio file by the 9-digit utterance ID found at the start of
every annotation line (session digit + 4-digit speaker ID + 4-digit sentence
ID, e.g. "000100001" in 0010.TXT). The audio belongs in LATIC/WAVA/ — if that
folder is empty, extract the audio from the downloaded "LATIC Speech
Corpus.zip" into it. Run with --inspect to verify; adjust AUDIO_PATTERNS if
your extraction nested the files differently.
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

# ==============================================================================
# PATHS / CONFIG
# ==============================================================================
SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent.parent  # project root

LATIC_DIR = BASE_DIR / "LATIC"
ORIG_DIR = LATIC_DIR / "SCRIPT" / "Original_Notations"
TEST_DIR = LATIC_DIR / "SCRIPT" / "Testing_Notations"

SYN_DIR = BASE_DIR / "synthetic_dataset"
METADATA_DIR = SYN_DIR / "metadata"
FEATURE_DIR = SYN_DIR / "features" / "baseline_enhanced"

BASELINE_CKPT     = SYN_DIR / "models" / "baseline_sequence_tagger" / "best_model.pt"
W2V2_CKPT         = SYN_DIR / "models" / "lora_unfrozen" / "final_best"
HUBERT_CKPT       = SYN_DIR / "models" / "lora_hubert_5class" / "final_best"
HUBERT_BINARY_CKPT = SYN_DIR / "models" / "lora_hubert_binary" / "final_best"

W2V2_BASE = "jonatasgrosman/wav2vec2-large-xlsr-53-chinese-zh-cn"
HUBERT_BASE = "TencentGameMate/chinese-hubert-base"

OUT_DIR = SYN_DIR / "results" / "real_latic"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# LATIC names audio by the 9-digit utterance ID found at the start of each
# annotation line (session + 4-digit speaker + 4-digit sentence, e.g. 000100001).
# Actual layout: WAVA/SPEAKER{spk}/SESSION{ses}/{uid}.WAV
# Placeholders: {uid}=9-digit utterance ID, {spk}=speaker ID (= TXT stem),
#               {ses}=session digit (first digit of uid)
AUDIO_PATTERNS = [
    "WAVA/SPEAKER{spk}/SESSION{ses}/{uid}.WAV",
    "WAVA/SPEAKER{spk}/SESSION{ses}/{uid}.wav",
    "WAVA/SPEAKER{spk}/{uid}.WAV",
    "WAVA/{uid}.WAV",
    "WAVA/{uid}.wav",
    "WAVA/{spk}/{uid}.wav",
]

# Baseline feature parameters — MUST mirror Step_1/03_extract_baseline_features.py
SAMPLE_RATE = 22050
N_MFCC = 13
N_FFT = 2048
HOP_LENGTH = 512
F_MIN = 80
F_MAX = 400
RAW_FEATURE_DIM = (N_MFCC + 1) * 3      # 42
CONDENSED_FEATURE_DIM = RAW_FEATURE_DIM * 6  # 252

SSL_SR = 16000
VOCAB_DICT = {"<pad>": 0, "<s>": 1, "</s>": 2, "<unk>": 3, "|": 4,
              "1": 5, "2": 6, "3": 7, "4": 8, "5": 9}

LINE_ID_PATTERN = re.compile(r"^﻿?(\d+)\t")


# ==============================================================================
# LATIC PARSING (mirrors Step_1/00_extract_latic_tone_confusion.py)
# ==============================================================================
def parse_line(line):
    """Returns (utterance_id or None, token list)."""
    m = LINE_ID_PATTERN.match(line)
    uid = m.group(1) if m else None
    cleaned = LINE_ID_PATTERN.sub("", line).strip()
    return uid, cleaned.split()


def tonal_positions(tokens):
    """Indices of tone-bearing tokens (those ending in a digit)."""
    return [i for i, s in enumerate(tokens) if s and s[-1].isdigit()]


def tones_of(tokens):
    """Tone per tone-bearing token (skip non-tonal tokens, as in script 00)."""
    return [int(s[-1]) for s in tokens if s and s[-1].isdigit()]


def locate_audio(spk, uid):
    ses = uid[0] if uid else "0"
    for pat in AUDIO_PATTERNS:
        p = LATIC_DIR / pat.format(spk=spk, uid=uid, ses=ses)
        if p.exists():
            return p
    return None


def build_eval_set(verbose=True):
    """Returns list of dicts: {audio, ref_tones, prod_tones, y_true} per utterance."""
    items, missing_audio, skipped_align = [], 0, 0
    txts = sorted(f for f in ORIG_DIR.iterdir() if f.suffix.upper() == ".TXT")
    for orig_file in txts:
        test_file = TEST_DIR / orig_file.name
        if not test_file.exists():
            continue
        with open(orig_file, encoding="utf-8") as fo, open(test_file, encoding="utf-8") as ft:
            orig_lines = [l for l in fo if l.strip()]
            test_lines = [l for l in ft if l.strip()]
        for lo, lt in zip(orig_lines, test_lines):
            uid, orig_tokens = parse_line(lo)
            _, test_tokens = parse_line(lt)
            ref = tones_of(orig_tokens)
            prod = tones_of(test_tokens)
            n = min(len(ref), len(prod))
            if n == 0 or uid is None:
                skipped_align += 1
                continue
            ref, prod = ref[:n], prod[:n]
            audio = locate_audio(orig_file.stem, uid)
            if audio is None:
                missing_audio += 1
                continue
            items.append({
                "audio": str(audio),
                "uid": uid,
                "n_syl_full": len(orig_tokens),          # incl. non-tonal, for partitioning
                "tonal_idx": tonal_positions(orig_tokens)[:n],  # positions of scored tokens
                "ref_tones": ref,
                "prod_tones": prod,
                "y_true": [int(r != p) for r, p in zip(ref, prod)],
            })
    if verbose:
        n_tok = sum(len(x["y_true"]) for x in items)
        n_err = sum(sum(x["y_true"]) for x in items)
        print(f"✅ LATIC eval set: {len(items)} utterances, {n_tok:,} tone tokens, "
              f"real TER = {100.0 * n_err / max(n_tok, 1):.2f}%")
        if missing_audio:
            print(f"⚠️  {missing_audio} utterances skipped: audio file not found "
                  f"(edit AUDIO_PATTERNS at the top of this script).")
        if skipped_align:
            print(f"ℹ️  {skipped_align} lines skipped (no tone-bearing syllables).")
    return items


# ==============================================================================
# BASELINE
# ==============================================================================
def extract_baseline_features(audio_path, num_syllables):
    """Identical to Step_1/03_extract_baseline_features.extract_and_condense_features."""
    import librosa
    y, sr = librosa.load(audio_path, sr=SAMPLE_RATE)
    mf = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=N_MFCC, n_fft=N_FFT, hop_length=HOP_LENGTH)
    mfd = librosa.feature.delta(mf)
    mfdd = librosa.feature.delta(mf, order=2)
    pitches, mags = librosa.piptrack(y=y, sr=sr, n_fft=N_FFT, hop_length=HOP_LENGTH,
                                     fmin=F_MIN, fmax=F_MAX)
    f0 = np.array([pitches[mags[:, t].argmax(), t] for t in range(pitches.shape[1])]).reshape(1, -1)
    f0d = librosa.feature.delta(f0, width=3, axis=1)
    f0dd = librosa.feature.delta(f0, order=2, width=3, axis=1)
    m = min(mf.shape[1], f0.shape[1], f0d.shape[1], f0dd.shape[1])
    raw = np.vstack([mf[:, :m], f0[:, :m], mfd[:, :m], f0d[:, :m], mfdd[:, :m], f0dd[:, :m]])

    total = raw.shape[1]
    fpt = total / num_syllables
    out = []
    for i in range(num_syllables):
        a, b = int(i * fpt), int((i + 1) * fpt)
        if i == num_syllables - 1:
            b = total
        seg = raw[:, a:b]
        if seg.shape[1] < 3:
            if seg.shape[1] == 0:
                out.append(np.zeros(CONDENSED_FEATURE_DIM)); continue
            mu, sd = seg.mean(1), seg.std(1)
            out.append(np.concatenate([mu, sd] * 3)); continue
        L = seg.shape[1]; s1, s2 = L // 3, 2 * (L // 3)
        parts = []
        for sub in (seg[:, :s1], seg[:, s1:s2], seg[:, s2:]):
            if sub.shape[1] == 0:
                parts += [np.zeros(RAW_FEATURE_DIM), np.zeros(RAW_FEATURE_DIM)]
            else:
                parts += [sub.mean(1), sub.std(1)]
        out.append(np.concatenate(parts))
    return np.array(out, dtype=np.float32)


def eval_baseline(items):
    import importlib.util as ilu
    import torch
    spec = ilu.spec_from_file_location(
        "baseline_mod", SCRIPT_DIR.parent / "Step_2" / "01_train_baseline_model.py")
    mod = ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = mod.CNN_LSTM_Baseline(input_dim=mod.INPUT_DIM, hidden_dim=mod.HIDDEN_DIM).to(device)
    model.load_state_dict(torch.load(BASELINE_CKPT, map_location=device))
    model.eval()

    # Scaler fitted on synthetic TRAIN split (the sim-to-real condition).
    scaler = mod.GlobalScaler()
    with open(METADATA_DIR / "train_metadata.json", encoding="utf-8") as f:
        scaler.fit(FEATURE_DIR / "train", json.load(f))

    try:
        from tqdm import tqdm
    except ImportError:
        tqdm = lambda x, **k: x
    y_true, y_pred = [], []
    with torch.no_grad():
        for it in tqdm(items, desc="Baseline on LATIC"):
            # Partition over ALL syllables (incl. non-tonal), as in synthesis,
            # then keep predictions at tone-bearing positions only.
            syls = it["n_syl_full"]
            feats = extract_baseline_features(it["audio"], syls)
            feats = scaler.transform(feats)
            x = torch.tensor(feats, dtype=torch.float32).unsqueeze(0).to(device)
            logits = model(x)                       # [1, T, 2]
            preds = logits.argmax(-1).squeeze(0).cpu().numpy().tolist()
            # score only the tone-bearing token positions (parallel to y_true)
            sel = [preds[i] if i < len(preds) else 0 for i in it["tonal_idx"]]
            y_true += it["y_true"]
            y_pred += sel
    return np.array(y_true), np.array(y_pred)


# ==============================================================================
# SSL (Wav2Vec2 / HuBERT) — greedy CTC + positional alignment, as in Step_2/05
# ==============================================================================
def greedy_ctc_decode(logits_2d, blank_id=0):
    import torch
    raw = torch.argmax(logits_2d, dim=-1).tolist()
    collapsed, prev = [], None
    for tok in raw:
        if tok != prev:
            collapsed.append(tok)
        prev = tok
    return [t for t in collapsed if t != blank_id]


def build_ssl_model(which="w2v2", ckpt=None, to_device=True):
    """
    Construct a CTC SSL base model, neutralize PEFT's gradient-checkpointing prep
    path, and attach the saved adapter.

    Factored out of eval_ssl so Step_2/07_redecode_predictions.py loads these
    checkpoints through EXACTLY this code path rather than a second reimplementation
    (a divergent copy is what produced the NotImplementedError on 2026-08-14).

    Returns (model, feature_extractor, device).
    """
    import types
    import torch
    from transformers import (Wav2Vec2ForCTC, HubertForCTC, Wav2Vec2FeatureExtractor)
    from peft import PeftModel

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if which == "w2v2":
        base_name, default_ckpt, cls = W2V2_BASE, W2V2_CKPT, Wav2Vec2ForCTC
    else:
        base_name, default_ckpt, cls = HUBERT_BASE, HUBERT_CKPT, HubertForCTC
    ckpt = default_ckpt if ckpt is None else ckpt

    fe = Wav2Vec2FeatureExtractor.from_pretrained(base_name)
    base = cls.from_pretrained(base_name, vocab_size=len(VOCAB_DICT),
                               ignore_mismatched_sizes=True,
                               ctc_loss_reduction="mean", pad_token_id=0)

    # Same workaround as the training scripts: Wav2Vec2/HuBERT have no input
    # embeddings, but PEFT calls enable_input_require_grads() when the saved
    # adapter config has gradient checkpointing enabled. Neutralize both
    # (irrelevant for inference).
    inner = base.wav2vec2 if which == "w2v2" else base.hubert
    base.get_input_embeddings = lambda: inner.feature_projection
    inner.get_input_embeddings = lambda: inner.feature_projection
    base.enable_input_require_grads = types.MethodType(lambda self: None, base)
    if getattr(base.config, "gradient_checkpointing", False):
        base.config.gradient_checkpointing = False

    model = PeftModel.from_pretrained(base, str(ckpt))
    if to_device:
        model = model.to(device)
    model.eval()
    return model, fe, device


def eval_ssl(items, which="w2v2"):
    import librosa
    import torch

    model, fe, device = build_ssl_model(which)

    try:
        from tqdm import tqdm
    except ImportError:
        tqdm = lambda x, **k: x
    print(f"   device: {device}")
    y_true, y_pred, n_undecoded = [], [], 0
    with torch.no_grad():
        for it in tqdm(items, desc=f"{which} on LATIC"):
            wav, _ = librosa.load(it["audio"], sr=SSL_SR)
            inputs = fe(wav, sampling_rate=SSL_SR, return_tensors="pt").input_values.to(device)
            logits = model(inputs).logits.squeeze(0).cpu()
            decoded = [pid - 4 for pid in greedy_ctc_decode(logits) if 5 <= pid <= 9]
            ref = it["ref_tones"]
            n = min(len(decoded), len(ref))
            n_undecoded += len(ref) - n
            y_true += it["y_true"][:n]
            y_pred += [int(decoded[j] != ref[j]) for j in range(n)]
    cov = len(y_true) / (len(y_true) + n_undecoded) if (len(y_true) + n_undecoded) else 0.0
    print(f"   {which}: decoded coverage = {100 * cov:.1f}% of tone tokens")
    return np.array(y_true), np.array(y_pred), cov


# ==============================================================================
# SSL BINARY (HuBERT) — per-syllable uniform pooling, no CTC
# ==============================================================================
def eval_ssl_binary(items):
    """
    Evaluate the HuBERT Binary Classifier on real LATIC speech.

    Replaces the CTC decode path (eval_ssl with which='hubert') with uniform
    temporal segmentation + mean pooling, producing exactly one binary prediction
    per tone-bearing syllable and achieving 100% token coverage.

    The model loaded here is HubertBinaryClassifier wrapped by PEFT (LoRA).
    We load the base model class from 03_train_hubert.py via importlib so the
    architecture definition stays in a single canonical location.
    """
    import importlib.util as ilu
    import librosa
    import torch

    # Load HubertBinaryClassifier class from the training script
    train_script = SCRIPT_DIR.parent / "Step_2" / "03_train_hubert.py"
    spec = ilu.spec_from_file_location("train_hubert", train_script)
    train_mod = ilu.module_from_spec(spec)
    spec.loader.exec_module(train_mod)
    HubertBinaryClassifier = train_mod.HubertBinaryClassifier

    from transformers import Wav2Vec2FeatureExtractor
    from peft import PeftModel

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    fe   = Wav2Vec2FeatureExtractor.from_pretrained(HUBERT_BASE)
    base = HubertBinaryClassifier(HUBERT_BASE)

    model = PeftModel.from_pretrained(base, str(HUBERT_BINARY_CKPT)).to(device)
    model.eval()

    try:
        from tqdm import tqdm
    except ImportError:
        tqdm = lambda x, **k: x

    print(f"   device: {device}")
    y_true, y_pred = [], []
    with torch.no_grad():
        for it in tqdm(items, desc="HuBERT-Binary on LATIC"):
            wav, _ = librosa.load(it["audio"], sr=SSL_SR)
            inputs_obj = fe(wav, sampling_rate=SSL_SR, return_tensors="pt")
            input_values = inputs_obj.input_values.to(device)

            n_syl = len(it["ref_tones"])
            n_syl_t = torch.tensor([n_syl], dtype=torch.long, device=device)

            out    = model(input_values=input_values, n_syllables=n_syl_t)
            preds  = out.logits.argmax(-1).squeeze(0).cpu().tolist()  # [n_syl]
            # preds length matches n_syl exactly (uniform segmentation)
            n = min(len(preds), len(it["y_true"]))
            y_true += it["y_true"][:n]
            y_pred += preds[:n]

    cov = 1.0  # per-syllable pooling always covers 100% of tokens
    print(f"   HuBERT-Binary: token coverage = 100.0% ✓")
    return np.array(y_true), np.array(y_pred), cov


# ==============================================================================
# METRICS / REPORT
# ==============================================================================
def metrics(y_true, y_pred):
    from sklearn.metrics import (accuracy_score, f1_score, precision_score,
                                 recall_score, confusion_matrix)
    return {
        "n_tokens": int(len(y_true)),
        "ter": float(np.mean(y_true)),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
        "error_f1": float(f1_score(y_true, y_pred, pos_label=1, zero_division=0)),
        "error_precision": float(precision_score(y_true, y_pred, pos_label=1, zero_division=0)),
        "error_recall": float(recall_score(y_true, y_pred, pos_label=1, zero_division=0)),
        "cm": confusion_matrix(y_true, y_pred, labels=[0, 1]).tolist(),
    }


def mcnemar_test(y_true, pred_a, pred_b):
    """McNemar's chi-squared with continuity correction on paired predictions."""
    a_ok = (pred_a == y_true)
    b_ok = (pred_b == y_true)
    n01 = int(np.sum(a_ok & ~b_ok))
    n10 = int(np.sum(~a_ok & b_ok))
    if n01 + n10 == 0:
        return {"chi2": 0.0, "p": 1.0, "n01": n01, "n10": n10}
    chi2 = (abs(n01 - n10) - 1) ** 2 / (n01 + n10)
    try:
        from scipy.stats import chi2 as chi2_dist
        p = float(chi2_dist.sf(chi2, df=1))
    except ImportError:
        p = float("nan")
    return {"chi2": float(chi2), "p": p, "n01": n01, "n10": n10}


def make_figure(results, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    names = list(results.keys())
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    ks = ["accuracy", "macro_f1", "error_f1"]
    x = np.arange(len(ks)); w = 0.8 / max(len(names), 1)
    for i, nm in enumerate(names):
        vals = [results[nm][k] for k in ks]
        axes[0].bar(x + i * w, vals, w, label=nm)
        for xi, v in zip(x + i * w, vals):
            axes[0].text(xi, v + .01, f"{v:.2f}", ha="center", fontsize=8)
    axes[0].set_xticks(x + w * (len(names) - 1) / 2)
    axes[0].set_xticklabels(["Accuracy", "Macro F1", "Error F1"])
    axes[0].set_ylim(0, 1); axes[0].legend(); axes[0].set_title("Real LATIC — performance")
    axes[1].axis("off")
    lines = ["Error-class P / R (real LATIC):", ""]
    for nm in names:
        r = results[nm]
        lines.append(f"{nm}:  P={r['error_precision']:.3f}  R={r['error_recall']:.3f}  "
                     f"(n={r['n_tokens']:,})")
    axes[1].text(0, .8, "\n".join(lines), fontsize=11, va="top", family="monospace")
    plt.tight_layout(); plt.savefig(path, dpi=200)
    print(f"📈 Figure saved: {path}")


def main():
    global BASELINE_CKPT, W2V2_CKPT, HUBERT_BINARY_CKPT
    ap = argparse.ArgumentParser()
    ap.add_argument("--inspect", action="store_true", help="list LATIC layout and exit")
    ap.add_argument("--models", nargs="+", default=["baseline", "w2v2", "hubert_binary"],
                    choices=["baseline", "w2v2", "hubert", "hubert_binary"])
    ap.add_argument("--seed", type=int, default=None,
                    help="If set, load seed-specific checkpoints (best_model_seed{N}.pt, "
                         "lora_hubert_binary_seed{N}, lora_unfrozen_seed{N}) and write "
                         "seed-tagged real-LATIC outputs for multi-seed aggregation (issue #3). "
                         "NOTE the asymmetry: at seed 42 the baseline and HuBERT resolve to the "
                         "UNSUFFIXED default checkpoints, but W2V2 resolves to "
                         "lora_unfrozen_seed42 — a different model from the default "
                         "lora_unfrozen. Use --w2v2-ckpt to pin W2V2 explicitly.")
    ap.add_argument("--w2v2-ckpt", default=None,
                    help="Explicit path to a Wav2Vec2 final_best dir. Overrides both the "
                         "default and any --seed resolution. Use this whenever the W2V2 "
                         "checkpoint identity matters to the claim being tested.")
    ap.add_argument("--tag", default=None,
                    help="Suffix for the output filename, e.g. --tag _default_ckpt. Lets two "
                         "runs that differ ONLY in checkpoint be compared without overwriting "
                         "each other.")
    args = ap.parse_args()

    seed = args.seed
    if seed is not None:
        _bsuf = "" if seed == 42 else f"_seed{seed}"
        BASELINE_CKPT      = SYN_DIR / "models" / "baseline_sequence_tagger" / f"best_model{_bsuf}.pt"
        HUBERT_BINARY_CKPT = SYN_DIR / "models" / f"lora_hubert_binary{_bsuf}" / "final_best"
        W2V2_CKPT          = SYN_DIR / "models" / f"lora_unfrozen_seed{seed}" / "final_best"
        print(f"🌱 Seed {seed}: using checkpoints\n   {BASELINE_CKPT}\n"
              f"   {HUBERT_BINARY_CKPT}\n   {W2V2_CKPT}")

    if args.w2v2_ckpt:
        W2V2_CKPT = Path(args.w2v2_ckpt)
        if not W2V2_CKPT.exists():
            sys.exit(f"❌ --w2v2-ckpt does not exist: {W2V2_CKPT}")

    # Provenance stamp: which weights actually produced this run's numbers.
    # Printed unconditionally because a checkpoint mismatch here silently turns a
    # comparison into a comparison of two different models (2026-08-14).
    import hashlib
    _adapter = W2V2_CKPT / "adapter_model.safetensors"
    if "w2v2" in args.models and _adapter.exists():
        _md5 = hashlib.md5(_adapter.read_bytes()).hexdigest()
        print(f"🔎 W2V2 checkpoint: {W2V2_CKPT}\n   adapter md5: {_md5}")

    if args.inspect:
        print(f"LATIC dir: {LATIC_DIR}  (exists: {LATIC_DIR.exists()})")
        for p in sorted(LATIC_DIR.rglob("*"))[:80]:
            print("  ", p.relative_to(LATIC_DIR))
        return

    if not ORIG_DIR.exists() or not TEST_DIR.exists():
        sys.exit(f"❌ LATIC annotations not found under {LATIC_DIR}/SCRIPT/ — "
                 f"download from IEEE DataPort (see README).")

    items = build_eval_set()
    if not items:
        sys.exit("❌ No utterances with located audio. Run --inspect and adjust AUDIO_PATTERNS.")

    results, preds = {}, {}
    ref_concat = np.concatenate([np.array(it["y_true"]) for it in items])

    if "baseline" in args.models:
        print("\n🔄 Evaluating CNN-LSTM baseline on real LATIC ...")
        yt, yp = eval_baseline(items)
        results["Baseline (CNN-LSTM)"] = metrics(yt, yp)
        preds["baseline"] = (yt, yp)
    if "w2v2" in args.models:
        print("\n🔄 Evaluating Wav2Vec2-LoRA on real LATIC ...")
        yt, yp, cov = eval_ssl(items, "w2v2")
        results["LoRA-Wav2Vec2"] = metrics(yt, yp) | {"decoded_coverage": cov}
        preds["w2v2"] = (yt, yp)
    if "hubert" in args.models:
        print("\n🔄 Evaluating HuBERT-LoRA (CTC) on real LATIC ...")
        yt, yp, cov = eval_ssl(items, "hubert")
        results["LoRA-HuBERT (CTC)"] = metrics(yt, yp) | {"decoded_coverage": cov}
        preds["hubert"] = (yt, yp)
    if "hubert_binary" in args.models:
        print("\n🔄 Evaluating HuBERT-Binary (no CTC) on real LATIC ...")
        yt, yp, cov = eval_ssl_binary(items)
        results["LoRA-HuBERT-Binary"] = metrics(yt, yp) | {"decoded_coverage": cov}
        preds["hubert_binary"] = (yt, yp)

    # Paired McNemar (only over the token prefix both models cover)
    if "baseline" in preds and "w2v2" in preds:
        n = min(len(preds["baseline"][0]), len(preds["w2v2"][0]))
        results["McNemar_Baseline_vs_W2V2"] = mcnemar_test(
            preds["baseline"][0][:n], preds["baseline"][1][:n], preds["w2v2"][1][:n])

    # Record which weights produced these numbers, so a future reader never has to
    # infer the checkpoint from a filename again.
    _osuf = args.tag if args.tag else ("" if seed is None else f"_seed{seed}")
    out = OUT_DIR / f"results_real_latic{_osuf}.json"
    if out.exists():
        print(f"⚠️  Overwriting existing {out.name} (this script does not merge).")

    import sys as _sys, pathlib as _pl
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
    from provenance import write_results, checkpoint_fingerprint
    # Every model evaluated gets a HASHED checkpoint, not a bare path string. A path
    # only says which file was opened; the md5 says which weights were in it. That
    # distinction is the whole reason this block exists (see provenance.py header) —
    # recording two of the three as plain strings would leave exactly the gap that
    # let a "regenerated" number silently come from a different model.
    write_results(out, results, script=__file__,
                  checkpoint=(W2V2_CKPT if "w2v2" in args.models else None),
                  decode_seed=seed, batch_size=1, group_by_length=False,
                  models_evaluated=args.models,
                  baseline_ckpt=(checkpoint_fingerprint(BASELINE_CKPT)
                                 if "baseline" in args.models else None),
                  hubert_ckpt=(checkpoint_fingerprint(HUBERT_CKPT)
                               if "hubert" in args.models else None),
                  hubert_binary_ckpt=(checkpoint_fingerprint(HUBERT_BINARY_CKPT)
                                      if "hubert_binary" in args.models else None),
                  scaler='synthetic-fitted scaler applied to real audio (deliberate: '
                         'that IS the sim-to-real question, not a bug)',
                  sampler_note='batch_size=1: every evaluator loops one utterance at a '
                               'time, so there is no padding and no length grouping, and '
                               'batch composition cannot move these numbers.',
                  seed_flag_note=("--seed resolves W2V2 to lora_unfrozen_seed{N} but the "
                                  "baseline/HuBERT to their UNSUFFIXED defaults at seed 42; "
                                  "use --w2v2-ckpt to pin explicitly"))
    print(f"\n✅ Results saved: {out}")

    # Standardized per-seed real-domain metrics for the multi-seed aggregator (08).
    if seed is not None:
        ms_dir = SYN_DIR / "results" / "multiseed" / "real"
        ms_dir.mkdir(parents=True, exist_ok=True)
        short = {"Baseline (CNN-LSTM)": "baseline",
                 "LoRA-Wav2Vec2": "w2v2",
                 "LoRA-HuBERT-Binary": "hubert"}
        for nm, r in results.items():
            if nm.startswith("McNemar") or nm not in short:
                continue
            rec = {"model": nm, "domain": "real", "seed": int(seed),
                   "accuracy": r["accuracy"], "macro_f1": r["macro_f1"],
                   "error_f1": r["error_f1"], "error_precision": r["error_precision"],
                   "error_recall": r["error_recall"]}
            import sys as _sys, pathlib as _pl
            _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
            from provenance import write_results as _wr
            # `--seed` resolves ASYMMETRICALLY here: baseline and HuBERT take the
            # `_seed{S}` checkpoints, but W2V2 takes `lora_unfrozen_seed{S}`
            # unconditionally, so `--seed 42` gives the other two their DEFAULT
            # weights and W2V2 a different run. That asymmetry produced the Mode 3
            # false finding. Recording `decode_seed` separately and letting
            # `training_seed` be derived from each model's own checkpoint path makes
            # the mismatch visible in the stamp instead of hidden behind one number.
            _wr(ms_dir / f"{short[nm]}_seed{seed}.json", rec, script=__file__,
                decode_seed=seed, batch_size=1, group_by_length=False,
                checkpoint=(W2V2_CKPT if nm == "LoRA-Wav2Vec2" else
                            BASELINE_CKPT if nm.startswith("Baseline") else
                            HUBERT_BINARY_CKPT),
                sampler_note='per-utterance evaluation loop; no padding, no length '
                             'grouping. Same run as the sibling results_real_latic file.')
        print(f"✅ Multi-seed real metrics saved under {ms_dir}")

    # Select model rows by SHAPE, not by name — the results dict also carries
    # non-metric entries (McNemar_*, _provenance), and a name-prefix filter has to
    # be updated every time one is added.
    model_rows = {k: v for k, v in results.items()
                  if isinstance(v, dict) and "accuracy" in v}

    print("\n================ REAL LATIC RESULTS (paste into paper) ================")
    print(f"{'Model':<22}{'Acc':>8}{'MacroF1':>9}{'ErrF1':>8}{'P_err':>8}{'R_err':>8}{'n':>9}")
    for nm, r in model_rows.items():
        print(f"{nm:<22}{r['accuracy']:>8.4f}{r['macro_f1']:>9.4f}{r['error_f1']:>8.4f}"
              f"{r['error_precision']:>8.4f}{r['error_recall']:>8.4f}{r['n_tokens']:>9,}")
    make_figure(model_rows, OUT_DIR / "figure_real_latic.png")


if __name__ == "__main__":
    main()
