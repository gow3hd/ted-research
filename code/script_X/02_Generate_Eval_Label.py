import json
import numpy as np
import os
import re


# --- Configuration ---
METADATA_DIR = "synthetic_dataset/metadata" 
TEST_METADATA_PATH = os.path.join(METADATA_DIR, "test_metadata.json")


# Define output paths for the required evaluation arrays
OUTPUT_DIR = "synthetic_dataset/evaluation_data"
os.makedirs(OUTPUT_DIR, exist_ok=True)


REF_TONES_PATH = os.path.join(OUTPUT_DIR, "reference_tones.json")
PROD_TONES_PATH = os.path.join(OUTPUT_DIR, "produced_tones.json")
TRUE_ERROR_LABELS_PATH = os.path.join(OUTPUT_DIR, "true_error_labels.json")


# --- Helper Function to Extract Tones from Pinyin ---


def extract_tones_from_pinyin(pinyin_string):
    """
    Extract tone numbers from a pinyin string.
    
    Examples:
        "ni3 hao3" -> [3, 3]
        "zhong1 guo2" -> [1, 2]
        "ma5" or "ma0" -> [5] (neutral tone)
    
    Returns:
        List of integers representing tones (1-5, where 5 is neutral)
    """
    # Split by spaces to get individual syllables
    syllables = pinyin_string.strip().split()
    
    tones = []
    for syllable in syllables:
        # Extract the tone number at the end of each syllable
        # Match digit at the end: tone numbers are 0-5
        match = re.search(r'(\d)$', syllable)
        if match:
            tone = int(match.group(1))
            # Convert tone 0 (neutral) to 5 for consistency
            if tone == 0:
                tone = 5
            tones.append(tone)
    
    return tones


# --- Function to Extract and Save Arrays ---


def generate_evaluation_labels():
    """
    Parses the test metadata to extract the ground truth labels needed for evaluation.
    """
    try:
        with open(TEST_METADATA_PATH, 'r', encoding='utf-8') as f:
            test_metadata = json.load(f)
    except FileNotFoundError:
        print(f"ERROR: Test metadata not found at {TEST_METADATA_PATH}. Check file path.")
        return


    # --- 1. Extract Sequences from Metadata ---
    reference_tones_seq = []
    produced_tones_seq = []


    for entry in test_metadata:
        # Keys as written by 01_generate_synthetic_audio.py
        ref_pinyin = entry.get("original_pinyin", "")
        prod_pinyin = entry.get("error_pinyin", "")
        
        # Extract tone sequences
        ref_tones = extract_tones_from_pinyin(ref_pinyin)
        prod_tones = extract_tones_from_pinyin(prod_pinyin)
        
        # Extend the full sequences
        reference_tones_seq.extend(ref_tones)
        produced_tones_seq.extend(prod_tones)


    # Convert to NumPy arrays
    reference_tones_Y = np.array(reference_tones_seq, dtype=int)
    produced_tones_ERROR = np.array(produced_tones_seq, dtype=int)


    # --- 2. Generate the TRUE ERROR SIGNAL (Binary Ground Truth) ---
    # 1 = Error (Ref Tone != Produced Tone); 0 = Correct
    true_error_labels_binary = (reference_tones_Y != produced_tones_ERROR).astype(int)


    # --- 3. Print Statistics ---
    print(f"\n{'='*70}")
    print(f"EVALUATION LABEL GENERATION")
    print(f"{'='*70}")
    print(f"Total samples: {len(test_metadata)}")
    print(f"Total syllables: {len(reference_tones_Y)}")
    print(f"Total errors: {true_error_labels_binary.sum()}")
    print(f"Error rate: {true_error_labels_binary.mean():.2%}")


    # --- 4. Save the Files ---
    # These three are the ground truth every TED metric is scored against, so they
    # are stamped like any result. They are lists, so each stamp lands in a sibling
    # <name>.provenance.json. No model is involved — the only thing that can change
    # them is the test metadata, which is hashed below.
    import sys as _sys, pathlib as _pl
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
    from provenance import write_results, input_fingerprint

    _prov = dict(
        script=__file__,
        source_metadata=input_fingerprint(TEST_METADATA_PATH),
        n_utterances=len(test_metadata),
        n_syllables=int(len(reference_tones_Y)),
        n_errors=int(true_error_labels_binary.sum()),
        error_rate=float(true_error_labels_binary.mean()),
        checkpoint_note='no model loaded: these are ground-truth labels derived '
                        'arithmetically from the test metadata hashed above.',
        seed_note='no seed field: the derivation is deterministic (a ref != prod '
                  'comparison over a fixed metadata file); nothing is sampled.',
        ordering='flat concatenation in test_metadata order — the SAME global-position '
                 'convention Step_2/05 scores against, and equally invalid for any '
                 'length-grouped prediction dump.',
    )

    # 4a. REFERENCE TONES
    write_results(REF_TONES_PATH, reference_tones_Y.tolist(),
                  content='reference (target) tone per syllable', **_prov)
    print(f"\n✅ Saved Reference Tones (Y_ref) to: {REF_TONES_PATH}")


    # 4b. PRODUCED TONES
    write_results(PROD_TONES_PATH, produced_tones_ERROR.tolist(),
                  content='produced (synthesized) tone per syllable', **_prov)
    print(f"✅ Saved Produced Tones (Y_prod) to: {PROD_TONES_PATH}")


    # 4c. TRUE ERROR LABELS
    write_results(TRUE_ERROR_LABELS_PATH, true_error_labels_binary.tolist(),
                  content='binary error label per syllable (1 = ref != prod)', **_prov)
    print(f"✅ Saved True Binary Error Labels (Y_true) to: {TRUE_ERROR_LABELS_PATH}")
    
    print(f"\n{'='*70}")
    print("NOTE: Model predictions must be generated separately by running")
    print("the trained model on the test set.")
    print(f"{'='*70}")


if __name__ == "__main__":
    generate_evaluation_labels()
