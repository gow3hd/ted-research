"""
Dump the CNN-LSTM baseline's per-token test-set predictions, utterance-keyed.

WHY THIS EXISTS
---------------
The baseline's predictions were never persisted: `06_statistical_significance.py`
regenerates them in-loop for McNemar and throws them away. Both SSL models DO have
utterance-keyed dumps (`predicted_tones_lora_utt.json`,
`predicted_labels_hubert_binary_utt.json`), so any claim about a specific token was
checkable for the SSL models and unverifiable for the baseline. The manuscript's
Section 5 case studies made exactly such claims; they could not be traced, and were
found on 2026-08-18 to describe utterances that are not in the test split.

BATCH SIZE IS PART OF THE RESULT, NOT A SPEED KNOB
--------------------------------------------------
`collate_fn_pad` zero-pads to the longest item in the batch and the LSTM is
`bidirectional=True` with NO length mask, so the backward pass runs through padding
into real timesteps. A token's prediction therefore depends on which other
utterances shared its batch. `06` used batch 32; the in-loop training eval used 16.

This script takes `--batch` and stamps it. Run it at BOTH 1 and 32 and require the
two to agree before quoting any individual token: batch 1 has no padding at all and
is the clean basis (the same argument that made batch-1 the VERIFIED basis for
HuBERT on 2026-08-15), while agreement with batch 32 shows the token is not one the
padding artefact decides.

DEVICE
------
`provenance.write_results` auto-stamps `device`. Per CLAUDE.md, a dump stamped `cpu`
is DIAGNOSTIC and must not back a manuscript claim; produce the canonical dump on
Windows with `code/scripts/venv`.

USAGE
-----
    python 09_dump_baseline_predictions.py --batch 1
    python 09_dump_baseline_predictions.py --batch 32
"""

import argparse
import importlib.util as _ilu
import json
import sys
from pathlib import Path

import numpy as np
import torch
from torch.utils.data import DataLoader

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from provenance import write_results

_spec = _ilu.spec_from_file_location(
    "baseline_mod", Path(__file__).parent / "01_train_baseline_model.py")
_mod = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
CNN_LSTM_Baseline = _mod.CNN_LSTM_Baseline
ToneErrorDataset = _mod.ToneErrorDataset
collate_fn_pad = _mod.collate_fn_pad
INPUT_DIM = _mod.INPUT_DIM
HIDDEN_DIM = _mod.HIDDEN_DIM
GlobalScaler = _mod.GlobalScaler

BASE_DIR = Path(__file__).resolve().parent.parent.parent
METADATA_DIR = BASE_DIR / "synthetic_dataset" / "metadata"
FEATURE_DIR = BASE_DIR / "synthetic_dataset" / "features" / "baseline_enhanced"
EVAL_DIR = BASE_DIR / "synthetic_dataset" / "evaluation_data"
MODEL_PATH = (BASE_DIR / "synthetic_dataset" / "models"
              / "baseline_sequence_tagger" / "best_model.pt")

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def utterance_index(split="test"):
    """
    Reproduce ToneErrorDataset's admission rule so dataset position -> utterance id.

    The Dataset stores only path/ref/prod, not the id, so the mapping has to be
    rebuilt here under EXACTLY the same filters (missing feature file, empty or
    mismatched tone sequences). Any divergence would silently misattribute every
    token after the first skipped utterance, which is the alignment failure that
    invalidated Table 1's W2V2 row in the first place -- so it is asserted against
    the Dataset's own length below, not assumed.
    """
    with open(METADATA_DIR / f"{split}_metadata.json", encoding="utf-8") as f:
        meta = json.load(f)
    kept = []
    for sample in meta:
        sid = sample["id"]
        if not (FEATURE_DIR / split / f"{sid}.npy").exists():
            continue
        ref = [int(t) if str(t).isdigit() else 5 for t in sample.get("ref_tones", [])]
        prod = [int(t) if str(t).isdigit() else 5 for t in sample.get("prod_tones", [])]
        if len(ref) == 0 or len(ref) != len(prod):
            continue
        kept.append({"id": sid, "ref_tones": ref, "prod_tones": prod})
    return kept


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", type=int, default=1,
                    help="eval batch size; part of the result (see module docstring)")
    ap.add_argument("--split", default="test")
    args = ap.parse_args()

    index = utterance_index(args.split)

    scaler = GlobalScaler()
    with open(METADATA_DIR / "train_metadata.json", encoding="utf-8") as f:
        train_meta = json.load(f)
    scaler.fit(FEATURE_DIR / "train", train_meta)

    dataset = ToneErrorDataset(args.split, scaler=scaler)
    assert len(dataset) == len(index), (
        f"index rebuild disagrees with the Dataset: {len(index)} vs {len(dataset)}. "
        "The admission rule in utterance_index() has drifted from ToneErrorDataset."
    )
    loader = DataLoader(dataset, batch_size=args.batch, shuffle=False,
                        collate_fn=collate_fn_pad)

    model = CNN_LSTM_Baseline(input_dim=INPUT_DIM, hidden_dim=HIDDEN_DIM).to(DEVICE)
    if not MODEL_PATH.exists():
        sys.exit(f"Baseline checkpoint not found at {MODEL_PATH}")
    model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
    model.eval()

    flat = []
    with torch.no_grad():
        for features, labels in loader:
            if features is None:
                continue
            logits = model(features.to(DEVICE))
            preds = torch.argmax(logits.view(-1, 2), dim=1)
            valid = labels.view(-1).to(DEVICE) != -100
            flat.extend(preds[valid].cpu().numpy().tolist())

    n_tokens = sum(len(u["ref_tones"]) for u in index)
    assert len(flat) == n_tokens, (
        f"predicted {len(flat)} tokens for {n_tokens} reference tokens -- "
        "flattening does not line up with the metadata"
    )

    records, cur = [], 0
    for u in index:
        k = len(u["ref_tones"])
        records.append({**u, "pred_binary": [int(v) for v in flat[cur:cur + k]]})
        cur += k

    out = EVAL_DIR / f"predicted_labels_baseline_utt_b{args.batch}.json"
    write_results(
        out, {"records": records},
        script=__file__, checkpoint=MODEL_PATH, decode_seed=42,
        batch_size=args.batch, group_by_length=False,
        model="baseline_cnn_lstm",
        split=args.split,
        n_utterances=len(records),
        n_tokens=n_tokens,
        alignment="utterance-keyed; admission rule asserted against ToneErrorDataset",
        sampler_note=("shuffle=False; collate_fn_pad has NO length mask, so the "
                      "bidirectional LSTM reads padding -- batch_size changes "
                      "predictions and is recorded as part of the result"),
    )
    print(f"wrote {out}")
    print(f"  {len(records):,} utterances / {n_tokens:,} tokens / batch {args.batch}")
    print(f"  flag rate {np.mean(flat):.4f}")


if __name__ == "__main__":
    main()
