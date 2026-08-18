# ARS Stage 4.5 Re-Review Report — TED v4.4 (2026-08-18)

**Manuscript:** `paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx` (post Stage-4 refs expansion + all Stage-4.5 revisions this session)
**Session baseline backup:** `paper/..._v4.4.pre-refs.bak.docx` (taken before any edit today; 17 changed blocks against it, all intended, verified by difflib)
**Entry state:** Stage 2.5 PASS · Stage 3 major_revision (both families) · Stage 3 roadmap items 1–14 believed closed · refs 32→39 applied this session
**Surfaces:** ① roadmap closure audit → ② targeted re-review (5 seats) → fresh Devil's Advocate (cross-model) → ③ blind editorial checkpoint → ⑤ Stage 2.5 gate re-run

## Decision — AGREEMENT

| Party | Decision | Confidence |
|---|---|---|
| Primary (Claude Fable 5, committed BEFORE the checkpoint call; sha256 `ebd1c73975856e2e…`) | **minor_revision** | high |
| Blind checkpoint (deepseek-v4-pro; saw re-review outcomes + DA + post-DA actions, never the primary's decision) | **minor_revision** | medium |

`[CROSS-MODEL-CHECKPOINT: agreement — editorial_decision]`. The checkpoint's three residual drivers (abstract scope, §5.1 causal phrasing, label-efficiency wording) were applied to the manuscript after its reply — see "Post-checkpoint fixes".

## ① Roadmap closure audit — all 16 items CLOSED

**Audit finding:** the 08-17 record's "items 1–11 DONE" was wrong — items 4, 8, 11 had fallen through (never in batch A or B). Fixed this session: item 4 (para 205, F0-register/spectral-brightness conflation), item 8 (para 217, §4.4 cross-ref with 5.0–8.1 pp), item 11 (para 136, definitional rationale for the 20 pp bar — none was recorded at pre-registration and none was invented). User decisions on the three optionals: item 5 FIX (half-sandhi glossed low/low-falling), item 15 RETITLE ("Cross-Paradigm Comparison with an Objective-Matched Detector"), item 16 FIX (qualitative cost-framing sentence). Item 14 remains PARTIAL by design: 39 refs vs ~45 aspiration, 6 verified-direction candidates deliberately not added unverified. Stage 3 report's stale `bib:481` hygiene line annotated VOID (S1).

## ② Targeted re-review — every Stage 3 finding dispositioned

- **R2 (domain, deepseek-v4-pro — the seat whose D2 block drove major_revision): all W1–W7 ADDRESSED; W4 disposition accepted; D2 RESCORED block(repairable) → pass.** Verbatim JSON below. F2 (mandatory D2 block, severity 90) is cleared.
- **R1 (methodology):** W1 (sign tests) / W2 (W2V2 scoping) / W3 (named alternatives) — ADDRESSED.
- **R3 (perspective):** W1 (sim-to-real anchor [34]) / W2 (cost framing) — ADDRESSED.
- **EIC:** W1 PARTIAL (39 refs), W2 (title marker) + W3 (Elsevier package) OPEN BY DESIGN — submission-stage, not review-substantive.
- **DA seat D3 warn basis (Stage 3):** resolved by items 6 + 8.

## Fresh Devil's Advocate — answered "No", triaged, 4 confirmed fixes extracted

Direct question put per instruction: does a defensible contribution survive the A3/A4 concessions? **DA's verbatim answer: "No."** — full text in Appendix A. Triage (every anchor verified against the text; all three CRITICAL quotes real):

| DA item | Verdict | Action |
|---|---|---|
| C1 — §5.1 [215] asserted by-construction pipeline bias as an empirical finding + assertive shortcut conclusion | **CONFIRMED** (5th Mode-5-class residue; found by a cross-model reader, not a sweep) | FIXED: by-construction statement + explicit pointer to the equivocal §4.4 test |
| C2 — "close to nil" contradicted the same paragraph's label-noise qualification | **CONFIRMED** | FIXED: "at most marginal, subject to the qualification below" |
| C3 — confounded C1 control cannot give directional "partial evidence" | **CONFIRMED** | FIXED: upper-bound reframe (weaker than the pre-registered EQUIVOCAL wording, therefore permitted) |
| M5 — abstract "no advantage" stronger than a non-significant test warrants | **CONFIRMED** | FIXED: "no measurable advantage" (+ §4.3 note "no detectable average benefit at these budgets") |
| Min9 — future work presumes the artifact mechanism | PARTIAL | FIXED: avenues framed as helping discriminate the candidate explanations |
| M4, M6, M7, Min8, Min10 | REJECTED | Attacks on deliberate, disclosed concessions/disclosures; recorded, no action |

**Primary adjudication of the "No":** contingent, not absolute. The DA never engaged the calibration decomposition — the quantified, deployable finding (pool-prior correction recovers ≈0.49 with zero training; 68–80% of the recoverable gap is prior shift) that EIC-S3 and R3-S1 independently credited as the citable contribution at Stage 3. Its "what would be needed" list largely duplicates what §5.2 already discloses or scopes. The blind checkpoint, given the DA verbatim, independently ruled: "A defensible contribution survives as a rigorously scoped single-corpus negative diagnostic… no new experiments or rejection required." The contribution survives as a diagnostic/decomposition paper; it does not survive as a mechanism paper — which it no longer claims to be. Submission posture remains the user's/supervisor's call.

## Post-checkpoint fixes (applied after the checkpoint reply)

1. Abstract: "33,788 real syllables **from four learners**" (single-corpus scope now in the abstract; 196 w, cap 200).
2. §5.1 [217]: "**Behaviorally,** both modeling paradigms learned the synthetic domain…" (outcome-level, not mechanistic).
3. Coverage note [186]: "buys nothing on average" → "shows no detectable average benefit at these budgets".

## Also fixed this session (own-work catches, pre-DA)

Two defects in the new citation insertions, caught by the gate's claim-strength scan before the DA replied: para 16 ("does not yet exist for Mandarin tone" contradicted LATIC's existence → "none of comparable speaker scale"); para 18 ("unless" overstated domain randomization as the sole remedy → "one remedy is"). The DA payload predates these fixes.

## ⑤ Stage 2.5 gate re-run — PASS

Structure w:p 424 / tbl 5 / drawing 7 / hyperlink 17 / 27 parts (this session's tokenizer; compare deltas only). 17 changed blocks vs session baseline, all intended. Citations [1]–[39] cited ↔ listed, zero dangling. Retracted/superseded-phrase sweep clean (incl. "close to nil", "partial evidence that artifact sensitivity contributes", "buys nothing"). Cross-refs all resolve in the 6/14 structure. Abstract 196 w. Body 11,455 words (same-method baseline 10,947).

## Remaining before submission (all administrative)

R1 author block (Hongjie Wan email/ORCID) · R2 final title (provisional + marker paragraph still in place) · refs 39→~45 (6 verified-direction candidates) · Elsevier package incl. one-shot reference-order sweep (86 inversions logged) · lab/Applied-Acoustics conflict confirmation.

---

# Appendix A — Fresh DA critique (deepseek-v4-pro, verbatim; 215 s, reasoning 10,163 tokens)

No.

The only defensible residual is a local, single-corpus negative observation: one synthetic Mandarin tone-error pipeline did not transfer usefully to four LATIC speakers and did not improve label efficiency. That is not, as currently framed, a publishable contribution. The revised text concedes that the central mechanism cannot be tested, the central discrimination claim cannot be separated from annotation noise, and the pre-registered control is equivocal and threshold-fragile. What remains is “this pipeline failed in this corpus,” without a defensible account of why, how much of the failure is synthetic-specific rather than ordinary domain shift, or whether it generalizes.

To make a publishable contribution, the authors would need at least:

1. **A design that isolates the synthesis artifact from acoustic domain shift**, e.g. real LATIC audio passed through the same WORLD/pitch-shift/restore pipeline, or synthetic audio degraded to match real channel/microphone conditions, so artifact sensitivity is testable.
2. **An independent estimate of the label-noise ceiling**, e.g. multiple annotators or a separate reliability study, so the ≈0.51 oracle result can be decomposed into model discrimination vs annotation consistency.
3. **A powered, pre-registered equivalence test for the label-efficiency null**, not a small-sign p-value from four speakers and unbalanced seeds.
4. **Control manipulations that isolate one variable at a time.** C1 cannot simultaneously change F0 and introduce the artifact and still count as evidence for artifact sensitivity.
5. **Corpus-level generalization or a clear “case study only” frame.** The abstract and conclusion currently generalize beyond the single four-speaker corpus.

**Strongest counter-argument against the residual negative observation**

Even if the residual “synthetic pretraining did not help” result were treated as the contribution, it is still uninterpretable: the authors admit the zero-shot collapse is equally consistent with ordinary covariate shift, the oracle ceiling is equally consistent with label noise, and the only pre-registered artifact control is confounded and below threshold. A mechanism-free, underpowered negative result from four speakers does not advance the field; it is a failed manipulation check rather than a finding.

---

## Issue list

### CRITICAL

1. **The paper asserts a causal mechanism that the revised design explicitly cannot test.**  
   Section 5.1 states:  
   > “Our results suggest that current neural TTS and DSP pipelines introduce systematic pipeline bias that is highly correlated with the target labels…”  
   but the same section later admits:  
   > “This account is not the only one consistent with the observation… Our design does not discriminate between them: no condition in this study holds acoustic domain constant while varying only the presence of the synthesis artifact…”  
   The manuscript still uses causal language such as “Both modeling paradigms learned the synthetic domain rather than the task” while conceding the design cannot establish that. This is a central internal contradiction.

2. **The “near-zero transferable discrimination” conclusion is not supported because the ceiling cannot be interpreted.**  
   Section 4.3 says:  
   > “even the test-label oracle cannot push either model past ≈ 0.51 — the transferable tone-error discrimination learned from synthetic data is close to nil.”  
   Yet the same paragraph concedes:  
   > “the ≈ 0.51 ceiling bounds transferable discrimination and annotation consistency together, and the two cannot be separated with a single annotated corpus.”  
   If the two cannot be separated, the oracle result cannot show that transferable discrimination is “close to nil.” It may be near the label-noise ceiling.

3. **The matched-delta control is confounded, so it cannot provide even “partial evidence” for artifact sensitivity.**  
   Section 4.4 states:  
   > “C1 shifts F0 by roughly 1.3 semitones, which introduces the artifact and a genuine pitch change on a tone-bearing syllable at the same time; the control cannot separate sensitivity to the artifact from sensitivity to the pitch change itself.”  
   Immediately after, it claims:  
   > “The result is therefore partial evidence that artifact sensitivity contributes to synthetic-domain performance, not a demonstration of it.”  
   A manipulation that confounds two causes cannot count as partial evidence for one of them.

### MAJOR

4. **The zero-shot collapse is no longer informative about synthetic artifacts.**  
   Section 5.1 concedes:  
   > “The synthetic and real recordings also differ in ordinary acoustic respects — channel, recording conditions and speaker population — and a plain covariate shift of that kind predicts the same collapse without any appeal to learned pipeline cues.”  
   This means the main empirical observation cannot support the paper’s stated diagnostic purpose.

5. **The label-efficiency null is misinterpreted as “no advantage.”**  
   Section 4.3 reports:  
   > “real-only training wins 32 of 60 baseline pairs and 22 of 38 HuBERT pairs — neither departs from parity under a two-sided exact binomial sign test (p = 0.699 and p = 0.418 respectively), which is precisely the point: synthetic pretraining buys nothing on average.”  
   A non-significant p-value from a small unbalanced grid is not evidence of equivalence. The abstract still states:  
   > “synthetic pretraining gives no advantage over real-only training.”  
   That conclusion is stronger than the design supports.

6. **The pre-registered control outcome is threshold-fragile and therefore cannot carry diagnostic weight.**  
   Section 4.4 states:  
   > “The matched-delta condition (C1) is EQUIVOCAL… far below the 20-point threshold…”  
   and later:  
   > “the Baseline's +5.03 points lies 0.03 points above the FLAT boundary, and under the weakest-model rule a value of 4.99 would have made the headline FLAT.”  
   The headline result turns on 0.03 percentage points.

7. **General conclusions exceed the acknowledged single-corpus scope.**  
   Section 5.2 admits:  
   > “every real-speech conclusion rests on a single corpus of four speakers, so all findings should be read as a rigorous single-corpus case study rather than population-level results.”  
   But the abstract concludes:  
   > “Synthetic-domain rankings therefore cannot substitute for real-speech validation.”  
   The general phrasing is not warranted by a four-speaker case study.

### MINOR

8. **Wav2Vec2 remains single-seed, yet its synthetic-domain ranking is used centrally.**  
   Abstract:  
   > “On synthetic data Wav2Vec2 leads (Macro-F1 0.766, single seed)”  
   Section 5.2:  
   > “Only Wav2Vec2 remains single-seed…”  
   The caveat is disclosed, but the ranking still anchors the synthetic-domain claim.

9. **Future work presumes an artifact mechanism that the revised text says is only one untested hypothesis.**  
   Section 6 proposes:  
   > “Adversarial Training for De-biasing… Neural Vocoding… Hybrid Architectures…”  
   These proposals are premature if the study cannot discriminate artifact overfitting from ordinary covariate shift.

10. **No acoustic comparison between synthetic and real LATIC error tokens limits ecological validity.**  
   Section 5.2:  
   > “No acoustic comparison between synthetic error tokens and real LATIC error tokens was conducted in this study.”  
   This is acknowledged, but it further weakens the claimed empirical grounding of the simulation strategy.
---

# Appendix B — R2 re-check (deepseek-v4-pro, verbatim; 157 s, reasoning 9,382 tokens)

{"findings": [
  {"id": "W1", "verdict": "addressed", "note": "The revised text correctly distinguishes iCALL's scale from its restricted distribution and reframes the bottleneck as access, not corpus size."},
  {"id": "W2", "verdict": "addressed", "note": "LoRA [25] is now cited only for parameter-efficient fine-tuning; speech-ASR adaptation is attributed to [32]."},
  {"id": "W3", "verdict": "addressed", "note": "Pipeline artifacts are explicitly labeled dataset bias rather than epistemic uncertainty, correcting the taxonomy misuse."},
  {"id": "W4", "verdict": "addressed", "note": "Accept disclosed-in-manuscript disposition; the text clearly states the ordinal-proxy limitation and lack of acoustic validation."},
  {"id": "W5", "verdict": "addressed", "note": "The mechanism is now framed as tentative and token-specific, with the overgeneralization concern adequately hedged."},
  {"id": "W6", "verdict": "addressed", "note": "Half-sandhi is now correctly glossed as canonically low or low-falling."},
  {"id": "W7", "verdict": "addressed", "note": "Canonical GOP reference Witt and Young [35] is now cited and defined."}
],
"d2_rescore": "pass",
"d2_rationale": "All previously identified domain-accuracy problems are corrected or explicitly disclosed. Remaining speculative wording is appropriately hedged and does not undermine the diagnostic study's validity."
}

---

# Appendix C — Blind checkpoint (deepseek-v4-pro, verbatim; 101 s, reasoning 5,031 tokens)

Primary commitment file sha256: ebd1c73975856e2e2c57226ca799c38e041c789e04d54e175cfbab75c8cc3454 (committed before the call).

{"editorial_decision":"minor_revision","confidence":"medium","drivers":["Abstract still generalizes beyond single-corpus case despite Section 5.2 scoping","Residual causal language about learning synthetic domain may remain after DA-C1","Label-efficiency null body wording remains stronger than non-significant result warrants","Mandatory domain-accuracy block passed; residual issues are wording/scope only"],"da_adjudication":"A defensible contribution survives as a rigorously scoped single-corpus negative diagnostic: this pipeline did not transfer or improve label efficiency. The DA's strongest causal/ceiling/confound objections were largely converted to bounded or equivocal claims. Remaining overgeneralization and causal phrasing are correctable in minor revision; no new experiments or rejection required."}
