"""Independent post-hoc verification of the reference-order sweep, reading the
written .docx files rather than the in-memory tree."""
import zipfile, re
from xml.etree import ElementTree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
MARKER = re.compile(r'\[\s*\d+(?:\s*,\s*\d+)*\s*\]')
MAIN = 'paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.docx'
BAK = 'paper/Leveraging_Synthetic_Mandarin_Speech_TED_v4.4.pre-refsweep.bak.docx'
SUPP = 'paper/Supplementary_Material_TED.docx'
SBAK = 'paper/Supplementary_Material_TED.pre-refsweep.bak.docx'

t_of = lambda e: ''.join(n.text or '' for n in e.iter(W + 't'))


def parse(p):
    root = ET.fromstring(zipfile.ZipFile(p).read('word/document.xml').decode('utf-8'))
    kids = list(root.find(W + 'body'))
    s = [i for i, k in enumerate(kids)
         if k.tag == W + 'p' and t_of(k).strip().lower() == 'references']
    return kids, (s[0] if s else len(kids))


def entries(kids, s):
    out = []
    for k in kids[s + 1:]:
        t = t_of(k)
        m = re.match(r'\s*\[(\d+)\]\s*', t)
        if m:
            rid = next((h.get(R + 'id') for h in k.iter(W + 'hyperlink')), None)
            out.append((int(m.group(1)), t[m.end():].strip(), rid))
    return out


kids, s = parse(MAIN)
bk, bs = parse(BAK)
new, old = entries(kids, s), entries(bk, bs)
print(f'entries: before={len(old)} after={len(new)}')
print('list numbering 1..47 in order:', [n for n, _, _ in new] == list(range(1, 48)))

# body order + inversions
order, seen = [], set()
for k in kids[:s]:
    for m in MARKER.finditer(t_of(k)):
        for n in (int(x) for x in re.findall(r'\d+', m.group(0))):
            if 1 <= n <= 47 and n not in seen:
                seen.add(n); order.append(n)
inv = sum(1 for i in range(len(order)) for j in range(i + 1, len(order)) if order[i] > order[j])
print(f'refs cited: {len(seen)}/47   inversions: {inv}   first-citation order == 1..47:',
      order == list(range(1, 48)))

# entry bodies must be preserved exactly, only relabelled and reordered
ob = {txt: (n, rid) for n, txt, rid in old}
nb = {txt: (n, rid) for n, txt, rid in new}
print('entry text set identical:', set(ob) == set(nb))
lost = [t[:60] for t in ob if t not in nb]
if lost:
    print('  LOST:', lost)
rid_ok = all(ob[t][1] == nb[t][1] for t in ob if t in nb)
print('every entry kept its own hyperlink r:id:', rid_ok)
bad = [(t[:50], ob[t][1], nb[t][1]) for t in ob if t in nb and ob[t][1] != nb[t][1]]
if bad:
    print('  RID DRIFT:', bad)

# supplementary
sk, _ = parse(SUPP)
sb, _ = parse(SBAK)
sm = [m.group(0) for k in sk for m in MARKER.finditer(t_of(k))]
smb = [m.group(0) for k in sb for m in MARKER.finditer(t_of(k))]
print(f'supplementary markers before={smb} after={sm}')
