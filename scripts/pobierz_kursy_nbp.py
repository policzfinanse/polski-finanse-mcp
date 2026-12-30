"""Pobiera kursy średnie NBP (tabela A) od 2018 r. do pliku dla narzędzi PIT-38. Źródło: api.nbp.pl.

    python scripts/pobierz_kursy_nbp.py             # zapisuje src/finanse_pl_mcp/dane/kursy_nbp_2018_2026.json
"""
from __future__ import annotations

import json
import time
import urllib.request
from datetime import date
from pathlib import Path

CEL = Path(__file__).resolve().parents[1] / "src/finanse_pl_mcp/dane/kursy_nbp_2018_2026.json"
WALUTY = ("USD", "EUR", "GBP", "CHF")


def rok(waluta: str, r: int) -> dict:
    do = min(date(r, 12, 31), date.today())
    url = f"https://api.nbp.pl/api/exchangerates/rates/a/{waluta.lower()}/{r}-01-01/{do}/?format=json"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "polski-finanse-mcp"}), timeout=30) as o:
        return {x["effectiveDate"]: x["mid"] for x in json.load(o)["rates"]}


if __name__ == "__main__":
    kursy: dict = {w: {} for w in WALUTY}
    for w in WALUTY:
        for r in range(2018, date.today().year + 1):
            kursy[w] |= rok(w, r)
            time.sleep(0.3)
    daty = sorted(kursy["USD"])
    assert all(sorted(k) == daty for k in kursy.values()), "waluty mają różne dni"
    CEL.write_text(json.dumps({"opis": "Kursy średnie NBP, tabela A, zł za 1 jednostkę waluty", "zrodlo": "https://api.nbp.pl/", "pobrano": date.today().isoformat(),
                               "daty": daty, "kursy": {w: [k[d] for d in daty] for w, k in kursy.items()}}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(daty)} dni, {daty[0]} do {daty[-1]}, {CEL.stat().st_size // 1024} KB")
