"""Koszty z dokumentu KID (PRIIP) funduszu TFI albo ETF: lokalny ekstraktor tekstu, bez zewnętrznego API.

Szuka w tekście typowych wierszy tabeli „Skład kosztów” z KID (rozporządzenie delegowane UE 2017/653):
- „Opłaty za zarządzanie i inne koszty administracyjne lub operacyjne … X%” (koszty bieżące roczne),
- „Koszty transakcji … X%”, „Opłaty za wyniki … X%”,
- „Koszty wejścia … X%”, „Koszty wyjścia … X%”,
oraz starsze i angielskie nazwy: „koszty bieżące”, „opłata za zarządzanie”, „TER”, „ongoing charges”, „entry costs”.

PDF czyta pakiet `pypdf`, jeśli jest zainstalowany (`pip install finanse-pl-mcp[pdf]`); bez niego podaj tekst.
Koszt w złotych liczy wzór z kalkulatora #6 (src/math/etfKoszty.ts i rentgen.ts, stan 18.12.2026):
opłata pobierana co miesiąc jako wartość × (1 − TER)^(1/12), wzrost (1 + r)^(1/12).
"""
from __future__ import annotations

import io
import re
from pathlib import Path

TER_TANIEGO_ETF = 0.0007  # punkt odniesienia: tani ETF na indeks światowy, 0,07% rocznie (założenie porównania)

_PROC = r"(\d{1,2}(?:[.,]\d{1,4})?)\s*%"

WZORCE = {
    "koszty_biezace": [
        r"op[łl]aty za zarz[ąa]dzanie i inne koszty administracyjne lub operacyjne",
        r"koszty bie[żz][ąa]ce", r"wska[źz]nik koszt[óo]w bie[żz][ąa]cych", r"ongoing charges?",
        r"management fees and other administrative or operating costs", r"\bTER\b",
        r"total expense ratio", r"op[łl]ata za zarz[ąa]dzanie", r"wynagrodzenie za zarz[ąa]dzanie",
    ],
    "koszty_transakcji": [r"koszty transakcji", r"transaction costs"],
    "oplaty_za_wyniki": [r"op[łl]aty za wyniki", r"op[łl]ata za wyniki", r"performance fees?"],
    "koszty_wejscia": [r"koszty wej[śs]cia", r"op[łl]ata (?:za wej[śs]cie|wst[ęe]pna|manipulacyjna)",
                       r"op[łl]ata za nabycie", r"entry costs?"],
    "koszty_wyjscia": [r"koszty wyj[śs]cia", r"op[łl]ata za (?:wyj[śs]cie|odkupienie)", r"exit costs?"],
}


MAKS_PDF = 20 << 20


def tekst_z_pdf(sciezka: str) -> str:
    # Ścieżkę podaje asystent, a do niego mogła ją podsunąć cudza strona. Dysk sieciowy (\\\\serwer\\udział) oddałby obcemu serwerowi logowanie do Windows, zanim plik się otworzy (1455).
    s = str(sciezka)
    if len(s) > 1000 or not s.isprintable() or re.match(r"[\\/]{2}|\w{2,}:", s) or not s.lower().endswith(".pdf") or re.search(r"(?i)(^|[\\/])(con|prn|aux|nul|com\d|lpt\d|conin\$|conout\$)\s*\.[^\\/]*$", s):
        raise ValueError("podaj zwykłą ścieżkę do pliku .pdf na tym komputerze albo wklej tekst dokumentu w parametrze `tekst`")
    try:
        p = Path(s).expanduser()
        if not p.is_file():                       # urządzenia i potoki nie są plikami, a czytanie z nich nigdy się nie kończy
            raise OSError
        with p.open("rb") as f:
            surowe = f.read(MAKS_PDF + 1)
    except (OSError, ValueError, RuntimeError):
        raise ValueError("nie mogę otworzyć tego pliku PDF, sprawdź ścieżkę") from None
    if b"%PDF" not in surowe[:1024] or len(surowe) > MAKS_PDF:
        raise ValueError(f"to nie jest plik PDF albo ma ponad {MAKS_PDF >> 20} MB")
    try:
        from pypdf import PdfReader  # type: ignore
    except ImportError as e:  # pragma: no cover - zależy od środowiska
        raise ValueError("Do czytania PDF potrzebny jest pakiet pypdf: pip install pypdf "
                         "(albo wklej tekst KID w parametrze `tekst`).") from e
    try:
        return "\n".join((x.extract_text() or "") for x in PdfReader(io.BytesIO(surowe)).pages[:50])
    except Exception:  # noqa: BLE001  uszkodzony plik: treści błędu nie pokazuję, bo bywa w niej kawałek pliku
        raise ValueError("ten plik PDF jest uszkodzony albo zabezpieczony hasłem, wklej jego tekst") from None


def _liczba(s: str) -> float:
    return float(s.replace(",", ".")) / 100.0


def wyciagnij(tekst: str) -> dict:
    """Pierwszy procent po każdej frazie (w tym samym fragmencie do 160 znaków, bez przechodzenia przez inną frazę)."""
    t = " ".join(tekst.split())
    wynik, dowody = {}, {}
    for klucz, wzorce in WZORCE.items():
        for w in wzorce:
            for m in re.finditer(w, t, flags=re.IGNORECASE):
                okno = t[m.end(): m.end() + 160]
                p = re.search(_PROC, okno)
                if p:
                    wynik[klucz] = _liczba(p.group(1))
                    dowody[klucz] = (t[m.start(): m.end() + p.end()]).strip()
                    break
            if klucz in wynik:
                break
    return {"wartosci": wynik, "dowody": dowody}


def portfel_mies(wplata_mies: float, lata: int, stopa: float, ter: float = 0.0) -> float:
    g = (1 + stopa) ** (1 / 12)
    f = (1 - ter) ** (1 / 12)
    v = 0.0
    for _ in range(max(lata, 0) * 12):
        v += wplata_mies
        v *= g
        v *= f
    return v


def koszt_jednorazowo(kwota: float, lata: int, stopa: float, oplata: float, wejscie: float = 0.0,
                      tani: float = TER_TANIEGO_ETF) -> dict:
    """Ile zjada opłata funduszu względem taniego ETF na jednorazowej kwocie (opłata co miesiąc)."""
    g = (1 + stopa) ** (1 / 12)

    def wart(ter, wej=0.0):
        return kwota * (1 - wej) * (g * (1 - ter) ** (1 / 12)) ** (lata * 12)

    fundusz, etf = wart(oplata, wejscie), wart(tani)
    return {"fundusz": fundusz, "etf_0_07": etf, "roznica": max(etf - fundusz, 0.0)}


def koszt_mies(wplata_mies: float, lata: int, stopa: float, oplata: float, wejscie: float = 0.0,
               tani: float = TER_TANIEGO_ETF) -> dict:
    fundusz = portfel_mies(wplata_mies * (1 - wejscie), lata, stopa, oplata)
    etf = portfel_mies(wplata_mies, lata, stopa, tani)
    return {"fundusz": fundusz, "etf_0_07": etf, "roznica": max(etf - fundusz, 0.0)}
