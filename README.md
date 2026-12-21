# Hybrid RAG: cited answers from a deal archive

[![Checks](https://github.com/rishabh-b-27/hybrid-rag/actions/workflows/checks.yml/badge.svg)](https://github.com/rishabh-b-27/hybrid-rag/actions/workflows/checks.yml)

Ask a question about archived M&A deal notes and get back one sentence copied word for word from the note that supports it, with the note and sentence number. If nothing in the archive supports an answer, it says so instead of guessing.

The retrieval runs fully locally: no embedding API, no vector database, no hosted model. The same JavaScript index runs in the browser, behind an MCP server and in the benchmark. Part of [Revisit](https://github.com/rishabh-b-27/Revisit), a tool for screening shelved buyout deals. The archive in this repository is fictional.

```
$ python -m lab.archive "Which deal needed a leadership handover?"
{
  "answer": "Project Vertex — The founder refused a sale until a succession plan was in place. [1]",
  "sources": [{"id": 3, "name": "Project Vertex", "date": "2022-11-14", "line": 1, "quote": "The founder refused a sale until a succession plan was in place."}],
  ...
}
```

## How it works

```mermaid
flowchart LR
  Q[Question] --> T[Tokenise and drop stop words]
  T --> B[BM25 over note sentences]
  T --> V[9-axis finance vector, cosine]
  B --> F[Reciprocal rank fusion]
  V --> F
  F --> R[Rerank: term coverage, phrase match, similarity]
  R --> K[Top 3 cited sentences]
  K --> L[Qwen 0.5B, grammar-constrained]
  L --> C{Quote found verbatim in the cited sentence?}
  C -- yes --> A[Model's quote]
  C -- no --> A2[Top retrieved sentence]
```

1. **Two retrievers.** Each note is split into sentences. BM25 scores keyword overlap. A second retriever maps text onto nine hand-written finance concepts (succession, pricing, returns, financing, contracts, reopening, earnings, regulation, customers) and scores cosine similarity, so "leadership handover" finds "succession plan" without sharing a word.
2. **Fusion and reranking.** Reciprocal rank fusion merges the two top-12 lists. A reranker adds query-term coverage, an exact-phrase bonus and similarity. Candidates with no term overlap and weak similarity are dropped, which is how unanswerable questions return nothing.
3. **Named deals.** If the question names a project ("Why did Ember stop?"), only that project's notes are searched. Naming a project that doesn't exist returns nothing rather than the nearest other deal.
4. **Constrained generation.** A local Qwen2.5 0.5B model picks the best of the three sentences. Its output is restricted by a grammar to `number|exact sentence` for the retrieved sentences only, so it cannot cite a source that wasn't retrieved or invent text.
5. **Verification.** The answer is accepted only if the quoted text appears verbatim in the cited sentence. Otherwise the top retrieved sentence is returned instead and `generated` is false.

## Results

On the 12 test questions in [`lab/questions.json`](lab/questions.json), 9 answerable and 3 with no supporting note:

| Stage | Correct | Notes |
| --- | ---: | --- |
| Retrieval, top source | 12 / 12 | Includes the 3 correct abstentions. Checked on every push by `lab.checks` |
| Full pipeline with Qwen | 11 / 12 | From the [model-evals](https://github.com/rishabh-b-27/model-evals) benchmark; the model picked a different retrieved sentence once |

The archive has eight short notes written by the same author as the questions. These numbers show the pipeline behaves as designed on these fixtures; they are not an estimate of accuracy on a real deal archive.

## Run it

Python 3.13 and Node 24. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu llama-cpp-python==0.3.38
python -m lab.local          # downloads Qwen2.5-0.5B-Instruct Q4_K_M and checks its SHA-256
python -m unittest lab.checks
python -m lab.archive "Which deal needed a leadership handover?"
```

On Apple silicon, replace `/whl/cpu` with `/whl/metal`. The retrieval tests need no model weights. Weights are pinned to a Hugging Face revision and checksum in [`lab/model.json`](lab/model.json); set `REVISIT_MODEL` to use a copy stored elsewhere. Keep weights out of version control.

## Layout

| Path | What it does |
| --- | --- |
| [`hosted/assets/archive.js`](hosted/assets/archive.js) | BM25, concept vectors, fusion, reranking, and a small browser search widget |
| [`lab/archive.py`](lab/archive.py) | Calls the retriever, asks Qwen to choose a sentence, verifies the quote |
| [`lab/local.py`](lab/local.py) | Downloads and verifies the model, grammar-constrained generation |
| [`lab/checks.py`](lab/checks.py) | Retrieval on all 12 questions, and a test that a fabricated citation is rejected |
| [`lab/answer.txt`](lab/answer.txt) | The prompt |
| [`sample.json`](sample.json) | The fictional deal archive |

## Limitations

- The nine concept axes are hand-written for this vocabulary. A real archive needs learned embeddings or a much larger concept list.
- Answers are single sentences. Questions that need two sentences combined, or arithmetic across notes, are out of scope.
- A verbatim quote proves where the text came from, not that it answers the question correctly. Check the cited note.
- Note text is treated as data in the prompt, and the grammar limits what the model can output, but notes from untrusted sources should still be reviewed.
