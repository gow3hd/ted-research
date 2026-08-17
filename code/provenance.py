"""
Provenance stamping for every results artifact in this project.

WHY THIS EXISTS
---------------
On 2026-08-14 four separate findings turned out to be comparisons of two
different conditions mistaken for one:

  * Step_3's `--seed 42` silently resolved W2V2 to a DIFFERENT checkpoint than
    the default, so a "regeneration" measured another model and appeared to
    refute a correct published number.
  * Two prediction files with the same nominal seed came from runs with opposite
    outcomes (10 full epochs vs an early-stopped degenerate run).
  * A HuBERT metric moved 0.7030 -> 0.5797 -> 0.7094 purely with batch size and
    sampler configuration, with no model change at all.
  * A checkpoint was called "incomplete" because weights were absent from a file,
    without establishing they had ever been trained.

Every one of those would have been caught in seconds if the results file had
recorded WHICH weights, WHICH seed, and WHICH sampler produced it. So: any script
that writes a results artifact stamps it.

WHAT GETS RECORDED
------------------
    script          filename that wrote the artifact
    git_commit      HEAD sha (+ `-dirty` when the tree has uncommitted changes)
    timestamp       local ISO-8601, seconds resolution
    checkpoint      {path, md5, hashed_file} for the weights actually loaded
    decode_seed     RNG seed in force during an inference/decode pass
    training_seed   the seed that produced the WEIGHTS (auto-derived from the
                    checkpoint path when the caller does not supply it)
    generation_seed the seed that produced a DATA corpus
    batch_size      eval/predict batch size
    group_by_length sampler configuration (the 2026-08-14 ordering defect)
    device          the compute device the numbers were produced on, auto-detected
                    (`cuda:N` + GPU name, or `cpu`) unless the caller overrides
    extra           any run-specific keys the caller passes

THE SEED FIELD IS SPLIT ON PURPOSE (2026-08-15)
-----------------------------------------------
There used to be one field, `seed`, and it meant different things in different
scripts. In `07_redecode_predictions.py` it was the decode-time RNG seed, so every
re-decode stamped `seed: 42` no matter which checkpoint it loaded — a stamp reading
`seed: 42` while holding the seed-123 weights. That is the same referent ambiguity
that produced five false findings on 2026-08-13/14, reintroduced by the very
mechanism built to prevent it.

So the name now states what the seed DID:
  * inference / scoring  -> `decode_seed`      (+ `training_seed`, usually derived)
  * training / fine-tune -> `training_seed`
  * corpus generation    -> `generation_seed`

`training_seed` is derived from the checkpoint path when not supplied, and always
carries `training_seed_source` saying HOW it was established — a value inferred
from a naming convention must not be readable as a measured fact. It is null,
with source `undetermined`, when the path does not settle it.

Passing the old `seed=` still works (a long run must not crash at write time) but
raises a RuntimeWarning and stamps `seed_field_migration` marking the value's
meaning as un-migrated. Readers must accept both shapes: pre-2026-08-15 artifacts
carry a bare `seed` and are NOT restamped.

DEVICE IS RECORDED (added 2026-08-15)
-------------------------------------
CPU and CUDA differ in the last decimal places, so a silent CPU fallback — after a
transient CUDA failure, say — produces numbers that match on every recorded
condition and differ by float noise. That is the same referent ambiguity the seed
and sampler fields exist to remove, and it was the ONE member of the 2026-08-14
failure family a stamp still could not distinguish. `device` is auto-detected at
write time; per the project rule, anything stamped `cpu` is diagnostic and must not
enter the manuscript, the passport, or `results/`.

Fields that genuinely do not apply to a script are OMITTED, never guessed. A
missing field means "not applicable here"; a wrong field would be worse than none.
Where a field is absent for a *reason a reader could not guess* — a script with no
seeded randomness at all, a mode that loads no checkpoint — say so with an explicit
`*_note` in `extra` rather than leaving silence that reads as an oversight.

Scripts that score or aggregate other results files load no weights. For those the
analogue of `checkpoint` is `input_fingerprint()`, which hashes the input AND copies
its upstream `_provenance` forward, so the chain stays checkable to its root.

USAGE
-----
    from provenance import write_results

    # inference / decode: the seed is RNG, the MODEL comes from the checkpoint
    write_results(out_path, results_dict,
                  script=__file__, checkpoint=ckpt_dir, decode_seed=args.seed,
                  batch_size=16, group_by_length=False)

    # training: the seed IS the model's identity
    write_results(out_path, results_dict,
                  script=__file__, checkpoint=ckpt_dir, training_seed=args.seed)

    # corpus generation: neither of the above
    write_results(out_path, metadata, script=__file__, generation_seed=GEN_SEED)

`device` needs no argument — it is detected and stamped automatically.

`results_dict` gains a `_provenance` key. When the payload is a LIST (prediction
dumps, which cannot carry a key), a sibling `<stem>.provenance.json` is written
instead, so those artifacts are stamped too.

Consumers that iterate a results dict must select model rows by SHAPE, not by
name — e.g. `{k: v for k, v in results.items() if isinstance(v, dict) and
"accuracy" in v}`. A name-prefix filter breaks the moment a new non-metric key
appears (this bit Step_3 on 2026-08-14).
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import warnings
from datetime import datetime
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent

# Checkpoint payloads in the order we prefer to fingerprint them.
_CKPT_CANDIDATES = (
    "adapter_model.safetensors",
    "model.safetensors",
    "pytorch_model.bin",
    "best_model.pt",
)

_git_cache: str | None = None


def detect_device() -> str:
    """
    Best-effort description of the compute device in force.

    Reports the ACTIVE device, not merely whether CUDA exists: a box with a GPU
    that fell back to CPU must not stamp `cuda`. If torch is absent (the WSL
    audit venv has no torch in some configurations) the answer is unknown rather
    than assumed — a wrong device is worse than a missing one.
    """
    try:
        import torch
    except Exception:
        return "unknown: torch not importable"
    try:
        if torch.cuda.is_available() and torch.cuda.device_count() > 0:
            i = torch.cuda.current_device()
            return f"cuda:{i} ({torch.cuda.get_device_name(i)})"
        return "cpu"
    except Exception as e:
        return f"unknown: {type(e).__name__}"



def git_commit() -> str:
    """HEAD sha, suffixed `-dirty` when the working tree has modifications."""
    global _git_cache
    if _git_cache is not None:
        return _git_cache
    try:
        sha = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=_REPO_ROOT,
            capture_output=True, text=True, timeout=10,
        ).stdout.strip()
        if not sha:
            _git_cache = "unavailable"
            return _git_cache
        dirty = subprocess.run(
            ["git", "status", "--porcelain"], cwd=_REPO_ROOT,
            capture_output=True, text=True, timeout=20,
        ).stdout.strip()
        _git_cache = f"{sha}-dirty" if dirty else sha
    except Exception:
        _git_cache = "unavailable"
    return _git_cache


def file_md5(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def checkpoint_fingerprint(ckpt) -> dict | None:
    """
    Fingerprint the weights actually loaded.

    Accepts a file or a directory. For a directory the first matching payload in
    _CKPT_CANDIDATES is hashed and named in `hashed_file`, so it is always clear
    WHAT was hashed rather than just that something was.
    """
    if ckpt is None:
        return None
    p = Path(ckpt)
    if not p.exists():
        return {"path": str(p), "md5": None, "hashed_file": None,
                "note": "path did not exist at write time"}
    if p.is_dir():
        for name in _CKPT_CANDIDATES:
            cand = p / name
            if cand.exists():
                return {"path": str(p), "md5": file_md5(cand), "hashed_file": name}
        return {"path": str(p), "md5": None, "hashed_file": None,
                "note": "no recognised weight file in directory"}
    return {"path": str(p), "md5": file_md5(p), "hashed_file": p.name}


# Checkpoint stems that follow the project's `_seed{S}` convention, where an
# UNSUFFIXED name means seed 42. Listed explicitly: inferring "42" from any
# arbitrary unsuffixed path would manufacture a fact from a filename.
_SEED42_DEFAULT_STEMS = (
    "lora_hubert_binary", "lora_hubert_5class", "lora_unfrozen",
    "best_model", "baseline_sequence_tagger",
)


def training_seed_from_checkpoint(ckpt) -> tuple:
    """
    Derive the seed that produced a checkpoint from its path.

    Returns `(seed_or_None, source)`. The source is always reported, because these
    three cases carry very different confidence and must not be flattened:

      "checkpoint_path_suffix"              explicit `_seed{S}` — reliable
      "project_convention_unsuffixed_is_42" INFERRED from the naming convention
      "undetermined"                        path does not settle it -> None

    The middle case is a real inference, not a fact. `lora_unfrozen` (May 9, 10
    epochs) and `lora_unfrozen_seed42` (Jun 14, degenerate) are two different
    artifacts both nominally seed 42, so an unsuffixed path narrows the referent
    but does not pin it. Callers who know the seed should pass it explicitly.
    """
    if ckpt is None:
        return None, "undetermined"
    # Split on BOTH separators rather than using Path.parts: stamps written on the
    # Windows compute box store backslash paths, and those are a single opaque
    # component to a POSIX Path, so the convention check below would silently miss
    # when the same stamp is read under WSL. Failing to `undetermined` would be
    # safe but needlessly lossy.
    parts = [seg for seg in re.split(r"[\\/]+", str(ckpt)) if seg]
    tail = parts[-4:]
    # Weights usually sit in `<run_dir>/final_best` or `<run_dir>/checkpoint-NNNN`,
    # so the seed lives on an ancestor, not the leaf. Explicit suffix wins.
    for part in reversed(tail):
        m = re.search(r"_seed(\d+)", part)
        if m:
            return int(m.group(1)), "checkpoint_path_suffix"
    for part in reversed(tail):
        stem = part[:-3] if part.endswith(".pt") else part
        if stem in _SEED42_DEFAULT_STEMS:
            return 42, "project_convention_unsuffixed_is_42"
    return None, "undetermined"


def input_fingerprint(path) -> dict | None:
    """
    Fingerprint an *input results file* — the analogue of `checkpoint` for scripts
    that score or aggregate somebody else's output instead of loading weights.

    Scorers (Step_2/05, Step_2/08) and aggregators (08_aggregate_seeds,
    Step_4/04) never touch a checkpoint, so a bare `note` saying "each input
    carries its own provenance" is unfalsifiable — it does not pin WHICH version
    of that input was read. Hashing the input, and copying forward the upstream
    `_provenance` block, makes the chain checkable end to end.

    Prediction dumps are lists and carry their stamp in a sibling
    `<stem>.provenance.json` (see `write_results`), so both locations are tried.
    """
    if path is None:
        return None
    p = Path(path)
    if not p.exists():
        return {"path": str(p), "md5": None,
                "note": "path did not exist at read time"}
    fp: dict = {"path": str(p), "md5": file_md5(p)}

    upstream = None
    try:
        with open(p, encoding="utf-8") as f:
            payload = json.load(f)
        if isinstance(payload, dict):
            upstream = payload.get("_provenance")
    except Exception:
        pass
    if upstream is None:
        side = p.with_suffix("")
        side = side.with_name(side.name + ".provenance.json")
        if side.exists():
            try:
                with open(side, encoding="utf-8") as f:
                    upstream = json.load(f)
            except Exception:
                pass
    if upstream is not None:
        fp["upstream_provenance"] = upstream
    return fp


def provenance_block(script=None, checkpoint=None, seed=None, batch_size=None,
                     group_by_length=None, decode_seed=None, training_seed=None,
                     generation_seed=None, device=None, **extra) -> dict:
    """
    Build the stamp. Only fields that were actually supplied are included —
    `None` means "not applicable to this script", so it is dropped rather than
    recorded as a null that a reader might mistake for a measured value.

    `seed=` is the deprecated ambiguous field; see the module docstring.
    """
    block: dict = {
        "script": Path(script).name if script else None,
        "git_commit": git_commit(),
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }
    ckpt = checkpoint_fingerprint(checkpoint)
    if ckpt is not None:
        block["checkpoint"] = ckpt

    if seed is not None:
        # Do not crash a finished run over a stamp field — but do not let the
        # ambiguous value pass as if its meaning were established either.
        warnings.warn(
            f"provenance: `seed=` is deprecated and ambiguous "
            f"({Path(script).name if script else 'caller'}). Pass decode_seed=, "
            f"training_seed= or generation_seed= instead.",
            RuntimeWarning, stacklevel=3,
        )
        if decode_seed is None:
            decode_seed = seed
        block["seed_field_migration"] = (
            "this artifact's writer passed the deprecated `seed=`; the value is "
            "recorded as decode_seed but its intended meaning was NOT declared by "
            "the call site. Do not read it as a training seed."
        )

    if decode_seed is not None:
        block["decode_seed"] = decode_seed
    if generation_seed is not None:
        block["generation_seed"] = generation_seed

    # Derive the training seed from the checkpoint when the caller did not say.
    # A caller-supplied value always wins: it is a declaration, not a guess.
    if training_seed is not None:
        block["training_seed"] = training_seed
        block["training_seed_source"] = "caller"
    elif checkpoint is not None:
        derived, source = training_seed_from_checkpoint(checkpoint)
        block["training_seed"] = derived          # may be null — deliberately kept
        block["training_seed_source"] = source    # so "unknown" is visible, not absent

    # Auto-detected unless the caller states it. Always present: "which device" is
    # never "not applicable" for a script that writes numbers.
    block["device"] = device if device is not None else detect_device()

    if batch_size is not None:
        block["batch_size"] = batch_size
    if group_by_length is not None:
        block["group_by_length"] = group_by_length
    # Same rule inside `extra`: a caller passing `note=... if cond else None` means
    # "not applicable", so drop it rather than emit a null a reader could mistake
    # for a measured value.
    extra = {k: v for k, v in extra.items() if v is not None}
    if extra:
        block["extra"] = extra
    # `training_seed` is the one field kept even when null. Everywhere else a
    # missing key means "not applicable"; here an explicit null paired with
    # `training_seed_source: undetermined` means "we looked and could not tell",
    # which is a different statement and the more useful one.
    return {k: v for k, v in block.items()
            if v is not None or k == "training_seed"}


def write_results(path, payload, *, indent=2, ensure_ascii=True, **prov):
    """
    Write `payload` to `path` with a provenance stamp.

    dict payload  -> gains a `_provenance` key in place.
    other payload -> written unchanged; the stamp goes to a sibling
                     `<stem>.provenance.json` (prediction dumps are lists and
                     cannot carry a key, but still need provenance).

    Returns the path written.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    block = provenance_block(**prov)

    if isinstance(payload, dict):
        payload = {**payload, "_provenance": block}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=indent, ensure_ascii=ensure_ascii)
    else:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=ensure_ascii)
        side = path.with_suffix("")
        side = side.with_name(side.name + ".provenance.json")
        with open(side, "w") as f:
            json.dump({**block, "describes": path.name}, f, indent=indent)
    return path
