import json
import torch
import numpy as np
from pathlib import Path
from torch.utils.data import DataLoader
from sklearn.metrics import accuracy_score

# Import your existing model/dataset classes
import sys
sys.path.append(str(Path(__file__).parent))
# Ensure this matches your actual baseline training script name (e.g., 00_train_baseline_model)
import importlib.util as _ilu
_spec = _ilu.spec_from_file_location("baseline_mod", Path(__file__).parent / "01_train_baseline_model.py")
_mod  = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
CNN_LSTM_Baseline = _mod.CNN_LSTM_Baseline
ToneErrorDataset  = _mod.ToneErrorDataset
collate_fn_pad    = _mod.collate_fn_pad
INPUT_DIM         = _mod.INPUT_DIM
HIDDEN_DIM        = _mod.HIDDEN_DIM
GlobalScaler      = _mod.GlobalScaler

# ==============================================================================
# CONFIGURATION
# ==============================================================================
BASE_DIR = Path(__file__).resolve().parent.parent.parent
METADATA_DIR = BASE_DIR / "synthetic_dataset" / "metadata"
FEATURE_DIR = BASE_DIR / "synthetic_dataset" / "features" / "baseline_enhanced"
EVAL_DIR = BASE_DIR / "synthetic_dataset" / "evaluation_data"

# Paths
MODEL_PATH = BASE_DIR / "synthetic_dataset" / "models" / "baseline_sequence_tagger" / "best_model.pt"
W2V2_PATH = EVAL_DIR / "predicted_tones_lora.json"
HUBERT_PATH        = EVAL_DIR / "predicted_tones_hubert.json"
HUBERT_BINARY_PATH = EVAL_DIR / "predicted_labels_hubert_binary.json"

DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

def get_baseline_predictions():
    print("🔄 Generating Baseline predictions...")
    
    # 1. Load Scaler
    scaler = GlobalScaler()
    with open(METADATA_DIR / "train_metadata.json", 'r', encoding='utf-8') as f:
        train_meta = json.load(f)
    scaler.fit(FEATURE_DIR / 'train', train_meta)
    
    # 2. Load Test Data
    test_dataset = ToneErrorDataset('test', scaler=scaler)
    test_loader = DataLoader(test_dataset, batch_size=32, shuffle=False, collate_fn=collate_fn_pad)
    
    # 3. Load Model
    model = CNN_LSTM_Baseline(input_dim=INPUT_DIM, hidden_dim=HIDDEN_DIM).to(DEVICE)
    if not MODEL_PATH.exists():
        print(f"❌ Baseline model not found at {MODEL_PATH}"); exit()
        
    model.load_state_dict(torch.load(MODEL_PATH))
    model.eval()
    
    all_preds = []
    
    with torch.no_grad():
        for features, labels in test_loader:
            if features is None: continue
            features = features.to(DEVICE)
            logits = model(features)
            
            # Flatten
            labels_flat = labels.view(-1).to(DEVICE)
            preds_flat = torch.argmax(logits.view(-1, 2), dim=1)
            
            # Filter Padding
            valid_mask = labels_flat != -100
            all_preds.extend(preds_flat[valid_mask].cpu().numpy())
            
    return np.array(all_preds)

def load_ssl_predictions(path, ref_tones):
    if not path.exists():
        print(f"❌ Missing file: {path}")
        return None
        
    with open(path, 'r') as f:
        ssl_tones = json.load(f)
    
    # Align length
    min_len = min(len(ssl_tones), len(ref_tones))
    ssl_tones = np.array(ssl_tones[:min_len])
    ref_tones = np.array(ref_tones[:min_len])
    
    # Convert 1-5 tones to Binary Error (1) / Correct (0)
    # If Pred != Ref => Error (1)
    return (ssl_tones != ref_tones).astype(int)

def mcnemar_test(y_true, y_base, y_ssl, model_name):
    """Calculates McNemar's Test vs Baseline."""
    print(f"\n📊 COMPARISON: Baseline vs. {model_name}")
    
    # Ensure lengths match
    min_len = min(len(y_true), len(y_base), len(y_ssl))
    y_true = y_true[:min_len]
    y_base = y_base[:min_len]
    y_ssl = y_ssl[:min_len]
    
    correct_base = (y_base == y_true)
    correct_ssl = (y_ssl == y_true)
    
    n10 = np.sum(correct_base & ~correct_ssl)  # Baseline Correct, SSL Wrong
    n01 = np.sum(~correct_base & correct_ssl)  # Baseline Wrong, SSL Correct
    
    print(f"   Baseline Correct / {model_name} Wrong: {n10}")
    print(f"   Baseline Wrong   / {model_name} Correct: {n01}")
    
    if (n10 + n01) == 0:
        print("   No disagreement in predictions.")
        return
        
    chi2 = (abs(n10 - n01) - 1)**2 / (n10 + n01)
    
    from scipy.stats import chi2 as chi2_dist
    p_value = chi2_dist.sf(chi2, 1)
    
    print(f"   Chi-Squared: {chi2:.4f}")
    print(f"   P-Value:     {p_value:.4e}")
    
    if p_value < 0.05:
        print("   >> RESULT: Statistically Significant! ✅")
    else:
        print("   >> RESULT: Not Significant. ❌")

# ==============================================================================
# MAIN
# ==============================================================================
if __name__ == "__main__":
    # 1. Load Ground Truth Tones
    with open(METADATA_DIR / "test_metadata.json", 'r', encoding='utf-8') as f:
        test_meta = json.load(f)
    
    ref_tones = []
    prod_tones = []
    for m in test_meta:
        ref_tones.extend([int(t) if str(t).isdigit() else 5 for t in m.get('ref_tones', [])])
        prod_tones.extend([int(t) if str(t).isdigit() else 5 for t in m.get('prod_tones', [])])
    
    # 2. Generate Binary Ground Truth (1 = Error)
    y_true = (np.array(ref_tones) != np.array(prod_tones)).astype(int)
    
    # 3. Get Model Predictions
    y_base   = get_baseline_predictions()
    y_w2v2   = load_ssl_predictions(W2V2_PATH, ref_tones)
    y_hubert = load_ssl_predictions(HUBERT_PATH, ref_tones)

    # HuBERT-Binary predictions are already binary (0/1) — load directly
    y_hubert_binary = None
    if HUBERT_BINARY_PATH.exists():
        with open(HUBERT_BINARY_PATH) as f:
            y_hubert_binary = np.array(json.load(f))
    else:
        print(f"⚠️  HuBERT-Binary predictions not found: {HUBERT_BINARY_PATH}")

    # 4. Run Tests
    if y_w2v2 is not None:
        mcnemar_test(y_true, y_base, y_w2v2, "Wav2Vec2 (LoRA)")

    if y_hubert is not None:
        mcnemar_test(y_true, y_base, y_hubert, "HuBERT (LoRA-CTC, old)")

    if y_hubert_binary is not None:
        mcnemar_test(y_true, y_base, y_hubert_binary, "HuBERT-Binary")