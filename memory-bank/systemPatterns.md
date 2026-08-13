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
