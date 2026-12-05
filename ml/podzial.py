"""Podział danych na trening i test (Z4). Uruchom: python ml/podzial.py

StratifiedGroupKFold(5): grupa = identyczna kombinacja wejść (powtórzenia zawsze w jednej części),
warstwowanie po decyzji; jeden fold (ok. 20%) to test, zamknięty do Z6.
"""
import json
from pathlib import Path

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

KATALOG = Path(__file__).resolve().parent
WEJSCIA = ["rodzaj_zlecenia", "liniatura", "podloze", "grubosc_plyty", "rodzaj_plyty"]
CEL = "decyzja"
RANDOM_STATE = 42
N_SPLITS = 5

dane = pd.read_csv(KATALOG / "dane.csv")
grupy = dane[WEJSCIA].astype(str).agg("|".join, axis=1)

sgkf = StratifiedGroupKFold(n_splits=N_SPLITS, shuffle=True, random_state=RANDOM_STATE)
idx_trening, idx_test = next(sgkf.split(dane, dane[CEL], groups=grupy))
trening, test = dane.iloc[idx_trening], dane.iloc[idx_test]

assert not set(grupy.iloc[idx_trening]) & set(grupy.iloc[idx_test]), "te same wejścia w obu częściach"
brak = set(dane[CEL]) - set(trening[CEL]) | set(dane[CEL]) - set(test[CEL])
assert not brak, f"klasy bez reprezentacji: {brak}"

podzial = {
    "metoda": f"StratifiedGroupKFold(n_splits={N_SPLITS}, shuffle=True), pierwszy fold jako test",
    "grupa": "identyczna kombinacja wejść " + ", ".join(WEJSCIA),
    "warstwowanie": CEL,
    "random_state": RANDOM_STATE,
    "liczba_trening": len(trening),
    "liczba_test": len(test),
    "test_sample_id": sorted(int(i) for i in test["sample_id"]),
}
(KATALOG / "podzial.json").write_text(json.dumps(podzial, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

tab = pd.DataFrame({
    "przypadki": dane[CEL].value_counts(),
    "unikalne": dane.assign(g=grupy).groupby(CEL)["g"].nunique(),
    "trening": trening[CEL].value_counts(),
    "test": test[CEL].value_counts(),
}).fillna(0).astype(int).sort_index()
print(tab.to_string())
print(f"\nRazem: {len(dane)} · trening {len(trening)} · test {len(test)} ({len(test) / len(dane):.1%})")
