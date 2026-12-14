import re, json
from pypdf import PdfReader

SOURCES = [
    ('data/uu_25_2009.pdf', 'UU 25/2009',
     'Undang-Undang Nomor 25 Tahun 2009 tentang Pelayanan Publik'),
    ('data/uu_37_2008.pdf', 'UU 37/2008',
     'Undang-Undang Nomor 37 Tahun 2008 tentang Ombudsman Republik Indonesia'),
]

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
    out, bab, btitle, cur, in_title = {}, None, '', None, False
    for ln in text.split('\n'):
        m_bab = re.fullmatch(r'BAB\s+([IVXL]+)', ln)
        m_pas = re.fullmatch(r'Pasal\s+(\d+[A-Z]?)', ln)
        if m_bab:
            bab, btitle, cur, in_title = m_bab.group(1), '', None, True
        elif in_title and ln.isupper():
            btitle = (btitle + ' ' + ln).strip()
        elif ln.startswith(('Bagian ', 'Paragraf ')):
            cur, in_title = None, False
        elif m_pas:
            in_title = False
            cur = m_pas.group(1)
            out[cur] = {'bab': bab, 'bab_judul': btitle, 'teks': ''}
        elif cur:
            out[cur]['teks'] += ln + '\n'
        else:
            in_title = False
    return out

def explain_text(penj, no):
    t = penj.get(no, {}).get('teks', '')
    t = re.sub(r'Cukup jelas\.?', '', t, flags=re.I)
    t = re.sub(r'^(Ayat \(\d+\)|Huruf [a-z])$', '', t, flags=re.M)
    return ' '.join(t.split())

def build_chunks(main, penj, uu, nama, max_chars=1200):
    chunks = []
    def add(no, ayat, text, d):
        label = '%s Pasal %s' % (uu, no) + (' ayat (%s)' % ayat if ayat else '')
        konteks = nama + (' | BAB %s %s' % (d['bab'], d['bab_judul']) if d['bab'] else '')
        body = re.sub(r'(?<=[a-z])- (?=[a-z])', '-', ' '.join(text.split()))
        chunks.append({'id': len(chunks), 'uu': uu, 'bab': d['bab'], 'pasal': no,
                       'ayat': ayat, 'label': label, 'konteks': konteks,
                       'text': label + ': ' + body})
    for no, d in main.items():
        body, exp = d['teks'], explain_text(penj, no)
        parts = re.split(r'\n(?=\(\d+\)\s)', body)
        if len(body) > max_chars and len(parts) > 1:
            pre = ''
            if not re.match(r'\(\d+\)', parts[0].strip()):
                pre, parts = parts[0], parts[1:]
            for p in parts:
                m = re.match(r'\((\d+)\)', p.strip())
                add(no, m.group(1) if m else None, (pre + ' ' + p).strip(), d)
            if exp:
                add(no, None, 'Penjelasan: ' + exp, d)
        else:
            add(no, None, body + (' Penjelasan: ' + exp if exp else ''), d)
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
    for path, uu, nama in SOURCES:
        main_t, penj_t = split_main_penjelasan(clean(load_text(path)))
        main, penj = parse_pasal(main_t), parse_pasal(penj_t)
        check(uu, main)
        head = re.split(r'^BAB\s+I$', main_t, maxsplit=1, flags=re.M)[0]
        jl = uu + ' (judul dan konsiderans)'
        chunks.append({'id': len(chunks), 'uu': uu, 'bab': None, 'pasal': 'judul',
                       'ayat': None, 'label': jl, 'konteks': nama,
                       'text': jl + ': ' + ' '.join(head.split())[:1500]})
        for c in build_chunks(main, penj, uu, nama):
            c['id'] = len(chunks)
            chunks.append(c)
    return chunks

if __name__ == '__main__':
    chunks = build_all()
    json.dump(chunks, open('data/chunks.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(len(chunks), 'chunks')
