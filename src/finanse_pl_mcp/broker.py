"""Koszt zakupu u brokera na IKE, IKZE i OKI: prowizja z jej minimum, przewalutowanie i opłata za prowadzenie.

Prowizja = większa z kwot: kwota × stawka albo minimum. Przewalutowanie liczymy od całej kwoty i tylko na rynkach
zagranicznych. Stawki: dane/brokerzy_2027.json, każda z tabeli opłat albo strony samego brokera.
"""
from __future__ import annotations

import json
from pathlib import Path

DANE = json.loads((Path(__file__).resolve().parent / "dane" / "brokerzy_2027.json").read_text(encoding="utf-8"))
KONTA = ("IKE", "IKZE", "OKI")
RYNKI = {"etf_gpw": "ETF z GPW", "akcje_gpw": "akcje z GPW", "etf_zagranica": "ETF z giełdy zagranicznej",
         "akcje_zagranica": "akcje z giełdy zagranicznej"}


def koszt(kwota: float, pct: float, min_zl: float, fx: float | None, prowadzenie: float | None, zakupow: int) -> dict:
    """Stawki w ułamkach. `fx` albo `prowadzenie` None = nieznane, wtedy sum z tym składnikiem nie podajemy."""
    prowizja = max(kwota * pct, min_zl)
    przew = None if fx is None else kwota * fx
    zakup = None if przew is None else prowizja + przew
    rok = None if zakup is None or prowadzenie is None else zakup * zakupow + prowadzenie
    return {"prowizja": prowizja, "dziala_minimum": min_zl > kwota * pct, "przewalutowanie": przew, "koszt_zakupu": zakup,
            "koszt_zakupu_ulamek": None if zakup is None else zakup / kwota,
            "minimum_przestaje_dzialac_od_kwoty": min_zl / pct if pct > 0 and min_zl > 0 else None,
            "oplata_za_prowadzenie_rocznie": prowadzenie, "koszt_roczny": rok,
            "koszt_roczny_ulamek_wplat": None if rok is None else rok / (kwota * zakupow)}


def policz(kwota: float, konto: str, rynek: str, zakupow: int = 12, fx_zalozone: float | None = None,
           wlasny: dict | None = None) -> tuple:
    """Zwraca (policzeni, bez kompletu danych). Policzeni: od najniższego kosztu rocznego."""
    zagranica = rynek.endswith("_zagranica")
    wiersze, braki = [], []
    for b in DANE["brokerzy"]:
        oki = konto == "OKI"
        s = (b.get("rynki_oki", b["rynki"]) if oki else b["rynki"])[rynek]
        if konto not in b["konta"] or s is None:
            continue
        znane = b["przewalutowanie_pct"]
        fx = 0.0 if not zagranica else znane / 100 if znane is not None else fx_zalozone
        prow = b.get("prowadzenie_oki_rok_zl", b["prowadzenie_rok_zl"]) if oki else b["prowadzenie_rok_zl"]
        promocja = bool(b.get("promocja_do")) and not oki and (rynek.startswith("etf_") or rynek in b["po_promocji"])
        po = b.get("po_promocji", {}).get(rynek) if promocja else None
        w = {"broker": b["nazwa"], **koszt(kwota, s["pct"] / 100, s["min_zl"], fx, prow, zakupow),
             "promocja_do": b["promocja_do"] if promocja else None,
             "koszt_roczny_po_promocji": koszt(kwota, po["pct"] / 100, po["min_zl"], fx, prow, zakupow)["koszt_roczny"] if po else None,
             "przewalutowanie_z_tabeli_brokera": not zagranica or znane is not None, "uwaga": b["uwaga"],
             "zrodla": b["zrodla"]}
        (wiersze if w["koszt_roczny"] is not None else braki).append(w)
    if wlasny:
        fx = (fx_zalozone or 0.0) if zagranica else 0.0
        wiersze.append({"broker": "Twój cennik", **koszt(kwota, wlasny["pct"], wlasny["min_zl"], fx, wlasny["prowadzenie"], zakupow),
                        "przewalutowanie_z_tabeli_brokera": False, "uwaga": "Stawki podane przez Ciebie.", "promocja_do": None, "koszt_roczny_po_promocji": None,
                        "zrodla": []})
    return sorted(wiersze, key=lambda x: (x["koszt_roczny"], x["broker"])), sorted(braki, key=lambda x: (x["prowizja"], x["broker"]))
