"""Lekki serwer HTTP (tylko biblioteka standardowa) zgodny z `schemas/openapi_3_1.yaml`.

    finanse-pl http [--port 8765] [--host 127.0.0.1]

POST /mcp → protokół MCP (Streamable HTTP, odpowiedź JSON, bez sesji), np. dla ChatGPT przez tunel HTTPS;
POST /narzedzia/<nazwa> z JSON-em parametrów → odpowiedź narzędzia; GET /openapi.json i /openapi.yaml → specyfikacja;
GET /zdrowie → {"ok": true}. Domyślnie słucha tylko na 127.0.0.1. Do Custom GPT Actions potrzebny jest publiczny
HTTPS (np. tunel albo własny hosting) i podmiana `servers` w specyfikacji.

Przez HTTP nie działa `sciezka_pdf` (nikt z sieci nie otworzy pliku na Twoim dysku) ani plan z Zeszytu, a żądania ze stron
www (nagłówek Origin spoza tego komputera) dostają 403.
"""
from __future__ import annotations

import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .eksport import do_yaml, openapi_3_1, wywolaj
from .server import obsluz_linie, wczytaj

MAKS_CIALO = 1_000_000
SWOJE = re.compile(r"https?://(localhost|127\.0\.0\.1|\[::1\])(:\d+)?")


def _bez_plikow(args) -> None:
    if isinstance(args, dict) and args.get("sciezka_pdf"):
        raise ValueError("przez HTTP nie czytam plików z dysku; podaj treść dokumentu w polu `tekst`")


def mcp(tekst: str) -> str | None:
    """Wiadomość MCP z sieci. Ten sam kod co stdio, ale bez paczek, bez plików z dysku i bez planu z Zeszytu."""
    try:
        w = wczytaj(tekst)
    except ValueError:
        return obsluz_linie(tekst or "{")
    if isinstance(w, list):
        raise ValueError("jedna wiadomość w żądaniu")
    p = w.get("params") if isinstance(w, dict) else None
    if isinstance(p, dict):
        _bez_plikow(p.get("arguments"))
    return obsluz_linie(json.dumps(w))


class Obsluga(BaseHTTPRequestHandler):
    server_version = "finanse-pl-http"
    timeout = 30                       # kto zapowie treść i jej nie wyśle, nie trzyma wątku bez końca
    serwer_url = "http://localhost:8765"

    def _wyslij(self, kod: int, cialo, typ="application/json; charset=utf-8"):
        dane = cialo if isinstance(cialo, bytes) else json.dumps(cialo, ensure_ascii=False).encode("utf-8")
        self.send_response(kod)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(dane)))
        self.end_headers()
        self.wfile.write(dane)

    def do_GET(self):  # noqa: N802
        if self.path == "/openapi.json":
            return self._wyslij(200, openapi_3_1(self.serwer_url))
        if self.path == "/openapi.yaml":
            return self._wyslij(200, do_yaml(openapi_3_1(self.serwer_url)).encode("utf-8"), "application/yaml; charset=utf-8")
        if self.path == "/zdrowie":
            return self._wyslij(200, {"ok": True})
        if self.path.split("?")[0] == "/mcp":
            return self._wyslij(405, {"blad": "tylko POST; ten serwer nie otwiera strumienia"})
        return self._wyslij(404, {"blad": "nie ma takiej ścieżki; POST /narzedzia/<nazwa>, GET /openapi.json"})

    def do_POST(self):  # noqa: N802
        zrodlo = self.headers.get("Origin")
        if zrodlo and not SWOJE.fullmatch(zrodlo):
            return self._wyslij(403, {"blad": "żądania ze stron www są zablokowane"})
        do_mcp = self.path.split("?")[0] == "/mcp"
        if not do_mcp and not self.path.startswith("/narzedzia/"):
            return self._wyslij(404, {"blad": "POST /mcp albo POST /narzedzia/<nazwa>"})
        nazwa = self.path[len("/narzedzia/"):].split("?")[0]
        try:
            dlugosc = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            dlugosc = -1
        if dlugosc < 0 or dlugosc > MAKS_CIALO:
            return self._wyslij(400, {"blad": "zła długość ciała żądania"})
        try:
            if do_mcp:
                odp = mcp(self.rfile.read(dlugosc).decode("utf-8"))
                return self._wyslij(202, b"") if odp is None else self._wyslij(200, odp.encode("utf-8"))
            args = wczytaj(self.rfile.read(dlugosc) or b"{}")
            if not isinstance(args, dict):
                raise ValueError("ciało żądania to obiekt JSON z parametrami")
            _bez_plikow(args)
            return self._wyslij(200, wywolaj(nazwa, args))
        except KeyError as e:
            return self._wyslij(404, {"blad": str(e).strip("'\"")})
        except (ValueError, TypeError) as e:
            return self._wyslij(400, {"blad": str(e)})

    def log_request(self, code="-", size="-"):
        # sam rodzaj żądania, nazwa narzędzia i kod: bez adresu IP i bez tego, co ktoś wpisał po znaku ?
        import sys
        co = getattr(self, "path", "").split("?")[0].strip("/").split("/")[0]
        co = co if co in ("mcp", "narzedzia", "zdrowie", "openapi.json", "openapi.yaml") else "inne"
        metoda = self.command if getattr(self, "command", None) in ("GET", "POST") else "?"
        print(f"{metoda} {co} {int(code) if str(code).isdigit() else '-'}", file=sys.stderr)

    def log_message(self, fmt, *args):
        pass  # treść od klienta (np. zepsuty wiersz żądania) nie trafia na ekran ani do pliku


class Serwer(ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        # domyślnie Python wypisuje tu adres klienta i cały ślad błędu
        import sys
        print(f"błąd żądania: {type(sys.exc_info()[1]).__name__}", file=sys.stderr)


def uruchom(host: str = "127.0.0.1", port: int = 8765) -> int:
    Obsluga.serwer_url = f"http://{'localhost' if host in ('127.0.0.1', '0.0.0.0') else host}:{port}"
    srv = Serwer((host, port), Obsluga)
    import sys
    print(f"finanse-pl http: {Obsluga.serwer_url} (Ctrl+C kończy)", file=sys.stderr, flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0
