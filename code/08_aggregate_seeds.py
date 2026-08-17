#!/usr/bin/env python3
"""
08_aggregate_seeds.py  —  Multi-seed aggregation (reviewer issue #3)
====================================================================
Reads the per-seed metrics written by the trainers (synthetic domain) and by
Step_3/07_evaluate_real_latic.py (real domain), computes mean +/- standard
deviation across seeds for every model and domain, prints a paste-ready table,
and saves `synthetic_dataset/results/multiseed/aggregate_summary.json`.

WHEN TO RUN
-----------
After you have, for each seed in {42, 123, 456}:
  python Step_2/01_train_baseline_model.py --seed <S>
  python Step_2/03_train_hubert.py        --seed <S>
  (optional) python Step_2/02_train_lora_w2v2.py --seed <S>
  python Step_3/07_evaluate_real_latic.py --seed <S>

Then:
  python 08_aggregate_seeds.py

Each input file is a small JSON with keys:
  model, domain ('synthetic'|'real'), seed, accuracy, macro_f1, error_f1,
  error_precision, error_recall
  [optional] variant  — the measurement condition (see below)
The aggregator is tolerant: it summarises whatever seed files exist, so a
single-seed model (e.g. an unstable Wav2Vec2) is reported as mean with std=0.

VARIANT PRECEDENCE
------------------
The same checkpoint can score differently under different measurement conditions,
so two files may describe one (domain, model, seed) and disagree. Averaging them
would report a measurement artifact as seed variance. Instead each record may
carry a `variant`; the highest-precedence one wins per seed and every loser is
listed under `_superseded` in the output and printed at the end of the run.

The live case is synthetic LoRA-HuBERT-Binary: `multiseed/hubert/*` holds `03`'s
in-loop metrics measured under `group_by_length=True` (padded `frame_lens`), and
`multiseed/hubert_batch1/*` holds the batch-1 utterance-keyed rescores written by
`Step_2/08_recompute_tables.py --emit-multiseed`. The latter supersede the former.
Records with no `variant` key are treated as the legacy condition, so behaviour is
unchanged until a superseding file appears beside them.
"""

import json
import statistics
from pathlib import Path
from collections import defaultdict

# ---- Locate the project root (dir containing 'synthetic_dataset') -----------
SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR
for _ in range(5):
    if (BASE_DIR / "synthetic_dataset").exists():
        break
    BASE_DIR = BASE_DIR.parent

MULTISEED_DIR = BASE_DIR / "synthetic_dataset" / "results" / "multiseed"
METRIC_KEYS = ["accuracy", "macro_f1", "error_f1", "error_precision", "error_recall"]

# ---- Variant precedence -----------------------------------------------------
# Two files can describe the same (domain, model, seed) and disagree, because the
# same checkpoint scores differently under different measurement conditions. The
# HuBERT case: `03`'s in-loop metric ran under `group_by_length=True`, and the
# model ships `return_attention_mask: false`, so `frame_lens` falls back to the
# PADDED batch length and syllable pooling reads trailing padding. The batch-1
# utterance-keyed rescore has no padding at all.
#
# Averaging both would blend two measurement conditions into one "seed variance".
# So a variant wins by precedence and the loser is REPORTED, never silently
# dropped — an aggregate that quietly discards half its inputs is worse than one
# that never had them.
DEFAULT_VARIANT = "legacy_group_by_length"
VARIANT_PRECEDENCE = {
    DEFAULT_VARIANT: 0,
    "batch1_utterance_keyed": 10,
}
VARIANT_RATIONALE = {
    "batch1_utterance_keyed":
        "batch_size=1 (no padding) + utterance-keyed alignment; supersedes the "
        "in-loop group_by_length=True metric, whose frame_lens read the padded "
        "batch length",
}

# Records set aside by variant precedence, for the printed report and the JSON.
SUPERSEDED: list = []


# Paths of the per-seed files that actually contributed, in read order. This
# aggregate is a glob over a directory, so WHICH files were present at run time is
# the one thing a reader cannot reconstruct later — a rerun after a new seed lands
# silently produces a different summary from the same command.
CONTRIBUTING_FILES: list = []


def collect():
    """Return {(domain, model): [record, ...]} from all per-seed JSON files."""
    groups = defaultdict(list)
    CONTRIBUTING_FILES.clear()
    if not MULTISEED_DIR.exists():
        return groups
    for fp in sorted(MULTISEED_DIR.rglob("*.json")):
        if fp.name == "aggregate_summary.json":
            continue
        try:
            with open(fp, encoding="utf-8") as f:
                rec = json.load(f)
        except Exception as e:
            print(f"⚠️  Skipping unreadable file {fp}: {e}")
            continue
        if not all(k in rec for k in ("model", "domain")):
            continue
        rec["_source_file"] = str(fp)
        groups[(rec["domain"], rec["model"])].append(rec)
        CONTRIBUTING_FILES.append(fp)
    return groups


def resolve_variants(records):
    """
    Keep one record per seed — the highest-precedence variant — and record the
    rest in SUPERSEDED with the reason.

    Records with no `variant` key predate the distinction and are treated as
    DEFAULT_VARIANT, so nothing that was already being aggregated changes
    behaviour until a superseding file actually appears next to it.
    """
    by_seed = defaultdict(list)
    for r in records:
        by_seed[r.get("seed")].append(r)

    kept = []
    for seed, recs in by_seed.items():
        recs = sorted(
            recs,
            key=lambda r: VARIANT_PRECEDENCE.get(r.get("variant", DEFAULT_VARIANT), 0),
            reverse=True,
        )
        winner = recs[0]
        kept.append(winner)
        win_variant = winner.get("variant", DEFAULT_VARIANT)
        for loser in recs[1:]:
            lose_variant = loser.get("variant", DEFAULT_VARIANT)
            if VARIANT_PRECEDENCE.get(lose_variant, 0) == VARIANT_PRECEDENCE.get(win_variant, 0):
                # Same precedence: this is a genuine duplicate, not a supersession.
                # Refuse to pick — averaging two same-rank measurements of one seed
                # would invent a spread that no experiment produced.
                print(f"⚠️  {loser.get('domain')}/{loser.get('model')} seed {seed}: "
                      f"two files at the SAME variant rank ('{lose_variant}'). "
                      f"Keeping {Path(winner['_source_file']).name}, ignoring "
                      f"{Path(loser['_source_file']).name}. Resolve this by hand — "
                      f"one of them should not be there.")
            SUPERSEDED.append({
                "domain": loser.get("domain"),
                "model": loser.get("model"),
                "seed": seed,
                "excluded_file": loser.get("_source_file"),
                "excluded_variant": lose_variant,
                "excluded_macro_f1": loser.get("macro_f1"),
                "superseded_by_file": winner.get("_source_file"),
                "superseded_by_variant": win_variant,
                "kept_macro_f1": winner.get("macro_f1"),
                "reason": VARIANT_RATIONALE.get(
                    win_variant, "higher variant precedence"),
            })
    return sorted(kept, key=lambda r: (r.get("seed") is None, r.get("seed")))


def summarise(records):
    """mean/std/n per metric across a list of per-seed records."""
    seeds = sorted({r.get("seed") for r in records if r.get("seed") is not None})
    variants = sorted({r.get("variant", DEFAULT_VARIANT) for r in records})
    out = {"n_seeds": len(records), "seeds": seeds, "variants": variants}
    if len(variants) > 1:
        # Precedence resolution is per-seed, so a mixed set here means different
        # seeds were measured under different conditions. The spread then mixes
        # measurement condition with seed variance and must not be read as ±seed.
        out["MIXED_VARIANTS"] = (
            "seeds in this row were measured under DIFFERENT conditions "
            f"({variants}); the std below is not a pure seed-variance estimate")
    for k in METRIC_KEYS:
        vals = [float(r[k]) for r in records if k in r and r[k] is not None]
        if not vals:
            continue
        mean = statistics.mean(vals)
        std = statistics.pstdev(vals) if len(vals) > 1 else 0.0
        out[k] = {"mean": round(mean, 4), "std": round(std, 4), "n": len(vals)}
    return out


def main():
    groups = collect()
    if not groups:
        print(f"❌ No per-seed metric files found under {MULTISEED_DIR}")
        print("   Train each model with --seed and run 07 with --seed first.")
        return

    summary = defaultdict(dict)
    for (domain, model), records in groups.items():
        summary[domain][model] = summarise(resolve_variants(records))

    # ---- Pretty print -------------------------------------------------------
    for domain in ("synthetic", "real"):
        if domain not in summary:
            continue
        print("\n" + "=" * 86)
        print(f"  {domain.upper()} DOMAIN  —  mean ± std across seeds")
        print("=" * 86)
        print(f"{'Model':<24}{'seeds':>6}{'Accuracy':>16}{'Macro-F1':>16}"
              f"{'Error-F1':>16}")
        for model, s in sorted(summary[domain].items()):
            def cell(k):
                if k not in s:
                    return f"{'—':>16}"
                return f"{s[k]['mean']:.3f}±{s[k]['std']:.3f}".rjust(16)
            mixed = "  ⚠️ MIXED" if "MIXED_VARIANTS" in s else ""
            print(f"{model:<24}{s['n_seeds']:>6}"
                  f"{cell('accuracy')}{cell('macro_f1')}{cell('error_f1')}{mixed}")
        # A mixed row's ± is part measurement condition, not seed variance. It must
        # not be readable off the console without the caveat attached.
        for model, s in sorted(summary[domain].items()):
            if "MIXED_VARIANTS" in s:
                print(f"\n  ⚠️  {model}: {s['MIXED_VARIANTS']}")
                print(f"      variants present: {s['variants']}")
                print(f"      DO NOT QUOTE this row's mean ± std as a seed-variance "
                      f"estimate until every seed is on one variant.")
        # error-class P/R line
        print("-" * 86)
        for model, s in sorted(summary[domain].items()):
            if "error_precision" in s and "error_recall" in s:
                print(f"  {model:<22} "
                      f"Error P = {s['error_precision']['mean']:.3f}±{s['error_precision']['std']:.3f}   "
                      f"Error R = {s['error_recall']['mean']:.3f}±{s['error_recall']['std']:.3f}")

    # ---- Report what precedence set aside ----------------------------------
    if SUPERSEDED:
        print("\n" + "=" * 86)
        print("  SUPERSEDED — excluded from the means above, by variant precedence")
        print("=" * 86)
        for s in SUPERSEDED:
            k, e = s.get("kept_macro_f1"), s.get("excluded_macro_f1")
            delta = f"{k - e:+.4f}" if (k is not None and e is not None) else "n/a"
            print(f"  {s['domain']}/{s['model']} seed {s['seed']}")
            print(f"    excluded : {Path(s['excluded_file']).name} "
                  f"[{s['excluded_variant']}] macro-F1 {e}")
            print(f"    kept     : {Path(s['superseded_by_file']).name} "
                  f"[{s['superseded_by_variant']}] macro-F1 {k}   (Δ {delta})")
            print(f"    reason   : {s['reason']}")
    summary["_superseded"] = SUPERSEDED

    out_path = MULTISEED_DIR / "aggregate_summary.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    import sys as _sys, pathlib as _pl
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[0]))
    from provenance import write_results, input_fingerprint
    # Each contributing file is hashed and its own stamp copied forward, so the
    # checkpoint / seed / batch_size / group_by_length behind every number in this
    # summary are reachable from this one file. "Each input carries its own
    # provenance" is only true if you can tell WHICH version of each input was read.
    write_results(out_path, summary, script=__file__,
                  inputs=[input_fingerprint(fp) for fp in CONTRIBUTING_FILES],
                  n_inputs=len(CONTRIBUTING_FILES),
                  checkpoint_note='no checkpoint loaded: this script only averages '
                                  'existing metrics files. The weights behind each '
                                  'number are under inputs[].upstream_provenance.',
                  seed_note='no single seed: this file aggregates ACROSS seeds. The '
                            'per-domain/model "seeds" lists above say which ones, and '
                            'inputs[] pins the exact files they came from.',
                  sampler_note='no batch_size / group_by_length of its own: this script '
                               'runs no model. They are per-input and may legitimately '
                               'DIFFER between the files averaged here — check '
                               'inputs[].upstream_provenance before reading any '
                               'mean±std as a like-for-like comparison.',
                  variant_note='where two files described the same (domain, model, seed), '
                               'variant precedence kept one and recorded the other under '
                               '`_superseded` — read it before quoting any mean±std, and '
                               'see `variants` / `MIXED_VARIANTS` on each row.',
                  n_superseded=len(SUPERSEDED) or None,
                  note='mean/std over per-seed metrics files; each carries its own _provenance')
    print("\n" + "=" * 86)
    print(f"✅ Aggregate summary saved: {out_path}")
    print("   → Send me this file and I'll insert mean ± std into Tables 1 & 3.")


if __name__ == "__main__":
    main()
