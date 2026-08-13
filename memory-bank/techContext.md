# Tech Context

## Environment
- Python 3.9+ (tested 3.10), Windows dev machine (PowerShell loops in Step_4 README; hardcoded CUDA/cuDNN paths in Step_1/01: CUDA v12.9, cuDNN v9.15). A `scripts/venv/` exists locally (not portable).
- GPU ≥16 GB VRAM recommended for SSL training; Step_1 generation: hours on CPU, ~30–60 min on GPU (CONCURRENCY_LIMIT=12).
- Core deps: torch/torchaudio ≥2.1, transformers ≥4.38, peft ≥0.10, datasets ≥2.18, librosa ≥0.10.1, pyworld ≥0.3.4, soundfile, scipy, sklearn, pandas, matplotlib, seaborn, PyMuPDF (script_X/pdf.py only). Piper TTS installed separately; model files in `scripts/piper_zh-cn_model/` (only present in the LATIC_Synthetic_Generator repo — copy if needed here).

## Pretrained checkpoints
- Wav2Vec2: `jonatasgrosman/wav2vec2-large-xlsr-53-chinese-zh-cn` (24 layers, large).
- HuBERT: `TencentGameMate/chinese-hubert-base` (12 layers, base — note: paper calls it "massive"/"gigant-scale"; it is a base model, ~95M params).

## Training hyperparameters (from code — trust code over paper)
| | value |
|---|---|
| Baseline | Adam lr 1e-4, batch 16, 20 epochs, CNN 64→128 k=3, BiLSTM 2 layers × 128 hidden (HIDDEN_DIM=128), dropout 0.3, weighted CE, seed 42 |
| W2V2-LoRA | LoRA r=32 α=64 dropout 0.1 on q/k/v/out proj; last 2 encoder layers unfrozen; lm_head re-init N(0, 0.02); CTC; lr 1e-4, batch 16, grad-accum **1** (paper says 2), 10 epochs, warmup ratio 0.1, BF16/FP16 auto |
| HuBERT-Binary | LoRA r=8 α=16 dropout 0.1; binary head, weighted CE (1.0 / 2.33 ≈ 0.70/0.30); lr 2e-5, batch 16, 15 epochs |

## Data constants
- Synthetic: 22,050 Hz mono 16-bit; SSL input resampled to 16,000 Hz. MFCC: n_fft 2048, hop 512, 13 coefs; F0 range 80–400 Hz.
- Corpus sizes: 12,895 utterances total; test = 1,934 utterances / ~25,350 tone-bearing tokens (Table 1 footnote uses 24,965 — inconsistent counts in paper); train ~9.0k, val ~1.9k.
- LATIC: 2,579 utterances, ~4 h, 4 speakers (0010–0013), 33,788 tone-bearing syllables, real TER 7.62%.

## Canonical results (v4.3 paper — CURRENT; multi-seed where stable)
_All numbers below VERIFIED cell-by-cell against the v4.3 docx tables on 2026-07-12 (document in hand, not just the changelog)._
Synthetic test (Table 1): Baseline 65.0 ± 0.2% / 0.611 ± 0.001 / 0.486 ± 0.003; LoRA-HuBERT-**Binary** 73.9 ± 0.2% / 0.702 ± 0.003 / 0.598 ± 0.004 (100% coverage; CM 13,630/3,840/2,655/4,840); LoRA-W2V2 (CTC) 38.97% / 0.3877 / 0.4226 (single seed).
Real LATIC zero-shot (Table 3, pooled): Baseline 56.3 ± 1.1% / 0.422 ± 0.003; W2V2 50.76% / 0.4236; HuBERT-Binary 63.6 ± 4.6% / 0.459 ± 0.019. Majority-class null ≈ 0.48 Macro-F1.
Calibration (Table/Fig, LOSO fold means): raw 0.413/0.436 → pool-prior-corrected 0.486/0.487 → oracle 0.505/0.511 (baseline/HuBERT).
Label efficiency (Table 4; budgets n ∈ {0, 42, 85, 170, 340, 680} real utterances): scratch ≥ finetune at every aggregate budget; n=680: baseline 0.528 ± 0.027 (scratch) vs 0.517 ± 0.026; HuBERT 0.501 ± 0.032 vs 0.477 ± 0.048. Zero-shot LOSO fold means 0.413 ± 0.041 / 0.436 ± 0.039. Matched pairs: 32/60, 22/38 for scratch.
Tone-2 forensics (Table 2): Wav2Vec2, n=2,847 intended-T2 syllables — decoded 71.1% T4, 28.9% T1, 0% T2/T3.
Legacy (superseded, do not cite): HuBERT-CTC 0.4095 @28.5% coverage; old README real-domain table.

## Known discrepancies — STATUS 2026-07-12: items 1–5 RESOLVED in v4.3 (HuBERT-Binary narrative integrated; LoRA r=8/α=16 stated correctly; figure captions fixed; token count 24,965 canonical; figures regenerated). Item 6 (Step_3 legacy ckpt default, old repo numbering) remains a code-hygiene nit. README table still shows old numbers — update before public release. Original list kept for history:
1. **HuBERT architecture:** paper describes CTC HuBERT with blank-collapse footnote; current `Step_2/03_train_hubert.py` is a binary-classification rewrite (no CTC) that reportedly reaches 0.703 Macro-F1. The paper's central "baseline beats SSL" claim is weakened by this result — narrative needs updating or the result needs verification.
2. **HuBERT LoRA config:** paper says r=32/α=64 for both SSL models; code/README use r=8/α=16 for HuBERT.
3. **Paper-internal:** Figure 4 caption says LoRA on "final four transformer layers"; methodology says last two unfrozen. Token counts 25,350 vs 24,965. Typos: "gigaint-scale", broken "#x2013;" entity in contributions, "Refrences" folder name.
4. **Title drift:** README/BibTeX say "Data-Extended"; paper title says "Data-Efficient". User refers to a "TED_v4.3" docx that does not exist in either repo — `paper/Leveraging_Synthetic_Mandarin_Speech_TED.docx` is the latest on disk.
5. **W2V2 grad accumulation:** paper says steps=2; code uses `gradient_accumulation_steps=1`. **"Noisy Channel" profile:** paper lists it as a third virtual-speaker profile; code instead applies random additive noise (amp ≤ 0.002) across generated audio — there are only 3 pitch/speed profiles.
6. Step_3 default HUBERT_CKPT points at `lora_hubert_5class` (legacy CTC) while training now produces `lora_hubert_binary` — README's Step-2 script numbering (04/05/06) matches this repo, but old numbering (01/02/03/98) survives in LATIC_Synthetic_Generator.
