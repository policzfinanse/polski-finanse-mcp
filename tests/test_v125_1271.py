"""Zlecenie 1271: kryptowaluty, złoto, składka zdrowotna za rok, spadek i zachowek. Kwoty policzone ręcznie z ustaw, nie z tego samego kodu."""
import random
import re
from pathlib import Path

import pytest

from finanse_pl_mcp import narzedzia as M, reguly as R

SRC = Path(__file__).parents[1] / "src/finanse_pl_mcp"
wynik = lambda n, **k: M.FUNKCJE[n](k)["wynik"]
krypto = lambda *l: wynik("kryptowaluty_pit38_lata_pl", lata=[{"rok": r, "przychod": p, "koszty": k} for r, p, k in l])
rzecz = lambda a, b, zakup, cena, **k: wynik("sprzedaz_zlota_i_rzeczy_pl", data_zakupu=a, data_sprzedazy=b, cena_zakupu=zakup, cena_sprzedazy=cena, **k)
zdr = lambda forma, kwota, wpl=0, **k: wynik("roczna_skladka_zdrowotna_2027", forma=forma, kwota_rok=kwota, zaplacone_skladki=wpl, **k)
spadek = lambda **k: wynik("spadek_bez_testamentu_i_zachowek_pl", **k)


def test_krypto_rok_po_roku():
    w = krypto((2024, 0, 20000), (2027, 50000, 0))
    assert (w["podatek_razem"], w["podatek_gdy_nie_wpiszesz_dawnych_zakupow"], w["oszczednosc"], w["koszty_na_nastepny_rok"]) == (5700, 9500, 3800, 0)
    w = krypto((2026, 10000, 30000), (2027, 5000, 0))
    assert w["podatek_razem"] == 0 and w["koszty_na_nastepny_rok"] == 15000 and [x["na_nastepny_rok"] for x in w["lata"]] == [20000, 15000]


def test_zloto_pol_roku_od_konca_miesiaca():
    assert rzecz("2027-01-01", "2027-07-31", 15000, 20000, inny_dochod_rok=70000) == rzecz("2027-01-31", "2027-07-31", 15000, 20000, inny_dochod_rok=70000)
    assert rzecz("2027-01-31", "2027-07-31", 15000, 20000, inny_dochod_rok=70000)["podatek"] == 600 and rzecz("2027-01-31", "2027-08-01", 15000, 20000, inny_dochod_rok=70000)["podatek"] == 0
    assert rzecz("2027-01-31", "2027-02-10", 15000, 20000, inny_dochod_rok=120000)["podatek"] == 1600        # drugi próg
    assert rzecz("2027-01-31", "2027-02-10", 15000, 14000)["zysk"] == -1000 and rzecz("2027-01-31", "2027-02-10", 15000, 14000)["podatek"] == 0


def test_zdrowotna_za_rok():
    assert zdr("skala", 120000, 10000)["doplata"] == 800 and zdr("skala", 0)["skladka_za_rok"] == 5346 and zdr("skala", -5000)["skladka_za_rok"] == 5346      # 9% z 12 × 4950
    assert zdr("liniowy", 240000, 12000)["zwrot"] == 240 and zdr("liniowy", 109102)["skladka_za_rok"] == 5346 and zdr("skala", 0, miesiecy=3)["skladka_za_rok"] == 1336.5
    assert zdr("ryczalt", 60000)["skladka_za_rok"] < zdr("ryczalt", 60000.01)["skladka_za_rok"] < zdr("ryczalt", 300000.01)["skladka_za_rok"]


def test_spadek_i_zachowek():
    assert spadek(majatek=600000, dzieci=5, malzonek=True)["bez_testamentu_na_osobe"]["malzonek"] == 150000             # nie mniej niż 1/4
    assert spadek(majatek=600000, malzonek=True, rodzice=1, rodzenstwo=2)["bez_testamentu_na_osobe"] == {"malzonek": 300000, "dziecko": 0, "rodzic": 150000, "rodzenstwo": 75000}
    w = spadek(majatek=600000, dzieci=2, malzonek=True, zachowek_dla="dziecko", darowizny_do_doliczenia=180000, otrzymane_wczesniej=60000)
    assert (w["podstawa_zachowku"], w["zachowek"], w["zachowek_do_zaplaty"], w["zachowek_ulamek"]) == (780000, 130000, 70000, "1/6")
    assert spadek(majatek=600000, dzieci=1, zachowek_dla="dziecko", maloletni_albo_niezdolny_do_pracy=True)["zachowek"] == 400000
    assert "zachowek" not in spadek(majatek=600000, dzieci=1)


@pytest.mark.parametrize("n, zle", [
    ("kryptowaluty_pit38_lata_pl", {}), ("kryptowaluty_pit38_lata_pl", {"lata": [{"rok": 2027}, {"rok": 2027}]}), ("kryptowaluty_pit38_lata_pl", {"lata": [{"rok": 2019}]}), ("kryptowaluty_pit38_lata_pl", {"lata": [{"rok": 2027, "koszty": -1}]}),
    ("sprzedaz_zlota_i_rzeczy_pl", {"data_zakupu": "2027-02-01", "data_sprzedazy": "2027-01-01", "cena_zakupu": 1, "cena_sprzedazy": 1}), ("sprzedaz_zlota_i_rzeczy_pl", {"data_zakupu": "2027-02-01", "data_sprzedazy": "2027-03-01"}),
    ("roczna_skladka_zdrowotna_2027", {"forma": "karta", "kwota_rok": 1}), ("roczna_skladka_zdrowotna_2027", {"forma": "ryczalt", "kwota_rok": -1}), ("roczna_skladka_zdrowotna_2027", {"forma": "skala", "kwota_rok": 1, "miesiecy": 13}),
    ("spadek_bez_testamentu_i_zachowek_pl", {"majatek": 1000}), ("spadek_bez_testamentu_i_zachowek_pl", {"majatek": 1000, "dzieci": 1, "rodzice": 1, "zachowek_dla": "rodzic"}), ("spadek_bez_testamentu_i_zachowek_pl", {"majatek": 1000, "rodzenstwo": 1, "zachowek_dla": "rodzenstwo"}),
    ("spadek_bez_testamentu_i_zachowek_pl", {"majatek": -1, "dzieci": 1})])
def test_zle_dane_to_odmowa(n, zle):
    with pytest.raises(ValueError):
        M.FUNKCJE[n](zle)


def test_starsze_narzedzie_o_darowiznach_zgadza_sie_z_regulami():
    """2000 losowych darowizn: to samo co do złotówki w narzędziu z wersji 7 i w nowej funkcji pakietu"""
    los = random.Random(1271)
    osoby = {"rodzic": "dziecko", "dziadkowie": "wnuk", "rodzenstwo": "rodzenstwo", "tesciowie_ziec_synowa": "ziec", "wujek_ciotka": "dziecko_rodzenstwa", "inna_osoba": "obcy", "malzonek": "malzonek"}
    for _ in range(2000):
        od, kto = los.choice(list(osoby.items()))
        kwota, wcz, forma, na_czas = los.choice([los.randint(1, 60000), los.randint(1, 900000)]), los.choice([0, los.randint(0, 5000)]), los.choice(["przelew", "gotowka", "rzecz", "notariusz", "spadek"]), los.random() < .5
        a = wynik("darowizna_spadek_sdz2", kwota=kwota, od_kogo=od, wczesniej_od_tej_osoby=wcz, forma=forma, zgloszenie_w_terminie=na_czas)["podatek"]
        b = R.spadek_darowizna(2027, kwota, kto, wczesniej=[{"rok": 2026, "kwota": wcz}], spadek=forma == "spadek", zgloszona=na_czas, notariusz=forma == "notariusz", pieniadze=forma in ("przelew", "gotowka"), przelew=forma == "przelew")["podatek"]
        assert a == b, (od, kwota, wcz, forma, na_czas)


def test_termin_z_soboty_i_swieta_przechodzi_dalej():
    t = lambda dzien: wynik("darowizna_spadek_sdz2", kwota=50000, od_kogo="rodzic", data=dzien)["termin"]
    assert t("2026-11-01") == "2027-05-04" and t("2027-03-15") == "2027-09-15"


def test_polstr_podaje_uzytkownik():
    d = {"kwota_pozostala": 400000, "lata_pozostale": 25, "marza_stara": 2.2, "wskaznik_stary": "wibor3m", "marza_nowa": 1.9, "wskaznik_nowy": "polstr"}
    with pytest.raises(ValueError, match="wartosc_wskaznika_nowy"):
        M.FUNKCJE["refinansowanie_kredytu_pl"](d)
    assert wynik("refinansowanie_kredytu_pl", **d, wartosc_wskaznika_nowy=3.6)["oprocentowanie_nowe"] == pytest.approx(0.055)


def test_teksty_i_brak_danych_licencjonowanych():
    t = (SRC / "narzedzia_v125.py").read_text(encoding="utf-8")
    assert "\u2014" not in t and "\u2013" not in t and t.count("STATUS_OPISU") >= 5
    for p in (SRC / "dane").rglob("*.json"):
        x = p.read_text(encoding="utf-8").lower()
        assert x.count("gpwbenchmark") == x.count('"https://gpwbenchmark.pl/"') and '"gpw benchmark, http' not in x, p.name      # wolno wskazać adres źródła, nie wolno dołączyć jego danych
        assert not re.search(r'"[^"]*polstr[^"]*":\s*[\[\d]', x), p.name
