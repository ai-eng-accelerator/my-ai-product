# DECISIONS.md

One row per choice: what you chose, why (with your own numbers once you have them), and what you considered instead.
Interviewers ask "why this and not that?" This file is your answer. Fill a row when the step that makes the choice is done.

| Area | Step | Choice | Why | Considered instead |
|---|---|---|---|---|
| Duplicate files | 3 | Drop any page whose exact text was already seen (keeps faq.pdf, drops its copy: 28 → 25 pages) | The same text twice wastes retrieval slots and crowds out other chunks | Hashing whole files: catches only whole-file copies |
| Document versions | 3 | Index current versions only, using the manifest's status column (25 → 23 pages) | The text can't say which policy applies today, and exact dedupe misses near-duplicates | Keep both and label versions in the prompt: only needed to answer "what was the old policy?" |
| Chunking | 4 | | | |
| Embeddings and vector store | 4 | | | |
| Model | 6 | | | |
| Follow-up questions | 7 | | | |
| "I don't know" | 8 | | | |
| Evaluation | 9 | | | |
| Retrieval improvement | 10 | | | |
| Sharing | 11 | | | |

**Baseline score (step 9):** __ / 23  ·  **After the improvement (step 10):** __ / 23
