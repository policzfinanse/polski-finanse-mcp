"""Zlecenie 808: własny asystent AI czyta plik Zeszytu. Tylko odczyt, zero danych osobowych, liczby jak w Zeszycie.

Plany są zmyślone. `wzorzec` w zeszyty_808.json policzył sam Zeszyt (majatek i limityPary), a nie ten pakiet.
"""
import builtins
import copy
import hashlib
import json
import os
import pathlib
import subprocess
import sys

import pytest

from finanse_pl_mcp import server
from finanse_pl_mcp import zeszyt as Z
from finanse_pl_mcp.narzedzia import FUNKCJE, NARZEDZIA

PLANY = {z["id"]: z for z in json.loads(pathlib.Path(__file__).with_name("zeszyty_808.json").read_text(encoding="utf-8"))}
SEKRETY = ["Zenobia", "Brzęczyszczykiewicz", "PL61109010140000071219812874", "61109010140000071219812874", "85010112345", "zenobia" + "@" + "example.com", "ul. Krótka 7"]


def plik(tmp_path, stan, **x):
    p = tmp_path / "plan.zeszyt"
    p.write_text(json.dumps({"format": "zeszyt-finansowy", "wersja": 1, "zapisano": "2027-01-04T10:00:00Z", "stan": stan, **x}, ensure_ascii=False), encoding="utf-8")
    return p


def stan(id_="dlugi"):
    return copy.deepcopy(PLANY[id_]["stan"])


@pytest.fixture(autouse=True)
def wylacz():
    yield
    server.ustaw_zeszyt(None)


def pytaj(nazwa, **a):
    return server.obsluz({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": nazwa, "arguments": a}})["result"]


# ---------- liczby jak w Zeszycie
@pytest.mark.parametrize("id_", PLANY)
def test_bilans_i_limity_jak_w_zeszycie(tmp_path, id_):
    z, w = Z.czytaj(str(plik(tmp_path, stan(id_)))), PLANY[id_]["wzorzec"]
    m = Z.majatek(z)
    for moje, zeszytu in (("poduszka", "poduszka"), ("inwestycje", "inwestycje"), ("mieszkania", "mieszkania"), ("dlugi", "dlugi")):
        assert m[moje] == pytest.approx(w["majatek"][zeszytu], abs=0.01)
    assert m["netto"] - m["obligacje_skarbowe"] == pytest.approx(w["majatek"]["netto"] - w["majatek"]["obligacje"], abs=0.01)
    for o, x in zip(z["osoby"], w["limity"], strict=True):
        lim = Z.limity(o)
        assert [lim[k]["zostalo"] for k in ("ike", "ikze", "oki_bez_podatku", "oki_czesc_oszczednosciowa")] == pytest.approx([x[k] for k in ("ike", "ikze", "oki", "okiOszcz")], abs=0.01)


@pytest.mark.parametrize("zmiana", [{}, {"poduszka": 90_000}, {"poduszka": 45_000, "dlug": 5000}, {"poduszka": 60_000, "ppk": "nie"}, {"poduszka": 33_000, "brutto": 16_000}, {"poduszka": 25_000, "kredyt": 0.13}])
def test_ruchy_zgodne_z_narzedziem_3_ruchy(tmp_path, zmiana):
    """dwa niezależne algorytmy: tu dzielenie od najwyższej stawki, tam przegląd wszystkich zestawów"""
    s = stan("etat")
    s["plan"]["poduszka"], s["dochod"]["osoby"][0]["ppk"] = zmiana.get("poduszka", 30_000), zmiana.get("ppk", "tak")
    s["dochod"]["osoby"][0]["brutto"], s["kredyty"][0]["oprocentowanie"] = zmiana.get("brutto", 9800), zmiana.get("kredyt", 0.066)
    s["dlugi"]["lista"] = [{"rodzaj": "karta", "saldo": zmiana["dlug"], "oprocentowanie": 0.145, "rata": 100}] if "dlug" in zmiana else []
    z = Z.czytaj(str(plik(tmp_path, s)))
    p = {"brutto_mies": z["osoby"][0]["brutto"], "gotowka": z["poduszka"], "wydatki_mies": z["wydatki"], "saldo_kredytu": z["kredyty"][0]["saldo"], "oprocentowanie_kredytu": z["kredyty"][0]["proc"], "oprocentowanie_konta": 0, "ma_ppk": z["osoby"][0]["ppk"] == "tak"}
    if z["dlugi"]:
        p |= {"drogi_dlug": z["dlugi"][0]["saldo"], "drogi_dlug_proc": z["dlugi"][0]["proc"]}
    trzy, moje = FUNKCJE["cfo_optymalizuj_3_ruchy"]({"profil": p})["wynik"], Z.pokaz_top_5_ruchow_cfo(z, {})["wynik"]
    assert moje["razem_w_12_mies_zl"] >= trzy["razem_w_12_mies_zl"] - 1
    if moje["ile_znalazlem"] <= 3:
        assert moje["razem_w_12_mies_zl"] == pytest.approx(trzy["razem_w_12_mies_zl"], abs=1)


def test_zlotowka_liczona_raz_i_najwyzej_piec(tmp_path):
    s = stan("kowalscy")
    s["plan"]["poduszka"] = 400_000
    s["dlugi"]["lista"] *= 2
    w = Z.pokaz_top_5_ruchow_cfo(Z.czytaj(str(plik(tmp_path, s))), {})["wynik"]
    r = Z.ruchy(Z.czytaj(str(plik(tmp_path, s))))
    assert len(w["ruchy"]) == 5 < w["ile_znalazlem"]
    assert sum(x.get("kwota", 0) for x in r["ruchy"]) + r["zostaje_wolnej_gotowki"] == pytest.approx(r["wolna_gotowka"], abs=0.01)
    assert [x["zysk_w_12_mies_zl"] for x in w["ruchy"]] == sorted((x["zysk_w_12_mies_zl"] for x in w["ruchy"]), reverse=True)


def test_drogi_dlug_obok_ikze_ma_ostrzezenie(tmp_path):
    s = stan("kowalscy")     # karta 14,5% i osoba w drugim progu: sam ranking z 12 miesięcy wybiera IKZE
    u = Z.pokaz_top_5_ruchow_cfo(Z.czytaj(str(plik(tmp_path, s))), {})["zalozenia_i_uwagi"]
    assert any("Dług niespłacony w tym roku dalej zbiera odsetki" in x for x in u)
    s["dlugi"]["lista"] = []
    assert not any("Dług niespłacony w tym roku dalej zbiera odsetki" in x for x in Z.pokaz_top_5_ruchow_cfo(Z.czytaj(str(plik(tmp_path, s))), {})["zalozenia_i_uwagi"])


# ---------- tylko odczyt
WSZYSTKIE = [("podsumuj_bilans", {}), ("pokaz_top_5_ruchow_cfo", {}), ("sprawdz_limity_2027", {}), ("symuluj_zmiane_co_jesli", {"rodzaj": "splac_dlug", "kwota": 1000}), ("symuluj_zmiane_co_jesli", {"rodzaj": "wplac_ikze", "kwota": 1000}), ("symuluj_zmiane_co_jesli", {"rodzaj": "zmien_pensje", "kwota": 9999})]


def test_plik_ma_ten_sam_sha256(tmp_path):
    p = plik(tmp_path, stan())
    przed, czas, sasiedzi = hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns, list(tmp_path.iterdir())
    server.ustaw_zeszyt(str(p))
    for nazwa, a in WSZYSTKIE * 3:
        assert pytaj(nazwa, **a)["isError"] is False
    assert (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns, list(tmp_path.iterdir())) == (przed, czas, sasiedzi)


def test_dziala_na_pliku_tylko_do_odczytu_i_otwiera_tylko_rb(tmp_path, monkeypatch):
    p, tryby, prawdziwe = plik(tmp_path, stan()), [], builtins.open
    p.chmod(0o444)
    monkeypatch.setattr(builtins, "open", lambda s, m="r", *a, **k: (tryby.append((str(s), m)), prawdziwe(s, m, *a, **k))[1])
    server.ustaw_zeszyt(str(p))
    for nazwa, a in WSZYSTKIE:
        assert pytaj(nazwa, **a)["isError"] is False
    assert {m for s, m in tryby if s == str(p)} == {"rb"}
    p.chmod(0o644)


def _zastosuj(d, zmiany):
    for z in zmiany:
        *droga, ost = z["path"].strip("/").split("/")
        x = d
        for k in droga:
            x = x[int(k)] if isinstance(x, list) else x[k]
        if z["op"] == "add":
            assert ost == "-"
            x.append(z["value"])
        else:
            k = int(ost) if isinstance(x, list) else ost
            assert x[k] == z["bylo"]
            x[k] = z["value"]
    return d


@pytest.mark.parametrize("id_,a", [("dlugi", {"rodzaj": "splac_dlug", "numer": 1, "kwota": 3000}), ("etat", {"rodzaj": "nadplac_kredyt", "kwota": 5000}), ("kapital", {"rodzaj": "wplac_ikze", "osoba": 2, "kwota": 6000}), ("rodzina", {"rodzaj": "wplac_ike", "kwota": 7000}),
                                  ("etat", {"rodzaj": "zmien_wydatki", "kwota": 5000}), ("etat", {"rodzaj": "zmien_odkladane", "kwota": 900}), ("czworka", {"rodzaj": "zmien_pensje", "osoba": 2, "kwota": 13_000}), ("rodzina", {"rodzaj": "zapisz_do_ppk"})])
def test_propozycja_wprowadzona_recznie_daje_dokladnie_stan_po(tmp_path, id_, a):
    p = plik(tmp_path, stan(id_))
    w = Z.symuluj_zmiane_co_jesli(Z.czytaj(str(p)), a)["wynik"]
    pr = w["propozycja"]
    assert pr["zapisano"] is False and pr["wymaga_zatwierdzenia"] is True and pr["zmiany"]
    p.write_text(json.dumps(_zastosuj(json.loads(p.read_text(encoding="utf-8")), pr["zmiany"])), encoding="utf-8")
    z = Z.czytaj(str(p))
    m = Z.majatek(z)
    assert (m["netto"], m["dlugi"], z["poduszka"], z["inwestycje"]) == pytest.approx((w["po"]["majatek_netto"], w["po"]["dlugi"], w["po"]["poduszka"], w["po"]["inwestycje"]))
    assert z["odcisk"] != pr["dla_pliku"]


def test_rachunek_reczny(tmp_path):
    s = stan("dlugi")     # karta 11 000 zł na 14,5%, poduszka 11 800 zł
    w = Z.symuluj_zmiane_co_jesli(Z.czytaj(str(plik(tmp_path, s))), {"rodzaj": "splac_dlug", "kwota": 10_000})
    assert w["wynik_zl"] == 1450 and w["wynik"]["przed"]["majatek_netto"] == w["wynik"]["po"]["majatek_netto"]
    assert any("mniej niż 3 miesiące" in u for u in w["zalozenia_i_uwagi"])


@pytest.mark.parametrize("a", [{}, {"rodzaj": "usun_plik"}, {"rodzaj": "splac_dlug"}, {"rodzaj": "splac_dlug", "kwota": -1}, {"rodzaj": "splac_dlug", "kwota": True}, {"rodzaj": "splac_dlug", "kwota": 1e8}, {"rodzaj": "splac_dlug", "kwota": 100, "numer": 9}, {"rodzaj": "wplac_ikze", "kwota": 100, "osoba": 2}, {"rodzaj": "zmien_pensje", "kwota": 0}, {"rodzaj": "splac_dlug", "kwota": 1, "sciezka": "C:/x"}])
def test_zla_zmiana_to_czytelny_blad(tmp_path, a):
    server.ustaw_zeszyt(str(plik(tmp_path, stan())))
    w = pytaj("symuluj_zmiane_co_jesli", **a)
    assert w["isError"] is True and "Traceback" not in w["content"][0]["text"]


def test_limit_ikze_pilnowany(tmp_path):
    s = stan("kapital")
    s["osoby"][0]["wplaconeIkze"] = 12_000
    server.ustaw_zeszyt(str(plik(tmp_path, s)))
    assert "39,60" in pytaj("symuluj_zmiane_co_jesli", rodzaj="wplac_ikze", kwota=100)["content"][0]["text"]


# ---------- prywatność
def _z_sekretami():
    s = stan("kowalscy")
    s["osoby"][0]["imie"], s["osoby"][1]["imie"] = SEKRETY[0], " ".join(SEKRETY[:2])
    s["portfel"]["pozycje"][0].update(nazwa=f"Konto {SEKRETY[2]}", klasa=SEKRETY[0], konto=SEKRETY[3], waluta=SEKRETY[4])
    s["dlugi"]["lista"][0].update(nazwa=SEKRETY[3], rodzaj=SEKRETY[5], id=SEKRETY[4])
    s["plan"]["cele"] = [{"nazwa": SEKRETY[6], "kwota": 1, "rok": 2030, "rodzaj": SEKRETY[0]}]
    s["teczka"], s["pit"], s["notatki"], s["osoby"][0]["forma"] = {"pesel": SEKRETY[4]}, {"transakcje": [{"opis": SEKRETY[6]}]}, SEKRETY, SEKRETY[1]
    return s


@pytest.mark.parametrize("okragle", [False, True])
def test_dane_osobowe_nie_wychodza(tmp_path, okragle):
    p = plik(tmp_path, _z_sekretami(), zapisano=SEKRETY[4])
    server.ustaw_zeszyt(str(p), okragle)
    for nazwa, a in WSZYSTKIE[:5]:
        t = json.dumps(pytaj(nazwa, **a), ensure_ascii=False)
        assert not [x for x in [*SEKRETY, str(tmp_path), "plan.zeszyt"] if x in t]


def test_blad_nie_zdradza_sciezki(tmp_path):
    server.ustaw_zeszyt(str(tmp_path / "Jan Kowalski" / "brak.zeszyt"))
    w = pytaj("podsumuj_bilans")
    assert w["isError"] is True and "Kowalski" not in w["content"][0]["text"]


@pytest.mark.parametrize("tresc,ma_byc", [("{", "ucięty"), ("[]", "nie jest"), ("[" * 100_000, "Zeszytu"), ('{"format":"zeszyt-enc-v1","dane":"x"}', "hasłem"), ('{"format":"zeszyt-finansowy","wersja":1,"stan":{}}', "nie ma planu"), ('{"format":"zeszyt-finansowy","wersja":2,"stan":{"plan":{},"osoby":[]}}', "nowszej")])
def test_zly_plik(tmp_path, tresc, ma_byc):
    p = tmp_path / "x"
    p.write_text(tresc, encoding="utf-8")
    with pytest.raises(ValueError, match=ma_byc):
        Z.czytaj(str(p))


def test_smieci_w_liczbach(tmp_path):
    s = stan("etat")
    s["plan"].update(wydatki="5000", poduszka=float("inf"), odkladane=-5)
    s["kredyty"][0].update(saldo=None, oprocentowanie=99)
    s["osoby"].append("x")
    for f in (Z.podsumuj_bilans, Z.pokaz_top_5_ruchow_cfo, Z.sprawdz_limity_2027):
        json.dumps(f(Z.czytaj(str(plik(tmp_path, s))), {}), allow_nan=False)


def test_waluta_bez_kursu_dostaje_kurs_nbp(tmp_path):
    s = stan("etat")
    s["portfel"]["pozycje"] = [{"klasa": "akcje", "konto": "zwykle", "sztuk": 10, "cena": 100, "waluta": "EUR"}]
    s["portfel"]["kursy"] = {"EUR": None, "USD": None}
    w = Z.podsumuj_bilans(Z.czytaj(str(plik(tmp_path, s))), {})
    assert 3500 < w["wynik"]["inwestycje"] < 5000 and any("kurs NBP" in u for u in w["zalozenia_i_uwagi"])
    s["portfel"]["kursy"]["EUR"] = 4
    assert Z.czytaj(str(plik(tmp_path, s)))["inwestycje"] == 4000


def test_zaokraglanie(tmp_path):
    s = stan("dlugi")
    s["plan"].update(poduszka=11_837.41, wydatki=5123)
    server.ustaw_zeszyt(str(plik(tmp_path, s)), True)
    w = pytaj("podsumuj_bilans")
    assert w["structuredContent"]["wynik"]["poduszka"] == 12_000 and "11837" not in w["content"][0]["text"] and "5123" not in w["content"][0]["text"]


# ---------- serwer
def test_domyslnie_wylaczone_i_nie_ma_w_http():
    assert not {n["name"] for n in Z.NARZEDZIA_ZESZYTU} & ({n["name"] for n in NARZEDZIA} | set(FUNKCJE))
    assert len(server.obsluz({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})["result"]["tools"]) == len(NARZEDZIA)
    assert server.obsluz({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "podsumuj_bilans"}})["error"]["code"] == -32602


def test_prawdziwy_proces(tmp_path):
    p = plik(tmp_path, stan("rodzina"))
    pyt = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "podsumuj_bilans", "arguments": {}}}]
    for start in (["-m", "finanse_pl_mcp"], ["-m", "finanse_pl_mcp.cli", "mcp"]):
        o = subprocess.run([sys.executable, *start, "--zeszyt-file", str(p)], input="\n".join(map(json.dumps, pyt)), capture_output=True, text=True, encoding="utf-8", timeout=60,
                           env={**os.environ, "PYTHONUTF8": "1", "PYTHONPATH": str(pathlib.Path(server.__file__).parents[1])})
        a, b, c = map(json.loads, o.stdout.splitlines())
        assert "podsumuj_bilans" in a["result"]["instructions"] and len(b["result"]["tools"]) == len(NARZEDZIA) + 5 and c["result"]["structuredContent"]["wynik"]["netto"] == 123_000
        assert all(t["annotations"]["readOnlyHint"] for t in b["result"]["tools"][-4:]) and str(p) not in o.stdout + o.stderr


def test_kazda_odpowiedz_mowi_kto_widzi_kwoty(tmp_path):
    server.ustaw_zeszyt(str(plik(tmp_path, stan())))
    for nazwa, a in WSZYSTKIE:
        d = pytaj(nazwa, **a)["structuredContent"]
        assert Z.DO_DOSTAWCY in d["zalozenia_i_uwagi"] and d["klauzula"] and "\u2014" not in json.dumps(d, ensure_ascii=False)


def test_etat_i_firma_razem_maja_wyzszy_limit_ikze_w_zwrocie(tmp_path):
    s = stan("etat")
    s["osoby"][0]["firma"] = True
    s["dochod"]["osoby"][0]["brutto"] = 20_000
    o = Z.czytaj(str(plik(tmp_path, s)))["osoby"][0]
    assert Z.ulga_ikze(o, 18_059.40) > Z.ulga_ikze(o, 12_039.60) > 3800
