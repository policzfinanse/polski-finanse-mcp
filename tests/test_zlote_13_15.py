"""Złote testy v1.2: narzędzia 13–15 1:1 z kartami badań PLN 2027 (animacje/analizy/badania-pln-2027/, 18.12.2026):
08_800plus_do_18_lat.md (wariant „od dziś”), 10_koszt_czekania.md, 07_nowe_vs_uzywane_auto.md, oraz rachunek ręczny.
"""
import pytest

from finanse_pl_mcp import narzedzia as N, zycie as Z


def osiemset(**kw):
    return N.osiemset_plus_18_lat_pl(kw)["wynik"]


def czekanie(**kw):
    return N.koszt_czekania_start_pl(kw)["wynik"]


AUTA = {"cena_nowe": 120_000, "spadek_1_rok_nowe": 20, "spadek_roczny_nowe": 11, "spalanie_nowe": 6.5, "ubezpieczenie_nowe": 3200, "serwis_nowe": 1500,
        "cena_uzywane": 66_000, "spadek_roczny_uzywane": 9, "spalanie_uzywane": 7.0, "ubezpieczenie_uzywane": 2200, "serwis_uzywane": 3000}   # karta 07


def auto(**kw):
    return N.auto_nowe_vs_uzywane_pl({"cena_paliwa": 5.85, **AUTA, **kw})["wynik"]   # karta 07 liczona przy Pb95 za 5,85 zł


def test_auto_domyslna_cena_paliwa_z_komisji_europejskiej():
    # nowe: 150 × 6,5 l × 5,82 zł = 5 674,50 + 3 200 + 1 500; używane: 150 × 7 × 5,82 = 6 111 + 2 200 + 3 000
    t = N.auto_nowe_vs_uzywane_pl(AUTA)["wynik"]["tco"]
    assert t["nowe"]["koszt_roczny"] == pytest.approx(10_374.5) and t["uzywane"]["koszt_roczny"] == pytest.approx(11_311)


# ================================================================ 13. 800+ (karta 08, od dziś 2027–2044)
@pytest.mark.parametrize("gdzie,kwota", [("konto_0", 172_800), ("ROD", 253_130), ("ROS", 243_177),
                                         ("ETF_80_20", 336_973)])
def test_800_karta_08_nominalnie(gdzie, kwota):
    assert round(osiemset()["nominalnie"][gdzie]) == kwota


@pytest.mark.parametrize("gdzie,proc", [("konto_0", -20.7), ("ROD", 16.2), ("ROS", 11.6), ("ETF_80_20", 54.7)])
def test_800_karta_08_realnie_vs_wplaty(gdzie, proc):
    assert round(osiemset()["realnie_vs_wplaty"][gdzie] * 100, 1) == proc


def test_800_jedna_transza_rod_reka():
    # 1 mies., 100 zł w ROD: odsetki 100 × 5,60% × 1/12 = 0,4667 zł, opłata 3 zł najwyżej do odsetek → 0, Belka 0
    assert Z.transze_obligacji("ROD", 100, 1, 0.025) == pytest.approx(100.0)
    # 1 transza 100 zł trzymana 12 mies.: rok po 5,60% → 105,60 zł, przedterminowy wykup na początku 2. roku:
    # odsetki 5,60, opłata 3,00, Belka 0,19 × 2,60 = 0,494 → 100 + 2,60 − 0,494 = 102,106 zł
    assert Z.transze_obligacji("ROD", 100, 12, 0.025, transz=1) == pytest.approx(102.106)
    # ROS po 6 latach (72 mies.): wykup w terminie 100 × 1,05 × 1,045^5 = 130,85 zł, Belka 0,19 × 30,85
    v = 100 * 1.05 * 1.045 ** 5
    assert Z.transze_obligacji("ROS", 100, 72, 0.025, transz=1) == pytest.approx(v - 0.19 * (v - 100))


def test_800_ike_bez_belki_wiecej():
    assert osiemset(konto_etf="ike")["nominalnie"]["ETF_80_20"] > osiemset()["nominalnie"]["ETF_80_20"]


# ================================================================ 14. koszt czekania (karta 10, realnie 5,38%)
@pytest.mark.parametrize("wiek,zwloka,wplata", [(30, 1, 1069), (30, 3, 1225), (30, 5, 1410), (40, 1, 1085),
                                                (40, 3, 1289), (40, 5, 1550), (50, 1, 1143), (50, 3, 1554),
                                                (50, 5, 2300)])
def test_czekanie_karta_10_tabela(wiek, zwloka, wplata):
    assert round(czekanie(wiek=wiek, zwloka_lat=zwloka)["potrzebna_wplata"]) == wplata


def test_czekanie_strata_150_877_zl_przy_tej_samej_wplacie():
    assert round(czekanie(wiek=40, zwloka_lat=5)["strata_przy_tej_samej_wplacie"]) == 150_877


@pytest.mark.parametrize("stopa,proc", [(3, 44), (5, 53)])
def test_czekanie_karta_10_stopy(stopa, proc):
    assert round(czekanie(wiek=40, zwloka_lat=5, zwrot_realny=stopa)["wzrost_wplaty"] * 100) == proc


def test_czekanie_stopa_zero_rachunek_reczny():
    # 0%: 1 000 zł × 240 mies. = 240 000 zł; po 5 latach zostaje 180 mies. → 1 333,33 zł
    w = czekanie(wiek=40, zwloka_lat=5, zwrot_realny=0)
    assert w["cel_kapital"] == pytest.approx(240_000) and w["potrzebna_wplata"] == pytest.approx(4000 / 3)


def test_czekanie_bledy():
    with pytest.raises(ValueError):
        czekanie(wiek=58, zwloka_lat=5)


# ================================================================ 15. auto (karta 07)
def test_auto_karta_07_tco():
    t = auto()["tco"]
    assert round(t["nowe"]["razem"]) == 190_403 and round(t["uzywane"]["razem"]) == 153_724
    assert round(t["nowe"]["utrata_wartosci"]) == 86_366 and round(t["uzywane"]["eksploatacja"]) == 113_425
    assert round(t["nowe"]["na_miesiac"]) == 1587 and round(t["uzywane"]["na_miesiac"]) == 1281


def test_auto_koszt_roczny_reka():
    # nowe: 15 000 / 100 × 6,5 l × 5,85 zł = 5 703,75 + 3 200 + 1 500 = 10 403,75 zł; używane: 6 142,50 + 2 200 + 3 000
    t = auto()["tco"]
    assert t["nowe"]["koszt_roczny"] == pytest.approx(10_403.75) and t["uzywane"]["koszt_roczny"] == pytest.approx(11_342.5)


def test_auto_bez_liczb_uzytkownika_nie_zgaduje():
    with pytest.raises(ValueError, match="spalanie_uzywane"):
        N.auto_nowe_vs_uzywane_pl({k: v for k, v in AUTA.items() if k != "spalanie_uzywane"})


def test_auto_karta_07_przewaga():
    w = auto()
    assert round(w["przewaga_tanszego_z_inwestowaniem"]["roznica"]) == 70_599
    assert round(w["przewaga_tanszego_bez_inwestowania"]) == 36_680 and w["tansze"] == "uzywane"


@pytest.mark.parametrize("cena,przewaga", [(90_000, 49_783), (160_000, 98_354)])
def test_auto_karta_07_wrazliwosc(cena, przewaga):
    w = auto(cena_nowe=cena, cena_uzywane=cena * 0.55)
    assert round(w["przewaga_tanszego_z_inwestowaniem"]["roznica"]) == przewaga
