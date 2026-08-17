"""
03_calibrate_floor.py  —  the cheap baseline you beat (Option D)
================================================================
The synthetic-only models massively over-flag on real speech (predict error far
more often than the true 7.6% rate). A free, no-training fix is prior correction:
re-weight the posterior by the real/synthetic class-prior ratio, which shifts the
decision threshold. This shows how much of the failure is *just* miscalibration
vs. genuinely poor discrimination — the gap that real fine-tuning has to close.

HONESTY NOTE: the real-world prior (pi_real) is estimated from the 3 POOL
speakers, never from the held-out test speaker — a deployed system would know
the pool prior but not the test speaker's labels. The test speaker's own prior
is reported for transparency but not used in the correction.

Supports both models (--model baseline | hubert) so the floor is symmetric with
the fine-tuning comparison in 01/02.

We report three numbers on the held-out test speaker:
  raw            : argmax @0.5 (the collapse you already report)
  prior_corrected: posterior re-weighted by pool-prior ratio  <- the honest floor
  oracle_thresh  : best threshold chosen on the test set      <- upper bound only

Example:
  python 03_calibrate_floor.py --test-spk 0013 --model baseline
  python 03_calibrate_floor.py --test-spk 0013 --model hubert
"""
import argparse
import json
import importlib.util as ilu
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from sklearn.metrics import f1_score, precision_score, recall_score, accuracy_score

import latic_split as LS
ev = LS.ev

SCRIPT_DIR = Path(__file__).resolve().parent
RESULTS = ev.SYN_DIR / "results" / "efficiency" / "calibration"
RESULTS.mkdir(parents=True, exist_ok=True)
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
PI_SYNTH = 0.30   # synthetic training error prior (TER lambda)


def metrics(yt, yp):
    return {
        "accuracy":        float(accuracy_score(yt, yp)),
        "macro_f1":        float(f1_score(yt, yp, average="macro", zero_division=0)),
        "error_f1":        float(f1_score(yt, yp, pos_label=1, zero_division=0)),
        "error_precision": float(precision_score(yt, yp, pos_label=1, zero_division=0)),
        "error_recall":    float(recall_score(yt, yp, pos_label=1, zero_division=0)),
    }


def scores_baseline(test):
    """Synthetic-pretrained CNN-LSTM + synthetic scaler -> p(error) per tonal token."""
    _b = ilu.spec_from_file_location("basemod", SCRIPT_DIR.parent / "Step_2" / "01_train_baseline_model.py")
    B = ilu.module_from_spec(_b); _b.loader.exec_module(B)

    model = B.CNN_LSTM_Baseline(input_dim=B.INPUT_DIM, hidden_dim=B.HIDDEN_DIM).to(DEVICE)
    model.load_state_dict(torch.load(ev.BASELINE_CKPT, map_location=DEVICE))
    model.eval()

    scaler = B.GlobalScaler()
    with open(ev.METADATA_DIR / "train_metadata.json", encoding="utf-8") as f:
        scaler.fit(ev.FEATURE_DIR / "train", json.load(f))

    p_err, yt = [], []
    with torch.no_grad():
        for it in test:
            feats = scaler.transform(ev.extract_baseline_features(it["audio"], it["n_syl_full"]))
            x = torch.tensor(feats, dtype=torch.float32).unsqueeze(0).to(DEVICE)
            probs = F.softmax(model(x).squeeze(0), dim=-1).cpu().numpy()   # [n_syl_full, 2]
            sel = [probs[i, 1] if i < len(probs) else 0.0 for i in it["tonal_idx"]]
            p_err += sel; yt += list(it["y_true"])
    return np.array(p_err), np.array(yt)


def scores_hubert(test):
    """Synthetic-pretrained LoRA-HuBERT-Binary -> p(error) per tonal token.

    Mirrors 02_ft_hubert.py's synthetic_only path and Step_3/07's eval protocol
    (librosa @16 kHz, per-syllable uniform segmentation, one prob per syllable).
    """
    import librosa
    from transformers import Wav2Vec2FeatureExtractor
    from peft import PeftModel

    _h = ilu.spec_from_file_location("hmod", SCRIPT_DIR.parent / "Step_2" / "03_train_hubert.py")
    H = ilu.module_from_spec(_h); _h.loader.exec_module(H)

    base = H.HubertBinaryClassifier(ev.HUBERT_BASE)
    model = PeftModel.from_pretrained(base, str(ev.HUBERT_BINARY_CKPT)).to(DEVICE)
    model.eval()
    fe = Wav2Vec2FeatureExtractor.from_pretrained(ev.HUBERT_BASE)

    p_err, yt = [], []
    with torch.no_grad():
        for it in test:
            if not it["y_true"]:
                continue
            wav, _ = librosa.load(it["audio"], sr=ev.SSL_SR)
            iv = fe(wav, sampling_rate=ev.SSL_SR, return_tensors="pt").input_values.to(DEVICE)
            n_syl = torch.tensor([len(it["y_true"])], dtype=torch.long, device=DEVICE)
            out = model(input_values=iv, n_syllables=n_syl)
            probs = F.softmax(out.logits.squeeze(0), dim=-1).cpu().numpy()  # [n_syl, 2]
            n = min(len(probs), len(it["y_true"]))
            p_err += list(probs[:n, 1]); yt += list(it["y_true"][:n])
    return np.array(p_err), np.array(yt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test-spk", required=True)
    ap.add_argument("--model", choices=["baseline", "hubert"], default="baseline")
    args = ap.parse_args()

    items = LS.load_items()
    test = [it for it in items if it["spk"] == args.test_spk]
    pool = [it for it in items if it["spk"] != args.test_spk]

    # honest prior: pool speakers only (no test labels involved)
    pool_lab = np.concatenate([np.asarray(it["y_true"], dtype=np.int64) for it in pool if it["y_true"]])
    pi_pool = float(pool_lab.mean())

    p_err, yt = (scores_baseline if args.model == "baseline" else scores_hubert)(test)
    pi_test = float(yt.mean())   # reported for transparency, NOT used in correction

    raw = metrics(yt, (p_err >= 0.5).astype(int))

    # prior correction with the POOL prior:
    # score_e = p_e * (pi_pool/pi_synth); score_c = (1-p_e)*((1-pi_pool)/(1-pi_synth))
    se = p_err * (pi_pool / PI_SYNTH)
    sc = (1 - p_err) * ((1 - pi_pool) / (1 - PI_SYNTH))
    corrected = metrics(yt, (se > sc).astype(int))

    # oracle threshold (upper bound; uses test labels — reference only)
    best = {"macro_f1": -1}
    for t in np.linspace(0.05, 0.95, 19):
        m = metrics(yt, (p_err >= t).astype(int))
        if m["macro_f1"] > best["macro_f1"]:
            best = m | {"threshold": float(t)}

    out_obj = {"model": args.model, "test_spk": args.test_spk,
               "pi_pool": pi_pool, "pi_test": pi_test, "pi_synth": PI_SYNTH,
               "n_test_tokens": int(len(yt)),
               "raw": raw, "prior_corrected": corrected, "oracle_thresh": best}
    out = RESULTS / f"calibration_{args.model}_spk{args.test_spk}.json"
    import sys as _sys, pathlib as _pl
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
    from provenance import write_results
    write_results(out, out_obj, script=__file__, model=args.model,
                  checkpoint=(ev.BASELINE_CKPT if args.model == "baseline"
                              else ev.HUBERT_BINARY_CKPT),
                  batch_size=1, group_by_length=False,
                  test_spk=args.test_spk,
                  scaler=("synthetic" if args.model == "baseline" else None),
                  sampler_note='inference only, one utterance at a time; no padding and '
                               'no length grouping, so batch composition cannot move '
                               'these numbers.',
                  seed_note='no seed field: this script draws no random numbers. The '
                            'split is by speaker id, the priors are means over fixed '
                            'label sets, and the threshold sweep is a fixed linspace. '
                            'Absence here is determinism, not an omission.')
    print(json.dumps(out_obj, indent=2))
    print("saved:", out)


if __name__ == "__main__":
    main()
