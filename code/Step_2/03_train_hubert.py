"""
03_train_hubert.py  —  HuBERT + LoRA with Per-Syllable Binary Classification
=============================================================================
CHANGE FROM CTC VERSION
-----------------------
The original script used HubertForCTC with a 5-class CTC objective and greedy
CTC decoding. That approach caused residual blank-token collapse, resulting in
only 28.5% of test tokens being decoded — making fair comparison impossible.

It also conflated two independent variables in the Baseline vs. SSL comparison:
  (1) input representation  (handcrafted MFCC/F0  vs.  raw waveform)
  (2) training objective    (binary cross-entropy  vs.  5-class CTC)

This rewrite fixes both problems:

  • Removes CTC entirely. Replaces it with a per-syllable binary classification
    head (Correct=0 / Error=1) trained with weighted cross-entropy — the same
    objective as the CNN-LSTM Baseline.
  • Achieves 100% token coverage: every syllable gets exactly one prediction
    via uniform temporal segmentation of the HuBERT encoder output.
  • Isolates input representation as the sole independent variable between the
    Baseline and this SSL model, closing the "confounded comparison" limitation
    identified in peer review.

ARCHITECTURE
------------
  HubertModel  (encoder; convolutional feature extractor frozen; last 2
                Transformer layers additionally unfrozen beyond LoRA)
    + LoRA on attention projections  (r=8, α=16, dropout=0.1)
    + uniform temporal segmentation  →  per-syllable mean pooling
    + linear binary classifier head  (768 → 2)
    + weighted cross-entropy loss    (class weights mirror the CNN-LSTM Baseline)

OUTPUTS
-------
  synthetic_dataset/models/lora_hubert_binary/final_best/   — PEFT checkpoint
  synthetic_dataset/evaluation_data/predicted_labels_hubert_binary.json
      Flat list of binary predictions (0=Correct, 1=Error) for the synthetic
      test set, in the same token order as test_metadata.json.
  synthetic_dataset/results/final_ted/results_ted_hubert_binary.json
      Accuracy, Macro-F1, Error-F1, confusion matrix.
"""

import os
import json
import warnings
warnings.filterwarnings("ignore", category=UserWarning)

import torch
import torch.nn as nn
import librosa
import numpy as np
from pathlib import Path
from dataclasses import dataclass
from typing import Optional
from dataclasses import dataclass
from transformers.modeling_outputs import ModelOutput

@dataclass
class BinaryClassifierOutput(ModelOutput):
    loss: Optional[torch.Tensor] = None
    logits: Optional[torch.Tensor] = None

from datasets import Dataset, DatasetDict
from transformers import (
    HubertModel,
    Wav2Vec2FeatureExtractor,
    TrainingArguments,
    Trainer,
    EarlyStoppingCallback,
)
from peft import LoraConfig, get_peft_model
from sklearn.metrics import (
    f1_score, accuracy_score, precision_score,
    recall_score, confusion_matrix,
)

# ==============================================================================
# CONFIGURATION
# ==============================================================================
MODEL_NAME = "TencentGameMate/chinese-hubert-base"

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR   = SCRIPT_DIR.parent.parent

METADATA_DIR = BASE_DIR / "synthetic_dataset" / "metadata"
OUTPUT_DIR   = BASE_DIR / "synthetic_dataset" / "models" / "lora_hubert_binary"
PRED_PATH    = BASE_DIR / "synthetic_dataset" / "evaluation_data" / "predicted_labels_hubert_binary.json"
RESULTS_DIR  = BASE_DIR / "synthetic_dataset" / "results" / "final_ted"

TARGET_SR = 16000

# Class weights for weighted cross-entropy.
# Synthetic test set: ~70% Correct / ~30% Error.
# Mirrors the CNN-LSTM Baseline approach: inversely proportional to class frequency.
CORRECT_WEIGHT = 1.0
ERROR_WEIGHT   = 2.33   # ≈ 0.70 / 0.30


# ==============================================================================
# MODEL: HuBERT encoder + per-syllable binary head
# ==============================================================================
class HubertBinaryClassifier(nn.Module):
    """
    HuBERT encoder with LoRA + per-syllable binary classification head.

    Syllable representations are obtained by uniformly partitioning the HuBERT
    encoder's frame sequence into N equal segments (N = number of tone-bearing
    syllables in the utterance) and mean-pooling each segment. This is the SSL
    analogue of the CNN-LSTM Baseline's segmental statistical pooling and yields
    exactly one binary prediction per syllable with no CTC decoding step.
    """
    def __init__(
        self,
        model_name: str = MODEL_NAME,
        correct_weight: float = CORRECT_WEIGHT,
        error_weight: float = ERROR_WEIGHT,
    ):
        super().__init__()
        self.hubert = HubertModel.from_pretrained(model_name)
        hidden = self.hubert.config.hidden_size          # 768 for base
        self.classifier = nn.Linear(hidden, 2)
        nn.init.normal_(self.classifier.weight, std=0.02)
        nn.init.zeros_(self.classifier.bias)
        self.register_buffer(
            "class_weights", torch.tensor([correct_weight, error_weight])
        )

    def _frame_lens_batch(self, audio_lens: torch.Tensor) -> torch.Tensor:
        """Vectorised: audio_lens [B] (int64) → encoder frame counts [B] (int64)."""
        return self.hubert._get_feat_extract_output_lengths(audio_lens).long()

    def forward(
        self,
        input_values: torch.Tensor,                    # [B, T_audio]
        attention_mask: Optional[torch.Tensor] = None, # [B, T_audio]
        n_syllables: Optional[torch.Tensor]   = None,  # [B]  integer counts
        labels: Optional[torch.Tensor]        = None,  # [B, N_max]  -100=pad
        audio_lens: Optional[torch.Tensor]    = None,  # [B]  TRUE samples per item
        **kwargs,
    ):
        # ── Encode ──────────────────────────────────────────────────────────
        # attention_mask is passed through UNCHANGED. chinese-hubert-base has
        # feat_extract_norm="group" and ships return_attention_mask=false, i.e. it
        # was pretrained without a mask; feeding it one here would change encoder
        # behaviour relative to training. Length bookkeeping is handled separately
        # via audio_lens instead — see below.
        enc    = self.hubert(input_values=input_values, attention_mask=attention_mask)
        hidden = enc.last_hidden_state          # [B, T_frames, H]
        B, T, H = hidden.shape

        # ── Per-syllable uniform mean pooling (fully vectorised) ─────────────
        # Segment boundaries MUST be derived from each item's TRUE audio length.
        # Falling back to the padded length T spreads an utterance's syllables
        # across trailing padding, which makes the output depend on batch
        # composition — a metric that changes with batching is not a property of
        # the model. (Defect found 2026-08-14: published synthetic macro-F1 0.7030
        # under length-grouped batches vs 0.5797 under heterogeneous ones; batch
        # size 1, where no padding exists, gives 0.7094.)
        #
        # Precedence: explicit audio_lens > attention_mask > padded-length fallback.
        if audio_lens is not None:
            frame_lens = self._frame_lens_batch(audio_lens.to(hidden.device)).clamp(max=T)
        elif attention_mask is not None:
            valid_audio = attention_mask.sum(dim=1).long()          # [B]
            frame_lens  = self._frame_lens_batch(valid_audio).clamp(max=T)
        else:
            # Correct only when B == 1 (no padding). Warn once otherwise.
            if B > 1 and not getattr(self, "_warned_padded_pool", False):
                import warnings as _w
                _w.warn(
                    "HubertBinaryClassifier: pooling over the PADDED length "
                    f"(batch={B}, no audio_lens/attention_mask). Syllable segments "
                    "will be misplaced for every item shorter than the batch max, "
                    "and the result depends on batch composition. Pass audio_lens, "
                    "or evaluate with batch size 1.", RuntimeWarning)
                self._warned_padded_pool = True
            frame_lens = torch.full((B,), T, dtype=torch.long, device=hidden.device)

        ns     = n_syllables.clamp(min=1) if n_syllables is not None \
                 else torch.ones(B, dtype=torch.long, device=hidden.device)
        frame_lens = torch.max(frame_lens, ns)   # ensure frame_len ≥ n_syl
        max_N  = int(ns.max().item())

        # Build a segment-index tensor [B, T]:
        #   seg[i, t] = floor(t * ns[i] / frame_lens[i])   if t < frame_lens[i]
        #             = max_N                               otherwise (padding bucket)
        t_idx  = torch.arange(T, device=hidden.device).unsqueeze(0)  # [1, T]
        seg    = (t_idx.float() * ns.unsqueeze(1).float()
                  / frame_lens.unsqueeze(1).float()).long()            # [B, T]
        seg    = seg.clamp(0, max_N - 1)
        valid  = t_idx < frame_lens.unsqueeze(1)                      # [B, T]  bool
        seg    = torch.where(valid, seg, torch.full_like(seg, max_N)) # invalid → bucket

        # scatter_add sums hidden states into their syllable bucket
        idx_h  = seg.unsqueeze(-1).expand(-1, -1, H)                  # [B, T, H]
        sums   = hidden.new_zeros(B, max_N + 1, H)
        sums.scatter_add_(1, idx_h, hidden)
        sums   = sums[:, :max_N, :]                                   # [B, max_N, H]

        # Count frames per syllable for the mean
        ones   = torch.ones(B, T, dtype=hidden.dtype, device=hidden.device)
        counts = torch.zeros(B, max_N + 1, dtype=hidden.dtype, device=hidden.device)
        counts.scatter_add_(1, seg, ones)
        counts = counts[:, :max_N].clamp(min=1).unsqueeze(-1)         # [B, max_N, 1]

        padded = sums / counts                                         # [B, max_N, H]
        logits = self.classifier(padded)                               # [B, max_N, 2]

        # ── Loss ─────────────────────────────────────────────────────────────
        loss = None
        if labels is not None:
            w    = self.class_weights.to(logits.device)
            loss = nn.CrossEntropyLoss(weight=w, ignore_index=-100)(
                logits.reshape(-1, 2), labels.reshape(-1)
            )

        return BinaryClassifierOutput(loss=loss, logits=logits)


# ==============================================================================
# DATA LOADING
# ==============================================================================
def load_datasets() -> DatasetDict:
    splits = {}
    for split in ["train", "val", "test"]:
        path = METADATA_DIR / f"{split}_metadata.json"
        if not path.exists():
            continue
        with open(path, encoding="utf-8") as f:
            metadata = json.load(f)

        data = []
        for entry in metadata:
            ref  = entry.get("ref_tones",  [])
            prod = entry.get("prod_tones", [])
            if not ref:
                continue
            n      = min(len(ref), len(prod))
            labels = [int(ref[i] != prod[i]) for i in range(n)]
            audio  = BASE_DIR / entry["audio_path"]
            if audio.exists():
                data.append({
                    "audio_path":  str(audio),
                    "labels":      labels,
                    "n_syllables": n,
                })

        print(f"   {split}: {len(data)} utterances")
        splits[split] = Dataset.from_list(data)
    return DatasetDict(splits)


def preprocess(batch, feature_extractor):
    wav, _ = librosa.load(batch["audio_path"], sr=TARGET_SR)
    # do_normalize=True is the default; normalising here (CPU, once) avoids
    # repeating it inside the model on every training step.
    batch["input_values"] = feature_extractor(
        wav, sampling_rate=TARGET_SR, return_attention_mask=False
    ).input_values[0]
    return batch


# ==============================================================================
# DATA COLLATOR
# ==============================================================================
@dataclass
class BinaryDataCollator:
    feature_extractor: Wav2Vec2FeatureExtractor

    def __call__(self, features):
        # True (pre-padding) audio length per item. Captured BEFORE pad() so the
        # model can place syllable segments over real audio instead of padding.
        audio_lens = torch.tensor(
            [len(f["input_values"]) for f in features], dtype=torch.long
        )
        # Pad variable-length audio sequences
        batch = self.feature_extractor.pad(
            [{"input_values": f["input_values"]} for f in features],
            padding=True,
            return_tensors="pt",
        )
        batch["audio_lens"] = audio_lens
        # Pad binary label sequences (-100 for padding positions)
        label_tensors = [
            torch.tensor(f["labels"], dtype=torch.long) for f in features
        ]
        batch["labels"] = torch.nn.utils.rnn.pad_sequence(
            label_tensors, batch_first=True, padding_value=-100
        )
        # Syllable counts (one per utterance)
        batch["n_syllables"] = torch.tensor(
            [f["n_syllables"] for f in features], dtype=torch.long
        )
        return batch


# ==============================================================================
# METRICS
# ==============================================================================
def compute_metrics(p):
    """
    Called by Trainer on the validation set after each epoch.
    logits shape : [B, N_max, 2]
    label_ids    : [B, N_max]
    """
    logits = p.predictions      # [B, N_max, 2]
    labels = p.label_ids        # [B, N_max]

    preds_2d = np.argmax(logits, axis=-1)   # [B, N_max]

    flat_pred, flat_true = [], []
    for i in range(labels.shape[0]):
        for j in range(labels.shape[1]):
            if labels[i, j] != -100:
                flat_pred.append(preds_2d[i, j])
                flat_true.append(labels[i, j])

    fp = np.array(flat_pred)
    ft = np.array(flat_true)

    return {
        "eval_macro_f1":  float(f1_score(ft, fp, average="macro",  zero_division=0)),
        "eval_error_f1":  float(f1_score(ft, fp, pos_label=1,       zero_division=0)),
        "eval_accuracy":  float(accuracy_score(ft, fp)),
    }


# ==============================================================================
# MAIN
# ==============================================================================
if __name__ == "__main__":

    # ── Multi-seed control (reviewer issue #3) ───────────────────────────────
    import argparse, random
    ap = argparse.ArgumentParser(description="Train HuBERT binary classifier (multi-seed capable).")
    ap.add_argument("--seed", type=int, default=42,
                    help="Random seed. Run with 42, 123, 456 for 3-seed reporting.")
    args = ap.parse_args()
    SEED = args.seed
    random.seed(SEED); np.random.seed(SEED)
    torch.manual_seed(SEED); torch.cuda.manual_seed_all(SEED)

    # Seed-specific output paths so runs don't overwrite each other.
    # seed==42 keeps the original names for back-compat with eval/stat scripts.
    _suf = "" if SEED == 42 else f"_seed{SEED}"
    OUTPUT_DIR = BASE_DIR / "synthetic_dataset" / "models" / f"lora_hubert_binary{_suf}"
    PRED_PATH  = (BASE_DIR / "synthetic_dataset" / "evaluation_data"
                  / f"predicted_labels_hubert_binary{_suf}.json")
    print(f"🌱 Seed: {SEED}  |  Output: {OUTPUT_DIR}")

    # ── Feature extractor ───────────────────────────────────────────────────
    print(f"Loading feature extractor from {MODEL_NAME} ...")
    feature_extractor = Wav2Vec2FeatureExtractor.from_pretrained(MODEL_NAME)

    # ── Dataset ─────────────────────────────────────────────────────────────
    print("\nLoading dataset ...")
    raw_ds = load_datasets()
    # num_proc > 1 parallelises librosa loading across CPU cores.
    # On Windows set to 1 if you hit multiprocessing pickle errors.
    import os as _os
    n_proc = min(4, _os.cpu_count() or 1)
    processed_ds = raw_ds.map(
        preprocess,
        remove_columns=["audio_path"],
        num_proc=n_proc,
        fn_kwargs={"feature_extractor": feature_extractor},
        # HuggingFace Datasets caches Arrow files automatically; subsequent
        # runs skip this step entirely (check ~/.cache/huggingface/datasets/).
    )

    # ── Model ───────────────────────────────────────────────────────────────
    print(f"\nBuilding HubertBinaryClassifier from {MODEL_NAME} ...")
    model = HubertBinaryClassifier(MODEL_NAME, CORRECT_WEIGHT, ERROR_WEIGHT)

    # Freeze the convolutional feature extractor (standard practice for SSL fine-tuning)
    model.hubert.feature_extractor._freeze_parameters()

    # Freeze all Transformer encoder layers initially
    for param in model.hubert.encoder.layers.parameters():
        param.requires_grad = False

    # Then unfreeze the last 2 Transformer layers (same as original script)
    # chinese-hubert-base has 12 layers (indices 0–11)
    print("Unfreezing last 2 Transformer encoder layers ...")
    for param in model.hubert.encoder.layers[-2:].parameters():
        param.requires_grad = True

    # ── LoRA ────────────────────────────────────────────────────────────────
    lora_config = LoraConfig(
        r=8,
        lora_alpha=16,
        target_modules=["q_proj", "k_proj", "v_proj", "out_proj"],
        lora_dropout=0.1,
        bias="none",
        modules_to_save=["classifier"],   # keep binary head always trainable
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    # ── Mixed precision: prefer BF16 on Ampere+ (more stable than FP16) ────
    use_bf16 = torch.cuda.is_available() and torch.cuda.is_bf16_supported()
    use_fp16 = torch.cuda.is_available() and not use_bf16
    print(f"   Mixed precision: {'BF16' if use_bf16 else 'FP16' if use_fp16 else 'FP32'}")

    # ── Training arguments ──────────────────────────────────────────────────
    training_args = TrainingArguments(
        output_dir=str(OUTPUT_DIR),
        seed=SEED,
        data_seed=SEED,
        per_device_train_batch_size=16,
        gradient_accumulation_steps=1,
        num_train_epochs=15,
        learning_rate=2e-5,
        warmup_ratio=0.1,
        max_grad_norm=1.0,
        bf16=use_bf16,
        fp16=use_fp16,
        logging_steps=10,
        save_strategy="epoch",
        eval_strategy="epoch",
        save_total_limit=1,
        metric_for_best_model="eval_macro_f1",
        greater_is_better=True,
        load_best_model_at_end=True,
        report_to="none",
        gradient_checkpointing=False,
        # DataLoader workers: 2–4 speeds up data feeding on multi-core machines.
        # Set to 0 on Windows if you hit "BrokenPipeError" on startup.
        dataloader_num_workers=2,
        dataloader_prefetch_factor=2,
        dataloader_pin_memory=True,
        group_by_length=True,          # batches similar-length audio → less padding
        torch_compile=False,           # set True for PyTorch ≥ 2.0 for ~10% extra gain
    )

    # ── Trainer ─────────────────────────────────────────────────────────────
    collator = BinaryDataCollator(feature_extractor=feature_extractor)
    trainer  = Trainer(
        model=model,
        args=training_args,
        train_dataset=processed_ds["train"],
        eval_dataset=processed_ds.get("val"),
        data_collator=collator,
        tokenizer=feature_extractor,
        compute_metrics=compute_metrics,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=5)],
    )

    print("\n🚀 Training HuBERT Binary Classifier ...")
    trainer.train()
    trainer.save_model(str(OUTPUT_DIR / "final_best"))
    print(f"✅ Model saved: {OUTPUT_DIR / 'final_best'}")

    # ── Evaluation on synthetic test set ────────────────────────────────────
    print("\n📊 Evaluating on synthetic test set ...")
    if "test" in processed_ds:
        pred_out = trainer.predict(processed_ds["test"])
        logits   = pred_out.predictions    # [B, N_max, 2]
        labels   = pred_out.label_ids      # [B, N_max]

        preds_2d = np.argmax(logits, axis=-1)

        flat_pred, flat_true = [], []
        for i in range(labels.shape[0]):
            for j in range(labels.shape[1]):
                if labels[i, j] != -100:
                    flat_pred.append(int(preds_2d[i, j]))
                    flat_true.append(int(labels[i, j]))

        fp = np.array(flat_pred)
        ft = np.array(flat_true)

        acc       = accuracy_score(ft, fp)
        macro_f1  = f1_score(ft, fp, average="macro",  zero_division=0)
        error_f1  = f1_score(ft, fp, pos_label=1,       zero_division=0)
        error_pre = precision_score(ft, fp, pos_label=1, zero_division=0)
        error_rec = recall_score(ft, fp, pos_label=1,    zero_division=0)
        cm        = confusion_matrix(ft, fp, labels=[0, 1])

        print("\n" + "=" * 60)
        print("  HuBERT Binary — Synthetic Test Set Results")
        print("=" * 60)
        print(f"  Tokens evaluated : {len(ft):,}  (100% coverage ✓)")
        print(f"  Accuracy         : {acc:.4f}")
        print(f"  Macro F1         : {macro_f1:.4f}  ⭐ (primary metric)")
        print(f"  Error-class F1   : {error_f1:.4f}")
        print(f"  Error Precision  : {error_pre:.4f}")
        print(f"  Error Recall     : {error_rec:.4f}")
        print(f"  Confusion Matrix :\n{cm}")
        print("=" * 60)

        # Save flat binary predictions for downstream evaluation
        PRED_PATH.parent.mkdir(parents=True, exist_ok=True)
        import sys as _sys, pathlib as _pl
        _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
        from provenance import write_results
        write_results(PRED_PATH, flat_pred, script=__file__, training_seed=int(SEED),
                      checkpoint=OUTPUT_DIR / 'final_best',
                      batch_size=training_args.per_device_eval_batch_size,
                      group_by_length=training_args.group_by_length,
                      token_order='trainer.predict order — NOT metadata order when\n        group_by_length=True; align by utterance id, never global position')
        print(f"\n✅ Predictions saved: {PRED_PATH}")

        # Save metrics summary
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        results = {
            "model":           "HuBERT-Binary (no CTC)",
            "seed":            int(SEED),
            "tokens_evaluated": len(ft),
            "token_coverage":  1.0,
            "accuracy":        float(acc),
            "macro_f1":        float(macro_f1),
            "error_f1":        float(error_f1),
            "error_precision": float(error_pre),
            "error_recall":    float(error_rec),
            "confusion_matrix": cm.tolist(),
        }
        out_path = RESULTS_DIR / f"results_ted_hubert_binary{_suf}.json"
        write_results(out_path, results, script=__file__, training_seed=int(SEED),
                      checkpoint=OUTPUT_DIR / 'final_best',
                      batch_size=training_args.per_device_eval_batch_size,
                      group_by_length=training_args.group_by_length,
                      pooling_note='syllable pooling reads audio_lens; at batch>1 without\n        audio_lens it would read the PADDED length and become batch-dependent')
        print(f"✅ Results saved: {out_path}")

        # Standardized per-seed metrics file for the multi-seed aggregator (08).
        multiseed_dir = BASE_DIR / "synthetic_dataset" / "results" / "multiseed" / "hubert"
        multiseed_dir.mkdir(parents=True, exist_ok=True)
        std_metrics = {
            "model": "LoRA-HuBERT-Binary", "domain": "synthetic", "seed": int(SEED),
            "accuracy": float(acc), "macro_f1": float(macro_f1), "error_f1": float(error_f1),
            "error_precision": float(error_pre), "error_recall": float(error_rec),
        }
        write_results(multiseed_dir / f"metrics_seed{SEED}.json", std_metrics,
                      script=__file__, training_seed=int(SEED),
                      checkpoint=OUTPUT_DIR / 'final_best',
                      batch_size=training_args.per_device_eval_batch_size,
                      group_by_length=training_args.group_by_length)
        print(f"✅ Multi-seed metrics saved: {multiseed_dir / f'metrics_seed{SEED}.json'}")
