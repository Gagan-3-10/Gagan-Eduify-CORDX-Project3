"""Text embedding backends. The default needs no third-party packages.

* TfidfEmbedder   - pure Python TF-IDF (words + character n-grams). Fast, no downloads.
* SbertEmbedder   - neural sentence embeddings, used only if sentence-transformers is installed.
* HybridEmbedder  - blends both for the best semantic matching.

Every embedder exposes: fit(docs) and similarity(query) -> list of scores in [0, 1].
"""
import logging
import math
import re
from collections import Counter
from typing import Dict, List

log = logging.getLogger("cordx.embeddings")

STOP_WORDS = frozenset([
    "what", "are", "the", "a", "an", "of", "to", "in", "how", "do", "does", "me", "my",
    "can", "you", "please", "tell", "about", "give", "show", "write", "explain",
])
TOKEN = re.compile(r"[a-z_][a-z0-9_]*|\d+(?:\.\d+)?|==|!=|\*\*|//|:=")


def word_features(text: str) -> List[str]:
    tokens = [t for t in TOKEN.findall(text.lower()) if t not in STOP_WORDS]
    return tokens + [f"{a} {b}" for a, b in zip(tokens, tokens[1:])]


def char_features(text: str) -> List[str]:
    grams = []
    for word in text.lower().split():
        w = f" {word} "
        for n in (3, 4, 5):
            if len(w) < n:
                continue
            grams += [w[i:i + n] for i in range(len(w) - n + 1)]
    return grams


class _TfidfSpace:
    """Sublinear TF-IDF with L2 normalisation (same weighting scheme scikit-learn uses)."""

    def __init__(self, featurize):
        self.featurize = featurize
        self.idf: Dict[str, float] = {}
        self.docs: List[Dict[str, float]] = []

    def _vector(self, features: List[str], use_idf_only_known=True) -> Dict[str, float]:
        counts = Counter(features)
        vec = {t: (1 + math.log(c)) * self.idf[t] for t, c in counts.items() if t in self.idf}
        norm = math.sqrt(sum(v * v for v in vec.values()))
        return {t: v / norm for t, v in vec.items()} if norm else {}

    def fit(self, texts: List[str]):
        feats = [self.featurize(t) for t in texts]
        df = Counter(t for f in feats for t in set(f))
        n = len(texts)
        self.idf = {t: math.log((1 + n) / (1 + d)) + 1 for t, d in df.items()}
        self.docs = [self._vector(f) for f in feats]

    def similarity(self, query: str) -> List[float]:
        q = self._vector(self.featurize(query))
        return [sum(w * d.get(t, 0.0) for t, w in q.items()) for d in self.docs]


class TfidfEmbedder:
    name = "tfidf"

    def __init__(self):
        self.word = _TfidfSpace(word_features)
        self.char = _TfidfSpace(char_features)

    def fit(self, docs: List[str]):
        self.word.fit(docs)
        self.char.fit(docs)

    def similarity(self, query: str) -> List[float]:
        w, c = self.word.similarity(query), self.char.similarity(query)
        return [0.65 * a + 0.35 * b for a, b in zip(w, c)]


class SbertEmbedder:
    name = "sbert"

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer  # optional dependency

        self.model = SentenceTransformer(model_name)
        self.matrix = None

    def fit(self, docs: List[str]):
        self.matrix = self.model.encode(docs, normalize_embeddings=True, show_progress_bar=False)

    def similarity(self, query: str) -> List[float]:
        q = self.model.encode([query], normalize_embeddings=True, show_progress_bar=False)[0]
        return [max(0.0, float(s)) for s in (self.matrix @ q)]


class HybridEmbedder:
    name = "hybrid(tfidf+sbert)"

    def __init__(self, sbert: SbertEmbedder):
        self.tfidf = TfidfEmbedder()
        self.sbert = sbert

    def fit(self, docs: List[str]):
        self.tfidf.fit(docs)
        self.sbert.fit(docs)

    def similarity(self, query: str) -> List[float]:
        return [0.5 * a + 0.5 * b for a, b in zip(self.tfidf.similarity(query), self.sbert.similarity(query))]


def build_embedder(backend: str = "tfidf"):
    if backend in ("auto", "sbert"):
        try:
            return HybridEmbedder(SbertEmbedder())
        except Exception as exc:  # not installed, or model could not be downloaded
            log.warning("Neural embeddings unavailable (%s). Using TF-IDF.", exc)
    return TfidfEmbedder()
