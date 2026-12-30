"""Narzędzie v11.0 (115): liczenie od celu. Podajesz, co chcesz mieć, a dostajesz wpłatę co miesiąc.

Połowienie przedziału bez losowania: wynik to najmniejsza pełna złotówka, która daje cel. Liczy tym samym silnikiem w przód co pozostałe
narzędzia i tak samo jak pole „Policz od celu” na stronie (src/math/cel*.ts). Teksty dla człowieka są w dane/od_celu_2027.json.
"""
from __future__ import annotations

import json
import math
from importlib import resources

from . import luka_zus
from .kredyt import BELKA, rata_annuitetowa, symuluj
from .narzedzia import PORTAL, _LICZBA, _calkowita, _jest, _liczba, _stopa, _wybor
from .narzedzia_v7 import _krok, _n, _odp7, _pr

TEKSTY = json.loads(resources.files(__package__).joinpath("dane/od_celu_2027.json").read_text(encoding="utf-8"))
CELE = ("emerytura", "poduszka", "nadplata_kredytu", "wklad_wlasny")
POLA = {"emerytura": ("wiek", "zarobki_mies", "chce_na_reke_mies"), "poduszka": ("wydatki_mies", "za_ile_miesiecy"),
        "nadplata_kredytu": ("kwota_kredytu", "oprocentowanie", "lata_kredytu", "o_ile_lat_szybciej"), "wklad_wlasny": ("cena", "za_ile_lat")}
MAKS = 1e8


def szukaj_celu(trafia, do_: float) -> int | None:
    """najmniejsza pełna złotówka od 0 do `do_`, dla której `trafia` jest prawdą; None = nawet `do_` nie wystarcza"""
    lo, hi = -1, math.floor(do_ + 1e-9)
    if hi < 0 or not trafia(hi):
        return None
    while hi - lo > 1:
        s = (lo + hi) // 2
        lo, hi = (lo, s) if trafia(s) else (s, hi)
    return hi


# ---------------------------------------------------------------- rachunek w przód
def dolozy_do_emerytury(wplata: float, zysk: float, wiek: int, emerytura: int) -> float:
    """ile co miesiąc dołoży kapitał z wpłat na początku miesiąca, gdy ma starczyć do 95. roku życia"""
    g, v, s = (1 + zysk) ** (1 / 12), (1 + luka_zus.ZYSK_NA_EMERYTURZE) ** (1 / 12), 0.0
    for _ in range(12 * (emerytura - wiek)):
        s = (s + wplata) * g
    return s / sum(v ** -i for i in range(12 * (luka_zus.DO_WIEKU - emerytura)))


def miesiace_poduszki(cel: float, odlozone: float, wplata: float) -> float:
    brak = max(cel - odlozone, 0)
    return 0 if brak <= 0 else math.inf if wplata <= 0 else math.ceil(brak / wplata - 1e-9)


def uzbierane(masz: float, wplata: float, lat: int, lokata: float) -> float:
    z, s = 1 + lokata / 12 * (1 - BELKA), masz
    for _ in range(12 * lat):
        s = s * z + wplata
    return s


# ---------------------------------------------------------------- cztery cele
def _emerytura(a: dict) -> tuple:
    em = _calkowita(a, "wiek_emerytalny", 65)
    if em not in (60, 65):
        raise ValueError("`wiek_emerytalny`: 60 (kobieta) albo 65 (mężczyzna)")
    wiek = _calkowita(a, "wiek", None, 18, 64)
    if wiek >= em:
        raise ValueError("`wiek` musi być niższy niż `wiek_emerytalny`")
    forma, pensja = _wybor(a, "forma", ("uop", "jdg"), "uop"), _liczba(a, "zarobki_mies", minimum=500, maksimum=1e6)
    chce, zysk = _liczba(a, "chce_na_reke_mies", minimum=0, maksimum=1e6), _stopa(_liczba(a, "zysk_realny", 4, minimum=-5, maksimum=20))
    kapital = _liczba(a, "kapital_w_zus", minimum=0, maksimum=MAKS) if _jest(a, "kapital_w_zus") else None
    p = luka_zus.policz(wiek, em, forma, pensja, kapital, chce, _stopa(_liczba(a, "waloryzacja_realna", 2, minimum=-5, maksimum=10)), zysk)
    luka = p["luka_mies"]
    x = szukaj_celu(lambda w: dolozy_do_emerytury(w, zysk, wiek, em) >= luka - 1e-6, max(p["kapital_na_luke"], 0) * 60 + 1)
    w = {"z_zus_na_reke": p["moja"]["netto"], "brakuje_mies": luka, "potrzebny_kapital": p["kapital_na_luke"], "z_wplat_mies": dolozy_do_emerytury(x or 0, zysk, wiek, em)}
    return x, w, (p["moja"]["netto"], p["kapital_na_luke"]), f"przez {em - wiek} lat, {_pr(100 * zysk)} rocznie ponad inflację", [("fus", "art. 24 i 26"), ("ike", "")]


def _poduszka(a: dict) -> tuple:
    wyd, ile = _liczba(a, "wydatki_mies", minimum=1, maksimum=1e6), _liczba(a, "miesiecy_poduszki", 6, minimum=1, maksimum=60)
    masz, za = _liczba(a, "odlozone", 0, minimum=0, maksimum=MAKS), _calkowita(a, "za_ile_miesiecy", None, 1, 600)
    cel = wyd * ile
    x = szukaj_celu(lambda w: miesiace_poduszki(cel, masz, w) <= za, cel + 1)
    return x, {"pelna_poduszka": cel, "brakuje": max(cel - masz, 0), "gotowa_po_miesiacach": miesiace_poduszki(cel, masz, x)}, (cel, max(cel - masz, 0)), f"przez najwyżej {za} mies.", []


def _nadplata(a: dict) -> tuple:
    kw, r, n = _liczba(a, "kwota_kredytu", minimum=1, maksimum=MAKS), _stopa(_liczba(a, "oprocentowanie", minimum=0, maksimum=30)), 12 * _calkowita(a, "lata_kredytu", None, 1, 40)
    lat = _calkowita(a, "o_ile_lat_szybciej", None, 1, 39)
    if 12 * lat >= n:
        raise ValueError("`o_ile_lat_szybciej` musi być mniejsze niż `lata_kredytu`")
    x = szukaj_celu(lambda w: symuluj(kw, r, n, nadplata_mies=w)["miesiace"] <= n - 12 * lat, math.ceil(kw))
    bez, z = symuluj(kw, r, n), symuluj(kw, r, n, nadplata_mies=x)
    rata = rata_annuitetowa(kw, r, n)
    w = {"rata_bez_nadplaty": rata, "splata_po_miesiacach": z["miesiace"], "splata_bez_nadplaty_po_miesiacach": bez["miesiace"], "odsetki_mniej": bez["odsetki"] - z["odsetki"]}
    return x, w, (rata, w["odsetki_mniej"]), f"spłata po {z['miesiace']} zamiast {bez['miesiace']} mies.", [("hipoteczny", "art. 40")]


def _wklad(a: dict) -> tuple:
    cena, proc, lat = _liczba(a, "cena", minimum=1, maksimum=MAKS), _liczba(a, "wklad_proc", 20, minimum=1, maksimum=100), _calkowita(a, "za_ile_lat", None, 1, 30)
    masz, lok = _liczba(a, "odlozone", 0, minimum=0, maksimum=MAKS), _stopa(_liczba(a, "lokata_proc", 0, minimum=0, maksimum=20))
    cel = cena * (1 + _stopa(_liczba(a, "wzrost_cen_proc", 0, minimum=-20, maksimum=30))) ** lat * proc / 100
    x = szukaj_celu(lambda w: uzbierane(masz, w, lat, lok) >= cel, math.ceil(cel))
    u = uzbierane(masz, x, lat, lok)
    return x, {"potrzebny_wklad": cel, "uzbierasz": u, "z_odsetek_po_podatku": u - masz - 12 * lat * x}, (cel, u - masz - 12 * lat * x), f"przez {12 * lat} mies.", [("pit", "art. 30a")] if lok else []


STRONY = {"emerytura": "kalkulator-emerytura-zus-luka", "poduszka": "poduszka-finansowa", "nadplata_kredytu": "nadplata-kredytu", "wklad_wlasny": "wklad-10-czy-20-procent"}
LICZ = {"emerytura": _emerytura, "poduszka": _poduszka, "nadplata_kredytu": _nadplata, "wklad_wlasny": _wklad}


def oblicz_od_celu(args: dict) -> dict:
    cel = _wybor(args, "cel", CELE)
    brak = [p for p in POLA[cel] if not _jest(args, p)]
    if brak:
        raise ValueError(f"cel `{cel}` wymaga pól: " + ", ".join(f"`{p}`" for p in brak))
    x, wynik, (a, b), opis, przepisy = LICZ[cel](args)
    if x is None:
        raise ValueError("przy tych założeniach żadna wpłata nie da tego celu")
    t = TEKSTY[cel]
    kroki = [_krok(t["krok_cel"], "", a), _krok(t["krok_kapital"], "", b), _krok(t["krok_wynik"], opis, x)]
    d = _odp7({"cel": cel, "co_miesiac": x, **wynik}, x, kroki, przepisy, ([t["gotowe"]] if x == 0 and t["gotowe"] else []) + t["uwagi"],
                 () if przepisy else [("Rachunek z podanych kwot", f"{PORTAL}/{STRONY[cel]}")])
    d["policz_w_przegladarce"] = f"Policz w przeglądarce: {PORTAL}/{STRONY[cel]}"      # każdy cel ma swoją stronę
    d["zalozenia_i_uwagi"].append(d["policz_w_przegladarce"])
    return d


_zl_pole = lambda opis, **k: {**_LICZBA, "description": f"{opis}, zł", **k}
_int = lambda od, do, opis, **k: {"type": "integer", "minimum": od, "maximum": do, "description": opis, **k}
NARZEDZIA = [
    _n("oblicz_od_celu", "Policz od celu: ile wpłacać co miesiąc", "Odwraca rachunek: użytkownik podaje, co chce mieć, a narzędzie oddaje najmniejszą wpłatę co miesiąc, która to daje. Cztery cele: emerytura na rękę, poduszka w zadanym czasie, "
       "kredyt spłacony o kilka lat szybciej i wkład własny za kilka lat. Kiedy użyć: pytanie „ile muszę odkładać / nadpłacać, żeby…”. Dla dowolnej innej kwoty z zyskiem z inwestycji użyj `cel_oszczedzania_pl`, a gdy nadpłata jest już znana, `nadplata_kredytu_vs_etf`.",
       {"cel": {"type": "string", "enum": list(CELE), "description": "emerytura: wiek, zarobki_mies, chce_na_reke_mies. poduszka: wydatki_mies, za_ile_miesiecy. nadplata_kredytu: kwota_kredytu, oprocentowanie, lata_kredytu, o_ile_lat_szybciej. "
                "wklad_wlasny: cena, za_ile_lat"},
        "wiek": _int(18, 64, "Emerytura: wiek dziś"), "wiek_emerytalny": {"type": "integer", "enum": [60, 65], "default": 65, "description": "Emerytura: 60 kobieta, 65 mężczyzna"},
        "zarobki_mies": _zl_pole("Emerytura: pensja brutto na etacie albo kwota na rękę z firmy"), "chce_na_reke_mies": _zl_pole("Emerytura: ile chcesz mieć na rękę, w dzisiejszych cenach"),
        "forma": {"type": "string", "enum": ["uop", "jdg"], "default": "uop"}, "kapital_w_zus": _zl_pole("Emerytura: stan konta i subkonta z PUE ZUS"),
        "zysk_realny": {**_LICZBA, "default": 4, "description": "Emerytura: zysk ponad inflację, % rocznie"}, "waloryzacja_realna": {**_LICZBA, "default": 2, "description": "Emerytura: waloryzacja w ZUS ponad inflację, % rocznie"},
        "wydatki_mies": _zl_pole("Poduszka: wydatki domu na miesiąc"), "miesiecy_poduszki": {**_LICZBA, "minimum": 1, "maximum": 60, "default": 6, "description": "Poduszka: na ile miesięcy wydatków"},
        "za_ile_miesiecy": _int(1, 600, "Poduszka: za ile miesięcy ma być pełna"), "odlozone": _zl_pole("Poduszka i wkład: ile już masz", default=0),
        "kwota_kredytu": _zl_pole("Nadpłata: ile zostało do spłaty"), "oprocentowanie": {**_LICZBA, "minimum": 0, "maximum": 30, "description": "Nadpłata: oprocentowanie kredytu, % rocznie"},
        "lata_kredytu": _int(1, 40, "Nadpłata: ile lat zostało"), "o_ile_lat_szybciej": _int(1, 39, "Nadpłata: o ile lat skrócić"),
        "cena": _zl_pole("Wkład: cena mieszkania dziś"), "wklad_proc": {**_LICZBA, "minimum": 1, "maximum": 100, "default": 20, "description": "Wkład: ile procent ceny"}, "za_ile_lat": _int(1, 30, "Wkład: za ile lat zakup"),
        "wzrost_cen_proc": {**_LICZBA, "default": 0, "description": "Wkład: o ile rosną ceny mieszkań, % rocznie"}, "lokata_proc": {**_LICZBA, "minimum": 0, "maximum": 20, "default": 0, "description": "Wkład: oprocentowanie oszczędności przed podatkiem, % rocznie"}},
       ["cel"]),
]
FUNKCJE = {n["name"]: globals()[n["name"]] for n in NARZEDZIA}
SCIEZKI_PORTALU = {"oblicz_od_celu": "nadplata-kredytu"}
