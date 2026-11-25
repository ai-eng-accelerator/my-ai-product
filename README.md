# Ask-My-Docs: a cited Q&A assistant over company documents

Ask a question about Kettlecrest Kitchen Co.'s policies and products, and get an answer from its documents with
the file and page it came from, or an honest "I can't find that in the documents." Kettlecrest is a fictional
company; its 11 PDFs (28 pages, with a duplicate file and an outdated policy version) are the training dataset.

**Demo (2 minutes):** <link to your recording>

![Ask-My-Docs answering a returns question with its source](docs/screenshot-answer.png)

## What it does
- Answers only from the documents, and cites the file and page for every answer
- Says "I can't find that in the documents" instead of guessing
- Handles follow-up questions ("What about opened items?") per conversation
- Uses only the current version of each policy, from the document manifest

## How it works
```mermaid
flowchart LR
    A[11 PDFs + manifest] --> B[Load pages with metadata]
    B --> C[Drop duplicates and superseded versions]
    C --> D[Chunk: 1,000 characters]
    D --> E[Chroma vector index]
    Q[Question + conversation history] --> R[Rewrite as a standalone question]
    R --> E
    E --> M[Top 3 chunks]
    M --> G[Claude Haiku: answer + citations]
    G --> O[answer, file and page]
```

## Results (my eval set: 20 visible + 3 of my own questions)
| Version | Score | Notes |
|---|---|---|
| Baseline: vector search, 500-character chunks | 20 / 23 | 3 failures said the text was cut off: a sentence and two tables split across chunks |
| **1,000-character chunks** | **23 / 23** | Fixed all three, broke none; retrieval hit rate 16/17 → 17/17 |
| Hybrid search (BM25 + RRF), 1,000-character chunks | 23 / 23 | No gain over vector search for more code, so not kept |

Every design choice, with its reason and the alternative I considered, is in [DECISIONS.md](DECISIONS.md).

## Run it
```
uv sync
cp .env.example .env        # then add your ANTHROPIC_API_KEY
uv run app.py               # opens the chat at http://127.0.0.1:7860
uv run python evals/run_evals.py
```

## Stack
Python 3.13 · uv · LangChain · Chroma · sentence-transformers (all-MiniLM-L6-v2) · Claude Haiku 5.5 · Gradio (BM25 hybrid search tested, not kept)
