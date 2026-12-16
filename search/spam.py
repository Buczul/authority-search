"""Etap 3 — test odporności na spamowe linki (farma linków).

Scenariusz:
* do korpusu dodajemy stronę spamową „Super oferta” (słaba treść ze słowem „python”),
* spamer zdobywa 1 link z legalnej strony (komentarz na blogu d14),
* tworzy farmę N fałszywych stron: każda linkuje do strony spamowej i do następnej
  strony farmy (pierścień), a strona spamowa linkuje z powrotem do całej farmy.

Mierzymy PageRank strony spamowej i jej pozycję dla zapytania „python”
przy rosnącym N, dla trzech wariantów PageRank.

Uruchomienie:  python -m search.spam  (zapisuje results/spam.csv)
"""
import copy
import csv
import json
from pathlib import Path

from .engine import DEFAULT_ALPHA, SearchEngine
from .pagerank import DEFAULT_DAMPING

BASE = Path(__file__).resolve().parent.parent

SPAM_ID = "spam"
QUERY = "python"
FARM_SIZES = [0, 5, 10, 25, 50, 100]

# nazwa -> (d, czy TrustRank)
VARIANTS = {
    "Bez teleportacji (d = 1)": (1.0, False),
    f"Teleportacja (d = {DEFAULT_DAMPING})": (DEFAULT_DAMPING, False),
    f"TrustRank (d = {DEFAULT_DAMPING}, skoki tylko do zaufanych)": (DEFAULT_DAMPING, True),
}


def build_spammed_corpus(base_docs: list[dict], n_farm: int) -> list[dict]:
    docs = copy.deepcopy(base_docs)
    farm_ids = [f"farm{i:03d}" for i in range(n_farm)]
    for d in docs:
        if d["id"] == "d14":  # spamowy komentarz na blogu z linkiem
            d["links"].append(SPAM_ID)
    docs.append({
        "id": SPAM_ID,
        "title": "Super oferta!!!",
        "text": "Najtańszy kurs python. Kliknij tutaj!",
        "links": farm_ids,
        "spam": True,
    })
    for i, fid in enumerate(farm_ids):
        links = [SPAM_ID]
        if n_farm > 1:
            links.append(farm_ids[(i + 1) % n_farm])
        docs.append({"id": fid, "title": f"Strona farmy {i}", "text": "lorem ipsum", "links": links,
                     "spam": True})
    return docs


def run_spam_test(base_docs: list[dict], farm_sizes=FARM_SIZES, query: str = QUERY) -> list[dict]:
    trusted = {d["id"] for d in base_docs}
    rows = []
    for n in farm_sizes:
        engine = SearchEngine(build_spammed_corpus(base_docs, n), trusted=trusted)
        idx = engine.ids.index(SPAM_ID)
        for name, (d, trust) in VARIANTS.items():
            pr, iters, converged = engine.pagerank_info(d, trust)
            ranking = engine.rank_ids(query, alpha=DEFAULT_ALPHA, d=d, trust=trust)
            ranking_pr = engine.rank_ids(query, alpha=0.0, d=d, trust=trust)
            rows.append({
                "farm": n,
                "variant": name,
                "spam_pr": float(pr[idx]),
                "spam_rank": ranking.index(SPAM_ID) + 1,
                "spam_rank_pr_only": ranking_pr.index(SPAM_ID) + 1,
                "farm_share": float(sum(pr[engine.ids.index(i)] for i in engine.ids
                                        if engine.by_id[i].get("spam"))),
                "iterations": iters,
                "converged": converged,
            })
    return rows


def save_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter=";")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    docs = json.loads((BASE / "data" / "corpus.json").read_text(encoding="utf-8"))
    rows = run_spam_test(docs)
    save_csv(rows, BASE / "results" / "spam.csv")
    print(f"Zapytanie: '{QUERY}'  (pozycja strony spamowej, ranking BM25 × PR)")
    for r in rows:
        print(f"N={r['farm']:>3}  {r['variant']:<52} PR={r['spam_pr']:.4f}  "
              f"udział spamu={r['farm_share']:.2%}  poz.={r['spam_rank']}"
              f"{'' if r['converged'] else '  (brak zbieżności!)'}")
    print("Zapisano results/spam.csv")
