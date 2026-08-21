r"""Six-check integrity gate for the v4.4 manuscript.

RECONSTRUCTED 2026-08-19. Earlier gate runs used throwaway scripts in a job
scratch directory, so the gate could not actually be re-run — only re-written.
This is that gate as a committed tool. Where a previous run's exact list could
not be recovered from memory-bank (notably the retired-string set) the list here
is rebuilt from the retirements memory-bank does record, and each entry carries
the reason. Treat a hit as a LEAD, not a verdict: some retired numbers appear
legitimately in historical prose (e.g. the superseded CTC formulation).

    python tools/integrity_gate.py [--docx PATH] [--baseline PATH]

Exit 0 = PASS, 1 = FAIL.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DOCX = REPO / "paper" / "Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx"

# Figure -> (media entry, canonical source). NOT positional; verified 2026-08-18
# and re-resolved through document.xml.rels at run time. `None` = no source in repo.
FIGURE_SOURCES = {
    1: None,                                                    # pitch contour
    2: "figures/fig2_pipeline_v2.png",
    3: None,                                                    # tone distributions
    4: "figures/fig4_architecture_v2.png",
    5: "figures/fig5_performance_v2.png",
    6: "figures/fig6_confusion_v2.png",
    7: "synthetic_dataset/results/efficiency/data_efficiency_curve.png",
}

# (pattern, why it was retired, ALLOWED-context regex or None).
# The third slot exists because a bare substring sweep cannot tell an assertion
# from its retraction: v4.4 says "so no training instability is claimed for it",
# which is the R3 fix, and a naive sweep flags it as the defect it repaired.
# A hit inside an allowed span is reported as explained, not as a failure.
RETIRED = [
    (r"0\.702\s*±\s*0\.003", "HuBERT aggregate superseded by 0.709 ± 0.002", None),
    (r"38\.97", "W2V2 accuracy from the length-grouped alignment artifact", None),
    (r"0\.3877", "W2V2 macro-F1 from the same artifact", None),
    (r"71\.1\s*%", "retracted T2->T4 attractor (Table 2)", None),
    (r"2,847", "retracted Table 2 n; correct alignment gives n=5,102", None),
    (r"recovers 68|68\s*[-–]\s*79", "retired '% of the gap' framing (audit Finding 1)", None),
    (r"honest illustration", "retired: the pool-prior anti-correlation is structural", None),
    (r"training instability", "false claim removed in R3",
     r"no training instability is claimed"),
    (r"mathematical and empirical evidence", "dropped: evidentiary lines retracted", None),
    (r"gigant|gigaint", "typo; HuBERT is a base model", None),
    (r"1,934\b", "wrong test-utterance count; correct is 1,935", None),
    (r"Reveals Artifact Overfitting", "retired v4.3 title", None),
]

CASE_STUDY_IDS = ["0011_s0045_v03", "0012_s0099_v03"]
# Figure 1 is an illustration PAIR — left panel v04 (clean), right panel v00
# (injected error) — and both legitimately come from the TRAIN split. Listing
# v04 as a case study made the gate fail on its own wrong baseline (2026-08-19).
FIGURE1_IDS = ["0010_s0035_v00", "0010_s0035_v04"]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def doc_text(x):
    x = re.sub(r"</w:p>", "\n", x)
    x = re.sub(r"<[^>]+>", "", x)
    import html
    return html.unescape(x)


def check_structure(z, x, baseline):
    """1. zip integrity and structural counts, compared against a known-good backup."""
    def counts(zz, xx):
        return {"parts": len(zz.namelist()), "w:p": len(re.findall(r"<w:p[ >]", xx)),
                "tbl": xx.count("<w:tbl>"), "drawing": xx.count("<w:drawing>"),
                "hyperlink": xx.count("<w:hyperlink"), "oMath": xx.count("<m:oMath>")}
    cur = counts(z, x)
    bad = z.testzip()
    ok = bad is None
    msgs = [f"zip integrity: {'OK' if ok else 'CORRUPT at ' + str(bad)}", f"counts: {cur}"]
    if baseline and baseline.exists():
        zb = zipfile.ZipFile(baseline)
        base = counts(zb, zb.read("word/document.xml").decode("utf-8"))
        same = cur == base
        msgs.append(f"vs {baseline.name}: {'IDENTICAL' if same else 'DIFFERS ' + str(base)}")
        ok = ok and same
    return ok, msgs


def check_figures(z, x):
    """2. every embedded image hash-matches its canonical source on disk."""
    rels = z.read("word/_rels/document.xml.rels").decode("utf-8")
    rid_target = dict(re.findall(r'Id="([^"]+)"[^>]*Target="(media/[^"]+)"', rels))
    order = [m.group(1) for m in re.finditer(r'r:embed="([^"]+)"', x)]
    msgs, ok = [], True
    for i, rid in enumerate(order, start=1):
        media = rid_target.get(rid)
        if media is None:
            msgs.append(f"  Figure {i}: rId {rid} unresolved -> FAIL"); ok = False; continue
        emb = sha(z.read("word/" + media))
        src = FIGURE_SOURCES.get(i)
        if src is None:
            msgs.append(f"  Figure {i}: {media} — no canonical source in repo (unverifiable)")
            continue
        p = REPO / src
        if not p.exists():
            msgs.append(f"  Figure {i}: source missing {src} -> FAIL"); ok = False; continue
        match = emb == sha(p.read_bytes())
        msgs.append(f"  Figure {i}: {media} vs {src} -> {'MATCH' if match else 'MISMATCH'}")
        ok = ok and match
    return ok, msgs


def check_citations(t):
    """3. every [n] cited resolves to a listed reference and vice versa.

    The body and the reference list MUST be scanned separately. Every list entry
    opens with its own '[n]', so scanning the whole document for citations makes
    each reference cite itself and the `uncited` arm can never fire — it silently
    passed on every run before 2026-08-21, when [45] and [46] were genuinely
    uncited and this check reported 'uncited: none'.
    """
    lines = t.split("\n")
    heads = [i for i, ln in enumerate(lines) if ln.strip().lower() == "references"]
    if not heads:
        return False, ["no 'References' heading found — cannot separate body from list"]
    split = heads[-1]
    body_text, list_text = "\n".join(lines[:split]), "\n".join(lines[split:])

    listed = sorted({int(m) for m in re.findall(r"^\[(\d+)\]", list_text, re.M)})
    cited = set()
    for grp in re.findall(r"\[([\d,\s–-]+)\]", body_text):
        for part in grp.split(","):
            part = part.strip().replace("–", "-")
            if re.fullmatch(r"\d+", part):
                cited.add(int(part))
            elif re.fullmatch(r"\d+-\d+", part):
                a, b = part.split("-"); cited.update(range(int(a), int(b) + 1))
    dangling = sorted(cited - set(listed))
    uncited = sorted(set(listed) - cited)
    ok = not dangling and not uncited and listed == list(range(1, len(listed) + 1))
    return ok, [f"listed: {len(listed)} ([{listed[0]}]..[{listed[-1]}])" if listed else "listed: NONE",
                f"cited distinct: {len(cited)}", f"dangling: {dangling or 'none'}",
                f"uncited: {uncited or 'none'}"]


def check_retired(t):
    """4. retired strings must be absent, or fall inside a declared allowed context."""
    msgs, ok = [], True
    for pat, why, allowed in RETIRED:
        hits = list(re.finditer(pat, t))
        if not hits:
            msgs.append(f"  clear: {pat!r}")
            continue
        spans = [m.span() for m in re.finditer(allowed, t)] if allowed else []
        unexplained = [h for h in hits
                       if not any(s <= h.start() and h.end() <= e for s, e in spans)]
        if unexplained:
            ok = False
            msgs.append(f"  HIT {pat!r} x{len(unexplained)} unexplained — {why}")
        else:
            msgs.append(f"  clear: {pat!r} ({len(hits)} hit(s), all inside "
                        f"allowed context {allowed!r})")
    return ok, msgs


def check_ids(t):
    """5. quoted utterance ids sit in the split the prose claims."""
    meta = REPO / "synthetic_dataset" / "metadata"
    if not meta.exists():
        return True, ["  SKIPPED — synthetic_dataset/metadata not present"]
    splits = {}
    for name in ("train", "val", "test"):
        f = meta / f"{name}_metadata.json"
        if f.exists():
            splits[name] = {r["id"] for r in json.load(open(f, encoding="utf-8"))}
    msgs, ok = [], True
    for uid in CASE_STUDY_IDS:
        where = [s for s, ids in splits.items() if uid in ids] or ["NONE"]
        good = where == ["test"]
        ok = ok and good
        msgs.append(f"  {uid}: {where} {'OK' if good else '-> FAIL (expected test)'}")
    for uid in FIGURE1_IDS:
        where = [s for s, ids in splits.items() if uid in ids] or ["NONE"]
        good = where == ["train"]
        ok = ok and good
        msgs.append(f"  {uid}: {where} {'OK (Figure 1, by design)' if good else '-> FAIL (expected train)'}")
    return ok, msgs


def check_passport():
    """6. passport is whole and its declarations have not drifted."""
    import yaml
    p = REPO / "passport.yaml"
    if not p.exists():
        return False, ["  passport.yaml MISSING"]
    d = yaml.safe_load(p.read_text(encoding="utf-8"))
    msgs = [f"  keys: {len(d)} {sorted(d)}",
            f"  literature_corpus: {len(d.get('literature_corpus', []))}",
            f"  experiment_provenance: {len(d.get('experiment_provenance', []))}"]
    r = subprocess.run([sys.executable, str(REPO / "tools" / "merge_declarations.py"), "--check"],
                       cwd=REPO, capture_output=True, text=True)
    msgs.append(f"  merge_declarations.py --check: exit {r.returncode}")
    if r.returncode != 0:
        msgs.append("    " + (r.stdout + r.stderr).strip()[:400])
    return r.returncode == 0, msgs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--docx", default=str(DOCX))
    ap.add_argument("--baseline", default="", help="known-good backup for structural comparison")
    a = ap.parse_args()
    d = Path(a.docx)
    z = zipfile.ZipFile(d)
    x = z.read("word/document.xml").decode("utf-8")
    t = doc_text(x)

    print(f"integrity gate — {d.name}\n")
    results = []
    for n, (name, fn) in enumerate([
        ("structure",  lambda: check_structure(z, x, Path(a.baseline) if a.baseline else None)),
        ("figures",    lambda: check_figures(z, x)),
        ("citations",  lambda: check_citations(t)),
        ("retired",    lambda: check_retired(t)),
        ("utt ids",    lambda: check_ids(t)),
        ("passport",   check_passport),
    ], start=1):
        try:
            ok, msgs = fn()
        except Exception as e:
            ok, msgs = False, [f"  ERROR {type(e).__name__}: {e}"]
        results.append((name, ok))
        print(f"[{n}] {name}: {'PASS' if ok else 'FAIL'}")
        for m in msgs:
            print(m if m.startswith(" ") else "  " + m)
        print()

    body = [p for p in t.split("\n") if p.strip()]
    print(f"non-empty paragraphs: {len(body)}  (this script's own count — NOT "
          f"comparable to the 316 recorded by an earlier ad-hoc script, which "
          f"counted body prose only)")
    failed = [n for n, ok in results if not ok]
    print(f"\nGATE: {'PASS' if not failed else 'FAIL — ' + ', '.join(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
