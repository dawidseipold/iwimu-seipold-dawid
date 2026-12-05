"""Generator danych do uczenia drzewa (Z4). Uruchom z katalogu głównego: python ml/generator.py

Wejścia są losowane albo wyliczane z domen zadeklarowanych w wiedza/moja_dziedzina.json,
a etykietę (decyzję) ustala silnik wnioskujący w przód. Przypadki bez decyzji trafiają do ml/luki.json.

Próbkowanie ma dwie części:
  A. pełne wyliczenie „siatki standardowej”: flexcel × liniatura {133, 150, 175} × podłoże ×
     grubość w tolerancjach P1–P4 (1.10–1.19 i 1.65–1.75, co 0.01) × rodzaj płyty.
     Losowanie jednostajne prawie nigdy nie trafia w paletki (dokładna liniatura i wąski zakres
     grubości), więc ten obszar wyliczamy w całości: każda paletka dostaje 10–11 różnych wejść.
  B. N_LOSOWYCH przypadków losowanych jednostajnie z całej domeny (liniatura co 1, grubość co 0.01):
     głównie proof i zlecenia niestandardowe (R1, R26), czasem paletka.
"""
import csv
import json
import sys
from itertools import product
from pathlib import Path

import numpy as np

KATALOG = Path(__file__).resolve().parent
sys.path.insert(0, str(KATALOG.parent / "se"))
from silnik import wczytaj_baze, wnioskuj_w_przod  # noqa: E402

SEED = 42
N_LOSOWYCH = 800
KROK_GRUBOSCI = 0.01
STANDARDOWE_LINIATURY = [133, 150, 175]
TOLERANCJE_GRUBOSCI = [(1.10, 1.19), (1.65, 1.75)]

baza = wczytaj_baze(KATALOG.parent / "wiedza" / "moja_dziedzina.json")
A = baza["atrybuty"]
CEL = baza["cel"]
WEJSCIA = [n for n, opis in A.items() if opis["typ"] != "wniosek"]


def siatka(lo, hi, krok):
    return [round(lo + i * krok, 2) for i in range(round((hi - lo) / krok) + 1)]


def losuj(rng):
    x = {}
    for n in WEJSCIA:
        opis = A[n]
        if opis["typ"] == "liczba":
            lo, hi = opis["zakres"]
            if isinstance(lo, float) or isinstance(hi, float):
                x[n] = float(rng.choice(siatka(lo, hi, KROK_GRUBOSCI)))
            else:
                x[n] = int(rng.integers(lo, hi + 1))
        else:
            x[n] = str(rng.choice(opis["wartosci"]))
    return x


def siatka_standardowa():
    grubosci = [g for lo, hi in TOLERANCJE_GRUBOSCI for g in siatka(lo, hi, KROK_GRUBOSCI)]
    for lin, pod, grub, rodz in product(STANDARDOWE_LINIATURY, A["podloze"]["wartosci"],
                                        grubosci, A["rodzaj_plyty"]["wartosci"]):
        yield {"rodzaj_zlecenia": "flexcel", "liniatura": lin, "podloze": pod,
               "grubosc_plyty": grub, "rodzaj_plyty": rodz}


def main():
    rng = np.random.default_rng(SEED)
    przypadki = [("siatka", x) for x in siatka_standardowa()]
    przypadki += [("losowanie", losuj(rng)) for _ in range(N_LOSOWYCH)]

    wiersze, luki = [], []
    for sample_id, (zrodlo, x) in enumerate(przypadki, start=1):
        fakty, slad = wnioskuj_w_przod(baza, x)
        if fakty.get(CEL) is None:
            luki.append({"sample_id": sample_id, **x, "slad": slad})
            continue
        wiersze.append({"sample_id": sample_id, **x, CEL: fakty[CEL],
                        "label_source": "rule_engine", "sampling": zrodlo})

    kolumny = ["sample_id", *WEJSCIA, CEL, "label_source", "sampling"]
    with open(KATALOG / "dane.csv", "w", newline="", encoding="utf-8") as f:
        zapis = csv.DictWriter(f, fieldnames=kolumny)
        zapis.writeheader()
        zapis.writerows(wiersze)
    (KATALOG / "luki.json").write_text(json.dumps(luki, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    unikalne = {tuple(w[n] for n in WEJSCIA) for w in wiersze}
    metadane = {
        "baza": "wiedza/moja_dziedzina.json",
        "seed": SEED,
        "probkowanie": {
            "A_siatka_standardowa": "pełne wyliczenie: flexcel × liniatura {133,150,175} × podłoże × "
                                    "grubość 1.10–1.19 i 1.65–1.75 co 0.01 × rodzaj płyty",
            "B_losowanie": f"{N_LOSOWYCH} losowań jednostajnych z domen atrybutów "
                           "(liniatura całkowita 100–200, grubość 1.00–2.00 co 0.01, wybory po równo)",
        },
        "szum_etykiet": None,
        "liczba_wierszy": len(wiersze),
        "unikalne_wejscia": len(unikalne),
        "przypadki_bez_decyzji": len(luki),
        "slownik_danych": {
            "sample_id": {"znaczenie": "identyfikator przypadku", "typ": "liczba", "rola": "identyfikator"},
            **{n: {"znaczenie": A[n]["pytanie"], "typ": A[n]["typ"],
                   "dozwolone": A[n].get("wartosci", A[n].get("zakres")), "rola": "cecha"} for n in WEJSCIA},
            CEL: {"znaczenie": "decyzja silnika (wnioskowanie w przód)", "typ": "tekst",
                  "dozwolone": A[CEL]["wartosci"], "rola": "etykieta"},
            "label_source": {"znaczenie": "źródło etykiety", "typ": "tekst", "dozwolone": ["rule_engine"], "rola": "metadane"},
            "sampling": {"znaczenie": "część próbkowania (siatka / losowanie)", "typ": "tekst",
                         "dozwolone": ["siatka", "losowanie"], "rola": "metadane"},
        },
    }
    (KATALOG / "metadane.json").write_text(json.dumps(metadane, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wiersze: {len(wiersze)}, unikalne wejścia: {len(unikalne)}, bez decyzji: {len(luki)}")


if __name__ == "__main__":
    main()
