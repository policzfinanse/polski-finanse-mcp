"""Ile naprawdę kosztuje auto: utrata wartości, paliwo albo prąd, polisy, serwis, opony, badania i koszt pieniędzy.

Dane orientacyjne ze stron motoryzacyjnych i finansowych (grudzień 2026). Każdą większą pozycję można zastąpić własną liczbą.
Ceny paliw i polis są stałe przez cały okres, kwoty nominalne.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import oki
from .leasing import rata

D = json.loads((Path(__file__).resolve().parent / "dane" / "auto_koszty_2026_12.json").read_text(encoding="utf-8"))
SEGMENTY = tuple(D["segmenty"])
PALIWA = ("pb95", "on", "lpg")
FINANSOWANIE = ("gotowka", "kredyt", "najem")
CENY = tuple(D["paliwa_zl_l"])
MAKS_WIEK = 10


def ac(wartosc: float) -> float:
    """Składka AC za rok: linia łamana między czterema przykładami, powyżej ostatniego proporcjonalnie do wartości."""
    p = D["ac_od_wartosci"]
    if wartosc <= p[0][0]:
        return p[0][1]
    for (a, va), (b, vb) in zip(p, p[1:]):
        if wartosc <= b:
            return va + (vb - va) * (wartosc - a) / (b - a)
    return p[-1][1] * wartosc / p[-1][0]


def wartosci(segment: str, cena: float, wiek: int, lata: int, wariant: str = "zostaje_proc") -> list:
    k = D["segmenty"][segment][wariant]
    return [cena * k[wiek + i] / k[wiek] for i in range(lata + 1)]


def utracony_zysk(kwota: float, stopa: float, lata: int) -> float:
    return kwota * ((1 + stopa) ** lata - 1) * (1 - oki.BELKA)


def policz(segment: str, cena: float, wiek: int = 0, lata: int = 5, km_rok: float = 15_000, paliwo: str = "pb95", ceny_paliw: str = "bez_obnizki",
           publiczna: float = 0.2, finansowanie: str = "gotowka", stopa: float | None = None, wklad: float = 0.10, z_ac: bool = True, parking_mies: float = 0,
           kredyt_stopa: float | None = None, kredyt_prowizja: float | None = None, wlasne: dict | None = None) -> dict:
    """Stopy i udziały jako ułamki. `wlasne`: spalanie, cena_energii, oc_ac_rok, serwis_rok, opony_rok zamiast danych z pakietu."""
    s, w = D["segmenty"][segment], {k: v for k, v in (wlasne or {}).items() if v is not None}
    elektryk = "prad" in s["zuzycie"]
    if elektryk:
        zuzycie = s["zuzycie"]["prad"]
        cena_en = (1 - publiczna) * D["prad_zl_kwh"]["dom_g11"] + publiczna * D["prad_zl_kwh"]["publiczna_dc"]
    else:
        zuzycie, cena_en = s["zuzycie"].get(paliwo), D["paliwa_zl_l"][ceny_paliw][paliwo]
        if zuzycie is None and "spalanie" not in w:
            raise ValueError(f"brak danych o spalaniu dla: {s['nazwa']}, {paliwo}. Podaj własne `spalanie`")
    zuzycie, cena_en = w.get("spalanie", zuzycie), w.get("cena_energii", cena_en)
    stopa = D["stopa_edo_proc"] / 100 if stopa is None else stopa
    mies, wart = 12 * lata, wartosci(segment, cena, wiek, lata)
    sk = dict.fromkeys(("utrata_wartosci", "energia", "ubezpieczenie", "serwis", "opony", "badania", "parking", "finansowanie", "najem"), 0.0)
    sk["energia"] = km_rok / 100 * zuzycie * cena_en * lata
    sk["parking"] = parking_mies * mies
    if finansowanie == "najem":
        widelki = D["najem"]["rata_brutto_mies"].get(segment)
        if widelki is None or wiek:
            raise ValueError("najem: są tylko stawki dla nowych aut spoza segmentu premium")
        sk["najem"] = sum(widelki) / 2 * mies
    else:
        sk["utrata_wartosci"] = cena - wart[-1]
        for i in range(lata):
            konczy = wiek + i + 1
            sk["ubezpieczenie"] += w["oc_ac_rok"] if "oc_ac_rok" in w else D["oc_zl_rok"] + (ac(wart[i]) if z_ac else 0)
            sk["serwis"] += w["serwis_rok"] if "serwis_rok" in w else (
                s["serwis_zl_rok"] * (1 + D["serwis_wzrost_z_wiekiem_proc"] / 100) ** (wiek + i - s["serwis_wiek"]))
            sk["opony"] += w.get("opony_rok", s["opony_zl_rok"])
            if konczy == 3 or konczy >= 5:   # pierwsze badanie po 3 latach, drugie po 5, potem co rok
                sk["badania"] += D["badanie_techniczne_zl"] + (D["badanie_gaz_zl"] if paliwo == "lpg" and not elektryk else 0)
        if finansowanie == "gotowka":
            sk["finansowanie"] = utracony_zysk(cena, stopa, lata)
        else:
            k_st = D["kredyt"]["oprocentowanie_proc"] / 100 if kredyt_stopa is None else kredyt_stopa
            k_pr = D["kredyt"]["prowizja_proc"] / 100 if kredyt_prowizja is None else kredyt_prowizja
            pozyczone = cena * (1 - wklad)
            sk["finansowanie"] = rata(pozyczone * (1 + k_pr), k_st / 12, mies) * mies - pozyczone + utracony_zysk(cena * wklad, stopa, lata)
    razem = sum(sk.values())
    wynik = {"skladniki": sk, "razem": razem, "miesiecznie": razem / mies, "za_km": razem / (km_rok * lata) if km_rok else None,
             "wartosc_na_koniec": None if finansowanie == "najem" else wart[-1], "zuzycie_na_100_km": zuzycie, "cena_za_litr_lub_kwh": cena_en}
    if finansowanie != "najem" and wiek + lata > 5:
        konce = {n: wartosci(segment, cena, wiek, lata, f"zostaje_proc_{n}")[-1] for n in ("wolniej", "szybciej")}
        wynik["gdy_traci_wartosc"] = {n: {"wartosc_na_koniec": v, "razem": razem + wart[-1] - v} for n, v in konce.items()}
    return wynik
