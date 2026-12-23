"""Kiedy wynik się odwraca: wartość jednego założenia, przy której dwa wybory dają tyle samo."""
from __future__ import annotations


def szukaj(roznica, siatka: list, dokladnosc: float = 1e-9) -> list:
    """Miejsca zmiany znaku `roznica(x)` między punktami rosnącej siatki. Zero w punkcie siatki nie jest zmianą, jeśli znak po nim zostaje."""
    progi, x0, poprzedni = [], None, 0
    for x in siatka:
        r = roznica(x)
        znak = 0 if abs(r) < 1e-6 else (1 if r > 0 else -1)
        if znak and poprzedni and znak != poprzedni:
            lo, hi = x0, x
            while hi - lo > dokladnosc * max(1.0, abs(hi)):
                s = (lo + hi) / 2
                if s in (lo, hi):
                    break
                if (roznica(s) > 0) == (poprzedni > 0):
                    lo = s
                else:
                    hi = s
            progi.append({"prog": hi, "przed": poprzedni, "po": znak})
        if znak:
            x0, poprzedni = x, znak
    return progi


def rowno(od: float, do: float, ile: int) -> list:
    return [od + (do - od) * i / ile for i in range(ile + 1)]


def ilorazowo(od: float, do: float, ile: int) -> list:
    return [od * (do / od) ** (i / ile) for i in range(ile + 1)]
