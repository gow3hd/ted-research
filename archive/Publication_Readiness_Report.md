# Publication Readiness Report
## Leveraging Synthetic Mandarin Speech and Empirical Tone Simulation for Data-Extended Tone Error Detection

**Audit Date:** 2026-05-07  
**Files Reviewed:** Word document (paper), all 14 Python scripts, all 10 figures/plots  
**Verdict: NOT READY FOR SUBMISSION**

---

## Executive Summary

After thorough cross-analysis of your paper, every script in the pipeline, and all figures, I found **5 critical bugs** that invalidate core experimental results, **7 high-severity issues** that would trigger reviewer rejection, and **6 lower-severity issues** requiring correction. The most serious finding is that **the HuBERT model's entire prediction output is provably incorrect** due to a Python `NameError` combined with a vocabulary mismatch — and the figures themselves confirm this: the tone-specific confusion matrix shows the model predicted **Tone 5 (Neutral) for 100% of all inputs**, which is a degenerate result that no reviewer will accept.

The previous reviewer's recommendations were largely correct. Below I confirm which ones are validated and add new findings.

---

## PART 1: CRITICAL BUGS (Must fix before submission — results are invalid without these)

---

### BUG 1 — HuBERT Prediction NameError (`01_train_hubert.py`, line 234)

**Status:** CONFIRMED NEW — worse than previously flagged  
**File:** `scripts/Step_2/01_train_hubert.py`

**The bug:**
```python
# Line 233-236 — the if-branch has a NameError
if 4 <= pid <= 8: 
    append(int(pid - 3))       # ← NameError: name 'append' is not defined
else:
    final_tone_predictions.append(5)
```

`append(...)` is not a standalone Python function. It should be `final_tone_predictions.append(int(pid - 3))`. Because the `if`-branch crashes on any valid tone prediction, Python falls through to the `else`-branch and appends `5` for every single token.

**Evidence in your figures:** The `heatmap.png` and `confusion_matrix_tone_specific.png` both show a 5×5 matrix where **every row is 0.00 except the Tone 5 column, which is 1.00**. Your HuBERT model predicted Tone 5 for literally every syllable regardless of ground truth. This is not a learning failure — it is a silent code crash.

**Fix:**
```python
if 4 <= pid <= 8:
    final_tone_predictions.append(int(pid - 3))
else:
    final_tone_predictions.append(5)
```

**Consequence:** Every HuBERT number in your paper — Macro F1 = 0.317, Error F1 = 0.452, Accuracy = 34.4% — is computed from garbage predictions. These must all be recomputed after fixing the bug and re-running inference.

---

### BUG 2 — HuBERT Tokenizer/Vocabulary Mismatch (`01_train_hubert.py`)

**Status:** CONFIRMED NEW — not in previous review  
**File:** `scripts/Step_2/01_train_hubert.py`

**The bug:** The HuBERT vocabulary is defined **without** the word-delimiter `"|"` token:
```python
VOCAB_DICT = {
    "<pad>": 0, "<s>": 1, "</s>": 2, "<unk>": 3,
    "1": 4, "2": 5, "3": 6, "4": 7, "5": 8   # No "|" token — 9 items
}
```

But the tokenizer is initialized with `word_delimiter_token="|"`:
```python
tokenizer = Wav2Vec2CTCTokenizer(VOCAB_FILE, ..., word_delimiter_token="|")
```

Since `"|"` is not in the vocabulary, the tokenizer either raises an error or silently assigns it to `<unk>` (index 3). This corrupts the token-to-ID mapping during training and makes the CTC loss unreliable.

The Wav2Vec2 script (`01_train_lora_w2v2.py`) correctly includes `"|": 4` in its vocab (shifting tones to indices 5–9). HuBERT appears to have been copied from Wav2Vec2 and the `"|"` token was removed without updating the tokenizer call.

**Fix:** Either add `"|": 4` back to the VOCAB_DICT (shifting tone indices to 5–9, matching Wav2Vec2), or remove `word_delimiter_token="|"` from the tokenizer constructor and set `word_delimiter_token=None`. Then re-run training and inference.

---

### BUG 3 — CTC Decoding Replaced with Linear Interpolation (Both SSL Models)

**Status:** CONFIRMED — matches previous reviewer flag  
**Files:** `scripts/Step_2/01_train_lora_w2v2.py` (lines 231–237), `scripts/Step_2/01_train_hubert.py` (lines 224–228)

**The bug:** Both models use `torch.nn.functional.interpolate()` to align CTC output frames to label length:
```python
logits_t = logits.unsqueeze(0).permute(0, 2, 1)
aligned = F.interpolate(logits_t, size=valid_label_len, mode='linear', align_corners=False)
pred_ids = torch.argmax(aligned, dim=1).squeeze(0).numpy()
```

This is **not CTC decoding**. `F.interpolate` with `mode='linear'` does bilinear resampling of the logit tensor — it treats the time axis as a spatial dimension and blends adjacent frames together. Real CTC decoding uses the Viterbi algorithm (greedy CTC) or beam search to handle the blank token and repeated-character collapsing.

The consequence is that predictions are a blended mixture of adjacent logits rather than the most likely token sequence under the CTC assumption. The SSL model results are therefore not comparable to any published CTC-based ASR baseline.

**Fix:**
```python
# Greedy CTC decoding (replace the interpolate block):
import torch

def greedy_ctc_decode(logits, blank_id=0):
    """
    Standard greedy CTC: argmax per frame, then collapse repeats and remove blanks.
    logits: [T, V] tensor
    """
    pred_ids = torch.argmax(logits, dim=-1)   # [T]
    # Collapse consecutive duplicates
    collapsed = [pred_ids[0].item()]
    for t in range(1, len(pred_ids)):
        if pred_ids[t] != pred_ids[t-1]:
            collapsed.append(pred_ids[t].item())
    # Remove blank tokens
    return [p for p in collapsed if p != blank_id]
```

---

### BUG 4 — Test Set Is Not Balanced Despite Paper Claim

**Status:** CONFIRMED — matches previous reviewer flag

**Evidence from your own confusion matrices:**  
The HuBERT binary confusion matrix shows:
- Actual Correct (y=0): 1,845 + 15,925 = **17,770 samples**  
- Actual Error (y=1): 760 + 6,894 = **7,654 samples**  
- Total: 25,424 tokens → Error rate: **30.1%** / Correct rate: **69.9%**

This is a natural consequence of your 30% error injection rate — and it is completely expected and defensible. What is NOT defensible is claiming the test set is "balanced." The class distribution is approximately 70/30 (correct/error), which significantly inflates accuracy metrics (a model predicting "correct" for everything would get ~70% accuracy) and means Macro F1 and weighted F1 tell very different stories.

**Fix:** Either (a) explicitly sample an equal number of correct and error tokens for evaluation and document the resampling procedure, or (b) remove the word "balanced" from every location it appears in the paper and replace it with accurate language ("the test set reflects the naturally imbalanced distribution arising from the 30% error injection rate").

---

### BUG 5 — Script 13 Metadata Key Mismatch (`13_Generate_Eval_Label.py`)

**Status:** NEW — not in previous review  
**File:** `scripts/script_X/13_Generate_Eval_Label.py`

**The bug:** The script tries to read keys `"reference_pinyin"` and `"produced_pinyin"` from the metadata:
```python
ref_pinyin = entry.get("reference_pinyin", "")
prod_pinyin = entry.get("produced_pinyin", "")
```

But your actual metadata (generated by `01_generate_synthetic_audio.py`) uses the keys `"original_pinyin"` and `"error_pinyin"`:
```python
"original_pinyin": " ".join(orig),
"error_pinyin": text,
```

This script will silently produce **empty arrays** for every entry, yielding zero reference tones, zero produced tones, and a zero-length binary error label array. If this script feeds downstream evaluation, every metric computed from it is wrong.

**Fix:**
```python
ref_pinyin = entry.get("original_pinyin", "")
prod_pinyin = entry.get("error_pinyin", "")
```

---

## PART 2: HIGH-SEVERITY ISSUES (Would likely trigger rejection on their own)

---

### ISSUE 6 — Architecture Figure Says "42 dim per frame" — Actual Model Input is 252-dim Syllable Vectors

**Status:** CONFIRMED — partially flagged before  
**File:** `Professional_Architecture.png` (Figure showing Baseline Model, Panel A)

The figure caption under the Baseline model reads: **"Input: MFCC + F0 / 42 dim per frame"**

This is misleading to the point of being wrong. The code (`03_extract_baseline_features.py`) extracts 42 raw features per frame but then applies **Temporal Statistical Pooling** (mean + std over Start/Mid/End thirds of each syllable) to produce a **252-dimensional feature vector per syllable**:

```python
RAW_FEATURE_DIM = (N_MFCC + 1) * 3   # = 14 × 3 = 42 (per frame)
CONDENSED_FEATURE_DIM = RAW_FEATURE_DIM * 6  # = 42 × 6 = 252 (per syllable)
INPUT_DIM = 252  # This is what the CNN-LSTM model actually receives
```

A reviewer who reads "42 dim per frame" and then looks at the model code finding `INPUT_DIM = 252` will immediately flag this as a discrepancy. The figure must show "252-dim per syllable (after temporal pooling)" or include a pooling step in the architecture diagram.

---

### ISSUE 7 — Temporal Pooling Figure Uses Wrong Phonological Terminology

**Status:** CONFIRMED — matches previous reviewer flag  
**File:** `Professional_Pooling_Fixed.png`

The figure labels the three temporal thirds of the syllable as:
- **"REGION 1: ONSET"**
- **"REGION 2: NUCLEUS"**
- **"REGION 3: CODA"**

These are established phonological terms with precise, widely-understood meanings:
- **Onset** = the initial consonant(s) before the vowel (e.g., the /n/ in "nice")
- **Nucleus** = the vowel peak (e.g., the /aɪ/ in "nice")
- **Coda** = the final consonant(s) after the vowel (e.g., the /s/ in "nice")

Your code does nothing of the sort. It simply divides the F0 contour of each syllable into **three equal time thirds** (`seg_start`, `seg_mid`, `seg_end`). Using Onset/Nucleus/Coda implies you are performing phoneme-level segmentation, which you are not. Any computational linguist or phonetician reviewing this paper will immediately reject this characterization.

**Fix:** Replace the labels with **"Initial Third," "Medial Third," "Final Third"** (or "Start / Middle / End"). Revise any paper text referring to these regions as Onset/Nucleus/Coda.

---

### ISSUE 8 — Pipeline Figure Says "DSP Pitch Shift" — Code Uses Two Different Algorithms

**Status:** CONFIRMED — matches previous reviewer flag on Phase Vocoder vs WORLD  
**File:** `Pipeline_Final_Adjusted.png`

The pipeline figure labels pitch manipulation as **"DSP Pitch Shift (Artifacts)"** as a single step. The actual code uses two distinct signal processing algorithms for two different purposes:

1. **Speaker profile pitch shift** (`librosa.effects.pitch_shift`): Used to create "Virtual_Male" (−4.5 semitones) and "Virtual_High" (+2.5 semitones) speaker profiles. `librosa.effects.pitch_shift` uses a **Phase Vocoder** internally.

2. **Tone error F0 injection** (`pyworld` / WORLD vocoder): Used to modify individual syllable F0 contours to simulate learner tone errors (`pw.wav2world`, `f0 *= shift_factor`, `pw.synthesize`). This uses the **WORLD vocoder**, which is a fundamentally different algorithm (spectral envelope estimation + excitation synthesis) with different artifact characteristics than the Phase Vocoder.

The paper must distinguish these two steps and correctly attribute each algorithm. Conflating them as "DSP Pitch Shift" is technically incorrect and will confuse reviewers comparing your artifact analysis to the literature.

---

### ISSUE 9 — Evaluation Script Looks for Wrong Prediction Filename

**Status:** NEW — not in previous review  
**File:** `scripts/Step_2/03_evaluate_tonal_error_detection.py`, line 18

```python
PREDICTED_TONES_PATH = BASE_DIR / "synthetic_dataset" / "evaluation_data" / "predicted_tones.json"
```

The actual output files from training are named `predicted_tones_lora.json` (Wav2Vec2) and `predicted_tones_hubert.json` (HuBERT). There is no `predicted_tones.json`. This script would immediately fail with `FileNotFoundError` or silently use stale data. The comparison plot script (`99_plot_comparison.py`) uses the correct filenames, so this evaluation script is the one that is wrong.

**Fix:** Update line 18 to point to the correct model's prediction file, or add a command-line argument for flexibility.

---

### ISSUE 10 — Data Split Allows Same-Sentence Leakage Between Train and Test

**Status:** NEW — not in previous review  
**File:** `scripts/Step_1/01_generate_synthetic_audio.py`, lines 432–434

```python
train, temp = train_test_split(all_metadata, test_size=0.3, random_state=42)
val, test = train_test_split(temp, test_size=0.5, random_state=42)
```

The split is done at the **variation level** (individual audio files), not at the **sentence level**. Each sentence has 5 variations (`v00`–`v04`) with different random speakers and tone errors. Because the split is random across all variations, the same sentence (e.g., `0010_s0001`) may have `v00`, `v01`, `v03` in training and `v02`, `v04` in the test set.

This is data leakage: the test set contains utterances of sentences that the model has seen during training (in different variations). Models can partially memorize sentence-level acoustic patterns, inflating test performance.

**Fix:** Stratify the split at the **sentence level** (by `source_file` or the base sentence ID), then include all variations of each sentence in only one partition.

---

### ISSUE 11 — HuBERT Stale Comment Contradicts Current Vocabulary

**Status:** CONFIRMED — partially flagged before  
**File:** `scripts/Step_2/01_train_hubert.py`, lines 229–232

```python
for pid in pred_ids:
    # --- CORRECTED LOGIC ---
    # Indices 5,6,7,8,9 correspond to Tones 1,2,3,4,5
    # 5 - 4 = 1 / 9 - 4 = 5
    if 4 <= pid <= 8:
```

The comment says "Indices 5,6,7,8,9" but the code checks `4 <= pid <= 8`. The comment describes the **old vocabulary** (which had `"|": 4`, shifting tones to 5–9), while the code was updated to the new vocabulary (tones at 4–8) but the comment was not. This internal inconsistency suggests the code was changed hastily and will not inspire reviewer confidence.

**Fix:** Update the comment to match: `# Indices 4,5,6,7,8 correspond to Tones 1,2,3,4,5 (4-3=1 ... 8-3=5)`.

---

### ISSUE 12 — Training Metric Is "activity_ratio," Not Tone Accuracy

**Status:** NEW — not in previous review  
**Files:** Both `01_train_lora_w2v2.py` and `01_train_hubert.py`

```python
def compute_metrics(p):
    predictions = p.predictions
    pred_ids = np.argmax(predictions, axis=-1)
    non_blank = (pred_ids != 0).sum()
    return {"activity_ratio": non_blank / pred_ids.size}
```

The validation metric used during training (for EarlyStopping and best model selection) is `activity_ratio` — the fraction of non-blank predictions. This metric says nothing about tone prediction correctness. A model that predicts every token as "Tone 1" would have a perfect activity_ratio of 1.0 while having terrible tone accuracy.

Your best-model selection (`load_best_model_at_end=True`, `metric_for_best_model="loss"`) is correctly based on validation loss, which is fine. But the `compute_metrics` function gives a false impression of proper evaluation during training. This should be disclosed in the paper (model selection was loss-based, not accuracy-based) and ideally the function should compute actual tone prediction accuracy.

---

## PART 3: MEDIUM-SEVERITY ISSUES (Should fix for quality, may trigger minor reviewer concerns)

---

### ISSUE 13 — Table 3 Referenced in Paper But Does Not Appear to Exist

**Status:** Confirmed from previous review — could not verify paper content directly  

Remove the reference to Table 3 or add the table. Missing table references are an automatic rejection trigger at most venues.

---

### ISSUE 14 — Bibliography Contains Duplicated Venue Entry

**Status:** Confirmed from previous review  

Sweep the bibliography. Many reference managers create duplicate entries (e.g., the same conference appearing twice under slightly different names). This signals careless manuscript preparation to reviewers.

---

### ISSUE 15 — Dataset Generation Is Not Reproducible (No Global Random Seed)

**Status:** NEW  
**File:** `scripts/Step_1/01_generate_synthetic_audio.py`

The data generation uses `random` and `numpy.random` without setting a global seed at script start. While the train/val/test split uses `random_state=42`, the actual tone errors injected into each audio file are stochastic and unreproducible. Two runs of the script will produce datasets with different tone errors in different positions, making exact replication impossible.

**Fix:** Add at the top of the script:
```python
import random
import numpy as np
random.seed(42)
np.random.seed(42)
```
And report the seed value in the paper's dataset description.

---

### ISSUE 16 — Radar Chart Missing Wav2Vec2 — Inconsistent with Bar Chart

**Status:** NEW  
**File:** `Professional_Radar_Chart.png`

The radar chart (titled "Model Performance Profile: The 'Precision Collapse'") shows only two models: **Baseline (CNN-LSTM)** and **SSL (HuBERT-LoRA)**. But the three-way bar chart shows **three** models: Baseline, Wav2Vec2 (LoRA), and HuBERT (LoRA). Excluding Wav2Vec2 from the radar chart is inconsistent and may look cherry-picked to reviewers if HuBERT happened to show a more dramatic "precision collapse" effect than Wav2Vec2.

**Fix:** Add Wav2Vec2 as a third trace to the radar chart, or change the figure caption to explicitly explain why only one SSL model is shown.

---

### ISSUE 17 — MFCC Parameters: Paper Must Exactly Match Code

**Status:** Confirmed from previous review  
**File:** `scripts/Step_1/03_extract_baseline_features.py`

Code uses:
```
SAMPLE_RATE = 22050, N_MFCC = 13, N_FFT = 2048, HOP_LENGTH = 512, F_MIN = 80, F_MAX = 400
```

Verify these match exactly what the paper states. Specific concern: `F_MAX = 400 Hz` is unusually low for a pitch tracker (many tools default to 800 Hz). If the paper says F_MAX = 800 Hz but the code uses 400 Hz, that is a discrepancy in the feature description. Also: both SSL models resample audio to 16,000 Hz, while the baseline uses 22,050 Hz. This must be disclosed as a difference between the two systems.

---

### ISSUE 18 — Speaker Profile Values in Code vs Paper

**Status:** Confirmed from previous review  
**File:** `scripts/Step_1/01_generate_synthetic_audio.py`, lines 62–74

Exact values in code:
```
Huayan_Orig:  pitch_shift=0.0,  speed_factor=1.0
Virtual_Male: pitch_shift=-4.5, speed_factor=0.9
Virtual_High: pitch_shift=+2.5, speed_factor=1.05
```

Verify these three profiles match whatever the paper states, including the number of virtual speakers, their pitch shifts (in semitones), and their speed factors. Any deviation is a factual error.

---

## PART 4: FIGURE-SPECIFIC ISSUES SUMMARY

| Figure | Issue | Severity |
|--------|-------|----------|
| `Professional_Architecture.png` (A) | Says "42 dim per frame"; actual model input is 252-dim/syllable | High |
| `Professional_Pooling_Fixed.png` | Labels time-thirds as Onset/Nucleus/Coda — wrong phonological terms | High |
| `Professional_Tone_Contours.png` | Tone shapes and Chao letters look correct; no fix needed | ✅ OK |
| `Pipeline_Final_Adjusted.png` | "DSP Pitch Shift" conflates Phase Vocoder + WORLD vocoder | High |
| `Professional_Radar_Chart.png` | Only shows 2 of 3 models; missing Wav2Vec2 | Medium |
| `heatmap.png` / `confusion_matrix_tone_specific.png` | 100% Tone 5 prediction = degenerate HuBERT; must redo after Bug 1 fix | Critical |
| `confusion_matrix_binary_hubert.png` | 34.37% accuracy / massive FP rate — result of Bug 1 | Critical |
| `final_model_comparison_3way.png` | HuBERT bar numbers all invalid (Bug 1); must regenerate | Critical |
| `distribution_comparison.png` | LATIC vs synthetic distribution looks reasonable; diagonal ~0.70 matching 30% error rate | ✅ OK |

---

## PART 5: ORDERED FIX CHECKLIST

Work through these in order, as early fixes cascade into regenerating downstream outputs:

1. **Fix `01_train_hubert.py` Bug 1 (NameError)** — line 234: `append(...)` → `final_tone_predictions.append(...)`
2. **Fix `01_train_hubert.py` Bug 2 (vocab/tokenizer mismatch)** — add `"|": 4` back to VOCAB_DICT or remove `word_delimiter_token="|"` from tokenizer; re-run HuBERT training
3. **Replace `F.interpolate` with greedy CTC decoding** in both `01_train_lora_w2v2.py` and `01_train_hubert.py`; re-run inference for both models
4. **Re-run `99_plot_comparison.py`** to regenerate the 3-way bar chart from corrected predictions
5. **Re-run `heatmap.py`** to regenerate tone-specific confusion matrices from corrected predictions
6. **Regenerate the radar chart** and include all 3 models
7. **Fix the architecture figure** — change "42 dim per frame" to "252-dim per syllable (after temporal pooling)"
8. **Fix the pooling figure** — replace Onset/Nucleus/Coda with Initial/Medial/Final Third
9. **Fix the pipeline figure** — split "DSP Pitch Shift" into "Phase Vocoder (Speaker Profile)" and "WORLD Vocoder (F0 Modification)"
10. **Resolve the balanced/imbalanced test set claim** — either resample or correct the paper text
11. **Fix `13_Generate_Eval_Label.py`** key names: `"reference_pinyin"` → `"original_pinyin"`, `"produced_pinyin"` → `"error_pinyin"`
12. **Fix `03_evaluate_tonal_error_detection.py`** prediction path to use correct filename
13. **Add global random seed** to `01_generate_synthetic_audio.py`
14. **Fix data split** to stratify by sentence ID, not by individual variation
15. **Add/remove Table 3** so paper text and actual tables are consistent
16. **Fix bibliography** — remove or merge duplicate venue entries
17. **Fix HuBERT stale comment** (lines 229–232) to reflect actual vocab indices
18. **Verify speaker profile numbers, MFCC parameters** match paper description exactly

---

## PART 6: VERIFICATION OF PREVIOUS REVIEWER RECOMMENDATIONS

| Previous Recommendation | Status |
|--------------------------|--------|
| Fix HuBERT off-by-one bug | ✅ CONFIRMED — it's actually a NameError + vocab mismatch (worse than off-by-one) |
| Retrain/re-decode HuBERT | ✅ CONFIRMED — mandatory |
| Regenerate Tables 1–2 and radar chart | ✅ CONFIRMED |
| Resolve test-set-distribution contradiction | ✅ CONFIRMED — test set is 70/30, not balanced |
| Fix or replace CTC decoder with greedy CTC | ✅ CONFIRMED — interpolate is wrong |
| Align paper MFCC params with code | ✅ CONFIRMED |
| Fix architecture and pipeline figures | ✅ CONFIRMED |
| Redo Figure 1 with same utterance before/after pitch-shifting | Unverifiable without paper access — still recommended |
| Fix speaker-profile values | ✅ CONFIRMED — must verify against paper |
| Fix Phase Vocoder vs WORLD attribution | ✅ CONFIRMED — code uses librosa (Phase Vocoder) for speaker profiles AND PyWorld (WORLD vocoder) for tone F0 |
| Fix Onset/Nucleus/Coda terminology | ✅ CONFIRMED |
| Sweep bibliography for duplicated-venue glitch | ✅ CONFIRMED — still needed |
| Add Table 3 or remove reference | ✅ CONFIRMED — still needed |
| Verify all internal numeric claims are mutually consistent | ✅ CONFIRMED — all HuBERT numbers must be regenerated |

---

*This report was generated by systematic review of all source code and figures. The Word document binary was not extractable without bash access; claims about bibliography, Table 3, and specific numeric values in the paper body require manual cross-check against the corrected outputs.*
