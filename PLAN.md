# Wyszukiwarka z autorytetem — plan projektu

**Temat:** BM25 + PageRank — ranking łączy treść dokumentu i graf linków (jak w Google).
**Technologie:** Python, Flask, numpy.
**Demo na obronę:** dokument ze słabą treścią, który rankinguje wysoko dzięki linkom.

Projekt jest podzielony na 5 etapów, każdy odpowiada jednemu progowi oceny.

| Etap | Ocena | Zakres | Status |
|------|-------|--------|--------|
| 1 | 3.0 | BM25 + graf linków, ranking = BM25 × PageRank, prosty interfejs Flask | zrobione |
| 2 | 3.5 | Ablacja na 15 zapytaniach: sam BM25 / sam PageRank / oba razem |  |
| 3 | 4.0 | Test odporności na spamowe linki (farma linków) |  |
| 4 | 4.5 | Teleportacja w PageRank (współczynnik tłumienia *d*) + suwak wagi sygnałów |  |
| 5 | 5.0 | Raport końcowy + wizualizacja grafu linków |  |

---

## Etap 1 (3.0) — rdzeń wyszukiwarki ✅

- [x] Korpus 20 dokumentów z linkami między sobą (`data/corpus.json`)
- [x] Tokenizacja: małe litery, podział na słowa, usunięcie polskich stop-słów
- [x] Indeks odwrócony + **BM25** (k1 = 1.5, b = 0.75) — `search/bm25.py`
- [x] Graf linków jako macierz przejść + **PageRank** metodą potęgową (numpy) — `search/pagerank.py`
- [x] Ranking końcowy: `score = BM25 × PageRank` — `search/engine.py`
- [x] Aplikacja Flask: wyszukiwanie, tabela wyników z oboma sygnałami, podgląd dokumentu i jego linków
- [x] Dokument demonstracyjny „Portal Programisty” (słaba treść, dużo linków przychodzących)

Ograniczenia znane na tym etapie (rozwiązywane w kolejnych):
- PageRank **bez teleportacji** — działa tylko dlatego, że graf korpusu nie ma „pułapek”; dokumenty bez linków wychodzących rozdzielają swoją wagę równo. → etap 4
- Brak stemmingu/lematyzacji — „python” i „pythona” to różne słowa.
- Iloczyn sygnałów ma stałe wagi (brak suwaka). → etap 4

## Etap 2 (3.5) — ablacja

- [ ] Zestaw 15 zapytań testowych + ręcznie oznaczone dokumenty relewantne
- [ ] Trzy warianty rankingu: sam BM25, sam PageRank (wśród dokumentów pasujących), BM25 × PageRank
- [ ] Metryki: P@5, MRR, nDCG@10
- [ ] Tabela porównawcza (strona w aplikacji + CSV)

## Etap 3 (4.0) — odporność na spam linkowy

- [ ] Generator farmy linków (N fałszywych stron linkujących do celu)
- [ ] Pomiar zmiany pozycji spamowanego dokumentu przy rosnącym N
- [ ] Porównanie: PageRank bez i z teleportacją

## Etap 4 (4.5) — teleportacja + suwak

- [ ] PageRank z czynnikiem tłumienia *d* (domyślnie 0.85), losowe skoki
- [ ] Ranking ważony: `score = BM25^α × PR^(1−α)` (lub kombinacja liniowa znormalizowanych sygnałów)
- [ ] Suwak α oraz *d* w interfejsie, wyniki odświeżane na żywo

## Etap 5 (5.0) — raport + wizualizacja

- [ ] Interaktywna wizualizacja grafu (rozmiar węzła = PageRank)
- [ ] Raport: opis metod, wyniki ablacji, test spamu, wnioski
