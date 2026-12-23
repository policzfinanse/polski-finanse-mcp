"""Mapa podatków z pensji 2027: ile z całego kosztu pracy idzie na składki, zdrowotną i PIT, a ile zostaje na rękę.

Etat i JDG liczy uop_jdg.py. Zlecenie: ustawa o PIT (Dz.U. 2026 poz. 592), art. 22 ust. 9 pkt 4 i ust. 10 (koszty 20% przychodu po składkach).
"""
from __future__ import annotations

from . import oki, uop_jdg

FORMY = ("uop", "zlecenie", "skala", "liniowy", "ryczalt")
KUP_ZLECENIE = 0.20


def rok_zlecenia(brutto_mies: float, chorobowa: bool = True) -> dict:
    """Zlecenie jako jedyny tytuł do ubezpieczeń; chorobowa jest dobrowolna."""
    brutto = 12 * brutto_mies
    do_limitu = min(brutto, oki.LIMIT_30_KROTNOSCI_2027)
    spol = do_limitu * (0.0976 + 0.015) + (brutto * 0.0245 if chorobowa else 0.0)
    zdr = oki.SKLADKA_ZDROWOTNA * (brutto - spol)
    pit = uop_jdg.pit_skala((brutto - spol) * (1 - KUP_ZLECENIE))
    return {"brutto": brutto, "spoleczne": spol, "zdrowotna": zdr, "pit": pit, "netto": brutto - spol - zdr - pit,
            "koszt_firmy": brutto + do_limitu * oki.FIRMA_DO_LIMITU + brutto * oki.FIRMA_BEZ_LIMITU}


def _rok(forma: str, kwota: float, koszty: float, zus: str, stawka: float, chorobowa: bool) -> dict:
    if forma in ("uop", "zlecenie"):
        e = uop_jdg.rok_etatu(kwota) if forma == "uop" else rok_zlecenia(kwota, chorobowa)
        return {"calosc": e["koszt_firmy"], "skladki_pracodawcy": e["koszt_firmy"] - e["brutto"], "skladki_spoleczne": e["spoleczne"],
                "skladka_zdrowotna": e["zdrowotna"], "pit": e["pit"], "na_reke": e["netto"]}
    j = uop_jdg.rok_jdg(forma, 12 * kwota, 12 * koszty, zus, stawka)
    return {"calosc": j["przychod"], "koszty_firmowe": j["koszty"], "skladki_spoleczne": j["spoleczne"], "skladka_zdrowotna": j["zdrowotna"],
            "pit": j["pit"], "na_reke": j["netto"]}


def policz(forma: str, kwota: float, koszty: float = 0.0, zus: str = "duzy", stawka: float = 0.12, chorobowa: bool = True) -> dict:
    r, w = (_rok(forma, k, koszty, zus, stawka, chorobowa) for k in (kwota, kwota + 100))
    calosc = r["calosc"]
    panstwo = sum(v for k, v in r.items() if k not in ("calosc", "koszty_firmowe", "na_reke"))
    return {"rok": r, "miesiac_srednio": {k: v / 12 for k, v in r.items()},
            "z_kazdych_100_zl": {k: 100 * v / calosc for k, v in r.items() if k != "calosc"},
            "podatki_i_skladki_rok": panstwo, "podatki_i_skladki_proc": 100 * panstwo / calosc,
            "z_podwyzki_o_100_zl_na_reke": (w["na_reke"] - r["na_reke"]) / 12}


def vat(wydatki_mies: float, stawka: float) -> float:
    """VAT ukryty w wydatkach brutto przy podanej średniej stawce."""
    return wydatki_mies * stawka / (1 + stawka)
