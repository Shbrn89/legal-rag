---
title: Indonesian Legal RAG
emoji: ⚖️
colorFrom: yellow
colorTo: gray
sdk: gradio
app_file: app.py
pinned: false
short_description: Cited Q&A over two Indonesian public-service laws
---

# Indonesian Legal RAG

Question answering over Indonesian public-service law. Answers are drawn only from the text of the statutes, cite the exact article, and the system refuses to answer when the documents do not cover the question.

**Documents:** Law No. 25 of 2009 on Public Service (UU 25/2009) and Law No. 37 of 2008 on the Ombudsman of the Republic of Indonesia (UU 37/2008).

![Answer with source panel](docs/screenshot-answer.png)
![Refusal on an out-of-scope question](docs/screenshot-refusal.png)

> Information tool, not legal advice.

## What it does

| Question (Indonesian) | Behaviour |
|---|---|
| *Berapa lama batas waktu mengajukan pengaduan?* | Answers "30 days" and cites UU 25/2009 Article 42 paragraph (2) |
| *Apa saja tugas Ombudsman?* | Lists the Ombudsman's duties and cites UU 37/2008 Article 7 |
| *Siapa presiden Indonesia saat ini?* | Refuses: "Tidak ditemukan dalam dokumen yang tersedia." |

The chat interface shows which articles the model actually cited, with the article text next to the answer, so a reader can check the answer against the source.

## How it works

```
Phase 1: build the index (run once)

  PDF (2 laws) -> ingest.py -> index.py -> data/chunks.json + data/index.faiss
                  clean text   embed
                  split by     chunks
                  article

Phase 2: answer a question (every request)

  Question -> retrieve.py -> generate.py -> Answer + citations
              dense (e5 + FAISS)  LLM sees only the retrieved
              + BM25, fused (RRF) articles and a strict prompt
              top 8 articles
```

1. **Ingestion (`src/ingest.py`).** Extracts text with `pypdf`, removes page headers, continuation lines and watermarks, and splits each law into articles (Pasal). Long articles are split by paragraph (ayat), and the opening sentence of the article is repeated in every paragraph chunk. Each chunk keeps metadata (law, chapter, article, paragraph) and an explanatory-note text when it carries real content. Each law also gets a title-and-preamble chunk.
2. **Indexing (`src/index.py`).** Embeds chunks with `intfloat/multilingual-e5-small` and stores them in a FAISS inner-product index. The law name and chapter title are prepended to the text that is embedded, but not shown to the reader.
3. **Retrieval (`src/retrieve.py`).** Runs dense search and BM25 (with an Indonesian stopword list) and fuses the two rankings with Reciprocal Rank Fusion. The dense ranking has weight 2. The top 8 articles go to the LLM.
4. **Generation (`src/generate.py`).** Calls Gemini through its OpenAI-compatible endpoint. The prompt allows only the retrieved context, requires a citation such as `[UU 25/2009 Pasal 42 ayat (2)]`, allows partial answers, and tells the model to refuse only if the context is unrelated.
5. **Interface (`app.py`, `api.py`).** A Gradio chat UI with a sources panel, and a FastAPI `/ask` endpoint that uses the same retriever and generator.

## Design decisions

- **One chunk per article.** Legal questions are answered at article level, and citations stay exact. On the main set, article chunks reached Hit@3 of 0.89 against 0.75 for fixed-size chunks (see Evaluation).
- **Hybrid retrieval.** Legal text contains technical terms (for example *ajudikasi*, *maklumat pelayanan*) that keyword search matches well, while embeddings help with everyday phrasing.
- **Strict, honest prompt.** The first prompt refused 4 of 28 answerable questions. Relaxing it (allow partial answers, map everyday words to legal terms) brought that to 0 of 28 without hurting refusals on out-of-scope questions.
- **Eight articles, not five.** For some questions the right article sat at rank 6 (see Failure analysis).

## Evaluation

Gold labels are article IDs that I identified by reading the PDFs. *Hit@k* means at least one gold article appears among the top-k retrieved chunks. All numbers come from small sets, so one question moves a score by 0.04 (main set) or 0.11 (held-out set). Differences of one or two questions are not evidence that one method is better.

### Retrieval, main set (28 answerable questions)

| Chunking | Retrieval | Hit@1 | Hit@3 | Hit@5 | Hit@8 |
|---|---|---|---|---|---|
| Fixed size | dense | 0.61 | 0.75 | 0.79 | 0.82 |
| Fixed size | sparse | 0.50 | 0.68 | 0.86 | 0.89 |
| Fixed size | hybrid | 0.64 | 0.75 | 0.86 | 0.93 |
| Per article | dense | 0.64 | 0.82 | 0.93 | 0.93 |
| Per article | sparse | 0.57 | 0.75 | 0.79 | 0.89 |
| **Per article** | **hybrid** | **0.68** | **0.89** | **0.93** | **0.93** |

### Retrieval, held-out set (9 answerable questions, written after the design was fixed)

| Chunking | Retrieval | Hit@1 | Hit@3 | Hit@5 | Hit@8 |
|---|---|---|---|---|---|
| Fixed size | dense | 0.89 | 0.89 | 0.89 | 0.89 |
| Fixed size | sparse | 0.78 | 1.00 | 1.00 | 1.00 |
| Fixed size | hybrid | 0.78 | 0.89 | 0.89 | 1.00 |
| Per article | dense | 0.67 | 0.89 | 1.00 | 1.00 |
| Per article | sparse | 0.67 | 1.00 | 1.00 | 1.00 |
| Per article | hybrid | 0.67 | 1.00 | 1.00 | 1.00 |

The held-out questions only cover UU 25/2009.

### Before and after the fixes (per article, hybrid, main set)

| Version | Hit@1 | Hit@3 | Hit@5 | Hit@8 | Over-refusals |
|---|---|---|---|---|---|
| First version | 0.64 | 0.79 | 0.79 | 0.86 | 4 / 28 |
| After fixes | 0.68 | 0.89 | 0.93 | 0.93 | 0 / 28 |

The fixes were: law name and chapter context in each chunk, Indonesian stopwords for BM25, dense weight 2 in the fusion, eight retrieved articles instead of five, and a less rigid prompt.

### Answer level (Gemini)

| Check | Main set | Held-out set |
|---|---|---|
| Refused out-of-scope questions | 7 / 7 | 3 / 3 |
| Refused an answerable question by mistake | 0 / 28 | 0 / 9 |
| Gold article missing from the top 8 | 2 / 28 | 0 / 9 |

## Failure analysis

1. **Everyday wording that shares no vocabulary with the article.** Two questions about where to complain when an agency does not respond missed UU 25/2009 Articles 40 and 46 in the top 8 (dense rank 12 to 84, sparse rank 7 to 28). Both answers were still honest about what they could not cover, but incomplete. The dense weight of 2 helped the average but pushed Article 46 down on one of these questions. Planned: query rewriting into legal terms and splitting the explanatory notes into their own chunks.
2. **The right article crowded out of the top 5.** For "what are the Ombudsman's duties", UU 37/2008 Article 7 ranked sixth because the word "Ombudsman" appears in many articles, and the model correctly refused given the context it saw. Fix: retrieve 8 articles.
3. **Empty opening chunk and no title chunk.** Splitting by paragraph left the opening sentence of Article 1 as a useless chunk, and questions about the law itself had nothing to retrieve. Fix: repeat the opening sentence in each paragraph chunk and add a title-and-preamble chunk.
4. **Over-strict prompt.** The first prompt refused 4 of 28 answerable questions. A prompt that allows partial answers removed these without breaking refusals on out-of-scope questions.

## Limitations

- Two laws only, and the text comes from PDFs fetched at one point in time. Laws can change.
- Evaluation sets are small and the gold labels were written by the author.
- The held-out set covers UU 25/2009 only, so UU 37/2008 has no independent test yet.
- Hit@k measures retrieval, not whether the final answer is correct. Answer correctness was checked by hand on a small sample.
- Hybrid retrieval is not clearly better than dense-only here, and the dense weight was chosen after looking at the main set.
- Cross-references between articles ("as referred to in Article 40 paragraph (3)") are not resolved.
- Each question is answered on its own. There is no conversation memory.
- According to the peraturan.bpk.go.id database, the Constitutional Court declared Article 46 paragraphs (1) and (2) of UU 37/2008 not legally binding. The index still contains that text.
- The demo uses a free Gemini quota and may be limited when busy.

## Run locally

```bash
python -m pip install -r requirements.txt
export LLM_API_KEY="your-gemini-api-key"

python -m src.ingest      # parse the PDFs in data/ into data/chunks.json
python -m src.index       # build data/index.faiss
python app.py             # chat UI on http://127.0.0.1:7860
```

The PDFs are expected at `data/uu_25_2009.pdf` and `data/uu_37_2008.pdf`. The model name is set in `src/generate.py`.

### API

```bash
python -m uvicorn api:app --port 8000
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Apa saja tugas Ombudsman?"}'
```

The response contains `answer` and `sources` (label and a text excerpt for each retrieved article).

### Reproduce the evaluation

```bash
python -m src.build_fixed          # fixed-size chunk baseline
python -m eval.run_eval            # retrieval table
python -u -m eval.run_overrefusal  # answerable questions refused by mistake
python -u -m eval.run_abstain      # out-of-scope questions

QFILE=eval/heldout.jsonl python -m eval.run_eval   # same, on the held-out set
```

Results from my runs are saved under `eval/hasil/`.

## Project structure

```
app.py                 Gradio chat interface with sources panel
api.py                 FastAPI /ask endpoint
src/
  ingest.py            PDF -> cleaned text -> article chunks
  index.py             embeddings -> FAISS index
  retrieve.py          dense + BM25 + rank fusion
  generate.py          prompt and Gemini call
  build_fixed.py       fixed-size chunk baseline for comparison
eval/
  questions.jsonl      main evaluation set
  heldout.jsonl        held-out set
  run_*.py             evaluation scripts
  hasil/               saved results
data/                  PDFs, chunks.json, index.faiss
```

## Roadmap

Ideas that I have not built or measured yet:

- Cross-encoder reranking (`bge-reranker-v2-m3`) and `bge-m3` embeddings, with an ablation against the current setup.
- Query rewriting from everyday language into legal terms before retrieval.
- Conversation memory for follow-up questions.
- More laws, for example Law No. 14 of 2008 on Public Information Disclosure.
- Following cross-references between articles.

## Disclaimer

This project is an information tool. It is not legal advice and does not replace a lawyer or the official legal texts.

