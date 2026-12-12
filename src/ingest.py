import re, json
from pypdf import PdfReader

SOURCES = [('data/uu_25_2009.pdf', 'UU 25/2009'),
           ('data/uu_37_2008.pdf', 'UU 37/2008')]

def load_text(path):
    reader = PdfReader(path)
    return '\n'.join((p.extract_text() or '') for p in reader.pages)

def clean(text):
    lines = []
    for ln in text.split('\n'):
        s = ln.strip()
        if re.fullmatch(r'-\s*\d+\s*-', s):
            continue
        if re.fullmatch(r'\d{1,3}', s):
            continue
        if s.endswith('. . .') and len(s) < 60:
            continue
        if len(s) < 40 and re.search(r'www\.|\.(org|com|go\.id)\b', s):
            continue
        if s:
            lines.append(s)
    return '\n'.join(lines)

def split_main_penjelasan(text):
    m = re.search(r'^PENJELASAN\s*\n\s*ATAS', text, flags=re.M)
    if not m:
        return text, ''
    return text[:m.start()], text[m.start():]

def parse_pasal(text):
    out, bab, cur = {}, None, None
    for ln in text.split('\n'):
        m_bab = re.fullmatch(r'BAB\s+([IVXL]+)', ln)
        m_pas = re.fullmatch(r'Pasal\s+(\d+[A-Z]?)', ln)
        if m_bab:
            bab, cur = m_bab.group(1), None
        elif ln.startswith(('Bagian ', 'Paragraf ')):
            cur = None
        elif m_pas:
            cur = m_pas.group(1)
            out[cur] = {'bab': bab, 'teks': ''}
        elif cur:
            out[cur]['teks'] += ln + '\n'
    return out

def explain_text(penj, no):
    t = penj.get(no, {}).get('teks', '')
    t = re.sub(r'Cukup jelas\.?', '', t, flags=re.I)
    t = re.sub(r'^(Ayat \(\d+\)|Huruf [a-z])$', '', t, flags=re.M)
    return ' '.join(t.split())

def build_chunks(main, penj, uu, max_chars=1200):
    chunks = []
    def add(no, ayat, text, bab):
        label = '%s Pasal %s' % (uu, no) + (' ayat (%s)' % ayat if ayat else '')
        chunks.append({'id': len(chunks), 'uu': uu, 'bab': bab, 'pasal': no,
                       'ayat': ayat, 'label': label,
                       'text': label + ': ' + ' '.join(text.split())})
    for no, d in main.items():
        body, exp = d['teks'], explain_text(penj, no)
        parts = re.split(r'\n(?=\(\d+\)\s)', body)
        if len(body) > max_chars and len(parts) > 1:
            for p in parts:
                m = re.match(r'\((\d+)\)', p.strip())
                add(no, m.group(1) if m else None, p, d['bab'])
            if exp:
                add(no, None, 'Penjelasan: ' + exp, d['bab'])
        else:
            add(no, None, body + (' Penjelasan: ' + exp if exp else ''), d['bab'])
    return chunks

def check(uu, main):
    if not main:
        print('%s: TIDAK ADA pasal terbaca, cek teks PDF' % uu)
        return
    nums = [int(re.match(r'\d+', k).group()) for k in main]
    gaps = sorted(set(range(1, max(nums) + 1)) - set(nums))
    print('%s: %d pasal, terakhir Pasal %d, nomor hilang: %s'
          % (uu, len(main), max(nums), gaps or 'tidak ada'))

def build_all():
    chunks = []
    for path, uu in SOURCES:
        main_t, penj_t = split_main_penjelasan(clean(load_text(path)))
        main, penj = parse_pasal(main_t), parse_pasal(penj_t)
        check(uu, main)
        for c in build_chunks(main, penj, uu):
            c['id'] = len(chunks)
            chunks.append(c)
    return chunks

if __name__ == '__main__':
    chunks = build_all()
    json.dump(chunks, open('data/chunks.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(len(chunks), 'chunks')
