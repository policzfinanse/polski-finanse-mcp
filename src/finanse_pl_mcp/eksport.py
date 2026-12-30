"""Schematy 52 narzędzi dla innych ekosystemów niż MCP: OpenAI (ChatGPT function calling), Google Gemini
(function declarations) i OpenAPI 3.1 (Custom GPT Actions, serwer HTTP `finanse-pl http`).

Jedno źródło prawdy: `narzedzia.NARZEDZIA` (te same schematy co `tools/list` w MCP). Wyjście jest deterministyczne
(kolejność narzędzi i kluczy stała), więc pliki w `schemas/` porównuje test i CI.

Gemini przyjmuje podzbiór OpenAPI: `enum` tylko dla tekstu, obiekt musi mieć `properties`. Dlatego:
- liczbowe `enum` (np. `prog_pit` 12 / 32) trafia do opisu („dozwolone: 12, 32”),
- obiekt bez `properties` (np. `wyceny_dzienne`, lista `dywidendy`) staje się tekstem z JSON-em;
  `normalizuj_argumenty` zamienia taki tekst z powrotem na obiekt przed wywołaniem narzędzia.
"""
from __future__ import annotations

import copy
import json
import re

from . import __version__
from .dane_nie_polecenia import UWAGA, bezpiecznie
from .narzedzia import FUNKCJE, KLAUZULA, NARZEDZIA, PORTAL

_GEMINI_TYP = {"string": "STRING", "number": "NUMBER", "integer": "INTEGER", "boolean": "BOOLEAN",
               "array": "ARRAY", "object": "OBJECT"}


def _opis(n: dict) -> str:
    return n["description"]


# ------------------------------------------------------------------ OpenAI / ChatGPT
def openai_tools() -> list[dict]:
    """Format `tools` z OpenAI Chat Completions / Responses (type=function)."""
    return [{"type": "function", "function": {"name": n["name"], "description": _opis(n),
                                              "parameters": copy.deepcopy(n["inputSchema"])}} for n in NARZEDZIA]


# ------------------------------------------------------------------ Gemini
def _bez_wlasciwosci(s: dict) -> bool:
    return s.get("type") == "object" and not s.get("properties")


def _gemini_schemat(s: dict) -> dict:
    s = copy.deepcopy(s)
    typ = s.get("type")
    opis = s.get("description", "")
    if _bez_wlasciwosci(s) or (typ == "array" and _bez_wlasciwosci(s.get("items", {}))):
        wynik = {"type": "STRING", "description": (opis + " " if opis else "") + "(JSON jako tekst)"}
        return wynik
    wynik: dict = {"type": _GEMINI_TYP[typ]}
    if "enum" in s:
        if typ == "string":
            wynik["enum"] = [str(x) for x in s["enum"]]
        else:
            opis = (opis + " " if opis else "") + "(dozwolone: " + ", ".join(map(str, s["enum"])) + ")"
    if "default" in s:
        opis = (opis + " " if opis else "") + f"(domyślnie {json.dumps(s['default'], ensure_ascii=False)})"
    if opis:
        wynik["description"] = opis
    if typ == "array":
        wynik["items"] = _gemini_schemat(s.get("items", {"type": "number"}))
    if typ == "object":
        wynik["properties"] = {k: _gemini_schemat(v) for k, v in s["properties"].items()}
        if s.get("required"):
            wynik["required"] = list(s["required"])
    return wynik


def gemini_declarations() -> dict:
    """`tools[0]` dla Gemini API: {"functionDeclarations": [...]} (schemat w podzbiorze OpenAPI)."""
    dekl = []
    for n in NARZEDZIA:
        params = _gemini_schemat(n["inputSchema"])
        if not params.get("properties"):
            params = None
        d = {"name": n["name"], "description": _opis(n)}
        if params:
            d["parameters"] = params
        dekl.append(d)
    return {"functionDeclarations": dekl}


def normalizuj_argumenty(nazwa: str, args: dict | None) -> dict:
    """Tekst z JSON-em w polach obiektowych/tablicowych (Gemini, formularze HTTP) → obiekt; reszta bez zmian."""
    args = dict(args or {})
    schemat = next(n["inputSchema"] for n in NARZEDZIA if n["name"] == nazwa)
    for k, s in schemat.get("properties", {}).items():
        if s.get("type") in ("object", "array") and isinstance(args.get(k), str) and args[k].strip():
            try:
                args[k] = json.loads(args[k])
            except json.JSONDecodeError as e:
                raise ValueError(f"`{k}`: oczekiwano JSON ({e.msg})") from None
    return args


def wywolaj(nazwa: str, args: dict | None) -> dict:
    """Wspólne wywołanie dla adapterów (OpenAI, Gemini, HTTP): walidacja nazwy + normalizacja + narzędzie."""
    if nazwa not in FUNKCJE:
        raise KeyError("nieznane narzędzie" + (f": {nazwa}" if re.fullmatch(r"\w{1,64}", str(nazwa)) else ""))
    odp, pominieto = bezpiecznie(FUNKCJE[nazwa], normalizuj_argumenty(nazwa, args))      # najpierw rozpakowanie list podanych jako tekst JSON, potem czyszczenie
    return {**odp, "dane_uzytkownika": UWAGA} if pominieto else odp


# ------------------------------------------------------------------ OpenAPI 3.1
ODPOWIEDZ = {
    "type": "object",
    "required": ["wynik", "zrodla", "stan_danych", "klauzula"],
    "properties": {
        "wynik": {"description": "Wynik wyliczenia (struktura zależy od narzędzia)"},
        "zrodla": {"type": "array", "items": {"type": "string"}, "description": "Akty prawne i źródła danych"},
        "stan_danych": {"type": "string", "description": "Data stanu prawa i ofert"},
        "klauzula": {"type": "string"},
        "zalozenia_i_uwagi": {"type": "array", "items": {"type": "string"}},
        "policz_w_przegladarce": {"type": "string", "description": "Link do kalkulatora w przeglądarce"},
        "serwer": {"type": "string"},
        "dane_uzytkownika": {"type": "string", "description": "Jest tylko wtedy, gdy pominięto podejrzany tekst z wejścia"},
    },
}
BLAD = {"type": "object", "required": ["blad"], "properties": {"blad": {"type": "string"}}}


def openapi_3_1(serwer: str = "http://localhost:8765") -> dict:
    sciezki = {}
    for n in NARZEDZIA:
        sciezki[f"/narzedzia/{n['name']}"] = {"post": {
            "operationId": n["name"],
            "summary": n.get("title", n["name"]),
            "description": _opis(n),
            "requestBody": {"required": True, "content": {"application/json": {"schema": copy.deepcopy(n["inputSchema"])}}},
            "responses": {
                "200": {"description": "Wyliczenie", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Odpowiedz"}}}},
                "400": {"description": "Błędne dane wejściowe", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Blad"}}}},
            },
        }}
    return {
        "openapi": "3.1.0",
        "info": {"title": "polski-finanse-mcp: polskie finanse osobiste 2027", "version": __version__,
                 "description": f"{len(NARZEDZIA)} deterministycznych wyliczeń (OKI, IKE, IKZE, obligacje MF, PPK, PIT-38 i inne), te same "
                                "co w serwerze MCP. Każda odpowiedź podaje źródła, stan danych i klauzulę. " + KLAUZULA,
                 "license": {"name": "MIT", "identifier": "MIT"}},
        "externalDocs": {"description": "Kalkulatory w przeglądarce", "url": PORTAL},
        "servers": [{"url": serwer, "description": "finanse-pl http (lokalnie); dla Custom GPT podmień na publiczny HTTPS"}],
        "paths": sciezki,
        "components": {"schemas": {"Odpowiedz": ODPOWIEDZ, "Blad": BLAD}},
    }


# ------------------------------------------------------------------ YAML bez zależności
def _yaml_skalar(v) -> str:
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return json.dumps(v)
    return json.dumps(str(v), ensure_ascii=False)  # cudzysłów JSON = poprawny skalar YAML


_ZAREZERWOWANE = {"y", "n", "yes", "no", "on", "off", "true", "false", "null"}


def _yaml_klucz(k) -> str:
    k = str(k)
    if re.fullmatch(r"[A-Za-z_$][A-Za-z0-9_]*", k) and k.lower() not in _ZAREZERWOWANE:
        return k
    return _yaml_skalar(k)


def do_yaml(v, wciecie: int = 0) -> str:
    """Prosty emiter YAML (podzbiór: mapy, listy, skalary w cudzysłowie JSON). Wynik czyta każdy parser YAML 1.2."""
    pre = "  " * wciecie
    linie = []
    if isinstance(v, dict):
        if not v:
            return pre + "{}\n"
        for k, w in v.items():
            klucz = _yaml_klucz(k)
            if isinstance(w, (dict, list)) and w:
                linie.append(f"{pre}{klucz}:\n" + do_yaml(w, wciecie + 1))
            else:
                linie.append(f"{pre}{klucz}: {_yaml_skalar(w) if not isinstance(w, (dict, list)) else ('{}' if isinstance(w, dict) else '[]')}\n")
    elif isinstance(v, list):
        for w in v:
            if isinstance(w, (dict, list)) and w:
                tekst = do_yaml(w, wciecie + 1)
                linie.append(f"{pre}- " + tekst.lstrip(" "))
            else:
                linie.append(f"{pre}- {_yaml_skalar(w) if not isinstance(w, (dict, list)) else ('{}' if isinstance(w, dict) else '[]')}\n")
    else:
        linie.append(pre + _yaml_skalar(v) + "\n")
    return "".join(linie)


def pliki() -> dict[str, str]:
    """Nazwa pliku w `schemas/` → treść (deterministycznie)."""
    js = lambda o: json.dumps(o, ensure_ascii=False, indent=2) + "\n"
    return {
        "openai_tools.json": js(openai_tools()),
        "gemini_declarations.json": js(gemini_declarations()),
        "openapi_3_1.yaml": "# Wygenerowane: python scripts/eksportuj_schematy.py (nie edytuj ręcznie)\n" + do_yaml(openapi_3_1()),
    }
