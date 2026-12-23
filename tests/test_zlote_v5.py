"""Złote testy sześciu narzędzi z wersji 5.0. Wzorce liczone tu od nowa, bez funkcji pakietu, albo ręcznie w komentarzu."""
import json
from pathlib import Path

import pytest

from finanse_pl_mcp import narzedzia as N
from finanse_pl_mcp.narzedzia import FUNKCJE as F

SRC = Path(__file__).resolve().parents[1] / "src" / "finanse_pl_mcp"
G = lambda x: pytest.approx(x, abs=0.005)  # noqa: E731


def W(n, **a):
    return F[n](a)["wynik"]


def skala(x):
    x = max(x, 0)
    return max(0.12 * x - 3600, 0) if x <= 120_000 else 10_800 + 0.32 * (x - 120_000)


# ---------------------------------------------------------------- ulga na powrót
@pytest.mark.parametrize("brutto", [5000, 7127.33, 7128, 12_000, 30_000])
def test_powrot_etat(brutto):
    rok = 12 * brutto
    lim = min(rok, 300_990)
    spol = lim * 0.1126 + rok * 0.0245
    czesc = max(rok - 85_528, 0)
    bez = skala(rok - spol - 3000)
    # bez PIT są pierwsze zarobki w roku, z pełną składką 13,71%
    z = skala(czesc - (spol - min(rok, 85_528) * 0.1371) - min(3000, czesc))
    w = W("ulga_na_powrot", kwota_mies=brutto)
    assert w["bez_ulgi_rok"]["pit"] == G(bez) and w["z_ulga_rok"]["pit"] == G(z)
    assert w["zysk_przez_4_lata"] == G(4 * (bez - z))
    assert w["z_ulga_rok"]["zdrowotna"] == w["bez_ulgi_rok"]["zdrowotna"] == G(0.09 * (rok - spol))


@pytest.mark.parametrize("stawka", [8.5, 12, 17])
def test_powrot_ryczalt_to_stawka_razy_limit(stawka):
    # przychód 240 000 zł; duży ZUS za rok: 22 855,98 zł składek społecznych
    spol = 22_855.97664
    w = W("ulga_na_powrot", kwota_mies=20_000, forma="ryczalt", stawka_ryczaltu=stawka)
    # składki przypadające na 85 528 zł bez PIT nie obniżają podatku (art. 26 ust. 1 pkt 2 ustawy o PIT)
    assert w["zysk_rocznie"] == G((85_528 - spol * 85_528 / 240_000) * stawka / 100)
    assert w["zysk_rocznie_przy_odliczeniu_calych_skladek"] == G(85_528 * stawka / 100)


def test_powrot_firma_pokazuje_zalozenie_o_skladkach():
    ryczalt, liniowy = (F["ulga_na_powrot"]({"kwota_mies": 20_000, "forma": f}) for f in ("ryczalt", "liniowy"))
    assert "potwierdź to z księgową" in " ".join(ryczalt["zalozenia_i_uwagi"]) and "843" in " ".join(ryczalt["zrodla"])
    assert "całe składki społeczne w koszty" in " ".join(liniowy["zalozenia_i_uwagi"]) and "eureka.mf.gov.pl" in " ".join(liniowy["zrodla"])


def test_powrot_liniowy_i_warunki():
    w = W("ulga_na_powrot", kwota_mies=20_000, forma="liniowy", rok_wyjazdu=2024)
    assert w["zysk_rocznie"] == G(0.19 * 85_528)
    # przeprowadzka 2027: lata 2024, 2025 i 2026 muszą być bez zamieszkania w Polsce
    assert w["trzy_lata_za_granica"] is False
    assert W("ulga_na_powrot", kwota_mies=9000, rok_wyjazdu=2023)["trzy_lata_za_granica"] is True
    assert w["lata_ulgi_do_wyboru"] == ["2027-2030", "2028-2031"]
    assert "nie przysługuje" in F["ulga_na_powrot"]({"kwota_mies": 9000, "rok_wyjazdu": 2024})["zalozenia_i_uwagi"][0]


# ---------------------------------------------------------------- podatki z pensji
def test_pensja_etat_10000():
    # społeczne 120 000 × 13,71% = 16 452; zdrowotna 9% × 103 548 = 9 319,32; PIT 12% × 100 548 − 3 600 = 8 465,76
    r = W("podatki_pensja_2027", kwota_mies=10_000)["rok"]
    assert (r["skladki_spoleczne"], r["skladka_zdrowotna"], r["pit"]) == (G(16_452), G(9_319.32), G(8_465.76))
    assert r["na_reke"] == G(120_000 - 16_452 - 9_319.32 - 8_465.76)


@pytest.mark.parametrize("forma", ["uop", "zlecenie", "skala", "liniowy", "ryczalt"])
@pytest.mark.parametrize("kwota", [6000, 15_000, 40_000])
def test_pensja_czesci_sumuja_sie_do_calosci(forma, kwota):
    w = W("podatki_pensja_2027", forma=forma, kwota_mies=kwota)
    assert sum(v for k, v in w["rok"].items() if k != "calosc") == G(w["rok"]["calosc"])
    assert sum(w["z_kazdych_100_zl"].values()) == G(100)
    assert 0 < w["z_podwyzki_o_100_zl_na_reke"] < 100


def test_zlecenie_bez_chorobowej_i_vat():
    # 60 000 zł: społeczne 11,26% = 6 756; PIT 12% × 80% × 53 244 − 3 600 = 1 511,424; zdrowotna 9% × 53 244 = 4 791,96
    r = W("podatki_pensja_2027", forma="zlecenie", kwota_mies=5000, skladka_chorobowa=False)["rok"]
    assert r["na_reke"] == G(60_000 - 6_756 - 4_791.96 - 1_511.424)
    assert W("podatki_pensja_2027", kwota_mies=10_000, wydatki_mies=1230, srednia_stawka_vat=23)["vat_w_zakupach_mies"] == G(230)


# ---------------------------------------------------------------- krach w złotych
def test_krach_2008_recznie():
    # S&P 500 w 2008: −36,55%; dolar 2,4350 → 2,9618; inflacja 3,3%
    w = W("krach_historyczny_pln", rok_startu=2008, lata=1)["na_koniec"]
    v = 10_000 * 0.6345 * 2.9618 / 2.4350
    assert w["wartosc"] == G(v) and w["wartosc_bez_zmian_kursu"] == G(6345) and w["wartosc_po_inflacji"] == G(v / 1.033)


def test_krach_sciezka_od_nowa():
    usa = {w[0]: w[1] for w in json.loads((SRC / "dane" / "usa_1928_2025.json").read_text(encoding="utf-8"))["wiersze"]}
    d = json.loads((SRC / "dane" / "pln_1999_2025.json").read_text(encoding="utf-8"))
    kurs = d["usdpln_koniec_roku"]
    # udziały zamiast mnożenia zwrotów: dolary kupione co rok i przeliczone na końcu
    usd = 0.0
    for r in range(2000, 2015):
        usd = (usd + (10_000 * (r == 2000) + 1200) / kurs[str(r - 1)]) * (1 + usa[r] / 100)
    w = W("krach_historyczny_pln", rok_startu=2000, lata=15, wplata_roczna=1200)
    assert w["na_koniec"]["wartosc"] == G(usd * kurs["2014"]) and w["na_koniec"]["wplacone"] == 28_000


def test_krach_granice():
    with pytest.raises(ValueError):
        F["krach_historyczny_pln"]({"rok_startu": 2020, "lata": 10})
    assert any("roczne" in u for u in F["krach_historyczny_pln"]({})["zalozenia_i_uwagi"])


# ---------------------------------------------------------------- kolejność zwrotów
def test_kolejnosc_dwa_lata_recznie():
    w = W("kolejnosc_zwrotow_emerytura", kapital=100_000, stopa_wyplaty=10, zwroty_realne=[-50, 100], lat_bufora=1, zwrot_obligacji_realny=0)
    s = w["strategie"]
    # same akcje: (100 − 10) × 0,5 = 45; (45 − 10) × 2 = 70. Odwrotnie: 90 × 2 = 180; 170 × 0,5 = 85
    assert s["same_akcje"]["w_tej_kolejnosci"]["koniec"] == G(70_000) and s["same_akcje"]["w_odwrotnej_kolejnosci"]["koniec"] == G(85_000)
    # bufor 10: akcje (90 − 10) × 0,5 = 40; rok 2 płaci bufor: 40 × 2 = 80
    assert s["bufor_obligacji"]["w_tej_kolejnosci"]["koniec"] == G(80_000)
    # stały podział 90/10: 90 → 81 × 0,5 + 9 = 49,5; 39,5 → 35,55 × 2 + 3,95 = 75,05
    assert s["staly_podzial"]["w_tej_kolejnosci"]["koniec"] == G(75_050)
    # pasmo: 45 → wypłata 8,5; 36,5 × 2 = 73
    assert s["pasmo_wyplat"]["w_tej_kolejnosci"]["koniec"] == G(73_000)
    assert w["sredni_zwrot_realny_rocznie"] == pytest.approx(0, abs=1e-12)


def test_bez_wyplat_ponad_portfel_i_historia_zgodna_ze_swr():
    a = W("kolejnosc_zwrotow_emerytura", kapital=1_000_000)["wszystkie_starty_z_historii_USA"]["same_akcje"]
    from finanse_pl_mcp import emerytura
    m = emerytura.realne_usa(1.0)
    ok = 0
    for r0 in range(1928, 1997):
        v = 1.0
        for k in range(30):
            v = (v - 0.04) * (1 + m[r0 + k]) if v >= 0.04 else -1
        ok += v >= 0
    assert (a["okien"], a["wystarczylo"]) == (69, ok)


# ---------------------------------------------------------------- Coast i Barista
def test_coast_bez_zwrotu_to_proste_mnozenie():
    # 40 → 60, ZUS od 65: 60 mies. × 1 000 zł mostu + 12 000 / 4% = 360 000 zł
    w = W("coast_fire_pl", wiek=40, wydatki_mies=1000, zwrot_realny=0, kapital_teraz=300_000, wplata_mies=1000)
    assert w["coast_dzis"] == G(360_000) and w["coast_osiagniesz"]["za_miesiecy"] == 60
    assert W("coast_fire_pl", wiek=40, wydatki_mies=900, zwrot_realny=0, konto="ikze")["coast_dzis"] == G(360_000)


def test_coast_wzor_zamkniety():
    m = 1.04 ** (1 / 12)
    most = sum(6000 / m ** k for k in range(60))
    cel = most + 3000 * 12 / 0.04 / 1.04 ** 5
    w = W("coast_fire_pl", wiek=30, wydatki_mies=6000, emerytura_zus_mies=3000, dochod_barista_mies=4000)
    assert w["kapital_na_emeryture"] == G(cel) and w["coast_dzis"] == G(cel / 1.04 ** 30)
    assert w["barista"]["potrzeba_dzis"] == G(cel / 1.04 ** 30 + sum(2000 / m ** k for k in range(360)))


# ---------------------------------------------------------------- drabina obligacji
def test_drabina_doplyw_edo_od_nowa():
    # EDO z oferty na grudzień 2026: 1. rok i marża z pliku oferty, inflacja 2,5%, Belka 19% od zysku przy wykupie
    o = {x["kod"]: x for x in json.loads((SRC / "dane" / "obligacje_mf_2026_12.json").read_text(encoding="utf-8"))["obligacje"]}["EDO"]
    r1, marza = o["pierwsza"], o["marza"]
    brutto = 100 * (1 + r1) * (1 + 0.025 + marza) ** 9
    na_reke = brutto - 0.19 * (brutto - 100)
    w = W("obligacje_drabina", doplyw_mies=3000)
    assert w["z_1_obligacji_na_reke"] == pytest.approx(na_reke, abs=0.02)
    n = w["wydajesz_caly_wykup"]["sztuk_co_miesiac"]
    assert (n - 1) * na_reke / 1.025 ** 10 < 3000 <= n * na_reke / 1.025 ** 10


def test_drabina_rozlozona_kwota():
    w = W("obligacje_drabina", kwota=40_350, nagly_wydatek=5000)
    assert sum(t["kwota"] for t in w["transze"]) + w["gotowka_reszta"] == 40_350
    assert w["drabina"]["oplaty_razem"] == 0 and w["drabina"]["wykup"][0]["kod"] == "OTS"
    assert w["wszystko_w_EDO"]["oplaty_razem"] == 3 * w["wszystko_w_EDO"]["wykup"][0]["sztuk"]
    for zle in ({}, {"kwota": 1000, "doplyw_mies": 100}, {"kwota": 300}, {"kwota": 9000, "kody": ["EDO", "EDO"]}):
        with pytest.raises(ValueError):
            F["obligacje_drabina"](zle)


# ---------------------------------------------------------------- źródła
PORTALE = ("bankier.pl", "analizy.pl", "justetf.com", "e-petrol.pl", "kapitalomierz.pl", "stooq", "money.pl", "businessinsider.com.pl",
           "stockbroker.pl", "inwestomat.eu", "sii.org.pl", "infor.pl", "yahoo")


def test_pakiet_bez_portali_jako_zrodel():
    trafienia = [f"{p.name}: {x}" for p in SRC.rglob("*") if p.suffix in (".py", ".json")
                 for x in PORTALE if x in p.read_text(encoding="utf-8").lower()]
    assert trafienia == []


def test_nowe_narzedzia_maja_zrodla_pierwotne():
    for n in list(F)[33:]:
        assert N.SCIEZKI_PORTALU[n]
    assert "api.sejm.gov.pl" in " ".join(F["ulga_na_powrot"]({"kwota_mies": 9000})["zrodla"])
