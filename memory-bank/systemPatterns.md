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
                       07 redecode predictions (utterance-keyed)
                       08 recompute tables (Table 1/2 + McNemar)
                       09 dump baseline predictions  (NEW 2026-08-18)
                       10 select case studies        (NEW 2026-08-18)
Step_5: artifact-balanced control (C0/C1/C2) -> results/artifact_control/
Root: 08_aggregate_seeds.py, make_hubert_seed42_metrics.py (multi-seed aggregation)
```
`09` and `10` exist because Section 5's case studies were found on 2026-08-18 to describe utterances
absent from the test set. `09` persists the Baseline's per-token predictions (they were previously
regenerated in-loop by `06` and discarded, so no Baseline token claim was checkable); `10` applies
the deterministic selection rule and prints the chosen ids. Run `09` at BOTH `--batch 1` and
`--batch 32` — agreement between them is what makes an individual token quotable.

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

**4. Appending a reference entry: CLONE the last one, never build a paragraph from scratch.**
Added 2026-08-17 when reference [32] was added. `copy.deepcopy(last._p)` + `last._p.addnext(new)`
inherits the exact `Body Char` style, spacing and numbering format; constructing a fresh paragraph
loses them silently and the entry renders differently from its 31 neighbours. After cloning, blank
every run but the first and write the full entry text into `runs[0]` — the source paragraph's run
split belongs to ITS text, not the new one. Assert the anchor still starts with the expected
`[31]` before addnext: reference indices move whenever the list changes.

**Reference-count invariant:** adding an entry changes `<w:p>` by exactly +1. Any other delta means
the clone landed in the wrong parent. Verified 414 → 415 for [32].

### The cross-run replace helper is now the standard tool for prose edits here
Used for all 8 motivation-reframe edits and all 16 batch-A/B edits with zero misses. Shape that
works: build the char-index map from the concatenated run text, compute each run's local span from
the ORIGINAL offsets, write the replacement into the first affected run and blank the remainder.
Compute all spans BEFORE mutating any run. Collect failures and `assert not failed` before a single
`save()` — two sessions running now have aborted cleanly on an unmatched anchor with the docx
untouched, which is exactly the intended behaviour.

**Anchor-matching gotcha, 2026-08-17:** an anchor copied from a *summary* rather than from the live
text failed (`"142 h, 90,841 utts"` vs the file's `"utterances"`). Build anchors by printing the
target with `repr()` from the file itself, never by retyping from notes.

---

## FIGURES: regenerating a PNG does NOT update the manuscript (INVARIANT — added 2026-08-18)

**Regenerating a figure writes a file in `figures/`. The .docx keeps its own copy under
`word/media/`. Nothing links them.** Running `regenerate_figures_v2.py` changes the PNG on disk and
leaves the manuscript displaying the old picture — silently, with no error, and with a caption that
may already have been rewritten to describe the new one.

**This produced a live, claim-bearing defect that BOTH the Stage 2.5 and Stage 4.5 gates passed
over**, because every check ran on `document.xml` text and never on image bytes. On 2026-08-18 the
embedded Figure 5 still showed Wav2Vec2 Macro-F1 **0.388** (the retracted alignment artifact) plus a
red annotation reading **"Artifact-overfitting collapse (CTC)"**, under a caption rewritten in R3 to
say the opposite; embedded Figure 6 still showed W2V2 **P=0.295 / R=0.744** (the dead "recall trap")
and W2V2 as having the MOST false positives (13,309) where it in fact has among the fewest (3,822).

### The invariant
**After ANY figure regeneration, and as part of every integrity gate, verify that each embedded
image hash-matches its canonical source on disk.** Text checks do not cover figures. A caption fix
is not a figure fix.

### How to check (run from repo root)
```python
import zipfile, hashlib, os
z = zipfile.ZipFile('paper/<manuscript>.docx')
for n in sorted(z.namelist()):
    if n.startswith('word/media/'):
        print(os.path.basename(n), hashlib.sha256(z.read(n)).hexdigest()[:16])
```
Compare against `sha256sum` of the canonical sources. **Do not assume `imageN.png` is Figure N** —
resolve the mapping through `word/_rels/document.xml.rels` (`rId` → media target) and the caption
paragraph that follows each `<w:drawing>` in document order.

### Verified mapping for v4.4 (2026-08-18) — it is NOT positional
| Figure | media entry | canonical source |
|---|---|---|
| 1 pitch contour | `image6.png` | **none in repo** — unverifiable |
| 2 pipeline | `image1.png` | `figures/fig2_pipeline_v2.png` |
| 3 tone distributions | `image2.png` | **none in repo** — unverifiable |
| 4 architecture | `image3.png` | `figures/fig4_architecture_v2.png` |
| 5 performance | `image4.png` | `figures/fig5_performance_v2.png` |
| 6 confusion | `image5.png` | `figures/fig6_confusion_v2.png` |
| 7 label efficiency | `image7.png` | `synthetic_dataset/results/efficiency/data_efficiency_curve.png` |

**Figure 7's source is NOT in `figures/`** — it is written by `code/Step_4/04_aggregate_efficiency.py`
into `results/efficiency/`. Searching only `figures/` will wrongly report it as unverifiable.

### Byte difference ≠ content difference — check pixels before concluding staleness
Figure 4's embedded copy and its regenerated PNG differed by 14,694 bytes but were **pixel-identical
(0 of 710,368 pixels)** — matplotlib re-encoded the same image. Figures 5 and 6 differed in ~9–10% of
pixels and were genuinely stale. Use PIL/`ImageChops.difference`, not file size, to decide. Replacing
a pixel-identical image is still worth doing: it restores hash-provenance so the check above can run
clean in future.

### Replacement recipe
Rewrite the zip entry-by-entry preserving `compress_type`/`date_time`/`external_attr`, swapping only
the media entries. **If the replacement PNG has the same pixel dimensions, `document.xml` needs no
change** (the drawing extents stay valid) — verify `document.xml` is byte-identical afterwards.

### Word file locks block the write
`~$<name>.docx` in `paper/` means Word has the file open and the rewrite will fail with
`PermissionError` at the final move. Write to `.tmp`, verify it, then ask the user to close Word —
never force it, and never let Word's in-memory copy save over a rewritten file.

### KNOWN LIMITATION — Figures 1 and 3 are UNREPRODUCIBLE (established 2026-08-18)

**This is a standing violation of CLAUDE.md's "figures must be regenerated from the code/data,
never hand-edited" rule, and it is open.** Do not record these two as verified.

**RESOLVED 2026-08-18 — both were ported into `regenerate_figures_v2.py` and re-embedded; all
seven figures now hash-match their generated sources. The record below is kept because the search
method is reusable and because porting Figure 1 exposed a false caption (see the caption section).**

| Figure | what it is | generator |
|---|---|---|
| 1 | two-panel F0 contour, semitones re 100 Hz, T1–T4 guide lines | ~~NONE FOUND~~ → **`fig1_pitch_contour_v2.png`**, selects a real T3-correct / T3→T2 pair from `all_metadata.json` |
| 3 | two-panel bar chart: per-tone error rate + tone-class distribution | ~~NONE FOUND~~ → **`fig3_distribution_v2.png`**, from `tone_confusion_matrix.json` + `all_`/`test_metadata.json` |

**Search performed (exhaustive, so do not repeat it casually):** 61 `.py` files across the repo AND
`archive/`, venv excluded, for the distinguishing strings `F0 (semitones`, `Proportion (%)`,
`Per-Tone Error Rate`, `Tone-Class Distribution`, `s0368`, `all tones intact`, `Phase Vocoder
reshapes`, `injected at syllable`, `re 100 Hz` — **zero hits for every one of them.** Candidates
ruled out by output identity, not by name: `script_X/spectogram.py` writes
`artifact_analysis_side_by_side.png` (spectrogram pair, 3600×1500, hash `4f653ba7…`);
`Step_1/02_validate_tone_distribution.py` writes `distribution_comparison.png` (three heatmaps,
20×6 in @ dpi 300) and `error_rate_dist.png`; `script_X/generate_figures.py` writes
`error_rate_distribution.png`. Figure 1 is 1562×584 and Figure 3 is 1083×518 — neither matches any
of these.

**Consequence:** if either figure's underlying data ever changes, there is no way to regenerate it,
and no way to detect that it has gone stale — the exact failure that hit Figures 5 and 6. The
content risk today is low (both derive from Step_1 data, which has not been re-run since
generation), but low risk is not verification.

**Remedy when someone has the budget:** write the two plotting functions into
`figures/regenerate_figures_v2.py` so all seven figures come from one regenerable script, then
re-embed and hash-verify. Until then this stays on the Elsevier packaging list.

### FIGURE CAPTIONS ARE CLAIM-BEARING TEXT — verify them against the GENERATING DATA

**A caption is not decoration. It makes assertions about specific files, specific tokens and
specific acoustic events, and those assertions can be false while every surrounding sentence is
true.** Verifying a caption against the prose only proves the two agree; it does not prove either
matches the data.

**The instance that established this (2026-08-18, `VERIFIED-BY-EXECUTION`).** Caption [58] read:

> "Pitch contour comparison for utterance s0368 … Right (b): synthetic T3→T2 error — the Phase
> Vocoder reshapes the contour to a Rising profile…"

and the embedded image's own panel titles claimed "v00: ground truth Correct for all syllables" and
"T3→T2 error injected at syllable 1 (v01)". Enumerating all 20 `s0368` variations in
`all_metadata.json`:
- **no `s0368` variation is error-free** — `0010_s0368_v00` has errors at positions 4 and 7, so
  "Correct for all syllables" is false;
- **`0010_s0368_v01` contains no T3→T2 error at all** — its errors are position 2 (T4→T1) and
  position 4 (T3→T1). The only `s0368` record with T3→T2 near the start is `v04`.

Both claims fail under **every** candidate referent (all four speaker prefixes checked), so this was
not referent ambiguity. **It survived Stage 2.5, Stage 3, Stage 4.5 and a full retraction sweep**,
because every one of those checks read prose and none of them opened the metadata. It was found only
by writing a generator that reads the data — i.e. by making the figure reproducible.

**Rule:** when a caption names a file, an utterance id, a token count, a tone, or an acoustic event,
open the artifact that would prove it. If a figure has no generator, its caption cannot be verified
at all — which is a second reason the figures-from-code rule exists, beyond staleness.

**Corollary to the Mode-5 lesson:** string sweeps catch phrasings you already thought of; adversarial
readers catch bad arguments; **only the data catches a false caption.** Three different instruments,
three different defect classes.

---

## PROSE EXEMPLARS ARE CLAIM-BEARING TOO — the caption lesson generalizes (added 2026-08-18)

The Figure-1 caption defect said: *when a caption names a file, an id, a count or an acoustic event,
open the artifact that would prove it.* An independent audit then found the **same defect class in
body prose**: both Section 5 case studies described utterances that are not in the test set — one
(`ni3 hao3` with `hao3` T3→T2) exists in **no split of the 12,895-utterance corpus at all** — while
asserting "selected from the synthetic test set" with per-model ground truth and predictions.

It survived Stage 2.5, Stage 3, Stage 4.5 and a full retraction sweep for exactly the reason the
caption did: **every one of those instruments reads prose, and none of them opens the metadata.**

**Rule:** a worked example, case study, or illustrative token is a data claim. It must name its
identifier, and the identifier must be produced by a rule that can be re-run. If you cannot name
the id, delete the example — do not describe a hypothetical as a selected sample.

### The remedy that works: make the selection a script
`code/Step_2/10_select_case_studies.py` states the rule, runs it over the artifacts and prints the
ids — the same move that fixed Figures 1 and 3. Three filters in it are reusable:
- **restrict to unambiguous alignment.** W2V2's CTC decode differs in length from the reference on
  230 of 1,935 utterances. Positional pairing is fine across 24,830 aggregate positions and NOT
  fine for a claim about one token. Aggregate-valid ≠ token-valid.
- **restrict to batch-stable decisions.** The Baseline's `collate_fn_pad` has no length mask, so a
  token's verdict can be decided by its batch-mates; 602 tokens change verdict between batch 1 and
  batch 32. Require agreement.
- **state the tie-break tuple.** `(num_syllables, num_errors, sentence_idx, position, id)` leaves no
  discretion to whoever runs it.

### Anchor a mechanism in an aggregate you can recompute
The old case-2 mechanism ("+2.5 semitones → high-frequency sizzle → decoded T1") was pure conjecture
and did not even survive re-selection — the new token is shifted **down** 4.5 semitones. What
replaced it is checkable: W2V2 decodes **T1 in 65.1%** of its false flags on correct T4 tokens, and
its false-flag rate is higher for both pitch-shifted profiles (18.4% / 18.7%) than for the
unmodified voice (16.0%). Hedged conjecture is acceptable; hedged conjecture with a recomputable
anchor is better, and costs one query over dumps that already exist.

---

## A FINDING THAT BUNDLES N CLAIMS MUST BE SPLIT INTO N ITEMS (added 2026-08-18)

Stage 2.5's IL-SERIOUS-1 attributed **three** distinct claims to `[3]` Laméris. Limb (a) was
remediated (re-cited to `[4]`) and the finding was closed. Limbs (b) and (c) lived only in the
finding's prose and were closed with it. Five days later both re-surfaced in an independent audit.

**Three ways a citation defect fakes its own remediation — all observed in this one case:**
1. **Re-citation without re-verification.** "T3 is the most difficult tone … **[3]**" became
   "… **[15]**". The unsupported superlative survived verbatim; only the flagged key moved. `[15]`
   has 0 hits for `dipping` and `most difficult`. **Re-citation is remediation only when the NEW
   source's full text has been probed.**
2. **Deleting the citation instead of the claim.** At the second site `[3]` was simply removed,
   leaving the unsupported claim with no source. The finding had been fingerprinted as "4 instances
   of `[3]`", so a count-based check reads this as progress.
3. **Never re-running the recorded probe.** Stage 2.5 wrote down its probe terms
   (*creak, phonation, trough, interrogative, …*). The offending sentence **still contained the
   literal word "interrogative" and the citation `[3]`** through three later gates. The cheapest
   possible check would have caught it; it was never re-run.

**Rule:** split bundled findings before closing any limb; re-probe the new source on re-citation;
and re-run a finding's own recorded probes at the gate that claims to close it.

---

## `<w:t/>` IS SELF-CLOSING AND A NAIVE REGEX EATS THE MARKUP (added 2026-08-18)

The documented cross-run replace helper matches `<w:t[^>]*>(.*?)</w:t>`. Word emits **self-closing
`<w:t/>`** around `<w:proofErr>` markers, and on those the pattern matches the opening tag, then
runs `.*?` forward to the *next* `</w:t>` — swallowing `</w:r><w:proofErr …/><w:r>…` as if it were
text. Paragraph text then reads 166 characters longer than `python-docx` reports, and any exact
match against it silently fails to find its paragraph.

Match **whole elements**, both shapes:
```python
T_RE = re.compile(r'<w:t\b([^>]*?)/>|<w:t\b([^>]*?)>(.*?)</w:t>', re.S)
```
Treat a self-closing hit as empty text, and when writing, re-render the whole element as
`<w:t xml:space="preserve">…</w:t>`. Working editor for this manuscript:
`$CLAUDE_JOB_DIR/tmp/docx_edit.py` pattern — build the element list, compute all spans BEFORE
mutating, rewrite back-to-front, `assert` every anchor, and `save()` once at the end.

**Useful property of the run-level approach:** rewriting `<w:t>` contents positionally preserves
bold/italic runs and any interleaved OMML. Section 5's `Error (T4 → T1)` kept its `<m:oMath>` arrow
through a full rewrite, and the OMML count stayed at 36 across 22 edits.

---

## A GITIGNORED FILE HAS NO RECOVERY PATH — TRACK THE SOURCE (added 2026-08-18)

`passport.yaml` is gitignored. `tools/zotero_to_passport.py` wrote
`yaml.safe_dump({"literature_corpus": corpus})` — discarding `experiment_intake_declaration` and
`experiment_provenance[]` on **every** literature rebuild. Because the file is ignored, `git status`
showed nothing, and the loss stood for four days until an independent audit counted the top-level
keys.

**Precisely:** four `passport.yaml.*.bak` files ARE tracked, so *something* was recoverable — but
every one of them predates the corrections and declares retracted numbers (HuBERT 0.7023, W2V2
0.3877, real-domain 0.2864). So git held a **stale** copy and no current one, which is the more
dangerous state: restoring the newest tracked backup verbatim would have looked like a clean
recovery while re-arming the C4 negative-results gate against manuscript claims that had since been
corrected.

Two fixes, and the second is the one that generalizes:
1. The adapter now **reads, updates one key, writes back** — and prints which keys it preserved.
2. The declarations live in **`tools/experiment_declarations.yaml`, which IS tracked**, merged by
   `tools/merge_declarations.py` (`--check` reports drift without writing).

**Rule:** if an artifact is gitignored, whatever generates or restores it must itself be tracked. A
writer that owns one key of a shared file must never serialize the whole file from scratch.

**Corollary observed here:** the newest backup is not automatically the best source. Restoring
`pre-mode3-revert.bak` wholesale would have re-declared two retracted numbers and re-armed the C4
negative-results gate against corrected manuscript claims. Rebuild at current values, asserting each
old value before replacing it, so a silent no-op is impossible.

---

## CPU vs CUDA: the risk is real but BOUNDED — and now measured (added 2026-08-18)

CLAUDE.md forbids the WSL CPU venv from producing canonical numbers, because CPU and CUDA differ in
the last decimal places and two artifacts that match on every recorded condition but differ by float
noise is exactly the referent ambiguity that produced five false findings on 2026-08-13/14. That rule
stands. But the magnitude was never measured, which made it impossible to judge how much a CPU
diagnostic was worth. It is now, on the CNN-LSTM baseline over the full 24,965-token test split:

| batch | CPU vs CUDA token disagreements | flag rate |
|---|---|---|
| 1 | **0 of 24,965** | 0.3909 both |
| 32 | **1 of 24,965** (0.0040%) | 0.3815 both |

**The one divergent token is not random — it is a token the padding artefact had already made
marginal.** At batch 1, where `collate_fn_pad` adds no padding at all, the two devices agree
completely. Device noise only decided a verdict where batch composition had already pushed the
logits to the boundary.

**What this licenses, and what it does not.**
- **Still forbidden:** a CPU run producing a number that enters the manuscript, the passport, or
  `results/`. Nothing above changes that; the artifacts are stamped `device` precisely so the two
  can never be confused.
- **Now supported:** using a CPU run to *design* work that CUDA will confirm — pre-selecting
  candidates, sizing a filter, drafting text against expected values. On this model the CPU
  pre-selection was confirmed by CUDA with identical filter counts (230 / 602), identical pool sizes
  (171 / 418), and identical winners *and* alternates.
- **The reusable guard:** write the CPU output to a filename that CANNOT be mistaken for the
  canonical one (`*.CPU-DIAGNOSTIC.json`), leave the canonical slot empty for the GPU run, and
  delete the diagnostic once superseded. A `device: cpu` stamp inside a canonically-named file is
  not enough — readers glob by name.
- **Decide by margin, not by faith.** Before trusting a CPU-selected token, print its decision
  margin. The two case-study tokens sat 0.06 and 0.08 from the 0.5 boundary — roughly four orders of
  magnitude above float noise, which correctly predicted that neither would flip.

## A CHECK THAT SCANS ITS OWN ANSWER KEY CAN NEVER FAIL (added 2026-08-21)

`tools/integrity_gate.py` `check_citations` derived BOTH `listed` and `cited` from the full
document text. Every reference-list entry opens with its own `[n]`, so each reference counted as a
citation of itself and the `uncited` arm was **structurally incapable of firing**. It had reported
`uncited: none` on every run since the gate was written, including on a document that genuinely had
two uncited references.

**Fixed:** split the text at the LAST `References` heading; scan the body for citations and the
list for entries. **Validated in both directions** — it now fires on the real defect and still
passes the pre-LP docx where all 39 references were cited. A fix that only demonstrates the new
failing case is half-validated; a check that cannot produce a false positive on known-good input is
the other half.

**The general rule, now 5 instances deep on this project:** when a gate passes, ask what input
would make it fail. If you cannot construct one, the gate is decorative. Applies to substring
sweeps (which cannot tell an assertion from its retraction — see the `training instability` fix),
and to any check whose "expected" set is extracted from the same text as its "observed" set.

## REMOVING A PARAGRAPH CAN CHANGE THE oMath COUNT (added 2026-08-21)

The §5.1 compression deleted the paragraph containing "the coarse trajectory of the Fundamental
Frequency ()" — and that `()` is an **OMML object**, not text (see the character traps above). The
body `oMath` count therefore moved **30 -> 29**, which reads as structural corruption to
`check_structure --baseline`.

**It is not corruption, but you must prove that rather than assert it.** The proof used: diff the
per-paragraph oMath map before and after, and show that exactly one paragraph lost math, that it is
the paragraph deliberately removed, and that **no surviving paragraph's count changed**. Do this
for any edit that deletes or merges paragraphs.

**Note also** that `Document.paragraphs` excludes paragraphs inside tables, so a paragraph-level
oMath count (29 -> 28) is legitimately one lower than the body-XML count (30 -> 29). Two numbers,
same fact — resolve the referent before calling it a discrepancy.

**Stricter anchor discipline used this session** (a tightening of the run-index approach above):
assert that each anchor occurs exactly once in the paragraph AND lies wholly within ONE run, and
`sys.exit` otherwise. Anchors that straddled runs were split into per-run edits rather than forced.
This caught two would-be corruptions in §5.1 before anything was written to disk.

## A TEXT-LEVEL REWRITE CANNOT SEE OMML — MOVE EQUATION-BEARING PARAGRAPHS AS ELEMENTS (2026-08-22)

The section above records that *deleting* a paragraph can change the `oMath` count. The
supplementary split found the other half of the same trap: **rewriting** one cannot.

Equations live in `<m:oMath>`/`<m:t>`, not `<w:t>`. A whole-paragraph rewrite that blanks every
`<w:t>` and writes new text into the first one therefore leaves the equations **in place, as
orphans inside the new sentence** — and a text-layer capture of that paragraph (for a
supplementary document, a diff, an audit quote) reads `"the Fundamental Frequency ()"`, the empty
parentheses the character-traps section warns about. Both failures are silent, and the
per-paragraph `oMath` diff *passes*: the count did not change, which is exactly the problem.

**The rule.** Any paragraph carrying OMML must be relocated as an **element**
(`copy.deepcopy(p)`), never as text. If the body copy is being rewritten, strip its `<m:oMath>`
elements explicitly after the rewrite and record the count as a deliberate move, so the
paragraph-level proof still distinguishes intent from corruption:

```
oMath removed with deleted paragraphs: 11 in [87, 92, 93, 101, 109, 118]
oMath deliberately moved out of rewritten paragraphs: {99: 3}
oMath changes in SURVIVING paragraphs: NONE (required)
```

Caught before shipping only because the supplementary was dumped and read back. **Dump and read
the artifact you produced — the check that proves the move is reading the moved text, not counting
it.**

### Building a second .docx from the manuscript: clone the package, empty the body

`paper/Supplementary_Material_TED.docx` was built by copying the manuscript zip, deleting every
body child except `sectPr`, then appending cloned template paragraphs (`Title`, `StyleIOP1`,
`StyleIOP2`, `StyleIOPpar` picked from the live document) and `deepcopy`s of the moved paragraphs.
Styles, bullet numbering, fonts and OMML all resolve because `styles.xml` and `numbering.xml` came
along unchanged. Unused `word/media/` entries stay in the package and are harmless.

## THE ZOTERO ADAPTER: NO PDF IS NOT A REJECTION (added 2026-08-22)

`tools/zotero_to_passport.py` builds `source_pointer` by preferring the first attachment path,
then falling back to the item's `url`, then to `https://doi.org/<DOI>`. **An entry with no PDF
is therefore accepted as long as it carries a URL or DOI.** `zhangLATICNonnativePrelabelled2021b`
(itemType `dataset`, the LATIC corpus on IEEE DataPort) has no file attachment by design — it is
a dataset, not a paper — and it is accepted with its DataPort URL as the pointer. **Do not
re-raise it as a defect and do not "fix" it by attaching a PDF.**

What the adapter DOES reject is a record missing `citation_key`, `authors`, `year`, `title` or
any resolvable pointer. In practice that means:

- **Zotero web captures** (`itemType: webpage`, saved from Semantic Scholar or a publisher page)
  carry a title and nothing else, so they are rejected with `['authors', 'year']`. Three exist in
  the current library, two of them duplicates of properly-typed records.
- **A real reference with an incomplete record is rejected the same way and silently drops out of
  the corpus.** On 2026-08-22 `alexandariMaximumLikelihoodBiasCorrected` ([44], ICML 2020) was
  rejected for a missing `year`, and the FMFCC-A record ([10]) had been replaced in Zotero by a
  web capture, so both references lost their passport entries while the manuscript still cited
  them. **Read `rejection_log.yaml` after every rebuild — a rejection is not always junk.**

## THE REFERENCE-ORDER SWEEP — done once, 2026-08-22, and pinned in a tool

`tools/reference_order_sweep.py` renumbers every `[n]` into first-citation order;
`tools/verify_reference_order.py` checks the written files independently. **The sweep is
idempotent** — a dry run on a swept document reports 0 inversions and 0 rewrites — so the tool
doubles as a standing checker. Re-run it after any edit that adds or moves a citation.

Four mechanics that made it safe, and that any future docx surgery should copy:

1. **Move reference entries as whole `<w:p>` ELEMENTS, never as text.** Each entry's title is a
   hyperlink; moving the element carries its `r:id` with it, so `word/_rels/document.xml.rels`
   needs no edit and comes out byte-identical. This is the same rule as the OMML trap above —
   a text-level rewrite cannot see what a paragraph carries.
2. **Verify markers do not span runs before substituting.** All 82 body markers sat inside a
   single `<w:t>`, which reduced the body rewrite to in-node text substitution with no run
   splicing. Had any marker straddled two runs, a naive substitution would have silently dropped
   half of it.
3. **Prove the blast radius by hashing every part.** After the rewrite, `word/document.xml` was
   the ONLY differing part in either docx; all 7 `word/media/` entries and the rels were
   byte-identical. That is what licenses the claim that the integrity gate's figure-hash verdict
   is unaffected — it is measured, not assumed.
4. **The supplementary material cites references too.** `Supplementary_Material_TED.docx` carried
   5 markers and was renumbered in lockstep. Renumbering the body alone would have left S1–S11
   silently pointing at the wrong works, and no gate reads the supplementary.

**The gate's `figures` and `passport` arms FAIL in a git worktree and that is not a defect.**
Figures 1 and 3 are declared `None` in `FIGURE_SOURCES` (no canonical source in the repo, by
design), Figure 7's source lives under gitignored `synthetic_dataset/`, and `passport.yaml` is
gitignored too — so all three are absent from any worktree. Judge those arms only in the main
checkout.

**`check_literature_corpus_schema.py` needs `ruamel.yaml`**, which system `python3` does not have.
Run it with `~/ted-cpu/bin/python`. It also exits 0 on some errors — judge by stdout, not only by
the exit code.

## NEVER ROUND-TRIP document.xml THROUGH xml.etree — USE lxml (added 2026-08-22)

`word/document.xml` declares **35 namespaces** on its root, ten of which `mc:Ignorable` names.
**`xml.etree.ElementTree` drops every namespace declaration that no element or attribute in the
tree actually uses**, so a round trip cuts the root nsmap to 9 and leaves `mc:Ignorable` pointing
at undeclared prefixes. Word can refuse such a file as unreadable. ET also renames prefixes it
does keep (`m:` → `ns2:`), which silently breaks any prefix-based search.

**Use `lxml.etree`.** It preserves the whole nsmap and emits
`<?xml version='1.0' encoding='UTF-8' standalone='yes'?>` — the same header python-docx writes,
which is why every previously-edited copy in `paper/` carries it. `~/ted-cpu/bin/python` has lxml.

```python
from lxml import etree as ET
root = ET.fromstring(zipfile.ZipFile(p).read('word/document.xml'))   # bytes, not str
data = ET.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)
```

**Assert `len(root.nsmap)` before and after every write.** `tools/reference_order_sweep.py` does,
and refuses to write on any loss.

**The integrity gate cannot catch this.** It counts `w:p`/`tbl`/`drawing` and hashes media — none
of which an ET round trip changes. The only visible symptom was its `oMath` count reading **0
instead of 15**, because the `m:` prefix had been renamed. **A structural counter that reports a
plausible number is not evidence the package is sound**; check the namespace map directly.
Caught only because the deliverables were re-checked before hand-off. 6th instance of the checker
being blind to the defect.

Two things that are NOT defects, and were each mistaken for one during that check:

- **`xml:` needs no declaration** — it is implicitly bound by the XML spec (`xml:space`).
- **`a:` and `pic:` are declared locally on the drawing elements**, not at the root (14 and 7
  declarations). A root-only namespace check reports them as undeclared and is wrong.
