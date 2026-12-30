"""Testy 7 pierwszych narzędzi (v0.1). Wzorce liczb: tests/wzorce/*.json, wygenerowane 18.12.2026 z oryginałów
(oki_2027.py i nadplata_kredytu.py po poprawkach z 18.12.2026; obligacje.ts i rebalancing.ts z kalkulatorów)."""
import json
import math
from pathlib import Path

import pytest

from finanse_pl_mcp import aktywa, kredyt, narzedzia as N, obligacje, oki, rebalancing

W = Path(__file__).parent / "wzorce"
WZ_PY = json.loads((W / "wzorzec_oki_2027_py.json").read_text(encoding="utf-8"))
WZ_TS = json.loads((W / "wzorzec_kalkulatory_ts.json").read_text(encoding="utf-8"))


def blisko(a, b, tol=1e-6):
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=tol)


# ================================================================ 1. policz_oki_2027
def test_stawka_2028_071_zaokraglona_w_dol():
    assert oki.stawka(2028) == 0.0071
    assert oki.stawka(2028, 0.0525) == 0.0099
    assert oki.stawka(2029, 0.0) == 0.001


def test_785_zl_etf_zagraniczny_minus_15_proc():
    # GIGA_RAPORT / OKI_VS_IKE_IKZE_LICZBY: 100 000 zł ETF zagraniczny, −15% w roku → 785 zł
    s = oki.koszt_roku_straty(100_000, -0.15, grupa="niekwal")
    assert blisko(s["podatek_oki"], WZ_PY["strata_niekwal_15"]["podatek_oki"])
    w = N.policz_oki_2027({"srednia_bez_zwolnienia": s["srednia"]})["wynik"]
    assert w["podstawa_zl"] == 92_297
    assert w["podatek_2027"]["do_zaplaty_zl"] == 785
    assert w["podatek_2028_plus"]["stawka"] == 0.0071
    assert w["podatek_2028_plus"]["do_zaplaty_zl"] == 655  # 92 297 × 0,71% = 655,31


def test_limity_nie_sumuja_sie_i_kolejnosc_art26():
    w = N.policz_oki_2027({"srednia_oki25": 25_000, "srednia_oki100": 100_000})["wynik"]
    assert w["zwolnione"]["razem"] == 100_000
    assert w["podstawa_zl"] == 25_000 and w["podatek_2027"]["do_zaplaty_zl"] == 213  # 212,50 → 213
    w = N.policz_oki_2027({"srednia_oki100": 82_000, "srednia_oki25": 30_000})["wynik"]  # przykład SII: 102 zł
    assert w["podstawa_zl"] == 12_000 and w["podatek_2027"]["do_zaplaty_zl"] == 102
    w = N.policz_oki_2027({"srednia_oki100": 170_000})["wynik"]  # przykład Deloitte: 595 zł
    assert w["podatek_2027"]["do_zaplaty_zl"] == 595


def test_srednia_min_wplaty_wyplaty_art23_ust4():
    # wpłata 200 000 zł 2.07.2027, bez wypłat: 183 dni × 200 000 / 365 = 100 274 zł średniej, podatek ok. 2 zł
    dni = 365 - 183 + 1
    wyceny = {"inw": {"wyceny": [0.0] * 182 + [200_000.0] * dni, "wplaty": [0.0] * 182 + [200_000.0]}}
    w = N.policz_oki_2027({"wyceny_dzienne": wyceny})["wynik"]
    assert round(w["srednie"]["limit 100 tys. zł"]) == 100_274
    assert w["podatek_2027"]["do_zaplaty_zl"] == 2
    assert blisko(w["srednie"]["limit 100 tys. zł"], WZ_PY["polowa"]["srednia_365"])
    # wpłata i wypłata tego samego dnia: dolicza się min(wpłaty, wypłaty)
    assert oki.srednia_wartosc([0.0] * 365, [10_000.0], [4_000.0]) == 4_000.0 / 365


def test_dzielnik_366():
    w = N.policz_oki_2027({"wyceny_dzienne": {"oszcz": {"wyceny": [366.0] * 366}}, "dni_roku": 366})["wynik"]
    assert blisko(w["srednie"]["limit 25 tys. zł"], 366.0)
    with pytest.raises(ValueError):
        N.policz_oki_2027({"srednia_oki25": 1, "dni_roku": 360})


def test_progi_oplacalnosci_1_do_1():
    p = N.policz_oki_2027({"srednia_oki100": 150_000})["wynik"]["prog_oplacalnosci_nadwyzki_vs_belka_19"]
    assert blisko(p["lokata_obligacje_odsetki_co_rok"]["2027 (0,85%)"], WZ_PY["prog_lok_085"])
    assert blisko(p["lokata_obligacje_odsetki_co_rok"]["2028+"], WZ_PY["prog_lok_071"])
    assert blisko(p["etf_akumulujacy_10_lat"]["0,85%"], WZ_PY["prog_akum10_085"])
    assert blisko(p["etf_akumulujacy_20_lat"]["2028+"], WZ_PY["prog_akum20_071"])


def test_policz_oki_brak_danych():
    with pytest.raises(ValueError):
        N.policz_oki_2027({})


# ================================================================ 2. sprawdz_aktywo_w_oki
@pytest.mark.parametrize("nazwa,koszyk", [
    ("VWCE", "bez zwolnienia"),
    ("BETA ETF WIG20TR", "limit 100 tys. zł"),
    ("BETA ETF S&P 500 PLN-Hedged", "bez zwolnienia"),
    ("beta etf s&p 500", "bez zwolnienia"),
    ("BETA ETF Nasdaq-100 3x Leveraged", "bez zwolnienia"),
    ("BETA ETF Bitcoin", "bez zwolnienia"),
    ("BETA ETF WIG20TRlev", "limit 100 tys. zł"),
    ("BETA ETF TBSP", "limit 100 tys. zł"),
    ("EDO", "limit 25 tys. zł"),
    ("obligacje COI", "limit 25 tys. zł"),
    ("złoto ETC", "bez zwolnienia"),
    ("gotówka u brokera", "limit 100 tys. zł"),
    ("gotówka przy obligacjach", "limit 25 tys. zł"),
    ("lokata", "limit 25 tys. zł"),
    ("lokata strukturyzowana", "bez zwolnienia"),
    ("gotówka w euro", "bez zwolnienia"),
    ("opcje", "niedozwolone"),
    ("CFD", "niedozwolone"),
    ("bitcoin", "niedozwolone"),
    ("złoto fizyczne", "niedozwolone"),
    ("akcje PKN Orlen", "limit 100 tys. zł"),
    ("Apple", "bez zwolnienia"),
    ("IWDA", "bez zwolnienia"),
])
def test_koszyki(nazwa, koszyk):
    w = N.sprawdz_aktywo_w_oki({"aktywo": nazwa})["wynik"]
    assert w["rozpoznano"] and w["koszyk"] == koszyk, (nazwa, w)
    assert "art." in w["artykul"]


def test_gotowka_maklerska_lit_h_i_beta_sp500_bez_klauzuli():
    g = aktywa.sprawdz("gotówka u brokera")
    assert "pkt 2 lit. h" in g["artykul"]
    b = aktywa.sprawdz("BETA ETF S&P 500 PLN-Hedged")
    assert b["klauzula_70"].startswith("NIE") and "AgioFunds" in b["zrodlo"]
    w = aktywa.sprawdz("BETA ETF WIG20TR")
    assert w["klauzula_70"].startswith("TAK")


def test_nierozpoznane_zwraca_zasady():
    w = aktywa.sprawdz("udziały w spółdzielni mieszkaniowej")
    assert not w["rozpoznano"] and len(w["jak_ustalic"]) == 4
    with pytest.raises(ValueError):
        N.sprawdz_aktywo_w_oki({"aktywo": ""})


# ================================================================ 3. kolejnosc_kont_2027
@pytest.mark.parametrize("kap", [50_000, 250_000])
@pytest.mark.parametrize("pit", [12, 32])
@pytest.mark.parametrize("wariant,klucz", [("0,85%", "085"), ("0,71%", "071")])
def test_kolejnosc_kont_1_do_1(kap, pit, wariant, klucz):
    w = N.kolejnosc_kont_2027({"kwota": kap, "prog_pit": pit, "stawka_od_2028": wariant})["wynik"]
    for n in (10, 20):
        wz = WZ_PY[f"str|{kap}|{pit / 100}|{n}|{klucz}"]
        h = w["horyzonty"][f"{n} lat"]
        assert blisko(h["wszystko_na_OKI"], wz["wszystko na OKI"])
        assert blisko(h["IKZE_IKE_OKI_zwykle"], wz["IKZE → IKE → OKI → zwykłe"])
        for nazwa, v in wz.items():
            assert blisko(h["wszystkie_strategie"][nazwa], v)


def test_kolejnosc_limity_2027():
    assert oki.LIMIT_IKZE_2027 == 12_039.60 and oki.LIMIT_IKE_2027 == 30_099.0
    with pytest.raises(ValueError):
        N.kolejnosc_kont_2027({"kwota": 1000, "prog_pit": 18})


# ================================================================ 4. porownaj_obligacje_skarbowe
def test_osiem_obligacji_z_oferty_grudzien_2026():
    assert obligacje.KODY == ("OTS", "ROR", "DOR", "TOS", "COI", "EDO", "ROS", "ROD")
    assert obligacje.OFERTA["miesiac"] == "2027-01"
    o = {x["kod"]: x for x in obligacje.OBLIGACJE}
    assert o["EDO"]["pierwsza"] == 0.0535 and o["EDO"]["marza"] == 0.02 and o["EDO"]["oplata"] == 3
    assert o["COI"]["pierwsza"] == 0.0475 and o["COI"]["oplata"] == 2
    assert o["TOS"]["pierwsza"] == 0.044 and o["TOS"]["oplata"] == 1


@pytest.mark.parametrize("klucz", list(k for k in WZ_TS if "|" in k))
def test_obligacje_1_do_1_z_kalkulatorem(klucz):
    kw, m, inf, konto = klucz.split("|")
    lok = {"50000|18": 0.04, "40000|30": 0.035, "200000|60": 0.045}.get(f"{kw}|{m}")
    wynik = obligacje.ranking(float(kw), int(m), float(inf), konto, lok)
    oczek = WZ_TS[klucz]
    # wzorzec sprzed poprawek z listów emisyjnych: bez zaokrąglania sztuki do grosza, z ROR i DOR po stopie 1. miesiąca i OTS po 0,50 zł
    wynik = {x["kod"]: x for x in wynik}
    for kod, koniec, podatek, oplaty, przed in oczek:
        x = wynik[kod]
        assert x["przedterminowo"] == przed
        if kod in ("ROR", "DOR", "OTS"):
            assert x["koniec"] < koniec, kod
            continue
        grosze = 0 if kod == "LOKATA" else 0.005 * (float(kw) / 100 + 100) * (int(m) // 12 + 2)
        assert blisko(x["koniec"], koniec, 1e-6 + grosze), kod
        assert blisko(x["podatek"], podatek, 1e-6 + grosze), kod
        assert blisko(x["oplaty_wykupu"], oplaty, 1e-6 + grosze), kod


def test_progi_wykupu_edo_tos_coi_rok_1():
    # 10 000 zł, wyjście po 12 mies.: EDO i TOS przed terminem (opłata 3 zł / 1 zł za sztukę), COI po 1. roku
    t = {x["kod"]: x for x in N.porownaj_obligacje_skarbowe({"kwota": 10_000, "horyzont_lata": 1, "inflacja": 3})
         ["wynik"]["ranking_zwykle_konto"]}
    assert t["EDO"]["przedterminowy_wykup"] and t["EDO"]["oplaty_wykupu"] == 300
    assert t["TOS"]["oplaty_wykupu"] == 100
    assert t["COI"]["oplaty_wykupu"] == 200
    assert t["ROR"]["zwykle_konto_po_Belce"] == pytest.approx(10_302.94)
    assert t["EDO"]["zwykle_konto_po_Belce"] == pytest.approx(10_190.35)
    # limit 25 tys. zł i IKE: bez Belki (10 000 zł < 25 000 zł zwolnienia)
    assert t["EDO"]["OKI_25"] == pytest.approx(10_235) and t["EDO"]["IKE"] == pytest.approx(10_235)


def test_edo_10_lat_oki_nadwyzka_ponad_25_tys():
    t = {x["kod"]: x for x in N.porownaj_obligacje_skarbowe({"kwota": 100_000, "horyzont_lata": 10,
                                                             "inflacja": 2.5})["wynik"]["ranking_zwykle_konto"]}
    assert t["EDO"]["podatek_OKI"] > 0
    assert t["EDO"]["IKE"] > t["EDO"]["OKI_25"] > t["EDO"]["zwykle_konto_po_Belce"]


# ================================================================ 5. nadplata_kredytu_vs_etf
def test_nadplata_1_do_1():
    w = N.nadplata_kredytu_vs_etf({"saldo_kredytu": 400_000, "oprocentowanie": 6.5, "lata_do_konca": 25,
                                   "nadwyzka_miesieczna": 1000, "stopa_etf": 8})["wynik"]
    assert blisko(w["skrocenie_okresu"]["odsetki"], WZ_PY["nadpl_okres"])
    assert blisko(w["nizsza_rata"]["odsetki"], WZ_PY["nadpl_rata"])
    assert blisko(w["majatek_po_okresie_kredytu"]["nadplata_potem_ETF"], WZ_PY["nadpl"]["nadplata"])
    assert blisko(w["majatek_po_okresie_kredytu"]["rata_i_ETF"], WZ_PY["nadpl"]["etf"])
    assert blisko(w["prog_zwrotu_ETF"]["numerycznie_dla_Twojego_wariantu_podatku"], WZ_PY["prog_num"], 1e-9)


def test_prog_r_przez_081():
    w = N.nadplata_kredytu_vs_etf({"saldo_kredytu": 300_000, "oprocentowanie": 7, "lata_do_konca": 20,
                                   "nadwyzka_miesieczna": 500})["wynik"]
    assert blisko(w["prog_zwrotu_ETF"]["wzor_oprocentowanie_przez_0_81"], 0.07 / 0.81)
    # przy stopie ETF = r/0,81 i Belce na bieżąco obie strategie równe co do grosza
    p = kredyt.prog_belka_wzor(0.07)
    r = kredyt.nadplata_czy_etf(300_000, 0.07, 240, 500, p, "co_miesiac")
    assert abs(r["nadplata"] - r["etf"]) < 0.01
    assert w["skrocenie_okresu"]["krocej_o_miesiecy"] > 0
    assert w["nizsza_rata"]["rata_po_roku"] < w["rata_obecna"]


# ================================================================ 6. policz_rebalancing_bez_belki
@pytest.mark.parametrize("klucz,sklad,doplata", [
    ("reb1", [("a", 60, 50_000), ("b", 30, 30_000), ("c", 10, 5_000)], 3333),
    ("reb2", [("a", 80, 1000), ("b", 20, 0)], 1001),
    ("reb3", [("a", 1, 0), ("b", 1, 0), ("c", 1, 0)], 100),
])
def test_rebalancing_1_do_1(klucz, sklad, doplata):
    w = rebalancing.rebalancing([{"nazwa": n, "waga": g, "wartosc": v} for n, g, v in sklad], doplata)
    oczek = WZ_TS[klucz]
    assert w["wplaty"] == oczek["wplaty"]
    assert w["pelny_rebalancing_ze_sprzedaza"] == oczek["pelny"]
    assert w["brakuje_do_pelnego_wyrownania"] == oczek["brakuje"]
    assert blisko(w["max_odchylenie_po"], oczek["maxPo"])


def test_rebalancing_co_do_zlotowki_bez_sprzedazy():
    w = N.policz_rebalancing_bez_belki({"portfel": [
        {"nazwa": "VWCE", "wartosc": 70_000, "waga_docelowa": 60},
        {"nazwa": "EDO", "wartosc": 20_000, "waga_docelowa": 30},
        {"nazwa": "złoto ETC", "wartosc": 10_000, "waga_docelowa": 10}], "doplata": 2_500})["wynik"]
    wplaty = {x["nazwa"]: x["wplac_zl"] for x in w["plan"]}
    assert sum(wplaty.values()) == 2_500 and all(v >= 0 for v in wplaty.values())
    assert wplaty == {"VWCE": 0, "EDO": 2_500, "złoto ETC": 0}   # najbardziej niedoważone obligacje
    assert w["max_odchylenie_pp_po"] < w["max_odchylenie_pp_przed"]


# ================================================================ 7. wyciagnij_koszty_z_kid
KID_PL = """Jakie są koszty?
Koszty wejścia 4,00% kwoty, którą płacisz przy przystąpieniu do tej inwestycji. Do 400 PLN
Koszty wyjścia Nie pobieramy opłaty za wyjście z tego produktu. 0 PLN
Koszty bieżące pobierane każdego roku
Opłaty za zarządzanie i inne koszty administracyjne lub operacyjne 1,95% wartości Twojej inwestycji rocznie. 195 PLN
Koszty transakcji 0,12% wartości Twojej inwestycji rocznie. 12 PLN
Opłaty za wyniki 0,00% Za ten produkt nie pobiera się opłaty za wyniki. 0 PLN"""


def test_kid_wyciaga_koszty_i_liczy_10_20_lat():
    w = N.wyciagnij_koszty_z_kid({"tekst": KID_PL, "kwota": 10_000, "wplata_miesieczna": 500})["wynik"]
    v = w["wyciagniete"]
    assert v["koszty_wejscia"] == pytest.approx(0.04)
    assert v["koszty_biezace"] == pytest.approx(0.0195)
    assert v["koszty_transakcji"] == pytest.approx(0.0012)
    assert w["koszt_roczny_liczony"] == pytest.approx(0.0207)
    d10 = w["porownanie_z_ETF_0_07"]["10 lat"]["jednorazowo"]
    g = 1.08 ** (1 / 12)
    etf = 10_000 * (g * (1 - 0.0007) ** (1 / 12)) ** 120
    fun = 10_000 * 0.96 * (g * (1 - 0.0207) ** (1 / 12)) ** 120
    assert d10["zjada_zl"] == pytest.approx(etf - fun)
    assert w["porownanie_z_ETF_0_07"]["20 lat"]["co_miesiac"]["zjada_zl"] > 20_000


def test_kid_wzor_jak_w_kalkulatorze_etf_koszty():
    # portfelMies z src/math/etfKoszty.ts: wpłata na początku miesiąca, wzrost, potem opłata
    from finanse_pl_mcp import kid
    v = kid.portfel_mies(100, 1, 0.12, 0.0)
    g = 1.12 ** (1 / 12)
    assert v == pytest.approx(sum(100 * g ** k for k in range(1, 13)))


def test_kid_angielski_ter_i_brak_danych():
    w = N.wyciagnij_koszty_z_kid({"tekst": "Ongoing charges 0.20%  Entry costs 0%"})["wynik"]
    assert w["wyciagniete"]["koszty_biezace"] == pytest.approx(0.002)
    b = N.wyciagnij_koszty_z_kid({"tekst": "brak liczb"})["wynik"]
    assert "blad" in b
    r = N.wyciagnij_koszty_z_kid({"tekst": "brak liczb", "oplata_roczna": 1.5})["wynik"]
    assert r["koszt_roczny_liczony"] == pytest.approx(0.015)


def test_kid_z_pdf(tmp_path):
    pypdf = pytest.importorskip("pypdf")
    from pypdf import PdfWriter
    from pypdf.generic import NameObject, DictionaryObject, DecodedStreamObject
    w = PdfWriter()
    strona = w.add_blank_page(612, 792)
    font = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
                             NameObject("/BaseFont"): NameObject("/Helvetica")})
    strona[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): DictionaryObject(
        {NameObject("/F1"): w._add_object(font)})})
    s = DecodedStreamObject()
    s.set_data(b"BT /F1 10 Tf 50 700 Td (Ongoing charges 1.80%) Tj 0 -14 Td (Entry costs 3.00%) Tj ET")
    strona[NameObject("/Contents")] = w._add_object(s)
    p = tmp_path / "kid.pdf"
    with open(p, "wb") as f:
        w.write(f)
    wynik = N.wyciagnij_koszty_z_kid({"sciezka_pdf": str(p)})["wynik"]
    assert wynik["wyciagniete"]["koszty_biezace"] == pytest.approx(0.018)
    assert wynik["wyciagniete"]["koszty_wejscia"] == pytest.approx(0.03)


# ================================================================ każda odpowiedź: źródło, data, klauzula
def test_kazda_odpowiedz_ma_zrodlo_date_klauzule():
    wsady = {
        "policz_oki_2027": {"srednia_oki100": 120_000},
        "sprawdz_aktywo_w_oki": {"aktywo": "VWCE"},
        "kolejnosc_kont_2027": {"kwota": 100_000},
        "porownaj_obligacje_skarbowe": {"kwota": 20_000, "horyzont_lata": 4},
        "nadplata_kredytu_vs_etf": {"saldo_kredytu": 300_000, "oprocentowanie": 7, "lata_do_konca": 20,
                                    "nadwyzka_miesieczna": 500},
        "policz_rebalancing_bez_belki": {"portfel": [{"nazwa": "a", "wartosc": 1, "waga_docelowa": 1}], "doplata": 10},
        "wyciagnij_koszty_z_kid": {"tekst": KID_PL},
        "policz_zamiane_obligacji": {"stara_kod": "TOS", "sztuk": 10, "miesiace_od_zakupu": 12,
                                     "oprocentowanie_okresow": [6.6, 6.6]},
        "policz_emeryture_swr_pln": {"wyplata_netto_mies": 4000},
        "policz_ppk_zostac_czy_wypisac": {"pensja_brutto": 6000},
    }
    from test_v2 import PRZYKLADY                     # narzędzia od v1.1: wsady z listy przykładów
    wsady.update({k: v[0] for k, v in PRZYKLADY.items() if k not in wsady})
    assert set(wsady) == set(N.FUNKCJE)
    for nazwa, wsad in wsady.items():
        d = N.FUNKCJE[nazwa](wsad)
        assert d["zrodla"] and d["stan_danych"] in ("18.12.2026", "22.12.2026", "23.12.2026", "24.12.2026") and "nie stanowią porady" in d["klauzula"], nazwa
        json.dumps(d, ensure_ascii=False)   # da się zserializować
