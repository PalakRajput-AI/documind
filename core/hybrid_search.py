# HYBRID SEARCH
# Vector search finds text with a similar MEANING.
# BM25 finds text with the same WORDS (names, codes, numbers).
# This file runs both and joins the two rankings.

import math
import re
from collections import Counter

from vector_store import search_similar_chunks

STOPWORDS = set(
    "a an and are as at be by can do does for from has have how in is it its "
    "of on or that the their these this to was were what when where which "
    "who why will with".split()
)

# Results taken from each search before joining them
CANDIDATES = 20

# Standard value for Reciprocal Rank Fusion
RRF_K = 60


def get_words(text):
    """Lowercase words without very common ones."""
    return [
        word for word in re.findall(r"[a-z0-9]+", text.lower())
        if word not in STOPWORDS
    ]


def bm25_search(question, chunks, top_k=CANDIDATES):
    """
    Keyword search. A chunk scores high when it contains the question's
    words, and rare words count more than common ones.
    Returns chunk positions, best first.
    """
    documents = [Counter(get_words(chunk)) for chunk in chunks]
    lengths = [sum(d.values()) for d in documents]
    average = sum(lengths) / len(lengths) if lengths else 0
    if not average:
        return []

    chunks_with_word = Counter(word for d in documents for word in d)
    scores = []

    for position, document in enumerate(documents):
        score = 0.0
        for word in set(get_words(question)):
            count = document[word]
            if count:
                found_in = chunks_with_word[word]
                rarity = math.log(
                    1 + (len(chunks) - found_in + 0.5) / (found_in + 0.5)
                )
                length = 0.25 + 0.75 * lengths[position] / average
                score += rarity * count * 2.5 / (count + 1.5 * length)
        if score > 0:
            scores.append((score, position))

    scores.sort(key=lambda item: (-item[0], item[1]))
    return [position for _, position in scores[:top_k]]


def vector_search(query_embedding, index, top_k=CANDIDATES):
    """Meaning search with FAISS. Returns chunk positions, best first."""
    positions = range(index.ntotal)
    results = search_similar_chunks(query_embedding, index, positions, top_k)
    return [result["chunk"] for result in results]


def join_rankings(rankings):
    """
    Reciprocal Rank Fusion: every list gives 1 / (60 + rank) points to a
    chunk. Chunks that rank well in both lists come out on top.
    """
    points = Counter()
    for ranking in rankings:
        for rank, position in enumerate(ranking, start=1):
            points[position] += 1 / (RRF_K + rank)
    return sorted(points, key=lambda position: (-points[position], position))


def hybrid_search(question, query_embedding, index, chunks, top_k=6):
    """Runs both searches and returns the best chunks."""
    order = join_rankings([
        vector_search(query_embedding, index),
        bm25_search(question, chunks),
    ])
    return [
        {"chunk": chunks[position], "rank": rank}
        for rank, position in enumerate(order[:top_k], start=1)
    ]
