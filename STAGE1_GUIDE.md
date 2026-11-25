# Stage 1: Ask-My-Docs, step by step

<!-- DRAFT (Nov 23): numbers marked ⚠️ are filled in from the reference build's real run before builders see this. -->

You'll build a chat assistant for Kettlecrest Kitchen Co.'s support team. It answers questions from the company's
documents, cites the file and page for every answer, says "I can't find that" when the answer isn't there, handles
follow-up questions, and has a score you can quote. Kettlecrest is a fictional company.

**How each step works:** watch the clip, do the same in your own repo, run the "You're done when" check, commit in
your own words, move on. In **type along** steps, type the code yourself with Tab completion off. In the other steps
you may write the code however you like, including with the agent, but you must be able to explain every line.

**Stuck?** Every step has a tag in the reference repo. `git checkout s05-retrieval` (for example) shows the project
exactly as it should look after that step. Compare, don't copy: `git diff s04-index s05-retrieval` shows what changed.

**Your one fixed rule:** `assistant.py` must keep `ask(question, thread_id)` returning
`{"answer": ..., "citations": [{"source": file name, "page": number}]}`, with `citations` empty when the answer
isn't in the documents. Everything else is yours to change.

---

## 1. Copy the starter pieces, tour the repo
**What you build:** nothing yet. Copy `data/`, `evals/`, `assistant.py`, `DECISIONS.md` and this guide into your repo, then install the libraries:
```
uv add langchain langchain-chroma langchain-text-splitters langchain-anthropic langchain-huggingface sentence-transformers chromadb pypdf rank-bm25 pandas gradio
```
**You're done when:** `uv run python evals/check_interface.py` prints **Documents found: 11** and **Interface OK**.
**Commit:** e.g. "Add Stage 1 starter pieces" (your words). **Tag:** `s01-starter`

## 2. Load the PDFs with their metadata (type along)
**What you build:** `ingest.py` with `read_manifest()` and `load_pages()`. Every page gets its row from `data/manifest.csv`, the bare file name as `source`, and its page number counted from 1, as printed.
**You're done when:** `uv run ingest.py` prints **Pages loaded: 28**, then `First page: returns-policy-2025.pdf version 1.0 superseded`.
**Tag:** `s02-load-pdfs`

## 3. Dedupe and handle the two policy versions (type along)
**What you build:** `drop_duplicates()`, `current_only()` and the helper `show_pages_with()`.
Before you run it, predict: will removing exact duplicates also remove the old returns policy?
**You're done when:** you see **28 → 25 → 23**, and only `returns-policy-2026.pdf` (v2.0) says 45 days.
**DECISIONS.md:** fill the "Duplicate files" and "Document versions" rows.
**Tag:** `s03-clean`

## 4. Chunk and index
**What you build:** `chunk()`, `build_index()` and `load_and_index()`: 500-character chunks (characters, not tokens), the course's embedding model, Chroma in memory.
**You're done when:** the run prints **Chunks: 51**, the longest chunk (no more than 500 characters), and the closest chunk to a returns question comes from `returns-policy-2026.pdf`.
**Try:** set `CHUNK_SIZE = 100`. Predict the chunk count first, then run. Put it back.
**If the model download fails** (an error about `model.safetensors`, often "403 Forbidden"): turn off any work VPN and run it again. Still failing? Run `HF_HUB_DISABLE_XET=1 uv run ingest.py`. The model is saved after the first download, so you only need this once.
**DECISIONS.md:** "Chunking" and "Embeddings and vector store". **Tag:** `s04-index`

## 5. Test retrieval
**What you build:** `assistant.py` builds the index when it's imported and has `vector_retrieve()`; `evals/check_retrieval.py` checks the visible questions' evidence phrases. No model calls, so it's free.
**You're done when:** `uv run python evals/check_retrieval.py` prints **Index check done.** with no "not in any chunk" lines, then **Vector search hit rate: 16/17**, with the miss listed.
**Try:** set `FINAL_K = 1`. Predict the hit rate first. **Tag:** `s05-retrieval`

## 6. Build `ask()` with source and page citations (type along)
**What you build:** the model (Claude Haiku), `Citation` and `GroundedAnswer`, `build_context()` (every chunk labelled with file, page and version), `build_prompt()`, `generate()`, `run_rag()` and `ask()`. No memory yet.
**You're done when:** `check_interface.py` still says **Interface OK**, and "How many days do I have to return an item?" answers 45 days, citing `returns-policy-2026.pdf` page 1.
**DECISIONS.md:** "Model". **Tag:** `s06-ask`

## 7. Follow-up questions (type along)
**What you build:** `rewrite_question()` and a `histories` dictionary keyed by `thread_id`. `ask()` saves both the question and the answer after every turn.
**You're done when:** in one thread, "Can I return something I've already opened?" then "Is there a fee for that?" gets the 10% fee. The same follow-up in a new thread doesn't know what "that" is.
**DECISIONS.md:** "Follow-up questions". **Tag:** `s07-followups`

## 8. "I don't know" handling
**What you build:** one sentence in the prompt, and empty citations when the answer says it can't find it.
**You're done when:** "What are this year's Black Friday deals?" answers "I can't find that in the documents." with `citations: []`.
**Try:** remove the sentence. Predict what the model says now. Put it back.
**DECISIONS.md:** "I don't know". **Tag:** `s08-idk`

## 9. Run the visible evals for a baseline score (type along)
**What you build:** three questions of your own in `evals/my_questions.py` (different categories, your own reference answers), and the bottom of `evals/run_evals.py` that runs everything.
**You're done when:** `uv run python evals/run_evals.py` prints **SCORE: __ / 23** and saves `evals/results/baseline.csv`. For every failure, write one line in your notes: which stage broke (retrieval, augmentation or generation)?
**DECISIONS.md:** "Evaluation" and the baseline score. **Tag:** `s09-baseline`

## 10. Fix what the failures point to, then re-measure
**What you build:** nothing new at first: read your step 9 failures and name the stage that broke. If answers say the text was "cut off", a sentence or a table was split across chunks, and the fix is in chunking: try `CHUNK_SIZE = 1000`, `CHUNK_OVERLAP = 100`. Then try a second idea, hybrid search (BM25 + RRF, as in the RAG course), and keep it only if it beats the new score.
**You're done when:** `uv run python evals/run_evals.py chunk1000` prints **Before: 20/23 After: 23/23** (or your own numbers) and the questions fixed and broken; you've measured hybrid search the same way and written down which one you kept and why.
**Try:** before you change anything, predict which questions the bigger chunks will fix.
**DECISIONS.md:** "Retrieval improvement", with your numbers, including the idea you rejected. *Behind schedule? Skip this step.* **Tag:** `s10-improve`

## 11. Gradio chat UI
**What you build:** `app.py`, drafted by the agent from a short prompt, then reviewed by you. Each visitor needs their own `thread_id`.
**You're done when:** `uv run app.py` opens a chat at http://127.0.0.1:7860 that answers with its sources listed, and two browser windows don't share one conversation (ask a follow-up in each). Optional: `demo.launch(share=True)` gives a temporary public link, but some work laptops block it, so your demo recording is what you show people.
**DECISIONS.md:** "Sharing". **Tag:** `s11-ui`

## 12. Demo recording, portfolio README, DECISIONS.md
**What you build:** a 2-minute demo recording (a cited answer, a follow-up, an "I can't find that"); a README with a screenshot, the architecture diagram and your before/after scores; every DECISIONS.md row filled.
**You're done when:** every item below is ticked, and you've recorded a 3-minute explain-back of your own code.
**Tag:** `s12-finish`

---

## Done checklist
- [ ] 28 pages loaded; duplicates and the superseded policy removed (23 pages)
- [ ] Every answer cites a file and page; "I can't find that" cites nothing
- [ ] Follow-up questions work per conversation
- [ ] Baseline score, and one improvement measured before and after
- [ ] DECISIONS.md filled in, with your numbers
- [ ] Chat UI works with separate conversations; demo recorded; README pushed
