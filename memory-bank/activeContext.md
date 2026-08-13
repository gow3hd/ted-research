# Active Context

_Last updated: 2026-08-13 (ARS Stage 2.5 integrity gate, in progress; see below). Prior updates: 2026-07-19 (external inventory), 2026-07-12 (v4.3 verified in hand)._

## Session 2026-08-13 — ARS pipeline mid-entry at Stage 2.5 (IN PROGRESS)

**Passport built out (state change, committed to disk).** `passport.yaml` previously held only
`literature_corpus:` (29 Zotero entries). The ARS Stage 2.5 Phase C4 **D7 declaration-anchored
anti-skip FAILED closed** — no `repro_lock` ⇒ version-unprovable ⇒ treated as post-#260 ⇒ the
absent `experiment_intake_declaration` is a hard gate FAIL. Added:
- `experiment_intake_declaration: {status: experiments_declared, declared_by: scholar}`
- `experiment_provenance[]` — 4 entries (`STEP1-synthetic-corpus`, `STEP2-synthetic-training`,
  `STEP3-zeroshot-real`, `STEP4-calibration-efficiency`), each with `repro_lock`,
  `planned_vs_executed` (result_file + metric + value pointers into
  `data/synthetic_dataset/results/`), `negative_results[]`, `known_limitations[]`.
- Validated against `shared/contracts/passport/experiment_provenance_entry.schema.json` and
  `scripts/check_experiment_provenance.py` — both clean. Original saved as
  `passport.yaml.pre-provenance.bak`.
- **Negative results are now DECLARED and therefore GATED:** W2V2 collapse, zero-shot
  sub-null transfer, the refuted pretraining hypothesis, the ~0.51 oracle ceiling, and the
  fold-0011 correction regression. C4 check-3 will now actively BLOCK any manuscript claim
  contradicting them. This makes the gate stricter — intended. Step_4's skipped
  artifact-balanced control is declared `executed: false` with a skip_reason.
- Path corrections vs CLAUDE.md: code lives at `code/Step_1..4/` (NOT `code/scripts/`);
  results at `data/synthetic_dataset/results/` (NOT repo-root `synthetic_dataset/`).

**Phase A (reference verification) — COMPLETE, 31/31. Verdict FAIL (1 SERIOUS). Gate OPEN.**
Method: bulk DOI resolution via Crossref (15 DOIs) + DataCite (3 arXiv/DataPort) + targeted
WebSearch for the 9 DOI-less entries. A3 ghost-citation check via script (`a3_check.py`).
- **IL-SERIOUS-1 — `[18]` Yang et al. 2023, Sensors 23 4025. DOI Misdirection (Pattern #5).**
  Manuscript DOI `10.1109/TASLPRO.2025.3577374` resolves via Crossref to **Ma 2025,
  "Pretraining and Fine-Tuning Techniques for Electrolaryngeal Speech Enhancement", IEEE TASLP
  33, 3189–3201** — a wholly unrelated paper. Correct DOI is **`10.3390/s23084025`**.
  All other fields (authors, title, venue, vol, article no., year) are correct.
- All other 30 references VERIFIED for existence + bibliographic accuracy. Zero NOT_FOUND,
  zero MISMATCH, zero author/year/venue errors.
- A3 ghost citations: CLEAN — 31 cited, 31 listed, 0 dangling, 0 orphan. (NB: an early
  regex missed grouped citations `[2, 12]`/`[26, 31]` and produced 6 false orphans; corrected.)
- MINOR/B2 consistency items banked (not blocking): DOI omitted on [6][15][16][17][20][27]
  [28][30][31]; page range 66245–66256 omitted on [19]; [7] cites the arXiv DOI while giving
  the Interspeech 2024 venue; [25] uses "et al" after 3 authors while [9]/[28] list all;
  [29] Piper repo archived 2025-10, migrated to OHF-Voice/piper1-gpl.
- `[26]` Baevski — suspected author-initial error, RESOLVED AS NON-ISSUE. dblp canonical is
  "Yuhao Zhou" (paper PDF prints "Henry Zhou"); manuscript "Zhou Y" is correct. NB: passport
  says "Henry" — passport metadata variance, not a manuscript defect.
**Phases B–E — COMPLETE (D1 partial). Gate verdict: FAIL, BLOCKED.** Full report committed to
`Stage2.5_Integrity_Report.md` (repo root) — that file is the authoritative issue list; the
summary below is an index. 6 SERIOUS + 15 MEDIUM + 11 MINOR.
- **SERIOUS:** (1) ref `[3]` Laméris carries three claims absent from its full text (creaky-voice
  T3, T2/interrogative confusion, "ambiguous contours between canonical targets" — the last is
  verbatim in `[4]`, a citation swap); (2) §4.1's "neutralize Tone 3 into Tone 2" is contradicted
  by `tone_confusion_matrix.json` (T3→T2 = 0.0141 is T3's SMALLEST off-diagonal; T3→T4 = 0.0303
  is largest — the real pattern is "→T4" for T1/T2/T3/T5); (3) **Table 3's Wav2Vec2 row
  (0.4236 @ 99.8% coverage) matches no results JSON — CONFIRMED 2026-08-13 by scholar-executed
  regeneration.** Both `lora_unfrozen/final_best` and `lora_unfrozen_seed42/final_best` return
  macro-F1 0.2864 / acc 0.3238 / errF1 0.1229 / P 0.0670 / R 0.7426 / n=24,969 / coverage 73.9%,
  identical to 4 d.p. The pre-run `results_real_latic_seed42.json` had NO W2V2 entry — W2V2 was
  never measured at seed 42. The "0.42–0.46 narrow band" is Baseline 0.4194 + HuBERT 0.4452 only.
  Report 0.2864; the sim-to-real conclusion STRENGTHENS. Passport STEP3 corrected; (4) "(e.g., Tone 3
  creaky voice)" attributed to `[4]`, which has zero creak content; (5) **passport STEP1 declares
  chi-square GoF "p > 0.05 for most tone classes"** — **WITHDRAWN 2026-08-13, the finding was
  wrong.** The passport and §6.3 describe DIFFERENT tests and both are correct: error-conditional
  (diagonal dropped) χ²(3)=2.26–3.69, p=0.297–0.521, MATCH all five; full-row (diagonal included,
  what `02_validate_tone_distribution.py` computes) χ²(4)=6,651–58,360, p<1e-300, DIFFER all five
  — expected, λ=0.30 moves ~23pp off-diagonal. §6.3 explicitly names the full-row test. Downgraded
  to MINOR (metric under-specification); SERIOUS count 6→5. Never re-raise this as a contradiction;
  (6) §1.4's "mathematical and
  empirical evidence" / "direct evidence" of artifact overfitting is OVERSTATED against the
  declared `executed: false` artifact-balanced control.
- **Verified clean (do not re-litigate at Stage 3):** Tables 1/3/4 (all non-W2V2 rows) reproduce
  exactly; matched-pair counts 32/60 and 22/38 exact, incl. fold detail (0010+0013 → 20/20
  scratch; 0011 → 12/13 finetune, 0.5613 vs 0.4970 at n=680); calibration fold means
  0.413/0.436 → 0.486/0.487 → 0.505/0.511 exact; every Methods hyperparameter matches the code;
  §6.3's chi-square statement is correct; McNemar χ² internally exact. The three
  "defend, don't fix" design choices were NOT flagged.
- **Failure-mode checklist BLOCKS:** modes 2 (citation), 3 (untraceable W2V2 result), 4 (shortcut
  — no artifact-balanced control + unhedged §1.4), 5 (W2V2 collapse doubles as documented CTC
  training instability) are SUSPECTED. Modes 1, 6, 7 CLEAR. User must Confirm / Override with
  reasoning / Revise each.
- **Coverage:** B1 53% (35/66 instances, target ≥30% ✓); C 100%; **D1 only 7.4% (8/108
  paragraphs) vs ≥30% target — declared shortfall, must be completed or waived**; E 34/46 claims
  (#549 stratified). D2: Majoug clean (no prior publications found); supervisor half is a
  declared scope exclusion, recorded not defected.
- Advisories: `[E4-SKIPPED: no scope context]` (mid-entry, no RQ Brief); ADV-E5-1 UNRESOLVED
  ("remains an under-explored area", §2.6); `[E6-SKIPPED: no prior draft]`.
- Sequencing note: fix the SERIOUS items BEFORE R7 restructuring, or the corrections get lost.

**Cross-model decision (2026-08-13):** DeepSeek (`deepseek-v4-pro`) is configured and reachable,
but is UNGROUNDED — probes returned `NOT_SEARCHED` for both a real and a fabricated reference,
so it cannot verify citations and per protocol never counts as agreement. Skipped at Stage 2.5;
consent held for Stage 3 (Devil's Advocate + blind editorial checkpoint), where ungrounded
critique is first-class. Stage 2.5 report carries the single-family disclosure.

## Session 2026-07-19 — external file inventory + correctness review kickoff
User pointed a fresh session at this repo after it had already inventoried two locations *outside* this repo that turned out to be stale duplicates of the same project:
- `D:\Study\Backup of research\` — full pre-v4 snapshot (2026-05-07 to 2026-05-25). Confirmed superseded in its entirety; documented in this repo's `CLAUDE.md` under "External stale duplicates."
- `Final research\` root (sibling of this repo, i.e. one level above `projectcode\`) — a separate June 2 – July 12 revision trail (multiple `_FINAL`/`backup`/`REVIEWED`/`REVISED_tracked`/`v4`–`v4.3` docx copies, `Reviewer_Report_v1`–`v4.md`, `Revision_changelog*.md`, a separate reference library). This is the trail that produced v4.3 — not itself canonical, and **not yet audited** for whether any of it needs to be kept vs. archived.
No files were moved or deleted this session — inventory only, awaiting user's cleanup sequencing decision.

Also kicked off a three-part correctness review of the canonical v4.3 manuscript (delegated to subagents, findings-only, no fixes applied): citations/claims vs. literature (scientific-literature-researcher), methodology/results vs. code+data (data-scientist), code correctness (python-pro). See session output for the prioritized issue list; nothing has been fixed pending user approval — do not assume any of R1–R7 or the known discrepancies above are resolved by this review alone.

## Current phase
**Supervisor revision pass before submission.** The full-length v4.3 (`paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.3.docx`, ~9,700 words) is the submission manuscript; it must clear the R1–R7 checklist below first. The SPL letter (`paper/SPL_Letter_draft.docx`) and IEEE template are RETIRED (supervisor: 不用投letter) — kept only in case a letter-sized spinoff is ever wanted. `Revision_changelog_v4.md` (v4→v4.3 changelog) is in the `Final research\` root revision trail.

## Submission plan v4 (2026-07-13, final — SUPERSEDES v3/CSL and the SPL-first plan)
**Supervisor decrees:** (a) "speech communication不能投，时间太久" — SpeechComm DEAD; (b) "既然篇幅够，那就投一般论文，不用投letter" — letter DEAD, full paper it is; (c) "同一个期刊，同一个老师的学生3年内只能有一篇论文" — CSL DEAD (lab already used it within 3 years). Constraints: SCIE, non-OA, zero cost, SPEED, and the 3-year lab rule applies to ANY proposed venue.
- **Target: Applied Acoustics** (Elsevier, SCIE Q1 Acoustics, CiteScore 8.3, subscription route = zero cost, LetPub avg review ~3.5 months, competitiveness "easy", scope welcomes applied speech/acoustics work with graphical/tabular results). Proposed to supervisor; USER must confirm no lab paper there since 2023 — do NOT search the supervisor's publications (user's explicit instruction; ask labmates instead).
- Eliminated with data (LetPub 2026-07-13): Digital Signal Processing ~14 mo avg review; CSL 22.9 wks but blocked by 3-year rule; TASLP no speed data + risky for a diagnostic/negative-result paper (backup only); SpeechComm >1 yr (supervisor's student's experience).
- Pre-submission work: R1–R7 checklist below + expand refs 31→~45 + Elsevier package (title page, highlights, declaration of interests, cover letter; Editorial Manager, format-free initial submission). Mehdi's ORCID done; supervisor's email/ORCID needed for R1.
- Historical: IJST vetoed (not SCIE), IEICE excluded (page charges), 2026 conference deadlines passed.

## Session 2026-07-12 (evening): v4.3 verified in-hand + supervisor length benchmark
- User uploaded the actual v4.3 docx; every table (1–4) verified cell-by-cell against this memory bank — all numbers confirmed. It is now copied into this repo's `paper/` (the earlier "also copied" note was aspirational; the copy physically happened 2026-07-12 23:20). The STALE unversioned May-25 docx still sits beside it — archive/delete pending user decision.
- **v4.3 title is new** (filename kept the old stem): "Synthetic Mandarin Speech for Tone Error Detection: Empirical Error Simulation Reveals Artifact Overfitting and the Sim-to-Real Gap".
- Supervisor (via 微信/comment in Chinese) asked to benchmark length/figures/tables against Song et al., Pattern Recognition 155 (2024) 110672 (fMRI-SNN speech recognition; published 15 pp two-column). Result: **body words ≈ parity (~9.7k vs ~9.7k)**; figures 7 vs 18 (theirs padded with near-duplicate topology plots; ours multi-panel — not a real deficit); tables 4 vs 8; **references 31 vs 58 — the one actionable gap**; suggested growing to ~45 refs during a full-length-venue revision (irrelevant for SPL letter).
- Caution repeated: first benchmark used the stale docx and wrongly concluded "one-third shorter" — always confirm which manuscript version before quoting stats.
- **Venue-norm benchmark (2026-07-12, per supervisor's instruction):** 3 sampled SPL letters (Swin-BERT arXiv:2410.07277 = 2F+5T; PRESENT arXiv:2408.06827, SPL vol. 32 2025 = 1F+6T; CRC spectrum sensing arXiv:2405.17071 = 7F+0T) — all exactly 7 display items; fig/table mix varies freely, total is what the 4-page budget fixes. Our SPL letter (3F+2T = 5 items) is within norm; optionally add 1 compact table if page budget allows. Speech Communication itself unsampleable (ScienceDirect blocks fetches); proxy: Computer Speech & Language sample = 30 pp, 9F+5T = 14 items → v4.3's 7F+4T = 11 items is in-norm for a full-length Elsevier speech journal. The PR paper's 26 items is an outlier (four near-duplicate topology figures), not a standard. Refs (31) remain the only below-norm dimension for the full-length path.

## What changed this session (2026-07-02 → 07-12)
- Step_4 code reviewed & fixed (pool-prior calibration honesty, real class weights for HuBERT, symmetric best-epoch selection, last-epoch fallback); full sweep RUN and COMPLETE, incl. 16 grid-completion runs (folds 0012/0013, n≤340, seed 42).
- Paper revised v4→v4.3: Step 4 sections added (§4.4 Phase IV, §6.7 + Table 4 + Fig 7), M1–M9 consistency fixes, abstract reframed as diagnostic study, binding-constraint claim tempered, text-overlap disclosure added, scope promoted, win/loss coverage note (32/60, 22/38), THREE STALE FIGURES regenerated (old figs showed 5-class CTC HuBERT 0.41 — now HuBERT-Binary 0.702/0.739; captions corrected).
- SPL letter drafted with fig_cm, fig_calib, efficiency curve figures.

## SUPERVISOR REVISION CHECKLIST (2026-07-13) — every item must be fixed before submission
All remarks from 导师 (Hongjie Wan), verbatim intent preserved. Track to completion; do not submit until R1–R4 are done and confirmed.

- [ ] **R1 — Corresponding author:** "通信作者是我，这个要改过来." Make Hongjie Wan the sole corresponding author in the manuscript author block (marker + email) AND in the submission system. Need his email; his ORCID may be required at submission. (Positive signal: he's claiming the paper.)
- [ ] **R2 — Title:** "你这个题目需要修改" + follow-up: "你看看你的题目，和他的题目，有什么区别？他的题目简洁明了。你按照他的写法去改" — the model is the example paper's title, "The spiking neural network based on fMRI for speech recognition" (10 words, single clause, NO colon, 'X based on Y for Z' pattern). Earlier colon-style candidates are obsolete. New candidates in his prescribed style: (1) "Mandarin tone error detection based on empirically guided synthetic speech"; (2) "Synthetic speech based tone error detection for second-language Mandarin learners"; (3) "Empirical tone error simulation for Mandarin mispronunciation detection". Await his pick.
- [ ] **R3 — Abstract restructure + shorten:** "摘要要首先肯定以前的发展，然后指出以前方法的问题，再给出你论文中方法的大概框架，然后稍微介绍一下各部分，最后给出实验结果" + "你的摘要和他的摘要有什么区别？他的摘要简洁清晰，按照他的写法改." Mandatory 5-part arc: ① affirm prior developments → ② problems of prior methods → ③ rough framework of our method → ④ brief intro of each component → ⑤ experimental results. AND concision: model abstract is **137 words**; ours is ~450 → target ≤200 words. Keep honest negative results but compress into part ⑤.
- [ ] **R4 — Section numbering:** "论文中章节编号不太对，请核实." VERIFIED 2026-07-13: v4.3 headings carry NO numbers at all (IOP styles, unnumbered), yet body text cross-references "Section 1.1", "Section 4.1", "Section 6", "Section 6.6", "Section 6.7" — all dangling. Implied scheme: Intro=1, LitRev=2, Theory=3, Methodology=4 (Phases I–IV = 4.1–4.4), ExpSetup=5, Results=6 (subsections 6.1–6.7), Qualitative=7, Discussion=8, Conclusion=9. Fix: number every heading explicitly and reconcile all in-text cross-refs (grep "Section " after edit).
- [ ] **R7 — Too many subsections:** "论文中小章节貌似太多." Measured against the model paper (Song et al., PR 2024): it has 6 top-level sections, 11 subsections, ~8 subsubsections; v4.3 has 9 top-level sections and ~30 subsections. Target ≈6–7 top-level / ≤14 subsections. Consolidation sketch: Intro's 4 subs → flowing prose (0 subs); LitRev 6 subs → 2–3; Theoretical Framework folded into Methodology (its MFCC/SSL math compressed); Methodology Phases I–IV → 4.1–4.4 as-is; Experimental Setup merged into Methods or Results; Results 7 subs → 3–4 (Case Studies folded in as one subsection); Discussion 5 subs → 2 (incl. Limitations); Conclusion. General instruction from supervisor: "你按照他的写法去改你的论文" — use the model paper's style throughout (title, abstract, structure).
- [x] **R5 — Venue rules (decided):** SpeechComm banned (too slow — his student's paper >1yr no result); CSL banned (lab rule: 同一期刊3年内一个课题组只能一篇); no letter — full paper (篇幅够). Proposed: Applied Acoustics (Q1, ~3.5 mo review, non-OA, zero cost). USER must confirm with labmates that no lab paper went to Applied Acoustics since 2023 — do NOT search supervisor's publications (user's explicit instruction).
- [x] **R6 — Length/figure benchmark (done 2026-07-12):** body-word parity with sample PR paper; figs/tables within venue norms; refs 31→~45 still to do for full-length submission.

## Open work items (user side) — pruned 2026-07-19; letter/SPL-era items removed as OBSOLETE
1. Confirm with labmates that no lab paper went to Applied Acoustics since 2023 (3-year rule); then propose/confirm venue with supervisor.
2. Get supervisor's title pick (R2 candidates sent) + his email (and ORCID if the portal requires it) for R1.
3. Execute the revision pass in order: R7 structure consolidation → R4 renumbering + cross-ref sweep → R3 abstract rewrite (5-part arc, ≤200 words) → R1 author block → R2 title. Produces v4.4.
4. Expand references 31 → ~45 (2024–2026 SSL/MDD literature; every citation verified real — delegate to scientific-literature-researcher, verify before merging).
5. Elsevier submission package: title page, highlights, declaration of interests, cover letter (Editorial Manager, format-free initial submission).
6. Optional hardening: artifact-balanced control (vocoded-but-correct tokens) remains future work; per-fold win/loss already reported in text.
7. Triage the `Final research\` root revision trail (June–July `_FINAL`/`v4.x` docx copies etc.) — archive after v4.4 ships; nothing there is canonical.

## Decisions on record (unchanged)
- Ground truth = annotation-pair diff; sentence-level splits; seed 42 canonical, `_seed{S}` suffixes.
- Step_3 keeps synthetic-fitted scaler (sim-to-real design); Step_4 refits on real fine-tune data (documented asymmetry).
- HuBERT CTC→binary switch (blank collapse unfixable); Tone 5 kept in confusion matrix.
- Prior correction uses POOL-speaker prior only (never test speaker); oracle threshold reported as diagnostic bound only.

## Cautions for future sessions
- Code is ground truth over paper text; v4.3 (in `Final research` and `paper/`) is the canonical manuscript — the unversioned old docx in `paper/` was the source of the audit draft's confusion.
- `figures/*.svg` are TWO generations stale — never use; regenerate via `figures/regenerate_figures_v2.py` (results JSONs are the source of truth).
- Step_4 imports Step_2/Step_3 modules by path — keep filenames stable, run from `code/Step_4/` (NB: this repo renamed `scripts/` → `code/` in the reorg; older notes and the pre-reorg CLAUDE.md say `scripts/`).
- Windows↔sandbox file sync can lag/corrupt mid-edit on this setup; when packing docx, rebuild from a pristine copy sandbox-side if validation fails mysteriously.

---

## RECOVERED SESSION LOG — 2026-08-13 late (session closed before write-back)

_Reconstructed from the session transcript after an accidental close. The control results and
the STEP5 pre-registration were persisted (passport 17:52, results JSON 17:44); everything
below the control results was NOT written to disk before the session ended._

### 1. Artifact-balanced control (STEP5) — EXECUTED, results on disk

`synthetic_dataset/results/artifact_control/artifact_control_results.json`.
False-positive rate on the 17,470 tone-CORRECT tokens. Thresholds pre-registered before any
code existed: ELEVATED >= 20pp, FLAT within +/-5pp, else EQUIVOCAL; weakest model carries the
headline; results may not be pooled across models to cross a threshold.

| variant | Baseline | Wav2Vec2 | HuBERT-Binary | headline |
|---|---|---|---|---|
| C0 vocoder round-trip | +3.46 | +4.95 | -0.23 | **FLAT** |
| C1 matched-delta artifact | +5.03 | +7.86 | +8.09 | **EQUIVOCAL** |
| C2 jitter cue | -0.01 | +2.82 | +3.12 | **FLAT** |

- **C1 EQUIVOCAL** => the pre-registered mandatory wording for §1.4 / §6.5 / §8.3 is IN FORCE
  (delete "direct evidence" / "mathematical and empirical evidence"; restate the contribution
  bullet as a quantified partial claim; "clear evidence" -> "partial evidence that artifact
  sensitivity contributes"; delete "signal-processing inevitable"). Report the NUMBER, never an
  adjective. Direction is consistent across all three models; magnitude is far below the 20pp bar.
- **THRESHOLD FRAGILITY — must be disclosed in the paper.** Baseline landed at +5.03pp, i.e.
  0.03pp above the FLAT boundary. At 4.99 the weakest-model rule would have made the headline
  FLAT, which mandates *withdrawing* the §1.4 contribution bullet rather than restating it.
  Thresholds are frozen and EQUIVOCAL stands, but the verdict turned on 0.03pp.
- **C0 FLAT is uninformative, not exculpatory.** §3 derives the artifact from the delta scaling,
  so a delta=1.0 round trip should be near-clean. C0 cannot discriminate the hypotheses.
- **C2 FLAT is genuinely good news.** The jitter cue was not exploited: Limitation 3 upgrades
  from an acknowledged worry to a measured, inert confound.
- Adverse to the information-bottleneck argument: C1 hurts HuBERT most (macro-F1 0.7093 ->
  0.5998, -10.9 points); Baseline is not immune (0.6084 -> 0.5566). The handcrafted pipeline is
  NOT uniformly more robust.
- Unresolved confound: C1 changes F0 by ~1.3 semitones, which simultaneously creates the
  artifact and genuinely shifts pitch. The control cannot separate "reacting to an artifact"
  from "reacting to a real pitch change on a tone-bearing syllable".

### 2. LARGER FINDING — Table 1's Wav2Vec2 row rests on a misaligned predictions file

**VERIFIED-BY-EXECUTION. Not yet acted on. This is the highest-severity open item.**

The control's `original` condition scored W2V2 at macro-F1 **0.7665**, not the published 0.3877.

Mechanism: `Step_2/05_evaluate_tonal_error_detection.py` does not run inference. It loads
`evaluation_data/predicted_tones_lora.json` — a flat list of 24,950 tokens with **no utterance
boundaries** — and aligns it to a flat concatenation of all `ref_tones` (24,965) by global
position.

Measured on that file, predictions and references are **statistically independent**:
- tone agreement 0.2432 vs shuffled-control floor 0.2326
- uniform across every 2,000-token block (0.226-0.264) => not a cumulative offset
- no constant offset in -25..+25 restores agreement
- prediction distribution given reference-T2 (14.1 / 21.6 / 18.2 / 36.3 / 9.8) is identical to
  the overall prediction marginal (14.1 / 21.6 / 18.6 / 36.6 / 9.0) => definition of independence

**Consequence is arithmetic:** §6.4 reports W2V2 flagging 75.3% of tokens as errors.
1 - 0.2432 = 75.68%. **The "recall trap" is the chance disagreement rate of two unrelated tone
sequences.**

Provenance chain: Table 1 W2V2 row <- `results_ted_predicted_tones_lora.json`
(Total_Tokens 24,950, Macro_F1 0.38771) <- `05` <- `predicted_tones_lora.json`.

**The model itself is fine.** Step_3's per-utterance alignment — which is what §4.3 actually
describes — re-decodes the same checkpoint on the same audio to ~0.77 macro-F1. Under the
paper's own stated method Wav2Vec2 does NOT collapse on synthetic data; it is the strongest of
the three. **This inverts Table 1.**

Table 2 matches neither source: it reports T1 28.9% / T2 0% / T3 0% / T4 71.1% over n=2,847,
while the file gives 14.1 / 21.6 / 18.2 / 36.3 / 9.8 over n=5,123.

**Falsifier:** if `predicted_tones_lora.json` is not the source of Table 1. But `05` reads that
exact path by default and its output's token count and macro-F1 match Table 1 to 4 d.p.
Alternatively, if the predictions are correctly ordered against some other reference ordering,
the diagnosis changes but the conclusion that the published numbers are wrong does not.

**Passport note:** the 0.3877 value is FLAGGED, NOT CORRECTED — per rule 5 of the evidence
standard in CLAUDE.md, the replacement depends on the alignment decision and must not be edited
to match an unverified record.

### 3. Failure-mode status after the above

- **Mode 1 (implementation bug passing AI self-review) — RE-OPENED.** Previously marked CLEAR.
  The check asked "does every number trace to a saved artifact?" and it did. It never asked
  whether the artifact was internally valid. Provenance was checked instead of validity.
- **Mode 5 (bug reframed as insight) — CONFIRMED**, no longer merely suspected. The
  misalignment produced 75.7% flagging; that was written up as the "recall trap" and became the
  flagship evidence for artifact overfitting in §1.4, §6.5 and §8.1.
- **Mode 4 (shortcut reliance) — DOES NOT CLEAR.** Two of the three indirect lines supporting
  artifact overfitting are now compromised (recall trap is chance; Table 2 untraceable). Only
  the sim-to-real collapse survives, and it is independent of the mechanism. The direct test is
  EQUIVOCAL at 5-8pp.
- **Mode 3 — CONFIRMED** (Table 3 W2V2 row had no artifact; regenerated to 0.2864).
- **Mode 2 — CONFIRMED by user** (8 limb-3 misattributions + [18] DOI misdirection).

### 4. OPEN DECISIONS — nothing below has been decided or acted on

1. **Alignment convention.** Adopt Step_3's per-utterance alignment (what §4.3 already
   describes) and recompute all W2V2 synthetic numbers, or first investigate whether
   `predicted_tones_lora.json` can be re-ordered correctly? Note re-decoding from the checkpoint
   now costs ~90s, and the flat file has no utterance boundaries to recover.
2. **Population check.** Control ran 24,965 tokens; Table 1 reports 24,950. Resolve before
   rebuilding a table on it.
3. ~~Do the Baseline and HuBERT-Binary Table 1 rows share the defect?~~ **ANSWERED — see the
   appended section below.** Root cause is `group_by_length=True` scrambling `trainer.predict`
   output order in both SSL scripts. Table 1's W2V2 row is the only misaligned *cell*: Baseline
   and HuBERT-Binary compute metrics in-loop from paired tensors and are clean. BUT the scope
   widened elsewhere — `Step_2/06_statistical_significance.py` reads BOTH scrambled prediction
   files off disk and aligns by global position, so **both McNemar tests are invalid**
   (`productContext.md:24` "p << 0.001" is not backed by a valid computation). Decision #2
   dissolves: metadata gives 24,965 exactly; Table 1's 24,950 is `05`'s silent `min_len`
   truncation dropping 15 tokens. Decision #1 has a cheaper fix — `group_by_length=False` on the
   predict pass — but existing files cannot be un-permuted, so re-decoding is required either way.
4. **R7 restructuring should wait** until the numbers settle. If W2V2 is the strongest model on
   synthetic rather than a collapsing one, the artifact-overfitting narrative loses its flagship
   example.

### 5. Note on the shape of the result

If W2V2 is ~0.77 on synthetic and 0.2864 on real, the sim-to-real collapse becomes far more
dramatic than anything in v4.3 — roughly a 48-point drop. The recall trap is lost; a much
stronger central result replaces it.

### 6. SCOPE OF THE MISALIGNMENT â€” answered 2026-08-13

**Question (open decision #3): do the Baseline and HuBERT-Binary Table 1 rows share the flat
global-position alignment defect? â€” NO. Table 1's W2V2 row is the only affected cell.**

`VERIFIED-BY-EXECUTION` (probe: `align_test.py`, re-runnable; reads only
`synthetic_dataset/metadata/test_metadata.json` + `evaluation_data/*.json`).

#### 6a. Which script produced which Table 1 row

`Step_2/05_evaluate_tonal_error_detection.py` â€” the script with the global-position alignment â€”
did **not** produce the Baseline or the HuBERT-Binary row. Provenance is three separate paths:

| Table 1 row | metrics computed by | source file | alignment |
|---|---|---|---|
| Baseline CNN-LSTM 0.6096 | `01_train_baseline_model.py`, in-loop | `results/baseline_sequence_tagger/metrics_final_weighted.json` | paired in-batch, `shuffle=False` â€” **CLEAN** |
| LoRA-Wav2Vec2 0.3877 | `05` reading a saved flat file | `results/final_ted/results_ted_predicted_tones_lora.json` | global position â€” **DEFECTIVE** |
| LoRA-HuBERT-Binary 0.7030 | `03_train_hubert.py`, in-loop | `results/final_ted/results_ted_hubert_binary.json` | paired in-batch â€” **CLEAN** |

Only `05` re-derives references from metadata and concatenates. `01` and `03` carry predictions
and labels together out of the same batch tensors (`01`:284-292 `logits_flat`/`labels_flat` under
one `valid_indices` mask; `03`:431-437 `preds_2d`/`labels` under one `!= -100` mask), so the
pairing cannot desynchronise regardless of sample order.

#### 6b. But the saved HuBERT-Binary prediction FILE is equally scrambled

`evaluation_data/predicted_labels_hubert_binary.json` (24,965 entries â€” exact token-count match,
no truncation) is statistically independent of metadata order:

- binary agreement vs `y_true_binary` at global position: **0.5600**; shuffled-independence
  floor **0.5608** (lift **-0.0009**)
- uniform across every 2,000-token block (0.5355â€“0.5810) => not a cumulative offset
- no constant offset in -25..+25 restores agreement (best k=+25 â†’ 0.5666)
- `P(pred=1 | true=1) = 0.3462`, `P(pred=1 | true=0) = 0.3483`, `P(pred=1) = 0.3477`
  â€” conditional equals marginal, the definition of independence
- recomputed CM under global alignment `[[11385,6085],[4900,2595]]`, macro-F1 **0.4977**
  vs published in-loop `[[13630,3840],[2655,4840]]`, macro-F1 **0.7030**. **Do not match.**

The published 0.7030 is the in-loop value and is correct. The *file* is wrong, and its docstring
(`03`:39, "in the same token order as test_metadata.json") is false.

#### 6c. Root cause â€” `group_by_length=True` reorders the PREDICT pass

Both SSL scripts set `group_by_length=True` in `TrainingArguments`
(`02`:272, `03`:~404). In transformers 4.57.1, `Trainer._get_eval_sampler` returns a
**`LengthGroupedSampler`** â€” not `SequentialSampler` â€” whenever `group_by_length` is set. It
applies to `trainer.predict` as well as eval, and `Trainer` never restores the original order on
the way out. So `flat_pred` is dumped in length-grouped (and within-megabatch randomised) order.

This is a single shared root cause with two different blast radii:
- **W2V2** â€” the scrambled file *is* the source of the published number (via `05`) â‡’ Table 1
  row invalid. (Already recorded in Â§2 above.)
- **HuBERT-Binary** â€” the scrambled file is *not* the source of the published number â‡’ Table 1
  row valid; only downstream consumers of the file are affected.
- **Baseline** â€” pure PyTorch `DataLoader(shuffle=False)`, no Trainer, no file â‡’ unaffected
  everywhere.

#### 6d. Newly-implicated downstream consumer: the McNemar tests

`Step_2/06_statistical_significance.py` aligns by global position (`06`:135-169): it derives
`y_true` from `test_metadata.json` and loads `predicted_tones_lora.json` and
`predicted_labels_hubert_binary.json` straight off disk. Both are scrambled. Its baseline arm
(`get_baseline_predictions`, `06`:39-60) regenerates predictions with `DataLoader(shuffle=False)`
and IS correctly ordered.

â‡’ **Both reported McNemar tests compared a correctly-ordered Baseline against a randomly-ordered
opponent.** `productContext.md`:24 ("McNemar's Ï‡Â²: Baseline vs each SSL model, p â‰ª 0.001") is
therefore not supported by a valid computation. The earlier audit note "McNemar Ï‡Â² internally
exact" was a check of the *arithmetic*, not of the *inputs* â€” same Mode-1 blind spot (provenance
checked instead of validity). **Re-open the significance claim.**

#### 6e. Also implicated, lower priority

- `predicted_tones_hubert.json` (retired HuBERT-CTC, 7,122 tokens): agreement 0.2817 vs floor
  0.2810 â€” independent. Feeds the legacy 0.4095 number, already retired; no action beyond not
  citing it.
- `predicted_tones_lora_seed{123,456}.json` are 6.5 KB / 7.8 KB vs seed42's 50 KB â€” far short of
  24,965 tokens. Separate coverage problem in the multi-seed arm; not yet investigated.

#### 6f. Consequences for the open decisions

- Open decision #2 (population 24,965 vs 24,950) is **W2V2-only**. Metadata gives exactly 24,965
  tokens; HuBERT-Binary matches it exactly. The 24,950 in Table 1 is `05`'s `min_len` truncation
  against the short lora file â€” 15 tokens silently dropped. Not a metadata problem.
- Open decision #1 (alignment convention) is unchanged in scope but now has a cheaper fix
  available: `group_by_length=False` on the predict pass makes `trainer.predict` sequential and
  the dumped file trustworthy, for both `02` and `03`. Note `LengthGroupedSampler` randomises
  within megabatches, so the *existing* files cannot be un-permuted â€” re-decoding is required.
- The Â§2 conclusion stands and is now sharper: this is a defect in one saved artifact and its one
  consumer, not a systemic Table 1 failure. Table 1's Baseline and HuBERT-Binary rows need no
  correction.

**Falsifier for 6a/6b:** if `results_ted_hubert_binary.json` were in fact produced by `05` rather
than in-loop by `03`. Ruled out â€” the two writers emit different schemas (`05` writes
`TER`/`Macro_F1`/`CM_Binary`/`Total_Tokens`; the HuBERT file carries
`model`/`tokens_evaluated`/`token_coverage`/`macro_f1`/`confusion_matrix`), and the HuBERT file
carries the in-loop schema. **Falsifier for 6d:** if the paper's reported McNemar statistics were
computed by some script other than `06`.
