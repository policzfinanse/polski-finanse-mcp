"""Wersja 4.0: koszt u brokera, WIBOR i POLSTR w refinansowaniu, autozapis PPK 2027. Liczby policzone ręcznie z tabel opłat i ustawy."""
import pytest

from finanse_pl_mcp import broker, narzedzia as N, refinansowanie


def _b(**a):
    return N.koszt_brokera_ike_ikze_oki(a)["wynik"]


def _wiersz(w, nazwa):
    return next(x for x in w["brokerzy"] + w["bez_kompletu_danych"] if x["broker"].startswith(nazwa))


@pytest.mark.parametrize("nazwa,kwota,prowizja,rok", [
    ("BM ING", 500, 6, 72),            # 0,37% × 500 = 1,85 zł, więc działa minimum 6 zł; 12 × 6
    ("BM ING", 10_000, 37, 444),       # 0,37% × 10 000
    ("BM PKO BP", 500, 5, 120),        # 12 × 5 zł + 60 zł za prowadzenie
    ("BM Alior", 1000, 3.8, 45.6),     # 0,38% × 1000 = 3,80 zł, więcej niż minimum 3 zł
    ("mBank", 500, 0, 0)])
def test_broker_gpw_recznie(nazwa, kwota, prowizja, rok):
    x = _wiersz(_b(kwota=kwota), nazwa)
    assert x["prowizja"] == pytest.approx(prowizja) and x["koszt_roczny"] == pytest.approx(rok)


def test_broker_minimum_i_prog():
    x = _wiersz(_b(kwota=500), "DM BOŚ")
    assert x["dziala_minimum"] and x["minimum_przestaje_dzialac_od_kwoty"] == pytest.approx(5 / 0.0038)
    assert not _wiersz(_b(kwota=2000), "DM BOŚ")["dziala_minimum"]


def test_broker_zagranica_nie_zgaduje_przewalutowania():
    w = _b(kwota=1000, rynek="etf_zagranica")
    assert [x["broker"] for x in w["brokerzy"]] == ["XTB"] and w["brokerzy"][0]["koszt_zakupu"] == pytest.approx(5)   # 0,5% × 1000
    assert {x["koszt_roczny"] for x in w["bez_kompletu_danych"]} == {None}
    z = _b(kwota=1000, rynek="etf_zagranica", przewalutowanie_pct=0.1)
    assert z["bez_kompletu_danych"] == [] and _wiersz(z, "DM BOŚ")["koszt_zakupu"] == pytest.approx(15)   # 14 zł + 1 zł
    assert _wiersz(z, "XTB")["koszt_zakupu"] == pytest.approx(5)   # stawka z tabeli wygrywa z założeniem
    assert not _wiersz(z, "mBank")["przewalutowanie_z_tabeli_brokera"]


def test_broker_oki_ike_i_wlasny_cennik():
    w = _b(kwota=2000, konto="oki", rynek="akcje_gpw", prowizja_pct=0.3, prowizja_min_zl=10)
    assert {x["broker"] for x in w["brokerzy"]} == {"XTB", "BM ING", "Twój cennik"} and _wiersz(w, "Noble")["prowizja"] == 5
    assert _wiersz(w, "Twój")["koszt_zakupu"] == 10
    assert not any("PKO" in x["broker"] for x in _b(kwota=500, konto="IKZE")["brokerzy"])
    assert set(_b(kwota=500)["najtansi_z_policzonych"]) == {"XTB", "mBank eMakler", "Erste Biuro Maklerskie"}


@pytest.mark.parametrize("a", [{}, {"kwota": 0}, {"kwota": 500, "konto": "PPK"}, {"kwota": 500, "rynek": "krypto"}, {"kwota": 500, "zakupow_rocznie": 0}])
def test_broker_bledy(a):
    with pytest.raises(ValueError):
        _b(**a)


def test_broker_dane_tylko_od_brokerow():
    dozwolone = {"xtb": "xtb.com", "bossa": "bossa.pl", "mbank": "mbank.pl", "erste": "erste.pl", "alior": "aliorbank.pl", "ing": "ing.pl",
                 "pko": "pkobp.pl", "noble": "noblesecurities.pl"}
    assert {b["id"] for b in broker.DANE["brokerzy"]} == set(dozwolone)
    for b in broker.DANE["brokerzy"]:
        assert b["zrodla"] and all(z.split("/")[2].endswith(dozwolone[b["id"]]) for z in b["zrodla"])


def _r(**a):
    return N.refinansowanie_kredytu_pl({"kwota_pozostala": 400_000, "lata_pozostale": 25, **a})


def test_refinansowanie_marza_i_wskaznik_to_samo_co_stopa():
    a = _r(marza_stara=2.2, wskaznik_stary="wibor3m", marza_nowa=1.9, wskaznik_nowy="polstr")["wynik"]
    b = _r(oprocentowanie_stare=6.10, oprocentowanie_nowe=5.52)["wynik"]   # 2,2 + 3,90 i 1,9 + 3,62
    assert a["oprocentowanie_stare"] == pytest.approx(0.061) and a["oprocentowanie_nowe"] == pytest.approx(0.0552)
    assert a["roznica_raty"] == pytest.approx(b["roznica_raty"]) and a["miesiac_zwrotu"] == b["miesiac_zwrotu"]
    assert a["skladniki_oprocentowania"]["nowe"]["wskaznik"] == "POLSTR" and b["skladniki_oprocentowania"] == {"stare": None, "nowe": None}


def test_refinansowanie_wlasna_wartosc_i_bledy():
    w = _r(marza_stara=2, wskaznik_stary="wibor6m", wartosc_wskaznika_stary=5, oprocentowanie_nowe=6)["wynik"]
    assert w["oprocentowanie_stare"] == pytest.approx(0.07) and "Ciebie" in w["skladniki_oprocentowania"]["stare"]["zrodlo"]
    for zle in ({"oprocentowanie_nowe": 6}, {"marza_stara": 2, "oprocentowanie_nowe": 6}, {"marza_stara": 2, "wskaznik_stary": "wiron", "oprocentowanie_nowe": 6},
                {"oprocentowanie_stare": 7, "marza_stara": 2, "oprocentowanie_nowe": 6}):
        with pytest.raises(ValueError):
            _r(**zle)
    assert set(refinansowanie.WSKAZNIKI["wskazniki"]) == {"wibor3m", "wibor6m", "polstr"}


@pytest.mark.parametrize("wiek,slowo", [(30, "automatyczny"), (54, "automatyczny"), (55, "wniosek"), (69, "wniosek"), (70, "nie zapisuje")])
def test_autozapis_ppk_art_23(wiek, slowo):
    a = N.policz_ppk_zostac_czy_wypisac({"pensja_brutto": 8000, "wiek": wiek})["wynik"]["autozapis_2027"]
    assert slowo in a["u_ciebie"] and (a["firma_informuje_do"], a["wplaty_ruszaja_od"]) == ("2027-02-28", "2027-04-01")
    assert "u_ciebie" not in N.policz_ppk_zostac_czy_wypisac({"pensja_brutto": 8000})["wynik"]["autozapis_2027"]
