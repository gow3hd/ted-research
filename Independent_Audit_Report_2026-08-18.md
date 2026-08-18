# Independent Audit Report — v4.4 manuscript

**Date:** 2026-08-18
**Target:** `paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx` (w:p 424 / 5 tables / 7 drawings / 27 zip parts; `word/document.xml` md5 `0213aec667c8…`)
**Mandate:** independent audit as if the project had never been seen — every citation against its source, every number against the results JSONs, every caption against its generating data, every claim against the evidence declared in `passport.yaml`. All prior findings treated as unverified; nothing accepted from memory-bank or earlier stage reports.
**Exclusions (per instruction):** the provisional title + R2 marker paragraph, and the incomplete corresponding-author block. Not audited, not reported.
**Evidence standard:** per CLAUDE.md — every finding labelled `VERIFIED-BY-EXECUTION` or `INFERRED-FROM-COMPARISON`, each with primary evidence inline and a stated falsifier.
**Method:** manuscript text extracted from `word/document.xml` with paragraph indices (316 paragraphs + 5 tables); all recomputation via system Python / `~/ted-cpu` over `synthetic_dataset/metadata/*.json`, `synthetic_dataset/results/**`, `synthetic_dataset/tone_confusion_matrix.json`, `passport.yaml*`, `References/` (PDF full text via PyMuPDF), and three web checks for sources with no local full text. No GPU, no model inference, no figure regeneration (WSL rendering is forbidden — see `systemPatterns.md`); embedded-image verification is by hash against the on-disk generated files. **No file of the manuscript, passport, or data was edited.** (One session-log block was appended to `memory-bank/activeContext.md`.)

**Paragraph indices** `[n]` below refer to body-paragraph order in `document.xml` (tables excluded from the count), reproducible with any XML paragraph walker.

**Verdict summary: 3 SERIOUS, 4 MEDIUM, 5 MINOR. Every table, statistic, and figure hash reproduces exactly from the artifacts (see §5, Verified clean). The three SERIOUS findings were caught by no previous gate (Stage 2.5, Stage 3, Stage 4.5, retraction sweeps).**

---

## 1. SERIOUS findings

### S1 — The §5 case studies describe samples that do not exist — `VERIFIED-BY-EXECUTION`

**Manuscript claims (verbatim).** The manuscript names **no utterance IDs** for either case — itself part of the finding, since every other data-bearing claim in the paper is traceable to a file. From the extracted text:

> [193] "The following case studies are single illustrative examples **selected from the synthetic test set**."
> [194–197] "Context: The phrase *ni3 hao3* (Hello). The second syllable *hao3* (Tone 3) was synthetically modified to Tone 2 via the pipeline. Ground Truth: Error (T3 → T2). Baseline Prediction: Error. SSL Prediction: Correct (decoded tone: T3)."
> [199] "**In this specific sample**, the pitch shift was small…"
> [200–203] "Context: The phrase *ba4 ba* (Dad) spoken by the 'Virtual High' profile. Ground Truth: Correct (T4). Baseline Prediction: Correct. SSL Prediction: Error (decoded tone: T1)."

The hedging paragraph [193] scopes only the *mechanisms* ("informed conjecture"); the samples themselves are asserted as real, selected, examined test-set tokens with per-model ground truth and predictions.

**Scan performed (re-runnable).** Exhaustive pass over `synthetic_dataset/metadata/all_metadata.json` (all 12,895 utterances). Split read from each record's own `audio_path` (`audio\train\…` / `audio\val\…` / `audio\test\…`); test membership additionally checked against the 1,935 IDs in `test_metadata.json`. Three queries:
(a) substring `"ni3 hao3"` in `original_pinyin`;
(b) position-independent: any index *i* with `original_pinyin[i] == "hao3"`, `error_pinyin[i] == "hao2"`, and `original_pinyin[i-1]` starting with `ni3` — any split;
(c) any `ba4` followed by `ba`/`ba5` in `original_pinyin`.

**Case 1 result — the utterance does not exist anywhere in the corpus.**
Query (a): exactly **5** hits corpus-wide, all five variations of one 17-syllable **training** sentence (`0012_s0535_v00`–`v04`), none in the test split:

| id | split | in test_metadata | errors on record |
|---|---|---|---|
| `0012_s0535_v00` | train | False | ni3 T3→T1 (pos 5), bu4 T4→T5, dao4 T4→T3, ni3 T3→T4, me5 T5→T2 |
| `0012_s0535_v01` | train | False | ren2 T2→T4, ni3 T3→T5, bu4 T4→T5, dao4 T4→T5, me5 T5→T1 |
| `0012_s0535_v02` | train | False | fu1 T1→T3, **hao3 T3→T4** (pos 6), xiang4 T4→T3, bu4 T4→T2, shen2 T2→T4 |
| `0012_s0535_v03` | train | False | shi1 T1→T2, zhi1 T1→T4, le5 T5→T3, shen2 T2→T3, zui4 T4→T5 |
| `0012_s0535_v04` | train | False | ni3 T3→T1, zhi1 T1→T4, dao4 T4→T1, fan4 T4→T2, me5 T5→T1 |

The only *hao3* error in any of them is **T3→T4**, not T3→T2. Query (b) returns **0 hits across the entire corpus, all splits**: no syllable anywhere is *hao3* produced as *hao2* with a preceding *ni3*.

**Case 2 result — real tokens exist, but none in the test set, and none matching the description.**
Query (c): **15** hits, three source sentences, **all `in_test_metadata = False`** (train: `0011_s0629_v00–v04`, `0011_s0641_v00–v04`; val: `0012_s0602_v00–v04`). The candidates nearest the description ("Virtual High, ground truth Correct T4"): `0011_s0629_v03`, `0012_s0602_v00/v01/v03` — all train or val. The Virtual_High token closest in spirit, `0011_s0629_v01`, has ground truth **Error** (ba4 T4→T2 at pos 10) — the *opposite* of the case's "Ground Truth: Correct." The stated Baseline/SSL predictions are untraceable to any prediction dump because no matching token exists in the evaluated split.

**Severity rationale.** This is the same defect class as the corrected Figure-1 caption (a prose claim naming files/acoustic events that the generating metadata contradicts): it survived Stage 2.5, Stage 3, Stage 4.5 and a full retraction sweep because those instruments read prose and never opened the metadata.

**Falsifier.** A record in `test_metadata.json` containing adjacent *ni3 hao3* with a hao3→T2 injected error (case 1), or a *ba4 ba* record in the test split with correct T4 under Virtual_High (case 2). The scans show neither exists; for case 1, none exists in **any** split. An earlier metadata revision containing them would also overturn this; none is present in the repo.

---

### S2 — `passport.yaml` has lost every experiment declaration — `VERIFIED-BY-EXECUTION`

**Key inventory, current file vs every backup** (top-level YAML keys counted mechanically; literature entries = count of `citation_key`):

| file | mtime | top-level keys | lit entries | experiment_ids |
|---|---|---|---|---|
| `passport.yaml` (current) | 2026-08-18 11:13 | `literature_corpus` **only** | 37 | **NONE** |
| `passport.yaml.pre-mode3-revert.bak` | 2026-08-14 10:56 | + `experiment_intake_declaration`, `experiment_provenance` | 29 | STEP1-synthetic-corpus, STEP2-synthetic-training, STEP3-zeroshot-real, STEP4-calibration-efficiency, **STEP5-artifact-control** |
| `passport.yaml.pre-step5.bak` | 2026-08-13 16:57 | same three | 29 | STEP1–STEP4 |
| `passport.yaml.pre-pathfix.bak` | 2026-08-13 16:19 | same three | 29 | STEP1–STEP4 |
| `passport.yaml.pre-provenance.bak` | 2026-08-13 13:59 | `literature_corpus` only | 29 | NONE |

**Missing keys:** `experiment_intake_declaration` (whole block: `status: experiments_declared`, `declared_at: '2026-08-13T00:00:00Z'`, `declared_by: scholar`) and `experiment_provenance` (whole array: five entries, each with `repro_lock`, `planned_vs_executed`, `negative_results`, `known_limitations`).

**Last known-good state:** `passport.yaml.pre-mode3-revert.bak` (2026-08-14) — the only version holding all five experiment entries including STEP5. It is the most complete **but stale**: its STEP2 block declares `LoRA-HuBERT-Binary … 0.7023 ± 0.0026` and `LoRA-Wav2Vec2-CTC … 0.3877` with the collapse narrative ("it collapsed to macro-F1 0.3877 versus the baseline's 0.6106") — both since superseded (batch-1 rescore 0.7093 ± 0.0022; per-utterance W2V2 0.766). Restoring it verbatim would re-declare retracted numbers.

**Root cause (read from the code):** `tools/zotero_to_passport.py:133`:

```python
yaml.safe_dump({"literature_corpus": corpus}, handle, allow_unicode=True, sort_keys=True)
```

The script never loads the existing passport; it dumps a dict containing only the literature corpus, discarding every other top-level key on each run. The current file's mtime (2026-08-18 11:13) and 29 → 37 literature-entry jump identify the refs-expansion rebuild as the destroying run. `passport.yaml` is gitignored (`.gitignore:7`), so git status never surfaced the loss.

**Consequence:** the audit clause "check every claim against the evidence declared in passport.yaml" is currently unsatisfiable — nothing is declared. The C4 negative-results gate (blocking manuscript claims that contradict declared negative results) is disarmed. The eventual fix has two parts: make the script merge instead of overwrite, and rebuild the five declarations at the **current** verified numbers rather than restoring the stale backup.

**Falsifier.** A current file elsewhere in the repo carrying the experiment declarations and superseding `passport.yaml` (none found — repo root and `tools/` searched), or evidence the blocks were removed deliberately (nothing in memory-bank, the stage reports, or the script's docstring suggests that).

---

### S3 — Citation [3] (Laméris 2023) does not contain the Tone-2/interrogative claim — `VERIFIED-BY-EXECUTION`

**Manuscript (§1, para [9]):** "…Tone 2 is frequently confused by L2 learners with the interrogative intonation of non-tonal languages **[3]**." ([3] = Laméris, Li & Post 2023, *Language and Speech* 66, 974–1006.) §2.1 (para [32]) repeats the claim without a citation.

**Evidence.** Full text extracted from `References/files/627/Laméris et al. - 2023 - ….pdf` (114,605 chars). Search results: `interrogative` — **0 hits**; `question intonation` — 0 hits; `creak` — 0 hits. All 34 `rising` contexts and 17 `intonation` contexts inspected. The passage nearest the claim argues the opposite direction:

> "…the rising and falling tones may be relatively **easy** for Mandarin speakers because these could assimilate in a one-to-one fashion… the rising and falling tones resemble canonical rising (low-high) and falling (high-low) intonational tone types in Standard Southern British English (SSBE)."

Nothing in the paper asserts that L2 learners confuse T2 with question intonation. (The claim may well be true elsewhere in the literature — but not from this source.)

**Falsifier.** A supporting passage in Laméris under wording outside the probes (probed: interrogative, question, intonation, rising, "tone 2", T2, creak). The probe is a one-command re-run.

---

## 2. MEDIUM findings

### M1 — §4.2's "9.1-point synthetic-domain advantage" is a residue of the retracted HuBERT 0.702 — `VERIFIED-BY-EXECUTION` (arithmetic on the paper's own printed values)

Para [178]: "HuBERT-Binary's **9.1-point** synthetic-domain advantage over the Baseline shrinks to 3.7 points on real speech (0.459 vs. 0.422)."
Table 1 prints HuBERT 0.709 and Baseline 0.611: 0.709 − 0.611 = **0.098 → 9.8 points** (full precision 0.7093 − 0.6106 = 9.9). The superseded pre-rescore value reproduces the printed number exactly: 0.702 − 0.611 = 9.1. The same sentence's real-domain half is current (0.459 − 0.422 = 3.7 ✓); only the first half is stale.
**Falsifier:** any reading of printed v4.4 values yielding 9.1 — there is none.

### M2 — "Utterances: 1,934 (Test Set)" contradicts the split metadata: the test set has 1,935 — `VERIFIED-BY-EXECUTION`

Para [140] states 1,934. Evidence: `len(test_metadata.json) = 1935`; **zero** entries have empty `ref_tones` (so no drop-empty rule can explain 1,934); those 1,935 records sum to exactly the **24,965** tokens the same paragraph reports; `results/final_ted/recomputed_tables.json` independently records `"utterances": 1935`. Likely origin: 12,895 × 0.15 = 1,934.25 — an arithmetic estimate written instead of a count. (Note: `memory-bank/techContext.md` also carries 1,934 and should be corrected in the same pass.)
**Falsifier:** an evaluation path that excludes one utterance while retaining all 24,965 tokens — impossible, since excluding any utterance removes its ≥ 1 tokens.

### M3 — §1's "[1, 7]" do not support "too little to train modern Transformer-based architectures from scratch without severe overfitting" — `VERIFIED-BY-EXECUTION` on both full texts

Para [16]: "…four speakers and roughly four hours, too little to train modern Transformer-based architectures from scratch without severe overfitting **[1, 7]**."
- **[1]** Bu et al. 2025 (`References/files/601/`): `transformer` — 0 hits; `scarc` — 0 hits; `overfit` — 2 hits, both about the paper's own dropout layer ("dropout layer with a rate of 0.25 to mitigate overfitting"). A ResNet-Siamese paper; it makes no claim about corpus size vs Transformer training. (It is correctly used elsewhere: §2.2's Local-Weighted-Regression pitch-smoothing attribution matches its text verbatim.)
- **[7]** Wang et al. 2024 (`References/files/604/`): `overfit` / `scratch` — 0 hits; supports only the weaker "The **scarcity of Mandarin MDD datasets limits model training**" and that SSL pre-training helps "in scenarios of limited data availability."

The specific causal claim (4 h / 4 speakers → severe overfitting of Transformers trained from scratch) is attributed to sources that do not make it. [7] can support a softened sentence; [1] supports none of it.
**Falsifier:** passages in either PDF under wording outside the probes (overfit, transformer, scarc, scratch, limited, smooth, normaliz).

### M4 — §3 promises a supplementary document that does not exist — `INFERRED-FROM-COMPARISON` (claim vs repo contents; absence is establishable only by exhaustive search)

Para [59]: "Full mathematical derivations of the Source-Filter model, STFT, Phase Vocoder, MFCC pipeline, and SSL training objectives are **provided in the supplementary material**."
No supplementary file exists in `paper/` (full listing: manuscript versions and backups, the model paper, the SPL draft, the LaTeX template, the literature-review PDF) or anywhere else in the repo. If not produced before submission, the sentence is a dangling promise to reviewers.
**Falsifier:** a supplementary draft stored outside the repo (e.g., the Cowork folder). Only the user can confirm; nothing on this machine's copy contains it.

---

## 3. MINOR findings

### m1 — §4.1 quotes Baseline error P/R on a different seed basis than HuBERT in the same passage — `VERIFIED-BY-EXECUTION`

Para [163]: "Baseline: error-class Precision 43.4%, Recall 55.2%" — the **seed-42** values (`recomputed_tables.json`: 0.43351 / 0.55237). Para [164] gives HuBERT as **3-seed means with ±** (56.5 ± 0.4 / 65.6 ± 0.3 — matches `multiseed/hubert_batch1/`: 0.5651 / 0.6559, population ± 0.4 / 0.3). The 3-seed Baseline means are 43.5% / 55.2% (`multiseed/baseline/`: 0.4349 / 0.5521). Off by 0.1 pp with an unlabeled mixed basis.
**Falsifier:** none needed — both numbers are real; the defect is the unlabeled inconsistency. Quoting 43.5 ± 0.2 / 55.2 ± 1.1 resolves it.

### m2 — Conclusion's "recovers roughly two thirds of the raw collapse" understates the Baseline — `VERIFIED-BY-EXECUTION`

From the eight `results/efficiency/calibration/*.json` files: prior correction closes (0.4860 − 0.4131)/(0.5048 − 0.4131) = **79.5%** of the raw→oracle gap for the Baseline and (0.4868 − 0.4359)/(0.5112 − 0.4359) = **67.6%** for HuBERT. "Roughly two thirds" fits HuBERT only; the Baseline is nearer four fifths. Under any other referent (e.g., the synthetic→real drop: 0.073/0.198 = 37%), the phrase is further off, so raw→oracle is the charitable reading.
**Falsifier:** an intended referent under which both models land near ⅔ — none found.

### m3 — "the single Chadian-L1 speaker" (§3.4) conflicts with the paper's own L1 list and the cited source — `INFERRED-FROM-COMPARISON`

Para [62] says LATIC's speakers have "diverse L1 backgrounds (Russian, Korean, French, Arabic)" — which **matches the cited source**: the IEEE DataPort abstract for [11] states "their mother tongue (L1s) varies from Russian, Korean, French and Arabic." But LATIC's own `LATIC/Speaker.txt` gives speaker 0011's **nationality** as 乍得 (Chad) — and 0011 is the 18.96%-TER speaker that para [132] calls "the single Chadian-L1 speaker." Chadian is a nationality, not a language; per the source's own list, 0011's L1 is French or Arabic. Two paragraphs of the same paper use incompatible framings of the same speaker.
**Falsifier:** documentation establishing "Chadian" as the intended L1 label in LATIC — Speaker.txt and the DataPort abstract are the only records, and both contradict it.

### m4 — "[15]" cited for "Tone 3 … widely cited as the most difficult tone owing to its complex dipping contour" is a weak attribution — `VERIFIED-BY-EXECUTION`

Para [31] cites [15] (So & Best 2010). Full text (`References/files/623/`): `dipping` — 0 hits; `most difficult` — 0 hits. What it does say: "the pairs, Tone 2-Tone 3 and Tone 1-Tone 4, are frequently found to be difficult to discern for learners of Mandarin from non-tone languages." That supports T3-involving *pair* confusion in perception — not "T3 is the most difficult tone," nor anything about its dipping contour.
**Falsifier:** a passage in So & Best making the superlative claim — probed `tone 3`, `difficult`, `dipping`, `low-dipping`, `categor`; none does.

### m5 — Figure 6's caption quotes HuBERT on a different basis than the body text, unlabeled — `VERIFIED-BY-EXECUTION`

Caption [169]: "LoRA-HuBERT-Binary is intermediate (0.567/0.652)" — the **seed-42** values (0.5668/0.6522), consistent with the plotted seed-42 confusion matrix (the caption's FP counts 5,410 / 3,822 / 3,736 all reproduce from the seed-42 CMs in `recomputed_tables.json`). Body [164] uses the 3-seed means (56.5/65.6). Each is correct for its own referent; neither states its basis, and they differ in the third digit.
**Falsifier:** none needed — both values verified; the defect is the unlabeled inconsistency. One clause in the caption ("seed 42, as plotted") resolves it.

---

## 4. Suggested remediation order (no action taken)

1. **S1** — delete the case studies or replace them with real test-set tokens (a genuine Baseline/SSL-disagreement token can be selected deterministically, the same way Figure 1's pair was).
2. **S2** — fix `tools/zotero_to_passport.py` to merge instead of overwrite; rebuild `experiment_intake_declaration` + the five `experiment_provenance` entries at the **current** verified numbers (do not restore `pre-mode3-revert.bak` verbatim — it declares the retracted 0.7023 and 0.3877).
3. **S3, M1–M3, m1–m5** — small text edits.
4. **M4** — produce the supplementary document or delete the sentence.

---

## 5. Verified clean — full inventory

Everything below was recomputed from artifacts in this audit (not carried over from any prior report). `VERIFIED-BY-EXECUTION` throughout unless noted.

**Tables**
- **Table 1**: Baseline 65.0 ± 0.2% / 0.611 ± 0.001 / 0.486 ± 0.003 reproduces from `multiseed/baseline/metrics_seed{42,123,456}.json` (population std, matching the aggregate convention). HuBERT-Binary 74.5 ± 0.2% / 0.709 ± 0.002 / 0.607 ± 0.003 reproduces from `multiseed/hubert_batch1/` (batch-1, distinct checkpoint md5s recorded per seed). Wav2Vec2 78.77% / 0.7661 / 0.6952 over 24,830 tokens (99.5%) reproduces from `final_ted/recomputed_tables.json`. Footnote's 24,965/24,965 HuBERT coverage confirmed.
- **McNemar (§4.1)**: both tests exact to the printed digit — Baseline vs W2V2 χ² 1154.4592, p 4.817e-253, b/c 3,432/6,884 restricted to 24,830 decoded positions; Baseline vs HuBERT χ² 652.6390, p 5.959e-144, b/c 3,273/5,693 over 24,965 (`recomputed_tables.json → mcnemar`).
- **Table 2**: n = 5,102 intended-T2; 5.3 / 62.3 / 8.4 / 20.8 / 3.3% reproduce exactly (`recomputed_tables.json → table2`).
- **Table 3**: Baseline and HuBERT rows (all five columns, means and ±) reproduce from `multiseed/real/*.json` under population std; W2V2 50.76% / 0.4236 / 0.2035 / 0.1161 / 0.8250 @ 99.8% (33,729/33,788) reproduces from `real_latic/results_real_latic_ckpt_default.json`, whose `_provenance` pins checkpoint `lora_unfrozen/final_best`, adapter md5 `26b91c34…`.
- **Table 4**: all 22 cells (5 budgets × 4 arms + 2 zero-shot) reproduce from `efficiency/{baseline,hubert}/*.json`; run counts per cell match the coverage note exactly (12 baseline; 8 HuBERT at n ≤ 340, 6 at n = 680; borderline cell 0.5175 → printed 0.517).
- **Table 5**: all nine FPR deltas (+3.46/+4.95/−0.23; +5.03/+7.86/+8.09; −0.01/+2.82/+3.12) reproduce from `artifact_control/artifact_control_results.json` on exactly n = 17,470 tone-correct tokens; §4.4's C1 Macro-F1 drops (0.709→0.600 HuBERT; 0.608→0.557 Baseline) match.

**Statistics in prose**
- Calibration chain 0.413/0.436 → 0.486/0.487 → 0.505/0.511 (fold means over the 8 calibration JSONs), including the fold-0011 regression 0.483→0.453 with π_pool 3.85% and π_test 18.96%.
- Win/loss 32/60 and 22/38 recomputed pair-by-pair from the run files; exact binomial two-sided p = 0.699 and 0.418; HuBERT fold-0011 detail 12/13 finetune wins, 0.5613 vs 0.4970 at n = 680.
- Flag rates: Baseline 38.1% (3-seed mean 0.3811), W2V2 39.6%, HuBERT 34.9% (0.3485). Real-domain over-flagging 35–54% (35.1 / 43.1 / 54.2 from Table-3 P/R at TER 7.62%) = 4.6–7.1× — the abstract's "four to seven times" holds.
- §3.1 confusion-matrix claims all match `tone_confusion_matrix.json`: T→T4 largest off-diagonal for T1/T2/T3/T5 (0.0339/0.0338/0.0303/0.0399), T4→T1 0.0188, T3→T2 0.0141 smallest lexical confusion of T3 and less than half of T3→T4; neutral-tone error rate 11.03% highest.
- Full-row chi-square recomputed from `all_metadata.json` vs the LATIC matrix: χ² 6,650–58,365 per tone class → "p < 0.001 for all five" holds (values match the passport backup's 6,651–58,360).
- W2V2 validation curve 0.6034 → 0.6788 monotone over 10 epochs (`models/lora_unfrozen/checkpoint-5650/trainer_state.json`); abandoned seeds 123/456 decode 2,189 and 2,594 of 24,965 tokens = 8.8% / 10.4%.
- Corpus counts: 12,895 utterances; 169,565 syllables all splits; test 24,965 tokens, TER 30.02%; LATIC 33,788 syllables, pooled TER 7.62%, per-speaker TERs {2.86, 3.54, 5.14, 18.96}% (from calibration π_test × n); realized budget arithmetic 42–680 from n ∈ {50…800} × 0.85; class-weight ratio 2.33 = 70/30; δ example 0.76 at Δ = −3; frame/hop 93 ms / 23 ms at 22,050 Hz.
- Speaker profiles: metadata confirms exactly three (Huayan_Orig 0 st ×1.00; Virtual_Male −4.5 st ×0.9; Virtual_High +2.5 st ×1.05) — matching §3.2 and the §5 "+2.5 semitones" figure.
- §4.2 derived figures: majority-class accuracy 92.4%, majority-class Macro-F1 0.4802 ≈ 0.48; drops −0.189 / −0.250; real advantage 3.7 points (the 9.1 companion is M1).

**Figures and captions**
- All 7 embedded images hash-match their generated files: image1–6 ↔ `figures/fig{2,3,4,5,6,1}_*_v2.png`, image7 ↔ `synthetic_dataset/results/efficiency/data_efficiency_curve.png` (md5 identity). Caveat: hash identity to the on-disk Windows-rendered files; regeneration itself was not re-run (WSL rendering is environment-dependent and forbidden).
- Figure 1 caption verified against `all_metadata.json`: `0010_s0035_v04` (syllable 1 *nai3* intended T3 produced T3) vs `0010_s0035_v00` (only error = pos 0 T3→T2), both Virtual_Male −4.5 st ×0.9, 4 syllables.
- Figure 3 caption's two populations (169,565 all-splits vs 24,965 test) verified.
- Figure 6 caption's FP counts 5,410 / 3,822 / 3,736 and W2V2 0.611/0.806 verified (HuBERT basis note is m5).
- `figures/regenerate_figures_v2.py` reads the results JSONs (no hard-coded numbers found).

**Citations**
- All 39 references cited ↔ listed both ways; zero dangling; all "Section N.N" cross-references resolve against the 6/14 heading structure.
- Verified against local full text: **[6]** AISHELL-1 "over 170 hours … 400 speakers" (verbatim in the PDF; "178" appears zero times); **[4]** Li 2019 soft-target/ambiguity claims ("tone realizations are between two canonical tone categories… soft targets"); **[22]** ToneUnit "tone shift … correct base syllables but incorrect tones" (verbatim); **[19]** Guo 2023 Squeezeformer Mandarin-MDD gains; **[1]** Bu 2025 pitch-contour LWR smoothing/normalization (§2.2 use — the §1 use is M3).
- Verified against external sources (no local full text): **[14]** iCALL 142 h / 90,841 utterances / 305 speakers (ISCA archive + Speech Communication listing); **[33]** speechocean762 5,000 utterances / 250 speakers / five experts at sentence-word-phoneme level / free for commercial and non-commercial use (arXiv:2104.01378 abstract, verbatim); **[36]** Rosenberg 2019 "there remains a substantial gap … between recognizers trained on human speech [and] those trained on synthesized speech" while augmentation improves recognition (arXiv:1909.11699 abstract, verbatim).
- **[11]** LATIC L1 list "(Russian, Korean, French, Arabic)" matches the cited DataPort abstract word-for-word (the internal "Chadian-L1" tension is m3). **[26]** "Zhou Y" is the dblp-canonical author form. **[35]** Witt & Young GOP definition, **[37]** Saerens EM prior adjustment, **[38]** Lipton label shift, **[39]** Guo calibration, **[34]** Tobin domain randomization, **[32]** LoRA-Whisper language-extension claim — all consistent with their sources' content.
- Model/checkpoint facts: XLSR-53 24 layers / ≈317M; chinese-hubert-base 12 layers / ≈95M, 10k h Mandarin (WenetSpeech) — consistent with the released checkpoints.

**Honest-disclosure integrity (declared negative results still present in prose):** zero-shot sub-null collapse (§4.2), no-pretraining-benefit null with sign tests (§4.3), ≈0.51 oracle ceiling with label-noise qualification (§4.3), fold-0011 prior-correction regression (§4.3), C1 threshold fragility + confound disclosure (§4.4), the jitter label-correlated cue (§3.2/§5.2), single-seed W2V2 scoping (§5.2), unbalanced HuBERT LOSO grid disclosure (§4.3 coverage note).

---

*Audit performed in WSL over the repo copy; no model inference; no manuscript, passport, data, or figure files modified. Session record appended to `memory-bank/activeContext.md` (§ Session 2026-08-18 (later) — INDEPENDENT FULL AUDIT).*
