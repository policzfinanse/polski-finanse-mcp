"""Narzędzia MCP: definicje (nazwa, opis, JSON Schema wejścia) i deterministyczne funkcje.

Każda odpowiedź ma te same pola: `wynik`, `zrodla`, `stan_danych`, `klauzula`. Zero losowania, zero sieci,
zero zewnętrznego AI: ten sam wsad daje zawsze ten sam wynik.
"""
from __future__ import annotations

import math

from . import aktywa, emerytura, etat_koszty, kid, kredyt, obligacje, oki, pit38, ppk, rebalancing, refinansowanie, zamiana, zycie
from . import __version__

STAN_DANYCH = "18.12.2026"
KLAUZULA = ("Materiał edukacyjny i wyliczenie matematyczne, nie rekomendacja inwestycyjna ani doradztwo podatkowe "
            "(KNF/ESMA). Wynik zależy od założeń podanych w wejściu. Przepisy i oferty sprawdzaj u źródła.")
USTAWA = "Ustawa o osobistych kontach inwestycyjnych z 3.07.2026, Dz.U. 2026 poz. 1098 (https://eli.gov.pl/api/acts/DU/2026/1098/text/T/D20261098L.pdf), odczyt 17–18.12.2026"
ZAOKR = ("Ordynacja podatkowa, art. 63 § 1: podstawę i podatek zaokrągla się do pełnych złotych (końcówki < 50 gr "
         "pomija się, ≥ 50 gr podwyższa); reguła ogólna, tekstu nie otwierałem w tym repozytorium")
# Portal kalkulatorów (adres tymczasowy, stan 18.12.2026). Sam adres, bez dopisków, w osobnej linijce: po zakupie
# domeny podmienia go animacje/tools/podmien_domene.py, a link do narzędzia to zawsze f"{PORTAL}/{ścieżka}".
PORTAL = "https://kalkulatory.pages.dev"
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


def _odp(wynik, zrodla, uwagi=None):
    d = {"wynik": wynik, "zrodla": zrodla, "stan_danych": STAN_DANYCH, "klauzula": KLAUZULA,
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
    return _odp(wynik, ["Model kosztów ETF (podatki_i_koszty_etf.py, projekt „Finanse po inżyniersku”, zlecenie 02)",
                        "Belka 19% (ustawa o PIT, art. 30a ust. 1)"], uwagi)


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
}
