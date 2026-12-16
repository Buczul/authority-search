"""Etap 2 — ablacja: sam BM25 vs sam PageRank vs oba razem, na 15 zapytaniach.

Uruchomienie z linii poleceń:  python -m search.evaluation  (zapisuje results/ablacja.csv)
"""
import csv
import json
import math
from pathlib import Path

from .engine import DEFAULT_ALPHA, SearchEngine
from .pagerank import DEFAULT_DAMPING

BASE = Path(__file__).resolve().parent.parent

# wariant -> waga α w score = BM25^α · PR^(1−α)
VARIANTS = {
    "Sam BM25": 1.0,
    "Sam PageRank": 0.0,
    "BM25 × PageRank": DEFAULT_ALPHA,
}
METRICS = ["P@5", "MRR", "nDCG@10"]


def precision_at(ranked: list[str], relevant: set[str], k: int = 5) -> float:
    return sum(1 for d in ranked[:k] if d in relevant) / k


def mrr(ranked: list[str], relevant: set[str]) -> float:
    for pos, d in enumerate(ranked, start=1):
        if d in relevant:
            return 1.0 / pos
    return 0.0


def ndcg_at(ranked: list[str], relevant: set[str], k: int = 10) -> float:
    dcg = sum(1.0 / math.log2(pos + 1) for pos, d in enumerate(ranked[:k], start=1) if d in relevant)
    idcg = sum(1.0 / math.log2(pos + 1) for pos in range(1, min(len(relevant), k) + 1))
    return dcg / idcg if idcg else 0.0


def load_queries(path: Path = BASE / "data" / "queries.json") -> list[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def run_ablation(engine: SearchEngine, queries: list[dict], d: float = DEFAULT_DAMPING) -> dict:
    """Zwraca {"per_query": [...], "mean": {wariant: {metryka: wartość}}}."""
    per_query = []
    sums = {v: {m: 0.0 for m in METRICS} for v in VARIANTS}
    for q in queries:
        rel = set(q["relevant"])
        row = {"query": q["query"], "relevant": q["relevant"], "variants": {}}
        for name, alpha in VARIANTS.items():
            ranked = engine.rank_ids(q["query"], alpha=alpha, d=d)
            scores = {
                "P@5": precision_at(ranked, rel),
                "MRR": mrr(ranked, rel),
                "nDCG@10": ndcg_at(ranked, rel),
            }
            row["variants"][name] = {"top": ranked[:5], **scores}
            for m in METRICS:
                sums[name][m] += scores[m]
        per_query.append(row)
    n = len(queries)
    mean = {v: {m: sums[v][m] / n for m in METRICS} for v in VARIANTS}
    return {"per_query": per_query, "mean": mean, "d": d}


def save_csv(result: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["zapytanie", "wariant", *METRICS])
        for row in result["per_query"]:
            for v, s in row["variants"].items():
                w.writerow([row["query"], v, *(f"{s[m]:.4f}" for m in METRICS)])
        for v, s in result["mean"].items():
            w.writerow(["ŚREDNIA", v, *(f"{s[m]:.4f}" for m in METRICS)])


if __name__ == "__main__":
    engine = SearchEngine.from_file(BASE / "data" / "corpus.json")
    res = run_ablation(engine, load_queries())
    save_csv(res, BASE / "results" / "ablacja.csv")
    print(f"Ablacja (d = {res['d']}), średnie z {len(res['per_query'])} zapytań:")
    print(f"{'wariant':<18}" + "".join(f"{m:>10}" for m in METRICS))
    for v, s in res["mean"].items():
        print(f"{v:<18}" + "".join(f"{s[m]:>10.3f}" for m in METRICS))
    print("Zapisano results/ablacja.csv")
