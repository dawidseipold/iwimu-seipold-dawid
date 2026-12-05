# Obsługa zleceń DTP – system ekspertowy (Z2, Z3)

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
```

`kawa.json` zostaje w repo, bo korzysta z niego `test_silnik.py`, a `kawa_z_bledami.json` służy do sprawdzenia weryfikatora (ma wykryć 10 problemów).

## Baza

- P1–P4 – ustalają `tag` z grubości i rodzaju płyty (wniosek pośredni)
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
