# -*- coding: utf-8 -*-
"""Supplementary-split edit spec for v4.4.

Every entry names the paragraph index, the operation, and the S-section that
receives the removed text.  Nothing is softened or dropped: text removed from a
span is reproduced VERBATIM in the supplementary document.
"""

# ---------------------------------------------------------------- main-text edits
# mode "spans": (start_fragment, end_fragment, replacement, S-section-for-removed-text)
# mode "whole": full replacement text written into the first <w:t>
# mode "parts": {run_index: text}
# mode "append": text appended to the last non-empty <w:t>

EDITS = [
  # ---- M4: the supplementary pointer that section 3 lost -------------------
  dict(i=61, mode="append", text=" Derivations, algorithm listings, hyperparameter"
       " tables and the pre-registered decision rules that support this section are"
       " provided in the Supplementary Material (Sections S1–S11), cited at the"
       " point of use.", S=None),

  # ---- S1  MFCC attenuation ------------------------------------------------
  dict(i=60, mode="spans", spans=[
    ("After computing the STFT power spectrum",
     "discarding fine spectral detail that encodes artifact signatures.",
     "The Mel filterbank and the subsequent cepstral truncation smooth narrow-band"
     " phase artifacts into broadband energy and discard the fine spectral detail"
     " that carries artifact signatures; Supplementary Material S1 gives the"
     " filterbank and cepstral parameters and the full attenuation argument.", "S1"),
    ("Self-supervised learning models (Wav2Vec2 and HuBERT), by contrast",
     "rather than learning the tonal contour that signals genuine L2 errors.",
     "Self-supervised models, by contrast, ingest the raw waveform and preserve all"
     " spectrotemporal structure, including synthetic phase artifacts; because their"
     " objective rewards any discriminative pattern in the input, they are susceptible"
     " to latching onto artifact signatures—which co-occur systematically with error"
     " tokens throughout the synthetic corpus—rather than the tonal contour that"
     " signals genuine L2 errors.", "S1"),
  ]),

  # ---- S2  error-injection algorithm --------------------------------------
  dict(i=79, mode="whole", S="S2", text=
    "Error budget, victim selection, confusion sampling and label logging follow the"
    " algorithm given in Supplementary Material S2; substitute tones are drawn from the"
    " row-normalized off-diagonal of the LATIC confusion matrix, which is what makes the"
    " realized corpus TER (30.02%) match λ."),

  # ---- S3  pitch-shift scaling factor -------------------------------------
  dict(i=84, mode="whole", S="S3", text=
    "Tone errors are realized through two coupled mechanisms: the substituted pinyin"
    " (carrying the produced tone Tp) is supplied directly to the TTS front-end, so that"
    " the synthesized syllable carries the contour of the produced tone; and the"
    " fundamental frequency (F0) of each error syllable is additionally scaled with the"
    " WORLD vocoder [23] by a perturbation factor δ, computed deterministically from the"
    " interval between the intended and produced tone indices."),
  dict(i=89, mode="whole", S="S3", text=
    "The factor applies an approximate 8% frequency change per unit of tone-index"
    " difference and, because the substituted pinyin already determines the synthesized"
    " contour, acts as a register exaggeration rather than a faithful register model"
    " (Supplementary Material S3). Crucially, this DSP manipulation introduces specific"
    " spectral artifacts (phase incoherence) that mimic the “unnaturalness” sometimes"
    " found in strained L2 speech, but also pose a risk of overfitting."),

  # ---- S4  virtual speakers and global perturbations ----------------------
  dict(i=90, mode="spans", spans=[
    ("to generate three virtual speaker profiles:",
     "to generate three virtual speaker profiles:",
     "to generate three virtual speaker profiles (Virtual Male, Virtual High, and the"
     " unmodified Huayan voice; parameters in Supplementary Material S4).", None),
  ]),
  dict(i=95, mode="whole", S="S4", text=
    "Two further global perturbations are applied: low-amplitude Gaussian noise is added"
    " to every utterance to simulate recording conditions, and utterances containing"
    " injected errors receive an additional random time-stretch jitter (parameters in"
    " Supplementary Material S4). We flag the latter explicitly: because the jitter is"
    " applied only to error-bearing utterances, it constitutes a second label-correlated"
    " synthesis cue alongside the vocoder pitch manipulation (see Limitations)."),

  # ---- S5  baseline features and CNN-LSTM ---------------------------------
  dict(i=99, mode="parts", S="S5", parts={
    0: "Feature extraction and pooling:",
    1: " for each analysis frame we extract a 42-dimensional vector of 13 MFCCs, the"
       " fundamental frequency and their first- and second-order derivatives. Each"
       " syllable is partitioned into initial, medial and final thirds and every feature"
       " is pooled within each region by mean and standard deviation, giving a"
       " 252-dimensional token vector, Z-score normalized with statistics fitted on the"
       " training split. Frame, hop, pitch-range and window parameters are in"
       " Supplementary Material S5."}),
  dict(i=104, mode="whole", S="S5", text=
    "The architecture is a hybrid 1D CNN-LSTM — stacked 1D convolutions for local"
    " co-articulation context, a bidirectional LSTM for the sentence intonation"
    " trajectory, and a fully connected head over the two output classes — trained with"
    " Weighted Cross-Entropy Loss whose weights are inversely proportional to"
    " training-set class frequency. That weighting counteracts the class imbalance and,"
    " as Section 3.4 discusses, sets the prior embedded in the trained detector. Layer"
    " widths, dropout, optimizer and schedule are in Supplementary Material S5."),

  # ---- S6  SSL adaptation --------------------------------------------------
  dict(i=115, mode="whole", S="S6", text=
    "Both SSL models require audio resampled to 16,000 Hz (vs. 22,050 Hz for the"
    " Baseline), a constraint of the pre-trained feature extractors that does not affect"
    " the tone labels or the evaluation protocol."),
  dict(i=116, mode="whole", S="S6", text=
    "Parameter-Efficient Fine-Tuning (PEFT): adapting these large pre-trained models"
    " (≈95M–317M parameters) on a small synthetic corpus risks catastrophic forgetting,"
    " so we use Low-Rank Adaptation (LoRA), which freezes the pre-trained weights and"
    " injects trainable low-rank matrices into the attention projections (rank 32 for"
    " Wav2Vec2-XLSR-53 and 8 for HuBERT-base, α = 2r). The update rule and the full"
    " adapter configuration are in Supplementary Material S6."),
  dict(i=124, mode="whole", S="S6", text=
    "Adaptation Scope: adaptation is confined to the injected LoRA adapters and the"
    " task-specific output head; all pre-trained encoder weights remain frozen, so the"
    " Wav2Vec2/HuBERT comparison is not confounded by differing amounts of unfrozen"
    " encoder capacity. Supplementary Material S6 records an earlier configuration in"
    " which two encoder layers were marked trainable but were silently re-frozen by the"
    " parameter-efficient wrapper and therefore never updated."),
  dict(i=125, mode="whole", S="S6", text=
    "Optimization: Wav2Vec2-XLSR-53 is fine-tuned with the CTC (Connectionist Temporal"
    " Classification) loss; HuBERT-base receives a linear binary classification head"
    " (768→2) on the encoder output and is trained with Weighted Cross-Entropy Loss"
    " (class weights 1.0 / 2.33, mirroring the CNN-LSTM Baseline). This aligns HuBERT’s"
    " training objective with that of the Baseline, isolating raw-waveform SSL"
    " representations as the sole independent variable; optimizers, learning rates, batch"
    " sizes and epoch counts are in Supplementary Material S6."),
  dict(i=126, mode="whole", S="S6", text=
    "For Wav2Vec2, tone sequences are decoded from the CTC logits by greedy argmax, with"
    " consecutive duplicates collapsed and blank tokens removed; the decoded sequence is"
    " aligned positionally with the reference and a token is scored as an error when the"
    " decoded tone differs from the reference tone."),
  dict(i=127, mode="whole", S="S6", text=
    "For HuBERT, the encoder’s frame sequence is partitioned into N equal segments"
    " (N = number of tone-bearing syllables in the utterance) and each segment is"
    " mean-pooled into a syllable representation, giving exactly one binary prediction"
    " per syllable with 100% token coverage and eliminating the CTC blank-collapse issue"
    " that afflicted the prior 5-class formulation."),

  # ---- S7  prior-correction estimator: relation to prior work -------------
  dict(i=132, mode="spans", spans=[
    ("A second assumption of [37] is that",
     "Section 4.3 reports an oracle threshold that bounds what it could have delivered.",
     "Its further assumption that the posteriors are already calibrated does not hold for"
     " modern neural networks [39]; we do not apply the maximum-likelihood remedy that"
     " repairs this, and Section 4.3 reports an oracle threshold that bounds what it could"
     " have delivered. Supplementary Material S7 states the relation to that literature.",
     "S7"),
    ("In current terminology the training-to-deployment change is a label shift",
     "while the class-conditional p(x|y) is assumed stable [38].",
     "", "S7"),
  ]),

  # ---- S8  LOSO protocol details ------------------------------------------
  dict(i=133, mode="whole", S="S8", text=
    "Label-efficiency protocol. Because LATIC contains only four speakers (per-speaker"
    " TERs 2.86%, 3.54%, 5.14%, and 18.96% — a sevenfold range dominated by a single"
    " outlier, speaker 0011), we adopt a leave-one-speaker-out (LOSO) design: one speaker"
    " is held out entirely for testing and the remaining three form a fine-tuning pool"
    " from which n utterances are drawn (n ∈ {50, 100, 200, 400, 800}; 15% of each draw is"
    " reserved for early-stopping validation, yielding realized training sizes of 42–680"
    " utterances). Three conditions are compared for both the CNN-LSTM Baseline and"
    " LoRA-HuBERT-Binary: (i) synthetic-only, the Phase III checkpoint evaluated"
    " zero-shot; (ii) synthetic→real, the same checkpoint fine-tuned on the n real"
    " utterances; and (iii) real-only, an identically configured model trained on the same"
    " utterances without synthetic pretraining. Class weighting, model selection and"
    " scaler refitting follow the same rules in every condition (Supplementary Material"
    " S8). Wav2Vec2-CTC is excluded from fine-tuning; only a single completed training run"
    " is available for it (see the Limitations). The design isolates the marginal value of"
    " synthetic pretraining at every real-annotation budget."),

  # ---- S9  pre-registered decision thresholds (MANDATED DISCLOSURE) -------
  dict(i=137, mode="whole", S="S9", text=
    "Decision thresholds were pre-registered before any control code was written: a mean"
    " false-positive-rate increase of at least 20 percentage points counts as ELEVATED, a"
    " change within ±5 points as FLAT, and anything between the two as EQUIVOCAL. The"
    " weakest verdict across the three detectors is the headline for each variant, and"
    " results may not be pooled across detectors to cross a threshold. The primary outcome"
    " is the false-positive rate on the 17,470 tone-correct tokens of the synthetic test"
    " set. The pre-registration is reproduced in full in Supplementary Material S9, which"
    " gives the rationale for each boundary and for the deliberately wide intermediate"
    " zone."),

  # ---- S10  sensitivity at the effective prior (MANDATED DISCLOSURE) ------
  dict(i=182, mode="spans", spans=[
    ("In three of the eight fold–model cells the corrected error-class F1 is then exactly zero",
     "the eleven tokens the Baseline still flags on 0012 are all false positives.",
     "In three of the eight fold–model cells the corrected error-class F1 is then exactly"
     " zero. Supplementary Material S10 reports that sensitivity analysis cell by cell.",
     "S10"),
    ("Fold 0011 is not an exception to this but a demonstration",
     "so a four-speaker pool cannot serve the fold that most needs correcting.",
     "Fold 0011 is not an exception to this but a demonstration of the estimator’s"
     " structure: for that high-error speaker (TER 19.0%) the pool-estimated prior (3.8%)"
     " underestimates the true prior and the correction hurts (0.483→0.453). As noted in"
     " Section 3.4 this is systematic, not incidental.",
     "S10"),
  ]),

  # ---- [185] tightening ----------------------------------------------------
  dict(i=185, mode="spans", spans=[
    ("The central hypothesis — that synthetic pretraining provides a useful initialization",
     "(fold-matched win/loss counts are given in the coverage note below).",
     "The central hypothesis — that synthetic pretraining provides a useful initialization"
     " once real data arrives — is not supported: real-only (scratch) training matches or"
     " exceeds the synthetic→real condition at nearly every budget for both architectures"
     " (fold-matched win/loss counts in the coverage note below).", None),
    ("The two arms are not like-for-like at this budget",
     "so we compare conditions only within an architecture.",
     "The two arms are not like-for-like at this budget and their standard deviations are"
     " not comparable (see the coverage note below), so conditions are compared only"
     " within an architecture.", None),
    ("For HuBERT the same summary would be an artefact of averaging",
     "is wider than the entire raw-to-oracle recovery reported above.",
     "For HuBERT the same summary would be an artefact of averaging: the per-fold effects"
     " are +0.112, −0.035, −0.010 and +0.027, a reversal of sign across speakers whose"
     " speaker-level interval, [−0.079, +0.126], is wider than the entire raw-to-oracle"
     " recovery reported above.", None),
    ("Whether substantially more real data would clear the majority-class null",
     "which are nearly flat from n = 340 to n = 680.",
     "Whether more real data would clear the majority-class null, or whether the ceiling"
     " is intrinsic to the corpus and to the binary token-level task formulation, cannot"
     " be determined from these curves, which are nearly flat from n = 340 to n = 680.",
     None),
  ]),

  # ---- S11  coverage note (MANDATED DISCLOSURE) ---------------------------
  dict(i=189, mode="whole", S="S11", text=
    "Coverage note. The Baseline grid is complete (4 folds × 3 seeds per cell, 12 runs);"
    " the HuBERT grid covers all four folds at every budget but with fewer seeds on folds"
    " 0012 and 0013 (8 runs per cell at n ≤ 340, 6 at n = 680); the zero-shot row covers"
    " all four folds. Over fold- and seed-matched"
    " run pairs, real-only training wins 32 of 60 baseline pairs and 22 of 38 HuBERT pairs;"
    " neither departs from parity under a two-sided exact binomial sign test (p = 0.699 and"
    " p = 0.418). These pairs are not independent trials — the same held-out speaker recurs"
    " across five nested budgets and up to three seeds — so the sign test is a conservative"
    " descriptive check, not evidence of equivalence, and the speaker-level intervals given"
    " above are what bounds the effect. Read that way the arms separate: the Baseline win"
    " rates are balanced across folds, whereas HuBERT’s aggregate 22 of 38 is a cancellation"
    " rather than a null — two folds favour real-only training unanimously and the"
    " error-dense fold 0011 favours synthetic pretraining almost unanimously, so two"
    " opposite-signed effects average to a parity that describes neither. The unequal grids"
    " have two consequences: the HuBERT cell means are weighted more heavily toward folds"
    " 0010 and 0011, and the two architectures’ standard deviations are computed over"
    " different numbers of runs and mix seed with speaker variance differently. They must"
    " not be compared across architectures and no cross-architecture difference in magnitude"
    " should be read off Table 4; the within-architecture comparison is unaffected, being"
    " computed over matched pairs in which the imbalance cancels. Supplementary Material S11"
    " gives the per-fold win rates, the unanimity counts and the weighting arithmetic."),
]

# ------------------------------------------------------- whole-paragraph deletions
# (index, S-section that receives the paragraph, note)
DELETES = [
  (80,  "S2",  "victim selection / confusion sampling bullet"),
  (81,  "S2",  "label logging bullet"),
  (85,  "S3",  "lead-in to the delta equation"),
  (86,  None,  "empty spacer around the delta equation"),
  (87,  "S3",  "DISPLAY EQUATION: delta = 1.0 + (0.08 x (Tproduced - Tintended))"),
  (88,  None,  "empty spacer around the delta equation"),
  (91,  None,  "empty spacer before the virtual-speaker bullets"),
  (92,  "S4",  "Virtual Male bullet (3 oMath)"),
  (93,  "S4",  "Virtual High bullet (3 oMath)"),
  (94,  "S4",  "Original voice bullet"),
  (100, "S5",  "segmental statistical pooling bullet"),
  (101, "S5",  "input dimension bullet (2 oMath)"),
  (102, "S5",  "normalization bullet"),
  (105, None,  "empty spacer before the CNN-LSTM bullets"),
  (106, "S5",  "CNN bullet"),
  (107, "S5",  "BiLSTM bullet"),
  (108, "S5",  "classification head bullet"),
  (109, "S5",  "loss function bullet (1 oMath)"),
  (110, "S5",  "optimization bullet"),
  (117, None,  "empty spacer around the LoRA equation"),
  (118, "S6",  "DISPLAY EQUATION: W = W0 + (alpha/r) B A"),
  (119, None,  "empty spacer around the LoRA equation"),
  (120, "S6",  "LoRA rank bullet"),
  (121, "S6",  "LoRA alpha bullet"),
  (122, "S6",  "LoRA target-modules bullet"),
  (123, None,  "empty bullet spacer"),
]

# ------------------------------------------------------------ supplementary layout
S_TITLES = {
 "S1":  "S1. Attenuation of synthesis artifacts by the MFCC front end",
 "S2":  "S2. Error-injection algorithm",
 "S3":  "S3. Pitch-shift scaling factor",
 "S4":  "S4. Virtual-speaker profiles and global perturbations",
 "S5":  "S5. Baseline feature extraction and CNN-LSTM configuration",
 "S6":  "S6. SSL adaptation: LoRA configuration, optimization and decoding",
 "S7":  "S7. Prior correction: relation to the label-shift literature",
 "S8":  "S8. Leave-one-speaker-out fine-tuning protocol",
 "S9":  "S9. Pre-registered decision thresholds for the artifact-matched control",
 "S10": "S10. Sensitivity of the calibration floor to the correction denominator",
 "S11": "S11. Label-efficiency grid coverage and its consequences",
}
S_ORDER = ["S1","S2","S3","S4","S5","S6","S7","S8","S9","S10","S11"]
S_INTRO = {
 "S9":  "The following is the pre-registration referenced in Section 3.5 of the main"
        " text, reproduced verbatim.",
 "S10": "The following extends the sensitivity analysis reported in Section 4.3 of the"
        " main text, reproduced verbatim.",
 "S11": "The following extends the coverage note reported in Section 4.3 of the main"
        " text, reproduced verbatim.",
}
