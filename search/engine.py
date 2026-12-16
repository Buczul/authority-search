"""Silnik wyszukiwarki: łączy BM25 (treść) i PageRank (linki).

Ranking ważony (etap 4):  score = BM25^α · PR^(1−α)
* α = 1   -> sam BM25
* α = 0   -> sam PageRank (wśród dokumentów pasujących do zapytania)
* α = 0.5 -> ten sam ranking co iloczyn BM25 × PR (etap 1), bo √(xy) jest monotoniczne
"""
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .bm25 import BM25
from .pagerank import DEFAULT_DAMPING, pagerank, transition_matrix

DEFAULT_ALPHA = 0.5


@dataclass
class Result:
    doc: dict
    bm25: float
    pagerank: float
    score: float
    bm25_rank: int  # pozycja, gdyby liczyć sam BM25 (dla porównania)


class SearchEngine:
    def __init__(self, docs: list[dict], trusted: set[str] | None = None):
        self.docs = docs
        self.ids = [d["id"] for d in docs]
        self.by_id = {d["id"]: d for d in docs}
        self.bm25 = BM25([d["title"] + " " + d["text"] for d in docs])

        self.links = {d["id"]: d.get("links", []) for d in docs}
        self.M = transition_matrix(self.ids, self.links)
        # Zbiór zaufanych stron dla wariantu TrustRank (None = teleportacja jednostajna).
        self.trusted = trusted
        self._pr_cache: dict[tuple[float, bool], tuple[np.ndarray, int, bool]] = {}

        self.inlinks: dict[str, list[str]] = {i: [] for i in self.ids}
        for d in docs:
            for t in d.get("links", []):
                if t in self.inlinks:
                    self.inlinks[t].append(d["id"])

    @classmethod
    def from_file(cls, path: Path) -> "SearchEngine":
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    # --- PageRank ---------------------------------------------------------
    def pagerank_info(self, d: float = DEFAULT_DAMPING, trust: bool = False):
        key = (round(d, 4), trust)
        if key not in self._pr_cache:
            v = None
            if trust and self.trusted:
                v = np.array([1.0 if i in self.trusted else 0.0 for i in self.ids])
            self._pr_cache[key] = pagerank(self.M, d=d, teleport=v)
        return self._pr_cache[key]

    def pagerank(self, d: float = DEFAULT_DAMPING, trust: bool = False) -> np.ndarray:
        return self.pagerank_info(d, trust)[0]

    # --- Wyszukiwanie -----------------------------------------------------
    def _ranked(self, query: str, alpha: float, d: float, trust: bool):
        bm = self.bm25.scores(query)
        pr = self.pagerank(d, trust)
        matching = np.flatnonzero(bm > 0)
        final = np.zeros_like(bm)
        final[matching] = bm[matching] ** alpha * pr[matching] ** (1.0 - alpha)
        # Remis rozstrzyga BM25, potem kolejność w korpusie.
        order = sorted(matching, key=lambda i: (-final[i], -bm[i], i))
        return bm, pr, final, order

    def rank_ids(self, query: str, alpha: float = DEFAULT_ALPHA,
                 d: float = DEFAULT_DAMPING, trust: bool = False) -> list[str]:
        return [self.ids[i] for i in self._ranked(query, alpha, d, trust)[3]]

    def search(self, query: str, alpha: float = DEFAULT_ALPHA, d: float = DEFAULT_DAMPING,
               top_k: int = 10, trust: bool = False) -> list[Result]:
        bm, pr, final, order = self._ranked(query, alpha, d, trust)
        bm_order = sorted(order, key=lambda i: (-bm[i], i))
        bm_rank = {int(i): r + 1 for r, i in enumerate(bm_order)}
        return [
            Result(self.docs[i], float(bm[i]), float(pr[i]), float(final[i]), bm_rank[int(i)])
            for i in order[:top_k]
        ]

    def pagerank_table(self, d: float = DEFAULT_DAMPING) -> list[tuple[dict, float, int]]:
        pr = self.pagerank(d)
        order = np.argsort(-pr, kind="stable")
        return [(self.docs[i], float(pr[i]), len(self.inlinks[self.ids[i]])) for i in order]
