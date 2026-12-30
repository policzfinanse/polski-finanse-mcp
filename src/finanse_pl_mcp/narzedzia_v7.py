"""Narzędzia v7.0: osobisty dyrektor finansowy (cfo_*), pensja, firma, rodzina, spadki i sprawdzone rady.

Podatki, składki, limity i kredyt liczy wspólny pakiet `reguly` (kopia polskie-reguly-finansowe). Każda odpowiedź ma dodatkowo `wynik_zl`,
`kroki` (działania po kolei), `podstawa_prawna`, `stan_prawny` i `zrodlo_pierwotne`. Moduł ładuje i rejestruje `narzedzia.py`.
"""
from __future__ import annotations

import json
import re
import unicodedata
from datetime import date
from itertools import permutations
from pathlib import Path

from . import mieszkania, najem, pit38, rejestry, reguly as R, wyplaty, zus_rocznik
from .narzedzia import (PORTAL, _LICZBA, _ZWOLNIENIE_OKI, _calkowita, _data, _jest, _liczba, _odp, _pelne_miesiace, _powiat, _stopa, _tak, _wybor,
                        _z_portalem, zerwij_czy_trzymaj_obligacje)

ROK = 2027
STAN_24 = "24.12.2026"
STAN_PRAWNY = "Przepisy i kwoty na 2027 rok, ogłoszone do 24.12.2026"
MAKS = 1e9
MIES = ("styczeń", "luty", "marzec", "kwiecień", "maj", "czerwiec", "lipiec", "sierpień", "wrzesień", "październik", "listopad", "grudzień")
MIES_D = ("stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca", "sierpnia", "września", "października", "listopada", "grudnia")
_ELI = "https://api.sejm.gov.pl/eli/acts/{}/text.pdf"
AKTY = {
    "pit": ("Ustawa o PIT (Dz.U. 2026 poz. 592)", _ELI.format("DU/2026/592")),
    "zus": ("Ustawa o systemie ubezpieczeń społecznych (Dz.U. 2026 poz. 1474)", _ELI.format("DU/2026/1474")),
    "limit30": ("Obwieszczenie o limicie składek w 2027 r. (M.P. 2026 poz. 1098)", _ELI.format("MP/2026/1098")),
    "zdrowotna": ("Ustawa o świadczeniach opieki zdrowotnej (Dz.U. 2025 poz. 1461)", _ELI.format("DU/2025/1461")),
    "ryczalt": ("Ustawa o zryczałtowanym podatku dochodowym (Dz.U. 2025 poz. 843)", _ELI.format("DU/2025/843")),
    "minimalna": ("Rozporządzenie o płacy minimalnej w 2027 r. (Dz.U. 2026 poz. 1213)", _ELI.format("DU/2026/1213")),
    "przedsiebiorcy": ("Prawo przedsiębiorców (Dz.U. 2026 poz. 1484)", _ELI.format("DU/2026/1484")),
    "spadki": ("Ustawa o podatku od spadków i darowizn (Dz.U. 2026 poz. 478)", _ELI.format("DU/2026/478")),
    "spadki_skala": ("Rozporządzenie o kwotach wolnych i skali (Dz.U. 2023 poz. 1226)", _ELI.format("DU/2023/1226")),
    "ike": ("Obwieszczenie o limicie IKE w 2027 r. (M.P. 2026 poz. 1081)", _ELI.format("MP/2026/1081")),
    "ikze": ("Obwieszczenie o limicie IKZE w 2027 r. (M.P. 2026 poz. 1062)", _ELI.format("MP/2026/1062")),
    "oki": ("Ustawa o osobistych kontach inwestycyjnych (Dz.U. 2026 poz. 1098)", _ELI.format("DU/2026/1098")),
    "ppk": ("Ustawa o pracowniczych planach kapitałowych (Dz.U. 2026 poz. 192)", _ELI.format("DU/2026/192")),
    "zasilki": ("Ustawa zasiłkowa (Dz.U. 2026 poz. 854)", _ELI.format("DU/2026/854")),
    "hipoteczny": ("Ustawa o kredycie hipotecznym (Dz.U. 2025 poz. 720)", _ELI.format("DU/2025/720")),
    "konsumencki": ("Ustawa o kredycie konsumenckim", "https://eli.gov.pl/api/acts/DU/2011/715/text/O/D20110715.pdf"),
    "trwanie": ("Tablica dalszego trwania życia GUS (M.P. 2026 poz. 319)", _ELI.format("MP/2026/319")),
    "wychowawcze": ("Ustawa o pomocy państwa w wychowywaniu dzieci (Dz.U. 2026 poz. 508)", _ELI.format("DU/2026/508")),
    "rodzic": ("Ustawa o programie Aktywny Rodzic (Dz.U. 2026 poz. 532)", _ELI.format("DU/2026/532")),
}
OFERTA_MF = "https://www.obligacjeskarbowe.pl/oferta/"
_DANE = Path(__file__).with_name("dane")
_wczytaj = lambda n: json.loads((_DANE / n).read_text(encoding="utf-8"))
SERIE, RADY, DZIECKO = _wczytaj("obligacje_serie_2026_12.json"), _wczytaj("rady_50_2026_12.json"), _wczytaj("koszt_dziecka_2026.json")


# ================================================================ pomocnicze
def _zl(x: float) -> str:
    """12345.6 -> „12 346 zł”, a małe kwoty z groszami"""
    if abs(x) < 100 and abs(x - round(x)) > 0.004:
        return f"{x:.2f} zł".replace(".", ",").replace("-", "−")
    return f"{round(x):,} zł".replace(",", " ").replace("-", "−")


def _pr(x: float, m: int = 2) -> str:
    return f"{x:.{m}f}".rstrip("0").rstrip(".").replace(".", ",") + "%" if m else f"{round(x)}%"


def _krok(opis: str, dzialanie: str, wynik) -> dict:
    return {"opis": opis, "dzialanie": dzialanie, "wynik": _zl(wynik) if isinstance(wynik, (int, float)) and not isinstance(wynik, bool) else wynik}


def _zaokr(x):
    if isinstance(x, float):
        return round(x, 4) + 0.0
    if isinstance(x, dict):
        return {k: _zaokr(w) for k, w in x.items()}
    return [_zaokr(w) for w in x] if isinstance(x, list) else x


def _odp7(wynik: dict, wynik_zl: float, kroki: list, przepisy: list, uwagi: list, zrodla: list = ()) -> dict:
    """`przepisy`: (klucz AKTY, artykuły); `zrodla`: dodatkowe (nazwa, adres), np. oferta MF albo GUS."""
    podstawa = [f"{AKTY[k][0]}, {art}" if art else AKTY[k][0] for k, art in przepisy]
    pary = [(AKTY[k][0], AKTY[k][1]) for k, _ in przepisy] + list(zrodla)
    if "funkcja" not in wynik:     # policz_regule_pl oddaje wynik pakietu bez zmian
        wynik = _zaokr(wynik)
    d = _odp(wynik, [f"{n}, {u}" for n, u in pary], list(uwagi), STAN_24)
    return {"wynik": d.pop("wynik"), "wynik_zl": round(wynik_zl, 2) + 0.0, "kroki": kroki, "podstawa_prawna": podstawa or ["Rachunek nie zależy od przepisów."], "stan_prawny": STAN_PRAWNY,
            "zrodlo_pierwotne": [u for _, u in pary], **d}


def _lista_obiektow(args: dict, klucz: str, wymagane: bool = False, maks: int = 1000) -> list:
    v = args.get(klucz)
    if v in (None, ""):
        v = []
    if not isinstance(v, list) or any(not isinstance(x, dict) for x in v):
        raise ValueError(f"`{klucz}` to lista obiektów")
    if wymagane and not v:
        raise ValueError(f"podaj `{klucz}`: listę z co najmniej jedną pozycją")
    if len(v) > maks:
        raise ValueError(f"`{klucz}`: najwyżej {maks} pozycji")
    return v


def _bisekcja(f, a: float, b: float, krokow: int = 100) -> float:
    """f(a) < 0 <= f(b)"""
    for _ in range(krokow):
        s = (a + b) / 2
        a, b = (a, s) if f(s) >= 0 else (s, b)
    return b


def brutto_z_netto(netto_mies: float) -> float:
    return _bisekcja(lambda b: R.etat_rok(ROK, b)["netto"] / 12 - netto_mies, 0.01, 4 * netto_mies + 1000)


def _pensja(args: dict, klucz: str = "brutto_mies") -> float:
    if _jest(args, "netto_mies"):
        if _jest(args, klucz):
            raise ValueError(f"podaj `{klucz}` albo `netto_mies`, nie oba")
        return brutto_z_netto(_liczba(args, "netto_mies", minimum=100, maksimum=1e6))
    return _liczba(args, klucz, minimum=100, maksimum=1e6)


def _dzien(n: int) -> str:
    d = date.fromordinal(date(ROK, 1, 1).toordinal() + n - 1)
    return f"{d.day} {MIES_D[d.month - 1]}"


def _dodaj_miesiace(d: date, m: int) -> date:
    r, mm = divmod(d.month - 1 + m, 12)
    dl = [31, 29 if (d.year + r) % 4 == 0 and ((d.year + r) % 100 or (d.year + r) % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    return date(d.year + r, mm + 1, min(d.day, dl[mm]))


# ================================================================ 53. anatomia_pensji_klin_pl
@_z_portalem
def anatomia_pensji_klin_pl(args: dict) -> dict:
    b = _pensja(args)
    e, w = R.etat_rok(ROK, b), R.etat_rok(ROK, b + 100)
    spol = e["emerytalna_rentowa"] + e["chorobowa"]
    dochod = max(e["brutto"] - spol - 3000, 0.0)
    panstwo = e["koszt_firmy"] - e["netto"]
    klin = panstwo / e["koszt_firmy"]
    dzien = min(365, int(klin * 365) + 1)
    czesc = lambda od, do: max(0.0, min(dochod, do) - od)
    strefy = [{"dochod_od": 0, "dochod_do": 30_000, "stawka_proc": 0, "twoj_dochod_w_strefie": czesc(0, 30_000), "podatek": 0.0},
              {"dochod_od": 30_000, "dochod_do": 120_000, "stawka_proc": 12, "twoj_dochod_w_strefie": czesc(30_000, 120_000), "podatek": 0.12 * czesc(30_000, 120_000)},
              {"dochod_od": 120_000, "dochod_do": None, "stawka_proc": 32, "twoj_dochod_w_strefie": max(0.0, dochod - 120_000), "podatek": 0.32 * max(0.0, dochod - 120_000)}]
    wynik = {"brutto_mies": round(b, 2), "na_reke_mies_srednio": e["netto"] / 12, "koszt_firmy_mies_srednio": e["koszt_firmy"] / 12,
             "rok": {"koszt_firmy": e["koszt_firmy"], "skladki_firmy": e["koszt_firmy"] - e["brutto"], "skladki_spoleczne": spol, "zdrowotna": e["zdrowotna"], "pit": e["pit"], "na_reke": e["netto"]},
             "klin_proc": 100 * klin, "strefy_pit": strefy, "z_kolejnych_100_zl_brutto_na_reke": (w["netto"] - e["netto"]) / 12,
             "dzien_od_ktorego_pracujesz_na_siebie": {"dzien_roku": dzien, "data": _dzien(dzien)}}
    kroki = [_krok("Firma płaci za rok pracy", f"{_zl(e['brutto'])} brutto + {_zl(e['koszt_firmy'] - e['brutto'])} składek firmy", e["koszt_firmy"]),
             _krok("Twoje składki społeczne", "9,76% + 1,5% + 2,45% pensji, dwie pierwsze najwyżej od 300 990 zł", spol),
             _krok("Składka zdrowotna", f"9% × ({_zl(e['brutto'])} − {_zl(spol)})", e["zdrowotna"]),
             _krok("Dochód do PIT", f"{_zl(e['brutto'])} − {_zl(spol)} − 3 000 zł kosztów", dochod),
             _krok("PIT", "0% do 30 000 zł, 12% do 120 000 zł, 32% od nadwyżki", e["pit"]),
             _krok("Na rękę za rok", "brutto minus składki, zdrowotna i PIT", e["netto"])]
    return _odp7(wynik, panstwo, kroki, [("pit", "art. 22 ust. 2 i art. 27 ust. 1"), ("zus", "art. 16, 19 i 22"), ("zdrowotna", "art. 79 ust. 1"), ("limit30", "")],
                 ["`wynik_zl` to suma składek i podatku za rok, razem ze składkami firmy. Bez VAT i akcyzy w zakupach.",
                  "Jeden etat, podstawowe koszty, bez PPK i ulg. Składka wypadkowa 1,67%: firma może mieć inną."])


# ================================================================ 54. limit_30_krotnosci_miesiace
@_z_portalem
def limit_30_krotnosci_miesiace(args: dict) -> dict:
    b = _pensja(args)
    premia = _liczba(args, "premia", 0, minimum=0, maksimum=1e7)
    m_premii = _calkowita(args, "miesiac_premii", 12, 1, 12)
    limit = R.REGULY["zus_zdrowotna"][str(ROK)]["limit_30"]
    skala = lambda d, m: max(0.12 * min(d, 120_000) + 0.32 * max(d - 120_000, 0) - 300 * m, 0.0)
    od_poczatku = dochod = pit = oszcz = 0.0
    tabela, pierwszy = [], None
    for m in range(1, 13):
        kwota = b + (premia if m == m_premii else 0)
        podst = max(min(kwota, limit - od_poczatku), 0.0)
        od_poczatku += kwota
        er, ch = 0.1126 * podst, 0.0245 * kwota
        zdr = 0.09 * (kwota - er - ch)
        dochod += max(kwota - er - ch - 250, 0.0)
        nowy = skala(dochod, m)
        zaliczka = max(nowy - pit, 0.0)
        pit = max(nowy, pit)
        if podst < kwota - 1e-9 and pierwszy is None:
            pierwszy = m
        oszcz += 0.1126 * (kwota - podst)
        tabela.append({"miesiac": MIES[m - 1], "brutto": kwota, "emerytalna_i_rentowa": er, "chorobowa": ch, "zdrowotna": zdr, "zaliczka_pit": zaliczka, "na_reke": kwota - er - ch - zdr - zaliczka})
    rok = R.etat_rok(ROK, b, premia=premia)
    bez = 12 * b + premia
    wynik = {"limit_roczny_zl": limit, "przychod_roczny_brutto": bez, "limit_przekroczony": pierwszy is not None, "miesiac_przekroczenia": MIES[pierwszy - 1] if pierwszy else None,
             "mniej_skladek_w_roku": oszcz, "miesiace": tabela, "na_reke_rok": rok["netto"], "pensja_od_ktorej_dziala_limit_mies": limit / 12}
    kroki = [_krok("Limit na 2027 rok", "30 × 10 033 zł", limit), _krok("Twój przychód brutto", f"12 × {_zl(b)} + {_zl(premia)}", bez),
             _krok("Nadwyżka ponad limit", f"{_zl(bez)} − {_zl(limit)}", max(bez - limit, 0)), _krok("Składki, których już nie płacisz", "11,26% nadwyżki", oszcz)]
    return _odp7(wynik, oszcz, kroki, [("limit30", ""), ("zus", "art. 19 ust. 1 i art. 22 ust. 1"), ("pit", "art. 27 ust. 1 i art. 32")],
                 ["Po przekroczeniu limitu do końca roku nie płacisz składki emerytalnej i rentowej. Chorobowa i zdrowotna zostają, a PIT rośnie, bo rośnie dochód.",
                  "Przy dwóch pracodawcach limit liczy się razem: każdemu złóż oświadczenie. Niższe składki to też niższa przyszła emerytura.",
                  "Zaliczki PIT liczone od początku roku, bez zaokrągleń, więc suma miesięcy może różnić się od rozliczenia rocznego o kilka złotych."])


# ================================================================ 55. ryczalt_zdrowotna_klif_2027
@_z_portalem
def ryczalt_zdrowotna_klif_2027(args: dict) -> dict:
    p = _liczba(args, "przychod_rok", minimum=1000, maksimum=8_754_000)
    stawka = _liczba(args, "stawka_ryczaltu_proc", 12, minimum=2, maksimum=17)
    zus = _wybor(args, "zus", ("duzy", "preferencyjny", "start"), "duzy")
    rok = lambda x: R.firma_rok(ROK, "ryczalt", x, zus=zus, stawka_proc=stawka)
    spol, tu = rok(1_000_000)["spoleczne"], rok(p)
    progi = []
    for prog in (60_000, 300_000):
        x = prog + spol
        pod, nad = rok(x), rok(x + 1)
        strata = pod["netto"] - nad["netto"]
        powrot = _bisekcja(lambda y: rok(y)["netto"] - pod["netto"], x + 1, x + 60_000, 50)
        progi.append({"prog_przychodu_po_skladkach": prog, "twoj_prog_przychodu": x, "zdrowotna_rok_przed": pod["zdrowotna"], "zdrowotna_rok_po": nad["zdrowotna"],
                      "mniej_na_reke_po_przekroczeniu": strata, "od_jakiego_przychodu_znow_masz_wiecej": powrot, "ile_brakuje_do_progu": max(x - p, 0.0),
                      "jestes_w_strefie_straty": x < p < powrot})
    w_strefie = next((q for q in progi if q["jestes_w_strefie_straty"]), None)
    nast = next((q for q in progi if q["ile_brakuje_do_progu"] > 0), None)
    wynik_zl = tu["netto"] - (rok(w_strefie["twoj_prog_przychodu"])["netto"] if w_strefie else tu["netto"]) if w_strefie else (nast["mniej_na_reke_po_przekroczeniu"] if nast else 0.0)
    wynik = {"przychod_rok": p, "skladki_spoleczne_rok": spol, "zdrowotna_mies": tu["zdrowotna"] / 12, "zdrowotna_rok": tu["zdrowotna"], "ryczalt_rok": tu["pit"], "na_reke_rok": tu["netto"],
             "progi": progi, "w_strefie_straty": bool(w_strefie), "ile_tracisz_przez_przekroczenie": -wynik_zl if w_strefie else 0.0}
    q = w_strefie or nast or progi[1]
    kroki = [_krok("Przychód do progu", f"{_zl(p)} − {_zl(spol)} składek społecznych", p - spol), _krok("Zdrowotna za rok", "60%, 100% albo 180% średniej pensji × 9% × 12", tu["zdrowotna"]),
             _krok("Wyższa zdrowotna za progiem", f"{_zl(q['zdrowotna_rok_po'])} − {_zl(q['zdrowotna_rok_przed'])}", q["zdrowotna_rok_po"] - q["zdrowotna_rok_przed"]),
             _krok("Mniej na rękę po przekroczeniu", "po odliczeniu połowy składki od przychodu", q["mniej_na_reke_po_przekroczeniu"])]
    return _odp7(wynik, abs(wynik_zl), kroki, [("zdrowotna", "art. 81 ust. 2e i 2f"), ("ryczalt", "art. 11 ust. 1 i 1a oraz art. 12"), ("zus", "art. 18 ust. 8 i art. 22")],
                 ["Średnia płaca z IV kwartału 2026 r. to szacunek 9 782,77 zł. GUS poda ją pod koniec stycznia 2027 r. i składki trochę się zmienią.",
                  "Próg liczysz od przychodu po odjęciu zapłaconych składek społecznych. Do przychodu wchodzi data faktury albo wykonania usługi, a nie data przelewu.",
                  "`wynik_zl`: ile tracisz teraz przez przekroczenie progu albo ile stracisz tuż za następnym progiem."])


# ================================================================ 56. dzialalnosc_nierejestrowana_limit_2027
@_z_portalem
def dzialalnosc_nierejestrowana_limit_2027(args: dict) -> dict:
    v = args.get("przychody_miesieczne")
    if not isinstance(v, list) or not 1 <= len(v) <= 12:
        raise ValueError("`przychody_miesieczne`: lista od 1 do 12 kwot, od stycznia")
    kw = [_liczba({"przychody_miesieczne": x}, "przychody_miesieczne", minimum=0, maksimum=1e7) for x in v]
    koszty = _liczba(args, "koszty_proc", 0, minimum=0, maksimum=100) / 100
    inny = _liczba(args, "inny_dochod_rok", 0, minimum=0, maksimum=1e8)
    kwartaly, pierwszy = [], None
    for q in range((len(kw) + 2) // 3):
        cz = kw[3 * q:3 * q + 3]
        n = R.nierejestrowana(ROK, sum(cz), 3 * q + 1)
        razem = 0.0
        for i, x in enumerate(cz):
            razem += x
            if razem > n["limit"] and pierwszy is None:
                pierwszy = 3 * q + i
        kwartaly.append({"kwartal": q + 1, "przychod": sum(cz), "limit": n["limit"], "zostalo_do_limitu": max(n["limit"] - sum(cz), 0.0), "przekroczony": not n["bez_rejestracji"], "ponad_limit": n["ponad_limit"]})
    p = sum(kw)
    dochod = p * (1 - koszty)
    podatek = max(R.pit_skala(ROK, inny + dochod)["podatek"] - R.pit_skala(ROK, inny)["podatek"], 0)
    wynik = {"limit_na_kwartal": kwartaly[0]["limit"], "kwartaly": kwartaly, "bez_rejestracji": pierwszy is None, "miesiac_przekroczenia": None if pierwszy is None else MIES[pierwszy],
             "przychod_razem": p, "dochod_razem": dochod, "podatek_od_tej_dzialalnosci": podatek, "zostaje_po_podatku": dochod - podatek}
    kroki = [_krok("Limit na kwartał", "225% × 4 950 zł płacy minimalnej", kwartaly[0]["limit"]), _krok("Najwyższy przychód w kwartale", "suma trzech miesięcy", max(x["przychod"] for x in kwartaly)),
             _krok("Dochód", f"{_zl(p)} − {_pr(100 * koszty)} kosztów", dochod), _krok("PIT", "podatek ze skali z tym dochodem minus podatek bez niego", podatek)]
    return _odp7(wynik, max((x["ponad_limit"] for x in kwartaly), default=0.0) if pierwszy is not None else min(x["zostalo_do_limitu"] for x in kwartaly), kroki,
                 [("przedsiebiorcy", "art. 5 ust. 1 i 3"), ("minimalna", ""), ("pit", "art. 20 ust. 1ba i art. 27 ust. 1")],
                 ["Liczy się przychód należny, czyli także niezapłacone faktury. Po przekroczeniu limitu firmą jesteś od dnia przekroczenia.",
                  "Warunek: przez ostatnie 60 miesięcy bez własnej firmy. Niektóre zajęcia wymagają zezwolenia i nie można ich prowadzić bez rejestracji.",
                  "Nie płacisz składek ZUS jak firma, ale umowa zlecenia z klientem może dać składki po jego stronie. PIT rozliczasz raz w roku w PIT-36.",
                  "`wynik_zl`: ile zostało do limitu w najmocniejszym kwartale, a po przekroczeniu o ile jest za dużo."])


# ================================================================ 57. darowizna_spadek_sdz2
OSOBY_SD = {"malzonek": ("I", True), "rodzic": ("I", True), "dziecko_lub_wnuk": ("I", True), "dziadkowie": ("I", True), "rodzenstwo": ("I", True), "ojczym_macocha_pasierb": ("I", True),
            "tesciowie_ziec_synowa": ("I", False), "wujek_ciotka": ("II", False), "siostrzeniec_bratanek": ("II", False), "szwagier": ("II", False), "partner_bez_slubu": ("III", False), "inna_osoba": ("III", False)}


def _podatek_sd(kwota: float, grupa: str) -> float:
    d = R.REGULY["codzienne"][str(ROK)]["darowizny"][grupa]
    podst, w = oki_zl(max(kwota - d["kwota_wolna"], 0)), 0.0
    for od, staly, proc in d["skala"]:
        if podst > od:
            w = staly + (podst - od) * proc / 100
    return w


def oki_zl(x: float) -> int:
    return int(x + 0.5 + 1e-9)


@_z_portalem
def darowizna_spadek_sdz2(args: dict) -> dict:
    kwota = _liczba(args, "kwota", minimum=1, maksimum=MAKS)
    osoba = _wybor(args, "od_kogo", tuple(OSOBY_SD))
    wcz = _liczba(args, "wczesniej_od_tej_osoby", 0, minimum=0, maksimum=MAKS)
    co = _wybor(args, "forma", ("przelew", "gotowka", "rzecz", "notariusz", "spadek"), "przelew")
    na_czas = _tak(args, "zgloszenie_w_terminie", True)
    grupa, zero = OSOBY_SD[osoba]
    wolna = R.REGULY["codzienne"][str(ROK)]["darowizny"][grupa]["kwota_wolna"]
    pelny = oki_zl(_podatek_sd(kwota + wcz, grupa) - _podatek_sd(wcz, grupa))
    pod_wolna = kwota + wcz <= wolna
    zwolniona = zero and not pod_wolna and (co == "notariusz" or (co != "gotowka" and na_czas))
    podatek = 0 if pod_wolna or zwolniona else pelny
    dok = ("nic, notariusz zrobi to za Ciebie" if co == "notariusz" else "nic, mieścisz się w kwocie wolnej" if pod_wolna else "SD-Z2 w 6 miesięcy" if zwolniona else "SD-3 w miesiąc")
    termin = None
    if _jest(args, "data") and co != "notariusz" and not pod_wolna:
        termin = R.termin_zgloszenia(_data(args, "data").isoformat(), 6 if zwolniona else 1)["ostatni_dzien"]     # sobota i święto przesuwają termin
    wynik = {"grupa_podatkowa": grupa, "najblizsza_rodzina": zero, "kwota_wolna": wolna, "z_ostatnich_5_lat_razem": kwota + wcz, "podatek": podatek, "co_zlozyc": dok, "termin": termin,
             "podatek_gdy_popelnisz_blad": pelny if zero else podatek, "zaoszczedzisz_dzieki_zgloszeniu": pelny if zwolniona else 0}
    kroki = [_krok("Razem od tej osoby", f"{_zl(kwota)} + {_zl(wcz)} wcześniej", kwota + wcz), _krok("Ponad kwotę wolną", f"minus {_zl(wolna)}", max(kwota + wcz - wolna, 0)),
             _krok(f"Podatek według grupy {grupa}", "ze skali, po odjęciu podatku od wcześniejszych kwot", pelny), _krok("Do zapłaty", dok, podatek)]
    return _odp7(wynik, podatek, kroki, [("spadki", "art. 4a, 9, 14, 15 i 17a"), ("spadki_skala", "")],
                 ["Najbliższa rodzina nie płaci podatku, gdy zgłosi darowiznę na SD-Z2 w 6 miesięcy, a pieniądze dostanie przelewem. Gotówka do ręki tego nie daje.",
                  "Przy spadku 6 miesięcy liczy się od prawomocnego orzeczenia sądu albo od zarejestrowania aktu u notariusza.",
                  "`wczesniej_od_tej_osoby`: wszystko, co dostałeś od tej samej osoby w tym roku i przez 5 wcześniejszych lat.".replace("co dostałeś", "co przyszło"),
                  "Skala z rozporządzenia, które obowiązuje. Kwoty i terminy sprawdź w urzędzie, gdy chodzi o dużą darowiznę."])


# ================================================================ 58. ulga_mieszkaniowa_5_lat
@_z_portalem
def ulga_mieszkaniowa_5_lat(args: dict) -> dict:
    cena = _liczba(args, "cena_sprzedazy", minimum=1000, maksimum=MAKS)
    k_sp = _liczba(args, "koszty_sprzedazy", 0, minimum=0, maksimum=MAKS)
    zakup = _liczba(args, "cena_zakupu", minimum=0, maksimum=MAKS)
    k_za = _liczba(args, "koszty_zakupu_i_remontu", 0, minimum=0, maksimum=MAKS)
    r_za, r_sp = _calkowita(args, "rok_zakupu", minimum=1900, maksimum=2100), _calkowita(args, "rok_sprzedazy", ROK, minimum=1990, maksimum=2100)
    wyd = _liczba(args, "wydatki_na_wlasne_mieszkanie", 0, minimum=0, maksimum=MAKS)
    if r_sp < r_za:
        raise ValueError("`rok_sprzedazy` jest wcześniejszy niż `rok_zakupu`")
    if k_sp >= cena:
        raise ValueError("`koszty_sprzedazy` muszą być niższe niż cena")
    amort = _liczba(args, "odpisy_amortyzacyjne", 0, minimum=0, maksimum=MAKS)
    darmo = _tak(args, "ze_spadku_albo_darowizny")
    przychod = cena - k_sp
    # pakiet reguł zna wskaźniki GUS z art. 22 ust. 6f dla sprzedaży w 2027 r. i kilku lat wcześniej; w innych latach koszt zakupu zostaje bez wzrostu
    znane = 2022 <= r_sp <= ROK
    s = R.sprzedaz_mieszkania(r_sp if znane else ROK, cena, r_za if znane else ROK, zakup, k_za, k_sp, wyd, amort, darmo)
    dochod, wolny_rok = s["dochod"], r_za + 6
    po_5 = r_sp >= wolny_rok
    if po_5:
        dochod = max(przychod - zakup - k_za + amort, 0.0)
    udzial = min(wyd, przychod) / przychod
    bez, z_ulga = (0, 0) if po_5 else (s["podatek_bez_ulgi"], s["podatek"])
    koszty = zakup + k_za if po_5 else s["koszty"]
    wynik = {"podatek_bez_ulgi": bez, "podatek_z_ulga": z_ulga, "oszczednosc": bez - z_ulga, "dochod": dochod, "koszty": koszty, "koszt_zakupu_wzrosl_o": max(koszty - zakup - k_za, 0.0), "czesc_dochodu_bez_podatku_proc": 100.0 if po_5 else 100 * udzial,
             "ile_jeszcze_wydac_zeby_nie_placic": 0.0 if po_5 or not bez else max(przychod - wyd, 0.0), "wydac_do": None if po_5 else f"{r_sp + 3}-12-31", "pit39_do": None if po_5 else f"{r_sp + 1}-04-30",
             "pierwszy_rok_sprzedazy_bez_podatku": wolny_rok, "minelo_5_lat": po_5}
    kroki = [_krok("Przychód", f"{_zl(cena)} − {_zl(k_sp)} kosztów sprzedaży", przychod), _krok("Koszty", f"{_zl(zakup)} zakupu + {_zl(wynik['koszt_zakupu_wzrosl_o'])} wzrostu cen + {_zl(k_za)} remontu", koszty),
             _krok("Dochód", f"{_zl(przychod)} − {_zl(koszty)}" + (f" + {_zl(amort)} odpisów" if amort else ""), dochod),
             _krok("Podatek bez ulgi", "19% dochodu" if not po_5 else "minęło 5 lat od końca roku zakupu", bez),
             _krok("Część bez podatku", f"{_zl(min(wyd, przychod))} ÷ {_zl(przychod)}", _pr(100 if po_5 else 100 * udzial)), _krok("Podatek z ulgą", "19% pozostałej części", z_ulga)]
    wzrost = ("Ceny zakupu nie podnieśliśmy, bo przy spadku i darowiźnie ustawa na to nie pozwala." if darmo else "Cenę zakupu podnosimy o wskaźniki GUS (art. 22 ust. 6f). Wydatków z pola `koszty_zakupu_i_remontu` już nie."
              if znane else "Dla tego roku sprzedaży nie mamy wskaźników GUS, więc cena zakupu zostaje bez wzrostu. Prawdziwy podatek może być niższy.")
    return _odp7(wynik, bez - z_ulga, kroki, [("pit", "art. 10 ust. 1 pkt 8, art. 21 ust. 1 pkt 131, ust. 25 i 26, art. 22 ust. 6c-6f oraz art. 30e")],
                 ["Ulga liczy się od całego przychodu, a nie od zysku. Żeby nie zapłacić nic, na własne mieszkanie musi pójść cała kwota ze sprzedaży.",
                  "Własny cel to m.in. zakup, budowa i remont mieszkania, w którym będziesz mieszkać, oraz spłata kredytu na nie. Mieszkanie na wynajem się nie liczy.",
                  "5 lat liczy się od końca roku zakupu. Przy spadku liczy się od zakupu przez osobę, po której dziedziczysz."] + ([] if po_5 else [wzrost]))


# ================================================================ 59. obligacje_zamiana_starej_serii
@_z_portalem
def obligacje_zamiana_starej_serii(args: dict) -> dict:
    v = args.get("seria")
    kod = v.strip().upper().replace(" ", "") if isinstance(v, str) else ""
    if not re.fullmatch(r"[A-Z]{3}\d{4}", kod):
        raise ValueError("`seria`: trzy litery i cztery cyfry z umowy, np. EDO0332 (cyfry to miesiąc i rok wykupu)")
    if kod not in SERIE["serie"]:
        raise ValueError(f"`seria`: {kod} nie ma wśród {len(SERIE['serie'])} serii w obiegu (stan {SERIE['stan']}). Sprawdź cyfry albo czy obligacje nie są już wykupione")
    od, marza, oplata, stopy = SERIE["serie"][kod]
    n = _calkowita(args, "sztuk", 100, 1, 1_000_000)
    dzien = _calkowita(args, "dzien_zakupu", 1, 1, 31)
    kupno = _dodaj_miesiace(date(int(od[:4]), int(od[5:7]), 1), 0)
    kupno = kupno.replace(day=min(dzien, (_dodaj_miesiace(kupno, 1) - kupno).days))
    wycena = _data(args, "data_wyceny") if _jest(args, "data_wyceny") else date.fromisoformat(SERIE["stan"])
    k = _pelne_miesiace(kupno, wycena)
    if k < 0:
        raise ValueError(f"`data_wyceny` jest przed zakupem ({kupno.isoformat()})")
    infl = _liczba(args, "inflacja", 3, minimum=-20, maksimum=50)
    znane = list(stopy)
    if kod[:3] in ("COI", "EDO", "ROS", "ROD"):
        znane += [max(infl, 0) + marza] * max(k // 12 + 1 - len(znane), 0)
        znane = znane[:k // 12 + 1]
    elif kod[:3] == "TOS":
        znane = znane * (k // 12 + 1)
    a = {"seria": kod[:3], "sztuk": n, "miesiace_od_zakupu": k, "oprocentowanie_okresow": znane, "oplata_zl": oplata, "inflacja": infl, "konto": args.get("konto", "zwykle"),
         "ma_800_plus": _tak(args, "ma_800_plus", False), **({"marza": marza} if kod[:3] in ("ROR", "DOR", "COI", "EDO", "ROS", "ROD") else {})}
    w = zerwij_czy_trzymaj_obligacje(a)["wynik"]
    naj, z = w["najlepsza_nowa_seria"], w["zerwanie_dzis_razem"]
    roznica = naj["na_reke"] - w["trzymaj_do_horyzontu_na_reke"]
    wynik = {"seria": kod, "sprzedawana_w": od, "marza_pp": marza, "oplata_za_wczesniejszy_wykup_zl": oplata, "oprocentowanie_kolejnych_okresow_proc": znane, "miesiace_od_zakupu": k,
             "miesiecy_do_wykupu": w["miesiecy_do_wykupu"], "dzis_dostaniesz": z["na_reke"], "koszt_wczesniejszego_wykupu": {"oplata": z["oplata"], "podatek_belki": z["podatek_belki"]},
             "trzymasz_do_wykupu": w["trzymaj_do_horyzontu_na_reke"], "zamieniasz_na": {"seria": naj["seria"], "na_koniec": naj["na_reke"]}, "zamiana_minus_trzymanie": roznica,
             "wiecej_daje": "zamiana" if roznica > 0.005 else "trzymanie", "zysk_z_zamiany_w_dniu_wykupu_zl": 0.10 * n}
    kroki = [_krok("Dziś na rękę", f"{n} szt., opłata {_zl(z['oplata'])}, Belka {_zl(z['podatek_belki'])}", z["na_reke"]), _krok("Trzymasz do wykupu", f"jeszcze {w['miesiecy_do_wykupu']} mies.", w["trzymaj_do_horyzontu_na_reke"]),
             _krok(f"Zrywasz i kupujesz {naj['seria']}", "ten sam dzień końcowy", naj["na_reke"]), _krok("Różnica", "zamiana minus trzymanie", roznica)]
    return _odp7(wynik, abs(roznica), kroki, [("pit", "art. 30a ust. 1 pkt 2")],
                 [f"Marżę, opłatę i oprocentowanie rozpoczętych okresów bierzemy z danych Ministerstwa Finansów (stan {SERIE['stan']}). Dalsze lata: inflacja {_pr(infl)}, to założenie.",
                  "Domyślnie zakup 1. dnia miesiąca. Inny dzień podaj w `dzien_zakupu`.",
                  "Zamiana w dniu wykupu to coś innego niż zerwanie: nową obligację kupujesz wtedy za 99,90 zł, bez opłaty za wcześniejszy wykup."],
                 [("Ministerstwo Finansów, dane o obligacjach detalicznych", SERIE["zrodla"][0]), ("Listy emisyjne", SERIE["zrodla"][1]), ("Bieżąca oferta", OFERTA_MF)])


# ================================================================ 60. powiat_porownaj_380
@_z_portalem
def powiat_porownaj_380(args: dict) -> dict:
    a, b = (_powiat({"powiat": args.get(k)}) for k in ("powiat_a", "powiat_b"))
    if a is b:
        raise ValueError("podaj dwa różne powiaty")
    m2 = _liczba(args, "metraz_m2", 50, minimum=10, maksimum=500)
    o = rejestry.OKRESY
    opis = lambda p: {"powiat": rejestry.pelna_nazwa(p), "mediana_pensji_brutto_zl": p["mediana_zl"], "mediana_pensji_na_reke_zl": R.etat_rok(ROK, p["mediana_zl"])["netto"] / 12, "bezrobocie_proc": p["bezrobocie_proc"],
                      "mediana_ceny_m2_zl": p["mediana_ceny_m2_zl"], "cena_mieszkania_zl": m2 * p["mediana_ceny_m2_zl"], "lat_pensji_na_reke_na_mieszkanie": m2 * p["mediana_ceny_m2_zl"] / R.etat_rok(ROK, p["mediana_zl"])["netto"],
                      "ludnosc": p["ludnosc"], "zmiana_ludnosci_do_2060_proc": 100 * (p["ludnosc_2060_prognoza"] / p["ludnosc"] - 1),
                      "miejsce_wsrod_380": {k: rejestry.pozycja(p, k)["miejsce_w_kraju"] for k in ("mediana_zl", "bezrobocie_proc", "mediana_ceny_m2_zl")}}
    x, y = opis(a), opis(b)
    pensja = 12 * (x["mediana_pensji_na_reke_zl"] - y["mediana_pensji_na_reke_zl"])
    cena = x["cena_mieszkania_zl"] - y["cena_mieszkania_zl"]
    wynik = {"a": x, "b": y, "metraz_m2": m2, "a_minus_b": {"na_reke_rocznie_zl": pensja, "cena_mieszkania_zl": cena, "lat_pensji_na_mieszkanie": x["lat_pensji_na_reke_na_mieszkanie"] - y["lat_pensji_na_reke_na_mieszkanie"]},
             "okresy_danych": o, "w_ktorym_szybciej_na_mieszkanie": x["powiat"] if x["lat_pensji_na_reke_na_mieszkanie"] < y["lat_pensji_na_reke_na_mieszkanie"] else y["powiat"]}
    kroki = [_krok(f"{q['powiat']}: mieszkanie {_pr(m2, 0)[:-1]} m²", f"{_zl(q['cena_mieszkania_zl'])} ÷ {_zl(12 * q['mediana_pensji_na_reke_zl'])} rocznie", f"{q['lat_pensji_na_reke_na_mieszkanie']:.1f} roku".replace(".", ",")) for q in (x, y)]
    kroki.append(_krok("Różnica pensji w roku", "A minus B, na rękę", pensja))
    g = rejestry.D["powiaty"]
    return _odp7(wynik, abs(pensja), kroki, [("pit", "art. 27 ust. 1")],
                 ["Pensja to mediana według miejsca zamieszkania, tylko umowy o pracę i służba. Na rękę: jeden etat, bez PPK i ulg.", "Cena metra to mediana transakcji z całego powiatu.",
                  "Prognoza ludności GUS, główny scenariusz. Koszty życia w powiatach różnią się też czynszem i dojazdami, tego GUS w tej skali nie podaje."],
                 [("GUS, Bank Danych Lokalnych, CC BY 4.0", g["zrodlo_pierwotne_url"]), ("GUS, prognoza ludności", g["zrodlo_prognozy"])])


# ================================================================ 61. koszt_dziecka_0_18_pl
_STYL = {"oszczedny": 1, "sredni": None, "wyzszy": 4}


@_z_portalem
def koszt_dziecka_0_18_pl(args: dict) -> dict:
    ktore = _wybor(args, "ktore", ("pierwsze", "drugie"), "pierwsze")
    m = args.get("miasto") or "Warszawa"
    miasto = mieszkania.miasto(m) if isinstance(m, str) else None
    if miasto is None:
        raise ValueError("`miasto`: " + ", ".join(mieszkania.MIASTA))
    opieka = _wybor(args, "opieka", ("gmina", "prywatnie", "rodzina", "dom"), "gmina")
    oplata = _liczba(args, "oplata_prywatna_mies", 2000, minimum=0, maksimum=50_000)
    styl = _wybor(args, "styl", tuple(_STYL), "sredni")
    ulga = _tak(args, "ulga_na_dziecko", True)
    m2 = _liczba(args, "pokoj_m2", 10, minimum=0, maksimum=100)
    pensja = _liczba(args, "pensja_brutto_na_urlopie", 7600, minimum=0, maksimum=1e6)
    infl = _stopa(_liczba(args, "inflacja", 2.5, minimum=-5, maksimum=20))
    P = {k: x["wartosc"] for k, x in DZIECKO["przepisy"].items()}
    g = DZIECKO["gus"]
    mn = 1 if styl == "sredni" else g["kwintyle"][_STYL[styl]] / g["srednia"]
    waga = lambda w: 0.3 if w < 14 else 0.5
    sr_waga = sum(map(waga, range(18))) / 18
    lata = []
    for w in range(18):
        real = (1 + infl) ** -(w + 0.5)
        zlobek, przedszk = w in (1, 2), 3 <= w <= 5
        zycie_ = 12 * DZIECKO["ceny"]["wskaznik"] * mn / sr_waga * waga(w) * (g[ktore]["wydatki"] - (g[ktore]["edukacja"] if w < 6 else 0))
        op = ({"gmina": DZIECKO["zlobek"]["sredniaPrzedDoplata"], "prywatnie": oplata} if zlobek else {"prywatnie": oplata} if przedszk else {}).get(opieka, 4 * 21 * P["przedszkoleGodzina"] if przedszk else 0.0)
        dopl = 0.0 if not zlobek else {"rodzina": P["aktywniWPracy"], "dom": P["aktywnieWDomu"]}.get(opieka, 0.0 if opieka == "prywatnie" and oplata > P["limitOplaty"] else min(P["aktywnieWZlobku"], op))
        lata.append({"wiek": w, "zycie": zycie_, "opieka": 12 * op, "swiadczenie_800": 12 * P["swiadczenie800"] * real, "aktywny_rodzic": 12 * dopl * real, "ulga_pit": 12 * P["ulgaMies"] * real if ulga else 0.0})
    suma = lambda k: sum(x[k] for x in lata)
    wydatki, panstwo = suma("zycie") + suma("opieka"), suma("swiadczenie_800") + suma("aktywny_rodzic") + suma("ulga_pit")
    r, cena = DZIECKO["stopa_kredytu_proc"] / 1200, mieszkania.cena(miasto, "wtorny", len(mieszkania.KWARTALY) - 1) * m2
    dlug, odsetki, rata = cena, 0.0, cena * r / (1 - (1 + r) ** -300)
    for i in range(1, 217):
        o = dlug * r
        odsetki += o / (1 + infl) ** (i / 12)
        dlug += o - rata
    urlop = w_domu = 0.0
    if pensja:
        e = R.etat_rok(ROK, pensja)
        zas = (e["brutto"] - e["emerytalna_rentowa"] - e["chorobowa"]) * P["macierzynskiProc"] / 100
        urlop = max(0.0, e["netto"] - (zas - R.pit_skala(ROK, zas)["podatek"]))
        w_domu = 2 * e["netto"] if opieka == "dom" else 0.0
    razem = wydatki - panstwo + odsetki + urlop + w_domu
    etapy = [("niemowlę", 0, 0), ("żłobek", 1, 2), ("przedszkole", 3, 5), ("szkoła", 6, 13), ("nastolatek", 14, 17)]
    wynik = {"razem_przez_18_lat": razem, "srednio_mies": razem / 216, "wydatki": wydatki, "od_panstwa": panstwo, "swiadczenie_800_plus": suma("swiadczenie_800"), "aktywny_rodzic": suma("aktywny_rodzic"),
             "ulgi_pit": suma("ulga_pit"), "pokoj": {"miasto": miasto, "cena": cena, "odsetki_w_dzisiejszych_cenach": odsetki}, "mniejsza_pensja": urlop + w_domu,
             "etapy_mies": {n: sum(x["zycie"] + x["opieka"] for x in lata[a:b + 1]) / (b + 1 - a) / 12 for n, a, b in etapy}}
    kroki = [_krok("Wydatki na życie i opiekę", "18 lat, GUS 2025, ceny z końca 2026 r.", wydatki), _krok("Od państwa", "800+, Aktywny Rodzic i ulga PIT po inflacji", -panstwo),
             _krok("Odsetki za dodatkowy pokój", f"{_zl(cena)} kredytu na 25 lat, {_pr(DZIECKO['stopa_kredytu_proc'])}", odsetki), _krok("Mniejsza pensja", "rok na zasiłku 81,5%" + (" i dwa lata bez pracy" if w_domu else ""), urlop + w_domu),
             _krok("Razem", "w dzisiejszych cenach", razem)]
    return _odp7(wynik, razem, kroki, [("wychowawcze", "art. 4 i 5"), ("rodzic", "art. 11, 15 i 20"), ("pit", "art. 27f"), ("zasilki", "art. 31")],
                 ["Koszt to różnica wydatków między parą z dzieckiem i parą bez dzieci w badaniu GUS. GUS nie podaje kosztu według wieku, więc podział na lata idzie ze skali OECD: 0,3 do 14 lat i 0,5 później.",
                  "Wartość samego pokoju nie jest kosztem, bo mieszkanie zostaje. Kosztem są odsetki.", "800+ i ulgi to stałe kwoty, więc przy inflacji co roku kupują mniej."],
                 [("GUS, budżety gospodarstw domowych 2025", g["strona"]), ("NBP, ceny mieszkań", mieszkania.DANE["zrodla"]["ceny"])])


# ================================================================ 62. sprawdz_rade_empirycznie
def _slowa(t: str) -> set:
    t = "".join(c for c in unicodedata.normalize("NFD", t.lower().replace("ł", "l")) if not unicodedata.combining(c))
    return {w[:5] for w in re.findall(r"[a-z0-9]+", t) if len(w) > 2 and w not in ("nie", "sie", "jest", "czy", "dla", "zawsze", "lepiej", "oraz", "albo", "niz")}


_WERDYKT = {"MIT": "mit", "ZALEZY": "zależy", "PRAWDA": "prawda", "BRAK_DANYCH": "za mało danych"}


@_z_portalem
def sprawdz_rade_empirycznie(args: dict) -> dict:
    t = args.get("rada")
    if not isinstance(t, str) or not t.strip():
        raise ValueError("`rada`: wpisz radę własnymi słowami, np. „nadpłacaj kredyt zamiast inwestować”, albo jej id")
    pyt = _slowa(t[:500])
    oc = sorted(((3 * len(pyt & _slowa(r["rada"])) + 2 * len(pyt & _slowa(r["id"])) + len(pyt & _slowa(r["bluf"])), -i) for i, r in enumerate(RADY["rady"])), reverse=True)
    dokl = next((i for i, r in enumerate(RADY["rady"]) if r["id"] == t.strip().lower()), None)
    if dokl is None and oc[0][0] < 3:
        raise ValueError("`rada`: nie mamy takiej wśród 50 sprawdzonych. Przykłady: " + "; ".join(r["rada"] for r in RADY["rady"][:5]))
    r = RADY["rady"][dokl if dokl is not None else -oc[0][1]]
    kol = ("wariant", "przypadkow", "rada_zadzialala", "z_rada", "bez_rady")
    wynik = {"id": r["id"], "rada": r["rada"], "werdykt": _WERDYKT[r["werdykt"]], "w_jednym_zdaniu": r["bluf"], "sprawdzonych_przypadkow": r["przypadkow"],
             "zadzialala_w_proc": None if r["udzial"] is None else 100 * r["udzial"], "okres": r["okres"], "kiedy_dziala": r["dziala"], "kiedy_zawodzi": r["zawodzi"], "tabela": [dict(zip(kol, w)) for w in r["tabela"]],
             "strona": f"{PORTAL}/sprawdzam/{r['id']}", "podobne": [RADY["rady"][-i]["rada"] for p, i in oc[1:4] if p >= 3 and RADY["rady"][-i]["id"] != r["id"]]}
    kroki = [_krok("Sprawdzone przypadki", " do ".join(str(x) for x in r["okres"] if x) or "wszystkie warianty", str(r["przypadkow"] or "brak")),
             _krok("Rada zadziałała", "udział przypadków", "brak danych" if r["udzial"] is None else _pr(100 * r["udzial"], 1)), _krok("Werdykt", "prawda od 80%, mit poniżej 30%, pomiędzy: zależy", _WERDYKT[r["werdykt"]])]
    kw = [float(re.sub(r"[^\d]", "", x)) * (-1 if x.strip().startswith(("−", "-")) else 1) for x in (r["tabela"][0][3], r["tabela"][0][4]) if re.fullmatch(r"[−-]?[\d\s\u00a0\u202f]+zł", x.strip())] if r["tabela"] and len(r["tabela"][0]) > 4 else []
    return _odp7(wynik, kw[0] - kw[1] if len(kw) == 2 else 0.0, kroki, [], [*r["ograniczenia"], "`wynik_zl`: różnica w typowym przypadku, z pierwszego wiersza tabeli. Wynik z przeszłości nie jest prognozą."],
                 [(f"{z['kto']}, {z['co']}", z["url"]) for z in r["zrodla"]])


# ================================================================ 63. para_wspolny_pit_i_limity_2027
_ZR_PARA = ("etat", "firma_skala", "firma_liniowy", "zasilek_macierzynski_81_5", "zasilek_macierzynski_70", "brak")


def _osoba(zr: str, kw: float) -> dict:
    firma = zr.startswith("firma")
    limit = R.limity_kont(ROK, firma)["ikze"]
    if zr == "brak" or kw <= 0:
        return {"na_reke": 0.0, "dochod": 0.0, "pit": 0, "liniowy": zr == "firma_liniowy", "ikze": limit}
    if firma:
        f = R.firma_rok(ROK, "liniowy" if zr == "firma_liniowy" else "skala", 12 * kw)
        return {"na_reke": f["netto"], "dochod": max(12 * kw - f["spoleczne"] - f["fundusz_pracy"], 0.0), "pit": f["pit"], "liniowy": zr == "firma_liniowy", "ikze": limit}
    e = R.etat_rok(ROK, kw)
    podst = e["brutto"] - e["emerytalna_rentowa"] - e["chorobowa"]
    if zr == "etat":
        return {"na_reke": e["netto"], "dochod": max(podst - 3000, 0.0), "pit": e["pit"], "liniowy": False, "ikze": limit}
    z = podst * (0.815 if zr.endswith("81_5") else 0.7)
    pit = R.pit_skala(ROK, z)["podatek"]
    return {"na_reke": z - pit, "dochod": z, "pit": pit, "liniowy": False, "ikze": limit}


@_z_portalem
def para_wspolny_pit_i_limity_2027(args: dict) -> dict:
    os_ = [_osoba(_wybor(args, f"{x}_zrodlo", _ZR_PARA, "etat"), _liczba(args, f"{x}_kwota_mies", 0, minimum=0, maksimum=1e6)) for x in ("a", "b")]
    a, b = os_
    mozna = not (a["liniowy"] or b["liniowy"])
    osobno = a["pit"] + b["pit"]
    razem = R.pit_malzonkowie(ROK, a["dochod"], b["dochod"])["wspolnie"] if mozna else None
    zysk = max(osobno - razem, 0) if mozna else 0
    po = [max(x["dochod"] - x["ikze"], 0.0) for x in os_]
    if mozna and zysk:
        ulga = razem - R.pit_malzonkowie(ROK, *po)["wspolnie"]
    else:
        ulga = sum((R.pit_liniowy if x["liniowy"] else R.pit_skala)(ROK, x["dochod"])["podatek"] - (R.pit_liniowy if x["liniowy"] else R.pit_skala)(ROK, p)["podatek"] for x, p in zip(os_, po))
    ike = R.limity_kont(ROK)["ike"]
    wynik = {"wspolny_pit_mozliwy": mozna, "pit_osobno": osobno, "pit_razem": razem, "zyskujecie": zysk, "na_reke_rok_razem": a["na_reke"] + b["na_reke"] + zysk,
             "limity_2027_dla_pary": {"ike": 2 * ike, "ikze": a["ikze"] + b["ikze"], "oki_bez_podatku": 200_000, "oki_w_tym_oszczednosci": 50_000}, "ulga_pit_przy_pelnych_ikze": max(ulga, 0),
             "osoby": {n: {"na_reke_rok": x["na_reke"], "dochod_do_pit": x["dochod"], "pit": x["pit"], "limit_ikze": x["ikze"]} for n, x in zip("ab", os_)}}
    kroki = [_krok("PIT osobno", f"{_zl(a['pit'])} + {_zl(b['pit'])}", osobno), _krok("PIT razem", "2 × podatek od połowy wspólnego dochodu" if mozna else "podatek liniowy wyklucza wspólne rozliczenie", razem if mozna else "niemożliwe"),
             _krok("Zysk ze wspólnego PIT", "osobno minus razem", zysk), _krok("Limity IKE i IKZE", f"{_zl(2 * ike)} + {_zl(a['ikze'] + b['ikze'])}", 2 * ike + a["ikze"] + b["ikze"])]
    return _odp7(wynik, zysk, kroki, [("pit", "art. 6 ust. 2, 3 i 8 oraz art. 27 ust. 1"), ("ike", ""), ("ikze", ""), ("oki", "art. 26"), ("zasilki", "art. 31 ust. 2 i 3")],
                 ["Wspólne rozliczenie jest tylko dla małżeństw ze wspólnością majątkową. Podatek spada, gdy jedna osoba wchodzi w 32% albo prawie nie ma dochodu.",
                  "Firma: przychód minus koszty miesięcznie, przed ZUS, pełne składki. IKE, IKZE i OKI są zawsze na jedną osobę, nie ma kont wspólnych.",
                  "Ulga na IKZE: gdy obie osoby wpłacą pełny limit. Przy wypłacie po 65. urodzinach zapłacicie 10%."])


# ================================================================ 64. cfo_tlh_multi_broker_fifo
def _partie(tr: list) -> dict:
    """Otwarte partie po sprzedażach: {(rachunek, instrument): [[sztuk, koszt za sztukę w zł], ...]}. Dane sprawdza wcześniej pit38.pit38."""
    q: dict = {}
    for t in sorted(tr, key=lambda t: (t["data"], t["typ"] != "kupno")):
        n, kurs = float(t["ilosc"]), float(t.get("kurs") or 1)
        p = q.setdefault((str(t.get("rachunek") or ""), str(t["instrument"]).strip().upper()), [])
        if t["typ"] == "kupno":
            p.append([n, (n * float(t["cena"]) + float(t.get("prowizja") or 0)) * kurs / n])
            continue
        while n > 1e-9 and p:
            b = min(n, p[0][0])
            p[0][0] -= b
            n -= b
            if p[0][0] <= 1e-9:
                p.pop(0)
    return q


@_z_portalem
def cfo_tlh_multi_broker_fifo(args: dict) -> dict:
    tr = _lista_obiektow(args, "transakcje", True, 5000)
    ceny = {}
    for c in _lista_obiektow(args, "ceny_teraz", True):
        if not isinstance(c.get("instrument"), str) or not c["instrument"].strip():
            raise ValueError("`ceny_teraz`: każda pozycja ma `instrument` i `cena`")
        ceny[c["instrument"].strip().upper()] = _liczba(c, "cena", minimum=0, maksimum=MAKS) * _liczba(c, "kurs", 1, minimum=1e-6, maksimum=1e6)
    straty = _lista_obiektow(args, "straty_lat_ubieglych")
    rok = _calkowita(args, "rok_podatkowy", ROK, 2020, 2100)
    prow = _liczba(args, "prowizja_sprzedazy_proc", 0, minimum=0, maksimum=10) / 100
    teraz = pit38.pit38(tr, straty, rok)
    if teraz["transakcje_z_pozniejszych_lat_pominiete"]:
        raise ValueError(f"są transakcje po {rok} roku: podaj historię do dziś")
    potrzeba = max(teraz["dochod"] - teraz["odliczone_straty"]["odliczono"], 0.0)
    kandydaci = []
    for (rach, ins), p in _partie(tr).items():
        if ins not in ceny:
            continue
        c = ceny[ins] * (1 - prow)
        kum = szt = naj = naj_szt = 0.0
        for n, k in p:     # FIFO: najpierw najstarsze sztuki, więc strata z nowszych wymaga sprzedania też starszych
            kum += n * (c - k)
            szt += n
            if kum < naj:
                naj, naj_szt = kum, szt
        if naj < -0.005:
            kandydaci.append({"rachunek": rach, "instrument": ins, "partie": p, "cena_netto": c, "strata_do_wziecia": -naj, "sztuk_do_najwiekszej_straty": naj_szt})
    kandydaci.sort(key=lambda x: (-x["strata_do_wziecia"], x["rachunek"], x["instrument"]))
    zostalo, sprzedaj = potrzeba, []
    for k in kandydaci:
        if zostalo <= 0.005:
            break
        kum = szt = 0.0
        cel = min(zostalo, k["strata_do_wziecia"])
        for n, koszt in k["partie"]:
            d = k["cena_netto"] - koszt
            if d < 0 and kum + n * d <= -cel + 1e-9:
                szt += (cel + kum) / -d
                kum = -cel
                break
            kum += n * d
            szt += n
        szt = min(szt, k["sztuk_do_najwiekszej_straty"])
        sprzedaj.append({"rachunek": k["rachunek"], "instrument": k["instrument"], "sztuk": szt, "strata": -kum})
        zostalo -= -kum
    strata = sum(x["strata"] for x in sprzedaj)
    podst = lambda d: oki_zl(max(d, 0.0))
    po = oki_zl(podst(potrzeba - strata) * 0.19)
    zysk = max(teraz["podatek_zl"] - po, 0)
    wynik = {"rok_podatkowy": rok, "dochod_ze_sprzedazy": teraz["dochod"], "podatek_teraz": teraz["podatek_zl"], "podatek_po_sprzedazy_stratnych": po, "mniej_podatku_w_tym_roku": zysk, "sprzedaj": sprzedaj,
             "strata_na_papierze_do_wziecia": sum(k["strata_do_wziecia"] for k in kandydaci), "bez_ceny": sorted({i for (_, i), p in _partie(tr).items() if p and i not in ceny})}
    kroki = [_krok("Dochód z już sprzedanych", "FIFO osobno na każdym rachunku", teraz["dochod"]), _krok("Podatek teraz", "19% po odjęciu strat z lat ubiegłych", teraz["podatek_zl"]),
             _krok("Strata do wzięcia", f"pozycji do sprzedaży: {len(sprzedaj)}", strata), _krok("Podatek po sprzedaży", f"19% × {_zl(podst(potrzeba - strata))}", po)]
    return _odp7(wynik, zysk, kroki, [("pit", "art. 9 ust. 3, art. 24 ust. 10 i art. 30b")],
                 ["FIFO liczy się osobno na każdym rachunku, ale zyski i straty od wszystkich maklerów sumujesz w jednym PIT-38.",
                  "Gdy odkupisz te same papiery, nowy koszt jest niższy, więc część podatku zapłacisz później. To głównie odłożenie podatku w czasie.",
                  "Sprzedaż musi się rozliczyć do końca roku: ostatnia sesja, która się liczy, jest zwykle 2 dni robocze przed 31 grudnia.",
                  "Rachunków IKE, IKZE i OKI tu nie wpisuj: nie rozlicza się ich w PIT-38."])


# ================================================================ 65. cfo_nieruchomosc_wynajem_vs_etf
def irr_roczne(przeplywy: list) -> float | None:
    """Roczna stopa zwrotu z miesięcznych przepływów (minus = wpłata). None, gdy nie ma jednego rozwiązania między −99% a 1000%."""
    def npv(r):
        q, s, d = (1 + r) ** (-1 / 12), 0.0, 1.0
        for x in przeplywy:
            s += x * d
            d *= q
        return s
    a, b = -0.99, 10.0
    fa, fb = npv(a), npv(b)
    if not (fa > 0 > fb):
        return None
    for _ in range(100):
        s = (a + b) / 2
        a, b = (s, b) if npv(s) > 0 else (a, s)
    return (a + b) / 2


@_z_portalem
def cfo_nieruchomosc_wynajem_vs_etf(args: dict) -> dict:
    cena = _liczba(args, "cena_mieszkania", minimum=10_000, maksimum=1e8)
    czynsz = _liczba(args, "czynsz_mies", minimum=0, maksimum=1e6)
    lata = _calkowita(args, "lata", 10, 1, 40)
    kw = {"wklad": _stopa(_liczba(args, "wklad_wlasny", 20, minimum=10, maksimum=100)), "stopa_kredytu": _stopa(_liczba(args, "oprocentowanie_kredytu", 6.5, minimum=0, maksimum=30)),
          "okres_lat": _calkowita(args, "okres_kredytu_lat", 25, 1, 40), "rynek": _wybor(args, "rynek", ("wtorny", "pierwotny"), "wtorny"), "remont_start": _stopa(_liczba(args, "remont_na_start", 5, minimum=0, maksimum=100)),
          "remont_co_5": _stopa(_liczba(args, "remont_co_5_lat", 2.5, minimum=0, maksimum=50)), "koszty": _stopa(_liczba(args, "koszty_wlasciciela", 0.5, minimum=0, maksimum=10)),
          "pustostan": _liczba(args, "pustostan_mies_w_roku", 1, minimum=0, maksimum=12), "wzrost_cen": _stopa(_liczba(args, "wzrost_cen", 4, minimum=-20, maksimum=20)),
          "wzrost_czynszu": _stopa(_liczba(args, "wzrost_czynszu", 4, minimum=-20, maksimum=20)), "inflacja": _stopa(_liczba(args, "inflacja", 3, minimum=-20, maksimum=20)),
          "stopa_etf": _stopa(_liczba(args, "stopa_etf", 7, minimum=-20, maksimum=20)), "konto": _wybor(args, "konto_etf", ("zwykle", "ike"), "zwykle"),
          "sprzedaz": _stopa(_liczba(args, "koszty_sprzedazy", 2, minimum=0, maksimum=20))}
    s = najem.symuluj(cena, czynsz, [lata], **kw)
    h, pr = s["horyzonty"][lata], s["przeplywy"]
    z_miesz = h["wartosc_mieszkania"] - h["koszt_sprzedazy"] - h["podatek_od_sprzedazy"] - h["saldo_kredytu"]
    irr = {"mieszkanie": irr_roczne([pr[0] - s["start"], *pr[1:], z_miesz])}
    wplaty = [min(x, 0.0) for x in pr]
    for n, k in (("etf", "ETF"), ("edo", "obligacje_EDO")):
        irr[k] = irr_roczne([wplaty[0] - s["start"], *wplaty[1:], h["porownanie"][n]["inwestor"]])
    roe, wart, dlug, kapital = [], cena, cena * (1 - kw["wklad"]), s["start"]
    for i, (w1, d1) in enumerate(s["konce_lat"]):
        zysk = sum(pr[12 * i:12 * i + 12]) + (dlug - d1) + (w1 - wart)
        roe.append({"rok": i + 1, "twoj_kapital": kapital, "zysk": zysk, "roe_proc": 100 * zysk / kapital if kapital > 1 else None})
        wart, dlug, kapital = w1, d1, w1 - d1
    e, o = h["porownanie"]["etf"], h["porownanie"]["edo"]
    wart_konc = {"mieszkanie": e["wlasciciel"], "ETF": e["inwestor"], "obligacje_EDO": o["inwestor"]}
    p1 = s["pierwszy_rok"]
    wynik = {"lata": lata, "gotowka_na_start": s["start"], "rata_mies": p1["rata_kredytu_mies"], "pierwszy_rok": p1, "podatek_ryczalt_razem": h["ryczalt_razem"], "na_koniec": wart_konc,
             "roczna_stopa_zwrotu_xirr_proc": {k: None if v is None else 100 * v for k, v in irr.items()}, "roe_po_latach": [x for x in roe if x["rok"] in (1, 2, 3, 5, 10, 15, 20, 25, 30, 40) or x["rok"] == lata],
             "wygrywa": max(wart_konc, key=wart_konc.get), "mieszkanie_minus_ETF": e["roznica_najem_minus"], "mieszkanie_minus_EDO": o["roznica_najem_minus"]}
    kroki = [_krok("Gotówka na start", f"{_pr(100 * kw['wklad'], 0)} wkładu + koszty zakupu i remont", s["start"]), _krok("Podatek od najmu w 1. roku", "8,5% do 100 000 zł, 12,5% od nadwyżki", p1["ryczalt"]),
             _krok("Co miesiąc na plus albo minus", "czynsz minus podatek, koszty i rata", p1["na_plus_minus_mies"]), _krok("Mieszkanie po sprzedaży", f"po {lata} latach, razem z zainwestowaną nadwyżką", e["wlasciciel"]),
             _krok("Ta sama gotówka w ETF", "wpłaty w te same miesiące", e["inwestor"])]
    return _odp7(wynik, abs(e["roznica_najem_minus"]), kroki, [("ryczalt", "art. 12 ust. 1 pkt 4"), ("pit", "art. 10 ust. 1 pkt 8 i art. 30e")],
                 ["XIRR to roczny zwrot z Twojej gotówki, z datą każdej wpłaty. ROE to zysk z danego roku podzielony przez Twój kapitał w mieszkaniu na początku roku. W 1. roku kapitałem jest cała gotówka na start.",
                  "Ceny +4%, czynsz +4%, ETF 7%, stała rata i 1 miesiąc pustostanu to założenia do zmiany, nie prognoza.", "Nie liczymy Twojego czasu ani najemcy, który przestał płacić."],
                 [("Oferta obligacji MF", OFERTA_MF)])


# ================================================================ 66. cfo_kalendarz_plynnosci_12m
@_z_portalem
def cfo_kalendarz_plynnosci_12m(args: dict) -> dict:
    start = _liczba(args, "gotowka_na_start", minimum=-MAKS, maksimum=MAKS)
    doch, wyd = _liczba(args, "dochod_mies", minimum=0, maksimum=1e8), _liczba(args, "wydatki_mies", minimum=0, maksimum=1e8)
    mini = _liczba(args, "najmniej_na_koncie", 0, minimum=0, maksimum=MAKS)
    m0 = _calkowita(args, "miesiac_startu", 1, 1, 12)
    zd: dict = {}
    for z in _lista_obiektow(args, "zdarzenia", maks=200):
        m = _calkowita(z, "miesiac", minimum=1, maksimum=12)
        opis = z.get("opis")
        zd.setdefault(m, []).append((_liczba(z, "kwota", minimum=-MAKS, maksimum=MAKS), str(opis)[:80] if opis else "jednorazowo"))
    saldo, tab = start, []
    for i in range(12):
        m = (m0 - 1 + i) % 12 + 1
        jedn = sum(k for k, _ in zd.get(m, []))
        saldo += doch - wyd + jedn
        tab.append({"miesiac": MIES[m - 1], "jednorazowe": jedn, "co": [o for _, o in zd.get(m, [])], "na_koncie_na_koniec": saldo, "ponizej_minimum": saldo < mini - 0.005})
    dol = min(tab, key=lambda x: x["na_koncie_na_koniec"])
    brak = max(mini - dol["na_koncie_na_koniec"], 0.0)
    odkladaj = max((max(mini - x["na_koncie_na_koniec"], 0.0) / (i + 1) for i, x in enumerate(tab)), default=0.0)
    wynik = {"najnizszy_stan": {"miesiac": dol["miesiac"], "kwota": dol["na_koncie_na_koniec"]}, "brakuje": brak, "miesiecy_ponizej_minimum": sum(x["ponizej_minimum"] for x in tab),
             "o_tyle_mniej_wydawac_co_miesiac": odkladaj, "na_koncie_po_12_mies": saldo, "miesiace": tab}
    kroki = [_krok("Zostaje w zwykłym miesiącu", f"{_zl(doch)} − {_zl(wyd)}", doch - wyd), _krok("Jednorazowe w roku", "suma podanych zdarzeń", sum(k for v in zd.values() for k, _ in v)),
             _krok("Najniższy stan konta", dol["miesiac"], dol["na_koncie_na_koniec"]), _krok("Brakuje do minimum", f"minimum {_zl(mini)}, najniższy stan {_zl(dol['na_koncie_na_koniec'])}", brak)]
    return _odp7(wynik, brak, kroki, [], ["Stan konta liczymy na koniec miesiąca. W środku miesiąca, przed wypłatą, może być niżej.",
                                          "Dodaj zdarzenia, o których łatwo zapomnieć: ubezpieczenie auta, święta, wakacje, dopłatę PIT do 30 kwietnia."],
                 [("Rachunek z podanych kwot", f"{PORTAL}/poduszka-finansowa")])


# ================================================================ 67. cfo_stress_test_rodziny
@_z_portalem
def cfo_stress_test_rodziny(args: dict) -> dict:
    d1, d2 = _liczba(args, "dochod_1_na_reke", minimum=0, maksimum=1e7), _liczba(args, "dochod_2_na_reke", 0, minimum=0, maksimum=1e7)
    wyd = _liczba(args, "wydatki_mies_bez_rat", minimum=0, maksimum=1e7)
    dlug, opr = _liczba(args, "saldo_kredytu", 0, minimum=0, maksimum=1e8), _liczba(args, "oprocentowanie_kredytu", 6.5, minimum=0, maksimum=30)
    lat = _calkowita(args, "lat_do_konca_kredytu", 25, 1, 40)
    pod, inw = _liczba(args, "poduszka", 0, minimum=0, maksimum=MAKS), _liczba(args, "akcje_i_etf", 0, minimum=0, maksimum=MAKS)
    sp, dst = _liczba(args, "spadek_akcji_proc", 50, minimum=0, maksimum=100) / 100, _liczba(args, "wzrost_stop_pp", 3, minimum=0, maksimum=20)
    inne = _liczba(args, "inne_raty_mies", 0, minimum=0, maksimum=1e7)
    if d1 + d2 + wyd <= 0:
        raise ValueError("podaj dochód albo wydatki większe od 0")
    rata = (R.kredyt(dlug, opr, 12 * lat)["pierwsza_rata"] if dlug else 0.0) + inne
    rata2 = (R.kredyt(dlug, opr + dst, 12 * lat)["pierwsza_rata"] if dlug else 0.0) + inne
    wiekszy, razem = max(d1, d2), d1 + d2
    zapas = pod + inw * (1 - sp)
    kryzysy = [("utrata_wiekszej_pensji", "Większa pensja znika na 6 miesięcy", 6, wyd + rata - (razem - wiekszy)), ("dluga_choroba", "182 dni na zasiłku 80% zamiast większej pensji", 6, wyd + rata - (razem - 0.2 * wiekszy)),
               ("wyzsze_stopy", f"Oprocentowanie kredytu wyższe o {_pr(dst)[:-1]} pp przez 24 miesiące", 24, wyd + rata2 - razem), ("drozyzna", "Wydatki wyższe o 15% przez 12 miesięcy, pensje bez zmian", 12, 1.15 * wyd + rata - razem)]
    w, pkt = {}, 0.0
    for id_, opis, mies, dziura in kryzysy:
        potrzeba = max(dziura, 0.0) * mies
        pokr = 1.0 if potrzeba <= 0 else min(zapas / potrzeba, 1.0)
        pkt += 25 * pokr
        w[id_] = {"opis": opis, "miesiecy": mies, "brakuje_co_miesiac": max(dziura, 0.0), "potrzeba_razem": potrzeba, "zapas_starcza_na_miesiecy": None if dziura <= 0 else min(zapas / dziura, 1200.0),
                  "zabraknie": max(potrzeba - zapas, 0.0), "punkty": 25 * pokr}
    naj = max(w.values(), key=lambda x: x["zabraknie"])
    wynik = {"wynik_odpornosci": int(pkt + 0.5), "z": 100, "zapas_w_kryzysie": zapas, "rata_teraz": rata, "rata_po_wzroscie_stop": rata2, "kryzysy": w, "ile_dolozyc_do_poduszki": naj["zabraknie"],
             "najslabszy_punkt": naj["opis"] if naj["zabraknie"] > 0 else None}
    kroki = [_krok("Zapas na kryzys", f"{_zl(pod)} + {_zl(inw)} w akcjach po spadku o {_pr(100 * sp, 0)}", zapas), *[_krok(x["opis"], f"{x['miesiecy']} × {_zl(x['brakuje_co_miesiac'])}", x["potrzeba_razem"]) for x in w.values()],
             _krok("Wynik", "do 25 punktów za kryzys, tyle, ile pokryje zapas", f"{int(pkt + 0.5)} na 100")]
    return _odp7(wynik, naj["zabraknie"], kroki, [("zasilki", "art. 8 i 11 ust. 1"), ("hipoteczny", "")],
                 ["Skala 0-100 jest nasza i umowna: każdy z 4 kryzysów daje najwyżej 25 punktów. Każdy liczymy osobno, z tym samym zapasem.",
                  "Akcje liczymy po spadku, bo kryzys na giełdzie często przychodzi razem ze zwolnieniami. Zasiłek 80% liczymy w przybliżeniu od pensji na rękę, bez zasiłku dla bezrobotnych.",
                  "`wynik_zl` i `ile_dolozyc_do_poduszki`: ile zabraknie w najgorszym z 4 kryzysów."])


# ================================================================ 68. cfo_kolejnosc_wyplat_emerytura
_CZTERY = {**wyplaty.STRATEGIE, "ike_oki_zwykle_ikze": "najpierw IKE, potem OKI, zwykłe konto i na końcu IKZE"}


def emerytura_netto(brutto: float) -> float:
    return brutto - 0.09 * brutto - R.pit_skala(ROK, 12 * brutto)["podatek"] / 12


@_z_portalem
def cfo_kolejnosc_wyplat_emerytura(args: dict) -> dict:
    k = {x: _liczba(args, x, 0, minimum=0, maksimum=MAKS) for x in ("zwykle", "oki", "ikze", "ike")}
    if sum(k.values()) <= 0:
        raise ValueError("podaj kwotę na co najmniej jednym koncie: `zwykle`, `oki`, `ikze`, `ike`")
    wpl = _liczba(args, "zwykle_wplacone", k["zwykle"], minimum=0, maksimum=MAKS)
    wiek = _calkowita(args, "wiek", 60, 60, 75)
    wyplata = _liczba(args, "wyplata_mies", minimum=1, maksimum=1e7)
    kap = _liczba(args, "kapital_w_zus", 0, minimum=0, maksimum=1e8)
    w_zus = _calkowita(args, "wiek_emerytury_zus", max(65, wiek), max(60, wiek), 75)
    infl, zwrot = _stopa(_liczba(args, "inflacja", 2.5, minimum=0, maksimum=20)), _stopa(_liczba(args, "stopa_zwrotu", 5, minimum=-10, maksimum=20))
    akt = _wybor(args, "aktywa_oki", tuple(_ZWOLNIENIE_OKI), "akcje_i_etf_z_gpw")
    mies = zus_rocznik.D["tablica_gus"]["miesiecy"]
    zus = lambda w: emerytura_netto(R.emerytura(kap, mies[str(w)])["brutto"]) if kap else 0.0
    licz = lambda st, w: wyplaty.symuluj(st, wiek=wiek, zwykle=k["zwykle"], koszt=wpl, w_oki=k["oki"], ikze=k["ikze"], ike=k["ike"], wyplata_mies=wyplata, zus_mies=zus(w), wiek_zus=w, zwrot=zwrot, inflacja=infl,
                                         zwolnienie_oki=_ZWOLNIENIE_OKI[akt])
    klucz = lambda x: (999.0 if x["starcza_na_lat"] is None else round(x["starcza_na_lat"], 6), round(x["zostaje_dzis"], 2))
    st = {n: licz(n, w_zus) for n in _CZTERY}
    naj = max(st, key=lambda n: klucz(st[n]))
    poz = {}
    if kap:
        for w in sorted({w_zus, min(w_zus + 2, 75), min(w_zus + 5, 75)}):
            x = licz(naj, w)
            poz[str(w)] = {"emerytura_na_reke_mies": zus(w), "starcza_na_lat": x["starcza_na_lat"], "zostaje_w_wieku_90_lat_w_cenach_z_dzis": x["zostaje_dzis"]}
    kw = [x["zostaje_dzis"] for x in st.values()]
    wynik = {"strategie": {n: {"opis": o, "podatki_do_90_lat_w_cenach_z_dzis": st[n]["podatki_dzis"], "brakuje_pieniedzy_od_wieku": st[n]["brakuje_od_wieku"], "starcza_na_lat": st[n]["starcza_na_lat"],
                               "zostaje_w_wieku_90_lat_w_cenach_z_dzis": st[n]["zostaje_dzis"]} for n, o in _CZTERY.items()}, "najlepsza": naj, "emerytura_zus_na_reke_mies": zus(w_zus), "wiek_emerytury_zus": w_zus, "pozniejszy_zus": poz}
    kroki = [_krok("Emerytura z ZUS na rękę", f"{_zl(kap)} ÷ {str(mies[str(w_zus)]).replace('.', ',')} mies., minus 9% i PIT", zus(w_zus)), _krok("Z portfela co miesiąc", f"{_zl(wyplata)} − {_zl(zus(w_zus))}", max(wyplata - zus(w_zus), 0)),
             *[_krok(_CZTERY[n], "zostaje w wieku 90 lat, w cenach z dziś", x["zostaje_dzis"]) if x["starcza_na_lat"] is None else _krok(_CZTERY[n], "na ile starczy pieniędzy", f"{x['starcza_na_lat']:.1f} roku".replace(".", ",")) for n, x in st.items()]]
    return _odp7(wynik, max(kw) - min(kw), kroki, [("ike", ""), ("ikze", ""), ("oki", "art. 25, 26 i 43"), ("pit", "art. 27 ust. 1, art. 30 ust. 1 pkt 14 i art. 30a"), ("trwanie", "")],
                 ["`wynik_zl`: różnica między najlepszą i najgorszą kolejnością w wieku 90 lat, w cenach z dziś. Gdy pieniędzy brakuje wcześniej przy każdej, wynosi 0 i liczy się `starcza_na_lat`. Stały zwrot co roku to założenie.",
                  "IKZE: 10% podatku i dostęp od 65 lat. IKE: bez podatku od 60 lat. Zwykłe konto: 19% od zysku w wypłacie.",
                  "Późniejszy ZUS: ten sam kapitał dzielony przez mniej miesięcy, bez dodatkowych składek i waloryzacji ponad inflację. W praktyce praca po drodze podniesie emeryturę bardziej."],
                 )


# ================================================================ 69. cfo_czy_stac_mnie
@_z_portalem
def cfo_czy_stac_mnie(args: dict) -> dict:
    cena = _liczba(args, "cena", minimum=1, maksimum=1e8)
    got = _liczba(args, "gotowka", 0, minimum=0, maksimum=MAKS)
    doch, wyd = _liczba(args, "dochod_na_reke_mies", minimum=0, maksimum=1e7), _liczba(args, "wydatki_mies", minimum=0, maksimum=1e7)
    pm = _liczba(args, "poduszka_miesiecy", 3, minimum=0, maksimum=60)
    lata, zwrot = _calkowita(args, "lat_do_emerytury", 20, 1, 60), _liczba(args, "zwrot_realny_proc", 4, minimum=-10, maksimum=15)
    rata, rat = _liczba(args, "rata", 0, minimum=0, maksimum=1e7), _calkowita(args, "liczba_rat", 0, 0, 600)
    if (rata > 0) != (rat > 0):
        raise ValueError("podaj `rata` i `liczba_rat` razem")
    if rat and rata * rat < cena:
        raise ValueError("suma rat jest niższa od ceny: sprawdź `rata` i `liczba_rat`")
    poduszka, zostaje = pm * wyd, doch - wyd
    wolne = max(got - poduszka, 0.0)
    brak = max(cena - wolne, 0.0)
    czekaj = 0 if brak <= 0 else None if zostaje <= 0 else int(-(-brak // zostaje))
    raty = None
    if rat:
        raty = {"doplacasz_do_ceny": rata * rat - cena, "rrso_proc": R.rrso(cena, rata, rat)["rrso_proc"], "po_racie_zostaje_mies": zostaje - rata, "mozliwe": zostaje >= rata and got >= poduszka}
    za = R.odkladanie(0, lata, zwrot, 0, cena)["na_koniec"]
    odp = "tak, z gotówki" if brak <= 0 else "tak, ale na raty" if raty and raty["mozliwe"] else f"za {czekaj} mies. odkładania" if czekaj else "nie przy tych wydatkach"
    wynik = {"odpowiedz": odp, "wolna_gotowka_ponad_poduszke": wolne, "brakuje": brak, "miesiecy_odkladania": czekaj, "miesiecy_zycia_za_te_kwote": cena / wyd if wyd else None, "godzin_pracy": cena / (doch / 168) if doch else None,
             "raty": raty, "gdyby_zainwestowac": {"lat": lata, "na_koniec_w_cenach_z_dzis": za, "emerytura_mniejsza_o_mies": za * 0.035 / 12}}
    kroki = [_krok("Poduszka, której nie ruszasz", f"{_pr(pm)[:-1]} × {_zl(wyd)}", poduszka), _krok("Wolna gotówka", f"{_zl(got)} − {_zl(poduszka)}", wolne), _krok("Brakuje", f"{_zl(cena)} − {_zl(wolne)}", brak),
             _krok("Ta kwota zainwestowana", f"{lata} lat po {_pr(zwrot)} ponad inflację", za)]
    return _odp7(wynik, brak, kroki, [("konsumencki", "art. 5 pkt 12 i art. 25")] if rat else [], ["Reguła: zakup nie narusza poduszki, a po racie zostaje pieniędzy na życie. To arytmetyka z podanych kwot, a decyzja jest Twoja.",
                  "Zwrot z inwestycji to założenie. Mniejsza emerytura: 3,5% kapitału rocznie, bez podatku od zysku.", "Godziny pracy: 168 w miesiącu, na rękę."],
                 [] if rat else [("Rachunek z podanych kwot", f"{PORTAL}/poduszka-finansowa")])


# ================================================================ 70. cfo_optymalizuj_3_ruchy
_PROFIL = {"brutto_mies": (0, 1e6), "gotowka": (0, MAKS), "wydatki_mies": (0, 1e7), "drogi_dlug": (0, 1e8), "drogi_dlug_proc": (0, 200), "saldo_kredytu": (0, 1e8), "oprocentowanie_kredytu": (0, 30), "lat_do_konca_kredytu": (1, 40),
           "oferta_refinansowania_proc": (0, 30), "koszt_refinansowania": (0, 1e6), "fundusz_kwota": (0, MAKS), "fundusz_oplata_proc": (0, 10), "ikze_wplacone": (0, 1e6), "malzonek_brutto_mies": (0, 1e6), "oprocentowanie_konta": (0, 20)}
TANI_ETF = 0.2


@_z_portalem
def cfo_optymalizuj_3_ruchy(args: dict) -> dict:
    p = args.get("profil")
    if isinstance(p, str):
        try:
            p = json.loads(p)
        except ValueError:
            raise ValueError("`profil` to obiekt JSON z kwotami") from None
    if not isinstance(p, dict) or not p:
        raise ValueError("`profil`: obiekt z kwotami, np. {\"brutto_mies\": 9000, \"gotowka\": 40000, \"wydatki_mies\": 5000}")
    obce = sorted(set(map(str, p)) - set(_PROFIL) - {"ma_ppk", "wspolny_pit"})
    if obce:
        raise ValueError(f"`profil`: nieznane pola {', '.join(obce[:5])}. Nie podawaj imion, adresów ani numerów. Możliwe: {', '.join(_PROFIL)}, ma_ppk, wspolny_pit")
    v = {k: _liczba(p, k, 1 if k == "lat_do_konca_kredytu" else 0, minimum=a, maksimum=b) for k, (a, b) in _PROFIL.items()}
    b, konto = v["brutto_mies"], v["oprocentowanie_konta"] * 0.81
    e = R.etat_rok(ROK, b) if b else None
    dochod = max(e["brutto"] - e["emerytalna_rentowa"] - e["chorobowa"] - 3000, 0.0) if e else 0.0
    krancowa = 32 if dochod > 120_000 else 12 if dochod > 30_000 else 0
    poduszka = 3 * v["wydatki_mies"]
    wolne = max(v["gotowka"] - poduszka, 0.0)
    limit_ikze = max(R.limity_kont(ROK)["ikze"] - v["ikze_wplacone"], 0.0)
    d2 = _osoba("etat", v["malzonek_brutto_mies"])["dochod"]
    wspolny_teraz = _tak(p, "wspolny_pit", False)
    n_rat = max(int(12 * v["lat_do_konca_kredytu"]), 12)
    refi = 0 < v["oferta_refinansowania_proc"] < v["oprocentowanie_kredytu"] and v["saldo_kredytu"] > 0
    tos = R.REGULY["obligacje"][str(ROK)]["serie"]["TOS"]["pierwsza_proc"]

    def ulga(x: float, razem: bool) -> float:
        w = v["ikze_wplacone"]
        if razem:
            return R.pit_malzonkowie(ROK, max(dochod - w, 0), d2)["wspolnie"] - R.pit_malzonkowie(ROK, max(dochod - w - x, 0), d2)["wspolnie"]
        return R.ulga_ikze(ROK, dochod, w + x)["mniej_podatku"] - R.ulga_ikze(ROK, dochod, w)["mniej_podatku"]

    def policz(zestaw: tuple) -> tuple:
        """Zysk każdego ruchu, gdy robisz je razem i w tej kolejności dzielisz wolną gotówkę."""
        out, reszta = [], wolne

        def dodaj(id_, ruch, zl, rachunek, **x):
            out.append({"id": id_, "ruch": ruch, "zysk_w_12_mies_zl": round(float(zl), 2), "rachunek": rachunek, **x})
        for r in zestaw:
            if r == "ppk":
                m = R.ppk_miesiac(ROK, b, stawka_pit_proc=max(krancowa, 12))
                dodaj(r, "Udział w PPK", 12 * (m["firma"] - m["podatek_od_wplaty_firmy"]) + 490, f"12 × ({_zl(m['firma'])} od firmy − {_zl(m['podatek_od_wplaty_firmy'])} PIT) + 250 zł + 240 zł",
                      wymaga=f"pensja niższa o {_zl(m['nizsza_wyplata'])} miesięcznie; 250 zł tylko wtedy, gdy wpłaty powitalnej jeszcze nie było")
            elif r == "wspolny_pit":
                w = R.pit_malzonkowie(ROK, dochod, d2)
                dodaj(r, "Wspólny PIT", w["zysk"], f"{_zl(w['osobno'])} osobno − {_zl(w['wspolnie'])} razem", wymaga="małżeństwo ze wspólnością majątkową")
            elif r == "refinansowanie":
                o = [R.saldo_kredytu(v["saldo_kredytu"], x, n_rat, 12)["splacone_odsetki"] for x in (v["oprocentowanie_kredytu"], v["oferta_refinansowania_proc"])]
                dodaj(r, "Kredyt z niższym oprocentowaniem", o[0] - o[1] - v["koszt_refinansowania"], f"{_zl(o[0])} − {_zl(o[1])} odsetek w rok − {_zl(v['koszt_refinansowania'])} kosztów")
            elif r == "tanszy_fundusz":
                dodaj(r, "Niższa opłata za fundusz", v["fundusz_kwota"] * (v["fundusz_oplata_proc"] - TANI_ETF) / 100, f"{_zl(v['fundusz_kwota'])} × ({_pr(v['fundusz_oplata_proc'])} − {_pr(TANI_ETF)})",
                      wymaga="przy zysku sprzedaż oznacza podatek 19%")
            else:
                if r == "drogi_dlug":
                    x, st, nazwa = min(reszta, v["drogi_dlug"]), v["drogi_dlug_proc"], "Spłata najdroższego długu"
                elif r == "nadplata":
                    x, st, nazwa = min(reszta, v["saldo_kredytu"]), v["oferta_refinansowania_proc"] if "refinansowanie" in zestaw else v["oprocentowanie_kredytu"], "Nadpłata kredytu"
                elif r == "obligacje":
                    x, st, nazwa = reszta // 100 * 100, 0.81 * tos, "Wolna gotówka w obligacjach TOS"
                else:
                    x = min(reszta, limit_ikze, dochod)
                if r == "ikze":
                    dodaj(r, "Wpłata na IKZE", ulga(x, wspolny_teraz or "wspolny_pit" in zestaw), f"zwrot PIT od {_zl(x)}", gotowka=round(x, 2), wymaga="pieniądze zamrożone do 65. urodzin, przy wypłacie 10% podatku")
                else:
                    dodaj(r, nazwa, x * (st - konto) / 100, f"{_zl(x)} × ({_pr(st)} − {_pr(konto)} z konta)", gotowka=round(x, 2))
                reszta -= x
        return out, reszta
    mozliwe = [r for r, tak in (("ppk", e and _jest(p, "ma_ppk") and not _tak(p, "ma_ppk")), ("wspolny_pit", e and _jest(p, "malzonek_brutto_mies") and _jest(p, "wspolny_pit") and not wspolny_teraz),
                                ("refinansowanie", refi), ("tanszy_fundusz", v["fundusz_kwota"] and v["fundusz_oplata_proc"] > TANI_ETF), ("drogi_dlug", wolne and v["drogi_dlug"]), ("nadplata", wolne and v["saldo_kredytu"]),
                                ("obligacje", wolne >= 100), ("ikze", wolne and dochod and limit_ikze)) if tak]
    wybrane, reszta = [], wolne
    for ile in range(1, 4):     # wszystkie zestawy do 3 ruchów; przy tych samych pieniądzach kolejność ma znaczenie
        for z in permutations(mozliwe, ile):
            w, zost = policz(z)
            if min(x["zysk_w_12_mies_zl"] for x in w) >= 1 and sum(x["zysk_w_12_mies_zl"] for x in w) > sum(x["zysk_w_12_mies_zl"] for x in wybrane) + 0.005:
                wybrane, reszta = w, zost
    wybrane.sort(key=lambda x: -x["zysk_w_12_mies_zl"])
    suma = sum(x["zysk_w_12_mies_zl"] for x in wybrane)
    wynik = {"ruchy": wybrane, "razem_w_12_mies_zl": suma, "poduszka_ktorej_nie_ruszamy": poduszka, "wolna_gotowka": wolne, "zostaje_wolnej_gotowki": reszta, "stawka_pit_proc": krancowa}
    kroki = [_krok("Wolna gotówka", f"{_zl(v['gotowka'])} − 3 × {_zl(v['wydatki_mies'])}", wolne), *[_krok(x["ruch"], x["rachunek"], x["zysk_w_12_mies_zl"]) for x in wybrane], _krok("Razem w 12 miesięcy", "suma ruchów", suma)]
    return _odp7(wynik, suma, kroki, [("pit", "art. 6, 26 ust. 1 pkt 2b i art. 27 ust. 1"), ("ikze", ""), ("ppk", "art. 26, 27, 31 i 32"), ("hipoteczny", "art. 40")],
                 ["To ranking arytmetyczny z podanych kwot, a nie porada. Porównujemy tylko pierwsze 12 miesięcy, więc długi horyzont może zmienić kolejność.",
                  "Sprawdzamy wszystkie zestawy do 3 ruchów i bierzemy ten z największą sumą. Ta sama złotówka nie jest liczona dwa razy. Poduszka to 3 miesiące wydatków.",
                  "Profil nie potrzebuje imienia, nazwiska ani numerów. Nieznane pola odrzucamy, nic nie zapisujemy i nie wysyłamy."], [("Bieżąca oferta obligacji", OFERTA_MF)])


# ================================================================ 71. policz_regule_pl
_LIMITY_REG = {"miesiecy": 1200, "lata": 100, "liczba_rat": 1200, "po": 1200, "po_miesiacu": 1200, "wplata_mies": 1e9, "sztuki": 1e7, "okres": 1200}


def _sprawdz_dane(x, klucz: str = "dane", glebokosc: int = 0):
    if glebokosc > 4:
        raise ValueError("`dane`: za dużo zagnieżdżeń")
    if isinstance(x, dict):
        for k, w in x.items():
            _sprawdz_dane(w, str(k), glebokosc + 1)
    elif isinstance(x, (list, tuple)):
        if len(x) > 2000:
            raise ValueError(f"`{klucz}`: najwyżej 2000 pozycji")
        for w in x:
            _sprawdz_dane(w, "rok" if klucz == "lata" else klucz, glebokosc + 1)
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        if not abs(x) <= _LIMITY_REG.get(klucz, 1e12):
            raise ValueError(f"`{klucz}`: liczba spoza zakresu")
    elif isinstance(x, str) and len(x) > 200:
        raise ValueError(f"`{klucz}`: za długi tekst")


@_z_portalem
def policz_regule_pl(args: dict) -> dict:
    f, d = args.get("funkcja"), args.get("dane")
    if f not in R.FUNKCJE:
        raise ValueError("`funkcja`: " + ", ".join(R.FUNKCJE))
    if not isinstance(d, dict):
        raise ValueError(f"`dane`: obiekt z parametrami funkcji {f}: {_PARAMETRY[f]}")
    _sprawdz_dane(d)
    try:
        w = R.policz(f, d)
        json.dumps(w, allow_nan=False)
    except ValueError as e:
        raise ValueError(f"{f}: {e}") from None
    except (TypeError, KeyError, IndexError, AttributeError, ZeroDivisionError, OverflowError, StopIteration):
        raise ValueError(f"{f}: błędne albo brakujące dane. Parametry: {_PARAMETRY[f]}") from None
    if any(isinstance(x, complex) for x in w.values()):
        raise ValueError(f"{f}: dane poza zakresem")
    glowna = next((float(x) for x in w.values() if isinstance(x, (int, float)) and not isinstance(x, bool)), 0.0)
    m = {"pit": "pit", "ulga_na": "pit", "nierej": "przedsiebiorcy", "etat": "zus", "zus": "zus", "zdrow": "zdrowotna", "firma": "zus", "limity": "ike", "ulga_ikze": "ikze", "wyplata_ikze": "ikze", "zwrot_ikze": "ikze", "zwrot_ike": "ike", "ppk": "ppk", "oki": "oki",
         "kredyt": "hipoteczny", "rekomp": "hipoteczny", "dywid": "pit", "darow": "spadki", "emeryt": "trwanie"}
    akt = next((a for p, a in sorted(m.items(), key=lambda x: -len(x[0])) if f.startswith(p)), "pit")
    return _odp7({"funkcja": f, "dane": d, **{"odpowiedz": w}}, glowna, [_krok(f, ", ".join(f"{k}={json.dumps(x, ensure_ascii=False)[:60]}" for k, x in d.items()) or "bez parametrów", json.dumps(w, ensure_ascii=False)[:300])],
                 [(akt, "")], ["Ta sama funkcja istnieje w Pythonie i TypeScript. Kwoty w złotych, stopy w procentach (4.4 to 4,4%). `wynik_zl` to pierwsza liczba z odpowiedzi.", f"Parametry: {_PARAMETRY[f]}"])


def _parametry() -> dict:
    import inspect
    return {n: ", ".join(str(p) for p in inspect.signature(f).parameters.values()) for n, f in R.FUNKCJE.items()}


_PARAMETRY = _parametry()

# ================================================================ rejestr
_BRUTTO = {"brutto_mies": {**_LICZBA, "description": "Pensja brutto miesięcznie, zł"}, "netto_mies": {**_LICZBA, "description": "Zamiast brutto: pensja na rękę miesięcznie, zł"}}
_MIESZK = {"cena_mieszkania": {**_LICZBA, "description": "zł"}, "czynsz_mies": {**_LICZBA, "description": "Czynsz od najemcy bez mediów, zł"}, "lata": {"type": "integer", "default": 10}, "wklad_wlasny": {**_LICZBA, "default": 20, "description": "%"},
           "oprocentowanie_kredytu": {**_LICZBA, "default": 6.5, "description": "%"}, "okres_kredytu_lat": {"type": "integer", "default": 25}, "pustostan_mies_w_roku": {**_LICZBA, "default": 1},
           "wzrost_cen": {**_LICZBA, "default": 4, "description": "% rocznie"}, "wzrost_czynszu": {**_LICZBA, "default": 4, "description": "% rocznie"}, "stopa_etf": {**_LICZBA, "default": 7, "description": "% rocznie"},
           "inflacja": {**_LICZBA, "default": 3, "description": "%, dla EDO"}, "rynek": {"type": "string", "enum": ["wtorny", "pierwotny"], "default": "wtorny"}, "remont_na_start": {**_LICZBA, "default": 5, "description": "% ceny"},
           "remont_co_5_lat": {**_LICZBA, "default": 2.5, "description": "% wartości"}, "koszty_wlasciciela": {**_LICZBA, "default": 0.5, "description": "% wartości rocznie"}, "koszty_sprzedazy": {**_LICZBA, "default": 2, "description": "%"},
           "konto_etf": {"type": "string", "enum": ["zwykle", "ike"], "default": "zwykle"}}
_TR = {"type": "array", "items": {"type": "object", "required": ["typ", "data", "instrument", "ilosc", "cena"], "properties": {
    "typ": {"type": "string", "enum": ["kupno", "sprzedaz"]}, "data": {"type": "string", "description": "RRRR-MM-DD"}, "instrument": {"type": "string"}, "rachunek": {"type": "string", "description": "Nazwa rachunku, np. A"},
    "ilosc": _LICZBA, "cena": _LICZBA, "kurs": {**_LICZBA, "default": 1}, "prowizja": {**_LICZBA, "default": 0}}}}


def _n(nazwa: str, tytul: str, opis: str, pola: dict, wymagane: list = ()) -> dict:
    return {"name": nazwa, "title": tytul, "description": opis, "inputSchema": {"type": "object", **({"required": list(wymagane)} if wymagane else {}), "properties": pola}}


NARZEDZIA = [
    _n("anatomia_pensji_klin_pl", "Anatomia pensji: ile kosztujesz firmę, a ile dostajesz", "Rozkłada pensję z etatu w 2027 r. na składki firmy, Twoje składki, zdrowotną, PIT w trzech strefach i kwotę na rękę. Podaje klin podatkowy, ile zostaje z kolejnych 100 zł "
       "podwyżki i dzień roku, od którego pracujesz na siebie.", _BRUTTO),
    _n("limit_30_krotnosci_miesiace", "Limit 30-krotności: od którego miesiąca wyższa pensja", "Pokazuje, w którym miesiącu 2027 r. przekroczysz limit składek emerytalnych i rentowych (300 990 zł), pensję na rękę w każdym z 12 miesięcy i ile składek nie zapłacisz. Uwzględnia premię.",
       {**_BRUTTO, "premia": {**_LICZBA, "default": 0, "description": "Jednorazowa premia brutto, zł"}, "miesiac_premii": {"type": "integer", "default": 12}}),
    _n("ryczalt_zdrowotna_klif_2027", "Ryczałt: ile kosztuje złotówka ponad próg zdrowotnej", "Dla firmy na ryczałcie liczy składkę zdrowotną w 2027 r., odległość od progów 60 000 i 300 000 zł, stratę po przekroczeniu progu o złotówkę i przychód, od którego znów masz więcej na rękę.",
       {"przychod_rok": {**_LICZBA, "description": "Przychód roczny bez VAT, zł"}, "stawka_ryczaltu_proc": {**_LICZBA, "default": 12}, "zus": {"type": "string", "enum": ["duzy", "preferencyjny", "start"], "default": "duzy"}}, ["przychod_rok"]),
    _n("dzialalnosc_nierejestrowana_limit_2027", "Działalność nierejestrowana: czy mieścisz się w limicie", "Sprawdza przychody z kolejnych miesięcy z limitem kwartalnym na 2027 r. (225% płacy minimalnej), wskazuje miesiąc przekroczenia i liczy PIT od tego zarobku obok pensji.",
       {"przychody_miesieczne": {"type": "array", "items": _LICZBA, "description": "Od 1 do 12 kwot, od stycznia, zł"}, "koszty_proc": {**_LICZBA, "default": 0, "description": "Koszty jako % przychodu"},
        "inny_dochod_rok": {**_LICZBA, "default": 0, "description": "Dochód z etatu do PIT w roku, zł"}}, ["przychody_miesieczne"]),
    _n("darowizna_spadek_sdz2", "Darowizna i spadek: podatek, SD-Z2 i terminy", "Liczy podatek od darowizny albo spadku według grupy, z kwotami z ostatnich 5 lat, sprawdza zwolnienie dla najbliższej rodziny, podaje formularz i termin oraz koszt błędu (gotówka albo spóźnione zgłoszenie).",
       {"kwota": {**_LICZBA, "description": "zł"}, "od_kogo": {"type": "string", "enum": list(OSOBY_SD), "description": "Kim jest dla Ciebie osoba, od której dostajesz"}, "wczesniej_od_tej_osoby": {**_LICZBA, "default": 0, "description": "Suma z tego roku i 5 poprzednich lat, zł"},
        "forma": {"type": "string", "enum": ["przelew", "gotowka", "rzecz", "notariusz", "spadek"], "default": "przelew"}, "zgloszenie_w_terminie": {"type": "boolean", "default": True}, "data": {"type": "string", "description": "RRRR-MM-DD, żeby policzyć termin"}}, ["kwota", "od_kogo"]),
    _n("ulga_mieszkaniowa_5_lat", "Sprzedaż mieszkania przed 5 latami: podatek i ulga", "Liczy podatek 19% od sprzedaży mieszkania przed upływem 5 lat, część zwolnioną dzięki wydatkom na własne mieszkanie, brakującą kwotę i terminy: 3 lata na wydatki i PIT-39.",
       {"cena_sprzedazy": {**_LICZBA, "description": "zł"}, "koszty_sprzedazy": {**_LICZBA, "default": 0, "description": "Np. pośrednik, zł"}, "cena_zakupu": {**_LICZBA, "description": "zł"}, "koszty_zakupu_i_remontu": {**_LICZBA, "default": 0, "description": "Notariusz, PCC, remont z fakturami, zł"},
        "rok_zakupu": {"type": "integer"}, "rok_sprzedazy": {"type": "integer", "default": ROK}, "wydatki_na_wlasne_mieszkanie": {**_LICZBA, "default": 0, "description": "zł"},
        "odpisy_amortyzacyjne": {**_LICZBA, "default": 0, "description": "Odpisy z czasu najmu, zł"}, "ze_spadku_albo_darowizny": {"type": "boolean", "default": False, "description": "Wtedy cena zakupu to kwota, którą zapłacił spadkodawca"}}, ["cena_sprzedazy", "cena_zakupu", "rok_zakupu"]),
    _n("obligacje_zamiana_starej_serii", "Twoja seria obligacji: trzymać czy zamienić na nową", "Wystarczy kod serii z umowy, np. EDO0332. Narzędzie zna marżę, opłatę i oprocentowanie 453 serii w obiegu, liczy, ile dostaniesz dziś, ile po dotrzymaniu do wykupu i ile po zamianie na nową serię z najwyższą kwotą na końcu.",
       {"seria": {"type": "string", "description": "Np. EDO0332, COI0728"}, "sztuk": {"type": "integer", "default": 100}, "dzien_zakupu": {"type": "integer", "default": 1}, "data_wyceny": {"type": "string", "description": "RRRR-MM-DD, domyślnie 2026-12-23"},
        "inflacja": {**_LICZBA, "default": 3, "description": "Założenie na kolejne lata, %"}, "konto": {"type": "string", "enum": ["zwykle", "ike"], "default": "zwykle"}, "ma_800_plus": {"type": "boolean", "default": False}}, ["seria"]),
    _n("powiat_porownaj_380", "Dwa powiaty obok siebie: pensja, praca, mieszkanie", "Porównuje dowolne 2 z 380 powiatów na danych GUS: mediana pensji, bezrobocie, cena metra, lata pensji potrzebne na mieszkanie i prognoza ludności do 2060 r.",
       {"powiat_a": {"type": "string", "description": "Np. Radom, powiat radomski albo kod TERYT"}, "powiat_b": {"type": "string"}, "metraz_m2": {**_LICZBA, "default": 50}}, ["powiat_a", "powiat_b"]),
    _n("koszt_dziecka_0_18_pl", "Ile kosztuje dziecko do 18 lat", "Liczy wydatki na dziecko od urodzenia do 18 lat na danych GUS, odejmuje 800+, Aktywnego Rodzica i ulgę PIT, dolicza odsetki za dodatkowy pokój w jednym z 17 miast i niższą pensję na urlopie. Wszystko w dzisiejszych cenach.",
       {"ktore": {"type": "string", "enum": ["pierwsze", "drugie"], "default": "pierwsze"}, "miasto": {"type": "string", "default": "Warszawa"}, "opieka": {"type": "string", "enum": ["gmina", "prywatnie", "rodzina", "dom"], "default": "gmina"},
        "oplata_prywatna_mies": {**_LICZBA, "default": 2000, "description": "Prywatny żłobek i przedszkole, zł"}, "styl": {"type": "string", "enum": list(_STYL), "default": "sredni"}, "ulga_na_dziecko": {"type": "boolean", "default": True}, "pokoj_m2": {**_LICZBA, "default": 10},
        "pensja_brutto_na_urlopie": {**_LICZBA, "default": 7600, "description": "Brutto miesięcznie osoby na urlopie, zł"}, "inflacja": {**_LICZBA, "default": 2.5, "description": "%"}}),
    _n("sprawdz_rade_empirycznie", "Popularna rada finansowa sprawdzona na danych", "Szuka podanej rady wśród 50 sprawdzonych na polskich danych i zwraca werdykt (mit, zależy, prawda), udział przypadków, w których zadziałała, tabelę okresów i źródła. Np. „złoto chroni przed inflacją”.",
       {"rada": {"type": "string", "description": "Rada własnymi słowami albo jej id"}}, ["rada"]),
    _n("para_wspolny_pit_i_limity_2027", "Finanse we dwoje: wspólny PIT i podwójne limity", "Porównuje PIT osobno i razem dla dwóch osób (etat, firma, zasiłek macierzyński albo brak dochodu), podaje wspólne limity IKE, IKZE i OKI na 2027 r. oraz ulgę przy pełnych wpłatach na IKZE.",
       {"a_zrodlo": {"type": "string", "enum": list(_ZR_PARA), "default": "etat"}, "a_kwota_mies": {**_LICZBA, "description": "Etat i zasiłek: brutto; firma: przychód minus koszty, zł"}, "b_zrodlo": {"type": "string", "enum": list(_ZR_PARA), "default": "etat"}, "b_kwota_mies": {**_LICZBA, "default": 0}}, ["a_kwota_mies"]),
    _n("cfo_tlh_multi_broker_fifo", "Straty u kilku maklerów: ile podatku mniej w tym roku", "Liczy PIT-38 metodą FIFO osobno na każdym rachunku, szuka pozycji ze stratą i podaje, ile sztuk sprzedać przed końcem roku, żeby obniżyć podatek od już zrealizowanych zysków.",
       {"transakcje": _TR, "ceny_teraz": {"type": "array", "items": {"type": "object", "required": ["instrument", "cena"], "properties": {"instrument": {"type": "string"}, "cena": _LICZBA, "kurs": {**_LICZBA, "default": 1}}}},
        "straty_lat_ubieglych": {"type": "array", "items": {"type": "object", "required": ["rok", "kwota"], "properties": {"rok": {"type": "integer"}, "kwota": _LICZBA, "odliczono_dotad": {**_LICZBA, "default": 0}, "jednorazowo": {"type": "boolean", "default": False}}}},
        "rok_podatkowy": {"type": "integer", "default": ROK}, "prowizja_sprzedazy_proc": {**_LICZBA, "default": 0}}, ["transakcje", "ceny_teraz"]),
    _n("cfo_nieruchomosc_wynajem_vs_etf", "Mieszkanie na wynajem: XIRR i ROE obok ETF i EDO", "Liczy roczny zwrot z własnej gotówki (XIRR) i zwrot na kapitale po latach (ROE) dla mieszkania na kredyt, z ryczałtem 8,5% i 12,5%, pustostanem i remontami, obok ETF-u i obligacji EDO przy tych samych wpłatach.", _MIESZK, ["cena_mieszkania", "czynsz_mies"]),
    _n("cfo_kalendarz_plynnosci_12m", "Kalendarz gotówki na 12 miesięcy", "Rozpisuje stan konta na 12 miesięcy z pensją, wydatkami i jednorazowymi zdarzeniami, znajduje najsłabszy miesiąc i podaje, ile odkładać już teraz, żeby nie zejść poniżej minimum.",
       {"gotowka_na_start": {**_LICZBA, "description": "zł"}, "dochod_mies": {**_LICZBA, "description": "Na rękę, zł"}, "wydatki_mies": {**_LICZBA, "description": "zł"}, "najmniej_na_koncie": {**_LICZBA, "default": 0}, "miesiac_startu": {"type": "integer", "default": 1},
        "zdarzenia": {"type": "array", "items": {"type": "object", "required": ["miesiac", "kwota"], "properties": {"miesiac": {"type": "integer"}, "kwota": {**_LICZBA, "description": "Minus = wydatek"}, "opis": {"type": "string"}}}}}, ["gotowka_na_start", "dochod_mies", "wydatki_mies"]),
    _n("cfo_stress_test_rodziny", "Test odporności domowego budżetu: 0-100", "Sprawdza domowy budżet w 4 kryzysach: utrata większej pensji na 6 miesięcy, długa choroba, wyższe stopy kredytu i drożyzna. Zwraca wynik 0-100, na ile miesięcy starczy zapasu i ile brakuje w najgorszym przypadku.",
       {"dochod_1_na_reke": {**_LICZBA, "description": "zł miesięcznie"}, "dochod_2_na_reke": {**_LICZBA, "default": 0}, "wydatki_mies_bez_rat": {**_LICZBA, "description": "zł"}, "poduszka": {**_LICZBA, "default": 0}, "akcje_i_etf": {**_LICZBA, "default": 0}, "saldo_kredytu": {**_LICZBA, "default": 0},
        "oprocentowanie_kredytu": {**_LICZBA, "default": 6.5}, "lat_do_konca_kredytu": {"type": "integer", "default": 25}, "inne_raty_mies": {**_LICZBA, "default": 0}, "wzrost_stop_pp": {**_LICZBA, "default": 3}, "spadek_akcji_proc": {**_LICZBA, "default": 50}}, ["dochod_1_na_reke", "wydatki_mies_bez_rat"]),
    _n("cfo_kolejnosc_wyplat_emerytura", "Emerytura: 4 kolejności wypłat i późniejszy ZUS", "Porównuje 4 kolejności wypłat ze zwykłego konta, OKI, IKZE i IKE rok po roku do 90 lat, z emeryturą z ZUS policzoną z kapitału i tablicy GUS, i sprawdza, co daje emerytura z ZUS o 2 i 5 lat później.",
       {"zwykle": {**_LICZBA, "default": 0, "description": "Zwykłe konto, zł"}, "zwykle_wplacone": {**_LICZBA, "description": "Ile z tego to wpłaty, zł"}, "oki": {**_LICZBA, "default": 0}, "ikze": {**_LICZBA, "default": 0}, "ike": {**_LICZBA, "default": 0}, "wyplata_mies": {**_LICZBA, "description": "Ile chcesz na rękę, w cenach z dziś, zł"},
        "wiek": {"type": "integer", "default": 60}, "kapital_w_zus": {**_LICZBA, "default": 0, "description": "Konto i subkonto w ZUS razem, zł"}, "wiek_emerytury_zus": {"type": "integer", "default": 65}, "stopa_zwrotu": {**_LICZBA, "default": 5}, "inflacja": {**_LICZBA, "default": 2.5},
        "aktywa_oki": {"type": "string", "enum": list(_ZWOLNIENIE_OKI), "default": "akcje_i_etf_z_gpw"}}, ["wyplata_mies"]),
    _n("cfo_czy_stac_mnie", "Czy stać Cię na duży zakup", "Sprawdza zakup bez ruszania poduszki: ile brakuje, ile miesięcy odkładać, ile naprawdę kosztują raty (RRSO) i ile ta kwota byłaby warta na emeryturze.",
       {"cena": {**_LICZBA, "description": "zł"}, "gotowka": {**_LICZBA, "default": 0}, "dochod_na_reke_mies": {**_LICZBA, "description": "zł"}, "wydatki_mies": {**_LICZBA, "description": "zł"}, "poduszka_miesiecy": {**_LICZBA, "default": 3}, "rata": {**_LICZBA, "default": 0}, "liczba_rat": {"type": "integer", "default": 0},
        "lat_do_emerytury": {"type": "integer", "default": 20}, "zwrot_realny_proc": {**_LICZBA, "default": 4, "description": "Ponad inflację, %"}}, ["cena", "dochod_na_reke_mies", "wydatki_mies"]),
    _n("cfo_optymalizuj_3_ruchy", "3 ruchy, które dają najwięcej złotych w rok", "Z anonimowego profilu (pensja, gotówka, długi, kredyt, fundusze) liczy wszystkie możliwe ruchy: PPK, IKZE, wspólny PIT, spłata długu, nadpłata, refinansowanie, tańszy fundusz, obligacje. Zwraca 3 z największym zyskiem w 12 miesięcy, bez liczenia tej samej gotówki dwa razy.",
       {"profil": {"type": "object", "description": "Bez danych osobowych. Pola: " + ", ".join(_PROFIL) + ", ma_ppk, wspolny_pit", "properties": {**{k: _LICZBA for k in _PROFIL}, "ma_ppk": {"type": "boolean"}, "wspolny_pit": {"type": "boolean"}}}}, ["profil"]),
    _n("policz_regule_pl", "Dowolna reguła podatkowa, ZUS, kredytu i obligacji", "Uruchamia jedną z 84 funkcji pakietu polskich reguł finansowych 2020-2027: PIT, składki, IKE, IKZE, PPK, OKI, obligacje, kredyt, PIT-38, dywidendy, RRSO, darowizny. Podaj nazwę funkcji i jej parametry.",
       {"funkcja": {"type": "string", "enum": list(R.FUNKCJE)}, "dane": {"type": "object", "description": "Parametry funkcji, np. dla etat_rok: {\"rok\": 2027, \"brutto_mies\": 9000}"}}, ["funkcja", "dane"]),
]
FUNKCJE = {n["name"]: globals()[n["name"]] for n in NARZEDZIA}
SCIEZKI_PORTALU = {
    "anatomia_pensji_klin_pl": "anatomia-pensji", "limit_30_krotnosci_miesiace": "kalkulator-uop-vs-jdg-2027?tryb=mapa", "ryczalt_zdrowotna_klif_2027": "kalkulator-uop-vs-jdg-2027",
    "dzialalnosc_nierejestrowana_limit_2027": "kalkulator-uop-vs-jdg-2027", "darowizna_spadek_sdz2": "spadek-i-darowizna", "ulga_mieszkaniowa_5_lat": "mieszkanie-na-wynajem-vs-edo-i-etf-polska",
    "obligacje_zamiana_starej_serii": "zrywanie-obligacji-edo-tos-kiedy-sie-oplaca", "powiat_porownaj_380": "mapa-polski-powiaty", "koszt_dziecka_0_18_pl": "koszt-dziecka-polska", "sprawdz_rade_empirycznie": "sprawdzam",
    "para_wspolny_pit_i_limity_2027": "finanse-w-parze", "cfo_tlh_multi_broker_fifo": "pit-38-etf-fifo-dywidendy", "cfo_nieruchomosc_wynajem_vs_etf": "mieszkanie-na-wynajem-vs-edo-i-etf-polska",
    "cfo_kalendarz_plynnosci_12m": "poduszka-finansowa", "cfo_stress_test_rodziny": "poduszka-finansowa", "cfo_kolejnosc_wyplat_emerytura": "poduszka-gotowkowa-a-emerytura-sekwencja-stop", "cfo_czy_stac_mnie": "ile-godzin-pracy",
    "cfo_optymalizuj_3_ruchy": "rentgen-2027", "policz_regule_pl": "benchmark-ai"}
