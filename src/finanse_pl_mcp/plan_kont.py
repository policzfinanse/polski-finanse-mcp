"""Kolejność wpłat: poduszka, PPK, IKZE, IKE, OKI, zwykłe konto, z oszczędnością podatkową w złotych.

Kolejność nie jest wpisana na sztywno: dla każdego konta liczymy, ile zostaje na rękę ze złotówki wpłaconej dziś po `lata`
latach, i sortujemy malejąco. Przy remisie (IKE i OKI w limicie: po 0% podatku) wygrywa IKE, bo jego limit przepada z
końcem roku. Potem roczna symulacja: wpłata na początku roku, limity z 2027 r. co roku te same (ZAŁOŻENIE).
"""
from __future__ import annotations

from . import oki
from .uop_jdg import pit_skala, rok_etatu

NAZWY = {"ikze": "IKZE", "ike": "IKE", "oki": "OKI", "zwykle": "zwykłe konto"}


def zwrot_pit(wplata: float, pit: float | None, pensja: float | None) -> float:
    """Ile PIT oddaje wpłata na IKZE: stała stawka albo dokładnie ze skali dla pensji na etacie."""
    if pit is not None:
        return pit * wplata
    e = rok_etatu(pensja)
    d = e["brutto"] - e["spoleczne"] - oki.KUP_ETAT_ROK
    return pit_skala(d) - pit_skala(d - wplata)


def mnozniki(lata: int, r: float, pit_efektywny: float, aktywa: str, cel: str, stawki: list) -> dict:
    """Na rękę z 1 zł wpłaconej dziś. IKE i IKZE tylko przy celu „emerytura” (wcześniej tracą ulgę)."""
    g = 1 + r
    m = {"oki": oki.oki_konto(1.0, r, lata, "inw" if aktywa == "etf_gpw" else "niekwal", stawki)["wartosc_koncowa"],
         "zwykle": oki.zwykle_konto_akum(1.0, r, lata)}
    if cel == "emerytura":
        m["ikze"] = g ** lata * (1 - oki.IKZE_PODATEK_WYPLATY) + pit_efektywny * g ** (lata - 1)
        m["ike"] = g ** lata
    return m


def kolejnosc(m: dict) -> list:
    remis = ("ikze", "ike", "oki", "zwykle")
    k = sorted(m, key=lambda x: (-round(m[x], 9), remis.index(x)))
    return k[:k.index("zwykle") + 1]      # co przegrywa ze zwykłym kontem, odpada


def symuluj(roczna: float, brak_poduszki: float, lata: int, r: float, kolej: list, limit_ikze: float, aktywa: str,
            stawki: list, pit: float | None, pensja: float | None) -> dict:
    wsp = oki.wsp_sredniej(r)
    konta = {"ikze": 0.0, "ike": 0.0, "oki": 0.0, "zwykle": 0.0}
    koszt = zwrot = suma_zwrotow = podatek_oki = 0.0
    pierwszy = {}
    for rok in range(lata):
        kwota = roczna + zwrot
        zwrot = 0.0
        x = min(brak_poduszki, kwota)
        brak_poduszki -= x
        kwota -= x
        wplaty = {"poduszka": x} if x > 0 else {}
        for k in kolej:
            if k == "ikze":
                cap = limit_ikze
            elif k == "ike":
                cap = oki.LIMIT_IKE_2027
            elif k == "oki" and aktywa == "etf_gpw":
                cap = max(oki.LIMIT_LACZNY / wsp - konta["oki"], 0.0)
            else:
                cap = kwota
            w = min(kwota, cap)
            if w <= 0:
                continue
            wplaty[k] = w
            konta[k] += w
            kwota -= w
            if k == "zwykle":
                koszt += w
            if k == "ikze":
                zwrot = zwrot_pit(w, pit, pensja)
                suma_zwrotow += zwrot
        if rok == 0:
            pierwszy = {"wplaty": wplaty, "zwrot_pit_w_kolejnym_roku": zwrot}
        srednia = konta["oki"] * wsp
        p = stawki[rok] * (max(srednia - oki.LIMIT_LACZNY, 0.0) if aktywa == "etf_gpw" else srednia)
        for k in konta:
            konta[k] *= 1 + r
        konta["oki"] -= p
        podatek_oki += p
    belka = oki.BELKA * max(konta["zwykle"] - koszt, 0.0)
    podatek_ikze = oki.IKZE_PODATEK_WYPLATY * konta["ikze"]
    return {"pierwszy_rok": pierwszy, "na_reke": sum(konta.values()) - belka - podatek_ikze + zwrot,
            "konta_przed_podatkiem": konta, "zwroty_pit": suma_zwrotow, "belka": belka, "podatek_ikze_10": podatek_ikze,
            "podatek_oki": podatek_oki}
