# Cited archive search

BM25 and nine hand-written finance vectors return two candidate lists. Reciprocal rank fusion combines them. A reranker scores query coverage, adjacent words and cosine similarity. Local Qwen selects a verbatim sentence from the top three. The original archive is fictional.

Use Python 3.13 and Node 24. Run these commands from the repository root. For Apple silicon replace /whl/cpu with /whl/metal.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install --only-binary=:all: --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu llama-cpp-python==0.3.38
    python -m lab.local

The downloader verifies the pinned Qwen 0.5B GGUF. Keep model weights outside version control.

    python -m unittest lab.checks
    python -m lab.archive "Which deal needed a leadership handover?"

Inspect the cited note ID and sentence number. A correct quotation can still be the wrong answer. The retrieval checks run without weights.
