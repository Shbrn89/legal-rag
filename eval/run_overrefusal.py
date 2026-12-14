import os
import json, time
from src.retrieve import Retriever
from src.generate import answer

R = Retriever()
qs = [json.loads(l) for l in open(os.environ.get('QFILE', 'eval/questions.jsonl'), encoding='utf-8')]
yes = [q for q in qs if q['answerable']]
bad, miss, rows = 0, 0, []
for q in yes:
    chunks = R.search(q['question'], 8, 'hybrid')
    got = {'%s:%s' % (c['uu'], c['pasal']) for c in chunks}
    hit = bool(got & set(q['gold_pasal']))
    a = answer(q['question'], chunks)
    refused = 'tidak ditemukan' in a.lower() or a.startswith('ERROR')
    bad += refused
    miss += (not hit)
    rows.append({'question': q['question'], 'gold': q['gold_pasal'],
                 'retrieved': [c['label'] for c in chunks],
                 'gold_retrieved': hit, 'refused': refused, 'answer': a})
    print('menolak' if refused else 'ok', '| gold terambil:', hit, '|', q['question'])
    time.sleep(5)
json.dump(rows, open('eval/jawaban_lengkap.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('Salah menolak / error: %d/%d' % (bad, len(yes)))
print('Gold tidak terambil di top-8: %d/%d' % (miss, len(yes)))
