"""Lekki serwer HTTP (tylko biblioteka standardowa) zgodny z `schemas/openapi_3_1.yaml`.

    finanse-pl http [--port 8765] [--host 127.0.0.1]

POST /narzedzia/<nazwa> z JSON-em parametrów → odpowiedź narzędzia; GET /openapi.json i /openapi.yaml → specyfikacja;
GET /zdrowie → {"ok": true}. Domyślnie słucha tylko na 127.0.0.1. Do Custom GPT Actions potrzebny jest publiczny
HTTPS (np. tunel albo własny hosting) i podmiana `servers` w specyfikacji.
"""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .eksport import do_yaml, openapi_3_1, wywolaj

MAKS_CIALO = 1_000_000


class Obsluga(BaseHTTPRequestHandler):
    server_version = "finanse-pl-http"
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
        return self._wyslij(404, {"blad": "nie ma takiej ścieżki; POST /narzedzia/<nazwa>, GET /openapi.json"})

    def do_POST(self):  # noqa: N802
        if not self.path.startswith("/narzedzia/"):
            return self._wyslij(404, {"blad": "POST /narzedzia/<nazwa>"})
        nazwa = self.path[len("/narzedzia/"):].split("?")[0]
        try:
            dlugosc = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            dlugosc = -1
        if dlugosc < 0 or dlugosc > MAKS_CIALO:
            return self._wyslij(400, {"blad": "zła długość ciała żądania"})
        try:
            args = json.loads(self.rfile.read(dlugosc) or b"{}")
            if not isinstance(args, dict):
                raise ValueError("ciało żądania to obiekt JSON z parametrami")
            return self._wyslij(200, wywolaj(nazwa, args))
        except KeyError as e:
            return self._wyslij(404, {"blad": str(e).strip("'\"")})
        except (ValueError, TypeError) as e:
            return self._wyslij(400, {"blad": str(e)})

    def log_message(self, fmt, *args):  # logi na stderr, krótko
        import sys
        print(f"{self.address_string()} {fmt % args}", file=sys.stderr)


def uruchom(host: str = "127.0.0.1", port: int = 8765) -> int:
    Obsluga.serwer_url = f"http://{'localhost' if host in ('127.0.0.1', '0.0.0.0') else host}:{port}"
    srv = ThreadingHTTPServer((host, port), Obsluga)
    import sys
    print(f"finanse-pl http: {Obsluga.serwer_url} (Ctrl+C kończy)", file=sys.stderr, flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0
