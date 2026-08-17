import json
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torch.nn.utils.rnn import pad_sequence
from pathlib import Path
from sklearn.metrics import (
    accuracy_score, 
    precision_recall_fscore_support, 
    confusion_matrix,
    classification_report,
    f1_score
)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from tqdm import tqdm
import sys

# ==============================================================================
# CONFIGURATION
# ==============================================================================

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent.parent

METADATA_DIR = BASE_DIR / "synthetic_dataset" / "metadata"
FEATURE_DIR = BASE_DIR / "synthetic_dataset" / "features" / "baseline_enhanced"
MODEL_DIR = BASE_DIR / "synthetic_dataset" / "models" / "baseline_sequence_tagger"
RESULTS_DIR = BASE_DIR / "synthetic_dataset" / "results" / "baseline_balanced"

BATCH_SIZE = 16
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
INPUT_DIM = 252

RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# ==============================================================================
# 1. ADDED: GLOBAL SCALER (MUST MATCH TRAINING)
# ==============================================================================
class GlobalScaler:
    """Calculates and applies Z-Score Normalization based on Training Data."""
    def __init__(self):
        self.mean = None
        self.std = None

    def fit(self, feature_dir, metadata):
        """Compute mean/std from training files only."""
        print("📊 Computing global feature statistics (Z-Score) from TRAIN data...")
        all_feats = []
        
        # We sample 2000 files for stats to save time
        sample_meta = metadata[:2000] if len(metadata) > 2000 else metadata
        
        for sample in tqdm(sample_meta, desc="Computing Scaler"):
            fpath = feature_dir / f"{sample['id']}.npy"
            if fpath.exists():
                try:
                    all_feats.append(np.load(fpath))
                except: continue
        
        if not all_feats:
            print("⚠️  Warning: No training features found. Skipping normalization.")
            self.mean = 0
            self.std = 1
            return
            
        concat_feats = np.vstack(all_feats)
        self.mean = np.mean(concat_feats, axis=0)
        self.std = np.std(concat_feats, axis=0) + 1e-8 
        print("✅ Statistics computed.")

    def transform(self, features):
        if self.mean is None: return features
        return (features - self.mean) / self.std

# ==============================================================================
# DATASET CLASS (Updated to use Scaler)
# ==============================================================================

class ToneErrorDataset(Dataset):
    def __init__(self, split_name='test', scaler=None): # Added scaler arg
        self.split_name = split_name
        self.feature_dir = FEATURE_DIR / split_name
        self.scaler = scaler # Store scaler
        
        metadata_path = METADATA_DIR / f"{split_name}_metadata.json"
        if not metadata_path.exists():
            print(f"❌ Metadata not found: {metadata_path}")
            sys.exit(1)
            
        with open(metadata_path, 'r', encoding='utf-8') as f:
            self.metadata = json.load(f)
    
    def __len__(self):
        return len(self.metadata)
    
    def __getitem__(self, idx):
        sample = self.metadata[idx]
        sample_id = sample['id']
        
        feature_path = self.feature_dir / f"{sample_id}.npy"
        
        try:
            features = np.load(feature_path)
        except FileNotFoundError:
            return None
            
        ref = np.array([int(t) if str(t).isdigit() else 5 for t in sample.get('ref_tones', [])])
        prod = np.array([int(t) if str(t).isdigit() else 5 for t in sample.get('prod_tones', [])])
        
        if len(ref) == 0 or len(ref) != len(prod): return None
        if features.shape[0] != len(ref): return None
        
        label_seq = (ref != prod).astype(int)
        
        # --- APPLY NORMALIZATION ---
        if self.scaler:
            features = self.scaler.transform(features)
        # ---------------------------
        
        features = torch.tensor(features, dtype=torch.float32)
        label = torch.tensor(label_seq, dtype=torch.long)
        
        return features, label

def collate_fn_pad(batch):
    batch = [b for b in batch if b is not None]
    if not batch: return None, None
    
    features_list = [item[0] for item in batch]
    labels_list = [item[1] for item in batch]
    
    padded_features = pad_sequence(features_list, batch_first=True, padding_value=0.0)
    padded_labels = pad_sequence(labels_list, batch_first=True, padding_value=-100)
    
    return padded_features, padded_labels

# ==============================================================================
# MODEL ARCHITECTURE
# ==============================================================================

class CNN_LSTM_Baseline(nn.Module):
    def __init__(self, input_dim, hidden_dim=128, num_layers=2, num_classes=2):
        super().__init__()
        self.conv1 = nn.Conv1d(input_dim, 64, kernel_size=3, padding=1)
        self.conv2 = nn.Conv1d(64, 128, kernel_size=3, padding=1)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.3)
        self.lstm = nn.LSTM(
            input_size=128, 
            hidden_size=hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            bidirectional=True,
            dropout=0.3 if num_layers > 1 else 0
        )
        self.fc = nn.Linear(hidden_dim * 2, num_classes)
    
    def forward(self, x):
        x = x.permute(0, 2, 1)
        x = self.relu(self.conv1(x))
        x = self.dropout(x)
        x = self.relu(self.conv2(x))
        x = self.dropout(x)
        x = x.permute(0, 2, 1)
        lstm_out, _ = self.lstm(x)
        logits = self.fc(lstm_out)
        return logits

# ==============================================================================
# EVALUATION FUNCTION
# ==============================================================================

def evaluate_balanced(model, dataloader, device):
    model.eval()
    all_preds = []
    all_labels = []
    
    with torch.no_grad():
        for features, labels in tqdm(dataloader, desc="Evaluating"):
            if features is None: continue
            features = features.to(device)
            labels = labels.to(device)
            
            logits = model(features) 
            preds = torch.argmax(logits, dim=2)
            
            mask = labels != -100
            valid_preds = preds[mask].cpu().numpy()
            valid_labels = labels[mask].cpu().numpy()
            
            all_preds.extend(valid_preds)
            all_labels.extend(valid_labels)
    
    all_preds = np.array(all_preds)
    all_labels = np.array(all_labels)
    
    accuracy = accuracy_score(all_labels, all_preds)
    
    _, _, macro_f1, _ = precision_recall_fscore_support(
        all_labels, all_preds, average='macro', labels=[0, 1], zero_division=0
    )
    
    precision, recall, f1, support = precision_recall_fscore_support(
        all_labels, all_preds, average=None, labels=[0, 1], zero_division=0
    )
    
    cm = confusion_matrix(all_labels, all_preds, labels=[0, 1])
    
    return {
        'accuracy': accuracy,
        'macro_f1': macro_f1,
        'class_0': {'prec': precision[0], 'rec': recall[0], 'f1': f1[0], 'sup': support[0]},
        'class_1': {'prec': precision[1], 'rec': recall[1], 'f1': f1[1], 'sup': support[1]},
        'confusion_matrix': cm
    }

# ==============================================================================
# MAIN
# ==============================================================================

def main():
    print("="*70)
    print("EVALUATION OF BASELINE MODEL (NATURAL CLASS DISTRIBUTION)")
    print("="*70)
    print(
        "\nNOTE: The test set reflects the natural ~70% correct / ~30% error "
        "distribution arising from the 30% tone-error injection rate. "
        "This is NOT a balanced set. Macro F1 is the primary metric because "
        "it weights both classes equally regardless of support imbalance."
    )

    # 1. RECONSTRUCT SCALER FROM TRAINING DATA
    scaler = GlobalScaler()
    temp_metadata_path = METADATA_DIR / "train_metadata.json"

    print("\n📊 Re-calculating normalization stats from Training Data...")
    with open(temp_metadata_path, 'r', encoding='utf-8') as f:
        train_meta = json.load(f)

    # Calculate stats using TRAIN features
    scaler.fit(FEATURE_DIR / 'train', train_meta)

    # 2. Load Test Data with Scaler
    print("\n📥 Loading test dataset...")
    test_dataset = ToneErrorDataset('test', scaler=scaler)
    test_loader = DataLoader(test_dataset, batch_size=BATCH_SIZE, shuffle=False, collate_fn=collate_fn_pad)
    
    # 3. Load Model
    print("\n🏗️  Loading trained model...")
    model = CNN_LSTM_Baseline(input_dim=INPUT_DIM, hidden_dim=128, num_layers=2).to(DEVICE)
    
    model_path = MODEL_DIR / "best_model.pt"
    if not model_path.exists():
        print(f"❌ Model not found: {model_path}")
        return
    
    try:
        model.load_state_dict(torch.load(model_path))
        print(f"✅ Model loaded successfully.")
    except Exception as e:
        print(f"❌ Error loading model state: {e}")
        return

    # 4. Evaluate
    print("\n📊 Computing Metrics...")
    results = evaluate_balanced(model, test_loader, DEVICE)
    
    total = results['class_0']['sup'] + results['class_1']['sup']
    pct_correct = 100 * results['class_0']['sup'] / total if total > 0 else 0
    pct_error   = 100 * results['class_1']['sup'] / total if total > 0 else 0

    print("\n" + "="*70)
    print("FINAL BASELINE RESULTS")
    print("="*70)
    print(f"  Class distribution:  Correct={results['class_0']['sup']} ({pct_correct:.1f}%)  "
          f"Error={results['class_1']['sup']} ({pct_error:.1f}%)  [IMBALANCED — use Macro F1]")
    print(f"  Accuracy:       {results['accuracy']:.4f}  (inflated by class imbalance — not primary metric)")
    print(f"  Macro F1:       {results['macro_f1']:.4f}  ← PRIMARY METRIC")
    print("-" * 40)
    print(f"  Correct (0) F1: {results['class_0']['f1']:.4f} (Support: {results['class_0']['sup']})")
    print(f"  Error (1) F1:   {results['class_1']['f1']:.4f} (Support: {results['class_1']['sup']})")
    print("-" * 40)
    print("Confusion Matrix:")
    print(results['confusion_matrix'])
    
    cm = results['confusion_matrix']
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=['Correct', 'Error'],
                yticklabels=['Correct', 'Error'])
    plt.title('Baseline Model - Confusion Matrix')
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.savefig(RESULTS_DIR / "confusion_matrix_balanced.png", dpi=300)
    
    save_results = {
        'test_macro_f1': float(results['macro_f1']),
        'test_f1_error': float(results['class_1']['f1']),
        'confusion_matrix': cm.tolist()
    }
    import sys as _sys, pathlib as _pl
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
    from provenance import write_results
    write_results(RESULTS_DIR / "metrics_final_weighted.json", save_results,
                  script=__file__, checkpoint=model_path,
                  batch_size=BATCH_SIZE, group_by_length=False,
                  shuffle=False,
                  scaler='fitted on train features, applied to test',
                  sampler_note='BATCH COMPOSITION IS LOAD-BEARING HERE. collate_fn_pad '
                               'zero-pads to the longest item in the batch and the LSTM '
                               'is bidirectional with no length mask, so the backward '
                               'pass enters real timesteps from padding: change '
                               'batch_size and these numbers move. shuffle=False plus a '
                               'fixed BATCH_SIZE is what makes the run reproducible — '
                               'record both or the file is not comparable to any other.',
                  seed_note='no seed field: evaluation only, shuffle=False and dropout '
                            'disabled by model.eval(), so the run is deterministic given '
                            'the checkpoint and batch_size above.')

    print(f"\n✅ Results saved to {RESULTS_DIR}")

if __name__ == "__main__":
    main()