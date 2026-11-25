"""The fixed interface for Ask-My-Docs.

Every stage keeps this function's name, its two inputs and the two keys it returns.
In Stage 1 you replace the body with your RAG pipeline.
"""
import re
from typing import List
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field
from rank_bm25 import BM25Okapi
from ingest import load_and_index

load_dotenv() # loads the API key from .env file

docs, vector_store = load_and_index()

FINAL_K = 3
retriever = vector_store.as_retriever(search_kwargs={"k": FINAL_K})

def vector_retrieve(question):
    """Use the vector store to retrieve the top k most relevant chunks for a given question."""
    return retriever.invoke(question)


# Introducing Hybrid Retrieval
# 1. Getting 10 candidates from each retrever (i.e  vector and bm25) and then we were using RRF to conmbine and get top 3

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
RETRIEVE = hybrid_retrieve



model = init_chat_model(model="claude-haiku-5-5", model_provider="anthropic")

class Citation(BaseModel):
    source: str = Field(description="The filename of the document")
    page: int = Field(description="The page number of the document")

class GroundedAnswer(BaseModel):
    answer: str = Field (description="The answer to the question, grounded in the documents")
    sources: List[Citation] = Field(description="List of sources used to generate the answer")

structured_model = model.with_structured_output(GroundedAnswer)

def build_context(relevant_docs):
    """ Label every chunk with its file, page, version etc, for model citation """
    context = ""
    for doc in relevant_docs:
        context += f"""
        - Filename: {doc.metadata['file']}
        - Page: {doc.metadata['page']}
        - Content: {doc.page_content}
        """
    return context

NOT_FOUND = "I can't find that in the documents"

def build_prompt(question, relevant_docs):
    """ The prompt: Answer ONLY from the context with citations """
    return (f"Here's what user is asking about {question}, answer it ONLY based on the following context and include citations. "
            f"If the context does not contain the answer, say \"{NOT_FOUND}\" and cite nothing. \n {build_context(relevant_docs)}")

def generate(question, relevant_docs):
    prompt = build_prompt(question, relevant_docs)
    return structured_model.invoke([HumanMessage(content=prompt)])


def rewrite_question(question, history):
    """ Re-write the question to create a stand-alone question using history"""
    if not history:
        return question
    prompt = f"Given history of conversation: {history}\n Reswrite as a standalone question: {question}"
    return model.invoke([HumanMessage(content=prompt)]).text

def run_rag(question, history):
    """ Run the RAG pipeline """
    standalone_question  = rewrite_question(question, history)
    relevant_docs = RETRIEVE(standalone_question)
    response = generate(standalone_question, relevant_docs)

    citations = []
    for src in response.sources:
        citations.append({"source": src.source, "page": src.page})


    if NOT_FOUND in response.answer:
        citations = []
    return {"answer":response.answer, "citations":citations}

histories = {} # based on the thread_id as the key

def ask(question, thread_id):
    """One question in, an answer and its citations out.

    question:  what the user typed
    thread_id: which conversation this belongs to; the same id means a follow-up
    returns:   {"answer": str,
                "citations": [{"source": "<file name in data/docs>", "page": <int, counted from 1>}]}
               citations is [] when the answer isn't in the documents
    """
    # Placeholder until your pipeline is in: always says it can't find the answer
    if thread_id not in histories:
        histories[thread_id] = []
    history = histories[thread_id]
    
    result = run_rag(question, history)

    history.append ("User: "+ question)
    history.append("Assistant: "+ result["answer"])
    #return {"answer": "I can't find that in the documents.", "citations": []}
    return {"answer": result["answer"], "citations": result["citations"]}
