import re
import gradio as gr
from src.retrieve import Retriever
from src.generate import answer

R = Retriever()

def run(q):
    chunks = R.search(q, 8, 'hybrid')
    a = answer(q, chunks)
    cited = set(re.findall(r'\[(UU \d+/\d+[^\]]*)\]', a))
    used = [c for c in chunks
            if any(cl == c['label'] or cl.startswith(c['label'] + ' ') for cl in cited)]
    if used:
        src = '**Berasal dari:** ' + ', '.join(c['label'] for c in used) + '\n\n'
        src += '\n\n'.join('**%s**\n\n%s' % (c['label'], c['text']) for c in used)
    else:
        src = '_Tidak ada pasal yang dikutip._ Pasal yang ditemukan: ' + ', '.join(c['label'] for c in chunks)
    return a, src

demo = gr.Interface(
    run, gr.Textbox(label='Pertanyaan'),
    [gr.Textbox(label='Jawaban', lines=6), gr.Markdown(label='Sumber')],
    title='Tanya UU Pelayanan Publik dan UU Ombudsman RI',
    flagging_mode='never',
    description='Sumber: UU 25/2009 dan UU 37/2008. Alat bantu informasi, bukan nasihat hukum.',
    examples=['Berapa lama batas waktu mengajukan pengaduan?',
              'Apa saja tugas Ombudsman?',
              'Apa yang dimaksud pelayanan publik?'])

if __name__ == '__main__':
    demo.queue(max_size=10).launch()
