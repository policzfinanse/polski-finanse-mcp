"""Cztery silniki symulacji na miesięcznych danych w złotych (1995-2026): losowanie okresów, historia, wrażliwość i cztery krachy.

Wszystko w cenach z dnia startu. Portfel wraca do ustalonych udziałów raz na 12 miesięcy. Bez podatku i prowizji, opłata roczna w parametrze.
Ten sam zestaw danych i to samo ziarno zawsze dają ten sam wynik.
"""
from __future__ import annotations

import json
import random
from functools import lru_cache
from pathlib import Path

DANE = json.loads((Path(__file__).with_name("dane") / "bootstrap_pln_1995_2026.json").read_text(encoding="utf-8"))
KLASY = ("akcje", "obligacje", "zloto", "gotowka")
ZWROTY, INFLACJA = DANE["zwroty"], DANE["inflacja"]
MIESIECY = len(INFLACJA)
_R0, _M0 = (int(x) for x in DANE["od"].split("-"))
KRACHY = (("dotcom", "Pęknięcie bańki internetowej", "2000-09", "2003-03"), ("kryzys_2008", "Kryzys finansowy", "2007-06", "2009-02"),
          ("covid", "Pandemia", "2020-01", "2020-04"), ("inflacja_2022", "Wysoka inflacja i wzrost stóp", "2021-12", "2023-02"))


def miesiac(i: int) -> str:
    r, m = divmod(_R0 * 12 + _M0 - 1 + i, 12)
    return f"{r}-{m + 1:02d}"


def indeks(ym: str) -> int:
    r, m = (int(x) for x in ym.split("-"))
    return (r - _R0) * 12 + m - _M0


@lru_cache(maxsize=64)
def lata_od(wagi: tuple, oplata: float) -> tuple:
    """Dla każdego miesiąca startu: ile realnie zostaje po 12 miesiącach z 1 zł włożonego na start i z 1 zł dokładanego na początku każdego miesiąca."""
    f = (1 - oplata) ** (1 / 12)
    raz, co_miesiac = [], []
    for s in range(MIESIECY - 11):
        v = a = 0.0
        for klasa, w in zip(KLASY, wagi):
            if not w:
                continue
            x, y = 1.0, 0.0
            for m in range(s, s + 12):
                g = (1 + ZWROTY[klasa][m]) * f / (1 + INFLACJA[m])
                x *= g
                y = (y + 1.0) * g
            v += w * x
            a += w * y
        raz.append(v)
        co_miesiac.append(a)
    return raz, co_miesiac


def sciezka(starty: list, wagi: tuple, oplata: float, start: float, mies: float) -> tuple:
    """(wartość na koniec, numer roku, w którym zabrakło pieniędzy albo None). `mies` ujemne to wypłata."""
    raz, co_miesiac = lata_od(wagi, oplata)
    v = start
    for n, s in enumerate(starty):
        v = v * raz[s] + mies * co_miesiac[s]
        if v <= 0 and mies < 0:
            return 0.0, n + 1
    return v, None


def kwantyl(x: list, p: float) -> float:
    """Kwantyl z interpolacją; `x` posortowane."""
    k = (len(x) - 1) * p
    i = int(k)
    return x[i] + (x[min(i + 1, len(x) - 1)] - x[i]) * (k - i)


def monte_carlo(wagi: tuple, oplata: float, start: float, mies: float, lata: int, prob: int, ziarno: int) -> dict:
    rnd = random.Random(ziarno)
    ile = MIESIECY - 11
    w = [sciezka([rnd.randrange(ile) for _ in range(lata)], wagi, oplata, start, mies) for _ in range(prob)]
    konce = sorted(x[0] for x in w)
    zabraklo = sorted(x[1] for x in w if x[1])
    return {"konce": konce, "starczylo": prob - len(zabraklo), "zabraklo_w_roku": zabraklo}


def historia(wagi: tuple, oplata: float, start: float, mies: float, lata: int) -> list:
    """Każdy okres `lata` lat zaczęty w kolejnym miesiącu: (miesiąc startu, wartość na koniec, rok braku)."""
    return [(miesiac(s), *sciezka([s + 12 * n for n in range(lata)], wagi, oplata, start, mies)) for s in range(MIESIECY - 12 * lata + 1)]


def krach(wagi: tuple, od: str, do: str) -> dict:
    """Najgłębszy spadek w podanych miesiącach i czas do odrobienia, bez wyrównywania udziałów w trakcie."""
    a, b = indeks(od), indeks(do)
    czesci, nominalnie, realnie, ceny = list(wagi), [1.0], [1.0], 1.0
    for m in range(a, MIESIECY):
        czesci = [c * (1 + ZWROTY[k][m]) for c, k in zip(czesci, KLASY)]
        ceny *= 1 + INFLACJA[m]
        nominalnie.append(sum(czesci))
        realnie.append(sum(czesci) / ceny)

    def spadek(s: list) -> tuple:
        szczyt, najg, gdzie, poziom = s[0], 0.0, None, s[0]
        for i, x in enumerate(s[:b - a + 2]):
            szczyt = max(szczyt, x)
            if x / szczyt - 1 < najg:
                najg, gdzie, poziom = x / szczyt - 1, i, szczyt
        if gdzie is None:
            return 0.0, None, 0
        return najg, gdzie, next((i - gdzie for i in range(gdzie, len(s)) if s[i] >= poziom), None)
    (n, _, on), (r, _, o_r) = spadek(nominalnie), spadek(realnie)
    return {"spadek_proc": 100 * n, "miesiecy_od_dna_do_odrobienia": on, "spadek_po_inflacji_proc": 100 * r, "miesiecy_do_odrobienia_z_inflacja": o_r}
