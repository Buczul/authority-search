# Wyszukiwarka z autorytetem — plan projektu

**Temat:** BM25 + PageRank — ranking łączy treść dokumentu i graf linków (jak w Google).
**Technologie:** Python, Flask, numpy.
**Demo na obronę:** dokument ze słabą treścią, który rankinguje wysoko dzięki linkom.

Projekt jest podzielony na 5 etapów, każdy odpowiada jednemu progowi oceny.

| Etap | Ocena | Zakres | Status |
|------|-------|--------|--------|
| 1 | 3.0 | BM25 + graf linków, ranking = BM25 × PageRank, prosty interfejs Flask | ✅ zrobione |
| 2 | 3.5 | Ablacja na 15 zapytaniach: sam BM25 / sam PageRank / oba razem | ✅ zrobione |
| 3 | 4.0 | Test odporności na spamowe linki (farma linków) | ✅ zrobione |
| 4 | 4.5 | Teleportacja w PageRank (współczynnik tłumienia *d*) + suwak wagi sygnałów | ✅ zrobione |
| 5 | 5.0 | Raport końcowy + wizualizacja grafu linków | ⏳ do zrobienia |

---

## Etap 1 (3.0) — rdzeń wyszukiwarki ✅

- [x] Korpus 20 dokumentów z linkami między sobą (`data/corpus.json`)
- [x] Tokenizacja: małe litery, podział na słowa, usunięcie polskich stop-słów
- [x] Indeks odwrócony + **BM25** (k1 = 1.5, b = 0.75): `search/bm25.py`
- [x] Graf linków jako macierz przejść + **PageRank** metodą potęgową (numpy): `search/pagerank.py`
- [x] Ranking końcowy: `score = BM25 × PageRank`: `search/engine.py`
- [x] Aplikacja Flask: wyszukiwanie, tabela wyników z oboma sygnałami, podgląd dokumentu i jego linków
- [x] Dokument demonstracyjny „Portal Programisty” (słaba treść, 17 linków przychodzących).
  Dla zapytania „python” jest 7. według BM25, a 1. w rankingu końcowym.

## Etap 2 (3.5) — ablacja ✅

- [x] 15 zapytań testowych z ręcznie oznaczonymi dokumentami relewantnymi (`data/queries.json`)
- [x] Trzy warianty: sam BM25 (α = 1), sam PageRank wśród pasujących (α = 0), BM25 × PageRank (α = 0.5)
- [x] Metryki: P@5, MRR, nDCG@10 (`search/evaluation.py`)
- [x] Strona `/ablacja` + `python -m search.evaluation` → `results/ablacja.csv`

Wyniki (d = 0.85): nDCG@10 wynosi 0.984 dla BM25, 0.826 dla PR i 0.945 dla iloczynu. Na małym korpusie
treść wystarcza. PageRank pomaga, gdy pasuje kilka dokumentów (np. „pagerank graf linków”), a szkodzi,
gdy wynosi słabą stronę z dużą liczbą linków (np. „historia python”).

## Etap 3 (4.0) — odporność na spam linkowy ✅

- [x] Strona spamowa + 1 link z bloga + farma N stron (pierścień, linki zwrotne): `search/spam.py`
- [x] Pomiar PR i pozycji spamu dla N = 0, 5, 10, 25, 50, 100
- [x] Porównanie: bez teleportacji / teleportacja d = 0.85 / TrustRank (skoki tylko do zaufanych stron)
- [x] Strona `/spam` + `python -m search.spam` → `results/spam.csv`

Wnioski:
- Bez teleportacji farma jest pułapką i zabiera ~100% PR już przy N = 5.
- Z teleportacją spam awansuje na 1. miejsce od N = 10.
- TrustRank trzyma spam na 9. miejscu niezależnie od N.

## Etap 4 (4.5) — teleportacja + suwak ✅

- [x] PageRank: `r = d·M·r + (1 − d)·v`, domyślnie d = 0.85, opcjonalny wektor teleportacji v
- [x] Ranking ważony: `score = BM25^α · PR^(1−α)` (α = 0.5 daje ten sam ranking co iloczyn z etapu 1)
- [x] Suwaki α i d w interfejsie, wyniki odświeżane na żywo (fetch fragmentu tabeli)
- [x] Strona `/pagerank` z wyborem d i informacją o zbieżności

## Etap 5 (5.0) — raport + wizualizacja ⏳

- [ ] Interaktywna wizualizacja grafu (rozmiar węzła = PageRank)
- [ ] Raport: opis metod, wyniki ablacji, test spamu, wnioski

Znane ograniczenia: brak stemmingu („python” i „pythona” to różne słowa), mały korpus (20 dokumentów).
