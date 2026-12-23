"""Złote testy narzędzi z wersji 3.0. Oczekiwane liczby pochodzą z ustawy, z osobnych programów i z rachunku drugą drogą."""
import datetime as dt
import json
from pathlib import Path

import pytest

from finanse_pl_mcp import akcje_pracownicze, dywidendy, etat_koszty, leasing, mieszkania, oki, tfi
from finanse_pl_mcp.narzedzia import FUNKCJE

WZ = Path(__file__).parent / "wzorce"
K = json.loads((WZ / "kontrakt_v3.json").read_text(encoding="utf-8"))
R = json.loads((WZ / "wzorzec_rsu_espp.json").read_text(encoding="utf-8"))


def w(narzedzie, /, **a):
    return FUNKCJE[narzedzie](a)["wynik"]


# ------------------------------------------------ kontrakt z danymi źródłowymi (≤ 0,01)
def test_paczka_bez_wynikow_indeksow_i_yahoo():
    """Wyników indeksów i notowań bez zgody na publikację nie ma ani w danych, ani w kodzie."""
    pakiet = Path(tfi.__file__).parent
    assert not list((pakiet / "dane").glob("indeksy*"))
    for p in [*pakiet.rglob("*.py"), *pakiet.rglob("*.json")]:
        t = p.read_text(encoding="utf-8").lower()
        assert "yahoo" not in t and "zwroty_proc" not in t, p.name


@pytest.mark.parametrize("kat", tfi.KATEGORIE)
def test_tfi_porownanie(kat):
    a = {"zwrot_3_lata_proc": 40, "zwrot_5_lat_proc": -10, "zwrot_10_lat_proc": 0}
    ind = {"3": 60, "5": 0, "10": 150}
    b = {"zwrot_indeksu_3_lata_proc": 60, "zwrot_indeksu_5_lat_proc": 0, "zwrot_indeksu_10_lat_proc": 150}
    x = w("sprawdz_fundusz_tfi", kategoria=kat, kwota=50_000, oplata_proc=2, **a, **b)
    for h, z in zip(tfi.HORYZONTY, a.values()):
        r = x["wyniki"][tfi.okres(h)]
        assert r["roznica_pp"] == z - ind[h] and r["roznica_zl"] == pytest.approx(500 * (z - ind[h]))
        assert abs(r["z_kwoty_fundusz_zl"] - 500 * (100 + z)) < 0.01
        assert abs((1 + r["indeks_rocznie_proc"] / 100) ** int(h) - (1 + ind[h] / 100)) < 1e-9
    assert x["oplata_zl_w_pierwszym_roku"] == 1000 and "podpowiedz" not in x


def test_tfi_oplata_etf_z_kid():
    oczek = {"akcje_polskie": 0.46, "akcje_globalne": 0.20, "obligacje_polskie": 0.48, "mieszane": 0.47}   # KID: 0,46 i 0,48; średnia 0,47
    for kat, ter in oczek.items():
        x = w("sprawdz_fundusz_tfi", kategoria=kat, oplata_proc=2)
        assert x["oplata_etf_na_to_samo_proc"] == ter and x["oplata_ponad_etf_pp"] == pytest.approx(2 - ter)
        assert x["oplata_etf_zl_w_pierwszym_roku"] == pytest.approx(100 * ter)


def test_tfi_bez_wyniku_i_zle_dane():
    x = w("sprawdz_fundusz_tfi", kategoria="akcje_polskie")
    assert x["podpowiedz"] and x["wyniki"] == {}
    x = w("sprawdz_fundusz_tfi", kategoria="akcje_polskie", zwrot_3_lata_proc=40, zwrot_indeksu_5_lat_proc=50)   # różne okresy
    assert x["podpowiedz"] and all("roznica_pp" not in r for r in x["wyniki"].values())
    assert w("sprawdz_fundusz_tfi", kategoria="akcje_globalne", indeks="sp500")["oplata_etf_na_to_samo_proc"] == 0.07
    for zle in ({}, {"kategoria": "krypto"}, {"kategoria": "mieszane", "indeks": "sp500"}, {"kategoria": "mieszane", "zwrot_3_lata_proc": -100},
                {"kategoria": "mieszane", "zwrot_indeksu_3_lata_proc": -100},
                {"kategoria": "mieszane", "oplata_proc": -1}, {"kategoria": "mieszane", "kwota": 0}):
        with pytest.raises(ValueError):
            w("sprawdz_fundusz_tfi", **zle)


@pytest.mark.parametrize("miasto", mieszkania.MIASTA)
def test_mieszkania_zgodne_z_baza(miasto):
    oczek = K["mieszkania"][miasto]
    for rynek in mieszkania.RYNKI:
        o, b = mieszkania.opis(miasto, rynek, 50, None), oczek[rynek]
        assert abs(o["cena_m2_zl"] - b["cena_m2_zl"]) <= 0.01
        assert abs(o["pensji_brutto_na_m2"] - b["pensji_brutto_na_m2"]) <= 0.0051
        assert abs(o["pensji_netto_na_m2"] - b["pensji_netto_na_m2"]) <= 0.0051
        assert abs(o["pensji_netto_na_mieszkanie"] - b["pensji_netto_na_50_m2"]) <= 0.051
        assert abs(o["zmiany"]["rok"]["zmiana_proc"] - b["zmiana_rr_proc"]) <= 0.051
        assert abs(o["zmiany"]["rok"]["zmiana_po_inflacji_proc"] - b["zmiana_realna_rr_proc"]) <= 0.051
    for od, z in oczek["od"].items():
        m = w("ceny_mieszkan_miasto", miasto=miasto, od_kwartalu=od)["zmiany"]["od wybranego kwartału"]
        assert abs(m["zmiana_proc"] - z["nominalnie_proc"]) <= 0.051 and abs(m["zmiana_po_inflacji_proc"] - z["realnie_proc"]) <= 0.051


def test_mieszkania_dane_i_wejscie():
    n = [int(q[:4]) * 4 + int(q[6]) for q in mieszkania.KWARTALY]
    assert n == list(range(n[0], n[0] + len(n))) and len(mieszkania.MIASTA) == 17
    puste = [(m, r, mieszkania.KWARTALY[i]) for m in mieszkania.MIASTA for r in mieszkania.RYNKI
             for i, c in enumerate(mieszkania.DANE["miasta"][m][r]) if c is None]
    assert puste == [("Opole", "pierwotny", "2007-Q1")]
    r = w("ceny_mieszkan_miasto")["miasta"]
    assert len(r) == 17 and r[0]["miasto"] == "Warszawa" and [x["cena_m2_zl"] for x in r] == sorted((x["cena_m2_zl"] for x in r), reverse=True)
    assert w("ceny_mieszkan_miasto", miasto="lodz")["miasto"] == "Łódź" == w("ceny_mieszkan_miasto", miasto="ŁÓDŹ")["miasto"]
    assert w("ceny_mieszkan_miasto", miasto="Opole", rynek="pierwotny", od_kwartalu="2007-Q1")["zmiany"]["od wybranego kwartału"] is None
    for zle in ({"miasto": "Radom"}, {"od_kwartalu": "1999-Q1"}, {"od_kwartalu": mieszkania.KWARTALY[-1]}, {"rynek": "x"}, {"metraz_m2": 0}):
        with pytest.raises(ValueError):
            w("ceny_mieszkan_miasto", **zle)


def test_dywidendy_kapital_recznie_i_wymagana_stopa():
    # 3 000 zł × 12 = 36 000 zł; dywidenda 5%, po Belce 4,05%
    k = w("policz_dywidendy_vs_etf", stopa_dywidendy=5, dochod_mies=3000)["kapital_na_dochod_z_dywidend"]
    assert k["ike"] == pytest.approx(720_000) and k["zwykle"] == pytest.approx(36_000 / 0.0405)
    with pytest.raises(ValueError, match="stopa_dywidendy"):
        w("policz_dywidendy_vs_etf")


# ------------------------------------------------ dywidendy
@pytest.mark.parametrize("lata,zwrot,dyw", [(1, 0.07, 0.04), (10, 0.08, 0.02), (20, 0.07, 0.04), (30, 0.05, 0.05)])
def test_dywidendy_zwykle_konto_jak_acc_vs_dist(lata, zwrot, dyw):
    wz = etat_koszty.acc_vs_dist(1000, lata, zwrot, dyw)
    sp = dywidendy.symuluj(0, 1000, lata, zwrot, dyw, 0, oki.BELKA, "zwykle", "inw")
    acc = dywidendy.symuluj(0, 1000, lata, zwrot, 0, 0, 0, "zwykle", "inw")
    assert abs(sp["na_reke"] - wz["dist_po_belce"]) < 0.01 and abs(acc["na_reke"] - wz["acc_po_belce"]) < 0.01


def test_dywidendy_rok_recznie_usa():
    # 100 000 zł, 1 rok, zwrot 10%, dywidenda 10%: wypłata 10 000 zł, USA bierze 1 500, Polska 19% − 15% = 400
    s = dywidendy.symuluj(100_000, 0, 1, 0.10, 0.10, 0.15, 0.04, "zwykle", "niekwal")
    assert [round(s[k], 2) for k in ("podatek_u_zrodla", "belka_od_dywidend", "podatek_na_koncu", "na_reke")] == [1500, 400, 0, 108_100]
    assert [round(x, 2) for x in dywidendy.stawki_dywidendy("usa_30", "zwykle")] == [0.30, 0.04]
    assert dywidendy.stawki_dywidendy("usa_15", "ike") == (0.15, 0.0) and dywidendy.stawki_dywidendy("pl", "zwykle") == (0, 0.19)


def test_dywidendy_oki_zwolnienie_tylko_gpw():
    # stałe 100 000 zł przez rok: spółki z GPW 0 zł, globalny ETF 0,85% = 850 zł
    assert dywidendy.symuluj(100_000, 0, 1, 0, 0, 0, 0, "oki", "inw")["podatek_oki"] == 0
    assert round(dywidendy.symuluj(100_000, 0, 1, 0, 0, 0, 0, "oki", "niekwal")["podatek_oki"], 2) == 850


def test_dywidendy_bez_podatku_i_oplat_remis():
    k = w("policz_dywidendy_vs_etf", stopa_dywidendy=4, oplata_etf_pct=0, kapital_start=50_000)["konta"]
    assert abs(k["ike"]["etf_minus_spolki"]) < 1e-6 and abs(k["ikze"]["etf_minus_spolki"]) < 1e-6
    assert k["zwykle"]["etf_minus_spolki"] > 0 and k["zwykle"]["z_1000_zl_dywidendy_zostaje"] == 810
    with pytest.raises(ValueError):
        w("policz_dywidendy_vs_etf", stopa_dywidendy=4, wplata_miesieczna=0)


# ------------------------------------------------ RSU i ESPP
@pytest.mark.parametrize("p", R["rsu"], ids=lambda p: f"{p['we'][0]}x{p['we'][1]}-{p['zasada']}-{p['we'][6]}")
def test_rsu_jak_osobny_program(p):
    n, c, c2, k, k2, pensja, st = p["we"]
    x = w("policz_rsu_espp", liczba_akcji=n, cena_akcji=c, kurs_nbp=k, cena_sprzedazy=c2, kurs_nbp_sprzedaz=k2, pensja_brutto=pensja,
          stawka_pit=st, zasada=p["zasada"])
    assert abs(x["wartosc_przy_otrzymaniu"] - p["wartosc"]) <= 0.01 and abs(x["pit_przy_otrzymaniu"] - p["pit"]) <= 0.01
    assert abs(x["sprzedaz_od_razu"]["na_reke_po_podatkach"] - p["teraz"]) <= 0.01
    assert abs(x["sprzedaz_pozniej"]["belka"] - p["belka"]) <= 0.01 and abs(x["sprzedaz_pozniej"]["na_reke_po_podatkach"] - p["pozniej"]) <= 0.01


@pytest.mark.parametrize("p", R["espp"], ids=lambda p: "-".join(map(str, p["we"])) + "-" + p.get("zasada", ""))
def test_espp_jak_osobny_program(p):
    pensja, _, rabat, _, st = p["we"][:5]
    x = w("policz_rsu_espp", rodzaj="espp", liczba_akcji=p["wartosc"] / 100, cena_akcji=100, kurs_nbp=1, rabat_pct=rabat * 100,
          pensja_brutto=pensja, stawka_pit=st, zasada=p["zasada"])
    assert abs(x["wlasna_wplata"] - p["wplacone"]) <= 0.01
    assert abs(x["sprzedaz_od_razu"]["podatki_razem"] - p["podatek"]) <= 0.01 and abs(x["sprzedaz_od_razu"]["zysk_po_podatkach"] - p["zysk"]) <= 0.01


@pytest.mark.parametrize("dzien,kurs", [
    ("2026-12-28", "2026-12-23"),   # poniedziałek po świętach: Wigilia też wolna (od 2025)
    ("2027-01-07", "2027-01-05"), ("2027-03-30", "2027-03-26"),   # Trzech Króli, Poniedziałek Wielkanocny 29.03.2027
    ("2027-05-28", "2027-05-26"),   # Boże Ciało 27.05.2027
    ("2027-06-16", "2027-06-15"), ("2024-12-27", "2024-12-24")])
def test_dzien_kursu_nbp(dzien, kurs):
    assert akcje_pracownicze.dzien_kursu(dt.date.fromisoformat(dzien)).isoformat() == kurs


@pytest.mark.parametrize("rok,data", [(2024, "2024-03-31"), (2025, "2025-04-20"), (2026, "2026-04-05"), (2027, "2027-03-28"), (2030, "2030-04-21")])
def test_wielkanoc(rok, data):
    assert akcje_pracownicze.wielkanoc(rok).isoformat() == data


def test_rsu_wejscie():
    for zle in ({}, {"liczba_akcji": 1, "cena_akcji": 1, "kurs_nbp": 1}, {"liczba_akcji": 1, "cena_akcji": 1, "kurs_nbp": 1, "stawka_pit": "19"},
                {"liczba_akcji": 1, "cena_akcji": 1, "kurs_nbp": 1, "stawka_pit": "12", "data_otrzymania": "wczoraj"}):
        with pytest.raises(ValueError):
            w("policz_rsu_espp", **zle)


# ------------------------------------------------ leasing i limity CO2
@pytest.mark.parametrize("naped,co2,oczek", [("spalinowy", None, 100_000), ("spalinowy", 50, 100_000), ("spalinowy", 49.9, 150_000), ("hybryda", 25, 150_000),
                                             ("hybryda", 110, 100_000), ("elektryczny", None, 225_000), ("wodorowy", 0, 225_000)])
def test_limit_wedlug_ustawy(naped, co2, oczek):
    assert leasing.limit(naped, co2) == oczek


def test_leasing_recznie_bez_odsetek():
    # 200 000 netto, VAT 50%: wartość 223 000. Limit 100 000 to 44,84%. Bez odsetek i wykupu cała opłata to kapitał: koszt = 100 000
    x = w("policz_leasing_co2_2027", cena_netto=200_000, okres_mies=10, wplata_wlasna_pct=0, oprocentowanie_leasingu=0, oprocentowanie_kredytu=0,
          wykup_pct=0, stopa_alternatywna=0, forma_opodatkowania="skala_12")
    assert x["wartosc_do_limitu"] == 223_000 and x["poza_kosztami"] == 123_000 and round(x["leasing"]["rata_netto"], 6) == 20_000
    for k in ("gotowka", "kredyt", "leasing"):
        assert abs(x[k]["koszt_podatkowy"] - 100_000) < 0.01 and abs(x[k]["wydatki_po_odliczeniu_vat"] - 223_000) < 0.01
        assert abs(x[k]["koszt_na_reke"] - (223_000 - 21_000)) < 0.01   # 12% PIT + 9% zdrowotnej
        assert abs(x[k]["koszt_na_reke_wartosc_biezaca"] - 202_000) < 0.01


@pytest.mark.parametrize("a", [{"cena_netto": 185_000}, {"cena_netto": 80_000, "forma_opodatkowania": "skala_32"},
                               {"cena_netto": 260_000, "naped": "elektryczny", "odliczenie_vat": "100", "okres_mies": 48, "wykup_pct": 19},
                               {"cena_netto": 150_000, "naped": "hybryda", "emisja_co2": 30, "odliczenie_vat": "0", "wplata_wlasna_pct": 30}])
def test_leasing_druga_droga(a):
    x = w("policz_leasing_co2_2027", **a)
    c, vat, n = a["cena_netto"], int(a.get("odliczenie_vat", "50")) / 100, a.get("okres_mies", 36)
    wst, wyk = a.get("wplata_wlasna_pct", 10) / 100, a.get("wykup_pct", 1) / 100
    mn = 1.23 - 0.23 * vat
    # rata z wartości bieżącej strumienia, odsetki = suma opłat minus cena
    d = [(1 + 0.07 / 12) ** -m for m in range(1, n + 1)]
    r = (c * (1 - wst) - wyk * c * d[-1]) / sum(d)
    ods = r * n + wst * c + wyk * c - c
    assert abs(x["leasing"]["rata_netto"] - r) < 0.01 and abs(x["leasing"]["odsetki_netto"] - ods) < 0.01
    u = min(1, x["limit"] / (c * mn))
    assert abs(x["leasing"]["koszt_podatkowy"] - (c * (1 - wyk) * u + ods) * mn) < 0.01
    assert abs(x["leasing"]["wydatki_po_odliczeniu_vat"] - ((c * (1 - wyk) + ods) * mn + wyk * c * 1.23)) < 0.01
    dk = [(1 + 0.09 / 12) ** -m for m in range(1, n + 1)]
    rk = c * 1.23 * (1 - wst) / sum(dk)
    assert abs(x["kredyt"]["rata"] - rk) < 0.01 and abs(x["kredyt"]["odsetki"] - (rk * n - c * 1.23 * (1 - wst))) < 0.01
    assert abs(x["gotowka"]["koszt_podatkowy"] - min(x["limit"], c * mn)) < 0.01


def test_leasing_podatek_i_wejscie():
    assert leasing.oszczednosc_na_zlotowce("skala_32") == pytest.approx(0.41)
    assert leasing.oszczednosc_na_zlotowce("liniowy") == pytest.approx(0.19 + 0.049 * 0.81)
    x = w("policz_leasing_co2_2027", cena_netto=100_000, forma_opodatkowania="ryczalt")
    assert x["leasing"]["oszczednosc_na_podatkach"] == 0 == x["podatek_od_kwoty_poza_limitem"]
    for zle in ({}, {"cena_netto": 100_000, "naped": "hybryda"}, {"cena_netto": 100_000, "okres_mies": 61}, {"cena_netto": 100_000, "odliczenie_vat": 50}):
        with pytest.raises(ValueError):
            w("policz_leasing_co2_2027", **zle)


@pytest.mark.parametrize("nazwa,a", [("policz_oki_2027", {"srednia_bez_zwolnienia": 1000}), ("policz_leasing_co2_2027", {"cena_netto": 1e5})])
def test_pola_zrodlo_i_uwaga(nazwa, a):
    d = FUNKCJE[nazwa](a)
    assert d["uwaga"] == "Obliczenie edukacyjne, nie porada inwestycyjna ani podatkowa" and d["zrodla"][0].startswith(d["zrodlo"])


# ------------------------------------------------ emerytura według rocznika
PLEC, FORMA = {"K": "kobieta", "M": "mezczyzna"}, {"etat": "uop", "jdg_duzy": "jdg", "jdg_preferencyjny": "jdg_preferencyjny"}


@pytest.mark.parametrize("p", K["zus"]["przyklady"], ids=lambda p: "-".join(map(str, p["wejscie"].values())))
def test_zus_rocznik_jak_w_bazie(p):
    we, o = p["wejscie"], p["wynik"]
    x = w("policz_luke_zus", rok_urodzenia=we["rok_ur"], plec=PLEC[we["plec"]], zarobki_brutto_mies=we["pensja"], forma=FORMA[we.get("forma", "etat")],
          wiek_startu_pracy=we.get("wiek_startu", 23), lata_przerwy=we.get("przerwa_lat", 0), wiek_emerytury=we.get("wiek_emerytury"))
    assert (x["rok_emerytury"], x["lat_skladkowych"], x["ma_staz_do_najnizszej_emerytury"]) == (o["rok_emerytury"], o["lat_skladkowych"], o["ma_staz_do_minimum"])
    assert abs(x["kapital_nominalnie"] - o["kapital_nominalnie"]) <= 0.01 and abs(x["ostatnie_zarobki_po_inflacji"] - o["ostatnia_pensja_realnie_2026"]) <= 0.01
    for a, b in ((x["podstawowy"], o), (x["przy_dluzszym_zyciu"], o["przy_dluzszym_zyciu"])):
        assert abs(a["emerytura_brutto_nominalnie"] - b["emerytura_nominalnie"]) <= 0.01
        assert abs(a["emerytura_brutto_po_inflacji"] - b["emerytura_realnie_2026"]) <= 0.01
        assert abs(100 * a["stopa_zastapienia"] - b["stopa_zastapienia_proc"]) <= 0.0501   # wzorzec podany do 0,1
        assert a["luka_mies_po_inflacji"] == pytest.approx(x["ostatnie_zarobki_po_inflacji"] - a["emerytura_brutto_po_inflacji"], abs=1e-6)


def test_zus_siatka_wszystkich_rocznikow():
    assert len(K["zus"]["siatka"]) == 41 * 4
    for rok, plec, forma, rok_e, st, st_dl, zl, zl_dl in K["zus"]["siatka"]:
        x = w("policz_luke_zus", rok_urodzenia=rok, plec=PLEC[plec], forma=FORMA[forma])   # bez zarobków: średnia krajowa
        assert x["rok_emerytury"] == rok_e and abs(100 * x["podstawowy"]["stopa_zastapienia"] - st) <= 0.0501
        assert abs(100 * x["przy_dluzszym_zyciu"]["stopa_zastapienia"] - st_dl) <= 0.0501
        assert abs(x["podstawowy"]["emerytura_brutto_po_inflacji"] - zl) <= 0.01 and abs(x["przy_dluzszym_zyciu"]["emerytura_brutto_po_inflacji"] - zl_dl) <= 0.01


def test_zus_jeden_rok_skladek_recznie():
    # kobieta z 1970 r., praca tylko w wieku 59 lat (2029): jedna składka od 12 średnich pensji, bez waloryzacji
    from finanse_pl_mcp import zus_rocznik as Z
    x = w("policz_luke_zus", rok_urodzenia=1970, plec="kobieta", wiek_startu_pracy=59)
    assert x["lat_skladkowych"] == 1 and x["kapital_nominalnie"] == pytest.approx(0.1952 * 12 * Z.D["srednia_placa"][2029 - 1999])
    assert x["podstawowy"]["emerytura_brutto_nominalnie"] == pytest.approx(x["kapital_nominalnie"] / 268.9)
    assert not x["ma_staz_do_najnizszej_emerytury"]


def test_zus_kapital_poczatkowy_recznie():
    # mężczyzna z 1965 r., 10 lat pracy przed 1999, średnia pensja: p = √(15/47 × 10/25) = 0,3573; (0,24p + 0,13) × 1220,89 × 209
    from finanse_pl_mcp import zus_rocznik as Z
    assert Z.kapital_poczatkowy(1965, "mezczyzna", 10, 1.0) == pytest.approx((0.24 * 0.3573 + 0.13) * 1220.89 * 209)


def test_zus_cel_i_wejscie():
    x = w("policz_luke_zus", rok_urodzenia=1985, plec="mezczyzna", cel_brutto_mies=8000)
    assert x["podstawowy"]["luka_do_celu_po_inflacji"] == pytest.approx(8000 - x["podstawowy"]["emerytura_brutto_po_inflacji"])
    assert w("policz_luke_zus", rok_urodzenia=1985, plec="kobieta", wiek_emerytury=65)["podstawowy"]["stopa_zastapienia"] > \
        w("policz_luke_zus", rok_urodzenia=1985, plec="kobieta")["podstawowy"]["stopa_zastapienia"]
    for zle in ({}, {"rok_urodzenia": 1985}, {"rok_urodzenia": 1964, "plec": "kobieta"}, {"rok_urodzenia": 2006, "plec": "kobieta"},
                {"rok_urodzenia": 1985, "plec": "mezczyzna", "wiek_emerytury": 64}, {"rok_urodzenia": 1985.5, "plec": "kobieta"}, {"rok_urodzenia": 1985, "plec": "K"}):
        with pytest.raises(ValueError):
            w("policz_luke_zus", **zle)


# ------------------------------------------------ koszt auta
AUTO = {"cena": 100_000, "wartosc_na_koniec": 60_000, "lata": 2, "km_rocznie": 10_000, "zuzycie_na_100_km": 6, "cena_energii": 7, "oc_ac_rocznie": 2000,
        "serwis_rocznie": 1000}


def tco(**kw):
    return w("policz_koszt_auta_tco", **{k: v for k, v in {**AUTO, **kw}.items() if v is not None})


def test_auto_gotowka_recznie():
    # 10 000 km × 6 l × 7 zł = 4 200 zł rocznie; polisa 2 000, serwis 1 000, opony 500, parking 100 zł × 12; bez kosztu pieniędzy
    x = tco(opony_rocznie=500, parking_mies=100, stopa_alternatywna=0)
    assert x["skladniki"]["utrata_wartosci"] == 40_000 and x["skladniki"]["badania"] == 0 and x["policzone_jako_zero"] == []
    assert x["razem"] == pytest.approx(40_000 + 2 * (4200 + 2000 + 1000 + 500 + 1200)) == pytest.approx(sum(x["skladniki"].values()))
    assert x["miesiecznie"] == pytest.approx(x["razem"] / 24) and x["za_km"] == pytest.approx(x["razem"] / 20_000)


def test_auto_utrata_w_procentach_i_koszt_pieniedzy_edo():
    x = tco(wartosc_na_koniec=None, utrata_wartosci_pct_rocznie=10)
    assert x["wartosc_na_koniec"] == pytest.approx(81_000)
    assert x["skladniki"]["finansowanie"] == pytest.approx(100_000 * (1.0535 ** 2 - 1) * 0.81)


def test_auto_badania_z_rozporzadzenia():
    # nowe auto: badania po 3, 5, 6 i 7 latach (149 zł), gaz +96 zł za każde
    assert tco(lata=7)["skladniki"]["badania"] == 4 * 149
    assert tco(lata=7, paliwo="lpg")["skladniki"]["badania"] == 4 * (149 + 96)
    assert tco(lata=2, wiek_auta=10)["skladniki"]["badania"] == 2 * 149


def test_auto_kredyt_recznie():
    x = tco(finansowanie="kredyt", oprocentowanie_kredytu=0, prowizja_kredytu_pct=5, wklad_wlasny_pct=20, stopa_alternatywna=0)
    assert x["skladniki"]["finansowanie"] == pytest.approx(4_000)   # 5% od 80 000 zł
    assert tco(finansowanie="kredyt", oprocentowanie_kredytu=0)["policzone_jako_zero"] == ["opony_rocznie", "parking_mies", "prowizja_kredytu_pct"]


def test_auto_najem_recznie():
    x = w("policz_koszt_auta_tco", finansowanie="najem", rata_najmu_mies=1500, lata=3, km_rocznie=10_000, zuzycie_na_100_km=6, cena_energii=7)
    assert x["razem"] == pytest.approx(36 * 1500 + 3 * 4200) and x["wartosc_na_koniec"] is None
    assert "oc_ac_rocznie" in x["policzone_jako_zero"]


def test_auto_paliwo_z_komisji_europejskiej():
    p = json.loads((Path(__file__).resolve().parents[1] / "src/finanse_pl_mcp/dane/paliwa_ke_2026_12.json").read_text(encoding="utf-8"))
    for k, s in p["skladniki_zl_l"].items():   # cena po końcu obniżki policzona drugi raz ze składników
        assert round(sum(s.values()) * (1 + p["vat"]), 2) == p["bez_obnizki"][k]
    assert tco(cena_energii=None)["cena_za_litr_lub_kwh"] == 6.99 and tco(cena_energii=None, ceny_paliw="grudzien_2026")["cena_za_litr_lub_kwh"] == 5.82


@pytest.mark.parametrize("zle", [{"cena": None}, {"wartosc_na_koniec": None}, {"utrata_wartosci_pct_rocznie": 10}, {"oc_ac_rocznie": None}, {"serwis_rocznie": None},
                                 {"zuzycie_na_100_km": None}, {"paliwo": "prad", "cena_energii": None}, {"finansowanie": "kredyt"}, {"finansowanie": "najem"},
                                 {"wartosc_na_koniec": 100_001}, {"km_rocznie": 0}])
def test_auto_brak_liczby_to_blad_a_nie_srednia(zle):
    with pytest.raises(ValueError):
        tco(**zle)
