"""Ryzyko kolejności zwrotów: te same stopy zwrotu w innej kolejności i cztery sposoby wypłacania pieniędzy na emeryturze.

Kwoty realne (po inflacji), wypłata na początku roku. Akcje: realny zwrot S&P 500 z emerytura.py (USA, w dolarach) albo stopy podane
przez użytkownika. Obligacje w buforze: stały zwrot realny (założenie). Bez podatku i opłat.
"""
from __future__ import annotations

from . import emerytura

STRATEGIE = ("same_akcje", "bufor_obligacji", "staly_podzial", "pasmo_wyplat")
PASMO = 0.15


def _wynik(v: float, pusty: int | None, wyplaty: list) -> dict:
    return {"koniec": v, "pieniadze_skonczyly_sie_w_roku": pusty, "najnizsza_wyplata_rok": min(wyplaty), "suma_wyplat": sum(wyplaty)}


def symuluj(strategia: str, zwroty: list, kapital: float, wyplata: float, lat_bufora: int = 3, zwrot_obligacji: float = 0.02) -> dict:
    """`wyplata`: kwota roczna. Bufor płaci po roku spadku akcji, a po roku wzrostu jest uzupełniany z akcji."""
    bufor = min(lat_bufora * wyplata, kapital) if strategia in ("bufor_obligacji", "staly_podzial") else 0.0
    akcje, udzial_o, stopa = kapital - bufor, bufor / kapital, wyplata / kapital
    pusty, wyplaty, poprzedni = None, [], 0.0
    for i, r in enumerate(zwroty, 1):
        w = wyplata
        if strategia == "pasmo_wyplat":
            w = min(max(stopa * akcje, (1 - PASMO) * wyplata), (1 + PASMO) * wyplata)
        razem = akcje + bufor
        if razem < w - 1e-9 * kapital:
            pusty = pusty or i
            w = razem
        if strategia == "staly_podzial":
            reszta = razem - w
            akcje, bufor = reszta * (1 - udzial_o), reszta * udzial_o
        elif strategia == "bufor_obligacji":
            if poprzedni < 0:
                z_bufora = min(w, bufor)
                bufor, akcje = bufor - z_bufora, akcje - (w - z_bufora)
            else:
                z_akcji = min(w, akcje)
                akcje, bufor = akcje - z_akcji, bufor - (w - z_akcji)
                if poprzedni > 0:
                    dolej = min(max(lat_bufora * wyplata - bufor, 0.0), akcje)
                    akcje, bufor = akcje - dolej, bufor + dolej
        else:
            akcje -= w
        wyplaty.append(w)
        akcje, bufor, poprzedni = max(akcje, 0.0) * (1 + r), max(bufor, 0.0) * (1 + zwrot_obligacji), r
    return _wynik(akcje + bufor, pusty, wyplaty)


def porownaj(zwroty: list, kapital: float, wyplata: float, lat_bufora: int, zwrot_obligacji: float) -> dict:
    return {s: {"w_tej_kolejnosci": symuluj(s, zwroty, kapital, wyplata, lat_bufora, zwrot_obligacji),
                "w_odwrotnej_kolejnosci": symuluj(s, zwroty[::-1], kapital, wyplata, lat_bufora, zwrot_obligacji)} for s in STRATEGIE}


def okna(lata: int, kapital: float, wyplata: float, lat_bufora: int, zwrot_obligacji: float) -> dict:
    """Wszystkie starty z historii USA: ile razy pieniądze wystarczyły i najgorszy rok startu."""
    m = emerytura.realne_usa(1.0)
    starty = [r for r in m if r + lata - 1 <= max(m)]
    d = {}
    for s in STRATEGIE:
        w = {r: symuluj(s, [m[r + k] for k in range(lata)], kapital, wyplata, lat_bufora, zwrot_obligacji) for r in starty}
        ok = sum(x["pieniadze_skonczyly_sie_w_roku"] is None for x in w.values())
        # najgorszy start: najwcześniejszy brak pieniędzy, a przy remisie najmniej na koniec
        zly = min(w, key=lambda r: (w[r]["pieniadze_skonczyly_sie_w_roku"] or lata + 1, w[r]["koniec"]))
        d[s] = {"okien": len(starty), "wystarczylo": ok, "wystarczylo_proc": 100 * ok / len(starty), "najgorszy_rok_startu": zly,
                "wtedy_koniec": w[zly]["koniec"], "wtedy_pieniadze_skonczyly_sie_w_roku": w[zly]["pieniadze_skonczyly_sie_w_roku"]}
    return d
