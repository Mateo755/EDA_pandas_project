# Lab 05 – Projekt blok1 (projekt podsumowujący Pandas i Matplotlib)

## Cel projektu
Celem projektu jest utrwalenie wiedzy z przetwarzania danych tabelarycznych (wczytywanie, agregacje, wieloindeks), pracy z biblioteką **Pandas** oraz wizualizacji w **Matplotlib**. W wielu zadaniach wystarczy użyć `pivot_table` i/lub `groupby`. Przydatne będą także: `cut`, `factorize`, `crosstab`.

---

## Dane i źródła
- **USA (SSA)**: imiona i liczność w latach **1880–2024** – pliki CSV (po jednym na rok).
- **Polska (2000–2024)**: baza z liczbą nadanych imion wg płci.

> W repozytorium rozwiązania trzymaj dane lokalnie w `./data`:
```
./data/
  ├── us_names/             # rozpakowane pliki CSV SSA (po roku)
  └── imiona_pl.db         # baza z danymi PL (nazwa = jak w źródle)
```

---

## Wymagania środowiskowe
- Python 3.10+
- Biblioteki: `pandas`, `matplotlib`, opcjonalnie `duckdb`.

> Rekomendacja:
```
pip install pandas matplotlib duckdb
```

---

## Struktura projektu (propozycja)
```
.
├── README.md
├── main.py  # punkt wejścia (uruchamia całą analizę)
└── data/
    ├── us_names/
    └── imiona_pl.db
```

---

## Jak uruchomić
1. Umieść dane w `./data` zgodnie z sekcją **Dane i źródła**.
2. Uruchom skrypt główny (pojedynczy plik `.py` jeśli wymaga tego oddanie):
   ```bash
   python main.py
   ```
3. Skrypty powinny zapisywać wykresy do `./artifacts` (np. `png`) i drukować kluczowe odpowiedzi w konsoli.

---

## Zadania

### 1. Wczytanie danych (USA)
Wczytaj wszystkie pliki SSA do **jednej** tabeli (Pandas **lub** DuckDB). Ujednolić kolumny (np. `year`, `name`, `sex`, `count`).

### 2. Liczba unikalnych imion (USA)
Podaj liczbę **unikalnych** imion w całym okresie.

### 3. Unikalne imiona z podziałem na płeć (USA)
Podaj liczbę unikalnych imion, rozróżniając **męskie** i **żeńskie**.

### 4. Popularność roczna imion (USA)
Dodaj kolumny `frequency_male` i `frequency_female` – popularność imienia w danym roku: liczba nadań / całkowita liczba urodzeń dla danej płci w tym roku.

### 5. Wykres urodzeń i stosunku płci (USA)
Zbuduj wykres z **dwoma** podwykresami (x = czas):
- górny: liczba urodzeń w roku,
- dolny: **stosunek** liczby urodzeń dziewczynek do chłopców w każdym roku.

Na wykresie zaznacz i opisz rok **najmniejszej** i **największej** różnicy (dotyczy podwykresu ze stosunkiem).

### 6. Ranking TOP‑1000 (USA)
Wyznacz **1000 najpopularniejszych** imion **osobno** dla każdej płci w całym okresie. Kryterium: średnia `frequency` z pkt 4 w całym horyzoncie czasu.

### 7. Dwa imiona na jednym wykresie (USA)
Na jednym wykresie pokaż zmiany dla:
- **drugiego** najpopularniejszego imienia **męskiego** (okres od 2000 r.),
- **pierwszego** najpopularniejszego imienia **żeńskiego** z rankingu TOP‑1000.

Lewa oś Y: liczba nadań w roku (dodaj adnotacje: ile nadań w latach **1934**, **1980**, **2024**).

Prawa oś Y: popularność (`frequency`) w roku.

### 8. Różnorodność imion a TOP‑1000 (USA)
Wykres (lata × płeć) z informacją, jaki **procent** nadań w roku stanowią imiona z rankingu **TOP‑1000**. Odpowiada on zmianie **różnorodności** imion. Zaznacz oraz wypisz rok największej różnicy między płciami.

> W skrypcie odpowiedz tekstem: *„Co zmieniło się na przestrzeni ostatnich 144 lat w różnorodności imion? Czy różnorodność zależy od płci?”*

### 9. Ostatnie litery imion męskich (USA)
Sprawdź hipotezę, czy rozkład **ostatnich liter** imion męskich istotnie się zmienił.
- Agreguj urodzenia wg **roku**, **płci** i **ostatniej litery**.
- Wydziel lata **1900**, **1975**, **2024**.
- Znormalizuj względem całkowitej liczby urodzeń w danym roku.
- Wykres słupkowy (grupowanie wg litery) dla mężczyzn – wskaż literę o największym wzroście/spadku między 1900 a 2024.
- Dla **3 liter** o największej zmianie pokaż **trend** w całym okresie.

### 10. Imiona „zmieniające płeć” (USA)
W rankingu TOP‑1000 znajdź imiona nadawane **obu płciom**. Oblicz:
- `w_m` = udział nadań męskich danego imienia w całkowitej liczbie tego imienia,
- `w_f` = analogiczny udział dla żeńskich (w źródle oznaczony jako `w_k`).

Wyznacz **dwa** imiona:
1) kiedyś prawie wyłącznie **męskie** (`w_m ≈ 1`), dziś **żeńskie** (`w_f ≈ 1`),
2) kiedyś prawie wyłącznie **żeńskie**, dziś **męskie**.

Zdefiniuj „największą zmianę” jako średnią z sumy `(w_m(X) + w_f(Y)) / 2` i analizuj **dwa przedziały**: do **1920** oraz od **2000**. Wypisz imiona i pokaż wykres trendu **konotacji** w czasie.

### 11. Imiona w Polsce (2000–2024)
Zaimplementuj analogiczne funkcje dla zbioru PL:
- Wczytaj z bazy `imiona_pl` tabelę (SQL → pojedyncza tabela: `name`, `year`, `count_f`, `count_m`). W bazie są dwie tabele – należy je zjoinować/zagregować do wspólnego formatu.
- Zbuduj ranking **TOP‑200** i porównaj wnioski z pkt 8 między USA a PL (lata **2000**, **2013**, **2024**). Histogram liczby nadanych imion → spróbuj odpowiedzieć, czy zmiana wynika tylko ze zwyczajów czy też innych czynników (zidentyfikuj je).
- Zbadaj preferencję **ostatnich liter** w Polsce (jak w USA). Wskaż **3 litery** o największej zmianie popularności (2000→2024) i pokaż ich trend.

---

## Uwagi dot. oddania
- Oddaj **pojedynczy plik** `.py` (rozwiązanie). Dane wczytuj **ścieżką względną** z podkatalogu `./data`.
- Przed oddaniem **uruchom** skrypt – rozwiązania z błędami nie będą analizowane.
- W komentarzach w kodzie oznaczaj, którego **zadania** dotyczy dana część.
- Prace będą poddane **analizie antyplagiatowej**.

---

## Kryteria oceny
- **Zgodność z wymaganiami** (60%)
  - pełna, poprawna implementacja pkt 1–11
- **Jakość i organizacja kodu** (20%)
  - refaktoryzacja i modularność, parametryzacja zamiast „magicznych” stałych
  - ponowne wykorzystanie funkcji, czytelność i dokumentacja
- **Wydajność i optymalizacja** (20%)
  - czas wykonania, operacje wektoryzowane, zaawansowane funkcje Pandas/Matplotlib/DuckDB

---

## Wskazówki techniczne
- Do łączenia plików SSA użyj `glob` + `pd.concat` lub **DuckDB** (`read_csv_auto` + `UNION ALL`).
- Klucze grupowań: np. `['year', 'sex']`, dla imion: `['year', 'sex', 'name']`.
- Popularność (`frequency`) licz dla płci poprzez dołączenie rocznych sum `count` po płci.
- Zadbaj o **wydajność**: typy kategorii dla `sex` i `name`, operacje wektoryzowane, unikanie pętli.
- Wykresy zapisuj do `./artifacts`, opisuj osie i legendy, adnotacje twórz przez `ax.annotate`.

---

## Licencja i autorzy
- Materiał oryginalny: autor **Piotr Kaczmarek**.
- README przygotowane na bazie opisu zadania do Laboratorium 05.
