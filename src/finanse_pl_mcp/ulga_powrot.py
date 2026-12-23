"""Ulga na powrót: ile PIT zostaje w kieszeni przez 4 lata po przeprowadzce do Polski.

Ustawa o PIT (Dz.U. 2026 poz. 592): art. 21 ust. 1 pkt 152 (przychód do 85 528 zł rocznie bez podatku, 4 kolejne lata), ust. 43
(warunki), ust. 44 (wspólny limit z ulgami dla młodych, rodzin 4+ i pracujących seniorów), art. 22 ust. 3a i 3b (koszty), art. 26 ust. 1
pkt 2 (składek od zwolnionego przychodu nie odlicza się). Firma na skali i liniowym wpisuje całe składki społeczne w koszty (art. 22 ust. 3a, art. 23
ust. 10, przewodnik MF „Reforma Polski Ład”, stan na 14.01.2022). Ryczałt nie ma kosztów, więc składki odliczamy w proporcji (ustawa o ryczałcie,
Dz.U. 2025 poz. 843, art. 11 ust. 1); `cale_skladki=True` liczy drugi wariant. Składka zdrowotna zostaje: ustawa zdrowotna (Dz.U. 2025 poz. 1461),
art. 81 ust. 2zd pkt 2 i art. 83 ust. 2a. Stawki 2027, takie same przez wszystkie lata.
"""
from __future__ import annotations

from . import oki, uop_jdg

LIMIT = 85_528.0
LAT = 4
FORMY = ("uop", "skala", "liniowy", "ryczalt")


def rok_uop(brutto_mies: float, ulga: bool) -> dict:
    e = uop_jdg.rok_etatu(brutto_mies)
    zwolnione = min(e["brutto"], LIMIT) if ulga else 0.0
    opodatkowane = e["brutto"] - zwolnione
    # bez PIT są pierwsze zarobki w roku, więc przypada na nie pełna składka: limit 30-krotności działa dopiero pod koniec roku
    od_zwolnionych = uop_jdg.rok_etatu(zwolnione / 12)["spoleczne"]
    pit = uop_jdg.pit_skala(opodatkowane - (e["spoleczne"] - od_zwolnionych) - min(oki.KUP_ETAT_ROK, opodatkowane))
    return {"przychod": e["brutto"], "zwolnione": zwolnione, "spoleczne": e["spoleczne"], "zdrowotna": e["zdrowotna"], "pit": pit,
            "netto": e["brutto"] - e["spoleczne"] - e["zdrowotna"] - pit}


def rok_jdg(forma: str, przychod: float, koszty: float, zus: str, stawka: float, ulga: bool, cale_skladki: bool = False) -> dict:
    """Zdrowotna od całego przychodu (także zwolnionego), więc jest taka sama z ulgą i bez niej."""
    b = uop_jdg.rok_jdg(forma, przychod, koszty, zus, stawka)
    zwolnione = min(przychod, LIMIT) if ulga else 0.0
    if forma == "ryczalt":
        # Fundusz Pracy na ryczałcie nie obniża podatku, więc odliczamy same składki społeczne
        czesc = 1.0 if cale_skladki else (przychod - zwolnione) / przychod
        pit = max(przychod - zwolnione - uop_jdg.skladki_jdg(zus)[0] * czesc - b["zdrowotna"] / 2, 0.0) * stawka
    else:
        dochod = przychod - zwolnione - koszty - b["spoleczne"]
        pit = (uop_jdg.pit_skala(dochod) if forma == "skala"
               else max(dochod - min(b["zdrowotna"], oki.LIMIT_ZDROWOTNEJ_LINIOWY_2027), 0.0) * oki.PIT_LINIOWY)
    return {"przychod": przychod, "zwolnione": zwolnione, "spoleczne": b["spoleczne"], "zdrowotna": b["zdrowotna"], "pit": pit,
            "netto": przychod - koszty - b["spoleczne"] - b["zdrowotna"] - pit}


def policz(forma: str, kwota_mies: float, koszty_mies: float = 0.0, zus: str = "duzy", stawka: float = 0.12) -> dict:
    def rok(ulga):
        return rok_uop(kwota_mies, ulga) if forma == "uop" else rok_jdg(forma, 12 * kwota_mies, 12 * koszty_mies, zus, stawka, ulga)
    bez, z = rok(False), rok(True)
    zysk = bez["pit"] - z["pit"]
    w = {"bez_ulgi_rok": bez, "z_ulga_rok": z, "zysk_rocznie": zysk, "zysk_miesiecznie": zysk / 12, "zysk_przez_4_lata": LAT * zysk}
    if forma == "ryczalt":
        cale = rok_jdg(forma, 12 * kwota_mies, 12 * koszty_mies, zus, stawka, True, cale_skladki=True)
        w["zysk_rocznie_przy_odliczeniu_calych_skladek"] = bez["pit"] - cale["pit"]
    return w


def warunki(rok_przeprowadzki: int, rok_wyjazdu: int | None) -> dict:
    """Lata ulgi do wyboru i warunek trzech pełnych lat kalendarzowych bez zamieszkania w Polsce (art. 21 ust. 43 pkt 2)."""
    r = rok_przeprowadzki
    return {"lata_ulgi_do_wyboru": [f"{r}-{r + LAT - 1}", f"{r + 1}-{r + LAT}"], "lata_bez_zamieszkania_w_polsce": f"{r - 3}-{r - 1}",
            "trzy_lata_za_granica": None if rok_wyjazdu is None else rok_wyjazdu <= r - 4}
