"""Buduje parametry 2027 dla obu pakietów wspólnych wzorów i złote wektory testowe.

    python scripts/zbuduj_core.py             # params_2027.json, params2027.ts, packages/golden_vectors_v2027.json, README w pakietach
    python scripts/zbuduj_core.py --sprawdz   # exit 1, gdy pliki są nieaktualne

Parametry pochodzą z jednego miejsca: `oki.py`, `ulga_powrot.py` i plików w `dane/`. Wynik wzorcowy liczy serwer MCP (osobny kod, sprawdzony
własnymi testami), a wektory `reczny` i `konstrukcja` mają wynik policzony na kartce albo znany z góry. Pakiety wspólnych wzorów nigdy nie liczą wzorca dla siebie.
"""
from __future__ import annotations

import json
import random
import re
import sys
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from finanse_pl_mcp import coast, emerytura, krach, kredyt, mapa_pensji, obligacje, oki, pit38, ppk, ulga_powrot, uop_jdg  # noqa: E402
import wzorzec_bootstrap  # noqa: E402
from finanse_pl_mcp.narzedzia import UPO_DYWIDENDY, zl_pelne  # noqa: E402

PACZKI = REPO / "packages"
WEKTORY = PACZKI / "golden_vectors_v2027.json"


def parametry() -> dict:
    lata = range(krach.OD, krach.DO + 1)
    return {
        "opis": "Parametry na 2027 rok. Źródła: ustawy i obwieszczenia opisane w src/finanse_pl_mcp/oki.py (ZRODLA_OKI). "
                "Zwroty akcji: A. Damodaran (NYU Stern), https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html, kursy: NBP, inflacja: GUS.",
        "placa_minimalna": oki.PLACA_MINIMALNA_2027,
        "pit": {"stawka_1": oki.PIT_PROG_1, "stawka_2": oki.PIT_PROG_2, "prog": oki.PIT_PROG_KWOTA, "kwota_zmniejszajaca": oki.KWOTA_ZMNIEJSZAJACA,
                "koszty_etat": oki.KUP_ETAT_ROK, "koszty_zlecenie": mapa_pensji.KUP_ZLECENIE, "liniowy": oki.PIT_LINIOWY, "belka": oki.BELKA},
        "zus": {"emerytalna": 0.1952, "rentowa": 0.08, "chorobowa": 0.0245, "wypadkowa": 0.0167, "fundusz_pracy": oki.FUNDUSZ_PRACY, "fgsp": 0.001,
                "emerytalna_pracownik": 0.0976, "rentowa_pracownik": 0.015, "emerytalna_firma": 0.0976, "rentowa_firma": 0.065,
                "zdrowotna": oki.SKLADKA_ZDROWOTNA, "zdrowotna_min_rok": round(oki.ZDROWOTNA_MIN_ROK_2027, 2), "zdrowotna_liniowy": oki.ZDROWOTNA_LINIOWY, "limit_zdrowotnej_liniowy": oki.LIMIT_ZDROWOTNEJ_LINIOWY_2027,
                "limit_roczny": oki.LIMIT_30_KROTNOSCI_2027, "prognoza_plac": oki.PROGNOZA_PLAC_2027, "srednia_iv_kw": oki.SREDNIA_IV_KW_2026},
        "oki": {"stawka_2027": oki.STAWKA_2027, "czesc_stopy": oki.WSP_STAWKI, "stawka_min": oki.STAWKA_MIN, "stopa_ref": oki.STOPA_REF_31_10_2026,
                "limit_oszczednosci": oki.LIMIT_OSZCZ, "limit_laczny": oki.LIMIT_LACZNY},
        "dywidendy_umowa": dict(UPO_DYWIDENDY),
        "ike": {"limit": oki.LIMIT_IKE_2027},
        "ikze": {"limit": oki.LIMIT_IKZE_2027, "limit_firma": oki.LIMIT_IKZE_JDG_2027, "podatek_wyplaty": oki.IKZE_PODATEK_WYPLATY},
        "ppk": {"powitalna": ppk.POWITALNA, "doplata_roczna": ppk.DOPLATA_ROCZNA, "oplata_max": ppk.OPLATA_MAX},
        "strata": {"lat": oki.STRATA_LAT, "czesc_roczna": oki.STRATA_CZESC_ROCZNA, "jednorazowo": oki.STRATA_JEDNORAZOWO},
        "ulga_na_powrot": {"limit": ulga_powrot.LIMIT, "lat": ulga_powrot.LAT},
        "obligacje": {o["kod"]: {"miesiecy": o["miesiecy"], "okres_mies": o["okresMies"], "kapitalizacja": o["kapitalizacja"], "typ": o["typ"],
                                 "pierwsza": o["pierwsza"], "marza": o["marza"] or 0, "odsetki_wykup": o.get("odsetkiWykup", 0), "oplata": o["oplata"], "oplata_tryb": o["oplataTryb"]}
                      for o in obligacje.OBLIGACJE},
        "krach": {"akcje_usd": {str(r): round(krach.USA[r], 6) for r in lata}, "usdpln": {str(r): krach.KURS[r] for r in range(krach.OD - 1, krach.DO + 1)},
                  "inflacja": {str(r): round(krach.CPI[r] / 100, 6) for r in lata}},
    }


# ================================================================ wzorzec z serwera MCP: (dane) -> wynik w polach wspólnego kontraktu
def w_oki_podatek(oszczednosci=0.0, inwestycje=0.0, bez_zwolnienia=0.0, rok=2027, stopa_ref=oki.STOPA_REF_31_10_2026):
    st = oki.stawka(rok, stopa_ref)
    x = oki.podatek_oki({"oszcz": oszczednosci, "inw": inwestycje, "niekwal": bez_zwolnienia}, st)
    return {"stawka": st, "zwolnione": x["zwolnione_oszcz"] + x["zwolnione_inw"], "podstawa": x["podstawa"], "podatek": x["podatek"],
            "podatek_zl": zl_pelne(zl_pelne(x["podstawa"]) * st)}


def w_oki_po_latach(kapital, zwrot, lata, grupa="inwestycje", stopa_ref=oki.STOPA_REF_31_10_2026):
    x = oki.oki_konto(kapital, zwrot, lata, {"oszczednosci": "oszcz", "inwestycje": "inw", "bez_zwolnienia": "niekwal"}[grupa], oki.stawki(lata, stopa_ref))
    return {"na_koniec": x["wartosc_koncowa"], "podatki_razem": sum(x["podatki"])}


def w_konta_po_latach(kwota, zwrot, lata, stawka_pit=oki.PIT_PROG_1):
    return {"ike": kwota * (1 + zwrot) ** lata, "ikze": oki.ikze_wynik(kwota, zwrot, lata, stawka_pit),
            "ikze_ze_zwrotu_pit": oki.zwykle_konto_akum(stawka_pit * kwota, zwrot, lata - 1), "zwykle": oki.zwykle_konto_akum(kwota, zwrot, lata),
            "zwykle_podatek_co_rok": oki.zwykle_konto_coroczna(kwota, zwrot, lata), "ponad_limit_ike": max(kwota - oki.LIMIT_IKE_2027, 0),
            "ponad_limit_ikze": max(kwota - oki.LIMIT_IKZE_2027, 0)}


def w_obligacja(kod, kwota, miesiecy, inflacja=0.025, konto="zwykle", stopa_ref=oki.STOPA_REF_31_10_2026):
    x = obligacje.symuluj_obligacje(obligacje.obligacja(kod), kwota, miesiecy, inflacja, konto, stopa_ref)
    return {"na_reke": x["koniec"], "podatek": x["podatek"], "oplaty": x["oplaty_wykupu"], "przed_terminem": x["przedterminowo"],
            "po_inflacji": x["realnie"], "rocznie": x["rocznie"]}


def w_ppk(pensja, lata, zwrot=0.05, wplata_pracownika=0.02, wplata_firmy=0.015, stawka_pit=0.12, oplata=0.005):
    x = ppk.symuluj(pensja, lata, wplata_pracownika, wplata_firmy, zwrot, oplata, stawka_pit)
    z = x["zostac_zwrot_przed_60"]
    return {"zostac_do_60": x["zostac_do_60"]["do_reki"], "wyplata_przed_60": z["do_reki"], "wyplata_przed_60_do_zus": z["do_zus"],
            "samemu": x["wypisac_i_inwestowac_samemu"]["do_reki"], "z_wlasnej_kieszeni": x["wplaty"]["wlasne_pieniadze"]}


def _etat(e):
    return {**{k: e[k] for k in ("brutto", "spoleczne", "zdrowotna", "koszt_firmy", "pit")}, "na_reke": e["netto"]}


def w_dzialalnosc(forma, przychod, koszty=0.0, zus="duzy", stawka_ryczaltu=0.12):
    x = uop_jdg.rok_jdg(forma, przychod, koszty, zus, stawka_ryczaltu)
    return {"spoleczne": x["spoleczne"], "zdrowotna": x["zdrowotna"], "pit": x["pit"], "na_reke": x["netto"]}


def w_ulga(kwota_mies, forma="uop", koszty_mies=0.0, zus="duzy", stawka_ryczaltu=0.12):
    x = ulga_powrot.policz(forma, kwota_mies, koszty_mies, zus, stawka_ryczaltu)
    return {"pit_bez_ulgi": x["bez_ulgi_rok"]["pit"], "pit_z_ulga": x["z_ulga_rok"]["pit"], "zysk_rocznie": x["zysk_rocznie"], "zysk_razem": x["zysk_przez_4_lata"]}


def w_pit38(rok, transakcje, straty=()):
    x = pit38.pit38(transakcje, list(straty), rok)
    return {**{k: x[k] for k in ("przychod", "koszty", "dochod", "podstawa_zl", "podatek_zl", "strata_roku")}, "odliczone_straty": x["odliczone_straty"]["odliczono"]}


def w_dywidenda(brutto, pobrano, kurs=1.0, limit_odliczenia=0.19):
    x = pit38.dywidenda(brutto, kurs, pobrano, limit_odliczenia)
    return {"brutto_pln": x["brutto_pln"], "pobrany_za_granica": x["pobrany_u_zrodla"], "odliczenie": x["odliczenie"], "doplata": x["doplata"], "doplata_zl": zl_pelne(x["doplata"]),
            "na_reke": x["netto_po_wszystkim"]}


def w_nadplata(kapital, oprocentowanie, miesiecy, nadplata_mies=0.0, nadplata_jednorazowa=0.0, miesiac_jednorazowej=12, tryb="okres"):
    a = kredyt.symuluj(kapital, oprocentowanie, miesiecy, tryb=tryb)
    b = kredyt.symuluj(kapital, oprocentowanie, miesiecy, nadplata_mies, nadplata_jednorazowa, miesiac_jednorazowej, tryb)
    return {"rata": a["rata_poczatkowa"], "odsetki_bez_nadplaty": a["odsetki"], "odsetki": b["odsetki"], "oszczednosc": a["odsetki"] - b["odsetki"],
            "miesiecy": b["miesiace"], "miesiecy_krocej": a["miesiace"] - b["miesiace"]}


def w_krach(rok_startu, lata, kwota=0.0, wplata_roczna=0.0):
    x = krach.symuluj(rok_startu, lata, kwota, wplata_roczna)[-1]
    return {**{k: x[k] for k in ("wplacone", "wartosc", "wartosc_bez_zmian_kursu", "wartosc_po_inflacji")},
            "najwiekszy_spadek": krach.obsuniecie(rok_startu, lata, True)["spadek_proc"] / 100}


def w_coast(wiek, wydatki_mies, wiek_docelowy=60, wiek_emerytury_zus=65, emerytura_zus_mies=0.0, kapital_teraz=0.0, wplata_mies=0.0, zwrot_realny=0.04,
            stopa_wyplaty=0.04, konto="ike", inflacja=0.025, dochod_barista_mies=None):
    x = coast.policz(wiek, wiek_docelowy, wiek_emerytury_zus, wydatki_mies, emerytura_zus_mies, kapital_teraz, wplata_mies, zwrot_realny, stopa_wyplaty,
                     konto, inflacja, dochod_barista_mies)
    w = {"kapital_na_emeryture": x["kapital_na_emeryture"], "coast_dzis": x["coast_dzis"],
         "coast_za_miesiecy": x["coast_osiagniesz"] and x["coast_osiagniesz"]["za_miesiecy"]}
    return w if dochod_barista_mies is None else {**w, "barista_dzis": x["barista"]["potrzeba_dzis"]}


SERWER = {"block_bootstrap_pln": wzorzec_bootstrap.bootstrap, "korelacje_pln": wzorzec_bootstrap.korelacje, "oki_podatek": w_oki_podatek, "oki_po_latach": w_oki_po_latach, "konta_po_latach": w_konta_po_latach, "obligacja": w_obligacja, "ppk": w_ppk,
          "umowa_o_prace": lambda brutto_mies: _etat(uop_jdg.rok_etatu(brutto_mies)),
          "umowa_zlecenie": lambda brutto_mies, chorobowa=True: _etat(mapa_pensji.rok_zlecenia(brutto_mies, chorobowa)),
          "dzialalnosc": w_dzialalnosc, "ulga_na_powrot": w_ulga, "pit38": w_pit38, "dywidenda": w_dywidenda, "nadplata_kredytu": w_nadplata,
          "krach_w_zlotych": w_krach, "coast_fire": w_coast}


# ================================================================ przypadki
def t(typ, data, ilosc, cena, instrument="ETF", **k):
    return {"typ": typ, "data": data, "instrument": instrument, "ilosc": ilosc, "cena": cena, **k}


def przeplywy(*pary):
    return {"przeplywy": [{"data": d, "kwota": k} for d, k in pary]}


# (funkcja, dane, wynik policzony na kartce, rachunek)
RECZNE = [
    ("oki_podatek", {"inwestycje": 100_274}, {"podstawa": 274, "podatek": 2.329, "podatek_zl": 2}, "(100 274 - 100 000) × 0,85%"),
    ("oki_podatek", {"oszczednosci": 40_000, "inwestycje": 90_000}, {"zwolnione": 100_000, "podstawa": 30_000, "podatek_zl": 255}, "25 000 + 75 000 bez podatku, 30 000 × 0,85%"),
    ("oki_podatek", {"bez_zwolnienia": 10_000, "rok": 2028, "stopa_ref": 0.0375}, {"stawka": 0.0071, "podatek_zl": 71}, "19% × 3,75% = 0,7125%, w dół 0,71%"),
    ("oki_podatek", {"bez_zwolnienia": 10_000, "rok": 2029, "stopa_ref": 0.001}, {"stawka": 0.001, "podatek_zl": 10}, "19% × 0,1% to mniej niż najniższa stawka 0,1%"),
    ("konta_po_latach", {"kwota": 10_000, "zwrot": 0.1, "lata": 1}, {"ike": 11_000, "ikze": 11_100, "zwykle": 10_810, "zwykle_podatek_co_rok": 10_810}, "IKZE: 11 000 × 90% + 1 200 zwrotu PIT"),
    ("konta_po_latach", {"kwota": 40_000, "zwrot": 0, "lata": 5, "stawka_pit": 0.32}, {"ike": 40_000, "ikze": 48_800, "ponad_limit_ike": 9_901, "ponad_limit_ikze": 27_960.40}, "36 000 + 12 800"),
    ("obligacja", {"kod": "OTS", "kwota": 10_000, "miesiecy": 3}, {"na_reke": 10_039.69, "podatek": 9.31, "oplaty": 0}, "100 × 0,49 zł odsetek z listu emisyjnego minus 19%"),
    ("obligacja", {"kod": "TOS", "kwota": 100, "miesiecy": 2}, {"na_reke": 100, "oplaty": 0.73}, "opłata nie większa niż odsetki 0,73 zł"),
    ("obligacja", {"kod": "TOS", "kwota": 1000, "miesiecy": 36, "konto": "ike"}, {"na_reke": 1137.90, "podatek": 0}, "10 × 113,79 zł; 100 × 1,044³ = 113,789 zł"),
    ("obligacja", {"kod": "ROR", "kwota": 10_000, "miesiecy": 12}, {"na_reke": 10_302.94, "podatek": 71.06}, "100 × (0,33 + 11 × 0,31) = 374 zł minus 19%; od 2. miesiąca 3,75%"),
    ("obligacja", {"kod": "ROR", "kwota": 10_000, "miesiecy": 3, "konto": "ike"}, {"na_reke": 10_045, "oplaty": 50}, "100 × (0,33 + 2 × 0,31) minus 50 zł opłaty"),
    ("obligacja", {"kod": "ROR", "kwota": 10_000, "miesiecy": 12, "konto": "ike", "stopa_ref": 0.0525}, {"na_reke": 10_517}, "100 × (0,33 + 11 × 0,44)"),
    ("obligacja", {"kod": "DOR", "kwota": 10_000, "miesiecy": 24, "konto": "ike"}, {"na_reke": 10_794}, "100 × (0,35 + 23 × 0,33); 3,75% + 0,15 pp"),
    ("obligacja", {"kod": "EDO", "kwota": 100, "miesiecy": 120, "konto": "ike"}, {"na_reke": 156.56}, "100 × 1,0535 × 1,045⁹ zaokrąglone raz; co rok wyszłoby 156,55"),
    ("obligacja", {"kod": "COI", "kwota": 1000, "miesiecy": 24, "konto": "ike", "inflacja": 0.03}, {"na_reke": 1072.50, "oplaty": 20}, "47,50 + 45,00 minus 20 zł opłaty"),
    ("obligacja", {"kod": "EDO", "kwota": 100, "miesiecy": 12, "konto": "ike"}, {"na_reke": 102.35, "oplaty": 3}, "105,35 minus 3 zł opłaty"),
    ("umowa_o_prace", {"brutto_mies": 10_000}, {"spoleczne": 16_452, "zdrowotna": 9_319.32, "pit": 8_465.76, "na_reke": 85_762.92}, "13,71%; 9% × 103 548; 12% × 100 548 - 3 600"),
    ("umowa_zlecenie", {"brutto_mies": 5000, "chorobowa": False}, {"spoleczne": 6_756, "zdrowotna": 4_791.96, "pit": 1_511.424}, "12% × 80% × 53 244 - 3 600"),
    ("dzialalnosc", {"forma": "skala", "przychod": 30_000, "koszty": 20_000}, {"zdrowotna": 5333.04}, "9% × (4 806 + 11 × 4 950)"),
    ("ulga_na_powrot", {"kwota_mies": 20_000, "forma": "ryczalt"}, {"zysk_rocznie": 10_263.36, "zysk_razem": 41_053.44}, "85 528 × 12%"),
    ("ulga_na_powrot", {"kwota_mies": 20_000, "forma": "liniowy"}, {"zysk_rocznie": 16_250.32}, "85 528 × 19%"),
    ("ulga_na_powrot", {"kwota_mies": 7000}, {"pit_z_ulga": 0}, "84 000 zł mieści się w limicie"),
    ("pit38", {"rok": 2026, "transakcje": [t("kupno", "2025-01-10", 10, 100), t("kupno", "2025-06-10", 10, 150), t("sprzedaz", "2026-03-01", 15, 200)]},
     {"przychod": 3000, "koszty": 1750, "dochod": 1250, "podatek_zl": 238}, "10 × 100 + 5 × 150; 19% × 1 250 = 237,50"),
    ("pit38", {"rok": 2026, "transakcje": [t("kupno", "2026-01-10", 10, 100, kurs=4.0, prowizja=1), t("sprzedaz", "2026-09-01", 10, 120, kurs=3.8, prowizja=1)]},
     {"przychod": 4560, "koszty": 4007.80, "dochod": 552.20, "podstawa_zl": 552, "podatek_zl": 105}, "1 001 × 4,00 + 1 × 3,80"),
    ("pit38", {"rok": 2026, "transakcje": [t("kupno", "2026-01-10", 100, 100), t("sprzedaz", "2026-09-01", 100, 200)], "straty": [{"rok": 2024, "kwota": 8000}]},
     {"odliczone_straty": 4000, "podstawa_zl": 6000, "podatek_zl": 1140}, "50% z 8 000"),
    ("dywidenda", {"brutto": 100, "kurs": 4, "pobrano": 0.15, "limit_odliczenia": 0.15}, {"doplata": 16, "na_reke": 324}, "76 - 60"),
    ("dywidenda", {"brutto": 100, "kurs": 4, "pobrano": 0.30, "limit_odliczenia": 0.15}, {"doplata": 16, "na_reke": 264}, "76 - 60, pobrane 120"),
    ("dywidenda", {"brutto": 100, "kurs": 4, "pobrano": 0.30, "kraj": "USA"}, {"doplata": 16, "doplata_zl": 16, "na_reke": 264}, "limit 15% z umowy z USA"),
    ("dywidenda", {"brutto": 100, "kurs": 4, "pobrano": 0.30, "limit_odliczenia": 0.19}, {"doplata": 0, "na_reke": 280}, "odliczenie do 19%, gdy tak wybierze użytkownik"),
    ("dywidenda", {"brutto": 50, "kurs": 1, "pobrano": 0}, {"doplata": 9.50, "doplata_zl": 10, "na_reke": 40.50}, "19% × 50; 50 groszy w górę"),
    ("xirr", przeplywy(("2025-01-01", -1000), ("2026-01-01", 1100)), {"stopa": 0.1}, "365 dni, 1 100 / 1 000"),
    ("xirr", przeplywy(("2024-01-01", -1000), ("2025-12-31", 1210)), {"stopa": 0.1}, "730 dni, 1,21 = 1,1²"),
    ("xirr", przeplywy(("2025-01-01", -1000), ("2026-01-01", 500)), {"stopa": -0.5}, "połowa po roku"),
    ("xirr", przeplywy(("2023-01-01", -1000), ("2024-01-01", -1000), ("2024-12-31", 2310)), {"stopa": 0.1}, "1 210 + 1 100 (365 i 730 dni)"),
    ("xirr", przeplywy(("2025-01-01", -1000), ("2025-07-01", 0), ("2026-01-01", 1000)), {"stopa": 0}, "bez zysku"),
    ("xirr", przeplywy(("2025-01-01", -100), ("2026-01-01", 10_000)), {"stopa": 99}, "100 razy więcej po roku"),
    ("xirr", przeplywy(("2025-01-01", 1000), ("2026-01-01", -1080)), {"stopa": 0.08}, "pożyczka: dostajesz 1 000, oddajesz 1 080"),
    ("xirr", przeplywy(("2026-01-01", 1100), ("2025-01-01", -1000)), {"stopa": 0.1}, "kolejność wierszy bez znaczenia"),
    ("nadplata_kredytu", {"kapital": 120_000, "oprocentowanie": 0, "miesiecy": 120, "nadplata_mies": 1000}, {"rata": 1000, "miesiecy": 60, "miesiecy_krocej": 60, "odsetki": 0}, "2 000 zł miesięcznie"),
    ("krach_w_zlotych", {"rok_startu": 2008, "lata": 1, "kwota": 10_000}, {"wartosc_bez_zmian_kursu": 6345, "wartosc": 7717.708830}, "0,6345 × 2,9618 / 2,4350"),
    ("coast_fire", {"wiek": 40, "wydatki_mies": 1000, "zwrot_realny": 0}, {"coast_dzis": 360_000}, "60 × 1 000 + 12 000 / 4%"),
    ("coast_fire", {"wiek": 40, "wydatki_mies": 900, "zwrot_realny": 0, "konto": "ikze"}, {"coast_dzis": 360_000}, "10% podatku od wypłaty"),
    ("coast_fire", {"wiek": 40, "wydatki_mies": 1000, "zwrot_realny": 0, "kapital_teraz": 300_000, "wplata_mies": 1000}, {"coast_za_miesiecy": 60}, "brakuje 60 000"),
]
BLEDY = [
    ("oki_podatek", {"inwestycje": 1000, "rok": 2026}), ("oki_podatek", {"inwestycje": -1}), ("konta_po_latach", {"kwota": 1000, "zwrot": 0.05, "lata": 0}),
    ("obligacja", {"kod": "ABC", "kwota": 1000, "miesiecy": 12}), ("obligacja", {"kod": "EDO", "kwota": 50, "miesiecy": 12}),
    ("dywidenda", {"brutto": 100, "kurs": 4, "pobrano": 0.30}), ("dywidenda", {"brutto": 100, "pobrano": 0.25, "kraj": "DE"}),
    ("ppk", {"pensja": 10_000, "lata": 10, "wplata_pracownika": 0.005}), ("dzialalnosc", {"forma": "karta", "przychod": 100_000}),
    ("pit38", {"rok": 2026, "transakcje": [t("sprzedaz", "2026-03-01", 1, 200)]}),
    ("pit38", {"rok": 2026, "transakcje": [t("kupno", "2026-02-30", 1, 200)]}), ("xirr", przeplywy(("2025-01-01", -1000), ("2026-01-01", -5))),
    ("xirr", przeplywy(("2025-01-01", -1000), ("2025-01-01", 1100))), ("krach_w_zlotych", {"rok_startu": 2020, "lata": 10, "kwota": 1}),
    ("coast_fire", {"wiek": 60, "wydatki_mies": 1000}),
    ("block_bootstrap_pln", {"udzialy": {"akcje": 0}, "lata": 10, "start": 1000}), ("block_bootstrap_pln", {"udzialy": {"akcje": 1}, "lata": 10}), ("korelacje_pln", {"okno": 0}),
]


def siatka() -> list:
    """Przypadki liczone przez serwer: wartości brzegowe (progi, limity, wykupy przed terminem) i losowe ze stałym ziarnem."""
    los, w = random.Random(2027), []
    for a, b, c in ((0, 0, 0), (25_000, 75_000, 0), (25_000.01, 75_000.01, 0), (0, 100_000, 0), (60_000, 200_000, 15_000), (0, 0, 1_000_000)):
        for rok in (2027, 2028):
            w.append(("oki_podatek", {"oszczednosci": a, "inwestycje": b, "bez_zwolnienia": c, "rok": rok}))
    w += [("oki_podatek", {"bez_zwolnienia": 123_456.78, "rok": 2030, "stopa_ref": s}) for s in (0, 0.0525, 0.0575, 0.1)]
    w += [("oki_po_latach", {"kapital": k, "zwrot": r, "lata": n, "grupa": g}) for k, r, n, g in (
        (100_000, 0.07, 10, "inwestycje"), (300_000, 0.05, 20, "inwestycje"), (50_000, 0.03, 5, "oszczednosci"), (80_000, 0.08, 30, "bez_zwolnienia"),
        (150_000, -0.2, 1, "inwestycje"), (150_000, 0, 3, "inwestycje"), (10_000, 0.05, 2, "inwestycje"))]
    w += [("konta_po_latach", {"kwota": k, "zwrot": r, "lata": n, "stawka_pit": pit}) for k, r, n, pit in (
        (12_039.60, 0.05, 20, 0.12), (12_039.60, 0.05, 20, 0.32), (30_099, 0.07, 30, 0.12), (5_000, -0.1, 2, 0.12), (18_059.40, 0.06, 15, 0.19), (1_000, 0.04, 40, 0.32), (30_099.01, 0.05, 3, 0.12))]
    for kod, o in ((o["kod"], o) for o in obligacje.OBLIGACJE):
        m = o["miesiecy"]
        for miesiecy, konto, infl in ((m, "zwykle", 0.025), (m, "oki", 0.05), (max(m // 2, 1), "zwykle", 0.03), (max(m - 1, 1), "ike", 0.025), (m + 7, "oki", 0.0), (2 * m, "zwykle", -0.01)):
            w.append(("obligacja", {"kod": kod, "kwota": los.choice((1_000, 10_050, 99_999.99, 250_000)), "miesiecy": miesiecy, "inflacja": infl, "konto": konto}))
    w += [("ppk", d) for d in (
        {"pensja": 8000, "lata": 30}, {"pensja": 4950, "lata": 10, "wplata_pracownika": 0.005}, {"pensja": 5940, "lata": 3, "wplata_pracownika": 0.019},
        {"pensja": 15_000, "lata": 20, "stawka_pit": 0.32, "wplata_pracownika": 0.04, "wplata_firmy": 0.04}, {"pensja": 9000, "lata": 1},
        {"pensja": 9000, "lata": 5, "zwrot": -0.05}, {"pensja": 9000, "lata": 25, "zwrot": 0, "oplata": 0}, {"pensja": 2400, "lata": 4}, {"pensja": 2500, "lata": 4},
        {"pensja": 12_345.67, "lata": 17, "zwrot": 0.065, "oplata": 0.003})]
    for b in (4950, 8000, 12_000, 25_082.50, 25_083, 40_000):
        w.append(("umowa_o_prace", {"brutto_mies": b}))
        w.append(("umowa_zlecenie", {"brutto_mies": b, "chorobowa": b != 8000}))
    for forma in ("skala", "liniowy", "ryczalt"):
        for przychod, koszty, zus in ((60_000, 0, "start"), (90_000, 12_000, "maly"), (180_000, 24_000, "duzy"), (323_999, 0, "duzy"), (600_000, 60_000, "duzy"), (30_000, 20_000, "duzy")):
            d = {"forma": forma, "przychod": przychod, "koszty": koszty, "zus": zus}
            w.append(("dzialalnosc", {**d, "stawka_ryczaltu": los.choice(oki.STAWKI_RYCZALTU)} if forma == "ryczalt" else d))
    for forma in ("uop", "skala", "liniowy", "ryczalt"):
        w += [("ulga_na_powrot", {"kwota_mies": k, "forma": forma}) for k in (5000, 7127.34, 12_000, 30_000)]
    w.append(("ulga_na_powrot", {"kwota_mies": 15_000, "forma": "skala", "koszty_mies": 2000, "zus": "maly"}))
    for i in range(12):
        tr, stan = [], {}
        for j in range(14):
            ins, rach = los.choice(("AAA", "BBB")), los.choice(("", "2"))
            mam = stan.get((ins, rach), 0)
            data = f"{2024 + j // 5}-{1 + (j % 5) * 2:02d}-{los.randint(1, 28):02d}"
            typ = "sprzedaz" if mam > 1 and los.random() < 0.5 else "kupno"
            n = los.randint(1, mam) if typ == "sprzedaz" else los.randint(1, 60)
            stan[ins, rach] = mam + (n if typ == "kupno" else -n)
            tr.append(t(typ, data, n, round(los.uniform(20, 400), 2), ins, kurs=round(los.uniform(3.5, 4.8), 4), prowizja=los.choice((0, 1, 4.9)), rachunek=rach))
        straty = [{"rok": 2020, "kwota": 5000}, {"rok": 2023, "kwota": 3000.5, "odliczono_dotad": 1000}, {"rok": 2024, "kwota": 900, "jednorazowo": True}][: i % 4]
        w.append(("pit38", {"rok": 2025 + i % 2, "transakcje": tr, "straty": straty}))
    w += [("dywidenda", {"brutto": b, "kurs": k, "pobrano": s, "limit_odliczenia": l}) for b, k, s, l in (
        (250, 4.25, 0, 0.15), (1234.56, 3.9123, 0.15, 0.15), (80, 4.3, 0.26375, 0.15), (80, 4.3, 0.26375, 0.19), (500, 1, 0.1, 0.35))]
    for tryb in ("okres", "rata", "rata_plus_roznica"):
        w += [("nadplata_kredytu", {"tryb": tryb, **d}) for d in (
            {"kapital": 400_000, "oprocentowanie": 0.0725, "miesiecy": 300, "nadplata_mies": 500}, {"kapital": 250_000, "oprocentowanie": 0.061, "miesiecy": 240, "nadplata_jednorazowa": 50_000},
            {"kapital": 100_000, "oprocentowanie": 0.05, "miesiecy": 60}, {"kapital": 300_000, "oprocentowanie": 0.08, "miesiecy": 360, "nadplata_mies": 200, "nadplata_jednorazowa": 20_000, "miesiac_jednorazowej": 30},
            {"kapital": 50_000, "oprocentowanie": 0.09, "miesiecy": 48, "nadplata_mies": 60_000}, {"kapital": 360_000, "oprocentowanie": 0.0, "miesiecy": 360, "nadplata_mies": 100},
            {"kapital": 1, "oprocentowanie": 0.07, "miesiecy": 1})]
    w += [("krach_w_zlotych", {"rok_startu": r, "lata": n, "kwota": k, "wplata_roczna": x}) for r, n, k, x in (
        (2000, 26, 10_000, 0), (2000, 10, 0, 6000), (2008, 15, 50_000, 12_000), (2020, 6, 1000, 100), (2022, 1, 7_777, 0), (2022, 4, 10_000, 0), (2025, 1, 10_000, 0), (2001, 25, 0, 1))]
    for konto in coast.KONTA:
        w += [("coast_fire", {"konto": konto, **d}) for d in (
            {"wiek": 30, "wydatki_mies": 6000, "emerytura_zus_mies": 3000, "kapital_teraz": 100_000, "wplata_mies": 2000, "dochod_barista_mies": 4000},
            {"wiek": 25, "wydatki_mies": 5000, "wiek_docelowy": 50, "zwrot_realny": 0.055, "stopa_wyplaty": 0.035, "wplata_mies": 1500},
            {"wiek": 50, "wydatki_mies": 4000, "wiek_docelowy": 67, "emerytura_zus_mies": 4500, "kapital_teraz": 1000},
            {"wiek": 45, "wydatki_mies": 7000, "wplata_mies": 100, "inflacja": 0.05, "dochod_barista_mies": 9000})]
    mix = lambda a, o, z, g: {"akcje": a, "obligacje": o, "zloto": z, "gotowka": g}      # noqa: E731
    w += [("block_bootstrap_pln", {"sciezek": 500, **d}) for d in (
        {"udzialy": mix(60, 30, 10, 0), "lata": 20, "start": 100_000, "wplata_mies": 1000, "blok": 12, "sciezek": 5000},
        {"udzialy": mix(60, 30, 10, 0), "lata": 20, "start": 100_000, "wplata_mies": 1000, "blok": 24, "koszt": 0.005},
        {"udzialy": {"akcje": 1}, "lata": 30, "start": 0, "wplata_mies": 500, "blok": 24, "seed": 1}, {"udzialy": {"obligacje": 1}, "lata": 10, "start": 50_000, "seed": 7},
        {"udzialy": {"zloto": 1}, "lata": 15, "start": 10_000, "blok": 24, "seed": 4294967295}, {"udzialy": {"gotowka": 1}, "lata": 5, "start": 30_000, "seed": 0},
        {"udzialy": mix(0.4, 0.4, 0.1, 0.1), "lata": 30, "start": 1_000_000, "wplata_mies": -4000, "blok": 12}, {"udzialy": mix(1, 1, 0, 0), "lata": 30, "start": 1_000_000, "wplata_mies": -3000, "blok": 24, "koszt": 0.01},
        {"udzialy": {"akcje": 80, "gotowka": 20}, "lata": 7, "start": 200_000, "wplata_mies": -9000, "blok": 1}, {"udzialy": mix(25, 25, 25, 25), "lata": 1, "start": 1, "blok": 7, "sciezek": 101})]
    w += [("korelacje_pln", {"okno": o}) for o in (1, 12, 36)]
    return w


def xirr_z_konstrukcji() -> list:
    """Wpłaty o losowych datach rosną według z góry ustalonej stopy, więc szukana stopa jest znana, zanim cokolwiek ją policzy."""
    los, w = random.Random(7), []
    for stopa in (-0.6, -0.15, -0.02, 0.0125, 0.045, 0.08, 0.13, 0.27, 0.9, 4.0):
        dni = sorted(los.sample(range(0, 2500), los.randint(2, 30)))
        koniec, baza = dni[-1] + los.randint(20, 900), date(2018, 1, 1)
        wplaty = [(d, -los.randint(100, 20_000)) for d in dni]
        razem = sum(-k * (1 + stopa) ** ((koniec - d) / 365) for d, k in wplaty)
        razem = round(razem, 6)
        w.append(("xirr", przeplywy(*(((baza + timedelta(d)).isoformat(), k) for d, k in wplaty), ((baza + timedelta(koniec)).isoformat(), razem)), {"stopa": stopa}))
    return w


def _krotko(v):
    return [round(x, 4) for x in v] if isinstance(v, list) else round(v, 8) if isinstance(v, float) else v


@lru_cache(maxsize=1)
def wektory() -> dict:
    lista = [{"funkcja": f, "dane": d, "wynik": w, "wzorzec": "reczny", "rachunek": r} for f, d, w, r in RECZNE]
    lista += [{"funkcja": f, "dane": d, "wynik": w, "wzorzec": "konstrukcja"} for f, d, w in xirr_z_konstrukcji()]
    lista += [{"funkcja": f, "dane": d, "blad": True, "wzorzec": "reczny"} for f, d in BLEDY]
    lista += [{"funkcja": f, "dane": d, "wynik": {k: _krotko(v) for k, v in SERWER[f](**d).items()}, "wzorzec": "serwer"} for f, d in siatka()]
    return {"wersja": "2027.1", "opis": "Złote wektory wspólnych wzorów. Kwoty w zł, stopy jako ułamek. `blad`: funkcja ma odrzucić dane. "
            "`reczny`: wynik policzony na kartce (tylko podane pola), `konstrukcja`: dane zbudowane ze znanej "
            "z góry odpowiedzi, `serwer`: wynik serwera polski-finanse-mcp, czyli osobnego kodu.",
            "tolerancja": {"kwoty_zl": 0.01, "stopy": 0.0001}, "wektory": [{"id": f"{i:03d}-{x['funkcja']}", **x} for i, x in enumerate(lista, 1)]}


def pliki() -> dict:
    p = json.dumps(parametry(), ensure_ascii=False, indent=1) + "\n"
    typ = ("export interface ParametryObligacji {\n  miesiecy: number; okres_mies: number; kapitalizacja: boolean; typ: string; pierwsza: number;\n"
           "  marza: number; odsetki_wykup: number; oplata: number; oplata_tryb: string;\n}\n\n")
    ts = ("// Plik zbudowany przez scripts/zbuduj_core.py, nie edytuj ręcznie.\n" + typ + "const DANE = " + p.rstrip() + ";\n\n"
          'export type Params = Omit<typeof DANE, "obligacje" | "krach" | "dywidendy_umowa"> & {\n  dywidendy_umowa: Record<string, number>;\n  obligacje: Record<string, ParametryObligacji>;\n'
          "  krach: { akcje_usd: Record<string, number>; usdpln: Record<string, number>; inflacja: Record<string, number> };\n};\n\nexport const PARAMS: Params = DANE;\n")
    w = wektory()
    glowa = json.dumps({k: v for k, v in w.items() if k != "wektory"}, ensure_ascii=False, indent=1)[:-2]
    gv = glowa + ',\n "wektory": [\n' + ",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in w["wektory"]) + "\n ]\n}\n"
    d = {PACZKI / "polski-finanse-core-py/src/polski_finanse_core/params_2027.json": p, PACZKI / "polski-finanse-core-ts/src/params2027.ts": ts, WEKTORY: gv}
    h = json.dumps({k: v for k, v in wzorzec_bootstrap.H.items()}, ensure_ascii=False, indent=1)
    h = re.sub(r"\[\s+([-\d.e,\s]+?)\s+\]", lambda m: "[" + re.sub(r"\s+", " ", m[1]) + "]", h)      # liczby w jednej linii
    d[PACZKI / "polski-finanse-core-py/src/polski_finanse_core/historia_pln.json"] = h + "\n"
    d[PACZKI / "polski-finanse-core-ts/src/historiaPln.ts"] = (
        "// Plik zbudowany przez scripts/zbuduj_core.py, nie edytuj ręcznie. Źródła i podpisy autorów są w danych.\n"
        "export interface HistoriaPln {\n  od: string;\n  zwroty: Record<\"akcje\" | \"obligacje\" | \"zloto\" | \"gotowka\", readonly number[]>;\n  inflacja: readonly number[];\n}\n\n"
        "export const HISTORIA_PLN = " + h + " satisfies HistoriaPln & Record<string, unknown>;\n")
    readme = PACZKI / "README.md"
    if readme.exists():   # npm i pip pokazują README z folderu pakietu, więc każdy pakiet dostaje kopię
        d |= {PACZKI / x / "README.md": readme.read_text(encoding="utf-8") for x in ("polski-finanse-core-py", "polski-finanse-core-ts")}
    return d


def prawie_rowne(a, b) -> bool:
    """Równe z dokładnością do 0,000001: ostatnie cyfry potęg i logarytmów różnią się między systemami."""
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(prawie_rowne(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(prawie_rowne, a, b))
    if isinstance(a, float) and isinstance(b, (int, float)) or isinstance(b, float) and isinstance(a, int):
        return abs(a - b) <= 1e-6
    return a == b


def nieaktualne() -> list:
    def zgodny(f, s):
        if not f.exists():
            return False
        jest = f.read_text(encoding="utf-8")
        return jest == s or f == WEKTORY and prawie_rowne(json.loads(jest), json.loads(s))
    return [f for f, s in pliki().items() if not zgodny(f, s)]


if __name__ == "__main__":
    stare = nieaktualne()
    if "--sprawdz" in sys.argv:
        print("nieaktualne: " + ", ".join(f.name for f in stare) if stare else "pakiety aktualne")
        sys.exit(1 if stare else 0)
    for f, s in pliki().items():
        f.write_text(s, encoding="utf-8", newline="\n")
    print(f"wektory: {len(wektory()['wektory'])}")
