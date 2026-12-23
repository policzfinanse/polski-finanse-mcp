"""Start tuż przed krachem: akcje z USA (S&P 500 z dywidendami) liczone w złotych, z efektem dolara, inflacją i sprzedażą w panice.

Dane roczne: stopy zwrotu z dane/usa_1928_2025.json, kurs USD/PLN z ostatniego notowania NBP w roku i inflacja GUS grudzień do grudnia
z dane/pln_1999_2025.json. Wpłaty na początku roku. Bez podatku, prowizji i opłaty funduszu.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import emerytura

D = json.loads((Path(__file__).resolve().parent / "dane" / "pln_1999_2025.json").read_text(encoding="utf-8"))
KURS = {int(k): v for k, v in D["usdpln_koniec_roku"].items()}
CPI = {int(k): v for k, v in D["inflacja_grudzien_do_grudnia_proc"].items()}
USA = {w[0]: w[1] / 100 for w in emerytura.USA}
OD, DO = min(KURS) + 1, max(KURS)


def symuluj(rok_startu: int, lata: int, kwota: float, wplata: float, panika_po: int | None = None, przerwa: int = 2) -> list:
    """Lista lat. `panika_po`: numer roku (1 = pierwszy), po którym sprzedaje wszystko; wraca po `przerwa` latach, w przerwie trzyma złotówki."""
    v = v_usd = wpl = 0.0
    ceny = 1.0
    sciezka = []
    for i in range(lata):
        r = rok_startu + i
        dodaj = wplata + (kwota if i == 0 else 0.0)
        usd, fx = USA[r], KURS[r] / KURS[r - 1] - 1
        poza = panika_po is not None and panika_po <= i < panika_po + przerwa
        zwrot = 0.0 if poza else (1 + usd) * (1 + fx) - 1
        v = (v + dodaj) * (1 + zwrot)
        v_usd = (v_usd + dodaj) * (1 + (0.0 if poza else usd))
        wpl += dodaj
        ceny *= 1 + CPI[r] / 100
        sciezka.append({"rok": r, "akcje_w_dolarach_proc": 100 * usd, "zmiana_dolara_proc": 100 * fx, "akcje_w_zlotych_proc": 100 * ((1 + usd) * (1 + fx) - 1),
                        "wplacone": wpl, "wartosc": v, "wartosc_bez_zmian_kursu": v_usd, "wartosc_po_inflacji": v / ceny})
    return sciezka


def obsuniecie(rok_startu: int, lata: int, w_zlotych: bool) -> dict:
    """Największy spadek od szczytu na danych z końca roku, jedna wpłata na start."""
    k = "wartosc" if w_zlotych else "wartosc_bez_zmian_kursu"
    szczyt, najg, rok = 1.0, 0.0, None
    for i, x in enumerate(symuluj(rok_startu, lata, 1.0, 0.0), 1):
        szczyt = max(szczyt, x[k])
        if x[k] / szczyt - 1 < najg:
            najg, rok = x[k] / szczyt - 1, i
    return {"spadek_proc": 100 * najg, "po_ilu_latach": rok}


def policz(rok_startu: int, lata: int, kwota: float, wplata: float, przerwa: int) -> dict:
    s = symuluj(rok_startu, lata, kwota, wplata)
    zl, usd = obsuniecie(rok_startu, lata, True), obsuniecie(rok_startu, lata, False)
    d = {"lata": s, "na_koniec": s[-1], "na_plusie_na_stale_od_roku": None,
         "najwiekszy_spadek_w_zlotych": zl, "najwiekszy_spadek_w_dolarach": usd, "dolar_zlagodzil_spadek_o_pp": zl["spadek_proc"] - usd["spadek_proc"]}
    for x in reversed(s):
        if x["wartosc"] < x["wplacone"]:
            break
        d["na_plusie_na_stale_od_roku"] = x["rok"]
    p = zl["po_ilu_latach"]
    if p is not None and p < lata:
        q = symuluj(rok_startu, lata, kwota, wplata, p, przerwa)
        d["sprzedaz_w_panice"] = {"sprzedaz_na_koniec_roku": rok_startu + p - 1, "powrot_na_poczatku_roku": min(rok_startu + p + przerwa, rok_startu + lata),
                                  "wartosc_na_koniec": q[-1]["wartosc"], "koszt_paniki": s[-1]["wartosc"] - q[-1]["wartosc"]}
    return d
