# Product Context

## Why this exists
CAPT (Computer-Assisted Pronunciation Training) systems need tone-sensitive MDD, but annotating L2 tonal errors requires expert phoneticians, suffers low inter-annotator agreement, and real error rates are sparse (extreme class imbalance). Synthetic data promises infinite balanced corpora — this project tests whether that promise holds, and documents where it breaks.

## The narrative arc of the research
1. **v1 hypothesis:** SSL foundation models + LoRA on empirically-grounded synthetic data should beat feature engineering.
2. **Negative result:** they don't — artifact overfitting. The paper reframes this as a cautionary contribution about the sim-to-real gap ("epistemic vs aleatoric uncertainty", "shortcut learning").
3. **Step_3 extension:** zero-shot transfer to real LATIC fails for *all* models — the baseline's advantage is synthetic-domain-only. This weakens a naive "feature engineering wins" reading and is stated honestly in the README.
4. **Step_4 extension (DONE, 2026-07):** the hoped-for "synthetic pretraining + a little real data wins" hypothesis was REFUTED — scratch matches/exceeds finetune at every budget. Reframed as the completing diagnosis: calibration decomposition (fixable prior shift vs near-null residual discrimination) + pretraining-value ablation. Now §4.4/§6.7 of v4.3.

## Key conceptual vocabulary (used consistently in paper and code comments)
- **Artifact Overfitting** — model learns the generative signature of the augmentation pipeline (residual ε_artifact) rather than linguistic content.
- **Sim-to-Real gap** — synthetic-domain performance not predictive of real-speech performance.
- **Information bottleneck** — MFCC Mel integration + 13-coefficient DCT truncation discards narrow-band artifacts; framed as the mechanism of baseline robustness.
- **Recall Trap** — high error recall + collapsed precision because the model flags every pitch-shifted (i.e., virtual-speaker) token as an error.
- **Epistemic vs Aleatoric uncertainty** — pipeline-introduced systematic error vs natural speech variability.
- **TER** — Tone Error Rate. Injection λ=0.30; realized synthetic test TER = **30.02%** (7,495/24,965 — proven by the HuBERT-Binary confusion matrix; the audit draft's "2.32%" figure was WRONG, likely from sampling the full row incl. diagonal instead of the error-conditional row); real LATIC TER = 7.62% pooled, per-speaker 2.86–18.96%.
- **Calibration floor / prior correction** — re-weight posterior by (π_real/π_synth) ratio, π_real estimated from POOL speakers only; **oracle threshold** = test-label-selected upper bound, diagnostic only. These are v4.3's headline vocabulary.

## Forensic evidence used in the paper (v4.3 wording — hedged during revision, keep hedges intact)
- Tone-2 confusion: **Wav2Vec2** (not HuBERT) decodes T4 for 71.1% of decoded intended-T2 syllables (1,102/1,549; 1,298 of 2,847 lost to CTC blank collapse). v4.3 no longer says "linguistically impossible" (contradicted §4.1's own T2/T4 learner-confusion data); says the dominance "far exceeds any empirically observed learner confusion rate". NB: Table 2's header says "n = 2,847" but its percentages (71.1/28.9/0/0) are over the 1,549 *decoded* tokens — the body text states this correctly; don't flag it as a contradiction.
- Case studies syn_00452 / syn_01022: mechanisms now labeled "Plausible mechanism (not directly probed)" with an intro disclaimer — "LM prior/hallucinated/aliasing" wording removed. Do not restore the old confident phrasing.
- McNemar's χ²: Baseline vs each SSL model, p ≪ 0.001.
- χ² goodness-of-fit: synthetic error distribution matches LATIC (p > 0.05 for most tone classes).

## Audience / review status
v4.3 is **submission-ready** (SPL letter first, Speech Communication fallback — see activeContext). The "reviewer issue #3" in `08_aggregate_seeds.py` refers to *internal* review (self + AI-assisted), not journal reviewers — never claim otherwise to the supervisor or in cover letters. Future-work section promises GRL adversarial de-biasing, neural vocoders (HiFi-GAN/BigVGAN), and hybrid SSL-encoder + explicit-pitch-head architectures. Known small gap vs published full-length norms: 31 refs (vs ~58 in comparable PR paper) — expand to ~45 on the full-length path.
