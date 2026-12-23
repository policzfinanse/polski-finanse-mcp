"""Ile naprawdę kosztuje auto: utrata wartości, paliwo albo prąd, polisy, serwis, opony, badania i koszt pieniędzy.

Z pakietu pochodzą tylko ceny paliw (Komisja Europejska), opłaty za badania techniczne (rozporządzenie) i stopa EDO (oferta MF).
Resztę podaje użytkownik: cenę, wartość na koniec, spalanie, polisę i serwis. Kwoty nominalne, ceny stałe przez cały okres.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import oki
from .leasing import rata
from .obligacje import obligacja

PALIWA_KE = json.loads((Path(__file__).resolve().parent / "dane" / "paliwa_ke_2026_12.json").read_text(encoding="utf-8"))
CENY = ("bez_obnizki", "grudzien_2026")
PALIWA = ("pb95", "on", "lpg", "prad")
FINANSOWANIE = ("gotowka", "kredyt", "najem")
BADANIE, BADANIE_GAZ = 149.0, 96.0   # Dz.U. 2025 poz. 1223, zł
STOPA_EDO = obligacja("EDO")["pierwsza"]


def utracony_zysk(kwota: float, stopa: float, lata: int) -> float:
    return kwota * ((1 + stopa) ** lata - 1) * (1 - oki.BELKA)


def badania(wiek: int, lata: int, gaz: bool) -> float:
    """Pierwsze badanie po 3 latach, drugie po 5, potem co rok."""
    ile = sum(1 for k in range(wiek + 1, wiek + lata + 1) if k == 3 or k >= 5)
    return ile * (BADANIE + (BADANIE_GAZ if gaz else 0))


def policz(cena: float, wartosc_koncowa: float, lata: int, km_rok: float, zuzycie: float, cena_energii: float, oc_ac: float, serwis: float,
           opony: float = 0, parking_mies: float = 0, wiek: int = 0, gaz: bool = False, finansowanie: str = "gotowka", stopa: float = STOPA_EDO,
           wklad: float = 0, kredyt_stopa: float = 0, kredyt_prowizja: float = 0, rata_najmu: float = 0) -> dict:
    """Stopy i udziały jako ułamki, kwoty w zł. Przy najmie `cena` i `wartosc_koncowa` nie są używane."""
    mies = 12 * lata
    sk = dict.fromkeys(("utrata_wartosci", "energia", "ubezpieczenie", "serwis", "opony", "badania", "parking", "finansowanie", "najem"), 0.0)
    sk.update(energia=km_rok / 100 * zuzycie * cena_energii * lata, ubezpieczenie=oc_ac * lata, serwis=serwis * lata, opony=opony * lata,
              parking=parking_mies * mies)
    if finansowanie == "najem":
        sk["najem"] = rata_najmu * mies
    else:
        sk["utrata_wartosci"], sk["badania"] = cena - wartosc_koncowa, badania(wiek, lata, gaz)
        if finansowanie == "gotowka":
            sk["finansowanie"] = utracony_zysk(cena, stopa, lata)
        else:
            pozyczone = cena * (1 - wklad)
            sk["finansowanie"] = (rata(pozyczone * (1 + kredyt_prowizja), kredyt_stopa / 12, mies) * mies - pozyczone
                                  + utracony_zysk(cena * wklad, stopa, lata))
    razem = sum(sk.values())
    return {"skladniki": sk, "razem": razem, "miesiecznie": razem / mies, "za_km": razem / (km_rok * lata),
            "wartosc_na_koniec": None if finansowanie == "najem" else wartosc_koncowa}
