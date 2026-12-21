"""Złote testy v1.1: refinansowanie (art. 40 ustawy o kredycie hipotecznym) i PPK (art. 26, 27, 31, 32, 99, 105).

Liczby oczekiwane: animacje/analizy/badania-pln-2027/04_refinansowanie.md i 02_ppk_wypisani.md (18.12.2026,
moduły b04_refinansowanie.py i b02_ppk.py), oraz rachunek ręczny w komentarzach.
"""
import pytest

from finanse_pl_mcp import narzedzia as N, ppk, refinansowanie as R


def refi(**kw):
    a = {"kwota_pozostala": 400_000, "lata_pozostale": 20, "oprocentowanie_stare": 7.02, "oprocentowanie_nowe": 6.02}
    a.update(kw)
    return N.refinansowanie_kredytu_pl(a)["wynik"]


# ================================================================ 11. refinansowanie: karta 04
def test_refi_karta_04_400k_20_lat_minus_1pp():
    # rata 7,02%: 3 106,00 zł; 6,02%: 2 870,34 zł; różnica 235,66 zł → 9 × 235,66 = 2 120,92 ≥ 2 019 > 8 × 235,66
    w = refi()
    assert round(w["roznica_raty"]) == 236 and round(w["rata_stara"], 2) == 3106.00
    assert w["koszty_razem"] == 2019 and w["miesiac_zwrotu"] == 9
    assert round(w["oszczednosc_do_konca"]) == 54_539


def test_refi_koszty_2019_zl_rozpisane():
    # 200 + 100 (sąd) + 19 (PCC) + 700 (wycena) + 400 000 × 1% / 12 × 3 = 1 000 (pomost)
    k = refi()["koszty"]
    assert (k["oplaty_sadowe"], k["pcc"], k["wycena"], k["pomost"]) == (300, 19, 700, 1000)
    assert k["rekompensata_dla_starego_banku"] == 0 and k["prowizja"] == 0


def test_refi_przed_36_mies_rekompensata_3_proc_zwrot_60_mies():
    # art. 40: min(400 000 × 7,02% = 28 080, 3% × 400 000 = 12 000) = 12 000 → koszty 14 019 zł, zwrot w 60. mies.
    w = refi(miesiecy_od_podpisania=24)
    assert w["koszty"]["rekompensata_dla_starego_banku"] == 12_000
    assert w["koszty_razem"] == 14_019 and w["miesiac_zwrotu"] == 60


def test_refi_36_mies_jeszcze_z_rekompensata_37_bez():
    assert refi(miesiecy_od_podpisania=36)["koszty"]["rekompensata_dla_starego_banku"] == 12_000
    assert refi(miesiecy_od_podpisania=37)["koszty"]["rekompensata_dla_starego_banku"] == 0


def test_refi_prowizja_1_proc_zwrot_26_mies():
    w = refi(prowizja_pct=1)
    assert w["koszty_razem"] == 6019 and w["miesiac_zwrotu"] == 26


@pytest.mark.parametrize("kwota,lata,obnizka,mies,rata", [
    (200_000, 10, 1.0, 15, 102), (200_000, 10, 0.5, 31, 51), (600_000, 25, 1.5, 5, 569), (600_000, 20, 0.5, 15, 175),
])
def test_refi_tabela_karty_04(kwota, lata, obnizka, mies, rata):
    w = refi(kwota_pozostala=kwota, lata_pozostale=lata, oprocentowanie_stare=6.02 + obnizka)
    assert w["miesiac_zwrotu"] == mies and round(w["roznica_raty"]) == rata


def test_refi_odsetki_za_rok_nizsze_niz_3_proc():
    # stopa 2%: odsetki za rok 100 000 × 2% = 2 000 < 3 000 (3%) → rekompensata 2 000 zł
    assert R.rekompensata(100_000, 0.02, 12) == pytest.approx(2000)


def test_refi_stala_stopa_koszt_banku_i_brak_limitu_36_mies():
    w = refi(typ_stopy="stala", miesiecy_od_podpisania=60, koszt_banku_stala=5000)
    assert w["koszty"]["rekompensata_dla_starego_banku"] == 5000
    assert refi(typ_stopy="stala", miesiecy_od_podpisania=60)["koszty"]["rekompensata_dla_starego_banku"] == 12_000


def test_refi_wyzsza_nowa_stopa_nie_oplaca_sie():
    w = refi(oprocentowanie_nowe=7.5)
    assert w["miesiac_zwrotu"] is None and not w["oplaca_sie"] and w["oszczednosc_do_konca"] < 0


def test_refi_bledy_wejscia():
    with pytest.raises(ValueError, match="typ_stopy"):
        refi(typ_stopy="mieszana")
    with pytest.raises(ValueError, match="kwota_pozostala"):
        N.refinansowanie_kredytu_pl({"lata_pozostale": 20, "oprocentowanie_stare": 7, "oprocentowanie_nowe": 6})


# ================================================================ 12. PPK: karta 02
MEDIANA = 7574.76   # GUS, czerwiec 2026 (karta 02, GUS-MEDIANA)


def test_ppk_koszt_wypisanego_84_mies_13_871_zl():
    # 84 × (2% × 7 574,76 + 12% × 1,5% × 7 574,76) = 84 × 165,1298 = 13 870,90 zł (karta 02: 13 871 zł)
    w = N.ppk_zostac_czy_zwrot_pl({"pensja_brutto": MEDIANA, "lata": 7})["wynik"]
    assert w["bez_ppk_w_kieszeni"]["lacznie"] == pytest.approx(13_870.900512, abs=1e-6)
    assert w["bez_ppk_w_kieszeni"]["miesiecznie"] == pytest.approx(165.129768, abs=1e-9)
    assert w["wplaty"]["panstwo"] == 1690   # 250 + 6 × 240, jak w karcie 02


def test_ppk_zwrot_art_105_jeden_do_jednego_z_karta_02():
    # koszyki z b02 (XI 2026): 20 624,92 / 15 468,69 / 2 807,36; wpłaty 12 725,60 i 9 544,20
    z = ppk.zwrot_przed_60(20_624.921683009, 15_468.691262256758, 12_725.5968, 9_544.1976, 2_807.3615800921507)
    assert round(z["do_reki"]) == 29_164 and round(z["do_zus"]) == 4_641
    assert round(z["podatek_belki"]) == 2_289 and round(z["do_funduszu_pracy"]) == 2_807
    assert round(z["do_reki"] - 13_870.900512) == 15_293   # „strata wypisanego (zwrot)”


def test_ppk_zwrot_bez_zysku_bez_belki():
    # strata funduszu: Belka 0, do ręki 100% pracownika + 70% pracodawcy
    z = ppk.zwrot_przed_60(900, 600, 1000, 700)
    assert z["podatek_belki"] == 0 and z["do_reki"] == pytest.approx(900 + 420)


def test_ppk_zero_stopy_rachunek_reczny():
    # stopa 0, opłata 0, 1 rok, 5 000 zł: Ty 100 zł, firma 75 zł × 12; powitalna 250 (dopłata roczna wpływa po roku)
    w = N.ppk_zostac_czy_zwrot_pl({"pensja_brutto": 5000, "lata": 1, "roczna_stopa_zwrotu": 0,
                                   "oplata_roczna_pct": 0})["wynik"]
    assert w["wartosc_konta_ppk"] == pytest.approx(1200 + 900 + 250)
    assert w["zwrot_przed_60"]["do_reki"] == pytest.approx(1200 + 630)
    assert w["zwrot_przed_60"]["do_zus"] == pytest.approx(270) and w["zwrot_przed_60"]["do_funduszu_pracy"] == 250
    assert w["bez_ppk_w_kieszeni"]["lacznie"] == pytest.approx(1200 + 0.12 * 900)
    assert w["przewaga_nad_wypisaniem"]["zwrot_przed_60"] == pytest.approx(1830 - 1308)


def test_ppk_prog_32_proc_wiekszy_koszt():
    a = N.ppk_zostac_czy_zwrot_pl({"pensja_brutto": 20_000, "lata": 5, "prog_pit": 32})["wynik"]
    assert a["bez_ppk_w_kieszeni"]["miesiecznie"] == pytest.approx(400 + 0.32 * 300)
    with pytest.raises(ValueError, match="prog_pit"):
        N.ppk_zostac_czy_zwrot_pl({"pensja_brutto": 5000, "prog_pit": 18})
