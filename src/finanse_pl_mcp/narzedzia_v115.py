"""Narzędzia v11.5 (116-117): jedno z 40 badań po numerze i stawka na 2027 rok z cytatem z Dziennika Ustaw.

Oba niczego nie liczą: czytają gotowe pliki, które powstają skryptami ze sprawdzeniem w źródle (scripts/zbuduj_badania_40.py
i scripts/zbuduj_stawki_2027.py). Pytanie w zwykłym języku wybiera wiersz tabeli, a nie układa odpowiedź.
"""
from __future__ import annotations

import json
import math
import re
from importlib import resources

from .narzedzia import _LICZBA, _jest, _liczba, _wybor, _z_portalem
from .narzedzia_v7 import ROK, _krok, _n, _odp7
from .wybor import _PUSTE, rdzenie

_wczytaj = lambda p: json.loads(resources.files(__package__).joinpath(f"dane/{p}").read_text(encoding="utf-8"))
_TEKSTY = {b["id"]: b for b in _wczytaj("badania_2026_12.json")["badania"]}
BADANIA_40 = {b["nr"]: {**_TEKSTY.get(b["id"], {}), **b} for b in _wczytaj("badania_1_40.json")["badania"]}
STAWKI = {s["id"]: s for s in _wczytaj("stawki_2027.json")["stawki"]}


# ================================================================ 116. badanie po numerze
@_z_portalem
def pobierz_badanie(args: dict) -> dict:
    if not _jest(args, "nr"):
        spis = [{"nr": n, "tytul": b["tytul"], "odpowiedz": b["odpowiedz"]} for n, b in BADANIA_40.items()]
        return _odp7({"badan": len(spis), "spis": spis}, 0, [_krok("Badania", "podaj `nr` ze spisu", str(len(spis)))], [], ["Badania liczą prawdziwe polskie dane, ale historia nie jest prognozą."],
                     [("Dane policzfinanse.pl", "https://dane.policzfinanse.pl/")])
    nr = str(args["nr"]).strip().lower().lstrip("0")
    if nr == "5":
        raise ValueError("badanie 5 nie jest opublikowane, więc nie podaję z niego liczb")
    b = BADANIA_40[_wybor({"nr": nr}, "nr", tuple(BADANIA_40))]
    szkic = b.get("status_opisu")
    w = {k: b[k] for k in ("nr", "id", "tytul", "odpowiedz", "wnioski", "liczby", "okres", "ograniczenia")} | {"zrodla_danych": b["zrodla"], "strona": b.get("strona"), "status_opisu": szkic or "opublikowany"}
    uwagi = ["`wynik_zl` to pierwsza z `liczby`. Nazwa pola mówi, czy to złote, procent, metry czy miesiące.", b["ograniczenia"], "Historia nie jest prognozą."]
    if szkic:
        uwagi.append("Liczby są policzone i sprawdzone, a opis czeka na redakcję.")
    return _odp7(w, next(iter(b["liczby"].values())), [_krok("Badanie", b["okres"], b["tytul"]), _krok("Wniosek", "z danych", b["odpowiedz"])], [], uwagi, [(f"{z['instytucja']}: {z['co']}", z["url"]) for z in b["zrodla"]])


# ================================================================ 117. stawka z cytatem
_OGOLNE = _PUSTE | set(rdzenie("2027 limit limitu stawka stawki stawkę procent wynosi wpłata wpłat rocznie miesięcznie mogę można maksymalnie maksymalny wpłacić wpłacać roku rok przyszłym będzie będąc jaka jaki jakie jakiej kiedy kwoty płacę zapłacę zapłacić dostanę dostać dostaję mam teraz obecnie aktualny aktualna brutto przysługuje wyniesie"))
_slowa = lambda t: {x for x in rdzenie(t) if x not in _OGOLNE}
_INDEKS = {i: (_slowa(s["tytul"]), _slowa(s["slowa"])) for i, s in STAWKI.items()}
_WAGA: dict = {}
for _t, _k in _INDEKS.values():
    for _x in _t | _k:
        _WAGA[_x] = _WAGA.get(_x, 0) + 1
_WAGA = {x: math.log(1 + len(STAWKI) / k) for x, k in _WAGA.items()}


def znajdz_stawki(pytanie: str) -> list[str]:
    """Stawki z najwyższą oceną, przy remisie wszystkie. Pusta lista = pytanie jest o coś innego: nieznane słowa ważą więcej niż trafione."""
    q = _slowa(pytanie)
    oceny = {i: sum(_WAGA[x] for x in q & (t | k)) + 0.1 * sum(_WAGA[x] for x in q & t) - 0.02 * len(t - q) for i, (t, k) in _INDEKS.items() if q & (t | k)}
    if not oceny:
        return []
    # „limit” pyta o kwotę, a „stawka” albo „procent” o procent
    chce = {"zł"} if re.search(r"limit|próg|prog|kwot", pytanie.lower()) else {"%"} if re.search("stawk|procent|%", pytanie.lower()) else set()
    oceny = {i: o + 1.5 * (STAWKI[i]["jednostka"][:1].replace("z", "zł") in chce) for i, o in oceny.items()}
    naj = max(oceny.values())
    out = [i for i, o in oceny.items() if o >= naj - 1e-9]
    t, k = _INDEKS[out[0]]
    trafione, naj_waga = sum(_WAGA[x] for x in q & (t | k)), max(_WAGA.values())
    # słowo spoza tabeli waży najwięcej, liczba połowę, a słowo z innej stawki tyle, ile waży w tabeli
    obce = sum(_WAGA.get(x, naj_waga / 2 if x[0].isdigit() else naj_waga) for x in q - t - k)
    return out if trafione > obce else []


def _liczba_pl(x: float) -> str:
    c = f"{x:,.0f}" if x % 1 == 0 else f"{x:,.2f}"
    return c.replace(",", " ").replace(".", ",")


def _wiersz(s: dict) -> dict:
    return {"id": s["id"], "nazwa": s["tytul"], "wartosc": s["wartosc"], "jednostka": s["jednostka"], "akt": s["akt"], "przepis": s["przepis"], "cytat": s["cytat"], "wyliczenie": s["wyliczenie"], "zrodlo": s["url"]}


@_z_portalem
def zweryfikuj_stawke_2027(args: dict) -> dict:
    if _jest(args, "stawka"):
        ids = [_wybor(args, "stawka", tuple(STAWKI))]
    else:
        py = str(args.get("pytanie") or "").strip()[:300]
        if not py:
            raise ValueError("podaj `pytanie` albo `stawka`: " + ", ".join(STAWKI))
        inne = sorted({int(r) for r in re.findall(r"(?<!\d)(20[12]\d)(?!\d)", py)} - {ROK, 2028})
        if inne:
            raise ValueError(f"to narzędzie zna tylko 2027 rok. Stawki z roku {inne[0]} ma `stala_prawna_pl`")
        ids = znajdz_stawki(py)
        if not ids:
            raise ValueError("nie mam takiej stawki, więc nie zgaduję. Są: " + ", ".join(STAWKI))
    s = STAWKI[ids[0]]
    w = {"rok": ROK, **_wiersz(s)}
    uwagi = ["Cytat jest dosłowny, z tekstu aktu w api.sejm.gov.pl."]
    if s["wyliczenie"]:
        uwagi.append(f"Akt podaje regułę, a kwota to wyliczenie: {s['wyliczenie']}.")
    if len(ids) > 1:
        w["pasuja_tez"] = [_wiersz(STAWKI[i]) for i in ids[1:6]]
        uwagi.append("Do pytania pasuje kilka stawek. Dopytaj użytkownika albo podaj `stawka`.")
    if _jest(args, "podana_wartosc"):
        p = _liczba(args, "podana_wartosc", minimum=-1e12, maksimum=1e12)
        w |= {"podana_wartosc": p, "zgadza_sie": abs(p - s["wartosc"]) < 0.005, "roznica": round(p - s["wartosc"], 2)}
    kwota = f"{_liczba_pl(s['wartosc'])} {s['jednostka']}".replace(" %", "%")
    d = _odp7(w, s["wartosc"], [_krok(s["tytul"], s["wyliczenie"] or f"{s['akt']}, {s['przepis']}", kwota)], [], ["`wynik_zl` to `wartosc`. Jednostkę podaje pole `jednostka`.", *uwagi], [(s["akt"], s["url"])])
    d["podstawa_prawna"] = [f"{s['akt']}, {s['przepis']}"]
    return d


NARZEDZIA = [
    _n("pobierz_badanie", "Jedno z 40 badań na polskich danych, po numerze", "Oddaje badanie policzfinanse.pl o podanym numerze: wniosek, najważniejsze liczby, okres danych, ograniczenia i listę źródeł z adresami (NBP, GUS, MF, ustawy). Bez numeru zwraca spis.",
       {"nr": {"type": "string", "enum": list(BADANIA_40), "description": "Numer badania. Bez niego dostaniesz spis"}}),
    _n("zweryfikuj_stawke_2027", "Sprawdź stawkę albo limit na 2027 rok z cytatem z ustawy", "Potwierdza limit, próg albo stawkę na 2027 rok dosłownym cytatem z Dziennika Ustaw lub Monitora Polskiego: PIT, ZUS, zdrowotna, IKE, IKZE, PPK, OKI, najem, auto w firmie, rodzina i darowizny. "
       "Z polem `podana_wartosc` mówi, czy liczba z internetu się zgadza. Gdy stawki nie zna, odmawia.",
       {"pytanie": {"type": "string", "description": "Np. jaki jest limit IKZE dla firmy"}, "stawka": {"type": "string", "enum": list(STAWKI), "description": "Zamiast pytania: konkretna stawka"},
        "podana_wartosc": {**_LICZBA, "description": "Liczba do sprawdzenia, w jednostce stawki"}}),
]
FUNKCJE = {n["name"]: globals()[n["name"]] for n in NARZEDZIA}
SCIEZKI_PORTALU = {"pobierz_badanie": "badania/30-lat-inflacji-w-polsce", "zweryfikuj_stawke_2027": "benchmark-ai"}
