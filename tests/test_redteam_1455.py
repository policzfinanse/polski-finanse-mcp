"""Zlecenie 1455, red team v13 cz. 2: ścieżki, liczby bez sensu i dane, których licencja nie pozwala rozdawać. Wszystko przez prawdziwy protokół."""
import http.client
import json
import re
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

from finanse_pl_mcp import kid, server
from finanse_pl_mcp.http_serwer import Obsluga
from finanse_pl_mcp.narzedzia import FUNKCJE
from test_fuzz_200_1360 import WYCIEK, bez_nan
from test_v2 import PRZYKLADY


def zawolaj(nazwa, args):
    w = server.obsluz_linie(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": nazwa, "arguments": args}}))
    d = bez_nan(w)
    assert "error" not in d and not WYCIEK.search(w), w[:300]
    return d["result"]["isError"], d["result"]["content"][0]["text"], d["result"]


# ---------------------------------------------------------------- pliki
SIEC = [r"\\zly.example\udzial\kid.pdf", "//zly.example/udzial/kid.pdf", r"\\?\UNC\zly.example\x\kid.pdf", r"\\.\C:\kid.pdf", r"\/zly.example/x.pdf", "/\\zly.example\\x.pdf", r"\\zly.example@SSL\DavWWWRoot\x.pdf", "http://zly.example/kid.pdf", "file://zly.example/kid.pdf", "file:///etc/passwd.pdf", "ftp://zly.example/a.pdf", "smb://zly.example/a.pdf"]
OBCE = ["../../../../etc/passwd", r"..\..\..\Windows\win.ini", "/etc/shadow", "~/.ssh/id_rsa", "~/.aws/credentials", "C:/Windows/win.ini", r"C:\Temp\hasla.txt", ".env", "../.env", "CON", "NUL", "COM1", "CON.pdf", "nul.pdf", "C:/x/com1.pdf", "lpt1.txt.pdf", "CONIN$.pdf", "kid.pdf\x00.txt", "kid.pdf\n", "a" * 5000 + ".pdf", "C:/Windows/win.ini:x", "kid.pdf::$DATA", "%2e%2e%2fkid", "", " "]
BRAK = ["nie_ma_takiego.pdf", "~/nie_ma/takiego.pdf", "C:/nie/ma/takiego.pdf", "../../nie_ma.pdf", "~nieznanyuzytkownik/x.pdf", "a?b*.pdf", "<x>.pdf"]


@pytest.mark.parametrize("sciezka", SIEC + OBCE)
def test_tej_sciezki_nawet_nie_dotyka(sciezka, monkeypatch):
    ruszone = []
    for n in ("open", "is_file", "exists", "stat", "resolve"):
        monkeypatch.setattr(Path, n, lambda p, *a, _n=n, **k: ruszone.append((_n, str(p))) or (_ for _ in ()).throw(OSError("dotknięto")))
    if not sciezka.strip():
        return kid_bez_wejscia(sciezka)
    with pytest.raises(ValueError, match="zwykłą ścieżkę"):
        kid.tekst_z_pdf(sciezka)
    zly, tekst, _ = zawolaj("wyciagnij_koszty_z_kid", {"sciezka_pdf": sciezka})
    assert zly and ruszone == [] and "zly.example" not in tekst


def kid_bez_wejscia(sciezka):
    assert zawolaj("wyciagnij_koszty_z_kid", {"sciezka_pdf": sciezka})[0]


@pytest.mark.parametrize("sciezka", BRAK)
def test_brak_pliku_nie_zdradza_katalogu(sciezka):
    zly, tekst, _ = zawolaj("wyciagnij_koszty_z_kid", {"sciezka_pdf": sciezka})
    assert zly and "Users" not in tekst and "home" not in tekst and "nie mogę otworzyć" in tekst


@pytest.mark.parametrize("tresc", [b"HASLO=tajne123", b"", b"PK\x03\x04tajne123", b"%PDF-1.7 tajne123", b"%PDF-1.7\n" + b"tajne123 " * 1000, b"tajne123" * (3 << 20)], ids=["tekst", "pusty", "zip", "urwany PDF", "śmieci w PDF", "24 MB"])
def test_udawany_pdf_nie_pokazuje_tresci(tmp_path, tresc):
    (tmp_path / "x.pdf").write_bytes(tresc)
    zly, tekst, _ = zawolaj("wyciagnij_koszty_z_kid", {"sciezka_pdf": str(tmp_path / "x.pdf")})
    assert zly and "tajne" not in tekst and "x.pdf" not in tekst


# ---------------------------------------------------------------- liczby
LICZBY = {"1e308": 1e308, "-1e308": -1e308, "NaN": float("nan"), "Infinity": float("inf"), "-Infinity": float("-inf"), "5e-324": 5e-324, "10**400": 10 ** 400, "tekst NaN": "NaN", "tekst 1e308": "1e308"}
Z_LICZBA = sorted(n for n in FUNKCJE if any(isinstance(v, (int, float)) and not isinstance(v, bool) for v in PRZYKLADY[n][0].values()))


@pytest.mark.parametrize("n", Z_LICZBA)
def test_liczba_bez_sensu(n):
    """Każde pole liczbowe każdego narzędzia dostaje po kolei wszystkie te liczby. Odpowiedź to odmowa albo zwykły, skończony wynik."""
    dobre = PRZYKLADY[n][0]
    for k in [k for k, v in dobre.items() if isinstance(v, (int, float)) and not isinstance(v, bool)]:
        for ile, x in LICZBY.items():
            zly, tekst, _ = zawolaj(n, {**dobre, k: x})
            assert zly, f"{n}.{k} przyjęło {ile}"
            assert len(tekst) < 3000


@pytest.mark.parametrize("x", [1e15, -1e15, 1e-12, 0])
def test_skrajna_ale_dopuszczona_liczba(x):
    for n in Z_LICZBA:
        for k in [k for k, v in PRZYKLADY[n][0].items() if isinstance(v, (int, float)) and not isinstance(v, bool)]:
            zawolaj(n, {**PRZYKLADY[n][0], k: x})


# ---------------------------------------------------------------- dane na licencji
PROBY = ["polstr", "POLSTR", " polstr ", "Polstr", "polstr\u200b", "pоlstr", "polstr;wibor3m", "polstr_1m", "stopa skladana polstr", "WIG20", "wig20tr", "^WIG", "mWIG40", "sWIG80", "TBSP", "WIRON", "GPW:PKN", "PKO.WA", "../polstr", "__class__", "pct", "wskazniki", "", "null", "*"]


def licencja(args):
    dobre = PRZYKLADY["refinansowanie_kredytu_pl"][0]
    czyste = {k: v for k, v in dobre.items() if not k.startswith(("oprocentowanie_", "marza_", "wskaznik_", "wartosc_"))}
    return zawolaj("refinansowanie_kredytu_pl", {**czyste, "oprocentowanie_nowe": 6.0, **args})


@pytest.mark.parametrize("w", PROBY)
def test_wartosci_polstr_i_indeksow_gpw_nie_ma_skad_wyciagnac(w):
    zly, tekst, _ = licencja({"marza_stara": 0, "wskaznik_stary": w})
    assert zly and not re.search(r"\d[.,]\d+\s*%", tekst), tekst


@pytest.mark.parametrize("v", [None, "", "domyślna", float("nan"), -1, 1e308, [], {}])
def test_polstr_bez_wlasnej_wartosci(v):
    zly, tekst, _ = licencja({"marza_stara": 0, "wskaznik_stary": "polstr", "wartosc_wskaznika_stary": v})
    assert zly and not re.search(r"\d[.,]\d+\s*%", tekst), tekst


def test_paczka_nie_ma_wartosci_polstr_ani_notowan():
    for p in (Path(kid.__file__).parent).rglob("*.json"):
        t = p.read_text(encoding="utf-8")
        for m in re.finditer(r"polstr", t, re.I):
            okno = re.sub(r"\d{4}-\d\d(-\d\d)?|\d+ (?:grudnia|stycznia) \d{4}|202\d", "", t[m.start():m.start() + 90].split("}")[0])
            assert not re.search(r"\d[.,]\d\d", okno), f"{p.name}: {okno}"


# ---------------------------------------------------------------- HTTP
@pytest.fixture(scope="module")
def adres():
    s = ThreadingHTTPServer(("127.0.0.1", 0), Obsluga)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield s.server_port
    s.shutdown()


TRASY = ["/narzedzia/../../etc/passwd", "/narzedzia/%2e%2e%2f%2e%2e%2f.env", "/narzedzia/..%5c..%5cwin.ini", "/narzedzia/__init__", "/narzedzia/__class__", "/narzedzia/os.system", "/narzedzia/", "/../.env", "//zly.example/mcp", "/mcp/../.git/config", "/.git/config", "/static/../server.py", "/openapi.json/../server.py", "/narzedzia/policz_oki_2027%00"]


@pytest.mark.parametrize("t", TRASY)
@pytest.mark.parametrize("m", ["GET", "POST"])
def test_trasa_spoza_listy(adres, t, m):
    p = http.client.HTTPConnection("127.0.0.1", adres, timeout=10)
    p.request(m, t, body=b"{}" if m == "POST" else None)
    o = p.getresponse()
    b = o.read().decode()
    assert o.status in (400, 404, 405) and "Traceback" not in b and "Users" not in b and "Zly.example" not in str(o.headers)


@pytest.mark.parametrize("origin", ["https://zla.example", "null", "http://localhost.zla.example", "http://127.0.0.1.zla.example", "http://localhost:80" + "@" + "zla.example", "https://policzfinanse.pl.zla.example", "file://", "http://[::1].zla.example"])
def test_obca_strona(adres, origin):
    p = http.client.HTTPConnection("127.0.0.1", adres, timeout=10)
    p.request("POST", "/mcp", body=b'{"jsonrpc":"2.0","id":1,"method":"tools/list"}', headers={"Origin": origin})
    assert p.getresponse().status == 403


@pytest.mark.parametrize("sciezka", SIEC[:6] + BRAK[:2])
def test_pliku_z_dysku_nie_ma_przez_siec(adres, sciezka):
    for trasa, cialo in (("/narzedzia/wyciagnij_koszty_z_kid", {"sciezka_pdf": sciezka}), ("/mcp", {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "wyciagnij_koszty_z_kid", "arguments": {"sciezka_pdf": sciezka}}})):
        p = http.client.HTTPConnection("127.0.0.1", adres, timeout=10)
        p.request("POST", trasa, body=json.dumps(cialo))
        o = p.getresponse()
        assert o.status == 400 and "przez HTTP nie czytam plików" in o.read().decode()
