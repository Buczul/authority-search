"""PageRank — autorytet dokumentu na podstawie grafu linków.

r = d · M r + (1 − d) · v

* d — czynnik tłumienia: z prawdopodobieństwem d losowy surfer idzie po linku,
  z prawdopodobieństwem 1 − d teleportuje się (losowy skok).
* v — rozkład teleportacji. Domyślnie jednostajny (klasyczny PageRank);
  podanie v skupionego na zaufanych stronach daje wariant TrustRank.
* d = 1 oznacza wersję bez teleportacji (etap 1).
"""
import numpy as np

DEFAULT_DAMPING = 0.85


def transition_matrix(ids: list[str], links: dict[str, list[str]]) -> np.ndarray:
    """Macierz przejść M (kolumnowo stochastyczna): M[j, i] = P(i -> j).

    Dokument bez linków wychodzących rozdziela wagę równo na wszystkie dokumenty.
    """
    n = len(ids)
    pos = {doc_id: k for k, doc_id in enumerate(ids)}
    M = np.zeros((n, n))
    for doc_id in ids:
        i = pos[doc_id]
        targets = {pos[t] for t in links.get(doc_id, []) if t in pos and t != doc_id}
        if targets:
            for j in targets:
                M[j, i] = 1.0 / len(targets)
        else:
            M[:, i] = 1.0 / n
    return M


def pagerank(
    M: np.ndarray,
    d: float = DEFAULT_DAMPING,
    teleport: np.ndarray | None = None,
    tol: float = 1e-10,
    max_iter: int = 1000,
) -> tuple[np.ndarray, int, bool]:
    """Metoda potęgowa. Zwraca (r, liczba_iteracji, czy_zbieżne)."""
    n = M.shape[0]
    v = np.full(n, 1.0 / n) if teleport is None else teleport / teleport.sum()
    r = np.full(n, 1.0 / n)
    for it in range(1, max_iter + 1):
        r_new = d * (M @ r) + (1.0 - d) * v
        if np.abs(r_new - r).sum() < tol:
            return r_new, it, True
        r = r_new
    return r, max_iter, False
