"""Refinansowanie kredytu hipotecznego: po ilu miesiącach zwracają się koszty przeniesienia.

Kopia logiki modułu b04_refinansowanie.py (projekt policzfinanse.pl, badanie 4 z 18.12.2026), uogólniona
na dowolne parametry. Ta sama kwota i pozostały okres, rata równa (annuitet, stopa nominalna / 12).
Break-even = pierwszy miesiąc, w którym suma oszczędności na ratach ≥ koszty (bez dyskontowania).
Rekompensata (art. 40 ustawy o kredycie hipotecznym): stopa zmienna → tylko do 36. miesiąca od umowy włącznie,
min(odsetki za rok od spłacanej kwoty, 3% tej kwoty); stopa stała → do kosztów banku (ust. 7), domyślnie ta sama
górna granica, chyba że podasz koszt banku.
"""
from __future__ import annotations

import json
from pathlib import Path

from .kredyt import rata_annuitetowa
from .oki import (PCC_HIPOTEKA, REKOMPENSATA_LIMIT, REKOMPENSATA_MIESIACE, WPIS_HIPOTEKI,
                  WYKRESLENIE_HIPOTEKI)

WSKAZNIKI = json.loads((Path(__file__).resolve().parent / "dane" / "wskazniki_kredytowe_2026_11.json").read_text(encoding="utf-8"))
OPLATY_SADOWE = WPIS_HIPOTEKI + WYKRESLENIE_HIPOTEKI
WYCENA_ZALOZENIE = 700.0        # Z-REFI: ZAŁOŻENIE, cena operatu szacunkowego
POMOST_PP_ZALOZENIE = 1.0       # Z-REFI: ubezpieczenie pomostowe +1 pp marży
POMOST_MIES_ZALOZENIE = 3       # Z-REFI: do wpisu hipoteki


def rekompensata(kwota: float, stopa_stara: float, miesiecy_od_podpisania: int, typ_stopy: str = "zmienna",
                 koszt_banku: float | None = None) -> float:
    gorna = min(kwota * stopa_stara, REKOMPENSATA_LIMIT * kwota)
    if typ_stopy == "stala":
        return gorna if koszt_banku is None else float(koszt_banku)
    if miesiecy_od_podpisania > REKOMPENSATA_MIESIACE:
        return 0.0
    return gorna


def policz(kwota: float, n_mies: int, stopa_stara: float, stopa_nowa: float, miesiecy_od_podpisania: int,
           typ_stopy: str = "zmienna", oplaty_sadowe: float = OPLATY_SADOWE, pcc: float = PCC_HIPOTEKA,
           wycena: float = WYCENA_ZALOZENIE, prowizja: float = 0.0, pomost_pp: float = POMOST_PP_ZALOZENIE,
           pomost_mies: int = POMOST_MIES_ZALOZENIE, inne_koszty: float = 0.0,
           koszt_banku: float | None = None) -> dict:
    """Stopy jako ułamki (0,0702), prowizja jako ułamek kwoty, pomost_pp w punktach procentowych."""
    r_stara = rata_annuitetowa(kwota, stopa_stara, n_mies)
    r_nowa = rata_annuitetowa(kwota, stopa_nowa, n_mies)
    rek = rekompensata(kwota, stopa_stara, miesiecy_od_podpisania, typ_stopy, koszt_banku)
    pomost = kwota * pomost_pp / 100.0 / 12.0 * pomost_mies
    koszty = {"oplaty_sadowe": oplaty_sadowe, "pcc": pcc, "wycena": wycena, "prowizja": prowizja * kwota,
              "pomost": pomost, "rekompensata_dla_starego_banku": rek, "inne": inne_koszty}
    razem = sum(koszty.values())
    osz = r_stara - r_nowa
    miesiac = None
    if osz > 0:
        suma = 0.0
        for i in range(1, n_mies + 1):
            suma += osz
            if suma >= razem - 1e-9:
                miesiac = i
                break
    return {"rata_stara": r_stara, "rata_nowa": r_nowa, "roznica_raty": osz, "koszty": koszty,
            "koszty_razem": razem, "miesiac_zwrotu": miesiac, "oszczednosc_do_konca": osz * n_mies - razem,
            "miesiecy_pozostalo": n_mies}
