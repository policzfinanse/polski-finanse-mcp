"""Narzędzia v12.5 (123-126): kryptowaluty rok po roku, sprzedaż złota i innych rzeczy, roczna składka zdrowotna, spadek bez testamentu i zachowek.

Liczy pakiet reguł 5.5 (`krypto_lata`, `sprzedaz_rzeczy`, `zdrowotna_rok`, `dziedziczenie`, `zachowek`).
Teksty dla człowieka: szkic przed redakcją.
"""
from __future__ import annotations

from . import reguly as R
from .narzedzia import _LICZBA, _calkowita, _data, _jest, _liczba, _tak, _wybor, _z_portalem
from .narzedzia_v7 import ROK, _krok, _lista_obiektow, _n, _odp7, _zl

STATUS_OPISU = "szkic przed redakcją"
KC = ("Kodeks cywilny (Dz.U. 2026 poz. 795)", "https://api.sejm.gov.pl/eli/acts/DU/2026/795/text.pdf")


# ================================================================ 123. kryptowaluty w PIT-38
@_z_portalem
def kryptowaluty_pit38_lata_pl(args: dict) -> dict:
    lata = [{"rok": _calkowita(x, "rok", minimum=2020, maksimum=ROK), "przychod": _liczba(x, "przychod", 0, minimum=0, maksimum=1e9), "koszty": _liczba(x, "koszty", 0, minimum=0, maksimum=1e9)} for x in _lista_obiektow(args, "lata", wymagane=True, maks=20)]
    if len({x["rok"] for x in lata}) != len(lata):
        raise ValueError("każdy rok podaj raz: zsumuj sprzedaże i zakupy z całego roku")
    w = R.krypto_lata(lata)
    ostatni = w["lata"][-1]
    wynik = {"podatek_razem": w["podatek"], "podatek_za_ostatni_rok": ostatni["podatek"], "podatek_gdy_nie_wpiszesz_dawnych_zakupow": w["bez_przenoszenia"], "oszczednosc": w["bez_przenoszenia"] - w["podatek"], "koszty_na_nastepny_rok": w["na_nastepny_rok"], "lata": w["lata"],
             "status_opisu": STATUS_OPISU}
    kroki = [_krok(f"PIT-38 za {x['rok']}", f"dochód {_zl(x['dochod'])}, koszty na następny rok {_zl(x['na_nastepny_rok'])}", x["podatek"]) for x in w["lata"]]
    uwagi = ["Wydatki na zakup wpisujesz do zeznania za rok, w którym zapłaciłeś, nawet gdy nic nie sprzedałeś. To, czego nie wykorzystasz, przechodzi na następny rok bez limitu lat.",
             "Zamiana jednej kryptowaluty na drugą nie jest sprzedażą i nie trafia do zeznania. Zapłata kryptowalutą za towar albo usługę już tak.", "Straty z akcji nie odejmiesz od zysku z kryptowalut ani odwrotnie."]
    return _odp7(wynik, w["podatek"], kroki, [("pit", "art. 30b ust. 1a, art. 22 ust. 14-16 i art. 9 ust. 3a pkt 2")], uwagi)


# ================================================================ 124. złoto, banknoty, auto, zegarek
@_z_portalem
def sprzedaz_zlota_i_rzeczy_pl(args: dict) -> dict:
    kupno, sprzedaz = _data(args, "data_zakupu"), _data(args, "data_sprzedazy")
    if sprzedaz < kupno or not 2022 <= sprzedaz.year <= ROK:
        raise ValueError(f"`data_sprzedazy` musi być po zakupie, w latach 2022-{ROK}")
    kwota = lambda k, d=None: _liczba(args, k, d, minimum=0, maksimum=1e9)
    cena, koszt, sprz, inny = kwota("cena_sprzedazy"), kwota("cena_zakupu"), kwota("koszty_sprzedazy", 0), kwota("inny_dochod_rok", 0)
    w = R.sprzedaz_rzeczy(kupno.isoformat(), sprzedaz.isoformat(), cena, koszt, kwota("naklady", 0), sprz, inny)
    wynik = {"podatek": w["podatek"], "bez_podatku": w["bez_podatku"], "bez_podatku_od": w["bez_podatku_od"], "zysk": w["zysk"], "dochod_do_pit": w["dochod"], "zostaje_po_podatku": w["na_reke"], "status_opisu": STATUS_OPISU}
    kroki = [_krok("Zysk", "cena minus zakup, nakłady i koszty sprzedaży", w["zysk"]), _krok("Pierwszy dzień bez podatku", "pół roku od końca miesiąca zakupu", w["bez_podatku_od"]), _krok("Podatek", "zwolnione" if w["bez_podatku"] else "zysk doliczony do reszty dochodu, skala 12% i 32%", w["podatek"])]
    uwagi = ["Dotyczy sztabek, monet, banknotów obcych walut, auta i innych rzeczy sprzedawanych prywatnie. Regularny handel to działalność i rozlicza się go inaczej.",
             "Fundusz ETF na złoto rozliczasz w PIT-38, a kryptowaluty liczy `kryptowaluty_pit38_lata_pl`.", "Przepis mówi o rzeczach. Czy obejmuje walutę na koncie, nie rozstrzyga wprost, więc zapytaj o to doradcę podatkowego."]
    if not w["bez_podatku"] and w["zysk"] < 0:
        uwagi.append("Straty z takiej sprzedaży nie odejmiesz od pensji ani od innych zysków.")
    return _odp7(wynik, w["podatek"], kroki, [("pit", "art. 10 ust. 1 pkt 8 lit. d oraz art. 27 ust. 1")], uwagi)


# ================================================================ 125. roczne rozliczenie składki zdrowotnej
@_z_portalem
def roczna_skladka_zdrowotna_2027(args: dict) -> dict:
    forma = _wybor(args, "forma", ("skala", "liniowy", "ryczalt"))
    kwota = _liczba(args, "kwota_rok", minimum=0 if forma == "ryczalt" else -1e9, maksimum=1e9)
    wplacone, mies = _liczba(args, "zaplacone_skladki", 0, minimum=0, maksimum=1e8), _calkowita(args, "miesiecy", 12, minimum=1, maksimum=12)
    w = R.zdrowotna_rok(ROK, forma, kwota, wplacone, mies)
    wynik = {"skladka_za_rok": w["skladka"], "doplata": w["doplata"], "zwrot": w["zwrot"], "podstawa": w["podstawa"], "skladka_miesiecznie": w["skladka"] / mies, "status_opisu": STATUS_OPISU}
    kroki = [_krok("Podstawa za rok", "próg wybrany według przychodu z całego roku" if forma == "ryczalt" else "dochód, ale nie mniej niż płaca minimalna razy liczba miesięcy", w["podstawa"]),
             _krok("Składka za rok", {"skala": "9% podstawy", "liniowy": "4,9% dochodu, ale nie mniej niż 9% płacy minimalnej za każdy miesiąc", "ryczalt": "9% podstawy"}[forma], w["skladka"]), _krok("Zapłacone w ciągu roku", "suma z deklaracji", wplacone), _krok("Dopłata albo zwrot", "dopłata z plusem, zwrot z minusem", w["doplata"] - w["zwrot"])]
    uwagi = ["Zwrot nie przychodzi sam. Po rocznym rozliczeniu ZUS przygotuje wniosek na Twoim koncie w eZUS, a Ty go zatwierdzasz."]
    if forma == "ryczalt":
        uwagi += ["Podaj przychód po odjęciu zapłaconych składek społecznych.", "Kwota zależy od przeciętnej pensji z IV kwartału 2026 roku. GUS ogłosi ją w styczniu 2027, a do tego czasu liczymy na szacunku."]
    else:
        uwagi.append("Rok składkowy przy skali i podatku liniowym trwa od 1 lutego do 31 stycznia.")
    return _odp7(wynik, w["skladka"], kroki, [("zdrowotna", "art. 79, 79a i 81 ust. 2-2j"), ("minimalna", "")], uwagi)


# ================================================================ 126. spadek bez testamentu i zachowek
KTO_ZACHOWEK = ("dziecko", "malzonek", "rodzic")


@_z_portalem
def spadek_bez_testamentu_i_zachowek_pl(args: dict) -> dict:
    majatek = _liczba(args, "majatek", minimum=0, maksimum=1e10)
    osoby = {"dzieci": _calkowita(args, "dzieci", 0, minimum=0, maksimum=30), "malzonek": _tak(args, "malzonek"), "rodzice": _calkowita(args, "rodzice", 0, minimum=0, maksimum=2), "rodzenstwo": _calkowita(args, "rodzenstwo", 0, minimum=0, maksimum=30)}
    if not any(osoby.values()):
        raise ValueError("podaj, kto żyje: `dzieci`, `malzonek`, `rodzice` albo `rodzenstwo`. Dziedziczenia przez dziadków i gminę to narzędzie nie liczy")
    d = R.dziedziczenie(majatek, **osoby)
    nazwy = {"malzonek": "Małżonek", "dziecko": "Każde dziecko", "rodzic": "Każdy z rodziców", "rodzenstwo": "Każda osoba z rodzeństwa"}
    wynik = {"bez_testamentu_na_osobe": d}
    kroki = [_krok(nazwy[k], "udział bez testamentu", v) for k, v in d.items() if v]
    uwagi = ["`majatek` to sam spadek: po długach i bez połowy, która przy wspólnym majątku należy do żyjącego małżonka.", "Część dziecka, które zmarło wcześniej, dzielą jego dzieci. Licz je dalej jako jedno dziecko."]
    zl = 0.0
    if _jest(args, "zachowek_dla"):
        kto = _wybor(args, "zachowek_dla", KTO_ZACHOWEK)
        if not d[kto]:
            raise ValueError("tej osobie zachowek się nie należy: bez testamentu też nic by nie dostała")
        dostal = _liczba(args, "otrzymane_wczesniej", 0, minimum=0, maksimum=1e10)
        z = R.zachowek(majatek, kto, **osoby, darowizny=_liczba(args, "darowizny_do_doliczenia", 0, minimum=0, maksimum=1e10), otrzymane=dostal, dwie_trzecie=_tak(args, "maloletni_albo_niezdolny_do_pracy"))
        zl = z["do_zaplaty"]
        wynik |= {"zachowek": z["zachowek"], "zachowek_do_zaplaty": zl, "zachowek_ulamek": f"{z['licznik']}/{z['mianownik']}", "podstawa_zachowku": z["podstawa"]}
        kroki += [_krok("Podstawa zachowku", "spadek i doliczone darowizny", z["podstawa"]), _krok("Zachowek", f"{z['licznik']}/{z['mianownik']} podstawy", z["zachowek"]), _krok("Do zapłaty", f"po odjęciu {_zl(dostal)}, które ta osoba już dostała", zl)]
        uwagi += ["Drobnych, zwyczajowych prezentów i darowizn dla obcych sprzed ponad 10 lat do spadku się nie dolicza.", "Rodzeństwu zachowek się nie należy, a na upomnienie się o niego jest zwykle 5 lat od ogłoszenia testamentu."]
    return _odp7({**wynik, "status_opisu": STATUS_OPISU}, zl, kroki, [], uwagi, [(KC[0] + ", art. 931-933, 991-996 i 1007", KC[1])])


_DZIEN = {"type": "string", "description": "RRRR-MM-DD"}
_KW = lambda opis, d=None: {**_LICZBA, **({} if d is None else {"default": d}), "description": opis}
NARZEDZIA = [
    _n("kryptowaluty_pit38_lata_pl", "Kryptowaluty w PIT-38 rok po roku", "Liczy podatek od kryptowalut za lata 2020-2027. Przenosi niewykorzystane koszty zakupu na następny rok i pokazuje, ile kosztuje pominięcie ich w zeznaniu.",
       {"lata": {"type": "array", "description": "Każdy rok raz, z sumami za cały rok", "items": {"type": "object", "properties": {"rok": {"type": "integer"}, "przychod": _KW("Sprzedaż za złote, euro, towar albo usługę, zł", 0), "koszty": _KW("Wydatki na zakup i prowizje w tym roku, zł", 0)}, "required": ["rok"]}}}, ["lata"]),
    _n("sprzedaz_zlota_i_rzeczy_pl", "Sprzedaż złota, monet, walut z ręki, auta: czy jest podatek", "Podaje pierwszy dzień, od którego prywatna sprzedaż rzeczy jest bez podatku, czyli pół roku od końca miesiąca zakupu. Gdy sprzedajesz wcześniej, liczy, o ile wzrośnie Twój PIT.",
       {"data_zakupu": _DZIEN, "data_sprzedazy": _DZIEN, "cena_zakupu": _KW("zł"), "cena_sprzedazy": _KW("zł"), "naklady": _KW("Naprawy i ulepszenia, zł", 0), "koszty_sprzedazy": _KW("Np. wysyłka, prowizja, zł", 0), "inny_dochod_rok": _KW("Dochód do PIT z pracy w roku sprzedaży, zł", 0)},
       ["data_zakupu", "data_sprzedazy", "cena_zakupu", "cena_sprzedazy"]),
    _n("roczna_skladka_zdrowotna_2027", "Składka zdrowotna z firmy: dopłata albo zwrot za rok", "Robi roczne rozliczenie składki zdrowotnej dla skali, podatku liniowego i ryczałtu w 2027 roku, z najniższą kwotą za rok, i mówi, ile dopłacisz albo odzyskasz.",
       {"forma": {"type": "string", "enum": ["skala", "liniowy", "ryczalt"]}, "kwota_rok": _KW("Skala i liniowy: dochód za rok. Ryczałt: przychód bez składek społecznych, zł"), "zaplacone_skladki": _KW("Suma składek zdrowotnych zapłaconych za ten rok, zł", 0), "miesiecy": {"type": "integer", "default": 12, "description": "Ile miesięcy działała firma"}}, ["forma", "kwota_rok"]),
    _n("spadek_bez_testamentu_i_zachowek_pl", "Kto ile dziedziczy bez testamentu i ile wynosi zachowek", "Dzieli spadek między małżonka, dzieci, rodziców i rodzeństwo według Kodeksu cywilnego, a dla osoby pominiętej w testamencie liczy zachowek: 1/2 albo 2/3 jej udziału, razem z darowiznami.",
       {"majatek": _KW("Spadek po odjęciu długów, zł"), "dzieci": {"type": "integer", "default": 0}, "malzonek": {"type": "boolean", "default": False}, "rodzice": {"type": "integer", "default": 0, "description": "Ilu żyje, od 0 do 2"}, "rodzenstwo": {"type": "integer", "default": 0},
        "zachowek_dla": {"type": "string", "enum": list(KTO_ZACHOWEK), "description": "Kogo pominięto w testamencie. Bez tego pola dostaniesz sam podział"}, "darowizny_do_doliczenia": _KW("Darowizny zmarłego doliczane do spadku, razem z tą dla pominiętej osoby, zł", 0), "otrzymane_wczesniej": _KW("Ile z tego dostała pominięta osoba, zł", 0),
        "maloletni_albo_niezdolny_do_pracy": {"type": "boolean", "default": False, "description": "Wtedy zachowek to 2/3 udziału, a nie 1/2"}}, ["majatek"]),
]
FUNKCJE = {n["name"]: globals()[n["name"]] for n in NARZEDZIA}
SCIEZKI_PORTALU = {"kryptowaluty_pit38_lata_pl": "pit-38-etf-fifo-dywidendy", "sprzedaz_zlota_i_rzeczy_pl": "pit-38-etf-fifo-dywidendy", "roczna_skladka_zdrowotna_2027": "kalkulator-uop-vs-jdg-2027", "spadek_bez_testamentu_i_zachowek_pl": "spadek-i-darowizna"}
