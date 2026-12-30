"""Stałe z przepisów z okresem ważności. Dla dnia, na który nic jeszcze nie ogłoszono, wynik to None, a nie stara wartość."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

WERSJE: list[dict] = json.loads(Path(__file__).with_name("wersje.json").read_text(encoding="utf-8"))["wersje"]


def wersja(modul: str, nazwa: str, dzien: str, wariant: str | None = None) -> dict | None:
    """Która wersja obowiązuje w dniu `dzien` (RRRR-MM-DD). `wariant` 'zaliczki' daje stawki z pierwszej połowy 2022 roku."""
    if len(dzien) != 10 or date.fromisoformat(dzien).isoformat() != dzien:
        raise ValueError("dzień w formacie RRRR-MM-DD")
    return next((w for w in WERSJE if (w["modul"], w["nazwa"], w.get("wariant")) == (modul, nazwa, wariant) and w["valid_from"] <= dzien and (w["valid_to"] is None or dzien <= w["valid_to"])), None)
