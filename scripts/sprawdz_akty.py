"""Sprawdza w API Sejmu, czy każdy akt cytowany w kodzie i danych serwera istnieje, i zapisuje jego tytuł do `tests/akty_sejm.json`.

    python scripts/sprawdz_akty.py            # dopytuje tylko o nowe akty
Test `tests/test_v9_743.py` pracuje bez sieci: porównuje odpowiedzi narzędzi z zapisanym rejestrem.
"""
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
REJESTR = REPO / "tests" / "akty_sejm.json"
AKT = re.compile(r"(Dz\. ?U\.|M\. ?P\.) (?:z )?(20\d\d)(?: r\.)? poz\. (\d+)")


def cytowane() -> set[str]:
    out = set()
    for p in sorted((REPO / "src").rglob("*")):
        if p.suffix in (".py", ".json"):
            out |= {f"{'DU' if w[0] == 'D' else 'MP'}/{r}/{n}" for w, r, n in AKT.findall(p.read_text(encoding="utf-8"))}
    return out


def main() -> int:
    rej = json.loads(REJESTR.read_text(encoding="utf-8")) if REJESTR.exists() else {}
    zle = []
    for a in sorted(cytowane() - set(rej)):
        try:
            with urllib.request.urlopen(f"https://api.sejm.gov.pl/eli/acts/{a}", timeout=30) as r:
                d = json.load(r)
            rej[a] = {"tytul": d["title"], "status": d.get("status")}
        except Exception as e:  # noqa: BLE001  (każdy powód to akt niepotwierdzony)
            zle.append(f"{a}: {e}")
        time.sleep(0.3)
    REJESTR.write_text(json.dumps(dict(sorted(rej.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"akty w rejestrze: {len(rej)}, niepotwierdzone: {len(zle)}", *zle, sep="\n")
    return int(bool(zle))


if __name__ == "__main__":
    sys.exit(main())
