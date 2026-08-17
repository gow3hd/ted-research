import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import json
import sys
from pathlib import Path
from sklearn.metrics import confusion_matrix

# ==============================================================================
# CONFIGURATION
# ==============================================================================
BASE_DIR = Path(__file__).resolve().parent.parent.parent

METADATA_PATH = BASE_DIR / "synthetic_dataset" / "metadata" / "test_metadata.json"
PRED_PATH = BASE_DIR / "synthetic_dataset" / "evaluation_data" / "predicted_tones_hubert.json"
OUTPUT_PATH = BASE_DIR / "synthetic_dataset" / "results" / "Figure5_Tone_Confusion_ErrorsOnly.png"

if __name__ == "__main__":
    if not METADATA_PATH.exists() or not PRED_PATH.exists():
        print("❌ Error: Input files not found."); sys.exit(1)

    print("1. Loading Data...")
    
    with open(METADATA_PATH, 'r', encoding='utf-8') as f:
        meta = json.load(f)

    with open(PRED_PATH, 'r') as f:
        y_pred_raw = json.load(f) # This is likely a flat list [1, 3, 2, 4, ...]

    print(f"   Loaded {len(y_pred_raw)} total predicted tones.")

    y_true_filtered = []
    y_pred_filtered = []

    print("2. Filtering for Synthetic Errors (num_errors > 0)...")
    
    cursor = 0  # Tracks our position in the flat y_pred_raw list
    count_skipped = 0
    count_included = 0

    for m in meta:
        # Get ground truth tones for this sentence
        refs_raw = m.get('ref_tones', [])
        # Clean them (ensure digits)
        clean_refs = [int(t) for t in refs_raw if str(t).isdigit()]
        
        # Calculate how many tones are in this sentence
        n_tones = len(clean_refs)
        
        # SLICE predictions from the flat list based on this length
        if cursor + n_tones > len(y_pred_raw):
            print("⚠️ Warning: Predictions run out before metadata ends.")
            break
            
        current_preds = y_pred_raw[cursor : cursor + n_tones]
        
        # Move cursor forward for the next sentence
        cursor += n_tones

        # --- FILTERING LOGIC ---
        # Only keep this data if the file contains errors
        if m.get('num_errors', 0) > 0:
            y_true_filtered.extend(clean_refs)
            y_pred_filtered.extend(current_preds)
            count_included += 1
        else:
            count_skipped += 1

    print(f"   ℹ️  Ignored {count_skipped} natural files.")
    print(f"   ℹ️  Analyzing {count_included} synthetic error files.")
    print(f"   ℹ️  Total Tones in Matrix: {len(y_true_filtered)}")

    if len(y_true_filtered) == 0:
        print("❌ No error files found! Check your metadata 'num_errors' field.")
        sys.exit(1)

    # Labels
    labels = ['T1', 'T2', 'T3', 'T4', 'Neutral']

    # Compute CM
    cm = confusion_matrix(y_true_filtered, y_pred_filtered, labels=[1, 2, 3, 4, 5])
    
    # Normalize
    row_sums = cm.sum(axis=1)[:, np.newaxis]
    # Handle division by zero if a tone is missing completely
    cm_norm = np.divide(
        cm.astype('float'), 
        row_sums, 
        out=np.zeros_like(cm.astype('float')), 
        where=row_sums!=0
    )

    # --- HYPOTHESIS CHECK ---
    t2_total = row_sums[1][0] # Row 1 is T2
    t2_as_t4 = cm[1, 3]       # Col 3 is T4
    t2_t4_rate = cm_norm[1, 3] * 100
    
    print(f"\n🔎 HYPOTHESIS CHECK (Synthetic Only):")
    print(f"   Total T2 samples involved in errors: {int(t2_total)}")
    print(f"   T2 predicted as T4: {t2_as_t4} ({t2_t4_rate:.2f}%)")

    # Plot
    plt.figure(figsize=(8, 7))
    sns.set(font_scale=1.1)
    
    sns.heatmap(
        cm_norm, annot=True, fmt='.2f', cmap='Reds',
        xticklabels=labels, yticklabels=labels,
        vmin=0, vmax=1
    )
    
    plt.title('Tone Confusion (Synthetic Errors Only)', fontsize=14, fontweight='bold', pad=15)
    plt.ylabel('Ground Truth Tone', fontsize=12)
    plt.xlabel('Predicted Tone', fontsize=12)
    plt.tight_layout()

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(OUTPUT_PATH, dpi=300)
    print(f"✅ Figure saved to: {OUTPUT_PATH}")