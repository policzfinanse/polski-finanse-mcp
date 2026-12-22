"""Umowa o pracę kontra JDG (skala, liniowy, ryczałt) przy tym samym koszcie dla firmy, rok 2027.

Port 1:1 z kalkulatora #26 na policzfinanse.pl (podatki2027.ts i uopJdg.ts, 22.12.2026). Stałe: tylko oki.py.
Wzorce z niezależnej wyroczni: tests/wzorce/wzorzec_uop_zus.json.
"""
from __future__ import annotations

import math

from . import oki

DNI_PRACY = 251      # dni robocze etatowca w 2027 r.
DNI_URLOPU = 26
DNI_CHOROBY = 5
FORMY = ("skala", "liniowy", "ryczalt")
ZUS = ("start", "maly", "duzy")
_PRACOWNIK_DO_LIMITU = 0.0976 + 0.015
_CHOROBOWA = 0.0245


def pit_skala(dochod: float) -> float:
    d = max(dochod, 0.0)
    return max(oki.PIT_PROG_1 * min(d, oki.PIT_PROG_KWOTA) + oki.PIT_PROG_2 * max(d - oki.PIT_PROG_KWOTA, 0.0)
               - oki.KWOTA_ZMNIEJSZAJACA, 0.0)


def rok_etatu(brutto_mies: float) -> dict:
    """12 równych pensji, koszty uzyskania 3 000 zł, limit 30-krotności, bez PPK i ulg."""
    brutto = 12 * brutto_mies
    do_limitu = min(brutto, oki.LIMIT_30_KROTNOSCI_2027)
    spol = do_limitu * _PRACOWNIK_DO_LIMITU + brutto * _CHOROBOWA
    zdr = oki.SKLADKA_ZDROWOTNA * (brutto - spol)
    pit = pit_skala(brutto - spol - oki.KUP_ETAT_ROK)
    return {"brutto": brutto, "spoleczne": spol, "zdrowotna": zdr, "pit": pit, "netto": brutto - spol - zdr - pit,
            "koszt_firmy": brutto + do_limitu * oki.FIRMA_DO_LIMITU + brutto * oki.FIRMA_BEZ_LIMITU}


def brutto_z_kosztu(koszt_mies: float) -> float:
    rok = 12 * koszt_mies
    b = rok / (1 + oki.FIRMA_DO_LIMITU + oki.FIRMA_BEZ_LIMITU)
    if b > oki.LIMIT_30_KROTNOSCI_2027:
        b = (rok - oki.LIMIT_30_KROTNOSCI_2027 * oki.FIRMA_DO_LIMITU) / (1 + oki.FIRMA_BEZ_LIMITU)
    return b / 12


def skladki_jdg(zus: str) -> tuple:
    """(społeczne, Fundusz Pracy) za rok; „start” = 6 miesięcy ulgi na start, potem 6 miesięcy małego ZUS-u."""
    if zus == "duzy":
        return 12 * oki.PODSTAWA_DUZY_ZUS * oki.SKLADKI_JDG, 12 * oki.PODSTAWA_DUZY_ZUS * oki.FUNDUSZ_PRACY
    return (12 if zus == "maly" else 6) * oki.PODSTAWA_MALY_ZUS * oki.SKLADKI_JDG, 0.0


def zdrowotna_ryczalt(przychod_po_skladkach: float) -> float:
    m = 0.6 if przychod_po_skladkach <= 60_000 else 1.0 if przychod_po_skladkach <= 300_000 else 1.8
    return 12 * oki.SKLADKA_ZDROWOTNA * m * oki.SREDNIA_IV_KW_2026


def rok_jdg(forma: str, przychod: float, koszty: float, zus: str, stawka: float = 0.12) -> dict:
    spol, fp = skladki_jdg(zus)
    if forma == "ryczalt":
        zdr = zdrowotna_ryczalt(przychod - spol)
        podstawa = max(przychod - spol - zdr / 2, 0.0)

        def podatek(p):
            return p * stawka
    else:
        dochod = przychod - koszty - spol - fp
        zdr = max((oki.SKLADKA_ZDROWOTNA if forma == "skala" else oki.ZDROWOTNA_LINIOWY) * dochod,
                  12 * oki.SKLADKA_ZDROWOTNA * oki.PLACA_MINIMALNA_2027)
        podstawa = max(dochod if forma == "skala" else dochod - min(zdr, oki.LIMIT_ZDROWOTNEJ_LINIOWY_2027), 0.0)

        def podatek(p):
            return pit_skala(p) if forma == "skala" else p * oki.PIT_LINIOWY
    pit = podatek(podstawa)
    return {"przychod": przychod, "koszty": koszty, "spoleczne": spol + fp, "zdrowotna": zdr, "pit": pit,
            "netto": przychod - koszty - spol - fp - zdr - pit, "limit_ikze": oki.LIMIT_IKZE_JDG_2027,
            "ulga_ikze": pit - podatek(max(podstawa - oki.LIMIT_IKZE_JDG_2027, 0.0))}


def czesc_przepracowana(przerwy: bool) -> float:
    return 1 - (DNI_URLOPU + DNI_CHOROBY) / DNI_PRACY if przerwy else 1.0


def etat_z_przerwami(brutto_mies: float, przerwy: bool) -> dict:
    """Choroba na etacie: 80% pensji za 5 dni (uproszczenie: mniejsza pensja, pełne składki)."""
    return rok_etatu(brutto_mies * (1 - 0.2 * DNI_CHOROBY / DNI_PRACY if przerwy else 1.0))


def porownaj(kwota: float, koszty: float, zus: str, stawka: float, przerwy: bool) -> dict:
    brutto = brutto_z_kosztu(kwota)
    e = etat_z_przerwami(brutto, przerwy)
    dochod = e["brutto"] - e["spoleczne"] - oki.KUP_ETAT_ROK
    uop = {"przychod": e["brutto"], "koszty": 0.0, "spoleczne": e["spoleczne"], "zdrowotna": e["zdrowotna"],
           "pit": e["pit"], "netto": e["netto"], "limit_ikze": oki.LIMIT_IKZE_2027,
           "ulga_ikze": e["pit"] - pit_skala(dochod - oki.LIMIT_IKZE_2027)}
    przychod = 12 * kwota * czesc_przepracowana(przerwy)
    w = {"uop": uop, **{f: rok_jdg(f, przychod, 12 * koszty, zus, stawka) for f in FORMY}}
    ryczalt = {st: rok_jdg("ryczalt", przychod, 12 * koszty, zus, st)["netto"] / 12 for st in oki.STAWKI_RYCZALTU}
    return {"brutto_mies": brutto, "warianty": w, "ryczalt_stawki": ryczalt}


def faktura_rowna(brutto_mies: float, koszty: float, zus: str, stawka: float, przerwy: bool, formy=FORMY,
                  maks: int = 150_000) -> int | None:
    """Najniższa miesięczna faktura (co 10 zł), od której JDG daje na rękę co najmniej tyle co etat.

    Netto rośnie najwyżej o 1 zł na 1 zł przychodu, więc z braku do celu wiadomo, ile kroków można bezpiecznie pominąć:
    wynik jest identyczny jak przy sprawdzaniu każdego kroku po kolei.
    """
    cel = etat_z_przerwami(brutto_mies, przerwy)["netto"]
    czesc = czesc_przepracowana(przerwy)
    f = max(10, math.floor(cel / 120) * 10)
    while f <= maks:
        brak = cel - max(rok_jdg(x, 12 * f * czesc, 12 * koszty, zus, stawka)["netto"] for x in formy)
        if brak <= 0:
            return f
        f += 10 * max(1, math.floor(brak / (120 * czesc) - 1e-6))
    return None
