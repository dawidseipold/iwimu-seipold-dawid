"""Uczenie drzewa decyzyjnego (Z4). Uruchom: python ml/trening.py  (po generator.py i podzial.py)

Uczy się WYŁĄCZNIE na treningu; przypadki z ml/podzial.json (test) są odrzucane i nieużywane do Z6.
Zapisuje ml/drzewo.txt (export_text) i ml/drzewo.png (plot_tree).
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.compose import ColumnTransformer  # noqa: E402
from sklearn.pipeline import Pipeline  # noqa: E402
from sklearn.preprocessing import OneHotEncoder  # noqa: E402
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree  # noqa: E402

KATALOG = Path(__file__).resolve().parent
SYMB = ["rodzaj_zlecenia", "podloze", "rodzaj_plyty"]   # kategorie -> one-hot
LICZB = ["liniatura", "grubosc_plyty"]                  # liczby bez zmian, drzewo samo szuka progów
CEL = "decyzja"                                         # etykieta y; sample_id, label_source, sampling nie trafiają do X

dane = pd.read_csv(KATALOG / "dane.csv")
podzial = json.loads((KATALOG / "podzial.json").read_text(encoding="utf-8"))
trening = dane[~dane["sample_id"].isin(podzial["test_sample_id"])]
X_train, y_train = trening[SYMB + LICZB], trening[CEL]

kod = ColumnTransformer([("sym", OneHotEncoder(handle_unknown="ignore"), SYMB)],
                        remainder="passthrough", verbose_feature_names_out=False)
model = Pipeline([("kod", kod),
                  ("drzewo", DecisionTreeClassifier(criterion="gini", max_depth=None, random_state=42))])
model.fit(X_train, y_train)  # tylko trening!

drzewo = model.named_steps["drzewo"]
cechy = list(model.named_steps["kod"].get_feature_names_out())
tekst = export_text(drzewo, feature_names=cechy, decimals=3)
(KATALOG / "drzewo.txt").write_text(tekst, encoding="utf-8")



def krotka_nazwa(klasa):
    """Skrót klasy na rysunek, np. 'PALETKA 150 FOLIA [TAG 1_7_REWERS]' -> '150 FOL 1_7_REW'."""
    if not klasa.startswith("PALETKA"):
        return "GRAFIKOM"
    _, lin, pod, tag = klasa.split(" ", 3)
    tag = tag.strip("[]").replace("TAG ", "").replace("BEZ TAGU", "-").replace("REWERS", "REW")
    return f"{lin} {pod[:3]} {tag}"


fig, ax = plt.subplots(figsize=(48, 18))
plot_tree(drzewo, feature_names=cechy, class_names=[krotka_nazwa(k) for k in drzewo.classes_],
          filled=True, impurity=False, label="root", fontsize=7, ax=ax)
fig.tight_layout()
fig.savefig(KATALOG / "drzewo.png", dpi=150)

waznosc = sorted(zip(cechy, drzewo.feature_importances_), key=lambda p: -p[1])
print(f"Trening: {len(trening)} przypadków, {y_train.nunique()} klas")
print(f"Głębokość: {drzewo.get_depth()}, liście: {drzewo.get_n_leaves()}, korzeń: {cechy[drzewo.tree_.feature[0]]} <= {drzewo.tree_.threshold[0]:.3f}")
print(f"Zgodność z etykietami silnika na treningu: {model.score(X_train, y_train):.3f}")
print("Ważność cech:", ", ".join(f"{c} {w:.3f}" for c, w in waznosc))
