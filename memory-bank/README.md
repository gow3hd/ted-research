# Memory Bank

Session context for the TED (Tone Error Detection) research project. Read in this order:

1. `projectbrief.md` — what the project is, headline finding, repo layout.
2. `productContext.md` — why it exists, narrative arc, key vocabulary, forensic evidence.
3. `systemPatterns.md` — pipeline structure, path/code-reuse conventions, invariants.
4. `techContext.md` — environment, hyperparameters, canonical numbers, **known paper↔code discrepancies**.
5. `activeContext.md` — current phase, open items, decisions, cautions. **Update this every session.**
6. `progress.md` — done / in-progress / risks. Update when state changes.

Ground rules: code is ground truth over paper text; `TED_Project_Submission` is canonical over `LATIC_Synthetic_Generator`; quote result numbers with their source (paper Table 1, README, or script comment).

Sources: originally audited from the STALE `paper/` docx + repo scripts (2026-07-12); corrected the same day against the true current state, then **verified directly against the v4.3 document itself** (uploaded 2026-07-12 evening; all Table 1–4 numbers confirmed cell-by-cell) — canonical manuscript is `paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.3.docx` (master copy in Cowork folder `Final research`, alongside `SPL_Letter_draft.docx` and `Revision_changelog_v4.md`). **Precedence for result numbers (revised 2026-08-15): `techContext.md` § Canonical results > the results JSONs > v4.4 > v4.3 > repo README (stale) > any pre-v4.3 docx (never cite).** This INVERTS the old ordering: v4.3's tables are no longer authoritative, because Table 1's W2V2 row, Table 2 and both McNemar tests were computed from length-grouped prediction dumps aligned by global position and are wrong. The working manuscript is **v4.4**; v4.3 must not be edited. **As of 2026-08-16 v4.4 is R0/R7/R4/R3-complete, its R4 residuals are cleared, its figures are renumbered, and it PASSED the re-run Stage 2.5 integrity gate.** Two warnings: (1) ~~`Stage2.5_Integrity_Report.md` at the repo root is STALE~~ **RESOLVED 2026-08-17: the report now carries a withdrawal banner + inline markers on every superseded finding (IL-SERIOUS-3, Mode 3, EA-001, the 0.2864 prescription) and states the gate now PASSES vs v4.4.** Stage 3 ran 2026-08-17 → decision major_revision, roadmap in `Stage3_Review_Report.md`. (2) The title in v4.4 is a PROVISIONAL placeholder pending R2. The stale May-25 docx still sits in `paper/` — do not read it.

---

## Where things stand — 2026-08-22, LATE (read this before anything else)

### ⚠ REFERENCE NUMBERS CHANGED TODAY — everything written earlier uses the OLD numbering

The reference-order sweep ran. All 47 references were renumbered into first-citation order
(**245 inversions → 0**). **Every `[n]` in this repo's memory-bank entries, audit reports and
diff documents dated on or before 2026-08-22 refers to the OLD numbering.** The translation table
is in `activeContext.md` § ADDENDUM — 2026-08-22 (fifth). Translate before acting; do not rewrite
older entries to match — they are records of what was true when written.

Frequently-referenced moves: LATIC [11]→**[7]**, ToneUnit-replacement Zhu [22]→**[25]**,
wav2vec2 [26]→**[28]**, HuBERT [27]→**[29]**, Piper [29]→**[37]**, librosa [30]→**[38]**,
Hilmes [42]→**[34]**, OMPAL [40]→**[11]**, Korzekwa [41]→**[26]**, FMFCC-A [10]→**[35]**,
Alexandari [44]→**[45]**, Saerens [37]→**[40]**, L2-GEN [47]→[47] (unchanged).

### Three more things closed, none to be reopened

1. **The reference-order sweep is DONE and CLOSED.** 47 refs in first-citation order, 0
   inversions, list 1..47. **The supplementary was renumbered in lockstep — no gate reads it, so
   any future citation edit must touch BOTH documents.** Body words unchanged at 13,522;
   `word/document.xml` the only altered part in either file. `tools/reference_order_sweep.py` is
   idempotent and now serves as a standing checker. Mechanics in `systemPatterns.md`.
2. **Passport rebuilt: accepted 44 / rejected 0** — `rejection_log.yaml` empty for the first time,
   declarations byte-equal, both validators exit 0, and the stale ToneUnit corpus entry is gone.
3. **The preprint audit HOLDS.** Zero `preprint` itemTypes across all 44 records; the single
   arXiv-DOI record (wav2vec 2.0) is cited in the manuscript as the published NeurIPS version.
   **Corpus accounting is complete and must not be re-raised: 44 in corpus + [37] Piper and
   [38] librosa exempt as software artifacts + [47] L2-GEN, a known missing Zotero record = 47.**
   **[7] LATIC is INSIDE the corpus** (accepted via its DataPort URL) — a claim that it sits
   outside is wrong. One residual is OPEN: **[34] Hilmes still cites `arXiv:2407.17997` as its
   locator** where the published ISCA pages 46–50 now exist; proposed diff drafted, not applied.

_The 2026-08-22 earlier block follows._

**THREE THINGS CLOSED EARLIER TODAY. None of them should be reopened.**

1. **The supplementary split is DONE and the R6 overshoot is SETTLED at 1.47×.**
   `paper/Supplementary_Material_TED.docx` (S1–S11, 2,234 words, 14 equation objects) now holds
   the derivations, algorithm listings, hyperparameter tables and the extended analyses. Body
   **14,215 → 13,498 → 13,522** by `tools/measure_body_words.py` (the pinned method — use nothing
   else). The residual excess over the 9,185-word benchmark is disclosure and results content,
   and R6 concerned **style parity with the model paper, not a venue word limit**. Applied
   Acoustics imposes none. **Do not re-raise it as an open item.**
   The three audit-mandated disclosures each keep their *statement* in the body with a pointer
   naming what moved: pre-registration → S9, π=0.50 sensitivity → S10, Coverage note → S11.

2. **Source policy: peer-reviewed only, no preprints** — `CLAUDE.md` § Source policy, mirrored to
   auto memory. **[22] ToneUnit (arXiv-only) was replaced by Zhu J 2020, Speech Prosody 2020
   pp 930–4**, verified against the downloaded full text. An audit of all 47 found no other
   preprint-only entry. **[42] Hilmes is a published ISCA workshop paper (SynData4GenAI 2024) and
   STAYS** — DBLP lists only its CoRR copy because it does not index that workshop, so DBLP
   silence is not evidence of non-publication.

3. **Passport rebuilt** — accepted 42 / rejected 4, declarations byte-equal, both validators exit
   0. **The LATIC dataset entry having no PDF is correct BY DESIGN** (itemType `dataset`; the
   adapter falls back to its IEEE DataPort URL) — never re-raise it.

**The one thing still open needs the user's Zotero, not code:** the corpus covers **41 of 47**
references. [44] Alexandari is rejected for a missing `year`, [10] FMFCC-A's record was replaced
by a web capture, [22] Zhu is not in Zotero yet, and [29] Piper / [30] librosa / [47] L2-GEN never
had records. `taoToneUnitSpeechDiscretization2024` is now a stale corpus entry cited by nothing.

**Refs 31 → ~45 is DONE and closed: 47 references, 47/47 cited.** Remaining before submission:
**R1** (author block — supervisor's email/ORCID) and **R2** (final title — provisional marker still
in the docx), then the Elsevier package.

**The authoritative state block is the LAST addendum in `activeContext.md` —
"ADDENDUM — 2026-08-22 (fourth)".**

_2026-08-21 snapshot follows._

## Where things stand — 2026-08-21 (read this before anything else)

**THE LITERATURE-POSITIONING AUDIT IS REMEDIATED.** `Literature_Positioning_Audit.md` had sat
UNTRACKED since 2026-08-19; it is committed (`1899f7a2`) and closed (`317799f8`, merged `4cdcb59b`).
It asked what no earlier gate asked — does the literature the paper does NOT cite undermine or
preempt the finding? **12 of 13 approved edits applied; refs 39 -> 47.** All three SERIOUS findings
closed: **OMPAL [40]** cited and the motivation adjusted; **ref [7]** now cited in §5.1 as published
evidence for the covariate-shift alternative on LATIC itself; **Korzekwa [41]** cited in BOTH
directions, including the +11.5% AUC result that cuts against our label-efficiency null.

**Two things a future session must not re-derive from the audit document:**
1. **The audit was wrong twice.** OMPAL's panel is FOUR experts with THREE scoring each utterance;
   Korzekwa's real-speech AUC range is **0.686–0.749**, and its "up to 0.834" was not found in the
   tables and is NOT in the manuscript. Every source was re-read in full for the remediation.
   **An internal audit report is a lead, not evidence** — the same rule that applies to search
   summaries applies to our own reports. Verified facts are now in `techContext.md`.
2. **LP-6 is MEASURED, not disclosed, and EDIT 9 is applied — GATE PASS 6/6.**
   `tools/recover_scores.py` ran on Windows/CUDA; both guards held (published metrics reproduced
   to 1e-6 on all 8 cells; ROC-AUC invariance to <1e-8). **ROC-AUC 0.530 / 0.539 — near chance —
   while prior correction cuts ECE 0.409→0.145 and 0.395→0.137.** Discrimination cannot move
   (the correction is monotone); calibration moves a long way. The posteriors are now PERSISTED
   (`results/efficiency/scores/`, summary git-tracked at `tools/lp6_scores_measurement.json`), so
   no future question about them needs a GPU. **Refs 47/47 cited.**

**GATE FIX — `tools/integrity_gate.py` `check_citations` was vacuous.** It scanned the whole
document, reference list included, so every entry cited itself and the `uncited` arm could never
fire. It had always passed. Body and list are now split; validated in both directions. **5th
instance of the checker being the defect.**

**§5.1 compressed 1,552 -> 1,400 words** (the artifact account was being retracted FIVE times), and
a claim inconsistency was fixed in passing: §5.1 said "every" budget where §4.3 says "nearly every".
**Net body +1,327 words — R6 overshoot is materially worse and still unresolved.**

**The authoritative state block is the LAST one in `activeContext.md` — "AUTHORITATIVE STATE —
2026-08-21, LITERATURE-POSITIONING AUDIT REMEDIATED".**

_2026-08-19 snapshot follows._

## Where things stand — 2026-08-19 (read this before anything else)

**THE STATISTICS AUDIT IS CLOSED — all 10 findings settled, nothing unmeasured.** Finding 3 (the
effective-prior over-correction) was measured on Windows/CUDA and remediated on 2026-08-19: π_eff is
0.5000/0.4997 against the 0.30 assumed, a 2.333× over-correction. **Disposition A+ applied** —
π=0.30 stays as the published values (it is what the canonical pipeline produced), §3.4's
misdescription of Saerens [37] is fixed, and §4.3 carries a sensitivity passage showing the
corrected detector's excess over the majority-class null falling to +0.001/+0.002 with three of
eight cells at error-F1 exactly 0.0. **Gate re-run PASS 6/6** — and the gate is now a committed
tool, `tools/integrity_gate.py`, not a scratch script. The paper's conclusions are unchanged and
its negative result is strengthened. **The authoritative state block is the LAST one in
`activeContext.md` — "AUTHORITATIVE STATE — 2026-08-19, FINDING 3 MEASURED AND CLOSED".**

_2026-08-18 snapshot follows._

## Where things stand — end of 2026-08-18

**LATEST: the independent audit (`Independent_Audit_Report_2026-08-18.md`) has been REMEDIATED —
all 3 SERIOUS, 4 MEDIUM and 5 MINOR findings are closed.** The §5 case studies now name real
test-set utterance ids, `passport.yaml` is whole again (and its declarations are git-tracked at
`tools/experiment_declarations.yaml`), and the Laméris mis-citation is fixed at both sites.
**No gates remain open:** the Baseline prediction dumps behind the new case studies were re-run on
Windows/CUDA and reproduce the selection exactly (same filter counts, same pools, same winners); the
CPU diagnostics have been deleted. **The authoritative state block is the LAST one in
`activeContext.md` — "AUTHORITATIVE STATE — 2026-08-18, POST-AUDIT-REMEDIATION".** The block above
it, headed "END OF 2026-08-18", is now superseded.

_Pre-audit snapshot follows._

**Manuscript:** `paper/..._v4.4.docx` — **11,608 body words, 39 refs, abstract 196 w**, 6 numbered
top-level / 14 subsections, **all 7 figures hash-verified against their generated sources**.
**Stages 4 and 4.5 are COMPLETE — Stage 4.5 decision `minor_revision`, cross-model agreement**
(`Stage45_Review_Report.md`). Remaining work is administrative: R1 author block, R2 title,
Elsevier package, reference-order sweep. **The authoritative state block is at the END of
`activeContext.md`** — two earlier blocks there are marked SUPERSEDED.

_Superseded 2026-08-17 snapshot follows._

**Manuscript (2026-08-17):** 11,926 body words, 32 refs, abstract 192 w, 6 numbered
top-level / 14 subsections. Backups this session: `.pre-motivation-reframe.bak.docx`,
`.pre-batchAB.bak.docx`.

**Done this session:** Stage 2.5 report defused (withdrawal banner + inline markers) · **Stage 3 run
in full** (Devil's Advocate → 5-seat panel with the DeepSeek Reviewer-2 substrate swap → blind
editorial checkpoint; both families independently returned **major_revision**) · the paper's
**motivation reframed** from "data doesn't exist" to "data isn't openly accessible" across 8 sites ·
roadmap **batches A and B applied** (IL-MEDIUM-1 closed with new ref [32]; §5.1 now names covariate
shift and label-noise ceilings; a 4th Mode-5 residue removed at [209]; sign tests, "from scratch",
epistemic/aleatoric all fixed).

**Two findings that CANCEL earlier items — never re-raise:**
- **S1 (`[18]` DOI) is VOID.** Both DOIs were always correct on their own `.bib` entries. Editing
  `Exported Items.bib:481` would corrupt a correct Ma-2025 record. 8th referent-before-defect instance.
- **AISHELL-1 is "over 170 hours" per the cited PDF** (Table 4 sums to 165 h; "178" appears **zero**
  times in Bu et al. 2017). The 178 h figure is OpenSLR's, not the cited source's.

**Open / next:** refs 31 → ~45 — **8 verified candidates in `Refs_Expansion_Candidates.md`, blocked on
the user's Zotero step** (add with PDF → export BetterBibTeX JSON to `References/zotero.json` → I run
`tools/zotero_to_passport.py`). Then R1 author block, R2 title (provisional in place), Elsevier package.
`Stage3_Review_Report.md` holds the 16-item roadmap and all five reviewer cards.
