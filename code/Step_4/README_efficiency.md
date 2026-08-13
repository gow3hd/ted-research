# Step 4 — Label-efficiency experiment ("found & addressed")

Turns the paper's negative result into a fix: **synthetic pretraining + a little real data >> synthetic-only or real-only.** LATIC has 4 speakers, so we use leave-one-speaker-out (LOSO) and sweep how much real fine-tune data we draw from the other 3.

Three conditions per model (CNN-LSTM baseline, LoRA-HuBERT-Binary):
- `synthetic_only` — your current zero-shot collapse (reference line)
- `finetune` — synthetic-pretrained, then fine-tuned on N real utterances
- `scratch` — same N real utterances, no synthetic pretraining (isolates pretraining value)

**Always run from this folder** (`scripts/Step_4`) with your venv active, so `import latic_split` resolves.

```powershell
cd "D:\Study\Backup of research\TED_Project_Submission\scripts\Step_4"
..\venv\Scripts\activate
```

## 0. Sanity + smoke test (do this FIRST — catches errors before the sweep)
```powershell
python latic_split.py                                   # prints the 4 speakers + a demo split
python 01_ft_baseline.py --test-spk 0013 --mode synthetic_only
python 01_ft_baseline.py --test-spk 0013 --mode finetune --n-finetune 100 --seed 42
python 02_ft_hubert.py  --test-spk 0013 --mode synthetic_only     # HuBERT: most likely to need a fix
python 02_ft_hubert.py  --test-spk 0013 --mode finetune --n-finetune 100 --seed 42
```
If 02 throws a traceback, paste me the last ~20 lines — the two fragile spots are flagged in the file.

## 1. Baseline sweep (fast — run the full grid)
```powershell
foreach ($spk in '0010','0011','0012','0013') {
  python 01_ft_baseline.py --test-spk $spk --mode synthetic_only
  foreach ($n in 100,200,400,800) {
    foreach ($s in 42,123) {
      python 01_ft_baseline.py --test-spk $spk --mode finetune --n-finetune $n --seed $s
      python 01_ft_baseline.py --test-spk $spk --mode scratch  --n-finetune $n --seed $s
    }
  }
}
```

## 2. HuBERT sweep (expensive — start reduced, expand if the trend is clear)
```powershell
foreach ($spk in '0010','0011','0012','0013') {
  python 02_ft_hubert.py --test-spk $spk --mode synthetic_only
  foreach ($n in 200,800) {
    python 02_ft_hubert.py --test-spk $spk --mode finetune --n-finetune $n --seed 42
    python 02_ft_hubert.py --test-spk $spk --mode scratch  --n-finetune $n --seed 42
  }
}
```

## 3. Calibration floor (Option D — cheap baseline you beat)
```powershell
foreach ($spk in '0010','0011','0012','0013') { python 03_calibrate_floor.py --test-spk $spk }
```

## 4. Aggregate → the figure + table
```powershell
python 04_aggregate_efficiency.py
```
Produces `synthetic_dataset/results/efficiency/aggregate_efficiency.json` and `data_efficiency_curve.png`. **Send me both** and I'll write the new results section + figure into the manuscript.

### What "success" looks like
The `finetune` curve sits well above both the `synthetic_only` line and the `scratch` curve in the low-data regime (e.g., 100–400 real utterances), and clears the majority-class null (~0.48). That gap is the contribution.
