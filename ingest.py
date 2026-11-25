"""Load the company PDFs with their metadata, clean them, then chunk and index them."""
import csv

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

DOCS_FOLDER = "data/docs"
MANIFEST = "data/manifest.csv"

# chunk_size counts CHARACTERS, not tokens: the splitter measures with len().
# Step 10: was 500 (the RAG course's size). The failures said "the text is cut off", so 1000: 20/23 -> 23/23.
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 100
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"   # the RAG course's free local model


# ---- Step 2: load the PDFs with their metadata ----

def read_manifest():
    """One row per file: title, version, effective date, owner, status, audience."""
    rows = []
    with open(MANIFEST) as f:
        for row in csv.DictReader(f):
            rows.append(row)
    return rows


def load_pages():
    """Every PDF in the manifest, one Document per page, with its manifest row attached."""
    pages = []
    for row in read_manifest():
        reader = PdfReader(DOCS_FOLDER + "/" + row["file"])
        for page_number, pdf_page in enumerate(reader.pages, start=1):   # count from 1, as printed
            metadata = dict(row)                 # a copy of every manifest column, one per page
            metadata["source"] = row["file"]     # just the file name, as citations show it
            metadata["page"] = page_number
            pages.append(Document(page_content=pdf_page.extract_text(), metadata=metadata))
    return pages


# ---- Step 3: dedupe and handle the two policy versions ----

def show_pages_with(pages, phrase):
    """Print every page that contains a phrase, with its file and version."""
    for page in pages:
        if phrase in page.page_content:
            print("  ", page.metadata["source"], "v" + page.metadata["version"], "page", page.metadata["page"])


def drop_duplicates(pages):
    """Keep only the first page with each exact text."""
    seen = set()
    unique = []
    for page in pages:
        if page.page_content in seen:
            print("  duplicate:", page.metadata["source"], "page", page.metadata["page"])
            continue
        seen.add(page.page_content)
        unique.append(page)
    return unique


def current_only(pages):
    """Drop pages from superseded versions: the manifest knows which is current, the text doesn't."""
    current = []
    for page in pages:
        if page.metadata["status"] == "superseded":
            print("  superseded:", page.metadata["source"], "page", page.metadata["page"])
            continue
        current.append(page)
    return current


# ---- Step 4: chunk and index ----

def chunk(pages):
    """Split pages into overlapping chunks; each chunk keeps its page's metadata."""
    splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
    return splitter.split_documents(pages)


def build_index(docs):
    """Embed every chunk and store it in Chroma (in memory, rebuilt on every start)."""
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    return Chroma.from_documents(documents=docs, embedding=embeddings, collection_name="kettlecrest")


def load_and_index():
    """Steps 2 to 4 in order. Returns the chunks and the vector store."""
    pages = load_pages()
    pages = drop_duplicates(pages)
    pages = current_only(pages)
    docs = chunk(pages)
    vector_store = build_index(docs)
    return docs, vector_store


if __name__ == "__main__":
    pages = load_pages()
    print("Pages loaded:", len(pages))
    print("First page:", pages[0].metadata["source"], "version", pages[0].metadata["version"], pages[0].metadata["status"])

    pages = drop_duplicates(pages)
    print("After removing duplicates:", len(pages))

    # Two versions of the returns policy are still here: the text differs, so exact dedupe can't see it
    print("Pages with a return window of 30 days:")
    show_pages_with(pages, "within 30 days of delivery")
    print("Pages with a return window of 45 days:")
    show_pages_with(pages, "within 45 days of delivery")

    pages = current_only(pages)
    print("After dropping superseded versions:", len(pages))

    docs = chunk(pages)
    print("Chunks:", len(docs))

    # Predict first: chunk_size=1000 means 1000 what?
    longest = 0
    for doc in docs:
        if len(doc.page_content) > longest:
            longest = len(doc.page_content)
    print("Longest chunk:", longest, "characters")

    vector_store = build_index(docs)
    closest = vector_store.similarity_search("How long is the return window?", k=1)[0]
    print("Closest chunk:", closest.metadata["source"], "page", closest.metadata["page"])
