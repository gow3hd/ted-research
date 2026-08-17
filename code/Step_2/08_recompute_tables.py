"""
Recompute Table 1, Table 2, and both McNemar tests from utterance-keyed
predictions produced by `07_redecode_predictions.py`.

This script exists because the published versions of these three artifacts were
all computed by aligning a length-grouped prediction dump against a flat
concatenation of `test_metadata.json` by GLOBAL POSITION. See the header of
`07_redecode_predictions.py` for the root cause.

Nothing here reads the scrambled files. Every model's predictions are matched to
their reference tones through the utterance id, so a reordering cannot silently
survive: alignment is by key, not by offset.

Alignment convention (matches Step_3/07_evaluate_real_latic.py, i.e. what the
manuscript's Section 4.3 describes): within each utterance,
`n = min(len(pred), len(ref))`, paired positionally; the shortfall
`len(ref) - n` is reported as a decode-coverage deficit, never silently dropped.

USAGE
    python 08_recompute_tables.py [--no-baseline] [--emit-multiseed]

    --no-baseline     skip regenerating CNN-LSTM predictions (McNemar needs them;
                      Table 1's Baseline row is read from its saved in-loop metrics
                      either way).
    --emit-multiseed  additionally write per-seed HuBERT metrics files under
                      `results/multiseed/hubert_batch1/` so 08_aggregate_seeds.py
                      can rebuild the synthetic aggregate from batch-1 scores.

MULTI-SEED (HuBERT)
    The published synthetic aggregate 0.702 ± 0.003 came from `03`'s in-loop metric
    under `group_by_length=True` for all three seeds. That sampler leaves the
    padded batch length in `frame_lens` (the model ships
    `return_attention_mask: false`), so syllable pooling reads trailing padding and
    the score depends on batch composition. Every `*_utt_seed{S}.json` produced by
    `07 --model hubert --batch-size 1` is free of that, and is scored here.

    Seeds are discovered from the files present; nothing is assumed to exist.

OUTPUT
    synthetic_dataset/results/final_ted/recomputed_tables.json
    (with --emit-multiseed) results/multiseed/hubert_batch1/metrics_seed{S}.json
"""

import argparse
import importlib.util
import json
import re
import statistics
import sys
from pathlib import Path

import numpy as np
from sklearn.metrics import (
    accuracy_score, confusion_matrix, f1_score,
    precision_score, recall_score,
)

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent.parent
METADATA_DIR = BASE_DIR / "synthetic_dataset" / "metadata"
EVAL_DIR = BASE_DIR / "synthetic_dataset" / "evaluation_data"
RESULTS_DIR = BASE_DIR / "synthetic_dataset" / "results"
OUT_PATH = RESULTS_DIR / "final_ted" / "recomputed_tables.json"

W2V2_UTT = EVAL_DIR / "predicted_tones_lora_utt.json"
HUBERT_UTT = EVAL_DIR / "predicted_labels_hubert_binary_utt.json"
BASELINE_METRICS = RESULTS_DIR / "baseline_sequence_tagger" / "metrics_final_weighted.json"

HUBERT_UTT_STEM = "predicted_labels_hubert_binary_utt"
MULTISEED_BATCH1_DIR = RESULTS_DIR / "multiseed" / "hubert_batch1"

# Written into each emitted per-seed file and honoured by 08_aggregate_seeds.py,
# which prefers the higher-precedence variant when both exist for the same
# (domain, model, seed) and reports what it set aside rather than dropping it
# silently.
BATCH1_VARIANT = "batch1_utterance_keyed"
MODEL_NAME_HUBERT = "LoRA-HuBERT-Binary"


def discover_hubert_seed_files():
    """
    Map {seed: path} for every batch-1 HuBERT utterance-keyed dump on disk.

    The unsuffixed file is seed 42 by the project's naming convention
    (`_seed{S}` suffixes on non-42 outputs). Seeds are read off the filenames
    rather than assumed, so a missing seed is visible instead of imputed.
    """
    found = {}
    unsuffixed = EVAL_DIR / f"{HUBERT_UTT_STEM}.json"
    if unsuffixed.exists():
        found[42] = unsuffixed
    for fp in sorted(EVAL_DIR.glob(f"{HUBERT_UTT_STEM}_seed*.json")):
        m = re.search(r"_seed(\d+)\.json$", fp.name)
        if m:
            found[int(m.group(1))] = fp
    return dict(sorted(found.items()))


def read_stamp(path):
    """Return the `_provenance` block of a file, from inside it or its sibling."""
    try:
        with open(path, encoding="utf-8") as f:
            payload = json.load(f)
        if isinstance(payload, dict) and "_provenance" in payload:
            return payload["_provenance"]
    except Exception:
        pass
    side = path.with_suffix("")
    side = side.with_name(side.name + ".provenance.json")
    if side.exists():
        try:
            with open(side, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def load_utt(path, label):
    if not path.exists():
        sys.exit(f"FATAL: {path} not found.\n"
                 f"       Run: python 07_redecode_predictions.py --model {label}")
    with open(path) as f:
        payload = json.load(f)
    # Stamped files are {"records": [...], "_provenance": {...}}; older ones are a
    # bare list. Accept both so a re-decode from either era still scores.
    if isinstance(payload, dict):
        prov = payload.get("_provenance", {})
        if prov:
            # Accept both stamp shapes: pre-2026-08-15 files carry a bare ambiguous
            # `seed`, newer ones carry decode_seed / training_seed. Nothing is
            # restamped, so both will coexist on disk indefinitely.
            print(f"   {path.name}: ckpt={prov.get('checkpoint', {}).get('md5', '?')[:8]} "
                  f"batch={prov.get('batch_size')} gbl={prov.get('group_by_length')} "
                  f"train_seed={prov.get('training_seed', '?')} "
                  f"decode_seed={prov.get('decode_seed', prov.get('seed'))}")
        return payload["records"]
    return payload


def binary_metrics(y_true, y_pred, n_ref_total):
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    return {
        "n_paired": int(len(y_true)),
        "coverage": float(len(y_true) / n_ref_total) if n_ref_total else 0.0,
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
        "error_f1": float(f1_score(y_true, y_pred, pos_label=1, zero_division=0)),
        "error_precision": float(precision_score(y_true, y_pred, pos_label=1, zero_division=0)),
        "error_recall": float(recall_score(y_true, y_pred, pos_label=1, zero_division=0)),
        "confusion_matrix": cm.tolist(),
        "flag_rate": float(y_pred.mean()),
    }


def w2v2_arrays(records):
    """
    Per-utterance positional alignment for CTC output.

    Returns (y_true, y_pred_binary, tone_pairs, n_ref_total) where tone_pairs is
    the list of (ref_tone, decoded_tone) used for the 5-class view and Table 2.
    """
    y_true, y_pred, tone_pairs = [], [], []
    n_ref_total = 0
    for r in records:
        ref, prod, pred = r["ref_tones"], r["prod_tones"], r["pred_tones"]
        n_ref_total += len(ref)
        n = min(len(pred), len(ref))
        for j in range(n):
            y_true.append(int(ref[j] != prod[j]))     # ground truth: is this an error?
            y_pred.append(int(pred[j] != ref[j]))     # model: decoded tone != reference
            tone_pairs.append((int(ref[j]), int(pred[j])))
    return y_true, y_pred, tone_pairs, n_ref_total


def hubert_arrays(records):
    y_true, y_pred = [], []
    n_ref_total = 0
    for r in records:
        ref, prod, pred = r["ref_tones"], r["prod_tones"], r["pred_binary"]
        n_ref_total += len(ref)
        n = min(len(pred), len(ref))
        for j in range(n):
            y_true.append(int(ref[j] != prod[j]))
            y_pred.append(int(pred[j]))
    return y_true, y_pred, n_ref_total


def hubert_multiseed(emit=False):
    """
    Score every batch-1 HuBERT seed dump and aggregate across seeds.

    Guards, because this is the exact metric that moved 0.7030 / 0.5797 / 0.7094 on
    sampler configuration alone with no model change:
      * each input's stamp is checked for `batch_size == 1` and
        `group_by_length == False`; anything else is reported as NOT COMPARABLE
        rather than quietly averaged in;
      * the checkpoint md5 is carried per seed, because the stamp's `seed` field is
        the DECODE-time RNG seed (42 for every re-decode) and does NOT identify the
        model. Which weights ran is established by the checkpoint, not the filename.
    """
    files = discover_hubert_seed_files()
    if not files:
        return None

    per_seed, rejected = {}, []
    for seed, path in files.items():
        stamp = read_stamp(path)
        bs, gbl = stamp.get("batch_size"), stamp.get("group_by_length")
        ckpt = stamp.get("checkpoint", {}) or {}
        recs = load_utt(path, "hubert")
        yt, yp, n_ref = hubert_arrays(recs)
        row = binary_metrics(yt, yp, n_ref)
        row.update({
            "seed": seed,
            "source_file": path.name,
            "checkpoint_path": ckpt.get("path"),
            "checkpoint_md5": ckpt.get("md5"),
            "stamped_batch_size": bs,
            "stamped_group_by_length": gbl,
            # Both stamp shapes accepted; `seed` on pre-2026-08-15 files is the
            # ambiguous field and, on a re-decode, always means the decode RNG.
            "decode_seed": stamp.get("decode_seed", stamp.get("seed")),
            "stamped_training_seed": stamp.get("training_seed"),
            "training_seed_source": stamp.get("training_seed_source"),
        })
        if bs == 1 and gbl is False:
            row["condition_status"] = "VERIFIED"           # the stamp proves it
        elif not stamp:
            row["condition_status"] = "UNSTAMPED"          # pre-stamp file, unknown
            row["condition_note"] = (
                "no _provenance and no sibling .provenance.json — this file predates "
                "provenance stamping, so the batch size and sampler that produced it "
                "are NOT established by the artifact. Its VALUE may still be correct; "
                "what is missing is the proof. Re-run "
                "`07_redecode_predictions.py --model hubert --batch-size 1` "
                "(inference only) to stamp it."
            )
            rejected.append(seed)
        else:
            row["condition_status"] = "NOT_COMPARABLE"     # stamped, wrong condition
            row["condition_note"] = (
                f"stamp reports batch_size={bs}, group_by_length={gbl}; a faithful "
                f"score requires batch_size=1 and group_by_length=False because "
                f"frame_lens falls back to the PADDED batch length"
            )
            rejected.append(seed)
        row["comparable"] = row["condition_status"] == "VERIFIED"
        per_seed[seed] = row

    verified = {s: r for s, r in per_seed.items() if r["comparable"]}
    # Seeds whose file is merely unstamped are a different case from seeds measured
    # under a known-wrong condition: the first is missing proof, the second is
    # disqualified. Only the first is eligible for the provisional aggregate.
    provisional = {s: r for s, r in per_seed.items()
                   if r["condition_status"] in ("VERIFIED", "UNSTAMPED")}

    def _stats(pool):
        d = {}
        for k in ("accuracy", "macro_f1", "error_f1", "error_precision", "error_recall"):
            vals = [r[k] for r in pool.values()]
            if not vals:
                continue
            d[k] = {
                "mean": round(statistics.mean(vals), 4),
                "std": round(statistics.pstdev(vals) if len(vals) > 1 else 0.0, 4),
                "n": len(vals),
                "values": {s: round(r[k], 4) for s, r in sorted(pool.items())},
            }
        return d

    agg = {
        "n_seeds": len(verified),
        "seeds": sorted(verified),
        "seeds_rejected": sorted(rejected),
        "condition": "batch_size=1, group_by_length=False, utterance-keyed alignment",
    }
    agg.update(_stats(verified))

    # Both aggregates are reported. Quoting the provisional one as if it were the
    # verified one is precisely the substitution this project has been burned by;
    # keeping them as separate named keys makes that substitution impossible to
    # make by accident.
    unstamped = sorted(s for s, r in per_seed.items()
                       if r["condition_status"] == "UNSTAMPED")
    if unstamped and len(provisional) > len(verified):
        agg["provisional_including_unstamped"] = {
            "n_seeds": len(provisional),
            "seeds": sorted(provisional),
            "seeds_unverified": unstamped,
            "status": "PROVISIONAL — NOT QUOTABLE AS A VERIFIED AGGREGATE",
            "caveat": (
                f"includes seed(s) {unstamped} whose decode condition is not "
                f"established by their artifact. Label INFERRED-FROM-COMPARISON, not "
                f"VERIFIED-BY-EXECUTION. Becomes verified after one inference-only "
                f"re-run of 07 at --batch-size 1 for those seeds."),
            **_stats(provisional),
        }

    # Distinct md5s are what prove three different models were scored. Identical
    # ones would mean the seeds never diverged — the 2026-08-14 "bit-identical
    # confusion matrices" failure, which is why it is asserted rather than assumed.
    md5s = {s: r["checkpoint_md5"] for s, r in verified.items() if r["checkpoint_md5"]}
    distinct = len(set(md5s.values()))
    agg["checkpoint_md5_per_seed"] = md5s
    agg["distinct_checkpoints"] = distinct
    if md5s and distinct != len(md5s):
        agg["WARNING"] = ("two or more seeds share a checkpoint md5 — these are not "
                          "independent models; do NOT report their spread as seed variance")

    if emit and verified:
        import sys as _sys, pathlib as _pl
        _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
        from provenance import write_results, input_fingerprint
        MULTISEED_BATCH1_DIR.mkdir(parents=True, exist_ok=True)
        # Only VERIFIED seeds are emitted. Emitting an unstamped seed here would
        # hand the aggregator a file asserting a condition no artifact establishes,
        # and the aggregator would then supersede a legacy record on that basis.
        for seed, r in sorted(verified.items()):
            payload = {
                "model": MODEL_NAME_HUBERT,
                "domain": "synthetic",
                "seed": seed,
                "variant": BATCH1_VARIANT,
                "accuracy": r["accuracy"],
                "macro_f1": r["macro_f1"],
                "error_f1": r["error_f1"],
                "error_precision": r["error_precision"],
                "error_recall": r["error_recall"],
                "confusion_matrix": r["confusion_matrix"],
                "n_paired": r["n_paired"],
                "supersedes": {
                    "file": f"multiseed/hubert/metrics_seed{seed}.json",
                    "reason": "in-loop metric under group_by_length=True reads the "
                              "padded batch length in frame_lens; this file is the "
                              "batch-1 rescore of the same checkpoint",
                },
            }
            write_results(
                MULTISEED_BATCH1_DIR / f"metrics_seed{seed}.json", payload,
                script=__file__,
                inputs=[input_fingerprint(files[seed])],
                checkpoint_note="no checkpoint loaded here: scored from an "
                                "utterance-keyed prediction dump. The weights are "
                                "under inputs[].upstream_provenance.checkpoint "
                                f"(md5 {r['checkpoint_md5']}).",
                seed_note=f"`seed` in the payload above is the TRAINING seed of the "
                          f"scored checkpoint (from its path, corroborated by md5 "
                          f"{(r['checkpoint_md5'] or '?')[:8]}). The upstream stamp's "
                          f"decode_seed is {r['decode_seed']} and identifies the RNG of "
                          f"the decode pass, NOT the model.",
                sampler_note="scoring runs no model. The inputs were decoded at "
                             "batch_size=1, group_by_length=False — verified from "
                             "their stamps before averaging.")
        agg["emitted_to"] = str(MULTISEED_BATCH1_DIR)

    return {"per_seed": per_seed, "aggregate": agg}


def mcnemar(y_true, y_a, y_b, name_a, name_b):
    """
    McNemar on paired correctness. b = A right / B wrong, c = A wrong / B right.
    Uses the exact binomial when b + c < 25, else the continuity-corrected chi2 —
    the published test used chi2 unconditionally, which is unreliable for small
    discordant counts.
    """
    from scipy.stats import binomtest, chi2 as chi2_dist

    y_true, y_a, y_b = np.asarray(y_true), np.asarray(y_a), np.asarray(y_b)
    n = min(len(y_a), len(y_b), len(y_true))
    if len(set((len(y_a), len(y_b), len(y_true)))) != 1:
        print(f"   ⚠️  length mismatch ({len(y_a)} vs {len(y_b)} vs {len(y_true)}) "
              f"— truncating to {n}. Investigate before quoting.")
    ca = (y_a[:n] == y_true[:n])
    cb = (y_b[:n] == y_true[:n])
    b = int(np.sum(ca & ~cb))
    c = int(np.sum(~ca & cb))

    if b + c == 0:
        return {"comparison": f"{name_a} vs {name_b}", "b": b, "c": c,
                "test": "none", "p_value": 1.0, "note": "no discordant pairs"}
    if b + c < 25:
        p = binomtest(b, b + c, 0.5).pvalue
        return {"comparison": f"{name_a} vs {name_b}", "n_pairs": n, "b": b, "c": c,
                "test": "exact_binomial", "p_value": float(p)}
    chi2 = (abs(b - c) - 1) ** 2 / (b + c)
    return {"comparison": f"{name_a} vs {name_b}", "n_pairs": n, "b": b, "c": c,
            "test": "chi2_continuity_corrected", "chi2": float(chi2),
            "p_value": float(chi2_dist.sf(chi2, 1))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-baseline", action="store_true")
    ap.add_argument("--emit-multiseed", action="store_true",
                    help="write per-seed batch-1 HuBERT metrics under "
                         "results/multiseed/hubert_batch1/ for 08_aggregate_seeds.py")
    args = ap.parse_args()

    with open(METADATA_DIR / "test_metadata.json", encoding="utf-8") as f:
        meta = json.load(f)
    n_ref_meta = sum(len(m["ref_tones"]) for m in meta)
    print(f"Reference tokens in metadata: {n_ref_meta:,} over {len(meta):,} utterances\n")

    out = {"metadata_tokens": n_ref_meta, "utterances": len(meta), "table1": {}}

    # ── Table 1 ────────────────────────────────────────────────────────────
    print("=" * 68)
    print("  TABLE 1 — synthetic test set")
    print("=" * 68)

    if BASELINE_METRICS.exists():
        with open(BASELINE_METRICS) as f:
            out["table1"]["baseline"] = {
                "source": "in-loop, paired tensors — NOT affected by the ordering bug",
                "metrics": json.load(f),
            }
        print("  Baseline CNN-LSTM : read from saved in-loop metrics (unaffected)")
    else:
        print(f"  ⚠️  Baseline metrics not found at {BASELINE_METRICS}")

    w2v2_rec = load_utt(W2V2_UTT, "w2v2")
    yt_w, yp_w, tone_pairs, n_ref_w = w2v2_arrays(w2v2_rec)
    out["table1"]["wav2vec2"] = binary_metrics(yt_w, yp_w, n_ref_w)
    m = out["table1"]["wav2vec2"]
    print(f"  LoRA-Wav2Vec2     : macro-F1 {m['macro_f1']:.4f}  acc {m['accuracy']:.4f}  "
          f"errF1 {m['error_f1']:.4f}")
    print(f"                      coverage {100 * m['coverage']:.1f}%  "
          f"({m['n_paired']:,}/{n_ref_w:,})  flag-rate {100 * m['flag_rate']:.1f}%")

    hub_rec = load_utt(HUBERT_UTT, "hubert")
    yt_h, yp_h, n_ref_h = hubert_arrays(hub_rec)
    out["table1"]["hubert_binary"] = binary_metrics(yt_h, yp_h, n_ref_h)
    m = out["table1"]["hubert_binary"]
    print(f"  LoRA-HuBERT-Binary: macro-F1 {m['macro_f1']:.4f}  acc {m['accuracy']:.4f}  "
          f"errF1 {m['error_f1']:.4f}")
    print(f"                      coverage {100 * m['coverage']:.1f}%  "
          f"({m['n_paired']:,}/{n_ref_h:,})")

    # ── Table 1 multi-seed — HuBERT at batch 1 ─────────────────────────────
    ms = hubert_multiseed(emit=args.emit_multiseed)
    if ms:
        print("\n" + "=" * 68)
        print("  TABLE 1 MULTI-SEED — LoRA-HuBERT-Binary, batch-1 rescore")
        print("=" * 68)
        for seed, r in sorted(ms["per_seed"].items()):
            st = r["condition_status"]
            flag = "" if st == "VERIFIED" else f"   ⚠️ {st}"
            md5 = (r["checkpoint_md5"] or "?")[:8]
            print(f"  seed {seed:<4} macro-F1 {r['macro_f1']:.4f}  acc {r['accuracy']:.4f}  "
                  f"errF1 {r['error_f1']:.4f}  ckpt {md5}  n={r['n_paired']:,}{flag}")
            if r.get("condition_note"):
                print(f"           {r['condition_note']}")
        a = ms["aggregate"]
        if "macro_f1" in a:
            print(f"\n  VERIFIED aggregate over {a['n_seeds']} seeds {a['seeds']}: "
                  f"macro-F1 {a['macro_f1']['mean']:.4f} ± {a['macro_f1']['std']:.4f}   "
                  f"acc {a['accuracy']['mean']:.4f} ± {a['accuracy']['std']:.4f}")
            print(f"  distinct checkpoints: {a['distinct_checkpoints']}/{a['n_seeds']}")
        p = a.get("provisional_including_unstamped")
        if p and "macro_f1" in p:
            print(f"\n  PROVISIONAL over {p['n_seeds']} seeds {p['seeds']} "
                  f"(unverified: {p['seeds_unverified']}): "
                  f"macro-F1 {p['macro_f1']['mean']:.4f} ± {p['macro_f1']['std']:.4f}   "
                  f"acc {p['accuracy']['mean']:.4f} ± {p['accuracy']['std']:.4f}")
            print(f"  ⚠️  {p['status']}")
        if a.get("WARNING"):
            print(f"  ⚠️  {a['WARNING']}")
        if a.get("emitted_to"):
            print(f"  → per-seed files written to {a['emitted_to']}")
        out["table1_multiseed_hubert"] = ms

    # ── Table 2 — Tone-2 forensics ─────────────────────────────────────────
    print("\n" + "=" * 68)
    print("  TABLE 2 — Wav2Vec2 decoding of intended Tone-2 syllables")
    print("=" * 68)
    t2 = [p for p in tone_pairs if p[0] == 2]
    dist = {}
    for t in (1, 2, 3, 4, 5):
        k = sum(1 for p in t2 if p[1] == t)
        dist[f"T{t}"] = {"n": k, "pct": (100.0 * k / len(t2)) if t2 else 0.0}
    out["table2"] = {"n_intended_T2": len(t2), "distribution": dist,
                     "note": "denominator = intended-T2 syllables PAIRED under "
                             "per-utterance alignment; differs from the published "
                             "n=2,847 taken from the misaligned file"}
    print(f"  n (intended T2, paired) = {len(t2):,}")
    for k, v in dist.items():
        print(f"    decoded {k}: {v['n']:>6,}  ({v['pct']:5.1f}%)")

    # ── McNemar ────────────────────────────────────────────────────────────
    print("\n" + "=" * 68)
    print("  McNEMAR — error-detection correctness, paired")
    print("=" * 68)
    # Do NOT initialise to [] before the skip check: a diagnostic --no-baseline run
    # would then SAVE an empty list over a previously computed McNemar block, which
    # is exactly what happened on 2026-08-15. A skipped test must be marked skipped,
    # never written as "no result".
    if args.no_baseline:
        out["mcnemar_skipped"] = ("--no-baseline: McNemar needs regenerated CNN-LSTM "
                                  "predictions. Any previously computed block is NOT "
                                  "reproduced here; re-run without the flag.")
        print("  skipped (--no-baseline) — recorded as mcnemar_skipped, not as an empty result")
    else:
        out["mcnemar"] = []
    if not args.no_baseline:
        spec = importlib.util.spec_from_file_location(
            "stat_mod", SCRIPT_DIR / "06_statistical_significance.py")
        stat_mod = importlib.util.module_from_spec(spec)
        sys.modules["stat_mod"] = stat_mod
        spec.loader.exec_module(stat_mod)

        y_base = np.asarray(stat_mod.get_baseline_predictions())
        print(f"  Baseline predictions: {len(y_base):,} tokens "
              f"(DataLoader shuffle=False — correctly ordered)")
        if len(y_base) != n_ref_meta:
            print(f"  ⚠️  baseline length {len(y_base):,} != metadata {n_ref_meta:,}")

        # Ground truth in metadata order, matching the baseline's own ordering.
        y_true_full = []
        for mrec in meta:
            ref = [int(t) if str(t).isdigit() else 5 for t in mrec["ref_tones"]]
            prod = [int(t) if str(t).isdigit() else 5 for t in mrec["prod_tones"]]
            y_true_full.extend(int(r != p) for r, p in zip(ref, prod))

        # HuBERT is 1:1 with metadata tokens, so it pairs against the baseline
        # directly. W2V2 is not (CTC drops tokens), so it is compared only on the
        # positions it actually decoded.
        r = mcnemar(y_true_full, y_base, yp_h, "Baseline", "HuBERT-Binary")
        out["mcnemar"].append(r)
        print(f"\n  {r['comparison']}: b={r['b']} c={r['c']} "
              f"test={r['test']} p={r['p_value']:.4e}")

        w2v2_mask, cur = [], 0
        for rec in w2v2_rec:
            n_ref, n_pred = len(rec["ref_tones"]), len(rec["pred_tones"])
            n = min(n_ref, n_pred)
            w2v2_mask.extend(range(cur, cur + n))
            cur += n_ref
        w2v2_mask = np.asarray(w2v2_mask, dtype=int)
        r = mcnemar(np.asarray(y_true_full)[w2v2_mask], y_base[w2v2_mask],
                    np.asarray(yp_w), "Baseline", "Wav2Vec2")
        r["note"] = ("restricted to the positions Wav2Vec2 actually decoded "
                     f"({len(w2v2_mask):,} of {n_ref_meta:,})")
        out["mcnemar"].append(r)
        print(f"  {r['comparison']}: b={r['b']} c={r['c']} "
              f"test={r['test']} p={r['p_value']:.4e}")
        print(f"     ({r['note']})")

    import sys as _sys, pathlib as _pl
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
    from provenance import write_results, input_fingerprint
    # Names alone do not pin a version — two files called predictions_w2v2_utt.json
    # from runs with opposite outcomes is precisely the 2026-08-14 failure. Hash
    # them and carry their stamps forward.
    # Every seed dump scored above is fingerprinted, not just seed 42 — an
    # aggregate whose inputs are unpinned is exactly the referent ambiguity this
    # whole script exists to remove.
    _inputs = [input_fingerprint(W2V2_UTT)]
    _inputs += [input_fingerprint(p) for p in discover_hubert_seed_files().values()]
    write_results(OUT_PATH, out, script=__file__,
                  inputs=_inputs,
                  checkpoint_note="no checkpoint loaded: scored from utterance-keyed "
                                  "prediction dumps. The checkpoint, seed, batch_size "
                                  "and group_by_length that produced them are under "
                                  "inputs[].upstream_provenance.",
                  seed_note="no seed of its own: scoring is deterministic. Per-input "
                            "seeds are under inputs[].upstream_provenance.",
                  sampler_note="no batch_size / group_by_length of its own: no inference "
                               "happens here. Alignment is utterance-keyed, which is what "
                               "makes this script safe regardless of the sampler the "
                               "inputs were decoded under.",
                  note="scored from utterance-keyed predictions; each input carries "
                       "its own _provenance recording checkpoint/batch/sampler")
    print(f"\n✅ {OUT_PATH}")


if __name__ == "__main__":
    main()
