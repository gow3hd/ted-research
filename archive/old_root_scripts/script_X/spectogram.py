import sys
import os
import json
import librosa
import librosa.display
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# --- CONFIGURATION ---
BASE_DIR = Path(__file__).resolve().parent.parent.parent
METADATA_PATH = BASE_DIR / "synthetic_dataset" / "metadata" / "test_metadata.json"
OUTPUT_PATH = BASE_DIR / "synthetic_dataset" / "results" / "artifact_analysis_side_by_side.png"

def plot_artifact_spectrogram(correct_path, error_path, output_file):
    print(f"   Processing pair for Artifact Analysis...")
    
    # 1. Load Audio
    y_corr, sr = librosa.load(correct_path, sr=22050)
    y_err, _ = librosa.load(error_path, sr=22050)

    # 2. Trim to match exact length
    min_len = min(len(y_corr), len(y_err))
    y_corr = y_corr[:min_len]
    y_err = y_err[:min_len]
    duration = min_len / sr
    
    print(f"   ⏱️  Duration: {duration:.2f}s")

    # 3. HIGH RESOLUTION SETTINGS
    n_fft = 1024
    hop_length = 128 
    
    D_corr = librosa.amplitude_to_db(np.abs(librosa.stft(y_corr, n_fft=n_fft, hop_length=hop_length)), ref=np.max)
    D_err = librosa.amplitude_to_db(np.abs(librosa.stft(y_err, n_fft=n_fft, hop_length=hop_length)), ref=np.max)

    # 4. Dynamic Width Calculation (Adjusted for Side-by-Side)
    # Since we are plotting 2 images horizontally, we need more width.
    # We calculate width based on duration, but ensure a minimum of 12 inches for the pair.
    total_width = max(12, duration * 6.0) 
    total_width = min(24, total_width) # Cap at 24 inches to prevent errors
    
    print(f"   📐 Figure Size: ({total_width:.1f} x 5.0) inches")
    
    # --- CHANGE: (1, 2) creates 1 Row, 2 Columns ---
    # sharey=True ensures the Frequency axis aligns perfectly across both
    fig, ax = plt.subplots(1, 2, figsize=(total_width, 5), sharey=True, constrained_layout=True)

    # --- PLOT 1: NATURAL (Left) ---
    librosa.display.specshow(D_corr, sr=sr, hop_length=hop_length, x_axis='time', y_axis='log', 
                             ax=ax[0], cmap='inferno', vmin=-80, vmax=0)
    ax[0].set_title('Natural Speech (Ground Truth)', fontsize=14, fontweight='bold', color='#333333')
    ax[0].set_ylabel('Frequency (Hz)', fontsize=12)
    ax[0].set_xlabel('Time (s)', fontsize=12) # Add X label to left plot too
    ax[0].set_ylim(20, 8000)
    
    # Annotation (Left)
    ax[0].text(0.02, 0.9, "Smooth Harmonic Texture", transform=ax[0].transAxes, 
               color='white', fontsize=10, bbox=dict(facecolor='black', alpha=0.5))

    # --- PLOT 2: SYNTHETIC (Right) ---
    librosa.display.specshow(D_err, sr=sr, hop_length=hop_length, x_axis='time', y_axis='log', 
                             ax=ax[1], cmap='inferno', vmin=-80, vmax=0)
    ax[1].set_title('Synthetic (Artifacts Visible)', fontsize=14, fontweight='bold', color='#D62728')
    # ax[1].set_ylabel('') # Hide Y label on the second plot since they share it
    ax[1].set_xlabel('Time (s)', fontsize=12)
    ax[1].set_ylim(20, 8000)

    # Annotation (Right)
    ax[1].text(0.02, 0.9, "Vertical Lines / Phasiness", transform=ax[1].transAxes, 
               color='white', fontsize=10, bbox=dict(facecolor='red', alpha=0.5))

    # Colorbar (Placed to the right of the entire group)
    cbar = fig.colorbar(ax[0].collections[0], ax=ax, orientation='vertical', pad=0.02)
    cbar.set_label('Intensity (dB)', rotation=270, labelpad=15)

    output_file.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_file, dpi=300)
    print(f"✅ Saved Side-by-Side Analysis to {output_file}")

# --- MAIN ---
if __name__ == "__main__":
    if not METADATA_PATH.exists():
        print("❌ Metadata missing."); sys.exit(1)

    with open(METADATA_PATH, 'r', encoding='utf-8') as f:
        meta = json.load(f)

    correct_files = [m for m in meta if m.get('num_errors', 0) == 0]
    error_files = [m for m in meta if m.get('num_errors', 0) > 0]

    # Sort descending
    correct_files.sort(key=lambda x: x.get('num_syllables', 0), reverse=True)

    found_pair = None

    print("🔍 Searching for longest pair...")
    for c in correct_files:
        syllables = c.get('num_syllables', 0)
        match = next((e for e in error_files if e.get('num_syllables') == syllables), None)
        
        if match:
            path_c = BASE_DIR / c['audio_path']
            path_e = BASE_DIR / match['audio_path']
            if path_c.exists() and path_e.exists():
                print(f"✅ Selected Pair: {syllables} syllables")
                found_pair = (path_c, path_e)
                break 

    if found_pair:
        plot_artifact_spectrogram(found_pair[0], found_pair[1], OUTPUT_PATH)
    else:
        print("❌ No matching pairs found.")