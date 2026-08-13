# Full Re-Run Checklist
## Why everything must be re-run in order

Two fixes to `01_generate_synthetic_audio.py` invalidate all existing data and models:
1. **Random seed added** — old WAV files were generated non-reproducibly; new run will produce a different (but now reproducible) dataset
2. **Sentence-level split** — old metadata JSONs used a leaky variation-level split; all models trained on them inherited the leakage

Figures must come **last** because they read from trained model prediction files.

---

## Execution Order

### PHASE 0 — Skip (already valid)
- [x] `scripts/Step_1/00_extract_latic_tone_confusion.py`
  - LATIC corpus unchanged; `tone_confusion_matrix.json` is correct — do NOT re-run

---

### PHASE 1 — Regenerate Dataset
- [ ] `python scripts/Step_1/01_generate_synthetic_audio.py`
  - Generates new WAV files + metadata with seed=42 and sentence-level split
  - **Deletes old audio and metadata — this is intentional**
  - Expected output: `synthetic_dataset/audio/train|val|test/` + `metadata/*.json`

- [ ] `python scripts/Step_1/02_validate_tone_distribution.py`
  - Verifies new synthetic distribution matches LATIC target
  - Expected output: `synthetic_dataset/validation_plots/distribution_comparison.png`
  - **Check:** diagonal values in synthetic matrix should be ~0.70 (matching 30% error rate)

---

### PHASE 2 — Rebuild Features
- [ ] `python scripts/Step_1/03_extract_baseline_features.py`
  - Extracts 252-dim temporal pooling features for all new train/val/test samples
  - Expected output: `synthetic_dataset/features/baseline_enhanced/train|val|test/*.npy`
  - **Old .npy files are stale — this overwrites them**

---

### PHASE 3 — Retrain All Models

- [ ] `python scripts/Step_2/01_train_baseline_model.py`
  - CNN-LSTM baseline on new features
  - Expected output: `synthetic_dataset/models/baseline_sequence_tagger/best_model.pt`
  - Expected output: `synthetic_dataset/results/baseline_sequence_tagger/metrics_final_weighted.json`

- [ ] `python scripts/Step_2/02_train_lora_w2v2.py`
  - Wav2Vec2 + LoRA with greedy CTC decoding (fix active)
  - Expected output: `synthetic_dataset/models/lora_unfrozen/final_best/`
  - Expected output: `synthetic_dataset/evaluation_data/predicted_tones_lora.json`

- [ ] `python scripts/Step_2/03_train_hubert.py`
  - HuBERT + LoRA — vocab fixed, NameError fixed, greedy CTC active
  - Expected output: `synthetic_dataset/models/lora_hubert_5class/final_best/`
  - Expected output: `synthetic_dataset/evaluation_data/predicted_tones_hubert.json`

---

### PHASE 4 — Evaluate All Models

- [ ] `python scripts/Step_2/04_evaluate_baseline_balanced.py`
  - Evaluates baseline on test set; prints class distribution + Macro F1
  - Expected output: `synthetic_dataset/results/baseline_balanced/confusion_matrix_balanced.png`
  - Expected output: `synthetic_dataset/results/baseline_balanced/metrics_final_weighted.json`

- [ ] `python scripts/Step_2/05_evaluate_tonal_error_detection.py predicted_tones_lora.json`
  - Evaluates Wav2Vec2 predictions against ground truth
  - Expected output: `synthetic_dataset/results/final_ted/results_ted_predicted_tones_lora.json`

- [ ] `python scripts/Step_2/05_evaluate_tonal_error_detection.py predicted_tones_hubert.json`
  - Evaluates HuBERT predictions against ground truth
  - Expected output: `synthetic_dataset/results/final_ted/results_ted_predicted_tones_hubert.json`

- [ ] `python scripts/Step_2/06_statistical_significance.py`
  - McNemar's test: Baseline vs Wav2Vec2 and Baseline vs HuBERT
  - Expected output: p-values printed to console — record these for the paper

---

### PHASE 5 — Generate All Figures (run AFTER Phase 4)

- [ ] `python scripts/script_X/regenerate_architecture_figure.py`
  - Produces corrected `Professional_Architecture.png` (252-dim label, greedy CTC in diagram)

- [ ] `python scripts/script_X/regenerate_pooling_figure.py`
  - Produces corrected `Professional_Pooling_Fixed.png` (Initial/Medial/Final Third terminology)

- [ ] `python scripts/script_X/gen_plot.py`
  - Produces corrected `Pipeline_Final_NoOverflow.png` (Phase Vocoder + WORLD Vocoder labels)

- [ ] `python scripts/script_X/03_plot_comparison.py`
  - Reads trained model outputs → produces:
    - `final_model_comparison_3way.png` (bar chart, all 3 models)
    - `Professional_Radar_Chart.png` (radar chart, all 3 models — Wav2Vec2 now included)

- [ ] `python scripts/script_X/heatmap.py`
  - Produces tone-specific confusion matrix from HuBERT predictions
  - **After the HuBERT fix, this should no longer show 100% Tone 5**

- [ ] `python scripts/script_X/spectogram.py`
  - Produces artifact spectrogram comparison (before/after pitch shift)
  - Verify both spectrograms are from the same utterance (Figure 1 consistency)

---

### PHASE 6 — Fix Word Document (run LAST)

- [ ] `python fix_paper_docx.py`
  - Auto-fixes terminology in Word doc
  - Produces `...FIXED.docx` and `docx_fix_report.txt`
  - Read the report and check all items it flags

- [ ] **Manual edits in `...FIXED.docx`:**
  - [ ] Update Table 1 with new Baseline metrics from Phase 4
  - [ ] Update Table 2 with new Wav2Vec2 + HuBERT metrics from Phase 4
  - [ ] Add Table 3 **or** delete every reference to it
  - [ ] Update McNemar p-values from Phase 4
  - [ ] Fix bibliography: remove duplicate venue entries
  - [ ] Verify MFCC params in text match code exactly:
        `sr=22050, n_mfcc=13, n_fft=2048, hop_length=512, F_min=80 Hz, F_max=400 Hz`
  - [ ] Verify speaker profiles in text match code exactly:
        `Original: 0.0 semitones / 1.0×speed`
        `Virtual Male: −4.5 semitones / 0.9×speed`
        `Virtual High: +2.5 semitones / 1.05×speed`
  - [ ] Add sentence about greedy CTC decoding in SSL section
  - [ ] Add sentence about sentence-level split and random seed=42 in dataset section
  - [ ] Confirm "balanced" claim is removed wherever it appeared

---

## Quick Sanity Checks After Each Phase

| After | Check |
|-------|-------|
| Phase 1 | `synthetic_dataset/metadata/train_metadata.json` exists and has >0 entries |
| Phase 1 | No sentence ID appears in both `train_metadata.json` AND `test_metadata.json` |
| Phase 2 | `.npy` files exist under `features/baseline_enhanced/train/`, `val/`, `test/` |
| Phase 3 | `predicted_tones_lora.json` and `predicted_tones_hubert.json` both exist |
| Phase 3 | HuBERT predictions are NOT all-5 — verify: `python -c "import json; d=json.load(open('synthetic_dataset/evaluation_data/predicted_tones_hubert.json')); print(set(d))"` — should show multiple tone values |
| Phase 4 | `heatmap.png` no longer shows 100% Tone 5 column |
| Phase 5 | Radar chart shows 3 traces, not 2 |
| Phase 5 | Architecture figure says "252-dim per syllable" |
| Phase 5 | Pooling figure says "Initial/Medial/Final Third" |
