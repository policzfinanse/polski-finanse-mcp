"""Złote testy v1.4: narzędzia 18–19 1:1 z kartą badań 06_cztery_piate_etatu.md (18.12.2026) i z raportem
analizy/symulacje-2026-12/RAPORT_LICZBY_DO_ROLEK_I_KARUZEL.md §4 (rolka ETF #7 „Acc czy Dist”: +83 726 zł),
oraz rachunek ręczny w komentarzach."""
import pytest

from finanse_pl_mcp import etat_koszty as E, narzedzia as N


def etat(**kw):
    return N.cztery_piate_etatu_pl(kw)["wynik"]


def koszty(**kw):
    return N.oplata_tfi_vs_etf_i_acc_dist_pl(kw)["wynik"]


# ================================================================ 18. 4/5 etatu (karta 06)
@pytest.mark.parametrize("brutto,n5,n4,roznica,dzien", [(7574.76, 5494, 4461, 1033, 238), (8000, 5784, 4693, 1091, 252),
                                                        (15000, 10017, 8489, 1527, 352)])
def test_etat_karta_06_netto(brutto, n5, n4, roznica, dzien):
    w = etat(pensja_brutto=brutto)
    assert (round(w["netto_mies_pelny"]), round(w["netto_mies_czesc"])) == (n5, n4)
    assert round(w["roznica_netto_mies"]) == roznica and round(w["koszt_jednego_dnia"]) == dzien


@pytest.mark.parametrize("brutto,etf,em0,em2,kap", [(7574.76, 438_969, 319, 391, 309_819),
                                                    (8000, 463_612, 337, 413, 327_212),
                                                    (15000, 649_204, 631, 774, 458_200)])
def test_etat_karta_06_etf_emerytura_kapital(brutto, etf, em0, em2, kap):
    w = etat(pensja_brutto=brutto)
    assert round(w["etf_po_latach"]) == etf and round(w["kapital_finansowego_piatku"]) == kap
    assert round(w["emerytura_mniej_mies"]["waloryzacja_0"]) == em0
    assert round(w["emerytura_mniej_mies"]["waloryzacja_2"]) == em2
    assert w["lat_odkladania_do_kapitalu"] == 16      # karta 06: „po 16 latach”, niezależnie od pensji


def test_etat_netto_rachunek_reczny_8000():
    # 96 000 rocznie: społeczne 13,71% = 13 161,60; zdrowotna 9% × 82 838,40 = 7 455,456; dochód 82 838,40 − 3 000
    # = 79 838,40; PIT 12% − 3 600 = 5 980,608; netto 96 000 − 13 161,60 − 7 455,456 − 5 980,608 = 69 402,336
    assert E.netto_roczne(96_000) == pytest.approx(69_402.336)


def test_etat_drugi_prog_pit():
    # 240 000 rocznie: społeczne 32 904; dochód 240 000 − 32 904 − 3 000 = 204 096;
    # PIT 0,12 × 120 000 + 0,32 × 84 096 − 3 600 = 14 400 + 26 910,72 − 3 600 = 37 710,72
    spol = 0.1371 * 240_000
    zdr = 0.09 * (240_000 - spol)
    assert E.netto_roczne(240_000) == pytest.approx(240_000 - spol - zdr - 37_710.72)


def test_etat_wiek_60_dluzsze_trwanie_mniejsza_strata():
    assert round(etat(pensja_brutto=8000, wiek_emerytalny=60)["emerytura_mniej_mies"]["waloryzacja_0"]) == 279
    with pytest.raises(ValueError, match="wiek_emerytalny"):
        etat(pensja_brutto=8000, wiek_emerytalny=67)


# ================================================================ 19. TER i Acc vs Dist (raport §4)
@pytest.mark.parametrize("lata,fundusz,etf", [(10, 161_909, 180_564), (20, 447_516, 567_669), (30, 951_327, 1_397_567)])
def test_ter_tabela_raportu(lata, fundusz, etf):
    o = koszty()["oplaty"][f"{lata} lat"]
    assert round(o["fundusz"]) == fundusz and round(o["etf"]) == etf


def test_ter_2_proc_zabiera_466_286_zl_i_33_proc():
    o = koszty()["oplaty"]["30 lat"]
    assert round(o["fundusz_zabiera"]) == 466_286 and round(o["fundusz_zabiera_proc"] * 100, 1) == 32.9
    assert round(o["fundusz_pobrane_oplaty"]) == 211_154


def test_ter_10_lat_wplacone_120_tys():
    # 1 000 zł × 12 × 10 = 120 000 zł wpłat (tabela robocza raportu §4)
    assert koszty()["oplaty"]["10 lat"]["wplacone"] == 120_000


def test_ter_zero_stopy_reka():
    # stopa 0, opłata 0: wartość = wpłaty
    o = koszty(stopa_zwrotu=0, oplata_funduszu_pct=0, lata=[1])["oplaty"]["1 lat"]
    assert o["fundusz"] == pytest.approx(12_000) and o["fundusz_zabiera"] == pytest.approx(0)


def test_acc_dist_rolka_etf_7_plus_83_726_zl():
    a = koszty()["acc_vs_dist_zwykle_konto"]["dywidenda 4%"]["30 lat"]
    assert round(a["acc_po_belce"]) == 1_216_667 and round(a["dist_po_belce"]) == 1_132_941
    assert round(a["przewaga_acc"]) == 83_726 and round(a["belka_od_dywidend_po_drodze"]) == 95_363


@pytest.mark.parametrize("dyw,lata,przewaga", [(2, 10, 682), (2, 20, 8_349), (2, 30, 44_001), (4, 10, 1_328),
                                               (4, 20, 16_075)])
def test_acc_dist_tabela_raportu(dyw, lata, przewaga):
    assert round(koszty()["acc_vs_dist_zwykle_konto"][f"dywidenda {dyw}%"][f"{lata} lat"]["przewaga_acc"]) == przewaga


def test_acc_dist_bez_dywidendy_rowne():
    a = E.acc_vs_dist(1000, 10, 0.08, 0.0)
    assert a["przewaga_acc"] == pytest.approx(0) and a["belka_od_dywidend_po_drodze"] == 0


def test_447_limit_30_krotnosci():
    """Powyżej 300 990 zł rocznie nie ma składki emerytalnej i rentowej: tyle samo na rękę co w podatki_pensja_2027."""
    from finanse_pl_mcp.uop_jdg import rok_etatu
    for mies in (24_000, 25_082.5, 27_808.29, 60_000):
        assert E.netto_roczne(12 * mies) == pytest.approx(rok_etatu(mies)["netto"], abs=0.01)
    assert E.utrata_emerytury(30_000, 20, 0.0, 222.7, 0.8) == pytest.approx(0.1952 * 12_990 * 20 / 222.7)
