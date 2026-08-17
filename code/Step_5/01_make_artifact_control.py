"""
STEP 5 / 01 — Build the artifact-balanced control corpora (C0, C1, C2).

Pre-registered in passport.yaml as experiment STEP5-artifact-control on 2026-08-13.
Interpretation of every outcome was fixed BEFORE this file was written. Do not
change the variant definitions without amending the pre-registration first.

WHAT THIS DOES
    Re-vocodes the EXISTING synthetic test audio in three ways and writes three
    parallel corpora plus their metadata. It does NOT synthesise new speech, so
    Piper is not required (the broken scripts/piper_zh-cn_model path is irrelevant).
    Labels are copied verbatim from test_metadata.json — re-vocoding changes the
    audio, never the tone that was intended or produced.

VARIANTS
    C0  null-delta WORLD round trip. wav2world -> synthesize with F0 untouched.
        Tone identity exactly preserved; adds WORLD reconstruction artifacts only.
    C1  matched-delta scaling on CORRECT syllables. Applies the injector's own
        operation (delta = 1 + 0.08 * tone-index difference) at the smallest step,
        |difference| = 1 -> delta in {0.92, 1.08}, to syllables whose tone is
        CORRECT. Error syllables are left untouched so their labels stay valid.
    C2  jitter cue. Random time-stretch in U(0.85, 1.00) — the perturbation that
        Limitation 3 says was applied only to error-bearing utterances.

DELIBERATE CHOICES
    * Peak normalisation is applied (the original pipeline peak-normalises), but
      NO new Gaussian noise is added — that would introduce a fresh confound.
    * Syllable spans use the same uniform frame division as the injector
      (frames_per_syl = len(f0) // total_syl, 01_generate_synthetic_audio.py:288).
      Mirroring the injector's approximation is required for C1 to reproduce the
      artifact it is testing; it is not an endorsement of that approximation.
    * All randomness is seeded (42) and the drawn C2 factors are persisted.

USAGE (from anywhere; paths resolve from __file__)
    python code/Step_5/01_make_artifact_control.py --variants c0 c1 c2
    python code/Step_5/01_make_artifact_control.py --variants c0 --limit 20   # smoke test
"""

import argparse
import json
import os
import random
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent.parent          # project root — see CLAUDE.md path invariant

SYN_DIR = BASE_DIR / "synthetic_dataset"
METADATA_DIR = SYN_DIR / "metadata"
TEST_METADATA = METADATA_DIR / "test_metadata.json"
AUDIO_ROOT = SYN_DIR / "audio"

SEED = 42
JITTER_MIN, JITTER_MAX = 0.85, 1.00          # mirrors 01_generate_synthetic_audio.py
DELTA_STEP = 0.08                            # mirrors the injector's 0.08 per tone index


def resolve_audio(rel):
    """Metadata stores Windows-style relative paths; resolve against project root."""
    p = Path(str(rel).replace("\\", "/"))
    return p if p.is_absolute() else (BASE_DIR / p)


def peak_normalise(x):
    return x / (np.max(np.abs(x)) + 1e-9)


def make_c0(x, sr, entry, rng):
    """Null-delta WORLD round trip: F0 untouched."""
    import pyworld as pw
    x = x.astype(np.float64)
    f0, spec, ap = pw.wav2world(x, sr)
    y = pw.synthesize(f0, spec, ap, sr)
    return peak_normalise(y), {}


def make_c1(x, sr, entry, rng):
    """Matched-delta F0 scaling applied ONLY to correct syllables."""
    import pyworld as pw
    x = x.astype(np.float64)
    f0, spec, ap = pw.wav2world(x, sr)

    ref = entry["ref_tones"]
    prod = entry["prod_tones"]
    total_syl = len(ref)
    if total_syl == 0:
        return peak_normalise(pw.synthesize(f0, spec, ap, sr)), {"n_scaled": 0}

    # Same uniform frame division the injector uses.
    frames_per_syl = len(f0) // total_syl if total_syl > 0 else len(f0)
    n_scaled = 0
    deltas = []
    for i in range(total_syl):
        if ref[i] != prod[i]:
            continue                                   # error syllable: leave alone
        step = rng.choice([-1, 1])                     # smallest tone-index step
        delta = 1.0 + (DELTA_STEP * step)              # 0.92 or 1.08
        a = i * frames_per_syl
        b = min((i + 1) * frames_per_syl, len(f0))
        if a >= len(f0):
            break
        voiced = f0[a:b] > 0
        f0[a:b][voiced] *= delta
        n_scaled += 1
        deltas.append(round(float(delta), 4))

    y = pw.synthesize(f0, spec, ap, sr)
    return peak_normalise(y), {"n_scaled": n_scaled, "deltas": deltas}


def make_c2(x, sr, entry, rng):
    """Jitter cue: random time-stretch in U(0.85, 1.00)."""
    import librosa
    rate = rng.uniform(JITTER_MIN, JITTER_MAX)
    y = librosa.effects.time_stretch(x.astype(np.float32), rate=rate)
    return peak_normalise(y.astype(np.float64)), {"jitter_rate": round(float(rate), 6)}


BUILDERS = {"c0": make_c0, "c1": make_c1, "c2": make_c2}


def build(variant, metadata, limit=None):
    out_audio = AUDIO_ROOT / f"control_{variant}"
    out_audio.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    np_rng = np.random.RandomState(SEED)

    class RNG:
        """Deterministic helper exposing both choice() and uniform()."""
        def choice(self, seq):
            return rng.choice(seq)
        def uniform(self, a, b):
            return rng.uniform(a, b)

    r = RNG()
    items = metadata if limit is None else metadata[:limit]
    new_md, params, missing, failed = [], {}, 0, 0

    try:
        from tqdm import tqdm
    except ImportError:
        def tqdm(x, **k):
            return x

    for entry in tqdm(items, desc=f"building {variant}"):
        src = resolve_audio(entry["audio_path"])
        if not src.exists():
            missing += 1
            continue
        try:
            x, sr = sf.read(str(src))
            if x.ndim > 1:
                x = x.mean(axis=1)
            y, meta = BUILDERS[variant](x, sr, entry, r)
            dst = out_audio / src.name
            sf.write(str(dst), y.astype(np.float32), sr)
        except Exception as exc:                       # noqa: BLE001
            failed += 1
            print(f"  ! {src.name}: {exc}", file=sys.stderr)
            continue

        e = dict(entry)
        e["audio_path"] = str(dst.relative_to(BASE_DIR)).replace("/", os.sep)
        e["control_variant"] = variant
        new_md.append(e)
        if meta:
            params[entry["id"]] = meta

    import sys as _sys, pathlib as _pl
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
    from provenance import write_results

    _sampler_note = ('signal processing only: a sequential per-utterance loop under '
                     'the seed above. No batching, no length grouping, so batch_size=1 '
                     'and group_by_length=False are structural, not tuned.')
    _ckpt_note = ('no checkpoint: this script synthesizes control audio (WORLD/DSP), it '
                  'loads no model. The weights appear downstream in '
                  '02_eval_artifact_control.py, which stamps them.')

    md_path = METADATA_DIR / f"control_{variant}_metadata.json"
    write_results(md_path, new_md, script=__file__, generation_seed=SEED, variant=variant,
                  n_utterances=len(new_md),
                  batch_size=1, group_by_length=False,
                  sampler_note=_sampler_note, checkpoint_note=_ckpt_note,
                  ensure_ascii=False)
    write_results(METADATA_DIR / f"control_{variant}_params.json",
                  {"seed": SEED, "variant": variant, "per_utterance": params},
                  script=__file__, generation_seed=SEED, variant=variant,
                  batch_size=1, group_by_length=False,
                  sampler_note=_sampler_note, checkpoint_note=_ckpt_note,
                  describes_audio=str(out_audio))

    print(f"  {variant}: wrote {len(new_md)} utterances -> {out_audio}")
    if missing:
        print(f"  {variant}: WARNING {missing} source files not found")
    if failed:
        print(f"  {variant}: WARNING {failed} utterances failed and were skipped")
    print(f"  {variant}: metadata -> {md_path}")
    return len(new_md)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", nargs="+", default=["c0", "c1", "c2"],
                    choices=["c0", "c1", "c2"])
    ap.add_argument("--limit", type=int, default=None,
                    help="process only the first N utterances (smoke test)")
    args = ap.parse_args()

    if not TEST_METADATA.exists():
        sys.exit(f"ERROR: {TEST_METADATA} not found. Check the CLAUDE.md path invariant: "
                 f"synthetic_dataset/ must sit at the project root.")

    with open(TEST_METADATA, encoding="utf-8") as f:
        metadata = json.load(f)

    # Sanity: labels must be parallel to syllable counts, or the FPR denominator is wrong.
    bad = [e["id"] for e in metadata
           if len(e["ref_tones"]) != len(e["prod_tones"])
           or len(e["ref_tones"]) != e["num_syllables"]]
    if bad:
        print(f"WARNING: {len(bad)} utterances have ref/prod/num_syllables length mismatch, "
              f"e.g. {bad[:5]}", file=sys.stderr)

    n_tok = sum(e["num_syllables"] for e in metadata)
    n_err = sum(e["num_errors"] for e in metadata)
    print(f"test split: {len(metadata)} utterances, {n_tok} tokens, "
          f"{n_err} error / {n_tok - n_err} correct  <-- control population\n")

    for v in args.variants:
        build(v, metadata, args.limit)

    print("\nDone. Next: python code/Step_5/02_eval_artifact_control.py")


if __name__ == "__main__":
    main()
