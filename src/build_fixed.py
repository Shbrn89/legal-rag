import json, numpy as np, faiss
from sentence_transformers import SentenceTransformer
from src.ingest import SOURCES, load_text, clean, split_main_penjelasan, parse_pasal

def fixed_chunks(main, uu, size=600, overlap=100):
    text, spans, pos = '', [], 0
    for no, d in main.items():
        t = ' '.join(d['teks'].split()) + ' '
        spans.append((pos, pos + len(t), no))
        text += t
        pos += len(t)
    out = []
    for s in range(0, len(text), size - overlap):
        e = min(s + size, len(text))
        pasals = [no for a, b, no in spans if a < e and b > s]
        out.append({'uu': uu, 'pasal': pasals[0], 'pasal_list': pasals, 'ayat': None,
                    'label': uu + ' Pasal ' + ', '.join(pasals), 'text': text[s:e]})
    return out

if __name__ == '__main__':
    chunks = []
    for path, uu, _ in SOURCES:
        main_t, _ = split_main_penjelasan(clean(load_text(path)))
        for c in fixed_chunks(parse_pasal(main_t), uu):
            c['id'] = len(chunks)
            chunks.append(c)
    json.dump(chunks, open('data/chunks_fixed.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    model = SentenceTransformer('intfloat/multilingual-e5-small')
    emb = model.encode(['passage: ' + c['text'] for c in chunks], normalize_embeddings=True)
    index = faiss.IndexFlatIP(emb.shape[1])
    index.add(np.asarray(emb, dtype='float32'))
    faiss.write_index(index, 'data/index_fixed.faiss')
    print(len(chunks), 'chunk ukuran tetap')
