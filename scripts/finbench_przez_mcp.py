"""Liczy cały FinBench PL 2027 przez prawdziwy serwer po stdio: wersję 500 + 100 albo starszą 250 + 30.

    python scripts/finbench_przez_mcp.py <folder z finbench_2027_500.json i finbench_cfo_100.json albo z finbench_2027_v2.json i finbench_cfo_30.json>
    python scripts/finbench_przez_mcp.py <folder z finbench_2027_1000.json> --tysiac [--probka 200] [--ziarno 976]
    python scripts/finbench_przez_mcp.py <folder z finbench_2027_3000.json> --sprawy

`--tysiac`: każde pytanie z wersji 1000 (albo losowa próbka, ta sama przy tym samym ziarnie) liczy narzędzie zapisane przy pytaniu albo reguły serwera; wynik ma się zgadzać z kluczem w granicach tolerancji.

`--sprawy`: wersja 3000, czyli 1000 pytań jak wyżej i 2000 spraw. Sprawa jest dobra, gdy zgadza się każdy z jej wyników, a kolejne biorą wyniki policzone przez serwer, nie klucz.

Każda funkcja w regule pytania to osobne `tools/call` do `policz_regule_pl`. Gdy pytanie wskazuje własne narzędzie (`narzedzie_mcp`), liczy je też to narzędzie.
Osobno liczy, na ile pytań odpowiadają same własne narzędzia, bez `policz_regule_pl` (przypisanie w `wlasne_narzedzia.py`). Pytania z samym działaniem, bez żadnej reguły, nie są zaliczane narzędziom.
Reguły są działaniami z pliku testu, więc podawaj tylko pliki FinBench z własnego repozytorium albo z policzfinanse.pl.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
from finanse_pl_mcp import reguly  # noqa: E402  (tylko nazwy funkcji i kolejność parametrów)
from wlasne_narzedzia import WLASNE, Brak  # noqa: E402

PLIKI = (("finbench_2027_500.json", "finbench_cfo_100.json"), ("finbench_2027_v2.json", "finbench_cfo_30.json"))


class Serwer:
    def __init__(self):
        self.p = subprocess.Popen([sys.executable, "-m", "finanse_pl_mcp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding="utf-8",
                                  env=dict(os.environ, PYTHONPATH=str(SRC), PYTHONUTF8="1"))
        self.nr = 0
        self._pytaj("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "finbench", "version": "1"}})

    def _pytaj(self, metoda: str, parametry: dict) -> dict:
        self.nr += 1
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.nr, "method": metoda, "params": parametry}) + "\n")
        self.p.stdin.flush()
        d = json.loads(self.p.stdout.readline())
        if "error" in d:
            raise RuntimeError(d["error"])
        return d["result"]

    def narzedzie(self, nazwa: str, dane: dict) -> dict:
        w = self._pytaj("tools/call", {"name": nazwa, "arguments": dane})
        if w.get("isError"):
            raise RuntimeError(w["content"][0]["text"])
        return json.loads(w["content"][0]["text"])["wynik"]

    def zamknij(self):
        self.p.stdin.close()
        self.p.wait(10)


def _pole(d, sciezka: str):
    """`a.b[klucz=wartosc].c`: wybiera pozycję listy po wartości pola."""
    for k in sciezka.split("."):
        k, _, filtr = k.partition("[")
        d = d[int(k)] if isinstance(d, list) else d[k]
        if filtr:
            pole, wartosc = filtr.rstrip("]").split("=")
            d = next(x for x in d if str(x[pole]) == wartosc)
    return d


def policz(folder: Path) -> dict:
    import inspect
    s = Serwer()
    wywolania = [0]

    def zdalna(nazwa):
        parametry = list(inspect.signature(reguly.FUNKCJE[nazwa]).parameters)

        def f(*a, **k):
            wywolania[0] += 1
            return s.narzedzie("policz_regule_pl", {"funkcja": nazwa, "dane": {**dict(zip(parametry, a)), **k}})["odpowiedz"]
        return f
    f = {n: zdalna(n) for n in reguly.FUNKCJE}

    class Pola(dict):
        """Wynik własnego narzędzia pod nazwami pól biblioteki. Pole, którego narzędzie nie podaje, to brak, a nie zero."""
        def __missing__(self, k):
            raise Brak(k)

    def wlasna(nazwa):
        def g(*a, **k):
            if nazwa not in WLASNE:
                raise Brak(nazwa)
            narz, dane, pola = WLASNE[nazwa](*a, **k)
            r = s.narzedzie(narz, dane)
            return Pola({p: _pole(r, sc) for p, sc in pola.items()})
        return g
    g = {n: wlasna(n) for n in reguly.FUNKCJE}
    licz = lambda regula, w, f=f: float(eval(regula, {"__builtins__": {}, **f, "w": w, "round": round, "min": min, "max": max, "next": next, "range": range, "int": int, "math": math}))
    bledy, wlasne, dobre, tylko_dzialanie, same_wlasne, zle_wlasne = [], 0, 0, 0, 0, []
    plik_q, plik_c = next(p for p in PLIKI if (folder / p[0]).exists())
    pytania = json.loads((folder / plik_q).read_text(encoding="utf-8"))["pytania"]
    for q in pytania:
        bez_reguly = not any(f"{n}(" in q["regula"] for n in reguly.FUNKCJE)
        tylko_dzialanie += bez_reguly and not q.get("narzedzie_mcp")
        try:
            if q.get("narzedzie_mcp"):
                same_wlasne += 1
            elif not bez_reguly:
                y = licz(q["regula"], {}, g)
                if abs(y - q["odpowiedz"]) <= q["tolerancja"]:
                    same_wlasne += 1
                else:
                    zle_wlasne.append(f"{q['id']}: własne narzędzie {y} zamiast {q['odpowiedz']}")
        except (Brak, RuntimeError):
            pass
        try:
            x = licz(q["regula"], {})
            ok = abs(x - q["odpowiedz"]) <= q["tolerancja"]
            if not ok:
                bledy.append(f"{q['id']}: {x} zamiast {q['odpowiedz']}")
            n = q.get("narzedzie_mcp")
            if n:
                wlasne += 1
                y = float(_pole(s.narzedzie(n["nazwa"], n["dane"]), n["pole"])) * n.get("mnoznik", 1)
                if abs(y - q["odpowiedz"]) > q["tolerancja"]:
                    ok = False
                    bledy.append(f"{q['id']} przez {n['nazwa']}: {y} zamiast {q['odpowiedz']}")
            dobre += ok
        except Exception as e:  # noqa: BLE001  (raport ma pokazać każde pytanie)
            bledy.append(f"{q['id']}: {type(e).__name__} {e}"[:200])
    sytuacje = 0
    lista_c = json.loads((folder / plik_c).read_text(encoding="utf-8"))["sytuacje"]
    for c in lista_c:
        w, ok = {}, True
        for q in c["pytania"]:
            try:
                w[q["nr"]] = licz(q["regula"], w)
                if abs(w[q["nr"]] - q["odpowiedz"]) > q["tolerancja"]:
                    ok = False
                    bledy.append(f"{c['id']}.{q['nr']}: {w[q['nr']]} zamiast {q['odpowiedz']}")
            except Exception as e:  # noqa: BLE001
                ok = False
                bledy.append(f"{c['id']}.{q['nr']}: {type(e).__name__} {e}"[:200])
        sytuacje += ok
    s.zamknij()
    return {"pytania": dobre, "sytuacje": sytuacje, "przez_wlasne_narzedzie": wlasne, "wywolan_reguly": wywolania[0], "bledy": bledy + zle_wlasne,
            "pytan": len(pytania), "sytuacji": len(lista_c), "tylko_dzialanie": tylko_dzialanie, "samymi_wlasnymi": same_wlasne}


def policz_tysiac(folder: Path, probka: int | None = None, ziarno: int = 976, plik: str = "finbench_2027_1000.json") -> dict:
    """Trzy sposoby i trzy osobne liczniki: narzędzie zapisane przy pytaniu, reguły przez `policz_regule_pl`, samo działanie (serwer nic w nim nie liczy).
    Przy pytaniach „nie zgaduj” serwer liczy oba warianty z klucza, a tam, gdzie pytanie zakłada coś nieprawdziwego, nie ma czego liczyć."""
    import inspect
    import random
    pytania = json.loads((folder / plik).read_text(encoding="utf-8"))["pytania"]
    if probka:
        pytania = random.Random(ziarno).sample(pytania, probka)
    s, w, bledy, narzedzia = Serwer(), {"narzedzie": 0, "reguly": 0, "samo_dzialanie": 0, "bez_liczenia": 0}, [], set()

    def zdalna(nazwa):
        parametry = list(inspect.signature(reguly.FUNKCJE[nazwa]).parameters)
        return lambda *a, **k: s.narzedzie("policz_regule_pl", {"funkcja": nazwa, "dane": {**dict(zip(parametry, a)), **k}})["odpowiedz"]
    f = {n: zdalna(n) for n in reguly.FUNKCJE}
    licz = lambda r: float(eval(r, {"__builtins__": {}, **f, "round": round, "min": min, "max": max, "sum": sum, "abs": abs, "next": next, "range": range, "int": int, "math": math, "ceil": math.ceil}))
    ma_regule = lambda r: any(f"{n}(" in r for n in reguly.FUNKCJE)
    for q in pytania:
        n = q.get("narzedzie_mcp")
        try:
            if n:
                narzedzia.add(n["nazwa"])
                sposob, pary = "narzedzie", [(float(_pole(s.narzedzie(n["nazwa"], n["dane"]), n["pole"])) * n.get("mnoznik", 1), q["odpowiedz"], q["tolerancja"])]
            elif q["regula"]:
                sposob, pary = "reguly" if ma_regule(q["regula"]) else "samo_dzialanie", [(licz(q["regula"]), q["odpowiedz"], q["tolerancja"])]
            else:
                war = q.get("warianty") or []
                sposob, pary = "reguly" if any(ma_regule(x["regula"]) for x in war) else "samo_dzialanie" if war else "bez_liczenia", [(licz(x["regula"]), x["wynik"], 0.01) for x in war]
            zle = [f"{q['id']}: {a} zamiast {b}" for a, b, t in pary if abs(a - b) > t]
        except Exception as e:  # noqa: BLE001
            zle = [f"{q['id']}: {type(e).__name__} {e}"[:200]]
        bledy += zle
        w[sposob] += not zle
    s.zamknij()
    return {"pytan": len(pytania), **w, "bledy": bledy, "narzedzia": sorted(narzedzia)}


def policz_sprawy(sprawy: list[dict]) -> dict:
    """Każda reguła idzie przez `policz_regule_pl`. `bez_serwera` liczy kroki, które są samym działaniem na wcześniejszych wynikach."""
    import inspect
    s, dobre, bledy, wywolan, bez_serwera = Serwer(), 0, [], [0], 0

    def zdalna(nazwa):
        parametry = list(inspect.signature(reguly.FUNKCJE[nazwa]).parameters)

        def f(*a, **k):
            wywolan[0] += 1
            return s.narzedzie("policz_regule_pl", {"funkcja": nazwa, "dane": {**dict(zip(parametry, a)), **k}})["odpowiedz"]
        return f
    f = {n: zdalna(n) for n in reguly.FUNKCJE}
    for c in sprawy:
        w, zle = {}, []
        for q in c["pytania"]:
            bez_serwera += not any(f"{n}(" in q["regula"] for n in reguly.FUNKCJE)
            try:
                w[q["nr"]] = round(float(eval(q["regula"], {"__builtins__": {}, **f, "w": w, "round": round, "min": min, "max": max, "int": int, "math": math})), 9) + 0.0  # reszty z odejmowania ułamków dwójkowych, dużo poniżej grosza
                if abs(round(w[q["nr"]], 2) - q["odpowiedz"]) > q["tolerancja"]:
                    zle.append(f"{c['id']}.{q['nr']}: {w[q['nr']]} zamiast {q['odpowiedz']}")
            except Exception as e:  # noqa: BLE001
                zle.append(f"{c['id']}.{q['nr']}: {type(e).__name__} {e}"[:200])
                break
        dobre += not zle
        bledy += zle
    s.zamknij()
    return {"spraw": len(sprawy), "dobrych": dobre, "krokow": sum(len(c["pytania"]) for c in sprawy), "bez_serwera": bez_serwera, "wywolan": wywolan[0], "bledy": bledy}


if __name__ == "__main__":
    if "--sprawy" in sys.argv and len(sys.argv) == 3:
        folder, plik = Path(next(a for a in sys.argv[1:] if a != "--sprawy")), "finbench_2027_3000.json"
        q, c = policz_tysiac(folder, plik=plik), policz_sprawy(json.loads((folder / plik).read_text(encoding="utf-8"))["sprawy"])
        dobre_q = q["narzedzie"] + q["reguly"] + q["samo_dzialanie"] + q["bez_liczenia"]
        print(f"{dobre_q + c['dobrych']}/{q['pytan'] + c['spraw']} zadań bez rozbieżności: {dobre_q}/{q['pytan']} pytań i {c['dobrych']}/{c['spraw']} spraw")
        print(f"pytania: {q['narzedzie']} narzędziem zapisanym przy pytaniu, {q['reguly']} regułami, {q['samo_dzialanie']} samym działaniem bez serwera, {q['bez_liczenia']} zakłada nieprawdę i nie ma czego liczyć")
        print(f"sprawy: {c['krokow']} kroków, {c['wywolan']} wywołań policz_regule_pl, {c['bez_serwera']} kroków to samo działanie na wcześniejszych wynikach")
        print("\n".join(q["bledy"] + c["bledy"]))
        raise SystemExit(bool(q["bledy"] or c["bledy"]))
    if "--tysiac" in sys.argv:
        import argparse
        p = argparse.ArgumentParser()
        p.add_argument("folder", type=Path)
        p.add_argument("--tysiac", action="store_true")
        p.add_argument("--probka", type=int)
        p.add_argument("--ziarno", type=int, default=976)
        a = p.parse_args()
        w = policz_tysiac(a.folder, a.probka, a.ziarno)
        policzone = w["narzedzie"] + w["reguly"]
        print(f"{policzone + w['samo_dzialanie'] + w['bez_liczenia']}/{w['pytan']} pytań bez rozbieżności, w tym {policzone} policzył serwer")
        print(f"narzędziem zapisanym przy pytaniu: {w['narzedzie']} ({len(w['narzedzia'])} różnych), regułami: {w['reguly']}, samo działanie bez serwera: {w['samo_dzialanie']}, pytanie zakłada nieprawdę i nie ma czego liczyć: {w['bez_liczenia']}")
        print("\n".join(w["bledy"]))
        raise SystemExit(bool(w["bledy"]))
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    w = policz(Path(sys.argv[1]))
    n = w["pytan"]
    print(f"{w['pytania']}/{n} pytań i {w['sytuacje']}/{w['sytuacji']} sytuacji zgodnych; {w['wywolan_reguly']} wywołań policz_regule_pl")
    print(f"z tego {w['tylko_dzialanie']} pytań to samo działanie, bez reguły: serwer niczego w nich nie liczy")
    print(f"własne narzędzia, bez policz_regule_pl: {w['samymi_wlasnymi']}/{n} ({100 * w['samymi_wlasnymi'] / n:.1f}%); {w['przez_wlasne_narzedzie']} pytań wskazuje narzędzie w pliku testu")
    print("\n".join(w["bledy"]))
    raise SystemExit(bool(w["bledy"]) or w["pytania"] != n or w["sytuacje"] != w["sytuacji"])
