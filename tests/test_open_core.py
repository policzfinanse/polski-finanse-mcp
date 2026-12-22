"""Granica open source: publiczne repo ma tylko własny kod, bez sekretów, adresów wewnętrznych i modułów z prywatnych projektów."""
import ast
import base64
import ipaddress
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
SRC = REPO / "src" / "finanse_pl_mcp"
OPCJONALNE = {"pypdf"}   # jedyna paczka spoza biblioteki standardowej, ładowana tylko przy PDF
from audyt_publikacji import audyt_plikow, pliki_repo, skanuj  # noqa: E402


def adresy_wewnetrzne(tekst: str) -> list:
    """Hosty niedostępne z internetu. Pętla zwrotna (127.0.0.1, localhost) jest dozwolona: to serwer HTTP na komputerze użytkownika."""
    zle = []
    for u in re.findall(r"https?://[^\s\"'<>)\]`]+", tekst):
        try:
            h = (urlparse(u).hostname or "").lower()
        except ValueError:
            continue
        try:
            ip = ipaddress.ip_address(h)
            if ip.is_private and not ip.is_loopback:
                zle.append(u)
        except ValueError:
            if h.endswith((".local", ".internal", ".lan", ".workers.dev", ".pages.dev", ".vercel.app", ".ngrok.io", ".ngrok-free.app")):
                zle.append(u)
    return zle


def importy(kod: str) -> set:
    x = set()
    for w in ast.walk(ast.parse(kod)):
        if isinstance(w, ast.Import):
            x |= {a.name.split(".")[0] for a in w.names}
        elif isinstance(w, ast.ImportFrom) and not w.level:
            x.add((w.module or "").split(".")[0])
    return x


def test_repo_bez_sekretow_i_prywatnych_projektow():
    assert audyt_plikow() == []


def test_serwer_uzywa_tylko_biblioteki_standardowej():
    obce = {f"{p.name}: {m}" for p in SRC.rglob("*.py") for m in importy(p.read_text(encoding="utf-8"))
            if m not in sys.stdlib_module_names and m != "finanse_pl_mcp" and m not in OPCJONALNE}
    assert obce == set()


def test_brak_adresow_wewnetrznych():
    zle = [f"{p.name}: {u}" for p in pliki_repo() if p.suffix in {".py", ".md", ".json", ".toml", ".yml", ".yaml", ".html", ".js"}
           and p.name != Path(__file__).name for u in adresy_wewnetrzne(p.read_text(encoding="utf-8"))]
    assert zle == []


def test_brak_plikow_z_konfiguracja_i_bazami():
    zle = [p.name for p in pliki_repo() if re.search(r"^\.env|^\.dev\.vars|wrangler\.toml|\.(pem|key|sqlite3?|db|p12)$", p.name)]
    assert zle == []


@pytest.mark.parametrize("tekst", ["http://192.168.1.20:3000/api", "https://panel.internal/x", "https://api-x.workers.dev/v1", "http://10.0.0.5"])
def test_wykrywa_podrzucony_adres(tekst):
    assert adresy_wewnetrzne(f'x = "{tekst}"')


def test_wykrywa_podrzucony_import_i_modul():
    assert "platnosci_pro" in importy("from platnosci_pro.licencje import sprawdz")
    assert skanuj("x.py", ("from " + "system-" + "finansowy import x").encode())


def test_strona_mcp_aktualna_i_kazda_konfiguracja_uruchamia_ten_sam_serwer():
    import zbuduj_strone_mcp as z
    assert z.PLIK.read_text(encoding="utf-8") == z.tekst(), "uruchom scripts/zbuduj_strone_mcp.py"
    nazwy = [n for g in z.GRUPY.values() for n in g]
    assert sorted(nazwy) == sorted(t["name"] for t in z.NARZEDZIA)
    k = {x["id"]: x for x in z.konfiguracje()}
    assert set(k) == {"claude-desktop", "claude-code", "cursor", "vscode"}
    assert json.loads(k["claude-desktop"]["tresc"])["mcpServers"]["finanse-pl"] == z.SERWER == json.loads(k["cursor"]["tresc"])["mcpServers"]["finanse-pl"]
    assert json.loads(k["vscode"]["tresc"])["servers"]["finanse-pl"] == {"type": "stdio", **z.SERWER}
    assert k["claude-code"]["tresc"].split(" -- ")[1].split() == [z.SERWER["command"], *z.SERWER["args"]]
    assert json.loads(base64.b64decode(parse_qs(urlparse(k["cursor"]["link_instalacji"]).query)["config"][0])) == z.SERWER
    assert json.loads(unquote(k["vscode"]["link_instalacji"].split("?", 1)[1])) == {"name": "finanse-pl", **z.SERWER}
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    for x in k.values():
        assert x["tresc"].replace("--transport stdio ", "") in readme.replace("--transport stdio ", ""), x["id"]


def test_git_nie_sledzi_paczek():
    try:
        r = subprocess.run(["git", "-C", str(REPO), "ls-files", "dist"], capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("brak gita")
    assert not [x for x in r.stdout.split() if x.endswith((".whl", ".tar.gz"))]
