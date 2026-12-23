"""Tło z badań urzędowych: majątek gospodarstw domowych w Polsce (2016 r.) i Polska na tle krajów Unii (Eurostat)."""
from __future__ import annotations

import json
from pathlib import Path

DANE = Path(__file__).with_name("dane")
MAJATEK = json.loads((DANE / "majatek_netto_2016.json").read_text(encoding="utf-8"))
UE = json.loads((DANE / "eurostat_polska_ue_2005_2025.json").read_text(encoding="utf-8"))
_HISTORIA = json.loads((DANE / "bootstrap_pln_1995_2026.json").read_text(encoding="utf-8"))
DECYLE = [1000 * x["polska_tys_zl"] for x in MAJATEK["decyle_majatku_netto"]]
CENY_STAN = _HISTORIA["do"]
KRAJE = {**{k: v for k, v in UE["kraje_nazwy"].items() if k != "EU27_2020"}, "UE": UE["kraje_nazwy"]["EU27_2020"]}


def ceny_od_badania() -> float:
    """O ile wzrosły ceny (GUS) od października 2016 r., środka badania."""
    rok, mies = map(int, _HISTORIA["od"].split("-"))
    x = 1.0
    for v in _HISTORIA["inflacja"][(2016 - rok) * 12 + 11 - mies:]:
        x *= 1 + v
    return x


def percentyl(kwota: float) -> tuple:
    """(część gospodarstw z mniejszym majątkiem, czy to tylko granica). Skrajne 10% badania nie ma progów."""
    punkty = list(zip(DECYLE, (0.1 * i for i in range(1, 10))))
    if kwota < DECYLE[0]:
        return 0.1, True
    if kwota > DECYLE[-1]:
        return 0.9, True
    for (a, pa), (b, pb) in zip(punkty, punkty[1:]):
        if a <= kwota <= b:
            return pa + (pb - pa) * (kwota - a) / (b - a), False
    raise AssertionError


def porownaj_ue(wskaznik: str, kraje: list) -> dict:
    w = UE["wskazniki"][wskaznik]
    pl = w["kraje"]["PL"]
    wynik = {}
    for k in ["PL", *[k for k in kraje if k != "PL"]]:
        s = w["kraje"]["EU27_2020" if k == "UE" else k]
        lata = sorted(s)
        wspolne = [r for r in lata if r in pl]
        ost = wspolne[-1]
        d = {"nazwa": KRAJE[k], "ostatni_rok": int(ost), "ostatnia_wartosc": s[ost], "pierwszy_rok": int(lata[0]), "pierwsza_wartosc": s[lata[0]],
             "zmiana": s[ost] - s[lata[0]], "seria": {int(r): s[r] for r in lata}}
        if k != "PL":
            d["polska_minus_kraj"] = pl[ost] - s[ost]
            d["polska_minus_kraj_na_poczatku"] = pl[wspolne[0]] - s[wspolne[0]]
            d["lata_z_polska_wyzej"] = [int(r) for r in wspolne if pl[r] > s[r]]
        wynik[k] = d
    return {"opis": w["opis_wskaznika"], "jednostka": w["jednostka"], "kraje": wynik,
            "zmiany_metody_i_dane_wstepne": {k.replace("EU27_2020", "UE"): v for k, v in w.get("flagi_eurostatu", {}).items() if k.replace("EU27_2020", "UE").split()[0] in wynik}}
