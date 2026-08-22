# Supplementary split — diffs

Executed against `paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx`.
Backup: `paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.pre-supplementary-split.bak.docx`.
Supplementary document: `paper/Supplementary_Material_TED.docx`.

Every removed span is reproduced VERBATIM in the supplementary document;
the S-section that receives it is named in each entry.

---

### [60] span — -23 words → S1

**BEFORE**

> After computing the STFT power spectrum, it integrates energy through a bank of triangular Mel-scale filters each spanning a wide frequency band (∼50–200 Hz); this integration step averages over multiple FFT bins, smoothing narrow-band phase artifacts into the background of broadband energy. A subsequent Discrete Cosine Transform retains only the first 13 cepstral coefficients, discarding fine spectral detail that encodes artifact signatures.

**AFTER**

> The Mel filterbank and the subsequent cepstral truncation smooth narrow-band phase artifacts into broadband energy and discard the fine spectral detail that carries artifact signatures; Supplementary Material S1 gives the filterbank and cepstral parameters and the full attenuation argument.

---

### [60] span — -17 words → S1

**BEFORE**

> Self-supervised learning models (Wav2Vec2 and HuBERT), by contrast, ingest the raw waveform; their convolutional feature extractors and Transformer encoders preserve all spectrotemporal structure, including synthetic phase artifacts. Because these models minimise a contrastive or cluster-prediction loss over any discriminative pattern in the input, they are susceptible to latching onto artifact signatures—which co-occur systematically with error tokens throughout the synthetic corpus—rather than learning the tonal contour that signals genuine L2 errors.

**AFTER**

> Self-supervised models, by contrast, ingest the raw waveform and preserve all spectrotemporal structure, including synthetic phase artifacts; because their objective rewards any discriminative pattern in the input, they are susceptible to latching onto artifact signatures—which co-occur systematically with error tokens throughout the synthetic corpus—rather than the tonal contour that signals genuine L2 errors.

---

### [61] append — +28 words → —

**AFTER**

> Derivations, algorithm listings, hyperparameter tables and the pre-registered decision rules that support this section are provided in the Supplementary Material (Sections S1–S11), cited at the point of use.

---

### [79] whole — +0 words → S2

**BEFORE**

> Error budget: the number of error syllables is determined by stochastic rounding of λ × N, where N is the number of tone-bearing syllables in the utterance; this guarantees that the realized corpus-level TER converges to λ even for short utterances.

**AFTER**

> Error budget, victim selection, confusion sampling and label logging follow the algorithm given in Supplementary Material S2; substitute tones are drawn from the row-normalized off-diagonal of the LATIC confusion matrix, which is what makes the realized corpus TER (30.02%) match λ.

---

### [80] delete — -79 words → S2

**BEFORE**

> Victim selection and confusion sampling: error positions are sampled uniformly without replacement; for each selected syllable with intended tone Ti, a substitute tone Tp ≠ Ti is drawn from the corresponding row of the LATIC confusion matrix after excluding the diagonal (correct-production) entry and renormalizing. Sampling from this error-conditional distribution is what allows the realized TER (30.02%; see Experimental Setup) to match λ; sampling from the full row, whose diagonal mass is 0.92–0.94, would yield only ≈2.4% realized errors.

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [81] delete — -27 words → S2

**BEFORE**

> Label logging: the syllable’s reference tone Ti and produced tone Tp are both recorded; the binary error label is 1 if and only if Tp ≠ Ti.

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [84] whole — -11 words → S3

**BEFORE**

> Tone errors are realized through two coupled mechanisms. First, the substituted pinyin (carrying the produced tone Tp) is supplied directly to the TTS front-end, so that the synthesized syllable carries the contour of the produced tone. Second, to widen the acoustic separation between the produced and intended register and to mimic the strained pitch realizations found in L2 speech, the fundamental frequency (F0) of each error syllable is additionally scaled with the WORLD vocoder [23] by a perturbation factor δ:

**AFTER**

> Tone errors are realized through two coupled mechanisms: the substituted pinyin (carrying the produced tone Tp) is supplied directly to the TTS front-end, so that the synthesized syllable carries the contour of the produced tone; and the fundamental frequency (F0) of each error syllable is additionally scaled with the WORLD vocoder [23] by a perturbation factor δ, computed deterministically from the interval between the intended and produced tone indices.

---

### [85] delete — -16 words → S3

**BEFORE**

> The scaling factor is computed deterministically from the interval between the intended and produced tone indices:

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [86] delete — +0 words → —

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [87] delete — +0 words → S3

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [88] delete — +0 words → —

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [89] whole — -44 words → S3

**BEFORE**

> This linear factor applies an approximate 8% frequency change per unit of tone-index difference: for example, a Tone 4 → Tone 1 confusion (Δ = −3) yields δ = 0.76, a 24% downward shift. We note that this mapping treats tone indices as ordinal proxies rather than phonetic register values (Tone 1, index 1, is in fact the highest-register tone); because the substituted pinyin already determines the synthesized contour, δ acts as a register exaggeration rather than a faithful register model. Crucially, this DSP manipulation introduces specific spectral artifacts (phase incoherence) that mimic the “unnaturalness” sometimes found in strained L2 speech, but also pose a risk of overfitting.

**AFTER**

> The factor applies an approximate 8% frequency change per unit of tone-index difference and, because the substituted pinyin already determines the synthesized contour, acts as a register exaggeration rather than a faithful register model (Supplementary Material S3). Crucially, this DSP manipulation introduces specific spectral artifacts (phase incoherence) that mimic the “unnaturalness” sometimes found in strained L2 speech, but also pose a risk of overfitting.

---

### [90] span — +14 words → —

**BEFORE**

> to generate three virtual speaker profiles:

**AFTER**

> to generate three virtual speaker profiles (Virtual Male, Virtual High, and the unmodified Huayan voice; parameters in Supplementary Material S4).

---

### [91] delete — +0 words → —

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [92] delete — -8 words → S4

**BEFORE**

> Virtual Male:  shifted by  semitones; Time-stretch factor .

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [93] delete — -8 words → S4

**BEFORE**

> Virtual High:  shifted by  semitones; Time-stretch factor .

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [94] delete — -9 words → S4

**BEFORE**

> Original: the unmodified Huayan voice (0 semitones; time-stretch ×1.00).

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [95] whole — -9 words → S4

**BEFORE**

> Two further global perturbations are applied: (i) low-amplitude Gaussian noise (zero mean, amplitude drawn uniformly up to σ = 0.002) is added to every utterance to simulate recording conditions; and (ii) utterances containing injected errors receive an additional random time-stretch jitter (factor 0.85–1.00). We flag the latter explicitly: because the jitter is applied only to error-bearing utterances, it constitutes a second label-correlated synthesis cue alongside the vocoder pitch manipulation (see Limitations).

**AFTER**

> Two further global perturbations are applied: low-amplitude Gaussian noise is added to every utterance to simulate recording conditions, and utterances containing injected errors receive an additional random time-stretch jitter (parameters in Supplementary Material S4). We flag the latter explicitly: because the jitter is applied only to error-bearing utterances, it constitutes a second label-correlated synthesis cue alongside the vocoder pitch manipulation (see Limitations).

---

### [99] parts — +16 words → S5

**BEFORE**

> Feature Extraction: For each analysis frame (a 2,048-sample window, ≈93 ms, with a 512-sample hop, ≈23 ms, at a 22,050 Hz sample rate), we extract a 42-dimensional vector consisting of 13 Mel-Frequency Cepstral Coefficients (MFCCs; n_fft=2,048, hop_length=512), the Fundamental Frequency (), estimated over an 80–400 Hz search range, and their first () and second () order derivatives.

**AFTER**

> Feature extraction and pooling: for each analysis frame we extract a 42-dimensional vector of 13 MFCCs, the fundamental frequency and their first- and second-order derivatives. Each syllable is partitioned into initial, medial and final thirds and every feature is pooled within each region by mean and standard deviation, giving a 252-dimensional token vector, Z-score normalized with statistics fitted on the training split. Frame, hop, pitch-range and window parameters are in Supplementary Material S5.

---

### [100] delete — -41 words → S5

**BEFORE**

> Segmental Statistical Pooling: To resolve the variable-length frame sequence into a fixed-size token representation, we partition each syllable into three temporal regions: Initial, Medial, and Final Thirds. We compute the Mean and Standard Deviation for all 42 features within each region.

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [101] delete — -10 words → S5

**BEFORE**

> Input Dimension: This results in a dense input vector  ().

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [102] delete — -18 words → S5

**BEFORE**

> Normalization: We apply Global Z-Score normalization, fitted on the training split, to ensure zero mean and unit variance.

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [104] whole — +60 words → S5

**BEFORE**

> The architecture is a hybrid 1D CNN-LSTM designed to capture both local spectral shapes and long-range suprasegmental contexts:

**AFTER**

> The architecture is a hybrid 1D CNN-LSTM — stacked 1D convolutions for local co-articulation context, a bidirectional LSTM for the sentence intonation trajectory, and a fully connected head over the two output classes — trained with Weighted Cross-Entropy Loss whose weights are inversely proportional to training-set class frequency. That weighting counteracts the class imbalance and, as Section 3.4 discusses, sets the prior embedded in the trained detector. Layer widths, dropout, optimizer and schedule are in Supplementary Material S5.

---

### [105] delete — +0 words → —

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [106] delete — -29 words → S5

**BEFORE**

> Context Extraction (CNN): Two stacked 1D convolutional layers (64 and 128 filters, kernel size 3) scan the sequence of syllable vectors to capture local co-articulation context from neighboring tokens.

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [107] delete — -20 words → S5

**BEFORE**

> Sequence Modeling (BiLSTM): A Bidirectional LSTM (2 layers, 128 hidden units, dropout 0.3) aggregates the trajectory of the sentence intonation.

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [108] delete — -17 words → S5

**BEFORE**

> Classification Head: A fully connected layer projects the LSTM states to the output classes (Correct vs. Error).

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [109] delete — -26 words → S5

**BEFORE**

> Loss Function: We employ Weighted Cross-Entropy Loss. Weights are inversely proportional to class frequency in the training set to counteract the inherent class imbalance (Correct  Error).

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [110] delete — -11 words → S5

**BEFORE**

> Optimization: Adam optimizer (learning rate 1×10⁻⁴), batch size 16, 20 epochs.

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [115] whole — -19 words → S6

**BEFORE**

> Both SSL models require audio resampled to 16,000 Hz (vs. 22,050 Hz used for the Baseline), as their pre-trained feature extractors were trained at that sample rate. This difference in input sample rate is an inherent architectural constraint of the pre-trained checkpoints and does not affect the tone labels or evaluation protocol.

**AFTER**

> Both SSL models require audio resampled to 16,000 Hz (vs. 22,050 Hz for the Baseline), a constraint of the pre-trained feature extractors that does not affect the tone labels or the evaluation protocol.

---

### [116] whole — +22 words → S6

**BEFORE**

> Parameter-Efficient Fine-Tuning (PEFT): adapting these large pre-trained models (≈95M–317M parameters) on a small synthetic corpus risks catastrophic forgetting. We therefore utilize Low-Rank Adaptation (LoRA). For a pre-trained weight matrix W₀ ∈ ℝ^(d×k), LoRA injects trainable low-rank matrices A and B:

**AFTER**

> Parameter-Efficient Fine-Tuning (PEFT): adapting these large pre-trained models (≈95M–317M parameters) on a small synthetic corpus risks catastrophic forgetting, so we use Low-Rank Adaptation (LoRA), which freezes the pre-trained weights and injects trainable low-rank matrices into the attention projections (rank 32 for Wav2Vec2-XLSR-53 and 8 for HuBERT-base, α = 2r). The update rule and the full adapter configuration are in Supplementary Material S6.

---

### [117] delete — +0 words → —

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [118] delete — +0 words → S6

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [119] delete — +0 words → —

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [120] delete — -14 words → S6

**BEFORE**

> Rank (r): 32 for Wav2Vec2-XLSR-53 and 8 for HuBERT-base, scaled to each model’s capacity.

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [121] delete — -18 words → S6

**BEFORE**

> Alpha (α): 64 for Wav2Vec2-XLSR-53 and 16 for HuBERT-base (α = 2r in both cases); LoRA dropout 0.1.

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [122] delete — -18 words → S6

**BEFORE**

> Target Modules: Adapters are applied to the query, key, value, and output projections of the Transformer attention blocks.

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [123] delete — +0 words → —

*(paragraph removed; text and any equation moved verbatim to the supplementary)*

---

### [124] whole — -25 words → S6

**BEFORE**

> Adaptation Scope: Adaptation is confined to the injected LoRA adapters and the task-specific output head; all pre-trained encoder weights remain frozen. An earlier configuration additionally marked the last two Transformer encoder layers as trainable, but this had no effect — the parameter-efficient wrapper re-freezes every parameter outside the adapter modules when the model is prepared, so those layers were never updated. All results reported here are therefore those of a strictly parameter-efficient adaptation, and the Wav2Vec2/HuBERT comparison is not confounded by differing amounts of unfrozen encoder capacity.

**AFTER**

> Adaptation Scope: adaptation is confined to the injected LoRA adapters and the task-specific output head; all pre-trained encoder weights remain frozen, so the Wav2Vec2/HuBERT comparison is not confounded by differing amounts of unfrozen encoder capacity. Supplementary Material S6 records an earlier configuration in which two encoder layers were marked trainable but were silently re-frozen by the parameter-efficient wrapper and therefore never updated.

---

### [125] whole — -22 words → S6

**BEFORE**

> Optimization: Wav2Vec2-XLSR-53 is fine-tuned with the CTC (Connectionist Temporal Classification) loss and the AdamW optimizer (learning rate 1×10⁻⁴, batch size 16, 10 epochs). HuBERT-base uses a different objective: a linear binary classification head (768→2) is appended directly to the encoder output, and the model is trained with Weighted Cross-Entropy Loss (class weights 1.0 / 2.33, mirroring the CNN-LSTM Baseline) at a learning rate of 2×10⁻⁵ for 15 epochs. This design aligns the training objective of HuBERT with that of the Baseline, isolating raw-waveform SSL representations as the sole independent variable in the comparison.

**AFTER**

> Optimization: Wav2Vec2-XLSR-53 is fine-tuned with the CTC (Connectionist Temporal Classification) loss; HuBERT-base receives a linear binary classification head (768→2) on the encoder output and is trained with Weighted Cross-Entropy Loss (class weights 1.0 / 2.33, mirroring the CNN-LSTM Baseline). This aligns HuBERT’s training objective with that of the Baseline, isolating raw-waveform SSL representations as the sole independent variable; optimizers, learning rates, batch sizes and epoch counts are in Supplementary Material S6.

---

### [126] whole — -15 words → S6

**BEFORE**

> For Wav2Vec2, tone sequences are decoded from CTC logits using greedy decoding: at each encoder frame the token with the highest logit (argmax) is selected; consecutive duplicate tokens are collapsed; blank tokens are removed. The decoded tone sequence is aligned positionally with the reference sequence, and a token is scored as an error if the decoded tone differs from the reference tone.

**AFTER**

> For Wav2Vec2, tone sequences are decoded from the CTC logits by greedy argmax, with consecutive duplicates collapsed and blank tokens removed; the decoded sequence is aligned positionally with the reference and a token is scored as an error when the decoded tone differs from the reference tone.

---

### [127] whole — -10 words → S6

**BEFORE**

> For HuBERT, tone error predictions are obtained via uniform temporal segmentation: the encoder’s frame sequence is partitioned into N equal segments (N = number of tone-bearing syllables in the utterance) and each segment is mean-pooled into a single syllable representation. This yields exactly one binary prediction per syllable with 100% token coverage, eliminating the CTC blank-collapse issue that afflicted the prior 5-class formulation.

**AFTER**

> For HuBERT, the encoder’s frame sequence is partitioned into N equal segments (N = number of tone-bearing syllables in the utterance) and each segment is mean-pooled into a syllable representation, giving exactly one binary prediction per syllable with 100% token coverage and eliminating the CTC blank-collapse issue that afflicted the prior 5-class formulation.

---

### [132] span — -18 words → S7

**BEFORE**

> A second assumption of [37] is that the classifier’s posteriors are already calibrated, which modern neural networks generally are not [39]. Alexandari et al. [44] show that pairing maximum-likelihood label-shift estimation with bias-corrected calibration repairs precisely this defect and is hard to beat across datasets and shift magnitudes. We do not apply that remedy here; Section 4.3 reports an oracle threshold that bounds what it could have delivered.

**AFTER**

> Its further assumption that the posteriors are already calibrated does not hold for modern neural networks [39]; we do not apply the maximum-likelihood remedy that repairs this, and Section 4.3 reports an oracle threshold that bounds what it could have delivered. Supplementary Material S7 states the relation to that literature.

---

### [132] span — -25 words → S7

**BEFORE**

> In current terminology the training-to-deployment change is a label shift, in which the class marginal p(y) changes while the class-conditional p(x|y) is assumed stable [38].

---

### [133] whole — -28 words → S8

**BEFORE**

> Label-efficiency protocol. Because LATIC contains only four speakers (per-speaker TERs 2.86%, 3.54%, 5.14%, and 18.96% — a sevenfold range dominated by a single outlier, speaker 0011), we adopt a leave-one-speaker-out (LOSO) design: one speaker is held out entirely for testing and the remaining three form a fine-tuning pool from which n utterances are drawn (n ∈ {50, 100, 200, 400, 800}); 15% of each draw is reserved for early-stopping validation, yielding realized training sizes of 42–680 utterances. Three conditions are compared for both the CNN-LSTM Baseline and LoRA-HuBERT-Binary: (i) synthetic-only, the Phase III checkpoint evaluated zero-shot; (ii) synthetic→real, the same checkpoint fine-tuned on the n real utterances; and (iii) real-only, an identically configured model trained on the same n utterances without synthetic pretraining (random initialization for the CNN-LSTM; fresh LoRA adapters on the general pre-trained HuBERT). Class weights are recomputed from the fine-tuning labels, model selection uses validation Macro-F1 under both paradigms, and the feature scaler is refit on the fine-tuning data in conditions (ii) and (iii). Wav2Vec2-CTC is excluded from fine-tuning; only a single completed training run is available for it (see the Limitations). This design isolates the marginal value of synthetic pretraining at every real-annotation budget.

**AFTER**

> Label-efficiency protocol. Because LATIC contains only four speakers (per-speaker TERs 2.86%, 3.54%, 5.14%, and 18.96% — a sevenfold range dominated by a single outlier, speaker 0011), we adopt a leave-one-speaker-out (LOSO) design: one speaker is held out entirely for testing and the remaining three form a fine-tuning pool from which n utterances are drawn (n ∈ {50, 100, 200, 400, 800}; 15% of each draw is reserved for early-stopping validation, yielding realized training sizes of 42–680 utterances). Three conditions are compared for both the CNN-LSTM Baseline and LoRA-HuBERT-Binary: (i) synthetic-only, the Phase III checkpoint evaluated zero-shot; (ii) synthetic→real, the same checkpoint fine-tuned on the n real utterances; and (iii) real-only, an identically configured model trained on the same utterances without synthetic pretraining. Class weighting, model selection and scaler refitting follow the same rules in every condition (Supplementary Material S8). Wav2Vec2-CTC is excluded from fine-tuning; only a single completed training run is available for it (see the Limitations). The design isolates the marginal value of synthetic pretraining at every real-annotation budget.

---

### [137] whole — -38 words → S9

**BEFORE**

> Decision thresholds were pre-registered before any control code was written: a mean false-positive-rate increase of at least 20 percentage points counts as ELEVATED, a change within ±5 points as FLAT, and anything between the two as EQUIVOCAL. The 20-point bar operationalizes a demonstrated shortcut: if the synthesis signature were a primary decision cue, imposing it on tone-correct tokens should shift the false-positive rate by a magnitude comparable to the detectors’ hit rates on genuine errors, whereas the ±5-point band absorbs sampling and threshold variation; the wide intermediate zone is deliberate, so that only unambiguous outcomes receive a definite label. The weakest verdict across the three detectors is the headline for each variant, and results may not be pooled across detectors to cross a threshold. The primary outcome is the false-positive rate on the 17,470 tone-correct tokens of the synthetic test set.

**AFTER**

> Decision thresholds were pre-registered before any control code was written: a mean false-positive-rate increase of at least 20 percentage points counts as ELEVATED, a change within ±5 points as FLAT, and anything between the two as EQUIVOCAL. The weakest verdict across the three detectors is the headline for each variant, and results may not be pooled across detectors to cross a threshold. The primary outcome is the false-positive rate on the 17,470 tone-correct tokens of the synthetic test set. The pre-registration is reproduced in full in Supplementary Material S9, which gives the rationale for each boundary and for the deliberately wide intermediate zone.

---

### [182] span — -15 words → S10

**BEFORE**

> In three of the eight fold–model cells the corrected error-class F1 is then exactly zero: HuBERT-Binary reduces to the all-negative predictor on speakers 0012 and 0013, and the eleven tokens the Baseline still flags on 0012 are all false positives.

**AFTER**

> In three of the eight fold–model cells the corrected error-class F1 is then exactly zero. Supplementary Material S10 reports that sensitivity analysis cell by cell.

---

### [182] span — -28 words → S10

**BEFORE**

> Fold 0011 is not an exception to this but a demonstration of the estimator’s structure: for that high-error speaker (TER 19.0%) the pool-estimated prior (3.8%) underestimates the true prior and the correction hurts (0.483→0.453). As noted in Section 3.4 this is systematic, not incidental — leave-one-out pooling necessarily estimates the lowest prior for the speaker whose true prior is highest, so a four-speaker pool cannot serve the fold that most needs correcting.

**AFTER**

> Fold 0011 is not an exception to this but a demonstration of the estimator’s structure: for that high-error speaker (TER 19.0%) the pool-estimated prior (3.8%) underestimates the true prior and the correction hurts (0.483→0.453). As noted in Section 3.4 this is systematic, not incidental.

---

### [185] span — -5 words → —

**BEFORE**

> The central hypothesis — that synthetic pretraining provides a useful initialization once real data arrives — is not supported: on aggregate the real-only (scratch) condition matches or exceeds the synthetic→real condition at nearly every budget for both architectures (fold-matched win/loss counts are given in the coverage note below).

**AFTER**

> The central hypothesis — that synthetic pretraining provides a useful initialization once real data arrives — is not supported: real-only (scratch) training matches or exceeds the synthetic→real condition at nearly every budget for both architectures (fold-matched win/loss counts in the coverage note below).

---

### [185] span — -1 words → —

**BEFORE**

> The two arms are not like-for-like at this budget and their standard deviations are not directly comparable (see the coverage note below), so we compare conditions only within an architecture.

**AFTER**

> The two arms are not like-for-like at this budget and their standard deviations are not comparable (see the coverage note below), so conditions are compared only within an architecture.

---

### [185] span — +0 words → —

**BEFORE**

> For HuBERT the same summary would be an artefact of averaging: the per-fold effects are +0.112, −0.035, −0.010 and +0.027, a reversal of sign across speakers whose speaker-level interval, [−0.079, +0.126], is wider than the entire raw-to-oracle recovery reported above.

**AFTER**

> For HuBERT the same summary would be an artefact of averaging: the per-fold effects are +0.112, −0.035, −0.010 and +0.027, a reversal of sign across speakers whose speaker-level interval, [−0.079, +0.126], is wider than the entire raw-to-oracle recovery reported above.

---

### [185] span — +0 words → —

**BEFORE**

> Whether substantially more real data would clear the majority-class null, or whether the ceiling is intrinsic to the corpus and the binary token-level task formulation, cannot be determined from these curves, which are nearly flat from n = 340 to n = 680.

**AFTER**

> Whether more real data would clear the majority-class null, or whether the ceiling is intrinsic to the corpus and to the binary token-level task formulation, cannot be determined from these curves, which are nearly flat from n = 340 to n = 680.

---

### [189] whole — -135 words → S11

**BEFORE**

> Coverage note. The Baseline grid is complete (4 folds × 3 seeds per cell, 12 runs). The HuBERT grid covers all four folds at every budget (folds 0010 and 0011 with 3 seeds, folds 0012 and 0013 with seed 42: 8 runs per cell at n ≤ 340, 6 at n = 680); the zero-shot row covers all four folds. At the level of fold- and seed-matched run pairs, real-only training wins 32 of 60 baseline pairs and 22 of 38 HuBERT pairs; neither departs from parity under a two-sided exact binomial sign test (p = 0.699 and p = 0.418 respectively). These pairs are not independent trials — the same held-out speaker recurs across five nested budgets and up to three seeds — so the sign test is reported as a conservative descriptive check rather than as evidence of equivalence, and the speaker-level intervals given in Section 4.3 are the quantity that bounds the effect. Read that way the two arms separate. For the Baseline the per-fold win rates are balanced (9/15, 8/15, 4/15, 11/15) and the speaker-level interval is tight. For HuBERT the aggregate 22 of 38 is a cancellation rather than a null: folds 0010 and 0013 favour real-only training in 20 of 20 pairs, while the error-dense fold 0011 favours synthetic pretraining in 12 of 13 (0.561 vs. 0.497 at n = 680), so two unanimous effects of opposite sign average to an apparent parity that describes neither. This pattern hints that pretraining may retain value precisely where real errors are abundant enough to overwrite artifact-driven features — a hypothesis four speakers cannot confirm, and one no leave-one-speaker-out sensitivity analysis on this corpus could settle. Two consequences of the unequal grids should be borne in mind. First, because folds 0012 and 0013 contribute a single seed throughout, and fold 0011 also contributes a single seed at n = 680, the HuBERT cell means are weighted roughly three times more heavily toward folds 0010 and 0011 than the balanced Baseline means are toward any fold. Second, the standard deviations reported for the two architectures are computed over different numbers of runs (12 per cell for the Baseline, 8 or 6 for HuBERT) and mix seed variance with speaker variance in different proportions; they should not be compared across architectures, and no cross-architecture difference in magnitude should be read off Table 4. The within-architecture comparison of scratch against fine-tuning is unaffected, since it is computed over fold- and seed-matched pairs in which the imbalance cancels.

**AFTER**

> Coverage note. The Baseline grid is complete (4 folds × 3 seeds per cell, 12 runs); the HuBERT grid covers all four folds at every budget but with fewer seeds on folds 0012 and 0013 (8 runs per cell at n ≤ 340, 6 at n = 680); the zero-shot row covers all four folds. Over fold- and seed-matched run pairs, real-only training wins 32 of 60 baseline pairs and 22 of 38 HuBERT pairs; neither departs from parity under a two-sided exact binomial sign test (p = 0.699 and p = 0.418). These pairs are not independent trials — the same held-out speaker recurs across five nested budgets and up to three seeds — so the sign test is a conservative descriptive check, not evidence of equivalence, and the speaker-level intervals given above are what bounds the effect. Read that way the arms separate: the Baseline win rates are balanced across folds, whereas HuBERT’s aggregate 22 of 38 is a cancellation rather than a null — two folds favour real-only training unanimously and the error-dense fold 0011 favours synthetic pretraining almost unanimously, so two opposite-signed effects average to a parity that describes neither. The unequal grids have two consequences: the HuBERT cell means are weighted more heavily toward folds 0010 and 0011, and the two architectures’ standard deviations are computed over different numbers of runs and mix seed with speaker variance differently. They must not be compared across architectures and no cross-architecture difference in magnitude should be read off Table 4; the within-architecture comparison is unaffected, being computed over matched pairs in which the imbalance cancels. Supplementary Material S11 gives the per-fold win rates, the unanimity counts and the weighting arithmetic.

---

**Net paragraph-text delta: -717 words.**

---

## Scoped vs achieved — the projection did not hold

The scope approved on 2026-08-22 projected **−1,741 words**, landing the body at 12,474
(1.36× the 9,185-word benchmark). Executed under the binding constraint — *nothing
load-bearing moves* — it yields **−717**, landing at **13,498 (1.47×)**.

| block | scoped | achieved | gap |
|---|---:|---:|---:|
| [60] MFCC attenuation | -150 | -40 | +110 |
| [61] M4 supplementary pointer (new text) | +0 | +28 | +28 |
| [79-81] error-injection bullets | -127 | -106 | +21 |
| [84,85,89] pitch-shift scaling (+ equation) | -159 | -71 | +88 |
| [90-95] virtual speakers + perturbations | -71 | -20 | +51 |
| [99-102] baseline feature extraction | -101 | -53 | +48 |
| [104-110] CNN-LSTM configuration | -73 | -43 | +30 |
| [115,116,120-123] resampling, PEFT, LoRA (+ equation) | -82 | -47 | +35 |
| [124,125] adaptation scope + optimisation | -140 | -47 | +93 |
| [126,127] CTC decode + segmentation | -60 | -25 | +35 |
| [132] prior-correction digression | -100 | -43 | +57 |
| [133] LOSO protocol | -40 | -28 | +12 |
| [137] pre-registration → pointer | -81 | -38 | +43 |
| [182] π=0.50 sensitivity → pointer | -150 | -43 | +107 |
| [185] tightening | -80 | -6 | +74 |
| [189] coverage note → pointer | -327 | -135 | +192 |
| **total** | **-1741** | **-717** | **+1024** |

**Why every block under-delivered.** The scope's `keep` column was set by estimating how
much of each block was *detail*. Executed sentence by sentence, the irreducible remainder
is larger in every case, and it is the same three kinds of content each time:

1. **A claim needs its antecedent.** [60] cannot cut to 250 words: the LP-mandated
   sentences that must stay (`[10, 43]` machine-detectable cues, the vocoded-vs-synthesized
   distinction, the "mechanistic hypothesis rather than a finding" hedge, the Hilmes `[42]`
   passage that cuts both ways) are 248 words on their own, and the hypothesis sentence
   needs the handcrafted-bottleneck-vs-raw-waveform antecedent to be readable at all.
2. **Method identity is not detail.** The inverse-frequency class weighting ([104]), the
   1.0/2.33 weights and the objective alignment ([125]), the 100% token coverage ([127]),
   the frozen-encoder statement ([124]) and the 252-dimensional token vector ([99]) are all
   load-bearing elsewhere in the paper — three of them for the effective-prior finding.
3. **A disclosure survives relocation only as a statement, not as a pointer.** [189] scoped
   at keep-90 would have left the sign test without its non-independence caveat and the
   HuBERT cancellation without its evidence; [182] scoped at −150 would have moved the
   π=0.50 excess figures themselves, not just their per-cell breakdown. Both were kept in
   the body in full and only their elaboration moved.

**What closing the remaining 1,024 words would require** — each of these was ruled out by
the 2026-08-22 decision, and none is taken here: cutting §5 Discussion (concessions),
§4.1 (results), §2 (positioning), or moving the disclosure statements themselves.
