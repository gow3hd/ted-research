import json
import numpy as np
from sklearn.metrics import f1_score, accuracy_score, confusion_matrix, precision_score, recall_score
from pathlib import Path
import sys

# ==============================================================================
# CONFIGURATION
# ==============================================================================

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent.parent  # Go up two levels to project root

METADATA_DIR = BASE_DIR / "synthetic_dataset" / "metadata"
TEST_METADATA_PATH = METADATA_DIR / "test_metadata.json"

# Select which model's predictions to evaluate.
# Options: "predicted_tones_lora.json"  (Wav2Vec2-LoRA)
#          "predicted_tones_hubert.json" (HuBERT-LoRA)
import sys
_PRED_FILE = sys.argv[1] if len(sys.argv) > 1 else "predicted_tones_lora.json"
PREDICTED_TONES_PATH = BASE_DIR / "synthetic_dataset" / "evaluation_data" / _PRED_FILE

# ==============================================================================
# 1. LOAD DATA AND GENERATE GROUND TRUTH
# ==============================================================================

def load_and_generate_ground_truth(metadata_path):
    try:
        with open(metadata_path, 'r', encoding='utf-8') as f:
            test_metadata = json.load(f)
    except FileNotFoundError:
        print(f"❌ ERROR: Test metadata not found at {metadata_path}. Cannot proceed.")
        sys.exit(1)
        
    def tone_to_int_sequence(metadata_key, metadata):
        tone_sequence = []
        for entry in metadata:
            tones = entry.get(metadata_key, [])
            tone_sequence.extend([int(t) if str(t).isdigit() else 5 for t in tones])
        return np.array(tone_sequence)

    # 1. Reference Tones (Y_ref: The correct tone target)
    reference_tones_Y = tone_to_int_sequence("ref_tones", test_metadata)

    # 2. Produced Tones (Y_prod: The tone synthesized in the audio / Error signal source)
    produced_tones_ERROR = tone_to_int_sequence("prod_tones", test_metadata)
    
    if len(reference_tones_Y) != len(produced_tones_ERROR):
        print(f"❌ ERROR: Length mismatch in tone sequences.")
        sys.exit(1)

    # 3. Generate TRUE ERROR SIGNAL (Binary Ground Truth)
    # 1 = Error, 0 = Correct
    y_true_binary = (reference_tones_Y != produced_tones_ERROR).astype(int)
    
    return reference_tones_Y, produced_tones_ERROR, y_true_binary

# Load Ground Truth
reference_tones_5class, produced_tones_5class, y_true_binary = load_and_generate_ground_truth(TEST_METADATA_PATH)
print(f"✅ Loaded {len(y_true_binary)} tokens. True Error Rate (TER) established.")

# Load Model Predictions
try:
    with open(PREDICTED_TONES_PATH, 'r') as f_pred:
        predicted_tones_5class = np.array(json.load(f_pred)) 
    print(f"✅ Loaded predictions from {PREDICTED_TONES_PATH}")
except FileNotFoundError:
    print(f"\n❌ ERROR: Predicted tones file not found at {PREDICTED_TONES_PATH}.")
    print("   Please ensure you have run '02_train_lora_w2v2.py' to generate predictions.")
    sys.exit(1)

# ==============================================================================
# 2. GENERATE PREDICTED BINARY LABELS
# ==============================================================================

print("Calculating binary predictions based on Model Tone vs. Reference Tone...")

# Truncate to minimum length (handle edge cases in batch padding)
min_len = min(len(predicted_tones_5class), len(reference_tones_5class))
predicted_tones_5class = predicted_tones_5class[:min_len]
reference_tones_5class = reference_tones_5class[:min_len]
y_true_binary = y_true_binary[:min_len]

# BINARY LOGIC:
# The model predicts an Error (1) if its Predicted Tone != Reference Tone.
y_pred_binary = (predicted_tones_5class != reference_tones_5class).astype(int)

print(f"Shape Check -> Preds: {y_pred_binary.shape}, True: {y_true_binary.shape}")

# ==============================================================================
# 3. CALCULATE METRICS
# ==============================================================================

ter = np.mean(y_true_binary)
accuracy_ted = accuracy_score(y_true_binary, y_pred_binary)
macro_f1 = f1_score(y_true_binary, y_pred_binary, average='macro', zero_division=0)

# Detailed Metrics
precision_per_class = precision_score(y_true_binary, y_pred_binary, average=None, zero_division=0)
recall_per_class = recall_score(y_true_binary, y_pred_binary, average=None, zero_division=0)
f1_per_class = f1_score(y_true_binary, y_pred_binary, average=None, zero_division=0)

cm = confusion_matrix(y_true_binary, y_pred_binary, labels=[0, 1])

# ==============================================================================
# 4. OUTPUT RESULTS
# ==============================================================================

n_correct = int((y_true_binary == 0).sum())
n_error   = int((y_true_binary == 1).sum())
n_total   = len(y_true_binary)
print("\n======================================================================")
print("             Final Binary TED Evaluation (Macro F1)                 ")
print("======================================================================")
print(f"Class distribution: Correct={n_correct} ({100*n_correct/n_total:.1f}%)  "
      f"Error={n_error} ({100*n_error/n_total:.1f}%)")
print("NOTE: Test set is IMBALANCED (~70/30). Accuracy is misleading — use Macro F1.")
print("----------------------------------------------------------------------")
print(f"1. Actual Tonal Error Rate (TER in Data): {ter:.4f} ({ter*100:.2f}%)")
print(f"2. Macro F1 Score (Primary Metric):       {macro_f1:.4f} ⭐")
print("---")
print(f"TED Accuracy:                             {accuracy_ted:.4f}")
print("Confusion Matrix (True \\ Predicted):")
print(f"  [[TN, FP] \n   [FN, TP]]")
print(cm)
print("\nDetailed Per-Class Metrics:")
print(f"Class 0 (Correct) F1: {f1_per_class[0]:.4f} | Recall: {recall_per_class[0]:.4f} | Precision: {precision_per_class[0]:.4f}")
print(f"Class 1 (Error)   F1: {f1_per_class[1]:.4f} | Recall: {recall_per_class[1]:.4f} | Precision: {precision_per_class[1]:.4f} ⚠️ Minority")

# Save results
results = {
    "TER": float(ter),
    "Macro_F1": float(macro_f1),
    "CM_Binary": cm.tolist(),
    "F1_Error_Class_1": float(f1_per_class[1]),
    "Accuracy_TED": float(accuracy_ted),
    "Total_Tokens": len(y_true_binary)
}

OUTPUT_DIR = BASE_DIR / "synthetic_dataset" / "results" / "final_ted"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
_stem = Path(_PRED_FILE).stem  # e.g. "predicted_tones_lora" or "predicted_tones_hubert"
_out_file = OUTPUT_DIR / f'results_ted_{_stem}.json'
with open(_out_file, 'w') as f_out:
    json.dump(results, f_out, indent=2)
print(f"\n✅ Results saved to: {_out_file}")