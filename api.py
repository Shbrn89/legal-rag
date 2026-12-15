from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from src.retrieve import Retriever
from src.generate import answer

app = FastAPI(title='Indonesian Legal RAG')
R = Retriever()

class Q(BaseModel):
    question: str
    k: int = 8

@app.post('/ask')
def ask(q: Q):
    question = q.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail='Pertanyaan tidak boleh kosong.')
    chunks = R.search(question, q.k, 'hybrid')
    a = answer(question, chunks)
    if a.startswith('ERROR'):
        raise HTTPException(
            status_code=503,
            detail='Layanan model bahasa sedang bermasalah (kemungkinan kuota habis). Coba lagi beberapa menit.')
    return {'answer': a,
            'sources': [{'label': c['label'], 'text': c['text'][:300]} for c in chunks]}
