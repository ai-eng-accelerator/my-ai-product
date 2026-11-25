"""Score your Ask-My-Docs through ask(question, thread_id), the same way the team's harness does.

Run from the root of your project (after step 9, when the bottom of this file is written):
    uv run python evals/run_evals.py            saves evals/results/baseline.csv
    uv run python evals/run_evals.py hybrid     saves evals/results/hybrid.csv and compares it with the baseline

A question passes when the judge finds the answer correct AND the citations are right:
at least one cited (file, page) holds the answer, or no citations at all when the answer isn't in the documents.
"""
import os
import sys
import uuid

import pandas as pd
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field

# Import from the project root you run this from
sys.path.insert(0, os.getcwd())
from assistant import ask
from evals.golden_set import GOLDEN_SET
from evals.my_questions import MY_QUESTIONS

load_dotenv()

# The judge: a model too, so its grades can vary a little from run to run
judge_model = init_chat_model("claude-haiku-5-5", model_provider="anthropic")


class Verdict(BaseModel):
    reasoning: str = Field(description="Brief reasoning, written before the verdict")
    passed: bool = Field(description="True only if the criteria are fully met")


judge = judge_model.with_structured_output(Verdict)

CORRECTNESS_PROMPT = """You are grading an answer from a question-answering system about Kettlecrest Kitchen Co.'s documents.

Question: {question}
Reference answer (written by an expert): {reference}
System's answer: {answer}

Grade CORRECTNESS. Pass only if the system's answer contains the key facts in the reference answer and does not contradict it.
Extra correct detail is fine. Wording does not matter.
The reference lists only what the question needs: never fail an answer for leaving out something the reference doesn't say.
If the reference says the answer is not in the documents, pass only if the system says it cannot find the answer
in the documents, and fail if it answers anyway.

Give brief reasoning first, then the verdict."""


def judge_correctness(question, reference, answer):
    prompt = CORRECTNESS_PROMPT.format(question=question, reference=reference, answer=answer)
    return judge.invoke([HumanMessage(content=prompt)])


def citations_ok(item, citations):
    """Not in the docs: right if nothing is cited. Otherwise: right if one citation is an expected (file, page)."""
    if not item["expected"]:
        return len(citations) == 0
    for citation in citations:
        for source, page in item["expected"]:
            if citation["source"] == source and citation["page"] == page:
                return True
    return False


def run_one(item):
    """Send the history first, on a fresh conversation, then the question we grade."""
    thread_id = "eval-" + uuid.uuid4().hex[:8]
    for earlier_question in item["history"]:
        ask(earlier_question, thread_id)
    return ask(item["question"], thread_id)


def run_eval(questions, label):
    rows = []
    for item in questions:
        response = run_one(item)
        correct = judge_correctness(item["question"], item["reference"], response["answer"])
        cites_ok = citations_ok(item, response["citations"])
        passed = correct.passed and cites_ok
        print(item["id"], "PASS" if passed else "FAIL")

        rows.append({
            "id": item["id"],
            "category": item["category"],
            "question": item["question"],
            "answer": response["answer"],
            "citations": response["citations"],
            "correct": correct.passed,
            "citations_ok": cites_ok,
            "passed": passed,
            "judge_reason": correct.reasoning,
        })

    results = pd.DataFrame(rows)
    os.makedirs("evals/results", exist_ok=True)
    results.to_csv(f"evals/results/{label}.csv", index=False)
    return results


def summarize(results, label):
    print("===", label, "===")
    print(f"SCORE: {results['passed'].sum()}/{len(results)}")
    print(f"  correct:      {results['correct'].sum()}/{len(results)}")
    print(f"  citations ok: {results['citations_ok'].sum()}/{len(results)}")
    print(results.groupby("category")["passed"].sum())   # passes per category

    # Read the failures, not just the number
    for _, row in results[results["passed"] == False].iterrows():
        print("---", row["id"], row["category"], row["question"])
        print("Answer:   ", row["answer"])
        print("Citations:", row["citations"])
        print("Judge:    ", row["judge_reason"])


def compare_runs(before, after):
    """Print the two scores and which questions flipped."""
    passed_before = {}
    for _, row in before.iterrows():
        passed_before[row["id"]] = row["passed"]

    fixed = []
    broke = []
    for _, row in after.iterrows():
        was_passing = passed_before[row["id"]]
        if row["passed"] and not was_passing:
            fixed.append(row["id"])
        if was_passing and not row["passed"]:
            broke.append(row["id"])

    print(f"Before: {before['passed'].sum()}/{len(before)}   After: {after['passed'].sum()}/{len(after)}")
    print("Fixed:", fixed)
    print("Broke:", broke)


# Step 9: you write the part below that runs everything.

if __name__ == "__main__":
    label = "baseline"
    if len(sys.argv) > 1:
        label = sys.argv[1]   # for example: hybrid

    questions = GOLDEN_SET + MY_QUESTIONS
    results = run_eval(questions, label)
    summarize(results, label)

    # Step 10: compare a new run with the baseline saved in step 9
    if label != "baseline":
        baseline = pd.read_csv("evals/results/baseline.csv")
        compare_runs(baseline, results)
