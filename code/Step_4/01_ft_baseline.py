"""
01_ft_baseline.py  —  CNN-LSTM baseline: label-efficiency on real LATIC
=======================================================================
For one held-out test speaker, evaluate one of three conditions on the real
held-out speaker and write a metrics JSON (used by 04_aggregate_efficiency.py
to build the data-efficiency curve):

  --mode synthetic_only   zero-shot: synthetic-pretrained model, synthetic scaler
                          (this is the collapse baseline; n_finetune ignored)
  --mode finetune         load synthetic-pretrained checkpoint, then fine-tune on
                          n_finetune real utterances from the other 3 speakers
  --mode scratch          same data, but train from random init (no synthetic
                          pretraining) — isolates the VALUE of synthetic pretraining

Reuses Step_3/07 feature extraction + Step_2/01 model, so features/labels match
the rest of the pipeline. Per-syllable labels: tone-bearing positions carry the
binary error label, non-tonal positions are ignore_index (-100), exactly as in
synthetic training.

Example:
  python 01_ft_baseline.py --test-spk 0013 --mode synthetic_only
  python 01_ft_baseline.py --test-spk 0013 --mode finetune --n-finetune 200 --seed 42
  python 01_ft_baseline.py --test-spk 0013 --mode scratch   --n-finetune 200 --seed 42
"""
import argparse
import json
import random
import importlib.util as ilu
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import (accuracy_score, f1_score,
                             precision_score, recall_score)

import latic_split as LS
ev = LS.ev  # the imported Step_3/07 module (constants + extract_baseline_features)

SCRIPT_DIR = Path(__file__).resolve().parent
_bspec = ilu.spec_from_file_location(
    "basemod", SCRIPT_DIR.parent / "Step_2" / "01_train_baseline_model.py")
B = ilu.module_from_spec(_bspec)
_bspec.loader.exec_module(B)

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
RESULTS = ev.SYN_DIR / "results" / "efficiency" / "baseline"
RESULTS.mkdir(parents=True, exist_ok=True)


def set_seed(s):
    random.seed(s); np.random.seed(s)
    torch.manual_seed(s); torch.cuda.manual_seed_all(s)


def feats_labels(it, scaler=None):
    """[n_syl_full, 252] features + [n_syl_full] labels (-100 at non-tonal positions)."""
    feats = ev.extract_baseline_features(it["audio"], it["n_syl_full"])
    if scaler is not None:
        feats = scaler.transform(feats)
    labels = np.full(feats.shape[0], -100, dtype=np.int64)
    for k, idx in enumerate(it["tonal_idx"]):
        if idx < len(labels):
            labels[idx] = int(it["y_true"][k])
    return feats.astype(np.float32), labels


def fit_real_scaler(items):
    # GlobalScaler.transform reads self.mean / self.std (verified in Step_2/01),
    # so setting them directly is equivalent to fit() on real features.
    sc = B.GlobalScaler()
    cat = np.vstack([ev.extract_baseline_features(it["audio"], it["n_syl_full"]) for it in items])
    sc.mean = cat.mean(0)
    sc.std = cat.std(0) + 1e-8
    return sc


def synthetic_scaler():
    sc = B.GlobalScaler()
    with open(ev.METADATA_DIR / "train_metadata.json", encoding="utf-8") as f:
        sc.fit(ev.FEATURE_DIR / "train", json.load(f))
    return sc


def evaluate(model, items, scaler):
    model.eval()
    yt, yp = [], []
    with torch.no_grad():
        for it in items:
            feats, _ = feats_labels(it, scaler)
            x = torch.tensor(feats, dtype=torch.float32).unsqueeze(0).to(DEVICE)
            preds = model(x).argmax(-1).squeeze(0).cpu().numpy().tolist()
            sel = [preds[i] if i < len(preds) else 0 for i in it["tonal_idx"]]
            yt += list(it["y_true"]); yp += sel
    yt, yp = np.array(yt), np.array(yp)
    return {
        "accuracy":        float(accuracy_score(yt, yp)),
        "macro_f1":        float(f1_score(yt, yp, average="macro", zero_division=0)),
        "error_f1":        float(f1_score(yt, yp, pos_label=1, zero_division=0)),
        "error_precision": float(precision_score(yt, yp, pos_label=1, zero_division=0)),
        "error_recall":    float(recall_score(yt, yp, pos_label=1, zero_division=0)),
        "n_test_tokens":   int(len(yt)),
    }


def train_on_real(model, ft_items, val_items, scaler, epochs, lr):
    # inverse-frequency class weights from the fine-tune labels
    lab = np.concatenate([feats_labels(it, scaler)[1] for it in ft_items])
    lab = lab[lab != -100]
    n1 = max(1, int((lab == 1).sum())); n0 = max(1, int((lab == 0).sum()))
    w = torch.tensor([(n0 + n1) / (2 * n0), (n0 + n1) / (2 * n1)],
                     dtype=torch.float32).to(DEVICE)
    crit = nn.CrossEntropyLoss(weight=w, ignore_index=-100)
    opt = torch.optim.Adam(model.parameters(), lr=lr)

    cache = [feats_labels(it, scaler) for it in ft_items]   # extract once
    # Best-epoch selection only when a genuine val slice exists. Selecting on the
    # training set would pick the most-overfit epoch, distorting exactly the
    # small-n end of the efficiency curve; with no val we keep the LAST epoch.
    track_best = bool(val_items)
    best, best_state = -1.0, None
    for ep in range(epochs):
        model.train()
        order = list(range(len(cache))); random.shuffle(order)
        for i in order:
            f, l = cache[i]
            x = torch.tensor(f, dtype=torch.float32).unsqueeze(0).to(DEVICE)
            y = torch.tensor(l, dtype=torch.long).unsqueeze(0).to(DEVICE)
            opt.zero_grad()
            logits = model(x).reshape(-1, 2)
            loss = crit(logits, y.reshape(-1))
            loss.backward(); opt.step()
        if track_best:
            vmf = evaluate(model, val_items, scaler)["macro_f1"]
            if vmf > best:
                best = vmf
                best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    if track_best and best_state is not None:
        model.load_state_dict(best_state)
    return model


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test-spk", required=True, help="held-out speaker id, e.g. 0013")
    ap.add_argument("--mode", choices=["synthetic_only", "finetune", "scratch"], default="finetune")
    ap.add_argument("--n-finetune", type=int, default=0, help="real utterances drawn from other speakers")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--lr", type=float, default=5e-5)
    args = ap.parse_args()
    set_seed(args.seed)

    items = LS.load_items()
    ft, val, test = LS.make_split(items, args.test_spk, args.n_finetune, seed=args.seed)
    print(f"mode={args.mode} test_spk={args.test_spk} "
          f"n_finetune={len(ft)} val={len(val)} test={len(test)} (seed {args.seed})")

    model = B.CNN_LSTM_Baseline(input_dim=B.INPUT_DIM, hidden_dim=B.HIDDEN_DIM).to(DEVICE)

    if args.mode == "synthetic_only":
        model.load_state_dict(torch.load(ev.BASELINE_CKPT, map_location=DEVICE))
        metrics = evaluate(model, test, synthetic_scaler())
        n_used = 0
    else:
        if not ft:
            raise SystemExit("finetune/scratch modes need --n-finetune > 0")
        if args.mode == "finetune":
            model.load_state_dict(torch.load(ev.BASELINE_CKPT, map_location=DEVICE))
        # scratch -> keep random init
        scaler = fit_real_scaler(ft)
        model = train_on_real(model, ft, val, scaler, args.epochs, args.lr)
        metrics = evaluate(model, test, scaler)
        n_used = len(ft)

    metrics.update({
        "model": "baseline", "mode": args.mode, "test_spk": args.test_spk,
        "n_finetune": n_used, "seed": args.seed,
    })
    out = RESULTS / f"{args.mode}_spk{args.test_spk}_n{n_used}_seed{args.seed}.json"
    import sys as _sys, pathlib as _pl
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
    from provenance import write_results
    # scratch mode deliberately loads NO checkpoint (random init is the point of
    # the condition), so `checkpoint` is absent there rather than pointing at
    # weights that were never read.
    write_results(out, metrics, script=__file__, training_seed=args.seed,
                  checkpoint=(None if args.mode == "scratch" else ev.BASELINE_CKPT),
                  batch_size=1, group_by_length=False,
                  mode=args.mode, test_spk=args.test_spk, n_finetune=n_used,
                  train_batch_size=1,
                  epochs=args.epochs, lr=args.lr,
                  scaler=("synthetic" if args.mode == "synthetic_only" else "real_finetune_fit"),
                  sampler_note='both train and eval run one utterance at a time '
                               '(unsqueeze(0)); no padding, no length grouping, so '
                               'batch composition cannot affect any number here. '
                               'Train order is random.shuffle under --seed; eval order '
                               'is the split order.',
                  checkpoint_note=('scratch mode: random init, no pretrained weights loaded'
                                   if args.mode == "scratch" else None))
    print(json.dumps(metrics, indent=2))
    print("saved:", out)


if __name__ == "__main__":
    main()
