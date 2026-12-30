"""Buduje parametry 2027 dla obu pakietów wspólnych wzorów i złote wektory testowe.

    python scripts/zbuduj_core.py             # params_2027.json, params2027.ts, packages/golden_vectors_v2027.json, README w pakietach
    python scripts/zbuduj_core.py --sprawdz   # exit 1, gdy pliki są nieaktualne

Parametry pochodzą z jednego miejsca: `oki.py`, `ulga_powrot.py` i plików w `dane/`. Wynik wzorcowy liczy serwer MCP (osobny kod, sprawdzony
własnymi testami), a wektory `reczny` i `konstrukcja` mają wynik policzony na kartce albo znany z góry. Pakiety wspólnych wzorów nigdy nie liczą wzorca dla siebie.
"""
from __future__ import annotations

import json
import random
import re
import sys
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from finanse_pl_mcp import coast, dlugi, emerytura, krach, kredyt, mapa_pensji, obligacje, oki, pit38, podwyzka, ppk, progi, spolka, tfi, timing, tlo, ulga_powrot, uop_jdg, wyplaty  # noqa: E402
import wzorzec_bootstrap  # noqa: E402
from finanse_pl_mcp.narzedzia import UPO_DYWIDENDY, zl_pelne  # noqa: E402

PACZKI = REPO / "packages"
WEKTORY = PACZKI / "golden_vectors_v2027.json"


def parametry() -> dict:
    lata = range(krach.OD, krach.DO + 1)
    return {
        "opis": "Parametry na 2027 rok. Źródła: ustawy i obwieszczenia opisane w src/finanse_pl_mcp/oki.py (ZRODLA_OKI). "
                "Zwroty akcji: A. Damodaran (NYU Stern), https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html, kursy: NBP, inflacja: GUS.",
        "placa_minimalna": oki.PLACA_MINIMALNA_2027,
        "pit": {"stawka_1": oki.PIT_PROG_1, "stawka_2": oki.PIT_PROG_2, "prog": oki.PIT_PROG_KWOTA, "kwota_zmniejszajaca": oki.KWOTA_ZMNIEJSZAJACA,
                "koszty_etat": oki.KUP_ETAT_ROK, "koszty_zlecenie": mapa_pensji.KUP_ZLECENIE, "liniowy": oki.PIT_LINIOWY, "belka": oki.BELKA},
        "zus": {"emerytalna": 0.1952, "rentowa": 0.08, "chorobowa": 0.0245, "wypadkowa": 0.0167, "fundusz_pracy": oki.FUNDUSZ_PRACY, "fgsp": 0.001,
                "emerytalna_pracownik": 0.0976, "rentowa_pracownik": 0.015, "emerytalna_firma": 0.0976, "rentowa_firma": 0.065,
                "zdrowotna": oki.SKLADKA_ZDROWOTNA, "zdrowotna_min_rok": round(oki.ZDROWOTNA_MIN_ROK_2027, 2), "zdrowotna_liniowy": oki.ZDROWOTNA_LINIOWY, "limit_zdrowotnej_liniowy": oki.LIMIT_ZDROWOTNEJ_LINIOWY_2027,
                "limit_roczny": oki.LIMIT_30_KROTNOSCI_2027, "prognoza_plac": oki.PROGNOZA_PLAC_2027, "srednia_iv_kw": oki.SREDNIA_IV_KW_2026},
        "oki": {"stawka_2027": oki.STAWKA_2027, "czesc_stopy": oki.WSP_STAWKI, "stawka_min": oki.STAWKA_MIN, "stopa_ref": oki.STOPA_REF_31_10_2026,
                "limit_oszczednosci": oki.LIMIT_OSZCZ, "limit_laczny": oki.LIMIT_LACZNY},
        "dywidendy_umowa": dict(UPO_DYWIDENDY),
        "ike": {"limit": oki.LIMIT_IKE_2027},
        "ikze": {"limit": oki.LIMIT_IKZE_2027, "limit_firma": oki.LIMIT_IKZE_JDG_2027, "podatek_wyplaty": oki.IKZE_PODATEK_WYPLATY},
        "ppk": {"powitalna": ppk.POWITALNA, "doplata_roczna": ppk.DOPLATA_ROCZNA, "oplata_max": ppk.OPLATA_MAX},
        "strata": {"lat": oki.STRATA_LAT, "czesc_roczna": oki.STRATA_CZESC_ROCZNA, "jednorazowo": oki.STRATA_JEDNORAZOWO},
        "ulga_na_powrot": {"limit": ulga_powrot.LIMIT, "lat": ulga_powrot.LAT},
        "obligacje": {o["kod"]: {"miesiecy": o["miesiecy"], "okres_mies": o["okresMies"], "kapitalizacja": o["kapitalizacja"], "typ": o["typ"],
                                 "pierwsza": o["pierwsza"], "marza": o["marza"] or 0, "odsetki_wykup": o.get("odsetkiWykup", 0), "oplata": o["oplata"], "oplata_tryb": o["oplataTryb"]}
                      for o in obligacje.OBLIGACJE},
        "majatek_2016": {"decyle_zl": [round(x, 2) for x in tlo.DECYLE], "ceny_od_badania": round(tlo.ceny_od_badania(), 6), "ceny_do": tlo.CENY_STAN},
        "spolka": {"cit": oki.CIT, "cit_maly": oki.CIT_MALY, "estonski": oki.ESTONSKI, "estonski_maly": oki.ESTONSKI_MALY, "odliczenie": oki.ESTONSKI_ODLICZENIE,
                   "odliczenie_maly": oki.ESTONSKI_ODLICZENIE_MALY, "limit_2_mln_eur": oki.LIMIT_2_MLN_EUR_2027, "danina": oki.DANINA_STAWKA, "danina_prog": oki.DANINA_PROG},
        "koszty_tfi": {"opis": "Mediana kosztu rocznego z dokumentów KID funduszy 12 towarzystw (bieżące, transakcyjne i opłata za wynik). To nie jest cały rynek.",
                       "stan": "2026-12-23", "mediany": dict(tfi.MEDIANY)},
        "ceny": {k: podwyzka.D[k] for k in ("od", "do", "zrodlo", "mm", "rr")},
        "krach": {"akcje_usd": {str(r): round(krach.USA[r], 6) for r in lata}, "usdpln": {str(r): krach.KURS[r] for r in range(krach.OD - 1, krach.DO + 1)},
                  "inflacja": {str(r): round(krach.CPI[r] / 100, 6) for r in lata}},
    }


# ================================================================ wzorzec z serwera MCP: (dane) -> wynik w polach wspólnego kontraktu
def w_oki_podatek(oszczednosci=0.0, inwestycje=0.0, bez_zwolnienia=0.0, rok=2027, stopa_ref=oki.STOPA_REF_31_10_2026):
    st = oki.stawka(rok, stopa_ref)
    x = oki.podatek_oki({"oszcz": oszczednosci, "inw": inwestycje, "niekwal": bez_zwolnienia}, st)
    return {"stawka": st, "zwolnione": x["zwolnione_oszcz"] + x["zwolnione_inw"], "podstawa": x["podstawa"], "podatek": x["podatek"],
            "podatek_zl": zl_pelne(zl_pelne(x["podstawa"]) * st)}


def w_oki_po_latach(kapital, zwrot, lata, grupa="inwestycje", stopa_ref=oki.STOPA_REF_31_10_2026):
    x = oki.oki_konto(kapital, zwrot, lata, {"oszczednosci": "oszcz", "inwestycje": "inw", "bez_zwolnienia": "niekwal"}[grupa], oki.stawki(lata, stopa_ref))
    return {"na_koniec": x["wartosc_koncowa"], "podatki_razem": sum(x["podatki"])}


def w_konta_po_latach(kwota, zwrot, lata, stawka_pit=oki.PIT_PROG_1):
    return {"ike": kwota * (1 + zwrot) ** lata, "ikze": oki.ikze_wynik(kwota, zwrot, lata, stawka_pit),
            "ikze_ze_zwrotu_pit": oki.zwykle_konto_akum(stawka_pit * kwota, zwrot, lata - 1), "zwykle": oki.zwykle_konto_akum(kwota, zwrot, lata),
            "zwykle_podatek_co_rok": oki.zwykle_konto_coroczna(kwota, zwrot, lata), "ponad_limit_ike": max(kwota - oki.LIMIT_IKE_2027, 0),
            "ponad_limit_ikze": max(kwota - oki.LIMIT_IKZE_2027, 0)}


def w_obligacja(kod, kwota, miesiecy, inflacja=0.025, konto="zwykle", stopa_ref=oki.STOPA_REF_31_10_2026):
    x = obligacje.symuluj_obligacje(obligacje.obligacja(kod), kwota, miesiecy, inflacja, konto, stopa_ref)
    return {"na_reke": x["koniec"], "podatek": x["podatek"], "oplaty": x["oplaty_wykupu"], "przed_terminem": x["przedterminowo"],
            "po_inflacji": x["realnie"], "rocznie": x["rocznie"]}


def w_ppk(pensja, lata, zwrot=0.05, wplata_pracownika=0.02, wplata_firmy=0.015, stawka_pit=0.12, oplata=0.005):
    x = ppk.symuluj(pensja, lata, wplata_pracownika, wplata_firmy, zwrot, oplata, stawka_pit)
    z = x["zostac_zwrot_przed_60"]
    return {"zostac_do_60": x["zostac_do_60"]["do_reki"], "wyplata_przed_60": z["do_reki"], "wyplata_przed_60_do_zus": z["do_zus"],
            "samemu": x["wypisac_i_inwestowac_samemu"]["do_reki"], "z_wlasnej_kieszeni": x["wplaty"]["wlasne_pieniadze"]}


def _etat(e):
    return {**{k: e[k] for k in ("brutto", "spoleczne", "zdrowotna", "koszt_firmy", "pit")}, "na_reke": e["netto"]}


def w_dzialalnosc(forma, przychod, koszty=0.0, zus="duzy", stawka_ryczaltu=0.12):
    x = uop_jdg.rok_jdg(forma, przychod, koszty, zus, stawka_ryczaltu)
    return {"spoleczne": x["spoleczne"], "zdrowotna": x["zdrowotna"], "pit": x["pit"], "na_reke": x["netto"]}


def w_ulga(kwota_mies, forma="uop", koszty_mies=0.0, zus="duzy", stawka_ryczaltu=0.12):
    x = ulga_powrot.policz(forma, kwota_mies, koszty_mies, zus, stawka_ryczaltu)
    return {"pit_bez_ulgi": x["bez_ulgi_rok"]["pit"], "pit_z_ulga": x["z_ulga_rok"]["pit"], "zysk_rocznie": x["zysk_rocznie"], "zysk_razem": x["zysk_przez_4_lata"]}


def w_pit38(rok, transakcje, straty=()):
    x = pit38.pit38(transakcje, list(straty), rok)
    return {**{k: x[k] for k in ("przychod", "koszty", "dochod", "podstawa_zl", "podatek_zl", "strata_roku")}, "odliczone_straty": x["odliczone_straty"]["odliczono"]}


def w_dywidenda(brutto, pobrano, kurs=1.0, limit_odliczenia=0.19):
    x = pit38.dywidenda(brutto, kurs, pobrano, limit_odliczenia)
    return {"brutto_pln": x["brutto_pln"], "pobrany_za_granica": x["pobrany_u_zrodla"], "odliczenie": x["odliczenie"], "doplata": x["doplata"], "doplata_zl": zl_pelne(x["doplata"]),
            "na_reke": x["netto_po_wszystkim"]}


def w_nadplata(kapital, oprocentowanie, miesiecy, nadplata_mies=0.0, nadplata_jednorazowa=0.0, miesiac_jednorazowej=12, tryb="okres"):
    a = kredyt.symuluj(kapital, oprocentowanie, miesiecy, tryb=tryb)
    b = kredyt.symuluj(kapital, oprocentowanie, miesiecy, nadplata_mies, nadplata_jednorazowa, miesiac_jednorazowej, tryb)
    return {"rata": a["rata_poczatkowa"], "odsetki_bez_nadplaty": a["odsetki"], "odsetki": b["odsetki"], "oszczednosc": a["odsetki"] - b["odsetki"],
            "miesiecy": b["miesiace"], "miesiecy_krocej": a["miesiace"] - b["miesiace"]}


def w_krach(rok_startu, lata, kwota=0.0, wplata_roczna=0.0):
    x = krach.symuluj(rok_startu, lata, kwota, wplata_roczna)[-1]
    return {**{k: x[k] for k in ("wplacone", "wartosc", "wartosc_bez_zmian_kursu", "wartosc_po_inflacji")},
            "najwiekszy_spadek": krach.obsuniecie(rok_startu, lata, True)["spadek_proc"] / 100}


def w_coast(wiek, wydatki_mies, wiek_docelowy=60, wiek_emerytury_zus=65, emerytura_zus_mies=0.0, kapital_teraz=0.0, wplata_mies=0.0, zwrot_realny=0.04,
            stopa_wyplaty=0.04, konto="ike", inflacja=0.025, dochod_barista_mies=None):
    x = coast.policz(wiek, wiek_docelowy, wiek_emerytury_zus, wydatki_mies, emerytura_zus_mies, kapital_teraz, wplata_mies, zwrot_realny, stopa_wyplaty,
                     konto, inflacja, dochod_barista_mies)
    w = {"kapital_na_emeryture": x["kapital_na_emeryture"], "coast_dzis": x["coast_dzis"],
         "coast_za_miesiecy": x["coast_osiagniesz"] and x["coast_osiagniesz"]["za_miesiecy"]}
    return w if dochod_barista_mies is None else {**w, "barista_dzis": x["barista"]["potrzeba_dzis"]}


def w_wyplaty(wyplata_mies, zwykle=0.0, zwykle_wplacone=None, oki=0.0, ikze=0.0, ike=0.0, zus_mies=0.0, wiek_zus=65, wiek=60, do_wieku=90, zwrot=0.05, inflacja=0.025,
              zwolnienie_oki=100_000.0, stopa_ref=0.0375):
    x = wyplaty.porownaj(wiek=wiek, zwykle=zwykle, koszt=zwykle if zwykle_wplacone is None else zwykle_wplacone, w_oki=oki, ikze=ikze, ike=ike, wyplata_mies=wyplata_mies,
                         zus_mies=zus_mies, wiek_zus=wiek_zus, zwrot=zwrot, inflacja=inflacja, zwolnienie_oki=zwolnienie_oki, stopa_ref=stopa_ref, do_wieku=do_wieku)
    litery = dict(zip(wyplaty.STRATEGIE, "abc"))
    w = {f"{litery[n]}_{k}": v[k] for n, v in x["strategie"].items() for k in ("podatki", "podatki_dzis", "starcza_na_lat", "zostaje", "zostaje_dzis")}
    return {**w, "najlepsza": litery[x["najlepsza"]]}


def w_prog(typ, **d):
    if typ == "nadplata_vs_etf":
        def f(x):
            w = kredyt.nadplata_czy_etf(d["kapital"], d["oprocentowanie"], d["miesiecy"], d["nadplata_mies"], x)
            return w["etf"] - w["nadplata"]
        siatka, a, b = progi.rowno(0, 0.4, 20), "etf", "nadplata"
    elif typ == "lokata_vs_obligacje":
        o = d["obligacja"]
        reszta = (o["miesiecy"], o.get("inflacja", 0.025), o.get("konto", "zwykle"))
        cel = obligacje.symuluj_obligacje(obligacje.obligacja(o["kod"]), o["kwota"], *reszta)["koniec"]

        def f(x):
            return obligacje.symuluj_lokate(x, o["kwota"], *reszta)["koniec"] - cel
        siatka, a, b = progi.rowno(0, 0.6, 60), "lokata", "obligacje"
    else:
        grupa = {"inwestycje": "inw", "oszczednosci": "oszcz", "bez_zwolnienia": "niekwal"}[d.get("grupa", "inwestycje")]

        def f(x):
            return oki.oki_konto(x, d["zwrot"], d["lata"], grupa)["wartosc_koncowa"] - oki.zwykle_konto_akum(x, d["zwrot"], d["lata"])
        siatka, a, b = progi.ilorazowo(1000, 1e8, 60), "oki", "zwykle"
    w = progi.szukaj(f, siatka, 1e-13)
    if w:
        return {"prog": w[0]["prog"], "ponizej": a if w[0]["przed"] > 0 else b, "powyzej": a if w[0]["po"] > 0 else b}
    ost = [x for x in map(f, siatka) if abs(x) >= 1e-6]
    kto = None if not ost else a if ost[-1] > 0 else b
    return {"prog": None, "ponizej": kto, "powyzej": kto}


def w_stres(kapital, oprocentowanie, miesiecy, zmiana, dochod_mies, stala_mies=0, nadplata_mies=0.0, nadplata_miesiecy=36):
    """Saldo ze wzoru zamkniętego: wartość przyszła kredytu minus wartość przyszła rat i nadpłat."""
    i, dzis = oprocentowanie / 12, kredyt.rata_annuitetowa(kapital, oprocentowanie, miesiecy)

    def fv(n):
        return n if i == 0 else ((1 + i) ** n - 1) / i
    np = min(stala_mies, nadplata_miesiecy)
    saldo = kapital * (1 + i) ** stala_mies - dzis * fv(stala_mies) - nadplata_mies * fv(np) * (1 + i) ** (stala_mies - np)
    nowa = kredyt.rata_annuitetowa(saldo, max(oprocentowanie + zmiana, 0.0), miesiecy - stala_mies)
    return {"rata_dzis": dzis, "saldo_przy_zmianie": saldo, "rata_po_zmianie": nowa, "wzrost_raty": nowa - dzis, "dsti_dzis": dzis / dochod_mies,
            "dsti_po_zmianie": nowa / dochod_mies, "poduszka_6_rat": 6 * nowa}


def w_majatek(aktywa, dlugi=0.0):
    n = aktywa - dlugi
    wtedy = n / round(tlo.ceny_od_badania(), 6)
    p, granica = tlo.percentyl(wtedy)
    return {"majatek_netto": n, "w_zlotych_z_2016": wtedy, "percentyl": p, "tylko_granica": granica, "percentyl_bez_poprawki_na_ceny": tlo.percentyl(n)[0]}


def w_minuty(cena, placa_mies, godziny_mies=168):
    return {"placa_za_godzine": placa_mies / godziny_mies, "minuty": cena * godziny_mies * 60 / placa_mies}


def w_podwyzka(rok_od, wtedy, dzis, miesiac_od=1):
    x = podwyzka.policz(rok_od, miesiac_od, wtedy, dzis)
    return {"mnoznik_cen": 1 + x["ceny_wzrosly"], "potrzeba": x["potrzeba_dzis"], "realnie": x["zmiana_po_inflacji"], "roznica": x["roznica_mies"], "kwotowo": x["zmiana_na_przelewie"]}


def w_godzina(netto, godziny_tyg, dojazd_min=0, koszty_mies=0, koszt_zakupu=0):
    x = podwyzka.godzina(netto, godziny_tyg, dojazd_min, koszty_mies, koszt_zakupu)
    return {**{k: x[k] for k in ("zwykla_stawka", "prawdziwa_stawka", "zakup_godzin", "zakup_dni", "zakup_miesiecy")}, "godziny_mies": x["godzin_w_miesiacu"], "dojazdy_mies": x["w_tym_dojazdy"]}


def w_dlugi(doplata_mies=0.0, **d):
    x, w = dlugi.porownaj(d["dlugi"], doplata_mies), {}
    for n in ("raty", "lawina", "kula"):
        w |= {f"{n}_{k}": x[n] and x[n][k] for k in ("miesiecy", "odsetki", "konce")}
    return {"budzet": x["budzet"], **w, "lawina_taniej": x["kula"]["odsetki"] - x["lawina"]["odsetki"] if x["lawina"] and x["kula"] else None}


def w_tfi(kategoria, kwota, lata, zwrot=0.05, oplata=None):
    med = tfi.MEDIANY[kategoria]
    x, y = (tfi.koszt_po_latach(o, kwota, lata, zwrot) for o in (med if oplata is None else oplata, med))
    return {"mediana": med, "oplata": x["koszt_roczny"], "bez_kosztow": x["na_koniec"] + x["koszt_razem"], "na_koniec": x["na_koniec"], "koszt_razem": x["koszt_razem"],
            "na_koniec_mediana": y["na_koniec"], "roznica_do_mediany": x["na_koniec"] - y["na_koniec"]}


def w_spolka(przychod, koszty=0.0, na_zycie_mies=0.0, zus="duzy", stawka_ryczaltu=0.12, wspolnicy="jeden", ksiegowosc_mies=1200.0):
    x = spolka.porownaj(przychod, koszty, na_zycie_mies, zus, stawka_ryczaltu, wspolnicy, ksiegowosc_mies)
    w = {f"{f}_{k}": v and v[k] for f, v in x["warianty"].items() for k in ("podatki", "majatek", "po_wyplacie", "zostaje", "brak") + (("dywidenda",) if f in ("cit", "estonski") else ())}
    return {**w, **{k: x[k] for k in ("skladki_wspolnika", "najlepsza_teraz", "najlepsza_po_wyplacie")}}


def w_timing(rok_startu, lata, wplata_roczna, spadek=0.2):
    x = timing.policz(rok_startu, lata, wplata_roczna, spadek)
    return {**{k: v for k, v in x.items() if k != "ceny_wzrosly"}, "mnoznik_cen": 1 + x["ceny_wzrosly"]}


SERWER = {"block_bootstrap_pln": wzorzec_bootstrap.bootstrap, "korelacje_pln": wzorzec_bootstrap.korelacje, "oki_podatek": w_oki_podatek, "oki_po_latach": w_oki_po_latach, "konta_po_latach": w_konta_po_latach, "obligacja": w_obligacja, "ppk": w_ppk,
          "umowa_o_prace": lambda brutto_mies: _etat(uop_jdg.rok_etatu(brutto_mies)),
          "umowa_zlecenie": lambda brutto_mies, chorobowa=True: _etat(mapa_pensji.rok_zlecenia(brutto_mies, chorobowa)),
          "dzialalnosc": w_dzialalnosc, "ulga_na_powrot": w_ulga, "pit38": w_pit38, "dywidenda": w_dywidenda, "nadplata_kredytu": w_nadplata,
          "krach_w_zlotych": w_krach, "coast_fire": w_coast, "kolejnosc_wyplat": w_wyplaty, "prog_odwrocenia": w_prog, "stres_raty": w_stres, "majatek_percentyl": w_majatek, "minuty_pracy": w_minuty,
          "podwyzka": w_podwyzka, "godzina_zycia": w_godzina, "splata_dlugow": w_dlugi, "koszty_tfi": w_tfi, "jdg_vs_spolka": w_spolka, "timing_vs_dca": w_timing}


# ================================================================ przypadki
def t(typ, data, ilosc, cena, instrument="ETF", **k):
    return {"typ": typ, "data": data, "instrument": instrument, "ilosc": ilosc, "cena": cena, **k}


def przeplywy(*pary):
    return {"przeplywy": [{"data": d, "kwota": k} for d, k in pary]}


# (funkcja, dane, wynik policzony na kartce, rachunek)
RECZNE = [
    ("oki_podatek", {"inwestycje": 100_274}, {"podstawa": 274, "podatek": 2.329, "podatek_zl": 2}, "(100 274 - 100 000) × 0,85%"),
    ("oki_podatek", {"oszczednosci": 40_000, "inwestycje": 90_000}, {"zwolnione": 100_000, "podstawa": 30_000, "podatek_zl": 255}, "25 000 + 75 000 bez podatku, 30 000 × 0,85%"),
    ("oki_podatek", {"bez_zwolnienia": 10_000, "rok": 2028, "stopa_ref": 0.0375}, {"stawka": 0.0071, "podatek_zl": 71}, "19% × 3,75% = 0,7125%, w dół 0,71%"),
    ("oki_podatek", {"bez_zwolnienia": 10_000, "rok": 2029, "stopa_ref": 0.001}, {"stawka": 0.001, "podatek_zl": 10}, "19% × 0,1% to mniej niż najniższa stawka 0,1%"),
    ("konta_po_latach", {"kwota": 10_000, "zwrot": 0.1, "lata": 1}, {"ike": 11_000, "ikze": 11_100, "zwykle": 10_810, "zwykle_podatek_co_rok": 10_810}, "IKZE: 11 000 × 90% + 1 200 zwrotu PIT"),
    ("konta_po_latach", {"kwota": 40_000, "zwrot": 0, "lata": 5, "stawka_pit": 0.32}, {"ike": 40_000, "ikze": 48_800, "ponad_limit_ike": 9_901, "ponad_limit_ikze": 27_960.40}, "36 000 + 12 800"),
    ("obligacja", {"kod": "OTS", "kwota": 10_000, "miesiecy": 3}, {"na_reke": 10_039.69, "podatek": 9.31, "oplaty": 0}, "100 × 0,49 zł odsetek z listu emisyjnego minus 19%"),
    ("obligacja", {"kod": "TOS", "kwota": 100, "miesiecy": 2}, {"na_reke": 100, "oplaty": 0.73}, "opłata nie większa niż odsetki 0,73 zł"),
    ("obligacja", {"kod": "TOS", "kwota": 1000, "miesiecy": 36, "konto": "ike"}, {"na_reke": 1137.90, "podatek": 0}, "10 × 113,79 zł; 100 × 1,044³ = 113,789 zł"),
    ("obligacja", {"kod": "ROR", "kwota": 10_000, "miesiecy": 12}, {"na_reke": 10_302.94, "podatek": 71.06}, "100 × (0,33 + 11 × 0,31) = 374 zł minus 19%; od 2. miesiąca 3,75%"),
    ("obligacja", {"kod": "ROR", "kwota": 10_000, "miesiecy": 3, "konto": "ike"}, {"na_reke": 10_045, "oplaty": 50}, "100 × (0,33 + 2 × 0,31) minus 50 zł opłaty"),
    ("obligacja", {"kod": "ROR", "kwota": 10_000, "miesiecy": 12, "konto": "ike", "stopa_ref": 0.0525}, {"na_reke": 10_517}, "100 × (0,33 + 11 × 0,44)"),
    ("obligacja", {"kod": "DOR", "kwota": 10_000, "miesiecy": 24, "konto": "ike"}, {"na_reke": 10_794}, "100 × (0,35 + 23 × 0,33); 3,75% + 0,15 pp"),
    ("obligacja", {"kod": "EDO", "kwota": 100, "miesiecy": 120, "konto": "ike"}, {"na_reke": 156.56}, "100 × 1,0535 × 1,045⁹ zaokrąglone raz; co rok wyszłoby 156,55"),
    ("obligacja", {"kod": "COI", "kwota": 1000, "miesiecy": 24, "konto": "ike", "inflacja": 0.03}, {"na_reke": 1072.50, "oplaty": 20}, "47,50 + 45,00 minus 20 zł opłaty"),
    ("obligacja", {"kod": "EDO", "kwota": 100, "miesiecy": 12, "konto": "ike"}, {"na_reke": 102.35, "oplaty": 3}, "105,35 minus 3 zł opłaty"),
    ("umowa_o_prace", {"brutto_mies": 10_000}, {"spoleczne": 16_452, "zdrowotna": 9_319.32, "pit": 8_465.76, "na_reke": 85_762.92}, "13,71%; 9% × 103 548; 12% × 100 548 - 3 600"),
    ("umowa_zlecenie", {"brutto_mies": 5000, "chorobowa": False}, {"spoleczne": 6_756, "zdrowotna": 4_791.96, "pit": 1_511.424}, "12% × 80% × 53 244 - 3 600"),
    ("dzialalnosc", {"forma": "skala", "przychod": 30_000, "koszty": 20_000}, {"zdrowotna": 5333.04}, "9% × (4 806 + 11 × 4 950)"),
    ("ulga_na_powrot", {"kwota_mies": 20_000, "forma": "ryczalt"}, {"zysk_rocznie": 9_285.95, "zysk_razem": 37_143.79}, "(85 528 − 22 855,98 × 85 528 / 240 000) × 12%"),
    ("ulga_na_powrot", {"kwota_mies": 20_000, "forma": "liniowy"}, {"zysk_rocznie": 16_250.32}, "85 528 × 19%"),
    ("ulga_na_powrot", {"kwota_mies": 30_000}, {"pit_z_ulga": 49_355.65}, "274 472 − (42 711,47 − 85 528 × 13,71%) − 3 000 = 240 486,41; 10 800 + 32% × 120 486,41"),
    ("ulga_na_powrot", {"kwota_mies": 7000}, {"pit_z_ulga": 0}, "84 000 zł mieści się w limicie"),
    ("pit38", {"rok": 2026, "transakcje": [t("kupno", "2025-01-10", 10, 100), t("kupno", "2025-06-10", 10, 150), t("sprzedaz", "2026-03-01", 15, 200)]},
     {"przychod": 3000, "koszty": 1750, "dochod": 1250, "podatek_zl": 238}, "10 × 100 + 5 × 150; 19% × 1 250 = 237,50"),
    ("pit38", {"rok": 2026, "transakcje": [t("kupno", "2026-01-10", 10, 100, kurs=4.0, prowizja=1), t("sprzedaz", "2026-09-01", 10, 120, kurs=3.8, prowizja=1)]},
     {"przychod": 4560, "koszty": 4007.80, "dochod": 552.20, "podstawa_zl": 552, "podatek_zl": 105}, "1 001 × 4,00 + 1 × 3,80"),
    ("pit38", {"rok": 2026, "transakcje": [t("kupno", "2026-01-10", 100, 100), t("sprzedaz", "2026-09-01", 100, 200)], "straty": [{"rok": 2024, "kwota": 8000}]},
     {"odliczone_straty": 4000, "podstawa_zl": 6000, "podatek_zl": 1140}, "50% z 8 000"),
    ("dywidenda", {"brutto": 100, "kurs": 4, "pobrano": 0.15, "limit_odliczenia": 0.15}, {"doplata": 16, "na_reke": 324}, "76 - 60"),
    ("dywidenda", {"brutto": 100, "kurs": 4, "pobrano": 0.30, "limit_odliczenia": 0.15}, {"doplata": 16, "na_reke": 264}, "76 - 60, pobrane 120"),
    ("dywidenda", {"brutto": 100, "kurs": 4, "pobrano": 0.30, "kraj": "USA"}, {"doplata": 16, "doplata_zl": 16, "na_reke": 264}, "limit 15% z umowy z USA"),
    ("dywidenda", {"brutto": 100, "kurs": 4, "pobrano": 0.30, "limit_odliczenia": 0.19}, {"doplata": 0, "na_reke": 280}, "odliczenie do 19%, gdy tak wybierze użytkownik"),
    ("dywidenda", {"brutto": 50, "kurs": 1, "pobrano": 0}, {"doplata": 9.50, "doplata_zl": 10, "na_reke": 40.50}, "19% × 50; 50 groszy w górę"),
    ("xirr", przeplywy(("2025-01-01", -1000), ("2026-01-01", 1100)), {"stopa": 0.1}, "365 dni, 1 100 / 1 000"),
    ("xirr", przeplywy(("2024-01-01", -1000), ("2025-12-31", 1210)), {"stopa": 0.1}, "730 dni, 1,21 = 1,1²"),
    ("xirr", przeplywy(("2025-01-01", -1000), ("2026-01-01", 500)), {"stopa": -0.5}, "połowa po roku"),
    ("xirr", przeplywy(("2023-01-01", -1000), ("2024-01-01", -1000), ("2024-12-31", 2310)), {"stopa": 0.1}, "1 210 + 1 100 (365 i 730 dni)"),
    ("xirr", przeplywy(("2025-01-01", -1000), ("2025-07-01", 0), ("2026-01-01", 1000)), {"stopa": 0}, "bez zysku"),
    ("xirr", przeplywy(("2025-01-01", -100), ("2026-01-01", 10_000)), {"stopa": 99}, "100 razy więcej po roku"),
    ("xirr", przeplywy(("2025-01-01", 1000), ("2026-01-01", -1080)), {"stopa": 0.08}, "pożyczka: dostajesz 1 000, oddajesz 1 080"),
    ("xirr", przeplywy(("2026-01-01", 1100), ("2025-01-01", -1000)), {"stopa": 0.1}, "kolejność wierszy bez znaczenia"),
    ("nadplata_kredytu", {"kapital": 120_000, "oprocentowanie": 0, "miesiecy": 120, "nadplata_mies": 1000}, {"rata": 1000, "miesiecy": 60, "miesiecy_krocej": 60, "odsetki": 0}, "2 000 zł miesięcznie"),
    ("kolejnosc_wyplat", {"zwykle": 24_000, "zwykle_wplacone": 12_000, "wyplata_mies": 1000, "zwrot": 0, "inflacja": 0, "wiek": 65, "do_wieku": 67}, {"b_podatki": 2280, "b_starcza_na_lat": 1.81, "b_zostaje": 0},
     "cały zysk 12 000 × 19% = 2 280; na rękę 21 720 z 24 000, czyli 1,81 roku"),
    ("kolejnosc_wyplat", {"ikze": 40_000, "wyplata_mies": 1500, "zwrot": 0, "inflacja": 0, "wiek": 65, "do_wieku": 66}, {"a_podatki": 2000, "a_zostaje": 18_000}, "18 000 / 0,9 = 20 000; zostaje 20 000 × 0,9"),
    ("kolejnosc_wyplat", {"ikze": 200_000, "wyplata_mies": 5000, "zwrot": 0, "inflacja": 0, "wiek": 62, "do_wieku": 64}, {"a_podatki": 40_000, "b_podatki": 40_000, "a_zostaje": 40_000},
     "zwrot całego IKZE przed 65: 14 400 + 32% × 80 000 = 40 000; 160 000 - 2 × 60 000"),
    ("kolejnosc_wyplat", {"oki": 300_000, "zwykle": 50_000, "wyplata_mies": 5000, "zwrot": 0, "inflacja": 0, "do_wieku": 61}, {"b_podatki": 1615, "c_podatki": 1190, "a_zostaje": 288_737.142857},
     "b: OKI 290 000, 0,85% × 190 000; c: całe 60 000 z OKI, 0,85% × 140 000; a: OKI 248 571,43, podatek 1 262,86"),
    ("majatek_percentyl", {"aktywa": 0}, {"percentyl": 0.1, "tylko_granica": True}, "poniżej pierwszego progu badania"),
    ("minuty_pracy", {"cena": 6, "placa_mies": 8400}, {"minuty": 7.2}, "8 400 / 168 = 50 zł za godzinę; 6 / 50 × 60"),
    ("stres_raty", {"kapital": 120_000, "oprocentowanie": 0, "miesiecy": 120, "zmiana": 0, "dochod_mies": 4000, "stala_mies": 60, "nadplata_mies": 500}, {"rata_dzis": 1000, "saldo_przy_zmianie": 42_000, "rata_po_zmianie": 700},
     "120 000 - 60 × 1 000 - 36 × 500 = 42 000; / 60"),
    ("krach_w_zlotych", {"rok_startu": 2008, "lata": 1, "kwota": 10_000}, {"wartosc_bez_zmian_kursu": 6345, "wartosc": 7717.708830}, "0,6345 × 2,9618 / 2,4350"),
    ("podwyzka", {"rok_od": 2025, "miesiac_od": 11, "wtedy": 5000, "dzis": 5155}, {"potrzeba": 5155, "roznica": 0, "kwotowo": 0.031}, "ceny w listopadzie 2026: +3,1% rok do roku"),
    ("podwyzka", {"rok_od": 2026, "miesiac_od": 9, "wtedy": 10_000, "dzis": 10_000}, {"potrzeba": 9940.08}, "październik -0,4%, listopad -0,2%: 10 000 × 0,996 × 0,998"),
    ("podwyzka", {"rok_od": 2025, "miesiac_od": 10, "wtedy": 1000, "dzis": 2000}, {"potrzeba": 1032.93, "kwotowo": 1}, "październik +3,5% rok do roku, potem -0,2%: 1 000 × 1,035 × 0,998"),
    ("godzina_zycia", {"netto": 6000, "godziny_tyg": 36, "dojazd_min": 48, "koszty_mies": 800, "koszt_zakupu": 1560}, {"godziny_mies": 173.333333, "prawdziwa_stawka": 30, "zakup_godzin": 52, "zakup_dni": 6.5, "zakup_miesiecy": 0.3},
     "40 godzin tygodniowo × 52 / 12; 5 200 zł za 173,33 godziny; 1 560 / 5 200"),
    ("godzina_zycia", {"netto": 8400, "godziny_tyg": 40}, {"zwykla_stawka": 50, "dojazdy_mies": 0, "zakup_godzin": 0}, "8 400 / 168"),
    ("splata_dlugow", {"dlugi": [{"saldo": 1000, "oprocentowanie": 0, "rata": 100}, {"saldo": 2000, "oprocentowanie": 0, "rata": 100}], "doplata_mies": 100},
     {"budzet": 300, "raty_miesiecy": 20, "lawina_miesiecy": 10, "kula_miesiecy": 10, "lawina_odsetki": 0, "lawina_taniej": 0}, "3 000 zł po 300 zł"),
    ("splata_dlugow", {"dlugi": [{"saldo": 1000, "oprocentowanie": 0.12, "rata": 510}]}, {"raty_miesiecy": 2, "raty_odsetki": 15}, "10,00 + 1% z 500,00; druga rata 505,00"),
    ("splata_dlugow", {"dlugi": [{"saldo": 1000, "oprocentowanie": 0.12, "rata": 10}]}, {"raty_miesiecy": None, "lawina_odsetki": None, "lawina_taniej": None}, "rata równa odsetkom: dług nie maleje"),
    ("koszty_tfi", {"kategoria": "akcje", "kwota": 10_000, "lata": 1, "zwrot": 0}, {"mediana": 0.0281, "koszt_razem": 281, "na_koniec": 9719}, "2,81% z 10 000"),
    ("koszty_tfi", {"kategoria": "dluzne", "kwota": 10_000, "lata": 2, "zwrot": 0, "oplata": 0.01}, {"na_koniec": 9801, "na_koniec_mediana": 9688.4649, "roznica_do_mediany": 112.5351}, "0,99² i 0,9843²"),
    ("jdg_vs_spolka", {"przychod": 200_000, "koszty": 100_000, "wspolnicy": "kilku", "ksiegowosc_mies": 0, "na_zycie_mies": 0},
     {"cit_podatki": 9000, "cit_majatek": 91_000, "cit_po_wyplacie": 73_710, "estonski_podatki": 0, "estonski_majatek": 100_000, "estonski_po_wyplacie": 81_818.181818, "skladki_wspolnika": 0},
     "9% × 100 000; 91 000 × 81%; estoński: 100 000 / 1,1 × 90%"),
    ("jdg_vs_spolka", {"przychod": 10_000_000, "koszty": 9_880_000, "wspolnicy": "kilku", "ksiegowosc_mies": 0, "na_zycie_mies": 1_000_000},
     {"cit_po_wyplacie": 78_732, "estonski_dywidenda": 100_000, "estonski_po_wyplacie": 95_000, "ryczalt_majatek": None}, "120 000 × 81% × 81%; 120 000 / 1,2 = 100 000, PIT 19% - 70% × 20% = 5%"),
    ("jdg_vs_spolka", {"przychod": 200_000, "koszty": 100_000, "wspolnicy": "kilku", "ksiegowosc_mies": 0, "na_zycie_mies": 3000},
     {"estonski_dywidenda": 40_000, "estonski_podatki": 8000, "estonski_zostaje": 56_000, "estonski_brak": 0}, "36 000 / 0,9 = 40 000; 4 000 CIT i 4 000 PIT; 100 000 - 44 000"),
    ("coast_fire", {"wiek": 40, "wydatki_mies": 1000, "zwrot_realny": 0}, {"coast_dzis": 360_000}, "60 × 1 000 + 12 000 / 4%"),
    ("coast_fire", {"wiek": 40, "wydatki_mies": 900, "zwrot_realny": 0, "konto": "ikze"}, {"coast_dzis": 360_000}, "10% podatku od wypłaty"),
    ("coast_fire", {"wiek": 40, "wydatki_mies": 1000, "zwrot_realny": 0, "kapital_teraz": 300_000, "wplata_mies": 1000}, {"coast_za_miesiecy": 60}, "brakuje 60 000"),
]
BLEDY = [
    ("oki_podatek", {"inwestycje": 1000, "rok": 2026}), ("oki_podatek", {"inwestycje": -1}), ("konta_po_latach", {"kwota": 1000, "zwrot": 0.05, "lata": 0}),
    ("obligacja", {"kod": "ABC", "kwota": 1000, "miesiecy": 12}), ("obligacja", {"kod": "EDO", "kwota": 50, "miesiecy": 12}),
    ("dywidenda", {"brutto": 100, "kurs": 4, "pobrano": 0.30}), ("dywidenda", {"brutto": 100, "pobrano": 0.25, "kraj": "DE"}),
    ("ppk", {"pensja": 10_000, "lata": 10, "wplata_pracownika": 0.005}), ("dzialalnosc", {"forma": "karta", "przychod": 100_000}),
    ("pit38", {"rok": 2026, "transakcje": [t("sprzedaz", "2026-03-01", 1, 200)]}),
    ("pit38", {"rok": 2026, "transakcje": [t("kupno", "2026-02-30", 1, 200)]}), ("xirr", przeplywy(("2025-01-01", -1000), ("2026-01-01", -5))),
    ("xirr", przeplywy(("2025-01-01", -1000), ("2025-01-01", 1100))), ("krach_w_zlotych", {"rok_startu": 2020, "lata": 10, "kwota": 1}),
    ("coast_fire", {"wiek": 60, "wydatki_mies": 1000}),
    ("block_bootstrap_pln", {"udzialy": {"akcje": 0}, "lata": 10, "start": 1000}), ("block_bootstrap_pln", {"udzialy": {"akcje": 1}, "lata": 10}), ("korelacje_pln", {"okno": 0}), ("kolejnosc_wyplat", {"wyplata_mies": 1000, "wiek": 59, "ike": 1000}), ("kolejnosc_wyplat", {"wyplata_mies": 1000, "ike": -1}),
    ("prog_odwrocenia", {"typ": "inny"}), ("stres_raty", {"kapital": 1000, "oprocentowanie": 0.05, "miesiecy": 12, "zmiana": 0.01, "dochod_mies": 5000, "stala_mies": 12}),
    ("majatek_percentyl", {"aktywa": -5}), ("minuty_pracy", {"cena": 5, "placa_mies": 0}),
    ("podwyzka", {"rok_od": 1994, "miesiac_od": 12, "wtedy": 1, "dzis": 1}), ("podwyzka", {"rok_od": 2026, "miesiac_od": 11, "wtedy": 1, "dzis": 1}), ("podwyzka", {"rok_od": 2020, "miesiac_od": 13, "wtedy": 1, "dzis": 1}),
    ("podwyzka", {"rok_od": 2020, "wtedy": 0, "dzis": 1}), ("godzina_zycia", {"netto": 5000, "godziny_tyg": 40, "koszty_mies": 5000}), ("godzina_zycia", {"netto": 5000, "godziny_tyg": 0}),
    ("splata_dlugow", {"dlugi": []}), ("splata_dlugow", {"dlugi": [{"saldo": 0, "oprocentowanie": 0.1, "rata": 100}]}), ("splata_dlugow", {"dlugi": [{"saldo": 100, "oprocentowanie": 0.1, "rata": 10}], "doplata_mies": -1}),
    ("koszty_tfi", {"kategoria": "nieruchomosci", "kwota": 1000, "lata": 5}), ("koszty_tfi", {"kategoria": "akcje", "kwota": 1000, "lata": 5, "oplata": 1}),
    ("jdg_vs_spolka", {"przychod": -1}), ("jdg_vs_spolka", {"przychod": 1000, "wspolnicy": "zero"}),
    ("timing_vs_dca", {"rok_startu": 1995, "lata": 5, "wplata_roczna": 1}), ("timing_vs_dca", {"rok_startu": 2020, "lata": 7, "wplata_roczna": 1}), ("timing_vs_dca", {"rok_startu": 2010, "lata": 5, "wplata_roczna": 1, "spadek": 0}),
]


def siatka() -> list:
    """Przypadki liczone przez serwer: wartości brzegowe (progi, limity, wykupy przed terminem) i losowe ze stałym ziarnem."""
    los, w = random.Random(2027), []
    for a, b, c in ((0, 0, 0), (25_000, 75_000, 0), (25_000.01, 75_000.01, 0), (0, 100_000, 0), (60_000, 200_000, 15_000), (0, 0, 1_000_000)):
        for rok in (2027, 2028):
            w.append(("oki_podatek", {"oszczednosci": a, "inwestycje": b, "bez_zwolnienia": c, "rok": rok}))
    w += [("oki_podatek", {"bez_zwolnienia": 123_456.78, "rok": 2030, "stopa_ref": s}) for s in (0, 0.0525, 0.0575, 0.1)]
    w += [("oki_po_latach", {"kapital": k, "zwrot": r, "lata": n, "grupa": g}) for k, r, n, g in (
        (100_000, 0.07, 10, "inwestycje"), (300_000, 0.05, 20, "inwestycje"), (50_000, 0.03, 5, "oszczednosci"), (80_000, 0.08, 30, "bez_zwolnienia"),
        (150_000, -0.2, 1, "inwestycje"), (150_000, 0, 3, "inwestycje"), (10_000, 0.05, 2, "inwestycje"))]
    w += [("konta_po_latach", {"kwota": k, "zwrot": r, "lata": n, "stawka_pit": pit}) for k, r, n, pit in (
        (12_039.60, 0.05, 20, 0.12), (12_039.60, 0.05, 20, 0.32), (30_099, 0.07, 30, 0.12), (5_000, -0.1, 2, 0.12), (18_059.40, 0.06, 15, 0.19), (1_000, 0.04, 40, 0.32), (30_099.01, 0.05, 3, 0.12))]
    for kod, o in ((o["kod"], o) for o in obligacje.OBLIGACJE):
        m = o["miesiecy"]
        for miesiecy, konto, infl in ((m, "zwykle", 0.025), (m, "oki", 0.05), (max(m // 2, 1), "zwykle", 0.03), (max(m - 1, 1), "ike", 0.025), (m + 7, "oki", 0.0), (2 * m, "zwykle", -0.01)):
            w.append(("obligacja", {"kod": kod, "kwota": los.choice((1_000, 10_050, 99_999.99, 250_000)), "miesiecy": miesiecy, "inflacja": infl, "konto": konto}))
    w += [("ppk", d) for d in (
        {"pensja": 8000, "lata": 30}, {"pensja": 4950, "lata": 10, "wplata_pracownika": 0.005}, {"pensja": 5940, "lata": 3, "wplata_pracownika": 0.019},
        {"pensja": 15_000, "lata": 20, "stawka_pit": 0.32, "wplata_pracownika": 0.04, "wplata_firmy": 0.04}, {"pensja": 9000, "lata": 1},
        {"pensja": 9000, "lata": 5, "zwrot": -0.05}, {"pensja": 9000, "lata": 25, "zwrot": 0, "oplata": 0}, {"pensja": 2400, "lata": 4}, {"pensja": 2500, "lata": 4},
        {"pensja": 12_345.67, "lata": 17, "zwrot": 0.065, "oplata": 0.003})]
    for b in (4950, 8000, 12_000, 25_082.50, 25_083, 40_000):
        w.append(("umowa_o_prace", {"brutto_mies": b}))
        w.append(("umowa_zlecenie", {"brutto_mies": b, "chorobowa": b != 8000}))
    for forma in ("skala", "liniowy", "ryczalt"):
        for przychod, koszty, zus in ((60_000, 0, "start"), (90_000, 12_000, "maly"), (180_000, 24_000, "duzy"), (323_999, 0, "duzy"), (600_000, 60_000, "duzy"), (30_000, 20_000, "duzy")):
            d = {"forma": forma, "przychod": przychod, "koszty": koszty, "zus": zus}
            w.append(("dzialalnosc", {**d, "stawka_ryczaltu": los.choice(oki.STAWKI_RYCZALTU)} if forma == "ryczalt" else d))
    for forma in ("uop", "skala", "liniowy", "ryczalt"):
        w += [("ulga_na_powrot", {"kwota_mies": k, "forma": forma}) for k in (5000, 7127.34, 12_000, 30_000)]
    w.append(("ulga_na_powrot", {"kwota_mies": 15_000, "forma": "skala", "koszty_mies": 2000, "zus": "maly"}))
    for i in range(12):
        tr, stan = [], {}
        for j in range(14):
            ins, rach = los.choice(("AAA", "BBB")), los.choice(("", "2"))
            mam = stan.get((ins, rach), 0)
            data = f"{2024 + j // 5}-{1 + (j % 5) * 2:02d}-{los.randint(1, 28):02d}"
            typ = "sprzedaz" if mam > 1 and los.random() < 0.5 else "kupno"
            n = los.randint(1, mam) if typ == "sprzedaz" else los.randint(1, 60)
            stan[ins, rach] = mam + (n if typ == "kupno" else -n)
            tr.append(t(typ, data, n, round(los.uniform(20, 400), 2), ins, kurs=round(los.uniform(3.5, 4.8), 4), prowizja=los.choice((0, 1, 4.9)), rachunek=rach))
        straty = [{"rok": 2020, "kwota": 5000}, {"rok": 2023, "kwota": 3000.5, "odliczono_dotad": 1000}, {"rok": 2024, "kwota": 900, "jednorazowo": True}][: i % 4]
        w.append(("pit38", {"rok": 2025 + i % 2, "transakcje": tr, "straty": straty}))
    w += [("dywidenda", {"brutto": b, "kurs": k, "pobrano": s, "limit_odliczenia": l}) for b, k, s, l in (
        (250, 4.25, 0, 0.15), (1234.56, 3.9123, 0.15, 0.15), (80, 4.3, 0.26375, 0.15), (80, 4.3, 0.26375, 0.19), (500, 1, 0.1, 0.35))]
    for tryb in ("okres", "rata", "rata_plus_roznica"):
        w += [("nadplata_kredytu", {"tryb": tryb, **d}) for d in (
            {"kapital": 400_000, "oprocentowanie": 0.0725, "miesiecy": 300, "nadplata_mies": 500}, {"kapital": 250_000, "oprocentowanie": 0.061, "miesiecy": 240, "nadplata_jednorazowa": 50_000},
            {"kapital": 100_000, "oprocentowanie": 0.05, "miesiecy": 60}, {"kapital": 300_000, "oprocentowanie": 0.08, "miesiecy": 360, "nadplata_mies": 200, "nadplata_jednorazowa": 20_000, "miesiac_jednorazowej": 30},
            {"kapital": 50_000, "oprocentowanie": 0.09, "miesiecy": 48, "nadplata_mies": 60_000}, {"kapital": 360_000, "oprocentowanie": 0.0, "miesiecy": 360, "nadplata_mies": 100},
            {"kapital": 1, "oprocentowanie": 0.07, "miesiecy": 1})]
    w += [("krach_w_zlotych", {"rok_startu": r, "lata": n, "kwota": k, "wplata_roczna": x}) for r, n, k, x in (
        (2000, 26, 10_000, 0), (2000, 10, 0, 6000), (2008, 15, 50_000, 12_000), (2020, 6, 1000, 100), (2022, 1, 7_777, 0), (2022, 4, 10_000, 0), (2025, 1, 10_000, 0), (2001, 25, 0, 1))]
    for konto in coast.KONTA:
        w += [("coast_fire", {"konto": konto, **d}) for d in (
            {"wiek": 30, "wydatki_mies": 6000, "emerytura_zus_mies": 3000, "kapital_teraz": 100_000, "wplata_mies": 2000, "dochod_barista_mies": 4000},
            {"wiek": 25, "wydatki_mies": 5000, "wiek_docelowy": 50, "zwrot_realny": 0.055, "stopa_wyplaty": 0.035, "wplata_mies": 1500},
            {"wiek": 50, "wydatki_mies": 4000, "wiek_docelowy": 67, "emerytura_zus_mies": 4500, "kapital_teraz": 1000},
            {"wiek": 45, "wydatki_mies": 7000, "wplata_mies": 100, "inflacja": 0.05, "dochod_barista_mies": 9000})]
    mix = lambda a, o, z, g: {"akcje": a, "obligacje": o, "zloto": z, "gotowka": g}      # noqa: E731
    w += [("block_bootstrap_pln", {"sciezek": 500, **d}) for d in (
        {"udzialy": mix(60, 30, 10, 0), "lata": 20, "start": 100_000, "wplata_mies": 1000, "blok": 12, "sciezek": 5000},
        {"udzialy": mix(60, 30, 10, 0), "lata": 20, "start": 100_000, "wplata_mies": 1000, "blok": 24, "koszt": 0.005},
        {"udzialy": {"akcje": 1}, "lata": 30, "start": 0, "wplata_mies": 500, "blok": 24, "seed": 1}, {"udzialy": {"obligacje": 1}, "lata": 10, "start": 50_000, "seed": 7},
        {"udzialy": {"zloto": 1}, "lata": 15, "start": 10_000, "blok": 24, "seed": 4294967295}, {"udzialy": {"gotowka": 1}, "lata": 5, "start": 30_000, "seed": 0},
        {"udzialy": mix(0.4, 0.4, 0.1, 0.1), "lata": 30, "start": 1_000_000, "wplata_mies": -4000, "blok": 12}, {"udzialy": mix(1, 1, 0, 0), "lata": 30, "start": 1_000_000, "wplata_mies": -3000, "blok": 24, "koszt": 0.01},
        {"udzialy": {"akcje": 80, "gotowka": 20}, "lata": 7, "start": 200_000, "wplata_mies": -9000, "blok": 1}, {"udzialy": mix(25, 25, 25, 25), "lata": 1, "start": 1, "blok": 7, "sciezek": 101})]
    w += [("kolejnosc_wyplat", {"wyplata_mies": m, "zus_mies": e, **d}) for m, e, d in (
        (6500, 3000, {"zwykle": 200_000, "zwykle_wplacone": 120_000, "oki": 300_000, "ikze": 100_000, "ike": 300_000}),
        (6500, 3000, {"zwykle": 1_500_000, "zwykle_wplacone": 500_000, "oki": 100_000, "ike": 200_000}), (4000, 0, {"ikze": 900_000, "wiek_zus": 90}),
        (5000, 2500, {"oki": 1_200_000, "zwolnienie_oki": 0}), (5000, 2500, {"oki": 1_200_000, "zwolnienie_oki": 25_000, "ike": 1}), (3000, 5000, {"zwykle": 100_000, "oki": 400_000}),
        (8000, 3500, {"zwykle": 600_000, "zwykle_wplacone": 700_000, "ikze": 250_000, "ike": 800_000, "wiek": 65, "zwrot": 0}),
        (8000, 3500, {"zwykle": 600_000, "zwykle_wplacone": 0, "oki": 500_000, "ikze": 250_000, "ike": 800_000, "wiek": 67, "zwrot": -0.02}),
        (10_000, 4000, {"zwykle": 900_000, "zwykle_wplacone": 400_000, "oki": 700_000, "ikze": 300_000, "ike": 900_000, "zwrot": 0.07, "inflacja": 0.03, "stopa_ref": 0.055}),
        (7000, 3000, {"zwykle": 300_000, "oki": 350_000, "ikze": 150_000, "ike": 350_000, "wiek": 62, "do_wieku": 95, "wiek_zus": 67}), (2000, 0, {"ike": 10_000}))]
    for _ in range(14):
        z = los.randrange(0, 900_000, 1000)
        w.append(("kolejnosc_wyplat", {"zwykle": z, "zwykle_wplacone": round(z * los.uniform(0.2, 1.1), 2), "oki": los.randrange(0, 900_000, 1000), "ikze": los.randrange(0, 400_000, 1000),
                                       "ike": los.randrange(0, 900_000, 1000), "wyplata_mies": los.randrange(3000, 12_000, 100), "zus_mies": los.randrange(0, 5000, 100),
                                       "wiek": los.randrange(60, 71), "zwrot": los.choice((0.02, 0.04, 0.055, 0.08)), "inflacja": los.choice((0, 0.02, 0.035))}))
    w += [("prog_odwrocenia", {"typ": "nadplata_vs_etf", "kapital": k, "oprocentowanie": o, "miesiecy": n, "nadplata_mies": e}) for k, o, n, e in (
        (400_000, 0.065, 300, 1000), (400_000, 0.05, 240, 500), (150_000, 0.08, 96, 2000), (650_000, 0.072, 360, 300), (300_000, 0, 120, 1000), (80_000, 0.12, 60, 700))]
    w += [("prog_odwrocenia", {"typ": "lokata_vs_obligacje", "obligacja": o}) for o in (
        {"kod": "COI", "kwota": 10_000, "miesiecy": 48}, {"kod": "EDO", "kwota": 50_000, "miesiecy": 120, "inflacja": 0.04}, {"kod": "TOS", "kwota": 10_000, "miesiecy": 36, "konto": "ike"},
        {"kod": "ROR", "kwota": 25_000, "miesiecy": 12}, {"kod": "OTS", "kwota": 5000, "miesiecy": 3}, {"kod": "EDO", "kwota": 10_000, "miesiecy": 30}, {"kod": "TOS", "kwota": 100, "miesiecy": 1})]
    w += [("prog_odwrocenia", {"typ": "oki_vs_zwykle", "zwrot": z, "lata": n, "grupa": g}) for z, n, g in (
        (0.07, 10, "inwestycje"), (0.03, 20, "inwestycje"), (0.02, 10, "oszczednosci"), (0.05, 40, "inwestycje"), (0.04, 30, "bez_zwolnienia"), (0.07, 5, "bez_zwolnienia"), (0, 10, "inwestycje"))]
    w += [("stres_raty", {"kapital": k, "oprocentowanie": o, "miesiecy": n, "zmiana": z, "dochod_mies": m, **d}) for k, o, n, m, d in (
        (400_000, 0.065, 300, 12_000, {}), (500_000, 0.062, 360, 14_000, {"stala_mies": 60}), (500_000, 0.062, 360, 14_000, {"stala_mies": 60, "nadplata_mies": 1000}))
        for z in (0.02, 0.04, -0.015)]
    w += [("stres_raty", {"kapital": 250_000, "oprocentowanie": 0.01, "miesiecy": 120, "zmiana": -0.015, "dochod_mies": 9000}),
          ("stres_raty", {"kapital": 300_000, "oprocentowanie": 0, "miesiecy": 200, "zmiana": 0.05, "dochod_mies": 8000, "stala_mies": 24, "nadplata_mies": 500, "nadplata_miesiecy": 12})]
    w += [("majatek_percentyl", {"aktywa": a, "dlugi": b}) for a, b in ((0, 0), (0, 50_000), (12_000, 0), (300_000, 0), (900_000, 350_000), (431_000, 0), (1_200_000, 0), (3_000_000, 100_000))]
    w += [("minuty_pracy", {"cena": c, "placa_mies": m, **d}) for c, m, d in ((6.05, 9500, {}), (4.1, 2380, {"godziny_mies": 160}), (110, 4806, {}))]
    w += [("korelacje_pln", {"okno": o}) for o in (1, 12, 36)]
    w += [("podwyzka", {"rok_od": r, "miesiac_od": m, "wtedy": k, "dzis": n}) for r, m, k, n in (
        (1995, 1, 500, 7000), (1996, 12, 800.5, 6200), (1998, 7, 1200, 9000), (2000, 1, 1500, 5500), (2003, 5, 1700, 4000), (2007, 11, 2100, 7146.91), (2010, 2, 2500, 6000), (2013, 11, 3000, 4500),
        (2015, 1, 3200, 12_000), (2017, 6, 3500, 5300), (2019, 12, 4000, 6500), (2020, 1, 4100, 6000), (2021, 1, 5000, 8000), (2022, 3, 5200, 7000), (2023, 11, 6000, 6400), (2024, 10, 6500, 0), (2025, 12, 7000, 7000), (2026, 10, 7000, 7100))]
    w += [("godzina_zycia", {"netto": n, "godziny_tyg": g, "dojazd_min": m, "koszty_mies": k, "koszt_zakupu": c}) for n, g, m, k, c in (
        (8000, 40, 60, 500, 4500), (4500, 40, 120, 350, 80_000), (15_000, 55, 0, 0, 10_000), (3000, 20, 45, 99.99, 249.5), (25_000, 37.5, 90, 2500, 1_200_000), (6200, 48, 30, 6199, 1), (7146.91, 40, 75, 412.3, 0))]
    dl = lambda *x: [{"saldo": s, "oprocentowanie": o, "rata": r} for s, o, r in x]      # noqa: E731
    w += [("splata_dlugow", {"dlugi": d, "doplata_mies": e}) for d, e in (
        (dl((3000, 0, 300), (20_000, 0.12, 600), (6000, 0.1444, 250)), 500), (dl((350_000, 0.0685, 2600), (12_000, 0.145, 400), (4200, 0, 350)), 1000), (dl((5000, 0.145, 40)), 0), (dl((5000, 0.145, 40)), 300),
        (dl((10_000, 0.1, 300), (10_000, 0.1, 300)), 200), (dl((1000, 0.05, 100), (9000, 0.14, 250), (2500, 0.09, 80), (30_000, 0.079, 700), (700, 0, 70)), 450.55), (dl((99_999.99, 0.0999, 1500.01), (0.01, 0.1, 5)), 0.01),
        (dl((8000, 0.145, 97), (15_000, 0.03, 200)), 0), (dl((50, 0.1, 1000), (60, 0.2, 1000)), 0), (dl((1_000_000, 0.07, 7000), (45_000, 0.11, 900)), 2500), (dl((2000, 0.145, 0), (3000, 0.1, 0)), 400), (dl((10_000_000, 0.09, 1)), 0))]
    for _ in range(18):
        x = []
        for _ in range(los.randint(2, 7)):
            s, o = los.randrange(200, 90_000), los.choice((0, 0.045, 0.0725, 0.0999, 0.12, 0.145))
            x.append((s, o, round(s * (o / 12 + los.uniform(0.008, 0.1)), 2)))
        w.append(("splata_dlugow", {"dlugi": dl(*x), "doplata_mies": los.choice((0, 150, 500, 1234.56))}))
    for kat in tfi.MEDIANY:
        w += [("koszty_tfi", {"kategoria": kat, **d}) for d in ({"kwota": 100_000, "lata": 20}, {"kwota": 25_000, "lata": 10, "zwrot": 0.07, "oplata": 0.005}, {"kwota": 5000.5, "lata": 3, "zwrot": -0.08}, {"kwota": 1, "lata": 0})]
    w += [("jdg_vs_spolka", {"przychod": p, "koszty": k, "na_zycie_mies": n, **d}) for p, k, n, d in (
        (150_000, 10_000, 6000, {}), (150_000, 10_000, 20_000, {}), (250_000, 50_000, 8000, {"stawka_ryczaltu": 0.085}), (300_000, 60_000, 8000, {"wspolnicy": "kilku"}), (400_000, 380_000, 5000, {}),
        (400_000, 450_000, 5000, {}), (500_000, 100_000, 10_000, {"ksiegowosc_mies": 2000}), (600_000, 60_000, 0, {}), (750_000, 200_000, 15_000, {"zus": "maly"}), (1_000_000, 300_000, 15_000, {"zus": "start", "stawka_ryczaltu": 0.03}),
        (1_200_000, 100_000, 25_000, {}), (1_500_000, 200_000, 20_000, {"wspolnicy": "kilku"}), (2_000_000, 400_000, 30_000, {}), (2_500_000, 500_000, 120_000, {}), (5_000_000, 3_000_000, 40_000, {}),
        (8_754_000, 5_000_000, 30_000, {}), (8_754_000.01, 5_000_000, 30_000, {}), (12_000_000, 9_000_000, 50_000, {"wspolnicy": "kilku"}), (20_000_000, 19_990_000, 10_000, {}), (0, 0, 3000, {}))]
    for _ in range(14):
        p = los.randrange(100_000, 12_000_000, 1000)
        w.append(("jdg_vs_spolka", {"przychod": p, "koszty": round(p * los.uniform(0, 0.95), 2), "na_zycie_mies": los.randrange(0, 60_000, 500), "zus": los.choice(uop_jdg.ZUS), "wspolnicy": los.choice(("jeden", "kilku")),
                                    "stawka_ryczaltu": los.choice(oki.STAWKI_RYCZALTU), "ksiegowosc_mies": los.choice((0, 800, 1200, 2500))}))
    w += [("timing_vs_dca", {"rok_startu": r, "lata": n, "wplata_roczna": k, "spadek": s}) for r, n, k, s in (
        (1996, 30, 12_000, 0.2), (1996, 10, 12_000, 0.2), (2000, 10, 12_000, 0.2), (2000, 26, 6000, 0.3), (2001, 15, 1000, 0.1), (2003, 20, 24_000, 0.2), (2007, 3, 10_000, 0.4), (2008, 18, 12_000, 0.2),
        (2009, 10, 12_000, 0.1), (2012, 14, 5000, 0.05), (2015, 11, 12_000, 0.2), (2020, 6, 100_000, 0.1), (2022, 1, 7777.77, 0.1), (2025, 1, 12_000, 0.05), (1999, 27, 1, 0.5))]
    return w


def xirr_z_konstrukcji() -> list:
    """Wpłaty o losowych datach rosną według z góry ustalonej stopy, więc szukana stopa jest znana, zanim cokolwiek ją policzy."""
    los, w = random.Random(7), []
    for stopa in (-0.6, -0.15, -0.02, 0.0125, 0.045, 0.08, 0.13, 0.27, 0.9, 4.0):
        dni = sorted(los.sample(range(0, 2500), los.randint(2, 30)))
        koniec, baza = dni[-1] + los.randint(20, 900), date(2018, 1, 1)
        wplaty = [(d, -los.randint(100, 20_000)) for d in dni]
        razem = sum(-k * (1 + stopa) ** ((koniec - d) / 365) for d, k in wplaty)
        razem = round(razem, 6)
        w.append(("xirr", przeplywy(*(((baza + timedelta(d)).isoformat(), k) for d, k in wplaty), ((baza + timedelta(koniec)).isoformat(), razem)), {"stopa": stopa}))
    return w


def _krotko(v):
    return [round(x, 4) for x in v] if isinstance(v, list) else round(v, 8) if isinstance(v, float) else v


def wektory_regul(ile: int) -> list:
    """Przypadki pakietu polskie-reguly-finansowe, po równo z każdej funkcji. Wzorzec policzył osobny kod w liczbach dziesiętnych."""
    wszystkie = json.loads((PACZKI / "polskie-reguly-finansowe/golden_2027.json").read_text(encoding="utf-8"))["wektory"]
    grupy: dict = {}
    for w in wszystkie:
        grupy.setdefault(w["funkcja"], []).append(w)
    # funkcje dodane później mają wzorzec tylko w zbiorze 500 przypadków z ustaw
    stare = set(grupy)
    for w in json.loads((PACZKI / "polskie-reguly-finansowe/zloty_zbior_500.json").read_text(encoding="utf-8"))["przypadki"]:
        if w["funkcja"] not in stare:
            grupy.setdefault(w["funkcja"], []).append(w)
    # a najnowsze (1007) tylko w zbiorze skrajnych przypadków
    stare = set(grupy)
    for w in json.loads((PACZKI / "polskie-reguly-finansowe/skrajne_200.json").read_text(encoding="utf-8"))["przypadki"]:
        if w["funkcja"] not in stare:
            grupy.setdefault(w["funkcja"], []).append(w)
    # z każdej funkcji co któryś przypadek, żeby trafiły też ostatnie lata i skrajne kwoty
    kolejki = {f: [x[(i * 7) % len(x)] for i in range(len(x))] if len(x) % 7 else x[::-1] for f, x in grupy.items()}
    wybrane, i = [], 0
    while len(wybrane) < ile:
        wybrane += [k[i] for k in kolejki.values() if i < len(k)][:ile - len(wybrane)]
        i += 1
    return [{"funkcja": "reguly." + w["funkcja"], "dane": w["dane"], **({"blad": True} if w.get("blad") else {"wynik": w["wynik"]}), "wzorzec": "wyrocznia"} for w in wybrane]


ILE_WEKTOROW = 750


@lru_cache(maxsize=1)
def wektory() -> dict:
    lista = [{"funkcja": f, "dane": d, "wynik": w, "wzorzec": "reczny", "rachunek": r} for f, d, w, r in RECZNE]
    lista += [{"funkcja": f, "dane": d, "wynik": w, "wzorzec": "konstrukcja"} for f, d, w in xirr_z_konstrukcji()]
    lista += [{"funkcja": f, "dane": d, "blad": True, "wzorzec": "reczny"} for f, d in BLEDY]
    lista += [{"funkcja": f, "dane": d, "wynik": {k: _krotko(v) for k, v in SERWER[f](**d).items()}, "wzorzec": "serwer"} for f, d in siatka()]
    lista += wektory_regul(ILE_WEKTOROW - len(lista))
    return {"wersja": "2027.2", "opis": "Złote wektory wspólnych wzorów. Kwoty w zł, stopy jako ułamek. `blad`: funkcja ma odrzucić dane. "
            "`reczny`: wynik policzony na kartce (tylko podane pola), `konstrukcja`: dane zbudowane ze znanej "
            "z góry odpowiedzi, `serwer`: wynik serwera polski-finanse-mcp, czyli osobnego kodu, `wyrocznia`: wynik osobnego kodu pakietu polskie-reguly-finansowe "
            "(funkcje z przedrostkiem `reguly.`, stopy w procentach, zgodność co do grosza).",
            "tolerancja": {"kwoty_zl": 0.01, "stopy": 0.0001}, "wektory": [{"id": f"{i:03d}-{x['funkcja']}", **x} for i, x in enumerate(lista, 1)]}


def _w_linii(s: str) -> str:
    """Listy liczb w jednej linii."""
    return re.sub(r"\[\s+([-\d.e,\s]+?)\s+\]", lambda m: "[" + re.sub(r"\s+", " ", m[1]) + "]", s)


def pliki() -> dict:
    p = _w_linii(json.dumps(parametry(), ensure_ascii=False, indent=1)) + "\n"
    typ = ("export interface ParametryObligacji {\n  miesiecy: number; okres_mies: number; kapitalizacja: boolean; typ: string; pierwsza: number;\n"
           "  marza: number; odsetki_wykup: number; oplata: number; oplata_tryb: string;\n}\n\n")
    ts = ("// Plik zbudowany przez scripts/zbuduj_core.py, nie edytuj ręcznie.\n" + typ + "const DANE = " + p.rstrip() + ";\n\n"
          'export type Params = Omit<typeof DANE, "obligacje" | "krach" | "dywidendy_umowa"> & {\n  dywidendy_umowa: Record<string, number>;\n  obligacje: Record<string, ParametryObligacji>;\n'
          "  krach: { akcje_usd: Record<string, number>; usdpln: Record<string, number>; inflacja: Record<string, number> };\n};\n\nexport const PARAMS: Params = DANE;\n")
    w = wektory()
    glowa = json.dumps({k: v for k, v in w.items() if k != "wektory"}, ensure_ascii=False, indent=1)[:-2]
    gv = glowa + ',\n "wektory": [\n' + ",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in w["wektory"]) + "\n ]\n}\n"
    d = {PACZKI / "polski-finanse-core-py/src/polski_finanse_core/params_2027.json": p, PACZKI / "polski-finanse-core-ts/src/params2027.ts": ts, WEKTORY: gv}
    h = _w_linii(json.dumps({k: v for k, v in wzorzec_bootstrap.H.items()}, ensure_ascii=False, indent=1))
    d[PACZKI / "polski-finanse-core-py/src/polski_finanse_core/historia_pln.json"] = h + "\n"
    d[PACZKI / "polski-finanse-core-ts/src/historiaPln.ts"] = (
        "// Plik zbudowany przez scripts/zbuduj_core.py, nie edytuj ręcznie. Źródła i podpisy autorów są w danych.\n"
        "export interface HistoriaPln {\n  od: string;\n  zwroty: Record<\"akcje\" | \"obligacje\" | \"zloto\" | \"gotowka\", readonly number[]>;\n  inflacja: readonly number[];\n}\n\n"
        "export const HISTORIA_PLN = " + h + " satisfies HistoriaPln & Record<string, unknown>;\n")
    readme = PACZKI / "README.md"
    if readme.exists():   # npm i pip pokazują README z folderu pakietu, więc każdy pakiet dostaje kopię
        d |= {PACZKI / x / "README.md": readme.read_text(encoding="utf-8") for x in ("polski-finanse-core-py", "polski-finanse-core-ts")}
    return d


def prawie_rowne(a, b) -> bool:
    """Równe z dokładnością do 0,000001: ostatnie cyfry potęg i logarytmów różnią się między systemami."""
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(prawie_rowne(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(prawie_rowne, a, b))
    if isinstance(a, float) and isinstance(b, (int, float)) or isinstance(b, float) and isinstance(a, int):
        return abs(a - b) <= 1e-6
    return a == b


def nieaktualne() -> list:
    def zgodny(f, s):
        if not f.exists():
            return False
        jest = f.read_text(encoding="utf-8")
        return jest == s or f == WEKTORY and prawie_rowne(json.loads(jest), json.loads(s))
    return [f for f, s in pliki().items() if not zgodny(f, s)]


if __name__ == "__main__":
    stare = nieaktualne()
    if "--sprawdz" in sys.argv:
        print("nieaktualne: " + ", ".join(f.name for f in stare) if stare else "pakiety aktualne")
        sys.exit(1 if stare else 0)
    for f, s in pliki().items():
        f.write_text(s, encoding="utf-8", newline="\n")
    print(f"wektory: {len(wektory()['wektory'])}")
