# References 31 → ~45 — verified candidate set (2026-08-17)

**Status:** every entry below verified against a primary/authoritative record this session.
**Nothing has been inserted into the manuscript except [32], which is already cited in §2.2.**

## Workflow (per user's standing instruction)
1. **You (Zotero, Windows):** add each reference **with its PDF attached**.
2. **You:** export Zotero → **BetterBibTeX JSON** → `References/zotero.json` (the tool's default input;
   it needs BBT JSON specifically, because only that export carries attachment paths for `source_pointer`).
3. **Me:** `python tools/zotero_to_passport.py`, then the ARS schema check
   (`check_literature_corpus_schema.py --passport passport.yaml --rejection-log rejection_log.yaml`).
4. **Me:** insert the in-text citations — as diffs first, per standing rule.

Current: `literature_corpus[]` = 29 entries; manuscript reference list = 32.

## Verified set — 8 references (31 → 39)

| # | Reference | Verified detail | Proposed citation site | Why it earns its place |
|---|---|---|---|---|
| 1 | **Song Z, Zhuo J, Yang Y, Ma Z, Zhang S, Chen X (2024)** LoRA-Whisper: Parameter-efficient and extensible multilingual ASR | Interspeech 2024, **3934–3938**, doi 10.21437/Interspeech.2024-892 | §2.2 — **ALREADY CITED as [32]** | Replaces the false "LoRA applied to ASR domain adaptation [25]" claim. Claim narrowed to what it shows. |
| 2 | **Witt S M, Young S J (2000)** Phone-level pronunciation scoring and assessment for interactive language learning | Speech Communication **30(2–3) 95–108**, doi 10.1016/S0167-6393(99)00044-8 | §2.1, at the GOP sentence (currently cited to [5,12] only) | The canonical GOP formulation. Its absence is conspicuous in a CAPT paper. (R2-W7) |
| 3 | **Tobin J, Fong R, Ray A, Schneider J, Zaremba W, Abbeel P (2017)** Domain randomization for transferring deep neural networks from simulation to the real world | IROS 2017, **23–30**, doi 10.1109/IROS.2017.8202133 | §1 or §2.2, first "Sim-to-Real" use | "Sim-to-real" is used 11× with zero citation to the literature that named it. (R3-W1) |
| 4 | **Saerens M, Latinne P, Decaestecker C (2002)** Adjusting the outputs of a classifier to new a priori probabilities: a simple procedure | Neural Computation **14(1) 21–41**, doi 10.1162/089976602753284446 | §3.4 prior-correction method; §4.3 | **Highest value of the set.** Prior correction is the paper's headline method and is currently presented with no methodological citation at all. |
| 5 | **Lipton Z C, Wang Y-X, Smola A J (2018)** Detecting and correcting for label shift with black box predictors | ICML 2018, PMLR **80, 3122–3130** (corrected 2026-08-18 against proceedings.mlr.press/v80/lipton18a.html; this file previously said 3128–3136, which was wrong) | §3.4 / §4.3, beside Saerens | Names the 30%→7.6% problem in its standard form (label shift) and is the modern reference point. |
| 6 | **Guo C, Pleiss G, Sun Y, Weinberger K Q (2017)** On calibration of modern neural networks | ICML 2017, PMLR **70, 1321–1330** | §4.3 calibration discussion | Anchors "calibration" to its standard meaning; the paper's decomposition is a calibration argument. |
| 7 | **Zhang J, Zhang Z, Wang Y, Yan Z, Song Q, Huang Y, Li K, Povey D, Wang Y (2021)** speechocean762: An open-source non-native English speech corpus for pronunciation assessment | Interspeech 2021, **3710–3714**, doi 10.21437/Interspeech.2021-1259 | §1 or §2.1, accessibility argument | **Strengthens the reframed motivation honestly**: an open, expert-annotated non-native corpus does exist — for English, not Mandarin tone. Sharpens the gap instead of overstating it. |
| 8 | **Rosenberg A, Zhang Y, Ramabhadran B, Jia Y, Moreno P, Wu Y, Wu Z (2019)** Speech recognition with augmented synthesized speech | ASRU 2019, **996–1002** | §2.2 TTS-augmentation paragraph (with [8,9,20]) | The standard reference for TTS-as-training-data in ASR — the practice this paper diagnoses. |

## Gap to target
31 → **39** with this set. Roughly **6 more** needed for ~45. Deliberately not padded: every entry above
is cited at a specific site that currently lacks support. Candidate directions for the remaining 6,
none yet verified and none to be added unverified:
- a sim-to-real / domain-adaptation **survey** for speech (complements Tobin, which is vision/robotics)
- 1–2 further L2 Mandarin tone acquisition or tone-MDD works (2024–2026)
- a neural-vocoder reference (HiFi-GAN / BigVGAN) for the Future Work claim, which currently names the
  technique without citation
- a PEFT survey, if §2.2 wants breadth beyond LoRA itself
- an inter-annotator-agreement / label-noise reference to support the **new** §4.3 qualification (A4)

## Logged, NOT actioned (Elsevier submission pass)
Reference numbering is **not** in first-citation order — **86 inversions over 465 pairs**; the sequence
opens at [3]. Adding these will change first-citation positions again, so do the ordering sweep **once**,
at submission packaging, not now.
