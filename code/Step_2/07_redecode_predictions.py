"""
Re-decode saved SSL checkpoints with a SEQUENTIAL predict pass and emit
utterance-keyed predictions.

WHY THIS EXISTS
---------------
`02_train_lora_w2v2.py` and `03_train_hubert.py` both set `group_by_length=True`
in `TrainingArguments`. In transformers >= 4.30, `Trainer._get_eval_sampler`
returns a `LengthGroupedSampler` (not `SequentialSampler`) whenever that flag is
set, and it applies to `trainer.predict` as well as to eval. `Trainer` never
restores the original order on the way out, so the flat prediction lists those
scripts dumped to `evaluation_data/*.json` are in length-grouped (and
within-megabatch randomised) order.

Consumers that re-derive references from `test_metadata.json` and align by
GLOBAL POSITION are therefore comparing unrelated token pairs:
  - `05_evaluate_tonal_error_detection.py` (Table 1 W2V2 row, Table 2)
  - `06_statistical_significance.py`       (both McNemar tests)

`LengthGroupedSampler` randomises within megabatches, so the existing files
cannot be un-permuted. Re-decoding is the only fix.

WHAT THIS SCRIPT DOES
---------------------
Decode only — it does NOT retrain. It loads an existing `final_best` checkpoint,
runs one predict pass with `group_by_length=False`, and writes predictions keyed
by utterance id so no downstream consumer has to trust global position again.

It also verifies the ordering claim rather than asserting it: the label matrix
returned by `trainer.predict` is compared row-by-row against the labels rebuilt
from `test_metadata.json` in file order. A mismatch aborts before anything is
written.

Alignment convention follows `Step_3/07_evaluate_real_latic.py` (the per-utterance
positional alignment the manuscript's Section 4.3 actually describes):
`n = min(len(decoded), len(ref))` within each utterance, with the shortfall
`len(ref) - n` reported as decode coverage rather than silently dropped.

USAGE
-----
    python 07_redecode_predictions.py --model w2v2   [--ckpt <dir>] [--seed 42]
    python 07_redecode_predictions.py --model hubert [--ckpt <dir>] [--seed 42]

OUTPUTS (per model, under synthetic_dataset/evaluation_data/)
    <stem>_utt.json   utterance-keyed records  [{id, ref_tones, prod_tones, pred_*}]
    <stem>_seq.json   flat list in TRUE metadata order (drop-in for 05/06)
Existing scrambled files are left untouched.
"""

import argparse
import json
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", category=UserWarning)

import numpy as np
import torch

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent.parent
METADATA_DIR = BASE_DIR / "synthetic_dataset" / "metadata"
EVAL_DIR = BASE_DIR / "synthetic_dataset" / "evaluation_data"
MODELS_DIR = BASE_DIR / "synthetic_dataset" / "models"

TARGET_SAMPLING_RATE = 16000

# Must match 02_train_lora_w2v2.py exactly.
VOCAB_DICT = {
    "<pad>": 0, "<s>": 1, "</s>": 2, "<unk>": 3, "|": 4,
    "1": 5, "2": 6, "3": 7, "4": 8, "5": 9,
}
BLANK_ID = VOCAB_DICT["<pad>"]


def load_test_metadata():
    """Test metadata in FILE ORDER. This ordering is the alignment authority."""
    with open(METADATA_DIR / "test_metadata.json", "r", encoding="utf-8") as f:
        meta = json.load(f)
    for m in meta:
        if len(m["ref_tones"]) != len(m["prod_tones"]):
            sys.exit(f"FATAL: ref/prod length mismatch in utterance {m['id']}")
    return meta


def as_int_tones(seq):
    return [int(t) if str(t).isdigit() else 5 for t in seq]


def greedy_ctc_decode(logits_2d, blank_id=BLANK_ID):
    """Greedy CTC: argmax -> collapse repeats -> strip blanks. Same as 02/Step_3."""
    raw = np.argmax(logits_2d, axis=-1).tolist()
    collapsed, prev = [], None
    for tok in raw:
        if tok != prev:
            collapsed.append(tok)
        prev = tok
    return [t for t in collapsed if t != blank_id]


def verify_order(label_ids, expected_rows, name):
    """
    Confirm the predict pass came back in metadata order.

    `expected_rows[i]` is the unpadded label sequence for utterance i. Rows are
    compared after stripping -100 padding, so this is invariant to batch padding
    width but NOT to reordering — which is exactly the property under test.
    """
    if len(label_ids) != len(expected_rows):
        sys.exit(f"FATAL: {name} returned {len(label_ids)} rows, "
                 f"expected {len(expected_rows)}")
    bad = []
    for i, row in enumerate(label_ids):
        got = [int(x) for x in row if int(x) != -100]
        if got != expected_rows[i]:
            bad.append(i)
            if len(bad) > 5:
                break
    if bad:
        sys.exit(
            f"FATAL: {name} predict output is NOT in metadata order "
            f"(first mismatching rows: {bad[:5]}).\n"
            f"       group_by_length was not disabled, or the sampler changed. "
            f"Refusing to write predictions."
        )
    print(f"   ✅ order verified: {len(label_ids)} rows match metadata order")


def load_step3_module():
    """
    Import Step_3/07_evaluate_real_latic.py by path for its `build_ssl_model`.

    Same by-path import convention Step_4 uses (see CLAUDE.md: do not rename or
    move these scripts). Step_3's heavy deps are function-local and it is
    __main__-guarded, so importing it is cheap and runs no evaluation.
    """
    import importlib.util
    path = BASE_DIR / "code" / "Step_3" / "07_evaluate_real_latic.py"
    if not path.exists():
        sys.exit(f"FATAL: Step_3 loader not found at {path}")
    spec = importlib.util.spec_from_file_location("step3_eval", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["step3_eval"] = mod
    spec.loader.exec_module(mod)
    if not hasattr(mod, "build_ssl_model"):
        sys.exit("FATAL: Step_3 has no build_ssl_model — the shared loader "
                 "refactor was reverted. Re-apply it rather than inlining a copy.")
    return mod


def warn_missing_unfrozen_layers(ckpt):
    """
    Report the encoder-layer situation for a W2V2 checkpoint.

    CORRECTED 2026-08-14. An earlier version of this function concluded that the
    checkpoint was INCOMPLETE because it holds no full-rank weights for
    encoder.layers[22:24], which 02:222-225 appears to unfreeze. That conclusion
    was WRONG, and the reasoning is worth keeping so it is not re-derived:

    02 unfreezes those layers and THEN calls get_peft_model(). In the installed
    peft, `LoraModel._mark_only_adapters_as_trainable` does:

        for n, p in model.named_parameters():
            if self.prefix not in n:      # prefix == "lora_"
                p.requires_grad = False

    and `inject_adapter` calls it unconditionally. So get_peft_model RE-FREEZES
    every non-LoRA parameter, nullifying the unfreeze that ran a few lines above.
    Those layers were never trained, so there are no trained weights to lose and
    the checkpoint is COMPLETE — it contains everything that was actually fitted
    (LoRA adapters + the lm_head kept via modules_to_save).

    Confirmed empirically: reloading this checkpoint and decoding the test split
    gives 5-class tone accuracy 0.6948, against the live in-training validation
    accuracy of 0.6788 at epoch 10. A model missing two trained encoder layers
    would not land there.

    The real defect this exposes is a METHODS misstatement: the manuscript and
    techContext both claim the last two encoder layers were unfrozen. They were
    not. Only LoRA and the lm_head were trained.
    """
    import struct
    f = Path(ckpt) / "adapter_model.safetensors"
    if not f.exists():
        return
    with open(f, "rb") as fh:
        n = struct.unpack("<Q", fh.read(8))[0]
        hdr = json.loads(fh.read(n))
    keys = [k for k in hdr if k != "__metadata__"]
    full_rank_enc = [
        k for k in keys
        if "lora_" not in k and "encoder.layers." in k and "modules_to_save" not in k
    ]
    if not full_rank_enc:
        print(f"   ℹ️  checkpoint holds {len(keys)} tensors: LoRA + lm_head, no "
              f"full-rank encoder weights.")
        print(f"      Expected — get_peft_model() re-froze encoder.layers[22:24] "
              f"after 02 unfroze them,")
        print(f"      so they were never trained. Checkpoint is COMPLETE; this "
              f"decode IS the trained model.")
        print(f"      (NB: the paper's 'last two layers unfrozen' claim is "
              f"therefore incorrect.)")


# ==============================================================================
# Wav2Vec2 (CTC)
# ==============================================================================
def run_w2v2(ckpt, seed):
    from datasets import Dataset
    from transformers import (
        Wav2Vec2Processor, Wav2Vec2CTCTokenizer, TrainingArguments, Trainer,
    )
    from dataclasses import dataclass
    import librosa

    MODEL_NAME = "jonatasgrosman/wav2vec2-large-xlsr-53-chinese-zh-cn"
    VOCAB_DIR = SCRIPT_DIR / "vocab_5class"
    VOCAB_DIR.mkdir(parents=True, exist_ok=True)
    vocab_file = VOCAB_DIR / "vocab.json"
    with open(vocab_file, "w") as f:
        json.dump(VOCAB_DICT, f)

    # Load through Step_3's build_ssl_model — the ONLY blessed loader for these
    # checkpoints. It neutralizes the PEFT gradient-checkpointing prep path that
    # otherwise raises NotImplementedError: get_input_embeddings not auto-handled
    # for Wav2Vec2Model. Do not reimplement this here.
    step3 = load_step3_module()
    print(f"Loading via Step_3.build_ssl_model from {ckpt} ...")
    warn_missing_unfrozen_layers(ckpt)
    # to_device=False: Trainer owns device placement for the predict pass.
    model, fe, _ = step3.build_ssl_model("w2v2", ckpt=ckpt, to_device=False)

    tokenizer = Wav2Vec2CTCTokenizer(
        str(vocab_file), unk_token="<unk>", pad_token="<pad>", word_delimiter_token="|"
    )
    processor = Wav2Vec2Processor(feature_extractor=fe, tokenizer=tokenizer)

    meta = load_test_metadata()

    # Labels are built from prod_tones, exactly as in 02's load_custom_dataset.
    expected_rows, rows = [], []
    for m in meta:
        labels = [VOCAB_DICT.get(str(t), VOCAB_DICT["<unk>"]) for t in m["prod_tones"]]
        expected_rows.append(labels)
        rows.append({"audio_path": str(BASE_DIR / m["audio_path"]), "labels": labels})

    missing = [r["audio_path"] for r in rows if not Path(r["audio_path"]).exists()]
    if missing:
        sys.exit(f"FATAL: {len(missing)} test audio files not found, e.g. {missing[0]}")

    ds = Dataset.from_list(rows)

    def prepare(batch):
        audio, _ = librosa.load(batch["audio_path"], sr=TARGET_SAMPLING_RATE)
        batch["input_values"] = processor(
            audio, sampling_rate=TARGET_SAMPLING_RATE
        ).input_values[0]
        return batch

    # num_proc=1: multiprocessing can reorder nothing here (map preserves order),
    # but keeping it single-process removes one variable from an ordering audit.
    ds = ds.map(prepare, remove_columns=["audio_path"], num_proc=1)

    @dataclass
    class Collator:
        processor: object

        def __call__(self, features):
            inputs = [{"input_values": f["input_values"]} for f in features]
            batch = self.processor.pad(inputs, padding=True, return_tensors="pt")
            label_list = [torch.tensor(f["labels"]) for f in features]
            maxlen = max(len(x) for x in label_list)
            padded = torch.full((len(label_list), maxlen), -100, dtype=torch.long)
            for i, x in enumerate(label_list):
                padded[i, : len(x)] = x
            batch["labels"] = padded
            return batch

    args = TrainingArguments(
        output_dir=str(BASE_DIR / "synthetic_dataset" / "models" / "_redecode_tmp"),
        per_device_eval_batch_size=8,
        dataloader_num_workers=0,
        group_by_length=False,   # ← THE FIX: sequential sampler on the predict pass
        report_to="none",
        seed=seed,
        fp16=torch.cuda.is_available(),
    )
    trainer = Trainer(
        model=model, args=args, data_collator=Collator(processor),
        tokenizer=processor.feature_extractor,
    )

    print("\nRunning sequential predict pass ...")
    out = trainer.predict(ds)
    verify_order(out.label_ids, expected_rows, "w2v2")

    records, flat = [], []
    for i, m in enumerate(meta):
        decoded = [pid - 4 for pid in greedy_ctc_decode(out.predictions[i]) if 5 <= pid <= 9]
        records.append({
            "id": m["id"],
            "ref_tones": as_int_tones(m["ref_tones"]),
            "prod_tones": as_int_tones(m["prod_tones"]),
            "pred_tones": [int(t) for t in decoded],
        })
        flat.extend(int(t) for t in decoded)
    return records, flat, "predicted_tones_lora"


# ==============================================================================
# HuBERT-Binary
# ==============================================================================
def run_hubert(ckpt, seed, batch_size=1, group_by_length=False):
    """
    HuBERT-Binary emits exactly one prediction per syllable (uniform segment
    pooling, no CTC), so per-utterance alignment is exact and coverage is 100%.
    The published Table 1 HuBERT row was computed in-loop and is CORRECT; only
    the saved FILE was scrambled, which is what breaks the second McNemar test.
    """
    import importlib.util
    from datasets import Dataset
    from transformers import Wav2Vec2FeatureExtractor, TrainingArguments, Trainer
    from peft import PeftModel
    import librosa

    # Reuse the exact model class from 03 rather than re-implementing the
    # segment-pooling head (Step_4 imports by path for the same reason).
    spec = importlib.util.spec_from_file_location(
        "train_hubert", SCRIPT_DIR / "03_train_hubert.py"
    )
    mod = importlib.util.module_from_spec(spec)
    sys.modules["train_hubert"] = mod
    spec.loader.exec_module(mod)

    MODEL_NAME = "TencentGameMate/chinese-hubert-base"
    fe = Wav2Vec2FeatureExtractor.from_pretrained(MODEL_NAME)
    meta = load_test_metadata()

    expected_rows, rows = [], []
    for m in meta:
        ref, prod = as_int_tones(m["ref_tones"]), as_int_tones(m["prod_tones"])
        labels = [int(r != p) for r, p in zip(ref, prod)]
        expected_rows.append(labels)
        rows.append({
            "audio_path": str(BASE_DIR / m["audio_path"]),
            "labels": labels,
            "n_syllables": len(labels),
        })

    missing = [r["audio_path"] for r in rows if not Path(r["audio_path"]).exists()]
    if missing:
        sys.exit(f"FATAL: {len(missing)} test audio files not found, e.g. {missing[0]}")

    ds = Dataset.from_list(rows)

    def prepare(batch):
        audio, _ = librosa.load(batch["audio_path"], sr=TARGET_SAMPLING_RATE)
        batch["input_values"] = fe(audio, sampling_rate=TARGET_SAMPLING_RATE).input_values[0]
        return batch

    ds = ds.map(prepare, remove_columns=["audio_path"], num_proc=1)

    def collate(features):
        inputs = [{"input_values": f["input_values"]} for f in features]
        audio_lens = torch.tensor([len(f["input_values"]) for f in features],
                                  dtype=torch.long)
        batch = fe.pad(inputs, padding=True, return_tensors="pt")
        batch["audio_lens"] = audio_lens
        maxN = max(len(f["labels"]) for f in features)
        labels = torch.full((len(features), maxN), -100, dtype=torch.long)
        for i, f in enumerate(features):
            labels[i, : len(f["labels"])] = torch.tensor(f["labels"], dtype=torch.long)
        batch["labels"] = labels
        batch["n_syllables"] = torch.tensor(
            [f["n_syllables"] for f in features], dtype=torch.long
        )
        return batch

    # 03 wraps the WHOLE HubertBinaryClassifier in get_peft_model with
    # modules_to_save=["classifier"], so the binary head lives inside
    # adapter_model.safetensors. Wrap the same way here, not just the encoder.
    print(f"Building HubertBinaryClassifier and loading adapter from {ckpt} ...")
    model = mod.HubertBinaryClassifier(MODEL_NAME)
    model = PeftModel.from_pretrained(model, str(ckpt))
    model.eval()

    args = TrainingArguments(
        output_dir=str(BASE_DIR / "synthetic_dataset" / "models" / "_redecode_tmp"),
        per_device_eval_batch_size=batch_size,
        dataloader_num_workers=0,
        group_by_length=group_by_length,
        report_to="none",
        seed=seed,
        fp16=torch.cuda.is_available(),
    )
    if batch_size != 1:
        print("\n" + "!" * 68)
        print("  WARNING — HuBERT-Binary pooling is BATCH-COMPOSITION DEPENDENT.")
        print("  The saved feature extractor sets return_attention_mask=false, so")
        print("  forward() receives attention_mask=None and falls back to")
        print("  frame_lens = T (the batch's PADDED length). Syllable segments are")
        print("  then spread across trailing padding, and how wrong that is depends")
        print("  on how mixed the batch lengths are.")
        print(f"  batch_size={batch_size} ⇒ this number is not the model's true score.")
        print("  Use --batch-size 1 (no padding) for the faithful measurement.")
        print("!" * 68 + "\n")
    trainer = Trainer(model=model, args=args, data_collator=collate, tokenizer=fe)

    print("\nRunning sequential predict pass ...")
    out = trainer.predict(ds)
    verify_order(out.label_ids, expected_rows, "hubert")

    preds_2d = np.argmax(out.predictions, axis=-1)
    records, flat = [], []
    for i, m in enumerate(meta):
        n = len(m["ref_tones"])
        p = [int(x) for x in preds_2d[i][:n]]
        records.append({
            "id": m["id"],
            "ref_tones": as_int_tones(m["ref_tones"]),
            "prod_tones": as_int_tones(m["prod_tones"]),
            "pred_binary": p,
        })
        flat.extend(p)
    return records, flat, "predicted_labels_hubert_binary"


# ==============================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=["w2v2", "hubert"], required=True)
    ap.add_argument("--ckpt", default=None, help="Path to a final_best dir.")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--batch-size", type=int, default=None,
                    help="Eval batch size. Defaults: hubert=1, w2v2=8. For HuBERT, "
                         "ONLY batch-size 1 is faithful — its syllable pooling reads "
                         "the padded length when attention_mask is absent, which it is.")
    ap.add_argument("--group-by-length", action="store_true",
                    help="Restore length-grouped batching. Diagnostic only: reproduces "
                         "the batch composition the published numbers were computed "
                         "under. Output stays utterance-keyed, so scoring is unaffected.")
    ap.add_argument("--out-suffix", default="",
                    help="Suffix for output filenames, so diagnostic runs do not "
                         "overwrite the canonical ones.")
    args = ap.parse_args()
    batch_size = args.batch_size if args.batch_size is not None \
        else (1 if args.model == "hubert" else 8)

    if args.ckpt:
        ckpt = Path(args.ckpt)
    elif args.model == "w2v2":
        # Unsuffixed dir is the checkpoint behind the PUBLISHED Table 1 W2V2 row.
        ckpt = MODELS_DIR / "lora_unfrozen" / "final_best"
    else:
        ckpt = MODELS_DIR / "lora_hubert_binary" / "final_best"

    if not ckpt.exists():
        sys.exit(f"FATAL: checkpoint not found: {ckpt}")

    print("=" * 68)
    print(f"  Re-decode: {args.model}   (group_by_length=False)")
    print(f"  Checkpoint: {ckpt}")
    print("=" * 68)

    if args.model == "w2v2":
        records, flat, stem = run_w2v2(ckpt, args.seed)
    else:
        records, flat, stem = run_hubert(ckpt, args.seed, batch_size=batch_size,
                                         group_by_length=args.group_by_length)

    EVAL_DIR.mkdir(parents=True, exist_ok=True)
    utt_path = EVAL_DIR / f"{stem}_utt{args.out_suffix}.json"
    seq_path = EVAL_DIR / f"{stem}_seq{args.out_suffix}.json"
    import sys as _sys, pathlib as _pl
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
    from provenance import write_results

    # `--seed` here seeds decode-time RNG ONLY; it does not choose the model. The
    # model is `--ckpt`. Stamping this as a bare `seed` is what made every
    # re-decode read `seed: 42` while holding seed-123 weights, so the two are now
    # recorded under names that cannot be confused. `training_seed` is derived
    # from the checkpoint path by provenance.py unless given here.
    _prov = dict(script=__file__, checkpoint=ckpt, decode_seed=args.seed,
                 batch_size=batch_size, group_by_length=args.group_by_length,
                 model=args.model,
                 alignment="utterance-keyed; order verified against test_metadata.json")
    write_results(utt_path, {"records": records}, **_prov)
    write_results(seq_path, flat, **_prov)

    n_ref = sum(len(r["ref_tones"]) for r in records)
    print(f"\n  Utterances      : {len(records):,}")
    print(f"  Reference tokens: {n_ref:,}")
    print(f"  Predicted tokens: {len(flat):,}")
    if args.model == "w2v2":
        n_paired = sum(min(len(r["pred_tones"]), len(r["ref_tones"])) for r in records)
        print(f"  Paired (per-utt): {n_paired:,}  "
              f"(decode coverage {100 * n_paired / n_ref:.1f}%)")
    print(f"\n  ✅ {utt_path}")
    print(f"  ✅ {seq_path}")
    print("\n  Scrambled originals left untouched. Score with 08_recompute_tables.py.")


if __name__ == "__main__":
    main()
