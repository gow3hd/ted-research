# Summary of Changes — Mandarin Tone Error Detection Paper

**For:** Prof. Hongjie Wan  **From:** El Mehdi Majoug  **Date:** 22 August 2026

Attached: the full paper and its supplementary material. This page lists what changed
since the version you reviewed, what is settled, and the two things I still need from you.

---

## What is different from the version you last saw

**The paper is restructured.** It now has 6 numbered top-level sections and 14 subsections,
following the structure of the Song et al. paper you gave me as a model. The earlier draft had
9 top-level sections and about 30 subsections. Every heading is numbered, and every
cross-reference in the text now points to a section that exists — previously several referred
to sections that had no numbers at all.

**The abstract is rewritten and much shorter** — about 200 words, down from roughly 450. It
follows the five-part structure you asked for: what the field has achieved, what the
limitations are, what we propose, what each component does, and what we found. The negative
results are kept, compressed into the final part.

**A supplementary document now carries the technical detail.** Derivations, algorithm listings,
hyperparameter tables and extended analyses moved out of the main text into eleven supplementary
sections. The main text keeps every claim and states where the supporting detail can be found.

**The literature coverage is substantially wider** — 47 references, up from 31. The additions
came from a systematic check of whether any published work contradicts or anticipates our
finding. Three papers were added specifically because they cut *against* our conclusions, and
they are discussed in that light rather than cited in passing.

**Several results were re-checked and corrected.** Some numbers in the previous draft came from
prediction files that had been mis-aligned; they were recomputed from the source data. Where a
correction weakened a claim, the claim was weakened. The paper's conclusions are unchanged, and
its central negative result is now better supported than before.

**The reference list is now in citation order.** References are numbered in the order they first
appear in the text, as the target journal requires. Two reference links pointed at the wrong
paper and were corrected.

---

## Your seven requirements

| | Requirement | Status |
|---|---|---|
| 1 | You as sole corresponding author | **Needs you** — see below |
| 2 | Title: ≤10 words, one clause, no colon | **Needs you** — see below |
| 3 | Abstract restructured to the five-part form, ~200 words | **Done** |
| 4 | Number all sections and fix cross-references | **Done** |
| 5 | Target journal | **Done** — Applied Acoustics |
| 6 | Length and figure count comparable to the model paper | **Done** |
| 7 | Fewer sections: about 6 top-level, at most 14 subsections | **Done** — 6 and 14 |

---

## The two things I need from you

**1. The author block.** The paper currently lists us as:

> El Mehdi Majoug¹˒\*, Hongjie Wan¹
> ¹ Dept. of Information Engineering, Beijing University of Chemical Technology, Beijing, China
> \* Corresponding author. E-mail: kodfloks@gmail.com (E. M. Majoug)

This is **not** what you asked for. You asked to be the sole corresponding author. To make that
change I need **your preferred e-mail address and your ORCID iD**. Once I have them, the asterisk
moves to your name and the corresponding-author line becomes yours.

**2. The title.** The paper currently carries a working title:

> *Tone error detection based on empirically guided synthetic speech*

It is nine words, a single clause, with no colon, in the "X based on Y" form you specified. It
is a placeholder — please tell me which title you want and I will put it in.

---

## One remaining administrative check

Our lab rule allows one paper per journal per group every three years. Before we submit, I need
to confirm with the group that no lab paper has gone to **Applied Acoustics** since 2023.

---

## What the paper reports, in brief

We build a synthetic corpus of Mandarin learner speech by injecting tone errors that follow the
error patterns of real learners, and we train three different detectors on it. All three learn
the synthetic task well. Evaluated on real learner speech without any adaptation, all three fall
to roughly the same level of performance, below what a trivial majority-class predictor achieves,
and the ranking among them on synthetic data does not predict their ranking on real speech.

We then test *why*. Correcting for the difference in how often errors occur between the synthetic
and real data improves the models' probability estimates a great deal but does not improve their
ability to tell errors from non-errors at all — that ability stays close to chance. We test the
obvious alternative explanation, that the models are latching onto artifacts of the synthesis
process, with three pre-registered control experiments; the effect is real but too small to
account for the failure. Finally, pretraining on synthetic data gives no measurable head start
when a small amount of real speech is available.

The result is a negative one, reported as such. It is, to our knowledge, the first systematic
measurement of how far synthetic Mandarin tone-error data transfers to real learner speech, and
it separates two explanations that are usually confounded.
