"""Generuje schemas/ ze schematów 128 narzędzi: openai_tools.json, gemini_declarations.json, openapi_3_1.yaml.

    python scripts/eksportuj_schematy.py            # zapis do schemas/
    python scripts/eksportuj_schematy.py --sprawdz  # exit 1, gdy pliki w schemas/ są nieaktualne (CI)
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from finanse_pl_mcp.eksport import pliki  # noqa: E402


def main(argv):
    cel = REPO / "schemas"
    sprawdz = "--sprawdz" in argv
    nieaktualne = []
    cel.mkdir(exist_ok=True)
    for nazwa, tresc in pliki().items():
        p = cel / nazwa
        if sprawdz:
            if not p.exists() or p.read_text(encoding="utf-8") != tresc:
                nieaktualne.append(nazwa)
        else:
            p.write_text(tresc, encoding="utf-8", newline="\n")
            print(p.relative_to(REPO))
    if nieaktualne:
        print("Nieaktualne:", ", ".join(nieaktualne), "→ python scripts/eksportuj_schematy.py", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
