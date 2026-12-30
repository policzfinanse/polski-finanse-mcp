"""Narzędzia v10.5 (109-114): sześć sytuacji życiowych, każda w pięciu krokach.

Ścieżka niczego nie liczy po swojemu, gdy da się inaczej: każdy krok woła istniejące narzędzie i wybiera z niego kilka pól.
Nazwę narzędzia i adres kalkulatora podaje krok, więc wynik da się sprawdzić osobno. Teksty dla człowieka są w dane/sciezki_2027.json.
"""
from __future__ import annotations

import json
from importlib import resources

from . import najem, narzedzia as M, reguly as R
from .narzedzia import PORTAL, _LICZBA, _calkowita, _jest, _liczba, _tak, _wybor
from .narzedzia_v7 import ROK, _krok, _n, _odp7, _pr, _zl
from .oki import PCC_MIESZKANIE

TEKSTY = json.loads(resources.files(__package__).joinpath("dane/sciezki_2027.json").read_text(encoding="utf-8"))
_U = TEKSTY["uwagi_sciezek"]
PCC = ("Ustawa o PCC (Dz.U. 2026 poz. 191), art. 7 i art. 9 pkt 17", "https://api.sejm.gov.pl/eli/acts/DU/2026/191/text.pdf")
TAKSA = ("Rozporządzenie o maksymalnych stawkach taksy notarialnej (Dz.U. 2024 poz. 1566), § 3", "https://api.sejm.gov.pl/eli/acts/DU/2024/1566/text.pdf")
KONTA = R.REGULY["konta_emerytalne"][str(ROK)]
OKI = R.REGULY["oki"][str(ROK)]
_adres = lambda sciezka: f"{PORTAL}/{sciezka}"


class _Sciezka:
    """zbiera kroki i źródła narzędzi, z których korzysta"""

    def __init__(self, id_: str):
        self.id, self.kroki, self.opis, self.akty, self.zrodla = id_, [], [], [], []

    def licz(self, narzedzie: str, dane: dict) -> dict:
        d = M.FUNKCJE[narzedzie]({k: v for k, v in dane.items() if v is not None})
        for z in d.get("podstawa_prawna", []) if d.get("zrodlo_pierwotne") else d.get("zrodla", []):
            if z not in self.akty:
                self.akty.append(z)
        for u in d.get("zrodlo_pierwotne", []):
            if u not in self.zrodla:
                self.zrodla.append(u)
        return d["wynik"]

    def krok(self, klucz: str, wynik: dict, adres: str, narzedzia: tuple = (), dzialanie: str = "", kwota=None) -> None:
        tytul, rob = TEKSTY[self.id][klucz]
        self.kroki.append({"krok": len(self.kroki) + 1, "id": klucz, "tytul": tytul, "co_zrobic": rob, "wynik": wynik, "policz_w_przegladarce": _adres(adres), "policzone_przez": list(narzedzia)})
        if kwota is not None:
            self.opis.append(_krok(tytul, dzialanie, kwota))

    def oddaj(self, najwazniejsze: dict, zl: float, uwagi: list, przepisy: list = (), zrodla: list = ()) -> dict:
        d = _odp7({"sciezka": self.id, "najwazniejsze": najwazniejsze, "kroki_sciezki": self.kroki}, zl, self.opis, list(przepisy), [*uwagi, TEKSTY["uwagi"]["te_same_liczby"], TEKSTY["uwagi"]["porada"]], list(zrodla))
        wlasna = [] if d["podstawa_prawna"] == ["Rachunek nie zależy od przepisów."] else d["podstawa_prawna"]
        d["podstawa_prawna"] = list(dict.fromkeys([*wlasna, *[n for n, _ in zrodla], *self.akty]))
        d["zrodlo_pierwotne"] = list(dict.fromkeys([*d["zrodlo_pierwotne"], *self.zrodla]))
        link = f"Policz w przeglądarce: {self.kroki[0]['policz_w_przegladarce']}"
        d["policz_w_przegladarce"] = link
        d["zalozenia_i_uwagi"].append(link)
        return d


def _kw(a: dict, k: str, *domyslnie, maks: float = 1e9) -> float:
    return _liczba(a, k, *domyslnie, minimum=0, maksimum=maks)


def _dodatnia(a: dict, k: str, maks: float = 1e9) -> float:
    return _liczba(a, k, minimum=1, maksimum=maks)


# ================================================================ 109. pierwsze mieszkanie
def sciezka_pierwsze_mieszkanie_pl(args: dict) -> dict:
    cena, wydatki = _liczba(args, "cena", minimum=10_000, maksimum=1e8), _kw(args, "wydatki_mies", maks=1e6)
    wklad_p, opr = _liczba(args, "wklad_proc", 20, minimum=0, maksimum=100), _liczba(args, "oprocentowanie", 6.5, minimum=0, maksimum=30)
    lata, rynek, pierwsze = _calkowita(args, "lata", 25, 1, 35), _wybor(args, "rynek", ("wtorny", "pierwotny"), "wtorny"), _tak(args, "pierwsze_mieszkanie", True)
    remont, posr, gotowka = _kw(args, "remont", 0), _liczba(args, "posrednik_proc", 0, minimum=0, maksimum=10), _kw(args, "gotowka", 0)
    nadplata = _kw(args, "nadplata_mies", 0, maks=1e6)
    s = _Sciezka("pierwsze_mieszkanie")
    wklad = cena * wklad_p / 100
    pcc = 0.0 if rynek == "pierwotny" or pierwsze else PCC_MIESZKANIE * cena
    notariusz, posrednik = najem.taksa_notarialna(cena), cena * posr / 100
    start, kredyt = wklad + pcc + notariusz + posrednik + remont, cena - wklad
    s.krok("na_start", {"wklad_wlasny": wklad, "pcc": pcc, "notariusz_najwyzej": notariusz, "posrednik": posrednik, "remont": remont, "razem": start, "brakuje": max(start - gotowka, 0.0)},
           "wklad-10-czy-20-procent", (), "wkład + PCC + notariusz + pośrednik + remont", start)
    rata = wyzsza = 0.0
    h = None
    if kredyt > 0:
        d = {"kwota": kredyt, "miesiecy": 12 * lata, "nadplata_mies": nadplata, "saldo_po_ratach": min(60, 12 * lata)}
        h = s.licz("harmonogram_kredytu_pl", {**d, "oprocentowanie": opr})
        rata, wyzsza = h["pierwsza_rata"], s.licz("harmonogram_kredytu_pl", {"kwota": kredyt, "miesiecy": 12 * lata, "oprocentowanie": opr + 2})["pierwsza_rata"]
    w = {"kredyt": kredyt, "rata": rata, "rata_gdy_oprocentowanie_wyzsze_o_2_pp": wyzsza, "wiecej_co_miesiac": wyzsza - rata}
    if _jest(args, "dochod_na_reke_mies"):
        doch = _dodatnia(args, "dochod_na_reke_mies", 1e6)
        w |= {"rata_jako_procent_dochodu": 100 * rata / doch, "wyzsza_rata_jako_procent_dochodu": 100 * wyzsza / doch, "zostaje_po_wydatkach_i_wyzszej_racie": doch - wydatki - wyzsza}
    s.krok("rata", w, "stala-czy-zmienna-stopa", ("harmonogram_kredytu_pl",), f"{_zl(kredyt)} na {lata} lat, {_pr(opr)}", rata)
    s.krok("dwie_oferty", {"porownaj": TEKSTY["listy"]["porownaj_oferty"]}, "porownaj-kredyty-hipoteczne", ("stala_czy_zmienna_stopa_pl",))
    zostaje, koszt = max(gotowka - start, 0.0), wydatki + rata
    s.krok("poduszka", {"gotowka_po_zakupie": zostaje, "wydatki_z_rata_mies": koszt, "starczy_na_miesiecy": zostaje / koszt if koszt else None, "do_3_miesiecy_brakuje": max(3 * koszt - zostaje, 0.0)},
           "poduszka-finansowa", (), f"{_zl(gotowka)} − {_zl(start)}", zostaje)
    s.krok("piec_lat", {"splacone_odsetki_przez_5_lat": h["saldo_po_ratach"]["splacone_odsetki"], "zostaje_dlugu": h["saldo_po_ratach"]["saldo"], "nadplata_mies": nadplata, "nadplata_oszczedza_odsetek": h["oszczednosc"], "krocej_o_miesiecy": h["miesiecy_krocej"]} if h else {"zostaje_dlugu": 0.0},
           "nadplata-kredytu", ("harmonogram_kredytu_pl",) if h else (), "odsetki z 60 rat", h["saldo_po_ratach"]["splacone_odsetki"] if h else 0.0)
    u = [_U["pierwsze_mieszkanie_1"], _U["pierwsze_mieszkanie_2"]]
    if rynek == "wtorny" and pierwsze:
        u.append(_U["pierwsze_mieszkanie_3"])
    return s.oddaj({"potrzebujesz_na_start": start, "rata": rata, "rata_gdy_oprocentowanie_wyzsze_o_2_pp": wyzsza, "gotowka_po_zakupie": zostaje}, start, u, [("hipoteczny", "")], [PCC, TAKSA])


# ================================================================ 110. etat na B2B
def sciezka_etat_na_b2b_pl(args: dict) -> dict:
    brutto, koszty = _dodatnia(args, "pensja_brutto", 1e6), _kw(args, "koszty_firmowe_mies", 0, maks=1e6)
    st, zus, byly = _liczba(args, "stawka_ryczaltu", 12), _wybor(args, "zus", ("start", "maly", "duzy"), "duzy"), _tak(args, "praca_dla_bylego_pracodawcy", False)
    wsp = {"koszty_firmowe_mies": koszty, "zus": zus, "stawka_ryczaltu": st, "urlop_i_choroba_bez_faktury": True}
    s = _Sciezka("etat_na_b2b")
    e = s.licz("kalkulator_uop_vs_jdg_2027", {**wsp, "pensja_brutto": brutto})
    etat = next(f for f in e["formy"] if f["forma"] == "uop")
    progi = {k: v for k, v in e["faktura_rowna_etatowi_mies"].items() if v and k != "najnizsza"}
    if not progi:
        raise ValueError("przy tych danych żadna faktura nie daje tyle co etat; sprawdź koszty")
    prog_forma = min(progi, key=progi.get)
    faktura = _dodatnia(args, "faktura_netto", 1e6) if _jest(args, "faktura_netto") else progi[prog_forma]
    s.krok("faktura", {"etat_na_reke_mies": etat["na_reke_mies"], "faktura_rowna_etatowi_mies": progi, "najnizsza_taka_faktura": progi[prog_forma]}, "kalkulator-uop-vs-jdg-2027", ("kalkulator_uop_vs_jdg_2027",),
           f"na rękę {_zl(etat['na_reke_mies'])} z etatu {_zl(brutto)}", progi[prog_forma])
    b = s.licz("kalkulator_uop_vs_jdg_2027", {**wsp, "faktura_netto": faktura})
    formy = sorted((f for f in b["formy"] if f["forma"] != "uop"), key=lambda f: -f["na_reke_mies"])
    naj = formy[0]
    s.krok("forma", {"faktura_netto_mies": faktura, "formy": [{"forma": f["forma"], "nazwa": f["nazwa"], "na_reke_mies": f["na_reke_mies"], "wiecej_niz_etat_mies": f["na_reke_mies"] - etat["na_reke_mies"]} for f in formy], "najwiecej_zostawia": naj["forma"]},
           "wybor-podatku-jdg", ("kalkulator_uop_vs_jdg_2027",), naj["nazwa"], naj["na_reke_mies"])
    z = s.licz("zus_jdg_etapy_2027", {"miesiecy": 66, "sredni_dochod_mies": max(naj["przychod_rok"] / 12 - koszty, 1), "praca_dla_bylego_pracodawcy": byly})
    s.krok("zus", {"etapy": z["etapy"], "skladki_mies_2027": z["skladki_mies_2027"], "mniej_dzieki_ulgom": z["mniej_dzieki_ulgom"]}, "kalkulator-uop-vs-jdg-2027", ("zus_jdg_etapy_2027",), "ulga przez pierwsze 5,5 roku", z["mniej_dzieki_ulgom"])
    odloz = sum(naj[k] for k in ("skladki_spoleczne_i_FP_rok", "zdrowotna_rok", "podatek_dochodowy_rok")) / 12
    s.krok("odkladaj", {"forma": naj["forma"], "odkladaj_mies": odloz, "procent_przychodu": 100 * odloz * 12 / naj["przychod_rok"], "termin": "20. dzień miesiąca za poprzedni miesiąc", "vat": "VAT z faktury jest poza tą kwotą"},
           "kalkulator-uop-vs-jdg-2027", ("kalkulator_uop_vs_jdg_2027",), "(składki + zdrowotna + podatek) ÷ 12", odloz)
    s.krok("formalnosci", {"praca_dla_bylego_pracodawcy": byly, "przy_fakturach_dla_bylego_pracodawcy_tracisz": TEKSTY["listy"]["byly_pracodawca"], "do_zalatwienia": TEKSTY["listy"]["przed_startem_firmy"]}, "sciezki/z-etatu-na-b2b")
    u = [_U["etat_na_b2b_1"], _U["etat_na_b2b_2"]]
    if byly and naj["forma"] in ("ryczalt", "liniowy"):
        u.insert(0, _U["etat_na_b2b_3"])
    return s.oddaj({"faktura_rowna_etatowi_mies": progi[prog_forma], "faktura_netto_mies": faktura, "najwiecej_zostawia": naj["forma"], "na_reke_mies": naj["na_reke_mies"], "wiecej_niz_etat_mies": naj["na_reke_mies"] - etat["na_reke_mies"], "odkladaj_mies": odloz},
                   progi[prog_forma], u, [("przedsiebiorcy", "art. 18 ust. 1"), ("zus", "art. 18a ust. 2 pkt 2 i art. 47 ust. 1 pkt 4"), ("ryczalt", "art. 8 ust. 2"), ("pit", "art. 9a ust. 3 i art. 44 ust. 6")])


# ================================================================ 111. wolna gotówka, 30 dni
def sciezka_wolna_gotowka_30_dni_pl(args: dict) -> dict:
    kw, wyd, teraz = _dodatnia(args, "kwota"), _kw(args, "wydatki_mies", maks=1e6), _kw(args, "poduszka", 0)
    skad = _wybor(args, "skad", ("oszczednosci", "spadek", "darowizna", "sprzedaz_mieszkania"), "oszczednosci")
    dlug, proc, mies = _kw(args, "drogi_dlug", 0), _liczba(args, "drogi_dlug_proc", 14.5, minimum=0, maksimum=100), _liczba(args, "poduszka_miesiecy", 3, minimum=0, maksimum=24)
    do2, do5, raty, firma = _kw(args, "potrzebne_do_2_lat", 0), _kw(args, "potrzebne_za_2_do_5_lat", 0), _calkowita(args, "raty", 6, 1, 24), _tak(args, "firma", False)
    s = _Sciezka("wolna_gotowka")
    podatek = 0.0
    if skad in ("spadek", "darowizna"):
        if not _jest(args, "od_kogo"):
            raise ValueError("przy spadku i darowiźnie podaj `od_kogo`, bo od tego zależy podatek")
        d = s.licz("darowizna_spadek_sdz2", {"kwota": kw, "od_kogo": args["od_kogo"], "forma": "spadek" if skad == "spadek" else "przelew"})
        podatek = float(d["podatek"])
        w = {k: d[k] for k in ("podatek", "co_zlozyc", "podatek_gdy_popelnisz_blad")}
        s.krok("podatek", w, "spadek-i-darowizna", ("darowizna_spadek_sdz2",), d["co_zlozyc"], podatek)
    elif skad == "sprzedaz_mieszkania":
        s.krok("podatek", {"podatek": None, "sprawdz": TEKSTY["uwagi"]["sprzedaz"]}, "mieszkanie-na-wynajem-vs-edo-i-etf-polska", ("ulga_mieszkaniowa_5_lat",))
    else:
        s.krok("podatek", {"podatek": 0.0, "sprawdz": TEKSTY["uwagi"]["oszczednosci"]}, "spadek-i-darowizna")
    reszta = kw - podatek
    na_dlug = min(dlug, reszta)
    na_pod = min(max(mies * wyd - teraz, 0.0), reszta - na_dlug)
    reszta -= na_dlug + na_pod
    s.krok("dlug_i_poduszka", {"na_dlug": na_dlug, "odsetki_mniej_w_roku": na_dlug * proc / 100, "na_poduszke": na_pod, "poduszka_po": teraz + na_pod, "poduszka_miesiecy": (teraz + na_pod) / wyd if wyd else None, "zostaje": reszta},
           "poduszka-finansowa", (), f"{_zl(na_dlug)} na dług i {_zl(na_pod)} na poduszkę", reszta)
    a, b = min(do2, reszta), min(do5, max(reszta - do2, 0.0))
    dlugo = reszta - a - b
    k2, k5, k9 = (s.licz("gdzie_trzymac_pieniadze_horyzont_pl", {"za_ile_lat": x, "kwota": y}) for x, y in ((2, a), (4, b), (11, dlugo)))
    s.krok("terminy", {"do_2_lat": {"kwota": a, "co_miesci_sie_w_terminie": k2["co_miesci_sie_w_terminie"], "obligacje": [o["kod"] for o in k2["obligacje_ktore_skoncza_sie_na_czas"]]}, "od_2_do_5_lat": {"kwota": b, "co_miesci_sie_w_terminie": k5["co_miesci_sie_w_terminie"], "obligacje": [o["kod"] for o in k5["obligacje_ktore_skoncza_sie_na_czas"]]},
                       "ponad_5_lat": {"kwota": dlugo, "co_miesci_sie_w_terminie": k9["co_miesci_sie_w_terminie"], "ryzyko_w_tym_terminie": k9["ryzyko_w_tym_terminie"]}, "na_te_terminy_brakuje": max(do2 + do5 - a - b, 0.0)}, "horyzont-pieniedzy", ("gdzie_trzymac_pieniadze_horyzont_pl",), "zostaje na ponad 5 lat", dlugo)
    lim = {"ikze": float(KONTA["ikze_firma" if firma else "ikze"]), "ike": float(KONTA["ike"]), "oki_bez_podatku": float(OKI["limit_laczny"]), "oki_w_tym_oszczednosci": float(OKI["limit_oszczednosci"])}
    zmiesci = min(dlugo, lim["ikze"] + lim["ike"])
    s.krok("konta", {"limity_2027": lim, "z_kwoty_na_ponad_5_lat_miesci_sie_na_ike_i_ikze": zmiesci, "reszta": dlugo - zmiesci}, "rentgen-2027", ("kolejnosc_kont_2027",), f"limit IKE {_zl(lim['ike'])} i IKZE {_zl(lim['ikze'])}", zmiesci)
    s.krok("raty", {"raty": raty, "jedna_rata": dlugo / raty, "czeka_na_koncie_po_pierwszej_racie": dlugo - dlugo / raty}, "czekanie-na-krach-vs-regularne-wplaty-pln", (), f"{_zl(dlugo)} ÷ {raty}", dlugo / raty)
    u = [_U["wolna_gotowka_30_dni_1"], _U["wolna_gotowka_30_dni_2"]]
    if skad == "sprzedaz_mieszkania":
        u.insert(0, _U["wolna_gotowka_30_dni_3"])
    return s.oddaj({"podatek": podatek if skad != "sprzedaz_mieszkania" else None, "na_dlug": na_dlug, "na_poduszke": na_pod, "do_2_lat": a, "od_2_do_5_lat": b, "ponad_5_lat": dlugo}, dlugo, u, [("ike", ""), ("ikze", ""), ("oki", "art. 26")])


# ================================================================ 112. pierwsze inwestowanie
def sciezka_pierwsze_inwestowanie_pl(args: dict) -> dict:
    wpl, wyd, pod = _dodatnia(args, "wplata_mies", 1e6), _kw(args, "wydatki_mies", maks=1e6), _kw(args, "poduszka", 0)
    dlug, lat, start = _kw(args, "drogi_dlug", 0), _calkowita(args, "za_ile_lat", 20, 1, 40), _kw(args, "kwota_na_start", 0)
    s = _Sciezka("pierwsze_inwestowanie")
    pyt = {"bez_drogiego_dlugu": dlug == 0, "poduszka_na_3_miesiace": pod >= 3 * wyd, "pieniadze_niepotrzebne_przez_5_lat": lat >= 5}
    s.krok("trzy_pytania", {**pyt, "trzy_razy_tak": all(pyt.values()), "do_poduszki_brakuje": max(3 * wyd - pod, 0.0)}, "zacznij-tutaj", (), "3 × wydatki − poduszka", max(3 * wyd - pod, 0.0))
    h = s.licz("gdzie_trzymac_pieniadze_horyzont_pl", {"za_ile_lat": lat, "kwota": start or 12 * wpl})
    a = h["akcje_usa_w_zlotych_w_przeszlosci"]
    s.krok("porownanie", {"termin_lat": lat, "co_miesci_sie_w_terminie": h["co_miesci_sie_w_terminie"], "ryzyko_w_tym_terminie": h["ryzyko_w_tym_terminie"], "obligacje_ktore_skoncza_sie_na_czas": [o["kod"] for o in h["obligacje_ktore_skoncza_sie_na_czas"]],
                          "akcje_z_usa_sp500_w_zlotych_od_1995": a, "gotowka_na_stope_nbp": h["gotowka_na_stope_nbp_w_przeszlosci"], "badany_okres_lat": h["badany_okres_lat"]}, "horyzont-pieniedzy", ("gdzie_trzymac_pieniadze_horyzont_pl",))
    c = s.licz("koszt_czekania_start_pl", {"wplata_miesieczna": wpl, "wiek": 30, "wiek_docelowy": 30 + lat, "zwloka_lat": 5}) if lat > 5 else None
    o = s.licz("oplata_tfi_vs_etf_i_acc_dist_pl", {"wplata_miesieczna": wpl, "lata": [lat]})["oplaty"]
    o = next(iter(o.values()))
    s.krok("czekanie_i_oplaty", {"start_za_5_lat_zabiera": c["strata_przy_tej_samej_wplacie"] if c else None, "oplata_2_proc_rocznie_zabiera": o["fundusz_zabiera"], "z_oplata_2_proc": o["fundusz"], "z_oplata_0_07_proc": o["etf"], "wplacone": o["wplacone"]},
           "koszt-czekania", ("koszt_czekania_start_pl", "oplata_tfi_vs_etf_i_acc_dist_pl"), f"opłata 2% rocznie przez {lat} lat", o["fundusz_zabiera"])
    kwota = start or 12 * wpl
    rok = s.licz("gdzie_trzymac_pieniadze_horyzont_pl", {"za_ile_lat": 1, "kwota": kwota})
    s.krok("spadek", {"z_kwoty": kwota, "spadek_o_20_proc": 0.2 * kwota, "najgorsze_12_miesiecy_proc": rok["akcje_usa_w_zlotych_w_przeszlosci"]["najgorszy_wynik_proc"], "z_kwoty_zostaloby": rok["najgorzej_na_akcjach_z_tej_kwoty"], "czego_dotyczy": "akcje z USA (S&P 500) w złotych, po inflacji, od 1995 roku"},
           "przezyj-10-lat-polski-2016-2026", ("gdzie_trzymac_pieniadze_horyzont_pl",), f"20% z {_zl(kwota)}", 0.2 * kwota)
    p = s.licz("cenniki_etf_prowizja_pl", {"wplata_mies": wpl, "lata": lat})
    s.krok("prowizja", {"roznica_miedzy_cennikami": p["roznica_na_koncu"], "cenniki": [{"cennik": x["cennik"], "lepiej_kupowac": x["lepiej_kupowac"]} for x in p["cenniki"]]}, "prowizja-etf", ("cenniki_etf_prowizja_pl",), f"najdroższy i najtańszy cennik przez {lat} lat", p["roznica_na_koncu"])
    u = [_U["pierwsze_inwestowanie_1"], _U["pierwsze_inwestowanie_2"], _U["pierwsze_inwestowanie_3"]]
    return s.oddaj({"trzy_razy_tak": all(pyt.values()), "do_poduszki_brakuje": max(3 * wyd - pod, 0.0), "oplata_2_proc_rocznie_zabiera": o["fundusz_zabiera"], "roznica_miedzy_cennikami": p["roznica_na_koncu"]}, o["fundusz_zabiera"], u, [("ike", ""), ("ikze", "")])


# ================================================================ 113. rodzina 2+1
def sciezka_rodzina_i_dziecko_pl(args: dict) -> dict:
    mama, tata, wyd, pod = _dodatnia(args, "brutto_mamy", 1e6), _kw(args, "brutto_taty", 0, maks=1e6), _kw(args, "wydatki_mies", maks=1e6), _kw(args, "poduszka", 0)
    miasto = args.get("miasto") or "Warszawa"
    if not isinstance(miasto, str):
        raise ValueError("`miasto`: nazwa miasta")
    s = _Sciezka("rodzina")
    z = s.licz("zasilek_macierzynski_2027_pl", {"brutto_mies": mama, "brutto_taty_mies": tata or None})
    na_reke = lambda b: R.etat_rok(ROK, b)["netto"] / 12 if b else 0.0
    m0, m1, t0 = na_reke(mama), z["mama_na_reke_mies_w_przyblizeniu"]["macierzynski"], na_reke(tata)
    s.krok("zasilek", {"mama_na_reke_teraz": m0, "mama_na_reke_na_zasilku_w_przyblizeniu": m1, "mniej_co_miesiac": m0 - m1, "zasilek_razem_brutto": z["razem_brutto"], "tygodnie": z["tygodnie"], "przepada_gdy_tata_nie_wezmie_9_tygodni": z["przepada_gdy_tata_nie_wezmie_9_tygodni"]},
           "macierzynski-i-rodzina-2027", ("zasilek_macierzynski_2027_pl",), f"{_zl(m0)} − {_zl(m1)}", m0 - m1)
    k = s.licz("koszt_dziecka_0_18_pl", {"miasto": miasto, "pensja_brutto_na_urlopie": mama})
    s.krok("koszt", {"niemowle_mies": k["etapy_mies"]["niemowlę"], "zlobek_mies": k["etapy_mies"]["żłobek"], "pierwszy_rok": 12 * k["etapy_mies"]["niemowlę"], "od_panstwa_przez_18_lat": k["od_panstwa"], "srednio_mies_przez_18_lat": k["srednio_mies"]},
           "koszt-dziecka-polska", ("koszt_dziecka_0_18_pl",), "12 × koszt niemowlęcia", 12 * k["etapy_mies"]["niemowlę"])
    p = s.licz("para_wspolny_pit_i_limity_2027", {"a_kwota_mies": mama, "b_kwota_mies": tata, "b_zrodlo": "etat" if tata else "brak"})
    os_ = [R.etat_rok(ROK, x) for x in (mama, tata) if x]
    skl = sum(x["emerytalna_rentowa"] + x["chorobowa"] + x["zdrowotna"] for x in os_)
    ulga = R.ulga_na_dzieci(ROK, 1, p["pit_razem"], skl, sum(x["dochod_do_pit"] for x in p["osoby"].values()), True)
    s.krok("pit", {"wspolny_pit_daje": p["zyskujecie"], "ulga_na_dziecko": ulga["ulga"], "razem": p["zyskujecie"] + ulga["ulga"]}, "finanse-w-parze", ("para_wspolny_pit_i_limity_2027",), f"{_zl(p['zyskujecie'])} + {_zl(ulga['ulga'])}", p["zyskujecie"] + ulga["ulga"])
    # zostaje niższa z dwóch pensji; gdy jest tylko jedna, znika cały dochód z pracy
    zostaje = min(m0, t0) if tata else 0.0
    brak = max(wyd - zostaje, 0.0)
    s.krok("jedna_pensja", {"zostaje_na_reke_mies": zostaje, "brakuje_co_miesiac": brak, "poduszka_starczy_na_miesiecy": pod / brak if brak else None, "na_6_miesiecy_potrzeba": 6 * brak, "sprawdz": TEKSTY["listy"]["bliscy"]},
           "poduszka-finansowa", (), f"6 × ({_zl(wyd)} − {_zl(zostaje)})" if brak else "pensja, która zostaje, pokrywa wydatki", 6 * brak)
    o = s.licz("osiemset_plus_18_lat_pl", {})
    s.krok("do_18", {"wplacone": o["wplacono"], "po_inflacji": o["po_uwzglednieniu_inflacji"]}, "800-plus-do-18-lat", ("osiemset_plus_18_lat_pl",), "800 zł przez 216 miesięcy w obligacjach rodzinnych, po inflacji", o["po_uwzglednieniu_inflacji"]["ROD"])
    u = [_U["rodzina_i_dziecko_1"], _U["rodzina_i_dziecko_2"], _U["rodzina_i_dziecko_3"]]
    return s.oddaj({"mniej_co_miesiac_na_zasilku": m0 - m1, "pierwszy_rok_dziecka": 12 * k["etapy_mies"]["niemowlę"], "pit_i_ulga_w_roku": p["zyskujecie"] + ulga["ulga"], "na_6_miesiecy_z_jedna_pensja_potrzeba": 6 * brak}, m0 - m1, u, [("pit", "art. 6 ust. 2 i art. 27f")])


# ================================================================ 114. emerytura po 45
def sciezka_emerytura_po_45_pl(args: dict) -> dict:
    wiek, plec, zar, cel = _calkowita(args, "wiek", None, 35, 64), _wybor(args, "plec", ("kobieta", "mezczyzna"), None), _dodatnia(args, "zarobki_brutto_mies", 1e6), _dodatnia(args, "chce_na_reke_mies", 1e6)
    forma, em = _wybor(args, "forma", ("uop", "jdg"), "uop"), 60 if plec == "kobieta" else 65
    if wiek >= em:
        raise ValueError(f"wiek emerytalny to {em} lat; ta ścieżka jest dla osób przed emeryturą")
    s = _Sciezka("emerytura_po_45")
    x = s.licz("luka_emerytalna_zus", {"wiek": wiek, "wiek_emerytalny": em, "forma": forma, "zarobki_mies": zar, "cel_netto_mies": cel, "kapital_w_zus": args.get("kapital_w_zus")})
    e, luka = x["emerytura_z_ZUS"], max(x["luka_mies"], 0.0)
    s.krok("zus", {"wiek_emerytalny": em, "lat_do_emerytury": x["lat_do_emerytury"], "emerytura_brutto": e["brutto"], "emerytura_na_reke": e["netto"], "procent_dzisiejszej_wyplaty": 100 * x["stopa_zastapienia_netto"], "podniesiona_do_najnizszej": e["podniesiona_do_najnizszej"]},
           "ile-dostane-emerytury-z-zus-luka", ("luka_emerytalna_zus",), "składki ÷ miesiące dalszego życia, minus podatek i zdrowotna", e["netto"])
    s.krok("brakuje", {"chcesz_na_reke": cel, "z_zus_na_reke": e["netto"], "brakuje_mies": luka, "ceny": "dzisiejsze"}, "kalkulator-emerytura-zus-luka", ("luka_emerytalna_zus",), f"{_zl(cel)} − {_zl(e['netto'])}", luka)
    razem = 0.0
    if luka >= 0.01:
        plan = lambda pit: s.licz("plan_wplat_na_emeryture_pl", {"brakuje_mies": luka, "wiek": wiek, "wiek_emerytury": em, "brutto_mies": zar if forma == "uop" else None, "firma": forma == "jdg", "pit_proc": pit})
        p12, p32 = plan(12), plan(32)
        prog = 32 if forma == "uop" and R.etat_rok(ROK, zar)["brutto"] - sum(R.etat_rok(ROK, zar)[k] for k in ("emerytalna_rentowa", "chorobowa")) - 3000 > 120_000 else 12
        p = p32 if prog == 32 else p12
        razem = p["z_kieszeni_mies"]
        w = {"z_kieszeni_mies": razem, "podzial": p["podzial"], "przyjety_prog_pit": prog, "z_kieszeni_przy_pit_12": p12["z_kieszeni_mies"], "z_kieszeni_przy_pit_32": p32["z_kieszeni_mies"], "gdy_zaczniesz_za_5_lat_z_kieszeni_mies": p["gdy_zaczniesz_za_5_lat_z_kieszeni_mies"]}
    else:
        w = {"z_kieszeni_mies": 0.0, "podzial": []}
    w["limity_2027"] = {"ike": KONTA["ike"], "ikze": KONTA["ikze_firma" if forma == "jdg" else "ikze"]}
    s.krok("wplaty", w, "kalkulator-emerytura-zus-luka", ("plan_wplat_na_emeryture_pl",), "PPK, IKZE, IKE i OKI po kolei, aż brak zniknie", razem)
    if _jest(args, "emerytura_malzonka_brutto"):
        r = s.licz("renta_wdowia_2027", {"wlasna_emerytura": e["brutto"], "emerytura_zmarlej_osoby": _kw(args, "emerytura_malzonka_brutto", maks=1e6), "plec": plec, "wiek": em})
        s.krok("we_dwoje", {k: r[k] for k in ("warunki_spelnione", "renta_rodzinna_brutto", "wybierz", "brutto_mies", "wiecej_niz_jedno_swiadczenie")}, "kalkulator-emerytura-zus-luka", ("renta_wdowia_2027",), "gdyby w dniu emerytury została jedna osoba", r["brutto_mies"])
    else:
        s.krok("we_dwoje", {"podaj": "`emerytura_malzonka_brutto`, żeby policzyć rentę wdowią"}, "kalkulator-emerytura-zus-luka", ("renta_wdowia_2027",))
    s.krok("zeszyt", {"zapisz": {"brakuje_mies": luka, "z_kieszeni_mies": razem, "sprawdz_ponownie_w_roku": ROK + 1}}, "zeszyt")
    u = [_U["emerytura_po_45_1"], _U["emerytura_po_45_2"]]
    return s.oddaj({"z_zus_na_reke": e["netto"], "brakuje_mies": luka, "z_kieszeni_mies": razem}, luka, u, [("fus", "art. 24 i 26")])


# ================================================================ rejestr
_zl_pole = lambda opis, **k: {**_LICZBA, "description": f"{opis}, zł", **k}
_WYD = _zl_pole("Wydatki domu na miesiąc")
NARZEDZIA = [
    _n("sciezka_pierwsze_mieszkanie_pl", "Pierwsze mieszkanie w 5 krokach", "Prowadzi przez zakup pierwszego mieszkania: pieniądze na start, rata dziś i po wzroście oprocentowania, porównanie ofert, poduszka po zakupie i pierwsze 5 lat kredytu.",
       {"cena": _zl_pole("Cena mieszkania"), "wydatki_mies": _WYD, "gotowka": _zl_pole("Ile masz odłożone", default=0), "dochod_na_reke_mies": _zl_pole("Dochód domu na rękę"), "wklad_proc": {**_LICZBA, "default": 20, "description": "Wkład własny w procentach ceny"},
        "oprocentowanie": {**_LICZBA, "default": 6.5, "description": "Oprocentowanie kredytu w procentach"}, "lata": {"type": "integer", "minimum": 1, "maximum": 35, "default": 25}, "rynek": {"type": "string", "enum": ["wtorny", "pierwotny"], "default": "wtorny"},
        "pierwsze_mieszkanie": {"type": "boolean", "default": True, "description": "Nikt z kupujących nie miał mieszkania ani domu, więc bez PCC"}, "remont": _zl_pole("Remont i wyposażenie", default=0), "posrednik_proc": {**_LICZBA, "default": 0, "description": "Prowizja pośrednika w procentach ceny"},
        "nadplata_mies": _zl_pole("Nadpłata co miesiąc", default=0)}, ["cena", "wydatki_mies"]),
    _n("sciezka_etat_na_b2b_pl", "Z etatu na własną firmę w 5 krokach", "Prowadzi przez przejście z etatu na B2B: faktura równa etatowi, porównanie form podatku, kolejne etapy ZUS, kwota do odkładania na podatek i pułapki przy byłym pracodawcy.",
       {"pensja_brutto": _zl_pole("Pensja brutto na etacie"), "faktura_netto": _zl_pole("Proponowana faktura bez VAT; bez tego przyjmuję fakturę równą etatowi"), "koszty_firmowe_mies": _zl_pole("Koszty firmy na miesiąc", default=0),
        "stawka_ryczaltu": {**_LICZBA, "enum": [8.5, 12, 14, 15, 17], "default": 12, "description": "Stawka ryczałtu w procentach"}, "zus": {"type": "string", "enum": ["start", "maly", "duzy"], "default": "duzy"}, "praca_dla_bylego_pracodawcy": {"type": "boolean", "default": False}}, ["pensja_brutto"]),
    _n("sciezka_wolna_gotowka_30_dni_pl", "Wolne pieniądze albo spadek: plan na 30 dni", "Dzieli wolną kwotę po kolei: podatek od spadku lub darowizny, drogi dług, poduszka, pieniądze na 2 lata, na 2 do 5 lat i na dłużej. Podaje limity kont i wielkość raty.",
       {"kwota": _zl_pole("Wolna kwota"), "wydatki_mies": _WYD, "skad": {"type": "string", "enum": ["oszczednosci", "spadek", "darowizna", "sprzedaz_mieszkania"], "default": "oszczednosci"},
        "od_kogo": {"type": "string", "enum": ["malzonek", "rodzic", "dziecko_lub_wnuk", "dziadkowie", "rodzenstwo", "ojczym_macocha_pasierb", "tesciowie_ziec_synowa", "wujek_ciotka", "siostrzeniec_bratanek", "szwagier", "partner_bez_slubu", "inna_osoba"], "description": "Potrzebne przy spadku i darowiźnie"},
        "poduszka": _zl_pole("Poduszka, którą już masz", default=0), "poduszka_miesiecy": {**_LICZBA, "default": 3}, "drogi_dlug": _zl_pole("Karta, pożyczka, debet", default=0), "drogi_dlug_proc": {**_LICZBA, "default": 14.5, "description": "Oprocentowanie długu w procentach"},
        "potrzebne_do_2_lat": _zl_pole("Wydasz w ciągu 2 lat", default=0), "potrzebne_za_2_do_5_lat": _zl_pole("Wydasz za 2 do 5 lat", default=0), "raty": {"type": "integer", "minimum": 1, "maximum": 24, "default": 6}, "firma": {"type": "boolean", "default": False, "description": "Własna firma: wyższy limit IKZE"}}, ["kwota", "wydatki_mies"]),
    _n("sciezka_pierwsze_inwestowanie_pl", "Pierwsze inwestowanie w 5 krokach", "Sprawdza, czy to dobry moment na start, porównuje lokatę, obligacje i ETF według terminu, liczy koszt czekania i opłat, spadek o 20% i prowizję przy podanej wpłacie. Nie wskazuje firm.",
       {"wplata_mies": _zl_pole("Wpłata co miesiąc"), "wydatki_mies": _WYD, "poduszka": _zl_pole("Poduszka", default=0), "drogi_dlug": _zl_pole("Karta, pożyczka, debet", default=0), "za_ile_lat": {"type": "integer", "minimum": 1, "maximum": 40, "default": 20, "description": "Za ile lat wydasz te pieniądze"},
        "kwota_na_start": _zl_pole("Jednorazowa kwota na początek", default=0)}, ["wplata_mies", "wydatki_mies"]),
    _n("sciezka_rodzina_i_dziecko_pl", "Dziecko w drodze: finanse rodziny w 5 krokach", "Dla rodziny 2+1: dochód na macierzyńskim, koszt pierwszego roku i żłobka, wspólny PIT z ulgą na dziecko, poduszka na czas jednej pensji i 800+ odkładane do 18. urodzin.",
       {"brutto_mamy": _zl_pole("Pensja brutto mamy"), "brutto_taty": _zl_pole("Pensja brutto taty", default=0), "wydatki_mies": _WYD, "poduszka": _zl_pole("Poduszka", default=0), "miasto": {"type": "string", "default": "Warszawa"}}, ["brutto_mamy", "wydatki_mies"]),
    _n("sciezka_emerytura_po_45_pl", "Emerytura po 45: 5 kroków", "Dla osoby po 45. roku życia: emerytura z ZUS na rękę, ile zabraknie co miesiąc, ile wpłacać na PPK, IKZE, IKE i OKI, renta wdowia w małżeństwie i liczby do zapisania.",
       {"wiek": {"type": "integer", "minimum": 35, "maximum": 64}, "plec": {"type": "string", "enum": ["kobieta", "mezczyzna"]}, "zarobki_brutto_mies": _zl_pole("Zarobki brutto, a przy firmie przychód"), "chce_na_reke_mies": _zl_pole("Ile chcesz mieć na emeryturze na rękę, w dzisiejszych cenach"),
        "forma": {"type": "string", "enum": ["uop", "jdg"], "default": "uop"}, "kapital_w_zus": _zl_pole("Stan konta i subkonta z PUE ZUS"), "emerytura_malzonka_brutto": _zl_pole("Emerytura brutto małżonka")}, ["wiek", "plec", "zarobki_brutto_mies", "chce_na_reke_mies"]),
]
FUNKCJE = {n["name"]: globals()[n["name"]] for n in NARZEDZIA}
SCIEZKI_PORTALU = {"sciezka_pierwsze_mieszkanie_pl": "wklad-10-czy-20-procent", "sciezka_etat_na_b2b_pl": "kalkulator-uop-vs-jdg-2027", "sciezka_wolna_gotowka_30_dni_pl": "spadek-i-darowizna",
                   "sciezka_pierwsze_inwestowanie_pl": "zacznij-tutaj", "sciezka_rodzina_i_dziecko_pl": "macierzynski-i-rodzina-2027", "sciezka_emerytura_po_45_pl": "ile-dostane-emerytury-z-zus-luka"}
