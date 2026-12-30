"""Porównanie 8 detalicznych obligacji skarbowych (OTS, ROR, DOR, TOS, COI, EDO, ROS, ROD) i lokaty.

Zasady z listów emisyjnych Ministra Finansów i Gospodarki na styczeń 2027 (nr 144/2026 do 151/2026). Parametry ofert: dane/obligacje_mf_2027_01.json (gov.pl/finanse, bieżąca oferta, odczyt 30.12.2026).

Symulacja miesiąc po miesiącu na sztukach po 100 zł:
- Odsetki i należność z jednej obligacji są zaokrąglane do grosza (załączniki do listów), dopiero potem mnożone przez
  liczbę sztuk. W obligacjach z kapitalizacją zaokrągla się wartość przy wykupie, a nie każdy rok.
- OTS: 0,49 zł odsetek z jednej obligacji przy wykupie po 3 mies. (kwota z listu); przedterminowo bez opłaty i bez odsetek (zwrot 100 zł).
- ROR, DOR: odsetki co miesiąc (wypłacane, nie reinwestowane). Stopa z oferty obowiązuje tylko w 1. miesiącu, od 2.
  jest to stopa referencyjna NBP + marża (`stopa_ref`, ZAŁOŻENIE: bez zmian przez cały okres). Opłata za wcześniejszy wykup w 2. i dalszych
  okresach w pełnej wysokości, także z kapitału.
- TOS, EDO, ROS, ROD: kapitalizacja roczna, wypłata przy wykupie; opłata najwyżej do wysokości narosłych odsetek.
- COI: odsetki co rok (wypłacane), opłata w 1. roku do wysokości odsetek, później w pełnej wysokości.
- Od 2. okresu obligacje indeksowane: max(inflacja, 0) + marża (inflacja = prognoza użytkownika, stała).
- Po wykupie w terminie pieniądze idą w nową serię tej samej obligacji na tych samych warunkach (pełne sztuki).
- Zwykłe konto: Belka 19% od odsetek minus opłata, przy każdej wypłacie. IKE: 0%. OKI: zwolnienie do 25 000 zł
  średniej wartości (art. 26 ust. 1 pkt 1 lit. b); od nadwyżki w 1. roku (2027) 0,85% (art. 43), od 2. roku (2028+)
  19% × stopa ref. NBP z 31.10, w dół do 0,01 pp (art. 25 ust. 1; przy ZAŁOŻENIU 3,75% daje 0,71%, parametr
  `stopa_ref`). Średnią przybliżamy wartością na koniec każdego roku, podatek płacisz z innych pieniędzy.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from .oki import BELKA, LIMIT_OSZCZ as LIMIT_OKI_OSZCZ, STOPA_REF_31_10_2026, stawka  # stałe prawne: tylko w oki.py

NOMINAL = 100.0



def najnowsza_oferta(folder: Path) -> Path:
    """Plik z najpóźniejszym miesiącem w nazwie. Nowa oferta MF to jeden nowy plik `obligacje_mf_RRRR_MM.json`, bez zmian w kodzie.

    Wybór nie zależy od zegara komputera, więc to samo wydanie serwera zawsze liczy tak samo."""
    return max(folder.glob("obligacje_mf_[0-9][0-9][0-9][0-9]_[0-9][0-9].json"), key=lambda p: p.name)


_PLIK = najnowsza_oferta(Path(__file__).resolve().parent / "dane")
DANE = json.loads(_PLIK.read_text(encoding="utf-8"))
OBLIGACJE = DANE["obligacje"]
OFERTA = {"miesiac": DANE["miesiacOferty"], "pobrano": DANE["pobrano"], "zrodlo": DANE["zrodlo"]}
KODY = tuple(o["kod"] for o in OBLIGACJE)
KONTA = ("zwykle", "oki", "ike")


def obligacja(kod: str) -> dict:
    for o in OBLIGACJE:
        if o["kod"] == kod.upper():
            return o
    raise ValueError(f"nieznana obligacja: {kod} (znane: {', '.join(KODY)})")


def stawka_oki(rok: int, stopa_ref: float = STOPA_REF_31_10_2026) -> float:
    """Stawka OKI w roku horyzontu nr `rok` (0 = pierwszy rok, czyli 2027)."""
    return stawka(2027 + max(0, rok), stopa_ref)


def do_grosza(x: float) -> float:
    """Dwa miejsca po przecinku, połówki w górę: tak wychodzą odsetki w tabelach MF (4,50% / 12 = 0,375 → 0,38 zł)."""
    return math.floor(x * 100 + 0.5 + 1e-7) / 100


def pelne_sztuki(kwota: float) -> int:
    """Ile obligacji po 100 zł. Po latach dodawania 242 000 zł bywa w pamięci 241 999,99999999997 zł i bez zapasu przepadałaby jedna sztuka."""
    return math.floor(kwota / NOMINAL + 1e-7)


def stopa_okresu(o: dict, p: int, inflacja: float, stopa_ref: float = STOPA_REF_31_10_2026) -> float:
    """Oprocentowanie roczne w okresie odsetkowym p (0 = pierwszy); ROR i DOR: okres to miesiąc."""
    if p == 0 or o["typ"] == "staly":
        return o["pierwsza"]
    return max(stopa_ref if o["typ"] == "zmienny" else inflacja, 0.0) + (o["marza"] or 0.0)


def symuluj_obligacje(o: dict, kwota: float, miesiecy: int, inflacja: float, konto: str,
                      stopa_ref: float = STOPA_REF_31_10_2026) -> dict:
    if konto not in KONTA:
        raise ValueError(f"konto musi być jednym z {KONTA}")
    zwykle = konto == "zwykle"

    def tax(dochod):
        return BELKA * max(0.0, dochod) if zwykle else 0.0

    n = pelne_sztuki(kwota)
    gotowka = kwota - n * NOMINAL
    V = NOMINAL
    k = 0
    podatek = oplaty = podatek_oki = 0.0
    przedterminowo = False
    okres = o["okresMies"]

    def wartosc_sztuki():
        p = k // 12
        if o["kod"] == "OTS":
            return NOMINAL + do_grosza(o["odsetkiWykup"] * k / o["miesiecy"])
        if okres == 1:
            return NOMINAL
        r = stopa_okresu(o, p, inflacja)
        czesc = (k % 12) / 12
        return do_grosza((V if o["kapitalizacja"] else NOMINAL) * (1 + r * czesc))

    def oki_rok(rok):
        nonlocal podatek_oki
        if konto != "oki":
            return
        wartosc = n * wartosc_sztuki() + gotowka
        podatek_oki += stawka_oki(rok, stopa_ref) * max(0.0, wartosc - LIMIT_OKI_OSZCZ)

    for t in range(1, miesiecy + 1):
        k += 1
        p = (k - 1) // okres
        r = stopa_okresu(o, p, inflacja, stopa_ref)
        if okres == 1:
            kupon = n * do_grosza(NOMINAL * r / 12)
            pod = tax(kupon)
            podatek += pod
            gotowka += kupon - pod
        elif okres == 12 and k % 12 == 0:
            if o["kapitalizacja"]:
                V *= 1 + r
            else:
                kupon = n * do_grosza(NOMINAL * r)
                pod = tax(kupon)
                podatek += pod
                gotowka += kupon - pod
        if k == o["miesiecy"]:
            odsetki = 0.0
            if o["kod"] == "OTS":
                odsetki = n * o["odsetkiWykup"]
            elif o["kapitalizacja"]:
                odsetki = n * (do_grosza(V) - NOMINAL)
            pod = tax(odsetki)
            podatek += pod
            gotowka += n * NOMINAL + odsetki - pod
            n, V, k = 0, NOMINAL, 0
            if t % 12 == 0:
                oki_rok(t // 12 - 1)
            if t < miesiecy:
                n = pelne_sztuki(gotowka)
                gotowka -= n * NOMINAL
            continue
        if t % 12 == 0:
            oki_rok(t // 12 - 1)

    if k > 0 and n > 0:
        przedterminowo = True
        if o["oplataTryb"] == "brak":
            narosle = oplata = 0.0
        else:
            narosle = wartosc_sztuki() - NOMINAL
            w_pierwszym = k < okres
            if o["oplataTryb"] == "odsetki":
                oplata = min(o["oplata"], narosle)
            else:
                oplata = min(o["oplata"], narosle) if w_pierwszym else o["oplata"]
        dochod = n * (narosle - oplata)
        pod = tax(dochod)
        podatek += pod
        oplaty += n * oplata
        gotowka += n * (NOMINAL + narosle - oplata) - pod
        n = 0
    if konto == "oki" and miesiecy % 12 != 0:
        podatek_oki += (stawka_oki(miesiecy // 12, stopa_ref) * max(0.0, gotowka - LIMIT_OKI_OSZCZ)
                        * ((miesiecy % 12) / 12))
    koniec = gotowka - podatek_oki
    podatek += podatek_oki
    lata = miesiecy / 12
    return {
        "kod": o["kod"], "nazwa": o["nazwa"], "konto": konto, "koniec": koniec, "zysk": koniec - kwota,
        "podatek": podatek, "oplaty_wykupu": oplaty, "przedterminowo": przedterminowo,
        "rocznie": (koniec / kwota) ** (1 / lata) - 1 if kwota > 0 else 0.0,
        "realnie": koniec / (1 + inflacja) ** lata, "tylko_800_plus": o["tylko800"],
    }


def symuluj_lokate(stopa: float, kwota: float, miesiecy: int, inflacja: float, konto: str,
                   stopa_ref: float = STOPA_REF_31_10_2026) -> dict:
    """Lokata odnawiana co rok (kapitalizacja roczna, Belka przy każdej); ostatni niepełny rok proporcjonalnie."""
    zwykle = konto == "zwykle"
    v, podatek, podatek_oki = kwota, 0.0, 0.0
    pelne, reszta = divmod(miesiecy, 12)

    def rok(nr, ulamek):
        nonlocal v, podatek, podatek_oki
        ods = v * stopa * ulamek
        pod = BELKA * ods if zwykle else 0.0
        podatek += pod
        v += ods - pod
        if konto == "oki":
            podatek_oki += stawka_oki(nr, stopa_ref) * max(0.0, v - LIMIT_OKI_OSZCZ) * ulamek

    for i in range(pelne):
        rok(i, 1)
    if reszta:
        rok(pelne, reszta / 12)
    koniec = v - podatek_oki
    lata = miesiecy / 12
    return {"kod": "LOKATA", "nazwa": "lokata", "konto": konto, "koniec": koniec, "zysk": koniec - kwota,
            "podatek": podatek + podatek_oki, "oplaty_wykupu": 0.0, "przedterminowo": False,
            "rocznie": (koniec / kwota) ** (1 / lata) - 1 if kwota > 0 else 0.0,
            "realnie": koniec / (1 + inflacja) ** lata, "tylko_800_plus": False}


def ranking(kwota: float, miesiecy: int, inflacja: float, konto: str, lokata: float | None = None,
            stopa_ref: float = STOPA_REF_31_10_2026) -> list:
    lista = [symuluj_obligacje(o, kwota, miesiecy, inflacja, konto, stopa_ref) for o in OBLIGACJE]
    if lokata is not None and lokata > 0:
        lista.append(symuluj_lokate(lokata, kwota, miesiecy, inflacja, konto, stopa_ref))
    return sorted(lista, key=lambda x: -x["koniec"])
