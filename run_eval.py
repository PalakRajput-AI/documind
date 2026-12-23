"""Are the final answers correct?  Run:  python run_eval.py

Needs GROQ_API_KEY in .env. Takes about 15-20 minutes on the free plan.
To check saved answers again without calling Groq:  python run_eval.py --recheck
The check only looks for expected words, so read eval_results.csv yourself
before you report a score.
"""
import csv
import re
import sys
import time
import unicodedata
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "core"))

from rag_pipeline import initialize_pipeline, process_document, ask_question
from eval_questions import NOT_IN_DOCUMENT, PDF, QUESTIONS

NO_ANSWER = "know based on the provided document"
API_ERROR = "Generative mode is currently unavailable"
WAIT_SECONDS = 15  # go slowly to stay within the free API limit


def clean(text):
    """Lowercase, plain hyphens, no thousands commas."""
    text = unicodedata.normalize("NFKC", text).lower()
    text = re.sub(r"[\u2010-\u2015]", "-", text)
    text = re.sub(r"(?<=\d),(?=\d)", "", text)
    return re.sub(r"\s+", " ", text)


def is_correct(answer, expected):
    """True if the answer contains one of the expected texts ("a|b")."""
    answer = clean(answer)
    # "(Page 5)" must not count as the answer "5"
    answer = re.sub(r"\bpages?\s*\d+(\s*(,|-|and|&)\s*(pages?\s*)?\d+)*", " ", answer)

    # "rate-limiting" and "rate limiting" are the same
    answer = answer.replace("-", " ")

    for option in expected.split("|"):
        pattern = r"(?<!\w)" + re.escape(clean(option).replace("-", " "))
        if option[-1].isdigit():
            pattern += r"(?!\d)"  # "5" must not match "50"
        if re.search(pattern, answer):
            return True
    return False


def recheck():
    """Marks the saved answers again. The answers do not change."""
    with open(ROOT / "eval_results.csv", newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    failed = [
        row for row in rows
        if row["answer"].startswith(API_ERROR)
        or not is_correct(row["answer"], row["expected"])
    ]
    print(f"\nPassed: {len(rows) - len(failed)}/{len(rows)}")
    for row in failed:
        print(f"\nFAIL: {row['question']}\n{row['answer']}")


def main():
    model = initialize_pipeline()
    store = process_document(str(ROOT / PDF), model)
    tests = [(question, answer) for question, _, answer in QUESTIONS]
    tests += [(question, NO_ANSWER) for question in NOT_IN_DOCUMENT]
    rows = []

    for question, expected in tests:
        result = ask_question(question, model, store, mode="generative")
        answer = result["answer"] if result else "No result"

        if answer.startswith(API_ERROR):
            status = "API ERROR"  # not the app's answer, so not a FAIL
        else:
            status = "PASS" if is_correct(answer, expected) else "FAIL"

        rows.append([question, expected, answer, status])
        print(status)
        time.sleep(WAIT_SECONDS)

    with open(ROOT / "eval_results.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["question", "expected", "answer", "result"])
        writer.writerows(rows)

    statuses = [row[3] for row in rows]
    print(f"\nPassed: {statuses.count('PASS')}/{len(rows)}")
    print(f"Failed: {statuses.count('FAIL')}, API errors: {statuses.count('API ERROR')}")
    print("Now read eval_results.csv and check the answers yourself.")


if __name__ == "__main__":
    recheck() if "--recheck" in sys.argv else main()