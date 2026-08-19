# =============================================================================
#  Finding 3 (Statistics_Audit_Report.md) - measure the effective-prior
#  over-correction and write PERMANENT, STAMPED diagnostic artifacts.
#
#  Claim under test: both detectors are trained with inverse-frequency class
#  weighting, which drives the prior embedded in their posteriors to ~0.50.
#  code/Step_4/03_calibrate_floor.py divides by 0.30, so the applied odds
#  multiplier is ~2.33x too large and the correction UNDER-corrects.
#
#  REWRITTEN 2026-08-19. The first version sed-patched PI_SYNTH inside the
#  canonical 03_calibrate_floor.py, ran the sweep OVER the canonical results,
#  and restored both afterwards. Two failure modes followed from that design:
#  a crash between patch and restore left the canonical constant wrong in the
#  working tree, and the canonical artifacts had to be deleted and renamed back
#  by hand. Neither is possible now - the sweep imports the module and overrides
#  its globals in memory, and writes to a separate permanent directory.
#
#  Run from the repo root in a PowerShell window. GPU required (the sweep
#  refuses to start without CUDA, by design - see tools/sweep_pi050_diagnostic.py).
# =============================================================================
Set-Location "C:\Users\Mehdi\Documents\Claude\Projects\Final research\TED_final"

# --- UTF-8 I/O, mandatory -----------------------------------------------------
# Several pipeline scripts print emoji (e.g. the progress banner in
# Step_2/01_train_baseline_model.py, which 03_calibrate_floor.py exec's to get
# the model class). When PowerShell captures a child process's stdout, Python
# inherits the ANSI code page (cp1252 on this machine) and the first emoji raises
# UnicodeEncodeError, killing that arm of the sweep. These two variables force
# UTF-8 on every child; Console.OutputEncoding makes PowerShell decode it back.
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8       = "1"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$PY = ".\code\scripts\venv\Scripts\python.exe"

# ---------------------------------------------------------------- STEP 1
# Analytic check, no model needed: what prior does the weighted loss embed?
Write-Host "`n=== STEP 1  effective prior implied by the training loss ===" -ForegroundColor Cyan
& $PY -c "import json; tr=json.load(open('synthetic_dataset/metadata/train_metadata.json')); tot=sum(len(x['ref_tones']) for x in tr); err=sum(sum(1 for a,b in zip(x['ref_tones'],x['prod_tones']) if a!=b) for x in tr); pi=err/tot; w0=tot/(2*(tot-err)); w1=tot/(2*err); pe=w1*pi/(w1*pi+w0*(1-pi)); ph=2.33*pi/(2.33*pi+1.0*(1-pi)); print(f'train TER            = {pi:.4f}'); print(f'CNN-LSTM w_c/w_e     = {w0:.4f} / {w1:.4f}'); print(f'pi_eff  CNN-LSTM     = {pe:.4f}'); print(f'pi_eff  HuBERT       = {ph:.4f}'); print(f'odds denominator used  = {0.30/0.70:.4f}'); print(f'odds denominator right = {pe/(1-pe):.4f}'); print(f'over-correction factor = {(pe/(1-pe))/(0.30/0.70):.3f}')"
if ($LASTEXITCODE -ne 0) { Write-Host "STEP 1 failed - stopping." -ForegroundColor Red; exit 1 }

# ---------------------------------------------------------------- STEP 2
# Empirical sweep at PI_SYNTH = 0.50, into a PERMANENT directory.
# The canonical pi=0.30 artifacts in results/efficiency/calibration/ are NOT
# touched, so there is nothing to restore afterwards.
Write-Host "`n=== STEP 2  sweep at PI_SYNTH = 0.50 (permanent, stamped) ===" -ForegroundColor Cyan
Write-Host "output: synthetic_dataset\results\efficiency\calibration_pi050_diagnostic\"
& $PY .\tools\sweep_pi050_diagnostic.py
if ($LASTEXITCODE -ne 0) {
  Write-Host "`nSWEEP FAILED - do not read STEP 3. Nothing canonical was modified." -ForegroundColor Red
  exit 1
}

# ---------------------------------------------------------------- STEP 3
# Fold means side by side + a GIT-TRACKED summary the manuscript can cite.
Write-Host "`n=== STEP 3  fold means, 0.30 vs 0.50 ===" -ForegroundColor Cyan
& $PY .\tools\finding3_summarise.py
if ($LASTEXITCODE -ne 0) {
  Write-Host "`nSUMMARY FAILED - see the message above." -ForegroundColor Red
  exit 1
}

Write-Host ""
Write-Host "EXPECTED IF FINDING 3 HOLDS: at 0.50 the correction is STRONGER, so error-F1"
Write-Host "and error-recall fall FURTHER and macro-F1 sits even closer to the 0.48 null."
Write-Host "'raw' must be IDENTICAL in both columns - it does not depend on PI_SYNTH."
Write-Host "finding3_summarise.py checks that for you and refuses to report if it moved."
Write-Host ""
Write-Host "Artifacts written (keep them - the manuscript cites these numbers):" -ForegroundColor Green
Write-Host "  synthetic_dataset\results\efficiency\calibration_pi050_diagnostic\  (8 JSONs, stamped)"
Write-Host "  tools\finding3_pi050_measurement.json                                (git-tracked summary)"
Write-Host ""
Write-Host "The canonical pi=0.30 results were NOT modified - nothing to restore." -ForegroundColor Green
