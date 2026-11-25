"""Load the company PDFs with their metadata, then clean them."""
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
