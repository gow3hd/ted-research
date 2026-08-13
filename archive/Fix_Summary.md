# Fix Summary — What Was Changed and Why

All code fixes have been applied directly to your files. Here is an exact record of every change.

---

## FIX 1 — `scripts/Step_2/01_train_hubert.py` (3 sub-fixes)

### 1a — Vocabulary restored: `"|"` token added back
**Why:** The HuBERT vocab had `"|"` removed but the tokenizer still declared it as `word_delimiter_token="|"`. This made the CTC token mapping undefined during training.

**Change:**
```python
# BEFORE
VOCAB_DICT = {"<pad>": 0, "<s>": 1, "</s>": 2, "<unk>": 3,
              "1": 4, "2": 5, "3": 6, "4": 7, "5": 8}

# AFTER
VOCAB_DICT = {"<pad>": 0, "<s>": 1, "</s>": 2, "<unk>": 3, "|": 4,
              "1": 5, "2": 6, "3": 7, "4": 8, "5": 9}
```

### 1b — NameError fixed: `append(...)` → `final_tone_predictions.append(...)`
**Why:** `append(int(pid - 3))` is a Python NameError. This caused the model to predict Tone 5 for every single token (the else-branch fired unconditionally), producing the degenerate 100%-Neutral confusion matrix visible in your figures.

**Change:**
```python
# BEFORE — wrong range check + NameError
if 4 <= pid <= 8:
    append(int(pid - 3))          # ← NameError crash
else:
    final_tone_predictions.append(5)

# AFTER — corrected range (vocab now 5-9) + fixed method call
if 5 <= pid <= 9:
    final_tone_predictions.append(int(pid - 4))   # ← correct
```

### 1c — Stale comment updated
The comment described the old vocab (indices 5–9 for old layout) while code now correctly uses indices 5–9 for the restored vocab. Comment updated to match.

---

## FIX 2 — `scripts/Step_2/01_train_hubert.py` and `scripts/Step_2/01_train_lora_w2v2.py`
### CTC decoding: replaced `F.interpolate` with greedy CTC decoding

**Why:** `F.interpolate(logits, size=label_len, mode='linear')` is a spatial resampling function — it blends adjacent probability frames together. This is not CTC decoding and produces predictions that differ from the standard Viterbi/greedy algorithm. The comparison with other work is not valid without standard decoding.

**What was added (both files):**
```python
def greedy_ctc_decode(logits_2d, blank_id=BLANK_ID):
    """
    Standard greedy CTC decoding:
      1. Argmax over vocabulary at each time step.
      2. Collapse consecutive duplicate tokens.
      3. Remove blank tokens.
    """
    raw = torch.argmax(logits_2d, dim=-1).tolist()
    collapsed = []
    prev = None
    for tok in raw:
        if tok != prev:
            collapsed.append(tok)
        prev = tok
    return [t for t in collapsed if t != blank_id]
```
The interpolation block is replaced with a call to this function for every test sequence.

---

## FIX 3 — `scripts/script_X/13_Generate_Eval_Label.py`
### Wrong metadata key names

**Why:** Script looked for `"reference_pinyin"` and `"produced_pinyin"`, but the metadata written by `01_generate_synthetic_audio.py` uses `"original_pinyin"` and `"error_pinyin"`. The script produced empty arrays silently.

```python
# BEFORE
ref_pinyin  = entry.get("reference_pinyin", "")
prod_pinyin = entry.get("produced_pinyin", "")

# AFTER
ref_pinyin  = entry.get("original_pinyin", "")
prod_pinyin = entry.get("error_pinyin", "")
```

---

## FIX 4 — `scripts/Step_2/03_evaluate_tonal_error_detection.py`
### Wrong prediction file path

**Why:** Script hardcoded `predicted_tones.json` which doesn't exist. Actual files are `predicted_tones_lora.json` and `predicted_tones_hubert.json`.

**Change:** Script now accepts the filename as a command-line argument, defaulting to `predicted_tones_lora.json`. Run as:
```bash
python 03_evaluate_tonal_error_detection.py predicted_tones_lora.json
python 03_evaluate_tonal_error_detection.py predicted_tones_hubert.json
```

---

## FIX 5 — `scripts/Step_1/01_generate_synthetic_audio.py`
### Two sub-fixes

### 5a — Global random seed added
**Why:** Data generation used random without a seed. The exact tone errors injected into each sample were non-reproducible between runs. Added at import block:
```python
random.seed(42)
np.random.seed(42)
```

### 5b — Sentence-level train/val/test split
**Why:** The old split operated at the variation level, allowing the same sentence to appear in both train and test (data leakage). The fix groups all variations of each sentence (`_v00`–`_v04`) together and ensures a complete sentence either goes entirely to train, val, or test.

```python
# BEFORE — variation-level split (leaky)
train, temp = train_test_split(all_metadata, test_size=0.3, random_state=42)

# AFTER — sentence-level split (leak-free)
sentence_groups = defaultdict(list)
for rec in all_metadata:
    sentence_key = "_".join(rec["id"].split("_")[:-1])  # "0010_s0001"
    sentence_groups[sentence_key].append(rec)

sentence_keys = list(sentence_groups.keys())
train_keys, temp_keys = train_test_split(sentence_keys, test_size=0.3, random_state=42)
val_keys, test_keys   = train_test_split(temp_keys, test_size=0.5, random_state=42)
```

---

## FIX 6 — `scripts/script_X/gen_plot.py`
### Pipeline figure: distinguish Phase Vocoder (speaker profiles) from WORLD vocoder (tone errors)

**Why:** The original label "DSP Pitch Shift (Artifacts)" conflated two different algorithms. `librosa.effects.pitch_shift` (Phase Vocoder) is used for speaker-profile pitch shifts; `pyworld` (WORLD vocoder) is used for syllable-level F0 modification to inject tone errors.

```python
# BEFORE
draw_node(1.5, 4.6, ..., "Piper TTS")
draw_node(1.5, 3.6, ..., "DSP Pitch Shift", subtext="(Artifacts)")

# AFTER
draw_node(1.5, 4.6, ..., "Piper TTS + Phase Vocoder", subtext="(Speaker Profile)")
draw_node(1.5, 3.6, ..., "WORLD Vocoder F0 Mod.",     subtext="(Tone Error Injection)")
```

---

## FIX 7 — NEW SCRIPT: `scripts/script_X/regenerate_architecture_figure.py`
### Corrects "42 dim per frame" to "252-dim per syllable"

Generates a new `Professional_Architecture.png` where:
- Panel A clearly states **252-dim per syllable (after temporal pooling)**
- A note explains the calculation: 42 raw × 2 stats × 3 segments = 252
- Panel B includes the greedy CTC decoding step in the CTC head label

---

## FIX 8 — NEW SCRIPT: `scripts/script_X/regenerate_pooling_figure.py`
### Corrects Onset/Nucleus/Coda → Initial/Medial/Final Third

Generates a new `Professional_Pooling_Fixed.png` where:
- The three temporal regions are labelled **REGION 1: INITIAL THIRD**, **REGION 2: MEDIAL THIRD**, **REGION 3: FINAL THIRD**
- A figure footer note explicitly states these are equal time divisions, not phoneme-structural segments
- Fixes a serious terminology error that any phonetician reviewer would catch

---

## FIX 9 — `scripts/script_X/99_plot_comparison.py` (complete rewrite)
### Radar chart now shows all 3 models; bar chart unchanged

**Why:** The original radar chart showed only Baseline vs HuBERT, omitting Wav2Vec2. This looked cherry-picked and was inconsistent with the 3-way bar chart.

**Changes:**
- Radar chart now plots Baseline (CNN-LSTM), Wav2Vec2 (LoRA), and HuBERT (LoRA) with 5 axes: Macro F1, Error F1, Accuracy, Precision (Error), Recall (Error)
- Title updated: "Model Performance Profile (All Three Systems)"
- Bar chart logic preserved and also updated to derive precision/recall for the radar from the confusion matrix

---

## FIX 10 — Both SSL training scripts: `compute_metrics` now computes real tone accuracy

The original function returned `activity_ratio` (fraction of non-blank predictions). Best-model selection and EarlyStopping were effectively blind to tone accuracy. Fixed to compute per-frame tone prediction accuracy masked on valid (non-padding) positions. `metric_for_best_model` updated to `"eval_tone_accuracy"` with `greater_is_better=True` in both scripts.

---

## FIX 11 — Evaluation scripts: removed false "balanced" label, added class distribution

`02_evaluate_baseline_balanced.py` and `03_evaluate_tonal_error_detection.py` now print the actual class distribution (e.g. "Correct=17770 (69.9%)  Error=7654 (30.1%)"), label Accuracy as inflated by imbalance, and mark Macro F1 as the primary metric.

---

## FIX 12 — `fix_paper_docx.py` — run-once Word document fix script

**Run:** `python fix_paper_docx.py`  (from `D:\Study\Backup of research\`)

Automatically fixes all text occurrences inside the Word document:
- Onset/Nucleus/Coda → Initial/Medial/Final Third
- "42 dim per frame" → "252-dim per syllable (after temporal pooling)"
- "DSP Pitch Shift (Artifacts)" → Phase Vocoder + WORLD Vocoder (correctly attributed)
- "balanced test set" → accurate 70/30 description
- "activity_ratio" → "eval_tone_accuracy"

Saves fixed copy as `...FIXED.docx` and a `docx_fix_report.txt` with every change logged, plus a checklist of items that still need manual attention.

---

## REMAINING ACTION ITEMS (require running code or manual editing)

| # | Item | How |
|---|------|-----|
| A | **Run `fix_paper_docx.py`** to fix Word doc text and get manual checklist | `python fix_paper_docx.py` |
| B | **Retrain HuBERT** — vocab + decoding both changed; old checkpoint is invalid | Re-run `scripts/Step_2/01_train_hubert.py` |
| C | **Re-run inference** on both SSL models with greedy CTC | Re-run both train scripts on existing checkpoints or after B |
| D | **Regenerate figures** after C | Run `regenerate_architecture_figure.py`, `regenerate_pooling_figure.py`, `gen_plot.py`, `99_plot_comparison.py` |
| E | **Table 3**: add it to the paper or delete all references | Manual edit in `...FIXED.docx` |
| F | **Bibliography**: remove duplicate venue entries | Manual edit in `...FIXED.docx` |
| G | **Verify** MFCC params and speaker profiles match code exactly | Cross-check `docx_fix_report.txt` against code values |
| H | **Verify** all numeric claims match regenerated outputs after D | Manual after D |
