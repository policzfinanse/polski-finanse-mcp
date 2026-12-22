"""Eksport schematów (OpenAI, Gemini, OpenAPI 3.1), adapter `wywolaj` i serwer HTTP."""
import json
import pathlib
import subprocess
import sys
import threading
import urllib.error
import urllib.request

import pytest

from finanse_pl_mcp import eksport
from finanse_pl_mcp.narzedzia import FUNKCJE, NARZEDZIA

REPO = pathlib.Path(__file__).resolve().parents[1]
NAZWY = [n["name"] for n in NARZEDZIA]


def test_pliki_w_schemas_aktualne():
    p = subprocess.run([sys.executable, str(REPO / "scripts" / "eksportuj_schematy.py"), "--sprawdz"],
                       capture_output=True, text=True)
    assert p.returncode == 0, p.stderr


def test_openai_25_narzedzi_poprawny_json():
    d = json.loads((REPO / "schemas" / "openai_tools.json").read_text(encoding="utf-8"))
    assert [t["function"]["name"] for t in d] == NAZWY
    for t in d:
        assert t["type"] == "function"
        f = t["function"]
        assert 0 < len(f["name"]) <= 64 and f["name"].replace("_", "").isalnum()
        assert f["description"] and f["parameters"]["type"] == "object"


def test_openai_parametry_to_poprawny_json_schema():
    jsonschema = pytest.importorskip("jsonschema")
    for t in eksport.openai_tools():
        jsonschema.Draft202012Validator.check_schema(t["function"]["parameters"])


_GEMINI_TYPY = {"STRING", "NUMBER", "INTEGER", "BOOLEAN", "ARRAY", "OBJECT"}
_GEMINI_POLA = {"type", "description", "enum", "items", "properties", "required"}


def _sprawdz_gemini(s, sciezka):
    assert set(s) <= _GEMINI_POLA, (sciezka, set(s) - _GEMINI_POLA)
    assert s["type"] in _GEMINI_TYPY, sciezka
    if "enum" in s:
        assert s["type"] == "STRING" and all(isinstance(x, str) for x in s["enum"]), sciezka
    if s["type"] == "OBJECT":
        assert s.get("properties"), sciezka
        for k, v in s["properties"].items():
            _sprawdz_gemini(v, f"{sciezka}.{k}")
        assert set(s.get("required", [])) <= set(s["properties"]), sciezka
    if s["type"] == "ARRAY":
        _sprawdz_gemini(s["items"], sciezka + "[]")


def test_gemini_25_deklaracji_w_podzbiorze_openapi():
    d = json.loads((REPO / "schemas" / "gemini_declarations.json").read_text(encoding="utf-8"))
    dekl = d["functionDeclarations"]
    assert [x["name"] for x in dekl] == NAZWY
    for x in dekl:
        assert x["description"]
        _sprawdz_gemini(x["parameters"], x["name"])


def test_openapi_25_sciezek_poprawny_yaml_i_spec():
    yaml = pytest.importorskip("yaml")
    d = yaml.safe_load((REPO / "schemas" / "openapi_3_1.yaml").read_text(encoding="utf-8"))
    assert d == eksport.openapi_3_1()
    assert d["openapi"] == "3.1.0"
    assert sorted(op["post"]["operationId"] for op in d["paths"].values()) == sorted(NAZWY)
    walidator = pytest.importorskip("openapi_spec_validator")
    walidator.validate(d)


def test_yaml_emiter_znaki_specjalne():
    yaml = pytest.importorskip("yaml")
    probka = {"a": "x: y # z", "yes": "no", "200": [1, 2.5, None, True, {}, []], "ł": [{"k": "„cytat”\n2"}], "e": {}}
    assert yaml.safe_load(eksport.do_yaml(probka)) == probka


def test_normalizacja_tekstu_json_jak_z_gemini():
    lista = [{"brutto": 100, "kurs": 1, "stawka_pobrana_pct": 30, "kraj": "USA"}]
    a = eksport.wywolaj("dywidenda_zagraniczna_wht_pl", {"dywidendy": json.dumps(lista)})
    b = FUNKCJE["dywidenda_zagraniczna_wht_pl"]({"dywidendy": lista})
    assert a == b and a["wynik"]["doplata_pit38_zl"] == 4
    with pytest.raises(ValueError):
        eksport.wywolaj("dywidenda_zagraniczna_wht_pl", {"dywidendy": "[nie json"})
    with pytest.raises(KeyError):
        eksport.wywolaj("nie_ma", {})


def test_przyklad_demo_dziala():
    p = subprocess.run([sys.executable, str(REPO / "examples" / "uzycie_python_i_agenci.py")], capture_output=True,
                       text=True, encoding="utf-8")
    assert p.returncode == 0, p.stderr
    assert "425 zł" in p.stdout


@pytest.fixture()
def serwer_http():
    from http.server import ThreadingHTTPServer
    from finanse_pl_mcp.http_serwer import Obsluga
    Obsluga.log_message = lambda *a: None
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Obsluga)
    watek = threading.Thread(target=srv.serve_forever, daemon=True)
    watek.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()
    srv.server_close()


def _post(url, cialo):
    req = urllib.request.Request(url, data=json.dumps(cialo).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def test_http_wywolanie_i_bledy(serwer_http):
    kod, d = _post(serwer_http + "/narzedzia/policz_oki_2027", {"srednia_oki100": 150000})
    assert kod == 200 and d["wynik"]["podatek_2027"]["do_zaplaty_zl"] == 425
    kod, d = _post(serwer_http + "/narzedzia/porownaj_obligacje_skarbowe", {})
    assert kod == 400 and d["blad"]
    kod, d = _post(serwer_http + "/narzedzia/nie_ma", {})
    assert kod == 404
    with urllib.request.urlopen(serwer_http + "/openapi.json", timeout=10) as r:
        assert len(json.loads(r.read())["paths"]) == 25
