"""Ceny transakcyjne mieszkań w 17 miastach (NBP, badanie BaRN) w złotych, w średnich pensjach i po inflacji."""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

DANE = json.loads((Path(__file__).resolve().parent / "dane" / "mieszkania_nbp_2026_q3.json").read_text(encoding="utf-8"))
KWARTALY = DANE["kwartaly"]
MIASTA = tuple(DANE["miasta"])
RYNKI = ("wtorny", "pierwotny")


def normalizuj(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower().replace("ł", "l"))
    return " ".join(re.sub(r"[^a-z0-9+]+", " ", "".join(c for c in s if not unicodedata.combining(c))).split())


_PO_NAZWIE = {normalizuj(m): m for m in MIASTA}


def miasto(nazwa: str) -> str | None:
    return _PO_NAZWIE.get(normalizuj(nazwa))


def _procent(a: float, b: float) -> float:
    return (b / a - 1) * 100


def cena(m: str, rynek: str, i: int) -> float | None:
    return DANE["miasta"][m][rynek][i]


def zmiana(m: str, rynek: str, i: int, j: int) -> dict | None:
    """Zmiana ceny 1 m² między kwartałami i → j: w złotych i po inflacji (CPI)."""
    a, b = cena(m, rynek, i), cena(m, rynek, j)
    if a is None or b is None:
        return None
    c = DANE["cpi"]
    return {"od": KWARTALY[i], "cena_m2_wtedy_zl": a, "zmiana_proc": _procent(a, b),
            "zmiana_po_inflacji_proc": _procent(a * c[j] / c[i], b)}


def opis(m: str, rynek: str, metraz: float, od: str | None) -> dict:
    n = len(KWARTALY) - 1
    c, br, ne = cena(m, rynek, n), DANE["pensja_brutto"][n], DANE["pensja_netto"][n]
    pensje = [None if x is None else x * metraz / p for x, p in zip(DANE["miasta"][m][rynek], DANE["pensja_netto"])]
    pewne = [(v, KWARTALY[i]) for i, v in enumerate(pensje) if v is not None]
    zm = {"rok": zmiana(m, rynek, n - 4, n), "5 lat": zmiana(m, rynek, n - 20, n), "10 lat": zmiana(m, rynek, n - 40, n),
          "od początku danych": zmiana(m, rynek, 0, n)}
    if od is not None:
        zm["od wybranego kwartału"] = zmiana(m, rynek, KWARTALY.index(od), n)
    return {"miasto": m, "rynek": rynek, "kwartal": KWARTALY[n], "cena_m2_zl": c, "metraz_m2": metraz, "cena_mieszkania_zl": c * metraz,
            "pensji_brutto_na_m2": c / br, "pensji_netto_na_m2": c / ne,
            "pensji_brutto_na_mieszkanie": c * metraz / br, "pensji_netto_na_mieszkanie": c * metraz / ne,
            "lat_calej_pensji_netto": c * metraz / ne / 12,
            "najdrozej_w_pensjach_netto": dict(zip(("pensji", "kwartal"), max(pewne))),
            "najtaniej_w_pensjach_netto": dict(zip(("pensji", "kwartal"), min(pewne))), "zmiany": zm}


def ranking(rynek: str) -> list:
    n = len(KWARTALY) - 1
    return [{"miasto": m, "cena_m2_zl": cena(m, rynek, n), "zmiana_rok_proc": (zmiana(m, rynek, n - 4, n) or {}).get("zmiana_proc")}
            for m in sorted(MIASTA, key=lambda m: -(cena(m, rynek, n) or 0))]
