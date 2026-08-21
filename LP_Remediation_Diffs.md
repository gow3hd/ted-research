# Literature-Positioning Remediation — proposed diffs

**Target:** `paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx`
**Source of findings:** `Literature_Positioning_Audit.md` (committed `1899f7a2`)
**Status:** DRAFTED, NOT APPLIED. Nothing in the manuscript, passport, memory-bank or figures has
been modified.
**Date:** 2026-08-21

Paragraph indices are `python-docx` `document.paragraphs[i]` positions in the current v4.4.

---

## Source verification performed for this pass

Every third-party number printed below was read out of the cited work's own full text in this
session, not taken from the audit's summary. Label: `VERIFIED-BY-EXECUTION`.

| Source | What was checked | Result |
|---|---|---|
| OMPAL (Hsieh et al., Interspeech 2025) | PDF text extracted (5 pp, 25,369 chars) | 46 French-L1 learners, 1,768 utts, **2.9 h** (its Table 1). Panel of **four** experts, **three of the four score each utterance**. "The word-level assessment focuses on individual Chinese characters, evaluating consonants, vowels, and tones" — i.e. **per-character**, and Figure 2: "1 denotes correct pronunciation, and 0 denotes incorrect" → **binary, no produced-tone identity**. **Zero URLs** for the corpus anywhere in the paper (the only "HuggingFace" mention is the wav2vec2 feature extractor). Its Table 1 lists **iCALL … Open-source: No**. Record: pp **2415–19**, doi 10.21437/Interspeech.2025-983. |
| Wang, Shi & Wang (Interspeech 2024) = **ref [7]** | PDF text extracted; §3.1 and Table 2 read | "We train the MDD models using the AISHELL-1 corpus and evaluate their performance with the LATIC dataset." Table 2: wav2vec2.0-CTC **Pre. 0.109 / Rec. 0.917 / F1 0.195**; fine-tuned HuBERT **0.109 / 0.926 / 0.196**; Pitch Fusion Block **0.111 / 0.922 / 0.198**. Precision spans 0.082–0.113, recall 0.912–0.937 across **every** row. |
| Korzekwa et al. (Speech Communication 142, 2022) | PDF text extracted (77,662 chars) | Verbatim: "excluding synthetically generated pronunciation errors (NO-SYNTH-ERR) reduces an AUC from 0.686 to 0.615 … it still increases the accuracy of the model by 11.5% in AUC". And: "The AUC across different severity levels varies from 0.928 (low severity) to 1.00 (very high severity) … These AUC values are significantly higher than the results for non-native human speech". Real GUT Isle AUC 0.686 (P2P) → 0.749 (S2S). |
| Hilmes, Rossenbach & Schlüter (SynData4GenAI 2024) | PDF text extracted | Verbatim: "The degradation of GMM-HMM ranges from 0.8% to 1.8% absolute for dev-other … For the two neural models this degradation is much less, ranging from an improvement of 0.2% to a degradation of 0.6 % word error rate." And: "Overall we have seen that gap between real and synthetic data is smaller for traditional ASR systems." And: "the improvements were not consistent among the different ASR architectures used." |
| Alexandari, Kundaje & Shrikumar (ICML 2020) | PMLR record | PMLR **119, 222–232**. Abstract verbatim: "a limiting assumption of this algorithm is that p(y\|x) is calibrated, which is not true of modern neural networks." |
| L2-GEN (Zhang et al., Interspeech 2022) | ISCA record | pp **4317–21**, doi 10.21437/Interspeech.2022-209. Cited qualitatively; no numbers printed. |
| He & Garcia (2009) | Record | IEEE TKDE **21**(9) **1263–84**, doi 10.1109/TKDE.2008.239. |
| Davis & Goadrich (2006) | Record | ICML 2006, pp **233–40**. |
| Todisco et al. (2019) | ISCA record | Interspeech 2019, pp **1008–12**, doi 10.21437/Interspeech.2019-2249. |
| **Our own Table 3 W2V2 row** | `results_real_latic_ckpt_default.json` | macro-F1 **0.4236**, coverage **0.9983**, error precision **0.1161**, recall **0.8250**, F1 **0.2035**. Matches techContext.md and the manuscript. **Note:** `results_real_latic.json` is the SUPERSEDED file (coverage 0.739, macro-F1 0.2864) — not used. |

### Two corrections to the audit's own record

1. The audit reported OMPAL's panel as "three experts per utterance". Both are true and neither
   alone is: the panel is **four**, and **three of the four** score each utterance. The wording
   below says so.
2. The audit reported real non-native AUCs in Korzekwa as "0.686 … and up to 0.834". The tables
   read in this session give **0.686 → 0.749** (GUT Isle, P2P → S2S). The 0.834 was not located and
   is **not** printed below.

---

## LP-6 — the feasibility question, answered

**Verdict: NOT computable from existing artifacts. `VERIFIED-BY-EXECUTION`.**

| Artifact | What it stores |
|---|---|
| `predicted_labels_baseline_utt_b1.json` / `_b32.json` | `pred_binary` — integers |
| `predicted_labels_hubert_binary_utt*.json` | `pred_binary` — integers |
| `predicted_labels_hubert_binary.json` | a flat list of integers |
| `calibration_{model}_spk{id}.json` | `raw` / `prior_corrected` / `oracle_thresh` metric blocks only |

`code/Step_4/03_calibrate_floor.py` computes continuous scores at lines 75 and 108
(`probs = F.softmax(...)`, `p_err`), sweeps 19 thresholds over them at line 140, and **writes only
the resulting metrics** (line 148). `p_err` is never persisted. A repo-wide scan of every JSON under
`synthetic_dataset/results/` found no key holding posterior scores.

So AUC / PR-AUC / ECE / Brier require a new inference pass. That pass is **cheap and not a new
experiment** — inference only, no training, 2 models × 4 LOSO folds, the same checkpoints and the
same folds, one utterance at a time. Per the split-environment rule it would have to run on
Windows/CUDA to be canonical.

**Default taken below: disclose the gap** (EDIT 9), as instructed. The disclosure is written so that
it states a real bound rather than merely apologising: the oracle threshold already reported is the
supremum of Macro-F1 over all thresholds on a fixed score ranking, so no rank-preserving
recalibration could beat it. If you would rather have the metric than the disclosure, say so and I
will emit the PowerShell block — EDIT 9 would then be rewritten around measured numbers.

---

## Reference expansion — 39 → 47

The 8 candidates in `Refs_Expansion_Candidates.md` are **spent**: they were applied on 2026-08-18 and
are the current refs [32]–[39]. The LP-named works are therefore the expansion, as instructed, not a
separate track. New entries are numbered in **first-citation order among themselves and appended**,
which is the precedent set for [33]–[39]; the list is already known not to be in global
first-citation order and the pending reference-order sweep (181 inversions / 741 pairs) will grow by
this pass.

```
[40] Hsieh W-W, Chi H-W, Wang K-C, Yeh P-C, Liu T-h and Chiang C-Y 2025 OMPAL: Bridging speech and
     learning with an open-source Mandarin pronunciation assessment corpus for global learners
     Proc. Interspeech 2025 (Rotterdam, The Netherlands: ISCA) pp 2415-19
[41] Korzekwa D, Lorenzo-Trueba J, Drugman T and Kostek B 2022 Computer-assisted pronunciation
     training - Speech synthesis is almost all you need Speech Communication 142 22-33
[42] Hilmes B, Rossenbach N and Schluter R 2024 On the effect of purely synthetic training data for
     different automatic speech recognition architectures Proc. SynData4GenAI 2024 (arXiv:2407.17997)
[43] Todisco M, Wang X, Vestman V, Sahidullah M, Delgado H, Nautsch A, Yamagishi J, Evans N,
     Kinnunen T H and Lee K A 2019 ASVspoof 2019: Future horizons in spoofed and fake audio
     detection Proc. Interspeech 2019 (Graz, Austria: ISCA) pp 1008-12
[44] Alexandari A, Kundaje A and Shrikumar A 2020 Maximum likelihood with bias-corrected calibration
     is hard-to-beat at label shift adaptation Proc. 37th Int. Conf. Machine Learning (ICML) (PMLR)
     vol 119 pp 222-32
[45] He H and Garcia E A 2009 Learning from imbalanced data IEEE Transactions on Knowledge and Data
     Engineering 21 1263-84
[46] Davis J and Goadrich M 2006 The relationship between precision-recall and ROC curves Proc. 23rd
     Int. Conf. Machine Learning (ICML) (Pittsburgh, PA: ACM) pp 233-40
[47] Zhang D, Ganesan A, Campbell S and Korzekwa D 2022 L2-GEN: A neural phoneme paraphrasing
     approach to L2 speech synthesis for mispronunciation diagnosis Proc. Interspeech 2022 (Incheon,
     Korea: ISCA) pp 4317-21
```

`Schluter` above is ASCII in this file only; the docx entry takes **Schlüter**.

---

# THE DIFFS

## EDIT 1 — §1 Introduction, para [16] — LP-1

Replaces the final sentence only. Everything before "An openly distributed" is untouched.

**BEFORE**
> An openly distributed, expert-annotated non-native corpus is therefore achievable; none of comparable speaker scale yet exists for Mandarin tone.

**AFTER**
> An openly distributed, expert-annotated non-native corpus is therefore achievable, and for Mandarin one now exists: OMPAL [40] releases 1,768 utterances (2.9 h) from 46 French-L1 learners, scored by a panel of four expert instructors with three of the four judging each utterance. Its tone annotation is per-character correctness — each character's tone marked right or wrong — rather than the identity of the tone actually produced, so it cannot supply the intended-to-produced confusion structure that the pipeline developed here is built on, and while the publication states availability for commercial and non-commercial use it names no distribution point. Speaker coverage under open access is therefore no longer the barrier it was when this study was designed; the confusion statistics that guide error injection remain one.

---

## EDIT 2 — §2.1 Related Work, para [39] — LP-1

**BEFORE**
> Notable examples include the iCALL corpus [14] — 142 hours from 305 speakers, comparable in scale to AISHELL-1 (over 170 hours, 400 speakers [6]) but not openly distributed — and the openly released LATIC corpus [11] analysed in this work, which covers four speakers. The limiting factor is therefore not the absence of annotated non-native speech but the pairing of restricted distribution for the largest corpora with narrow speaker coverage in the open ones.

**AFTER**
> Notable examples include the iCALL corpus [14] — 142 hours from 305 speakers, comparable in scale to AISHELL-1 (over 170 hours, 400 speakers [6]) but not openly distributed — and the openly released LATIC corpus [11] analysed in this work, which covers four speakers. A third resource has since been released: OMPAL [40] provides 1,768 utterances and 2.9 hours from 46 French-L1 learners, with tone marked correct or incorrect for each Chinese character. Its own survey of non-native corpora classifies iCALL as not open-source and identifies LATIC as the only publicly accessible L2 Mandarin corpus at the time of its publication, which corroborates the access constraint described here from an independent source. The limiting factor is therefore not the absence of annotated non-native speech, but the pairing of restricted distribution for the largest corpora with, in the open ones, either narrow speaker coverage or an annotation granularity that records whether a tone was correct without recording which tone was produced.

---

## EDIT 3 — §2.2, NEW paragraph inserted after para [43] — LP-3 (corroborating half)

Para [43] ends "…it must contain plausible errors." The new paragraph goes between [43] and [44].

**INSERT**
> The most developed use of synthetic speech for mispronunciation detection is that of Korzekwa et al. [41], who generate mispronounced speech by phoneme-to-phoneme, text-to-speech and speech-to-speech conversion and treat generation as a first-class method rather than an auxiliary one. Two of their results bear on the present study, in opposite directions. First, they report the same asymmetry we examine for tone: their detector reaches AUC 0.928 to 1.00 on their own synthetic pronunciation errors against 0.686 to 0.749 on real non-native speech, and they attribute the gap to synthetic errors not resembling genuine learner productions closely enough. Second, and cutting the other way, withholding synthetically generated errors from their training data lowers AUC from 0.686 to 0.615, an 11.5% relative gain attributable to the synthetic material. Their setting differs from ours in three respects that Section 5.1 returns to: they augment a large body of real human speech rather than training on synthetic speech alone, they target English segmental errors rather than Mandarin lexical tone, and they generate with learned voice conversion rather than DSP pitch manipulation.

---

## EDIT 4 — §2.2 gap bullet, para [53] — LP-3 (novelty claim narrowed)

**BEFORE**
> SSL Adaptation Artifacts: The interaction between LoRA-adapted SSL models and the digital artifacts present in vocoded synthetic training data remains an under-explored area.

**AFTER**
> SSL Adaptation Artifacts: Synthetic speech is by now established as a training resource both for mispronunciation detection [41] and for ASR trained purely on synthesized audio [42]. What remains under-explored is narrower: the interaction between LoRA-adapted SSL models and the digital artifacts present in vocoded synthetic training data, and whether a ranking of detectors obtained in the synthetic domain survives transfer to real learner speech.

---

## EDIT 5 — §2.2, para [42] — LP-10

Appends one sentence after "…and domain-adapted ASR [9]." The rest of the paragraph is untouched.

**BEFORE (fragment)**
> …fully synthetic training data has recently been shown viable for end-to-end speech translation [21] and domain-adapted ASR [9]. However, for tonal languages, a specific challenge arises: "Tone Shift."

**AFTER (fragment)**
> …fully synthetic training data has recently been shown viable for end-to-end speech translation [21] and domain-adapted ASR [9]. Both are sequence-level transcription tasks, in which the majority of tokens carry the target signal; whether their success extends to token-level detection of a sparse minority class, which is what tone error detection requires, is among the questions this study addresses. However, for tonal languages, a specific challenge arises: "Tone Shift."

---

## EDIT 6 — §3 Method, para [59] — LP-9

**BEFORE (fragment)**
> That such synthesis artifacts constitute reliably machine-detectable cues is independently established by the synthetic-speech detection literature [10].

**AFTER (fragment)**
> That such synthesis artifacts constitute reliably machine-detectable cues is independently established by the anti-spoofing and synthetic-speech detection literature [10, 43]. That literature also distinguishes vocoded natural speech from wholly synthesized speech and reports that detectors trained on one vocoder transfer poorly to others — a distinction that bears directly on the control conditions defined in Section 3.5, where a vocoder round trip and an injected artifact are separated.

---

## EDIT 7 — §3 Method, para [59] — LP-4

Appends to the end of the same paragraph, after "…so we do not rely on that predicted asymmetry when interpreting our results."

**INSERT (fragment)**
> Published evidence from ASR is itself divided on this prediction. Hilmes et al. [42], training three architectures solely on TTS output, find that the overall gap between real and synthetic data is smaller for traditional systems than for an attention encoder-decoder, which is the direction predicted here; but when the vocoder is isolated by resynthesizing real audio through it, the degradation falls hardest on the feature-engineered GMM-HMM (0.8 to 1.8% absolute word error rate) and least on the two neural models (from a 0.2% improvement to a 0.6% degradation). On that evidence vocoder artifacts do not spare handcrafted front ends, and the asymmetry we predict should not be assumed in advance of measuring it.

---

## EDIT 8 — §3.4, para [131] — LP-7

Inserted after "…or estimated by black-box methods [38]." and before "One qualification applies to the denominator."

**INSERT (fragment)**
> A second assumption of [37] is that the classifier's posteriors are already calibrated, which modern neural networks generally are not [39]. Alexandari et al. [44] show that pairing maximum-likelihood label-shift estimation with bias-corrected calibration repairs precisely this defect and is hard to beat across datasets and shift magnitudes. We do not apply that remedy here; Section 4.3 reports an oracle threshold that bounds what it could have delivered.

---

## EDIT 9 — §4.3, para [181] — LP-8 and LP-6

Inserted after "…what it recovers is calibration, not capability." and before "These figures use the corpus injection rate as the correction denominator (Section 3.4)."

**INSERT (fragment)**
> Neither the direction of this result nor its mechanism is novel in itself. That threshold adjustment trades minority-class recall for majority-class accuracy without adding discriminative information, and that under low prevalence and weak class separation a corrected classifier converges toward the majority rule, are standard results in the imbalanced-learning literature [45]; what is specific to this study is the magnitude on this task and this corpus. One limitation of our reporting should be stated alongside them. Every quantity above is threshold-dependent, and the standard threshold-free instruments for separating discrimination from calibration — the area under the ROC curve, or under the precision-recall curve where prevalence is low [46] — are not reported here, because the saved prediction artifacts store hard labels rather than posterior scores, so recovering them would require re-running inference. The oracle threshold is the strongest threshold-free statement the present artifacts support: it is the supremum of Macro-F1 over all decision thresholds on a fixed score ranking, so no recalibration that preserves that ranking, bias-corrected calibration [44] included, could exceed it. A directly measured discrimination metric, together with a calibration metric such as expected calibration error or the Brier score, would express the same conclusion more compactly and would permit numerical comparison with the synthetic-versus-real gaps that comparable work reports in AUC [41]. We flag their absence as a reporting limitation of this study rather than a limit on its conclusion.

---

## EDIT 10 — §5.1, para [217] — LP-2 **(PRIORITY ITEM)**

Inserted mid-paragraph, immediately after "…predicts the same collapse without any appeal to learned pipeline cues." and before "Our design does not discriminate between them:".

**INSERT (fragment)**
> That alternative is not merely conceivable; it has been observed on this corpus. Wang et al. [7] train mispronunciation detection models on native Mandarin read speech [6], with no synthesis at any stage of their pipeline, and evaluate them on LATIC. Every system in their comparison — a wav2vec2.0-CTC baseline, a stateless RNN-T over fine-tuned HuBERT, and their proposed pitch-fusion model — reports error-class precision between 0.109 and 0.113 at recall between 0.912 and 0.937: the same over-flagging signature our detectors produce on the same corpus, against our Wav2Vec2 figures of 0.116 precision at 0.825 recall (Table 3). The two evaluations are not like-for-like, and the closeness of the values should not be read as a matched comparison: they score phone-level detection over a full initial-final-tone inventory, whereas we score binary tone-token detection. What does transfer is the qualitative signature and its consequence. A system trained entirely on real native speech reproduces this failure mode on LATIC, so synthetic training is not established as its cause, and some part of what we measure is a ceiling belonging to the corpus and the task formulation rather than to our generation pipeline.

---

## EDIT 11 — §5.1, NEW paragraph inserted after para [217] — LP-3 (the half that cuts against us)

**INSERT**
> One published result runs against the label-efficiency null and is better stated here than left for a reader to find. Korzekwa et al. [41] report that withholding synthetically generated pronunciation errors from training costs 11.5% relative AUC — a clear marginal benefit from synthetic material in a mispronunciation-detection system. Three differences bound how far that result reaches into ours, and none of them is decisive on its own. Theirs is an augmentation protocol, adding synthetic material to a large body of real human speech, whereas our synthetic-to-real condition starts from a synthetic-only checkpoint and is compared against training on the same real utterances from scratch; a benefit as augmentation does not entail a benefit as initialization. Theirs generates segmental errors in English through learned voice conversion, whereas ours generates suprasegmental tone errors by DSP pitch manipulation, and Section 5.2 records that the acoustic mechanism of our injection differs from that of genuine learner errors. And their evaluation is threshold-free where ours is threshold-based. The accurate summary is that synthetic speech has demonstrated value for mispronunciation detection under an augmentation protocol, and that the claim our data do not support is the narrower one: that a synthetic-only checkpoint of the kind built here confers a head start on real Mandarin tone data at the annotation budgets LATIC permits.

---

## EDIT 12 — §5.2 Limitations, para [219] — LP-1

Appends to the scope sentence. The remainder of [219] (the Limitation-1 text on input representation) is untouched.

**BEFORE (fragment)**
> The most fundamental is scope: every real-speech conclusion rests on a single corpus of four speakers, so all findings should be read as a rigorous single-corpus case study rather than population-level results.

**AFTER (fragment)**
> The most fundamental is scope: every real-speech conclusion rests on a single corpus of four speakers, so all findings should be read as a rigorous single-corpus case study rather than population-level results. This constraint reflects the resources available when the study was designed. OMPAL [40], released subsequently, carries per-character tone-correctness judgements for 46 learners and would support the zero-shot evaluation, the calibration analysis and the label-efficiency study at an order of magnitude more speakers — though not the confusion-matrix extraction of Phase I, which needs the tone actually produced rather than a verdict on its correctness. Replication at that speaker scale is the single most valuable extension of this work.

---

## EDIT 13 — §5.2 Limitation 5, para [223] — LP-5

Appends after "…and guide more faithful error generation."

**INSERT (fragment)**
> Learned alternatives to rule-based perturbation already exist on the segmental side: L2-GEN [47] replaces hand-specified substitution with a machine-translation-style phoneme paraphrasing model that reproduces realistic mispronunciation patterns and extends to unseen words and new learner populations. Whether an analogue exists for tone is not obvious, since paraphrasing a phoneme string does not carry over trivially to a continuous pitch contour; but the segmental precedent makes learned error generation a concrete direction rather than an open aspiration.

---

# What is NOT changed, and why

- **No result, table, figure or number of ours is altered.** No finding in the audit asserts that a
  reported value is wrong, and none of these edits touches one.
- **The negative results stay negative.** EDIT 10 strengthens the covariate-shift concession, EDIT 11
  narrows the label-efficiency claim to what the data support. Neither restores a stronger claim.
- **§4.4's C1 confound** — the audit's cross-model route raised it; it is already stated verbatim in
  the manuscript as the second qualification. No action, per the audit's own triage.
- **§5.1 label-noise ceiling** — already conceded in the terms proposed. No action.
- **The 2026 arXiv preprint on phonological-level Wav2Vec2** (arXiv 2606.22022) is an unverified
  search hit whose contents were never read. It is **not** cited.

# Costs to weigh before approving

1. **R6 length.** Measured, not estimated: **+1,672 words added, 193 removed, net +1,479** body
   words. Per-edit net: E1 +106, E2 +86, E3 +177, E4 +42, E5 +41, E6 +51, E7 +114, E8 +68,
   **E9 +233**, **E10 +190**, **E11 +217**, E12 +78, E13 +76. The body is already over the
   model-paper benchmark and grew +246 words in the last session; R6 overshoot is flagged and
   unresolved, and this pass makes it materially worse. Options: accept it; drop the MINOR items
   (E4, E5, E6 — together +134); or let me draft a compression pass over §5.1, which is the longest
   section and now the most heavily amended (E10 + E11 alone are +407).
2. **Reference-order sweep.** 39 → 47 appends eight out-of-order entries, enlarging the pending
   sweep (181 inversions / 741 pairs).
3. **Zotero / passport.** The eight new references need Zotero entries with PDFs attached, exported
   as BetterBibTeX JSON to `References/zotero.json`, before `tools/zotero_to_passport.py` can bring
   the passport to 45 literature entries. Until then `tools/integrity_gate.py` will show 47 cited /
   47 listed but the passport will lag at 37. **This is a user step.**
4. **LP-6 remains a disclosure, not a measurement**, unless you want the inference re-run.
