import gradio as gr
from src.retrieve import Retriever
from src.generate import answer

R = Retriever()

def run(q):
    chunks = R.search(q, 5, 'hybrid')
    src = '\n\n'.join('**%s**\n\n%s' % (c['label'], c['text'][:500]) for c in chunks)
    return answer(q, chunks), src

demo = gr.Interface(
    run, gr.Textbox(label='Pertanyaan'),
    [gr.Textbox(label='Jawaban'), gr.Markdown(label='Sumber')],
    title='Tanya UU Pelayanan Publik dan UU Ombudsman RI',
    description='Sumber: UU 25/2009 dan UU 37/2008. Alat bantu informasi, bukan nasihat hukum.',
    examples=['Berapa lama batas waktu mengajukan pengaduan?',
              'Apa saja tugas Ombudsman?',
              'Apa yang dimaksud maklumat pelayanan?'])

if __name__ == '__main__':
    demo.queue(max_size=10).launch()
