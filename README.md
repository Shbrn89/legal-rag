---
title: Indonesian Legal RAG
emoji: ⚖️
sdk: gradio
app_file: app.py
---

# Indonesian Legal RAG

Tanya-jawab bahasa Indonesia atas UU 25/2009 (Pelayanan Publik) dan UU 37/2008 (Ombudsman RI), dengan sitasi pasal.
Alat bantu informasi, bukan nasihat hukum.

Demo: ISI_LINK_SPACE

## Arsitektur
PDF -> pembersihan teks -> chunk per Pasal (metadata UU, Bab, Pasal, ayat) -> embedding multilingual-e5-small + FAISS dan BM25 -> hybrid (Reciprocal Rank Fusion) -> LLM (Gemini) -> jawaban dengan sitasi.

## Keputusan desain
- Chunk per Pasal agar sitasi akurat dan tiap potongan utuh secara hukum. Pasal panjang dipecah per ayat.
- Hybrid retrieval karena istilah hukum cocok dengan pencarian kata kunci.
- Prompt memaksa jawaban hanya dari konteks, wajib sitasi, dan wajib menolak jika tidak ada jawaban.

## Evaluasi
35 pertanyaan: 28 terjawab dan 7 di luar dokumen.

TEMPEL_TABEL_DARI_eval/hasil_retrieval.md

Penolakan pertanyaan tanpa jawaban: ISI_X dari 7.
Penilaian manual 10 jawaban: ISI_X benar, ISI_Y salah.

## Analisis kegagalan
TULIS_3_SAMPAI_5_CONTOH_DAN_PENYEBAB

## Keterbatasan
- Hanya dua peraturan, dan teks diambil dari PDF pada tanggal pengambilan.
- Rujukan silang antar pasal belum ditangani otomatis.
- Pasal 46 ayat (1) dan (2) UU 37/2008 dinyatakan tidak mengikat oleh Mahkamah Konstitusi menurut basis data peraturan.bpk.go.id.
- Demo memakai kuota gratis Gemini, sehingga bisa terbatas saat ramai.
- Bukan nasihat hukum.

## Menjalankan
    python -m pip install -r requirements.txt
    python -m src.ingest
    python -m src.index
    python app.py
Butuh variabel lingkungan LLM_API_KEY (API key Gemini).
