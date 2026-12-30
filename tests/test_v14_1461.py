"""Zlecenie 1461: odsetki za zwłokę i terminy 2027 w serwerze, bez danych licencjonowanych."""
import json
import random
import re
from datetime import date, timedelta
from pathlib import Path

import pytest

from finanse_pl_mcp import narzedzia as M
from finanse_pl_mcp import reguly as R

SRC = Path(__file__).resolve().parents[1] / "src/finanse_pl_mcp"
T = json.loads((SRC / "dane/terminy_2027.json").read_text(encoding="utf-8"))
wynik = lambda n, **d: M.FUNKCJE[n](d)["wynik"]
ods = lambda kwota, termin, zaplata, **k: wynik("odsetki_za_zwloke_pl", kwota=kwota, termin=termin, dzien_zaplaty=zaplata, **k)
term = lambda **k: wynik("terminy_finansowe_2027_pl", **k)


def test_odsetki_policzone_na_kartce():
    a = ods(1000, "2027-04-30", "2027-06-29")          # 1000 x 60 x 10,5% / 365 = 17,26
    assert (a["dni_zwloki"], a["odsetki_przed_zaokragleniem"], a["odsetki"], a["razem_do_zaplaty"]) == (60, 17.26, 17, 1017)
    assert ods(1000, "2027-04-30", "2027-06-29", stawka="obnizona")["odsetki"] == 0         # połowa to 8,63 zł, poniżej 8,70 zł
    b = ods(1900, "2027-02-20", "2027-05-23", skladka_zus=True)
    assert b["prawdziwy_ostatni_dzien"] == "2027-02-22" and b["odsetki"] == 0 and b["bez_odsetek_do"] == 49.5
    assert ods(1000, "2027-05-01", "2027-05-04")["dni_zwloki"] == 0


def test_2000_losowych_jak_pakiet_regul():
    los = random.Random(1461)
    for _ in range(2000):
        termin = date(2020, 1, 1) + timedelta(los.randrange(3600))
        zaplata = termin + timedelta(los.randrange(1500))
        zus = los.random() < .3
        kwota, stawka = round(los.uniform(0, 90000), 2), "zwykla" if zus else los.choice(["zwykla", "obnizona", "podwyzszona"])
        a = ods(kwota, termin.isoformat(), zaplata.isoformat(), stawka=stawka, skladka_zus=zus)
        b = R.odsetki_za_zwloke(kwota, termin.isoformat(), zaplata.isoformat(), stawka, zus)
        assert (a["odsetki"], a["dni_zwloki"], a["razem_do_zaplaty"], a["prawdziwy_ostatni_dzien"]) == (b["odsetki"], b["dni"], b["razem"], b["ostatni_dzien"])


def test_47_terminow_zgadza_sie_z_regula_przesuwania():
    assert len(T["terminy"]) == 47 and T["rok"] == 2027
    ile = 0
    for x in T["terminy"]:
        assert x["ostatni_dzien"] >= x["ustawowy_dzien"] and x["podstawa"], x["nazwa"]
        if x["ostatni_dzien"] != x["ustawowy_dzien"]:
            ile += 1
            assert term(dzien_z_ustawy=x["ustawowy_dzien"])["ostatni_dzien"] == x["ostatni_dzien"], x["nazwa"]
        assert date.fromisoformat(x["ostatni_dzien"]).weekday() < 5 or not x["przesuniecie"], x["nazwa"]
    assert ile >= 10
    assert sum(term(dla=k)["ile"] for k in ("kazdy", "firma", "mieszkanie")) == 47 and term(dla="obligacje")["ile"] == 12


def test_filtry():
    luty = term(dla="firma", miesiac=2)["terminy"]
    assert {x["ostatni_dzien"][:7] for x in luty} == {"2027-02"}
    assert all(x["ostatni_dzien"] >= "2027-10-01" for x in term(dla="firma", od_dnia="2027-10-01")["terminy"])
    assert term(dzien_z_ustawy="2027-05-01") | {"status_opisu": 0} == {"ostatni_dzien": "2027-05-04", "dni_pozniej": 3, "powod": "Święto Pracy", "status_opisu": 0}
    assert term(dzien_z_ustawy="2027-04-30")["powod"] == "zwykły dzień roboczy"


@pytest.mark.parametrize("n,d", [
    ("odsetki_za_zwloke_pl", {"kwota": -1, "termin": "2027-01-20", "dzien_zaplaty": "2027-02-20"}), ("odsetki_za_zwloke_pl", {"kwota": 1, "termin": "2019-01-20", "dzien_zaplaty": "2027-02-20"}),
    ("odsetki_za_zwloke_pl", {"kwota": 1, "termin": "2027-02-30", "dzien_zaplaty": "2027-03-20"}), ("odsetki_za_zwloke_pl", {"kwota": 1, "termin": "2027-01-20", "dzien_zaplaty": "2027-02-20", "stawka": "obnizona", "skladka_zus": True}),
    ("terminy_finansowe_2027_pl", {"miesiac": 13}), ("terminy_finansowe_2027_pl", {"dla": "spolka"}), ("terminy_finansowe_2027_pl", {"dzien_z_ustawy": "jutro"})])
def test_zle_dane_daja_blad(n, d):
    with pytest.raises(ValueError):
        M.FUNKCJE[n](d)


def test_teksty_i_przepisy():
    t = (SRC / "narzedzia_v14.py").read_text(encoding="utf-8") + (SRC / "dane/terminy_2027.json").read_text(encoding="utf-8")
    assert "\u2014" not in t and "\u2013" not in t and T["status_opisu"].startswith("szkic przed redakcją")
    for d in ({}, {"dla": "firma"}, {"dla": "mieszkanie"}, {"dla": "obligacje"}, {"dla": "mieszkanie", "miesiac": 12}):
        w = M.FUNKCJE["terminy_finansowe_2027_pl"](d)
        assert w["podstawa_prawna"] != ["Rachunek nie zależy od przepisów."] and all(re.match(r"https://", u) for u in w["zrodlo_pierwotne"]), d
