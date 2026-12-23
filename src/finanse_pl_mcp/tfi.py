"""Fundusz TFI kontra prosty indeks albo ETF: wyniki funduszu i indeksu podaje użytkownik, paczka liczy.

Paczka nie zawiera wyników funduszy ani indeksów, bo żadne sprawdzone źródło nie daje wprost zgody na ich dalszą publikację.
Zwroty są łączne za cały okres, w %. Z paczki pochodzi tylko opłata ETF-u na ten sam rynek (dokument KID).
"""
from __future__ import annotations

from . import etfy

# mediana kosztu rocznego z dokumentów KID funduszy 12 towarzystw: koszty bieżące, transakcyjne i opłata za wynik razem; stan 23.12.2026
MEDIANY = {"akcje": 0.0281, "dluzne": 0.0157, "mieszane_i_inne": 0.0254, "surowce_i_kryptoaktywa": 0.0241}
NAZWY_MEDIAN = {"akcje": "akcje", "dluzne": "dłużne", "mieszane_i_inne": "mieszane i inne", "surowce_i_kryptoaktywa": "surowce i kryptoaktywa"}
TOWARZYSTW = 12

HORYZONTY = ("3", "5", "10")
NAZWY = {"akcje_polskie": "Akcje polskie", "akcje_globalne": "Akcje globalne i USA", "obligacje_polskie": "Obligacje skarbowe", "mieszane": "Zrównoważone"}
KATEGORIE = tuple(NAZWY)
ETF = {"wig": ("ETFBW20TR",), "msci_world_etf": ("IWDA",), "sp500_etf": ("CSPX",), "tbsp": ("ETFBTBSP",), "mix_50_50": ("ETFBW20TR", "ETFBTBSP")}
INDEKS = {"akcje_polskie": "wig", "akcje_globalne": "msci_world_etf", "obligacje_polskie": "tbsp", "mieszane": "mix_50_50"}
# indeks -> (nazwa, skąd użytkownik bierze zwrot)
OPISY = {
    "wig": ("WIG", "indeks dochodowy GPW, z dywidendami, bez kosztów; wartości na gpwbenchmark.pl"),
    "msci_world_etf": ("ETF na MSCI World", "zwrot z karty funduszu u wydawcy, przeliczony na złote, jeśli Twój fundusz liczy wynik w złotych"),
    "sp500_etf": ("ETF na S&P 500", "zwrot z karty funduszu u wydawcy, przeliczony na złote, jeśli Twój fundusz liczy wynik w złotych"),
    "tbsp": ("TBSP", "indeks polskich obligacji skarbowych z odsetkami, bez kosztów; wartości na gpwbenchmark.pl"),
    "mix_50_50": ("50% WIG + 50% TBSP", "średnia zwrotów WIG i TBSP za ten sam okres, bez kosztów"),
}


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


def porownaj(kategoria: str, zwroty: dict, zwroty_indeksu: dict, oplata: float | None, kwota: float, indeks: str) -> dict:
    (nazwa, opis), etf = OPISY[indeks], oplata_etf(indeks)
    lata = {}
    for h in HORYZONTY:
        z, i, n, w = zwroty.get(h), zwroty_indeksu.get(h), int(h), {}
        if i is not None:
            w |= {"indeks_proc": i, "indeks_rocznie_proc": rocznie(i, n), "z_kwoty_indeks_zl": na_koniec(kwota, i)}
        if z is not None:
            w |= {"fundusz_proc": z, "fundusz_rocznie_proc": rocznie(z, n), "z_kwoty_fundusz_zl": na_koniec(kwota, z)}
        if i is not None and z is not None:
            w |= {"roznica_pp": round(z - i, 2), "roznica_zl": na_koniec(kwota, z) - na_koniec(kwota, i)}
        if w:
            lata[okres(h)] = w
    d = {"kategoria": NAZWY[kategoria], "indeks": nazwa, "opis_indeksu": opis, "wyniki": lata,
         "oplata_etf_na_to_samo_proc": etf, "etf_na_to_samo": " i ".join(ETF[indeks])}
    if oplata is not None:
        d |= {"oplata_biezaca_ter_proc": oplata, "oplata_ponad_etf_pp": round(oplata - etf, 4),
              "oplata_zl_w_pierwszym_roku": kwota * oplata / 100, "oplata_etf_zl_w_pierwszym_roku": kwota * etf / 100}
    return d


def koszt_po_latach(oplata: float, kwota: float, lata: int, zwrot: float) -> dict:
    """Jedna wpłata, zwrot przed kosztami, koszt odejmowany na koniec każdego roku."""
    bez = kwota * (1 + zwrot) ** lata
    z = kwota * ((1 + zwrot) * (1 - oplata)) ** lata
    return {"koszt_roczny": oplata, "pierwszy_rok": kwota * (1 + zwrot) * oplata, "na_koniec": z, "koszt_razem": bez - z}
