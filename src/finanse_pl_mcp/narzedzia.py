"""Narzędzia MCP: definicje (nazwa, opis, JSON Schema wejścia) i deterministyczne funkcje.

Każda odpowiedź ma te same pola: `wynik`, `zrodla`, `stan_danych`, `klauzula`. Zero losowania, zero sieci,
zero zewnętrznego AI: ten sam wsad daje zawsze ten sam wynik.
"""
from __future__ import annotations

import math

from . import (aktywa, emerytura, etat_koszty, etfy, kid, kredyt, luka_zus, najem, obligacje, oki, pit38, plan_kont, ppk,
               rebalancing, refinansowanie, uop_jdg, zamiana, zycie)
from . import __version__

STAN_DANYCH = "18.12.2026"
KLAUZULA = ("Obliczenia edukacyjne, nie stanowią porady inwestycyjnej ani podatkowej (KNF/ESMA). Wynik zależy od założeń "
            "podanych w wejściu. Przepisy i oferty sprawdzaj u źródła.")
USTAWA = "Ustawa o osobistych kontach inwestycyjnych z 3.07.2026, Dz.U. 2026 poz. 1098 (https://eli.gov.pl/api/acts/DU/2026/1098/text/T/D20261098L.pdf), odczyt 17–18.12.2026"
ZAOKR = ("Ordynacja podatkowa, art. 63 § 1: podstawę i podatek zaokrągla się do pełnych złotych (końcówki < 50 gr "
         "pomija się, ≥ 50 gr podwyższa); reguła ogólna, tekstu nie otwierałem w tym repozytorium")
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


def _odp(wynik, zrodla, uwagi=None, stan=STAN_DANYCH):
    d = {"wynik": wynik, "zrodla": zrodla, "stan_danych": stan, "klauzula": KLAUZULA,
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
        "srednie": {"OKI 25": grupy.get("oszcz", 0.0), "OKI 100": grupy.get("inw", 0.0),
                    "OKI Ø": grupy.get("niekwal", 0.0)},
        "sposob_sredniej": zrodlo_sredniej, "dzielnik_dni": dni,
        "zwolnione": {"OKI 25": p27["zwolnione_oszcz"], "OKI 100": p27["zwolnione_inw"],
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
            "opis": "Stopa zwrotu, od której pieniądze PONAD limit (albo w koszyku OKI Ø) dają na OKI więcej niż na "
                    "zwykłym koncie z Belką 19%.",
            "lokata_obligacje_odsetki_co_rok": {"2027 (0,85%)": oki.prog_coroczna_belka(oki.STAWKA_2027),
                                                "2028+": oki.prog_coroczna_belka(t28)},
            "etf_akumulujacy_10_lat": {"0,85%": oki.prog_akum(10, oki.STAWKA_2027), "2028+": oki.prog_akum(10, t28)},
            "etf_akumulujacy_20_lat": {"0,85%": oki.prog_akum(20, oki.STAWKA_2027), "2028+": oki.prog_akum(20, t28)},
        },
    }
    uwagi = ["Kolejność zwolnień (art. 26): najpierw OKI 25 do 25 000 zł, potem OKI 100 do 100 000 zł minus to, co "
             "zużył OKI 25. Limity się nie sumują: razem max 100 000 zł.",
             "Średnia (art. 23 ust. 2 i 4): (suma dziennych wycen + suma min(wpłaty, wypłaty) z każdego dnia) / 365 "
             "albo 366. Zwykła wpłata jest już w wycenie i nie liczy się drugi raz.",
             "Średnie ze wszystkich OKI podatnika sumuje się (art. 23 ust. 1).",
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
            "najlepsza": max(wszystkie, key=wszystkie.get),
        }
    uwagi = [f"Kolejność: IKZE (limit 2027: {oki.LIMIT_IKZE_2027:,.2f} zł) → IKE ({oki.LIMIT_IKE_2027:,.0f} zł) → "
             f"OKI (do {oki.LIMIT_LACZNY:,.0f} zł aktywów kwalifikowanych) → zwykłe konto.".replace(",", " "),
             "Kapitał wpłacony raz, na początku 2027; limity IKE/IKZE tylko z 2027 r. (bez kolejnych lat wpłat).",
             "IKZE: zwrot PIT (prog_pit × wpłata) po roku; wypłata po 65 r.ż. z 10% podatku. IKE: wypłata bez "
             "podatku po spełnieniu warunków wieku na końcu horyzontu (ZAŁOŻENIE).",
             "OKI: aktywa kwalifikowane (koszyk OKI 100) o tej samej stopie; zwykłe konto: ETF akumulujący, Belka 19% "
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
    zwykle = obligacje.ranking(kwota, mies, infl, "zwykle", lok)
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
             "ROR i DOR: oprocentowanie zmienne przyjęte stałe jak w 1. miesiącu (stopa NBP bez zmian, ZAŁOŻENIE).",
             "Indeksowane (COI, EDO, ROS, ROD): od 2. roku max(inflacja, 0) + marża; inflacja = Twoja prognoza, stała.",
             "Opłata za wcześniejszy wykup: TOS/EDO/ROS/ROD najwyżej do wysokości odsetek; COI w 1. roku do wysokości "
             "odsetek, potem pełna; ROR/DOR w 2. i dalszych miesiącach pełna (także z kapitału); OTS bez opłaty i bez "
             "odsetek.",
             "OKI 25: zwolnienie do 25 000 zł średniej (art. 26 ust. 1 pkt 1 lit. b), nadwyżka 0,85% w 2027 r. "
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
    return _odp(wynik, ["Algorytm deterministyczny (kalkulator #15, projekt „Finanse po inżyniersku”)"], uwagi)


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
                        "Wzór kosztu: kalkulator #6 projektu „Finanse po inżyniersku”"], uwagi)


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
    w = zamiana.porownaj(stara, k0, n, stopy, nowa, infl, konto, hor, oplata_starej)
    wynik = {"stara": {"kod": stara["kod"], "sztuk": n, "miesiace_od_zakupu": k0,
                       "oprocentowanie_okresow": stopy, "marza_dalej": stara["marza"],
                       "oplata_za_wykup_zl_szt": stara["oplata"] if oplata_starej is None else oplata_starej},
             "nowa": {"kod": nowa["kod"], "oprocentowanie_1_okres": nowa["pierwsza"], "marza": nowa["marza"],
                      "oplata_za_wykup_zl_szt": nowa["oplata"], "oferta": obligacje.OFERTA["miesiac"]},
             "inflacja_zalozona": infl, "konto": konto, **w}
    uwagi = ["Zerwanie = przedterminowy wykup starej serii z opłatą i Belką, potem zakup nowej po 100 zł. Zamiana po "
             f"cenie {zamiana.CENA_ZAMIANY:.2f} zł jest możliwa tylko przy wykupie w terminie (obligacjeskarbowe.pl, "
             "strona EDO, odczyt 18.12.2026: „zazwyczaj wynosi 99,90 zł”).",
             "Obie ścieżki wycenione na gotówkę: ile dostajesz, gdy w danym miesiącu wszystko wykupisz (nowa seria "
             "przed terminem też płaci opłatę i Belkę). Kupony po drodze leżą w gotówce bez odsetek.",
             "break_even_miesiac: pierwszy miesiąc, od którego zamiana wygrywa aż do końca horyzontu; None = do końca "
             "horyzontu trzymanie starej daje więcej.",
             "Starsze serie mają inne marże i opłaty niż oferta z grudnia 2026: podaj `marza_starej` i "
             "`oplata_wykupu_starej_zl` z listu emisyjnego swojej serii, inaczej narzędzie przyjmie wartości z "
             "bieżącej oferty (ZAŁOŻENIE).",
             "Inflacja = Twoja prognoza, stała; ROR/DOR przy stałej stopie NBP (ZAŁOŻENIE).",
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
@_z_portalem
def refinansowanie_kredytu_pl(args: dict) -> dict:
    kwota = _liczba(args, "kwota_pozostala", minimum=1)
    n = int(round(_liczba(args, "lata_pozostale", minimum=0.25, maksimum=40) * 12))
    st = _stopa(_liczba(args, "oprocentowanie_stare", minimum=0, maksimum=50))
    nw = _stopa(_liczba(args, "oprocentowanie_nowe", minimum=0, maksimum=50))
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
             "miesiecy_od_podpisania": od,
             "oplaca_sie": m is not None and w["oszczednosc_do_konca"] > 0,
             "werdykt": (f"Koszty {w['koszty_razem']:,.0f} zł wracają w {m}. miesiącu; do końca kredytu zostaje "
                         f"{w['oszczednosc_do_konca']:,.0f} zł.".replace(",", " ") if m else
                         "Koszty nie wracają przed końcem kredytu: przeniesienie się nie opłaca.")}
    uwagi = ["Ta sama kwota i pozostały okres, rata równa (stopa nominalna / 12); oszczędność = rata stara − rata nowa, "
             "bez dyskontowania. Stopy stałe przez cały okres: to porównanie, nie prognoza WIBOR-u/WIRON-u.",
             "Koszty domyślne: wpis 200 zł + wykreślenie 100 zł (opłaty sądowe), PCC 19 zł, wycena 700 zł (ZAŁOŻENIE), "
             "pomost +1 pp marży przez 3 miesiące (ZAŁOŻENIE), prowizja nowego banku 0%.",
             "Rekompensata (art. 40): stopa zmienna: tylko do 36. miesiąca od umowy, min(odsetki za rok, 3% spłacanej "
             "kwoty); stopa stała: w okresie stałej stopy do kosztów banku (ust. 7), wpisz je w `koszt_banku_stala`, "
             "inaczej liczymy tę samą górną granicę.",
             "Nowy bank może wymagać droższych ubezpieczeń albo konta: dopisz je w `inne_koszty`."]
    return _odp(wynik, [oki.ZRODLA_OKI["UKH-40"], oki.ZRODLA_OKI["UKSC-42"], "Wzór annuitetowy"], uwagi)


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
    uwagi = ["Każda wpłata to osobna transza: ROD (12 lat) i ROS (6 lat) z oferty MF z grudnia 2026, w 1. roku 5,60% / "
             "5,00%, potem inflacja + marża 2,50 / 2,00 pp; po wykupie w terminie Belka i ponowny zakup na tych samych "
             "warunkach. Na koniec przedterminowy wykup: opłata 3 / 2 zł od 100 zł najwyżej do wysokości odsetek, Belka.",
             "ETF 80/20: wpłata na początku miesiąca, stopa nominalna = (1 + realna) × (1 + inflacja) − 1, Belka na końcu "
             "(na IKE bez podatku). Domyślna realna 5,38% to historia 2002–2025, nie prognoza; 18 lat może być słabych.",
             "„W dzisiejszych zł” = wartość / (1 + inflacja)^lata; „realnie vs wpłaty” porównuje z wpłatami w cenach "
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
             "prognoza), więc kwoty są w dzisiejszych złotych. Cel = kapitał z tej samej wpłaty od dziś do wieku "
             "docelowego.", "Potrzebna wpłata = cel ÷ wartość przyszła 1 zł wpłacanego przez krótszy okres.",
             "Bez podatków i opłat; w prawdziwym rynku kolejność lat zmienia wynik."]
    return _odp(wynik, [zycie.ZRODLO_80_20, "Wzór na wartość przyszłą wpłat (renta płatna z góry)"], uwagi)


# ================================================================ 15. auto_nowe_vs_uzywane_pl
_AUTO_DOM = {"nowe": {"cena": 120_000, "spadek_1": 20, "spadek": 11, "spalanie": 6.5, "ubezp": 3200, "serwis": 1500},
             "uzywane": {"cena": 66_000, "spadek_1": 9, "spadek": 9, "spalanie": 7.0, "ubezp": 2200, "serwis": 3000}}


@_z_portalem
def auto_nowe_vs_uzywane_pl(args: dict) -> dict:
    auta = {}
    for k, dom in _AUTO_DOM.items():
        auta[k] = {"cena": _liczba(args, f"cena_{k}", dom["cena"], minimum=1),
                   "spadek_1": _stopa(_liczba(args, f"spadek_1_rok_{k}", dom["spadek_1"], minimum=0, maksimum=90)),
                   "spadek": _stopa(_liczba(args, f"spadek_roczny_{k}", dom["spadek"], minimum=0, maksimum=90)),
                   "spalanie": _liczba(args, f"spalanie_{k}", dom["spalanie"], minimum=0, maksimum=40),
                   "ubezp": _liczba(args, f"ubezpieczenie_{k}", dom["ubezp"], minimum=0),
                   "serwis": _liczba(args, f"serwis_{k}", dom["serwis"], minimum=0)}
    lat = int(_liczba(args, "lata", 10, minimum=1, maksimum=30))
    km = _liczba(args, "km_rocznie", 15_000, minimum=0, maksimum=200_000)
    pal = _liczba(args, "cena_paliwa", 5.85, minimum=0, maksimum=50)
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
             "Domyślne parametry aut (120 000 zł nowe, 66 000 zł 5-letnie, spadki, spalanie, OC/AC, serwis) to "
             "ZAŁOŻENIA do podmiany na konkretny model. Bez gwarancji, awarii, leasingu i kredytu."]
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
UPO_DYWIDENDY = {"USA": 0.15}   # UPO Polska–USA z 8.10.1974, art. 11: 15% (reguła powszechnie znana, tekstu umowy nie otwierałem)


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
             "`limit_odliczenia`='upo' (domyślnie, praktyka organów podatkowych): odliczasz najwyżej stawkę z umowy o "
             "unikaniu podwójnego opodatkowania; nadwyżkę (np. USA bez W-8BEN: 30% − 15%) odzyskujesz za granicą. "
             "'19': linia części wyroków NSA (odliczenie do 19% bez limitu umowy); spór otwarty, sprawdź u doradcy.",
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
             "kwota zmniejszająca 3 600 zł; bez limitu 30-krotności składek, bez PPK i ulg (ZAŁOŻENIE).",
             "Koszt jednego wolnego dnia = różnica netto rocznie ÷ 52 (przy wymiarze 80%: wolny piątek).",
             "Emerytura: 19,52% utraconego brutto co rok, waloryzowane realnie 0% albo 2%, podzielone przez dalsze trwanie "
             "życia GUS (tablica 1.04.2026–31.03.2027). Wynik w dzisiejszych złotych, bez emerytury minimalnej.",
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
    return _odp(wynik, ["Model kosztów ETF (podatki_i_koszty_etf.py, projekt „Finanse po inżyniersku”)",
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
             "2027. Na skali 9%, na liniowym 4,9% dochodu, nie mniej niż od płacy minimalnej.",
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
    uwagi = ["Wszystkie kwoty w dzisiejszych złotych, wszystkie stopy PONAD inflację (ZAŁOŻENIA).",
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
_OKI_FILTR = {"zwolniony_100": "OKI 100", "bez_zwolnienia": "OKI Ø"}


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
             "OKI 100: zwolnienie do 100 000 zł średniej wartości; OKI Ø: podatek od aktywów od pierwszej złotówki (0,85% w 2027). "
             "Zagraniczny ETF, np. VWCE, nie ma zwolnienia. Koszyk potwierdza instytucja prowadząca OKI.",
             "Dist: od każdej dywidendy na zwykłym koncie co roku 19% (`belka_od_dywidend_rocznie_zwykle_konto`). Acc odkłada "
             "podatek do sprzedaży; na IKE i IKZE nie ma różnicy podatkowej w Polsce.",
             "`polityka_sprawdzona` = false: polityki dywidend BETA ETF nie potwierdziłem na stronie źródłowej. Dostępność u "
             "brokera i aktualny TER sprawdź w KID."]
    zrodla = sorted({x["zrodlo"] for x in w})[:20] or ["https://www.justetf.com", "https://betaetf.pl/nasze-fundusze"]
    return _odp(wynik, [f"{z} (odczyt 22.12.2026)" for z in zrodla] + [USTAWA, aktywa.ZRODLO_AGIO], uwagi, STAN_21)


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
                     "warto": z_ppk > sam}
        if ppk_wynik["warto"]:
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
             "Aktywa „etf_gpw” są w koszyku OKI 100 (zwolnienie do 100 000 zł); „etf_zagraniczny”, np. VWCE, nie ma zwolnienia. "
             "Stawka OKI: 0,85% w 2027, potem 19% stopy referencyjnej NBP (ZAŁOŻENIE, domyślnie 3,75% → 0,71%).",
             "PPK liczone osobno, na złotówkę własną, bo wpłata schodzi z pensji. Zwrot PIT: z `pensja_brutto` dokładnie ze skali, "
             "z `prog_pit` stałą stawką. IKZE na ryczałcie: wpisz swoją stawkę ryczałtu. Drogie długi spłać przed inwestowaniem."]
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
    if stara["typ"] == "inflacja":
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
    trzymaj = zamiana.sciezka_starej(stara, k, n, stopy, infl, konto, H)["gotowka"]
    ranking = []
    for o in obligacje.OBLIGACJE:
        s = obligacje.symuluj_obligacje(o, zerw["gotowka"], H, infl, konto)
        ranking.append({"seria": o["kod"], "na_reke": s["koniec"], "roznica_wobec_trzymania": s["koniec"] - trzymaj,
                        "tylko_800_plus": o["tylko800"], "dostepna": rodzina or not o["tylko800"]})
    ranking.sort(key=lambda x: (-x["na_reke"], x["seria"]))
    if _jest(args, "lokata"):
        s = obligacje.symuluj_lokate(_stopa(_liczba(args, "lokata", minimum=0, maksimum=50)), zerw["gotowka"], H, infl, konto)
        lok = {"na_reke": s["koniec"], "roznica_wobec_trzymania": s["koniec"] - trzymaj}
    else:
        lok = None
    naj = next(x for x in ranking if x["dostepna"])
    opcje = [(naj["na_reke"], f"zerwij i kup {naj['seria']}")] + ([(lok["na_reke"], "zerwij i załóż lokatę")] if lok else [])
    best = max(opcje)
    werdykt = best[1] if best[0] > trzymaj + 0.005 else "trzymaj"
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
        f"{obligacje.OFERTA['miesiac']}, pełne sztuki po 100 zł. Kupony (COI, ROR, DOR) leżą bez odsetek.",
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
             "ETF: Belka 19% raz na końcu, na IKE 0% do rocznego limitu; EDO: oferta z grudnia 2026, potem inflacja + marża, "
             "Belka co 10 lat. `czynsz_rownowagi_z_ETF` = None: nawet 5% ceny miesięcznie nie wystarcza.",
             "Rachunek nie wycenia Twojego czasu, najemcy, który nie płaci, ani tego, że mieszkanie to jedno aktywo na kredyt."]
    return _odp(wynik, [oki.ZRODLA_OKI["NAJEM"], obligacje.OFERTA["zrodlo"] + f" (oferta {obligacje.OFERTA['miesiac']})",
                        oki.ZRODLA_OKI["MP-IKE"]], uwagi, STAN_21)


# ================================================================ definicje dla tools/list
_LICZBA = {"type": "number"}
NARZEDZIA = [
    {
        "name": "policz_oki_2027",
        "title": "Podatek OKI 2027 i 2028+",
        "description": "Liczy podatek od wartości aktywów na Osobistym Koncie Inwestycyjnym (OKI, Dz.U. 2026 poz. 1098): "
                       "średnią (art. 23, dzielnik 365/366), zwolnienia w koszykach OKI 25 / OKI 100 / OKI Ø (art. 26), "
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
        "description": "Zwraca koszyk podatkowy aktywa na OKI (OKI 25 / OKI 100 / OKI Ø / niedozwolone) z artykułem ustawy "
                       "Dz.U. 2026 poz. 1098 i statusem klauzuli 70% ze statutów BETA ETF (AgioFunds, stan 18.12.2026). "
                       "Przykłady: VWCE, BETA ETF WIG20TR, BETA ETF S&P 500 PLN-Hedged, EDO, złoto ETC, gotówka u brokera, opcje.",
        "inputSchema": {"type": "object", "required": ["aktywo"], "properties": {
            "aktywo": {"type": "string", "description": "Nazwa, ticker albo kategoria aktywa"}}},
    },
    {
        "name": "kolejnosc_kont_2027",
        "title": "Kolejność kont IKZE → IKE → OKI",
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
        "description": "Porównuje 8 detalicznych obligacji skarbowych z oferty MF z grudnia 2026 (OTS, ROR, DOR, TOS, COI, "
                       "EDO, ROS, ROD) dla kwoty, horyzontu i prognozy inflacji: zwykłe konto z Belką, OKI 25 i IKE, z "
                       "opłatą za wcześniejszy wykup. Opcjonalnie dokłada lokatę do rankingu.",
        "inputSchema": {"type": "object", "required": ["kwota"], "properties": {
            "kwota": {**_LICZBA, "description": "zł"},
            "horyzont_lata": {**_LICZBA, "default": 1},
            "horyzont_miesiace": {"type": "integer", "description": "Zamiast lat, np. 18"},
            "inflacja": {**_LICZBA, "default": 3, "description": "Prognoza średniej inflacji rocznej, %"},
            "lokata": {**_LICZBA, "description": "Opcjonalnie: oprocentowanie lokaty, %"},
            "stopa_ref_nbp": {**_LICZBA, "default": 3.75, "description": "Stopa referencyjna NBP z 31.10 dla podatku OKI od 2028 r., % (założenie)"},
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
                       "kupioną lata temu) i kupić nową z oferty MF z grudnia 2026: koszt zerwania (opłata za wykup + "
                       "Belka 19%), wartość obu ścieżek na gotówkę do wykupu starej serii i miesiąc break-even, od "
                       "którego zamiana wygrywa. Użyj, gdy ktoś pyta, czy przenieść stare obligacje do nowych.",
        "inputSchema": {"type": "object", "required": ["stara_kod", "miesiace_od_zakupu"], "properties": {
            "stara_kod": {"type": "string", "enum": ["OTS", "ROR", "DOR", "TOS", "COI", "EDO", "ROS", "ROD"]},
            "kwota_nominalna": {**_LICZBA, "description": "Wartość nominalna starej serii, zł (100 zł = 1 sztuka)"},
            "sztuk": {"type": "integer", "description": "Zamiast kwoty: liczba obligacji"},
            "miesiace_od_zakupu": {"type": "integer", "description": "Ile pełnych miesięcy minęło od zakupu starej serii"},
            "oprocentowanie_okresow": {"type": "array", "items": _LICZBA,
                                       "description": "Oprocentowanie każdego rozpoczętego rocznego okresu starej serii w %, od roku 1 (z tabeli odsetkowej), np. [7.25, 6.8, 5.5]"},
            "marza_starej": {**_LICZBA, "description": "Marża starej serii ponad inflację, % (np. 1,25 dla EDO z 2023)"},
            "oplata_wykupu_starej_zl": {**_LICZBA, "description": "Opłata za wcześniejszy wykup starej serii, zł/szt. (z listu emisyjnego)"},
            "nowa_kod": {"type": "string", "enum": ["OTS", "ROR", "DOR", "TOS", "COI", "EDO", "ROS", "ROD"],
                         "description": "Nowa seria z bieżącej oferty (domyślnie ta sama co stara)"},
            "inflacja": {**_LICZBA, "default": 3, "description": "Prognoza średniej inflacji rocznej, %"},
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
                       "Pracy, Belka) oraz wypisanie i samodzielne inwestowanie tej samej kwoty.",
        "inputSchema": {"type": "object", "required": ["pensja_brutto"], "properties": {
            "pensja_brutto": {**_LICZBA, "description": "Miesięczne wynagrodzenie brutto, zł"},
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
                       "hipotecznym przed 36. miesiącem), miesiąc zwrotu kosztów i oszczędność do końca kredytu. Użyj, "
                       "gdy ktoś pyta, czy opłaca się refinansować kredyt.",
        "inputSchema": {"type": "object", "required": ["kwota_pozostala", "lata_pozostale", "oprocentowanie_stare",
                                                       "oprocentowanie_nowe"], "properties": {
            "kwota_pozostala": {**_LICZBA, "description": "Kapitał do spłaty, zł"},
            "lata_pozostale": {**_LICZBA, "description": "Pozostały okres kredytu, lata"},
            "oprocentowanie_stare": {**_LICZBA, "description": "Obecne oprocentowanie nominalne, %"},
            "oprocentowanie_nowe": {**_LICZBA, "description": "Oprocentowanie w nowym banku, %"},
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
                       "konto 0%, obligacje rodzinne ROD i ROS z oferty MF z grudnia 2026 (transze, odnowienia, Belka, "
                       "opłata za przedterminowy wykup) i ETF 80/20 po Belce albo na IKE, nominalnie, w dzisiejszych zł i "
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
                       "tyle samo. Realnie, w dzisiejszych złotych.",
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
                       "zainwestuje różnicę ceny i kosztów. Wszystkie parametry auta do podmiany.",
        "inputSchema": {"type": "object", "properties": {
            "cena_nowe": {**_LICZBA, "default": 120000, "description": "zł"},
            "spadek_1_rok_nowe": {**_LICZBA, "default": 20, "description": "Utrata wartości w 1. roku, %"},
            "spadek_roczny_nowe": {**_LICZBA, "default": 11, "description": "Utrata wartości w kolejnych latach, %/rok"},
            "spalanie_nowe": {**_LICZBA, "default": 6.5, "description": "l/100 km"},
            "ubezpieczenie_nowe": {**_LICZBA, "default": 3200, "description": "OC + AC, zł/rok"},
            "serwis_nowe": {**_LICZBA, "default": 1500, "description": "Serwis i części, zł/rok"},
            "cena_uzywane": {**_LICZBA, "default": 66000, "description": "zł"},
            "spadek_1_rok_uzywane": {**_LICZBA, "default": 9, "description": "Utrata wartości w 1. roku, %"},
            "spadek_roczny_uzywane": {**_LICZBA, "default": 9, "description": "Utrata wartości w kolejnych latach, %/rok"},
            "spalanie_uzywane": {**_LICZBA, "default": 7.0, "description": "l/100 km"},
            "ubezpieczenie_uzywane": {**_LICZBA, "default": 2200, "description": "OC + AC, zł/rok"},
            "serwis_uzywane": {**_LICZBA, "default": 3000, "description": "Serwis i części, zł/rok"},
            "lata": {"type": "integer", "default": 10},
            "km_rocznie": {**_LICZBA, "default": 15000},
            "cena_paliwa": {**_LICZBA, "default": 5.85, "description": "zł/l (Pb95, e-petrol 16.12.2026)"},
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
        "description": "Szacuje przyszłą emeryturę z ZUS w dzisiejszych złotych (etat albo JDG), stopę zastąpienia, lukę do kwoty, "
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
                       "statusem na OKI. Porównuje podane tickery lub ISIN albo filtruje po rynku i koszcie, i liczy koszt w "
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
        "title": "Gdzie wpłacać co miesiąc: poduszka, PPK, IKZE, IKE, OKI",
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
                                       "description": "Oprocentowanie każdego rozpoczętego roku serii, %, np. [6.8, 5.5]"},
            "marza": {**_LICZBA, "description": "Marża serii ponad inflację, % (z listu emisyjnego)"},
            "oplata_zl": {**_LICZBA, "description": "Opłata za wcześniejszy wykup, zł/szt. (z listu emisyjnego)"},
            "inflacja": {**_LICZBA, "default": 3, "description": "Prognoza średniej inflacji, %"},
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
}
