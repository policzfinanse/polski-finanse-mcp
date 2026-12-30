"""Składa trzy pliki danych dla narzędzi 98-100 z plików strony policzfinanse.pl, żeby strona i serwer mówiły to samo.

    python scripts/pobierz_dane_v81.py <folder src strony>             # zapisuje dane/
    python scripts/pobierz_dane_v81.py <folder src strony> --sprawdz   # exit 1 = dane są nieaktualne
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

DANE = Path(__file__).resolve().parents[1] / "src/finanse_pl_mcp/dane"
KOLUMNY = ("teryt", "nazwa", "osoby", "dochody", "wydatki", "dlug", "dlugProc", "ludnosc", "od2021", "migracje", "przyrost", "granice", "powiaty", "woj")


def pliki(src: Path) -> dict:
    czytaj = lambda p: json.loads((src / "data" / p).read_text(encoding="utf-8"))
    g, s, k, b, w = czytaj("rejestry/gminy.json"), czytaj("rejestry/gminy_start.json"), czytaj("koszty_miast.json"), czytaj("budzet_panstwa.json"), czytaj("badanie_klin.json")
    if len(g["teryt"]) != 2479 or len(k["miasta"]) != 18 or abs(sum(x["p"] for x in b["grupy"]) - 1) > 1e-4 or abs(sum(x["s"] for x in b["grupy"]) - 1) > 1e-4:
        raise SystemExit("dane strony są niepełne")
    return {
        "gminy_2027.json": {"opis": "Gminy: Ministerstwo Finansów (dane do kwot na 2027 r., Rb-NDS i Rb-Z za 2025 r.) i GUS (ludność 31.12.2025, 2021 i 2015).", "pobrano": s["pobrano"], "zrodla_mf": s["zrodlaMf"], "zrodla_gus": s["zrodlaGus"], **{x: g[x] for x in KOLUMNY}},
        "koszty_18_miast.json": {**k, "opis": "Ceny mieszkań NBP, oprocentowanie kredytów NBP i cenniki biletów 18 miast wojewódzkich."},
        "budzet_panstwa_2027.json": {**b, "opis": "Ustawa budżetowa na 2027 r. (tekst Sejmu) i wydatki samorządów (MF). p: część wydatków państwa, s: część wydatków samorządów.",
                                     "vat_punkty": w["punkty"], "vat_opis": "zł na rękę miesięcznie, część wydawana na zakupy, część VAT i akcyzy w cenie. Szacunek z GUS i Eurostatu."},
    }


def tekst(d: dict) -> str:
    return "{\n" + ",\n".join(f"{json.dumps(k, ensure_ascii=False)}:{json.dumps(v, ensure_ascii=False, separators=(',', ':'))}" for k, v in d.items()) + "\n}\n"


if __name__ == "__main__":
    nowe = {DANE / n: tekst(d) for n, d in pliki(Path(sys.argv[1])).items()}
    if "--sprawdz" in sys.argv:
        stare = [p.name for p, t in nowe.items() if not p.exists() or p.read_text(encoding="utf-8") != t]
        print("nieaktualne: " + ", ".join(stare) if stare else "dane aktualne")
        sys.exit(bool(stare))
    for p, t in nowe.items():
        p.write_text(t, encoding="utf-8", newline="\n")
        print(p.name, len(t.encode()) // 1024, "KB")
