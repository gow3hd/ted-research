# Project Brief

**Project:** Mandarin Tone Error Detection (TED) via synthetic speech and empirical tone simulation
**Paper (WORKING, since 2026-08-15):** **v4.4** — `Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx`, created from v4.3 and now carrying **R0** (numeric/claim corrections), **R7** (structure), **R4** (numbering), **R3** (abstract), the R4-residual clearance and the 2026-08-16 figure renumber. **v4.3 remains canonical for anything not yet corrected and must not be edited.** Prior: v4.3 — `Leveraging_Synthetic_Mandarin_Speech_TED_v4.3.docx` (in Cowork folder `Final research` and this repo's `paper/`); a 4-page SPL letter condensation also exists (`SPL_Letter_draft.docx`).
**Title (v4.4, PROVISIONAL since 2026-08-16):** *"Tone error detection based on empirically guided synthetic speech"* (9 words, no colon, Song-style "X based on Y"), followed in the docx by a marker paragraph `[Provisional working title — final title pending supervisor selection (R2). Not for submission.]`. **Swap in the supervisor's pick and delete the marker when it arrives.** The v4.3 title *"...Reveals Artifact Overfitting and the Sim-to-Real Gap"* is RETIRED — it asserted a finding the paper now rejects. Filenames still keep the old "Leveraging..." stem.
**v4.4 inventory (measured 2026-08-16):** 11,430 body words, 416 `<w:p>` (308 body paragraphs — `len(Document.paragraphs)` excludes table cells; compare like with like), **7 figures, 5 tables, 31 references**, abstract 191 words. Structure after R7+R4: **6 numbered top-level / 14 subsections / 0 subsubsections** — 1. Introduction · 2. Related Work · 3. Method (Phases I–V + Datasets and implementation) · 4. Results · 5. Discussion (+ Limitations) · 6. Conclusion, plus 4 unnumbered back-matter headings. Still IOP paragraph styles (StyleIOP1/2) — needs reformatting for Elsevier. _(v4.3 for reference: ~9,700 body words, 7 figures, 4 tables, 9 unnumbered top-level sections.)_
**Authors:** El Mehdi Majoug, Hongjie Wan — Dept. of Information Engineering, Beijing University of Chemical Technology
**Target venue: Applied Acoustics** (Elsevier, SCIE Q1, ~3.5 mo review, non-OA, zero cost) — full paper, NOT a letter. Supervisor constraint: SCIE only, strictly non-OA, no fees. **SPL letter route DEAD** (不用投letter), **Speech Communication BANNED** (too slow), **CSL BANNED** (lab 3-year rule). User must still confirm no lab paper went to Applied Acoustics since 2023.

## Core problem
Deep-learning Mispronunciation Detection and Diagnosis (MDD) for L2 Mandarin lexical tones is bottlenecked by the **limited accessibility** of annotated L2 speech with labeled tonal errors — **corrected 2026-08-17, the old "only a few hours" phrasing was wrong**: iCALL exists at training scale (142 h, 90,841 utts, 305 speakers [14]) but is not openly distributed, while the openly released LATIC [11] used here has 4 speakers / ~4 h. The project uses LATIC only; iCALL could not be obtained.

## Approach
1. Extract an empirical 5×5 tone confusion matrix from the real LATIC learner corpus (33,788 tone-bearing syllables, 2,579 utterances, 4 speakers: Russian/Korean/French/Arabic L1).
2. Generate a 12,895-utterance synthetic corpus (2,579 sentences × 5 variations) with Piper TTS (`zh_CN-huayan-medium`, 22.05 kHz) + stochastic error injection weighted by the confusion matrix + WORLD-vocoder/phase-vocoder pitch shifting (~8% F0 per tone-register step) + 3 virtual speaker profiles.
3. Train and compare: (a) lightweight CNN-LSTM baseline on handcrafted MFCC+F0 features, (b) Wav2Vec2 XLSR-53-Chinese + LoRA, (c) Tencent chinese-hubert-base + LoRA. Binary per-syllable task: Correct vs Error.

## Headline finding (v4.3 — the paper's contribution; supersedes the old "baseline beats SSL" claim)
The paper is a **diagnostic study of synthetic training data**. Three-part finding:
1. **Zero-shot collapse (CORRECTED 2026-08-15):** on synthetic data ALL THREE detectors are competent — W2V2 0.766 (single seed) > HuBERT-Binary 0.7093 ± 0.0022 > baseline 0.611 ± 0.001 — yet on real LATIC every one falls to 0.42–0.46 Macro-F1, below the ≈0.48 majority null, and the synthetic ranking does not predict the real one (HuBERT > W2V2 ≈ baseline). The old "W2V2 collapses to 0.388" was a prediction-alignment artifact. Three paradigms, one outcome — a CLEANER collapse story than v4.3's.
2. **Calibration decomposition (headline):** much of the collapse is the 30%→7.6% label-prior shift — pool-prior threshold correction recovers ≈0.49 with zero training; but even an oracle threshold reaches only ≈0.51 → near-zero transferable discrimination.
3. **Label efficiency:** synthetic pretraining confers no head start — from-scratch models on the same real utterances match/exceed it at every budget (32/60, 22/38 matched-pair parity); the one exception is the error-dense speaker 0011 under HuBERT (finetune 12/13).

**"Artifact Overfitting" is NO LONGER a demonstrated finding (2026-08-15).** All three indirect lines are gone: the recall trap was the chance-disagreement rate of two unrelated sequences; the T2→T4 attractor is retracted (correct decode is 62.3% T2); the W2V2 synthetic collapse was a measurement artifact. The one direct test (C1 artifact-matched control) is EQUIVOCAL at +5.0–8.1 pp, below its pre-registered 20 pp bar. It may be stated only as a hypothesis with quantified partial support — never as an identification or a mechanism. The paper keeps the PHENOMENON (uniform sim-to-real collapse) and the DECOMPOSITION (prior shift vs near-null discrimination); it loses the MECHANISM.

## Repos
- `TED_Project_Submission` (this repo) — **canonical**: final paper, figures, complete Step_1–Step_4 pipeline.
- `LATIC_Synthetic_Generator` — older working repo: LaTeX drafts (`LATEX/`), earlier script numbering, LATIC copy, Piper model weights. Treat as archive; do not develop there.

## Scope guardrails
- The task is binary tone-error detection per syllable (not full MDD, not 4/5-way tone classification as the deliverable metric).
- Evaluation domains: synthetic test split and real LATIC (Step_3 zero-shot + Step_4 calibration/label-efficiency) — all fully integrated in v4.4 (Tables 1–5, Figs 1–7; figures renumbered 2026-08-16 — the pitch-contour figure moved into §3 and became Fig 1, old Figs 1–5 became 2–6).
