"""Wybór narzędzia, opisy „kiedy użyć” i jednostki (zlecenie 706)."""
import re

import pytest
from eval_tool_routing_200 import PYTANIA, wynik

from finanse_pl_mcp import wybor
from finanse_pl_mcp.narzedzia import FUNKCJE, NARZEDZIA
from finanse_pl_mcp.server import obsluz

OPIS = {n["name"]: n["description"] for n in NARZEDZIA}


def test_200_pytan_i_kazde_narzedzie_dwa_razy():
    assert [p[0] for p in PYTANIA] == list(FUNKCJE) or {p[0] for p in PYTANIA} == set(FUNKCJE)
    pytania = [x for p in PYTANIA for x in p[1:]]
    assert len(pytania) == len(set(pytania)) == 256


def test_pierwsze_narzedzie_trafia_w_98_procentach():
    dobre, ile, zle = wynik()
    assert dobre / ile >= 0.98, zle


@pytest.mark.parametrize("pytanie,narzedzie", [
    ("ile dopłacę w Polsce z dywidendy Apple?", "dywidenda_zagraniczna_wht_pl"),
    ("czy opłaca się zerwać EDO z 2024?", "obligacje_zamiana_starej_serii"),
    ("ile w Warszawie żeby żyć jak za 6000 w Lublinie?", "rownowaznik_pensji_18_miast"),
])
def test_trzy_pytania_ze_zlecenia(pytanie, narzedzie):
    assert wybor.wybierz(pytanie)[0][0] == narzedzie


@pytest.mark.parametrize("p", ["", "   ", "???", "kto wygra mecz", "napisz wiersz o kocie"])
def test_pytanie_nie_na_temat_nie_zgaduje(p):
    assert wybor.wybierz(p) == []


def test_wynik_nie_zalezy_od_kolejnosci_ani_wielkosci_liter():
    for _, a, b in PYTANIA:
        for p in (a, b):
            assert wybor.wybierz(p) == wybor.wybierz(p.upper())


def test_opis_mowi_kiedy_i_wskazuje_istniejacego_sasiada():
    d = wybor.dane()
    assert set(d) == set(FUNKCJE)
    for n, o in OPIS.items():
        assert o.count("Kiedy użyć:") == 1, n
        for inne in d[n]["nie"]:
            assert inne in FUNKCJE and inne != n and f"`{inne}`" in o
    assert len({x["kiedy"] for x in d.values()}) == 128


def test_najblizsze_pary_maja_granice_z_obu_albo_jednej_strony():
    d = wybor.dane()
    pary = [("policz_oki_2027", "oki_czy_belka_prog"), ("kolejnosc_kont_2027", "optymalizuj_kolejnosc_kont"), ("policz_ppk_zostac_czy_wypisac", "ppk_zostac_czy_zwrot_pl"),
            ("luka_emerytalna_zus", "policz_luke_zus"), ("wynajem_vs_etf", "cfo_nieruchomosc_wynajem_vs_etf"), ("pit38_fifo_pl", "pit38_pelny_nbp_d1_pl"),
            ("policz_zamiane_obligacji", "obligacje_zamiana_starej_serii"), ("rolowanie_obligacji_mf_prog", "obligacje_zamiana_starej_serii"),
            ("zerwij_czy_trzymaj_obligacje", "obligacje_zamiana_starej_serii"), ("kolejnosc_wyplat_emerytura_60_90", "cfo_kolejnosc_wyplat_emerytura"),
            ("koszty_tfi_oficjalne_kid", "sprawdz_fundusz_tfi"), ("podatki_pensja_2027", "anatomia_pensji_klin_pl"), ("darowizna_spadek_sdz2", "plan_darowizn_grupa_zero"),
            ("symulacja_monte_carlo_portfela_pl", "backtest_portfela_pln_1995_2026"), ("powiat_finanse_gus", "powiat_porownaj_380")]
    for a, b in pary:
        assert b in d[a]["nie"] or a in d[b]["nie"], (a, b)


def test_kazda_stopa_ma_jednostke():
    ile = 0
    for n in NARZEDZIA:
        for pole, s in n["inputSchema"]["properties"].items():
            if wybor._to_procent(pole, s):
                ile += 1
                assert "W procentach (6.5 = 6,5%)" in s["description"] or "W punktach procentowych" in s["description"], (n["name"], pole)
                d = s.get("default")
                assert d is None or d == 0 or d >= 0.05, (n["name"], pole, d)
            assert not re.search(r"tys\. zł$|w tysiącach", s.get("description", "")), (n["name"], pole)
    assert ile > 100


def _wolaj(nazwa, arg):
    return obsluz({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": nazwa, "arguments": arg}})["result"]


def test_ulamek_zamiast_procentow_jest_odrzucony_z_podpowiedzia():
    dobrze = {"kwota": 400000, "oprocentowanie": 6.5, "miesiecy": 300}
    assert not _wolaj("harmonogram_kredytu_pl", dobrze)["isError"]
    zle = _wolaj("harmonogram_kredytu_pl", {**dobrze, "oprocentowanie": 0.065})
    assert zle["isError"] and "6.5 zamiast 0.065" in zle["content"][0]["text"]
