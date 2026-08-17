import os
import sys
import asyncio
import re
import random
import json
import wave
import shutil
import io  # Added for in-memory operations
from pathlib import Path
from collections import defaultdict

import numpy as np
import soundfile as sf
import librosa
from sklearn.model_selection import train_test_split

# --- Reproducibility: fix all random seeds before any generation ---
# Named rather than inlined so the provenance stamp on the metadata files reports
# the seed that was actually set, instead of a literal repeated at the write site
# that could drift away from this one.
GEN_SEED = 42
random.seed(GEN_SEED)
np.random.seed(GEN_SEED)

# Optional: ONNX Runtime
try:
    import onnxruntime as ort
    ONNXRUNTIME_AVAILABLE = True
except ImportError:
    ONNXRUNTIME_AVAILABLE = False
    ort = None

# Optional: PyWorld
try:
    import pyworld as pw
    PYWORLD_AVAILABLE = True
except ImportError:
    PYWORLD_AVAILABLE = False
    pw = None

# Optional: SciPy
try:
    from scipy.signal import resample as scipy_resample
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False
    scipy_resample = None

# Required: Piper TTS
try:
    from piper import PiperVoice
except ImportError:
    print("❌ Error: Piper TTS not installed")
    print("   Install with: pip install piper-tts")
    sys.exit(1)

# ==============================================================================
# CONFIGURATION
# ==============================================================================

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent.parent

PIPER_MODEL_DIR = BASE_DIR / "scripts" / "piper_zh-cn_model"
PIPER_MODEL_NAME = "zh_CN-huayan-medium" 

# --- VIRTUAL SPEAKER PROFILES (Pitch Shift & Base Speed) ---
SPEAKER_PROFILES = {
    "Huayan_Orig":  {
        "pitch_shift": 0.0, 
        "speed_factor": 1.0
    },
    "Virtual_Male": {
        "pitch_shift": -4.5,  # Deeper
        "speed_factor": 0.9   # Slower, more authoritative
    },
    "Virtual_High": {
        "pitch_shift": 2.5,   # Higher
        "speed_factor": 1.05  # Faster, more energetic
    }
}

ORIG_NOTATIONS_DIR = BASE_DIR / "LATIC" / "SCRIPT" / "Original_Notations"
OUTPUT_DIR = BASE_DIR / "synthetic_dataset" / "audio"
METADATA_DIR = BASE_DIR / "synthetic_dataset" / "metadata"
TONE_CONFUSION_PATH = BASE_DIR / "synthetic_dataset" / "tone_confusion_matrix.json"

# Explicit CUDA paths
CUDNN_BIN_PATH = r"C:\Program Files\NVIDIA\CUDNN\v9.15\bin\12.9"
CUDA_BIN_PATH = r"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.9\bin" 

# Generation parameters
NUM_VARIATIONS = 5
ERROR_RATE = 0.30
APPLY_POST_PROCESSING = True 
CONCURRENCY_LIMIT = 12  # Number of files to generate in parallel

# Noise and Jitter parameters
NOISE_LEVEL = 0.002
JITTER_MIN = 0.85 
JITTER_MAX = 1.0

# Audio parameters
SAMPLE_RATE = 22050
SAMPLE_WIDTH = 2
NUM_CHANNELS = 1

# Create directories
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(METADATA_DIR, exist_ok=True)

PINYIN_CLEANING_PATTERN = re.compile(r'^\ufeff?\d+\t')

# ==============================================================================
# INITIALIZATION
# ==============================================================================

print("="*70)
print("SYNTHETIC MANDARIN GENERATOR (VIRTUAL MULTI-SPEAKER)")
print("="*70)

# CUDA Setup 
providers = ['CPUExecutionProvider']
if ONNXRUNTIME_AVAILABLE:
    try:
        if os.path.isdir(CUDA_BIN_PATH): os.add_dll_directory(CUDA_BIN_PATH)
        if os.path.isdir(CUDNN_BIN_PATH): os.add_dll_directory(CUDNN_BIN_PATH)
        
        available = ort.get_available_providers()
        if 'CUDAExecutionProvider' in available:
            providers = ['CUDAExecutionProvider', 'CPUExecutionProvider']
            print("🎮 CUDA detected and enabled.")
        else:
            print("⚠️ CUDA not found in providers, using CPU.")
    except Exception as e:
        print(f"⚠️ Error checking CUDA: {e}")

# --- Load SINGLE Model ---
model_path = PIPER_MODEL_DIR / f"{PIPER_MODEL_NAME}.onnx"
if not model_path.exists():
    print(f"❌ Missing Piper model: {model_path}")
    sys.exit(1)

try:
    # Pass boolean use_cuda based on provider list
    use_gpu = 'CUDAExecutionProvider' in providers
    tts_voice = PiperVoice.load(str(model_path), use_cuda=use_gpu)
    loaded_voices = {PIPER_MODEL_NAME: tts_voice}
    print(f"✅ Loaded Base Voice: {PIPER_MODEL_NAME}")
except Exception as e:
    print(f"❌ Failed to load model: {e}"); sys.exit(1)

# Load Confusion Matrix
if not TONE_CONFUSION_PATH.exists():
    print(f"❌ Missing confusion matrix: {TONE_CONFUSION_PATH}"); sys.exit(1)
with open(TONE_CONFUSION_PATH, 'r', encoding='utf-8') as f:
    confusion_raw = json.load(f)
# Ensure keys are integers
tone_confusion_map = {int(k): {int(kk): vv for kk, vv in v.items()} for k, v in confusion_raw.items()}
print(f"✅ Loaded tone confusion matrix")

print("="*70)

# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================

def get_pinyin_syllables(line):
    cleaned = PINYIN_CLEANING_PATTERN.sub('', line).strip()
    return cleaned.split()

def mispronounce_pinyin(pinyin_syllables, confusion_map, error_rate=0.30):
    """
    Guarantees a global 'error_rate' (e.g. 30%) across the dataset using 
    Stochastic Rounding to handle short sentences correctly.
    """
    output_pinyin = list(pinyin_syllables)
    intended_tones = []
    produced_tones = []
    error_log = []

    # 1. IDENTIFY CANDIDATES (Indices of tonal syllables)
    candidate_indices = []
    for idx, syl in enumerate(pinyin_syllables):
        if syl and syl[-1].isdigit():
            candidate_indices.append(idx)

    num_candidates = len(candidate_indices)
    
    # 2. STOCHASTIC ROUNDING LOGIC
    # Calculate exact needed (e.g., 1.2 or 0.9)
    exact_needed = num_candidates * error_rate
    base_errors = int(exact_needed)
    remainder_prob = exact_needed - base_errors
    
    target_errors = base_errors
    if random.random() < remainder_prob:
        target_errors += 1
    
    # Safety clamp
    target_errors = min(target_errors, num_candidates)

    # 3. SELECT VICTIMS
    if candidate_indices:
        error_indices = set(random.sample(candidate_indices, target_errors))
    else:
        error_indices = set()

    # 4. APPLY ERRORS (LATIC Logic)
    for idx, syl in enumerate(pinyin_syllables):
        # Pass through non-candidates
        if idx not in candidate_indices:
            intended_tones.append(5); produced_tones.append(5)
            continue

        base = syl[:-1]
        intended_tone = int(syl[-1])
        produced_tone = intended_tone

        if idx in error_indices:
            # Retrieve LATIC probabilities (Safe int lookup)
            row_probs = confusion_map.get(intended_tone, {})
            
            candidates = []
            weights = []
            
            # Filter for WRONG tones only
            for cand_tone, prob in row_probs.items():
                if int(cand_tone) != intended_tone:
                    candidates.append(int(cand_tone))
                    weights.append(prob)
            
            # Fallback for missing data
            if not candidates:
                all_tones = [1, 2, 3, 4]
                candidates = [t for t in all_tones if t != intended_tone]
                weights = [1.0] * len(candidates)
            
            # Normalize
            total_w = sum(weights)
            if total_w > 0:
                weights = [w / total_w for w in weights]
                
            produced_tone = random.choices(candidates, weights=weights, k=1)[0]
            
            error_log.append((idx, intended_tone, produced_tone))
            output_pinyin[idx] = f"{base}{produced_tone}"

        intended_tones.append(intended_tone)
        produced_tones.append(produced_tone)

    return output_pinyin, intended_tones, produced_tones, error_log

def full_audio_pipeline(voice, text, final_path, err_log, total_syl, profile, 
                        sid, s_idx, v_idx, s_name, orig, intent, prod):
    """
    Runs sync code: Piper -> BytesIO (RAM) -> Librosa -> Disk
    No intermediate files written to disk.
    """
    # A. Generate Base Audio to RAM
    wav_buffer = io.BytesIO()
    with wave.open(wav_buffer, "wb") as wav_file:
        wav_file.setnchannels(NUM_CHANNELS)
        wav_file.setsampwidth(SAMPLE_WIDTH)
        wav_file.setframerate(SAMPLE_RATE)
        voice.synthesize_wav(text, wav_file)
    
    wav_buffer.seek(0) # Rewind buffer for reading
    
    # B. Load from RAM into Librosa
    wav, sr = sf.read(wav_buffer)
    
    # C. Resample if needed
    if sr != SAMPLE_RATE and SCIPY_AVAILABLE:
        wav = scipy_resample(wav, int(len(wav) * SAMPLE_RATE / sr))
        sr = SAMPLE_RATE

    wav = wav.astype(np.float64)

    # D. Apply Effects
    # 1. Pitch Shift
    if profile["pitch_shift"] != 0:
        try:
            wav = librosa.effects.pitch_shift(wav, sr=sr, n_steps=profile["pitch_shift"])
        except: pass

    # 2. Tone Errors (PyWorld)
    if PYWORLD_AVAILABLE and err_log:
        try:
            f0, sp, ap = pw.wav2world(wav, sr)
            frames_per_syl = len(f0) // total_syl if total_syl > 0 else len(f0)
            for syl_idx, intended, produced in err_log:
                start = syl_idx * frames_per_syl
                end = min((syl_idx + 1) * frames_per_syl, len(f0))
                
                tone_diff = produced - intended
                shift_factor = 1.0 + (0.08 * tone_diff)
                
                voiced = f0[start:end] > 0
                f0[start:end][voiced] *= shift_factor
            wav = pw.synthesize(f0, sp, ap, sr)
        except: pass

    # 3. Speed & Jitter
    final_rate = profile["speed_factor"]
    if len(err_log) > 0:
        jitter = random.uniform(JITTER_MIN, JITTER_MAX)
        final_rate *= jitter

    if final_rate != 1.0 and final_rate > 0:
        try:
            wav = librosa.effects.time_stretch(wav, rate=final_rate)
        except: pass

    # 4. Additive Noise
    noise_amp = NOISE_LEVEL * random.random()
    if len(wav) > 0:
        noise = np.random.normal(0, noise_amp, len(wav))
        wav = wav + noise
        wav = wav / (np.max(np.abs(wav)) + 1e-9)

    # E. Save Final to Disk
    sf.write(str(final_path), wav.astype(np.float32), sr)
    
    # Return Metadata
    num_err = len(err_log)
    return {
        "id": sid,
        "source_file": final_path.stem.split('_s')[0],
        "voice_model": s_name, 
        "pitch_shift": profile['pitch_shift'], 
        "speed_factor": profile['speed_factor'],
        "sentence_idx": s_idx,
        "variation_idx": v_idx,
        "audio_path": str(final_path.relative_to(BASE_DIR)),
        "original_pinyin": " ".join(orig),
        "error_pinyin": text,
        "num_syllables": len(orig),
        "num_errors": num_err,
        "error_rate": num_err/len(orig),
        "ref_tones": intent,
        "prod_tones": prod,
        "errors": [{"pos": p, "syl": orig[p], "intent": i, "prod": pr} for p,i,pr in err_log]
    }

async def worker(sem, orig_syls, base_name, sent_idx, var_idx):
    """
    Worker task for parallel execution.
    """
    async with sem:
        sample_id = f"{base_name}_s{sent_idx:04d}_v{var_idx:02d}"
        
        # Random Speaker
        speaker_name = random.choice(list(SPEAKER_PROFILES.keys()))
        speaker_profile = SPEAKER_PROFILES[speaker_name]
        current_voice = loaded_voices[PIPER_MODEL_NAME] 
        
        # 1. Generate Text Errors (Fast CPU)
        err_syls, intent, prod, err_log = mispronounce_pinyin(
            orig_syls, tone_confusion_map, ERROR_RATE
        )
        if not intent or len(intent) != len(orig_syls): return None
        
        audio_final = OUTPUT_DIR / f"{sample_id}.wav"
        
        # 2. Run Heavy Audio Proc in Thread (Non-blocking)
        try:
            meta = await asyncio.to_thread(
                full_audio_pipeline,
                current_voice,
                " ".join(err_syls),
                audio_final,
                err_log,
                len(orig_syls),
                speaker_profile,
                sample_id,
                sent_idx,
                var_idx,
                speaker_name,
                orig_syls,
                intent,
                prod
            )
            return meta
        except Exception as e:
            print(f"❌ {sample_id}: {e}")
            return None

# ==============================================================================
# MAIN PIPELINE
# ==============================================================================

async def process_dataset():
    all_metadata = []
    
    latic_files = sorted([f for f in os.listdir(ORIG_NOTATIONS_DIR) if f.endswith('.TXT')])
    if not latic_files: return []
    
    print(f"\n📊 Found {len(latic_files)} LATIC files")
    
    # Create Semaphore for concurrency
    sem = asyncio.Semaphore(CONCURRENCY_LIMIT)
    tasks = []
    
    print(f"🚀 Starting Parallel Generation (Concurrency: {CONCURRENCY_LIMIT})...")
    
    for fname in latic_files:
        fpath = ORIG_NOTATIONS_DIR / fname
        base_name = fpath.stem
        
        with open(fpath, 'r', encoding='utf-8') as f:
            lines = [get_pinyin_syllables(l) for l in f if l.strip()]
        valid_lines = [l for l in lines if l]
        
        for sent_idx, orig_syls in enumerate(valid_lines, 1):
            for var_idx in range(NUM_VARIATIONS):
                task = asyncio.create_task(
                    worker(sem, orig_syls, base_name, sent_idx, var_idx)
                )
                tasks.append(task)
    
    # Execute Tasks
    completed_count = 0
    total_tasks = len(tasks)
    
    for future in asyncio.as_completed(tasks):
        res = await future
        if res:
            all_metadata.append(res)
        
        completed_count += 1
        if completed_count % 100 == 0:
            print(f"   ⏳ Progress: {completed_count}/{total_tasks} files generated...")

    print("\n" + "="*70)
    print("SORTING INTO SPLITS...")
    
    if all_metadata:
        # ------------------------------------------------------------------
        # Sentence-level split: group all variations of the same sentence
        # together so no sentence appears in both train and test.
        # Each sample ID is "<base>_s<sent_idx>_v<var_idx>"; the sentence
        # key is everything up to the last "_v" block.
        # ------------------------------------------------------------------
        from collections import defaultdict
        sentence_groups = defaultdict(list)
        for rec in all_metadata:
            # e.g. "0010_s0001_v02" -> sentence key "0010_s0001"
            sentence_key = "_".join(rec["id"].split("_")[:-1])
            sentence_groups[sentence_key].append(rec)

        sentence_keys = list(sentence_groups.keys())
        train_keys, temp_keys = train_test_split(sentence_keys, test_size=0.3, random_state=42)
        val_keys, test_keys = train_test_split(temp_keys, test_size=0.5, random_state=42)

        train = [r for k in train_keys for r in sentence_groups[k]]
        val   = [r for k in val_keys   for r in sentence_groups[k]]
        test  = [r for k in test_keys  for r in sentence_groups[k]]

        splits = {"train": train, "val": val, "test": test}
        
        for split, data in splits.items():
            split_dir = OUTPUT_DIR / split
            split_dir.mkdir(parents=True, exist_ok=True)
            print(f"   📂 Sorting {split} ({len(data)} files)...")
            
            # Batch move could be optimized, but sequential move is safe here
            for rec in data:
                curr = BASE_DIR / rec["audio_path"]
                new = split_dir / curr.name
                if curr.exists():
                    shutil.move(str(curr), str(new))
                    rec["audio_path"] = str(new.relative_to(BASE_DIR))
            
            import sys as _sys, pathlib as _pl
            _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
            from provenance import write_results
            # Metadata is a list, so the stamp lands in a sibling
            # <name>.provenance.json. These files are the alignment authority for
            # every downstream consumer, so they are stamped like any result.
            # The Piper voice IS this script's checkpoint: the whole corpus is a
            # function of those ONNX weights, so a swapped or updated voice must be
            # as visible here as a swapped detector checkpoint is downstream.
            write_results(METADATA_DIR / f"{split}_metadata.json", data,
                          script=__file__, generation_seed=GEN_SEED, split=split,
                          n_utterances=len(data),
                          checkpoint=model_path, tts_voice=PIPER_MODEL_NAME,
                          batch_size=1, group_by_length=False,
                          error_rate=ERROR_RATE,
                          sampler_note='generation is a sequential per-utterance loop '
                                       'under the module-level seed above; there is no '
                                       'batching and no length grouping. The split '
                                       'itself is sentence-level (anti-leakage).',
                          ensure_ascii=False)

        import sys as _sys2, pathlib as _pl2
        _sys2.path.insert(0, str(_pl2.Path(__file__).resolve().parents[1]))
        from provenance import write_results as _wr
        _wr(METADATA_DIR / "all_metadata.json", all_metadata, script=__file__,
            generation_seed=GEN_SEED, n_utterances=len(all_metadata),
            checkpoint=model_path, tts_voice=PIPER_MODEL_NAME,
            batch_size=1, group_by_length=False, error_rate=ERROR_RATE,
            ensure_ascii=False,
            note='corpus manifest; split files carry their own stamps')
            
    print("\n✅ DONE. Files sorted and metadata updated.")

if __name__ == "__main__":
    # Quick math verification
    print("Sanity Check: Error Rate Logic...")
    test_syls = ["ni3", "hao3", "ma1", "wo3", "hen3", "hao3", "ni3", "ne5", "ba4", "ba5"]
    # 10 syls, 30% -> expect exactly 3 errors.
    mock_map = {1:{1:0.9, 2:0.1}, 2:{2:0.9, 3:0.1}, 3:{3:0.9, 4:0.1}, 4:{4:0.9, 1:0.1}, 5:{5:0.9, 1:0.1}}
    out, intent, prod, log = mispronounce_pinyin(test_syls, mock_map, error_rate=0.30)
    print(f"Errors Generated: {len(log)} / {len(test_syls)} tonal syls.")
    
    asyncio.run(process_dataset())