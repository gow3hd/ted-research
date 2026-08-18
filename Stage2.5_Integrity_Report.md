# Academic Integrity Verification Report — ARS Stage 2.5

> **⚠️ WITHDRAWAL NOTICE — READ BEFORE ACTING ON ANYTHING BELOW (added 2026-08-17)**
>
> This report records the 2026-08-13 gate run against **v4.3** and is kept as a historical record. Two of its findings were subsequently **WITHDRAWN**, and the gate was **re-evaluated as PASS** against `paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx` on 2026-08-16.
>
> 1. **IL-SERIOUS-3 is WITHDRAWN (2026-08-14, VERIFIED-BY-EXECUTION).** Table 3's published Wav2Vec2 row — **Macro-F1 0.4236 @ 99.8% coverage — was ALWAYS CORRECT.** A pinned re-run on `models/lora_unfrozen/final_best` (adapter md5 26b91c34…) reproduces Macro-F1 0.4236 / Acc 0.5076 / Error-F1 0.2035 / coverage 99.8% / n=33,729 **exactly**. The 0.2864 @ 73.9% figure came from `models/lora_unfrozen_seed42/final_best`, a degenerate Jun-14 re-run reached through Step_3's asymmetric `--seed` flag (for W2V2 alone, `--seed 42` resolves to the `_seed42` directory instead of the default checkpoint). The two "independent" runs below that agreed to 4 d.p. had exercised the **same** degenerate weights — they were one measurement, not two.
> 2. **The prescription "Table 3 W2V2 row → Macro-F1 0.2864" (IL-SERIOUS-3, EA-001, diff D-11) MUST NOT BE ACTED ON.** Acting on it would inject a false number into a correct table. The "sim-to-real conclusion strengthens" framing died with it. The passport's STEP3 "correction" was reverted 2026-08-14 (`passport.yaml.pre-mode3-revert.bak`).
> 3. **Failure Mode 3 ("hallucinated experimental result") is accordingly WITHDRAWN** — the published result was never hallucinated; the refutation was the artifact.
> 4. **Current gate status: PASS** (re-evaluated 2026-08-16 against v4.4, after R0/R7/R4/R3 and the retraction sweep). The FAIL verdict below applies to v4.3 only. Per-item current status: `memory-bank/activeContext.md` § "STAGE 2.5 GATE RE-EVALUATION vs v4.4".
>
> Superseded findings are also marked inline below, because a reader may scroll straight to a section without seeing this notice.

**Manuscript:** `paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.3.docx` (v4.3, ~9,700 words)
**Verification mode:** Mode 1 — Initial Verification (pre-review)
**Executed:** 2026-08-13 (Phase A in an earlier session; Phases B–E this session)
**Passport:** `passport.yaml` — `experiment_intake_declaration: experiments_declared`, 4 `experiment_provenance[]` entries
**Cross-model:** single-family. DeepSeek (`deepseek-v4-pro`) is reachable but UNGROUNDED (`NOT_SEARCHED` on both a real and a fabricated probe reference), so per protocol it never counts as agreement and was skipped at this gate. Consent is held for Stage 3.

---

## Verdict

# ❌ FAIL — gate BLOCKED

> **SUPERSEDED (2026-08-16): this verdict applies to v4.3 only. The gate was re-run against v4.4 and PASSES.** IL-SERIOUS-3 and Mode 3 below are WITHDRAWN — see the notice at the top of this file.

> **S1 (`[18]` DOI misdirection) — VOID, closed 2026-08-17.** The finding was wrong at every level and must not be acted on.
> - The **manuscript** never carried the bad DOI: `TASLPRO` appears 0 times in v4.3 and v4.4, and ref `[18]` carries no DOI at all (established 2026-08-16, S1 reclassified to a `.bib` defect).
> - The **`.bib` is also clean.** `References/Exported Items.bib:481` `doi = {10.1109/TASLPRO.2025.3577374}` belongs to entry `maPretrainingFineTuningTechniques2025a` (Ma, Violeta, Kobayashi & Toda 2025, *Pretraining and Fine-Tuning Techniques for Electrolaryngeal Speech Enhancement*, IEEE TASLP 33 3189–3201), where it is **correct**. The Yang entry `yangSpeechRecognitionAccented2023b` **already** carries `doi = {10.3390/s23084025}`, the MDPI URL, journal *Sensors*, vol 23, pages 4025 — all correct.
> - **Editing line 481 to `10.3390/s23084025` would corrupt a correct Ma-2025 record** — CLAUDE.md evidence-standard rule 5.
> - Root cause: the original finding observed that the `.bib` *contained* `10.1109/TASLPRO.2025.3577374` and that ref `[18]` *needed* `10.3390/s23084025`, and concluded one entry held the other's DOI — without checking **which entry owned which**. Both DOIs were present and each was already correctly assigned. This is `INFERRED-FROM-COMPARISON` presented at SERIOUS severity, and it is the **eighth instance** of resolving a defect before resolving the referent in this project.


**5 SERIOUS** + 16 MEDIUM + 15 MINOR issues, plus a blocking AI-Research-Failure-Mode result (Mode 3 **CONFIRMED**; Modes 2, 4, 5 SUSPECTED). All phase coverage targets are met (Phase D1 completed to 30.6% on 2026-08-13).

**Resolved during the gate (2026-08-13):**
- **[WITHDRAWN 2026-08-14 — see notice at top. The published 0.4236 @ 99.8% was always correct; 0.2864 was a degenerate re-run.]** ~~**IL-SERIOUS-3 CONFIRMED** by scholar-executed regeneration — the published Wav2Vec2 real-LATIC figures originate from no run and are replaced by the reproducible 0.2864 @ 73.9%.~~
- **IL-SERIOUS-5 WITHDRAWN** — the finding was wrong. The passport and §6.3 describe two different chi-square tests and both are correct; full statistics in the withdrawn row below. Reclassified to IL-MINOR-15. SERIOUS count accordingly drops 6 → 5.
- `passport.yaml`: 24 stale `data/` result paths rewritten; ~~STEP3 Wav2Vec2 value corrected~~ **[reverted 2026-08-14 — the "correction" was itself wrong; backup `passport.yaml.pre-mode3-revert.bak`]**; STEP1 chi-square metric disambiguated to state both tests. Both passport validators pass.

---

## Verification Summary

| Category | Total | Passed | Issues |
|---|---|---|---|
| Reference existence (A1) | 31 | 31 | 0 |
| Bibliographic accuracy (A2) | 31 | 31 | ~~1 SERIOUS (DOI misdirection, `[18]`)~~ **VOID 2026-08-17 — see the S1 note below the verdict; nothing was wrong** |
| Ghost citations (A3) | — | — | 0 orphan / 0 dangling (31 cited, 31 listed) |
| Citation context (B1) | 35 of 66 instances (**53%**) | 22 | **13** (4 SERIOUS-class, 9 MEDIUM-class) |
| Citation format (B2) | 31 | 18 | 13 MINOR (banked from Phase A) |
| Statistical data (C1) | 41 reported values | 36 | **5** (1 SERIOUS, 4 MEDIUM/MINOR) |
| Internal consistency (C2) | — | Fail | **3** inconsistencies |
| Figure/table fidelity (C3) | 7 figs + 4 tables | 9 | **2** (1 MEDIUM caption FAIL, 1 MEDIUM table-denominator) + legacy trace-unavailable notes |
| Experiment provenance (C4) | 4 entries / 12 claim links | 10 | **2** (1 SERIOUS confirmed, 1 OVERSTATED) |
| Originality D1 | 33 of 108 paragraphs (**30.6%**) | 33 | 0 CLOSE_MATCH / 0 VERBATIM; 2 uncited-commonplace notes |
| Self-plagiarism D2 | 1 of 2 authors | 1 | 0 (supervisor half = declared scope exclusion) |
| Claim verification (E) | 34 of 46 (HIGH-IMPACT 31, RANDOM 3) | 21 | **13** (6 MAJOR_DISTORTION / UNVERIFIABLE, 7 MINOR_DISTORTION) |

**What passed cleanly and should not be re-litigated at Stage 3:**

- **Tables 1, 3, 4 (all non-Wav2Vec2 rows) reproduce exactly** from `data/synthetic_dataset/results/`. Every mean and std matches to the reported precision — Baseline 0.6106 ± 0.0007, HuBERT-Binary 0.7023 ± 0.0026, real-domain 0.4219 ± 0.0027 / 0.4586 ± 0.0188, and all 22 label-efficiency cells.
- **Matched-pair win/loss counts recomputed from the per-run JSONs: 32/60 and 22/38 — exact.** Fold detail also exact: folds 0010+0013 favour real-only 20/20; fold 0011 favours synthetic 12/13 (0.5613 vs 0.4970 at n=680).
- **Calibration fold means recomputed: 0.413/0.436 → 0.486/0.487 → 0.505/0.511 — exact.** Fold-0011 regression 0.483→0.453 exact; pool prior 3.85%, true TER 18.96% exact.
- **Every Methods hyperparameter matches the code**: Adam 1e-4 / batch 16 / 20 epochs / BiLSTM 2×128 / dropout 0.3; LoRA r=32 α=64 (W2V2) and r=8 α=16 (HuBERT); last-two-layer unfreezing; lr 2e-5 / 15 epochs; δ = 1.0 + 0.08·Δ; λ = 0.30 stochastic rounding; noise ≤ 0.002; jitter 0.85–1.00 on error-bearing utterances only; three speaker profiles. Mode 6 is otherwise CLEAR.
- **§6.3's chi-square statement is CORRECT** and independently reproduced for the full-row test it names (χ²(4) = 6,651–58,360, p < 1e-300, all five classes). The error-conditional test additionally confirms the paper's "matches by construction" claim (χ²(3) = 2.26–3.69, p = 0.297–0.521, all five). LATIC per-tone error rates 6.2–11.0% match the paper's "6–11%".
- **McNemar values are internally exact**: χ²=2957.04 from n₁₀=10,311 / n₀₁=3,841, and χ²=427.90 from 6,875 / 4,653, both under the continuity-corrected formula in `06_statistical_significance.py`.
- The three "false flags to defend, not fix" (synthetic-fitted scaler on real audio, pool-speaker priors, Tone 5 in the confusion matrix) were **not** flagged. They are correct design choices and are declared as such in the passport.

---

## Issue List (sorted by severity)

### SERIOUS (must fix)

| ID | # | Category | Location | Issue | Correct information | Source |
|---|---|---|---|---|---|---|
| IL-SERIOUS-1 | 1 | Citation context | §1.1, §2.1 (4 instances of `[3]`) | Three separate claims are attributed to Laméris et al. (2023): (a) learners "produce ambiguous pitch contours that occupy the acoustic space between canonical targets"; (b) "Tone 3 … most difficult … due to its complex contour and 'creaky voice' phonation at the trough"; (c) "Tone 2 … often confused with the interrogative intonation of English". **None appear in the source.** Full-text search of the PDF returns **0 hits** for *creak*, *phonation*, *trough*, *interrogative*, *ambiguous*, *most difficult*, and *tone 3*. The study uses **pseudowords** in an imitation/picture-naming paradigm and analyses DCT coefficients; Mandarin Tone 3 is never analysed. | Claim (a) is stated almost verbatim in **`[4]` Li et al. 2019** ("ambiguous pronunciations where L2 learners' tone realizations are between two canonical tone categories") — re-cite to `[4]`. Claims (b) and (c) need a real source or must be dropped. | `References/files/627/…Laméris et al. - 2023….pdf` (local full text) |
| IL-SERIOUS-2 | 2 | Data / claim | §4.1 ¶3 | "Our analysis revealed specific error hotspots, such as … the tendency to **neutralize Tone 3 (Dipping) into Tone 2**." The source matrix says the opposite: **T3→T2 = 0.0141 is the *smallest* off-diagonal in the T3 row.** | T3's dominant substitution is **T4 (0.0303)**, then T1 (0.0147), then T2 (0.0141). In fact T4 is the most frequent substitution for T1, T2, T3 *and* T5 — the real hotspot pattern is "→T4", not "T3→T2". | `data/synthetic_dataset/tone_confusion_matrix.json` |
| IL-SERIOUS-3 | 3 | **~~CONFIRMED~~ WITHDRAWN 2026-08-14 — DO NOT ACT ON THIS ROW** | Table 3 (LoRA-Wav2Vec2 row); §6.6; §1.4; §9; Abstract | **WITHDRAWN 2026-08-14 (VERIFIED-BY-EXECUTION): a pinned re-run on `lora_unfrozen/final_best` reproduces the published 0.4236 / 0.5076 / 0.2035 / 99.8% / n=33,729 exactly; the 0.2864 below came from the degenerate `lora_unfrozen_seed42` checkpoint via Step_3's asymmetric `--seed` flag, and the "two independent runs" were the same weights twice. Original erroneous finding retained for the record:** ~~RESOLVED BY REGENERATION 2026-08-13.~~ The reported Wav2Vec2 real-LATIC results — Acc 50.76%, Macro-F1 **0.4236**, Error-F1 0.2035, P 0.1161, R 0.8250, coverage **99.8%** — are produced by **no checkpoint in this repository**. Two independent runs settle it: the default checkpoint (`models/lora_unfrozen/final_best`) and a scholar-executed re-run against `models/lora_unfrozen_seed42/final_best` **both** return Macro-F1 **0.2864**, Acc 0.3238, Error-F1 0.1229, P 0.0670, R 0.7426, n = 24,969, coverage **73.9%** — identical to four decimal places. Additionally, the pre-run backup of `results_real_latic_seed42.json` contained **only** Baseline and HuBERT-Binary: **Wav2Vec2 was never measured at seed 42 at all.** The "0.42–0.46 narrow band" is therefore Baseline 0.4194 and HuBERT-Binary 0.4452 only — Wav2Vec2 was reported inside a band it was never measured in, and actually sits at 0.2864, far below it. | **DO NOT APPLY — this prescription would inject a false number into a correct table.** ~~Report the reproducible number.~~ Table 3 W2V2 row → Acc 32.38 / Macro-F1 0.2864 / Error-F1 0.1229 / P 0.0670 / R 0.7426, coverage 73.9% (24,969/33,788). Rewrite the narrow-band framing in §6.6, §1.4, §9 and the Abstract (see diff D-11). Passport STEP3 corrected 2026-08-13. Net effect: the sim-to-real conclusion **strengthens** — W2V2 does not merely fail to transfer, it collapses well below the other two. | Scholar-executed `07_evaluate_real_latic.py --seed 42 --models w2v2`; `synthetic_dataset/results/real_latic/results_real_latic.json`; `passport.yaml` STEP3 (corrected) |
| IL-SERIOUS-4 | 4 | Citation context | §2.6, Research-Gaps bullet 1 | "Standard TTS augmentation fails to capture the unique prosodic variations and specific error patterns (**e.g., Tone 3 creaky voice**) characteristic of L2 speech `[4]`." `[4]` contains **0 hits** for *creak* and is not about TTS augmentation at all — it is a soft-target/BLSTM mispronunciation-detection paper. | Drop the creaky-voice example or source it properly; re-anchor the TTS-augmentation claim to an augmentation paper (`[8]`/`[20]`/`[9]`). | `References/files/680/…Li et al. - 2019….pdf` |
| ~~IL-SERIOUS-5~~ | — | **WITHDRAWN 2026-08-13** | — | This finding claimed the passport's *"p > 0.05 for most tone classes"* contradicted §6.3's *"p < 0.001 for all five"*. **The claim was wrong.** Full recomputation shows the two records describe different tests, and both are correct: the error-conditional test (diagonal dropped, rows renormalised — the distribution the injector samples from) gives χ²(3) = 2.26–3.69, **p = 0.297–0.521, MATCH for all five**; the full-row test (diagonal included, as `02_validate_tone_distribution.py` computes) gives χ²(4) = 6,651–58,360, **p < 1e-300, DIFFER for all five** — the expected consequence of λ = 0.30 moving ~23 pp of mass off the diagonal. §6.3 explicitly names the full-row test, so no manuscript claim was contradicted. Reclassified to **IL-MINOR-15** (metric under-specification). | See IL-MINOR-15. | Recomputation, both tests, `scratchpad/chi2_audit.py` |
| IL-SERIOUS-6 | 6 | Claim strength vs provenance (C4 check-3, OVERSTATED) | §1.4, Contributions bullets 3 and 4 | "We provide **mathematical and empirical evidence** that the CTC Wav2Vec2 foundation model overfits to the synthesis process itself"; "…**direct evidence** that synthetic-domain performance is dominated by pipeline-specific cues rather than transferable tone discrimination." The passport declares the **artifact-balanced control (vocoded-but-correct tokens) as `executed: false`** and its own `known_limitations` say artifact-overfitting claims "rest on indirect evidence and are hedged accordingly in the manuscript." §1.4 is **not** hedged, and "direct evidence" is precisely what the missing control would have supplied. | Downgrade to the language already used in §8.1/§8.3 (*consistent with*, *indicating*), e.g. "converging indirect evidence". `[STRENGTH-DRIFT: is associated with → causes]` | `passport.yaml` STEP4 `planned_vs_executed[4]`, STEP1 `known_limitations[4]` |

### MEDIUM (must fix)

| ID | # | Category | Location | Issue | Correct information |
|---|---|---|---|---|---|
| IL-MEDIUM-1 | 1 | Citation context | §2.5 PEFT ¶ | "This approach has been successfully applied to **ASR domain adaptation** `[25]`." The LoRA paper evaluates RoBERTa, DeBERTa, GPT-2 and GPT-3 only; it contains no ASR work. | Cite an actual LoRA-for-ASR paper, or drop the ASR clause. |
| IL-MEDIUM-2 | 2 | Citation context | §1.3; §2.4 Signal-Space ¶ | `[23]` (WORLD) is cited for (a) "phase discontinuities, spectral smearing, and quantization noise" and (b) "applying **Local Weighted Regression smoothing**". WORLD's full text has **0 hits** for *artifact* and *smearing*, and one incidental *quantization* (a sampling-spec table); it does not perform LWR. | LWR pitch-contour smoothing is `[1]` (Bu et al. 2025, verified verbatim). Phase-vocoder artifacts need a DSP source. `[23]` remains correct for the vocoder decomposition itself. |
| IL-MEDIUM-3 | 3 | Citation context | §2.3 ¶1 | "'**Speech back-translation**' has proven effective for low-resource tasks `[20]`." The term appears **0 times** in Thai et al. 2019, which uses voice transformation and signal distortion. | `[21]` (Moslem 2024) is the correct source — it explicitly employs "speech back-translation". |
| IL-MEDIUM-4 | 4 | Citation context / data | §1.2 bullet 3 | "Annotated datasets often exhibit extreme class imbalance `[11]` (e.g., **>95% correct vs <5% error**)." The cited corpus is LATIC, whose measured rate is **92.38% / 7.62%** — the paper's own headline number. | Use the real figure, or attribute the >95/<5 illustration to a different corpus. |
| IL-MEDIUM-5 | 5 | Citation context / data | §1.2 ¶1 | "ASR … benefits from **thousands of hours** of native speech (e.g., AISHELL-1 `[6]`)." AISHELL-1 is **"over 170 hours"** per its own paper — off by more than an order of magnitude. | Either change to "hundreds of hours" or exemplify with a genuinely multi-thousand-hour corpus (e.g. WenetSpeech). |
| IL-MEDIUM-6 | 6 | Claim strength / internal consistency | Abstract; §8.4; §9 vs §6.7 | Abstract: models "**never** outperform" scratch; §8.4 and §9: scratch matches or exceeds "at **every** annotation budget". §6.7 itself correctly says "**nearly every**". At n = 42 the Baseline finetune aggregate (0.4898 ± 0.0188) **exceeds** scratch (0.4885 ± 0.0271). | Align the absolutes to §6.7's "nearly every" / "at all but the smallest budget". `[STRENGTH-DRIFT: nearly every → every]` |
| IL-MEDIUM-7 | 7 | Data | §8.4 | "both collapse into over-flagging (**35–54%** predicted error rates against 7.6% prevalence)". Recomputed predicted-error rates across the six on-disk real runs: Baseline 45.0 / 42.9 / 41.1%, HuBERT 38.6 / **27.6** / 39.5%. The stated lower bound excludes the HuBERT seed-123 run. | Report **28–54%**, or state that the range covers seed-42 runs only. |
| IL-MEDIUM-8 | 8 | Data | §4.2, Victim-selection bullet | "the full row, whose **diagonal mass is 0.92–0.94**". Actual LATIC diagonals: **0.8897, 0.9151, 0.9177, 0.9321, 0.9378** — three of five fall below 0.92. | State **0.89–0.94**. (The dependent "≈2.4% realized errors" figure survives: 0.30 × 7.62% ≈ 2.3%.) |
| IL-MEDIUM-9 | 9 | Citation context | §1.2 bullet 2 | "This leads to **low inter-annotator agreement** and 'soft labels' … `[4]`." `[4]` has **0 hits** for *agreement* / *inter-annotator*; it motivates soft targets from acoustic ambiguity, not from annotator disagreement. | Drop the agreement clause or cite a study that measured it. |
| IL-MEDIUM-10 | 10 | Citation context | §2.1 Evolution ¶ | "the state-of-the-art Conformer `[18]` further **obviate[s] the need for explicit forced alignment**." `[18]` has **0 hits** for *forced alignment* and is an accented-Mandarin ASR paper, not an MDD/alignment paper. | Re-source the alignment-free claim, or restrict `[18]` to the Conformer-architecture mention. |
| IL-MEDIUM-11 | 11 | Figure caption fidelity (C3 check-2) | Figure 2 caption | "The **alignment of class probabilities confirms the fidelity** of our statistical error injection pipeline." Directly contradicted by §6.3 ("the marginal per-tone error rates are **not** matched"; "the test therefore does not validate generalisability") and by recomputation (p ≈ 0, all five classes; synthetic per-tone error ≈ 30% vs LATIC 6–11%). | Rewrite to what the figure actually shows, e.g. "tone-class marginals are preserved; per-tone error rates are deliberately elevated by design (see §6.3)". |
| IL-MEDIUM-12 | 12 | Methodology disclosure (Mode 6) | §4.2 Acoustic Perturbation ¶ | The WORLD F0 scaling locates syllables by **uniform frame division** (`frames_per_syl = len(f0) // total_syl`), with no forced alignment — so the perturbation is applied to an assumed, not measured, syllable span. This approximation is disclosed for HuBERT *evaluation* (§4.3) but not for error *injection*, where it bears directly on whether the injected error lands on the intended syllable. | Add one sentence to §4.2 and to the Limitations. |
| IL-MEDIUM-13 | 13 | Data | §6.7 ¶2 | "the exception is again speaker 0011, where fine-tuning on error-dense data raises **error-class F1 to 0.32–0.39**." Across fold-0011 runs, error-F1 spans **0.001–0.388**; only HuBERT at n = 680 (0.381 finetune, 0.388 scratch) and HuBERT n = 340 (0.303) reach that band. Baseline fold-0011 at n = 680 averages ≈ 0.20. | Scope the claim: "for HuBERT at the largest budgets (n ≥ 340), error-class F1 reaches 0.30–0.39". |
| IL-MEDIUM-14 | 14 | Internal consistency | §1.4, Contributions bullet 4 | "Neither paradigm transfers (**Macro-F1 ≈ 0.42 for both Baseline and Wav2Vec2**)" — a stale two-model formulation that omits HuBERT-Binary (0.459), contradicting the abstract, §6.6 and Table 3, all of which report three systems. | Update to the three-model band 0.42–0.46. |
| IL-MEDIUM-16 | 16 | Uncited + contested methods justification | §4.3, Layer Unfreezing Strategy | "**Theoretical analysis suggests** that lower layers of SSL models encode phonetic information (phones), while higher layers encode prosodic and suprasegmental information." This carries **no citation**, and the layer-wise-probing literature reports a different (roughly inverted) picture: lower layers carry acoustic/speaker/prosodic detail, *middle* layers carry the strongest phonetic content, and wav2vec2's top layers revert toward the pretraining objective (Pasad et al., arXiv:2107.04734; arXiv:2210.07185). Methods-critical: it is the stated justification for unfreezing the top two encoder layers. | Cite the layer-wise-analysis literature and restate accurately, or reframe the unfreezing choice as an empirical/pragmatic decision rather than a theoretically motivated one. |
| IL-MEDIUM-15 | 15 | Citation context | §2.1, final sentence | "these data-hungry deep learning methods remain constrained by the scarcity of large-scale, high-quality **L2 datasets** `[3]`." `[3]` is a phonetics production study with no dataset-scarcity content. | Re-cite to `[1]`, `[7]`, or `[14]`. |

### MINOR (recommended)

| ID | # | Category | Location | Issue | Suggestion |
|---|---|---|---|---|---|
| IL-MINOR-1 | 1 | Data | §6.4 | W2V2 "predicts the error class for **75.3%** of all test tokens"; the stored CM gives 18,882/24,950 = **75.7%**. | Correct to 75.7%. |
| IL-MINOR-2 | 2 | Data | §4.4 | "a **sevenfold** range" of per-speaker TERs; 18.96/2.86 = **6.6×**. | "roughly sixfold". |
| IL-MINOR-3 | 3 | Claim precision | §9 | "recovers **roughly two thirds of the raw collapse**" — denominator unstated. Against the oracle ceiling it is 79% (Baseline) / 68% (HuBERT); against the majority-class null it is >100%. | State the denominator explicitly. |
| IL-MINOR-4 | 4 | Citation context | §4.3 | "`[27]` … pre-trained natively on **10,000 hours** of Mandarin". The figure is correct (WenetSpeech L, 10k h) but is a property of the *TencentGameMate checkpoint*, not of Hsu et al. `[27]`. | Cite the model card alongside `[27]`. |
| IL-MINOR-5 | 5 | Citation context | §2.3 | "…tone contour **required for MDD training**" attributed to `[22]`; ToneUnit has 0 hits for *MDD*/*mispronunciation* — it is a TTS paper. | Mark the MDD extrapolation as the authors' inference. |
| IL-MINOR-6 | 6 | Citation context | §3 | "synthesis artifacts constitute reliably machine-detectable cues … `[10]`". A reasonable inference from a synthetic-speech-detection dataset paper, but `[10]` never uses *artifact*, *vocoder*, or *cue*. | Soften to "consistent with". |
| IL-MINOR-7 | 7 | Methodology disclosure | §4.2 | Per-utterance **peak normalisation** is applied after noise addition (`wav / (max|wav| + 1e-9)`); undisclosed. | Add to §4.2. |
| IL-MINOR-8 | 8 | Precision | §4.1 | "speakers of diverse L1 backgrounds" — LATIC has exactly **four** speakers; disclosed only later, in §4.4. | State n = 4 on first mention. |
| IL-MINOR-9 | 9 | Table fidelity (C3) | Table 2 | The row is labelled **n = 2,847** but the percentages (28.9% / 71.1%) are over the **1,549 decoded** tokens; the 1,298 blank-collapsed tokens are disclosed only in §8.3. | Put the decoded denominator in the table itself. |
| IL-MINOR-10 | 10 | Format (B2) | References | DOI omitted on `[6] [15] [16] [17] [20] [27] [28] [30] [31]`; page range 66245–66256 omitted on `[19]`; `[7]` gives the arXiv DOI against an Interspeech venue; `[25]` uses "et al" after 3 authors while `[9]`/`[28]` list all; `[29]` Piper was archived 2025-10 and migrated to OHF-Voice/piper1-gpl. | Normalise before submission (Elsevier numeric). |
| IL-MINOR-12 | 12 | Uncited commonplace | §2.3 | "standard TTS generated audio is often 'too perfect,' mimicking clean studio acoustics" — accurate and widely established, but uncited. | Cite an environment-aware-TTS or TTS-artifact source. |
| IL-MINOR-16 | 16 | Technical imprecision | §1.2, bullet 2 | "L2 tone production is often ambiguous, occupying a **spectral** space between canonical tone targets." Tone ambiguity is an F0/pitch-contour phenomenon, not a spectral-envelope one — the paper's own Theoretical Framework rests on that very distinction (MFCCs discard spectral detail yet retain tone-relevant F0). An acoustics reviewer will catch this. | "occupying a **pitch space**" or "an intermediate region of F0 space". Folded into diff D-12. |
| IL-MINOR-15 | 15 | Metric under-specification (was IL-SERIOUS-5) | `passport.yaml` STEP1; §6.3 | Neither record stated **which** chi-square test its p-value belonged to in a way that survives side-by-side reading, which made the passport and §6.3 appear to contradict each other. Both are in fact correct about different tests (see the withdrawn IL-SERIOUS-5 row for the full statistics). The passport's "for most tone classes" also understated the result — the error-conditional test matches on **all five**. | Passport corrected 2026-08-13 to state both tests with their statistics. **Manuscript opportunity, not a defect:** §6.3 asserts the off-diagonal distribution "matches LATIC by construction" but never quantifies it; adding "error-conditional χ²(3) = 2.26–3.69, p = 0.297–0.521 across the five tones" would substantiate the paper's own claim with evidence it already has. |
| IL-MINOR-13 | 13 | Repository layout (fixed) | repo root | A reorg had moved `LATIC/` and `synthetic_dataset/` under `data/`, breaking Step_1–Step_4, which resolve `BASE_DIR = SCRIPT_DIR.parent.parent` to the project root. **This was a layout regression, not a code defect** — an earlier draft of this report misdiagnosed it as a stale path constant; that was wrong. No code was changed, so the scripts that produced the published results remain byte-identical to what originally ran. Both directories were restored to the project root on 2026-08-13 and Step_1–Step_4 are runnable again; the path invariant is now recorded in `CLAUDE.md`. | No action. Do not reintroduce the `data/` layout. |
| IL-MINOR-14 | 14 | Known-broken path (deliberate) | `Step_1/01_generate_synthetic_audio.py:61` | Expects `scripts/piper_zh-cn_model`; Piper lives at `code/piper_zh-cn_model`. Blocks only regeneration of the synthetic audio corpus — no reported result depends on re-running it. | Left unfixed by scholar decision; recorded so it is not rediscovered as a defect. |
| IL-MINOR-11 | 11 | Passport hygiene | `passport.yaml` | Three stale entries vs v4.3: STEP2 `known_limitations` claims "the manuscript text states [grad-accum] 2" (v4.3 states no grad-accum figure); STEP1 `known_limitations` claims a "Noisy Channel" profile in the manuscript (v4.3 correctly lists three profiles); STEP1 `repro_lock` describes "Bernoulli(0.30) candidacy" where the code and the manuscript both use stochastic rounding of λ·N. | Refresh against v4.3. |

---

## Evidence-class and falsifier register (CLAUDE.md § Evidence standard)

Applied 2026-08-13 to every open finding. `VERIFIED-BY-EXECUTION` = a file was read or a script run and produced the contradicting value. `INFERRED-FROM-COMPARISON` = two records disagree; lower confidence, must not carry equal severity.

**Extraction positive controls.** Every "0 hits" claim below rests on PyMuPDF full-text extraction whose function was verified on the same document with terms that *should* appear: `[3]` → *pseudoword* 20 hits, *dipping* 4, *"T2 "* 12 (114,573 chars); `[4]` → *soft target* 20, *BLSTM* 80 (68,547 chars); `[25]` → *RoBERTa* 24, *GPT-3* 54 (82,694 chars). A null result from a demonstrably working extractor is evidence; a null from an unverified one is not. **Shared falsifier for all PDF probes:** text rendered as vector/raster image rather than a text layer would be invisible to extraction — no OCR pass was run.

### SERIOUS

| ID | Class | Primary evidence | Falsifier |
|---|---|---|---|
| IL-SERIOUS-1 | **VERIFIED-BY-EXECUTION** | `References/files/627/…Laméris…pdf`, full text: 0 hits for *creak*, *phonation*, *trough*, *interrogative*, *ambiguous*, *most difficult*, *tone 3*. Study design is pseudoword imitation + picture naming with DCT analysis. | Any occurrence of those terms in the published SAGE version or its supplementary materials; or the claims appearing in figure-embedded text. |
| IL-SERIOUS-2 | **VERIFIED-BY-EXECUTION**, referent caveat | `synthetic_dataset/tone_confusion_matrix.json`, T3 row: `{1: 0.0147, 2: 0.0141, 3: 0.9321, 4: 0.0303, 5: 0.0087}` — T3→T2 is the **smallest** off-diagonal, T3→T4 the largest. Corroborated: Figure 2's left panel LATIC bars (8.2/8.5/6.8/6.2/11.0%) reproduce from this same file to 2 d.p., so it is the artifact behind the paper's own figure. | A per-L1 or per-speaker confusion matrix in which T3→T2 dominates. **Falsifier status: no such artifact exists** — `00_extract_latic_tone_confusion.py` emits exactly one pooled matrix (single `json.dump`, line 123) and has no per-L1 path. The manuscript's neighbouring "for certain L1 groups" qualifier is likewise unsupported by any artifact. I cannot exclude that the claim came from an analysis that was never preserved. |
| IL-SERIOUS-4 | **VERIFIED-BY-EXECUTION** | `References/files/680/…Li et al. 2019…pdf`, full text: 0 hits for *creak*. Paper is soft-target/BLSTM mispronunciation detection, not TTS augmentation. | As IL-SERIOUS-1. |
| IL-SERIOUS-6 | **MIXED — recommend downgrade to MEDIUM** | Premise VERIFIED-BY-EXECUTION: the artifact-balanced control was not run (`passport.yaml` STEP4 `executed: false`; no control corpus under `synthetic_dataset/`). Severity judgment INFERRED-FROM-COMPARISON: whether "direct evidence"/"mathematical and empirical evidence" overstates is an interpretive call about what counts as direct. | Executing the artifact-balanced control and finding it supports the claim; or accepting that "direct evidence" was meant colloquially, in which case only §1.4's register needs softening, not its substance. Per the standard's rule 2, this must not sit at the same severity as the three above. |

### MEDIUM

| ID | Class | Primary evidence / falsifier |
|---|---|---|
| IL-MEDIUM-1 `[25]` LoRA→ASR | **VERIFIED-BY-EXECUTION** (upgraded — previously abstract-only) | Full text, 82,694 chars: *ASR* 0, *automatic speech* 0, *audio* 0, *wav2vec* 0, *domain adaptation* 0. Falsifier: an ASR experiment in a version not in `References/`. |
| IL-MEDIUM-2 `[23]` WORLD artifacts / LWR | **VERIFIED-BY-EXECUTION** | 0 *artifact*, 0 *smearing*; single *quantization* in a sampling-spec table. Falsifier: as IL-SERIOUS-1. |
| IL-MEDIUM-3 `[20]` back-translation | **VERIFIED-BY-EXECUTION** | 0 hits *back-translation* / *back translation*; `[21]` contains it. Falsifier: as IL-SERIOUS-1. |
| IL-MEDIUM-4 ">95%/<5%" vs LATIC 7.62% | **INFERRED-FROM-COMPARISON — weakened** | The `[11]` marker attaches to "extreme class imbalance"; the parenthetical may be a generic illustration rather than a LATIC figure. Falsifier: confirmation that the parenthetical was never intended as LATIC-specific — in which case this is a clarity note, not a data error. |
| IL-MEDIUM-5 AISHELL-1 "thousands of hours" | **VERIFIED-BY-EXECUTION**, parse caveat | AISHELL-1 paper: "over 170 hours", 400 speakers. Falsifier: reading "e.g." as exemplifying *native speech* rather than *thousands of hours*, which is a legitimate parse and would reduce this to a phrasing nit. |
| IL-MEDIUM-6 "never"/"every" vs n=42 | **VERIFIED-BY-EXECUTION** | `aggregate_efficiency.json`: `finetune_n42` 0.4898 ± 0.0188 > `scratch_n42` 0.4885 ± 0.0271. Falsifier: a decision that a 0.0013 aggregate difference inside overlapping SDs does not count as "outperform" — defensible, but then §6.7's own "nearly every" should be "every" too, and the two must agree. |
| IL-MEDIUM-7 "35–54%" | **VERIFIED-BY-EXECUTION** | Predicted-error rates recomputed from all six real-domain confusion matrices: 45.0 / 42.9 / 41.1 / 38.6 / **27.6** / 39.5%. Falsifier: an intended restriction to canonical seed-42 runs — which still yields 38.6–54%, not 35%. |
| IL-MEDIUM-8 diagonal 0.92–0.94 | **VERIFIED-BY-EXECUTION** | Diagonals 0.8897 / 0.9151 / 0.9177 / 0.9321 / 0.9378. Falsifier: none identified; the file is the injector's own input. |
| IL-MEDIUM-9 "inter-annotator agreement" `[4]` | **VERIFIED-BY-EXECUTION** | 0 hits *agreement* / *inter-annotator*. Falsifier: as IL-SERIOUS-1. |
| IL-MEDIUM-10 `[18]` forced alignment | **VERIFIED-BY-EXECUTION** | 0 hits *forced alignment*. Falsifier: as IL-SERIOUS-1. |
| IL-MEDIUM-11 Figure 2 caption | **REVISED — see below** | Original justification was partly wrong; restated. |
| IL-MEDIUM-12 uniform frame division | **VERIFIED-BY-EXECUTION** | `01_generate_synthetic_audio.py:288` `frames_per_syl = len(f0) // total_syl`. Falsifier: none — it is the executed code. Only the disclosure judgment is arguable. |
| IL-MEDIUM-13 fold-0011 "0.32–0.39" | **VERIFIED-BY-EXECUTION** | Per-run error-F1 on fold 0011 spans 0.001–0.388; only HuBERT n≥340 reaches the band. Falsifier: an intended scope of "HuBERT at the largest budgets", which is the proposed fix. |
| IL-MEDIUM-14 §1.4 stale two-model | **VERIFIED-BY-EXECUTION** | Both passages read; §1.4 omits HuBERT while abstract/§6.6/Table 3 report three systems. Falsifier: none. |
| IL-MEDIUM-15 `[3]` dataset scarcity | **VERIFIED-BY-EXECUTION** | Topic mismatch confirmed against full text. Falsifier: as IL-SERIOUS-1. |
| IL-MEDIUM-16 SSL layer ordering | **SPLIT — recommend downgrade to MINOR** | *Uncited*: VERIFIED-BY-EXECUTION (no citation present). *Contested*: **INFERRED-FROM-SEARCH-SUMMARY** — I compared against WebSearch result summaries of Pasad et al. and arXiv:2210.07185, **not their full texts**. Under this standard that is below `INFERRED-FROM-COMPARISON` and cannot support a MEDIUM. Falsifier: full-text reading of the layer-wise-probing literature confirming the manuscript's ordering for wav2vec2/HuBERT specifically. **Recommended action: obtain the two PDFs and re-check before asserting the literature disagrees.** |

### IL-MEDIUM-11 restated (Figure 2 caption)

My original wording — "directly contradicted by §6.3" — was **wrong**, and wrong for the same reason as the withdrawn IL-SERIOUS-5: I compared a caption about *class probabilities* against §6.3's statement about *chi-square tests*, which are different quantities.

I have since read the figure itself (`figures/figure2_distribution.png`). It has two panels:

- **Left — "Per-Tone Error Rate: LATIC vs Synthetic":** LATIC 8.2 / 8.5 / 6.8 / 6.2 / 11.0% against Synthetic 29.8 / 30.0 / 29.8 / 30.1 / 30.4%. A deliberate ~4× divergence, with an inset note explaining that the two are differently defined. *(Both series reproduce exactly from my independent recomputation — a positive control on the underlying artifact.)*
- **Right — "Tone-Class Distribution: Reference vs Produced":** 16.8/18.2, 20.5/20.3, 17.8/17.5, 34.3/32.3, 10.6/11.7. Closely aligned.

So "the alignment of class probabilities" is a fair description of the **right** panel. The residual defect is narrower than I claimed and remains real: reference-vs-produced marginals staying similar shows only that injection did not skew the tone inventory — it does **not** "confirm the fidelity of the statistical error injection pipeline," and the caption makes no mention of the left panel's intentional 4× divergence sitting in the same figure. **Class: INFERRED-FROM-COMPARISON** (an interpretive judgment about caption support, not a computed contradiction). **Falsifier:** reading "fidelity" as referring only to tone-inventory preservation, which the right panel does establish.

**Better fix now available:** the error-conditional chi-square (χ²(3) = 2.26–3.69, p = 0.297–0.521, all five tones) *does* confirm injection fidelity, quantitatively. Putting that in the caption replaces a weak inference with a strong result the project already owns.

## Phase D — Originality

| Grade | Paragraphs | Proportion |
|---|---|---|
| ORIGINAL | 22 | 67% |
| COMMON_KNOWLEDGE | 9 | 27% |
| PARAPHRASE | 2 | 6% |
| CLOSE_MATCH | 0 | 0% |
| VERBATIM | 0 | 0% |

### D1-REUSE-1 — close paraphrase of a distinctive formulation in `[4]` (2 instances)

Added 2026-08-13 at scholar request; found via Phase B rather than the D1 phrase sample, so it is logged here as a text-reuse item in its own right, not only as a citation defect.

**Source, `[4]` Li et al. 2019, abstract:**
> "we characterize **ambiguous** pronunciations where L2 learners' tone realizations are **between two canonical tone categories** by relaxing hard target labels to soft targets…"

**Manuscript §1.2, bullet 2** (cites `[4]` — attribution correct):
> "L2 tone production is often **ambiguous**, occupying a spectral space **between canonical tone targets**."

**Manuscript §2.1** (cites `[3]` — attribution wrong, see IL-SERIOUS-1):
> "learners frequently produce **ambiguous** pitch contours that occupy the acoustic space **between canonical targets**."

**Grade: PARAPHRASE, not VERBATIM.** No run of 20+ consecutive identical words; the longest shared contiguous span is "between canonical" (2 words), with "ambiguous" and "canonical … targets/categories" reused as a unit. What raises it above ordinary paraphrase is that `ambiguous realizations lying between canonical tone categories` is `[4]`'s **distinctive framing**, restated twice with light lexical substitution (*categories*→*targets*, *pronunciations*→*pitch contours*/*production*).

**Severity: MINOR** on its own (§1.2 cites the source correctly, so that instance is legitimate close paraphrase). It escalates in §2.1, where the same borrowed formulation is attributed to `[3]`, a paper that does not contain it — reuse plus misattribution. Reword **both**, not just the citation; see diff D-12.

**D1 sampled 33 of 108 substantive paragraphs = 30.6%, meeting the Mode-1 requirement of ≥30%.** Coverage spans every chapter: §1.1–1.4, §2.1–2.6, §3, §4.1–4.4, §5, §6.1, §6.4, §6.6, §6.7, §7, §8.1–8.5, §9 and Future Directions. Method: 8–14-word characteristic phrases quote-searched. **No CLOSE_MATCH and no VERBATIM anywhere in the sample** — the prose is the authors' own throughout.

The 9 COMMON_KNOWLEDGE paragraphs are field commonplaces expressed in original wording (tonal-language typology, the GOP likelihood-ratio description, the LoRA mechanism, spectral smearing, the low-resource definition, the epistemic/aleatoric distinction). Two of them are worth a citation rather than a plagiarism concern and are filed as IL-MINOR-12 and IL-MEDIUM-16.

**D2 self-plagiarism:** El Mehdi Majoug — no prior publications located; no self-plagiarism risk identified. Hongjie Wan — **declared scope exclusion** (standing user instruction: do not search the supervisor's publications). D2 is therefore complete for 1 of 2 authors by design, and this is recorded rather than treated as a defect.

---

## Phase E — Claim Verification

| Verdict | Claims | Proportion |
|---|---|---|
| VERIFIED | 21 | 62% |
| MINOR_DISTORTION | 7 | 21% |
| MAJOR_DISTORTION | 4 | 12% |
| UNVERIFIABLE | 2 | 6% |
| UNVERIFIABLE_ACCESS | 0 | 0% |

Selection (#549): 46 claims extracted; HIGH-IMPACT 31 (audited 100%), RANDOM sentinel 3, NOT-SELECTED 12. The MAJOR_DISTORTION / UNVERIFIABLE set maps to IL-SERIOUS-1 (×3 claims: two UNVERIFIABLE, one MAJOR), IL-SERIOUS-2, IL-SERIOUS-4 and IL-SERIOUS-6.

**Scope-conformance advisory (#547):** `[E4-SKIPPED: no scope context]` — this is a mid-entry run with no Stage 1 RQ Brief, so no `scope` object exists to compare against. Not guessed.

**Novelty-claim advisory (#548), advisory-only, may remain open on PASS:**

| ID | Location | Wording | Classification | Note |
|---|---|---|---|---|
| ADV-E5-1 | §2.6, bullet 3 | "The interaction between LoRA-adapted SSL models and the digital artifacts present in vocoded synthetic training data **remains an under-explored area**." | **UNRESOLVED** | Asserts an absence of literature with no documented `search_strategy` and no `last_searched_at` in the passport. Recommended bounded form: "we found no prior study of … in [databases] as of [date]". |

**Claim-strength drift (#569):** `[E6-SKIPPED: no prior draft]` — the v4→v4.3 diff is not block-anchored, so the deterministic ladder check cannot run. Two drifts were nevertheless caught by hand and are filed as IL-SERIOUS-6 and IL-MEDIUM-6; both sit exactly where `CLAUDE.md` predicted (claims strengthened during the v4→v4.3 revision).

**Token conservation (#570):** not applicable — no revision patch this round.

---

## Phase C4 — Experiment Provenance & Claim Alignment (#260)

> **This check verifies disclosure and claim-to-provenance fidelity. It does not judge whether the experiment was correctly designed, run, statistically adequate, or reproducible by ARS.**

**D7 declaration-anchored anti-skip:** PASS. `experiment_intake_declaration: {status: experiments_declared}` present; `experiment_provenance[]` non-empty (4 entries); no status/content contradiction. Treated as post-#260 (`repro_lock.ars_version: 3.19.0`).

**Check 0 (well-formedness):** all 4 entries carry every required key. PASS.
**Check 1 (completeness):** all referenced `experiment_id`s resolve; no dangling pointers. PASS.
**Check 2 (planned-vs-executed):** the single `executed: false` entry (STEP4 artifact-balanced control) carries a `skip_reason`. PASS — **but see EA-003**, where a claim leans on the absent control.
**Check 3 (claim-result fidelity):**

| finding_id | Claim | Experiment | Verdict | Rationale |
|---|---|---|---|---|
| EA-001 | Table 3 W2V2 row, Macro-F1 0.4236 @ 99.8% coverage | STEP3-zeroshot-real | **~~NOT_SUPPORTED_BY_PROVENANCE~~ WITHDRAWN 2026-08-14 — the claim reproduces exactly on the pinned default checkpoint; passport reverted** | Two checkpoints both return 0.2864 @ 73.9%; the manuscript value originates from no run. Passport corrected to 0.2864 on 2026-08-13. → IL-SERIOUS-3 |
| EA-002 | §6.3 "p < 0.001 for all five tone classes" | STEP1-synthetic-corpus | **ALIGNED** (revised from NOT_SUPPORTED_BY_PROVENANCE, 2026-08-13) | Recomputation confirms the manuscript exactly for the full-row test it names (χ²(4) = 6,651–58,360, p < 1e-300). The passport's differing figure describes the error-conditional test (p = 0.297–0.521), which is also correct. No misalignment. → IL-MINOR-15 |
| EA-003 | §1.4 "mathematical and empirical evidence" / "direct evidence" of artifact overfitting | STEP4-calibration-efficiency | **OVERSTATED** | The control that would supply direct evidence is `executed: false`; the entry's own limitations say the claims rest on indirect evidence. → IL-SERIOUS-6 |
| EA-004 … EA-012 | Tables 1/4, calibration means, matched-pair counts, negative results | STEP1–STEP4 | **ALIGNED** (9 rows) | All reproduce exactly from the declared `result_file`s. |

**Check 4 (negative-result / limitation visibility):** PASS. All five declared negative results — W2V2 collapse, sub-null zero-shot transfer, the refuted pretraining hypothesis, the ≈0.51 oracle ceiling, and the fold-0011 correction regression — are surfaced in Results/Discussion/Limitations. The skipped artifact-balanced control is named in the Limitations and Future Directions. **No negative result has been quietly dropped.**

---

## Phase C3 — Figure/Table Caption Fidelity (#261)

No Figure Package and no `figure_table_trace[]` exist (the figures predate the ARS pipeline entry). Per the legacy rule this is **PASS WITH NOTES — trace-unavailable** for all 7 figures and 4 tables, *not* a silent pass. Substantive caption claims were nevertheless checked by hand against the data:

- Figures 1, 3, 4, 5, 6, 7 and Tables 1, 3, 4: captions warranted by the underlying data. PASS.
- **Figure 2 caption: FAIL** (check 2, caption-claim support) → IL-MEDIUM-11.
- **Table 2: denominator mismatch** → IL-MINOR-9.

---

## AI Research Failure Mode Checklist (7 modes) — BLOCKING

| # | Mode | Status | Evidence |
|---|---|---|---|
| 1 | Implementation bug passing self-review | **CLEAR** | Every reported number except the W2V2 rows traces to a saved JSON; confusion matrices sum to the stated token counts; error bars vary properly across conditions; no suspiciously round constants. |
| 2 | Hallucinated citation | **SUSPECTED — CONFIRMED by scholar 2026-08-13** | ~~Phase A DOI misdirection on `[18]`~~ **VOID 2026-08-17 — no DOI defect existed in either the manuscript or the .bib (see S1 note);** Phase B found 8 claims attributed to sources that do not contain them (IL-SERIOUS-1, -4; IL-MEDIUM-1, -2, -3, -9, -10, -15). This is the "attributed a finding it does not contain" limb of Mode 2. **Scholar disposition: Confirm** — all eight are correctable by re-citation or by dropping the unsupported clause; none require new experiments. Scholar additionally directed that the `[3]`→`[4]` case be **reworded, not merely re-cited**, since re-citation would leave `[4]`'s distinctive wording in place; logged as D1-REUSE-1 and diff D-12. Resolution tracked to Stage 4.5. |
| 3 | Hallucinated experimental result | **~~CONFIRMED~~ WITHDRAWN 2026-08-14 — see notice at top; nothing was hallucinated** | The benign explanation was tested and failed. Both candidate checkpoints return Macro-F1 0.2864 @ 73.9% coverage, identical to 4 d.p.; the published 0.4236 @ 99.8% exists nowhere. The seed-42 results file never contained a Wav2Vec2 entry, so the model was never evaluated at that seed before this gate. This is a reported experimental result with no originating run — the definition of the mode. Correction path is clear and is an evidentiary *improvement* (IL-SERIOUS-3, diff D-11). |
| 4 | Shortcut reliance | **SUSPECTED — DECISION DEFERRED, control pre-registered 2026-08-13** | Superseded plan: rather than Override, the artifact-balanced control is being executed. Scoped and benchmarked at ~45 min / ~790 MB, needs no Piper and no retraining, so the original `skip_reason` ("out of scope for this study's compute budget") was **falsified and has been corrected in the passport**. Pre-registered as `STEP5-artifact-control` with the interpretation of every outcome — including the mandatory §1.4/§6.5/§8.3 revisions on a flat C1, and the C0 confirm/clear asymmetry — fixed *before* code was written. Scripts: `code/Step_5/01_make_artifact_control.py`, `02_eval_artifact_control.py`. Mode 4 and IL-SERIOUS-6 both resolve on the result. |
| 4 | *(prior assessment, retained)* | SUSPECTED | The artifact-balanced control that would rule the shortcut in or out was not run (`executed: false`, declared). Disclosure is good, but §1.4 asserts the mechanism as established fact (IL-SERIOUS-6). Flag-only in principle; blocks here because the unhedged claim is live. |
| 5 | Bug reframed as novel insight | **SUSPECTED** | Wav2Vec2's 0.388 collapse is the flagship artifact-overfitting exhibit (§1.4, §6.5 "clear evidence", §8.3 "strong evidence") while §Limitations 2 documents that 2 of 3 CTC re-runs collapsed to 8.8%/10.4% coverage. Training instability is a competing explanation for the same number and is not ruled out. |
| 6 | Methodology fabrication | **CLEAR** | Every Methods hyperparameter, corpus size, split ratio, seed set and perturbation constant verified line-by-line against `code/Step_1`–`Step_4`. Only two undisclosed implementation details found (IL-MEDIUM-12, IL-MINOR-7) — omissions, not fabrications. |
| 7 | Frame-lock | **CLEAR** | The v4→v4.3 revision already re-framed the paper from "baseline beats SSL" to a diagnostic study when the HuBERT-Binary result contradicted the original thesis. That is the opposite of frame-lock. No "in hindsight"/"we realized later" tells. |

**[SUPERSEDED 2026-08-16: all modes now resolve CLEAR against v4.4 — Mode 3 withdrawn; Modes 1/2/4/5 resolved. See activeContext.]** **Block condition met:** modes 2, 3, 4 and 5 are SUSPECTED. Per the checklist there is no `--no-block` escape hatch; the user must Confirm, Override-with-reasoning, or Revise for each.

---

## Tool Limitation Disclaimer

> This report's originality check (Phase D) uses WebSearch for heuristic comparison and is not professional plagiarism-detection software (Turnitin / iThenticate). Coverage is limited to publicly searchable literature and to a 30.6% paragraph sample, so missed detection remains possible. Treat these results as preliminary screening only; run a professional duplicate check before submission.

> Cross-model verification was **not** applied at this gate. All verdicts are single-family (Claude). Per `shared/cross_model_verification.md`, ungrounded second-model verdicts never count as agreement, and DeepSeek probed as ungrounded.

---

## Audit Trail (abridged)

- **Manuscript text:** `body.md`, extracted from the v4.3 docx via Pandoc; 516 lines, 108 substantive paragraphs, 66 citation instances over 31 references.
- **Phase B:** 35 citation instances checked. Local full-text PDFs (`References/files/`) extracted with PyMuPDF and keyword-probed for the exact attributed claims (refs 1, 4, 6, 9, 10, 18, 20, 21, 22, 23); WebFetch used for refs 24, 25, 27; WebSearch for ref 11.
- **Phase C:** every reported number recomputed from `data/synthetic_dataset/results/**`. Matched-pair win/loss and calibration fold means recomputed from the per-run JSONs (`b1_map.py` and inline scripts). Chi-square GoF re-derived from `metadata/all_metadata.json`. Methods constants diffed against `code/Step_1/01`, `Step_2/01-03`.
- **Phase D:** 8 distinctive 8–14-word phrases quoted-searched; 0 matches above COMMON_KNOWLEDGE. Author search for "El Mehdi Majoug" returned no prior publications.
- **Phase E:** claim registry built from the abstract, §1.4, §6.1–6.7, §8 and §9; verdicts cross-referenced to the Phase B/C evidence above.

---

## Required next steps

1. ~~**Resolve IL-SERIOUS-3** first — it is the only issue that could change a reported table, and it gates Modes 3 and 5.~~ **[WITHDRAWN — no action; Table 3 is correct as published.]**
2. Fix IL-SERIOUS-1, -2, -4 (citation/data corrections) and IL-SERIOUS-6 (claim strength). IL-SERIOUS-5 is withdrawn — no action.
3. Work the 16 MEDIUM items.
4. ~~Complete Phase D1 to ≥30%~~ — DONE 2026-08-13 (30.6%, clean).
5. Acknowledge each of the four SUSPECTED failure modes (Confirm / Override-with-reasoning / Revise).
6. Re-verify the corrected items (round 1 of a maximum 3), then re-run this gate.

Note that steps 1–3 touch the same passages that the **R1–R7 supervisor checklist** will rewrite (R3 abstract, R4 numbering, R7 consolidation). Sequencing the integrity corrections *before* R7 avoids fixing the same sentences twice; sequencing them *after* risks the corrections being lost in the restructure. Recommendation: fix the SERIOUS items now (they are localised), then run R7 → R4 → R3, then re-verify.
