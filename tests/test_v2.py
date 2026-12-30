"""Testy v0.2: narzędzia 8–10 (zerwanie obligacji, emerytura SWR, PPK) i klient oficjalnego SDK `mcp` dla wszystkich
10 narzędzi.

Wzorce: tests/wzorce/wzorzec_emerytura_ts.json wygenerowany 18.12.2026 z kalkulatora #13 (src/math/emerytura.ts,
node --experimental-strip-types). Zerwanie obligacji sprawdzane 1:1 z portem kalkulatora #14 (obligacje.py, którego
wzorce są w test_narzedzia.py) i z przykładem MF ze strony EDO (101,75 zł). PPK: przykład mediany 7 575 zł brutto
(3 671,50 zł w pierwszym roku) i rachunki ręczne przy stopie 0%.
"""
import asyncio
import json
import math
import os
import sys
from pathlib import Path

import pytest

from finanse_pl_mcp import emerytura as E, narzedzia as N, obligacje as O, ppk, zamiana as Z
from finanse_pl_mcp.narzedzia import FUNKCJE, NARZEDZIA

SRC = str(Path(__file__).resolve().parents[1] / "src")
LICZBA_NARZEDZI = 128  # v1.1: +2 (refinansowanie, PPK zwrot); v1.2: +3 (800+, czekanie, auto); v1.3: +2 (PIT-38, WHT); v1.4: +2 (4/5 etatu, TER i Acc/Dist); v2.1: +6; v3.0: +7; v4.0: +1; v5.0: +6; v5.2: +4; potem +3 (GUS i NBP); v7.0: +19; v8.0: +26
WZ_E = json.loads((Path(__file__).parent / "wzorce" / "wzorzec_emerytura_ts.json").read_text(encoding="utf-8"))


def blisko(a, b, tol=1e-6):
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=tol)


# ================================================================ 8. policz_zamiane_obligacji
@pytest.mark.parametrize("kod", O.KODY)
def test_stara_seria_od_zera_1do1_z_portem_kalkulatora(kod):
    """Stara seria kupiona dziś po stopach z oferty = dokładnie ścieżka z obligacje.py, w każdym miesiącu."""
    o = O.obligacja(kod)
    for konto in ("zwykle", "ike"):
        for m in range(1, o["miesiecy"] + 1):
            a = Z.sciezka_starej(o, 0, 50, [o["pierwsza"]], 0.035, konto, m)["gotowka"]
            b = O.symuluj_obligacje(o, 5_000, m, 0.035, konto)["koniec"]
            assert blisko(a, b), (kod, konto, m)


def test_przyklad_mf_101_75_zl():
    # obligacjeskarbowe.pl, strona EDO: 100 zł + 4,16 zł odsetek − 2 zł opłaty − 0,41 zł podatku = 101,75 zł
    edo = O.obligacja("EDO")
    w = Z.wykup_teraz(edo, 5, 1, [0.0416 * 12 / 5], 0.0, "zwykle", oplata_zl=2.0)
    assert round(w["gotowka"], 2) == 101.75
    assert round(w["podatek"], 2) == 0.41 and w["oplaty"] == 2.0


def test_zamiana_swiezej_serii_na_te_sama_nic_nie_zmienia():
    w = N.policz_zamiane_obligacji({"stara_kod": "EDO", "kwota_nominalna": 10_000, "miesiace_od_zakupu": 0})["wynik"]
    assert w["zerwanie_dzis"]["koszt_zerwania"] == 0
    assert blisko(w["roznica_zamiana_minus_trzymanie"], 0)
    assert w["wygrywa"] == "trzymanie"


def test_edo_z_marza_1_25_koszt_zerwania_i_break_even():
    # 200 szt. EDO, 30 mies., lata 7,25% / 6,25% / 5,00%: V = 100 × 1,0725 × 1,0625 × (1 + 5% × 6/12) = 116,8024
    w = N.policz_zamiane_obligacji({"stara_kod": "EDO", "kwota_nominalna": 20_000, "miesiace_od_zakupu": 30,
                                    "oprocentowanie_okresow": [7.25, 6.25, 5.0], "marza_starej": 1.25,
                                    "oplata_wykupu_starej_zl": 2, "inflacja": 3})["wynik"]
    z = w["zerwanie_dzis"]
    narosle = 100 * 1.0725 * 1.0625 * 1.025 - 100
    assert z["oplata_za_wykup"] == 400
    assert blisko(z["podatek_belki"], 0.19 * 200 * (round(narosle, 2) - 2))
    assert z["sztuk_nowej"] == 223 and w["horyzont_miesiace"] == 90
    assert w["wygrywa"] == "zamiana" and w["break_even_miesiac"] == 54
    # od break-even do końca horyzontu zamiana nie przegrywa
    assert all(x["zamien"] >= x["trzymaj"] for x in w["co_12_miesiecy"] if x["miesiac"] >= 54)


def test_wyzsza_marza_starej_serii_trzymanie_wygrywa():
    w = N.policz_zamiane_obligacji({"stara_kod": "EDO", "sztuk": 100, "miesiace_od_zakupu": 40,
                                    "oprocentowanie_okresow": [7.0, 6.5, 6.0, 5.5], "marza_starej": 3.0,
                                    "inflacja": 3})["wynik"]
    assert w["wygrywa"] == "trzymanie" and w["break_even_miesiac"] is None


def test_coi_po_pierwszym_roku_pelna_oplata_nawet_ponad_odsetki():
    coi = O.obligacja("COI")
    s = Z.stan_sztuki(coi, 13, [0.0475, 0.045], 0.03)      # miesiąc po kuponie: narosło 0,375 zł
    assert blisko(s["narosle"], 0.38) and s["oplata"] == 2
    s1 = Z.stan_sztuki(coi, 5, [0.0475], 0.03)            # 1. rok: opłata do wysokości odsetek
    assert blisko(s1["oplata"], min(2, 1.98))


def test_zerwanie_na_ike_bez_belki():
    a = dict(stara_kod="TOS", kwota_nominalna=10_000, miesiace_od_zakupu=20, oprocentowanie_okresow=[6.6, 6.6])
    zw = N.policz_zamiane_obligacji(a)["wynik"]["zerwanie_dzis"]
    ike = N.policz_zamiane_obligacji({**a, "konto": "ike"})["wynik"]["zerwanie_dzis"]
    assert ike["podatek_belki"] == 0 and zw["podatek_belki"] > 0
    assert ike["oplata_za_wykup"] == zw["oplata_za_wykup"] == 100


def test_zamiana_bledy_wejscia():
    with pytest.raises(ValueError, match="zamiana w terminie"):
        N.policz_zamiane_obligacji({"stara_kod": "TOS", "sztuk": 1, "miesiace_od_zakupu": 36})
    with pytest.raises(ValueError, match="rozpoczętego okresu"):
        N.policz_zamiane_obligacji({"stara_kod": "EDO", "sztuk": 1, "miesiace_od_zakupu": 30,
                                    "oprocentowanie_okresow": [7.25]})
    with pytest.raises(ValueError, match="horyzont"):
        N.policz_zamiane_obligacji({"stara_kod": "TOS", "sztuk": 1, "miesiace_od_zakupu": 30, "horyzont_miesiace": 7,
                                    "oprocentowanie_okresow": [6.6, 6.6, 6.6]})
    with pytest.raises(ValueError, match="nieznana obligacja"):
        N.policz_zamiane_obligacji({"stara_kod": "XYZ", "sztuk": 1, "miesiace_od_zakupu": 3})


# ================================================================ 9. policz_emeryture_swr_pln
def test_69_okien_1928_1996():
    o = E.okna30(0.6, 0.04)
    assert (o["okien"], o["od"], o["do"]) == (69, 1928, 1996)
    assert len(E.USA) == 98 and E.USA[0][0] == 1928 and E.USA[-1][0] == 2025


@pytest.mark.parametrize("waga", ["1", "0.8", "0.6", "0.5"])
def test_okna_i_safemax_1do1_z_kalkulatorem_ts(waga):
    sm = E.safemax(float(waga))
    assert blisko(sm["stopa"], WZ_E["safemax"][waga]["stopa"], 1e-15)
    assert sm["rok_startu"] == WZ_E["safemax"][waga]["rokStartu"]
    for s in ("0.03", "0.035", "0.04", "0.05"):
        o, wz = E.okna30(float(waga), float(s)), WZ_E["okna"][f"{waga}|{s}"]
        assert o["lata_porazek"] == wz["lataPorazek"] and o["najgorszy_start"] == wz["najgorszyStart"]
        assert blisko(o["mediana_konca"], wz["medianaKonca"], 1e-12)
        assert blisko(o["najgorszy_koniec"], wz["najgorszyKoniec"], 1e-12)


def test_safemax_jak_w_kompendium():
    # KOMPENDIUM_BEN_NICK_PLN.md: 100% akcji 3,52% (start 1929), 60/40 z EDO 4,20% (start 1966)
    assert round(E.safemax(1.0)["stopa"] * 100, 2) == 3.52 and E.safemax(1.0)["rok_startu"] == 1929
    assert round(E.safemax(0.6)["stopa"] * 100, 2) == 4.20 and E.safemax(0.6)["rok_startu"] == 1966


def test_emerytura_1do1_z_kalkulatorem_ts():
    for c in WZ_E["emerytura"]:
        d, wz = c["wejscie"], c["wynik"]
        w = E.emerytura(d["wyplata"], d["zus"], d["stopa"], d["konto"], d["kapitalTeraz"], d["wplataMies"],
                        d["zwrotRealny"])
        assert blisko(w["kapital_cel"], wz["kapitalCel"], 1e-6)
        assert w["miesiecy_do_celu"] == wz["miesiecyDoCelu"]
        assert blisko(w["udzial_zysku"], wz["udzialZysku"], 1e-9)


def test_kapital_900_tys_i_czas_dojscia():
    w = N.policz_emeryture_swr_pln({"wyplata_netto_mies": 5000, "zus_mies": 2000, "kapital_teraz": 50_000,
                                    "wplata_mies": 2000})["wynik"]
    assert w["kapital_potrzebny"] == pytest.approx(900_000)     # 12 × 3000 / 4%
    assert w["miesiecy_do_celu"] == 233
    p = w["przezywalnosc_30_lat_USA_1928_2025"]
    assert set(p) == {"100/0", "80/20", "60/40", "50/50"}
    assert p["60/40"]["przetrwalo_okien"] == 69 and p["100/0"]["SAFEMAX_rok_startu"] == 1929


def test_zwykle_konto_wymaga_wiecej_kapitalu_niz_ike():
    a = {"wyplata_netto_mies": 5000, "zus_mies": 2000, "kapital_teraz": 50_000, "wplata_mies": 2000}
    ike = N.policz_emeryture_swr_pln(a)["wynik"]
    zw = N.policz_emeryture_swr_pln({**a, "konto": "zwykle"})["wynik"]
    assert zw["kapital_potrzebny"] > ike["kapital_potrzebny"]
    assert 0 < zw["udzial_zysku_w_wyplacie"] < 1


def test_porazki_przy_5_proc_i_zus_pokrywa_wszystko():
    w = N.policz_emeryture_swr_pln({"wyplata_netto_mies": 4000, "stopa_wyplaty": 5, "portfel": "100/0"})["wynik"]
    assert w["przezywalnosc_30_lat_USA_1928_2025"]["100/0"]["lata_startu_porazek"]
    assert w["stopy_dla_portfela_100/0"]["5,0%"]["porazek"] > 0
    z = N.policz_emeryture_swr_pln({"wyplata_netto_mies": 3000, "zus_mies": 3500})["wynik"]
    assert z["kapital_potrzebny"] == 0 and z["miesiecy_do_celu"] == 0


def test_emerytura_bledy_wejscia():
    with pytest.raises(ValueError, match="portfel"):
        N.policz_emeryture_swr_pln({"wyplata_netto_mies": 5000, "portfel": "70/30"})
    with pytest.raises(ValueError, match="wyplata_netto_mies"):
        N.policz_emeryture_swr_pln({})


# ================================================================ 10. policz_ppk_zostac_czy_wypisac
def test_ppk_mediana_7575_pierwszy_rok_3671_50():
    # mozg/pojecia/ppk-i-doplaty.md: 151,50 + 113,63 zł/mies., rok 1 818 + 1 363,50 + 490 = 3 671,50 zł
    w = N.policz_ppk_zostac_czy_wypisac({"pensja_brutto": 7575})["wynik"]
    assert w["miesiecznie"]["pracownik"] == pytest.approx(151.50)
    assert w["miesiecznie"]["pracodawca"] == pytest.approx(113.625)
    assert w["pierwszy_rok"]["razem"] == pytest.approx(3671.50)
    assert w["miesiecznie"]["pit_od_wplaty_pracodawcy"] == pytest.approx(113.625 * 0.12)


def test_prog_doplaty_rocznej_2027_art32():
    assert ppk.prog_doplaty(4950, False) == pytest.approx(1039.50)   # 3,5% × 6 × 4 950 zł
    assert ppk.prog_doplaty(4950, True) == pytest.approx(259.875)    # 25% tej kwoty (ust. 3)
    # kontrola wsteczna z 2024: 3,5% × 6 × 4 242 zł = 890,82 zł (próg podawany przez prasę)
    assert ppk.prog_doplaty(4242, False) == pytest.approx(890.82)


def test_ppk_stopa_zero_rachunek_reczny():
    # 2 lata, 5 000 zł: 24 × (100 + 75) + 250 powitalna + 240 za rok 1 (wpływa w 16. mies.; za rok 2 już po horyzoncie)
    w = N.policz_ppk_zostac_czy_wypisac({"pensja_brutto": 5000, "horyzont_lat": 2, "stopa_zwrotu": 0,
                                         "oplata_roczna": 0, "alternatywa_oplata": 0})["wynik"]
    assert w["zostac_do_60"]["do_reki"] == pytest.approx(24 * 175 + 250 + 240)
    assert w["doplaty_roczne_w_horyzoncie"] == 1
    z = w["zostac_zwrot_przed_60"]
    assert z["podatek_belki"] == 0
    assert z["do_reki"] == pytest.approx(24 * 100 + 0.7 * 24 * 75)
    assert z["do_zus"] == pytest.approx(0.3 * 24 * 75) and z["do_funduszu_pracy"] == pytest.approx(490)
    wyp = w["wypisac_i_inwestowac_samemu"]
    assert wyp["do_reki"] == pytest.approx(24 * (100 + 75 * 0.12))
    assert w["wplaty"]["wlasne_pieniadze"] == pytest.approx(wyp["wplaty"])


def test_ppk_zwrot_przed_60_podzial_art105():
    w = N.policz_ppk_zostac_czy_wypisac({"pensja_brutto": 9000, "horyzont_lat": 15, "stopa_zwrotu": 6})["wynik"]
    v, z = w["wartosci"], w["zostac_zwrot_przed_60"]
    zysk = (v["z_wplat_pracownika"] - w["wplaty"]["pracownik"]) + 0.7 * (v["z_wplat_pracodawcy"] - w["wplaty"]["pracodawca"])
    assert z["podatek_belki"] == pytest.approx(0.19 * zysk)
    assert z["do_reki"] + z["podatek_belki"] + z["do_zus"] + z["do_funduszu_pracy"] == pytest.approx(
        w["zostac_do_60"]["do_reki"])


def test_ppk_ranking_przy_typowych_zalozeniach():
    w = N.policz_ppk_zostac_czy_wypisac({"pensja_brutto": 7575, "horyzont_lat": 20})["wynik"]
    assert w["ranking_do_reki"] == ["zostac_do_60", "zwrot_przed_60", "wypisac"]
    assert w["zostac_do_60"]["na_zlotowke_wlasna"] > w["wypisac_i_inwestowac_samemu"]["na_zlotowke_wlasna"]
    assert w["doplaty_roczne_w_horyzoncie"] == 19


def test_ppk_pit_32_podnosi_koszt_wlasny():
    a = N.policz_ppk_zostac_czy_wypisac({"pensja_brutto": 15_000, "prog_pit": 12})["wynik"]
    b = N.policz_ppk_zostac_czy_wypisac({"pensja_brutto": 15_000, "prog_pit": 32})["wynik"]
    assert b["wplaty"]["wlasne_pieniadze"] > a["wplaty"]["wlasne_pieniadze"]
    assert b["miesiecznie"]["koszt_netto_pracownika"] == pytest.approx(300 + 225 * 0.32)


def test_ppk_obnizona_wplata_tylko_do_1_2_minimalnej():
    with pytest.raises(ValueError, match="art. 27 ust. 2"):
        N.policz_ppk_zostac_czy_wypisac({"pensja_brutto": 7000, "wplata_pracownika": 0.5})
    w = N.policz_ppk_zostac_czy_wypisac({"pensja_brutto": 5000, "wplata_pracownika": 0.5})["wynik"]
    assert w["obnizona_wplata"] is True and w["prog_doplaty_rocznej_zl"] == pytest.approx(259.875)
    assert w["pierwszy_rok"]["doplata_roczna"] == 240      # 12 × (25 + 75) = 1 200 zł ≥ 259,88 zł


def test_ppk_bledy_wejscia():
    with pytest.raises(ValueError, match="prog_pit"):
        N.policz_ppk_zostac_czy_wypisac({"pensja_brutto": 5000, "prog_pit": 18})
    with pytest.raises(ValueError, match="alternatywa_konto"):
        N.policz_ppk_zostac_czy_wypisac({"pensja_brutto": 5000, "alternatywa_konto": "oki"})


# ================================================================ wszystkie 10: schematy i SDK
PRZYKLADY = {
    "policz_oki_2027": ({"srednia_bez_zwolnienia": 92296.94070933053},
                        lambda w: w["podatek_2027"]["do_zaplaty_zl"] == 785),
    "sprawdz_aktywo_w_oki": ({"aktywo": "VWCE"}, lambda w: w["koszyk"] == "bez zwolnienia"),
    "kolejnosc_kont_2027": ({"kwota": 200_000, "prog_pit": 32}, lambda w: "10 lat" in w["horyzonty"]),
    "porownaj_obligacje_skarbowe": ({"kwota": 10_000, "horyzont_lata": 1, "inflacja": 3},
                                    lambda w: len(w["ranking_zwykle_konto"]) == 8),
    "nadplata_kredytu_vs_etf": ({"saldo_kredytu": 400_000, "oprocentowanie": 6.5, "lata_do_konca": 25,
                                 "nadwyzka_miesieczna": 1000}, lambda w: w["majatek_po_okresie_kredytu"]["wygrywa"]),
    "policz_rebalancing_bez_belki": ({"portfel": [{"nazwa": "akcje", "wartosc": 60_000, "waga_docelowa": 60},
                                                  {"nazwa": "obligacje", "wartosc": 30_000, "waga_docelowa": 40}],
                                      "doplata": 5000}, lambda w: w["doplata_zl"] == 5000),
    "wyciagnij_koszty_z_kid": ({"tekst": "Koszty bieżące 1,85% wartości inwestycji rocznie."},
                               lambda w: abs(w["koszt_roczny_liczony"] - 0.0185) < 1e-12),
    "policz_zamiane_obligacji": ({"stara_kod": "EDO", "kwota_nominalna": 20_000, "miesiace_od_zakupu": 30,
                                  "oprocentowanie_okresow": [7.25, 6.25, 5.0], "marza_starej": 1.25,
                                  "oplata_wykupu_starej_zl": 2}, lambda w: w["break_even_miesiac"] == 54),
    "policz_emeryture_swr_pln": ({"wyplata_netto_mies": 5000, "zus_mies": 2000}, lambda w: w["kapital_potrzebny"] == 900_000),
    "policz_ppk_zostac_czy_wypisac": ({"pensja_brutto": 7575}, lambda w: abs(w["pierwszy_rok"]["razem"] - 3671.5) < 1e-9),
    "refinansowanie_kredytu_pl": ({"kwota_pozostala": 400_000, "lata_pozostale": 20, "oprocentowanie_stare": 7.02,
                                   "oprocentowanie_nowe": 6.02}, lambda w: w["miesiac_zwrotu"] == 9),
    "ppk_zostac_czy_zwrot_pl": ({"pensja_brutto": 7574.76, "lata": 7},
                                lambda w: round(w["bez_ppk_w_kieszeni"]["lacznie"]) == 13_871),
    "osiemset_plus_18_lat_pl": ({}, lambda w: round(w["nominalnie"]["ROD"]) == 253_130),
    "koszt_czekania_start_pl": ({"wiek": 40, "zwloka_lat": 5}, lambda w: round(w["potrzebna_wplata"]) == 1550),
    "auto_nowe_vs_uzywane_pl": ({"cena_nowe": 120000, "spadek_1_rok_nowe": 20, "spadek_roczny_nowe": 11, "spalanie_nowe": 6.5, "ubezpieczenie_nowe": 3200, "serwis_nowe": 1500}
                                | {"cena_uzywane": 66000, "spadek_roczny_uzywane": 9, "spalanie_uzywane": 7.0, "ubezpieczenie_uzywane": 2200, "serwis_uzywane": 3000}, lambda w: round(w["przewaga_tanszego_z_inwestowaniem"]["roznica"]) == 70_629),
    "pit38_fifo_pl": ({"transakcje": [{"typ": "kupno", "data": "2026-01-02", "instrument": "VWCE", "ilosc": 10,
                                       "cena": 100, "kurs": 4.3},
                                      {"typ": "sprzedaz", "data": "2026-06-01", "instrument": "VWCE", "ilosc": 10,
                                       "cena": 110, "kurs": 4.3}]}, lambda w: w["podatek_zl"] == 82),
    "dywidenda_zagraniczna_wht_pl": ({"brutto": 100, "kurs": 4.0, "stawka_pobrana_pct": 15, "kraj": "USA"},
                                     lambda w: w["doplata_pit38_zl"] == 16),
    "cztery_piate_etatu_pl": ({"pensja_brutto": 8000}, lambda w: round(w["koszt_jednego_dnia"]) == 252),
    "oplata_tfi_vs_etf_i_acc_dist_pl": ({}, lambda w: round(
        w["acc_vs_dist_zwykle_konto"]["dywidenda 4%"]["30 lat"]["przewaga_acc"]) == 83_726),
    "kalkulator_uop_vs_jdg_2027": ({"pensja_brutto": 12_000, "koszty_firmowe_mies": 500},
                                   lambda w: w["faktura_rowna_etatowi_mies"]["najnizsza"] == 14_840),
    "luka_emerytalna_zus": ({"wiek": 35, "zarobki_mies": 8000, "cel_netto_mies": 6000},
                            lambda w: round(w["wplata_mies"]["od_dzis"], 2) == 651.22),
    "porownaj_etf_pl": ({"etfy": ["VWCE", "SPYL", "ETFBW20TR"]}, lambda w: w["najtanszy"] == "SPYL"),
    "optymalizuj_kolejnosc_kont": ({"kwota_miesieczna": 3000, "pensja_brutto": 10_000, "poduszka_cel": 12_000},
                                   lambda w: [k["konto"] for k in w["kolejnosc_pierwszy_rok"]][:3] == ["poduszka", "PPK", "IKZE"]),
    "zerwij_czy_trzymaj_obligacje": ({"seria": "EDO", "data_zakupu": "2026-07-01", "data_wyceny": "2026-12-22",
                                      "oprocentowanie_okresow": [9.984], "oplata_zl": 2},
                                     lambda w: round(w["zerwanie_dzis_na_1_obligacje"]["na_reke"], 2) == 101.75),
    "wynajem_vs_etf": ({"cena_mieszkania": 500_000, "czynsz_mies": 2500},
                       lambda w: round(w["koszty_zakupu"]["razem"], 2) == 38_407.10),
    "sprawdz_fundusz_tfi": ({"kategoria": "akcje_polskie", "zwrot_3_lata_proc": 80, "zwrot_indeksu_3_lata_proc": 100},
                            lambda w: w["wyniki"]["3 lata"]["roznica_pp"] == -20),
    "ceny_mieszkan_miasto": ({"miasto": "warszawa"}, lambda w: w["cena_m2_zl"] == 17088.52 and round(w["pensji_netto_na_mieszkanie"], 1) == 127.9),
    "policz_dywidendy_vs_etf": ({"stopa_dywidendy": 4, "dochod_mies": 3000}, lambda w: round(w["kapital_na_dochod_z_dywidend"]["ike"]) == 900_000),
    "policz_rsu_espp": ({"liczba_akcji": 1000, "cena_akcji": 100, "kurs_nbp": 1, "stawka_pit": "32", "cena_sprzedazy": 130},
                        lambda w: round(w["sprzedaz_pozniej"]["na_reke_po_podatkach"], 2) == 92_300),
    "policz_leasing_co2_2027": ({"cena_netto": 185_000}, lambda w: w["wartosc_do_limitu"] == 206_275 and w["limit"] == 100_000),
    "policz_luke_zus": ({"rok_urodzenia": 1985, "plec": "kobieta"}, lambda w: round(100 * w["podstawowy"]["stopa_zastapienia"], 1) == 30.4),
    "koszt_brokera_ike_ikze_oki": ({"kwota": 500, "rynek": "etf_zagranica"}, lambda w: w["brokerzy"][0]["koszt_zakupu"] == 0.5 and w["brokerzy"][3]["koszt_zakupu"] == 2.5),
    "policz_koszt_auta_tco": ({"cena": 100000, "wartosc_na_koniec": 60000, "lata": 2, "km_rocznie": 10000, "zuzycie_na_100_km": 6, "cena_energii": 7,
                               "oc_ac_rocznie": 2000, "serwis_rocznie": 1000, "stopa_alternatywna": 0}, lambda w: round(w["razem"]) == 54_400),
    "ulga_na_powrot": ({"kwota_mies": 20_000, "forma": "ryczalt"}, lambda w: round(w["zysk_rocznie"], 2) == 9_285.95),
    "podatki_pensja_2027": ({"kwota_mies": 10_000}, lambda w: round(w["rok"]["na_reke"], 2) == 85_762.92),
    "krach_historyczny_pln": ({"rok_startu": 2008, "lata": 1}, lambda w: round(w["na_koniec"]["wartosc"], 2) == 7717.71),
    "kolejnosc_zwrotow_emerytura": ({"kapital": 100_000, "stopa_wyplaty": 10, "zwroty_realne": [-50, 100], "lat_bufora": 1},
                                    lambda w: round(w["strategie"]["same_akcje"]["w_tej_kolejnosci"]["koniec"]) == 70_000),
    "coast_fire_pl": ({"wiek": 40, "wydatki_mies": 1000, "zwrot_realny": 0}, lambda w: round(w["coast_dzis"]) == 360_000),
    "obligacje_drabina": ({"kwota": 40_000}, lambda w: [t["sztuk"] for t in w["transze"]] == [100] * 4),
    "kolejnosc_wyplat_emerytura_60_90": ({"koszyki": {"ike": 1_200_000}, "wyplata_miesieczna": 2000, "stopa_zwrotu": 0, "inflacja": 0},
                                         lambda w: w["strategie"]["proporcjonalnie"]["podatki_do_90_lat"] == 0 and round(w["strategie"]["proporcjonalnie"]["zostaje_w_wieku_90_lat"]) == 480_000),
    "prog_odwrocenia_porownania": ({"typ": "lokata_vs_obligacje", "parametry": {"kod": "TOS", "miesiecy": 12, "konto": "ike"}},
                                   lambda w: w["powyzej_wygrywa"] == "lokata" and round(w["prog"], 4) == 0.034),
    "majatek_netto_percentyl_nbp": ({"aktywa": 0, "dlugi": 1000}, lambda w: w["gospodarstw_z_mniejszym_majatkiem"]["opis"] == "mniej niż 10%"),
    "polska_vs_ue_eurostat": ({"wskaznik": "koszt_mieszkania", "kraje": ["DE"]}, lambda w: w["kraje"]["PL"]["ostatnia_wartosc"] == 15.8 and w["kraje"]["DE"]["ostatnia_wartosc"] == 24.1),
    "percentyl_zarobkow_gus": ({"kwota": 7574.76}, lambda w: round(w["miejsce_w_polsce"]["zarabia_mniej"], 9) == 0.5),
    "powiat_finanse_gus": ({"powiat": "Kraków"}, lambda w: w["mediana_pensji_brutto_zl"]["wartosc"] == 9090 and w["mediana_pensji_brutto_zl"]["miejsce_w_kraju"] == 2),
    "marza_bankow_nbp": ({}, lambda w: w["ostatni"]["roznica_pp"] == 3.07 and round(w["rok_odsetek_od_kwoty"]["lokata_po_belce"], 2) == 241.38),
    "czy_dostales_podwyzke_gus": ({"rok_od": 2025, "miesiac_od": 11, "pensja_kiedys": 5000, "pensja_dzis": 5155}, lambda w: abs(w["zmiana_po_inflacji"]) < 1e-9),
    "koszt_godziny_zycia": ({"netto": 6000, "godziny_tygodniowo": 36, "dojazd_min_dziennie": 48, "koszty_pracy_mies": 800, "koszt_zakupu": 1560}, lambda w: round(w["prawdziwa_stawka"], 9) == 30),
    "kula_sniezna_vs_lawina": ({"dlugi": [{"saldo": 1000, "oprocentowanie": 0, "rata": 100}, {"saldo": 2000, "oprocentowanie": 0, "rata": 100}], "doplata_mies": 100}, lambda w: w["lawina"]["miesiecy"] == 10),
    "koszty_tfi_oficjalne_kid": ({"kategoria": "akcje", "kwota": 10_000, "lata": 1, "zwrot_przed_kosztami": 0}, lambda w: round(w["fundusz_z_mediana"]["koszt_razem"], 6) == 281),
    "jdg_vs_spolka_2027": ({"przychod_rok": 200_000, "koszty_rok": 100_000, "na_zycie_mies": 3000, "wspolnicy": "kilku", "ksiegowosc_spolki_mies": 0},
                           lambda w: round(w["warianty"]["estonski"]["zostaje_razem"], 6) == 92_000),
    "timing_vs_dca_pln": ({"rok_startu": 2015, "lata": 11}, lambda w: w["miesiecy_z_cena_po_spadku"] == 0 and w["sposoby"]["czekanie"]["na_koniec"] == w["sposoby"]["gotowka"]["na_koniec"]),
    "anatomia_pensji_klin_pl": ({"brutto_mies": 9000}, lambda w: w["rok"]["pit"] == 7223 and w["dzien_od_ktorego_pracujesz_na_siebie"]["data"] == "28 maja"),
    "limit_30_krotnosci_miesiace": ({"brutto_mies": 30_000}, lambda w: w["miesiac_przekroczenia"] == "listopad" and round(w["mniej_skladek_w_roku"], 2) == 6644.53),
    "ryczalt_zdrowotna_klif_2027": ({"przychod_rok": 84_000}, lambda w: w["w_strefie_straty"] and round(w["progi"][0]["twoj_prog_przychodu"], 2) == 82_855.92),
    "dzialalnosc_nierejestrowana_limit_2027": ({"przychody_miesieczne": [3000, 4000, 4000, 5000, 5000, 5000], "koszty_proc": 20, "inny_dochod_rok": 60_000},
                                               lambda w: w["miesiac_przekroczenia"] == "czerwiec" and w["podatek_od_tej_dzialalnosci"] == 2496),
    "darowizna_spadek_sdz2": ({"kwota": 100_000, "od_kogo": "rodzic", "data": "2027-01-31"}, lambda w: w["podatek"] == 0 and w["podatek_gdy_popelnisz_blad"] == 3762 and w["termin"] == "2027-08-02"),
    "ulga_mieszkaniowa_5_lat": ({"cena_sprzedazy": 600_000, "koszty_sprzedazy": 10_000, "cena_zakupu": 400_000, "koszty_zakupu_i_remontu": 20_000, "rok_zakupu": 2023, "wydatki_na_wlasne_mieszkanie": 295_000},
                                lambda w: (w["podatek_bez_ulgi"], w["podatek_z_ulga"]) == (24_284, 12_142)),
    "obligacje_zamiana_starej_serii": ({"seria": "EDO0332"}, lambda w: w["marza_pp"] == 1.25 and w["miesiecy_do_wykupu"] == 63),
    "powiat_porownaj_380": ({"powiat_a": "Radom", "powiat_b": "Kielce"}, lambda w: w["a"]["mediana_ceny_m2_zl"] == 6941 and w["b"]["mediana_ceny_m2_zl"] == 9140),
    "koszt_dziecka_0_18_pl": ({}, lambda w: round(w["wydatki"]) == 341_363 and round(w["od_panstwa"]) == 178_508),
    "sprawdz_rade_empirycznie": ({"rada": "nadpłacaj kredyt zamiast inwestować"}, lambda w: w["id"] == "nadplata-kredytu" and w["werdykt"] == "zależy"),
    "para_wspolny_pit_i_limity_2027": ({"a_kwota_mies": 20_000, "b_zrodlo": "brak"}, lambda w: w["pit_osobno"] == 37_711 and w["pit_razem"] == 17_292),
    "cfo_tlh_multi_broker_fifo": ({"transakcje": [{"typ": "kupno", "data": "2026-02-02", "instrument": "AAA", "rachunek": "A", "ilosc": 100, "cena": 100},
                                                 {"typ": "sprzedaz", "data": "2027-03-01", "instrument": "AAA", "rachunek": "A", "ilosc": 100, "cena": 200},
                                                 {"typ": "kupno", "data": "2026-05-04", "instrument": "BBB", "rachunek": "B", "ilosc": 100, "cena": 200}],
                                  "ceny_teraz": [{"instrument": "BBB", "cena": 150}]}, lambda w: (w["podatek_teraz"], w["podatek_po_sprzedazy_stratnych"]) == (1900, 950)),
    "cfo_nieruchomosc_wynajem_vs_etf": ({"cena_mieszkania": 500_000, "czynsz_mies": 2500}, lambda w: w["pierwszy_rok"]["ryczalt"] == 2337.5),
    "cfo_kalendarz_plynnosci_12m": ({"gotowka_na_start": 5000, "dochod_mies": 7000, "wydatki_mies": 6500, "zdarzenia": [{"miesiac": 7, "kwota": -9000, "opis": "wakacje"}]},
                                    lambda w: w["najnizszy_stan"] == {"miesiac": "lipiec", "kwota": -500}),
    "cfo_stress_test_rodziny": ({"dochod_1_na_reke": 6000, "dochod_2_na_reke": 4000, "wydatki_mies_bez_rat": 7000, "poduszka": 9000}, lambda w: w["wynik_odpornosci"] == 88 and w["ile_dolozyc_do_poduszki"] == 9000),
    "cfo_kolejnosc_wyplat_emerytura": ({"ike": 1_200_000, "wyplata_mies": 2000, "stopa_zwrotu": 0, "inflacja": 0}, lambda w: all(round(x["zostaje_w_wieku_90_lat_w_cenach_z_dzis"]) == 480_000 for x in w["strategie"].values())),
    "cfo_czy_stac_mnie": ({"cena": 12_000, "gotowka": 20_000, "dochod_na_reke_mies": 7000, "wydatki_mies": 5000}, lambda w: w["brakuje"] == 7000 and w["miesiecy_odkladania"] == 4),
    "cfo_optymalizuj_3_ruchy": ({"profil": {"gotowka": 30_000, "wydatki_mies": 5000, "drogi_dlug": 8000, "drogi_dlug_proc": 20, "saldo_kredytu": 200_000, "oprocentowanie_kredytu": 7}},
                                lambda w: [(x["id"], x["zysk_w_12_mies_zl"]) for x in w["ruchy"]] == [("drogi_dlug", 1600), ("nadplata", 490)]),
    "policz_regule_pl": ({"funkcja": "etat_rok", "dane": {"rok": 2027, "brutto_mies": 9000}}, lambda w: w["odpowiedz"]["netto"] == 77_582.81),
    # v8.0
    "symulacja_monte_carlo_portfela_pl": ({'kapital_start': 1000000, 'wyplata_mies': 3333, 'lata': 30}, lambda w: 90 < w['starczylo_do_konca_proc'] < 99),
    "backtest_portfela_pln_1995_2026": ({'wplata_mies': 1000}, lambda w: w['okresow'] == 260),
    "wrazliwosc_tornado_pl": ({}, lambda w: w['najwazniejsze'] == 'lata'),
    "cztery_czarne_labedzie_pl": ({}, lambda w: len(w['krachy']) == 4),
    "pit38_pelny_nbp_d1_pl": ({'rok': 2026, 'transakcje': [{'data': '2024-03-04', 'typ': 'kupno', 'papier': 'A', 'ilosc': 10, 'cena': 100, 'waluta': 'USD'}, {'data': '2026-05-04', 'typ': 'sprzedaz', 'papier': 'A', 'ilosc': 10, 'cena': 150, 'waluta': 'USD'}], 'dywidendy': [{'data': '2026-06-15', 'kwota': 100, 'waluta': 'USD', 'kraj': 'USA', 'pobrano_proc': 15}], 'straty': [{'rok': 2024, 'kwota': 1000}]}, lambda w: w['podatek_razem'] == 201),
    "kurs_nbp_d1_pl": ({'waluta': 'USD', 'data': '2026-05-04'}, lambda w: w['dzien_tabeli'] == '2026-04-30'),
    "strata_gieldowa_5_lat_pl": ({'strata': 10000, 'zyski_w_kolejnych_latach': [2000, 3000, 12000]}, lambda w: w['mniej_podatku'] == 1900),
    "plan_darowizn_grupa_zero": ({'darowizny': [{'osoba': 'mama', 'od_kogo': 'rodzic', 'kwota': 50000, 'data': '2027-02-01'}, {'osoba': 'tata', 'od_kogo': 'rodzic', 'kwota': 50000, 'data': '2027-02-01'}]}, lambda w: w['podatek_gdy_nie_zglosisz'] == 914),
    "renta_wdowia_2027": ({'wlasna_emerytura': 2500, 'emerytura_zmarlej_osoby': 4000}, lambda w: w['brutto_mies'] == 4025),
    "subkonto_jdg_2027": ({'przychody_miesieczne': [15000, 15000, 15000, 15000, 15000, 15000, 15000, 15000, 15000, 15000, 15000, 15000]}, lambda w: len(w['miesiace']) == 12),
    "jdg_formy_opodatkowania_2027": ({'przychod_rok': 240000}, lambda w: w['najlepsza'] == 'ryczalt'),
    "zus_jdg_etapy_2027": ({}, lambda w: len(w['etapy']) == 3),
    "straznik_oki_25k_100k": ({'oszczednosci_teraz': 30000, 'oszczednosci_srednio_dotad': 10000, 'inwestycje_teraz': 50000}, lambda w: w['podatek_za_rok'] == 0),
    "oki_czy_belka_prog": ({}, lambda w: w['lepsze'] == 'OKI'),
    "rolowanie_obligacji_mf_prog": ({'pierwszy_rok_twojej_serii': 6, 'marza_twojej_serii': 1.5}, lambda w: w['lepiej'] == 'trzymaj'),
    "stopa_ror_dor_dzien_nbp": ({}, lambda w: w['odsetki_mies_na_reke'] == 25.11),
    "symulator_ustawy_pl": ({'zysk_z_gieldy': 20000}, lambda w: w['zyskujesz_rocznie'] == 3600),
    "podatki_2020_2027_pl": ({}, lambda w: len(w['lata']) == 8),
    "stala_prawna_pl": ({'szukaj': 'ikze'}, lambda w: w['znaleziono'] == 4),
    "harmonogram_kredytu_pl": ({'kwota': 400000, 'oprocentowanie': 7, 'nadplata_mies': 500}, lambda w: w['pierwsza_rata'] == 2827.12),
    "wczesniejsza_splata_rekompensata_pl": ({'kwota': 400000, 'oprocentowanie': 7, 'nadplata': 50000}, lambda w: w['rekompensata_najwyzej'] == 1500),
    "rrso_raty_pl": ({'kwota': 3000, 'rata': 330}, lambda w: round(w['rrso_proc'], 1) == 23.5),
    "cel_oszczedzania_pl": ({'cel': 100000}, lambda w: 914 < w['wplata_mies'] < 915),
    "wyplata_przed_czasem_ike_ikze_ppk": ({'ike_wartosc': 50000, 'ike_wplaty': 40000, 'ikze_wartosc': 30000, 'ppk_twoja_czesc': 10000, 'ppk_twoje_wplaty': 8000, 'ppk_czesc_firmy': 7500, 'ppk_wplaty_firmy': 6000, 'ppk_doplaty_panstwa': 1210}, lambda w: w['kolejnosc'] == ['ike', 'ikze', 'ppk']),
    "ulga_ikze_zwrot_pl": ({'brutto_mies': 13000}, lambda w: w['mniej_podatku'] == 3767),
    "wyniki_badan_polska": ({'pytanie': 'czy złoto chroni przed inflacją'}, lambda w: w['id'] == 'zloto'),
    # v8.1
    "sprawdz_gmine_pl": ({'nazwa_lub_teryt': 'kleszczow'}, lambda w: w['podatki_gminy_na_osobe'] == 26024 and w['miejsca']['podatki_gminy']['kraj'] == 1),
    "rownowaznik_pensji_18_miast": ({'miasto_a': 'Lublin', 'miasto_b': 'Warszawa', 'pensja_netto': 6000}, lambda w: w['potrzeba_netto'] == 7342),
    "na_co_ida_moje_podatki_2027": ({'brutto_mies': 8000}, lambda w: w['razem_rok'] == 35248),
    "kolejnosc_krokow_2027": ({'wolne_mies': 1500, 'wydatki_mies': 4000, 'gotowka': 6000, 'drogi_dlug': 6000}, lambda w: [k['kwota_w_2027'] for k in w['kroki']] == [6000, 6000, 6000]),
    "wczesniejsza_emerytura_45_95_pl": ({'wiek': 45, 'zwykle': 300000, 'ike': 200000, 'ikze': 80000, 'wplata_mies': 4000, 'wydatki_mies': 6000, 'zus_na_reke_mies': 2800}, lambda w: w['najwczesniej_w_wieku'] == 54),
    "przerwa_w_pracy_pl": ({'brutto_mies': 10000, 'miesiecy': 6, 'wydatki_mies': 5000, 'gotowka': 20000}, lambda w: w['brakuje'] == 15068.62),
    "zasilek_macierzynski_2027_pl": ({'brutto_mies': 10000, 'brutto_taty_mies': 10000}, lambda w: w['tygodnie'] == {'macierzynski': 20, 'rodzicielski_mamy': 32, 'rodzicielski_taty': 9, 'ojcowski': 2} and round(w['razem_brutto']) == 102041),
    "plan_wplat_na_emeryture_pl": ({'brakuje_mies': 1800, 'wiek': 41, 'brutto_mies': 9500}, lambda w: round(w['z_kieszeni_mies'], 2) == 864.52),
    "stala_czy_zmienna_stopa_pl": ({'kwota': 400000, 'oprocentowanie_stale': 6.4, 'oprocentowanie_zmienne': 7.1, 'zmiana_stop_pp': -2}, lambda w: round(w['roznica_odsetek']) == 20444 and round(w['stopy_musza_zmienic_sie_o_pp'], 2) == -0.81),
    "cenniki_etf_prowizja_pl": ({'wplata_mies': 200}, lambda w: round(w['cenniki'][0]['co_miesiac']['mniej_na_koncu']) == 573),
    "gdzie_trzymac_pieniadze_horyzont_pl": ({'za_ile_lat': 3, 'kwota': 20000}, lambda w: w['termin'] == '2_do_4_lat'),
    # v10.5: ścieżki; rachunki w komentarzach tests/test_sciezki_976.py
    "sciezka_pierwsze_mieszkanie_pl": ({'cena': 600000, 'wydatki_mies': 5000, 'gotowka': 170000, 'dochod_na_reke_mies': 12000}, lambda w: w['najwazniejsze']['potrzebujesz_na_start'] == 123899.1),
    "sciezka_etat_na_b2b_pl": ({'pensja_brutto': 12000}, lambda w: w['najwazniejsze']['faktura_rowna_etatowi_mies'] == 14270),
    "sciezka_wolna_gotowka_30_dni_pl": ({'kwota': 150000, 'wydatki_mies': 5000, 'skad': 'spadek', 'od_kogo': 'rodzic', 'drogi_dlug': 12000, 'potrzebne_do_2_lat': 20000}, lambda w: w['najwazniejsze']['ponad_5_lat'] == 103000),
    "sciezka_pierwsze_inwestowanie_pl": ({'wplata_mies': 500, 'wydatki_mies': 4000, 'poduszka': 12000}, lambda w: w['najwazniejsze']['trzy_razy_tak'] is True),
    "sciezka_rodzina_i_dziecko_pl": ({'brutto_mamy': 8000, 'brutto_taty': 9000, 'wydatki_mies': 9000, 'poduszka': 20000, 'miasto': 'Kraków'}, lambda w: round(w['najwazniejsze']['mniej_co_miesiac_na_zasilku'], 2) == 532.52),
    "sciezka_emerytura_po_45_pl": ({'wiek': 47, 'plec': 'kobieta', 'zarobki_brutto_mies': 9000, 'chce_na_reke_mies': 6000}, lambda w: round(w['najwazniejsze']['brakuje_mies'], 2) == 2575.28),
    "pobierz_badanie": ({'nr': '21'}, lambda w: w['liczby']['roznica_brutto_srednia_1985_zl'] == 6006 - 4263 and len(w['zrodla_danych']) == 6),
    "pit_z_ulgami_2027": ({'brutto_mies': 9000, 'dzieci': 2, 'wplata_ikze': 5000}, lambda w: w['ikze_odliczone'] == 5000 and w['dzieci_od_podatku'] == 2224.08 and w['zysk'] > 2224),
    "podatek_od_najmu_2027": ({'przychod_rok': 260000, 'malzonkowie_razem': True}, lambda w: w['podatek'] == 24500 and w['ponad_prog'] == 60000),
    "pit38_z_podsumowania_2027": ({'wynik_ze_sprzedazy': -5000, 'dywidendy': [{'kwota_zl': 4000, 'kraj': 'USA', 'pobrano_proc': 15}]}, lambda w: w['podatek'] == 160 and w['strata_na_kolejne_lata'] == 5000),
    "archiwum_stop_kursow_zlota_pl": ({'co': 'nbp_referencyjna_koniec', 'miesiac': '2022-09'}, lambda w: w['wartosc'] == 6.75),
    "waloryzacja_konta_zus_pl": ({'zapisane_na_poczatku_roku': 2015}, lambda w: w['stan_konta'] == 275711.83 and w['waloryzacji'] == 11),
    "kryptowaluty_pit38_lata_pl": ({'lata': [{'rok': 2024, 'koszty': 20000}, {'rok': 2027, 'przychod': 50000}]}, lambda w: w['podatek_razem'] == 5700 and w['oszczednosc'] == 3800),
    "sprzedaz_zlota_i_rzeczy_pl": ({'data_zakupu': '2027-01-15', 'data_sprzedazy': '2027-07-31', 'cena_zakupu': 15000, 'cena_sprzedazy': 20000, 'inny_dochod_rok': 70000}, lambda w: w['podatek'] == 600 and w['bez_podatku_od'] == '2027-08-01'),
    "roczna_skladka_zdrowotna_2027": ({'forma': 'skala', 'kwota_rok': 120000, 'zaplacone_skladki': 10000}, lambda w: w['skladka_za_rok'] == 10800 and w['doplata'] == 800),
    "odsetki_za_zwloke_pl": ({'kwota': 1000, 'termin': '2027-04-30', 'dzien_zaplaty': '2027-06-29'}, lambda w: w['odsetki'] == 17 and w['dni_zwloki'] == 60),
    "terminy_finansowe_2027_pl": ({'dla': 'firma', 'miesiac': 2}, lambda w: w['ile'] == 4 and w['terminy'][0]['ostatni_dzien'] == '2027-02-01'),
    "spadek_bez_testamentu_i_zachowek_pl": ({'majatek': 600000, 'dzieci': 2, 'malzonek': True, 'zachowek_dla': 'dziecko'}, lambda w: w['zachowek_do_zaplaty'] == 100000 and w['bez_testamentu_na_osobe']['dziecko'] == 200000),
    "zweryfikuj_stawke_2027": ({'pytanie': 'limit ikze dla firmy', 'podana_wartosc': 18059.4}, lambda w: w['wartosc'] == 18059.4 and w['zgadza_sie'] and '18 059,40 zł' in w['cytat']),
    # v11.0: najmniejsza pełna złotówka, która skraca 25 lat o 10; 783 zł daje jeszcze 181 rat (tests/test_od_celu_1012.py)
    "oblicz_od_celu": ({'cel': 'nadplata_kredytu', 'kwota_kredytu': 400000, 'oprocentowanie': 6.5, 'lata_kredytu': 25, 'o_ile_lat_szybciej': 10}, lambda w: w['co_miesiac'] == 784 and w['splata_po_miesiacach'] == 180),
}
STAN = {n: "24.12.2026" if i >= 52 else N.STAN_23 if i >= 33 else N.STAN_21 if i >= 19 else N.STAN_DANYCH for i, n in enumerate(FUNKCJE)}


def test_dziesiec_narzedzi_schematy_spojne():
    assert len(NARZEDZIA) == len(FUNKCJE) == LICZBA_NARZEDZI and set(PRZYKLADY) == set(FUNKCJE)
    for t in NARZEDZIA:
        props = t["inputSchema"]["properties"]
        assert set(t["inputSchema"].get("required", [])) <= set(props), t["name"]
        assert t["title"] and len(t["description"]) > 80


@pytest.mark.parametrize("nazwa", list(PRZYKLADY))
def test_kazde_narzedzie_ma_zrodla_date_i_klauzule(nazwa):
    args, sprawdz = PRZYKLADY[nazwa]
    d = FUNKCJE[nazwa](args)
    assert d["stan_danych"] == STAN[nazwa] and "KNF/ESMA" in d["klauzula"] and d["zrodla"]
    assert sprawdz(d["wynik"])
    assert d["serwer"].endswith(N.__version__)


@pytest.mark.parametrize("nazwa", list(PRZYKLADY))
def test_oficjalny_klient_sdk_mcp_kazde_narzedzie(nazwa):
    pytest.importorskip("mcp")
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    args, sprawdz = PRZYKLADY[nazwa]

    async def scenariusz():
        par = StdioServerParameters(command=sys.executable, args=["-m", "finanse_pl_mcp"],
                                    env=dict(os.environ, PYTHONPATH=SRC))
        async with stdio_client(par) as (r, w):
            async with ClientSession(r, w) as s:
                await s.initialize()
                tools = await s.list_tools()
                return tools, await s.call_tool(nazwa, args)

    tools, wynik = asyncio.run(scenariusz())
    assert nazwa in [t.name for t in tools.tools] and len(tools.tools) == LICZBA_NARZEDZI
    assert not wynik.isError, wynik.content[0].text
    sc = wynik.structuredContent
    assert sc["klauzula"] and sc["zrodla"] and sc["stan_danych"] == STAN[nazwa]
    assert sprawdz(sc["wynik"])
    assert json.loads(wynik.content[0].text)["wynik"] == sc["wynik"]


# ================================================================ Skill ZIP
def test_skill_zip_buduje_sie_deterministycznie_i_rozpakowuje(tmp_path):
    import importlib.util
    import zipfile

    sciezka = Path(__file__).resolve().parents[1] / "scripts" / "zbuduj_skill_zip.py"
    spec = importlib.util.spec_from_file_location("zbuduj_skill_zip", sciezka)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    a = mod.zbuduj(tmp_path / "a")
    b = mod.zbuduj(tmp_path / "b")
    assert a.read_bytes() == b.read_bytes()                       # bajt w bajt
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None
        assert sorted(z.namelist()) == ["finanse-pl-2027/SKILL.md", "finanse-pl-2027/reference.md"]
        z.extractall(tmp_path / "rozpakowane")
    skill = (tmp_path / "rozpakowane" / "finanse-pl-2027" / "SKILL.md").read_text(encoding="utf-8")
    assert skill.startswith("---\nname: finanse-pl-2027\n")
    for nazwa in FUNKCJE:                                          # Skill zna wszystkie 10 narzędzi
        assert f"`{nazwa}`" in skill, nazwa
    dist = Path(__file__).resolve().parents[1] / "dist" / "finanse-pl-2027.zip"
    with zipfile.ZipFile(dist) as zd, zipfile.ZipFile(a) as za:   # treść, nie bajty: zlib bywa różny na CI
        assert {n: zd.read(n) for n in zd.namelist()} == {n: za.read(n) for n in za.namelist()}, \
            "dist/ nieaktualny: uruchom python scripts/zbuduj_skill_zip.py"
