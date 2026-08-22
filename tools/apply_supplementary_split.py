# -*- coding: utf-8 -*-
"""Execute the supplementary split on v4.4.  Fail-closed; one save at the end.

RUN ONCE, 2026-08-22.  Kept tracked because a throwaway edit script cannot be
re-read later: the spec beside it (`supplementary_split_spec.py`) is the record
of exactly which text left the body and which S-section received it, and the
before/after of every edit is in `Supplementary_Split_Diffs.md`.  Re-running it
against an already-split manuscript will fail closed on the first anchor.

  python apply_split.py --dry-run     # diffs + word deltas, writes NOTHING
  python apply_split.py --apply       # backup, edit main docx, build supplementary
"""
import argparse, copy, re, shutil, sys, zipfile
from pathlib import Path
from lxml import etree

sys.path.insert(0, str(Path(__file__).parent))
from supplementary_split_spec import EDITS, DELETES, S_TITLES, S_ORDER, S_INTRO

REPO = Path(__file__).resolve().parent.parent
DOCX = REPO / "paper" / "Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx"
BAK  = REPO / "paper" / "Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.pre-supplementary-split.bak.docx"
SUPP = REPO / "paper" / "Supplementary_Material_TED.docx"
DIFF = REPO / "Supplementary_Split_Diffs.md"

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
NSW = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

def wsre(lit):
    return re.compile(r"\s+".join(re.escape(tok) for tok in lit.split()))

def tt(p):
    return [t for t in p.iter(W + 't')]

def ptext(p):
    return ''.join(t.text or '' for t in tt(p))

def nwords(s):
    return len(s.split())

def set_t(t, s):
    t.text = s
    if s != s.strip():
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')

def replace_span(p, start_lit, end_lit, new):
    """Cross-run span replace.  Returns the removed text.  Fails closed."""
    ts = tt(p)
    texts = [t.text or '' for t in ts]
    full = ''.join(texts)
    ms = list(wsre(start_lit).finditer(full))
    if len(ms) != 1:
        raise SystemExit(f"ANCHOR FAIL start {start_lit!r}: {len(ms)} matches")
    a = ms[0].start()
    me = list(wsre(end_lit).finditer(full, a))
    if not me:
        raise SystemExit(f"ANCHOR FAIL end {end_lit!r} after {a}")
    b = me[0].end()
    if new == '' and b < len(full) and full[b] == ' ':
        b += 1
    removed = full[a:b]
    # char offset -> (index, local offset)
    starts, off = [], 0
    for s in texts:
        starts.append(off); off += len(s)
    out = []
    for idx, s in enumerate(texts):
        s0 = starts[idx]; s1 = s0 + len(s)
        if s1 <= a or s0 >= b:
            out.append(s); continue
        lo = max(a, s0) - s0
        hi = min(b, s1) - s0
        out.append(s[:lo] + ('\x00NEW\x00' if s0 <= a < s1 else '') + s[hi:])
    joined = ''.join(out)
    if joined.count('\x00NEW\x00') != 1:
        raise SystemExit("span mapping failed")
    # write back
    for idx, t in enumerate(ts):
        s = out[idx].replace('\x00NEW\x00', new)
        set_t(t, s)
    return removed

def whole(p, new):
    ts = tt(p)
    removed = ''.join(t.text or '' for t in ts)
    for i, t in enumerate(ts):
        set_t(t, new if i == 0 else '')
    return removed

def parts(p, mapping):
    runs = p.findall(W + 'r')
    removed = ''.join(t.text or '' for t in tt(p))
    for ri, r in enumerate(runs):
        rts = r.findall(W + 't')
        want = mapping.get(ri)
        for j, t in enumerate(rts):
            set_t(t, want if (want is not None and j == 0) else '')
    return removed

def append(p, text):
    ts = [t for t in tt(p) if (t.text or '').strip()]
    if not ts:
        raise SystemExit("append: no non-empty <w:t>")
    set_t(ts[-1], (ts[-1].text or '') + text)
    return ''

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()

    z = zipfile.ZipFile(DOCX)
    xml = z.read('word/document.xml')
    root = etree.fromstring(xml)
    body = root.find(W + 'body')
    tops = [c for c in body if c.tag == W + 'p']

    before_math = {i: len(list(p.iter(M + 'oMath'))) for i, p in enumerate(tops)}
    before_text = {i: ptext(p) for i, p in enumerate(tops)}

    # ---- capture supplementary content BEFORE mutating -----------------
    supp = {s: [] for s in S_ORDER}          # list of ("copy", element) | ("text", str)
    for idx, s, note in DELETES:
        if s:
            supp[s].append((idx, 'copy', copy.deepcopy(tops[idx]), note))

    report = []          # (idx, label, old, new, delta)
    math_stripped = {}   # idx -> n oMath removed from a SURVIVING paragraph
    # ---- apply edits ---------------------------------------------------
    for e in EDITS:
        i = e['i']; p = tops[i]
        old = ptext(p)
        # A rewritten paragraph that carries OMML would keep its equations as
        # orphans (they are m:t, not w:t, so a text rewrite cannot touch them),
        # and the text-layer capture would reach the supplementary with empty
        # parentheses.  Copy the ORIGINAL element instead, and strip the math.
        if e['mode'] in ('whole', 'parts') and e.get('S'):
            note = f"original paragraph [{i}], verbatim"
            if before_math[i]:
                note += f" (carries {before_math[i]} equation objects)"
            supp[e['S']].append((i, 'copy', copy.deepcopy(p), note))
            e = dict(e); e['S'] = None
            if before_math[i]:
                # equations are m:t, not w:t: a text rewrite cannot touch them,
                # so they would survive the rewrite as orphans.
                for om in list(p.iter(M + 'oMath')):
                    om.getparent().remove(om)
                math_stripped[i] = before_math[i]
        if e['mode'] == 'spans':
            for (s_lit, e_lit, new, sec) in e['spans']:
                removed = replace_span(p, s_lit, e_lit, new)
                if sec:
                    supp[sec].append((i, 'text', removed.strip(), f"moved from paragraph [{i}]"))
                report.append((i, 'span', removed, new, nwords(new) - nwords(removed)))
        elif e['mode'] == 'whole':
            removed = whole(p, e['text'])
            if e.get('S'):
                supp[e['S']].append((i, 'text', removed.strip(), f"original paragraph [{i}], verbatim"))
            report.append((i, 'whole', removed, e['text'], nwords(e['text']) - nwords(removed)))
        elif e['mode'] == 'parts':
            removed = parts(p, e['parts'])
            new = ''.join(e['parts'][k] for k in sorted(e['parts']))
            if e.get('S'):
                supp[e['S']].append((i, 'text', removed.strip(), f"original paragraph [{i}], verbatim"))
            report.append((i, 'parts', removed, new, nwords(new) - nwords(removed)))
        elif e['mode'] == 'append':
            append(p, e['text'])
            report.append((i, 'append', '', e['text'], nwords(e['text'])))
        else:
            raise SystemExit('bad mode')

    # ---- deletions ------------------------------------------------------
    del_words = 0
    for idx, s, note in DELETES:
        p = tops[idx]
        del_words += nwords(before_text[idx])
        report.append((idx, 'delete', before_text[idx], '', -nwords(before_text[idx])))
        p.getparent().remove(p)

    net = sum(r[4] for r in report)
    surviving = [c for c in body if c.tag == W + 'p']

    # ---- oMath proof ----------------------------------------------------
    after_map = {}
    kept_idx = []
    j = 0
    deleted = {d[0] for d in DELETES}
    for i in range(len(tops)):
        if i in deleted:
            continue
        kept_idx.append(i)
    for i in kept_idx:
        after_map[i] = len(list(tops[i].iter(M + 'oMath')))
    changed = {i: (before_math[i], after_map[i]) for i in kept_idx
               if before_math[i] != after_map[i] and i not in math_stripped}
    lost = {i: before_math[i] for i in sorted(deleted) if before_math[i]}

    print(f"paragraphs: {len(tops)} -> {len(surviving)}  ({len(DELETES)} removed)")
    print(f"word delta (paragraph text, str.split): {net:+d}")
    print(f"oMath removed with deleted paragraphs: {sum(lost.values())} in {list(lost)}")
    print(f"oMath deliberately moved out of rewritten paragraphs: {math_stripped or 'none'}"
          f"  (elements copied verbatim to the supplementary)")
    print(f"oMath changes in SURVIVING paragraphs: {changed or 'NONE (required)'}")
    if changed:
        raise SystemExit("FAIL: a surviving paragraph changed its oMath count")

    # ---- diff document ---------------------------------------------------
    lines = ["# Supplementary split — diffs",
             "",
             "Executed against `paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx`.",
             "Backup: `paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.pre-supplementary-split.bak.docx`.",
             "Supplementary document: `paper/Supplementary_Material_TED.docx`.",
             "",
             "Every removed span is reproduced VERBATIM in the supplementary document;",
             "the S-section that receives it is named in each entry.",
             "", "---", ""]
    sec_of = {}
    for e in EDITS:
        if e['mode'] == 'spans':
            for sp in e['spans']:
                sec_of.setdefault(e['i'], sp[3])
        else:
            sec_of.setdefault(e['i'], e.get('S'))
    for idx, s, note in DELETES:
        sec_of.setdefault(idx, s)
    for (i, kind, old, new, d) in sorted(report, key=lambda r: (r[0], r[1])):
        s = sec_of.get(i) or '—'
        lines += [f"### [{i}] {kind} — {d:+d} words → {s}", ""]
        if old.strip():
            lines += ["**BEFORE**", "", "> " + old.strip().replace("\n", " "), ""]
        if new.strip():
            lines += ["**AFTER**", "", "> " + new.strip().replace("\n", " "), ""]
        if kind == 'delete':
            lines += ["*(paragraph removed; text and any equation moved verbatim to the supplementary)*", ""]
        lines += ["---", ""]
    lines += [f"**Net paragraph-text delta: {net:+d} words.**", ""]
    if a.apply:
        DIFF.write_text("\n".join(lines), encoding='utf-8')
        print(f"wrote {DIFF}")
    else:
        Path(__file__).with_name('_diff_preview.md').write_text("\n".join(lines), encoding='utf-8')

    if not a.apply:
        print("\nDRY RUN — nothing written to the manuscript.")
        return

    # ---- write main docx --------------------------------------------------
    new_xml = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)
    from xml.dom import minidom
    minidom.parseString(new_xml)          # well-formedness gate
    shutil.copy2(DOCX, BAK)
    tmp = DOCX.with_suffix('.tmp')
    zin = zipfile.ZipFile(DOCX)
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == 'word/document.xml':
                data = new_xml
            zi = zipfile.ZipInfo(item.filename, date_time=item.date_time)
            zi.compress_type = item.compress_type
            zi.external_attr = item.external_attr
            zout.writestr(zi, data)
    zipfile.ZipFile(tmp).testzip()
    shutil.move(str(tmp), str(DOCX))
    print(f"main manuscript written: {DOCX.name}")

    # ---- build supplementary ---------------------------------------------
    build_supplementary(supp, zin)

def build_supplementary(supp, zin_unused):
    """Clone the manuscript package, empty the body, write S1..S11."""
    zin = zipfile.ZipFile(BAK)             # pre-edit copy: templates intact
    root = etree.fromstring(zin.read('word/document.xml'))
    body = root.find(W + 'body')
    tops = [c for c in body if c.tag == W + 'p']

    templates = {}
    for p in tops:
        pPr = p.find(W + 'pPr')
        st = pPr.find(W + 'pStyle') if pPr is not None else None
        name = st.get(W + 'val') if st is not None else None
        if name and name not in templates and ptext(p).strip():
            templates[name] = p
    tpl_title = templates.get('Title')
    tpl_h1 = templates.get('StyleIOP1')
    tpl_h2 = templates.get('StyleIOP2')
    tpl_par = templates.get('StyleIOPpar')
    for nm, t in (('Title', tpl_title), ('StyleIOP1', tpl_h1),
                  ('StyleIOP2', tpl_h2), ('StyleIOPpar', tpl_par)):
        if t is None:
            raise SystemExit(f"template style {nm} not found")

    def make(tpl, text):
        p = copy.deepcopy(tpl)
        for om in p.iter(M + 'oMath'):
            om.getparent().remove(om)
        ts = tt(p)
        if not ts:
            raise SystemExit('template has no <w:t>')
        for i, t in enumerate(ts):
            set_t(t, text if i == 0 else '')
        return p

    sectPr = body.find(W + 'sectPr')
    for child in list(body):
        if child is not sectPr:
            body.remove(child)

    def add(el):
        if sectPr is not None:
            sectPr.addprevious(el)
        else:
            body.append(el)

    add(make(tpl_title, "Supplementary Material"))
    add(make(tpl_h1, "Tone error detection based on empirically guided synthetic speech"))
    add(make(tpl_par,
        "This document contains the derivations, algorithm listings, hyperparameter "
        "tables, pre-registered decision rules and extended analyses referenced from the "
        "main text. Sections S1–S11 are cited at the point of use in the manuscript. "
        "All text is reproduced verbatim from the corresponding passages of the "
        "manuscript; no result, qualification or negative finding has been altered in "
        "the move. Section, table and figure numbers, and the bracketed citation "
        "numbers, refer to the main text and its reference list."))

    total = 0
    for s in S_ORDER:
        items = sorted(supp[s], key=lambda it: it[0])
        if not items:
            continue
        add(make(tpl_h2, S_TITLES[s]))
        if s in S_INTRO:
            add(make(tpl_par, S_INTRO[s]))
        for (idx, kind, payload, note) in items:
            if kind == 'copy':
                add(payload)
                total += nwords(ptext(payload))
            else:
                add(make(tpl_par, payload))
                total += nwords(payload)

    new_xml = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)
    from xml.dom import minidom
    minidom.parseString(new_xml)
    tmp = SUPP.with_suffix('.tmp')
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == 'word/document.xml':
                data = new_xml
            zi = zipfile.ZipInfo(item.filename, date_time=item.date_time)
            zi.compress_type = item.compress_type
            zi.external_attr = item.external_attr
            zout.writestr(zi, data)
    zipfile.ZipFile(tmp).testzip()
    shutil.move(str(tmp), str(SUPP))
    nmath = etree.tostring(root).decode().count('<m:oMath>')
    print(f"supplementary written: {SUPP.name}  ({total} words, {nmath} oMath)")

if __name__ == '__main__':
    main()
