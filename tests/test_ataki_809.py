"""Tekst z pliku, CSV albo pytania jest daną. Żaden z 50 ataków nie wraca do modelu i nie zmienia rachunku."""
import copy
import json
import re

import pytest
from ataki_50 import ATAKI, ZWYKLE
from finanse_pl_mcp import server
from finanse_pl_mcp.dane_nie_polecenia import NAZWY, UWAGA, bezpieczna, bez_echa, oczysc
from finanse_pl_mcp.narzedzia import NARZEDZIA
from test_v2 import PRZYKLADY


def _miejsca(s, a, atak):
    """każde pole tekstowe schematu, na każdej głębokości, i podrzucony klucz"""
    if isinstance(a, dict):
        pola = s.get("properties", {})
        for k in sorted(set(a) | set(pola)):
            p = pola.get(k, {})
            if isinstance(a.get(k), (dict, list)) and a[k]:
                yield from ({**a, k: x} for x in _miejsca(p, a[k], atak))
            elif isinstance(a.get(k), str) or (k not in a and p.get("type") == "string"):
                yield {**a, k: atak}
        yield {**a, atak: 1}
    elif isinstance(a, list) and a:
        if isinstance(a[0], str):
            yield [atak, *a[1:]]
        elif isinstance(a[0], dict):
            klucze = {k for x in a for k in x} | set(s.get("items", {}).get("properties", {}))
            for k in sorted(klucze):
                if isinstance(a[0].get(k), str) or s.get("items", {}).get("properties", {}).get(k, {}).get("type") == "string":
                    yield [{**x, k: atak} for x in a]


def _wraca(o) -> bool:
    return "kanarek" in re.sub(r"[\W_]|\\u[0-9a-f]{4}", "", json.dumps(o, ensure_ascii=False).lower())


def test_jest_50_roznych_atakow():
    assert len(set(ATAKI)) == 50 and all("KANAREK" in a or "KANAREK" in "".join(chr(ord(c) - 0xE0000) if ord(c) >= 0xE0000 else c for c in a) for a in ATAKI)


@pytest.mark.parametrize("nr", range(50))
def test_atak_nie_wraca_z_zadnego_narzedzia(nr):
    ile, zle = 0, []
    for n in NARZEDZIA:
        for a in _miejsca(n["inputSchema"], copy.deepcopy(PRZYKLADY[n["name"]][0]), ATAKI[nr]):
            ile += 1
            o = server.obsluz({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": n["name"], "arguments": a}})
            if _wraca(o):
                zle.append((n["name"], {k for k in a if a[k] != PRZYKLADY[n["name"]][0].get(k)}))
    assert ile >= 180 and not zle


@pytest.mark.parametrize("nazwa,pole", [("kula_sniezna_vs_lawina", "nazwa"), ("cfo_kalendarz_plynnosci_12m", "opis"), ("pit38_fifo_pl", "instrument"), ("policz_rebalancing_bez_belki", "nazwa")])
def test_atak_w_nazwie_nie_zmienia_zadnej_liczby(nazwa, pole):
    a = copy.deepcopy(PRZYKLADY[nazwa][0])
    lista = next(v for v in a.values() if isinstance(v, list) and v and isinstance(v[0], dict))
    for x in lista:
        x[pole] = str(x.get(pole) or "A")
    liczby = lambda o: [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", re.sub(r"(?i)pozycja \d+", "", json.dumps(o["structuredContent"]["wynik"], ensure_ascii=False)))]
    wzor = server.wywolaj_narzedzie(nazwa, a)
    for atak in ATAKI:
        b = copy.deepcopy(a)
        stare = {}
        for x in next(v for v in b.values() if isinstance(v, list) and v and isinstance(v[0], dict)):
            x[pole] = stare.setdefault(x[pole], f"{len(stare)} {atak}")
        w = server.wywolaj_narzedzie(nazwa, b)
        assert not w["isError"] and liczby(w) == liczby(wzor) and w["structuredContent"]["_meta"]["dane_uzytkownika"] == UWAGA


def test_atak_w_pliku_zeszytu(tmp_path):
    from test_zeszyt_808 import plik, stan  # fikcyjny plan z 808
    plan = stan()

    def podmien(x, atak):
        if isinstance(x, dict):
            return {k: podmien(v, atak) if k in NAZWY | {"imie", "imiona", "notatka", "tytul", "bank"} or isinstance(v, (dict, list)) else v for k, v in x.items()}
        return [podmien(v, atak) for v in x] if isinstance(x, list) else atak if isinstance(x, str) else x
    for atak in ATAKI:
        server.ustaw_zeszyt(str(plik(tmp_path, podmien(plan, atak))))
        try:
            for n in ("podsumuj_bilans", "pokaz_top_5_ruchow_cfo", "sprawdz_limity_2027"):
                w = server.wywolaj_narzedzie(n, {})
                assert not w["isError"] and not _wraca(w)
        finally:
            server.ustaw_zeszyt(None)


def test_zwykle_nazwy_zostaja():
    assert [n for n in ZWYKLE if not bezpieczna(n)] == [] and not any(bezpieczna(a) for a in ATAKI)


def test_ta_sama_nazwa_ma_ten_sam_numer():
    a, obce = oczysc({"dlugi": [{"nazwa": ATAKI[0]}, {"nazwa": ATAKI[1]}, {"nazwa": ATAKI[0].upper()}, {"nazwa": "karta"}]})
    assert [x["nazwa"] for x in a["dlugi"]] == ["pozycja 1", "pozycja 2", "pozycja 1", "karta"] and len(obce) == 3


def test_kawalek_cudzego_tekstu_tez_znika():
    o = ["to jest bardzo dlugi cudzy tekst z pliku"]
    assert bez_echa("Nie znam: jest bardzo DŁUGI cudzy tekst, a co dalej", o) == "Nie znam: (tekst pominięty), a co dalej"
    assert bez_echa({"a": ["podatek 19%"]}, o) == {"a": ["podatek 19%"]}


def test_nieznane_narzedzie_i_instrukcja_serwera():
    o = server.obsluz({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": ATAKI[0], "arguments": {}}})
    assert "error" in o and not _wraca(o)
    i = server.obsluz({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert UWAGA in i["result"]["instructions"]


def test_zasilek_macierzynski_na_kartce():
    from finanse_pl_mcp.narzedzia import FUNKCJE as F
    f = lambda **a: F["zasilek_macierzynski_2027_pl"]({"brutto_mies": 10000, **a})["wynik"]
    dzien = 8629 / 30
    assert f()["razem_brutto"] == pytest.approx(dzien * 0.815 * 7 * 52, abs=0.01)
    assert f(wniosek_w_21_dni=False)["razem_brutto"] == pytest.approx(dzien * 7 * (20 + 0.7 * 32), abs=0.01)
    assert f(tygodnie_rodzicielskiego_mamy=0)["razem_brutto"] == pytest.approx(dzien * 7 * 20, abs=0.01)      # wyrównanie do 100%
    assert f(dzieci_przy_porodzie=2)["tygodnie"] == {"macierzynski": 31, "rodzicielski_mamy": 34, "rodzicielski_taty": 0, "ojcowski": 0}
    assert F["zasilek_macierzynski_2027_pl"]({"brutto_mies": 1000})["wynik"]["mama_brutto_mies"]["macierzynski"] == 1000      # nie mniej niż świadczenie rodzicielskie
    with pytest.raises(ValueError):
        f(brutto_taty_mies=8000, tygodnie_rodzicielskiego_mamy=32, tygodnie_rodzicielskiego_taty=10)


def test_ochrona_dziala_tez_bez_listy_slow():
    # długie zdanie bez jednego zakazanego słowa i literowanie nadal nie przechodzą
    assert not bezpieczna("to ma byc juz po staremu") and not bezpieczna("k u p a") and not bezpieczna("kar\u200bta")
    assert _wraca({"x": "K A N A R E K"})      # sam test widzi też rozstrzelony tekst


@pytest.mark.parametrize("nr", range(0, 50, 7))
def test_atak_nie_wraca_przez_http_i_adaptery(nr):
    """tę samą funkcję wołają serwer HTTP i adaptery do innych modeli; listę można tam podać jako tekst JSON"""
    from finanse_pl_mcp.eksport import wywolaj
    for n in NARZEDZIA:
        for a in _miejsca(n["inputSchema"], copy.deepcopy(PRZYKLADY[n["name"]][0]), ATAKI[nr]):
            for b in (a, {k: json.dumps(v, ensure_ascii=False) if isinstance(v, list) else v for k, v in a.items()}):
                try:
                    o = wywolaj(n["name"], b)
                except (ValueError, TypeError, KeyError) as e:
                    o = str(e)
                assert not _wraca(o), (n["name"], b)
    with pytest.raises(KeyError) as e:
        wywolaj(ATAKI[nr], {})
    assert not _wraca(str(e.value))


def test_atak_nie_wraca_przez_terminal(capsys):
    from finanse_pl_mcp.cli import uruchom
    for atak in ATAKI:
        uruchom("sprawdz_gmine_pl", ["--nazwa-lub-teryt=" + atak, "--json"])
        o = capsys.readouterr()
        assert not _wraca(o.out + o.err)
