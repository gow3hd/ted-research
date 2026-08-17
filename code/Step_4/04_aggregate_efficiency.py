"""
04_aggregate_efficiency.py  —  build the data-efficiency curve
==============================================================
Scans synthetic_dataset/results/efficiency/{baseline,hubert,calibration}/ and
aggregates over LOSO test speakers + seeds. Prints a paste-ready table, writes
aggregate_efficiency.json + .csv, and renders the money figure (real Macro-F1 vs.
amount of real fine-tuning data: synthetic-pretrained vs. real-from-scratch, with
the synthetic-only collapse and the majority-class null as reference lines).

Run after the sweep:  python 04_aggregate_efficiency.py
"""
import json
import statistics
from collections import defaultdict
from pathlib import Path

import latic_split as LS  # only to locate results dir via ev
ev = LS.ev
EFF = ev.SYN_DIR / "results" / "efficiency"
NULL_MACRO_F1 = 0.48   # majority-class (predict-all-correct) reference at 7.6% TER


# Paths of the per-run files that actually contributed, in read order. This is a
# glob over a sweep directory, so which runs were on disk at aggregation time is
# exactly what a reader cannot reconstruct from the output alone.
CONTRIBUTING_FILES: list = []


def load(model):
    rows = []
    d = EFF / model
    if not d.exists():
        return rows
    for fp in sorted(d.glob("*.json")):
        try:
            rows.append(json.load(open(fp, encoding="utf-8")))
        except Exception as e:
            print(f"skip {fp.name}: {e}")
            continue
        CONTRIBUTING_FILES.append(fp)
    return rows


def agg(values):
    vals = [float(v) for v in values if v is not None]
    if not vals:
        return None
    return {"mean": round(statistics.mean(vals), 4),
            "std": round(statistics.pstdev(vals) if len(vals) > 1 else 0.0, 4),
            "n": len(vals)}


def summarize(rows):
    # group by (mode, n_finetune) -> list of macro_f1 across spk/seed
    g = defaultdict(lambda: defaultdict(list))
    for r in rows:
        key = (r["mode"], int(r.get("n_finetune", 0)))
        for m in ("macro_f1", "error_f1", "error_precision", "error_recall", "accuracy"):
            if m in r:
                g[key][m].append(r[m])
    out = {}
    for key, metr in g.items():
        out[key] = {m: agg(v) for m, v in metr.items()}
    return out


def print_model(model, summ):
    if not summ:
        print(f"\n[{model}] no results found."); return
    print("\n" + "=" * 78)
    print(f"  {model.upper()}  —  real-LATIC Macro-F1 (mean ± std over LOSO speakers x seeds)")
    print("=" * 78)
    print(f"{'condition':<16}{'n_real':>8}{'Macro-F1':>16}{'Err-P':>12}{'Err-R':>12}")
    for (mode, n) in sorted(summ.keys(), key=lambda k: (k[0], k[1])):
        s = summ[(mode, n)]
        def cell(m, w):
            return (f"{s[m]['mean']:.3f}±{s[m]['std']:.3f}" if m in s and s[m] else "—").rjust(w)
        print(f"{mode:<16}{n:>8}{cell('macro_f1',16)}{cell('error_precision',12)}{cell('error_recall',12)}")


def figure(summ_by_model, path):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception as e:
        print(f"(matplotlib unavailable, skipping figure: {e})"); return
    fig, axes = plt.subplots(1, len(summ_by_model), figsize=(6 * len(summ_by_model), 4.5), squeeze=False)
    for ax, (model, summ) in zip(axes[0], summ_by_model.items()):
        for mode, style in (("finetune", "o-"), ("scratch", "s--")):
            pts = sorted((n, s["macro_f1"]["mean"], s["macro_f1"]["std"])
                         for (md, n), s in summ.items() if md == mode and "macro_f1" in s and s["macro_f1"])
            if pts:
                xs, ys, es = zip(*pts)
                ax.errorbar(xs, ys, yerr=es, fmt=style,
                            label="Synthetic→real" if mode == "finetune" else "Real-only (scratch)")
        so = [s["macro_f1"]["mean"] for (md, n), s in summ.items() if md == "synthetic_only" and "macro_f1" in s and s["macro_f1"]]
        if so:
            ax.axhline(so[0], color="grey", ls=":", label="Synthetic-only (zero-shot)")
        ax.axhline(NULL_MACRO_F1, color="red", ls="-.", alpha=0.6, label="Majority-class null")
        ax.set_title(model); ax.set_xlabel("real fine-tune utterances"); ax.set_ylabel("Real Macro-F1")
        ax.set_ylim(0.35, 0.85); ax.legend(fontsize=8)
    plt.tight_layout(); plt.savefig(path, dpi=200)
    print(f"figure saved: {path}")


def main():
    summ_by_model = {}
    full = {}
    for model in ("baseline", "hubert"):
        rows = load(model)
        s = summarize(rows)
        summ_by_model[model] = s
        print_model(model, s)
        full[model] = {f"{mode}_n{n}": v for (mode, n), v in s.items()}

    # calibration floor (both models; prior estimated from POOL speakers)
    cal = load("calibration")
    if cal:
        print("\n" + "=" * 78)
        print("  CALIBRATION FLOOR (synthetic-only, pool-prior corrected) — Macro-F1")
        print("=" * 78)
        for r in sorted(cal, key=lambda r: (r.get("model", "baseline"), r["test_spk"])):
            print(f"  {r.get('model', 'baseline'):8s} spk {r['test_spk']}: "
                  f"raw={r['raw']['macro_f1']:.3f}  "
                  f"prior_corrected={r['prior_corrected']['macro_f1']:.3f}  "
                  f"oracle={r['oracle_thresh']['macro_f1']:.3f}")
        full["calibration"] = cal

    out = EFF / "aggregate_efficiency.json"
    import sys as _sys, pathlib as _pl
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
    from provenance import write_results, input_fingerprint
    write_results(out, full, script=__file__,
                  inputs=[input_fingerprint(fp) for fp in CONTRIBUTING_FILES],
                  n_inputs=len(CONTRIBUTING_FILES),
                  null_macro_f1=NULL_MACRO_F1,
                  checkpoint_note='no checkpoint loaded: this script only aggregates '
                                  'existing per-run metrics. The weights, seed, batch '
                                  'size and sampler behind every point on the curve are '
                                  'under inputs[].upstream_provenance.',
                  seed_note='no single seed: the curve averages across LOSO test '
                            'speakers AND seeds. inputs[] pins which runs went in.',
                  sampler_note='no batch_size / group_by_length of its own: this script '
                               'runs no model. Per-run values are under '
                               'inputs[].upstream_provenance; the baseline and HuBERT '
                               'arms evaluate per-utterance, so points on the curve are '
                               'comparable, but verify that before treating a '
                               'cross-model gap as real.',
                  note='aggregate over per-run JSONs; each carries its own _provenance')
    figure(summ_by_model, EFF / "data_efficiency_curve.png")
    print(f"\n✅ aggregate saved: {out}")
    print("   → send me aggregate_efficiency.json + data_efficiency_curve.png")


if __name__ == "__main__":
    main()
# (sync nudge)
