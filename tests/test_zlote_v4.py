"""Wersja 4.0: koszt u brokera, WIBOR i POLSTR w refinansowaniu, autozapis PPK 2027. Liczby policzone ręcznie z tabel opłat i ustawy."""
import pytest

from finanse_pl_mcp import broker, narzedzia as N, refinansowanie


def _b(**a):
    return N.koszt_brokera_ike_ikze_oki(a)["wynik"]


def _wiersz(w, nazwa):
    return next(x for x in w["brokerzy"] + w["bez_kompletu_danych"] if x["broker"].startswith(nazwa))


@pytest.mark.parametrize("nazwa,konto,rynek,kwota,prowizja,rok", [
    ("BM ING", "OKI", "etf_gpw", 500, 6, 72),               # 0,37% × 500 = 1,85 zł, więc działa minimum 6 zł; 12 × 6
    ("BM ING", "OKI", "akcje_gpw", 10_000, 37, 444),        # 0,37% × 10 000; na OKI promocji nie ma
    ("BM ING", "IKE", "akcje_gpw", 10_000, 0, 0),
    ("BM PKO BP", "IKE", "etf_gpw", 500, 5, 120),           # 12 × 5 zł + 60 zł za prowadzenie
    ("BM Alior", "IKE", "akcje_gpw", 1000, 3.8, 45.6),      # 0,38% × 1000 = 3,80 zł, więcej niż minimum 3 zł
    ("DM BDM", "IKZE", "etf_gpw", 500, 1, 12),              # 0,20% × 500, bez minimum
    ("Millennium", "IKZE", "etf_gpw", 500, 4.9, 58.8),      # 0,38% × 500 = 1,90 zł, minimum 4,90 zł
    ("mBank", "IKE", "etf_gpw", 500, 0, 0)])
def test_broker_recznie(nazwa, konto, rynek, kwota, prowizja, rok):
    x = _wiersz(_b(kwota=kwota, konto=konto, rynek=rynek), nazwa)
    assert x["prowizja"] == pytest.approx(prowizja) and x["koszt_roczny"] == pytest.approx(rok)


def test_broker_minimum_i_prog():
    x = _wiersz(_b(kwota=500, rynek="akcje_gpw"), "DM BOŚ")
    assert x["dziala_minimum"] and x["minimum_przestaje_dzialac_od_kwoty"] == pytest.approx(5 / 0.0038)
    assert not _wiersz(_b(kwota=2000, rynek="akcje_gpw"), "DM BOŚ")["dziala_minimum"]


@pytest.mark.parametrize("nazwa,rynek,do,po", [
    ("DM BOŚ", "etf_gpw", "2028-02-29", 60),                # 12 × 5 zł
    ("DM BOŚ", "etf_zagranica", "2028-02-29", 180),         # 12 × (14 zł + 0,1% × 1000)
    ("Erste", "etf_zagranica", "2028-06-30", 312),          # 12 × (25 + 1)
    ("BM ING", "akcje_gpw", "2027-12-31", 72),
    ("Noble", "etf_gpw", "2027-03-31", None), ("DM BOŚ", "akcje_gpw", None, None), ("XTB", "etf_gpw", None, None)])
def test_broker_koniec_promocji(nazwa, rynek, do, po):
    x = _wiersz(_b(kwota=1000, rynek=rynek), nazwa)
    assert x["promocja_do"] == do and x["koszt_roczny_po_promocji"] == (po if po is None else pytest.approx(po))


def test_broker_zagranica_nie_zgaduje_przewalutowania():
    w = _b(kwota=1000, rynek="etf_zagranica")
    assert {x["broker"].split()[0]: round(x["koszt_zakupu"], 2) for x in w["brokerzy"]} == {"DM": 1, "mBank": 1, "Erste": 1, "XTB": 5}   # 0,1% i 0,5% × 1000
    assert {x["broker"] for x in w["bez_kompletu_danych"]} == {"BM Alior Banku", "DM BDM"} and {x["koszt_roczny"] for x in w["bez_kompletu_danych"]} == {None}
    z = _b(kwota=1000, rynek="etf_zagranica", przewalutowanie_pct=0.3)
    assert z["bez_kompletu_danych"] == [] and _wiersz(z, "DM BDM")["koszt_zakupu"] == pytest.approx(28)   # 25 zł + 3 zł
    assert _wiersz(z, "XTB")["koszt_zakupu"] == pytest.approx(5)   # stawka z tabeli wygrywa z założeniem
    assert not _wiersz(z, "BM Alior")["przewalutowanie_z_tabeli_brokera"]


def test_broker_oki_ike_i_wlasny_cennik():
    w = _b(kwota=2000, konto="oki", rynek="akcje_gpw", prowizja_pct=0.3, prowizja_min_zl=10)
    assert {x["broker"] for x in w["brokerzy"]} == {"XTB", "BM ING", "DM BDM", "Twój cennik"} and _wiersz(w, "Noble")["prowizja"] == 5
    assert _wiersz(w, "Twój")["koszt_zakupu"] == 10 and not any(x["promocja_do"] for x in w["brokerzy"])
    assert not any("Noble" in x["broker"] for x in _b(kwota=500, konto="OKI")["brokerzy"])   # na OKI tylko akcje i obligacje
    assert not any("PKO" in x["broker"] for x in _b(kwota=500, konto="IKZE")["brokerzy"])
    assert len(_b(kwota=500)["najtansi_z_policzonych"]) == 7


@pytest.mark.parametrize("a", [{}, {"kwota": 0}, {"kwota": 500, "konto": "PPK"}, {"kwota": 500, "rynek": "krypto"}, {"kwota": 500, "zakupow_rocznie": 0}])
def test_broker_bledy(a):
    with pytest.raises(ValueError):
        _b(**a)


def test_broker_dane_tylko_od_brokerow():
    dozwolone = {"xtb": "xtb.com", "bossa": "bossa.pl", "mbank": "mbank.pl", "erste": "erste.pl", "alior": "aliorbank.pl", "ing": "ing.pl",
                 "pko": "pkobp.pl", "noble": "noblesecurities.pl", "bdm": "bdm.pl", "millennium": "millenniumbm.pl"}
    assert {b["id"] for b in broker.DANE["brokerzy"]} == set(dozwolone)
    for b in broker.DANE["brokerzy"]:
        assert b["zrodla"] and all(z.split("/")[2].endswith(dozwolone[b["id"]]) for z in b["zrodla"])


def _r(**a):
    return N.refinansowanie_kredytu_pl({"kwota_pozostala": 400_000, "lata_pozostale": 25, **a})


def test_refinansowanie_marza_i_wskaznik_to_samo_co_stopa():
    a = _r(marza_stara=2.2, wskaznik_stary="wibor3m", marza_nowa=1.9, wskaznik_nowy="polstr", wartosc_wskaznika_nowy=3.62)["wynik"]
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
