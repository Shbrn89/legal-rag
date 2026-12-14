# Indonesian Legal RAG

Tanya-jawab bahasa Indonesia atas UU 25/2009 (Pelayanan Publik) dan UU 37/2008 (Ombudsman RI), dengan sitasi pasal dan penolakan menjawab bila tidak ada di dokumen. Alat bantu informasi, bukan nasihat hukum.

Demo: ISI_LINK_SPACE

## Arsitektur
PDF -> pembersihan teks -> chunk per Pasal (metadata UU, Bab, Pasal, ayat; konteks nama UU dan judul Bab ikut diindeks) -> embedding multilingual-e5-small + FAISS dan BM25 (stopword Indonesia) -> hybrid (Reciprocal Rank Fusion, bobot dense 2x) -> 8 pasal teratas ke LLM (Gemini) -> jawaban dengan sitasi.

## Keputusan desain
- Chunk per Pasal agar sitasi tepat; pasal panjang dipecah per ayat dengan kalimat pembuka pasal ikut ke tiap ayat.
- Chunk judul dan konsiderans per UU, agar pertanyaan tentang identitas UU bisa dijawab.
- Hybrid retrieval karena istilah hukum cocok dengan pencarian kata kunci; bobot dense 2x dipilih setelah melihat hasil di set utama (lihat Keterbatasan).
- Prompt memaksa jawaban hanya dari konteks, wajib sitasi, dan menolak hanya jika konteks tidak berkaitan sama sekali.

## Evaluasi
Gold label ditulis sendiri dengan membaca PDF. Hit@k = pasal yang benar masuk k hasil teratas.

Set utama: 28 pertanyaan terjawab dan 7 di luar dokumen.

| Konfigurasi | Mode | Hit@1 | Hit@3 | Hit@5 | Hit@8 |
|---|---|---|---|---|---|
| Chunk tetap | dense | 0.61 | 0.75 | 0.79 | 0.82 |
| Chunk tetap | sparse | 0.50 | 0.68 | 0.86 | 0.89 |
| Chunk tetap | hybrid | 0.64 | 0.75 | 0.86 | 0.93 |
| Chunk per pasal | dense | 0.64 | 0.82 | 0.93 | 0.93 |
| Chunk per pasal | sparse | 0.57 | 0.75 | 0.79 | 0.89 |
| Chunk per pasal | hybrid | 0.68 | 0.89 | 0.93 | 0.93 |

Held-out: 9 pertanyaan terjawab dan 3 di luar dokumen, dibuat setelah desain dan prompt ditetapkan (semuanya tentang UU 25/2009).

| Konfigurasi | Mode | Hit@1 | Hit@3 | Hit@5 | Hit@8 |
|---|---|---|---|---|---|
| Chunk tetap | dense | 0.89 | 0.89 | 0.89 | 0.89 |
| Chunk tetap | sparse | 0.78 | 1.00 | 1.00 | 1.00 |
| Chunk tetap | hybrid | 0.78 | 0.89 | 0.89 | 1.00 |
| Chunk per pasal | dense | 0.67 | 0.89 | 1.00 | 1.00 |
| Chunk per pasal | sparse | 0.67 | 1.00 | 1.00 | 1.00 |
| Chunk per pasal | hybrid | 0.67 | 1.00 | 1.00 | 1.00 |

Sebelum dan sesudah perbaikan (chunk per pasal + hybrid, set utama):

| Versi | Hit@1 | Hit@3 | Hit@5 | Hit@8 | Salah menolak |
|---|---|---|---|---|---|
| Awal | 0.64 | 0.79 | 0.79 | 0.86 | 4/28 |
| Sesudah | 0.68 | 0.89 | 0.93 | 0.93 | 0/28 |

Jawaban akhir (Gemini): penolakan pertanyaan di luar dokumen 7/7 (set utama) dan 3/3 (held-out); salah menolak 0/28 dan 0/9. Penilaian manual 10 jawaban: ISI_BENAR benar, ISI_SALAH salah.

Dengan sampel sekecil ini, satu pertanyaan setara 0,04 (set utama) dan 0,11 (held-out); perbedaan satu sampai dua pertanyaan tidak boleh dibaca sebagai keunggulan metode.

## Analisis kegagalan
1. **Pertanyaan sehari-hari tanpa kosakata pasal.** Dua pertanyaan tentang ke mana mengadu bila instansi tidak menanggapi gagal mengambil Pasal 40 dan 46 UU 25/2009 di 8 besar (peringkat dense 12 sampai 84, sparse 7 sampai 28). Jawaban tetap jujur menyebut bagian yang tidak tercakup, tetapi kurang lengkap. Pembobotan dense 2x menaikkan hasil rata-rata tetapi menurunkan peringkat Pasal 46 pada salah satu pertanyaan. Rencana: penulisan ulang pertanyaan ke istilah hukum dan pemisahan teks Penjelasan menjadi chunk sendiri.
2. **Pasal yang tepat tenggelam di top-5.** Pertanyaan tentang tugas Ombudsman menempatkan UU 37/2008 Pasal 7 di urutan ke-6 karena kata Ombudsman muncul di banyak pasal, sehingga LLM menolak menjawab. Perbaikan: ambil 8 pasal.
3. **Chunk pembuka pasal kosong dan tidak ada chunk judul.** Pemecahan per ayat membuat kalimat pembuka Pasal 1 menjadi chunk tanpa isi, dan pertanyaan tentang identitas UU gagal. Perbaikan: gabungkan pembuka ke tiap ayat dan tambah chunk judul.
4. **Prompt terlalu kaku.** Versi awal salah menolak 4 dari 28 pertanyaan terjawab; prompt yang lebih longgar menurunkannya ke 0/28 tanpa menurunkan penolakan di luar dokumen (7/7 dan 3/3).

## Keterbatasan
- Sampel evaluasi kecil, dan gold label ditulis sendiri oleh penulis proyek.
- Set held-out hanya mencakup UU 25/2009, sehingga UU 37/2008 belum diuji secara independen.
- Hit@k hanya mengukur retrieval pasal, bukan kebenaran jawaban akhir; kebenaran jawaban dinilai manual pada 10 contoh.
- Hybrid tidak terbukti lebih baik daripada dense secara meyakinkan; bobot dense 2x dipilih setelah melihat hasil set utama.
- Rujukan silang antar pasal belum ditangani otomatis.
- Pasal 46 ayat (1) dan (2) UU 37/2008 dinyatakan tidak mengikat oleh Mahkamah Konstitusi menurut basis data peraturan.bpk.go.id.
- Teks diambil dari PDF pada tanggal pengambilan; peraturan bisa berubah.
- Demo memakai kuota gratis Gemini sehingga bisa terbatas saat ramai.
- Bukan nasihat hukum.

## Menjalankan
    python -m pip install -r requirements.txt
    python -m src.ingest
    python -m src.index
    python app.py
Butuh variabel lingkungan LLM_API_KEY (API key Gemini).
