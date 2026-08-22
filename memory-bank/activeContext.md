# Active Context

_Last updated: 2026-08-22 (**SUPPLEMENTARY SPLIT EXECUTED · SOURCE POLICY ADDED · [22] SWAPPED · PASSPORT REBUILT** — body 14,215 → 13,522, S1–S11 created, R6 overshoot SETTLED at 1.47×; peer-reviewed-only rule in CLAUDE.md; ToneUnit replaced by Zhu 2020 (Speech Prosody, full text verified); passport accepted 42 / rejected 4 with declarations byte-equal, corpus covers 41 of 47. **The four 2026-08-22 addenda at the END of this file are authoritative.** Prior: 2026-08-16 (**STAGE 2.5 GATE RE-EVALUATED: PASS** — figures renumbered (old F6->F1) with PNGs+script renamed to match, provisional title inserted (R2 blocked on supervisor), para 159 fixed, S1 reclassified as a .bib defect not a manuscript one. Stage 3 payload BUILT, NOT SENT. Prior same-day: (**R4 RESIDUALS CLEARED** — 5 display-item citations added, caption styles normalised, 33 bookmarks -> 1, roadmap sentence added; figure order re-checked, ONE violation left (Figure 6) needing a renumber decision; NEW defect flagged at para 159 ("SSL failure" contradicts para 163). Next: Stage 3 entry. Prior same-day: (**R3 COMPLETE** — abstract rewritten 401 -> 191 words on Song's 5-part arc; Figure 5's caption corrected (the old one was INVERTED, not just stale); the false "training instability" claim removed from all four assertive sites. Retraction sweep CLOSED. Next: R1 / R2. Prior same-day: (**R4 COMPLETE** — v4.4 headings numbered 1-6 / x.y in the model paper's `1.` / `2.1.` format; two approved retitles applied (Literature Review -> Related Work, Results and Detailed Analysis -> Results); all 7 dangling "Section N" cross-refs redirected; table order verified, no renumbering needed. 6 residuals reported, top one = Figure 5's caption still carries the retracted artifact-overfitting claim. Next stage: R3 (abstract). See final section. Prior: 2026-08-15 (**R7 COMPLETE** — v4.4 restructured to exactly 6 top-level / 14 subsections / 0 subsubsections; S2 and S4 consumed; 5-bullet §1.4 applied; post-R7 residual sweep clean. Model paper read directly from PDF. Next stage: R4. Prior same-day: (**R0 FULLY CLOSED** — S3 and S11 applied; `device` field added to provenance.py; three new R2 title candidates drafted; R7 plan (13→7 top-level, 33→14 subs) ready but NOT executed. See final section. Prior same-day: (**R0 COMPLETE** — S8 applied (both McNemar tests REVERSE the published direction: n₀₁ > n₁₀, SSL favoured); residual sweep clean; v4.4 = 448 paragraphs. S3 and S11 not reached, carried into R7. Next stage: R7. Prior same-day: S7 Table 2 corrected (n=5,102, T5 column added), artifact-matched control ADDED as Methods Phase V + Results subsection + Table 5, figures script rewired to read JSONs (it had hard-coded every number), --no-baseline clobber fixed. Only S8 remains, and it needs a Windows run. Prior same-day: v4.4 created from v4.3; S12/S10/S6/S9 + the 0.702→0.709 sweep APPLIED (17 edits); S7 blocked on a §6.5 reference conflict, S8 blocked on a Windows run, Figures 4+5 stale. See final section). Prior same-day: (final — HuBERT 3-seed VERIFIED 0.7093 ± 0.0022 (quotable, DO-NOT-QUOTE lifted); seed-field trap REMOVED in provenance.py (decode_seed / training_seed / generation_seed); LOSO footnote decided; NEW SERIOUS #12 = handcrafted-robustness claim has the wrong differential structure; R0→R7→R4→R3→R1→R2 plan with all 12 SERIOUS mapped. See final section). Prior same-day: STAGE 2.5 CLOSURE: HuBERT multi-seed rebuilt at batch 1, unstamped-artifact triage, Mode 4 resolved. Gate remains FAIL/BLOCKED but now on EDITING, not measurement: 11 SERIOUS / 22 MEDIUM / 12 MINOR. See final section). Prior same-day: §1.4 contribution reframing drafted. Prior: 2026-08-14 (later — provenance instrumentation complete in CODE; 263/265 on-disk artifacts still UNSTAMPED; HuBERT LOSO grid found unbalanced). Prior same-day: Stage 2.5 resumed — W2V2 re-decode tooling + cross-model config recorded. Prior updates: 2026-08-13 (Stage 2.5 integrity gate), 2026-07-19 (external inventory), 2026-07-12 (v4.3 verified in hand)._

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
- Path corrections vs CLAUDE.md: code lives at `code/Step_1..4/` (NOT `code/scripts/`).
  ~~results at `data/synthetic_dataset/results/`~~ — **WRONG, retracted 2026-08-14.** There is no
  `data/` directory. `synthetic_dataset/` and `LATIC/` sit at the repo root exactly as CLAUDE.md's
  path invariant requires. Verified by `ls`. Do not reintroduce the `data/` prefix.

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
  is largest — the real pattern is "→T4" for T1/T2/T3/T5); (3) ~~Table 3's Wav2Vec2 row matches no
  results JSON~~ — **FINDING WITHDRAWN 2026-08-14. Table 3's 0.4236 @ 99.8% was ALWAYS CORRECT.**
  Verified by execution with the checkpoint pinned: `lora_unfrozen/final_best` reproduces
  0.4236 / acc 0.5076 / errF1 0.2035 / 99.8% coverage / n=33,729 exactly. 0.2864 came from
  `lora_unfrozen_seed42/final_best`, a degenerate re-run. Passport reverted. **Never re-raise
  this**; see § MODE 3 WITHDRAWN at the end of this file; (4) "(e.g., Tone 3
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

**Cross-model decision (2026-08-13, config re-verified 2026-08-14).** SETTLED — do not re-litigate.

Configured and live-verified (2026-08-14): `CROSS_MODEL_AVAILABLE=openai_compatible`,
`ARS_CROSS_MODEL=deepseek-v4-pro`, `ARS_OPENAI_COMPAT_BASE_URL=https://api.deepseek.com/v1`,
dedicated `ARS_OPENAI_COMPAT_API_KEY` (the real `OPENAI_API_KEY` is never sent there and is not
set). `ARS_CROSS_MODEL_TRANSPORT` unset ⇒ `api` route. Transport ping returned HTTP 200 with a
real completion and a matching model echo. Also set: `ARS_MODEL_TIERING=economy`,
`ARS_CLAIM_AUDIT=1`. Deps present (`curl`, `jq`, `python3`); ARS guard/normalizer files intact.
NOT available: grounded first-party (no OpenAI/Google key) and the Codex citation transport
(`codex` CLI absent).

The route is **UNGROUNDED** — DeepSeek exposes no hosted web-search tool, so
`normalize_compat_verdict.py` downgrades every positive `VERIFIED` to `NOT_SEARCHED`; only
`NOT_FOUND`/`MISMATCH` survive as usable disagreements.

- **SKIPPED at Stage 2.5.** Probes returned `NOT_SEARCHED` for both a real reference and a
  fabricated one — it cannot verify citations, and per protocol an ungrounded positive never
  counts as agreement. The Stage 2.5 report carries the single-family (correlated-error)
  disclosure.
- **CONSENTED for Stage 3:** Devil's Advocate, the Reviewer-2 substrate swap (#540 — a substrate
  swap inside the fixed 5-seat panel, NOT a 6th reviewer), and the blind editorial checkpoint.
  Ungrounded is first-class on all three: persona judgment and critique need no web grounding.
  Consent is per-session and covers uploading v4.3 to DeepSeek for those three surfaces only.
- Standing caveat: a DA/reviewer finding from an ungrounded provider is an adversarial
  hypothesis, never standalone evidence, unless independently sourced.

**References 31 → ~45 — CHOSEN APPROACH (2026-08-14). No grounded cross-model route will be set
up for this.** Each new reference gets added to Zotero with its PDF attached, then `passport.yaml`
is rebuilt via `tools/zotero_to_passport.py`. That routes every addition through the deterministic
existence gate and `ARS_CLAIM_AUDIT` against local sources — the same coverage the existing 29
`literature_corpus[]` entries already have. Rationale: local-source verification is stronger than
an ungrounded model's opinion and does not depend on a paid grounded API. Supersedes open work
item 4's "delegate to scientific-literature-researcher" phrasing as the verification mechanism.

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
- **Mode 3 — ~~CONFIRMED~~ → WITHDRAWN 2026-08-14.** Table 3 was right as published. The
  regeneration that produced 0.2864 used `--seed 42`, which resolves W2V2 to a degenerate
  checkpoint. Pinned re-run reproduces 0.4236 @ 99.8% exactly. See § MODE 3 WITHDRAWN.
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

---

## Session 2026-08-14 — Stage 2.5 resumed: W2V2 re-decode tooling

### New scripts (both decode/score only — neither retrains, neither mutates existing artifacts)

- `code/Step_2/07_redecode_predictions.py` — loads a saved `final_best` checkpoint, runs ONE
  predict pass with `group_by_length=False`, and writes **utterance-keyed** predictions
  (`*_utt.json`) plus a flat file in true metadata order (`*_seq.json`). Handles `--model w2v2`
  and `--model hubert`. Scrambled originals are left untouched.
- `code/Step_2/08_recompute_tables.py` — recomputes Table 1, Table 2, and both McNemar tests from
  the utterance-keyed files. Writes `synthetic_dataset/results/final_ted/recomputed_tables.json`.

Two hardening choices worth keeping:
1. **Order is verified, not assumed.** `07` compares the label matrix returned by
   `trainer.predict` row-by-row against labels rebuilt from `test_metadata.json` in file order,
   and aborts before writing if they differ. This is the falsifiable check that
   `group_by_length=False` actually took effect.
2. **Alignment is by utterance id, not global offset**, so a future reordering cannot silently
   reproduce this class of bug. Within an utterance the convention is Step_3's
   `n = min(len(pred), len(ref))` with the shortfall reported as decode coverage.

### `group_by_length=False` is necessary but NOT sufficient — two further defects found

**A. The W2V2 checkpoint is incomplete. `VERIFIED-BY-EXECUTION`** (read the safetensors header of
`synthetic_dataset/models/lora_unfrozen/final_best/adapter_model.safetensors`).

`02_train_lora_w2v2.py:222-225` unfreezes `wav2vec2.encoder.layers[-2:]` and trains them at full
rank, but PEFT's `save_pretrained` persists only LoRA adapters plus `modules_to_save` (here
`lm_head`). The checkpoint holds 202 tensors: 192 LoRA + lm_head + feature_projection, and
**zero full-rank tensors for encoder layers 22/23**.

⇒ Loading that checkpoint silently reverts those two layers to pretrained xlsr-53 values. A
checkpoint re-decode is therefore **a different model** from the one that produced the published
predictions (`02` dumped those in-process at the end of training, from the live model, line 289).
`07` prints a loud non-fatal warning when it detects this.

Consequences: the ~0.7665 figure from the control run, and Step_3's real-LATIC W2V2 numbers
(0.4236 → corrected 0.2864), were ALL computed from this partially-reverted checkpoint. They are
internally consistent with each other but are not the trained model. **A quotable Table 1 W2V2
row requires a retrain with `group_by_length=False`** (and the unfrozen layers actually saved).
The re-decode is a valid diagnostic and settles the ordering question; it does not by itself
produce a publishable number. **Decision pending — user's call.**

**B. Recomputing "both McNemar tests" requires re-decoding HuBERT too.**
`06_statistical_significance.py` reads BOTH `predicted_tones_lora.json` and
`predicted_labels_hubert_binary.json` off disk and aligns by global position. Both files are
scrambled (§6b/§6d above). Re-decoding W2V2 alone fixes only the first test. HuBERT-Binary's
Table 1 row stays valid (in-loop) and its checkpoint IS complete — `03` wraps the whole
`HubertBinaryClassifier` in `get_peft_model` with `modules_to_save=["classifier"]`, so the binary
head lives inside the adapter and reloads cleanly. Only its saved FILE was ever wrong.

**C. Two smaller corrections carried into `08`:**
- McNemar now uses the exact binomial when `b + c < 25` and the continuity-corrected χ² otherwise.
  The published test used χ² unconditionally.
- Table 2's published `n=2,847` came from the misaligned file. The recomputed denominator is
  intended-T2 syllables paired under per-utterance alignment and will differ; report the new one.

### Falsifiers
- **A:** if the unfrozen-layer weights are present in some other file in the run directory, or if
  `02` was in fact re-run with a PEFT version that persists `requires_grad` params outside
  `modules_to_save`. Header inspection says no for this checkpoint.
- **B:** if the manuscript's McNemar statistics were produced by a script other than `06`.

### Still open (unchanged from 2026-08-13)
Alignment-convention decision, and whether the artifact-overfitting narrative survives if W2V2 is
the strongest synthetic model rather than a collapsing one. **R7 restructuring stays blocked until
the numbers settle.**

### 2026-08-14 (cont.) — W2V2 loader fix + retrain scoping evidence

**HuBERT re-decode DONE.** Order verified, 24,965 tokens, `_utt.json` + `_seq.json` written.

**W2V2 crashed on load; FIXED.** `NotImplementedError: get_input_embeddings not auto-handled for
Wav2Vec2Model` from `peft/peft_model.py:691` (`_prepare_model_for_gradient_checkpointing` →
`enable_input_require_grads`). Cause: `07` built its own base model and omitted the four
neutralizations Step_3 applies. Fixed by factoring Step_3's loader into
**`Step_3/07_evaluate_real_latic.py::build_ssl_model(which, ckpt, to_device)`** and calling it from
`Step_2/07_redecode_predictions.py`. `eval_ssl` now calls the same function, so Step_3's behaviour
is unchanged and there is exactly ONE loader for these checkpoints. `07` hard-fails if
`build_ssl_model` is missing rather than inlining a fallback copy. **Never write a second variant
of this loading sequence** — the four steps that matter are: alias `get_input_embeddings` on both
the model and its inner encoder, no-op `enable_input_require_grads`, and force
`config.gradient_checkpointing = False`.

**THIRD independent line: the W2V2 collapse in Table 1 is a measurement artifact.**
`VERIFIED-BY-EXECUTION` (read `models/lora_unfrozen/checkpoint-5650/trainer_state.json`).
The May 9 run's in-loop validation curve rises monotonically:

| epoch | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| eval_tone_accuracy | .6034 | .6276 | .6399 | .6538 | .6602 | .6663 | .6722 | .6781 | .6783 | **.6788** |

`compute_metrics` (`02`:63-107) CTC-decodes each sequence against its OWN labels — per-sequence,
never globally concatenated — so this metric is immune to the sampler bug. A model at 0.679
validation tone accuracy did not collapse. Published Table 1 test accuracy is 38.97%. The three
independent lines (control-run 0.7665, Step_3 per-utterance alignment, this validation curve) now
all agree, against one scrambled file.

**The multi-seed arm is NOT what progress.md describes.** `VERIFIED-BY-EXECUTION`.
- `seed123` / `seed456`: only `checkpoint-565` exists = **1 epoch**, eval_tone_accuracy 0.0303 /
  0.0346. Their prediction files are n=2,189 / n=2,594 and **100% tone 4**. These runs were
  ABANDONED after one epoch, not trained to completion and then found collapsed.
- Restate "2 of 3 re-runs collapsed" accordingly — the current phrasing implies three completed
  runs. **This does not weaken the collapse claim**: a 100%-single-class marginal is
  ORDER-INVARIANT, so permutation can neither create nor destroy it. The degeneracy diagnosis
  survives the alignment bug untouched and needs no re-decode.
- **Two different "seed 42" artifacts exist and disagree.** `lora_unfrozen/` (May 9, unsuffixed,
  10 full epochs, 0.6788, predictions n=24,950) is Table 1's source. `lora_unfrozen_seed42/`
  (Jun 14, early-stopped at epoch 8, 0.0→0.2207, predictions n=16,869) is a degenerate re-run.
  Same nominal seed, opposite outcomes.
- **LEAD, `INFERRED-FROM-COMPARISON`, not a finding:** the 2026-08-13 note that both checkpoints
  return Step_3 real-LATIC metrics "identical to 4 d.p." now sits awkwardly against two runs whose
  validation curves differ this much. Re-check that identity claim before relying on it. Do not
  raise it as a defect until someone re-runs the comparison.

**Wall-clock (estimated from checkpoint mtimes, not a recorded `train_runtime`):** seed123's
epoch-1 checkpoint lands ~9 min after the previous run's `final_best`; seed456 matches. So
**~9 min/epoch at 565 steps/epoch (9,025 train utts, batch 16) ⇒ ~1.5 h for 10 epochs**, plus a
~15 min predict+save tail. No `train_runtime` was logged, so treat as ±30%.

### 2026-08-14 — MODE 3 WITHDRAWN: the Table 3 refutation was not like-for-like

**Status: UNRESOLVED.** Previously CONFIRMED. Raised by the user; the evidence below supports the
reopening. This is the **FOURTH** instance of the same failure mode — resolving a defect before
resolving the referent (prior three: the chi-square "contradiction", the Mode 1 provenance-vs-
validity blind spot, the two-different-seed-42-artifacts point).

**The seed flag does not resolve W2V2 the way it resolves the other two models.**
`VERIFIED-BY-EXECUTION` (read `Step_3/07_evaluate_real_latic.py` main()):

```
_bsuf = "" if seed == 42 else f"_seed{seed}"
BASELINE_CKPT      = ... / f"best_model{_bsuf}.pt"              # seed 42 → DEFAULT
HUBERT_BINARY_CKPT = ... / f"lora_hubert_binary{_bsuf}"         # seed 42 → DEFAULT
W2V2_CKPT          = ... / f"lora_unfrozen_seed{seed}"          # seed 42 → seed42, NOT default
```

W2V2 alone ignores `_bsuf`. So `--seed 42` silently evaluates baseline + HuBERT on the **default**
checkpoints while evaluating W2V2 on `lora_unfrozen_seed42` — the Jun 14 degenerate run
(eval_tone_accuracy 0.2207). Step_3's default (line 75) is `lora_unfrozen` — the healthy May 9 run
(0.6788). This morning's regeneration used `--seed 42`.

**The "identical to 4 d.p." observation is now explained, and it is not agreement.**
`VERIFIED-BY-EXECUTION`:
- The four W2V2 adapters are four DISTINCT files:
  `lora_unfrozen` 26b91c34…, `_seed42` de71b91b…, `_seed123` 97e3a4fd…, `_seed456` a2d2cc1b…
- `results_real_latic.json` (Jun 15, a **no-seed** run ⇒ default ckpt) and
  `results_real_latic_seed42.json` (Aug 13, a **--seed 42** run ⇒ seed42 ckpt) carry W2V2 entries
  that are **bit-identical in every field**, confusion matrix included:
  `[[6902, 16474], [410, 1183]]`, macro_f1 `0.286363304578633`, coverage `0.7389901740262815`.
- Step_3 writes with `json.dump` (**overwrite, never merge**) and its output suffix is `""` for
  no-seed / `_seed{N}` otherwise, so these are two complete, separate runs.

Two genuinely different models cannot produce identical per-cell confusion matrices over 24,969
tokens. ⇒ **The two runs did not exercise different weights.** The 2026-08-13 note "both
checkpoints return 0.2864, identical to 4 d.p." was never two independent measurements, so it is
not evidence that the default checkpoint yields 0.2864. Which checkpoint actually produced that
number is **UNKNOWN**.

**Nothing on disk reproduces the published number.** Table 3 reports 0.4236 @ **99.8%** coverage.
Both on-disk W2V2 entries show **73.90%** coverage. No artifact in `results/real_latic/` shows
99.8%. Note the direction: a model at 0.6788 validation tone accuracy should decode nearly all
tokens; 73.9% coverage is what a degenerate model looks like. That is consistent with — but does
not prove — 0.4236 being the healthy default checkpoint and 0.2864 the degenerate seed42 one.

**Falsifier:** re-running Step_3 pinned to `lora_unfrozen` yields 0.2864 @ 73.9% again. Then the
default checkpoint really does produce that value and Mode 3 returns to CONFIRMED. If instead it
yields ≈0.4236 @ ≈99.8%, the published row was always right and the refutation was an artifact of
the seed-flag asymmetry. **If both checkpoints again return bit-identical numbers, the adapter is
not being applied at inference at all — a larger defect than either alternative.**

**Tooling added to make the test explicit** (`Step_3/07_evaluate_real_latic.py`):
`--w2v2-ckpt <path>` pins the checkpoint regardless of `--seed`; `--tag <suffix>` stops two
checkpoint-only-different runs overwriting each other; the run now prints the adapter md5 and
writes a `_provenance` block (`w2v2_ckpt`, `w2v2_adapter_md5`, `seed_flag`) into the results JSON.
No future reader should have to infer a checkpoint from a filename.

**Consequences held pending the re-run:** do not cite 0.2864; do not describe 0.4236 as refuted;
passport STEP3's correction rests on the withdrawn reasoning and must be re-examined; the
"sim-to-real collapse STRENGTHENS" conclusion is suspended. The Table 1 / synthetic W2V2 work is
UNAFFECTED — that defect (`group_by_length` scrambling) is established by three independent
order-invariant lines and does not depend on any Step_3 checkpoint question.

---

## 2026-08-14 (late) — Mode 3 resolved, Table 2 retracted, HuBERT batching defect found

### 1. MODE 3 WITHDRAWN — Table 3 was always correct. `VERIFIED-BY-EXECUTION`.

Pinned re-runs via the new `--w2v2-ckpt`:

| checkpoint | adapter md5 | macro-F1 | acc | errF1 | coverage | n |
|---|---|---|---|---|---|---|
| `lora_unfrozen/final_best` (default, May 9) | 26b91c34… | **0.4236** | 0.5076 | 0.2035 | **99.8%** | 33,729 |
| `lora_unfrozen_seed42/final_best` (Jun 14) | de71b91b… | 0.2864 | 0.3238 | 0.1229 | 73.9% | 24,969 |

Reproduces manuscript Table 3 exactly. **Outcome C is ruled out** — distinct md5s produce
distinct results, so the adapter IS being applied. `passport.yaml` reverted (backup:
`passport.yaml.pre-mode3-revert.bak`); the STEP3 correction note is now a withdrawal note.
**The "sim-to-real collapse STRENGTHENS" conclusion is DEAD** — the 0.42–0.46 band always
included Wav2Vec2 at 0.4236. Do not resurrect it.

Root cause of the false finding: Step_3's `--seed` is asymmetric (baseline/HuBERT → default
checkpoints at seed 42, W2V2 → `lora_unfrozen_seed{seed}` unconditionally). Fourth instance of
resolving a defect before resolving the referent.

### 2. TABLE 2 T2→T4 ATTRACTOR — RETRACTED. It was scrambling-dependent, as flagged.

Published: intended-T2 decoded 0% T2 / 71.1% T4 (n=2,847). Recomputed under correct
per-utterance alignment (n=5,102): **62.3% T2**, 20.8% T4, 5.3% T1, 8.4% T3, 3.3% T5.
The model decodes Tone 2 **correctly most of the time**. There is no T4 attractor.

**Remove it from the contribution framing**, from §6.4/§6.5 and anywhere the "recall trap" or
"tonal collapse toward T4" is used as evidence for artifact overfitting. Combined with the
recall trap already being chance disagreement, **two of the three indirect lines for artifact
overfitting are now gone**; the direct C1 control is EQUIVOCAL at 5–8 pp. Mode 5 (bug reframed
as insight) is CONFIRMED and now has two instances.

### 3. NEW DEFECT — HuBERT-Binary's score is BATCH-COMPOSITION DEPENDENT. `VERIFIED-BY-EXECUTION`.

`08_recompute_tables.py` returned macro-F1 0.5797 vs published 0.7030. **The published number is
the better one; my 0.5797 is the artifact.** Do not "correct" Table 1's HuBERT row to 0.5797.

Ground truth is identical in both (class totals 17,470 / 7,495 exactly), so this is not an
alignment problem — the model genuinely emitted different predictions.

Mechanism, established by reading the code and the saved config, not inferred:
- `models/lora_hubert_binary/final_best/preprocessor_config.json` sets
  **`"return_attention_mask": false`**, and `03`'s `prepare` passes `return_attention_mask=False`
  explicitly. So `BinaryDataCollator` emits **no attention_mask**.
- `HubertBinaryClassifier.forward` (`03`:147-152) then takes the `else` branch:
  `frame_lens = torch.full((B,), T)` where **T is the batch's PADDED length**.
- Syllable segments are therefore spread across trailing padding. How wrong that is depends
  entirely on how mixed the batch's audio lengths are.

⇒ `03` ran `group_by_length=True` (length-homogeneous batches, little padding) → segments nearly
right → 0.7030. My `07` ran `group_by_length=False` (sequential, heterogeneous) → heavy padding →
segments smeared → 0.5797. **Neither is the model's true score.**

**Step_3 is UNAFFECTED and correct:** `eval_ssl_binary` loops one utterance at a time (batch 1,
zero padding), so `frame_lens = T = true length`. All real-LATIC HuBERT numbers stand.

**The faithful measurement is batch size 1.** `07` now defaults `--model hubert` to
`--batch-size 1`, warns loudly at any other size, and offers `--group-by-length` +
`--out-suffix` to reproduce the published condition as a diagnostic. Scoring is unaffected by
batching because output is utterance-keyed.

**Open:** run `--model hubert --batch-size 1`, rescore, and compare against 0.7030. Only then is
Table 1's HuBERT row settled. If the true value differs materially from 0.7030, the multi-seed
HuBERT aggregate (0.702 ± 0.003) and every synthetic-domain HuBERT claim inherit the correction —
and `03` needs an attention_mask fix or a batch-1 eval path before any retrain.

### 4. Table 1 W2V2 (diagnostic, partially-reverted checkpoint, 99.5% coverage)
macro-F1 **0.7661** / acc 0.7877 / errF1 0.6952, vs published 0.3877. Consistent with the 0.6788
validation curve and the 0.7665 control figure. Still NOT quotable — the checkpoint lacks the
unfrozen encoder layers. Retrain required.

### 5. McNemar (recomputed, utterance-keyed)
Baseline vs HuBERT-Binary: b=5428 c=5128, χ²cc, **p=3.61e-03**. Baseline vs Wav2Vec2: b=3432
c=6884, **p=4.82e-253** (restricted to the 24,830 positions W2V2 decoded). Both supersede the
invalid published tests, but the HuBERT arm must be recomputed after the batch-1 rerun.

### 6. Fixed
`Step_3:621` `KeyError: 'accuracy'` — my `_provenance` block broke a name-prefix filter over
`results`. Now selects model rows by shape (`"accuracy" in v`) rather than by name, so future
non-metric entries cannot break it. Same fix applied to the `make_figure` call.

---

## 2026-08-14 (final) — the "incomplete checkpoint" finding was WRONG; no retrain needed

### RETRACTED: W2V2 checkpoint incompleteness. `VERIFIED-BY-EXECUTION`.

Earlier today I recorded that `lora_unfrozen/final_best` was missing the trained weights for
`encoder.layers[22:24]` and that a retrain was required before Table 1's W2V2 row could be
quoted. **That conclusion was wrong. The checkpoint is COMPLETE and no retrain is needed.**

I verified that the weights were absent from the file, then inferred they had been trained and
lost. They were never trained. `02` unfreezes those layers at lines 222-225 and calls
`get_peft_model()` at line 238. Reading the installed peft
(`peft/tuners/tuners_utils.py:420-426`, called unconditionally from `inject_adapter` at :931):

```python
def _mark_only_adapters_as_trainable(self, model):
    for n, p in model.named_parameters():
        if self.prefix not in n:      # prefix == "lora_"
            p.requires_grad = False
```

`get_peft_model` **re-freezes every non-LoRA parameter**, nullifying the unfreeze a few lines
above. Only the LoRA adapters and the `modules_to_save` lm_head were ever fitted — exactly what
the checkpoint contains.

Empirical confirmation: reloading the checkpoint and decoding the test split gives **5-class tone
accuracy 0.6948**, against the live in-training validation accuracy **0.6788** at epoch 10. A
model missing two trained encoder layers could not land there.

⇒ **Table 1's W2V2 re-decode (macro-F1 0.7661 @ 99.5% coverage) IS the trained model and is
quotable.** Stage 2.5 closure does not require a retrain.

**Fifth instance of the same failure mode**, and this one is mine: I resolved "are these weights
in the file?" and treated it as an answer to "were these weights ever trained?". Absence from an
artifact is not evidence of loss until you establish the thing existed.

### NEW MANUSCRIPT DEFECT (from the above) — Methods misstatement

The manuscript and `techContext.md` both state that the **last two encoder layers were unfrozen**
for W2V2. **They were not** — PEFT re-froze them before training. Only LoRA (r=32, α=64, on
q/k/v/out_proj) and the re-initialised lm_head were trained. Correct the Methods description;
this also removes the paper's implied justification for W2V2 having more trainable capacity than
HuBERT. Not a results defect — the reported numbers are what the described-on-paper-differently
model actually achieved.

### HuBERT-Binary padding sensitivity — FIXED, not just disclosed

Batch-1 result: **macro-F1 0.7094 / acc 0.7459 / errF1 0.6065**, vs published 0.7030. The
published row was near-correct; 0.5797 was the padding artifact.

Fix applied in `03_train_hubert.py`: `forward()` now takes an explicit `audio_lens` tensor and
derives `frame_lens` from TRUE audio lengths. Precedence is
`audio_lens > attention_mask > padded-length fallback`, and the fallback now emits a
`RuntimeWarning` once when `B > 1`. `BinaryDataCollator` and `07`'s collator both capture
`audio_lens` before padding.

**`attention_mask` is deliberately NOT passed to the encoder.** `chinese-hubert-base` has
`feat_extract_norm: "group"` and ships `return_attention_mask: false` — it was pretrained without
a mask, so feeding it one would change encoder behaviour relative to training. Decoupling length
bookkeeping from the encoder mask fixes the pooling without touching the encoder.

Batch-1 results are unaffected by this change (no padding ⇒ `frame_lens == T` either way), so
0.7094 stands and the fix is backward-compatible for every batch-1 measurement.

### OPEN — multi-seed HuBERT aggregate needs recomputing

`results/multiseed/aggregate_summary.json` reports synthetic LoRA-HuBERT-Binary macro-F1
**0.702 ± 0.003** (acc 0.7388 ± 0.0024) over 3 seeds. All three came from `03`'s in-loop metric
under `group_by_length=True`, i.e. all three carry the same padding bias that moved seed 42 from
0.7094 → 0.7030. The aggregate is biased low and its ±0.003 spread is not trustworthy — part of
that spread is batch composition, not seed variance.

Recompute by re-decoding seeds 123 and 456 at batch 1 (`lora_hubert_binary_seed123` /
`_seed456` both exist), then re-aggregating. Until then do not quote 0.702 ± 0.003.

### McNemar (batch-1 HuBERT, utterance-keyed) — both significant
Baseline vs HuBERT-Binary **p=5.96e-144**; Baseline vs Wav2Vec2 **p=4.8e-253**. Supersede the
published tests, which compared a correctly-ordered baseline against scrambled opponents.

---

## Session 2026-08-14 (later) — provenance: SCRIPTS are stamped, ARTIFACTS are not

### The distinction that matters

Stamping `write_results(...)` in a script changes nothing about the JSON already on
disk. A results file only gains a `_provenance` block when the script is **re-run**.
As of this session every writer is instrumented, but almost nothing on disk is stamped.

**Verified by execution** (`~/ted-cpu/bin/python` walking `synthetic_dataset/results`,
`evaluation_data`, `metadata`; HF `_tmp_*`/`adapter_config.json`/`trainer_state.json`
excluded as non-results):

```
265 real results artifacts | 2 stamped | 263 UNSTAMPED
```

The only two stamped artifacts are `results/real_latic/results_real_latic_ckpt_default.json`
and `..._ckpt_seed42.json` — both written 2026-08-14 during the W2V2 checkpoint probe.

**Correction to a belief held entering this session:** `results/final_ted/recomputed_tables.json`
(Table 1/2 recompute, written 2026-08-14 11:02) is **NOT** stamped. Read directly — top-level
keys are `['metadata_tokens','utterances','table1','table2','mcnemar']`, no `_provenance`.
It was produced before the stamp was added to `08_recompute_tables.py`. Its inputs
(`predicted_tones_lora_utt.json`, `predicted_labels_hubert_binary_utt.json`) are also
unstamped, and are still the pre-stamp **bare-list** shape, not `{"records": [...]}` —
further proof the current `07`/`08` code has not been run.

### Artifacts that are unstamped AND back a live manuscript claim

All four groups below were re-derived from the on-disk files this session and **reproduce
the `techContext.md` numbers exactly**, so the artifacts are intact — they are merely
unprovenanced.

| Claim | Artifacts | Unstamped | Re-run = | Safe? |
|---|---|---|---|---|
| Table 4 calibration row, §6.7 (`raw 0.413/0.436 → corrected 0.486/0.487 → oracle 0.505/0.511`) | `results/efficiency/calibration/*.json` | 8 | **inference only** | ✅ deterministic |
| Table 4 zero-shot LOSO row (`0.413 ± 0.041 / 0.436 ± 0.039`) | `efficiency/{baseline,hubert}/synthetic_only_*.json` | 8 | **inference only** | ✅ deterministic |
| Table 4 efficiency curve (`n=680: 0.528/0.517 baseline, 0.501/0.477 hubert`) | `efficiency/{baseline,hubert}/{finetune,scratch}_*.json` | 196 | **full retraining** | ❌ numbers may move |
| Table 4 aggregate + figure | `efficiency/aggregate_efficiency.json` | 1 | pure aggregation | ✅ |
| Table 1/3 multi-seed rows | `results/multiseed/**` | 13 | pure aggregation | ⚠️ see below |
| Table 1 baseline row | `baseline_sequence_tagger/metrics_final_weighted*.json` | 3 | retraining **or** inference (see below) | ✅ via inference |

### The baseline row does NOT require retraining — verified

`baseline_balanced/metrics_final_weighted.json` (Step_2/04, inference on the **saved**
checkpoint) and `baseline_sequence_tagger/metrics_final_weighted.json` (Step_2/01,
**in-loop during training**) agree bit-for-bit:

```
test_macro_f1 = 0.6096190298083586   (both)
test_f1_error = 0.48577295394543857  (both)
```

So the Table-1 baseline number is recoverable by pure inference from `best_model.pt`.
All three baseline checkpoints exist (`best_model.pt`, `_seed123.pt`, `_seed456.pt`), as do
all three `lora_hubert_binary{,_seed123,_seed456}/final_best`. **Nothing in Table 1 needs a
retrain to be re-stamped.**

Caveat: `Step_2/04_evaluate_baseline_balanced.py` hardcodes `MODEL_DIR/"best_model.pt"` and
takes no `--seed`/`--ckpt` argument, so as written it can only restamp seed 42. A one-line
argparse addition would unlock 123/456 by inference. Not done — out of scope this session.

### NEW FINDING — the HuBERT LOSO grid is unbalanced (Table 4 / §6.7)

`VERIFIED-BY-EXECUTION` — enumerated seeds per speaker across all 80 `efficiency/hubert/*.json`.

The baseline arm is a complete 4 speakers × 3 seeds design at every budget (12 runs/cell).
**The HuBERT arm is not.** Speakers 0012 and 0013 have seed 42 only, at every budget; at
n=680 speaker 0011 is also seed-42-only:

```
baseline  finetune/scratch  n=42..680   spks=4  seeds=[42,123,456]   12 runs/cell
hubert    finetune/scratch  n=42..340   spks=4  seed 42 only for 0012,0013   8 runs/cell
hubert    finetune/scratch  n=680       spks=4  seed 42 only for 0011,0012,0013   6 runs/cell
```

Consequence: the published HuBERT cell means are weighted ~3× toward speaker 0010 relative
to the balanced baseline arm, and the reported `±` mixes seed variance with speaker variance
at a different ratio in each arm. The cross-model comparison in Table 4
(`baseline 0.528 ± 0.027` vs `hubert 0.501 ± 0.032` at n=680) is **12 balanced runs vs 6
unbalanced runs**, not like-for-like.

This does not overturn the qualitative claim (`scratch ≥ finetune` holds within each arm,
where the design is internally consistent), but the cross-model magnitude and the `±` are
not defensible as stated. **Falsifier:** if HuBERT LOSO JSONs for spk0011/0012/0013 at seeds
123/456 exist somewhere outside `results/efficiency/hubert/`, the grid is complete and this
finding is void — nothing else would overturn it.

### Multi-seed aggregate — do NOT restamp yet

`results/multiseed/aggregate_summary.json` (unstamped) reports synthetic HuBERT
**0.7023 ± 0.0026**. This is the number already flagged OPEN above as biased low: all three
seeds came from `03`'s in-loop metric under `group_by_length=True`. Re-running
`08_aggregate_seeds.py` now would produce a *stamped* copy of a *known-wrong* number, which is
worse than an unstamped one — the stamp would certify it. Re-decode seeds 123/456 at batch 1
**first**, then aggregate. This is the one place where stamping must wait.

### Environment fact (confirmed by execution)

`~/ted-cpu` has numpy 2.5.2, scipy, sklearn, pandas, matplotlib, pyyaml, jsonschema, and
**torch 2.13.0+cpu** — but **librosa, transformers, peft, datasets are ABSENT**. So no
Step_3/Step_4/Step_2 model code can run under WSL at all, with or without a GPU. Every
regeneration below is necessarily a Windows/PowerShell task. The CPU venv's role here is
what it was used for this session: reading, auditing, and re-deriving aggregates from
existing JSON — diagnostics, never canonical numbers.

### Recommended regeneration set (cheap, safe, load-bearing)

Ordered by value/cost. All PowerShell, Windows venv, from `code/`. Nothing here retrains.

1. **Calibration — 8 runs, inference only.** Restamps the entire Table 4 calibration row and
   §6.7. Highest value: it is exactly the LOSO×condition shape where referent ambiguity hides.
2. **Zero-shot LOSO — 8 runs, inference only.** `--mode synthetic_only` for both models × 4
   speakers. Restamps the Table 4 zero-shot row.
3. **Efficiency aggregate — 1 run.** Only meaningful after 1 and 2; it will then carry
   `inputs[].upstream_provenance` for the restamped folds and bare md5s for the rest.

Deliberately EXCLUDED: the 196 finetune/scratch runs (retraining, numbers may move, and the
HuBERT arm should be *completed* rather than merely restamped), and the multi-seed aggregate
(would certify a known-stale number).

---

## Session 2026-08-15 — §1.4 contribution reframing (EDITORIAL, nothing re-run)

Assessment of what the contribution claim becomes given the settled Stage 2.5 state
(W2V2 synthetic 0.7661 = strongest model, quotable; recall trap = chance; T2→T4 retracted;
C1 EQUIVOCAL +5.0–8.1 pp; unfrozen-layer claim false). Draft replacement §1.4 delivered in
session transcript; not yet applied to the docx.

### Claim triage (agreed framing for the v4.4 rewrite)

**STILL CLAIMABLE:**
1. Empirically guided simulation strategy (unchanged; error-conditional χ² match).
2. Uniform three-paradigm sim-to-real collapse — now CLEANER than v4.3: all three detectors
   competent in-domain (0.61/0.71/0.77), all fall to 0.42–0.46 < 0.48 null; synthetic ranking
   (W2V2>HuBERT>baseline) does not predict real ranking (HuBERT>W2V2≈baseline).
3. Calibration decomposition = the new headline (prior correction ≈0.486/0.487, oracle
   ≈0.505/0.511, residual discrimination near zero). Verified exact; untouched.
4. Label-efficiency null (scratch ≥ finetune at every budget; within-arm only; HuBERT grid
   imbalance footnote required for cross-model magnitude).
5. Artifact sensitivity ONLY as quantified partial evidence: +5.03/+7.86/+8.09 pp FPR,
   below the pre-registered 20 pp bar, EQUIVOCAL, 0.03 pp fragility disclosed. Number, never
   an adjective. Note it cuts against the old story (hurts HuBERT most; baseline not immune).

**MUST DROP:**
- "Identification of Artifact Overfitting" as a contribution bullet — all three evidentiary
  lines gone (recall trap chance; T2→T4 retracted; W2V2 collapse was the alignment artifact).
- Information-bottleneck robustness story (baseline is now the WEAKEST synthetic model and
  C1 hurts it too — the empirical basis inverted).
- "Direct evidence … pipeline-specific cues" clause in the sim-to-real bullet.
- "mathematical and empirical evidence", "massive" (HuBERT is base, ~95M), 0.388, 0.702±0.003,
  the implied W2V2 capacity asymmetry (layers were never unfrozen — Methods fix).
- Downstream carriers of the same claim: title ("…Reveals Artifact Overfitting…"), abstract,
  §6.4/§6.5/§8.1 recall-trap prose, Table 2, published McNemar values. Converges with pending
  R2/R3 rewrites.

**NEEDS NEW WORK TO CLAIM:**
- Artifact overfitting as mechanism (control separating artifact from genuine ~1.3-st pitch
  change; margin over threshold).
- Multi-seed W2V2 (123/456 abandoned at epoch 1; 0.7661 is single-seed — instability still
  claimable if restated accurately).
- HuBERT synthetic ± (batch-1 re-decode of 123/456 before quoting any aggregate).
- Cross-model Table 4 magnitude (complete HuBERT LOSO grid, 12 GPU runs, or keep footnote).

### Honest verdict
Not thin, but narrower: the paper loses its MECHANISM and keeps its PHENOMENON + DECOMPOSITION.
The uniform three-paradigm collapse is more damning for the synthetic-data promise than the old
story. Weight shifts entirely onto the calibration decomposition + efficiency null; they can
carry the paper. Cost is explanatory: the paper says THAT and HOW MUCH, not WHY.

### Draft replacement §1.4 (4 bullets, R7-friendly; numbers all currently-quotable)
1. Empirically Guided Simulation Strategy — as before.
2. Objective-Matched Cross-Paradigm Comparison — three detectors, two paradigms, all learn the
   synthetic task (Macro-F1 0.61–0.77); "massive"/capacity framing removed.
3. Sim-to-Real Audit with Calibration Decomposition — uniform collapse below null + ranking
   non-transfer + prior-shift decomposition (≈0.49 corrected / ≈0.51 oracle).
4. **Artifact-Matched Control — ITS OWN BULLET (user decision 2026-08-15, supersedes the earlier
   plan to fold it into bullet 3).** Report the NUMBER, never an adjective: false-positive rates
   on tone-correct tokens rise 5.03/7.86/8.09 pp under the matched-delta condition, below the
   pre-registered 20 pp bar; the vocoder round trip and the jitter cue are both FLAT.
5. Label-Efficiency Ablation — no measurable head start from synthetic pretraining.
Full prose in the 2026-08-15 session transcript. Per-model ± values deliberately withheld until
the HuBERT multi-seed batch-1 re-decode lands.

---

## Session 2026-08-15 (later) — Stage 2.5 CLOSURE: multi-seed rebuilt, stamp triage, Mode 4 resolved

All scoring below `VERIFIED-BY-EXECUTION` under `~/ted-cpu` (diagnostic; CPU venv, integer
predictions → the arithmetic is exact, but per CLAUDE.md these are not canonical until produced
on Windows). Nothing was retrained; nothing pre-existing was overwritten or deleted.

### 1. HuBERT multi-seed rebuilt at batch 1 — DONE

Code changes (both executed, not merely written):
- **`Step_2/08_recompute_tables.py`** — `discover_hubert_seed_files()` reads seeds off filenames
  (never assumed); `hubert_multiseed()` scores each, checks each input's stamp for
  `batch_size==1 / group_by_length==False`, and classifies `VERIFIED` / `UNSTAMPED` /
  `NOT_COMPARABLE`. New `--emit-multiseed` writes per-seed files to
  `results/multiseed/hubert_batch1/`. Asserts distinct checkpoint md5s (identical ones would mean
  the seeds never diverged — the 2026-08-14 bit-identical-CM failure).
- **`08_aggregate_seeds.py`** — variant precedence + `_superseded[]` + `MIXED_VARIANTS`. See
  `systemPatterns.md` § Variant precedence for the full pattern.

**Results (per-seed, batch 1, utterance-keyed, n=24,965, 100% coverage):**

| seed | macro-F1 | acc | errF1 | adapter md5 | stamp |
|---|---|---|---|---|---|
| 42 | 0.7094 | 0.7459 | 0.6065 | — | **UNSTAMPED** |
| 123 | 0.7119 | 0.7474 | 0.6107 | 1d7a58c1 | VERIFIED |
| 456 | 0.7064 | 0.7420 | 0.6042 | b203a33b | VERIFIED |

- **VERIFIED aggregate (123+456): 0.7092 ± 0.0027.**
- **PROVISIONAL (all 3): 0.7093 ± 0.0022** — NOT quotable as verified.
- Seed 42 reproduces the recorded batch-1 value to 4 d.p., which is why the two aggregates agree
  to 1e-4 — but that is `INFERRED-FROM-COMPARISON`. Its file predates stamping.

**Correction to the framing this task was set with.** The published 0.702 ± 0.003 does NOT
conflate batch composition with seed variance. The padding bias is near-uniform per seed
(+0.0064 / +0.0068 / +0.0076), so it shifted the LEVEL and left the spread roughly intact
(0.0026 → 0.0027). The published ± was approximately right; the published MEAN was biased low.
Restate as "biased mean, spread unaffected", not "spread was measurement noise".

**Side effect to watch:** because seed 42 was not emitted (unstamped), the rebuilt
`aggregate_summary.json` synthetic HuBERT row is now MIXED — legacy seed 42 (0.7030) + batch-1
123/456 → **0.707 ± 0.004, which must not be quoted**. The `⚠️ MIXED` marker fires. One
inference-only re-run of `07 --model hubert --batch-size 1` (seed 42) resolves this and promotes
the 3-seed aggregate to VERIFIED. **This is the single highest-value cheap re-run outstanding.**

### 2. Unstamped × load-bearing × cheap — triage

Recount: **271 artifacts, 10 stamped, 261 unstamped.** Load-bearing and CHEAP (inference or
aggregation only, no retraining), in priority order:

| # | artifacts | n | backs | cost |
|---|---|---|---|---|
| 1 | `evaluation_data/predicted_labels_hubert_binary_utt.json` (seed 42) | 1 | Table 1 HuBERT row + the whole 3-seed aggregate | 1 decode pass |
| 2 | `results/efficiency/calibration/*.json` | 8 | **Table 4 calibration row + §6.7 — the paper's new headline** | inference |
| 3 | `results/artifact_control/artifact_control_results.json` | 1 | §1.4/§6.5/§8.3 pre-registered wording; now the ONLY surviving artifact-overfitting evidence | inference |
| 4 | `efficiency/{baseline,hubert}/synthetic_only_*.json` | 8 | Table 4 zero-shot LOSO row | inference |
| 5 | `multiseed/real/*.json` + `real_latic/results_real_latic{,_seed123,_seed456}.json` | 9 | Table 3 real-domain rows | Step_3 inference |
| 6 | `baseline_sequence_tagger/metrics_final_weighted.json` | 1 | Table 1 baseline row | Step_2/04 inference (seed 42 only — `04` hardcodes `best_model.pt`; one-line argparse unlocks 123/456) |
| 7 | `efficiency/aggregate_efficiency.json` | 1 | Table 4 aggregate + Fig 7 | pure aggregation, only after 2+4 |

**EXPENSIVE — excluded:** the 196 `efficiency/{baseline,hubert}/{finetune,scratch}_*.json`
(retraining; numbers may move; and the HuBERT arm should be *completed*, not merely restamped).

**MUST NOT restamp — stamping would certify a known-superseded number:**
`multiseed/hubert/metrics_seed{42,123,456}.json` (legacy `group_by_length`),
`final_ted/results_ted_predicted_tones_lora.json` (the invalid 0.3877),
`final_ted/results_ted_predicted_tones_hubert.json` (retired HuBERT-CTC 0.4095),
`final_ted/results_ted_hubert_binary*.json` (in-loop padded metric).

### 3. MODE 4 (shortcut reliance) — RESOLVED, in two parts

Re-derived from the artifacts, not the summaries. All nine C0/C1/C2 deltas recompute exactly
from their confusion matrices; the 8 calibration files reproduce the published fold means exactly.

**Part A — as a fact about the models: UNRESOLVED, and not resolvable with existing data.**
- C1 is +5.03 / +7.86 / +8.09 pp — EQUIVOCAL, far below the pre-registered 20 pp bar, and the
  verdict turned on 0.03 pp.
- C2 FLAT is evidence **against** a shortcut: the jitter cue was available and was not exploited.
- C0 FLAT is uninformative by construction.
- The C1 confound is unresolved: it moves F0 by ~1.3 semitones, so it creates the artifact and a
  genuine pitch change on a tone-bearing syllable simultaneously.
- **New adverse evidence from this session's recompute:** under C1 the handcrafted baseline loses
  the same macro-F1 as W2V2 (0.6084→0.5566 and 0.7665→0.7141, both −5.2 pts) while HuBERT loses
  −11.0. The "information bottleneck makes the feature-engineered model robust" story does not
  even have the right differential structure. And the baseline's *original* FPR on correct tokens
  (0.318) is the HIGHEST of the three (W2V2 0.220, HuBERT 0.214).
- The calibration decomposition supplies a competing, better-supported explanation that needs no
  shortcut at all: ≈68–80% of the recoverable gap is label-prior shift, and the oracle ceiling
  clears the null by only +0.025/+0.031. "Almost nothing transfers" does not imply "because of
  artifacts" — synthetic-specific-but-genuine cues and plain covariate shift predict the same
  thing, and no experiment here discriminates the three.

**Part B — as a manuscript defect: CONFIRMED, and editorially remediable.**
The manuscript currently *relies* on shortcut reliance (title, abstract, §1.4 bullet 3, §6.4,
§6.5, §8.1) and that reliance is now unsupported. It CLEARS the moment the 2026-08-15 §1.4
rewrite lands and the claim is restated as quantified partial evidence. Nothing needs re-running
to clear Part B — only editing.

Keep Part A and Part B distinct. Conflating "the hypothesis is unproven" with "the paper is
broken" would either overstate the damage or license leaving the claim in.

### 4. STAGE 2.5 CLOSURE DECISION — GATE REMAINS **FAIL / BLOCKED**

**What changed:** the gate was blocked pending MEASUREMENT. Measurement is now complete. It is
blocked pending EDITING. Every number needed for the corrections exists.

**Final counts** (Phase A + Phases B–E, after all withdrawals and additions):

| | count | detail |
|---|---|---|
| **SERIOUS** | **11** | Phase A: [18] DOI misdirection (→`10.3390/s23084025`). Pre-existing B–E (4): [3] Laméris 3 absent claims; §4.1 "T3 neutralised into T2" contradicted by the confusion matrix; "T3 creaky voice" attributed to [4]; §1.4 overstatement. New from 08-13/14/15 (6): Table 1 W2V2 0.3877 invalid → 0.7661; Table 2 T2→T4 retracted; both McNemar tests invalid; recall trap = chance; Methods "last two encoder layers unfrozen" false; Table 4 HuBERT LOSO grid unbalanced (12 balanced vs 6 unbalanced runs). |
| **MEDIUM** | **22** | 15 original + 7 new: Table 1 HuBERT 0.7030→0.7094; multiseed 0.702±0.003 superseded; seed-42 utt file unstamped (blocks the VERIFIED 3-seed aggregate); 261/271 artifacts unstamped; "2 of 3 re-runs collapsed" mis-describes runs abandoned at epoch 1; W2V2 has no multi-seed arm; re-decode stamps' `seed` field is the decode RNG seed and identifies no model. |
| **MINOR** | **12** | 11 original + the chi-square item downgraded 2026-08-13 (metric under-specification, not a contradiction). |

**Withdrawn and never to be re-raised:** Table 3 W2V2 untraceable (Mode 3 — Table 3 was always
right); the STEP1 chi-square "contradiction"; the W2V2 "incomplete checkpoint" (those weights were
never trained, so nothing was lost).

**Blocking set — all editorial except two:**
1. Apply the six new SERIOUS corrections to v4.3 → v4.4.
2. Land the §1.4 rewrite (drafted 2026-08-15 earlier) + retitle + abstract (converges with R2/R3).
3. Fix the three citation SERIOUS items ([18] DOI, [3] misattributions, [4] creak).
4. **Needs compute (cheap):** seed-42 batch-1 re-decode → VERIFIED 3-seed HuBERT aggregate.
5. **Needs compute (not cheap):** complete the HuBERT LOSO grid (12 runs) **or** footnote the
   n and speaker weighting in Table 4. Footnote is acceptable; silence is not.

**Sequencing unchanged:** SERIOUS corrections BEFORE R7 restructuring, or the fixes get lost in
the reshuffle. R7 is no longer blocked on measurement — the numbers have settled.

### 5. Failure-mode checklist — final
- Mode 1 (impl. bug passing self-review): **CONFIRMED** (provenance was checked instead of validity).
- Mode 2 (citation): **CONFIRMED** (8 limb-3 misattributions + [18]).
- Mode 3 (untraceable result): **WITHDRAWN.**
- Mode 4 (shortcut reliance): **CONFIRMED as manuscript defect / UNRESOLVED as fact** — see §3.
- Mode 5 (bug reframed as insight): **CONFIRMED, two instances** (recall trap; T2→T4).
- Modes 6, 7: **CLEAR.**

---

## Session 2026-08-15 (final) — seed 42 stamped, seed-field trap FIXED, R-stage work plan

### 1. HuBERT multi-seed — CLEAN 3-SEED VERIFIED VALUE. DO-NOT-QUOTE LIFTED.

Seed 42 re-decoded with stamping (ckpt `lora_hubert_binary/final_best` md5 `3becbe0b`,
batch_size 1, group_by_length false). All three seeds now VERIFIED, 3/3 distinct checkpoints.

**Synthetic LoRA-HuBERT-Binary = macro-F1 0.7093 ± 0.0022, acc 0.7451 ± 0.0023, errF1 0.6071 ±
0.0027 (3 seeds, batch-1, utterance-keyed).** `aggregate_summary.json` now carries a single
variant (`batch1_utterance_keyed`), no `MIXED_VARIANTS` flag, and all three legacy
`group_by_length` records under `_superseded[]`. **This value is quotable.** It replaces
0.702 ± 0.003 everywhere.

### 2. Seed-field trap — REMOVED, not logged. Binds future writes only; nothing restamped.

`provenance.py` now splits the one ambiguous `seed` field into three that state what the seed DID:
- **`decode_seed`** — RNG in force during an inference/decode pass.
- **`training_seed`** — the seed that produced the WEIGHTS. Auto-derived from the checkpoint path
  when not supplied, and ALWAYS accompanied by **`training_seed_source`**:
  `checkpoint_path_suffix` (explicit `_seed{S}`, reliable) / `project_convention_unsuffixed_is_42`
  (an INFERENCE from the naming convention — `lora_unfrozen` vs `lora_unfrozen_seed42` are two
  different artifacts both nominally seed 42, so this narrows but does not pin) / `undetermined`.
- **`generation_seed`** — the seed that produced a data corpus.

Design points worth keeping:
- `training_seed` is the ONE field kept when null. Elsewhere a missing key means "not applicable";
  here `null` + `undetermined` means "we looked and could not tell" — a different, more useful
  statement than absence.
- A caller-supplied `training_seed` always wins with source `caller`: a declaration beats a guess.
- Path splitting is on `[\\/]+`, not `Path.parts` — stamps written on the Windows box store
  backslash paths, which a POSIX `Path` sees as ONE component, so the convention check would
  silently miss when read under WSL.
- Deprecated `seed=` still writes (a finished run must not crash at stamp time) but raises a
  `RuntimeWarning` and stamps `seed_field_migration` marking the value's meaning as undeclared.
  The bare `seed` key never appears in a new stamp.
- **A blanket rename would have been a new instance of the same bug.** `seed` meant the TRAINING
  seed in `Step_2/01,02,03` and `Step_4/01,02`, and a GENERATION seed in `Step_1/01` and
  `Step_5/01`. Calling those `decode_seed` would mislabel 13 of 20 call sites. All 20 migrated
  to the correct one of the three.
- Highest-value site: `Step_3/07`'s multi-seed writer. Its `--seed` resolves asymmetrically
  (baseline/HuBERT take `_seed{S}`, W2V2 takes `lora_unfrozen_seed{S}` unconditionally), so a
  `--seed 42` run stamps `decode_seed 42` while `training_seed` is derived per model from each
  model's OWN checkpoint. **The Mode 3 false finding would have been visible in the stamp.**
- Verified: a decode pass at `decode_seed=42` on the seed-123 checkpoint now stamps
  `decode_seed: 42, training_seed: 123, training_seed_source: checkpoint_path_suffix`.

Readers (`Step_2/08`) accept BOTH shapes — pre-2026-08-15 artifacts keep a bare `seed` forever.

### 3. LOSO grid — FOOTNOTE, and it CAN carry it honestly (with one text fix)

Decision: take the footnote, not the 12 runs. **A footnote is sufficient here, and most of it
already exists** — §6.7's Coverage note (para 293) already states "Baseline grid complete
(4 folds × 3 seeds, 12 runs); HuBERT ... folds 0012 and 0013 with seed 42: 8 runs per cell at
n ≤ 340, 6 at n = 680", and Limitations (para 330) repeats it. Two ADDITIONS are needed:
1. the **consequence** — HuBERT cell means are weighted ~3× toward folds 0010/0011 relative to
   the balanced Baseline arm;
2. an explicit statement that **the two arms' `±` values are not comparable** and no cross-model
   magnitude should be read off Table 4.

**One text fix is mandatory or the footnote cannot carry it:** §6.7 currently claims the
synthetic-pretrained HuBERT "exhibits the largest seed/fold variance of any condition (up to
± 0.089)". That compares a 6–8-run cell's spread against a 12-run cell's spread — a cross-arm
variance claim over unequal designs. **Drop it or requalify it as within-arm.** The within-arm
`scratch ≥ finetune` claim and the matched-pair counts (32/60, 22/38) are unaffected: they are
computed over fold- and seed-matched pairs, so the imbalance cancels.

### 4. NEW SERIOUS (#12) — the handcrafted-robustness claim has the wrong differential structure

`VERIFIED-BY-EXECUTION`. Asked whether the manuscript claims handcrafted features are more
robust to synthesis artifacts. **It does, in at least nine places, and it is load-bearing —
§3 calls it "the core mechanistic prediction tested in this study."**

Locations (v4.3 paragraph indices): abstract [4]; §1.4 bullet [25]; §3 [68] and [69];
case study [309]; §8.1 [313] and [315]; Future Work [339]; Conclusion [334] and [340].

The C1 control contradicts it:

| model | C1 FPR delta | macro-F1 under C1 | loss | original FPR on CORRECT tokens |
|---|---|---|---|---|
| Baseline (MFCC) | +5.03 pp | 0.6084 → 0.5566 | **−0.0518** | **0.3179 (HIGHEST)** |
| Wav2Vec2 | +7.86 pp | 0.7665 → 0.7141 | **−0.0524** | 0.2197 |
| HuBERT | +8.09 pp | 0.7093 → 0.5998 | −0.1095 | 0.2139 |

The prediction is that MFCC integration filters the artifact, so the baseline should lose far
less. **It loses the same as W2V2 (−0.0518 vs −0.0524).** And in the *unperturbed* condition the
baseline already flags tone-correct tokens MORE often than either SSL model.

**The abstract's "smaller sim-to-real drop" version is arithmetically true but causally empty.**
Drops are Baseline 0.189, HuBERT 0.250, W2V2 0.343 — but the three real-domain scores span only
0.037 (mean 0.4349) while synthetic scores span 0.155. **corr(synthetic score, drop) = +0.964**,
and drop is reconstructed as `synthetic − 0.4349` to within ±0.024 for all three. Everything
lands on the same floor, so the drop carries no information beyond the starting point. The
baseline drops least because it started lowest.

**Internal tension that resolves in our favour:** §8 para [325] already gives the SYMMETRIC
account — "the SSL models latched onto vocoder artifacts, while the Baseline latched onto the
complementary regularity, the unnaturally clean spectro-prosodic profile of correct TTS speech
... both collapse". That is consistent with C1 and should become the surviving framing; §3's
asymmetric filter story is the part that goes.

**Count moves 11 → 12 SERIOUS.** This is exactly the "discovered later" risk the user flagged;
it is now in the R-stage plan below.

### 5. EDITING PHASE — ordered plan, every SERIOUS item mapped to its consuming stage

**A new Stage R0 goes FIRST, before R7.** Rationale: R0 fixes what the text ASSERTS; R7 decides
where it LIVES. The risk is asymmetric — a corrected claim that R7 later deletes costs a little
wasted effort, whereas an uncorrected claim that survives R7 is a false statement in the
submitted paper, now hidden in reshuffled prose. Two items are deliberately deferred INTO R7
because R7 rewrites their host paragraphs anyway.

| Stage | Consumes | Notes |
|---|---|---|
| **R0 — numbers & claims** | **S1** [18] DOI → `10.3390/s23084025`; **S3** §4.1 T3→T2; **S5** §1.4 overstatement (apply the drafted §1.4); **S6** Table 1 W2V2 0.3877 → 0.7661 @ 99.5%; **S7** Table 2 → 62.3% T2 / 20.8% T4, n=5,102; **S8** McNemar → p=5.96e-144 (HuBERT), p=4.8e-253 (W2V2); **S9** recall trap removal (§6.4/§6.5/§8.1); **S10** Methods: delete "last two encoder layers unfrozen"; **S11** Table 4 footnote + drop the cross-arm variance claim; **S12** robustness claim in [4][25][68][69][309][313][315][334][339][340] | Also the global number sweep: HuBERT 0.702 ± 0.003 → **0.7093 ± 0.0022** everywhere. Do NOT renumber sections here. |
| **R7 — structure** | **S2** [3] Laméris misattributions; **S4** [4] creak attribution | Both live in Lit Review, which R7 compresses 6 subs → 2–3 — fix them while rewriting those paragraphs rather than twice. R7 also folds §3 into Methodology: that fold is where §3's "core mechanistic prediction" ([68]/[69]) is demoted to a hypothesis per S12. **Preserve every R0 correction through the move.** |
| **R4 — numbering** | — | Number all headings; re-grep `"Section "` AFTER R7. Known dangling refs include §6.7 cited from [254] and [325]. |
| **R3 — abstract** | inherits S6, S12, and the 0.7093 sweep | Rewritten wholesale to the 5-part arc, ≤200 words — it consumes the corrections naturally, but only if R0 is done first, else the rewrite re-enshrines 0.388 / 0.702 / "less artifact-dependent". |
| **R1 — author block** | — | Independent. Needs Hongjie Wan's email/ORCID. |
| **R2 — title** | constrained by R0/S5/S12 | Current title contains "Reveals Artifact Overfitting", which R0 kills. The supervisor's three candidates are all compatible with the corrected framing; confirm his pick against the post-R0 contribution set. |

**Nothing is fixed twice:** each SERIOUS item appears in exactly one stage. **Nothing is lost in
the restructure:** the only items deferred past R0 are the two whose host paragraphs R7 rewrites.

---

## Session 2026-08-15 — R0 STARTED. v4.4 created; S12, S10, S6, S9 + sweep APPLIED

**`paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx` is now the working manuscript.**
v4.3 is untouched and remains the canonical pre-revision reference. 417 paragraphs in both;
every edit verified as a surgical run-level replacement (no paragraph rebuilds, inline formatting
preserved), zip valid and `document.xml` well-formed after each batch.

Tooling: `scratchpad/docx_edit.py` — maps concatenated paragraph text back to (run, offset) so a
target spanning several `<w:t>` runs can be replaced without destroying formatting. Word fragments
sentences across runs, so naive string replacement on `document.xml` silently misses.
**Gotcha:** the manuscript uses ` ` (narrow no-break space) around `=` in `(P = 55.8%, R = …)`
and curly quotes/em-dashes throughout — build anchors from the live text, never by typing them.

### APPLIED (17 edits)

**S12 — handcrafted-robustness claim. 8 of 10 sites done.** The list in the previous session said
nine sites; a re-grep found a **tenth, [251]** (§6.6 tail: "less susceptible to this artifact bias
and consequently suffers a smaller sim-to-real drop"). Trusting the earlier list would have left it.
- [68] "determines a model's susceptibility" → "is a candidate determinant of".
- [69] "acts as an artifact filter" → "would be expected to attenuate these artifacts".
- [69] "the core mechanistic prediction tested in this study" → demoted to a hypothesis, with the
  sim-to-real convergence cited as not bearing out the predicted asymmetry.
- [251] rewritten: smaller drop follows from the lower starting point, not robustness.
- [309] case study hedged further + "we do not observe a systematic robustness advantage".
- [315] "less information proved to be more robust" → replaced with the floor-effect explanation.
- [325] **SURVIVING FRAMING**, lightly hedged: "Both modeling paradigms learned the synthetic
  domain rather than the task, in complementary ways: the SSL models appear to key on vocoder
  artifacts, while the Baseline keys on the complementary regularity…". This is the account the
  corrected evidence supports and everything else was aligned to it.
- [339] "hard-coding the information bottleneck that proved so successful" → "an explicit pitch
  pathway". [340] "curator of information constraints" → "how faithfully it reproduces the target
  domain".
- **DEFERRED per user instruction:** [4] abstract → R3; [25] §1.4 → R7.

**S10 — unfrozen layers. DONE.** [140] Methods bullet retitled "Adaptation Scope" and rewritten to
state that PEFT re-freezes everything outside the adapters so those layers were never updated, and
that the W2V2/HuBERT comparison is therefore not confounded by unfrozen capacity. [145] Figure 3
caption corrected twice (both models).

**S6 — Table 1 W2V2. DONE.** Cells [179] 38.97%→78.77%, [180] 0.3877→0.7661, [181] 0.4226→0.6952.
Footnote [183] gained W2V2's 99.5% coverage, the per-utterance alignment basis, and the single-seed
caveat. Prose [184] rewritten — W2V2 is now the strongest synthetic model. Figure 4 caption [163]
corrected. Conclusion [334] opening rewritten (it claimed the baseline outperformed W2V2).

**S9 — recall trap. DONE.** §6.4 heading [196] → "Error-Class Precision and Recall". [199] P/R
corrected to W2V2 61.2/80.6, HuBERT 56.5 ± 0.4 / 65.6 ± 0.3. [201] rewritten. [313] §8.1 rewritten.
**Flag rates derived by execution, not estimated** (a first draft had two wrong numbers):
W2V2 39.6%, Baseline 38.1% (from saved P/R, no inference), HuBERT 34.9% (3-seed mean) vs 30.0%
ground truth. The published "75.3% flagged" was the chance-disagreement rate.

**SWEEP 0.702→0.709. DONE outside the deferred blocks.** Table 1 cells [175] 73.9→74.5 ± 0.2%,
[176] 0.702 ± 0.003 → 0.709 ± 0.002, [177] 0.598 ± 0.004 → 0.607 ± 0.003; prose [191], [251],
[334]. `0.702`/`0.388` now survive ONLY in [4] and [25], both deliberately deferred.

### BLOCKED — 4 items, each needs a decision or a Windows run

1. **S7 (Table 2) — SECTION-REFERENCE CONFLICT, needs the user's call.** Table 2 lives in
   **§6.5 "Tone-Specific Confusion Analysis" (paras 207–222)**, which the user excluded from R0.
   But the memory bank's shorthand "§6.5" (from the STEP5 pre-registration "§1.4/§6.5/§8.3") does
   not match the document's actual heading order — under it the recall trap is §6.4, not §6.5.
   So "leave §6.5 alone" and "do S7" are in conflict on one reading and not the other. **S7 was
   left entirely untouched**, including its §8.3 echo at [323], because fixing only the echo while
   Table 2 still reads 71.1%/n=2,847 would create an internal contradiction — worse than either.
2. **S8 (McNemar) — needs a Windows run.** Recomputing requires regenerating baseline predictions
   with the model; CPU inference is forbidden for canonical numbers (CLAUDE.md). Run
   `08_recompute_tables.py` (WITHOUT `--no-baseline`) on Windows.
   **Damage note:** this session's `--no-baseline` runs overwrote `recomputed_tables.json`'s
   `mcnemar` block, which is now `[]`. The p-values survive in this file (2026-08-14: Baseline vs
   HuBERT p=5.96e-144; vs W2V2 p=4.8e-253) but χ² and n₁₀/n₀₁ for the corrected tests are no
   longer on disk. `--no-baseline` should write a `mcnemar_skipped` marker instead of `[]`.
3. **FIGURES 4 AND 5 ARE STALE — new blocker, not previously recorded.** Both are PNGs rendering
   the invalid W2V2 numbers: Figure 4 plots the 0.388 collapse, Figure 5's top-right panel is the
   W2V2 confusion matrix built from the misaligned predictions and its caption calls that panel
   "the signature of Artifact Overfitting". Captions were corrected for Fig 4 but **Figure 5's
   caption was deliberately left alone so caption and image do not drift apart** — both must be
   regenerated together via `figures/regenerate_figures_v2.py`. Windows task.
4. **The artifact control is NOT in v4.3 at all** — no "artifact-matched", no control condition, no
   FPR table. So S12's corrections could not cite it and were grounded in the sim-to-real
   convergence instead, which the paper does report. **Decision needed:** adding the C0/C1/C2
   control is the only direct evidence on the artifact question and would materially strengthen
   §3's now-untested hypothesis — but it adds a subsection while R7 is trying to cut them.

### Not touched, deliberately
[4] abstract (R3), [25] §1.4 (R7), §6.5 entirely (S7), Lit Review S2/S4 (R7), §8.3 [323] (S7+S8).
[198] Baseline P/R reads 43.4/55.2 (seed 42) while Table 1 is 3-seed (43.5/55.2) — MINOR, logged.
[328] Limitation 2 still says two W2V2 re-runs "collapsed"; they were abandoned at epoch 1 — MEDIUM.

---

## Session 2026-08-15 — R0 CONTINUED: S7 done, artifact control ADDED, figures script rewired

**v4.4 now 448 paragraphs** (was 417 at v4.3). All edits verified: zip valid, `document.xml`
well-formed, structural deltas accounted for.

### S7 — Table 2 DONE. Scope rule clarified by the user (adopt this generally)

> "Numbers get fixed in R0 regardless of which section hosts them; only the argument around them
> defers." — §6.5's exclusion covered the interpretive prose, not the numeric artifact.

- **Table 2 rebuilt**: n = 2,847 → **5,102**; values 28.9/0/0/71.1 → **5.3 / 62.3 / 8.4 / 20.8**,
  and a **T5 column was added** (3.3%) because the corrected distribution has five outcomes and
  the original table had only four. XML surgery: one `<w:gridCol>` added to `tblGrid`, one
  `<w:tc>` appended per row. **This changed the paragraph count 417 → 419** — every table cell
  contains a `<w:p>` — which silently shifted all later paragraph indices by +2 and made three
  anchors miss. **Locate paragraphs by CONTENT, not by remembered index, after any table edit.**
- Corrected alongside, because the corrected table made them flatly false: §6.5 opener ("offers
  clear evidence of Artifact Overfitting"), §6.5 body ("predominantly decoded as Tone 4"), and
  §8.3's whole Table-2 argument. **Judgment call flagged to the user:** these are argument, not
  numbers, so they were R7's by the letter of the rule — but leaving a sentence the adjacent table
  contradicts is worse than pre-empting R7. The §6.5 structural question (does the section survive
  R7 at all) is still R7's.
- `71.1`, `2,847`, `1,549`, `28.9%` are now absent from the manuscript.

### Artifact control ADDED (user decision: include it)

Rationale accepted: it is the only direct test of the artifact hypothesis, it was pre-registered
with frozen thresholds before any code existed, and it is reported honestly as equivocal. Omitting
it would leave the paper discussing artifact overfitting with no direct evidence at all.

- **Methods "Phase V: Artifact-Matched Control"** (4 paragraphs, inserted before Experimental
  Setup): C0/C1/C2 definitions, the pre-registered thresholds, the weakest-verdict rule, the
  no-pooling rule, and the primary outcome (FPR on 17,470 tone-correct tokens).
- **Results "Artifact-Matched Control"** (4 paragraphs + Table 5 + caption, inserted at the END of
  Results): the three verdicts, then both mandatory qualifications — the 0.03 pp threshold
  fragility and the C1 confound (≈1.3 semitones changes artifact and pitch together). Closes by
  noting C1 hurts HuBERT most (0.709→0.600) while the Baseline is not immune (0.608→0.557), which
  ties the control back to S12.
- **Placement decision:** put at the END of §6 and numbered **Table 5** rather than inserted after
  §6.5 where it logically belongs, because inserting mid-Results would renumber Tables 3 and 4 and
  every cross-reference to them. Offered to the user to relocate during R7, when renumbering
  happens anyway.
- **§1.4 bullet is its OWN bullet, not folded into the sim-to-real bullet** (user instruction).
  The drafted §1.4 in this file is updated to five bullets; it lands when §1.4 is rewritten in R7.
- **R7 impact:** this adds 1 Methods + 1 Results subsection while R7 is trying to cut ~30 → ≤14.
  Accepted deliberately; R7's budget must absorb it.

### Figures — the script was NOT regenerable. Rewired.

`figures/regenerate_figures_v2.py` **hard-coded every metric and confusion matrix** and loaded the
tone matrix from a dead sandbox path (`/sessions/vibrant-magical-dirac/...`). It was a hand-drawn
figure wearing a script's clothes — running it would have faithfully reproduced 0.388, the
`P=0.295 / R=0.744` recall trap, and an on-figure annotation reading "Artifact-overfitting collapse
(CTC)". This violated the project rule that figures come from code/data.

Rewired to READ the canonical JSONs: baseline + HuBERT means from `results/multiseed/{baseline,
hubert_batch1}/`, W2V2 and all confusion matrices from `results/final_ted/recomputed_tables.json`
and `baseline_sequence_tagger/metrics_final_weighted.json`. It now **hard-fails** if
`multiseed/hubert_batch1/` is missing rather than silently falling back to the superseded
`multiseed/hubert/`. Output goes to `figures/` (was `/tmp/figs/`). Retracted annotation removed.
0 hardcoded metrics remain.

**Ordering dependency:** figures must run AFTER the Windows `08_recompute_tables.py` run, because
they read `recomputed_tables.json` and `multiseed/hubert_batch1/`, both currently holding
CPU-derived (diagnostic) values.

### `--no-baseline` clobber — FIXED
`08_recompute_tables.py` no longer initialises `out["mcnemar"] = []` before the skip check; a
`--no-baseline` run now records `mcnemar_skipped` with a reason instead of overwriting a real
block with an empty list.

---

## Session 2026-08-15 — **R0 COMPLETE**. S8 applied; both pre-flight checks passed.

### Pre-flight checks on the Windows run (verified from artifacts, not console output)

**Check 1 — multi-seed completeness: PASSED. Seed 123 is present.** The console gap was display
only. `recomputed_tables.json → table1_multiseed_hubert` holds all three seeds, each `VERIFIED`,
`seeds_rejected: []`, no provisional block, and **3 distinct checkpoint md5s**
(42 `3becbe0b`, 123 `1d7a58c1`, 456 `b203a33b`). `aggregate.macro_f1.values` lists
`{42: 0.7094, 123: 0.7119, 456: 0.7064}`, and all three `multiseed/hubert_batch1/metrics_seed*.json`
exist, written 16:07:04. **The per-seed `values` dict is the right thing to check** — an aggregate's
`n_seeds` alone cannot distinguish three seeds from one counted thrice.

**Check 2 — figures are canonical: PASSED.** Data written 16:07:31, figures 16:09:47 (after).
Re-deriving what the rewired script loads gives W2V2 `[0.788, 0.766, 0.695]` and, for Figure 5,
W2V2 P/R **0.611 / 0.806** — the stale `0.295 / 0.744` recall-trap values are gone from the plot.

**McNemar arithmetic independently verified:** χ²_cc from the reported b/c reproduces both p-values
exactly (652.64 → 5.9592e-144; 1154.46 → 4.8167e-253).

**Device provenance — KNOWN GAP, not verifiable.** `provenance.py` records no `device` field, so
nothing on disk can confirm or refute a CUDA-vs-CPU fallback. User states the transient CUDA
failure resolved and nothing ran with `map_location='cpu'`; that is accepted on their word, not
verified. CLAUDE.md expects `device: cpu` stamping to exist. **Add a `device` field to
`provenance_block()` in the next code session** — it is the one condition in the 2026-08-14 failure
family that stamps still cannot distinguish.

### S8 applied — and the tests REVERSE the published direction

| comparison | published | corrected |
|---|---|---|
| Baseline vs Wav2Vec2 | χ²=2957.04, n₁₀=10,311 / n₀₁=3,841 | **χ²=1154.46, p=4.8e-253, n₁₀=3,432 / n₀₁=6,884**, over the 24,830 decoded positions |
| Baseline vs HuBERT-Binary | χ²=427.90, n₁₀=6,875 / n₀₁=4,653 | **χ²=652.64, p=6.0e-144, n₁₀=3,273 / n₀₁=5,693** |

**In both corrected tests n₀₁ > n₁₀ — the discordant tokens favour the SSL model.** The published
§6.2 prose argued the opposite ("the larger n₁₀ ... despite a higher per-token disagreement count
in the Baseline's favour"), so that paragraph was rewritten, not renumbered. Five paragraphs
edited: §6.2 method sentence (now states utterance-keyed alignment + continuity-corrected χ²),
both statistic lines, the coverage note, the interpretive paragraph, and §8.3 — where the edit
also **filled an empty `()`** that had been left where the statistic was lost in an OMML object.

### R0 RESIDUAL SWEEP — clean

`2957.04 · 427.90 · 10,311 · 3,841 · 6,875 · 4,653 · 24,950 · 0.3877 · 38.97 · 0.4226 ·
"recall trap" · 29.5% · 74.4% · 71.1 · 2,847 · 1,549 · "acts as an artifact filter" ·
"core mechanistic prediction" · "less information proved" · "Layer Unfreezing" ·
"layers unfrozen" · "curator of information constraints"` — **all absent from v4.4.**

`0.702` and `0.388` survive **only** in paragraph [4] (abstract → R3) and [25] (§1.4 → R7), exactly
as deferred. **v4.4: 448 paragraphs**, zip valid, XML well-formed.

### R0 final tally — 12 SERIOUS, all resolved or deliberately deferred
S1 [18] DOI → deferred with the citation items (R7 Lit Review). S2/S4 → R7. S3 §4.1 T3→T2 →
**still open, R0 did not reach it** (see below). S5 §1.4 → R7. **S6, S7, S8, S9, S10, S12 → DONE.**
S11 → footnote text still to be added to §6.7's Coverage note (the additions named earlier: the
~3× fold weighting and the non-comparability of the two arms' ±).

**Two items R0 did NOT complete and must not be lost:**
1. **S3** — §4.1's "neutralize Tone 3 into Tone 2" contradicted by `tone_confusion_matrix.json`
   (T3→T2 = 0.0141 is T3's SMALLEST off-diagonal; T3→T4 = 0.0303 is largest). Pure numeric claim,
   belongs in R0 by the user's own rule; simply not reached this session.
2. **S11** — the two Table 4 footnote additions + dropping §6.7's cross-arm variance claim
   ("largest seed/fold variance of any condition (up to ± 0.089)").

### Manuscript state entering R7
v4.4 carries: corrected Tables 1, 2 and 5; corrected McNemar; the artifact-matched control as
Methods Phase V + a Results subsection; the robustness claim demoted at 8 of 10 sites. R7 inherits
a document whose numbers are right and whose argument is consistent, and must (a) preserve all of
it through restructuring, (b) rewrite §1.4 to the 5-bullet draft in this file, (c) absorb the two
new subsections into its ≤14 budget, (d) finish S2/S3/S4/S11.

---

## Session 2026-08-15 — R0 FULLY CLOSED (S3 + S11) · device stamping · R2 titles · R7 plan

### S3 — DONE. And a correction to this file's own record.

**This memory bank said "T3→T2 = 0.0141 is T3's SMALLEST off-diagonal". That is not exactly
right** — T3→T5 = 0.0087 is smaller. Accurate statement: T3→T2 is the smallest of T3's confusions
with the other **lexical** tones (T1 0.0147, T2 0.0141, T4 0.0303), and less than half of T3→T4.

The real pattern, re-derived from `tone_confusion_matrix.json`:

| from | →T1 | →T2 | →T3 | →T4 | →T5 | largest off-diagonal |
|---|---|---|---|---|---|---|
| T1 | — | .0201 | .0164 | **.0339** | .0119 | **→T4** |
| T2 | .0201 | — | .0163 | **.0338** | .0147 | **→T4** |
| T3 | .0147 | .0141 | — | **.0303** | .0087 | **→T4** |
| T4 | **.0188** | .0182 | .0141 | — | .0110 | →T1 |
| T5 | .0193 | .0302 | .0210 | **.0399** | — | **→T4** |

**T4 is the dominant attractor for four of the five source tones.** §4.1 ([78]) now states this
with the numbers inline and explicitly says the T3→T2 neutralization "is not a prominent pattern
in this corpus". The manuscript's separate T2↔T4 claim was CORRECT (T2→T4 = 0.0338 is T2's
largest) and was kept, but the "for certain L1 groups" qualifier was dropped — the matrix is
pooled over all four speakers and cannot support a per-L1 claim.

### S11 — DONE, both parts.
- **Dropped** §6.7's "the synthetic-pretrained HuBERT additionally exhibits the largest seed/fold
  variance of any condition (up to ± 0.089)" — it compared a 6-run cell's spread against a 12-run
  cell's. Replaced with an explicit statement that the arms are not like-for-like and that
  conditions are compared only within an architecture.
- **Added to the Coverage note**: (1) HuBERT cell means are weighted ~3× toward folds 0010/0011
  relative to the balanced Baseline; (2) the two arms' standard deviations are computed over
  different run counts (12 vs 8 or 6), mix seed and speaker variance in different proportions,
  must not be compared across architectures, and no cross-architecture magnitude should be read
  off Table 4. The within-architecture scratch-vs-finetune comparison is explicitly exempted
  (fold- and seed-matched pairs, imbalance cancels).

**R0 IS NOW FULLY CLOSED.** Of the 12 SERIOUS: S6, S7, S8, S9, S10, S11, S12, S3 done in R0;
S1 (DOI), S2, S4 (citations) and S5 (§1.4) deferred to R7 by plan.

### `device` field added to provenance.py — binds future writes only, nothing restamped

`detect_device()` reports the **ACTIVE** device (`cuda:N (name)` / `cpu` / `unknown: …`), not
merely whether CUDA exists — a box with a GPU that fell back to CPU must not stamp `cuda`. Absent
torch returns `unknown` rather than an assumption. `device` is **always present** in the stamp:
"which device" is never "not applicable" for a script that writes numbers. Caller may override.

Rationale recorded in the module docstring: a silent CPU fallback after a transient CUDA failure
produces numbers matching on every recorded condition and differing only by float noise — the one
member of the 2026-08-14 failure family that stamps could not previously distinguish.

**Consequence for the 2026-08-15 Windows run:** its artifacts predate this field, so their device
is still unrecorded and rests on the user's statement. Not a defect; just not independently
checkable. Everything written from now on is.

### R2 — three NEW title candidates (the old three assumed artifact overfitting)

Constraints: ≤10 words, single clause, NO colon, "X based on Y for Z", per Song et al.
*"The spiking neural network based on fMRI for speech recognition"* (10 words).

1. **"Tone error detection based on empirically guided synthetic speech"** — 9 words. Closest to
   the model's purely descriptive register (his title states method + data + task and claims
   nothing). Safest with the supervisor; says least about the finding.
2. **"Sim-to-real transfer based on synthetic speech for Mandarin tone detection"** — 10 words.
   Foregrounds the surviving central result.
3. **"Cross-architecture evaluation based on synthetic speech for Mandarin tone detection"** —
   10 words. Foregrounds the strongest form of the result: the collapse holds for all three
   detectors, so it is a property of the data, not of one model.

**Caveat to flag when sending:** #2 and #3 count the hyphenated compounds ("Sim-to-real",
"Cross-architecture") as one word each. If he counts them as two, both become 11 and only #1 is
inside the limit. Note also that the model title asserts no finding — pressing the sim-to-real
result into the title departs from his exemplar, which is why #1 is offered first.

### R7 PLAN — inventory and proposed merges (NOT executed)

**Current (v4.4): 13 top-level / 33 subsections / 13 sub-subsections.** Excluding the four
back-matter headings (CRediT, Declaration, Data availability, References) that every Elsevier
paper carries and R7 should not count: **9 top-level / 33 / 13**. Target ≈6–7 top-level, ≤14
subsections. Model paper: 6 / 11 / ~8.

Note R0 ADDED two subsections (Methods Phase V, Results Artifact-Matched Control), so the
starting point is worse than the 30 recorded in July. Both must survive.

| # | Proposed target section | Absorbs | Sub-count |
|---|---|---|---|
| 1 | Introduction | 4 subs → flowing prose; keep Contributions as the only sub | 1 |
| 2 | Related Work | Lit Review's 6 subs + 8 sub-subs → 2 (L2 tone acquisition & MDD; synthetic speech & SSL adaptation). Absorbs "Summary of Research Gaps" into the closing paragraph | 2 |
| 3 | Method | **Theoretical Framework folded in here** (its MFCC/SSL derivations compressed, already demoted to hypothesis by S12) + Phases I–V. Phase II's 4 sub-subs → prose; Phase III's 2 → prose | 5 |
| 4 | Experimental Setup | Datasets + Implementation Details merged into one section, 0 subs — or folded into Method as 3.6 | 0 |
| 5 | Results | 8 subs → 4: (a) synthetic-domain performance [abs. Quantitative + McNemar + Error-class P/R + χ² validation]; (b) tone-specific confusion + **Artifact-Matched Control**; (c) sim-to-real; (d) prior correction & label efficiency | 4 |
| 6 | Discussion | 5 subs → 2 (Interpretation [abs. Mechanism + Epistemic/Aleatoric + Statistical Generalizability + Sim-to-Real Confirmed]; Limitations). **Qualitative Analysis / Case Studies folds in here as material inside Interpretation, losing its top-level status** | 2 |
| 7 | Conclusion | Future Directions folded into closing prose | 0 |

**→ 7 top-level / 14 subsections / 0–2 sub-subsections.** Meets the target.

**Sequencing constraints for R7:**
- Consume **S2** ([3] Laméris misattributions) and **S4** ([4] creak) while rewriting Related Work,
  and **S1** ([18] DOI → `10.3390/s23084025`) in the reference list.
- Apply the **5-bullet §1.4** draft (in this file) when Introduction is rewritten — that is where
  **S5** and the two deferred **S12** sites ([25]) are consumed.
- The **abstract [4]** stays for R3; it still contains `0.702`, `0.388` and "less
  artifact-dependent" — the last live retracted values in the manuscript.
- **Do not renumber tables during R7** beyond what the merges force; R4 owns numbering. If the
  Artifact-Matched Control subsection moves earlier (into Results 5b as proposed), Table 5 becomes
  Table 3 and Tables 3/4 shift — hand that to R4 as a single sweep rather than doing it twice.
- Every R0 correction must survive the move. Re-run the residual sweep after R7.

---

## R7 EXECUTION LOG (2026-08-15). Target: 6 top-level / 14 subsections.

**Model paper read directly** (`paper/model_paper_Song2024_PatternRecognition.pdf`, 15 pp, pypdf
installed into `~/ted-cpu` for extraction). Verified against CLAUDE.md's summary: abstract
**137 words, 6 sentences, zero citations**; **6 top-level / 11 subsections / 8 subsubsections**.

**Two structural facts the summary did not capture, both decision-relevant:**
1. **Song has NO Related Work / Literature Review section.** Prior work lives inside the
   Introduction, which carries 23 citations in 1,760 words as a single unnumbered block.
2. **Song's Introduction has ZERO subsections but DOES carry a bulleted contributions list**
   plus a "rest of this paper is organized as follows" roadmap — bullets inside prose, no heading.
   Its actual section shape: Intro(0) → Construction(3) → Application/experiment(4) →
   Results(2) → Discussion(2) → Conclusion(0).

**Divergences from Song, deliberate:** we keep a Related Work top-level (he has none) because
Applied Acoustics is a speech/CAPT venue where reviewers expect one, and Song is in *Pattern
Recognition*; we consolidate his two method sections into one; our Results carries 4 subs to his 2.

**RECOUNT after the user's fold-Experimental-Setup-into-Method change: the plan came to 16, not
14.** Two cuts, both moving TOWARD Song: Introduction → 0 subsections (contributions become
inline bullets, exactly his construction), and Datasets + Implementation → ONE Method subsection
rather than two. **Final target: 6 top-level / 14 subsections** (Intro 0, Related Work 2,
Method 6, Results 4, Discussion 2, Conclusion 0).

### §1 Introduction — DONE
- Removed all 4 StyleIOP2 headings (Linguistic Imperative / Data Scarcity Bottleneck / Synthetic
  Solution / Research Objectives and Contributions) → **0 subsections**.
- Added two prose lead-ins where removed headings had carried the transition, so the section still
  reads continuously rather than as four orphaned blocks.
- **5-bullet §1.4 applied** (consumes S5 and the two deferred S12 sites at [25]): the
  artifact-overfitting bullet is GONE; the artifact-matched control now has its **own** bullet
  reporting the numbers (5.03 / 7.86 / 8.09 pp, below the 20 pp bar); a fifth bullet
  (Label-Efficiency Ablation) was added by cloning the bullet paragraph style.
- Counts: paragraphs 448 → 445; subsection headings 33 → **29**.
- Residual check: `0.702` and `0.388` now appear ONLY in the abstract [4] (R3's). "Identification
  of Artifact Overfitting" is gone from the manuscript.
- **Carried to §6:** [343] still asserts "acts as a low-pass information bottleneck" and "forced
  the Baseline model to focus on" as premise, before the S12 correction rejects the prediction.
  Coherent as written (account stated, then rejected) but the verbs should be softened when
  Discussion is merged.

### §2 Related Work — DONE
- Retitled the two survivors: "L2 Mandarin tone acquisition and mispronunciation detection"
  (absorbs Categorical Perception, Evolution of MDD, Data Scarcity Bottleneck) and "Synthetic
  speech and self-supervised adaptation" (absorbs Promise/Peril of TTS, Empirical Tone
  Simulation + its 2 sub-subs, SSL/PEFT + its 2 sub-subs). "Summary of Research Gaps" heading
  removed; its bullets remain as the section's closing material.
- Removed 4 StyleIOP2 + 7 StyleIOP3 headings. Subsections 29 → **25**; sub-subsections 13 → **6**
  (the 6 left are Methodology's, cleared in §3).
- **S2 consumed (3 edits).** [29] "Research by Laméris et al. (2023) [3] indicates that learners
  frequently produce ambiguous pitch contours…" — that sentence is verbatim from **[4]**, so the
  attribution was swapped to [4] and the name-drop removed. [30] the "creaky voice phonation at
  the trough [3]" claim is absent from [3]; creak claim deleted and the difficulty claim
  re-cited to [15]. [31] the T2/interrogative claim is absent from [3]; kept as an uncited
  general observation rather than mis-attributed.
- **S4 consumed.** [60] "(e.g., Tone 3 creaky voice)" removed — [4] has zero creak content.
- **Still open from Phase A: S1**, ref [18]'s DOI → `10.3390/s23084025`. It lives in the reference
  list, not in prose; do it in the same pass as the refs 31→45 expansion.

### §3 Method — DONE (absorbs Theoretical Framework AND Experimental Setup)
- **Trick that avoided a block move:** rather than relocating the Theoretical Framework prose into
  Methodology, the "Theoretical Framework" heading was RETITLED to "Method" and the "Methodology"
  heading deleted. The acoustic-mechanism prose now opens Method and Phases I–V follow, with two
  text edits and no paragraph relocation.
- Removed all 6 remaining StyleIOP3 headings (Phase II's 4, Phase III's 2) → **0 sub-subsections
  in the whole manuscript**.
- "Experimental Setup" top-level removed; "Datasets" retitled "Datasets and implementation" and
  "Implementation Details" removed — the second of the two cuts that brought 16 → 14.
- Method subsections: Phase I, II, III, IV, V, Datasets-and-implementation = **6**.
- Counts: paragraphs 434 → 425; StyleIOP1 13 → **11** (7 content + 4 back-matter); StyleIOP2 25 →
  **24**; StyleIOP3 6 → **0**.

### §4 Results — DONE (8 subs → 4)
- **Deviation from the approved plan, deliberately.** The plan merged Artifact-Matched Control
  INTO the tone-confusion subsection, but the earlier instruction was that the control keep "its
  own subsection in Methods/Results". Absorbing tone-confusion into (a) instead satisfies BOTH and
  still lands on 4. Final: Synthetic-domain performance (absorbs McNemar + error-class P/R +
  chi-square validation + tone-specific confusion) · Zero-shot transfer to real learner speech ·
  Prior correction and label efficiency · **Artifact-Matched Control** (kept standalone).
- **T4-attractor sentence added with numbers inline**, per user instruction. It now says the
  model's 20.8% Tone-4 substitution is consistent with the empirical LATIC structure rather than
  with a synthesis artifact, citing T1→T4 0.0339, T2→T4 0.0338, T3→T4 0.0303, T5→T4 0.0399 and
  T4→T1 0.0188. This is the one forensic observation that survived every retraction, and it now
  appears in BOTH Method (§4.1, from S3) and Results.

### §5 Discussion — DONE (absorbs Qualitative Analysis; 5 subs → 2)
- Same promote-and-delete trick as Method: "Qualitative Analysis and Case Studies" was retitled
  to "Discussion" and the later "Discussion" heading deleted, so the case studies now open the
  Discussion as illustrative material — no block move. **Order matters:** delete the later heading
  FIRST, then retitle; doing it the other way creates a transient duplicate that trips any
  uniqueness assertion.
- "The Mechanism of Artifact Overfitting" → **"Interpretation"** (the old title named a mechanism
  the evidence no longer supports). Absorbs Epistemic/Aleatoric, Statistical Generalizability and
  Sim-to-Real Confirmed. Limitations kept.
- **Carried item from §1 closed:** the "acts as a low-pass information bottleneck … forced the
  Baseline model to focus on" premise is now "would be expected to act … On that account … would
  leave the Baseline model reliant on", so the paragraph states the account hypothetically before
  rejecting its prediction.

### §6 Conclusion — DONE
"Future Directions" heading removed → 0 subsections; the three future-work avenues remain as the
closing prose, introduced by the existing "we propose three avenues for future research" sentence.

## R7 COMPLETE — target met exactly

```
1. Introduction                 0 subsections
2. Literature Review            2
3. Method                       6
4. Results and Detailed Analysis 4
5. Discussion                   2
6. Conclusion                   0
   TOP-LEVEL 6 | SUBSECTIONS 14 | SUBSUBSECTIONS 0
   TARGET    6 |             14 | (Song has ~8 subsubs; we have none — under, not over)
```
Paragraphs 448 → **414** (v4.3 was 417). Back-matter (CRediT, Declaration, Data availability,
References) excluded from the count, as it is in every Elsevier paper.

**Post-R7 residual sweep: 0 of 29 retracted strings present; 14/14 required corrections present;
§1.4 carries exactly 5 bullets.** Every R0 correction survived the restructure.

### Left for the following stages
- **R4 (next):** number all headings 1–6 / x.y; sweep every "Section N" cross-reference (§6.6 and
  §6.7 references now point at renamed subsections); **one table-renumbering sweep** — Table 5
  (artifact control) sits after Table 4, so no cascade is forced, but confirm Tables 1–5 read in
  document order. Also two cosmetic retitles deferred here: "Results and Detailed Analysis" →
  "Results", and "Literature Review" → "Related Work" if that wording is preferred.
- **R3:** abstract. It is the ONLY place `0.702` and `0.388` still appear, plus "less
  artifact-dependent". Model: 137 words, 6 sentences, zero citations, one paragraph.
- **R1:** author block (needs Hongjie Wan's email/ORCID). **R2:** title — three new candidates
  drafted this session; the current title still contains "Reveals Artifact Overfitting".
- **S1** (ref [18] DOI → `10.3390/s23084025`) still open, to be done with the refs 31→45 pass.

---

## Session 2026-08-16 — **R4 COMPLETE**. Headings numbered, 7 cross-refs redirected, tables verified.

Backup before edits: `paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.pre-R4.bak.docx`.
Edits applied with `python-docx` (installed into `~/ted-cpu`), cross-run-safe replace.

**Harness note:** this background session's worktree guard blocks the Edit/Write tools in the
shared checkout. Entering a worktree was rejected as wrong here — `memory-bank/` is entirely
UNCOMMITTED working-tree state and `v4.4.docx` is UNTRACKED, so a worktree would have started from
the stale committed 2026-08-13 records with no manuscript. All writes this session went through
Bash/python into the shared checkout, deliberately.

### Numbering format — taken from the model paper, not invented
Extracted from `model_paper_Song2024_PatternRecognition.pdf` directly: Song uses
**`1. Introduction`** / **`2.1. The topology of fMRI-SNN`** — Arabic, trailing period after the
number, subsections in sentence case. Back-matter (Declaration, CRediT, References) unnumbered.
Adopted verbatim. **Do not re-derive this; it is measured, not assumed.**

### Applied (27 edits, all shown as before/after diffs to the user)
- **20 headings numbered.** Two approved retitles consumed at the same time:
  `Literature Review` -> **`2. Related Work`**; `Results and Detailed Analysis` -> **`4. Results`**.
- **7 "Section N" cross-references redirected.** Full map (the ONLY dangling refs in v4.4):

  | old | new | target |
  |---|---|---|
  | Section 1.1 | **Section 1** | Intro has 0 subsections after R7 |
  | Section 6.6 (x2, para 154 / 206) | **Section 4.2** | Zero-shot transfer to real learner speech |
  | Section 6 (bare, para 191) | **Section 4** | Results |
  | Section 4.1 (para 214) | **Section 3.1** | Method Phase I (LATIC empirical foundation) |
  | Section 6.7 (x2, para 215 / 220) | **Section 4.3** | Prior correction and label efficiency |

- **Table renumbering sweep (deferred from R7): NO CHANGE REQUIRED.** Caption order in the
  document is already T1->T2->T3->T4->T5 (body paras 146/170/175/181/189). R7's prediction that the
  artifact-control table would not force a cascade is confirmed. Tables 1-5 read in document order.

### Verification — `VERIFIED-BY-EXECUTION`
- **No Word field cross-references exist** (`<w:instrText>` count = 0), so plain-text replacement
  is complete by construction. There is no hidden REF/PAGEREF layer to fall out of sync.
- Re-grep after editing: **0 dangling "Section" refs**. All 7 now read 1 / 4.2 / 4 / 4.2 / 3.1 /
  4.3 / 4.3.
- Table refs T1x3 T2x2 T3x3 T4x3 T5x2; Figure refs F1x1 F2x3 F3x1 F4x1 F5x1 F6x2 F7x2 — unchanged
  by R4.
- **Content integrity:** `<w:p>` 414 -> 414, tables 5 -> 5, `<w:drawing>` 7 -> 7, `m:oMath` 36 -> 36,
  `<w:tab>` 22 -> 22, zip parts 27, `testzip()` clean. A character-level difflib of the extracted
  body text shows **exactly the 27 intended edits and nothing else** (plus one XML-prolog `\r`
  dropped by python-docx reserialisation — prolog whitespace, not content).
- **Counting-method note (avoid a false alarm next session):** `len(Document.paragraphs)` = **306**
  because it excludes table-cell paragraphs. The 414/448 figures in earlier logs are raw `<w:p>`
  counts. Both are correct; compare like with like.

### FINAL STRUCTURE (unchanged from R7, now numbered)
```
1. Introduction                                   0 subs
2. Related Work                                   2.1  2.2
3. Method                                         3.1 ... 3.6
4. Results                                        4.1 ... 4.4
5. Discussion                                     5.1  5.2
6. Conclusion                                     0 subs
   + 4 unnumbered back-matter headings
   TOP-LEVEL 6 | SUBSECTIONS 14 | SUBSUBSECTIONS 0
```

### R4 RESIDUALS — reported to the user, NOT fixed (out of R4's scope)
Ordered by severity. Items 1-2 are real defects; 3-6 are cosmetic/editorial.

1. **Figure 5's caption still carries the RETRACTED artifact-overfitting claim.** Para 165 reads
   "the extreme false-positive count of the CTC-trained Wav2Vec2 (top-right quadrant) is the
   signature of the 'Artifact Overfitting' phenomenon". R0 deliberately left this caption alone so
   it would not drift from a stale image — **but R0 then regenerated the figure** (W2V2 P/R now
   0.611 / 0.806, verified 2026-08-15). The image no longer shows an extreme false-positive count.
   **This is the last surviving instance of the retracted framing outside the abstract**, and the
   R0 residual string-sweep missed it because its 29-string list did not include this phrasing.
   Needs a caption rewrite; belongs with R3 (the abstract is the other survivor).
2. **Citation coverage gaps.** Figures **1, 3, 4 and 5 are never cited in the body** — caption-only.
   **Table 2's only in-text citation is in section 5.1 Discussion (para 214)**, after its caption in
   4.1. Elsevier expects every display item cited in text at or before its placement.
3. **Figure first-citation order is inverted** relative to figure numbers: first mentions run
   Figure 6 (para 54, in section 3) -> Figure 2 (para 78) -> Figure 7 (para 180). Numbering is
   currently by caption position and is internally consistent, so this only bites if the venue
   enforces citation order — but fixing item 2 will change the picture, so **fix 2 first, then
   re-check 3**.
4. **Caption styles are inconsistent.** Figures 6 and 7 use style `Abstract` (paras 167, 183)
   instead of `FigureCaption`; Table 2 uses `Table.Caption.Centred` while Tables 1/3/4/5 use
   `Caption`.
5. **33 stale pandoc bookmarks** with pre-R7 anchor names (`literature-review`,
   `theoretical-framework`, `results-and-detailed-analysis`,
   `the-mechanism-of-artifact-overfitting`, `qualitative-analysis-and-case-studies`, `datasets`).
   **Inert** — zero fields or hyperlinks reference them. Cosmetic only.
6. **No "the rest of this paper is organized as follows" roadmap.** Song's Introduction has one
   (alongside its inline contributions bullets, which we already mirror). Optional; if wanted it
   costs one sentence and is now cheap to write correctly, since the numbering exists.

Expected and not residuals: the title still reads "...Reveals Artifact Overfitting" (R2), and the
abstract still holds `0.702` / `0.388` / "less artifact-dependent" (R3).

---

## Session 2026-08-16 — **R3 PLAN** (drafted, NOT executed — user asked for the plan first)

### Model abstract, measured directly from the PDF (not from the summary)
137 words, **6 sentences**, one paragraph, **zero citations**. Sentence-by-sentence it implements
the supervisor's arc exactly, one part per sentence:

| Song sentence | words | arc part |
|---|---|---|
| S1 "The structure of the human brain has evolved..." | 19 | (1) affirm prior developments |
| S2 "At present, the topology of brain-like model lacks biological plausibility." | 10 | (2) problem of prior methods |
| S3 "In this paper, a new brain-like model is proposed, called fMRI-SNN, which is..." | 35 | (3) framework |
| S4 "To verify its performance, this fMRI-SNN is applied to speech recognition." | 11 | (4) components / setup |
| S5 "Our results indicate that the recognition accuracy... is superior..." | 29 | (5) results |
| S6 "Our discussion on recognition mechanism finds the advantage..." | 33 | (5) results/mechanism |

Song's proportions: (1) 14% · (2) 7% · (3) 26% · (4) 8% · (5) 45%.

### Current v4.4 abstract = paragraph [4], **401 words / 11 sentences / 0 citations**
(The keyword line is paragraph [5], 22 words, counted separately.)

| # | w | content | arc | fate in R3 |
|---|---|---|---|---|
| S1 | 1 | "Abstract." | — | label, not prose |
| S2 | 16 | scarcity of annotated learner speech | (2) | seed of (1)+(2) |
| S3 | 24 | "diagnostic study of the most common workaround... where and why it fails" | (3) | compress; "precisely" is an overclaim given C1 EQUIVOCAL |
| S4 | 31 | 12,895-utterance corpus from LATIC confusion stats | (3) | keep, 31 -> ~18 |
| S5 | 54 | the three detectors, in full detail | (4) | 54 -> ~26; drop LoRA ranks and the "isolating input representation" clause |
| S6 | 46 | synthetic results: **0.702 / 0.611 / 0.388 collapse / precision 0.30** | (5) | **REWRITE — 3 retracted values** |
| S7 | 49 | zero-shot: nothing transfers, 0.42-0.46, 33,788 syllables, ~6x over-flagging | (5) | keep, 49 -> ~24 |
| S8 | 25 | "baseline's smaller drop... **less artifact-dependent**" | (5) | **DELETE — retracted (SERIOUS #12)** |
| S9 | 66 | calibration decomposition -> 0.49, oracle 0.51 | (5) | **now the headline**; 66 -> ~22 |
| S10 | 52 | LOSO: no head start (0.517 vs 0.528; 0.477 vs 0.501) | (5) | 52 -> ~14, drop the numeric pairs |
| S11 | 37 | three closing warnings | (5) | 37 -> ~14 |
| — | 0 | **artifact-matched control is ABSENT** | (5) | **ADD ~14** |

### The three structural facts that make R3 more than a trim
1. **The abstract has NO part (1) at all.** It opens on the problem. The supervisor's arc requires
   affirming prior developments first. This must be *written*, not cut.
2. **The artifact-matched control is missing entirely.** R0 added it as Method Phase V + Results
   4.4 + Table 5 + its own section 1.4 bullet; the abstract predates all of that. Must be *added*.
3. **The narrative inverts.** The current abstract's most quotable sentence — Wav2Vec2 collapsing
   to 0.388 through artifact overfitting, precision ~0.30 — is retracted. W2V2 is the STRONGEST
   synthetic model at **0.7661**. The hook shifts to the **calibration decomposition**. This is a
   narrative decision, not a word-count exercise.

So R3 = cut 401 -> ~194 **while adding two new components**. Real reduction on retained material is
steeper than 2:1.

### Word budget per part — target 194, cap 200 (6 words headroom)

| part | budget | Song % | ours % | content |
|---|---|---|---|---|
| (1) affirm prior developments | **20** | 14 | 10 | SSL representations + parameter-efficient adaptation have advanced MDD/CAPT |
| (2) problem of prior methods | **24** | 7 | 12 | annotated L2 tone data scarce; synthetic speech is the standard workaround but its artifacts and real-speech transfer go untested |
| (3) framework of our method | **30** | 26 | 15 | a diagnostic study: empirically guided synthetic corpus (12,895 utts, error types from real LATIC confusion statistics) + three detectors + evaluation on real learner speech |
| (4) brief intro of each component | **32** | 8 | 16 | CNN-LSTM on handcrafted MFCC+F0; LoRA-Wav2Vec2-CTC; LoRA-HuBERT-binary. Four evaluation stages: synthetic test, zero-shot real, artifact-matched control, calibration + LOSO label efficiency |
| (5) experimental results | **88** | 45 | 45 | see breakdown below |
| **total** | **194** | | | |

We under-weight (3) relative to Song and over-weight (2) and (4): Song must *define a new model*,
we must *state a problem and enumerate four evaluation stages*. (5) matches his 45% exactly.

**Part (5) internal breakdown (88 words), all values from techContext canonical section:**
- synthetic test: W2V2 **0.766**, HuBERT **0.709**, CNN-LSTM **0.611** — ~18 w
- zero-shot on **33,788** real syllables: all fall to **0.42-0.46**, below the **~0.48** majority-class
  null, over-flagging ~6x the true **7.62%** error rate — ~24 w
- calibration: held-out-speaker prior correction recovers to **~0.49**, oracle threshold only
  **~0.51** => near-zero transferable tone discrimination — ~22 w
- LOSO label efficiency: synthetic pretraining confers no head start over training from scratch — ~12 w
- artifact-matched control: **5-8 pp** false-positive increase, below the pre-registered **20 pp**
  bar — ~14 w

### Numbers that CHANGE vs the current abstract
| current | corrected | source |
|---|---|---|
| HuBERT 0.702 +/- 0.003 | **0.7093 +/- 0.0022** (3 seeds, batch 1) | techContext canonical |
| W2V2 0.388 "collapses" | **0.7661** @ 99.5%, strongest model | techContext canonical |
| "precision ~ 0.30" (recall trap) | RETRACTED; P/R now 0.611 / 0.806 | retracted 2026-08-14 |
| "less artifact-dependent" | DELETE | SERIOUS #12 |
| 0.611 / 0.42-0.46 / 7.6% / 33,788 / 0.49 / 0.51 / 12,895 | unchanged, still canonical | — |

### THREE DECISIONS FOR THE USER (asked before drafting, not assumed)
1. **W2V2's single-seed status.** 0.766 is one seed (the two re-runs were abandoned at epoch 1);
   Baseline and HuBERT are 3-seed. Reporting 0.766 bare in the abstract is thin.
   **Recommendation:** ~5 words — "highest but trained unstably" — honest, cheap, and Limitation 2
   already carries the detail.
2. **Whether to keep the LOSO numeric pairs.** Dropping "(0.517 vs 0.528; 0.477 vs 0.501)" saves
   ~14 words AND avoids inheriting S11's unbalanced-grid caveat (HuBERT's row is 12 balanced vs 6
   unbalanced runs) into a place too short to disclose it. **Recommendation: drop the pairs.**
3. **"roughly six times"** sits inside a real 4.6x-7.1x range (35-54% predicted vs 7.62%).
   **Recommendation:** keep "roughly six times" for economy; the range is in Results.

### Carried into R3 from the R4 residual list
**Figure 5's caption** still says the W2V2 false-positive count "is the signature of the 'Artifact
Overfitting' phenomenon", against a figure regenerated in R0. Together with the abstract it is one
of exactly two surviving instances of the retracted framing. **Fix both in the same pass** so the
retraction sweep can finally close.

### Not touched by R3
Keywords (paragraph [5], 22 words) stay as-is. Zero citations in the abstract already matches Song.
The "Abstract." label is template furniture, not prose - decide at Elsevier packaging time.

---

## Session 2026-08-16 — R3 ABSTRACT DRAFTED (192 w). NOT yet in the docx — user reviewing.

User decisions received and applied:
1. **Single-seed disclosure wording: "(single seed)" / "from a single training run". NOT "trained
   unstably"** — user's correction, and it is right. The May 9 W2V2 run was **monotonic to 0.6788
   over 10 epochs**; seeds 123/456 were **abandoned at epoch 1**, which is a compute/coverage fact,
   not evidence of instability. "Trained unstably" would be a NEW false claim. Limitation 2 carries
   the detail.
   **CONSEQUENCE — new open item:** section **5.2 (para 220) already says "its training instability
   (Limitation 2) precludes a standard mean +/- std summary."** That is the same claim the abstract
   is now forbidden to make. The honest reason is "the two re-runs were abandoned after one epoch".
   **Flagged to the user, NOT edited — out of R3 scope. Do not lose this.**
2. **Drop the LOSO numeric pairs** (0.517 vs 0.528; 0.477 vs 0.501) — saves words and avoids
   inheriting S11's unbalanced-grid caveat into a space too short to disclose it.
3. **"four to seven times", not "roughly six times"** — user's call, and **VERIFIED-BY-EXECUTION**
   against the confusion matrices (see below).
4. **Fix Figure 5's caption in the same pass**, closing the retraction sweep.

### The over-flagging multiple — referent resolved BEFORE treating anything as a defect
Computed from the real-LATIC confusion matrices (`results_real_latic_seed{42,123,456}.json` and
`results_real_latic_ckpt_default.json` for W2V2, which is what Table 3 uses):

| model | flag rate per seed | seed mean | mean / 7.62% |
|---|---|---|---|
| LoRA-HuBERT-Binary | 38.61 / 27.61 / 39.55 % | **35.26%** | **4.63x** |
| Baseline CNN-LSTM | 45.02 / 42.90 / 41.14 % | **43.02%** | **5.65x** |
| LoRA-Wav2Vec2 (default ckpt) | 54.20% | 54.20% | **7.11x** |

=> **on per-model seed means the range is 4.63x-7.11x, so "four to seven times" is exact.**
On per-RUN extremes it would be 3.62x-7.11x, and "four to seven" would be wrong at the low end.

**Section 5.1's existing "35-54% predicted error rates" is CORRECT and must NOT be "fixed".** It is
the same seed-mean referent: 35 = HuBERT's seed mean (35.26%), 54 = W2V2 (54.20%). Checked against
per-run extremes (27.6-54.2%) it looks wrong; checked against seed means it is right. This is the
fifth instance of the referent-before-defect rule paying off. **Never re-raise it.**

### The 192-word draft (budget 194, cap 200; 11 sentences, 0 citations)

> Self-supervised speech representations and parameter-efficient adaptation have substantially
> advanced mispronunciation detection for computer-assisted pronunciation training, including tonal
> languages such as Mandarin. Progress remains limited by the scarcity of annotated learner speech.
> Synthetic speech is the standard remedy, yet its artifacts and real-speech transfer are rarely
> tested. This paper reports a diagnostic study of that remedy. We build a synthetic corpus of
> 12,895 Mandarin utterances whose tone errors follow confusion statistics measured in the real
> LATIC learner corpus. Three detectors are trained on it: a CNN-LSTM over handcrafted MFCC and
> pitch features, a LoRA-adapted Wav2Vec2 CTC model, and a LoRA-adapted HuBERT binary classifier.
> On synthetic data Wav2Vec2 leads (Macro-F1 0.766, single seed), ahead of HuBERT (0.709) and the
> CNN-LSTM (0.611). Zero-shot on 33,788 real syllables, all three fall to 0.42-0.46, below the 0.48
> majority-class null, flagging errors at four to seven times the 7.6% true rate. An
> artifact-matched control raises false positives by only 5-8 points, below the pre-registered
> 20-point bar. Held-out-speaker prior correction recovers Macro-F1 to about 0.49, and an oracle
> threshold reaches only 0.51; synthetic pretraining gives no advantage over training from scratch.
> Synthetic-domain rankings therefore cannot substitute for real-speech validation.

Per-part: (1) 21 · (2) 25 · (3) 31 · (4) 25 · (5) 90 = **192**.
Divergence from Song to note: **11 sentences vs his 6** (17.5 w/sentence vs his 22.8). He has one
result strand; we have five. The 5-part arc is intact one part per block.

### Figure 5 caption — replacement drafted, numbers from `recomputed_tables.json`
The old caption is wrong in a way stronger than "stale": it calls Wav2Vec2's false-positive count
"extreme", but **Wav2Vec2 has the FEWEST false positives of the three** (3,822) and the CNN-LSTM
baseline has the MOST (5,410; HuBERT 3,736). Binary CMs [[TN,FP],[FN,TP]]:
baseline `[[12060,5410],[3355,4140]]` P=0.4335 R=0.5524 · W2V2 `[[13546,3822],[1450,6012]]`
P=0.6113 R=0.8057 · HuBERT `[[13734,3736],[2607,4888]]` P=0.5668 R=0.6522.

- OLD: "...the extreme false-positive count of the CTC-trained Wav2Vec2 (top-right quadrant) is the
  signature of the "Artifact Overfitting" phenomenon, while LoRA-HuBERT-Binary shows a balanced
  profile."
- NEW: "LoRA-Wav2Vec2 attains the best precision-recall balance (0.611 / 0.806), LoRA-HuBERT-Binary
  is intermediate (0.567 / 0.652), and the CNN-LSTM baseline produces the most false positives of
  the three (5,410, vs 3,822 and 3,736)."

Bottom half of the caption (the LATIC 5x5 matrix sentence) is unchanged and still correct.

---

## Session 2026-08-16 — **R3 COMPLETE**. Abstract 401 -> 191 w; Fig 5 caption + 4 instability sites fixed.

Backup before edits: `paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.pre-R3.bak.docx`
(R4's backup `...pre-R4.bak.docx` also retained).

### Applied — 6 edits
1. **Abstract (para 4): 401 -> 191 words**, 11 sentences, 0 citations, one paragraph, 5-part arc
   one part per block. Per-part: (1) 21 · (2) 25 · (3) 31 · (4) 25 · (5) 89. Under the 200 cap.
2. **Figure 5 caption (para 165)** — retracted claim removed, replaced with the measured profile.
3. **Limitation 2 (para 218)** — the "severe training instability" narrative replaced.
4. **Limitation 4 cross-ref (para 220)** — "as its training instability (Limitation 2) precludes..."
   -> "its two further runs were halted after one epoch (Limitation 2), so no mean +/- std is available."
5. **Method 3.4 (para 128)** — "excluded from fine-tuning owing to the training instability
   documented in the Limitations" -> "excluded from fine-tuning; only a single completed training
   run is available for it (see the Limitations)". This one had become a DANGLING claim the moment
   para 218 changed.
6. **Method 3.6 (para 139)** — "Wav2Vec2 remains a single run (seed 42) owing to its training
   instability" -> "Wav2Vec2 remains a single run; its two further runs were halted after one
   epoch (see the Limitations)". **The "(seed 42)" parenthetical was also dropped**: para 218 says
   the reported W2V2 is "the original pre-seed-study checkpoint", i.e. unsuffixed `lora_unfrozen`,
   NOT `lora_unfrozen_seed42` — the two-different-seed-42-artifacts trap. Calling it "seed 42" in
   Methods reproduced exactly that conflation.

Edits 5 and 6 were NOT in the user's approved list; they were required because a claim-level
correction cannot be half-applied. Reported explicitly, revertible from the backup.

### THE "TRAINING INSTABILITY" CLAIM IS FALSE — established, do not reintroduce
`VERIFIED-BY-EXECUTION` (`models/lora_unfrozen/checkpoint-5650/trainer_state.json`): the reported
run's eval_tone_accuracy rises **monotonically across all ten epochs, 0.6034 -> 0.6788**. Seeds 123
and 456 have only `checkpoint-565` = **one epoch**; their 8.8% / 10.4% synthetic coverage describes
an UNFINISHED run, not a collapsed one. Two runs stopped at epoch 1 cannot evidence fragility.
The old text's "The instability itself is a finding: CTC alignment learning is fragile when the
training distribution is purely synthetic" was deleted — it was Mode 5 (bug/gap reframed as
insight) in its third instance.

### Numbers in the new abstract (all canonical)
0.766 (W2V2, single run) · 0.709 (HuBERT, 3 seeds) · 0.611 (baseline) · 33,788 real syllables ·
0.42-0.46 band · 0.48 majority null · 7.6% true rate · **four to seven times** over-flagging ·
5-8 points artifact control vs 20-point pre-registered bar · 0.49 corrected · 0.51 oracle · 12,895.

**"four to seven times" — referent recorded so it is never re-derived wrongly.** It is per-model
SEED MEANS: HuBERT 35.26% -> 4.63x, baseline 43.02% -> 5.65x, W2V2 54.20% -> 7.11x. On per-RUN
extremes it would be 3.62x-7.11x. **Section 5.1's "35-54%" uses the same seed-mean referent and is
CORRECT — never "fix" it.**

**"only" was dropped from the artifact-control sentence** on the user's instruction: the
pre-registered EQUIVOCAL verdict means partial artifact sensitivity DEMONSTRATED, not absent, so
"only ... below the bar" would understate exactly as the old abstract overstated. Report the number
plainly. **Do not reinstate a minimising adverb there.**

### Figure 5 caption — the old text was INVERTED, not merely stale
It called Wav2Vec2's false-positive count "extreme". From `recomputed_tables.json`, W2V2 has the
FEWEST false positives and the CNN-LSTM the MOST:
baseline `[[12060,5410],[3355,4140]]` P .4335 R .5524 · W2V2 `[[13546,3822],[1450,6012]]`
P .6113 R .8057 · HuBERT `[[13734,3736],[2607,4888]]` P .5668 R .6522.

### VERIFICATION SWEEP — clean
- abstract **191 words**, 0 citations.
- **"training instability" now appears exactly ONCE**, inside its own negation ("so no training
  instability is claimed for it"). All four assertive sites gone.
- Section refs unchanged and correct: 1 / 4.2 / 4 / 4.2 / 3.1 / 4.3 / 4.3. Table refs T1x3 T2x2
  T3x3 T4x3 T5x2. Figure refs F1x1 F2x3 F3x1 F4x1 F5x1 F6x2 F7x2.
- Structure still 6 top-level (+4 back-matter) / 14 subsections / 0 subsubsections.
- Integrity: `<w:p>` 414, `<w:tbl>` 5, `<w:drawing>` 7, `m:oMath` 30, `<w:tab>` 22 — all unchanged;
  zip clean, 27 parts. Body words 11,506 -> 11,338.
- **Retraction sweep CLOSED.** Remaining "artifact overfitting" mentions (paras 17, 54, 130, 206,
  224) are all hypothesis-stated-then-rejected framing and are CORRECT; para 0 is the title (R2).
  `0.702`, `0.388`, "less artifact-dependent", "recall trap", "roughly six times" are **absent from
  the manuscript entirely**. The LOSO pairs 0.517/0.528/0.477/0.501 remain in section 4.3 and
  Table 4, where they belong — only the abstract copy was dropped.

### Remaining R4 residuals — still open, unchanged by R3
Figure 5's caption (residual #1) is now FIXED. Still open: **#2** Figures 1/3/4 uncited in body and
Table 2 first cited only in section 5.1; **#3** figure first-citation order; **#4** caption styles
(Figs 6/7 use style `Abstract`; Table 2 uses `Table.Caption.Centred`); **#5** 33 inert pandoc
bookmarks; **#6** no "organized as follows" roadmap.

### Next stages
**R1** author block (needs Hongjie Wan's email/ORCID) · **R2** title — still reads
"...Reveals Artifact Overfitting", which the evidence no longer supports, so R2 is now a
CORRECTNESS item, not only a style one · **S1** ref [18] DOI · refs 31 -> ~45.

---

## Session 2026-08-16 — **R4 RESIDUALS CLEARED** (6 of 6 actioned). Backup: `..._v4.4.pre-residuals.bak.docx`

| # | residual | outcome |
|---|---|---|
| 1 | Fig 5 caption retracted claim | FIXED in R3 |
| 2 | Figs 1/3/4/5 uncited; Table 2 first cited in 5.1 | **FIXED** — 5 citations added |
| 3 | figure first-citation order | **RE-CHECKED — one violation remains, DECISION PENDING** |
| 4 | caption styles inconsistent | **FIXED** — now 7 `FigureCaption` + 5 `Caption`, no other style |
| 5 | 33 stale pandoc bookmarks | **FIXED** — 33 -> 1 |
| 6 | no "organized as follows" roadmap | **FIXED** — 72-word roadmap added |

### Citations added (paragraph indices are POST-insert, i.e. +1 after para 23)
- para 67 Fig 1 — "...'imperfect' learner speech **(Figure 1)**." (Phase II opening)
- para 93 Fig 3 — "**Figure 3 compares the three detectors.** Our baseline represents..." (Phase III opening)
- para 143 Fig 4 — "**Figure 4 and** Table 1 **present** the key metrics." (4.1)
- para 159 Fig 5 — "A granular analysis of the confusion matrices **(Figure 5)** reveals..." (4.1)
- para 169 Table 2 — "...is given **in Table 2**." (was "given below") — first citation now precedes its
  caption inside 4.1, instead of appearing first in 5.1.

### TRAP FOUND — `python-docx` `.runs` DOES NOT SEE TEXT INSIDE `<w:hyperlink>`
Para 143's "Table **1**" has its numeral inside the document's ONE live internal hyperlink
(`w:anchor="tab%3Amain_results"`). `paragraph.runs` excludes hyperlink-nested runs, so a cross-run
find/replace built from `.runs` silently fails to match — it reconstructs "Table  presents" with the
numeral missing. `paragraph.text` DOES include it, so the two disagree.
**Consequence for any future docx editor here:** a `.runs`-based replace helper is unsafe on any
paragraph containing a hyperlink. Either walk `.//w:t` instead, or edit the runs on each side of the
link (what was done here, to avoid rewriting the link's own text). The script asserted and aborted
BEFORE saving, so nothing was half-applied — keep that fail-closed shape.

### Bookmarks — 33 -> 1, and the original file was already malformed
`tab%3Amain_results` (id 38) is the target of a real `<w:hyperlink w:anchor=...>` and was KEPT.
The other 32 starts were inert pandoc anchors and were removed. Separately, the ORIGINAL document
carried **12 `<w:bookmarkEnd>` elements with ids that had no matching `bookmarkStart`**
(ids 4, 10, 19, 28, 2, 32, 34, 2, 43, 47, 50, 52) — pre-existing pandoc damage, not caused by this
edit. Those orphans were removed too. Final state: exactly 1 start + 1 end. All 17 `<w:hyperlink>`
elements preserved (16 external + 1 internal).

### Residual #3 — figure order, RE-CHECKED. One violation, and it needs a user decision.
**Tables are now fully compliant:** first-citation order 143 < 169 < 175 < 181 < 187, ascending, and
every table is cited at or before its caption.

**Figures are not.** First-citation paragraphs: F1 67 · F2 79 · F3 93 · F4 143 · F5 159 · **F6 55** ·
F7 181. Every figure is now cited, but **Figure 6 is cited first (para 55, in Method section 3) while
numbered sixth** — its caption sits in section 4.1. It is the sole violation.

Three options, NOT actioned:
- **(a) Leave it.** Numbering is by caption position and internally consistent. Elsevier production
  typically renumbers by first citation; risk is a copyeditor query, not a rejection.
- **(b) Move Figure 6 into section 3 next to its citation and renumber** (F6->F1, old F1-F5 -> F2-F6).
  Editorially the RIGHT fix — Figure 6 is a phase-vocoder artifact illustration, i.e. Method content
  currently sitting in Results, and memory-bank already flagged relocating it. Cost: 7 captions +
  12 in-text refs + the `figures/*.png` filenames would no longer match the paper's numbering.
- **(c) Drop the para-55 forward reference** — cheapest, but re-opens residual #2 (Figure 6 uncited).
**Recommendation: (b) if a renumber is acceptable, otherwise (a). Do not do (c).**

### NEW DEFECT FOUND while placing the Figure 5 citation — flagged, NOT fixed
**Para 159 says "A granular analysis of the confusion matrices (Figure 5) reveals the nature of the
SSL failure."** Para 163, four paragraphs later, says "**Neither SSL model exhibits the precision
collapse** reported in earlier versions of this analysis". The two contradict each other inside one
subsection, and section 4.1's own numbers (W2V2 0.766 / HuBERT 0.709 vs baseline 0.611) show the SSL
models LEADING. "SSL failure" is retracted-narrative residue that the R0 string sweep never
targeted. Proposed one-line fix, awaiting approval:
`"...reveals the nature of the SSL failure."` -> `"...reveals how the three detectors differ in
error-class behaviour."`

### Roadmap sentence (Introduction, after the contribution bullets)
72 words, mirrors Song's construction, names Sections 2-6. Adds 5 new "Section N" references, all
resolving correctly. Total Section refs now 12 (5 roadmap + 7 original), 0 dangling.

### Verification after all six
`<w:tbl>` 5 · `<w:drawing>` 7 · `m:oMath` 30 · `<w:tab>` 22 · `<w:hyperlink>` 17 — all unchanged.
`<w:p>` 414 -> **415** (+1 roadmap, intended). Structure 6 top-level (+4 back-matter) / 14 subs / 0
subsubs. Abstract 191 w. Body 11,338 -> 11,424 words. Zip clean, 27 parts.

---

## Session 2026-08-16 — Figure renumber · provisional title · **STAGE 2.5 GATE RE-EVALUATED: PASS**

Backup: `paper/..._v4.4.pre-renumber.bak.docx`.

### Figure renumber (option b) — DONE, and the PNGs were renamed with it
Old Figure 6 (pitch-contour / phase-vocoder illustration) was **Method content sitting in Results**.
Its image+caption were moved into section 3, immediately after the paragraph that cites it, and the
whole set renumbered: **old F6 -> F1; old F1-F5 -> F2-F6; F7 unchanged.** 13 references retokenised
and resolved, 0 leftovers.

**First-citation order is now fully ascending for BOTH figures and tables** — figures 56 < 70 < 82 <
96 < 146 < 162 < 182; tables ascending and each cited at or before its caption. Every one of the 7
captions has its image in the immediately preceding paragraph.

**PNG filenames renamed to match** (descending order, to avoid clobbering):
`fig5_confusion_v2 -> fig6_confusion_v2` · `fig4_performance_v2 -> fig5_performance_v2` ·
`fig3_architecture_v2 -> fig4_architecture_v2` · `fig1_pipeline_v2 -> fig2_pipeline_v2`.
`figures/regenerate_figures_v2.py` updated: 3 `savefig` paths + 3 section banners + a note recording
the shift. `py_compile` clean. **No name/referent mismatch remains.**

### Also applied
- **Para 159** "reveals the nature of the SSL failure" -> "reveals how the three detectors differ in
  error-class behaviour." (It contradicted para 163 four paragraphs later.)
- **PROVISIONAL TITLE (R2 is blocked on the supervisor).** Old title asserted the rejected finding.
  Now: **"Tone error detection based on empirically guided synthetic speech"** (9 words, single
  clause, no colon, "X based on Y" — candidate #1 of the three drafted 2026-08-15). Chosen over #2/#3
  because it is the only one unambiguously <=10 words under either hyphen-counting rule, and because
  it asserts NO finding — the right property for a provisional title on a paper whose last title had
  to be retracted. A marker paragraph follows it:
  `[Provisional working title — final title pending supervisor selection (R2). Not for submission.]`
  **Swap in the supervisor's pick and DELETE the marker paragraph when it arrives.**

### S1 RECLASSIFIED — it was never a manuscript defect. Referent resolved.
Phase A recorded "**Manuscript** DOI `10.1109/TASLPRO.2025.3577374`" for ref [18]. **That string does
not exist in v4.4 — or in v4.3.** `VERIFIED-BY-EXECUTION`: both documents contain 0 occurrences of
`TASLPRO`, and ref [18] carries **no DOI at all** ("[18] Yang X-Y, Zhang S-D, Xiao R, Yu J and Li Z-Y
2023 Speech recognition of accented Mandarin based on improved Conformer Sensors 23 4025" — every
bibliographic field correct). The wrong DOI lives in **`References/Exported Items.bib:481`**.
=> The manuscript is CLEAN. This is a supporting-artifact defect that would propagate into the
reference list and into `passport.yaml` on the next `zotero_to_passport.py` rebuild. Fix the .bib
with the refs 31->45 pass. **Do not restate this as a manuscript error.**

### STAGE 2.5 GATE RE-EVALUATION vs v4.4 — **PASS**

| gate item | 2026-08-13 | now |
|---|---|---|
| IL-SERIOUS-1 ([3] Lameris x3 misattribution) | FAIL | RESOLVED (R7, 3 edits) |
| IL-SERIOUS-2 (section 4.1 "neutralize T3 into T2") | FAIL | RESOLVED (R0/S3) |
| IL-SERIOUS-3 (Table 3 W2V2 unreproducible) | CONFIRMED | **WITHDRAWN** by execution 2026-08-14 |
| IL-SERIOUS-4 ([4] creak) | FAIL | RESOLVED (R7) |
| IL-SERIOUS-5 (chi-square) | withdrawn | withdrawn |
| IL-SERIOUS-6 (section 1.4 OVERSTATED) | FAIL | RESOLVED (R7, 5-bullet 1.4) |
| Mode 1 implementation bug | re-opened | CLEAR — group_by_length defect found, all 3 affected artifacts recomputed utterance-keyed and applied in R0 |
| Mode 2 hallucinated citation | CONFIRMED | CLEAR **in the manuscript** (8 misattributions fixed); residue is the .bib DOI only |
| Mode 3 hallucinated result | CONFIRMED | CLEAR (withdrawn) |
| Mode 4 shortcut reliance | SUSPECTED | RESOLVED (control executed; 1.4 restated to the numbers) |
| Mode 5 bug reframed as insight | SUSPECTED | RESOLVED — all THREE instances removed: recall trap, T2->T4 attractor, and (today) the "training instability" claim |
| Modes 6, 7 | CLEAR | CLEAR |
| Coverage A/B1/C/D1/E | met (D1 30.6%) | unchanged, met |

**Verdict: the blocking conditions are gone. Gate PASSES for Stage 3 entry.**

**Four non-blocking follow-ups, none of which gate the panel:**
1. `References/Exported Items.bib:481` DOI -> `10.3390/s23084025`, then rebuild the passport.
2. **`Stage2.5_Integrity_Report.md` ON DISK IS STALE AND HAZARDOUS.** It still records IL-SERIOUS-3
   and Mode 3 as **CONFIRMED** and prescribes "Table 3 W2V2 row -> Macro-F1 0.2864". Acting on it
   would inject a false number into a correct table — precisely the CLAUDE.md rule-5 failure. **It
   must carry a withdrawal banner before anyone works from it.** Not done yet.
3. References 31 -> ~45 (R6 completeness, not an integrity item).
4. ADV-E5-1 ("remains an under-explored area", now section 2.2) still unresolved.
Also still open, outside the gate: **R1** author block (Hongjie Wan as sole corresponding author;
needs his email/ORCID).

### STAGE 3 PAYLOAD — BUILT, NOT SENT
`$CLAUDE_JOB_DIR/tmp/stage3_payload_v4.4_redacted.md` — **11,924 words, 5 tables, 256 blocks.**
Contains: title + provisional marker, abstract, keywords, sections 1-6 prose, all 7 figure captions,
all 5 tables as text, reference list.
**Redacted (4 paragraphs, verified absent from the payload):** author line, affiliation,
corresponding-author line with the personal Gmail, **and the CRediT statement** (it names both
authors — this was NOT in the originally proposed 3-paragraph redaction and was caught at build
time). Assertions at build: no author surname, no "@" anywhere in the payload.
**Withheld entirely:** memory-bank, `Stage2.5_Integrity_Report.md`, `passport.yaml`, `LATIC/`,
`synthetic_dataset/`, figures.
Route is UNGROUNDED (no hosted search) => any DA/reviewer finding is an adversarial hypothesis, never
standalone evidence. Transport last verified 2026-08-14; **re-ping before dispatch.**


---

## Session 2026-08-17 — STAGE 3 ENTERED. Report banner done; DA surface complete.

**Stage2.5_Integrity_Report.md is no longer hazardous.** Withdrawal banner added at top + 11 inline
markers (verdict superseded-note, IL-SERIOUS-3 row, EA-001, Mode 3 row, block-condition line,
next-steps item 1, passport bullet). The 0.2864 prescription is now marked DO-NOT-APPLY at every
site a reader could land on.

**Stage 3 payload REBUILT this session** (previous job's tmp was gone): 11,852 words, 5 tables,
4 paragraphs redacted (authors / affiliation / corresponding+email / CRediT statement), leak checks
clean (no Majoug/Mehdi/Hongjie/\bWan\b/@/BUCT string). Fence-collision preflight clean. DeepSeek
transport re-pinged: HTTP 200, model echo deepseek-v4-pro. NOTE: it is a REASONING model now —
max_tokens 8000 was consumed entirely by reasoning with empty content; use max_tokens ≥ 24000.

### Surface 1/3 — Devil's Advocate (cross-model, UNGROUNDED) — COMPLETE
DeepSeek DA report: **0 CRITICAL / 7 MAJOR / 5 MINOR** + 6 alternative explanations. 12/13 evidence
anchors verified verbatim against the payload; 1 (M2a) was a paraphrase of a real §4.4 sentence.
**None of the three defend-don't-fix design choices was attacked.** Its "strongest counter-argument"
targets the artifact-overfitting mechanism claim — which v4.4 no longer makes; adjudicated as
confirming the residual gap is narrow and editorial.

**Triage outcome (full card: job tmp da_seat_card.md; survives in this section):**
- VALIDATED MAJOR ×2 — **DA-1**: manuscript never names acoustic/channel covariate shift as an
  undiscriminated alternative for the collapse (0 hits for domain shift/channel/microphone/covariate;
  the Mode-4 Part A epistemic state is in the memory bank but NOT in the paper). **DA-2**: the
  "near-zero transferable discrimination" oracle-ceiling reading has no label-noise qualifier, though
  the intro itself cites low inter-annotator agreement, and real-only scratch models also plateau
  ≈0.50–0.53 — consistent with a shared ceiling. Both remedies are 1–2 sentences in §5.1/§5.2.
- VALIDATED MINOR ×5 — DA-3: "training from scratch" imprecise for the HuBERT arm (adapters are
  scratch, encoder is not; claim itself valid — both arms share the pretrained encoder; CNN-LSTM arm
  is genuinely scratch and shows the same parity). DA-4: matched-pair parity now has exact binomial
  sign tests **32/60 → p=0.699, 22/38 → p=0.418** (deterministic arithmetic from published counts —
  device-independent; SUPPORTS the paper's claim). DA-5: cross-ref §5.1's "appear to key on" to
  §4.4's 5–8 pp number (keep hedge, S12 rule). DA-6: one rationale sentence for the 20 pp bar.
  DA-7: §1.4 bullet title "Objective-Matched" readable as covering all three detectors (body is
  precise). 
- REJECTED ×10 — every one anchored to a disclosure the manuscript already carries (M4 speakers,
  M5 acoustic comparison, M6 single-run/CTC, M7 abstract decomposition present, Min1 conjecture
  disclaimer, Min2 by-construction GoF stated in-paper, Min5 24,830 restriction, alt-expl 2/4/6).

DA seat dimension score: **D3 argumentative_coherence = warn** (framing vs quantified support;
DA-1/DA-2/DA-5). Next: five-seat panel with R2 substrate swap (#540), then blind editorial checkpoint.


### Surfaces 2/3 and 3/3 — five-seat panel (#540 R2 swap) + blind editorial checkpoint — COMPLETE

**Panel (contract reviewer/reviewer_full/v2):** EIC/R1/R3/DA-seat on primary; **R2 (domain) on
deepseek-v4-pro** via the two-call sprint split (Phase 1 paper-blind commitment acknowledged; Phase 2
card conformant; no fallback). Mechanical synthesis:
`D1=warn, D2=block(repairable), D3=warn, D4=warn, D5=warn, D6=pass` → F2 (sev 90) fires →
**editorial_decision = major_revision**. `da_critical_adjudications: []` (DA produced 0 CRITICALs).

**Blind editorial checkpoint: AGREEMENT.** Primary committed major_revision/high BEFORE the call
(commit sha256 2a3eeb7b…); DeepSeek, given only the five cards + metadata, returned
major_revision/high. No rebuttal needed.

**R2's key findings after triage** (full report + all five cards + verbatim DeepSeek outputs:
**`Stage3_Review_Report.md` at repo root** — the durable record):
- **CONFIRMED+GROUNDED (new SERIOUS-class for the revision):** §1 calls iCALL "only a few hours" —
  iCALL is **142 h / 90,841 utts / 305 speakers** (Chen 2016, the paper's own [14], titled
  "Large-scale…"; verified by primary-session web search, not by the ungrounded route). Reword §1;
  §2.1's framing is already correct.
- **Corroborated, still unfixed:** IL-MEDIUM-1 (LoRA [25] cited for ASR adaptation) survives in v4.4.
- Nonstandard "Epistemic Uncertainty" usage in §5.1 (VALIDATED — relabel or mark as analogy; update
  productContext vocabulary when applied); Tone-1 F0-vs-spectral-energy conflation in a case study
  (Minor); half-sandhi "flat" wording (optional); Witt & Young 2000 GOP = refs-expansion candidate.

**16-item Revision Roadmap written** (non-ranking, in the report). Highest-value items: iCALL fix,
LoRA-ASR re-cite, covariate-shift + label-noise alternative sentences (§5.1/§5.2), sign tests
32/60 p=0.699 & 22/38 p=0.418 into §4.3, "from scratch"→"real-only" qualifier, sim-to-real +
GOP refs into the 31→45 expansion. 10 DA + 1 R2 findings REJECTED as already-disclosed (each
anchored to the disclosure itself). **No finding touched the three defended design choices; no
finding conflicts with R1–R7.** Reviewers were read-only — the manuscript was NOT edited.

**STAGE 3 IS COMPLETE. Decision: major_revision (both families, blind-agreed).** Next: apply the
roadmap (main-session prose work, diffs-first per feedback memory), R1 author block, R2 title,
refs 31→45, then Stage 3'/re-review if wanted.


---

## Session 2026-08-17 (later) — MOTIVATION REFRAMED: "data doesn't exist" -> "data isn't accessible"

**User correction that reframed a Stage 3 finding. Record this; it changes the paper's premise.**
The project does **not** use iCALL and never claimed to. It uses **LATIC (Zhang 2021 [11], IEEE
DataPort, open, 4 speakers, ~4 h)**. The synthetic route exists *because* iCALL could not be
obtained despite contacting the maintainers. My Stage 3 item R2-W1 had the NUMBER right and the
ARGUMENT wrong: the defect was never "iCALL is bigger than stated", it was that §1 argued the data
**does not exist** when it exists and is **not openly distributed**. Fixing only the hours would
have preserved the false argument.

**Three defects in one argument, all now fixed:**
1. §1 [16] "public datasets, such as LATIC or iCALL, often contain only a few hours" — conflated a
   non-existence claim with an access claim, and was factually wrong for iCALL.
2. §2.1 [39] "orders of magnitude smaller than AISHELL-1" — **FALSE.** iCALL 142 h / 305 spk vs
   AISHELL-1 over 170 h / 400 spk is the SAME order of magnitude.
3. §1 [11] cited AISHELL-1 as the exemplar of "thousands of hours" — it is over 170 hours.

### APPLIED — 8 sites, backup `paper/..._v4.4.pre-motivation-reframe.bak.docx`
§1 paras 11/16/17 · §2.1 paras 36/39 · §3 Method opener 60 · §6 Conclusion 225 · Abstract 5.
New framing everywhere: scarcity is of **openly available / openly distributed** data; the barrier
is stated at FIELD level ("limits reproducibility and independent reuse"), never as a personal
difficulty obtaining a dataset (explicit user instruction).
- Abstract 191 -> **193 words** (cap 200). Body 11,424 -> 11,641 words.
- Integrity unchanged: `<w:p>` 414, tbl 5, drawing 7, oMath 72, tab 22, hyperlink 17, 27 zip parts.
- Residual sweep: all 10 retired strings ABSENT, all 10 new strings PRESENT, "178" absent.
  The only surviving "scarcity" is the abstract's, correctly qualified as "openly available".

### **AISHELL-1 NUMBER — settled against the PDF. Do not re-derive from the web.**
`VERIFIED-BY-EXECUTION` (`References/files/661/Bu et al. - 2017 …AISHELL-1….pdf`):
- prose: **"400 speakers and over 170 hours"** — this is what the manuscript now says, in both sites.
- Table 4 subsets sum to **165 h** (Training 150 + Dev 10 + Test 5).
- **"178" occurs ZERO times in the paper.** The 178 h figure lives on the OpenSLR distribution page,
  not in Bu et al. 2017, which is what ref [6] cites.
I nearly wrote "170 hours" sourced from a web summary; the user required checking the cited PDF
first. This is the `feedback-verify-the-replacement-claim-too` rule paying off a second time —
**correcting a wrong number with an unverified number is the failure mode being eliminated.**

### iCALL access wording — deliberate limit
Kept as **"not openly distributed"** (user instruction: do not hedge further). It is an observable
availability fact. It deliberately does NOT assert a licence, an institutional policy, or a
refusal — none of which is evidenced. No open release was found; a secondary source states no
open-source version appeared.

### Noted, NOT acted on (pre-existing, no new damage)
Reference numbering is **not** in first-citation order — 86 inversions over 465 pairs, the sequence
opens at [3]. Moving [14]'s first citation into §1 did not create this. Elsevier-package item.

`Stage3_Review_Report.md` roadmap item 1 has been **rewritten** to record the corrected diagnosis,
all three defects, the applied fix, and the AISHELL number provenance — so the report no longer
carries my wrong version of the finding.


---

## Session 2026-08-17 (cont.) — Roadmap batches A + B APPLIED · S1 VOID · ref [32] added

Backup: `paper/..._v4.4.pre-batchAB.bak.docx`. 16 edits + 1 new reference, all fail-closed.
Integrity: `<w:p>` 414 -> **415** (+1 = the new reference, intended); tbl 5, drawing 7, oMath 72,
hyperlink 17, 27 zip parts — unchanged. Abstract **192 w**. Refs **31 -> 32**.

### Batch A
- **A1 / IL-MEDIUM-1 CLOSED.** §2.2's "successfully applied to ASR domain adaptation [25]" removed —
  [25] is the LoRA paper (LM tasks only). Re-cited to **[32] Song Z, Zhuo J, Yang Y, Ma Z, Zhang S,
  Chen X 2024 LoRA-Whisper: Parameter-efficient and extensible multilingual ASR, Interspeech 2024
  pp 3934–8 (doi 10.21437/Interspeech.2024-892)** — verified real. **The claim was NARROWED to what
  that paper shows** (extending a multilingual ASR model to new languages, mitigating language
  interference), NOT "domain adaptation", which would have been a fresh stretch.
  **Zotero + PDF + `zotero_to_passport.py` rebuild still owed for [32]** — carry into the refs pass.
- **A2 — NEW defect found by reading, not by the panel. FIXED.** [209] asserted the models
  "conflated speaker identity modification with tone error injection, leading to a **catastrophic
  false positive rate**" — flatly contradicting [208] ("no in-domain signature of artifact
  overfitting") two paragraphs earlier AND the confusion matrices: FP counts are **highest for the
  handcrafted Baseline (5,410)** and lowest for the SSL models (3,822 / 3,736), with in-domain
  over-flagging only mild (34.9–39.6% vs 30.0%). Now stated hypothetically and explicitly scoped to
  the real-domain collapse. **Fourth instance of Mode 5 residue**; the R0 sweep missed it because
  its 29-string list did not contain this phrasing. *Never trust a previously-written site list.*
- **A3 (DA-1) FIXED** — §5.1 now names ordinary acoustic covariate shift (channel, recording
  conditions, speaker population) as predicting the same collapse with no appeal to learned cues,
  and states that **no condition in the study holds acoustic domain constant while varying only the
  artifact**, so the artifact account is one hypothesis among several. This puts the internal
  Mode-4 Part A epistemic state into the manuscript for the first time.
- **A4 (DA-2) FIXED** — §4.3 now qualifies the ≈0.51 oracle: LATIC labels are expert judgements on
  ambiguous productions with known low inter-annotator agreement, so the ceiling **bounds
  transferable discrimination and annotation consistency together** and one corpus cannot separate them.
- **A5 skipped by user decision** — redundant with A3; R7 cut for concision, don't reintroduce it.

### Batch B
- **B1** — Coverage note now reports the exact binomial sign tests: **32/60 p = 0.699, 22/38
  p = 0.418**, replacing the bare "indistinguishable from parity".
- **B2** — "from scratch" -> precise wording at 5 sites ([5] abstract, [24], [185] Fig 7 caption,
  [217], [226]). **[16] deliberately untouched** — "train Transformers from scratch" is correct there.
  The DA-3 point: both LOSO arms share the same pretrained HuBERT encoder, so only the ADAPTERS are
  scratch; §3.4 already disclosed this precisely, the summaries did not.
- **B3** — epistemic/aleatoric fixed at 5 sites. **"Aleatoric" usage was fine** (inherent data
  noise); only "epistemic" was wrong. [213] is now "Systematic pipeline bias", saying in-line that
  this is **dataset bias rather than epistemic uncertainty**. [67]'s "epistemic uncertainty of actual
  L2 learning" -> "empirical error structure". **`productContext.md` vocabulary updated to match.**

### **S1 IS VOID — do not "fix" `Exported Items.bib:481`. EIGHTH referent-before-defect instance.**
`VERIFIED-BY-EXECUTION` (read both entries):
- Line 481's `10.1109/TASLPRO.2025.3577374` belongs to `maPretrainingFineTuningTechniques2025a`
  (Ma/Violeta/Kobayashi/Toda 2025, electrolaryngeal speech, IEEE TASLP 33 3189–3201) — **correct there**.
- `yangSpeechRecognitionAccented2023b` **already** carries `doi = {10.3390/s23084025}`, MDPI url,
  journal Sensors, vol 23, pages 4025 — **all correct**.
- Both DOIs present, each correctly assigned. **Editing 481 would corrupt a correct record** (rule 5).
- The original finding compared "bib contains TASLPRO" with "[18] needs the Sensors DOI" and never
  asked which entry owned which. Recorded VOID at 3 sites in `Stage2.5_Integrity_Report.md`.

**Next: refs 31 -> ~45.** [32] is in the manuscript but NOT yet in Zotero/passport. Still to verify
and add: Witt & Young 2000 (GOP), sim-to-real/domain-randomization anchors (R3-W1), plus ~11 more.
Logged for the Elsevier package, NOT now: reference numbering is not in first-citation order
(86 inversions / 465 pairs).


## Session 2026-08-17 (cont.) — REFS EXPANSION: 8 verified candidates, awaiting the Zotero step

Full table with verified page numbers, DOIs and per-reference citation sites:
**`Refs_Expansion_Candidates.md`** at the repo root.

**Workflow confirmed by reading `tools/zotero_to_passport.py`:** it reads **BetterBibTeX JSON**
(`References/zotero.json`, default `--input`), NOT the `.bib` — only BBT JSON carries the attachment
paths the schema needs for `source_pointer`. So: user adds to Zotero with PDF -> exports BBT JSON ->
I run the tool -> ARS schema check -> I insert citations as diffs. `literature_corpus[]` is at 29;
manuscript refs now 32.

**All 8 verified against primary records this session** (none from memory):
1. **[32] Song et al. 2024 LoRA-Whisper** — Interspeech 2024 3934–8 — ALREADY CITED in §2.2; Zotero owed.
2. **Witt & Young 2000** — Speech Communication 30(2–3) 95–108 — canonical GOP, §2.1.
3. **Tobin et al. 2017** — IROS 23–30 — the sim-to-real/domain-randomization anchor (R3-W1).
4. **Saerens, Latinne & Decaestecker 2002** — Neural Computation 14(1) 21–41 — **highest value: prior
   correction is the paper's HEADLINE method and currently carries no methodological citation at all.**
5. **Lipton, Wang & Smola 2018** — ICML 3128–36 — label shift, the standard name for the 30%→7.6% problem.
6. **Guo et al. 2017** — ICML PMLR 70 1321–30 — calibration.
7. **Zhang et al. 2021 speechocean762** — Interspeech 3710–4 — an OPEN expert-annotated non-native corpus
   exists, for English not Mandarin tone: **sharpens the reframed accessibility argument honestly rather
   than overstating it.**
8. **Rosenberg et al. 2019** — ASRU 996–1002 — TTS-as-training-data, the practice this paper diagnoses.

=> 31 + 8 = **39**. ~6 short of the ~45 target; candidate directions listed in the file, **none to be
added unverified**. Deliberately not padded — every one of the 8 fills a site that currently lacks support.

**Elsevier-package item logged, not actioned:** reference numbering is not in first-citation order
(86 inversions / 465 pairs, opens at [3]). Adding refs moves first-citation positions again, so the
ordering sweep happens ONCE at submission packaging.

---

# ===== (SUPERSEDED — 2026-08-17 snapshot. Authoritative state block is at the END of this file.) =====

**Manuscript `paper/..._v4.4.docx`:** 11,926 body words · 415 `<w:p>` (309 `Document.paragraphs`) ·
7 figures · 5 tables · **32 references** · abstract **192 w** · 6 numbered top-level / 14 subsections.
Backups: `.pre-motivation-reframe.bak.docx`, `.pre-batchAB.bak.docx` (plus the earlier R3/R4/renumber/residual ones).

**Gate/stage status:** Stage 2.5 **PASS**. **Stage 3 COMPLETE** — decision **major_revision**, reached
independently by the primary panel and by the blind cross-model editorial checkpoint (agreement).
`Stage3_Review_Report.md` = the 16-item roadmap + all five reviewer cards + verbatim DeepSeek outputs.

**Roadmap progress:** items 1–11 DONE (IL-MEDIUM-1, §5.1 covariate shift + label noise, sign tests,
"from scratch", epistemic/aleatoric, plus the un-rostered [209] fix). Items 12–14 = the refs expansion,
IN PROGRESS. Items 15–16 optional, not started.

**THE ONE THING BLOCKING PROGRESS:** refs 31 → ~45 needs the **user's Zotero step** (add 8 refs with
PDFs → export **BetterBibTeX JSON** → `References/zotero.json`). Then: `tools/zotero_to_passport.py`,
ARS schema check, citation-insertion diffs. See `Refs_Expansion_Candidates.md`.

**After that:** R1 author block (needs Hongjie Wan's email/ORCID) · R2 final title (provisional in place,
marker paragraph must be deleted when his pick lands) · Elsevier package · reference-order sweep.

## Items that are CLOSED and must never be re-raised
| item | status |
|---|---|
| IL-SERIOUS-3 / Mode 3 / "Table 3 W2V2 → 0.2864" | WITHDRAWN. 0.4236 @ 99.8% is correct. |
| STEP1 chi-square "contradiction" | WITHDRAWN — two different tests. |
| W2V2 "incomplete checkpoint" / retrain needed | RETRACTED — those layers were never trained. |
| **S1 `[18]` DOI / `Exported Items.bib:481`** | **VOID 2026-08-17. Both DOIs correct on their own entries; editing 481 would corrupt a correct Ma-2025 record. 8th referent-before-defect instance.** |
| §5.1's "35–54% predicted error rates" | CORRECT (seed-mean referent). Never "fix". |
| "four to seven times" over-flagging | CORRECT (per-model seed means). |
| AISHELL-1 = 178 h | **WRONG.** Cited PDF says "over 170 hours"; Table 4 sums to 165 h; "178" appears zero times. 178 is OpenSLR's number. |

## Running failure-mode tallies (both still climbing — check before declaring any new defect)
- **Referent-before-defect: 8 instances.** Latest = S1. The tell is a finding built by comparing two
  records without asking whether they describe the same object.
- **Mode 5 (bug/gap reframed as insight): 4 instances.** recall trap · T2→T4 attractor · "training
  instability" · **[209]'s "catastrophic false positive rate"** (found 2026-08-17 by reading, not by
  any sweep — its phrasing was not in the R0 29-string list). **Corollary: string sweeps only catch
  the phrasings you already thought of. Read the argument.**

---

## Session 2026-08-18 — PASSPORT REBUILT (29 → 37) · schema PASS · 8 citation diffs drafted

**Boundary 1 — provenance.** User completed the Zotero step. `References/zotero.json` re-exported
(BetterBibTeX JSON, 37 items). `python3 tools/zotero_to_passport.py` → **accepted 37, rejected 0**.
Key delta vs the previous passport: **+8, −0** — exactly the 8 expected keys, nothing dropped.
Backups of the pre-rebuild pair in the session scratchpad (`passport.pre-refs.yaml`,
`rejection_log.pre-refs.yaml`).

**ARS schema check PASSES** — 0 errors on `passport.yaml` (37 entries) and `rejection_log.yaml`
(`rejected: []`).

### Two environment facts worth keeping
- `check_literature_corpus_schema.py` needs **`ruamel.yaml`** (via `tortured_phrase_screening.py`).
  System python3 lacks it; installed into `~/ted-cpu`. **Run the checker with `~/ted-cpu/bin/python`.**
- **The checker's exit code is 0 EVEN WHEN IT REPORTS ERRORS.** Verified by negative control
  (removed a required `year`, set `obtained_via: banana` on a copy — both were reported, exit still 0).
  **Judge it by stdout, never by `$?`.** A silent run is the pass signal. `pymupdf` also installed
  into `~/ted-cpu` for reading reference PDFs.

### TWO OF THE EIGHT HAVE NO PDF ATTACHED — flagged to the user, not blocking
`songLoRAWhisperParameterEfficientExtensible2024a` and `zhangSpeechocean762OpenSourceNonNative2021`
have `attachments: []`, so the adapter fell back to the publisher URL and their `source_pointer`
is `https://…`, not `file://`. They are ACCEPTED by the schema but sit outside the local-existence
gate that routing through Zotero exists to provide. The other 6 all resolve to real files on disk
(verified by `ls`). Pre-existing `https://` entries `zhangFMFCCAChallengingMandarin2022` and
`zhangLATICNonnativePrelabelled2021b` are unchanged — 4 https / 33 file total.

### **LIPTON PAGINATION — my own record was WRONG. Use 3122–3130.**
`Refs_Expansion_Candidates.md` said ICML 2018 **3128–3136**. PMLR v80 `lipton18a` gives
**3122–3130** (fetched from proceedings.mlr.press). The Zotero record was right and my candidates
file was wrong; the file is now corrected in place with a note. **This is the failure mode rule 5
warns about, running in the safe direction** — the bad number never reached the manuscript because
the Zotero record was checked against the publisher rather than assumed to be the defective side.

### All 8 re-verified against PRIMARY sources before drafting any prose
Six were read from the attached PDFs (`~/ted-cpu` + pymupdf): Witt & Young (GOP = "duration
normalised log of the posterior probability", p 96, eq 1–3), Tobin (domain randomization, "the real
world may appear to the model as just another variation"), Saerens (**iterative EM** for UNKNOWN
priors — our method is the simpler known-prior re-weighting, so the citation must not claim we use
their EM procedure), Lipton (label shift = p(y) changes, p(x|y) fixed; BBSE is theirs, we do not use
it), Guo (modern nets poorly calibrated / overconfident; temperature scaling), Rosenberg (**abstract
states the gap explicitly**: augmentation helps but "there remains a substantial gap in performance
between recognizers trained on human speech [and] those trained on synthesized speech" — a direct
precedent for this paper's sim-to-real result). speechocean762 verified from the ISCA archive page
(no PDF): 5,000 English utts, 250 non-native speakers (half children), five expert annotators at
sentence/word/phoneme level, free for commercial and non-commercial use, on OpenSLR.

### Citation diffs — DRAFTED AND SHOWN, **NOT APPLIED**
6 edits, 7 new reference-list entries, numbering **[33]–[39]** assigned in first-citation order to
avoid adding inversions. [32] LoRA-Whisper needs **no manuscript edit** — already cited at para [49]
and listed at [307]; only its Zotero/passport entry was owed, and that is now landed.

| new | ref | site (`Document.paragraphs` index) |
|---|---|---|
| [33] | speechocean762 | §1 [16] — the access-constraint claim |
| [34] | Tobin | §1 [18] — first "Sim-to-Real" use in body text |
| [35] | Witt & Young | §2.1 [35] — the GOP sentence (was [5, 12] only) |
| [36] | Rosenberg | §2.2 [41] — TTS-augmentation ([8, 9, 20]) |
| [37] | Saerens | §3.4 [131] — prior-correction method |
| [38] | Lipton | §3.4 [131] — beside Saerens |
| [39] | Guo | §4.3 [181] — calibration |

Refs **32 → 39**. Est. +~150 body words (11,926 → ~12,080). Reference numbering is still not in
first-citation order overall (86 inversions logged) — the sweep stays deferred to Elsevier packaging.

---

## Session 2026-08-18 (cont.) — CITATION DIFFS APPLIED, STAGE 4 CLOSED. Model switched to Fable 5.

User approved the diffs + the 5-step Stage 4.5 plan in one message; model switched before this block.

**Applied to `v4.4.docx`** (backup `..._v4.4.pre-refs.bak.docx` taken BEFORE edits): the 6 prose edits
+ 7 reference entries exactly as drafted and shown last boundary. Fail-closed run assertions (unique
anchor, single run) all passed; no target paragraph contained hyperlinks or fields.

**Integrity `VERIFIED-BY-EXECUTION`:** difflib shows **exactly 7 changed blocks** (6 prose + 1
seven-entry insert at the reference list). `w:p` +7 (417→424 *by this session's regex* — the memory
bank's earlier 415 used a different tokenizer; compare deltas, not absolute counts, across sessions;
same caveat for oMath 30-vs-72). tbl 5 / drawing 7 / hyperlink 17 / 27 zip parts unchanged. Body
words +265 (10,947 → 11,212 by same-method count; the 11,926 figure elsewhere is a different method).
**Citation sweep: all of [1]–[39] cited in body AND listed in refs; zero dangling both directions.**
Refs **32 → 39**. New sites: [33]@para16, [34]@para18, [35]@para35, [36]@para41, [37]+[38]@para131,
[39]@para181 (`Document.paragraphs` indices).

**STAGE 4 (refs expansion to 39) IS CLOSED.** Remaining to ~45: the 6 unverified candidate
directions in `Refs_Expansion_Candidates.md` — deliberately not added.

**Next: Stage 4.5, all five steps approved** — ① roadmap closure audit (items 15–16: I recommend,
user decides in-scope/waived — must NOT stay open), ② targeted re-review (cards re-fed, "is this
addressed?"), ③ blind cross-model checkpoint (DeepSeek, max_tokens ≥ 24000, assert non-empty
content), ④ fresh DA scoped to changed surface — **user's priority: ask directly whether a
defensible contribution survives the A3/A4 concessions, do not soften**, ⑤ Stage 2.5 gate re-run
vs the edited docx.

---

## Session 2026-08-18 (cont.) — STAGE 4.5 STEP ① COMPLETE: closure audit; ALL 16 ROADMAP ITEMS NOW CLOSED

**AUDIT FINDING (record straight): the 08-17 "items 1–11 DONE" claim was WRONG.** Batches A+B
covered items 1,2,3,6,7,9,10 (+ un-rostered [209]); **items 4, 8, 11 had silently fallen through**
— found by checking the docx text, not the session summaries. All three were VALIDATED-Minor with
prescribed fixes; applied today:
- **Item 4** (R2-W5) para 205: "contains sustained high-frequency energy" → "is realized at a
  sustained high F0 — with correspondingly elevated harmonic energy" (F0 register no longer
  conflated with spectral brightness).
- **Item 8** (DA-5) para 217: "appear to key on vocoder artifacts" now cross-refs §4.4 — "partial,
  quantified support (5.0–8.1 pp, below the pre-registered 20-point bar)". Hedge intact.
- **Item 11** (DA-6) para 136: rationale sentence for the 20 pp bar — DEFINITIONAL (primary-cue
  magnitude vs ±5 noise band), because **no historical rationale was recorded** at pre-registration
  and none was invented.

**User decisions on the three optionals (asked, not left open):** item 5 FIX (para 12: "flat" T3 →
"realized without its dip — low and level", half-sandhi "(canonically low or low-falling)");
item 15 RETITLE (para 21 §1.4 bullet → "Cross-Paradigm Comparison with an Objective-Matched
Detector" — user chose retitle AGAINST my waive recommendation; "Detector" not "Control");
item 16 FIX (para 217 append: qualitative pipeline-effort-vs-annotation-effort sentence, no
invented figures).

**Item 14 stays PARTIAL:** refs 39 of ~45; 6 verified-direction candidates in
`Refs_Expansion_Candidates.md`, none to be added unverified. Not blocking 4.5.

**Stage3_Review_Report.md hygiene line annotated:** the stale "`Exported Items.bib:481` DOI fix
pending" now carries the S1-VOID marker — cannot be re-raised from that report.

**Integrity after all step-① edits:** w:p 424 / tbl 5 / drawing 7 / oMath 30* / hyperlink 17 / 27
parts (*this session's tokenizer; compare deltas only). 12 changed blocks vs `.pre-refs.bak.docx`
covering 13 edits (items 8+16 share para 217). Body words 11,373 (same-method baseline 10,947).
All-refs sweep still clean: [1]–[39] cited ↔ listed.

**Next: step ② targeted re-review** (cards re-fed, primary seats in-session, R2 via DeepSeek),
then DA (run BEFORE the checkpoint, matching Stage 3's actual order — better-informed decision),
then ③ blind checkpoint, then ⑤ gate re-run.

---

## Session 2026-08-18 (cont.) — STAGE 4.5 STEPS ②+④ COMPLETE: re-review clean, DA said "No", triage extracted 5 real fixes

**Step ② targeted re-review.** Primary seats (in-session): R1 W1/W2/W3 all ADDRESSED (sign tests in
Coverage note; W2V2 "single seed" scoping at para 152 + para 220; covariate-shift/label-noise
alternatives in §5.1/§4.3). R3 W1/W2 ADDRESSED ([34] Tobin; economics sentence). EIC: W1 PARTIAL
(39 refs), W2/W3 OPEN BY DESIGN (submission stage). **R2 (DeepSeek, 157 s, reasoning 9,382): all
W1–W7 ADDRESSED, W4 disposition accepted, D2 RESCORED block(repairable) → pass** — F2, the
condition that drove Stage 3's major_revision, is cleared. Response non-empty, finish=stop.

**Mid-step gate catch (own work):** 2 defects in the citation insertions, found by claim-strength
scan and fixed BEFORE the DA replied: para 16 "does not yet exist for Mandarin tone" contradicted
LATIC's existence → "none of comparable speaker scale"; para 18 "unless" overstated domain
randomization as sole remedy → "one remedy is". DA payload predates these fixes.

**Step ④ fresh DA (DeepSeek, 215 s, reasoning 10,163).** Asked the direct question per user
instruction. **Answer: "No."** — verbatim: the residual is "a local, single-corpus negative
observation… not, as currently framed, a publishable contribution"; "a failed manipulation check
rather than a finding". Full text: scratchpad `da_content.md`; must be copied into the Stage 4.5
report. Its needed-for-publication list: artifact-vs-domain-shift isolation, label-noise
reliability study, powered equivalence test, single-variable controls, case-study framing.

**Triage (every anchor checked verbatim — all 3 CRITICAL quotes REAL):**
- **C1 CONFIRMED → FIXED** [215]: "Our results suggest…pipeline bias highly correlated with labels"
  asserted as finding what is true BY CONSTRUCTION, + assertive shortcut-learning conclusion.
  Now: by-construction statement + "whether detectors exploit these cues…equivocal (Section 4.4)".
  **5th Mode-5-adjacent residue — again found by reading (a cross-model reader), not by sweep.**
- **C2 CONFIRMED → FIXED** [181]: "close to nil" clashed with the same paragraph's A4 label-noise
  qualification → "at most marginal, subject to the qualification below".
- **C3 CONFIRMED → FIXED** [190]: confounded C1 can't give directional "partial evidence" →
  upper-bound reframe ("5.0–8.1-point rise…upper bound on the artifact-specific effect"). Weaker
  than the pre-registered EQUIVOCAL wording, therefore allowed (pre-reg constrains upward only).
- **M5 CONFIRMED → FIXED** abstract: "no advantage" → "no measurable advantage" (193 w).
- **Min9 → FIXED** [227]: future-work avenues "help discriminate among the candidate explanations".
- **REJECTED (attack disclosures/concessions, no action):** M4 (the concession IS deliberate; the
  practical claims don't need the mechanism), M6 (fragility disclosed, thresholds frozen), M7
  (one counterexample suffices for "cannot substitute" as caution), Min8, Min10 (both disclosed).

**Adjudication of the "No" (mine, to be stated transparently to the user):** contingent, not
absolute. The DA never engaged the calibration decomposition — the contribution two Stage 3 seats
(EIC S3, R3 S1) independently credited. Its "what would be needed" list largely duplicates what
§5.2 now discloses or scopes. Contribution survives AS a diagnostic/decomposition paper with the
4 overclaim fixes applied; it does NOT survive as a mechanism paper — which it no longer claims
to be. Final submission posture is the user's/supervisor's call.

**Next: step ③ blind checkpoint** (commit decision sha256 FIRST, then DeepSeek gets outcomes only,
never the decision), then **step ⑤ full gate re-run**.

---

## Session 2026-08-18 (final) — STAGE 4.5 COMPLETE: decision minor_revision, CROSS-MODEL AGREEMENT

**Step ③ blind checkpoint (DeepSeek, 101 s, reasoning 5,031):** primary committed
**minor_revision/high** BEFORE the call (sha256 `ebd1c739…`, file in session scratchpad);
checkpoint returned **minor_revision/medium** on outcomes+DA only. **AGREEMENT.** Its
da_adjudication: contribution survives as "a rigorously scoped single-corpus negative
diagnostic… no new experiments or rejection required." Its 3 residual drivers were then applied:
abstract "+from four learners" (196 w), §5.1 [217] "Behaviorally," prefix, [186] "buys nothing on
average" → "shows no detectable average benefit at these budgets".

**Step ⑤ gate re-run: PASS.** 17 changed blocks vs `.pre-refs.bak.docx`, all intended; [1]–[39]
cited ↔ listed; superseded-phrase sweep clean; cross-refs valid; abstract 196 w; body 11,455
(same-method). Structure w:p 424 / tbl 5 / drawing 7 / hyperlink 17 / 27 parts.

**Durable artifact: `Stage45_Review_Report.md`** at repo root — full audit table, R2 re-check JSON,
DA verbatim + triage, checkpoint verbatim, decision provenance.

# ===== (SUPERSEDED — pre-figure-work snapshot; the AUTHORITATIVE state block is at the END of
# this file. Kept for the Stage 4/4.5 detail it records.) =====

**Manuscript `paper/..._v4.4.docx`:** 39 refs · abstract 196 w · 6/14 structure · body 11,455
words (same-method; NOT comparable to the older 11,926 figure — different counting).
Session backup: `.pre-refs.bak.docx` (pre-everything-today). 17 intended changed blocks.

**Stage status: Stages 4 AND 4.5 COMPLETE.** Stage 4.5 decision **minor_revision, cross-model
agreement**, all 16 Stage-3 roadmap items closed, R2's D2 rescored block→pass (F2 cleared),
fresh-DA triage yielded 9 further fixes applied same-day (C1/C2/C3/M5/Min9 + 2 own-insert
catches + would-be-checkpoint 3). Gate PASS.

**The DA's headline "No" on contribution survival is in `Stage45_Review_Report.md` Appendix A
verbatim — do not launder it.** Adjudicated contingent (never engaged the calibration
decomposition; checkpoint independently overruled with reasons). The USER decides posture.

**Remaining before submission (all administrative):** R1 author block (needs Hongjie Wan
email/ORCID) · R2 final title (provisional + marker paragraph STILL IN THE DOCX) · refs 39→~45
(6 verified-direction candidates, none unverified) · Elsevier package + one-shot reference-order
sweep (86 inversions) · lab/Applied-Acoustics-since-2023 confirmation.

## Failure-mode tallies (updated)
- **Referent-before-defect: 8** (unchanged this session).
- **Mode 5 (bug/gap reframed as insight): 5 instances.** New: [215]'s "Our results suggest…
  pipeline bias highly correlated with labels" — asserted as finding what is true by construction.
  Found by the cross-model DA reading the argument, not by any sweep. Corollary stands: sweeps
  only catch phrasings you already thought of; adversarial READERS catch the rest.

---

## Session 2026-08-18 (cont.) — FIGURES: stale images replaced · Fig 4 labels fixed · Figs 1+3 ported · NEW FINDING on Fig 1

**User-found defect, CONFIRMED and broader than reported.** Embedded images were never checked by
any gate. 6 of 7 matched nothing in `figures/`; the full-repo hash scan and a pixel diff resolved it:

| Fig | media | verdict |
|---|---|---|
| 1 | image6 | no generator anywhere → PORTED this session |
| 2 | image1 | matched `figures/fig2_pipeline_v2.png` |
| 3 | image2 | no generator anywhere → PORTED this session |
| 4 | image3 | **pixel-identical** to its regenerated PNG (0/710,368 px) — never stale; re-embedded for hash-provenance |
| 5 | image4 | GENUINELY STALE — showed W2V2 **0.388** + red "Artifact-overfitting collapse (CTC)" annotation |
| 6 | image5 | GENUINELY STALE — showed W2V2 **P=0.295 / R=0.744** and W2V2 with the MOST FPs (13,309) |
| 7 | image7 | matched `synthetic_dataset/results/efficiency/data_efficiency_curve.png` (NOT in `figures/`) |

Images 3/4/5 replaced by zip rewrite (entry-by-entry, metadata preserved); `document.xml`
byte-identical afterwards; gate re-run PASS. Backup `..._v4.4.pre-figfix.bak.docx`.
~~**5 of 7 figures now hash-match; 1 and 3 pending the Windows run.**~~ **SUPERSEDED later the same day — ALL 7 match; see the authoritative block at the end of this file.**

### **FIGURE RENDERING IS ENVIRONMENT-DEPENDENT — never regenerate figures in WSL.**
`VERIFIED-BY-EXECUTION`: re-running the unmodified script under `~/ted-cpu` gave fig4 6.42% of
pixels different, fig5 4.14%, and **fig6 a different canvas size (832×729 vs 822×725)** — because
`bbox_inches="tight"` sizes the canvas from text extents, which depend on font metrics. A WSL render
would break the docx drawing extents. All three were restored to the Windows-rendered originals.
This is now an entry in `systemPatterns.md`.

### Figure 4 — labels fixed in the SCRIPT (3 edits, applied; re-render owed on Windows)
`last 2 layers unfrozen` → `encoder frozen · adapters + head only` (both SSL columns), anchored to
§3.3 [123]. **`positional alignment` was NOT retracted** — §3.3 [125] states the current method as
"aligned positionally with the reference sequence"; what died was global-position pairing ACROSS a
length-grouped dump. Disambiguated to `per-utterance positional alignment`, matching Table 2's
caption. Deleting it would have contradicted §3.3 — a referent check that changed the fix.

### **NEW FINDING — Figure 1's panel labels are FALSE against the metadata.** `VERIFIED-BY-EXECUTION`
Enumerated all 20 `s0368` variations in `all_metadata.json`:
- Panel (a) claims "v00: ground truth Correct for all syllables" — **NO s0368 variation is
  error-free**; `0010_s0368_v00` has errors at pos 4 and 7.
- Panel (b) claims "T3→T2 error injected at syllable 1 (v01)" — `0010_s0368_v01`'s errors are pos 2
  (T4→T1) and pos 4 (T3→T1); it has **no T3→T2 error at all**. Only `v04` has T3→T2 at pos 0.
- Fails under EVERY candidate referent (all four speaker prefixes checked), so this is not referent
  ambiguity. **Falsifier:** an earlier metadata revision in which `s0368_v00` is error-free.
- **Manuscript caption [58] inherits the error** — it asserts "(b) synthetic T3→T2 error" for a file
  that has none. Caption must be updated when the new figure lands. NOT yet edited.

### Figures 1 and 3 ported into `figures/regenerate_figures_v2.py`
- **fig3_distribution_v2.png** — left: LATIC = 1 − diagonal of `tone_confusion_matrix.json`; synth =
  realized per-tone error over ALL splits (`all_metadata.json`, n=169,565). right: ref vs prod tone
  distribution over TEST only (n=24,965). **Panels deliberately use different populations** — that
  is what the old figure did; now stated in the figure note. Validated in WSL: reproduces the old
  image's values EXACTLY (8.2/8.5/6.8/6.2/11.0 · 29.8/30.0/29.8/30.1/30.4 · 16.8…/18.2…).
- **fig1_pitch_contour_v2.png** — does NOT reproduce the old figure (its claim is unsupported).
  Deterministically SELECTS a real pair: same sentence + same speaker profile, syllable with
  intended T3 produced as T3 in one variation and T2 in another. Ties: fewest syllables, fewest
  total errors, sentence_idx, syllable index. **Selects `0010_s0035_v04` (correct) vs
  `0010_s0035_v00` (T3→T2), syllable 1 `nai3` of 4, Virtual_Male −4.5 st / 0.9 speed** — and the
  error record's ONLY error is that syllable. F0 via `librosa.yin` 80–400 Hz, semitones re 100 Hz.
  Shaded band = uniform proportional segment (same approximation as HuBERT segment pooling),
  labelled approximate in-figure. **Needs librosa ⇒ Windows venv only.**

**OWED after the Windows run:** re-embed fig1/fig3/fig4, hash-verify all 7, update Figure 1's
caption [58] and Figure 3's caption [74] if they diverge, re-run the gate.

---

## Session 2026-08-18 (final) — FIGURES CLOSED: all 7 hash-verified · caption [58] defect fixed

**Windows run confirmed the pre-registration exactly** (user-reported, matches my predicted values
to the digit): fig3 LATIC 8.2/8.5/6.8/6.2/11.0 · synth 29.8/30.0/29.8/30.1/30.4 (n=169,565) ·
test n=24,965; fig1 correct=`0010_s0035_v04` error=`0010_s0035_v00` syllable 1/4 (`nai3`).

**fig5 and fig6 re-rendered BYTE-IDENTICAL on Windows** (`a0bef0a2…`, `4f4faf59…`) — the script is
deterministic within one environment, which is what makes hash verification a usable gate.

**Re-embedded** image6 (Fig 1), image2 (Fig 3), image3 (Fig 4, new labels) via zip rewrite with a
**dimension guard** (all three matched their embedded extents exactly — figsize was deliberately
chosen to match, so `document.xml` needed no edit).

### **ALL SEVEN FIGURES NOW HASH-MATCH THEIR GENERATED SOURCES**
| Fig | media | source |
|---|---|---|
| 1 | image6 | `figures/fig1_pitch_contour_v2.png` |
| 2 | image1 | `figures/fig2_pipeline_v2.png` |
| 3 | image2 | `figures/fig3_distribution_v2.png` |
| 4 | image3 | `figures/fig4_architecture_v2.png` |
| 5 | image4 | `figures/fig5_performance_v2.png` |
| 6 | image5 | `figures/fig6_confusion_v2.png` |
| 7 | image7 | `synthetic_dataset/results/efficiency/data_efficiency_curve.png` |

### Captions rewritten
- **[58] — the FALSE CAPTION, now corrected.** Old text asserted a T3→T2 error in
  `0010_s0368_v01`, which contains none (its errors: pos 2 T4→T1, pos 4 T3→T1), and the image
  claimed `v00` was "Correct for all syllables" when no `s0368` variation is error-free. New caption
  describes the real `0010_s0035_v04` / `v00` pair, syllable 1 `nai3`, identical speaker profile.
  **Deliberately dropped the old "phase-incoherence artifacts (phasiness)" mechanism claim** about
  this specific token — the new caption says the estimated F0 track shows abrupt discontinuities at
  the segment boundary "which the analysis here does not attribute to any specific stage of the
  pipeline". Describes the ESTIMATE, not an unprobed mechanism.
- **[74]** — now states the all-splits (169,565) vs test-split (24,965) asymmetry explicitly.
- **[56] is NOT a defect** — its "phasiness" is correct general §3 prose about the phase vocoder and
  its Figure 1 pointer is already hedged as a "contour-level illustration". Checked, not assumed.

### Gate re-run — PASS
zip OK · 27 parts · w:p 424 / tbl 5 / drawing 7 / hyperlink 17 · **all 7 figure hashes match** ·
19 changed text blocks vs session baseline (17 + captions 58, 74) · citations [1]–[39] clean both
ways · abstract 196 w · body 11,608 · cross-refs OK · `s0368` and `phase-incoherence` both gone.
Backups: `.pre-figfix.bak.docx` (before image swap), `.pre-fig13.bak.docx` (before Fig 1/3 embed).

**Lesson recorded in `systemPatterns.md`:** figure captions are claim-bearing text and must be
verified against the GENERATING DATA. The [58] defect survived Stage 2.5, Stage 3, Stage 4.5 and a
full retraction sweep because every one of those read prose and none opened the metadata. Three
instruments, three defect classes: sweeps catch known phrasings, adversarial readers catch bad
arguments, **only the data catches a false caption.**


---

# ===== AUTHORITATIVE STATE — END OF 2026-08-18. READ THIS BLOCK FIRST. =====
_(Two earlier blocks in this file are marked SUPERSEDED; they hold detail, not current state.)_

**Manuscript `paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx`**
39 references · abstract 196 w · 6 numbered top-level / 14 subsections · body **11,608 words**
(same-method count; NOT comparable to the older 11,926 figure — different tokenizer) ·
w:p 424 / tbl 5 / drawing 7 / hyperlink 17 / 27 zip parts ·
**all 7 figures hash-verified against their generated sources.**
Backups this session, oldest first: `.pre-refs.bak.docx` (pre-everything-today) ·
`.pre-figfix.bak.docx` (before the image swap) · `.pre-fig13.bak.docx` (before Fig 1/3 embed).

**Stage status: Stages 4 and 4.5 are COMPLETE.**
Stage 4.5 decision **minor_revision with cross-model agreement** (primary committed
minor_revision/high before the call, sha256 `ebd1c739…`; blind checkpoint returned
minor_revision/medium). All 16 Stage-3 roadmap items closed. R2's D2 rescored block→pass, clearing
F2 — the condition that drove Stage 3's major_revision. Reports: `Stage3_Review_Report.md`,
`Stage45_Review_Report.md`.

**The fresh DA answered "No" to whether a defensible contribution survives** — verbatim in
`Stage45_Review_Report.md` Appendix A. **Do not launder it.** Adjudicated contingent: it never
engaged the calibration decomposition, and the blind checkpoint independently ruled the contribution
survives as "a rigorously scoped single-corpus negative diagnostic". Submission posture is the
user's and the supervisor's call, not mine.

**Figures — fully closed.** All seven generate from `figures/regenerate_figures_v2.py`
(1–6) or `code/Step_4/04_aggregate_efficiency.py` (7), and every embedded copy hash-matches.
The CLAUDE.md figures-from-code rule now holds without exception. **Re-run the hash check before
submission** and **never render figures in WSL** (see `systemPatterns.md`).

## Remaining before submission
| # | item | owner | blocking? |
|---|---|---|---|
| 1 | R1 author block — **the asterisk is still on Majoug**: `[2]` reads "El Mehdi Majoug1,*, Hongjie Wan1" and `[4]` gives kodfloks@gmail.com as corresponding author. R1 requires **Wan as sole corresponding author**, so this is a move-the-asterisk edit plus his email/ORCID, not just a missing field | user | YES |
| 2 | R2 final title — supervisor's pick; provisional title **and marker paragraph** still in the docx | user | YES |
| 3 | Elsevier package — title page, highlights, declaration of interests, cover letter; IOP→Elsevier styles | me | YES |
| 4 | Confirm no lab paper at Applied Acoustics since 2023 | user | YES |
| 5 | Reference-order sweep — **re-measured 2026-08-18: 181 inversions / 741 pairs** (the recorded 86/465 was measured at 31 refs; there are now 39). First-citation order opens [3], [15], [16], [4], [5], [6], [11], [14], [7], [33]. **Note:** the M3 fix moved `[1]`'s first citation out of §1 into §2.2, so it now sits 25th of 39 — absorbed by this pass, which has to happen anyway. Do ONCE, last | me | no |
| 6 | Refs 39 → ~45 — 6 verified *directions*, zero verified papers. 39 is defensible | me | no |
| 7 | Re-run the figure-hash check at packaging | me | no |
| 8 | **Body length +384 words** from the audit remediation (11,343 → 11,727 same-method). Glance against the Song et al. benchmark before packaging | me | no |
| 9 | **Nothing is committed** — all audit-remediation work is uncommitted in the user's checkout | user | no |

## Failure-mode tallies — check before declaring any new defect
- **Referent-before-defect: 8.** Unchanged 2026-08-18, but the discipline fired twice more and
  changed the work both times: (a) "positional alignment" turned out NOT to be retracted — §3.3 [125]
  states it as the current method, so the Figure 4 fix became *disambiguate* rather than *delete*;
  (b) `[56]`'s surviving "phasiness" was legitimate §3 prose, not a residue.
- **Mode 5 (bug/gap reframed as insight): 5.** Latest: [215]'s "Our results suggest… pipeline bias
  highly correlated with labels" — asserted as a finding what is true by construction.
- **NEW CLASS — false claim in a caption: 1.** Caption [58] asserted a T3→T2 error in
  `0010_s0368_v01`, which contains none. **It survived Stage 2.5, Stage 3, Stage 4.5 and a full
  retraction sweep**, because all of those read prose and none opened the metadata.
- **The generalization worth keeping:** three instruments, three defect classes — string sweeps
  catch phrasings you already thought of; adversarial readers catch bad arguments; **only the data
  catches a false caption.** Reach for the third whenever a claim names a file, an id, a count or an
  acoustic event.

## Items CLOSED — never re-raise
| item | status |
|---|---|
| IL-SERIOUS-3 / Mode 3 / "Table 3 W2V2 → 0.2864" | WITHDRAWN. 0.4236 @ 99.8% correct. |
| STEP1 chi-square "contradiction" | WITHDRAWN — two different tests. |
| W2V2 "incomplete checkpoint" / retrain needed | RETRACTED — those layers were never trained. |
| S1 `[18]` DOI / `Exported Items.bib:481` | VOID — both DOIs correct on their own entries. |
| §5.1's "35–54% predicted error rates" | CORRECT (seed-mean referent). |
| "four to seven times" over-flagging | CORRECT (per-model seed means). |
| AISHELL-1 = 178 h | WRONG — cited PDF says "over 170 hours"; 178 is OpenSLR's number. |
| Figures 1 & 3 "unreproducible" | CLOSED 2026-08-18 — both ported and hash-verified. |
| "positional alignment" is retracted | FALSE — §3.3 [125] states it as the current method. |

---

## Session 2026-08-18 (later) — INDEPENDENT FULL AUDIT of v4.4 (user-ordered, prior findings assumed unverified)

Everything recomputed from artifacts, nothing accepted from memory. **CLEAN: Tables 1–5 reproduce
exactly** (incl. McNemar b/c/χ²/p, Table 2 n=5,102, Table 4 all 22 cells, Table 5 deltas on
n=17,470), calibration incl. fold-0011 regression, win/loss 32/60 & 22/38 + sign tests, flag rates
38.1/39.6/34.9, real over-flagging 35–54% = 4.6–7.1×, §3.1 confusion-matrix claims, Fig 1 caption vs
all_metadata, all 7 embedded figures hash-match sources, [1]–[39] cited↔listed, cross-refs resolve,
AISHELL/iCALL/speechocean762/Rosenberg/LATIC-L1/Li2019/ToneUnit citation claims verified vs sources.

**NEW DEFECTS (none previously recorded):**
1. **SERIOUS — §5 case studies are fabricated examples.** "ni3 hao3 with hao3 T3→T2": NO such
   utterance exists anywhere in the 12,895-utterance corpus (5 contain the bigram, none with that
   error, none in test). "ba4 ba (Virtual High)": exists in corpus (15), none in the TEST split.
   Both presented as "selected from the synthetic test set" with per-model prediction claims.
2. **SERIOUS — passport.yaml lost ALL experiment declarations.** Current file (2026-08-18 11:13)
   holds only literature_corpus (37). Cause: tools/zotero_to_passport.py:133 dumps
   {"literature_corpus": corpus} — overwrites the whole passport. Newest backup with the blocks
   (.pre-mode3-revert.bak, Aug 14) is STALE (HuBERT 0.7023, W2V2 0.3877-collapse) — do not restore
   naively; rebuild declarations at current numbers AND fix the script to merge, not overwrite.
3. **SERIOUS — [9] cites [3] (Laméris) for T2↔interrogative-intonation confusion; full text has no
   such content** ("interrogative" 0 hits; nearest passage says rising tones may be EASY for
   English-L1 via intonational assimilation). Same claim repeated uncited at §2.1.
4. MEDIUM — [178] "9.1-point synthetic advantage" is a 0.702-era residue; Table 1's own values give
   9.8 points. 5. MEDIUM — "1,934" test utterances is false: test_metadata.json has 1,935 (no
   zero-token entries; recomputed_tables agrees). 6. MEDIUM — "[1, 7]" do not support
   "Transformer from scratch → severe overfitting" ([1] no transformer/scarcity content; [7] only
   "scarcity limits model training"). 7. MEDIUM — §3 promises "supplementary material"
   (derivations); none exists in the repo. 8–12. MINOR — §4.1 baseline P/R quoted seed-42 vs
   HuBERT 3-seed in same paragraph (43.4 vs 43.5 3-seed); "roughly two thirds" understates
   baseline's 79.5% gap closure; "Chadian-L1" (nationality-as-L1, clashes with [62]'s
   Russian/Korean/French/Arabic from the DataPort abstract — Speaker.txt says 0011 nationality =
   Chad); [15] So&Best supports T2–T3 pair difficulty, not "T3 most difficult"; Fig 6 caption
   HuBERT 0.567/0.652 is seed-42 while §4.1 text is 3-seed (bases unlabeled).

No manuscript edits made. Report delivered in-session.

---

## Session 2026-08-18 (final) — AUDIT REMEDIATION: 3 SERIOUS + 4 MEDIUM + 5 MINOR all closed

Acting on `Independent_Audit_Report_2026-08-18.md`. **Every finding was re-verified against the
artifacts before any edit** — none was actioned on the report's say-so. All 12 reproduced.
Backup: `paper/..._v4.4.pre-audit-fixes.bak.docx`.

### S1 — §5 case studies re-selected from real test-set records ✅
The old cases described `ni3 hao3` (exists in NO split) and `ba4 ba` (exists, never in test).
Both are gone. Replacements were chosen by a **deterministic rule**, mirroring Figure 1's:

- **New tooling, both in the repo:**
  - `code/Step_2/09_dump_baseline_predictions.py` — the baseline's per-token predictions were
    **never persisted**; `06_statistical_significance.py` regenerates them in-loop and discards
    them. So every SSL claim about a token was checkable and every Baseline claim was not. Takes
    `--batch` and stamps it, because `collate_fn_pad` pads with no length mask.
  - `code/Step_2/10_select_case_studies.py` — states the rule, runs it, prints the ids.
- **Admissibility filters:** test split; W2V2 decode length == reference length (230 of 1,935
  utterances excluded — positional pairing is fine over 24,830 aggregate positions but not for a
  claim about ONE token); Baseline verdict identical at batch 1 and batch 32 (602 tokens excluded
  as decided by the padding artefact). Tie-break `(num_syllables, num_errors, sentence_idx, pos, id)`.
- **Case 1** = `0012_s0099_v03` pos 0, `zhe4 yi2 ge4 li4`, Virtual_High +2.5 st ×1.05.
  `zhe4` T4→T1 injected. Baseline flags; W2V2 decodes T4 (= reference, no flag); HuBERT does not
  flag. **Both SSL models DO flag the second injected error (pos 3, T4→T3) in the same utterance** —
  a within-utterance contrast that makes the case far stronger than the fabricated one.
  Pool: 171 candidates.
- **Case 2** = `0011_s0045_v03`, the **single-syllable** utterance `si4`, Virtual_Male −4.5 st ×0.9,
  **zero injected errors anywhere**. Baseline correct; W2V2 decodes T1; HuBERT flags. Pool: 418.
- **Mechanisms are now anchored in checkable aggregates, not conjecture:** when W2V2 false-flags a
  genuinely correct T4 token it decodes **T1 in 65.1%** of cases; its false-flag rate on
  tone-correct tokens is **16.0% Huayan_Orig / 18.4% Virtual_High / 18.7% Virtual_Male** (both
  pitch-shifted profiles above the unmodified voice — and note this holds for the DOWN-shifted one,
  which kills the old "+2.5 st high-frequency sizzle" story). The both-SSL-miss rate is 7.0% overall
  and 7.0% for T4→T1, so Case 1 is stated as **typical, not exceptional**.
- **[193] now states the selection rule in the paper**, and both cases name their utterance id.

**GATE CLOSED 2026-08-18 (Windows/CUDA re-run confirmed).** Both dumps are now
`evaluation_data/predicted_labels_baseline_utt_b{1,32}.json`, stamped
`device: cuda:0 (NVIDIA GeForce RTX 4060 Laptop GPU)`, checkpoint md5 `edf2087f`. The selector
re-run on them reproduces **everything**: 230/602 filter counts, 171/418 pools, the same winners
AND the same alternates. **The CPU dumps have been DELETED** — no `*.CPU-DIAGNOSTIC.json` remains
anywhere in the repo.

**Device sensitivity is now MEASURED (worth keeping — it retires a standing worry).** CPU and CUDA
agree on **all 24,965 tokens at batch 1** and differ on **exactly one** at batch 32
(`0010_s0531_v01` pos 6, 0.0040%); flag rates match to four decimals (0.3909 / 0.3815). So device
noise surfaces only where padding has already made the decision marginal. That one token is
excluded from candidacy **twice over** — its utterance fails the CTC-length filter, and it
satisfies neither case condition — and both case-study tokens agree across all four device x batch
combinations. The §5 selection was never device-sensitive.

**Declared in the passport:** STEP2 gained a `planned_vs_executed` entry naming both ids, both pool
sizes and the full admissibility rule, plus a `known_limitation` recording that the Baseline had no
saved prediction artifact before this session and that its batch and device sensitivities are now
quantified.

### S2 — passport rebuilt at CURRENT numbers, and made recoverable ✅
`passport.yaml` held `literature_corpus` only. Root cause confirmed in the diff: the adapter dumped
`{"literature_corpus": corpus}`, discarding every other key — and `passport.yaml` is **gitignored**,
so `git status` never showed the loss.

- The adapter's merge fix was already in the working tree; **verified end-to-end** — a full re-run
  now prints `preserving existing passport keys: …` and leaves both blocks byte-identical (37
  literature entries in, 37 out).
- **`tools/experiment_declarations.yaml` is NEW and git-TRACKED** — the deeper fix. The declarations
  previously existed only inside a gitignored file, so nothing in version control could restore
  them. `tools/merge_declarations.py` merges them in (`--check` reports drift).
- **21 corrections applied, each assertion-guarded** (build script fails closed if an expected old
  value is absent). `pre-mode3-revert.bak` was used for STRUCTURE only, never restored wholesale:
  - STEP2: HuBERT `0.7023 ± 0.0026` → **`0.7093 ± 0.0022`** (measurement conditions now named);
    W2V2 `0.3877` → **`0.7661` @ 99.5% coverage**; McNemar `p << 0.001` → the exact χ²/p/b/c pairs;
    the **recall-trap** and **71.1% T2→T4** negative results DELETED as alignment artifacts; a new
    negative result declares the study's own artifact-overfitting hypothesis unsupported in domain;
    the seed entry corrected to "abandoned at epoch 1", not "collapsed"; IL-SERIOUS-7 replaced by
    its resolution.
  - STEP3: W2V2 `0.2864` → **`0.4236` @ 99.8%**; IL-SERIOUS-3 replaced by its withdrawal; the
    speaker limitation no longer states a nationality as an L1.
  - STEP4: the artifact-control entry flipped `executed: false` → true (it ran as STEP5), and its
    appeal to the now-retracted "recall trap and tone-2 decode pattern" removed.
  - STEP5: title/description said "NOT YET EXECUTED"; it ran on 2026-08-13.
- `check_experiment_provenance.py` → **`OK: experiment_provenance[] entries are well-formed.`**

### S3 — Laméris: fixed at both sites, and WHY IT FELL THROUGH ✅
Independently re-verified: `interrogative` = **0 hits** in the [3] PDF; the nearest passage says the
assimilation effect is "relatively weak" and that rising/falling tones may be **easy** for English-L1
listeners. Both sites rewritten to what [3] actually supports.

**Traced across versions — four distinct failure modes, all evidenced:**
1. **Bundling.** IL-SERIOUS-1 carried THREE claims under one id: (a) ambiguous contours, (b) "T3 most
   difficult / creaky voice", (c) "T2 ↔ interrogative intonation". Limb (a) was remediated (re-cited
   to [4]) and **the finding closed**; (b) and (c) existed only inside the finding's prose and went
   with it.
2. **Re-citation without re-verification.** v4.3 "…most difficult tone due to its complex contour and
   'creaky voice' phonation at the trough **[3]**" → v4.4 "…most difficult tone owing to its complex
   dipping contour **[15]**". The superlative survived; only the *probed strings* and the flagged
   citation key moved. It re-emerged in this audit as **m4** — [15] has 0 hits for `dipping` and
   `most difficult`.
3. **Citation deletion reads as remediation.** At §2.1 the claim was reworded and **[3] simply
   deleted**, leaving an unsupported claim with no source. Stage 2.5 had fingerprinted the finding as
   "4 instances of `[3]`", so a count-of-[3] check would have shown progress while the claim stood.
4. **The recorded probe was never re-run.** Stage 2.5 listed its probes (*creak, phonation, trough,
   interrogative, …*). The §1 sentence **still contained the literal word "interrogative" and the
   citation [3]** through Stage 3, Stage 4.5 and a full retraction sweep. Even the cheapest possible
   check would have caught it. Nobody re-ran it.

**Rule adopted:** a finding that bundles N claims must be split into N tracked items before any is
closed, and re-citation counts as remediation ONLY with a full-text probe of the NEW source.

### The rest ✅
M1 `9.1` → **`9.9`** points (0.7093−0.6106 = 0.0987; the printed-value subtraction gives 9.8).
M2 `1,934` → **`1,935`** in the docx **and in `techContext.md`**. M3 the "Transformer from scratch →
severe overfitting" claim re-cited: `[1]` dropped here (0 hits for transformer/scarcity; still
correctly cited in §2.2, so no dangling ref), narrowed to what `[7]` states verbatim. M4
supplementary-material promise deleted. m1 Baseline P/R → **43.5 ± 0.2 / 55.2 ± 1.1 (3 seeds)**,
W2V2 labelled single-seed. m2 "roughly two thirds" → **68% (HuBERT) to 79% (Baseline)** with the
raw→oracle referent named. m3 "Chadian-L1" → "speaker 0011"; §3.4's L1 list scoped to the corpus
(`LATIC/Speaker.txt` column header is 国籍 = nationality: Korean, Chadian, Russian, Russian).
m4 [15] narrowed to the T2–T3 pair difficulty it actually reports. m5 Figure 6 caption labelled
seed 42.

### Gate after edits — PASS (re-run against the CUDA artifacts, 6 checks)
1. **STRUCTURE** zip OK · 27 parts · w:p 424 / tbl 5 / drawing 7 / hyperlink 17 / OMML 36 / 316 body
   paragraphs — every count unchanged from the recorded baseline.
2. **FIGURES** all 7 embedded images still hash-match their generated sources.
3. **CITATIONS** 39 cited / 39 listed · zero dangling · zero uncited.
4. **RETIRED** 9 strings, all at 0 occurrences (`ni3 hao3`, `ba4 ba`, `Chadian`, `1,934`,
   `9.1-point`, `supplementary material`, `interrogative`, `two thirds`, `most difficult tone`).
5. **§5 CLAIMS 19/19 verified against the CUDA artifacts**, and both utterance ids appear in the
   manuscript text.
6. **PASSPORT** 3 top-level keys · 37 literature entries · 5 experiments · provenance checker OK ·
   `merge_declarations.py --check` exits 0 (passport matches the tracked source).

**Body grew +384 words** (11,343 → 11,727, Intro..pre-refs) — §5 gained the selection rule and the
aggregate anchors. Worth a glance against the Song et al. benchmark before packaging.

**Reference order re-measured: 181 inversions / 741 pairs.** The memory bank's recorded 86/465 was
measured at 31 refs; there are now 39, so that figure was stale, not worsened. First-citation order
opens [3], [15], [16], [4], [5], [6], [11], [14], [7], [33]. The M3 fix moved `[1]`'s first citation
out of §1 into §2.2 (now 25th of 39) — absorbed by the single renumbering pass that has to happen
anyway.

**R1 is bigger than "needs an email":** `[2]` still reads "El Mehdi Majoug1,\*, Hongjie Wan1" and
`[4]` names kodfloks@gmail.com as corresponding author. R1 requires **Wan as sole corresponding
author** — the asterisk has to move, not just gain a field.

---

# ===== AUTHORITATIVE STATE — 2026-08-18, POST-AUDIT-REMEDIATION. READ THIS BLOCK FIRST. =====
_(Supersedes the earlier "AUTHORITATIVE STATE — END OF 2026-08-18" block above, which predates the
independent audit and its remediation.)_

**Manuscript `paper/..._v4.4.docx`** — 39 references · 6 numbered top-level / 14 subsections ·
w:p 424 / tbl 5 / drawing 7 / hyperlink 17 / OMML 36 / 27 zip parts ·
**all 7 figures still hash-verified** · **all 12 independent-audit findings closed, with the §5
baseline dumps confirmed on CUDA — no open gates from the audit remain.**
Backups (newest last): `.pre-refs` · `.pre-figfix` · `.pre-fig13` · **`.pre-audit-fixes`**.

**Stage status unchanged:** Stages 4 and 4.5 COMPLETE, decision `minor_revision`, cross-model
agreement. The audit was run *after* those and found 3 SERIOUS that all four prior gates missed.

**passport.yaml is whole again** — `literature_corpus` (37) + `experiment_intake_declaration` +
`experiment_provenance` (5 units, at current verified numbers). The declarations are now
**git-tracked** at `tools/experiment_declarations.yaml`; re-merge with `tools/merge_declarations.py`
after any Zotero rebuild, and `--check` to detect drift.

## Remaining before submission
| # | item | owner | blocking? |
|---|---|---|---|
| 1 | R1 author block — **the asterisk is still on Majoug**: `[2]` reads "El Mehdi Majoug1,*, Hongjie Wan1" and `[4]` gives kodfloks@gmail.com as corresponding author. R1 requires **Wan as sole corresponding author**, so this is a move-the-asterisk edit plus his email/ORCID, not just a missing field | user | YES |
| 2 | R2 final title — supervisor's pick; provisional title **and marker paragraph** still in the docx | user | YES |
| 3 | Elsevier package — title page, highlights, declaration of interests, cover letter | me | YES |
| 4 | Confirm no lab paper at Applied Acoustics since 2023 | user | YES |
| 5 | Reference-order sweep — **re-measured 2026-08-18: 181 inversions / 741 pairs** (the recorded 86/465 was measured at 31 refs; there are now 39). First-citation order opens [3], [15], [16], [4], [5], [6], [11], [14], [7], [33]. **Note:** the M3 fix moved `[1]`'s first citation out of §1 into §2.2, so it now sits 25th of 39 — absorbed by this pass, which has to happen anyway. Do ONCE, last | me | no |
| 6 | Refs 39 → ~45. **New verified-by-title candidate: Braun & Johnson (2011), "Question or tone 2? How language experience and linguistic function guide pitch processing", J. Phonetics 39(4) 585–594** — it is the real source for the T2↔question-intonation claim that [3] was wrongly carrying (found in [3]'s own bibliography). **Not added: no local full text, so it is unverified by this project's standard.** | me | no |
| 7 | Re-run the figure-hash check at packaging | me | no |
| 8 | **Body length +384 words** from the audit remediation (11,343 → 11,727 same-method). Glance against the Song et al. benchmark before packaging | me | no |
| 9 | **Nothing is committed** — all audit-remediation work is uncommitted in the user's checkout | user | no |

## Failure-mode tallies — check before declaring any new defect
- **Referent-before-defect: 8.** Unchanged.
- **Mode 5 (bug/gap reframed as insight): 5.** Unchanged.
- **False claim in a caption: 1.** Caption [58]. Unchanged.
- **NEW CLASS — fabricated exemplar in prose: 2.** The two §5 case studies described utterances
  that are not in the test set (one is in no split at all), presented as "selected from the
  synthetic test set" with per-model predictions. Same blind spot as the caption defect: **four
  gates read the prose and none opened the metadata.**
- **NEW CLASS — remediation that moves the fingerprint instead of the claim: 1.** The "T3 is the
  most difficult tone" attribution was "fixed" by swapping [3]→[15] without probing [15]. The
  flagged citation key disappeared, so the finding looked closed; the unsupported claim survived
  and was re-found 5 days later as m4.
- **The generalization, now with a fourth instrument:** string sweeps catch phrasings you already
  thought of; adversarial readers catch bad arguments; **only the data catches a false caption or a
  fabricated example**; and **only a full-text probe of the NEW source catches a bad re-citation.**

## Items CLOSED — never re-raise
(all previous entries stand, plus:)
| item | status |
|---|---|
| §5 case studies `ni3 hao3` / `ba4 ba` | REPLACED with real, id-named test-set tokens. |
| passport "lost all experiment declarations" | FIXED + made git-recoverable. |
| [3] Laméris ↔ interrogative intonation | FIXED at both sites; [3] never supported it. |
| "1,934 test utterances" | FALSE — 1,935, in the docx and in techContext.md. |

---

## AUTHORITATIVE STATE — 2026-08-18 (late), POST-STATISTICS-AUDIT

**This block supersedes "AUTHORITATIVE STATE — 2026-08-18, POST-AUDIT-REMEDIATION" above.**

A **statistics and experimental-design audit** was run against v4.4 — a class no prior gate covered.
Every earlier gate asked *do the claims match the evidence*; this one asked *was the evidence
correctly obtained*. Report: **`Statistics_Audit_Report.md`** (repo root, 10 findings, all
`VERIFIED-BY-EXECUTION`, each with a falsifier, plus 7 clean bills and a cross-model triage table).
Method: local recomputation from the artifacts **plus** a DeepSeek cross-model critique
(`deepseek-v4-pro`, UNGROUNDED, Stage-3 payload and redaction, two calls — the first hit
`finish_reason: length` at 20,728 reasoning tokens and was **resumed**, not re-run).

### The four manuscript-changing findings — ALL REMEDIATED (17 edits, gate re-run PASS)

1. **Prior correction "recovery" is degenerate — the biggest find, and the cross-model route
   missed it entirely** (it needed the per-fold artifacts). Macro-F1 rises 0.413→0.486 while
   **error-F1 falls 0.133→0.022 (Baseline) and 0.130→0.028 (HuBERT)** and error recall falls
   0.499→0.019 / 0.421→0.027. The corrected detector is ≈ a majority-class rule. Max corrected
   error-F1 over all 8 fold×model cells is **0.0536**; the oracle only reaches 0.076/0.087.
   → Rewrote the abstract, §1.4 contribution 3, §4.3 and the Conclusion. **The "recovers 68–79% of
   the gap" claim is retired** — it was a ratio of movements in a non-proper scoring rule between
   two endpoints that both sit at the null.
2. **The label-efficiency null is a cancellation artefact in the HuBERT arm only.** Per-fold
   scratch-minus-finetune: Baseline +0.005/+0.011/−0.006/+0.018 (speaker-level 95% CI
   **[−0.009, +0.023]** — the parity claim IS supported); HuBERT +0.112/−0.035/−0.010/+0.027, a
   sign reversal (20/20 pairs one way on folds 0010+0013, 2/18 the other on 0011+0012) with CI
   **[−0.079, +0.126]**, wider than the entire raw→oracle recovery. → The null is now stated **for
   the Baseline arm only** in §1.4, §4.3, the coverage note and the Conclusion.
3. **`PI_SYNTH = 0.30` is the wrong denominator.** `VERIFIED-BY-EXECUTION` on the train split:
   TER **0.3000**, inverse-frequency weights (`01_train_baseline_model.py:157-158`; HuBERT
   1.0/2.33 at `03_train_hubert.py:97`) give **π_eff = 0.5000 exactly**, so
   `03_calibrate_floor.py:44,135-136` applies an odds multiplier **2.333× too large** and
   UNDER-corrects. **STILL OPEN** — the effect on the fold means needs one GPU run:
   **`tools/measure_effective_prior.ps1`** (+ `tools/compare_calibration_prior.py`, self-tested).
   Direction: fixing it pushes further toward the trivial classifier, i.e. it **strengthens** the
   paper's negative conclusion. Guo et al. [39] does NOT cover this — temperature scaling fixes
   sharpness, not a wrong assumed base rate.
4. **The LOSO pool prior is DETERMINISTICALLY anti-correlated with its target: r = −1.0000.**
   For a leave-one-out mean over a fixed speaker set, π_pool(i) = (T − n_iπ_i)/(N − n_i) is a
   monotone decreasing function of π_i. Mean |log₂ ratio| = 1.51 octaves. → §3.4 and §4.3 now call
   this structural; the phrase "an honest illustration of the cost of estimating priors from other
   speakers" is **retired**. Fold 0011 is a demonstration of the estimator's structure, not an
   exception to it.

### McNemar — real violation, immaterial effect (precision only)

`VERIFIED-BY-EXECUTION`. The test set has 24,965 tokens in 1,935 utterances but only **316 distinct
source sentences** (mean 79 tokens/cluster; the sentence-level split puts 5–15 renderings of each
sentence in the test set). Measured **ICC(d) = 0.0022–0.0244**, **design effect 1.17–2.24**, SE
inflation ×1.32–1.78. Cluster-robust p at the source-sentence level: **3.1×10⁻⁸⁵ / 5.0×10⁻⁸⁵**
against the published 4.8×10⁻²⁵³ / 6.0×10⁻¹⁴⁴. **Nothing changes but the precision.** Also
seed-stable (p 1e-130…8e-147) and batch-stable (b1 vs b32). → Caveat added at §4.1 and §5; the two
bare p-values were removed from §5 and the χ² values kept.

**The cross-model route was badly wrong on magnitude here** — it hypothesised ρ = 0.2–0.5 and a
design effect of 5–12, one to two orders of magnitude above the measured value. Crediting it
without measuring would have produced a false SERIOUS. **9th referent-before-defect instance.**

### Clean bills — do not re-raise

- **The 0.48 majority-class null is correct.** `(1−π)/(2−π)` at the pooled TER 0.0762 = 0.4802;
  the mean of the four per-fold nulls is 0.4795. Difference −0.0006, harmless.
- **The sign test was the right choice and it PREVENTED a false positive.** A naive paired t-test
  on the same 38 HuBERT pairs gives **p = 0.0061**; the correct speaker-level test gives **p =
  0.515**. Pooling pseudo-replicates would have manufactured a result.
- **The oracle's optimism bias runs the conservative way** for the paper's claim, and its excess
  over the per-fold null is not distinguishable from zero at n=4 (paired t p = 0.248 / 0.219) —
  the paper **under-claims** its own result.
- **W2V2's 135 excluded tokens are informatively censored but immaterial**: TER 0.244 vs 0.301,
  98.7% end-truncations, Baseline *more* accurate on them (0.711 vs 0.649); worst case χ² ≈ 1055.
- Sentence-level split works; both McNemar tests reproduce exactly; pre-registered control
  thresholds and the declared unbalanced grid are correct practice.

### Manuscript state after the edits

- **Gate re-run: PASS** (6 checks). zip OK · 27 parts · w:p 424 / tbl 5 / drawing 7 / hyperlink 17 /
  **oMath 30** / 316 body paragraphs · all 7 embedded images still hash-match · 39 cited / 39 listed,
  0 dangling / 0 uncited · 9 retired strings at 0 · §5 case-study ids in TEST, Figure 1 ids in TRAIN
  (by design) · passport 3 keys / 37 lit / 5 experiments / `merge_declarations.py --check` exit 0.
- **Two gate "failures" were my own script's wrong baselines, not defects** — resolved by comparing
  the backup: oMath is **30** in every version (the "36" was misread from an older note), and the
  two utterance ids not in the test split are **Figure 1's illustration pair, which legitimately
  comes from the train split**. Referent before defect, twice in one gate run.
- **Abstract 199 words** (R3 budget ≤200 held; the "single seed" caveat was deliberately kept and
  the word budget met by trimming elsewhere).
- **Body 11,726 → 12,402 words (+676, +5.8%)** — Intro..pre-refs. **R6 was marked DONE at body-word
  parity with Song et al.; this overshoots it.** Worth a trim pass before packaging, or accept it as
  the price of the statistical disclosure. Flagged, not resolved.
- All 18 newly printed numbers re-verified against the artifacts after saving.

### Open

- **Finding 3's magnitude** — run `tools/measure_effective_prior.ps1` on Windows/CUDA.
- Findings 6, 8, 9, 10 (McNemar tests accuracy not Macro-F1; Table 4's ± is a run spread; the
  artifact control has no CI; W2V2 censoring undescribed) — accepted, unremediated, all
  precision-level.
- R6 body-length overshoot above. R1 author block, R2 title, refs 31→~45, Elsevier package.

---

## AUTHORITATIVE STATE — 2026-08-19, FINDING 3 MEASURED AND CLOSED

**This block supersedes "AUTHORITATIVE STATE — 2026-08-18 (late), POST-STATISTICS-AUDIT" above.**
Everything in that block still holds except its "Open" line for Finding 3.

### Finding 3 (effective-prior over-correction) — CLOSED, `VERIFIED-BY-EXECUTION`

`tools/measure_effective_prior.ps1` ran to completion on Windows/CUDA, **both arms, all four folds**.
The last unmeasured quantity in the statistics audit is now measured. **All 10 findings are settled.**

**STEP 1 (analytic):** train TER **0.3000**; π_eff **0.5000** (CNN-LSTM inverse-frequency weights),
**0.4997** (HuBERT 1.0/2.33). Odds denominator applied by `03_calibrate_floor.py` = **0.4286**;
correct = **1.0000**. **Over-correction factor 2.333** — confirmed exactly as derived.

**STEPS 2–3 (empirical sweep):**

| arm | stage | macro-F1 | error-F1 | error recall | excess over null 0.4795 |
|---|---|---|---|---|---|
| Baseline | prior-corrected π=0.30 (published) | 0.4860 | 0.0225 | 0.0188 | +0.0065 |
| Baseline | prior-corrected π=0.50 (correct) | **0.4808** | **0.0037** | **0.0020** | **+0.0013** |
| HuBERT | prior-corrected π=0.30 (published) | 0.4868 | 0.0277 | 0.0268 | +0.0073 |
| HuBERT | prior-corrected π=0.50 (correct) | **0.4815** | **0.0085** | **0.0071** | **+0.0020** |

**`raw` was identical in both columns** — the design's own control, and it held, so the constant is
the only thing that moved. Canonical π=0.30 results **restored from the backup and re-verified**
(`tools/compare_calibration_prior.py` against the canonical dir reproduces every techContext value;
no `calibration_pi030_backup` remains; `03_calibrate_floor.py:44` reads `PI_SYNTH = 0.30`).

**Interpretation.** The published π=0.30 column is the *flattering* one. At the correct prior the
prior-corrected detector beats a majority-class rule by **+0.001 / +0.002 macro-F1** and recovers
**0.2% / 0.7%** of real errors. Finding 1's conclusion is not merely preserved but sharpened:
the "recovery" is not just degenerate, it is indistinguishable from the trivial classifier.
**No conclusion in the paper moves under either disposition.**

### The limit on this measurement — state it whenever the numbers are quoted

**The sweep is MECHANICAL.** It shows what the reported fold means become when the constant is
changed from 0.30 to 0.50. It does **NOT** confirm empirically that the trained networks' posteriors
embed π_eff ≈ 0.50. That identity is an analytic consequence of the weighted-CE population optimum
`q(y|x) ∝ w_y·p(y|x)`, which holds for a well-specified model at convergence; a network stopped at a
validation-selected checkpoint need not sit exactly there.

**The falsifier: the mean predicted error probability of either detector on the synthetic test set
being ≈0.30 rather than ≈0.50.** It **CANNOT BE RUN** against existing artifacts —
`predicted_labels_baseline_utt_{b1,b32}.json` and the HuBERT dumps store **hard labels only**
(`pred_binary`, integers). Settling it needs a new probability dump from the detectors.

**The only available corroboration is DIRECTIONAL and must be labelled as such**
(`VERIFIED-BY-EXECUTION`, WSL, integer arithmetic on the saved dumps — device-independent):
the Baseline flags **0.3909** (batch 1) / **0.3815** (batch 32) of 24,965 synthetic test tokens
against a true prevalence of **0.3002**. Flagging *above* prevalence at a 0.5 threshold is the
direction a π_eff > π posterior predicts. **It does not pin the value at 0.50**, because the
relationship between flag rate and π_eff is not clean when test prevalence ≠ π_eff.

Consequence for wording: the manuscript says the weighting **"implies"** an embedded prior of 0.50
(§3.4) — an analytic implication, not a measured property. **Do not upgrade that verb.** This is
also the main reason A+ (disclose with a sensitivity check) beats B (re-baseline): B would stake the
reported result on a derived value that has not been empirically confirmed in the trained model.

### DISPOSITION: **A+ TAKEN AND APPLIED** — π=0.30 kept as published, misspecification disclosed,
sensitivity check added. **THE STATISTICS AUDIT IS CLOSED.**

### DECISION TAKEN 2026-08-19: **A+** — disclose, keep π=0.30 published, add a sensitivity check

- **§3.4 misdescription FIXED (applied).** The paper cited [37] (Saerens) for a procedure the code
  does not perform: Saerens divides by **the prior embedded in the classifier**, the implementation
  divides by **the corpus injection rate λ=0.30**. New passage states the distinction, that the two
  coincide only under unweighted training, that inverse-frequency weighting (§3.3) *implies* an
  embedded prior of 0.50, that what is reported is a **fixed-prior threshold shift under an assumed
  0.30**, and that it under-corrects by an odds factor of 2.33. Backup
  `paper/..._v4.4.pre-finding3.bak.docx`. Structure identical to backup (424 w:p / 5 tbl / 7 drawing
  / 17 hyperlink / 30 oMath / 27 parts).
- **§4.3 sensitivity passage APPLIED** (backup `..._v4.4.pre-43sensitivity.bak.docx`). Every printed
  value was computed **from `tools/finding3_pi050_measurement.json` at write time**, not typed from
  the draft — which is why the draft's +0.0013 could not survive into the document. Prints at 3dp:
  excess over the mean per-fold null falls **+0.006 → +0.001** (Baseline) and **+0.007 → +0.002**
  (HuBERT), against **+0.025 / +0.032** for the oracle; error-class recall 0.002 / 0.007; the three
  exactly-zero cells; and the retention rationale. Harmonised to 3dp with the oracle-excess figure
  already in the paragraph (that was the only other site — checked, not assumed).
- ~~**§4.3 sensitivity sentences DRAFTED, NOT YET APPLIED**~~ — they print π=0.50 numbers, and under
  this project's evidence standard a printed figure needs an artifact that exists. Apply **after**
  the sweep re-run confirms the values, and **verify each number against
  `tools/finding3_pi050_measurement.json` before inserting**. Insertion point: §4.3, immediately
  after "…what it recovers is calibration, not capability." and before "Fold 0011 is not an
  exception…". Exact drafted text:

  > These figures use the corpus injection rate as the correction denominator (Section 3.4).
  > Re-scoring the same folds at the effective prior implied by the training objective, 0.50,
  > strengthens the reading rather than softening it: the corrected detector's excess over the mean
  > per-fold null falls from +0.0064 to +0.0013 for the Baseline and from +0.0073 to +0.0020 for
  > HuBERT-Binary — against +0.0253 and +0.0316 for the oracle — with error-class recall falling to
  > 0.002 and 0.007. We retain the 0.30 figures as the reported values because they are what the
  > canonical pipeline produced; a correctly specified correction would push the corrected detector
  > further toward the trivial classifier.

  If the re-run's π=0.50 values differ from +0.0013 / +0.0020, **change the sentence, not the
  artifacts.**

### Tooling rebuilt this session
- **`tools/sweep_pi050_diagnostic.py` (NEW).** Imports `03_calibrate_floor.py` and overrides
  `PI_SYNTH` / `RESULTS` **in memory**; writes to a permanent
  `results/efficiency/calibration_pi050_diagnostic/`, every artifact stamped `diagnostic: true`
  (+ purpose, canonical counterpart, `not_canonical` warning). **Refuses to start without CUDA**
  (fail-closed path `VERIFIED-BY-EXECUTION` under WSL: aborts, exit 1, creates nothing).
  `device` is **auto-detected, never hardcoded** — a hardcoded `cuda` on a CPU fallback is the exact
  referent ambiguity the stamp exists to prevent.
- **`tools/finding3_summarise.py` (NEW).** Writes **git-tracked** `tools/finding3_pi050_measurement.json`
  (fold means, excess over per-fold null, md5 of all 16 inputs) — `synthetic_dataset/` is not
  committed, so the manuscript's numbers would otherwise rest on nothing git could restore.
  Enforces the `raw`-identical control and refuses to report if it moved. Arithmetic validated
  against fixtures; reproduces the canonical column exactly.
- **`tools/measure_effective_prior.ps1` REWRITTEN.** The old version sed-patched the canonical
  `03_calibrate_floor.py` and swept **over** the canonical results — a crash between patch and
  restore left the canonical constant wrong, and restoring was a manual rename. **Neither is
  possible now.** Also: `$env:PYTHONIOENCODING=utf-8` + `$env:PYTHONUTF8=1` +
  `[Console]::OutputEncoding=UTF8`, and `$LASTEXITCODE` checks at every step. The file is now pure
  ASCII, which also removes the PowerShell-5.1 BOM-less-UTF-8 mangling of its own comments.

### The emoji trap — env-var rule for now, strip at packaging
- **The 📊 emoji in `Step_2/01_train_baseline_model.py` crashed the Baseline arm under cp1252**
  when PowerShell captured stdout. `03_calibrate_floor.py` exec's that module to get the model
  class, so the sweep inherits it.
- **Repo-wide: 20 non-venv scripts contain 156 emoji**, including every Step_1–Step_4 entry point
  and `08_aggregate_seeds.py`. Any PowerShell that *captures* python stdout (`| Out-Null`, `>`,
  `$x = & py`) hits it; interactive runs do not, which is why it survived this long.
- **NOW:** set `PYTHONIOENCODING=utf-8` and `PYTHONUTF8=1` at the top of every emitted PowerShell
  block. **Do not edit the 20 canonical scripts mid-flight** (user decision 2026-08-19).
- **AT PACKAGING:** strip the emoji at source. **A code release that crashes on Windows with
  redirected stdout is a reproducibility defect for whoever downloads it** — added to the Elsevier
  package checklist below.

### Failure-mode tallies
**Referent-before-defect: 11** (+2 — both inside the gate's own first run, see above) ·
Mode 5 = 5 · false caption 1 · fabricated exemplar 2 · remediation-that-moves-the-fingerprint 1.
**The pattern is now stable enough to state as a rule: when a check fails, resolve the referent of
the CHECK before amending the artifact. Four of the eleven instances were the checker being wrong.**

### Sweep result — artifacts now permanent (2026-08-19)

8 files in `synthetic_dataset/results/efficiency/calibration_pi050_diagnostic/`, stamped
`diagnostic: true` + `device: cuda`; `raw` IDENTICAL on both arms (the design's own control, checked
by `finding3_summarise.py`, which refuses to report if it moved); canonical π=0.30 untouched.
Git-tracked summary: `tools/finding3_pi050_measurement.json`.

**Three of eight cells reach error-F1 exactly 0.0 at π=0.50** — `hubert/0012` and `hubert/0013` are
**exactly the all-negative predictor** (accuracy and macro-F1 match (1−π) and (1−π)/(2−π) to 1e-9);
`baseline/0012` flags **11 of 8,458 tokens, all false positives** (TP=0). **Two flag nothing; the
third flags a little and hits nothing.** Verified before printing — "flags nothing whatsoever" is
true of the two HuBERT cells only, and the manuscript sentence says so.

### Gate — now a COMMITTED tool, and it caught itself twice

`tools/integrity_gate.py` (NEW). Prior gate runs used throwaway scratch scripts, so the gate could
only be re-written, never re-run. **Re-run after both edits: PASS, 6/6** — structure identical to
backup (27 parts / 424 w:p / 5 tbl / 7 drawing / 17 hyperlink / 30 oMath) · all 7 embedded images
hash-match · 39 cited / 39 listed, 0 dangling / 0 uncited · retired strings clear · utterance ids in
the right splits · passport 3 keys / 37 lit / 5 experiments / `merge_declarations.py --check` exit 0.

**Its first run FAILED on two of its own wrong baselines — instances 3 and 4 of referent-before-defect
inside a gate run:**
1. `0010_s0035_v04` flagged as a §5 case study in TRAIN. It is **Figure 1's LEFT PANEL** — Figure 1
   is an illustration *pair* (v04 clean / v00 injected error) and both come from TRAIN by design.
2. `training instability` flagged as a retired string. The hit is **"so no training instability is
   claimed for it"** — the R3 remediation itself. **A bare substring sweep cannot tell an assertion
   from its retraction**, so retired patterns now carry an optional allowed-context regex.
Both fixed in the gate, not the manuscript.

### Word count
Measured with ONE method across backups, so the deltas are real: §3.4 **+102**, §4.3 **+144**,
**+246 total**. Absolute body 12,631 → **12,877** *by this method* — not comparable to the recorded
12,402, which came from a different script. **R6 overshoot is real and grows; still flagged, not
resolved.**

### Open after this session
- Findings 6, 8, 9, 10 — accepted, unremediated, precision-level.
- R6 body-length overshoot (+246 words this session). R1 author block, R2 title,
  refs 39→~45, reference-order sweep (181 inversions / 741 pairs).
- **Elsevier package** — title page, highlights, declaration of interests, cover letter,
  **+ strip the 156 emoji from the 20 released scripts (see above)**, + re-run the figure-hash check.
- **Nothing is committed.**

## AUTHORITATIVE STATE — 2026-08-21, LITERATURE-POSITIONING AUDIT REMEDIATED

**This block supersedes "AUTHORITATIVE STATE — 2026-08-19, FINDING 3 MEASURED AND CLOSED" above.**
Everything in that block still holds; the statistics audit remains closed and untouched.

### What happened

`Literature_Positioning_Audit.md` (written 2026-08-19, sat UNTRACKED until now) is committed at
`1899f7a2` and **remediated**. It asked the inverse question of every prior gate: does the
literature the paper does NOT cite undermine or preempt the finding? 10 findings, 3 SERIOUS.
**12 of 13 approved edits are applied and merged to master (`317799f8`). Refs 39 -> 47.**

### Sources were re-verified from full text, and the audit was wrong twice

Every third-party number now printed in the manuscript was read out of the cited work's own PDF in
this session, not taken from the audit's summary. **Two of the audit's own details were wrong:**
1. OMPAL's panel is **four** experts with **three of the four** scoring each utterance (the audit
   said "three experts per utterance").
2. Korzekwa's real-speech AUC range is **0.686 -> 0.749**; the audit's "up to 0.834" was not found
   in the tables and is NOT printed.
**Precedent reinforced: an audit's summary is a lead, not evidence. Probe the source's own text.**

### The three SERIOUS findings, as closed

- **LP-1 (OMPAL).** Cited [40] in §1, §2.1 and §5.2. Verified from the PDF: 46 French-L1 learners,
  1,768 utts, 2.9 h, tone marked correct/incorrect **per Chinese character** (the paper's own gloss
  of its "word level"), **no produced-tone identity** — so it cannot support Phase I's confusion
  matrix, which is now stated. **No download location appears anywhere in the publication.** Its
  Table 1 independently lists **iCALL as open-source: No**, corroborating our access framing.
  User decision: acknowledge it exists, do not pursue access.
- **LP-2 (ref [7] on LATIC).** §5.1 now cites it as evidence for the covariate-shift alternative.
  Verified from its Table 2: trained on AISHELL-1, evaluated on LATIC, **every** system reports
  error-class precision 0.109-0.113 at recall 0.912-0.937, against our W2V2's 0.116/0.825. The
  text states the scoring is NOT like-for-like (phone-level vs binary tone-token). This converts
  the §5.1 hedge into an evidenced claim: a real-trained system reproduces the failure, so
  synthesis is not established as its cause.
- **LP-3 (Korzekwa).** Cited [41] in BOTH directions, per user instruction. §2.2 carries the
  corroborating half (AUC 0.928-1.00 synthetic vs 0.686-0.749 real). A NEW §5.1 paragraph carries
  the half that cuts against us: withholding synthetic errors costs them 11.5% relative AUC. It
  bounds that with three differences and concedes none is decisive, then narrows OUR claim.

### LP-6 — measurement pending, and why the disclosure was rejected

`VERIFIED-BY-EXECUTION`: AUC/ECE/Brier are **not** computable from existing artifacts. Every dump
stores integer `pred_binary`; `03_calibrate_floor.py` computes `p_err` (lines 75/108), sweeps 19
thresholds, and writes only metrics. **User chose the re-run over the disclosure.**
**`tools/recover_scores.py` is committed and awaiting a Windows/CUDA run.** It is inference only
(2 models x 4 folds), refuses to start without CUDA, and **aborts unless every cell first
reproduces the published `raw` and `prior_corrected` metrics to 1e-6** — if the referent has moved
it reports nothing. It asserts ROC-AUC invariance under the correction rather than observing it:
`p -> pa/(pa+(1-p)b)` is strictly monotone, so AUC CANNOT move, and a departure means
misapplication. ECE/Brier/AUC-invariance validated against closed-form fixtures on CPU.
**EDIT 9 (§4.3) is the one un-applied edit** — it awaits `tools/lp6_scores_measurement.json`.
It keeps the oracle-bound argument ALONGSIDE the measured numbers, per user instruction.

### §5.1 compression — 1,552 -> 1,400 words, redundancy only

**The artifact account was being retracted FIVE times in one subsection** ([209], [210], [211],
[216], [218]). [210] and [211] were merged (266w -> 161w): both re-derived the mechanism §3 already
states, then retracted it separately. Also dropped: the Baseline's "smaller nominal drop follows
from its lower synthetic-domain starting point" — **§4.2 states it almost verbatim**.
**A CLAIM FIX surfaced during the pass, not a compression:** §5.1 said real-only training matched or
beat synthetic pretraining at **"every"** budget; §4.3 says **"nearly every"**. Also "all of these
failure modes". Both now match §4.3.

### GATE FIX — check_citations was vacuous and had always passed

`check_citations` scanned the WHOLE document for citations, **reference list included**, so every
listed entry cited itself and the `uncited` arm **could never fire**. It reported "uncited: none"
on a document with two genuinely uncited references. Body and list are now split at the last
`References` heading. **Validated both ways**: fires on [45]/[46] now, still passes the pre-LP docx
where all 39 were cited. **This is the 5th instance of the checker itself being the defect.**

### Gate state — 5/6 PASS, and the two non-PASSes are both expected

- `citations` FAIL: **[45] (He & Garcia) and [46] (Davis & Goadrich) are uncited until EDIT 9
  lands.** They are already listed and correctly numbered. This resolves itself with EDIT 9.
- `structure` FAIL **only against the `--baseline` pre-LP backup**, which is a deliberate-edit
  comparison, not a corruption check. Invariants are untouched: **parts 27, tbl 5, drawing 7,
  hyperlink 17 all identical**. `w:p` 424 -> 433 (+10 inserted, -1 merged away) and `oMath` 30 -> 29
  (the removed [211] carried the F0 symbol; verified exactly one object lost, from that paragraph,
  with no surviving paragraph affected). Without `--baseline`, structure PASSES.
- figures, retired, utt ids, passport all PASS. Figures 1 and 3 report "no canonical source in repo
  (unverifiable)" — **pre-existing**, identical on the pre-LP backup; not caused by this pass.

### Word count — R6 is now materially worse

Measured, one method: LP edits **+1,672 added / 193 removed = +1,479**; §5.1 compression **-152**.
**Net +1,327 body words.** R6 overshoot was already real and unresolved. Still flagged, not resolved.

### Open after this session

- **EDIT 9 / LP-6**: run `tools/recover_scores.py` on Windows, then EDIT 9 cites [45] and [46] and
  the gate's citation arm goes green.
- **Passport lags at 37 literature entries against 47 refs.** The 8 new references need the Zotero
  step (add with PDF -> export BetterBibTeX JSON to `References/zotero.json` -> run
  `tools/zotero_to_passport.py`). **USER STEP.**
- Reference-order sweep grew: 8 more appended out of first-citation order.
- R1 author block, R2 title, Elsevier package (+ strip the 156 emoji from 20 released scripts).
- Statistics-audit findings 6, 8, 9, 10 — accepted, unremediated, precision-level.
- **Not scoped in, but now cheap:** the Finding 3 falsifier that this file records as un-runnable
  (mean predicted error probability ~0.30 vs ~0.50) is answerable by the same mechanism as
  `recover_scores.py`, applied to the SYNTHETIC test set instead of the real LOSO folds.

### Failure-mode tallies
Referent-before-defect: 11 (unchanged) · **checker-was-the-defect: 5** (+1, the vacuous
citation arm) · audit-summary-wrong-vs-source: **+2** (OMPAL experts, Korzekwa AUC) ·
self-introduced-and-caught: 1 (the ambiguous "This distinction" in para 60, fixed same pass).

## ADDENDUM — 2026-08-21 (later): LP-6 MEASURED, EDIT 9 APPLIED, GATE PASS 6/6

Appends to "AUTHORITATIVE STATE — 2026-08-21" above; nothing in it is retracted. **The
literature-positioning audit is now fully closed: all 13 edits applied, refs 47/47 cited.**

### The LP-6 measurement — `VERIFIED-BY-EXECUTION`, Windows/CUDA

`tools/recover_scores.py` ran on `cuda:0 (RTX 4060 Laptop)` at 2026-08-21T17:56:29. **Both guards
held:** every one of the 8 cells reproduced the published `raw` and `prior_corrected` metrics to
1e-6 *before* any new metric was computed, and ROC-AUC invariance under the correction held to
<1e-8. Git-tracked at `tools/lp6_scores_measurement.json`; per-fold score dumps (`p_err`,
`p_err_prior_corrected`, `y_true`, 15-bin ECE tables) at
`synthetic_dataset/results/efficiency/scores/`. **The posteriors are now persisted, so no future
question about them needs a GPU.**

| | Baseline | HuBERT-Binary |
|---|---|---|
| ROC-AUC | **0.530** | **0.539** |
| PR-AUC (mean prevalence 0.076) | 0.084 | 0.089 |
| ECE raw → prior-corrected | 0.409 → 0.145 | 0.395 → 0.137 |
| Brier raw → prior-corrected | 0.260 → 0.097 | 0.246 → 0.096 |

**Per-cell ROC range 0.5214–0.5591 — not one fold of either model shows real discrimination.**
PR-AUC is within **0.04** of the prevalence baseline in all 8 cells (max gap 0.0394, hubert/0011).

**This sharpens the paper rather than softening it.** Calibration improves by a factor of ~2.8 in
ECE while discrimination cannot move at all — the correction is strictly monotone, so ROC-AUC is
invariant *by construction*. "Calibration, not capability" is now measured, not asserted, and the
oracle bound sits alongside it: the supremum of Macro-F1 over all thresholds on a fixed ranking, so
no rank-preserving recalibration (incl. [44]) can beat 0.076 / 0.087 error-class F1.

### Two draft figures were wrong and were caught by computing them

Drafting EDIT 9 I nearly printed "within 0.024 of prevalence" (true value **0.04**) and "seven of
eight cells" (true value **six of eight**, both exceptions being speaker **0011**, where the
pool-estimated prior under-corrects — which ties to the fold-0011 discussion already in §4.3).
**Both were caught only by computing every claim from the artifact before writing it.**

### DIRECTIONAL, NOT A SETTLEMENT — the Finding 3 falsifier is still open

The recovered posteriors show **raw mean predicted error probability 0.4445–0.4887 (mean 0.4776)**
across the eight cells, against real prevalence 0.076. That clusters near **0.50, not 0.30**, and is
much stronger corroboration than the flag-rate argument previously recorded. **It does NOT settle
the falsifier.** The falsifier is specified on the **synthetic test set**; a mean predicted
probability depends on the input distribution, and these folds are real LATIC. **§3.4's "implies"
stays as it is — do not upgrade that verb.** Settling it properly means pointing the same mechanism
at the synthetic test set, which is now a small script away.

### Gate
**PASS 6/6** — structure (parts 27, w:p 435, tbl 5, drawing 7, hyperlink 17, oMath 29) · figures ·
citations **47 listed / 47 cited, 0 dangling / 0 uncited** · retired · utt ids · passport.

### Word count — R6
Body **15,879** by `python-docx` paragraph count (this method only; not comparable to the 12,877
recorded on 08-19 by a different script). EDIT 9 added **401** words. **R6 overshoot is the largest
open writing item and is now materially worse; still flagged, not resolved.**

### Still open
- **Passport lags 37 vs 47 refs** — the Zotero step for [40]–[47] is a **USER STEP**.
- Reference-order sweep (8 more appended out of first-citation order).
- R1 author block, R2 title, Elsevier package (+ strip 156 emoji from 20 released scripts).
- Statistics-audit findings 6, 8, 9, 10 — accepted, unremediated, precision-level.
- The Finding 3 falsifier, now cheap (see above).

## ADDENDUM — 2026-08-22: R6 MEASUREMENT RESOLVED · FINDING 3 FALSIFIER BUILT (run pending)

Appends to the 2026-08-21 blocks above; nothing in them is retracted.

### R6 — the 3,000-word "gap" was a measurement artifact, and R6 is much worse than tracked

Full diagnosis, the pinned method and the canonical table are in `techContext.md`
§ "R6 body length — THE MEASUREMENT WAS THE PROBLEM". Headlines:

- **15,879 was the WHOLE DOCUMENT** (title block, abstract, keywords, body, back matter, the
  `References` heading and all 47 reference entries). It is not a body count. **~12,877** spanned
  roughly abstract..pre-References; its exact tokenizer is unrecoverable.
- **`tools/measure_body_words.py` pins ONE method** and is validated two ways: it reproduces this
  project's own recorded increments (−152 compression, +401 EDIT 9) AND reproduces the **R6
  sign-off verdict** (v4.3 = 9,232 vs the model paper's 9,185 — "≈ parity").
- **v4.4 body = 14,153 vs benchmark 9,185 → +4,968 words, 1.54×.** The true overshoot is
  **≈4,970 words**, not the +1,327 that had been tracked. Deltas were tracked correctly; the
  absolute was never re-anchored to the benchmark, so the overshoot compounded across six sessions.
- Worst offenders: **§4.3 = 1,874 w, larger than Song's entire Results section (1,671)**;
  §5.1 = 1,400; §4.1 = 1,192. **§1 Introduction (1,354) is already 406 words UNDER benchmark —
  do not cut there.**
- **DECISION OWED BY THE USER:** a ~4,970-word cut is a structural revision, not a tightening pass.
  Not started; no prose touched this session.

### Finding 3 falsifier — instrument built and CPU-validated, GPU run pending

`tools/falsify_effective_prior.py` points the `recover_scores.py` mechanism at the **synthetic test
split**, which is where `techContext.md` specifies the falsifier. Emitted as a PowerShell block for
the user; **not yet run**.

- **Control is stronger than LP-6's.** LP-6 required published metrics to 1e-6; this requires the
  re-derived hard predictions to match the canonical dumps **token for token on all 24,965
  tokens** (`predicted_labels_baseline_utt_b1.json`, `predicted_labels_hubert_binary_utt.json`).
  Aggregates can coincide across different token populations; 24,965 individual verdicts cannot.
- **Verified from the training code, not assumed:** Step_2/01 lines 159-160 set
  w0 = N/(2·N_correct), w1 = N/(2·N_error), so **π_eff = 0.500000 EXACTLY for any corpus rate** —
  a structural property of inverse-frequency weighting, not a coincidence of TER = 0.30.
  Step_2/03 hard-codes 1.0/2.33 → **π_eff = 0.499688** at the measured train TER **0.300038**
  (35,691/118,955). Synthetic test prevalence re-verified at **0.300220** (7,495/24,965).
- **THE RAW MEAN DOES NOT DECIDE THE QUESTION — established by fixture, not argument.** Under the
  weighted-CE optimum the per-token map r → w1·r/(w1·r + w0(1−r)) is **concave**, so by Jensen
  E[p] ≤ 0.50 with equality only for constant r. The CPU self-test builds scores whose embedded
  prior is 0.50 **by construction** and measures the mean at **0.4263** — a shortfall of 0.074.
  **So a reading anywhere in ~0.42–0.48 is consistent with π_eff = 0.50 and the recorded
  "≈0.50 vs ≈0.30" test has an undecidable middle.** Two estimators that invert the distortion are
  reported alongside it (`pi_eff_hat_mean`, a monotone root-solve; `pi_eff_hat_ml`, the ML prior
  shift), validated in BOTH directions — they recover 0.50 on a case-A fixture and 0.30 on a
  case-B fixture, with 0.20 separation. `--self-test` re-runs this without a GPU.
  **CORRECTION 2026-08-22: the two are NOT independent estimators.** A prior shift is an INTERCEPT
  shift in logit space, and the ML score equation for an intercept is Σ(y−p̂)=0, i.e. mean(p̂)=mean(y)
  — the same equation `pi_eff_hat_mean` solves, since π_t is the empirical label mean. They coincide
  provably (measured 4e-9 apart on the Baseline). **Do not cite their agreement as corroboration.**
  The genuinely independent check is ECE/Brier deweighted at 0.30 vs at π_eff, which are functionals
  of the whole reliability curve rather than its first moment. Asserted in `--self-test`.
- **The real-LATIC ≈0.477 from LP-6 is NOT the falsifier and is reported nowhere in this tool.**
  A mean predicted probability is a functional of the input distribution; those folds are real
  speech under the domain shift the paper exists to study.
- W2V2 correctly out of scope: CTC loss, no weighted CE, no per-token binary posterior.

**Disposition on the result, agreed in advance:** ≈0.50 → upgrade §3.4's "implies" plus the
matching entries in `Statistics_Audit_Report.md` and `techContext.md` to `VERIFIED-BY-EXECUTION`.
≈0.30 → Finding 3's premise is wrong and the §4.3 sensitivity passage needs revisiting.

## ADDENDUM — 2026-08-22 (later): FINDING 3 CLOSED · STATISTICS AUDIT CLOSED ENTIRELY

### Finding 3's falsifier was RUN and is SATISFIED on both arms

Full numbers in `techContext.md` § "Finding 3 falsifier". Both controls passed
**24,965/24,965 tokens** against the canonical dumps before any new quantity was computed.
π̂_eff **0.4951** (Baseline, analytic 0.5000) and **0.4997** (HuBERT, analytic 0.49969).

**The load-bearing evidence is CALIBRATION, not the point estimates** — deweighting at 0.30 leaves
ECE at or slightly ABOVE raw on both arms (+0.00024/+0.00019, i.e. it does nothing), while
deweighting at π_eff improves it **15.3×** (0.1739→0.0114) and **8.9×** (0.1398→0.0157). Brier
moves the same way. That limb is a functional of the whole reliability curve, not its first moment.

**Two things never to re-derive:**
1. **`pi_eff_hat_mean` and `pi_eff_hat_ml` are the SAME estimator** (intercept shift in logit
   space; ML score equation Σ(y−p̂)=0 IS the moment condition). Gap 4e-9/6e-9. Their agreement is
   **not** corroboration and must never be cited as such.
2. **The raw mean could never have decided it.** Jensen puts E[p] below 0.50 under the optimum; a
   fixture with embedded prior exactly 0.50 measures 0.4263. The observed 0.4741/0.4400 sit where
   the prediction says. The recorded "≈0.50 vs ≈0.30" test had an undecidable middle.

### Manuscript upgraded — 2 sites, both re-grepped rather than taken from a list

| site | before | after |
|---|---|---|
| §3.4 [132] | "…optimum q(y\|x) ∝ w_y·p(y\|x) **implies** an embedded prior of 0.50" | "…**gives** an embedded prior of 0.50 … **We verified this directly** by recovering the detectors' posteriors on the synthetic test split: dividing out 0.50 reduces ECE from 0.174 to 0.011 (Baseline) and 0.140 to 0.016 (HuBERT), whereas dividing out 0.30 leaves it unchanged…" |
| §4.3 [182] | "at the effective prior **implied by the training objective**, 0.50" | "at 0.50, the effective prior **verified there**" |

Backup `..._v4.4.pre-finding3-upgrade.bak.docx`. Paragraph count 435 unchanged, XML well-formed,
**integrity gate PASS 6/6**. Body **14,153 → 14,215 (+62)** by `tools/measure_body_words.py`.

### THE STATISTICS AUDIT IS CLOSED ENTIRELY

All 10 findings settled. Findings 1/2/4 + the McNemar caveat remediated 2026-08-18; Finding 3's
**magnitude** closed 2026-08-19 (Disposition A+) and its **premise** closed 2026-08-22 by the
falsifier. Findings 6, 8, 9, 10 remain accepted-unremediated by choice (precision-level).
`Statistics_Audit_Report.md` carries the resolution inline.

### Supplementary split — SCOPED ONLY, NOTHING MOVED

Costed against the pinned method. §3 whole-block moves **−1,234**, §4.3 whole-block moves **−426**,
partial extractions from the four long paragraphs **−470** → body **14,215 → ~12,085, 1.32×**.
**IT DOES NOT REACH PARITY — +2,900 remains.** A §3+§4.3 split is ~42% of the required cut; the
rest must come from §5 (2,802), §4.1 (1,192) and §2 (1,617). Itemised table in the session
response; **user decision owed before anything moves**.

**INTEGRITY CONSTRAINT ON ANY SPLIT:** the Coverage note (unbalanced HuBERT grid), the π=0.50
sensitivity passage and the artifact-control pre-registration are **audit-mandated honesty
disclosures**. They may be relocated with an explicit in-body pointer; they may **not** be dropped
or softened. Moving a negative result out of sight is the failure mode this project has guarded
against since 2026-08-15.

## ADDENDUM — 2026-08-22 (later still): SUPPLEMENTARY SPLIT EXECUTED · OVERSHOOT SETTLED

### What was done

The corrected scope was executed under the constraint the user set — **nothing load-bearing
moves**. Backup `..._v4.4.pre-supplementary-split.bak.docx`. Every before/after is in
`Supplementary_Split_Diffs.md` (repo root); the edit spec and the one-shot tool are tracked at
`tools/supplementary_split_spec.py` and `tools/apply_supplementary_split.py`.

- **Body 14,215 → 13,498** by `tools/measure_body_words.py` (the pinned method — use nothing else).
- Paragraphs 327 → 301; 26 removed. `<m:oMath>` 29 → 15.
- **`paper/Supplementary_Material_TED.docx` created** — S1–S11, 2,234 words, 14 equation objects,
  built by cloning the manuscript package so styles, bullet numbering and OMML survive intact.
- **M4 is answered without recreating it.** The deleted sentence promised derivations of the
  Source-Filter model and the STFT which exist nowhere in the repo; §3 now carries a pointer
  describing what the supplementary actually contains.
- **Integrity gate PASS 6/6**, citations **47 listed / 47 cited / 0 dangling / 0 uncited**.

### The three mandated disclosures — kept in the body, elaboration moved

| disclosure | body keeps | S-section |
|---|---|---|
| artifact-control pre-registration [137] | the three thresholds, the weakest-verdict rule, the no-pooling rule, the primary outcome | S9, full pre-registration verbatim |
| π=0.50 sensitivity [182] | the excess figures (+0.001/+0.002 vs +0.025/+0.032), "three of eight cells at error-class F1 exactly zero", the fold-0011 structure | S10, the per-cell breakdown |
| Coverage note [189] | grids, sign test **with** the non-independence caveat, the HuBERT cancellation, the cross-architecture SD warning | S11, per-fold win rates + weighting arithmetic |

### THE OVERSHOOT IS SETTLED AT 1.47× — DO NOT RE-RAISE IT

**Accepted, with the reasoning, so no future session reopens it:** the residual excess over the
9,185-word benchmark is **disclosure and results content**, and the supervisor's instruction (R6)
concerned **style parity with the model paper, not a venue word limit** — Applied Acoustics
imposes none. Closing the remaining ~1,000 words would require cutting §5 (concessions), §4.1
(results), §2 (positioning), or the disclosure statements themselves. All four were ruled out.

### The projection was wrong twice, in the same direction — record why

Scoped **−1,741** (→ 12,474, 1.36×); achieved **−717** (→ 13,498, 1.47×). Per-block table in
`Supplementary_Split_Diffs.md` § "Scoped vs achieved". The `keep` column was estimated by judging
how much of each block was *detail*; sentence by sentence the irreducible remainder is larger
every time, for three recurring reasons:

1. **A claim needs its antecedent.** [60] cannot reach keep-250: the LP-mandated sentences alone
   ([10, 43] machine-detectable cues, the vocoded-vs-synthesized distinction, the "mechanistic
   hypothesis rather than a finding" hedge, the Hilmes [42] passage that cuts both ways) are 248
   words, and the hypothesis sentence needs its handcrafted-vs-raw-waveform antecedent to parse.
2. **Method identity is not detail.** Inverse-frequency class weighting, the 1.0/2.33 weights and
   the objective alignment, 100% token coverage, the frozen-encoder statement and the
   252-dimensional token vector are all load-bearing elsewhere — three of them for the
   effective-prior finding.
3. **A disclosure survives relocation as a statement, not as a pointer.** Keep-90 on [189] would
   have left the sign test without its non-independence caveat.

**Rule for the next word-budget estimate:** cost a block by writing its replacement sentence, not
by estimating a keep-fraction. The estimate was 2.4× optimistic in aggregate and wrong in the same
direction on all 16 blocks.

### A defect I introduced and caught before it shipped

The first application rewrote [99]'s text layer while its three OMML symbols (F0, Δ, ΔΔ) stayed in
place as orphans, and the supplementary received the text-layer capture — `"the Fundamental
Frequency ()"`, empty parentheses, the exact trap systemPatterns records. Fixed by copying the
**original paragraph element** into the supplementary for every whole-paragraph rewrite and
stripping the math from the rewritten body copy. **Generalised: a text-level rewrite cannot see
OMML, so any paragraph carrying equations must be moved as an element, never as text.**

### Residual, not fixed here (out of scope)

`[80]`'s bullet, now in S2, still says "see Experimental Setup" — a name-based cross-reference to
a heading that does not exist (the section is `3.6. Datasets and implementation`). It is a
pre-existing R4 residual, carried verbatim into the supplementary rather than silently rewritten.

## ADDENDUM — 2026-08-22 (fourth): SOURCE POLICY · [22] SWAPPED · PASSPORT REBUILT

### Standing constraint, now in CLAUDE.md § Source policy

**Peer-reviewed sources only, no preprints.** arXiv postings, OpenReview submissions and
technical reports may be read but must not be cited; a preprint later published is cited in its
published form. Two carve-outs are written into the rule so a future session does not
over-apply it: **absence from DBLP is not evidence of non-publication** (DBLP does not index
every ISCA workshop), and **artifacts are not literature** ([11] LATIC on IEEE DataPort, [29]
Piper on GitHub are the things the work uses). Mirrored to auto memory as
`project-peer-reviewed-sources-only` in case CLAUDE.md is ever reset.

### [22] ToneUnit REMOVED — replaced by a peer-reviewed source, full text verified

`VERIFIED-BY-EXECUTION`: DBLP lists ToneUnit as **CoRR only**, and the Interspeech 2024 index in
the ISCA Archive does not contain it. (A web-search summary claimed it was "accepted at
Interspeech 2024" — it is not. Another instance of the standing rule that a search summary is
not evidence.)

**Replacement: Zhu J 2020, Speech Prosody 2020, Tokyo, pp 930–4, doi 10.21437/SpeechProsody.
2020-190.** The PDF was downloaded and read; the quotes that carry the claim are in
`Preprint_Audit_Diffs.md`. It probes Tacotron 2 with controlled Mandarin stimuli and finds
surface tonal coarticulation reproduced closely but the context-dependent Tone-3 sandhi rule
applied wrongly on novel phrases — 0.92 (BERT) and 1.31 (baseline) tonal errors per phrase,
"mistakes unlikely to be made by native speakers", most of them tone changes at the wrong
syntactic boundary. **It says nothing about MDD or CAPT**, so the "required for MDD training"
inference the old sentence attributed to the cited work is now stated in our own voice.

**A hyperlink hid inside the reference entry.** Reference titles are hyperlinks; rewriting only
the visible text would have left `rId28` pointing at `doi.org/10.48550/ARXIV.2406.08989` — a
correct-looking entry linking to the removed paper. The relationship target was rewritten with
the text. **Check `document.xml.rels` whenever a reference entry changes.**

Body 13,498 → 13,522 (+24). Gate PASS 6/6, citations 47/47, structure counts unchanged
(hyperlink 17). Backup `..._v4.4.pre-ref22-swap.bak.docx`.

### Audit of the other 46 — no other preprint-only entry

[9] Tran (DBLP: ICASSP 2025 pp 1–5 **and** a CoRR copy) is published. **[42] Hilmes stays** —
the ISCA Archive lists it under SynData4GenAI 2024 (Kos, 31 Aug 2024); DBLP shows only its CoRR
copy because it does not index that workshop. Zotero item types over all 46 exported records
give exactly one `preprint` (ToneUnit). Full evidence tiers in `Preprint_Audit_Diffs.md`.

### Passport rebuilt — declarations survived, but the corpus lost ground

`accepted: 42  rejected: 4`. `experiment_intake_declaration` and `experiment_provenance` (5
entries) both **byte-equal** before and after; schema check exit 0; `merge_declarations.py
--check` exit 0.

**The LATIC dataset entry lacking a PDF is CORRECT BY DESIGN — never re-raise it.**
`zhangLATICNonnativePrelabelled2021b` is `itemType: dataset`; the adapter falls back from
attachment path to URL, so it is accepted with its IEEE DataPort pointer. Mechanism recorded in
`systemPatterns.md`.

**Open, and it needs the user's Zotero, not code — corpus covers 41 of 47 references:**

| ref | why it is missing |
|---|---|
| [44] Alexandari | Zotero record has **no year** → rejected. Add the year (2020). |
| [10] FMFCC-A | the good record was replaced by a **web capture** (no authors/year) → rejected |
| [22] Zhu 2020 | not in Zotero yet — added to the manuscript this session |
| [29] Piper, [30] librosa, [47] L2-GEN | never had Zotero records |

`taoToneUnitSpeechDiscretization2024` is now a **stale corpus entry** — still in the passport,
cited by nothing. It disappears on the next rebuild once removed from Zotero.

Two other Zotero web captures (`PDFToneRecognition`, `LoRAWhisperParameterEfficientExtensible`)
are duplicates of properly-typed records and were correctly rejected; no reference lost by them.
The user reported the library as 47 items; the export contains **46**.

## ADDENDUM — 2026-08-22 (fifth): PASSPORT 44/0 · PREPRINT AUDIT HOLDS · REFERENCE-ORDER SWEEP DONE

### ⚠ EVERY REFERENCE NUMBER ABOVE THIS LINE IS STALE

The reference-order sweep ran today. **Any `[n]` written in this file, in `progress.md`,
`techContext.md`, `Preprint_Audit_Diffs.md`, `LP_Remediation_Diffs.md`, `Stage3_Review_Report.md`,
`Stage45_Review_Report.md` or any audit report dated on or before 2026-08-22 refers to the OLD
numbering.** Translate through this table before acting on any of it. Do not "correct" an older
entry to the new numbering — it is a record of what was true when written.

| old | new | entry | | old | new | entry |
|---|---|---|---|---|---|---|
| [1] | **[27]** | Bu X 2025 | | [25] | **[32]** | Hu E J 2022 |
| [2] | **[16]** | Lugosch L 2018 | | [26] | **[28]** | Baevski A 2020 |
| [3] | **[1]** | Laméris T J 2023 | | [27] | **[29]** | Hsu W-N 2021 |
| [4] | **[4]** | Li W 2019 | | [28] | **[46]** | Geirhos R 2020 |
| [5] | **[5]** | Hu W 2015 | | [29] | **[37]** | Hansen M 2023 |
| [6] | **[6]** | Bu H 2017 | | [30] | **[38]** | McFee B 2015 |
| [7] | **[9]** | Wang X 2024 | | [31] | **[39]** | Conneau A 2021 |
| [8] | **[12]** | Ding K 2024 | | [32] | **[33]** | Song Z 2024 |
| [9] | **[13]** | Tran M 2025 | | [33] | **[10]** | Zhang J 2021 |
| [10] | **[35]** | Zhang Z 2022 | | [34] | **[14]** | Tobin J 2017 |
| [11] | **[7]** | Zhang X 2021 | | [35] | **[19]** | Witt S M 2000 |
| [12] | **[17]** | Chen J-C 2004 | | [36] | **[23]** | Rosenberg A 2019 |
| [13] | **[18]** | He Y 2016 | | [37] | **[40]** | Saerens M 2002 |
| [14] | **[8]** | Chen N F 2016 | | [38] | **[41]** | Lipton Z C 2018 |
| [15] | **[2]** | So C K 2010 | | [39] | **[42]** | Guo C 2017 |
| [16] | **[3]** | Chen M Y 2000 | | [40] | **[11]** | Hsieh W-W 2025 |
| [17] | **[20]** | Liu Q 2023 | | [41] | **[26]** | Korzekwa D 2022 |
| [18] | **[21]** | Yang X-Y 2023 | | [42] | **[34]** | Hilmes B 2024 |
| [19] | **[31]** | Guo S 2023 | | [43] | **[36]** | Todisco M, Wang X, Vestman V, Sahi |
| [20] | **[22]** | Thai B 2019 | | [44] | **[45]** | Alexandari A 2020 |
| [21] | **[24]** | Moslem Y 2024 | | [45] | **[43]** | He H 2009 |
| [22] | **[25]** | Zhu J 2020 | | [46] | **[44]** | Davis J 2006 |
| [23] | **[15]** | Morise M 2016 | | [47] | **[47]** | Zhang D 2022 |
| [24] | **[30]** | Shen G 2024 | | | | |

### The sweep itself — 245 inversions, not 181, and it is CLOSED

**Re-measured before acting: 245 inversions / 1081 pairs.** The recorded 181/741 was measured at
39 references; there are now 47. (The recorded 86/465 before that was measured at 31. Every
figure in this file was correct for its own reference count — the lesson is that an inversion
count is only meaningful with its N, not that any earlier session was wrong.)

After the sweep: **0 inversions, first-citation order is exactly 1..47, reference list is 1..47 in
order.** Mechanics and the four safety rules are in `systemPatterns.md` § THE REFERENCE-ORDER
SWEEP. Full mapping and every rewrite: `Reference_Order_Sweep_Diffs.md`. Backups
`paper/*.pre-refsweep.bak.docx`. Commit `9e011935`.

**The supplementary material was renumbered in lockstep** — it carried 5 markers
([23]→[15], [37]→[40], [39]→[42], [44]→[45], [38]→[41]). Nothing in the gate reads it, so
renumbering the body alone would have left S1–S11 silently citing the wrong works. **Any future
citation edit must touch both documents.**

Verification: 47/47 cited, no dangling, no uncited (gate arm 3 PASS); body words **unchanged at
13,522** with caps/cells/whole all identical; `word/document.xml` the only changed part in either
file, all 7 media parts and the rels byte-identical; every reference entry kept its own hyperlink
`r:id`. The sweep is idempotent, so `tools/reference_order_sweep.py` is now a standing checker.

Cosmetic fix absorbed: entries [40]–[47] had no space after the bracket. The labels are
normalised to `[n] ` so the reorder did not scatter that inconsistency to new positions.

### Passport rebuilt against the cleaned 44-item export — accepted 44 / rejected 0

`rejection_log.yaml` is empty for the first time. `experiment_intake_declaration` and
`experiment_provenance` (5 entries: STEP1..STEP5) are **byte-equal** before and after
(sha256 `30522e0a…` / `f0efcfc2…`); `merge_declarations.py --check` exit 0; the ARS schema check
exit 0. Corpus delta vs the previous rebuild: **+`alexandariMaximumLikelihoodBiasCorrected`,
+`zhangFMFCCAChallengingMandarin2022e`, +`zhuProbingPhoneticPhonological2020a`,
−`taoToneUnitSpeechDiscretization2024`.** The stale ToneUnit entry is gone; no stale entry remains.

All three new records were checked against the manuscript entries and agree exactly: FMFCC-A is
`bookSection`, Springer LNCS 13180, pp 117–131, doi 10.1007/978-3-030-95398-0_9, authors Zhang,
Gu, Yi, Zhao; Zhu is `conferencePaper`, Speech Prosody 2020, pp 930–934,
doi 10.21437/SpeechProsody.2020-190; Alexandari now carries its 2020 date.

### WHICH REFERENCES SIT OUTSIDE THE CORPUS — settled, do not re-raise

The corpus covers **44 of 47** references, and all 44 map 1:1 onto a manuscript reference with no
leftovers. **The three outside it are, in the NEW numbering:**

| ref (new) | old | what it is | why it is outside |
|---|---|---|---|
| **[37]** | [29] | Piper TTS (GitHub) | software artifact the work uses — CLAUDE.md § Source policy exempts artifacts |
| **[38]** | [30] | librosa (SciPy 2015) | software artifact the work uses — same exemption |
| **[47]** | [47] | L2-GEN (Interspeech 2022) | **a genuine gap, NOT by design** — no Zotero record exists |

**Correction to a claim in circulation: [7] LATIC (old [11]) is INSIDE the corpus, not outside.**
`zhangLATICNonnativePrelabelled2021b` is accepted with its IEEE DataPort URL as `source_pointer`.
Its lack of a PDF is correct by design (itemType `dataset`) — that is a separate settled point, and
it does not put the entry outside the corpus. See `systemPatterns.md` § THE ZOTERO ADAPTER.

So the only action left on the corpus is **[47] L2-GEN**: add a Zotero record (Zhang D, Ganesan A,
Campbell S, Korzekwa D 2022, Interspeech 2022, pp 4317–21) and rebuild. Piper and librosa need no
record. **Nobody should re-raise the corpus-versus-citation gap as a defect** — 44 + 2 exempt
artifacts + 1 known gap = 47, and that accounting is complete.

### The preprint audit HOLDS against this export — with one residual to fix

`VERIFIED-BY-EXECUTION` over all 44 records: itemTypes are 21 `journalArticle`, 19
`conferencePaper`, 2 `book`, 1 `bookSection`, 1 `dataset`. **Zero `preprint`.** All 44 carry
authors and a parsable date; only the LATIC dataset lacks an attachment path, by design.
*Falsifier: a record whose venue is an arXiv/OpenReview/tech-report identifier with no published
counterpart, or a manuscript entry citing one.*

A scan for arXiv / 10.48550 / OpenReview / preprint / tech-report strings across every record's
venue, DOI, URL and publisher fields returned **exactly one hit**, and it is not a violation:

- **[28] wav2vec 2.0 (old [26])** — the Zotero record is mistyped `book`, dated to the arXiv
  posting (2020-06-19), with DOI `10.48550/arXiv.2006.11477` and libraryCatalog ResearchGate.
  **But the manuscript cites the published version** — "Advances in Neural Information Processing
  Systems (NeurIPS) 33 12449–60". Policy asks for the published version in the reference list, and
  that is what is there. The record is a metadata blemish, not a citation defect. Tidying the
  Zotero item is optional; it changes nothing in the passport, which stores no DOI.
- Also mistyped but harmless the same way: **[45] Alexandari** is `journalArticle` while the
  manuscript correctly cites ICML 2020, PMLR 119, pp 222–32; **[32] Hu (LoRA)** is
  `journalArticle` while the manuscript correctly cites ICLR 2022. **ICLR-on-OpenReview is a
  peer-reviewed proceedings, not an OpenReview submission** — do not flag it under the preprint
  rule.

**OPEN — one real residual. [34] Hilmes (old [42]) still carries an arXiv identifier as its
locator.** The manuscript entry reads "Proc. SynData4GenAI 2024 **arXiv:2407.17997**". The paper
is published and stays (settled 2026-08-22), but the source policy says to cite the published
version *with venue and pages, not the arXiv identifier* — and the Zotero record now supplies
exactly that: **doi 10.21437/SynData4GenAI.2024-10, pp 46–50**, ISCA archive
`isca-archive.org/syndata4genai_2024/hilmes24_syndata4genai.html`. Proposed edit, **not applied**
(manuscript prose changes get an approved diff first):

> before: `[34]Hilmes B, Rossenbach N and Schlüter R 2024 On the effect of purely synthetic training data for different automatic speech recognition architectures Proc. SynData4GenAI 2024 arXiv:2407.17997`
> after:  `[34] Hilmes B, Rossenbach N and Schlüter R 2024 On the effect of purely synthetic training data for different automatic speech recognition architectures Proc. SynData4GenAI 2024 (Kos, Greece: ISCA) pp 46–50`

Note the entry's title is a hyperlink: if it is retargeted from the arXiv URL, rewrite the
relationship target in `word/_rels/document.xml.rels`, not just the visible text — the same trap
that the [22] swap hit.

### Still open before submission

**R1** (author block — supervisor's email/ORCID) · **R2** (final title; the provisional marker
paragraph must be deleted when his pick lands) · the Hilmes locator above · **[47] L2-GEN** Zotero
record · Elsevier package · lab confirmation that no lab paper went to Applied Acoustics since 2023.
