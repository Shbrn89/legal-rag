from fastapi import FastAPI
from pydantic import BaseModel
from src.retrieve import Retriever
from src.generate import answer

app = FastAPI(title='Indonesian Legal RAG')
R = Retriever()

class Q(BaseModel):
    question: str
    k: int = 5

@app.post('/ask')
def ask(q: Q):
    chunks = R.search(q.question, q.k, 'hybrid')
    return {'answer': answer(q.question, chunks),
            'sources': [{'label': c['label'], 'text': c['text'][:300]} for c in chunks]}
