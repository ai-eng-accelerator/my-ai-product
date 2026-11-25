# DECISIONS.md

One row per choice: what you chose, why (with your own numbers once you have them), and what you considered instead.
Interviewers ask "why this and not that?" This file is your answer. Fill a row when the step that makes the choice is done.

| Area | Step | Choice | Why | Considered instead |
|---|---|---|---|---|
| Duplicate files | 3 | Drop any page whose exact text was already seen (keeps faq.pdf, drops its copy: 28 → 25 pages) | The same text twice wastes retrieval slots and crowds out other chunks | Hashing whole files: catches only whole-file copies |
| Document versions | 3 | Index current versions only, using the manifest's status column (25 → 23 pages) | The text can't say which policy applies today, and exact dedupe misses near-duplicates | Keep both and label versions in the prompt: only needed to answer "what was the old policy?" |
| Chunking | 4 | RecursiveCharacterTextSplitter, 500 characters, 50 overlap (as in the RAG course): 51 chunks | Pages are only 650 to 1,100 characters, so 500 splits each into 2 or 3 sections. The size counts characters, not tokens | 1,000 characters: about one chunk per page, so less precise matches |
| Embeddings and vector store | 4 | all-MiniLM-L6-v2 and Chroma in memory, rebuilt at every start | Free and local, as in the course; 23 pages index in seconds | A paid embedding API; saving the index to disk |
| Model | 6 | Claude Haiku 5.5, default settings (it doesn't accept a temperature) | The cheapest current Claude model; answers are short and factual | Claude Sonnet: stronger, costs more |
| Follow-up questions | 7 | Rewrite into a standalone question; history per thread_id, both sides of every turn saved | The course's version never saved its turns, so follow-ups lost the subject | Search with the whole history: noisy queries |
| "I don't know" | 8 | One sentence in the prompt, and no citations when the answer says it can't find it | All 3 not-in-docs questions pass, with no citations | A cut-off on the retrieval similarity score |
| Evaluation | 9 | 20 visible + 3 own questions; a judge (Haiku) for correctness, plus an exact (file, page) citation check | Same checks as the team's harness; citations are checked without a model | Ragas or DeepEval: more metrics, harder to explain |
| Retrieval improvement | 10 | Chunks of 1,000 characters (100 overlap) instead of 500; vector search kept | 3 baseline failures said the text was cut off (a sentence and two tables split across chunks). Score 20/23 → 23/23 (fixed v11, v19, m03; broke none); hit rate 16/17 → 17/17 | Hybrid search (BM25 + RRF): 23/23 at 1,000 characters, no gain for more code; at 500 its hit rate fell to 15/17. Reranking not tried |
| Sharing | 11 | A local Gradio app, shown through a 2-minute demo recording and the README | Free, nothing online, no secrets to protect; the recording works even when my laptop is off | A Gradio share link (share=True): temporary, and blocked on some work laptops. Paid hosting: the permanent public link comes in Stage 3 (Cloud Run) |

**Baseline score (step 9):** 20 / 23  ·  **After the improvement (step 10):** 23 / 23
