"""Wydanie: jedna wersja wszędzie, server.json zgodny z rejestrem MCP, README z działającymi wpisami, repo bez prywatnych danych."""
import json
import re
import sys
from pathlib import Path

import pytest

from finanse_pl_mcp import __version__
from finanse_pl_mcp.narzedzia import FUNKCJE

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
POMIN = {".git", ".venv", "venv", "build", "dist", "__pycache__", ".pytest_cache"}
TEKST = {".py", ".md", ".json", ".toml", ".yml", ".yaml", ".html", ".css", ".js", ""}


def _czytaj(p):
    return (REPO / p).read_text(encoding="utf-8")


def _pliki():
    for p in REPO.rglob("*"):
        czesci = p.relative_to(REPO).parts
        if p.is_file() and p.suffix in TEKST and not POMIN & set(czesci) and "egg-info" not in str(p):
            yield p


def test_wersja_wszedzie_ta_sama():
    s = json.loads(_czytaj("server.json"))
    assert re.search(r'^version = "(.+)"', _czytaj("pyproject.toml"), re.M).group(1) == __version__ == s["version"]
    assert s["packages"][0]["version"] == __version__
    assert f"## [{__version__}]" in _czytaj("CHANGELOG.md")
    assert f"finanse-pl-mcp {__version__}" in _czytaj("skill/finanse-pl-2027/SKILL.md")


def test_server_json_wymagania_rejestru():
    # schemat 2025-12-11: opis do 100 znaków, nazwa reverse-DNS; rejestr szuka `mcp-name` w README paczki
    s = json.loads(_czytaj("server.json"))
    assert re.fullmatch(r"[a-zA-Z0-9.-]+/[a-zA-Z0-9._-]+", s["name"])
    assert 1 <= len(s["description"]) <= 100 and len(s["title"]) <= 100
    assert f"<!-- mcp-name: {s['name']} -->" in _czytaj("README.md")
    p = s["packages"][0]
    assert p["registryType"] == "pypi" and p["transport"] == {"type": "stdio"}
    assert f'name = "{p["identifier"]}"' in _czytaj("pyproject.toml")


@pytest.mark.parametrize("plik", ["README.md", "README_EN.md"])
def test_readme_wszystkie_narzedzia_i_poprawny_json(plik):
    t = _czytaj(plik)
    assert all(f"`{n}`" in t for n in FUNKCJE)
    for blok in re.findall(r"```json\n(.*?)\n```", t, re.S):
        if "mcpServers" in blok:
            assert json.loads(blok)["mcpServers"]["finanse-pl"]["command"]
    for klient in ("Claude Desktop", "Claude Code", "Cursor", "Antigravity"):
        assert klient in t


def test_brak_pauzy_w_repo():
    pauza = chr(0x2014)
    assert [str(p.relative_to(REPO)) for p in _pliki() if pauza in p.read_text(encoding="utf-8")] == []


def test_brak_prywatnych_danych_w_repo():
    mail = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]*[a-z]{2,}", re.I)
    zakazane = re.compile(r"gh[pousr]_[A-Za-z0-9]{20}|github_pat_\w{20}|sk-[A-Za-z0-9_-]{20}|pypi-[A-Za-z0-9_-]{20}"
                          r"|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|[A-Z]:[\\/]+Users[\\/]+Mich|/c/User" + "s/", re.I)
    zle = []
    for p in _pliki():
        if p.name in (Path(__file__).name, "audyt_publikacji.py"):   # te dwa pliki zawierają same wzorce
            continue
        t = p.read_text(encoding="utf-8")
        zle += [f"{p.name}: {m}" for m in mail.findall(t) if m != "kontakt@policzfinanse.pl"]
        zle += [f"{p.name}: {m.group(0)[:12]}" for m in zakazane.finditer(t)]
    assert zle == []


def test_audyt_publikacji_czysty(capsys):
    from audyt_publikacji import main
    assert main([]) == 0, capsys.readouterr().out


@pytest.mark.parametrize("tekst,co", [("token = " + "'abcdefghijklmnop1'", "sekret"), ("C:" + "\\Users\\Ktos\\x", "ścieżka"), ("a.b@" + "gmail.com", "mail"),
                                      ("po " + "inżyniersku", "fraza"), ("ai-" + "finanse-lab", "projekt"), ("dorad" + "ztwo", "fraza")])
def test_audyt_lapie_podrzucony_blad(tekst, co):
    from audyt_publikacji import skanuj
    assert any(co in z for z in skanuj("x.md", tekst.encode()))


def test_ci_sprawdza_aktualna_liczbe_narzedzi():
    # 5.2.0 wyszła z liczbą 39 w CI, choć narzędzi było 43
    for plik in (REPO / ".github" / "workflows").glob("*.yml"):
        liczby = re.findall(r"n == (\d+)|(\d+) narzędzi", plik.read_text(encoding="utf-8"))
        assert {int(a or b) for a, b in liczby} <= {len(FUNKCJE)}, plik.name
