"""Fundusz TFI kontra prosty indeks: użytkownik podaje opłatę i wynik ze swojej karty funduszu, resztę daje migawka.

W migawce są tylko wyniki zbiorcze dla czterech kategorii i wyniki indeksów, bez listy funduszy. Zwroty są łączne, w %,
w złotych, po opłatach bieżących, przed podatkiem Belki. Indeksy WIG i TBSP nie mają kosztów, ETF-y są po swojej opłacie.
"""
from __future__ import annotations

import json
from pathlib import Path

DANE = json.loads((Path(__file__).resolve().parent / "dane" / "tfi_2026_11.json").read_text(encoding="utf-8"))
HORYZONTY = ("3", "5", "10")
KATEGORIE = tuple(DANE["kategorie"])
INDEKS = {"akcje_polskie": "wig", "akcje_globalne": "msci_world_etf", "obligacje_polskie": "tbsp", "mieszane": "mix_50_50"}


def okres(h: str) -> str:
    return "3 lata" if h == "3" else f"{h} lat"


def rocznie(zwrot_proc: float, lat: int) -> float:
    return ((1 + zwrot_proc / 100) ** (1 / lat) - 1) * 100


def na_koniec(kwota: float, zwrot_proc: float) -> float:
    return kwota * (1 + zwrot_proc / 100)


def porownaj(kategoria: str, zwroty: dict, oplata: float | None, kwota: float, indeks: str) -> dict:
    k, b = DANE["kategorie"][kategoria], DANE["benchmarki"][indeks]
    lata = {}
    for h in HORYZONTY:
        z, i, n, kh = zwroty.get(h), b["zwroty_proc"][h], int(h), k["horyzonty"][h]
        w = {"indeks_proc": i, "indeks_rocznie_proc": rocznie(i, n), "z_kwoty_indeks_zl": na_koniec(kwota, i),
             "typowy_fundusz_proc": kh["mediana_proc"], "z_kwoty_typowy_fundusz_zl": na_koniec(kwota, kh["mediana_proc"]),
             "funduszy_w_kategorii": kh["funduszy"], "gorszych_od_indeksu": kh["przegralo"], "gorszych_od_indeksu_proc": kh["przegralo_proc"]}
        if z is not None:
            w |= {"fundusz_proc": z, "fundusz_rocznie_proc": rocznie(z, n), "z_kwoty_fundusz_zl": na_koniec(kwota, z),
                  "roznica_pp": round(z - i, 2), "roznica_do_typowego_pp": round(z - kh["mediana_proc"], 2)}
        lata[okres(h)] = w
    d = {"kategoria": k["nazwa"], "indeks": b["nazwa"], "opis_indeksu": b["opis"], "wyniki": lata,
         "mediana_ter_w_kategorii_proc": k["ter_mediana_proc"], "ter_etf_na_to_samo_proc": k["ter_etf_proc"], "etf_na_to_samo": k["ter_etf_opis"]}
    if oplata is not None:
        d |= {"oplata_biezaca_ter_proc": oplata, "oplata_ponad_mediane_pp": round(oplata - k["ter_mediana_proc"], 2),
              "oplata_zl_w_pierwszym_roku": kwota * oplata / 100, "oplata_etf_zl_w_pierwszym_roku": kwota * k["ter_etf_proc"] / 100}
    return d
