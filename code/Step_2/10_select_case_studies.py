"""
Select the Section 5 case-study tokens deterministically from real test-set records.

WHY THIS EXISTS
---------------
The v4.4 Section 5 case studies described two utterances that do not exist in the
test set -- one ("ni3 hao3" with hao3 T3->T2) exists in no split of the corpus at
all -- while presenting them as "selected from the synthetic test set" with
per-model predictions. The defect survived Stage 2.5, Stage 3, Stage 4.5 and a full
retraction sweep because those instruments read prose and never opened the data.

The remedy is the same one applied to Figure 1: state the selection rule, run it
over the artifacts, and print the ids so the claim is checkable. A case study that
cannot name its utterance id is not verifiable and should not be written.

SELECTION RULES
---------------
Case 1  Baseline flags a real error that BOTH self-supervised detectors miss.
Case 2  Both self-supervised detectors flag a token that is in fact correct, and
        the Baseline does not.

Admissibility filters, applied to every candidate token:
  * the utterance is in the test split (the dumps cover exactly those 1,935);
  * Wav2Vec2's CTC decode has the SAME length as the reference for that
    utterance. Decoded and reference sequences are paired POSITIONALLY, so on an
    utterance where CTC inserted or deleted a symbol, position i of the decode is
    not necessarily position i of the reference. That is tolerable for an
    aggregate over 24,830 positions; it is not tolerable when the claim is about
    ONE token. 230 of 1,935 utterances are excluded by this filter;
  * the Baseline gives the SAME verdict at batch 1 and at batch 32. `collate_fn_pad`
    zero-pads without a length mask and the LSTM is bidirectional, so a token's
    prediction depends on its batch-mates. A token whose verdict moves with batch
    size is decided by the padding artefact, not by the model's read of the signal.

Ties are broken by (num_syllables, num_errors, sentence_idx, position, id) -- the
same shape of rule Figure 1 uses -- so the winner is a function of the artifacts
alone, with no discretion left to whoever runs it.

INPUTS
------
    evaluation_data/predicted_tones_lora_utt.json                (Wav2Vec2, GPU)
    evaluation_data/predicted_labels_hubert_binary_utt.json      (HuBERT, GPU)
    evaluation_data/predicted_labels_baseline_utt_b1.json        (09_dump..., --batch 1)
    evaluation_data/predicted_labels_baseline_utt_b32.json       (09_dump..., --batch 32)

The two baseline dumps backing Section 5 were produced on CUDA (RTX 4060 Laptop) on
2026-08-18 and ARE the canonical artifacts; the script prints their `device` stamp and
warns if it is not cuda, because per CLAUDE.md a cpu-stamped run is diagnostic only.
--baseline-suffix exists to point at a side-by-side diagnostic run without letting it
occupy the canonical filename.

Device sensitivity is measured, not assumed: CPU and CUDA agree on ALL 24,965 tokens at
batch 1 and differ on exactly ONE at batch 32, and the selection is identical either way
(same 230/602 filter counts, same 171/418 pools, same winners and alternates).
"""

import argparse
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
EVAL_DIR = BASE_DIR / "synthetic_dataset" / "evaluation_data"
META_DIR = BASE_DIR / "synthetic_dataset" / "metadata"


def _load(path):
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    return d["records"] if isinstance(d, dict) and "records" in d else d


def _device_of(path):
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    return (d.get("_provenance") or {}).get("device", "unstamped")


def select(baseline_suffix=""):
    w2 = {r["id"]: r for r in _load(EVAL_DIR / "predicted_tones_lora_utt.json")}
    hu = {r["id"]: r for r in _load(EVAL_DIR / "predicted_labels_hubert_binary_utt.json")}
    p1 = EVAL_DIR / f"predicted_labels_baseline_utt_b1{baseline_suffix}.json"
    p32 = EVAL_DIR / f"predicted_labels_baseline_utt_b32{baseline_suffix}.json"
    b1 = {r["id"]: r for r in _load(p1)}
    b32 = {r["id"]: r for r in _load(p32)}
    with open(META_DIR / "test_metadata.json", encoding="utf-8") as f:
        meta = {r["id"]: r for r in json.load(f)}

    print(f"baseline dumps: device={_device_of(p1)} (b1), {_device_of(p32)} (b32)")
    if "cuda" not in _device_of(p1) or "cuda" not in _device_of(p32):
        print("  ** DIAGNOSTIC ONLY -- not a basis for a manuscript claim (CLAUDE.md) **")

    c1, c2, n_ctc_skip, n_pad_skip = [], [], 0, 0
    for uid, m in meta.items():
        W, H, B1, B32 = w2[uid], hu[uid], b1[uid], b32[uid]
        ref, prod = B1["ref_tones"], B1["prod_tones"]
        if len(W["pred_tones"]) != len(ref):
            n_ctc_skip += 1
            continue
        for i in range(len(ref)):
            if B1["pred_binary"][i] != B32["pred_binary"][i]:
                n_pad_skip += 1
                continue
            gt = int(ref[i] != prod[i])
            base = B1["pred_binary"][i]
            w2f = int(W["pred_tones"][i] != ref[i])
            huf = H["pred_binary"][i]
            key = (m["num_syllables"], m["num_errors"], m["sentence_idx"], i, uid)
            if gt == 1 and base == 1 and w2f == 0 and huf == 0:
                c1.append(key)
            elif gt == 0 and base == 0 and w2f == 1 and huf == 1:
                c2.append(key)

    c1.sort()
    c2.sort()
    print(f"utterances excluded by the CTC length filter : {n_ctc_skip}")
    print(f"tokens excluded by the batch-stability filter: {n_pad_skip}")
    for label, pool in (("CASE 1  baseline catches, both SSL miss", c1),
                        ("CASE 2  both SSL false-flag, baseline correct", c2)):
        print(f"\n=== {label} -- {len(pool)} candidates ===")
        if not pool:
            print("  NONE. Do not write this case study.")
            continue
        for rank, (ns, ne, si, i, uid) in enumerate(pool[:3]):
            m = meta[uid]
            pin, epin = m["original_pinyin"].split(), m["error_pinyin"].split()
            mark = "WINNER" if rank == 0 else f"  alt{rank}"
            print(f"  {mark}  {uid}  pos {i}  {pin[i]} -> {epin[i]}  "
                  f"ref T{m['ref_tones'][i]} / produced T{m['prod_tones'][i]}  "
                  f"w2v2 decodes T{w2[uid]['pred_tones'][i]}")
            print(f"          '{m['original_pinyin']}'  {m['voice_model']} "
                  f"{m['pitch_shift']:+g} st x{m['speed_factor']}  "
                  f"{ns} syllables, {ne} injected error(s)")
    return c1, c2


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline-suffix", default="",
                    help="e.g. .CPU-DIAGNOSTIC to read the WSL diagnostic dumps")
    select(ap.parse_args().baseline_suffix)
