# Wyszukiwarka z autorytetem (BM25 + PageRank)

Stan: **etapy 1–4 z 5** (próg 4.5). Plan i wyniki: [PLAN.md](PLAN.md).

## Uruchomienie

```
pip install -r requirements.txt
python app.py
```

Otwórz http://127.0.0.1:5000

Eksperymenty z linii poleceń:

```
python -m search.evaluation   # ablacja -> results/ablacja.csv
python -m search.spam         # test spamu -> results/spam.csv
```

## Struktura

- `data/corpus.json`: 20 dokumentów z linkami
- `data/queries.json`: 15 zapytań testowych z oceną relewancji
- `search/text.py`: tokenizacja i stop-słowa
- `search/bm25.py`: indeks odwrócony i BM25
- `search/pagerank.py`: macierz przejść i PageRank z teleportacją (d, wektor v)
- `search/engine.py`: ranking `BM25^α · PR^(1−α)`
- `search/evaluation.py`: ablacja (P@5, MRR, nDCG@10)
- `search/spam.py`: test farmy linków
- `app.py`, `templates/`: interfejs Flask (szukaj, PageRank, ablacja, test spamu)

## Demo

Zapytanie **python**: dokument „Portal Programisty” ma bardzo krótką treść (7. miejsce według samego BM25),
ale linkuje do niego 17 stron, więc w rankingu końcowym jest na **1. miejscu**.
Przesuń suwak α na 1 (sam BM25), a portal spadnie na 7. miejsce.
