"""Te same złote wektory w Pythonie i TypeScripcie: każde pole zgodne z wzorcem i między językami. Exit 1 = rozjazd.

    python scripts/sprawdz_zgodnosc_core.py      # potrzebny Node 22.18 albo nowszy

Tolerancja: poniżej 0,01 zł dla kwot i poniżej 0,0001 (0,01 pp) dla stóp. Liczby całkowite, prawda/fałsz i puste pola muszą być równe.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "packages/polski-finanse-core-py/src"))
sys.path.insert(0, str(REPO / "src"))
from finanse_pl_mcp import reguly  # noqa: E402
from polski_finanse_core import FUNKCJE as CORE  # noqa: E402

FUNKCJE = {**CORE, **{f"reguly.{n}": (lambda d, f=f: f(**d)) for n, f in reguly.FUNKCJE.items()}}

STOPY = {"mnoznik_cen", "realnie", "kwotowo", "mediana", "oplata", "dsti_dzis", "dsti_po_zmianie", "percentyl", "percentyl_bez_poprawki_na_ceny", "a_starcza_na_lat", "b_starcza_na_lat", "c_starcza_na_lat", "akcje_obligacje", "akcje_zloto", "akcje_gotowka", "obligacje_zloto", "obligacje_gotowka", "zloto_gotowka", "strata_realna", "zabraklo",
         "spadek_typowy", "spadek_trudny", "spadek_w_historii", "stawka", "stopa", "rocznie", "najwiekszy_spadek"}
CALE = {"doplata_zl", "podatek_zl", "podstawa_zl", "miesiecy", "miesiecy_krocej", "coast_za_miesiecy", "raty_miesiecy", "lawina_miesiecy", "kula_miesiecy", "miesiecy_po_spadku"}


def python(w: dict):
    try:
        return FUNKCJE[w["funkcja"]](w["dane"])
    except ValueError:
        return "blad"


def typescript() -> list:
    node = shutil.which("node")
    if not node:
        raise SystemExit("brak Node.js: zainstaluj wersję 22.18 albo nowszą")
    r = subprocess.run([node, "--no-warnings", str(REPO / "scripts/wektory_core.ts")], capture_output=True, encoding="utf-8")
    if r.returncode:
        raise SystemExit(r.stderr)
    return json.loads(r.stdout)


def roznice(a, b, pola=None) -> tuple:
    """(lista rozjazdów, największa różnica kwoty, największa różnica stopy). `pola`: porównaj tylko te."""
    if isinstance(a, str) or isinstance(b, str):
        return ([] if a == b else [f"{a!r} i {b!r}"]), 0.0, 0.0
    if pola is None and set(a) != set(b):
        return [f"inne pola: {sorted(set(a) ^ set(b))}"], 0.0, 0.0
    zle, kwoty, stopy = [], 0.0, 0.0
    for k in pola or a:
        x, y = a.get(k, "brak"), b.get(k, "brak")
        if any(isinstance(v, (bool, str)) or v is None for v in (x, y)) or k in CALE:
            zle += [] if x == y else [f"{k}: {x} i {y}"]
            continue
        if isinstance(x, list) and isinstance(y, list) and len(x) == len(y) and x and isinstance(x[0], dict):     # np. lata obok siebie
            for i, (p, q) in enumerate(zip(x, y)):
                z, a1, b1 = roznice(p, q)
                zle, kwoty, stopy = zle + [f"{k}[{i}].{o}" for o in z], max(kwoty, a1), max(stopy, b1)
            continue
        if isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
            r = max((abs(a - b) for a, b in zip(x, y)), default=0.0)
        else:
            r = abs(x - y)
        if k in STOPY:
            stopy = max(stopy, r)
        else:
            kwoty = max(kwoty, r)
        if not r < (0.0001 if k in STOPY else 0.01):
            zle.append(f"{k}: {x} i {y}")
    return zle, kwoty, stopy


def sprawdz() -> dict:
    wektory = json.loads((REPO / "packages/golden_vectors_v2027.json").read_text(encoding="utf-8"))["wektory"]
    ts, bledy, kwoty, stopy = typescript(), [], 0.0, 0.0
    if len(ts) != len(wektory):
        raise SystemExit(f"TypeScript policzył {len(ts)} z {len(wektory)} wektorów")
    for w, z_ts in zip(wektory, ts):
        z_py, wzor = python(w), "blad" if w.get("blad") else w["wynik"]
        pola = None if w["wzorzec"] == "serwer" or wzor == "blad" else list(wzor)
        if w["wzorzec"] == "wyrocznia":     # tu nie ma tolerancji: każde pole ma być identyczne
            bledy += [f"{w['id']}: wzorzec {wzor}, Python {z_py}, TypeScript {z_ts}"] if not wzor == z_py == z_ts else []
            continue
        for nazwa, a, b, p in (("Python i TypeScript", z_py, z_ts, None), ("wzorzec i Python", wzor, z_py, pola), ("wzorzec i TypeScript", wzor, z_ts, pola)):
            zle, k, s = roznice(a, b, p)
            kwoty, stopy = max(kwoty, k), max(stopy, s)
            bledy += [f"{w['id']} {nazwa}: {x}" for x in zle]
    return {"wektorow": len(wektory), "bledy": bledy, "max_kwota": kwoty, "max_stopa": stopy, "funkcje": sorted({w["funkcja"] for w in wektory})}


if __name__ == "__main__":
    d = sprawdz()
    print("\n".join(d["bledy"][:40]))
    zle = len({b.split()[0] for b in d["bledy"]})
    print(f"{d['wektorow'] - zle}/{d['wektorow']} wektorów zgodnych; największa różnica: {d['max_kwota']:.2g} zł i {100 * d['max_stopa']:.2g} pp")
    sys.exit(1 if d["bledy"] or set(d["funkcje"]) != set(FUNKCJE) else 0)
