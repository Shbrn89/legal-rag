import os
from openai import OpenAI

client = OpenAI(api_key=os.environ['LLM_API_KEY'],
                base_url='https://generativelanguage.googleapis.com/v1beta/openai/')
MODEL = 'gemini-3.5-flash-lite'

SYSTEM = '''Kamu asisten informasi hukum untuk dua peraturan: UU 25/2009 (Pelayanan Publik) dan UU 37/2008 (Ombudsman RI). Jawab HANYA berdasarkan KONTEKS.
1) Jawab dalam bahasa Indonesia yang ringkas.
2) Setelah setiap klaim, tulis sitasi lengkap dengan nama peraturan, seperti [UU 25/2009 Pasal 42 ayat (2)] atau [UU 37/2008 Pasal 7].
3) Jika konteks tidak memuat jawabannya, jawab persis: Tidak ditemukan dalam dokumen yang tersedia.
4) Jangan memakai pengetahuan di luar konteks, dan jangan mencampur pasal dari peraturan yang berbeda.
5) Ini informasi umum, bukan nasihat hukum.'''

def answer(question, chunks):
    ctx = '\n\n'.join('[%s]\n%s' % (c['label'], c['text']) for c in chunks)
    r = client.chat.completions.create(
        model=MODEL, max_tokens=2000, reasoning_effort='low',
        messages=[{'role': 'system', 'content': SYSTEM},
                  {'role': 'user',
                   'content': 'KONTEKS:\n' + ctx + '\n\nPERTANYAAN: ' + question}])
    return r.choices[0].message.content
