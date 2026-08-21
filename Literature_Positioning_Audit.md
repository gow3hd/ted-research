# Literature-Positioning Audit — `paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx`

**Date:** 2026-08-19
**Target:** v4.4 (11.6k body words, 39 references, 6 numbered sections)
**Scope:** This pass asks a question no previous gate asked. Stage 2.5, Stage 3, Stage 4.5, the
independent audit and the statistics audit all checked whether the *cited* sources support the
claims made of them. This pass asks the inverse: **does the literature the paper does not cite
undermine, preempt, or recontextualise the finding?**
**Mandate:** advisory only. No manuscript, passport, memory-bank or figure file was modified.

## Method and provenance

| Surface | Substrate | Grounded? |
|---|---|---|
| Manuscript extraction + term audit | primary session (`python-docx`, grep over full text) | yes |
| Literature search + source verification | primary session (web search, PDF full-text extraction) | yes |
| Adversarial positioning critique | `deepseek-v4-pro` via `ARS_OPENAI_COMPAT_BASE_URL`, streamed, `finish_reason=stop` | **no — UNGROUNDED** |

**Cross-model payload:** the v4.4 body, captions, all 5 tables and the full reference list —
14,387 words. Redacted per the Stage 3 convention: author block, affiliation, corresponding
author + e-mail, and the CRediT paragraph replaced with `[REDACTED]`. Leak check clean (no
surname, no `@`, no affiliation string). This is the same payload class the user consented to at
Stage 3.

**Evidence labels**, per `CLAUDE.md` § Evidence standard:

- `VERIFIED-BY-EXECUTION` — the source's own full text was retrieved and read, or a check was run
  against the manuscript file, and produced the stated value.
- `INFERRED` — asserted by the ungrounded cross-model route, or surfaced by search, but the
  primary source was **not** read. Reported as a lead, never at finding severity.

DeepSeek is ungrounded and its named citations are guesses. Every work it named was independently
checked before being credited; one had a wrong author, and two of its five "contradicting cited
source" items did not survive triage. Conversely, **the five highest-severity findings below were
not raised by DeepSeek at all** — they came from the grounded pass. Both halves earned their place;
neither would have been sufficient alone.

---

## Findings at a glance

| # | Severity | Finding | Evidence |
|---|---|---|---|
| LP-1 | **SERIOUS** | An open, expert-annotated, 46-speaker L2 Mandarin corpus with word-level tone annotation (OMPAL, Interspeech 2025) exists. The paper's central motivating claim says it does not. | VERIFIED-BY-EXECUTION |
| LP-2 | **SERIOUS** | Reference [7] evaluates on **LATIC itself**, trained on native speech only, and reproduces the paper's exact failure signature (precision ≈0.11, recall ≈0.92). The paper cites it twice and never mentions this. | VERIFIED-BY-EXECUTION |
| LP-3 | **SERIOUS** | The flagship synthetic-speech-for-MDD paper (Korzekwa et al., *Speech Communication* 2022) is uncited. It reports both the synthetic-vs-real gap the paper claims as its headline **and** a synthetic-augmentation benefit that cuts against the label-efficiency null. | VERIFIED-BY-EXECUTION |
| LP-4 | MEDIUM | Purely-synthetic ASR training across architectures (Hilmes et al. 2024) already reports architecture-dependent synthetic sensitivity — and reports the vocoding effect in the **opposite** direction to §3's MFCC-protection hypothesis. | VERIFIED-BY-EXECUTION |
| LP-5 | MEDIUM | Limitation 5's "future work" — learned, realistic L2 error synthesis instead of DSP pitch-shifting — was published in 2022 (L2-GEN). | VERIFIED-BY-EXECUTION |
| LP-6 | MEDIUM | The manuscript reports **no** threshold-free discrimination metric (AUC/ROC/PR-AUC) and **no** calibration metric (ECE/Brier), in a paper whose central §4.3 claim is a calibration-vs-discrimination decomposition. | VERIFIED-BY-EXECUTION |
| LP-7 | MEDIUM | The governing reference for Saerens-style correction applied to an *uncalibrated* network (Alexandari et al., ICML 2020) is uncited. The conclusion survives; the positioning does not. | VERIFIED-BY-EXECUTION |
| LP-8 | MINOR | The imbalanced-learning / threshold-moving line (He & Garcia 2009; Davis & Goadrich 2006) is absent, making §4.3 look more novel than it is. | VERIFIED-BY-EXECUTION |
| LP-9 | MINOR | The anti-spoofing line is represented by a single narrow dataset paper [10]; ASVspoof is the expected anchor. | VERIFIED-BY-EXECUTION |
| LP-10 | MINOR | Internal tension: [9] and [21] are cited as evidence that fully synthetic training *works*, and never reconciled with the paper's conclusion that it fails. | VERIFIED-BY-EXECUTION |

---

## LP-1 — SERIOUS. The motivating scarcity claim is falsified by an open 46-speaker corpus

**Label:** VERIFIED-BY-EXECUTION (ISCA Interspeech 2025 proceedings PDF retrieved and read; Table 1
and §2.1 extracted verbatim).

**The paper claims**, §1:

> "An openly distributed, expert-annotated non-native corpus is therefore achievable; none of
> comparable speaker scale yet exists for Mandarin tone."

and §2.1:

> "The limiting factor is therefore not the absence of annotated non-native speech but the pairing
> of restricted distribution for the largest corpora with narrow speaker coverage in the open ones."

**The literature says otherwise.** Hsieh, Chi, Wang, Yeh, Liu & Chiang, *OMPAL: Bridging Speech and
Learning with an Open-Source Mandarin Pronunciation Assessment Corpus for Global Learners*,
Interspeech 2025 (Rotterdam, 17–21 Aug 2025), DOI 10.21437/Interspeech.2025-983. From the paper's
own Table 1 and §2.1, read directly:

- **46 French-L1 Mandarin learners**, 1,768 utterances, 2.9 hours
- Word-level expert annotation of **consonants, vowels and tone** — each word's tone marked correct
  or incorrect — plus five-point sentence-level scores
- Three experts per utterance, all professional Mandarin teachers
- **Open-source: Yes**, "available for commercial and non-commercial use"
- A public baseline model is released alongside it

OMPAL's own introduction makes the comparison explicit: of the three L2 Mandarin corpora,
"just one is publicly accessible, and it features recordings from merely four speakers, lacking a
comprehensive assessment methodology" — that is LATIC, this paper's sole real-speech corpus.

**Why this is serious.** It is not a missing citation. It is the load-bearing premise. The paper
was deliberately reframed (2026-08-17, 8 sites) from "the data does not exist" to "the data is not
openly accessible", and OMPAL falsifies the reframed version specifically: an openly distributed,
expert-tone-annotated Mandarin L2 corpus with **11.5× LATIC's speaker count** was published a full
year before this submission. It also supplies the obvious remedy to the paper's own most-conceded
limitation ("every real-speech conclusion rests on a single corpus of four speakers"). A reviewer
who knows the Interspeech 2025 proceedings will find this in one search.

**The honest qualification, which must not be dropped.** OMPAL does **not** fully preempt the work.
Its tone annotation is **binary word-level correctness**, not the produced-tone identity. It
therefore *cannot* support Phase I (extracting the 5×5 intended→produced confusion matrix that
drives error injection). It *can* support Phase III/IV — the binary tone-error detection evaluation,
the calibration floor, and the LOSO label-efficiency study — at 46 speakers instead of 4. So the
accurate statement is: OMPAL does not remove the need for the synthetic pipeline, but it removes the
justification for evaluating on four speakers, and it removes the claim that nothing at speaker
scale is openly available.

**Falsifier.** Evidence that OMPAL's release was withdrawn, is not in fact downloadable, or that its
tone annotation is not expert-assigned. Or a defensible reading in which "comparable speaker scale"
means something larger than 46 — but the sentence is written against LATIC's four, so that reading
is not available.

## LP-2 — SERIOUS. Reference [7] benchmarks on LATIC and reproduces the failure signature without any synthetic data

**Label:** VERIFIED-BY-EXECUTION (ISCA Interspeech 2024 PDF retrieved; §3.1 and Table 2 read
directly. Note: a first automated summary of this PDF claimed "F1 0.738" and "speechocean762 for
Mandarin" — both false. The numbers below are from the extracted text, not from that summary.)

Wang, Shi & Wang, *Pitch-Aware RNN-T for Mandarin Chinese Mispronunciation Detection and Diagnosis*,
Interspeech 2024 — the paper's own reference **[7]**:

> "We train the MDD models using the AISHELL-1 corpus and evaluate their performance with the LATIC
> dataset."

Trained on 150 h of **native** Mandarin. Evaluated on **the same LATIC corpus this paper uses**.
Their Table 2, best and baseline rows:

| System (Wang et al. 2024, on LATIC) | Precision | Recall | F1 |
|---|---|---|---|
| wav2vec2.0-CTC baseline | 0.109 | 0.917 | 0.195 |
| Stateless RNN-T, fine-tuned HuBERT | 0.109 | 0.926 | 0.196 |
| Best (Pitch Fusion Block) | 0.111 | 0.922 | 0.198–0.201 |

Against this paper's Table 3 (zero-shot on LATIC): LoRA-Wav2Vec2 error-class precision **0.1161**,
recall **0.8250**, F1 **0.2035**.

**Why this is serious.** The paper's central interpretive move is to attribute the real-speech
collapse — very low precision, high recall, massive over-flagging — to synthetic training and
artifact overfitting. Reference [7] shows a HuBERT/wav2vec2 model trained on **real native speech,
with no synthesis anywhere in the pipeline**, producing the same signature on the same corpus:
precision ≈0.11, recall ≈0.92. If the failure mode is reproduced without synthetic data, then
synthesis is not established as its cause. §5.1 already concedes that "a plain covariate shift ...
predicts the same collapse without any appeal to learned pipeline cues" — but it argues this from
first principles when the direct empirical evidence sits in a source the paper already cites.

**Two things this finding is not.** First, it is **not** a mis-citation: [7] is cited twice, for
data scarcity and for SSL promise, and both uses are supportable from its text. The defect is
positioning, not support. Second, the numbers are **not** strictly comparable — Wang et al. score
phone-level MDD over a full initial-final-tone phone inventory; this paper scores binary tone-token
detection. Per the project's referent rule, the near-identical values must not be presented as a
like-for-like match. What *is* comparable, and what matters, is the qualitative signature and the
fact that a real-trained system on this corpus performs no better.

**What is missing as a result.** The paper has no real-trained comparator on LATIC, and one is
available in its own bibliography. Its strongest possible framing — "the ceiling is the corpus and
the task, not our synthetic pipeline" — is currently unavailable to it because it never looks.

**Falsifier.** Showing that Wang et al.'s LATIC evaluation covers a different token population or
label definition such that the over-flagging signature does not in fact transfer to the tone-only
binary task; or a re-scoring of their released predictions restricted to tone tokens that shows high
precision.

## LP-3 — SERIOUS. The flagship synthetic-speech-for-MDD paper is uncited, and it cuts both ways

**Label:** VERIFIED-BY-EXECUTION (full text retrieved and read; §5.1, Table 6, Table 7 and the
ablation table extracted).

Korzekwa, Lorenzo-Trueba, Drugman & Kostek, *Computer-assisted pronunciation training — Speech
synthesis is almost all you need*, **Speech Communication 142 (2022) 22–33**, open access.
(DeepSeek surfaced this as [LIKELY] with a partly wrong author list — it inserted "Calhoun", who is
not an author. The record above is the verified one.)

This is the reference work for the exact practice this paper audits: generating mispronounced
speech with TTS / voice conversion to train MDD. It is absent from all 39 references. Two of its
results bear directly and in opposite directions:

**(a) It already reports the synthetic-vs-real gap.** Its §5.1, verbatim:

> "To better understand what prevents the model from achieving higher accuracy, we measure the
> performance of the model on synthetic pronunciation errors. ... The AUC across different severity
> levels varies from 0.928 (low severity) to 1.00 (very high severity) as shown in Table 7. **These
> AUC values are significantly higher than the results for non-native human speech**, suggesting
> that making synthetic speech errors more similar to non-native speech may improve the accuracy of
> detecting pronunciation errors."

Their real non-native AUCs are 0.686 (GUT Isle) and up to 0.834. So: near-ceiling on synthetic,
substantially lower on real, with the gap explicitly attributed to synthetic errors not resembling
genuine L2 productions. That is this paper's headline phenomenon, published in 2022, in Elsevier's
own speech journal.

**(b) It reports that synthetic augmentation *helps*, which cuts against §4.3's null.** Their
ablation: removing synthetically generated pronunciation errors (`NO-SYNTH-ERR`) drops AUC from
0.686 to 0.615 — synthetic data "increases the accuracy of the model by 11.5% in AUC."

**Why this is serious.** It simultaneously (i) removes the novelty of the transfer failure,
(ii) removes the "under-explored intersection" claim in §2.2's gap statement, and (iii) presents a
published positive result on the marginal value of synthetic data that the paper's label-efficiency
null appears to contradict. A reviewer will ask why. The paper has good answers available —
Korzekwa augments *real* human training data with synthetic material rather than training
synthetic-only, works on English segmental errors rather than Mandarin lexical tone, and uses
learned voice conversion rather than DSP pitch-shifting — but none of them are in the manuscript,
because the work is not there to answer.

**Falsifier.** Establishing that the S2S/T2S augmentation setting is disjoint enough from
synthetic-only pretraining that the ablation carries no implication for the LOSO result — which
would be a legitimate defence, but one the paper must make explicitly rather than by omission.

## LP-4 — MEDIUM. The mechanistic hypothesis was tested in ASR, and one sub-result runs the other way

**Label:** VERIFIED-BY-EXECUTION (PDF retrieved; §5.2 and §6 read).

Hilmes, Rossenbach & Schlüter, *On the Effect of Purely Synthetic Training Data for Different
Automatic Speech Recognition Architectures*, SynData4GenAI 2024. Trains three ASR architectures
(GMM-HMM, hybrid DNN-HMM, attention encoder-decoder) **solely on TTS output** and evaluates on real
speech. Conclusion, verbatim:

> "Overall we have seen that gap between real and synthetic data is smaller for traditional ASR
> systems. Real phoneme variations and stronger speaker embeddings affected these systems much less
> than an attention-encoder-decoder ASR systems."

and

> "the improvements were not consistent among the different ASR architectures used."

This is §3's mechanistic hypothesis — that high-capacity end-to-end models are more exposed to
synthetic-domain regularities than lower-capacity feature-engineered ones — already demonstrated in
ASR, together with the architecture-dependence of synthetic-domain effects that motivates this
paper's "synthetic ranking does not predict real ranking" contribution.

**The sub-result that runs the other way, and matters more.** Their §5.2 isolates the vocoding step
by passing *real* audio through mel extraction and vocoder resynthesis:

> "The degradation of GMM-HMM ranges from 0.8% to 1.8% absolute for dev-other ... For the two neural
> models this degradation is much less, ranging from an improvement of 0.2% to a degradation of
> 0.6% word error rate."

The **handcrafted** system is hurt *more* by vocoder artifacts than the neural ones. That is the
direct opposite of §3's prediction that "the MFCC pipeline used by the Baseline model would be
expected to attenuate these artifacts" and that SSL models are differentially susceptible. This
paper's own §4.4 already found no such asymmetry (C1 degrades HuBERT most at 8.09 pp but the
Baseline is "not immune" at 5.03 pp, and §5.1 concedes the prediction "our results do not bear
out"). So the finding is not that the paper is wrong — it is that the paper's failure to confirm its
own hypothesis is **corroborated by published evidence it does not cite**, and citing it converts an
awkward unconfirmed prediction into a replicated cross-domain result.

**Falsifier.** Evidence that the Griffin-Lim / mel-vocoder path in Hilmes et al. produces a
materially different artifact class from WORLD/phase-vocoder pitch-shifting, such that the
directional comparison does not carry.

## LP-5 — MEDIUM. Limitation 5's proposed future work is four-year-old prior art

**Label:** VERIFIED-BY-EXECUTION (ISCA abstract page retrieved and read).

§5.2, Limitation 5:

> "the acoustic mechanism differs from real L2 tone errors ... Future work should quantify the
> acoustic distance between simulated and genuine learner errors ... and guide more faithful error
> generation."

Zhang, Ganesan, Campbell & Korzekwa, *L2-GEN: A Neural Phoneme Paraphrasing Approach to L2 Speech
Synthesis for Mispronunciation Diagnosis*, Interspeech 2022, does exactly this: it replaces
rule-based / DSP perturbation with a learned, machine-translation-style sequence paraphrasing model
that reproduces realistic L2 mispronunciation patterns, adds diversified preference-aware decoding
to generalise to unseen words and new learner populations, and reports MDD F1 improvements of up to
3.9% in-domain and 5.0% **out-of-domain** on real L2 corpora (L2-ARCTIC, speechocean762).

The domain difference is real and defensible — L2-GEN models *segmental* phoneme substitution in
English, not Mandarin *suprasegmental* tone, and paraphrasing a phoneme string does not extend
trivially to a pitch contour. But presenting "generate more faithful errors" as an open direction,
when a learned method with out-of-domain gains has been published, understates the state of the art
and weakens the paper's positioning of its own DSP approach as the reasonable available choice.

**Falsifier.** A demonstration that no analogue of phoneme paraphrasing exists for tone sequences,
making the two lines genuinely disjoint — which would justify the framing, if stated.

## LP-6 — MEDIUM. A calibration paper with no calibration metric and no threshold-free metric

**Label:** VERIFIED-BY-EXECUTION (case-sensitive word-boundary grep over the full extracted v4.4
text).

Occurrences in the manuscript: `AUC` **0** · `ROC` **0** · `ECE` **0** · `Brier` **0** ·
`temperature scaling` **0** · `precision-recall` (as a curve) **0** · `balanced accuracy` **0**.

§4.3 is framed as separating *calibration* from *discrimination*. Every quantity it reports —
Macro-F1, error-class F1, recall, accuracy — is threshold-dependent. The field's standard instrument
for exactly this separation is the threshold-free discrimination metric (ROC-AUC, or PR-AUC under
skew), which is invariant to prior correction by construction: shifting a decision threshold moves
the operating point *along* the ROC curve and cannot change the area under it. Reporting AUC before
and after correction would have made the paper's central claim — that prior correction "recovers
calibration, not capability" — immediate and essentially unarguable, in one number.

Two concrete costs. First, the closest prior art (LP-3) reports everything in AUC, so no numerical
comparison with it is possible even if the citation were added. Second, §4.3 cites Guo et al. [39]
on network miscalibration and then reports no calibration metric at all, so the claim that the
correction "does not touch the systematic overconfidence" is asserted rather than measured.

The canonical anchor for the metric choice under class skew is Davis & Goadrich, *The relationship
between Precision-Recall and ROC curves*, ICML 2006 — uncited.

**Falsifier.** Evidence that the saved prediction artifacts hold only hard labels and no scores,
making AUC unrecoverable without a re-run. (That would be a genuine constraint and should then be
*stated*, not left silent — and the §4.3 oracle-threshold sweep implies scores were in fact
available.)

## LP-7 — MEDIUM. The governing reference for prior correction on an uncalibrated network is missing

**Label:** VERIFIED-BY-EXECUTION (arXiv record retrieved; core claims confirmed).

Alexandari, Kundaje & Shrikumar, *Maximum Likelihood with Bias-Corrected Calibration is
Hard-To-Beat at Label Shift Adaptation*, **ICML 2020**. Its central claim is precisely the
configuration §3.4 is in: the Saerens et al. [37] procedure assumes "p(y|x) is calibrated, which is
not true of modern neural networks", and correcting that with bias-corrected calibration both fixes
the estimator and beats BBSE [38] and RLLS across datasets and shifts.

§3.4 cites Saerens [37], Lipton [38] and Guo [39] — the three works Alexandari et al. sit between —
applies a fixed-prior Saerens-style shift to a demonstrably uncalibrated network, and explicitly
defers the fix: post-hoc scaling "would require a separate post-hoc scaling step fitted on held-out
real data." A calibration-literate reviewer will note that the cheap, published remedy was available
and is not discussed.

**Important: the conclusion survives.** Any monotone recalibration composed with any prior shift is
still a threshold move on a fixed score ranking, and §4.3 already reports the **oracle threshold**,
which is the supremum over all thresholds. The oracle reaches only 0.076 / 0.087 error-class F1.
Therefore no calibration method — bias-corrected or otherwise — could have exceeded that bound, and
the paper's finding is robust to this omission. This is a positioning and citation exposure, **not**
a defect in the result. That distinction should be preserved if this item is ever actioned.

**Falsifier.** A demonstration that BCTS-style recalibration alters the score *ranking* rather than
being monotone — which would break the oracle-bound argument and promote this to a substantive
finding.

## LP-8 — MINOR. The imbalanced-learning framing is absent, so §4.3 reads as more novel than it is

**Label:** VERIFIED-BY-EXECUTION (both references confirmed to exist as described).

That threshold adjustment trades minority recall for majority-class accuracy without adding
discriminative information, and that under low prevalence and weak separation a corrected classifier
converges toward the majority rule, is textbook. He & Garcia, *Learning from Imbalanced Data*, IEEE
TKDE 21(9):1263–1284, 2009, is the standard survey; Davis & Goadrich (ICML 2006) covers the metric
consequences under skew. Neither is cited.

§4.3 presents "Macro-F1 rises while error-class F1 falls from 0.133 to 0.022" as a decisive
discovery. It is a correct, well-quantified, domain-specific instantiation of a known phenomenon.
Framing it as the former invites a reviewer to say so first. Two sentences acknowledging the general
result, followed by the corpus-specific magnitudes, converts a vulnerability into evidence of
command of the literature. (Raised by DeepSeek; independently verified.)

## LP-9 — MINOR. The anti-spoofing line rests on a single dataset paper

**Label:** VERIFIED-BY-EXECUTION (ASVspoof 2019 record confirmed).

§3 supports the claim that synthesis artifacts are "reliably machine-detectable cues" with FMFCC-A
[10] alone — a Mandarin synthetic-speech-detection dataset paper. The community anchor is Todisco
et al., *ASVspoof 2019: Future Horizons in Spoofed and Fake Audio Detection*, Interspeech 2019, and
the vocoder-fingerprinting line built on it. Since the artifact-overfitting hypothesis is the
paper's stated mechanism, an anti-spoofing reviewer will expect more than one narrow dataset
citation here. (Raised by DeepSeek; independently verified.)

A related caution worth noting for §4.4: the anti-spoofing literature distinguishes *vocoded natural
speech* from *genuinely synthesised speech*, and reports that detectors trained on one vocoder
generalise poorly to others. The C0 control (WORLD round trip at pitch factor 1.0) sits on the
vocoding side of that distinction, which is consistent with its FLAT verdict.

## LP-10 — MINOR. Two cited sources are used to show synthetic-only training works, and never reconciled

**Label:** VERIFIED-BY-EXECUTION (manuscript text).

§2.2 states: "fully synthetic training data has recently been shown viable for end-to-end speech
translation [21] and domain-adapted ASR [9]." The abstract and §6 conclude that synthetic-domain
rankings "cannot substitute for real-speech validation" and that synthetic pretraining confers no
head start. These are not formally contradictory — the paper's claim is scoped to tone MDD and to
ranking transfer — but the manuscript never says *why* tone error detection should behave
differently from ASR and speech translation, where its own citations report success. Naming the
scope difference explicitly (token-level minority-class detection at 7.6% prevalence, versus
sequence-level transcription where the majority of tokens carry the signal) would close it in one
sentence. (Raised by DeepSeek; verified against the manuscript.)

---

## Cross-model triage — what DeepSeek raised and what survived

| DeepSeek item | Disposition |
|---|---|
| Korzekwa et al., *Speech Communication* — synthetic MDD line missing `[LIKELY]` | **CREDITED → LP-3.** Verified; author list corrected ("Calhoun" is not an author). DeepSeek did not know it contains the synthetic-vs-real AUC comparison or the +11.5% augmentation ablation — both found by the grounded pass. |
| He & Garcia 2009; Davis & Goadrich 2006 — imbalanced/threshold-moving line missing `[CONFIDENT]`/`[LIKELY]` | **CREDITED → LP-8, LP-6.** Both verified. |
| Todisco et al., ASVspoof 2019 — anti-spoofing line thin `[LIKELY]` | **CREDITED → LP-9.** Verified. |
| §4.3 is a known consequence of threshold-moving, not a novel decomposition | **CREDITED → LP-8.** Correct in substance. |
| C1 confounds artifact with genuine pitch change | **ALREADY IN THE PAPER.** §4.4 states this verbatim as its second qualification and reads the 5.0–8.1 pp rise as an upper bound. No action. |
| [4] Li et al. soft targets ⇒ annotation noise may explain the ceiling | **REJECTED.** §5.1 already states: "Label noise of that kind caps the Macro-F1 any model can reach, so the ≈0.51 ceiling bounds transferable discrimination and annotation consistency together, and the two cannot be separated with a single annotation." Already conceded, in the terms DeepSeek proposed. |
| [24] Shen et al. complicates the artifact narrative | **PARTIALLY ADDRESSED.** §5.1 already concedes the artifact account "should be read as one hypothesis among several rather than an established mechanism." No new action. |
| [9] Tran, [21] Moslem cut against the paper's pessimism | **CREDITED at MINOR → LP-10.** Real tension, but scoped rather than contradictory. |
| "Recent Interspeech/ICASSP work applying Wav2Vec2/HuBERT to Mandarin tone" `[LINE-ONLY]` | **INFERRED — not credited.** See below. |
| Q6: the paper survives only as a diagnostic replication, not a novelty claim | **Judgement, credited as context.** Consistent with LP-1/2/3 independently. |

**Items DeepSeek did not find:** LP-1 (OMPAL), LP-2 (ref [7] on LATIC), LP-4 (Hilmes et al.),
LP-5 (L2-GEN), LP-7 (Alexandari et al.), and the LP-6 metric audit. All six are the grounded pass's
contribution, and they include every SERIOUS finding.

## INFERRED — leads that were NOT verified and must not be cited as-is

These are recorded so they are not lost, and are explicitly **not** findings.

1. **Recent SSL-for-Mandarin-tone MDD work** `[LINE-ONLY]` (DeepSeek). No specific work was named
   and none was verified. A 2026 arXiv preprint, *Using Phonological-Level Wav2Vec2 for Mandarin
   Automatic Mispronunciation Detection and Diagnosis* (arXiv 2606.22022), appeared in search
   results; **its contents were not read**. Treat as a search hit only.
2. **Whether OMPAL's audio is downloadable today.** The paper states open availability for
   commercial and non-commercial use; the actual download endpoint was not exercised. LP-1 rests on
   the published claim of openness, which is what the manuscript's claim is about.
3. **Whether iCALL is genuinely not openly distributed** (asserted in §1 and §2.1). Not
   re-investigated here — this is claim-support territory, which earlier gates covered.

## Sources retrieved and read in full for this audit

- Korzekwa, Lorenzo-Trueba, Drugman & Kostek (2022). *Computer-assisted pronunciation training —
  Speech synthesis is almost all you need.* Speech Communication 142, 22–33.
- Hsieh, Chi, Wang, Yeh, Liu & Chiang (2025). *OMPAL: Bridging Speech and Learning with an
  Open-Source Mandarin Pronunciation Assessment Corpus for Global Learners.* Interspeech 2025,
  2415. DOI 10.21437/Interspeech.2025-983.
- Wang, Shi & Wang (2024). *Pitch-Aware RNN-T for Mandarin Chinese Mispronunciation Detection and
  Diagnosis.* Interspeech 2024, 292–296. [= manuscript ref 7]
- Hilmes, Rossenbach & Schlüter (2024). *On the Effect of Purely Synthetic Training Data for
  Different Automatic Speech Recognition Architectures.* SynData4GenAI 2024. arXiv:2407.17997.

Bibliographic records verified (abstract/record level, full text not required for the claim made):

- Zhang, Ganesan, Campbell & Korzekwa (2022). *L2-GEN.* Interspeech 2022.
- Alexandari, Kundaje & Shrikumar (2020). *Maximum Likelihood with Bias-Corrected Calibration is
  Hard-To-Beat at Label Shift Adaptation.* ICML 2020. arXiv:1901.06852.
- He & Garcia (2009). *Learning from Imbalanced Data.* IEEE TKDE 21(9), 1263–1284.
- Davis & Goadrich (2006). *The relationship between Precision-Recall and ROC curves.* ICML 2006,
  233–240.
- Todisco et al. (2019). *ASVspoof 2019: Future Horizons in Spoofed and Fake Audio Detection.*
  Interspeech 2019. arXiv:1904.05441.

---

## Bearing on the pending reference expansion

`Refs_Expansion_Candidates.md` holds 8 verified candidates against a 39 → ~45 target. LP-1 through
LP-5 and LP-7 name six works that are not merely padding toward that count — each closes a specific
positioning exposure, and three of them (OMPAL, Korzekwa 2022, Wang 2024 repositioned) bear on
claims the paper currently makes without qualification. That is a sequencing observation, not an
instruction; nothing here was actioned.

## What this audit did not do

No manuscript text, reference list, passport entry, memory-bank file or figure was modified. No
claim was re-verified against the results JSONs — the statistics audit closed that on 2026-08-19 and
nothing here disturbs it. **No finding above asserts that a reported number is wrong.** Every
finding concerns where the work sits in its literature, not whether its measurements are sound.
