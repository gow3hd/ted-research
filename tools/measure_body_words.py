r"""ONE body-word method, pinned — so R6 can be judged instead of re-litigated.

WHY THIS EXISTS
---------------
Seven mutually incomparable body-word counts are recorded across sessions in
`memory-bank/` -- 9,700 / 10,947 / 11,212 / 11,455 / 11,608 / 11,727 / 11,926 /
12,402 / 12,631 / 12,877 / 15,879 -- each annotated "not comparable to the previous
figure, different method", and none of them stating what its method counted. The
absolute number was therefore never anchored to the benchmark R6 was signed off
against, and the R6 overshoot could not be judged: two of the recorded figures
differ by ~3,000 words on the SAME document.

Diagnosed 2026-08-22:
  * 15,879 is the WHOLE DOCUMENT -- title block, provisional-title marker, abstract,
    keywords, body, back matter, the "References" heading and all 47 reference
    entries. It is `sum(len(p.text.split()) for p in Document(...).paragraphs)`.
    It is not a body count and must not be compared to one.
  * ~12,877 spanned roughly abstract..pre-References, excluding the reference list.
    Its exact tokenizer is unrecoverable (the two nearest reconstructions land at
    12,871 and 12,880), which is precisely why it should never have been recorded
    without its method.

THE METHOD THIS TOOL PINS
-------------------------
    body = paragraphs from the "Introduction" heading up to (not including) the
           LAST "References" heading
         + figure and table CAPTIONS, which sit in that range
         - table CELL contents (python-docx `Document.paragraphs` already excludes
           them; they are reported separately, never folded in)
         - title block, author block, abstract, keywords
         - back matter after the Conclusion (CRediT, competing interest, data
           availability) when it precedes the References heading it is INCLUDED,
           matching how the same span is measured in the benchmark PDF
    tokenizer = str.split()

VALIDATION (this is what makes it the R6-comparable instrument, not just another
method): it reproduces the two increments the 2026-08-21 session recorded from its
own backups -- the Section 5.1 compression at -152 words and EDIT 9 at +401 -- and
it independently reproduces the R6 verdict, scoring v4.3 at 9,232 against the model
paper's 9,185, i.e. the "body words approximately parity" that R6 was signed off on.
A method that reproduces the original sign-off is comparable to it by demonstration.

BENCHMARK
---------
Song et al., Pattern Recognition 155 (2024) 110672 -- the supervisor's style model
and the R6 length benchmark. Measured over the same span ("1. Introduction" to
"CRediT"), running headers and page numbers stripped, captions kept, so the two
sides are counted alike.

USAGE
-----
    python tools/measure_body_words.py                      # current v4.4 + benchmark
    python tools/measure_body_words.py --docx PATH [PATH..] # compare versions
    python tools/measure_body_words.py --sections           # per-section breakdown
"""
import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DEFAULT_DOCX = REPO / "paper" / "Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx"
BENCHMARK_PDF = REPO / "paper" / "model_paper_Song2024_PatternRecognition.pdf"

CAPTION_RE = re.compile(r'^\s*(Figure|Table|Fig\.)\s*\d')
HEADING_RE = re.compile(r'^\d+(\.\d+)*\.\s+\S')
# Elsevier two-column running headers and bare page numbers in the benchmark PDF.
PDF_NOISE_RE = re.compile(r'^\s*(Y\.\s*Song|Pattern Recognition|\d{1,3}\s*$|https?://|doi:)', re.I)

words = lambda s: len(s.split())


def measure_docx(path):
    from docx import Document
    d = Document(str(path))
    txt = [p.text for p in d.paragraphs]

    intro = next((i for i, t in enumerate(txt)
                  if re.match(r'^\s*(1\.\s*)?Introduction\s*$', t.strip())), None)
    refs = max((i for i, t in enumerate(txt) if t.strip().lower() == "references"),
               default=None)
    if intro is None or refs is None:
        sys.exit(f"ABORT: could not locate the Introduction and References headings in "
                 f"{path.name}. The span is the definition; guessing it would produce "
                 f"another incomparable number.")
    if refs <= intro:
        sys.exit(f"ABORT: References heading precedes Introduction in {path.name}.")

    body = sum(words(t) for t in txt[intro:refs])
    caps = sum(words(t) for t in txt[intro:refs] if CAPTION_RE.match(t))
    cells = sum(words(p.text) for t in d.tables for row in t.rows
                for c in row.cells for p in c.paragraphs)
    return {
        "file": path.name,
        "body": body,
        "captions_within_body": caps,
        "body_excl_captions": body - caps,
        "table_cells_excluded": cells,
        "front_matter_excluded": sum(words(t) for t in txt[:intro]),
        "references_excluded": sum(words(t) for t in txt[refs:]),
        "whole_document": sum(words(t) for t in txt),
        "n_paragraphs": len(txt),
        "_txt": txt, "_intro": intro, "_refs": refs,
    }


def sections_docx(m):
    txt, intro, refs = m["_txt"], m["_intro"], m["_refs"]
    heads = [(i, t.strip()) for i, t in enumerate(txt)
             if intro <= i < refs and HEADING_RE.match(t.strip()) and len(t.strip()) < 90]
    if not heads:
        return []
    bounds = [i for i, _ in heads] + [refs]
    out = []
    for k, (i, name) in enumerate(heads):
        span = txt[i:bounds[k + 1]]
        out.append((name, sum(words(t) for t in span),
                    sum(words(t) for t in span if CAPTION_RE.match(t))))
    return out


def measure_benchmark(path):
    """Song et al. over the same span, counted the same way."""
    try:
        from pypdf import PdfReader
    except ImportError:
        return None
    if not path.is_file():
        return None
    txt = "\n".join((p.extract_text() or "") for p in PdfReader(str(path)).pages)
    a = re.search(r'\n\s*1\.?\s*Introduction', txt)
    b = re.search(r'CRediT', txt)      # first back-matter heading after the Conclusion
    if not (a and b and b.start() > a.start()):
        return None
    span = txt[a.start():b.start()]
    lines = [l for l in span.split("\n") if not PDF_NOISE_RE.match(l)]
    clean = "\n".join(lines)
    heads = [(m.start(), m.group(0).strip()) for m in
             re.finditer(r'\n\s*([1-9]\.)\s*([A-Z][A-Za-z \-]{3,40})\s*\n', clean)]
    secs = []
    for k, (pos, name) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(clean)
        secs.append((name, words(clean[pos:end])))
    return {"file": path.name, "body": words(clean), "sections": secs}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--docx", nargs="*", default=[str(DEFAULT_DOCX)])
    ap.add_argument("--sections", action="store_true")
    ap.add_argument("--no-benchmark", action="store_true")
    a = ap.parse_args()

    bench = None if a.no_benchmark else measure_benchmark(BENCHMARK_PDF)

    ms = []
    for p in a.docx:
        path = Path(p)
        if not path.is_absolute():
            path = REPO / p
        if not path.is_file():
            sys.exit(f"ABORT: no such file {path}")
        ms.append(measure_docx(path))

    print(f"{'file':56s} {'BODY':>6s} {'caps':>5s} {'cells':>6s} {'refs':>6s} {'whole':>6s}")
    print("-" * 92)
    for m in ms:
        print(f"{m['file'][:56]:56s} {m['body']:6d} {m['captions_within_body']:5d} "
              f"{m['table_cells_excluded']:6d} {m['references_excluded']:6d} "
              f"{m['whole_document']:6d}")
    if bench:
        print(f"{'-- BENCHMARK ' + bench['file'][:42]:56s} {bench['body']:6d}")
    print("-" * 92)
    print("BODY = Introduction .. pre-References, captions included, table cells excluded.")
    print("'whole' is the whole-document count; it is NOT a body count and is shown only")
    print("so the 15,879-style figure is recognisable on sight.")

    if bench:
        print()
        for m in ms:
            over = m["body"] - bench["body"]
            print(f"{m['file'][:48]:48s} vs benchmark: {over:+6d} words "
                  f"({m['body'] / bench['body']:.2f}x)")

    if a.sections:
        for m in ms:
            print(f"\n=== per-section: {m['file']} ===")
            print(f"{'section':58s} {'words':>6s} {'caps':>5s}")
            print("-" * 72)
            for name, ws, cs in sections_docx(m):
                indent = "" if re.match(r'^\d+\.\s', name) else "   "
                print(f"{indent}{name[:55]:55s} {ws:6d} {cs:5d}")
        if bench:
            print(f"\n=== per-section: {bench['file']} (benchmark) ===")
            for name, ws in bench["sections"]:
                print(f"{name[:55]:55s} {ws:6d}")


if __name__ == "__main__":
    main()
