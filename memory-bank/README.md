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
