"""Czy zerwać starą serię obligacji skarbowych i kupić nową z bieżącej oferty.

Stara seria: dowolny stan (miesiące od zakupu, oprocentowanie okresów, które już się zaczęły, marża). Te same reguły
co w `obligacje.py` (port kalkulatora #14): kapitalizacja roczna TOS/EDO/ROS/ROD, kupon roczny COI, kupon miesięczny
ROR/DOR, OTS przy wykupie; opłata za wcześniejszy wykup TOS/EDO/ROS/ROD najwyżej do wysokości narosłych odsetek, COI
w 1. roku do wysokości odsetek, potem pełna, ROR/DOR od 2. miesiąca pełna; Belka 19% od (odsetki − opłata), gdy > 0.
Przykład MF (strona EDO, odczyt 18.12.2026): 100 zł + 4,16 zł odsetek − 2 zł opłaty − 0,41 zł podatku = 101,75 zł.

Porównanie na wspólnym horyzoncie (domyślnie do wykupu starej serii), obie ścieżki wyceniane „na gotówkę”: co
dostałbyś na rękę, gdybyś w danym miesiącu wszystko wykupił (z opłatą i Belką). Kupony wypłacone po drodze leżą
w gotówce bez odsetek (jak w `obligacje.py`).
"""
from __future__ import annotations

import math

from . import obligacje
from .obligacje import do_grosza
from .oki import STOPA_REF_31_10_2026

NOMINAL = 100.0
BELKA = obligacje.BELKA
CENA_ZAMIANY = 99.90


def _stopa(o: dict, p: int, stopy: list, inflacja: float) -> float:
    """Oprocentowanie rocznego okresu p (0 = pierwszy): z listy, gdy okres już się zaczął; dalej indeksowane =
    max(inflacja, 0) + marża, stałe = ostatnia znana. ROR i DOR liczy `sciezka_starej`."""
    if p < len(stopy):
        return stopy[p]
    if o["typ"] == "inflacja":
        return max(inflacja, 0.0) + (o["marza"] or 0.0)
    return stopy[-1]


def _ots(o: dict, stopy: list) -> float:
    """Odsetki z 1 OTS w dniu wykupu: kwota z listu bieżącej serii, a dla innej stopy z liczby dni (90/365)."""
    return o["odsetkiWykup"] if abs(stopy[0] - o["pierwsza"]) < 1e-9 else do_grosza(NOMINAL * stopy[0] * 90 / 365)


def stan_sztuki(o: dict, k: int, stopy: list, inflacja: float) -> dict:
    """Wartość 1 obligacji po k miesiącach od zakupu (k < okres serii): narosłe odsetki i opłata przy wykupie teraz."""
    okres = o["okresMies"]
    if o["kod"] == "OTS":
        narosle = _ots(o, stopy) * k / o["miesiecy"]
    elif okres == 1:
        narosle = 0.0
    else:
        p = k // 12
        r = _stopa(o, p, stopy, inflacja)
        czesc = (k % 12) / 12
        if o["kapitalizacja"]:
            V = NOMINAL
            for i in range(p):
                V *= 1 + _stopa(o, i, stopy, inflacja)
            narosle = V * (1 + r * czesc) - NOMINAL
        else:
            narosle = NOMINAL * r * czesc
    narosle = do_grosza(narosle)
    if o["oplataTryb"] == "brak":
        oplata = 0.0
        narosle = 0.0 if o["kod"] == "OTS" else narosle    # OTS przedterminowo: zwrot 100 zł, bez odsetek
    elif o["oplataTryb"] == "odsetki":
        oplata = min(o["oplata"], narosle)
    else:
        oplata = min(o["oplata"], narosle) if k < okres else o["oplata"]
    return {"narosle": narosle, "oplata": oplata}


def wykup_teraz(o: dict, k: int, n: int, stopy: list, inflacja: float, konto: str, oplata_zl: float | None = None) -> dict:
    """Gotówka z wykupu n sztuk po k miesiącach (k < miesiecy: przedterminowo; k == miesiecy: w terminie)."""
    o = dict(o, oplata=o["oplata"] if oplata_zl is None else oplata_zl)
    if k >= o["miesiecy"]:
        if o["kod"] == "OTS":
            ods = _ots(o, stopy)
        elif o["kapitalizacja"]:
            V = NOMINAL
            for i in range(o["miesiecy"] // 12):
                V *= 1 + _stopa(o, i, stopy, inflacja)
            ods = do_grosza(V) - NOMINAL
        elif o["okresMies"] == 12:                       # COI: ostatni kupon roczny
            ods = do_grosza(NOMINAL * _stopa(o, o["miesiecy"] // 12 - 1, stopy, inflacja))
        else:
            ods = 0.0                                    # ROR/DOR: ostatni kupon miesięczny liczony w ścieżce
        pod = BELKA * max(0.0, n * ods) if konto == "zwykle" else 0.0
        return {"gotowka": n * (NOMINAL + ods) - pod, "oplaty": 0.0, "podatek": pod, "przedterminowo": False}
    s = stan_sztuki(o, k, stopy, inflacja)
    dochod = n * (s["narosle"] - s["oplata"])
    pod = BELKA * max(0.0, dochod) if konto == "zwykle" else 0.0
    return {"gotowka": n * (NOMINAL + s["narosle"] - s["oplata"]) - pod, "oplaty": n * s["oplata"], "podatek": pod,
            "przedterminowo": True}


def sciezka_starej(o: dict, k0: int, n: int, stopy: list, inflacja: float, konto: str, m: int,
                   oplata_zl: float | None = None, stopa_ref: float = STOPA_REF_31_10_2026) -> dict:
    """Gotówka po m miesiącach od dziś, gdy trzymasz starą serię i wtedy ją wykupujesz (k0 + m ≤ miesiecy).
    ROR/DOR: ostatnia podana stopa to bieżący miesiąc, od następnego stopa referencyjna NBP + marża.
    Kupony po dziś (COI rocznie, ROR/DOR miesięcznie) po Belce trafiają do gotówki bez odsetek."""
    if k0 + m > o["miesiecy"]:
        raise ValueError("horyzont dłuższy niż czas do wykupu starej serii")
    gotowka = podatek = 0.0
    zwykle = konto == "zwykle"
    for k in range(k0 + 1, k0 + m + 1):
        if o["okresMies"] == 1:
            r = stopy[-1] if k == k0 + 1 else max(stopa_ref, 0.0) + (o["marza"] or 0.0)
            kupon = n * do_grosza(NOMINAL * r / 12)
        elif o["okresMies"] == 12 and not o["kapitalizacja"] and k % 12 == 0 and k < o["miesiecy"]:
            kupon = n * do_grosza(NOMINAL * _stopa(o, k // 12 - 1, stopy, inflacja))
        else:
            kupon = 0.0
        pod = BELKA * kupon if zwykle else 0.0
        podatek += pod
        gotowka += kupon - pod
    w = wykup_teraz(o, k0 + m, n, stopy, inflacja, konto, oplata_zl)
    return {"gotowka": gotowka + w["gotowka"], "podatek": podatek + w["podatek"], "oplaty": w["oplaty"]}


def porownaj(stara: dict, k0: int, n: int, stopy: list, nowa: dict, inflacja: float, konto: str,
             horyzont: int | None = None, oplata_starej: float | None = None, stopa_ref: float = STOPA_REF_31_10_2026) -> dict:
    """Trzymaj starą vs zerwij dziś i kup nową (pełne sztuki po 100 zł, reszta w gotówce)."""
    pozostalo = stara["miesiecy"] - k0
    if pozostalo <= 0:
        raise ValueError("stara seria jest już wykupiona: to zamiana w terminie, nie zerwanie")
    H = pozostalo if horyzont is None else int(horyzont)
    if not 1 <= H <= pozostalo:
        raise ValueError(f"horyzont 1–{pozostalo} mies. (do wykupu starej serii)")
    zerw = wykup_teraz(stara, k0, n, stopy, inflacja, konto, oplata_starej)
    kapital_nowej = zerw["gotowka"]
    wartosc_dzis = n * NOMINAL + n * stan_sztuki(stara, k0, stopy, inflacja)["narosle"]
    tab = []
    for m in range(1, H + 1):
        a = sciezka_starej(stara, k0, n, stopy, inflacja, konto, m, oplata_starej, stopa_ref)["gotowka"]
        b = obligacje.symuluj_obligacje(nowa, kapital_nowej, m, inflacja, konto, stopa_ref)["koniec"]
        tab.append((m, a, b))
    a_H, b_H = tab[-1][1], tab[-1][2]
    break_even = None
    for i in range(len(tab) - 1, -1, -1):
        if tab[i][2] >= tab[i][1] - 1e-9:
            break_even = tab[i][0]
        else:
            break
    if break_even is not None and tab[-1][2] < tab[-1][1] - 1e-9:
        break_even = None
    return {
        "horyzont_miesiace": H, "pozostalo_do_wykupu_starej": pozostalo,
        "zerwanie_dzis": {"wartosc_przed_oplata": wartosc_dzis, "oplata_za_wykup": zerw["oplaty"],
                          "podatek_belki": zerw["podatek"],
                          "koszt_zerwania": zerw["oplaty"] + zerw["podatek"],
                          "gotowka_na_nowa": kapital_nowej,
                          "sztuk_nowej": math.floor(kapital_nowej / NOMINAL),
                          "reszta_w_gotowce": kapital_nowej - math.floor(kapital_nowej / NOMINAL) * NOMINAL},
        "trzymaj_stara": a_H, "zamien_na_nowa": b_H, "roznica_zamiana_minus_trzymanie": b_H - a_H,
        "wygrywa": "zamiana" if b_H > a_H + 1e-9 else "trzymanie",
        "break_even_miesiac": break_even,
        "co_12_miesiecy": [{"miesiac": m, "trzymaj": a, "zamien": b} for (m, a, b) in tab if m % 12 == 0 or m == H],
    }
