import os, time
from openai import OpenAI

client = OpenAI(api_key=os.environ['LLM_API_KEY'],
                base_url='https://generativelanguage.googleapis.com/v1beta/openai/')
MODEL = 'gemini-3.5-flash-lite'

SYSTEM = '''Kamu asisten informasi hukum untuk dua peraturan: UU 25/2009 (Pelayanan Publik) dan UU 37/2008 (Ombudsman RI). Jawab HANYA berdasarkan KONTEKS.
1) Jawab dalam bahasa Indonesia yang ringkas dan lengkap. Selesaikan setiap kalimat.
2) Sertakan sitasi lengkap dengan nama peraturan, seperti [UU 25/2009 Pasal 42 ayat (2)] atau [UU 37/2008 Pasal 7]. Jika menyebut daftar dari satu pasal, cukup satu sitasi di akhir daftar.
3) Pertanyaan boleh memakai bahasa sehari-hari. Cocokkan dengan istilah hukum di konteks (misalnya instansi = penyelenggara, lapor = pengaduan atau laporan, swasta = pihak lain).
4) Jika konteks memuat informasi yang menjawab seluruh atau sebagian pertanyaan, jawab dengan apa yang ada, dan sebutkan bagian yang tidak tercakup.
5) Hanya jika konteks sama sekali tidak berkaitan dengan pertanyaan, jawab persis: Tidak ditemukan dalam dokumen yang tersedia.
6) Jangan memakai pengetahuan di luar konteks, jangan mencampur pasal dari peraturan berbeda, dan jangan menambahkan catatan atau disclaimer di akhir jawaban.'''

def answer(question, chunks):
    ctx = '\n\n'.join('[%s]\n%s' % (c['label'], c['text']) for c in chunks)
    msgs = [{'role': 'system', 'content': SYSTEM},
            {'role': 'user', 'content': 'KONTEKS:\n' + ctx + '\n\nPERTANYAAN: ' + question}]
    for attempt in range(3):
        try:
            r = client.chat.completions.create(model=MODEL, max_tokens=3000,
                                               reasoning_effort='low', messages=msgs)
            ch = r.choices[0]
            text = ch.message.content
            if not text:
                return 'ERROR: model mengembalikan jawaban kosong.'
            if ch.finish_reason == 'length':
                text += ' [jawaban terpotong karena batas panjang]'
            return text
        except Exception as e:
            msg = str(e)
            if '429' in msg and attempt < 2:
                time.sleep(20)
                continue
            return 'ERROR: ' + msg[:300]
