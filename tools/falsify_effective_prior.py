r"""Finding 3 falsifier — measure the embedded prior on the SYNTHETIC test set.

THE CLAIM UNDER TEST
--------------------
`code/Step_4/03_calibrate_floor.py` divides the posterior odds by `PI_SYNTH = 0.30`,
the corpus error rate. Finding 3 (statistics audit, 2026-08-19) argues that constant
is the wrong denominator: both detectors are trained with class-weighted cross
entropy, whose optimum is q(y|x) proportional to w_y p(y|x), so the prior the network
embeds is not the corpus rate but

    pi_eff = w1*pi / (w1*pi + w0*(1-pi))

VERIFIED FROM THE TRAINING CODE, not assumed:
  * Baseline (`Step_2/01`, lines 159-160) sets w0 = N/(2*N_correct), w1 = N/(2*N_error),
    so w1/w0 = N_correct/N_error and pi_eff = 0.500000 EXACTLY, for any corpus rate.
    It is a structural property of inverse-frequency weighting, not a coincidence of
    TER = 0.30.
  * HuBERT (`Step_2/03`, lines 96-97) hard-codes CORRECT_WEIGHT = 1.0,
    ERROR_WEIGHT = 2.33, giving pi_eff = 0.499688 at the measured train TER 0.300038.

`techContext.md` records this as an ANALYTIC consequence and explicitly refuses to
call it measured, because a validation-selected checkpoint need not sit at the
weighted-CE optimum. The falsifier it states is:

    "mean predicted error probability ~0.30 rather than ~0.50"
    "It CANNOT be run on existing artifacts -- every prediction dump stores hard
     labels only (pred_binary)."

The second half was true until `recover_scores.py` showed the scores are recoverable
by re-running inference. This script applies that same mechanism to the population
the falsifier is actually specified on: the SYNTHETIC test split.

WHY THE SYNTHETIC SPLIT AND NOT THE REAL LOSO FOLDS
---------------------------------------------------
The LP-6 run recovered real-LATIC posteriors averaging ~0.477, which clusters near
0.50. That is suggestive and it is NOT the falsifier. A mean predicted probability is
a functional of the INPUT distribution, and those folds are real learner speech under
a documented domain shift -- the very shift the paper exists to study. Only the
synthetic test split shares the training distribution, so only there does a departure
from pi_eff implicate the embedded prior rather than the covariate shift. This script
therefore reports the real-fold numbers nowhere.

W2V2 IS CORRECTLY OUT OF SCOPE: it is trained with CTC, not weighted CE, has no
per-token binary posterior, and `03_calibrate_floor.py` does not support it.

THE CONTROL THIS RUN MUST PASS
------------------------------
Each model's hard predictions, re-derived here, must reproduce the canonical
utterance-keyed dump TOKEN FOR TOKEN across all 24,965 tokens:
    baseline -> evaluation_data/predicted_labels_baseline_utt_b1.json
    hubert   -> evaluation_data/predicted_labels_hubert_binary_utt.json
This is a strictly stronger control than recover_scores.py's 1e-6 agreement on
aggregate metrics: aggregates can coincide across different token populations,
24,965 individual verdicts cannot. If the control fails the referent has moved and
the run aborts without reporting.

WHY THE MEAN ALONE DOES NOT DECIDE THE QUESTION
-----------------------------------------------
Under the weighted-CE optimum the per-token posterior is f(r) = w1*r / (w1*r + w0*(1-r))
where r = p(error|x). f is CONCAVE on [0,1] for w1 > w0, so by Jensen

    E[f(r)]  <=  f(E[r])  =  f(0.30)  =  0.50

with equality only if r is constant. A heterogeneous detector at the exact optimum
therefore lands BELOW 0.50, by an amount set by the spread of r -- so a reading of,
say, 0.44 is consistent with pi_eff = 0.50 and the naive test "is it nearer 0.50 or
0.30?" has an undecidable middle. Two estimators without that defect are reported
alongside it:

  pi_hat_mean : the prior which, divided out, leaves the scores calibrated IN THE MEAN
                on the synthetic test split -- i.e. solve mean(deweight(q, pi_e)) = pi_true
                for pi_e. Monotone in pi_e, so the root is unique. At pi_e = pi_true this
                reduces to mean(q) = pi_true, so it reads on the same scale as the mean
                but inverts the Jensen distortion instead of inheriting it.
  pi_hat_ml   : the maximum-likelihood prior shift -- the pi_e maximising the Bernoulli
                log-likelihood of the true labels under the deweighted scores.

                *** IT IS NOT INDEPENDENT CORROBORATION OF pi_hat_mean. *** A prior
                shift is exactly an INTERCEPT shift in logit space, since
                logit(deweight(q)) = logit(q) + const(pi_e). The ML score equation for
                an intercept is sum_i (y_i - p_hat_i) = 0, i.e. mean(p_hat) = mean(y);
                and because pi_t here IS the empirical label mean, that is the SAME
                equation pi_hat_mean solves. The two provably coincide (measured:
                they agree to 4e-9 on the Baseline), so reporting their agreement as
                two estimators concurring would overstate the evidence. Both are kept
                because the ML framing is the standard one and the identity is worth
                showing, not because two numbers agreeing means anything here.

The genuinely independent check is CALIBRATION: ECE and Brier after deweighting at
0.30 versus at pi_eff. Those are functionals of the whole reliability curve, not of
its first moment, so they can disagree with the moment estimator and are informative
when they do not. Reliability tables are persisted so the conclusion can be audited
without a GPU.

Run from the repo root on Windows:
    $env:PYTHONIOENCODING='utf-8'; $env:PYTHONUTF8='1'
    .\code\scripts\venv\Scripts\python.exe .\tools\falsify_effective_prior.py
"""
import importlib.util as ilu
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
STEP2 = REPO / "code" / "Step_2"
EVAL_DIR = REPO / "synthetic_dataset" / "evaluation_data"
OUT_DIR = REPO / "synthetic_dataset" / "results" / "efficiency" / "scores_synthetic"
SUMMARY = REPO / "tools" / "finding3_falsifier_measurement.json"

CANON = {
    "baseline": EVAL_DIR / "predicted_labels_baseline_utt_b1.json",
    "hubert": EVAL_DIR / "predicted_labels_hubert_binary_utt.json",
}
N_ECE_BINS = 15

# Analytic predictions, recomputed at run time from the training constants below.
PI_TRAIN_EXPECTED = 0.300038   # measured over train_metadata.json, asserted in main()


def require_cuda():
    """Fail closed rather than silently produce CPU numbers.

    These values are destined for the manuscript and for a VERIFIED-BY-EXECUTION
    upgrade in techContext.md. CPU and CUDA differ in the last decimal places, and
    an artifact matching on every recorded condition but differing by float noise is
    the referent ambiguity that has generated false findings on this project before.
    """
    try:
        import torch
    except Exception as e:
        sys.exit(f"ABORT: torch not importable ({e}). Run this with "
                 f"code\\scripts\\venv\\Scripts\\python.exe on Windows.")
    if not (torch.cuda.is_available() and torch.cuda.device_count() > 0):
        sys.exit("ABORT: no CUDA device. The control compares against canonical CUDA "
                 "dumps token for token; run this on the Windows box, not under WSL.")
    return f"cuda:{torch.cuda.current_device()} ({torch.cuda.get_device_name(0)})"


def load_canonical(path):
    """Canonical dumps come in both shapes: stamped dict, or pre-2026-08-14 bare list."""
    obj = json.load(open(path, encoding="utf-8"))
    recs = obj["records"] if isinstance(obj, dict) else obj
    prov = obj.get("_provenance") if isinstance(obj, dict) else None
    return recs, prov


def deweight(q, pi_e, pi_t):
    """Shift a posterior from an embedded prior pi_e to a target prior pi_t.

    Identical in form to the prior correction in 03_calibrate_floor.py, so the two
    cannot drift apart. Strictly monotone in q; at pi_e == pi_t it is the identity.
    """
    q = np.asarray(q, dtype=np.float64)
    se = q * (pi_t / pi_e)
    sc = (1.0 - q) * ((1.0 - pi_t) / (1.0 - pi_e))
    return se / (se + sc)


def solve_pi_mean(q, pi_t, lo=1e-6, hi=1.0 - 1e-6):
    """Find pi_e with mean(deweight(q, pi_e)) == pi_t.

    mean(deweight(.)) is strictly decreasing in pi_e (a larger assumed prior is
    divided out harder), so bisection is safe and the root is unique.
    """
    f = lambda pe: float(deweight(q, pe, pi_t).mean()) - pi_t
    if f(lo) < 0 or f(hi) > 0:
        return None  # root outside the open interval; caller reports it as such
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def solve_pi_ml(q, y, pi_t):
    """Maximum-likelihood prior shift: the pi_e whose deweighted scores best predict y.

    Coarse grid then golden-section refinement -- the likelihood is smooth and
    unimodal in pi_e here, and a grid alone would quantise the answer at exactly the
    resolution the conclusion turns on.
    """
    y = np.asarray(y, dtype=np.float64)
    eps = 1e-12

    def nll(pe):
        p = np.clip(deweight(q, pe, pi_t), eps, 1 - eps)
        return -float(np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))

    grid = np.linspace(0.02, 0.98, 97)
    lo_i = int(np.argmin([nll(g) for g in grid]))
    a = grid[max(lo_i - 1, 0)]
    b = grid[min(lo_i + 1, len(grid) - 1)]
    gr = (np.sqrt(5) - 1) / 2
    c, d = b - gr * (b - a), a + gr * (b - a)
    for _ in range(120):
        if nll(c) < nll(d):
            b, d = d, c
            c = b - gr * (b - a)
        else:
            a, c = c, d
            d = a + gr * (b - a)
    pe = 0.5 * (a + b)
    return float(pe), nll(pe)


def ece(p, y, n_bins=N_ECE_BINS):
    """Expected calibration error, equal-width bins, gap weighted by bin mass.

    Returns the per-bin table too, so the printed scalar can be audited without a
    re-run -- the same contract as recover_scores.py.
    """
    p = np.asarray(p, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    total, table = 0.0, []
    for i in range(n_bins):
        lo, hi = edges[i], edges[i + 1]
        m = (p > lo) & (p <= hi) if i else (p >= lo) & (p <= hi)
        n = int(m.sum())
        if not n:
            table.append({"bin": [float(lo), float(hi)], "n": 0})
            continue
        conf, acc = float(p[m].mean()), float(y[m].mean())
        total += (n / len(p)) * abs(acc - conf)
        table.append({"bin": [float(lo), float(hi)], "n": n,
                      "mean_confidence": conf, "empirical_rate": acc,
                      "gap": float(acc - conf)})
    return float(total), table


def brier(p, y):
    p = np.asarray(p, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    return float(np.mean((p - y) ** 2))


# ---------------------------------------------------------------------------
# Scorers. Each mirrors the CANONICAL synthetic-test path for its model and is
# validated by the token-for-token control, not by inspection.
# ---------------------------------------------------------------------------

def scores_baseline():
    """CNN-LSTM over precomputed features, batch 1 -- the path of Step_2/09.

    Deliberately NOT Step_4/03's `scores_baseline`, which recomputes features from
    audio via Step_3's real-LATIC front end. That is a different computation on the
    synthetic split and would not be the published referent.

    Batch 1 only: `collate_fn_pad` zero-pads with no length mask and the LSTM is
    bidirectional, so batch composition is part of the result. Batch 1 is the
    padding-free basis (602 of 24,965 tokens change verdict at batch 32).
    """
    import torch
    import torch.nn.functional as F
    from torch.utils.data import DataLoader

    spec = ilu.spec_from_file_location("basemod", STEP2 / "01_train_baseline_model.py")
    B = ilu.module_from_spec(spec)
    spec.loader.exec_module(B)

    # Reuse Step_2/09's admission rule rather than restating it: a second copy is
    # exactly how the utterance index drifts out of sync with the Dataset.
    spec9 = ilu.spec_from_file_location("dump9", STEP2 / "09_dump_baseline_predictions.py")
    D9 = ilu.module_from_spec(spec9)
    spec9.loader.exec_module(D9)
    index = D9.utterance_index("test")

    dev = torch.device("cuda")
    scaler = B.GlobalScaler()
    with open(B.METADATA_DIR / "train_metadata.json", encoding="utf-8") as f:
        scaler.fit(B.FEATURE_DIR / "train", json.load(f))

    dataset = B.ToneErrorDataset("test", scaler=scaler)
    if len(dataset) != len(index):
        sys.exit(f"ABORT: index rebuild disagrees with the Dataset "
                 f"({len(index)} vs {len(dataset)}); the admission rule has drifted.")
    loader = DataLoader(dataset, batch_size=1, shuffle=False, collate_fn=B.collate_fn_pad)

    ckpt = B.MODEL_DIR / "best_model.pt"
    model = B.CNN_LSTM_Baseline(input_dim=B.INPUT_DIM, hidden_dim=B.HIDDEN_DIM).to(dev)
    model.load_state_dict(torch.load(ckpt, map_location=dev))
    model.eval()

    p_flat, pred_flat = [], []
    with torch.no_grad():
        for features, labels in loader:
            if features is None:
                continue
            logits = model(features.to(dev)).view(-1, 2)
            valid = labels.view(-1).to(dev) != -100
            lg = logits[valid]
            # argmax on the LOGITS, exactly as Step_2/09 derives pred_binary, so the
            # control compares like with like including tie handling.
            pred_flat.extend(torch.argmax(lg, dim=1).cpu().numpy().tolist())
            p_flat.extend(F.softmax(lg, dim=-1)[:, 1].double().cpu().numpy().tolist())
    return np.array(p_flat), np.array(pred_flat, dtype=np.int64), index, ckpt


def scores_hubert():
    """LoRA-HuBERT-Binary, batch 1, sequential -- the path of Step_2/07 run_hubert.

    Replicates that predict pass (same collate, same TrainingArguments including
    fp16, same adapter wrapping) and keeps the logits it discards. Batch 1 is
    mandatory: the saved feature extractor sets return_attention_mask=false, so
    forward() falls back to frame_lens = padded T and syllable pooling smears across
    padding at any larger batch.
    """
    import torch
    import torch.nn.functional as F
    from transformers import Wav2Vec2FeatureExtractor, TrainingArguments, Trainer
    from peft import PeftModel

    spec7 = ilu.spec_from_file_location("redecode", STEP2 / "07_redecode_predictions.py")
    R7 = ilu.module_from_spec(spec7)
    spec7.loader.exec_module(R7)

    spec3 = ilu.spec_from_file_location("train_hubert", STEP2 / "03_train_hubert.py")
    H = ilu.module_from_spec(spec3)
    sys.modules["train_hubert"] = H
    spec3.loader.exec_module(H)

    MODEL_NAME = "TencentGameMate/chinese-hubert-base"
    fe = Wav2Vec2FeatureExtractor.from_pretrained(MODEL_NAME)
    meta = R7.load_test_metadata()

    expected_rows, rows = [], []
    for m in meta:
        ref, prod = R7.as_int_tones(m["ref_tones"]), R7.as_int_tones(m["prod_tones"])
        labels = [int(r != p) for r, p in zip(ref, prod)]
        expected_rows.append(labels)
        rows.append({"audio_path": str(R7.BASE_DIR / m["audio_path"]),
                     "labels": labels, "n_syllables": len(labels)})

    missing = [r["audio_path"] for r in rows if not Path(r["audio_path"]).exists()]
    if missing:
        sys.exit(f"ABORT: {len(missing)} test audio files not found, e.g. {missing[0]}")

    # No `datasets.map`, no pool, no pickling -- see _HubertEvalDataset's docstring.
    ds = _HubertEvalDataset(rows, fe, R7.TARGET_SAMPLING_RATE)
    collate = _HubertCollator(fe)

    ckpt = R7.MODELS_DIR / "lora_hubert_binary" / "final_best"
    model = H.HubertBinaryClassifier(MODEL_NAME)
    model = PeftModel.from_pretrained(model, str(ckpt))
    model.eval()

    args = TrainingArguments(
        output_dir=str(R7.BASE_DIR / "synthetic_dataset" / "models" / "_falsifier_tmp"),
        per_device_eval_batch_size=1, dataloader_num_workers=0,
        group_by_length=False, report_to="none", seed=42,
        # Deliberate deviation from 07, and the ONLY one. 07 passes a
        # `datasets.Dataset`, so Trainer strips unused COLUMNS from the arrow table;
        # a plain map-style dataset takes the other branch and wraps the collator in
        # RemoveColumnsCollator, which drops dict keys by inspecting the model's
        # forward signature. Under a PEFT wrapper that signature is (*args, **kwargs)
        # and resolves correctly only because modern transformers special-cases
        # `get_base_model()` -- a version-dependent behaviour this run must not
        # depend on. Disabling removal keeps all three keys (input_values, labels,
        # n_syllables), which is what both branches produce anyway, so it cannot
        # change a number; it only removes a crash mode.
        remove_unused_columns=False,
        fp16=torch.cuda.is_available())
    if args.dataloader_num_workers != 0:
        sys.exit("ABORT: dataloader_num_workers must be 0. Any worker process would "
                 "re-import the path-loaded `redecode` module by name and die on "
                 "Windows spawn -- the failure this scorer was rewritten to avoid.")
    trainer = Trainer(model=model, args=args, data_collator=collate, tokenizer=fe)

    out = trainer.predict(ds)
    R7.verify_order(out.label_ids, expected_rows, "hubert")

    logits = torch.tensor(np.asarray(out.predictions, dtype=np.float32))
    probs = F.softmax(logits, dim=-1)[..., 1].double().numpy()
    preds = np.argmax(np.asarray(out.predictions), axis=-1)

    p_flat, pred_flat, index = [], [], []
    for i, m in enumerate(meta):
        ref = R7.as_int_tones(m["ref_tones"])
        n = len(ref)
        index.append({"id": m["id"], "ref_tones": ref,
                      "prod_tones": R7.as_int_tones(m["prod_tones"])})
        p_flat.extend(probs[i][:n].tolist())
        pred_flat.extend(int(x) for x in preds[i][:n])
    return np.array(p_flat), np.array(pred_flat, dtype=np.int64), index, ckpt


class _HubertEvalDataset:
    """Lazy, in-process feature preparation for the HuBERT eval pass.

    MODULE-LEVEL AND CLOSURE-FREE ON PURPOSE. The first version of this script used
    `datasets.Dataset.map(prepare, num_proc=1)`, where `prepare` closed over the
    feature extractor and over a constant from `07_redecode_predictions.py` -- which
    is loaded BY FILE PATH under the module name `redecode`. `datasets` pickles the
    mapped function with dill; on Windows (spawn, not fork) the worker re-imports by
    NAME and dies with `ModuleNotFoundError: No module named 'redecode'`, even at
    num_proc=1, because the fallback to a pool happens when the function is not
    picklable in-process.

    Registering `sys.modules['redecode']` would not fix it: a spawned interpreter
    starts clean and re-runs the import machinery, so the injected entry is not
    there. The fix is to need no subprocess at all. This class holds only picklable
    plain data, loads one utterance at a time in `__getitem__`, and is consumed with
    `dataloader_num_workers=0`, so nothing is ever serialised.

    Equivalent to 07's `.map` step by construction: same `librosa.load` at the same
    rate, same feature-extractor call, same field names. Arrow round-tripped its
    float32 arrays through Python floats and back to float32 tensors; this hands the
    float32 array straight to `fe.pad`, which produces the same tensor. The
    token-for-token control is what proves it rather than this note.
    """

    def __init__(self, rows, feature_extractor, sampling_rate):
        self.rows = rows
        self.fe = feature_extractor
        self.sr = sampling_rate

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        import librosa
        r = self.rows[i]
        wav, _ = librosa.load(r["audio_path"], sr=self.sr)
        iv = self.fe(wav, sampling_rate=self.sr).input_values[0]
        return {"input_values": iv, "labels": r["labels"], "n_syllables": r["n_syllables"]}


class _HubertCollator:
    """Byte-for-byte the collate in 07's run_hubert, as a closure-free callable.

    Kept a class rather than a nested function for the same reason as the dataset
    above: with num_workers=0 it is never pickled, and if that ever changes it will
    still survive spawn.
    """

    def __init__(self, feature_extractor):
        self.fe = feature_extractor

    def __call__(self, features):
        import torch
        inputs = [{"input_values": f["input_values"]} for f in features]
        audio_lens = torch.tensor([len(f["input_values"]) for f in features],
                                  dtype=torch.long)
        batch = self.fe.pad(inputs, padding=True, return_tensors="pt")
        batch["audio_lens"] = audio_lens
        maxN = max(len(f["labels"]) for f in features)
        labels = torch.full((len(features), maxN), -100, dtype=torch.long)
        for i, f in enumerate(features):
            labels[i, : len(f["labels"])] = torch.tensor(f["labels"], dtype=torch.long)
        batch["labels"] = labels
        batch["n_syllables"] = torch.tensor([f["n_syllables"] for f in features],
                                            dtype=torch.long)
        return batch


def self_test():
    """Validate the estimators against closed-form fixtures. No GPU, no checkpoints.

    A measurement instrument that has only ever been pointed at the real data has
    not been validated -- it has been used. These fixtures construct scores whose
    embedded prior is KNOWN by construction and check that each estimator recovers
    it, in BOTH directions: a network at the weighted-CE optimum (pi_e = 0.50) and a
    network calibrated to the true posterior (pi_e = pi_true). An estimator that
    only fires on the case we expect could not distinguish the two.
    """
    rng = np.random.default_rng(20260822)
    pi_t = 0.30
    n = 400_000
    fails = []

    def chk(name, got, want, tol):
        ok = got is not None and abs(got - want) <= tol
        print(f"  {'PASS' if ok else 'FAIL'}  {name:44s} got={got if got is None else round(got, 6)} want={want} tol={tol}")
        if not ok:
            fails.append(name)

    # A heterogeneous true posterior with mean exactly pi_t, spread wide enough that
    # Jensen actually bites -- a near-constant r would make the test vacuous.
    r = rng.beta(0.6, 0.6 * (1 - pi_t) / pi_t, size=n)
    r = np.clip(r * (pi_t / r.mean()), 1e-9, 1 - 1e-9)
    y = (rng.random(n) < r).astype(np.int64)

    # --- case A: the network sits at the weighted-CE optimum, pi_e = 0.50 --------
    q_A = deweight(r, pi_t, 0.50)          # shift the TRUE posterior up to prior 0.50
    print(f"\ncase A -- embedded prior 0.50 by construction "
          f"(mean r={r.mean():.4f}, mean q={q_A.mean():.4f})")
    # Jensen is a strict inequality here, not an equality -- check the DIRECTION and
    # record the size, because that shortfall is exactly the undecidable middle the
    # raw mean suffers from on the real data.
    shortfall = 0.50 - float(q_A.mean())
    ok_j = shortfall > 0
    print(f"  {'PASS' if ok_j else 'FAIL'}  {'A mean q lies BELOW 0.50 (Jensen, concave)':44s} "
          f"mean={q_A.mean():.6f} shortfall={shortfall:.6f}")
    if not ok_j:
        fails.append("A Jensen direction")
    chk("A pi_eff_hat_mean recovers 0.50", solve_pi_mean(q_A, pi_t), 0.50, 1e-6)
    chk("A pi_eff_hat_ml   recovers 0.50", solve_pi_ml(q_A, y, pi_t)[0], 0.50, 0.02)
    chk("A deweight at 0.50 inverts to r", float(np.abs(deweight(q_A, 0.50, pi_t) - r).max()),
        0.0, 1e-9)

    # --- case B: the network is calibrated to the true posterior, pi_e = pi_true --
    q_B = r.copy()
    print(f"\ncase B -- embedded prior {pi_t} by construction (mean q={q_B.mean():.4f})")
    chk("B pi_eff_hat_mean recovers pi_true", solve_pi_mean(q_B, pi_t), pi_t, 1e-6)
    chk("B pi_eff_hat_ml   recovers pi_true", solve_pi_ml(q_B, y, pi_t)[0], pi_t, 0.02)
    chk("B mean q equals pi_true", float(q_B.mean()), pi_t, 1e-6)

    # --- ECE / Brier sanity on a perfectly calibrated score ----------------------
    e_cal, _ = ece(r, y)
    chk("perfectly calibrated ECE is ~0", e_cal, 0.0, 5e-3)
    chk("Brier equals E[r(1-r)] for calibrated r", brier(r, y),
        float(np.mean(r * (1 - r))), 5e-3)

    # --- the estimators must DISAGREE across the two cases ----------------------
    sep = abs(solve_pi_mean(q_A, pi_t) - solve_pi_mean(q_B, pi_t))
    print(f"\n  separation between case A and case B on pi_eff_hat_mean: {sep:.4f}")
    if sep < 0.15:
        fails.append("A/B separation")
        print("  FAIL  estimator cannot distinguish the two hypotheses")
    else:
        print("  PASS  estimator distinguishes the two hypotheses")

    # The ML estimator is the SAME estimator, not a second opinion -- assert the
    # identity so nobody later reads their agreement as corroboration. Here pi_t is
    # passed as the exact empirical mean of y, which is the condition that makes them
    # coincide (in the fixtures above y was sampled, so they differ by sampling noise).
    pi_y = float(y.mean())
    id_gap = abs(solve_pi_mean(q_A, pi_y) - solve_pi_ml(q_A, y, pi_y)[0])
    ok_id = id_gap < 1e-5
    print(f"  {'PASS' if ok_id else 'FAIL'}  pi_hat_ml IS pi_hat_mean when pi_t = mean(y) "
          f"(gap {id_gap:.2e}) -- not independent evidence")
    if not ok_id:
        fails.append("ML/mean identity")

    fails += _self_test_plumbing()
    print("\n" + ("SELF-TEST PASS" if not fails else f"SELF-TEST FAIL: {fails}"))
    return 1 if fails else 0


def _self_test_plumbing():
    """Exercise the HuBERT data path that crashed, without librosa or a GPU.

    The 2026-08-22 failure was not in the mathematics -- it was that the eval feed
    spawned a worker process. These checks cover the two structural properties the
    rewrite depends on: that a duck-typed map-style dataset is accepted by DataLoader
    at num_workers=0, and that the closure-free collator pads and masks exactly as
    07's nested one did. Neither was covered before, which is why the break reached
    the user's GPU run.
    """
    fails = []
    try:
        import torch
        from torch.utils.data import DataLoader
    except Exception as e:
        print(f"\nplumbing: SKIP (torch unavailable: {e})")
        return []

    print("\nplumbing checks (no librosa, no GPU)")

    class _StubFE:
        """Minimal stand-in for Wav2Vec2FeatureExtractor.pad: right-pad with zeros."""
        def pad(self, inputs, padding=True, return_tensors="pt"):
            m = max(len(f["input_values"]) for f in inputs)
            out = torch.zeros(len(inputs), m, dtype=torch.float32)
            for i, f in enumerate(inputs):
                v = torch.as_tensor(np.asarray(f["input_values"], dtype=np.float32))
                out[i, : len(v)] = v
            return {"input_values": out}

    feats = [
        {"input_values": np.arange(5, dtype=np.float32), "labels": [1, 0], "n_syllables": 2},
        {"input_values": np.arange(3, dtype=np.float32), "labels": [0, 1, 1], "n_syllables": 3},
    ]
    batch = _HubertCollator(_StubFE())(feats)

    def chk(name, cond):
        print(f"  {'PASS' if cond else 'FAIL'}  {name}")
        if not cond:
            fails.append(name)

    chk("collator pads audio to the longest item", tuple(batch["input_values"].shape) == (2, 5))
    chk("collator records TRUE pre-pad audio_lens",
        batch["audio_lens"].tolist() == [5, 3])
    chk("collator pads labels with -100, not 0",
        batch["labels"].tolist() == [[1, 0, -100], [0, 1, 1]])
    chk("collator carries n_syllables", batch["n_syllables"].tolist() == [2, 3])
    chk("collator is closure-free (no __closure__)",
        getattr(_HubertCollator.__call__, "__closure__", None) is None)

    # The duck-typed dataset must be accepted as map-style by DataLoader. This is the
    # exact structural change: 07 handed Trainer a datasets.Dataset, this hands it a
    # plain object with __len__/__getitem__.
    class _StubDS(_HubertEvalDataset):
        def __getitem__(self, i):        # bypass librosa; the plumbing is the subject
            return {"input_values": np.zeros(4 + i, dtype=np.float32),
                    "labels": self.rows[i]["labels"],
                    "n_syllables": self.rows[i]["n_syllables"]}

    ds = _StubDS([{"audio_path": "x", "labels": [1], "n_syllables": 1},
                  {"audio_path": "y", "labels": [0, 1], "n_syllables": 2}],
                 _StubFE(), 16000)
    chk("dataset reports __len__", len(ds) == 2)
    dl = DataLoader(ds, batch_size=1, shuffle=False, num_workers=0,
                    collate_fn=_HubertCollator(_StubFE()))
    got = list(dl)
    chk("DataLoader accepts the duck-typed dataset at num_workers=0", len(got) == 2)
    chk("batch 1 means no cross-utterance padding",
        all(b["input_values"].shape[0] == 1 for b in got))
    chk("sequential order preserved (shuffle=False)",
        [int(b["n_syllables"][0]) for b in got] == [1, 2])
    return fails


def main():
    if "--self-test" in sys.argv:
        sys.exit(self_test())
    dev = require_cuda()
    print(f"device : {dev}")
    print(f"scores : {OUT_DIR}")
    print(f"summary: {SUMMARY}\n")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(REPO / "code"))
    import provenance

    # --- the analytic predictions, recomputed from the training constants --------
    meta_train = json.load(open(REPO / "synthetic_dataset" / "metadata"
                                / "train_metadata.json", encoding="utf-8"))
    ntr = etr = 0
    for s in meta_train:
        ref = [int(t) if str(t).isdigit() else 5 for t in s.get("ref_tones", [])]
        prod = [int(t) if str(t).isdigit() else 5 for t in s.get("prod_tones", [])]
        if not ref or len(ref) != len(prod):
            continue
        ntr += len(ref)
        etr += sum(int(a != b) for a, b in zip(ref, prod))
    pi_train = etr / ntr
    if abs(pi_train - PI_TRAIN_EXPECTED) > 5e-6:
        sys.exit(f"ABORT: train TER {pi_train:.6f} != expected {PI_TRAIN_EXPECTED}. "
                 f"The training corpus has moved; the analytic pi_eff below would "
                 f"describe a different experiment.")
    w_ratio_base = (ntr - etr) / etr                    # Step_2/01 lines 159-160
    pi_eff_base = w_ratio_base * pi_train / (w_ratio_base * pi_train + (1 - pi_train))
    pi_eff_hub = 2.33 * pi_train / (2.33 * pi_train + 1.0 * (1 - pi_train))
    print(f"train TER            : {pi_train:.6f}  ({etr:,}/{ntr:,})")
    print(f"analytic pi_eff base : {pi_eff_base:.6f}   (inverse-frequency -> exactly 1/2)")
    print(f"analytic pi_eff hub  : {pi_eff_hub:.6f}   (w=1.0/2.33)\n")
    predicted = {"baseline": pi_eff_base, "hubert": pi_eff_hub}

    results = {}
    for model, scorer in (("baseline", scores_baseline), ("hubert", scores_hubert)):
        print(f"\n=== {model} : scoring the synthetic test split ===", flush=True)
        p_err, pred, index, ckpt = scorer()

        y_true = np.array([int(a != b) for u in index
                           for a, b in zip(u["ref_tones"], u["prod_tones"])], dtype=np.int64)
        if not (len(p_err) == len(pred) == len(y_true)):
            sys.exit(f"ABORT: {model} length mismatch p={len(p_err)} pred={len(pred)} "
                     f"y={len(y_true)}.")

        # --- CONTROL: token-for-token against the canonical dump ------------------
        canon_recs, canon_prov = load_canonical(CANON[model])
        canon_pred = np.array([v for r in canon_recs for v in r["pred_binary"]], dtype=np.int64)
        canon_ids = [r["id"] for r in canon_recs]
        if canon_ids != [u["id"] for u in index]:
            sys.exit(f"ABORT: {model} utterance order differs from "
                     f"{CANON[model].name}; the referent has moved.")
        if len(canon_pred) != len(pred):
            sys.exit(f"ABORT: {model} token count {len(pred)} vs canonical "
                     f"{len(canon_pred)}; different token population.")
        n_dis = int((canon_pred != pred).sum())
        if n_dis:
            where = np.flatnonzero(canon_pred != pred)[:5].tolist()
            sys.exit(f"ABORT: {model} disagrees with {CANON[model].name} on {n_dis} of "
                     f"{len(pred)} tokens (first at flat positions {where}). This run is "
                     f"NOT reproducing the published predictions; do NOT report these "
                     f"numbers.")
        print(f"  CONTROL PASS: {len(pred):,}/{len(pred):,} tokens identical to "
              f"{CANON[model].name}")

        pi_t = float(y_true.mean())
        mean_p = float(p_err.mean())

        pi_mean = solve_pi_mean(p_err, pi_t)
        pi_ml, nll_ml = solve_pi_ml(p_err, y_true, pi_t)

        ece_raw, tbl_raw = ece(p_err, y_true)
        ece_at_030, _ = ece(deweight(p_err, 0.30, pi_t), y_true)
        ece_at_pieff, _ = ece(deweight(p_err, predicted[model], pi_t), y_true)

        row = {
            "model": model,
            "split": "synthetic test",
            "n_tokens": int(len(y_true)),
            "n_utterances": len(index),
            "batch_size": 1,
            "control": f"hard predictions identical to {CANON[model].name} on all "
                       f"{len(pred):,} tokens",
            "pi_true_test": pi_t,
            "pi_train": pi_train,
            # --- the statistic the falsifier is specified on ---------------------
            "mean_predicted_p": mean_p,
            "median_predicted_p": float(np.median(p_err)),
            "flag_rate_at_0.5": float((pred == 1).mean()),
            # --- estimators that invert the Jensen distortion ---------------------
            "pi_eff_analytic": predicted[model],
            "pi_eff_hat_mean": pi_mean,
            "pi_eff_hat_ml": pi_ml,
            "ml_nll": nll_ml,
            # --- calibration under each candidate prior ---------------------------
            "ece_raw": ece_raw,
            "ece_deweighted_at_0.30": ece_at_030,
            "ece_deweighted_at_pi_eff": ece_at_pieff,
            "brier_raw": brier(p_err, y_true),
            "brier_deweighted_at_0.30": brier(deweight(p_err, 0.30, pi_t), y_true),
            "brier_deweighted_at_pi_eff": brier(deweight(p_err, predicted[model], pi_t), y_true),
        }
        results[model] = row
        print(json.dumps(row, indent=2))

        provenance.write_results(
            OUT_DIR / f"scores_synthetic_{model}.json",
            {"model": model, "split": "test",
             "p_err": [float(x) for x in p_err],
             "y_true": [int(x) for x in y_true],
             "pred_binary": [int(x) for x in pred],
             "metrics": row, "ece_bins_raw": tbl_raw},
            script=__file__, model=model, checkpoint=ckpt,
            batch_size=1, group_by_length=False,
            split="synthetic test",
            purpose=("Finding 3 falsifier: recover the posteriors on the SYNTHETIC "
                     "test split and measure the prior the network embeds, against "
                     "the analytic pi_eff from weighted-CE."),
            sampler_note="shuffle=False, batch 1: no padding, so batch composition "
                         "cannot move these scores.",
            seed_note="no seed: inference is deterministic and the split is fixed.")

    # --- git-tracked summary (synthetic_dataset/ is not committed) ---------------
    provenance.write_results(
        SUMMARY,
        {"purpose": "Finding 3 falsifier, measured on the synthetic test split.",
         "falsifier_as_recorded": "mean predicted error probability ~0.30 rather than "
                                  "~0.50 would show the network embeds the corpus rate, "
                                  "not the weighted-CE effective prior.",
         "why_not_the_real_folds": "a mean predicted probability is a functional of the "
                                   "input distribution; the LOSO folds are real speech "
                                   "under the domain shift the paper studies, so only "
                                   "the synthetic split isolates the embedded prior.",
         "jensen_caveat": "under the weighted-CE optimum the per-token map r -> "
                          "w1 r/(w1 r + w0(1-r)) is concave, so E[p] <= 0.50 with "
                          "equality only for constant r. The mean is therefore a lower "
                          "bound on the embedded prior; pi_eff_hat_mean and "
                          "pi_eff_hat_ml invert the distortion.",
         "per_model": results, "train_ter": pi_train, "ece_bins": N_ECE_BINS},
        script=__file__, model="both", checkpoint=None,
        batch_size=1, group_by_length=False,
        purpose="git-tracked summary of the Finding 3 falsifier measurement",
        sampler_note="inference only; see the per-model artifacts for the scores.",
        seed_note="no seed: inference is deterministic.")

    print("\n" + "=" * 78)
    print(f"{'model':10s} {'mean p':>8s} {'pi_true':>8s} {'pi_analytic':>12s} "
          f"{'pi_hat_mean':>12s} {'pi_hat_ml':>10s}")
    for m, r in results.items():
        pm = r["pi_eff_hat_mean"]
        print(f"{m:10s} {r['mean_predicted_p']:8.4f} {r['pi_true_test']:8.4f} "
              f"{r['pi_eff_analytic']:12.4f} "
              f"{(f'{pm:.4f}' if pm is not None else 'no root'):>12s} "
              f"{r['pi_eff_hat_ml']:10.4f}")
    print("=" * 78)
    print("\nSend tools/finding3_falsifier_measurement.json back to the WSL session.")


if __name__ == "__main__":
    main()
