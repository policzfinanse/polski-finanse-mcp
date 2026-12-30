"""PIT-38: zysk ze sprzedaży papierów wartościowych metodą FIFO i dopłata podatku od dywidend zagranicznych.

Reguły (ustawa o PIT, źródła w oki.ZRODLA_OKI["PIT-38"] i ["PIT-WHT"]):
- FIFO (art. 24 ust. 10, art. 30a ust. 3): sprzedajesz najpierw najwcześniej kupione sztuki, osobno dla każdego
  rachunku i instrumentu; transakcje z tą samą datą w kolejności podania,
- waluty (art. 11a, art. 22 ust. 1): każda kwota po średnim kursie NBP z ostatniego dnia roboczego przed transakcją
  (kurs D−1 podajesz sam: serwer nie łączy się z siecią); prowizja zakupu wchodzi w koszt sztuk proporcjonalnie,
  prowizja sprzedaży w koszt tej sprzedaży,
- podatek 19% (art. 30b ust. 1) od dochodu z roku po odliczeniu strat z 5 poprzednich lat (art. 9 ust. 3);
  podstawa i podatek w pełnych złotych (Ordynacja, art. 63 § 1),
- do PIT-38 za dany rok wchodzą tylko sprzedaże z tego roku; wcześniejsze zdejmują sztuki z kolejki FIFO,
  a późniejsze transakcje nie mają na ten rok wpływu,
- dywidenda zagraniczna (art. 30a ust. 1 pkt 4 i ust. 9): 19% od brutto w PLN minus podatek pobrany u źródła,
  najwyżej do stawki z umowy (UPO) albo, w wariancie „19”, do 19%.
"""
from __future__ import annotations

import math
import re
from datetime import date

from .oki import BELKA, STRATA_CZESC_ROCZNA, STRATA_JEDNORAZOWO, STRATA_LAT


def _zl(x: float) -> int:
    return int(math.floor(x + 0.5 + 1e-9))


def fifo(transakcje: list[dict]) -> dict:
    """transakcje: {typ: kupno|sprzedaz, data, instrument, ilosc, cena, kurs=1, prowizja=0, rachunek=''}."""
    kolejka: dict[tuple, list[list[float]]] = {}
    sprzedaze = []
    porz = sorted(enumerate(transakcje), key=lambda it: (str(it[1].get("data", "")), it[0]))
    for nr, t in porz:
        typ = t.get("typ")
        if typ not in ("kupno", "sprzedaz"):
            raise ValueError(f"transakcja {nr + 1}: `typ` to kupno albo sprzedaz")
        try:
            ilosc, cena = float(t["ilosc"]), float(t["cena"])
            kurs, prow = float(t.get("kurs", 1.0)), float(t.get("prowizja", 0.0))
        except (KeyError, TypeError, ValueError):
            raise ValueError(f"transakcja {nr + 1}: potrzebne liczby `ilosc`, `cena` (opcjonalnie `kurs`, `prowizja`)") from None
        if ilosc <= 0 or cena < 0 or kurs <= 0 or prow < 0:
            raise ValueError(f"transakcja {nr + 1}: ilość > 0, cena ≥ 0, kurs > 0, prowizja ≥ 0")
        klucz = (str(t.get("rachunek", "")), str(t.get("instrument", "")).strip().upper())
        if typ == "kupno":
            kolejka.setdefault(klucz, []).append([ilosc, (ilosc * cena + prow) * kurs / ilosc, str(t.get("data", ""))])
            continue
        partie = kolejka.get(klucz, [])
        if sum(p[0] for p in partie) < ilosc - 1e-9:
            raise ValueError(f"transakcja {nr + 1}: sprzedaż {ilosc:g} szt. {klucz[1]} bez tylu kupionych wcześniej "
                             "(podaj pełną historię zakupów z tego rachunku)")
        zostalo, koszt_nabycia, zuzyte = ilosc, 0.0, []
        while partie and zostalo > 1e-12:      # ułamki sztuk: reszta z zaokrągleń nie szuka partii, której nie ma
            p = partie[0]
            bierz = min(p[0], zostalo)
            koszt_nabycia += bierz * p[1]
            zuzyte.append({"data_zakupu": p[2], "ilosc": bierz, "koszt_pln": bierz * p[1]})
            p[0] -= bierz
            zostalo -= bierz
            if p[0] <= 1e-12:
                partie.pop(0)
        przychod = ilosc * cena * kurs
        koszt = koszt_nabycia + prow * kurs
        sprzedaze.append({"data": t.get("data", ""), "instrument": klucz[1], "rachunek": klucz[0], "ilosc": ilosc,
                          "przychod": przychod, "koszt": koszt, "wynik": przychod - koszt, "partie_fifo": zuzyte})
    pozostale = {f"{k[0]}:{k[1]}" if k[0] else k[1]: sum(p[0] for p in v) for k, v in kolejka.items() if v}
    return {"sprzedaze": sprzedaze, "przychod": sum(s["przychod"] for s in sprzedaze),
            "koszty": sum(s["koszt"] for s in sprzedaze), "pozostale_sztuki": pozostale}


def odliczenie_strat(dochod: float, straty: list[dict], rok: int) -> dict:
    """straty: {rok, kwota, odliczono_dotad=0, jednorazowo=False}. Art. 9 ust. 3: 5 kolejnych lat, w roku max 50%
    straty, albo raz do 5 mln zł (pozostała część w kolejnych latach po max 50%)."""
    lacznie, rozp = 0.0, []
    for s in sorted(straty, key=lambda x: int(x["rok"])):
        r, kwota = int(s["rok"]), float(s["kwota"])
        juz = float(s.get("odliczono_dotad", 0.0))
        pozost = max(kwota - juz, 0.0)
        if not 1 <= rok - r <= STRATA_LAT:
            rozp.append({"rok": r, "odliczono": 0.0, "powod": f"poza {STRATA_LAT} latami"})
            continue
        limit = min(pozost, STRATA_JEDNORAZOWO) if s.get("jednorazowo") else min(pozost, STRATA_CZESC_ROCZNA * kwota)
        ile = max(min(limit, dochod - lacznie), 0.0)
        lacznie += ile
        rozp.append({"rok": r, "odliczono": ile, "zostaje_na_kolejne_lata": pozost - ile})
    return {"odliczono": lacznie, "rozpisanie": rozp}


def _rok_transakcji(nr: int, t: dict) -> int:
    d = str(t.get("data") or "")
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
            raise ValueError
        return date.fromisoformat(d).year
    except ValueError:
        raise ValueError(f"transakcja {nr}: `data` w formacie RRRR-MM-DD (z niej wynika kolejność FIFO i rok "
                         "podatkowy)") from None


def pit38(transakcje: list[dict], straty: list[dict] | None = None, rok: int = 2026) -> dict:
    """Rozliczenie za `rok`: FIFO na całej historii do końca roku, do dochodu tylko sprzedaże z tego roku."""
    for nr, t in enumerate(transakcje, 1):
        if not isinstance(t, dict) or t.get("typ") not in ("kupno", "sprzedaz"):
            raise ValueError(f"transakcja {nr}: `typ` to kupno albo sprzedaz")
    lata = [_rok_transakcji(nr, t) for nr, t in enumerate(transakcje, 1)]
    f = fifo([t for t, r in zip(transakcje, lata) if r <= rok])
    z_roku = [s for s in f["sprzedaze"] if s["data"][:4] == f"{rok:04d}"]
    f = {**f, "sprzedaze": z_roku, "przychod": sum(s["przychod"] for s in z_roku),
         "koszty": sum(s["koszt"] for s in z_roku),
         "sprzedaze_z_wczesniejszych_lat_pominiete": len(f["sprzedaze"]) - len(z_roku),
         "transakcje_z_pozniejszych_lat_pominiete": sum(r > rok for r in lata)}
    dochod = f["przychod"] - f["koszty"]
    o = odliczenie_strat(dochod, straty or [], rok) if dochod > 0 else {"odliczono": 0.0, "rozpisanie": []}
    podstawa = _zl(max(dochod - o["odliczono"], 0.0))
    return {**f, "dochod": dochod, "strata_roku": -dochod if dochod < 0 else 0.0,
            "odliczone_straty": o, "podstawa_zl": podstawa, "podatek_zl": _zl(podstawa * BELKA)}


def dywidenda(brutto: float, kurs: float, stawka_pobrana: float, limit: float) -> dict:
    """limit: stawka UPO (ułamek) albo 0,19. Kwoty w PLN."""
    b = brutto * kurs
    podatek_pl = BELKA * b
    pobrany = stawka_pobrana * b
    odlicz = min(pobrany, min(limit, BELKA) * b)
    return {"brutto_pln": b, "podatek_19": podatek_pl, "pobrany_u_zrodla": pobrany, "odliczenie": odlicz,
            "doplata": podatek_pl - odlicz, "nadwyzka_do_odzyskania_za_granica": max(pobrany - odlicz, 0.0),
            "netto_po_wszystkim": b - pobrany - (podatek_pl - odlicz)}
