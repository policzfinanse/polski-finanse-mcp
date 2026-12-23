"""Czy opłaca się czekać na krach: ta sama kwota co roku, sześć sposobów zakupu akcji z USA w złotych.

Dane miesięczne z dane/bootstrap_pln_1995_2026.json: S&P 500 z dywidendami (R. J. Shiller) razy kurs NBP, gotówka na stopę NBP, inflacja GUS.
Pieniądze przychodzą na początku roku, a zanim kupisz, zarabiają stopę NBP. Bez podatku i opłat. Rachunek w sztukach: wartość = sztuki razy cena na końcu.
"""
from __future__ import annotations

import json
from itertools import accumulate
from operator import mul
from pathlib import Path

H = json.loads((Path(__file__).with_name("dane") / "bootstrap_pln_1995_2026.json").read_text(encoding="utf-8"))
_START = 12 * int(H["od"][:4]) + int(H["od"][5:]) - 1


def _poziomy(zmiany: list) -> list:
    return list(accumulate((1 + x for x in zmiany), mul, initial=1.0))


CENA, GOTOWKA, CENY = (_poziomy(x) for x in (H["zwroty"]["akcje"], H["zwroty"]["gotowka"], H["inflacja"]))     # poziom na początku miesiąca
OD, DO = 1996, (_START + len(H["inflacja"])) // 12 - 1            # pełne lata kalendarzowe
SPOSOBY = {"od_razu": "wszystko w styczniu", "co_miesiac": "po 1/12 co miesiąc", "najlepszy": "zawsze w najtańszym miesiącu roku", "najgorszy": "zawsze w najdroższym miesiącu roku",
           "czekanie": "czekanie na spadek", "gotowka": "tylko gotówka"}


def policz(rok_startu: int, lata: int, wplata: float, spadek: float = 0.2) -> dict:
    a = 12 * rok_startu - _START
    b = a + 12 * lata
    szczyty = list(accumulate(CENA[a:b], max))
    okazje = [t for t in range(a, b) if CENA[t] <= (1 - spadek) * szczyty[t - a]]
    w = dict.fromkeys(SPOSOBY, 0.0)
    for s in range(a, b, 12):
        rok = range(s, s + 12)

        def kup(t, ile=wplata):     # kwota ze stycznia z odsetkami do miesiąca t, potem akcje do końca
            return ile * GOTOWKA[t] / GOTOWKA[s] / CENA[t] * CENA[b]
        sam = wplata * GOTOWKA[b] / GOTOWKA[s]
        kiedy = next((t for t in okazje if t >= s), None)
        w["od_razu"] += kup(s)
        w["co_miesiac"] += sum(kup(t, wplata / 12) for t in rok)
        w["najlepszy"] += kup(min(rok, key=CENA.__getitem__))
        w["najgorszy"] += kup(max(rok, key=CENA.__getitem__))
        w["czekanie"] += sam if kiedy is None else kup(kiedy)
        w["gotowka"] += sam
    return {**w, "wplacone": wplata * lata, "ceny_wzrosly": CENY[b] / CENY[a] - 1, "miesiecy_po_spadku": len(okazje)}


def wszystkie_starty(lata: int, spadek: float) -> dict:
    """Ile razy regularne kupowanie dało więcej niż czekanie, dla każdego roku startu z pełnym okresem."""
    x = [policz(r, lata, 1.0, spadek) for r in range(OD, DO - lata + 2)]
    return {"okresow": len(x), "co_miesiac_lepsze_od_czekania": sum(v["co_miesiac"] > v["czekanie"] for v in x), "od_razu_lepsze_od_co_miesiac": sum(v["od_razu"] > v["co_miesiac"] for v in x)}
