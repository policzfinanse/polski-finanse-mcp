"""Buduje dist/finanse-pl-2027.zip ze skill/finanse-pl-2027/ (do wgrania w Claude: Ustawienia → Capabilities → Skills).

Deterministycznie: pliki w stałej kolejności, stała data w nagłówkach ZIP, końce linii LF. Ten sam folder daje
ten sam ZIP bajt w bajt (sprawdza to test i CI).

    python scripts/zbuduj_skill_zip.py [katalog_wyjsciowy]
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "skill" / "finanse-pl-2027"
DATA = (2026, 12, 18, 0, 0, 0)


def zbuduj(wyjscie: Path | None = None) -> Path:
    wyjscie = Path(wyjscie) if wyjscie else REPO / "dist"
    wyjscie.mkdir(parents=True, exist_ok=True)
    cel = wyjscie / "finanse-pl-2027.zip"
    pliki = sorted(p for p in SKILL.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    if not any(p.name == "SKILL.md" for p in pliki):
        raise SystemExit("brak SKILL.md w skill/finanse-pl-2027/")
    with zipfile.ZipFile(cel, "w", zipfile.ZIP_DEFLATED) as z:
        for p in pliki:
            info = zipfile.ZipInfo(f"finanse-pl-2027/{p.relative_to(SKILL).as_posix()}", DATA)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            dane = p.read_bytes()
            if p.suffix in (".md", ".txt", ".json"):
                dane = dane.replace(b"\r\n", b"\n")      # te same bajty na Windows i Linux (CI)
            z.writestr(info, dane)
    return cel


if __name__ == "__main__":
    print(zbuduj(Path(sys.argv[1]) if len(sys.argv) > 1 else None))
