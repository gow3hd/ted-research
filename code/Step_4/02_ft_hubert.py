"""
02_ft_hubert.py  —  LoRA-HuBERT-Binary: label-efficiency on real LATIC
======================================================================
Same three conditions as 01_ft_baseline.py, for the SSL model:

  --mode synthetic_only   zero-shot: load synthetic-pretrained PEFT adapter, eval only
  --mode finetune         load synthetic-pretrained adapter (is_trainable=True),
                          continue training on n_finetune real utterances
  --mode scratch          fresh LoRA on the general pretrained HuBERT, real data only

Reuses HubertBinaryClassifier / preprocess / BinaryDataCollator / compute_metrics
from Step_2/03_train_hubert.py and the per-syllable eval loop from Step_3/07.

NOTE (can't be tested without your GPU/transformers): PEFT continue-training has
two fragile spots flagged inline — adapter trainability and column passing. Do a
one-utterance smoke run before the full sweep; paste any traceback and I'll fix.

Example:
  python 02_ft_hubert.py --test-spk 0013 --mode synthetic_only
  python 02_ft_hubert.py --test-spk 0013 --mode finetune --n-finetune 200 --seed 42
"""
import argparse
import json
import random
import importlib.util as ilu
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import (accuracy_score, f1_score,
                             precision_score, recall_score)

import latic_split as LS
ev = LS.ev

SCRIPT_DIR = Path(__file__).resolve().parent
_hspec = ilu.spec_from_file_location("hmod", SCRIPT_DIR.parent / "Step_2" / "03_train_hubert.py")
H = ilu.module_from_spec(_hspec)
_hspec.loader.exec_module(H)

from datasets import Dataset
from transformers import Wav2Vec2FeatureExtractor, TrainingArguments, Trainer
from peft import LoraConfig, get_peft_model, PeftModel

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
HUBERT_BASE = ev.HUBERT_BASE
SSL_SR = ev.SSL_SR
RESULTS = ev.SYN_DIR / "results" / "efficiency" / "hubert"
RESULTS.mkdir(parents=True, exist_ok=True)


def set_seed(s):
    random.seed(s); np.random.seed(s)
    torch.manual_seed(s); torch.cuda.manual_seed_all(s)


def to_dataset(items, fe):
    data = [{"audio_path": it["audio"],
             "labels": [int(x) for x in it["y_true"]],
             "n_syllables": len(it["y_true"])}
            for it in items if it["y_true"]]
    ds = Dataset.from_list(data)
    ds = ds.map(H.preprocess, remove_columns=["audio_path"],
                fn_kwargs={"feature_extractor": fe})
    return ds


def real_class_weights(items):
    """Inverse-frequency class weights from the REAL fine-tune labels.

    HubertBinaryClassifier defaults to the synthetic 1.0/2.33 weights (built for
    the 30% synthetic TER). Real LATIC data is ~7.6% errors, so reusing them
    would badly under-weight the error class while 01_ft_baseline.py recomputes
    correct weights — a confound in the model comparison. Same formula as 01.
    """
    lab = np.concatenate([np.asarray(it["y_true"], dtype=np.int64) for it in items])
    n1 = max(1, int((lab == 1).sum())); n0 = max(1, int((lab == 0).sum()))
    return (n0 + n1) / (2 * n0), (n0 + n1) / (2 * n1)


def build_base(correct_weight=None, error_weight=None):
    kw = {}
    if correct_weight is not None:
        kw = {"correct_weight": correct_weight, "error_weight": error_weight}
    base = H.HubertBinaryClassifier(HUBERT_BASE, **kw)
    base.hubert.feature_extractor._freeze_parameters()
    for p in base.hubert.encoder.layers.parameters():
        p.requires_grad = False
    for p in base.hubert.encoder.layers[-2:].parameters():
        p.requires_grad = True
    return base


def build_model(mode, class_weights=None):
    cw, ew = class_weights if class_weights else (None, None)
    base = build_base(cw, ew)
    if mode == "finetune":
        # FRAGILE #1: is_trainable=True is required to continue training a loaded adapter.
        # class_weights is a plain registered buffer on the base model; loading the
        # adapter (LoRA matrices + saved classifier head) does not overwrite it, so
        # the real-data weights passed above remain in effect.
        model = PeftModel.from_pretrained(base, str(ev.HUBERT_BINARY_CKPT), is_trainable=True)
    elif mode == "scratch":
        cfg = LoraConfig(r=8, lora_alpha=16,
                         target_modules=["q_proj", "k_proj", "v_proj", "out_proj"],
                         lora_dropout=0.1, bias="none", modules_to_save=["classifier"])
        model = get_peft_model(base, cfg)
    else:  # synthetic_only (inference)
        model = PeftModel.from_pretrained(base, str(ev.HUBERT_BINARY_CKPT))
    # keep the last two encoder layers trainable after the PEFT wrap (12-layer base)
    for n, p in model.named_parameters():
        if ".encoder.layers.10." in n or ".encoder.layers.11." in n:
            p.requires_grad = True
    return model


def evaluate(model, items, fe):
    import librosa
    model.eval()
    yt, yp = [], []
    with torch.no_grad():
        for it in items:
            wav, _ = librosa.load(it["audio"], sr=SSL_SR)
            iv = fe(wav, sampling_rate=SSL_SR, return_tensors="pt").input_values.to(DEVICE)
            n_syl = torch.tensor([len(it["y_true"])], dtype=torch.long, device=DEVICE)
            out = model(input_values=iv, n_syllables=n_syl)
            preds = out.logits.argmax(-1).squeeze(0).cpu().tolist()
            n = min(len(preds), len(it["y_true"]))
            yt += list(it["y_true"][:n]); yp += preds[:n]
    yt, yp = np.array(yt), np.array(yp)
    return {
        "accuracy":        float(accuracy_score(yt, yp)),
        "macro_f1":        float(f1_score(yt, yp, average="macro", zero_division=0)),
        "error_f1":        float(f1_score(yt, yp, pos_label=1, zero_division=0)),
        "error_precision": float(precision_score(yt, yp, pos_label=1, zero_division=0)),
        "error_recall":    float(recall_score(yt, yp, pos_label=1, zero_division=0)),
        "n_test_tokens":   int(len(yt)),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test-spk", required=True)
    ap.add_argument("--mode", choices=["synthetic_only", "finetune", "scratch"], default="finetune")
    ap.add_argument("--n-finetune", type=int, default=0)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--epochs", type=int, default=8)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--batch", type=int, default=8)
    args = ap.parse_args()
    set_seed(args.seed)

    items = LS.load_items()
    ft, val, test = LS.make_split(items, args.test_spk, args.n_finetune, seed=args.seed)
    print(f"mode={args.mode} test_spk={args.test_spk} "
          f"n_finetune={len(ft)} val={len(val)} test={len(test)} (seed {args.seed})")

    fe = Wav2Vec2FeatureExtractor.from_pretrained(HUBERT_BASE)
    cls_w = real_class_weights(ft) if (args.mode != "synthetic_only" and ft) else None
    if cls_w:
        print(f"real class weights (correct/error): {cls_w[0]:.3f} / {cls_w[1]:.3f}")
    model = build_model(args.mode, class_weights=cls_w).to(DEVICE)

    if args.mode != "synthetic_only":
        if not ft:
            raise SystemExit("finetune/scratch modes need --n-finetune > 0")
        train_ds = to_dataset(ft, fe)
        val_ds = to_dataset(val, fe) if val else None
        collator = H.BinaryDataCollator(feature_extractor=fe)
        use_bf16 = torch.cuda.is_available() and torch.cuda.is_bf16_supported()
        has_val = val_ds is not None
        targs = TrainingArguments(
            output_dir=str(RESULTS / f"_tmp_{args.mode}_{args.test_spk}_{args.n_finetune}_{args.seed}"),
            per_device_train_batch_size=args.batch,
            num_train_epochs=args.epochs,
            learning_rate=args.lr,
            warmup_ratio=0.1,
            bf16=use_bf16, fp16=(torch.cuda.is_available() and not use_bf16),
            logging_steps=20,
            eval_strategy="epoch" if has_val else "no",
            # Best-epoch selection on val Macro-F1, mirroring 01_ft_baseline.py.
            # Without this the Trainer keeps the LAST epoch — asymmetric model
            # selection between the two models. No val (small n) -> last epoch,
            # matching the baseline's fallback.
            save_strategy="epoch" if has_val else "no",
            save_total_limit=1,
            load_best_model_at_end=has_val,
            metric_for_best_model="eval_macro_f1",
            greater_is_better=True,
            report_to="none",
            remove_unused_columns=False,   # FRAGILE #2: keep n_syllables/labels columns
            seed=args.seed, data_seed=args.seed,
            dataloader_num_workers=0,
        )
        trainer = Trainer(model=model, args=targs, train_dataset=train_ds,
                          eval_dataset=val_ds, data_collator=collator,
                          tokenizer=fe, compute_metrics=H.compute_metrics)
        trainer.train()

    metrics = evaluate(model, test, fe)
    n_used = 0 if args.mode == "synthetic_only" else len(ft)
    metrics.update({"model": "hubert", "mode": args.mode, "test_spk": args.test_spk,
                    "n_finetune": n_used, "seed": args.seed})
    out = RESULTS / f"{args.mode}_spk{args.test_spk}_n{n_used}_seed{args.seed}.json"
    import sys as _sys, pathlib as _pl
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
    from provenance import write_results
    # scratch mode fits a fresh LoRA on the general pretrained HuBERT, so no
    # synthetic-pretrained adapter is loaded and `checkpoint` is absent there.
    write_results(out, metrics, script=__file__, training_seed=args.seed,
                  checkpoint=(None if args.mode == "scratch" else ev.HUBERT_BINARY_CKPT),
                  batch_size=1, group_by_length=False,
                  mode=args.mode, test_spk=args.test_spk, n_finetune=n_used,
                  hubert_base=str(HUBERT_BASE),
                  train_batch_size=(None if args.mode == "synthetic_only" else args.batch),
                  epochs=(None if args.mode == "synthetic_only" else args.epochs),
                  lr=(None if args.mode == "synthetic_only" else args.lr),
                  real_class_weights=(list(cls_w) if cls_w else None),
                  sampler_note='batch_size=1 / group_by_length=False describe EVALUATION, '
                               'which is a per-utterance loop in evaluate() and never '
                               'goes through the Trainer — so syllable pooling reads the '
                               'true length and no padding can leak in. Training (when it '
                               'runs) uses train_batch_size above with the Trainer default '
                               'group_by_length=False.',
                  checkpoint_note=('scratch mode: fresh LoRA on the general pretrained '
                                   'HuBERT, no synthetic adapter loaded'
                                   if args.mode == "scratch" else None))
    print(json.dumps(metrics, indent=2))
    print("saved:", out)


if __name__ == "__main__":
    main()
