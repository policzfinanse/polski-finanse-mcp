"""Wzorzec dla `block_bootstrap_pln` i `korelacje_pln`, liczony inną drogą niż pakiety: saldo ze wzoru na indeks portfela, a nie miesiąc po miesiącu."""
from __future__ import annotations

import ctypes
import json
import statistics
from bisect import bisect_left
from itertools import accumulate
from operator import mul
from pathlib import Path

H = json.loads((Path(__file__).resolve().parents[1] / "src/finanse_pl_mcp/dane/bootstrap_pln_1995_2026.json").read_text(encoding="utf-8"))
KLASY = ("akcje", "obligacje", "zloto", "gotowka")
u32 = lambda x: ctypes.c_uint32(x).value      # noqa: E731


def losy(seed: int):
    for i in range(1, 1 << 62):
        a = u32(seed + i * 0x6D2B79F5)
        t = u32((a ^ a >> 15) * (a | 1))
        t = u32(t ^ u32(t + u32((t ^ t >> 7) * (t | 61))))
        yield (t ^ t >> 14) / 2 ** 32


def kwantyl(x: list, p: float) -> float:
    return statistics.quantiles(x, n=100, method="inclusive")[round(p * 100) - 1]


def bootstrap(udzialy, lata, start=0, wplata_mies=0, koszt=0, blok=12, sciezek=5000, seed=2027) -> dict:
    suma, N, n = sum(udzialy.values()), len(H["inflacja"]), 12 * lata
    q = [sum(w / suma * (1 + H["zwroty"][k][m]) for k, w in udzialy.items()) / (1 + H["inflacja"][m]) * (1 - koszt / 12) for m in range(N)]
    los, konce, spadki, puste = losy(seed), [], [], 0
    for _ in range(sciezek):
        starty = [int(next(los) * N) for _ in range(-(-n // blok))]
        ind = list(accumulate((q[(starty[m // blok] + m % blok) % N] for m in range(n)), mul, initial=1.0))
        w, wp = max(-wplata_mies, 0), max(wplata_mies, 0)
        # wypłata na początku miesiąca j kosztuje dziś w / ind[j-1]; wpłata na końcu miesiąca j to wp / ind[j]
        dzis = list(accumulate((wp / ind[j] - w / ind[j - 1] for j in range(1, n + 1)), initial=float(start)))
        pusty = bool(w) and min(dzis) < 0
        kiedy = next((j for j, x in enumerate(dzis) if x < 0), n + 1) if w else n + 1
        puste += pusty
        konce.append([ind[r] * dzis[r] if r < kiedy else 0.0 for r in range(12, n + 1, 12)])
        spadki.append(min(i / s for i, s in zip(ind, accumulate(ind, max))) - 1)
    kol = [sorted(x) for x in zip(*konce)]
    wplacone = start + max(wplata_mies, 0) * n
    ind = list(accumulate(q, mul, initial=1.0))
    szczyty = list(accumulate(ind, max))
    d = min(range(N + 1), key=lambda i: ind[i] / szczyty[i])
    mies = lambda i: f"{(z := int(H['od'][:4]) * 12 + int(H['od'][5:]) - 2 + i) // 12}-{z % 12 + 1:02d}"      # noqa: E731
    return {**{f"p{c}": [kwantyl(x, c / 100) for x in kol] for c in (10, 25, 50, 75, 90)}, "wplacone": wplacone,
            "strata_realna": None if wplata_mies < 0 else bisect_left(kol[-1], wplacone) / sciezek, "zabraklo": puste / sciezek if wplata_mies < 0 else None,
            "spadek_typowy": kwantyl(spadki, 0.5), "spadek_trudny": kwantyl(spadki, 0.1), "spadek_w_historii": ind[d] / szczyty[d] - 1,
            "szczyt_w_historii": mies(ind.index(szczyty[d])), "dno_w_historii": mies(d)}


def korelacje(okno=12) -> dict:
    ceny = {k: list(accumulate(((1 + a) / (1 + c) for a, c in zip(H["zwroty"][k], H["inflacja"])), mul, initial=1.0)) for k in KLASY}
    r = {k: [b / a for a, b in zip(v, v[okno:])] for k, v in ceny.items()}
    return {f"{a}_{b}": statistics.correlation(r[a], r[b]) for i, a in enumerate(KLASY) for b in KLASY[i + 1:]}
