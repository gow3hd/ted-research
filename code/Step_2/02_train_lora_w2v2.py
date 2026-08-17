import os
import argparse
import warnings
warnings.filterwarnings("ignore", category=UserWarning)

import json
import torch
import librosa
import numpy as np
import types
from pathlib import Path
from dataclasses import dataclass
from datasets import Dataset, DatasetDict
from transformers import (
    Wav2Vec2ForCTC,
    Wav2Vec2Processor,
    Wav2Vec2FeatureExtractor,
    Wav2Vec2CTCTokenizer,
    TrainingArguments,
    Trainer,
    EarlyStoppingCallback,
)
from peft import LoraConfig, get_peft_model
import torch.nn.functional as F  # retained for potential future use
from sklearn.metrics import f1_score, accuracy_score

# ==============================================================================
# 1. CONFIGURATION
# ==============================================================================
MODEL_NAME = "jonatasgrosman/wav2vec2-large-xlsr-53-chinese-zh-cn"
SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent.parent

METADATA_DIR = BASE_DIR / "synthetic_dataset" / "metadata"
# OUTPUT_DIR is set in __main__ after parsing --seed (may include seed suffix)
VOCAB_DIR = SCRIPT_DIR / "vocab_5class"

TARGET_SAMPLING_RATE = 16000

VOCAB_DICT = {
    "<pad>": 0, "<s>": 1, "</s>": 2, "<unk>": 3, "|": 4,
    "1": 5, "2": 6, "3": 7, "4": 8, "5": 9
}
NUM_LABELS = len(VOCAB_DICT)
VOCAB_FILE = VOCAB_DIR / "vocab.json"
# PREDICTION_OUTPUT_PATH is set in __main__ (may include seed suffix)

# ==============================================================================
# 2. HELPERS
# ==============================================================================

# The Hook Function (Takes 3 args)
def make_inputs_require_grad_custom(module, input, output):
    if isinstance(output, tuple):
        return (output[0].requires_grad_(True).clone(),) + output[1:]
    return output.requires_grad_(True).clone()

def prepare_batch(batch, processor):
    audio_array, _ = librosa.load(batch["audio_path"], sr=TARGET_SAMPLING_RATE)
    batch["input_values"] = processor(audio_array, sampling_rate=TARGET_SAMPLING_RATE).input_values[0]
    return batch

def compute_metrics(p):
    """
    Compute tone prediction accuracy on the validation set using greedy CTC decoding.

    For CTC models, p.predictions has shape [B, T_encoder_frames, V] while
    p.label_ids has shape [B, T_label_seq]. These time dimensions are different
    and cannot be compared frame-by-frame. We must CTC-decode first.

    Steps per sequence:
      1. Greedy argmax over vocab at each encoder frame.
      2. Collapse consecutive duplicate tokens.
      3. Remove blank tokens (index 0 = <pad>).
      4. Compare decoded tokens against label tokens (ignoring -100 padding).

    Accuracy = total matching positions / total valid label tokens.
    """
    BLANK_ID = VOCAB_DICT["<pad>"]   # = 0

    total_correct = 0
    total_valid   = 0

    for i in range(len(p.label_ids)):
        # --- Greedy CTC decode ---
        raw_ids = np.argmax(p.predictions[i], axis=-1).tolist()   # [T_frames]
        collapsed = []
        prev = None
        for tok in raw_ids:
            if tok != prev:
                collapsed.append(tok)
            prev = tok
        decoded = [t for t in collapsed if t != BLANK_ID]

        # --- Valid labels (strip -100 padding) ---
        valid_labels = [int(l) for l in p.label_ids[i] if l != -100]
        total_valid += len(valid_labels)

        # --- Count matches up to the shorter length ---
        for j in range(min(len(decoded), len(valid_labels))):
            if decoded[j] == valid_labels[j]:
                total_correct += 1

    if total_valid == 0:
        return {"eval_tone_accuracy": 0.0}

    return {"eval_tone_accuracy": float(total_correct / total_valid)}

@dataclass
class DataCollatorCTC:
    processor: Wav2Vec2Processor
    padding: bool = True
    
    def __call__(self, features):
        input_features = [{"input_values": f["input_values"]} for f in features]
        label_features = [{"input_ids": f["labels"]} for f in features]

        batch = self.processor.pad(input_features, padding=self.padding, return_tensors="pt")
        
        labels_list = [torch.tensor(f["input_ids"]) for f in label_features]
        labels_batch = torch.nn.utils.rnn.pad_sequence(labels_list, batch_first=True, padding_value=-100)
        
        batch["labels"] = labels_batch
        return batch

def load_custom_dataset():
    splits = {}
    if not METADATA_DIR.exists(): return DatasetDict()

    for split_name in ["train", "val", "test"]:
        metadata_path = METADATA_DIR / f"{split_name}_metadata.json"
        if not metadata_path.exists(): continue
        with open(metadata_path, 'r', encoding='utf-8') as f:
            metadata_list = json.load(f)

        data = []
        for entry in metadata_list:
            prod_tones = entry.get('prod_tones', [])
            if not prod_tones: continue
            labels = []
            for t in prod_tones:
                t_str = str(t)
                if t_str in VOCAB_DICT: labels.append(VOCAB_DICT[t_str])
                else: labels.append(VOCAB_DICT["<unk>"])
            
            audio_full_path = BASE_DIR / entry['audio_path']
            if audio_full_path.exists():
                data.append({"audio_path": str(audio_full_path), "labels": labels})
        
        print(f"   -> Loaded {len(data)} examples for {split_name}")
        splits[split_name] = Dataset.from_list(data)
    return DatasetDict(splits)

# ==============================================================================
# 3. MAIN EXECUTION
# ==============================================================================
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42,
                    help="Random seed. Run with 42, 123, 456 for 3-seed reporting.")
    ap.add_argument("--grad_ckpt", action="store_true",
                    help="Enable gradient checkpointing (slower but uses less VRAM). "
                         "Only needed if you hit OOM errors.")
    args = ap.parse_args()

    # Output dirs are seed-specific so runs don't overwrite each other
    OUTPUT_DIR = (BASE_DIR / "synthetic_dataset" / "models"
                  / f"lora_unfrozen_seed{args.seed}")
    PREDICTION_OUTPUT_PATH = (BASE_DIR / "synthetic_dataset" / "evaluation_data"
                               / f"predicted_tones_lora_seed{args.seed}.json")

    print(f"🌱 Seed: {args.seed}  |  Output: {OUTPUT_DIR}")
    print("🔧 Setting up vocab...")
    os.makedirs(VOCAB_DIR, exist_ok=True)
    with open(VOCAB_FILE, 'w') as f: json.dump(VOCAB_DICT, f)
    
    tokenizer = Wav2Vec2CTCTokenizer(VOCAB_FILE, unk_token="<unk>", pad_token="<pad>", word_delimiter_token="|")
    feature_extractor = Wav2Vec2FeatureExtractor.from_pretrained(MODEL_NAME)
    processor = Wav2Vec2Processor(feature_extractor=feature_extractor, tokenizer=tokenizer)

    raw_datasets = load_custom_dataset()
    import os as _os
    n_proc = min(4, _os.cpu_count() or 1)
    processed_datasets = raw_datasets.map(
        prepare_batch,
        remove_columns=["audio_path"],
        num_proc=n_proc,
        fn_kwargs={"processor": processor},
        # HuggingFace Datasets caches Arrow files; subsequent runs skip this step.
    )

    print(f"\nLoading Base Model: {MODEL_NAME}")
    model = Wav2Vec2ForCTC.from_pretrained(
        MODEL_NAME, 
        num_labels=NUM_LABELS, 
        ctc_loss_reduction="mean", 
        ignore_mismatched_sizes=True,
        mask_time_prob=0.0, 
        mask_feature_prob=0.0,
        vocab_size=len(processor.tokenizer),
        pad_token_id=processor.tokenizer.pad_token_id,
    )
    
    # --- FIX 1: Manually Register the Hook ---
    # This applies the clone() operation right before the Transformer
    print("✅ Registering Gradient Safety Hook...")
    model.wav2vec2.feature_projection.register_forward_hook(make_inputs_require_grad_custom)

    # --- FIX 2: Robust PEFT Embedding Patch ---
    # This prevents the NotImplementedError during saving
    model.get_input_embeddings = lambda: model.wav2vec2.feature_projection
    model.wav2vec2.get_input_embeddings = lambda: model.wav2vec2.feature_projection

    # --- FIX 3: Dummy Enabler for PEFT ---
    # We already registered the hook manually above, so this dummy satisfies PEFT
    def dummy_enable_input_require_grads(self): pass
    model.enable_input_require_grads = types.MethodType(dummy_enable_input_require_grads, model)

    # Unfreeze Layers
    model.freeze_feature_encoder() 
    print("🧊 Unfreezing last 2 Transformer layers...")
    for param in model.wav2vec2.encoder.parameters():
        param.requires_grad = False 
    for param in model.wav2vec2.encoder.layers[-2:].parameters():
        param.requires_grad = True
    
    # Re-init LM Head
    model.lm_head.weight.data.normal_(0, 0.02)
    model.lm_head.bias.data.zero_()

    print("✅ Applying LoRA Config...")
    lora_config = LoraConfig(
        r=32, lora_alpha=64, 
        target_modules=["q_proj", "v_proj", "k_proj", "out_proj"], 
        lora_dropout=0.1, bias="none",
        modules_to_save=["lm_head"]
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    data_collator = DataCollatorCTC(processor=processor, padding=True)

    use_bf16 = torch.cuda.is_available() and torch.cuda.is_bf16_supported()
    use_fp16 = torch.cuda.is_available() and not use_bf16
    print(f"   Mixed precision: {'BF16' if use_bf16 else 'FP16' if use_fp16 else 'FP32'}")

    training_args = TrainingArguments(
        output_dir=str(OUTPUT_DIR),
        seed=args.seed,
        per_device_train_batch_size=16,
        gradient_accumulation_steps=1,
        num_train_epochs=10,
        learning_rate=1e-4,
        warmup_ratio=0.1,
        max_grad_norm=1.0,
        bf16=use_bf16,
        fp16=use_fp16,
        logging_steps=10,
        save_strategy="epoch",
        eval_strategy="epoch",
        save_total_limit=1,
        metric_for_best_model="eval_tone_accuracy",
        greater_is_better=True,
        load_best_model_at_end=True,
        report_to="none",
        # gradient_checkpointing: OFF by default — ~30% slower when enabled.
        # It trades compute for VRAM. Only use --grad_ckpt if you hit OOM.
        gradient_checkpointing=args.grad_ckpt,
        dataloader_num_workers=2,          # 0 if BrokenPipeError on Windows
        dataloader_prefetch_factor=2,
        dataloader_pin_memory=True,
        group_by_length=True,
        torch_compile=False,               # set True on PyTorch ≥ 2.0 for ~10% gain
    )

    trainer = Trainer(
        model=model, args=training_args, train_dataset=processed_datasets["train"],
        eval_dataset=processed_datasets.get("val"), data_collator=data_collator,
        tokenizer=processor.feature_extractor, compute_metrics=compute_metrics,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=3)]
    )

    print("\n🚀 Starting Training (Unfrozen Layers)...")
    trainer.train()
    trainer.save_model(str(OUTPUT_DIR / "final_best"))

    print("\n--- Generating Predictions ---")
    if "test" in processed_datasets:
        output = trainer.predict(processed_datasets["test"])
        all_logits = torch.from_numpy(output.predictions)
        label_ids = output.label_ids

        final_tone_predictions = []

        BLANK_ID = VOCAB_DICT["<pad>"]  # CTC blank token = index 0

        def greedy_ctc_decode(logits_2d, blank_id=BLANK_ID):
            """
            Standard greedy CTC decoding:
              1. Take argmax over vocabulary at each time step.
              2. Collapse consecutive duplicate tokens.
              3. Remove blank tokens.
            Returns a list of integer token IDs.
            """
            raw = torch.argmax(logits_2d, dim=-1).tolist()  # [T]
            collapsed = []
            prev = None
            for tok in raw:
                if tok != prev:
                    collapsed.append(tok)
                prev = tok
            return [t for t in collapsed if t != blank_id]

        print(f"Processing {len(label_ids)} test sequences...")
        for i in range(len(label_ids)):
            logits = all_logits[i]          # [T, vocab_size]
            decoded = greedy_ctc_decode(logits)

            for pid in decoded:
                # Vocab: "|"=4, "1"=5, "2"=6, "3"=7, "4"=8, "5"=9
                # Recover tone: pid - 4  (5-4=1 ... 9-4=5)
                if 5 <= pid <= 9:
                    final_tone_predictions.append(int(pid - 4))
                # Delimiter "|" and special tokens are silently skipped

        print(f"Total Tokens Predicted: {len(final_tone_predictions)}")
        PREDICTION_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        import sys as _sys, pathlib as _pl
        _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
        from provenance import write_results
        write_results(PREDICTION_OUTPUT_PATH, final_tone_predictions, script=__file__,
                      training_seed=args.seed, checkpoint=OUTPUT_DIR / 'final_best',
                      batch_size=training_args.per_device_eval_batch_size,
                      group_by_length=training_args.group_by_length,
                      token_order='trainer.predict order — NOT metadata order when\n        group_by_length=True. Consumers aligning by global position are INVALID.')
        print(f"✅ Saved to: {PREDICTION_OUTPUT_PATH}")