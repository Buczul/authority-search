# Wyszukiwarka z autorytetem (BM25 + PageRank)

Stan: **etap 1 z 5** (próg 3.0). Plan wszystkich etapów: [PLAN.md](PLAN.md).

## Uruchomienie

```
pip install -r requirements.txt
python app.py
```

Otwórz http://127.0.0.1:5000

## Struktura

- `data/corpus.json` — 20 dokumentów z linkami
- `search/text.py` — tokenizacja, stop-słowa
- `search/bm25.py` — indeks odwrócony + BM25
- `search/pagerank.py` — macierz przejść + PageRank (metoda potęgowa, numpy)
- `search/engine.py` — ranking końcowy `BM25 × PageRank`
- `app.py`, `templates/` — interfejs Flask

## Demo

Zapytanie **python**: dokument „Portal Programisty” ma bardzo krótką treść (7. miejsce według samego BM25),
ale linkuje do niego 17 stron, więc ma najwyższy PageRank i w rankingu końcowym jest na **2. miejscu**.
