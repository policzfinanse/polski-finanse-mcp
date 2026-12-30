"""dane/terminy_2027.json: terminy podatkowe, ZUS i obligacji na 2027 rok, przepisane z repozytorium z danymi (config/kalendarz_terminow_2027.json).

    python scripts/zbuduj_terminy.py <folder z danymi> [--sprawdz]   # exit 1 = plik jest nieaktualny
"""
import json
import sys
from pathlib import Path

CEL = Path(__file__).resolve().parents[1] / "src/finanse_pl_mcp/dane/terminy_2027.json"


def zbuduj(baza: Path) -> str:
    d = json.loads((baza / "config/kalendarz_terminow_2027.json").read_text(encoding="utf-8"))
    pod = lambda lista: [[p["akt"], p["artykul"], p["url"]] for p in lista]
    out = {"status_opisu": d["status_opisu"], "rok": d["rok"], "data_weryfikacji": d["data_weryfikacji"], "przesuniecia": {k: pod(v) for k, v in d["przesuniecia"].items()},
           "terminy": [{**{k: x[k] for k in ("ustawowy_dzien", "ostatni_dzien", "dla", "nazwa", "za_okres", "przesuniecie", "uwaga")}, "podstawa": pod(x["podstawa"])} for x in d["terminy"]],
           "obligacje": {"zrodla": d["obligacje"]["zrodla"], "uwaga": d["obligacje"]["uwaga"], "miesiace": d["obligacje"]["miesiace"]}}
    return json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n"


if __name__ == "__main__":
    t = zbuduj(Path(sys.argv[1]))
    if "--sprawdz" in sys.argv:
        ok = CEL.read_text(encoding="utf-8") == t
        print("aktualny" if ok else "nieaktualny")
        sys.exit(not ok)
    CEL.write_text(t, encoding="utf-8", newline="\n")
    print(f"{CEL.name}: {len(json.loads(t)['terminy'])} terminów")
