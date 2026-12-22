"""Prognoza emerytury z ZUS dla roczników 1965–2005: rok po roku składki, waloryzacja konta i subkonta, podział przez tablicę GUS.

Ustawa o emeryturach i rentach z FUS: art. 25 i 26 (emerytura = kapitał / średnie dalsze trwanie życia), art. 173 i 174 (kapitał
początkowy za pracę przed 1999 r.). Zarobki przez całą karierę mają ten sam stosunek do średniej krajowej co dziś. Kwoty brutto.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from . import oki

D = json.loads((Path(__file__).resolve().parent / "dane" / "zus_prognoza_2026.json").read_text(encoding="utf-8"))
BAZA = D["rok_bazowy"]
ROCZNIKI = (1965, 2005)
WIEK = {"kobieta": 60, "mezczyzna": 65}
STAZ_DO_NAJNIZSZEJ = {"kobieta": 20, "mezczyzna": 25}
FORMY = ("uop", "jdg", "jdg_preferencyjny")
STOPA = 100 * oki.SKLADKA_EMERYTALNA      # 19,52%
STOPA_SUBKONTA = 7.3                      # dla urodzonych od 1969 r.
PODSTAWA_JDG = 0.6                        # najniższa podstawa dużego ZUS-u: 60% średniej płacy
PODSTAWA_PREFERENCYJNA = 0.3              # 30% płacy minimalnej, w latach 2026 i 2027
SREDNIA_PLACA = D["srednia_placa"][BAZA - D["od_roku"]]


def _rok(seria: str, rok: int) -> float:
    return D[seria][rok - D["od_roku"]]


def inflacja(rok: int) -> float:
    """Ile razy ceny w `rok` są wyższe niż w roku bazowym."""
    od, do = sorted((BAZA, rok))
    k = math.prod(_rok("inflacja", r) / 100 for r in range(od + 1, do + 1))
    return k if rok >= BAZA else 1 / k


def kapital_poczatkowy(rok_ur: int, plec: str, staz: int, zarobki_do_sredniej: float) -> float:
    """Za pracę do końca 1998 r., stan na 1.01.1999 (art. 174)."""
    if staz <= 0:
        return 0.0
    wiek98 = max(1998 - rok_ur - 18, 0)
    p = round(min(1.0, math.sqrt(wiek98 / (WIEK[plec] - 18) * staz / STAZ_DO_NAJNIZSZEJ[plec])), 4)
    czesc = 0.24 * p + 0.013 * staz * min(zarobki_do_sredniej, 2.5)
    return czesc * D["kwota_bazowa_1998"] * D["miesiecy_62_lata_1999"]


def _podstawa(rok: int, forma: str, do_sredniej: float) -> float:
    """Podstawa składki emerytalnej za cały rok, zł."""
    placa = _rok("srednia_placa", rok)
    if forma == "uop":
        return min(12 * do_sredniej * placa, _rok("limit_skladek", rok))
    if forma == "jdg_preferencyjny" and str(rok) in D["placa_minimalna"]:
        return 12 * PODSTAWA_PREFERENCYJNA * D["placa_minimalna"][str(rok)]
    return 12 * PODSTAWA_JDG * placa


def policz(rok_ur: int, plec: str, zarobki: float, forma: str = "uop", wiek_startu: int = 23, przerwa_lat: int = 0,
           przerwa_od: int = 30, wiek_emerytury: int | None = None) -> dict:
    """`zarobki`: dzisiejsze brutto na miesiąc. Kwoty „po inflacji” mają siłę nabywczą z roku bazowego."""
    wiek = wiek_emerytury or WIEK[plec]
    rok_e, start = rok_ur + wiek, rok_ur + wiek_startu
    lata = set(range(start, rok_e)) - set(range(rok_ur + przerwa_od, rok_ur + przerwa_od + przerwa_lat))
    do_sredniej = zarobki / SREDNIA_PLACA
    s_sub = STOPA_SUBKONTA if rok_ur >= 1969 else 0.0
    konto = kapital_poczatkowy(rok_ur, plec, sum(r < 1999 for r in lata), do_sredniej if forma == "uop" else PODSTAWA_JDG)
    subkonto = 0.0
    for r in range(1999, rok_e):
        konto *= _rok("konto", r) / 100
        subkonto *= _rok("subkonto", r) / 100
        if r in lata:
            podstawa = _podstawa(r, forma, do_sredniej)
            konto += podstawa * (STOPA - s_sub) / 100
            subkonto += podstawa * s_sub / 100
    kapital, ceny = konto + subkonto, inflacja(rok_e)
    pensja = do_sredniej * _rok("srednia_placa", rok_e)
    gus = D["tablica_gus"]
    mies = gus["miesiecy"][str(wiek)]

    def wariant(m: float) -> dict:
        e = kapital / m
        return {"miesiecy_zycia_gus": m, "emerytura_brutto_nominalnie": e, "emerytura_brutto_po_inflacji": e / ceny,
                "stopa_zastapienia": e / pensja, "luka_mies_po_inflacji": max(pensja - e, 0) / ceny}
    return {"rok_emerytury": rok_e, "wiek_emerytury": wiek, "lat_skladkowych": len(lata), "kapital_nominalnie": kapital, "kapital_po_inflacji": kapital / ceny,
            "ostatnie_zarobki_nominalnie": pensja, "ostatnie_zarobki_po_inflacji": pensja / ceny, "podstawowy": wariant(mies),
            "przy_dluzszym_zyciu": wariant(mies + gus["przybywa_mies_na_rok"][str(wiek)] * max(0, rok_e - gus["rok"])),
            "ma_staz_do_najnizszej_emerytury": len(lata) >= STAZ_DO_NAJNIZSZEJ[plec]}
