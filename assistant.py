"""Ask-My-Docs for Kettlecrest's support team, behind the fixed interface ask(question, thread_id).

Every stage keeps ask()'s name, its two inputs and the two keys it returns.
"""
import re
from typing import List

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field
from rank_bm25 import BM25Okapi

from ingest import load_and_index

load_dotenv()   # ANTHROPIC_API_KEY from .env

# ---- The index: built once, when this file is imported ----
docs, vector_store = load_and_index()

FINAL_K = 3   # how many chunks the model gets, as in the RAG course
retriever = vector_store.as_retriever(search_kwargs={"k": FINAL_K})


def vector_retrieve(question):
    """Retrieval: the course's vector search."""
    return retriever.invoke(question)


# ---- Step 10: hybrid search (keyword + vector, merged with RRF) ----

CANDIDATES = 10   # each search proposes 10 chunks; we keep the best FINAL_K after merging


def bm25_tokenize(text):
    """Lowercase words and codes: "KE-CG2" becomes "ke", "cg2", the same in chunks and questions."""
    return re.findall(r"[a-z0-9]+", text.lower())


wide_vector = vector_store.as_retriever(search_kwargs={"k": CANDIDATES})

# The keyword index: every chunk as a list of words
chunk_words = []
for doc in docs:
    chunk_words.append(bm25_tokenize(doc.page_content))
bm25_index = BM25Okapi(chunk_words)


def bm25_retrieve(question):
    """Keyword search: the CANDIDATES chunks with the highest BM25 scores."""
    scores = bm25_index.get_scores(bm25_tokenize(question))
    positions = sorted(range(len(docs)), key=lambda i: scores[i], reverse=True)   # highest score first
    best = []
    for i in positions[:CANDIDATES]:
        best.append(docs[i])
    return best


def rrf_merge(result_lists, top_n):
    """Reciprocal Rank Fusion: each list gives a chunk 1 / (60 + its rank); add them up."""
    scores = {}   # chunk text -> its RRF score
    chunks = {}   # chunk text -> the chunk itself
    for results in result_lists:
        for rank, doc in enumerate(results, start=1):
            text = doc.page_content   # the same chunk has the same text in both lists
            if text not in scores:
                scores[text] = 0
            scores[text] += 1 / (60 + rank)
            chunks[text] = doc

    ranked = sorted(scores.items(), key=lambda pair: pair[1], reverse=True)   # highest score first
    merged = []
    for text, score in ranked[:top_n]:
        merged.append(chunks[text])
    return merged


def hybrid_retrieve(question):
    vector_results = wide_vector.invoke(question)
    keyword_results = bm25_retrieve(question)
    return rrf_merge([vector_results, keyword_results], top_n=FINAL_K)


# The retriever the pipeline uses. Step 10 measured hybrid against vector with 1000-character chunks:
# both scored 23/23, so we keep the simpler one.
RETRIEVE = vector_retrieve


# ---- Step 6: answer with source and page citations ----

model = init_chat_model("claude-haiku-5-5", model_provider="anthropic")


class Citation(BaseModel):
    source: str = Field(description="The file name, exactly as written after 'Source:' in the context")
    page: int = Field(description="The page number, exactly as written after 'Page:' in the context")


class GroundedAnswer(BaseModel):
    answer: str = Field(description="The answer to the question")
    sources: List[Citation] = Field(description="The sources used to answer the question")


structured_model = model.with_structured_output(GroundedAnswer)


def build_context(relevant_docs):
    """Label every chunk with its file, page and version, so the model can cite them."""
    context = ""
    for doc in relevant_docs:
        meta = doc.metadata
        context += f"Source: {meta['source']}, Page: {meta['page']}, Version: {meta['version']} (effective {meta['effective_date']})\n"
        context += doc.page_content + "\n\n"
    return context


# Step 8: the exact words for "not in the documents"
NOT_FOUND = "I can't find that in the documents."


def build_prompt(question, relevant_docs):
    """The course's prompt, plus one sentence for when the context doesn't hold the answer."""
    return (f"Here's what user is asking about {question}, answer it ONLY based on the following context and include citations. "
            f"If the context does not contain the answer, say \"{NOT_FOUND}\" and cite nothing. \n {build_context(relevant_docs)}")


def generate(question, relevant_docs):
    prompt = build_prompt(question, relevant_docs)
    return structured_model.invoke([HumanMessage(content=prompt)])


# ---- Step 7: follow-up questions ----

def rewrite_question(user_question, history):
    """Turn a follow-up into a standalone question. Same prompt as the RAG course."""
    if not history:
        return user_question
    prompt = f"Given history of conversation: {history} \n Rewrite as a standalone question: {user_question}"
    # .text, not the course's .content: Claude may think first, and then .content is a list of blocks
    return model.invoke([HumanMessage(content=prompt)]).text


def run_rag(user_question, history):
    """Rewrite, retrieve, generate, then turn the model's citations into the interface's format."""
    standalone_question = rewrite_question(user_question, history)
    relevant_docs = RETRIEVE(standalone_question)
    response = generate(standalone_question, relevant_docs)

    citations = []
    for citation in response.sources:
        entry = {"source": citation.source, "page": citation.page}
        if entry not in citations:   # no repeats
            citations.append(entry)

    # "Not in the documents" means no citations, whatever the model listed
    if NOT_FOUND in response.answer:
        citations = []
    return {"answer": response.answer, "citations": citations, "standalone_question": standalone_question}


histories = {}   # thread_id -> this conversation's turns, kept in memory


def ask(question, thread_id):
    """The fixed interface: one question in, an answer and its citations out."""
    if thread_id not in histories:
        histories[thread_id] = []
    history = histories[thread_id]

    result = run_rag(question, history)

    # Save both sides of the turn, so the next follow-up can be rewritten (the course's version never saved them)
    history.append("User: " + question)
    history.append("Assistant: " + result["answer"])

    return {"answer": result["answer"], "citations": result["citations"]}
