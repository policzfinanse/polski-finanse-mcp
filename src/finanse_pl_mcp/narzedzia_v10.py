"""Narzędzia v10.1: podział wpłaty na emeryturę, stała czy zmienna stopa, cztery cenniki ETF-ów i miejsce na pieniądze według terminu.

Pierwsze trzy liczą to samo co strony /realna-emerytura-zus-2027, /stala-czy-zmienna-stopa i /prowizja-etf. Moduł ładuje i rejestruje `narzedzia.py`.
"""
from __future__ import annotations

from functools import lru_cache

from . import reguly as R, symulacje
from .obligacje import OBLIGACJE
from .narzedzia import _LICZBA, _calkowita, _jest, _liczba, _stopa, _tak, _z_portalem
from .narzedzia_v7 import ROK, _krok, _n, _odp7, _pr, _zl

KONTA = R.REGULY["konta_emerytalne"][str(ROK)]
STAWKA_OKI = R.REGULY["oki"][str(ROK)]["stawka_proc"] / 100
INFLACJA_CEL, DO_WIEKU, ZYSK_NA_EMERYTURZE = 0.025, 95, 0.02
OKRES, DOJSCIE = 60, 12
KOSZT_STALY, KOSZT_PROC = 1019, 0.0125      # sąd, podatek i wycena; 1% dla starego banku i 0,25% za wyższą marżę do wpisu hipoteki
BELKA = KONTA["belka_proc"] / 100


def _polowienie(f, a: float, b: float, ile: int = 60) -> float:
    """f(s) prawdziwe = szukany punkt leży wyżej"""
    for _ in range(ile):
        s = (a + b) / 2
        a, b = (s, b) if f(s) else (a, s)
    return (a + b) / 2


def _fv(wplata: float, r: float, mies: int) -> float:
    i = (1 + r) ** (1 / 12) - 1
    return wplata * mies if abs(i) < 1e-15 else wplata * ((1 + i) ** mies - 1) / i * (1 + i)


# ================================================================ 105. podział wpłaty na emeryturę
def kapital_na_luke(luka: float, wiek_emerytury: int) -> float:
    v = (1 + ZYSK_NA_EMERYTURZE) ** (-1 / 12)
    return luka * (1 - v ** (12 * (DO_WIEKU - wiek_emerytury))) / (1 - v)


def plan_kont(kapital: float, lata: float, zysk: float, brutto_ppk: float | None, firma: bool, pit: float) -> list:
    mies = round(12 * lata)
    f, brak, poz = _fv(1, zysk, mies), kapital, []
    if brutto_ppk is not None and brak > 0.5:
        moje, prac = brutto_ppk * KONTA["ppk_pracownik_proc"] / 100, brutto_ppk * KONTA["ppk_firma_proc"] / 100
        i, c, panstwo, dopl = (1 + zysk) ** (1 / 12), (1 + INFLACJA_CEL) ** (1 / 12), 0.0, KONTA["ppk_doplata_roczna"] / 12
        for m in range(mies):
            panstwo = (panstwo + dopl / c ** m) * i
        k = (moje + prac) * f + panstwo
        poz.append({"konto": "ppk", "wplata_mies": moje + prac + dopl, "z_kieszeni_mies": moje + pit * prac, "uzbierasz": k})
        brak -= k
    for konto, limit, na_zl, koszt in (("ikze", KONTA["ikze_firma" if firma else "ikze"] / 12, f * (1 - KONTA["wyplata_ikze_proc"] / 100), 1 - pit), ("ike", KONTA["ike"] / 12, f, 1.0),
                                       ("oki", float("inf"), _fv(1, (1 + zysk) * (1 - STAWKA_OKI) - 1, mies), 1.0)):
        if brak <= 0.5:
            break
        x = min(limit, brak / na_zl)
        poz.append({"konto": konto, "wplata_mies": x, "z_kieszeni_mies": x * koszt, "uzbierasz": x * na_zl})
        brak -= x * na_zl
    return poz


@_z_portalem
def plan_wplat_na_emeryture_pl(args: dict) -> dict:
    brak = _liczba(args, "brakuje_mies", minimum=0, maksimum=1e6)
    wiek, em = _calkowita(args, "wiek", None, 18, 74), _calkowita(args, "wiek_emerytury", 65, 60, 75)
    if wiek >= em:
        raise ValueError("`wiek` musi być niższy niż `wiek_emerytury`")
    zysk, pit, firma = _stopa(_liczba(args, "zysk_realny", 4, minimum=-5, maksimum=12)), _stopa(_liczba(args, "pit_proc", 12, minimum=0, maksimum=32)), _tak(args, "firma", False)
    brutto = _liczba(args, "brutto_mies", minimum=1, maksimum=1e6) if _jest(args, "brutto_mies") else None
    ppk = _tak(args, "ppk", brutto is not None and not firma)
    if ppk and (firma or brutto is None):
        raise ValueError("PPK liczę tylko przy etacie: podaj `brutto_mies` albo ustaw `ppk` na false")
    kap = kapital_na_luke(brak, em)
    p = plan_kont(kap, em - wiek, zysk, brutto if ppk else None, firma, pit)
    razem = sum(x["z_kieszeni_mies"] for x in p)
    pozniej = plan_kont(kap, em - wiek - 5, zysk, brutto if ppk else None, firma, pit) if em - wiek > 5 else None
    wynik = {"potrzebny_kapital": kap, "z_kieszeni_mies": razem, "trafia_na_konta_mies": sum(x["wplata_mies"] for x in p), "podzial": p,
             "gdy_zaczniesz_za_5_lat_z_kieszeni_mies": sum(x["z_kieszeni_mies"] for x in pozniej) if pozniej is not None else None, "ceny": "wszystkie kwoty w dzisiejszych cenach"}
    nazwa = {"ppk": "PPK", "ikze": "IKZE", "ike": "IKE", "oki": "OKI"}
    kroki = [_krok("Kapitał na lukę", f"{_zl(brak)} miesięcznie do 95. roku życia", kap)] + [_krok(nazwa[x["konto"]], f"na konto {_zl(x['wplata_mies'])}", x["z_kieszeni_mies"]) for x in p]
    u = ["Kolejność: PPK (dopłaca firma), IKZE (zwrot podatku), IKE (bez podatku), OKI (podatek od wartości).", f"Zysk {_pr(100 * zysk)} rocznie ponad inflację to założenie. Na emeryturze przyjmuję 2%.",
         "Dopłata państwa do PPK jest stała w złotych, więc co roku traci na wartości. Przyjmuję inflację 2,5%, czyli cel NBP.", "Na OKI liczę 0,85% od całej wartości bez zwolnienia, więc wynik jest ostrożny.",
         "Kwotę, której będzie brakować, poda `luka_emerytalna_zus` albo `policz_luke_zus`."]
    return _odp7(wynik, razem, kroki, [("ppk", "art. 26, 27 i 32"), ("ikze", ""), ("ike", ""), ("oki", "art. 25 i 26"), ("pit", "art. 30 ust. 1 pkt 14 i art. 30a")], u)


# ================================================================ 106. stała czy zmienna stopa
def przebieg(kwota: float, n: int, stopa, ile: int = OKRES) -> dict:
    """raty równe liczone od nowa przy każdej zmianie; `stopa(i)` w procentach dla miesiąca i = 0, 1, ..."""
    dlug, odsetki, raty = kwota, 0.0, []
    for i in range(min(ile, n)):
        q = max(0.0, stopa(i)) / 1200
        rata = dlug / (n - i) if q < 1e-12 else dlug * q / (1 - (1 + q) ** (i - n))
        odsetki, dlug = odsetki + dlug * q, dlug * (1 + q) - rata
        raty.append(rata)
    return {"odsetki": odsetki, "raty": raty, "dlug": dlug}


def zmiana_stop(pp: float, i: int) -> float:
    return pp * min(DOJSCIE, i // 3 * 3) / DOJSCIE


def stala_zmienna(kwota: float, lata: int, stala: float, zmienna: float, pp: float) -> dict:
    n = 12 * lata
    s = przebieg(kwota, n, lambda i: stala)
    pol = przebieg(kwota, n, lambda i: stala, DOJSCIE)

    def z(p):
        return przebieg(kwota, n, lambda i: zmienna + zmiana_stop(p, i))["odsetki"]

    def zamiana(p):
        return pol["odsetki"] + KOSZT_STALY + KOSZT_PROC * pol["dlug"] + przebieg(pol["dlug"], n - DOJSCIE, lambda i: stala + p, OKRES - DOJSCIE)["odsetki"] if n > DOJSCIE else pol["odsetki"]

    def prog(f):
        return None if f(-zmienna) < 0 else _polowienie(lambda x: f(x) > 0, -zmienna, 15.0)
    zm = przebieg(kwota, n, lambda i: zmienna + zmiana_stop(pp, i))
    return {"stala": s, "zmienna": zm, "roznica": s["odsetki"] - zm["odsetki"], "prog": prog(lambda p: s["odsetki"] - z(p)), "prog_ze_zmiana": prog(lambda p: min(s["odsetki"], zamiana(p)) - z(p)), "zamiana": zamiana(pp)}


@_z_portalem
def stala_czy_zmienna_stopa_pl(args: dict) -> dict:
    kw, lata = _liczba(args, "kwota", minimum=1000, maksimum=1e8), _calkowita(args, "lata", 25, 1, 35)
    st, zm = _liczba(args, "oprocentowanie_stale", minimum=0.01, maksimum=30), _liczba(args, "oprocentowanie_zmienne", minimum=0.01, maksimum=30)
    pp = _liczba(args, "zmiana_stop_pp", 0, minimum=-10, maksimum=10)
    w = stala_zmienna(kw, lata, st, zm, pp)
    r = w["roznica"]
    sc = {f"stopy {'bez zmian' if x == 0 else ('w górę o ' if x > 0 else 'w dół o ') + str(abs(x)) + ' pkt'}": stala_zmienna(kw, lata, st, zm, x)["roznica"] for x in (-2, -1, 0, 2)}
    wynik = {"tansza_przez_5_lat": "zmienna" if r > 0.5 else "stala" if r < -0.5 else "tyle samo", "roznica_odsetek": abs(r), "odsetki_stala": w["stala"]["odsetki"], "odsetki_zmienna": w["zmienna"]["odsetki"],
             "pierwsza_rata_stala": w["stala"]["raty"][0], "pierwsza_rata_zmienna": w["zmienna"]["raty"][0], "najwyzsza_rata_zmienna": max(w["zmienna"]["raty"]), "stopy_musza_zmienic_sie_o_pp": w["prog"],
             "to_samo_gdy_po_roku_zamienisz_stala_na_nizsza_pp": w["prog_ze_zmiana"], "stala_drozsza_o_w_czterech_sciezkach": sc}
    kroki = [_krok("Odsetki przy stałej", f"{_pr(st)} przez 5 lat", w["stala"]["odsetki"]), _krok("Odsetki przy zmiennej", f"{_pr(zm)}, w ciągu roku zmiana o {_pr(pp).replace('%', ' pkt')}", w["zmienna"]["odsetki"]), _krok("Różnica", "", abs(r))]
    u = ["Porównuję pierwsze 5 lat, bo na tyle bank zwykle daje stałą stopę.", "Nikt nie wie, jak zmienią się stopy. Wynik mówi, o ile punktów muszą się zmienić, żeby obie oferty kosztowały tyle samo.",
         f"Zmiana rozkłada się równo na rok, co 3 miesiące. Zamiana stałej na niższą kosztuje {_zl(KOSZT_STALY)} i 1,25% długu, w tym 1% dla starego banku. To założenie.", "Kwota ujemna w `stala_drozsza_o_w_czterech_sciezkach` oznacza, że stała jest tańsza."]
    return _odp7(wynik, abs(r), kroki, [("hipoteczny", "")], u)


# ================================================================ 107. cztery cenniki zakupu ETF-a
MODELE = (("a", "0% prowizji, wymiana waluty 0,5%", 0.0, 0.0, 0.005), ("b", "0% prowizji, waluta z kantoru 0,05%", 0.0, 0.0, 0.0005),
          ("c", "0,29%, najmniej 19 zł, wymiana 0,1%", 0.0029, 19.0, 0.001), ("d", "0,19%, najmniej 5 zł, w złotówkach", 0.0019, 5.0, 0.0))
RYNEK, KONTO = 0.08, 0.04


def koszt_zakupu(kw: float, stawka: float, minimum: float, fx: float) -> float:
    return min(kw, max(kw * stawka, minimum) + fx * kw) if kw > 0 else 0.0


def policz_model(m: tuple, wplata: float, co: int, lata: int, rynek: float = RYNEK) -> dict:
    n, gr, gk = 12 * lata, (1 + rynek) ** (1 / 12), (1 + KONTO * (1 - BELKA)) ** (1 / 12)
    bez = z = czeka = oplaty = 0.0
    for i in range(1, n + 1):
        bez, czeka = bez + wplata, czeka + wplata
        if i % co == 0 or i == n:
            k = koszt_zakupu(czeka, *m[2:])
            oplaty, z, czeka = oplaty + k, z + czeka - k, 0.0
        bez, z, czeka = bez * gr, z * gr, czeka * gk
    return {"na_start_proc": 100 * koszt_zakupu(co * wplata, *m[2:]) / (co * wplata), "oplaty": oplaty, "mniej_na_koncu": bez - z}


@_z_portalem
def cenniki_etf_prowizja_pl(args: dict) -> dict:
    wpl, lata = _liczba(args, "wplata_mies", minimum=1, maksimum=1e6), _calkowita(args, "lata", 20, 1, 40)
    zw = _stopa(_liczba(args, "stopa_zwrotu", 8, minimum=-5, maksimum=20))
    modele = list(MODELE)
    if any(_jest(args, k) for k in ("prowizja_proc", "minimum_zl", "przewalutowanie_proc")):
        modele.append(("moj", "Twój cennik", _liczba(args, "prowizja_proc", 0, minimum=0, maksimum=10) / 100, _liczba(args, "minimum_zl", 0, minimum=0, maksimum=1000), _liczba(args, "przewalutowanie_proc", 0, minimum=0, maksimum=10) / 100))
    out = []
    for m in modele:
        a, b = policz_model(m, wpl, 1, lata, zw), policz_model(m, wpl, 3, lata, zw)
        out.append({"id": m[0], "cennik": m[1], "co_miesiac": a, "co_kwartal": b, "lepiej_kupowac": "co miesiąc" if a["mniej_na_koncu"] <= b["mniej_na_koncu"] else "co kwartał"})
    wsp = lambda x: min(x["co_miesiac"]["mniej_na_koncu"], x["co_kwartal"]["mniej_na_koncu"])
    tani, drogi = min(out, key=wsp), max(out, key=wsp)
    roz = wsp(drogi) - wsp(tani)
    wynik = {"cenniki": out, "najtanszy": tani["id"], "najdrozszy": drogi["id"], "roznica_na_koncu": roz}
    kroki = [_krok(x["cennik"], f"{x['lepiej_kupowac']}, opłaty {_zl(x['co_miesiac' if x['lepiej_kupowac'] == 'co miesiąc' else 'co_kwartal']['oplaty'])}", wsp(x)) for x in out]
    u = ["Cztery cenniki to przykłady, a nie oferty konkretnych biur. Prawdziwe stawki sprawdzisz w `koszt_brokera_ike_ikze_oki`.", f"Zysk {_pr(100 * zw)} rocznie to założenie. Pieniądze, które czekają na zakup co kwartał, leżą na koncie na {_pr(100 * KONTO)} minus podatek.",
         "`mniej_na_koncu` to różnica względem zakupów co miesiąc bez żadnych opłat.", "Opłaty samego ETF-a i podatku tu nie ma."]
    return _odp7(wynik, roz, kroki, [("pit", "art. 30a")], u)


# ================================================================ 108. gdzie trzymać pieniądze według terminu
AKCJE, GOTOWKA = (1.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0)


@lru_cache(maxsize=64)
def _w_przeszlosci(wagi: tuple, lata: int) -> dict:
    h = [x[1] for x in symulacje.historia(wagi, 0.0, 1.0, 0.0, lata)]
    return {"okresow": len(h), "strata_po_inflacji_proc": 100 * sum(x < 1 for x in h) / len(h), "najgorszy_wynik_proc": 100 * (min(h) - 1), "srodkowy_wynik_proc": 100 * (symulacje.kwantyl(sorted(h), 0.5) - 1)}


@_z_portalem
def gdzie_trzymac_pieniadze_horyzont_pl(args: dict) -> dict:
    lat, kw = _liczba(args, "za_ile_lat", minimum=0, maksimum=60), _liczba(args, "kwota", 0, minimum=0, maksimum=1e9)
    okno = min(max(int(lat), 1), 20)
    a, g = _w_przeszlosci(AKCJE, okno), _w_przeszlosci(GOTOWKA, okno)
    miesci = {"do_roku": "konto oszczędnościowe, lokata i obligacje 3-miesięczne kończą się przed terminem", "2_do_4_lat": "lokaty i obligacje skarbowe z listy niżej kończą się przed terminem", "5_do_10_lat": "obligacje skarbowe z listy niżej kończą się przed terminem; akcje i ETF-y nie mają daty wykupu", "ponad_10_lat": "wszystkie obligacje dla każdego kończą się przed terminem; akcje i ETF-y nie mają daty wykupu"}
    ryzyko = {"do_roku": "giełda: spadek może przyjść tuż przed terminem", "2_do_4_lat": "giełda: spadek może przyjść tuż przed terminem; dłuższe obligacje: wcześniejszy wykup kosztuje", "5_do_10_lat": "giełda: w części dawnych okresów tej długości była strata po inflacji", "ponad_10_lat": "lokata i konto: przez tyle lat inflacja potrafi zjeść odsetki; wynik akcji też nie jest pewny"}
    prz = "do_roku" if lat <= 1 else "2_do_4_lat" if lat < 5 else "5_do_10_lat" if lat <= 10 else "ponad_10_lat"
    obl = [{"kod": o["kod"], "miesiecy": o["miesiecy"], "pierwszy_okres_proc": 100 * o["pierwsza"]} for o in OBLIGACJE if not o["tylko800"] and o["miesiecy"] <= 12 * lat]
    wynik = {"termin": prz, "co_miesci_sie_w_terminie": miesci[prz], "ryzyko_w_tym_terminie": ryzyko[prz], "obligacje_ktore_skoncza_sie_na_czas": obl, "akcje_usa_w_zlotych_w_przeszlosci": a, "gotowka_na_stope_nbp_w_przeszlosci": g, "badany_okres_lat": okno,
             "najgorzej_na_akcjach_z_tej_kwoty": kw * (1 + a["najgorszy_wynik_proc"] / 100) if kw else None}
    n = kw * -min(a["najgorszy_wynik_proc"], 0) / 100
    kroki = [_krok("Termin", f"{lat:g} lat".replace(".", ","), prz.replace("_", " ")), _krok("Akcje w przeszłości", f"{a['okresow']} okresów po {okno} lat", f"strata po inflacji w {_pr(a['strata_po_inflacji_proc'], 0)}")]
    if kw:
        kroki.append(_krok("Najgorszy okres na akcjach", f"z {_zl(kw)} po inflacji ubyło", n))
    u = ["To zestawienie terminów i danych z przeszłości, a nie porada inwestycyjna.", "Historia od 1995 roku: akcje z USA przeliczone na złote i gotówka oprocentowana jak stopa NBP, po inflacji, bez podatku i opłat. Przyszłość może być gorsza.", "Strona policzfinanse.pl/horyzont-pieniedzy używa tych samych progów, ale odejmuje też podatek 19% i liczy polską giełdę, więc jej udział strat jest inny.",
         "Okresy zachodzą na siebie, więc udział strat to opis przeszłości, a nie prawdopodobieństwo.", "Odsetki od długów porównasz w `kolejnosc_krokow_2027`."]
    if lat > 20:
        u.append("Dane mają 31 lat, więc dla dłuższych terminów pokazuję okresy po 20 lat.")
    return _odp7(wynik, n, kroki, [("ike", ""), ("ikze", ""), ("oki", "")], u, [("Ministerstwo Finansów, oferta obligacji skarbowych, styczeń 2027, odczyt 30.12.2026", "https://www.gov.pl/web/finanse/biezaca-oferta2"), ("NBP, archiwum stóp procentowych", "https://static.nbp.pl/dane/stopy/stopy_procentowe_archiwum.xml"),
                                                                                ("Robert J. Shiller, dane o rynku USA", "https://shillerdata.com/")])


# ================================================================ rejestr
NARZEDZIA = [
    _n("plan_wplat_na_emeryture_pl", "Ile wpłacać na PPK, IKZE, IKE i OKI, żeby nie zabrakło na emeryturze", "Dzieli miesięczną wpłatę na PPK, IKZE, IKE i OKI tak, żeby pokryć kwotę, której zabraknie do emerytury z ZUS. Podaje, ile ubywa z kieszeni i ile trafia na każde konto.",
       {"brakuje_mies": {**_LICZBA, "description": "Ile zabraknie co miesiąc na emeryturze, na rękę, w dzisiejszych cenach, zł"}, "wiek": {"type": "integer", "minimum": 18, "maximum": 74}, "wiek_emerytury": {"type": "integer", "minimum": 60, "maximum": 75, "default": 65},
        "brutto_mies": {**_LICZBA, "description": "Pensja brutto z etatu, potrzebna do PPK, zł"}, "ppk": {"type": "boolean", "description": "Czy odkładasz w PPK; bez tego tak, gdy podasz pensję"}, "firma": {"type": "boolean", "default": False, "description": "Własna firma: wyższy limit IKZE i brak PPK"},
        "pit_proc": {**_LICZBA, "default": 12, "description": "Najwyższa stawka PIT w procentach"}, "zysk_realny": {**_LICZBA, "default": 4, "description": "Zysk ponad inflację, w procentach rocznie"}}, ["brakuje_mies", "wiek"]),
    _n("stala_czy_zmienna_stopa_pl", "Kredyt: stała czy zmienna stopa", "Porównuje odsetki od obu ofert przez pierwsze 5 lat i mówi, o ile punktów muszą się zmienić stopy, żeby kosztowały tyle samo.",
       {"kwota": {**_LICZBA, "description": "Kwota kredytu, zł"}, "lata": {"type": "integer", "minimum": 1, "maximum": 35, "default": 25}, "oprocentowanie_stale": {**_LICZBA, "description": "Stałe oprocentowanie, w procentach"}, "oprocentowanie_zmienne": {**_LICZBA, "description": "Zmienne oprocentowanie dziś, w procentach"},
        "zmiana_stop_pp": {**_LICZBA, "default": 0, "description": "O ile punktów zmienią się stopy w ciągu roku; -1 = spadek o 1 punkt"}}, ["kwota", "oprocentowanie_stale", "oprocentowanie_zmienne"]),
    _n("cenniki_etf_prowizja_pl", "Prowizja przy ETF-ie: cztery cenniki i Twój własny", "Porównuje cztery przykładowe cenniki zakupu ETF-a przy stałej wpłacie: opłaty razem, ile mniej masz na końcu i jaki jest koszt zakupów co miesiąc i co kwartał. Możesz dodać własny cennik.",
       {"wplata_mies": {**_LICZBA, "description": "Wpłata co miesiąc, zł"}, "lata": {"type": "integer", "minimum": 1, "maximum": 40, "default": 20}, "stopa_zwrotu": {**_LICZBA, "default": 8, "description": "W procentach rocznie"},
        "prowizja_proc": {**_LICZBA, "description": "Twój cennik: prowizja w procentach"}, "minimum_zl": {**_LICZBA, "description": "Twój cennik: najniższa prowizja, zł"}, "przewalutowanie_proc": {**_LICZBA, "description": "Twój cennik: koszt wymiany waluty w procentach"}}, ["wplata_mies"]),
    _n("gdzie_trzymac_pieniadze_horyzont_pl", "Termin a pieniądze: co kończy się na czas i jak często była strata", "Dla terminu od zaraz do 60 lat podaje, które obligacje skarbowe kończą się przed terminem i jakie jest ryzyko. Pokazuje, jak często giełda i gotówka traciły w takim okresie od 1995 roku.",
       {"za_ile_lat": {**_LICZBA, "description": "Za ile lat wydasz te pieniądze; 0.5 to pół roku"}, "kwota": {**_LICZBA, "default": 0, "description": "Kwota, zł"}}, ["za_ile_lat"]),
]
FUNKCJE = {n["name"]: globals()[n["name"]] for n in NARZEDZIA}
SCIEZKI_PORTALU = {"plan_wplat_na_emeryture_pl": "kalkulator-emerytura-zus-luka", "stala_czy_zmienna_stopa_pl": "stala-czy-zmienna-stopa", "cenniki_etf_prowizja_pl": "prowizja-etf", "gdzie_trzymac_pieniadze_horyzont_pl": "horyzont-pieniedzy"}
