import re, json, numpy as np, faiss
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

STOP = set('''yang dan di ke dari untuk pada dengan atau adalah itu ini apa saja siapa berapa
bagaimana dalam oleh akan dapat harus sebagai bisa saya kalau jika maka ada tidak lama kapan
mana dimaksud agar serta tersebut para suatu setiap'''.split())

def tok(t):
    return [w for w in re.findall(r'\w+', t.lower()) if w not in STOP]

def doc(c):
    return c.get('konteks', '') + ' ' + c['text']

class Retriever:
    def __init__(self, chunks_path='data/chunks.json', index_path='data/index.faiss',
                 model='intfloat/multilingual-e5-small', w_dense=2.0):
        self.chunks = json.load(open(chunks_path, encoding='utf-8'))
        self.index = faiss.read_index(index_path)
        self.model = SentenceTransformer(model)
        self.bm25 = BM25Okapi([tok(doc(c)) for c in self.chunks])
        self.w_dense = w_dense

    def dense(self, q, k=5):
        v = self.model.encode(['query: ' + q], normalize_embeddings=True).astype('float32')
        _, ids = self.index.search(v, k)
        return ids[0].tolist()

    def sparse(self, q, k=5):
        s = self.bm25.get_scores(tok(q))
        return np.argsort(-s)[:k].tolist()

    def hybrid(self, q, k=5, c=60):
        score = {}
        for w, ranked in ((self.w_dense, self.dense(q, 20)), (1.0, self.sparse(q, 20))):
            for r, i in enumerate(ranked):
                score[i] = score.get(i, 0) + w / (c + r + 1)
        return sorted(score, key=score.get, reverse=True)[:k]

    def search(self, q, k=5, mode='hybrid'):
        return [self.chunks[i] for i in getattr(self, mode)(q, k)]
