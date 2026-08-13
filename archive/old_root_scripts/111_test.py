import os
import glob
import soundfile as sf
from pathlib import Path

# Base directory where your audio is stored
AUDIO_ROOT = r"D:\Study\Research\Code\LATIC_Synthetic_Generator\scripts\synthetic_dataset\audio"

print(f"🔍 Scanning for WAV files in: {AUDIO_ROOT}")

# 1. Find the first WAV file automatically
wav_files = list(Path(AUDIO_ROOT).rglob("*.wav"))

if not wav_files:
    print("❌ ERROR: No .wav files found in the folder!")
    print("   Please check if you generated the dataset correctly.")
    exit()

TEST_FILE = str(wav_files[0])
print(f"✅ Found file: {TEST_FILE}")
print("-" * 40)

# 2. Test SoundFile (Primary Driver)
print("🧪 Testing SoundFile...")
try:
    data, samplerate = sf.read(TEST_FILE)
    print(f"   ✅ Success! Shape: {data.shape}, Rate: {samplerate}")
except Exception as e:
    print(f"   ❌ FAIL: {e}")

# 3. Test Torchaudio (Backup Driver)
print("\n🧪 Testing Torchaudio...")
try:
    waveform, sample_rate = torchaudio.load(TEST_FILE)
    print(f"   ✅ Success! Shape: {waveform.shape}, Rate: {sample_rate}")
except Exception as e:
    print(f"   ❌ FAIL: {e}")
    
print("-" * 40)
if "✅ Success!" in str(data) or "✅ Success!" in str(waveform):
    print("🚀 Audio drivers are WORKING. You can retry training.")
else:
    print("💥 Audio drivers are BROKEN on this machine.")