"""Step 5: does retrieval bring back the right chunks? No model calls, so it's free to run.

Run it from the root of your project:
    uv run python evals/check_retrieval.py
"""
import os
import sys

# Import from the project root you run this from
sys.path.insert(0, os.getcwd())
from assistant import docs, hybrid_retrieve, vector_retrieve
from evals.golden_set import GOLDEN_SET
from evals.text_match import evidence_found


def index_check():
    """Is every evidence phrase in at least one chunk? If not, no retriever can ever find it."""
    for item in GOLDEN_SET:
        for phrase in item["evidence"]:
            if not evidence_found([phrase], docs):
                print("  not in any chunk:", item["id"], phrase)
    print("Index check done.")


def hit_rate(retrieve):
    """How many answerable questions get ALL their evidence phrases back?"""
    hits = 0
    answerable = 0
    for item in GOLDEN_SET:
        if not item["evidence"]:
            continue   # not-in-docs questions have nothing to retrieve
        answerable += 1
        # No question rewriting yet (step 7): a follow-up searches with its history and the question together
        query = " ".join(item["history"] + [item["question"]])
        found = evidence_found(item["evidence"], retrieve(query))
        if len(found) == len(item["evidence"]):
            hits += 1
        else:
            print("  MISS:", item["id"], item["category"], item["question"])
    return f"{hits}/{answerable}"


index_check()
print("Vector search hit rate:", hit_rate(vector_retrieve))
print("Hybrid search hit rate:", hit_rate(hybrid_retrieve))
