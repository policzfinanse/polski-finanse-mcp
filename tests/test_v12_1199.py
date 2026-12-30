"""Zlecenie 1199: najem, PIT-38 z sum, archiwa i sprzedaż mieszkania. Kwoty policzone ręcznie albo przepisane z aktu, nie z tego samego kodu."""
import json
from pathlib import Path

import pytest

from finanse_pl_mcp import narzedzia as M
from finanse_pl_mcp.narzedzia_v12 import ARCHIWA, SERIE

wynik = lambda n, **k: M.FUNKCJE[n](k)["wynik"]
najem = lambda **k: wynik("podatek_od_najmu_2027", **k)
pit38 = lambda **k: wynik("pit38_z_podsumowania_2027", **k)
arch = lambda **k: wynik("archiwum_stop_kursow_zlota_pl", **k)
zus = lambda **k: wynik("waloryzacja_konta_zus_pl", **k)
dom = lambda **k: wynik("ulga_mieszkaniowa_5_lat", **k)


@pytest.mark.parametrize("dane, podatek", [
    ({"czynsz_mies": 3000}, 3060), ({"czynsz_mies": 3000, "miesiecy": 7}, 1785), ({"przychod_rok": 100000}, 8500), ({"przychod_rok": 180000}, 18500), ({"przychod_rok": 0}, 0),
    ({"przychod_rok": 180000, "najemca_to_twoja_firma": True}, 20500), ({"przychod_rok": 260000, "malzonkowie_razem": True}, 24500), ({"przychod_rok": 260000}, 28500)])
def test_najem(dane, podatek):
    assert najem(**dane)["podatek"] == podatek


@pytest.mark.parametrize("dane, pola", [
    ({"wynik_ze_sprzedazy": 10000}, {"podatek": 1900}),
    ({"wynik_ze_sprzedazy": 10000, "straty": [{"rok": 2025, "kwota": 6000}]}, {"odliczona_strata": 3000, "podatek": 1330}),
    ({"wynik_ze_sprzedazy": 10000, "straty": [{"rok": 2025, "kwota": 6000, "jednorazowo": True}]}, {"odliczona_strata": 6000, "podatek": 760}),
    ({"wynik_ze_sprzedazy": -5000, "dywidendy": [{"kwota_zl": 4000, "kraj": "USA", "pobrano_proc": 15}]}, {"podatek": 160, "strata_na_kolejne_lata": 5000}),
    ({"dywidendy": [{"kwota_zl": 1000, "kraj": "usa", "pobrano_proc": 30}]}, {"podatek": 40, "przepada": 150}),
    ({"dywidendy": [{"kwota_zl": 1000, "umowa_proc": 25, "pobrano_proc": 25}]}, {"podatek": 0, "przepada": 60})])
def test_pit38_z_sum(dane, pola):
    w = pit38(**dane)
    assert {k: w[k] for k in pola} == pola


def test_archiwum_ma_kazdy_miesiac_i_nie_ma_danych_gpw():
    assert len(SERIE) == 11 and all(len(s["wartosci"]) == 323 for s in SERIE.values()) and (ARCHIWA["od"], ARCHIWA["do"]) == ("2000-01", "2026-11")
    assert "polstr" not in json.dumps(ARCHIWA).lower() and "gpwbenchmark" not in json.dumps(ARCHIWA).lower()


@pytest.mark.parametrize("co, miesiac, ile", [("nbp_referencyjna_koniec", "2000-01", 16.5), ("nbp_referencyjna_koniec", "2020-06", 0.1), ("nbp_referencyjna_koniec", "2022-09", 6.75), ("nbp_referencyjna_koniec", "2026-11", 3.75), ("chfpln_srednia", "2008-07", 2.0149), ("wibor_6m", "2000-04", 17.38)])
def test_archiwum_znane_liczby(co, miesiac, ile):
    assert arch(co=co, miesiac=miesiac)["wartosc"] == ile


def test_archiwum_zmiana():
    a = arch(co="nbp_referencyjna_koniec", miesiac="2021-09", do_miesiaca="2022-09")
    assert a["zmiana_pp"] == pytest.approx(6.65) and a["miesiecy"] == 13 and "zmiana_proc" not in a
    b = arch(co="usdpln_koniec", miesiac="2000-01", do_miesiaca="2026-11")
    assert b["zmiana_proc"] == pytest.approx(100 * (4.1031 / 4.2076 - 1), abs=1e-3)


def test_waloryzacja_jak_w_raporcie_1192():
    k, s = zus(zapisane_na_poczatku_roku=2015), zus(zapisane_na_poczatku_roku=2015, gdzie="subkonto")
    assert (k["stan_konta"], s["stan_konta"]) == (275711.83, 204037.84)
    assert (round(k["ponad_wzrost_cen_proc"], 1), round(s["ponad_wzrost_cen_proc"], 1)) == (74.5, 29.1)
    jeden = zus(kwota=1000, zapisane_na_poczatku_roku=2000, ostatni_rok_waloryzacji=2000)
    assert jeden["stan_konta"] == 1127.20 and jeden["lata"][0]["akt"] == "M.P. z 2006 r. poz. 453"


def test_kazda_waloryzacja_ma_akt():
    assert len(ARCHIWA["konto"]) == 26 and len(ARCHIWA["subkonto"]) == 15
    assert all(w["akt"].startswith("M.P. z ") and w["url"].startswith("https://api.sejm.gov.pl/eli/acts/MP/") for g in ("konto", "subkonto") for w in ARCHIWA[g].values())


def test_mieszkanie():
    d = {"cena_sprzedazy": 600000, "cena_zakupu": 400000}
    assert dom(**d, rok_zakupu=2022)["podatek_bez_ulgi"] == 18894 and dom(**d, rok_zakupu=2021)["podatek_bez_ulgi"] == 0
    assert dom(**d, rok_zakupu=2026)["podatek_bez_ulgi"] == 38000                                        # rok po roku: jeszcze żaden wskaźnik
    assert dom(**d, rok_zakupu=2022, ze_spadku_albo_darowizny=True)["podatek_bez_ulgi"] == 38000         # bez wzrostu ceny
    assert dom(**d, rok_zakupu=2026, odpisy_amortyzacyjne=10000)["podatek_bez_ulgi"] == 39900            # odpisy wracają do dochodu
    pol = dom(**d, rok_zakupu=2026, wydatki_na_wlasne_mieszkanie=300000)
    assert pol["podatek_z_ulga"] == 19000 and pol["ile_jeszcze_wydac_zeby_nie_placic"] == 300000


def test_rok_bez_wskaznikow_mowi_o_tym_wprost():
    d = M.FUNKCJE["ulga_mieszkaniowa_5_lat"]({"cena_sprzedazy": 600000, "cena_zakupu": 400000, "rok_zakupu": 2025, "rok_sprzedazy": 2029})
    assert d["wynik"]["podatek_bez_ulgi"] == 38000 and d["wynik"]["wydac_do"] == "2032-12-31" and "nie mamy wskaźników GUS" in str(d)


@pytest.mark.parametrize("n, zle", [
    ("podatek_od_najmu_2027", {}), ("podatek_od_najmu_2027", {"czynsz_mies": 3000, "przychod_rok": 36000}), ("podatek_od_najmu_2027", {"czynsz_mies": -1}), ("podatek_od_najmu_2027", {"czynsz_mies": 3000, "miesiecy": 13}),
    ("pit38_z_podsumowania_2027", {}), ("pit38_z_podsumowania_2027", {"dywidendy": [{"kwota_zl": 100, "kraj": "Francja", "pobrano_proc": 25}]}), ("pit38_z_podsumowania_2027", {"dywidendy": [{"kwota_zl": -1}]}),
    ("archiwum_stop_kursow_zlota_pl", {"co": "polstr", "miesiac": "2024-01"}), ("archiwum_stop_kursow_zlota_pl", {"co": "wibor_3m", "miesiac": "2024-13"}), ("archiwum_stop_kursow_zlota_pl", {"co": "wibor_3m", "miesiac": "2027-01"}),
    ("archiwum_stop_kursow_zlota_pl", {"co": "wibor_3m", "miesiac": "2024-01", "do_miesiaca": "2023-01"}),
    ("waloryzacja_konta_zus_pl", {}), ("waloryzacja_konta_zus_pl", {"zapisane_na_poczatku_roku": 1999}), ("waloryzacja_konta_zus_pl", {"zapisane_na_poczatku_roku": 2010, "gdzie": "subkonto"}), ("waloryzacja_konta_zus_pl", {"zapisane_na_poczatku_roku": 2020, "ostatni_rok_waloryzacji": 2026})])
def test_zle_dane_to_odmowa(n, zle):
    with pytest.raises(ValueError):
        M.FUNKCJE[n](zle)


def test_teksty_bez_dlugiej_pauzy_i_z_flaga():
    t = (Path(__file__).parents[1] / "src/finanse_pl_mcp/narzedzia_v12.py").read_text(encoding="utf-8")
    assert "\u2014" not in t and "\u2013" not in t and t.count("STATUS_OPISU") >= 5
