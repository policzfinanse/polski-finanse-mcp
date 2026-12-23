"""Własna firma czy spółka z o.o. w 2027 roku: skala, liniowy, ryczałt, zwykły CIT i estoński CIT przy tym samym przychodzie.

Właściciel wypłaca ze spółki tylko dywidendę. Estoński CIT nalicza się od wypłaconej dywidendy, więc zysk musi wystarczyć na dywidendę i ten podatek.
"""
from __future__ import annotations

from . import oki, uop_jdg

NAZWY = {"skala": "JDG skala 12/32%", "liniowy": "JDG liniowy 19%", "ryczalt": "JDG ryczałt", "cit": "spółka z o.o., zwykły CIT", "estonski": "spółka z o.o., estoński CIT"}


def skladki_wspolnika(wspolnicy: str) -> float:
    """Jedyny wspólnik: pełny ZUS bez ulg na start i zdrowotna 9% od średniej płacy z IV kwartału. Przy kilku wspólnikach: zero."""
    if wspolnicy == "kilku":
        return 0.0
    return sum(uop_jdg.skladki_jdg("duzy")) + 12 * oki.SKLADKA_ZDROWOTNA * oki.SREDNIA_IV_KW_2026


def danina(dochod: float) -> float:
    return max(dochod - oki.DANINA_PROG, 0.0) * oki.DANINA_STAWKA


def jdg(forma: str, przychod: float, koszty: float, zus: str, stawka: float, potrzeba: float) -> dict | None:
    if forma == "ryczalt" and przychod > oki.LIMIT_2_MLN_EUR_2027:
        return None
    x = uop_jdg.rok_jdg(forma, przychod, koszty, zus, stawka)
    d = 0.0
    if forma != "ryczalt":
        d = danina(przychod - koszty - x["spoleczne"] - (min(x["zdrowotna"], oki.LIMIT_ZDROWOTNEJ_LINIOWY_2027) if forma == "liniowy" else 0.0))
    netto = x["netto"] - d
    return {"podatki": x["spoleczne"] + x["zdrowotna"] + x["pit"] + d, "majatek": netto, "po_wyplacie": netto, "zostaje": max(netto - potrzeba, 0.0), "brak": max(potrzeba - netto, 0.0)}


def spolka(rodzaj: str, przychod: float, koszty: float, skladki: float, potrzeba: float) -> dict:
    """Z 1 zł dywidendy: `na_reke` zł w kieszeni. Z zysku schodzi `z_zysku` zł na każdą złotówkę dywidendy."""
    maly, zysk = przychod <= oki.LIMIT_2_MLN_EUR_2027, przychod - koszty
    if rodzaj == "cit":
        cit = (oki.CIT_MALY if maly else oki.CIT) * max(zysk, 0.0)
        do_podzialu, z_zysku, na_reke = zysk - cit, 1.0, 1 - oki.BELKA
    else:
        r, odliczenie = (oki.ESTONSKI_MALY, oki.ESTONSKI_ODLICZENIE_MALY) if maly else (oki.ESTONSKI, oki.ESTONSKI_ODLICZENIE)
        cit, do_podzialu, z_zysku, na_reke = 0.0, zysk, 1 + r, 1 - oki.BELKA + odliczenie * r
    najwiecej = max(do_podzialu, 0.0) / z_zysku
    dywidenda = min((potrzeba + skladki) / na_reke, najwiecej)
    podatek_spolki, pit = cit + dywidenda * (z_zysku - 1), dywidenda * (1 - na_reke)
    zostaje = do_podzialu - dywidenda * z_zysku
    return {"podatek_spolki": podatek_spolki, "podatek_od_dywidendy": pit, "podatki": podatek_spolki + pit + skladki, "dywidenda": dywidenda, "zostaje": zostaje,
            "majatek": dywidenda * na_reke - skladki + zostaje, "po_wyplacie": najwiecej * na_reke + min(do_podzialu, 0.0) - skladki,
            "brak": max(potrzeba + skladki - dywidenda * na_reke, 0.0)}


def porownaj(przychod: float, koszty: float, na_zycie_mies: float, zus: str = "duzy", stawka: float = 0.12, wspolnicy: str = "jeden", ksiegowosc_mies: float = 1200.0) -> dict:
    potrzeba, skladki = 12 * na_zycie_mies, skladki_wspolnika(wspolnicy)
    w = {f: jdg(f, przychod, koszty, zus, stawka, potrzeba) for f in uop_jdg.FORMY}
    w |= {r: spolka(r, przychod, koszty + 12 * ksiegowosc_mies, skladki, potrzeba) for r in ("cit", "estonski")}
    sa = [k for k in w if w[k]]
    return {"warianty": w, "skladki_wspolnika": skladki, "najlepsza_teraz": max(sa, key=lambda k: w[k]["majatek"]), "najlepsza_po_wyplacie": max(sa, key=lambda k: w[k]["po_wyplacie"])}
