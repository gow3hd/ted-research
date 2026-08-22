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
| W2V2-LoRA | LoRA r=32 α=64 dropout 0.1 on q/k/v/out proj; ~~last 2 encoder layers unfrozen~~ **FALSE — corrected 2026-08-14: `get_peft_model()` re-freezes every non-`lora_` param, so the unfreeze at `02`:222-225 is nullified and those layers were NEVER trained. Only LoRA + lm_head were fitted. Fix the paper's Methods.**; lm_head re-init N(0, 0.02); CTC; lr 1e-4, batch 16, grad-accum **1** (paper says 2), 10 epochs, warmup ratio 0.1, BF16/FP16 auto |
| HuBERT-Binary | LoRA r=8 α=16 dropout 0.1; binary head, weighted CE (1.0 / 2.33 ≈ 0.70/0.30); lr 2e-5, batch 16, 15 epochs |

## Data constants
- Synthetic: 22,050 Hz mono 16-bit; SSL input resampled to 16,000 Hz. MFCC: n_fft 2048, hop 512, 13 coefs; F0 range 80–400 Hz.
- Corpus sizes: 12,895 utterances total; test = **1,935 utterances / 24,965 tone-bearing tokens**;
  train ~9.0k, val ~1.9k. **Corrected 2026-08-18 (was 1,934 / ~25,350):** `len(test_metadata.json)`
  = 1935 with zero empty `ref_tones`, those records sum to exactly 24,965 tokens, and
  `recomputed_tables.json` independently records `"utterances": 1935`. The 1,934 figure was
  12,895 × 0.15 = 1,934.25 — an arithmetic estimate written instead of a count. 24,965 was already
  canonical; the "inconsistent counts" note is retired.
- LATIC: 2,579 utterances, ~4 h, 4 speakers (0010–0013), 33,788 tone-bearing syllables, real TER 7.62%.

## Canonical results (CURRENT — carried into v4.4; multi-seed where stable)
_All numbers below VERIFIED cell-by-cell against the v4.3 docx tables on 2026-07-12 (document in hand, not just the changelog)._
Synthetic test (Table 1): Baseline 65.0 ± 0.2% / 0.611 ± 0.001 / 0.486 ± 0.003 (UNAFFECTED).
**LoRA-HuBERT-Binary — batch-1 rescore COMPLETE 2026-08-15 (all 3 seeds).** Per-seed macro-F1:
seed 42 **0.7094** (acc 0.7459 / errF1 0.6065), seed 123 **0.7119** (0.7474 / 0.6107), seed 456
**0.7064** (0.7420 / 0.6042). All n=24,965, coverage 100%, distinct adapter md5s.
- **VERIFIED 3-seed aggregate (2026-08-15, all seeds stamped batch-1): macro-F1
  0.7093 ± 0.0022, acc 0.7451 ± 0.0023, errF1 0.6071 ± 0.0027. QUOTABLE — this is the value
  that goes in Table 1 and the abstract.** 3/3 distinct checkpoint md5s
  (42 `3becbe0b`, 123 `1d7a58c1`, 456 `b203a33b`); `aggregate_summary.json` carries a single
  variant and no MIXED flag.
- Published **0.702 ± 0.003 is SUPERSEDED** (biased low ~0.007). Correction is near-uniform per
  seed (+0.0064 / +0.0068 / +0.0076), so the padding bias was mostly a LEVEL shift, not a spread
  inflation — the old ± was roughly right for the wrong reason. Do not describe the published ±
  as "batch composition masquerading as seed variance"; it was a biased mean with a similar spread.
**LoRA-W2V2 (CTC) — published 38.97% / 0.3877 is INVALID** (global-position alignment of a length-grouped dump). Correct per-utterance value: **acc 0.7877 / macro-F1 0.7661 / errF1 0.6952 @ 99.5% coverage**, single seed. W2V2 is the STRONGEST synthetic model, not a collapsing one — this inverts Table 1.
Real LATIC zero-shot (Table 3, pooled): Baseline 56.3 ± 1.1% / 0.422 ± 0.003; W2V2 50.76% / 0.4236; HuBERT-Binary 63.6 ± 4.6% / 0.459 ± 0.019. Majority-class null ≈ 0.48 Macro-F1.
Calibration (Table/Fig, LOSO fold means): raw 0.413/0.436 → pool-prior-corrected 0.486/0.487 → oracle 0.505/0.511 (baseline/HuBERT).
Label efficiency (Table 4; budgets n ∈ {0, 42, 85, 170, 340, 680} real utterances): scratch ≥ finetune at every aggregate budget; n=680: baseline 0.528 ± 0.027 (scratch) vs 0.517 ± 0.026; HuBERT 0.501 ± 0.032 vs 0.477 ± 0.048. Zero-shot LOSO fold means 0.413 ± 0.041 / 0.436 ± 0.039. Matched pairs: 32/60, 22/38 for scratch.
Tone-2 forensics (Table 2): **RETRACTED 2026-08-14.** The published 71.1% T4 / 0% T2 (n=2,847) was an
artifact of the `group_by_length` scrambling. Correct per-utterance alignment (n=5,102) gives **62.3% T2**
(correct), 20.8% T4, 5.3% T1, 8.4% T3, 3.3% T5. There is NO T2→T4 attractor. Remove from contribution framing.
Legacy (superseded, do not cite): HuBERT-CTC 0.4095 @28.5% coverage; old README real-domain table.

## Error-class P/R and flag rates — derived 2026-08-15, `VERIFIED-BY-EXECUTION` (~/ted-cpu)

Computed from saved prediction dumps (no model inference, so CPU-safe; the Baseline row is derived
arithmetically from its saved P/R, also no inference). These SUPERSEDE the published §6.4 figures.

| model | error-class P | error-class R | flag rate | basis |
|---|---|---|---|---|
| Baseline CNN-LSTM | 0.435 ± 0.002 | 0.552 ± 0.011 | **38.1%** | 3 seeds, saved metrics |
| LoRA-Wav2Vec2 | **0.612** | **0.806** | **39.6%** | single seed, 24,830 decoded tokens |
| LoRA-HuBERT-Binary | 0.565 ± 0.004 | 0.656 ± 0.003 | **34.9%** | 3 seeds, batch-1 |

Ground-truth synthetic TER = 30.02%. So all three over-flag MILDLY (35–40% vs 30%), and W2V2 has
the HIGHEST error-class precision of the three. The published "W2V2 flags 75.3% of tokens,
P=29.5%/R=74.4%" was the chance-disagreement rate of two unrelated sequences — 1 − 0.2432 = 75.68%.

**Do not estimate these from a confusion matrix in the paper — derive them.** A first draft of the
v4.4 §6.4 rewrite carried two numbers taken from seed 42 alone (HuBERT 34.5%) and one guessed
(Baseline 39.0%); both were wrong against the 3-seed values above.

## Known discrepancies — STATUS 2026-07-12: items 1–5 RESOLVED in v4.3 (HuBERT-Binary narrative integrated; LoRA r=8/α=16 stated correctly; figure captions fixed; token count 24,965 canonical; figures regenerated). Item 6 (Step_3 legacy ckpt default, old repo numbering) remains a code-hygiene nit. README table still shows old numbers — update before public release. Original list kept for history:
1. **HuBERT architecture:** paper describes CTC HuBERT with blank-collapse footnote; current `Step_2/03_train_hubert.py` is a binary-classification rewrite (no CTC) that reportedly reaches 0.703 Macro-F1. The paper's central "baseline beats SSL" claim is weakened by this result — narrative needs updating or the result needs verification.
2. **HuBERT LoRA config:** paper says r=32/α=64 for both SSL models; code/README use r=8/α=16 for HuBERT.
3. **Paper-internal:** Figure 4 caption says LoRA on "final four transformer layers"; methodology says last two unfrozen. Token counts 25,350 vs 24,965. Typos: "gigaint-scale", broken "#x2013;" entity in contributions, "Refrences" folder name.
4. ~~**Title drift**~~ — SUPERSEDED 2026-08-16. The working file is `paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx` and its title is now the PROVISIONAL *"Tone error detection based on empirically guided synthetic speech"* (R2 pending). README/BibTeX still carry old "Data-Extended"/"Data-Efficient" stems — update them when R2 lands, in one pass.
5. **W2V2 grad accumulation:** paper says steps=2; code uses `gradient_accumulation_steps=1`. **"Noisy Channel" profile:** paper lists it as a third virtual-speaker profile; code instead applies random additive noise (amp ≤ 0.002) across generated audio — there are only 3 pitch/speed profiles.
6. Step_3 default HUBERT_CKPT points at `lora_hubert_5class` (legacy CTC) while training now produces `lora_hubert_binary` — README's Step-2 script numbering (04/05/06) matches this repo, but old numbering (01/02/03/98) survives in LATIC_Synthetic_Generator.

## Calibration decomposition — re-derived 2026-08-15, `VERIFIED-BY-EXECUTION` (~/ted-cpu)

Recomputed from the 8 `results/efficiency/calibration/*.json` files; reproduces the published
fold means exactly. Two derived quantities worth quoting that were not previously recorded:

| model | raw | prior-corrected | oracle | prior corr. closes | oracle − null(0.48) |
|---|---|---|---|---|---|
| baseline | 0.4131 ± 0.0410 | 0.4860 ± 0.0190 | 0.5048 ± 0.0124 | **79.5%** of raw→oracle gap | +0.025 |
| hubert | 0.4359 ± 0.0387 | 0.4868 ± 0.0097 | 0.5112 ± 0.0173 | **67.6%** of raw→oracle gap | +0.031 |

`pi_synth` 0.30 vs `pi_pool` 0.038–0.092 vs `pi_test` 0.029–0.190. Fold 0011 is the exception in
both arms (raw is HIGHEST there, 0.483/0.498, and prior correction HURTS it — it is the
error-dense speaker, π_test 0.190 ≫ π_pool 0.0385).

**This is the strongest quantitative statement the paper owns:** most of the recoverable
sim-to-real gap is label-prior shift (≈68–80%), and the oracle ceiling clears the majority-class
null by only +0.025/+0.031 macro-F1 — near-zero transferable discrimination.

## Provenance status of artifacts (2026-08-14, verified by execution)

_Recount 2026-08-15: **271 artifacts, 10 stamped, 261 UNSTAMPED** (the 6 new stamped ones are the
2 seed re-decode sidecars, 2 `multiseed/hubert_batch1/` files, `recomputed_tables.json`, and
`multiseed/aggregate_summary.json`). Per-directory breakdown and the load-bearing/cheap triage
are in `activeContext.md` § Session 2026-08-15._

Every JSON-writing script is instrumented with `_provenance`, but **stamps only appear when a
script is re-run**. On-disk state (2026-08-14): **265 results artifacts, 2 stamped, 263 unstamped.** The two
stamped are `results/real_latic/results_real_latic_ckpt_{default,seed42}.json`.
`results/final_ted/recomputed_tables.json` is **NOT** stamped (read directly — no `_provenance`
key), and its `*_utt.json` inputs are still the pre-stamp bare-list shape.

All unstamped artifacts were re-derived this session and **reproduce the numbers above exactly** —
they are intact, merely unprovenanced. See `activeContext.md` § Session 2026-08-14 (later) for the
per-claim table and the safe regeneration set.

## Table 4 / §6.7 — HuBERT LOSO grid is UNBALANCED (found 2026-08-14, VERIFIED-BY-EXECUTION)

The baseline arm is a complete 4 speakers × 3 seeds design at every budget (12 runs/cell). The
HuBERT arm is not: **speakers 0012 and 0013 carry seed 42 only at every budget, and at n=680 so
does 0011** — 8 runs/cell at n=42..340, 6 runs/cell at n=680.

So `n=680: baseline 0.528 ± 0.027 (scratch) vs HuBERT 0.501 ± 0.032` compares **12 balanced runs
against 6 unbalanced ones**, with HuBERT weighted ~3× toward speaker 0010. The within-arm
direction (`scratch ≥ finetune`) is unaffected; the cross-model magnitude and both `±` values are
not defensible as stated. Either complete the HuBERT grid (12 GPU fine-tuning runs) or report the
HuBERT arm's n and speaker weighting explicitly in the table footnote.

Falsifier: HuBERT LOSO JSONs for spk0011/0012/0013 at seeds 123/456 existing outside
`results/efficiency/hubert/`.

## WSL CPU venv (`~/ted-cpu`) — actual contents

numpy 2.5.2, scipy 1.18.0, sklearn 1.9.0, pandas 3.0.5, matplotlib 3.11.1, pyyaml, jsonschema,
**torch 2.13.0+cpu**, and — added 2026-08-18 — **tqdm + seaborn** (needed only because
`Step_2/01_train_baseline_model.py` imports them at module scope). **librosa / transformers / peft /
datasets are ABSENT.**

**CORRECTED 2026-08-18 — the old claim "no Step_2/3/4 model code runs under WSL at all" is FALSE.**
It holds for the two SSL models (transformers/peft absent) and for anything needing librosa, but the
**CNN-LSTM Baseline runs fine on CPU**: it consumes precomputed `features/baseline_enhanced/*.npy`,
so no audio front end is involved. `Step_2/09_dump_baseline_predictions.py` executed end to end under
`~/ted-cpu` over the full 1,935-utterance / 24,965-token test split in ~2 min per batch setting.

The rule is unchanged — **diagnostics only, never canonical numbers** — but the reason to respect it
is now quantified rather than assumed. See § Baseline prediction dumps below.

## Baseline prediction dumps + measured device/batch sensitivity (added 2026-08-18)

The CNN-LSTM Baseline had **no saved prediction artifact** before this date:
`Step_2/06_statistical_significance.py` regenerated its predictions in-loop for McNemar and threw
them away, so every per-token claim about the Baseline was unverifiable while both SSL models had
utterance-keyed dumps. `Step_2/09_dump_baseline_predictions.py` closes that gap.

**Canonical artifacts** (`synthetic_dataset/evaluation_data/`), both stamped
`device: cuda:0 (NVIDIA GeForce RTX 4060 Laptop GPU)`, checkpoint md5 `edf2087f`, 1,935 utterances /
24,965 tokens:

| file | batch | flag rate |
|---|---|---|
| `predicted_labels_baseline_utt_b1.json` | 1 | 0.3909 |
| `predicted_labels_baseline_utt_b32.json` | 32 | 0.3815 |

Both are needed: batch 1 is the padding-free basis, batch 32 is the basis the published McNemar was
computed on, and agreement between them is what makes a single token quotable.

**BATCH sensitivity (the known trap, now measured):** `collate_fn_pad` zero-pads with no length mask
and the LSTM is bidirectional, so **602 of 24,965 tokens change verdict between batch 1 and batch
32**, and the flag rate moves 0.3909 → 0.3815. Batch size is part of the result, not a speed knob.

**DEVICE sensitivity — `VERIFIED-BY-EXECUTION`, and smaller than feared:**

| batch | CPU vs CUDA token disagreements | flag rate |
|---|---|---|
| 1 | **0 of 24,965** | 0.3909 both |
| 32 | **1 of 24,965** (0.0040%, `0010_s0531_v01` pos 6) | 0.3815 both |

The lone divergence is not random: at batch 1, where no padding exists, the devices agree
completely. Device noise only decided a verdict where batch composition had already pushed the
logits to the boundary. **This does not license CPU-produced canonical numbers** — the CLAUDE.md
rule stands and the `device` stamp exists to keep the two apart — but it does mean a CPU run is a
sound way to *design* work that CUDA will confirm. The 2026-08-18 §5 case-study selection was
pre-selected on CPU and reproduced exactly on CUDA: identical 230/602 filter counts, identical
171/418 candidate pools, identical winners and alternates.

## Derived statistics now printed in the manuscript (2026-08-17)

**Matched-pair sign tests** — exact binomial, two-sided, computed from the published win/loss counts
(`~/ted-cpu`; pure arithmetic on integers, so device-independent and quotable):

| comparison | wins/pairs | p |
|---|---|---|
| real-only vs synthetic→real, Baseline | 32/60 | **0.699** |
| real-only vs synthetic→real, HuBERT | 22/38 | **0.418** |

Both are CONSISTENT with parity, i.e. they SUPPORT the paper's conservative claim rather than
weakening it. Now in §4.3's Coverage note. Do not re-derive by simulation — `scipy.stats.binomtest`.

## Corpus facts cited in the manuscript — VERIFIED AGAINST PRIMARY SOURCES, do not re-derive from the web

These entered the manuscript in the 2026-08-17 motivation reframe. Each was checked against the
cited artifact, not a search summary — the failure mode here is live and cost one near-miss.

| corpus | figures | source of truth | note |
|---|---|---|---|
| **iCALL** | **142 h, 90,841 utterances, 305 speakers** | Chen et al. 2016 = manuscript ref **[14]** | **NOT openly distributed** — the wording is deliberately an availability statement, NOT a claim about any licence or institutional policy (no formal licence statement could be found). The project does **not** use iCALL; it could not be obtained. |
| **AISHELL-1** | **"over 170 hours", 400 speakers** | Bu et al. 2017 = ref **[6]**, read from `References/files/661/…AISHELL-1….pdf` | **"178" appears ZERO times in that PDF.** Its Table 4 subsets sum to **165 h** (150+10+5). The widely-quoted **178 h is OpenSLR's distribution figure, not the cited paper's**. Use the paper's own "over 170 hours". |
| **LATIC** | 2,579 utterances, ~4 h, 4 speakers, 33,788 tone-bearing syllables, TER 7.62% | Zhang 2021 = ref **[11]**, IEEE DataPort, doi 10.21227/mqtj-qh10 | Openly released. **This is the only corpus the project uses.** |

**Consequence for §2.1:** iCALL (142 h / 305 spk) is the SAME order of magnitude as AISHELL-1
(>170 h / 400 spk). The retired claim "orders of magnitude smaller than AISHELL-1" was false.

### Added 2026-08-21 — the four sources behind the literature-positioning remediation

Each was read in FULL TEXT in the remediation session (PDF extracted locally, not a search
summary). **`Literature_Positioning_Audit.md` got two of these wrong; trust this table over it.**

| source | verified facts | note |
|---|---|---|
| **OMPAL** = ref **[40]** (Hsieh et al., Interspeech 2025, pp 2415–19, doi 10.21437/Interspeech.2025-983) | **46 French-L1 learners, 1,768 utterances, 2.9 h** (its Table 1). Panel of **four** experts, **three of the four score each utterance**. Tone marked correct/incorrect **per Chinese character** — the paper's own gloss: "The word-level assessment focuses on individual Chinese characters". Figure 2: "1 denotes correct pronunciation, and 0 denotes incorrect". | **Records NO produced-tone identity**, so it CANNOT support Phase I's confusion matrix — only Phase III/IV. **No download location appears anywhere in the publication** (the sole "HuggingFace" mention is its wav2vec2 feature extractor). Its Table 1 lists **iCALL as open-source: "No"**, independently corroborating our access framing. **AUDIT ERROR: it said "three experts per utterance"** — the panel is four. |
| **Wang, Shi & Wang** = ref **[7]** (Interspeech 2024) | "We train the MDD models using the AISHELL-1 corpus and evaluate their performance with the LATIC dataset." Its Table 2, **every row**: error-class precision **0.082–0.113**, recall **0.912–0.937**. wav2vec2.0-CTC 0.109/0.917/F1 0.195; fine-tuned HuBERT 0.109/0.926/0.196; Pitch Fusion Block 0.111/0.922/0.198. | **Reproduces our failure signature on OUR corpus with NO synthesis anywhere.** Ours (Table 3, W2V2): 0.1161 / 0.8250 / 0.2035. **NOT like-for-like** — they score phone-level MDD over a full initial–final–tone inventory, we score binary tone-token detection. §5.1 says so explicitly; never present these as a matched comparison. |
| **Korzekwa et al.** = ref **[41]** (Speech Communication 142, 2022, 22–33) | Verbatim: "excluding synthetically generated pronunciation errors (NO-SYNTH-ERR) reduces an AUC from 0.686 to 0.615 … it still increases the accuracy of the model by 11.5% in AUC". And: "The AUC across different severity levels varies from 0.928 (low severity) to 1.00 (very high severity) … significantly higher than the results for non-native human speech". Real GUT Isle AUC **0.686 (P2P) → 0.749 (S2S)**. | Cited in BOTH directions by user instruction. **AUDIT ERROR: it claimed real AUCs "up to 0.834"** — not found in the tables, NOT printed in the manuscript. |
| **Hilmes, Rossenbach & Schlüter** = ref **[42]** (SynData4GenAI 2024, arXiv:2407.17997) | Verbatim: "The degradation of GMM-HMM ranges from 0.8% to 1.8% absolute for dev-other … For the two neural models this degradation is much less, ranging from an improvement of 0.2% to a degradation of 0.6 % word error rate." Also: "gap between real and synthetic data is smaller for traditional ASR systems"; "the improvements were not consistent among the different ASR architectures used." | **Cuts BOTH ways and §3 now says so.** The overall gap favours the traditional system (our MFCC hypothesis's direction), but the *vocoding-specific* degradation is WORSE for the handcrafted GMM-HMM — the opposite. Do not cite only the first half. |

**Record-level only** (no numbers printed from them): [43] Todisco et al., Interspeech 2019
pp 1008–12 · [44] Alexandari et al., PMLR **119, 222–232** ("a limiting assumption of this algorithm
is that p(y|x) is calibrated, which is not true of modern neural networks") · [45] He & Garcia,
IEEE TKDE **21**(9) 1263–84 · [46] Davis & Goadrich, ICML 2006 pp 233–40 · [47] Zhang et al.
L2-GEN, Interspeech 2022 pp 4317–21.

**Reference count is now 47, and the passport lags at 37** until the Zotero step is run for
[40]–[47]. **[45] and [46] are listed but not yet cited** — they belong to the un-applied EDIT 9.

## Figures — environment-dependent rendering (added 2026-08-18)

**Never regenerate figures under WSL.** `VERIFIED-BY-EXECUTION`: re-running the unmodified
`figures/regenerate_figures_v2.py` under `~/ted-cpu` changed fig4 by 6.42% of pixels, fig5 by
4.14%, and changed **fig6's canvas size outright** (832×729 vs 822×725) — `bbox_inches="tight"`
sizes the canvas from text extents, which depend on font metrics. A WSL render therefore
invalidates the drawing extents already stored in `document.xml`.

Within one environment the script IS deterministic: the 2026-08-18 Windows re-run reproduced
fig5 and fig6 **byte-identically** (`a0bef0a2…`, `4f4faf59…`), which is what makes embedded-image
hash verification a usable gate rather than a one-off.

Figure 1 additionally needs **librosa** (F0 via YIN, 80–400 Hz), which is absent from `~/ted-cpu`
— the script fails closed with a pointer to the Windows venv. Run:
`.\code\scripts\venv\Scripts\python.exe .\figures\regenerate_figures_v2.py`

Canonical figure sources and the media↔figure mapping (which is NOT positional) are in
`systemPatterns.md`.

## Calibration decomposition — the RECOVERY IS DEGENERATE (added 2026-08-18, `VERIFIED-BY-EXECUTION`)

The 0.413→0.486 "recovery" is achieved by the corrected detector nearly ceasing to flag. Quote
these WITH the error-class columns; macro-F1 alone hides the whole effect.

| model | stage | macro-F1 | error-F1 | error recall |
|---|---|---|---|---|
| baseline | raw | 0.4131 | 0.1326 | 0.4993 |
| baseline | prior-corrected | 0.4860 | **0.0225** | **0.0188** |
| baseline | oracle | 0.5048 | 0.0756 | 0.0675 |
| hubert | raw | 0.4359 | 0.1300 | 0.4211 |
| hubert | prior-corrected | 0.4868 | **0.0277** | **0.0268** |
| hubert | oracle | 0.5112 | 0.0869 | 0.0793 |

Max corrected error-F1 across all 8 fold×model cells = **0.0536**. **The "recovers 68–79% of the
gap" framing is RETIRED** — a ratio of movements in a non-proper scoring rule between two endpoints
that both sit at the null. Per-fold null `(1−π)/(2−π)`: mean **0.4795** (pooled 0.4802).

**`PI_SYNTH = 0.30` is the wrong denominator — MEASURED 2026-08-19, Windows/CUDA, both arms,
`VERIFIED-BY-EXECUTION`. Finding 3 is CLOSED.** Train split TER = 0.3000 and inverse-frequency
class weighting gives **π_eff = 0.5000 exactly** (HuBERT 1.0/2.33 → 0.4997), so
`03_calibrate_floor.py` divides by an odds denominator of 0.4286 where 1.0000 is correct — an
odds multiplier **2.333× too large**, i.e. it UNDER-corrects.

Fold means, published π=0.30 vs correct π=0.50 (`raw` identical in both columns, as required —
it does not depend on `PI_SYNTH`; canonical π=0.30 artifacts restored from backup and re-verified):

| arm | macro-F1 | error-F1 | error recall | excess over null 0.4795 |
|---|---|---|---|---|
| Baseline, π=0.30 (PUBLISHED) | 0.4860 | 0.0225 | 0.0188 | +0.0065 |
| Baseline, π=0.50 (correct) | **0.4808** | **0.0037** | **0.0020** | **+0.0013** |
| HuBERT, π=0.30 (PUBLISHED) | 0.4868 | 0.0277 | 0.0268 | +0.0073 |
| HuBERT, π=0.50 (correct) | **0.4815** | **0.0085** | **0.0071** | **+0.0020** |

**The published π=0.30 column is the FLATTERING one.** At the correct prior the corrected detector
beats a majority-class rule by +0.001/+0.002 macro-F1 — nothing measurable — and recovers 0.2%/0.7%
of real errors. Fixing it strengthens the paper's negative conclusion; no conclusion moves either way.
**Excess over the mean per-fold null (0.479548) — FINAL, from the git-tracked
`tools/finding3_pi050_measurement.json`:**

| arm | corrected π=.30 | corrected π=.50 | oracle |
|---|---|---|---|
| Baseline | +0.006449 | **+0.001246** | +0.025262 |
| HuBERT | +0.007250 | **+0.001985** | +0.031605 |

(Earlier notes said +0.0065 / +0.0317 / +0.0013 — those subtracted pre-rounded means or predated the
artifact. Use the table.) **The manuscript prints these at 3dp** (+0.006→+0.001, +0.007→+0.002,
oracle +0.025/+0.032), harmonised with the oracle-excess figure already in §4.3.

**Three of eight fold×model cells hit error-F1 exactly 0.0 at π=0.50** — sharper than any fold mean:
`hubert/spk0012` and `hubert/spk0013` are **exactly the all-negative predictor** (accuracy and
macro-F1 equal (1−π) and (1−π)/(2−π) to 1e-9); `baseline/spk0012` flags **11 of 8,458 tokens, all
false positives** (TP=0). Two flag nothing; the third flags a little and hits nothing. **Do not say
"flags nothing whatsoever" of all three** — it is true of the two HuBERT cells only.

~~**THE LIMIT — quote it whenever these numbers are used.**~~ **SUPERSEDED 2026-08-22 — the
falsifier has been RUN and the premise is MEASURED. See § "Finding 3 falsifier" below.** The
original text, kept because the reasoning still bounds what the π=0.50 *sweep* alone shows: the
sweep is MECHANICAL — it shows what the fold means become when the constant changes, and does NOT
by itself confirm the trained networks embed π_eff ≈ 0.50, that being an analytic consequence of
the weighted-CE optimum `q(y|x) ∝ w_y·p(y|x)` which a validation-selected checkpoint need not
satisfy exactly. The falsifier was "mean predicted error probability ≈0.30 rather than ≈0.50",
recorded as un-runnable because every dump stores hard labels only. **That is now false — the
posteriors are recoverable by re-running inference, and have been.** The old directional-only
corroboration (Baseline flag rate 0.3909/0.3815 vs prevalence 0.3002) is retired as superfluous.
**The manuscript's "implies" HAS been upgraded; the instruction not to upgrade it is void.**

## Finding 3 falsifier — RUN AND SATISFIED, 2026-08-22, `VERIFIED-BY-EXECUTION` (Windows/CUDA)

`tools/falsify_effective_prior.py` recovers the posteriors on the **synthetic test split** — the
population the falsifier is specified on, not the real LOSO folds. Git-tracked summary at
`tools/finding3_falsifier_measurement.json`; posteriors persisted at
`results/efficiency/scores_synthetic/`, so no future question about them needs a GPU.

**Control:** both arms reproduced the canonical dumps **token for token, 24,965/24,965**, before
any new quantity was computed — strictly stronger than LP-6's 1e-6 agreement on aggregates.

| arm | mean predicted p | π̂_eff | analytic | ECE raw | ECE ÷0.30 | ECE ÷π_eff | Brier raw → ÷π_eff |
|---|---|---|---|---|---|---|---|
| Baseline | 0.4741 | **0.4951** | 0.5000 | 0.1739 | 0.1742 | **0.0114** (15.3×) | 0.2226 → 0.1907 |
| HuBERT-Binary | 0.4400 | **0.4997** | 0.49969 | 0.1398 | 0.1400 | **0.0157** (8.9×) | 0.1730 → 0.1491 |

**QUOTE THE CALIBRATION COMPARISON, NOT THE POINT ESTIMATES.** Deweighting at 0.30 leaves ECE *at
or above* raw on both arms (+0.00024 / +0.00019 — it does nothing); deweighting at π_eff improves
it 15.3× and 8.9×. That limb uses the whole reliability curve rather than its first moment, which
is what makes it independent.

**`pi_eff_hat_mean` and `pi_eff_hat_ml` ARE THE SAME ESTIMATOR.** A prior shift is an intercept
shift in logit space; the ML score equation for an intercept is Σ(y−p̂)=0, i.e. mean(p̂)=mean(y),
and π_t is the empirical label mean — the identical equation. Measured gap 4e-9 / 6e-9. **Never
cite their agreement as corroboration.**

**The raw mean never could have decided it.** The map r → w₁r/(w₁r+w₀(1−r)) is concave, so Jensen
puts E[p] BELOW 0.50 with equality only for constant r; a fixture with an embedded prior of exactly
0.50 by construction measures its mean at **0.4263**. So 0.4741/0.4400 sit where the prediction
says, and the recorded "≈0.50 vs ≈0.30" test had an undecidable middle.

**Residual:** Baseline π̂_eff 0.4951 vs analytic 0.5000 — a 1.0% shortfall, consistent with a
validation-selected checkpoint not sitting exactly at the population optimum. HuBERT agrees to
2.2e-5.

**Inputs re-verified this session:** train TER **0.300038** (35,691/118,955); synthetic test
prevalence **0.300220** (7,495/24,965); Baseline w1/w0 = N₀/N₁ makes π_eff **exactly 0.500000 for
any corpus rate** (structural to inverse-frequency weighting, not a coincidence of TER = 0.30);
HuBERT 1.0/2.33 gives **0.499688**.

**The π=0.30 artifacts remain the canonical ones on disk** — they are what the canonical pipeline
produced, and the manuscript keeps them as the reported values. The π=0.50 set is a permanent,
stamped diagnostic at `results/efficiency/calibration_pi050_diagnostic/` (`diagnostic: true`,
`device: cuda`), summarised in the git-tracked `tools/finding3_pi050_measurement.json`.
**Disposition A+ APPLIED 2026-08-19:** §3.4's misdescription of [37] fixed, §4.3 carries the
sensitivity passage. Gate PASS. Regenerate with `tools/measure_effective_prior.ps1`.

**π_pool is deterministically anti-correlated with π_test: r = −1.0000** (n=4). Structural to
leave-one-out mean estimation over a fixed speaker set, not bad luck. Mean |log₂ ratio| 1.51 octaves.

## Clustering structure of the synthetic test split (added 2026-08-18, `VERIFIED-BY-EXECUTION`)

24,965 tokens / 1,935 utterances / **316 distinct `sentence_idx`** (mean 79.0 tokens per
sentence-cluster; 5, 10 or 15 utterances per sentence). 3 virtual-speaker profiles.

McNemar ICC(d) **0.0022–0.0244**, design effect **1.17–2.24** at the source-sentence level, SE
inflation ×1.32–1.78. Cluster-robust p **3.1×10⁻⁸⁵ / 5.0×10⁻⁸⁵** vs published 4.8×10⁻²⁵³ /
6.0×10⁻¹⁴⁴. Precision only — no conclusion moves. Do NOT accept an unmeasured ICC guess: the
cross-model route proposed ρ = 0.2–0.5 (design effect 5–12) and was wrong by 1–2 orders of magnitude.

## LOSO label efficiency — the two arms are NOT the same result (added 2026-08-18)

Per-fold mean (scratch − finetune) Macro-F1, and the speaker-level 95% CI (n=4, the honest unit):

| arm | 0010 | 0011 | 0012 | 0013 | mean | 95% CI |
|---|---|---|---|---|---|---|
| Baseline | +0.0048 | +0.0106 | −0.0060 | +0.0176 | +0.0067 | **[−0.009, +0.023]** |
| HuBERT | **+0.1124** | **−0.0346** | −0.0099 | +0.0267 | +0.0236 | **[−0.079, +0.126]** |

Baseline win rates 9/15, 8/15, 4/15, 11/15 — balanced. HuBERT 15/15, 1/13, 1/5, 5/5 — a **sign
reversal**; the aggregate 22/38 is a cancellation, not a null. **State the parity claim for the
Baseline arm only.** A naive paired t on the 38 HuBERT pairs gives p = 0.0061 (false positive);
the speaker-level test gives p = 0.515 — the published sign test avoided this.

## R6 body length — THE MEASUREMENT WAS THE PROBLEM (resolved 2026-08-22, `VERIFIED-BY-EXECUTION`)

Eleven mutually incomparable body-word counts had accumulated across sessions (9,700 / 10,947 /
11,212 / 11,455 / 11,608 / 11,727 / 11,926 / 12,402 / 12,631 / 12,877 / 15,879), each annotated
"not comparable, different method" and none recording what its method counted. The absolute
number was therefore never anchored to the benchmark R6 was signed off against, so **R6 could not
be judged at all** — only its deltas were being tracked.

**Diagnosis.** The 3,000-word "gap" between the last two figures is not a gain and not a tokenizer
difference:

| figure | what it actually counted |
|---|---|
| **15,879** | the **WHOLE DOCUMENT** — title block, provisional-title marker, abstract, keywords, body, back matter, the `References` heading and all 47 reference entries. Literally `sum(len(p.text.split()) for p in Document(...).paragraphs)`. **Not a body count.** |
| **~12,877** | roughly abstract..pre-References, reference list excluded. Exact tokenizer **unrecoverable** — the two nearest reconstructions land at 12,871 and 12,880. |

**THE PINNED METHOD — `tools/measure_body_words.py`, use nothing else.**
`body` = paragraphs from the `Introduction` heading to the LAST `References` heading, figure/table
captions INCLUDED (they sit in that range), table CELL contents EXCLUDED (reported separately,
never folded in), title/author/abstract/keywords EXCLUDED. Tokenizer `str.split()`.

**Why it is the R6-comparable instrument, by demonstration rather than assertion:**
1. it reproduces the 2026-08-21 session's own recorded increments from its backups — §5.1
   compression **−152** and EDIT 9 **+401**, both exact;
2. it independently reproduces **the R6 sign-off verdict**: v4.3 scores **9,232** against the model
   paper's **9,185** — the "body words ≈ parity" that R6 was closed on in 2026-07-12.

### Canonical numbers (one method, all sides counted alike)

| document | body | vs benchmark |
|---|---|---|
| **Song et al. 2024** (benchmark, `1. Introduction`..`CRediT`, running headers stripped, captions kept) | **9,185** | — |
| **v4.3** (the version R6 signed off) | **9,232** | +47, **1.01×** |
| v4.4 pre-LP (end of 08-19) | 12,648 | +3,463, 1.38× |
| v4.4 after LP remediation + EDIT 9 (08-21) | 14,153 | +4,968, 1.54× |
| v4.4 after the Finding 3 upgrade (08-22) | 14,215 | +5,030, 1.55× |
| v4.4 after the supplementary split (08-22) | 13,498 | +4,313, 1.47× |
| **v4.4 CURRENT — after the [22] preprint swap (08-22)** | **13,522** | **+4,337, 1.47×** |

**The supplementary split is DONE and the residual overshoot is SETTLED at 1.47×** — see
`activeContext.md` § "SUPPLEMENTARY SPLIT EXECUTED". `paper/Supplementary_Material_TED.docx`
(2,234 words, 14 equation objects) holds S1–S11. Do not re-raise the overshoot as an open item.

**THE REAL R6 OVERSHOOT IS ≈4,970 WORDS (+54%), NOT the +1,327 the memory bank has been tracking.**
The delta-tracking was correct and the absolute was never checked against the benchmark, so the
overshoot compounded unnoticed across six sessions. **v4.4 is 1.54× the model paper.**

### Where the words are (v4.4, same method)

| section | v4.4 | Song | Δ |
|---|---|---|---|
| 1. Introduction | 1,354 | 1,760 | **−406** |
| 2. Related Work | 1,617 | 1,454 | +163 |
| 3. Method | 3,871 | 2,316 | **+1,555** |
| 4. Results | 3,766 | 1,671 | **+2,095** |
| 5. Discussion | 2,802 | 1,584 | **+1,218** |
| 6. Conclusion | 743 | 400 | +343 |

Worst single subsections: **§4.3 = 1,874 words — larger than Song's ENTIRE Results section (1,671)**;
§5.1 = 1,400 (already compressed from 1,552); §4.1 = 1,192; §3.3 = 905; §2.2 = 959. The Introduction
is the one section already UNDER benchmark — do not cut there.

**Rule that generalises: a word count recorded without its method is not a measurement.** Every
future count goes through `tools/measure_body_words.py`, and any figure quoted from before
2026-08-22 is void unless it is one of the two in the table above.
