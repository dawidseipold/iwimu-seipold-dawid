"""Porównanie drzewa z regułami eksperta (Z4). Uruchom: python ml/porownanie.py  (po trening.py)

Dla wybranych przypadków zestawia decyzję silnika (reguły) i drzewa, a na końcu liczy zgodność
drzewa z silnikiem na pełnej siatce domeny (liniatura co 1, grubość co 0.01). Zbioru testowego
z ml/podzial.json nie używa: drzewo uczy się na treningu, a siatka to nowe wejścia oceniane silnikiem.
"""
import sys
from itertools import product
from pathlib import Path

import pandas as pd

KATALOG = Path(__file__).resolve().parent
sys.path.insert(0, str(KATALOG.parent / "se"))
sys.path.insert(0, str(KATALOG))
from silnik import wczytaj_baze, wnioskuj_w_przod  # noqa: E402
import trening  # noqa: E402  (uczy model na treningu i zapisuje drzewo)

baza = wczytaj_baze(KATALOG.parent / "wiedza" / "moja_dziedzina.json")
X = trening.SYMB + trening.LICZB


def porownaj(przypadki):
    df = pd.DataFrame(przypadki)
    df["silnik"] = [wnioskuj_w_przod(baza, p)[0].get(baza["cel"]) for p in przypadki]
    df["drzewo"] = trening.model.predict(df[X])
    return df


PRZYKLADY = [
    {"rodzaj_zlecenia": "proof", "liniatura": 150, "podloze": "folia", "grubosc_plyty": 1.7, "rodzaj_plyty": "rewers"},
    {"rodzaj_zlecenia": "flexcel", "liniatura": 133, "podloze": "papier", "grubosc_plyty": 1.14, "rodzaj_plyty": "awers"},
    {"rodzaj_zlecenia": "flexcel", "liniatura": 134, "podloze": "papier", "grubosc_plyty": 1.14, "rodzaj_plyty": "awers"},
    {"rodzaj_zlecenia": "flexcel", "liniatura": 133, "podloze": "papier", "grubosc_plyty": 1.25, "rodzaj_plyty": "awers"},
    {"rodzaj_zlecenia": "flexcel", "liniatura": 150, "podloze": "folia", "grubosc_plyty": 1.50, "rodzaj_plyty": "rewers"},
]
print("\nWybrane przypadki:")
print(porownaj(PRZYKLADY).to_string(index=False))

siatka = [dict(zip(X, w)) for w in product(
    ["proof", "flexcel"], ["papier", "folia"], ["awers", "rewers"],
    range(100, 201), [round(1 + i / 100, 2) for i in range(101)])]
wynik = porownaj(siatka)
zle = wynik[wynik["silnik"] != wynik["drzewo"]]
print(f"\nZgodność drzewa z silnikiem na całej siatce domeny: {1 - len(zle) / len(wynik):.4f} "
      f"({len(zle)} z {len(wynik)} wejść niezgodnych)")
print("Niezgodności według decyzji silnika / drzewa:")
print(zle.groupby(["silnik", "drzewo"]).size().sort_values(ascending=False).head(8).to_string())

obszar = wynik[(wynik["rodzaj_zlecenia"] == "flexcel") & wynik["liniatura"].isin([133, 150, 175])]
print(f"\nZgodność w obszarze paletek (flexcel, liniatura 133/150/175, każda grubość 1.00–2.00): "
      f"{(obszar['silnik'] == obszar['drzewo']).mean():.3f} ({len(obszar)} wejść)")
