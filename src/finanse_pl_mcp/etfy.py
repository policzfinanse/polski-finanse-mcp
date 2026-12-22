"""Katalog 50 ETF-ów dla polskiego inwestora (41 UCITS + 9 BETA ETF z GPW) i ich porównanie.

Dane: dane/etfy_2026_12.json, każdy fundusz ze źródłem i datą odczytu. Wzór kosztu jak w porównywarce na
policzfinanse.pl: TER + szacunek podatku u źródła (WHT) od dywidend, którego fundusz nie odzyskuje:
dywidenda netto × WHT / (1 − WHT), czyli 15% dla Irlandii i 30% dla Luksemburga, z uproszczeniem, że cała dywidenda jest
z USA. Szacunek podajemy tylko dla funduszy „cały świat” i „USA”, które fizycznie kupują akcje.
"""
from __future__ import annotations

import json
from pathlib import Path

from .aktywa import _norm
from .oki import BELKA

DANE = json.loads((Path(__file__).resolve().parent / "dane" / "etfy_2026_12.json").read_text(encoding="utf-8"))
ETFY = DANE["etfy"]
WHT = {"IE": 0.15, "LU": 0.30}
RYNKI = tuple(DANE["rynki"])
_SZUKAJ = {e["isin"]: f" {_norm(' '.join([e['ticker'], *e['inne'], e['isin'], e['nazwa'], e['indeks'], DANE['rynki'][e['rynek']]]))} "
           for e in ETFY}


def szac_wht(e: dict) -> float | None:
    s = WHT.get(e["domicyl"])
    if s is None or e["dywidenda"] is None or e["replikacja"] != "fizyczna" or e["rynek"] not in ("swiat", "usa"):
        return None
    return e["dywidenda"] * s / (1 - s)


def koszt_roczny(e: dict) -> float:
    return e["ter"] + (szac_wht(e) or 0.0)


def znajdz(oznaczenie: str) -> dict | None:
    q = oznaczenie.strip().upper()
    return next((e for e in ETFY if q in (e["ticker"], e["isin"], *e["inne"])), None)


def filtruj(szukaj: str = "", rynek: str | None = None, polityka: str | None = None, oki: str | None = None,
            ter_max: float | None = None) -> list:
    slowa = _norm(szukaj).split()
    return [e for e in ETFY
            if all(s in _SZUKAJ[e["isin"]] for s in slowa) and (rynek is None or e["rynek"] == rynek)
            and (polityka is None or e["polityka"] == polityka) and (oki is None or e["oki"] == oki)
            and (ter_max is None or e["ter"] <= ter_max + 1e-12)]


def wiersz(e: dict, kwota: float, lata: int, stopa: float) -> dict:
    """Koszt w złotych: ten sam portfel bez opłat minus portfel, który co roku oddaje koszt roczny."""
    k = koszt_roczny(e)
    wht = szac_wht(e)
    brutto = kwota * (1 + stopa) ** lata
    belka_dyw = BELKA * e["dywidenda"] if e["polityka"] == "Dist" and e["dywidenda"] is not None else None
    return {"ticker": e["ticker"], "inne_tickery": e["inne"], "nazwa": e["nazwa"], "isin": e["isin"], "indeks": e["indeks"],
            "rynek": DANE["rynki"][e["rynek"]], "ter": e["ter"], "wht_szacunek": wht, "koszt_roczny": k,
            "polityka": e["polityka"], "polityka_sprawdzona": e["polityka_pewna"], "replikacja": e["replikacja"],
            "domicyl": e["domicyl"], "waluta_funduszu": e["waluta"], "zabezpieczenie_walutowe": e["hedged"],
            "status_oki_2027": e["oki"], "belka_od_dywidend_rocznie_zwykle_konto": belka_dyw,
            "koszt_w_zl_po_latach": brutto * (1 - (1 - k) ** lata), "zrodlo": e["zrodlo"], "odczyt": e["odczyt"]}


def problemy() -> list:
    """Kontrola danych (pusta lista = spójne): ISIN z cyfrą kontrolną, unikalność, zakres TER, źródło."""
    p, widziane = [], set()
    for e in ETFY:
        for k in (e["ticker"], e["isin"], *e["inne"]):
            if k in widziane:
                p.append(f"{k}: powtórzone oznaczenie")
            widziane.add(k)
        if not isin_ok(e["isin"]) or e["isin"][:2] != e["domicyl"]:
            p.append(f"{e['ticker']}: ISIN {e['isin']}")
        if not 0 < e["ter"] < 0.02:
            p.append(f"{e['ticker']}: TER {e['ter']}")
        if not e["zrodlo"].startswith("https://") or not e["odczyt"]:
            p.append(f"{e['ticker']}: brak źródła albo daty")
        if e["domicyl"] != "PL" and e["oki"] != "bez zwolnienia":
            p.append(f"{e['ticker']}: zagraniczny ETF bez zwolnienia na OKI")
    return p


def isin_ok(isin: str) -> bool:
    if len(isin) != 12 or not isin.isalnum():
        return False
    cyfry = "".join(str(int(z, 36)) for z in isin)
    suma = 0
    for i, z in enumerate(reversed(cyfry)):
        x = int(z) * (2 if i % 2 else 1)
        suma += x // 10 + x % 10
    return suma % 10 == 0
