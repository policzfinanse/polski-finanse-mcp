"""Narzędzia MCP: definicje (nazwa, opis, JSON Schema wejścia) i deterministyczne funkcje.

Każda odpowiedź ma te same pola: `wynik`, `zrodla`, `stan_danych`, `klauzula`. Zero losowania, zero sieci,
zero zewnętrznego AI: ten sam wsad daje zawsze ten sam wynik.
"""
from __future__ import annotations

import math

from . import (akcje_pracownicze, aktywa, auto_tco, broker, coast, dlugi, drabina, dywidendy, emerytura, etat_koszty, etfy, kid, kolejnosc_zwrotow, krach,
               kredyt, leasing, luka_zus, mapa_pensji, mieszkania, najem, obligacje, oki, pit38, plan_kont, podwyzka, ppk, progi, rebalancing,
               refinansowanie, rejestry, spolka, tfi, timing, tlo, ulga_powrot, uop_jdg, wyplaty, zamiana, zycie, zus_rocznik)
from . import __version__

STAN_DANYCH = "18.12.2026"
UWAGA = "Obliczenie edukacyjne, nie porada inwestycyjna ani podatkowa"
KLAUZULA = ("Obliczenia edukacyjne, nie stanowią porady inwestycyjnej ani podatkowej (KNF/ESMA). Wynik zależy od założeń "
            "podanych w wejściu. Przepisy i oferty sprawdzaj u źródła.")
USTAWA = "Ustawa o osobistych kontach inwestycyjnych z 3.07.2026, Dz.U. 2026 poz. 1098 (https://eli.gov.pl/api/acts/DU/2026/1098/text/T/D20261098L.pdf), odczyt 17–18.12.2026"
ZAOKR = ("Ordynacja podatkowa (Dz.U. 2026 poz. 622), art. 63 § 1: podstawy opodatkowania i podatki do pełnych złotych (poniżej 50 gr "
         "w dół, od 50 gr w górę), https://api.sejm.gov.pl/eli/acts/DU/2026/622/text.pdf; odczyt 23.12.2026")
# Portal kalkulatorów (adres tymczasowy, stan 18.12.2026). Sam adres, bez dopisków, w osobnej linijce: po zakupie
# domeny podmienia go animacje/tools/podmien_domene.py, a link do narzędzia to zawsze f"{PORTAL}/{ścieżka}".
PORTAL = "https://policzfinanse.pl"
PROFIL = "@michal_gorgolewski"
# narzędzie MCP → ścieżka kalkulatora na portalu (kalkulatory/public/sitemap.xml, stan 21.12.2026)
SCIEZKI_PORTALU = {
    "policz_oki_2027": "kalkulator-oki-2027",
    "sprawdz_aktywo_w_oki": "porownywarka-etf",
    "kolejnosc_kont_2027": "rentgen-2027",
    "porownaj_obligacje_skarbowe": "obligacje-skarbowe",
    "nadplata_kredytu_vs_etf": "nadplata-kredytu",
    "policz_rebalancing_bez_belki": "rebalancing",
    "wyciagnij_koszty_z_kid": "audytor-kid",
    "policz_zamiane_obligacji": "obligacje-skarbowe",
    "policz_emeryture_swr_pln": "emerytura-4-procent",
    "policz_ppk_zostac_czy_wypisac": "rentgen-2027",
    "refinansowanie_kredytu_pl": "refinansowanie-kredytu",
    "ppk_zostac_czy_zwrot_pl": "kalkulator-ppk",
    "osiemset_plus_18_lat_pl": "800-plus-do-18-lat",
    "koszt_czekania_start_pl": "koszt-czekania",
    "auto_nowe_vs_uzywane_pl": "nowe-czy-uzywane-auto",
    "pit38_fifo_pl": "pit-38-etf-fifo-dywidendy",
    "dywidenda_zagraniczna_wht_pl": "pit-38-etf-fifo-dywidendy",
    "cztery_piate_etatu_pl": "cztery-piate-etatu",
    "oplata_tfi_vs_etf_i_acc_dist_pl": "oplaty-ter",
    "kalkulator_uop_vs_jdg_2027": "kalkulator-uop-vs-jdg-2027",
    "luka_emerytalna_zus": "kalkulator-emerytura-zus-luka",
    "porownaj_etf_pl": "porownywarka-etf",
    "optymalizuj_kolejnosc_kont": "rentgen-2027",
    "zerwij_czy_trzymaj_obligacje": "zrywanie-obligacji-edo-tos-kiedy-sie-oplaca",
    "wynajem_vs_etf": "mieszkanie-na-wynajem-vs-edo-i-etf-polska",
    "sprawdz_fundusz_tfi": "audytor-tfi",
    "ceny_mieszkan_miasto": "ceny-mieszkan-17-miast",
    "policz_dywidendy_vs_etf": "dywidendy-czy-etf-akumulujacy",
    "policz_rsu_espp": "kalkulator-rsu-espp",
    "policz_leasing_co2_2027": "nowe-czy-uzywane-auto",
    "policz_luke_zus": "kalkulator-emerytura-zus-luka",
    "policz_koszt_auta_tco": "nowe-czy-uzywane-auto",
    "koszt_brokera_ike_ikze_oki": "porownywarka-brokerow",
    "ulga_na_powrot": "kalkulator-uop-vs-jdg-2027",
    "podatki_pensja_2027": "kalkulator-uop-vs-jdg-2027?tryb=mapa",
    "krach_historyczny_pln": "backtester-pln?tryb=krachy",
    "kolejnosc_zwrotow_emerytura": "bezpieczna-stopa-wyplat-polska?tryb=kolejnosc",
    "coast_fire_pl": "emerytura-4-procent?tryb=coast",
    "obligacje_drabina": "obligacje-skarbowe",
    "kolejnosc_wyplat_emerytura_60_90": "poduszka-gotowkowa-a-emerytura-sekwencja-stop",
    "prog_odwrocenia_porownania": "nadplata-kredytu",
    "majatek_netto_percentyl_nbp": "majatek-netto-polska",
    "polska_vs_ue_eurostat": "polska-vs-ue-finanse",
    "percentyl_zarobkow_gus": "zarobki-percentyl-gus",
    "powiat_finanse_gus": "mapa-polski-powiaty",
    "marza_bankow_nbp": "marza-bankow-nbp",
    "czy_dostales_podwyzke_gus": "czy-dostales-podwyzke",
    "koszt_godziny_zycia": "ile-godzin-pracy",
    "kula_sniezna_vs_lawina": "nadplata-kredytu",
    "koszty_tfi_oficjalne_kid": "raporty/koszty-tfi-2027",
    "jdg_vs_spolka_2027": "kalkulator-uop-vs-jdg-2027",
    "timing_vs_dca_pln": "badania/czekanie-na-krach-vs-dca",
}


def link_portalu(narzedzie: str) -> str:
    return f"Policz w przeglądarce: {PORTAL}/{SCIEZKI_PORTALU[narzedzie]}"


def _z_portalem(f):
    """Dokleja do odpowiedzi narzędzia stopkę z linkiem do właściwego kalkulatora (pole i ostatnia uwaga)."""
    import functools

    @functools.wraps(f)
    def opak(args: dict) -> dict:
        d = f(args)
        link = link_portalu(f.__name__)
        d["policz_w_przegladarce"] = link
        d.setdefault("zalozenia_i_uwagi", []).append(link)
        return d
    return opak


def _zwiezle(s: str, limit: int = 240) -> str:
    """Pierwsza część opisu źródła: do średnika, a gdy nadal długa, do ostatniego pełnego słowa przed limitem."""
    s = s.split(";")[0]
    return s if len(s) <= limit else s[:limit].rsplit(" ", 1)[0].rstrip(" ,(:")


def _odp(wynik, zrodla, uwagi=None, stan=STAN_DANYCH):
    d = {"wynik": wynik, "zrodlo": _zwiezle(zrodla[0]), "uwaga": UWAGA, "zrodla": zrodla, "stan_danych": stan, "klauzula": KLAUZULA,
         "serwer": f"finanse-pl-mcp {__version__}"}
    if uwagi:
        d["zalozenia_i_uwagi"] = uwagi
    return d


def zl_pelne(x: float) -> int:
    """Zaokrąglenie do pełnych złotych jak w art. 63 § 1 Ordynacji (0,50 zł w górę)."""
    import math
    return int(math.floor(x + 0.5 + 1e-9))


def _liczba(args, klucz, domyslna=None, minimum=None, maksimum=None):
    v = args.get(klucz)
    if v is None or v == "":
        v = domyslna
    if v is None:
        raise ValueError(f"brak parametru `{klucz}`")
    if isinstance(v, bool):
        raise ValueError(f"`{klucz}` musi być liczbą, nie true/false")
    try:
        v = float(v)
    except (TypeError, ValueError, OverflowError):
        raise ValueError(f"`{klucz}` musi być liczbą") from None
    if not math.isfinite(v):
        raise ValueError(f"`{klucz}` musi być skończoną liczbą (bez NaN i nieskończoności)")
    if minimum is not None and v < minimum:
        raise ValueError(f"`{klucz}` musi być ≥ {minimum}")
    if maksimum is not None and v > maksimum:
        raise ValueError(f"`{klucz}` musi być ≤ {maksimum}")
    return v


def _lista_liczb(args, klucz, domyslna, minimum=None, maksimum=None, calkowite=False):
    v = args.get(klucz)
    if v in (None, "", []):
        v = domyslna
    if not isinstance(v, list):
        raise ValueError(f"`{klucz}` to lista liczb, np. {domyslna}")
    out = [_liczba({klucz: x}, klucz, minimum=minimum, maksimum=maksimum) for x in v]
    return [int(x) for x in out] if calkowite else out


def _stopa(x: float) -> float:
    """Wszystkie stopy w wejściu narzędzi podaje się w procentach: 8 = 8%, 0,5 = 0,5%."""
    return x / 100.0


# ================================================================ 1. policz_oki_2027
@_z_portalem
def policz_oki_2027(args: dict) -> dict:
    grupy = {}
    zrodlo_sredniej = "podane średnie"
    dni = int(_liczba(args, "dni_roku", 365))
    if dni not in (365, 366):
        raise ValueError("`dni_roku` to 365 albo 366 (art. 23 ust. 2: liczba dni roku podatkowego)")
    wyceny = args.get("wyceny_dzienne")
    if wyceny not in (None, "", {}) and not isinstance(wyceny, dict):
        raise ValueError("`wyceny_dzienne` to obiekt {oszcz|inw|niekwal: {wyceny: [...], wplaty: [...], wyplaty: [...]}}")
    if wyceny:
        zrodlo_sredniej = "wyliczone z dziennych wycen (art. 23 ust. 2 i 4)"
        for g in oki.GRUPY:
            if g in wyceny:
                w = wyceny[g]
                if not isinstance(w, dict):
                    raise ValueError(f"`wyceny_dzienne.{g}` to obiekt {{wyceny, wplaty, wyplaty}}")
                w = {k: _lista_liczb(w, k, [], minimum=-1e12, maksimum=1e12) if w.get(k) is not None else None
                     for k in ("wyceny", "wplaty", "wyplaty")}
                grupy[g] = oki.srednia_wartosc(w.get("wyceny", []), w.get("wplaty"), w.get("wyplaty"), dzielnik=dni)
    for g, klucz in (("oszcz", "srednia_oki25"), ("inw", "srednia_oki100"), ("niekwal", "srednia_bez_zwolnienia")):
        if klucz in args and args[klucz] is not None:
            grupy[g] = grupy.get(g, 0.0) + _liczba(args, klucz, minimum=0)
    if not grupy:
        raise ValueError("podaj co najmniej jedną średnią: srednia_oki25, srednia_oki100, srednia_bez_zwolnienia "
                         "(albo wyceny_dzienne)")
    stopa_ref = _stopa(_liczba(args, "stopa_ref_nbp", 3.75, minimum=0, maksimum=100))
    t28 = oki.stawka(2028, stopa_ref)
    p27 = oki.podatek_oki(grupy, oki.STAWKA_2027)
    podstawa_zl = zl_pelne(p27["podstawa"])
    p28 = oki.podatek_oki(grupy, t28)
    wynik = {
        "srednie": {"limit 25 tys. zł": grupy.get("oszcz", 0.0), "limit 100 tys. zł": grupy.get("inw", 0.0),
                    "bez zwolnienia": grupy.get("niekwal", 0.0)},
        "sposob_sredniej": zrodlo_sredniej, "dzielnik_dni": dni,
        "zwolnione": {"limit 25 tys. zł": p27["zwolnione_oszcz"], "limit 100 tys. zł": p27["zwolnione_inw"],
                      "razem": p27["zwolnione_oszcz"] + p27["zwolnione_inw"]},
        "podstawa_zl": podstawa_zl,
        "podatek_2027": {"stawka": oki.STAWKA_2027, "dokladnie": p27["podatek"],
                         "do_zaplaty_zl": zl_pelne(podstawa_zl * oki.STAWKA_2027),
                         "artykul": "art. 43 (0,85% w 2027), art. 26 (zwolnienia), art. 23 (średnia)"},
        "podatek_2028_plus": {"stawka": t28, "stopa_ref_nbp_zalozona": stopa_ref,
                              "dokladnie": p28["podatek"], "do_zaplaty_zl": zl_pelne(podstawa_zl * t28),
                              "artykul": "art. 25 ust. 1: 19% stopy referencyjnej NBP z 31.10 roku poprzedniego, "
                                         "zaokrąglone w dół do 0,01 pp, min. 0,1%"},
        "prog_oplacalnosci_nadwyzki_vs_belka_19": {
            "opis": "Stopa zwrotu, od której pieniądze PONAD limit (albo w koszyku bez zwolnienia) dają na OKI więcej niż na "
                    "zwykłym koncie z Belką 19%.",
            "lokata_obligacje_odsetki_co_rok": {"2027 (0,85%)": oki.prog_coroczna_belka(oki.STAWKA_2027),
                                                "2028+": oki.prog_coroczna_belka(t28)},
            "etf_akumulujacy_10_lat": {"0,85%": oki.prog_akum(10, oki.STAWKA_2027), "2028+": oki.prog_akum(10, t28)},
            "etf_akumulujacy_20_lat": {"0,85%": oki.prog_akum(20, oki.STAWKA_2027), "2028+": oki.prog_akum(20, t28)},
        },
    }
    uwagi = ["Kolejność zwolnień (art. 26): najpierw koszyk do 25 000 zł, potem koszyk do 100 000 zł minus to, co "
             "zużył pierwszy. Limity się nie sumują: razem max 100 000 zł.",
             "Średnia (art. 23 ust. 2 i 4): (suma dziennych wycen + suma min(wpłaty, wypłaty) z każdego dnia) / 365 "
             "albo 366. Zwykła wpłata jest już w wycenie i nie liczy się drugi raz.",
             "Średnie ze wszystkich OKI podatnika sumuje się (art. 23 ust. 1).",
             "Podatek liczy się od wartości aktywów, nie od zysku, więc należy się także za rok zakończony stratą.",
             "Stopa NBP z 31.10.2027 i dalej jest nieznana: 2028+ to ZAŁOŻENIE (domyślnie 3,75%, stan z 31.10.2026).",
             "Próg ETF akumulującego: model ze stałą stopą i Belką raz przy sprzedaży; None = zwykłe konto wygrywa "
             "przy każdej stopie 0–100%."]
    return _odp(wynik, [USTAWA, oki.ZRODLA_OKI["NBP-REF"], ZAOKR, "Ustawa o PIT, art. 30a ust. 1: Belka 19%"], uwagi)


# ================================================================ 2. sprawdz_aktywo_w_oki
@_z_portalem
def sprawdz_aktywo_w_oki(args: dict) -> dict:
    nazwa = str(args.get("aktywo", "")).strip()
    if not nazwa:
        raise ValueError("podaj `aktywo`, np. VWCE, BETA ETF WIG20TR, EDO, gotówka u brokera")
    w = aktywa.sprawdz(nazwa)
    return _odp(w, [aktywa.ZRODLO_USTAWA, aktywa.ZRODLO_AGIO],
                ["Koszyk ustala instytucja prowadząca OKI (art. 23 ust. 3). Przy funduszach decyduje zapis o 70% "
                 "aktywów kwalifikowanych w statucie (art. 26 ust. 1 pkt 2 lit. b i ust. 4).",
                 "Zasady ogólne:"] + aktywa.ZASADY)


# ================================================================ 3. kolejnosc_kont_2027
@_z_portalem
def kolejnosc_kont_2027(args: dict) -> dict:
    kwota = _liczba(args, "kwota", minimum=0)
    pit = _stopa(_liczba(args, "prog_pit", 12))
    if round(pit, 4) not in (0.12, 0.32):
        raise ValueError("`prog_pit` to 12 albo 32 (%)")
    r = _stopa(_liczba(args, "stopa_zwrotu", 8, minimum=-50, maksimum=100))
    wariant = str(args.get("stawka_od_2028", "0,85%"))
    lata_lista = _lista_liczb(args, "lata", [10, 20], calkowite=True)
    wynik = {"kwota": kwota, "prog_pit": pit, "stopa_zwrotu": r, "stawka_od_2028": wariant, "horyzonty": {}}
    for n in lata_lista:
        n = int(n)
        if not 1 <= n <= 60:
            raise ValueError("lata 1–60")
        st = [oki.STAWKA_2027] * n if wariant.startswith("0,85") or wariant.startswith("0.85") else oki.stawki(n)
        wszystkie = {nazwa: oki.strategia(kwota, r, n, kol, pit, st)["razem"] for nazwa, kol in oki.STRATEGIE.items()}
        opt = oki.strategia(kwota, r, n, ("ikze", "ike", "oki", "zwykle"), pit, st)
        wynik["horyzonty"][f"{n} lat"] = {
            "wszystko_na_OKI": wszystkie["wszystko na OKI"],
            "IKZE_IKE_OKI_zwykle": opt["razem"],
            "roznica_optymalna_minus_wszystko_na_OKI": opt["razem"] - wszystkie["wszystko na OKI"],
            "czesci_optymalnej": opt["czesci"],
            "wszystkie_strategie": wszystkie,
            "najwyzsza_kwota_na_koncu": max(wszystkie, key=wszystkie.get),
        }
    uwagi = [f"Kolejność: IKZE (limit 2027: {oki.LIMIT_IKZE_2027:,.2f} zł) → IKE ({oki.LIMIT_IKE_2027:,.0f} zł) → "
             f"OKI (do {oki.LIMIT_LACZNY:,.0f} zł aktywów kwalifikowanych) → zwykłe konto.".replace(",", " "),
             "Kapitał wpłacony raz, na początku 2027; limity IKE/IKZE tylko z 2027 r. (bez kolejnych lat wpłat).",
             "IKZE: zwrot PIT (prog_pit × wpłata) po roku; wypłata po 65 r.ż. z 10% podatku. IKE: wypłata bez "
             "podatku po spełnieniu warunków wieku na końcu horyzontu (ZAŁOŻENIE).",
             "OKI: aktywa kwalifikowane (koszyk z limitem 100 tys. zł) o tej samej stopie; zwykłe konto: ETF akumulujący, Belka 19% "
             "raz na końcu.",
             "Stawka od 2028: '0,85%' = stale jak w 2027 (domyślne, ostrożne); '0,71%' = 19% × 3,75% po zaokrągleniu "
             "w dół (art. 25 ust. 1), przy stopie NBP bez zmian (ZAŁOŻENIE).",
             "Stała stopa zwrotu to założenie porównania, nie prognoza."]
    return _odp(wynik, [USTAWA, oki.ZRODLA_OKI["MP-IKE"], oki.ZRODLA_OKI["MP-IKZE"],
                        "Skala PIT 12%/32%, 10% od wypłaty z IKZE (ustawa o PIT, art. 30 ust. 1 pkt 14)"], uwagi)


# ================================================================ 4. porownaj_obligacje_skarbowe
@_z_portalem
def porownaj_obligacje_skarbowe(args: dict) -> dict:
    kwota = _liczba(args, "kwota", minimum=100)
    if "horyzont_miesiace" in args and args["horyzont_miesiace"] is not None:
        mies = int(_liczba(args, "horyzont_miesiace", minimum=1, maksimum=600))
    else:
        mies = int(round(_liczba(args, "horyzont_lata", 1, minimum=0.25, maksimum=50) * 12))
    infl = _stopa(_liczba(args, "inflacja", 3, minimum=-20, maksimum=100))
    lok = args.get("lokata")
    lok = _stopa(_liczba(args, "lokata", minimum=-10, maksimum=100)) if lok not in (None, "") else None
    stopa_ref = _stopa(_liczba(args, "stopa_ref_nbp", 3.75, minimum=0, maksimum=100))
    zwykle = obligacje.ranking(kwota, mies, infl, "zwykle", lok, stopa_ref)
    pozostale = {k: {x["kod"]: x for x in obligacje.ranking(kwota, mies, infl, k, lok, stopa_ref)} for k in ("oki", "ike")}
    tabela = []
    for x in zwykle:
        o = pozostale["oki"][x["kod"]]
        i = pozostale["ike"][x["kod"]]
        tabela.append({
            "kod": x["kod"], "nazwa": x["nazwa"], "tylko_800_plus": x["tylko_800_plus"],
            "przedterminowy_wykup": x["przedterminowo"], "oplaty_wykupu": x["oplaty_wykupu"],
            "zwykle_konto_po_Belce": x["koniec"], "podatek_Belki": x["podatek"],
            "OKI_25": o["koniec"], "podatek_OKI": o["podatek"], "IKE": i["koniec"],
            "srednio_rocznie_zwykle": x["rocznie"], "realnie_zwykle_dzisiejsze_zl": x["realnie"],
        })
    oferta = [{"kod": o["kod"], "okres_mies": o["miesiecy"], "oprocentowanie_1_okres": o["pierwsza"],
               "marza": o["marza"], "typ": o["typ"], "oplata_za_wczesniejszy_wykup_zl": o["oplata"],
               "url": o["url"]} for o in obligacje.OBLIGACJE]
    wynik = {"kwota": kwota, "horyzont_miesiace": mies, "inflacja_zalozona": infl, "lokata": lok,
             "stawka_OKI": {"2027": obligacje.stawka_oki(0), "2028+": obligacje.stawka_oki(1, stopa_ref),
                            "stopa_ref_nbp_zalozona": stopa_ref},
             "ranking_zwykle_konto": tabela, "oferta_mf": oferta, "miesiac_oferty": obligacje.OFERTA["miesiac"]}
    uwagi = ["Kwota dzielona na pełne obligacje po 100 zł; reszta zostaje w gotówce bez odsetek.",
             "Po wykupie w terminie pieniądze idą w nową serię na tych samych warunkach (ZAŁOŻENIE).",
             f"ROR i DOR: stopa z oferty obowiązuje tylko w 1. miesiącu, od 2. miesiąca stopa referencyjna NBP (tu {100 * stopa_ref:.2f}%, ZAŁOŻENIE: bez zmian) + marża.",
             "Odsetki z jednej obligacji zaokrąglone do grosza, jak w listach emisyjnych. Przy wykupie w trakcie okresu odsetki liczymy z pełnych miesięcy, "
             "a list emisyjny z dni: różnica to najwyżej kilka groszy na obligacji.",
             "Indeksowane (COI, EDO, ROS, ROD): od 2. roku max(inflacja, 0) + marża; inflacja = Twoja prognoza, stała.",
             "Opłata za wcześniejszy wykup: TOS/EDO/ROS/ROD najwyżej do wysokości odsetek; COI w 1. roku do wysokości "
             "odsetek, potem pełna; ROR/DOR w 2. i dalszych miesiącach pełna (także z kapitału); OTS bez opłaty i bez "
             "odsetek. Na IKE też ją odejmujemy, ale przy wypłacie z IKE (nie przy zwrocie) emitent jej nie pobiera.",
             "OKI: zwolnienie do 25 000 zł średniej (art. 26 ust. 1 pkt 1 lit. b), nadwyżka 0,85% w 2027 r. "
             "(art. 43), od 2028 r. 19% stopy ref. NBP z 31.10, w dół do 0,01 pp (art. 25 ust. 1; stopa to ZAŁOŻENIE, "
             "domyślnie 3,75% → 0,71%). Horyzont liczony od początku 2027 r. Średnia przybliżona wartością na koniec roku, podatek płacony z innych pieniędzy. IKE: bez podatku po spełnieniu "
             "warunków wieku.",
             "ROS i ROD kupią tylko osoby uprawnione do 800+."]
    return _odp(wynik, [obligacje.OFERTA["zrodlo"] + f" (oferta {obligacje.OFERTA['miesiac']})", USTAWA,
                        "Ustawa o PIT, art. 30a ust. 1: Belka 19%"], uwagi)


# ================================================================ 5. nadplata_kredytu_vs_etf
@_z_portalem
def nadplata_kredytu_vs_etf(args: dict) -> dict:
    kap = _liczba(args, "saldo_kredytu", minimum=1)
    r = _stopa(_liczba(args, "oprocentowanie", minimum=0, maksimum=50))
    n = int(round(_liczba(args, "lata_do_konca", minimum=1, maksimum=40) * 12))
    e = _liczba(args, "nadwyzka_miesieczna", minimum=0)
    s = _stopa(_liczba(args, "stopa_etf", 8, minimum=-50, maksimum=100))
    pod = str(args.get("podatek_etf", "koniec"))
    if pod not in ("koniec", "co_miesiac", "ike"):
        raise ValueError("`podatek_etf`: koniec | co_miesiac | ike")
    bez = kredyt.symuluj(kap, r, n)
    okres = kredyt.symuluj(kap, r, n, nadplata_mies=e, tryb="okres")
    rata = kredyt.symuluj(kap, r, n, nadplata_mies=e, tryb="rata")
    porown = kredyt.nadplata_czy_etf(kap, r, n, e, s, pod)
    prog_wzor = kredyt.prog_belka_wzor(r)
    prog_num = kredyt.prog_numeryczny(kap, r, n, e, pod) if e > 0 else None
    wynik = {
        "rata_obecna": bez["rata_poczatkowa"],
        "bez_nadplaty": {"odsetki": bez["odsetki"], "miesiace": bez["miesiace"]},
        "skrocenie_okresu": {"odsetki": okres["odsetki"], "miesiace": okres["miesiace"],
                             "krocej_o_miesiecy": bez["miesiace"] - okres["miesiace"],
                             "oszczednosc_odsetek": bez["odsetki"] - okres["odsetki"]},
        "nizsza_rata": {"odsetki": rata["odsetki"], "rata_po_roku": rata["rata_po_roku"],
                        "oszczednosc_odsetek": bez["odsetki"] - rata["odsetki"]},
        "majatek_po_okresie_kredytu": {"nadplata_potem_ETF": porown["nadplata"], "rata_i_ETF": porown["etf"],
                                       "wygrywa": "nadpłata" if porown["nadplata"] >= porown["etf"] else "ETF",
                                       "roznica": porown["etf"] - porown["nadplata"]},
        "prog_zwrotu_ETF": {"wzor_oprocentowanie_przez_0_81": prog_wzor,
                            "numerycznie_dla_Twojego_wariantu_podatku": prog_num},
    }
    uwagi = ["Oprocentowanie kredytu i stopa ETF w tej samej konwencji: nominalna roczna, kapitalizacja miesięczna; "
             "tylko wtedy próg r / 0,81 jest równością co do grosza (dla Belki płaconej na bieżąco).",
             "Przy Belce płaconej raz przy sprzedaży (podatek_etf='koniec') próg jest niższy niż wzór.",
             "Oprocentowanie stałe przez cały okres, bez prowizji za nadpłatę, ubezpieczeń i opłat (ZAŁOŻENIE).",
             "Obie strategie mają ten sam budżet: rata + nadwyżka co miesiąc; po spłacie nadpłacanego kredytu cały "
             "budżet idzie do ETF.", "Stała stopa ETF to założenie, nie prognoza; ETF ma ryzyko, nadpłata nie."]
    return _odp(wynik, ["Wzór annuitetowy; Belka 19% (ustawa o PIT, art. 30a ust. 1)",
                        oki.ZRODLA_OKI["MP-IKE"]], uwagi)


# ================================================================ 6. policz_rebalancing_bez_belki
@_z_portalem
def policz_rebalancing_bez_belki(args: dict) -> dict:
    sklad = args.get("portfel") or []
    if not isinstance(sklad, list) or not sklad:
        raise ValueError("`portfel`: lista {nazwa, wartosc, waga_docelowa}")
    if not all(isinstance(x, dict) for x in sklad):
        raise ValueError("`portfel`: każdy składnik to obiekt {nazwa, wartosc, waga_docelowa}")
    norm = [{"nazwa": str(x.get("nazwa", f"składnik {i + 1}")),
             "wartosc": _liczba(x, "wartosc", 0, minimum=0, maksimum=1e12),
             "waga": _liczba({"waga_docelowa": x.get("waga_docelowa", x.get("waga"))}, "waga_docelowa", 0,
                             minimum=0, maksimum=100)} for i, x in enumerate(sklad)]
    d = _liczba(args, "doplata", minimum=0)
    w = rebalancing.rebalancing(norm, d)
    wiersze = [{"nazwa": x["nazwa"], "wartosc_przed": x["wartosc"], "wplac_zl": w["wplaty"][i],
                "wartosc_po": x["wartosc"] + w["wplaty"][i], "waga_docelowa": w["wagi_docelowe"][i],
                "udzial_przed": w["udzial_przed"][i], "udzial_po": w["udzial_po"][i],
                "pelny_rebalancing_ze_sprzedaza_zl": w["pelny_rebalancing_ze_sprzedaza"][i]}
               for i, x in enumerate(norm)]
    wynik = {"doplata_zl": sum(w["wplaty"]), "plan": wiersze,
             "max_odchylenie_pp_przed": w["max_odchylenie_przed"] * 100,
             "max_odchylenie_pp_po": w["max_odchylenie_po"] * 100,
             "brakuje_do_pelnego_wyrownania_bez_sprzedazy_zl": w["brakuje_do_pelnego_wyrownania"]}
    uwagi = ["Nic nie jest sprzedawane, więc nie powstaje dochód do opodatkowania Belką (19% płaci się od zysku przy "
             "sprzedaży, ustawa o PIT art. 30a/30b).",
             "Algorytm „napełniania wodą”: dopłata trafia najpierw do najbardziej niedoważonych składników, aż dojdą do "
             "wspólnego poziomu; kwoty w pełnych złotych, suma = dopłata (metoda największych reszt).",
             "Wagi w dowolnych jednostkach (np. 60/40 albo 0,6/0,4) – normalizowane do 100%.",
             "Prowizje maklerskie i minimalne kwoty zleceń pominięte."]
    return _odp(wynik, ["Kalkulator rebalancingu na policzfinanse.pl (ten sam wzór)"], uwagi)


# ================================================================ 7. wyciagnij_koszty_z_kid
@_z_portalem
def wyciagnij_koszty_z_kid(args: dict) -> dict:
    tekst = args.get("tekst")
    sciezka = args.get("sciezka_pdf")
    if not tekst and not sciezka:
        raise ValueError("podaj `tekst` KID albo `sciezka_pdf` do lokalnego pliku")
    if sciezka and not tekst:
        tekst = kid.tekst_z_pdf(str(sciezka))
    ex = kid.wyciagnij(str(tekst))
    v = ex["wartosci"]
    if "oplata_roczna" in args and args["oplata_roczna"] is not None:
        v["koszty_biezace"] = _stopa(_liczba(args, "oplata_roczna", minimum=0, maksimum=50))
    if "koszty_biezace" not in v:
        return _odp({"znaleziono": v, "dowody": ex["dowody"], "blad": "Nie znalazłem kosztów bieżących w tekście. "
                     "Podaj `oplata_roczna` ręcznie albo wklej sekcję „Jakie są koszty?” z KID."},
                    ["Rozporządzenie delegowane Komisji (UE) 2017/653 (format KID PRIIP)"])
    roczne = v["koszty_biezace"] + v.get("koszty_transakcji", 0.0) + v.get("oplaty_za_wyniki", 0.0)
    wej = v.get("koszty_wejscia", 0.0)
    stopa = _stopa(_liczba(args, "stopa_zwrotu", 8, minimum=-50, maksimum=100))
    kwota = _liczba(args, "kwota", 10_000, minimum=0, maksimum=1e10)
    wm = args.get("wplata_miesieczna")
    wm = _liczba(args, "wplata_miesieczna", minimum=0, maksimum=1e9) if wm not in (None, "") else None
    lata = {}
    for n in (10, 20):
        jd = kid.koszt_jednorazowo(kwota, n, stopa, roczne, wej)
        pozycja = {"jednorazowo": {"kwota": kwota, "fundusz": jd["fundusz"], "etf_0_07": jd["etf_0_07"],
                                   "zjada_zl": jd["roznica"]}}
        if wm:
            ms = kid.koszt_mies(float(wm), n, stopa, roczne, wej)
            pozycja["co_miesiac"] = {"wplata": float(wm), "fundusz": ms["fundusz"], "etf_0_07": ms["etf_0_07"],
                                     "zjada_zl": ms["roznica"]}
        lata[f"{n} lat"] = pozycja
    wynik = {"wyciagniete": v, "dowody_z_tekstu": ex["dowody"], "koszt_roczny_liczony": roczne,
             "koszt_wejscia_liczony": wej, "stopa_zwrotu_brutto": stopa, "porownanie_z_ETF_0_07": lata}
    uwagi = ["Koszt roczny = opłaty za zarządzanie + koszty transakcji + opłaty za wyniki (jeśli są w KID).",
             "Opłata pobierana co miesiąc: wartość × (1 − opłata)^(1/12); wzrost (1 + stopa)^(1/12). Koszt wejścia "
             "potrąca się z wpłaty.", "Punkt odniesienia: tani ETF z opłatą 0,07% rocznie (założenie porównania).",
             "Ekstraktor czyta tekst lokalnie (regex); sprawdź `dowody_z_tekstu`, czy procent pochodzi z właściwego "
             "wiersza. Skany bez warstwy tekstu nie zadziałają."]
    return _odp(wynik, ["Rozporządzenie delegowane Komisji (UE) 2017/653 (format KID PRIIP)",
                        "Wzór kosztu: audytor KID na policzfinanse.pl"], uwagi)


# ================================================================ 8. policz_zamiane_obligacji
@_z_portalem
def policz_zamiane_obligacji(args: dict) -> dict:
    stara = dict(obligacje.obligacja(str(args.get("stara_kod", ""))))
    nowa = obligacje.obligacja(str(args.get("nowa_kod") or stara["kod"]))
    if args.get("sztuk") not in (None, ""):
        n = int(_liczba(args, "sztuk", minimum=1))
    else:
        n = int(math.floor(_liczba(args, "kwota_nominalna", minimum=100) / 100))
    k0 = int(_liczba(args, "miesiace_od_zakupu", minimum=0, maksimum=stara["miesiecy"]))
    if k0 >= stara["miesiecy"]:
        raise ValueError(f"{stara['kod']} ma {stara['miesiecy']} mies.: po wykupie to zamiana w terminie (cena "
                         f"zamiany zwykle {zamiana.CENA_ZAMIANY:.2f} zł), nie zerwanie")
    stopy = args.get("oprocentowanie_okresow")
    if stopy in (None, "", []):
        stopy = [stara["pierwsza"] * 100]
    if not isinstance(stopy, list):
        stopy = [stopy]
    try:
        stopy = [_stopa(_liczba({"x": x}, "x", minimum=-50, maksimum=100)) for x in stopy]
    except ValueError:
        raise ValueError("`oprocentowanie_okresow`: lista liczb w %, np. [6.8, 5.5]") from None
    potrzeba = 1 if stara["okresMies"] != 12 else k0 // 12 + 1
    if len(stopy) < potrzeba:
        raise ValueError(f"podaj oprocentowanie każdego rozpoczętego okresu: {potrzeba} (rok 1 … rok {potrzeba}), "
                         f"masz {len(stopy)}; znajdziesz je w tabeli odsetkowej swojej serii na obligacjeskarbowe.pl")
    if args.get("marza_starej") not in (None, ""):
        stara["marza"] = _stopa(_liczba(args, "marza_starej", minimum=0, maksimum=10))
    oplata_starej = None
    if args.get("oplata_wykupu_starej_zl") not in (None, ""):
        oplata_starej = _liczba(args, "oplata_wykupu_starej_zl", minimum=0, maksimum=10)
    infl = _stopa(_liczba(args, "inflacja", 3, minimum=-20, maksimum=100))
    konto = str(args.get("konto", "zwykle"))
    if konto not in ("zwykle", "ike"):
        raise ValueError("`konto`: zwykle | ike")
    hor = args.get("horyzont_miesiace")
    hor = int(_liczba(args, "horyzont_miesiace", minimum=1, maksimum=1200)) if hor not in (None, "") else None
    ref = _stopa(_liczba(args, "stopa_ref_nbp", 3.75, minimum=0, maksimum=100))
    w = zamiana.porownaj(stara, k0, n, stopy, nowa, infl, konto, hor, oplata_starej, ref)
    wynik = {"stara": {"kod": stara["kod"], "sztuk": n, "miesiace_od_zakupu": k0,
                       "oprocentowanie_okresow": stopy, "marza_dalej": stara["marza"],
                       "oplata_za_wykup_zl_szt": stara["oplata"] if oplata_starej is None else oplata_starej},
             "nowa": {"kod": nowa["kod"], "oprocentowanie_1_okres": nowa["pierwsza"], "marza": nowa["marza"],
                      "oplata_za_wykup_zl_szt": nowa["oplata"], "oferta": obligacje.OFERTA["miesiac"]},
             "inflacja_zalozona": infl, "konto": konto, **w}
    uwagi = ["Zerwanie = przedterminowy wykup starej serii z opłatą i Belką, potem zakup nowej po 100 zł. Zamiana po "
             f"cenie {zamiana.CENA_ZAMIANY:.2f} zł jest możliwa tylko przy wykupie w terminie (obligacjeskarbowe.pl, "
             "strona EDO, odczyt 18.12.2026: „zazwyczaj wynosi 99,90 zł”).",
             "Przy wykupie w trakcie okresu odsetki liczymy z pełnych miesięcy, a list emisyjny z dni: różnica to najwyżej kilka groszy na obligacji.",
             "Obie ścieżki wycenione na gotówkę: ile dostajesz, gdy w danym miesiącu wszystko wykupisz (nowa seria "
             "przed terminem też płaci opłatę i Belkę). Kupony po drodze leżą w gotówce bez odsetek.",
             "break_even_miesiac: pierwszy miesiąc, od którego zamiana wygrywa aż do końca horyzontu; None = do końca "
             "horyzontu trzymanie starej daje więcej.",
             "Starsze serie mają inne marże i opłaty niż bieżąca oferta: podaj `marza_starej` i "
             "`oplata_wykupu_starej_zl` z listu emisyjnego swojej serii, inaczej narzędzie przyjmie wartości z "
             "bieżącej oferty (ZAŁOŻENIE).",
             "Inflacja = Twoja prognoza, stała; ROR/DOR od następnego miesiąca: stopa NBP + marża, bez zmian (ZAŁOŻENIE).",
             "Belka 19% bez zaokrągleń do grosza (MF zaokrągla podatek; różnica w groszach)."]
    return _odp(wynik, [obligacje.OFERTA["zrodlo"] + f" (oferta {obligacje.OFERTA['miesiac']})",
                        "Zasady przedterminowego wykupu i zamiany: listy emisyjne MF na obligacjeskarbowe.pl "
                        "(przykład 101,75 zł ze strony EDO, odczyt 18.12.2026)",
                        "Ustawa o PIT, art. 30a ust. 1: Belka 19%"], uwagi)


# ================================================================ 9. policz_emeryture_swr_pln
@_z_portalem
def policz_emeryture_swr_pln(args: dict) -> dict:
    wyplata = _liczba(args, "wyplata_netto_mies", minimum=0)
    zus = _liczba(args, "zus_mies", 0, minimum=0)
    stopa = _stopa(_liczba(args, "stopa_wyplaty", 4, minimum=0.5, maksimum=15))
    portfel = str(args.get("portfel", "60/40"))
    if portfel not in emerytura.PORTFELE:
        raise ValueError(f"`portfel`: {' | '.join(emerytura.PORTFELE)}")
    konto = str(args.get("konto", "ike"))
    if konto not in ("ike", "zwykle"):
        raise ValueError("`konto`: ike | zwykle")
    kap = _liczba(args, "kapital_teraz", 0, minimum=0)
    wpl = _liczba(args, "wplata_mies", 0, minimum=0)
    zr = _stopa(_liczba(args, "zwrot_realny", 5, minimum=-5, maksimum=15))
    e = emerytura.emerytura(wyplata, zus, stopa, konto, kap, wpl, zr)
    mies = e["miesiecy_do_celu"]
    przezyw = {}
    for nazwa, waga in emerytura.PORTFELE.items():
        o = emerytura.okna30(waga, stopa)
        sm = emerytura.safemax(waga)
        przezyw[nazwa] = {"przetrwalo_okien": o["okien"] - o["porazek"], "okien": o["okien"],
                          "sukces": o["sukces"], "lata_startu_porazek": o["lata_porazek"],
                          "najgorszy_start": o["najgorszy_start"],
                          "najgorszy_koniec_na_100_zl": o["najgorszy_koniec"] * 100,
                          "SAFEMAX": sm["stopa"], "SAFEMAX_rok_startu": sm["rok_startu"],
                          "kapital_przy_SAFEMAX": 12 * e["z_portfela_brutto"] / sm["stopa"]}
    tabela_stop = {}
    for s in (0.03, 0.035, 0.04, 0.05):
        o = emerytura.okna30(emerytura.PORTFELE[portfel], s)
        tabela_stop[f"{s * 100:.1f}%".replace(".", ",")] = {
            "sukces": o["sukces"], "porazek": o["porazek"], "kapital": 12 * e["z_portfela_brutto"] / s}
    wynik = {"z_portfela_na_reke_mies": e["z_portfela"], "z_portfela_przed_Belka_mies": e["z_portfela_brutto"],
             "udzial_zysku_w_wyplacie": e["udzial_zysku"], "stopa_wyplaty": stopa, "portfel": portfel,
             "konto": konto, "kapital_potrzebny": e["kapital_cel"],
             "miesiecy_do_celu": mies, "lat_do_celu": None if mies is None else round(mies / 12, 2),
             "wplacisz_do_celu": e["wplaty_do_celu"] if mies is not None else None,
             "przezywalnosc_30_lat_USA_1928_2025": przezyw,
             f"stopy_dla_portfela_{portfel}": tabela_stop}
    uwagi = ["Kwoty realnie (dzisiejsze złote). Wypłata = stopa × kapitał na starcie, co roku tyle samo realnie, "
             "pobierana na początku roku; rebalancing raz w roku; bez opłat i prowizji.",
             "Kapitał = 12 × (wypłata na rękę − ZUS) ÷ stopa. Zwykłe konto: Belka 19% od zysku w każdej wypłacie, "
             "udział zysku = 1 − wpłaty ÷ kapitał w dniu startu (metoda średniego kosztu, przybliżenie). IKE: bez "
             "podatku po 60. r.ż., limit wpłat (2027: 30 099 zł) nie jest pilnowany.",
             "Przeżywalność: 69 okien 30-letnich ze startem 1928–1996, USA (S&P 500 z dywidendami + „EDO” = "
             "inflacja USA z roku poprzedniego + 2 pp). „EDO” w USA to model polskiej obligacji, nie historia.",
             "SAFEMAX (Bengen): najwyższa stopa, która przetrwała każde okno. Historia USA nie jest prognozą dla Polski: "
             "pełnych 30-letnich okien w PLN nie ma (dane 2002–2025).",
             "Lata do celu: wpłata na koniec miesiąca, stały zwrot realny (ZAŁOŻENIE); None = nie w 60 lat."]
    return _odp(wynik, emerytura.ZRODLA_DANYCH + [
        "Model: kalkulator #13 „Emerytura i reguła 3–4% w PLN” (src/math/emerytura.ts), port 1:1 z "
        "ben_nick_pelny_pln.py; Bengen (1994) SAFEMAX, Trinity Study (1998)",
        "Ustawa o PIT, art. 30a ust. 1: Belka 19%"], uwagi)


# ================================================================ 10. policz_ppk_zostac_czy_wypisac
@_z_portalem
def policz_ppk_zostac_czy_wypisac(args: dict) -> dict:
    pensja = _liczba(args, "pensja_brutto", minimum=1)
    lat = int(_liczba(args, "horyzont_lat", 20, minimum=1, maksimum=50))
    wp = _stopa(_liczba(args, "wplata_pracownika", 2, minimum=0.5, maksimum=4))
    wf = _stopa(_liczba(args, "wplata_pracodawcy", 1.5, minimum=1.5, maksimum=4))
    st = _stopa(_liczba(args, "stopa_zwrotu", 5, minimum=-20, maksimum=30))
    op = _stopa(_liczba(args, "oplata_roczna", 0.5, minimum=0, maksimum=0.6))
    pit = _stopa(_liczba(args, "prog_pit", 12))
    if round(pit, 4) not in (0.12, 0.32):
        raise ValueError("`prog_pit` to 12 albo 32 (%)")
    minim = _liczba(args, "minimalne_wynagrodzenie", ppk.MINIMALNE_2027, minimum=1000)
    alt_st = args.get("alternatywa_stopa")
    alt_st = _stopa(_liczba(args, "alternatywa_stopa", minimum=-20, maksimum=30)) if alt_st not in (None, "") else None
    alt_op = _stopa(_liczba(args, "alternatywa_oplata", 0.1, minimum=0, maksimum=5))
    alt_k = str(args.get("alternatywa_konto", "zwykle"))
    if alt_k not in ("zwykle", "ike"):
        raise ValueError("`alternatywa_konto`: zwykle | ike")
    w = ppk.symuluj(pensja, lat, wp, wf, st, op, pit, minim, alt_st, alt_op, alt_k)
    warianty = {"zostac_do_60": w["zostac_do_60"]["do_reki"], "zwrot_przed_60": w["zostac_zwrot_przed_60"]["do_reki"],
                "wypisac": w["wypisac_i_inwestowac_samemu"]["do_reki"]}
    wynik = {"pensja_brutto": pensja, "horyzont_lat": lat, "wplata_pracownika": wp, "wplata_pracodawcy": wf,
             "stopa_zwrotu": st, "oplata_roczna": op, "prog_pit": pit, "minimalne_wynagrodzenie": minim, **w,
             "ranking_do_reki": sorted(warianty, key=warianty.get, reverse=True),
             "przewaga_zostania_do_60_nad_wypisaniem": warianty["zostac_do_60"] - warianty["wypisac"],
             "przewaga_zwrotu_nad_wypisaniem": warianty["zwrot_przed_60"] - warianty["wypisac"]}
    wiek = args.get("wiek")
    wiek = int(_liczba(args, "wiek", minimum=18, maksimum=100)) if wiek not in (None, "") else None
    wynik["autozapis_2027"] = ppk.autozapis(wiek)
    uwagi = ["Wpłaty: pracownik 2% (art. 27 ust. 1), pracodawca 1,5% (art. 26 ust. 1) brutto co miesiąc; wpłata "
             "pracodawcy jest Twoim przychodem, więc płacisz od niej PIT z pensji netto. Twoje własne pieniądze = "
             "Twoja wpłata + ten PIT.",
             "Wpłata powitalna 250 zł po 3 miesiącach (art. 31); dopłata roczna 240 zł za rok, w którym wpłaty ≥ "
             "3,5% × 6 × minimalne wynagrodzenie (art. 32; przy obniżonej wpłacie 25% tej kwoty), wpływa do 15.04 "
             "roku następnego: liczymy tylko dopłaty, które wpłyną w horyzoncie.",
             "Do 60. r.ż.: wypłata 25% jednorazowo i 75% w co najmniej 120 ratach bez podatku (art. 99; przy mniejszej "
             "liczbie rat podatek z art. 30a ust. 1 pkt 11b ustawy o PIT). Zakładamy, że koniec horyzontu = 60 lat.",
             "Zwrot przed 60. r.ż. (art. 105 ust. 2): 30% środków z wpłat pracodawcy idzie do ZUS (składka emerytalna, "
             "nie do ręki), dopłaty państwa wracają do Funduszu Pracy, od zysku z reszty Belka 19%.",
             "Wypisanie: co miesiąc inwestujesz to, co zostaje Ci w kieszeni (Twoja wpłata + niezapłacony PIT), "
             "z tą samą stopą (albo `alternatywa_stopa`) i opłatą `alternatywa_oplata`; zwykłe konto: Belka 19% na "
             "końcu, IKE: bez podatku (ZAŁOŻENIE: warunki IKE spełnione).",
             "Pensja i minimalne wynagrodzenie stałe w całym horyzoncie, stała stopa zwrotu, opłata za zarządzanie "
             "w PPK domyślnie maksymalna 0,5% (art. 49 ust. 1). To założenia porównania, nie prognoza.",
             "Pracodawca może dokładać wpłatę dodatkową do 2,5% (art. 26 ust. 2): wpisz ją w `wplata_pracodawcy`."]
    return _odp(wynik, [ppk.ZRODLO_USTAWA, ppk.ZRODLO_MINIMALNE, ppk.ZRODLO_PIT], uwagi)

# ================================================================ 11. refinansowanie_kredytu_pl
def _oprocentowanie_kredytu(args: dict, stopa: str, marza: str, wskaznik: str) -> tuple:
    """`oprocentowanie_*` wprost albo `marza_*` + wskaźnik (nazwa z katalogu lub własna wartość w `wartosc_wskaznika_*`)."""
    k_op, k_m, k_w, k_v = f"oprocentowanie_{stopa}", f"marza_{marza}", f"wskaznik_{wskaznik}", f"wartosc_wskaznika_{wskaznik}"
    if _jest(args, k_op):
        if _jest(args, k_m) or _jest(args, k_w):
            raise ValueError(f"podaj `{k_op}` albo `{k_m}` ze wskaźnikiem, nie oba naraz")
        return _stopa(_liczba(args, k_op, minimum=0, maksimum=50)), None
    if not _jest(args, k_m):
        raise ValueError(f"brak `{k_op}` (albo `{k_m}` i `{k_w}`)")
    x = refinansowanie.WSKAZNIKI["wskazniki"][_wybor(args, k_w, tuple(refinansowanie.WSKAZNIKI["wskazniki"]))]
    if x["pct"] is None and not _jest(args, k_v):
        raise ValueError(f"wartości {x['nazwa']} nie dołączamy, bo zależy od licencji jej administratora. Wpisz ją w `{k_v}`: znajdziesz ją w umowie, w piśmie z banku albo na https://gpwbenchmark.pl")
    m, v = _liczba(args, k_m, minimum=0, maksimum=15), _liczba(args, k_v, x["pct"], minimum=0, maksimum=35)
    zr = "wartość podana przez Ciebie" if _jest(args, k_v) else x["zrodlo"]
    return round(_stopa(m + v), 8), {"wskaznik": x["nazwa"], "wartosc_wskaznika": round(_stopa(v), 8), "marza": round(_stopa(m), 8), "zrodlo": zr}


@_z_portalem
def refinansowanie_kredytu_pl(args: dict) -> dict:
    kwota = _liczba(args, "kwota_pozostala", minimum=1)
    n = int(round(_liczba(args, "lata_pozostale", minimum=0.25, maksimum=40) * 12))
    st, sklad_st = _oprocentowanie_kredytu(args, "stare", "stara", "stary")
    nw, sklad_nw = _oprocentowanie_kredytu(args, "nowe", "nowa", "nowy")
    od = int(_liczba(args, "miesiecy_od_podpisania", 48, minimum=0, maksimum=600))
    typ = str(args.get("typ_stopy", "zmienna"))
    if typ not in ("zmienna", "stala"):
        raise ValueError("`typ_stopy`: zmienna | stala")
    kb = args.get("koszt_banku_stala")
    kb = _liczba(args, "koszt_banku_stala", minimum=0) if kb not in (None, "") else None
    w = refinansowanie.policz(
        kwota, n, st, nw, od, typ,
        oplaty_sadowe=_liczba(args, "oplaty_sadowe", refinansowanie.OPLATY_SADOWE, minimum=0),
        pcc=_liczba(args, "pcc", refinansowanie.PCC_HIPOTEKA, minimum=0),
        wycena=_liczba(args, "wycena", refinansowanie.WYCENA_ZALOZENIE, minimum=0),
        prowizja=_stopa(_liczba(args, "prowizja_pct", 0, minimum=0, maksimum=10)),
        pomost_pp=_liczba(args, "pomost_pp", refinansowanie.POMOST_PP_ZALOZENIE, minimum=0, maksimum=10),
        pomost_mies=int(_liczba(args, "pomost_miesiecy", refinansowanie.POMOST_MIES_ZALOZENIE, minimum=0,
                                maksimum=24)),
        inne_koszty=_liczba(args, "inne_koszty", 0, minimum=0), koszt_banku=kb)
    m = w["miesiac_zwrotu"]
    wynik = {**w, "oprocentowanie_stare": st, "oprocentowanie_nowe": nw, "typ_stopy": typ,
             "miesiecy_od_podpisania": od, "skladniki_oprocentowania": {"stare": sklad_st, "nowe": sklad_nw},
             "oplaca_sie": m is not None and w["oszczednosc_do_konca"] > 0,
             "werdykt": (f"Koszty {w['koszty_razem']:,.0f} zł wracają w {m}. miesiącu; do końca kredytu zostaje "
                         f"{w['oszczednosc_do_konca']:,.0f} zł.".replace(",", " ") if m else
                         "Koszty nie wracają przed końcem kredytu: w tym rachunku przeniesienie kosztuje więcej, niż daje.")}
    uwagi = ["Ta sama kwota i pozostały okres, rata równa (stopa nominalna / 12); oszczędność = rata stara − rata nowa, "
             "bez dyskontowania. Stopy stałe przez cały okres: to porównanie, nie prognoza WIBOR-u ani POLSTR.",
             "Koszty domyślne: wpis 200 zł + wykreślenie 100 zł (opłaty sądowe), PCC 19 zł, wycena 700 zł (ZAŁOŻENIE), "
             "pomost +1 pp marży przez 3 miesiące (ZAŁOŻENIE), prowizja nowego banku 0%.",
             "Rekompensata (art. 40): stopa zmienna: tylko do 36. miesiąca od umowy, min(odsetki za rok, 3% spłacanej "
             "kwoty); stopa stała: w okresie stałej stopy do kosztów banku (ust. 7), wpisz je w `koszt_banku_stala`, "
             "inaczej liczymy tę samą górną granicę.",
             "Nowy bank może wymagać droższych ubezpieczeń albo konta: dopisz je w `inne_koszty`."]
    zrodla = [oki.ZRODLA_OKI["UKH-40"], oki.ZRODLA_OKI["UKSC-42"], "Wzór annuitetowy"]
    if sklad_st or sklad_nw:
        w = refinansowanie.WSKAZNIKI
        uwagi.append(f"Oprocentowanie = marża + wskaźnik (średnia z {w['miesiac']}). {w['opis']} Marże WIBOR i POLSTR porównuj razem ze "
                     "wskaźnikiem: niższy wskaźnik zwykle idzie w parze z wyższą marżą.")
        zrodla += sorted({x["zrodlo"] for x in (sklad_st, sklad_nw) if x and x["zrodlo"]})
    return _odp(wynik, zrodla, uwagi)


# ================================================================ 12. ppk_zostac_czy_zwrot_pl
@_z_portalem
def ppk_zostac_czy_zwrot_pl(args: dict) -> dict:
    pensja = _liczba(args, "pensja_brutto", minimum=1)
    lat = int(_liczba(args, "lata", 10, minimum=1, maksimum=50))
    wp = _stopa(_liczba(args, "wplata_pracownika_pct", 2.0, minimum=0.5, maksimum=4))
    wf = _stopa(_liczba(args, "wplata_pracodawcy_pct", 1.5, minimum=1.5, maksimum=4))
    st = _stopa(_liczba(args, "roczna_stopa_zwrotu", 5, minimum=-20, maksimum=30))
    op = _stopa(_liczba(args, "oplata_roczna_pct", 0.5, minimum=0, maksimum=0.6))
    pit = _stopa(_liczba(args, "prog_pit", 12))
    if round(pit, 4) not in (0.12, 0.32):
        raise ValueError("`prog_pit` to 12 albo 32 (%)")
    s = ppk.symuluj(pensja, lat, wp, wf, st, op, pit, ppk.MINIMALNE_2027, None, 0.0, "zwykle")
    wl = s["wplaty"]["wlasne_pieniadze"]
    konto = s["zostac_do_60"]["do_reki"]
    zw = s["zostac_zwrot_przed_60"]
    wynik = {
        "pensja_brutto": pensja, "lata": lat, "wplata_pracownika": wp, "wplata_pracodawcy": wf,
        "roczna_stopa_zwrotu": st, "oplata_roczna": op, "prog_pit": pit,
        "bez_ppk_w_kieszeni": {"miesiecznie": s["miesiecznie"]["koszt_netto_pracownika"], "lacznie": wl,
                               "opis": "Twoja wpłata + PIT od wpłaty pracodawcy, który przestajesz płacić"},
        "wplaty": s["wplaty"], "wartosc_konta_ppk": konto, "koszyki": s["wartosci"],
        "zwrot_przed_60": {"do_reki": zw["do_reki"], "do_zus": zw["do_zus"],
                           "do_funduszu_pracy": zw["do_funduszu_pracy"], "podatek_belki": zw["podatek_belki"]},
        "przewaga_nad_wypisaniem": {"konto_do_60": konto - wl, "zwrot_przed_60": zw["do_reki"] - wl,
                                    "zwrot_przed_60_vs_inwestowanie_samemu":
                                        zw["do_reki"] - s["wypisac_i_inwestowac_samemu"]["do_reki"]},
        "wypisany_inwestuje_sam_do_reki": s["wypisac_i_inwestowac_samemu"]["do_reki"],
        "doplaty_roczne_w_horyzoncie": s["doplaty_roczne_w_horyzoncie"],
    }
    uwagi = ["Wpłaty co miesiąc: Ty 2% (art. 27), pracodawca 1,5% (art. 26) brutto; od wpłaty pracodawcy płacisz PIT "
             "z pensji netto. Bez PPK w kieszeni zostaje Twoja wpłata + ten PIT (gotówka bez odsetek).",
             "Powitalna 250 zł po 3 miesiącach (art. 31), dopłata roczna 240 zł do 15.04 roku następnego (art. 32).",
             "Zwrot przed 60. r.ż. (art. 105 ust. 2): 30% środków z wpłat pracodawcy do ZUS (nie przepada: podnosi "
             "emeryturę), powitalna i dopłaty do Funduszu Pracy, Belka 19% od zysku z reszty.",
             "Po 60. r.ż. (art. 99): 25% jednorazowo, 75% w min. 120 ratach, bez podatku.",
             "Pensja stała, stała stopa zwrotu i opłata (domyślnie maks. 0,5%, art. 49): założenia, nie prognoza. "
             "Szersza wersja z IKE i ETF: narzędzie `policz_ppk_zostac_czy_wypisac`."]
    return _odp(wynik, [ppk.ZRODLO_USTAWA, ppk.ZRODLO_MINIMALNE, ppk.ZRODLO_PIT], uwagi)


# ================================================================ 13. osiemset_plus_18_lat_pl
@_z_portalem
def osiemset_plus_18_lat_pl(args: dict) -> dict:
    wplata = _liczba(args, "wplata_miesieczna", 800, minimum=1, maksimum=100_000)
    lat = int(_liczba(args, "lata", 18, minimum=1, maksimum=18))
    inf = _stopa(_liczba(args, "inflacja", 2.5, minimum=-5, maksimum=30))
    r = _stopa(_liczba(args, "zwrot_realny_etf", zycie.ZWROT_REALNY_80_20 * 100, minimum=-20, maksimum=30))
    konto = str(args.get("konto_etf", "zwykle"))
    if konto not in ("zwykle", "ike"):
        raise ValueError("`konto_etf`: zwykle | ike")
    w = zycie.osiemset_plus(wplata, lat, inf, r, konto == "ike")
    w.update({"inflacja": inf, "zwrot_realny_etf": r, "konto_etf": konto,
              "ranking": sorted(w["nominalnie"], key=w["nominalnie"].get, reverse=True)})
    uwagi = ["Każda wpłata to osobna transza: ROD (12 lat) i ROS (6 lat) z bieżącej oferty MF, w 1. roku 5,60% / "
             "5,00%, potem inflacja + marża 2,50 / 2,00 pp; po wykupie w terminie Belka i ponowny zakup na tych samych "
             "warunkach. Na koniec przedterminowy wykup: opłata 3 / 2 zł od 100 zł najwyżej do wysokości odsetek, Belka.",
             "ETF 80/20: wpłata na początku miesiąca, stopa nominalna = (1 + realna) × (1 + inflacja) − 1, Belka na końcu "
             "(na IKE bez podatku). Domyślna realna 5,38% to historia 2002–2025, nie prognoza; 18 lat może być słabych.",
             "„Po uwzględnieniu inflacji” = wartość / (1 + inflacja)^lata; „realnie vs wpłaty” porównuje z wpłatami w cenach "
             "końca okresu. Stała inflacja to założenie.",
             "ROD i ROS kupuje tylko beneficjent 800+ (rodzic/opiekun). Obligacje liczone ułamkowo (transza = wpłata)."]
    return _odp(w, [zycie.ZRODLO_800, obligacje.OFERTA["zrodlo"], zycie.ZRODLO_80_20,
                    "Belka 19% (ustawa o PIT, art. 30a ust. 1)"], uwagi)


# ================================================================ 14. koszt_czekania_start_pl
@_z_portalem
def koszt_czekania_start_pl(args: dict) -> dict:
    wiek = int(_liczba(args, "wiek", 40, minimum=15, maksimum=79))
    docel = int(_liczba(args, "wiek_docelowy", 60, minimum=wiek + 2, maksimum=90))
    wplata = _liczba(args, "wplata_miesieczna", 1000, minimum=1)
    r = _stopa(_liczba(args, "zwrot_realny", zycie.ZWROT_REALNY_80_20 * 100, minimum=-10, maksimum=30))
    zw = int(_liczba(args, "zwloka_lat", 5, minimum=1, maksimum=10))
    if wiek + zw >= docel:
        raise ValueError("`zwloka_lat` musi kończyć się przed `wiek_docelowy`")
    glowny = zycie.koszt_czekania(wiek, zw, r, wplata, docel)
    tabela = {str(d): {"potrzebna_wplata": x["potrzebna_wplata"], "wzrost_wplaty": x["wzrost_wplaty"],
                       "strata_przy_tej_samej_wplacie": x["strata_przy_tej_samej_wplacie"]}
              for d in range(1, 11) if wiek + d < docel
              for x in [zycie.koszt_czekania(wiek, d, r, wplata, docel)]}
    wynik = {"wiek": wiek, "wiek_docelowy": docel, "wplata_miesieczna": wplata, "zwrot_realny": r, "zwloka_lat": zw,
             **glowny, "zwloki_1_10_lat": tabela}
    uwagi = ["Wpłaty na początku miesiąca, stała stopa realna (domyślnie 5,38%: historia 80/20 z lat 2002–2025, nie "
             "prognoza), więc kwoty są po uwzględnieniu inflacji. Cel = kapitał z tej samej wpłaty od dziś do wieku "
             "docelowego.", "Potrzebna wpłata = cel ÷ wartość przyszła 1 zł wpłacanego przez krótszy okres.",
             "Bez podatków i opłat; w prawdziwym rynku kolejność lat zmienia wynik."]
    return _odp(wynik, [zycie.ZRODLO_80_20, "Wzór na wartość przyszłą wpłat (renta płatna z góry)"], uwagi)


# ================================================================ 15. auto_nowe_vs_uzywane_pl
_AUTO_POLA = ("cena", "spadek_roczny", "spalanie", "ubezpieczenie", "serwis")


@_z_portalem
def auto_nowe_vs_uzywane_pl(args: dict) -> dict:
    brak = [f"`{p}_{k}`" for k in ("nowe", "uzywane") for p in _AUTO_POLA if not _jest(args, f"{p}_{k}")]
    if brak:
        raise ValueError("podaj liczby obu aut: " + ", ".join(brak) + ". Nie wstawiamy średnich, bo nie mamy dla nich urzędowego źródła")
    auta = {}
    for k in ("nowe", "uzywane"):
        spadek = _liczba(args, f"spadek_roczny_{k}", minimum=0, maksimum=90)
        auta[k] = {"cena": _liczba(args, f"cena_{k}", minimum=1),
                   "spadek_1": _stopa(_liczba(args, f"spadek_1_rok_{k}", spadek, minimum=0, maksimum=90)),
                   "spadek": _stopa(spadek),
                   "spalanie": _liczba(args, f"spalanie_{k}", minimum=0, maksimum=40),
                   "ubezp": _liczba(args, f"ubezpieczenie_{k}", minimum=0),
                   "serwis": _liczba(args, f"serwis_{k}", minimum=0)}
    lat = int(_liczba(args, "lata", 10, minimum=1, maksimum=30))
    km = _liczba(args, "km_rocznie", 15_000, minimum=0, maksimum=200_000)
    pal = _liczba(args, "cena_paliwa", zycie.CENA_PB95, minimum=0, maksimum=50)
    r = _stopa(_liczba(args, "zwrot_realny", zycie.ZWROT_REALNY_80_20 * 100, minimum=-10, maksimum=30))
    n, u = auta["nowe"], auta["uzywane"]
    drozsze, tansze = (n, u) if n["cena"] >= u["cena"] else (u, n)
    p = zycie.przewaga_tanszego(drozsze, tansze, r, lat, pal, km)
    p0 = zycie.przewaga_tanszego(drozsze, tansze, 0.0, lat, pal, km)
    wynik = {"lata": lat, "km_rocznie": km, "cena_paliwa": pal, "zwrot_realny": r,
             "tco": {"nowe": zycie.tco_auta(n, lat, pal, km), "uzywane": zycie.tco_auta(u, lat, pal, km)},
             "tansze": "uzywane" if tansze is u else "nowe",
             "przewaga_tanszego_z_inwestowaniem": p, "przewaga_tanszego_bez_inwestowania": p0["roznica"]}
    uwagi = ["Liczone realnie (dzisiejsze zł): koszty stałe w czasie, różnica inwestowana ze stałą stopą realną "
             "(domyślnie 5,38%: historia 80/20 2002–2025, nie prognoza). Kupno za gotówkę.",
             "TCO = utrata wartości (spadek w 1. roku, potem roczny) + eksploatacja (paliwo, OC/AC, serwis).",
             "Kupujący tańsze inwestuje różnicę ceny dziś i różnicę kosztów co rok na początku roku; gdy tańsze kosztuje "
             "więcej w serwisie, różnica schodzi z portfela.",
             "Ceny aut, spadek wartości, spalanie, polisy i serwis to liczby podane przez Ciebie. Bez gwarancji, awarii, leasingu i kredytu."]
    return _odp(wynik, [zycie.ZRODLO_PALIWO, zycie.ZRODLO_80_20], uwagi)


# ================================================================ 16. pit38_fifo_pl
@_z_portalem
def pit38_fifo_pl(args: dict) -> dict:
    tr = args.get("transakcje")
    if not isinstance(tr, list) or not tr:
        raise ValueError("podaj `transakcje`: listę kupna i sprzedaży")
    straty = args.get("straty_lat_ubieglych") or []
    if not isinstance(straty, list):
        raise ValueError("`straty_lat_ubieglych` to lista {rok, kwota, odliczono_dotad, jednorazowo}")
    rok = int(_liczba(args, "rok_podatkowy", 2026, minimum=2000, maksimum=2100))
    w = pit38.pit38(tr, straty, rok)
    w["rok_podatkowy"] = rok
    uwagi = [f"Wynik obejmuje tylko sprzedaże z {rok} r. (`rok_podatkowy`). Wcześniejsze sprzedaże zdejmują sztuki z "
             "kolejki FIFO, późniejsze transakcje pomijamy. Straty z lat ubiegłych podaj w `straty_lat_ubieglych`: nie "
             "odliczamy ich sami.",
             "FIFO (art. 24 ust. 10 ustawy o PIT; jednostki funduszy: art. 30a ust. 3): najpierw najwcześniej kupione "
             "sztuki, osobno dla każdego `rachunek` i instrumentu. Brak pełnej historii zakupów = błąd, nie zgadujemy.",
             "Kurs: średni kurs NBP z ostatniego dnia roboczego przed dniem transakcji (D−1, art. 11a i art. 22 ust. 1), "
             "podajesz go w `kurs` (serwer nie łączy się z siecią). Prowizja w walucie transakcji, po tym samym kursie.",
             "Strata z lat ubiegłych (art. 9 ust. 3): przez 5 kolejnych lat, w jednym roku max 50% straty albo raz do "
             "5 mln zł. Strata z tego roku (`strata_roku`) przechodzi na kolejne lata.",
             "Podstawa i podatek 19% w pełnych złotych (art. 63 § 1 Ordynacji). Dywidendy zagraniczne liczy "
             "`dywidenda_zagraniczna_wht_pl`. Sprawdź wynik z PIT-8C od polskiego brokera."]
    return _odp(w, [oki.ZRODLA_OKI["PIT-38"], ZAOKR], uwagi)


# ================================================================ 17. dywidenda_zagraniczna_wht_pl
UPO_DYWIDENDY = {"USA": 0.15}   # umowa Polska-USA z 8.10.1974, art. 11 ust. 2 lit. b (Dz.U. 1976 nr 31 poz. 178)


@_z_portalem
def dywidenda_zagraniczna_wht_pl(args: dict) -> dict:
    lista = args.get("dywidendy")
    if lista not in (None, "", []) and not isinstance(lista, list):
        raise ValueError("`dywidendy` to lista {brutto, kurs, stawka_pobrana_pct, stawka_upo_pct, kraj}")
    if not lista:
        lista = [{k: args.get(k) for k in ("brutto", "kurs", "stawka_pobrana_pct", "stawka_upo_pct", "kraj")}]
    tryb = str(args.get("limit_odliczenia", "upo"))
    if tryb not in ("upo", "19"):
        raise ValueError("`limit_odliczenia`: upo | 19")
    pozycje = []
    for nr, d in enumerate(lista, 1):
        if not isinstance(d, dict):
            raise ValueError(f"dywidenda {nr}: obiekt {{brutto, kurs, stawka_pobrana_pct, stawka_upo_pct}}")
        brutto = _liczba(d, "brutto", minimum=0)
        kurs = _liczba(d, "kurs", 1.0, minimum=1e-6)
        pob = _stopa(_liczba(d, "stawka_pobrana_pct", minimum=0, maksimum=100))
        kraj = str(d.get("kraj") or "").upper()
        if d.get("stawka_upo_pct") not in (None, ""):
            upo = _stopa(_liczba(d, "stawka_upo_pct", minimum=0, maksimum=100))
        elif kraj in UPO_DYWIDENDY:
            upo = UPO_DYWIDENDY[kraj]
        elif tryb == "upo":
            raise ValueError(f"dywidenda {nr}: podaj `stawka_upo_pct` (stawkę dywidend z umowy z krajem źródła) "
                             "albo `limit_odliczenia`: 19")
        else:
            upo = oki.BELKA
        w = pit38.dywidenda(brutto, kurs, pob, upo if tryb == "upo" else oki.BELKA)
        pozycje.append({"kraj": kraj or None, "stawka_pobrana": pob, "stawka_upo": upo if tryb == "upo" else None, **w})
    suma = {k: sum(p[k] for p in pozycje) for k in ("brutto_pln", "podatek_19", "pobrany_u_zrodla", "odliczenie",
                                                    "doplata", "nadwyzka_do_odzyskania_za_granica", "netto_po_wszystkim")}
    wynik = {"limit_odliczenia": tryb, "dywidendy": pozycje, "razem": suma, "doplata_pit38_zl": zl_pelne(suma["doplata"])}
    uwagi = ["Dywidenda w PLN po średnim kursie NBP z ostatniego dnia roboczego przed wypłatą (D−1, art. 11a), kurs "
             "podajesz sam. Polski podatek 19% (art. 30a ust. 1 pkt 4) minus podatek pobrany u źródła (ust. 9).",
             "`limit_odliczenia`='upo' (domyślnie, ostrożnie): odliczasz najwyżej stawkę z umowy o "
             "unikaniu podwójnego opodatkowania; nadwyżkę (np. USA bez W-8BEN: 30% − 15%) odzyskujesz za granicą. "
             "'19': sam limit z ustawy (art. 30a ust. 9), bez limitu umowy. Ten spór trafił do NSA (wyrok II FSK 1171/22, znajdziesz go "
             "w orzeczenia.nsa.gov.pl; jego tekstu nie sprawdziliśmy), więc przed takim rozliczeniem potwierdź je w interpretacji.",
             "Stawki UPO w tabeli narzędzia: tylko USA 15% (umowa z 1974 r., art. 11). Inne kraje: wpisz `stawka_upo_pct` "
             "z tekstu umowy.", "Dopłatę wykazujesz w PIT-38 (art. 30a ust. 11), zaokrągloną do pełnych złotych."]
    return _odp(wynik, [oki.ZRODLA_OKI["PIT-WHT"], ZAOKR], uwagi)


# ================================================================ 18. cztery_piate_etatu_pl
@_z_portalem
def cztery_piate_etatu_pl(args: dict) -> dict:
    brutto = _liczba(args, "pensja_brutto", minimum=1, maksimum=100_000)
    etat = _stopa(_liczba(args, "wymiar_pct", 80, minimum=10, maksimum=99))
    lata = int(_liczba(args, "lata", 20, minimum=1, maksimum=45))
    r = _stopa(_liczba(args, "zwrot_realny", zycie.ZWROT_REALNY_80_20 * 100, minimum=-10, maksimum=30))
    swr = _stopa(_liczba(args, "stopa_wyplaty", 4, minimum=0.5, maksimum=10))
    wiek = int(_liczba(args, "wiek_emerytalny", 65))
    if wiek not in (60, 65):
        raise ValueError("`wiek_emerytalny` to 60 albo 65")
    trw = oki.TRWANIE_ZYCIA_65 if wiek == 65 else oki.TRWANIE_ZYCIA_60
    w = etat_koszty.cztery_piate(brutto, lata, r, etat, swr, trw)
    wynik = {"pensja_brutto": brutto, "wymiar": etat, "lata": lata, "zwrot_realny": r, "stopa_wyplaty": swr,
             "wiek_emerytalny": wiek, "dalsze_trwanie_zycia_mies": trw, **w}
    uwagi = ["Netto rocznie: składki pracownika 13,71%, zdrowotna 9%, KUP 3 000 zł, PIT 12% / 32% (próg 120 000 zł), "
             "kwota zmniejszająca 3 600 zł; emerytalna i rentowa do 300 990 zł rocznie (limit 2027), bez PPK i ulg (ZAŁOŻENIE).",
             "Koszt jednego wolnego dnia = różnica netto rocznie ÷ 52 (przy wymiarze 80%: wolny piątek).",
             "Emerytura: 19,52% utraconego brutto co rok, waloryzowane realnie 0% albo 2%, podzielone przez dalsze trwanie "
             "życia GUS (tablica 1.04.2026–31.03.2027). Wynik po uwzględnieniu inflacji, bez emerytury minimalnej.",
             "ETF: różnica netto wpłacana co miesiąc, realnie (domyślnie 5,38%: historia 80/20 2002–2025, nie prognoza). "
             "„Finansowy piątek” = kapitał, który przy wypłacie `stopa_wyplaty` oddaje różnicę netto co rok."]
    return _odp(wynik, [oki.ZRODLA_OKI["ZUS-SKLADKI"], oki.ZRODLA_OKI["GUS-TRWANIE"], zycie.ZRODLO_80_20], uwagi)


# ================================================================ 19. oplata_tfi_vs_etf_i_acc_dist_pl
@_z_portalem
def oplata_tfi_vs_etf_i_acc_dist_pl(args: dict) -> dict:
    wplata = _liczba(args, "wplata_miesieczna", 1000, minimum=1)
    st = _stopa(_liczba(args, "stopa_zwrotu", 8, minimum=-20, maksimum=30))
    ter_f = _stopa(_liczba(args, "oplata_funduszu_pct", 2.0, minimum=0, maksimum=10))
    ter_e = _stopa(_liczba(args, "oplata_etf_pct", 0.07, minimum=0, maksimum=10))
    lata = _lista_liczb(args, "lata", [10, 20, 30], minimum=1, maksimum=60, calkowite=True)
    dyw = _lista_liczb(args, "dywidendy_pct", [2, 4], minimum=0, maksimum=20)
    oplaty = {}
    for n in lata:
        bez = etat_koszty.portfel_z_ter(wplata, n, st, 0.0)["wartosc"]
        f = etat_koszty.portfel_z_ter(wplata, n, st, ter_f)
        e = etat_koszty.portfel_z_ter(wplata, n, st, ter_e)
        oplaty[f"{n} lat"] = {"wplacone": f["wplacone"], "bez_oplat": bez, "fundusz": f["wartosc"], "etf": e["wartosc"],
                              "etf_minus_fundusz": e["wartosc"] - f["wartosc"],
                              "fundusz_zabiera": bez - f["wartosc"], "fundusz_zabiera_proc": (bez - f["wartosc"]) / bez,
                              "fundusz_pobrane_oplaty": f["pobrane_oplaty"], "etf_pobrane_oplaty": e["pobrane_oplaty"]}
    ad = {f"dywidenda {d:g}%": {f"{n} lat": etat_koszty.acc_vs_dist(wplata, n, st, _stopa(d)) for n in lata} for d in dyw}
    wynik = {"wplata_miesieczna": wplata, "stopa_zwrotu": st, "oplata_funduszu": ter_f, "oplata_etf": ter_e,
             "oplaty": oplaty, "acc_vs_dist_zwykle_konto": ad}
    uwagi = ["Stopa efektywna roczna przed opłatami, wpłaty na początku miesiąca; opłata pobierana co miesiąc z wartości "
             "(× (1 − opłata)^(1/12)). „Zabiera” = ile mniej niż ten sam portfel bez opłat, z procentem składanym.",
             "Acc vs Dist: ten sam łączny zwrot; Dist raz w roku wypłaca dywidendę, płacisz od niej Belkę 19% i "
             "reinwestujesz resztę; Acc płaci Belkę raz, przy sprzedaży na końcu. Na IKE/IKZE/OKI tej różnicy nie ma.",
             "Stała stopa i dywidenda to założenia porównania, nie prognoza. Koszty transakcyjne i spread pominięte."]
    return _odp(wynik, ["Model kosztów ETF",
                        "Belka 19% (ustawa o PIT, art. 30a ust. 1)"], uwagi)


# ================================================================ 20. kalkulator_uop_vs_jdg_2027
STAN_21 = "22.12.2026"     # narzędzia 20–25: dane odczytane 22.12.2026
_NAZWY_UOP = {"uop": "umowa o pracę", "skala": "JDG skala 12/32%", "liniowy": "JDG liniowy 19%", "ryczalt": "JDG ryczałt"}


def _wybor(args, klucz, dozwolone, domyslna=None):
    v = args.get(klucz)
    v = domyslna if v in (None, "") else v
    if v is None:
        raise ValueError(f"brak parametru `{klucz}` ({' | '.join(map(str, dozwolone))})")
    if not isinstance(v, str) or v not in dozwolone:
        raise ValueError(f"`{klucz}`: {' | '.join(map(str, dozwolone))}")
    return v


def _tak(args, klucz, domyslna=False):
    v = args.get(klucz)
    if v in (None, ""):
        return domyslna
    if not isinstance(v, bool):
        raise ValueError(f"`{klucz}`: true albo false")
    return v


def _jest(args, klucz):
    return args.get(klucz) not in (None, "")


def _calkowita(args, klucz, domyslna=None, minimum=None, maksimum=None):
    v = _liczba(args, klucz, domyslna, minimum, maksimum)
    if v != int(v):
        raise ValueError(f"`{klucz}` musi być liczbą całkowitą")
    return int(v)


@_z_portalem
def kalkulator_uop_vs_jdg_2027(args: dict) -> dict:
    if _jest(args, "pensja_brutto") == _jest(args, "faktura_netto"):
        raise ValueError("podaj jedno z dwojga: `pensja_brutto` (etat) albo `faktura_netto` (kwota na fakturze bez VAT)")
    if _jest(args, "pensja_brutto"):
        brutto = _liczba(args, "pensja_brutto", minimum=1000, maksimum=300_000)
        kwota = uop_jdg.rok_etatu(brutto)["koszt_firmy"] / 12
    else:
        kwota = _liczba(args, "faktura_netto", minimum=1000, maksimum=400_000)
    koszty = _liczba(args, "koszty_firmowe_mies", 0, minimum=0, maksimum=400_000)
    zus = _wybor(args, "zus", uop_jdg.ZUS, "duzy")
    st = _stopa(_liczba(args, "stawka_ryczaltu", 12))
    if round(st, 4) not in oki.STAWKI_RYCZALTU:
        raise ValueError("`stawka_ryczaltu`: 8.5 | 12 | 14 | 15 | 17 (%)")
    st = round(st, 4)
    przerwy = _tak(args, "urlop_i_choroba_bez_faktury", True)
    p = uop_jdg.porownaj(kwota, koszty, zus, st, przerwy)
    tabela = [{"forma": f, "nazwa": _NAZWY_UOP[f], "na_reke_mies": w["netto"] / 12, "na_reke_rok": w["netto"],
               "przychod_rok": w["przychod"], "koszty_firmowe_rok": w["koszty"], "skladki_spoleczne_i_FP_rok": w["spoleczne"],
               "zdrowotna_rok": w["zdrowotna"], "podatek_dochodowy_rok": w["pit"], "limit_IKZE_2027": w["limit_ikze"],
               "zwrot_podatku_za_pelny_limit_IKZE": w["ulga_ikze"]} for f, w in p["warianty"].items()]
    ranking = sorted(tabela, key=lambda x: -x["na_reke_rok"])
    rowna = {f: uop_jdg.faktura_rowna(p["brutto_mies"], koszty, zus, st, przerwy, (f,)) for f in uop_jdg.FORMY}
    znane = [x for x in rowna.values() if x is not None]
    wynik = {"koszt_pracodawcy_i_faktura_mies": kwota, "pensja_brutto_mies": p["brutto_mies"], "zus": zus,
             "stawka_ryczaltu": st, "koszty_firmowe_mies": koszty, "urlop_i_choroba_bez_faktury": przerwy,
             "formy": tabela, "ranking": [x["forma"] for x in ranking], "najwiecej_na_reke": ranking[0]["forma"],
             "przewaga_najlepszej_nad_etatem_mies": ranking[0]["na_reke_mies"] - tabela[0]["na_reke_mies"],
             "ryczalt_na_reke_mies_przy_stawkach": {f"{s * 100:g}%": x for s, x in p["ryczalt_stawki"].items()},
             "faktura_rowna_etatowi_mies": {"najnizsza": min(znane) if znane else None, **rowna}}
    uwagi = ["Porównanie przy tym samym koszcie dla firmy: faktura bez VAT = pełny koszt etatu (brutto + składki pracodawcy).",
             f"Urlop i choroba (domyślnie włączone): na JDG bez faktury za {uop_jdg.DNI_URLOPU} dni urlopu i "
             f"{uop_jdg.DNI_CHOROBY} dni choroby z {uop_jdg.DNI_PRACY} roboczych; na etacie urlop płatny, choroba 80%.",
             "ZUS „start”: 6 miesięcy ulgi na start (tylko zdrowotna), potem 6 miesięcy małego ZUS-u. „duzy”: podstawa 60% "
             "prognozowanej przeciętnej płacy, z dobrowolną chorobową.",
             "Zdrowotna na ryczałcie liczona od przeciętnej płacy z IV kw. 2026: to SZACUNEK do publikacji GUS w styczniu "
             "2027. Na skali 9%, na liniowym 4,9% dochodu z 2027 r.",
             "Najniższa zdrowotna na skali i liniowym w roku kalendarzowym 2027: 5 333,04 zł, czyli 9% od 4 806 zł za styczeń (432,54 zł) i "
             "od 4 950 zł za każdy miesiąc od lutego (445,50 zł). W rozliczeniu rocznym dochodu z 2027 r. ZUS bierze rok składkowy od lutego 2027 do "
             "stycznia 2028, więc minimum wynosi wtedy 5 346 zł (ustawa o świadczeniach opieki zdrowotnej, art. 81 ust. 2 i 2b).",
             "`faktura_rowna_etatowi_mies`: najniższa faktura (co 10 zł), przy której JDG daje na rękę tyle co etat; "
             "None = powyżej 150 000 zł.",
             "Bez PPK, ulg, wspólnego rozliczenia, daniny solidarnościowej i VAT. Stawkę ryczałtu wyznacza PKWiU usługi. "
             "Ryczałt i liniowy są wykluczone przy usługach dla byłego pracodawcy w tym samym roku.",
             "Pozorne samozatrudnienie (praca pod kierownictwem, w miejscu i czasie wskazanym przez firmę) PIP lub sąd może "
             "uznać za etat. Na JDG emerytura z ZUS jest niższa: policz `luka_emerytalna_zus`."]
    return _odp(wynik, [oki.ZRODLA_OKI["ZUS-2027"], oki.ZRODLA_OKI["GUS-SREDNIA"], oki.ZRODLA_OKI["MP-IKZE"],
                        "Skala PIT 12%/32%, próg 120 000 zł, kwota zmniejszająca 3 600 zł (ustawa o PIT, art. 27 ust. 1); "
                        "liniowy 19% (art. 30c); stawki ryczałtu: ustawa o ryczałcie, art. 12"], uwagi, STAN_21)


# ================================================================ 21. luka_emerytalna_zus
@_z_portalem
def luka_emerytalna_zus(args: dict) -> dict:
    em = _calkowita(args, "wiek_emerytalny", 65)
    if em not in (60, 65):
        raise ValueError("`wiek_emerytalny`: 60 (kobieta) albo 65 (mężczyzna)")
    wiek = _calkowita(args, "wiek", minimum=18, maksimum=64)
    if wiek >= em:
        raise ValueError("`wiek` musi być niższy niż `wiek_emerytalny`")
    forma = _wybor(args, "forma", ("uop", "jdg"), "uop")
    pensja = _liczba(args, "zarobki_mies", minimum=500, maksimum=1_000_000)
    kap = _liczba(args, "kapital_w_zus", minimum=0, maksimum=1e8) if _jest(args, "kapital_w_zus") else None
    cel = _liczba(args, "cel_netto_mies", minimum=0, maksimum=1_000_000)
    wal = _stopa(_liczba(args, "waloryzacja_realna", 2, minimum=-5, maksimum=10))
    zysk = _stopa(_liczba(args, "zysk_realny", 4, minimum=-5, maksimum=20))
    p = luka_zus.policz(wiek, em, forma, pensja, kap, cel, wal, zysk)
    wynik = {"wiek": wiek, "wiek_emerytalny": em, "lat_do_emerytury": em - wiek, "forma": forma,
             "na_reke_teraz": p["netto_teraz"], "emerytura_z_ZUS": p["moja"], "stopa_zastapienia_netto": p["stopa_zastapienia"],
             "cel_netto_mies": cel, "luka_mies": p["luka_mies"], "kapital_na_zamkniecie_luki": p["kapital_na_luke"],
             "wplata_mies": {"od_dzis": p["wplata_od_dzis"], "start_za_5_lat": p["wplata_za_5_lat"],
                             "start_za_10_lat": p["wplata_za_10_lat"]},
             "wplata_miesci_sie_w_IKE_i_IKZE": p["wplata_od_dzis"] * 12 <= oki.LIMIT_IKE_2027 + (
                 oki.LIMIT_IKZE_JDG_2027 if forma == "jdg" else oki.LIMIT_IKZE_2027),
             "etat_kontra_duzy_ZUS": {"etat_netto_mies": p["etat"]["netto"], "jdg_duzy_ZUS_netto_mies": p["jdg"]["netto"],
                                      "roznica_mies": p["etat"]["netto"] - p["jdg"]["netto"]}}
    uwagi = ["Wszystkie kwoty mają dzisiejszą siłę nabywczą, wszystkie stopy PONAD inflację (ZAŁOŻENIA).",
             f"Emerytura = (konto + subkonto) / średnie dalsze trwanie życia GUS (268,9 mies. dla 60 lat, "
             "222,7 dla 65). Tablica będzie inna, gdy przejdziesz na emeryturę.",
             f"Bez `kapital_w_zus` zebrany kapitał szacujemy: praca od {luka_zus.START_PRACY} lat za dzisiejszą pensję. Dokładna "
             "kwota (konto + subkonto) jest w PUE ZUS, zakładka „Informacja o stanie konta”.",
             f"Kapitał na lukę starcza do {luka_zus.DO_WIEKU} lat przy zysku 2% ponad inflację w trakcie wypłat, bez podatku "
             "(IKE). Wpłata na początku każdego miesiąca, co rok podnoszona o inflację.",
             "`forma` uop: `zarobki_mies` to brutto; jdg: kwota na rękę, składka od najniższej podstawy dużego ZUS-u.",
             f"Emerytura podniesiona do najniższej ({oki.NAJNIZSZA_EMERYTURA:.2f} zł brutto) wymaga stażu 20 lat (kobieta) albo "
             "25 lat (mężczyzna); narzędzie zakłada, że go masz.",
             "`start_za_…` = None, gdy do emerytury zostaje mniej lat."]
    return _odp(wynik, [oki.ZRODLA_OKI["GUS-TRWANIE"], oki.ZRODLA_OKI["ZUS-2027"], oki.ZRODLA_OKI["ZUS-MIN"],
                        oki.ZRODLA_OKI["MP-IKE"], oki.ZRODLA_OKI["MP-IKZE"]], uwagi, STAN_21)


# ================================================================ 22. porownaj_etf_pl
_OKI_FILTR = {"zwolniony_100": "limit 100 tys. zł", "bez_zwolnienia": "bez zwolnienia"}


@_z_portalem
def porownaj_etf_pl(args: dict) -> dict:
    lista = args.get("etfy")
    if lista in (None, "", []):
        lista = []
    if not isinstance(lista, list) or not all(isinstance(x, str) and x.strip() for x in lista):
        raise ValueError("`etfy`: lista tickerów albo ISIN, np. [\"VWCE\", \"IE00B5BMR087\"]")
    if len(lista) > 20:
        raise ValueError("`etfy`: najwyżej 20 pozycji")
    szukaj = args.get("szukaj") or ""
    if not isinstance(szukaj, str):
        raise ValueError("`szukaj` to tekst, np. \"S&P 500\"")
    rynek = _wybor(args, "rynek", etfy.RYNKI) if _jest(args, "rynek") else None
    polityka = _wybor(args, "polityka", ("Acc", "Dist")) if _jest(args, "polityka") else None
    status = _OKI_FILTR[_wybor(args, "status_oki", tuple(_OKI_FILTR))] if _jest(args, "status_oki") else None
    ter = _stopa(_liczba(args, "ter_max", minimum=0, maksimum=5)) if _jest(args, "ter_max") else None
    kwota = _liczba(args, "kwota", 100_000, minimum=1, maksimum=1e9)
    lata = _calkowita(args, "lata", 20, minimum=1, maksimum=60)
    stopa = _stopa(_liczba(args, "stopa_zwrotu", 7, minimum=-50, maksimum=50))
    brak = []
    if lista:
        znal = []
        for x in lista:
            e = etfy.znajdz(x)
            if e is None:
                brak.append(x.strip())
            elif e not in znal:
                znal.append(e)
        pasuje = {e["isin"] for e in etfy.filtruj(szukaj, rynek, polityka, status, ter)}
        fundusze = [e for e in znal if e["isin"] in pasuje]
    else:
        fundusze = etfy.filtruj(szukaj, rynek, polityka, status, ter)
    w = sorted((etfy.wiersz(e, kwota, lata, stopa) for e in fundusze), key=lambda x: (x["koszt_roczny"], x["ticker"]))
    wynik = {"kwota": kwota, "lata": lata, "stopa_zwrotu": stopa, "znaleziono": len(w), "w_katalogu": len(etfy.ETFY),
             "nie_ma_w_katalogu": brak, "fundusze": w,
             "najtanszy": w[0]["ticker"] if w else None,
             "roznica_kosztu_najdrozszy_minus_najtanszy_zl": max(x["koszt_w_zl_po_latach"] for x in w)
             - min(x["koszt_w_zl_po_latach"] for x in w) if w else None}
    uwagi = [etfy.DANE["opis"],
             "`koszt_roczny` = TER + szacunek podatku u źródła (WHT) od dywidend, którego fundusz nie odzyska: 15% dla domicylu "
             "Irlandia, 30% dla Luksemburga. Założenie: cała dywidenda jest z USA, więc dla funduszy na cały świat szacunek jest "
             "zawyżony. `wht_szacunek` = None: nie szacujemy (Europa, rynki wschodzące, obligacje, swap, BETA ETF).",
             "Kolejność według `koszt_roczny`: porównuj w obrębie tego samego indeksu. Najtańszy z listy to nie „najlepszy”: "
             "to inne rynki i inne ryzyko.",
             "Na OKI „limit 100 tys. zł” to zwolnienie do 100 000 zł średniej wartości, „bez zwolnienia” to podatek od pierwszej złotówki (0,85% w 2027). "
             "Zagraniczny ETF, np. VWCE, nie ma zwolnienia. Koszyk potwierdza instytucja prowadząca OKI.",
             "Dist: od każdej dywidendy na zwykłym koncie co roku 19% (`belka_od_dywidend_rocznie_zwykle_konto`). Acc odkłada "
             "podatek do sprzedaży; na IKE i IKZE nie ma różnicy podatkowej w Polsce.",
             "TER to wiersz „opłaty za zarządzanie i inne koszty” z dokumentu KID wydawcy. KID podaje też koszty transakcyjne "
             "funduszu (`koszty_transakcyjne_kid`); nie dodajemy ich do `koszt_roczny`. Dostępność sprawdź u swojego brokera."]
    for x in brak:
        s = etfy.wycofany(x)
        if s:
            uwagi.insert(0, f"{x}: tego funduszu już nie ma od {s['od']}. {s['uwaga']}")
    zrodla = sorted({f"{x['zrodlo']} (dokument z {x['data_dokumentu']}, odczyt {x['odczyt']})" for x in w})[:20]
    return _odp(wynik, (zrodla or [etfy.KID["opis"]]) + [USTAWA, aktywa.ZRODLO_AGIO], uwagi, STAN_21)


# ================================================================ 23. optymalizuj_kolejnosc_kont
@_z_portalem
def optymalizuj_kolejnosc_kont(args: dict) -> dict:
    mies = _liczba(args, "kwota_miesieczna", minimum=1, maksimum=1_000_000)
    forma = _wybor(args, "forma", ("uop", "jdg"), "uop")
    pensja = _liczba(args, "pensja_brutto", minimum=1000, maksimum=1_000_000) if _jest(args, "pensja_brutto") else None
    pit = _liczba(args, "prog_pit", minimum=0, maksimum=32) if _jest(args, "prog_pit") else None
    if pit is None and (forma == "jdg" or pensja is None):
        raise ValueError("podaj `prog_pit` (np. 12, 19, 32) albo, na etacie, `pensja_brutto`")
    if forma == "jdg":
        pensja = None
    pit = None if pit is None else _stopa(pit)
    lata = _calkowita(args, "lata", 20, minimum=1, maksimum=50)
    r = _stopa(_liczba(args, "stopa_zwrotu", 7, minimum=0, maksimum=30))
    akt = _wybor(args, "aktywa", ("etf_gpw", "etf_zagraniczny"), "etf_gpw")
    cel = _wybor(args, "cel", ("emerytura", "wczesniej"), "emerytura")
    brakuje = max(_liczba(args, "poduszka_cel", 0, minimum=0, maksimum=1e8)
                  - _liczba(args, "poduszka_teraz", 0, minimum=0, maksimum=1e8), 0.0)
    ref = _stopa(_liczba(args, "stopa_ref_nbp", 3.75, minimum=0, maksimum=30))
    chce_ppk = _tak(args, "ma_ppk", False)
    rok = 12 * mies
    limit_ikze = oki.LIMIT_IKZE_JDG_2027 if forma == "jdg" else oki.LIMIT_IKZE_2027
    st = oki.stawki(lata, ref)
    probna = min(limit_ikze, rok)
    efekt = plan_kont.zwrot_pit(probna, pit, pensja) / probna
    mn = plan_kont.mnozniki(lata, r, efekt, akt, cel, st)
    kolej = plan_kont.kolejnosc(mn)
    wsp = (limit_ikze, akt, st, pit, pensja)
    plan = plan_kont.symuluj(rok, brakuje, lata, r, kolej, *wsp)
    zwykle = plan_kont.symuluj(rok, brakuje, lata, r, ["zwykle"], *wsp)
    kroki = []
    if brakuje > 0:
        kroki.append({"konto": "poduszka", "ile_zl": min(brakuje, rok), "dlaczego": "3–6 miesięcy wydatków na koncie "
                      "oszczędnościowym albo w obligacjach, zanim zainwestujesz; brakuje " + f"{brakuje:.0f} zł"})
    ppk_wynik = None
    if forma == "uop" and pensja is not None:
        doch = uop_jdg.rok_etatu(pensja)
        prog = 0.32 if doch["brutto"] - doch["spoleczne"] - oki.KUP_ETAT_ROK > oki.PIT_PROG_KWOTA else 0.12
        s = ppk.symuluj(pensja, lata, stopa=r, pit=prog, stopa_alt=r)
        klucz = "zostac_do_60" if cel == "emerytura" else "zostac_zwrot_przed_60"
        z_ppk, sam = s[klucz]["na_zlotowke_wlasna"], s["wypisac_i_inwestowac_samemu"]["na_zlotowke_wlasna"]
        ppk_wynik = {"juz_uczestniczysz": chce_ppk, "na_reke_z_1_zl_PPK": z_ppk, "na_reke_z_1_zl_samodzielnie": sam,
                     "koszt_wlasny_mies": s["miesiecznie"]["koszt_netto_pracownika"],
                     "doplata_pracodawcy_mies": s["miesiecznie"]["pracodawca"],
                     "przewaga_PPK_po_latach_zl": s[klucz]["do_reki"] - s["wypisac_i_inwestowac_samemu"]["do_reki"],
                     "ppk_daje_wiecej": z_ppk > sam}
        if ppk_wynik["ppk_daje_wiecej"]:
            kroki.append({"konto": "PPK", "ile_zl": 12 * s["miesiecznie"]["koszt_netto_pracownika"],
                          "dlaczego": "dopłata pracodawcy 1,5% i państwa; potrącane z pensji, poza `kwota_miesieczna`"})
    powody = {"ikze": "zwrot PIT teraz, 10% podatku przy wypłacie po 65. r.ż.", "ike": "0% podatku po 60. r.ż.; limit roczny "
              "przepada z końcem roku", "oki": "zwolnienie do 100 000 zł średniej, wypłata w każdej chwili" if akt == "etf_gpw"
              else "podatek od aktywów zamiast Belki od zysku", "zwykle": "nadwyżka ponad limity, Belka 19% od zysku"}
    for k in kolej:
        kw = plan["pierwszy_rok"]["wplaty"].get(k, 0.0)
        kroki.append({"konto": plan_kont.NAZWY[k], "ile_zl": kw, "dlaczego": powody[k]})
    for i, k in enumerate(kroki, 1):
        k["krok"] = i
    wynik = {"kwota_miesieczna": mies, "lata": lata, "stopa_zwrotu": r, "aktywa": akt, "cel": cel,
             "kolejnosc_pierwszy_rok": kroki,
             "na_reke_z_1_zl_po_latach": {plan_kont.NAZWY[k]: v for k, v in mn.items()},
             "zwrot_PIT_za_pierwszy_rok": plan["pierwszy_rok"]["zwrot_pit_w_kolejnym_roku"],
             "na_reke_wg_kolejnosci": plan["na_reke"], "na_reke_wszystko_na_zwyklym_koncie": zwykle["na_reke"],
             "oszczednosc_podatkowa_zl": plan["na_reke"] - zwykle["na_reke"],
             "szczegoly_planu": {k: plan[k] for k in ("konta_przed_podatkiem", "zwroty_pit", "belka", "podatek_ikze_10",
                                                      "podatek_oki")},
             "belka_na_zwyklym_koncie": zwykle["belka"], "PPK": ppk_wynik}
    uwagi = ["Kolejność wynika z rachunku, nie z listy: konta są ułożone według tego, ile zostaje na rękę ze złotówki wpłaconej "
             "dziś po podanej liczbie lat. Konto gorsze od zwykłego wypada z planu. Remis IKE i OKI: pierwsze IKE, bo jego roczny "
             "limit przepada.",
             f"Limity 2027 ({oki.LIMIT_IKE_2027:.0f} zł IKE, {limit_ikze:.2f} zł IKZE) przyjęte bez wzrostu na wszystkie lata "
             "(ZAŁOŻENIE). Wpłata na początku roku, zwrot PIT z IKZE inwestowany rok później.",
             "`oszczednosc_podatkowa_zl` = plan minus te same wpłaty na zwykłe konto z ETF akumulującym i Belką 19% raz na końcu. "
             "Pieniądze na poduszkę są takie same w obu wariantach, więc nie wchodzą do wyniku.",
             "Cel „wczesniej” (pieniądze przed 60. r.ż.) wyklucza IKE i IKZE: zwrot przed terminem kasuje ulgę.",
             "Aktywa „etf_gpw” mają zwolnienie do 100 000 zł; „etf_zagraniczny”, np. VWCE, nie ma zwolnienia. "
             "Stawka OKI: 0,85% w 2027, potem 19% stopy referencyjnej NBP (ZAŁOŻENIE, domyślnie 3,75% → 0,71%).",
             "PPK liczone osobno, na złotówkę własną, bo wpłata schodzi z pensji. Zwrot PIT: z `pensja_brutto` dokładnie ze skali, "
             "z `prog_pit` stałą stawką. IKZE na ryczałcie: wpisz swoją stawkę ryczałtu. Długów ten rachunek nie obejmuje."]
    return _odp(wynik, [USTAWA, oki.ZRODLA_OKI["MP-IKE"], oki.ZRODLA_OKI["MP-IKZE"], oki.ZRODLA_OKI["NBP-REF"],
                        ppk.ZRODLO_USTAWA, "Skala PIT 12%/32%, 10% od wypłaty z IKZE (ustawa o PIT, art. 30 ust. 1 pkt 14); "
                        "Belka 19% (art. 30a ust. 1)"], uwagi, STAN_21)


# ================================================================ 24. zerwij_czy_trzymaj_obligacje
def _data(args, klucz):
    import datetime
    try:
        return datetime.date.fromisoformat(args.get(klucz))
    except (TypeError, ValueError):
        raise ValueError(f"`{klucz}` to data w formacie RRRR-MM-DD") from None


def _pelne_miesiace(od, do) -> int:
    """Pełne miesiące między datami; zakup 31. dnia: w krótszym miesiącu liczy się jego ostatni dzień."""
    import calendar
    m = (do.year - od.year) * 12 + do.month - od.month
    return m - (do.day < min(od.day, calendar.monthrange(do.year, do.month)[1]))


@_z_portalem
def zerwij_czy_trzymaj_obligacje(args: dict) -> dict:
    stara = dict(obligacje.obligacja(_wybor(args, "seria", obligacje.KODY)))
    n = _calkowita(args, "sztuk", 100, minimum=1, maksimum=1_000_000)
    if _jest(args, "data_zakupu"):
        if _jest(args, "miesiace_od_zakupu"):
            raise ValueError("podaj `data_zakupu` z `data_wyceny` albo `miesiace_od_zakupu`, nie oba")
        k = _pelne_miesiace(_data(args, "data_zakupu"), _data(args, "data_wyceny"))
        if k < 0:
            raise ValueError("`data_wyceny` jest przed `data_zakupu`")
    else:
        k = _calkowita(args, "miesiace_od_zakupu", minimum=0, maksimum=1200)
    if k >= stara["miesiecy"]:
        raise ValueError(f"{stara['kod']} trwa {stara['miesiecy']} mies., a minęło {k}: seria jest już wykupiona w terminie, "
                         "nie ma czego zrywać")
    potrzeba = 1 if stara["okresMies"] != 12 else k // 12 + 1
    stopy = [_stopa(x) for x in _lista_liczb(args, "oprocentowanie_okresow", [], minimum=0, maksimum=50)]
    if not stopy and k == 0:
        stopy = [stara["pierwsza"]]
    if len(stopy) < potrzeba:
        raise ValueError(f"`oprocentowanie_okresow`: podaj oprocentowanie każdego rozpoczętego okresu ({potrzeba}), masz "
                         f"{len(stopy)}; tabela odsetkowa serii jest na obligacjeskarbowe.pl")
    zalozenia = []
    if stara["typ"] != "staly":
        if _jest(args, "marza"):
            stara["marza"] = _stopa(_liczba(args, "marza", minimum=0, maksimum=10))
        else:
            zalozenia.append(f"Marża starej serii nie podana: przyjęto {stara['marza'] * 100:.2f}% z bieżącej oferty.")
    if _jest(args, "oplata_zl"):
        stara["oplata"] = _liczba(args, "oplata_zl", minimum=0, maksimum=10)
    else:
        zalozenia.append(f"Opłata za wykup nie podana: przyjęto {stara['oplata']:.2f} zł z bieżącej oferty. Starsze serie mają "
                         "często niższą.")
    infl = _stopa(_liczba(args, "inflacja", 3, minimum=-20, maksimum=50))
    konto = _wybor(args, "konto", ("zwykle", "ike"), "zwykle")
    do_konca = stara["miesiecy"] - k
    H = _calkowita(args, "horyzont_miesiace", do_konca, minimum=1, maksimum=do_konca)
    rodzina = _tak(args, "ma_800_plus", False)
    szt = zamiana.stan_sztuki(stara, k, stopy, infl)
    zerw = zamiana.wykup_teraz(stara, k, n, stopy, infl, konto)
    ref = _stopa(_liczba(args, "stopa_ref_nbp", 3.75, minimum=0, maksimum=100))
    trzymaj = zamiana.sciezka_starej(stara, k, n, stopy, infl, konto, H, stopa_ref=ref)["gotowka"]
    ranking = []
    for o in obligacje.OBLIGACJE:
        s = obligacje.symuluj_obligacje(o, zerw["gotowka"], H, infl, konto, ref)
        ranking.append({"seria": o["kod"], "na_reke": s["koniec"], "roznica_wobec_trzymania": s["koniec"] - trzymaj,
                        "tylko_800_plus": o["tylko800"], "dostepna": rodzina or not o["tylko800"]})
    ranking.sort(key=lambda x: (-x["na_reke"], x["seria"]))
    if _jest(args, "lokata"):
        s = obligacje.symuluj_lokate(_stopa(_liczba(args, "lokata", minimum=0, maksimum=50)), zerw["gotowka"], H, infl, konto)
        lok = {"na_reke": s["koniec"], "roznica_wobec_trzymania": s["koniec"] - trzymaj}
    else:
        lok = None
    naj = next(x for x in ranking if x["dostepna"])
    opcje = [(naj["na_reke"], f"więcej na rękę: wcześniejszy wykup i {naj['seria']}")] + ([(lok["na_reke"], "więcej na rękę: wcześniejszy wykup i lokata")] if lok else [])
    best = max(opcje)
    werdykt = best[1] if best[0] > trzymaj + 0.005 else "więcej na rękę: trzymanie"
    na_reke_rocznie = (trzymaj / zerw["gotowka"]) ** (12 / H) - 1
    wynik = {
        "seria": stara["kod"], "sztuk": n, "miesiace_od_zakupu": k, "miesiecy_do_wykupu": do_konca, "horyzont_miesiace": H,
        "konto": konto, "inflacja_zalozona": infl, "werdykt": werdykt,
        "zerwanie_dzis_na_1_obligacje": {
            "nominal": 100.0, "narosle_odsetki": szt["narosle"], "oplata_z_listu_emisyjnego": stara["oplata"],
            "oplata_pobrana": szt["oplata"], "oplata_ograniczona_do_odsetek": szt["oplata"] < stara["oplata"] - 1e-9,
            "podatek_belki": zerw["podatek"] / n, "na_reke": zerw["gotowka"] / n},
        "zerwanie_dzis_razem": {"na_reke": zerw["gotowka"], "oplata": zerw["oplaty"], "podatek_belki": zerw["podatek"]},
        "trzymaj_do_horyzontu_na_reke": trzymaj,
        "najlepsza_nowa_seria": naj, "przewaga_zerwania_zl": best[0] - trzymaj, "lokata": lok,
        "ranking_nowych_serii": ranking,
        "prog_oplacalnosci": {"na_reke_rocznie": na_reke_rocznie,
                              "lokata_brutto_rocznie": na_reke_rocznie / (1 - oki.BELKA) if konto == "zwykle" else na_reke_rocznie,
                              "opis": "Tyle musi dawać nowa inwestycja (lokata odnawiana co rok), żeby zerwanie wyszło na zero."}}
    uwagi = zalozenia + [
        "Opłata za wcześniejszy wykup TOS, EDO, ROS i ROD nie przekracza narosłych odsetek: kapitał 100 zł jest chroniony. COI ma "
        "tę ochronę w 1. roku, ROR i DOR w 1. miesiącu; OTS oddaje 100 zł bez odsetek.",
        "Podatek przy zerwaniu: 19% od (odsetki minus opłata), na IKE 0%. Na IKE pieniądze z wykupu zostają na koncie IKE: "
        "przelew na zwykłe konto to zwrot z IKE i Belka.",
        "Obie ścieżki wycenione na gotówkę w tym samym dniu; nowa seria przed terminem też płaci opłatę. Nowe serie: oferta "
        f"{obligacje.OFERTA['miesiac']}, pełne sztuki po 100 zł. Kupony (COI, ROR, DOR) leżą bez odsetek. ROR i DOR od następnego miesiąca: stopa NBP + marża.",
        "Liczymy pełne miesiące, bank liczy dni: różnica do kilkudziesięciu groszy na obligacji. Inflacja stała = Twoja prognoza.",
        "Różnicę w czasie (miesiąc, od którego zamiana wygrywa) pokazuje `policz_zamiane_obligacji`."]
    return _odp(wynik, [obligacje.OFERTA["zrodlo"] + f" (oferta {obligacje.OFERTA['miesiac']})",
                        "Zasady przedterminowego wykupu: listy emisyjne MF na obligacjeskarbowe.pl (przykład 101,75 zł ze strony "
                        "EDO, odczyt 18.12.2026)", "Ustawa o PIT, art. 30a ust. 1: Belka 19%"], uwagi, STAN_21)


# ================================================================ 25. wynajem_vs_etf
@_z_portalem
def wynajem_vs_etf(args: dict) -> dict:
    cena = _liczba(args, "cena_mieszkania", minimum=10_000, maksimum=1e8)
    czynsz = _liczba(args, "czynsz_mies", minimum=0, maksimum=1e6)
    lata = sorted(set(_lista_liczb(args, "lata", [10, 20, 30], minimum=1, maksimum=40, calkowite=True)))
    if len(lata) > 10:
        raise ValueError("`lata`: najwyżej 10 horyzontów")
    kw = {"wklad": _stopa(_liczba(args, "wklad_wlasny", 20, minimum=10, maksimum=100)),
          "stopa_kredytu": _stopa(_liczba(args, "oprocentowanie_kredytu", 6.5, minimum=0, maksimum=30)),
          "okres_lat": _calkowita(args, "okres_kredytu_lat", 25, minimum=1, maksimum=40),
          "rynek": _wybor(args, "rynek", ("wtorny", "pierwotny"), "wtorny"),
          "remont_start": _stopa(_liczba(args, "remont_na_start", 5, minimum=0, maksimum=100)),
          "remont_co_5": _stopa(_liczba(args, "remont_co_5_lat", 2.5, minimum=0, maksimum=50)),
          "koszty": _stopa(_liczba(args, "koszty_wlasciciela", 0.5, minimum=0, maksimum=10)),
          "pustostan": _liczba(args, "pustostan_mies_w_roku", 1, minimum=0, maksimum=12),
          "wzrost_cen": _stopa(_liczba(args, "wzrost_cen", 4, minimum=-20, maksimum=20)),
          "wzrost_czynszu": _stopa(_liczba(args, "wzrost_czynszu", 4, minimum=-20, maksimum=20)),
          "inflacja": _stopa(_liczba(args, "inflacja", 3, minimum=-20, maksimum=20)),
          "stopa_etf": _stopa(_liczba(args, "stopa_etf", 7, minimum=-20, maksimum=20)),
          "konto": _wybor(args, "konto_etf", ("zwykle", "ike"), "zwykle"),
          "sprzedaz": _stopa(_liczba(args, "koszty_sprzedazy", 2, minimum=0, maksimum=20))}
    s = najem.symuluj(cena, czynsz, lata, **kw)
    p1 = s["pierwszy_rok"]
    hory = {}
    for n in lata:
        h = s["horyzonty"][n]
        e, o = h["porownanie"]["etf"], h["porownanie"]["edo"]
        wart = {"najem": max(e["wlasciciel"], o["wlasciciel"]), "ETF": e["inwestor"], "obligacje_EDO": o["inwestor"]}
        hory[f"{n} lat"] = {
            "najem_nadwyzki_w_ETF": e["wlasciciel"], "ETF": e["inwestor"], "roznica_najem_minus_ETF": e["roznica_najem_minus"],
            "najem_nadwyzki_w_EDO": o["wlasciciel"], "obligacje_EDO": o["inwestor"],
            "roznica_najem_minus_EDO": o["roznica_najem_minus"], "wygrywa": max(wart, key=wart.get),
            **{k: h[k] for k in ("wartosc_mieszkania", "saldo_kredytu", "koszt_sprzedazy", "podatek_od_sprzedazy",
                                 "wlozone_z_kieszeni", "ryczalt_razem", "odsetki_kredytu_razem")}}
    n0 = lata[-1]
    wynik = {"cena_mieszkania": cena, "czynsz_mies": czynsz, "koszty_zakupu": s["koszty_zakupu"], "gotowka_na_start": s["start"],
             "pierwszy_rok": {**p1, "rentownosc_brutto": 12 * czynsz / cena,
                              "rentownosc_netto_od_ceny_z_kosztami": p1["dochod_netto"] / (cena + s["koszty_zakupu"]["razem"])},
             "horyzonty": hory,
             "czynsz_rownowagi_z_ETF": {"lata": n0, "czynsz_mies": najem.czynsz_rownowagi(n0, cena, **kw)}}
    uwagi = ["Obie strony wydają co miesiąc te same pieniądze: gdy najem wymaga dopłaty, inwestor wpłaca tyle samo w ETF albo EDO; "
             "gdy najem daje nadwyżkę, właściciel ją inwestuje. Na końcu mieszkanie jest sprzedane, a kredyt spłacony.",
             "Ryczałt 8,5% od przychodu do 100 000 zł rocznie i 12,5% od nadwyżki; limit dotyczy podatnika (małżonkowie: razem "
             "200 000 zł). Kosztów, rat ani remontu nie odlicza się od ryczałtu.",
             "Zakup: PCC 2% (rynek wtórny, zakup nie-pierwszego mieszkania lub bez zwolnienia; pierwotny bez PCC), maksymalna taksa "
             "notarialna + 23% VAT, remont na start. Bez pośrednika, wpisów do księgi i prowizji banku.",
             "Założenia do zmiany: koszty właściciela 0,5% wartości rocznie, remont 2,5% wartości co 5 lat, 1 miesiąc pustostanu, "
             "sprzedaż 2%, ceny i czynsze +4%, ETF 7%, rata stała. To nie prognozy.",
             "Sprzedaż w ciągu 5 lat od końca roku zakupu: PIT 19% od zysku. Zakup na początku 2027 r.",
             "ETF: Belka 19% raz na końcu, na IKE 0% do rocznego limitu; EDO: bieżąca oferta MF, potem inflacja + marża, "
             "Belka co 10 lat. `czynsz_rownowagi_z_ETF` = None: nawet 5% ceny miesięcznie nie wystarcza.",
             "Rachunek nie wycenia Twojego czasu, najemcy, który nie płaci, ani tego, że mieszkanie to jedno aktywo na kredyt."]
    return _odp(wynik, [oki.ZRODLA_OKI["NAJEM"], obligacje.OFERTA["zrodlo"] + f" (oferta {obligacje.OFERTA['miesiac']})",
                        oki.ZRODLA_OKI["MP-IKE"]], uwagi, STAN_21)


# ================================================================ 26. sprawdz_fundusz_tfi
@_z_portalem
def sprawdz_fundusz_tfi(args: dict) -> dict:
    kat = _wybor(args, "kategoria", tfi.KATEGORIE)
    indeks = _wybor(args, "indeks", ("msci_world", "sp500"), "msci_world")
    if kat != "akcje_globalne" and _jest(args, "indeks"):
        raise ValueError("`indeks` wybierasz tylko dla kategorii akcje_globalne")
    kwota = _liczba(args, "kwota", 10_000, minimum=1, maksimum=1e9)
    pola = {h: f"{h}_{'lata' if h == '3' else 'lat'}_proc" for h in tfi.HORYZONTY}
    zwroty, zwroty_indeksu = ({h: _liczba(args, pre + p, minimum=-99.99, maksimum=10_000) for h, p in pola.items() if _jest(args, pre + p)}
                              for pre in ("zwrot_", "zwrot_indeksu_"))
    oplata = _liczba(args, "oplata_proc", minimum=0, maksimum=20) if _jest(args, "oplata_proc") else None
    wynik = tfi.porownaj(kat, zwroty, zwroty_indeksu, oplata, kwota, f"{indeks}_etf" if kat == "akcje_globalne" else tfi.INDEKS[kat])
    wynik["kwota"] = kwota
    if not set(zwroty) & set(zwroty_indeksu):
        wynik["podpowiedz"] = ("Wpisz za ten sam okres wynik funduszu (`zwrot_3_lata_proc` itd., z karty funduszu) i wynik indeksu "
                               f"(`zwrot_indeksu_3_lata_proc` itd.). {wynik['indeks']}: {wynik['opis_indeksu']}.")
    uwagi = ["Wyniki funduszu i indeksu podajesz Ty. Wpisz zwrot łączny za cały okres, nie średnią roczną, z tą samą datą końcową "
             "i w tej samej walucie.",
             "Porównanie jest przed podatkiem Belki i bez opłaty za zakup jednostek.",
             "`roznica_pp` = zwrot Twojego funduszu minus zwrot indeksu, w punktach procentowych. WIG i TBSP to "
             "indeksy z dochodami, bez kosztów; wynik ETF-u z karty wydawcy jest już po opłacie.",
             "Przy akcjach globalnych część różnicy może wynikać z kursu dolara, bo wiele funduszy zabezpiecza walutę, a ETF nie.",
             "Paczka nie zawiera wyników funduszy ani indeksów, bo nie mamy zgody na ich dalszą publikację.",
             "Wyniki z przeszłości nie gwarantują przyszłych."]
    return _odp(wynik, ["Wyniki funduszu i indeksu oraz opłata funduszu: podane przez użytkownika", "Opłaty ETF-ów: dokumenty KID wydawców"],
                uwagi, STAN_21)


# ================================================================ 27. ceny_mieszkan_miasto
@_z_portalem
def ceny_mieszkan_miasto(args: dict) -> dict:
    rynek = _wybor(args, "rynek", mieszkania.RYNKI, "wtorny")
    metraz = _liczba(args, "metraz_m2", 50, minimum=10, maksimum=500)
    od = args.get("od_kwartalu")
    od = None if od in (None, "") else od
    if od is not None and od not in mieszkania.KWARTALY[:-1]:
        raise ValueError(f"`od_kwartalu`: od {mieszkania.KWARTALY[0]} do {mieszkania.KWARTALY[-2]}, np. 2021-Q3")
    nazwa = args.get("miasto")
    if nazwa in (None, ""):
        wynik = {"rynek": rynek, "kwartal": mieszkania.KWARTALY[-1], "miasta": mieszkania.ranking(rynek)}
    else:
        m = mieszkania.miasto(nazwa) if isinstance(nazwa, str) else None
        if m is None:
            raise ValueError("`miasto`: " + ", ".join(mieszkania.MIASTA))
        wynik = mieszkania.opis(m, rynek, metraz, od)
    n = len(mieszkania.KWARTALY) - 1
    wynik.update({"srednia_pensja_brutto_zl": mieszkania.DANE["pensja_brutto"][n], "srednia_pensja_netto_zl": mieszkania.DANE["pensja_netto"][n],
                  "data_odczytu": mieszkania.DANE["odczyt"]})
    uwagi = ["Ceny transakcyjne z VAT, średnia dla całego miasta; pojedyncze mieszkanie może kosztować dużo mniej albo więcej. NBP poprawia "
             "dane wstecz.", "Pensja to średnia krajowa z tego samego kwartału, taka sama dla każdego miasta (nie lokalna). Netto: jeden "
             "etat, zwykłe koszty, bez PPK i ulg.", "`zmiana_po_inflacji_proc`: zmiana ceny ponad wzrost cen w sklepach (CPI GUS).",
             "null = NBP nie podał ceny w tym kwartale."]
    z = mieszkania.DANE["zrodla"]
    return _odp(wynik, ["NBP, badanie BaRN, ceny transakcyjne 1 m²: " + z["ceny"], "GUS, przeciętne wynagrodzenie w kwartale (komunikaty Prezesa GUS)",
                        "GUS, wskaźniki cen: " + z["inflacja"]], uwagi, STAN_21)


# ================================================================ 28. policz_dywidendy_vs_etf
@_z_portalem
def policz_dywidendy_vs_etf(args: dict) -> dict:
    start = _liczba(args, "kapital_start", 0, minimum=0, maksimum=1e9)
    wplata = _liczba(args, "wplata_miesieczna", 1000, minimum=0, maksimum=1e7)
    if start + wplata <= 0:
        raise ValueError("podaj `kapital_start` albo `wplata_miesieczna` większe od 0")
    lata = _calkowita(args, "lata", 20, 1, 60)
    zwrot = _stopa(_liczba(args, "zwrot_spolek", 7, minimum=-20, maksimum=30))
    zwrot_etf = _stopa(_liczba(args, "zwrot_etf", zwrot * 100, minimum=-20, maksimum=30))
    dyw = _stopa(_liczba(args, "stopa_dywidendy", minimum=0, maksimum=20))
    ter = _stopa(_liczba(args, "oplata_etf_pct", 0.2, minimum=0, maksimum=5))
    rynek = _wybor(args, "rynek_spolek", tuple(dywidendy.WHT), "pl")
    etf_grupa = _wybor(args, "etf", ("globalny", "gpw"), "globalny")
    dochod = _liczba(args, "dochod_mies", 0, minimum=0, maksimum=1e7)
    wht, _ = dywidendy.stawki_dywidendy(rynek, "zwykle")
    konta = {}
    for konto in dywidendy.KONTA:
        polska = dywidendy.stawki_dywidendy(rynek, konto)[1]
        sp = dywidendy.symuluj(start, wplata, lata, zwrot, dyw, wht, polska, konto, "inw" if rynek == "pl" else "niekwal")
        etf = dywidendy.symuluj(start, wplata, lata, (1 + zwrot_etf) * (1 - ter) - 1, 0.0, 0.0, 0.0, konto,
                                "inw" if etf_grupa == "gpw" else "niekwal")
        konta[konto] = {"spolki_dywidendowe": sp, "etf_akumulujacy": etf, "etf_minus_spolki": etf["na_reke"] - sp["na_reke"],
                        "z_1000_zl_dywidendy_zostaje": 1000 * (1 - wht - polska)}
    wynik = {"wplacone": start + wplata * 12 * lata, "lata": lata, "zwrot_spolek": zwrot, "zwrot_etf_przed_oplata": zwrot_etf,
             "oplata_etf": ter, "stopa_dywidendy": dyw, "rynek_spolek": rynek, "podatek_u_zrodla": wht, "konta": konta}
    if dochod:
        wynik["kapital_na_dochod_z_dywidend"] = {
            "na_reke_mies": dochod, **{k: dywidendy.kapital_na_dochod(dochod, dyw, wht, dywidendy.stawki_dywidendy(rynek, k)[1])
                                       for k in ("zwykle", "ike")}}
    uwagi = ["Zwrot to wzrost kursu razem z dywidendą. Domyślnie spółki i ETF zarabiają tyle samo, więc różnica to sam podatek i opłata "
             "ETF-u. To założenie porównania, nie prognoza.",
             "Dywidenda raz w roku, po podatku kupujesz za nią kolejne akcje. ETF akumulujący nie wypłaca dywidendy, więc na zwykłym "
             "koncie Belkę płacisz raz, przy sprzedaży.",
             "Podatek od dywidend wewnątrz ETF-u jest już w jego zwrocie. Prowizje, spread i różnice kursowe pominięte.",
             "IKE i IKZE mają limity wpłat (30 099 zł i 12 039,60 zł w 2027 r.); kwoty wyżej ich "
             "nie sprawdzają. IKZE: 10% przy wypłacie, zwrot PIT od wpłat nie jest doliczony (dla obu wariantów taki sam).",
             "OKI: spółki z GPW i ETF-y z GPW z klauzulą 70% korzystają ze zwolnienia do 100 000 zł, globalny ETF i spółki "
             "zagraniczne nie. Od 2028 r. stawka 0,71% przy stopie NBP 3,75%.",
             "Portfel kilkunastu spółek jest mniej rozproszony niż ETF: przy tej samej średniej wynik może się bardziej wahać."]
    return _odp(wynik, [oki.ZRODLA_OKI["PIT-WHT"], USTAWA, "Stopa dywidendy: podana przez użytkownika"], uwagi, STAN_21)


# ================================================================ 29. policz_rsu_espp
@_z_portalem
def policz_rsu_espp(args: dict) -> dict:
    rodzaj = _wybor(args, "rodzaj", ("rsu", "espp"), "rsu")
    liczba = _liczba(args, "liczba_akcji", minimum=1e-6, maksimum=1e8)
    cena = _liczba(args, "cena_akcji", minimum=1e-6, maksimum=1e7)
    kurs = _liczba(args, "kurs_nbp", minimum=1e-6, maksimum=1e4)
    cena2 = _liczba(args, "cena_sprzedazy", cena, minimum=0, maksimum=1e7)
    kurs2 = _liczba(args, "kurs_nbp_sprzedaz", kurs, minimum=1e-6, maksimum=1e4)
    pensja = _liczba(args, "pensja_brutto", 0, minimum=0, maksimum=1e6)
    zasada = _wybor(args, "zasada", akcje_pracownicze.ZASADY, "otrzymanie")
    st = _wybor(args, "stawka_pit", ("auto", "12", "32"), "auto")
    if st == "auto" and zasada == "otrzymanie" and not pensja:
        raise ValueError("podaj `pensja_brutto` (miesięcznie), żeby policzyć PIT ze skali, albo `stawka_pit`: 12 | 32")
    zakup = 0.0
    if rodzaj == "espp":
        rabat = _stopa(_liczba(args, "rabat_pct", 15, minimum=0, maksimum=99))
        zakup = _liczba(args, "cena_zakupu", cena * (1 - rabat), minimum=0, maksimum=cena)
    w = akcje_pracownicze.policz(liczba, zakup, cena, kurs, _liczba(args, "kurs_nbp_zakup", kurs, minimum=1e-6, maksimum=1e4), cena2, kurs2,
                                 pensja, None if st == "auto" else int(st) / 100, zasada)
    if zasada == "otrzymanie":
        w["akcji_do_sprzedania_na_pit"] = w["pit_przy_otrzymaniu"] / (cena * kurs)
    dni = {k: akcje_pracownicze.dzien_kursu(_data(args, p)).isoformat() for k, p in
           (("otrzymanie", "data_otrzymania"), ("sprzedaz", "data_sprzedazy")) if _jest(args, p)}
    wynik = {"rodzaj": rodzaj, "zasada": zasada, "cena_zakupu": zakup, **w}
    if dni:
        wynik["kurs_nbp_z_dnia"] = dni
    uwagi = ["Kurs: średni NBP z ostatniego dnia roboczego przed otrzymaniem i przed sprzedażą (art. 11a). Podaj daty, a w "
             "`kurs_nbp_z_dnia` dostaniesz właściwy dzień. Sam kurs wpisujesz z tabeli NBP.",
             "`zasada`='otrzymanie' (domyślnie, zwykłe RSU i rabat ESPP): PIT ze skali od wartości w dniu otrzymania, a przy sprzedaży "
             "19% tylko od późniejszego wzrostu. Straty po otrzymaniu nie odliczysz od zapłaconego PIT.",
             "`zasada`='sprzedaz': tylko program motywacyjny spółki akcyjnej uchwalony przez walne zgromadzenie (art. 24 ust. 11-12a). "
             "Czy Twój program spełnia warunki, sprawdź w regulaminie i u pracodawcy.",
             "PIT „auto”: różnica podatku z akcjami i bez nich, przy pensji z etatu. Bez składek ZUS, daniny solidarnościowej "
             "(powyżej 1 mln zł dochodu), wspólnego rozliczenia i ulg. Gdy akcje daje polski pracodawca, mogą dojść składki.",
             "Prowizje i podatek pobrany za granicą pominięte."]
    return _odp(wynik, [oki.ZRODLA_OKI["PIT-AKCJE"], oki.ZRODLA_OKI["ZUS-2027"]], uwagi, STAN_21)


# ================================================================ 30. policz_leasing_co2_2027
@_z_portalem
def policz_leasing_co2_2027(args: dict) -> dict:
    cena = _liczba(args, "cena_netto", minimum=1000, maksimum=1e7)
    naped = _wybor(args, "naped", leasing.NAPEDY, "spalinowy")
    co2 = _liczba(args, "emisja_co2", minimum=0, maksimum=1000) if _jest(args, "emisja_co2") else None
    if co2 is None and naped == "hybryda":
        raise ValueError("przy hybrydzie podaj `emisja_co2` w g/km (dowód rejestracyjny albo centralna ewidencja pojazdów)")
    forma = _wybor(args, "forma_opodatkowania", leasing.FORMY, "liniowy")
    vat = _wybor(args, "odliczenie_vat", ("50", "100", "0"), "50")
    n = _calkowita(args, "okres_mies", 36, 6, leasing.MIES_AMORTYZACJI)
    wplata = _stopa(_liczba(args, "wplata_wlasna_pct", 10, minimum=0, maksimum=45))
    st_l = _stopa(_liczba(args, "oprocentowanie_leasingu", 7, minimum=0, maksimum=40))
    st_k = _stopa(_liczba(args, "oprocentowanie_kredytu", 9, minimum=0, maksimum=40))
    wykup = _stopa(_liczba(args, "wykup_pct", 1, minimum=0, maksimum=50))
    alt = _stopa(_liczba(args, "stopa_alternatywna", 4, minimum=0, maksimum=30))
    lim = leasing.limit(naped, co2)
    tarcza = leasing.oszczednosc_na_zlotowce(forma)
    w = leasing.porownaj(cena, lim, int(vat) / 100, tarcza, n, wplata, st_l, st_k, wykup, alt)
    kolej = sorted(("gotowka", "kredyt", "leasing"), key=lambda k: w[k]["koszt_na_reke_wartosc_biezaca"])
    wynik = {"cena_brutto": cena * (1 + oki.VAT), "naped": naped, "emisja_co2": co2, "forma_opodatkowania": forma,
             "oszczednosc_podatku_na_1_zl_kosztu": tarcza, "okres_mies": n, **w, "od_najtanszego": kolej,
             "limity": {"elektryczny i wodorowy": oki.LIMIT_AUTA_ELEKTRYK, "poniżej 50 g CO2/km": oki.LIMIT_AUTA_DO_50G,
                        "50 g CO2/km i więcej": oki.LIMIT_AUTA_OD_50G}}
    uwagi = ["Limit porównujesz z ceną netto powiększoną o VAT, którego nie odliczasz. W leasingu operacyjnym limit obcina tylko "
             "spłatę wartości auta, odsetki wchodzą do kosztów w całości.",
             "Ten sam limit działa przy zakupie (amortyzacja 20% rocznie przez 5 lat), więc leasing go nie omija.",
             "`koszt_na_reke_wartosc_biezaca`: suma wydatków po odliczeniu VAT i podatku, przeliczona na dzisiaj stopą "
             "`stopa_alternatywna` (tyle zarobiłyby pieniądze zamiast auta). Po tej liczbie ustawiona jest kolejność.",
             "Oprocentowanie, wpłata i wykup to założenia: podmień je na liczby ze swojej oferty. Wykup idzie do majątku prywatnego. "
             "Podatek przy późniejszej sprzedaży auta, ubezpieczenie, paliwo i serwis są poza rachunkiem.",
             "Przy aucie także prywatnym do kosztów wchodzi 75% paliwa i serwisu, a składka AC proporcjonalnie do 150 000 zł.",
             "Umowy leasingu sprzed 2026 r.: według Ministerstwa Finansów też podlegają nowym limitom, jeśli auto nie było w ewidencji "
             "środków trwałych przed 1.01.2026. Swoją umowę sprawdź z księgową.",
             "Ryczałt: koszty nie obniżają podatku, zostaje samo odliczenie VAT. Podatek liczony przy dochodzie powyżej minimum "
             "składki zdrowotnej; na liniowym do rocznego limitu odliczenia zdrowotnej."]
    return _odp(wynik, [oki.ZRODLA_OKI["PIT-AUTO"], "Ustawa o VAT, Dz.U. 2026 poz. 1263: art. 86a (odliczenie 50% przy użytku mieszanym, "
                        "100% przy wyłącznie firmowym) i art. 146ef (stawka 23%)", oki.ZRODLA_OKI["ZUS-2027"]], uwagi, STAN_21)


# ================================================================ 31. policz_luke_zus
@_z_portalem
def policz_luke_zus(args: dict) -> dict:
    rok = _calkowita(args, "rok_urodzenia", None, *zus_rocznik.ROCZNIKI)
    plec = _wybor(args, "plec", tuple(zus_rocznik.WIEK), None)
    zarobki = _liczba(args, "zarobki_brutto_mies", zus_rocznik.SREDNIA_PLACA, minimum=500, maksimum=1_000_000)
    forma = _wybor(args, "forma", zus_rocznik.FORMY, "uop")
    ustawowy = zus_rocznik.WIEK[plec]
    wiek = _calkowita(args, "wiek_emerytury", ustawowy, ustawowy, 75)
    start = _calkowita(args, "wiek_startu_pracy", 23, 16, 59)
    przerwa = _calkowita(args, "lata_przerwy", 0, 0, 40)
    p = zus_rocznik.policz(rok, plec, zarobki, forma, start, przerwa, 30, wiek)
    cel = _liczba(args, "cel_brutto_mies", minimum=0, maksimum=1_000_000) if _jest(args, "cel_brutto_mies") else None
    if cel is not None:
        for k in ("podstawowy", "przy_dluzszym_zyciu"):
            p[k]["luka_do_celu_po_inflacji"] = max(cel - p[k]["emerytura_brutto_po_inflacji"], 0)
    wynik = {"rok_urodzenia": rok, "plec": plec, "forma": forma, "zarobki_brutto_mies": zarobki, "srednia_krajowa_2026": zus_rocznik.SREDNIA_PLACA,
             "cel_brutto_mies": cel, "najnizsza_emerytura_2026": oki.NAJNIZSZA_EMERYTURA, **p}
    uwagi = ["To prognoza, a nie wyliczenie ZUS. Wskaźniki od 2026 r. pochodzą z wytycznych Ministerstwa Finansów, po 2060 r. zostają na "
             "poziomie z 2060 r.",
             "`podstawowy` dzieli kapitał przez dzisiejszą tablicę GUS. `przy_dluzszym_zyciu` dolicza, że w tablicach z lat 2004–2026 miesięcy "
             "przybywało. Prawdziwy wynik zależy od tablicy z roku przejścia na emeryturę.",
             "Kwoty brutto. `po_inflacji` = siła nabywcza z 2026 r. `luka_mies_po_inflacji` to zarobki tuż przed emeryturą minus "
             "emerytura. Te zarobki są wyższe od dzisiejszych, bo prognoza zakłada wzrost płac szybszy od cen.",
             "Zarobki przez całą karierę mają ten sam stosunek do średniej krajowej co dziś. Przerwa w pracy zaczyna się w wieku 30 lat.",
             "Poza rachunkiem: 13. i 14. emerytura, PPK, składki z roku przejścia na emeryturę. Składki, które do 2011 r. szły do OFE, "
             "liczymy w przybliżeniu, tak jak na koncie w ZUS.",
             "Kwotę zebraną do dziś sprawdzisz w ZUS (eZUS, informacja o stanie konta). Gdy ją masz, dokładniej liczy "
             "`luka_emerytalna_zus` z polem `kapital_w_zus`."]
    if forma != "uop":
        uwagi.append("JDG: składka od 60% średniej płacy" + (", w 2026 i 2027 r. od 30% płacy minimalnej" if forma == "jdg_preferencyjny" else "")
                     + ". Emerytura nie zależy wtedy od zarobków, więc im wyższe zarobki, tym niższa stopa zastąpienia.")
    if p["podstawowy"]["emerytura_brutto_po_inflacji"] < oki.NAJNIZSZA_EMERYTURA:
        uwagi.append("Wynik jest niższy od najniższej emerytury z 2026 r. (1978,49 zł). ZUS dopłaca do niej przy stażu 20 lat (kobieta) albo "
                     "25 lat (mężczyzna)" + ("." if p["ma_staz_do_najnizszej_emerytury"] else ", a w tym wariancie stażu brakuje."))
    return _odp(wynik, ["ZUS i GUS: waloryzacja kont, limit składek i średnia płaca od 1999 r.; odczyt 22.12.2026",
                        "Ministerstwo Finansów, wytyczne makroekonomiczne z września 2026 (prognoza do 2060 r.)",
                        f"Tablica dalszego trwania życia GUS, {zus_rocznik.D['tablica_gus']['akt']}",
                        "Ustawa o emeryturach i rentach z FUS, art. 25, 26, 173 i 174", oki.ZRODLA_OKI["ZUS-MIN"]], uwagi, STAN_21)


# ================================================================ 32. policz_koszt_auta_tco
@_z_portalem
def policz_koszt_auta_tco(args: dict) -> dict:
    fin = _wybor(args, "finansowanie", auto_tco.FINANSOWANIE, "gotowka")
    paliwo = _wybor(args, "paliwo", auto_tco.PALIWA, "pb95")
    ceny = _wybor(args, "ceny_paliw", auto_tco.CENY, "bez_obnizki")
    potrzebne = ["zuzycie_na_100_km"] + (["cena_energii"] if paliwo == "prad" else []) + (
        ["rata_najmu_mies"] if fin == "najem" else ["cena", "oc_ac_rocznie", "serwis_rocznie"]) + (["oprocentowanie_kredytu"] if fin == "kredyt" else [])
    brak = [f"`{k}`" for k in potrzebne if not _jest(args, k)]
    koniec, spadek = _jest(args, "wartosc_na_koniec"), _jest(args, "utrata_wartosci_pct_rocznie")
    if fin != "najem" and not koniec and not spadek:
        brak.append("`wartosc_na_koniec` albo `utrata_wartosci_pct_rocznie`")
    if brak:
        raise ValueError("podaj liczby swojego auta: " + ", ".join(brak) + ". Nie wstawiamy średnich, bo nie mamy dla nich urzędowego źródła")
    if koniec and spadek:
        raise ValueError("podaj `wartosc_na_koniec` albo `utrata_wartosci_pct_rocznie`, nie oba naraz")
    lata = _calkowita(args, "lata", 5, 1, 20)
    wiek = _calkowita(args, "wiek_auta", 0, 0, 40)
    km = _liczba(args, "km_rocznie", 15_000, minimum=100, maksimum=200_000)
    cena = koncowa = 0.0
    if fin != "najem":
        cena = _liczba(args, "cena", minimum=1000, maksimum=1e7)
        koncowa = (_liczba(args, "wartosc_na_koniec", minimum=0, maksimum=cena) if koniec
                   else cena * (1 - _stopa(_liczba(args, "utrata_wartosci_pct_rocznie", minimum=0, maksimum=90))) ** lata)
    energia = _liczba(args, "cena_energii", auto_tco.PALIWA_KE[ceny].get(paliwo), minimum=0, maksimum=50)
    kwota = lambda k, mx: _liczba(args, k, 0, minimum=0, maksimum=mx)
    w = auto_tco.policz(cena, koncowa, lata, km, _liczba(args, "zuzycie_na_100_km", minimum=0, maksimum=100), energia, kwota("oc_ac_rocznie", 200_000),
                        kwota("serwis_rocznie", 200_000), kwota("opony_rocznie", 50_000), kwota("parking_mies", 10_000), wiek, paliwo == "lpg", fin,
                        _stopa(_liczba(args, "stopa_alternatywna", auto_tco.STOPA_EDO * 100, minimum=0, maksimum=30)),
                        _stopa(kwota("wklad_wlasny_pct", 100)), _stopa(kwota("oprocentowanie_kredytu", 40)), _stopa(kwota("prowizja_kredytu_pct", 30)),
                        kwota("rata_najmu_mies", 100_000))
    pominiete = [k for k in ("opony_rocznie", "parking_mies") + (("oc_ac_rocznie", "serwis_rocznie") if fin == "najem" else ()) + (
        ("prowizja_kredytu_pct",) if fin == "kredyt" else ()) if not _jest(args, k)]
    wynik = {"cena": cena or None, "wiek_auta": wiek, "lata": lata, "km_rocznie": km, "paliwo": paliwo, "cena_za_litr_lub_kwh": energia,
             "finansowanie": fin, **w, "policzone_jako_zero": pominiete}
    uwagi = ["Cena, wartość na koniec, spalanie, polisa i serwis to liczby podane przez Ciebie. Wartość na koniec sprawdzisz w ogłoszeniach podobnych, "
             "starszych aut, a spalanie w papierach auta albo na własnych tankowaniach.",
             "Ceny paliwa i polisy są stałe przez cały okres. Kwoty nominalne."]
    if pominiete:
        uwagi.append("Nie podano, więc policzone jako 0 zł: " + ", ".join(f"`{k}`" for k in pominiete) + ".")
    if paliwo != "prad" and not _jest(args, "cena_energii"):
        uwagi.append("Ceny paliw to średnie dla Polski z 14.12.2026, jeszcze z obniżką VAT i akcyzy." if ceny == "grudzien_2026" else
                     "Ceny paliw bez obniżki VAT i akcyzy, która obowiązuje do 31.12.2026. Na 22.12.2026 nie było decyzji o przedłużeniu. "
                     "To nasze wyliczenie, nie prognoza: cena bez podatków z 14.12.2026 (Komisja Europejska) plus pełna akcyza (Dz.U. 2026 poz. 412), "
                     "opłata paliwowa na 2027 r. (M.P. 2026 poz. 1132), opłata emisyjna 80 zł za 1000 l i VAT 23%. Wychodzi 6,99 zł za Pb95 i 8,07 zł "
                     "za ON. Ceny z obniżką: `ceny_paliw` = `grudzien_2026`.")
    if fin == "gotowka":
        uwagi.append("Finansowanie gotówką to zysk, z którego rezygnujesz: domyślnie obligacje EDO 5,35% rocznie po podatku Belki.")
    elif fin == "najem":
        uwagi.append("Przy najmie polisa, serwis i badania są zwykle w racie. Jeśli płacisz je osobno, podaj je w polach wejścia.")
    uwagi.append("Auto na firmę z limitami kosztów z ustawy liczy `policz_leasing_co2_2027`.")
    zrodla = ["Dane auta: podane przez użytkownika"]
    if paliwo != "prad" and not _jest(args, "cena_energii"):
        zrodla.append(f"Paliwo: Komisja Europejska, Weekly Oil Bulletin, ceny z 14.12.2026, {auto_tco.PALIWA_KE['zrodlo']}")
    if fin != "najem":
        zrodla += ["Badanie techniczne: Dz.U. 2025 poz. 1223, https://api.sejm.gov.pl/eli/acts/DU/2025/1223/text.pdf",
                   "Stopa EDO: oferta Ministerstwa Finansów, https://www.obligacjeskarbowe.pl/oferta/obligacje-10-letnie-edo"]
    return _odp(wynik, zrodla, uwagi, STAN_21)


# ================================================================ 33. koszt_brokera_ike_ikze_oki
@_z_portalem
def koszt_brokera_ike_ikze_oki(args: dict) -> dict:
    kwota = _liczba(args, "kwota", minimum=1, maksimum=100_000_000)
    konto = str(args.get("konto") or "IKE").upper()
    if konto not in broker.KONTA:
        raise ValueError("`konto`: IKE | IKZE | OKI")
    rynek = _wybor(args, "rynek", tuple(broker.RYNKI), "etf_gpw")
    zak = int(_liczba(args, "zakupow_rocznie", 12, minimum=1, maksimum=1000))
    fx = _stopa(_liczba(args, "przewalutowanie_pct", minimum=0, maksimum=5)) if _jest(args, "przewalutowanie_pct") else None
    wlasny = None
    if _jest(args, "prowizja_pct") or _jest(args, "prowizja_min_zl"):
        wlasny = {"pct": _stopa(_liczba(args, "prowizja_pct", 0, minimum=0, maksimum=10)),
                  "min_zl": _liczba(args, "prowizja_min_zl", 0, minimum=0, maksimum=10_000),
                  "prowadzenie": _liczba(args, "prowadzenie_rok_zl", 0, minimum=0, maksimum=100_000)}
    w, braki = broker.policz(kwota, konto, rynek, zak, fx, wlasny)
    wynik = {"kwota_zakupu": kwota, "konto": konto, "rynek": broker.RYNKI[rynek], "zakupow_rocznie": zak, "brokerzy": w,
             "bez_kompletu_danych": braki, "najtansi_z_policzonych": [x["broker"] for x in w if x["koszt_roczny"] - w[0]["koszt_roczny"] < 0.005]}
    uwagi = [broker.DANE["opis"], "Prowizja to większa z kwot: kwota × stawka albo minimum. `minimum_przestaje_dzialac_od_kwoty` mówi, od jakiego "
             "zakupu płacisz już tylko procent. Koszt sprzedaży i koszt samego ETF-u nie są tu liczone.",
             "Przy zakupach co miesiąc przez lata liczy się też `koszt_roczny_po_promocji`. Pole puste przy podanej dacie `promocja_do` = broker nie podaje "
             "stawki po promocji (szczegóły w `uwaga`).",
             "Kolejność według kosztu, nie jakości: sprawdź też ofertę ETF-ów, aplikację i warunki promocji."]
    if rynek.endswith("_zagranica"):
        uwagi.append("Przewalutowanie liczymy od całej kwoty przy zakupie. Broker w `bez_kompletu_danych` nie podaje jego kosztu w tabeli "
                     "opłat: wpisz go w `przewalutowanie_pct`, a dostaniesz pełny wynik." if fx is None else
                     "Dla brokerów bez stawki w tabeli opłat przyjęliśmy przewalutowanie podane przez Ciebie "
                     "(`przewalutowanie_z_tabeli_brokera` = false).")
    if konto == "OKI":
        uwagi.append("OKI rusza 1 stycznia 2027 r. " + broker.DANE["bez_cennika_oki"])
    zrodla = [f"{z} (odczyt {broker.DANE['odczyt']})" for x in w + braki for z in x["zrodla"]]
    return _odp(wynik, zrodla or [broker.DANE["opis"]], uwagi, STAN_21)


# ================================================================ 34. ulga_na_powrot
STAN_23 = "23.12.2026"     # narzędzia 34-39
_ZUS_JDG = {"start": "ulga na start 6 miesięcy, potem mały ZUS", "maly": "mały ZUS", "duzy": "pełny ZUS"}


def _jdg_opcje(args, forma):
    """Pola, które mają sens tylko na działalności: koszty, ZUS i stawka ryczałtu."""
    if forma not in uop_jdg.FORMY:
        for k in ("koszty_firmowe_mies", "zus", "stawka_ryczaltu"):
            if _jest(args, k):
                raise ValueError(f"`{k}` podajesz tylko dla działalności (skala, liniowy, ryczalt)")
    stawka = _stopa(_liczba(args, "stawka_ryczaltu", 12))
    if round(stawka, 4) not in oki.STAWKI_RYCZALTU:
        raise ValueError("`stawka_ryczaltu`: " + ", ".join(f"{100 * x:g}" for x in oki.STAWKI_RYCZALTU) + " (%)")
    return _liczba(args, "koszty_firmowe_mies", 0, minimum=0, maksimum=1e7), _wybor(args, "zus", tuple(_ZUS_JDG), "duzy"), round(stawka, 4)


@_z_portalem
def ulga_na_powrot(args: dict) -> dict:
    forma = _wybor(args, "forma", ulga_powrot.FORMY, "uop")
    kwota = _liczba(args, "kwota_mies", minimum=1500 if forma == "uop" else 1, maksimum=1e7)
    koszty, zus, stawka = _jdg_opcje(args, forma)
    rok = _calkowita(args, "rok_przeprowadzki", 2027, 2023, 2040)
    wyjazd = _calkowita(args, "rok_wyjazdu", minimum=1950, maksimum=rok) if _jest(args, "rok_wyjazdu") else None
    war = ulga_powrot.warunki(rok, wyjazd)
    wynik = {"forma": forma, "kwota_mies": kwota, "limit_przychodu_bez_pit": ulga_powrot.LIMIT, **war,
             **ulga_powrot.policz(forma, kwota, koszty, zus, stawka)}
    uwagi = ["Bez PIT jest przychód do 85 528 zł w roku, przez 4 kolejne lata: od roku przeprowadzki albo od następnego. Limit jest wspólny z "
             "ulgą dla młodych, dla rodzin 4+ i dla pracujących seniorów.",
             "Warunki: po przeprowadzce masz w Polsce nieograniczony obowiązek podatkowy; nie mieszkałeś w Polsce przez trzy pełne lata "
             "kalendarzowe przed rokiem przeprowadzki ani w tym roku do dnia przeprowadzki; masz obywatelstwo polskie, Kartę Polaka, "
             "obywatelstwo kraju UE, EOG albo Szwajcarii, albo spełniasz warunek wcześniejszego zamieszkania z art. 21 ust. 43 pkt 3 lit. b; "
             "masz certyfikat rezydencji albo inny dowód; nie korzystałeś już z tej ulgi.",
             "Składki ZUS i zdrowotna zostają, także od przychodu bez PIT.",
             "Na etacie liczymy stałą pensję przez cały rok, stawki 2027 przez wszystkie 4 lata i brak innych dochodów. Składek od zwolnionej części "
             "pensji nie odliczasz, a koszty uzyskania obejmują tylko część opodatkowaną."]
    if forma in ("skala", "liniowy"):
        uwagi.append("Zakładamy, że wpisujesz całe składki społeczne w koszty firmy. Ulga nie zmniejsza kosztów (art. 22 ust. 3a i art. 23 ust. 10 "
                     "ustawy o PIT), a przewodnik MF ze stycznia 2022 r. dopuszcza w kosztach także składki od przychodu bez PIT. Gdy odliczasz "
                     "składki od dochodu, część od przychodu bez PIT przepada (art. 26 ust. 1 pkt 2).")
    if forma == "ryczalt":
        uwagi.append("Założenie: składki społeczne odliczasz tylko w części przypadającej na opodatkowany przychód, bo na ryczałcie nie ma kosztów, "
                     "a składek od przychodu bez PIT nie odliczysz (art. 11 ust. 1 ustawy o ryczałcie, art. 26 ust. 1 pkt 2 ustawy o PIT). Przepis nie "
                     "mówi, jak dzielić składki liczone od zadeklarowanej kwoty, więc potwierdź to z księgową. "
                     "`zysk_rocznie_przy_odliczeniu_calych_skladek` pokazuje drugi wariant.")
    if war["trzy_lata_za_granica"] is False:
        uwagi.insert(0, f"Przy wyjeździe w {wyjazd} r. nie ma trzech pełnych lat kalendarzowych bez zamieszkania w Polsce "
                        f"({war['lata_bez_zamieszkania_w_polsce']}), więc ulga nie przysługuje. Kwoty pokazują, ile byłaby warta.")
    zrodla = ["PIT-POWROT", "ZDROWOTNA-POWROT", "ZUS-2027"]
    if forma in uop_jdg.FORMY:
        zrodla.append("RYCZALT-SKLADKI" if forma == "ryczalt" else "MF-SKLADKI-KOSZTY")
    return _odp(wynik, [oki.ZRODLA_OKI[k] for k in zrodla], uwagi, STAN_23)


# ================================================================ 35. podatki_pensja_2027
@_z_portalem
def podatki_pensja_2027(args: dict) -> dict:
    forma = _wybor(args, "forma", mapa_pensji.FORMY, "uop")
    kwota = _liczba(args, "kwota_mies", minimum=1, maksimum=1e7)
    koszty, zus, stawka = _jdg_opcje(args, forma)
    if _jest(args, "skladka_chorobowa") and forma != "zlecenie":
        raise ValueError("`skladka_chorobowa` wybierasz tylko na zleceniu")
    d = mapa_pensji.policz(forma, kwota, koszty, zus, stawka, _tak(args, "skladka_chorobowa", True))
    wynik = {"forma": forma, "kwota_mies": kwota, **d}
    if _jest(args, "wydatki_mies") != _jest(args, "srednia_stawka_vat"):
        raise ValueError("VAT w zakupach policzymy, gdy podasz razem `wydatki_mies` i `srednia_stawka_vat`")
    uwagi = ["Etat i zlecenie: `kwota_mies` to pensja brutto, a całość to pełny koszt pracodawcy. Działalność: `kwota_mies` to faktura netto.",
             "Kwoty miesięczne to średnia z roku. Po przekroczeniu 120 000 zł dochodu PIT rośnie do 32%, a po 300 990 zł pensji w roku nie "
             "płacisz już składki emerytalnej i rentowej, więc wypłaty w ciągu roku się różnią.",
             "Etat: 12 równych pensji, koszty uzyskania 3 000 zł w roku, bez PPK i ulg. Składka emerytalna trafia na Twoje konto w ZUS.",
             "`z_podwyzki_o_100_zl_na_reke`: ile zostaje, gdy miesięczna kwota rośnie o 100 zł."]
    if forma == "zlecenie":
        uwagi.append("Zlecenie: jedyny tytuł do ubezpieczeń, koszty uzyskania 20%. Student do 26 lat nie płaci od zlecenia składek ani PIT "
                     "do limitu, więc ten rachunek go nie dotyczy.")
    if _jest(args, "wydatki_mies"):
        st = _stopa(_liczba(args, "srednia_stawka_vat", minimum=0, maksimum=23))
        v = mapa_pensji.vat(_liczba(args, "wydatki_mies", minimum=0, maksimum=1e7), st)
        wynik["vat_w_zakupach_mies"] = v
        wynik["podatki_z_vat_proc"] = 100 * (d["podatki_i_skladki_rok"] + 12 * v) / d["rok"]["calosc"]
        uwagi.append("VAT liczymy od Twoich wydatków i średniej stawki, którą podajesz (podstawowe stawki to 23%, 8% i 5%). Pieniądze "
                     "odłożone nie mają w sobie VAT-u. Akcyzy nie liczymy.")
    return _odp(wynik, [oki.ZRODLA_OKI["ZUS-2027"], oki.ZRODLA_OKI["PIT-ZLECENIE"], oki.ZRODLA_OKI["GUS-SREDNIA"]], uwagi, STAN_23)


# ================================================================ 36. krach_historyczny_pln
@_z_portalem
def krach_historyczny_pln(args: dict) -> dict:
    start = _calkowita(args, "rok_startu", 2000, krach.OD, krach.DO)
    lata = _calkowita(args, "lata", min(15, krach.DO - start + 1), 1, krach.DO - krach.OD + 1)
    if start + lata - 1 > krach.DO:
        raise ValueError(f"dane kończą się na {krach.DO} r., więc dla startu w {start} r. podaj najwyżej {krach.DO - start + 1} lat")
    kwota = _liczba(args, "kwota", 10_000, minimum=0, maksimum=1e9)
    wplata = _liczba(args, "wplata_roczna", 0, minimum=0, maksimum=1e9)
    if kwota + wplata <= 0:
        raise ValueError("podaj `kwota` albo `wplata_roczna` większą od zera")
    przerwa = _calkowita(args, "powrot_po_latach", 2, 1, 10)
    wynik = {"rok_startu": start, "ile_lat": lata, "kwota": kwota, "wplata_roczna": wplata, **krach.policz(start, lata, kwota, wplata, przerwa)}
    uwagi = ["Akcje to S&P 500 z dywidendami, przeliczony na złote po kursie NBP z końca roku. Wpłata jest na początku roku.",
             "Dane są roczne. Krach, który mieści się w jednym roku, jak w lutym i marcu 2020, tu nie widać, a najgłębszy dołek w ciągu "
             "roku był niższy niż pokazany.",
             "`dolar_zlagodzil_spadek_o_pp`: wartość dodatnia oznacza, że w złotych spadek był płytszy niż w dolarach, a ujemna, że głębszy.",
             "Sprzedaż w panice: wszystko sprzedane na koniec najgorszego roku, w przerwie i nowe wpłaty leżą w złotówkach bez odsetek, "
             "powrót na początku roku.",
             "Bez podatku, prowizji i opłaty funduszu. Inflacja: GUS, grudzień do grudnia.",
             "Wyniki z przeszłości nie gwarantują przyszłych."]
    return _odp(wynik, [emerytura.ZRODLA_DANYCH[0], krach.D["zrodla"]["kurs"], krach.D["zrodla"]["inflacja"]], uwagi, STAN_23)


# ================================================================ 37. kolejnosc_zwrotow_emerytura
@_z_portalem
def kolejnosc_zwrotow_emerytura(args: dict) -> dict:
    kapital = _liczba(args, "kapital", minimum=1000, maksimum=1e9)
    if _jest(args, "wyplata_mies") and _jest(args, "stopa_wyplaty"):
        raise ValueError("podaj `wyplata_mies` albo `stopa_wyplaty`, nie oba naraz")
    roczna = (12 * _liczba(args, "wyplata_mies", minimum=1, maksimum=1e8) if _jest(args, "wyplata_mies")
              else kapital * _stopa(_liczba(args, "stopa_wyplaty", 4, minimum=0.5, maksimum=20)))
    if roczna > 0.5 * kapital:
        raise ValueError("roczna wypłata to ponad połowa kapitału, więc pieniądze skończą się w dwa lata")
    bufor = _calkowita(args, "lat_bufora", 3, 1, 10)
    obl = _stopa(_liczba(args, "zwrot_obligacji_realny", 2, minimum=-5, maksimum=10))
    m = emerytura.realne_usa(1.0)
    if args.get("zwroty_realne") not in (None, "", []):
        if _jest(args, "rok_startu") or _jest(args, "lata"):
            raise ValueError("podaj `zwroty_realne` albo `rok_startu` i `lata`, nie oba naraz")
        zw = [_stopa(x) for x in _lista_liczb(args, "zwroty_realne", [], minimum=-95, maksimum=300)]
        if not 2 <= len(zw) <= 60:
            raise ValueError("`zwroty_realne`: od 2 do 60 lat")
        start, lata = None, len(zw)
    else:
        lata = _calkowita(args, "lata", 30, 2, 60)
        start = _calkowita(args, "rok_startu", max(min(1966, max(m) - lata + 1), min(m)), min(m), max(m))
        if start + lata - 1 > max(m):
            raise ValueError(f"dane kończą się na {max(m)} r., więc dla {lata} lat start najpóźniej w {max(m) - lata + 1} r.")
        zw = [m[start + k] for k in range(lata)]
    wynik = {"kapital": kapital, "wyplata_rok": roczna, "wyplata_mies": roczna / 12, "stopa_wyplaty": roczna / kapital, "lata": lata, "rok_startu": start,
             "sredni_zwrot_realny_rocznie": math.prod(1 + r for r in zw) ** (1 / lata) - 1, "zwroty_realne_proc": [100 * r for r in zw],
             "strategie": kolejnosc_zwrotow.porownaj(zw, kapital, roczna, bufor, obl),
             "wszystkie_starty_z_historii_USA": kolejnosc_zwrotow.okna(lata, kapital, roczna, bufor, obl)}
    uwagi = ["Obie kolejności mają te same stopy zwrotu i tę samą średnią. Różni je tylko to, czy słabe lata są na początku, czy na końcu.",
             "Kwoty po inflacji, wypłata na początku roku, co roku tyle samo. Bez podatku i opłat, czyli jak na IKE po 60. urodzinach.",
             f"`bufor_obligacji`: w obligacjach leżą wypłaty na {bufor} {'rok' if bufor == 1 else 'lata' if bufor < 5 else 'lat'}; po roku spadku akcji wypłata idzie z bufora, po roku wzrostu akcje go "
             "uzupełniają. `staly_podzial`: tyle samo obligacji na starcie, ale proporcja wraca co roku.",
             "`pasmo_wyplat`: wypłata rośnie i spada razem z portfelem, najwyżej o 15% od pierwszej.",
             "Obligacje dają stały zwrot ponad inflację. To założenie, nie historia.",
             "Historia to akcje i inflacja w USA, w dolarach. Dla złotego nie ma tak długich danych. Przeszłość nie gwarantuje przyszłości."]
    return _odp(wynik, emerytura.ZRODLA_DANYCH, uwagi, STAN_23)


# ================================================================ 38. coast_fire_pl
@_z_portalem
def coast_fire_pl(args: dict) -> dict:
    wiek = _calkowita(args, "wiek", None, 16, 74)
    cel = _calkowita(args, "wiek_docelowy", 60, 30, 75)
    w_zus = _calkowita(args, "wiek_emerytury_zus", 65, 60, 75)
    if cel <= wiek:
        raise ValueError("`wiek_docelowy` musi być wyższy niż `wiek`")
    konto = _wybor(args, "konto", coast.KONTA, "ike")
    barista = _liczba(args, "dochod_barista_mies", minimum=0, maksimum=1e7) if _jest(args, "dochod_barista_mies") else None
    wydatki = _liczba(args, "wydatki_mies", minimum=1, maksimum=1e7)
    zus = _liczba(args, "emerytura_zus_mies", 0, minimum=0, maksimum=1e6)
    d = coast.policz(wiek, cel, w_zus, wydatki, zus, _liczba(args, "kapital_teraz", 0, minimum=0, maksimum=1e10),
                     _liczba(args, "wplata_mies", 0, minimum=0, maksimum=1e8), _stopa(_liczba(args, "zwrot_realny", 4, minimum=0, maksimum=12)),
                     _stopa(_liczba(args, "stopa_wyplaty", 4, minimum=1, maksimum=10)), konto, _stopa(_liczba(args, "inflacja", 2.5, minimum=0, maksimum=20)), barista)
    wynik = {"wiek": wiek, "wiek_docelowy": cel, "wiek_emerytury_zus": w_zus, "wydatki_mies": wydatki, "emerytura_zus_mies": zus, "konto": konto, **d}
    uwagi = ["Wszystkie kwoty są w cenach z dziś i na rękę. Zwrot realny to zwrot ponad inflację, stały co roku. To założenie, nie prognoza.",
             "`coast_dzis`: tyle musisz mieć teraz, żeby bez nowych wpłat dojść do kapitału na emeryturę.",
             f"Od {cel} do {w_zus} lat portfel pokrywa całe wydatki, a potem tylko to, czego nie da ZUS." if cel < w_zus
             else "Portfel pokrywa to, czego nie da ZUS.",
             "Emeryturę na rękę podajesz Ty, najlepiej policzoną w `policz_luke_zus`. Gdy wcześniej przestaniesz płacić składki, będzie niższa.",
             {"ike": "IKE: bez podatku po 60. urodzinach. Limit wpłat w 2027 r. to 30 099 zł, tego nie pilnujemy.",
              "ikze": "IKZE: 10% od wypłaty po 65. urodzinach. Ulgi w PIT przy wpłatach nie doliczamy, limitu wpłat nie pilnujemy.",
              "oki": "OKI: podatek 0,71% rocznie od całej wartości, bez zwolnienia do 100 000 zł, więc wynik jest ostrożny.",
              "zwykle": "Zwykłe konto: Belka 19% od zysku przy wypłacie. Dzisiejszy kapitał liczymy jako wpłacony w całości."}[konto]]
    if barista is not None:
        uwagi.append("Barista: do wieku docelowego pracujesz za podany dochód, portfel dopłaca brakującą część wydatków, a nowych wpłat już nie ma.")
    if (konto == "ike" and cel < 60) or (konto == "ikze" and cel < 65):
        uwagi.append(f"Uwaga: z {konto.upper()} bez utraty korzyści podatkowych wypłacisz dopiero po {60 if konto == 'ike' else 65}. urodzinach.")
    return _odp(wynik, [oki.ZRODLA_OKI["PIT"], oki.ZRODLA_OKI["BELKA"], oki.ZRODLA_OKI["ART25"], "Reguła stałej stopy wypłat: Bengen (1994)"], uwagi, STAN_23)


# ================================================================ 39. obligacje_drabina
@_z_portalem
def obligacje_drabina(args: dict) -> dict:
    if _jest(args, "doplyw_mies") == _jest(args, "kwota"):
        raise ValueError("podaj jedno z dwojga: `doplyw_mies` (ile chcesz dostawać co miesiąc) albo `kwota` (do rozłożenia na raty wykupów)")
    infl = _stopa(_liczba(args, "inflacja", 2.5, minimum=0, maksimum=20))
    konto = _wybor(args, "konto", ("zwykle", "ike"), "zwykle")
    if _jest(args, "doplyw_mies"):
        kod = _wybor(args, "kod", drabina.BEZ_800, "EDO")
        wynik = {"tryb": "staly_doplyw", "konto": konto, "inflacja": infl, "doplyw_mies": _liczba(args, "doplyw_mies", minimum=1, maksimum=1e6),
                 **drabina.na_doplyw(kod, _liczba(args, "doplyw_mies"), infl, konto)}
        uwagi = ["Kupujesz co miesiąc tyle samo sztuk. Gdy pierwsza seria dojdzie do wykupu, co miesiąc wraca kolejna.",
                 "`wydajesz_caly_wykup`: dopływ trwa tak długo, jak długo kupowałeś. `drabina_odnawia_sie_sama`: kapitał powiększony o inflację wraca "
                 "w nowe obligacje, a wydajesz tylko zysk ponad inflację. Puste pole oznacza, że po inflacji i podatku zysku nie ma."]
        if obligacje.obligacja(kod)["wyplata"] != "wykup":
            uwagi.append(f"{kod} wypłaca odsetki po drodze. Tu doliczamy je do wykupu, bez dalszego oprocentowania.")
    else:
        kwota = _liczba(args, "kwota", minimum=100, maksimum=1e9)
        kody = args.get("kody") or ["OTS", "TOS", "COI", "EDO"]
        if not isinstance(kody, list) or not all(isinstance(k, str) and k in drabina.BEZ_800 for k in kody) or len(set(kody)) != len(kody):
            raise ValueError(f"`kody`: lista bez powtórzeń z {', '.join(drabina.BEZ_800)}")
        if kwota < 100 * len(kody):
            raise ValueError("za mała kwota: na każdą serię potrzeba co najmniej 100 zł")
        wydatek = _liczba(args, "nagly_wydatek", 0.2 * kwota, minimum=0, maksimum=1e9)
        wynik = {"tryb": "rozlozona_kwota", "konto": konto, "inflacja": infl, "kwota": kwota,
                 **drabina.rozloz(kwota, kody, infl, konto, wydatek, _calkowita(args, "wydatek_po_miesiacach", 12, 1, 120))}
        uwagi = ["Kwota dzieli się na równe części, po jednej na serię. Przy nagłym wydatku najpierw idą obligacje z najniższą opłatą za wykup.",
                 "Serię, która skończyła się przed wydatkiem, liczymy po kwocie z wykupu, bez odsetek za czas po nim."]
    uwagi += [f"Wszystkie zakupy na warunkach z oferty MF na miesiąc {obligacje.OFERTA['miesiac']}. Oferta zmienia się co miesiąc, a inflacja to Twoje założenie.",
              "Belkę pobiera bank przy wypłacie, więc tych obligacji nie wpisujesz do PIT-38. Na IKE podatku nie ma; limitu wpłat nie pilnujemy.",
              "OKI: obligacje do 25 000 zł średniej wartości są bez podatku. Tę wersję policzy `porownaj_obligacje_skarbowe`."]
    return _odp(wynik, [obligacje.OFERTA["zrodlo"] + f" (oferta {obligacje.OFERTA['miesiac']})", oki.ZRODLA_OKI["BELKA"], oki.ZRODLA_OKI["ART26"]], uwagi, STAN_23)


# ================================================================ definicje dla tools/list
_LICZBA = {"type": "number"}
# ================================================================ 42. majatek_netto_percentyl_nbp
@_z_portalem
def majatek_netto_percentyl_nbp(args: dict) -> dict:
    aktywa, dlugi = _liczba(args, "aktywa", minimum=0, maksimum=1e12), _liczba(args, "dlugi", 0, minimum=0, maksimum=1e12)
    netto, ceny = aktywa - dlugi, tlo.ceny_od_badania()
    wtedy = netto / ceny
    (z, granica), (bez, bez_granica) = tlo.percentyl(wtedy), tlo.percentyl(netto)

    def slowa(p, g):
        return "mniej niż 10%" if g and p < 0.5 else "ponad 90%" if g else f"ok. {round(100 * p)}%"
    wynik = {"majatek_netto": netto, "badanie": MAJATEK_OPIS, "ceny_od_badania": ceny, "ceny_do_miesiaca": tlo.CENY_STAN, "majatek_w_zlotych_z_2016": wtedy,
             "gospodarstw_z_mniejszym_majatkiem": {"po_uwzglednieniu_inflacji": z, "tylko_granica": granica, "opis": slowa(z, granica)},
             "bez_poprawki_na_inflacje": {"czesc": bez, "tylko_granica": bez_granica, "opis": slowa(bez, bez_granica)},
             "mediana_polska_2016": tlo.DECYLE[4], "mediana_polska_w_dzisiejszych_cenach": tlo.DECYLE[4] * ceny, "decyle_polska_2016": tlo.DECYLE,
             "z_czego_sklada_sie_majatek_proc": tlo.MAJATEK["struktura_aktywow_proc"], "odsetek_gospodarstw_ktore_maja": tlo.MAJATEK["odsetek_gospodarstw_ktore_maja"]}
    uwagi = ["Badanie jest z jesieni 2016 r. Nowszych takich danych dla Polski nie ma: w następnych rundach badania Polski zabrakło.",
             f"Twoją kwotę dzielimy przez {ceny:.2f}".replace(".", ",") + ", bo o tyle wzrosły ceny w sklepach (GUS). Mieszkania podrożały mocniej, więc właściciel mieszkania może wypaść tu za wysoko.",
             "Majątek liczy się na całe gospodarstwo domowe, a nie na osobę: mieszkanie, auto, firma i oszczędności minus wszystkie długi.",
             "Badanie podaje progi co 10%. Między nimi liczymy po linii prostej, a poniżej 10% i powyżej 90% podajemy tylko granicę.",
             "Kwoty z badania są w euro. Na złote przeliczyliśmy je średnim kursem NBP z września, października i listopada 2016 r. (4,3394 zł)."]
    return _odp(wynik, ["Household Finance and Consumption Survey 2017, tablice EBC; badanie w Polsce: NBP i GUS, wrzesień-listopad 2016 (https://www.ecb.europa.eu/stats/ecb_surveys/hfcs/html/index.en.html), odczyt 23.12.2026",
                        "NBP, kursy średnie euro, tabela A (https://api.nbp.pl/)", "GUS, wskaźniki cen towarów i usług konsumpcyjnych (https://stat.gov.pl/)"], uwagi, STAN_23)


MAJATEK_OPIS = "Badanie zasobności gospodarstw domowych, NBP i GUS, jesień 2016 r."


# ================================================================ 43. polska_vs_ue_eurostat
@_z_portalem
def polska_vs_ue_eurostat(args: dict) -> dict:
    wskaznik = _wybor(args, "wskaznik", tuple(tlo.UE["wskazniki"]))
    kraje = args.get("kraje")
    if kraje in (None, "", []):
        kraje = ["DE", "CZ", "UE"]
    if not isinstance(kraje, list) or not all(isinstance(k, str) and k.upper() in tlo.KRAJE for k in kraje):
        raise ValueError(f"`kraje`: lista z {', '.join(tlo.KRAJE)}")
    kraje = list(dict.fromkeys(k.upper() for k in kraje))
    wynik = {"wskaznik": wskaznik, **tlo.porownaj_ue(wskaznik, kraje)}
    uwagi = {"stopa_oszczednosci": ["Oszczędności brutto domów razem z organizacjami non-profit, jako część dochodu do dyspozycji. To także spłata kapitału kredytu i zakup mieszkania."],
             "pkb_na_osobe_pps": ["PKB na osobę mierzy produkcję kraju. Poziom życia domów lepiej pokazuje `spozycie_na_osobe_pps`."],
             "koszt_mieszkania": ["Czynsz albo odsetki od kredytu, media i utrzymanie. W Polsce wynik obniża duża liczba mieszkań bez kredytu."],
             "przeciazeni_kosztem_mieszkania": ["Osoby, u których mieszkanie zabiera ponad 40% dochodu, po odjęciu dodatków mieszkaniowych."]}.get(wskaznik, [])
    uwagi = [*uwagi, "Dane roczne. Eurostat poprawia je wstecz. Litery w `zmiany_metody_i_dane_wstepne`: b = zmiana metody, p = dane wstępne, e = szacunek.",
             "`zmiana` i różnice są w tej samej jednostce co wskaźnik: przy procentach to punkty procentowe."]
    return _odp(wynik, [f"Eurostat, CC BY 4.0 ({tlo.UE['pochodzenie'][tlo.UE['wskazniki'][wskaznik]['z']]['zrodlo_pierwotne_url']}), odczyt 23.12.2026"], uwagi, STAN_23)


# ================================================================ 44. percentyl_zarobkow_gus
@_z_portalem
def percentyl_zarobkow_gus(args: dict) -> dict:
    kwota = _liczba(args, "kwota", minimum=1, maksimum=1e7)
    typ = _wybor(args, "typ", ("brutto", "netto"), "brutto")
    brutto = kwota if typ == "brutto" else luka_zus.brutto_z_netto(kwota)
    czesc, gdzie = rejestry.miejsce(brutto)
    opis = {"minimalna": f"Płaca minimalna albo mniej: tyle zarabia {_proc(100 * czesc)}% zatrudnionych", "gora": "wśród 10% najlepiej zarabiających",
            "srodek": f"ok. {round(100 * czesc)}% zatrudnionych zarabia mniej"}[gdzie]
    z = rejestry.ZAROBKI

    def obok(mediana):
        return {"mediana_brutto": mediana, "roznica_zl": brutto - mediana, "roznica": brutto / mediana - 1}
    wynik = {"brutto_mies": brutto, "okres_danych": z["okres"], "miejsce_w_polsce": {"zarabia_mniej": czesc, "tylko_granica": gdzie != "srodek", "opis": opis},
             "wobec_mediany_w_polsce": obok(rejestry.MEDIANA), "srednia_w_polsce": z["srednia"], "progi_co_10_proc": z["decyle"]}
    uwagi = ["GUS liczy tylko umowy o pracę i służbę (wojsko, policja). Zleceń, umów o dzieło i własnych firm tu nie ma.",
             "GUS podaje progi co 10%. Między nimi prowadzimy gładką krzywą, więc wynik w środku to przybliżenie."]
    if _jest(args, "powiat"):
        p = _powiat(args)
        wynik["wobec_mediany_w_powiecie"] = {"powiat": rejestry.pelna_nazwa(p), **obok(p["mediana_zl"])}
        uwagi.append("Dla powiatu GUS podaje medianę i średnią, bez progów. Nie da się policzyć, jaka część powiatu zarabia mniej.")
    if _jest(args, "wiek"):
        w = _wybor(args, "wiek", tuple(rejestry.WIEK))
        wynik["wobec_mediany_w_wieku"] = {"wiek": rejestry.WIEK[w], **obok(z["wiek"][rejestry.WIEK[w]])}
    if typ == "netto":
        uwagi.append("Kwotę na rękę przeliczamy na brutto według stawek na 2027 rok: jeden etat, zwykłe koszty, bez PPK i ulg.")
    return _odp(wynik, [_zrodlo_gus(z)], uwagi, STAN_23)


def _proc(x: float) -> str:
    return f"{x:.1f}".replace(".", ",").removesuffix(",0")


def _zrodlo_gus(z: dict) -> str:
    return f"GUS, Rozkład wynagrodzeń w gospodarce narodowej, czerwiec 2026 r. ({z['zrodlo_pierwotne_url']}), odczyt 23.12.2026"


def _powiat(args: dict) -> dict:
    v = args.get("powiat")
    if not isinstance(v, str) or not v.strip():
        raise ValueError("`powiat`: nazwa powiatu albo miasta na prawach powiatu, np. Radom, powiat radomski, bielski (śląskie), albo kod TERYT z 4 cyfr")
    p = rejestry.szukaj(v)
    if not p:
        raise ValueError(f"`powiat`: nie ma powiatu {v[:60]!r}. Podaj nazwę jak w urzędzie, np. Radom albo powiat radomski, albo kod TERYT z 4 cyfr")
    if len(p) > 1:
        raise ValueError("`powiat`: pasuje kilka, wybierz jeden: " + ", ".join(rejestry.pelna_nazwa(x) for x in p[:8]) + (" i inne" if len(p) > 8 else ""))
    return p[0]


# ================================================================ 45. powiat_finanse_gus
@_z_portalem
def powiat_finanse_gus(args: dict) -> dict:
    p, o = _powiat(args), rejestry.OKRESY
    pola = {"mediana_pensji_brutto_zl": ("mediana_zl", o["zarobki"]), "bezrobocie_proc": ("bezrobocie_proc", o["bezrobocie_mies_proc"]),
            "wiek_emerytalny_proc": ("poprodukcyjny_proc", o["poprodukcyjny_proc"]), "mediana_ceny_m2_zl": ("mediana_ceny_m2_zl", o["mediana_ceny_m2_zl"])}
    wynik = {"powiat": p["nazwa"], "wojewodztwo": p["wojewodztwo"], "teryt": p["teryt"], **{k: {"okres": okres, **rejestry.pozycja(p, pole)} for k, (pole, okres) in pola.items()},
             "srednia_pensja_brutto_zl": p["srednia_zl"], "mediana_pensji_w_polsce_zl": rejestry.MEDIANA, "metrow_za_roczna_pensje_brutto": 12 * p["mediana_zl"] / p["mediana_ceny_m2_zl"],
             "ludnosc": {"rok": o["ludnosc"], "osob": p["ludnosc"], "prognoza_2040": p["ludnosc_2040_prognoza"], "prognoza_2060": p["ludnosc_2060_prognoza"],
                         "zmiana_do_2060": p["ludnosc_2060_prognoza"] / p["ludnosc"] - 1}}
    uwagi = ["Miejsce 1 ma powiat z najwyższą wartością, także przy bezrobociu. `srodkowy_powiat`: połowa powiatów ma więcej, połowa mniej.",
             "Pensje według miejsca zamieszkania, tylko umowy o pracę i służba.", "Cena metra to mediana transakcji w całym powiecie, a nie tylko w jego największym mieście.",
             "Wiek emerytalny: kobiety od 60 lat, mężczyźni od 65 lat, jako część mieszkańców.", "Ludność w 2040 i 2060 r. to prognoza GUS, główny scenariusz."]
    g = rejestry.D["powiaty"]
    return _odp(wynik, [_zrodlo_gus(rejestry.ZAROBKI), f"GUS, Bank Danych Lokalnych, CC BY 4.0 ({g['zrodlo_pierwotne_url']}), odczyt 23.12.2026",
                        f"GUS, Prognoza ludności na lata 2023-2060 ({g['zrodlo_prognozy']}), odczyt 23.12.2026"], uwagi, STAN_23)


# ================================================================ 46. marza_bankow_nbp
@_z_portalem
def marza_bankow_nbp(args: dict) -> dict:
    kredyt = _wybor(args, "kredyt", ("mieszkaniowe", "konsumpcyjne"), "mieszkaniowe")
    mies = rejestry.MIESIACE
    do = args.get("do") or mies[-1]
    od = args.get("od") or do
    for k, v in (("od", od), ("do", do)):
        if v not in mies:
            raise ValueError(f"`{k}`: miesiąc od {mies[0]} do {mies[-1]}, np. 2026-10")
    if od > do:
        raise ValueError("`od` musi być przed `do`")
    kwota = _liczba(args, "kwota", 10_000, minimum=0, maksimum=1e12)
    r = rejestry.roznice(od, do, kredyt)
    ost = r["ostatni"]
    wynik = {"kredyt": kredyt, **r, "rok_odsetek_od_kwoty": {"kwota": kwota, "miesiac": ost["miesiac"], "lokata_brutto": kwota * ost["lokaty_proc"] / 100,
                                                           "lokata_po_belce": kwota * ost["lokaty_proc"] / 100 * (1 - oki.BELKA), "kredyt": kwota * ost["kredyty_proc"] / 100}}
    uwagi = ["Oprocentowanie w procentach: średnia ze wszystkich nowych umów w bankach, razem z promocjami. To nie jest oferta żadnego banku.",
             "Różnica to nie zysk banku. Bank płaci z niej podatek, pracowników i kredyty, których nikt nie spłacił.",
             "Kredyt mieszkaniowy trwa zwykle dziesiątki lat, a lokata kilka miesięcy.",
             "`edo_pierwszy_rok_proc`: oprocentowanie nowych dziesięcioletnich obligacji EDO w pierwszym roku. Później zależy od inflacji.",
             "Odsetki od kwoty: rok przy stałym oprocentowaniu, bez spłaty kredytu w trakcie."]
    b = rejestry.D["banki"]
    return _odp(wynik, [f"NBP, statystyka stóp procentowych, tabele 2 i 4 ({b['zrodlo_pierwotne_url']}), odczyt 23.12.2026", "NBP, archiwum stóp (https://static.nbp.pl/dane/stopy/stopy_procentowe_archiwum.xml), odczyt 23.12.2026",
                        f"Ministerstwo Finansów, obligacje detaliczne ({b['zrodlo_obligacji']}), odczyt 23.12.2026", oki.ZRODLA_OKI["BELKA"]], uwagi, STAN_23)


# ================================================================ 47. czy_dostales_podwyzke_gus
@_z_portalem
def czy_dostales_podwyzke_gus(args: dict) -> dict:
    rok = _calkowita(args, "rok_od", minimum=podwyzka.OD_ROKU, maksimum=int(podwyzka.DO[:4]))
    mies = _calkowita(args, "miesiac_od", 1, 1, 12)
    wtedy, dzis = _liczba(args, "pensja_kiedys", minimum=1, maksimum=1e7), _liczba(args, "pensja_dzis", minimum=0, maksimum=1e7)
    x = podwyzka.policz(rok, mies, wtedy, dzis)
    r = x["zmiana_po_inflacji"]
    ile = "tyle samo co wtedy" if abs(r) < 0.0005 else f"o {_proc(100 * abs(r))}% {'więcej' if r > 0 else 'mniej'} niż wtedy"
    wynik = {"od": f"{rok}-{mies:02d}", "do": podwyzka.DO, "pensja_kiedys": wtedy, "pensja_dzis": dzis, **x, "zdanie": f"Za dzisiejszą pensję kupisz {ile}."}
    uwagi = ["Podaj obie kwoty tak samo: obie na rękę albo obie brutto.",
             "Ceny to średni koszyk GUS. Jeśli wydajesz głównie na jedzenie albo czynsz, Twoje ceny mogły rosnąć inaczej.",
             "Pełne lata liczymy ze wskaźnika GUS rok do roku, a resztę miesięcy ze wskaźników miesięcznych."]
    return _odp(wynik, [f"GUS, miesięczne wskaźniki cen towarów i usług konsumpcyjnych ({podwyzka.D['zrodlo']}), odczyt 23.12.2026"], uwagi, STAN_23)


# ================================================================ 48. koszt_godziny_zycia
@_z_portalem
def koszt_godziny_zycia(args: dict) -> dict:
    netto = _liczba(args, "netto", minimum=1, maksimum=1e7)
    godziny = _liczba(args, "godziny_tygodniowo", 40, minimum=1, maksimum=120)
    dojazd = _liczba(args, "dojazd_min_dziennie", 0, minimum=0, maksimum=600)
    koszty = _liczba(args, "koszty_pracy_mies", 0, minimum=0, maksimum=1e7)
    cena = _liczba(args, "koszt_zakupu", minimum=0, maksimum=1e9)
    platnosc = _wybor(args, "platnosc", ("raz", "raty", "abonament"), "raz")
    rat = _calkowita(args, "liczba_rat", None, 2, 180) if platnosc == "raty" else 1
    suma = cena * (12 if platnosc == "abonament" else rat)
    wynik = {"netto": netto, "koszt_zakupu": cena, **podwyzka.godzina(netto, godziny, dojazd, koszty, suma)}
    if platnosc != "raz":
        n = 180 if platnosc == "abonament" else rat
        wynik |= {"platnosc": platnosc, "zaplacisz_razem" if platnosc == "raty" else "zaplacisz_w_rok": suma, "wplacone_przez_15_lat": cena * n, "warte_za_15_lat": sum(cena * 1.05 ** ((180 - k) / 12) for k in range(1, n + 1))}
    uwagi = ["Zwykła stawka to pensja podzielona przez 168 godzin. Prawdziwa odejmuje od pensji koszty pracy i dolicza dojazdy do czasu.",
             "Miesiąc ma średnio 52/12 tygodnia, a tydzień 5 dni pracy. Dzień to dzień pracy razem z dojazdem.",
             "`warte_za_15_lat`: ta sama kwota po 15 latach przy zysku 5% rocznie ponad inflację. To założenie, nie prognoza."]
    if platnosc == "abonament":
        uwagi.append("Przy abonamencie godziny, dni i miesiące dotyczą jednego roku, a `warte_za_15_lat` zakłada, że cena rośnie razem z innymi cenami.")
    return _odp(wynik, ["Rachunek na danych użytkownika, bez danych zewnętrznych"], uwagi, STAN_23)


# ================================================================ 49. kula_sniezna_vs_lawina
def _dlugi(args) -> list:
    v = args.get("dlugi")
    if not isinstance(v, list) or not 1 <= len(v) <= 30 or not all(isinstance(x, dict) for x in v):
        raise ValueError("`dlugi`: lista od 1 do 30 długów, np. [{\"nazwa\": \"karta\", \"saldo\": 6000, \"oprocentowanie\": 14.5, \"rata\": 250}]")
    w = []
    for i, x in enumerate(v, 1):
        try:
            w.append({"nazwa": str(x.get("nazwa") or f"dług {i}")[:60], "saldo": round(_liczba(x, "saldo", minimum=0.01, maksimum=1e8), 2),
                      "oprocentowanie": round(_stopa(_liczba(x, "oprocentowanie", minimum=0, maksimum=100)), 8), "rata": round(_liczba(x, "rata", minimum=0, maksimum=1e8), 2)})
        except ValueError as e:
            raise ValueError(f"dług {i}: {e}") from None
    return w


@_z_portalem
def kula_sniezna_vs_lawina(args: dict) -> dict:
    lista = _dlugi(args)
    doplata = round(_liczba(args, "doplata_mies", 0, minimum=0, maksimum=1e8), 2)
    x = dlugi.porownaj(lista, doplata)

    def opis(w, kolejka=None):
        if w is None:
            return None
        d = {"miesiecy": w["miesiecy"], "odsetki": w["odsetki"], "ostatnia_rata": {lista[i]["nazwa"] if len({y["nazwa"] for y in lista}) == len(lista) else f"{i + 1}. {lista[i]['nazwa']}": k for i, k in enumerate(w["konce"])}}
        return d if kolejka is None else {"kolejnosc": [lista[i]["nazwa"] for i in kolejka], **d, "pierwszy_dlug_znika_po_mies": min(w["konce"])}
    lawina, kula = opis(x["lawina"], x["kolejnosc_lawina"]), opis(x["kula"], x["kolejnosc_kula"])
    wynik = {"co_miesiac_razem": x["budzet"], "dlug_razem": round(sum(d["saldo"] for d in lista), 2), "same_raty": opis(x["raty"]), "lawina": lawina, "kula_sniezna": kula,
             "lawina_taniej_o": round(kula["odsetki"] - lawina["odsetki"], 2) if lawina and kula else None}
    uwagi = ["Lawina: dopłata idzie najpierw na najwyżej oprocentowany dług. Kula śnieżna: najpierw na najmniejszy. W obu co miesiąc płacisz tyle samo, a rata spłaconego długu idzie na następny.",
             "`same_raty`: bez dopłaty i bez przenoszenia rat na kolejny dług.", "Oprocentowanie stałe, bez opłat i prowizji. Zanim nadpłacisz, sprawdź w umowie, czy bank bierze za to opłatę.",
             "Lawina zwykle kosztuje mniej, a kula śnieżna szybciej kończy pierwszy dług."]
    rosna = [d["nazwa"] for d in lista if d["rata"] <= round(d["saldo"] * d["oprocentowanie"] / 12, 2)]
    if rosna:
        uwagi.insert(0, "Rata nie pokrywa odsetek albo pokrywa tylko odsetki: " + ", ".join(rosna) + ". Bez dopłaty ten dług nie maleje.")
    if not (lawina and kula):
        uwagi.insert(0, "Przy tej kwocie co miesiąc długi nie kończą się nawet po 50 latach.")
    return _odp(wynik, ["Rachunek na danych użytkownika, bez danych zewnętrznych"], uwagi, STAN_23)


# ================================================================ 50. koszty_tfi_oficjalne_kid
@_z_portalem
def koszty_tfi_oficjalne_kid(args: dict) -> dict:
    kat = args.get("kategoria")
    if not isinstance(kat, str) or kat not in tfi.MEDIANY:
        raise ValueError("`kategoria`: " + " | ".join(tfi.MEDIANY) + ". Pojedynczych funduszy tu nie ma: koszt swojego przepisz z jego KID do `oplata_funduszu`")
    kwota = _liczba(args, "kwota", 10_000, minimum=1, maksimum=1e9)
    lata = _calkowita(args, "lata", 10, 1, 50)
    zwrot = _stopa(_liczba(args, "zwrot_przed_kosztami", 5, minimum=-50, maksimum=50))
    med = tfi.koszt_po_latach(tfi.MEDIANY[kat], kwota, lata, zwrot)
    wynik = {"kategoria": tfi.NAZWY_MEDIAN[kat], "mediana_kosztu_rocznego_proc": round(100 * tfi.MEDIANY[kat], 2), "towarzystw_w_danych": tfi.TOWARZYSTW, "kwota": kwota, "lata": lata,
             "fundusz_z_mediana": med, "mediany_wszystkich_kategorii_proc": {tfi.NAZWY_MEDIAN[k]: round(100 * v, 2) for k, v in tfi.MEDIANY.items()}}
    if _jest(args, "oplata_funduszu"):
        moj = tfi.koszt_po_latach(_stopa(_liczba(args, "oplata_funduszu", minimum=0, maksimum=30)), kwota, lata, zwrot)
        wynik |= {"twoj_fundusz": moj, "twoj_koszt_minus_mediana_pp": round(100 * (moj["koszt_roczny"] - med["koszt_roczny"]), 4), "twoj_koszt_razem_minus_mediana_zl": moj["koszt_razem"] - med["koszt_razem"]}
    uwagi = ["To mediany z funduszy 12 towarzystw, a nie z całego rynku. Połowa tych funduszy kosztuje więcej, połowa mniej.",
             "Koszt roczny to koszty bieżące, transakcyjne i opłata za wynik razem, z dokumentów KID. Bez opłaty za wejście i wyjście.",
             "Koszt swojego funduszu znajdziesz w jego KID, w tabeli „Struktura kosztów”. KID jest na stronie towarzystwa.",
             f"Zwrot przed kosztami {_proc(100 * zwrot)}% rocznie to założenie. Bez podatku."]
    return _odp(wynik, ["Dokumenty KID ze stron 12 towarzystw funduszy inwestycyjnych, stan 23.12.2026; mediany policzone z tych dokumentów"], uwagi, STAN_23)


# ================================================================ 51. jdg_vs_spolka_2027
@_z_portalem
def jdg_vs_spolka_2027(args: dict) -> dict:
    przychod = _liczba(args, "przychod_rok", minimum=1, maksimum=1e8)
    koszty = _liczba(args, "koszty_rok", 0, minimum=0, maksimum=1e8)
    na_zycie = _liczba(args, "na_zycie_mies", minimum=0, maksimum=1e7)
    ksiegowosc = _liczba(args, "ksiegowosc_spolki_mies", 1200, minimum=0, maksimum=1e6)
    wspolnicy = _wybor(args, "wspolnicy", ("jeden", "kilku"), "jeden")
    _, zus, stawka = _jdg_opcje(args, "ryczalt")
    x = spolka.porownaj(przychod, koszty, na_zycie, zus, stawka, wspolnicy, ksiegowosc)
    pola = {"podatki": "podatki_i_skladki", "majatek": "zostaje_razem", "zostaje": "w_tym_po_wydatkach_na_zycie", "po_wyplacie": "na_reke_gdy_wyplacisz_wszystko", "brak": "brakuje_do_kwoty_na_zycie",
            "podatek_spolki": "podatek_spolki", "podatek_od_dywidendy": "podatek_od_dywidendy", "dywidenda": "dywidenda"}
    wynik = {"przychod_rok": przychod, "koszty_rok": koszty, "na_zycie_rok": 12 * na_zycie,
             "warianty": {k: None if v is None else {"nazwa": spolka.NAZWY[k], **{pola[a]: b for a, b in v.items()}} for k, v in x["warianty"].items()},
             "skladki_wspolnika_rok": x["skladki_wspolnika"], "najwiecej_zostaje_dzis": spolka.NAZWY[x["najlepsza_teraz"]],
             "najwiecej_po_wyplacie_wszystkiego": spolka.NAZWY[x["najlepsza_po_wyplacie"]]}
    uwagi = ["Symulacja edukacyjna na jeden rok. Zanim zmienisz formę firmy, porozmawiaj z doradcą podatkowym.",
             "`zostaje_razem` to pieniądze na życie razem z zyskiem zostawionym w firmie. Zysk w spółce nie jest jeszcze Twój: przy wypłacie zapłacisz podatek. Dlatego patrz też na `na_reke_gdy_wyplacisz_wszystko`.",
             "Ze spółki wypłacasz tu tylko dywidendę, bez pensji i umów ze spółką. Zwykle dostajesz ją dopiero po zamknięciu roku.",
             "Estoński CIT ma warunki, między innymi zatrudnienie: zwykle 3 osoby na etat, mała firma na start 1 osobę, a nowa firma ma czas na zatrudnianie. Pensje wpisz w koszty. Wybierzesz go tylko od początku roku podatkowego.",
             "Estoński CIT 10% to podatek od wypłaconej dywidendy. Razem z PIT wychodzi 20% dywidendy, czyli ok. 18% zysku (dla dużych firm 25% i ok. 21%).",
             f"Księgowość spółki {ksiegowosc:g} zł miesięcznie to założenie, doliczone do kosztów. Jeśli w kosztach masz już księgowość firmy, odejmij ją.",
             "Jedyny wspólnik płaci pełny ZUS i zdrowotną od średniej płacy, bez ulgi na start. Przy kilku wspólnikach składek nie ma, ale ZUS może uznać, że wspólnik z symbolicznym udziałem to tylko pozór.",
             "CIT 9% i estoński 10% zależą od limitu 2 mln euro. Liczymy 8 754 000 zł po kursie NBP z 1.10.2026. Limit przychodu dla CIT 9% liczy się po kursie z pierwszego dnia roboczego 2027 r., więc może wyjść trochę inny. "
             "O tym, czy firma jest mała, decyduje sprzedaż z VAT z poprzedniego roku. Tu porównujemy z limitem przychód z tego roku.",
             f"JDG: {_ZUS_JDG[zus]}, stawka ryczałtu {100 * stawka:g}%. Stawka zależy od rodzaju usług."]
    if x["warianty"]["ryczalt"] is None:
        uwagi.append("Ryczałtu nie ma, bo przychód jest ponad limit 2 mln euro.")
    z = oki.ZRODLA_OKI
    return _odp(wynik, [z["CIT"], z["PIT-SPOLKA"], z["ZUS-WSPOLNIK"], z["ZUS-2027"], z["GUS-SREDNIA"], z["PIT"]], uwagi, STAN_23)


# ================================================================ 52. timing_vs_dca_pln
@_z_portalem
def timing_vs_dca_pln(args: dict) -> dict:
    start = _calkowita(args, "rok_startu", 2000, timing.OD, timing.DO)
    lata = _calkowita(args, "lata", min(15, timing.DO - start + 1), 1, timing.DO - timing.OD + 1)
    if start + lata - 1 > timing.DO:
        raise ValueError(f"pełne lata danych kończą się na {timing.DO} r., więc dla startu w {start} r. podaj najwyżej {timing.DO - start + 1} lat")
    wplata = _liczba(args, "wplata_roczna", 12_000, minimum=1, maksimum=1e9)
    spadek = _stopa(_liczba(args, "spadek", 20, minimum=1, maksimum=90))
    x = timing.policz(start, lata, wplata, spadek)
    ceny = 1 + x["ceny_wzrosly"]
    wynik = {"rok_startu": start, "lata": lata, "wplacone": x["wplacone"], "sposoby": {k: {"opis": n + (f" o {_proc(100 * spadek)}%" if k == "czekanie" else ""), "na_koniec": x[k], "po_inflacji": x[k] / ceny} for k, n in timing.SPOSOBY.items()},
             "miesiecy_z_cena_po_spadku": x["miesiecy_po_spadku"], "ceny_wzrosly": x["ceny_wzrosly"], "roznica_co_miesiac_minus_czekanie": x["co_miesiac"] - x["czekanie"],
             "wszystkie_starty_z_tyloma_latami": timing.wszystkie_starty(lata, spadek)}
    uwagi = ["Co roku w styczniu dostajesz tę samą kwotę. Zanim kupisz, pieniądze zarabiają stopę NBP. Zwykłe konto w banku płaciło mniej.",
             "Akcje to S&P 500 z dywidendami w złotych, na średnich miesięcznych. Dołka i szczytu z jednego dnia tu nie widać.",
             "Najtańszy i najdroższy miesiąc roku znamy dopiero po fakcie. To granice, a nie plan.",
             "Czekanie: kupujesz za wszystko, gdy cena jest niżej od szczytu z całego okresu o podany procent. Jeśli spadku nie było, pieniądze zostają w gotówce.",
             "`wszystkie_starty_z_tyloma_latami`: okresy nakładają się na siebie, więc nie są niezależnymi próbami.",
             "Bez podatku, opłat i kosztów wymiany waluty. Wyniki z przeszłości nie gwarantują przyszłych."]
    h = timing.H
    return _odp(wynik, [f"{h['podpis_autora']['tekst']} ({h['podpis_autora']['link']})", *[f"{z['instytucja']}, {z['co']} ({z['url']})" for z in h["zrodla"] if z["instytucja"] in ("NBP", "GUS")]], uwagi, STAN_23)


# ================================================================ 40. kolejnosc_wyplat_emerytura_60_90
_ZWOLNIENIE_OKI = {"akcje_i_etf_z_gpw": oki.LIMIT_LACZNY, "obligacje_i_lokaty": oki.LIMIT_OSZCZ, "bez_zwolnienia": 0.0}


@_z_portalem
def kolejnosc_wyplat_emerytura_60_90(args: dict) -> dict:
    kosz = args.get("koszyki")
    if not isinstance(kosz, dict) or not kosz:
        raise ValueError("`koszyki`: obiekt z kwotami na kontach, np. {\"zwykle\": 200000, \"oki\": 150000, \"ikze\": 80000, \"ike\": 300000}")
    obce = sorted(set(kosz) - {"zwykle", "zwykle_wplacone", "oki", "ikze", "ike"})
    if obce:
        raise ValueError(f"`koszyki`: nieznane konto {', '.join(map(str, obce))} (zwykle | zwykle_wplacone | oki | ikze | ike)")
    k = {x: _liczba(kosz, x, 0, minimum=0, maksimum=1e9) for x in ("zwykle", "oki", "ikze", "ike")}
    if sum(k.values()) <= 0:
        raise ValueError("`koszyki`: podaj kwotę większą od 0 na co najmniej jednym koncie")
    wplacone = _liczba(kosz, "zwykle_wplacone", k["zwykle"], minimum=0, maksimum=1e9)
    wiek = _calkowita(args, "wiek", 60, 60, 85)
    w_zus = _calkowita(args, "wiek_emerytury_zus", max(wiek, 65), 60, 90)
    infl = _stopa(_liczba(args, "inflacja", 2.5, minimum=0, maksimum=20))
    zwrot = _stopa(_liczba(args, "stopa_zwrotu", 5, minimum=-10, maksimum=20))
    aktywa_oki = _wybor(args, "aktywa_oki", tuple(_ZWOLNIENIE_OKI), "akcje_i_etf_z_gpw")
    wyplata = _liczba(args, "wyplata_miesieczna", minimum=1, maksimum=1e7)
    zus = _liczba(args, "emerytura_zus_mies", 0, minimum=0, maksimum=1e6)
    p = wyplaty.porownaj(wiek=wiek, zwykle=k["zwykle"], koszt=wplacone, w_oki=k["oki"], ikze=k["ikze"], ike=k["ike"], wyplata_mies=wyplata, zus_mies=zus,
                         wiek_zus=w_zus, zwrot=zwrot, inflacja=infl, zwolnienie_oki=_ZWOLNIENIE_OKI[aktywa_oki])
    st = {n: {"opis": wyplaty.STRATEGIE[n], "podatki_do_90_lat": x["podatki"], "podatki_do_90_lat_w_cenach_z_dzis": x["podatki_dzis"],
              "brakuje_pieniedzy_od_wieku": x["brakuje_od_wieku"], "starcza_na_lat": x["starcza_na_lat"], "zostaje_w_wieku_90_lat": x["zostaje"], "zostaje_w_cenach_z_dzis": x["zostaje_dzis"],
              "przebieg": [r for r in x["przebieg"] if (r["wiek"] - wiek) % 5 == 0 or r["wiek"] == 89]} for n, x in p["strategie"].items()}
    kwoty = [x["zostaje_dzis"] for x in p["strategie"].values()]
    wynik = {"koszyki": {**k, "zwykle_wplacone": wplacone}, "wiek": wiek, "wyplata_miesieczna": wyplata, "emerytura_zus_mies": zus, "wiek_emerytury_zus": w_zus,
             "stopa_zwrotu": zwrot, "inflacja": infl, "aktywa_oki": aktywa_oki, "strategie": st, "najlepsza": p["najlepsza"],
             "roznica_miedzy_najlepsza_i_najgorsza_w_cenach_z_dzis": max(kwoty) - min(kwoty)}
    uwagi = ["To symulacja trzech ustalonych kolejności, a nie porada podatkowa. Zwrot jest stały co roku i taki sam na każdym koncie. To założenie, nie prognoza.",
             "Wypłata jest na początku roku, na rękę, w cenach z dziś i rośnie z inflacją. Portfel pokrywa to, czego nie da ZUS.",
             "Zwykłe konto: 19% tylko od zysku w wypłacanej kwocie. IKZE: 10% od całej wypłaty, dostępne od 65 lat. IKE: bez podatku od 60 lat. "
             "Zakładamy, że warunek wpłat z ustawy masz spełniony.",
             f"OKI: podatek od średniej wartości ponad {zl_pelne(_ZWOLNIENIE_OKI[aktywa_oki])} zł rocznie, w 2027 r. 0,85%, potem 0,71% (przy stopie NBP 3,75%).".replace("100000", "100 000").replace("25000", "25 000"),
             "Najniższy podatek po drodze nie zawsze jest najlepszy: część podatku można tylko odłożyć. `zostaje_w_wieku_90_lat` jest już po podatku od wypłaty całości.",
             "`brakuje_pieniedzy_od_wieku`: pierwszy rok, w którym nie ma całej wypłaty. Sprawdzamy do 109 lat; puste pole oznacza, że do tego wieku nie zabrakło. "
             "`najlepsza`: ta, przy której pieniędzy starcza najdłużej, a przy remisie zostaje najwięcej."]
    if k["ikze"] and wiek < 65:
        uwagi.append("Przed 65. urodzinami nie wypłacisz części IKZE. Gdy inne konta są puste, liczymy zwrot całego IKZE z podatkiem według skali: 12% do 120 000 zł i 32% od nadwyżki. "
                     "To, co zostanie, trafia na zwykłe konto. Zakładamy, że kwotę wolną zużywa już inny dochód (art. 20 ust. 1 ustawy o PIT).")
    return _odp(wynik, [oki.ZRODLA_OKI["BELKA"], oki.ZRODLA_OKI["ART25"], oki.ZRODLA_OKI["MP-IKE"], oki.ZRODLA_OKI["PIT"]], uwagi, STAN_23)


# ================================================================ 41. prog_odwrocenia_porownania
def _prog_nadplata(a: dict) -> tuple:
    kap, n = _liczba(a, "saldo_kredytu", minimum=1, maksimum=1e9), int(round(_liczba(a, "lata_do_konca", minimum=1, maksimum=40) * 12))
    r, e = _stopa(_liczba(a, "oprocentowanie", minimum=0, maksimum=30)), _liczba(a, "nadwyzka_miesieczna", minimum=1, maksimum=1e7)
    pod = _wybor(a, "podatek_etf", ("koniec", "co_miesiac", "ike"), "koniec")

    def f(s):
        w = kredyt.nadplata_czy_etf(kap, r, n, e, s, pod)
        return w["etf"], w["nadplata"]
    return f, progi.rowno(0, 0.4, 20), "roczny zwrot ETF-u przed podatkiem", "ulamek", "ETF", "nadpłata kredytu"


def _prog_wynajem(a: dict) -> tuple:
    lata = _calkowita(a, "lata", 10, 1, 40)
    cena = _liczba(a, "cena_mieszkania", minimum=10_000, maksimum=1e8)
    baza = {k: v for k, v in a.items() if k not in ("lata", "czynsz_mies")}

    def f(cz):
        h = wynajem_vs_etf({**baza, "lata": [lata], "czynsz_mies": cz})["wynik"]["horyzonty"][f"{lata} lat"]
        return h["najem_nadwyzki_w_ETF"], h["ETF"]
    # na końcach siatki czynsz znaleziony przez samo narzędzie, więc wystarczą trzy punkty
    c = wynajem_vs_etf({**baza, "lata": [lata], "czynsz_mies": 0})["wynik"]["czynsz_rownowagi_z_ETF"]["czynsz_mies"]
    siatka = [0.0, cena * 0.05] if c is None else [0.0, max(c - 0.02, 0.0), c + 0.02, cena * 0.05]
    return f, siatka, "miesięczny czynsz dla właściciela", "zł", "mieszkanie na wynajem", "ETF"


def _prog_jdg(a: dict) -> tuple:
    brutto = _liczba(a, "pensja_brutto", minimum=1000, maksimum=100_000)
    koszty, zus = _liczba(a, "koszty_firmowe_mies", 0, minimum=0, maksimum=1e6), _wybor(a, "zus", ("start", "maly", "duzy"), "duzy")
    forma = _wybor(a, "forma", uop_jdg.FORMY, "liniowy")
    st = _stopa(_liczba(a, "stawka_ryczaltu", 12, minimum=2, maksimum=17))
    przerwy = a.get("urlop_i_choroba_bez_faktury", True)
    if not isinstance(przerwy, bool):
        raise ValueError("`urlop_i_choroba_bez_faktury` to true albo false")
    etat, czesc = uop_jdg.etat_z_przerwami(brutto, przerwy)["netto"], uop_jdg.czesc_przepracowana(przerwy)

    def f(x):
        return uop_jdg.rok_jdg(forma, 12 * x * czesc, 12 * koszty, zus, st)["netto"], etat
    return f, progi.rowno(brutto * 0.3, brutto * 4, 120), "miesięczna faktura bez VAT", "zł", f"działalność ({forma})", "umowa o pracę"


def _prog_auto(a: dict) -> tuple:
    def f(s):
        w = policz_leasing_co2_2027({**a, "stopa_alternatywna": 100 * s})["wynik"]
        return -w["leasing"]["koszt_na_reke_wartosc_biezaca"], -w["gotowka"]["koszt_na_reke_wartosc_biezaca"]
    return f, progi.rowno(0, 0.3, 30), "ile rocznie na rękę zarabia wolna gotówka", "ulamek", "leasing", "gotówka"


def _prog_oki(a: dict) -> tuple:
    zmienna = _wybor(a, "zmienna", ("kwota", "lata", "stopa_zwrotu"), "kwota")
    grupa = {"akcje_i_etf_z_gpw": "inw", "obligacje_i_lokaty": "oszcz", "bez_zwolnienia": "niekwal"}[_wybor(a, "aktywa", tuple(_ZWOLNIENIE_OKI), "akcje_i_etf_z_gpw")]
    d = {"kwota": _liczba(a, "kwota", None if zmienna != "kwota" else 0, minimum=1, maksimum=1e9) if zmienna != "kwota" else 0.0,
         "lata": _calkowita(a, "lata", 10, 1, 60), "stopa_zwrotu": _stopa(_liczba(a, "stopa_zwrotu", 7, minimum=-50, maksimum=50))}

    def f(x):
        e = {**d, zmienna: x}
        n = int(e["lata"])
        return oki.oki_konto(e["kwota"], e["stopa_zwrotu"], n, grupa)["wartosc_koncowa"], oki.zwykle_konto_akum(e["kwota"], e["stopa_zwrotu"], n)
    siatka = {"kwota": progi.ilorazowo(1000, 1e8, 60), "lata": list(range(1, 61)), "stopa_zwrotu": progi.rowno(0, 0.3, 60)}[zmienna]
    opis = {"kwota": ("jednorazowa wpłata", "zł"), "lata": ("liczba lat", "lata"), "stopa_zwrotu": ("roczny zwrot", "ulamek")}[zmienna]
    return f, siatka, *opis, "OKI", "IKE wypłacone przed 60. urodzinami albo zwykłe konto"


def _prog_lokata(a: dict) -> tuple:
    kod = _wybor(a, "kod", tuple(o["kod"] for o in obligacje.OBLIGACJE), "EDO")
    kwota, n = _liczba(a, "kwota", 10_000, minimum=100, maksimum=1e9), _calkowita(a, "miesiecy", 12, 1, 360)
    infl, konto = _stopa(_liczba(a, "inflacja", 2.5, minimum=-10, maksimum=50)), _wybor(a, "konto", ("zwykle", "ike"), "zwykle")
    obl = obligacje.symuluj_obligacje(obligacje.obligacja(kod), kwota, n, infl, konto)["koniec"]

    def f(s):
        return obligacje.symuluj_lokate(s, kwota, n, infl, konto)["koniec"], obl
    return f, progi.rowno(0, 0.6, 60), "oprocentowanie lokaty odnawianej co rok, przed podatkiem", "ulamek", "lokata", f"obligacje {kod}"


def _prog_dywidendy(a: dict) -> tuple:
    konto = _wybor(a, "konto", dywidendy.KONTA, "zwykle")

    def f(ter):
        w = policz_dywidendy_vs_etf({**{k: v for k, v in a.items() if k != "konto"}, "oplata_etf_pct": 100 * ter})["wynik"]["konta"][konto]
        return w["etf_akumulujacy"]["na_reke"], w["spolki_dywidendowe"]["na_reke"]
    return f, progi.rowno(0, 0.05, 25), "roczna opłata ETF-u", "ulamek", "ETF akumulujący", "spółki dywidendowe"


_PROGI = {"nadplata_vs_etf": _prog_nadplata, "wynajem_vs_etf": _prog_wynajem, "uop_vs_jdg": _prog_jdg, "leasing_vs_gotowka": _prog_auto, "oki_vs_ike": _prog_oki,
          "lokata_vs_obligacje": _prog_lokata, "dywidendy_vs_etf": _prog_dywidendy}
_PROGI_UWAGI = {
    "nadplata_vs_etf": "Próg dotyczy stałego zwrotu co roku. Nadpłata daje pewny wynik, a ETF nie.",
    "wynajem_vs_etf": "Porównanie z kupnem mieszkania na wynajem, a nie dla siebie. Pozostałe założenia opisuje `wynajem_vs_etf`.",
    "uop_vs_jdg": "Faktura, od której jedna wybrana forma działalności daje na rękę tyle co etat. Roczne progi zdrowotnej na ryczałcie mogą odwrócić wynik więcej niż raz.",
    "leasing_vs_gotowka": "Raty przeliczone na dziś tym, ile zarabia gotówka. Pozostałe założenia opisuje `policz_leasing_co2_2027`.",
    "oki_vs_ike": "Po 60. urodzinach IKE jest bez podatku, więc w limicie wpłat nigdy nie przegrywa z OKI. Próg dotyczy pieniędzy, które wypłacisz wcześniej: "
                  "wtedy od zysku na IKE płacisz 19%, tak jak na zwykłym koncie.",
    "lokata_vs_obligacje": "Inflacja jest Twoim założeniem i decyduje o wyniku obligacji COI, EDO, ROS i ROD.",
    "dywidendy_vs_etf": "Domyślnie spółki i ETF zarabiają tyle samo przed opłatami, więc próg pokazuje, ile może kosztować ETF, zanim zje przewagę na podatku."}


def _czytelnie(x: float, jednostka: str) -> str:
    if jednostka == "ulamek":
        return f"{100 * x:.2f}%".replace(".", ",")
    return f"{int(x)} lat" if jednostka == "lata" else f"{x:,.2f} zł".replace(",", " ").replace(".", ",")


@_z_portalem
def prog_odwrocenia_porownania(args: dict) -> dict:
    typ = _wybor(args, "typ", tuple(_PROGI))
    par = args.get("parametry")
    if par is None:
        par = {}
    if not isinstance(par, dict):
        raise ValueError("`parametry`: obiekt z danymi porównania")
    f, siatka, zmienna, jednostka, a, b = _PROGI[typ](par)

    def roznica(x):
        u, v = f(x)
        return u - v
    lista = []
    if jednostka == "lata":        # tylko pełne lata: próg to pierwszy rok z innym zwycięzcą
        znaki = [(x, roznica(x)) for x in siatka]
        poprz = 0
        for x, r in znaki:
            z = 0 if abs(r) < 0.005 else (1 if r > 0 else -1)
            if z and poprz and z != poprz:
                lista.append({"prog": x, "przed": poprz, "po": z})
            poprz = z or poprz
    else:
        lista = progi.szukaj(roznica, siatka)
    od, do = siatka[0], siatka[-1]
    wynik = {"typ": typ, "zmienna": zmienna, "jednostka": jednostka, "sprawdzony_zakres": {"od": od, "do": do}}
    if lista:
        g = lista[0]
        u, v = f(g["prog"])
        przed, po = (a, b) if g["przed"] > 0 else (b, a)
        wynik |= {"prog": g["prog"], "ponizej_wygrywa": przed, "powyzej_wygrywa": po, "roznica_przy_progu_zl": u - v, "kolejne_progi": [x["prog"] for x in lista[1:]],
                  "zdanie": (f"Od {_czytelnie(g['prog'], jednostka)} wygrywa: {po}." if jednostka == "lata"
                             else f"Wynik odwraca się przy {_czytelnie(g['prog'], jednostka)} ({zmienna}). Poniżej wygrywa: {przed}, powyżej: {po}.")}
    else:
        r = max((roznica(x) for x in siatka), key=abs)
        kto = None if abs(r) < 0.005 else a if r > 0 else b
        wynik |= {"prog": None, "ponizej_wygrywa": kto, "powyzej_wygrywa": kto, "roznica_przy_progu_zl": None, "kolejne_progi": [],
                  "zdanie": "W całym sprawdzonym zakresie wynik jest taki sam." if kto is None
                            else f"W całym sprawdzonym zakresie ({_czytelnie(od, jednostka)} - {_czytelnie(do, jednostka)}) nie przegrywa: {kto}."}
    uwagi = [_PROGI_UWAGI[typ], "Zmieniamy tylko jedno założenie, reszta zostaje taka, jak w `parametry` albo domyślna. To rachunek, nie prognoza."]
    if lista and jednostka == "zł" and abs(wynik["roznica_przy_progu_zl"]) > 1:
        uwagi.append("Przy tej kwocie wynik skacze, bo zmienia się próg składki albo podatku. Dlatego różnica przy progu nie jest zerem.")
    return _odp(wynik, [oki.ZRODLA_OKI["BELKA"], oki.ZRODLA_OKI["PIT"], oki.ZRODLA_OKI["ART25"]], uwagi, STAN_23)


NARZEDZIA = [
    {
        "name": "policz_oki_2027",
        "title": "Podatek OKI 2027 i 2028+",
        "description": "Liczy podatek od wartości aktywów na Osobistym Koncie Inwestycyjnym (OKI, Dz.U. 2026 poz. 1098): "
                       "średnią (art. 23, dzielnik 365/366), zwolnienia do 25 i do 100 tys. zł (art. 26), "
                       "podatek 2027 (0,85%, art. 43) i 2028+ (19% stopy NBP, w dół do 0,01 pp, art. 25), zaokrąglony "
                       "do pełnych złotych, oraz próg opłacalności nadwyżki vs zwykłe konto z Belką 19%. "
                       "Użyj zawsze, gdy ktoś pyta, ile zapłaci podatku na OKI.",
        "inputSchema": {"type": "object", "properties": {
            "srednia_oki25": {**_LICZBA, "description": "Średnia wartość w koszyku 25 tys. (PLN w banku, obligacje detaliczne), zł"},
            "srednia_oki100": {**_LICZBA, "description": "Średnia w koszyku 100 tys. (akcje PL, fundusze z klauzulą 70%, gotówka PLN u brokera), zł"},
            "srednia_bez_zwolnienia": {**_LICZBA, "description": "Średnia aktywów bez zwolnienia (ETF zagraniczny, akcje zagraniczne, waluty, ETC), zł"},
            "wyceny_dzienne": {"type": "object", "description": "Opcjonalnie: {oszcz|inw|niekwal: {wyceny: [...], wplaty: [...], wyplaty: [...]}} na każdy dzień roku"},
            "dni_roku": {"type": "integer", "enum": [365, 366], "default": 365},
            "stopa_ref_nbp": {**_LICZBA, "description": "Stopa referencyjna NBP z 31.10 roku poprzedniego dla 2028+ (domyślnie 3,75)", "default": 3.75},
        }},
    },
    {
        "name": "sprawdz_aktywo_w_oki",
        "title": "Koszyk aktywa na OKI",
        "description": "Zwraca koszyk podatkowy aktywa na OKI (limit 25 tys. zł / limit 100 tys. zł / bez zwolnienia / niedozwolone) z artykułem ustawy "
                       "Dz.U. 2026 poz. 1098 i statusem klauzuli 70% ze statutów BETA ETF (AgioFunds, stan 18.12.2026). "
                       "Przykłady: VWCE, BETA ETF WIG20TR, BETA ETF S&P 500 PLN-Hedged, EDO, złoto ETC, gotówka u brokera, opcje.",
        "inputSchema": {"type": "object", "required": ["aktywo"], "properties": {
            "aktywo": {"type": "string", "description": "Nazwa, ticker albo kategoria aktywa"}}},
    },
    {
        "name": "kolejnosc_kont_2027",
        "title": "Podział kwoty między limity IKZE, IKE i OKI w 2027 roku",
        "description": "Porównuje majątek netto po 10 i 20 latach: wszystko na OKI vs kolejność IKZE (12 039,60 zł) → IKE "
                       "(30 099 zł) → OKI (100 000 zł) → zwykłe konto, dla podanej kwoty i progu PIT 12% / 32%.",
        "inputSchema": {"type": "object", "required": ["kwota"], "properties": {
            "kwota": {**_LICZBA, "description": "Kapitał wpłacany na początku 2027, zł"},
            "prog_pit": {"type": "number", "enum": [12, 32], "default": 12},
            "stopa_zwrotu": {**_LICZBA, "default": 8, "description": "Roczna stopa zwrotu w %, założenie"},
            "lata": {"type": "array", "items": {"type": "integer"}, "default": [10, 20]},
            "stawka_od_2028": {"type": "string", "enum": ["0,85%", "0,71%"], "default": "0,85%"},
        }},
    },
    {
        "name": "porownaj_obligacje_skarbowe",
        "title": "8 obligacji skarbowych MF",
        "description": "Porównuje 8 detalicznych obligacji skarbowych z oferty MF na styczeń 2027 (OTS, ROR, DOR, TOS, COI, "
                       "EDO, ROS, ROD) dla kwoty, horyzontu i prognozy inflacji: zwykłe konto z Belką, OKI (limit 25 tys. zł) i IKE, z "
                       "opłatą za wcześniejszy wykup. Opcjonalnie dokłada lokatę do rankingu.",
        "inputSchema": {"type": "object", "required": ["kwota"], "properties": {
            "kwota": {**_LICZBA, "description": "zł"},
            "horyzont_lata": {**_LICZBA, "default": 1},
            "horyzont_miesiace": {"type": "integer", "description": "Zamiast lat, np. 18"},
            "inflacja": {**_LICZBA, "default": 3, "description": "Prognoza średniej inflacji rocznej, %"},
            "lokata": {**_LICZBA, "description": "Opcjonalnie: oprocentowanie lokaty, %"},
            "stopa_ref_nbp": {**_LICZBA, "default": 3.75, "description": "Stopa referencyjna NBP, % (założenie, bez zmian): od 2. miesiąca oprocentowanie ROR i DOR, od 2028 r. podatek OKI"},
        }},
    },
    {
        "name": "nadplata_kredytu_vs_etf",
        "title": "Nadpłata kredytu czy ETF",
        "description": "Liczy nadpłatę kredytu: skrócenie okresu vs niższa rata vs inwestowanie nadwyżki w ETF po Belce 19%, "
                       "oraz próg zwrotu ETF (oprocentowanie ÷ 0,81).",
        "inputSchema": {"type": "object", "required": ["saldo_kredytu", "oprocentowanie", "lata_do_konca", "nadwyzka_miesieczna"],
                        "properties": {
            "saldo_kredytu": {**_LICZBA, "description": "zł"},
            "oprocentowanie": {**_LICZBA, "description": "Nominalne roczne, %"},
            "lata_do_konca": _LICZBA,
            "nadwyzka_miesieczna": {**_LICZBA, "description": "Ile co miesiąc ponad ratę, zł"},
            "stopa_etf": {**_LICZBA, "default": 8, "description": "Nominalna roczna, %, założenie"},
            "podatek_etf": {"type": "string", "enum": ["koniec", "co_miesiac", "ike"], "default": "koniec"},
        }},
    },
    {
        "name": "policz_rebalancing_bez_belki",
        "title": "Rebalancing dopłatą",
        "description": "Dzieli nową dopłatę między składniki portfela tak, żeby zbliżyć je do wag docelowych bez sprzedawania "
                       "(bez Belki). Zwraca co do złotówki, ile wpłacić w każdy składnik.",
        "inputSchema": {"type": "object", "required": ["portfel", "doplata"], "properties": {
            "portfel": {"type": "array", "items": {"type": "object", "required": ["nazwa", "wartosc", "waga_docelowa"],
                        "properties": {"nazwa": {"type": "string"}, "wartosc": _LICZBA,
                                       "waga_docelowa": {**_LICZBA, "description": "np. 60 (%)"}}}},
            "doplata": {**_LICZBA, "description": "zł"},
        }},
    },
    {
        "name": "wyciagnij_koszty_z_kid",
        "title": "Koszty z KID funduszu",
        "description": "Z tekstu albo lokalnego PDF-a KID funduszu TFI/ETF wyciąga koszty bieżące, transakcyjne, za wyniki i "
                       "wejścia, i liczy, ile te opłaty zjedzą po 10 i 20 latach wobec ETF-a z opłatą 0,07%. Bez "
                       "zewnętrznego AI (regex lokalnie).",
        "inputSchema": {"type": "object", "properties": {
            "tekst": {"type": "string", "description": "Tekst KID (sekcja „Jakie są koszty?”)"},
            "sciezka_pdf": {"type": "string", "description": "Ścieżka do lokalnego PDF (wymaga pypdf)"},
            "kwota": {**_LICZBA, "default": 10000},
            "wplata_miesieczna": _LICZBA,
            "stopa_zwrotu": {**_LICZBA, "default": 8},
            "oplata_roczna": {**_LICZBA, "description": "Ręcznie, gdy nie ma jej w tekście, %"},
        }},
    },
    {
        "name": "policz_zamiane_obligacji",
        "title": "Zerwać starą serię obligacji czy trzymać",
        "description": "Liczy, czy opłaca się przedterminowo wykupić starą serię obligacji skarbowych (np. EDO, COI, TOS "
                       "kupioną lata temu) i kupić nową z oferty MF na styczeń 2027: koszt zerwania (opłata za wykup + "
                       "Belka 19%), wartość obu ścieżek na gotówkę do wykupu starej serii i miesiąc break-even, od "
                       "którego zamiana wygrywa. Użyj, gdy ktoś pyta, czy przenieść stare obligacje do nowych.",
        "inputSchema": {"type": "object", "required": ["stara_kod", "miesiace_od_zakupu"], "properties": {
            "stara_kod": {"type": "string", "enum": ["OTS", "ROR", "DOR", "TOS", "COI", "EDO", "ROS", "ROD"]},
            "kwota_nominalna": {**_LICZBA, "description": "Wartość nominalna starej serii, zł (100 zł = 1 sztuka)"},
            "sztuk": {"type": "integer", "description": "Zamiast kwoty: liczba obligacji"},
            "miesiace_od_zakupu": {"type": "integer", "description": "Ile pełnych miesięcy minęło od zakupu starej serii"},
            "oprocentowanie_okresow": {"type": "array", "items": _LICZBA,
                                       "description": "Oprocentowanie każdego rozpoczętego rocznego okresu starej serii w %, od roku 1 (z tabeli odsetkowej), np. [7.25, 6.8, 5.5]. ROR i DOR: oprocentowanie bieżącego miesiąca"},
            "marza_starej": {**_LICZBA, "description": "Marża starej serii ponad inflację, a dla ROR i DOR ponad stopę NBP, % (np. 1,25 dla EDO z 2023)"},
            "oplata_wykupu_starej_zl": {**_LICZBA, "description": "Opłata za wcześniejszy wykup starej serii, zł/szt. (z listu emisyjnego)"},
            "nowa_kod": {"type": "string", "enum": ["OTS", "ROR", "DOR", "TOS", "COI", "EDO", "ROS", "ROD"],
                         "description": "Nowa seria z bieżącej oferty (domyślnie ta sama co stara)"},
            "inflacja": {**_LICZBA, "default": 3, "description": "Prognoza średniej inflacji rocznej, %"},
            "stopa_ref_nbp": {**_LICZBA, "default": 3.75, "description": "Stopa referencyjna NBP dla ROR i DOR od następnego miesiąca, % (założenie)"},
            "konto": {"type": "string", "enum": ["zwykle", "ike"], "default": "zwykle"},
            "horyzont_miesiace": {"type": "integer", "description": "Domyślnie do wykupu starej serii"},
        }},
    },
    {
        "name": "policz_emeryture_swr_pln",
        "title": "Emerytura z portfela i bezpieczna stopa wypłat",
        "description": "Dla miesięcznej wypłaty na rękę (dzisiejsze zł) liczy potrzebny kapitał, czas dojścia przy Twoich "
                       "wpłatach i historyczną przeżywalność 30-letnią wypłat: 69 okien ze startem 1928–1996 (USA, S&P 500 "
                       "+ obligacje typu EDO) i SAFEMAX dla portfeli 100/0, 80/20, 60/40, 50/50. IKE albo zwykłe konto z Belką.",
        "inputSchema": {"type": "object", "required": ["wyplata_netto_mies"], "properties": {
            "wyplata_netto_mies": {**_LICZBA, "description": "Ile chcesz co miesiąc na rękę, dzisiejsze zł"},
            "zus_mies": {**_LICZBA, "default": 0, "description": "Spodziewana emerytura z ZUS na rękę, zł/mies."},
            "stopa_wyplaty": {**_LICZBA, "default": 4, "description": "Roczna stopa wypłaty, %"},
            "portfel": {"type": "string", "enum": ["100/0", "80/20", "60/40", "50/50"], "default": "60/40"},
            "konto": {"type": "string", "enum": ["ike", "zwykle"], "default": "ike"},
            "kapital_teraz": {**_LICZBA, "default": 0},
            "wplata_mies": {**_LICZBA, "default": 0, "description": "Ile odkładasz co miesiąc, zł"},
            "zwrot_realny": {**_LICZBA, "default": 5, "description": "Zwrot po inflacji w latach oszczędzania, %"},
        }},
    },
    {
        "name": "policz_ppk_zostac_czy_wypisac",
        "title": "PPK: zostać czy się wypisać",
        "description": "Liczy ustawową matematykę PPK dla pensji brutto i horyzontu: wpłaty 2% + 1,5%, PIT od wpłaty "
                       "pracodawcy, wpłata powitalna 250 zł i dopłaty roczne 240 zł (z progiem z art. 32), i porównuje "
                       "na rękę: trzymanie do 60. r.ż., zwrot przed 60. (30% wpłat pracodawcy do ZUS, dopłaty do Funduszu "
                       "Pracy, Belka) oraz wypisanie i samodzielne inwestowanie tej samej kwoty. Podaje też terminy autozapisu 2027.",
        "inputSchema": {"type": "object", "required": ["pensja_brutto"], "properties": {
            "pensja_brutto": {**_LICZBA, "description": "Miesięczne wynagrodzenie brutto, zł"},
            "wiek": {"type": "integer", "description": "Twój wiek: co zrobi z Tobą autozapis 1 kwietnia 2027"},
            "horyzont_lat": {"type": "integer", "default": 20},
            "wplata_pracownika": {**_LICZBA, "default": 2, "description": "% (0,5–4; poniżej 2 tylko przy pensji ≤ 1,2 × minimalnej)"},
            "wplata_pracodawcy": {**_LICZBA, "default": 1.5, "description": "% (1,5–4)"},
            "stopa_zwrotu": {**_LICZBA, "default": 5, "description": "Roczna stopa zwrotu funduszu brutto, %, założenie"},
            "oplata_roczna": {**_LICZBA, "default": 0.5, "description": "Opłata za zarządzanie, % (max 0,5)"},
            "prog_pit": {"type": "number", "enum": [12, 32], "default": 12},
            "minimalne_wynagrodzenie": {**_LICZBA, "default": 4950},
            "alternatywa_stopa": {**_LICZBA, "description": "Stopa zwrotu przy wypisaniu, % (domyślnie jak PPK)"},
            "alternatywa_oplata": {**_LICZBA, "default": 0.1, "description": "Opłata roczna alternatywy (np. ETF), %"},
            "alternatywa_konto": {"type": "string", "enum": ["zwykle", "ike"], "default": "zwykle"},
        }},
    },
    {
        "name": "refinansowanie_kredytu_pl",
        "title": "Refinansowanie kredytu: po ilu miesiącach się zwraca",
        "description": "Liczy przeniesienie kredytu hipotecznego do innego banku: różnicę raty, wszystkie koszty (opłaty "
                       "sądowe 300 zł, PCC 19 zł, wycena, pomost, prowizja, rekompensata z art. 40 ustawy o kredycie "
                       "hipotecznym przed 36. miesiącem), miesiąc zwrotu kosztów i oszczędność do końca kredytu. Stopę podajesz "
                       "wprost albo jako marżę i wskaźnik (WIBOR 3M, WIBOR 6M, POLSTR). Użyj, "
                       "gdy ktoś pyta, czy opłaca się refinansować kredyt.",
        "inputSchema": {"type": "object", "required": ["kwota_pozostala", "lata_pozostale"], "properties": {
            "kwota_pozostala": {**_LICZBA, "description": "Kapitał do spłaty, zł"},
            "lata_pozostale": {**_LICZBA, "description": "Pozostały okres kredytu, lata"},
            "oprocentowanie_stare": {**_LICZBA, "description": "Obecne oprocentowanie nominalne, %"},
            "oprocentowanie_nowe": {**_LICZBA, "description": "Oprocentowanie w nowym banku, %"},
            "marza_stara": {**_LICZBA, "description": "Zamiast oprocentowania: obecna marża, %"},
            "wskaznik_stary": {"type": "string", "enum": ["wibor3m", "wibor6m", "polstr"]},
            "wartosc_wskaznika_stary": {**_LICZBA, "description": "Własna wartość wskaźnika, % (WIBOR: domyślnie ostatnia średnia miesięczna; przy POLSTR podaj ją zawsze)"},
            "marza_nowa": {**_LICZBA, "description": "Zamiast oprocentowania: marża w nowym banku, %"},
            "wskaznik_nowy": {"type": "string", "enum": ["wibor3m", "wibor6m", "polstr"]},
            "wartosc_wskaznika_nowy": {**_LICZBA, "description": "Własna wartość wskaźnika, %. Przy POLSTR podaj ją zawsze"},
            "miesiecy_od_podpisania": {"type": "integer", "default": 48, "description": "Ile miesięcy minęło od umowy"},
            "typ_stopy": {"type": "string", "enum": ["zmienna", "stala"], "default": "zmienna"},
            "koszt_banku_stala": {**_LICZBA, "description": "Przy stałej stopie: rekompensata = koszt banku, zł"},
            "oplaty_sadowe": {**_LICZBA, "default": 300, "description": "Wpis 200 + wykreślenie 100, zł"},
            "pcc": {**_LICZBA, "default": 19},
            "wycena": {**_LICZBA, "default": 700},
            "prowizja_pct": {**_LICZBA, "default": 0, "description": "Prowizja nowego banku, % kwoty"},
            "pomost_pp": {**_LICZBA, "default": 1, "description": "Ubezpieczenie pomostowe, pp marży"},
            "pomost_miesiecy": {"type": "integer", "default": 3},
            "inne_koszty": {**_LICZBA, "default": 0, "description": "Np. ubezpieczenia, konto, zł"},
        }},
    },
    {
        "name": "ppk_zostac_czy_zwrot_pl",
        "title": "PPK: zostać, wypisać się czy zrobić zwrot przed 60.",
        "description": "Dla pensji brutto i liczby lat liczy z ustawy o PPK: ile zostaje w kieszeni bez PPK (wpłata + PIT "
                       "od wpłaty pracodawcy), wartość konta PPK, ile dostajesz na rękę przy zwrocie przed 60. r.ż. (30% "
                       "wpłat pracodawcy do ZUS, dopłaty 250 + 240 zł do Funduszu Pracy, Belka 19% od zysku) i przewagę "
                       "nad wypisaniem się.",
        "inputSchema": {"type": "object", "required": ["pensja_brutto"], "properties": {
            "pensja_brutto": {**_LICZBA, "description": "Miesięczne wynagrodzenie brutto, zł"},
            "wplata_pracownika_pct": {**_LICZBA, "default": 2.0},
            "wplata_pracodawcy_pct": {**_LICZBA, "default": 1.5},
            "lata": {"type": "integer", "default": 10},
            "roczna_stopa_zwrotu": {**_LICZBA, "default": 5, "description": "Brutto, %, założenie"},
            "oplata_roczna_pct": {**_LICZBA, "default": 0.5},
            "prog_pit": {"type": "number", "enum": [12, 32], "default": 12},
        }},
    },
    {
        "name": "osiemset_plus_18_lat_pl",
        "title": "800+ do 18 lat: konto, ROD, ROS czy ETF",
        "description": "Liczy, ile dziecko będzie miało na 18. urodziny, gdy co miesiąc odkładasz 800+ (albo inną kwotę): "
                       "konto 0%, obligacje rodzinne ROD i ROS z oferty MF na styczeń 2027 (transze, odnowienia, Belka, "
                       "opłata za przedterminowy wykup) i ETF 80/20 po Belce albo na IKE, nominalnie, po uwzględnieniu inflacji i "
                       "realnie wobec wpłat.",
        "inputSchema": {"type": "object", "properties": {
            "wplata_miesieczna": {**_LICZBA, "default": 800, "description": "zł/mies."},
            "lata": {"type": "integer", "default": 18, "description": "Ile lat do 18. urodzin (1–18)"},
            "inflacja": {**_LICZBA, "default": 2.5, "description": "Średnia inflacja roczna, %, założenie"},
            "zwrot_realny_etf": {**_LICZBA, "default": 5.38, "description": "Realna stopa ETF 80/20, % (domyślnie historia 2002–2025)"},
            "konto_etf": {"type": "string", "enum": ["zwykle", "ike"], "default": "zwykle"},
        }},
    },
    {
        "name": "koszt_czekania_start_pl",
        "title": "Koszt czekania z inwestowaniem",
        "description": "Liczy, o ile wyższą miesięczną wpłatę wymusza każdy rok zwłoki (1–10 lat), żeby w wieku docelowym "
                       "(domyślnie 60 lat) mieć ten sam kapitał, i ile mniej będziesz mieć, jeśli po zwłoce wpłacasz dalej "
                       "tyle samo. Kwoty po uwzględnieniu inflacji.",
        "inputSchema": {"type": "object", "properties": {
            "wiek": {"type": "integer", "default": 40},
            "wiek_docelowy": {"type": "integer", "default": 60},
            "wplata_miesieczna": {**_LICZBA, "default": 1000, "description": "zł/mies."},
            "zwloka_lat": {"type": "integer", "default": 5, "description": "1–10"},
            "zwrot_realny": {**_LICZBA, "default": 5.38, "description": "Stopa realna, % (domyślnie 80/20 z lat 2002–2025)"},
        }},
    },
    {
        "name": "auto_nowe_vs_uzywane_pl",
        "title": "Nowe czy używane auto: 10 lat kosztów",
        "description": "Porównuje całkowity koszt posiadania (TCO) nowego i używanego auta przez 10 lat (utrata wartości, "
                       "paliwo, OC/AC, serwis) i koszt alternatywny: ile więcej majątku ma ten, kto kupi tańsze i "
                       "zainwestuje różnicę ceny i kosztów. Liczby obu aut podaje użytkownik: zapytaj o nie, nie zgaduj.",
        "inputSchema": {"type": "object", "required": [f"{p}_{k}" for k in ("nowe", "uzywane") for p in _AUTO_POLA], "properties": {
            "cena_nowe": {**_LICZBA, "description": "Cena nowego auta, zł"},
            "spadek_roczny_nowe": {**_LICZBA, "description": "Ile % wartości traci co rok"},
            "spadek_1_rok_nowe": {**_LICZBA, "description": "Osobny spadek w 1. roku, %; bez pola jak `spadek_roczny_nowe`"},
            "spalanie_nowe": {**_LICZBA, "description": "l/100 km"},
            "ubezpieczenie_nowe": {**_LICZBA, "description": "OC i AC, zł za rok"},
            "serwis_nowe": {**_LICZBA, "description": "Serwis i części, zł za rok"},
            "cena_uzywane": {**_LICZBA, "description": "Cena używanego auta, zł"},
            "spadek_roczny_uzywane": {**_LICZBA, "description": "Ile % wartości traci co rok"},
            "spadek_1_rok_uzywane": {**_LICZBA, "description": "Osobny spadek w 1. roku, %; bez pola jak `spadek_roczny_uzywane`"},
            "spalanie_uzywane": {**_LICZBA, "description": "l/100 km"},
            "ubezpieczenie_uzywane": {**_LICZBA, "description": "OC i AC, zł za rok"},
            "serwis_uzywane": {**_LICZBA, "description": "Serwis i części, zł za rok"},
            "lata": {"type": "integer", "default": 10},
            "km_rocznie": {**_LICZBA, "default": 15000},
            "cena_paliwa": {**_LICZBA, "default": zycie.CENA_PB95, "description": "zł/l (Pb95, Komisja Europejska, 14.12.2026)"},
            "zwrot_realny": {**_LICZBA, "default": 5.38, "description": "Stopa realna inwestowania różnicy, %"},
        }},
    },
    {
        "name": "pit38_fifo_pl",
        "title": "PIT-38: zysk z akcji i ETF metodą FIFO",
        "description": "Rozlicza listę transakcji kupna i sprzedaży akcji i ETF (także w walutach, kurs NBP D−1, prowizje) "
                       "metodą FIFO z art. 24 ust. 10 ustawy o PIT: przychód, koszty, dochód lub strata, odliczenie strat "
                       "z 5 poprzednich lat (art. 9 ust. 3) i podatek 19% do PIT-38 w pełnych złotych, z rozpisaniem, "
                       "które partie zakupu poszły do każdej sprzedaży. Podaj całą historię: do wyniku wchodzą tylko "
                       "sprzedaże z `rok_podatkowy`, wcześniejsze zdejmują sztuki z kolejki.",
        "inputSchema": {"type": "object", "required": ["transakcje"], "properties": {
            "transakcje": {"type": "array", "items": {"type": "object", "required": ["typ", "data", "instrument", "ilosc", "cena"],
                           "properties": {"typ": {"type": "string", "enum": ["kupno", "sprzedaz"]},
                                          "data": {"type": "string", "description": "RRRR-MM-DD"},
                                          "instrument": {"type": "string"}, "ilosc": _LICZBA,
                                          "cena": {**_LICZBA, "description": "Cena za sztukę w walucie transakcji"},
                                          "kurs": {**_LICZBA, "default": 1, "description": "Średni kurs NBP z dnia roboczego przed transakcją (PLN = 1)"},
                                          "prowizja": {**_LICZBA, "default": 0, "description": "W walucie transakcji"},
                                          "rachunek": {"type": "string", "description": "Nazwa rachunku: FIFO liczy się osobno dla każdego"}}}},
            "straty_lat_ubieglych": {"type": "array", "items": {"type": "object", "required": ["rok", "kwota"],
                                     "properties": {"rok": {"type": "integer"}, "kwota": _LICZBA,
                                                    "odliczono_dotad": {**_LICZBA, "default": 0},
                                                    "jednorazowo": {"type": "boolean", "default": False,
                                                                    "description": "Jednorazowe odliczenie do 5 mln zł"}}}},
            "rok_podatkowy": {"type": "integer", "default": 2026, "description": "Rok, za który składasz PIT-38"},
        }},
    },
    {
        "name": "dywidenda_zagraniczna_wht_pl",
        "title": "Dywidenda zagraniczna: dopłata w PIT-38",
        "description": "Liczy dopłatę polskiego podatku od dywidend zagranicznych: 19% od brutto w PLN (kurs NBP D−1) minus "
                       "podatek pobrany u źródła (np. USA 15% z W-8BEN, 30% bez), z odliczeniem ograniczonym do stawki z "
                       "umowy o unikaniu podwójnego opodatkowania (albo do 19%), nadwyżkę do odzyskania za granicą i kwotę "
                       "do PIT-38 w pełnych złotych. Jedna dywidenda albo lista.",
        "inputSchema": {"type": "object", "properties": {
            "brutto": {**_LICZBA, "description": "Dywidenda brutto w walucie"},
            "kurs": {**_LICZBA, "description": "Średni kurs NBP z dnia roboczego przed wypłatą"},
            "stawka_pobrana_pct": {**_LICZBA, "description": "Podatek pobrany u źródła, %"},
            "stawka_upo_pct": {**_LICZBA, "description": "Stawka dywidend z umowy z krajem źródła, %"},
            "kraj": {"type": "string", "description": "Np. USA (wtedy UPO 15%)"},
            "dywidendy": {"type": "array", "items": {"type": "object"}, "description": "Zamiast pojedynczej: lista {brutto, kurs, stawka_pobrana_pct, stawka_upo_pct, kraj}"},
            "limit_odliczenia": {"type": "string", "enum": ["upo", "19"], "default": "upo"},
        }},
    },
    {
        "name": "cztery_piate_etatu_pl",
        "title": "4/5 etatu: ile kosztuje wolny piątek",
        "description": "Dla pensji brutto liczy, ile netto kosztuje praca na 4/5 etatu (i każdy wolny dzień), o ile niższa "
                       "będzie emerytura ZUS (składka 19,52%, tablica trwania życia GUS 2026), ile ta różnica dałaby w ETF "
                       "po 20 latach i jaki kapitał przy wypłacie 4% oddaje ją na zawsze („finansowy piątek”).",
        "inputSchema": {"type": "object", "required": ["pensja_brutto"], "properties": {
            "pensja_brutto": {**_LICZBA, "description": "Miesięcznie na pełnym etacie, zł"},
            "wymiar_pct": {**_LICZBA, "default": 80, "description": "Wymiar etatu, % (80 = 4/5)"},
            "lata": {"type": "integer", "default": 20},
            "zwrot_realny": {**_LICZBA, "default": 5.38, "description": "Stopa realna inwestowania różnicy, %"},
            "stopa_wyplaty": {**_LICZBA, "default": 4, "description": "Bezpieczna stopa wypłaty, %"},
            "wiek_emerytalny": {"type": "integer", "enum": [60, 65], "default": 65},
        }},
    },
    {
        "name": "oplata_tfi_vs_etf_i_acc_dist_pl",
        "title": "Opłata funduszu 2% vs ETF 0,07% i Acc vs Dist",
        "description": "Liczy, ile opłata funduszu (np. TFI 2% rocznie) zabiera z portfela przy wpłatach co miesiąc po 10, 20 "
                       "i 30 latach wobec ETF 0,07%, oraz różnicę między ETF akumulującym (Acc) a dystrybuującym (Dist) "
                       "przy dywidendzie 2% i 4% na zwykłym koncie z Belką 19% od dywidend.",
        "inputSchema": {"type": "object", "properties": {
            "wplata_miesieczna": {**_LICZBA, "default": 1000},
            "stopa_zwrotu": {**_LICZBA, "default": 8, "description": "Roczna przed opłatami, %, założenie"},
            "oplata_funduszu_pct": {**_LICZBA, "default": 2.0},
            "oplata_etf_pct": {**_LICZBA, "default": 0.07},
            "lata": {"type": "array", "items": {"type": "integer"}, "default": [10, 20, 30]},
            "dywidendy_pct": {"type": "array", "items": _LICZBA, "default": [2, 4]},
        }},
    },
    {
        "name": "kalkulator_uop_vs_jdg_2027",
        "title": "Umowa o pracę czy JDG w 2027",
        "description": "Porównuje na rękę umowę o pracę i własną firmę (JDG na skali, liniowym i ryczałcie 8,5/12/14/15/17%) przy tym "
                       "samym koszcie dla firmy, ze składkami ZUS 2027 (ulga na start, mały, duży), zdrowotną, ulgą na IKZE i "
                       "fakturą, od której JDG dogania etat. Podaj pensję brutto albo kwotę faktury bez VAT.",
        "inputSchema": {"type": "object", "properties": {
            "pensja_brutto": {**_LICZBA, "description": "Miesięczna pensja brutto na etacie, zł (albo `faktura_netto`)"},
            "faktura_netto": {**_LICZBA, "description": "Miesięczna faktura bez VAT, zł (albo `pensja_brutto`)"},
            "koszty_firmowe_mies": {**_LICZBA, "default": 0, "description": "Koszty prowadzenia firmy, zł/mies."},
            "zus": {"type": "string", "enum": ["start", "maly", "duzy"], "default": "duzy"},
            "stawka_ryczaltu": {"type": "number", "enum": [8.5, 12, 14, 15, 17], "default": 12, "description": "%"},
            "urlop_i_choroba_bez_faktury": {"type": "boolean", "default": True,
                                            "description": "Na JDG bez faktury za 26 dni urlopu i 5 dni choroby"},
        }},
    },
    {
        "name": "luka_emerytalna_zus",
        "title": "Luka emerytalna: ile da ZUS i ile dołożyć",
        "description": "Szacuje przyszłą emeryturę z ZUS po uwzględnieniu inflacji (etat albo JDG), stopę zastąpienia, lukę do kwoty, "
                       "którą chcesz mieć na rękę, i miesięczną wpłatę, która ją zamyka, od dziś oraz ze startem za 5 i 10 lat.",
        "inputSchema": {"type": "object", "required": ["wiek", "zarobki_mies", "cel_netto_mies"], "properties": {
            "wiek": {"type": "integer", "description": "18–64"},
            "wiek_emerytalny": {"type": "integer", "enum": [60, 65], "default": 65},
            "forma": {"type": "string", "enum": ["uop", "jdg"], "default": "uop"},
            "zarobki_mies": {**_LICZBA, "description": "uop: brutto; jdg: na rękę, zł/mies."},
            "kapital_w_zus": {**_LICZBA, "description": "Konto + subkonto z PUE ZUS, zł (bez tego: szacunek)"},
            "cel_netto_mies": {**_LICZBA, "description": "Ile chcesz mieć na emeryturze na rękę, dzisiejsze zł"},
            "waloryzacja_realna": {**_LICZBA, "default": 2, "description": "Waloryzacja konta ponad inflację, %"},
            "zysk_realny": {**_LICZBA, "default": 4, "description": "Zysk z własnych inwestycji ponad inflację, %"},
        }},
    },
    {
        "name": "porownaj_etf_pl",
        "title": "Porównywarka ETF dla polskiego inwestora",
        "description": "Katalog 50 ETF-ów (41 UCITS i 9 BETA ETF z GPW) z ISIN, TER, polityką dywidend, szacunkiem podatku u źródła i "
                       "statusem na OKI. Opłaty z dokumentów KID wydawców. Porównuje podane tickery lub ISIN albo filtruje po rynku i koszcie, i liczy koszt w "
                       "złotych po latach.",
        "inputSchema": {"type": "object", "properties": {
            "etfy": {"type": "array", "items": {"type": "string"}, "description": "Tickery albo ISIN, np. [\"VWCE\", \"SXR8\"]"},
            "szukaj": {"type": "string", "description": "Słowa z nazwy, indeksu lub rynku, np. S&P 500"},
            "rynek": {"type": "string", "enum": list(etfy.RYNKI)},
            "polityka": {"type": "string", "enum": ["Acc", "Dist"], "description": "Acc akumuluje, Dist wypłaca dywidendy"},
            "status_oki": {"type": "string", "enum": ["zwolniony_100", "bez_zwolnienia"]},
            "ter_max": {**_LICZBA, "description": "Najwyższy TER, %"},
            "kwota": {**_LICZBA, "default": 100000, "description": "zł"},
            "lata": {"type": "integer", "default": 20},
            "stopa_zwrotu": {**_LICZBA, "default": 7, "description": "Roczna stopa przed kosztami, %, założenie"},
        }},
    },
    {
        "name": "optymalizuj_kolejnosc_kont",
        "title": "Miesięczna wpłata a limity PPK, IKZE, IKE i OKI",
        "description": "Układa kolejność comiesięcznych wpłat (poduszka, PPK, IKZE, IKE, OKI, zwykłe konto) dla Twoich zarobków, progu "
                       "PIT i kwoty, z limitami 2027, i podaje oszczędność podatkową w złotych wobec zwykłego konta. Dla jednej "
                       "kwoty wpłaconej raz użyj `kolejnosc_kont_2027`.",
        "inputSchema": {"type": "object", "required": ["kwota_miesieczna"], "properties": {
            "kwota_miesieczna": {**_LICZBA, "description": "Ile odkładasz co miesiąc, zł"},
            "forma": {"type": "string", "enum": ["uop", "jdg"], "default": "uop"},
            "pensja_brutto": {**_LICZBA, "description": "Etat: pensja brutto, zł/mies. (dokładny zwrot PIT i rachunek PPK)"},
            "prog_pit": {**_LICZBA, "description": "Stawka PIT, %: 12, 32, 19 (liniowy) albo stawka ryczałtu; na JDG wymagana"},
            "poduszka_cel": {**_LICZBA, "default": 0, "description": "Docelowa poduszka finansowa, zł"},
            "poduszka_teraz": {**_LICZBA, "default": 0, "description": "Ile już masz, zł"},
            "ma_ppk": {"type": "boolean", "default": False, "description": "Czy już uczestniczysz w PPK"},
            "lata": {"type": "integer", "default": 20},
            "stopa_zwrotu": {**_LICZBA, "default": 7, "description": "%, założenie"},
            "aktywa": {"type": "string", "enum": ["etf_gpw", "etf_zagraniczny"], "default": "etf_gpw"},
            "cel": {"type": "string", "enum": ["emerytura", "wczesniej"], "default": "emerytura"},
            "stopa_ref_nbp": {**_LICZBA, "default": 3.75, "description": "Do stawki OKI od 2028 r., %, założenie"},
        }},
    },
    {
        "name": "zerwij_czy_trzymaj_obligacje",
        "title": "Zerwać obligacje przed terminem czy trzymać",
        "description": "Dla posiadanej serii obligacji skarbowych liczy na 1 sztukę: odsetki, opłatę za wcześniejszy wykup (z ochroną "
                       "kapitału), Belkę 19% albo 0% na IKE i kwotę na rękę dziś, a potem porównuje trzymanie z każdą z 8 nowych "
                       "serii MF i lokatą. Podaje próg oprocentowania, od którego zerwanie się opłaca.",
        "inputSchema": {"type": "object", "required": ["seria"], "properties": {
            "seria": {"type": "string", "enum": ["OTS", "ROR", "DOR", "TOS", "COI", "EDO", "ROS", "ROD"]},
            "sztuk": {"type": "integer", "default": 100},
            "data_zakupu": {"type": "string", "description": "RRRR-MM-DD, razem z `data_wyceny`"},
            "data_wyceny": {"type": "string", "description": "RRRR-MM-DD, zwykle dzisiejsza data"},
            "miesiace_od_zakupu": {"type": "integer", "description": "Zamiast dat: pełne miesiące od zakupu"},
            "oprocentowanie_okresow": {"type": "array", "items": _LICZBA,
                                       "description": "Oprocentowanie każdego rozpoczętego roku serii, %, np. [6.8, 5.5]. ROR i DOR: bieżący miesiąc"},
            "marza": {**_LICZBA, "description": "Marża serii ponad inflację, a dla ROR i DOR ponad stopę NBP, % (z listu emisyjnego)"},
            "oplata_zl": {**_LICZBA, "description": "Opłata za wcześniejszy wykup, zł/szt. (z listu emisyjnego)"},
            "inflacja": {**_LICZBA, "default": 3, "description": "Prognoza średniej inflacji, %"},
            "stopa_ref_nbp": {**_LICZBA, "default": 3.75, "description": "Stopa referencyjna NBP dla ROR i DOR od następnego miesiąca, % (założenie)"},
            "konto": {"type": "string", "enum": ["zwykle", "ike"], "default": "zwykle"},
            "lokata": {**_LICZBA, "description": "Opcjonalnie: oprocentowanie lokaty do porównania, %"},
            "horyzont_miesiace": {"type": "integer", "description": "Domyślnie do wykupu serii"},
            "ma_800_plus": {"type": "boolean", "default": False, "description": "Czy możesz kupić ROS i ROD"},
        }},
    },
    {
        "name": "wynajem_vs_etf",
        "title": "Mieszkanie na wynajem czy ETF i obligacje",
        "description": "Symuluje miesiąc po miesiącu zakup mieszkania na wynajem (PCC, notariusz, remont, kredyt, ryczałt 8,5/12,5%, "
                       "pustostany, remont co 5 lat) i te same pieniądze w ETF albo w obligacjach EDO. Pokazuje majątek po 10, 20 i "
                       "30 latach i czynsz, od którego najem wygrywa.",
        "inputSchema": {"type": "object", "required": ["cena_mieszkania", "czynsz_mies"], "properties": {
            "cena_mieszkania": {**_LICZBA, "description": "zł"},
            "czynsz_mies": {**_LICZBA, "description": "Czynsz dla właściciela, bez opłat administracyjnych, zł"},
            "lata": {"type": "array", "items": {"type": "integer"}, "default": [10, 20, 30]},
            "wklad_wlasny": {**_LICZBA, "default": 20, "description": "% ceny (100 = za gotówkę)"},
            "oprocentowanie_kredytu": {**_LICZBA, "default": 6.5, "description": "%"},
            "okres_kredytu_lat": {"type": "integer", "default": 25},
            "rynek": {"type": "string", "enum": ["wtorny", "pierwotny"], "default": "wtorny"},
            "remont_na_start": {**_LICZBA, "default": 5, "description": "% ceny"},
            "remont_co_5_lat": {**_LICZBA, "default": 2.5, "description": "% wartości mieszkania"},
            "koszty_wlasciciela": {**_LICZBA, "default": 0.5, "description": "% wartości rocznie"},
            "pustostan_mies_w_roku": {**_LICZBA, "default": 1},
            "wzrost_cen": {**_LICZBA, "default": 4, "description": "% rocznie, założenie"},
            "wzrost_czynszu": {**_LICZBA, "default": 4, "description": "% rocznie, założenie"},
            "inflacja": {**_LICZBA, "default": 3, "description": "% (oprocentowanie EDO od 2. roku)"},
            "stopa_etf": {**_LICZBA, "default": 7, "description": "% rocznie, założenie"},
            "konto_etf": {"type": "string", "enum": ["zwykle", "ike"], "default": "zwykle"},
            "koszty_sprzedazy": {**_LICZBA, "default": 2, "description": "% ceny sprzedaży"},
        }},
    },
    {
        "name": "sprawdz_fundusz_tfi",
        "title": "Fundusz TFI kontra prosty indeks",
        "description": "Porównuje wynik i opłatę Twojego funduszu z prostym indeksem po 3, 5 i 10 latach i z opłatą ETF-u na to samo. "
                       "Zwrot i opłatę przepisujesz z karty funduszu, a zwrot indeksu ze strony indeksu albo wydawcy ETF-u. "
                       "Paczka nie zawiera wyników indeksów. Jeśli ich brakuje, zapytaj użytkownika, nie wpisuj ich z pamięci.",
        "inputSchema": {"type": "object", "required": ["kategoria"], "properties": {
            "kategoria": {"type": "string", "enum": list(tfi.KATEGORIE), "description": "Rodzaj funduszu; mieszane = fundusze zrównoważone"},
            "zwrot_3_lata_proc": {**_LICZBA, "description": "Łączny zwrot funduszu za 3 lata w %, z karty funduszu (nie średnia roczna)"},
            "zwrot_5_lat_proc": {**_LICZBA, "description": "Łączny zwrot funduszu za 5 lat w %"},
            "zwrot_10_lat_proc": {**_LICZBA, "description": "Łączny zwrot funduszu za 10 lat w %"},
            "zwrot_indeksu_3_lata_proc": {**_LICZBA, "description": "Łączny zwrot indeksu albo ETF-u za te same 3 lata w %"},
            "zwrot_indeksu_5_lat_proc": {**_LICZBA, "description": "Łączny zwrot indeksu albo ETF-u za te same 5 lat w %"},
            "zwrot_indeksu_10_lat_proc": {**_LICZBA, "description": "Łączny zwrot indeksu albo ETF-u za te same 10 lat w %"},
            "oplata_proc": {**_LICZBA, "description": "Opłata bieżąca funduszu (TER) w % rocznie, z karty albo dokumentu KID"},
            "indeks": {"type": "string", "enum": ["msci_world", "sp500"], "default": "msci_world", "description": "Tylko dla akcje_globalne"},
            "kwota": {**_LICZBA, "default": 10000, "description": "Kwota wpłacona na początku okresu, zł"},
        }},
    },
    {
        "name": "ceny_mieszkan_miasto",
        "title": "Ceny mieszkań w 17 miastach",
        "description": "Średnia cena transakcyjna 1 m² z danych NBP (rynek wtórny albo pierwotny), ile średnich pensji kosztuje "
                       "mieszkanie i jak cena zmieniła się w rok, 5 i 10 lat, także po inflacji. Bez miasta zwraca ranking 17 miast.",
        "inputSchema": {"type": "object", "properties": {
            "miasto": {"type": "string", "description": "Np. Kraków; puste = ranking wszystkich"},
            "rynek": {"type": "string", "enum": ["wtorny", "pierwotny"], "default": "wtorny"},
            "metraz_m2": {**_LICZBA, "default": 50},
            "od_kwartalu": {"type": "string", "description": "Dodatkowe porównanie od wybranego kwartału, np. 2021-Q3"},
        }},
    },
    {
        "name": "policz_dywidendy_vs_etf",
        "title": "Spółki dywidendowe czy ETF akumulujący",
        "description": "Porównuje te same wpłaty w spółki dywidendowe i w ETF akumulujący na zwykłym koncie, IKE, IKZE i OKI: podatek od "
                       "dywidend u źródła i w Polsce, Belka przy sprzedaży, podatek OKI i kwota na rękę. Liczy też kapitał potrzebny do "
                       "wybranej miesięcznej dywidendy. Stopę dywidendy podaje użytkownik.",
        "inputSchema": {"type": "object", "required": ["stopa_dywidendy"], "properties": {
            "kapital_start": {**_LICZBA, "default": 0, "description": "zł"},
            "wplata_miesieczna": {**_LICZBA, "default": 1000, "description": "zł"},
            "lata": {"type": "integer", "default": 20},
            "zwrot_spolek": {**_LICZBA, "default": 7, "description": "Wzrost kursu razem z dywidendą, % rocznie, założenie"},
            "zwrot_etf": {**_LICZBA, "description": "% rocznie przed opłatą; domyślnie tyle samo co spółki"},
            "stopa_dywidendy": {**_LICZBA, "description": "Dywidendy Twoich spółek, % wartości akcji rocznie"},
            "oplata_etf_pct": {**_LICZBA, "default": 0.2, "description": "Opłata roczna (TER), %"},
            "rynek_spolek": {"type": "string", "enum": ["pl", "usa_15", "usa_30"], "default": "pl",
                             "description": "usa_15 = z formularzem W-8BEN, usa_30 = bez"},
            "etf": {"type": "string", "enum": ["globalny", "gpw"], "default": "globalny", "description": "Decyduje o zwolnieniu na OKI"},
            "dochod_mies": {**_LICZBA, "description": "Opcjonalnie: ile dywidendy na rękę chcesz co miesiąc, zł"},
        }},
    },
    {
        "name": "policz_rsu_espp",
        "title": "Podatek od akcji pracowniczych RSU i ESPP",
        "description": "Liczy PIT w dniu otrzymania akcji i Belkę przy sprzedaży, od razu i później, dla RSU albo ESPP z rabatem. Podaje "
                       "też, z którego dnia wziąć kurs NBP. Uwzględnia programy motywacyjne z podatkiem dopiero przy sprzedaży.",
        "inputSchema": {"type": "object", "required": ["liczba_akcji", "cena_akcji", "kurs_nbp"], "properties": {
            "rodzaj": {"type": "string", "enum": ["rsu", "espp"], "default": "rsu"},
            "liczba_akcji": {**_LICZBA},
            "cena_akcji": {**_LICZBA, "description": "Cena rynkowa w walucie w dniu otrzymania"},
            "kurs_nbp": {**_LICZBA, "description": "Średni kurs NBP z dnia roboczego przed otrzymaniem (1 dla złotych)"},
            "pensja_brutto": {**_LICZBA, "description": "Miesięcznie, zł; potrzebna do PIT ze skali"},
            "stawka_pit": {"type": "string", "enum": ["auto", "12", "32"], "default": "auto"},
            "cena_sprzedazy": {**_LICZBA, "description": "W walucie; domyślnie jak przy otrzymaniu"},
            "kurs_nbp_sprzedaz": {**_LICZBA, "description": "Średni kurs NBP z dnia roboczego przed sprzedażą"},
            "rabat_pct": {**_LICZBA, "default": 15, "description": "ESPP: rabat od ceny rynkowej, %"},
            "cena_zakupu": {**_LICZBA, "description": "ESPP: ile płacisz za akcję, w walucie (zamiast rabatu)"},
            "kurs_nbp_zakup": {**_LICZBA, "description": "ESPP: kurs dla Twojej wpłaty; domyślnie `kurs_nbp`"},
            "data_otrzymania": {"type": "string", "description": "RRRR-MM-DD"},
            "data_sprzedazy": {"type": "string", "description": "RRRR-MM-DD"},
            "zasada": {"type": "string", "enum": ["otrzymanie", "sprzedaz"], "default": "otrzymanie",
                       "description": "sprzedaz = program motywacyjny z art. 24 ust. 11 ustawy o PIT"},
        }},
    },
    {
        "name": "policz_leasing_co2_2027",
        "title": "Auto w firmie 2027: leasing, kredyt czy gotówka",
        "description": "Dla JDG porównuje leasing operacyjny, kredyt i gotówkę przy limitach kosztów 100, 150 i 225 tys. zł zależnych od "
                       "emisji CO2: ile wartości auta nie wejdzie do kosztów, rata, VAT, oszczędność na PIT i zdrowotnej oraz koszt na rękę.",
        "inputSchema": {"type": "object", "required": ["cena_netto"], "properties": {
            "cena_netto": {**_LICZBA, "description": "Cena auta bez VAT, zł"},
            "naped": {"type": "string", "enum": ["spalinowy", "hybryda", "elektryczny", "wodorowy"], "default": "spalinowy"},
            "emisja_co2": {**_LICZBA, "description": "g/km; wymagana przy hybrydzie, spalinowy bez podanej emisji = limit 100 000 zł"},
            "forma_opodatkowania": {"type": "string", "enum": ["skala_12", "skala_32", "liniowy", "ryczalt"], "default": "liniowy"},
            "odliczenie_vat": {"type": "string", "enum": ["50", "100", "0"], "default": "50",
                               "description": "50 = auto też prywatne, 100 = tylko firma, 0 = bez VAT-u"},
            "okres_mies": {"type": "integer", "default": 36, "description": "Od 6 do 60"},
            "wplata_wlasna_pct": {**_LICZBA, "default": 10, "description": "% ceny, w leasingu i w kredycie"},
            "oprocentowanie_leasingu": {**_LICZBA, "default": 7, "description": "% rocznie, założenie"},
            "oprocentowanie_kredytu": {**_LICZBA, "default": 9, "description": "% rocznie, założenie"},
            "wykup_pct": {**_LICZBA, "default": 1, "description": "% ceny netto"},
            "stopa_alternatywna": {**_LICZBA, "default": 4, "description": "Ile zarobiłyby pieniądze zamiast auta, % rocznie na rękę"},
        }},
    },
    {
        "name": "policz_luke_zus",
        "title": "Prognoza emerytury z ZUS według rocznika",
        "description": "Prognozuje emeryturę z ZUS dla roczników 1965–2005: rok po roku składki i waloryzacja, stopa zastąpienia (emerytura do "
                       "ostatnich zarobków), luka co miesiąc i wariant przy dłuższym życiu. Kwoty brutto nominalnie i po inflacji. "
                       "Użyj, gdy ktoś podaje rok urodzenia; `luka_emerytalna_zus` liczy wpłatę, która zamyka lukę.",
        "inputSchema": {"type": "object", "required": ["rok_urodzenia", "plec"], "properties": {
            "rok_urodzenia": {"type": "integer", "description": "Od 1965 do 2005"},
            "plec": {"type": "string", "enum": ["kobieta", "mezczyzna"], "description": "Decyduje o wieku emerytalnym: 60 albo 65 lat"},
            "zarobki_brutto_mies": {**_LICZBA, "description": "Dzisiejsze zarobki brutto, zł; bez pola średnia krajowa"},
            "forma": {"type": "string", "enum": ["uop", "jdg", "jdg_preferencyjny"], "default": "uop"},
            "wiek_emerytury": {"type": "integer", "description": "Od wieku ustawowego do 75; bez pola wiek ustawowy"},
            "wiek_startu_pracy": {"type": "integer", "default": 23, "description": "Od kiedy płacisz składki"},
            "lata_przerwy": {"type": "integer", "default": 0, "description": "Lata bez składek, liczone od 30. roku życia"},
            "cel_brutto_mies": {**_LICZBA, "description": "Ile brutto miesięcznie chcesz mieć na emeryturze, w dzisiejszej sile nabywczej"},
        }},
    },
    {
        "name": "policz_koszt_auta_tco",
        "title": "Ile naprawdę kosztuje auto",
        "description": "Sumuje koszt posiadania prywatnego auta: utrata wartości, paliwo albo prąd, polisy, serwis, opony, badania i koszt pieniędzy "
                       "(gotówka, kredyt, najem). Zwraca kwotę razem, na miesiąc i na kilometr. Liczby auta podaje użytkownik: zapytaj o cenę, wartość "
                       "na koniec, spalanie, polisę i serwis. Ceny paliw są z danych Komisji Europejskiej.",
        "inputSchema": {"type": "object", "required": ["zuzycie_na_100_km"], "properties": {
            "zuzycie_na_100_km": {**_LICZBA, "description": "Spalanie w litrach albo zużycie w kWh"},
            "cena": {**_LICZBA, "description": "Cena zakupu brutto, zł (wymagana poza najmem)"},
            "wartosc_na_koniec": {**_LICZBA, "description": "Za ile sprzedasz auto po tylu latach, zł"},
            "utrata_wartosci_pct_rocznie": {**_LICZBA, "description": "Zamiast wartości na koniec: ile % wartości auto traci co rok"},
            "oc_ac_rocznie": {**_LICZBA, "description": "Twoja polisa za rok, zł (wymagana poza najmem)"},
            "serwis_rocznie": {**_LICZBA, "description": "Serwis i części za rok, zł (wymagane poza najmem)"},
            "opony_rocznie": {**_LICZBA, "default": 0},
            "parking_mies": {**_LICZBA, "default": 0},
            "wiek_auta": {"type": "integer", "default": 0, "description": "Lata w chwili zakupu, 0 = nowe; od wieku zależą badania techniczne"},
            "lata": {"type": "integer", "default": 5, "description": "Ile lat jeździsz"},
            "km_rocznie": {**_LICZBA, "default": 15000},
            "paliwo": {"type": "string", "enum": ["pb95", "on", "lpg", "prad"], "default": "pb95", "description": "Przy prądzie podaj `cena_energii`"},
            "ceny_paliw": {"type": "string", "enum": ["bez_obnizki", "grudzien_2026"], "default": "bez_obnizki",
                           "description": "Ceny bez obniżki VAT i akcyzy (wyliczone) albo z obniżką, z grudnia 2026"},
            "cena_energii": {**_LICZBA, "description": "Własna cena za litr albo kWh, zł"},
            "finansowanie": {"type": "string", "enum": ["gotowka", "kredyt", "najem"], "default": "gotowka"},
            "stopa_alternatywna": {**_LICZBA, "description": "Ile zarobiłyby te pieniądze, % rocznie brutto; bez pola 5,35 (EDO)"},
            "wklad_wlasny_pct": {**_LICZBA, "default": 0, "description": "Kredyt: % ceny"},
            "oprocentowanie_kredytu": {**_LICZBA, "description": "Kredyt: % rocznie z Twojej oferty"},
            "prowizja_kredytu_pct": {**_LICZBA, "default": 0, "description": "Kredyt: % kwoty"},
            "rata_najmu_mies": {**_LICZBA, "description": "Najem: rata brutto, zł miesięcznie"},
        }},
    },
    {
        "name": "koszt_brokera_ike_ikze_oki",
        "title": "Ile zapłacisz brokerowi na IKE, IKZE i OKI",
        "description": "Dla kwoty jednego zakupu liczy koszt u brokerów na IKE, IKZE albo OKI: prowizję z jej minimum, przewalutowanie i opłatę "
                       "za prowadzenie, razem za zakup i za rok. Stawki z tabel opłat brokerów; możesz dodać własny cennik. Użyj, gdy ktoś "
                       "pyta, gdzie najtaniej kupić ETF albo akcje na koncie emerytalnym lub na OKI.",
        "inputSchema": {"type": "object", "required": ["kwota"], "properties": {
            "kwota": {**_LICZBA, "description": "Kwota jednego zakupu, zł"},
            "konto": {"type": "string", "enum": ["IKE", "IKZE", "OKI"], "default": "IKE"},
            "rynek": {"type": "string", "enum": list(broker.RYNKI), "default": "etf_gpw"},
            "zakupow_rocznie": {"type": "integer", "default": 12},
            "przewalutowanie_pct": {**_LICZBA, "description": "Koszt przewalutowania, %, dla brokerów, którzy nie podają go w tabeli opłat"},
            "prowizja_pct": {**_LICZBA, "description": "Własny cennik: prowizja, %"},
            "prowizja_min_zl": {**_LICZBA, "description": "Własny cennik: minimum prowizji, zł"},
            "prowadzenie_rok_zl": {**_LICZBA, "description": "Własny cennik: opłata za prowadzenie, zł rocznie"},
        }},
    },
    {
        "name": "ulga_na_powrot",
        "title": "Ulga na powrót: ile PIT zostaje w kieszeni",
        "description": "Dla osoby, która przeprowadziła się do Polski: PIT z ulgą i bez niej, zysk w roku i przez 4 lata, lata do wyboru i warunki "
                       "z ustawy. Etat, skala, liniowy i ryczałt. Składka zdrowotna i ZUS zostają. Użyj przy pytaniach o powrót z zagranicy i PIT-0.",
        "inputSchema": {"type": "object", "required": ["kwota_mies"], "properties": {
            "kwota_mies": {**_LICZBA, "description": "Etat: pensja brutto; działalność: faktura netto, zł miesięcznie"},
            "forma": {"type": "string", "enum": list(ulga_powrot.FORMY), "default": "uop"},
            "rok_przeprowadzki": {"type": "integer", "default": 2027, "description": "Rok, w którym przenosisz miejsce zamieszkania do Polski"},
            "rok_wyjazdu": {"type": "integer", "description": "Ostatni rok, w którym mieszkałeś w Polsce; pozwala sprawdzić warunek trzech lat"},
            "koszty_firmowe_mies": {**_LICZBA, "default": 0, "description": "Działalność: koszty netto miesięcznie, zł"},
            "zus": {"type": "string", "enum": ["start", "maly", "duzy"], "default": "duzy", "description": "Działalność: start = ulga na start, potem mały ZUS"},
            "stawka_ryczaltu": {"type": "number", "enum": [8.5, 12, 14, 15, 17], "default": 12, "description": "Ryczałt: stawka, %"},
        }},
    },
    {
        "name": "podatki_pensja_2027",
        "title": "Gdzie idzie Twoja pensja w 2027 roku",
        "description": "Rozkłada cały koszt pracy na składki pracodawcy, ZUS, zdrowotną, PIT i kwotę na rękę: w roku, średnio na miesiąc i z każdych 100 zł. "
                       "Etat, zlecenie, skala, liniowy i ryczałt, z progiem 120 000 zł i limitem składek. Opcjonalnie VAT w zakupach.",
        "inputSchema": {"type": "object", "required": ["kwota_mies"], "properties": {
            "kwota_mies": {**_LICZBA, "description": "Etat i zlecenie: brutto; działalność: faktura netto, zł miesięcznie"},
            "forma": {"type": "string", "enum": list(mapa_pensji.FORMY), "default": "uop"},
            "skladka_chorobowa": {"type": "boolean", "default": True, "description": "Zlecenie: dobrowolna składka chorobowa"},
            "wydatki_mies": {**_LICZBA, "description": "Do VAT-u w zakupach: ile wydajesz miesięcznie, zł"},
            "srednia_stawka_vat": {**_LICZBA, "description": "Średnia stawka VAT w Twoich wydatkach, % (0-23)"},
            "koszty_firmowe_mies": {**_LICZBA, "default": 0, "description": "Działalność: koszty netto miesięcznie, zł"},
            "zus": {"type": "string", "enum": ["start", "maly", "duzy"], "default": "duzy", "description": "Działalność: start = ulga na start, potem mały ZUS"},
            "stawka_ryczaltu": {"type": "number", "enum": [8.5, 12, 14, 15, 17], "default": 12, "description": "Ryczałt: stawka, %"},
        }},
    },
    {
        "name": "krach_historyczny_pln",
        "title": "Start tuż przed krachem, w złotych",
        "description": "Co by było, gdyby zacząć inwestować w akcje z USA w wybranym roku, np. 2000, 2008 albo 2022: wartość rok po roku w złotych, "
                       "największy spadek w złotych i w dolarach, wpływ kursu dolara, wynik po inflacji i koszt sprzedaży w panice.",
        "inputSchema": {"type": "object", "properties": {
            "rok_startu": {"type": "integer", "minimum": krach.OD, "maximum": krach.DO, "default": 2000, "description": "Wpłata na początku tego roku"},
            "lata": {"type": "integer", "description": "Ile lat trzymasz; domyślnie 15 albo do końca danych"},
            "kwota": {**_LICZBA, "default": 10000, "description": "Wpłata na start, zł"},
            "wplata_roczna": {**_LICZBA, "default": 0, "description": "Kolejna wpłata na początku każdego roku, także pierwszego, zł"},
            "powrot_po_latach": {"type": "integer", "default": 2, "description": "Sprzedaż w panice: po ilu latach wracasz"},
        }},
    },
    {
        "name": "kolejnosc_zwrotow_emerytura",
        "title": "Emerytura z portfela, gdy krach przychodzi na początku",
        "description": "Te same stopy zwrotu w dwóch kolejnościach: czy pieniędzy wystarczy, gdy słabe lata są na początku emerytury albo na końcu. Porównuje "
                       "same akcje, bufor w obligacjach, stały podział i wypłaty w paśmie 15%, także na wszystkich startach z historii USA od 1928 r.",
        "inputSchema": {"type": "object", "required": ["kapital"], "properties": {
            "kapital": {**_LICZBA, "description": "Oszczędności na start emerytury, zł"},
            "wyplata_mies": {**_LICZBA, "description": "Wypłata miesięczna w cenach z dziś, zł (albo `stopa_wyplaty`)"},
            "stopa_wyplaty": {**_LICZBA, "default": 4, "description": "% kapitału w pierwszym roku, potem ta sama kwota po inflacji"},
            "lata": {"type": "integer", "default": 30},
            "rok_startu": {"type": "integer", "description": "Początek emerytury w historii USA, od 1928; domyślnie 1966"},
            "zwroty_realne": {"type": "array", "items": {"type": "number"}, "description": "Własne stopy zwrotu ponad inflację, rok po roku, % (zamiast historii)"},
            "lat_bufora": {"type": "integer", "default": 3, "description": "Ile lat wypłat trzymasz w obligacjach"},
            "zwrot_obligacji_realny": {**_LICZBA, "default": 2, "description": "% ponad inflację, założenie"},
        }},
    },
    {
        "name": "coast_fire_pl",
        "title": "Coast FIRE i Barista FIRE z ZUS",
        "description": "Ile musisz mieć dziś, żeby bez nowych wpłat dojść do emerytury z portfela, i za ile lat to osiągniesz. Uwzględnia emeryturę z ZUS, lata przed "
                       "ZUS i podatek na IKE, IKZE, OKI albo zwykłym koncie. Opcjonalnie: od kiedy wystarczy mniejszy dochód z pracy.",
        "inputSchema": {"type": "object", "required": ["wiek", "wydatki_mies"], "properties": {
            "wiek": {"type": "integer"},
            "wydatki_mies": {**_LICZBA, "description": "Ile chcesz wydawać na emeryturze, zł na rękę w cenach z dziś"},
            "kapital_teraz": {**_LICZBA, "default": 0},
            "wplata_mies": {**_LICZBA, "default": 0},
            "wiek_docelowy": {"type": "integer", "default": 60, "description": "Od kiedy żyjesz z portfela"},
            "wiek_emerytury_zus": {"type": "integer", "default": 65},
            "emerytura_zus_mies": {**_LICZBA, "default": 0, "description": "Na rękę, w cenach z dziś; policzysz ją w policz_luke_zus"},
            "zwrot_realny": {**_LICZBA, "default": 4, "description": "% ponad inflację, założenie"},
            "stopa_wyplaty": {**_LICZBA, "default": 4, "description": "% kapitału rocznie od emerytury z ZUS"},
            "konto": {"type": "string", "enum": list(coast.KONTA), "default": "ike"},
            "inflacja": {**_LICZBA, "default": 2.5, "description": "% rocznie; potrzebna do Belki na zwykłym koncie"},
            "dochod_barista_mies": {**_LICZBA, "description": "Barista: dochód na rękę z lżejszej pracy, zł"},
        }},
    },
    {
        "name": "obligacje_drabina",
        "title": "Drabina obligacji skarbowych",
        "description": "Dwa rachunki. Stały dopływ: ile obligacji kupować co miesiąc, żeby po latach co miesiąc dostawać wybraną kwotę. Rozłożona kwota: podział na serie "
                       "z różnymi terminami, kwoty z wykupów i koszt nagłego wydatku, obok wariantu z całością w najdłuższej serii.",
        "inputSchema": {"type": "object", "properties": {
            "doplyw_mies": {**_LICZBA, "description": "Ile chcesz dostawać co miesiąc na rękę, w cenach z dziś, zł"},
            "kod": {"type": "string", "enum": list(drabina.BEZ_800), "default": "EDO", "description": "Stały dopływ: seria kupowana co miesiąc"},
            "kwota": {**_LICZBA, "description": "Kwota do rozłożenia, zł (zamiast `doplyw_mies`)"},
            "kody": {"type": "array", "items": {"type": "string", "enum": list(drabina.BEZ_800)}, "description": "Rozłożona kwota: serie; domyślnie OTS, TOS, COI, EDO"},
            "nagly_wydatek": {**_LICZBA, "description": "Ile nagle potrzebujesz, zł; domyślnie 20% kwoty"},
            "wydatek_po_miesiacach": {"type": "integer", "default": 12},
            "inflacja": {**_LICZBA, "default": 2.5, "description": "% rocznie, założenie"},
            "konto": {"type": "string", "enum": ["zwykle", "ike"], "default": "zwykle"},
        }},
    },
    {
        "name": "kolejnosc_wyplat_emerytura_60_90",
        "title": "Z którego konta wypłacać na emeryturze",
        "description": "Rok po roku od 60 do 90 lat porównuje trzy kolejności wypłat ze zwykłego konta, OKI, IKZE i IKE: ile podatku zapłacisz, do jakiego wieku starczy "
                       "pieniędzy i ile zostanie. Liczy Belkę tylko od zysku, 10% na IKZE od 65 lat, roczny podatek OKI i emeryturę z ZUS.",
        "inputSchema": {"type": "object", "required": ["koszyki", "wyplata_miesieczna"], "properties": {
            "koszyki": {"type": "object", "description": "Kwoty na kontach, zł", "properties": {
                "zwykle": {**_LICZBA, "description": "Zwykłe konto maklerskie"},
                "zwykle_wplacone": {**_LICZBA, "description": "Ile z tego to Twoje wpłaty; domyślnie wszystko, czyli bez zysku"},
                "oki": {**_LICZBA}, "ikze": {**_LICZBA}, "ike": {**_LICZBA}}},
            "wyplata_miesieczna": {**_LICZBA, "description": "Ile chcesz mieć na życie razem z ZUS, na rękę, w cenach z dziś, zł"},
            "wiek": {"type": "integer", "default": 60, "description": "Od 60 do 85"},
            "emerytura_zus_mies": {**_LICZBA, "default": 0, "description": "Emerytura z ZUS na rękę, w cenach z dziś, zł"},
            "wiek_emerytury_zus": {"type": "integer", "description": "Od kiedy ZUS; domyślnie 65"},
            "stopa_zwrotu": {**_LICZBA, "default": 5, "description": "% rocznie, założenie, przed inflacją"},
            "inflacja": {**_LICZBA, "default": 2.5, "description": "% rocznie, założenie"},
            "aktywa_oki": {"type": "string", "enum": list(_ZWOLNIENIE_OKI), "default": "akcje_i_etf_z_gpw",
                           "description": "Co leży na OKI: bez podatku do 100 000 zł, do 25 000 zł albo bez zwolnienia"},
        }},
    },
    {
        "name": "prog_odwrocenia_porownania",
        "title": "Kiedy wynik się odwraca",
        "description": "Szuka wartości jednego założenia, przy której dwa wybory dają tyle samo: zwrotu ETF-u przy nadpłacie kredytu, czynszu przy wynajmie, faktury przy przejściu "
                       "z etatu na działalność, zarobku gotówki przy leasingu, kwoty albo lat na OKI, oprocentowania lokaty zamiast obligacji i opłaty ETF-u zamiast dywidend.",
        "inputSchema": {"type": "object", "required": ["typ"], "properties": {
            "typ": {"type": "string", "enum": list(_PROGI)},
            "parametry": {"type": "object", "description": (
                "Dane porównania, stopy w procentach. nadplata_vs_etf: saldo_kredytu, oprocentowanie, lata_do_konca, nadwyzka_miesieczna, podatek_etf. "
                "wynajem_vs_etf: cena_mieszkania, lata (liczba) i pola z `wynajem_vs_etf`. uop_vs_jdg: pensja_brutto, forma (skala, liniowy, ryczalt), stawka_ryczaltu, zus, "
                "koszty_firmowe_mies. leasing_vs_gotowka: pola z `policz_leasing_co2_2027`. oki_vs_ike: zmienna (kwota, lata, stopa_zwrotu), kwota, lata, stopa_zwrotu, aktywa. "
                "lokata_vs_obligacje: kod, kwota, miesiecy, inflacja, konto. dywidendy_vs_etf: konto i pola z `policz_dywidendy_vs_etf`.")},
        }},
    },
    {
        "name": "majatek_netto_percentyl_nbp",
        "title": "Twój majątek na tle polskich domów",
        "description": "Majątek minus długi obok badania NBP i GUS z 2016 r. (najnowsze takie dane dla Polski): jaka część gospodarstw domowych miała mniej, z poprawką na inflację. "
                       "Pokazuje też medianę, progi co 10% i z czego składa się majątek w Polsce i w strefie euro.",
        "inputSchema": {"type": "object", "required": ["aktywa"], "properties": {
            "aktywa": {**_LICZBA, "description": "Wszystko, co ma gospodarstwo domowe: mieszkanie, auto, firma, oszczędności, zł"},
            "dlugi": {**_LICZBA, "default": 0, "description": "Kredyty i pożyczki do spłaty, zł"},
        }},
    },
    {
        "name": "polska_vs_ue_eurostat",
        "title": "Polska na tle krajów Unii",
        "description": "Dane Eurostatu od 2005 r.: stopa oszczędności, PKB i spożycie na osobę według siły nabywczej, poziom cen, koszt mieszkania. Polska obok Niemiec, Czech, "
                       "Francji, Hiszpanii, Szwecji i średniej Unii: ostatni rok, zmiana i lata, w których Polska była wyżej.",
        "inputSchema": {"type": "object", "required": ["wskaznik"], "properties": {
            "wskaznik": {"type": "string", "enum": list(tlo.UE["wskazniki"])},
            "kraje": {"type": "array", "items": {"type": "string", "enum": list(tlo.KRAJE)}, "default": ["DE", "CZ", "UE"]},
        }},
    },
    {
        "name": "percentyl_zarobkow_gus",
        "title": "Twoja pensja na tle Polski",
        "description": "Jaka część zatrudnionych w Polsce zarabia mniej od podanej pensji (GUS, czerwiec 2026). Pokazuje też, ile brakuje do mediany albo o ile jest wyższa: w kraju, "
                       "w wybranym powiecie i w grupie wieku.",
        "inputSchema": {"type": "object", "required": ["kwota"], "properties": {
            "kwota": {**_LICZBA, "description": "Pensja miesięczna, zł"},
            "typ": {"type": "string", "enum": ["brutto", "netto"], "default": "brutto", "description": "Kwota przed składkami i podatkiem albo na rękę"},
            "powiat": {"type": "string", "description": "Powiat albo miasto na prawach powiatu, np. Radom, powiat radomski, bielski (śląskie), albo kod TERYT"},
            "wiek": {"type": "string", "enum": list(rejestry.WIEK)},
        }},
    },
    {
        "name": "powiat_finanse_gus",
        "title": "Finanse w Twoim powiecie",
        "description": "Jeden z 380 powiatów według GUS: mediana pensji, bezrobocie, cena metra mieszkania, część mieszkańców w wieku emerytalnym i prognoza ludności do 2060 r. "
                       "Każda liczba z miejscem w kraju i w województwie.",
        "inputSchema": {"type": "object", "required": ["powiat"], "properties": {
            "powiat": {"type": "string", "description": "Nazwa albo kod TERYT, np. Radom, powiat radomski, bielski (śląskie), 1463"},
        }},
    },
    {
        "name": "marza_bankow_nbp",
        "title": "Ile banki płacą, a ile biorą",
        "description": "Średnie oprocentowanie nowych lokat i nowych kredytów w Polsce od 2015 r. (NBP) i różnica między nimi, miesiąc po miesiącu, obok stopy NBP i obligacji EDO. "
                       "Podaje też największą i najmniejszą różnicę w wybranym okresie oraz odsetki od kwoty.",
        "inputSchema": {"type": "object", "properties": {
            "kredyt": {"type": "string", "enum": ["mieszkaniowe", "konsumpcyjne"], "default": "mieszkaniowe"},
            "od": {"type": "string", "description": "Pierwszy miesiąc, np. 2022-01; bez niego wynik jest za jeden miesiąc"},
            "do": {"type": "string", "description": "Ostatni miesiąc, domyślnie najnowszy w danych"},
            "kwota": {**_LICZBA, "default": 10000, "description": "Od tej kwoty liczymy rok odsetek, zł"},
        }},
    },
    {
        "name": "czy_dostales_podwyzke_gus",
        "title": "Czy pensja rośnie szybciej niż ceny",
        "description": "Porównuje dawną pensję z dzisiejszą po inflacji GUS (od 1995 r., miesiąc po miesiącu): ile trzeba dziś zarabiać, żeby kupić to samo co wtedy, "
                       "i o ile zmieniła się pensja po odjęciu wzrostu cen.",
        "inputSchema": {"type": "object", "required": ["rok_od", "pensja_kiedys", "pensja_dzis"], "properties": {
            "rok_od": {"type": "integer", "description": "Rok, z którego jest dawna pensja, od 1995"},
            "miesiac_od": {"type": "integer", "default": 1, "description": "Miesiąc dawnej pensji, 1-12"},
            "pensja_kiedys": {**_LICZBA, "description": "Dawna pensja miesięczna, zł"},
            "pensja_dzis": {**_LICZBA, "description": "Dzisiejsza pensja miesięczna, liczona tak samo (obie na rękę albo obie brutto), zł"},
        }},
    },
    {
        "name": "koszt_godziny_zycia",
        "title": "Ile godzin pracy kosztuje zakup",
        "description": "Liczy prawdziwą stawkę za godzinę, razem z dojazdami i kosztami pracy, i przelicza cenę zakupu na godziny, dni i miesiące pracy.",
        "inputSchema": {"type": "object", "required": ["netto", "koszt_zakupu"], "properties": {
            "netto": {**_LICZBA, "description": "Pensja miesięczna na rękę, zł"},
            "godziny_tygodniowo": {**_LICZBA, "default": 40, "description": "Ile godzin naprawdę pracujesz w tygodniu, z nadgodzinami"},
            "dojazd_min_dziennie": {**_LICZBA, "default": 0, "description": "Dojazd tam i z powrotem, minuty dziennie"},
            "koszty_pracy_mies": {**_LICZBA, "default": 0, "description": "Paliwo, bilet, jedzenie w pracy, zł miesięcznie"},
            "koszt_zakupu": {**_LICZBA, "description": "Cena rzeczy, zł; przy ratach jedna rata, przy abonamencie opłata za miesiąc"},
            "platnosc": {"type": "string", "enum": ["raz", "raty", "abonament"], "default": "raz", "description": "raty = raty 0%"},
            "liczba_rat": {"type": "integer", "minimum": 2, "maximum": 180, "description": "Tylko przy ratach"},
        }},
    },
    {
        "name": "kula_sniezna_vs_lawina",
        "title": "Kilka długów: który spłacać najpierw",
        "description": "Porównuje dwa sposoby spłaty kilku długów przy tej samej kwocie co miesiąc: lawinę (najpierw najwyżej oprocentowany) i kulę śnieżną (najpierw najmniejszy). "
                       "Podaje odsetki, liczbę miesięcy i koniec każdego długu.",
        "inputSchema": {"type": "object", "required": ["dlugi"], "properties": {
            "dlugi": {"type": "array", "description": "Lista długów, od 1 do 30", "items": {"type": "object", "required": ["saldo", "oprocentowanie", "rata"], "properties": {
                "nazwa": {"type": "string"}, "saldo": {**_LICZBA, "description": "Ile zostało do spłaty, zł"},
                "oprocentowanie": {**_LICZBA, "description": "Rocznie, % (raty 0% = 0)"}, "rata": {**_LICZBA, "description": "Dzisiejsza rata miesięczna, zł"}}}},
            "doplata_mies": {**_LICZBA, "default": 0, "description": "Ile dopłacisz co miesiąc ponad raty, zł"},
        }},
    },
    {
        "name": "koszty_tfi_oficjalne_kid",
        "title": "Ile zwykle kosztuje fundusz TFI",
        "description": "Mediana rocznego kosztu funduszy w czterech grupach, policzona z dokumentów KID 12 towarzystw (nie z całego rynku), i ile taki koszt zabiera z wpłaty po latach. "
                       "Możesz podać koszt swojego funduszu z KID i porównać go z medianą. Bez nazw funduszy.",
        "inputSchema": {"type": "object", "required": ["kategoria"], "properties": {
            "kategoria": {"type": "string", "enum": list(tfi.MEDIANY)},
            "oplata_funduszu": {**_LICZBA, "description": "Roczny koszt Twojego funduszu z KID, %: bieżące, transakcyjne i za wynik razem"},
            "kwota": {**_LICZBA, "default": 10000, "description": "Jednorazowa wpłata, zł"},
            "lata": {"type": "integer", "default": 10},
            "zwrot_przed_kosztami": {**_LICZBA, "default": 5, "description": "Założony zysk rocznie przed kosztami, %"},
        }},
    },
    {
        "name": "jdg_vs_spolka_2027",
        "title": "Własna firma czy spółka z o.o. w 2027 roku",
        "description": "Porównuje jeden rok w pięciu wariantach: JDG na skali, liniowym i ryczałcie oraz spółka z o.o. na zwykłym CIT i na estońskim CIT. Uwzględnia składki, daninę solidarnościową, "
                       "podatek od dywidendy, droższą księgowość i zysk zostawiony w spółce. Symulacja edukacyjna, stawki z ustaw na 2027 rok.",
        "inputSchema": {"type": "object", "required": ["przychod_rok", "na_zycie_mies"], "properties": {
            "przychod_rok": {**_LICZBA, "description": "Przychód firmy w roku bez VAT, zł"},
            "koszty_rok": {**_LICZBA, "default": 0, "description": "Koszty firmy w roku bez składek właściciela, zł"},
            "na_zycie_mies": {**_LICZBA, "description": "Ile chcesz mieć co miesiąc na życie, na rękę, zł"},
            "zus": {"type": "string", "enum": list(_ZUS_JDG), "default": "duzy", "description": "ZUS na JDG"},
            "stawka_ryczaltu": {**_LICZBA, "default": 12, "description": "Stawka ryczałtu, %"},
            "wspolnicy": {"type": "string", "enum": ["jeden", "kilku"], "default": "jeden", "description": "Jedyny wspólnik płaci ZUS i zdrowotną, przy kilku składek nie ma"},
            "ksiegowosc_spolki_mies": {**_LICZBA, "default": 1200, "description": "Księgowość spółki, zł miesięcznie (założenie, wpisz swoją)"},
        }},
    },
    {
        "name": "timing_vs_dca_pln",
        "title": "Czekać na krach czy kupować co miesiąc",
        "description": "Ta sama kwota co roku i sześć sposobów zakupu akcji z USA w złotych od 1996 r.: w styczniu, co miesiąc, w najtańszym i najdroższym miesiącu roku, dopiero po spadku i wcale. "
                       "Podaje też, jak często czekanie przegrywało dla wszystkich lat startu.",
        "inputSchema": {"type": "object", "properties": {
            "rok_startu": {"type": "integer", "default": 2000, "description": f"Od {timing.OD} do {timing.DO}"},
            "lata": {"type": "integer", "description": "Ile pełnych lat, domyślnie 15 albo do końca danych"},
            "wplata_roczna": {**_LICZBA, "default": 12000, "description": "Kwota na każdy rok, zł"},
            "spadek": {**_LICZBA, "default": 20, "description": "Na jaki spadek od szczytu czekasz, %"},
        }},
    },
]

FUNKCJE = {
    "policz_oki_2027": policz_oki_2027,
    "sprawdz_aktywo_w_oki": sprawdz_aktywo_w_oki,
    "kolejnosc_kont_2027": kolejnosc_kont_2027,
    "porownaj_obligacje_skarbowe": porownaj_obligacje_skarbowe,
    "nadplata_kredytu_vs_etf": nadplata_kredytu_vs_etf,
    "policz_rebalancing_bez_belki": policz_rebalancing_bez_belki,
    "wyciagnij_koszty_z_kid": wyciagnij_koszty_z_kid,
    "policz_zamiane_obligacji": policz_zamiane_obligacji,
    "policz_emeryture_swr_pln": policz_emeryture_swr_pln,
    "policz_ppk_zostac_czy_wypisac": policz_ppk_zostac_czy_wypisac,
    "refinansowanie_kredytu_pl": refinansowanie_kredytu_pl,
    "ppk_zostac_czy_zwrot_pl": ppk_zostac_czy_zwrot_pl,
    "osiemset_plus_18_lat_pl": osiemset_plus_18_lat_pl,
    "koszt_czekania_start_pl": koszt_czekania_start_pl,
    "auto_nowe_vs_uzywane_pl": auto_nowe_vs_uzywane_pl,
    "pit38_fifo_pl": pit38_fifo_pl,
    "dywidenda_zagraniczna_wht_pl": dywidenda_zagraniczna_wht_pl,
    "cztery_piate_etatu_pl": cztery_piate_etatu_pl,
    "oplata_tfi_vs_etf_i_acc_dist_pl": oplata_tfi_vs_etf_i_acc_dist_pl,
    "kalkulator_uop_vs_jdg_2027": kalkulator_uop_vs_jdg_2027,
    "luka_emerytalna_zus": luka_emerytalna_zus,
    "porownaj_etf_pl": porownaj_etf_pl,
    "optymalizuj_kolejnosc_kont": optymalizuj_kolejnosc_kont,
    "zerwij_czy_trzymaj_obligacje": zerwij_czy_trzymaj_obligacje,
    "wynajem_vs_etf": wynajem_vs_etf,
    "sprawdz_fundusz_tfi": sprawdz_fundusz_tfi,
    "ceny_mieszkan_miasto": ceny_mieszkan_miasto,
    "policz_dywidendy_vs_etf": policz_dywidendy_vs_etf,
    "policz_rsu_espp": policz_rsu_espp,
    "policz_leasing_co2_2027": policz_leasing_co2_2027,
    "policz_luke_zus": policz_luke_zus,
    "policz_koszt_auta_tco": policz_koszt_auta_tco,
    "koszt_brokera_ike_ikze_oki": koszt_brokera_ike_ikze_oki,
    "ulga_na_powrot": ulga_na_powrot,
    "podatki_pensja_2027": podatki_pensja_2027,
    "krach_historyczny_pln": krach_historyczny_pln,
    "kolejnosc_zwrotow_emerytura": kolejnosc_zwrotow_emerytura,
    "coast_fire_pl": coast_fire_pl,
    "obligacje_drabina": obligacje_drabina,
    "kolejnosc_wyplat_emerytura_60_90": kolejnosc_wyplat_emerytura_60_90,
    "prog_odwrocenia_porownania": prog_odwrocenia_porownania,
    "majatek_netto_percentyl_nbp": majatek_netto_percentyl_nbp,
    "polska_vs_ue_eurostat": polska_vs_ue_eurostat,
    "percentyl_zarobkow_gus": percentyl_zarobkow_gus,
    "powiat_finanse_gus": powiat_finanse_gus,
    "marza_bankow_nbp": marza_bankow_nbp,
    "czy_dostales_podwyzke_gus": czy_dostales_podwyzke_gus,
    "koszt_godziny_zycia": koszt_godziny_zycia,
    "kula_sniezna_vs_lawina": kula_sniezna_vs_lawina,
    "koszty_tfi_oficjalne_kid": koszty_tfi_oficjalne_kid,
    "jdg_vs_spolka_2027": jdg_vs_spolka_2027,
    "timing_vs_dca_pln": timing_vs_dca_pln,
}


# ================================================================ v7.0: narzędzia 53-71
from . import narzedzia_v7 as _v7  # noqa: E402  (na końcu, bo moduł korzysta z pomocników wyżej)

NARZEDZIA += _v7.NARZEDZIA
FUNKCJE.update(_v7.FUNKCJE)
SCIEZKI_PORTALU.update(_v7.SCIEZKI_PORTALU)

# ================================================================ v8.0: narzędzia 72-97
from . import narzedzia_v8 as _v8  # noqa: E402

NARZEDZIA += _v8.NARZEDZIA
FUNKCJE.update(_v8.FUNKCJE)
SCIEZKI_PORTALU.update(_v8.SCIEZKI_PORTALU)

# ================================================================ v8.1: narzędzia 98-100
from . import narzedzia_v81 as _v81  # noqa: E402

NARZEDZIA += _v81.NARZEDZIA
FUNKCJE.update(_v81.FUNKCJE)
SCIEZKI_PORTALU.update(_v81.SCIEZKI_PORTALU)

# ================================================================ v9: narzędzia 101-103
from . import narzedzia_v9 as _v9  # noqa: E402

NARZEDZIA += _v9.NARZEDZIA
FUNKCJE.update(_v9.FUNKCJE)
SCIEZKI_PORTALU.update(_v9.SCIEZKI_PORTALU)

# ================================================================ v10.1: narzędzia 105-108
from . import narzedzia_v10 as _v10  # noqa: E402

NARZEDZIA += _v10.NARZEDZIA
FUNKCJE.update(_v10.FUNKCJE)
SCIEZKI_PORTALU.update(_v10.SCIEZKI_PORTALU)

# ================================================================ v10.5: narzędzia 109-114, sześć ścieżek
from . import narzedzia_v105 as _v105  # noqa: E402

NARZEDZIA += _v105.NARZEDZIA
FUNKCJE.update(_v105.FUNKCJE)
SCIEZKI_PORTALU.update(_v105.SCIEZKI_PORTALU)

# ================================================================ v11.0: narzędzie 115, liczenie od celu
from . import narzedzia_v11 as _v11  # noqa: E402

NARZEDZIA += _v11.NARZEDZIA
FUNKCJE.update(_v11.FUNKCJE)
SCIEZKI_PORTALU.update(_v11.SCIEZKI_PORTALU)

# ================================================================ v11.5: narzędzia 116-117, badanie po numerze i stawka z cytatem
from . import narzedzia_v115 as _v115  # noqa: E402

NARZEDZIA += _v115.NARZEDZIA
FUNKCJE.update(_v115.FUNKCJE)
SCIEZKI_PORTALU.update(_v115.SCIEZKI_PORTALU)

# ================================================================ v11.6: narzędzie 118, PIT z kilkoma ulgami naraz
from . import narzedzia_v116 as _v116  # noqa: E402

NARZEDZIA += _v116.NARZEDZIA
FUNKCJE.update(_v116.FUNKCJE)
SCIEZKI_PORTALU.update(_v116.SCIEZKI_PORTALU)

# ================================================================ v12.0: narzędzia 119-122, najem, PIT-38 z sum, archiwa
from . import narzedzia_v12 as _v12  # noqa: E402

NARZEDZIA += _v12.NARZEDZIA
FUNKCJE.update(_v12.FUNKCJE)
SCIEZKI_PORTALU.update(_v12.SCIEZKI_PORTALU)

# ================================================================ v12.5: narzędzia 123-126, kryptowaluty, rzeczy, składka za rok, spadek i zachowek
from . import narzedzia_v125 as _v125  # noqa: E402

NARZEDZIA += _v125.NARZEDZIA
FUNKCJE.update(_v125.FUNKCJE)
SCIEZKI_PORTALU.update(_v125.SCIEZKI_PORTALU)

# ================================================================ v14: narzędzia 127-128, odsetki za zwłokę i terminy 2027
from . import narzedzia_v14 as _v14  # noqa: E402

NARZEDZIA += _v14.NARZEDZIA
FUNKCJE.update(_v14.FUNKCJE)
SCIEZKI_PORTALU.update(_v14.SCIEZKI_PORTALU)

# ================================================================ v8.2: granice między narzędziami i jednostki
from . import wybor as _opisy_narzedzi  # noqa: E402

_opisy_narzedzi.opisz(NARZEDZIA)
_opisy_narzedzi.dopisz_jednostki(NARZEDZIA)
