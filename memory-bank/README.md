# Memory Bank

Session context for the TED (Tone Error Detection) research project. Read in this order:

1. `projectbrief.md` — what the project is, headline finding, repo layout.
2. `productContext.md` — why it exists, narrative arc, key vocabulary, forensic evidence.
3. `systemPatterns.md` — pipeline structure, path/code-reuse conventions, invariants.
4. `techContext.md` — environment, hyperparameters, canonical numbers, **known paper↔code discrepancies**.
5. `activeContext.md` — current phase, open items, decisions, cautions. **Update this every session.**
6. `progress.md` — done / in-progress / risks. Update when state changes.

Ground rules: code is ground truth over paper text; `TED_Project_Submission` is canonical over `LATIC_Synthetic_Generator`; quote result numbers with their source (paper Table 1, README, or script comment).

Sources: originally audited from the STALE `paper/` docx + repo scripts (2026-07-12); corrected the same day against the true current state, then **verified directly against the v4.3 document itself** (uploaded 2026-07-12 evening; all Table 1–4 numbers confirmed cell-by-cell) — canonical manuscript is `paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.3.docx` (master copy in Cowork folder `Final research`, alongside `SPL_Letter_draft.docx` and `Revision_changelog_v4.md`). Precedence for result numbers: v4.3 tables = changelog > this memory bank > repo README (stale) > any pre-v4.3 docx (never cite). The stale May-25 docx still sits in `paper/` — do not read it.
