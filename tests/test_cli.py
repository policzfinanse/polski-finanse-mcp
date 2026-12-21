"""CLI `finanse-pl`: lista, aliasy, parametry ze schematu, --json, błędy, `mcp` jako serwer."""
import json
import os
import pathlib
import subprocess
import sys

import pytest

from finanse_pl_mcp import cli
from finanse_pl_mcp.narzedzia import FUNKCJE, NARZEDZIA


def _uruchom(argv, capsys):
    kod = cli.main(argv)
    out = capsys.readouterr()
    return kod, out.out, out.err


def test_lista_19_narzedzi(capsys):
    kod, out, _ = _uruchom(["lista"], capsys)
    assert kod == 0
    for n in NARZEDZIA:
        assert n["name"] in out
    assert "19 narzędzi" in out


def test_kazde_narzedzie_ma_alias():
    assert set(cli.ALIASY.values()) == set(FUNKCJE)
    assert len(cli.ALIASY) == 19


def test_oki_json_zgodny_z_funkcja(capsys):
    kod, out, _ = _uruchom(["oki", "--srednia-oki100", "150000", "--json"], capsys)
    assert kod == 0
    d = json.loads(out)
    assert d["wynik"]["podatek_2027"]["do_zaplaty_zl"] == 425
    assert d == FUNKCJE["policz_oki_2027"]({"srednia_oki100": 150000.0})


def test_pelna_nazwa_dziala_jak_alias(capsys):
    _, a, _ = _uruchom(["oki", "--srednia-oki100", "150000", "--json"], capsys)
    _, b, _ = _uruchom(["policz_oki_2027", "--srednia-oki100", "150000", "--json"], capsys)
    assert a == b


def test_tekst_ma_wynik_zrodla_i_klauzule(capsys):
    kod, out, _ = _uruchom(["wht", "--brutto", "100", "--kurs", "1", "--stawka-pobrana-pct", "30", "--kraj", "USA"], capsys)
    assert kod == 0
    assert "doplata_pit38_zl: 4" in out
    assert "zrodla:" in out and "klauzula:" in out
    assert "kalkulatory.pages.dev/pit-38-etf-fifo-dywidendy" in out


def test_parametr_json_tablica(capsys):
    kod, out, _ = _uruchom(["kolejnosc", "--kwota", "50000", "--lata", "[10]", "--json"], capsys)
    assert kod == 0
    assert json.loads(out)["wynik"]


def test_brak_wymaganego_parametru_to_blad():
    with pytest.raises(SystemExit) as e:
        cli.main(["obligacje"])
    assert e.value.code == 2


def test_zle_dane_kod_2(capsys):
    kod, _, err = _uruchom(["wht", "--brutto", "100", "--stawka-pobrana-pct", "15", "--kraj", "XX"], capsys)
    assert kod == 2 and "Błąd danych" in err


def test_nieznane_polecenie(capsys):
    kod, _, err = _uruchom(["nie_ma_takiego"], capsys)
    assert kod == 2 and "finanse-pl lista" in err


def test_pomoc_narzedzia(capsys):
    kod, out, _ = _uruchom(["pomoc", "obligacje"], capsys)
    assert kod == 0 and "--kwota" in out and "--horyzont-lata" in out


def test_wersja(capsys):
    from finanse_pl_mcp import __version__
    kod, out, _ = _uruchom(["--version"], capsys)
    assert kod == 0 and __version__ in out


def test_mcp_startuje_serwer_stdio():
    zapytanie = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}) + "\n"
    src = str(pathlib.Path(__file__).resolve().parents[1] / "src")
    env = {**os.environ, "PYTHONPATH": src + os.pathsep + os.environ.get("PYTHONPATH", "")}
    p = subprocess.run([sys.executable, "-m", "finanse_pl_mcp.cli", "mcp"], input=zapytanie, capture_output=True,
                       text=True, encoding="utf-8", timeout=30, env=env)
    assert p.returncode == 0
    assert len(json.loads(p.stdout)["result"]["tools"]) == 19
