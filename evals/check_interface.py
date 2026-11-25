"""Check that ask() follows the fixed interface. It checks the shape of the answers, not whether they're right.

Run it from the root of your project:
    uv run python evals/check_interface.py
"""
import os
import sys
import time
import uuid

# Import ask() from assistant.py in the folder you run this from
sys.path.insert(0, os.getcwd())
from assistant import ask

DOCS_FOLDER = "data/docs"

# One conversation (a question, then a follow-up), the same follow-up in a new conversation, and one off-topic question
THREAD_A = "check-" + uuid.uuid4().hex[:8]
THREAD_B = "check-" + uuid.uuid4().hex[:8]
CALLS = [
    (THREAD_A, "How many days do I have to return an item?"),
    (THREAD_A, "What about opened items?"),
    (THREAD_B, "What about opened items?"),
    (THREAD_B, "Who won the 1998 football World Cup?"),
]


def check_citation(citation, doc_names):
    """Problems with one citation (an empty list means it's fine)."""
    problems = []
    if type(citation) is not dict:
        return ["each citation must be a dict, got " + type(citation).__name__]
    if citation.get("source") not in doc_names:
        problems.append("source " + repr(citation.get("source")) + " is not a file name in " + DOCS_FOLDER)
    page = citation.get("page")
    if type(page) is not int or page < 1:
        problems.append("page must be a whole number from 1, got " + repr(page))
    return problems


def check_response(response, doc_names):
    """Problems with one response from ask() (an empty list means it's fine)."""
    if type(response) is not dict:
        return ["ask() must return a dict, got " + type(response).__name__]
    problems = []
    if type(response.get("answer")) is not str:
        problems.append("'answer' must be a string")
    if type(response.get("citations")) is not list:
        problems.append("'citations' must be a list (use [] when the answer isn't in the documents)")
        return problems
    for citation in response["citations"]:
        problems.extend(check_citation(citation, doc_names))
    return problems


doc_names = os.listdir(DOCS_FOLDER)
print("Documents found:", len(doc_names))

all_problems = 0
for thread_id, question in CALLS:
    start = time.perf_counter()
    response = ask(question, thread_id)
    seconds = time.perf_counter() - start

    print("\n[" + thread_id + "]", question)
    print("  answer:   ", str(response.get("answer"))[:200])
    print("  citations:", response.get("citations"))
    print(f"  time:      {seconds:.1f} s")
    for problem in check_response(response, doc_names):
        print("  PROBLEM:", problem)
        all_problems += 1

# The off-topic question should come back with no citations (a warning, not a failure: it's a quality check)
if response.get("citations"):
    print("\nWARNING: the off-topic question got citations; expected [] for 'not in the documents'.")

if all_problems == 0:
    print("\nInterface OK")
else:
    print(f"\n{all_problems} problem(s): fix them before running the evals")
