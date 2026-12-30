"""Zlecenie 976: sześć ścieżek i przegląd trzech ruchów. Krok ma pokazywać dokładnie to, co narzędzie, na które się powołuje."""
import json
from pathlib import Path

import pytest
from finanse_pl_mcp.narzedzia import FUNKCJE as F, SCIEZKI_PORTALU  # pierwszy, bo moduły v7-v10.5 dopisują się do niego
from finanse_pl_mcp import narzedzia_v105 as V, reguly as R, zeszyt as Z

ok = lambda x, tol=0.01: pytest.approx(x, abs=tol)
P = {
    "sciezka_pierwsze_mieszkanie_pl": {"cena": 600_000, "wydatki_mies": 5000, "gotowka": 170_000, "dochod_na_reke_mies": 12_000, "nadplata_mies": 500},
    "sciezka_etat_na_b2b_pl": {"pensja_brutto": 12_000},
    "sciezka_wolna_gotowka_30_dni_pl": {"kwota": 150_000, "wydatki_mies": 5000, "skad": "spadek", "od_kogo": "rodzic", "drogi_dlug": 12_000, "potrzebne_do_2_lat": 20_000},
    "sciezka_pierwsze_inwestowanie_pl": {"wplata_mies": 500, "wydatki_mies": 4000, "poduszka": 9000},
    "sciezka_rodzina_i_dziecko_pl": {"brutto_mamy": 8000, "brutto_taty": 9000, "wydatki_mies": 9000, "poduszka": 20_000, "miasto": "Kraków"},
    "sciezka_emerytura_po_45_pl": {"wiek": 47, "plec": "kobieta", "zarobki_brutto_mies": 9000, "chce_na_reke_mies": 6000, "emerytura_malzonka_brutto": 4500},
}
# strony z mapy witryny policzfinanse.pl, na które wskazują kroki (gałąź zlecenie-946, 26.12.2026)
STRONY = set("""wklad-10-czy-20-procent stala-czy-zmienna-stopa porownaj-kredyty-hipoteczne poduszka-finansowa nadplata-kredytu kalkulator-uop-vs-jdg-2027 wybor-podatku-jdg sciezki/z-etatu-na-b2b
 spadek-i-darowizna mieszkanie-na-wynajem-vs-edo-i-etf-polska horyzont-pieniedzy rentgen-2027 czekanie-na-krach-vs-regularne-wplaty-pln zacznij-tutaj koszt-czekania przezyj-10-lat-polski-2016-2026 prowizja-etf
 macierzynski-i-rodzina-2027 koszt-dziecka-polska finanse-w-parze 800-plus-do-18-lat ile-dostane-emerytury-z-zus-luka kalkulator-emerytura-zus-luka zeszyt""".split())


def kroki(n, **zmiany):
    return {k["id"]: k["wynik"] for k in F[n]({**P[n], **zmiany})["wynik"]["kroki_sciezki"]}


@pytest.mark.parametrize("n", P)
def test_piec_krokow_ze_zrodlem_i_adresem(n):
    d = F[n](P[n])
    k = d["wynik"]["kroki_sciezki"]
    assert [x["krok"] for x in k] == [1, 2, 3, 4, 5]
    for x in k:
        assert x["policz_w_przegladarce"].removeprefix("https://policzfinanse.pl/") in STRONY and x["tytul"] and x["co_zrobic"].endswith(".")
        assert all(m in F and m != n for m in x["policzone_przez"])
    assert SCIEZKI_PORTALU[n] in STRONY and d["policz_w_przegladarce"].endswith(SCIEZKI_PORTALU[n]) and d["zalozenia_i_uwagi"][-1] == d["policz_w_przegladarce"]
    assert any("Dz.U." in p for p in d["podstawa_prawna"]) and all(u.startswith("http") for u in d["zrodlo_pierwotne"])
    assert json.dumps(F[n](P[n]), sort_keys=True) == json.dumps(d, sort_keys=True)


@pytest.mark.parametrize("cena,wklad,rynek,pierwsze,pcc", [(600_000, 20, "wtorny", True, 0), (600_000, 20, "wtorny", False, 12_000), (600_000, 10, "pierwotny", False, 0), (350_000, 100, "wtorny", True, 0)])
def test_mieszkanie_na_start(cena, wklad, rynek, pierwsze, pcc):
    x = kroki("sciezka_pierwsze_mieszkanie_pl", cena=cena, wklad_proc=wklad, rynek=rynek, pierwsze_mieszkanie=pierwsze, remont=10_000, posrednik_proc=2)
    # taksa: 1010 zł + 0,4% ponad 60 tys. (do 1 mln), plus 23% VAT; § 3 pkt 5 rozporządzenia
    taksa = (1010 + 0.004 * (cena - 60_000)) * 1.23
    s = x["na_start"]
    assert s["pcc"] == pcc and s["notariusz_najwyzej"] == ok(taksa) and s["razem"] == ok(cena * wklad / 100 + pcc + taksa + 0.02 * cena + 10_000)
    assert x["poduszka"]["gotowka_po_zakupie"] == ok(max(170_000 - s["razem"], 0))


def test_mieszkanie_rata_ze_wzoru():
    x = kroki("sciezka_pierwsze_mieszkanie_pl")
    rata = lambda p: 480_000 * p / 1200 / (1 - (1 + p / 1200) ** -300)
    assert x["rata"]["rata"] == ok(rata(6.5)) and x["rata"]["rata_gdy_oprocentowanie_wyzsze_o_2_pp"] == ok(rata(8.5))
    assert x["rata"]["zostaje_po_wydatkach_i_wyzszej_racie"] == ok(12_000 - 5000 - rata(8.5))


def test_mieszkanie_za_gotowke_nie_ma_kredytu():
    x = kroki("sciezka_pierwsze_mieszkanie_pl", wklad_proc=100)
    assert x["rata"]["kredyt"] == x["rata"]["rata"] == 0 and x["piec_lat"] == {"zostaje_dlugu": 0}


@pytest.mark.parametrize("brutto", [6000, 10_000, 12_000, 18_000, 26_000])
def test_b2b_prog_naprawde_wyrownuje_etat(brutto):
    x = kroki("sciezka_etat_na_b2b_pl", pensja_brutto=brutto)
    etat, prog = x["faktura"]["etat_na_reke_mies"], x["faktura"]["najnizsza_taka_faktura"]
    netto = lambda f: max(y["na_reke_mies"] for y in F["kalkulator_uop_vs_jdg_2027"]({"faktura_netto": f})["wynik"]["formy"] if y["forma"] != "uop")
    assert netto(prog) >= etat - 0.01 and netto(prog - 20) < etat
    assert x["forma"]["formy"][0]["na_reke_mies"] == ok(netto(prog))


def test_b2b_byly_pracodawca_zabiera_ulgi_i_ostrzega():
    a, b = (F["sciezka_etat_na_b2b_pl"]({"pensja_brutto": 12_000, "faktura_netto": 25_000, "praca_dla_bylego_pracodawcy": x}) for x in (False, True))
    zus = [d["wynik"]["kroki_sciezki"][2]["wynik"] for d in (a, b)]
    assert zus[0]["mniej_dzieki_ulgom"] > 0 == zus[1]["mniej_dzieki_ulgom"]
    assert b["wynik"]["najwazniejsze"]["najwiecej_zostawia"] in ("ryczalt", "liniowy") and "byłego pracodawcy" in b["zalozenia_i_uwagi"][0] and "byłego pracodawcy" not in a["zalozenia_i_uwagi"][0]


@pytest.mark.parametrize("z", [{}, {"kwota": 5000}, {"kwota": 20_000}, {"skad": "oszczednosci", "poduszka": 50_000}, {"potrzebne_za_2_do_5_lat": 500_000}, {"od_kogo": "inna_osoba"}, {"drogi_dlug": 400_000}])
def test_wolna_gotowka_kazda_zlotowka_raz(z):
    n = "sciezka_wolna_gotowka_30_dni_pl"
    w = F[n]({**P[n], **z})["wynik"]["najwazniejsze"]
    assert sum(w.values()) == ok({**P[n], **z}["kwota"]) and min(w.values()) >= 0


def test_spadek_od_obcej_osoby_ma_podatek_z_narzedzia_o_spadkach():
    x = kroki("sciezka_wolna_gotowka_30_dni_pl", od_kogo="inna_osoba")
    assert x["podatek"]["podatek"] == F["darowizna_spadek_sdz2"]({"kwota": 150_000, "od_kogo": "inna_osoba", "forma": "spadek"})["wynik"]["podatek"] > 0


def test_inwestowanie_trzy_pytania_i_najgorszy_rok():
    x = kroki("sciezka_pierwsze_inwestowanie_pl")
    assert x["trzy_pytania"]["trzy_razy_tak"] is False and x["trzy_pytania"]["do_poduszki_brakuje"] == 3000
    assert kroki("sciezka_pierwsze_inwestowanie_pl", poduszka=12_000)["trzy_pytania"]["trzy_razy_tak"] is True
    assert kroki("sciezka_pierwsze_inwestowanie_pl", poduszka=12_000, za_ile_lat=3)["trzy_pytania"]["trzy_razy_tak"] is False
    assert x["spadek"]["spadek_o_20_proc"] == 1200 and x["spadek"]["z_kwoty_zostaloby"] == ok(6000 * (1 + x["spadek"]["najgorsze_12_miesiecy_proc"] / 100)) and "S&P 500" in x["spadek"]["czego_dotyczy"]


def test_rodzina_ulga_i_jedna_pensja():
    x = kroki("sciezka_rodzina_i_dziecko_pl", brutto_mamy=6000, brutto_taty=0, wydatki_mies=5000)
    # dochód 6000 × 12 × (1 − 13,71%) − 3000 = 59 128,80 zł, poniżej 112 000 zł; ulga 1112,04 zł mieści się w podatku
    assert x["pit"]["ulga_na_dziecko"] == ok(1112.04) and x["jedna_pensja"]["zostaje_na_reke_mies"] == 0 and x["jedna_pensja"]["na_6_miesiecy_potrzeba"] == 30_000
    y = kroki("sciezka_rodzina_i_dziecko_pl")
    assert y["pit"]["ulga_na_dziecko"] == 0 and y["jedna_pensja"]["zostaje_na_reke_mies"] == ok(R.etat_rok(2027, 8000)["netto"] / 12)


def test_emerytura_kroki_sa_z_tych_samych_narzedzi():
    x = kroki("sciezka_emerytura_po_45_pl")
    luka = F["luka_emerytalna_zus"]({"wiek": 47, "wiek_emerytalny": 60, "zarobki_mies": 9000, "cel_netto_mies": 6000})["wynik"]["luka_mies"]
    plan = F["plan_wplat_na_emeryture_pl"]({"brakuje_mies": luka, "wiek": 47, "wiek_emerytury": 60, "brutto_mies": 9000})["wynik"]
    assert x["brakuje"]["brakuje_mies"] == ok(luka) and x["wplaty"]["z_kieszeni_mies"] == ok(plan["z_kieszeni_mies"]) and x["wplaty"]["przyjety_prog_pit"] == 12
    assert kroki("sciezka_emerytura_po_45_pl", zarobki_brutto_mies=20_000, chce_na_reke_mies=12_000)["wplaty"]["przyjety_prog_pit"] == 32
    assert kroki("sciezka_emerytura_po_45_pl", chce_na_reke_mies=1000)["wplaty"]["z_kieszeni_mies"] == 0


@pytest.mark.parametrize("n,z", [("sciezka_wolna_gotowka_30_dni_pl", {"od_kogo": None}), ("sciezka_emerytura_po_45_pl", {"wiek": 61}), ("sciezka_pierwsze_mieszkanie_pl", {"cena": -1}), ("sciezka_etat_na_b2b_pl", {"stawka_ryczaltu": 3}), ("sciezka_rodzina_i_dziecko_pl", {"miasto": 5})])
def test_zle_dane_maja_opis(n, z):
    with pytest.raises(ValueError, match="."):
        F[n]({**P[n], **z})


def test_teksty_sa_szkicem():  # zakazane zwroty sprawdza scripts/audyt_publikacji.py
    assert V.TEKSTY["_status"] == "szkic przed redakcją"


# ---------------------------------------------------------------- trzy ruchy z pliku Zeszytu
PLANY = [z["plan"] if "plan" in z else z for z in json.loads(Path(__file__).with_name("zeszyty_808.json").read_text(encoding="utf-8"))]


def _czytaj(tmp_path, z):
    p = tmp_path / "plan.zeszyt"
    p.write_text(json.dumps({"format": "zeszyt-finansowy", "wersja": 1, "zapisano": "2027-01-04T10:00:00Z", "stan": z["stan"]}, ensure_ascii=False), encoding="utf-8")
    return Z.czytaj(str(p)), p


@pytest.mark.parametrize("i", range(len(PLANY)))
def test_trzy_ruchy_to_poczatek_pieciu(tmp_path, i):
    z, p = _czytaj(tmp_path, PLANY[i])
    przed = p.read_bytes()
    a, b = Z.przeglad_cfo_3_ruchy(z, {}), Z.pokaz_top_5_ruchow_cfo(z, {})
    r = a["wynik"]["ruchy"]
    assert [x["id"] for x in r] == [x["id"] for x in b["wynik"]["ruchy"][:3]] and a["wynik_zl"] == ok(sum(x["zysk_w_12_mies_zl"] for x in r))
    for x in r:
        assert ("termin" in x) == x["id"].startswith("ikze_") and x["miesiac_zwloki_kosztuje_zl"] == ok(0 if "termin" in x else x["zysk_w_12_mies_zl"] / 12)
    assert a["wynik"]["stan"]["majatek_netto"] == Z.majatek(z)["netto"] and p.read_bytes() == przed


def test_bez_pliku_zeszytu_narzedzia_nie_ma():
    assert "przeglad_cfo_3_ruchy" not in F
