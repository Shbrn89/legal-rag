import os
import json
from src.retrieve import Retriever

CONFIGS = {
    'Chunk tetap': Retriever('data/chunks_fixed.json', 'data/index_fixed.faiss'),
    'Chunk per pasal': Retriever(),
}
qs = [json.loads(l) for l in open(os.environ.get('QFILE', 'eval/questions.jsonl'), encoding='utf-8')]
qs = [q for q in qs if q['answerable']]

def hit_at_k(R, mode, k):
    hits = 0
    for q in qs:
        got = set()
        for c in R.search(q['question'], k, mode):
            for p in (c.get('pasal_list') or [c['pasal']]):
                got.add('%s:%s' % (c['uu'], p))
        hits += bool(got & set(q['gold_pasal']))
    return hits / len(qs)

print('Pertanyaan terjawab:', len(qs))
print('| Konfigurasi | Mode | Hit@1 | Hit@3 | Hit@5 | Hit@8 |')
print('|---|---|---|---|---|---|')
for name, R in CONFIGS.items():
    for mode in ['dense', 'sparse', 'hybrid']:
        row = [hit_at_k(R, mode, k) for k in (1, 3, 5, 8)]
        print('| %s | %s | %s |' % (name, mode, ' | '.join('%.2f' % x for x in row)))
