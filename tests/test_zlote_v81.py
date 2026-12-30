"""Zlecenie 664: gmina, pensja w innym mieście i podatki z roku. Kwoty policzone ręcznie albo z pliku MF, GUS i ustawy budżetowej."""
import pytest

from finanse_pl_mcp.narzedzia import FUNKCJE, _v81 as V


def w(n, **a):
    return FUNKCJE[n](a)["wynik"]


def test_gminy_sa_wszystkie():
    g = V.GMINY
    assert len(g["teryt"]) == len(set(g["teryt"])) == 2479 and sum(g["osoby"]) == 37_332_510
    assert all(len(g[k]) == 2479 for k in ("nazwa", "osoby", "dochody", "wydatki", "dlug", "dlugProc", "ludnosc", "od2021", "migracje", "przyrost"))
    assert {t[:2] for t in g["teryt"]} == set(g["woj"]) and len(g["woj"]) == 16


def test_gmina_skrajna_i_srodkowa():
    a, b = w("sprawdz_gmine_pl", nazwa_lub_teryt="Kleszczów"), w("sprawdz_gmine_pl", nazwa_lub_teryt="Przytuły")
    assert (a["podatki_gminy_na_osobe"], a["miejsca"]["podatki_gminy"]["kraj"]) == (26_024, 1)
    assert (b["podatki_gminy_na_osobe"], b["miejsca"]["podatki_gminy"]["kraj"]) == (2130, 2479)
    assert a["miejsca"]["podatki_gminy"]["mediana_kraju"] == 4678


@pytest.mark.parametrize("pytanie,teryt", [("lodz", "1061011"), ("ŁÓDŹ", "1061011"), ("gmina Kleszczów", "1001042"), ("Klesczów", "1001042"), ("1001042", "1001042"), ("dobra szczecińska", "3211012")])
def test_szukanie_gminy(pytanie, teryt):
    assert w("sprawdz_gmine_pl", nazwa_lub_teryt=pytanie)["teryt"] == teryt


def test_ta_sama_nazwa_i_nowe_granice_sa_opisane():
    r = FUNKCJE["sprawdz_gmine_pl"]({"nazwa_lub_teryt": "Bolesławiec"})
    assert len(r["wynik"]["inne_pasujace"]) >= 2 and "TERYT" in r["zalozenia_i_uwagi"][0]
    assert r["wynik"]["zmiana_granic_od_2015"] is True and any("zmieniła granice" in u for u in r["zalozenia_i_uwagi"])
    kody = {x["teryt"] for x in r["wynik"]["inne_pasujace"]}
    assert all(w("sprawdz_gmine_pl", nazwa_lub_teryt=k)["teryt"] == k for k in kody)


@pytest.mark.parametrize("zle", ["", "qqqqzzz", "9999999", "123"])
def test_nieznana_gmina(zle):
    with pytest.raises(ValueError):
        w("sprawdz_gmine_pl", nazwa_lub_teryt=zle)


def test_lublin_warszawa_recznie():
    # najem: 9920 × 45 × 5% / 12 = 1860; 17089 × 45 × 5% / 12 = 3204, po zaokrągleniu 3200; bilety 96 i 98
    r = w("rownowaznik_pensji_18_miast", miasto_a="Lublin", miasto_b="Warszawa", pensja_netto=6000)
    assert (r["mieszkanie"], r["bilet_miesieczny"], r["potrzeba_netto"]) == ({"a": 1860, "b": 3200}, {"a": 96, "b": 98}, 7342)
    assert sum(r["z_czego_roznica_brutto"].values()) == pytest.approx(r["roznica_brutto"], abs=0.01)
    assert w("rownowaznik_pensji_18_miast", miasto_a="Lublin", miasto_b="Warszawa", pensja_netto=6000, status_mieszkaniowy="wlasne")["potrzeba_netto"] == 6002


def test_kazda_para_miast_i_droga_powrotna():
    for a in V.MIASTA.values():
        for b in V.MIASTA.values():
            for s in V.STATUSY:
                p = 7000 + V.koszt_domu(b, s) - V.koszt_domu(a, s) + b["b"] - a["b"]
                assert p > 0
        r = w("rownowaznik_pensji_18_miast", miasto_a=a["n"], miasto_b="Kraków", pensja_netto=7000)
        assert w("rownowaznik_pensji_18_miast", miasto_a="krakow", miasto_b=a["n"], pensja_netto=r["potrzeba_netto"])["potrzeba_netto"] == pytest.approx(7000, abs=0.01)


def test_drugi_prog_jest_policzony_i_nazwany():
    r = FUNKCJE["rownowaznik_pensji_18_miast"]({"miasto_a": "Lublin", "miasto_b": "Warszawa", "pensja_netto": 8000})
    assert r["wynik"]["drugi_prog_pit"] == {"a": False, "b": True} and "drugi próg" in r["zalozenia_i_uwagi"][0]
    assert r["wynik"]["roznica_brutto"] > 1.7 * r["wynik"]["roznica_netto"]


def test_podatki_sumuja_sie_do_brutto():
    for k in (4950, 8000, 15_000, 40_000):
        r = w("na_co_ida_moje_podatki_2027", brutto_mies=k, z_vat_w_zakupach=False)
        assert sum(p["rok"] for p in r["pozycje"]) == r["razem_rok"] and sum(p["z_1000_zl"] for p in r["pozycje"]) == 1000
        assert abs(12 * k - 12 * r["na_reke_mies"] - r["razem_rok"]) <= 1
        assert sum(r["dokad"].values()) == pytest.approx(sum(r["skad"].values()), abs=0.01)


def test_8000_brutto_jak_na_stronie():
    assert w("na_co_ida_moje_podatki_2027", brutto_mies=8000, z_vat_w_zakupach=False)["razem_rok"] == 26_598
    assert w("na_co_ida_moje_podatki_2027", brutto_mies=8000)["razem_rok"] == 35_248


@pytest.mark.parametrize("forma", V.FORMY)
def test_z_kwoty_na_reke_wychodzi_ta_sama_kwota(forma):
    r = w("na_co_ida_moje_podatki_2027", netto_mies=9000, forma=forma)
    assert r["na_reke_mies"] == pytest.approx(9000, abs=0.06)
    assert w("na_co_ida_moje_podatki_2027", brutto_mies=r["kwota_mies"], forma=forma)["razem_rok"] == pytest.approx(r["razem_rok"], abs=2)


def test_budzet_dzieli_calosc():
    assert sum(g["p"] for g in V.BUDZET["grupy"]) == pytest.approx(1, abs=1e-4) and sum(g["s"] for g in V.BUDZET["grupy"]) == pytest.approx(1, abs=1e-4)
    assert V.do_zlotowek([1.4, 1.4, 1.2]) == [2, 1, 1] and V.do_zlotowek([0.0, 0.0]) == [0, 0]


@pytest.mark.parametrize("n,a,opis", [("na_co_ida_moje_podatki_2027", {}, "podaj"), ("na_co_ida_moje_podatki_2027", {"brutto_mies": 1500, "forma": "ryczalt"}, "nie wystarcza"), ("rownowaznik_pensji_18_miast", {"miasto_a": "Radom", "miasto_b": "Kraków", "pensja_netto": 5000}, "18 miast")])
def test_bledy_mowia_co_zrobic(n, a, opis):
    with pytest.raises(ValueError, match=opis):
        w(n, **a)


def test_zero_obietnic_i_stan_ustawy():
    r = FUNKCJE["na_co_ida_moje_podatki_2027"]({"brutto_mies": 8000})
    assert any("podpis Prezydenta" in u for u in r["zalozenia_i_uwagi"]) and any("api.sejm.gov.pl" in z for z in r["zrodlo_pierwotne"])
