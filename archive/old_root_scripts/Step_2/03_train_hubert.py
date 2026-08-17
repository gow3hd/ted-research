import os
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
    HubertForCTC,  # <--- CHANGED FROM Wav2Vec2ForCTC
    Wav2Vec2Processor, # Processors are usually compatible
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

# --- SWITCH TO CHINESE HUBERT ---
MODEL_NAME = "TencentGameMate/chinese-hubert-base"

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent.parent

METADATA_DIR = BASE_DIR / "synthetic_dataset" / "metadata"
OUTPUT_DIR = BASE_DIR / "synthetic_dataset" / "models" / "lora_hubert_5class" # Updated folder
VOCAB_DIR = SCRIPT_DIR / "vocab_5class"

TARGET_SAMPLING_RATE = 16000

# Safe indices mapping
VOCAB_DICT = {
    "<pad>": 0, "<s>": 1, "</s>": 2, "<unk>": 3, "|": 4,
    "1": 5, "2": 6, "3": 7, "4": 8, "5": 9
}
NUM_LABELS = len(VOCAB_DICT) 
VOCAB_FILE = VOCAB_DIR / "vocab.json"
PREDICTION_OUTPUT_PATH = BASE_DIR / "synthetic_dataset" / "evaluation_data" / "predicted_tones_hubert.json"

# ==============================================================================
# DATA PREPARATION
# ==============================================================================
def load_custom_dataset():
    splits = {}
    print(f"\n🔍 Looking for metadata in: {METADATA_DIR}")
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
                # Tone strings "1"-"5" map to vocab indices 5-9 (shifted by "|" at index 4)
                if t_str in VOCAB_DICT:
                    labels.append(VOCAB_DICT[t_str])
                else:
                    labels.append(VOCAB_DICT["<unk>"])
            
            audio_full_path = BASE_DIR / entry['audio_path']
            if audio_full_path.exists():
                data.append({"audio_path": str(audio_full_path), "labels": labels})
        
        print(f"   -> Loaded {len(data)} examples for {split_name}")
        splits[split_name] = Dataset.from_list(data)
    return DatasetDict(splits)

def prepare_batch(batch, processor):
    audio_array, _ = librosa.load(batch["audio_path"], sr=TARGET_SAMPLING_RATE)
    batch["input_values"] = processor(audio_array, sampling_rate=TARGET_SAMPLING_RATE).input_values[0]
    return batch

@dataclass
class DataCollatorCTC:
    processor: Wav2Vec2Processor
    padding: bool = True
    
    def __call__(self, features):
        input_features = [{"input_values": f["input_values"]} for f in features]
        label_features = [{"input_ids": f["labels"]} for f in features]

        batch = self.processor.pad(input_features, padding=self.padding, return_tensors="pt")
        
        # Manually pad labels
        labels_list = [torch.tensor(f["input_ids"]) for f in label_features]
        labels_batch = torch.nn.utils.rnn.pad_sequence(labels_list, batch_first=True, padding_value=-100)
        
        batch["labels"] = labels_batch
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

def make_inputs_require_grad_custom(module, input, output):
    if isinstance(output, tuple):
        return (output[0].requires_grad_(True).clone(),) + output[1:]
    return output.requires_grad_(True).clone()

# ==============================================================================
# MAIN
# ==============================================================================
if __name__ == "__main__":
    print("🔧 Setting up vocab...")
    os.makedirs(VOCAB_DIR, exist_ok=True)
    with open(VOCAB_FILE, 'w') as f: json.dump(VOCAB_DICT, f)
    
    # Note: HuBERT uses the same tokenizer logic as Wav2Vec2
    tokenizer = Wav2Vec2CTCTokenizer(VOCAB_FILE, unk_token="<unk>", pad_token="<pad>", word_delimiter_token="|")
    feature_extractor = Wav2Vec2FeatureExtractor.from_pretrained(MODEL_NAME)
    processor = Wav2Vec2Processor(feature_extractor=feature_extractor, tokenizer=tokenizer)

    raw_datasets = load_custom_dataset()
    processed_datasets = raw_datasets.map(prepare_batch, remove_columns=["audio_path"], num_proc=1, fn_kwargs={"processor": processor})

    print(f"\nLoading HuBERT Model: {MODEL_NAME}")
    # --- CHANGE: Use HubertForCTC ---
    model = HubertForCTC.from_pretrained(
        MODEL_NAME, 
        num_labels=NUM_LABELS, 
        ctc_loss_reduction="mean", 
        ignore_mismatched_sizes=True,
        mask_time_prob=0.0, 
        mask_feature_prob=0.0,
        vocab_size=len(processor.tokenizer),
        pad_token_id=processor.tokenizer.pad_token_id,
    )
    
    model.get_input_embeddings = lambda: model.hubert.feature_projection
    # --- STRATEGY: Unfreeze Encoder Layers ---
    model.freeze_feature_encoder() 
    
    print("🧊 Unfreezing last 2 Transformer layers...")
    # Note: HuBERT structure is model.hubert.encoder...
    for param in model.hubert.encoder.layers[:-2].parameters():
        param.requires_grad = False
    for param in model.hubert.encoder.layers[-2:].parameters():
        param.requires_grad = True
    
    model.hubert.feature_projection.register_forward_hook(make_inputs_require_grad_custom)
    def _dummy(self): pass
    model.enable_input_require_grads = types.MethodType(_dummy, model) 
       
    # Init LM Head (weight only — bias handled after PEFT wrapping)
    model.lm_head.weight.data.normal_(0, 0.02)
    model.lm_head.bias.data.zero_()

    # LoRA Configuration
    lora_config = LoraConfig(
        r=8, lora_alpha=16,
        target_modules=["q_proj", "v_proj", "k_proj", "out_proj"],
        lora_dropout=0.1, bias="none",
        modules_to_save=["lm_head"]
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    # Anti-blank-collapse: set blank token (index 0) bias strongly negative AFTER
    # PEFT wrapping so it survives the modules_to_save copy. This forces the model
    # to route probability mass through real tone tokens from the very first step.
    for name, mod in model.named_modules():
        if hasattr(mod, 'bias') and mod.bias is not None and mod.bias.shape[0] == NUM_LABELS:
            mod.bias.data[0] = -10.0
            print(f"✅ Anti-blank bias applied to: {name}")

    data_collator = DataCollatorCTC(processor=processor, padding=True)

    training_args = TrainingArguments(
        output_dir=str(OUTPUT_DIR),
        per_device_train_batch_size=16,   # doubled — HuBERT base is small enough
        gradient_accumulation_steps=1,    # no longer needed with larger batch
        num_train_epochs=15,
        logging_steps=10,
        save_strategy="epoch",
        eval_strategy="epoch",
        fp16=True,
        learning_rate=2e-5,
        warmup_ratio=0.1,
        max_grad_norm=1.0,
        save_total_limit=1,
        report_to="none",
        gradient_checkpointing=False,     # off — was halving GPU throughput; 4060 has enough VRAM
        dataloader_num_workers=0,         # keep 0 for Windows stability
        dataloader_pin_memory=True,       # faster CPU→GPU tensor transfer
        metric_for_best_model="eval_loss",
        greater_is_better=False,
        load_best_model_at_end=True,
        group_by_length=True
    )

    trainer = Trainer(
        model=model, args=training_args, train_dataset=processed_datasets["train"],
        eval_dataset=processed_datasets.get("val"), data_collator=data_collator,
        tokenizer=processor.feature_extractor, compute_metrics=compute_metrics,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=7)]
    )

    print("\n🚀 Starting Training (HuBERT + LoRA)...")
    trainer.train()
    trainer.save_model(str(OUTPUT_DIR / "final_best"))

    # --- PREDICTION ---
    print("\n--- Generating Predictions ---")
    if "test" in processed_datasets:
        output = trainer.predict(processed_datasets["test"])
        predictions = output.predictions
        labels = output.label_ids

        final_tone_predictions = []
        pred_tensor = torch.from_numpy(predictions)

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

        print(f"Processing {len(labels)} test sequences...")
        for i in range(len(labels)):
            logits = pred_tensor[i]          # [T, vocab_size]
            decoded = greedy_ctc_decode(logits)

            for pid in decoded:
                # Vocab: "|"=4, "1"=5, "2"=6, "3"=7, "4"=8, "5"=9
                # Recover tone: pid - 4  (5-4=1 ... 9-4=5)
                if 5 <= pid <= 9:
                    final_tone_predictions.append(int(pid - 4))
                # Delimiter "|" and special tokens are silently skipped
                    
        print(f"Total Tokens Predicted: {len(final_tone_predictions)}")
        PREDICTION_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(PREDICTION_OUTPUT_PATH, 'w') as f: json.dump(final_tone_predictions, f)
        print(f"✅ Saved to: {PREDICTION_OUTPUT_PATH}")