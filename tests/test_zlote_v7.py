"""Zlecenie 513: 19 narzędzi v7.0. Wartości policzone na kartce (działania w komentarzach), nie przez sprawdzany kod."""
import json
import os
from pathlib import Path

import pytest

from finanse_pl_mcp import narzedzia as N, narzedzia_v7 as V
from test_v2 import PRZYKLADY

G = lambda x: pytest.approx(x, abs=0.01)
NOWE = list(V.FUNKCJE)
w = lambda n, **a: N.FUNKCJE[n](a)["wynik"]


@pytest.mark.parametrize("nazwa", NOWE)
def test_kazda_odpowiedz_ma_kroki_podstawe_i_zrodlo(nazwa):
    d = N.FUNKCJE[nazwa](PRZYKLADY[nazwa][0])
    assert isinstance(d["wynik_zl"], (int, float)) and d["stan_prawny"] == V.STAN_PRAWNY
    assert d["kroki"] and all(set(k) == {"opis", "dzialanie", "wynik"} and all(isinstance(x, str) and x for x in k.values()) for k in d["kroki"])
    assert d["podstawa_prawna"] and d["zrodlo_pierwotne"] and all(u.startswith("https://") for u in d["zrodlo_pierwotne"])
    assert d["policz_w_przegladarce"].startswith("Policz w przeglądarce: https://policzfinanse.pl/")
    tekst = json.dumps(d, ensure_ascii=False)
    assert not {chr(8212), chr(8211)} & set(tekst)
    assert len(NOWE) == 19


def test_anatomia_pensji():
    # 9 000 × 12 = 108 000; składki 13,71% = 14 806,80; zdrowotna 9% z 93 193,20 = 8 387,39; PIT 12% z 90 193 − 3 600 = 7 223
    r = w("anatomia_pensji_klin_pl", brutto_mies=9000)
    assert r["rok"]["na_reke"] == G(108_000 - 14_806.80 - 8_387.39 - 7_223)
    assert r["klin_proc"] == pytest.approx(100 * (1 - 77_582.81 / 130_118.40), abs=1e-3)      # firma: 20,48% ponad brutto
    # 1 000 zł podwyżki rocznie po 1 200 zł: 100 × (1 − 0,1371) × (1 − 0,09 − 0,12) = 68,17, a PIT w pełnych złotych daje kilka groszy różnicy
    assert r["z_kolejnych_100_zl_brutto_na_reke"] == pytest.approx(68.17, abs=0.09)
    assert w("anatomia_pensji_klin_pl", netto_mies=77_582.81 / 12)["brutto_mies"] == pytest.approx(9000, abs=0.2)


def test_limit_30():
    # 12 × 30 000 = 360 000; ponad limit 59 010; 11,26% = 6 644,53. Po 10 miesiącach 300 000, więc limit pęka w listopadzie
    r = w("limit_30_krotnosci_miesiace", brutto_mies=30_000)
    assert r["mniej_skladek_w_roku"] == G(59_010 * 0.1126) and r["miesiace"][9]["emerytalna_i_rentowa"] == G(3378)
    assert r["miesiace"][10]["emerytalna_i_rentowa"] == G(990 * 0.1126) and r["miesiace"][11]["emerytalna_i_rentowa"] == 0
    assert sum(m["na_reke"] for m in r["miesiace"]) == pytest.approx(r["na_reke_rok"], abs=2)
    n = w("limit_30_krotnosci_miesiace", brutto_mies=25_000)
    assert not n["limit_przekroczony"] and n["mniej_skladek_w_roku"] == 0


def test_klif_ryczaltu():
    # zdrowotna: 9 782,77 × 60% × 9% × 12 = 6 339,24 oraz × 100% = 10 565,39; połowa obniża podstawę 12%
    r = w("ryczalt_zdrowotna_klif_2027", przychod_rok=84_000)
    p = r["progi"][0]
    assert p["zdrowotna_rok_po"] - p["zdrowotna_rok_przed"] == pytest.approx(9782.77 * 0.4 * 0.09 * 12, abs=0.1)
    assert p["mniej_na_reke_po_przekroczeniu"] == pytest.approx(4226.16 * (1 - 0.06), abs=2)
    assert p["od_jakiego_przychodu_znow_masz_wiecej"] == pytest.approx(p["twoj_prog_przychodu"] + 4226.16 * 0.94 / 0.88, abs=12)   # ryczałt w pełnych złotych
    assert not w("ryczalt_zdrowotna_klif_2027", przychod_rok=80_000)["w_strefie_straty"]


def test_nierejestrowana():
    # 2,25 × 4 950 = 11 137,50; PIT: 20 800 × 12% = 2 496 przy pensji nad kwotą wolną
    r = w("dzialalnosc_nierejestrowana_limit_2027", przychody_miesieczne=[3712.5, 3712.5, 3712.5])
    assert r["bez_rejestracji"] and r["kwartaly"][0]["zostalo_do_limitu"] == 0
    assert w("dzialalnosc_nierejestrowana_limit_2027", przychody_miesieczne=[0, 0, 11_137.51])["miesiac_przekroczenia"] == "marzec"


def test_darowizna():
    # grupa I: 100 000 − 36 120 = 63 880; do 23 665 zł podatek 946,60 (3% i 5%), potem 7% z 40 215 = 2 815,05; razem 3 761,65
    assert w("darowizna_spadek_sdz2", kwota=100_000, od_kogo="rodzic", forma="gotowka")["podatek"] == 3762
    assert w("darowizna_spadek_sdz2", kwota=36_120, od_kogo="rodzic", forma="gotowka")["podatek"] == 0
    p = w("darowizna_spadek_sdz2", kwota=10_000, od_kogo="partner_bez_slubu", data="2027-01-31")
    assert p["co_zlozyc"] == "SD-3 w miesiąc" and p["termin"] == "2027-03-01"  # 28 lutego 2027 to niedziela
    # dwie darowizny po 50 000 = jedna na 100 000: podatek od drugiej to reszta
    a, b = (w("darowizna_spadek_sdz2", kwota=50_000, wczesniej_od_tej_osoby=x, od_kogo="szwagier")["podatek"] for x in (0, 50_000))
    assert abs(a + b - w("darowizna_spadek_sdz2", kwota=100_000, od_kogo="szwagier")["podatek"]) <= 1


def test_ulga_mieszkaniowa():
    # 400 000 × 1,132 × 1,033 × 1,04 × 1,029 = 500 559,21; dochód 99 440,79, podatek 19% z 99 441 = 18 894
    assert w("ulga_mieszkaniowa_5_lat", cena_sprzedazy=600_000, cena_zakupu=400_000, rok_zakupu=2021)["podatek_bez_ulgi"] == 0
    r = w("ulga_mieszkaniowa_5_lat", cena_sprzedazy=600_000, cena_zakupu=400_000, rok_zakupu=2022, wydatki_na_wlasne_mieszkanie=600_000)
    assert (r["podatek_bez_ulgi"], r["podatek_z_ulga"], r["wydac_do"], r["pit39_do"], r["pierwszy_rok_sprzedazy_bez_podatku"]) == (18_894, 0, "2030-12-31", "2028-04-30", 2028)


def test_stara_seria():
    r = w("obligacje_zamiana_starej_serii", seria="edo0332")
    assert r["oplata_za_wczesniejszy_wykup_zl"] == 2 and r["miesiace_od_zakupu"] == 57 and r["oprocentowanie_kolejnych_okresow_proc"][0] == 2.2
    v = 100
    for p in r["oprocentowanie_kolejnych_okresow_proc"][:4]:
        v = round(v * (1 + p / 100), 2)
    # piąty rok trwa od 1 marca 2026: 57 pełnych miesięcy = 4 lata i 9 miesięcy; opłata 2 zł, Belka 19% od reszty zysku
    brutto = v * (1 + r["oprocentowanie_kolejnych_okresow_proc"][4] / 100 * 9 / 12)
    assert r["dzis_dostaniesz"] == pytest.approx(100 * (brutto - 2 - 0.19 * (brutto - 2 - 100)), rel=0.0015)
    with pytest.raises(ValueError, match="nie ma wśród"):
        w("obligacje_zamiana_starej_serii", seria="EDO9999")


def test_powiaty():
    r = w("powiat_porownaj_380", powiat_a="Radom", powiat_b="Kielce", metraz_m2=50)
    assert r["a"]["cena_mieszkania_zl"] == 50 * 6941 and r["a_minus_b"]["cena_mieszkania_zl"] == 50 * (6941 - 9140)
    assert r["w_ktorym_szybciej_na_mieszkanie"].startswith("Radom")
    with pytest.raises(ValueError, match="różne"):
        w("powiat_porownaj_380", powiat_a="Radom", powiat_b="Radom")


def test_koszt_dziecka_jak_na_stronie():
    r = w("koszt_dziecka_0_18_pl")
    # strona /koszt-dziecka-polska: 341 363 − 178 508 + 111 539 + 6 089 = 280 484 zł; tu cena metra bez zaokrąglenia do 1 zł
    assert r["razem_przez_18_lat"] == pytest.approx(280_484, abs=5)
    assert w("koszt_dziecka_0_18_pl", ktore="drugie")["wydatki"] == pytest.approx(191_877, abs=5)
    # 800+ bez inflacji: 216 × 800 = 172 800
    assert w("koszt_dziecka_0_18_pl", inflacja=0)["swiadczenie_800_plus"] == G(172_800)


def test_rady():
    for r in V.RADY["rady"]:
        assert w("sprawdz_rade_empirycznie", rada=r["id"])["id"] == r["id"]
        assert w("sprawdz_rade_empirycznie", rada=r["rada"])["id"] == r["id"], r["rada"]
    assert len(V.RADY["rady"]) == 50
    with pytest.raises(ValueError, match="nie mamy takiej"):
        w("sprawdz_rade_empirycznie", rada="kup los na loterii")


def test_para():
    # 20 000 brutto: społeczne 240 000 × 13,71% = 32 904; dochód 204 096; PIT 10 800 + 32% × 84 096 = 37 711
    # razem: połowa 102 048 × 12% − 3 600 = 8 645,76 → × 2 = 17 291,52
    r = w("para_wspolny_pit_i_limity_2027", a_kwota_mies=20_000, b_zrodlo="brak")
    assert r["zyskujecie"] == 37_711 - 17_292 and r["limity_2027_dla_pary"]["ike"] == 60_198
    assert not w("para_wspolny_pit_i_limity_2027", a_zrodlo="firma_liniowy", a_kwota_mies=20_000)["wspolny_pit_mozliwy"]


def _tr(*x):
    return [dict(zip(("typ", "data", "instrument", "rachunek", "ilosc", "cena"), t)) for t in x]


def test_tlh():
    # zysk 10 000. W BBB strata 50 zł na sztuce: 100 szt. = 5 000, podatek 1 900 → 950
    tr = _tr(("kupno", "2026-02-02", "AAA", "A", 100, 100), ("sprzedaz", "2027-03-01", "AAA", "A", 100, 200), ("kupno", "2026-05-04", "BBB", "B", 300, 200))
    r = w("cfo_tlh_multi_broker_fifo", transakcje=tr, ceny_teraz=[{"instrument": "BBB", "cena": 150}])
    assert r["sprzedaj"] == [{"rachunek": "B", "instrument": "BBB", "sztuk": 200, "strata": 10_000}] and r["mniej_podatku_w_tym_roku"] == 1900     # 200 szt. wystarcza, reszta zostaje
    # FIFO: najpierw tania partia z zyskiem 50 × 50, dopiero potem strata 50 × 150, więc na czysto 5 000
    tr = tr[:2] + _tr(("kupno", "2026-05-04", "BBB", "B", 50, 100), ("kupno", "2026-06-01", "BBB", "B", 50, 300))
    r = w("cfo_tlh_multi_broker_fifo", transakcje=tr, ceny_teraz=[{"instrument": "BBB", "cena": 150}])
    assert r["sprzedaj"][0]["sztuk"] == 100 and r["sprzedaj"][0]["strata"] == 5000


def test_najem_xirr():
    assert V.irr_roczne([-1000] + [0] * 11 + [1100]) == pytest.approx(0.10)
    assert V.irr_roczne([-1000, *[0] * 23, 1210]) == pytest.approx(0.10, abs=1e-6)
    # bez kredytu, bez kosztów i wzrostów: czynsz 1 000 × 12, ryczałt 8,5%, cena 240 000 i koszty zakupu
    a = dict(cena_mieszkania=240_000, czynsz_mies=1000, wklad_wlasny=100, pustostan_mies_w_roku=0, wzrost_cen=0, wzrost_czynszu=0, remont_na_start=0, remont_co_5_lat=0, koszty_wlasciciela=0, koszty_sprzedazy=0, lata=10)
    r = w("cfo_nieruchomosc_wynajem_vs_etf", **a)
    assert r["pierwszy_rok"]["ryczalt"] == G(1020) and r["roe_po_latach"][1]["roe_proc"] == pytest.approx(100 * 10_980 / 240_000, abs=1e-3)
    assert w("cfo_nieruchomosc_wynajem_vs_etf", **{**a, "cena_mieszkania": 20_000, "czynsz_mies": 100, "stopa_etf": 7, "konto_etf": "ike"})["roczna_stopa_zwrotu_xirr_proc"]["ETF"] == pytest.approx(7, abs=0.02)


def test_kalendarz():
    r = w("cfo_kalendarz_plynnosci_12m", gotowka_na_start=1000, dochod_mies=5000, wydatki_mies=5000, miesiac_startu=11, zdarzenia=[{"miesiac": 1, "kwota": -4000}])
    assert r["najnizszy_stan"] == {"miesiac": "styczeń", "kwota": -3000} and r["o_tyle_mniej_wydawac_co_miesiac"] == 1000      # styczeń to trzeci miesiąc: 3 000 ÷ 3


def test_stress():
    # pensje 6 000 + 4 000, wydatki 7 000. Bez 6 000: brakuje 3 000 × 6 = 18 000, zapas 9 000 to połowa: 12,5 pkt. Zasiłek: 8 800 > 7 000. Drożyzna: 8 050 < 10 000. Razem 87,5
    r = w("cfo_stress_test_rodziny", dochod_1_na_reke=6000, dochod_2_na_reke=4000, wydatki_mies_bez_rat=7000, poduszka=9000)
    assert r["kryzysy"]["utrata_wiekszej_pensji"]["punkty"] == 12.5 and r["wynik_odpornosci"] == 88
    assert w("cfo_stress_test_rodziny", dochod_1_na_reke=5000, wydatki_mies_bez_rat=5000)["wynik_odpornosci"] == 25      # tylko wyższe stopy bez kredytu nie szkodzą


def test_wyplaty_cztery_kolejnosci():
    r = w("cfo_kolejnosc_wyplat_emerytura", zwykle=300_000, zwykle_wplacone=100_000, ike=300_000, wyplata_mies=1000, stopa_zwrotu=0, inflacja=0)
    s = r["strategie"]
    # najpierw IKE: 300 000 starcza na 25 lat, potem 5 lat ze zwykłego. Przy zwrocie 0% podatek od zysku i tak się nie zmienia: 19% × 200 000 = 38 000
    assert len(s) == 4 and all(x["zostaje_w_wieku_90_lat_w_cenach_z_dzis"] == G(600_000 - 38_000 - 360_000) for x in s.values())
    # 222 700 ÷ 222,7 = 1 000 zł brutto; 9% zdrowotnej, bez PIT
    assert w("cfo_kolejnosc_wyplat_emerytura", ike=1000, wyplata_mies=1000, kapital_w_zus=222_700)["emerytura_zus_na_reke_mies"] == G(910)


def test_czy_stac():
    r = w("cfo_czy_stac_mnie", cena=5000, gotowka=20_000, dochod_na_reke_mies=8400, wydatki_mies=5000, lat_do_emerytury=1, zwrot_realny_proc=0)
    assert r["odpowiedz"] == "tak, z gotówki" and r["godzin_pracy"] == 100 and r["gdyby_zainwestowac"]["na_koniec_w_cenach_z_dzis"] == 5000
    assert w("cfo_czy_stac_mnie", cena=3000, gotowka=15_000, dochod_na_reke_mies=8000, wydatki_mies=5000, rata=320, liczba_rat=10)["raty"]["rrso_proc"] == pytest.approx(15.27, abs=0.01)
    assert w("cfo_czy_stac_mnie", cena=3000, dochod_na_reke_mies=5000, wydatki_mies=5000)["odpowiedz"] == "nie przy tych wydatkach"


def test_trzy_ruchy():
    # wolne 15 000: dług 8 000 × 20% = 1 600, reszta 7 000 × 7% = 490. Odwrotnie (cały kredyt najpierw) byłoby 1 050
    r = w("cfo_optymalizuj_3_ruchy", profil={"gotowka": 30_000, "wydatki_mies": 5000, "drogi_dlug": 8000, "drogi_dlug_proc": 20, "saldo_kredytu": 200_000, "oprocentowanie_kredytu": 7})
    assert r["razem_w_12_mies_zl"] == 2090 and r["zostaje_wolnej_gotowki"] == 0
    # PPK przy 8 000: firma 120 zł − 14,40 zł PIT = 105,60 × 12 + 250 + 240 = 1 757,20
    assert w("cfo_optymalizuj_3_ruchy", profil={"brutto_mies": 8000, "ma_ppk": False})["ruchy"][0]["zysk_w_12_mies_zl"] == 1757.2
    with pytest.raises(ValueError, match="nieznane pola"):
        w("cfo_optymalizuj_3_ruchy", profil={"imie": "x"})


def test_policz_regule():
    r = w("policz_regule_pl", funkcja="kredyt", dane={"kwota": 400_000, "proc": 6.5, "miesiecy": 300})
    assert r["odpowiedz"]["pierwsza_rata"] == 2700.83
    for zle in ({"funkcja": "exec", "dane": {}}, {"funkcja": "kredyt", "dane": {"kwota": 1}}, {"funkcja": "kredyt", "dane": {"kwota": 1, "proc": 1, "miesiecy": 10**9}}, {"funkcja": "kredyt", "dane": []}):
        with pytest.raises(ValueError):
            N.FUNKCJE["policz_regule_pl"](zle)


FINBENCH = Path(os.environ.get("FINBENCH", "."))


@pytest.mark.skipif(not any((FINBENCH / p).is_file() for p in ("finbench_cfo_30.json", "finbench_cfo_100.json")), reason="podaj folder z plikami FinBench w zmiennej FINBENCH")
def test_caly_finbench_przez_serwer(monkeypatch):
    import importlib.util
    s = importlib.util.spec_from_file_location("fb", Path(__file__).resolve().parents[1] / "scripts" / "finbench_przez_mcp.py")
    m = importlib.util.module_from_spec(s)
    monkeypatch.syspath_prepend(str(Path(s.origin).parent))
    s.loader.exec_module(m)
    r = m.policz(FINBENCH)
    assert r["bledy"] == [] and (r["pytania"], r["sytuacje"]) == (r["pytan"], r["sytuacji"])
