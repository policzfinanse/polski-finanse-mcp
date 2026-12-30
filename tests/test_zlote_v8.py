"""Zlecenie 623: 26 narzędzi v8.0. Wartości policzone na kartce (działania w komentarzach), nie przez sprawdzany kod."""
import json
from datetime import date

import pytest

from finanse_pl_mcp import narzedzia as N, narzedzia_v8 as V, reguly as R, symulacje as S
from test_v2 import PRZYKLADY

G = lambda x: pytest.approx(x, abs=0.01)
NOWE = list(V.FUNKCJE)
w = lambda n, **a: N.FUNKCJE[n](a)["wynik"]


@pytest.mark.parametrize("nazwa", NOWE)
def test_kazda_odpowiedz_ma_kroki_zrodlo_i_klauzule(nazwa):
    d = N.FUNKCJE[nazwa](PRZYKLADY[nazwa][0])
    assert isinstance(d["wynik_zl"], (int, float)) and d["stan_prawny"] == V.STAN_PRAWNY and d["klauzula"]
    assert d["kroki"] and all(set(k) == {"opis", "dzialanie", "wynik"} and all(isinstance(x, str) and x for x in k.values()) for k in d["kroki"])
    assert d["zrodlo_pierwotne"] and all(u.startswith("https://") for u in d["zrodlo_pierwotne"])
    assert not {chr(8212), chr(8211)} & set(json.dumps(d, ensure_ascii=False))
    assert len(NOWE) == 26


def test_silnik_na_kartce(monkeypatch):
    # sama gotówka, co miesiąc +1%, ceny bez zmian: 100 zł po roku = 112,68; 10 zł co miesiąc = 10 × (1,01^13 − 1,01) / 0,01 = 128,09
    n = S.MIESIECY
    monkeypatch.setattr(S, "ZWROTY", {k: [0.01] * n for k in S.KLASY})
    monkeypatch.setattr(S, "INFLACJA", [0.0] * n)
    S.lata_od.cache_clear()
    try:
        assert S.sciezka([0], (0, 0, 0, 1), 0.0, 100, 10) == (pytest.approx(112.6825 + 128.0933, abs=1e-3), None)
        assert S.sciezka([0, 12], (0, 0, 0, 1), 0.0, 100, -10)[1] == 1                       # wypłaty 128 zł z 112 zł: brak w 1. roku
    finally:
        S.lata_od.cache_clear()


def test_symulacje_powtarzalne_i_spojne():
    a = {"kapital_start": 500_000, "wyplata_mies": 2_000, "lata": 25, "liczba_prob": 500}
    assert w("symulacja_monte_carlo_portfela_pl", **a) == w("symulacja_monte_carlo_portfela_pl", **a)
    assert w("symulacja_monte_carlo_portfela_pl", **a, ziarno=1) != w("symulacja_monte_carlo_portfela_pl", **a)
    # wyższa wypłata nigdy nie starcza częściej na tych samych losach
    r = [w("symulacja_monte_carlo_portfela_pl", **{**a, "wyplata_mies": x})["starczylo_do_konca_proc"] for x in (1000, 2000, 3000, 4000)]
    assert r == sorted(r, reverse=True)
    h = w("backtest_portfela_pln_1995_2026", kapital_start=1000, lata=10)
    assert h["okresow"] == 379 - 120 + 1 and h["najgorszy"]["wartosc"] <= h["srodkowy"] <= h["najlepszy"]["wartosc"]


def test_krach_jak_w_danych():
    # tylko akcje, wrzesień 2000 do marca 2003: najniższy punkt względem szczytu, prosto z miesięcznych zwrotów
    v = szczyt = 1.0
    dno = 0.0
    for m in range(S.indeks("2000-09"), S.indeks("2003-03") + 1):
        v *= 1 + S.ZWROTY["akcje"][m]
        szczyt = max(szczyt, v)
        dno = min(dno, v / szczyt - 1)
    k = w("cztery_czarne_labedzie_pl", akcje_proc=100, obligacje_proc=0)["krachy"][0]
    assert k["spadek_proc"] == pytest.approx(100 * dno, abs=1e-3)
    assert k["strata_zl"] == G(-1000 * k["spadek_proc"]) or k["strata_zl"] == pytest.approx(-1000 * k["spadek_proc"], abs=0.1)


def test_kurs_nbp_d1():
    # 4 maja 2026 to poniedziałek po majówce: ostatnia tabela jest z czwartku 30 kwietnia
    assert w("kurs_nbp_d1_pl", waluta="USD", data="2026-05-04")["dzien_tabeli"] == "2026-04-30"
    assert w("kurs_nbp_d1_pl", waluta="EUR", data="2026-05-04")["dzien_tabeli"] < "2026-05-04"
    with pytest.raises(ValueError, match="własny"):
        w("kurs_nbp_d1_pl", waluta="USD", data="2017-05-04")
    with pytest.raises(ValueError, match="waluty JPY"):
        w("kurs_nbp_d1_pl", waluta="JPY", data="2026-05-04")


def test_pit38_na_kartce():
    # 10 × 150 × 3,6460 = 5 469; koszt 10 × 100 × kurs z 1 marca 2024
    kurs = V._kurs_d1("USD", date(2024, 3, 4))
    assert kurs[1] == "2024-03-01"
    r = w("pit38_pelny_nbp_d1_pl", **PRZYKLADY["pit38_pelny_nbp_d1_pl"][0])
    assert r["sprzedaz"]["przychod"] == G(5469) and r["sprzedaz"]["koszty"] == G(1000 * kurs[0])
    # strata 1 000 zł z 2024: do 500 zł w roku; 1 476,80 − 500 = 977; 19% = 186
    assert r["sprzedaz"]["podatek"] == 186
    # 366,97 × 19% = 69,72, minus 55,05 z USA = 14,67, czyli 15 zł
    assert r["dywidendy"]["doplata_w_polsce"] == 15 and r["podatek_razem"] == 201
    with pytest.raises(ValueError, match="umowa_proc"):
        w("pit38_pelny_nbp_d1_pl", rok=2026, dywidendy=[{"data": "2026-06-15", "kwota": 10, "waluta": "EUR", "kraj": "Niemcy", "pobrano_proc": 26}])


def test_strata_jednorazowo_gdy_duzy_zysk_w_pierwszym_roku():
    # 10 000 straty, zysk 10 000 tylko w pierwszym roku: jednorazowo 0 zł podatku, po połowie 950 zł
    r = w("strata_gieldowa_5_lat_pl", strata=10_000, zyski_w_kolejnych_latach=[10_000, 0])
    assert r["najlepszy_plan"]["jednorazowo_w_roku"] == 2027 and r["mniej_podatku"] == 1900 and r["tylko_po_50_proc"]["podatek_razem"] == 950


def test_darowizny_osobne_limity():
    d = [{"osoba": "Tata", "od_kogo": "rodzic", "kwota": 30_000, "data": "2027-01-10"}, {"osoba": "tata", "od_kogo": "rodzic", "kwota": 10_000, "data": "2027-05-10"}, {"osoba": "mama", "od_kogo": "rodzic", "kwota": 30_000, "data": "2027-05-10"}]
    r = w("plan_darowizn_grupa_zero", darowizny=d)
    # tata: 40 000 ponad 36 120, więc druga darowizna wymaga zgłoszenia; mama mieści się w limicie
    assert [bool(x["termin"]) for x in r["darowizny"]] == [False, True, False] and len(r["terminy"]) == 1
    with pytest.raises(ValueError, match="pokrewieństwa"):
        w("plan_darowizn_grupa_zero", darowizny=[d[0], {**d[1], "od_kogo": "inna_osoba"}])


def test_renta_wdowia():
    # 85% × 4 000 = 3 400; 3 400 + 25% × 2 500 = 4 025; 2 500 + 25% × 3 400 = 3 350
    r = w("renta_wdowia_2027", wlasna_emerytura=2500, emerytura_zmarlej_osoby=4000)
    assert (r["wariant_cala_rodzinna"], r["wariant_cala_wlasna"], r["wiecej_niz_jedno_swiadczenie"]) == (4025, 3350, 625)
    # limit 3 × 1 978,49 = 5 935,47
    assert w("renta_wdowia_2027", wlasna_emerytura=5500, renta_rodzinna=5000)["brutto_mies"] == 5935.47
    r = w("renta_wdowia_2027", wlasna_emerytura=2500, renta_rodzinna=3400, wiek_gdy_zmarl_malzonek=50)
    assert not r["warunki_spelnione"] and r["wiecej_niz_jedno_swiadczenie"] == 0 and "5 lat przed" in r["czego_brakuje"][0]


def test_subkonto_jdg():
    r = w("subkonto_jdg_2027", przychody_miesieczne=[15_000] * 12)
    t = r["miesiace"]
    assert t[0]["vat"] == 3450 and t[0]["zus"] == G(2052.15)
    # po składkach 13 095,34 miesięcznie: 5 × 13 095,34 = 65 476,70 przekracza 60 000 w maju
    assert [p["miesiac"] for p in r["przekroczenia_progow"]] == ["maj"] and r["przekroczenia_progow"][0]["prog"] == 60_000
    # rok zdrowotnej to 12 × składka z drugiego progu: miesiące i dopłata razem
    assert sum(x["zdrowotna"] for x in t) + r["doplata_zdrowotnej_po_roku"] == G(12 * t[-1]["zdrowotna"])
    assert r["odloz_razem"] + r["zostaje_dla_ciebie"] == pytest.approx(12 * 15_000 * 1.23, abs=0.05)


def test_zus_etapy():
    r = w("zus_jdg_etapy_2027")
    assert [(e["od_miesiaca"], e["do_miesiaca"]) for e in r["etapy"]] == [(1, 6), (7, 30), (31, 66)]
    assert r["razem"] == G(24 * 469.85 + 36 * 791) and r["duzy_zus_od_poczatku"] == G(66 * 2052.15)
    assert w("zus_jdg_etapy_2027", praca_dla_bylego_pracodawcy=True)["mniej_dzieki_ulgom"] == 0


def test_straznik_oki():
    # cały rok 25 000 + 75 000 to dokładnie 100 000 zł zwolnienia
    r = w("straznik_oki_25k_100k", oszczednosci_teraz=25_000, inwestycje_teraz=75_000)
    assert r["podatek_za_rok"] == 0 and r["dzis_dolozysz_bez_podatku_do_inwestycji"] == G(0) and r["status"] == "blisko limitu"
    # 200 000 zł inwestycji: 100 000 × 0,85% = 850 zł
    assert w("straznik_oki_25k_100k", inwestycje_teraz=200_000)["podatek_za_rok"] == 850
    # dołożenie wyliczonej kwoty daje średnią równą limitowi
    r = w("straznik_oki_25k_100k", inwestycje_teraz=50_000, data="2027-10-01")
    d = r["dzis_dolozysz_bez_podatku_do_inwestycji"]
    r2 = w("straznik_oki_25k_100k", inwestycje_teraz=50_000 + d, inwestycje_srednio_dotad=50_000, data="2027-10-01")
    assert r2["srednia_inwestycje_na_koniec_roku"] == pytest.approx(100_000, abs=0.05)


def test_oki_prog():
    # bez zwolnienia: przy progu oba konta dają tyle samo
    r = w("oki_czy_belka_prog", aktywa_ze_zwolnieniem=False)
    p = r["prog_zysku_rocznie_proc"]
    q = w("oki_czy_belka_prog", aktywa_ze_zwolnieniem=False, stopa_zwrotu=p)
    assert q["roznica"] == pytest.approx(0, abs=2) and 3 < p < 6
    assert w("oki_czy_belka_prog", kwota=50_000)["prog_zysku_rocznie_proc"] == 0


def test_rolowanie():
    a = dict(kod="EDO", pierwszy_rok_twojej_serii=6, marza_twojej_serii=1.5, inflacja=3)
    r = w("rolowanie_obligacji_mf_prog", **a)
    # po roku 106 zł, opłata 3 zł, podatek 19% z 3 zł = 0,57, na rękę 102,43
    assert r["dzis_na_reke_za_sztuke"] == G(102.43)
    # trzymanie: 106 × 1,045^9 = 157,526; minus 19% od zysku = 146,596
    assert r["trzymasz_do_konca_razem"] == pytest.approx(100 * (106 * 1.045**9 - 0.19 * (106 * 1.045**9 - 100)), abs=0.05)
    q = w("rolowanie_obligacji_mf_prog", **a, nowa_marza=r["marza_nowej_serii_od_ktorej_warto"])
    assert q["roznica_razem"] == pytest.approx(0, abs=1)


def test_symulator_nie_zmienia_prawa():
    przed = json.dumps(R.REGULY, sort_keys=True)
    # kwota wolna 60 000: kwota zmniejszająca 7 200 zamiast 3 600
    assert w("symulator_ustawy_pl", brutto_mies=10_000)["zyskujesz_rocznie"] == 3600
    assert w("symulator_ustawy_pl", projekt="wlasny", kwota_wolna=60_000, brutto_mies=10_000)["zyskujesz_rocznie"] == 3600
    # Belka 15% zamiast 19% z 20 000 zł = 800 zł
    assert w("symulator_ustawy_pl", projekt="belka_15", brutto_mies=0, zysk_z_gieldy=20_000)["zyskujesz_rocznie"] == 800
    assert json.dumps(R.REGULY, sort_keys=True) == przed
    for p in V.PROJEKTY:
        d = N.FUNKCJE["symulator_ustawy_pl"]({"projekt": p["id"], "przychod_firmy_mies": 20_000, "zysk_z_gieldy": 50_000, "oki_inwestycje": 140_000, "oki_oszczednosci": 40_000})
        assert d["wynik"]["status"] == V.SYMULACJA == "SYMULACJA PROJEKTU - NIE OBOWIĄZUJĄCE PRAWO!" and "nie druki sejmowe" in json.dumps(d["zalozenia"] if "zalozenia" in d else d, ensure_ascii=False)


def test_kredyt_i_raty():
    # 3 000 zł w 10 ratach po 330 zł: koszt 300 zł
    assert w("rrso_raty_pl", kwota=3000, rata=330)["koszt_zl"] == 300
    # nadpłata 50 000 w 12. miesiącu: najwyżej 3% = 1 500 zł; po 3 latach 0
    a = dict(kwota=400_000, oprocentowanie=7, nadplata=50_000)
    assert w("wczesniejsza_splata_rekompensata_pl", **a)["rekompensata_najwyzej"] == 1500
    assert w("wczesniejsza_splata_rekompensata_pl", **a, miesiecy_od_umowy=37)["rekompensata_najwyzej"] == 0


def test_cel():
    # bez zysku i inflacji: 12 000 zł w rok = 1 000 zł miesięcznie
    assert w("cel_oszczedzania_pl", cel=12_000, lata=1, stopa_zwrotu=0, inflacja=0, oplata_roczna=0)["wplata_mies"] == G(1000)
    assert w("cel_oszczedzania_pl", cel=1000, masz_teraz=50_000)["wplata_mies"] == 0


def test_badania():
    ids = [b["id"] for b in V.BADANIA]
    assert len(ids) == len(set(ids)) == 20
    for b in V.BADANIA:
        assert b["wnioski"] and b["ograniczenia"] and b["liczby"] and b["strona"].startswith("https://policzfinanse.pl/")
        assert w("wyniki_badan_polska", badanie=b["id"])["id"] == b["id"]
    for pytanie, id_ in (("ile wypłacać na emeryturze", "regula_wyplat"), ("czekać na krach", "timing_vs_dca"), ("czy zabezpieczać dolara", "waluta"), ("IKE czy IKZE", "mapa_podatkow"), ("co chroni przed inflacją", "ochrona_przed_inflacja"), ("elektryk czy benzyna", "auto_6_klas"), ("stała czy zmienna stopa", "stala_vs_zmienna"), ("dywidendy czy etf acc", "dywidendy_vs_acc"), ("kredyt we frankach", "frankowicze"), ("b2b czy etat, kto płaci więcej podatków", "klin_podatkowy"), ("gdzie trzymać ike", "ike_gdzie_trzymac")):
        assert w("wyniki_badan_polska", pytanie=pytanie)["id"] == id_
    with pytest.raises(ValueError, match="nie mam badania"):
        w("wyniki_badan_polska", pytanie="kosmos")


@pytest.mark.parametrize("nazwa,args,tekst", [
    ("symulacja_monte_carlo_portfela_pl", {"akcje_proc": 80, "kapital_start": 1}, "razem 100%"), ("backtest_portfela_pln_1995_2026", {}, "kapital_start"),
    ("backtest_portfela_pln_1995_2026", {"wplata_mies": 1, "wyplata_mies": 1}, "nie oba"), ("symulator_ustawy_pl", {"projekt": "wlasny"}, "co najmniej jedno"),
    ("stala_prawna_pl", {"szukaj": "kosmos"}, "Dostępne nazwy"), ("rrso_raty_pl", {"kwota": 1000, "rata": 10}, "suma rat"), ("wyplata_przed_czasem_ike_ikze_ppk", {}, "podaj"),
    ("renta_wdowia_2027", {"wlasna_emerytura": 1}, "renta_rodzinna"), ("straznik_oki_25k_100k", {"data": "2026-12-31"}, "1 stycznia 2027")])
def test_bledy_po_polsku(nazwa, args, tekst):
    with pytest.raises(ValueError, match=tekst):
        N.FUNKCJE[nazwa](args)


def test_dane_bez_nazw_funduszy_i_listy_ostrzezen():
    import re
    from pathlib import Path
    for p in (Path(V.__file__).parent / "dane").glob("*.json"):
        t = p.read_text(encoding="utf-8")
        nazwy = set(re.findall(r"\b([A-ZŁŚŻ][\w]+) TFI\b", t)) - {"AgioFunds"}      # zarządza ETF-ami z publicznej listy KID, nie funduszem z rankingu opłat
        assert not nazwy and not re.search(r"pkotfi|/tfi/|ostrzeże\w+ KNF", t), (p.name, nazwy)
