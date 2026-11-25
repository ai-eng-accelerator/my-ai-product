"""Compare text the forgiving way: the same helpers as the RAG course's eval cells."""
import re


def normalize(text):
    """Make text easy to compare: lowercase, no punctuation, single spaces."""
    text = text.lower()
    text = re.sub(r"-\s*\n\s*", "", text)    # join words a PDF split across lines: "Author- \nity" -> "authority"
    text = text.replace("-", " ")
    text = re.sub(r"[^a-z0-9 ]", " ", text)  # anything that isn't a letter, digit or space becomes a space
    text = re.sub(r"\s+", " ", text)         # many spaces or line breaks become one space
    return text.strip()


def contains(text, phrase):
    return normalize(phrase) in normalize(text)


def evidence_found(evidence, chunks):
    """Which evidence phrases appear in at least one chunk?"""
    found = []
    for phrase in evidence:
        for chunk in chunks:
            if contains(chunk.page_content, phrase):
                found.append(phrase)
                break   # found it, no need to check the other chunks
    return found
