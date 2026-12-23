"""Run from the project root:  python run_eval.py"""
import csv
import sys
import time
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "core"))

from rag_pipeline import initialize_pipeline, process_document, ask_question

NO_ANSWER = "know based on the provided document"

# (question, word that a correct answer must contain)
TESTS = [
    ("When was the institute founded?", "2012"),
    ("Who is the director?", "Meera"),
    ("What time do classes start?", "9:30"),
    ("What time do classes end?", "4:00"),
    ("On which day is the institute closed?", "Sunday"),
    ("What is the minimum attendance?", "75"),
    ("On which floor is the library?", "second"),
    ("How many books can a student borrow?", "3"),
    ("What is the late fine per day?", "5"),
    ("How long is the AI Engineering course?", "6"),
    ("What is the AI Engineering course fee?", "45000"),
    ("What is the Data Analytics course fee?", "30000"),
    ("How many installments are allowed for fees?", "3"),
    ("What discount does the merit scholarship give?", "20"),
    ("What marks are needed for the scholarship?", "85"),
    ("What is the refund window?", "10"),
    ("How many students are in each batch?", "40"),
    ("How many rooms does the hostel have?", "120"),
    ("What is the monthly hostel fee?", "6000"),
    ("When does the hostel gate close?", "9"),
    ("When does placement training start?", "fourth"),
    ("Who is the placement officer?", "Arjun"),
    ("On which day are mock interviews held?", "Friday"),
    ("Within how many days is the certificate issued?", "30"),
    ("Which room is the helpdesk in?", "105"),
    # Not in the document: the app should say it doesn't know
    ("What is the director's salary?", NO_ANSWER),
    ("Is there a swimming pool?", NO_ANSWER),
    ("What is the Web Development course fee?", NO_ANSWER),
    ("Which companies visited for placements?", NO_ANSWER),
    ("What is the institute's phone number?", NO_ANSWER),
]


def clean(text):
    text = unicodedata.normalize("NFKC", text).replace("\u2019", "'")
    return text.replace(",", "").lower().replace("three", "3")


def main():
    model = initialize_pipeline()
    store = process_document("sample_handbook.pdf", model)
    rows, passed = [], 0

    for question, expected in TESTS:
        result = ask_question(question, model, store, mode="generative")
        answer = result["answer"] if result else "No result"
        ok = clean(expected) in clean(answer)
        passed += ok
        rows.append([question, expected, answer, "PASS" if ok else "FAIL"])
        time.sleep(5)  # go slowly to stay within the free API limit

    with open("eval_results.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["question", "expected", "answer", "result"])
        writer.writerows(rows)

    print(f"\nScore: {passed}/{len(TESTS)}. Details are in eval_results.csv")


if __name__ == "__main__":
    main()