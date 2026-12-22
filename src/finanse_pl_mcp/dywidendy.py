"""Spółki dywidendowe kontra ETF akumulujący: ta sama wpłata, różny moment i wysokość podatku.

Podatek od dywidendy: u źródła (Polska 0%, USA 15% albo 30%), potem w Polsce 19% minus odliczenie najwyżej 15%
(ustawa o PIT, art. 30a ust. 1 pkt 4, ust. 2 i 9). Na IKE, IKZE i OKI polskiej Belki od dywidend nie ma, podatek u źródła zostaje.
OKI: podatek od średniej wartości; spółki z GPW mieszczą się w kwocie zwolnionej, globalny ETF nie.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import oki

GPW = json.loads((Path(__file__).resolve().parent / "dane" / "dywidendy_gpw_2026.json").read_text(encoding="utf-8"))
WHT = {"pl": 0.0, "usa_15": 0.15, "usa_30": 0.30}
LIMIT_ODLICZENIA = 0.15   # umowa Polska-USA, art. 11
KONTA = ("zwykle", "ike", "ikze", "oki")


def stawki_dywidendy(rynek: str, konto: str) -> tuple:
    """(podatek u źródła, dopłata w Polsce) jako część dywidendy brutto."""
    wht = WHT[rynek]
    return wht, max(oki.BELKA - min(wht, LIMIT_ODLICZENIA), 0.0) if konto == "zwykle" else 0.0


def symuluj(start: float, wplata: float, lata: int, zwrot: float, dywidenda: float, wht: float, polska: float, konto: str,
            grupa_oki: str) -> dict:
    """Wpłaty na początku miesiąca, dywidenda raz w roku i od razu reinwestowana po podatku; dywidenda 0 = ETF akumulujący."""
    g = (1 + zwrot) ** (1 / 12)
    v = koszt = wplacone = start
    zrodlo = belka_dyw = podatek_oki = 0.0
    stawki = oki.stawki(lata)
    for rok in range(lata):
        suma = 0.0
        for _ in range(12):
            v = (v + wplata) * g
            koszt += wplata
            wplacone += wplata
            suma += v
        d = v * dywidenda / (1 + dywidenda)
        zrodlo += d * wht
        belka_dyw += d * polska
        v -= d * (wht + polska)
        koszt += d * (1 - wht - polska)
        if konto == "oki":
            p = oki.podatek_oki({grupa_oki: suma / 12}, stawki[rok])["podatek"]
            v -= p
            podatek_oki += p
    koniec = 0.0
    if konto == "zwykle":
        koniec = oki.BELKA * max(v - koszt, 0.0)
    elif konto == "ikze":
        koniec = oki.IKZE_PODATEK_WYPLATY * max(v, 0.0)
    return {"wplacone": wplacone, "wartosc_przed_podatkiem_na_koncu": v, "podatek_u_zrodla": zrodlo, "belka_od_dywidend": belka_dyw,
            "podatek_oki": podatek_oki, "podatek_na_koncu": koniec, "na_reke": v - koniec}


def kapital_na_dochod(mies: float, stopa: float, wht: float, polska: float) -> float | None:
    """Kapitał, którego dywidenda po podatku daje `mies` zł co miesiąc (bez podatku OKI)."""
    netto = stopa * (1 - wht - polska)
    return 12 * mies / netto if netto > 0 else None
