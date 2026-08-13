"""
fix_paper_docx.py
=================
Run this script once from the command line:
    python fix_paper_docx.py

It will:
  1. Unpack the .docx
  2. Search and report all flagged terms with surrounding context
  3. Apply safe automatic fixes (terminology, labels)
  4. Save a corrected copy: "...FIXED.docx"
  5. Print a checklist of items that still need your manual attention

Requirements: Python 3 standard library only (zipfile, shutil, re, os)
"""

import zipfile, shutil, re, os, json
from pathlib import Path
from copy import deepcopy

# ── Paths ──────────────────────────────────────────────────────────────────
HERE   = Path(__file__).resolve().parent
DOCX_IN  = HERE / "Leveraging Synthetic Mandarin Speech and Empirical Tone Simulation for Data-extended(1).docx"
DOCX_OUT = HERE / "Leveraging Synthetic Mandarin Speech and Empirical Tone Simulation FIXED.docx"
UNPACK   = HERE / "_docx_fix_tmp"
REPORT   = HERE / "docx_fix_report.txt"

assert DOCX_IN.exists(), f"ERROR: Cannot find {DOCX_IN}"

# ── Step 1: Unpack ─────────────────────────────────────────────────────────
if UNPACK.exists():
    shutil.rmtree(UNPACK)
UNPACK.mkdir()
with zipfile.ZipFile(DOCX_IN, 'r') as z:
    z.extractall(UNPACK)
print(f"✅ Unpacked to {UNPACK}")

# ── Step 2: Load document.xml ──────────────────────────────────────────────
doc_xml_path = UNPACK / "word" / "document.xml"
with open(doc_xml_path, 'r', encoding='utf-8') as f:
    xml = f.read()

# Strip XML tags for plain-text searching (keep original xml intact for edits)
def strip_tags(s):
    return re.sub(r'<[^>]+>', ' ', s)

plain_text = strip_tags(xml)
plain_text_norm = re.sub(r'\s+', ' ', plain_text)

report_lines = ["=" * 72,
                "DOCX FIX REPORT",
                "=" * 72, ""]

# ── Step 3: SEARCH for flagged terms ──────────────────────────────────────
def find_context(text, pattern, label, n_chars=220):
    """Find all matches and show surrounding context."""
    hits = []
    for m in re.finditer(pattern, text, re.IGNORECASE):
        start = max(0, m.start() - n_chars)
        end   = min(len(text), m.end() + n_chars)
        snippet = "..." + text[start:end].strip() + "..."
        hits.append(snippet)
    if hits:
        report_lines.append(f"── {label} ({len(hits)} occurrence(s)) ──")
        for i, h in enumerate(hits, 1):
            report_lines.append(f"  [{i}] {h}")
        report_lines.append("")
    return len(hits)

print("\n🔍 Searching for flagged terms...")
n_balanced   = find_context(plain_text_norm, r'\bbalanced\b',              "CLAIM: 'balanced' test set")
n_onset      = find_context(plain_text_norm, r'\b(onset|nucleus|coda)\b',  "TERMINOLOGY: Onset/Nucleus/Coda")
n_table3     = find_context(plain_text_norm, r'[Tt]able\s*(3|III)\b',      "MISSING TABLE: Table 3 / Table III")
n_phasevoc   = find_context(plain_text_norm, r'phase\s*vocoder',           "ATTRIBUTION: Phase Vocoder")
n_world      = find_context(plain_text_norm, r'\bworld\s+vocoder\b|\bpyworld\b', "ATTRIBUTION: WORLD vocoder / pyworld")
n_mfcc_param = find_context(plain_text_norm, r'(?:n_mfcc|hop.length|n_fft|F_?(?:min|max)|MFCC\s+\d)', "MFCC parameters")
n_pitch_val  = find_context(plain_text_norm, r'(?:semitone|pitch.shift|speed.factor|\-\d+\.\d+\s*semi)', "Speaker profile values")

# ── Step 4: AUTOMATIC FIXES ────────────────────────────────────────────────
print("\n🔧 Applying automatic XML fixes...")
original_xml = xml  # keep a copy to diff

fixes_applied = []

def replace_xml_text(xml, old, new, label):
    """Replace plain text that appears inside w:t elements."""
    count = xml.count(old)
    if count:
        xml = xml.replace(old, new)
        fixes_applied.append(f"  ✅ {label}: replaced {count}× '{old}' → '{new}'")
    return xml

# 4a. Onset / Nucleus / Coda → Initial Third / Medial Third / Final Third
xml = replace_xml_text(xml, "REGION 1: ONSET",   "REGION 1: INITIAL THIRD",  "Pooling fig label")
xml = replace_xml_text(xml, "REGION 2: NUCLEUS", "REGION 2: MEDIAL THIRD",   "Pooling fig label")
xml = replace_xml_text(xml, "REGION 3: CODA",    "REGION 3: FINAL THIRD",    "Pooling fig label")
xml = replace_xml_text(xml, "Region 1: Onset",   "Region 1: Initial Third",  "Pooling fig label")
xml = replace_xml_text(xml, "Region 2: Nucleus", "Region 2: Medial Third",   "Pooling fig label")
xml = replace_xml_text(xml, "Region 3: Coda",    "Region 3: Final Third",    "Pooling fig label")
# In-sentence usage
xml = replace_xml_text(xml, "onset, nucleus, and coda", "initial, medial, and final thirds", "Pooling terminology")
xml = replace_xml_text(xml, "Onset, Nucleus, and Coda", "Initial, Medial, and Final Thirds", "Pooling terminology")
xml = replace_xml_text(xml, "onset/nucleus/coda",        "initial/medial/final third",        "Pooling terminology")
xml = replace_xml_text(xml, "Onset/Nucleus/Coda",        "Initial/Medial/Final Third",        "Pooling terminology")

# 4b. "42 dim per frame" → "252-dim per syllable (after temporal pooling)"
xml = replace_xml_text(xml, "42 dim per frame",   "252-dim per syllable (after temporal pooling)", "Arch fig label")
xml = replace_xml_text(xml, "42-dim per frame",   "252-dim per syllable (after temporal pooling)", "Arch fig label")
xml = replace_xml_text(xml, "42 dimensions per frame", "252 dimensions per syllable (after temporal pooling)", "Arch fig label")

# 4c. "DSP Pitch Shift" / "DSP pitch shift" in figures / text
xml = replace_xml_text(xml, "DSP Pitch Shift (Artifacts)",
                        "Phase Vocoder (Speaker Profile) + WORLD Vocoder F0 Mod. (Tone Error Injection)",
                        "Pipeline fig label")
xml = replace_xml_text(xml, "DSP pitch shift",
                        "phase vocoder (speaker profiles) and WORLD vocoder F0 modification (tone error injection)",
                        "Pipeline attribution text")

# 4d. "balanced test set" / "balanced test" → clarify imbalance
xml = replace_xml_text(xml, "balanced test set",
                        "test set (approximately 70% correct, 30% error — reflecting the injected error rate)",
                        "Balance claim")
xml = replace_xml_text(xml, "a balanced evaluation set",
                        "an evaluation set with approximately 70% correct and 30% error tokens",
                        "Balance claim")

# 4e. "activity ratio" metric mention
xml = replace_xml_text(xml, "activity ratio",    "per-frame tone accuracy",  "Metric name")
xml = replace_xml_text(xml, "activity_ratio",    "eval_tone_accuracy",       "Metric name")

# ── Step 5: Check bibliography for obvious duplicates ──────────────────────
# Load bibliography XML if it exists separately
bib_notes = []
bib_paths = list((UNPACK / "word").glob("endnotes*.xml")) + \
            list((UNPACK / "word").glob("footnotes*.xml"))
for bp in bib_paths:
    with open(bp, 'r', encoding='utf-8') as f:
        bib_xml = f.read()
    bib_plain = re.sub(r'\s+', ' ', strip_tags(bib_xml))
    # Look for duplicate venue strings (e.g. same conference name twice)
    venues = re.findall(r'(?:Interspeech|ICASSP|ACL|EMNLP|NAACL|IEEE|arXiv)[^<]{0,80}', bib_plain)
    seen = {}
    for v in venues:
        key = v[:40].lower().strip()
        seen[key] = seen.get(key, 0) + 1
    dups = {k: c for k, c in seen.items() if c > 1}
    if dups:
        bib_notes.append(f"Possible duplicate venue entries in {bp.name}: {dups}")

# ── Step 6: Save fixed XML and repack ─────────────────────────────────────
with open(doc_xml_path, 'w', encoding='utf-8') as f:
    f.write(xml)

with zipfile.ZipFile(DOCX_OUT, 'w', zipfile.ZIP_DEFLATED) as zout:
    for fpath in UNPACK.rglob('*'):
        if fpath.is_file():
            zout.write(fpath, fpath.relative_to(UNPACK))

shutil.rmtree(UNPACK)
print(f"✅ Fixed document saved → {DOCX_OUT.name}")

# ── Step 7: Build report ───────────────────────────────────────────────────
report_lines += ["", "=" * 72, "AUTOMATIC FIXES APPLIED", "=" * 72, ""]
if fixes_applied:
    report_lines += fixes_applied
else:
    report_lines.append("  (No automatic text matches found — terms may be in different casing or split across XML runs)")

report_lines += ["", "=" * 72, "BIBLIOGRAPHY NOTES", "=" * 72, ""]
if bib_notes:
    report_lines += bib_notes
else:
    report_lines.append("  No obvious duplicate venue strings detected in footnotes/endnotes.")

report_lines += ["", "=" * 72,
"MANUAL ACTION ITEMS — these cannot be fixed automatically", "=" * 72, "",
"  1. TABLE 3: If 'Table 3' is referenced in the text but does not appear",
"     in the document, either add the table or remove all references to it.",
f"     (Found {n_table3} reference(s) — check whether the actual table exists.)",
"",
"  2. BIBLIOGRAPHY DUPLICATES: Open the fixed docx and scan the reference",
"     list for the same paper or conference cited twice. Remove duplicates.",
"",
"  3. MFCC PARAMETERS: Verify the paper states exactly:",
"     SAMPLE_RATE=22050 Hz, N_MFCC=13, N_FFT=2048, HOP_LENGTH=512,",
"     F_MIN=80 Hz, F_MAX=400 Hz.",
"     Note: SSL models use 16000 Hz — this difference must be disclosed.",
"",
"  4. SPEAKER PROFILES: Verify the paper states exactly:",
"     - Original (Huayan): pitch_shift=0.0, speed_factor=1.0",
"     - Virtual Male:      pitch_shift=-4.5 semitones, speed_factor=0.9",
"     - Virtual High:      pitch_shift=+2.5 semitones, speed_factor=1.05",
"",
"  5. GREEDY CTC: Add a sentence to the SSL section stating:",
"     'Tone sequences are decoded from CTC logits using greedy decoding",
"      (argmax per frame, collapse consecutive duplicates, remove blanks).'",
"",
"  6. SENTENCE-LEVEL SPLIT: Add a sentence to the dataset section stating:",
"     'The train/validation/test split (70/15/15) is performed at the",
"      sentence level so that all variations of a sentence appear in",
"      only one partition, preventing data leakage.'",
"",
"  7. RANDOM SEED: Add: 'Dataset generation used random seed 42 for",
"     reproducibility.'",
"",
"  8. FIGURE REGENERATION: Run these scripts to update PNG figures:",
"     python scripts/script_X/regenerate_architecture_figure.py",
"     python scripts/script_X/regenerate_pooling_figure.py",
"     python scripts/script_X/gen_plot.py",
"     python scripts/script_X/99_plot_comparison.py  (after re-running models)",
""]

with open(REPORT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(report_lines))

print(f"\n📄 Full report saved → {REPORT.name}")
print("\n" + "=" * 72)
print("SUMMARY")
print("=" * 72)
print(f"  'balanced' occurrences found:       {n_balanced}")
print(f"  Onset/Nucleus/Coda occurrences:     {n_onset}")
print(f"  Table 3 references found:           {n_table3}")
print(f"  Phase Vocoder mentions:             {n_phasevoc}")
print(f"  WORLD vocoder/pyworld mentions:     {n_world}")
print(f"  MFCC parameter mentions:            {n_mfcc_param}")
print(f"  Speaker profile value mentions:     {n_pitch_val}")
print(f"\n  Automatic fixes applied:            {len(fixes_applied)}")
print(f"\n  Fixed document: {DOCX_OUT.name}")
print(f"  Full report:    {REPORT.name}")
print("=" * 72)
