#!/usr/bin/env python3
"""Reference-order sweep: renumber [n] citations into first-citation order.

Dry run by default; --apply writes the docx files.

Run with an interpreter that has lxml (~/ted-cpu/bin/python).

WHY lxml AND NOT xml.etree
--------------------------
`word/document.xml` declares 35 namespaces on its root, ten of which are named by
`mc:Ignorable`. ElementTree drops any namespace declaration that no element or
attribute in the tree actually uses, which leaves `mc:Ignorable` pointing at
undeclared prefixes -- a file Word can refuse as unreadable. lxml keeps the
whole nsmap and emits the same `<?xml version='1.0' ...?>` header python-docx
writes, so a round trip stays faithful. Caught 2026-08-22, after an ElementTree
version of this script had cut the manuscript's 35 declarations to 9.

OTHER DESIGN CONSTRAINTS
------------------------
  * Reference-list entries are moved as whole <w:p> ELEMENTS, so their title
    hyperlink r:id travels with them (word/_rels/document.xml.rels needs no
    rewrite), and no OMML text layer is touched.
  * Every body citation marker was verified to sit inside a single <w:t>, so the
    body rewrite is a pure in-node text substitution.
  * The supplementary material cites references too and is renumbered in
    lockstep. Nothing in the integrity gate reads it.
"""
import argparse, hashlib, re, shutil, zipfile

from lxml import etree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
MAIN = 'paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx'
SUPP = 'paper/Supplementary_Material_TED.docx'
MARKER = re.compile(r'\[\s*\d+(?:\s*,\s*\d+)*\s*\]')


def text_of(el):
    return ''.join(n.text or '' for n in el.iter(W + 't'))


def load(path):
    z = zipfile.ZipFile(path)
    parts = {n: z.read(n) for n in z.namelist()}
    return parts, ET.fromstring(parts['word/document.xml'])


def save(path, parts, root, bak_suffix):
    bak = path.replace('.docx', bak_suffix)
    shutil.copy2(path, bak)
    before = {n: hashlib.sha256(d).hexdigest() for n, d in parts.items()}
    ns_before = len(root.nsmap)
    parts['word/document.xml'] = ET.tostring(
        root, xml_declaration=True, encoding='UTF-8', standalone=True)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as out:
        for name, data in parts.items():
            out.writestr(name, data)
    rz = zipfile.ZipFile(path)
    drift = [n for n in rz.namelist()
             if n != 'word/document.xml'
             and hashlib.sha256(rz.read(n)).hexdigest() != before[n]]
    ns_after = len(ET.fromstring(rz.read('word/document.xml')).nsmap)
    print(f'wrote {path} (backup {bak}); parts={len(rz.namelist())} '
          f'drifted={drift} nsmap {ns_before}->{ns_after}')
    if drift or ns_after != ns_before:
        raise SystemExit('PART DRIFT or NAMESPACE LOSS — aborting')


def split_body(root):
    body = root.find(W + 'body')
    kids = list(body)
    hits = [i for i, k in enumerate(kids)
            if k.tag == W + 'p' and text_of(k).strip().lower() == 'references']
    if len(hits) != 1:
        raise SystemExit(f'expected exactly one "References" heading, found {hits}')
    return body, kids, hits[0]


def ref_paragraphs(kids, start):
    out = []
    for i in range(start + 1, len(kids)):
        m = re.match(r'\s*\[(\d+)\]', text_of(kids[i]))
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
                log.append((tag, pi, src.strip()[:150], new.strip()[:150]))
                tnode.text = new


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--diff-out', default='Reference_Order_Sweep_Diffs.md')
    args = ap.parse_args()

    parts, root = load(MAIN)
    body, kids, refstart = split_body(root)
    refs = ref_paragraphs(kids, refstart)
    nrefs = len(refs)
    if [n for _, n, _ in refs] != list(range(1, nrefs + 1)):
        raise SystemExit(f'reference list is not 1..{nrefs}')

    order = first_citation_order(kids, refstart, nrefs)
    if sorted(order) != list(range(1, nrefs + 1)):
        raise SystemExit('not every reference is cited: missing '
                         f'{sorted(set(range(1, nrefs + 1)) - set(order))}')

    mapping = {old: new for new, old in enumerate(order, start=1)}
    before_inv = inversions(order)

    log = []
    rewrite_markers(kids, mapping, refstart, log, 'body')

    by_old = {n: el for _, n, el in refs}
    new_seq = [by_old[old] for old in order]
    # The label sits in its own run for 32 entries and is merged into the first
    # text run for 15, so rewrite only the "[n]" prefix. Entries [40]-[47] carry
    # no space after the bracket; normalise to "[n] " so the reorder does not
    # scatter that inconsistency to new positions.
    labels = []
    for rank, el in enumerate(new_seq, start=1):
        for tnode in el.iter(W + 't'):
            m = re.match(r'(\s*)\[(\d+)\](\s*)(.*)$', tnode.text or '', re.S)
            if m:
                labels.append((int(m.group(2)), rank, (tnode.text or '')[:40]))
                tnode.text = f'{m.group(1)}[{rank}] {m.group(4)}'
                break
        else:
            raise SystemExit(f'no [n] label run in entry ranked {rank}')

    insert_at = list(body).index(kids[refstart]) + 1
    for _, _, el in refs:
        body.remove(el)
    for off, el in enumerate(new_seq):
        body.insert(insert_at + off, el)

    sparts, sroot = load(SUPP)
    skids = list(sroot.find(W + 'body'))
    slog = []
    rewrite_markers(skids, mapping, len(skids), slog, 'supp')

    kids2 = list(body)
    refstart2 = [i for i, k in enumerate(kids2)
                 if k.tag == W + 'p' and text_of(k).strip().lower() == 'references'][0]
    order2 = first_citation_order(kids2, refstart2, nrefs)
    listed = [int(re.match(r'\s*\[(\d+)\]', text_of(k)).group(1))
              for k in kids2[refstart2 + 1:] if re.match(r'\s*\[(\d+)\]', text_of(k))]

    print(f'references: {nrefs}')
    print(f'inversions before: {before_inv} / {nrefs*(nrefs-1)//2} pairs')
    print(f'inversions after:  {inversions(order2)}')
    print(f'first-citation order after monotone: {order2 == sorted(order2)}')
    print(f'reference list after: 1..{nrefs} in order = {listed == list(range(1, nrefs+1))}')
    print(f'body marker <w:t> nodes changed: {len(log)}')
    print(f'supplementary marker nodes changed: {len(slog)}')

    lines = ['# Reference-Order Sweep — diffs', '',
             f'Renumbering all {nrefs} references into first-citation order.', '',
             f'- inversions before: **{before_inv} / {nrefs*(nrefs-1)//2} pairs**',
             f'- inversions after: **{inversions(order2)}**',
             f'- reference list after the sweep is 1..{nrefs} in order: '
             f'**{listed == list(range(1, nrefs+1))}**',
             f'- body `<w:t>` nodes rewritten: **{len(log)}**; '
             f'supplementary: **{len(slog)}**', '',
             '## Mapping (old -> new)', '', '| old | new | entry |', '|---|---|---|']
    for old in sorted(mapping):
        entry = re.sub(r'^\s*\[\d+\]\s*', '', text_of(by_old[old]))[:105]
        lines.append(f'| [{old}] | [{mapping[old]}] | {entry} |')
    lines += ['', '## New reference list order (new -> old)', '', '| new | old |', '|---|---|']
    for rank, old in enumerate(order, start=1):
        lines.append(f'| [{rank}] | [{old}] |')
    lines += ['', '## Body marker rewrites', '', '| # | para | before | after |', '|---|---|---|---|']
    for i, (_, pi, a, b) in enumerate(log, 1):
        lines.append(f'| {i} | {pi} | `{a}` | `{b}` |')
    lines += ['', '## Supplementary marker rewrites', '', '| # | para | before | after |', '|---|---|---|---|']
    for i, (_, pi, a, b) in enumerate(slog, 1):
        lines.append(f'| {i} | {pi} | `{a}` | `{b}` |')
    lines += ['', '## Reference-list label rewrites', '', '| old label | new label |', '|---|---|']
    for old, rank, orig in labels:
        lines.append(f'| `{orig.strip()}` | `[{rank}]` |')
    open(args.diff_out, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print(f'diff written -> {args.diff_out}')

    if not args.apply:
        print('DRY RUN — no docx written. Re-run with --apply.')
        return
    save(MAIN, parts, root, '.pre-refsweep.bak.docx')
    save(SUPP, sparts, sroot, '.pre-refsweep.bak.docx')


if __name__ == '__main__':
    main()
