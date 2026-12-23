"""Wiele możliwych przyszłości portfela w złotych, złożonych z kawałków prawdziwej historii od marca 1995 r. (block bootstrap).

Losujemy miesiąc startu i bierzemy `blok` kolejnych miesięcy (12 albo 24), potem następny blok, aż do końca. Dzięki temu akcje, obligacje, złoto,
gotówka i inflacja z tego samego miesiąca zawsze idą razem, a bessy i drożyzna trwają tak długo jak naprawdę. Po ostatnim miesiącu historii wraca pierwszy.
Wszystko liczymy ponad inflację, więc kwoty są w dzisiejszej sile nabywczej. Proporcje portfela wracają do ustawionych co miesiąc.
To samo ziarno daje te same ciągi miesięcy co `blockBootstrapPLN.ts`.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HISTORIA_PLN = json.loads((Path(__file__).with_name("historia_pln.json")).read_text(encoding="utf-8"))
KLASY = ("akcje", "obligacje", "zloto", "gotowka")
_M = 0xFFFFFFFF


def _wymagaj(warunek: bool, opis: str) -> None:
    if not warunek:
        raise ValueError(opis)


def _generator(seed: int):
    """mulberry32: te same liczby co w TypeScripcie."""
    a = seed & _M
    while True:
        a = (a + 0x6D2B79F5) & _M
        t = ((a ^ (a >> 15)) * (a | 1)) & _M
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & _M)) & _M
        yield ((t ^ (t >> 14)) & _M) / 4294967296


def _percentyl(x: list, p: float) -> float:
    i = (len(x) - 1) * p
    d = math.floor(i)
    return x[d] + (x[min(d + 1, len(x) - 1)] - x[d]) * (i - d)


def _miesiac(od: str, o: int) -> str:
    m = int(od[:4]) * 12 + int(od[5:]) - 1 + o
    return f"{m // 12}-{m % 12 + 1:02d}"


def _mnozniki(d: dict, h: dict) -> list:
    """Realny mnożnik portfela w każdym miesiącu historii."""
    _wymagaj(set(d["udzialy"]) <= set(KLASY), "udziały: akcje, obligacje, zloto, gotowka")
    u, koszt = [d["udzialy"].get(k, 0) for k in KLASY], d.get("koszt", 0)
    suma = sum(u)
    _wymagaj(min(u) >= 0 and suma > 0, "udziały nie mogą być ujemne, a ich suma musi być większa od zera")
    _wymagaj(0 <= koszt < 1, "koszt to ułamek od 0 do 1")
    wagi = [(x / suma, h["zwroty"][k]) for x, k in zip(u, KLASY)]
    return [(1 + sum(w * z[m] for w, z in wagi)) / (1 + c) * (1 - koszt / 12) for m, c in enumerate(h["inflacja"])]


def _calkowita(x, od: int, do: int) -> bool:
    return isinstance(x, int) and od <= x <= do


def block_bootstrap_pln(d: dict, h: dict = HISTORIA_PLN) -> dict:
    """Pasma P10-P90 na koniec każdego roku, szansa straty po inflacji i spadki od szczytu. Pola wejścia i wyniku jak w TypeScripcie."""
    lata, start, wplata = d["lata"], d.get("start", 0), d.get("wplata_mies", 0)
    blok, sciezek, seed = d.get("blok", 12), d.get("sciezek", 5000), d.get("seed", 2027)
    _wymagaj(_calkowita(lata, 1, 80), "lata: od 1 do 80")
    _wymagaj(_calkowita(blok, 1, 120), "blok: od 1 do 120 miesięcy")
    _wymagaj(_calkowita(sciezek, 100, 100_000), "sciezek: od 100 do 100000")
    _wymagaj(_calkowita(seed, 0, _M), "seed: liczba całkowita od 0 do 4294967295")
    _wymagaj(start >= 0 and (start > 0 or wplata > 0), "podaj kwotę na start albo wpłatę")
    q, n, los = _mnozniki(d, h), lata * 12, _generator(seed)
    ile, doplata, wyplata = len(q), max(wplata, 0), max(-wplata, 0)
    podwojne = q + q * (blok // ile + 1)            # blok zawijany na początek historii to zwykły wycinek
    konce, spadki, puste = [[] for _ in range(lata)], [], 0
    for _ in range(sciezek):
        ciag: list = []
        while len(ciag) < n:
            k = math.floor(next(los) * ile)
            ciag += podwojne[k:k + blok]
        pula, brak, indeks, szczyt, spadek = start, False, 1.0, 1.0, 0.0
        for m in range(n):
            x = ciag[m]
            if wyplata:
                pula -= wyplata
                if pula < 0:
                    pula, brak = 0.0, True
            pula = pula * x + doplata
            indeks *= x
            if indeks > szczyt:
                szczyt = indeks
            elif indeks < szczyt * (1 + spadek):
                spadek = indeks / szczyt - 1
            if m % 12 == 11:
                konce[m // 12].append(pula)
        puste += brak
        spadki.append(spadek)
    wplacone = start + doplata * n
    ponizej = sum(x < wplacone for x in konce[-1])
    for t in konce:
        t.sort()
    spadki.sort()
    indeks = szczyt = 1.0
    od_szczytu, spadek, od, dno = -1, 0.0, 0, 0
    for m, x in enumerate(q):
        indeks *= x
        if indeks > szczyt:
            szczyt, od_szczytu = indeks, m
        elif indeks / szczyt - 1 < spadek:
            spadek, od, dno = indeks / szczyt - 1, od_szczytu, m
    return {**{f"p{c}": [_percentyl(t, c / 100) for t in konce] for c in (10, 25, 50, 75, 90)}, "wplacone": wplacone,
            "strata_realna": None if wyplata else ponizej / sciezek, "zabraklo": puste / sciezek if wyplata else None,
            "spadek_typowy": _percentyl(spadki, 0.5), "spadek_trudny": _percentyl(spadki, 0.1),
            "spadek_w_historii": spadek, "szczyt_w_historii": _miesiac(h["od"], od), "dno_w_historii": _miesiac(h["od"], dno)}


def korelacje_pln(d: dict | None = None, h: dict = HISTORIA_PLN) -> dict:
    """Jak klasy aktywów chodziły razem: korelacja realnych zwrotów z nakładających się okien (`okno` miesięcy, domyślnie 12)."""
    okno = (d or {}).get("okno", 12)
    _wymagaj(_calkowita(okno, 1, 60), "okno: od 1 do 60 miesięcy")
    z = {}
    for k in KLASY:
        r = [(1 + a) / (1 + c) for a, c in zip(h["zwroty"][k], h["inflacja"])]
        x = [math.prod(r[i:i + okno]) - 1 for i in range(len(r) - okno + 1)]
        sr = sum(x) / len(x)
        z[k] = [v - sr for v in x]

    def kor(a, b):
        return sum(x * y for x, y in zip(a, b)) / math.sqrt(sum(x * x for x in a) * sum(y * y for y in b))
    return {f"{a}_{b}": kor(z[a], z[b]) for i, a in enumerate(KLASY) for b in KLASY[i + 1:]}
