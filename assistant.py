"""The fixed interface for Ask-My-Docs.

Every stage keeps this function's name, its two inputs and the two keys it returns.
In Stage 1 you replace the body with your RAG pipeline.
"""
from ingest import load_and_index

# ---- The index: built once, when this file is imported ----
docs, vector_store = load_and_index()

FINAL_K = 3   # how many chunks the model gets, as in the RAG course
retriever = vector_store.as_retriever(search_kwargs={"k": FINAL_K})


def vector_retrieve(question):
    """Retrieval: the course's vector search."""
    return retriever.invoke(question)


def ask(question, thread_id):
    """One question in, an answer and its citations out.

    question:  what the user typed
    thread_id: which conversation this belongs to; the same id means a follow-up
    returns:   {"answer": str,
                "citations": [{"source": "<file name in data/docs>", "page": <int, counted from 1>}]}
               citations is [] when the answer isn't in the documents
    """
    # Placeholder until step 6: always says it can't find the answer
    return {"answer": "I can't find that in the documents.", "citations": []}
