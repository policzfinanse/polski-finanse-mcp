"""RSU i ESPP w Polsce: PIT przy otrzymaniu akcji, Belka przy sprzedaży, kurs NBP z dnia roboczego przed zdarzeniem.

Dwie zasady z ustawy o PIT (Dz.U. 2026 poz. 592, tekst odczytany 22.12.2026):
- `otrzymanie`: przychód w dniu otrzymania (art. 11 ust. 2 i 2b), PIT ze skali, a przy sprzedaży 19% tylko od wzrostu,
  bo kosztem jest opodatkowany przychód i własna wpłata (art. 22 ust. 1d),
- `sprzedaz`: program motywacyjny spełniający art. 24 ust. 11-12a, podatek 19% dopiero przy sprzedaży.
"""
from __future__ import annotations

import datetime as dt

from . import oki
from .uop_jdg import pit_skala, rok_etatu

ZASADY = ("otrzymanie", "sprzedaz")
_SWIETA = ((1, 1), (1, 6), (5, 1), (5, 3), (8, 15), (11, 1), (11, 11), (12, 24), (12, 25), (12, 26))


def wielkanoc(rok: int) -> dt.date:
    a, b, c = rok % 19, rok // 100, rok % 100
    h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    k = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7
    m = (a + 11 * h + 22 * k) // 451
    n = h + k - 7 * m + 114
    return dt.date(rok, n // 31, n % 31 + 1)


def dzien_roboczy(d: dt.date) -> bool:
    w = wielkanoc(d.year)
    if d.weekday() > 4 or d in (w + dt.timedelta(1), w + dt.timedelta(60)):
        return False
    return (d.month, d.day) not in _SWIETA or ((d.month, d.day) == (12, 24) and d.year < 2025)


def dzien_kursu(d: dt.date) -> dt.date:
    """Ostatni dzień roboczy przed zdarzeniem (art. 11a): z niego bierze się średni kurs NBP."""
    d -= dt.timedelta(1)
    while not dzien_roboczy(d):
        d -= dt.timedelta(1)
    return d


def pit_od_dodatku(kwota: float, pensja_brutto: float, stawka: float | None) -> float:
    """PIT od przychodu dochodzącego do pensji, bez składek ZUS; stawka None = policz ze skali."""
    if stawka is not None:
        return kwota * stawka
    r = rok_etatu(pensja_brutto)
    d = max(r["brutto"] - r["spoleczne"] - oki.KUP_ETAT_ROK, 0.0)
    return pit_skala(d + kwota) - pit_skala(d)


def policz(liczba: float, cena_zakupu: float, cena: float, kurs: float, kurs_zakupu: float, cena_sprzedazy: float, kurs_sprzedazy: float,
           pensja: float, stawka: float | None, zasada: str) -> dict:
    """RSU: cena_zakupu 0. ESPP: cena po rabacie, którą płacisz sam."""
    wplata = liczba * cena_zakupu * kurs_zakupu
    wartosc = liczba * cena * kurs
    przychod = max(wartosc - wplata, 0.0)
    pit = pit_od_dodatku(przychod, pensja, stawka) if zasada == "otrzymanie" else 0.0
    koszt = wplata + (przychod if zasada == "otrzymanie" else 0.0)

    def sprzedaj(kwota):
        belka = oki.BELKA * max(kwota - koszt, 0.0)
        return {"wartosc_sprzedazy": kwota, "belka": belka, "podatki_razem": pit + belka, "na_reke_po_podatkach": kwota - pit - belka,
                "zysk_po_podatkach": kwota - pit - belka - wplata}
    return {"wlasna_wplata": wplata, "wartosc_przy_otrzymaniu": wartosc, "przychod_do_pit": przychod if zasada == "otrzymanie" else 0.0,
            "pit_przy_otrzymaniu": pit, "koszt_przy_sprzedazy": koszt, "sprzedaz_od_razu": sprzedaj(wartosc),
            "sprzedaz_pozniej": sprzedaj(liczba * cena_sprzedazy * kurs_sprzedazy)}
