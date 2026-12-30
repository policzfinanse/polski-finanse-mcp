"""Serwer MCP (Model Context Protocol) po stdio: JSON-RPC 2.0, jedna wiadomość w linii, zero zależności.

Obsługuje:
- handshake `initialize` (rewizje 2024-11-05 … 2025-11-25, z których korzystają Claude Desktop, Claude Code, Cursor),
- rewizję bezstanową 2026-07-28: wersja w `params._meta["io.modelcontextprotocol/protocolVersion"]` każdego żądania
  i `server/discover`,
- `ping`, `tools/list`, `tools/call`; `resources/list` i `prompts/list` zwracają puste listy.

Opcja `--zeszyt-file <plik>` dokłada 5 narzędzi, które czytają plan z pliku Zeszytu (zeszyt.py). Bez niej serwer nie otwiera żadnego pliku użytkownika.

Uruchomienie: `python -m finanse_pl_mcp` albo `finanse-pl-mcp` (po instalacji). Logi idą na stderr, nigdy na stdout.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import traceback

from . import __version__
from .dane_nie_polecenia import UWAGA, bez_echa, oczysc, policz
from .narzedzia import FUNKCJE, NARZEDZIA
from .wybor import sprawdz_jednostki

WERSJE = ["2026-07-28", "2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
META_WERSJI = "io.modelcontextprotocol/protocolVersion"
INFO = {"name": "finanse-pl-mcp", "title": "Polskie finanse osobiste 2027 (OKI, IKE, IKZE, obligacje)",
        "version": __version__}
INSTRUKCJE = ("Deterministyczne wyliczenia polskich finansów osobistych 2027: OKI (Dz.U. 2026 poz. 1098), IKE, IKZE, "
              "8 obligacji skarbowych i zerwanie starej serii, nadpłata kredytu, rebalancing, koszty z KID, emerytura z "
              "portfela (SWR), PPK, UoP kontra JDG, luka emerytalna ZUS, 50 ETF-ów, najem kontra ETF, fundusze TFI kontra indeks, ceny mieszkań, dywidendy, RSU i ESPP, leasing, koszt auta i prognoza emerytury według rocznika. Zawsze cytuj pola `zrodla`, "
              "`stan_danych` i `klauzula` z odpowiedzi. Przepisy cytuj tylko z `_meta.zrodla_dz_u`; gdy lista jest pusta, powiedz, że rachunek nie zależy od przepisów. Stopy w wejściu podawaj w procentach (8 = 8%). "
              "To matematyka edukacyjna, nie porada inwestycyjna.")
CAPABILITIES = {"tools": {"listChanged": False}}

_ZESZYT: tuple[list, dict] = ([], {})     # puste, dopóki użytkownik nie wskaże pliku przy starcie
INSTRUKCJE_ZESZYTU = (" Pytania o własne pieniądze użytkownika licz narzędziami `podsumuj_bilans`, `pokaz_top_5_ruchow_cfo`, `symuluj_zmiane_co_jesli` i `sprawdz_limity_2027`: "
                      "czytają jego plan z pliku. Zmiany to propozycje, nic ich nie zapisuje. Nie mów, że coś zostało zmienione.")


def ustaw_zeszyt(sciezka: str | None, zaokraglaj: bool = False) -> None:
    global _ZESZYT
    if sciezka is None:
        _ZESZYT = ([], {})
        return
    from .zeszyt import wlacz
    _ZESZYT = wlacz(sciezka, zaokraglaj)


def _instrukcje() -> str:
    return INSTRUKCJE + " " + UWAGA + (INSTRUKCJE_ZESZYTU if _ZESZYT[0] else "")


PARSE_ERROR, INVALID_REQUEST, METHOD_NOT_FOUND, INVALID_PARAMS, INTERNAL_ERROR = -32700, -32600, -32601, -32602, -32603


def _blad(id_, kod, tekst, dane=None):
    e = {"code": kod, "message": tekst}
    if dane is not None:
        e["data"] = dane
    return {"jsonrpc": "2.0", "id": id_, "error": e}


def _ok(id_, wynik):
    return {"jsonrpc": "2.0", "id": id_, "result": wynik}


_AKT = re.compile(r"(Dz\. ?U\.|M\. ?P\.) (20\d\d) poz\. (\d+)")
WERSJA_REGUL = "2027.1"     # zmień razem z paczką `reguly/`


def dopisz_meta(d: dict) -> dict:
    """Stały blok `_meta` w każdej odpowiedzi, żeby model cytował przepis i datę z danych, a nie z pamięci."""
    akty = {}
    for t in [*d.get("podstawa_prawna", []), *d.get("zrodla", [])]:
        for w, rok, poz in _AKT.findall(t):
            akt = f"{w.replace(' ', '')} {rok} poz. {poz}"
            akty.setdefault(akt, {"akt": akt, "przepis": t.split(", http")[0][:200], "url": f"https://api.sejm.gov.pl/eli/acts/{'DU' if w[0] == 'D' else 'MP'}/{rok}/{poz}"})
    return {**d, "_meta": {"wersja_regul": WERSJA_REGUL, "data_stanu": d.get("stan_danych"), "zrodla_dz_u": list(akty.values()), "zalozenia": [u for u in d.get("zalozenia_i_uwagi", []) if "http" not in u], "ostrzezenie_edukacyjne": d.get("klauzula")}}


def wywolaj_narzedzie(nazwa: str, argumenty: dict) -> dict:
    """Wynik `tools/call`: treść tekstowa (JSON) + structuredContent; błąd wejścia jako isError (nie błąd RPC)."""
    f = _ZESZYT[1].get(nazwa) or FUNKCJE[nazwa]
    argumenty, obce = oczysc(argumenty) if isinstance(argumenty, dict) else (argumenty or {}, [])
    try:
        sprawdz_jednostki(argumenty)
        dane = bez_echa(dopisz_meta(policz(f, argumenty)), obce)
        if obce:
            dane["_meta"]["dane_uzytkownika"] = UWAGA
        return {"content": [{"type": "text", "text": json.dumps(dane, ensure_ascii=False, indent=1)}],
                "structuredContent": dane, "isError": False}
    except (ValueError, TypeError, KeyError) as e:
        return {"content": [{"type": "text", "text": "Błąd wejścia: " + bez_echa(str(e), obce)}], "isError": True}


def wczytaj(tekst: str):
    """JSON z zewnątrz. Zbyt głębokie zagnieżdżenie i liczba na tysiące cyfr to zwykły `ValueError`, a nie koniec pracy serwera."""
    try:
        return json.loads(tekst)
    except RecursionError:
        raise ValueError("za głębokie zagnieżdżenie") from None


def _napisz(odp) -> str:
    """Jedna linia UTF-8. Połówka znaku Unicode od klienta wraca zapisana jako \\ud800, bo inaczej zapis na wyjście by padł."""
    s = json.dumps(odp, ensure_ascii=False)
    try:
        s.encode("utf-8")
        return s
    except UnicodeEncodeError:
        return json.dumps(odp)


def obsluz(wiadomosc) -> dict | None:
    """Jedna wiadomość JSON-RPC → odpowiedź (albo None dla powiadomienia)."""
    if not isinstance(wiadomosc, dict) or wiadomosc.get("jsonrpc") != "2.0" or "method" not in wiadomosc:
        return _blad(wiadomosc.get("id") if isinstance(wiadomosc, dict) else None, INVALID_REQUEST, "Invalid Request")
    metoda = wiadomosc["method"]
    id_ = wiadomosc.get("id")
    if not isinstance(metoda, str) or isinstance(id_, bool) or not isinstance(id_, (str, int, float, type(None))) or (isinstance(id_, float) and not math.isfinite(id_)):
        return _blad(None, INVALID_REQUEST, "Invalid Request")
    params = wiadomosc.get("params") or {}
    powiadomienie = "id" not in wiadomosc
    if powiadomienie:
        return None  # notifications/initialized, notifications/cancelled itd.: nic nie odsyłamy

    if not isinstance(params, dict):
        return _blad(id_, INVALID_PARAMS, "params must be an object")
    meta = params.get("_meta") if isinstance(params.get("_meta"), dict) else {}
    wersja = meta.get(META_WERSJI)
    if wersja is not None and wersja not in WERSJE:
        return _blad(id_, INVALID_PARAMS, "Unsupported protocol version",
                     {"supported": WERSJE, "requested": wersja})

    if metoda == "initialize":
        prosi = params.get("protocolVersion")
        uzgodniona = prosi if prosi in WERSJE else WERSJE[1]
        return _ok(id_, {"protocolVersion": uzgodniona, "capabilities": CAPABILITIES, "serverInfo": INFO,
                         "instructions": _instrukcje()})
    if metoda == "server/discover":
        return _ok(id_, {"supportedVersions": WERSJE, "capabilities": CAPABILITIES, "serverInfo": INFO,
                         "instructions": _instrukcje()})
    if metoda == "ping":
        return _ok(id_, {})
    if metoda == "tools/list":
        return _ok(id_, {"tools": [*NARZEDZIA, *_ZESZYT[0]]})
    if metoda == "resources/list":
        return _ok(id_, {"resources": []})
    if metoda == "prompts/list":
        return _ok(id_, {"prompts": []})
    if metoda == "tools/call":
        nazwa = params.get("name")
        if not isinstance(nazwa, str) or (nazwa not in FUNKCJE and nazwa not in _ZESZYT[1]):
            return _blad(id_, INVALID_PARAMS, "Unknown tool" + (f": {nazwa}" if isinstance(nazwa, str) and re.fullmatch(r"\w{1,64}", nazwa) else ""), {"tools": [*FUNKCJE, *_ZESZYT[1]]})
        argumenty = params.get("arguments") or {}
        if not isinstance(argumenty, dict):
            return _blad(id_, INVALID_PARAMS, "arguments must be an object")
        return _ok(id_, wywolaj_narzedzie(nazwa, argumenty))
    return _blad(id_, METHOD_NOT_FOUND, f"Method not found: {metoda[:80]}")


def obsluz_linie(linia: str) -> str | None:
    linia = linia.strip()
    if not linia:
        return None
    try:
        wiadomosc = wczytaj(linia)
    except ValueError:
        return json.dumps(_blad(None, PARSE_ERROR, "Parse error"))
    try:
        if isinstance(wiadomosc, list):  # paczka (batch) z JSON-RPC 2.0
            odp = [o for o in (obsluz(w) for w in wiadomosc) if o is not None]
            return _napisz(odp) if odp else None
        odp = obsluz(wiadomosc)
    except Exception:  # pragma: no cover - zabezpieczenie, żeby serwer nie padł
        traceback.print_exc(file=sys.stderr)
        odp = _blad(wiadomosc.get("id") if isinstance(wiadomosc, dict) else None, INTERNAL_ERROR, "Internal error")
    return _napisz(odp) if odp is not None else None


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="finanse-pl-mcp", description="Serwer MCP po stdio")
    p.add_argument("--zeszyt-file", metavar="PLIK", help="plan z Zeszytu (bez hasła), tylko do odczytu; domyślnie wyłączone. Zwrócone kwoty widzi dostawca Twojego asystenta AI")
    p.add_argument("--zeszyt-zaokraglaj", action="store_true", help="podawaj asystentowi kwoty zaokrąglone")
    a = p.parse_args(sys.argv[1:] if argv is None else argv)
    ustaw_zeszyt(a.zeszyt_file, a.zeszyt_zaokraglaj)
    for strumien in (sys.stdin, sys.stdout):
        try:
            strumien.reconfigure(encoding="utf-8", errors="replace", newline="\n")  # Windows: bez tego polskie znaki psują JSON
        except (AttributeError, ValueError):
            pass
    print(f"finanse-pl-mcp {__version__}: gotowy (stdio){', plan z Zeszytu tylko do odczytu' if a.zeszyt_file else ''}", file=sys.stderr, flush=True)
    for linia in sys.stdin:
        odp = obsluz_linie(linia)
        if odp is not None:
            sys.stdout.write(odp + "\n")
            sys.stdout.flush()
    return 0
