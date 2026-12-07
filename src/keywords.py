"""Plain keyword search (BM25) over the rule cards, to catch exact words the meaning search misses."""
import re

from rank_bm25 import BM25Okapi

STOP = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does", "for", "from", "has", "have",
    "how", "in", "is", "it", "its", "much", "many", "of", "on", "or", "that", "the", "their", "there",
    "this", "to", "was", "what", "when", "which", "who", "will", "with", "now", "new",
}


def tokens(text):
    # keeps numbers and units like "350" and "kw"; hyphens split, so "ERS-K" becomes "ers"
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if w not in STOP and (len(w) > 1 or w.isdigit())]


def build(cards):
    return BM25Okapi([tokens(c["context"] + " " + c["text"]) for c in cards])


def top_rules(index, cards, query, k=20):
    """Best-scoring cards for the query, one per rule, as (card, score)."""
    scores = index.get_scores(tokens(query))
    results, seen = [], set()
    for i in scores.argsort()[::-1]:
        if scores[i] <= 0:
            break
        if cards[i]["rule"] in seen:
            continue
        seen.add(cards[i]["rule"])
        results.append((cards[i], float(scores[i])))
        if len(results) == k:
            break
    return results