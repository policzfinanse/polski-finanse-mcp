"""Emerytura z portfela i bezpieczna stopa wypłat (SWR) w PLN.

Port 1:1 z kalkulatora #13 projektu „Finanse po inżyniersku” (src/math/emerytura.ts, zlecenie 32), który z kolei jest
portem `ben_nick_pelny_pln.py` (symuluj_wyplaty, stopa_wyczerpujaca, okna_30_lat, safemax).

- Wypłata = stopa × kapitał startowy, stała realnie (rośnie z inflacją), pobierana na POCZĄTKU roku, potem zwrot realny.
- Dane: USA 1928–2025 (S&P 500 z dywidendami, Damodaran) po inflacji CPI-U (FRED), 69 okien 30-letnich (starty 1928–1996).
- „EDO” w USA = inflacja(t−1) + 2 pp: model polskiej obligacji indeksowanej, nie historia (TIPS są od 1997).
- Rebalancing raz w roku, bez podatków, prowizji i opłat funduszu.
"""
from __future__ import annotations

import functools

import json
from pathlib import Path

BELKA = 0.19
MARZA_EDO = 0.02
LATA_EMERYTURY = 30
PORTFELE = {"100/0": 1.0, "80/20": 0.8, "60/40": 0.6, "50/50": 0.5}

_PLIK = Path(__file__).resolve().parent / "dane" / "usa_1928_2025.json"
DANE = json.loads(_PLIK.read_text(encoding="utf-8"))
USA = [tuple(w) for w in DANE["wiersze"]]
ZRODLA_DANYCH = DANE["zrodla"]


def miesieczna(stopa_roczna: float) -> float:
    """Stopa miesięczna równoważna rocznej efektywnej: (1+r)^(1/12) − 1."""
    return (1 + stopa_roczna) ** (1 / 12) - 1


def realne_usa(waga_akcji: float) -> dict:
    """{rok: zwrot realny portfela}: akcje S&P 500 + „EDO” = inflacja(t−1) + 2 pp, rebalancing co rok."""
    m = {}
    for rok, sp, inf, inf_pop in USA:
        nom = waga_akcji * (sp / 100) + (1 - waga_akcji) * (inf_pop / 100 + MARZA_EDO)
        m[rok] = (1 + nom) / (1 + inf / 100) - 1
    return m


def symuluj_wyplaty(realne: list, stopa: float, kapital: float = 1.0) -> dict:
    w = stopa * kapital
    v = kapital
    wyczerpany = None
    sciezka = []
    for i, r in enumerate(realne):
        if v < w - 1e-12:
            wyczerpany = wyczerpany or i + 1
            v = 0.0
        else:
            v = max((v - w) * (1 + r), 0.0)
        sciezka.append(v)
    return {"koniec": v, "sciezka": sciezka, "wyczerpany_w_roku": wyczerpany}


def stopa_wyczerpujaca(realne: list, lo: float = 0.0, hi: float = 0.3) -> float:
    for _ in range(60):
        s = (lo + hi) / 2
        if symuluj_wyplaty(realne, s)["wyczerpany_w_roku"] is None:
            lo = s
        else:
            hi = s
    return lo


def _okno(m: dict, start: int, lat: int) -> list:
    return [m[start + k] for k in range(lat)]


def _starty(m: dict, lat: int) -> list:
    lata = sorted(m)
    return [r for r in lata if r + lat - 1 <= lata[-1]]


def okna30(waga_akcji: float, stopa: float, lat: int = LATA_EMERYTURY) -> dict:
    m = realne_usa(waga_akcji)
    st = _starty(m, lat)
    konce, porazki, najgorszy = [], [], None
    for s in st:
        w = symuluj_wyplaty(_okno(m, s, lat), stopa)
        konce.append(w["koniec"])
        if w["wyczerpany_w_roku"]:
            porazki.append(s)
        if najgorszy is None or w["koniec"] < najgorszy[1]:
            najgorszy = (s, w["koniec"])
    k = sorted(konce)
    return {"okien": len(st), "od": st[0], "do": st[-1], "porazek": len(porazki), "lata_porazek": porazki,
            "sukces": 1 - len(porazki) / len(st), "mediana_konca": k[len(k) // 2],
            "najgorszy_start": najgorszy[0], "najgorszy_koniec": najgorszy[1]}


def safemax(waga_akcji: float, lat: int = LATA_EMERYTURY) -> dict:
    """Najwyższa stopa, która przetrwała KAŻDE okno (Bengen „SAFEMAX”), i rok startu, który ją wyznacza.
    Zależy tylko od danych historycznych, więc wynik jest zapamiętany (ten sam portfel = ta sama liczba)."""
    return dict(_safemax(waga_akcji, lat))


@functools.lru_cache(maxsize=32)
def _safemax(waga_akcji: float, lat: int) -> tuple:
    m = realne_usa(waga_akcji)
    najn, rok = float("inf"), 0
    for s in _starty(m, lat):
        x = stopa_wyczerpujaca(_okno(m, s, lat))
        if x < najn:
            najn, rok = x, s
    return (("stopa", najn), ("rok_startu", rok))


def miesiace_do_celu(start: float, wplata: float, zwrot_realny: float, cel: float, max_mies: int) -> dict:
    """Wpłata na koniec miesiąca; None, gdy cel nieosiągnięty w `max_mies`."""
    m = miesieczna(zwrot_realny)
    v = wpl = start
    if v >= cel:
        return {"mies": 0, "wartosc": v, "wplaty": wpl}
    for t in range(1, max_mies + 1):
        v = v * (1 + m) + wplata
        wpl += wplata
        if v >= cel:
            return {"mies": t, "wartosc": v, "wplaty": wpl}
    return {"mies": None, "wartosc": v, "wplaty": wpl}


def emerytura(wyplata: float, zus: float, stopa: float, konto: str, kapital_teraz: float, wplata_mies: float,
              zwrot_realny: float, max_lat: int = 60) -> dict:
    """Kapitał docelowy = 12 × wypłata brutto ÷ stopa. Na zwykłym koncie wypłata brutto = netto ÷ (1 − 19% × udział
    zysku), udział zysku = 1 − wpłaty ÷ wartość w dniu startu emerytury (liczony w pętli, metoda średniego kosztu)."""
    max_mies = max_lat * 12
    z_portfela = max(0.0, wyplata - zus)
    udzial = 0.0
    wynik = miesiace_do_celu(kapital_teraz, wplata_mies, zwrot_realny, 0, max_mies)
    cel, brutto = 0.0, z_portfela
    for _ in range(30):
        brutto = z_portfela if konto == "ike" else z_portfela / (1 - BELKA * udzial)
        cel = 12 * brutto / stopa
        wynik = miesiace_do_celu(kapital_teraz, wplata_mies, zwrot_realny, cel, max_mies)
        nowy = 0.0 if konto == "ike" or wynik["wartosc"] <= 0 else max(0.0, 1 - wynik["wplaty"] / wynik["wartosc"])
        if abs(nowy - udzial) < 1e-9:
            break
        udzial = nowy
    return {"z_portfela": z_portfela, "z_portfela_brutto": brutto, "kapital_cel": cel, "udzial_zysku": udzial,
            "miesiecy_do_celu": wynik["mies"], "wplaty_do_celu": wynik["wplaty"], "wartosc_na_koniec": wynik["wartosc"]}
