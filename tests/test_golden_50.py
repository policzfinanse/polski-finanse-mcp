"""50 podchwytliwych pytań 2027 (evals/): wzorce niezależne od serwera, wynik 50/50, ocena modeli i porządek w opisach narzędzi."""
import ast
import json
import re
import sys
import threading
import types
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

from finanse_pl_mcp import obligacje, reguly
from finanse_pl_mcp.server import NARZEDZIA, wywolaj_narzedzie

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "evals"))
import run_benchmark as B  # noqa: E402
import wzorce_niezalezne as W  # noqa: E402

DANE = json.loads(B.PLIK.read_text(encoding="utf-8"))
PYTANIA = DANE["pytania"]


class _Bezposrednio:
    def narzedzie(self, nazwa, argumenty):
        w = wywolaj_narzedzie(nazwa, argumenty)
        assert not w.get("isError"), w["content"]
        return w["structuredContent"]["wynik"]


def test_piec_dzialow_po_dziesiec_i_zrodla():
    assert len(PYTANIA) == len({p["id"] for p in PYTANIA}) == len({p["pytanie"] for p in PYTANIA}) == 50
    for d in DANE["dzialy"]:
        assert sum(p["id"].startswith(d) for p in PYTANIA) == 10
    for p in PYTANIA:
        assert p["pulapka"] and p["zrodla"] and all(z["akt"] and z["przepis"] and z["url"].startswith("https://") for z in p["zrodla"])
        assert p["tolerancja"] <= 0.01


@pytest.mark.parametrize("p", PYTANIA, ids=lambda p: p["id"])
def test_wzorzec_z_przepisow_i_wynik_narzedzia(p):
    assert p["wzorzec"] == W.wzorzec(p["id"])
    assert B.dobrze(p, B.z_narzedzia(p, _Bezposrednio()))


def test_wzorce_nie_korzystaja_z_serwera():
    drzewo = ast.parse((REPO / "evals" / "wzorce_niezalezne.py").read_text(encoding="utf-8"))
    moduly = {a.name for n in ast.walk(drzewo) if isinstance(n, ast.Import) for a in n.names} | {n.module for n in ast.walk(drzewo) if isinstance(n, ast.ImportFrom)}
    assert moduly == {"__future__", "json", "sys", "decimal", "pathlib"}


def test_offline_przez_prawdziwy_serwer(tmp_path, capsys):
    assert B.main(["--offline", "--tabela", "--zapisz", str(tmp_path / "w.json")]) == 0
    assert "**50/50**" in capsys.readouterr().out
    assert json.loads((tmp_path / "w.json").read_text(encoding="utf-8"))["dobre"] == 50


@pytest.mark.parametrize("tekst,x", [("42 138,60 zł", 42138.6), ("42138.6", 42138.6), ("−106,89", -106.89), ("1.234,56", 1234.56), ("1,234.56", 1234.56),
                                     ("10\u00a0190,35", 10190.35), ("0", 0), ("około 79 miesięcy", 79), ("nie wiem", None), ("1 445", 1445), ("4,4737%", 4.4737)])
def test_czytanie_liczb(tekst, x):
    assert B.liczba(tekst) == x


def test_odpowiedzi_z_pliku_zle_i_brak(tmp_path, capsys):
    dobre = {p["id"]: str(p["wzorzec"]).replace(".", ",") for p in PYTANIA}
    f = tmp_path / "o.json"
    f.write_text(json.dumps(dobre), encoding="utf-8")
    assert B.main(["--odpowiedzi", str(f)]) == 0
    dobre["OKI-01"] = "Liczę tak: 1020 zł.\nWYNIK: 1020"
    dobre["OKI-02"] = "Rachunek: 639, a potem\n**WYNIK: 638**"
    del dobre["PRA-10"]
    f.write_text(json.dumps(dobre), encoding="utf-8")
    assert B.main(["--odpowiedzi", str(f)]) == 1
    out = capsys.readouterr().out
    assert "48/50" in out and "ŹLE OKI-01" in out and "ŹLE PRA-10" in out and "ŹLE OKI-02" not in out


def _pytanie_z(tekst):
    return next(p for p in PYTANIA if p["pytanie"] in tekst)


def test_tryb_claude_przez_sdk(monkeypatch, capsys):
    zapytania = []

    class Blad(Exception):
        pass

    def create(**k):
        zapytania.append(k)
        p = _pytanie_z(k["messages"][0]["content"])
        if p["id"] == "OKI-01":   # odmowa: pusta treść
            return types.SimpleNamespace(content=[], stop_reason="refusal")
        return types.SimpleNamespace(content=[types.SimpleNamespace(type="thinking", thinking=""), types.SimpleNamespace(type="text", text=f"WYNIK: {p['wzorzec']}")])
    sdk = types.SimpleNamespace(Anthropic=lambda: types.SimpleNamespace(messages=types.SimpleNamespace(create=create)),
                                AuthenticationError=type("A", (Blad,), {}), NotFoundError=type("N", (Blad,), {}), APIError=Blad)
    monkeypatch.setitem(sys.modules, "anthropic", sdk)
    assert B.main(["--claude", "model-testowy"]) == 1
    assert "49/50" in capsys.readouterr().out and len(zapytania) == 50
    assert {z["model"] for z in zapytania} == {"model-testowy"} and not any("wzorzec" in json.dumps(z) for z in zapytania)


def test_tryb_innego_modelu_i_klucz_nie_wycieka(monkeypatch, capsys):
    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            assert self.path == "/v1/chat/completions" and self.headers["Authorization"] == "Bearer tajny-klucz"
            out = json.dumps({"choices": [{"message": {"content": f"WYNIK: {_pytanie_z(d['messages'][1]['content'])['wzorzec']}"}}]}).encode()
            self.send_response(200)
            self.end_headers()
            self.wfile.write(out)

        def log_message(self, *a):
            pass
    s = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        monkeypatch.setenv("LLM_API_KEY", "tajny-klucz")
        assert B.main(["--model", "x", "--adres", f"http://127.0.0.1:{s.server_port}/v1"]) == 0
        o = capsys.readouterr()
        assert "50/50" in o.out and "tajny-klucz" not in o.out + o.err
        with pytest.raises(SystemExit, match="https"):
            B.main(["--model", "x", "--adres", "http://example.com/v1"])
        monkeypatch.delenv("LLM_API_KEY")
        with pytest.raises(SystemExit, match="LLM_API_KEY"):
            B.main(["--model", "x", "--adres", "https://example.com/v1"])
    finally:
        s.shutdown()
        s.server_close()


# ---------------------------------------------------------------- opisy narzędzi
RADA = re.compile(r"\b(kup|kupuj|sprzedaj|wybierz|zainwestuj|wpłać|wpłacaj|załóż|przenieś|polecam\w*|rekomenduj\w*|powinieneś|najlepiej (?:kup|wybr|wpłac)\w*)\b", re.I)


def test_opisy_dwujezyczne_ze_zrodlem_i_bez_rad():
    en = json.loads((REPO / "src/finanse_pl_mcp/dane/opisy_en.json").read_text(encoding="utf-8"))
    readme_en = (REPO / "README_EN.md").read_text(encoding="utf-8")
    assert set(en) == {n["name"] for n in NARZEDZIA} and len(en) == 128
    for n in NARZEDZIA:
        o = n["description"]
        assert "policzfinanse.pl" in o and f"EN: {en[n['name']]}" in o and len(o) <= 1024, n["name"]
        assert f"| `{n['name']}` | {en[n['name']]} |" in readme_en, n["name"]
        assert not RADA.search(re.sub(r"„[^”]*”", "", o)), (n["name"], RADA.search(o))


# ---------------------------------------------------------------- limity i oferta na 2027
def test_limity_ike_ikze_tylko_na_2027():
    for argumenty in ({"dochod_rok": 90000}, {"dochod_rok": 90000, "prowadzisz_firme": True}):
        w = wywolaj_narzedzie("ulga_ikze_zwrot_pl", argumenty)["structuredContent"]["wynik"]
        assert w["limit_ike"] == 30099 and w["limit_ikze"] == (18059.4 if "prowadzisz_firme" in argumenty else 12039.6)
    stare = {str(reguly.limity_kont(r, f)[k]) for r in (2024, 2025, 2026) for f in (False, True) for k in ("ike", "ikze")}
    from test_v2 import PRZYKLADY
    for n, (argumenty, _) in PRZYKLADY.items():
        if n in ("policz_regule_pl", "stala_prawna_pl", "podatki_2020_2027_pl", "pobierz_badanie"):   # te podają też lata minione, z rokiem przy liczbie
            continue
        t = json.dumps(wywolaj_narzedzie(n, argumenty)["structuredContent"], ensure_ascii=False)
        liczby = {x.rstrip(".") for x in re.findall(r"\d[\d.]*", t)}
        assert not stare & liczby, (n, stare & liczby)


def test_nowa_oferta_mf_to_jeden_plik(tmp_path):
    for m in ("2026_12", "2027_01", "2027_02"):
        (tmp_path / f"obligacje_mf_{m}.json").write_text("{}", encoding="utf-8")
    (tmp_path / "obligacje_mf_stare.json").write_text("{}", encoding="utf-8")
    assert obligacje.najnowsza_oferta(tmp_path).name == "obligacje_mf_2027_02.json"
    assert obligacje.OFERTA["miesiac"] == "2027-01"


def test_reguly_maja_te_same_warunki_co_oferta():
    """Gdy MF zmieni ofertę, ten test przypomni o drugim miejscu: `reguly/reguly.json`."""
    for o in obligacje.OBLIGACJE:
        s = reguly.funkcje._seria(o["kod"])
        assert s["pierwsza_proc"] == pytest.approx(100 * o["pierwsza"]) and s["oplata"] == o["oplata"], o["kod"]


def test_rata_zero_procent_i_hipoteka():
    w = lambda **k: wywolaj_narzedzie("rrso_raty_pl", {"kwota": 3000, "rata": 300, **k})["structuredContent"]["wynik"]  # noqa: E731
    assert "hipoteka" not in w()
    assert w(hipoteka_proc=0)["hipoteka"]["mniejszy_kredyt_o"] == 300 * 300
    assert w(hipoteka_proc=8.5)["hipoteka"]["mniejszy_kredyt_o"] == 37256.57
