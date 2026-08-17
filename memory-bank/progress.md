# Progress

_Last updated: 2026-08-17 (**MOTIVATION REFRAMED + STAGE 3 COMPLETE** — the paper's premise changed:
§1 argued annotated L2 Mandarin data *does not exist*; the truth is it exists (iCALL 142 h/305 spk)
but is **not openly distributed**, while the open alternative LATIC has 4 speakers. 8 sites reframed
to inaccessibility at field level; two further factual errors fixed in the same argument
(§2.1's false "orders of magnitude smaller than AISHELL-1"; §1's "thousands of hours" AISHELL
exemplar → "over 170 hours" per the cited PDF, where "178" appears zero times). Abstract 193 w.
Prior same-day: (**STAGE 3 COMPLETE** — DA + five-seat panel (R2 on DeepSeek, #540) +
blind editorial checkpoint all run; decision **major_revision**, cross-model AGREEMENT; 16-item
roadmap in `Stage3_Review_Report.md` at repo root; Stage2.5 report got its withdrawal banner + 11
inline markers. New confirmed defect: §1's iCALL "few hours" claim (iCALL = 142 h). Manuscript NOT
edited. Next: apply roadmap, R1, R2, refs 31→45). Prior: 2026-08-16 (**STAGE 2.5 GATE PASSES** vs v4.4; figures renumbered + PNGs/script renamed; provisional title in place; Stage 3 payload built, not sent. Next: dispatch the panel on approval). Prior same-day: (**R4 RESIDUALS CLEARED**, 6/6 actioned; Figure 6 order + a new para-159 contradiction pending decisions. Next: Stage 3 entry). Prior same-day: (**R3 COMPLETE** — abstract 401 -> 191 w, 5-part arc; Fig 5 caption corrected; "training instability" removed as a false claim; retraction sweep CLOSED. Next: R1 author block, R2 title). Prior same-day: (**R4 COMPLETE** — headings numbered, 7 cross-refs redirected, tables verified in order; 6 residuals logged in activeContext. Next: R3 abstract). Prior: 2026-08-15 (R0 IN PROGRESS — **`paper/..._v4.4.docx` is now the working manuscript**, v4.3 canonical/untouched; S12, S10, S6, S9 and the 0.702→0.709 sweep applied; S7/S8 blocked, Figures 4+5 need regeneration. See activeContext.md § R0 STARTED). Prior same-day: Stage 2.5 CLOSURE: HuBERT multi-seed rebuilt at batch 1; unstamped triage; Mode 4 resolved; gate FAIL/BLOCKED on editing, 12 SERIOUS / 22 MEDIUM / 12 MINOR (#12 = handcrafted-robustness claim, found 2026-08-15). Earlier same-day: §1.4 reframing drafted, artifact-overfitting bullet to be DROPPED, calibration decomposition becomes headline; neither applied to the docx yet). Prior: 2026-08-14._

## Done
- [x] Step_1: confusion-matrix extraction, 12,895-utterance synthetic corpus, χ² GoF validation, 252-dim features.
- [x] Step_2: Baseline CNN-LSTM (synthetic Macro-F1 0.611 ± 0.001, 3 seeds); W2V2-LoRA CTC (**0.388 INVALID → 0.7661**, single seed; the 2 non-42 re-runs were abandoned at epoch 1, not completed-then-collapsed); HuBERT-Binary (**0.7093 ± 0.0022**, 3 seeds batch-1; CM 13,630/3,840/2,655/4,840 = 30.02% test TER).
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
- [~] **R2: PROVISIONAL TITLE IN PLACE 2026-08-16** — "Tone error detection based on empirically
  guided synthetic speech" (candidate #1), with a marker paragraph beneath it. The old title asserted
  the rejected artifact-overfitting finding. **Swap in the supervisor's pick and delete the marker
  paragraph when it arrives.** Still awaiting his choice.
- [x] **R3 DONE 2026-08-16** — abstract **401 -> 191 words** (cap 200), 11 sentences, 0 citations,
  Song's 5-part arc one part per block. Also fixed in the same pass: **Figure 5's caption** (the old
  one was INVERTED — it called W2V2's false-positive count "extreme" when W2V2 has the FEWEST and
  the CNN-LSTM the MOST) and the **false "training instability" claim at all four assertive sites**
  (paras 128, 139, 218, 220); the reported W2V2 run rose monotonically 0.6034 -> 0.6788 over ten
  epochs, while seeds 123/456 were halted after ONE epoch. **Retraction sweep CLOSED.** Details and
  the superseded plan in activeContext.
- [x] ~~R3 plan drafted 2026-08-16~~ superseded by the line above.
  Current abstract = paragraph [4], **401 words / 11 sentences / 0 citations**; model = **137 w /
  6 sentences / 0 citations**, one arc part per sentence. Target **194 w** (cap 200), budget
  (1) 20 / (2) 24 / (3) 30 / (4) 32 / (5) 88.
  **Not a trim — two components must be ADDED while cutting:** the abstract has **no part (1)** at
  all (it opens on the problem), and the **artifact-matched control is absent** (it post-dates the
  abstract). **The narrative also inverts:** W2V2's 0.388 collapse / "precision ~0.30" / "less
  artifact-dependent" are all retracted — W2V2 is the STRONGEST synthetic model at 0.7661, and the
  hook becomes the calibration decomposition. Full sentence-by-sentence map and per-part budget in
  activeContext, section R3 PLAN.
  **Fix Figure 5's caption in the same pass** — it and the abstract are the only two surviving
  instances of the retracted artifact-overfitting framing.
- [ ] **R0 (NEW, runs BEFORE R7) — numeric & claim corrections. IN PROGRESS 2026-08-15.**
  DONE: S12 (8/10 sites), S10, S6, S9, 0.702→0.709 sweep. 17 edits in v4.4.
  DONE 2026-08-15 (later): **S7** (Table 2 → n=5,102 / 5.3-62.3-8.4-20.8-3.3, T5 column added);
  **artifact control ADDED** (Methods Phase V + Results subsection + Table 5, own §1.4 bullet
  pending R7); **figures script rewired** to read the results JSONs — it had hard-coded every
  metric and used a dead sandbox path, so it could never have regenerated anything correct.
  **S8 DONE 2026-08-15** (Windows run completed; both tests reverse the published direction,
  n₀₁ > n₁₀ favouring the SSL models — §6.2 prose rewritten, not renumbered). Figures
  regenerated from canonical data and verified. **R0 IS COMPLETE.**
  **S3 and S11 DONE 2026-08-15 — R0 IS FULLY CLOSED.** S3: §4.1 now states the real pattern
  (T4 is the dominant attractor for T1/T2/T3/T5); the memory bank's own "T3→T2 is the
  smallest off-diagonal" was itself imprecise (T3→T5 = 0.0087 is smaller). S11: cross-arm
  variance claim dropped, ~3x fold weighting + non-comparable ± added to the Coverage note.
  Carried into R7 by plan: S1/S2/S4 (citations) and S5 (§1.4); abstract to R3.
  DEFERRED BY DESIGN: abstract [4] → R3; §1.4 [25] → R7; Lit Review S2/S4 → R7.
- [x] **R4 DONE 2026-08-16** — all 20 content headings numbered `1.` / `2.1.` (Song et al.'s
  exact format, read from the PDF); back-matter left unnumbered. Retitles applied: Literature
  Review -> **Related Work**, Results and Detailed Analysis -> **Results**. All 7 dangling
  cross-refs redirected (1.1->1, 6.6->4.2 x2, 6->4, 4.1->3.1, 6.7->4.3 x2); zero remain.
  **Table renumbering sweep: no change required** — captions already run T1..T5 in document order.
  Integrity: 414 `<w:p>`, 5 tables, 7 images, 36 OMML objects all preserved; difflib shows exactly
  the 27 intended edits. Backup at `paper/..._v4.4.pre-R4.bak.docx`.
  **6 residuals logged** (activeContext, section R4 RESIDUALS) — #1 is Figure 5's caption, which
  still carries the retracted "signature of Artifact Overfitting" claim against a figure that was
  regenerated in R0; it is the last instance outside the abstract. Fold into R3.
- [x] **R7 DONE 2026-08-15** — v4.4 is 6 top-level / 14 subsections / 0 subsubsections
  (Intro 0, Related Work 2, Method 6, Results 4, Discussion 2, Conclusion 0). Theoretical
  Framework and Experimental Setup absorbed into Method; Qualitative Analysis absorbed into
  Discussion. S2/S4 consumed; 5-bullet §1.4 applied. Post-R7 sweep: 0 retracted strings.
- [ ] ~~R7: consolidate structure~~ — 9 top-level/~30 subsections → ~6-7 top-level/≤14 subsections (model paper: 6/11). Abstract also shorten ~450 → ≤200 words (model: 137). Title: single clause, no colon, "based on" pattern.
- [ ] Venue: Applied Acoustics proposed (Q1, ~3.5 mo, non-OA); user to confirm lab hasn't used it since 2023 (do NOT search supervisor's publications).
- [ ] Expand references 31 → ~45. **Method decided 2026-08-14:** add each new reference to Zotero
  with its PDF attached, then rebuild `passport.yaml` via `tools/zotero_to_passport.py` — routing
  every addition through the deterministic existence gate + `ARS_CLAIM_AUDIT` against local
  sources, matching the coverage of the existing 29. No grounded cross-model API will be set up
  for this.
- [ ] Elsevier submission package: title page, highlights, declaration of interests, cover letter (Editorial Manager, format-free initial submission).
- [x] ~~CSL plan~~ DEAD (lab 3-year rule). ~~SPL letter~~ DEAD (不用投letter). Letter draft + IEEE template retained, unused.

## Known issues / risks
- **RESOLVED 2026-08-14:** the "Table 3 W2V2 row is untraceable" finding is WITHDRAWN. Table 3's
  0.4236 @ 99.8% reproduces exactly on the default checkpoint; 0.2864 was a degenerate re-run
  reached via Step_3's asymmetric `--seed` flag. Passport reverted. The "sim-to-real collapse
  strengthens" conclusion is dead.
- **RETRACTED 2026-08-14:** Table 2's T2→T4 attractor. Correct alignment gives 62.3% decoded
  correctly to T2, 20.8% to T4. Must come out of the contribution framing — with the recall trap
  also gone, two of three indirect lines for artifact overfitting no longer exist.
- **RESOLVED 2026-08-15 (complete):** HuBERT-Binary batch-composition dependence. All three
  seeds re-decoded at batch 1, stamped, and rescored: 0.7094 / 0.7119 / 0.7064. **VERIFIED
  3-seed aggregate 0.7093 ± 0.0022 — quotable, DO-NOT-QUOTE lifted.** Published 0.702 ± 0.003 superseded: the bias was a near-uniform LEVEL shift
  (+0.006–0.008), the spread was already about right. `08_recompute_tables.py --emit-multiseed`
  and variant precedence in `08_aggregate_seeds.py` implement this; `aggregate_summary.json`
  now carries a single variant, no MIXED flag, and all three legacy records under `_superseded[]`.
  Step_3's real-LATIC HuBERT numbers were never affected (batch 1 throughout).
- **MEASURED, now an EDITING task (2026-08-15):** `group_by_length=True` scrambled the saved SSL
  prediction files, invalidating Table 1's W2V2 row, Table 2 and BOTH McNemar tests. All three
  have been recomputed under utterance-keyed alignment (W2V2 0.7661 @ 99.5%; Table 2 62.3% T2 over
  n=5,102; McNemar p=5.96e-144 and p=4.8e-253). Nothing further to run — the corrections now have
  to reach the manuscript (stage R0).
- **RETRACTED 2026-08-14 (late) — do not act on this:** the claim that `lora_unfrozen/final_best`
  was missing trained weights for the two "unfrozen" encoder layers. Those layers were never
  trained — `get_peft_model()` re-freezes every non-LoRA parameter — so the checkpoint is COMPLETE
  and **no retrain is needed**. Table 1's W2V2 re-decode (0.7661 @ 99.5%) IS the trained model and
  is quotable. What survives is a Methods misstatement (SERIOUS #10).
- Negative/diagnostic result + 4-speaker corpus caps venue ceiling (SPL est. 25–35%; SpeechComm 50–60%).
- ~~No artifact-balanced control run~~ EXECUTED 2026-08-13 (STEP5, `results/artifact_control/`): C0 FLAT, C1 EQUIVOCAL (+5.03/+7.86/+8.09 pp), C2 FLAT. C1's EQUIVOCAL verdict turned on 0.03 pp above the FLAT boundary — threshold fragility must be disclosed. Pre-registered wording constraints for §1.4/§6.5/§8.3 are IN FORCE.
- Text-level overlap (synthetic corpus built from all 4 speakers' transcripts) disclosed in Limitations — biases toward finding a pretraining benefit, so the null is conservative.
- CORRECTED: the audit draft claimed synthetic test TER = 2.32%; actual is 30.02% (7,495/24,965, proven by the HuBERT-Binary confusion matrix). Injection λ=0.30 ↔ realized 30.02% via error-conditional row sampling (see §4.2).
- **Figures 4 and 5 are STALE and load-bearing (found 2026-08-15).** Both PNGs render the invalid
  W2V2 numbers: Fig 4 plots the 0.388 collapse; Fig 5's top-right panel is the W2V2 confusion matrix
  built from misaligned predictions, and its caption calls that panel the signature of artifact
  overfitting. Fig 4's caption was corrected in v4.4; **Fig 5's caption was deliberately left alone**
  so caption and image do not drift apart — regenerate both together, then fix the caption.
- `figures/*.svg` stale (two generations old).
- ~~`paper/` held BOTH v4.3 and the stale May-25 docx~~ RESOLVED by the repo reorg: `paper/` now holds only v4.3 + retired SPL letter + LSP template + Literature Review PDF; all stale drafts live in `archive/`. Never read `archive/` docx files as current.
- Confirmed 2026-07-19: two more stale/unaudited duplicate locations exist *outside* this repo — `D:\Study\Backup of research\` (fully superseded, safe to archive) and `Final research\` root (the June–July revision trail behind v4.3, not yet triaged). See `activeContext.md` session 2026-07-19 and repo `CLAUDE.md`. Cleanup sequencing awaiting user decision.

## Evolution of decisions
1. CTC 5-class for both SSL → HuBERT binary head after blank collapse.
2. Single-seed → multi-seed (internal-review-driven).
3. Synthetic-only eval → + zero-shot real (Step_3) → + calibration decomposition + LOSO label-efficiency (Step_4).
4. Narrative: "baseline beats SSL" (v1) → "nothing transfers" (v3) → "collapse = fixable miscalibration + near-null discrimination; synthetic pretraining buys no head start" (v4.3, final).
5. Venue: CSL/IOP drift → SPL-first + Speech Communication fallback (supervisor: SCIE only, non-OA, no fees).

## Provenance instrumentation (2026-08-14)

- **DONE:** all 28 `write_results` sites across `code/Step_1..Step_5`, `08_aggregate_seeds.py`,
  `make_hubert_seed42_metrics.py`, and `script_X/02_Generate_Eval_Label.py` carry checkpoint
  (path + md5), seed, batch_size and group_by_length — or an explicit `*_note` saying why a field
  does not apply. Static AST audit: 28 sites, 0 unexplained gaps.
- **DONE:** `code/provenance.py` gained `input_fingerprint()` — hashes an input results file and
  copies its upstream `_provenance` forward, so scorers/aggregators (which load no weights) still
  chain back to the checkpoint. Verified end-to-end through the real `08_aggregate_seeds.main()`.
- **OPEN (the actual gap):** instrumenting a script does not stamp files already written.
  **263 of 265 on-disk results artifacts are unstamped**, including everything behind Table 4 and
  §6.7. `recomputed_tables.json` is among them — it predates its own script's stamp.
- **NEXT (cheap, safe, inference-only — no retraining), priority order (recount 2026-08-15:
  271 artifacts, 10 stamped, 261 unstamped):** (1) seed-42 HuBERT batch-1 re-decode — 1 pass,
  unblocks the VERIFIED 3-seed aggregate; (2) 8 calibration runs — Table 4 + §6.7, the new
  headline; (3) artifact_control — now the only surviving artifact-overfitting evidence;
  (4) 8 zero-shot LOSO runs; (5) 9 real-domain Table 3 files; (6) baseline Table 1 row;
  (7) efficiency aggregate. Full table in `activeContext.md` § Session 2026-08-15 (later).
  PowerShell/Windows only — WSL lacks librosa/transformers/peft.
- ~~**DO NOT restamp yet:** `multiseed/aggregate_summary.json`~~ — DONE 2026-08-15 via variant
  precedence: the legacy padded records are superseded rather than certified, and every exclusion
  is recorded in `_superseded[]`. Still MIXED until seed 42 is re-decoded.
- **NEW BLOCKER (Table 4):** the HuBERT LOSO grid is unbalanced — spk0012/0013 have seed 42 only
  (spk0011 too at n=680). Cross-model Table 4 comparison is 12 balanced vs 6 unbalanced runs.
  See `techContext.md`.
