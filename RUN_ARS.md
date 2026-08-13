# Running ARS on this project

## 1. One-time setup

Install `jq` (required by the DeepSeek transport):

```
winget install jqlang.jq
```

Set environment variables, then **open a new terminal**:

```
setx ARS_OPENAI_COMPAT_BASE_URL "https://api.deepseek.com/v1"
setx ARS_OPENAI_COMPAT_API_KEY "sk-95127994e2a743c1813e17771d929472"
setx ARS_CROSS_MODEL "deepseek-v4-pro"
setx ARS_CLAIM_AUDIT 1
setx ARS_CACHE_REVALIDATE 1
setx ARS_PASSPORT_RESET 1
setx ARS_MODEL_TIERING economy
```

Do **not** set `ARS_CROSS_MODEL_REASONING_EFFORT` (OpenAI-only).
Do **not** put the DeepSeek key in `OPENAI_API_KEY`.

## 2. Build the reference corpus

In Zotero: File → Export Library → Format **BetterBibTeX JSON** → save as `References\zotero.json`.

```
cd "C:\Users\Mehdi\Documents\Claude\Projects\Final research\TED_final"
python tools\zotero_to_passport.py
python "%USERPROFILE%\.claude\plugins\cache\academic-research-skills\academic-research-skills\3.19.0\scripts\check_literature_corpus_schema.py" --passport passport.yaml --rejection-log rejection_log.yaml
```

The validator is silent on success. Then open `rejection_log.yaml` — anything listed there is a reference ARS won't see.

> Don't use the shipped `scripts/adapters/zotero.py`. It requires a top-level JSON array
> (Better CSL JSON), but only BetterBibTeX JSON carries the attachment paths the schema
> needs for `source_pointer`. No single Zotero export satisfies both, so
> `tools/zotero_to_passport.py` reads BetterBibTeX JSON directly.

Re-run this whenever the library changes — notably during the refs 31→~45 expansion.

## 3. Back up

```
cd ..
robocopy "TED_final" "TED_final_BACKUP" /E /XD venv .venv __pycache__
cd TED_final
```

## 4. Launch

```
claude
```

Verify cross-model is live:

```
Check if cross-model verification is available for ARS
```

Expect `CROSS_MODEL_AVAILABLE=openai_compatible`.

## 5. Opening message

> Read `memory-bank/` first, then `CLAUDE.md`. This is a complete v4.3 manuscript that has already been through one supervisor review round. Run the full pipeline with mid-entry at Stage 2.5 — integrity verification first, before anything is rewritten. Experiment provenance covers Step_1 through Step_4; ground truth is the results JSONs under `synthetic_dataset/results/`. I consent to cross-model verification via DeepSeek; confirm what will be sent before sending it.

## 6. Stages

| Stage | Output | Your job |
|---|---|---|
| 2.5 Integrity gate | Flags on claims, citations, provenance | Read every flag |
| 3 Peer review | 0–100 score + reviewer reports | Push back where wrong |
| 4 Revision | Edited manuscript | Approve changes individually |
| 4.5 Re-verify | Regression check | Confirm nothing broke |
| 3' Re-review | R&R traceability matrix | Check cross-model column |
| 5 Finalize | .docx via Pandoc | — |
| 6 Summary | Process record | — |

Score mapping: ≥80 Accept · 65–79 Minor · 50–64 Major · <50 Reject.

## 7. What to watch

- **`OVERSTATED`** — the paper claims more than the evidence supports. Highest-value flag.
- **Claim-strength drift** — silent moves along *associated with → predicts → causes*. Likely in blocks touched during v4→v4.3.
- **`[CROSS-MODEL-DISAGREEMENT]`** — DeepSeek and Claude reached different conclusions. Read these first.
- **`NOT_SEARCHED`** — not a pass. DeepSeek is ungrounded, so all its positive verdicts land here. Ignore as confirmation.
- **False flags to defend, not fix:** synthetic-fitted scaler on real audio, pool-speaker priors, Tone 5 in the confusion matrix. See `CLAUDE.md`.

## 8. Revision order

R7 structure → R4 numbering → R3 abstract → R1 author → R2 title. Produces v4.4.

Blocked on supervisor: R1 (his email/ORCID), R2 (his title pick). Chase both now.

## 9. Final audit

After Stage 6, close Claude Code. Open a **fresh session** with no context and ask for a standalone full-reference audit of the final manuscript.

Three integrity rounds still missed 21/68 issues in ARS's own showcase. This step catches what the pipeline's own context can't see.
