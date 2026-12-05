"""Silnik wnioskujący — do uzupełnienia na spotkaniu 2. Miejsca do uzupełnienia oznaczono TODO."""
import json
import operator
from pathlib import Path

OPERATORY = {
    "==": operator.eq, "!=": operator.ne,
    ">": operator.gt, ">=": operator.ge,
    "<": operator.lt, "<=": operator.le,
}


def wczytaj_baze(sciezka):
    return json.loads(Path(sciezka).read_text(encoding="utf-8"))


def warunek_spelniony(warunek, fakty):
    """warunek to lista [atrybut, operator, wartość], np. ["temperatura", ">", 22]."""
    atrybut, op, wartosc = warunek
    return atrybut in fakty and fakty[atrybut] is not None and OPERATORY[op](fakty[atrybut], wartosc)


def regula_spelniona(regula, fakty):
    # TODO 1: zwróć True, jeśli WSZYSTKIE warunki z regula["jesli"] są spełnione.
    # Podpowiedź: funkcja all() i warunek_spelniony().

    return all(warunek_spelniony(warunek, fakty) for warunek in regula["jesli"])


def wnioskuj_w_przod(baza, fakty):
    """Zwraca (fakty po wnioskowaniu, lista id odpalonych reguł)."""
    fakty = dict(fakty)
    slad = []
    zmiana = True
    while zmiana:
        zmiana = False
        for regula in baza["reguly"]:
            atrybut, wartosc = regula["to"]
            # TODO 2: jeśli atrybutu jeszcze nie ma w faktach, a reguła jest spełniona:
            #   - dopisz fakt,
            #   - dopisz id reguły do śladu,
            #   - ustaw zmiana = True (trzeba przejść po regułach jeszcze raz).

            if atrybut not in fakty and regula_spelniona(regula, fakty):
                fakty[atrybut] = wartosc
                slad.append(regula["id"])
                zmiana = True
            pass
    return fakty, slad


def wnioskuj_wstecz(baza, cel, fakty, zapytaj, slad=None, powod=None):
    """Ustala wartość atrybutu `cel`. Brakujące dane pobiera funkcją zapytaj(atrybut, powod)."""
    if slad is None:
        slad = []
    if cel in fakty:                                   # już wiemy — nie pytamy drugi raz
        return fakty[cel]
    if cel not in baza["atrybuty"]:
        raise ValueError(f"Niezadeklarowany atrybut: {cel}")

    reguly = [r for r in baza["reguly"] if r["to"][0] == cel]

    # Wniosek bez reguł to luka w bazie: nie pytamy użytkownika o gotową decyzję.
    if not reguly and baza["atrybuty"][cel]["typ"] == "wniosek":
        fakty[cel] = None
        return None

    # TODO 3: jeśli nie ma reguł (cel to dana wejściowa), zapytaj użytkownika:
    #         fakty[cel] = zapytaj(cel, powod), a potem zwróć fakty[cel].
    if not reguly:
        fakty[cel] = zapytaj(cel, powod)
        return fakty[cel]

    for regula in reguly:
        spelniona = True
        for atrybut, op, wartosc in regula["jesli"]:
            # TODO 4: ustal atrybut tą samą funkcją (rekurencja):
            #         znana = wnioskuj_wstecz(baza, atrybut, fakty, zapytaj, slad, regula)
            #         Jeśli znana jest None albo warunek nie jest spełniony: spelniona = False i break.

            znana = wnioskuj_wstecz(baza, atrybut, fakty, zapytaj, slad, regula)

            if znana is None or not OPERATORY[op](znana, wartosc):
                spelniona = False
                break
            pass
        if spelniona:
            fakty[cel] = regula["to"][1]
            slad.append(regula["id"])
            return fakty[cel]

    fakty[cel] = None
    return None


def opisz_regule(regula):
    """Reguła w postaci czytelnej dla człowieka: R4: JEŚLI ... ORAZ ... TO atrybut = 'wartość'."""
    warunki = " ORAZ ".join(f"{a} {op} {w!r}" for a, op, w in regula["jesli"])
    atrybut, wartosc = regula["to"]
    return f"{regula['id']}: JEŚLI {warunki} TO {atrybut} = {wartosc!r}"


def wyjasnij_jak(baza, slad):
    """Wyjaśnienie „jak?”: kolejne reguły ze śladu, każda z metaforą."""
    po_id = {r["id"]: r for r in baza["reguly"]}
    kroki = []
    for nr, id_reguly in enumerate(slad, start=1):
        regula = po_id[id_reguly]
        krok = f"{nr}. {opisz_regule(regula)}"
        if regula.get("metafora"):
            krok += f"\n   → {regula['metafora']}"
        kroki.append(krok)
    return kroki


def coto(baza, slad):
    """Wyjaśnienie „co to?”: pole coto ostatniej reguły śladu, która je ma."""
    po_id = {r["id"]: r for r in baza["reguly"]}
    for id_reguly in reversed(slad):
        opis = po_id[id_reguly].get("coto")
        if opis:
            return opis
    return None


def zapytaj_konsola(baza):
    """Pytanie w konsoli. Sprawdza odpowiedź, bo literówka („Tak”, „popoludnie”) dałaby ciche None.
    Odpowiedź „?” to pytanie „dlaczego?”: system pokazuje regułę, którą właśnie sprawdza."""
    def zapytaj(atrybut, powod):
        opis = baza["atrybuty"].get(atrybut, {})
        podpowiedz = f" ({'/'.join(opis['wartosci'])})" if "wartosci" in opis else ""
        while True:
            odp = input(f"{opis.get('pytanie', atrybut)}{podpowiedz} (? = dlaczego pytam) ").strip()
            if odp == "?":
                if powod is None:
                    print(f"   Pytam, bo '{atrybut}' jest celem konsultacji.")
                else:
                    print(f"   Pytam, bo sprawdzam regułę: {opisz_regule(powod)}")
                continue
            if opis.get("typ") == "liczba":
                try:
                    return float(odp.replace(",", "."))
                except ValueError:
                    print("   Podaj liczbę.")
                    continue
            if "wartosci" in opis and odp not in opis["wartosci"]:
                print("   Dozwolone:", ", ".join(opis["wartosci"]))
                continue
            return odp
    return zapytaj


if __name__ == "__main__":
    # Część 5 instrukcji: tu podmieniasz plik bazy i przykładowe fakty na swoje.
    PLIK_BAZY = Path(__file__).parent.parent / "wiedza" / "moja_dziedzina.json"
    FAKTY = {
        "rodzaj_zlecenia": "flexcel",
        "liniatura": 150,
        "podloze": "folia",
        "grubosc_plyty": 1.7,
        "rodzaj_plyty": "rewers"
    }


    baza = wczytaj_baze(PLIK_BAZY)
    cel = baza["cel"]

    print("=== Wnioskowanie w przód ===")
    fakty, slad = wnioskuj_w_przod(baza, FAKTY)
    print("Wynik:", fakty.get(cel), "| reguły:", " -> ".join(slad))

    print("\n=== Wnioskowanie wstecz ===")
    slad = []
    wynik = wnioskuj_wstecz(baza, cel, {}, zapytaj_konsola(baza), slad)
    if wynik is None:
        print("Brak decyzji: żadna reguła nie pasuje do podanych danych.")
    else:
        print("Polecam:", wynik)
    print("Reguły:", " -> ".join(slad))

    print("\nJak doszedłem do wniosku?")
    for krok in wyjasnij_jak(baza, slad):
        print(krok)
    opis = coto(baza, slad)
    if opis:
        print("\nCo to jest?", opis)
