"""Pensja kontra ceny (GUS, od 1995 r.) i cena zakupu w godzinach pracy razem z dojazdami."""
from __future__ import annotations

import json
import math
from pathlib import Path

D = json.loads((Path(__file__).with_name("dane") / "ceny_gus_1995_2026.json").read_text(encoding="utf-8"))
OD_ROKU, DO = int(D["od"][:4]), D["do"]
OSTATNI = len(D["mm"]) - 1
TYGODNI_W_MIESIACU, DNI_W_TYGODNIU, GODZINY_ETATU = 52 / 12, 5, 168
LATA_WZROSTU, ZYSK_REALNY = 15, 0.05


def mnoznik_cen(rok: int, miesiac: int) -> float:
    """Ile razy droższe są zakupy: pełne lata ze wskaźnika rok do roku, reszta z miesięcznych (sam łańcuch miesięczny myli się o zaokrąglenia)."""
    i = 12 * (rok - OD_ROKU) + miesiac - 1
    if not 0 <= i < OSTATNI:
        raise ValueError(f"`rok_od` i `miesiac_od`: od {D['od']} do miesiąca przed {DO}")
    lata = (OSTATNI - i) // 12
    skoki = [D["rr"][i + 12 * k] for k in range(1, lata + 1)] + D["mm"][i + 12 * lata + 1:]
    return math.prod(1 + x / 100 for x in skoki)


def policz(rok: int, miesiac: int, wtedy: float, dzis: float) -> dict:
    m = mnoznik_cen(rok, miesiac)
    return {"ceny_wzrosly": m - 1, "potrzeba_dzis": m * wtedy, "zmiana_po_inflacji": dzis / (m * wtedy) - 1, "roznica_mies": dzis - m * wtedy,
            "zmiana_na_przelewie": dzis / wtedy - 1}


def godzina(netto: float, godziny_tyg: float, dojazd_min: float, koszty_mies: float, cena: float) -> dict:
    dojazdy = dojazd_min * DNI_W_TYGODNIU * TYGODNI_W_MIESIACU / 60
    czas, zostaje = godziny_tyg * TYGODNI_W_MIESIACU + dojazdy, netto - koszty_mies
    if zostaje <= 0:
        raise ValueError("koszty pracy są nie mniejsze niż pensja, więc godzina pracy nic nie przynosi")
    mies = cena / zostaje
    return {"zwykla_stawka": netto / GODZINY_ETATU, "prawdziwa_stawka": zostaje / czas, "godzin_w_miesiacu": czas, "w_tym_dojazdy": dojazdy,
            "zakup_godzin": mies * czas, "zakup_dni": mies * DNI_W_TYGODNIU * TYGODNI_W_MIESIACU, "zakup_miesiecy": mies,
            "warte_za_15_lat": cena * (1 + ZYSK_REALNY) ** LATA_WZROSTU}
