"""Narzędzia v12.0 (119-122): podatek od najmu, roczny PIT-38 z samych sum, archiwum stóp, kursów i złota, waloryzacja konta w ZUS.

Podatki liczy pakiet reguł 5.4 (`ryczalt_najmu`, `pit38_rok`). Archiwa czytają gotowy plik ze skryptu scripts/zbuduj_archiwa_2027.py.
Teksty dla człowieka: szkic przed redakcją.
"""
from __future__ import annotations

import json
import re
from importlib import resources

from . import reguly as R
from .narzedzia import _LICZBA, _calkowita, _jest, _liczba, _tak, _wybor, _z_portalem
from .narzedzia_v7 import ROK, _krok, _lista_obiektow, _n, _odp7, _pr, _zl
from .podwyzka import D as CENY
from .reguly.funkcje import _pit_od_2022

STATUS_OPISU = "szkic przed redakcją"
_wczytaj = lambda p: json.loads(resources.files(__package__).joinpath(f"dane/{p}").read_text(encoding="utf-8"))
ARCHIWA = _wczytaj("archiwa_2000_2026.json")
SERIE = ARCHIWA["serie"]
NOWA_USTAWA = ("Ustawa zmieniająca m.in. ryczałt od najmu od 2027 r. (Dz.U. 2026 poz. 1585)", "https://api.sejm.gov.pl/eli/acts/DU/2026/1585/text.pdf")
EMERYTALNA = ("Ustawa o emeryturach i rentach z FUS (Dz.U. 2026 poz. 1533), art. 25 i 25a", "https://api.sejm.gov.pl/eli/acts/DU/2026/1533/text.pdf")
GUS_CENY = ("GUS, miesięczne wskaźniki cen", CENY["zrodlo"])
ZRODLA_SERII = {"nbp": [("NBP, archiwum stóp procentowych", "https://static.nbp.pl/dane/stopy/stopy_procentowe_archiwum.xml")], "wibor": [("Eurostat, WIBOR (irt_st_m)", "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/irt_st_m?format=JSON&geo=PL&int_rt=IRT_M3&int_rt=IRT_M6")],
                "zloto": [("NBP, cena złota od 2013 r.", "https://api.nbp.pl/api/cenyzlota"), ("Bank Światowy, cena uncji do 2012 r.", "https://www.worldbank.org/en/research/commodity-markets")]}
KURSY = [("NBP, kursy średnie z tabeli A", "https://api.nbp.pl/api/exchangerates/rates/a")]


# ================================================================ 119. ryczałt od najmu
@_z_portalem
def podatek_od_najmu_2027(args: dict) -> dict:
    if _jest(args, "czynsz_mies") == _jest(args, "przychod_rok"):
        raise ValueError("podaj jedno z dwóch: `czynsz_mies` albo `przychod_rok`")
    mies = _calkowita(args, "miesiecy", 12, minimum=1, maksimum=12)
    przychod = _liczba(args, "przychod_rok", minimum=0, maksimum=1e8) if _jest(args, "przychod_rok") else _liczba(args, "czynsz_mies", minimum=0, maksimum=1e7) * mies
    para, powiazany = _tak(args, "malzonkowie_razem"), _tak(args, "najemca_to_twoja_firma")
    w = R.ryczalt_najmu(ROK, przychod, para, powiazany)
    p = _pit_od_2022(ROK)
    prog, nizsza = p["najem_prog_malzonkow" if para else "najem_prog"], p["najem_proc"][0]
    wyzsza = p["najem_powiazany_proc"] if powiazany else p["najem_proc"][1]
    do_progu, ponad = min(w["podstawa"], prog), max(w["podstawa"] - prog, 0)
    zostaje = przychod - w["podatek"]
    wynik = {"podatek": w["podatek"], "zostaje_po_podatku": zostaje, "przychod": przychod, "podstawa": w["podstawa"], "prog": prog, "ponad_prog": ponad, "stawka_do_progu_proc": nizsza, "stawka_ponad_prog_proc": wyzsza,
             "srednio_proc": 100 * w["podatek"] / przychod if przychod else 0.0, "status_opisu": STATUS_OPISU}
    kroki = [_krok("Przychód z najmu w roku", "sam czynsz, bez odejmowania kosztów", przychod), _krok("Część do progu", f"{_zl(do_progu)} × {_pr(nizsza)}", do_progu * nizsza / 100), _krok("Część ponad próg", f"{_zl(ponad)} × {_pr(wyzsza)}", ponad * wyzsza / 100),
             _krok("Podatek", "zaokrąglony do złotówki", w["podatek"])]
    uwagi = ["Dotyczy najmu prywatnego, poza firmą. Rat kredytu, remontu i odpisów od podatku nie odejmiesz.", "Opłaty za prąd, wodę i czynsz do spółdzielni nie są przychodem, jeśli umowa mówi, że płaci je najemca."]
    if para:
        uwagi.append("Próg 200 000 zł działa, gdy cały najem rozlicza jedno z małżonków i złożyliście o tym oświadczenie.")
    if powiazany:
        uwagi.append("Od 2027 roku stawka 15% ponad próg dotyczy najmu firmie powiązanej z Tobą, np. Twojej spółce. Liczymy tak, jakby cały przychód pochodził od niej.")
    return _odp7(wynik, w["podatek"], kroki, [("ryczalt", "art. 12 ust. 1 pkt 4")], uwagi, [NOWA_USTAWA] if powiazany else [])


# ================================================================ 120. PIT-38 z sum rocznych
@_z_portalem
def pit38_z_podsumowania_2027(args: dict) -> dict:
    zysk = _liczba(args, "wynik_ze_sprzedazy", 0, minimum=-1e9, maksimum=1e9)
    starsze = [{"rok": _calkowita(x, "rok", minimum=2000, maksimum=2100), "kwota": _liczba(x, "kwota", minimum=0, maksimum=1e9), "odliczono": _liczba(x, "odliczono", 0, minimum=0, maksimum=1e9), "jednorazowo": _tak(x, "jednorazowo")} for x in _lista_obiektow(args, "straty", maks=20)]
    umowy, dyw = R.REGULY["gielda"][str(ROK)]["dywidendy_umowa_proc"], []
    for x in _lista_obiektow(args, "dywidendy", maks=500):
        kraj = str(x.get("kraj") or "").strip().upper()
        umowa = _liczba(x, "umowa_proc", minimum=0, maksimum=60) if _jest(x, "umowa_proc") else {k.upper(): v for k, v in umowy.items()}.get(kraj)
        pobrano = _liczba(x, "pobrano_proc", 0, minimum=0, maksimum=60)
        if umowa is None and pobrano:
            raise ValueError("przy dywidendzie z zagranicy podaj `kraj` USA albo `umowa_proc`, czyli stawkę z umowy podatkowej z krajem spółki")
        dyw.append({"kwota": _liczba(x, "kwota_zl", minimum=0, maksimum=1e9), "pobrano_proc": pobrano, "umowa_proc": umowa})
    if not zysk and not dyw:
        raise ValueError("podaj `wynik_ze_sprzedazy` albo `dywidendy`")
    w = R.pit38_rok(ROK, zysk, starsze, dyw)
    kroki = [_krok("Wynik ze sprzedaży", "zysk albo strata za cały rok", zysk), _krok("Odliczona strata z lat poprzednich", "najwyżej tyle, ile zysku", w["odliczona_strata"]), _krok("Podatek od zysku", "19% po odliczeniu straty", w["podatek_od_zysku"]),
             _krok("Podatek od dywidend", f"19% z {_zl(w['dywidendy'])} minus {_zl(w['odliczenie'])} zapłacone za granicą", w["podatek_od_dywidend"]), _krok("Razem w PIT-38", "obie kwoty", w["podatek"])]
    uwagi = ["Dywidendy wpisz w złotych, po średnim kursie NBP z ostatniego dnia roboczego przed wypłatą. Dywidend polskich spółek tu nie wpisuj, podatek od nich pobiera biuro maklerskie."]
    if zysk < 0:
        uwagi.append(f"Strata {_zl(-zysk)} nie zmniejsza podatku od dywidend. Odliczysz ją od zysków ze sprzedaży w 5 kolejnych latach.")
    if w["przepada"] > 0:
        uwagi.append(f"{_zl(w['przepada'])} pobrane za granicą ponad stawkę z umowy nie wraca w polskim PIT. Przy spółkach z USA wystarczy wcześniej złożyć u maklera formularz W-8BEN.")
    return _odp7({**w, "status_opisu": STATUS_OPISU}, w["podatek"], kroki, [("pit", "art. 30b, art. 30a ust. 1 pkt 4 i ust. 9 oraz art. 9 ust. 3 i 6")], uwagi)


# ================================================================ 121. archiwum stóp, kursów i złota
def _miesiac(args: dict, klucz: str) -> int:
    t = str(args.get(klucz) or "").strip()
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", t):
        raise ValueError(f"`{klucz}` podaj jako RRRR-MM, np. 2008-07")
    nr = lambda x: int(x[:4]) * 12 + int(x[5:]) - 1
    if not nr(ARCHIWA["od"]) <= nr(t) <= nr(ARCHIWA["do"]):
        raise ValueError(f"archiwum ma miesiące od {ARCHIWA['od']} do {ARCHIWA['do']}")
    return nr(t) - nr(ARCHIWA["od"])


@_z_portalem
def archiwum_stop_kursow_zlota_pl(args: dict) -> dict:
    co = _wybor(args, "co", tuple(SERIE))
    s, a = SERIE[co], _miesiac(args, "miesiac")
    b = _miesiac(args, "do_miesiaca") if _jest(args, "do_miesiaca") else None
    if b is not None and b <= a:
        raise ValueError("`do_miesiaca` musi być później niż `miesiac`")
    procent = s["jednostka"].startswith("%")
    pokaz = lambda x: _pr(x) if procent else f"{x:.{2 if co.startswith('zloto') else 4}f} zł".replace(".", ",")
    v = s["wartosci"]
    wynik = {"co": s["nazwa"], "jednostka": s["jednostka"], "miesiac": args["miesiac"], "wartosc": v[a]}
    kroki = [_krok(s["nazwa"][0].upper() + s["nazwa"][1:], str(args["miesiac"]), pokaz(v[a]))]
    if b is not None:
        okno = v[a:b + 1]
        zmiana = v[b] - v[a] if procent else 100 * (v[b] / v[a] - 1)
        wynik |= {"do_miesiaca": args["do_miesiaca"], "wartosc_na_koncu": v[b], "zmiana_pp" if procent else "zmiana_proc": zmiana, "najmniej": min(okno), "najwiecej": max(okno), "srednio": sum(okno) / len(okno), "miesiecy": len(okno)}
        kroki += [_krok("Na końcu okresu", str(args["do_miesiaca"]), pokaz(v[b])), _krok("Zmiana", "koniec minus początek" if procent else "koniec ÷ początek - 1", f"{zmiana:.2f} pkt proc.".replace(".", ",") if procent else _pr(zmiana))]
    zr = ZRODLA_SERII.get(co.split("_")[0], KURSY) + (KURSY if co.startswith("zloto") else [])
    uwagi = ["To dane z przeszłości, a nie prognoza."] + (["Do PIT potrzebny jest kurs z konkretnego dnia. Poda go `kurs_nbp_d1_pl`."] if co[:3] in ("eur", "usd", "chf") else [])
    if co.startswith("wibor"):
        uwagi.append("WIBOR pochodzi z Eurostatu. W kilku miesiącach, np. w kwietniu 2000, różni się od danych administratora wskaźnika.")
    return _odp7({**wynik, "status_opisu": STATUS_OPISU}, 0, kroki, [], uwagi, zr)


# ================================================================ 122. waloryzacja konta i subkonta w ZUS
def _wzrost_cen(od: int, do: int) -> float:
    """ceny od grudnia przed rokiem `od` do grudnia roku `do`"""
    return ARCHIWA["ceny_w_grudniu"][str(do)] / ARCHIWA["ceny_w_grudniu"][str(od - 1)]


@_z_portalem
def waloryzacja_konta_zus_pl(args: dict) -> dict:
    kwota = _liczba(args, "kwota", 100_000, minimum=0.01, maksimum=1e8)
    gdzie = _wybor(args, "gdzie", ("konto", "subkonto"), "konto")
    lata = sorted(map(int, ARCHIWA[gdzie]))
    od = _calkowita(args, "zapisane_na_poczatku_roku", minimum=lata[0], maksimum=lata[-1])
    do = _calkowita(args, "ostatni_rok_waloryzacji", lata[-1], minimum=od, maksimum=lata[-1])
    x, tabela = round(kwota, 2), []
    for r in range(od, do + 1):
        w = ARCHIWA[gdzie][str(r)]
        x = round(x * w["proc"] / 100 + 1e-9, 2)
        tabela.append({"za_rok": r, "wskaznik_proc": w["proc"], "stan": x, "akt": w["akt"], "url": w["url"]})
    ceny = _wzrost_cen(od, do)
    realnie = 100 * (x / kwota / ceny - 1)
    wynik = {"stan_konta": x, "przybylo": round(x - kwota, 2), "wzrost_proc": 100 * (x / kwota - 1), "waloryzacji": len(tabela), "ostatnia_od": f"{do + 1}-06-01", "wzrost_cen_proc": 100 * (ceny - 1), "ponad_wzrost_cen_proc": realnie, "lata": tabela, "status_opisu": STATUS_OPISU}
    kroki = [_krok("Zapisane w ZUS", f"na początku {od} roku", kwota), _krok("Po waloryzacjach", f"{len(tabela)} wskaźników, za lata {od}-{do}", x), _krok("Te same zakupy", f"wzrost cen GUS od grudnia {od - 1} do grudnia {do}", kwota * ceny)]
    akty = list(dict.fromkeys((t["akt"], t["url"]) for t in tabela))
    prawo = ([("zus", "art. 40c i 40d")], []) if gdzie == "subkonto" else ([], [EMERYTALNA])
    return _odp7(wynik, x - kwota, kroki, prawo[0], ["To zapis na koncie, a nie pieniądze do wypłaty. Dopiero przy przejściu na emeryturę zamieni się w miesięczną kwotę.", "Składki opłacone w ciągu roku dostają pierwszą waloryzację dopiero za następny rok.", "Wcześniejsze wskaźniki nie mówią, ile wyniosą następne."],
                 prawo[1] + akty + [GUS_CENY])


_MIES = {"type": "string", "description": "RRRR-MM, od 2000-01 do 2026-11"}
NARZEDZIA = [
    _n("podatek_od_najmu_2027", "Podatek od najmu mieszkania w 2027 roku", "Liczy ryczałt od najmu prywatnego: 8,5% do progu i 12,5% powyżej, próg 200 000 zł dla małżonków i stawkę 15% ponad próg od 2027 roku, gdy najemcą jest powiązana z Tobą firma.",
       {"czynsz_mies": {**_LICZBA, "description": "Czynsz dla Ciebie, zł na miesiąc"}, "przychod_rok": {**_LICZBA, "description": "Zamiast czynszu: przychód z najmu w roku, zł"}, "miesiecy": {"type": "integer", "default": 12, "description": "Ile miesięcy wynajmujesz"},
        "malzonkowie_razem": {"type": "boolean", "default": False, "description": "Cały najem rozlicza jedno z małżonków, po złożeniu oświadczenia"}, "najemca_to_twoja_firma": {"type": "boolean", "default": False, "description": "Czynsz płaci firma powiązana z Tobą, np. Twoja spółka"}}),
    _n("pit38_z_podsumowania_2027", "PIT-38 za 2027 rok z samych sum", "Liczy podatek, gdy znasz już roczny zysk albo stratę ze sprzedaży i kwoty dywidend. Odlicza straty z poprzednich lat i podatek zapłacony za granicą, a przy braku W-8BEN podaje kwotę, która przepada.",
       {"wynik_ze_sprzedazy": {**_LICZBA, "default": 0, "description": "Zysk albo strata (z minusem) za rok, zł"},
        "straty": {"type": "array", "items": {"type": "object", "properties": {"rok": {"type": "integer"}, "kwota": _LICZBA, "odliczono": {**_LICZBA, "default": 0}, "jednorazowo": {"type": "boolean", "default": False}}, "required": ["rok", "kwota"]}},
        "dywidendy": {"type": "array", "items": {"type": "object", "properties": {"kwota_zl": {**_LICZBA, "description": "Brutto, w złotych"}, "kraj": {"type": "string", "description": "Np. USA"}, "pobrano_proc": {**_LICZBA, "default": 0, "description": "Podatek pobrany za granicą, %"}, "umowa_proc": {**_LICZBA, "description": "Stawka z umowy podatkowej, dla krajów innych niż USA"}}, "required": ["kwota_zl"]}}}),
    _n("archiwum_stop_kursow_zlota_pl", "Archiwum od 2000 roku: stopa NBP, WIBOR, euro, dolar, frank, złoto", "Podaje stopę NBP, WIBOR, kurs waluty albo cenę grama złota w wybranym miesiącu od stycznia 2000 do listopada 2026. Z drugim miesiącem liczy zmianę, najniższą i najwyższą wartość oraz średnią.",
       {"co": {"type": "string", "enum": list(SERIE), "description": "Końcówka `koniec` to ostatni dzień miesiąca, `srednia` to średnia miesiąca"}, "miesiac": _MIES, "do_miesiaca": {**_MIES, "description": "Koniec okresu, RRRR-MM. Bez niego dostaniesz jeden miesiąc"}}, ["co", "miesiac"]),
    _n("waloryzacja_konta_zus_pl", "Ile urosły pieniądze zapisane w ZUS", "Przelicza kwotę z konta albo subkonta w ZUS przez wszystkie roczne waloryzacje, z numerem Monitora Polskiego przy każdej, i porównuje wynik ze wzrostem cen GUS.",
       {"kwota": {**_LICZBA, "default": 100000, "description": "Kwota zapisana w ZUS, zł"}, "zapisane_na_poczatku_roku": {"type": "integer", "description": "Rok, od 2000 na koncie i od 2011 na subkoncie"}, "gdzie": {"type": "string", "enum": ["konto", "subkonto"], "default": "konto"},
        "ostatni_rok_waloryzacji": {"type": "integer", "default": 2025}}, ["zapisane_na_poczatku_roku"]),
]
FUNKCJE = {n["name"]: globals()[n["name"]] for n in NARZEDZIA}
SCIEZKI_PORTALU = {"podatek_od_najmu_2027": "mieszkanie-na-wynajem-vs-edo-i-etf-polska", "pit38_z_podsumowania_2027": "pit-38-etf-fifo-dywidendy", "archiwum_stop_kursow_zlota_pl": "badania/30-lat-inflacji-w-polsce", "waloryzacja_konta_zus_pl": "kalkulator-emerytura-zus-luka"}
