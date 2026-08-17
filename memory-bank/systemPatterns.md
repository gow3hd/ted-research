# System Patterns

## Pipeline (4 steps, run in order)

```
Step_1 (data)          Step_2 (train/eval, synthetic)   Step_3 (sim-to-real)      Step_4 (label efficiency)
00 confusion matrix →  01 baseline CNN-LSTM          →  07 eval on real LATIC  →  01 ft_baseline (LOSO)
01 synth audio gen     02 LoRA Wav2Vec2 (CTC)                                     02 ft_hubert
02 validate dist       03 HuBERT (binary, NOT CTC)                                03 calibrate_floor
03 baseline features   04 eval baseline balanced                                  04 aggregate_efficiency
                       05 eval tonal error detection                              latic_split.py (shared LOSO)
                       06 statistical significance
Root: 08_aggregate_seeds.py, make_hubert_seed42_metrics.py (multi-seed aggregation)
```

## Path conventions
- Every script computes `BASE_DIR = SCRIPT_DIR.parent.parent` (project root) and expects `LATIC/` and `synthetic_dataset/` at root. `synthetic_dataset/` is **generated, not committed**.
- Outputs: `synthetic_dataset/{audio,metadata,features,models,results,validation_plots}/`.
- Checkpoints: `models/baseline_sequence_tagger/best_model.pt`, `models/lora_unfrozen/final_best` (W2V2 PEFT), `models/lora_hubert_binary/final_best`; a legacy `models/lora_hubert_5class/final_best` (CTC version) is still referenced in Step_3 config.
- Multi-seed: non-42 seeds get `_seed{S}` suffixes on output dirs/files; seed 42 is the unsuffixed default.

## Code-reuse pattern (fragile — respect it)
Step_4 does **not** duplicate logic; it dynamically imports other steps via `importlib.util.spec_from_file_location`:
- `latic_split.py` imports `Step_3/07_evaluate_real_latic.py` (as `ev`) for `build_eval_set()`, feature extraction, constants.
- `01_ft_baseline.py` imports `Step_2/01_train_baseline_model.py` (as `B`) for the model class.
Consequence: renaming/moving Step_2 or Step_3 files, or changing their module-level constants/side effects, silently breaks Step_4. Step_4 must be run from `scripts/Step_4/` so `import latic_split` resolves.

## Data generation (Step_1/01)
- Piper TTS via python `piper` package + onnxruntime (optional CUDA); pyworld (WORLD) for F0 manipulation; scipy resample for time-stretch.
- Seeds fixed at module import: `random.seed(42); np.random.seed(42)`.
- 5 variations per LATIC sentence; per-syllable Bernoulli(0.30) error candidacy → sample produced tone from confusion-matrix row → if different, pitch-shift that syllable (~8%/register step).
- Virtual speakers: Huayan_Orig (0 st, ×1.0), Virtual_Male (−4.5 st, ×0.9), Virtual_High (+2.5 st, ×1.05); plus additive Gaussian noise (NOISE_LEVEL=0.002) and jitter (0.85–1.0).
- Split 70/15/15 **at sentence level** (all variations of a sentence stay in one split) — this is the anti-leakage invariant; preserve it in any resplit.

## Model paradigms (deliberately asymmetric)
| | Baseline | Wav2Vec2-LoRA | HuBERT (current) |
|---|---|---|---|
| Input | 252-dim/syllable pooled features @22.05 kHz | raw audio @16 kHz | raw audio @16 kHz |
| Head | BiLSTM → per-syllable binary | CTC over 5-tone vocab, greedy decode → positional align → binary | per-syllable mean-pool → binary linear head |
| Loss | weighted CE (inverse class freq) | CTC | weighted CE (mirrors baseline) |

- Feature vector: 42 raw dims/frame = (13 MFCC + 1 F0) × (static+Δ+ΔΔ); segmental pooling = mean+std over initial/medial/final thirds → 42×6 = 252. F0 via `librosa.piptrack` (fmin 80, fmax 400).
- CTC vocab (`Step_2/vocab_5class/vocab.json`): tones "1"–"5" plus pad/s//s/unk/|.
- SSL binary decision (CTC models): decoded tone ≠ reference tone at position i ⇒ error. Blank collapse ⇒ missing tokens (HuBERT-CTC decoded only 28.5% of test tokens — footnote in paper Table 1; W2V2 99.8% on real LATIC, HuBERT-CTC 70.5%).

## Evaluation invariants
- Ground truth everywhere: reference = Original_Notations, produced = Testing_Notations; error ⟺ produced ≠ reference, per tone-bearing syllable. Non-tonal positions use ignore_index −100.
- Step_3 deliberately fits the baseline scaler on the **synthetic train split** even when testing on real audio (that is the sim-to-real question). Don't "fix" this.
- Metrics: Accuracy, Macro-F1, Error-F1, error precision/recall. Majority-class null on real LATIC ≈ 0.48 Macro-F1 (the bar Step_4 must clear).
- LATIC audio: 9-digit uid = session + 4-digit speaker + 4-digit sentence; audio in `LATIC/WAVA/SPEAKER00{10..13}/`; `--inspect` flag and `AUDIO_PATTERNS` handle layout drift.

## Step_4 experimental design (LOSO)
4 speakers → leave-one-out; fine-tune pool = other 3. Conditions: `synthetic_only` (zero-shot reference), `finetune` (synthetic-pretrained + N real), `scratch` (N real only, isolates pretraining value). N ∈ {100, 200, 400, 800} (HuBERT reduced grid {200, 800}), seeds {42, 123}. Success = finetune curve above both references in low-N regime and above the ~0.48 null.

## Provenance stamping — MANDATORY for every results artifact (2026-08-14)

**Rule: any script that writes a results artifact stamps it. No exceptions.**

Shared helper: **`code/provenance.py`**. Do not reimplement it per script — a second
variant of a shared routine is what caused the Step_3 loader crash on 2026-08-14.

```python
import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))   # parents[0] for code/*.py
from provenance import write_results

# inference / decode — the seed is RNG; the MODEL is the checkpoint
write_results(out_path, results_dict, script=__file__,
              checkpoint=ckpt_dir, decode_seed=seed, batch_size=bs, group_by_length=gbl)

# training — the seed IS the model's identity
write_results(out_path, results_dict, script=__file__,
              checkpoint=ckpt_dir, training_seed=seed)

# corpus generation
write_results(out_path, metadata, script=__file__, generation_seed=GEN_SEED)
```

Recorded: `script`, `git_commit` (+`-dirty`), `timestamp`, `checkpoint`
(`{path, md5, hashed_file}`), **`decode_seed` / `training_seed` (+`training_seed_source`) /
`generation_seed`**, `batch_size`, `group_by_length`, plus any
run-specific kwargs under `extra`. **The single ambiguous `seed` field was retired 2026-08-15** —
it meant the decode RNG in inference scripts and the model identity in trainers, so a re-decode
stamped `seed: 42` while holding seed-123 weights. Passing `seed=` still writes but warns and
marks the value's meaning undeclared. Pre-2026-08-15 artifacts keep a bare `seed` forever, so
readers must accept both shapes. **Fields that do not apply are OMITTED, never guessed** —
a missing field means "not applicable"; a wrong one is worse than none.

- **dict payload** → gains a `_provenance` key in place.
- **list payload** (prediction dumps, metadata) → written unchanged, stamp goes to a sibling
  `<stem>.provenance.json`.
- Pass `ensure_ascii=False` for anything containing Chinese text (corpus metadata).

**Why:** four findings on 2026-08-14 turned out to be two different conditions mistaken for one
— a seed flag silently swapping a checkpoint, two same-seed runs with opposite outcomes, a metric
that moved 0.7030/0.5797/0.7094 on batch size alone, and weights called "lost" that were never
trained. Every one would have been caught instantly from a stamped results file.

### Two consumer rules that follow

1. **Select model rows by SHAPE, not by name.**
   `{k: v for k, v in results.items() if isinstance(v, dict) and "accuracy" in v}`.
   A name-prefix filter breaks the moment a new non-metric key appears — this broke Step_3 at
   line 621 the same day `_provenance` was added.
2. **Accept both file shapes when reading prediction files.** Stamped ones are
   `{"records": [...], "_provenance": {...}}`; pre-2026-08-14 ones are a bare list. See
   `08_recompute_tables.py::load_utt`.

### Coverage (re-verified 2026-08-14, later session)
**28 `write_results` sites**, static AST audit, **0 unexplained gaps**: `code/Step_1..Step_5`,
`code/08_aggregate_seeds.py`, `code/make_hubert_seed42_metrics.py`, and
`code/script_X/02_Generate_Eval_Label.py` (the three ground-truth label files — added this
session; they were on raw `json.dump`). The only remaining raw `json.dump` calls are the static
`vocab.json` writes in `Step_2/02` and `Step_2/07` — configuration, not results.
`Step_1/02`, `Step_1/03`, and `Step_2/06` write no JSON at all (`06` prints to console only).

Every site carries checkpoint (path + md5), seed, batch_size and group_by_length, **or** an
explicit `checkpoint_note` / `seed_note` / `sampler_note` saying why the field does not apply.
Silence is not allowed: "no seed" and "seed forgotten" must not look alike.

### `input_fingerprint()` — the checkpoint analogue for scorers and aggregators

Scripts that score or aggregate other results files load no weights, so `checkpoint` is
meaningless for them. `provenance.input_fingerprint(path)` hashes the input **and copies its
upstream `_provenance` forward** as `upstream_provenance`, so the chain stays checkable to its
root. Used by `Step_2/05`, `Step_2/08`, `08_aggregate_seeds`, `Step_4/04`,
`make_hubert_seed42_metrics`, `script_X/02`.

Rationale: a bare `note='each input carries its own provenance'` is unfalsifiable — it does not
pin *which version* of the input was read. Two prediction files with the same name from runs with
opposite outcomes is exactly the 2026-08-14 failure.

Aggregators that glob a directory (`08_aggregate_seeds`, `Step_4/04`) also record
`CONTRIBUTING_FILES` → `inputs[]` + `n_inputs`, because "which files were present at run time" is
the one thing the output cannot otherwise reveal.

### Variant precedence — when two files describe the same (domain, model, seed)

Added 2026-08-15 to `08_aggregate_seeds.py`. The same checkpoint can score differently under
different MEASUREMENT conditions, so two legitimate files can disagree about one seed. Averaging
them reports a measurement artifact as seed variance.

- Records may carry `variant`; `VARIANT_PRECEDENCE` ranks them
  (`legacy_group_by_length` 0 < `batch1_utterance_keyed` 10). Highest rank wins **per seed**.
- Every loser goes to `_superseded[]` in the output JSON **and prints at end of run** with both
  macro-F1 values and the Δ. An aggregate that silently discards half its inputs is worse than
  one that never had them.
- Records with no `variant` are treated as legacy, so nothing changes until a superseding file
  lands beside them.
- Two files at the SAME rank for one seed = genuine duplicate: the script refuses to choose,
  warns, and keeps the first. Averaging same-rank duplicates would invent a spread.
- Rows whose seeds are not all on one variant get `MIXED_VARIANTS` in the JSON **and a
  `⚠️ MIXED` marker plus a DO-NOT-QUOTE line in the console table**. The JSON-only version of
  this warning was added first and was insufficient — the printed table is what gets read.

Consumer-side twin in `08_recompute_tables.py`: before averaging seeds it checks each input's
stamp for `batch_size == 1` and `group_by_length == False` and classifies as
`VERIFIED` / `UNSTAMPED` / `NOT_COMPARABLE`. It emits **two** aggregates — a VERIFIED one and a
PROVISIONAL one that includes unstamped seeds — as separate named keys, so the substitution of
one for the other cannot happen by accident. Only VERIFIED seeds are emitted as superseding files.

**`seed` in a re-decode stamp is the decode-time RNG seed, NOT the model's training seed.** Every
`07` re-decode records `seed: 42` regardless of which checkpoint it loaded. Model identity comes
from `checkpoint.path` / `checkpoint.md5` only. `08` records both and says so in `seed_note`.

### CRITICAL: instrumenting a script does not stamp existing files
A results JSON gains `_provenance` only when the script is **re-run**. As of 2026-08-14,
**263 of 265 on-disk artifacts are unstamped** despite 100% script coverage. Never read
"the scripts are stamped" as "the results are stamped." See `techContext.md`.

### Two batch-size traps found while stamping (2026-08-14)
1. **`Step_2/01` and `Step_2/04` (CNN-LSTM):** `collate_fn_pad` zero-pads to the longest item in
   the batch and the LSTM is `bidirectional=True` with **no length mask**, so the backward pass
   enters real timesteps from padding. `BATCH_SIZE` is part of the result, not a speed knob.
   Both stamps now record `batch_size=16` + `shuffle=False` with this warning inline. Behaviour
   deliberately NOT changed — that would move published numbers.
2. **`Step_1/01`'s checkpoint is the Piper voice.** The corpus is a function of
   `zh_CN-huayan-medium.onnx`, so it is fingerprinted on the metadata stamps like any weights.
   Takes effect only on regeneration, still blocked by the known-broken `scripts/piper_zh-cn_model`
   path at `01:65`.


## Editing the manuscript .docx (added 2026-08-15, R0)

**Tool: `scratchpad/docx_edit.py`.** Word fragments a single sentence across several `<w:t>` runs
(spellcheck, formatting), so:
- a naive string replace on `word/document.xml` **silently misses** any target that straddles a
  run boundary — it does not error, it just does nothing;
- rebuilding a paragraph from its plain text **destroys inline formatting** (italics, subscripts,
  citation fields).

The working approach: build a char-index map from the paragraph's concatenated visible text back
to `(run, offset)`, locate the target span, write the replacement into the FIRST affected run and
blank the remainder of the span. Every unaffected run stays byte-identical.

**Character traps in this manuscript — build anchors from the LIVE text, never by typing them:**
- ` ` U+202F NARROW NO-BREAK SPACE around `=` in `(P = 55.8%, R = 64.6%)` — this is what made an
  otherwise-correct anchor fail;
- curly quotes `’ “ ”`, en-dash `–`, em-dash `—`, and `→` `±` `χ²` `π` throughout;
- some formulas are EMPTY in the text layer (e.g. "Fundamental Frequency ()" in §8.1, and "()" in
  §8.3's McNemar sentence) — the symbol lives in an OMML object, not a `<w:t>`.

**Build anchors with whitespace normalisation.** The reliable pattern is
`r"\s+".join(re.escape(tok) for tok in literal.split())` — it survives U+202F, NBSP and any
line-wrap variant. Typing a literal space cost three failed passes on the McNemar paragraphs
alone. Note `para_text()` UNESCAPES entities, so match `<`, not `&lt;`.

**Verify after every batch:** zip validity, `document.xml` well-formedness via `minidom.parseString`,
and **paragraph count unchanged** (v4.3 417 `<w:p>`; v4.4 was 414 through R3, **416 after the roadmap sentence and the provisional-title marker**). A changed paragraph count means the edit
broke structure. Also re-grep for the retired strings rather than trusting the edit report.

### Never trust a previously-written site list — re-grep
The R0 S12 list said "nine sites"; a fresh grep found a **tenth** ([251]) that asserted the claim
in full. Site inventories go stale the moment anything is rewritten.

### `--no-baseline` clobbers the McNemar block (open defect)
`08_recompute_tables.py --no-baseline` writes `out["mcnemar"] = []` and then saves, so a
diagnostic run silently **destroys** previously computed McNemar statistics in
`recomputed_tables.json`. This happened 2026-08-15; the p-values survived only because they were
in `activeContext.md`. **Fix: write a `mcnemar_skipped: true` marker and preserve any existing
block instead of overwriting with `[]`.** **DONE 2026-08-15** — it now records `mcnemar_skipped` with a reason.

### docx editing — three invariants learned 2026-08-16

**1. `python-docx` `paragraph.runs` DOES NOT include text inside `<w:hyperlink>`.** `paragraph.text`
does, so the two silently disagree. A cross-run find/replace built from `.runs` will fail to match
any string spanning a hyperlink — in v4.4 that is "Table 1" in §4.1, whose numeral is the target of
the document's one live internal link (`w:anchor="tab%3Amain_results"`). Either iterate `.//w:t`
(which includes hyperlink-nested runs) or edit the runs on each side of the link. Never rewrite the
link's own text.

**2. Make edit scripts FAIL CLOSED.** Assert every replacement landed and `save()` only at the end.
Two scripts aborted mid-run this session (an unmatched anchor, and a NULL-byte placeholder that lxml
rejects — XML forbids control characters, so use a text sentinel like `ZQX1ZQX`, not `\x00`). In
both cases the docx on disk was untouched and the run was simply repeated. A script that saves
incrementally would have left a half-renumbered manuscript.

**3. Figure numbers and PNG filenames are ONE invariant, not two.** When figures are renumbered in
the docx, `figures/*.png` and the `savefig` paths in `regenerate_figures_v2.py` must move in the same
commit, renaming in DESCENDING order so nothing clobbers. Current mapping after the 2026-08-16
renumber: Fig 2 = `fig2_pipeline_v2.png`, Fig 4 = `fig4_architecture_v2.png`, Fig 5 =
`fig5_performance_v2.png`, Fig 6 = `fig6_confusion_v2.png`. Figures 1, 3 and 7 have no generator in
that script.
