"""Silnik wyszukiwarki: łączy BM25 (treść) i PageRank (linki)."""
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .bm25 import BM25
from .pagerank import pagerank, transition_matrix


@dataclass
class Result:
    doc: dict
    bm25: float
    pagerank: float
    score: float
    bm25_rank: int  # pozycja, gdyby liczyć sam BM25 (dla porównania)


class SearchEngine:
    def __init__(self, corpus_path: Path):
        self.docs: list[dict] = json.loads(Path(corpus_path).read_text(encoding="utf-8"))
        self.ids = [d["id"] for d in self.docs]
        self.by_id = {d["id"]: d for d in self.docs}

        self.bm25 = BM25([d["title"] + " " + d["text"] for d in self.docs])

        links = {d["id"]: d.get("links", []) for d in self.docs}
        self.M = transition_matrix(self.ids, links)
        self.pr, self.pr_iterations = pagerank(self.M)

        self.inlinks: dict[str, list[str]] = {i: [] for i in self.ids}
        for d in self.docs:
            for t in d.get("links", []):
                if t in self.inlinks:
                    self.inlinks[t].append(d["id"])

    def search(self, query: str, top_k: int = 10) -> list[Result]:
        bm = self.bm25.scores(query)
        # Ranking końcowy = iloczyn obu sygnałów.
        final = bm * self.pr

        matching = np.flatnonzero(bm > 0)
        bm_order = matching[np.argsort(-bm[matching], kind="stable")]
        bm_rank = {int(i): r + 1 for r, i in enumerate(bm_order)}

        order = matching[np.argsort(-final[matching], kind="stable")][:top_k]
        return [
            Result(self.docs[i], float(bm[i]), float(self.pr[i]), float(final[i]), bm_rank[int(i)])
            for i in order
        ]

    def pagerank_table(self) -> list[tuple[dict, float, int]]:
        order = np.argsort(-self.pr)
        return [(self.docs[i], float(self.pr[i]), len(self.inlinks[self.ids[i]])) for i in order]
