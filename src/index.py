import json, numpy as np, faiss
from sentence_transformers import SentenceTransformer
from src.retrieve import doc

MODEL = 'intfloat/multilingual-e5-small'
chunks = json.load(open('data/chunks.json', encoding='utf-8'))
model = SentenceTransformer(MODEL)
emb = model.encode(['passage: ' + doc(c) for c in chunks], normalize_embeddings=True)
index = faiss.IndexFlatIP(emb.shape[1])
index.add(np.asarray(emb, dtype='float32'))
faiss.write_index(index, 'data/index.faiss')
print(len(chunks), 'chunk di-index')
