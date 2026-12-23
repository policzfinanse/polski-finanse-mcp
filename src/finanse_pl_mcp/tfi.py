"""Fundusz TFI kontra prosty indeks: użytkownik podaje opłatę i wynik ze swojej karty funduszu, indeks daje migawka.

Danych o funduszach w paczce nie ma. Zwroty są łączne, w %,
w złotych, po opłatach bieżących, przed podatkiem Belki. Indeksy WIG i TBSP nie mają kosztów, ETF-y są po swojej opłacie.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import etfy

DANE = json.loads((Path(__file__).resolve().parent / "dane" / "indeksy_2026_11.json").read_text(encoding="utf-8"))
HORYZONTY = ("3", "5", "10")
NAZWY = {"akcje_polskie": "Akcje polskie", "akcje_globalne": "Akcje globalne i USA", "obligacje_polskie": "Obligacje skarbowe", "mieszane": "Zrównoważone"}
KATEGORIE = tuple(NAZWY)
ETF = {"wig": ("ETFBW20TR",), "msci_world_etf": ("IWDA",), "sp500_etf": ("CSPX",), "tbsp": ("ETFBTBSP",), "mix_50_50": ("ETFBW20TR", "ETFBTBSP")}
INDEKS = {"akcje_polskie": "wig", "akcje_globalne": "msci_world_etf", "obligacje_polskie": "tbsp", "mieszane": "mix_50_50"}


def okres(h: str) -> str:
    return "3 lata" if h == "3" else f"{h} lat"


def rocznie(zwrot_proc: float, lat: int) -> float:
    return ((1 + zwrot_proc / 100) ** (1 / lat) - 1) * 100


def na_koniec(kwota: float, zwrot_proc: float) -> float:
    return kwota * (1 + zwrot_proc / 100)


def oplata_etf(indeks: str) -> float:
    """Opłata ETF-u na ten sam rynek w %, z dokumentu KID; przy podziale 50/50 średnia z dwóch."""
    ter = [100 * etfy.znajdz(t)["ter"] for t in ETF[indeks]]
    return round(sum(ter) / len(ter), 4)


def porownaj(kategoria: str, zwroty: dict, oplata: float | None, kwota: float, indeks: str) -> dict:
    b, etf = DANE["benchmarki"][indeks], oplata_etf(indeks)
    lata = {}
    for h in HORYZONTY:
        z, i, n = zwroty.get(h), b["zwroty_proc"][h], int(h)
        w = {"indeks_proc": i, "indeks_rocznie_proc": rocznie(i, n), "z_kwoty_indeks_zl": na_koniec(kwota, i)}
        if z is not None:
            w |= {"fundusz_proc": z, "fundusz_rocznie_proc": rocznie(z, n), "z_kwoty_fundusz_zl": na_koniec(kwota, z), "roznica_pp": round(z - i, 2)}
        lata[okres(h)] = w
    d = {"kategoria": NAZWY[kategoria], "indeks": b["nazwa"], "opis_indeksu": b["opis"], "wyniki": lata,
         "oplata_etf_na_to_samo_proc": etf, "etf_na_to_samo": " i ".join(ETF[indeks])}
    if oplata is not None:
        d |= {"oplata_biezaca_ter_proc": oplata, "oplata_ponad_etf_pp": round(oplata - etf, 4),
              "oplata_zl_w_pierwszym_roku": kwota * oplata / 100, "oplata_etf_zl_w_pierwszym_roku": kwota * etf / 100}
    return d
