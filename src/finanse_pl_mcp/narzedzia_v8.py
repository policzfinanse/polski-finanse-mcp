"""Narzędzia v8.0: symulacje, PIT-38 z kursami NBP, rodzina, firma, OKI, obligacje, projekty ustaw, kredyt i wyniki badań.

Podatki, składki i kredyt liczy pakiet `reguly`. Odpowiedzi mają ten sam kształt co w v7.0 (`_odp7`). Moduł ładuje i rejestruje `narzedzia.py`.
"""
from __future__ import annotations

import bisect
import copy
import importlib.util
import math
from datetime import date
from functools import lru_cache
from pathlib import Path

from . import oki, reguly as R, symulacje as S
from . import narzedzia_v7 as V
from .narzedzia import _LICZBA, _calkowita, _data, _jest, _liczba, _stopa, _tak, _wybor, _z_portalem
from .narzedzia_v7 import AKTY, MIES, ROK, _bisekcja, _krok, _lista_obiektow, _n, _odp7, _pr, _slowa, _wczytaj, _zl

STAN_PRAWNY, _ELI = V.STAN_PRAWNY, V._ELI
AKTY.update({"fus": ("Ustawa o emeryturach i rentach z FUS (Dz.U. 2026 poz. 1533)", _ELI.format("DU/2026/1533")),
             "ordynacja": ("Ordynacja podatkowa (Dz.U. 2026 poz. 622)", _ELI.format("DU/2026/622"))})
KURSY, BADANIA, PROJEKTY = _wczytaj("kursy_nbp_2018_2026.json"), _wczytaj("badania_2026_12.json")["badania"], _wczytaj("projekty_ustaw_2027.json")["projekty"]
NBP = ("NBP, kursy średnie, tabela A", "https://api.nbp.pl/")
DANE_RYNKU = [("NBP, archiwum stóp i ceny złota", "https://static.nbp.pl/dane/stopy/stopy_procentowe_archiwum.xml"), ("GUS, miesięczne wskaźniki cen", "https://stat.gov.pl/"), ("Robert J. Shiller, S&P 500 z dywidendami", "https://shillerdata.com/")]
SYMULACJA = "SYMULACJA PROJEKTU - NIE OBOWIĄZUJĄCE PRAWO!"
_KWOTA = {"minimum": 0, "maksimum": 1e8}


# ================================================================ 72-75. symulacje
def _portfel(args: dict) -> tuple:
    w = [_liczba(args, k, d, minimum=0, maksimum=100) for k, d in (("akcje_proc", 60), ("obligacje_proc", 40), ("zloto_proc", 0), ("gotowka_proc", 0))]
    if abs(sum(w) - 100) > 0.01:
        raise ValueError(f"udziały akcji, obligacji, złota i gotówki mają dać razem 100%, a dają {_pr(sum(w))}")
    return tuple(x / 100 for x in w), _stopa(_liczba(args, "oplata_roczna", 0.2, minimum=0, maksimum=5))


def _start_i_wplata(args: dict) -> tuple:
    start = _liczba(args, "kapital_start", 0, **_KWOTA)
    mies, wyp = _liczba(args, "wplata_mies", 0, minimum=0, maksimum=1e6), _liczba(args, "wyplata_mies", 0, minimum=0, maksimum=1e6)
    if mies and wyp:
        raise ValueError("podaj `wplata_mies` albo `wyplata_mies`, nie oba")
    if start + mies <= 0:
        raise ValueError("podaj `kapital_start` albo `wplata_mies` większe od 0")
    return start, mies - wyp


UWAGI_RYNKU = ["Wszystkie kwoty są w cenach z dnia startu, a wpłaty i wypłaty rosną z inflacją. Przed podatkiem i prowizją.",
               "Akcje to S&P 500 z dywidendami w złotych, w tych latach jeden z najlepszych rynków na świecie. Obligacje to EDO, przed październikiem 2004 r. ich model.",
               "Historia nie jest prognozą. Przyszłe wyniki mogą być gorsze niż każdy z tych okresów."]


@_z_portalem
def symulacja_monte_carlo_portfela_pl(args: dict) -> dict:
    wagi, op = _portfel(args)
    start, mies = _start_i_wplata(args)
    lata, prob, ziarno = _calkowita(args, "lata", 20, 1, 50), _calkowita(args, "liczba_prob", 2000, 100, 10_000), _calkowita(args, "ziarno", ROK, 0, 10**9)
    m = S.monte_carlo(wagi, op, start, mies, lata, prob, ziarno)
    k, wpl = m["konce"], start + 12 * lata * max(mies, 0)
    q = {f"p{int(100 * p)}": S.kwantyl(k, p) for p in (0.05, 0.10, 0.25, 0.5, 0.75, 0.90, 0.95)}
    wynik = {"liczba_prob": prob, "lata": lata, "wplacone_razem": wpl, "wartosc_na_koniec": q, "prob_na_plusie_po_inflacji_proc": 100 * sum(x > wpl for x in k) / prob if mies >= 0 else None,
             "starczylo_do_konca_proc": 100 * m["starczylo"] / prob, "gdy_zabraklo_to_zwykle_w_roku": m["zabraklo_w_roku"][len(m["zabraklo_w_roku"]) // 2] if m["zabraklo_w_roku"] else None}
    kroki = [_krok("Jedna próba", f"{lata} losowych okresów po 12 miesięcy z lat 1995-2026, każdy z prawdziwym zyskiem i inflacją", f"{lata} lat"), _krok("Liczba prób", "zawsze to samo losowanie dla tego samego ziarna", str(prob)),
             _krok("Środkowy wynik", "połowa prób kończy się wyżej, połowa niżej", q["p50"]), _krok("Słaby wynik", "gorzej kończy się 1 na 10 prób", q["p10"])]
    return _odp7(wynik, q["p50"], kroki, [], ["Losowane są całe lata, więc krachy i inflacja zostają razem, tak jak zdarzyły się naprawdę."] + UWAGI_RYNKU, DANE_RYNKU)


@_z_portalem
def backtest_portfela_pln_1995_2026(args: dict) -> dict:
    wagi, op = _portfel(args)
    start, mies = _start_i_wplata(args)
    lata = _calkowita(args, "lata", 10, 1, 25)
    h = S.historia(wagi, op, start, mies, lata)
    k = sorted(x[1] for x in h)
    wpl = start + 12 * lata * max(mies, 0)
    najg, najl = min(h, key=lambda x: x[1]), max(h, key=lambda x: x[1])
    wynik = {"okresow": len(h), "pierwszy_start": h[0][0], "ostatni_start": h[-1][0], "wplacone_razem": wpl, "najgorszy": {"start": najg[0], "wartosc": najg[1]}, "srodkowy": S.kwantyl(k, 0.5),
             "najlepszy": {"start": najl[0], "wartosc": najl[1]}, "okresow_na_plusie_po_inflacji_proc": 100 * sum(x > wpl for x in k) / len(k) if mies >= 0 else None,
             "starczylo_do_konca_proc": 100 * sum(x[2] is None for x in h) / len(h), "osobnych_okresow": S.MIESIECY // (12 * lata)}
    kroki = [_krok("Okresy", f"start w każdym miesiącu od {h[0][0]} do {h[-1][0]}, każdy po {lata} lat", str(len(h))), _krok("Najgorszy", f"start {najg[0]}", najg[1]), _krok("Środkowy", "mediana", wynik["srodkowy"]), _krok("Najlepszy", f"start {najl[0]}", najl[1])]
    return _odp7(wynik, wynik["srodkowy"], kroki, [], [f"Okresy zachodzą na siebie. Całkiem osobnych jest tylko {wynik['osobnych_okresow']}, więc to mniej dowodów, niż wygląda."] + UWAGI_RYNKU, DANE_RYNKU)


@_z_portalem
def wrazliwosc_tornado_pl(args: dict) -> dict:
    baza = {"kapital_start": _liczba(args, "kapital_start", 0, **_KWOTA), "wplata_mies": _liczba(args, "wplata_mies", 1000, minimum=0, maksimum=1e6), "lata": _calkowita(args, "lata", 20, 1, 60),
            "stopa_zwrotu": _liczba(args, "stopa_zwrotu", 6, minimum=-20, maksimum=30), "inflacja": _liczba(args, "inflacja", 3, minimum=-5, maksimum=30), "oplata_roczna": _liczba(args, "oplata_roczna", 0.2, minimum=0, maksimum=5)}
    if baza["kapital_start"] + baza["wplata_mies"] <= 0:
        raise ValueError("podaj `kapital_start` albo `wplata_mies` większe od 0")
    zmiany = {"kapital_start": 0.2 * baza["kapital_start"], "wplata_mies": 0.2 * baza["wplata_mies"], "lata": _calkowita(args, "zmiana_lat", 5, 1, 20), "stopa_zwrotu": _liczba(args, "zmiana_stopy_pp", 2, minimum=0.1, maksimum=10),
              "inflacja": _liczba(args, "zmiana_inflacji_pp", 1, minimum=0.1, maksimum=10), "oplata_roczna": _liczba(args, "zmiana_oplaty_pp", 1, minimum=0.1, maksimum=5)}

    def licz(x: dict) -> float:
        n = R.odkladanie(x["wplata_mies"], x["lata"], x["stopa_zwrotu"], x["oplata_roczna"], x["kapital_start"])["na_koniec"]
        return n / (1 + x["inflacja"] / 100) ** x["lata"]
    srodek, wiersze = licz(baza), []
    for k, d in zmiany.items():
        if not d:
            continue
        nizej, wyzej = max(baza[k] - d, 1 if k == "lata" else 0 if k in ("kapital_start", "wplata_mies", "oplata_roczna") else -99), baza[k] + d
        a, b = licz({**baza, k: nizej}), licz({**baza, k: wyzej})
        wiersze.append({"co": k, "nizej": nizej, "wyzej": wyzej, "wynik_gdy_nizej": a, "wynik_gdy_wyzej": b, "rozpietosc": abs(b - a)})
    wiersze.sort(key=lambda w: -w["rozpietosc"])
    n = wiersze[0]
    kroki = [_krok("Wynik przy Twoich założeniach", "w cenach z dziś", srodek)] + [_krok(f"Zmieniam tylko: {w['co']}", f"{w['nizej']:g} albo {w['wyzej']:g}", w["rozpietosc"]) for w in wiersze[:3]]
    return _odp7({"wynik_bazowy": srodek, "najwazniejsze": n["co"], "zmiany": wiersze}, srodek, kroki, [], ["Każdy wiersz zmienia jedno założenie, reszta stoi. Kapitał i wpłata zmieniają się o 20%.", "Kwoty w cenach z dziś, przed podatkiem. Wpłata jest stała w złotych, nie rośnie z inflacją."], [("GUS, wskaźniki cen", "https://stat.gov.pl/")])


@_z_portalem
def cztery_czarne_labedzie_pl(args: dict) -> dict:
    wagi, _ = _portfel(args)
    kwota = _liczba(args, "kwota", 100_000, minimum=1, maksimum=1e8)
    t = [{"id": i, "nazwa": n, "od": od, "do": do, **(k := S.krach(wagi, od, do)), "najnizsza_wartosc_z_kwoty": kwota * (1 + k["spadek_proc"] / 100), "strata_zl": -kwota * k["spadek_proc"] / 100} for i, n, od, do in S.KRACHY]
    n = max(t, key=lambda x: x["strata_zl"])
    kroki = [_krok(x["nazwa"], f"{x['od']} do {x['do']}: {_pr(x['spadek_proc'], 1)}", -x["strata_zl"]) for x in t]
    return _odp7({"kwota": kwota, "krachy": t, "najgorszy": n["nazwa"], "najwieksza_strata_zl": n["strata_zl"]}, n["strata_zl"], kroki, [],
                 ["Spadek liczony jest od najwyższego punktu do najniższego w podanych miesiącach. `null` przy odrobieniu znaczy: do września 2026 jeszcze nie.", "Dane to średnie miesiąca, więc w pojedyncze dni było głębiej. Udziały nie są wyrównywane w trakcie krachu.",
                  "Osłabienie złotego w krachu z 2008 roku złagodziło stratę na dolarowych akcjach. Nie zawsze tak jest."], DANE_RYNKU)


# ================================================================ 76-78. giełda
def _kurs_d1(waluta: str, d: date) -> tuple:
    """(kurs, dzień tabeli): ostatni dzień roboczy PRZED dniem `d`."""
    if waluta == "PLN":
        return 1.0, None
    if waluta not in KURSY["kursy"]:
        raise ValueError(f"nie mam kursów waluty {waluta}; są PLN, {', '.join(KURSY['kursy'])}. Przy transakcji możesz podać własny `kurs`")
    daty = KURSY["daty"]
    i = bisect.bisect_left(daty, d.isoformat()) - 1
    if i < 0 or (d - date.fromisoformat(daty[-1])).days > 7:
        raise ValueError(f"nie mam kursu na dzień przed {d.isoformat()}; tabela obejmuje {daty[0]} do {daty[-1]}. Podaj własny `kurs`")
    return KURSY["kursy"][waluta][i], daty[i]


def _waluta(x: dict) -> str:
    return str(x.get("waluta") or "PLN").strip().upper()


def _tekst(x: dict, klucz: str) -> str:
    v = x.get(klucz)
    if not isinstance(v, (str, int)) or isinstance(v, bool) or not str(v).strip():
        raise ValueError(f"podaj `{klucz}`")
    return str(v).strip()[:60]


@_z_portalem
def kurs_nbp_d1_pl(args: dict) -> dict:
    w, d = _tekst(args, "waluta").upper(), _data(args, "data")
    kwota = _liczba(args, "kwota", 1, minimum=0, maksimum=1e9)
    kurs, dzien = _kurs_d1(w, d)
    zl = kwota * kurs
    return _odp7({"waluta": w, "data_transakcji": d.isoformat(), "kurs": kurs, "dzien_tabeli": dzien, "kwota_w_zlotych": round(zl, 2)}, zl,
                 [_krok("Dzień kursu", f"ostatni dzień roboczy przed {d.isoformat()}", dzien or "nie dotyczy"), _krok("Kurs średni NBP", w, f"{kurs:.4f} zł".replace(".", ",")), _krok("Kwota w złotych", f"{kwota:g} × kurs", zl)],
                 [("pit", "art. 11a")], [f"Kursy są w pliku serwera, od {KURSY['daty'][0]} do {KURSY['daty'][-1]}.", "Liczy się dzień poprzedzający przychód albo koszt, a nie dzień transakcji."], [NBP])


def _straty(args: dict, klucz: str) -> list:
    wynik = []
    for s in _lista_obiektow(args, klucz, maks=20):
        kw = _liczba(s, "kwota", minimum=0, maksimum=1e9)
        wynik.append({"rok": _calkowita(s, "rok", None, 2000, 2100), "kwota": kw, "odliczono": _liczba(s, "odliczono", 0, minimum=0, maksimum=kw), "jednorazowo": _tak(s, "jednorazowo", False)})
    return wynik


@_z_portalem
def pit38_pelny_nbp_d1_pl(args: dict) -> dict:
    rok = _calkowita(args, "rok", 2026, 2020, 2027)
    tr, uzyte = [], []
    for t in _lista_obiektow(args, "transakcje", maks=2000):
        d, w = _data(t, "data"), _waluta(t)
        typ = _wybor(t, "typ", ("kupno", "sprzedaz"))
        kurs, dzien = (_liczba(t, "kurs", minimum=1e-4, maksimum=1e4), None) if _jest(t, "kurs") else _kurs_d1(w, d)
        tr.append({"data": d.isoformat(), "typ": typ, "papier": _tekst(t, "papier"), "rachunek": str(t.get("rachunek") or "")[:60], "ilosc": _liczba(t, "ilosc", minimum=1e-8, maksimum=1e9), "cena": _liczba(t, "cena", minimum=0, maksimum=1e9),
                   "prowizja": _liczba(t, "prowizja", 0, minimum=0, maksimum=1e7), "kurs": kurs})
        if w != "PLN":
            uzyte.append({"data": d.isoformat(), "waluta": w, "kurs": kurs, "dzien_tabeli": dzien})
    straty = _straty(args, "straty")
    stawki = {k.upper(): v for k, v in R.REGULY["gielda"][str(rok)]["dywidendy_umowa_proc"].items()}
    dyw = []
    for x in _lista_obiektow(args, "dywidendy", maks=500):
        d, w = _data(x, "data"), _waluta(x)
        if d.year != rok:
            continue
        kurs, dzien = (_liczba(x, "kurs", minimum=1e-4, maksimum=1e4), None) if _jest(x, "kurs") else _kurs_d1(w, d)
        kraj = str(x.get("kraj") or "").strip().upper()
        pobrano = _liczba(x, "pobrano_proc", 0, minimum=0, maksimum=60)
        umowa = _liczba(x, "umowa_proc", minimum=0, maksimum=60) if _jest(x, "umowa_proc") else stawki.get(kraj)
        if umowa is None and pobrano:
            raise ValueError("przy dywidendzie z zagranicy podaj `kraj` USA albo `umowa_proc`, czyli stawkę z umowy podatkowej z krajem spółki")
        w_ = R.dywidenda(rok, _liczba(x, "kwota", minimum=0, maksimum=1e9), kurs, pobrano, umowa)
        dyw.append({"data": d.isoformat(), "kurs": kurs, "dzien_tabeli": dzien, **w_})
    if not tr and not dyw:
        raise ValueError(f"podaj `transakcje` albo `dywidendy` z {rok} roku")
    p = R.pit38(rok, tr, straty)
    brutto, odl = sum(x["brutto"] for x in dyw), sum(x["odliczenie"] for x in dyw)
    podatek_dyw = max(R.dywidenda(rok, brutto, 1, 0, 0)["doplata"] - oki_gr(odl), 0) if dyw else 0
    podatek_dyw = V.oki_zl(podatek_dyw)
    razem = p["podatek"] + podatek_dyw
    wynik = {"rok": rok, "sprzedaz": p, "dywidendy": {"brutto": brutto, "podatek_pobrany_za_granica": sum(x["pobrano"] for x in dyw), "do_odliczenia": odl, "doplata_w_polsce": podatek_dyw, "pozycje": dyw},
             "podatek_razem": razem, "strata_na_kolejne_lata": p["strata"], "uzyte_kursy": uzyte[:200], "termin": f"{rok + 1}-04-30"}
    kroki = [_krok("Przychód ze sprzedaży", "ilość × cena × kurs NBP z dnia roboczego przed transakcją", p["przychod"]), _krok("Koszty", "najstarsze sztuki z rachunku najpierw (FIFO), razem z prowizjami", p["koszty"]),
             _krok("Straty z lat ubiegłych", "do 50% straty w roku albo raz do 5 mln zł", p["odliczona_strata"]), _krok("Podatek od zysku", f"19% × {_zl(p['podstawa'])}", p["podatek"]), _krok("Dopłata od dywidend", "19% minus podatek pobrany za granicą, najwyżej ze stawką z umowy", podatek_dyw)]
    return _odp7(wynik, razem, kroki, [("pit", "art. 9 ust. 3 i 6, art. 11a, art. 30a ust. 1 i 9, art. 30b")],
                 ["Podaj dzień rozliczenia transakcji z potwierdzenia od maklera, zwykle 1-2 dni robocze po zleceniu.", "Dywidendy nie łączą się ze stratą ze sprzedaży. Straty z OKI, IKE i IKZE tu nie wchodzą.",
                  "Podatek ze wszystkich dywidend jest zaokrąglany raz, na końcu, dlatego suma pozycji może różnić się o złotówkę.", "Nie obejmuje kryptowalut."], [NBP])


def oki_gr(x: float) -> float:
    return round(x + 1e-9, 2)


def _podatek_ze_strata(rok: int, zysk: float, straty: list) -> dict:
    tr = [{"data": f"{rok}-01-04", "typ": "kupno", "papier": "X", "ilosc": 1, "cena": 1000}, {"data": f"{rok}-12-01", "typ": "sprzedaz", "papier": "X", "ilosc": 1, "cena": 1000 + zysk}]
    return R.pit38(rok, tr, straty)


@_z_portalem
def strata_gieldowa_5_lat_pl(args: dict) -> dict:
    strata, r0 = _liczba(args, "strata", minimum=1, maksimum=1e8), _calkowita(args, "rok_straty", 2026, 2020, 2026)
    z = args.get("zyski_w_kolejnych_latach")
    if not isinstance(z, list) or not 1 <= len(z) <= 5:
        raise ValueError("`zyski_w_kolejnych_latach`: lista od 1 do 5 kwot, od pierwszego roku po stracie")
    zyski = [_liczba({"zyski_w_kolejnych_latach": x}, "zyski_w_kolejnych_latach", **_KWOTA) for x in z]

    def plan(raz: int | None) -> dict:
        zuzyte, podatek, lata = 0.0, 0, []
        for n, zysk in enumerate(zyski, 1):
            rok = r0 + n
            w = _podatek_ze_strata(min(rok, 2027), zysk, [{"rok": min(rok, 2027) - n, "kwota": strata, "odliczono": zuzyte, "jednorazowo": n == raz}])
            zuzyte += w["odliczona_strata"]
            podatek += w["podatek"]
            lata.append({"rok": rok, "zysk": zysk, "odliczasz": w["odliczona_strata"], "podatek": w["podatek"]})
        return {"jednorazowo_w_roku": None if raz is None else r0 + raz, "podatek_razem": podatek, "przepada_albo_zostaje": strata - zuzyte, "lata": lata}
    plany = [plan(k) for k in (None, *range(1, len(zyski) + 1))]
    bez = sum(_podatek_ze_strata(2027, x, [])["podatek"] for x in zyski)
    n = min(plany, key=lambda p: p["podatek_razem"])
    oszcz = bez - n["podatek_razem"]
    kroki = [_krok("Podatek bez odliczania straty", "19% zysków", bez), _krok("Najniższy podatek", "raz całość" if n["jednorazowo_w_roku"] else "co roku do 50% straty", str(n["jednorazowo_w_roku"] or "50% rocznie")), _krok("Podatek po odliczeniu", "suma z podanych lat", n["podatek_razem"]), _krok("Zostaje w kieszeni", "różnica", oszcz)]
    return _odp7({"strata": strata, "podatek_bez_odliczenia": bez, "najlepszy_plan": n, "tylko_po_50_proc": plany[0], "mniej_podatku": oszcz}, oszcz, kroki, [("pit", "art. 9 ust. 3 i 6 oraz art. 30b")],
                 ["Stratę odliczasz przez 5 kolejnych lat: w roku do połowy albo raz do 5 mln zł, a resztę po staremu.", "Odliczasz ją od dochodu z tego samego źródła, czyli z PIT-38. Zyski na kolejne lata to Twoje założenie."])


# ================================================================ 79-80. rodzina
@_z_portalem
def plan_darowizn_grupa_zero(args: dict) -> dict:
    pozycje = []
    for x in _lista_obiektow(args, "darowizny", wymagane=True, maks=60):
        pozycje.append({"osoba": _tekst(x, "osoba"), "od_kogo": _wybor(x, "od_kogo", tuple(V.OSOBY_SD)), "kwota": _liczba(x, "kwota", minimum=1, maksimum=1e9), "data": _data(x, "data"),
                        "forma": _wybor(x, "forma", ("przelew", "gotowka", "rzecz", "notariusz", "spadek"), "przelew"), "zgloszenie_w_terminie": _tak(x, "zgloszenie_w_terminie", True)})
    pozycje.sort(key=lambda x: x["data"])
    for a in pozycje:
        if any(b["osoba"].lower() == a["osoba"].lower() and b["od_kogo"] != a["od_kogo"] for b in pozycje):
            raise ValueError(f"{a['osoba']}: ta sama osoba ma dwa różne pokrewieństwa")
    wynik, podatek, blad = [], 0, 0
    for i, x in enumerate(pozycje):
        wcz = sum(y["kwota"] for y in pozycje[:i] if y["osoba"].lower() == x["osoba"].lower() and y["data"].year >= x["data"].year - 5)
        w = V.darowizna_spadek_sdz2({"kwota": x["kwota"], "od_kogo": x["od_kogo"], "wczesniej_od_tej_osoby": wcz, "forma": x["forma"], "zgloszenie_w_terminie": x["zgloszenie_w_terminie"], "data": x["data"].isoformat()})["wynik"]
        podatek += w["podatek"]
        blad += w["podatek_gdy_popelnisz_blad"]
        wynik.append({"osoba": x["osoba"], "data": x["data"].isoformat(), "kwota": x["kwota"], "razem_z_5_lat": w["z_ostatnich_5_lat_razem"], "kwota_wolna": w["kwota_wolna"], "co_zlozyc": w["co_zlozyc"], "termin": w["termin"], "podatek": w["podatek"], "podatek_po_spoznieniu": w["podatek_gdy_popelnisz_blad"]})
    terminy = sorted((x["termin"], x["osoba"], x["co_zlozyc"]) for x in wynik if x["termin"])
    suma = sum(x["kwota"] for x in pozycje)
    kroki = [_krok("Darowizny razem", f"{len(pozycje)} pozycji", suma), _krok("Limity", "osobno dla każdej osoby, z roku darowizny i 5 poprzednich lat", f"{len({x['osoba'].lower() for x in pozycje})} os."), _krok("Podatek przy zgłoszeniu na czas", "suma z listy", podatek), _krok("Podatek po spóźnieniu", "te same darowizny bez zwolnienia", blad)]
    return _odp7({"darowizny": wynik, "razem": suma, "podatek_razem": podatek, "podatek_gdy_nie_zglosisz": blad, "terminy": [{"do": a, "osoba": b, "co": c} for a, b, c in terminy]}, blad - podatek, kroki,
                 [("spadki", "art. 4a, art. 9 i art. 15"), ("spadki_skala", "")],
                 ["`wynik_zl`: ile oszczędzasz dzięki zgłoszeniu na czas.", "Pieniądze od najbliższej rodziny muszą przejść przez konto albo przekaz pocztowy. Gotówka do ręki ponad kwotę wolną nie daje zwolnienia.",
                  "Grupa zero: małżonek, dzieci, wnuki, rodzice, dziadkowie, rodzeństwo, pasierb, ojczym i macocha. Teściowie, zięć i synowa do niej nie należą.", "Darowizna od rodziców ze wspólnego majątku to zwykle dwie osoby: wpisz je osobno po połowie."])


@_z_portalem
def renta_wdowia_2027(args: dict) -> dict:
    wl = _liczba(args, "wlasna_emerytura", minimum=0, maksimum=1e5)
    if _jest(args, "renta_rodzinna") == _jest(args, "emerytura_zmarlej_osoby"):
        raise ValueError("podaj `renta_rodzinna` albo `emerytura_zmarlej_osoby`")
    rodz = _liczba(args, "renta_rodzinna", minimum=0, maksimum=1e5) if _jest(args, "renta_rodzinna") else R.renta_rodzinna(_liczba(args, "emerytura_zmarlej_osoby", minimum=0, maksimum=1e5))["brutto"]
    naj = _liczba(args, "najnizsza_emerytura", R.REGULY["codzienne"][str(ROK)]["najnizsza_emerytura"], minimum=500, maksimum=20_000)
    plec = _wybor(args, "plec", ("kobieta", "mezczyzna"), "kobieta")
    wiek, wdow = _calkowita(args, "wiek", 65, 18, 110), _calkowita(args, "wiek_gdy_zmarl_malzonek", 60, 18, 110)
    w = R.renta_wdowia(wl, rodz, naj)
    braki = [t for zle, t in ((wiek < (60 if plec == "kobieta" else 65), "wiek emerytalny: 60 lat kobieta, 65 lat mężczyzna"), (wdow < (55 if plec == "kobieta" else 60), "śmierć małżonka najwcześniej 5 lat przed Twoim wiekiem emerytalnym"),
                              (wdow > wiek, "wiek w chwili śmierci małżonka nie może być wyższy niż obecny"), (_tak(args, "nowe_malzenstwo", False), "brak nowego małżeństwa"), (not _tak(args, "wspolnosc_do_smierci", True), "wspólność małżeńska do dnia śmierci"),
                              (wl <= 0 or rodz <= 0, "prawo do obu świadczeń")) if zle]
    lepiej = "cała Twoja emerytura i 25% renty rodzinnej" if w["cala_wlasna"] >= w["cala_rodzinna"] else "cała renta rodzinna i 25% Twojej emerytury"
    jedno, razem = max(wl, rodz), w["najwiecej"] if not braki else max(wl, rodz)
    netto = [V.emerytura_netto(x) for x in (jedno, razem)]
    wynik = {"warunki_spelnione": not braki, "czego_brakuje": braki, "renta_rodzinna_brutto": rodz, "limit_miesiecznie": w["limit"], "wariant_cala_wlasna": w["cala_wlasna"], "wariant_cala_rodzinna": w["cala_rodzinna"], "wybierz": None if braki else lepiej,
             "brutto_mies": razem, "wiecej_niz_jedno_swiadczenie": razem - jedno, "na_reke_mies_w_przyblizeniu": netto[1], "wiecej_na_reke_mies": netto[1] - netto[0], "wiecej_brutto_rok": 12 * (razem - jedno)}
    kroki = [_krok("Renta rodzinna", "85% emerytury zmarłej osoby", rodz), _krok("Twoja emerytura w całości", f"{_zl(wl)} + 25% × {_zl(rodz)}", wl + 0.25 * rodz), _krok("Renta rodzinna w całości", f"{_zl(rodz)} + 25% × {_zl(wl)}", rodz + 0.25 * wl), _krok("Najwyżej razem", f"3 × {_zl(naj)}", w["limit"]), _krok("Więcej co miesiąc brutto", "ponad jedno wyższe świadczenie", razem - jedno)]
    return _odp7(wynik, razem - jedno, kroki, [("fus", "art. 73 ust. 1 i art. 95a")],
                 ["Od 1 stycznia 2027 r. to 25% drugiego świadczenia, wcześniej 15%.", "Limit liczy się od najniższej emerytury 1978,49 zł, która obowiązuje do końca lutego 2027. Po marcowej waloryzacji podaj nową w `najnizsza_emerytura`.", "Wniosek składasz w ZUS. Kwota na rękę jest przybliżona: bez innych dochodów i ulg."])


# ================================================================ 81-83. firma
_ZUS = ("duzy", "preferencyjny", "start")


@_z_portalem
def subkonto_jdg_2027(args: dict) -> dict:
    v = args.get("przychody_miesieczne")
    if not isinstance(v, list) or not 1 <= len(v) <= 12:
        raise ValueError("`przychody_miesieczne`: lista od 1 do 12 kwot bez VAT, od stycznia")
    kw = [_liczba({"przychody_miesieczne": x}, "przychody_miesieczne", minimum=0, maksimum=1e7) for x in v]
    if sum(kw) <= 0:
        raise ValueError("`przychody_miesieczne`: co najmniej jedna kwota większa od 0")
    stawka, vat = _liczba(args, "stawka_ryczaltu_proc", 12, minimum=2, maksimum=17), _liczba(args, "vat_proc", 23, minimum=0, maksimum=23)
    zus = _wybor(args, "zus", _ZUS, "duzy")
    progi = R.REGULY["zus_zdrowotna"][str(ROK)]["ryczalt_progi"]
    od_poczatku = spol_rok = zdr_rok = pit_rok = 0.0
    tabela, przekroczenia = [], []
    prog_nr = 0
    for m, x in enumerate(kw, 1):
        z = R.zus_firma(ROK, zus, m)
        spol = z["razem"] - z["fundusz_pracy"]
        od_poczatku += x
        spol_rok += spol
        podst = max(od_poczatku - spol_rok, 0.0)
        zdr = R.zdrowotna_firma(ROK, "ryczalt", podst, m)["skladka"]
        nr = next(i for i, (do, _) in enumerate(progi) if do is None or podst <= do)
        if nr > prog_nr:
            przekroczenia.append({"miesiac": MIES[m - 1], "prog": progi[nr - 1][0]})
            prog_nr = nr
        zdr_rok += zdr
        pit = max(R.pit_ryczalt(ROK, od_poczatku, stawka, spol_rok, zdr_rok)["podatek"] - pit_rok, 0)
        pit_rok += pit
        odloz = x * vat / 100 + z["razem"] + zdr + pit
        tabela.append({"miesiac": MIES[m - 1], "przychod": x, "vat": x * vat / 100, "zus": z["razem"], "zdrowotna": zdr, "ryczalt": pit, "odloz_razem": odloz, "zostaje": x * (1 + vat / 100) - odloz, "od_poczatku_roku_po_skladkach": podst})
    pelna = 12 * R.zdrowotna_firma(ROK, "ryczalt", max(od_poczatku - spol_rok, 0.0))["skladka"] * len(kw) / 12
    doplata = max(pelna - zdr_rok, 0.0)
    razem = sum(t["odloz_razem"] for t in tabela) + doplata
    faktury = sum(kw) * (1 + vat / 100)
    prog = next((do for do, _ in progi if do and od_poczatku - spol_rok <= do), None)
    wynik = {"miesiace": tabela, "odloz_razem": razem, "odkladaj_proc_kwoty_z_faktury": 100 * razem / faktury, "przekroczenia_progow": przekroczenia, "zostalo_do_nastepnego_progu": None if prog is None else prog - (od_poczatku - spol_rok),
             "doplata_zdrowotnej_po_roku": doplata, "zostaje_dla_ciebie": faktury - razem}
    kroki = [_krok("Kwoty z faktur", f"{_zl(sum(kw))} + {_pr(vat)} VAT", faktury), _krok("VAT, nie Twoje pieniądze", "do urzędu", sum(t["vat"] for t in tabela)), _krok("ZUS i zdrowotna", "składki z podanych miesięcy i dopłata po roku", sum(t["zus"] + t["zdrowotna"] for t in tabela) + doplata),
             _krok("Ryczałt", f"{_pr(stawka)} przychodu po odliczeniach", pit_rok), _krok("Podatki i składki z tej wpłaty", "suma", razem)]
    return _odp7(wynik, razem, kroki, [("ryczalt", "art. 11 i 12"), ("zdrowotna", "art. 81 ust. 2e i 2f"), ("zus", "art. 18 ust. 8 i art. 22")],
                 ["Progi 60 000 i 300 000 zł liczą się od przychodu bez VAT po odjęciu zapłaconych składek społecznych.", "Po przekroczeniu progu wyższa składka zdrowotna dotyczy całego roku, więc różnicę za wcześniejsze miesiące dopłacasz w rozliczeniu rocznym.",
                  "VAT jest liczony od sprzedaży. VAT z Twoich zakupów zmniejszy tę kwotę. Średnia płaca do składki zdrowotnej to szacunek, GUS poda ją pod koniec stycznia."])


@_z_portalem
def jdg_formy_opodatkowania_2027(args: dict) -> dict:
    p, k = _liczba(args, "przychod_rok", minimum=1000, maksimum=8_754_000), _liczba(args, "koszty_rok", 0, minimum=0, maksimum=1e8)
    stawka, zus = _liczba(args, "stawka_ryczaltu_proc", 12, minimum=2, maksimum=17), _wybor(args, "zus", _ZUS, "duzy")
    f = [{"forma": n, **R.firma_rok(ROK, n, p, k, zus, stawka)} for n in ("skala", "liniowy", "ryczalt")]
    f.sort(key=lambda x: -x["netto"])
    naj = lambda koszty: max(("skala", "liniowy", "ryczalt"), key=lambda n: R.firma_rok(ROK, n, p, koszty, zus, stawka)["netto"])
    prog = None
    if naj(0) == "ryczalt" and naj(0.95 * p) != "ryczalt":
        a, b = 0.0, 0.95 * p
        for _ in range(40):
            s = (a + b) / 2
            a, b = (s, b) if naj(s) == "ryczalt" else (a, s)
        prog = b
    kroki = [_krok(f"Na rękę: {x['forma']}", f"{_zl(p)} − {_zl(k)} kosztów − {_zl(x['spoleczne'] + x['fundusz_pracy'])} ZUS − {_zl(x['zdrowotna'])} zdrowotnej − {_zl(x['pit'])} podatku", x["netto"]) for x in f]
    return _odp7({"najlepsza": f[0]["forma"], "przewaga_nad_druga_rok": f[0]["netto"] - f[1]["netto"], "formy": f, "koszty_od_ktorych_ryczalt_przestaje_wygrywac": prog}, f[0]["netto"] - f[1]["netto"], kroki,
                 [("pit", "art. 27 i 30c"), ("ryczalt", "art. 11 i 12"), ("zdrowotna", "art. 79a i 81"), ("zus", "art. 18 ust. 8 i art. 22")],
                 ["Na ryczałcie nie odliczasz kosztów, tu są odjęte od tego, co zostaje w kieszeni.", "Nie obejmuje wspólnego rozliczenia z małżonkiem, ulgi na dzieci i IP Box. Dwie pierwsze działają przy skali i mogą zmienić wynik.", "Stawka ryczałtu zależy od rodzaju usług, a niektórych zajęć nie można tak rozliczać. Zmianę formy zgłaszasz do 20. dnia miesiąca po pierwszym przychodzie w roku."])


@_z_portalem
def zus_jdg_etapy_2027(args: dict) -> dict:
    chor = _tak(args, "chorobowa", True)
    dochod = _liczba(args, "sredni_dochod_mies", 5000, minimum=0, maksimum=1e6)
    plus = _calkowita(args, "miesiecy_malego_zus_plus", 36, 0, 36)
    ile = _calkowita(args, "miesiecy", 66, 1, 120)
    dla_szefa = _tak(args, "praca_dla_bylego_pracodawcy", False)
    s = {w: R.zus_firma(ROK, w, 6, chor, dochod)["razem"] for w in ("start", "preferencyjny", "maly_plus", "duzy")}
    etapy, zostalo, od = [], ile, 1
    for nazwa, m in (() if dla_szefa else (("start", 6), ("preferencyjny", 24), ("maly_plus", plus))) + (("duzy", 10**6),):
        n = min(m, zostalo)
        if n > 0:
            etapy.append({"etap": nazwa, "od_miesiaca": od, "do_miesiaca": od + n - 1, "skladka_mies": s[nazwa], "razem": n * s[nazwa]})
            od, zostalo = od + n, zostalo - n
    razem, pelny = sum(e["razem"] for e in etapy), ile * s["duzy"]
    kroki = [_krok(f"Etap: {e['etap']}", f"{e['do_miesiaca'] - e['od_miesiaca'] + 1} mies. × {_zl(e['skladka_mies'])}", e["razem"]) for e in etapy] + [_krok("Duży ZUS od pierwszego dnia", f"{ile} × {_zl(s['duzy'])}", pelny)]
    return _odp7({"etapy": etapy, "razem": razem, "duzy_zus_od_poczatku": pelny, "mniej_dzieki_ulgom": pelny - razem, "skladki_mies_2027": s}, pelny - razem, kroki,
                 [("przedsiebiorcy", "art. 18"), ("zus", "art. 18a, 18c i 22")],
                 ["Składki według kwot na 2027 rok przez cały okres. Bez składki zdrowotnej, bo ta zależy od dochodu i formy podatku.", "Ulgi na start i preferencyjnego ZUS nie dostaniesz, gdy robisz to samo dla obecnego albo niedawnego pracodawcy.",
                  "Mały ZUS plus wymaga przychodu do 120 000 zł w poprzednim roku i przysługuje przez 36 z każdych 60 miesięcy.", "Niższe składki to niższa emerytura i zasiłki."])


# ================================================================ 84-85. OKI
@_z_portalem
def straznik_oki_25k_100k(args: dict) -> dict:
    d = _data(args, "data") if _jest(args, "data") else date(2027, 7, 1)
    if d.year < 2027 or d.year > 2060:
        raise ValueError("`data`: OKI działa od 1 stycznia 2027")
    osz, inw = _liczba(args, "oszczednosci_teraz", 0, **_KWOTA), _liczba(args, "inwestycje_teraz", 0, **_KWOTA)
    s_osz, s_inw = _liczba(args, "oszczednosci_srednio_dotad", osz, **_KWOTA), _liczba(args, "inwestycje_srednio_dotad", inw, **_KWOTA)
    dni = (date(d.year + 1, 1, 1) - date(d.year, 1, 1)).days
    minelo = (d - date(d.year, 1, 1)).days
    zostalo = dni - minelo
    o = R.REGULY["oki"][str(ROK)]
    so = R.oki_srednia([[minelo, s_osz], [zostalo, osz]], dni)["srednia"]
    si = R.oki_srednia([[minelo, s_inw], [zostalo, inw]], dni)["srednia"]
    stopa = _liczba(args, "stopa_nbp_31_10", 3.75, minimum=0, maksimum=30)
    p = R.oki_podatek(d.year, so, si, 0, stopa)
    zw_osz = min(so, o["limit_oszczednosci"])
    wolne = [max(o["limit_oszczednosci"] - so, 0.0), max(o["limit_laczny"] - zw_osz - si, 0.0)]
    wolne[0] = min(wolne[0], max(o["limit_laczny"] - zw_osz - min(si, o["limit_laczny"] - zw_osz), 0.0))
    dolozysz = [x * dni / zostalo for x in wolne]
    status = "bez podatku" if p["podatek"] == 0 else "będzie podatek"
    blisko = p["podatek"] == 0 and (so > 0.9 * o["limit_oszczednosci"] or zw_osz + si > 0.9 * o["limit_laczny"])
    wynik = {"status": "blisko limitu" if blisko else status, "dzien_roku": minelo + 1, "srednia_oszczednosci_na_koniec_roku": so, "srednia_inwestycje_na_koniec_roku": si, "zwolnione": p["zwolnione"], "ponad_limit": p["podstawa"], "stawka_proc": p["stawka_proc"], "podatek_za_rok": p["podatek"],
             "dzis_dolozysz_bez_podatku_do_oszczednosci": dolozysz[0], "dzis_dolozysz_bez_podatku_do_inwestycji": dolozysz[1]}
    kroki = [_krok("Średnia z oszczędności", f"({minelo} dni × {_zl(s_osz)} + {zostalo} dni × {_zl(osz)}) ÷ {dni}", so), _krok("Średnia z inwestycji", f"({minelo} dni × {_zl(s_inw)} + {zostalo} dni × {_zl(inw)}) ÷ {dni}", si),
             _krok("Zwolnione", "oszczędności do 25 000 zł, razem do 100 000 zł", p["zwolnione"]), _krok("Podatek", f"{_pr(p['stawka_proc'])} × {_zl(p['podstawa'])}", p["podatek"])]
    return _odp7(wynik, p["podatek"], kroki, [("oki", "art. 23, 26 i 43")],
                 ["Limit dotyczy średniej ze wszystkich dni roku, a nie stanu z jednego dnia. Dlatego pod koniec roku możesz dołożyć więcej.", "Prognoza zakłada, że od dziś wartość się nie zmieni. Obie kwoty dołożenia liczone są osobno, nie dodawaj ich do siebie.",
                  "Zwolnienie inwestycji obejmuje tylko aktywa z listy w ustawie, głównie polskie. Zagraniczny ETF płaci od pierwszej złotówki.", "Stawka za 2027 rok to 0,85%. Od 2028 zależy od stopy NBP z 31 października poprzedniego roku."])


@_z_portalem
def oki_czy_belka_prog(args: dict) -> dict:
    kw, lata = _liczba(args, "kwota", 150_000, minimum=1, maksimum=1e8), _calkowita(args, "lata", 10, 1, 40)
    zwolnione = _tak(args, "aktywa_ze_zwolnieniem", True)
    stopa = _liczba(args, "stopa_nbp", 3.75, minimum=0, maksimum=30)
    zwolnienie = R.REGULY["oki"][str(ROK)]["limit_laczny"] if zwolnione else 0
    st = [R.oki_stawka(ROK + n, stopa)["stawka_proc"] / 100 for n in range(lata)]

    def konta(r: float) -> tuple:
        v = kw
        for t in st:
            sr = v * oki.wsp_sredniej(r)
            v = v * (1 + r) - t * max(sr - zwolnienie, 0)
        z = kw * (1 + r) ** lata
        return v, z - oki.BELKA * max(z - kw, 0)
    roznica = lambda r: konta(r)[0] - konta(r)[1]
    r = _stopa(_liczba(args, "stopa_zwrotu", 6, minimum=-20, maksimum=30))
    a, b = konta(r)
    prog = 0.0 if roznica(1e-6) >= 0 else None if roznica(0.3) < 0 else 100 * _bisekcja(roznica, 1e-6, 0.3, 60)
    wynik = {"na_oki": a, "na_zwyklym_koncie": b, "lepsze": "OKI" if a > b else "zwykłe konto", "roznica": a - b, "prog_zysku_rocznie_proc": prog, "stawka_2027_proc": 100 * st[0], "stawka_od_2028_proc": 100 * st[-1] if lata > 1 else None}
    kroki = [_krok("OKI", f"{_pr(100 * st[0])} rocznie od średniej ponad zwolnienie, także w roku straty", a), _krok("Zwykłe konto", "19% od zysku przy sprzedaży", b), _krok("Różnica", "OKI minus zwykłe konto", a - b), _krok("Od jakiego zysku wygrywa OKI", f"przez {lata} lat", "zawsze" if prog == 0 else "nie wygrywa do 30% rocznie" if prog is None else _pr(prog) + " rocznie")]
    return _odp7(wynik, abs(a - b), kroki, [("oki", "art. 23, 26 i 43"), ("pit", "art. 30b")], ["Jedna wpłata na start, stały zysk co roku. Podatek OKI płacony jest z samego OKI.", "Stawka OKI od 2028 roku liczona jest z podanej stopy NBP i może być inna.", "Dla funduszu, który nie ma zwolnienia (np. zagraniczny ETF), ustaw `aktywa_ze_zwolnieniem` na false."])


# ================================================================ 86-87. obligacje
_INDEKS = ("COI", "EDO", "ROS", "ROD")


@_z_portalem
def rolowanie_obligacji_mf_prog(args: dict) -> dict:
    kod = _wybor(args, "kod", _INDEKS, "EDO")
    s = R.REGULY["obligacje"][str(ROK)]["serie"][kod]
    okres = {"COI": 4, "EDO": 10, "ROS": 6, "ROD": 12}[kod]
    szt, lat = _calkowita(args, "sztuk", 100, 1, 1_000_000), _calkowita(args, "pelne_lata", 1, 0, okres - 1)
    infl, m0 = _liczba(args, "inflacja", 3, minimum=0, maksimum=40), _liczba(args, "marza_twojej_serii", s["marza_pp"], minimum=0, maksimum=10)
    dotad = args.get("oprocentowanie_dotad")
    if dotad in (None, []):
        dotad = [_liczba(args, "pierwszy_rok_twojej_serii", s["pierwsza_proc"], minimum=0, maksimum=30)] + [infl + m0] * (lat - 1)
    if not isinstance(dotad, list) or lat and len(dotad) < lat:
        raise ValueError("`oprocentowanie_dotad`: lista oprocentowania z każdego pełnego roku")
    dotad = [_liczba({"oprocentowanie_dotad": x}, "oprocentowanie_dotad", minimum=0, maksimum=40) for x in dotad[:lat]]
    p1, m1 = _liczba(args, "nowa_pierwszy_rok", s["pierwsza_proc"], minimum=0, maksimum=30), _liczba(args, "nowa_marza", s["marza_pp"], minimum=0, maksimum=10)
    oplata, belka, reszta = _liczba(args, "oplata", s["oplata"], minimum=0, maksimum=10), 0.0 if _tak(args, "ike", False) else 0.19, okres - lat
    kapital = s["wyplata"] == "wykup"

    def przyszle(stopy: list, v: float) -> float:
        """wartość brutto jednej obligacji po latach; w COI odsetki po podatku odkładane bez dalszego zysku"""
        if kapital:
            for r in stopy:
                v *= 1 + r / 100
            return v
        return v + sum(r * (1 - belka) for r in stopy)
    nom = przyszle(dotad, 100.0) if kapital else 100.0
    trzymaj = przyszle([infl + m0] * reszta if lat else [_liczba(args, "pierwszy_rok_twojej_serii", s["pierwsza_proc"], minimum=0, maksimum=30)] + [infl + m0] * (reszta - 1), nom)
    trzymaj -= belka * max(trzymaj - 100, 0) if kapital else 0
    op = min(oplata, nom - 100) if kapital else (oplata if lat else 0.0)
    teraz = nom - op - (belka * max(nom - op - 100, 0) if kapital else 0)

    def zamien(marza: float) -> float:
        w = przyszle([p1] + [infl + marza] * (reszta - 1), 100.0)
        n_op = 0.0 if reszta == okres else min(oplata, max(w - 100, 0))
        w -= n_op
        if kapital:
            w -= belka * max(w - 100, 0)
        return teraz * w / 100
    zysk = zamien(m1) - trzymaj
    prog = None if reszta < 2 else 0.0 if zamien(0) >= trzymaj else _bisekcja(lambda m: zamien(m) - trzymaj, 0, 30, 60) if zamien(30) >= trzymaj else None
    wynik = {"kod": kod, "zostalo_lat": reszta, "dzis_na_reke_za_sztuke": teraz, "oplata_za_sztuke": op, "trzymasz_do_konca_razem": szt * trzymaj, "zamieniasz_teraz_razem": szt * zamien(m1), "lepiej": "zamień" if zysk > 0 else "trzymaj", "roznica_razem": szt * zysk,
             "marza_nowej_serii_od_ktorej_warto": prog, "marza_w_ofercie": m1}
    kroki = [_krok("Trzymasz do wykupu", f"{reszta} lat przy {_pr(infl)} inflacji + {_pr(m0)} marży", szt * trzymaj), _krok("Zrywasz dziś", f"opłata {_zl(op)} za sztukę i podatek od zysku", szt * teraz), _krok("Kupujesz nową serię", f"{_pr(p1)} w pierwszym roku, potem {_pr(infl)} + {_pr(m1)}", szt * zamien(m1)),
             _krok("Różnica", "zamiana minus trzymanie", szt * zysk)]
    return _odp7(wynik, abs(szt * zysk), kroki, [("pit", "art. 30a ust. 1 pkt 2")],
                 [f"Opłata za wcześniejszy wykup {kod} w obecnej ofercie to {_zl(s['oplata'])} za sztukę. Starsze serie mogą mieć inną, sprawdź w liście emisyjnym.", "Porównanie kończy się w dniu wykupu starej serii. Nową zrywasz wtedy przed czasem, więc płacisz jej opłatę.",
                  "Inflacja w kolejnych latach to Twoje założenie. Bez niższej ceny przy zamianie, bo dostajesz ją tylko w dniu wykupu starej serii."], [("Ministerstwo Finansów, oferta obligacji", V.OFERTA_MF)])


@_z_portalem
def stopa_ror_dor_dzien_nbp(args: dict) -> dict:
    kod, rok = _wybor(args, "kod", ("ROR", "DOR"), "ROR"), _calkowita(args, "rok", ROK, 2022, 2060)
    stopa, szt = _liczba(args, "stopa_nbp", 3.75, minimum=0, maksimum=30), _calkowita(args, "sztuk", 100, 1, 1_000_000)
    marza = _liczba(args, "marza", R.REGULY["obligacje"][str(ROK)]["serie"][kod]["marza_pp"], minimum=0, maksimum=10)
    dni = [{"okres_od": f"{rok}-{m:02d}", "stopa_z_dnia": R.dzien_stopy_nbp(rok, m)["dzien"]} for m in range(1, 13)]
    proc = R.oprocentowanie_obligacji(kod, 2, stopa, None, marza)["proc"]
    w = R.obligacje_na_reke(kod, szt, [proc], 1, False)
    return _odp7({"kod": kod, "dni": dni, "oprocentowanie_proc": proc, "odsetki_mies_na_reke": w["kupony"], "podatek_mies": oki_gr(szt * oki_gr(proc / 12) - w["kupony"])}, w["kupony"],
                 [_krok("Dzień stopy", "10. dzień roboczy przed pierwszym dniem miesiąca", dni[0]["stopa_z_dnia"]), _krok("Oprocentowanie", f"{_pr(stopa)} + {_pr(marza)}", _pr(proc)), _krok("Odsetki na rękę za miesiąc", f"{szt} szt. po 19% podatku", w["kupony"])],
                 [("pit", "art. 30a ust. 1 pkt 2")], ["Zmiana stóp po tym dniu wejdzie do odsetek dopiero miesiąc później.", "Pierwszy miesiąc ma stałe oprocentowanie z oferty. Dni wolne według obecnej ustawy, razem z Wigilią."], [("Ministerstwo Finansów, oferta obligacji", V.OFERTA_MF)])


# ================================================================ 88-90. prawo
def _nadpisane(reguly: dict, zmiany: dict) -> dict:
    r = copy.deepcopy(reguly)
    for sciezka, z in zmiany.items():
        m, rok, k = sciezka.split(".")
        r[m][rok][k] = copy.deepcopy(z["bedzie"])
    return r


@lru_cache(maxsize=32)
def _silnik(id_: str, klucz: tuple):
    """Druga, osobna kopia kodu z regułami projektu. Obowiązujące reguły zostają nietknięte."""
    spec = importlib.util.spec_from_file_location("finanse_pl_mcp_projekt", Path(R.__file__).with_name("funkcje.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.REGULY = _nadpisane(R.REGULY, next((p["nadpisz"] for p in PROJEKTY if p["id"] == id_), {}) | {k: {"bedzie": v} for k, v in klucz})
    return m


PARAMETRY_USTAWY = {"kwota_wolna": ("pit", "kwota_zmniejszajaca"), "prog_podatkowy": ("pit", "prog"), "stawka_pierwsza": ("pit", "stawka_1_proc"), "stawka_druga": ("pit", "stawka_2_proc"), "limit_30_krotnosci": ("zus_zdrowotna", "limit_30"),
                    "zdrowotna_proc": ("zus_zdrowotna", "zdrowotna_proc")}


@_z_portalem
def symulator_ustawy_pl(args: dict) -> dict:
    ids = tuple(p["id"] for p in PROJEKTY)
    id_ = _wybor(args, "projekt", ids + ("wlasny",), "kwota_wolna_60k")
    zmiany = {}
    if id_ == "wlasny":
        for n, (mod, pole) in PARAMETRY_USTAWY.items():
            if _jest(args, n):
                x = _liczba(args, n, minimum=0, maksimum=1e7 if n in ("kwota_wolna", "prog_podatkowy", "limit_30_krotnosci") else 75)
                zmiany[f"{mod}.{ROK}.{pole}"] = x
        if _jest(args, "kwota_wolna"):
            k = f"pit.{ROK}.kwota_zmniejszajaca"
            zmiany[k] = zmiany[k] * zmiany.get(f"pit.{ROK}.stawka_1_proc", R.REGULY["pit"][str(ROK)]["stawka_1_proc"]) / 100
        if not zmiany:
            raise ValueError(f"przy własnym projekcie podaj co najmniej jedno z: {', '.join(PARAMETRY_USTAWY)}")
    pr = next((p for p in PROJEKTY if p["id"] == id_), {"nazwa": "Własny wariant", "zalozenia": ["Zmienione tylko podane liczby, reszta przepisów bez zmian."], "dotyczy": [], "dodatkowe": {}, "nadpisz": {}})
    P = _silnik(id_, tuple(sorted(zmiany.items())))
    brutto = _liczba(args, "brutto_mies", 8000, minimum=0, maksimum=1e6)
    zysk, fp = _liczba(args, "zysk_z_gieldy", 0, **_KWOTA), _liczba(args, "przychod_firmy_mies", 0, minimum=0, maksimum=7e5)
    forma, kf, st = _wybor(args, "forma_firmy", ("skala", "liniowy", "ryczalt"), "ryczalt"), _liczba(args, "koszty_firmy_mies", 0, minimum=0, maksimum=7e5), _liczba(args, "stawka_ryczaltu_proc", 12, minimum=2, maksimum=17)
    osz, inw = _liczba(args, "oki_oszczednosci", 0, **_KWOTA), _liczba(args, "oki_inwestycje", 0, **_KWOTA)
    d, wiersze = pr["dotyczy"], []
    minimalna = lambda F: F.REGULY["pit"][str(ROK)]["placa_minimalna"][0][1]
    wolny_zysk = pr["dodatkowe"].get("zysk_bez_podatku", 0)

    def dodaj(co, klucz, dzis, po):
        po = po() if not d or klucz in d else dzis
        wiersze.append({"co": co, "dzis_na_reke_rok": dzis, "po_zmianie_rok": po, "roznica_rok": oki_gr(po - dzis), "roznica_mies": oki_gr((po - dzis) / 12)})
    if brutto:
        if brutto < minimalna(R):
            raise ValueError(f"`brutto_mies`: etat od {minimalna(R):g} zł (płaca minimalna) albo 0")
        dodaj("etat", "etat", R.etat_rok(ROK, brutto)["netto"], lambda: P.etat_rok(ROK, max(brutto, minimalna(P)))["netto"])
    if fp:
        dodaj(f"firma: {forma}", forma, R.firma_rok(ROK, forma, 12 * fp, 12 * kf, "duzy", st)["netto"], lambda: P.firma_rok(ROK, forma, 12 * fp, 12 * kf, "duzy", st)["netto"])
    if zysk:
        tr = lambda z: [{"data": "2027-01-04", "typ": "kupno", "papier": "ETF", "ilosc": 1, "cena": 1000}, {"data": "2027-12-01", "typ": "sprzedaz", "papier": "ETF", "ilosc": 1, "cena": 1000 + z}]
        dodaj("zysk z giełdy", "zysk", zysk - R.pit38(ROK, tr(zysk))["podatek"], lambda: zysk - P.pit38(ROK, tr(max(zysk - wolny_zysk, 0)))["podatek"])
    if osz + inw:
        dodaj("podatek od OKI", "oki", -float(R.oki_podatek(ROK, osz, inw)["podatek"]), lambda: -float(P.oki_podatek(ROK, osz, inw)["podatek"]))
    if not wiersze:
        raise ValueError("podaj `brutto_mies`, `przychod_firmy_mies`, `zysk_z_gieldy` albo kwoty na OKI")
    razem = sum(w["roznica_rok"] for w in wiersze)
    kroki = [_krok(w["co"], f"{_zl(w['po_zmianie_rok'])} po zmianie, {_zl(w['dzis_na_reke_rok'])} dziś", w["roznica_rok"]) for w in wiersze]
    return _odp7({"status": SYMULACJA, "projekt": id_, "nazwa": pr["nazwa"], "porownanie": wiersze, "zyskujesz_rocznie": razem, "zyskujesz_mies": razem / 12, "zalozenia_projektu": pr["zalozenia"], "gotowe_projekty": {p["id"]: p["nazwa"] for p in PROJEKTY}}, razem, kroki,
                 [("pit", "art. 27 i 30b"), ("zus", "art. 19"), ("zdrowotna", "art. 79")], [SYMULACJA, "To warianty do dyskusji, a nie druki sejmowe. Każda reguła, której projekt nie zmienia, jest taka jak na 2027 rok.", "Nie liczy skutków dla budżetu państwa, cen ani zatrudnienia. Etat bez PPK i ulg, firma z dużym ZUS."])


LATA_REGUL = ("2020", "2021", "2022_H1", "2022", "2023", "2024", "2025", "2026", "2027")


@_z_portalem
def podatki_2020_2027_pl(args: dict) -> dict:
    rodz = _wybor(args, "rodzaj", ("etat", "firma"), "etat")
    kw = _liczba(args, "kwota_mies", 8000, minimum=100, maksimum=7e5)
    prof = {"rodzaj": "etat", "brutto_mies": kw} if rodz == "etat" else {"rodzaj": "firma", "forma": _wybor(args, "forma", ("skala", "liniowy", "ryczalt"), "ryczalt"), "przychod_mies": kw, "koszty_mies": _liczba(args, "koszty_mies", 0, minimum=0, maksimum=7e5),
                                                                       "zus": _wybor(args, "zus", _ZUS, "duzy"), "stawka_proc": _liczba(args, "stawka_ryczaltu_proc", 12, minimum=2, maksimum=17)}
    lata = R.porownaj_lata(prof)["lata"]
    if rodz == "etat":
        for x in lata:
            x["szczegoly"] = R.etat_rok(x["rok"], kw)
    a, b = lata[0], lata[-1]
    r26 = next(x for x in lata if x["rok"] == 2026)
    n = max(lata, key=lambda x: x["na_reke"])
    kroki = [_krok(f"Na rękę w {x['rok']} roku", f"składki {_zl(x['skladki'])}, zdrowotna {_zl(x['zdrowotna'])}, PIT {_zl(x['pit'])}", x["na_reke"]) for x in (a, r26, b)] + [_krok("Różnica 2027 i 2020", "ta sama umowa, bez inflacji", b["na_reke"] - a["na_reke"])]
    return _odp7({"rodzaj": rodz, "kwota_mies": kw, "lata": lata, "najwiecej_na_reke_w_roku": n["rok"], "roznica_2027_i_2020_rok": b["na_reke"] - a["na_reke"], "roznica_2026_i_2020_po_inflacji_rok": r26["realnie"] - a["realnie"]}, b["na_reke"] - a["na_reke"], kroki,
                 [("pit", "art. 27, 30c"), ("zus", "art. 16, 18, 19 i 22"), ("zdrowotna", "art. 79 i 81")], ["Ta sama kwota umowy w każdym roku. Pole `realnie` to ceny z 2026 roku według GUS.", "2022 rok liczony jest według zasad, na których rozliczono cały rok.", "Bez PPK i ulg."], [("GUS, wskaźniki cen", "https://stat.gov.pl/")])


@_z_portalem
def stala_prawna_pl(args: dict) -> dict:
    rok = _wybor(args, "rok", LATA_REGUL, "2027") if not isinstance(args.get("rok"), int) or isinstance(args.get("rok"), bool) else str(_calkowita(args, "rok", ROK, 2020, 2027))
    f = str(args.get("szukaj") or "").strip().lower()[:80]
    st = R.stale_roku(rok)
    slowa = [w for w in f.replace("_", " ").split() if w]
    traf = [x for x in st if all(w in f"{x['modul']} {x['nazwa']} {x['podstawa_prawna']}".lower().replace("_", " ") for w in slowa)]
    if not traf:
        raise ValueError(f"nie mam takiej stałej za {rok}. Dostępne nazwy: {', '.join(sorted({x['nazwa'] for x in st}))}")
    licz = next((x["wartosc"] for x in traf if isinstance(x["wartosc"], (int, float)) and not isinstance(x["wartosc"], bool)), 0)
    adresy = sorted({(x["podstawa_prawna"], x["zrodlo_url"]) for x in traf if x["zrodlo_url"]})[:8] or [("Ustawa o PIT", AKTY["pit"][1])]
    d = _odp7({"rok": rok, "znaleziono": len(traf), "stale": traf[:60]}, licz, [_krok(x["nazwa"].replace("_", " "), x["podstawa_prawna"], str(x["wartosc"])) for x in traf[:5]], [], ["`wynik_zl` to pierwsza znaleziona liczba. Nazwy z końcówką `proc` to procenty, a nie złote.", "Lista miesięcy: [od miesiąca, kwota]."], adresy)
    return {**d, "podstawa_prawna": sorted({x["podstawa_prawna"] for x in traf})[:12]}


# ================================================================ 91-93. kredyt
def _kredyt(args: dict) -> tuple:
    return _liczba(args, "kwota", minimum=100, maksimum=1e8), _liczba(args, "oprocentowanie", minimum=0, maksimum=40), _calkowita(args, "miesiecy", 300, 1, 480)


@_z_portalem
def harmonogram_kredytu_pl(args: dict) -> dict:
    kw, proc, m = _kredyt(args)
    raty, tryb = _wybor(args, "raty", ("rowne", "malejace"), "rowne"), _wybor(args, "po_nadplacie", ("okres", "rata"), "okres")
    nm, nr, po = _liczba(args, "nadplata_mies", 0, **_KWOTA), _liczba(args, "nadplata_jednorazowa", 0, **_KWOTA), _calkowita(args, "nadplata_po_miesiacu", 0, 0, 480)
    infl = _liczba(args, "inflacja", 3, minimum=0, maksimum=40)
    k = R.kredyt(kw, proc, m, raty, nm, nr, po, tryb)
    real = R.koszt_realny(kw, proc, m, infl, raty)
    ile = _calkowita(args, "saldo_po_ratach", min(60, m), 1, 480)
    if ile > m:
        raise ValueError("`saldo_po_ratach` nie może być większe niż liczba rat")
    s = R.saldo_kredytu(kw, proc, m, ile, raty)
    lata = [{"po_latach": n // 12, **R.saldo_kredytu(kw, proc, m, n, raty)} for n in range(12, m + 1, 12)]
    kroki = [_krok("Pierwsza rata", f"{_zl(kw)} na {m} miesięcy przy {_pr(proc)}", k["pierwsza_rata"]), _krok("Odsetki bez nadpłat", "suma ze wszystkich rat", k["odsetki_bez_nadplaty"]), _krok("Odsetki z nadpłatami", f"spłata w {k['miesiecy']} miesięcy", k["odsetki"]), _krok("Mniej odsetek", "różnica", k["oszczednosc"])]
    return _odp7({**k, "suma_rat": real["suma_rat"], "suma_rat_w_dzisiejszych_cenach": real["suma_realnie"], "koszt_po_inflacji": real["koszt_realny"], "saldo_po_ratach": {"rata_nr": ile, **s}, "co_rok_bez_nadplat": lata}, k["oszczednosc"] if nm or nr else k["odsetki_bez_nadplaty"], kroki,
                 [("hipoteczny", "art. 36 i 38")], ["Jedno oprocentowanie przez cały okres. Prowizji i ubezpieczeń nie liczę.", "`wynik_zl`: mniej odsetek dzięki nadpłatom, a bez nadpłat suma odsetek.", "Tabela lat i kwoty po inflacji dotyczą kredytu bez nadpłat."])


@_z_portalem
def wczesniejsza_splata_rekompensata_pl(args: dict) -> dict:
    kw, proc, m = _kredyt(args)
    n = _liczba(args, "nadplata", minimum=1, maksimum=1e8)
    od = _calkowita(args, "miesiecy_od_umowy", 12, 0, 480)
    n = min(n, kw)
    rek = R.rekompensata_banku(n, proc, od)["najwyzej"]
    k = R.kredyt(kw, proc, m, _wybor(args, "raty", ("rowne", "malejace"), "rowne"), 0, n, 0, "okres")
    netto = k["oszczednosc"] - rek
    czekaj = None if rek == 0 else 37 - od
    kroki = [_krok("Mniej odsetek", f"nadpłata {_zl(n)} skraca kredyt o {k['miesiecy_krocej']} miesięcy", k["oszczednosc"]), _krok("Najwyższa opłata banku", "do 3 lat od umowy, najwyżej 3% nadpłaty i roczne odsetki", rek), _krok("Zostaje", "różnica", netto)]
    return _odp7({"nadplata": n, "rekompensata_najwyzej": rek, "mniej_odsetek": k["oszczednosc"], "miesiecy_krocej": k["miesiecy_krocej"], "zysk_po_oplacie": netto, "za_ile_miesiecy_bez_oplaty": czekaj}, netto, kroki, [("hipoteczny", "art. 40")],
                 ["`kwota` to dzisiejszy dług, a `miesiecy` to raty, które zostały.", "Dotyczy kredytu ze zmienną stopą. Przy stałej stopie bank może wziąć opłatę przez cały okres stałej stopy, według umowy.", "Wiele banków nie bierze tej opłaty wcale. Sprawdź umowę."])


@_z_portalem
def rrso_raty_pl(args: dict) -> dict:
    kw, rata, n = _liczba(args, "kwota", minimum=10, maksimum=1e7), _liczba(args, "rata", minimum=0.01, maksimum=1e7), _calkowita(args, "liczba_rat", 10, 1, 360)
    prow = _liczba(args, "prowizja_na_start", 0, minimum=0, maksimum=1e7)
    if prow >= kw:
        raise ValueError("`prowizja_na_start` musi być niższa od kwoty")
    if rata * n < kw - prow:
        raise ValueError("suma rat jest niższa niż to, co dostajesz: sprawdź `rata` i `liczba_rat`")
    rr = R.rrso(kw - prow, rata, n)["rrso_proc"]
    if rr >= 9999:
        raise ValueError("RRSO wychodzi powyżej 9999%: sprawdź kwoty")
    maks = R.odsetki_maksymalne(_liczba(args, "stopa_nbp", 3.75, minimum=0, maksimum=30))["proc"]
    koszt = rata * n + prow - kw
    kroki = [_krok("Oddajesz", f"{n} × {_zl(rata)} + {_zl(prow)} na start", rata * n + prow), _krok("Koszt", f"minus {_zl(kw)}", koszt), _krok("RRSO", "roczny koszt z uwzględnieniem tego, kiedy płacisz raty", _pr(rr))]
    akty, uwagi = [("konsumencki", "art. 5 pkt 12 i art. 25")], []
    hipoteka = None
    if args.get("hipoteka_proc") is not None:
        hp, hl = _liczba(args, "hipoteka_proc", minimum=0, maksimum=30), _calkowita(args, "hipoteka_lata", 25, 1, 40)
        i, m = hp / 1200, 12 * hl
        mniej = oki_gr(rata * (m if i == 0 else -math.expm1(-m * math.log1p(i)) / i))
        hipoteka = {"mniejszy_kredyt_o": mniej, "oprocentowanie_proc": hp, "lata": hl}
        kroki.append(_krok("Tyle mniejszy kredyt hipoteczny", f"rata równa {_zl(rata)} przez {m} miesięcy przy {_pr(hp)}", mniej))
        akty.append(("hipoteczny", "art. 21"))
        uwagi.append("Kredyt hipoteczny: ustawa każe bankowi zbadać zdolność (art. 21), ale nie podaje wzoru. Założenie: bank traktuje ratę zakupów jak stałe miejsce w budżecie przez cały okres hipoteki. Kwota mówi, jaki kredyt ma taką samą ratę. Wewnętrzne zasady banku mogą dać inny wynik, a po spłacie rat to ograniczenie znika.")
    return _odp7({"rrso_proc": rr, "koszt_zl": koszt, "koszt_na_kazde_100_zl": 100 * koszt / kw, "oddajesz_razem": rata * n + prow, "najwyzsze_odsetki_w_umowie_proc": maks, **({"hipoteka": hipoteka} if hipoteka else {})}, koszt, kroki, akty,
                 [*uwagi, "Raty co miesiąc, pierwsza po miesiącu. Dolicz do raty ubezpieczenie, jeśli bez niego nie dostaniesz pożyczki.", "Najwyższe odsetki dotyczą samych odsetek w umowie. RRSO może być wyższe, bo zawiera też prowizję i opłaty."])


# ================================================================ 94-96. oszczędzanie
@_z_portalem
def cel_oszczedzania_pl(args: dict) -> dict:
    cel, lata = _liczba(args, "cel", minimum=1, maksimum=1e8), _calkowita(args, "lata", 10, 1, 60)
    start = _liczba(args, "masz_teraz", 0, **_KWOTA)
    r, infl, op = _liczba(args, "stopa_zwrotu", 5, minimum=-10, maksimum=30), _liczba(args, "inflacja", 3, minimum=0, maksimum=30), _liczba(args, "oplata_roczna", 0.2, minimum=0, maksimum=5)
    podatek = _wybor(args, "konto", ("zwykle", "ike"), "zwykle") == "zwykle"
    nominalnie = cel * (1 + infl / 100) ** lata

    def na_reke(w: float) -> float:
        x = R.odkladanie(w, lata, r, op, start)
        return x["na_koniec"] - (0.19 * max(x["na_koniec"] - x["wplacone"], 0) if podatek else 0)
    w = 0.0 if na_reke(0) >= nominalnie else _bisekcja(lambda x: na_reke(x) - nominalnie, 0, nominalnie, 80)
    x = R.odkladanie(w, lata, r, op, start)
    bez = R.odkladanie(w, lata, 0, 0, start)["na_koniec"]
    kroki = [_krok("Cel za kilka lat", f"{_zl(cel)} × (1 + {_pr(infl)})^{lata}", nominalnie), _krok("Wpłata co miesiąc", f"przy {_pr(r)} rocznie i {_pr(op)} opłaty", w), _krok("Twoje wpłaty razem", f"{_zl(start)} + {12 * lata} × wpłata", x["wplacone"]), _krok("Zysk przed podatkiem", "wartość na koniec minus wpłaty", x["na_koniec"] - x["wplacone"])]
    return _odp7({"wplata_mies": w, "cel_w_przyszlych_zlotych": nominalnie, "wplacisz_razem": x["wplacone"], "na_koniec_przed_podatkiem": x["na_koniec"], "podatek": x["na_koniec"] - na_reke(w), "bez_zysku_uzbierasz": bez}, w, kroki,
                 [("pit", "art. 30b")] if podatek else [("ike", "")], ["Cel podajesz w cenach z dziś, a wynik uwzględnia wzrost cen. Wpłata jest stała w złotych.", "Stopa zwrotu to założenie, a nie obietnica. Na IKE bez podatku po 60. urodzinach i przy spełnionych warunkach."])


@_z_portalem
def wyplata_przed_czasem_ike_ikze_ppk(args: dict) -> dict:
    w, strata = {}, 0.0
    kroki = []
    if _jest(args, "ike_wartosc"):
        v, wpl = _liczba(args, "ike_wartosc", minimum=1, maksimum=1e8), _liczba(args, "ike_wplaty", **_KWOTA)
        w["ike"] = {**R.zwrot_ike(ROK, v, wpl), "oddajesz_proc": 0.0}
        w["ike"]["oddajesz_proc"] = 100 * (1 - w["ike"]["na_reke"] / v)
        kroki.append(_krok("IKE", "19% od zysku", w["ike"]["na_reke"]))
        strata += v - w["ike"]["na_reke"]
    if _jest(args, "ikze_wartosc"):
        v = _liczba(args, "ikze_wartosc", minimum=1, maksimum=1e8)
        z, po = R.zwrot_ikze(ROK, v, _liczba(args, "dochod_do_pit_rok", 70_000, **_KWOTA)), R.wyplata_ikze(ROK, v)
        w["ikze"] = {**z, "po_65_urodzinach_na_reke": po["na_reke"], "oddajesz_proc": 100 * (1 - z["na_reke"] / v)}
        kroki.append(_krok("IKZE", "cała kwota dolicza się do dochodu w PIT", z["na_reke"]))
        strata += v - z["na_reke"]
    if _jest(args, "ppk_twoja_czesc"):
        a, f, pan = _liczba(args, "ppk_twoja_czesc", minimum=1, maksimum=1e8), _liczba(args, "ppk_czesc_firmy", 0, **_KWOTA), _liczba(args, "ppk_doplaty_panstwa", 0, **_KWOTA)
        z = R.ppk_zwrot(ROK, a, _liczba(args, "ppk_twoje_wplaty", a, **_KWOTA), f, _liczba(args, "ppk_wplaty_firmy", f, **_KWOTA), pan)
        w["ppk"] = {**z, "oddajesz_proc": 100 * (1 - z["na_reke"] / (a + f + pan))}
        kroki.append(_krok("PPK", "30% części firmy do ZUS, dopłaty do państwa, 19% od zysku", z["na_reke"]))
        strata += a + f + pan - z["na_reke"]
    if not w:
        raise ValueError("podaj `ike_wartosc`, `ikze_wartosc` albo `ppk_twoja_czesc`")
    kol = sorted(w, key=lambda k: w[k]["oddajesz_proc"])
    kroki.append(_krok("Razem oddajesz", "podatek, ZUS i zwrot dopłat", strata))
    return _odp7({"konta": w, "najtaniej_wyjac_z": kol[0], "kolejnosc": kol, "razem_oddajesz": strata}, strata, kroki, [("pit", "art. 20, 27 i 30a"), ("ppk", "art. 105")],
                 ["IKE oddaje najmniej, bo płacisz tylko od zysku. Można też wyjąć część, a reszta dalej pracuje.", "Zwrot z IKZE zawsze zamyka całe konto. W PIT za ten rok dopisujesz całą kwotę do dochodu.", "30% części firmy z PPK trafia na Twoje konto w ZUS, więc podnosi przyszłą emeryturę. Inne zasady mają ciężka choroba i wkład własny."])


@_z_portalem
def ulga_ikze_zwrot_pl(args: dict) -> dict:
    firma = _tak(args, "prowadzisz_firme", False)
    forma = _wybor(args, "forma", ("skala", "liniowy"), "skala")
    if forma == "liniowy" and not firma:
        raise ValueError("podatek liniowy jest tylko dla firmy: ustaw `prowadzisz_firme` na true")
    if _jest(args, "brutto_mies") == _jest(args, "dochod_rok"):
        raise ValueError("podaj `brutto_mies` z etatu albo `dochod_rok` do PIT")
    if _jest(args, "brutto_mies"):
        e = R.etat_rok(ROK, _liczba(args, "brutto_mies", minimum=100, maksimum=1e6))
        doch = max(e["brutto"] - e["emerytalna_rentowa"] - e["chorobowa"] - 3000, 0.0)
    else:
        doch = _liczba(args, "dochod_rok", minimum=0, maksimum=1e8)
    limit = R.limity_kont(ROK, firma)
    wpl = _liczba(args, "wplata", limit["ikze"], minimum=0, maksimum=1e6)
    u = R.ulga_ikze(ROK, doch, wpl, forma, firma)
    na_koncu = R.wyplata_ikze(ROK, u["odliczenie"])["podatek"]
    proc = 100 * u["mniej_podatku"] / u["odliczenie"] if u["odliczenie"] else 0.0
    kroki = [_krok("Limit wpłaty na 2027 rok", "firma" if firma else "bez firmy", limit["ikze"]), _krok("Odliczasz od dochodu", f"wpłata, najwyżej limit i dochód {_zl(doch)}", u["odliczenie"]), _krok("Mniej podatku", _pr(proc) + " odliczonej kwoty", u["mniej_podatku"]), _krok("Podatek przy wypłacie", "10% po 65. urodzinach, tu od samej wpłaty", na_koncu)]
    return _odp7({"limit_ikze": limit["ikze"], "limit_ike": limit["ike"], "limit_razem": limit["razem"], "dochod_do_pit": doch, "odliczenie": u["odliczenie"], "mniej_podatku": u["mniej_podatku"], "zwrot_proc": proc, "ponad_limit": max(wpl - limit["ikze"], 0.0), "podatek_przy_wyplacie_od_samej_wplaty": na_koncu}, u["mniej_podatku"], kroki,
                 [("ikze", ""), ("ike", ""), ("pit", "art. 26 i 27")], ["Ulgę wpisujesz w PIT/O. Wpłata ponad limit nie zostanie przyjęta albo wróci na konto.", "Ryczałtowiec też odlicza IKZE, od przychodu. Zysk z ulgi to wtedy w przybliżeniu wpłata razy stawka ryczałtu."])


# ================================================================ 97. badania
@_z_portalem
def wyniki_badan_polska(args: dict) -> dict:
    ids = tuple(b["id"] for b in BADANIA)
    if _jest(args, "badanie"):
        b = next(x for x in BADANIA if x["id"] == _wybor(args, "badanie", ids))
    else:
        py = str(args.get("pytanie") or "").strip()[:300]
        if not py:
            spis = [{"id": x["id"], "tytul": x["tytul"], "odpowiedz": x["odpowiedz"]} for x in BADANIA]
            return _odp7({"badan": len(spis), "spis": spis}, 0, [_krok("Badania", "podaj `badanie` albo `pytanie`", str(len(spis)))], [], ["Badania liczą prawdziwe polskie dane, ale historia nie jest prognozą."], DANE_RYNKU)
        s = _slowa(py)
        teksty = [(_slowa(x["tytul"] + " " + x["slowa"]), _slowa(x["odpowiedz"])) for x in BADANIA]
        rzadkie = lambda w: 1 / sum(w in t | o for t, o in teksty)          # słowo z jednego badania waży więcej niż to z dziesięciu
        oceny = sorted(((sum(rzadkie(w) * (2 if w in t else 1) for w in s & (t | o)), -i, x) for i, (x, (t, o)) in enumerate(zip(BADANIA, teksty))), key=lambda t: t[:2], reverse=True)
        if oceny[0][0] == 0:
            raise ValueError(f"nie mam badania na ten temat. Są: {', '.join(ids)}")
        b = oceny[0][2]
    i = BADANIA.index(b)
    liczba = next(iter(b["liczby"].values()))
    return _odp7({"id": b["id"], "tytul": b["tytul"], "odpowiedz": b["odpowiedz"], "wnioski": b["wnioski"], "liczby": b["liczby"], "okres_danych": b["okres"], "ograniczenia": b["ograniczenia"], "strona": b["strona"], "nastepne": BADANIA[(i + 1) % len(BADANIA)]["id"]}, liczba,
                 [_krok("Badanie", b["okres"], b["tytul"]), _krok("Wniosek", "z danych", b["odpowiedz"])], [], ["`wynik_zl` to pierwsza z `liczby`. Nazwa pola mówi, czy to złote, procent czy miesiące.", b["ograniczenia"], "Historia nie jest prognozą."], DANE_RYNKU)


# ================================================================ rejestr
_WAGI = {"akcje_proc": {**_LICZBA, "default": 60, "description": "S&P 500 w złotych, %"}, "obligacje_proc": {**_LICZBA, "default": 40, "description": "EDO, %"}, "zloto_proc": {**_LICZBA, "default": 0, "description": "%"}, "gotowka_proc": {**_LICZBA, "default": 0, "description": "Na stopę NBP, %"}}
_PRZEPLYW = {**_WAGI, "oplata_roczna": {**_LICZBA, "default": 0.2, "description": "%"}, "kapital_start": {**_LICZBA, "default": 0, "description": "zł"}, "wplata_mies": {**_LICZBA, "default": 0, "description": "zł, rośnie z inflacją"}, "wyplata_mies": {**_LICZBA, "default": 0, "description": "Zamiast wpłaty, zł"}}
_KR = {"kwota": {**_LICZBA, "description": "zł"}, "oprocentowanie": {**_LICZBA, "description": "% rocznie"}, "miesiecy": {"type": "integer", "default": 300}, "raty": {"type": "string", "enum": ["rowne", "malejace"], "default": "rowne"}}
_WAL = {"waluta": {"type": "string", "default": "PLN", "description": "PLN, USD, EUR, GBP, CHF"}, "kurs": {**_LICZBA, "description": "Własny kurs, gdy nie chcesz tabeli NBP"}}
_tab = lambda pola, wym: {"type": "array", "items": {"type": "object", "required": wym, "properties": pola}}

NARZEDZIA = [
    _n("symulacja_monte_carlo_portfela_pl", "Losowanie tysięcy przyszłości portfela w złotych", "Losuje całe lata z historii 1995-2026 (akcje USA w złotych, EDO, złoto, gotówka i inflacja) i pokazuje, ile możesz mieć po latach wpłat albo na ile starczy pieniędzy przy wypłatach. Kwoty w cenach z dziś.",
       {**_PRZEPLYW, "lata": {"type": "integer", "default": 20}, "liczba_prob": {"type": "integer", "default": 2000}, "ziarno": {"type": "integer", "default": ROK, "description": "To samo ziarno daje ten sam wynik"}}),
    _n("backtest_portfela_pln_1995_2026", "Portfel sprawdzony na każdym okresie od 1995 roku", "Liczy wpłaty albo wypłaty na wszystkich okresach podanej długości od marca 1995 do września 2026, w złotych i po inflacji. Pokazuje najgorszy, środkowy i najlepszy okres oraz datę startu.",
       {**_PRZEPLYW, "lata": {"type": "integer", "default": 10}}),
    _n("wrazliwosc_tornado_pl", "Które założenie najmocniej zmienia Twój wynik", "Zmienia po kolei jedno założenie planu oszczędzania (zwrot, lata, wpłatę, inflację, opłatę) i układa je od najważniejszego. Kwoty w cenach z dziś.",
       {"kapital_start": {**_LICZBA, "default": 0}, "wplata_mies": {**_LICZBA, "default": 1000}, "lata": {"type": "integer", "default": 20}, "stopa_zwrotu": {**_LICZBA, "default": 6}, "inflacja": {**_LICZBA, "default": 3}, "oplata_roczna": {**_LICZBA, "default": 0.2},
        "zmiana_lat": {"type": "integer", "default": 5}, "zmiana_stopy_pp": {**_LICZBA, "default": 2}, "zmiana_inflacji_pp": {**_LICZBA, "default": 1}, "zmiana_oplaty_pp": {**_LICZBA, "default": 1}}),
    _n("cztery_czarne_labedzie_pl", "Twój portfel w czterech krachach", "Pokazuje, ile straciłby podany portfel w złotych w latach 2000-2003, 2007-2009, 2020 i 2022, także po inflacji, i ile miesięcy zajęło odrobienie strat.", {**_WAGI, "kwota": {**_LICZBA, "default": 100000, "description": "zł"}}),
    _n("pit38_pelny_nbp_d1_pl", "Cały PIT-38: sprzedaż, waluty, dywidendy i straty", "Liczy podatek z całego roku: sprzedaż metodą FIFO z kursem NBP z dnia roboczego przed transakcją, dywidendy z podatkiem pobranym za granicą i straty z 5 poprzednich lat. Kursy USD, EUR, GBP i CHF od 2018 roku są w środku.",
       {"rok": {"type": "integer", "default": 2026}, "transakcje": _tab({"data": {"type": "string", "description": "RRRR-MM-DD, dzień rozliczenia"}, "typ": {"type": "string", "enum": ["kupno", "sprzedaz"]}, "papier": {"type": "string"}, "rachunek": {"type": "string"}, "ilosc": _LICZBA, "cena": _LICZBA, "prowizja": {**_LICZBA, "default": 0}, **_WAL}, ["data", "typ", "papier", "ilosc", "cena"]),
        "dywidendy": _tab({"data": {"type": "string"}, "kwota": {**_LICZBA, "description": "Brutto w walucie"}, "kraj": {"type": "string", "description": "Np. USA"}, "pobrano_proc": {**_LICZBA, "default": 0}, "umowa_proc": {**_LICZBA, "description": "Stawka z umowy podatkowej, dla krajów innych niż USA"}, **_WAL}, ["data", "kwota"]),
        "straty": _tab({"rok": {"type": "integer"}, "kwota": _LICZBA, "odliczono": {**_LICZBA, "default": 0}, "jednorazowo": {"type": "boolean", "default": False}}, ["rok", "kwota"])}),
    _n("kurs_nbp_d1_pl", "Kurs NBP do PIT: z którego dnia i ile", "Podaje średni kurs NBP z ostatniego dnia roboczego przed transakcją, czyli ten do PIT-38, i przelicza kwotę na złote. USD, EUR, GBP i CHF od 2018 roku.",
       {"waluta": {"type": "string", "enum": ["USD", "EUR", "GBP", "CHF"]}, "data": {"type": "string", "description": "Dzień transakcji, RRRR-MM-DD"}, "kwota": {**_LICZBA, "default": 1}}, ["waluta", "data"]),
    _n("strata_gieldowa_5_lat_pl", "Strata z giełdy: sposoby odliczenia i podatek", "Porównuje odliczanie straty po 50% rocznie z jednorazowym odliczeniem w każdym z 5 lat i wybiera sposób z najniższym podatkiem dla podanych przyszłych zysków.",
       {"strata": {**_LICZBA, "description": "zł"}, "rok_straty": {"type": "integer", "default": 2026}, "zyski_w_kolejnych_latach": {"type": "array", "items": _LICZBA, "description": "Od 1 do 5 kwot, zł"}}, ["strata", "zyski_w_kolejnych_latach"]),
    _n("plan_darowizn_grupa_zero", "Kilka darowizn: podatek, SD-Z2 i terminy dla każdej", "Dla listy darowizn od różnych osób pilnuje limitu z 5 lat osobno dla każdej, mówi, co i do kiedy zgłosić, i ile podatku grozi za spóźnienie albo gotówkę do ręki.",
       {"darowizny": _tab({"osoba": {"type": "string", "description": "Np. mama, tata. Bez nazwisk"}, "od_kogo": {"type": "string", "enum": list(V.OSOBY_SD)}, "kwota": _LICZBA, "data": {"type": "string", "description": "RRRR-MM-DD"}, "forma": {"type": "string", "enum": ["przelew", "gotowka", "rzecz", "notariusz", "spadek"], "default": "przelew"}, "zgloszenie_w_terminie": {"type": "boolean", "default": True}}, ["osoba", "od_kogo", "kwota", "data"])}, ["darowizny"]),
    _n("renta_wdowia_2027", "Renta wdowia: ile więcej co miesiąc od 2027 roku", "Sprawdza warunki i liczy dwa warianty: cała własna emerytura i 25% renty rodzinnej albo odwrotnie, z limitem trzech najniższych emerytur. Podaje wyższy wariant brutto i w przybliżeniu na rękę.",
       {"wlasna_emerytura": {**_LICZBA, "description": "Brutto miesięcznie, zł"}, "emerytura_zmarlej_osoby": {**_LICZBA, "description": "Brutto, zł. Renta rodzinna to 85% tej kwoty"}, "renta_rodzinna": {**_LICZBA, "description": "Jeśli znasz jej kwotę, zł"}, "plec": {"type": "string", "enum": ["kobieta", "mezczyzna"], "default": "kobieta"},
        "wiek": {"type": "integer", "default": 65}, "wiek_gdy_zmarl_malzonek": {"type": "integer", "default": 60}, "nowe_malzenstwo": {"type": "boolean", "default": False}, "wspolnosc_do_smierci": {"type": "boolean", "default": True}, "najnizsza_emerytura": {**_LICZBA, "default": 1978.49}}, ["wlasna_emerytura"]),
    _n("subkonto_jdg_2027", "Firma na ryczałcie: ile odkładać z każdej faktury", "Miesiąc po miesiącu liczy VAT, ZUS, zdrowotną i ryczałt, pilnuje progów 60 000 i 300 000 zł i podaje, jaką część każdej wpłaty przelać na osobne konto. Dolicza dopłatę zdrowotnej po roku.",
       {"przychody_miesieczne": {"type": "array", "items": _LICZBA, "description": "Od 1 do 12 kwot bez VAT, od stycznia, zł"}, "stawka_ryczaltu_proc": {**_LICZBA, "default": 12}, "vat_proc": {**_LICZBA, "default": 23, "description": "0, gdy nie jesteś na VAT"}, "zus": {"type": "string", "enum": list(_ZUS), "default": "duzy"}}, ["przychody_miesieczne"]),
    _n("jdg_formy_opodatkowania_2027", "Skala, liniowy czy ryczałt: co zostaje na rękę", "Dla rocznego przychodu i kosztów firmy liczy trzy formy podatku na 2027 rok ze składkami i zdrowotną, układa je od najwyższej kwoty na rękę i podaje, od jakich kosztów ryczałt przestaje się opłacać.",
       {"przychod_rok": {**_LICZBA, "description": "Bez VAT, zł"}, "koszty_rok": {**_LICZBA, "default": 0}, "stawka_ryczaltu_proc": {**_LICZBA, "default": 12}, "zus": {"type": "string", "enum": list(_ZUS), "default": "duzy"}}, ["przychod_rok"]),
    _n("zus_jdg_etapy_2027", "ZUS nowej firmy: od ulgi na start do pełnych składek", "Rozpisuje składki społeczne nowej firmy na etapy: ulga na start, preferencyjne, mały ZUS plus i duże, według kwot na 2027 rok. Podaje, ile mniej zapłacisz dzięki ulgom.",
       {"miesiecy": {"type": "integer", "default": 66}, "sredni_dochod_mies": {**_LICZBA, "default": 5000, "description": "Do małego ZUS plus, zł"}, "miesiecy_malego_zus_plus": {"type": "integer", "default": 36}, "chorobowa": {"type": "boolean", "default": True}, "praca_dla_bylego_pracodawcy": {"type": "boolean", "default": False}}),
    _n("straznik_oki_25k_100k", "OKI: czy zmieścisz się w limitach 25 i 100 tys. zł", "Z dzisiejszego stanu OKI i średniej od początku roku liczy średnią na koniec roku, podatek i kwotę, którą możesz dziś dołożyć, żeby nadal nie płacić.",
       {"oszczednosci_teraz": {**_LICZBA, "default": 0, "description": "Część oszczędnościowa, zł"}, "inwestycje_teraz": {**_LICZBA, "default": 0, "description": "Inwestycje ze zwolnieniem, zł"}, "oszczednosci_srednio_dotad": {**_LICZBA, "description": "Średnia od 1 stycznia, domyślnie jak dziś, zł"},
        "inwestycje_srednio_dotad": {**_LICZBA, "description": "Średnia od 1 stycznia, domyślnie jak dziś, zł"}, "data": {"type": "string", "description": "RRRR-MM-DD, domyślnie 2027-07-01"}, "stopa_nbp_31_10": {**_LICZBA, "default": 3.75, "description": "Dla lat od 2028, %"}}),
    _n("oki_czy_belka_prog", "OKI czy zwykłe konto: od jakiego zysku wygrywa OKI", "Porównuje podatek OKI od wartości z podatkiem 19% od zysku dla jednej wpłaty i podaje roczny zysk, od którego OKI daje więcej.",
       {"kwota": {**_LICZBA, "default": 150000, "description": "zł"}, "lata": {"type": "integer", "default": 10}, "stopa_zwrotu": {**_LICZBA, "default": 6}, "aktywa_ze_zwolnieniem": {"type": "boolean", "default": True, "description": "false np. dla zagranicznego ETF-u"}, "stopa_nbp": {**_LICZBA, "default": 3.75}}),
    _n("rolowanie_obligacji_mf_prog", "Obligacje: przy jakiej nowej marży zamiana daje więcej", "Dla COI, EDO, ROS i ROD porównuje trzymanie do wykupu z zerwaniem i kupnem nowej serii, z opłatą i podatkiem. Podaje marżę nowej serii, od której zamiana się opłaca.",
       {"kod": {"type": "string", "enum": list(_INDEKS), "default": "EDO"}, "sztuk": {"type": "integer", "default": 100}, "pelne_lata": {"type": "integer", "default": 1, "description": "Ile pełnych lat minęło od zakupu"}, "pierwszy_rok_twojej_serii": {**_LICZBA, "description": "%"}, "marza_twojej_serii": {**_LICZBA, "description": "Punkty procentowe"},
        "oprocentowanie_dotad": {"type": "array", "items": _LICZBA, "description": "% z każdego pełnego roku, jeśli znasz"}, "nowa_pierwszy_rok": {**_LICZBA, "description": "%, domyślnie bieżąca oferta MF"}, "nowa_marza": {**_LICZBA, "description": "Domyślnie oferta z grudnia 2026"}, "oplata": {**_LICZBA, "description": "zł za sztukę"}, "inflacja": {**_LICZBA, "default": 3}, "ike": {"type": "boolean", "default": False}}),
    _n("stopa_ror_dor_dzien_nbp", "ROR i DOR: z którego dnia bierze się stopa NBP", "Podaje dla każdego miesiąca roku dzień, z którego stopa NBP wchodzi do oprocentowania obligacji ROR i DOR, i liczy miesięczne odsetki na rękę.",
       {"kod": {"type": "string", "enum": ["ROR", "DOR"], "default": "ROR"}, "rok": {"type": "integer", "default": ROK}, "stopa_nbp": {**_LICZBA, "default": 3.75}, "marza": {**_LICZBA, "description": "Domyślnie z oferty"}, "sztuk": {"type": "integer", "default": 100}}),
    _n("symulator_ustawy_pl", "Co, jeśli uchwalą? Twoje pieniądze po zmianie prawa", "Liczy, ile zmieniłby projekt ustawy w Twojej pensji, firmie, zyskach z giełdy i OKI. Ma 11 gotowych wariantów (np. kwota wolna 60 000 zł, podatek Belki 15%) i własny. To symulacja, a nie obowiązujące prawo.",
       {"projekt": {"type": "string", "enum": [p["id"] for p in PROJEKTY] + ["wlasny"], "default": "kwota_wolna_60k"}, "brutto_mies": {**_LICZBA, "default": 8000, "description": "Etat brutto, 0 = brak, zł"}, "przychod_firmy_mies": {**_LICZBA, "default": 0}, "koszty_firmy_mies": {**_LICZBA, "default": 0}, "forma_firmy": {"type": "string", "enum": ["skala", "liniowy", "ryczalt"], "default": "ryczalt"}, "stawka_ryczaltu_proc": {**_LICZBA, "default": 12},
        "zysk_z_gieldy": {**_LICZBA, "default": 0}, "oki_oszczednosci": {**_LICZBA, "default": 0}, "oki_inwestycje": {**_LICZBA, "default": 0}, "kwota_wolna": {**_LICZBA, "description": "Własny wariant, zł"}, "prog_podatkowy": {**_LICZBA, "description": "Własny wariant, zł"}, "stawka_pierwsza": {**_LICZBA, "description": "Własny wariant, %"}, "stawka_druga": {**_LICZBA, "description": "Własny wariant, %"},
        "limit_30_krotnosci": {**_LICZBA, "description": "Własny wariant, zł rocznie"}, "zdrowotna_proc": {**_LICZBA, "description": "Własny wariant, %"}}),
    _n("podatki_2020_2027_pl", "Ta sama umowa w latach 2020-2027", "Liczy, ile zostawało na rękę z tej samej pensji albo firmy według przepisów z każdego roku od 2020 do 2027, także po inflacji. Rozdziela składki, zdrowotną i podatek.",
       {"rodzaj": {"type": "string", "enum": ["etat", "firma"], "default": "etat"}, "kwota_mies": {**_LICZBA, "default": 8000, "description": "Pensja brutto albo przychód bez VAT, zł"}, "forma": {"type": "string", "enum": ["skala", "liniowy", "ryczalt"], "default": "ryczalt"}, "koszty_mies": {**_LICZBA, "default": 0}, "zus": {"type": "string", "enum": list(_ZUS), "default": "duzy"}, "stawka_ryczaltu_proc": {**_LICZBA, "default": 12}}),
    _n("stala_prawna_pl", "Kwota, próg albo stawka z przepisem i datą", "Szuka stałej z polskich przepisów w danym roku (progi PIT, limity IKE i IKZE, stawki ZUS, OKI, obligacje) i zwraca wartość, artykuł, datę obowiązywania i link do źródła.",
       {"rok": {"type": "string", "enum": list(LATA_REGUL), "default": "2027"}, "szukaj": {"type": "string", "description": "Np. ikze, prog, limit 30, zdrowotna. Puste = wszystkie"}}),
    _n("harmonogram_kredytu_pl", "Kredyt: raty, odsetki, saldo i nadpłaty", "Liczy raty równe albo malejące, sumę odsetek, saldo co rok, efekt nadpłat miesięcznych i jednorazowych oraz koszt kredytu po inflacji.",
       {**_KR, "nadplata_mies": {**_LICZBA, "default": 0}, "nadplata_jednorazowa": {**_LICZBA, "default": 0}, "nadplata_po_miesiacu": {"type": "integer", "default": 0, "description": "0 = od razu"}, "po_nadplacie": {"type": "string", "enum": ["okres", "rata"], "default": "okres", "description": "Skracasz okres albo zmniejszasz ratę"}, "saldo_po_ratach": {"type": "integer", "description": "Po której racie podać saldo"}, "inflacja": {**_LICZBA, "default": 3}}, ["kwota", "oprocentowanie"]),
    _n("wczesniejsza_splata_rekompensata_pl", "Nadpłata w pierwszych 3 latach: ile może wziąć bank", "Liczy najwyższą opłatę za wcześniejszą spłatę kredytu hipotecznego ze zmienną stopą i porównuje ją z odsetkami, których nie zapłacisz.",
       {**_KR, "nadplata": {**_LICZBA, "description": "zł"}, "miesiecy_od_umowy": {"type": "integer", "default": 12}}, ["kwota", "oprocentowanie", "nadplata"]),
    _n("rrso_raty_pl", "Prawdziwy koszt rat: RRSO i złote", "Z kwoty, raty i liczby rat liczy RRSO, koszt w złotych i na każde 100 zł. Podaje też najwyższe odsetki, jakie wolno wpisać w umowie, i o ile taka rata (także 0%) zmniejsza kredyt hipoteczny.",
       {"kwota": {**_LICZBA, "description": "Cena albo pożyczka, zł"}, "rata": {**_LICZBA, "description": "zł miesięcznie"}, "liczba_rat": {"type": "integer", "default": 10}, "prowizja_na_start": {**_LICZBA, "default": 0}, "hipoteka_proc": {**_LICZBA, "description": "Opcjonalnie: przy jakim oprocentowaniu bank bada zdolność na hipotekę, %"}, "hipoteka_lata": {"type": "integer", "default": 25}, "stopa_nbp": {**_LICZBA, "default": 3.75}}, ["kwota", "rata"]),
    _n("cel_oszczedzania_pl", "Ile odkładać, żeby uzbierać na cel", "Liczy miesięczną wpłatę potrzebną do celu podanego w dzisiejszych cenach, z inflacją, opłatą i podatkiem 19% albo na IKE.",
       {"cel": {**_LICZBA, "description": "W cenach z dziś, zł"}, "lata": {"type": "integer", "default": 10}, "masz_teraz": {**_LICZBA, "default": 0}, "stopa_zwrotu": {**_LICZBA, "default": 5}, "inflacja": {**_LICZBA, "default": 3}, "oplata_roczna": {**_LICZBA, "default": 0.2}, "konto": {"type": "string", "enum": ["zwykle", "ike"], "default": "zwykle"}}, ["cel"]),
    _n("wyplata_przed_czasem_ike_ikze_ppk", "Potrzebujesz pieniędzy z IKE, IKZE albo PPK: ile dostaniesz", "Liczy kwotę na rękę po wypłacie przed czasem z IKE, IKZE i PPK, podatek, część dla ZUS i zwrot dopłat. Układa konta od najtańszego do ruszenia.",
       {"ike_wartosc": {**_LICZBA, "description": "zł"}, "ike_wplaty": {**_LICZBA, "description": "Ile z tego to Twoje wpłaty, zł"}, "ikze_wartosc": {**_LICZBA, "description": "zł"}, "dochod_do_pit_rok": {**_LICZBA, "default": 70000, "description": "Inny dochód w tym roku, zł"}, "ppk_twoja_czesc": {**_LICZBA, "description": "Dzisiejsza wartość Twojej części, zł"}, "ppk_twoje_wplaty": {**_LICZBA, "description": "zł"},
        "ppk_czesc_firmy": {**_LICZBA, "default": 0}, "ppk_wplaty_firmy": {**_LICZBA, "description": "zł"}, "ppk_doplaty_panstwa": {**_LICZBA, "default": 0}}),
    _n("ulga_ikze_zwrot_pl", "IKZE: ile podatku oddadzą w 2027 roku", "Liczy limit wpłaty na IKZE na 2027 r. i dokładne obniżenie podatku z Twojej pensji albo dochodu z firmy, także gdy wpłata przechodzi przez próg 120 000 zł.",
       {"brutto_mies": {**_LICZBA, "description": "Etat brutto, zł"}, "dochod_rok": {**_LICZBA, "description": "Zamiast pensji: dochód do PIT, zł"}, "wplata": {**_LICZBA, "description": "Domyślnie cały limit, zł"}, "prowadzisz_firme": {"type": "boolean", "default": False}, "forma": {"type": "string", "enum": ["skala", "liniowy"], "default": "skala"}}),
    _n("wyniki_badan_polska", "Wyniki badań na polskich danych", "Odpowiada wynikami 20 badań policzfinanse.pl: mieszkania i giełda, krach, inflacja, konta emerytalne, kredyty, emerytury, banki, B2B, złoto, reguła wypłat, wkład własny i waluty. Podaje liczby, okres danych i ograniczenia.",
       {"pytanie": {"type": "string", "description": "Np. czy złoto chroni przed inflacją"}, "badanie": {"type": "string", "enum": [b["id"] for b in BADANIA]}}),
]
FUNKCJE = {n["name"]: globals()[n["name"]] for n in NARZEDZIA}
SCIEZKI_PORTALU = {
    "symulacja_monte_carlo_portfela_pl": "backtester-pln", "backtest_portfela_pln_1995_2026": "backtester-pln", "wrazliwosc_tornado_pl": "koszt-czekania", "cztery_czarne_labedzie_pl": "backtester-pln?tryb=krachy", "pit38_pelny_nbp_d1_pl": "pit-38-etf-fifo-dywidendy", "kurs_nbp_d1_pl": "pit-38-etf-fifo-dywidendy",
    "strata_gieldowa_5_lat_pl": "pit-38-etf-fifo-dywidendy", "plan_darowizn_grupa_zero": "spadek-i-darowizna", "renta_wdowia_2027": "kalkulator-emerytura-zus-luka", "subkonto_jdg_2027": "kalkulator-uop-vs-jdg-2027", "jdg_formy_opodatkowania_2027": "kalkulator-uop-vs-jdg-2027", "zus_jdg_etapy_2027": "kalkulator-uop-vs-jdg-2027",
    "straznik_oki_25k_100k": "kalkulator-oki-2027", "oki_czy_belka_prog": "kalkulator-oki-2027", "rolowanie_obligacji_mf_prog": "zrywanie-obligacji-edo-tos-kiedy-sie-oplaca", "stopa_ror_dor_dzien_nbp": "obligacje-skarbowe", "symulator_ustawy_pl": "anatomia-pensji", "podatki_2020_2027_pl": "anatomia-pensji",
    "stala_prawna_pl": "benchmark-ai", "harmonogram_kredytu_pl": "nadplata-kredytu", "wczesniejsza_splata_rekompensata_pl": "nadplata-kredytu", "rrso_raty_pl": "ile-godzin-pracy", "cel_oszczedzania_pl": "koszt-czekania", "wyplata_przed_czasem_ike_ikze_ppk": "kalkulator-ppk", "ulga_ikze_zwrot_pl": "rentgen-2027",
    "wyniki_badan_polska": "badania/30-lat-inflacji-w-polsce"}
