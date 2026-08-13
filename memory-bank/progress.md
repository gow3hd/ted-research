# Progress

_Last updated: 2026-07-19 (memory bank synced with supervisor remarks R1–R7 and submission plan v4 = Applied Acoustics; stale CSL/SPL references corrected in activeContext.md)._

## Done
- [x] Step_1: confusion-matrix extraction, 12,895-utterance synthetic corpus, χ² GoF validation, 252-dim features.
- [x] Step_2: Baseline CNN-LSTM (synthetic Macro-F1 0.611 ± 0.001, 3 seeds); W2V2-LoRA CTC (0.388, single seed — 2 of 3 re-runs collapsed); HuBERT-Binary (0.702 ± 0.003, 3 seeds; CM 13,630/3,840/2,655/4,840 = 30.02% test TER).
- [x] Step_3: zero-shot real LATIC (pooled Macro-F1: baseline 0.422 ± 0.003, W2V2 0.424, HuBERT-Binary 0.459 ± 0.019; real TER 7.62%, per-speaker 2.86/3.54/5.14/18.96%).
- [x] Step_4 COMPLETE: calibration floors (8 runs; raw ≈0.41–0.44 → pool-prior-corrected ≈0.486/0.487; oracle 0.505/0.511; fold-0011 correction hurts 0.483→0.453); full LOSO efficiency grid (baseline 4 folds × 3 seeds × 5 n; HuBERT all 4 folds every n — 3 seeds on folds 0010/0011, seed 42 on 0012/0013). Finding: scratch ≥ finetune at every aggregate budget (32/60, 22/38 matched pairs = parity); fold-dependent: 0010/0013 scratch 20/20, error-dense 0011 finetune 12/13.
- [x] Multi-seed reporting (42/123/456) for baseline + HuBERT-Binary, both domains.
- [x] Manuscript v4.3: HuBERT-Binary narrative integrated (old CTC-era claim replaced); Step 4 sections (§4.4, §6.7, Table 4, Fig 7); all consistency issues fixed (M1–M9 + Opus round); abstract reframed as diagnostic; figures 1/3/4/5 regenerated to match current results.
- [x] SPL letter (4-page condensation, 3 figs, 2 tables) — ready to port into IEEE template.
- [x] Venue analysis under SCIE/non-OA/zero-cost constraint; SPL-first plan; supervisor email drafted.
- [x] Memory bank corrected (the initial audit had read the stale `paper/` docx).
- [x] v4.3 docx verified in-hand (2026-07-12 evening): all Table 1–4 numbers match this memory bank; copied into repo `paper/`; new title confirmed ("Synthetic Mandarin Speech for Tone Error Detection: ...Artifact Overfitting and the Sim-to-Real Gap").
- [x] Supervisor length benchmark vs Pattern Recognition 155 (2024) 110672: body words ≈ parity; figs 7 vs 18, tables 4 vs 8 (not a real deficit — theirs padded); refs 31 vs 58 (actionable: grow to ~45 for full-length venue).

## In progress / user actions (updated 2026-07-13 — see SUPERVISOR REVISION CHECKLIST in activeContext.md, R1–R4 pending)
- [ ] R1: corresponding author → Hongjie Wan (manuscript + submission system; need his email/ORCID).
- [ ] R2: title revision — 3 candidates sent, awaiting his pick.
- [ ] R3: abstract rewrite to his 5-part arc (①prior developments ②their problems ③method framework ④component intro ⑤results).
- [ ] R4: number all section headings + fix dangling cross-refs (Section 1.1/4.1/6/6.6/6.7 currently point at unnumbered headings).
- [ ] R7: consolidate structure — 9 top-level/~30 subsections → ~6-7 top-level/≤14 subsections (model paper: 6/11). Abstract also shorten ~450 → ≤200 words (model: 137). Title: single clause, no colon, "based on" pattern.
- [ ] Venue: Applied Acoustics proposed (Q1, ~3.5 mo, non-OA); user to confirm lab hasn't used it since 2023 (do NOT search supervisor's publications).
- [ ] Expand references 31 → ~45.
- [ ] Elsevier submission package: title page, highlights, declaration of interests, cover letter (Editorial Manager, format-free initial submission).
- [x] ~~CSL plan~~ DEAD (lab 3-year rule). ~~SPL letter~~ DEAD (不用投letter). Letter draft + IEEE template retained, unused.

## Known issues / risks
- Negative/diagnostic result + 4-speaker corpus caps venue ceiling (SPL est. 25–35%; SpeechComm 50–60%).
- No artifact-balanced control run (vocoded-but-correct tokens) — flagged as future work; causal artifact claims hedged in text.
- Text-level overlap (synthetic corpus built from all 4 speakers' transcripts) disclosed in Limitations — biases toward finding a pretraining benefit, so the null is conservative.
- CORRECTED: the audit draft claimed synthetic test TER = 2.32%; actual is 30.02% (7,495/24,965, proven by the HuBERT-Binary confusion matrix). Injection λ=0.30 ↔ realized 30.02% via error-conditional row sampling (see §4.2).
- `figures/*.svg` stale (two generations old).
- ~~`paper/` held BOTH v4.3 and the stale May-25 docx~~ RESOLVED by the repo reorg: `paper/` now holds only v4.3 + retired SPL letter + LSP template + Literature Review PDF; all stale drafts live in `archive/`. Never read `archive/` docx files as current.
- Confirmed 2026-07-19: two more stale/unaudited duplicate locations exist *outside* this repo — `D:\Study\Backup of research\` (fully superseded, safe to archive) and `Final research\` root (the June–July revision trail behind v4.3, not yet triaged). See `activeContext.md` session 2026-07-19 and repo `CLAUDE.md`. Cleanup sequencing awaiting user decision.

## Evolution of decisions
1. CTC 5-class for both SSL → HuBERT binary head after blank collapse.
2. Single-seed → multi-seed (internal-review-driven).
3. Synthetic-only eval → + zero-shot real (Step_3) → + calibration decomposition + LOSO label-efficiency (Step_4).
4. Narrative: "baseline beats SSL" (v1) → "nothing transfers" (v3) → "collapse = fixable miscalibration + near-null discrimination; synthetic pretraining buys no head start" (v4.3, final).
5. Venue: CSL/IOP drift → SPL-first + Speech Communication fallback (supervisor: SCIE only, non-OA, no fees).
