# Progress

_Last updated: 2026-08-22 LATE (**REFERENCE-ORDER SWEEP DONE · PASSPORT 44/0 · PREPRINT AUDIT HOLDS** — all 47 references renumbered into first-citation order, **245 inversions -> 0** (the recorded 181/741 was measured at 39 refs; re-measured at 47 before acting). Reference entries moved as whole `<w:p>` elements so every title hyperlink `r:id` travelled with its entry; `word/document.xml` is the ONLY changed part in either docx, all 7 media parts and the rels byte-identical, so the gate's figure-hash verdict is provably unaffected. **The supplementary cites 5 references and was renumbered in lockstep — no gate reads it, so any future citation edit must touch BOTH documents.** 47/47 cited, no dangling, no uncited; body words unchanged at 13,522; the sweep is idempotent and `tools/reference_order_sweep.py` is now a standing checker. **EVERY `[n]` IN THIS FILE AND EVERY EARLIER RECORD USES THE OLD NUMBERING** — translation table in `activeContext.md` § ADDENDUM (fifth). Passport rebuilt against the cleaned 44-item Zotero export: **accepted 44 / rejected 0**, `rejection_log.yaml` empty for the first time, declarations byte-equal, both validators exit 0, stale ToneUnit corpus entry gone. Preprint audit HOLDS: zero `preprint` itemTypes; the single arXiv-DOI record (wav2vec 2.0) is cited as the published NeurIPS version. **Corpus accounting complete — 44 in corpus + [37] Piper and [38] librosa exempt as software artifacts + [47] L2-GEN missing from Zotero = 47; [7] LATIC is INSIDE the corpus, not outside.** One residual OPEN: [34] Hilmes still cites `arXiv:2407.17997` where published ISCA pp 46-50 exist; diff drafted, not applied. Prior: 2026-08-22 (**SUPPLEMENTARY SPLIT · SOURCE POLICY · [22] SWAP · PASSPORT REBUILD** — S1–S11 supplementary created and the R6 overshoot settled at 1.47× (body 13,522); peer-reviewed-only constraint in CLAUDE.md; the one preprint-only reference replaced by Zhu 2020 with its hyperlink target; passport 42 accepted / 4 rejected, declarations intact, 41 of 47 references covered. Gate PASS 6/6 throughout. Prior: 2026-08-21 (**LITERATURE-POSITIONING AUDIT REMEDIATED** — the audit sat untracked since 08-19; committed at `1899f7a2`, remediated at `317799f8`, merged to master. 12 of 13 edits applied; refs **39 -> 47**. All three SERIOUS findings closed: **LP-1** OMPAL cited [40] and the motivation adjusted (46 French-L1 speakers, 2.9 h, per-character binary tone correctness, no download location in the publication; its Table 1 lists iCALL as not open-source, corroborating our access framing); **LP-2** ref [7] now cited in §5.1 as evidence for the covariate-shift alternative (trained on AISHELL-1, evaluated on LATIC, precision 0.109-0.113 at recall 0.912-0.937 across every system, explicitly flagged as not like-for-like); **LP-3** Korzekwa [41] cited in BOTH directions, including the +11.5% AUC augmentation benefit that cuts against our null. **Sources re-verified from full text, and the audit was wrong twice** — OMPAL's panel is four experts with three scoring each utterance, and Korzekwa's real AUC range is 0.686-0.749 not 0.834. **LP-6 MEASURED on Windows/CUDA, not disclosed — ALL 13 EDITS APPLIED, GATE PASS 6/6.** `tools/recover_scores.py` reproduced every published metric to 1e-6 before reporting, and held ROC-AUC invariance to <1e-8. **ROC-AUC 0.530/0.539 (near chance, no fold reaches 0.56); PR-AUC 0.084/0.089 within 0.04 of the no-skill line in all 8 cells; ECE 0.409→0.145 and 0.395→0.137; Brier 0.260→0.097 and 0.246→0.096.** Calibration improves ~2.8x while discrimination cannot move at all, so "calibration, not capability" is now measured rather than asserted, with the oracle bound kept alongside. Posteriors persisted; refs 47/47 cited. **§5.1 compressed 1,552 -> 1,400 words** for redundancy: the artifact account was retracted FIVE times, [210]+[211] merged, and a claim inconsistency fixed ('every' -> 'nearly every' budget, matching §4.3). **GATE FIX: `check_citations` scanned the reference list too, so every entry cited itself and the `uncited` arm could never fire** — it had always passed vacuously; now split and validated both ways. Gate 5/6, both non-PASSes expected: citations pending EDIT 9, structure only vs the deliberate-edit baseline (parts/tbl/drawing/hyperlink all identical). Net body **+1,327 words — R6 overshoot materially worse, still unresolved**.) Prior: 2026-08-18 (**INDEPENDENT AUDIT REMEDIATED — 3 SERIOUS / 4 MEDIUM / 5 MINOR ALL CLOSED.**
Every finding re-verified against the artifacts before editing; all 12 reproduced. **S1:** both §5
case studies described utterances absent from the test set (one absent from the whole corpus) —
replaced with real, id-named tokens `0012_s0099_v03` and `0011_s0045_v03`, selected by a
deterministic rule now shipped as `code/Step_2/10_select_case_studies.py`; the Baseline's per-token
predictions had **never been persisted**, so `code/Step_2/09_dump_baseline_predictions.py` was added.
**GATE CLOSED same day:** the dumps were re-run on Windows/CUDA and reproduce the selection exactly
(230/602 filters, 171/418 pools, same winners and alternates); CPU vs CUDA agree on all 24,965
tokens at batch 1 and on all but one at batch 32, and the CPU diagnostics are deleted. Both ids and
the full selection rule are now declared in the passport under STEP2. **S2:** `passport.yaml` had lost all five experiment
declarations to an adapter that dumped only `literature_corpus`; rebuilt at CURRENT numbers (21
assertion-guarded corrections — HuBERT 0.7023→0.7093, W2V2 0.3877→0.7661 and 0.2864→0.4236, recall
trap + T2→T4 negative results deleted) and moved to a **git-tracked** source
`tools/experiment_declarations.yaml` + `tools/merge_declarations.py`; adapter merge verified
end-to-end; `check_experiment_provenance.py` OK. **S3:** Laméris fixed at both sites, with the
four-way account of why it fell through recorded (bundled finding closed on one limb; re-citation
[3]→[15] without probing [15]; citation deleted instead of claim; recorded probe never re-run).
**M1** 9.1→9.9, **M2** 1,934→1,935 (docx + techContext), **M3** [1] dropped/[7] narrowed, **M4**
supplementary promise removed, **m1-m5** all bases labelled. Gate re-run PASS: w:p/tbl/drawing/OMML
all unchanged, 7 image hashes identical, refs [1]-[39] clean both ways, 9 retired strings at zero.
Backup `.pre-audit-fixes.bak.docx`. Body +384 words.) Prior same-day: (**FIGURES CLOSED — all 7 hash-verified against their generated sources; Figs 1+3 ported into `regenerate_figures_v2.py`; Fig 4 labels corrected; stale Figs 5+6 (which still showed W2V2 0.388 and P=0.295/R=0.744) replaced. NEW DEFECT FOUND AND FIXED: caption [58] asserted a T3->T2 error in `0010_s0368_v01`, which contains none — a false claim that survived Stage 2.5, 3 and 4.5 because none of them opened the metadata. Captions [58] and [74] rewritten; gate re-run PASS.** Prior same-day: (**STAGES 4 + 4.5 COMPLETE — decision minor_revision, cross-model AGREEMENT.** Refs 32->39 applied ([33]-[39], all verified vs primary sources); all 16 Stage-3 roadmap items closed (audit found 4/8/11 silently open — the 08-17 'items 1-11 DONE' claim was wrong); R2-DeepSeek re-check: W1-W7 all addressed, D2 block->pass, F2 cleared; fresh DA answered **'No'** on contribution survival (verbatim in `Stage45_Review_Report.md`; adjudicated contingent — it ignored the calibration decomposition; blind checkpoint independently ruled the contribution survives, minor_revision/medium vs committed minor_revision/high). 9 same-day fixes from DA triage + checkpoint drivers + 2 own-insert catches. Gate re-run PASS. Abstract 196 w, body 11,455 (same-method). Backup `.pre-refs.bak.docx`. **Remaining: all administrative** — R1 author block, R2 title (marker still in docx), refs ->~45, Elsevier package + ref-order sweep, lab-venue confirmation.) Prior same-day: (**PASSPORT REBUILT 29 -> 37, ARS SCHEMA CHECK PASSES** — user's Zotero step landed; `zotero_to_passport.py` accepted 37 / rejected 0 (+8, -0); schema check clean on both YAMLs. 8 citation-insertion diffs DRAFTED AND SHOWN, **not yet applied** — refs 32 -> 39, numbering [33]-[39] in first-citation order. Two flags: (a) LoRA-Whisper and speechocean762 have NO PDF attached, so their `source_pointer` is a URL not `file://`; (b) my own `Refs_Expansion_Candidates.md` had Lipton's pages WRONG (3128-3136) — PMLR v80 says **3122-3130**; the Zotero record was correct, file fixed in place. Env: the schema checker needs `ruamel.yaml` and **exits 0 even on errors — judge by stdout**. Next: apply the 8 diffs on approval, then Stage 4.5. Prior: 2026-08-17 (**ROADMAP BATCHES A+B APPLIED** — IL-MEDIUM-1 closed via new ref [32] LoRA-Whisper (claim narrowed to what it shows); §5.1 now names covariate shift and label-noise ceilings as undiscriminated alternatives; a 4th Mode-5 residue found and fixed at [209] ("catastrophic false positive rate" contradicted [208] and the CMs); sign tests p=0.699/p=0.418 added; "from scratch"->precise at 5 sites; epistemic/aleatoric misuse fixed at 5. **S1 VOID — the .bib was always correct, 8th referent-before-defect instance.** Refs 31->32, abstract 192 w. Next: refs ->~45 + Zotero/passport for [32]. Prior same-day: (**MOTIVATION REFRAMED + STAGE 3 COMPLETE** — the paper's premise changed:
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
- [~] **Expand references 31 → ~45 — IN PROGRESS 2026-08-17. At 32; 8 verified candidates ready.**
  `Refs_Expansion_Candidates.md` (repo root) holds the full table: verified pages, DOIs, and the
  specific citation site each one fills. [32] LoRA-Whisper is ALREADY cited in §2.2 but still owes its
  Zotero entry. ~~**BLOCKED ON THE USER'S ZOTERO STEP**~~ **UNBLOCKED 2026-08-18: Zotero step DONE; passport
  rebuilt 29 -> 37 (accepted 37 / rejected 0), ARS schema check PASSES, 8 citation diffs drafted and
  shown (refs 32 -> 39, numbered [33]-[39]) — awaiting approval to apply.** Original instruction kept: add each with PDF attached, export
  **BetterBibTeX JSON** (not `.bib`; only BBT carries attachment paths for `source_pointer`) to
  `References/zotero.json`, then I run `tools/zotero_to_passport.py` + the ARS schema check and insert
  the citations as diffs. Highest-value entry: **Saerens et al. 2002** — prior correction is the
  paper's headline method and currently has NO methodological citation at all.
  Original method note, unchanged: **Method decided 2026-08-14:** add each new reference to Zotero
  with its PDF attached, then rebuild `passport.yaml` via `tools/zotero_to_passport.py` — routing
  every addition through the deterministic existence gate + `ARS_CLAIM_AUDIT` against local
  sources, matching the coverage of the existing 29. No grounded cross-model API will be set up
  for this.
- [ ] Elsevier submission package: title page, highlights, declaration of interests, cover letter (Editorial Manager, format-free initial submission).
  - [x] ~~**Figures 1 and 3 are UNREPRODUCIBLE**~~ **CLOSED 2026-08-18** — both ported into `figures/regenerate_figures_v2.py`, regenerated on Windows, re-embedded and hash-verified. The figures-from-code rule now holds for all seven figures. Porting Figure 1 exposed a FALSE CAPTION (see below).
  - [x] **Verify embedded figure hashes** — **ALL 7 MATCH as of 2026-08-18.** Re-run this check at packaging: regenerating a PNG does NOT update the .docx, and figure rendering is environment-dependent (Windows only).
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

## Statistics audit (2026-08-18/19)

- **DONE 2026-08-18:** Findings 1, 2, 4 and the McNemar caveat remediated in v4.4 — 17 edits,
  6-check integrity gate re-run PASS, abstract within the 200-word R3 budget.
- **DONE 2026-08-19:** **Finding 3 (effective-prior over-correction) MEASURED AND CLOSED** on
  Windows/CUDA, both arms. π_eff 0.5000/0.4997 vs the 0.30 assumed; over-correction factor 2.333;
  at the correct prior error recall falls to 0.0020 (Baseline) / 0.0071 (HuBERT) and macro-F1 to
  0.4808 / 0.4815, i.e. +0.001/+0.002 over the majority-class null. `raw` identical in both
  columns. Canonical π=0.30 artifacts restored and re-verified. **All 10 audit findings are now
  settled;** 6, 8, 9, 10 stay accepted-unremediated by choice.
- **DONE 2026-08-19: A+ APPLIED — the statistics audit is CLOSED.** π=0.30 kept as published;
  **§3.4's misdescription of [37] fixed** (Saerens divides by the classifier's embedded prior, the
  code divides by the corpus rate — [37] was vouching for a procedure the code does not perform);
  **§4.3 carries the sensitivity passage**, every value computed from
  `tools/finding3_pi050_measurement.json` at write time. Excess over the mean per-fold null falls
  +0.006→+0.001 (Baseline) and +0.007→+0.002 (HuBERT) against +0.025/+0.032 for the oracle, and
  **three of eight cells reach error-F1 exactly 0.0** (two are exactly the all-negative predictor;
  the third flags 11 tokens, all false positives). **Gate re-run: PASS 6/6.** +246 body words.
- **DONE:** sweep rebuilt as `tools/sweep_pi050_diagnostic.py` (in-memory overrides, permanent
  stamped output, fail-closed without CUDA) + `tools/finding3_summarise.py` (git-tracked summary).
  `measure_effective_prior.ps1` rewritten to drive them; it no longer patches the canonical script
  or overwrites canonical results. **`tools/integrity_gate.py` (NEW)** — the 6-check gate was
  previously throwaway scratch scripts and could not actually be re-run; it is now committed and
  reusable at packaging. `tools/compare_calibration_prior.py` deleted (superseded).
- **DONE 2026-08-22: FINDING 3'S FALSIFIER RUN — THE AUDIT IS NOW CLOSED ENTIRELY.**
  `tools/falsify_effective_prior.py` recovered the posteriors on the SYNTHETIC test split (the
  population the falsifier is specified on). Both controls passed 24,965/24,965 tokens.
  π̂_eff 0.4951/0.4997 against analytic 0.5000/0.49969. **Load-bearing evidence is calibration:**
  deweighting at 0.30 leaves ECE at/above raw (+0.0002 both arms); at π_eff it improves 15.3× and
  8.9×. §3.4's "implies" and §4.3's "implied by the training objective" upgraded to measured
  claims; gate PASS 6/6; body 14,153→14,215. **`pi_eff_hat_mean` and `pi_eff_hat_ml` are the same
  estimator — never cite their agreement as corroboration.** The raw mean alone could not have
  decided it (Jensen: a fixture at embedded prior 0.50 measures 0.4263).
- **DONE:** `tools/measure_effective_prior.ps1` now forces UTF-8 on child processes and checks
  `$LASTEXITCODE` per fold. The 📊 emoji in `Step_2/01_train_baseline_model.py` had crashed the
  Baseline arm under cp1252 when PowerShell captured stdout, silently. **20 non-venv scripts carry
  156 emoji — set `PYTHONIOENCODING=utf-8` and `PYTHONUTF8=1` in every emitted PowerShell block.**
- **DONE 2026-08-22: SUPPLEMENTARY SPLIT EXECUTED — R6 OVERSHOOT SETTLED AT 1.47×, NOT AN OPEN
  ITEM.** `paper/Supplementary_Material_TED.docx` created (S1–S11, 2,234 words, 14 equation
  objects, built by cloning the manuscript package so styles/bullets/OMML survive). Body
  **14,215 → 13,498**; paragraphs 327 → 301; oMath 29 → 15. Gate **PASS 6/6**, citations
  **47/47** with the arm falsified in both directions on this document. The three audit-mandated
  disclosures (pre-registration, π=0.50 sensitivity, Coverage note) each keep their **statement**
  in the body with an explicit pointer naming what moved; only elaboration went to S9/S10/S11.
  **M4 answered without recreating it** — §3's new pointer describes what the supplementary
  actually contains, rather than restoring the deleted promise of Source-Filter/STFT derivations
  that exist nowhere. Every before/after in `Supplementary_Split_Diffs.md`; spec and one-shot tool
  tracked at `tools/supplementary_split_spec.py` + `tools/apply_supplementary_split.py`.
  **The projection was 2.4× optimistic** (scoped −1,741, achieved −717) and wrong in the same
  direction on all 16 blocks — cost a block by writing its replacement sentence, never by
  estimating a keep-fraction. **Only refs 31→~45 (now 47/47 cited) and R1/R2 remain of R1–R7.**
- **DONE 2026-08-22: SOURCE POLICY ADDED (peer-reviewed only, no preprints) + [22] SWAPPED +
  PASSPORT REBUILT.** `CLAUDE.md` § Source policy is the standing constraint, mirrored to auto
  memory. **[22] ToneUnit removed** — DBLP shows CoRR only and it is absent from the ISCA
  Interspeech 2024 index — and replaced by **Zhu J 2020, Speech Prosody 2020 pp 930–4**
  (doi 10.21437/SpeechProsody.2020-190), verified against the downloaded full text: Tacotron 2
  reproduces surface tonal coarticulation but misapplies the context-dependent Tone-3 sandhi
  rule, 0.92–1.31 tonal errors per phrase. The paper says nothing about MDD, so that inference
  is now in our own voice. The reference entry's **hyperlink target** was rewritten too
  (rId28 → the new DOI) — rewriting visible text alone would have linked to the removed paper.
  Body 13,498 → 13,522; gate PASS 6/6; citations 47/47. **Audit of the other 46: no further
  preprint-only entry**; [42] Hilmes verified as an ISCA workshop paper (SynData4GenAI 2024)
  and stays. **Passport: accepted 42, rejected 4**, declarations byte-equal, both validators
  exit 0. Corpus now covers **41 of 47** references — [44] (no year in Zotero), [10] (replaced
  by a web capture), [22] (new), [29]/[30]/[47] (never present). Needs Zotero fixes, not code.
