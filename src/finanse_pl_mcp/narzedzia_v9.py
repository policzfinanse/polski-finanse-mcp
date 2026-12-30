"""Narzędzia v9: kolejność kroków na cały rok, koniec pracy przed emeryturą z ZUS i przerwa w pracy.

`kolejnosc_krokow_2027` ma te same zasady co strona „W jakiej kolejności rozdzielić wolne pieniądze”. Moduł ładuje i rejestruje `narzedzia.py`.
"""
from __future__ import annotations

import math

from . import reguly as R

from .narzedzia import _LICZBA, _calkowita, _jest, _liczba, _stopa, _tak, _wybor, _z_portalem
from .narzedzia_v7 import ROK, _krok, _n, _odp7, _pr, _zl

BELKA, PLACA_MIN = 0.19, 4950
OKI = R.REGULY["oki"][str(ROK)]
RYNEK, LOKATA, DROGI_DLUG = 0.08, 0.04, 0.10
NFZ = 844.77     # 9% z 9386,28 zł, dobrowolne ubezpieczenie za październik-grudzień 2026
NFZ_ZRODLO = ("NFZ, dobrowolne ubezpieczenie", "https://www.nfz.gov.pl/dla-pacjenta/ubezpieczenia-w-nfz/jak-sie-ubezpieczyc-dobrowolnie/")
_ZL = {"minimum": 0, "maksimum": 1e8}


# ================================================================ 101. kolejność kroków
_KROK = {"dlug": "Drogi dług", "poduszka": "Poduszka", "ppk": "PPK", "kredyt": "Nadpłata kredytu", "ikze": "Limit IKZE", "ike": "Limit IKE", "oki": "Limit OKI", "zwykle": "Zwykłe konto maklerskie"}
KIEDY = ("do_3_lat", "3_do_10_lat", "emerytura")
PRACA = ("etat_z_ppk", "etat_bez_ppk", "firma")


def rozdziel_rok(mies: float, wydatki: float, poduszka: float, dlugi: list, praca: str, brutto: float, pit: float, kiedy: str, spadki: bool) -> list:
    """[(krok, kwota, od miesiąca, do miesiąca, zysk w roku, zostaje, stopa)]; `poduszka` w zł, `dlugi`: [(saldo, stopa)]"""
    stopa = LOKATA if kiedy == "do_3_lat" or not spadki else RYNEK
    cel = (6 if praca == "firma" else 3) * wydatki
    ppk = brutto * (0.02 + pit * 0.015) if praca == "etat_bez_ppk" else 0.0
    k, dl = R.limity_kont(ROK, praca == "firma"), sorted((d for d in dlugi if d[0] > 0), key=lambda d: -d[1])
    prog = lambda r: r / (1 - BELKA)      # tyle musiałaby dać inwestycja na zwykłym koncie, żeby dorównać nadpłacie
    etapy = [("dlug", s, r) for s, r in dl if r > DROGI_DLUG] + [("poduszka", max(cel - poduszka, 0.0), 0.0), ("ppk", 12 * ppk, 0.0)] + [("kredyt", s, r) for s, r in dl if stopa <= r <= DROGI_DLUG]
    if kiedy == "emerytura":
        etapy += [("ikze", k["ikze"], stopa), ("ike", k["ike"], stopa)]
    etapy += [("oki", OKI["limit_oszczednosci"] if stopa == LOKATA else OKI["limit_laczny"], stopa)] + [("kredyt", s, r) for s, r in dl if r < stopa < prog(r)] + [("zwykle", math.inf, stopa)]
    etapy = [e for e in etapy if e[1] > 0]
    stan = [[0.0, 0, 0, 0] for _ in etapy]
    for m in range(1, 13):
        reszta = mies
        for e, s in zip(etapy, stan):
            x = (ppk if reszta >= ppk else 0.0) if e[0] == "ppk" else min(reszta, e[1] - s[0])
            if x > 1e-9:
                reszta -= x
                s[0], s[1], s[2], s[3] = s[0] + x, s[1] or m, m, s[3] + 1
    out = []
    for (co, limit, r), (kw, od, do, n) in zip(etapy, stan):
        doplata = R.REGULY["konta_emerytalne"][str(ROK)]["ppk_doplata_roczna"] if n * brutto * 0.035 >= 6 * PLACA_MIN * 0.035 else 0
        zysk = {"poduszka": None, "dlug": kw * r, "kredyt": kw * r, "ppk": n * brutto * 0.015 * (1 - pit) + doplata, "ikze": kw * pit, "zwykle": 0.0}.get(co, kw * stopa * BELKA)
        out.append((co, kw, od, do, zysk, 0.0 if co == "ppk" or limit == math.inf else limit - kw, r))
    return out


@_z_portalem
def kolejnosc_krokow_2027(args: dict) -> dict:
    mies, wyd = _liczba(args, "wolne_mies", minimum=0, maksimum=1e7), _liczba(args, "wydatki_mies", minimum=0, maksimum=1e7)
    got = _liczba(args, "gotowka", 0, **_ZL)
    praca, kiedy = _wybor(args, "praca", PRACA, "etat_z_ppk"), _wybor(args, "na_kiedy", KIEDY, "emerytura")
    brutto = _liczba(args, "brutto_mies", minimum=PLACA_MIN / 8, maksimum=1e6) if praca == "etat_bez_ppk" else 0.0
    pit = _stopa(_liczba(args, "pit_proc", 12, minimum=0, maksimum=32))
    dl = [(_liczba(args, a, 0, **_ZL), _liczba(args, b, d, minimum=0, maksimum=100) / 100) for a, b, d in (("drogi_dlug", "drogi_dlug_proc", 14.5), ("saldo_kredytu", "oprocentowanie_kredytu", 7))]
    spadki = _tak(args, "znosze_spadki", True)
    k = rozdziel_rok(mies, wyd, got, dl, praca, brutto, pit, kiedy, spadki)
    zysk = sum(x[4] or 0 for x in k)
    stopa = LOKATA if kiedy == "do_3_lat" or not spadki else RYNEK
    wynik = {"kroki": [{"numer": i, "id": co, "krok": _KROK[co], "kwota_w_2027": kw, "od_miesiaca": od, "do_miesiaca": do, "zysk_w_roku": z, "zostaje_do_celu": zo} for i, (co, kw, od, do, z, zo, _) in enumerate((x for x in k if x[1] > 0), 1)],
             "czeka_na_pozniej": [{"id": co, "krok": _KROK[co], "zostaje_do_celu": zo} for co, kw, *_, zo, _r in k if kw <= 0 and zo > 0], "cel_poduszki": (6 if praca == "firma" else 3) * wyd, "razem_w_2027": 12 * mies, "zysk_w_roku_razem": zysk, "zalozony_zysk_proc": 100 * stopa,
             "nie_nadplacaj_kredytu": any(s > 0 and r / (1 - BELKA) <= stopa for s, r in dl)}
    kroki = [_krok(x["krok"], f"miesiące {x['od_miesiaca']}-{x['do_miesiaca']}", x["kwota_w_2027"]) for x in wynik["kroki"]] or [_krok("Nic do rozdzielenia", "wolna kwota to 0 zł", 0.0)]
    u = [f"Kolejność: dług droższy niż 10%, poduszka na {6 if praca == 'firma' else 3} mies., PPK, kredyt droższy niż zakładany zysk, IKZE, IKE, OKI, tańszy kredyt, reszta.", f"Zakładany zysk {_pr(100 * stopa)} rocznie to założenie: {_pr(100 * LOKATA)} dla lokat i obligacji, {_pr(100 * RYNEK)} dla akcji.",
         "`zysk_w_roku` to zysk z pierwszego roku. Przy kontach to sam niezapłacony podatek, a nie zysk z rynku.", "Na IKZE pieniądze są zamrożone do 65. urodzin, a na IKE do 60. Wcześniejsza wypłata kosztuje podatek."]
    if any(x[0] == "oki" for x in k) and stopa == RYNEK:
        u.append("100 000 zł bez podatku na OKI dotyczy polskich akcji i funduszy, które spełniają warunek ustawy. ETF na cały świat tego zwolnienia nie ma.")
    if any(x[0] == "ppk" and x[1] > 0 for x in k):
        u.append("PPK stoi za poduszką, bo przy wypłacie przed 60. urodzinami część dopłat przepada.")
    return _odp7(wynik, zysk, kroki, [("ike", ""), ("ikze", ""), ("oki", ""), ("ppk", "art. 26, 27 i 32"), ("pit", "art. 27 ust. 1 i art. 30a")], u)


# ================================================================ 102. koniec pracy między 45 a 70
DO_WIEKU, KRACH = 95, -0.35


def zyj_z_kont(konta: dict, koszty: dict, wiek: int, koniec: int, wydatki: float, zus: float, wiek_zus: int, nfz: float, zwrot: float, infl: float, zwolnione: bool, rok0: int = 0, krach: float = 0.0) -> dict:
    """Rok po roku, kwoty nominalne: na początku roku wypłata, potem wzrost, na końcu podatek OKI. `rok0` = ile lat inflacji już minęło."""
    s, k, pod, przed = dict(konta), dict(koszty), 0.0, 0.0
    for t in range(koniec - wiek):
        w, ceny = wiek + t, (1 + infl) ** (rok0 + t)
        brak = 12 * ceny * max(wydatki + (nfz if w < wiek_zus else 0) - (zus if w >= wiek_zus else 0), 0.0)
        kolej = ("zwykle", "oki", "ike", "ikze") if w < 65 else ("zwykle", "oki", "ikze", "ike")
        for c in kolej:
            if brak <= 1e-6 or s[c] <= 1e-9:
                continue
            if c == "ikze" and w < 65:      # przed 65. urodzinami zwrot dotyczy całego IKZE i idzie do dochodu z roku
                p = R.pit_skala(ROK, s[c] / ceny)["podatek"] * ceny
                reka, przed, pod = s[c] - p, przed + s[c] / ceny, pod + p / ceny
                wez = min(brak, reka)
                s["ikze"], s["zwykle"], k["zwykle"] = 0.0, s["zwykle"] + reka - wez, k["zwykle"] + reka - wez
                brak -= wez
                continue
            st = 0.10 if c == "ikze" else BELKA * max(1 - k[c] / s[c], 0.0) if c == "zwykle" or (c == "ike" and w < 60) else 0.0
            x = min(s[c], brak / (1 - st))
            if c in k:
                k[c] *= 1 - x / s[c]
            s[c] -= x
            pod, brak, przed = pod + x * st / ceny, brak - x * (1 - st), przed + (x / ceny if c == "ike" and w < 60 else 0)
        if brak > 0.5:
            return {"koniec": w, "podatki": pod, "przed_czasem": przed, "zostaje": 0.0}
        g = 1 + (krach if t == 0 and krach else zwrot)
        s = {c: v * g for c, v in s.items()}
        s["oki"] -= podatek_oki(s["oki"], zwolnione, ceny)
    return {"koniec": None, "podatki": pod, "przed_czasem": przed, "zostaje": sum(s.values()) / (1 + infl) ** (rok0 + koniec - wiek)}


def podatek_oki(x: float, zwolnione: bool, ceny: float) -> float:
    """stawka od 2028 przy stopie NBP 3,75%; zwolnienie rośnie tu z cenami"""
    return max(x - (OKI["limit_laczny"] * ceny if zwolnione else 0.0), 0.0) * R.oki_stawka(2028, 3.75)["stawka_proc"] / 100


def odkladaj(konta: dict, koszty: dict, lat: int, wplata_mies: float, na: str, limit: float, zwrot: float, infl: float, zwolnione: bool) -> tuple:
    """wpłaty rozłożone na cały rok, więc rosną średnio pół roku; ponad limit konta idą na zwykłe konto"""
    s, k = dict(konta), dict(koszty)
    for t in range(lat):
        ceny = (1 + infl) ** t
        razem = 12 * wplata_mies * ceny
        x = min(razem, limit * ceny) if na in ("ike", "ikze") else razem
        s = {c: v * (1 + zwrot) for c, v in s.items()}
        for c, kw in ((na, x), ("zwykle", razem - x)):
            s[c] += kw * (1 + zwrot) ** 0.5
            if c in k:
                k[c] += kw
        s["oki"] -= podatek_oki(s["oki"], zwolnione, ceny)
    return s, k


@_z_portalem
def wczesniejsza_emerytura_45_95_pl(args: dict) -> dict:
    wiek = _calkowita(args, "wiek", None, 18, 69)
    kont = {c: _liczba(args, c, 0, **_ZL) for c in ("zwykle", "oki", "ike", "ikze")}
    kosz = {c: _liczba(args, f"{c}_wplacone", kont[c], **_ZL) for c in ("zwykle", "ike")}
    wpl, na = _liczba(args, "wplata_mies", 0, minimum=0, maksimum=1e6), _wybor(args, "wplata_na", ("ike", "ikze", "oki", "zwykle"), "ike")
    wyd = _liczba(args, "wydatki_mies", minimum=1, maksimum=1e6)
    zus, wz = _liczba(args, "zus_na_reke_mies", 0, minimum=0, maksimum=1e5), _calkowita(args, "wiek_zus", 65, 60, 75)
    nfz = _liczba(args, "skladka_nfz_mies", NFZ, minimum=0, maksimum=1e4)
    zw, inf = _stopa(_liczba(args, "stopa_zwrotu", 6.5, minimum=-5, maksimum=15)), _stopa(_liczba(args, "inflacja", 2.5, minimum=0, maksimum=15))
    zwol = _tak(args, "oki_zwolnione", False)
    if sum(kont.values()) + wpl <= 0:
        raise ValueError("podaj oszczędności na co najmniej jednym koncie albo `wplata_mies`")
    lim = R.limity_kont(ROK)[na] if na in ("ike", "ikze") else 0.0

    def proba(w: int, krach: float = 0.0) -> dict:
        s, k = odkladaj(kont, kosz, w - wiek, wpl, na, lim, zw, inf, zwol)
        return {"start": sum(s.values()) / (1 + inf) ** (w - wiek), **zyj_z_kont(s, k, w, DO_WIEKU, wyd, zus, wz, nfz, zw, inf, zwol, w - wiek, krach)}
    od = max(45, wiek)
    pierwszy = lambda krach: next((w for w in range(od, 71) if proba(w, krach)["koniec"] is None), None)
    najw, najw_k = pierwszy(0.0), pierwszy(KRACH)
    w = _calkowita(args, "wiek_odejscia", None, od, 70) if _jest(args, "wiek_odejscia") else najw or 70
    p, pk = proba(w), proba(w, KRACH)
    lat = max(wz - w, 0)
    wynik = {"najwczesniej_w_wieku": najw, "najwczesniej_gdy_krach_35_proc_w_pierwszym_roku": najw_k, "sprawdzany_wiek": w, "oszczednosci_w_dniu_odejscia": p["start"], "pieniadze_koncza_sie_w_wieku": p["koniec"], "po_krachu_koncza_sie_w_wieku": pk["koniec"],
             "zostaje_w_wieku_95_lat": p["zostaje"], "podatki_razem": p["podatki"], "pomost": {"lat_bez_emerytury_z_zus": lat, "potrzeba": 12 * lat * (wyd + nfz), "z_ike_i_ikze_przed_czasem": p["przed_czasem"]}, "ceny": "wszystkie kwoty w cenach z 2027 roku"}
    kroki = [_krok("Oszczędności w dniu odejścia", f"wiek {w}, w cenach z 2027", p["start"]), _krok("Lata bez emerytury z ZUS", f"{lat} × 12 × ({_zl(wyd)} + {_zl(nfz)} NFZ)", 12 * lat * (wyd + nfz)),
             _krok("Pieniądze starczą", "do 95. roku życia" if p["koniec"] is None else "do wieku", "tak" if p["koniec"] is None else str(p["koniec"]))]
    u = ["Stały zwrot co roku to założenie. Prawdziwe lata są nierówne, dlatego obok jest wynik ze spadkiem o 35% w pierwszym roku, bez odbicia.", "Po wcześniejszym odejściu nie ma nowych składek, więc emerytura z ZUS będzie niższa niż w prognozie dla pracy do końca. Wpisz niższą kwotę.",
         "Przed emeryturą doliczam dobrowolną składkę NFZ. Małżonek w pracy może zgłosić Cię do ubezpieczenia za darmo, wtedy wpisz 0.", "Kolejność wypłat: zwykłe konto, OKI, potem IKE od 60 i IKZE od 65 lat. Wcześniejsza wypłata z IKE to 19% od zysku, a z IKZE podatek według skali od całości."]
    return _odp7(wynik, p["start"], kroki, [("pit", "art. 27 ust. 1, art. 30 ust. 1 pkt 14 i art. 30a"), ("ike", ""), ("ikze", ""), ("oki", "art. 25 i 26"), ("zdrowotna", "art. 68")], u, [NFZ_ZRODLO])


# ================================================================ 103. przerwa w pracy
@_z_portalem
def przerwa_w_pracy_pl(args: dict) -> dict:
    brutto, m = _liczba(args, "brutto_mies", minimum=1, maksimum=1e6), _calkowita(args, "miesiecy", None, 1, 12)
    wyd, inne = _liczba(args, "wydatki_mies", minimum=0, maksimum=1e6), _liczba(args, "inne_wplywy_mies", 0, minimum=0, maksimum=1e6)
    got, nfz = _liczba(args, "gotowka", 0, **_ZL), _liczba(args, "skladka_nfz_mies", NFZ, minimum=0, maksimum=1e4)
    lat, zw = _calkowita(args, "lat_do_emerytury", 20, 1, 50), _liczba(args, "zwrot_realny", 4, minimum=-5, maksimum=15)
    trzeba = m * max(wyd + nfz - inne, 0.0)
    rok = R.etat_rok(ROK, brutto)
    krocej = R.etat_rok(ROK, brutto, wymiar=(12 - m) / 12) if m < 12 else {"netto": 0.0, "pit": 0.0}
    netto = rok["netto"] - krocej["netto"]
    zus = 0.1952 * min(brutto * m, R.REGULY["zus_zdrowotna"][str(ROK)]["limit_30"])
    wynik = {"potrzebujesz_na_przerwe": trzeba, "brakuje": max(trzeba - got, 0.0), "zostaje_gotowki": max(got - trzeba, 0.0), "mniej_na_reke_w_roku": netto, "mniej_brutto_w_roku": brutto * m, "mniej_pit_w_roku": rok["pit"] - krocej["pit"], "skladek_nfz_razem": m * nfz,
             "mniej_w_zus": zus, "gdyby_te_pieniadze_zainwestowac": trzeba * (1 + zw / 100) ** lat}
    kroki = [_krok("Na życie w czasie przerwy", f"{m} × ({_zl(wyd)} + {_zl(nfz)} NFZ − {_zl(inne)})", trzeba), _krok("Brakuje", f"{_zl(trzeba)} − {_zl(got)}", wynik["brakuje"]), _krok("Mniej pensji na rękę w roku", f"12 miesięcy pracy − {12 - m}", netto),
             _krok("Mniej na koncie w ZUS", "19,52% pensji brutto z przerwy", zus)]
    u = ["Przerwę liczę w jednym roku kalendarzowym, bez PPK. Podatek spada mocniej niż pensja, jeśli wychodzisz z drugiego progu.", "Ubezpieczenie z etatu działa jeszcze 30 dni po jego końcu. Po rejestracji w urzędzie pracy składkę płaci urząd, a pracujący małżonek może zgłosić Cię za darmo. Wtedy wpisz 0.",
         "Na urlopie bezpłatnym wracasz do tej samej pracy, ale te miesiące nie liczą się do stażu, od którego zależą uprawnienia pracownicze.", f"Składka NFZ {_zl(NFZ)} obowiązuje do końca 2026 roku i zmienia się co kwartał."]
    return _odp7(wynik, trzeba, kroki, [("pit", "art. 27 ust. 1"), ("zus", "art. 22"), ("zdrowotna", "art. 66, 67 i 68")], u, [NFZ_ZRODLO])


# ================================================================ 104. zasiłek macierzyński
SWIADCZENIE_RODZICIELSKIE = 1000.0
URLOP_TYG = {1: 20, 2: 31, 3: 33, 4: 35, 5: 37}


@_z_portalem
def zasilek_macierzynski_2027_pl(args: dict) -> dict:
    brutto, dzieci = _liczba(args, "brutto_mies", minimum=PLACA_MIN / 8, maksimum=1e6), _calkowita(args, "dzieci_przy_porodzie", 1, 1, 5)
    rodzic = 41 if dzieci == 1 else 43
    mama = _calkowita(args, "tygodnie_rodzicielskiego_mamy", rodzic - 9, 0, rodzic - 9)
    tata_brutto = _liczba(args, "brutto_taty_mies", 0, minimum=0, maksimum=1e6)
    tata = _calkowita(args, "tygodnie_rodzicielskiego_taty", 9 if tata_brutto else 0, 0, rodzic - 9)
    ojc = _calkowita(args, "tygodnie_ojcowskiego", 2 if tata_brutto else 0, 0, 2)
    if mama + tata > rodzic:
        raise ValueError(f"oboje rodzice mają razem {rodzic} tygodni urlopu rodzicielskiego")
    if (tata or ojc) and not tata_brutto:
        raise ValueError("podaj `brutto_taty_mies`")
    baza = lambda b: b * (1 - 0.1371)
    mies = lambda b, proc: max(baza(b) * proc / 100, SWIADCZENIE_RODZICIELSKIE)
    za = lambda b, proc, tyg: mies(b, proc) * 7 * tyg / 30
    mac = URLOP_TYG[dzieci]
    # kto złoży wniosek w 21 dni, a nie weźmie ani dnia rodzicielskiego w pierwszym roku, dostaje 100% za macierzyński (art. 31 ust. 4)
    razem_815 = za(brutto, 81.5, mac + mama) if mama else za(brutto, 100, mac)
    osobno = za(brutto, 100, mac) + za(brutto, 70, mama)
    wniosek = _tak(args, "wniosek_w_21_dni", True)
    mamy = razem_815 if wniosek else osobno
    taty = za(tata_brutto, 70, tata) + za(tata_brutto, 100, ojc) if tata_brutto else 0.0
    reka = lambda m: m - max(0.12 * m - 300, 0)
    miesiecznie = {"macierzynski": mies(brutto, 81.5 if wniosek and mama else 100), "rodzicielski": mies(brutto, 81.5 if wniosek else 70) if mama else 0.0}
    wynik = {"zasilek_mamy_brutto": mamy, "zasilek_taty_brutto": taty, "razem_brutto": mamy + taty, "tygodnie": {"macierzynski": mac, "rodzicielski_mamy": mama, "rodzicielski_taty": tata, "ojcowski": ojc}, "mama_brutto_mies": miesiecznie,
             "mama_na_reke_mies_w_przyblizeniu": {k: reka(v) for k, v in miesiecznie.items()}, "podstawa_mies": baza(brutto), "gdy_wniosek_w_21_dni": razem_815, "gdy_bez_wniosku": osobno, "roznica": razem_815 - osobno,
             "przepada_gdy_tata_nie_wezmie_9_tygodni": za(tata_brutto, 70, 9 - min(tata, 9)) if tata_brutto else None}
    kroki = [_krok("Podstawa zasiłku", f"{_zl(brutto)} − 13,71%", baza(brutto)), _krok("Zasiłek mamy", f"{mac + mama} tygodni" + (" po 81,5%" if wniosek and mama else f": {mac} po 100% i {mama} po 70%"), mamy), _krok("Zasiłek taty", f"{tata} tygodni po 70% i {ojc} po 100%", taty)]
    u = ["Podstawa to średnia pensja z 12 miesięcy przed urlopem, razem z premiami, od których szły składki. Liczę stałą pensję.", f"Zasiłek nie spada poniżej {_zl(SWIADCZENIE_RODZICIELSKIE)} miesięcznie. Miesiąc zasiłku to 30 dni.",
         "9 tygodni jest tylko dla drugiego rodzica i zawsze po 70%. Gdy ich nie weźmie, przepadają.", "Od zasiłku idzie PIT, ale nie idą składki. Kwotę na rękę liczę z ulgą 300 zł miesięcznie, więc rozliczenie roczne może ją zmienić.",
         "Przy pensji powyżej rocznego limitu składek podstawa będzie trochę wyższa, bo ZUS odejmuje tylko składki naprawdę zapłacone."]
    return _odp7(wynik, mamy + taty, kroki, [("zasilki", "art. 3, 29, 30a, 31, 36 i 47"), ("pit", "art. 27 ust. 1")], u, [("Kodeks pracy (Dz.U. 2026 poz. 1245), art. 180, 182[1a] i 182[3]", "https://api.sejm.gov.pl/eli/acts/DU/2026/1245"), ("Ustawa o świadczeniach rodzinnych (Dz.U. 2026 poz. 1240), art. 17c ust. 5", "https://api.sejm.gov.pl/eli/acts/DU/2026/1240")])


# ================================================================ rejestr
_NFZ = {**_LICZBA, "default": NFZ, "description": "Dobrowolne ubezpieczenie zdrowotne, zł; 0, gdy ubezpiecza Cię małżonek albo urząd pracy"}
NARZEDZIA = [
    _n("kolejnosc_krokow_2027", "Podział wolnych pieniędzy: dług, poduszka, PPK, kredyt i limity kont", "Rozdziela wolne pieniądze z każdego miesiąca 2027 roku na ponumerowane kroki. Każdy krok ma kwotę, miesiące i zysk w złotych.",
       {"wolne_mies": {**_LICZBA, "description": "Ile zostaje co miesiąc, zł"}, "wydatki_mies": {**_LICZBA, "description": "Wydatki miesięcznie, zł"}, "gotowka": {**_LICZBA, "default": 0, "description": "Odłożona poduszka, zł"}, "drogi_dlug": {**_LICZBA, "default": 0, "description": "Karta, pożyczka albo limit, zł"},
        "drogi_dlug_proc": {**_LICZBA, "default": 14.5, "description": "W procentach (14.5 = 14,5%)"}, "saldo_kredytu": {**_LICZBA, "default": 0, "description": "Kredyt na mieszkanie, zł"}, "oprocentowanie_kredytu": {**_LICZBA, "default": 7, "description": "W procentach (7 = 7%)"},
        "praca": {"type": "string", "enum": list(PRACA), "default": "etat_z_ppk"}, "brutto_mies": {**_LICZBA, "description": "Pensja brutto, potrzebna tylko przy etat_bez_ppk"}, "pit_proc": {**_LICZBA, "default": 12, "description": "Najwyższa stawka PIT w procentach: 12, 19 albo 32"},
        "na_kiedy": {"type": "string", "enum": list(KIEDY), "default": "emerytura", "description": "Kiedy wydasz te pieniądze"}, "znosze_spadki": {"type": "boolean", "default": True, "description": "Nie = tylko lokaty i obligacje"}}, ["wolne_mies", "wydatki_mies"]),
    _n("wczesniejsza_emerytura_45_95_pl", "Od kiedy możesz nie pracować: pieniądze do 95 lat", "Sprawdza każdy wiek od 45 do 70 lat i mówi, od którego oszczędności starczą do 95. roku życia, razem z latami przed emeryturą z ZUS, składką NFZ i podatkami.",
       {"wiek": {"type": "integer", "minimum": 18, "maximum": 69}, **{c: {**_LICZBA, "default": 0, "description": f"{o}, zł"} for c, o in (("zwykle", "Zwykłe konto, lokaty i obligacje"), ("oki", "OKI"), ("ike", "IKE"), ("ikze", "IKZE"))},
        "zwykle_wplacone": {**_LICZBA, "description": "Ile z tego to Twoje wpłaty; bez tego przyjmuję brak zysku do dziś"}, "ike_wplacone": {**_LICZBA, "description": "To samo dla IKE"}, "wplata_mies": {**_LICZBA, "default": 0, "description": "Ile dalej odkładasz, zł miesięcznie, rośnie z inflacją"},
        "wplata_na": {"type": "string", "enum": ["ike", "ikze", "oki", "zwykle"], "default": "ike", "description": "Nadwyżka ponad limit idzie na zwykłe konto"}, "wydatki_mies": {**_LICZBA, "description": "Wydatki po odejściu z pracy, w cenach z dziś"}, "zus_na_reke_mies": {**_LICZBA, "default": 0, "description": "Emerytura z ZUS na rękę, w cenach z dziś"},
        "wiek_zus": {"type": "integer", "minimum": 60, "maximum": 75, "default": 65}, "skladka_nfz_mies": _NFZ, "stopa_zwrotu": {**_LICZBA, "default": 6.5, "description": "W procentach rocznie, przed inflacją"}, "inflacja": {**_LICZBA, "default": 2.5, "description": "W procentach"},
        "oki_zwolnione": {"type": "boolean", "default": False, "description": "Tak, gdy na OKI są polskie akcje i fundusze ze zwolnieniem"}, "wiek_odejscia": {"type": "integer", "minimum": 45, "maximum": 70, "description": "Bez tego sprawdzam najwcześniejszy możliwy"}}, ["wiek", "wydatki_mies"]),
    _n("przerwa_w_pracy_pl", "Przerwa w pracy: ile pieniędzy trzeba mieć obok", "Liczy koszt przerwy od 1 do 12 miesięcy: życie, składka NFZ, utracona pensja na rękę i mniej pieniędzy w ZUS.",
       {"brutto_mies": {**_LICZBA, "description": "Pensja brutto, zł miesięcznie"}, "miesiecy": {"type": "integer", "minimum": 1, "maximum": 12}, "wydatki_mies": {**_LICZBA, "description": "Wydatki w czasie przerwy, zł"}, "inne_wplywy_mies": {**_LICZBA, "default": 0, "description": "Np. pensja partnera, zł"},
        "gotowka": {**_LICZBA, "default": 0, "description": "Odłożone na przerwę, zł"}, "skladka_nfz_mies": _NFZ, "lat_do_emerytury": {"type": "integer", "minimum": 1, "maximum": 50, "default": 20}, "zwrot_realny": {**_LICZBA, "default": 4, "description": "W procentach, ponad inflację"}}, ["brutto_mies", "miesiecy", "wydatki_mies"]),
    _n("zasilek_macierzynski_2027_pl", "Zasiłek macierzyński i rodzicielski: ile dostaniecie", "Liczy zasiłek mamy i taty za cały urlop na dziecko: 81,5% po wniosku w 21 dni albo 100% i 70%, 9 tygodni dla drugiego rodzica i urlop ojcowski.",
       {"brutto_mies": {**_LICZBA, "description": "Średnia pensja brutto mamy z 12 miesięcy, zł"}, "dzieci_przy_porodzie": {"type": "integer", "minimum": 1, "maximum": 5, "default": 1}, "wniosek_w_21_dni": {"type": "boolean", "default": True, "description": "Wniosek o cały urlop do 21 dni po porodzie"},
        "tygodnie_rodzicielskiego_mamy": {"type": "integer", "minimum": 0, "maximum": 34, "description": "Bez tego 32, a przy bliźniętach 34"}, "brutto_taty_mies": {**_LICZBA, "default": 0, "description": "Pensja brutto drugiego rodzica, zł"},
        "tygodnie_rodzicielskiego_taty": {"type": "integer", "minimum": 0, "maximum": 34, "description": "Bez tego 9, gdy podasz pensję taty"}, "tygodnie_ojcowskiego": {"type": "integer", "minimum": 0, "maximum": 2}}, ["brutto_mies"]),
]
FUNKCJE = {n["name"]: globals()[n["name"]] for n in NARZEDZIA}
SCIEZKI_PORTALU = {"kolejnosc_krokow_2027": "kolejnosc-pieniedzy", "wczesniejsza_emerytura_45_95_pl": "emerytura-4-procent", "przerwa_w_pracy_pl": "cztery-piate-etatu", "zasilek_macierzynski_2027_pl": "finanse-w-parze"}
