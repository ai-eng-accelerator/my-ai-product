"""Load the company PDFs with their metadata."""
import csv

from langchain_core.documents import Document
from pypdf import PdfReader

DOCS_FOLDER = "data/docs"
MANIFEST = "data/manifest.csv"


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


if __name__ == "__main__":
    pages = load_pages()
    print("Pages loaded:", len(pages))
    print("First page:", pages[0].metadata["source"], "version", pages[0].metadata["version"], pages[0].metadata["status"])
