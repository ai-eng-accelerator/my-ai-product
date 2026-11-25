# This file to load and ingest and clean the source PDFs
import os
import csv
from langchain_core.documents import Document
from pypdf import PdfReader
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

DOCS_FOLDER = "data/docs"
MANIFEST = "data/manifest.csv"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2" 

# load the PDFs and their metadata

# 1. Let's read the manifest.csv and find files
def read_manifest():
    """  Reading the manifest.csv and find files """
    rows = []
    with open(MANIFEST, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows

# 2. Load the PDFs
def load_pages():
    """ Every PDF in the manifest, one Doc per page, with its manifest row attached """
    pages = []
    for row in read_manifest():
        reader = PdfReader(os.path.join(DOCS_FOLDER, row["file"]))
        for page_num, pdf_page in enumerate(reader.pages, start=1):
            metadata = dict(row)
            metadata["source"]  = row["file"]
            metadata["page"] = page_num
            metadata["text"]  = pdf_page.extract_text() or ""
            pages.append(Document(metadata["text"], metadata=metadata))
    return pages


# 3. Let's drop the duplicate content
def drop_duplicates(pages):
    """ Remove pages with duplicate content"""
    seen = set() # a set cannot have duplicate content. The lookup in the set is O(1)
    unique = []
    for page in pages:
        if page.page_content in seen:
            print (" Duplicate content found in ", page.metadata["source"])
            continue
        seen.add(page.page_content)
        unique.append(page)
    return unique
        
# Lets write a function to find pages with phrase
def show_pages_with(pages, phrase):
    """ Find pages with phrase in the page content """
    for page in pages:
        if phrase in page.page_content:
            #print ("Superseded", page.metadata["source"])
            continue
        current_pages.append(page)
    return current_pages
    
# 4
def current_only(pages):
    """Drop pages from superseded versions: the manifest knows which is current, the text doesn't."""
    current = []
    for page in pages:
        if page.metadata["status"] == "superseded":
            print("  superseded:", page.metadata["source"], "page", page.metadata["page"])
            continue
        current.append(page)
    return current

# 5. Chunk the content
def chunk_pages(pages):
    """ Split pages into chunks for embedding and retrieval """
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    chunks = []
    for page in pages:
        chunks.extend(text_splitter.split_documents([page]))
    return chunks

# 6. Building indexes
def build_index(docs):
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    vector_store = Chroma.from_documents(docs, embeddings, collection_name="kettlecrest")
    return vector_store

# 7. Create a final function with all the above functionality
def load_and_index():
    """ All the steps for ingesting Kettlecrest Knowledge Base, done in a single function """
    pages = load_pages()
    pages = drop_duplicates(pages)
    pages = current_only(pages)
    docs = chunk_pages(pages)
    vector_store = build_index(docs)
    return docs, vector_store

if __name__ == "__main__":
    manifest = read_manifest()
    #print("Found these files in the manifest.csv: \n",manifest)
    #print ("In total", len(manifest), "PDF files were found.")

    pages = load_pages()
    #print(f"Loaded {len(pages)} pages from {len(manifest)} PDFs.")
    #print("Sample doc:", pages[0].metadata)

    pages = drop_duplicates(pages)
    #print(f"Unique pages: {len(pages)}")

     # Two versions of the returns policy are still here: the text differs, so exact dedupe can't see it
    #print("Pages with a return window of 30 days:")
    show_pages_with(pages, "within 30 days of delivery")
    #print("Pages with a return window of 45 days:")
    show_pages_with(pages, "within 45 days of delivery")

    pages = current_only(pages)
    #print(f"Current pages: {len(pages)}")

    docs = chunk_pages(pages)
    # print(f"Chunked pages: {len(docs)}")
    #print ("Sample chunk:", docs[0])

    vector_store = build_index(docs)
    #print(f"Vector store built with {len(docs)} chunks.")

    closest = vector_store.similarity_search("What is the return window for a damaged item?", k=1)
    #print("Closest chunks:", closest[0])






    
