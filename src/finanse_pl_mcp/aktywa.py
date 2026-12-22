"""Koszyk podatkowy aktywa na OKI (ustawa z 3.07.2026 o osobistych kontach inwestycyjnych, Dz.U. 2026 poz. 1098).

Koszyki:
- "limit 25 tys. zł"   – art. 26 ust. 1 pkt 1: zwolnienie do 25 000 zł średniej wartości,
- "limit 100 tys. zł"  – art. 26 ust. 1 pkt 2: łącznie z pierwszym koszykiem do 100 000 zł (najpierw liczy się pkt 1),
- "bez zwolnienia"    – aktywo dozwolone na OKI, ale bez zwolnienia (podatek od pierwszej złotówki średniej),
- "niedozwolone" – nie jest aktywem OKI (art. 2 ust. 1 pkt 1), nie kupisz go na OKI.

Źródło klasyfikacji: pełny tekst ustawy (art. 2 ust. 1 pkt 1 i 7, art. 12, art. 14, art. 26 ust. 1 i 4), odczyt
17–18.12.2026, oraz ogłoszenia i statuty AgioFunds TFI (BETA ETF), https://agiofunds.pl/dokumenty/dokumenty-beta-etf/,
odczyt 18.12.2026. Status funduszu zależy od zapisu „co najmniej 70% aktywów stanowią kwalifikowane aktywa”
w statucie (art. 26 ust. 1 pkt 2 lit. b), nie od waluty notowania. Statuty się zmieniają: sprawdzaj ogłoszenia TFI.
"""
from __future__ import annotations

import unicodedata

STAN_NA = "18.12.2026"
ZRODLO_USTAWA = "Dz.U. 2026 poz. 1098 (https://eli.gov.pl/api/acts/DU/2026/1098/text/T/D20261098L.pdf), odczyt 17–18.12.2026"
ZRODLO_AGIO = "AgioFunds TFI, dokumenty BETA ETF (https://agiofunds.pl/dokumenty/dokumenty-beta-etf/), odczyt 18.12.2026"

# Każdy wpis: aliasy (porównywane po normalizacji), koszyk, artykuł, klauzula 70% (None = nie dotyczy), uwaga.
KATALOG = [
    {
        "id": "gotowka_bank_pln", "nazwa": "złotówki na rachunku bankowym OKI (konto oszczędnościowe, lokata)",
        "aliasy": ["gotowka w banku", "konto oszczednosciowe", "lokata", "lokata bankowa", "rachunek bankowy",
                   "gotowka pln w banku", "depozyt"],
        "koszyk": "limit 25 tys. zł", "artykul": "art. 26 ust. 1 pkt 1 lit. a", "klauzula_70": None,
        "uwaga": "Bez lokat strukturyzowanych (te są w koszyku bez zwolnienia).",
    },
    {
        "id": "lokata_strukturyzowana", "nazwa": "lokata strukturyzowana",
        "aliasy": ["lokata strukturyzowana", "produkt strukturyzowany", "strukturyzowane"],
        "koszyk": "bez zwolnienia", "artykul": "art. 26 ust. 1 pkt 1 lit. a (wyłączenie lokaty strukturyzowanej)",
        "klauzula_70": None, "uwaga": "Ustawa wyłącza ją ze zwolnienia dla złotówek w banku.",
    },
    {
        "id": "obligacje_detaliczne", "nazwa": "obligacje skarbowe oszczędnościowe (detaliczne)",
        "aliasy": ["obligacje skarbowe", "obligacje detaliczne", "obligacje oszczednosciowe", "edo", "coi", "tos",
                   "ror", "dor", "ots", "ros", "rod", "obligacje edo", "obligacje coi", "obligacje tos"],
        "koszyk": "limit 25 tys. zł", "artykul": "art. 26 ust. 1 pkt 1 lit. b (aktywo: art. 2 ust. 1 pkt 1 lit. c)",
        "klauzula_70": None,
        "uwaga": "ROS i ROD kupią tylko osoby uprawnione do 800+ (warunek oferty MF, nie ustawy o OKI).",
    },
    {
        "id": "gotowka_rachunek_obligacji", "nazwa": "złotówki na rachunku pieniężnym przy rachunku z obligacjami detalicznymi",
        "aliasy": ["gotowka przy obligacjach", "gotowka na rachunku obligacji", "rachunek pieniezny obligacji"],
        "koszyk": "limit 25 tys. zł", "artykul": "art. 26 ust. 1 pkt 1 lit. e", "klauzula_70": None,
        "uwaga": "W praktyce OKI z obligacjami detalicznymi (PKO BP, Pekao).",
    },
    {
        "id": "bony_skarbowe", "nazwa": "bony skarbowe w PLN", "aliasy": ["bony skarbowe", "bon skarbowy"],
        "koszyk": "limit 25 tys. zł", "artykul": "art. 26 ust. 1 pkt 1", "klauzula_70": None, "uwaga": "",
    },
    {
        "id": "fundusz_priip_1", "nazwa": "fundusz z najniższym wskaźnikiem ryzyka PRIIP (1) i klauzulą 70%",
        "aliasy": ["fundusz pieniezny", "fundusz ryzyka 1", "priip 1", "fundusz rynku pienieznego"],
        "koszyk": "limit 25 tys. zł", "artykul": "art. 26 ust. 1 pkt 1 lit. c", "klauzula_70": "wymagana: sprawdź statut",
        "uwaga": "Bez klauzuli 70% w statucie fundusz nie ma zwolnienia.",
    },
    {
        "id": "gotowka_broker_pln", "nazwa": "złotówki na rachunku pieniężnym OKI maklerskiego (gotówka u brokera)",
        "aliasy": ["gotowka u brokera", "gotowka maklerska", "gotowka na rachunku maklerskim", "rachunek maklerski",
                   "wolne srodki", "gotowka w biurze maklerskim", "pln u brokera"],
        "koszyk": "limit 100 tys. zł", "artykul": "art. 26 ust. 1 pkt 2 lit. h (aktywo: art. 2 ust. 1 pkt 1 lit. b)",
        "klauzula_70": None,
        "uwaga": "Nie zjada limitu 25 tys. (to tylko gotówka przy rachunku z obligacjami detalicznymi, lit. e).",
    },
    {
        "id": "gotowka_waluta", "nazwa": "gotówka w EUR / USD / innej walucie",
        "aliasy": ["gotowka w euro", "gotowka w usd", "euro", "dolary", "eur", "usd", "waluta", "gotowka walutowa"],
        "koszyk": "bez zwolnienia", "artykul": "art. 26 ust. 1 (zwalnia tylko złote); art. 14 (waluty UE/EOG/OECD dozwolone)",
        "klauzula_70": None, "uwaga": "",
    },
    {
        "id": "akcje_pl", "nazwa": "akcje spółek z kapitałem zakładowym w PLN (np. PKN Orlen, PKO BP, CD Projekt)",
        "aliasy": ["akcje polskie", "akcje gpw", "akcje spolek polskich", "polskie akcje", "orlen", "pkn orlen",
                   "pko bp", "cd projekt", "pzu", "kghm", "allegro", "dino", "lpp", "akcje w pln"],
        "koszyk": "limit 100 tys. zł", "artykul": "art. 26 ust. 1 pkt 2 (akcje spółek z kapitałem w PLN)", "klauzula_70": None,
        "uwaga": "Liczy się waluta kapitału zakładowego spółki, nie giełda. Spółka zagraniczna na GPW z kapitałem "
                 "w walucie: bez zwolnienia.",
    },
    {
        "id": "obligacje_rynkowe_pln", "nazwa": "obligacje i listy zastawne w PLN z rynku (np. obligacje korporacyjne na Catalyst)",
        "aliasy": ["obligacje korporacyjne", "catalyst", "listy zastawne", "obligacje rynkowe", "obligacje w pln"],
        "koszyk": "limit 100 tys. zł", "artykul": "art. 26 ust. 1 pkt 2 lit. e", "klauzula_70": None,
        "uwaga": "Bez papierów strukturyzowanych.",
    },
    {
        "id": "beta_pl_70", "nazwa": "BETA ETF na polskie indeksy i obligacje (WIG20TR, mWIG40TR, sWIG80TR, Dywidenda Plus, Obligacji 6M, TBSP)",
        "aliasy": ["beta etf wig20tr", "beta wig20tr", "wig20tr", "beta etf mwig40tr", "mwig40tr", "beta etf swig80tr",
                   "swig80tr", "beta etf dywidenda plus", "dywidenda plus", "beta etf obligacji 6m", "obligacji 6m",
                   "beta etf tbsp", "tbsp", "etf wig20", "etf na wig20"],
        "koszyk": "limit 100 tys. zł", "artykul": "art. 26 ust. 1 pkt 2 lit. b",
        "klauzula_70": "TAK: ogłoszenie o zmianie statutu z 30.09.2026, w życie po 3 miesiącach (ok. 31.12.2026)",
        "uwaga": "",
    },
    {
        "id": "beta_pl_lewar", "nazwa": "BETA ETF lewarowane i krótkie na WIG20 / mWIG40 (WIG20TRlev, mWIG40TRlv, WIG20TRsht, mWIG40TRsh)",
        "aliasy": ["wig20trlev", "wig20 lev", "mwig40trlv", "wig20trsht", "mwig40trsh", "wig20 short",
                   "beta etf wig20trlev", "beta etf mwig40trlv", "beta etf wig20trsht", "beta etf mwig40trsh"],
        "koszyk": "limit 100 tys. zł", "artykul": "art. 26 ust. 1 pkt 2 lit. b",
        "klauzula_70": "TAK: ogłoszenie z 16.11.2026, w życie najpóźniej ok. 16.02.2027",
        "uwaga": "OTWARTE: jak instytucja zaklasyfikuje dni 1.01–ok. 16.02.2027 (przed wejściem klauzuli w życie).",
    },
    {
        "id": "beta_zagr", "nazwa": "BETA ETF na rynki zagraniczne (S&P 500 PLN-Hedged, Nasdaq-100 PLN-Hedged, Nasdaq-100 3x Leveraged, Nasdaq-100 2x Short, Bitcoin)",
        "aliasy": ["beta etf s&p 500", "beta etf sp500", "beta s&p 500", "beta etf s&p 500 pln-hedged",
                   "s&p 500 pln-hedged", "beta etf nasdaq-100", "beta etf nasdaq 100", "nasdaq-100 pln-hedged",
                   "beta etf nasdaq-100 3x", "nasdaq 3x", "beta etf nasdaq-100 2x short", "beta etf bitcoin",
                   "beta bitcoin", "etf bitcoin gpw", "etf s&p 500 z gpw", "etfsp500", "etfbndxpl", "etfbtcpl"],
        "koszyk": "bez zwolnienia", "artykul": "art. 26 ust. 1 pkt 2 lit. b (brak klauzuli 70% w statucie); aktywo: art. 2 ust. 1 pkt 1 lit. g",
        "klauzula_70": "NIE: S&P 500 i Nasdaq-100 PLN-Hedged (statut 26.05.2026, brak), Nasdaq 3x/2x (ogł. 27.11.2026, brak), Bitcoin (ogł. 27.10.2026, brak)",
        "uwaga": "Wolno trzymać na OKI, ale bez zwolnienia. Status zmieni się, jeśli TFI dopisze klauzulę 70%.",
    },
    {
        "id": "etf_zagraniczny", "nazwa": "zagraniczny ETF UCITS (np. VWCE, IWDA, CSPX, EUNL, SXR8)",
        "aliasy": ["vwce", "vwrl", "vwra", "iwda", "eunl", "cspx", "sxr8", "swda", "ssac", "isac", "emim", "eimi",
                   "vusa", "vuaa", "etf zagraniczny", "etf ucits", "msci world", "ftse all-world", "all world",
                   "s&p 500", "sp500", "etf na s&p 500", "etf msci world", "nasdaq", "qqq", "eqqq", "spy", "voo"],
        "koszyk": "bez zwolnienia",
        "artykul": "aktywo: art. 2 ust. 1 pkt 1 lit. i i pkt 7 (tytuły uczestnictwa) albo lit. g; waluta: art. 14; "
                   "zwolnienie tylko przy klauzuli 70% w PLN (art. 26 ust. 1 pkt 2 lit. b), której te fundusze nie mają",
        "klauzula_70": "NIE (fundusz na akcje zagraniczne nie trzyma 70% aktywów kwalifikowanych w PLN)",
        "uwaga": "Czy dany dom maklerski da go kupić na OKI, zależy od jego oferty. ETF-y z USA (SPY, VOO, QQQ) "
                 "zwykle są niedostępne dla klientów detalicznych z UE (brak KID), niezależnie od OKI.",
    },
    {
        "id": "akcje_zagr", "nazwa": "akcje spółek zagranicznych (kapitał w walucie, np. Apple, Nvidia, ASML)",
        "aliasy": ["akcje zagraniczne", "akcje usa", "akcje amerykanskie", "apple", "aapl", "nvidia", "nvda",
                   "microsoft", "msft", "tesla", "tsla", "asml", "amazon"],
        "koszyk": "bez zwolnienia", "artykul": "art. 26 ust. 1 pkt 2 (zwalnia tylko akcje spółek z kapitałem w PLN); art. 14",
        "klauzula_70": None, "uwaga": "",
    },
    {
        "id": "etc_zloto", "nazwa": "ETC na złoto (papier dłużny na rynku regulowanym)",
        "aliasy": ["etc zloto", "zloto etc", "etc na zloto", "sgln", "4gld", "physical gold", "etc", "zloto etf",
                   "etf na zloto"],
        "koszyk": "bez zwolnienia", "artykul": "aktywo: art. 2 ust. 1 pkt 1 lit. g i art. 14; zwolnienia brak (art. 26 ust. 1 pkt 2 lit. e dotyczy tylko obligacji w PLN)",
        "klauzula_70": None, "uwaga": "Dostępność zależy od oferty domu maklerskiego.",
    },
    {
        "id": "zloto_fizyczne", "nazwa": "złoto fizyczne (sztabki, monety)",
        "aliasy": ["zloto fizyczne", "sztabki", "monety", "zloto", "srebro", "metale szlachetne"],
        "koszyk": "niedozwolone", "artykul": "art. 2 ust. 1 pkt 1 (brak w zamkniętym katalogu aktywów OKI)",
        "klauzula_70": None, "uwaga": "Ekspozycję na złoto da ETC (koszyk bez zwolnienia).",
    },
    {
        "id": "krypto", "nazwa": "kryptowaluty bezpośrednio (BTC, ETH)",
        "aliasy": ["kryptowaluty", "krypto", "bitcoin", "btc", "ethereum", "eth"],
        "koszyk": "niedozwolone", "artykul": "art. 2 ust. 1 pkt 1 (brak w katalogu)", "klauzula_70": None,
        "uwaga": "BETA ETF Bitcoin z GPW jest dozwolony, ale bez zwolnienia (zapytaj o „beta etf bitcoin”).",
    },
    {
        "id": "pochodne", "nazwa": "instrumenty pochodne (opcje, kontrakty terminowe, swapy, CFD)",
        "aliasy": ["opcje", "opcja", "kontrakty terminowe", "kontrakty", "futures", "swap", "swapy", "cfd", "forex",
                   "instrumenty pochodne", "pochodne", "warranty"],
        "koszyk": "niedozwolone",
        "artykul": "art. 2 ust. 1 pkt 1 lit. i i pkt 7 (obejmują tylko art. 2 ust. 1 pkt 2 lit. a i b ustawy o obrocie "
                   "instrumentami finansowymi; pochodne są w lit. c i dalszych)",
        "klauzula_70": None, "uwaga": "Pochodne mogą być w portfelu funduszu (np. ETF lewarowany), ale nie na OKI bezpośrednio.",
    },
    {
        "id": "fundusz_tfi", "nazwa": "fundusz inwestycyjny TFI (otwarty)",
        "aliasy": ["fundusz tfi", "fundusz inwestycyjny", "fio", "sfio", "tfi", "fundusz akcji", "fundusz obligacji"],
        "koszyk": "limit 100 tys. zł albo bez zwolnienia", "artykul": "art. 26 ust. 1 pkt 2 lit. b (aktywo: art. 2 ust. 1 pkt 1 lit. e)",
        "klauzula_70": "ZALEŻY od statutu: z klauzulą „co najmniej 70% … kwalifikowane aktywa” = limit 100 tys. zł, bez niej = bez zwolnienia",
        "uwaga": "Sprawdź ogłoszenia o zmianie statutu danego TFI.",
    },
]

ZASADY = [
    "limit 25 tys. zł (art. 26 ust. 1 pkt 1): PLN w banku (bez lokat strukturyzowanych), obligacje skarbowe oszczędnościowe, "
    "bony skarbowe PLN, fundusze PRIIP ryzyka 1 z klauzulą 70%, PLN przy rachunku z obligacjami detalicznymi.",
    "limit 100 tys. zł (art. 26 ust. 1 pkt 2): akcje spółek z kapitałem w PLN, obligacje i listy zastawne w PLN, fundusze "
    "z klauzulą 70% aktywów kwalifikowanych w statucie, PLN na innym rachunku pieniężnym (np. u brokera).",
    "bez zwolnienia: wszystko inne dozwolone na OKI (waluty UE/EOG/OECD, art. 14): ETF-y zagraniczne, akcje zagraniczne, ETC, "
    "gotówka w walutach, fundusze bez klauzuli 70%.",
    "Niedozwolone (art. 2 ust. 1 pkt 1 i 7): instrumenty pochodne, złoto fizyczne, kryptowaluty bezpośrednio.",
]


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower().replace("ł", "l"))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return " ".join(s.replace("_", " ").replace("/", " ").split())


def sprawdz(nazwa: str) -> dict:
    """Najdłuższe dopasowanie aliasu (pełne słowo albo fraza) w nazwie aktywa."""
    q = f" {_norm(nazwa)} "
    najlepszy, dl = None, 0
    for wpis in KATALOG:
        for a in wpis["aliasy"]:
            an = _norm(a)
            if f" {an} " in q or q.strip() == an:
                if len(an) > dl:
                    najlepszy, dl = wpis, len(an)
    if najlepszy is None:
        return {"rozpoznano": False, "zapytanie": nazwa, "koszyk": "nie rozpoznano",
                "jak_ustalic": ZASADY, "stan_na": STAN_NA, "zrodlo": ZRODLO_USTAWA}
    wynik = {k: v for k, v in najlepszy.items() if k != "aliasy"}
    wynik.update({"rozpoznano": True, "zapytanie": nazwa, "stan_na": STAN_NA,
                  "zrodlo": ZRODLO_USTAWA + ("; " + ZRODLO_AGIO if najlepszy["id"].startswith("beta") else "")})
    return wynik
