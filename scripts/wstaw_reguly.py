"""Kopiuje pakiet polskie-reguly-finansowe (MIT, ten sam autor) do serwera i do folderu packages/.

    python scripts/wstaw_reguly.py ../polskie-reguly-finansowe             # aktualizuje kopię
    python scripts/wstaw_reguly.py ../polskie-reguly-finansowe --sprawdz   # exit 1 = kopia jest nieaktualna

Serwer nie ma zależności, więc trzyma kopię w `src/finanse_pl_mcp/reguly/`. Kopii nie edytuj ręcznie.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PY, TS = REPO / "src/finanse_pl_mcp/reguly", REPO / "packages/polskie-reguly-finansowe"


def kopie(zrodlo: Path) -> dict:
    czytaj = lambda p: p.read_text(encoding="utf-8")
    py, ts = zrodlo / "packages/py/src/polskie_reguly_finansowe", zrodlo / "packages/ts/src"
    d = {PY / p.relative_to(py): czytaj(p) for p in sorted(py.rglob("*")) if p.suffix in (".py", ".json")}
    d |= {TS / "ts" / p.name: re.sub(r"(from '\./[\w]+)\.js'", r"\1.ts'", czytaj(p)) for p in sorted(ts.glob("*.ts"))}
    return d | {TS / "golden_2027.json": czytaj(zrodlo / "vectors/golden_2027.json"), TS / "zloty_zbior_500.json": czytaj(zrodlo / "vectors/zloty_zbior_500.json"), TS / "skrajne_200.json": czytaj(zrodlo / "vectors/skrajne_200.json"), TS / "LICENSE": czytaj(zrodlo / "LICENSE")}


if __name__ == "__main__":
    pliki = kopie(Path(sys.argv[1]))
    if "--sprawdz" in sys.argv:
        stare = [p.name for p, t in pliki.items() if not p.exists() or p.read_text(encoding="utf-8") != t]
        print("nieaktualne: " + ", ".join(stare) if stare else "kopia aktualna")
        sys.exit(bool(stare))
    for p, t in pliki.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(t, encoding="utf-8", newline="\n")
    print(f"skopiowane pliki: {len(pliki)}")
