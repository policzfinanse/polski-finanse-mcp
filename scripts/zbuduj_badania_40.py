"""Buduje dane/badania_1_40.json: 40 badań z numerami, najważniejszymi liczbami i źródłami, prosto z wyników w prywatnej bazie danych.

    python scripts/zbuduj_badania_40.py <folder prywatnej bazy>             # sprawdza liczby i zapisuje plik
    python scripts/zbuduj_badania_40.py <folder prywatnej bazy> --sprawdz   # exit 1 = plik nie zgadza się z wynikami badań

Badania 1-20 mają teksty i liczby w `dane/badania_2026_12.json`. Tutaj dochodzi numer i lista źródeł, a skrypt sprawdza, czy każda liczba jest w wynikach albo w raporcie badania.
Badania 21-40: każda liczba jest czytana z pliku wyników, a zdania pochodzą z raportu i czekają na redakcję (`status_opisu`).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DANE = REPO / "src/finanse_pl_mcp/dane"
PLIK = DANE / "badania_1_40.json"
# numer -> (id w badania_2026_12.json, folder w analizy/). Numery jak w spisie badań w bazie: 08b to etat i B2B, a badanie 5 nie jest opublikowane
STARE = {1: ("mieszkania_vs_gielda", "badanie_01_mieszkania_vs_gielda"), 2: ("timing_vs_dca", "badanie_02_timing_vs_dca"), 3: ("inflacja_30_lat", "badanie_03_inflacja_30_lat"),
         4: ("mapa_podatkow", "badanie_04_mapa_cieplna_oki_ike_ikze"), 6: ("kredyt_2006_2026", "badanie_06_kredyt_2006_2026"),
         7: ("demografia_emerytury", "badanie_07_demografia_emerytury_2060"), 8: ("koszt_banku", "badanie_08_koszt_pieniedzy_w_banku"), "8b": ("uop_vs_b2b", "badanie_08_uop_vs_b2b_2027"), 9: ("wynajem_17_miast", "badanie_09_wynajem_vs_etf_17_miast"),
         10: ("zloto", "badanie_10_zloto_w_polsce_1995_2026"), 11: ("regula_wyplat", "badanie_11_regula_wyplat_pln"), 12: ("wklad_10_vs_20", "badanie_12_wklad_10_vs_20_17_miast"),
         13: ("waluta", "badanie_13_kurs_waluty_pln"), 14: ("frankowicze", "badanie_14_frankowicze_zlotowkowicze"), 15: ("auto_6_klas", "badanie_15_koszt_6_klas_aut"),
         16: ("ike_gdzie_trzymac", "badanie_16_ike_gdzie_trzymac"), 17: ("klin_podatkowy", "badanie_17_klin_podatkowy"), 18: ("dywidendy_vs_acc", "badanie_18_dywidendy_vs_acc"),
         19: ("ochrona_przed_inflacja", "badanie_19_ochrona_przed_inflacja"), 20: ("stala_vs_zmienna", "badanie_20_stala_vs_zmienna_stopa")}
ZRODLA_8B = [{"instytucja": "Dziennik Ustaw", "co": "ustawa o PIT (Dz.U. 2026 poz. 592)", "url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"},
            {"instytucja": "Dziennik Ustaw", "co": "ustawa o systemie ubezpieczeń społecznych (Dz.U. 2026 poz. 1474)", "url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"},
            {"instytucja": "Dziennik Ustaw", "co": "ustawa o świadczeniach opieki zdrowotnej (Dz.U. 2025 poz. 1461)", "url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"}]
gdzie = lambda lista, **k: next(x for x in lista if all(x[a] == b for a, b in k.items()))
_e = lambda d, p, r: gdzie(d["wyniki"], pensja=p, rocznik=r)
_s = lambda d: gdzie(d["wyniki"], rocznik=1995, zysk_ponad_inflacje_proc=4.0)
_b = lambda d, i, w: gdzie(d["bledy"], id=i)["warianty"][w]["koszt_typowy_zl"]
_k = lambda d, kto: gdzie(d["wyniki"][kto], lat=30)
_n = lambda d: next(x for x in d["wyniki"] if x["kredyt_proc"] == 6 and x["lat"] == 10 and x["nadplata_zl"] == 163879)
_bez_pl = lambda x: x.translate(str.maketrans("ąćęłńóśźż-", "acelnoszz_"))
# numer -> (id, plik wyników, okres, ograniczenia = numery założeń, liczby)
NOWE = {
    21: ("emerytura_kobiety_i_mezczyzny", "21_emerytura_kobiety_vs_mezczyzny_2027", "zasady na 2027 rok, roczniki 1975-1995", (1, 2), lambda d: {
        "roznica_brutto_srednia_1985_zl": _e(d, "srednia", 1985)["roznica_brutto_zl"], "kobieta_60_brutto_srednia_1985_zl": _e(d, "srednia", 1985)["kobieta_60"]["brutto_zl"], "mezczyzna_65_brutto_srednia_1985_zl": _e(d, "srednia", 1985)["mezczyzna_65"]["brutto_zl"],
        "kobieta_60_brutto_mediana_1985_zl": _e(d, "mediana", 1985)["kobieta_60"]["brutto_zl"], "mezczyzna_65_brutto_mediana_1985_zl": _e(d, "mediana", 1985)["mezczyzna_65"]["brutto_zl"], "ike_mies_zeby_wyrownac_1985_zl": _e(d, "srednia", 1985)["wyrownanie"]["ike_mies_zl"]}),
    22: ("pensja_o_tej_samej_sile", "22_pensja_2027_vs_2000_2010_2020", "2000-2027", (0, 1), lambda d: {
        **{f"potrzeba_w_2027_brutto_za_srednia_{x['rok']}_zl": x["potrzeba_w_2027_brutto_zl"] for x in d["pensje"]}, "srednia_2027_prognoza_brutto_zl": d["srednia_2027_prognoza_zl"], "srednia_2027_prognoza_na_reke_zl": d["na_reke_2027_zl"],
        "metry_za_roczna_pensje_7_miast_2010": d["metry_za_roczna_pensje"]["wtorny"]["7 miast"]["2010"]["m2"], "metry_za_roczna_pensje_7_miast_2026": d["metry_za_roczna_pensje"]["wtorny"]["7 miast"]["2026"]["m2"]}),
    23: ("kredyt_po_inflacji", "23_kredyt_hipoteczny_2004_2026_realnie", "I 2004 - XI 2026", (1, 3), lambda d: {
        "koszt_po_inflacji_umowy_2008_zl": gdzie(d["roczniki"], rok=2008)["koszt_po_inflacji_zl"], "odsetki_umowy_2008_zl": gdzie(d["roczniki"], rok=2008)["odsetki_zl"], "najdrozszy_rocznik_koszt_roczny_po_inflacji_proc": max(x["stopa_realna_proc"] for x in d["roczniki"]),
        "najtanszy_rocznik_koszt_roczny_po_inflacji_proc": min(x["stopa_realna_proc"] for x in d["roczniki"]), "miesiecy_z_inflacja_powyzej_stopy": d["stopy_realne"]["miesiecy_ujemnych"], "miesiecy_razem": d["stopy_realne"]["miesiecy"]}),
    24: ("start_odkladania", "24_koszt_odkladania_ppk_ike_ikze_roczniki", "symulacja od 2027 roku, roczniki 1975-2005", (0, 5), lambda d: {
        "ike_5_lat_pozniej_mniej_zl": _s(d)["ike"]["po_5_latach"]["mniej_zl"], "ike_start_2027_zl": _s(d)["ike"]["od_razu_zl"], "ike_zeby_dogonic_po_5_latach_mies_zl": _s(d)["ike"]["po_5_latach"]["trzeba_wplacac_mies_zl"],
        "ike_zeby_dogonic_po_10_latach_mies_zl": _s(d)["ike"]["po_10_latach"]["trzeba_wplacac_mies_zl"], "ppk_5_lat_pozniej_mniej_zl": _s(d)["ppk"]["po_5_latach"]["mniej_zl"]}),
    25: ("bledy_inwestora", "25_10_bledow_inwestora_polska_1995_2026", "I 1995 - IX 2026", (7, 11), lambda d: {
        "konto_bez_odsetek_10_tys_10_lat_koszt_zl": _b(d, "konto_bez_odsetek", "edo"), "droga_oplata_usa_10_tys_20_lat_koszt_zl": _b(d, "droga_oplata", "sp500"), "droga_oplata_gpw_10_tys_20_lat_koszt_zl": _b(d, "droga_oplata", "wig"),
        "czekanie_na_krach_usa_koszt_zl": _b(d, "czekanie_na_krach", "sp500"), "panika_usa_koszt_zl": _b(d, "panika", "sp500"), "bez_ike_20_lat_koszt_zl": _b(d, "bez_ike_ikze_oki", "ike_sp500"), "bez_ppk_10_lat_koszt_zl": _b(d, "bez_ppk", "pol_na_pol"),
        "bledow_ktore_kosztowaly_prawie_zawsze": len(d["kosztowaly_prawie_zawsze"])}),
    26: ("koszt_dziecka", "26_koszt_wychowania_dziecka_0_18_2027", "18 lat, w cenach z listopada 2026", (1, 7), lambda d: {
        **{f"{ile}_{co}_dziecko_zl": d["wyniki"][co]["sredni"][pole] for co in ("pierwsze", "drugie") for ile, pole in (("wydatki_mies", "wydatki_mies_zl"), ("wydatki_18_lat", "wydatki_18_lat_zl"), ("zostaje_po_swiadczeniach_18_lat", "zostaje_18_lat_zl"))},
        "swiadczenia_i_ulga_18_lat_zl": d["swiadczenia_razem_zl"], "swiadczenia_gdy_stoja_w_miejscu_zl": d["swiadczenia_gdy_stoja_zl"], "pierwsze_dziecko_duze_miasto_18_lat_zl": d["wyniki"]["pierwsze"]["duze_miasto"]["wydatki_18_lat_zl"]}),
    27: ("samochod_drugi_czynsz", "27_samochod_drugi_czynsz_10_lat_2027", "10 lat od 2027 roku, 12 000 km rocznie", (0, 9), lambda d: {
        **{f"{n}_miesiecznie_zl": d["wyniki"][k]["miesiecznie_zl"] for k, n in (("kompakt_0", "nowy_kompakt"), ("miejskie_8", "male_auto_8_lat"), ("kompakt_5", "kompakt_5_lat"), ("suv_0", "nowy_suv_na_kredyt"))},
        "nowy_kompakt_utrata_wartosci_10_lat_zl": d["wyniki"]["kompakt_0"]["skladniki_10_lat_zl"]["utrata_wartosci"], "nowy_kompakt_paliwo_10_lat_zl": d["wyniki"]["kompakt_0"]["skladniki_10_lat_zl"]["paliwo"],
        "roznica_kompakt_i_male_auto_w_edo_zl": d["roznice"]["kompakt_0_i_miejskie_8"]["edo_zl"], "roznica_kompakt_i_male_auto_w_akcjach_usa_typowo_zl": d["roznice"]["kompakt_0_i_miejskie_8"]["sp500_typowo_zl"]}),
    28: ("nadplata_okres_czy_rata", "28_nadplata_kredytu_okres_czy_rata", "stała stopa 6,05% i prawdziwe stopy z lat 2004-2026", (5, 7), lambda d: {
        "krotszy_okres_500_zl_mniej_odsetek_zl": d["stala"]["nadplaty"]["500"]["okres"]["mniej_odsetek_zl"], "nizsza_rata_z_dokladaniem_500_zl_mniej_odsetek_zl": d["stala"]["nadplaty"]["500"]["rata_plus"]["mniej_odsetek_zl"],
        "sama_nizsza_rata_500_zl_mniej_odsetek_zl": d["stala"]["nadplaty"]["500"]["rata"]["mniej_odsetek_zl"], "krotszy_okres_500_zl_liczba_rat": d["stala"]["nadplaty"]["500"]["okres"]["rat"], "bez_nadplaty_odsetki_zl": d["stala"]["bez_nadplaty"]["odsetki_zl"],
        "prawdziwe_stopy_500_zl_mniej_odsetek_zl": d["historia"]["nadplaty"]["500"]["okres"]["mniej_odsetek_zl"], "roznica_dlugu_miedzy_sposobami_gr": d["stala"]["nadplaty"]["500"]["rozjazd_dlugu_gr"]}),
    29: ("konto_i_lokata_a_inflacja", "29_konto_i_lokata_kontra_inflacja_2005_2026", "I 2005 - IX 2026", (1, 2), lambda d: {
        **{f"{k}_lat_powyzej_inflacji": d["podsumowanie"][k]["lat_powyzej_inflacji"] for k in ("lokata", "konto", "edo", "sp500")}, "wszystkich_lat": d["podsumowanie"]["lokata"]["lat"], "lokata_najgorszy_rok_proc": d["podsumowanie"]["lokata"]["najgorzej_proc"],
        **{f"sto_tysiecy_od_2005_{k}_zmiana_sily_zakupu_zl": gdzie(d["sto_tysiecy"], od="2005-01")[k]["zmiana_realnie_zl"] for k in ("lokata", "konto", "edo", "sp500")}}),
    30: ("sila_pensji_wojewodztwa", "30_sila_pensji_w_16_wojewodztwach_2027", "pensje z czerwca 2026, ceny mieszkań i rachunki z 2025 roku", (3, 4), lambda d: {
        **{f"{_bez_pl(w['wojewodztwo'])}_{n}": w[p] for w in d["wojewodztwa"] for n, p in (("zostaje_zl", "zostaje_zl"), ("pensja_na_reke_zl", "mediana_na_reke_zl"))}}),
    31: ("ulgi_pit", "31_ulgi_w_pit_ile_zostaje_2027", "rok 2027, dane o odliczeniach z 2024 roku", (1, 2), lambda d: {
        **{f"mniej_podatku_{x['kod']}_zl": x["zysk"] for x in d["profile"]}, "kont_ikze_bez_odliczenia_2024": d["kraj"]["ikze"]["kont_bez_odliczenia"], "wplaty_na_ikze_bez_odliczenia_2024_mln_zl": d["kraj"]["ikze"]["nieodliczone_mln_zl"]}),
    32: ("ikze_ike_oki", "32_ikze_ike_czy_oki_10_20_30_lat", "500 zł miesięcznie od 2027 roku, 10-30 lat", (1, 5), lambda d: {
        **{f"{k}_30_lat_{n}_zl": _k(d, k)[p] for k in ("skala_12", "skala_32") for n, p in (("ike", "ike"), ("oki", "oki"), ("ikze_zwroty_odkladane", "ikze_zwrot_w_ike"), ("ikze_zwroty_wydane", "ikze_samo"))},
        "zysk_roczny_proc": _k(d, "skala_12")["zysk_proc"], **{f"po_10_latach_przed_czasem_{k}_zl": d["przed_czasem"][0][k] for k in ("oki", "ike", "ikze")}}),
    33: ("inflacja_trzech_domow", "33_inflacja_emeryta_singla_i_rodziny_2015_2026", "XI 2014 - XI 2026", (3, 5), lambda d: {
        **{f"podrozalo_{k}_proc": v["razem_proc"] for k, v in d["domy"].items()}, **{f"tysiac_zl_dzis_{k}_zl": v["tysiac_dzis_zl"] for k, v in d["domy"].items()},
        **{f"dzial_{k}_proc": d["dzialy"][k]["razem_proc"] for k in ("zywnosc", "mieszkanie_energia", "transport", "odziez_obuwie")}}),
    34: ("zdolnosc_i_rata", "34_zdolnosc_kredytowa_i_rata_50_m2_2015_2027", "2015-2027, siedem największych miast", (0, 5), lambda d: {
        **{f"rata_do_dwoch_pensji_{r}_proc": gdzie(d["lata"], rok=r)["siedem"]["rata_do_pensji_proc"] for r in (2015, 2021, 2022, 2027)}, **{f"zdolnosc_pary_{r}_zl": gdzie(d["lata"], rok=r)["zdolnosc_zl"] for r in (2015, 2021, 2022, 2027)},
        **{f"zdolnosc_wystarcza_na_{r}_m2": gdzie(d["lata"], rok=r)["siedem"]["metry"] for r in (2015, 2021, 2022, 2027)}}),
    35: ("drobne_i_duze", "35_drobne_wydatki_i_duze_decyzje_10_lat", "10 lat od 2027 roku", (0, 7), lambda d: {
        **{f"{x['kod']}_po_10_latach_zl": x["po_10_latach_zl"] for x in d["zmiany"]}, "zysk_roczny_proc": d["zysk_proc"]}),
    36: ("dojazdy", "36_dojazdy_do_pracy_prawdziwa_stawka_za_godzine_2027", "rok 2027, 225 dni pracy", (1, 2), lambda d: {
        f"pensja_5500_{x['kod']}_{n}": x[p] for x in d["wyniki"] if x["netto_zl"] == 5500 for n, p in (("stawka_za_godzine_zl", "stawka_prawdziwa_zl"), ("koszt_mies_zl", "koszt_mies_zl"), ("godzin_w_drodze_rok", "godzin_w_drodze_rok"))}),
    37: ("cztery_piate_etatu", "37_wolny_piatek_4_5_etatu_pensja_i_emerytura_2027", "rok 2027, wiek 40 lat", (0, 3), lambda d: {
        **{f"brutto_{x['brutto_mies']}_mniej_na_reke_{n}": x[p] for x in d["wyniki"] for n, p in (("mies_zl", "mniej_mies_zl"), ("proc", "mniej_proc"))},
        **{f"brutto_10000_10_lat_emerytura_mniej_{n}_mies_zl": gdzie(d["wyniki"], brutto_mies=10000)["emerytura_mniej_mies_zl"][k]["10"] for k, n in (("K", "kobieta"), ("M", "mezczyzna"))}}),
    38: ("nadplata_edo_akcje", "38_nadplata_kredytu_edo_czy_akcje_3_scenariusze", "10 i 20 lat, akcje na okresach od 1995 roku", (6, 9), lambda d: {
        **{f"kredyt_6_proc_10_lat_{n}_zl": v for n, v in (("nadplata", _n(d)["nadplata_zl"]), ("edo_ike", _n(d)["edo_zl"]["ike"]), ("akcje_usa_ike_srodek", _n(d)["akcje"]["ike"]["srodek_zl"]), ("akcje_usa_ike_slaby_okres", _n(d)["akcje"]["ike"]["slaby_okres_zl"]))},
        "kredyt_6_proc_10_lat_akcje_usa_wygraly_proc_okresow": _n(d)["akcje"]["ike"]["wygrywa_z_nadplata_proc"], **{f"edo_ike_wygrywa_od_inflacji_kredyt_{k}_proc": v["ike"] for k, v in d["edo_wygrywa_od_inflacji_proc"].items()}}),
    39: ("wlasna_emerytura", "39_ile_odlozyc_na_1000_2000_3000_do_emerytury", "w cenach z 2027 roku, zysk 4% ponad inflację", (1, 6), lambda d: {
        **{f"dodatek_{x['dodatek_zl']}_od_{x['wiek']}_lat_ike_wplata_mies_zl": x["warianty"]["wyczerpanie"]["ike"]["wplata_mies_zl"] for x in d["wyniki"]},
        **{f"kapital_ike_na_{k}_zl_mies_25_lat_zl": gdzie(d["wyniki"], dodatek_zl=k, wiek=35)["warianty"]["wyczerpanie"]["ike"]["kapital_zl"] for k in (1000, 2000, 3000)}}),
    40: ("trzydziesci_lat_pieniedzy", "40_30_lat_polski_1996_2026_pensje_ceny_mieszkania_zloto_akcje", "I 1996 - IX 2026", (6, 7), lambda d: {
        **{f"tysiac_zl_od_{od}_{x['kod']}_po_inflacji_zl": x["realnie_zl"] for od in (1996, 2006) for x in d[f"od_{od}"] if x.get("realnie_zl") is not None}, "ceny_wzrosly_od_1996_razy": d["ceny_razy_od_1996"],
        "pensja_1999_2025_po_inflacji_proc": d["pensje"]["po_reformie"]["realnie_proc"]}),
}


def liczby_z(x) -> set:
    if isinstance(x, bool) or x is None or isinstance(x, str):
        return set()
    if isinstance(x, (int, float)):
        return {float(x)}
    return set().union(*(liczby_z(w) for w in (x.values() if isinstance(x, dict) else x)), set())


def jest(v: float, wyniki: set, raport: str) -> bool:
    """liczba jest w raporcie albo w wynikach po zaokrągleniu do tylu miejsc, ile ma (udziały także jako procenty)"""
    m = len(str(v).split(".")[1]) if isinstance(v, float) and v % 1 else 0
    t = re.sub(r"(?<=\d)[\s\u00a0\u202f](?=\d{3}(?!\d))", "", raport).replace(",", ".")
    if re.search(rf"(?<![\d.]){re.escape(f'{abs(v):.{m}f}')}(?!\d|\.\d)", t):
        return True
    krok = 1000 if v % 1000 == 0 and v >= 100000 else 100 if v % 100 == 0 and v >= 10000 else 10 ** -m
    return any(abs(abs(w * k) - abs(v)) <= krok / 2 + 1e-9 for w in wyniki for k in (1, 100))


def zrodla(lista: list) -> list:
    out = []
    for z in lista:
        x = {k: str(z[k]).strip() for k in ("instytucja", "co", "url")}
        if not x["url"].startswith("https://"):
            raise SystemExit(f"źródło bez adresu: {x}")
        if x not in out:
            out.append(x)
    return out


def zbuduj(baza: Path) -> dict:
    czytaj = lambda p: json.loads(p.read_text(encoding="utf-8"))
    stare = {b["id"]: b for b in czytaj(DANE / "badania_2026_12.json")["badania"]}
    out, bledy = [], []
    for nr, (id_, folder) in STARE.items():
        k = baza / "analizy" / folder
        w = czytaj(k / "wyniki.json")
        raport = "\n".join(p.read_text(encoding="utf-8") for p in k.glob("*.md"))
        zbior = liczby_z(w)
        bledy += [f"badanie {nr}: nie znalazłem w wynikach liczby {n} = {v}" for n, v in stare[id_]["liczby"].items() if not jest(v, zbior, raport)]
        out.append({"nr": str(nr), "id": id_, "zrodla": zrodla(w.get("zrodla") or ZRODLA_8B)})
    for nr, (id_, plik, okres, zal, liczby) in NOWE.items():
        d = czytaj(baza / "analizy/badania-pln-2027" / f"{plik}.json")
        md = (baza / "analizy/badania-pln-2027" / f"{plik}.md").read_text(encoding="utf-8")
        tytul = re.match(r"# Badanie \d+: (.+)", md)[1]
        out.append({"nr": str(nr), "id": id_, "tytul": tytul[0].upper() + tytul[1:], "odpowiedz": re.search(r"^\*\*(.+)\*\*$", md, re.M)[1], "okres": okres, "wnioski": re.findall(r"^- (.+)$", md.split("\n## ")[0], re.M),
                    "ograniczenia": " ".join(d["zalozenia"][i] for i in zal), "liczby": liczby(d), "zrodla": zrodla(d["zrodla"]), "status_opisu": d["status_opisu"]})
    if bledy:
        sys.exit("\n".join(bledy))
    return {"opis": "40 badań policzfinanse.pl. Buduje scripts/zbuduj_badania_40.py, nie poprawiaj ręcznie.", "stan": "2026-12-27", "badania": out}


if __name__ == "__main__":
    tekst = json.dumps(zbuduj(Path(sys.argv[1])), ensure_ascii=False, indent=1) + "\n"
    if "--sprawdz" in sys.argv:
        ok = PLIK.exists() and PLIK.read_text(encoding="utf-8") == tekst
        print("plik aktualny" if ok else "plik jest nieaktualny")
        sys.exit(not ok)
    PLIK.write_text(tekst, encoding="utf-8", newline="\n")
    print("zapisane badania: 40")
