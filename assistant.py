"""Ask-My-Docs for Kettlecrest's support team, behind the fixed interface ask(question, thread_id).

Every stage keeps ask()'s name, its two inputs and the two keys it returns.
"""
from typing import List

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field

from ingest import load_and_index

load_dotenv()   # ANTHROPIC_API_KEY from .env

# ---- The index: built once, when this file is imported ----
docs, vector_store = load_and_index()

FINAL_K = 3   # how many chunks the model gets, as in the RAG course
retriever = vector_store.as_retriever(search_kwargs={"k": FINAL_K})


def vector_retrieve(question):
    """Retrieval: the course's vector search."""
    return retriever.invoke(question)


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


def build_prompt(question, relevant_docs):
    """The course's prompt: answer ONLY from the context, with citations."""
    return f"Here's what user is asking about {question}, answer it ONLY based on the following context and include citations: \n {build_context(relevant_docs)}"


def generate(question, relevant_docs):
    prompt = build_prompt(question, relevant_docs)
    return structured_model.invoke([HumanMessage(content=prompt)])


def run_rag(question):
    """Retrieve, then generate, then turn the model's citations into the interface's format."""
    relevant_docs = vector_retrieve(question)
    response = generate(question, relevant_docs)

    citations = []
    for citation in response.sources:
        entry = {"source": citation.source, "page": citation.page}
        if entry not in citations:   # no repeats
            citations.append(entry)
    return {"answer": response.answer, "citations": citations}


def ask(question, thread_id):
    """The fixed interface: one question in, an answer and its citations out. (No memory yet: step 7.)"""
    result = run_rag(question)
    return {"answer": result["answer"], "citations": result["citations"]}
