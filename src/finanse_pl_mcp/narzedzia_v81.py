"""Narzędzia v8.1: gmina, pensja w innym mieście i podatki z całego roku według budżetu na 2027 rok.

Dane i wzory są te same co na policzfinanse.pl. Moduł ładuje i rejestruje `narzedzia.py`.
"""
from __future__ import annotations

import math
import re
import unicodedata
from functools import lru_cache

from . import reguly as R

from .narzedzia import _LICZBA, _jest, _liczba, _tak, _wybor, _z_portalem
from .narzedzia_v7 import AKTY, ROK, _bisekcja, _krok, _n, _odp7, _pr, _wczytaj, _zl, brutto_z_netto

GMINY, KOSZTY, BUDZET = _wczytaj("gminy_2027.json"), _wczytaj("koszty_18_miast.json"), _wczytaj("budzet_panstwa_2027.json")
AKTY.update({"budzet": ("Ustawa budżetowa na 2027 r. (tekst Sejmu, druk 3150)", BUDZET["ustawa"])})


def _bez_ogonkow(t: str) -> str:
    t = "".join(c for c in unicodedata.normalize("NFD", t.lower().replace("ł", "l")) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


# ================================================================ 98. gmina
_TYP = {"1": "miasto", "2": "gmina wiejska", "3": "gmina miejsko-wiejska"}
_NR = {t: i for i, t in enumerate(GMINY["teryt"])}
_KLUCZE = [(_bez_ogonkow(n), " " + _bez_ogonkow(f"{n} {GMINY['powiaty'].get(t[:4], '')} {GMINY['woj'][t[:2]]}")) for t, n in zip(GMINY["teryt"], GMINY["nazwa"])]


def _odleglosc(a: str, b: str, maks: int) -> int:
    """ile liter trzeba zmienić, liczone tylko do `maks`"""
    if abs(len(a) - len(b)) > maks:
        return maks + 1
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        w = [i]
        for j, y in enumerate(b, 1):
            w.append(min(p[j] + 1, w[j - 1] + 1, p[j - 1] + (x != y)))
        if min(w) > maks:
            return maks + 1
        p = w
    return p[-1]


def szukaj_gminy(tekst: str, ile: int = 8) -> list[int]:
    """Kolejność: ta sama nazwa, początek nazwy, słowa z nazwy, powiatu i województwa, a gdy nic nie pasuje, literówki. Większe gminy wyżej."""
    q = re.sub(r"^(gmina|miasto) (?=.)", "", _bez_ogonkow(tekst))
    if not q:
        return []
    wynik = [(0 if n == q else 1 if n.startswith(q) else 2, i) for i, (n, k) in enumerate(_KLUCZE) if n.startswith(q) or all(f" {s}" in k for s in q.split(" "))]
    if not wynik and len(q) >= 4:
        maks = 2 if len(q) >= 7 else 1
        wynik = [(o, i) for i, (n, _) in enumerate(_KLUCZE) if (o := _odleglosc(q, n, maks)) <= maks]
    return [i for _, i in sorted(wynik, key=lambda x: (x[0], -GMINY["osoby"][x[1]], x[1]))[:ile]]


def _pelna_nazwa(i: int) -> str:
    t, n = GMINY["teryt"][i], GMINY["nazwa"][i]
    p = GMINY["powiaty"].get(t[:4])
    return f"{n} ({_TYP[t[6]]}, powiat {p})" if p else f"{n} (miasto na prawach powiatu)"


@lru_cache(maxsize=8)
def _kolumna(k: str) -> tuple:
    return tuple(sorted((v for v in GMINY[k] if v is not None), reverse=True))


def _miejsce(k: str, i: int) -> dict:
    """Miejsce od najwyższej wartości. Równe wartości mają to samo miejsce."""
    v, woj = GMINY[k][i], GMINY["teryt"][i][:2]
    w = [x for x, t in zip(GMINY[k], GMINY["teryt"]) if x is not None and t[:2] == woj]
    if v is None:
        return {"kraj": None, "z_kraju": len(_kolumna(k)), "wojewodztwo": None, "z_wojewodztwa": len(w), "mediana_kraju": _kolumna(k)[len(_kolumna(k)) // 2]}
    return {"kraj": 1 + sum(x > v for x in _kolumna(k)), "z_kraju": len(_kolumna(k)), "wojewodztwo": 1 + sum(x > v for x in w), "z_wojewodztwa": len(w), "mediana_kraju": _kolumna(k)[len(_kolumna(k)) // 2]}


@_z_portalem
def sprawdz_gmine_pl(args: dict) -> dict:
    t = str(args.get("nazwa_lub_teryt") or "").strip()[:100]
    if not t:
        raise ValueError("`nazwa_lub_teryt`: wpisz nazwę gminy, np. „Kleszczów”, albo 7 cyfr kodu TERYT")
    if t.isdigit():
        t = t.zfill(7) if len(t) == 6 else t
        if t not in _NR:
            raise ValueError(f"nie ma gminy z kodem {t}. Kod TERYT gminy ma 7 cyfr, np. 1001042")
        znalezione = [_NR[t]]
    else:
        znalezione = szukaj_gminy(t)
        if not znalezione:
            raise ValueError(f"nie znam gminy „{t}”. Sprawdź pisownię albo dopisz powiat")
    i, g = znalezione[0], GMINY
    granice, lud = i in _GRANICE, g["ludnosc"][i]
    wynik = {
        "teryt": g["teryt"][i], "nazwa": g["nazwa"][i], "rodzaj": _TYP[g["teryt"][i][6]], "powiat": g["powiaty"].get(g["teryt"][i][:4]) or None, "wojewodztwo": g["woj"][g["teryt"][i][:2]], "mieszkancow": g["osoby"][i],
        "podatki_gminy_na_osobe": g["dochody"][i], "wydatki_na_osobe": g["wydatki"][i], "dlug_na_osobe": g["dlug"][i], "dlug_proc_dochodow": g["dlugProc"][i],
        "ludnosc_zmiana_10_lat_proc": lud, "ludnosc_zmiana_od_2021_proc": g["od2021"][i], "saldo_przeprowadzek_na_1000": g["migracje"][i], "urodzenia_minus_zgony_na_1000": g["przyrost"][i], "zmiana_granic_od_2015": granice,
        "miejsca": {n: _miejsce(k, i) for n, k in (("podatki_gminy", "dochody"), ("ludnosc", "ludnosc"), ("wydatki", "wydatki"), ("dlug", "dlug"))},
        "inne_pasujace": [{"teryt": g["teryt"][j], "gmina": _pelna_nazwa(j)} for j in znalezione[1:]],
    }
    m = wynik["miejsca"]["podatki_gminy"]
    kroki = [_krok("Podatki gminy na mieszkańca", "7% podatku PIT i 1,6% CIT z gminy oraz podatki lokalne, przez liczbę mieszkańców", g["dochody"][i]), _krok("Miejsce w kraju", "od najwyższej kwoty", f"{m['kraj']} z {m['z_kraju']}"),
             _krok("Środkowa gmina w Polsce", "połowa gmin ma więcej, połowa mniej", m["mediana_kraju"]), _krok("Wydatki na mieszkańca", "wszystko, co gmina wydała w 2025 r.", g["wydatki"][i])]
    uwagi = ["Podatki gminy to udział w PIT i CIT na 2027 r. i podatki lokalne za 2025 r. To mój rachunek z danych MF i GUS. Ustawowego wskaźnika G nie ma od 2025 roku.",
             "Wysoka kwota zwykle znaczy dużą firmę na terenie gminy, a nie wysokie pensje mieszkańców.", "Rok 2015 GUS liczył od spisu z 2011 r., a 2025 od spisu z 2021 r., więc część zmiany ludności to poprawka spisowa."]
    if granice:
        uwagi.insert(0, "Ta gmina zmieniła granice po 2015 r. albo jest nowa, więc zmiana liczby mieszkańców miesza przeprowadzki z nowymi granicami.")
    if len(znalezione) > 1:
        uwagi.insert(0, "Pasuje więcej gmin, podaję największą z najlepiej pasujących. Resztę masz w `inne_pasujace`, użyj kodu TERYT.")
    if not wynik["powiat"]:
        uwagi.append("Miasto na prawach powiatu płaci też za zadania powiatu, więc wydaje więcej niż zwykła gmina.")
    return _odp7(wynik, g["dochody"][i], kroki, [], uwagi, [("Ministerstwo Finansów, dane gmin", u) for u in g["zrodla_mf"]] + [("GUS, ludność w gminach", u) for u in g["zrodla_gus"]])


_GRANICE = frozenset(GMINY["granice"])

# ================================================================ 99. pensja w innym mieście
MIASTA = {m["id"]: m for m in KOSZTY["miasta"]}
_MIASTA_PO_NAZWIE = {_bez_ogonkow(m["n"]): m for m in KOSZTY["miasta"]}
STATUSY = ("wynajem", "kredyt", "wlasne")
NAJEM_PROC, M2_NAJEM, M2_KREDYT, CZESC_KREDYTU, LATA_KREDYTU = 0.05, 45, 50, 0.8, 25


def _miasto(args: dict, klucz: str) -> dict:
    v = args.get(klucz)
    m = _MIASTA_PO_NAZWIE.get(_bez_ogonkow(v)) if isinstance(v, str) else None
    if not m:
        raise ValueError(f"`{klucz}`: wpisz jedno z 18 miast: {', '.join(x['n'] for x in KOSZTY['miasta'])}")
    return m


def koszt_domu(m: dict, status: str) -> float:
    """Miesięczny koszt mieszkania, do 10 zł, bo to wyliczenie, a nie cena z umowy."""
    if status == "wynajem":
        v = m["m2"] * M2_NAJEM * NAJEM_PROC / 12
    elif status == "kredyt":
        i, n = KOSZTY["kredyt"] / 1200, 12 * LATA_KREDYTU
        v = m["m2"] * M2_KREDYT * CZESC_KREDYTU * i / (1 - (1 + i) ** -n)
    else:
        v = 0.0
    return 10.0 * math.floor(v / 10 + 0.5)


def _drugi_prog(brutto: float) -> bool:
    e = R.etat_rok(ROK, brutto)
    return e["brutto"] - e["emerytalna_rentowa"] - e["chorobowa"] - 3000 > 120_000


@_z_portalem
def rownowaznik_pensji_18_miast(args: dict) -> dict:
    a, b = _miasto(args, "miasto_a"), _miasto(args, "miasto_b")
    netto, status = _liczba(args, "pensja_netto", minimum=100, maksimum=1e6), _wybor(args, "status_mieszkaniowy", STATUSY, "wynajem")
    drozej = _liczba(args, "reszta_drozsza_proc", 0, minimum=-50, maksimum=100)
    dom_a = _liczba(args, "mieszkanie_a", koszt_domu(a, status), minimum=0, maksimum=1e6)
    dom_b = _liczba(args, "mieszkanie_b", koszt_domu(b, status), minimum=0, maksimum=1e6)
    zostaje = netto - dom_a - a["b"]
    reszta = max(0.0, zostaje) * drozej / 100
    potrzeba = max(0.0, netto + dom_b - dom_a + b["b"] - a["b"] + reszta)
    brutto_a, brutto_b = brutto_z_netto(netto), brutto_z_netto(potrzeba) if potrzeba else 0.0
    prog_a, prog_b = _drugi_prog(brutto_a), bool(brutto_b) and _drugi_prog(brutto_b)
    wynik = {
        "miasto_a": a["n"], "miasto_b": b["n"], "status_mieszkaniowy": status, "potrzeba_netto": potrzeba, "potrzeba_brutto": brutto_b, "obecne_netto": netto, "obecne_brutto": brutto_a,
        "roznica_netto": potrzeba - netto, "roznica_netto_proc": 100 * (potrzeba / netto - 1), "roznica_brutto": brutto_b - brutto_a, "zostaje_po_mieszkaniu_i_bilecie": zostaje,
        "mieszkanie": {"a": dom_a, "b": dom_b}, "bilet_miesieczny": {"a": a["b"], "b": b["b"]}, "drugi_prog_pit": {"a": prog_a, "b": prog_b},
        "z_czego_roznica_brutto": {"mieszkanie": dom_b - dom_a, "bilet": b["b"] - a["b"], "reszta": reszta, "podatki_i_skladki": brutto_b - brutto_a - (potrzeba - netto)},
    }
    kroki = [_krok(f"Mieszkanie: {a['n']}", {"wynajem": f"{M2_NAJEM} m² × cena metra × 5% / 12", "kredyt": f"rata za 80% ceny {M2_KREDYT} m² na {LATA_KREDYTU} lat", "wlasne": "własne, bez raty i czynszu najmu"}[status], dom_a), _krok(f"Mieszkanie: {b['n']}", "ten sam sposób liczenia", dom_b),
             _krok("Zostaje po mieszkaniu i bilecie", f"{_zl(netto)} − {_zl(dom_a)} − {_zl(a['b'])}", zostaje), _krok(f"Potrzebna pensja na rękę: {b['n']}", "żeby zostało tyle samo", potrzeba), _krok("To samo brutto", "umowa o pracę, zasady na 2027 r.", brutto_b)]
    uwagi = ["Czynsz najmu to moje założenie: 5% ceny mieszkania rocznie. Prawdziwe ogłoszenie wpisz w `mieszkanie_a` i `mieszkanie_b`.",
             "Ceny w sklepach i usługach są tu takie same w obu miastach. Jeśli wiesz, że w drugim jest drożej, podaj `reszta_drozsza_proc`.", "Bilet według ceny dla mieszkańca z kartą miejską."]
    if prog_b and not prog_a:
        uwagi.insert(0, "Nowa pensja wchodzi w drugi próg PIT, więc brutto musi urosnąć mocniej niż kwota na rękę.")
    for m in {a["id"]: a, b["id"]: b}.values():
        if m.get("szac"):
            uwagi.append(f"{m['n']}: NBP nie podaje tu ceny metra, więc to szacunek z danych GUS.")
    zrodla = [("NBP, ceny mieszkań " + KOSZTY["kwartal"], "https://static.nbp.pl/dane/rynek-nieruchomosci/ceny_mieszkan.xlsx")] + [(f"Cennik biletów: {m['n']}", m["url"]) for m in {a["id"]: a, b["id"]: b}.values()]
    return _odp7(wynik, potrzeba, kroki, [("pit", "art. 27"), ("zus", "art. 22")], uwagi, zrodla)


# ================================================================ 100. na co idą podatki
FORMY = ("etat", "ryczalt", "liniowy", "skala")


def _miedzy(x: float, k: int) -> float:
    p = BUDZET["vat_punkty"]
    if x <= p[0][0]:
        return p[0][k]
    for q, r in zip(p, p[1:]):
        if x <= r[0]:
            return q[k] + (r[k] - q[k]) * (x - q[0]) / (r[0] - q[0])
    return p[-1][k]


def do_zlotowek(kwoty: list) -> list:
    """Kwoty do 1 zł tak, żeby suma zgadzała się co do złotówki."""
    w = [math.floor(k) for k in kwoty]
    brak = math.floor(math.fsum(kwoty) + 0.5) - sum(w)
    for i in sorted(range(len(kwoty)), key=lambda i: w[i] - kwoty[i])[:max(0, brak)]:
        w[i] += 1
    return w


def _rok_podatkow(kwota: float, forma: str, stawka: float) -> dict:
    if forma == "etat":
        e = R.etat_rok(ROK, kwota)
        return {"pit": e["pit"], "zdrowotna": e["zdrowotna"], "emerytalna": e["emerytalna_rentowa"], "inne": e["chorobowa"], "netto": e["netto"], "firma": e["koszt_firmy"] - e["brutto"], "przychod": e["brutto"]}
    f, z = R.firma_rok(ROK, forma, 12 * kwota, 0, "duzy", stawka), R.zus_firma(ROK, "duzy")
    emer = 12 * (z["emerytalna"] + z["rentowa"])
    return {"pit": f["pit"], "zdrowotna": f["zdrowotna"], "emerytalna": emer, "inne": f["spoleczne"] + f["fundusz_pracy"] - emer, "netto": f["netto"], "firma": 0.0, "przychod": 12 * kwota}


@_z_portalem
def na_co_ida_moje_podatki_2027(args: dict) -> dict:
    if _jest(args, "brutto_mies") == _jest(args, "netto_mies"):
        raise ValueError("podaj `brutto_mies` (pensja brutto albo faktura bez VAT) albo `netto_mies`, jedno z dwóch")
    forma, stawka, zakupy = _wybor(args, "forma", FORMY, "etat"), _liczba(args, "stawka_ryczaltu_proc", 12, minimum=2, maksimum=17), _tak(args, "z_vat_w_zakupach", True)
    if _jest(args, "brutto_mies"):
        kwota = _liczba(args, "brutto_mies", minimum=1000, maksimum=1e6)
    else:
        n = _liczba(args, "netto_mies", minimum=500, maksimum=5e5)
        kwota = brutto_z_netto(n) if forma == "etat" else _bisekcja(lambda x: _rok_podatkow(x, forma, stawka)["netto"] / 12 - n, 1.0, 4 * n + 10_000)
    r = _rok_podatkow(kwota, forma, stawka)
    if r["netto"] < 0:
        raise ValueError("ta kwota nie wystarcza nawet na składki firmy. Podaj wyższą")
    n = r["netto"] / 12
    vat = 12 * n * _miedzy(n, 1) * _miedzy(n, 2) if zakupy else 0.0
    samorzady = r["pit"] * BUDZET["pitSamorzady"]
    panstwo = r["pit"] - samorzady + vat
    dodatek = {"zdrowie": r["zdrowotna"], "emerytury": r["emerytalna"]}
    poz = [(g["id"], g["n"], panstwo * g["p"] + samorzady * g["s"] + dodatek.get(g["id"], 0.0)) for g in BUDZET["grupy"]]
    poz.append(("zasilki", "Zasiłki chorobowe" if forma == "etat" else "Zasiłki i Fundusz Pracy", r["inne"]))
    poz.sort(key=lambda x: -x[2])
    zl = do_zlotowek([x[2] for x in poz])
    razem = sum(zl)
    tys = do_zlotowek([1000 * k / razem for k in zl])
    wynik = {
        "forma": forma, "kwota_mies": kwota, "na_reke_mies": n, "razem_rok": razem, "razem_mies": razem / 12, "czesc_przychodu_proc": 100 * razem / r["przychod"],
        "pozycje": [{"id": i, "na_co": nazwa, "rok": k, "z_1000_zl": t} for (i, nazwa, _), k, t in zip(poz, zl, tys)],
        "skad": {"pit": r["pit"], "skladka_zdrowotna": r["zdrowotna"], "skladki_emerytalne_i_rentowe": r["emerytalna"], "pozostale_skladki": r["inne"], "vat_i_akcyza_szacunek": vat},
        "dokad": {"zus": r["emerytalna"] + r["inne"], "nfz": r["zdrowotna"], "samorzady": samorzady, "budzet_panstwa": panstwo}, "skladki_placone_przez_firme_dodatkowo": r["firma"],
    }
    p1 = wynik["pozycje"][0]
    kroki = [_krok("PIT", "zasady na 2027 r., cały rok", r["pit"]), _krok("Składki na ZUS i zdrowotna", "to, co schodzi z Twojej kwoty", r["emerytalna"] + r["inne"] + r["zdrowotna"])]
    kroki += [_krok("VAT i akcyza w zakupach", "szacunek z danych GUS i Eurostatu", vat)] if zakupy else []
    kroki += [_krok("Razem w roku", "suma podatków i składek", razem), _krok(f"Najwięcej idzie na: {p1['na_co']}", f"{p1['z_1000_zl']} zł z każdego 1000 zł", p1["rok"])]
    uwagi = [f"PIT dzielę: {_pr(100 * BUDZET['pitSamorzady'])} dostają gminy, powiaty i województwa, a reszta zostaje w budżecie państwa. Budżet dzielę tak, jak zapisano wydatki na 2027 rok.",
             "Nikt nie znaczy Twojej złotówki. Podatki idą do wspólnego worka, a ja dzielę je tak jak cały worek. Budżet wydaje też pieniądze pożyczone.",
             "Ustawa budżetowa na 2027 r. w wersji uchwalonej przez Sejm 4 grudnia 2026 r. Na dzień danych czekała na podpis Prezydenta.", "Bez ulg, PPK i kosztów firmy. Firma na pełnych składkach ZUS."]
    if forma == "etat":
        uwagi.append("Firma płaci za Ciebie jeszcze własne składki. Są w `skladki_placone_przez_firme_dodatkowo`, a nie w sumie.")
    return _odp7(wynik, razem, kroki, [("budzet", ""), ("pit", "art. 27"), ("zus", "art. 22"), ("zdrowotna", "art. 79")] + ([("ryczalt", "art. 12")] if forma == "ryczalt" else []), uwagi,
                 [("Uzasadnienie do budżetu na 2027 r.", BUDZET["uzasadnienie"]), ("Ministerstwo Finansów, wydatki samorządów", BUDZET["samorzady"])])


# ================================================================ rejestr
_MIASTO = {"type": "string", "enum": [m["n"] for m in KOSZTY["miasta"]]}
NARZEDZIA = [
    _n("sprawdz_gmine_pl", "Twoja gmina: podatki, wydatki, dług i liczba mieszkańców", "Dla każdej z 2479 gmin podaje podatki gminy, wydatki i dług na mieszkańca, zmianę liczby ludności i miejsce w kraju oraz w województwie. Rozpoznaje nazwę bez polskich znaków, z literówką albo kod TERYT.",
       {"nazwa_lub_teryt": {"type": "string", "description": "Np. Kleszczów, Dobra szczecińska albo 1001042"}}, ["nazwa_lub_teryt"]),
    _n("rownowaznik_pensji_18_miast", "Pensja w innym mieście: ile musisz zarabiać, żeby zostało tyle samo", "Porównuje dwa z 18 miast wojewódzkich i liczy pensję na rękę i brutto, przy której po mieszkaniu i bilecie zostaje tyle samo co dziś. Uwzględnia drugi próg PIT.",
       {"miasto_a": {**_MIASTO, "description": "Gdzie mieszkasz"}, "miasto_b": {**_MIASTO, "description": "Dokąd się przenosisz"}, "pensja_netto": {**_LICZBA, "description": "Dzisiejsza pensja na rękę, zł miesięcznie"},
        "status_mieszkaniowy": {"type": "string", "enum": list(STATUSY), "default": "wynajem", "description": "wlasne = bez raty i najmu"}, "mieszkanie_a": {**_LICZBA, "description": "Twój prawdziwy czynsz albo rata dziś, zł"},
        "mieszkanie_b": {**_LICZBA, "description": "Czynsz albo rata w drugim mieście, zł"}, "reszta_drozsza_proc": {**_LICZBA, "default": 0, "description": "O ile % droższe jest tam całe pozostałe życie"}}, ["miasto_a", "miasto_b", "pensja_netto"]),
    _n("na_co_ida_moje_podatki_2027", "Na co idą Twoje podatki w 2027 roku", "Liczy PIT, składki i VAT z zakupów za cały rok i dzieli je według ustawy budżetowej na 2027 r., ZUS, NFZ i wydatków samorządów: zdrowie, emerytury, wojsko, szkoły, odsetki od długu i 12 innych pozycji. Suma zgadza się co do złotówki.",
       {"brutto_mies": {**_LICZBA, "description": "Pensja brutto albo faktura bez VAT, zł miesięcznie"}, "netto_mies": {**_LICZBA, "description": "Zamiast brutto: kwota na rękę, zł"}, "forma": {"type": "string", "enum": list(FORMY), "default": "etat", "description": "etat albo podatek firmy"},
        "stawka_ryczaltu_proc": {**_LICZBA, "default": 12}, "z_vat_w_zakupach": {"type": "boolean", "default": True, "description": "Dolicza szacunek VAT i akcyzy"}}),
]
FUNKCJE = {n["name"]: globals()[n["name"]] for n in NARZEDZIA}
SCIEZKI_PORTALU = {"sprawdz_gmine_pl": "mapa-gmin-3d", "rownowaznik_pensji_18_miast": "ile-warta-pensja-w-innym-miescie", "na_co_ida_moje_podatki_2027": "twoj-rachunek-od-panstwa-2027"}
