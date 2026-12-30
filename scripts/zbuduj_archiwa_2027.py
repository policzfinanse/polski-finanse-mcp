"""Buduje dane/archiwa_2000_2026.json: stopy, kursy i złoto miesiąc po miesiącu oraz wskaźniki waloryzacji ZUS, z prywatnej bazy danych.

    python scripts/zbuduj_archiwa_2027.py <folder prywatnej bazy>             # zapisuje plik
    python scripts/zbuduj_archiwa_2027.py <folder prywatnej bazy> --sprawdz   # exit 1 = plik nie zgadza się z bazą

Czyta tylko `archiwum_publiczne.csv`. Pełny `archiwum.csv` ma dane GPW Benchmark, których nie wolno rozdawać, więc tu nie wchodzi.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

PLIK = Path(__file__).resolve().parents[1] / "src/finanse_pl_mcp/dane/archiwa_2000_2026.json"
STOPY, ZUS = "data/stopy_waluty_zloto_2000_2026", "data/waloryzacje_zus_1999_2026"


def zbuduj(baza: Path) -> dict:
    wiersze = lambda p: list(csv.DictReader((baza / p).read_text(encoding="utf-8").splitlines()))
    w, z = wiersze(f"{STOPY}/archiwum_publiczne.csv"), wiersze(f"{ZUS}/wskazniki.csv")
    m = [r["miesiac"] for r in w]
    ciagle = [f"{r}-{n:02d}" for r in range(int(m[0][:4]), int(m[-1][:4]) + 1) for n in range(1, 13)]
    if m != ciagle[ciagle.index(m[0]): ciagle.index(m[-1]) + 1]:
        raise SystemExit("w archiwum stóp brakuje miesiąca")
    opis = json.loads((baza / STOPY / "metryczka.json").read_text(encoding="utf-8"))["kolumny"]
    kolumny = [k for k in w[0] if k != "miesiac"]
    if "polstr" in kolumny:
        raise SystemExit("plik publiczny nie może mieć POLSTR")
    s = json.loads((baza / "data/makro-historia-1995-2026/gus_cpi_miesieczne_1995_2026.json").read_text(encoding="utf-8"))["serie"]["poziom_cen"]
    r0, m0 = map(int, s["od"].split("-"))
    ceny = {str(r): s["wartosci"][(r - r0) * 12 + 12 - m0] for r in range(1999, int(m[-1][:4]))}
    rok = lambda rodzaj: {r["okres"]: {"proc": float(r["wskaznik_proc"]), "akt": r["akt"], "url": r["url"]} for r in z if r["rodzaj"] == rodzaj}
    return {"opis": "Archiwa z prywatnej bazy policzfinanse.pl. Buduje scripts/zbuduj_archiwa_2027.py, nie poprawiaj ręcznie.", "od": m[0], "do": m[-1],
            "serie": {k: {"nazwa": opis[k]["nazwa"], "jednostka": opis[k]["jednostka"], "wartosci": [float(r[k]) for r in w]} for k in kolumny}, "ceny_w_grudniu": ceny, "konto": rok("konto_rok"), "subkonto": rok("subkonto_rok")}


if __name__ == "__main__":
    tekst = json.dumps(zbuduj(Path(sys.argv[1])), ensure_ascii=False, separators=(",", ":")) + "\n"
    if "--sprawdz" in sys.argv:
        ok = PLIK.exists() and PLIK.read_text(encoding="utf-8") == tekst
        print("plik aktualny" if ok else "plik jest nieaktualny")
        sys.exit(not ok)
    PLIK.write_text(tekst, encoding="utf-8", newline="\n")
    print("zapisane archiwa:", len(tekst), "znaków")
