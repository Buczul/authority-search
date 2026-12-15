"""BM25 — ocena dopasowania treści dokumentu do zapytania."""
import math
from collections import Counter

import numpy as np

from .text import tokenize


class BM25:
    def __init__(self, documents: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.doc_tokens = [tokenize(d) for d in documents]
        self.N = len(documents)
        self.doc_len = np.array([len(t) for t in self.doc_tokens], dtype=float)
        self.avgdl = float(self.doc_len.mean())

        # Indeks odwrócony: słowo -> {nr_dokumentu: liczba wystąpień}
        self.index: dict[str, dict[int, int]] = {}
        for i, tokens in enumerate(self.doc_tokens):
            for term, tf in Counter(tokens).items():
                self.index.setdefault(term, {})[i] = tf

    def idf(self, term: str) -> float:
        """IDF w wariancie Robertsona-Spärck Jones z +1 (zawsze dodatni)."""
        n = len(self.index.get(term, {}))
        return math.log((self.N - n + 0.5) / (n + 0.5) + 1.0)

    def scores(self, query: str) -> np.ndarray:
        """Zwraca wektor ocen BM25 dla wszystkich dokumentów."""
        result = np.zeros(self.N)
        for term in tokenize(query):
            postings = self.index.get(term)
            if not postings:
                continue
            idf = self.idf(term)
            for i, tf in postings.items():
                norm = 1 - self.b + self.b * self.doc_len[i] / self.avgdl
                result[i] += idf * tf * (self.k1 + 1) / (tf + self.k1 * norm)
        return result
