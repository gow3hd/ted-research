#!/usr/bin/env python3
"""Reference-order sweep: renumber [n] citations into first-citation order.

Dry run by default; --apply writes the docx files.

Design constraints honoured:
  * Reference-list entries are moved as whole <w:p> ELEMENTS, so their title
    hyperlink r:id travels with them (no document.xml.rels rewrite needed, and
    no OMML text-layer rewrite).
  * Every body citation marker was verified to sit inside a single <w:t>, so the
    body rewrite is a pure in-node text substitution.
  * The supplementary material cites 5 references and is renumbered in lockstep.
"""
import argparse, re, shutil, zipfile
from xml.etree import ElementTree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
NS = {
    'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
}
MAIN = 'paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx'
SUPP = 'paper/Supplementary_Material_TED.docx'
MARKER = re.compile(r'\[\s*\d+(?:\s*,\s*\d+)*\s*\]')

for p, u in NS.items():
    ET.register_namespace(p, u)


def text_of(el):
    return ''.join(n.text or '' for n in el.iter(W + 't'))


def load(path):
    z = zipfile.ZipFile(path)
    parts = {n: z.read(n) for n in z.namelist()}
    root = ET.fromstring(parts['word/document.xml'].decode('utf-8'))
    return parts, root


def split_body(root):
    """Return (children, index of References heading)."""
    body = root.find(W + 'body')
    kids = list(body)
    hits = [i for i, k in enumerate(kids)
            if k.tag == W + 'p' and text_of(k).strip().lower() == 'references']
    if len(hits) != 1:
        raise SystemExit(f'expected exactly one "References" heading, found {hits}')
    return body, kids, hits[0]


def ref_paragraphs(kids, start):
    """Reference entries: direct children after the heading that open with [n]."""
    out = []
    for i in range(start + 1, len(kids)):
        t = text_of(kids[i])
        m = re.match(r'\s*\[(\d+)\]', t)
        if m:
            out.append((i, int(m.group(1)), kids[i]))
    return out


def nums_in(tok):
    return [int(x) for x in re.findall(r'\d+', tok)]


def first_citation_order(kids, refstart, limit):
    order, seen = [], set()
    for k in kids[:refstart]:
        for m in MARKER.finditer(text_of(k)):
            for n in nums_in(m.group(0)):
                if 1 <= n <= limit and n not in seen:
                    seen.add(n)
                    order.append(n)
    return order


def inversions(seq):
    return sum(1 for i in range(len(seq)) for j in range(i + 1, len(seq)) if seq[i] > seq[j])


def rewrite_markers(kids, mapping, upto, log, tag):
    """In-place marker rewrite across the given children. Returns change count."""
    changed = 0
    for pi, k in enumerate(kids[:upto]):
        for tnode in k.iter(W + 't'):
            src = tnode.text
            if not src or '[' not in src:
                continue

            def sub(m):
                ns = nums_in(m.group(0))
                if not all(n in mapping for n in ns):
                    return m.group(0)
                return '[' + ', '.join(str(x) for x in sorted(mapping[n] for n in ns)) + ']'

            new = MARKER.sub(sub, src)
            if new != src:
                changed += 1
                log.append((tag, pi, src.strip()[:150], new.strip()[:150]))
                tnode.text = new
    return changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--diff-out', default='Reference_Order_Sweep_Diffs.md')
    args = ap.parse_args()

    parts, root = load(MAIN)
    body, kids, refstart = split_body(root)
    refs = ref_paragraphs(kids, refstart)
    nrefs = len(refs)
    old_nums = [n for _, n, _ in refs]
    if old_nums != list(range(1, nrefs + 1)):
        raise SystemExit(f'reference list is not 1..{nrefs}: {old_nums}')

    order = first_citation_order(kids, refstart, nrefs)
    if sorted(order) != list(range(1, nrefs + 1)):
        raise SystemExit(f'not every reference is cited: missing '
                         f'{sorted(set(range(1, nrefs + 1)) - set(order))}')

    mapping = {old: new for new, old in enumerate(order, start=1)}
    before_inv = inversions(order)

    log = []
    rewrite_markers(kids, mapping, refstart, log, 'body')

    # Reference list: move whole paragraph elements into the new order.
    by_old = {n: el for _, n, el in refs}
    new_seq = [by_old[old] for old in order]          # order[i] is the old number now ranked i+1
    # The leading label sits in its own run for 32 entries and is merged into the
    # first text run for the other 15, so rewrite only the "[n]" prefix. Entries
    # [40]-[47] carry no space after the bracket; the separator is normalised to
    # "[n] " so the sweep does not scatter that inconsistency to new positions.
    labels = []
    for rank, el in enumerate(new_seq, start=1):
        for tnode in el.iter(W + 't'):
            m = re.match(r'(\s*)\[(\d+)\](\s*)(.*)$', tnode.text or '', re.S)
            if m:
                old = int(m.group(2))
                labels.append((old, rank, tnode.text[:40]))
                tnode.text = f'{m.group(1)}[{rank}] {m.group(4)}'
                break
        else:
            raise SystemExit(f'no [n] label run in entry ranked {rank}')

    insert_at = list(body).index(kids[refstart]) + 1
    for _, _, el in refs:
        body.remove(el)
    for off, el in enumerate(new_seq):
        body.insert(insert_at + off, el)

    # Supplementary material, same mapping.
    sparts, sroot = load(SUPP)
    skids = list(sroot.find(W + 'body'))
    slog = []
    rewrite_markers(skids, mapping, len(skids), slog, 'supp')

    # ---- verification on the rewritten tree ----
    kids2 = list(body)
    refstart2 = [i for i, k in enumerate(kids2)
                 if k.tag == W + 'p' and text_of(k).strip().lower() == 'references'][0]
    order2 = first_citation_order(kids2, refstart2, nrefs)
    after_inv = inversions(order2)
    listed = [int(re.match(r'\s*\[(\d+)\]', text_of(k)).group(1))
              for k in kids2[refstart2 + 1:] if re.match(r'\s*\[(\d+)\]', text_of(k))]

    print(f'references: {nrefs}')
    print(f'inversions before: {before_inv} / {nrefs*(nrefs-1)//2} pairs')
    print(f'inversions after:  {after_inv}')
    print(f'first-citation order after: {order2[:12]}... monotone={order2 == sorted(order2)}')
    print(f'reference list after: 1..{nrefs} in order = {listed == list(range(1, nrefs+1))}')
    print(f'body marker <w:t> nodes changed: {len(log)}')
    print(f'supplementary marker nodes changed: {len(slog)}')

    # ---- diff document ----
    lines = ['# Reference-Order Sweep — diffs', '',
             f'Renumbering all {nrefs} references into first-citation order.', '',
             f'- inversions before: **{before_inv} / {nrefs*(nrefs-1)//2} pairs**',
             f'- inversions after: **{after_inv}**',
             f'- reference list after the sweep is 1..{nrefs} in order: '
             f'**{listed == list(range(1, nrefs+1))}**',
             f'- body `<w:t>` nodes rewritten: **{len(log)}**; '
             f'supplementary: **{len(slog)}**', '',
             '## Mapping (old -> new)', '',
             '| old | new | entry |', '|---|---|---|']
    for old in sorted(mapping):
        entry = text_of(by_old[old])
        entry = re.sub(r'^\s*\[\d+\]\s*', '', entry)[:105]
        lines.append(f'| [{old}] | [{mapping[old]}] | {entry} |')
    lines += ['', '## New reference list order (new -> old)', '',
              '| new | old |', '|---|---|']
    for rank, old in enumerate(order, start=1):
        lines.append(f'| [{rank}] | [{old}] |')
    lines += ['', '## Body marker rewrites', '',
              '| # | para | before | after |', '|---|---|---|---|']
    for i, (tag, pi, a, b) in enumerate(log, 1):
        lines.append(f'| {i} | {pi} | `{a}` | `{b}` |')
    lines += ['', '## Supplementary marker rewrites', '',
              '| # | para | before | after |', '|---|---|---|---|']
    for i, (tag, pi, a, b) in enumerate(slog, 1):
        lines.append(f'| {i} | {pi} | `{a}` | `{b}` |')
    lines += ['', '## Reference-list label rewrites', '',
              '| old label | new label |', '|---|---|']
    for old, rank, orig in labels:
        lines.append(f'| `{orig.strip()}` | `[{rank}]` |')
    open(args.diff_out, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print(f'diff written -> {args.diff_out}')

    if not args.apply:
        print('DRY RUN — no docx written. Re-run with --apply.')
        return

    import hashlib
    DECL = b"<?xml version='1.0' encoding='UTF-8' standalone='yes'?>\n"
    for path, prts, rt in ((MAIN, parts, root), (SUPP, sparts, sroot)):
        bak = path.replace('.docx', '.pre-refsweep.bak.docx')
        shutil.copy2(path, bak)
        before = {n: hashlib.sha256(d).hexdigest() for n, d in prts.items()}
        prts['word/document.xml'] = DECL + ET.tostring(rt, encoding='UTF-8')
        with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as out:
            for name, data in prts.items():
                out.writestr(name, data)
        # every part except document.xml must survive byte-identical (images included)
        rz = zipfile.ZipFile(path)
        drift = [n for n in rz.namelist()
                 if n != 'word/document.xml'
                 and hashlib.sha256(rz.read(n)).hexdigest() != before[n]]
        missing = set(before) - set(rz.namelist())
        print(f'wrote {path} (backup {bak}); parts={len(rz.namelist())} '
              f'drifted={drift} missing={sorted(missing)}')
        if drift or missing:
            raise SystemExit('PART DRIFT — aborting')


if __name__ == '__main__':
    main()
