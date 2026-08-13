# Project Brief

**Project:** Mandarin Tone Error Detection (TED) via synthetic speech and empirical tone simulation
**Paper (CURRENT):** v4.3 — `Leveraging_Synthetic_Mandarin_Speech_TED_v4.3.docx` (in Cowork folder `Final research` and this repo's `paper/`); a 4-page SPL letter condensation also exists (`SPL_Letter_draft.docx`).
**Actual v4.3 title (differs from filename):** *"Synthetic Mandarin Speech for Tone Error Detection: Empirical Error Simulation Reveals Artifact Overfitting and the Sim-to-Real Gap"* — the old "Leveraging.../Data-Efficient" title is gone; the filename just kept the old stem.
**v4.3 inventory (verified against the document 2026-07-12):** ~9,700 body words (~10,650 with refs; Word reports 11,485 / 24 pages), 7 figures, 4 tables, 31 references. Sections: Intro → Literature Review → Theoretical Framework → Methodology (Phases I–IV) → Experimental Setup → Results → Discussion (+ Limitations) → Conclusion (+ Future Directions). Still uses IOP paragraph styles (StyleIOP1/2) — needs reformatting for SPL/Elsevier.
**Authors:** El Mehdi Majoug, Hongjie Wan — Dept. of Information Engineering, Beijing University of Chemical Technology
**Target venue:** IEEE Signal Processing Letters first (letter version), Speech Communication / Digital Signal Processing fallback (full version). Supervisor constraint: SCIE only, strictly non-OA, no fees. (Old CSL/IOP targeting is obsolete.)

## Core problem
Deep-learning Mispronunciation Detection and Diagnosis (MDD) for L2 Mandarin lexical tones is bottlenecked by scarce annotated L2 speech with labeled tonal errors (public corpora like LATIC/iCALL are only a few hours).

## Approach
1. Extract an empirical 5×5 tone confusion matrix from the real LATIC learner corpus (33,788 tone-bearing syllables, 2,579 utterances, 4 speakers: Russian/Korean/French/Arabic L1).
2. Generate a 12,895-utterance synthetic corpus (2,579 sentences × 5 variations) with Piper TTS (`zh_CN-huayan-medium`, 22.05 kHz) + stochastic error injection weighted by the confusion matrix + WORLD-vocoder/phase-vocoder pitch shifting (~8% F0 per tone-register step) + 3 virtual speaker profiles.
3. Train and compare: (a) lightweight CNN-LSTM baseline on handcrafted MFCC+F0 features, (b) Wav2Vec2 XLSR-53-Chinese + LoRA, (c) Tencent chinese-hubert-base + LoRA. Binary per-syllable task: Correct vs Error.

## Headline finding (v4.3 — the paper's contribution; supersedes the old "baseline beats SSL" claim)
The paper is a **diagnostic study of synthetic training data**. Three-part finding:
1. **Zero-shot collapse:** on synthetic data the objective-matched HuBERT-Binary wins (0.702 vs baseline 0.611; CTC-Wav2Vec2 collapses to 0.388 via artifact overfitting), but on real LATIC all models fall to 0.42–0.46 Macro-F1, below the ≈0.48 majority null — synthetic rankings do not transfer.
2. **Calibration decomposition (headline):** much of the collapse is the 30%→7.6% label-prior shift — pool-prior threshold correction recovers ≈0.49 with zero training; but even an oracle threshold reaches only ≈0.51 → near-zero transferable discrimination.
3. **Label efficiency:** synthetic pretraining confers no head start — from-scratch models on the same real utterances match/exceed it at every budget (32/60, 22/38 matched-pair parity); the one exception is the error-dense speaker 0011 under HuBERT (finetune 12/13).

"Artifact Overfitting" (recall trap, P≈0.30/R≈0.74) now applies specifically to CTC-Wav2Vec2, not SSL in general.

## Repos
- `TED_Project_Submission` (this repo) — **canonical**: final paper, figures, complete Step_1–Step_4 pipeline.
- `LATIC_Synthetic_Generator` — older working repo: LaTeX drafts (`LATEX/`), earlier script numbering, LATIC copy, Piper model weights. Treat as archive; do not develop there.

## Scope guardrails
- The task is binary tone-error detection per syllable (not full MDD, not 4/5-way tone classification as the deliverable metric).
- Evaluation domains: synthetic test split and real LATIC (Step_3 zero-shot + Step_4 calibration/label-efficiency) — all fully integrated in v4.3 (Tables 1–4, Figs 1–7).
