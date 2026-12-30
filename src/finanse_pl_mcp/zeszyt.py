"""Plik Zeszytu Finansowego jako źródło liczb dla własnego asystenta AI: tylko odczyt, wyłączone, dopóki nie podasz pliku.

    finanse-pl-mcp --zeszyt-file D:/finanse/plan.zeszyt [--zeszyt-zaokraglaj]

Trzy zasady, których pilnują testy:
1. Plik otwieramy wyłącznie do odczytu. Zmiana wraca jako propozycja (JSON Patch), nic jej nie zapisuje.
2. Z pliku wychodzą tylko liczby i słowa z list w tym module. Imiona, nazwy kont, celów i pozycji, numery i notatki
   nigdy nie trafiają do odpowiedzi, więc nie wyciekną i nie mogą udawać polecenia dla asystenta.
3. Liczy ten moduł i paczka reguł, nie model językowy.

Rachunki idą na tym komputerze, ale odpowiedź czyta asystent, więc zwrócone kwoty trafiają do dostawcy jego modelu.
"""
from __future__ import annotations

import hashlib
import json
import math

from . import reguly as R
from . import narzedzia as _  # noqa: F401  najpierw główny moduł, bo v7 i v8 importują z niego wzajemnie
from .narzedzia_v7 import OFERTA_MF, ROK, _krok, _odp7, _pr, _zl
from .narzedzia_v8 import KURSY

MAKS_BAJTOW, MAKS_KWOTA, MAKS_POZYCJI = 20_000_000, 1e9, 2000
OKI_RAZEM, OKI_OSZCZ = R.REGULY["oki"][str(ROK)]["limit_laczny"], R.REGULY["oki"][str(ROK)]["limit_oszczednosci"]
WALUTY = ("EUR", "USD")
SZYFR = "-enc-v1"     # końcówka formatu kopii z hasłem
FORMY = {"brak": None, "skala12": 12, "skala32": 32, "liniowy": 19, "ryczalt": None}
DLUGI = {"karta": "karta kredytowa", "gotowka": "kredyt gotówkowy", "raty0": "raty 0%", "hipoteka": "kredyt na mieszkanie", "leasing": "leasing", "auto": "kredyt samochodowy"}
KONTA = ("zwykle", "ike", "ikze", "oki", "ppk")
RODZAJE = ("splac_dlug", "nadplac_kredyt", "wplac_ikze", "wplac_ike", "zmien_wydatki", "zmien_odkladane", "zmien_pensje", "zapisz_do_ppk")
DO_DOSTAWCY = "Kwoty z tej odpowiedzi widzi dostawca Twojego asystenta AI. Imiona, nazwy, numery i notatki zostały w pliku."


def _gr(x: float) -> float:
    return math.floor(x * 100 + 0.5 + 1e-7) / 100


def _n(x, lo: float = 0.0, hi: float = MAKS_KWOTA) -> float:
    """liczba w zakresie albo 0; napisy, NaN i bool nie przechodzą"""
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and lo <= x <= hi else 0.0


def _o(x) -> dict:
    return x if isinstance(x, dict) else {}


def _l(x) -> list:
    return [y for y in x[:MAKS_POZYCJI] if isinstance(y, dict)] if isinstance(x, list) else []


def _kurs(waluta: str) -> float:
    """ostatni kurs średni NBP z paczki, tylko gdy w pliku nie ma własnego"""
    return float(next(x for x in reversed(KURSY["kursy"][waluta]) if x))


def czytaj(sciezka: str) -> dict:
    """Plan z pliku: same liczby i słowa z list. Komunikaty nie podają ścieżki, bo bywa w niej nazwisko."""
    try:
        with open(sciezka, "rb") as f:
            surowe = f.read(MAKS_BAJTOW + 1)
    except OSError:
        raise ValueError("nie mogę otworzyć pliku Zeszytu. Sprawdź ścieżkę w ustawieniach asystenta") from None
    if len(surowe) > MAKS_BAJTOW:
        raise ValueError("plik jest za duży na Zeszyt")
    try:
        d = json.loads(surowe.decode("utf-8-sig"))
    except (ValueError, RecursionError):
        raise ValueError("to nie jest plik Zeszytu albo jest ucięty") from None
    if not isinstance(d, dict):
        raise ValueError("to nie jest plik Zeszytu")
    owiniety = d.get("format") == "zeszyt-finansowy"
    s = _o(d.get("stan")) if owiniety else d
    if str(d.get("format", "")).endswith(SZYFR):
        raise ValueError("ten plik jest zabezpieczony hasłem. Hasła nie podawaj asystentowi. Zapisz w Zeszycie kopię bez hasła i wskaż ją")
    if "plan" not in s or "osoby" not in s:
        raise ValueError("w pliku nie ma planu. Zapisz go w Zeszycie jeszcze raz")
    if owiniety and _n(d.get("wersja")) > 1:
        raise ValueError("plik pochodzi z nowszej wersji Zeszytu. Zaktualizuj polski-finanse-mcp")
    p, portfel, dochod, obl = _o(s["plan"]), _o(s.get("portfel")), _o(s.get("dochod")), _o(s.get("obligacje"))
    kursy = {w: _n(_o(portfel.get("kursy")).get(w)) for w in WALUTY}
    para, doch = s.get("tryb") == "para", _l(dochod.get("osoby"))
    osoby = []
    for i, x in enumerate(_l(s["osoby"])[: 2 if para else 1]):
        z = doch[i] if i < len(doch) else {}
        forma = x.get("forma") if isinstance(x.get("forma"), str) and x.get("forma") in FORMY else "brak"
        osoby.append({"wiek": int(_n(x.get("wiek"), 0, 120)), "forma": forma, "stawka": _n(x.get("stawkaRyczaltu"), 0, 1) * 100, "firma": x.get("firma") is True,
                      "etat": z.get("praca") == "uop", "brutto": _n(z.get("brutto"), 0, 1e6), "ppk": z.get("ppk") if z.get("ppk") in ("tak", "nie") else "nie-wiem",
                      "ike": _n(x.get("wplaconeIke")), "ikze": _n(x.get("wplaconeIkze")), "oki_oszcz": _n(x.get("okiOszcz")), "oki_kwal": _n(x.get("okiKwal"))})
    pozycje, bez_kursu = [], False
    for x in _l(portfel.get("pozycje")):
        w = x.get("waluta") if x.get("waluta") in WALUTY else "PLN"
        kurs = 1.0 if w == "PLN" else kursy[w] or _kurs(w)
        bez_kursu = bez_kursu or (w != "PLN" and not kursy[w])
        szt = 1.0 if x.get("sztuk") is None else _n(x.get("sztuk"))
        pozycje.append({"klasa": "obligacje" if x.get("klasa") == "obligacje" else "akcje", "konto": x.get("konto") if x.get("konto") in KONTA else "zwykle", "wartosc": _gr(szt * _n(x.get("cena")) * kurs)})
    kredyty = [{"saldo": _n(k.get("saldo")), "proc": _n(k.get("oprocentowanie"), 0, 1) * 100, "prowizja": _n(k.get("prowizja"), 0, 1) * 100, "miesiecy": int(_n(k.get("miesiecy"), 0, 600)),
                "wartosc": _n(k.get("wartosc")), "id": k.get("id")} for k in _l(s.get("kredyty"))]
    domy = _l(s.get("nieruchomosci"))
    podpiete = [n.get("kredyt") for n in domy]
    mieszkania = _n(portfel.get("nieruchomosci")) + sum(_n(n.get("wartosc")) for n in domy) + sum(k["wartosc"] for k in kredyty if k["id"] not in podpiete)
    for k in kredyty:
        del k["id"]
    zapisano = str(d.get("zapisano", ""))[:10] if owiniety else ""
    return {"sciezka_stanu": "/stan" if owiniety else "", "odcisk": hashlib.sha256(surowe).hexdigest()[:16], "przyklad": s.get("przyklad") is True, "para": para,
            "zapisano": zapisano if len(zapisano) == 10 and zapisano.replace("-", "").isascii() and zapisano.replace("-", "").isdigit() else None,
            "osoby": osoby, "wydatki": _n(p.get("wydatki")), "cel_poduszki_mies": _n(p.get("miesiacePoduszki"), 0, 600), "poduszka": _n(p.get("poduszka")), "odkladane": _n(p.get("odkladane")),
            "sa_pozycje": bool(pozycje), "inwestycje": _gr(sum(x["wartosc"] for x in pozycje)) if pozycje else _n(p.get("inwestycje")), "pozycje": pozycje, "bez_kursu": bez_kursu, "mieszkania": _gr(mieszkania),
            "obligacje": _gr(sum(100 * _n(z.get("sztuk"), 0, 1e7) for z in _l(obl.get("zakupy")))), "gotowka_oki": _n(obl.get("gotowkaOki")), "kredyty": kredyty,
            "dlugi": [{"rodzaj": DLUGI.get(x.get("rodzaj") if isinstance(x.get("rodzaj"), str) else "", "inny dług"), "saldo": _n(x.get("saldo")), "proc": _n(x.get("oprocentowanie"), 0, 2) * 100, "rata": _n(x.get("rata"))} for x in _l(_o(s.get("dlugi")).get("lista"))]}


def _odp(wynik: dict, zl: float, kroki: list, przepisy: list, uwagi: list, zrodla: list = ()) -> dict:
    return _odp7(wynik, zl, kroki, przepisy, uwagi, [*zrodla, ("Twój plik Zeszytu", "wskazany przy starcie serwera")])


# ---------------------------------------------------------------- rachunki
def majatek(z: dict) -> dict:
    dlugi = _gr(sum(x["saldo"] for x in z["kredyty"] + z["dlugi"]))
    aktywa = _gr(z["poduszka"] + z["inwestycje"] + z["obligacje"] + z["gotowka_oki"] + z["mieszkania"])
    return {"poduszka": z["poduszka"], "inwestycje": z["inwestycje"], "obligacje_skarbowe": z["obligacje"], "gotowka_na_oki": z["gotowka_oki"], "mieszkania": z["mieszkania"], "aktywa": aktywa, "dlugi": dlugi, "netto": _gr(aktywa - dlugi)}


def odsetki_rok(z: dict) -> float:
    """odsetki z 12 miesięcy przy dzisiejszych saldach, bez liczenia spłaty kapitału"""
    return _gr(sum(x["saldo"] * x["proc"] / 100 for x in z["kredyty"] + z["dlugi"]))


def _dochod(o: dict) -> float:
    if not (o["etat"] and o["brutto"]):
        return 0.0
    e = R.etat_rok(ROK, o["brutto"])
    return max(e["brutto"] - e["emerytalna_rentowa"] - e["chorobowa"] - 3000, 0.0)


def limity(o: dict) -> dict:
    k, oszcz = R.limity_kont(ROK, o["firma"]), min(o["oki_oszcz"], OKI_OSZCZ)
    return {"ike": {"limit": k["ike"], "wplacone": o["ike"], "zostalo": _gr(max(0.0, k["ike"] - o["ike"]))}, "ikze": {"limit": k["ikze"], "wplacone": o["ikze"], "zostalo": _gr(max(0.0, k["ikze"] - o["ikze"]))},
            "oki_bez_podatku": {"limit": OKI_RAZEM, "zajete": _gr(oszcz + o["oki_kwal"]), "zostalo": _gr(max(0.0, OKI_RAZEM - oszcz - o["oki_kwal"]))},
            "oki_czesc_oszczednosciowa": {"limit": OKI_OSZCZ, "zajete": oszcz, "zostalo": _gr(OKI_OSZCZ - oszcz)}}


def ulga_ikze(o: dict, x: float) -> float:
    """o ile mniejszy podatek za 2027 po wpłacie x; 0, gdy z pliku nie wynika dochód albo stawka"""
    if o["etat"] and o["brutto"]:
        d = _dochod(o)
        return float(R.ulga_ikze(ROK, d, o["ikze"] + x, firma=o["firma"])["mniej_podatku"] - R.ulga_ikze(ROK, d, o["ikze"], firma=o["firma"])["mniej_podatku"])
    st = o["stawka"] if o["forma"] == "ryczalt" else FORMY[o["forma"]]
    return _gr(x * st / 100) if st and o["firma"] else 0.0


def _porcje_ikze(o: dict) -> list:
    """[(kwota, stawka)] od najwyższej stawki: wpłata najpierw schodzi z drugiego progu, potem z pierwszego"""
    zostalo = limity(o)["ikze"]["zostalo"]
    if not (o["etat"] and o["brutto"]):
        st = o["stawka"] if o["forma"] == "ryczalt" else FORMY[o["forma"]]
        return [(zostalo, st)] if st and o["firma"] and zostalo else []
    d, out = max(_dochod(o) - o["ikze"], 0.0), []
    for prog, st in ((120_000, 32), (30_000, 12)):
        x = min(max(d - prog, 0.0), zostalo)
        if x > 0:
            out.append((x, st))
            d, zostalo = d - x, zostalo - x
    return out


def _wolne(z: dict, miesiecy: float) -> float:
    return _gr(max(z["poduszka"] - miesiecy * z["wydatki"], 0.0))


def ruchy(z: dict, miesiecy: float = 3, konto_proc: float = 0) -> dict:
    """Każda wolna złotówka idzie tam, gdzie w 12 miesięcy daje najwięcej, i jest liczona raz."""
    konto, wolne = konto_proc * 0.81, _wolne(z, miesiecy)
    out, tos = [], R.REGULY["obligacje"][str(ROK)]["serie"]["TOS"]["pierwsza_proc"]
    for i, o in enumerate(z["osoby"], 1):
        if o["ppk"] == "nie" and o["etat"] and o["brutto"] and o["wiek"] < 70:
            m = R.ppk_miesiac(ROK, o["brutto"], stawka_pit_proc=32 if _dochod(o) > 120_000 else 12)
            out.append({"id": f"ppk_{i}", "ruch": "Udział w PPK", "osoba": i, "zysk_w_12_mies_zl": _gr(12 * (m["firma"] - m["podatek_od_wplaty_firmy"]) + 490),
                        "rachunek": f"12 × ({_zl(m['firma'])} od firmy − {_zl(m['podatek_od_wplaty_firmy'])} PIT) + 250 zł + 240 zł",
                        "wymaga": f"pensja niższa o {_zl(m['nizsza_wyplata'])} miesięcznie; 250 zł tylko przy pierwszym zapisie"})
    miejsca = [(x["proc"] - konto, ("dlug", i), x["saldo"]) for i, x in enumerate(z["dlugi"], 1)] + [(x["proc"] - x["prowizja"] - konto, ("kredyt", i), x["saldo"]) for i, x in enumerate(z["kredyty"], 1)]
    miejsca += [(st, ("ikze", i), x) for i, o in enumerate(z["osoby"], 1) for x, st in _porcje_ikze(o)] + [(0.81 * tos - konto, ("obligacje", 0), math.inf)]
    dano, reszta = {}, wolne
    for st, gdzie, ile in sorted(miejsca, key=lambda m: (-m[0], m[1])):
        x = min(reszta, ile) if gdzie[0] != "obligacje" else reszta // 100 * 100
        if st > 0 and x > 0:
            dano[gdzie] = _gr(dano.get(gdzie, 0) + x)
            reszta = _gr(reszta - x)
    for (co, i), x in dano.items():
        if co == "ikze":
            r = {"id": f"ikze_{i}", "ruch": "Wpłata na IKZE", "osoba": i, "kwota": x, "zysk_w_12_mies_zl": ulga_ikze(z["osoby"][i - 1], x), "rachunek": f"zwrot PIT od {_zl(x)}", "wymaga": "pieniądze zamrożone do 65. urodzin, przy wypłacie 10% podatku"}
        else:
            d = z["dlugi"][i - 1] if co == "dlug" else z["kredyty"][i - 1] if co == "kredyt" else None
            st = 0.81 * tos if d is None else d["proc"] - d.get("prowizja", 0)
            nazwa = "Wolna gotówka w obligacjach TOS" if d is None else f"Spłata długu nr {i} ({d['rodzaj']})" if co == "dlug" else f"Nadpłata kredytu nr {i}"
            r = {"id": co if d is None else f"{co}_{i}", "ruch": nazwa, **({} if d is None else {"numer": i}), "kwota": x, "zysk_w_12_mies_zl": _gr(x * (st - konto) / 100), "rachunek": f"{_zl(x)} × ({_pr(st)} − {_pr(konto)} z konta)"}
        out.append(r)
    out = sorted((r for r in out if r["zysk_w_12_mies_zl"] >= 1), key=lambda r: (-r["zysk_w_12_mies_zl"], r["id"]))
    return {"ruchy": out, "wolna_gotowka": wolne, "zostaje_wolnej_gotowki": reszta, "poduszka_ktorej_nie_ruszam": _gr(min(z["poduszka"], miesiecy * z["wydatki"]))}


# ---------------------------------------------------------------- narzędzia
def _arg(a: dict, k: str, domyslnie, lo: float, hi: float) -> float:
    x = a.get(k, domyslnie)
    if x is None:
        raise ValueError(f"podaj `{k}`")
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or not lo <= x <= hi:
        raise ValueError(f"`{k}`: liczba od {lo:g} do {hi:g}")
    return float(x)


def _znane(a: dict, dozwolone: tuple) -> None:
    if set(a) - set(dozwolone):
        raise ValueError(f"nieznane pole. Możliwe: {', '.join(dozwolone) or 'żadne'}")


def _uwagi(z: dict) -> list:
    u = [DO_DOSTAWCY, "To rachunek z kwot wpisanych w Zeszycie, a nie porada inwestycyjna. Plik był tylko czytany."]
    if z["przyklad"]:
        u.append("W pliku jest zmyślona rodzina z przykładu, a nie prawdziwe dane.")
    if z["zapisano"] and z["zapisano"][:4] != str(ROK):
        u.append(f"Plik zapisano {z['zapisano']}. Limity są na {ROK} rok, więc wpłaty na IKE i IKZE z innego roku ich nie zmniejszają. Popraw je w Zeszycie.")
    if z["bez_kursu"]:
        u.append(f"Część pozycji jest w obcej walucie bez kursu w pliku. Przyjąłem kurs NBP z {KURSY['daty'][-1]}.")
    return u


def podsumuj_bilans(z: dict, a: dict) -> dict:
    _znane(a, ())
    m, w = majatek(z), z["wydatki"]
    wynik = {**m, "poduszka_miesiecy": round(z["poduszka"] / w, 1) if w else None, "cel_poduszki_miesiecy": z["cel_poduszki_mies"], "do_celu_poduszki_brakuje": _gr(max(z["cel_poduszki_mies"] * w - z["poduszka"], 0)), "wydatki_mies": w, "odkladane_mies": z["odkladane"],
             "odsetki_od_dlugow_rok": odsetki_rok(z), "kredyty": [{"numer": i, **{k: x[k] for k in ("saldo", "proc", "miesiecy")}} for i, x in enumerate(z["kredyty"], 1)], "inne_dlugi": [{"numer": i, **x} for i, x in enumerate(z["dlugi"], 1)],
             "inwestycje_wedlug_konta": {k: _gr(s) for k in KONTA if (s := sum(x["wartosc"] for x in z["pozycje"] if x["konto"] == k))}, "osob": len(z["osoby"])}
    kroki = [_krok("Co macie" if z["para"] else "Co masz", "poduszka + inwestycje + obligacje + gotówka na OKI + mieszkania", m["aktywa"]), _krok("Długi", "kredyty + inne długi", m["dlugi"]), _krok("Majątek netto", f"{_zl(m['aktywa'])} − {_zl(m['dlugi'])}", m["netto"])]
    return _odp(wynik, m["netto"], kroki, [], [*_uwagi(z), "Obligacje skarbowe liczę po 100 zł za sztukę, bez narosłych odsetek. Zeszyt pokazuje je z odsetkami i po podatku, więc jego kwota jest zwykle wyższa."])


def pokaz_top_5_ruchow_cfo(z: dict, a: dict) -> dict:
    _znane(a, ("poduszka_miesiecy", "oprocentowanie_konta"))
    mies, konto = _arg(a, "poduszka_miesiecy", 3, 0, 60), _arg(a, "oprocentowanie_konta", 0, 0, 30)
    r = ruchy(z, mies, konto)
    piec = r["ruchy"][:5]
    suma = _gr(sum(x["zysk_w_12_mies_zl"] for x in piec))
    brak = ["opłat Twoich funduszy, bo w pliku ich nie ma", "wspólnego PIT i refinansowania, bo wymagają Twojej decyzji albo oferty banku"]
    if any(o["ppk"] == "nie-wiem" and o["etat"] for o in z["osoby"]):
        brak.append("PPK, bo w Zeszycie jest odpowiedź „nie wiem”")
    wynik = {"ruchy": piec, "ile_znalazlem": len(r["ruchy"]), "razem_w_12_mies_zl": suma, **{k: r[k] for k in ("wolna_gotowka", "zostaje_wolnej_gotowki", "poduszka_ktorej_nie_ruszam")}, "nie_policzylem": brak}
    kroki = [_krok("Wolna gotówka", f"{_zl(z['poduszka'])} − {mies:g} × {_zl(z['wydatki'])}", r["wolna_gotowka"]), *[_krok(x["ruch"], x["rachunek"], x["zysk_w_12_mies_zl"]) for x in piec], _krok("Razem w 12 miesięcy", "suma ruchów", suma)]
    u = [*_uwagi(z), "To ranking z pierwszych 12 miesięcy. Przy długim horyzoncie kolejność może być inna.", "Ta sama złotówka nie jest liczona dwa razy."]
    splacone = {x["numer"]: x["kwota"] for x in r["ruchy"] if x["id"].startswith("dlug_")}
    drogie = [i for i, d in enumerate(z["dlugi"], 1) if d["proc"] >= 10 and d["saldo"] > splacone.get(i, 0)]
    if drogie and any(x["id"].startswith("ikze_") for x in piec):
        u.append(f"Dług nr {drogie[0]} na {_pr(z['dlugi'][drogie[0] - 1]['proc'])} kosztuje co roku, a zwrot z IKZE dostajesz raz i te pieniądze są zamrożone do 65. urodzin. Dług niespłacony w tym roku dalej zbiera odsetki.")
    if not r["wolna_gotowka"]:
        u.append(f"Nie ma wolnej gotówki ponad {mies:g} mies. wydatków, więc nie proponuję nadpłat ani wpłat.")
    return _odp(wynik, suma, kroki, [("pit", "art. 26 ust. 1 pkt 2b i art. 27 ust. 1"), ("ikze", ""), ("ppk", "art. 26, 27, 31 i 32")], u, [("Bieżąca oferta obligacji", OFERTA_MF)])


def przeglad_cfo_3_ruchy(z: dict, a: dict) -> dict:
    """Ten sam rachunek co `pokaz_top_5_ruchow_cfo`: trzy pierwsze ruchy, koszt odłożenia ich o miesiąc i stan planu w jednym miejscu."""
    d = pokaz_top_5_ruchow_cfo(z, a)
    trzy = [{**x, "miesiac_zwloki_kosztuje_zl": 0.0 if x["id"].startswith("ikze_") else _gr(x["zysk_w_12_mies_zl"] / 12), **({"termin": f"31 grudnia {ROK}"} if x["id"].startswith("ikze_") else {})} for x in d["wynik"]["ruchy"][:3]]
    suma, m, w = _gr(sum(x["zysk_w_12_mies_zl"] for x in trzy)), majatek(z), z["wydatki"]
    wynik = {"ruchy": trzy, "ile_znalazlem": d["wynik"]["ile_znalazlem"], "razem_w_12_mies_zl": suma, "stan": {"majatek_netto": m["netto"], "dlugi": m["dlugi"], "poduszka_miesiecy": round(z["poduszka"] / w, 1) if w else None, "odsetki_od_dlugow_rok": odsetki_rok(z)},
             "wolna_gotowka": d["wynik"]["wolna_gotowka"], "nie_policzylem": d["wynik"]["nie_policzylem"]}
    kroki = [_krok(x["ruch"], x["rachunek"], x["zysk_w_12_mies_zl"]) for x in trzy] + [_krok("Razem w 12 miesięcy", "suma trzech ruchów", suma)]
    return _odp(wynik, suma, kroki, [("pit", "art. 26 ust. 1 pkt 2b i art. 27 ust. 1"), ("ikze", ""), ("ppk", "art. 26, 27, 31 i 32")], d["zalozenia_i_uwagi"], [("Bieżąca oferta obligacji", OFERTA_MF)])


def sprawdz_limity_2027(z: dict, a: dict) -> dict:
    _znane(a, ())
    os = [{"osoba": i, **limity(o), "zwrot_pit_za_reszte_ikze": ulga_ikze(o, limity(o)["ikze"]["zostalo"])} for i, o in enumerate(z["osoby"], 1)]
    razem = {k: _gr(sum(o[k]["zostalo"] for o in os)) for k in ("ike", "ikze", "oki_bez_podatku")}
    na_oki, w_polach = _gr(sum(x["wartosc"] for x in z["pozycje"] if x["konto"] == "oki") + z["gotowka_oki"]), sum(o["oki_oszcz"] + o["oki_kwal"] for o in z["osoby"])
    u = [*_uwagi(z), "Zwolnienie na OKI nie jest limitem wpłat. Powyżej 100 000 zł też można wpłacać, tylko od nadwyżki jest podatek. ETF na cały świat zwolnienia nie ma wcale."]
    if na_oki > w_polach:
        u.append(f"W portfelu na OKI jest {_zl(na_oki)}, a w polach o zwolnieniu {_zl(w_polach)}. Popraw to w Zeszycie, bo zwolnienie może być już częściowo zajęte.")
    kroki = [_krok(f"Osoba {o['osoba']}, {n}", f"{_zl(o[k]['limit'])} − {_zl(o[k]['wplacone'])}", o[k]["zostalo"]) for o in os for k, n in (("ike", "IKE"), ("ikze", "IKZE"))]
    return _odp({"osoby": os, "razem_zostalo": razem}, razem["ike"] + razem["ikze"], kroki, [("ikze", "")], u)


def symuluj_zmiane_co_jesli(z: dict, a: dict) -> dict:
    _znane(a, ("rodzaj", "kwota", "numer", "osoba"))
    rodzaj, p, n = a.get("rodzaj"), z["sciezka_stanu"], json.loads(json.dumps(z))
    if rodzaj not in RODZAJE:
        raise ValueError(f"`rodzaj`: jedno z {', '.join(RODZAJE)}")
    kw = 0.0 if rodzaj == "zapisz_do_ppk" else _gr(_arg(a, "kwota", None, 0.01 if rodzaj.startswith(("splac", "nadplac", "wplac")) else 0, MAKS_KWOTA))
    i = int(_arg(a, "osoba", 1, 1, len(z["osoby"]))) - 1 if rodzaj in ("wplac_ikze", "wplac_ike", "zmien_pensje", "zapisz_do_ppk") else 0
    if kw > z["poduszka"] and rodzaj.startswith(("splac", "nadplac", "wplac")):
        raise ValueError(f"w pliku jest {_zl(z['poduszka'])} gotówki, a ta zmiana wymaga {_zl(kw)}")
    zmiany, efekt, opis = [], 0.0, ""
    zmien = lambda sc, bylo, jest: zmiany.append({"op": "replace", "path": p + sc, "bylo": bylo, "value": jest})
    if rodzaj in ("splac_dlug", "nadplac_kredyt"):
        lista, sc = (n["dlugi"], "/dlugi/lista") if rodzaj == "splac_dlug" else (n["kredyty"], "/kredyty")
        if not lista:
            raise ValueError("w pliku nie ma takiego długu")
        nr = int(_arg(a, "numer", 1, 1, len(lista)))
        x = lista[nr - 1]
        if kw > x["saldo"]:
            raise ValueError(f"do spłaty zostało {_zl(x['saldo'])}")
        zmien(f"{sc}/{nr - 1}/saldo", x["saldo"], _gr(x["saldo"] - kw))
        x["saldo"], efekt, opis = _gr(x["saldo"] - kw), _gr(kw * (x["proc"] - x.get("prowizja", 0)) / 100), f"{_zl(kw)} × {_pr(x['proc'] - x.get('prowizja', 0))} odsetek"
    elif rodzaj in ("wplac_ikze", "wplac_ike"):
        k, o = rodzaj[6:], n["osoby"][i]
        zostalo = limity(o)[k]["zostalo"]
        if kw > zostalo:
            raise ValueError(f"limit {k.upper()} na {ROK} rok pozwala tej osobie wpłacić jeszcze {_zl(zostalo)}")
        efekt, opis = (ulga_ikze(o, kw), f"zwrot PIT od {_zl(kw)}") if k == "ikze" else (0.0, "IKE nie daje zwrotu w tym roku, zysk będzie bez podatku po 60. urodzinach")
        zmien(f"/osoby/{i}/wplacone{k.capitalize()}", o[k], _gr(o[k] + kw))
        o[k] = _gr(o[k] + kw)
        if z["sa_pozycje"]:
            zmiany.append({"op": "add", "path": p + "/portfel/pozycje/-", "value": {"id": "propozycja-1", "nazwa": "", "klasa": "akcje", "konto": k, "sztuk": None, "cena": kw, "waluta": "PLN"}})
        else:
            zmien("/plan/inwestycje", n["inwestycje"], _gr(n["inwestycje"] + kw))
        n["inwestycje"] = _gr(n["inwestycje"] + kw)
    elif rodzaj in ("zmien_wydatki", "zmien_odkladane"):
        k = rodzaj[6:]
        zmien(f"/plan/{k}", n[k], kw)
        efekt, opis = _gr(12 * (n[k] - kw if k == "wydatki" else kw - n[k])), "12 × różnica miesięcznie"
        n[k] = kw
    elif rodzaj == "zmien_pensje":
        o = n["osoby"][i]
        if not o["etat"] or not o["brutto"]:
            raise ValueError("w pliku ta osoba nie ma pensji z etatu")
        if not 1 <= kw <= 1e6:
            raise ValueError("`kwota`: pensja brutto miesięcznie od 1 do 1000000")
        zmien(f"/dochod/osoby/{i}/brutto", o["brutto"], kw)
        efekt, opis = _gr(R.etat_rok(ROK, kw)["netto"] - R.etat_rok(ROK, o["brutto"])["netto"]), "różnica pensji na rękę w roku, bez PPK"
        o["brutto"] = kw
    else:
        o = n["osoby"][i]
        r = next((x for x in ruchy(z)["ruchy"] if x["id"] == f"ppk_{i + 1}"), None)
        if r is None:
            raise ValueError("ta osoba jest już w PPK albo nie ma w pliku pensji z etatu")
        zmien(f"/dochod/osoby/{i}/ppk", "nie", "tak")
        o["ppk"], efekt, opis = "tak", r["zysk_w_12_mies_zl"], r["rachunek"]
    if rodzaj.startswith(("splac", "nadplac", "wplac")):
        n["poduszka"] = _gr(z["poduszka"] - kw)
        zmien("/plan/poduszka", z["poduszka"], n["poduszka"])
    stan = lambda x: {"majatek_netto": majatek(x)["netto"], "poduszka": x["poduszka"], "poduszka_miesiecy": round(x["poduszka"] / x["wydatki"], 1) if x["wydatki"] else None, "dlugi": majatek(x)["dlugi"], "odsetki_od_dlugow_rok": odsetki_rok(x), "inwestycje": x["inwestycje"]}
    przed, po, u = stan(z), stan(n), _uwagi(z)
    if po["poduszka_miesiecy"] is not None and po["poduszka_miesiecy"] < 3 and po["poduszka"] < przed["poduszka"]:
        u.append(f"Po tej zmianie poduszka wystarczy na {str(po['poduszka_miesiecy']).replace('.', ',')} mies. To mniej niż 3 miesiące wydatków.")
    if rodzaj == "wplac_ikze" and not efekt:
        u.append("Z pliku nie wynika dochód tej osoby, więc nie liczę zwrotu PIT.")
    propozycja = {"format": "JSON Patch (RFC 6902); `bylo` służy do sprawdzenia przed zmianą", "dla_pliku": z["odcisk"], "zmiany": zmiany, "zapisano": False, "wymaga_zatwierdzenia": True, "jak_wprowadzic": "Wpisz te kwoty ręcznie w Zeszycie. Asystent nie ma prawa zapisu."}
    return _odp({"rodzaj": rodzaj, "przed": przed, "po": po, "efekt_w_12_mies_zl": efekt, "propozycja": propozycja}, efekt, [_krok("Efekt w 12 miesięcy", opis, efekt)], [("pit", "art. 26 i 27")] if rodzaj in ("wplac_ikze", "zmien_pensje") else [], u)


_KW = {"type": "number", "description": "zł; przy zmianie wydatków, odkładania i pensji to nowa kwota miesięczna"}
_TYLKO_ODCZYT = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}


def _def(nazwa: str, tytul: str, opis: str, pola: dict, wymagane: tuple = ()) -> dict:
    return {"name": nazwa, "title": tytul, "description": opis + " Czyta plik Zeszytu wskazany przy starcie i niczego w nim nie zmienia.",
            "inputSchema": {"type": "object", "properties": pola, "required": list(wymagane), "additionalProperties": False}, "annotations": {"title": tytul, **_TYLKO_ODCZYT}}


NARZEDZIA_ZESZYTU = [
    _def("podsumuj_bilans", "Mój majątek i długi z Zeszytu", "Majątek netto, poduszka w miesiącach, długi i odsetki z planu użytkownika. Kiedy użyć: pytanie o „mój” majątek, długi albo poduszkę bez podanych kwot.", {}),
    _def("pokaz_top_5_ruchow_cfo", "5 ruchów z mojego planu, które dają najwięcej", "Do 5 ruchów z największym zyskiem w 12 miesięcy: PPK, spłata długów, nadpłata, IKZE, obligacje. Kiedy użyć: „co mam zrobić najpierw z moimi pieniędzmi”. Kiedy nie: kwoty są w pytaniu, wtedy `cfo_optymalizuj_3_ruchy`.",
         {"poduszka_miesiecy": {"type": "number", "minimum": 0, "maximum": 60, "default": 3, "description": "Tylu miesięcy wydatków nie ruszam"}, "oprocentowanie_konta": {"type": "number", "minimum": 0, "maximum": 30, "default": 0, "description": "W procentach (4 = 4%): ile dziś daje konto z poduszką"}}),
    _def("przeglad_cfo_3_ruchy", "Przegląd miesiąca: 3 ruchy z mojego planu", "3 ruchy z największym zyskiem w złotych w 12 miesięcy, koszt odłożenia każdego o miesiąc i stan planu. Kiedy użyć: comiesięczny przegląd finansów, „co zrobić w tym miesiącu”.",
         {"poduszka_miesiecy": {"type": "number", "minimum": 0, "maximum": 60, "default": 3, "description": "Tylu miesięcy wydatków nie ruszam"}, "oprocentowanie_konta": {"type": "number", "minimum": 0, "maximum": 30, "default": 0, "description": "Ile procent rocznie płaci konto, na którym leży poduszka"}}),
    _def("symuluj_zmiane_co_jesli", "Co jeśli: jedna zmiana w moim planie", "Liczy plan przed zmianą i po niej i zwraca propozycję do ręcznego wpisania. Kiedy użyć: „co jeśli spłacę kartę”, „co jeśli wpłacę 5000 zł na IKZE”.",
         {"rodzaj": {"type": "string", "enum": list(RODZAJE)}, "kwota": _KW, "numer": {"type": "integer", "minimum": 1, "default": 1, "description": "Numer długu albo kredytu z `podsumuj_bilans`"}, "osoba": {"type": "integer", "minimum": 1, "maximum": 2, "default": 1}}, ("rodzaj",)),
    _def("sprawdz_limity_2027", "Ile zostało mi limitów IKE, IKZE i OKI", "Wolne limity każdej osoby na 2027 rok i zwrot PIT za resztę IKZE. Kiedy użyć: „ile mogę jeszcze wpłacić”.", {}),
]
_FUNKCJE = {f.__name__: f for f in (podsumuj_bilans, pokaz_top_5_ruchow_cfo, przeglad_cfo_3_ruchy, symuluj_zmiane_co_jesli, sprawdz_limity_2027)}


def _okragle(x, klucz: str = ""):
    """--zeszyt-zaokraglaj: kwoty do 1000 zł, a poniżej 10 000 zł do 100 zł; procenty, miesiące i numery bez zmian"""
    if isinstance(x, dict):
        return {k: _okragle(w, k) for k, w in x.items()}
    if isinstance(x, list):
        return [_okragle(w, klucz) for w in x]
    if isinstance(x, bool) or not isinstance(x, (int, float)) or klucz in ("proc", "numer", "osoba", "osob", "miesiecy", "poduszka_miesiecy", "cel_poduszki_miesiecy", "ile_znalazlem", "limit"):
        return x
    krok = 1000 if abs(x) >= 10_000 else 100
    return math.floor(x / krok + 0.5) * krok


def wlacz(sciezka: str, zaokraglaj: bool = False) -> tuple[list, dict]:
    """(definicje, funkcje) pięciu narzędzi związanych z tym plikiem. Plik czytany jest przy każdym pytaniu, więc widać świeży zapis z Zeszytu."""
    def zrob(f):
        def g(args: dict) -> dict:
            w = f(czytaj(sciezka), args)
            if zaokraglaj:
                w["wynik"], w["wynik_zl"], w["kroki"] = _okragle(w["wynik"]), _okragle(w["wynik_zl"]), []
                w["wynik"].pop("nie_policzylem", None)
                for r in w["wynik"].get("ruchy", []):
                    r.pop("rachunek", None), r.pop("wymaga", None)
                w["zalozenia_i_uwagi"] = [u for u in w["zalozenia_i_uwagi"] if not any(c.isdigit() for c in u)] + ["Kwoty są zaokrąglone, bo tak ustawiono serwer. Do Zeszytu wpisz własne, dokładne."]
            return w
        return g
    return NARZEDZIA_ZESZYTU, {k: zrob(f) for k, f in _FUNKCJE.items()}
