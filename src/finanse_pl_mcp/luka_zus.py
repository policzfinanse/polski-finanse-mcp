"""Emerytura z ZUS po uwzględnieniu inflacji, luka do wymarzonej kwoty i miesięczna wpłata, która ją zamyka.

Port 1:1 z kalkulatora #27 na policzfinanse.pl (lukaZus.ts, 22.12.2026). Wzór ustawowy: (konto + subkonto) / średnie
dalsze trwanie życia z tablicy GUS. Wszystkie stopy PONAD inflację.
"""
from __future__ import annotations

from . import oki
from .uop_jdg import pit_skala, rok_etatu
from .zycie import fv_wplat

START_PRACY = 25
DO_WIEKU = 95
ZYSK_NA_EMERYTURZE = 0.02
TRWANIE = {60: oki.TRWANIE_ZYCIA_60, 65: oki.TRWANIE_ZYCIA_65}


def skladka_etat(brutto_mies: float) -> float:
    return min(12 * brutto_mies, oki.LIMIT_30_KROTNOSCI_2027) / 12 * oki.SKLADKA_EMERYTALNA


SKLADKA_DUZY_ZUS = oki.PODSTAWA_DUZY_ZUS * oki.SKLADKA_EMERYTALNA


def _fv_koniec(wplata: float, r: float, mies: int) -> float:
    return fv_wplat(wplata, r, mies) / (1 + r) ** (1 / 12)


def netto_emerytury(brutto: float) -> float:
    return brutto - oki.SKLADKA_ZDROWOTNA * brutto - pit_skala(12 * brutto) / 12


def brutto_z_netto(netto_mies: float) -> float:
    lo, hi = 0.0, 3 * netto_mies
    for _ in range(80):
        s = (lo + hi) / 2
        if rok_etatu(s)["netto"] / 12 < netto_mies:
            lo = s
        else:
            hi = s
    return (lo + hi) / 2


def _zus(skladka: float, wiek: int, emerytura: int, kapital: float | None, w: float) -> dict:
    zebrane = _fv_koniec(skladka, w, 12 * max(wiek - START_PRACY, 0)) if kapital is None else kapital
    mies = 12 * (emerytura - wiek)
    konto = zebrane * (1 + w) ** (mies / 12) + _fv_koniec(skladka, w, mies)
    z_konta = konto / TRWANIE[emerytura]
    brutto = max(z_konta, oki.NAJNIZSZA_EMERYTURA)
    return {"zebrane_dzis": zebrane, "konto_na_emeryturze": konto, "brutto_z_konta": z_konta, "brutto": brutto,
            "netto": netto_emerytury(brutto), "podniesiona_do_najnizszej": z_konta < oki.NAJNIZSZA_EMERYTURA}


def policz(wiek: int, emerytura: int, forma: str, pensja: float, kapital: float | None, cel: float, waloryzacja: float,
           zysk: float) -> dict:
    """pensja: na etacie brutto, na JDG kwota na rękę."""
    netto_teraz = rok_etatu(pensja)["netto"] / 12 if forma == "uop" else pensja
    brutto = pensja if forma == "uop" else brutto_z_netto(pensja)
    etat = _zus(skladka_etat(brutto), wiek, emerytura, kapital, waloryzacja)
    jdg = _zus(SKLADKA_DUZY_ZUS, wiek, emerytura, kapital, waloryzacja)
    moja = etat if forma == "uop" else jdg
    luka = max(cel - moja["netto"], 0.0)
    v = (1 + ZYSK_NA_EMERYTURZE) ** (-1 / 12)
    kapital_luki = luka * (1 - v ** (12 * (DO_WIEKU - emerytura))) / (1 - v)

    def wplata(zwloka):
        mies = 12 * (emerytura - wiek - zwloka)
        return kapital_luki / fv_wplat(1.0, zysk, mies) if mies > 0 else None
    return {"netto_teraz": netto_teraz, "moja": moja, "etat": etat, "jdg": jdg,
            "stopa_zastapienia": moja["netto"] / netto_teraz if netto_teraz > 0 else None, "luka_mies": luka,
            "kapital_na_luke": kapital_luki, "wplata_od_dzis": wplata(0), "wplata_za_5_lat": wplata(5),
            "wplata_za_10_lat": wplata(10)}
