"""Złote testy 6 narzędzi z v2.1: UoP kontra JDG, luka ZUS, porównywarka ETF, kolejność kont, zerwanie obligacji, najem.

Skąd wzorce:
- tests/wzorce/wzorzec_uop_zus.json: osobna implementacja z tekstu przepisów (nie kod tego repozytorium),
- katalog ETF: te same ISIN, TER i wzór kosztu co porównywarka na policzfinanse.pl,
- obligacje: przykład MF 101,75 zł i rachunki ręczne,
- najem: drugi, niezależny rachunek w tym pliku (strumień wpłat i wartość przyszła ze wzoru) i przypadki do policzenia w głowie.
"""
import json
import math
from pathlib import Path

import pytest

from finanse_pl_mcp import etfy, luka_zus, najem, narzedzia as N, obligacje, oki, plan_kont, uop_jdg, zamiana

WZ = json.loads((Path(__file__).parent / "wzorce" / "wzorzec_uop_zus.json").read_text(encoding="utf-8"))


def blisko(a, b, tol=1e-4):
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=tol)


# ================================================================ stałe 2027
def test_stale_2027_skladki():
    assert oki.PLACA_MINIMALNA_2027 == 4950 and oki.LIMIT_30_KROTNOSCI_2027 == 30 * oki.PROGNOZA_PLAC_2027
    assert round(oki.PODSTAWA_DUZY_ZUS, 2) == 6019.80 and round(oki.PODSTAWA_MALY_ZUS, 2) == 1485.00
    assert round(oki.PODSTAWA_DUZY_ZUS * (oki.SKLADKI_JDG + oki.FUNDUSZ_PRACY), 2) == 2052.15
    assert round(oki.PODSTAWA_MALY_ZUS * oki.SKLADKI_JDG, 2) == 469.85
    assert blisko(oki.SREDNIA_IV_KW_2026, WZ["iv2026"], 1e-9)
    # limit IKZE na JDG = 1,8 × prognoza płac, na etacie 1,2 ×; IKE = 3 ×
    assert round(1.2 * oki.PROGNOZA_PLAC_2027, 2) == oki.LIMIT_IKZE_2027
    assert round(1.8 * oki.PROGNOZA_PLAC_2027, 2) == oki.LIMIT_IKZE_JDG_2027
    assert 3 * oki.PROGNOZA_PLAC_2027 == oki.LIMIT_IKE_2027


# ================================================================ 20. kalkulator_uop_vs_jdg_2027
@pytest.mark.parametrize("c", WZ["uop"], ids=lambda c: str(c["bruttoMies"]))
def test_etat_1do1_z_wzorcem(c):
    w = uop_jdg.rok_etatu(c["bruttoMies"])
    for a, b in (("netto", "netto"), ("pit", "pit"), ("koszt_firmy", "koszt"), ("spoleczne", "spol"), ("zdrowotna", "zdrow")):
        assert blisko(w[a], c[b]), a


@pytest.mark.parametrize("c", WZ["odwrotnie"], ids=lambda c: str(c["koszt"]))
def test_brutto_z_kosztu_1do1(c):
    assert blisko(uop_jdg.brutto_z_kosztu(c["koszt"]), c["brutto"], 1e-6)
    assert blisko(uop_jdg.rok_etatu(c["brutto"])["koszt_firmy"] / 12, c["koszt"], 1e-6)


@pytest.mark.parametrize("c", WZ["jdg"], ids=lambda c: f"{c['faktura']}-{c['zus']}-{c['dni']}-{c['forma']}-{c['stawka']}")
def test_jdg_1do1_z_wzorcem(c):
    przychod = 12 * c["faktura"] * (1 - c["dni"] / uop_jdg.DNI_PRACY)
    w = uop_jdg.rok_jdg(c["forma"], przychod, 12 * c["koszty"], c["zus"], c["stawka"] or 0.12)
    c = dict(c)
    if c["forma"] != "ryczalt" and blisko(c["zdrow"], 12 * 445.50):   # wzorzec ma minimum za rok składkowy, my za kalendarzowy
        c["zdrow"] -= 12.96
        ulga = 0.19 * 12.96 if c["forma"] == "liniowy" and c["pit"] > 0 else 0.0   # na liniowym zdrowotna obniża dochód
        c["pit"] += ulga
        c["netto"] += 12.96 - ulga
    for a, b in (("netto", "netto"), ("pit", "pit"), ("spoleczne", "spol"), ("zdrowotna", "zdrow")):
        assert blisko(w[a], c[b]), a


@pytest.mark.parametrize("brutto,koszty,zus,stawka,przerwy", [
    (4950, 0, "duzy", 0.12, False), (8000, 500, "duzy", 0.12, True), (12_000, 500, "duzy", 0.085, True),
    (15_000, 0, "maly", 0.17, False), (20_000, 1500, "start", 0.15, True), (30_000, 3000, "duzy", 0.14, False)])
def test_faktura_rowna_jak_przeszukanie_krok_po_kroku(brutto, koszty, zus, stawka, przerwy):
    cel = uop_jdg.etat_z_przerwami(brutto, przerwy)["netto"]
    czesc = uop_jdg.czesc_przepracowana(przerwy)
    for formy in (("skala",), ("liniowy",), ("ryczalt",), uop_jdg.FORMY):
        f = 10
        while max(uop_jdg.rok_jdg(x, 12 * f * czesc, 12 * koszty, zus, stawka)["netto"] for x in formy) < cel:
            f += 10
        assert uop_jdg.faktura_rowna(brutto, koszty, zus, stawka, przerwy, formy) == f, formy


def _uop(**a):
    return N.kalkulator_uop_vs_jdg_2027(a)["wynik"]


def test_uop_12_000_brutto_przyklad():
    w = _uop(pensja_brutto=12_000, urlop_i_choroba_bez_faktury=False)
    f = {x["forma"]: x for x in w["formy"]}
    assert blisko(w["koszt_pracodawcy_i_faktura_mies"], 173_491.2 / 12)
    assert round(f["uop"]["na_reke_rok"], 2) == 101_871.98
    assert w["ranking"] == sorted(f, key=lambda k: -f[k]["na_reke_rok"])
    assert w["ryczalt_na_reke_mies_przy_stawkach"]["12%"] == pytest.approx(f["ryczalt"]["na_reke_mies"])


def test_uop_ulga_ikze_pelny_limit():
    f = {x["forma"]: x for x in _uop(faktura_netto=20_000, stawka_ryczaltu=8.5)["formy"]}
    assert round(f["ryczalt"]["zwrot_podatku_za_pelny_limit_IKZE"]) == 1535   # 18 059,40 × 8,5%
    assert round(f["liniowy"]["zwrot_podatku_za_pelny_limit_IKZE"]) == 3431   # 18 059,40 × 19%


def test_uop_faktura_i_pensja_to_ten_sam_rachunek():
    a = _uop(pensja_brutto=10_000)
    b = _uop(faktura_netto=a["koszt_pracodawcy_i_faktura_mies"])
    assert b["pensja_brutto_mies"] == pytest.approx(10_000)
    assert b["formy"][2]["na_reke_rok"] == pytest.approx(a["formy"][2]["na_reke_rok"])


def test_uop_mniejszy_zus_daje_wiecej_na_reke():
    n = [_uop(faktura_netto=10_000, zus=z)["formy"][1]["na_reke_rok"] for z in ("start", "maly", "duzy")]
    assert n[0] > n[1] > n[2]


@pytest.mark.parametrize("a,k", [({}, "jedno z dwojga"), ({"pensja_brutto": 8000, "faktura_netto": 9000}, "jedno z dwojga"),
                                 ({"pensja_brutto": 8000, "stawka_ryczaltu": 13}, "stawka_ryczaltu"),
                                 ({"pensja_brutto": 8000, "zus": "sredni"}, "zus"), ({"pensja_brutto": 0}, "≥"),
                                 ({"pensja_brutto": 8000, "urlop_i_choroba_bez_faktury": "tak"}, "true albo false")])
def test_uop_bledy(a, k):
    with pytest.raises(ValueError, match=k):
        N.kalkulator_uop_vs_jdg_2027(a)


# ================================================================ 21. luka_emerytalna_zus
@pytest.mark.parametrize("c", WZ["emerytura"], ids=lambda c: f"{c['wiek']}-{c['do']}-{c['forma']}-{c['brutto']}")
def test_emerytura_1do1_z_wzorcem(c):
    p = luka_zus.policz(c["wiek"], c["do"], c["forma"], c["brutto"] or 9000, c["kapital"], c["cel"], c["w"], c["r"])
    m = p["moja"]
    for a, b in ((m["konto_na_emeryturze"], "konto"), (m["brutto_z_konta"], "zKonta"), (m["brutto"], "emBrutto"),
                 (m["netto"], "emNetto"), (p["luka_mies"], "luka"), (p["kapital_na_luke"], "potrzeba")):
        assert blisko(a, c[b], 1e-3), b
    for a, b in zip((p["wplata_od_dzis"], p["wplata_za_5_lat"], p["wplata_za_10_lat"]), c["wplaty"]):
        assert (a is None) == (b is None) and (a is None or blisko(a, b, 1e-3))


def test_emerytura_netto_i_skladka():
    assert luka_zus.netto_emerytury(2500) == pytest.approx(2275)       # bez PIT do 30 000 zł rocznie, zdrowotna 9%
    assert round(luka_zus.SKLADKA_DUZY_ZUS, 2) == 1175.06
    assert luka_zus.skladka_etat(100_000) == pytest.approx(300_990 / 12 * 0.1952)   # powyżej 30-krotności


@pytest.mark.parametrize("netto", [3000, 5783.53, 9000, 20_000])
def test_brutto_z_netto_odwraca_rok_etatu(netto):
    assert uop_jdg.rok_etatu(luka_zus.brutto_z_netto(netto))["netto"] / 12 == pytest.approx(netto)


def _luka(**a):
    return N.luka_emerytalna_zus({"wiek": 35, "zarobki_mies": 8000, "cel_netto_mies": 6000, **a})["wynik"]


def test_luka_przyklad_8000_brutto():
    w = _luka()
    assert round(w["emerytura_z_ZUS"]["netto"], 2) == 4351.89 and round(w["luka_mies"], 2) == 1648.11
    assert round(w["wplata_mies"]["od_dzis"], 2) == 651.22
    assert w["wplata_mies"]["od_dzis"] < w["wplata_mies"]["start_za_5_lat"] < w["wplata_mies"]["start_za_10_lat"]


def test_luka_zero_gdy_cel_nizszy_od_emerytury():
    w = _luka(cel_netto_mies=1500)
    assert w["luka_mies"] == 0 and w["wplata_mies"]["od_dzis"] == 0


def test_luka_podany_kapital_i_najnizsza():
    w = _luka(wiek=64, zarobki_mies=5000, kapital_w_zus=0)
    z = w["emerytura_z_ZUS"]
    assert z["podniesiona_do_najnizszej"] and z["brutto"] == oki.NAJNIZSZA_EMERYTURA
    assert w["wplata_mies"]["start_za_5_lat"] is None


def test_luka_zerowe_stopy_policzone_recznie():
    w = _luka(wiek=64, kapital_w_zus=1_000_000, waloryzacja_realna=0)["emerytura_z_ZUS"]
    assert w["konto_na_emeryturze"] == pytest.approx(1_000_000 + 12 * 8000 * 0.1952)
    assert w["brutto"] == pytest.approx((1_000_000 + 12 * 8000 * 0.1952) / 222.7)


@pytest.mark.parametrize("a,k", [({"wiek": 62, "wiek_emerytalny": 60}, "niższy"), ({"wiek": 17}, "≥"), ({"wiek": 35.5}, "całkowitą"),
                                 ({"wiek_emerytalny": 67}, "60"), ({"forma": "b2b"}, "forma"), ({"cel_netto_mies": None}, "brak")])
def test_luka_bledy(a, k):
    with pytest.raises(ValueError, match=k):
        _luka(**a)


# ================================================================ 22. porownaj_etf_pl
# ISIN i opłata przepisane ręcznie z dokumentów KID wydawców (odczyt 22.12.2026)
Z_KID = {"WEBN": ("IE0003XJA0J9", .0007), "VWCE": ("IE00BK5BQT80", .0014), "EUNL": ("IE00B4L5Y983", .0020),
              "SSAC": ("IE00B6R52259", .0020), "SPYI": ("IE00B3YLTY66", .0017), "SXR8": ("IE00B5BMR087", .0007),
              "VUAA": ("IE00BFMXXD54", .0007), "SPYL": ("IE000XZSV718", .0003), "ETFBW20TR": ("PLBTETF00015", .0046),
              "ETFBM40TR": ("PLBETF400025", .0081), "ETFBS80TR": ("PLBSWTR00014", .0103), "ETFBCASH": ("PLBETWT00010", .0037)}


def test_katalog_bez_problemow():
    assert etfy.problemy() == [] and len(etfy.ETFY) == 50
    assert sum(e["domicyl"] == "PL" for e in etfy.ETFY) == 9


@pytest.mark.parametrize("ticker", Z_KID)
def test_etf_zgodny_z_dokumentem_kid(ticker):
    e = etfy.znajdz(ticker)
    assert (e["isin"], e["ter"]) == Z_KID[ticker] and etfy.znajdz(e["isin"].lower()) is e


@pytest.mark.parametrize("isin,ok", [("IE00BK5BQT80", True), ("IE00BK5BQT81", False), ("US0378331005", True), ("IE00", False)])
def test_isin_cyfra_kontrolna(isin, ok):
    assert etfy.isin_ok(isin) is ok


def test_etf_wht_i_koszt_recznie():
    # S&P 500 z Irlandii: dywidenda netto 0,87%, WHT 15% → 0,87% × 0,15 / 0,85 = 0,154%; Luksemburg 30% nie dotyczy swapa
    e = etfy.znajdz("SPYL")
    assert etfy.koszt_roczny(e) == pytest.approx(0.0003 + 0.0087 * 0.15 / 0.85)
    assert etfy.szac_wht(etfy.znajdz("SPXS")) is None and etfy.szac_wht(etfy.znajdz("ETFBW20TR")) is None


def test_plik_kid_zrodla_i_pokrycie():
    f = etfy.KID["fundusze"]
    assert len(f) == 78 and {e["isin"] for e in etfy.ETFY} <= set(f)
    portale = ("justetf", "bankier", "stooq", "trackinsight", "extraetf")
    for isin, x in f.items():
        assert etfy.isin_ok(isin) and x["typ"] in etfy.KID["typy"] and x["dokument"].startswith("https://")
        assert not any(p in x["dokument"] for p in portale) and "2025-12-01" <= x["data_dokumentu"] <= "2026-12-22"
        assert 0 <= x["oplata"] < 0.026 and (x["typ"] == "kid" or x["uwaga"])
    assert sum(x["typ"] == "kid" for x in f.values()) == 73
    assert all(0 < d["stopa"] < 0.05 and d["dokument"].startswith("https://") for d in etfy.KID["stopy_dywidend"].values())


def test_etf_wycofany_ma_wyjasnienie():
    o = N.porownaj_etf_pl({"etfy": ["VWCE", "LCWD"]})
    assert o["wynik"]["nie_ma_w_katalogu"] == ["LCWD"] and "IE000BI8OT95" in o["zalozenia_i_uwagi"][0]


def _etf(**a):
    return N.porownaj_etf_pl(a)["wynik"]


def test_etf_koszt_w_zlotych():
    w = _etf(etfy=["ETFBCASH"], kwota=10_000, lata=10, stopa_zwrotu=0)["fundusze"][0]
    assert w["koszt_w_zl_po_latach"] == pytest.approx(10_000 * (1 - (1 - 0.0037) ** 10))


def test_etf_filtry():
    assert _etf()["znaleziono"] == 50
    assert {x["ticker"] for x in _etf(szukaj="s&p 500", polityka="Dist")["fundusze"]} >= {"VUSA", "IUSA"}
    assert all(x["status_oki_2027"] == "limit 100 tys. zł" and x["domicyl"] == "PL" for x in _etf(status_oki="zwolniony_100")["fundusze"])
    assert all(x["ter"] <= 0.001 for x in _etf(ter_max=0.1)["fundusze"]) and _etf(ter_max=0.1)["znaleziono"] > 3
    k = [x["koszt_roczny"] for x in _etf(rynek="swiat")["fundusze"]]
    assert k == sorted(k)


def test_etf_nieznany_powtorzony_i_pusty_wynik():
    w = _etf(etfy=["VWCE", "VWRA", "XYZ"])
    assert w["znaleziono"] == 1 and w["nie_ma_w_katalogu"] == ["XYZ"]
    p = _etf(szukaj="nie ma takiego")
    assert p["znaleziono"] == 0 and p["najtanszy"] is None


@pytest.mark.parametrize("a,k", [({"etfy": "VWCE"}, "lista"), ({"etfy": [1]}, "lista"), ({"etfy": ["A"] * 21}, "20"),
                                 ({"rynek": "mars"}, "rynek"), ({"szukaj": 5}, "tekst"), ({"lata": 0}, "≥"), ({"kwota": 0}, "≥")])
def test_etf_bledy(a, k):
    with pytest.raises(ValueError, match=k):
        _etf(**a)


# ================================================================ 23. optymalizuj_kolejnosc_kont
def _opt(**a):
    return N.optymalizuj_kolejnosc_kont({"kwota_miesieczna": 3000, "prog_pit": 12, **a})["wynik"]


def test_kolejnosc_emerytura_i_wczesniej():
    assert [k["konto"] for k in _opt()["kolejnosc_pierwszy_rok"]] == ["IKZE", "IKE", "OKI", "zwykłe konto"]
    assert [k["konto"] for k in _opt(cel="wczesniej")["kolejnosc_pierwszy_rok"]] == ["OKI", "zwykłe konto"]


def test_kolejnosc_podzial_pierwszego_roku():
    w = _opt(poduszka_cel=12_000, poduszka_teraz=2000)
    ile = {k["konto"]: k["ile_zl"] for k in w["kolejnosc_pierwszy_rok"]}
    assert ile["poduszka"] == 10_000 and ile["IKZE"] == 12_039.60 and ile["IKE"] == pytest.approx(36_000 - 10_000 - 12_039.60)
    assert sum(ile.values()) == pytest.approx(36_000)
    assert w["zwrot_PIT_za_pierwszy_rok"] == pytest.approx(0.12 * 12_039.60)


def test_mnozniki_jeden_rok_recznie():
    m = plan_kont.mnozniki(1, 0.10, 0.12, "etf_gpw", "emerytura", [0.0085])
    assert m["ike"] == pytest.approx(1.10) and m["ikze"] == pytest.approx(1.10 * 0.9 + 0.12)
    assert m["zwykle"] == pytest.approx(1.10 - 0.019) and m["oki"] == pytest.approx(1.10)


@pytest.mark.parametrize("a", [{}, {"prog_pit": 32}, {"kwota_miesieczna": 10_000, "lata": 30}, {"aktywa": "etf_zagraniczny"},
                               {"cel": "wczesniej", "kwota_miesieczna": 8000}, {"poduszka_cel": 50_000}, {"lata": 1}])
def test_plan_nigdy_gorszy_i_oszczednosc_to_suma_podatkow(a):
    """Bez reinwestycji nie ma skrótu: porównujemy pełny rachunek z drugim, liczonym wpłata po wpłacie."""
    w = _opt(**a)
    assert w["oszczednosc_podatkowa_zl"] >= -1e-6
    s = w["szczegoly_planu"]
    k = s["konta_przed_podatkiem"]
    ostatni_zwrot = w["na_reke_wg_kolejnosci"] - (sum(k.values()) - s["belka"] - s["podatek_ikze_10"])
    assert -1e-6 <= ostatni_zwrot <= max(s["zwroty_pit"], 0) + 1e-6


def test_zwykle_konto_wplata_po_wplacie():
    w = _opt(lata=5, stopa_zwrotu=10)
    kapital = sum(36_000 * 1.1 ** (5 - i) for i in range(5))
    assert w["na_reke_wszystko_na_zwyklym_koncie"] == pytest.approx(kapital - 0.19 * (kapital - 180_000))


def test_ikze_ike_dwa_lata_recznie():
    # 3 000 zł/mies., 2 lata, 0% zysku: IKZE 12 039,60 zł rocznie, zwrot 12% wraca i jest wpłacany
    w = _opt(lata=2, stopa_zwrotu=0)
    ikze, zwrot = 2 * 12_039.60, 0.12 * 12_039.60
    assert w["na_reke_wg_kolejnosci"] == pytest.approx(72_000 + 2 * zwrot - 0.1 * ikze)


def test_zwrot_pit_ze_skali_na_przelomie_progu():
    pensja = 13_000
    e = uop_jdg.rok_etatu(pensja)
    d = e["brutto"] - e["spoleczne"] - 3000
    ponad = d - 120_000
    assert 0 < ponad < 12_039.60
    assert plan_kont.zwrot_pit(12_039.60, None, pensja) == pytest.approx(0.32 * ponad + 0.12 * (12_039.60 - ponad))


def test_ppk_w_planie():
    w = _opt(prog_pit=None, pensja_brutto=10_000)
    p = w["PPK"]
    assert p["ppk_daje_wiecej"] and p["koszt_wlasny_mies"] == pytest.approx(200 + 150 * 0.12) and p["doplata_pracodawcy_mies"] == 150
    assert w["kolejnosc_pierwszy_rok"][0]["konto"] == "PPK"
    assert _opt(forma="jdg", prog_pit=19)["PPK"] is None


@pytest.mark.parametrize("a,k", [({"prog_pit": None}, "prog_pit"), ({"prog_pit": None, "forma": "jdg", "pensja_brutto": 9000}, "prog_pit"),
                                 ({"kwota_miesieczna": 0}, "≥"), ({"cel": "x"}, "cel"), ({"aktywa": "krypto"}, "aktywa"), ({"lata": 51}, "≤")])
def test_optymalizuj_bledy(a, k):
    with pytest.raises(ValueError, match=k):
        _opt(**a)


# ================================================================ 24. zerwij_czy_trzymaj_obligacje
def _zerwij(**a):
    return N.zerwij_czy_trzymaj_obligacje({"seria": "EDO", "miesiace_od_zakupu": 5, "oprocentowanie_okresow": [6.8], **a})["wynik"]


def test_zerwanie_przyklad_mf_101_75():
    s = _zerwij(oprocentowanie_okresow=[4.16 * 12 / 5], oplata_zl=2)["zerwanie_dzis_na_1_obligacje"]
    assert round(s["narosle_odsetki"], 2) == 4.16 and round(s["podatek_belki"], 2) == 0.41 and round(s["na_reke"], 2) == 101.75


@pytest.mark.parametrize("seria", ["TOS", "EDO", "ROS", "ROD", "COI"])
def test_ochrona_kapitalu_w_pierwszym_miesiacu(seria):
    s = _zerwij(seria=seria, miesiace_od_zakupu=1, oprocentowanie_okresow=[6], oplata_zl=3)["zerwanie_dzis_na_1_obligacje"]
    assert s["oplata_pobrana"] == pytest.approx(0.5) and s["oplata_ograniczona_do_odsetek"]
    assert s["podatek_belki"] == 0 and s["na_reke"] == pytest.approx(100)


def test_zerwanie_ike_bez_belki_i_prog():
    z, i = _zerwij(miesiace_od_zakupu=11), _zerwij(miesiace_od_zakupu=11, konto="ike")
    assert i["zerwanie_dzis_razem"]["podatek_belki"] == 0 < z["zerwanie_dzis_razem"]["podatek_belki"]
    p = i["prog_oplacalnosci"]
    assert p["lokata_brutto_rocznie"] == p["na_reke_rocznie"]
    assert z["prog_oplacalnosci"]["lokata_brutto_rocznie"] == pytest.approx(z["prog_oplacalnosci"]["na_reke_rocznie"] / 0.81)


def test_prog_lokaty_naprawde_daje_remis():
    a = dict(miesiace_od_zakupu=24, oprocentowanie_okresow=[6.8, 6, 5], marza=1.5, horyzont_miesiace=60)
    prog = _zerwij(**a)["prog_oplacalnosci"]["lokata_brutto_rocznie"] * 100
    assert _zerwij(**a, lokata=prog)["lokata"]["roznica_wobec_trzymania"] == pytest.approx(0, abs=0.01)


def test_zerwanie_zgodne_z_policz_zamiane():
    a = {"stara_kod": "EDO", "sztuk": 100, "miesiace_od_zakupu": 30, "oprocentowanie_okresow": [7.25, 6.25, 5.0],
         "marza_starej": 1.25, "oplata_wykupu_starej_zl": 2}
    z = N.policz_zamiane_obligacji(a)["wynik"]
    w = _zerwij(miesiace_od_zakupu=30, oprocentowanie_okresow=[7.25, 6.25, 5.0], marza=1.25, oplata_zl=2)
    edo = next(x for x in w["ranking_nowych_serii"] if x["seria"] == "EDO")
    assert w["trzymaj_do_horyzontu_na_reke"] == pytest.approx(z["trzymaj_stara"])
    assert edo["na_reke"] == pytest.approx(z["zamien_na_nowa"])
    assert ("wcześniejszy wykup" in w["werdykt"]) == (w["przewaga_zerwania_zl"] > 0.005)


@pytest.mark.parametrize("od,do,mies", [("2026-01-31", "2026-02-28", 1), ("2026-01-31", "2026-02-27", 0), ("2024-02-29", "2025-02-28", 12),
                                        ("2026-06-15", "2026-12-14", 5), ("2026-06-15", "2026-12-15", 6), ("2026-06-15", "2026-06-15", 0)])
def test_pelne_miesiace_z_dat(od, do, mies):
    w = _zerwij(miesiace_od_zakupu=None, data_zakupu=od, data_wyceny=do, oprocentowanie_okresow=[6, 5])
    assert w["miesiace_od_zakupu"] == mies


def test_ros_rod_tylko_z_800_plus():
    a = dict(miesiace_od_zakupu=6, marza=0)
    assert _zerwij(**a)["najlepsza_nowa_seria"]["seria"] not in ("ROS", "ROD")
    assert _zerwij(**a, ma_800_plus=True)["ranking_nowych_serii"][0]["dostepna"]


@pytest.mark.parametrize("a,k", [
    ({"seria": "XYZ"}, "seria"), ({"miesiace_od_zakupu": 120}, "wykupiona w terminie"), ({"miesiace_od_zakupu": 13}, "każdego rozpoczętego"),
    ({"data_zakupu": "2026-01-01"}, "nie oba"), ({"miesiace_od_zakupu": None, "data_zakupu": "1.02.2026"}, "RRRR-MM-DD"),
    ({"miesiace_od_zakupu": None, "data_zakupu": "2026-02-01"}, "data_wyceny"),
    ({"miesiace_od_zakupu": None, "data_zakupu": "2026-02-01", "data_wyceny": "2026-01-01"}, "przed"),
    ({"konto": "oki"}, "konto"), ({"horyzont_miesiace": 116}, "≤"), ({"miesiace_od_zakupu": None}, "brak")])
def test_zerwij_bledy(a, k):
    with pytest.raises(ValueError, match=k):
        _zerwij(**a)


# ================================================================ 25. wynajem_vs_etf
@pytest.mark.parametrize("cena,netto", [(3000, 100), (10_000, 310), (30_000, 710), (60_000, 1010), (500_000, 2770), (1_000_000, 4770),
                                        (2_000_000, 6770), (10_000_000, 10_000)])
def test_taksa_notarialna_par_3(cena, netto):
    assert najem.taksa_notarialna(cena) == pytest.approx(netto * 1.23)


@pytest.mark.parametrize("przychod,podatek", [(0, 0), (30_000, 2550), (100_000, 8500), (140_000, 13_500)])
def test_ryczalt_najmu(przychod, podatek):
    assert najem.ryczalt_najmu(przychod) == pytest.approx(podatek)


def _wyn(**a):
    return N.wynajem_vs_etf({"cena_mieszkania": 500_000, "czynsz_mies": 2500, **a})["wynik"]


@pytest.mark.parametrize("cena,czynsz,zakup,dochod", [(512_670, 2340, 39_356, 18_425), (216_870, 1440, 17_195, 12_325)])
def test_warszawa_i_radom_pierwszy_rok(cena, czynsz, zakup, dochod):
    w = _wyn(cena_mieszkania=cena, czynsz_mies=czynsz, koszty_wlasciciela=1, lata=[1])
    assert round(w["koszty_zakupu"]["razem"]) == zakup and round(w["pierwszy_rok"]["dochod_netto"]) == dochod


ZERA = dict(wklad_wlasny=100, remont_na_start=0, remont_co_5_lat=0, koszty_wlasciciela=0, pustostan_mies_w_roku=0, wzrost_cen=0,
            wzrost_czynszu=0, stopa_etf=0, koszty_sprzedazy=0, rynek="pierwotny")


def test_najem_za_gotowke_bez_wzrostow_w_glowie():
    w = _wyn(**ZERA, lata=[10])["horyzonty"]["10 lat"]
    notariusz = 2770 * 1.23
    assert w["ETF"] == pytest.approx(500_000 + notariusz)                       # inwestor ma tyle, ile wpłacił
    assert w["najem_nadwyzki_w_ETF"] == pytest.approx(500_000 + 10 * 30_000 * 0.915)
    assert w["wartosc_mieszkania"] == 500_000 and w["saldo_kredytu"] == 0


def test_podatek_od_sprzedazy_tylko_do_5_lat():
    w = _wyn(**{**ZERA, "wzrost_cen": 10}, lata=[1, 5, 6])["horyzonty"]
    zak = 2770 * 1.23
    assert w["1 lat"]["podatek_od_sprzedazy"] == pytest.approx(0.19 * (550_000 - 500_000 - zak))
    assert w["5 lat"]["podatek_od_sprzedazy"] > 0 == w["6 lat"]["podatek_od_sprzedazy"]


@pytest.mark.parametrize("a,lata", [({}, 10), ({}, 30), ({"wklad_wlasny": 50, "czynsz_mies": 3500}, 20), ({"czynsz_mies": 1200}, 20),
                                    ({"cena_mieszkania": 2_000_000, "czynsz_mies": 9500, "wzrost_cen": -1}, 10)])
def test_najem_kontra_etf_drugi_rachunek(a, lata):
    """Niezależnie: najpierw cały strumień dopłat i nadwyżek, potem wartość przyszła każdej wpłaty ze wzoru."""
    d = dict(cena_mieszkania=500_000, czynsz_mies=2500, wklad_wlasny=20, wzrost_cen=4) | a
    cena, i, n = d["cena_mieszkania"], 0.065 / 12, 300
    dlug = cena * (1 - d["wklad_wlasny"] / 100)
    rata = dlug * i / (1 - (1 + i) ** -n)
    start = cena * (d["wklad_wlasny"] / 100 + 0.02 + 0.05) + najem.taksa_notarialna(cena)
    dopl, nadw = [(0, start)], []
    for m in range(12 * lata):
        wart = cena * (1 + d["wzrost_cen"] / 100) ** (m / 12)
        roczny = 11 * d["czynsz_mies"] * 1.04 ** (m // 12)
        pod = 0.085 * min(roczny, 100_000) + 0.125 * max(roczny - 100_000, 0)
        cf = (roczny - pod) / 12 - wart * 0.005 / 12 - (rata if m < n else 0) - (0.025 * wart if m and m % 60 == 0 else 0)
        (dopl if cf < 0 else nadw).append((m, abs(cf)))

    def netto(w):
        k = sum(x * 1.07 ** ((12 * lata - m) / 12) for m, x in w)
        return k - 0.19 * (k - sum(x for _, x in w))
    m = 12 * lata
    saldo = dlug * (1 + i) ** m - rata * ((1 + i) ** m - 1) / i if m < n else 0
    dom = 0.98 * cena * (1 + d["wzrost_cen"] / 100) ** lata - saldo
    h = _wyn(**a, lata=[lata])["horyzonty"][f"{lata} lat"]
    assert h["ETF"] == pytest.approx(netto(dopl), rel=1e-9)
    assert h["najem_nadwyzki_w_ETF"] == pytest.approx(dom + netto(nadw), rel=1e-9)


def test_czynsz_rownowagi_daje_remis():
    w = _wyn(lata=[20])
    cz = w["czynsz_rownowagi_z_ETF"]["czynsz_mies"]
    assert abs(_wyn(czynsz_mies=cz, lata=[20])["horyzonty"]["20 lat"]["roznica_najem_minus_ETF"]) < 20
    assert (2500 > cz) == (w["horyzonty"]["20 lat"]["roznica_najem_minus_ETF"] > 0)


def test_ike_i_edo():
    z, i = _wyn(lata=[10]), _wyn(lata=[10], konto_etf="ike")
    assert i["horyzonty"]["10 lat"]["ETF"] > z["horyzonty"]["10 lat"]["ETF"]
    # EDO za gotówkę, bez dopłat: 10 lat i wykup z Belką jak w porównaniu obligacji
    e = _wyn(**ZERA, lata=[10])["horyzonty"]["10 lat"]["obligacje_EDO"]
    o = obligacje.obligacja("EDO")
    v = (1 + o["pierwsza"]) * (1.03 + o["marza"]) ** 9
    assert e == pytest.approx((500_000 + 2770 * 1.23) * (v - 0.19 * (v - 1)))


@pytest.mark.parametrize("a,k", [({"cena_mieszkania": 0}, "≥"), ({"lata": [0]}, "≥"), ({"lata": [41]}, "≤"), ({"lata": 10}, "lista"),
                                 ({"rynek": "czarny"}, "rynek"), ({"wklad_wlasny": 5}, "≥"), ({"pustostan_mies_w_roku": 13}, "≤"),
                                 ({"konto_etf": "oki"}, "konto_etf"), ({"lata": list(range(1, 12))}, "10 horyzontów")])
def test_wynajem_bledy(a, k):
    with pytest.raises(ValueError, match=k):
        _wyn(**a)


# ================================================================ wspólne
@pytest.mark.parametrize("nazwa", list(N.FUNKCJE)[19:])
def test_nowe_narzedzia_klauzula_i_kropki_zamiast_pauz(nazwa):
    assert N.KLAUZULA.startswith("Obliczenia edukacyjne, nie stanowią porady inwestycyjnej ani podatkowej")
    opis = json.dumps(next(t for t in N.NARZEDZIA if t["name"] == nazwa), ensure_ascii=False)
    assert "\u2014" not in opis


def test_zadne_narzedzie_nie_uzywa_pauzy():
    from test_v2 import PRZYKLADY
    for t in N.NARZEDZIA:
        assert "\u2014" not in json.dumps(t, ensure_ascii=False), t["name"]
        assert "\u2014" not in json.dumps(N.FUNKCJE[t["name"]](PRZYKLADY[t["name"]][0]), ensure_ascii=False), t["name"]


def test_oplata_nie_zmienia_oferty_w_pamieci():
    przed = json.dumps(obligacje.OBLIGACJE)
    _zerwij(oplata_zl=0.5, marza=9)
    assert json.dumps(obligacje.OBLIGACJE) == przed and zamiana.BELKA == oki.BELKA


def test_najnizsza_zdrowotna_za_rok_kalendarzowy_2027():
    # styczeń 9% × 4 806 = 432,54 zł, od lutego 11 × 9% × 4 950 = 11 × 445,50 = 4 900,50 zł; razem 5 333,04 zł
    for forma in ("skala", "liniowy"):
        assert uop_jdg.rok_jdg(forma, 30_000, 20_000, "duzy")["zdrowotna"] == pytest.approx(432.54 + 4_900.50, abs=0.005)
