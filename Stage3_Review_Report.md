# ARS Stage 3 Review Report — TED v4.4 (2026-08-17)

**Manuscript:** `paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx` (post R0/R7/R4/R3; Stage 2.5 gate PASS 2026-08-16)
**Payload:** rebuilt this session — 11,852 words, 5 tables, 4 paragraphs redacted (authors/affiliation/corresponding+email/CRediT); leak checks clean (no surname, no @, no affiliation string); fence-collision preflight clean.
**Surfaces run (user consent on record, per-session):** ① Devil's Advocate cross-model critique → ② five-seat panel with Reviewer-2 substrate swap (#540) → ③ blind editorial checkpoint.

## Review Panel Provenance
| Seat | Role | Substrate | Notes |
|---|---|---|---|
| Journal-Fit (EIC) | eic | primary (Claude Fable 5, in-session) | |
| Reviewer 1 | methodology | primary (in-session) | |
| **Reviewer 2** | domain | **deepseek-v4-pro** (api, UNGROUNDED) | #540 substrate swap; two-call sprint split (Phase 1 paper-blind HTTP 200, Phase 2 paper-visible HTTP 200); no fallback |
| Reviewer 3 | perspective | primary (in-session) | |
| Devil's Advocate | da | primary seat owner + independent deepseek-v4-pro critique (full_return) | every cross-model row triaged before crediting |

**Correlated-error caveat:** four of five seats ran on one model family (Ren et al. 2026, arXiv:2607.13104 §5.2); the R2 swap and the DA critique are the heterogeneity safeguards. The DeepSeek route is UNGROUNDED — its findings entered as adversarial hypotheses and were verified against the payload text, the results JSONs, and (for iCALL) a grounded web search by the primary session before being credited.

## Mechanical Synthesis (contract `reviewer/reviewer_full/v2`)
dimension_verdicts: [D1=warn, D2=block(repairable), D3=warn, D4=warn, D5=warn, D6=pass]
fired_conditions: [F2, F3, F5]
da_critical_adjudications: []
editorial_decision=major_revision  (F2, severity 90: mandatory D2 scores block)

## Blind Editorial Checkpoint — AGREEMENT
Primary committed BEFORE the cross-model call (sha256 of commit file: 2a3eeb7b…): **major_revision / high**.
DeepSeek (five cards + metadata only, never the primary's decision): **major_revision / high**.
`[CROSS-MODEL-CHECKPOINT: agreement — editorial_decision]` — enums match; drivers overlap on domain-accuracy corrections, missing alternative explanations + missing inferential statistics, and reference-coverage/positioning gaps.

---

## Revision Roadmap (non-ranking, source-ordered; every item triaged — none conflicts with R1–R7 or the three defended design choices)

**Domain accuracy (drove the D2 block):**
1. **[R2-W1 — SUPERSEDED BY A CORRECTED DIAGNOSIS, THEN APPLIED 2026-08-17]**
   **What this item originally said (wrong):** that §1 merely understated iCALL's size, and that "§2.1 already says this correctly." Both halves were wrong. The author does not use iCALL and never claimed to; the project uses LATIC (Zhang 2021 [11], openly released via IEEE DataPort, four speakers), and the synthetic route exists *because* iCALL could not be obtained.
   **The actual defect (worse than a number):** §1 argued the data *does not exist*, when it exists and is **not openly distributed**. Correcting only the hours would have preserved the false argument.
   **§2.1 was also wrong, not correct:** it claimed these corpora are "orders of magnitude smaller than AISHELL-1". iCALL (142 h / 305 speakers) is the *same order of magnitude* as AISHELL-1 (over 170 h / 400 speakers per [6]) — the claim is false.
   **Third defect in the same argument:** §1 cited AISHELL-1 as the exemplar of "thousands of hours of native speech"; Bu et al. 2017 [6] reports **over 170 hours**.
   **APPLIED — 8 sites** reframed from non-existence to inaccessibility, at field level (reproducibility and reuse), with no personal-access narrative: §1 paras 11/16/17, §2.1 paras 36/39, §3 opener 60, §6 Conclusion 225, Abstract 5 (191→193 w, under the 200 cap). Backup: `paper/..._v4.4.pre-motivation-reframe.bak.docx`.
   **Number provenance (this item's own lesson):** a first pass was about to write "170 hours" from a web summary. Verified against the local PDF instead — `References/files/661/Bu et al. - 2017 …AISHELL-1….pdf` contains **zero occurrences of "178"**; its prose says "over 170 hours" and its Table 4 subsets sum to 165 h (150 train + 10 dev + 5 test). The widely-quoted 178 h figure comes from the OpenSLR distribution listing, **not** from the cited source. The manuscript uses the cited source's own wording.
2. **[R2-W2 = Stage 2.5 IL-MEDIUM-1, corroborated, still unfixed]** §2.2 "successfully applied to ASR domain adaptation [25]" — [25] is the LoRA paper (LM tasks only). Re-cite to a real LoRA-for-ASR work (verify at refs-expansion time) or drop the clause.
3. **[R2-W3, VALIDATED]** §5.1 defines "Epistemic Uncertainty" as pipeline-induced systematic error — nonstandard (standard: model/knowledge uncertainty). Either drop the taxonomy labels or mark the usage as an explicit analogy ("systematic pipeline-induced bias vs natural variability"). Update memory-bank/productContext vocabulary when applied.
4. **[R2-W5, VALIDATED-Minor]** §5 case study: "Tone 1 (High Level) also contains sustained high-frequency energy" conflates F0 register with spectral brightness — reword (e.g. "elevated harmonic energy at high F0") or delete the clause.
5. **[R2-W6, PARTIAL-Minor]** "'flat' Tone 3 … valid half-sandhi realization" — half-T3 is canonically low/low-falling (21), not flat; optional tightening (scare quotes already hedge it).

**Interpretation completeness (D3 warns; DA + R1 convergent):**
6. **[DA-1 / R1-W3, VALIDATED-Major]** §5.1 (+ §5.2 echo): add 1–2 sentences naming plain acoustic/channel covariate shift (clean TTS audio vs real recordings) as an alternative explanation the design cannot discriminate from the learned-cue accounts. (This is the manuscript-side statement of the internal Mode-4 Part A conclusion.)
7. **[DA-2, VALIDATED-Major]** Add one sentence noting LATIC label ambiguity (low inter-annotator agreement, already cited in §1 via [4]) as a possible ceiling on the ≈0.51 oracle — consistent with real-only scratch models also plateauing ≈0.50–0.53.
8. **[DA-5, VALIDATED-Minor]** Cross-reference §5.1's "appear to key on vocoder artifacts" to §4.4's quantified partial support (5–8 pp, below the 20 pp bar). Keep the hedge (S12 rule); never restate as mechanism.

**Statistical reporting:**
9. **[R1-W1 = DA-4, VALIDATED-Major]** §4.3: report exact binomial sign tests on the matched pairs — 32/60 → p = 0.699; 22/38 → p = 0.418 (two-sided; deterministic arithmetic from the published counts, device-independent). Both SUPPORT the parity claim.
10. **[DA-3, VALIDATED-Minor]** Qualify "training from scratch" once (abstract or §3.4 first use): for the HuBERT arm both conditions train fresh LoRA on the same pretrained encoder — "real-only training" is the precise phrase. The claim itself is valid (CNN-LSTM arm is genuinely scratch and shows the same parity).
11. **[DA-6, VALIDATED-Minor]** One sentence of rationale for the pre-registered 20 pp ELEVATED bar (§3.5).

**References & positioning (feeds the existing 31→~45 expansion):**
12. **[R3-W1, VALIDATED-Major]** "Sim-to-real" used 11× with zero citations to its originating robotics/vision literature — add 1–2 verified anchors during the refs expansion.
13. **[R2-W7, candidate]** Canonical GOP source (Witt & Young 2000, Speech Communication) absent; §2.1 attributes GOP to [5, 12]. Add during expansion (verify in Zotero per the decided workflow).
14. **[EIC-W1, known task corroborated]** 31 refs below venue norm; expansion already planned.
15. **[DA-7 / Min4, optional]** §1.4 bullet title "Objective-Matched Cross-Paradigm Comparison" is readable as covering all three detectors; bullet body and §3.6 are precise. Optional retitle.
16. **[R3-W2, optional]** One sentence of cost framing (annotation hours vs pipeline construction) in §5.1 implications.

**Submission hygiene (known, corroborated):** provisional-title marker paragraph must come out when R2 (title) lands; Elsevier package still to assemble; ~~`References/Exported Items.bib:481` DOI fix pending~~ **[VOID 2026-08-17: S1 was a referent error — both DOIs are correct on their own entries; editing line 481 would corrupt a correct Ma-2025 record. Do not act. See `Stage2.5_Integrity_Report.md` and activeContext.]**

**Rejected findings (recorded, no action — each anchored to a disclosure the manuscript already carries):** DA M4 (4 speakers), M5 (no acoustic error-token comparison), M6 (single-run W2V2/CTC confound), M7 (abstract already carries the decomposition), Min1 (conjecture disclaimer), Min2 (by-construction GoF stated in-paper), Min5 (24,830 restriction disclosed), alt-expl #2/#4/#6; R2-W4 (ordinal-proxy F0 scaling — disclosed §3.2 + §5.2).

**Design-choice defense check:** no seat flagged the synthetic-fitted scaler, pool-speaker priors, or Tone 5 in the confusion matrix. Nothing to defend this round.

---

# Appendix A — Devil's Advocate cross-model report (deepseek-v4-pro, verbatim)

## Strongest Counter-Argument

The paper’s central mechanistic claim is that synthetic-trained models fail because they learn synthetic artifacts rather than transferable tone discrimination. But the manuscript’s own direct test does not demonstrate this. The matched-delta artifact control is EQUIVOCAL, raises false positives by only 5–8 points, and is confounded because C1 changes pitch before restoration; it cannot isolate phase-artifact sensitivity. The jitter cue is flat. The raw zero-shot collapse below the majority-class null is substantially a predictable label-prior shift under a fixed 0.5 threshold, recovered by prior correction to roughly the null. What remains after correction is an oracle threshold of about 0.51, which is only three points above the null with four speakers and no confidence interval. The label-efficiency parity may simply reflect that real-only HuBERT already starts from a 10,000-hour Mandarin SSL model, and that a four-speaker corpus cannot resolve small effects. The strongest counter-argument is therefore that the paper has not isolated the claimed artifact-overfitting mechanism, and its general conclusion that synthetic pretraining confers no advantage rests on an equivocal control, a threshold effect, and an unproven negative. A more defensible conclusion would be: synthetic-domain failure is a conjunction of prior mismatch, channel/speaker shift, label noise, and possibly synthetic regularities; the evidence cannot assign causal weight to artifact learning. The “synthetic-domain rankings cannot substitute” warning may also be true but is not a new empirical mechanism.

## Issue List

#### CRITICAL
| # | Issue | Location | Evidence Anchor | Confidence (1-5) |
|---|---|---|---|---|

#### MAJOR
| # | Issue | Location | Evidence Anchor | Confidence (1-5) |
|---|---|---|---|---|
| M1 | The claim that “synthetic pretraining gives no advantage over training from scratch” is false for HuBERT: the “real-only” condition uses fresh LoRA adapters on a 10,000-hour Mandarin pre-trained SSL model, not a scratch model. | Abstract; Section 3.4; Table 4 | `text: Abstract "synthetic pretraining gives no advantage over training from scratch"`; `text: Section 3.4 "fresh LoRA adapters on the general pre-trained HuBERT"` | 5 |
| M2 | The only direct artifact-overfitting control is equivocal and confounded by pitch-change sensitivity, yet the Discussion repeatedly asserts SSL models “appear to key on vocoder artifacts.” | Section 4.4; Section 5.1 | `text: Section 4.4 "C1 cannot separate sensitivity to the artifact from sensitivity to the pitch change itself"`; `text: Section 5.1 "the SSL models appear to key on vocoder artifacts"` | 5 |
| M3 | The “no measurable benefit” conclusion for label efficiency is asserted without paired significance tests, effect sizes, or confidence intervals, and the HuBERT grid is unequal. | Section 4.3; Table 4 Coverage note | `text: Section 4.3 "Given four folds and overlapping standard deviations, we make the conservative claim: synthetic pretraining confers no measurable benefit."` | 4 |
| M4 | All real-speech conclusions rest on a single corpus of four speakers; no independent real corpus or speaker-level generalization is tested. | Section 5.2 Limitations | `text: Section 5.2 "every real-speech conclusion rests on a single corpus of four speakers"` | 5 |
| M5 | The synthetic error generation uses substituted pinyin plus an ordinal tone-index F0 scaling, with no acoustic comparison to real LATIC errors, undermining the “empirically guided simulation” ecological validity. | Section 3.2; Section 5.2 Limitations | `text: Section 5.2 "No acoustic comparison between synthetic error tokens and real LATIC error tokens was conducted"` | 5 |
| M6 | Wav2Vec2 is reported from a single training run and retains a CTC 5-class objective, so its synthetic-domain lead and paired comparisons are not variance-bounded or objective-matched. | Abstract; Section 3.3; Section 5.2 Limitations | `text: Section 5.2 "Wav2Vec2-CTC is reported from a single training run"` | 4 |
| M7 | The Abstract foregrounds raw zero-shot Macro-F1 below the majority-class null and 4–7x over-flagging, while later analysis shows much of this is fixable prior miscalibration; this conflates miscalibration with discriminative failure. | Abstract; Section 4.2; Section 4.3 | `text: Abstract "below the 0.48 majority-class null, flagging errors at four to seven times the 7.6% true rate"` | 4 |

#### MINOR
| # | Issue | Location | Evidence Anchor | Confidence (1-5) |
|---|---|---|---|---|
| Min1 | Discussion case studies offer unprobed mechanistic explanations that the paper itself flags as conjecture. | Section 5 | `text: Section 5 "they should be read as informed conjecture"` | 5 |
| Min2 | The synthetic-distribution goodness-of-fit test is circular because the sampling mechanism guarantees the null. | Section 4.1 | `text: Section 4.1 "the null hypothesis is satisfied by the sampling mechanism itself"` | 4 |
| Min3 | The pre-registered 20-point/±5-point control thresholds lack stated empirical or task-based rationale, and the C1 verdict is threshold-fragile. | Section 3.5; Section 4.4 | `text: Section 3.5 "a mean false-positive-rate increase of at least 20 percentage points counts as ELEVATED"` | 3 |
| Min4 | “Objective-Matched Cross-Paradigm Comparison” is overstated because Wav2Vec2 is CTC 5-class, not binary cross-entropy matched. | Abstract | `text: Abstract "a CTC-decoded Wav2Vec2 model, and an objective-matched HuBERT binary classifier"` | 4 |
| Min5 | McNemar comparisons use different token universes for Wav2Vec2 and HuBERT because Wav2Vec2 decodes only 99.5% of tokens, complicating cross-model inference. | Section 4.1 | `text: Section 4.1 "The Baseline–Wav2Vec2 table is restricted to the 24,830 positions Wav2Vec2 actually decoded"` | 3 |

## Ignored Alternative Explanations

1. **Zero-shot real collapse to Macro-F1 0.42–0.46** could be produced by channel and speaker mismatch: clean Piper TTS audio versus real LATIC microphone/codec/noise conditions, with only four real speakers. Both MFCC and raw-waveform models face this shift; it need not indicate artifact learning.

2. **Raw below-null Macro-F1 and 4–7x over-flagging** is a fixed-threshold artifact under the 30% to 7.6% prior shift. The paper later shows prior correction recovers most of the apparent collapse, but the Abstract still reports the raw result as evidence of severe failure.

3. **Oracle threshold of about 0.51** may reflect label noise and low inter-annotator agreement in LATIC rather than near-zero transferable tone discrimination. The Introduction itself says L2 tone labels are ambiguous and subjective, but the evaluation uses hard labels.

4. **C1 matched-delta FPR rise of 5–8 points** may reflect sensitivity to the residual pitch movement or transient from the ~1.3 semitone shift, not phase artifacts. The control does not isolate the target mechanism.

5. **Label-efficiency parity** may be explained by the real-only HuBERT condition already benefiting from Mandarin SSL pre-training, not by synthetic pretraining being intrinsically worthless. Text-level overlap should also bias toward synthetic benefit, making the null conservatively weak.

6. **Synthetic-domain ranking Wav2Vec2 > HuBERT > CNN-LSTM** may reflect objective mismatch, pre-training scale, and single-seed variance rather than any superiority of SSL representations for tone-error detection.

## Missing Stakeholder Perspectives

- **L2 learners and pronunciation tutors**: no usability threshold, pedagogical actionability, or acceptable false-alarm rate is considered; a system near Macro-F1 0.49 may be worse than unaided feedback.
- **Human annotators/phoneticians**: inter-annotator agreement and soft-label uncertainty are not measured, yet hard binary labels drive all real-speech conclusions.
- **CAPT practitioners and developers**: no cost-benefit comparison of the synthetic pipeline versus collecting real error-dense annotations, despite the label-efficiency result showing real-only training matches synthetic.
- **TTS/neural vocoder engineers**: no neural-vocoder baseline or consultation; the future direction of neural vocoding is asserted without stakeholder or industrial constraints.
- **Researchers in other tonal or low-resource languages**: no framework for cross-language or cross-corpus generalization, limiting the “so what?” beyond Mandarin LATIC.

## Observations (Non-Defects)

- The artifact-control thresholds are pre-registered, and the C0/C2 flat verdicts are transparently reported.
- LOSO with pool-estimated priors avoids test-speaker leakage in the calibration floor.
- The prior CTC prediction-alignment error is documented and corrected with per-utterance alignment.
- The label-correlated jitter cue is explicitly identified and tested, not ignored.
- The Limitations section independently acknowledges the single-corpus scope and absence of acoustic error comparison, which aligns with the present review.

---

# Appendix B — DA seat card (primary, incl. triage)

# DA Seat Card — Stage 3, TED v4.4 (2026-08-17)
contract_role: da
Provenance: seat owner = primary session (Claude Fable 5); independent cross-model DA critique = deepseek-v4-pro (UNGROUNDED, api route, full_return per da_critique handoff). Every cross-model row triaged against payload text + results JSONs before crediting. Adversarial-hypothesis rule applied throughout.

## Dimension Scores
### D3: argumentative_coherence
score: warn
trigger: "interpretive framing exceeding the quantified support" (Phase 1 warn trigger)
Basis: §5.1's "the SSL models appear to key on vocoder artifacts" narrative vs §4.1's own "no in-domain signature of artifact overfitting" + C1 EQUIVOCAL; and the absence of named alternative explanations (channel/covariate shift, label-noise ceiling) for the collapse and the oracle floor.
(D1, D2, D4, D5, D6: score: not_assessed — ineligible)

## Review Body

### Triage of cross-model DA critique (12/13 anchors verified verbatim; M2a was a paraphrase of a real §4.4 sentence — content verified)

**VALIDATED (actionable):**
- **DA-1 [from alt-expl #1] — MAJOR.** The manuscript never names plain acoustic/channel/speaker covariate shift (clean Piper TTS vs real recordings) as an alternative explanation for the zero-shot collapse. §5.1 attributes collapse to the two learned-cue accounts ("where neither cue exists, both collapse"). VERIFIED: 0 hits for "domain shift"/"acoustic mismatch"/"channel"/"microphone"/"covariate" in the payload. Internal Mode-4 Part A analysis (2026-08-15) already concluded no experiment discriminates artifact-cues vs covariate shift vs synthetic-specific-genuine cues — that epistemic state is in the memory bank but NOT in the manuscript. Remedy: 1–2 sentences in §5.1 (+ echo in §5.2) naming covariate shift as an undiscriminated alternative. Anchor: absence: §5.1 Interpretation — expected named alternative of acoustic/channel domain shift; checked §5.1, §5.2, §4.2.
- **DA-2 [from alt-expl #3] — MAJOR.** The "near-zero transferable tone discrimination" reading of the ≈0.51 oracle ceiling does not consider LATIC label ambiguity (the Introduction itself cites low inter-annotator agreement [4]) as a cap on ANY model's achievable Macro-F1. Adjacent internal evidence CONSISTENT with this alternative: real-only scratch models also plateau at ≈0.50–0.53 (Table 4, n=680) — everyone lands near the same ceiling, which label noise/task hardness would also predict. Remedy: one sentence in §5.1 or Limitations. Anchor: absence: §4.3/§5.1 oracle interpretation — expected label-noise qualifier on the near-zero-discrimination claim; checked §4.3, §5.1, §5.2.
- **DA-3 [= M1] — MINOR (DA said MAJOR; downgraded on decision impact).** "Training from scratch" in the abstract, Fig 7 caption ("identical architectures trained on the same data from scratch"), §5.1 and Conclusion is imprecise for the HuBERT arm: both arms train fresh LoRA on the SAME pretrained chinese-hubert-base encoder — "scratch" applies to the adapters, not the model. §3.4 discloses this honestly, and the within-architecture comparison is exactly matched, so the CLAIM (synthetic pretraining adds nothing) is valid — the wording inflates its drama. The CNN-LSTM arm is genuinely scratch and shows the same parity, so the null does not rest on the wording. Remedy: qualify once, e.g. "real-only training (fresh adapters, no synthetic stage)". Confidence 5.
- **DA-4 [= M3] — MINOR.** No significance statistic accompanies the matched-pair parity claim. Computed this session (exact binomial, two-sided, from the published counts): 32/60 → p = 0.699; 22/38 → p = 0.418 — both CONSISTENT with parity, i.e. adding them STRENGTHENS the paper's conservative claim. Remedy: report the sign test in §4.3.
- **DA-5 [= M2] — MINOR.** §5.1 "appear to key on vocoder artifacts" should cross-reference the §4.4 quantified partial support (5–8 pp, EQUIVOCAL, confound disclosed) so the hedge is anchored to the number. Keep the hedge; never restate as mechanism (S12 rule).
- **DA-6 [= Min3] — MINOR.** The pre-registered 20 pp ELEVATED bar has no stated rationale sentence; fragility (0.03 pp) IS disclosed. One sentence.
- **DA-7 [= Min4] — MINOR (borderline).** §1.4 bullet TITLE "Objective-Matched Cross-Paradigm Comparison" can be read as claiming all three detectors are objective-matched; the bullet body and §3.6 are precise (matched = HuBERT↔Baseline; W2V2 retains CTC confound, disclosed). Optional retitle.

**REJECTED (already disclosed in the manuscript — anchor quotes the disclosure itself; recorded, no action):**
- M4 (four speakers — §5.2 verbatim), M5 (no acoustic error-token comparison — §5.2 verbatim), M6 (W2V2 single run + CTC confound — §5.2/§3.6 verbatim), M7 (abstract carries the decomposition sentence two sentences later; raw→decomposed order mirrors the paper), Min1 ("informed conjecture" disclaimer is the disclosure), Min2 (§4.1 itself states the GoF null is by construction — manipulation check, not evidence), Min5 (24,830-token restriction disclosed inline), alt-expl #2 (IS the paper's own calibration decomposition), #4 (C1 confound disclosed §4.4), #6 (disclosed in Limitations).

**Cross-model counter-argument, adjudicated:** DeepSeek's strongest counter-argument attacks "the paper's central mechanistic claim" of artifact overfitting — a claim v4.4 no longer makes (§1.4 has no artifact-overfitting bullet; §4.1 reports "no in-domain signature"; §4.4 reports the control as equivocal with the number). The residual exposure is exactly DA-1/DA-2/DA-5: the paper should say explicitly that its evidence cannot assign causal weight among artifact cues, complementary TTS-regularity cues, and ordinary covariate shift. DeepSeek's own proposed "more defensible conclusion" is nearly verbatim what §5.1 already says minus the named-alternatives sentence — confirming the gap is narrow and editorial.

**Design-choice defense check:** no cross-model finding targets the synthetic-fitted scaler, pool-speaker priors, or Tone 5 in the confusion matrix. Nothing to defend this round.

#### CRITICAL
| # | Issue | Location | Evidence Anchor |
|---|---|---|---|

#### MAJOR
| # | Issue | Location | Evidence Anchor |
|---|---|---|---|
| — | (DA-1, DA-2 above; cross-model-sourced, primary-verified) | §5.1/§5.2 | absence anchors above |


---

# Appendix C — Reviewer 2 card (deepseek-v4-pro, verbatim; Phase 1 commitment in Appendix F)

contract_role: domain

## Dimension Scores

### D1: methodology_rigor
score: not_assessed

### D2: domain_accuracy
score: block
trigger: "The manuscript contains a substantive domain inaccuracy, such as a misattributed prior finding, an incorrect characterization of a tone error type, or an overgeneralized learner-corpus claim that affects interpretation of a main result or the framing of the contribution and therefore requires revision."
block_class: repairable

### D3: argumentative_coherence
score: not_assessed

### D4: cross_disciplinary_relevance
score: not_assessed

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

The manuscript is strongest where it stays close to the LATIC confusion statistics and where it explicitly marks mechanistic claims as conjecture. Its core canonical tone facts are mostly correct, and the decision to sample synthetic errors from an empirical confusion matrix is domain-sound. However, there are several substantive domain-accuracy problems: iCALL is materially mischaracterized, a LoRA citation is assigned a claim it does not support, the uncertainty taxonomy is misused, and part of the synthetic error realization is acoustically arbitrary. These issues affect the framing of the data-scarcity motivation and the credibility of the domain interpretation, though they are repairable.

### S1: Canonical lexical-tone inventory and basic sandhi statement are correct
**Evidence Anchor**: text: Section 1 "Tone 1 is high-level (55), Tone 2 rising (35), Tone 3 dipping (214), and Tone 4 falling (51); Tone 3 is additionally subject to context-dependent sandhi"

### S2: Empirical confusion matrix, not uniform error injection, drives synthetic errors
**Evidence Anchor**: text: Section 3.1 "Tone 4 (Falling) is the most frequent substitution for every other tone, being the largest off-diagonal entry in the Tone 1, Tone 2, Tone 3 and Tone 5 rows"

### S3: Corpus-specific T3→T2 finding is not overgeneralized
**Evidence Anchor**: text: Section 3.1 "The frequently cited neutralization of Tone 3 (Dipping) toward Tone 2 is not a prominent pattern in this corpus"

### S4: The acoustic limitation of synthetic errors is explicitly acknowledged
**Evidence Anchor**: text: Section 5.2 "the acoustic mechanism differs from real L2 tone errors, which arise from failed articulatory control under phonological uncertainty"

### S5: Artifact-matched controls cover known label-correlated cues
**Evidence Anchor**: text: Section 3.5 "C2 (jitter cue) applies the time-stretch jitter that the generation pipeline otherwise applies only to error-bearing utterances"

### S6: Case-study mechanisms are framed as conjecture rather than established findings
**Evidence Anchor**: text: Section 5 "The following case studies are single illustrative examples selected from the synthetic test set."

### S7: Majority-class null and calibration floor are appropriate for imbalanced error detection
**Evidence Anchor**: text: Section 4.2 "No system approaches the 92.4% majority-class accuracy reference"

### W1: iCALL is mischaracterized as a few-hour corpus
The manuscript uses iCALL to motivate data scarcity but describes it as comparable to LATIC in scale. In the cited literature, iCALL is a large-scale non-native Mandarin corpus, not a few-hour dataset. This materially distorts the prior-work landscape.
**Severity**: Major
**Evidence Anchor**: text: Section 1 "Current public datasets, such as LATIC or iCALL, often contain only a few hours of annotated speech"
**Confidence**: 4 — From memory, iCALL is large-scale (>100 h); exact size not re-checked against [14].

### W2: LoRA paper cited for an ASR domain-adaptation result it does not demonstrate
Reference [25] is the LoRA introduction paper and reports language-model tasks, not ASR domain adaptation. Citing it for ASR domain adaptation misattributes a prior finding.
**Severity**: Major
**Evidence Anchor**: text: Section 2.2 "This approach has been successfully applied to ASR domain adaptation [25]"
**Confidence**: 5 — Reference [25] is Hu et al. 2022, the LoRA paper; it does not present ASR domain adaptation.

### W3: Aleatoric/epistemic uncertainty taxonomy is misused
The manuscript defines epistemic uncertainty as systematic errors introduced by the data-generation process. In the standard taxonomy, epistemic uncertainty concerns uncertainty due to model knowledge or parameter uncertainty, while systematic synthesis artifacts are a form of dataset bias or shortcut cue. The misuse clouds the conceptual framing.
**Severity**: Major
**Evidence Anchor**: text: Section 5.1 "Epistemic Uncertainty: The systematic errors introduced by the data generation process itself"
**Confidence**: 5 — This is a standard machine-learning distinction.

### W4: Tone-index-based F0 scaling is an acoustically arbitrary simulation step
The pipeline maps the interval between tone indices to an F0 scaling factor, while acknowledging that tone index is not a phonetic register value. Even with the acknowledgment, this means the synthetic error tokens do not behave like learner tone errors in terms of register and trajectory, and the “empirically guided” synthetic speech is only distributionally, not acoustically, faithful.
**Severity**: Major
**Evidence Anchor**: text: Section 3.2 "We note that this mapping treats tone indices as ordinal proxies rather than phonetic register values"
**Confidence**: 5 — Tone index is not a pitch-register scale; the paper admits this but still uses it to generate audio.

### W5: Pitch height conflated with spectral energy in a Tone 1 case study
The illustrative explanation says Tone 1 contains sustained high-frequency energy because it is high-level. The “high” in Tone 1 refers to high F0, not high-frequency spectral energy; this conflates pitch height with spectral brightness.
**Severity**: Minor
**Evidence Anchor**: text: Section 5 "Since Tone 1 (High Level) also contains sustained high-frequency energy"
**Confidence**: 4 — The passage is explicitly conjecture, but the acoustic distinction is basic.

### W6: Half-sandhi is described as “flat” Tone 3
The annotation example calls a half-third tone realization “flat,” but the half-T3 realization is canonically a low or low-falling contour rather than a flat contour. This is a small but imprecise phonetic characterization.
**Severity**: Minor
**Evidence Anchor**: text: Section 1 "An expert must decide if a 'flat' Tone 3 is an error or a valid half-sandhi realization"
**Confidence**: 4 — Standard descriptions of half-T3 treat it as low/falling.

### W7: Foundational GOP reference appears absent
The GOP discussion cites [5,12] but not the canonical formulation of Goodness of Pronunciation. This is a missing-background reference rather than a factual error. I mark this as unverified-from-memory.
**Severity**: Minor
**Evidence Anchor**: absence: Section 2.1 — expected canonical GOP formulation reference (Witt & Young, 2000); checked references [5,12] and surrounding text
**Confidence**: 3 — Memory only; no search tool available.

---

# Appendix D — Journal-Fit (EIC) card (primary)

# EIC / Journal-Fit Seat Card — primary session (Claude Fable 5)
contract_role: eic

## Dimension Scores
### D1: methodology_rigor
score: not_assessed
### D2: domain_accuracy
score: not_assessed
### D3: argumentative_coherence
score: not_assessed
### D4: cross_disciplinary_relevance
score: not_assessed
### D5: writing_and_structure
score: warn
trigger: "venue-convention gaps that a copyeditor cannot resolve alone"
### D6: venue_fit_and_contribution
score: pass

## Review Body
Journal-fit lens, target venue Applied Acoustics (Elsevier, applied speech/acoustics scope).

### S1: Scope fit is genuine
Applied speech-technology diagnostic with tabular/graphical results, practical deployment guidance (threefold implications), and acoustics-relevant signal analysis (vocoder artifacts, F0 manipulation).
**Evidence Anchor**: text: §5.1 "The practical implications are threefold."

### S2: Structure now matches venue norms
6 numbered top-level sections / 14 subsections, ascending figure and table citation order, abstract 191 words on a problem→method→results arc.
**Evidence Anchor**: text: §1 roadmap "The remainder of this paper is organized as follows"

### S3: Honest negative results as contribution
The diagnostic framing (where and why synthetic training fails, with a calibration decomposition recovering most of the collapse) is an original, citable contribution for any group considering TTS-based augmentation — significance does not depend on a positive headline.
**Evidence Anchor**: table: Table 4

### W1: Reference list below venue norm
31 references vs ~45-60 typical for a full-length Elsevier speech paper; several claims lean on a small set of anchors and the canonical GOP source is absent.
**Severity**: Major
**Evidence Anchor**: absence: References — expected ~45+ entries incl. canonical background; checked reference list (31 entries)
**Confidence**: 5 — counted.

### W2: Provisional-title marker paragraph still in the manuscript
"[Provisional working title — final title pending supervisor selection (R2). Not for submission.]" must be removed (with the final title swapped in) before any submission.
**Severity**: Minor
**Evidence Anchor**: text: title block "[Provisional working title — final title pending supervisor selection (R2). Not for submission.]"
**Confidence**: 5 — read directly.

### W3: Template styles are IOP, not Elsevier
Format-free initial submission tolerates this, but the author block, declarations and highlights package for Editorial Manager are still to be assembled.
**Severity**: Minor
**Evidence Anchor**: absence: front/back matter — expected Elsevier submission package elements; checked title block and back-matter headings
**Confidence**: 4 — package status known-pending.


---

# Appendix E — Reviewer 1 (methodology) and Reviewer 3 (perspective) cards (primary)

# Reviewer 1 (Methodology) Seat Card — primary session (Claude Fable 5)
contract_role: methodology

## Dimension Scores
### D1: methodology_rigor
score: warn
trigger: "statistical reporting incomplete for a headline comparative claim"
### D2: domain_accuracy
score: not_assessed
### D3: argumentative_coherence
score: warn
trigger: "an interpretive claim exceeds its quantified support"
### D4: cross_disciplinary_relevance
score: not_assessed
### D5: writing_and_structure
score: not_assessed
### D6: venue_fit_and_contribution
score: not_assessed

## Review Body
Methodology lens. The experimental hygiene is above the bar for this venue: sentence-level anti-leakage splits, LOSO with pool-only priors, pre-registered control thresholds frozen before code, multi-seed reporting where runs exist, per-utterance alignment with coverage disclosed, and an explicit majority-class null.

### S1: Pre-registered artifact control with frozen thresholds
**Evidence Anchor**: text: §3.5 "a mean false-positive-rate increase of at least 20 percentage points counts as ELEVATED"
### S2: Leakage-aware design
Sentence-level splits; prior estimated from pool speakers only; oracle threshold labeled diagnostic-only.
**Evidence Anchor**: text: §3.4 "never from the held-out test speaker"
### S3: Alignment correction disclosed rather than hidden
The prediction-alignment defect and its correction are reported in the manuscript itself.
**Evidence Anchor**: text: §4.1 "eliminating the partial-coverage confound of the prior CTC formulation"

### W1: Parity claim lacks an inferential statistic
"Matched or exceeded at every budget" rests on matched-pair counts (32/60, 22/38) with no test. Exact binomial sign tests give p = 0.699 and p = 0.418 — consistent with parity — and should be reported; the claim is currently a described pattern, not a tested one.
**Severity**: Major
**Evidence Anchor**: text: §4.3 "Given four folds and overlapping standard deviations, we make the conservative claim: synthetic pretraining confers no measurable benefit."
**Confidence**: 5 — counts published; test computed from them.

### W2: Single-run Wav2Vec2 leaves the strongest synthetic result variance-unbounded
Disclosed honestly, but the synthetic-domain ranking (its lead over HuBERT) is then single-seed on one side and 3-seed on the other; the ranking claim should be explicitly scoped to the completed runs.
**Severity**: Minor
**Evidence Anchor**: text: §5.2 "Wav2Vec2-CTC is reported from a single training run"
**Confidence**: 4 — disclosure present; residual is scoping.

### W3: Interpretation names only learned-cue explanations for the collapse
§5.1 attributes the collapse to vocoder-artifact and TTS-regularity cues; ordinary acoustic/channel covariate shift and label-noise ceilings are never named as alternatives, though the design cannot discriminate them. The C1 control's own confound disclosure (§4.4) concedes exactly this limit.
**Severity**: Major
**Evidence Anchor**: absence: §5.1 — expected named undiscriminated alternatives (covariate shift, label noise); checked §5.1, §5.2, §4.4
**Confidence**: 5 — text-complete check of the payload.


---

# Reviewer 3 (Perspective) Seat Card — primary session (Claude Fable 5)
contract_role: perspective

## Dimension Scores
### D1: methodology_rigor
score: not_assessed
### D2: domain_accuracy
score: not_assessed
### D3: argumentative_coherence
score: not_assessed
### D4: cross_disciplinary_relevance
score: warn
trigger: "a borrowed interdisciplinary concept is used without substantiating literature"
### D5: writing_and_structure
score: not_assessed
### D6: venue_fit_and_contribution
score: not_assessed

## Review Body
Cross-disciplinary lens: sim-to-real transfer, synthetic training data, and deployment practice.

### S1: The calibration decomposition generalizes beyond speech
Separating fixable prior shift from residual discrimination is a transferable evaluation recipe for any field training on synthetic data; reporting the oracle bound alongside the deployable correction is exemplary practice.
**Evidence Anchor**: table: Table 4
### S2: Deployment-relevant practical guidance
The threefold implications (validate on real speech, correct priors first, spend annotation on real data) are actionable for CAPT developers.
**Evidence Anchor**: text: §5.1 "The practical implications are threefold."

### W1: "Sim-to-real" is borrowed without its literature
The term appears throughout (11 instances, title concept of the study) yet the manuscript cites no work from the robotics/vision sim-to-real and domain-randomization literature where the phenomenon and its mitigations are extensively documented. One or two anchors would substantiate the interdisciplinary claim and sharpen the contribution's positioning; candidates must be verified real at citation time.
**Severity**: Major
**Evidence Anchor**: absence: §1/§2 — expected at least one citation for the sim-to-real concept; checked all 11 "sim-to-real" instances and the reference list
**Confidence**: 5 — text-complete check.

### W2: No cost framing for the synthetic pipeline
The label-efficiency null implies real annotation beats synthetic generation at the studied budgets, but the paper never states the comparative cost (annotation hours vs pipeline construction), which is the number a practitioner needs.
**Severity**: Minor
**Evidence Anchor**: absence: §5.1 implications — expected cost comparison for the recommendation; checked §5.1, §6
**Confidence**: 3 — judgment call on venue expectations.


---

# Appendix F — R2 Phase 1 paper-blind commitment (deepseek-v4-pro, verbatim)

## Contract Paraphrase

**D1 methodology_rigor** — From a domain-accuracy perspective, this dimension matters because claims about L2 Mandarin tone-error detection can only be trusted when the study design, data handling, statistical reporting, and reproducibility affordances are transparent enough for a domain expert to verify that reported patterns reflect real learner or synthetic-speech behavior rather than artifacts of labeling, processing, or analysis.

**D2 domain_accuracy** — This is the dimension I own as a domain reviewer: it requires that all statements about Mandarin tone phonetics, L2 tone error categories, learner-corpus findings, prior CAPT/MDD work, and synthetic-speech modeling align with established evidence, use terminology correctly, and do not misrepresent prior research or factual domain results.

**D3 argumentative_coherence** — From a domain-accuracy standpoint, this dimension checks whether the core reasoning chain holds together: the claims about tone errors, the evidence from detection experiments, and the implications for CAPT must be internally consistent and not contain contradictions or unsupported inferential leaps that would mislead the reader about domain findings.

**D4 cross_disciplinary_relevance** — This dimension concerns whether tone-related concepts, synthetic-data rationales, and mispronunciation-detection outcomes are defined and framed clearly enough for adjacent-field readers such as speech engineers, phoneticians, or language educators, and whether interdisciplinary claims are grounded in accurate domain understanding rather than overstatement.

**D5 writing_and_structure** — From a domain-accuracy perspective, this dimension asks whether the manuscript is organized and presented clearly enough that a domain expert can locate and verify tone definitions, error-type labels, prior-work discussions, and detection-result evidence without ambiguity or misleading tables/figures.

**D6 venue_fit_and_contribution** — This dimension considers whether the claimed contribution—diagnostic insight into empirically guided synthetic speech for L2 Mandarin tone error detection—is original and meaningful for an applied speech technology readership; domain accuracy matters because a contribution built on incorrect tone assumptions or mischaracterized prior work would not be a sound contribution to the field.

## Scoring Plan

### D2: domain_accuracy
dimension_id: D2
what_to_look_for: Whether Mandarin tone phonetics, L2 tone error categories, prior CAPT/MDD findings, and the limitations of synthetic speech for modeling learner tone errors are stated correctly and consistent with current domain evidence.
what_triggers_block: The manuscript contains a substantive domain inaccuracy, such as a misattributed prior finding, an incorrect characterization of a tone error type, or an overgeneralized learner-corpus claim that affects interpretation of a main result or the framing of the contribution and therefore requires revision.
what_triggers_warn: The manuscript contains minor or isolated domain inaccuracies, imprecise tone-related terminology, or incomplete engagement with prior work that do not alter the central tone-error detection interpretation but should be corrected.
what_triggers_fatal: The manuscript's core domain premise is fundamentally wrong, such as misclassifying Mandarin tone categories, operationalizing tone error detection in a way that contradicts established learner production evidence, or making repeated false domain claims that invalidate the study's central conclusions.

criteria_binding_unavailable

[CONTRACT-ACKNOWLEDGED]
