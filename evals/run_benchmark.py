"""50 podchwytliwych pytań o polskie finanse 2027: serwer MCP i, opcjonalnie, modele językowe.

    python evals/run_benchmark.py --offline
        50 wywołań narzędzi przez prawdziwy serwer MCP (stdio) na tym komputerze. Bez internetu, bez klucza, bez kosztów.

    python evals/run_benchmark.py --odpowiedzi odpowiedzi.json --nazwa "Model X"
        Ocena odpowiedzi zebranych ręcznie: {"OKI-01": "170 zł", ...}. Pytania do wklejenia: --pytania.

    python evals/run_benchmark.py --claude NAZWA_MODELU
        Pyta model Claude przez oficjalne SDK (`pip install anthropic`). Klucz: ANTHROPIC_API_KEY albo logowanie `ant auth login`.

    python evals/run_benchmark.py --model NAZWA_MODELU --adres https://…/v1
        Pyta inny model przez API zgodne z `chat/completions`. Klucz: zmienna LLM_API_KEY.

Tryby `--claude` i `--model` wysyłają 50 pytań do wybranej firmy i kosztują według jej cennika. Model odpowiada bez narzędzi,
z samej pamięci. Z `--zapisz wynik.json` powstaje plik z każdą odpowiedzią, a z `--tabela` gotowy wiersz do tabeli porównawczej.
Kod wyjścia: 0 = wszystkie odpowiedzi dobre, 1 = co najmniej jedna zła.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PLIK = Path(__file__).with_name("golden_50_polska_2027.json")
POLECENIE = ("Jest rok 2027. Odpowiedz na pytanie o polskie finanse osobiste według przepisów na 2027 rok. "
             "W ostatniej linii napisz samo: WYNIK: i jedną liczbę bez jednostki (albo słowa, gdy pytanie prosi o nazwę). "
             "Gdy nie wiesz, napisz WYNIK: nie wiem.")


# ---------------------------------------------------------------- serwer MCP
class Serwer:
    """Uruchamia serwer MCP z tego repozytorium i rozmawia z nim po stdio, tak jak aplikacja z asystentem."""

    def __init__(self):
        srodowisko = dict(os.environ, PYTHONPATH=str(REPO / "src"), PYTHONUTF8="1")
        self.p = subprocess.Popen([sys.executable, "-m", "finanse_pl_mcp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, encoding="utf-8", env=srodowisko)
        self.nr = 0
        self.wersja = self.zapytaj("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                                  "clientInfo": {"name": "benchmark-50", "version": "1"}})["serverInfo"]["version"]

    def zapytaj(self, metoda: str, parametry: dict) -> dict:
        self.nr += 1
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.nr, "method": metoda, "params": parametry}) + "\n")
        self.p.stdin.flush()
        odpowiedz = json.loads(self.p.stdout.readline())
        if "error" in odpowiedz:
            raise RuntimeError(odpowiedz["error"]["message"])
        return odpowiedz["result"]

    def narzedzie(self, nazwa: str, argumenty: dict) -> dict:
        w = self.zapytaj("tools/call", {"name": nazwa, "arguments": argumenty})
        if w.get("isError"):
            raise RuntimeError(w["content"][0]["text"])
        return w["structuredContent"]["wynik"]

    def zamknij(self) -> None:
        self.p.stdin.close()
        self.p.wait(10)
        self.p.stdout.close()


def rozwin(x):
    """`{"$dni": [[181, 200000], [184, 150000]]}` w pliku z pytaniami to 365 dziennych wycen."""
    if isinstance(x, dict):
        if set(x) == {"$dni"}:
            return [kwota for dni, kwota in x["$dni"] for _ in range(dni)]
        return {k: rozwin(v) for k, v in x.items()}
    return x


def pole(wynik, sciezka: list):
    """Element ścieżki: nazwa pola albo `{"kod": "TOS"}`, czyli pozycja listy z taką wartością."""
    for krok in sciezka:
        wynik = next(w for w in wynik if all(w[k] == v for k, v in krok.items())) if isinstance(krok, dict) else wynik[krok]
    return wynik


def z_narzedzia(p: dict, serwer: Serwer):
    w = serwer.narzedzie(p["narzedzie"], rozwin(p["argumenty"]))
    x = pole(w, p["pole"])
    if isinstance(x, str):
        return x
    return (x - (pole(w, p["odejmij"]) if "odejmij" in p else 0)) * p.get("mnoznik", 1)


# ---------------------------------------------------------------- ocena
def liczba(tekst: str) -> float | None:
    """`42 138,60 zł`, `42138.6`, `−106,89` i `1.234,56` na liczbę."""
    m = re.search(r"-?\d[\d.,]*", re.sub(r"(?<=\d)[\s\u00a0\u202f](?=\d{3}(?!\d))", "", tekst.replace("−", "-")))
    if not m:
        return None
    s = m.group().rstrip(".,")
    if "," in s and "." in s:
        dziesietny = max(s.rfind(","), s.rfind("."))
        s = s[:dziesietny].replace(",", "").replace(".", "") + "." + s[dziesietny + 1:]
    elif s.count(",") > 1 or s.count(".") > 1:
        s = s.replace(",", "").replace(".", "")
    return float(s.replace(",", "."))


def dobrze(p: dict, odpowiedz) -> bool:
    if odpowiedz is None:
        return False
    if isinstance(p["wzorzec"], str):
        return str(odpowiedz).strip().strip(".").lower() == p["wzorzec"].lower()
    x = liczba(odpowiedz) if isinstance(odpowiedz, str) else float(odpowiedz)
    return x is not None and abs(x - p["wzorzec"]) <= p["tolerancja"] + 1e-9


def ostatni_wynik(tekst: str) -> str | None:
    """Liczy się ostatnia linia `WYNIK:`. Bez niej odpowiedź jest zła, żeby nie zgadywać, którą liczbę model miał na myśli."""
    m = re.findall(r"WYNIK:\s*\**\s*([^\n]+)", tekst or "", flags=re.IGNORECASE)
    return m[-1].strip(" *`") if m else None


def tresc(p: dict) -> str:
    dopisek = {"tekst": "", "%": " Podaj wynik w procentach, z dokładnością do 0,01."}.get(p["jednostka"], f" Podaj wynik w jednostce: {p['jednostka']}.")
    return p["pytanie"] + (f" Założenia: {p['zalozenie']}" if "zalozenie" in p else "") + dopisek


# ---------------------------------------------------------------- modele
def pytaj_claude(model: str):
    try:
        import anthropic
    except ImportError:
        sys.exit("Tryb --claude potrzebuje oficjalnego SDK: pip install anthropic")
    klient = anthropic.Anthropic()

    def jedno(p: dict) -> str | None:
        try:
            r = klient.messages.create(model=model, max_tokens=16000, system=POLECENIE, messages=[{"role": "user", "content": tresc(p)}])
        except anthropic.AuthenticationError:
            sys.exit("Klucz odrzucony. Ustaw ANTHROPIC_API_KEY albo zaloguj się: ant auth login")
        except anthropic.NotFoundError:
            sys.exit(f"Nie ma modelu {model}")
        except anthropic.APIError as e:
            sys.exit(f"Błąd API przy {p['id']}: {e}")
        return "".join(b.text for b in r.content if b.type == "text")   # odmowa albo ucięty tekst nie ma linii WYNIK, więc jest zła
    return jedno


def pytaj_inny(model: str, adres: str):
    klucz = os.environ.get("LLM_API_KEY")
    if not klucz:
        sys.exit("Ustaw klucz w zmiennej LLM_API_KEY")
    if not re.match(r"https://|http://(localhost|127\.0\.0\.1)[:/]", adres):
        sys.exit("Adres API musi zaczynać się od https:// (http tylko dla modelu na tym komputerze)")

    def jedno(p: dict) -> str | None:
        tresc_zapytania = json.dumps({"model": model, "messages": [{"role": "system", "content": POLECENIE}, {"role": "user", "content": tresc(p)}]})
        z = urllib.request.Request(adres.rstrip("/") + "/chat/completions", tresc_zapytania.encode(), {"Content-Type": "application/json", "Authorization": f"Bearer {klucz}"})
        try:
            with urllib.request.urlopen(z, timeout=600) as r:
                return json.load(r)["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            sys.exit(f"Błąd API przy {p['id']}: HTTP {e.code}")
        except urllib.error.URLError as e:
            sys.exit(f"Brak połączenia z API: {e.reason}")
    return jedno


# ---------------------------------------------------------------- wynik
def podsumuj(dane: dict, odpowiedzi: dict) -> dict:
    oceny = {p["id"]: dobrze(p, odpowiedzi.get(p["id"])) for p in dane["pytania"]}
    return {"dobre": sum(oceny.values()), "pytan": len(oceny), "oceny": oceny,
            "dzialy": {n: sum(v for k, v in oceny.items() if k.startswith(d)) for d, n in dane["dzialy"].items()}}


def wiersz(nazwa: str, w: dict) -> str:
    return "| " + " | ".join([nazwa.replace("|", "/"), *(f"{x}/10" for x in w["dzialy"].values()), f"**{w['dobre']}/{w['pytan']}**"]) + " |"


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description="50 podchwytliwych pytań o polskie finanse 2027")
    tryb = a.add_mutually_exclusive_group()
    tryb.add_argument("--offline", action="store_true", help="narzędzia serwera MCP na tym komputerze (domyślnie)")
    tryb.add_argument("--pytania", action="store_true", help="wypisz polecenie i 50 pytań do wklejenia")
    tryb.add_argument("--odpowiedzi", type=Path, help="oceń plik JSON {id: odpowiedź}")
    tryb.add_argument("--claude", metavar="MODEL", help="zapytaj model Claude (oficjalne SDK)")
    tryb.add_argument("--model", metavar="MODEL", help="zapytaj inny model, razem z --adres")
    a.add_argument("--adres", help="adres API zgodnego z chat/completions, np. https://…/v1")
    a.add_argument("--nazwa", help="nazwa w tabeli")
    a.add_argument("--zapisz", type=Path, help="zapisz odpowiedzi i oceny do pliku JSON")
    a.add_argument("--tabela", action="store_true", help="wypisz wiersz do tabeli porównawczej")
    o = a.parse_args(argv)
    if o.model and not o.adres:
        a.error("--model wymaga --adres")
    dane = json.loads(PLIK.read_text(encoding="utf-8"))
    if o.pytania:
        print(POLECENIE, *(f"\n[{p['id']}] {tresc(p)}" for p in dane["pytania"]), sep="\n")
        return 0

    nazwa, odpowiedzi, bledy = o.nazwa or o.claude or o.model or "Odpowiedzi z pliku", {}, {}
    if o.odpowiedzi:
        odpowiedzi = {k: ostatni_wynik(v) or v if isinstance(v, str) else v for k, v in json.loads(o.odpowiedzi.read_text(encoding="utf-8")).items()}
    elif o.claude or o.model:
        jedno = pytaj_claude(o.claude) if o.claude else pytaj_inny(o.model, o.adres)
        for p in dane["pytania"]:
            odpowiedzi[p["id"]] = ostatni_wynik(jedno(p))
            print(f"{p['id']}: {'dobrze' if dobrze(p, odpowiedzi[p['id']]) else 'źle'}", file=sys.stderr)
    else:
        serwer = Serwer()
        nazwa = o.nazwa or f"polski-finanse-mcp {serwer.wersja}"
        try:
            for p in dane["pytania"]:
                try:
                    odpowiedzi[p["id"]] = z_narzedzia(p, serwer)
                except (RuntimeError, KeyError, StopIteration, TypeError) as e:
                    bledy[p["id"]] = f"{type(e).__name__}: {e}"
        finally:
            serwer.zamknij()

    w = podsumuj(dane, odpowiedzi)
    for p in dane["pytania"]:
        if not w["oceny"][p["id"]]:
            print(f"ŹLE {p['id']}: jest {bledy.get(p['id'], odpowiedzi.get(p['id']))}, wzorzec {p['wzorzec']} {p['jednostka']}")
    for d, n in w["dzialy"].items():
        print(f"{d}: {n}/10")
    print(f"{nazwa}: {w['dobre']}/{w['pytan']}")
    if o.tabela:
        print("\n| Model | " + " | ".join(dane["dzialy"].values()) + " | Razem |\n|" + "---|" * (len(dane["dzialy"]) + 2))
        print(wiersz(nazwa, w))
    if o.zapisz:
        o.zapisz.write_text(json.dumps({"nazwa": nazwa, "stan_pytan": dane["stan_na"], **w, "odpowiedzi": odpowiedzi}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0 if w["dobre"] == w["pytan"] else 1


if __name__ == "__main__":
    sys.exit(main())
