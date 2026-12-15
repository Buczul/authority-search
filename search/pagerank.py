"""PageRank — autorytet dokumentu na podstawie grafu linków.

Etap 1: wersja podstawowa BEZ teleportacji.
"""
import numpy as np


def transition_matrix(ids: list[str], links: dict[str, list[str]]) -> np.ndarray:
    """Macierz przejść M (kolumnowo stochastyczna): M[j, i] = P(i -> j).

    Dokument bez linków wychodzących rozdziela wagę równo na wszystkie dokumenty.
    """
    n = len(ids)
    pos = {doc_id: k for k, doc_id in enumerate(ids)}
    M = np.zeros((n, n))
    for doc_id, outs in links.items():
        i = pos[doc_id]
        targets = {pos[t] for t in outs if t in pos and t != doc_id}
        if targets:
            for j in targets:
                M[j, i] = 1.0 / len(targets)
        else:
            M[:, i] = 1.0 / n
    return M


def pagerank(M: np.ndarray, tol: float = 1e-10, max_iter: int = 1000) -> tuple[np.ndarray, int]:
    """Metoda potęgowa: r <- M r, aż do zbieżności. Zwraca (r, liczba_iteracji)."""
    n = M.shape[0]
    r = np.full(n, 1.0 / n)
    for it in range(1, max_iter + 1):
        r_new = M @ r
        if np.abs(r_new - r).sum() < tol:
            return r_new, it
        r = r_new
    return r, max_iter
