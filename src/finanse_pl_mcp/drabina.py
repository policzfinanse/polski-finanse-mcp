"""Drabina obligacji skarbowych: stały dopływ co miesiąc z kolejnych wykupów albo kwota rozłożona na różne terminy.

Wykupy liczy obligacje.py (oferta z dane/obligacje_mf_2026_12.json). Warunki dzisiejszej oferty przyjęte dla wszystkich przyszłych zakupów.
"""
from __future__ import annotations

import math

from .obligacje import NOMINAL, OBLIGACJE, obligacja, symuluj_obligacje

BEZ_800 = tuple(o["kod"] for o in OBLIGACJE if not o["tylko800"])
_SZTUK = 1000


def z_jednej(kod: str, inflacja: float, konto: str, miesiecy: int | None = None) -> float:
    """Ile na rękę daje jedna obligacja (100 zł) po wykupie w terminie albo po `miesiecy`."""
    o = obligacja(kod)
    return symuluj_obligacje(o, _SZTUK * NOMINAL, miesiecy or o["miesiecy"], inflacja, konto)["koniec"] / _SZTUK


def na_doplyw(kod: str, cel_mies: float, inflacja: float, konto: str) -> dict:
    """Co miesiąc ta sama liczba sztuk; po terminie pierwszej serii co miesiąc przychodzi jeden wykup. Cel w dzisiejszych cenach."""
    mies = obligacja(kod)["miesiecy"]
    na_reke = z_jednej(kod, inflacja, konto)
    ceny = (1 + inflacja) ** (mies / 12)
    real = na_reke / ceny
    raz = math.ceil(cel_mies / real - 1e-9)
    d = {"kod": kod, "pierwszy_wykup_po_miesiacach": mies, "z_1_obligacji_na_reke": na_reke, "z_1_obligacji_po_inflacji": real,
         "wydajesz_caly_wykup": {"sztuk_co_miesiac": raz, "wplata_mies": raz * NOMINAL, "doplyw_mies_po_inflacji": raz * real,
                                 "wplacisz_do_pierwszego_wykupu": raz * NOMINAL * mies}}
    zysk = real - NOMINAL
    if zysk > 1e-9:
        n = math.ceil(cel_mies / zysk - 1e-9)
        d["drabina_odnawia_sie_sama"] = {"sztuk_co_miesiac": n, "wplata_mies": n * NOMINAL, "doplyw_mies_po_inflacji": n * zysk,
                                         "wplacisz_do_pierwszego_wykupu": n * NOMINAL * mies}
    else:
        d["drabina_odnawia_sie_sama"] = None
    return d


def _koszt_zerwania(kod: str, sztuk: int, mies: int, inflacja: float, konto: str) -> tuple:
    """(na rękę z 1 sztuki, opłata na 1 sztukę); po terminie obligacji opłaty nie ma."""
    o = obligacja(kod)
    if mies >= o["miesiecy"]:
        return z_jednej(kod, inflacja, konto), 0.0
    w = symuluj_obligacje(o, _SZTUK * NOMINAL, mies, inflacja, konto)
    return w["koniec"] / _SZTUK, w["oplaty_wykupu"] / _SZTUK


def rozloz(kwota: float, kody: list, inflacja: float, konto: str, wydatek: float, po_mies: int) -> dict:
    """Równe transze (pełne sztuki, reszta do pierwszej) i koszt nagłego wydatku: najpierw idą obligacje z najniższą opłatą."""
    razem = math.floor(kwota / NOMINAL)
    baza = razem // len(kody)
    sztuki = {k: baza for k in kody}
    sztuki[kody[0]] += razem - baza * len(kody)

    def nagly(szt):
        zostalo, oplaty, plan = wydatek, 0.0, []
        for k in sorted(szt, key=lambda k: (_koszt_zerwania(k, 1, po_mies, inflacja, konto)[1], obligacja(k)["miesiecy"])):
            z1, o1 = _koszt_zerwania(k, 1, po_mies, inflacja, konto)
            n = min(szt[k], math.ceil(zostalo / z1 - 1e-9)) if zostalo > 1e-9 else 0
            if n:
                zostalo, oplaty = zostalo - n * z1, oplaty + n * o1
                plan.append({"kod": k, "sztuk": n, "na_reke": n * z1, "oplata": n * o1})
        return {"wykup": plan, "oplaty_razem": oplaty, "wystarczy": zostalo <= 1e-9}
    transze = [{"kod": k, "sztuk": n, "kwota": n * NOMINAL, "wykup_po_miesiacach": obligacja(k)["miesiecy"], "na_reke_przy_wykupie": n * z_jednej(k, inflacja, konto)}
               for k, n in sorted(sztuki.items(), key=lambda x: obligacja(x[0])["miesiecy"])]
    najdluzsza = max(kody, key=lambda k: obligacja(k)["miesiecy"])
    return {"transze": transze, "gotowka_reszta": kwota - razem * NOMINAL, "nagly_wydatek": wydatek, "po_miesiacach": po_mies,
            "drabina": nagly(sztuki), f"wszystko_w_{najdluzsza}": nagly({najdluzsza: razem})}
