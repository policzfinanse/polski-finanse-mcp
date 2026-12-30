"""Narzędzia v14 (127-128): odsetki za zwłokę w podatkach i ZUS, terminy podatkowe, ZUS i obligacji w 2027 roku.

Odsetki i przesuwanie dni liczy pakiet reguł 5.6 (`odsetki_za_zwloke`, `stawka_za_zwloke`, `termin_podatkowy`), terminy są w dane/terminy_2027.json.
Teksty dla człowieka: szkic przed redakcją.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from . import reguly as R
from .narzedzia import _LICZBA, _calkowita, _data, _jest, _liczba, _tak, _wybor, _z_portalem
from .narzedzia_v7 import ROK, _krok, _n, _odp7, _zl

STATUS_OPISU = "szkic przed redakcją"
_D = json.loads((Path(__file__).with_name("dane") / "terminy_2027.json").read_text(encoding="utf-8"))
STAWKI = ("zwykla", "obnizona", "podwyzszona")
_ELI = "https://api.sejm.gov.pl/eli/acts/{}/text.pdf"
ODSETKI_ZR = [("Rozporządzenie w sprawie naliczania odsetek za zwłokę (Dz.U. 2021 poz. 703)", _ELI.format("DU/2021/703")), ("Stopa lombardowa NBP", "https://static.nbp.pl/dane/stopy/stopy_procentowe_archiwum.xml")]
SUS = ("Ustawa o systemie ubezpieczeń społecznych (Dz.U. 2026 poz. 1474)", _ELI.format("DU/2026/1474"))


def _dzien(args: dict, klucz: str) -> date:
    d = _data(args, klucz)
    if not 2020 <= d.year <= 2035:
        raise ValueError(f"`{klucz}`: lata 2020-2035")
    return d


# ================================================================ 127. odsetki za zwłokę
@_z_portalem
def odsetki_za_zwloke_pl(args: dict) -> dict:
    kwota, zus = _liczba(args, "kwota", minimum=0, maksimum=1e9), _tak(args, "skladka_zus")
    termin, zaplata = _dzien(args, "termin"), _dzien(args, "dzien_zaplaty")
    stawka = _wybor(args, "stawka", STAWKI) if _jest(args, "stawka") else "zwykla"
    if zus and stawka != "zwykla":
        raise ValueError("w ZUS jest tylko zwykła stawka")
    w = R.odsetki_za_zwloke(kwota, termin.isoformat(), zaplata.isoformat(), stawka, zus)
    proc = R.stawka_za_zwloke(zaplata.isoformat())[f"{stawka}_proc"]
    wynik = {"odsetki": w["odsetki"], "razem_do_zaplaty": w["razem"], "dni_zwloki": w["dni"], "prawdziwy_ostatni_dzien": w["ostatni_dzien"], "odsetki_przed_zaokragleniem": w["wyliczone"], "bez_odsetek_do": w["bez_odsetek_do"], "stawka_w_dniu_zaplaty_proc": proc, "status_opisu": STATUS_OPISU}
    kroki = [_krok("Ostatni dzień bez odsetek", "termin z ustawy, a gdy to sobota albo święto, następny dzień roboczy", w["ostatni_dzien"]), _krok("Dni zwłoki", "od następnego dnia do dnia zapłaty włącznie", f"{w['dni']} dni" if w["dni"] != 1 else "1 dzień"),
             _krok("Odsetki przed zaokrągleniem", "kwota razy dni razy stawka, dzielone przez 365; każda zmiana stawki liczona osobno", w["wyliczone"]), _krok("Odsetki do zapłaty", f"do pełnych złotych, a do {_zl(w['bez_odsetek_do'])} nie ma ich wcale", w["odsetki"])]
    uwagi = []
    if w["dni"] and not w["odsetki"]:
        uwagi.append("Odsetki są tak małe, że się ich nie nalicza. Sam podatek albo składkę i tak trzeba zapłacić.")
    if zaplata > date.fromisoformat(_D["data_weryfikacji"]):
        uwagi.append("Na przyszłe dni przyjmujemy dzisiejszą stopę NBP. Gdy Rada Polityki Pieniężnej ją zmieni, odsetki też się zmienią.")
    if stawka == "zwykla" and not zus:
        uwagi.append("Jeśli sam poprawisz zeznanie w 6 miesięcy od terminu jego złożenia i dopłacisz w 7 dni od korekty, stawka spada o połowę: `stawka`: obnizona.")
    if zus:
        uwagi.append("Każdą składkę po terminie licz osobno, bo każda ma inną liczbę dni.")
    akty = [("ordynacja", "art. 12 § 5, 53-56b i 63 § 1" if not zus else "art. 53, 56 i 63 § 1")]
    return _odp7(wynik, w["odsetki"], kroki, akty, uwagi, ([(SUS[0] + ", art. 23", SUS[1])] if zus else []) + ODSETKI_ZR)


# ================================================================ 128. terminy w 2027 roku
DLA = ("kazdy", "firma", "mieszkanie", "obligacje")
_NAZWA_DLA = {"kazdy": "każdy", "firma": "firma", "mieszkanie": "właściciel mieszkania"}


@_z_portalem
def terminy_finansowe_2027_pl(args: dict) -> dict:
    if _jest(args, "dzien_z_ustawy"):
        d = _dzien(args, "dzien_z_ustawy")
        w = R.termin_podatkowy(d.isoformat())
        swieto = next((x["nazwa"] for x in R.dni_wolne(d.year)["dni"] if x["dzien"] == d.isoformat()), None)
        powod = swieto or ("sobota" if d.weekday() == 5 else "niedziela" if d.weekday() == 6 else "zwykły dzień roboczy")
        return _odp7({"ostatni_dzien": w["ostatni_dzien"], "dni_pozniej": w["przesuniety_o_dni"], "powod": powod, "status_opisu": STATUS_OPISU}, 0, [_krok("Dzień z ustawy", powod, d.isoformat()), _krok("Prawdziwy ostatni dzień", "pierwszy dzień roboczy", w["ostatni_dzien"])],
                     [("ordynacja", "art. 12 § 5")], ["Tak działają terminy w urzędzie skarbowym i ZUS. Limitu wpłat na IKE, IKZE i OKI na koniec roku to nie przesuwa."])
    dla = _wybor(args, "dla", DLA) if _jest(args, "dla") else "kazdy"
    mies = _calkowita(args, "miesiac", minimum=1, maksimum=12) if _jest(args, "miesiac") else None
    if dla == "obligacje":
        lista = [x for x in _D["obligacje"]["miesiace"] if mies is None or int(x["miesiac"][5:]) == mies]
        return _odp7({"obligacje": lista, "ile": len(lista), "status_opisu": STATUS_OPISU}, 0, [_krok(f"Sprzedaż {x['miesiac']}", "od pierwszego do ostatniego dnia miesiąca", x["sprzedaz_do"]) for x in lista], [], [_D["obligacje"]["uwaga"]], [("Ministerstwo Finansów, obligacje skarbowe", u) for u in _D["obligacje"]["zrodla"]]) | {"podstawa_prawna": ["Oferta Ministerstwa Finansów, bez osobnego przepisu."]}
    od = _dzien(args, "od_dnia").isoformat() if _jest(args, "od_dnia") else f"{ROK}-01-01"
    lista = [x for x in _D["terminy"] if x["dla"] == _NAZWA_DLA[dla] and x["ostatni_dzien"] >= od and (mies is None or int(x["ostatni_dzien"][5:7]) == mies)]
    terminy = [{"ostatni_dzien": x["ostatni_dzien"], "co": x["nazwa"], **({"za": x["za_okres"]} if x["za_okres"] else {}), **({"w_ustawie": x["ustawowy_dzien"]} if x["ustawowy_dzien"] != x["ostatni_dzien"] else {}), "przepis": f"{x['podstawa'][0][0]}, {x['podstawa'][0][1]}", **({"uwaga": x["uwaga"]} if x["uwaga"] else {})} for x in lista]
    zrodla = list(dict.fromkeys((p[0], p[2]) for x in lista for p in x["podstawa"] + (_D["przesuniecia"][x["przesuniecie"]] if x["ustawowy_dzien"] != x["ostatni_dzien"] else [])))
    uwagi = [] if terminy else ["W tym czasie nie ma żadnego terminu z tej listy."]
    if dla == "firma":
        uwagi.append("Lista jest dla jednoosobowej firmy. Spółka z o.o. płaci ZUS do 15. dnia miesiąca.")
    przepisy = list(dict.fromkeys(x["przepis"] for x in terminy))
    d = _odp7({"terminy": terminy, "ile": len(terminy), "status_opisu": STATUS_OPISU}, 0, [_krok(x["co"], x["przepis"], x["ostatni_dzien"]) for x in terminy], [] if terminy else [("ordynacja", "art. 12 § 5")], uwagi, zrodla)
    return d | {"podstawa_prawna": przepisy or d["podstawa_prawna"]}


_DZIEN = {"type": "string", "description": "RRRR-MM-DD"}
NARZEDZIA = [
    _n("odsetki_za_zwloke_pl", "Odsetki za podatek albo ZUS po terminie", "Liczy odsetki za zwłokę od podatku albo składki ZUS zapłaconej po terminie: dni, zmiany stawki po drodze, zaokrąglenie do złotych i kwotę, do której odsetek nie ma.",
       {"kwota": {**_LICZBA, "description": "Niezapłacona kwota, zł"}, "termin": {"type": "string", "description": "Ostatni dzień z ustawy, RRRR-MM-DD. Sobota i święto przesuwają go same"}, "dzien_zaplaty": _DZIEN,
        "stawka": {"type": "string", "enum": list(STAWKI), "default": "zwykla", "description": "obnizona: własna korekta w 6 miesięcy i dopłata w 7 dni, podwyzszona: VAT albo akcyza po kontroli"}, "skladka_zus": {"type": "boolean", "default": False, "description": "Czy to składka ZUS, a nie podatek"}}, ["kwota", "termin", "dzien_zaplaty"]),
    _n("terminy_finansowe_2027_pl", "Terminy PIT, ZUS, VAT, IKE i obligacji w 2027 roku", "Podaje prawdziwe ostatnie dni w 2027 roku, po przesunięciu z soboty albo święta, razem z przepisem. Sprawdzi też, kiedy wypada termin z podanego dnia.",
       {"dla": {"type": "string", "enum": list(DLA), "default": "kazdy", "description": "kazdy: PIT, IKE i IKZE, firma: ZUS, zaliczki i VAT, mieszkanie: podatek od nieruchomości, obligacje: sprzedaż i zamiana"}, "miesiac": {"type": "integer", "minimum": 1, "maximum": 12, "description": "Tylko ten miesiąc"},
        "od_dnia": {"type": "string", "description": "Tylko terminy od tego dnia, RRRR-MM-DD"}, "dzien_z_ustawy": {"type": "string", "description": "Dowolny dzień, RRRR-MM-DD: odpowiedzią będzie prawdziwy ostatni dzień"}}, []),
]
FUNKCJE = {n["name"]: globals()[n["name"]] for n in NARZEDZIA}
SCIEZKI_PORTALU = {"odsetki_za_zwloke_pl": "kalkulator-uop-vs-jdg-2027", "terminy_finansowe_2027_pl": "kalkulator-uop-vs-jdg-2027"}
