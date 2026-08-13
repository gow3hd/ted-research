"""
latic_split.py  —  Shared LATIC split for the label-efficiency experiment (Step_4)
==================================================================================
LATIC has only 4 speakers (0010, 0011, 0012, 0013). We therefore use a
LEAVE-ONE-SPEAKER-OUT design: one speaker is the held-out real TEST set, the
other three form the fine-tuning POOL. The data-efficiency curve is produced by
drawing an increasing number of fine-tune utterances from that pool.

Reuses Step_3/07_evaluate_real_latic.py's build_eval_set() so the item format,
audio location, and label derivation are identical to the zero-shot evaluation.

Each item dict: {audio, uid, n_syl_full, tonal_idx, ref_tones, prod_tones, y_true, spk}
"""
import re
import random
import importlib.util as ilu
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
_STEP3 = SCRIPT_DIR.parent / "Step_3" / "07_evaluate_real_latic.py"
_spec = ilu.spec_from_file_location("eval07", _STEP3)
ev = ilu.module_from_spec(_spec)
_spec.loader.exec_module(ev)   # gives us build_eval_set, extract_baseline_features, constants, paths


def load_items():
    """All real LATIC utterances, each tagged with its speaker id (from the audio path)."""
    items = ev.build_eval_set(verbose=False)
    for it in items:
        m = re.search(r"SPEAKER(\d+)", it["audio"], re.IGNORECASE)
        it["spk"] = m.group(1) if m else "unknown"
    return items


def speakers(items):
    return sorted({it["spk"] for it in items})


def make_split(items, test_spk, n_finetune, seed=42, val_frac=0.15):
    """
    Leave-one-speaker-out split.
      test_spk    : speaker id held out entirely for testing
      n_finetune  : number of real utterances to draw from the other 3 speakers
                    (0  -> synthetic-only / zero-shot: empty fine-tune set)
    Returns (finetune_items, val_items, test_items). A small val slice is carved
    from the fine-tune draw for early stopping.
    """
    rng = random.Random(seed)
    test = [it for it in items if it["spk"] == test_spk]
    pool = [it for it in items if it["spk"] != test_spk]
    rng.shuffle(pool)

    if n_finetune <= 0:
        return [], [], test

    n_finetune = min(n_finetune, len(pool))
    draw = pool[:n_finetune]
    n_val = max(1, int(round(val_frac * len(draw)))) if len(draw) > 6 else 0
    val = draw[:n_val]
    ft = draw[n_val:]
    return ft, val, test


if __name__ == "__main__":
    its = load_items()
    spk = speakers(its)
    n_tok = sum(len(x["y_true"]) for x in its)
    n_err = sum(sum(x["y_true"]) for x in its)
    print(f"LATIC: {len(its)} utterances | {n_tok:,} tone tokens | "
          f"TER={100.0*n_err/max(n_tok,1):.2f}% | speakers={spk}")
    for s in spk:
        sit = [x for x in its if x["spk"] == s]
        st = sum(len(x["y_true"]) for x in sit)
        se = sum(sum(x["y_true"]) for x in sit)
        print(f"  speaker {s}: {len(sit)} utt | {st:,} tokens | TER={100.0*se/max(st,1):.2f}%")
    # demo split
    ft, val, test = make_split(its, test_spk=spk[-1], n_finetune=200, seed=42)
    print(f"\nDemo split (test={spk[-1]}, n_finetune=200): "
          f"finetune={len(ft)} val={len(val)} test={len(test)}")
