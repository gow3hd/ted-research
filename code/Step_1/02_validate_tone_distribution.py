import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg') # Fix for Windows hang
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from collections import defaultdict
from scipy.stats import chisquare
import sys

# ==============================================================================
# CONFIGURATION
# ==============================================================================

SCRIPT_DIR = Path(__file__).resolve().parent
# Go up TWO levels to Project Root
BASE_DIR = SCRIPT_DIR.parent.parent

METADATA_DIR = BASE_DIR / "synthetic_dataset" / "metadata"
TONE_CONFUSION_PATH = BASE_DIR / "synthetic_dataset" / "tone_confusion_matrix.json"
OUTPUT_DIR = BASE_DIR / "synthetic_dataset" / "validation_plots"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==============================================================================
# LOAD DATA
# ==============================================================================

def main():
    print("="*70)
    print("SYNTHETIC TONE DISTRIBUTION VALIDATION")
    print("="*70)

    # 1. Load Synthetic Metadata
    print("\n📥 Loading synthetic metadata...")
    all_metadata_path = METADATA_DIR / "all_metadata.json"

    if not all_metadata_path.exists():
        print(f"❌ Metadata not found: {all_metadata_path}")
        sys.exit(1)

    with open(all_metadata_path, 'r', encoding='utf-8') as f:
        synthetic_metadata = json.load(f)

    print(f"✅ Loaded {len(synthetic_metadata)} synthetic samples")

    # 2. Load LATIC Confusion Matrix (Ground Truth Target)
    print("\n📥 Loading LATIC confusion matrix...")
    if not TONE_CONFUSION_PATH.exists():
        print(f"❌ Confusion matrix not found: {TONE_CONFUSION_PATH}")
        sys.exit(1)

    with open(TONE_CONFUSION_PATH, 'r', encoding='utf-8') as f:
        latic_confusion_raw = json.load(f)

    # Convert keys to integers
    latic_confusion = {
        int(k): {int(kk): vv for kk, vv in v.items()}
        for k, v in latic_confusion_raw.items()
    }
    print(f"✅ Loaded LATIC confusion matrix")

    # ==============================================================================
    # COMPUTE SYNTHETIC CONFUSION MATRIX
    # ==============================================================================

    print("\n🔍 Computing synthetic tone confusion matrix...")

    # Counts: counts[intended][produced]
    synth_counts = defaultdict(lambda: defaultdict(int))
    total_pairs = 0

    # FIX: Use 'ref_tones' and 'prod_tones' directly.
    # This avoids the KeyError and ensures we count correct tones too.
    for sample in synthetic_metadata:
        ref = sample.get('ref_tones', [])
        prod = sample.get('prod_tones', [])
        
        # Ensure same length
        min_len = min(len(ref), len(prod))
        
        for i in range(min_len):
            r = ref[i]
            p = prod[i]
            
            # Filter out non-tone integers (just in case)
            if isinstance(r, int) and isinstance(p, int) and 1 <= r <= 5 and 1 <= p <= 5:
                synth_counts[r][p] += 1
                total_pairs += 1

    print(f"✅ Analyzed {total_pairs} tone pairs.")

    # Normalize to Probabilities
    synthetic_confusion = {}
    
    for intended in [1, 2, 3, 4, 5]:
        total_instances = sum(synth_counts[intended].values())
        
        if total_instances == 0:
            synthetic_confusion[intended] = {t: 0.0 for t in [1,2,3,4,5]}
            continue
            
        row_probs = {}
        for produced in [1, 2, 3, 4, 5]:
            prob = synth_counts[intended][produced] / total_instances
            row_probs[produced] = prob
            
        synthetic_confusion[intended] = row_probs

    # ==============================================================================
    # STATISTICAL COMPARISON & PRINTING
    # ==============================================================================

    print("\n" + "="*70)
    print("TONE CONFUSION MATRIX COMPARISON")
    print("="*70)
    print(f"{'Tone':<6} | {'Prod':<6} | {'LATIC %':<10} | {'Synth %':<10} | {'Diff':<10}")
    print("-" * 55)

    chi_square_results = []

    for intended in [1, 2, 3, 4, 5]:
        # Data for Chi-Square
        observed = [] # Synthetic counts
        expected_probs = [] # LATIC probabilities
        
        total_synth_for_tone = sum(synth_counts[intended].values())

        for produced in [1, 2, 3, 4, 5]:
            latic_prob = latic_confusion.get(intended, {}).get(produced, 0.0)
            synth_prob = synthetic_confusion.get(intended, {}).get(produced, 0.0)
            
            # For printing significant differences
            diff = synth_prob - latic_prob
            if abs(diff) > 0.02: # Only show > 2% deviation to reduce noise
                print(f"{intended:<6} | {produced:<6} | {latic_prob*100:>7.2f}%  | {synth_prob*100:>7.2f}%  | {diff*100:>+7.2f}%")

            # Chi-Square Prep
            observed.append(synth_counts[intended][produced])
            expected_probs.append(latic_prob)

        # Perform Chi-Square if we have data
        if total_synth_for_tone > 0 and sum(expected_probs) > 0:
            # Scale probabilities to counts
            expected_counts = [p * total_synth_for_tone for p in expected_probs]
            
            # Normalize sums to avoid rounding errors causing assertion errors
            scale = sum(observed) / sum(expected_counts)
            expected_counts = [e * scale for e in expected_counts]

            chi2, p_value = chisquare(observed, f_exp=expected_counts)
            
            match_status = "✅ Match" if p_value > 0.05 else "⚠️  Diff"
            chi_square_results.append((intended, p_value, match_status))

    print("-" * 55)
    print("\nStatistical Fit (Chi-Square Test, p > 0.05 indicates good fit):")
    for res in chi_square_results:
        print(f"Tone {res[0]}: p={res[1]:.4f} -> {res[2]}")

    # ==============================================================================
    # VISUALIZATION PLOTS
    # ==============================================================================

    print("\n📊 Generating plots...")

    # 1. Prepare DataFrames
    def dict_to_df(d):
        matrix = np.zeros((5, 5))
        for i, t_in in enumerate([1,2,3,4,5]):
            for j, t_out in enumerate([1,2,3,4,5]):
                matrix[i, j] = d.get(t_in, {}).get(t_out, 0.0)
        return pd.DataFrame(matrix, index=[1,2,3,4,5], columns=[1,2,3,4,5])

    df_latic = dict_to_df(latic_confusion)
    df_synth = dict_to_df(synthetic_confusion)
    df_diff = df_synth - df_latic

    # 2. Plot Side-by-Side
    fig, axes = plt.subplots(1, 3, figsize=(20, 6))

    sns.heatmap(df_latic, annot=True, fmt=".2f", cmap="Blues", ax=axes[0], vmin=0, vmax=1)
    axes[0].set_title("Target (LATIC) Distribution")
    axes[0].set_ylabel("Intended Tone")
    
    sns.heatmap(df_synth, annot=True, fmt=".2f", cmap="Blues", ax=axes[1], vmin=0, vmax=1)
    axes[1].set_title("Synthetic Distribution")
    
    sns.heatmap(df_diff, annot=True, fmt=".2f", cmap="RdBu_r", center=0, ax=axes[2], vmin=-0.1, vmax=0.1)
    axes[2].set_title("Difference (Synth - LATIC)")
    
    plt.tight_layout()
    plot_path = OUTPUT_DIR / "distribution_comparison.png"
    plt.savefig(plot_path, dpi=300)
    plt.close()
    
    print(f"✅ Confusion Matrix comparison saved to: {plot_path}")

    # 3. Error Rate Histogram
    error_rates = [s['error_rate'] for s in synthetic_metadata]
    plt.figure(figsize=(8, 5))
    plt.hist(error_rates, bins=30, color='skyblue', edgecolor='black')
    plt.axvline(np.mean(error_rates), color='red', linestyle='--', label=f'Mean: {np.mean(error_rates):.2%}')
    plt.title("Distribution of Error Rates per Sentence")
    plt.xlabel("Error Rate")
    plt.ylabel("Count")
    plt.legend()
    
    hist_path = OUTPUT_DIR / "error_rate_dist.png"
    plt.savefig(hist_path, dpi=300)
    plt.close()
    print(f"✅ Error Rate histogram saved to: {hist_path}")

    print("\n" + "="*70)
    print("VALIDATION COMPLETE")
    print("="*70)

if __name__ == "__main__":
    main()