# Obsługa zleceń DTP – system ekspertowy (Z2–Z4)

Dawid Seipold, gr. 3

System na podstawie zlecenia mówi, jaką paletkę wziąć do naświetlania płyty Flexcel i jaki tag jej dać, albo że zlecenie idzie do grafików. Reguły są przepisane z drzewa z Z1 do `wiedza/moja_dziedzina.json`.

## Uruchomienie

```
python se/sprawdz_format.py wiedza/moja_dziedzina.json
python se/test_silnik.py
python se/test_moja_dziedzina.py
python se/silnik.py
python se/weryfikacja.py wiedza/moja_dziedzina.json
python -m streamlit run app.py
python ml/generator.py
python ml/podzial.py
python ml/trening.py
python ml/porownanie.py
```

`kawa.json` zostaje w repo, bo korzysta z niego `test_silnik.py`, a `kawa_z_bledami.json` służy do sprawdzenia weryfikatora (ma wykryć 10 problemów).

## Baza

- P1–P4 – ustalają `tag` z grubości i rodzaju płyty (wniosek pośredni); od Z4 grubość ma tolerancję: 1.10–1.19 zamiast 1.14 i 1.65–1.75 zamiast 1.7
- R1 – proof idzie do grafików
- R2–R25 – liniatura + podłoże + tag dają paletkę
- R26 – reguła zapasowa: flexcel z liniaturą 100–200, dla której nie ma paletki, też idzie do grafików

## Konsultacja wstecz

```
Jaki jest rodzaj zlecenia? (proof/flexcel) flexcel
Podaj liniaturę (133, 150 lub 175): 150
Jakie jest podłoże? (papier/folia) folia
Podaj grubość płyty (1.14 lub 1.7): 1.7
Jaki jest rodzaj płyty? (awers/rewers) rewers
Polecam: PALETKA 150 FOLIA [TAG 1_7_REWERS]
Reguły: P4 -> R17
```

Pytania idą w tej samej kolejności co w drzewie: najpierw rodzaj zlecenia, potem liniatura i podłoże, a na końcu płyta, bo jest potrzebna dopiero do tagu. Przy proof pada tylko jedno pytanie, a przy liniaturze spoza listy (np. 160) dwa. Reszta nie ma wtedy znaczenia.

## Konflikty

Wygrywa pierwsza pasująca reguła. R26 stoi na końcu, bo jest najogólniejsza. Np. dla 150/folia/1.7/rewers pasuje i R17, i R26, ale R17 jest wyżej, więc dostajemy paletkę. Gdyby R26 była na początku, każde zlecenie flexcel szłoby do grafików.

## Wyjaśnienia (Z3)

- **jak?** – po konsultacji `wyjasnij_jak` wypisuje reguły ze śladu po kolei, każdą z metaforą. W aplikacji to panel „Jak do tego doszedłem?”.
- **dlaczego?** – w konsoli zamiast odpowiedzi wpisujesz `?`, a system pokazuje regułę, którą właśnie sprawdza (parametr `powod` z wnioskowania wstecz). Np. przy liniaturze 150 pytanie o podłoże pada z powodu R10, bo R2–R9 (liniatura 133) już odpadły.
- **co to?** – `coto` bierze opis z ostatniej reguły śladu, która go ma (P1–P4 nie mają `coto`, więc opis pochodzi z reguły z decyzją).

## Weryfikacja bazy

| Plik | Błędy | Uwagi |
|---|---|---|
| kawa_z_bledami.json | 6 | 4 |
| kawa.json | 0 | 0 |
| moja_dziedzina.json | 0 | 0 |

W mojej bazie weryfikator nie zgłasza żadnych błędów ani uwag, więc nie ma czego uzasadniać. Są za to rzeczy, których weryfikator nie widzi:

- **R26 nakłada się na R2–R25.** Warunek `liniatura >= 100 ORAZ liniatura <= 200` obejmuje też 133, 150 i 175. Weryfikator porównuje warunki jako zbiory krotek, więc `liniatura == 150` i `liniatura >= 100` to dla niego różne warunki i nie widzi tu ani pochłaniania, ani sprzeczności. Tak ma być: R26 to reguła zapasowa i działa tylko dzięki temu, że stoi na końcu (test T7).
- **Luki w kombinacjach.** Grubość inna niż 1.14 i 1.7 (np. 1.5) nie daje tagu, a liniatura spoza 100–200 nie daje decyzji (testy T5, T6, T8). Weryfikator nie sprawdza pokrycia wszystkich kombinacji wejść.
- **Liczby porównywane przez `==`.** Liniatura i grubość są typu liczba, więc weryfikator nie sprawdza, czy 133 albo 1.14 to sensowne wartości. W aplikacji suwak grubości jest zaokrąglany do 0.01, żeby `== 1.14` w ogóle mogło zadziałać.
- **Trafność wiedzy** to walidacja, nie weryfikacja: 0 uwag nie znaczy, że paletki są dobrze przypisane.

## Aplikacja

`python -m streamlit run app.py` – formularz budowany z `moja_dziedzina.json` (liczby → suwak, wybór → przyciski), po „Doradź” wynik, opis „co to?” i panel „Jak do tego doszedłem?”, w panelu bocznym raport weryfikacji. Komunikat o braku decyzji jest w kodzie, ale z formularza się do niego nie dojdzie: suwak liniatury ma zakres 100–200, a w tym zakresie R26 zawsze łapie zlecenie flexcel.

## Uczenie drzewa (Z4)

### Zmiana w bazie

W Z2–Z3 tag wymagał dokładnie grubości 1.14 albo 1.7. Wtedy każda z 24 paletek wynikała z jednej jedynej kombinacji wejść, więc nie dało się zebrać ok. 10 niezależnych przypadków na decyzję, a przy podziale grupowanym każda paletka trafiałaby w całości do treningu albo do testu. P1–P4 dostały tolerancję grubości płyty (1.10–1.19 i 1.65–1.75). Każda paletka ma teraz 10–11 różnych wejść. Format, weryfikator (0 problemów) i testy (5/5, 9/9, nowy T9 sprawdza tolerancję) dalej przechodzą.

### Dane

- `ml/generator.py` – wejścia z domen w JSON, etykieta z silnika w przód (`label_source = rule_engine`), seed 42.
- Próbkowanie: (A) pełne wyliczenie obszaru paletek – flexcel × liniatura 133/150/175 × podłoże × grubość w tolerancjach co 0.01 × rodzaj płyty (252 przypadki), bo losowanie jednostajne prawie nie trafia w dokładną liniaturę i wąski zakres grubości; (B) 800 losowań jednostajnych z całej domeny.
- Wynik: 1052 wiersze, 1045 unikalnych wejść, 25 klas. `ml/luki.json` jest pusty: w zakresie 100–200 każde zlecenie flexcel łapie R26, a proof łapie R1.
- Słownik danych i metadane: `ml/metadane.json`. Do X trafia tylko 5 danych wejściowych; `tag` (wniosek pośredni), `sample_id`, `label_source` i `sampling` nie trafiają do X.
- Szum etykiet: brak.

### Podział

`ml/podzial.py`: StratifiedGroupKFold(5, shuffle, random_state=42), pierwszy fold jako test. Grupa = identyczna kombinacja wejść, warstwowanie po decyzji. Trening 842, test 210; każda klasa jest w obu częściach (paletki: 8–9 w treningu, 2–3 w teście). Identyfikatory testu są w `ml/podzial.json`; test nie jest otwierany do Z6.

### Drzewo

`ml/trening.py`: Pipeline z OneHotEncoder dla `rodzaj_zlecenia`, `podloze`, `rodzaj_plyty` (liczby bez zmian) i DecisionTreeClassifier(gini, max_depth=None, random_state=42), fit tylko na treningu. Głębokość 11, 35 liści, w korzeniu `rodzaj_zlecenia_flexcel <= 0.5`. Zgodność z etykietami silnika na treningu: 1.000. Wynik: `ml/drzewo.txt`, `ml/drzewo.png`.

Pełne drzewo, bo etykiety pochodzą z silnika i nie mają szumu; dobór głębokości to temat Z5.

### Porównanie drzewo – reguły (`ml/porownanie.py`)

1. **Zgodne: korzeń = R1.** `rodzaj_zlecenia_flexcel <= 0.5 → GRAFIKOM` to dokładnie R1 (proof → grafikom). Drzewo samo uznało tę cechę za najlepszy pierwszy podział, tak jak w drzewie z Z1.
2. **Zgodne: liniatura.** Progi 132.5 < liniatura ≤ 133.5 (i analogicznie 149.5–150.5, 174.5–175.5) odpowiadają warunkom `liniatura == 133/150/175` z R2–R25, a poza nimi drzewo daje GRAFIKOM jak R26. Dla liczb całkowitych to te same reguły.
3. **Niezgodne: granice tolerancji grubości.** Drzewo oddziela płyty 1.14 od 1.7 progiem ok. 1.42 (środek przerwy między 1.19 a 1.65), a nie granicami 1.10/1.19 i 1.65/1.75 z P1–P4. Np. flexcel/133/papier/1.25/awers: silnik → GRAFIKOM (brak tagu, R26), drzewo → PALETKA 133 PAPIER [BEZ TAGU]. Przyczyna: w treningu prawie nie ma przykładów z liniaturą 133/150/175 i grubością spoza tolerancji, więc drzewo nie ma czego się nauczyć o tych granicach.

Na całej siatce domeny (81 608 wejść) drzewo zgadza się z silnikiem w 98,96%, ale w obszarze paletek (flexcel, liniatura 133/150/175, każda grubość 1.00–2.00) tylko w 30%. Wysoki wynik ogólny bierze się z tego, że większość domeny to proof i R26.

### Ograniczenia

- Etykiety daje mój silnik, więc zgodność mierzy tylko, jak drzewo odtwarza reguły, a nie czy reguły są trafne (to walidacja z ekspertem).
- Klasy są mocno niezrównoważone: 797 × GRAFIKOM wobec 10–12 na każdą paletkę.
- Próbkowanie (A) wylicza tylko grubości w tolerancji, stąd błąd z porównania 3. Dodanie przypadków z liniaturą standardową i grubością tuż poza tolerancją powinno go usunąć.
- Tolerancja grubości jest moim założeniem dodanym w Z4, a nie wymogiem z Z1.
