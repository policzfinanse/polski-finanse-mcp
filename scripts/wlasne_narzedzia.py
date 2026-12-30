"""Która funkcja reguł ma własne narzędzie i w którym polu jest wynik. Używają tego pomiar FinBench i generator 1000 wzorców.

Każdy wpis bierze argumenty funkcji i zwraca (narzędzie, dane, {pole funkcji: ścieżka w `wynik`}) albo rzuca `Brak`, gdy narzędzie nie obsługuje takiego przypadku.
"""
from __future__ import annotations


class Brak(Exception):
    pass


def _musi(warunek, co="ten przypadek liczy tylko policz_regule_pl"):
    if not warunek:
        raise Brak(co)


def pit38(rok, transakcje, straty=()):
    _musi(2020 <= rok <= 2027 and transakcje)
    p = ("przychod", "koszty", "dochod", "strata", "odliczona_strata", "podstawa", "podatek")
    return "pit38_pelny_nbp_d1_pl", {"rok": rok, "transakcje": [{"kurs": 1, **t} for t in transakcje], "straty": list(straty)}, {k: f"sprzedaz.{k}" for k in p}


def dywidenda(rok, kwota, kurs=1, pobrano_proc=0, umowa_proc=None, kraj=None):
    _musi(2020 <= rok <= 2027)
    x = {"data": f"{rok}-06-15", "kwota": kwota, "kurs": kurs, "pobrano_proc": pobrano_proc}
    x |= {} if umowa_proc is None else {"umowa_proc": umowa_proc}
    x |= {} if kraj is None else {"kraj": kraj}
    return "pit38_pelny_nbp_d1_pl", {"rok": rok, "dywidendy": [x]}, {k: f"dywidendy.pozycje.0.{k}" for k in ("brutto", "pobrano", "odliczenie", "doplata", "na_reke")}


def kredyt(kwota, proc, miesiecy, raty="rowne", nadplata_mies=0, nadplata_raz=0, po_miesiacu=0, tryb="okres"):
    p = ("pierwsza_rata", "ostatnia_rata", "odsetki", "odsetki_bez_nadplaty", "oszczednosc", "miesiecy", "miesiecy_krocej")
    return "harmonogram_kredytu_pl", {"kwota": kwota, "oprocentowanie": proc, "miesiecy": miesiecy, "raty": raty, "nadplata_mies": nadplata_mies, "nadplata_jednorazowa": nadplata_raz, "nadplata_po_miesiacu": po_miesiacu, "po_nadplacie": tryb}, {k: k for k in p}


def saldo_kredytu(kwota, proc, miesiecy, po, raty="rowne"):
    _musi(1 <= po <= miesiecy)
    return "harmonogram_kredytu_pl", {"kwota": kwota, "oprocentowanie": proc, "miesiecy": miesiecy, "raty": raty, "saldo_po_ratach": po}, {k: f"saldo_po_ratach.{k}" for k in ("saldo", "splacone_odsetki")}


def koszt_realny(kwota, proc, miesiecy, inflacja_proc, raty="rowne"):
    return "harmonogram_kredytu_pl", {"kwota": kwota, "oprocentowanie": proc, "miesiecy": miesiecy, "raty": raty, "inflacja": inflacja_proc}, {"suma_rat": "suma_rat", "suma_realnie": "suma_rat_w_dzisiejszych_cenach", "koszt_realny": "koszt_po_inflacji"}


def rekompensata_banku(nadplata, proc, miesiecy_od_umowy):
    return "wczesniejsza_splata_rekompensata_pl", {"kwota": max(2 * nadplata, 100), "oprocentowanie": proc, "miesiecy": 240, "nadplata": nadplata, "miesiecy_od_umowy": miesiecy_od_umowy}, {"najwyzej": "rekompensata_najwyzej"}


def rrso(kwota, rata, liczba_rat):
    return "rrso_raty_pl", {"kwota": kwota, "rata": rata, "liczba_rat": liczba_rat}, {"rrso_proc": "rrso_proc"}


def odsetki_maksymalne(stopa_ref_proc):
    return "rrso_raty_pl", {"kwota": 1000, "rata": 100, "liczba_rat": 11, "stopa_nbp": stopa_ref_proc}, {"proc": "najwyzsze_odsetki_w_umowie_proc"}


def etat_rok(rok, brutto_mies, wymiar=1, premia=0):
    _musi(2020 <= rok <= 2027 and wymiar == 1 and not premia)
    return "podatki_2020_2027_pl", {"rodzaj": "etat", "kwota_mies": brutto_mies}, {k: f"lata[rok={rok}].szczegoly.{k}" for k in ("brutto", "emerytalna_rentowa", "chorobowa", "zdrowotna", "pit", "netto", "koszt_firmy")}


def firma_rok(rok, forma, przychod, koszty=0, zus="duzy", stawka_proc=12, chorobowa=True):
    _musi(chorobowa and zus in ("duzy", "preferencyjny", "start"))
    if rok == 2027:
        return "jdg_formy_opodatkowania_2027", {"przychod_rok": przychod, "koszty_rok": koszty, "zus": zus, "stawka_ryczaltu_proc": stawka_proc}, {k: f"formy[forma={forma}].{k}" for k in ("spoleczne", "fundusz_pracy", "zdrowotna", "pit", "netto")}
    return "podatki_2020_2027_pl", {"rodzaj": "firma", "forma": forma, "kwota_mies": przychod / 12, "koszty_mies": koszty / 12, "zus": zus, "stawka_ryczaltu_proc": stawka_proc}, {"netto": f"lata[rok={rok}].na_reke", "zdrowotna": f"lata[rok={rok}].zdrowotna", "pit": f"lata[rok={rok}].pit"}


def zus_firma(rok, wariant="duzy", miesiac=1, chorobowa=True, sredni_dochod=0):
    _musi(rok == 2027)
    return "zus_jdg_etapy_2027", {"chorobowa": chorobowa, "sredni_dochod_mies": sredni_dochod}, {"razem": f"skladki_mies_2027.{wariant}"}


def limity_kont(rok, firma=False):
    if rok == 2027:
        return "ulga_ikze_zwrot_pl", {"dochod_rok": 100000, "prowadzisz_firme": firma}, {"ike": "limit_ike", "ikze": "limit_ikze", "razem": "limit_razem"}
    _musi(not firma)
    return "stala_prawna_pl", {"rok": rok, "szukaj": "konta_emerytalne ike"}, {k: f"stale[nazwa={k}].wartosc" for k in ("ike", "ikze")}


def ulga_ikze(rok, dochod, wplata, forma="skala", firma=False):
    _musi(rok == 2027 and (firma or forma == "skala"))
    return "ulga_ikze_zwrot_pl", {"dochod_rok": dochod, "wplata": wplata, "forma": forma, "prowadzisz_firme": firma}, {"odliczenie": "odliczenie", "mniej_podatku": "mniej_podatku"}


def wyplata_ikze(rok, wartosc):
    _musi(rok == 2027)
    return "wyplata_przed_czasem_ike_ikze_ppk", {"ikze_wartosc": wartosc}, {"na_reke": "konta.ikze.po_65_urodzinach_na_reke"}


def zwrot_ikze(rok, wartosc, inny_dochod):
    _musi(rok == 2027)
    return "wyplata_przed_czasem_ike_ikze_ppk", {"ikze_wartosc": wartosc, "dochod_do_pit_rok": inny_dochod}, {k: f"konta.ikze.{k}" for k in ("wiecej_podatku", "na_reke")}


def zwrot_ike(rok, wartosc, wplaty, wyplacasz=None):
    _musi(rok == 2027 and wyplacasz is None)
    return "wyplata_przed_czasem_ike_ikze_ppk", {"ike_wartosc": wartosc, "ike_wplaty": wplaty}, {k: f"konta.ike.{k}" for k in ("dochod", "podatek", "na_reke")}


def ppk_zwrot(rok, pracownik, pracownik_wplaty, firma, firma_wplaty, panstwo=0):
    _musi(rok == 2027)
    return "wyplata_przed_czasem_ike_ikze_ppk", {"ppk_twoja_czesc": pracownik, "ppk_twoje_wplaty": pracownik_wplaty, "ppk_czesc_firmy": firma, "ppk_wplaty_firmy": firma_wplaty, "ppk_doplaty_panstwa": panstwo}, {k: f"konta.ppk.{k}" for k in ("do_zus", "do_panstwa", "podatek", "na_reke")}


def oki_podatek(rok, oszczednosci=0, inwestycje=0, bez_zwolnienia=0, stopa_ref_proc=0):
    _musi(not bez_zwolnienia and rok >= 2027)
    return "straznik_oki_25k_100k", {"data": f"{rok}-01-01", "oszczednosci_teraz": oszczednosci, "inwestycje_teraz": inwestycje, "stopa_nbp_31_10": stopa_ref_proc}, {"podatek": "podatek_za_rok", "podstawa": "ponad_limit", "zwolnione": "zwolnione", "stawka_proc": "stawka_proc"}


def darowizna(kwota, grupa="I", najblizsi_zgloszona=False):
    od = {"I": "tesciowie_ziec_synowa", "II": "wujek_ciotka", "III": "inna_osoba"} if not najblizsi_zgloszona else {"I": "rodzic"}
    _musi(grupa in od and kwota >= 1)
    return "plan_darowizn_grupa_zero", {"darowizny": [{"osoba": "a", "od_kogo": od[grupa], "kwota": kwota, "data": "2027-03-01"}]}, {"podatek": "darowizny.0.podatek"}


def dzien_stopy_nbp(rok, miesiac):
    return "stopa_ror_dor_dzien_nbp", {"rok": rok}, {"dzien": f"dni.{miesiac - 1}.stopa_z_dnia"}


def renta_wdowia(wlasna, rodzinna, najnizsza_emerytura=None):
    d = {"wlasna_emerytura": wlasna, "renta_rodzinna": rodzinna} | ({} if najnizsza_emerytura is None else {"najnizsza_emerytura": najnizsza_emerytura})
    return "renta_wdowia_2027", d, {"cala_wlasna": "wariant_cala_wlasna", "cala_rodzinna": "wariant_cala_rodzinna", "limit": "limit_miesiecznie"}


def ryczalt_najmu(rok, przychod, malzonkowie=False, powiazany=False):
    _musi(rok == 2027)
    return "podatek_od_najmu_2027", {"przychod_rok": przychod, "malzonkowie_razem": malzonkowie, "najemca_to_twoja_firma": powiazany}, {k: k for k in ("podstawa", "podatek")}


def sprzedaz_mieszkania(rok, przychod, rok_nabycia, koszty_nabycia=0, naklady=0, koszty_sprzedazy=0, cele=0, amortyzacja=0, za_darmo=False):
    _musi(2022 <= rok <= 2027)
    d = {"cena_sprzedazy": przychod, "koszty_sprzedazy": koszty_sprzedazy, "cena_zakupu": koszty_nabycia, "koszty_zakupu_i_remontu": naklady, "rok_zakupu": rok_nabycia, "rok_sprzedazy": rok,
         "wydatki_na_wlasne_mieszkanie": cele, "odpisy_amortyzacyjne": amortyzacja, "ze_spadku_albo_darowizny": za_darmo}
    return "ulga_mieszkaniowa_5_lat", d, {"podatek": "podatek_z_ulga", "podatek_bez_ulgi": "podatek_bez_ulgi", "bez_podatku_od": "pierwszy_rok_sprzedazy_bez_podatku"} | ({} if rok - rok_nabycia > 5 else {"dochod": "dochod", "koszty": "koszty"})


def pit38_rok(rok, wynik=0, straty=(), dywidendy=()):
    _musi(rok == 2027 and (wynik or dywidendy))
    dyw = [{"kwota_zl": d["kwota"] * d.get("kurs", 1), **{k: d[k] for k in ("pobrano_proc", "umowa_proc", "kraj") if d.get(k) is not None}} for d in dywidendy]
    return "pit38_z_podsumowania_2027", {"wynik_ze_sprzedazy": wynik, "straty": list(straty), "dywidendy": dyw}, {k: k for k in ("zysk", "strata_na_kolejne_lata", "odliczona_strata", "podatek_od_zysku", "dywidendy", "pobrano_za_granica", "odliczenie", "przepada", "podatek_od_dywidend", "podatek")}


def krypto_lata(lata):
    _musi(min(x["rok"] for x in lata) >= 2020)
    return "kryptowaluty_pit38_lata_pl", {"lata": list(lata)}, {"podatek": "podatek_razem", "bez_przenoszenia": "podatek_gdy_nie_wpiszesz_dawnych_zakupow", "na_nastepny_rok": "koszty_na_nastepny_rok"}


def krypto_rok(rok, przychod=0, koszty=0, z_poprzednich_lat=0):
    lata = [{"rok": rok - 1, "koszty": z_poprzednich_lat}] * bool(z_poprzednich_lat) + [{"rok": rok, "przychod": przychod, "koszty": koszty}]
    return "kryptowaluty_pit38_lata_pl", {"lata": lata}, {"podatek": "podatek_za_ostatni_rok", "dochod": f"lata.{len(lata) - 1}.dochod", "na_nastepny_rok": "koszty_na_nastepny_rok"}


def sprzedaz_rzeczy(kupno, sprzedaz, cena, koszt=0, naklady=0, koszty_sprzedazy=0, inny_dochod=0):
    d = {"data_zakupu": kupno, "data_sprzedazy": sprzedaz, "cena_sprzedazy": cena, "cena_zakupu": koszt, "naklady": naklady, "koszty_sprzedazy": koszty_sprzedazy, "inny_dochod_rok": inny_dochod}
    return "sprzedaz_zlota_i_rzeczy_pl", d, {"bez_podatku_od": "bez_podatku_od", "zysk": "zysk", "dochod": "dochod_do_pit", "podatek": "podatek", "na_reke": "zostaje_po_podatku"}


def zdrowotna_rok(rok, forma, kwota, wplacone=0, miesiecy=12):
    _musi(rok == 2027)
    return "roczna_skladka_zdrowotna_2027", {"forma": forma, "kwota_rok": kwota, "zaplacone_skladki": wplacone, "miesiecy": miesiecy}, {"podstawa": "podstawa", "skladka": "skladka_za_rok", "doplata": "doplata", "zwrot": "zwrot"}


def dziedziczenie(majatek, dzieci=0, malzonek=False, rodzice=0, rodzenstwo=0):
    return "spadek_bez_testamentu_i_zachowek_pl", {"majatek": majatek, "dzieci": dzieci, "malzonek": malzonek, "rodzice": rodzice, "rodzenstwo": rodzenstwo}, {k: f"bez_testamentu_na_osobe.{k}" for k in ("malzonek", "dziecko", "rodzic", "rodzenstwo")}


def zachowek(majatek, kto, dzieci=0, malzonek=False, rodzice=0, rodzenstwo=0, darowizny=0, otrzymane=0, dwie_trzecie=False, dzieli_na=1):
    _musi(dzieli_na == 1)
    d = {"majatek": majatek, "dzieci": dzieci, "malzonek": malzonek, "rodzice": rodzice, "rodzenstwo": rodzenstwo, "zachowek_dla": kto, "darowizny_do_doliczenia": darowizny, "otrzymane_wczesniej": otrzymane, "maloletni_albo_niezdolny_do_pracy": dwie_trzecie}
    return "spadek_bez_testamentu_i_zachowek_pl", d, {"podstawa": "podstawa_zachowku", "zachowek": "zachowek", "do_zaplaty": "zachowek_do_zaplaty"}


def spadek_darowizna(rok, kwota, kto, dlugi=0, wczesniej=(), spadek=False, zgloszona=False, notariusz=False, pieniadze=False, przelew=False, mieszkanie_m2=0):
    osoba = {"dziecko": "rodzic", "wnuk": "dziadkowie", "dziecko_rodzenstwa": "wujek_ciotka", "ziec": "tesciowie_ziec_synowa", "synowa": "tesciowie_ziec_synowa", "obcy": "inna_osoba"}
    _musi(rok == 2027 and kto in osoba and not mieszkanie_m2 and not any(w.get("podatek") for w in wczesniej) and kwota - dlugi >= 1)
    d = {"kwota": kwota - dlugi, "od_kogo": osoba[kto], "wczesniej_od_tej_osoby": sum(w["kwota"] for w in wczesniej if w["rok"] >= rok - 5), "zgloszenie_w_terminie": zgloszona,
         "forma": "spadek" if spadek else "notariusz" if notariusz else "gotowka" if pieniadze and not przelew else "przelew" if pieniadze else "rzecz"}
    return "darowizna_spadek_sdz2", d, {"podatek": "podatek", "razem_z_5_lat": "z_ostatnich_5_lat_razem", "kwota_wolna": "kwota_wolna"}


def odsetki_za_zwloke(kwota, termin, zaplata, stawka="zwykla", do_zus=False):
    _musi("2020" <= termin[:4] and zaplata[:4] <= "2035")
    d = {"kwota": kwota, "termin": termin, "dzien_zaplaty": zaplata, "stawka": stawka, "skladka_zus": do_zus}
    return "odsetki_za_zwloke_pl", d, {"ostatni_dzien": "prawdziwy_ostatni_dzien", "dni": "dni_zwloki", "wyliczone": "odsetki_przed_zaokragleniem", "bez_odsetek_do": "bez_odsetek_do", "odsetki": "odsetki", "razem": "razem_do_zaplaty"}


def termin_podatkowy(dzien):
    _musi("2020" <= dzien[:4] <= "2035")
    return "terminy_finansowe_2027_pl", {"dzien_z_ustawy": dzien}, {"ostatni_dzien": "ostatni_dzien", "przesuniety_o_dni": "dni_pozniej"}


WLASNE = {n: f for n, f in list(globals().items()) if callable(f) and not n.startswith("_") and n not in ("Brak", "annotations")}
