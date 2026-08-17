"""
STEP 5 / 02 — Evaluate the Step_2 checkpoints on the artifact-balanced controls.

Pre-registered in passport.yaml as STEP5-artifact-control on 2026-08-13. The
verdict thresholds below were fixed BEFORE any numbers were produced and are
applied automatically by this script so that no post-hoc adjustment is possible:

    ELEVATED   false-positive rate rises by >= 20.0 percentage points
    FLAT       change within +/- 5.0 percentage points
    EQUIVOCAL  anything in between  (reported as equivocal, never rounded)

PRIMARY OUTCOME
    False-positive rate on CORRECT tokens (y_true == 0), i.e. the share of
    tone-correct syllables the model flags as errors, measured on each control
    corpus and compared against the same models on the unmodified test audio.

READ THE ASYMMETRY BEFORE INTERPRETING C0
    A FLAT C0 does NOT clear the paper. A delta = 1.0 round trip carries WORLD's
    reconstruction artifacts but not the F0-scaling spectral smearing the
    manuscript blames, so a flat C0 leaves the central claim untested rather than
    refuted. C1 is the decisive variant. This script prints that warning with the
    result so it cannot be quietly dropped.

Inference is reused wholesale from code/Step_3/07_evaluate_real_latic.py
(eval_baseline / eval_ssl / eval_ssl_binary) so the control is scored by exactly
the same code path as the published numbers. Nothing in Step_3 is modified.

USAGE
    python code/Step_5/02_eval_artifact_control.py
    python code/Step_5/02_eval_artifact_control.py --variants c0 c1 --models baseline hubert_binary
    python code/Step_5/02_eval_artifact_control.py --limit 50        # smoke test
"""

import argparse
import importlib.util as ilu
import json
import sys
from pathlib import Path

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent.parent

SYN_DIR = BASE_DIR / "synthetic_dataset"
METADATA_DIR = SYN_DIR / "metadata"
OUT_DIR = SYN_DIR / "results" / "artifact_control"
OUT_DIR.mkdir(parents=True, exist_ok=True)

ELEVATED_PP = 20.0
FLAT_PP = 5.0


def load_step3():
    """Import Step_3 by path so its inference functions are reused verbatim."""
    path = SCRIPT_DIR.parent / "Step_3" / "07_evaluate_real_latic.py"
    if not path.exists():
        sys.exit(f"ERROR: {path} not found (Step_3 is the inference source).")
    spec = ilu.spec_from_file_location("step3_eval", path)
    mod = ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def resolve_audio(rel):
    p = Path(str(rel).replace("\\", "/"))
    return p if p.is_absolute() else (BASE_DIR / p)


def build_items(metadata, limit=None):
    """Shape synthetic metadata into the `items` contract Step_3's evaluators expect."""
    items = []
    for e in (metadata if limit is None else metadata[:limit]):
        ref = e["ref_tones"]
        prod = e["prod_tones"]
        n = min(len(ref), len(prod))
        ref, prod = ref[:n], prod[:n]
        audio = resolve_audio(e["audio_path"])
        if not audio.exists():
            continue
        items.append({
            "audio": str(audio),
            "ref_tones": ref,
            "y_true": [int(r != p) for r, p in zip(ref, prod)],
            "n_syl_full": n,
            "tonal_idx": list(range(n)),
        })
    return items


def fpr_on_correct(y_true, y_pred):
    """Share of tone-CORRECT tokens flagged as errors. The pre-registered outcome."""
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    mask = (y_true == 0)
    if mask.sum() == 0:
        return float("nan"), 0
    return float(y_pred[mask].mean()), int(mask.sum())


def verdict(delta_pp):
    if np.isnan(delta_pp):
        return "UNDEFINED"
    if delta_pp >= ELEVATED_PP:
        return "ELEVATED"
    if abs(delta_pp) <= FLAT_PP:
        return "FLAT"
    return "EQUIVOCAL"


def run_condition(s3, name, metadata_path, models, limit):
    with open(metadata_path, encoding="utf-8") as f:
        metadata = json.load(f)
    items = build_items(metadata, limit)
    if not items:
        sys.exit(f"ERROR: no resolvable audio for condition '{name}' ({metadata_path}). "
                 f"Run 01_make_artifact_control.py first.")
    print(f"\n=== condition: {name}  ({len(items)} utterances) ===")

    out = {}
    if "baseline" in models:
        print("  -> CNN-LSTM baseline")
        yt, yp = s3.eval_baseline(items)
        f, n = fpr_on_correct(yt, yp)
        out["Baseline (CNN-LSTM)"] = dict(s3.metrics(yt, yp), fpr_correct=f, n_correct=n)
    if "w2v2" in models:
        print("  -> LoRA-Wav2Vec2 (CTC)")
        yt, yp, cov = s3.eval_ssl(items, "w2v2")
        f, n = fpr_on_correct(yt, yp)
        out["LoRA-Wav2Vec2"] = dict(s3.metrics(yt, yp), fpr_correct=f, n_correct=n,
                                    decoded_coverage=cov)
    if "hubert_binary" in models:
        print("  -> LoRA-HuBERT-Binary")
        yt, yp, cov = s3.eval_ssl_binary(items)
        f, n = fpr_on_correct(yt, yp)
        out["LoRA-HuBERT-Binary"] = dict(s3.metrics(yt, yp), fpr_correct=f, n_correct=n,
                                         decoded_coverage=cov)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", nargs="+", default=["c0", "c1", "c2"],
                    choices=["c0", "c1", "c2"])
    ap.add_argument("--models", nargs="+",
                    default=["baseline", "w2v2", "hubert_binary"],
                    choices=["baseline", "w2v2", "hubert_binary"])
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()

    s3 = load_step3()
    results = {}

    # Baseline condition: the unmodified test audio. Everything is measured against this.
    results["original"] = run_condition(
        s3, "original", METADATA_DIR / "test_metadata.json", args.models, args.limit)

    for v in args.variants:
        md = METADATA_DIR / f"control_{v}_metadata.json"
        if not md.exists():
            print(f"  ! skipping {v}: {md} missing (run 01 first)", file=sys.stderr)
            continue
        results[v] = run_condition(s3, v, md, args.models, args.limit)

    # ---------------- pre-registered verdicts ----------------
    table, verdicts = [], {}
    for v in args.variants:
        if v not in results:
            continue
        for model, row in results[v].items():
            base = results["original"].get(model)
            if base is None:
                continue
            d = (row["fpr_correct"] - base["fpr_correct"]) * 100.0
            vd = verdict(d)
            verdicts[f"{v}/{model}"] = {"delta_pp": round(d, 2), "verdict": vd}
            table.append((v, model, base["fpr_correct"], row["fpr_correct"], d, vd))

    print("\n" + "=" * 92)
    print("ARTIFACT-BALANCED CONTROL — false-positive rate on tone-CORRECT tokens")
    print(f"pre-registered: ELEVATED >= {ELEVATED_PP}pp | FLAT within +/-{FLAT_PP}pp | "
          f"else EQUIVOCAL")
    print("=" * 92)
    print(f"{'variant':<9}{'model':<24}{'FPR orig':>10}{'FPR ctrl':>10}{'delta pp':>11}"
          f"   verdict")
    for v, model, b, c, d, vd in table:
        print(f"{v:<9}{model:<24}{b:>10.4f}{c:>10.4f}{d:>+11.2f}   {vd}")
    print("=" * 92)

    # ---- pre-registered cross-model aggregation: WEAKEST verdict is the headline ----
    RANK = {"FLAT": 0, "EQUIVOCAL": 1, "ELEVATED": 2, "UNDEFINED": -1}
    headline = {}
    for v in args.variants:
        vs = [x["verdict"] for k, x in verdicts.items() if k.startswith(f"{v}/")]
        vs = [x for x in vs if x != "UNDEFINED"]
        if vs:
            headline[v] = min(vs, key=lambda x: RANK[x])

    if headline:
        print("\nHEADLINE VERDICT PER VARIANT (pre-registered rule: WEAKEST model wins;")
        print("a single elevated model never establishes the mechanism):")
        for v, hv in headline.items():
            per = {k.split('/', 1)[1]: x["verdict"]
                   for k, x in verdicts.items() if k.startswith(f"{v}/")}
            print(f"   {v}: {hv}    (per-model: {per})")

    c0h = headline.get("c0")
    if c0h == "FLAT":
        print("\n!! PRE-REGISTERED WARNING — C0 is FLAT.")
        print("   This FAILS TO CONFIRM artifact sensitivity; it does NOT clear the paper.")
        print("   A delta=1.0 round trip lacks the F0-scaling smearing the manuscript")
        print("   blames, so the central claim is untested, not refuted. C1 is decisive.")
        print("   Do not report a flat C0 as evidence against artifact overfitting.")

    c1h = headline.get("c1")
    if c1h == "FLAT":
        print("\n!! PRE-REGISTERED WARNING — C1 is FLAT.")
        print("   This is a genuine negative for the paper's central mechanism.")
        print("   The revisions to sections 1.4, 6.5 and 8.3 recorded in passport.yaml")
        print("   under STEP5-artifact-control known_limitations are now MANDATORY.")
    elif c1h == "EQUIVOCAL":
        print("\n!! PRE-REGISTERED WARNING — C1 is EQUIVOCAL (5-20pp).")
        print("   Partial artifact sensitivity is shown; artifact overfitting is NOT")
        print("   established as the dominant mechanism. Mandatory wording:")
        print("     §1.4  delete 'direct evidence' AND 'mathematical and empirical")
        print("           evidence' (as in FLAT); restate the contribution bullet from")
        print("           'Identification of Artifact Overfitting' to a quantified")
        print("           partial claim naming the measured increase. Do NOT withdraw it.")
        print("     §6.5  'clear evidence' -> 'partial evidence that artifact sensitivity")
        print("           contributes'; report the pp increase inline; name a competing")
        print("           explanation (domain shift, or the C1 register-shift confound).")
        print("     §8.3  'strong evidence' -> 'partial support'; DELETE 'signal-")
        print("           processing inevitable' (no 5-20pp result supports a")
        print("           deterministic mechanism claim).")
        print("   Abstract/title: artifact framing neither rebuilt nor strengthened.")
        print("   Report the NUMBER, not an adjective. Thresholds are frozen.")

    if c1h == "ELEVATED" and any(
            x["verdict"] != "ELEVATED"
            for k, x in verdicts.items() if k.startswith("c1/")):
        print("\n!! NOTE — c1 headline is ELEVATED only under the weakest-model rule check;")
        print("   verify per-model rows above. Models disagreeing must all be reported.")

    payload = {"conditions": results, "verdicts": verdicts,
               "headline_per_variant": headline,
               "aggregation_rule": "weakest verdict across models is the headline claim",
               "thresholds_pp": {"elevated": ELEVATED_PP, "flat": FLAT_PP},
               "primary_outcome": "false-positive rate on tone-correct tokens"}
    out = OUT_DIR / "artifact_control_results.json"
    import sys as _sys, pathlib as _pl
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
    from provenance import write_results, checkpoint_fingerprint
    # Inference is Step_3's, verbatim (load_step3), so the weights are Step_3's
    # module-level constants — hashed here so this file stands on its own rather
    # than pointing at "whatever Step_3 happened to resolve".
    write_results(out, payload, script=__file__,
                  checkpoint=(s3.W2V2_CKPT if "w2v2" in args.models else None),
                  batch_size=1, group_by_length=False,
                  models_evaluated=args.models,
                  variants=args.variants,
                  limit=args.limit,
                  baseline_ckpt=(checkpoint_fingerprint(s3.BASELINE_CKPT)
                                 if "baseline" in args.models else None),
                  hubert_binary_ckpt=(checkpoint_fingerprint(s3.HUBERT_BINARY_CKPT)
                                      if "hubert_binary" in args.models else None),
                  sampler_note='Step_3 evaluators run one utterance at a time; no '
                               'padding, no length grouping.',
                  seed_note='no seed field: inference only. The seed that shaped these '
                            'conditions is in the control metadata written by '
                            '01_make_artifact_control.py — see the control_*_params.json '
                            'stamps for it.',
                  note='thresholds pre-registered before any control code existed')
    print(f"\nSaved: {out}")


if __name__ == "__main__":
    main()
