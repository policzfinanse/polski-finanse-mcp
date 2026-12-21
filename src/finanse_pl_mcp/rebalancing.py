"""Rebalancing bez sprzedawania i bez Belki.

Port 1:1 z kalkulatora #15 (projekt „Finanse po inżyniersku”, src/math/rebalancing.ts, stan 18.12.2026).
Nową dopłatę dzielimy tak, żeby najbardziej niedoważone składniki doszły do wspólnego poziomu („napełnianie wodą”):
po wpłacie każdy dokupiony składnik ma ten sam ułamek swojej wagi docelowej, a nic nie jest sprzedawane.
To minimalizuje największe niedoważenie. Kwoty zaokrąglamy do pełnych złotych metodą największych reszt,
więc suma zgadza się z dopłatą co do złotówki.
"""
from __future__ import annotations

import math


def zaokraglij(kwoty: list, suma: int) -> list:
    """Zaokrąglenie do pełnych złotych z zachowaniem sumy (metoda największych reszt)."""
    dol = [math.floor(x + 1e-9) for x in kwoty]
    reszta = suma - sum(dol)
    kolej = sorted(range(len(kwoty)), key=lambda i: -(kwoty[i] - math.floor(kwoty[i] + 1e-9)))
    k = 0
    while reszta > 0 and kolej:
        dol[kolej[k]] += 1
        reszta -= 1
        k = (k + 1) % len(kolej)
    return dol


def rebalancing(sklad: list, doplata: float) -> dict:
    """sklad: [{"nazwa", "waga" (dowolne jednostki, np. %), "wartosc" (zł)}]; doplata: zł."""
    if not sklad:
        raise ValueError("podaj co najmniej jeden składnik portfela")
    suma_wag = sum(max(0.0, float(x["waga"])) for x in sklad) or 1.0
    w = [max(0.0, float(x["waga"])) / suma_wag for x in sklad]
    v = [max(0.0, float(x["wartosc"])) for x in sklad]
    D = max(0, int(math.floor(float(doplata) + 0.5)))   # Math.round z JS dla liczb ≥ 0
    przed = sum(v)
    T = przed + D

    def brak(rho):
        return sum(max(0.0, rho * wi * T - v[i]) for i, wi in enumerate(w))

    surowe = [0.0] * len(w)
    if D > 0:
        if T <= 0:
            surowe = [wi * D for wi in w]
        else:
            lo, hi = 0.0, 1.0
            for _ in range(100):
                m = (lo + hi) / 2
                if brak(m) < D:
                    lo = m
                else:
                    hi = m
            surowe = [max(0.0, hi * wi * T - v[i]) for i, wi in enumerate(w)]
            s = sum(surowe)
            surowe = [x / s * D for x in surowe] if s > 0 else [wi * D for wi in w]
    wplaty = zaokraglij(surowe, D)
    po = [x + wplaty[i] for i, x in enumerate(v)]

    def udz(lista):
        s = sum(lista)
        return [x / s if s > 0 else 0.0 for x in lista]

    u_przed, u_po = udz(v), udz(po)
    odch_przed = [u - w[i] for i, u in enumerate(u_przed)]
    odch_po = [u - w[i] for i, u in enumerate(u_po)]
    potrzebne = 0.0
    for i, vi in enumerate(v):
        if vi > 0:
            potrzebne = max(potrzebne, vi / w[i] if w[i] > 0 else math.inf)
    brakuje = max(0, math.ceil(potrzebne - T - 1e-6)) if math.isfinite(potrzebne) else None
    pelny = [int(math.floor(wi * T - v[i] + 0.5)) for i, wi in enumerate(w)]
    return {
        "wplaty": wplaty, "udzial_przed": u_przed, "udzial_po": u_po, "odchylenie_przed": odch_przed,
        "odchylenie_po": odch_po, "max_odchylenie_przed": max([0.0] + [abs(x) for x in odch_przed]),
        "max_odchylenie_po": max([0.0] + [abs(x) for x in odch_po]),
        "brakuje_do_pelnego_wyrownania": brakuje, "pelny_rebalancing_ze_sprzedaza": pelny,
        "wagi_docelowe": w,
    }
