"""Złote testy narzędzi na danych GUS i NBP. Wartości wprost z tablic urzędów, przeliczenia ręczne w komentarzach."""
import pytest

from finanse_pl_mcp import rejestry
from finanse_pl_mcp.narzedzia import FUNKCJE as F

G = lambda x: pytest.approx(x, abs=0.005)  # noqa: E731


def W(n, **a):
    return F[n](a)["wynik"]


@pytest.mark.parametrize("kwota,czesc", [(5337.20, 0.2), (6052.30, 0.3), (6799.30, 0.4), (7574.76, 0.5), (8464.93, 0.6), (9542.16, 0.7), (11_171, 0.8)])
def test_progi_gus_trafiaja_w_swoj_procent(kwota, czesc):
    assert W("percentyl_zarobkow_gus", kwota=kwota)["miejsce_w_polsce"]["zarabia_mniej"] == pytest.approx(czesc)


def test_krzywa_zarobkow_miedzy_progami():
    # wzorzec policzony osobno biblioteką scipy (PchipInterpolator)
    for kwota, czesc in SCIPY:
        assert W("percentyl_zarobkow_gus", kwota=kwota)["miejsce_w_polsce"]["zarabia_mniej"] == pytest.approx(czesc, abs=1e-9)
    v = [rejestry.miejsce(x)[0] for x in range(4000, 16_000, 7)]
    assert v == sorted(v)


def test_na_brzegach_tylko_granica():
    dol, gora = W("percentyl_zarobkow_gus", kwota=4000)["miejsce_w_polsce"], W("percentyl_zarobkow_gus", kwota=50_000)["miejsce_w_polsce"]
    assert dol["zarabia_mniej"] == pytest.approx(0.118) and dol["tylko_granica"] and "11,8%" in dol["opis"]
    assert gora["zarabia_mniej"] == 0.9 and gora["tylko_granica"] and "10% najlepiej" in gora["opis"]


def test_netto_powiat_i_wiek():
    # 10 000 zł brutto to 85 762,92 / 12 = 7 146,91 zł na rękę (test podatki_pensja_2027)
    w = W("percentyl_zarobkow_gus", kwota=85_762.92 / 12, typ="netto", powiat="Radom", wiek="25-34")
    assert w["brutto_mies"] == G(10_000)
    assert w["wobec_mediany_w_powiecie"]["roznica_zl"] == G(10_000 - 7392.16) and w["wobec_mediany_w_wieku"]["roznica_zl"] == G(10_000 - 7338.84)


def test_powiat_nazwa_kod_i_dwa_takie_same():
    assert W("powiat_finanse_gus", powiat="1463")["powiat"] == W("powiat_finanse_gus", powiat="radom")["powiat"] == "Radom"
    assert W("powiat_finanse_gus", powiat="powiat radomski")["powiat"] == W("powiat_finanse_gus", powiat="RADOMSKI")["powiat"] == "powiat radomski"
    assert W("powiat_finanse_gus", powiat="bielski (śląskie)")["wojewodztwo"] == "śląskie"
    with pytest.raises(ValueError, match="podlaskie.*śląskie"):
        F["powiat_finanse_gus"]({"powiat": "bielski"})
    for zle in ("Atlantyda", "", "   ", "()", "9999", 1463, None):
        with pytest.raises(ValueError, match="powiat"):
            F["powiat_finanse_gus"]({"powiat": zle})
    assert all(p in rejestry.szukaj(rejestry.pelna_nazwa(p)) and len(rejestry.szukaj(rejestry.pelna_nazwa(p))) == 1 for p in rejestry.POWIATY)


def test_powiat_liczby_krakowa():
    w = W("powiat_finanse_gus", powiat="Kraków")
    assert w["bezrobocie_proc"]["wartosc"] == 2.8 and w["mediana_ceny_m2_zl"]["wartosc"] == 14_561
    assert w["metrow_za_roczna_pensje_brutto"] == G(12 * 9090 / 14_561) and w["ludnosc"]["zmiana_do_2060"] == pytest.approx(827_592 / 816_614 - 1)
    assert len(rejestry.POWIATY) == 380 and len({p["wojewodztwo"] for p in rejestry.POWIATY}) == 16


def test_banki_okres_i_odsetki():
    w = W("marza_bankow_nbp", od="2022-01", kwota=100_000)
    assert w["miesiecy"] == len(w["seria"]) == 58 and w["najwieksza_roznica"]["miesiac"] == "2022-04" and w["najwieksza_roznica"]["roznica_pp"] == 5.0
    # 2,98% od 100 000 zł to 2 980 zł, po Belce 2 413,80 zł; 6,05% to 6 050 zł
    assert (w["rok_odsetek_od_kwoty"]["lokata_brutto"], w["rok_odsetek_od_kwoty"]["lokata_po_belce"], w["rok_odsetek_od_kwoty"]["kredyt"]) == (G(2980), G(2413.80), G(6050))
    assert W("marza_bankow_nbp", kredyt="konsumpcyjne", do="2015-01")["ostatni"]["roznica_pp"] == 7.28      # 9,53 - 2,25
    for zle in ({"od": "2014-12"}, {"do": "2027-01"}, {"od": "2026-10", "do": "2026-09"}, {"od": ["2022-01"]}):
        with pytest.raises(ValueError):
            F["marza_bankow_nbp"](zle)


def test_odpowiedzi_mowia_o_ograniczeniach():
    assert "bez progów" in " ".join(F["percentyl_zarobkow_gus"]({"kwota": 8000, "powiat": "Radom"})["zalozenia_i_uwagi"])
    assert "nie zysk banku" in " ".join(F["marza_bankow_nbp"]({})["zalozenia_i_uwagi"])


SCIPY = [(4850, 0.125045623519), (5000, 0.148758053900), (6500, 0.360411934433), (8000, 0.549790811388), (10000, 0.733072620576), (13000, 0.869391107974)]
