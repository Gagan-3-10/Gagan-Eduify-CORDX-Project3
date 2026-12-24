"""Semantic retrieval over the knowledge base."""
import re
from dataclasses import dataclass
from typing import List

from .embeddings import build_embedder
from .knowledge_base import KnowledgeBase


@dataclass
class Hit:
    entry: dict
    score: float


def _doc_text(e: dict) -> str:
    # Titles, questions and keywords are the strongest signals, so they are repeated.
    head = " . ".join([e["title"]] + e["questions"] + e["keywords"])
    return f"{head} . {head} . {e['topic']} . {e['answer'][:400]}"


class Retriever:
    def __init__(self, kb: KnowledgeBase, backend: str = "tfidf"):
        self.kb = kb
        self.embedder = build_embedder(backend)
        self.embedder.fit([_doc_text(e) for e in kb.entries])

    @property
    def backend_name(self) -> str:
        return self.embedder.name

    def search(self, query: str, k: int = 4) -> List[Hit]:
        if not query.strip() or not self.kb.entries:
            return []
        scores = self.embedder.similarity(query)
        q = query.lower()
        for i, e in enumerate(self.kb.entries):
            boost = 0.0
            for phrase in e["keywords"]:
                p = phrase.lower()
                if len(p) >= 2 and re.search(r"(?<!\w)" + re.escape(p) + r"(?!\w)", q):
                    boost = max(boost, 0.22)
            for question in e["questions"]:
                if question.lower().rstrip("?") in q:
                    boost = max(boost, 0.30)
            scores[i] = min(1.0, scores[i] + boost)
        order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
        return [Hit(self.kb.entries[i], float(scores[i])) for i in order]
