import re, json, numpy as np, faiss
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

class Retriever:
    def __init__(self, chunks_path='data/chunks.json', index_path='data/index.faiss',
                 model='intfloat/multilingual-e5-small'):
        self.chunks = json.load(open(chunks_path, encoding='utf-8'))
        self.index = faiss.read_index(index_path)
        self.model = SentenceTransformer(model)
        self.bm25 = BM25Okapi([self._tok(c['text']) for c in self.chunks])

    @staticmethod
    def _tok(t):
        return re.findall(r'\w+', t.lower())

    def dense(self, q, k=5):
        v = self.model.encode(['query: ' + q], normalize_embeddings=True).astype('float32')
        _, ids = self.index.search(v, k)
        return ids[0].tolist()

    def sparse(self, q, k=5):
        s = self.bm25.get_scores(self._tok(q))
        return np.argsort(-s)[:k].tolist()

    def hybrid(self, q, k=5, c=60):
        score = {}
        for ranked in (self.dense(q, 20), self.sparse(q, 20)):
            for r, i in enumerate(ranked):
                score[i] = score.get(i, 0) + 1 / (c + r + 1)
        return sorted(score, key=score.get, reverse=True)[:k]

    def search(self, q, k=5, mode='hybrid'):
        return [self.chunks[i] for i in getattr(self, mode)(q, k)]
