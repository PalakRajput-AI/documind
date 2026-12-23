import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

import numpy as np

from hybrid_search import bm25_search, hybrid_search, join_rankings
from rag_pipeline import chunk_with_pages
from run_eval import is_correct
from vector_store import create_vector_store

CHUNKS = [
    "Refunds are accepted within 10 days.",
    "The error code is CVE-2024-5184.",
    "The hostel gate closes at 9 PM.",
]


def test_bm25_finds_exact_code():
    assert bm25_search("What is CVE-2024-5184?", CHUNKS)[0] == 1


def test_bm25_returns_nothing_without_matching_words():
    assert bm25_search("swimming pool", CHUNKS) == []


def test_chunk_found_by_both_searches_comes_first():
    assert join_rankings([[0, 2], [1, 2]])[0] == 2


def test_hybrid_search_returns_top_k():
    index = create_vector_store(np.eye(3, dtype="float32"), CHUNKS)
    results = hybrid_search("hostel gate", np.array([0, 0, 1]), index, CHUNKS, top_k=2)
    assert len(results) == 2
    assert results[0] == {"chunk": CHUNKS[2], "rank": 1}


def test_chunks_keep_their_page_number():
    text = "\n--- Page 1 ---\nFirst page.\n--- Page 2 ---\nSecond page."
    assert chunk_with_pages(text) == ["[Page 1] First page.", "[Page 2] Second page."]


def test_answer_check_is_strict_about_numbers():
    assert is_correct("The fine is 5 rupees (Page 2).", "5")
    assert not is_correct("The fine is 50 rupees.", "5")
    assert not is_correct("You can borrow 7 books (Page 3).", "3")
    assert is_correct("The limit is $5,000 per day.", "5000")



def test_answer_check_ignores_hyphens():
    assert is_correct("Use rate\u2011limiting and quotas.", "rate limit")
    assert is_correct("The code is CVE-2024-5184.", "CVE-2024-5184")
