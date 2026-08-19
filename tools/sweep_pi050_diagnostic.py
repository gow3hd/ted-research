r"""Finding 3 diagnostic sweep — re-run the calibration floor at PI_SYNTH = 0.50.

Statistics_Audit_Report.md Finding 3: both detectors are trained with
inverse-frequency class weighting, which drives the prior embedded in their
posteriors to ~0.50, but code/Step_4/03_calibrate_floor.py divides by 0.30. This
re-scores the four LOSO folds for both arms at 0.50 so the manuscript's
sensitivity check rests on artifacts that exist.

DESIGN NOTES
------------
* The canonical `03_calibrate_floor.py` is NEVER modified. The earlier PowerShell
  sweep sed-patched it in place and restored it afterwards, which leaves the
  canonical constant wrong in the working tree if the run dies in between. Here
  the module is imported and its globals are overridden in memory only.
* Output goes to a PERMANENT directory alongside the canonical one, never over
  it. The canonical pi=0.30 artifacts are the published ones and are not touched.
* Every artifact is stamped `diagnostic: true`. `device` is auto-detected by
  provenance.py and reports the ACTIVE device, so it is not hardcoded here — a
  hardcoded `cuda` on a CPU fallback is exactly the referent ambiguity the stamp
  exists to prevent. Instead the run REFUSES to start without CUDA.

Run from the repo root on Windows:
    .\code\scripts\venv\Scripts\python.exe .\tools\sweep_pi050_diagnostic.py
"""
import importlib.util as ilu
import json
import os
import sys
from pathlib import Path

PI_DIAGNOSTIC = 0.50
SPEAKERS = ("0010", "0011", "0012", "0013")
MODELS = ("baseline", "hubert")

REPO = Path(__file__).resolve().parent.parent
STEP4 = REPO / "code" / "Step_4"
CALIB_SCRIPT = STEP4 / "03_calibrate_floor.py"
OUT_DIR = REPO / "synthetic_dataset" / "results" / "efficiency" / "calibration_pi050_diagnostic"


def require_cuda():
    """Fail closed rather than silently produce CPU numbers.

    Per CLAUDE.md the CPU venv must not produce numbers that get compared against
    CUDA ones: they match on every recorded condition and differ by float noise.
    This sweep is compared column-by-column against the canonical CUDA artifacts,
    so a CPU fallback would manufacture exactly that ambiguity.
    """
    try:
        import torch
    except Exception as e:
        sys.exit(f"ABORT: torch not importable ({e}). Run this with "
                 f"code\\scripts\\venv\\Scripts\\python.exe on Windows.")
    if not (torch.cuda.is_available() and torch.cuda.device_count() > 0):
        sys.exit("ABORT: no CUDA device. This sweep is compared against CUDA-produced "
                 "canonical artifacts; a CPU run would differ by float noise and be "
                 "indistinguishable from a real effect. Run it on the Windows box.")
    return f"cuda:{torch.cuda.current_device()} ({torch.cuda.get_device_name(0)})"


def main():
    dev = require_cuda()
    print(f"device: {dev}")
    print(f"output: {OUT_DIR}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Step_4 imports `latic_split` by bare name and is documented to run from its
    # own directory; reproduce that invocation exactly rather than approximating it.
    sys.path.insert(0, str(STEP4))
    sys.path.insert(0, str(REPO / "code"))
    os.chdir(STEP4)

    spec = ilu.spec_from_file_location("calib_floor", CALIB_SCRIPT)
    CF = ilu.module_from_spec(spec)
    spec.loader.exec_module(CF)

    # --- overrides, in memory only ------------------------------------------
    CF.PI_SYNTH = PI_DIAGNOSTIC
    CF.RESULTS = OUT_DIR

    # main() does `from provenance import write_results` at call time, so patching
    # the attribute on the provenance module is picked up by every call.
    import provenance
    _orig = provenance.write_results

    def stamped(path, payload, **prov):
        return _orig(
            path, payload,
            diagnostic=True,
            diagnostic_purpose=(
                "Statistics_Audit_Report.md Finding 3 sensitivity sweep: the "
                "calibration floor re-scored at PI_SYNTH=0.50, the effective prior "
                "induced by inverse-frequency class weighting, instead of the 0.30 "
                "corpus prior used by the canonical pipeline."),
            pi_synth_diagnostic=PI_DIAGNOSTIC,
            pi_synth_canonical=0.30,
            canonical_counterpart=(
                "synthetic_dataset/results/efficiency/calibration/" + Path(path).name),
            not_canonical=(
                "These are NOT the published values. The published calibration "
                "numbers are the PI_SYNTH=0.30 set in ../calibration/. This "
                "directory exists so the manuscript's sensitivity sentence rests "
                "on artifacts that exist."),
            sweep_driver="tools/sweep_pi050_diagnostic.py",
            **prov,
        )

    provenance.write_results = stamped
    try:
        for m in MODELS:
            for s in SPEAKERS:
                print(f"\n=== {m} / spk{s} @ PI_SYNTH={PI_DIAGNOSTIC} ===", flush=True)
                sys.argv = ["03_calibrate_floor.py", "--model", m, "--test-spk", s]
                CF.main()
    finally:
        provenance.write_results = _orig

    written = sorted(OUT_DIR.glob("calibration_*_spk*.json"))
    print(f"\nwrote {len(written)} artifacts to {OUT_DIR}")
    if len(written) != len(MODELS) * len(SPEAKERS):
        sys.exit(f"ABORT: expected {len(MODELS)*len(SPEAKERS)} artifacts, found "
                 f"{len(written)}. The sweep is INCOMPLETE — do not summarise it.")

    # Guard the sweep's own control: pi_synth must be the diagnostic value in
    # every file, or the override did not take and the numbers are canonical ones.
    for f in written:
        got = json.load(open(f, encoding="utf-8")).get("pi_synth")
        if got != PI_DIAGNOSTIC:
            sys.exit(f"ABORT: {f.name} records pi_synth={got}, expected "
                     f"{PI_DIAGNOSTIC}. The override did not take.")
    print("all artifacts record pi_synth =", PI_DIAGNOSTIC)
    print("\nNext: .\\code\\scripts\\venv\\Scripts\\python.exe .\\tools\\finding3_summarise.py")


if __name__ == "__main__":
    main()
