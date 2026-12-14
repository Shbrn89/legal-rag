import re, html, inspect
import gradio as gr
from src.retrieve import Retriever
from src.generate import answer, MODEL

R = Retriever()
TOP_K = 8
esc = html.escape

EXAMPLES = [
    'Berapa lama batas waktu mengajukan pengaduan?',
    'Apa saja tugas Ombudsman?',
    'Apa yang dimaksud pelayanan publik?',
    'Apakah identitas pengadu boleh dirahasiakan?',
    'Dalam berapa hari instansi harus menanggapi pengaduan?',
]

CSS = r'''
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Newsreader:wght@500;600&display=swap');
:root{--bg:#0b1020;--sf:#121a2e;--sf2:#18223a;--bd:rgba(255,255,255,.08);--tx:#e8eaf0;--mu:#8b94a7;--gold:#d4a84b;--golds:rgba(212,168,75,.12);--goldb:rgba(212,168,75,.35)}
body,.gradio-container,.dark{background:var(--bg) !important;color:var(--tx) !important;font-family:Inter,system-ui,-apple-system,'Segoe UI',sans-serif !important}
.gradio-container{max-width:100% !important;padding:0 !important}
footer{display:none !important}
#shell{gap:0 !important;flex-wrap:nowrap !important;min-height:100vh;align-items:stretch !important}
#shell .block,#shell .form,#shell .gap{background:transparent !important;border:none !important;box-shadow:none !important}
#shell .generating,#shell .pending{border:none !important;animation:none !important}
#sidebar{background:var(--sf) !important;border-right:1px solid var(--bd) !important;padding:22px 18px !important;gap:14px !important}
#main{padding:0 30px 18px !important;gap:12px !important}
#panel{background:var(--sf) !important;border-left:1px solid var(--bd) !important;padding:22px 18px !important}
.brand{display:flex;gap:12px;align-items:center}
.logo{width:40px;height:40px;border-radius:12px;background:var(--golds);border:1px solid var(--goldb);color:var(--gold);display:flex;align-items:center;justify-content:center;font-size:20px}
.bname{font-weight:600;font-size:15px}.bdesc{color:var(--mu);font-size:12.5px;line-height:1.5;margin-top:10px}
#new-btn{background:var(--golds) !important;border:1px solid var(--goldb) !important;color:var(--gold) !important;border-radius:12px !important;font-weight:500 !important;transition:all .2s}
#new-btn:hover{background:rgba(212,168,75,.2) !important}
.sec{font-size:11px;letter-spacing:.08em;color:var(--mu);margin:6px 0 8px;font-weight:600}
.doc{background:var(--sf2);border:1px solid var(--bd);border-radius:12px;padding:11px 13px;margin-bottom:9px}
.doc b{font-size:13px;font-weight:600}.doc div{color:var(--mu);font-size:12px;margin-top:3px;line-height:1.45}
.stat{display:flex;align-items:center;gap:8px;font-size:13px}
.dot{width:8px;height:8px;border-radius:50%;background:#4ade80;box-shadow:0 0 0 3px rgba(74,222,128,.15)}
.kv{display:flex;justify-content:space-between;color:var(--mu);font-size:12px;margin-top:7px;gap:10px}.kv span:last-child{color:var(--tx);text-align:right}
.foot{color:var(--mu);font-size:11.5px;border-top:1px solid var(--bd);padding-top:12px;margin-top:6px}
.topbar{display:flex;justify-content:space-between;align-items:center;padding:16px 2px;border-bottom:1px solid var(--bd)}
.topbar b{font-weight:600;font-size:14.5px}
.pill{display:flex;align-items:center;gap:8px;font-size:12px;color:var(--mu);background:var(--sf);border:1px solid var(--bd);padding:5px 12px;border-radius:99px}
#welcome{padding:6vh 0 0 !important;gap:18px !important}
.eyebrow{color:var(--gold);font-size:12px;letter-spacing:.14em;font-weight:600}
.wtitle{font-family:Newsreader,Georgia,serif;font-size:clamp(26px,3.4vw,40px);font-weight:600;line-height:1.2;margin:10px 0 12px;max-width:720px}
.wsub{color:var(--mu);font-size:14.5px;line-height:1.6;max-width:640px}
#ex-grid{display:grid !important;grid-template-columns:repeat(2,1fr);gap:12px !important}
.ex-card,.ex-card button{background:var(--sf) !important;border:1px solid var(--bd) !important;border-radius:14px !important;color:var(--tx) !important;text-align:left !important;justify-content:flex-start !important;padding:15px 16px !important;font-size:13.5px !important;font-weight:400 !important;line-height:1.45 !important;height:auto !important;transition:all .2s ease}
.ex-card:hover,.ex-card button:hover{border-color:var(--goldb) !important;background:var(--sf2) !important;transform:translateY(-1px)}
#chat-box{height:calc(100vh - 235px);min-height:340px;overflow-y:auto;display:flex;flex-direction:column-reverse;padding:4px 4px}
.msgs{display:flex;flex-direction:column;gap:18px;padding:18px 0}
.msg{display:flex;gap:12px;animation:fade .35s ease}
@keyframes fade{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.msg.user{justify-content:flex-end}
.msg.user .bubble{background:var(--golds);border:1px solid var(--goldb);border-radius:16px 16px 4px 16px;padding:11px 15px;max-width:78%;font-size:14.5px;line-height:1.55}
.av{flex:0 0 32px;height:32px;border-radius:10px;background:var(--sf2);border:1px solid var(--bd);color:var(--gold);display:flex;align-items:center;justify-content:center;font-size:15px}
.msg.ai .bubble{flex:1;min-width:0;font-size:14.5px;line-height:1.7}
.lbl{font-size:10.5px;letter-spacing:.1em;color:var(--mu);font-weight:600;margin:2px 0 8px}
.bubble p{margin:0 0 10px}
.li{display:flex;gap:10px;margin:0 0 7px}.mk{color:var(--gold);min-width:18px;font-weight:500}
.cite{display:inline-block;font-size:11.5px;color:var(--gold);background:var(--golds);border:1px solid var(--goldb);padding:0 7px;border-radius:99px;margin:0 2px;line-height:1.6;white-space:nowrap}
.srcs{display:flex;flex-wrap:wrap;gap:9px;margin-top:6px}
.src{background:var(--sf);border:1px solid var(--bd);border-left:3px solid var(--gold);border-radius:10px;padding:8px 12px}
.s1{font-size:12px;color:var(--mu)}.s2{font-size:13px;font-weight:600;margin-top:2px}
.notice{background:var(--sf);border:1px dashed var(--bd);border-radius:12px;padding:12px 14px;color:var(--mu)}
.notice.err{border-color:rgba(248,113,113,.4);color:#fca5a5}
.stage{color:var(--mu);font-size:13.5px}
.dots{display:flex;gap:5px;margin-top:10px}.dots i{width:7px;height:7px;border-radius:50%;background:var(--gold);opacity:.3;animation:bl 1.2s infinite}
.dots i:nth-child(2){animation-delay:.2s}.dots i:nth-child(3){animation-delay:.4s}
@keyframes bl{0%,100%{opacity:.25}50%{opacity:1}}
#inputbar{background:var(--sf) !important;border:1px solid var(--bd) !important;border-radius:16px !important;padding:8px 10px !important;gap:8px !important;align-items:center !important;flex-wrap:nowrap !important;transition:all .2s}
#inputbar:focus-within{border-color:var(--goldb) !important;box-shadow:0 0 0 3px var(--golds)}
#msg textarea,#msg input{background:transparent !important;border:none !important;box-shadow:none !important;color:var(--tx) !important;font-size:14.5px !important}
#send-btn{background:var(--gold) !important;color:#17130a !important;border:none !important;border-radius:12px !important;font-weight:700 !important;min-width:48px !important;transition:all .2s}
#send-btn:hover{filter:brightness(1.1)}
#clear-btn{background:transparent !important;border:1px solid var(--bd) !important;color:var(--mu) !important;border-radius:12px !important;min-width:48px !important}
.note{color:var(--mu);font-size:11.5px;text-align:center}
.ph{display:flex;justify-content:space-between;align-items:center;font-weight:600;font-size:14px;margin-bottom:14px}
.badge{font-size:11px;color:var(--gold);background:var(--golds);border:1px solid var(--goldb);padding:2px 9px;border-radius:99px;font-weight:500}
.pc{background:var(--sf2);border:1px solid var(--bd);border-radius:12px;padding:12px 14px;margin-bottom:11px;animation:fade .35s ease}
.pc .t1{color:var(--mu);font-size:11.5px}.pc .t2{font-weight:600;font-size:13.5px;margin:2px 0 8px;color:var(--gold)}
.pc .sn{font-size:12.5px;line-height:1.6;color:#c9cfdb}
.empty{color:var(--mu);font-size:13px;line-height:1.6;text-align:center;padding:50px 10px;border:1px dashed var(--bd);border-radius:14px}
.empty div{font-size:26px;margin-bottom:8px;color:var(--gold)}
details{color:var(--mu);font-size:12px;margin-top:6px}details summary{cursor:pointer}details li{margin:4px 0}
@media (max-width:900px){
 #shell{flex-wrap:wrap !important}
 #sidebar,#panel{min-width:100% !important;max-width:100% !important;border:none !important}
 #main{padding:0 14px 14px !important;min-width:100% !important}
 #ex-grid{grid-template-columns:1fr}
 #chat-box{height:60vh}
}
'''

def uu_name(uu):
    m = re.match(r'UU (\d+)/(\d+)', uu)
    return 'UU No. %s Tahun %s' % (m.group(1), m.group(2)) if m else uu

def doc_stats():
    docs = {}
    for c in R.chunks:
        d = docs.setdefault(c['uu'], {'k': (c.get('konteks') or '').split(' | ')[0], 'p': set(), 'n': 0})
        d['n'] += 1
        if c['pasal'] != 'judul':
            d['p'].add(c['pasal'])
    return docs

def topic(k):
    m = re.search(r'tentang (.+)$', k)
    return m.group(1) if m else ''

def sidebar_top():
    return ('<div class="brand"><div class="logo">&#9878;</div><div class="bname">Asisten Hukum Publik</div></div>'
            '<div class="bdesc">AI Assistant berbasis dokumen perundang-undangan. Jawaban diambil dari pasal, bukan dikarang.</div>')

def sidebar_bottom():
    docs = doc_stats()
    items = ''.join('<div class="doc"><b>%s</b><div>%s<br>%d pasal &middot; %d potongan</div></div>'
                    % (esc(uu_name(uu)), esc(topic(d['k'])), len(d['p']), d['n']) for uu, d in docs.items())
    return ('<div class="sec">DOKUMEN TERSEDIA</div>' + items +
            '<div class="sec">STATUS SISTEM</div>'
            '<div class="stat"><span class="dot"></span>Sistem RAG aktif</div>'
            '<div class="kv"><span>Pencarian</span><span>Hybrid (dense + BM25)</span></div>'
            '<div class="kv"><span>Pasal dibaca</span><span>%d per pertanyaan</span></div>'
            '<div class="kv"><span>Indeks</span><span>%d potongan</span></div>'
            '<div class="kv"><span>Model</span><span>%s</span></div>'
            '<div class="foot">Asisten Hukum Publik &middot; v1.0<br>Bukan nasihat hukum.</div>'
            % (TOP_K, len(R.chunks), esc(MODEL)))

TOPBAR = ('<div class="topbar"><b>Asisten Hukum Publik</b>'
          '<div class="pill"><span class="dot"></span>AI siap menjawab</div></div>')

WELCOME = ('<div class="eyebrow">LEGAL AI ASSISTANT</div>'
           '<div class="wtitle">Apa yang ingin kamu ketahui tentang pelayanan publik?</div>'
           '<div class="wsub">Jawaban bersumber dari UU No. 25 Tahun 2009 tentang Pelayanan Publik dan '
           'UU No. 37 Tahun 2008 tentang Ombudsman Republik Indonesia, lengkap dengan pasal yang dikutip. '
           'Pertanyaan di luar kedua dokumen akan ditolak, bukan dikarang.</div>')

PANEL_EMPTY = ('<div class="ph"><span>Sumber pasal</span></div>'
               '<div class="empty"><div>&#167;</div>Pasal yang digunakan untuk menjawab akan muncul di sini.</div>')

CITE = re.compile(r'\[(UU \d+/\d+[^\]]*)\]')
LI = re.compile(r'^([a-z]|\d{1,2})[.)]\s+(.*)$')

def inline(t):
    t = esc(t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    return CITE.sub(r'<span class="cite">\1</span>', t)

def fmt_answer(text):
    out = []
    for ln in text.split('\n'):
        s = ln.strip()
        if not s:
            continue
        m, b = LI.match(s), re.match(r'^[-*]\s+(.*)$', s)
        if m:
            out.append('<div class="li"><span class="mk">%s.</span><span>%s</span></div>' % (esc(m.group(1)), inline(m.group(2))))
        elif b:
            out.append('<div class="li"><span class="mk">&bull;</span><span>%s</span></div>' % inline(b.group(1)))
        else:
            out.append('<p>%s</p>' % inline(s))
    return ''.join(out)

def cited_parts(a):
    out = set()
    for m in CITE.findall(a):
        for part in m.split(';'):
            out.add(part.strip())
    return out

def is_cited(c, parts):
    lab = c['label']
    return any(p == lab or p.startswith(lab + ' ') or lab.startswith(p + ' ') for p in parts)

def snippet(c, n=420):
    t = c['text'].split(': ', 1)[-1].replace('\n', ' ')
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + ' ...'

def meta(c):
    return {'uu': c['uu'], 'pasal': c['pasal'], 'ayat': c.get('ayat'), 'label': c['label'], 'snip': snippet(c)}

def loc(m):
    if m['pasal'] == 'judul':
        return 'Judul dan konsiderans'
    s = 'Pasal %s' % m['pasal']
    return s + (' &middot; Ayat (%s)' % esc(str(m['ayat'])) if m.get('ayat') else '')

def user_html(m):
    return '<div class="msg user"><div class="bubble">%s</div></div>' % esc(m['content']).replace('\n', '<br>')

def ai_html(m):
    if m.get('error'):
        body = '<div class="notice err">%s</div>' % esc(m['content'])
    elif m.get('notfound'):
        body = '<div class="notice">%s</div>' % fmt_answer(m['content'])
    else:
        body = fmt_answer(m['content'])
    src = ''
    if m.get('cited'):
        src = '<div class="lbl" style="margin-top:14px">SUMBER HUKUM</div><div class="srcs">' + ''.join(
            '<div class="src"><div class="s1">%s</div><div class="s2">%s</div></div>' % (esc(uu_name(c['uu'])), loc(c))
            for c in m['cited']) + '</div>'
    return ('<div class="msg ai"><div class="av">&#9878;</div><div class="bubble">'
            '<div class="lbl">JAWABAN</div>%s%s</div></div>' % (body, src))

def typing_html(stage):
    return ('<div class="msg ai"><div class="av">&#9878;</div><div class="bubble"><div class="stage">%s</div>'
            '<div class="dots"><i></i><i></i><i></i></div></div></div>' % esc(stage))

def render_chat(history, stage=None):
    parts = [user_html(m) if m['role'] == 'user' else ai_html(m) for m in history]
    if stage:
        parts.append(typing_html(stage))
    return '<div id="chat-box"><div class="msgs">%s</div></div>' % ''.join(parts)

def panel_loading(stage, chunks=None):
    rows = '<div class="ph"><span>Sumber pasal</span></div><div class="empty">%s</div>' % esc(stage)
    if chunks:
        rows += '<details open><summary>Pasal yang ditemukan (%d)</summary><ul>%s</ul></details>' % (
            len(chunks), ''.join('<li>%s</li>' % esc(c['label']) for c in chunks))
    return rows

def panel_result(cited, others):
    head = '<div class="ph"><span>Sumber pasal</span><span class="badge">%d dikutip</span></div>' % len(cited)
    cards = ''.join('<div class="pc"><div class="t1">%s</div><div class="t2">%s</div><div class="sn">%s</div></div>'
                    % (esc(uu_name(c['uu'])), loc(c), esc(c['snip'])) for c in cited)
    if not cited:
        cards = '<div class="empty"><div>&#167;</div>Tidak ada pasal yang dikutip dalam jawaban ini.</div>'
    more = ''
    if others:
        more = '<details><summary>Dibaca tetapi tidak dikutip (%d)</summary><ul>%s</ul></details>' % (
            len(others), ''.join('<li>%s</li>' % esc(o) for o in others))
    return head + cards + more

def chat_turn(message, history):
    message = (message or '').strip()
    history = list(history or [])
    if not message:
        yield history, gr.update(), gr.update(), gr.update(), gr.update()
        return
    history.append({'role': 'user', 'content': message})
    yield (list(history), gr.update(value=render_chat(history, 'Mencari pasal yang relevan...'), visible=True),
           panel_loading('Mencari pasal yang relevan...'), gr.update(visible=False), '')

    chunks = R.search(message, TOP_K, 'hybrid')
    yield (list(history), gr.update(value=render_chat(history, 'Menyusun jawaban dari %d pasal...' % len(chunks)), visible=True),
           panel_loading('Menyusun jawaban...', chunks), gr.update(visible=False), gr.update())

    a = answer(message, chunks)
    if a.startswith('ERROR'):
        ai = {'role': 'assistant', 'error': True, 'cited': [],
              'content': 'Maaf, layanan model bahasa sedang bermasalah (kemungkinan kuota habis). Coba lagi beberapa menit.'}
        cited, others = [], [c['label'] for c in chunks]
    else:
        nf = 'tidak ditemukan dalam dokumen' in a.lower()
        parts = set() if nf else cited_parts(a)
        cited, seen = [], set()
        for c in chunks:
            if is_cited(c, parts) and c['label'] not in seen:
                seen.add(c['label'])
                cited.append(meta(c))
        others = [c['label'] for c in chunks if c['label'] not in seen]
        ai = {'role': 'assistant', 'content': a, 'cited': cited, 'notfound': nf}
    history.append(ai)
    yield (list(history), gr.update(value=render_chat(history), visible=True),
           panel_result(cited, others), gr.update(visible=False), gr.update())

def reset():
    return [], gr.update(value='', visible=False), PANEL_EMPTY, gr.update(visible=True), ''

def make_ex(q):
    def f(h):
        yield from chat_turn(q, h)
    return f

def build():
    try:
        blocks = gr.Blocks(title='Asisten Hukum Publik', css=CSS)
    except TypeError:
        blocks = gr.Blocks(title='Asisten Hukum Publik')
    with blocks as demo:
        gr.HTML('<style>' + CSS + '</style>')
        state = gr.State([])
        with gr.Row(elem_id='shell'):
            with gr.Column(scale=0, min_width=270, elem_id='sidebar'):
                gr.HTML(sidebar_top())
                new_btn = gr.Button('+  Percakapan baru', elem_id='new-btn')
                gr.HTML(sidebar_bottom())
            with gr.Column(scale=1, min_width=480, elem_id='main'):
                gr.HTML(TOPBAR)
                with gr.Column(visible=True, elem_id='welcome') as welcome:
                    gr.HTML(WELCOME)
                    with gr.Row(elem_id='ex-grid'):
                        ex_btns = [(q, gr.Button(q, elem_classes=['ex-card'])) for q in EXAMPLES]
                chat = gr.HTML('', visible=False, elem_id='chat')
                with gr.Row(elem_id='inputbar'):
                    msg = gr.Textbox(placeholder='Tulis pertanyaanmu tentang UU 25/2009 atau UU 37/2008...',
                                     show_label=False, lines=1, max_lines=1, container=False,
                                     elem_id='msg', scale=8)
                    send = gr.Button('\u2191', elem_id='send-btn', scale=0, min_width=48)
                    clear = gr.Button('\U0001F5D1', elem_id='clear-btn', scale=0, min_width=48)
                gr.HTML('<div class="note">Alat bantu informasi, bukan nasihat hukum. '
                        'Tiap pertanyaan dijawab sendiri-sendiri, jadi tulis pertanyaan yang lengkap.</div>')
            with gr.Column(scale=0, min_width=360, elem_id='panel'):
                panel = gr.HTML(PANEL_EMPTY)
        outs = [state, chat, panel, welcome, msg]
        msg.submit(chat_turn, [msg, state], outs)
        send.click(chat_turn, [msg, state], outs)
        for q, b in ex_btns:
            b.click(make_ex(q), [state], outs)
        new_btn.click(reset, None, outs)
        clear.click(reset, None, outs)
    return demo

demo = build()

if __name__ == '__main__':
    kw = {}
    if 'css' in inspect.signature(demo.launch).parameters:
        kw['css'] = CSS
    demo.queue(max_size=10).launch(**kw)
