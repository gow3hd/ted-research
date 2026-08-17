import json
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torch.nn.utils.rnn import pad_sequence
from pathlib import Path
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score
)
from tqdm import tqdm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns 
import sys
import os
import random  # <--- FIXED: Added missing import

# ==============================================================================
# CONFIGURATION
# ==============================================================================

def set_seed(seed=42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False

set_seed(42)

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent.parent

METADATA_DIR = BASE_DIR / "synthetic_dataset" / "metadata"
FEATURE_DIR = BASE_DIR / "synthetic_dataset" / "features" / "baseline_enhanced"
MODEL_DIR = BASE_DIR / "synthetic_dataset" / "models" / "baseline_sequence_tagger"
RESULTS_DIR = BASE_DIR / "synthetic_dataset" / "results" / "baseline_sequence_tagger"

BATCH_SIZE = 16
LEARNING_RATE = 1e-4
NUM_EPOCHS = 20
HIDDEN_DIM = 128
NUM_LAYERS = 2
NUM_CLASSES = 2 

# MATCHING YOUR NEW FEATURE EXTRACTOR
INPUT_DIM = 252 

DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

MODEL_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# ==============================================================================
# FEATURE NORMALIZATION UTILITY
# ==============================================================================
class GlobalScaler:
    """Calculates and applies Z-Score Normalization based on Training Data."""
    def __init__(self):
        self.mean = None
        self.std = None

    def fit(self, feature_dir, metadata):
        """Compute mean/std from training files only."""
        print("📊 Computing global feature statistics (Z-Score)...")
        all_feats = []
        
        # We sample 2000 files for stats to save time (sufficient for distribution)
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
# DATASET CLASS (LAZY LOADING FOR RAM SAFETY)
# ==============================================================================

class ToneErrorDataset(Dataset):
    def __init__(self, split_name='train', scaler=None):
        self.split_name = split_name
        self.feature_dir = FEATURE_DIR / split_name
        self.scaler = scaler
        
        # CHANGED: Store simple dicts/paths, NOT heavy tensors
        self.data_index = [] 
        
        metadata_path = METADATA_DIR / f"{split_name}_metadata.json"
        
        try:
            with open(metadata_path, 'r', encoding='utf-8') as f:
                self.metadata = json.load(f)
        except FileNotFoundError:
            print(f"Error: Metadata file not found at {metadata_path}. Exiting.")
            sys.exit(1)
        
        print(f"📂 Indexing {split_name}...")
        
        labels_for_weights = [] 
        
        for sample in tqdm(self.metadata, desc=f"Indexing {split_name}"):
            sample_id = sample['id']
            feature_path = self.feature_dir / f"{sample_id}.npy"
            
            if not feature_path.exists(): continue
            
            # Use 5 for neutral/non-digit tones
            ref_tones = np.array([int(t) if str(t).isdigit() else 5 for t in sample.get('ref_tones', [])])
            prod_tones = np.array([int(t) if str(t).isdigit() else 5 for t in sample.get('prod_tones', [])])
            
            if len(ref_tones) == 0 or len(ref_tones) != len(prod_tones): continue
            
            # Store metadata needed for loading later
            self.data_index.append({
                'path': feature_path,
                'ref': ref_tones,
                'prod': prod_tones
            })
            
            if split_name == 'train':
                lbl = (ref_tones != prod_tones).astype(int)
                labels_for_weights.append(lbl)

        # Calculate weights 
        if split_name == 'train' and labels_for_weights:
            total_syllables = sum(len(l) for l in labels_for_weights)
            total_errors = sum(l.sum() for l in labels_for_weights)
            
            if total_errors == 0: total_errors = 1 # Avoid div by zero
            if (total_syllables - total_errors) == 0: total_syllables += 1

            weight_0 = total_syllables / (2 * (total_syllables - total_errors))
            weight_1 = total_syllables / (2 * total_errors)
            
            self.class_weights = {
                'weight_0_correct': weight_0,
                'weight_1_error': weight_1
            }

    def __len__(self):
        return len(self.data_index)
    
    def __getitem__(self, idx):
        item_info = self.data_index[idx]
        
        try:
            feat_numpy = np.load(item_info['path'])
        except:
            return None, None
            
        feat = torch.tensor(feat_numpy, dtype=torch.float32)
        
        ref = item_info['ref']
        prod = item_info['prod']
        
        if feat.shape[0] != len(ref):
             return None, None

        lbl_numpy = (ref != prod).astype(int)
        label = torch.tensor(lbl_numpy, dtype=torch.long)
        
        if self.scaler:
            feat_np = feat.numpy()
            feat_norm = self.scaler.transform(feat_np)
            feat = torch.tensor(feat_norm, dtype=torch.float32)
            
        return feat, label

def collate_fn_pad(batch):
    batch = [item for item in batch if item is not None and item[0] is not None]
    if not batch: return None, None
    
    features_list = [item[0] for item in batch]
    labels_list = [item[1] for item in batch]
    
    padded_features = pad_sequence(features_list, batch_first=True, padding_value=0.0)
    padded_labels = pad_sequence(labels_list, batch_first=True, padding_value=-100)
    
    return padded_features, padded_labels

# ==============================================================================
# MODEL (CNN-LSTM Optimized for Syllable Context)
# ==============================================================================
class CNN_LSTM_Baseline(nn.Module):
    def __init__(self, input_dim, hidden_dim=64, num_layers=2, num_classes=NUM_CLASSES):
        super().__init__()
        # CNN acts as a "Context Extractor" looking at neighbor syllables (Kernel 3)
        self.conv1 = nn.Conv1d(input_dim, 64, kernel_size=3, padding=1) 
        self.conv2 = nn.Conv1d(64, 128, kernel_size=3, padding=1)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.3)
        
        # LSTM models the sentence-level intonation flow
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
        # x shape: [Batch, Syllables, 252]
        x = x.permute(0, 2, 1) # -> [Batch, 252, Syllables]
        
        x = self.relu(self.conv1(x))
        x = self.dropout(x)
        x = self.relu(self.conv2(x))
        x = self.dropout(x)
        
        x = x.permute(0, 2, 1) # -> [Batch, Syllables, 128]
        
        lstm_out, _ = self.lstm(x) 
        logits = self.fc(lstm_out) 
        return logits

def train_epoch(model, dataloader, criterion, optimizer, device):
    model.train()
    total_loss = 0
    all_preds, all_labels = [], []
    
    for features, labels in tqdm(dataloader, desc="Training"):
        if features is None: continue 
        features, labels = features.to(device), labels.to(device)
        
        optimizer.zero_grad()
        logits = model(features) 
        logits = logits.view(-1, NUM_CLASSES)
        labels = labels.view(-1)
        
        loss = criterion(logits, labels)
        loss.backward()
        optimizer.step()
        
        total_loss += loss.item()
        
        valid_indices = labels != -100
        all_preds.extend(torch.argmax(logits, dim=1)[valid_indices].cpu().numpy())
        all_labels.extend(labels[valid_indices].cpu().numpy())
        
    acc = accuracy_score(all_labels, all_preds) if all_labels else 0.0
    return total_loss / len(dataloader), acc

def evaluate(model, dataloader, criterion, device, split_name="Evaluating"):
    model.eval()
    total_loss = 0
    all_preds, all_labels = [], []
    
    with torch.no_grad():
        for features, labels in tqdm(dataloader, desc=split_name):
            if features is None: continue
            features, labels = features.to(device), labels.to(device)
            
            logits = model(features)
            logits_flat = logits.view(-1, NUM_CLASSES)
            labels_flat = labels.view(-1)
            
            loss = criterion(logits_flat, labels_flat)
            total_loss += loss.item()
            
            valid_indices = labels_flat != -100
            all_preds.extend(torch.argmax(logits_flat, dim=1)[valid_indices].cpu().numpy())
            all_labels.extend(labels_flat[valid_indices].cpu().numpy())
    
    _, _, f1, _ = precision_recall_fscore_support(all_labels, all_preds, average='macro', zero_division=0, labels=[0, 1])
    _, _, f1_a, _ = precision_recall_fscore_support(all_labels, all_preds, average=None, labels=[0, 1], zero_division=0)
    
    return total_loss / len(dataloader), f1, np.array(all_preds), np.array(all_labels), f1_a

def calculate_null_metrics(y_true):
    ter = np.mean(y_true)
    p_correct = 1.0 - ter
    f1_correct = 2 * (p_correct * 1.0) / (p_correct + 1.0)
    return {'macro_f1': 0.5 * f1_correct, 'f1_error_class': 0.0000}

# ==============================================================================
# MAIN
# ==============================================================================
def main(seed=42):
    # Seed-specific output suffix so multi-seed runs don't overwrite each other.
    # seed==42 keeps the original filenames for backward compatibility with the
    # existing evaluation/stat-significance scripts.
    suffix = "" if seed == 42 else f"_seed{seed}"
    model_ckpt   = MODEL_DIR / f"best_model{suffix}.pt"
    results_file = RESULTS_DIR / f"metrics_final_weighted{suffix}.json"

    print("="*70)
    print(f"BASELINE CNN-LSTM (NORMALIZED + WEIGHTED LOSS)  |  seed={seed}")
    print("="*70)
    
    # 1. Initialize Scaler 
    scaler = GlobalScaler()
    temp_metadata_path = METADATA_DIR / "train_metadata.json"
    with open(temp_metadata_path, 'r', encoding='utf-8') as f:
        train_meta = json.load(f)
    
    scaler.fit(FEATURE_DIR / 'train', train_meta)

    # 2. Initialize Datasets
    train_dataset = ToneErrorDataset('train', scaler=scaler)
    val_dataset = ToneErrorDataset('val', scaler=scaler)
    test_dataset = ToneErrorDataset('test', scaler=scaler)
    
    if len(train_dataset) == 0: sys.exit(1)

    # 3. Weights
    w0 = train_dataset.class_weights['weight_0_correct']
    w1 = train_dataset.class_weights['weight_1_error']
    weights = torch.tensor([w0, w1], dtype=torch.float32).to(DEVICE)
    print(f"⚖️ Class Weights: Correct (0): {w0:.4f} | Error (1): {w1:.4f}")

    # 4. Loaders (NUM_WORKERS & PIN_MEMORY for speed)
    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True, collate_fn=collate_fn_pad, num_workers=4, pin_memory=True)
    val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False, collate_fn=collate_fn_pad, num_workers=2, pin_memory=True)
    test_loader = DataLoader(test_dataset, batch_size=BATCH_SIZE, shuffle=False, collate_fn=collate_fn_pad, num_workers=2, pin_memory=True)
    
    model = CNN_LSTM_Baseline(input_dim=INPUT_DIM, hidden_dim=HIDDEN_DIM).to(DEVICE)
    criterion = nn.CrossEntropyLoss(weight=weights, ignore_index=-100)
    optimizer = optim.Adam(model.parameters(), lr=LEARNING_RATE)
    
    best_val_f1 = -1
    
    for epoch in range(NUM_EPOCHS):
        train_loss, _ = train_epoch(model, train_loader, criterion, optimizer, DEVICE)
        val_loss, val_f1, _, _, val_f1_a = evaluate(model, val_loader, criterion, DEVICE, split_name=f"Val Ep {epoch+1}")
        
        print(f"Ep {epoch+1}: Train Loss {train_loss:.4f} | Val Macro F1 {val_f1:.4f} | Error F1 {val_f1_a[1]:.4f}")
        
        if val_f1 > best_val_f1:
            best_val_f1 = val_f1
            torch.save(model.state_dict(), model_ckpt)

    # Final Eval
    model.load_state_dict(torch.load(model_ckpt))
    _, test_f1, test_preds, test_labels, test_f1_a = evaluate(model, test_loader, criterion, DEVICE, split_name="TESTING")
    
    null_metrics = calculate_null_metrics(test_labels)
    delta = test_f1 - null_metrics['macro_f1']
    
    print("\n" + "="*70)
    print("FINAL RESULTS")
    print(f"  Macro F1: {test_f1:.4f} (Delta: {delta:+.4f})")
    print(f"  F1-Error Class: {test_f1_a[1]:.4f}")
    print(f"  Null Baseline F1: {null_metrics['macro_f1']:.4f}")
    
    cm = confusion_matrix(test_labels, test_preds, labels=[0, 1])
    
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=['Correct', 'Error'], yticklabels=['Correct', 'Error'])
    plt.title('Baseline Model - Confusion Matrix')
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.savefig(RESULTS_DIR / "confusion_matrix_binary_ted.png", dpi=300, bbox_inches='tight')
    plt.close()
    
    # Error-class precision/recall + accuracy for multi-seed aggregation
    test_acc = float(accuracy_score(test_labels, test_preds))
    err_p = float(precision_score(test_labels, test_preds, pos_label=1, zero_division=0))
    err_r = float(recall_score(test_labels, test_preds, pos_label=1, zero_division=0))

    results = {
        'seed': int(seed),
        'accuracy': test_acc,
        'test_macro_f1': float(test_f1),
        'test_f1_error': float(test_f1_a[1]),
        'error_precision': err_p,
        'error_recall': err_r,
        'null_f1': float(null_metrics['macro_f1']),
        'delta': float(delta),
        'confusion_matrix': cm.tolist()
    }

    import sys as _sys, pathlib as _pl
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
    from provenance import write_results
    write_results(results_file, results, script=__file__, training_seed=int(seed),
                  checkpoint=model_ckpt, batch_size=BATCH_SIZE,
                  group_by_length=False, test_shuffle=False,
                  sampler_note='BATCH COMPOSITION IS LOAD-BEARING. collate_fn_pad '
                               'zero-pads to the longest item in the batch and the LSTM '
                               'is bidirectional with no length mask, so padding feeds '
                               'the backward pass at real timesteps: change BATCH_SIZE '
                               'and these numbers move. group_by_length=False here means '
                               'no length-bucketing sampler exists in this script at '
                               'all — the test loader is shuffle=False over the fixed '
                               'split order.',
                  note='metrics computed in-loop from paired tensors; no saved prediction file')
    print(f"✅ Results saved to {results_file}")

    # Standardized per-seed metrics file for the multi-seed aggregator (08).
    multiseed_dir = BASE_DIR / "synthetic_dataset" / "results" / "multiseed" / "baseline"
    multiseed_dir.mkdir(parents=True, exist_ok=True)
    std_metrics = {
        'model': 'Baseline (CNN-LSTM)', 'domain': 'synthetic', 'seed': int(seed),
        'accuracy': test_acc, 'macro_f1': float(test_f1), 'error_f1': float(test_f1_a[1]),
        'error_precision': err_p, 'error_recall': err_r,
    }
    write_results(multiseed_dir / f"metrics_seed{seed}.json", std_metrics,
                  script=__file__, training_seed=int(seed), checkpoint=model_ckpt,
                  batch_size=BATCH_SIZE, group_by_length=False, test_shuffle=False,
                  sampler_note='same run as the sibling results file; see its stamp. '
                               'Padded batches + bidirectional LSTM, so BATCH_SIZE is '
                               'part of the result, not just a speed knob.')
    print(f"✅ Multi-seed metrics saved to {multiseed_dir / f'metrics_seed{seed}.json'}")

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Train CNN-LSTM baseline (multi-seed capable).")
    ap.add_argument("--seed", type=int, default=42,
                    help="Random seed. Run with 42, 123, 456 for 3-seed reporting.")
    args = ap.parse_args()
    set_seed(args.seed)
    main(seed=args.seed)