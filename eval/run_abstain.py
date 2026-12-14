import os
import json, time
from src.retrieve import Retriever
from src.generate import answer

R = Retriever()
qs = [json.loads(l) for l in open(os.environ.get('QFILE', 'eval/questions.jsonl'), encoding='utf-8')]

no_ans = [q for q in qs if not q['answerable']]
refused = 0
for q in no_ans:
    a = answer(q['question'], R.search(q['question'], 8, 'hybrid'))
    ok = 'tidak ditemukan' in a.lower()
    refused += ok
    print(ok, '|', q['question'], '|', a[:120].replace('\n', ' '))
    time.sleep(4)
print('Abstention: %d/%d' % (refused, len(no_ans)))

yes = [q for q in qs if q['answerable']][:10]
with open('eval/manual_review.md', 'w', encoding='utf-8') as f:
    for q in yes:
        a = answer(q['question'], R.search(q['question'], 8, 'hybrid'))
        f.write('## %s\n\n%s\n\nGold: %s\n\n' % (q['question'], a, q['gold_pasal']))
        time.sleep(4)
