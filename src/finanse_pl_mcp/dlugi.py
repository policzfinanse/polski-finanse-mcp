"""Kilka długów naraz: lawina (najpierw najdroższy) i kula śnieżna (najpierw najmniejszy) przy tej samej kwocie co miesiąc.

Rachunek w całych groszach i ułamkach zwykłych. Co miesiąc: odsetki do grosza, raty, a reszta kwoty na pierwszy dług z kolejki. Rata spłaconego
długu idzie na następny. Kolejność ustalona na starcie.
"""
from __future__ import annotations

from fractions import Fraction

MAKS_MIESIECY = 600


def _gr(zl: float) -> int:
    return int(Fraction(str(zl)) * 100 + Fraction(1, 2))


def splacaj(dlugi: list, budzet: int, kolejka: list) -> dict | None:
    """`budzet`: grosze co miesiąc. Pusta kolejka = same raty, nic się nie przenosi. None = po 50 latach dług dalej jest."""
    saldo, raty = [_gr(d["saldo"]) for d in dlugi], [_gr(d["rata"]) for d in dlugi]
    stopy = [Fraction(str(d["oprocentowanie"])) / 12 for d in dlugi]
    konce, odsetki = [0] * len(dlugi), 0
    for m in range(1, MAKS_MIESIECY + 1):
        pula = budzet
        for i, s in enumerate(saldo):
            if s:
                o = int(s * stopy[i] + Fraction(1, 2))
                w = min(raty[i], s + o)
                saldo[i], odsetki, pula = s + o - w, odsetki + o, pula - w
        for i in kolejka:
            w = min(saldo[i], pula)
            saldo[i], pula = saldo[i] - w, pula - w
        konce = [k or (0 if s else m) for k, s in zip(konce, saldo)]
        if not any(saldo):
            return {"miesiecy": m, "odsetki": odsetki / 100, "konce": konce}
    return None


def porownaj(dlugi: list, doplata: float) -> dict:
    nr = range(len(dlugi))
    budzet = sum(_gr(d["rata"]) for d in dlugi) + _gr(doplata)
    lawina = sorted(nr, key=lambda i: (-dlugi[i]["oprocentowanie"], dlugi[i]["saldo"]))
    kula = sorted(nr, key=lambda i: (dlugi[i]["saldo"], -dlugi[i]["oprocentowanie"]))
    return {"budzet": budzet / 100, "raty": splacaj(dlugi, budzet, []), "lawina": splacaj(dlugi, budzet, lawina), "kula": splacaj(dlugi, budzet, kula),
            "kolejnosc_lawina": lawina, "kolejnosc_kula": kula}
