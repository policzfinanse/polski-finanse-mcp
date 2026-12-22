"""Serwer MCP (Model Context Protocol) po stdio: JSON-RPC 2.0, jedna wiadomość w linii, zero zależności.

Obsługuje:
- handshake `initialize` (rewizje 2024-11-05 … 2025-11-25, z których korzystają Claude Desktop, Claude Code, Cursor),
- rewizję bezstanową 2026-07-28: wersja w `params._meta["io.modelcontextprotocol/protocolVersion"]` każdego żądania
  i `server/discover`,
- `ping`, `tools/list`, `tools/call`; `resources/list` i `prompts/list` zwracają puste listy.

Uruchomienie: `python -m finanse_pl_mcp` albo `finanse-pl-mcp` (po instalacji). Logi idą na stderr, nigdy na stdout.
"""
from __future__ import annotations

import json
import sys
import traceback

from . import __version__
from .narzedzia import FUNKCJE, NARZEDZIA

WERSJE = ["2026-07-28", "2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
META_WERSJI = "io.modelcontextprotocol/protocolVersion"
INFO = {"name": "finanse-pl-mcp", "title": "Polskie finanse osobiste 2027 (OKI, IKE, IKZE, obligacje)",
        "version": __version__}
INSTRUKCJE = ("Deterministyczne wyliczenia polskich finansów osobistych 2027: OKI (Dz.U. 2026 poz. 1098), IKE, IKZE, "
              "8 obligacji skarbowych i zerwanie starej serii, nadpłata kredytu, rebalancing, koszty z KID, emerytura z "
              "portfela (SWR), PPK, UoP kontra JDG, luka emerytalna ZUS, 50 ETF-ów, najem kontra ETF, fundusze TFI kontra indeks, ceny mieszkań, dywidendy, RSU i ESPP, leasing, koszt auta i prognoza emerytury według rocznika. Zawsze cytuj pola `zrodla`, "
              "`stan_danych` i `klauzula` z odpowiedzi. Stopy w wejściu podawaj w procentach (8 = 8%). "
              "To matematyka edukacyjna, nie porada inwestycyjna.")
CAPABILITIES = {"tools": {"listChanged": False}}

PARSE_ERROR, INVALID_REQUEST, METHOD_NOT_FOUND, INVALID_PARAMS, INTERNAL_ERROR = -32700, -32600, -32601, -32602, -32603


def _blad(id_, kod, tekst, dane=None):
    e = {"code": kod, "message": tekst}
    if dane is not None:
        e["data"] = dane
    return {"jsonrpc": "2.0", "id": id_, "error": e}


def _ok(id_, wynik):
    return {"jsonrpc": "2.0", "id": id_, "result": wynik}


def wywolaj_narzedzie(nazwa: str, argumenty: dict) -> dict:
    """Wynik `tools/call`: treść tekstowa (JSON) + structuredContent; błąd wejścia jako isError (nie błąd RPC)."""
    f = FUNKCJE[nazwa]
    try:
        dane = f(argumenty or {})
        return {"content": [{"type": "text", "text": json.dumps(dane, ensure_ascii=False, indent=1)}],
                "structuredContent": dane, "isError": False}
    except (ValueError, TypeError, KeyError) as e:
        return {"content": [{"type": "text", "text": f"Błąd wejścia: {e}"}], "isError": True}


def obsluz(wiadomosc) -> dict | None:
    """Jedna wiadomość JSON-RPC → odpowiedź (albo None dla powiadomienia)."""
    if not isinstance(wiadomosc, dict) or wiadomosc.get("jsonrpc") != "2.0" or "method" not in wiadomosc:
        return _blad(wiadomosc.get("id") if isinstance(wiadomosc, dict) else None, INVALID_REQUEST, "Invalid Request")
    metoda = wiadomosc["method"]
    id_ = wiadomosc.get("id")
    params = wiadomosc.get("params") or {}
    powiadomienie = "id" not in wiadomosc
    if powiadomienie:
        return None  # notifications/initialized, notifications/cancelled itd.: nic nie odsyłamy

    if not isinstance(params, dict):
        return _blad(id_, INVALID_PARAMS, "params must be an object")
    meta = params.get("_meta") or {}
    wersja = meta.get(META_WERSJI)
    if wersja is not None and wersja not in WERSJE:
        return _blad(id_, INVALID_PARAMS, "Unsupported protocol version",
                     {"supported": WERSJE, "requested": wersja})

    if metoda == "initialize":
        prosi = params.get("protocolVersion")
        uzgodniona = prosi if prosi in WERSJE else WERSJE[1]
        return _ok(id_, {"protocolVersion": uzgodniona, "capabilities": CAPABILITIES, "serverInfo": INFO,
                         "instructions": INSTRUKCJE})
    if metoda == "server/discover":
        return _ok(id_, {"supportedVersions": WERSJE, "capabilities": CAPABILITIES, "serverInfo": INFO,
                         "instructions": INSTRUKCJE})
    if metoda == "ping":
        return _ok(id_, {})
    if metoda == "tools/list":
        return _ok(id_, {"tools": NARZEDZIA})
    if metoda == "resources/list":
        return _ok(id_, {"resources": []})
    if metoda == "prompts/list":
        return _ok(id_, {"prompts": []})
    if metoda == "tools/call":
        nazwa = params.get("name")
        if nazwa not in FUNKCJE:
            return _blad(id_, INVALID_PARAMS, f"Unknown tool: {nazwa}", {"tools": list(FUNKCJE)})
        argumenty = params.get("arguments") or {}
        if not isinstance(argumenty, dict):
            return _blad(id_, INVALID_PARAMS, "arguments must be an object")
        return _ok(id_, wywolaj_narzedzie(nazwa, argumenty))
    return _blad(id_, METHOD_NOT_FOUND, f"Method not found: {metoda}")


def obsluz_linie(linia: str) -> str | None:
    linia = linia.strip()
    if not linia:
        return None
    try:
        wiadomosc = json.loads(linia)
    except json.JSONDecodeError:
        return json.dumps(_blad(None, PARSE_ERROR, "Parse error"))
    try:
        if isinstance(wiadomosc, list):  # paczka (batch) z JSON-RPC 2.0
            odp = [o for o in (obsluz(w) for w in wiadomosc) if o is not None]
            return json.dumps(odp, ensure_ascii=False) if odp else None
        odp = obsluz(wiadomosc)
    except Exception:  # pragma: no cover - zabezpieczenie, żeby serwer nie padł
        traceback.print_exc(file=sys.stderr)
        odp = _blad(wiadomosc.get("id") if isinstance(wiadomosc, dict) else None, INTERNAL_ERROR, "Internal error")
    return json.dumps(odp, ensure_ascii=False) if odp is not None else None


def main() -> int:
    for strumien in (sys.stdin, sys.stdout):
        try:
            strumien.reconfigure(encoding="utf-8", newline="\n")  # Windows: bez tego polskie znaki psują JSON
        except (AttributeError, ValueError):
            pass
    print(f"finanse-pl-mcp {__version__}: gotowy (stdio)", file=sys.stderr, flush=True)
    for linia in sys.stdin:
        odp = obsluz_linie(linia)
        if odp is not None:
            sys.stdout.write(odp + "\n")
            sys.stdout.flush()
    return 0
