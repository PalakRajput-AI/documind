"""Does the search find the right page?  Run:  python eval_retrieval.py

Compares keyword, vector and hybrid search. No API key needed.
Hit Rate@3 = share of questions where a correct page is in the top 3 chunks.
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "core"))

from embedder import get_query_embedding
from hybrid_search import bm25_search, join_rankings, vector_search
from rag_pipeline import initialize_pipeline, process_document
from eval_questions import PDF, QUESTIONS


def page_of(chunk):
    return int(re.match(r"\[Page (\d+)\]", chunk).group(1))


def first_hit(positions, chunks, pages):
    """Rank of the first chunk from a correct page, or 0 if not found."""
    for rank, position in enumerate(positions, start=1):
        if page_of(chunks[position]) in pages:
            return rank
    return 0


def main():
    model = initialize_pipeline()
    index, chunks = process_document(str(ROOT / PDF), model)
    ranks = {"Keyword (BM25)": [], "Vector (FAISS)": [], "Hybrid": []}

    for question, pages, _ in QUESTIONS:
        vector = vector_search(get_query_embedding(question, model), index)
        keyword = bm25_search(question, chunks)
        orders = [keyword, vector, join_rankings([vector, keyword])]
        for name, order in zip(ranks, orders):
            ranks[name].append(first_hit(order, chunks, pages))

    with open(ROOT / "retrieval_results.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["question", "correct pages", *ranks])
        for row, (question, pages, _) in enumerate(QUESTIONS):
            found = [r[row] or "not found" for r in ranks.values()]
            writer.writerow([question, " ".join(map(str, pages)), *found])

    print(f"\n{len(chunks)} chunks, {len(QUESTIONS)} questions\n")
    print(f"{'Search':<16}{'Hit@1':>8}{'Hit@3':>8}{'Hit@6':>8}")
    for name, found in ranks.items():
        hits = [sum(0 < r <= k for r in found) / len(found) for k in (1, 3, 6)]
        print(f"{name:<16}" + "".join(f"{h:>8.0%}" for h in hits))
    print("\nRank of the correct page for each question: retrieval_results.csv")


if __name__ == "__main__":
    main()
