"""Narzędzie v11.6 (118): cały PIT z etatu za 2027 rok, gdy pasuje kilka ulg naraz.

Kolejność ma znaczenie: najpierw przychód bez podatku do 85 528 zł, potem IKZE i ocieplenie domu od dochodu, na końcu ulga na dzieci od podatku.
Liczy pakiet reguł (`pit_etat_z_ulgami`), tu jest tylko sprawdzenie danych i opis kroków.
Teksty dla człowieka: szkic przed redakcją.
"""
from __future__ import annotations

from . import reguly as R
from .narzedzia import _LICZBA, _calkowita, _jest, _liczba, _tak, _wybor, _z_portalem
from .narzedzia_v7 import ROK, _krok, _n, _odp7, _zl

STATUS_OPISU = "szkic przed redakcją"
PIT0 = {"brak": None, "mlodzi": "młodzi do 26 lat", "powrot": "powrót z zagranicy", "rodzina": "rodzina z co najmniej czworgiem dzieci", "senior": "praca po osiągnięciu wieku emerytalnego bez pobierania emerytury"}


@_z_portalem
def pit_z_ulgami_2027(args: dict) -> dict:
    b = _liczba(args, "brutto_mies", minimum=100, maksimum=1e6)
    pit0 = _wybor(args, "przychod_bez_podatku", tuple(PIT0), "brak")
    dzieci = _calkowita(args, "dzieci", 0, minimum=0, maksimum=15)
    ikze = _liczba(args, "wplata_ikze", 0, minimum=0, maksimum=1e6)
    termo = _liczba(args, "ocieplenie_domu", 0, minimum=0, maksimum=1e7)
    para = _tak(args, "z_malzonkiem", True)
    if not para and (_jest(args, "dochod_malzonka") or _jest(args, "skladki_malzonka")):
        raise ValueError("`dochod_malzonka` i `skladki_malzonka` mają sens tylko z `z_malzonkiem` = true")
    dm, sm = _liczba(args, "dochod_malzonka", 0, minimum=0, maksimum=1e8), _liczba(args, "skladki_malzonka", 0, minimum=0, maksimum=1e7)
    w = R.pit_etat_z_ulgami(ROK, b, None if pit0 == "brak" else pit0, dzieci, ikze, termo, para, dm, sm)
    limit = R.limit_pit0(ROK, 12 * b) if pit0 != "brak" else {"zwolnione": 0.0}
    kroki = [_krok("PIT bez żadnej ulgi", f"12 pensji po {_zl(b)} brutto", w["pit_bez_ulg"]), _krok("Przychód bez podatku", PIT0[pit0] or "bez tej ulgi", limit["zwolnione"]), _krok("Dochód do PIT", "po składkach i kosztach pracy", w["dochod"]),
             _krok("Odliczenia od dochodu", "IKZE i ocieplenie domu", w["ikze_odliczone"] + w["termo_odliczone"]), _krok("Ulga na dzieci", "od podatku i jako zwrot", w["dzieci_od_podatku"] + w["dzieci_zwrot"]), _krok("Podatek do zapłaty", "po wszystkich ulgach", w["podatek"])]
    uwagi = ["Rozliczenie osobno, a nie wspólnie z małżonkiem. `wynik_zl` to kwota, o którą wszystkie ulgi razem poprawiają Twój wynik.", "Ulgi dla młodych, na powrót, 4+ i dla seniorów mają jeden wspólny limit 85 528 zł."]
    if w["dzieci_przepada"] > 0:
        uwagi.append(f"Z ulgi na dzieci przepada {_zl(w['dzieci_przepada'])}, bo podatek i składki są za małe. Małżonek może odliczyć tę część u siebie.")
    if w["termo_na_kolejne_lata"] > 0:
        uwagi.append(f"{_zl(w['termo_na_kolejne_lata'])} wydatków na ocieplenie odliczysz w następnych latach, najdalej 6 lat od końca roku pierwszego wydatku.")
    if dzieci == 1:
        uwagi.append("Przy jednym dziecku ulga zależy od dochodu: do 112 000 zł razem w małżeństwie, do 56 000 zł bez ślubu. Samotny rodzic ma limit 112 000 zł, a tego przypadku to narzędzie nie liczy.")
    przepisy = [("pit", "art. 27")] + [("pit", a) for a, tak in (("art. 21 ust. 1 pkt 148 i 152-154 i ust. 44", pit0 != "brak"), ("art. 26 ust. 1 pkt 2b", ikze > 0), ("art. 26h", termo > 0), ("art. 27f", dzieci > 0)) if tak]
    return _odp7({**w, "przychod_bez_podatku": limit["zwolnione"], "status_opisu": STATUS_OPISU}, w["zysk"], kroki, przepisy, uwagi)


NARZEDZIA = [
    _n("pit_z_ulgami_2027", "PIT z etatu z kilkoma ulgami naraz", "Liczy PIT z etatu za 2027 rok, gdy łączysz ulgi: młodzi, powrót, rodzina 4+, senior, IKZE, ocieplenie domu i dzieci. Pilnuje kolejności odliczeń i limitów, podaje zwrot, kwotę, która przepada, i resztę na kolejne lata.",
       {"brutto_mies": {**_LICZBA, "description": "Etat brutto, zł"}, "przychod_bez_podatku": {"type": "string", "enum": list(PIT0), "default": "brak", "description": "Która ulga do 85 528 zł Ci przysługuje"},
        "dzieci": {"type": "integer", "default": 0}, "wplata_ikze": {**_LICZBA, "default": 0, "description": "zł w roku"}, "ocieplenie_domu": {**_LICZBA, "default": 0, "description": "Wydatki po odjęciu dotacji, zł"},
        "z_malzonkiem": {"type": "boolean", "default": True, "description": "Małżeństwo przez cały rok"}, "dochod_malzonka": {**_LICZBA, "description": "Dochód roczny małżonka, zł"}, "skladki_malzonka": {**_LICZBA, "description": "Składki ZUS i zdrowotna małżonka w roku, zł"}}, ["brutto_mies"]),
]
FUNKCJE = {n["name"]: globals()[n["name"]] for n in NARZEDZIA}
SCIEZKI_PORTALU = {"pit_z_ulgami_2027": "anatomia-pensji"}
