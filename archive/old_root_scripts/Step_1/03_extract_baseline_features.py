import json
import numpy as np
import librosa
from pathlib import Path
from tqdm import tqdm
import os
import sys

# ==============================================================================
# CONFIGURATION
# ==============================================================================

# Current: scripts/Step_1/03_extract_baseline_features.py
SCRIPT_DIR = Path(__file__).resolve().parent

# FIX: Go up TWO levels to reach 'LATIC_Synthetic_Generator'
BASE_DIR = SCRIPT_DIR.parent.parent 

METADATA_DIR = BASE_DIR / "synthetic_dataset" / "metadata"
AUDIO_DIR = BASE_DIR / "synthetic_dataset" / "audio"
FEATURE_DIR = BASE_DIR / "synthetic_dataset" / "features" / "baseline_enhanced"

# Feature extraction parameters
SAMPLE_RATE = 22050
N_MFCC = 13
N_FFT = 2048
HOP_LENGTH = 512
F_MIN = 80
F_MAX = 400

# Total raw features per frame: 
# (13 MFCCs + 1 F0) * 3 (Static + Delta + DeltaDelta) = 42
RAW_FEATURE_DIM = (N_MFCC + 1) * 3 

# --- UPGRADE: TEMPORAL POOLING ---
# Mean/Std for Start (33%), Middle (33%), End (33%) = 42 * 2 * 3 = 252
CONDENSED_FEATURE_DIM = RAW_FEATURE_DIM * 6 

# Create output directory
FEATURE_DIR.mkdir(parents=True, exist_ok=True)

# ==============================================================================
# FEATURE EXTRACTION & TEMPORAL CONDENSATION FUNCTION
# ==============================================================================

def extract_and_condense_features(audio_path, num_syllables):
    """
    Extracts features and uses Temporal Pooling (Start/Mid/End) to condense 
    them into a vector of size 252 per syllable.
    """
    
    # 1. Load audio
    y, sr = librosa.load(audio_path, sr=SAMPLE_RATE)
    
    # --- A. MFCC Extraction (Static, Delta, DeltaDelta) ---
    mfccs_static = librosa.feature.mfcc(
        y=y, sr=sr, n_mfcc=N_MFCC, n_fft=N_FFT, hop_length=HOP_LENGTH
    )
    mfccs_delta = librosa.feature.delta(mfccs_static)
    mfccs_delta2 = librosa.feature.delta(mfccs_static, order=2)
    
    # --- B. F0/Pitch Extraction (Static, Delta, DeltaDelta) ---
    pitches, magnitudes = librosa.piptrack(
        y=y, sr=sr, n_fft=N_FFT, hop_length=HOP_LENGTH, fmin=F_MIN, fmax=F_MAX
    )
    f0_static = np.array([pitches[magnitudes[:, t].argmax(), t] for t in range(pitches.shape[1])]).reshape(1, -1)
    
    f0_delta = librosa.feature.delta(f0_static, width=3, axis=1)
    f0_delta2 = librosa.feature.delta(f0_static, order=2, width=3, axis=1)

    # 2. Stack and Align Features
    min_len = min(mfccs_static.shape[1], f0_static.shape[1], f0_delta.shape[1], f0_delta2.shape[1])
    
    raw_features = np.vstack([
        mfccs_static[:, :min_len], 
        f0_static[:, :min_len],
        mfccs_delta[:, :min_len], 
        f0_delta[:, :min_len],
        mfccs_delta2[:, :min_len], 
        f0_delta2[:, :min_len]
    ])
    
    if raw_features.shape[0] != RAW_FEATURE_DIM:
        raise ValueError(f"Feature stacking error: Expected {RAW_FEATURE_DIM} features, got {raw_features.shape[0]}.")
        
    # 3. Condensation: Temporal Pooling (Start, Middle, End)
    total_frames = raw_features.shape[1]
    final_features = []
    
    frames_per_token = total_frames / num_syllables
    
    for i in range(num_syllables):
        # Precise floating point indexing
        start_frame = int(i * frames_per_token)
        end_frame = int((i + 1) * frames_per_token)
        
        # Ensure we catch the last frame
        if i == num_syllables - 1:
            end_frame = total_frames
        
        segment = raw_features[:, start_frame:end_frame]
        
        # Case 1: Empty/Tiny Segment (< 3 frames)
        if segment.shape[1] < 3:
            if segment.shape[1] == 0:
                token_vector = np.zeros(CONDENSED_FEATURE_DIM)
            else:
                mean_feat = np.mean(segment, axis=1)
                std_feat = np.std(segment, axis=1)
                token_vector = np.concatenate([mean_feat, std_feat] * 3)
            
        # Case 2: Normal Segment (>= 3 frames)
        else:
            seg_len = segment.shape[1]
            split_1 = seg_len // 3
            split_2 = 2 * (seg_len // 3)
            
            seg_start = segment[:, :split_1]
            seg_mid = segment[:, split_1:split_2]
            seg_end = segment[:, split_2:]
            
            parts = []
            for sub_seg in [seg_start, seg_mid, seg_end]:
                if sub_seg.shape[1] == 0:
                    parts.extend([np.zeros(RAW_FEATURE_DIM), np.zeros(RAW_FEATURE_DIM)])
                else:
                    parts.append(np.mean(sub_seg, axis=1))
                    parts.append(np.std(sub_seg, axis=1))
            
            token_vector = np.concatenate(parts)
        
        final_features.append(token_vector)
    
    return np.array(final_features)


# ==============================================================================
# MAIN EXTRACTION PIPELINE
# ==============================================================================

def extract_all_features(split_name):
    print(f"\n{'='*70}")
    print(f"EXTRACTING FEATURES FOR {split_name.upper()} SPLIT")
    print(f"{'='*70}")
    
    metadata_path = METADATA_DIR / f"{split_name}_metadata.json"
    try:
        with open(metadata_path, 'r', encoding='utf-8') as f:
            metadata = json.load(f)
    except FileNotFoundError:
        print(f"❌ ERROR: Metadata not found for {split_name} at {metadata_path}. Skipping.")
        return
        
    print(f"📊 Processing {len(metadata)} samples...")
    
    split_feature_dir = FEATURE_DIR / split_name
    split_feature_dir.mkdir(parents=True, exist_ok=True)
    
    success_count = 0
    
    for sample in tqdm(metadata, desc=f"Extracting {split_name}"):
        sample_id = sample['id']
        num_syllables = sample.get('num_syllables')
        if num_syllables is None or num_syllables <= 0:
             continue
        
        # --- FIX: Correct Audio Path Resolution ---
        # The metadata now contains paths like "synthetic_dataset/audio/train/file.wav"
        # We assume this path is relative to BASE_DIR (Project Root)
        audio_path = BASE_DIR / sample['audio_path']
        
        if not audio_path.exists():
            print(f"⚠️  Audio not found: {audio_path}")
            continue
        
        try:
            features = extract_and_condense_features(audio_path, num_syllables)
            
            if features.shape[0] != num_syllables:
                print(f"❌ Alignment Fail {sample_id}: Expected {num_syllables}, got {features.shape[0]}")
                continue
            
            feature_path = split_feature_dir / f"{sample_id}.npy"
            np.save(feature_path, features.astype(np.float32))
            success_count += 1
            
        except Exception as e:
            print(f"❌ Error {sample_id}: {e}")
            continue
    
    print(f"✅ Completed {split_name}. Successes: {success_count}/{len(metadata)}")


if __name__ == "__main__":
    
    print("="*70)
    print("ENHANCED BASELINE FEATURE EXTRACTION")
    print("Strategy: Temporal Pooling (Start, Middle, End)")
    print(f"Raw features per frame: {RAW_FEATURE_DIM}")
    print(f"Final condensed features per token: {CONDENSED_FEATURE_DIM}")
    
    # --- Extraction Execution ---
    for split in ['train', 'val', 'test']:
        extract_all_features(split)
    
    print("\n" + "="*70)
    print("FEATURE EXTRACTION COMPLETE")
    print("="*70)