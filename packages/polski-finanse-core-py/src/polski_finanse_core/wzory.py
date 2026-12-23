"""Wzory polskich finansów osobistych na 2027 rok: czyste funkcje `funkcja(dane, params) -> dict`.

Bez sieci, plików, dat z zegara i stanu. Kwoty w złotych, stopy jako ułamek (0.05 = 5%), wyniki bez zaokrągleń.
Zaokrąglone do pełnych złotych (Ordynacja podatkowa, art. 63) są tylko pola z końcówką `_zl`.
Ten sam kod w TypeScripcie: `polski-finanse-core-ts/src/index.ts`. Oba pilnuje `golden_vectors_v2027.json`.
"""
from __future__ import annotations

import json
import math
import re
from datetime import date
from pathlib import Path

from .bootstrap import HISTORIA_PLN, block_bootstrap_pln, korelacje_pln

PARAMS = json.loads((Path(__file__).with_name("params_2027.json")).read_text(encoding="utf-8"))


def _grosz(x: float) -> float:
    """Do dwóch miejsc po przecinku, połówki w górę, jak odsetki w tabelach Ministerstwa Finansów."""
    return math.floor(x * 100 + 0.5 + 1e-7) / 100


def _zl(x: float) -> int:
    return int(math.floor(x + 0.5 + 1e-9))


def _mies(r: float) -> float:
    return (1 + r) ** (1 / 12) - 1


def _wymagaj(warunek: bool, opis: str) -> None:
    if not warunek:
        raise ValueError(opis)


# ---------------------------------------------------------------- OKI
def _stawka_oki(rok: int, stopa_ref: float, p: dict) -> float:
    o = p["oki"]
    _wymagaj(rok >= 2027, "OKI istnieje od 2027 r.")
    if rok == 2027:
        return o["stawka_2027"]
    # 19% stopy referencyjnej, w dół do 0,01 pp; pierwsze zaokrąglenie usuwa błąd zapisu liczb
    return max(math.floor(math.floor(o["czesc_stopy"] * stopa_ref * 1e10 + 0.5) / 1e6) / 1e4, o["stawka_min"])


def oki_podatek(d: dict, p: dict = PARAMS) -> dict:
    """Podatek od średnich wartości z roku w trzech grupach aktywów."""
    o = p["oki"]
    a, b, c = d.get("oszczednosci", 0.0), d.get("inwestycje", 0.0), d.get("bez_zwolnienia", 0.0)
    _wymagaj(min(a, b, c) >= 0, "średnie wartości nie mogą być ujemne")
    stawka = _stawka_oki(d.get("rok", 2027), d.get("stopa_ref", o["stopa_ref"]), p)
    zw1 = min(a, o["limit_oszczednosci"])
    zw2 = min(b, o["limit_laczny"] - zw1)
    podstawa = a - zw1 + b - zw2 + c
    return {"stawka": stawka, "zwolnione": zw1 + zw2, "podstawa": podstawa, "podatek": podstawa * stawka, "podatek_zl": _zl(_zl(podstawa) * stawka)}


def oki_po_latach(d: dict, p: dict = PARAMS) -> dict:
    """Jedna wpłata na OKI od 2027 r. Średnia wartość w roku przy równym wzroście: r / ln(1 + r)."""
    o, r, v = p["oki"], d["zwrot"], d["kapital"]
    _wymagaj(r > -1, "zwrot musi być większy niż -100%")
    grupa = d.get("grupa", "inwestycje")
    limity = {"oszczednosci": o["limit_oszczednosci"], "inwestycje": o["limit_laczny"], "bez_zwolnienia": 0.0}
    _wymagaj(grupa in limity, "nieznana grupa")
    k = 1.0 if abs(r) < 1e-12 else r / math.log1p(r)
    suma = 0.0
    for i in range(d["lata"]):
        podatek = _stawka_oki(2027 + i, d.get("stopa_ref", o["stopa_ref"]), p) * max(v * k - limity[grupa], 0.0)
        v = v * (1 + r) - podatek
        suma += podatek
    return {"na_koniec": v, "podatki_razem": suma}


# ---------------------------------------------------------------- IKE, IKZE i zwykłe konto
def _zwykle(kwota: float, r: float, lata: int, p: dict) -> float:
    v = kwota * (1 + r) ** lata
    return v - p["pit"]["belka"] * max(v - kwota, 0.0)


def konta_po_latach(d: dict, p: dict = PARAMS) -> dict:
    """Ta sama wpłata raz: IKE, IKZE (zwrot PIT po roku trafia na zwykłe konto) i zwykłe konto. Wypłata po spełnieniu warunków."""
    k, r, n, pit = d["kwota"], d["zwrot"], d["lata"], d.get("stawka_pit", p["pit"]["stawka_1"])
    _wymagaj(k >= 0 and r > -1 and n >= 1, "kwota od 0, zwrot powyżej -100%, co najmniej 1 rok")
    co_rok = k
    for _ in range(n):
        co_rok += co_rok * r - p["pit"]["belka"] * max(co_rok * r, 0.0)
    ikze = k * (1 + r) ** n * (1 - p["ikze"]["podatek_wyplaty"])
    zwrot = _zwykle(pit * k, r, n - 1, p)
    return {"ike": k * (1 + r) ** n, "ikze": ikze + zwrot, "ikze_ze_zwrotu_pit": zwrot, "zwykle": _zwykle(k, r, n, p), "zwykle_podatek_co_rok": co_rok,
            "ponad_limit_ike": max(k - p["ike"]["limit"], 0.0), "ponad_limit_ikze": max(k - p["ikze"]["limit"], 0.0)}


# ---------------------------------------------------------------- obligacje skarbowe
def obligacja(d: dict, p: dict = PARAMS) -> dict:
    """Obligacje detaliczne z oferty w `params`: sztuki po 100 zł, po wykupie zakup tej samej serii, na końcu wykup (także przed terminem).

    Według listów emisyjnych MF: kwota z jednej sztuki do grosza, potem razy liczba sztuk; ROR i DOR od 2. miesiąca: `stopa_ref` + marża.
    Wartość z dopisywanymi odsetkami zaokrąglana dopiero przy wypłacie, nie co rok.
    Dane nie mają daty zakupu, więc przy wykupie w trakcie okresu odsetki są z pełnych miesięcy,
    a list emisyjny liczy dni (różnica: najwyżej kilka groszy na sztuce).
    """
    _wymagaj(d["kod"] in p["obligacje"], "nieznana obligacja")
    o, konto, infl = p["obligacje"][d["kod"]], d.get("konto", "zwykle"), d.get("inflacja", 0.025)
    _wymagaj(konto in ("zwykle", "ike", "oki"), "konto: zwykle, ike albo oki")
    kwota, miesiecy, ref = d["kwota"], d["miesiecy"], d.get("stopa_ref", p["oki"]["stopa_ref"])
    _wymagaj(kwota >= 100 and miesiecy >= 1, "co najmniej 100 zł i 1 miesiąc")
    belka = p["pit"]["belka"] if konto == "zwykle" else 0.0
    okres, termin, kapitalizacja = o["okres_mies"], o["miesiecy"], o["kapitalizacja"]
    sztuki = math.floor(kwota / 100)
    gotowka, wartosc, wiek = kwota - 100 * sztuki, 100.0, 0
    podatek = oplaty = podatek_oki = 0.0

    def stopa(nr):
        """Oprocentowanie w okresie odsetkowym `nr` (0 = pierwszy); w ROR i DOR okres to miesiąc."""
        return o["pierwsza"] if nr == 0 or o["typ"] == "staly" else max(ref if o["typ"] == "zmienny" else infl, 0.0) + o["marza"]

    def dzis():
        """Wartość jednej sztuki z odsetkami narosłymi do dziś."""
        if okres == 1:
            return 100.0
        if okres == 3:
            return 100 + _grosz(o["odsetki_wykup"] * wiek / termin)
        return _grosz(wartosc * (1 + stopa(wiek // 12) * (wiek % 12) / 12))

    for t in range(1, miesiecy + 1):
        wiek += 1
        r = stopa((wiek - 1) // okres)
        kupon = 0.0
        if okres == 1:
            kupon = sztuki * _grosz(100 * r / 12)
        elif okres == 12 and wiek % 12 == 0:
            if kapitalizacja:
                wartosc *= 1 + r
            else:
                kupon = sztuki * _grosz(100 * r)
        podatek += belka * kupon
        gotowka += kupon * (1 - belka)
        wykup = wiek == termin
        if wykup:
            odsetki = sztuki * (o["odsetki_wykup"] if okres == 3 else _grosz(wartosc) - 100)
            podatek += belka * odsetki
            gotowka += 100 * sztuki + odsetki * (1 - belka)
            sztuki, wartosc, wiek = 0, 100.0, 0
        if konto == "oki" and t % 12 == 0:
            podatek_oki += _stawka_oki(2026 + t // 12, ref, p) * max(sztuki * dzis() + gotowka - p["oki"]["limit_oszczednosci"], 0.0)
        if wykup and t < miesiecy:
            sztuki = math.floor(gotowka / 100)
            gotowka -= 100 * sztuki
    przed_terminem = wiek > 0 and sztuki > 0
    if przed_terminem:
        narosle = oplata = 0.0
        if o["oplata_tryb"] != "brak":
            narosle = dzis() - 100
            do_odsetek = o["oplata_tryb"] == "odsetki" or wiek < okres
            oplata = min(o["oplata"], narosle) if do_odsetek else o["oplata"]
        dochod = sztuki * (narosle - oplata)
        podatek += belka * max(dochod, 0.0)
        oplaty = sztuki * oplata
        gotowka += 100 * sztuki + dochod - belka * max(dochod, 0.0)
    if konto == "oki" and miesiecy % 12:
        podatek_oki += _stawka_oki(2027 + miesiecy // 12, ref, p) * max(gotowka - p["oki"]["limit_oszczednosci"], 0.0) * (miesiecy % 12) / 12
    koniec = gotowka - podatek_oki
    return {"na_reke": koniec, "podatek": podatek + podatek_oki, "oplaty": oplaty, "przed_terminem": przed_terminem,
            "po_inflacji": koniec / (1 + infl) ** (miesiecy / 12), "rocznie": (koniec / kwota) ** (12 / miesiecy) - 1}


# ---------------------------------------------------------------- PPK
def ppk(d: dict, p: dict = PARAMS) -> dict:
    """PPK miesiąc po miesiącu: zostać do 60. urodzin, wypłacić wcześniej albo wypisać się i odkładać samemu na zwykłym koncie."""
    q, belka = p["ppk"], p["pit"]["belka"]
    pensja, lata, r = d["pensja"], d["lata"], d.get("zwrot", 0.05)
    moja, firma, pit = d.get("wplata_pracownika", 0.02), d.get("wplata_firmy", 0.015), d.get("stawka_pit", p["pit"]["stawka_1"])
    obnizona = moja < 0.02
    _wymagaj(pensja > 0 and lata >= 1, "pensja powyżej 0 i co najmniej 1 rok")
    _wymagaj(not obnizona or pensja <= 1.2 * p["placa_minimalna"], "wpłata poniżej 2% tylko przy pensji do 1,2 płacy minimalnej")
    g, ga = _mies((1 + r) * (1 - d.get("oplata", q["oplata_max"])) - 1), _mies(r)
    e, f = pensja * moja, pensja * firma
    prog = 0.035 * 6 * p["placa_minimalna"] * (0.25 if obnizona else 1.0)
    z_moich = z_firmy = z_panstwa = sam = 0.0
    for t in range(1, 12 * lata + 1):
        z_moich, z_firmy = z_moich * (1 + g) + e, z_firmy * (1 + g) + f
        z_panstwa = z_panstwa * (1 + g) + (q["powitalna"] if t == 3 else 0.0)
        if t > 12 and t % 12 == 4 and 12 * (e + f) >= prog - 1e-9:
            z_panstwa += q["doplata_roczna"]
        sam = sam * (1 + ga) + e + f * pit
    n = 12 * lata
    zysk = z_moich - n * e + 0.7 * (z_firmy - n * f)
    wlasne = n * (e + f * pit)
    return {"zostac_do_60": z_moich + z_firmy + z_panstwa, "wyplata_przed_60": z_moich + 0.7 * z_firmy - belka * max(zysk, 0.0),
            "wyplata_przed_60_do_zus": 0.3 * z_firmy, "samemu": sam - belka * max(sam - wlasne, 0.0), "z_wlasnej_kieszeni": wlasne}


# ---------------------------------------------------------------- etat, zlecenie, działalność
def _skala(dochod: float, p: dict) -> float:
    s, x = p["pit"], max(dochod, 0.0)
    return max(s["stawka_1"] * min(x, s["prog"]) + s["stawka_2"] * max(x - s["prog"], 0.0) - s["kwota_zmniejszajaca"], 0.0)


def _pensja(brutto: float, chorobowa: bool, p: dict) -> dict:
    z = p["zus"]
    lim = min(brutto, z["limit_roczny"])
    spol = lim * (z["emerytalna_pracownik"] + z["rentowa_pracownik"]) + (brutto * z["chorobowa"] if chorobowa else 0.0)
    return {"brutto": brutto, "spoleczne": spol, "zdrowotna": z["zdrowotna"] * (brutto - spol),
            "koszt_firmy": brutto + lim * (z["emerytalna_firma"] + z["rentowa_firma"]) + brutto * (z["wypadkowa"] + z["fundusz_pracy"] + z["fgsp"])}


def umowa_o_prace(d: dict, p: dict = PARAMS) -> dict:
    """Rok na etacie: 12 równych pensji, podstawowe koszty uzyskania, bez PPK i ulg."""
    _wymagaj(d["brutto_mies"] > 0, "pensja powyżej 0")
    w = _pensja(12 * d["brutto_mies"], True, p)
    pit = _skala(w["brutto"] - w["spoleczne"] - p["pit"]["koszty_etat"], p)
    return {**w, "pit": pit, "na_reke": w["brutto"] - w["spoleczne"] - w["zdrowotna"] - pit}


def umowa_zlecenie(d: dict, p: dict = PARAMS) -> dict:
    """Rok na zleceniu jako jedynym tytule do ubezpieczeń, koszty 20%."""
    _wymagaj(d["brutto_mies"] > 0, "kwota powyżej 0")
    w = _pensja(12 * d["brutto_mies"], d.get("chorobowa", True), p)
    pit = _skala((w["brutto"] - w["spoleczne"]) * (1 - p["pit"]["koszty_zlecenie"]), p)
    return {**w, "pit": pit, "na_reke": w["brutto"] - w["spoleczne"] - w["zdrowotna"] - pit}


def dzialalnosc(d: dict, p: dict = PARAMS) -> dict:
    """Rok na działalności: skala, liniowy albo ryczałt. `bez_pit`: część przychodu zwolniona z PIT (ulga na powrót). Najniższa zdrowotna za rok kalendarzowy: styczeń od płacy minimalnej z 2026 r., od lutego z 2027 r."""
    z, forma, zus = p["zus"], d["forma"], d.get("zus", "duzy")
    _wymagaj(forma in ("skala", "liniowy", "ryczalt") and zus in ("start", "maly", "duzy"), "nieznana forma albo ZUS")
    przychod, koszty, wolne = d["przychod"], d.get("koszty", 0.0), min(d.get("bez_pit", 0.0), d["przychod"])
    skladki = z["emerytalna"] + z["rentowa"] + z["chorobowa"] + z["wypadkowa"]
    if zus == "duzy":
        spol, fp = 12 * 0.6 * z["prognoza_plac"] * skladki, 12 * 0.6 * z["prognoza_plac"] * z["fundusz_pracy"]
    else:  # „start”: pół roku bez składek społecznych, potem pół roku małego ZUS-u
        spol, fp = (12 if zus == "maly" else 6) * 0.3 * p["placa_minimalna"] * skladki, 0.0
    if forma == "ryczalt":
        x = przychod - spol
        zdr = 12 * z["zdrowotna"] * z["srednia_iv_kw"] * (0.6 if x <= 60_000 else 1.0 if x <= 300_000 else 1.8)
        # ryczałt nie ma kosztów, a składek od przychodu bez PIT nie odliczysz (art. 26 ust. 1 pkt 2 ustawy o PIT)
        spol_odl = spol * (przychod - wolne) / przychod if przychod else 0.0
        pit = max(przychod - wolne - spol_odl - zdr / 2, 0.0) * d.get("stawka_ryczaltu", 0.12)
    else:
        dochod = przychod - koszty - spol - fp
        zdr = max((z["zdrowotna"] if forma == "skala" else z["zdrowotna_liniowy"]) * dochod, z["zdrowotna_min_rok"])
        pit = (_skala(dochod - wolne, p) if forma == "skala"
               else max(dochod - wolne - min(zdr, z["limit_zdrowotnej_liniowy"]), 0.0) * p["pit"]["liniowy"])
    return {"spoleczne": spol + fp, "zdrowotna": zdr, "pit": pit, "na_reke": przychod - koszty - spol - fp - zdr - pit}


def ulga_na_powrot(d: dict, p: dict = PARAMS) -> dict:
    """PIT bez ulgi i z ulgą (przychód do limitu bez podatku) w jednym roku oraz zysk przez wszystkie lata ulgi."""
    u, forma = p["ulga_na_powrot"], d.get("forma", "uop")
    if forma == "uop":
        e = umowa_o_prace({"brutto_mies": d["kwota_mies"]}, p)
        bez, brutto = e["pit"], e["brutto"]
        reszta = brutto - min(brutto, u["limit"])
        # bez PIT są pierwsze zarobki w roku, z pełną składką (limit 30-krotności działa dopiero pod koniec roku)
        skladki = e["spoleczne"] - _pensja(brutto - reszta, True, p)["spoleczne"]
        z_ulga = _skala(reszta - skladki - min(p["pit"]["koszty_etat"], reszta), p)
    else:
        wspolne = {**{k: v for k, v in d.items() if k in ("forma", "zus", "stawka_ryczaltu")},
                   "przychod": 12 * d["kwota_mies"], "koszty": 12 * d.get("koszty_mies", 0.0)}
        bez, z_ulga = dzialalnosc(wspolne, p)["pit"], dzialalnosc({**wspolne, "bez_pit": u["limit"]}, p)["pit"]
    return {"pit_bez_ulgi": bez, "pit_z_ulga": z_ulga, "zysk_rocznie": bez - z_ulga, "zysk_razem": u["lat"] * (bez - z_ulga)}


# ---------------------------------------------------------------- PIT-38
def _data(s) -> date:
    _wymagaj(isinstance(s, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", s) is not None, "data w formacie RRRR-MM-DD")
    return date.fromisoformat(s)


def pit38(d: dict, p: dict = PARAMS) -> dict:
    """Sprzedaż papierów metodą FIFO, osobno dla rachunku i instrumentu; kwoty w walucie razy kurs NBP z dnia roboczego przed transakcją."""
    rok, q, belka = d["rok"], p["strata"], p["pit"]["belka"]
    kolejki: dict = {}
    przychod = koszty = 0.0
    ulozone = sorted((t for t in d["transakcje"] if _data(t["data"]).year <= rok), key=lambda t: t["data"])
    for t in ulozone:
        n, kurs, prow = t["ilosc"], t.get("kurs", 1.0), t.get("prowizja", 0.0)
        _wymagaj(t["typ"] in ("kupno", "sprzedaz") and n > 0 and t["cena"] >= 0 and kurs > 0 and prow >= 0, "błędna transakcja")
        partie = kolejki.setdefault((t.get("rachunek", ""), t["instrument"]), [])
        if t["typ"] == "kupno":
            partie.append([n, (n * t["cena"] + prow) * kurs / n])
            continue
        _wymagaj(sum(x[0] for x in partie) >= n - 1e-9, "sprzedaż bez wcześniejszego zakupu")
        zostalo, koszt = n, prow * kurs
        while zostalo > 1e-12 and partie:
            bierz = min(partie[0][0], zostalo)
            koszt += bierz * partie[0][1]
            partie[0][0] -= bierz
            zostalo -= bierz
            if partie[0][0] <= 1e-12:
                partie.pop(0)
        if _data(t["data"]).year == rok:
            przychod += n * t["cena"] * kurs
            koszty += koszt
    dochod, odliczono = przychod - koszty, 0.0
    for s in sorted(d.get("straty", []), key=lambda s: s["rok"]):
        zostaje = max(s["kwota"] - s.get("odliczono_dotad", 0.0), 0.0)
        limit = min(zostaje, q["jednorazowo"] if s.get("jednorazowo") else q["czesc_roczna"] * s["kwota"])
        if 1 <= rok - s["rok"] <= q["lat"]:
            odliczono += max(min(limit, dochod - odliczono), 0.0)
    podstawa = _zl(max(dochod - odliczono, 0.0))
    return {"przychod": przychod, "koszty": koszty, "dochod": dochod, "odliczone_straty": odliczono, "podstawa_zl": podstawa,
            "podatek_zl": _zl(podstawa * belka), "strata_roku": max(-dochod, 0.0)}


def dywidenda(d: dict, p: dict = PARAMS) -> dict:
    """Dywidenda z zagranicy: 19% minus podatek pobrany u źródła, najwyżej do stawki z umowy podatkowej i do 19%.

    Limit: `limit_odliczenia` (ułamek) albo `kraj` "USA" (15% z umowy). Bez limitu, gdy podatek pobrano, błąd: stawkę bierzesz z umowy z krajem źródła.
    `doplata_zl` to pełne złote przy jednej dywidendzie w roku; przy kilku zsumuj `doplata` i zaokrąglij raz.
    """
    b, belka = d["brutto"] * d.get("kurs", 1.0), p["pit"]["belka"]
    pobrany = b * d["pobrano"]
    limit = d.get("limit_odliczenia", p["dywidendy_umowa"].get(d.get("kraj")))
    _wymagaj(limit is not None or pobrany == 0, "podaj limit_odliczenia: stawkę dywidend z umowy podatkowej z krajem źródła")
    odliczenie = min(pobrany, b * min(limit or 0.0, belka))
    return {"brutto_pln": b, "pobrany_za_granica": pobrany, "odliczenie": odliczenie, "doplata": belka * b - odliczenie, "doplata_zl": _zl(belka * b - odliczenie),
            "na_reke": b - pobrany - (belka * b - odliczenie)}


# ---------------------------------------------------------------- XIRR
def xirr(d: dict, p: dict = PARAMS) -> dict:
    """Roczna stopa zwrotu z wpłat (minus) i wypłat (plus) o dowolnych datach, rok = 365 dni. Przy kilku rozwiązaniach: najbliższe zera."""
    pary = [(_data(x["data"]), x["kwota"]) for x in d["przeplywy"]]
    _wymagaj(any(k < 0 for _, k in pary) and any(k > 0 for _, k in pary), "potrzebna co najmniej jedna wpłata i jedna wypłata")
    start = min(x for x, _ in pary)
    lata = [((x - start).days / 365, k) for x, k in pary]
    _wymagaj(max(t for t, _ in lata) > 0, "potrzebne co najmniej dwie różne daty")

    def npv(g):
        return sum(k * math.exp(-g * t) for t, k in lata)
    krok, f0 = 0.05, npv(0.0)
    if f0 == 0:
        return {"stopa": 0.0}
    for i in range(400):
        for znak in (1, -1):
            a, b = znak * i * krok, znak * (i + 1) * krok
            fa, fb = npv(a), npv(b)
            if (fa > 0) != (fb > 0):
                for _ in range(100):
                    m = (a + b) / 2
                    if (npv(m) > 0) == (fa > 0):
                        a = m
                    else:
                        b = m
                return {"stopa": math.exp((a + b) / 2) - 1}
    return {"stopa": None}


# ---------------------------------------------------------------- kredyt
def rata(kapital: float, oprocentowanie: float, miesiecy: int) -> float:
    if kapital <= 0 or miesiecy <= 0:
        return 0.0
    i = oprocentowanie / 12
    return kapital / miesiecy if i == 0 else kapital * i / (1 - (1 + i) ** -miesiecy)


def nadplata_kredytu(d: dict, p: dict = PARAMS) -> dict:
    """Równe raty. `tryb`: okres (rata bez zmian, krócej), rata (niższa rata), rata_plus_roznica (niższa rata, a różnicę dopłacasz)."""
    k, r, n, tryb = d["kapital"], d["oprocentowanie"], d["miesiecy"], d.get("tryb", "okres")
    _wymagaj(k > 0 and r >= 0 and n >= 1 and tryb in ("okres", "rata", "rata_plus_roznica"), "błędne dane kredytu")
    rata0 = rata(k, r, n)

    def splacaj(stala, raz):
        saldo, odsetki, m = k, 0.0, 0
        while saldo > 1e-9 and m < n:
            m += 1
            ods = saldo * r / 12
            odsetki += ods
            rt = rata0 if tryb == "okres" else rata(saldo, r, n - m + 1)
            extra = stala + (rata0 - rt if tryb == "rata_plus_roznica" else 0.0) + (raz if m == d.get("miesiac_jednorazowej", 12) else 0.0)
            rt = min(rt, saldo + ods)
            saldo = saldo + ods - rt - min(max(extra, 0.0), saldo + ods - rt)
        return m, odsetki
    m0, o0 = splacaj(0.0, 0.0)
    m1, o1 = splacaj(d.get("nadplata_mies", 0.0), d.get("nadplata_jednorazowa", 0.0))
    return {"rata": rata0, "odsetki_bez_nadplaty": o0, "odsetki": o1, "oszczednosc": o0 - o1, "miesiecy": m1, "miesiecy_krocej": m0 - m1}


# ---------------------------------------------------------------- krach w złotych
def krach_w_zlotych(d: dict, p: dict = PARAMS) -> dict:
    """S&P 500 z dywidendami w złotych, dane roczne z `params`: wpłaty na początku roku, bez podatku i opłat."""
    h, start, lata = p["krach"], d["rok_startu"], d["lata"]
    _wymagaj(lata >= 1 and str(start) in h["akcje_usd"] and str(start + lata - 1) in h["akcje_usd"], "rok poza danymi")
    v = usd = 0.0
    ceny = szczyt = jedna = 1.0
    wplacone = spadek = 0.0
    for i in range(lata):
        r = start + i
        wplata = d.get("wplata_roczna", 0.0) + (d.get("kwota", 0.0) if i == 0 else 0.0)
        a, fx = 1 + h["akcje_usd"][str(r)], h["usdpln"][str(r)] / h["usdpln"][str(r - 1)]
        v, usd = (v + wplata) * a * fx, (usd + wplata) * a
        wplacone += wplata
        ceny *= 1 + h["inflacja"][str(r)]
        jedna *= a * fx
        szczyt = max(szczyt, jedna)
        spadek = min(spadek, jedna / szczyt - 1)
    return {"wplacone": wplacone, "wartosc": v, "wartosc_bez_zmian_kursu": usd, "wartosc_po_inflacji": v / ceny, "najwiekszy_spadek": spadek}


# ---------------------------------------------------------------- Coast FIRE
def _renta(mies_kwota: float, m: float, n: int) -> float:
    """Wartość dziś stałej kwoty wypłacanej przez `n` miesięcy, na początku miesiąca."""
    return mies_kwota * (n if abs(m) < 1e-12 else (1 - (1 + m) ** -n) / m * (1 + m))


def coast_fire(d: dict, p: dict = PARAMS) -> dict:
    """Ile mieć dziś, żeby bez nowych wpłat dojść do emerytury z portfela. Kwoty w cenach z dziś, na rękę."""
    r, konto = d.get("zwrot_realny", 0.04), d.get("konto", "ike")
    wiek, cel, zus_od = d["wiek"], d.get("wiek_docelowy", 60), d.get("wiek_emerytury_zus", 65)
    _wymagaj(cel > wiek and r >= 0 and konto in ("ike", "ikze", "oki", "zwykle"), "błędny wiek, zwrot albo konto")
    if konto == "oki":
        r = (1 + r) * (1 - _stawka_oki(2028, p["oki"]["stopa_ref"], p)) - 1
    m, n, most = _mies(r), 12 * (cel - wiek), max(12 * (zus_od - cel), 0)
    f = 1.0
    if konto == "ikze":
        f = 1 / (1 - p["ikze"]["podatek_wyplaty"])
    elif konto == "zwykle":
        f = 1 / (1 - p["pit"]["belka"] * max(1 - ((1 + r) * (1 + d.get("inflacja", 0.025))) ** (wiek - cel), 0.0))
    wydatki = d["wydatki_mies"]
    na_stale = 12 * max(wydatki - d.get("emerytura_zus_mies", 0.0), 0.0) * f / d.get("stopa_wyplaty", 0.04)
    kapital = na_stale * (1 + m) ** -most + (_renta(wydatki * f, m, most) if most else 0.0)
    v, za = d.get("kapital_teraz", 0.0), None
    for t in range(n + 1):
        if v >= kapital * (1 + m) ** (t - n) - 1e-6:
            za = t
            break
        v = v * (1 + m) + d.get("wplata_mies", 0.0)
    w = {"kapital_na_emeryture": kapital, "coast_dzis": kapital * (1 + m) ** -n, "coast_za_miesiecy": za}
    if "dochod_barista_mies" in d:
        w["barista_dzis"] = w["coast_dzis"] + _renta(max(wydatki - d["dochod_barista_mies"], 0.0) * f, m, n)
    return w


# ---------------------------------------------------------------- z którego konta wypłacać na emeryturze
def kolejnosc_wyplat(d: dict, p: dict = PARAMS) -> dict:
    """Trzy kolejności: a) po równo, b) zwykłe, OKI, IKZE, IKE, c) OKI ponad zwolnienie, zwykłe, IKZE, reszta OKI, IKE.

    Gdy przed 65. urodzinami inne konta są puste, wraca całe IKZE z podatkiem według skali (bez kwoty wolnej), a nadwyżka idzie na zwykłe konto.
    Rok: wypłata na początku, wzrost, podatek OKI. Pola `_dzis` są w cenach z dziś. `starcza_na_lat`: do pierwszego roku bez pełnej wypłaty (null: nie zabrakło do 110 lat).
    """
    wiek, do, r, i = d.get("wiek", 60), d.get("do_wieku", 90), d.get("zwrot", 0.05), d.get("inflacja", 0.025)
    wolne, ref = d.get("zwolnienie_oki", p["oki"]["limit_laczny"]), d.get("stopa_ref", p["oki"]["stopa_ref"])
    _wymagaj(60 <= wiek < do <= 110 and r > -1 and i > -1 and d["wyplata_mies"] >= 0, "wiek od 60 lat, zwrot i inflacja powyżej -100%")
    sr = 1.0 if abs(r) < 1e-12 else r / math.log1p(r)
    belka, ryczalt = p["pit"]["belka"], p["ikze"]["podatek_wyplaty"]
    wynik, najlepsza, rekord = {}, "a", None

    def zwrot_ikze(kw):
        return p["pit"]["stawka_1"] * min(kw, p["pit"]["prog"]) + p["pit"]["stawka_2"] * max(kw - p["pit"]["prog"], 0.0)
    for s in "abc":
        z, koszt = d.get("zwykle", 0.0), d.get("zwykle_wplacone", d.get("zwykle", 0.0))
        o, x, e = d.get("oki", 0.0), d.get("ikze", 0.0), d.get("ike", 0.0)
        _wymagaj(min(z, koszt, o, x, e) >= 0, "kwoty nie mogą być ujemne")
        podatki = dzis = zostaje = 0.0
        starcza = None
        for t in range(110 - wiek):
            ceny = (1 + i) ** t
            potrzeba = 12 * max(d["wyplata_mies"] - (d.get("zus_mies", 0.0) if wiek + t >= d.get("wiek_zus", 65) else 0.0), 0.0) * ceny
            fz = 1 - belka * max(1 - koszt / z, 0.0) if z > 0 else 1.0     # ile zostaje na rękę z 1 zł ze zwykłego konta
            fx = 1 - ryczalt if wiek + t >= 65 else 0.0                  # przed 65. urodzinami nie da się wypłacić części
            if s == "a":
                razem = z * fz + o + x * fx + e
                q = min(potrzeba / razem, 1.0) if razem > 0 else 0.0
                wz, wo, wx, we = q * z, q * o, q * x if fx else 0.0, q * e
            else:
                brak = potrzeba
                wo = min(max(o - wolne / sr, 0.0), brak) if s == "c" else 0.0
                brak -= wo
                wz = min(z, brak / fz)
                brak -= wz * fz
                if s == "b":
                    wo = min(o, brak)
                    brak -= wo
                wx = min(x, brak / fx) if fx else 0.0
                brak -= wx * fx
                if s == "c":
                    reszta = min(o - wo, brak)
                    wo, brak = wo + reszta, brak - reszta
                we = min(e, brak)
            wzieto = wz * fz + wo + wx * fx + we
            koszt *= 1 - wz / z if z > 0 else 1.0
            danina_ikze = 0.0
            if potrzeba - wzieto > 0.005 and wiek + t < 65 and x > 0:
                danina_ikze = zwrot_ikze(x)
                ze_zwrotu = min(potrzeba - wzieto, x - danina_ikze)
                rok_z = wz * (1 - fz)
                z, wz, koszt = x - danina_ikze - ze_zwrotu, 0.0, x - danina_ikze - ze_zwrotu
                x, wzieto, danina_ikze = 0.0, wzieto + ze_zwrotu, danina_ikze + rok_z
            if starcza is None and potrzeba - wzieto > 0.005:
                starcza = t + wzieto / potrzeba
            z, x, e, o = (z - wz) * (1 + r), (x - wx) * (1 + r), (e - we) * (1 + r), o - wo
            danina = min(_stawka_oki(2027 + t, ref, p) * max(o * sr - wolne, 0.0), o * (1 + r))
            o = o * (1 + r) - danina
            if wiek + t < do:
                rok = wz * (1 - fz) + (wx * (1 - fx) if fx else 0.0) + danina_ikze + danina
                podatki, dzis = podatki + rok, dzis + rok / ceny
            if wiek + t == do - 1:
                zostaje = z - belka * max(z - koszt, 0.0) + o + (x * (1 - ryczalt) if do >= 65 else x - zwrot_ikze(x)) + e
        wynik |= {f"{s}_podatki": podatki, f"{s}_podatki_dzis": dzis, f"{s}_starcza_na_lat": starcza, f"{s}_zostaje": zostaje,
                  f"{s}_zostaje_dzis": zostaje / (1 + i) ** (do - wiek)}
        klucz = (999.0 if starcza is None else starcza, zostaje)
        if rekord is None or klucz[0] > rekord[0] + 1e-6 or (abs(klucz[0] - rekord[0]) <= 1e-6 and klucz[1] > rekord[1] + 0.005):
            najlepsza, rekord = s, klucz
    return {**wynik, "najlepsza": najlepsza}


# ---------------------------------------------------------------- kiedy wynik się odwraca
def prog_odwrocenia(d: dict, p: dict = PARAMS) -> dict:
    """Wartość jednego założenia, przy której dwa wybory dają tyle samo: pierwsza zmiana zwycięzcy w podanym zakresie (null: brak).

    `nadplata_vs_etf`: zwrot ETF-u na zwykłym koncie; `lokata_vs_obligacje`: oprocentowanie lokaty odnawianej co rok; `oki_vs_zwykle`: jednorazowa wpłata.
    """
    typ = d["typ"]
    if typ == "nadplata_vs_etf":
        k, n, e, i = d["kapital"], d["miesiecy"], d["nadplata_mies"], d["oprocentowanie"] / 12
        _wymagaj(k > 0 and n >= 1 and e > 0 and i >= 0, "błędne dane kredytu")
        stala = rata(k, d["oprocentowanie"], n)
        wplaty, saldo = [], k
        for _ in range(n):
            zaplacone = min(stala + e, saldo * (1 + i))
            saldo = saldo * (1 + i) - zaplacone
            wplaty.append(stala + e - zaplacone)

        def roznica(x):
            def majatek(w):
                v = 0.0
                for kwota in w:
                    v = v * (1 + x / 12) + kwota
                return v - p["pit"]["belka"] * max(v - sum(w), 0.0)
            return majatek([e] * n) - majatek(wplaty)
        siatka = [0.02 * j for j in range(21)]
        nazwy = ("etf", "nadplata")
    elif typ == "lokata_vs_obligacje":
        obl = obligacja(d["obligacja"], p)["na_reke"]
        kwota, n = d["obligacja"]["kwota"], d["obligacja"]["miesiecy"]
        b = 0.0 if d["obligacja"].get("konto", "zwykle") == "ike" else p["pit"]["belka"]

        def roznica(x):
            return kwota * (1 + x * (1 - b)) ** (n // 12) * (1 + x * (1 - b) * (n % 12) / 12) - obl
        siatka = [0.01 * j for j in range(61)]
        nazwy = ("lokata", "obligacje")
    else:
        _wymagaj(typ == "oki_vs_zwykle", "nieznany typ porównania")

        def roznica(x):
            return (oki_po_latach({"kapital": x, "zwrot": d["zwrot"], "lata": d["lata"], "grupa": d.get("grupa", "inwestycje")}, p)["na_koniec"]
                    - _zwykle(x, d["zwrot"], d["lata"], p))
        siatka = [1000.0 * 10 ** (j / 12) for j in range(61)]
        nazwy = ("oki", "zwykle")
    x0, znak0 = siatka[0], 0
    for x in siatka:
        r = roznica(x)
        znak = 0 if abs(r) < 1e-6 else 1 if r > 0 else -1
        if znak and znak0 and znak != znak0:
            lo, hi = x0, x
            for _ in range(60):
                s = (lo + hi) / 2
                if (roznica(s) > 0) == (znak0 > 0):
                    lo = s
                else:
                    hi = s
            return {"prog": hi, "ponizej": nazwy[0 if znak0 > 0 else 1], "powyzej": nazwy[0 if znak > 0 else 1]}
        if znak:
            x0, znak0 = x, znak
    kto = nazwy[0 if znak0 > 0 else 1] if znak0 else None
    return {"prog": None, "ponizej": kto, "powyzej": kto}


# ---------------------------------------------------------------- rata po zmianie stóp
def stres_raty(d: dict, p: dict = PARAMS) -> dict:
    """Rata równa po zmianie oprocentowania. `stala_mies`: ile miesięcy stopa jest jeszcze stała (0 = zmienna już dziś); wtedy działa też nadpłata."""
    k, r, n, m = d["kapital"], d["oprocentowanie"], d["miesiecy"], d.get("stala_mies", 0)
    _wymagaj(k > 0 and r >= 0 and n >= 1 and 0 <= m < n and d["dochod_mies"] > 0, "błędne dane kredytu")
    dzis, saldo = rata(k, r, n), k
    for t in range(m):
        ods = saldo * r / 12
        nadplata = d.get("nadplata_mies", 0.0) if t < d.get("nadplata_miesiecy", 36) else 0.0
        saldo = max(saldo + ods - dzis - nadplata, 0.0)
    nowa = rata(saldo, max(r + d["zmiana"], 0.0), n - m)
    return {"rata_dzis": dzis, "saldo_przy_zmianie": saldo, "rata_po_zmianie": nowa, "wzrost_raty": nowa - dzis, "dsti_dzis": dzis / d["dochod_mies"],
            "dsti_po_zmianie": nowa / d["dochod_mies"], "poduszka_6_rat": 6 * nowa}


# ---------------------------------------------------------------- majątek na tle badania z 2016 r., ceny w minutach pracy
def majatek_percentyl(d: dict, p: dict = PARAMS) -> dict:
    """Jaka część gospodarstw domowych w badaniu z jesieni 2016 r. miała mniej. Między decylami linia prosta, poza nimi tylko granica: 10% albo 90%."""
    m = p["majatek_2016"]
    _wymagaj(d["aktywa"] >= 0 and d.get("dlugi", 0.0) >= 0, "aktywa i długi podaj jako kwoty od 0")
    netto = d["aktywa"] - d.get("dlugi", 0.0)

    def czesc(x):
        q = m["decyle_zl"]
        if x <= q[0]:
            return 0.1, x < q[0]
        for j in range(1, 9):
            if x <= q[j]:
                return (j + (x - q[j - 1]) / (q[j] - q[j - 1])) / 10, False
        return 0.9, True
    po = netto / m["ceny_od_badania"]
    (bez, _), (z, granica) = czesc(netto), czesc(po)
    return {"majatek_netto": netto, "w_zlotych_z_2016": po, "percentyl": z, "tylko_granica": granica, "percentyl_bez_poprawki_na_ceny": bez}


def minuty_pracy(d: dict, p: dict = PARAMS) -> dict:
    """Ile minut pracy kosztuje rzecz za `cena` zł przy miesięcznej płacy `placa_mies` i liczbie godzin pracy w miesiącu."""
    _wymagaj(d["placa_mies"] > 0 and d.get("godziny_mies", 168) > 0, "płaca i liczba godzin muszą być większe od 0")
    godzina = d["placa_mies"] / d.get("godziny_mies", 168)
    return {"placa_za_godzine": godzina, "minuty": 60 * d["cena"] / godzina}


# ---------------------------------------------------------------- pensja kontra ceny, zakup w godzinach pracy
def podwyzka(d: dict, p: dict = PARAMS) -> dict:
    """Pensja na tle cen GUS od miesiąca `rok_od`-`miesiac_od` do ostatniego w danych. Pełne lata ze wskaźnika rok do roku, reszta z miesięcznych."""
    c = p["ceny"]
    rok, mies = d["rok_od"], d.get("miesiac_od", 1)
    i, koniec = 12 * (rok - int(c["od"][:4])) + mies - 1, len(c["mm"]) - 1
    _wymagaj(1 <= mies <= 12 and 0 <= i < koniec, "miesiąc poza danymi GUS")
    _wymagaj(d["wtedy"] > 0 and d["dzis"] >= 0, "pensja musi być większa od zera")
    m = 1.0
    while i + 12 <= koniec:
        i += 12
        m *= 1 + c["rr"][i] / 100
    while i < koniec:
        i += 1
        m *= 1 + c["mm"][i] / 100
    trzeba = d["wtedy"] * m
    return {"mnoznik_cen": m, "potrzeba": trzeba, "realnie": d["dzis"] / trzeba - 1, "roznica": d["dzis"] - trzeba, "kwotowo": d["dzis"] / d["wtedy"] - 1}


def godzina_zycia(d: dict, p: dict = PARAMS) -> dict:
    """Stawka za godzinę razem z dojazdami i kosztami pracy oraz cena zakupu w godzinach, dniach i miesiącach. Tydzień: 5 dni pracy."""
    tygodni, netto, cena = 52 / 12, d["netto"], d.get("koszt_zakupu", 0.0)
    _wymagaj(netto > 0 and d["godziny_tyg"] > 0 and d.get("dojazd_min", 0) >= 0 and d.get("koszty_mies", 0) >= 0 and cena >= 0, "pensja i godziny większe od zera, reszta od zera")
    zostaje = netto - d.get("koszty_mies", 0.0)
    _wymagaj(zostaje > 0, "koszty pracy zjadają całą pensję")
    dojazdy = d.get("dojazd_min", 0) / 60 * 5 * tygodni
    czas = d["godziny_tyg"] * tygodni + dojazdy
    stawka = zostaje / czas
    godziny = cena / stawka
    return {"zwykla_stawka": netto / 168, "prawdziwa_stawka": stawka, "godziny_mies": czas, "dojazdy_mies": dojazdy, "zakup_godzin": godziny,
            "zakup_dni": godziny / (czas / (5 * tygodni)), "zakup_miesiecy": cena / zostaje}


# ---------------------------------------------------------------- kilka długów: lawina i kula śnieżna
def splata_dlugow(d: dict, p: dict = PARAMS) -> dict:
    """Same raty, lawina (najpierw najdroższy) i kula (najpierw najmniejszy) przy stałej kwocie co miesiąc. Odsetki do grosza. null: dług dalej jest po 50 latach."""
    dlugi, doplata = d["dlugi"], d.get("doplata_mies", 0.0)
    _wymagaj(len(dlugi) > 0 and doplata >= 0 and all(x["saldo"] > 0 and x["oprocentowanie"] >= 0 and x["rata"] >= 0 for x in dlugi), "błędne dane długów")
    saldo0, raty = [_grosz(x["saldo"]) for x in dlugi], [_grosz(x["rata"]) for x in dlugi]
    budzet = _grosz(sum(raty) + _grosz(doplata))
    nr = range(len(dlugi))

    def przebieg(kolejka):
        saldo, konce, odsetki, m = list(saldo0), [0] * len(dlugi), 0.0, 0
        while any(s > 0 for s in saldo):
            if m == 600:
                return None, None, None
            m, pula = m + 1, budzet
            for i in nr:
                if saldo[i] > 0:
                    o = _grosz(saldo[i] * dlugi[i]["oprocentowanie"] / 12)
                    w = min(raty[i], _grosz(saldo[i] + o))
                    saldo[i], odsetki, pula = _grosz(saldo[i] + o - w), odsetki + o, _grosz(pula - w)
            for i in kolejka:
                w = min(saldo[i], pula)
                saldo[i], pula = _grosz(saldo[i] - w), _grosz(pula - w)
            for i in nr:
                if saldo[i] <= 0 and not konce[i]:
                    konce[i] = m
        return m, _grosz(odsetki), konce
    wynik = {"budzet": budzet}
    for nazwa, kolejka in (("raty", []), ("lawina", sorted(nr, key=lambda i: (-dlugi[i]["oprocentowanie"], dlugi[i]["saldo"]))),
                           ("kula", sorted(nr, key=lambda i: (dlugi[i]["saldo"], -dlugi[i]["oprocentowanie"])))):
        wynik[f"{nazwa}_miesiecy"], wynik[f"{nazwa}_odsetki"], wynik[f"{nazwa}_konce"] = przebieg(kolejka)
    a, b = wynik["lawina_odsetki"], wynik["kula_odsetki"]
    return {**wynik, "lawina_taniej": None if a is None or b is None else b - a}


# ---------------------------------------------------------------- koszty funduszy
def koszty_tfi(d: dict, p: dict = PARAMS) -> dict:
    """Jedna wpłata w funduszu z kosztem jak mediana kategorii (KID 12 towarzystw) albo z podaną `oplata`. Koszt schodzi na koniec każdego roku."""
    mediany = p["koszty_tfi"]["mediany"]
    _wymagaj(d["kategoria"] in mediany, "nieznana kategoria funduszy")
    mediana = mediany[d["kategoria"]]
    k, z, lata, oplata = d["kwota"], d.get("zwrot", 0.05), d["lata"], d.get("oplata", mediana)
    _wymagaj(k >= 0 and z > -1 and lata >= 0 and 0 <= oplata < 1, "błędna kwota, zwrot albo opłata")
    bez = funduszu = typowy = k
    for _ in range(lata):
        bez, funduszu, typowy = bez * (1 + z), funduszu * (1 + z) * (1 - oplata), typowy * (1 + z) * (1 - mediana)
    return {"mediana": mediana, "oplata": oplata, "bez_kosztow": bez, "na_koniec": funduszu, "koszt_razem": bez - funduszu, "na_koniec_mediana": typowy, "roznica_do_mediany": funduszu - typowy}


# ---------------------------------------------------------------- własna firma czy spółka z o.o.
def jdg_vs_spolka(d: dict, p: dict = PARAMS) -> dict:
    """Rok w pięciu wariantach. `majatek`: kieszeń i pieniądze w spółce, `po_wyplacie`: gdyby wypłacić wszystko dziś, `brak`: ile brakuje do kwoty na życie.

    Ze spółki tylko dywidenda. `wspolnicy`: jeden (pełny ZUS i zdrowotna od średniej płacy) albo kilku (bez składek). Ryczałt null: przychód ponad limit.
    """
    przychod, koszty, na_zycie = d["przychod"], d.get("koszty", 0.0), 12 * d.get("na_zycie_mies", 0.0)
    ksiegowosc, wspolnicy = d.get("ksiegowosc_mies", 1200.0), d.get("wspolnicy", "jeden")
    _wymagaj(min(przychod, koszty, na_zycie, ksiegowosc) >= 0 and wspolnicy in ("jeden", "kilku"), "kwoty od zera, wspólnicy: jeden albo kilku")
    c, z, belka = p["spolka"], p["zus"], p["pit"]["belka"]
    maly = przychod <= c["limit_2_mln_eur"]
    w, majatek, po = {}, {}, {}
    for forma in ("skala", "liniowy", "ryczalt"):
        if forma == "ryczalt" and not maly:
            w |= {f"ryczalt_{k}": None for k in ("podatki", "majatek", "po_wyplacie", "zostaje", "brak")}
            continue
        x = dzialalnosc({"forma": forma, "przychod": przychod, "koszty": koszty, "zus": d.get("zus", "duzy"), "stawka_ryczaltu": d.get("stawka_ryczaltu", 0.12)}, p)
        danina = 0.0
        if forma != "ryczalt":
            podstawa = przychod - koszty - x["spoleczne"]
            if forma == "liniowy":
                podstawa -= min(x["zdrowotna"], z["limit_zdrowotnej_liniowy"])
            danina = c["danina"] * max(podstawa - c["danina_prog"], 0.0)
        netto = x["na_reke"] - danina
        majatek[forma] = po[forma] = netto
        w |= {f"{forma}_podatki": przychod - koszty - netto, f"{forma}_majatek": netto, f"{forma}_po_wyplacie": netto,
              f"{forma}_zostaje": max(netto - na_zycie, 0.0), f"{forma}_brak": max(na_zycie - netto, 0.0)}
    skladki = 0.0
    if wspolnicy == "jeden":
        stopy = z["emerytalna"] + z["rentowa"] + z["chorobowa"] + z["wypadkowa"] + z["fundusz_pracy"]
        skladki = 12 * (0.6 * z["prognoza_plac"] * stopy + z["zdrowotna"] * z["srednia_iv_kw"])
    zysk = przychod - koszty - 12 * ksiegowosc
    r, ulga = (c["estonski_maly"], c["odliczenie_maly"]) if maly else (c["estonski"], c["odliczenie"])
    for forma in ("cit", "estonski"):
        cit = max(zysk, 0.0) * (c["cit_maly"] if maly else c["cit"]) if forma == "cit" else 0.0
        pit = belka if forma == "cit" else belka - ulga * r
        mnoznik = 1.0 if forma == "cit" else 1 + r          # ile zysku schodzi na 1 zł dywidendy
        limit = max(zysk - cit, 0.0) / mnoznik
        dywidenda = min((na_zycie + skladki) / (1 - pit), limit)
        reszta = zysk - cit - dywidenda * mnoznik
        netto = dywidenda * (1 - pit) - skladki
        majatek[forma], po[forma] = netto + reszta, limit * (1 - pit) - skladki + min(zysk - cit, 0.0)
        w |= {f"{forma}_podatki": cit + dywidenda * (mnoznik - 1) + dywidenda * pit + skladki, f"{forma}_majatek": majatek[forma], f"{forma}_po_wyplacie": po[forma],
              f"{forma}_zostaje": reszta, f"{forma}_brak": max(na_zycie - netto, 0.0), f"{forma}_dywidenda": dywidenda}

    def pierwsza(x):
        naj = None
        for k, v in x.items():
            if naj is None or v > x[naj] + 1e-9:
                naj = k
        return naj
    return {**w, "skladki_wspolnika": skladki, "najlepsza_teraz": pierwsza(majatek), "najlepsza_po_wyplacie": pierwsza(po)}


# ---------------------------------------------------------------- czekanie na krach czy regularne kupowanie
def timing_vs_dca(d: dict, h: dict = HISTORIA_PLN) -> dict:
    """Ta sama kwota co roku w styczniu, sześć sposobów zakupu akcji z USA w złotych. Przed zakupem pieniądze zarabiają stopę NBP.

    `czekanie`: kupuje dopiero, gdy cena jest o `spadek` niżej od szczytu od początku okresu. Bez podatku i opłat. Drugi argument to historia, jak w `block_bootstrap_pln`.
    """
    akcje, stopa, inflacja = h["zwroty"]["akcje"], h["zwroty"]["gotowka"], h["inflacja"]
    lata, wplata, spadek = d["lata"], d["wplata_roczna"], d.get("spadek", 0.2)
    a = 12 * (d["rok_startu"] - int(h["od"][:4])) + 1 - int(h["od"][5:])
    _wymagaj(lata >= 1 and a >= 0 and a + 12 * lata <= len(akcje), "okres poza danymi")
    _wymagaj(wplata > 0 and 0 < spadek < 1, "wpłata większa od zera, spadek między 0 a 1")
    nazwy = ("od_razu", "co_miesiac", "najlepszy", "najgorszy", "czekanie", "gotowka")
    konto, etf = dict.fromkeys(nazwy, 0.0), dict.fromkeys(nazwy, 0.0)
    cena = szczyt = ceny = 1.0
    po_spadku = tani = drogi = 0
    for t in range(12 * lata):
        m = t % 12
        if m == 0:
            for k in nazwy:
                konto[k] += wplata
            x = najnizsza = najwyzsza = cena
            tani = drogi = 0
            for j in range(1, 12):
                x *= 1 + akcje[a + t + j - 1]
                if x < najnizsza:
                    najnizsza, tani = x, j
                if x > najwyzsza:
                    najwyzsza, drogi = x, j
        szczyt = max(szczyt, cena)
        okazja = cena <= (1 - spadek) * szczyt
        po_spadku += okazja
        czesc = {"od_razu": 1.0, "co_miesiac": 1 / (12 - m), "najlepszy": float(m == tani), "najgorszy": float(m == drogi), "czekanie": float(okazja), "gotowka": 0.0}
        for k in nazwy:
            kup = konto[k] * czesc[k]
            konto[k], etf[k] = (konto[k] - kup) * (1 + stopa[a + t]), (etf[k] + kup) * (1 + akcje[a + t])
        cena *= 1 + akcje[a + t]
        ceny *= 1 + inflacja[a + t]
    return {**{k: konto[k] + etf[k] for k in nazwy}, "wplacone": wplata * lata, "mnoznik_cen": ceny, "miesiecy_po_spadku": po_spadku}


FUNKCJE = {f.__name__: f for f in (oki_podatek, oki_po_latach, konta_po_latach, obligacja, ppk, umowa_o_prace, umowa_zlecenie, dzialalnosc,
                                   ulga_na_powrot, pit38, dywidenda, xirr, nadplata_kredytu, krach_w_zlotych, coast_fire,
                                   block_bootstrap_pln, korelacje_pln, kolejnosc_wyplat, prog_odwrocenia, stres_raty,
                                   majatek_percentyl, minuty_pracy, podwyzka, godzina_zycia, splata_dlugow, koszty_tfi,
                                   jdg_vs_spolka, timing_vs_dca)}
__all__ = [*FUNKCJE, "FUNKCJE", "HISTORIA_PLN", "PARAMS", "rata"]
