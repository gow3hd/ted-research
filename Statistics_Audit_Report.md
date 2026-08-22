# Statistics and Experimental-Design Audit — `Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx`

> **REMEDIATION APPLIED 2026-08-18.** Findings 1, 2, 4 and 5 are **CLOSED in the manuscript**
> (17 edits across the abstract, §1.4 contributions 3 and 6, §3.4, §4.1, §4.3 twice, the coverage
> note, §5 and the Conclusion; backup `paper/..._v4.4.pre-stats-audit.bak.docx`). The 6-check
> integrity gate was re-run afterwards and **PASSES**; all 18 newly printed numbers were verified
> against the artifacts.
>
> **FINDING 3 IS NOW CLOSED (2026-08-19).** `tools/measure_effective_prior.ps1` was run to
> completion on Windows/CUDA, **both arms**. Train TER **0.3000**; π_eff **0.5000** (CNN-LSTM) /
> **0.4997** (HuBERT); the applied odds denominator 0.4286 against a correct 1.0000, i.e. the
> **2.333× over-correction is confirmed**. At the correct prior the correction is *stronger*:
> error recall falls **0.0188 → 0.0020** (Baseline) and **0.0268 → 0.0071** (HuBERT), macro-F1
> **0.4860 → 0.4808** / **0.4868 → 0.4815** — an advantage over the majority-class null of
> **+0.001 / +0.002**. `raw` was identical in both columns, as required. The canonical π = 0.30
> artifacts were restored and re-verified. **No conclusion in the paper moves; the negative result
> is strengthened.** The remaining question is presentational only — re-baseline §4.3 on π = 0.50
> or keep π = 0.30 and disclose — was resolved the same day as **A+ (disclose + sensitivity check)**
> and is **applied**: §3.4's misdescription of [37] is corrected and §4.3 carries the sensitivity
> passage. Gate re-run PASS. **The statistics audit is closed.**
>
> Findings 6–10 are accepted as precision/wording items and are
> **not** remediated; 6, 8, 9 and 10 remain open by choice, 7 was partly absorbed into §4.3.

**Date:** 2026-08-18
**Scope:** Whether the evidence was **correctly obtained** — i.e. whether the inferential
procedures are valid for the design and dependence structure that actually produced the numbers.
This is deliberately *not* a claims-vs-evidence gate; prior passes covered that and it passed.
A statistic can be computed correctly, reported honestly, and still be the wrong statistic.

**Method.** Two independent tracks, then triage.
1. **Local execution** against the results artifacts, metadata and training code
   (`~/ted-cpu`, WSL — diagnostic only, never canonical; all quantities below are integer
   arithmetic or arithmetic on saved prediction dumps, hence device-independent).
2. **Cross-model critique** on the ARS DeepSeek route (`deepseek-v4-pro`, `api`, **UNGROUNDED**),
   two calls, same payload and redaction as Stage 3 (13,478 words; 4 paragraphs redacted —
   authors / affiliation / corresponding+email / CRediT; leak checks clean: 0 hits for the
   surname, `@`, or the affiliation string). Per ARS protocol the route returns **adversarial
   hypotheses, never standalone evidence**; every row below was triaged against the artifacts
   before being credited, and two were materially downgraded on measurement.

**Nothing in the repository or the manuscript was edited.**

---

## Evidence labels used

| Label | Meaning |
|---|---|
| `VERIFIED-BY-EXECUTION` | A script was run, or a file/code path was read, and produced the stated value |
| `INFERRED-FROM-COMPARISON` | Two records or a design property disagree; no execution settles it |
| `CROSS-MODEL-HYPOTHESIS` | Raised by the ungrounded route and **not** independently settled here |

All ten findings below landed as `VERIFIED-BY-EXECUTION`. Nothing in this report rests on
`INFERRED-FROM-COMPARISON` or on an unsettled cross-model claim; the two labels are defined
because the triage table uses them, and because their absence from the findings is itself
informative. One quantity — the *magnitude* of Finding 3's effect on Macro-F1 — could not be
settled under WSL and carried an explicit `NOT VERIFIED` marker at the time of writing; it was
measured on Windows/CUDA on 2026-08-19 and is now `VERIFIED-BY-EXECUTION` like the rest.

---

## Headline

The paper's **inferential machinery is mostly sound and, in two places, more conservative than it
needed to be**. Its central negative conclusions survive every correction applied here — several
are *strengthened* by them. But three defects are real and two of them touch headline claims:

- **The prior-correction "recovery" is degenerate.** The recovery of Macro-F1 from 0.413 → 0.486
  is achieved by the corrected detector very nearly ceasing to flag errors at all (error recall
  collapses to 0.006–0.067). This bears directly on the abstract, contribution 3, and the
  Conclusion. **The cross-model route did not find this; it required the per-fold artifacts.**
- **The label-efficiency null is a cancellation artefact in the HuBERT arm only.** The Baseline
  arm's parity claim is statistically well supported; the HuBERT arm's is not.
- **The Saerens correction divides by the wrong training prior** (0.30 vs an effective ≈0.50
  induced by inverse-frequency class weighting).

**McNemar's clustering violation is real but immaterial** — the most-cited concern going in, and
measurement shrank it from "possibly fatal" to "revise the p-values."

---

## FINDING 1 — Prior correction "recovers" Macro-F1 by nearly ceasing to detect errors

**Severity: SERIOUS — changes a CONCLUSION as worded (abstract, contribution 3, Conclusion).**
**Label: `VERIFIED-BY-EXECUTION`.**

### Primary evidence
Computed from the 8 files in `synthetic_dataset/results/efficiency/calibration/`
(`calibration_{baseline,hubert}_spk00{10,11,12,13}.json`), read directly:

| model | fold | raw Macro-F1 | prior-corr Macro-F1 | **raw error RECALL** | **prior-corr error RECALL** |
|---|---|---|---|---|---|
| baseline | 0010 | 0.3958 | 0.4957 | 0.478 | **0.030** |
| baseline | 0011 | 0.4834 | 0.4533 | 0.499 | **0.006** |
| baseline | 0012 | 0.3923 | 0.4951 | 0.506 | **0.014** |
| baseline | 0013 | 0.3810 | 0.4998 | 0.514 | **0.025** |
| hubert | 0010 | 0.4060 | 0.4872 | 0.502 | **0.067** |
| hubert | 0011 | 0.4983 | 0.4719 | 0.477 | **0.029** |
| hubert | 0012 | 0.4378 | 0.4888 | 0.336 | **0.002** |
| hubert | 0013 | 0.4013 | 0.4992 | 0.370 | **0.008** |

Baseline `prior_corrected.error_f1` on fold 0011 is **0.0123**. Fold means reproduce the
manuscript exactly (raw 0.4131/0.4359 → corrected 0.4860/0.4868 → oracle 0.5048/0.5112).

Against the correct **per-fold** majority-class null `(1−π)/(2−π)` evaluated at each fold's own
`pi_test` (mean **0.4795**):

- baseline prior-corrected **+0.0064** over the null (paired t, n=4, p=0.004)
- hubert prior-corrected **+0.0072** over the null (paired t, n=4, p=0.317)

### Why this is a defect in how the evidence was obtained
Macro-F1 is prevalence- and threshold-dependent. Shifting the threshold far enough toward the
majority class raises Macro-F1 *mechanically* by lifting the majority-class F1, while the
minority-class F1 collapses. That is precisely what the artifacts show. The manuscript's
statements —

> "Held-out-speaker prior correction recovers Macro-F1 to about 0.49" (Abstract)
> "recovers 68% (LoRA-HuBERT-Binary) to 79% (Baseline) of the gap" (Conclusion)

— are arithmetically true and substantively misleading for a **detection** paper: the object that
"recovers" is a detector that has stopped detecting. §4.3 does concede the *level* ("both models
sit at, or barely above, the majority-class null") but never reports that error recall falls by
roughly an order of magnitude, so the reader cannot see that the level and the mechanism are the
same fact. The "% of gap recovered" statistic inherits the problem: it is a ratio of movements in
a metric that is not a proper scoring rule, between two endpoints that both sit at the null.

### Falsifier
Error-class recall or F1 after prior correction being materially non-trivial — say error recall
> 0.25 or error F1 > 0.20 on any fold. Any single such fold would show the recovery is not
degenerate. **On all 8 fold×model cells the maximum corrected error recall is 0.0673 and the
maximum corrected error F1 is 0.0536** (per-cell corrected error F1: baseline 0.0289 / 0.0123 /
0.0223 / 0.0264; hubert 0.0383 / 0.0536 / 0.0045 / 0.0145). Alternatively: a demonstration that Macro-F1 at the
corrected threshold exceeds the *per-fold* null by a margin that a proper scoring rule (Brier,
log-loss) or a threshold-free measure (AUC/AP) also endorses.

### Remedy
Re-analysis is not required — the numbers exist. Report corrected error-class recall/F1 alongside
Macro-F1 in §4.3 and the calibration table, and restate the claim as: *prior correction restores
Macro-F1 to the majority-class null by suppressing flagging, not by recovering discrimination.*
That reading is **more supportive of the paper's own thesis** than the current wording.

---

## FINDING 2 — The label-efficiency null is a cancellation artefact in the HuBERT arm (and only there)

**Severity: SERIOUS — changes a CONCLUSION for the HuBERT arm; the Baseline arm is clean.**
**Label: `VERIFIED-BY-EXECUTION`.**

### Primary evidence
Recomputed from all 124 baseline and 80 HuBERT LOSO JSONs under
`synthetic_dataset/results/efficiency/{baseline,hubert}/`. Both published sign tests reproduce
exactly: **32/60, p = 0.6989** and **22/38, p = 0.4177** (`scipy.stats.binomtest`, two-sided, 0 ties).

Per-fold decomposition of those same pairs (`scratch` wins / pairs) and per-fold mean
(scratch − finetune) Macro-F1:

| fold | Baseline wins | Baseline mean diff | HuBERT wins | HuBERT mean diff |
|---|---|---|---|---|
| 0010 | 9/15 | +0.0048 | **15/15** | **+0.1124** |
| 0011 | 8/15 | +0.0106 | **1/13** | **−0.0346** |
| 0012 | 4/15 | −0.0060 | 1/5 | −0.0099 |
| 0013 | 11/15 | +0.0176 | **5/5** | +0.0267 |

Taking the **speaker** as the independent unit (n = 4 folds), 95% t-intervals on the paired
difference:

| arm | mean | 95% CI | width |
|---|---|---|---|
| Baseline | +0.0067 | **[−0.0092, +0.0227]** | 0.032 |
| HuBERT | +0.0236 | **[−0.0786, +0.1259]** | **0.205** |

### Why this is a defect in how the evidence was obtained
Two distinct problems, and they do not apply equally:

1. **Sign reversal.** The HuBERT arm is not a null. It is a **+0.112 Macro-F1 effect on fold 0010
   and a −0.035 effect on fold 0011**, unanimous in both directions (20/20 one way across
   0010+0013, 2/18 the other way across 0011+0012). Averaging over a qualitative interaction of
   that magnitude does not estimate a treatment effect; the aggregate 22/38 is the *cancellation*
   of two opposite unanimous effects. §4.3 reports the interaction honestly, but then reports the
   aggregate p as "precisely the point," and the abstract carries the aggregate reading forward.
   The Baseline arm shows **no such reversal** (per-fold means +0.005, +0.011, −0.006, +0.018).
2. **Power / effective n.** The 60 and 38 "pairs" are not independent Bernoulli trials: the same
   held-out speaker recurs across 5 nested budgets drawn from the same pool and across seeds. At
   the honest unit the HuBERT CI spans **0.205 Macro-F1** — wider than the paper's *entire*
   raw→oracle recovery (~0.09) and wider than the distance from the null to any result in the
   paper. The data are consistent with synthetic pretraining helping HuBERT by 0.079 or hurting
   it by 0.126. That is not parity; it is no information. The Baseline CI (±0.016) genuinely does
   support the parity claim.

**There is no leave-0011-out sensitivity analysis anywhere in the manuscript** (0 hits for
"sensitivity analysis", "leave-0011", "excluding 0011", "without 0011"), even though fold 0011
supplies 13 of the 38 HuBERT pairs and carries the sole positive effect.

### Falsifier
Completing the HuBERT grid to 4 folds × 3 seeds × 5 budgets (12 runs/cell, 60 pairs) and finding
(a) the per-fold sign reversal disappears, or (b) the speaker-level CI narrows to exclude effects
of practical size. Either would restore the aggregate reading. Equally: HuBERT LOSO JSONs for
spk0011/0012/0013 at seeds 123/456 existing outside `results/efficiency/hubert/`.

### Remedy
Wording plus a re-analysis that costs no GPU time: report the speaker-level CI instead of (or
beside) the sign-test p; state the HuBERT interaction as the primary result of that arm rather
than a footnote to a null; restrict the abstract's "no measurable advantage" to the Baseline arm,
or qualify it as speaker-heterogeneous. Completing the HuBERT grid (12 fine-tuning runs) is the
full fix.

---

## FINDING 3 — The Saerens correction divides by 0.30, but class-weighted training embeds an effective prior of ≈0.50

**Severity: SERIOUS for the calibration-floor magnitudes; direction of the error *favours* the paper's conclusion.**
**Label: `VERIFIED-BY-EXECUTION` — misspecification *and* magnitude. CLOSED 2026-08-19 (Windows/CUDA, both arms).**

### Primary evidence
- `code/Step_4/03_calibrate_floor.py:44` — `PI_SYNTH = 0.30   # synthetic training error prior (TER lambda)`
- `code/Step_4/03_calibrate_floor.py:135-136` —
  `se = p_err * (pi_pool / PI_SYNTH)` ; `sc = (1 - p_err) * ((1 - pi_pool) / (1 - PI_SYNTH))`
- `"pi_synth": 0.3` present in all 8 calibration artifacts.
- `code/Step_2/01_train_baseline_model.py:157-158` — `weight_0 = total_syllables / (2 * (total_syllables - total_errors))`, `weight_1 = total_syllables / (2 * total_errors)` — i.e. **exact inverse-frequency balancing**; applied at line 347 via `nn.CrossEntropyLoss(weight=weights, ...)`.
- `code/Step_2/03_train_hubert.py:97` — `CORRECT_WEIGHT = 1.0`, `ERROR_WEIGHT = 2.33   # ≈ 0.70 / 0.30`, applied at line 214.

### The derivation
Under weighted cross-entropy the Bayes-optimal output satisfies `q(y|x) ∝ w_y · p(y|x)`. With
inverse-frequency weights the effective prior embedded in the converged posterior is

    π_eff = w_e·π / (w_e·π + w_c·(1−π))

Baseline: `w_e = 1/(2·0.3002) = 1.666`, `w_c = 1/(2·0.6998) = 0.714` → **π_eff = 0.5000**.
HuBERT: `w_e = 2.33`, `w_c = 1.0`, π = 0.3002 → **π_eff = 0.4999**.

Inverse-frequency weighting sets π_eff = 0.5 *by construction*. The correction should therefore
divide by prior odds `0.50/0.50 = 1.0`, but divides by `0.30/0.70 = 0.4286`. **The applied odds
multiplier is too large by a factor of 2.333**, so the correction *under-shrinks* the error
posterior relative to a correctly specified Saerens adjustment.

### Direction, and why it matters less than it looks
A correctly specified correction would shrink error probabilities **further**, pushing the
corrected detector even closer to the trivial all-correct classifier. So this defect makes the
reported calibration floor *too flattering*, and fixing it **strengthens** the paper's central
negative claim while further undermining the "recovers 68–79% of the gap" framing (Finding 1).

The manuscript's existing concession — that it does not address the overconfidence of modern
networks (citing Guo et al., ref [39]) — **does not cover this**. Temperature scaling corrects
sharpness; it does not correct a wrong assumed base rate in the correction formula. The two are
independent exposures. This was independently derived by the cross-model route from the
manuscript's stated weights, and confirmed here against the code.

### MEASURED 2026-08-19 — Windows/CUDA, both arms, `VERIFIED-BY-EXECUTION`

`tools/measure_effective_prior.ps1` was run to completion on the Windows venv. The finding is
**confirmed on both arms**.

**STEP 1 (analytic half, re-confirmed on the train split):**

| quantity | value |
|---|---|
| train TER | **0.3000** |
| π_eff, CNN-LSTM (inverse-frequency weights) | **0.5000** |
| π_eff, HuBERT (1.0 / 2.33) | **0.4997** |
| odds denominator applied by `03_calibrate_floor.py` | 0.4286 |
| odds denominator implied by π_eff | **1.0000** |
| **over-correction factor** | **2.333** |

**STEP 2–3 (empirical sweep — the fold means, π = 0.30 as published vs π = 0.50 corrected):**

| arm | stage | macro-F1 | error-F1 | error recall |
|---|---|---|---|---|
| Baseline | prior-corrected, π = 0.30 (published) | 0.4860 | 0.0225 | 0.0188 |
| Baseline | prior-corrected, π = 0.50 (correct) | **0.4808** | **0.0037** | **0.0020** |
| HuBERT | prior-corrected, π = 0.30 (published) | 0.4868 | 0.0277 | 0.0268 |
| HuBERT | prior-corrected, π = 0.50 (correct) | **0.4815** | **0.0085** | **0.0071** |

`raw` was **identical in both columns**, as the design requires — it does not depend on `PI_SYNTH`,
so the constant is the only thing that changed. The canonical π = 0.30 artifacts were restored from
the backup afterwards and re-verified against `techContext.md` (all six fold means reproduce exactly).

**What the correction actually buys, against the mean per-fold null 0.479548** (values from
`tools/finding3_pi050_measurement.json`, full precision, not pre-rounded):

| arm | π = 0.30 (published) | π = 0.50 (correct) | oracle |
|---|---|---|---|
| Baseline | +0.006449 | **+0.001246** | +0.025262 |
| HuBERT | +0.007250 | **+0.001985** | +0.031605 |

**Three of the eight fold×model cells reach error-class F1 of exactly 0.0 at π = 0.50**, which is a
sharper illustration than any fold mean:

| cell | error-F1 | error-recall | what it is |
|---|---|---|---|
| hubert / spk0012 | 0.0000 | 0.0000 | **exactly the all-negative predictor** — accuracy and macro-F1 equal (1−π) and (1−π)/(2−π) to 1e-9 |
| hubert / spk0013 | 0.0000 | 0.0000 | **exactly the all-negative predictor**, same test |
| baseline / spk0012 | 0.0000 | 0.0000 | flags **11 of 8,458** tokens, **all false positives** (TP = 0) |

The distinction matters and was checked rather than assumed: two cells flag *nothing*, the third
flags a little and hits *nothing*. "Flags nothing whatsoever" is true of the two HuBERT cells only.

So the direction predicted in *Direction, and why it matters less than it looks* holds, and the
magnitude is larger than "less than it looks" suggested: at the correctly specified prior, error
recall falls to **0.2%** and **0.7%** — the detector recovers essentially none of the real errors —
and the corrected detector's macro-F1 advantage over a majority-class rule shrinks to
**+0.001 / +0.002**, i.e. to
nothing measurable. The published π = 0.30 column is the *flattering* one. **Finding 1's conclusion
is not merely preserved but sharpened: at the correct prior the "recovery" is not just degenerate,
it is indistinguishable from the trivial classifier.**

### What the sweep does and does not establish

The sweep is a **mechanical** result: it shows what the reported fold means become when the
constant is changed from 0.30 to 0.50. It does **not** independently confirm that the trained
networks' posteriors actually embed π_eff ≈ 0.50. That identity is derived from the weighted-CE
optimum `q(y|x) ∝ w_y · p(y|x)`, which holds at the population optimum for a well-specified,
sufficiently flexible model; a network stopped at a validation-selected checkpoint need not sit
exactly there.

The one cheap corroboration available is **directional only** (`VERIFIED-BY-EXECUTION`, WSL, pure
arithmetic on the saved hard-label dumps): the Baseline flags **0.3909** (batch 1) / **0.3815**
(batch 32) of the 24,965 synthetic test tokens against a true prevalence of **0.3002**. Flagging
*above* prevalence at a 0.5 threshold is the direction a π_eff > π posterior predicts, but the
relationship between flag rate and π_eff is not clean enough to pin the value at 0.50. Settling it
properly needs a **probability** dump — `predicted_labels_baseline_utt_*.json` store hard labels
only — and is the falsifier below.

### Falsifier
The mean predicted error probability of either detector on the synthetic test set being ≈0.30
rather than ≈0.50 — that would show the weighted loss did not move the embedded prior as the
derivation predicts (e.g. because training did not converge to the weighted Bayes solution).
Equally: a reliability curve on synthetic data centred on 0.30. For the *magnitude*: a π = 0.50
re-run whose `raw` column differs from the π = 0.30 `raw` column, which would mean something other
than the constant moved. ~~**This is the one finding here that could not be settled under WSL**~~
— SETTLED 2026-08-19 on Windows/CUDA; `03_calibrate_floor.py` recomputes posteriors in-loop via
`ev.extract_baseline_features`, which needs `librosa`, absent from `~/ted-cpu`, so it had to run there.

The command that settled it (run 2026-08-19; `tools/measure_effective_prior.ps1` automates all
three steps and is the maintained version):

```powershell
cd "C:\Users\Mehdi\Documents\Claude\Projects\Final research\TED_final"
.\code\scripts\venv\Scripts\python.exe -c "import json,glob; [print(f, json.load(open(f))['pi_synth']) for f in glob.glob('synthetic_dataset/results/efficiency/calibration/*.json')]"
# then re-run the floor with PI_SYNTH = 0.5 as a diagnostic and compare the two sets of fold means:
.\code\scripts\venv\Scripts\python.exe .\code\Step_4\03_calibrate_floor.py
```

### Remedy
Either use π_eff in the formula, or stop calling it a Saerens correction and describe it as a
fixed-prior threshold shift under an assumed 0.30. The honest version is a re-analysis, but a
cheap one — no retraining, only re-scoring.

**Status: CLOSED 2026-08-19. Disposition A+ taken and APPLIED to the manuscript.**
- **§3.4** — the misdescription is fixed. The paper cited [37] (Saerens) for a procedure the code
  does not perform: Saerens divides by the prior embedded in the classifier, the implementation
  divides by the corpus injection rate λ = 0.30. §3.4 now states the distinction, that the two
  coincide only under unweighted training, that inverse-frequency weighting **gives** an embedded
  prior of 0.50 (the verb was *implies* until 2026-08-22 — see the falsifier resolution below),
  and that what is reported is a fixed-prior threshold shift under an assumed 0.30 which
  under-corrects by an odds factor of 2.33.
- **§4.3** — a sensitivity passage reports the excess-over-null collapse (+0.006→+0.001 Baseline,
  +0.007→+0.002 HuBERT, against +0.025/+0.032 for the oracle), the three exactly-zero cells, and
  states plainly that π = 0.30 is retained as published because it is what the canonical pipeline
  produced, and that a correctly specified correction would push further toward the trivial
  classifier.
- **Artifacts:** `synthetic_dataset/results/efficiency/calibration_pi050_diagnostic/` (8 files,
  stamped `diagnostic: true`, `device: cuda`) + git-tracked
  `tools/finding3_pi050_measurement.json`. The canonical π = 0.30 set was never touched.
- **Gate re-run after the edits: PASS**, 6/6 (`tools/integrity_gate.py`).

### FALSIFIER RESOLVED — 2026-08-22, `VERIFIED-BY-EXECUTION` (Windows/CUDA)

The falsifier stated above ("mean predicted error probability on the synthetic test set ≈0.30
rather than ≈0.50") was recorded as un-runnable because every prediction dump stores hard labels
only. `tools/falsify_effective_prior.py` recovers the posteriors by re-running inference on the
**synthetic test split**, which is the population the falsifier is specified on.

**Control — stronger than LP-6's.** Both arms reproduced the canonical utterance-keyed dumps
**token for token, 24,965/24,965**, before any new quantity was computed. Aggregates can coincide
across different token populations; 24,965 individual verdicts cannot.

| arm | mean predicted p | π̂_eff | analytic π_eff | ECE raw | ECE ÷0.30 | ECE ÷π_eff |
|---|---|---|---|---|---|---|
| Baseline | 0.4741 | **0.4951** | 0.5000 | 0.1739 | 0.1742 | **0.0114** (15.3×) |
| HuBERT-Binary | 0.4400 | **0.4997** | 0.49969 | 0.1398 | 0.1400 | **0.0157** (8.9×) |

**THE LOAD-BEARING EVIDENCE IS THE CALIBRATION COMPARISON, NOT THE POINT ESTIMATES.** Deweighting
at 0.30 leaves ECE *at or slightly above* raw on both arms (+0.00024, +0.00019 — it does nothing);
deweighting at π_eff improves it 15.3× and 8.9×. Brier moves the same way (0.2226→0.1907;
0.1730→0.1491). That limb is a functional of the whole reliability curve rather than of its first
moment, which is what makes it independent of the estimator below.

**`pi_eff_hat_mean` and `pi_eff_hat_ml` ARE THE SAME ESTIMATOR — their agreement is NOT
corroboration.** A prior shift is an intercept shift in logit space, and the ML score equation for
an intercept is Σ(y−p̂)=0, i.e. mean(p̂)=mean(y); since π_t is the empirical label mean, that is the
identical equation the moment estimator solves. Measured gap 4×10⁻⁹ (Baseline) and 6×10⁻⁹
(HuBERT) — solver tolerance. Asserted in the tool's `--self-test`.

**The raw mean does not decide the question, and was never going to.** Under the weighted-CE
optimum the map r → w₁r/(w₁r + w₀(1−r)) is concave, so Jensen puts E[p] *below* 0.50 with equality
only for constant r. A CPU fixture with an embedded prior of exactly 0.50 by construction measures
its mean at **0.4263**. The observed 0.4741/0.4400 therefore sit exactly where the analytic
prediction says they should, and the ≈0.50-vs-≈0.30 test as originally written had an undecidable
middle. This is why the resolution rests on calibration.

**Residual, stated rather than smoothed:** the Baseline's π̂_eff is 0.4951 against an analytic
0.5000 — a 1.0% relative shortfall, consistent with the caveat that a validation-selected
checkpoint need not sit exactly at the population optimum. HuBERT's agrees to 2.2×10⁻⁵.

**Consequence:** §3.4's *implies* is upgraded to a measured claim, and §4.3's "effective prior
implied by the training objective" to "the effective prior verified there". Artifacts:
`synthetic_dataset/results/efficiency/scores_synthetic/` (posteriors persisted, so no future
question needs a GPU) + git-tracked `tools/finding3_falsifier_measurement.json`.

**FINDING 3 IS CLOSED IN BOTH LIMBS — magnitude (2026-08-19) and premise (2026-08-22).**

---

## FINDING 4 — The LOSO pool prior is *deterministically* anti-correlated with the quantity it estimates

**Severity: SERIOUS for the calibration subsection; reframes the 0011 result.**
**Label: `VERIFIED-BY-EXECUTION`.**

### Primary evidence
From the 4 baseline calibration artifacts:

| fold | `pi_pool` | `pi_test` | ratio test/pool |
|---|---|---|---|
| 0010 | 0.0896 | 0.0354 | 0.395 |
| 0011 | **0.0385** | **0.1896** | **4.93** |
| 0012 | 0.0844 | 0.0514 | 0.609 |
| 0013 | 0.0922 | 0.0286 | 0.310 |

**Pearson r(`pi_pool`, `pi_test`) = −1.0000** (n = 4). Mean |log₂ ratio| = **1.51 octaves** — the
pool prior is off by a factor of ~2.8 on average, in every fold.

### Why this is a defect in how the evidence was obtained
This is not sampling noise. For a leave-one-out mean over a fixed speaker set,
`π_pool(i) = (T − n_i·π_i)/(N − n_i)` is a *monotone decreasing function of* `π_i`. With
near-equal fold sizes (8,385–8,510 tokens) the relation is essentially exactly linear, which is
why r = −1.0000 to four decimals. **The estimator is guaranteed to be biased against exactly the
folds that most need correcting**: the higher a speaker's true error prior, the lower the pool's
estimate of it.

The manuscript frames the 0011 failure as

> "an honest illustration of the cost of estimating priors from other speakers"

That framing treats a structural property as an incidental cost. 0011 is not an unlucky draw; it
is the fold where a deterministic anti-correlation is largest, and any four-speaker LOSO prior
estimator on this corpus would fail there. The correction *helps* three folds only because those
three folds have 0011 in their pool inflating the estimate toward them — i.e. the method works on
the low-error speakers for a reason unrelated to its own validity.

### Falsifier
A fifth (or *n*-th) LATIC speaker whose inclusion breaks the monotone relation — or a
demonstration that with unequal fold token counts the correlation departs materially from −1.
Also: computing the correction with the *true* held-out prior as a diagnostic ceiling; if 0011's
result stays poor under the true prior, the fault is the correction formula, not the estimator.

### Remedy
Wording, plus one cheap diagnostic. State that leave-one-out prior estimation is structurally
anti-correlated with the target on a 4-speaker corpus, and report the true-prior correction as a
diagnostic ceiling beside the pool-prior floor.

---

## FINDING 5 — McNemar's independence assumption is violated; the p-values are invalid as stated, the conclusion is not

**Severity: MODERATE — PRECISION only. The conclusion is robust under every correction tried.**
**Label: `VERIFIED-BY-EXECUTION`.**

### Primary evidence
The clustering is real and was quantified rather than assumed. From
`synthetic_dataset/metadata/test_metadata.json`:

- 1,935 utterances / **24,965** tokens (mean 12.90 tokens per utterance)
- **only 316 distinct `sentence_idx`** — mean **79.0 tokens per source-sentence cluster**
  (5, 10 or 15 utterances per sentence; the sentence-level split places every variation of a
  sentence in one partition, so the test set contains 5–15 near-duplicate renderings of each)
- 3 virtual-speaker profiles; 5 variation indices

Both published tests reproduce **exactly**:

| comparison | n | n₁₀ | n₀₁ | χ²(1) | p |
|---|---|---|---|---|---|
| Baseline vs W2V2 | 24,830 | 3,432 | 6,884 | **1154.46** | 4.82 × 10⁻²⁵³ |
| Baseline vs HuBERT | 24,965 | 3,273 | 5,693 | **652.64** | 5.96 × 10⁻¹⁴⁴ |

Measured ICC of the paired difference `d = correct_A − correct_B`, and cluster-robust inference
(SE from cluster sums, the clustered-bootstrap analogue):

| comparison | cluster | M | mean cluster size | **ICC(d)** | **design effect** | n_eff | cluster-robust p |
|---|---|---|---|---|---|---|---|
| B vs W2V2 | utterance | 1,935 | 12.8 | 0.0244 | 1.29 | 19,272 | 4.6 × 10⁻¹⁸⁸ |
| B vs W2V2 | **sentence** | 316 | 78.5 | 0.0160 | **2.24** | 11,068 | **3.1 × 10⁻⁸⁵** |
| B vs HuBERT | utterance | 1,935 | 12.9 | −0.0021 | 0.98 | 25,599 | 6.6 × 10⁻¹⁴³ |
| B vs HuBERT | **sentence** | 316 | 78.9 | 0.0022 | **1.17** | 21,339 | **5.0 × 10⁻⁸⁶** |

SE inflation at the sentence level: **×1.78** and **×1.32**.

### Assessment
The violation is real: the reported p-values are **not valid token-level p-values** and overstate
the evidence by roughly 170 orders of magnitude. But the effect is on precision only. After full
cluster-robust correction at the *most conservative* plausible unit (the source sentence, 316
clusters), p remains ≈10⁻⁸⁵. **No conclusion in the paper is at risk.**

This is where the cross-model route was most wrong, and it is worth recording. DeepSeek
hypothesised ρ = 0.2–0.5 and a design effect "closer to 5–12". **Measured ICC is 0.0022–0.0244
and the design effect is 1.17–2.24** — one to two orders of magnitude below its estimate. The
hypothesis was right in kind and badly wrong in magnitude; treating it as a finding rather than a
lead would have produced a false SERIOUS.

Three supporting robustness checks, all `VERIFIED-BY-EXECUTION`:

- **Batch sensitivity.** The published test used the batch-32 baseline dump. Recomputed on the
  padding-free batch-1 dump: χ² = 1209.78 (p = 4.6 × 10⁻²⁶⁵) and χ² = 692.83 (p = 1.1 × 10⁻¹⁵²).
  The known 602-token batch trap does not touch the result.
- **Seed sensitivity.** Baseline vs HuBERT across the three HuBERT seeds: χ² = 652.64 / 665.88 /
  591.13 (p = 6.0 × 10⁻¹⁴⁴ / 7.9 × 10⁻¹⁴⁷ / 1.4 × 10⁻¹³⁰).
- **Multiplicity.** Two tests, uncorrected. Irrelevant at these magnitudes.

### Falsifier
An utterance- or sentence-level cluster permutation returning p comparable to the published
values would show the correction is unnecessary; an ICC above ~0.3 at any clustering level would
show it is insufficient. Neither holds: the measured ICC is ≤0.025.

### Remedy
Wording. Replace the two point p-values with cluster-robust ones (or simply report
"p < 10⁻⁵⁰, cluster-robust at the source-sentence level"), and state the clustering unit. No
re-run needed — the computation above takes seconds on saved dumps.

---

## FINDING 6 — McNemar tests accuracy; Table 1 is headlined on Macro-F1, and the test conditions on single training runs

**Severity: MODERATE — PRECISION and framing.** **Label: `VERIFIED-BY-EXECUTION`.**

### Primary evidence
The manuscript introduces the test as: *"To test whether the differences in Table 1 are
statistically reliable, we performed McNemar's test on paired per-token correctness."* McNemar on
per-token correctness is a test of **accuracy**. Table 1's headline metric is Macro-F1 (and
error-F1). These are different functionals; a significant discordance in accuracy does not
establish a difference in Macro-F1, which depends on the class-conditional error split.

Recomputed from the same dumps:

| model | n | accuracy | Macro-F1 | error-F1 |
|---|---|---|---|---|
| Baseline (b32) | 24,965 | 0.6490 | 0.6094 | 0.4851 |
| Baseline (b1) | 24,965 | 0.6457 | 0.6084 | 0.4874 |
| HuBERT-Binary | 24,965 | 0.7459 | 0.7094 | 0.6065 |
| W2V2 | 24,830 | 0.7877 | 0.7661 | 0.6952 |

Here accuracy and Macro-F1 order identically and the gaps are large, so **the direction is safe** —
this is a framing defect, not a wrong answer.

Second, related: Table 1 reports **3-seed means** for Baseline and HuBERT, but the McNemar test is
run on **one checkpoint per model**. It therefore tests whether *these two fitted models* differ,
carrying no training-variance component. For HuBERT that is benign (seed spread of Macro-F1 is
±0.002, and the test is seed-stable — see Finding 5). For **W2V2 there is only one run**, so no
such reassurance exists for the comparison that carries the largest χ².

### Falsifier
A bootstrap or permutation test computed **on Macro-F1 itself** (resampling utterances) that fails
to separate the models would overturn the framing concern. Given gaps of 0.10–0.16 Macro-F1
against a fold-free token-level design, this is very unlikely — but it has not been run.

### Remedy
Wording. State that the test establishes a difference in per-token accuracy, and that the
Macro-F1 ordering is reported descriptively; or run an utterance-clustered bootstrap on Macro-F1.

---

## FINDING 7 — The oracle threshold is optimistically fitted, and its excess over the null is not distinguishable from zero at n=4

**Severity: MODERATE — the bias direction *favours* the paper's own conclusion.**
**Label: `VERIFIED-BY-EXECUTION`.**

### Primary evidence
The oracle threshold is selected on the test labels of the same fold it is scored on
(`03_calibrate_floor.py:139-144`, a fixed linspace sweep). Selected thresholds differ per fold:
baseline `[0.80, 0.65, 0.75, 0.85]`, hubert `[0.95, 0.65, 0.65, 0.70]`.

Against the correct **per-fold** null (mean 0.4795), paired t-tests on n = 4 folds:

| model | oracle fold mean | excess over per-fold null | paired t p |
|---|---|---|---|
| baseline | 0.5048 | **+0.0253** | **0.248** |
| hubert | 0.5112 | **+0.0316** | **0.219** |

95% t-intervals (3 df) on the oracle fold mean: baseline **[0.4820, 0.5276]**, hubert
**[0.4793, 0.5430]** — the HuBERT interval **contains** the null.

### Assessment — largely in the paper's favour
Two points, and the first is credit:

- **The optimism bias runs the safe way.** An oracle fitted on the test labels can only *overstate*
  the achievable ceiling. So "even the test-label oracle cannot push either model past ≈0.51" is a
  **conservative** claim, and the bias direction strengthens it. The paper's use of the oracle as an
  upper bound is valid in direction. §3.4 already labels it "a diagnostic reference only."
- **But the reported excess is not statistically distinguishable from zero.** The paper reads
  +0.025/+0.031 over the null as "near-zero transferable discrimination" — the statistics support
  that reading *more strongly than the paper claims*, since at n = 4 the excess cannot be
  separated from zero at all. The paper is under-claiming its own result here.

A genuine identification caveat stands: Macro-F1 is threshold- and prevalence-dependent and is not
a proper scoring rule, so the raw → prior-corrected → oracle sequence is **not a unique
decomposition** into "prior shift" and "discrimination loss." The 68%/79% shares are metric-specific
and would differ under Brier, log-loss, or AUC. Combined with Finding 1, the "% of gap" statistic is
the weakest quantitative construct in the paper.

### Falsifier
A nested / out-of-fold threshold-selection procedure returning an oracle Macro-F1 close to the
in-sample 0.505/0.511 would show the optimism is negligible. A threshold-free measure (AUC / average
precision) on the same folds showing discrimination clearly above chance would overturn the
"near-zero discrimination" reading — this is the single most informative unrun analysis in the paper.

### Remedy
Wording plus one cheap addition: report AUC or average precision per fold (threshold-free, so it
sidesteps the entire decomposition problem), and state the oracle as an in-sample fitted maximum.

---

## FINDING 8 — Table 4's `±` is a spread of runs, not a standard error, and mixes two variance components

**Severity: MINOR–MODERATE — PRECISION.** **Label: `VERIFIED-BY-EXECUTION`.**

### Primary evidence
Variance decomposition of the real-only (scratch) cells:

| n | arm | runs | total SD (printed) | between-speaker SD | within-speaker (seed) SD |
|---|---|---|---|---|---|
| 42 | baseline | 12 | 0.0283 | 0.0275 | 0.0136 |
| 170 | baseline | 12 | 0.0220 | 0.0141 | 0.0186 |
| 680 | baseline | 12 | 0.0286 | 0.0208 | 0.0212 |
| 42 | hubert | 8 | 0.0301 | 0.0246 | 0.0183 |
| 340 | hubert | 8 | 0.0477 | 0.0557 | 0.0151 |
| 680 | hubert | 6 | 0.0345 | 0.0324 | 0.0251 |

The printed `±` is dominated by **between-speaker** spread. It is the SD of individual runs, not
the standard error of the 4-fold mean (which would be ~SD/2), and it pools a component that
speaks to generalisation across speakers with one that speaks only to optimisation stability.
For HuBERT it additionally overweights folds 0010 and 0011, which carry 3 seeds each.

The manuscript already warns the two arms' SDs are not cross-comparable and explains why. That
concession is **accurate and adequate as to cross-architecture comparison**; the residual issue is
that the quantity is not identified as a run spread, and Table 4's side-by-side layout still
invites the comparison the text forbids.

### Falsifier
Between-speaker SD being negligible relative to seed SD in most cells would make the pooled number
approximately a seed-stability figure and the objection cosmetic. It is not: between-speaker SD
dominates in 5 of the 6 cells above.

### Remedy
Wording/presentation: label the `±` as a run spread, report between-fold and within-fold
components separately, or split Table 4 into per-architecture panels.

---

## FINDING 9 — The artifact-matched control reports point estimates with no uncertainty quantification

**Severity: MINOR — the paper already declares the fragility.** **Label: `VERIFIED-BY-EXECUTION`.**

### Primary evidence
`synthetic_dataset/results/artifact_control/artifact_control_results.json` has top-level keys
`['conditions','verdicts','headline_per_variant','aggregation_rule','thresholds_pp','primary_outcome']`.
A recursive key scan finds **no p-value, confidence interval, standard error, or bootstrap key
anywhere in the artifact**. Verdicts are assigned by comparing a bare point estimate to a fixed
pre-registered threshold.

ΔFPR on the 17,470 tone-correct tokens: C1 = **+5.03** (Baseline), +7.86 (W2V2), +8.09 (HuBERT);
C0 and C2 within ±3.2. The Baseline's +5.03 sits **0.03 pp** above the ±5 pp FLAT boundary. The
naive binomial SE of an FPR near 0.32 on 17,470 tokens is 0.353 pp; applying the measured
sentence-level design effect of 2.24 gives a 95% half-width of ~**1.04 pp** on a marginal rate.

### Assessment
The manuscript already states this plainly — *"the verdict is threshold-fragile: the Baseline's
+5.03 points lies 0.03 points above the FLAT boundary, and under the weakest-model rule a value of
4.99 would have made the headline FLAT."* **That concession is adequate and unusually candid.**
The only gap is that a paired CI on ΔFPR (the tokens are the same in both conditions, so the
paired interval is narrower than the marginal one above) would settle the fragility outright
rather than leaving it declared-but-unresolved. Pre-registering the thresholds *before writing the
control code* is a genuine methodological strength and should be kept prominent.

### Falsifier
A paired bootstrap CI on the Baseline C1 ΔFPR that excludes 5.00 pp would resolve the fragility in
the paper's favour; one that spans it confirms the verdict is not determinable. Either outcome is
better than the current state.

### Remedy
Cheap re-analysis on saved dumps: paired cluster bootstrap over source sentences, report ΔFPR with
a CI.

---

## FINDING 10 — W2V2's coverage exclusion is informatively censored, but the effect is bounded and immaterial

**Severity: MINOR — bounded and cannot change the result.** **Label: `VERIFIED-BY-EXECUTION`.**

### Primary evidence
The Baseline–W2V2 McNemar table is restricted to the 24,830 decoded positions. The 135 excluded
tokens are **not** missing at random:

- TER among undecoded tokens **0.2444** vs **0.3005** among decoded (depleted in true errors by 5.6 pp)
- mean relative position within the utterance **0.987** → they are almost entirely **end-truncations**
- affected: 113 of 1,935 utterances (96 lose 1 token, 13 lose 2, 3 lose 3, 1 loses 4)
- **the Baseline is *more* accurate on them (0.7111) than overall (0.6490)** — so the exclusion
  mildly disadvantages the Baseline, i.e. it favours W2V2

### Bound
Worst case, crediting all 135 excluded tokens to the Baseline: n₁₀ = 3,432 + 135 = 3,567 against
n₀₁ = 6,884 gives χ² ≈ 1055, p ≈ 10⁻²³¹. **The finding cannot move.** The manuscript's stated
rationale ("undecoded positions yield no paired outcome") is correct; the censoring is simply not
characterised.

### Falsifier
Undecoded tokens being *enriched* rather than depleted in errors, or numbering in the thousands
rather than 135, would make the exclusion material. Neither holds.

### Remedy
One clause noting the 135 excluded tokens are end-truncations depleted in errors, and that the
result is insensitive to their disposition.

---

## Clean bills of health

Stated explicitly, because a correct procedure is a first-class audit result.

1. **The 0.48 majority-class null is correct, and the pooled-vs-fold-mean distinction does not
   bite.** `VERIFIED-BY-EXECUTION`. The all-correct classifier's Macro-F1 is `(1−π)/(2−π)`; at the
   pooled LATIC TER 0.0762 this is **0.4802**. Per-fold nulls are 0.4910 / 0.4476 / 0.4868 / 0.4928,
   whose mean is **0.4795**. The paper compares fold-mean Macro-F1 against the pooled null; the
   like-for-like reference differs by **−0.0006**. Harmless.
2. **The sign test was the right choice, and it prevented a false positive.** `VERIFIED-BY-EXECUTION`.
   A naive paired t-test on the same 38 HuBERT pairs gives **p = 0.0061** — apparently significant —
   whereas the correct speaker-level test gives **p = 0.515**. Pooling pseudo-replicates would have
   manufactured a result; the paper's more conservative sign test did not. Finding 2 concerns how the
   *null* is interpreted, not the choice of test.
3. **The sentence-level split is a genuine anti-leakage control** and is what makes the
   source-sentence clustering analysis in Finding 5 possible at all. 316 sentences partition cleanly.
4. **Both McNemar tests reproduce exactly** from the saved dumps (χ² = 1154.46 and 652.64), and are
   stable to batch size and to seed. The 2026-08-15 per-utterance realignment fix is confirmed sound.
5. **The oracle's optimism bias runs in the conservative direction** for the paper's claim (Finding 7).
6. **Pre-registering the artifact-control thresholds before writing the control code**, declaring
   the weakest-verdict aggregation rule, and forbidding pooling across detectors to cross a
   threshold are all correct practice and unusually disciplined.
7. **The unbalanced HuBERT grid is declared in the manuscript**, with the run counts, the fold
   weighting, and an explicit instruction not to compare SDs across architectures. The disclosure is
   accurate; Finding 2 concerns the aggregate *inference*, not concealment.

---

## Cross-model triage record

Route: `deepseek-v4-pro`, OpenAI-compatible `api` transport, **UNGROUNDED**. Two calls
(`max_tokens` 24,000 then 40,000; the first hit `finish_reason: length` with 20,728 reasoning
tokens and was resumed rather than re-run). Findings entered as adversarial hypotheses only.

| # | Cross-model claim | Its severity | Disposition here | Basis |
|---|---|---|---|---|
| 1 | LOSO aggregate hides a sign reversal | BLOCKING | **UPHELD, refined** — applies to the **HuBERT arm only**; the Baseline arm has no reversal and a tight CI. DeepSeek did not distinguish the arms. | Finding 2 |
| 2 | Correction divides by 0.30 despite weighted CE ⇒ π_eff ≈ 0.50 | SERIOUS | **UPHELD** — independently derived from the manuscript by DeepSeek and confirmed against the training code here. Strong convergence. | Finding 3 |
| 3 | Label-shift assumption violated by synthetic→real covariate shift | SERIOUS | **DOWNGRADED to MODERATE** — the manuscript **already names covariate shift** at §5.1 ("a plain covariate shift of that kind predicts the same collapse... Our design does not discriminate between them"). Concession is adequate; the bias direction also favours the paper's conclusion. | 1 hit for "covariate shift" in the payload |
| 4 | Pool priors systematically biased, "honest illustration" too mild | SERIOUS | **UPHELD and strengthened** — the anti-correlation is not merely systematic, it is **deterministic (r = −1.0000)**. | Finding 4 |
| 5 | McNemar ignores clustering; ρ ≈ 0.2–0.5, DEFF possibly 5–12 | SERIOUS | **DOWNGRADED to MODERATE** — real in kind, **wrong by 1–2 orders of magnitude** in size. Measured ICC 0.0022–0.0244, DEFF 1.17–2.24; cluster-robust p ≈ 10⁻⁸⁵. Precision only. | Finding 5 |
| 6 | Sign tests pool dependent pairs | SERIOUS | **UPHELD for HuBERT, REJECTED for Baseline** — Baseline speaker-level CI ±0.016 supports parity. DeepSeek also missed that the sign test *avoided* a false positive. | Finding 2, clean bill 2 |
| 7 | 0011 influential, no leave-0011-out sensitivity | SERIOUS | **UPHELD** — 0 hits for any sensitivity analysis in the manuscript. | Finding 2 |
| 8 | n=4 cannot support a population t-interval | MODERATE | **UPHELD** | Findings 2, 7 |
| 9 | Pooled speaker+seed SD estimates no clean component | MODERATE | **UPHELD and quantified** | Finding 8 |
| 10 | Table 4 side-by-side layout invites the forbidden comparison | MODERATE | **DOWNGRADED to MINOR** — presentational judgement, not an inferential defect; the text's warning is explicit and correct. | Finding 8 |
| 11 | Oracle optimistically selected; cannot separate label noise | MODERATE | **UPHELD**, with the note that the bias direction favours the paper. | Finding 7 |

**Found locally, missed by the cross-model route (it lacked the artifacts):**
Finding 1 (degenerate prior-correction recovery — the most consequential item in this audit),
Finding 6 (McNemar tests accuracy, not Macro-F1; single-run conditioning), Finding 9 (no
uncertainty quantification in the artifact control), Finding 10 (informative censoring, bounded),
and clean bills 1, 2 and 4.

---

## Ranked findings

| # | Finding | Severity | Changes | Label |
|---|---|---|---|---|
| 1 | Prior-correction "recovery" is degenerate — error recall collapses to 0.006–0.067 | **SERIOUS** | CONCLUSION (abstract, contribution 3, Conclusion) | `VERIFIED-BY-EXECUTION` |
| 2 | Label-efficiency null is a cancellation artefact in the HuBERT arm; CI spans 0.205 Macro-F1 | **SERIOUS** | CONCLUSION (HuBERT arm only) | `VERIFIED-BY-EXECUTION` |
| 3 | Saerens correction divides by 0.30 vs effective π ≈ 0.50 from inverse-frequency weighting | **SERIOUS** | PRECISION; direction favours the paper | `VERIFIED-BY-EXECUTION` (magnitude unverified) |
| 4 | LOSO pool prior deterministically anti-correlated with its target (r = −1.0000) | **SERIOUS** | Reframes §4.3's 0011 result | `VERIFIED-BY-EXECUTION` |
| 5 | McNemar independence violated; p-values invalid as stated, conclusion robust | MODERATE | PRECISION only | `VERIFIED-BY-EXECUTION` |
| 6 | McNemar tests accuracy while Table 1 headlines Macro-F1; conditions on single runs | MODERATE | PRECISION/framing | `VERIFIED-BY-EXECUTION` |
| 7 | Oracle optimistically fitted; excess over null not distinguishable from zero at n=4 | MODERATE | PRECISION; paper under-claims | `VERIFIED-BY-EXECUTION` |
| 8 | Table 4 `±` is a run spread mixing speaker and seed variance | MINOR–MODERATE | PRECISION | `VERIFIED-BY-EXECUTION` |
| 9 | Artifact control has no uncertainty quantification; +5.03 vs a 5.00 boundary | MINOR | Already conceded; adequate | `VERIFIED-BY-EXECUTION` |
| 10 | W2V2 coverage exclusion informatively censored, bounded and immaterial | MINOR | Nothing | `VERIFIED-BY-EXECUTION` |

**Overall.** No finding invalidates the study. Findings 1 and 2 require revision before the
current headline wording can stand; Findings 3 and 4 require revision to §4.3. **Every correction
applied here leaves the paper's central negative conclusions intact, and three of them (1, 3, 7)
make those conclusions stronger than the manuscript currently claims.** The paper's habitual
conservatism — the sign test over a t-test, the pre-registered control thresholds, the declared
unbalanced grid, the oracle as a diagnostic — is what kept the damage this small.

---

## Reproducing this audit

All local analyses ran under `~/ted-cpu` (WSL) on saved artifacts and metadata. They involve **no
model inference**: integer arithmetic on prediction dumps, and reads of JSON result files. Per
CLAUDE.md they are **diagnostic, not canonical**, though the McNemar and sign-test recomputations
reproduce the published values exactly and are device-independent by construction.

Scripts used (in the job scratch directory, not committed):
`mcnemar.py` (McNemar + ICC/design effect/cluster-robust), `mcnemar2.py` (batch sensitivity, metric
comparison), `loso.py` (sign tests, fold decomposition, power), `equiv.py` (speaker-level CIs),
`calib.py` (calibration decomposition), `null.py` (per-fold null, prior anti-correlation),
`vardecomp.py` (variance components), `ctrl.py` (artifact control), `coverage.py` (censoring),
`seeds.py` (seed stability).

The one item that needed Windows/CUDA to settle was Finding 3's magnitude. It was run on
2026-08-19 via `tools/measure_effective_prior.ps1` (+ `tools/compare_calibration_prior.py`), both
arms, all four folds; results are in that section. Nothing in this report is unmeasured any more.
