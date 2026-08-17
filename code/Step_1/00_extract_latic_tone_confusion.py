# scripts/00_extract_latic_tone_confusion.py

import re
import os
import json
from collections import Counter, defaultdict
from pathlib import Path

def extract_tones_from_line(text):
    """Extract tone numbers from pinyin string like 'ma1 hao3 ma5'."""
    # Remove BOM and line numbers if present
    text = re.sub(r'^\ufeff?\d+\t', '', text)
    # Find all pinyin syllables with tones
    syllables = text.strip().split()
    tones = []
    for syl in syllables:
        if syl and syl[-1].isdigit():
            tones.append(int(syl[-1]))
    return tones

def build_latic_confusion_matrix(orig_dir, test_dir, output_json="tone_confusion_matrix.json"):
    """
    Build empirical tone confusion matrix from LATIC corpus.
    
    Compares Original_Notations (ground truth) with Testing_Notations (learner output).
    Returns normalized probabilities for each tone substitution.
    """
    
    # Count all tone pairs (intended → produced)
    confusion_counts = Counter()
    correct_counts = Counter()  # Track correct productions too
    
    orig_path = Path(orig_dir)
    test_path = Path(test_dir)
    
    if not orig_path.exists():
        raise FileNotFoundError(f"Original notations not found: {orig_dir}")
    if not test_path.exists():
        raise FileNotFoundError(f"Testing notations not found: {test_dir}")
    
    processed_files = 0
    
    for fname in os.listdir(orig_dir):
        if not fname.endswith('.TXT'):
            continue
            
        orig_file = orig_path / fname
        test_file = test_path / fname
        
        if not test_file.exists():
            print(f"⚠️  Missing test file for {fname}, skipping...")
            continue
        
        with open(orig_file, 'r', encoding='utf-8') as f_orig, \
             open(test_file, 'r', encoding='utf-8') as f_test:
            
            for line_orig, line_test in zip(f_orig, f_test):
                orig_tones = extract_tones_from_line(line_orig)
                test_tones = extract_tones_from_line(line_test)
                
                # Align tones (handle length mismatches gracefully)
                min_len = min(len(orig_tones), len(test_tones))
                
                for i in range(min_len):
                    intended = orig_tones[i]
                    produced = test_tones[i]
                    
                    if intended == produced:
                        correct_counts[intended] += 1
                    else:
                        confusion_counts[(intended, produced)] += 1
        
        processed_files += 1
    
    print(f"\n✅ Processed {processed_files} file pairs from LATIC")
    
    # Build confusion matrix with probabilities
    # For each intended tone, calculate P(produced | intended)
    
    confusion_matrix = {}
    total_by_intended = defaultdict(int)
    
    # First pass: count totals per intended tone
    for (intended, produced), count in confusion_counts.items():
        total_by_intended[intended] += count
    
    # Add correct productions to totals
    for intended, count in correct_counts.items():
        total_by_intended[intended] += count
    
    # Second pass: normalize to probabilities
    for intended in [1, 2, 3, 4, 5]:  # All Mandarin tones + neutral
        if total_by_intended[intended] == 0:
            # No data for this tone, keep it correct by default
            confusion_matrix[intended] = {intended: 1.0}
            continue
        
        tone_probs = {}
        
        # Add error probabilities
        for (intent, produced), count in confusion_counts.items():
            if intent == intended:
                prob = count / total_by_intended[intended]
                tone_probs[produced] = round(prob, 4)
        
        # Add correct production probability
        correct_prob = correct_counts.get(intended, 0) / total_by_intended[intended]
        tone_probs[intended] = round(correct_prob, 4)
        
        confusion_matrix[intended] = tone_probs
    
    # Save to JSON
    output_path = Path(output_json)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Convert keys to strings for JSON compatibility
    confusion_matrix_json = {
        str(k): {str(kk): vv for kk, vv in sorted(v.items())} 
        for k, v in sorted(confusion_matrix.items())
    }
    
    import sys as _sys, pathlib as _pl
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
    from provenance import write_results
    write_results(output_path, confusion_matrix_json, script=__file__,
                  batch_size=1, group_by_length=False,
                  source='LATIC Original_Notations vs Testing_Notations',
                  checkpoint_note='no checkpoint: this is a tally over the LATIC '
                                  'annotation columns, not a model output. Nothing was '
                                  'inferred, so there are no weights to fingerprint.',
                  seed_note='no seed field: counting is deterministic, nothing is '
                            'sampled or shuffled. Absence is determinism, not omission.',
                  sampler_note='sequential pass over annotation rows; batch_size=1 and '
                               'group_by_length=False are structural — there is no '
                               'batching in this script.')
    
    # Print summary statistics
    print("\n" + "="*70)
    print("LATIC EMPIRICAL TONE CONFUSION MATRIX")
    print("="*70)
    
    for intended in [1, 2, 3, 4, 5]:
        if intended not in confusion_matrix:
            continue
        
        print(f"\nIntended Tone {intended}:")
        probs = confusion_matrix[intended]
        
        # Sort by probability (descending)
        for produced, prob in sorted(probs.items(), key=lambda x: x[1], reverse=True):
            if intended == produced:
                print(f"  → Tone {produced} (CORRECT): {prob:.4f} ({prob*100:.2f}%)")
            else:
                print(f"  → Tone {produced} (ERROR):   {prob:.4f} ({prob*100:.2f}%)")
    
    # Calculate overall error rate
    total_correct = sum(correct_counts.values())
    total_errors = sum(confusion_counts.values())
    total_tones = total_correct + total_errors
    error_rate = total_errors / total_tones if total_tones > 0 else 0
    
    print("\n" + "="*70)
    print(f"Overall Statistics:")
    print(f"  Total tones analyzed: {total_tones:,}")
    print(f"  Correct productions: {total_correct:,} ({total_correct/total_tones*100:.2f}%)")
    print(f"  Tone errors: {total_errors:,} ({error_rate*100:.2f}%)")
    print("="*70)
    
    print(f"\n✅ Confusion matrix saved to: {output_path}")
    
    return confusion_matrix

if __name__ == "__main__":
    # Get the directory of the current script (Step_1)
    SCRIPT_DIR = Path(__file__).resolve().parent
    
    # Go up two levels to get the Project Root (LATIC_Synthetic_Generator)
    # SCRIPT_DIR (Step_1) -> .parent (scripts) -> .parent (Project Root)
    PROJECT_ROOT = SCRIPT_DIR.parent.parent

    print(f"📂 Project Root detected as: {PROJECT_ROOT}")

    # Define paths relative to the Project Root
    ORIG_DIR = PROJECT_ROOT / "LATIC" / "SCRIPT" / "Original_Notations"
    TEST_DIR = PROJECT_ROOT / "LATIC" / "SCRIPT" / "Testing_Notations"
    OUTPUT_JSON = PROJECT_ROOT / "synthetic_dataset" / "tone_confusion_matrix.json"
    
    # Debug print to verify paths before running
    print(f"🔍 Looking for LATIC at: {ORIG_DIR}")

    confusion_matrix = build_latic_confusion_matrix(
        str(ORIG_DIR),
        str(TEST_DIR),
        str(OUTPUT_JSON)
    )
