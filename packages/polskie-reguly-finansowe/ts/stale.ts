// Plik zbudowany przez scripts/zbuduj_stale.py. Nie edytuj ręcznie.
export interface Stala { modul: string; nazwa: string; wartosc: unknown; podstawa_prawna: string; data_obowiazywania: string; zrodlo_url: string }
export interface RokStalych { rok: string; opis: string; stan_prawny: string; stale: readonly Stala[] }
export const STALE: Record<string, RokStalych> = {
 "2020": {
  "rok": "2020",
  "opis": "Zasady obowiązujące w 2020 roku.",
  "stan_prawny": "2026-12-24",
  "stale": [
   {
    "modul": "pit",
    "nazwa": "stawka_1_proc",
    "wartosc": 17,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "stawka_2_proc",
    "wartosc": 32,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "prog",
    "wartosc": 85528.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "kwota_zmniejszajaca",
    "wartosc": 525.12,
    "podstawa_prawna": "art. 27 ust. 1a ustawy o PIT",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "koszty_etat",
    "wartosc": 3000.0,
    "podstawa_prawna": "art. 22 ust. 2 pkt 1 ustawy o PIT",
    "data_obowiazywania": "2019-10-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "liniowy_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30c ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "limit_zdrowotnej_liniowy",
    "wartosc": 0.0,
    "podstawa_prawna": "art. 30c ust. 2 pkt 2 ustawy o PIT",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot",
    "wartosc": 85528.0,
    "podstawa_prawna": "art. 21 ust. 1 pkt 148 ustawy o PIT",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot_lat",
    "wartosc": 4,
    "podstawa_prawna": "art. 21 ust. 1 pkt 152 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_okres",
    "wartosc": "miesiąc",
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2018-04-30",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/162/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_proc_minimalnej",
    "wartosc": 50,
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2018-04-30",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/162/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "placa_minimalna",
    "wartosc": [
     [
      1,
      2600.0
     ]
    ],
    "podstawa_prawna": "art. 2 ustawy o minimalnym wynagrodzeniu za pracę",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2019/1778/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "kwota_zmniejszajaca_progi",
    "wartosc": [
     [
      8000.0,
      1360.0,
      1360.0
     ],
     [
      13000.0,
      1360.0,
      525.12
     ],
     [
      85528.0,
      525.12,
      525.12
     ],
     [
      127000.0,
      525.12,
      0.0
     ]
    ],
    "podstawa_prawna": "art. 27 ust. 1a ustawy o PIT",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "zdrowotna_od_podatku_proc",
    "wartosc": 7.75,
    "podstawa_prawna": "art. 27b ust. 2 ustawy o PIT",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ryczalt_polowa_zdrowotnej",
    "wartosc": false,
    "podstawa_prawna": "art. 11 ust. 1a ustawy o ryczałcie, dodany od 1.07.2022 za cały 2022 r.",
    "data_obowiazywania": "2022-07-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulgi_pit0",
    "wartosc": [
     "mlodzi"
    ],
    "podstawa_prawna": "art. 21 ust. 1 pkt 148 ustawy o PIT",
    "data_obowiazywania": "2019-08-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_proc",
    "wartosc": 19.52,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_proc",
    "wartosc": 8.0,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "chorobowa_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "wypadkowa_proc",
    "wartosc": 1.67,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2018-04-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fundusz_pracy_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "ustawa budżetowa i art. 257 ustawy o rynku pracy (Fundusz Pracy i Fundusz Solidarnościowy)",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fgsp_proc",
    "wartosc": 0.1,
    "podstawa_prawna": "art. 29 ustawy o ochronie roszczeń pracowniczych",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_pracownik_proc",
    "wartosc": 9.76,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_pracownik_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "limit_30",
    "wartosc": 156810.0,
    "podstawa_prawna": "art. 19 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2019/1147/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_duzy",
    "wartosc": 3136.2,
    "podstawa_prawna": "art. 18 ust. 8 ustawy o systemie ubezpieczeń społecznych (60% prognozowanego przeciętnego wynagrodzenia)",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2019/1147/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_preferencyjna",
    "wartosc": [
     [
      1,
      780.0
     ]
    ],
    "podstawa_prawna": "art. 18a ust. 1 ustawy o systemie ubezpieczeń społecznych (30% płacy minimalnej)",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2019/1778/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_proc",
    "wartosc": 9.0,
    "podstawa_prawna": "art. 79 ust. 1 ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1398/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_stala",
    "wartosc": 362.34,
    "podstawa_prawna": "art. 81 ust. 2 ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2020/97/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_stala_od_podatku",
    "wartosc": 312.02,
    "podstawa_prawna": "art. 81 ust. 2 ustawy o świadczeniach opieki zdrowotnej i art. 27b ust. 2 ustawy o PIT",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2020/97/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ike",
    "wartosc": 15681.0,
    "podstawa_prawna": "art. 13 ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2019/1055/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze",
    "wartosc": 6272.4,
    "podstawa_prawna": "art. 13a ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2019/1050/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze_firma",
    "wartosc": 6272.4,
    "podstawa_prawna": "art. 13a ust. 1 (wyższy limit dla firm jest od 2021 r.) ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2019/1050/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "wyplata_ikze_proc",
    "wartosc": 10.0,
    "podstawa_prawna": "art. 30 ust. 1 pkt 14 ustawy o PIT",
    "data_obowiazywania": "2012-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_pracownik_proc",
    "wartosc": 2.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_firma_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 26 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_powitalna",
    "wartosc": 250.0,
    "podstawa_prawna": "art. 31 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_doplata_roczna",
    "wartosc": 240.0,
    "podstawa_prawna": "art. 32 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_do_zus_proc",
    "wartosc": 30.0,
    "podstawa_prawna": "art. 105 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "belka_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30a ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "ceny",
    "nazwa": "indeks",
    "wartosc": 100.0,
    "podstawa_prawna": "roczne wskaźniki cen GUS",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://stat.gov.pl/download/gfx/portalinformacyjny/pl/defaultstronaopisowa/5239/1/1/rocznewskaznikicentowarowiuslugkonsumpcyjnychod1950roku_2.csv"
   }
  ]
 },
 "2021": {
  "rok": "2021",
  "opis": "Zasady obowiązujące w 2021 roku.",
  "stan_prawny": "2026-12-24",
  "stale": [
   {
    "modul": "pit",
    "nazwa": "stawka_1_proc",
    "wartosc": 17,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "stawka_2_proc",
    "wartosc": 32,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "prog",
    "wartosc": 85528.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "kwota_zmniejszajaca",
    "wartosc": 525.12,
    "podstawa_prawna": "art. 27 ust. 1a ustawy o PIT",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "koszty_etat",
    "wartosc": 3000.0,
    "podstawa_prawna": "art. 22 ust. 2 pkt 1 ustawy o PIT",
    "data_obowiazywania": "2019-10-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "liniowy_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30c ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "limit_zdrowotnej_liniowy",
    "wartosc": 0.0,
    "podstawa_prawna": "art. 30c ust. 2 pkt 2 ustawy o PIT",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot",
    "wartosc": 85528.0,
    "podstawa_prawna": "art. 21 ust. 1 pkt 148 ustawy o PIT",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot_lat",
    "wartosc": 4,
    "podstawa_prawna": "art. 21 ust. 1 pkt 152 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_okres",
    "wartosc": "miesiąc",
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2018-04-30",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/162/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_proc_minimalnej",
    "wartosc": 50,
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2018-04-30",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/162/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "placa_minimalna",
    "wartosc": [
     [
      1,
      2800.0
     ]
    ],
    "podstawa_prawna": "art. 2 ustawy o minimalnym wynagrodzeniu za pracę",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1596/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "kwota_zmniejszajaca_progi",
    "wartosc": [
     [
      8000.0,
      1360.0,
      1360.0
     ],
     [
      13000.0,
      1360.0,
      525.12
     ],
     [
      85528.0,
      525.12,
      525.12
     ],
     [
      127000.0,
      525.12,
      0.0
     ]
    ],
    "podstawa_prawna": "art. 27 ust. 1a ustawy o PIT",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "zdrowotna_od_podatku_proc",
    "wartosc": 7.75,
    "podstawa_prawna": "art. 27b ust. 2 ustawy o PIT",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ryczalt_polowa_zdrowotnej",
    "wartosc": false,
    "podstawa_prawna": "art. 11 ust. 1a ustawy o ryczałcie, dodany od 1.07.2022 za cały 2022 r.",
    "data_obowiazywania": "2022-07-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulgi_pit0",
    "wartosc": [
     "mlodzi"
    ],
    "podstawa_prawna": "art. 21 ust. 1 pkt 148 ustawy o PIT",
    "data_obowiazywania": "2019-08-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1426/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_proc",
    "wartosc": 19.52,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_proc",
    "wartosc": 8.0,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "chorobowa_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "wypadkowa_proc",
    "wartosc": 1.67,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2018-04-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fundusz_pracy_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "ustawa budżetowa i art. 257 ustawy o rynku pracy (Fundusz Pracy i Fundusz Solidarnościowy)",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fgsp_proc",
    "wartosc": 0.1,
    "podstawa_prawna": "art. 29 ustawy o ochronie roszczeń pracowniczych",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_pracownik_proc",
    "wartosc": 9.76,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_pracownik_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "limit_30",
    "wartosc": 157770.0,
    "podstawa_prawna": "art. 19 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2020/1061/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_duzy",
    "wartosc": 3155.4,
    "podstawa_prawna": "art. 18 ust. 8 ustawy o systemie ubezpieczeń społecznych (60% prognozowanego przeciętnego wynagrodzenia)",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2020/1061/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_preferencyjna",
    "wartosc": [
     [
      1,
      840.0
     ]
    ],
    "podstawa_prawna": "art. 18a ust. 1 ustawy o systemie ubezpieczeń społecznych (30% płacy minimalnej)",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1596/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_proc",
    "wartosc": 9.0,
    "podstawa_prawna": "art. 79 ust. 1 ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2020/1398/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_stala",
    "wartosc": 381.81,
    "podstawa_prawna": "art. 81 ust. 2 ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2021/103/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_stala_od_podatku",
    "wartosc": 328.78,
    "podstawa_prawna": "art. 81 ust. 2 ustawy o świadczeniach opieki zdrowotnej i art. 27b ust. 2 ustawy o PIT",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2021/103/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ike",
    "wartosc": 15777.0,
    "podstawa_prawna": "art. 13 ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2020/1057/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze",
    "wartosc": 6310.8,
    "podstawa_prawna": "art. 13a ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2020/1059/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze_firma",
    "wartosc": 9466.2,
    "podstawa_prawna": "art. 13a ust. 1a ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2020/1059/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "wyplata_ikze_proc",
    "wartosc": 10.0,
    "podstawa_prawna": "art. 30 ust. 1 pkt 14 ustawy o PIT",
    "data_obowiazywania": "2012-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_pracownik_proc",
    "wartosc": 2.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_firma_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 26 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_powitalna",
    "wartosc": 250.0,
    "podstawa_prawna": "art. 31 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_doplata_roczna",
    "wartosc": 240.0,
    "podstawa_prawna": "art. 32 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_do_zus_proc",
    "wartosc": 30.0,
    "podstawa_prawna": "art. 105 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "belka_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30a ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "ceny",
    "nazwa": "indeks",
    "wartosc": 105.1,
    "podstawa_prawna": "roczne wskaźniki cen GUS",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://stat.gov.pl/download/gfx/portalinformacyjny/pl/defaultstronaopisowa/5239/1/1/rocznewskaznikicentowarowiuslugkonsumpcyjnychod1950roku_2.csv"
   }
  ]
 },
 "2022_H1": {
  "rok": "2022_H1",
  "opis": "Polski Ład w wersji ze stycznia 2022 r. (17% i ulga dla klasy średniej). Od 1 lipca zastąpiony, ale w rozliczeniu rocznym urząd sprawdza, czy nie był korzystniejszy.",
  "stan_prawny": "2026-12-24",
  "stale": [
   {
    "modul": "pit",
    "nazwa": "stawka_1_proc",
    "wartosc": 17,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/2105/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "stawka_2_proc",
    "wartosc": 32,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/2105/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "prog",
    "wartosc": 120000.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/2105/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "kwota_zmniejszajaca",
    "wartosc": 5100.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/2105/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "koszty_etat",
    "wartosc": 3000.0,
    "podstawa_prawna": "art. 22 ust. 2 pkt 1 ustawy o PIT",
    "data_obowiazywania": "2019-10-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/2105/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "liniowy_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30c ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/2105/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "limit_zdrowotnej_liniowy",
    "wartosc": 0.0,
    "podstawa_prawna": "art. 30c ust. 2 pkt 2 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/2105/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot",
    "wartosc": 85528.0,
    "podstawa_prawna": "art. 21 ust. 1 pkt 148 i 152–154 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/2105/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot_lat",
    "wartosc": 4,
    "podstawa_prawna": "art. 21 ust. 1 pkt 152 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/2105/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_okres",
    "wartosc": "miesiąc",
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2018-04-30",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/162/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_proc_minimalnej",
    "wartosc": 50,
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2018-04-30",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/162/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "placa_minimalna",
    "wartosc": [
     [
      1,
      3010.0
     ]
    ],
    "podstawa_prawna": "art. 2 ustawy o minimalnym wynagrodzeniu za pracę",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/1690/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ryczalt_polowa_zdrowotnej",
    "wartosc": false,
    "podstawa_prawna": "art. 11 ust. 1a ustawy o ryczałcie, dodany od 1.07.2022 za cały 2022 r.",
    "data_obowiazywania": "2022-07-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_klasy_sredniej",
    "wartosc": {
     "od": 68412.0,
     "srodek": 102588.0,
     "do": 133692.0,
     "w_gore": [
      6.68,
      -4566.0
     ],
     "w_dol": [
      -7.35,
      9829.0
     ],
     "dzielnik": 0.17
    },
    "podstawa_prawna": "art. 26 ust. 4a ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/2105/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_proc",
    "wartosc": 19.52,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_proc",
    "wartosc": 8.0,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "chorobowa_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "wypadkowa_proc",
    "wartosc": 1.67,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2018-04-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fundusz_pracy_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "ustawa budżetowa i art. 257 ustawy o rynku pracy (Fundusz Pracy i Fundusz Solidarnościowy)",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fgsp_proc",
    "wartosc": 0.1,
    "podstawa_prawna": "art. 29 ustawy o ochronie roszczeń pracowniczych",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_pracownik_proc",
    "wartosc": 9.76,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_pracownik_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "limit_30",
    "wartosc": 177660.0,
    "podstawa_prawna": "art. 19 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2021/1056/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_duzy",
    "wartosc": 3553.2,
    "podstawa_prawna": "art. 18 ust. 8 ustawy o systemie ubezpieczeń społecznych (60% prognozowanego przeciętnego wynagrodzenia)",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2021/1056/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_preferencyjna",
    "wartosc": [
     [
      1,
      903.0
     ]
    ],
    "podstawa_prawna": "art. 18a ust. 1 ustawy o systemie ubezpieczeń społecznych (30% płacy minimalnej)",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/1690/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_proc",
    "wartosc": 9.0,
    "podstawa_prawna": "art. 79 ust. 1 ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/2105/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_liniowy_proc",
    "wartosc": 4.9,
    "podstawa_prawna": "art. 79a ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/2105/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_rok_podstawa",
    "wartosc": 3010.0,
    "podstawa_prawna": "art. 81 ust. 2b ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/2105/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_wspolpracujaca_proc",
    "wartosc": 75.0,
    "podstawa_prawna": "art. 81 ust. 2ya ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/2105/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_min",
    "wartosc": [
     419.92,
     270.9
    ],
    "podstawa_prawna": "art. 81 ust. 2b ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/2105/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "srednia_iv_kw",
    "wartosc": 6221.04,
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej, obwieszczenie Prezesa GUS",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2022/82/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "srednia_iv_kw_status",
    "wartosc": "ogłoszona",
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej, obwieszczenie Prezesa GUS",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2022/82/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "ryczalt_progi",
    "wartosc": [
     [
      60000.0,
      60.0
     ],
     [
      300000.0,
      100.0
     ],
     [
      null,
      180.0
     ]
    ],
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/2105/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ike",
    "wartosc": 17766.0,
    "podstawa_prawna": "art. 13 ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2021/1062/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze",
    "wartosc": 7106.4,
    "podstawa_prawna": "art. 13a ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2021/1055/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze_firma",
    "wartosc": 10659.6,
    "podstawa_prawna": "art. 13a ust. 1a ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2021/1055/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "wyplata_ikze_proc",
    "wartosc": 10.0,
    "podstawa_prawna": "art. 30 ust. 1 pkt 14 ustawy o PIT",
    "data_obowiazywania": "2012-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_pracownik_proc",
    "wartosc": 2.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_firma_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 26 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_powitalna",
    "wartosc": 250.0,
    "podstawa_prawna": "art. 31 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_doplata_roczna",
    "wartosc": 240.0,
    "podstawa_prawna": "art. 32 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_do_zus_proc",
    "wartosc": 30.0,
    "podstawa_prawna": "art. 105 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "belka_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30a ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "ceny",
    "nazwa": "indeks",
    "wartosc": 120.2344,
    "podstawa_prawna": "roczne wskaźniki cen GUS",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://stat.gov.pl/download/gfx/portalinformacyjny/pl/defaultstronaopisowa/5239/1/1/rocznewskaznikicentowarowiuslugkonsumpcyjnychod1950roku_2.csv"
   }
  ]
 },
 "2022": {
  "rok": "2022",
  "opis": "Zasady, według których rozliczono cały 2022 rok (12%, bez ulgi dla klasy średniej).",
  "stan_prawny": "2026-12-24",
  "stale": [
   {
    "modul": "pit",
    "nazwa": "stawka_1_proc",
    "wartosc": 12,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "stawka_2_proc",
    "wartosc": 32,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "prog",
    "wartosc": 120000.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "kwota_zmniejszajaca",
    "wartosc": 3600.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "koszty_etat",
    "wartosc": 3000.0,
    "podstawa_prawna": "art. 22 ust. 2 pkt 1 ustawy o PIT",
    "data_obowiazywania": "2019-10-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "liniowy_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30c ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "limit_zdrowotnej_liniowy",
    "wartosc": 8700.0,
    "podstawa_prawna": "art. 30c ust. 2 pkt 2 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot",
    "wartosc": 85528.0,
    "podstawa_prawna": "art. 21 ust. 1 pkt 148 i 152–154 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot_lat",
    "wartosc": 4,
    "podstawa_prawna": "art. 21 ust. 1 pkt 152 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_okres",
    "wartosc": "miesiąc",
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2018-04-30",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/162/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_proc_minimalnej",
    "wartosc": 50,
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2018-04-30",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/162/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "placa_minimalna",
    "wartosc": [
     [
      1,
      3010.0
     ]
    ],
    "podstawa_prawna": "art. 2 ustawy o minimalnym wynagrodzeniu za pracę",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/1690/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "podatek_hipotetyczny",
    "wartosc": "2022_H1",
    "podstawa_prawna": "art. 26 ustawy z 9 czerwca 2022 r. o zmianie ustawy o PIT",
    "data_obowiazywania": "2022-07-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "danina_proc",
    "wartosc": 4.0,
    "podstawa_prawna": "art. 30h ust. 1 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "danina_ponad",
    "wartosc": 1000000.0,
    "podstawa_prawna": "art. 30h ust. 2 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "dzieci_mies",
    "wartosc": [
     92.67,
     92.67,
     166.67,
     225.0
    ],
    "podstawa_prawna": "art. 27f ust. 2 ustawy o PIT",
    "data_obowiazywania": "2014-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "dzieci_limit_dochodu",
    "wartosc": [
     112000.0,
     56000.0
    ],
    "podstawa_prawna": "art. 27f ust. 2 pkt 1 ustawy o PIT",
    "data_obowiazywania": "2013-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "termo_limit",
    "wartosc": 53000.0,
    "podstawa_prawna": "art. 26h ust. 2 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "termo_lat",
    "wartosc": 6,
    "podstawa_prawna": "art. 26h ust. 7 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "rzeczy_miesiecy",
    "wartosc": 6,
    "podstawa_prawna": "art. 10 ust. 1 pkt 8 lit. d ustawy o PIT",
    "data_obowiazywania": "1992-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30e ust. 1 ustawy o PIT",
    "data_obowiazywania": "2009-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_lat",
    "wartosc": 5,
    "podstawa_prawna": "art. 10 ust. 1 pkt 8 ustawy o PIT",
    "data_obowiazywania": "2009-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_cele_lat",
    "wartosc": 3,
    "podstawa_prawna": "art. 21 ust. 1 pkt 131 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_ceny_proc",
    "wartosc": [
     1.7,
     2.1,
     3.6,
     4.2
    ],
    "podstawa_prawna": "art. 22 ust. 6f ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1265/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_proc",
    "wartosc": [
     8.5,
     12.5
    ],
    "podstawa_prawna": "art. 12 ust. 1 pkt 4 ustawy o ryczałcie",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_prog",
    "wartosc": 100000.0,
    "podstawa_prawna": "art. 12 ust. 1 pkt 4 ustawy o ryczałcie",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_prog_malzonkow",
    "wartosc": 100000.0,
    "podstawa_prawna": "art. 12 ust. 13 ustawy o ryczałcie",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_proc",
    "wartosc": 19.52,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_proc",
    "wartosc": 8.0,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "chorobowa_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "wypadkowa_proc",
    "wartosc": 1.67,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2018-04-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fundusz_pracy_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "ustawa budżetowa i art. 257 ustawy o rynku pracy (Fundusz Pracy i Fundusz Solidarnościowy)",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fgsp_proc",
    "wartosc": 0.1,
    "podstawa_prawna": "art. 29 ustawy o ochronie roszczeń pracowniczych",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_pracownik_proc",
    "wartosc": 9.76,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_pracownik_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "limit_30",
    "wartosc": 177660.0,
    "podstawa_prawna": "art. 19 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2021/1056/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_duzy",
    "wartosc": 3553.2,
    "podstawa_prawna": "art. 18 ust. 8 ustawy o systemie ubezpieczeń społecznych (60% prognozowanego przeciętnego wynagrodzenia)",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2021/1056/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_preferencyjna",
    "wartosc": [
     [
      1,
      903.0
     ]
    ],
    "podstawa_prawna": "art. 18a ust. 1 ustawy o systemie ubezpieczeń społecznych (30% płacy minimalnej)",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2021/1690/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_proc",
    "wartosc": 9.0,
    "podstawa_prawna": "art. 79 ust. 1 ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_liniowy_proc",
    "wartosc": 4.9,
    "podstawa_prawna": "art. 79a ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_rok_podstawa",
    "wartosc": 3010.0,
    "podstawa_prawna": "art. 81 ust. 2b ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_wspolpracujaca_proc",
    "wartosc": 75.0,
    "podstawa_prawna": "art. 81 ust. 2ya ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_min",
    "wartosc": [
     419.92,
     270.9
    ],
    "podstawa_prawna": "art. 81 ust. 2b ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "srednia_iv_kw",
    "wartosc": 6221.04,
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej, obwieszczenie Prezesa GUS",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2022/82/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "srednia_iv_kw_status",
    "wartosc": "ogłoszona",
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej, obwieszczenie Prezesa GUS",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2022/82/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "ryczalt_progi",
    "wartosc": [
     [
      60000.0,
      60.0
     ],
     [
      300000.0,
      100.0
     ],
     [
      null,
      180.0
     ]
    ],
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ike",
    "wartosc": 17766.0,
    "podstawa_prawna": "art. 13 ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2021/1062/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze",
    "wartosc": 7106.4,
    "podstawa_prawna": "art. 13a ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2021/1055/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze_firma",
    "wartosc": 10659.6,
    "podstawa_prawna": "art. 13a ust. 1a ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2021/1055/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "wyplata_ikze_proc",
    "wartosc": 10.0,
    "podstawa_prawna": "art. 30 ust. 1 pkt 14 ustawy o PIT",
    "data_obowiazywania": "2012-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_pracownik_proc",
    "wartosc": 2.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_firma_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 26 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_powitalna",
    "wartosc": 250.0,
    "podstawa_prawna": "art. 31 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_doplata_roczna",
    "wartosc": 240.0,
    "podstawa_prawna": "art. 32 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_do_zus_proc",
    "wartosc": 30.0,
    "podstawa_prawna": "art. 105 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "belka_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30a ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "ceny",
    "nazwa": "indeks",
    "wartosc": 120.2344,
    "podstawa_prawna": "roczne wskaźniki cen GUS",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://stat.gov.pl/download/gfx/portalinformacyjny/pl/defaultstronaopisowa/5239/1/1/rocznewskaznikicentowarowiuslugkonsumpcyjnychod1950roku_2.csv"
   }
  ]
 },
 "2023": {
  "rok": "2023",
  "opis": "Zasady obowiązujące w 2023 roku.",
  "stan_prawny": "2026-12-24",
  "stale": [
   {
    "modul": "pit",
    "nazwa": "stawka_1_proc",
    "wartosc": 12,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "stawka_2_proc",
    "wartosc": 32,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "prog",
    "wartosc": 120000.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "kwota_zmniejszajaca",
    "wartosc": 3600.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "koszty_etat",
    "wartosc": 3000.0,
    "podstawa_prawna": "art. 22 ust. 2 pkt 1 ustawy o PIT",
    "data_obowiazywania": "2019-10-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "liniowy_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30c ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "limit_zdrowotnej_liniowy",
    "wartosc": 10200.0,
    "podstawa_prawna": "art. 30c ust. 2 pkt 2 ustawy o PIT",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot",
    "wartosc": 85528.0,
    "podstawa_prawna": "art. 21 ust. 1 pkt 148 i 152–154 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot_lat",
    "wartosc": 4,
    "podstawa_prawna": "art. 21 ust. 1 pkt 152 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_okres",
    "wartosc": "miesiąc",
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2018-04-30",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2023/803/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_proc_minimalnej",
    "wartosc": 50,
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2018-04-30",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2023/803/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "placa_minimalna",
    "wartosc": [
     [
      1,
      3490.0
     ],
     [
      7,
      3600.0
     ]
    ],
    "podstawa_prawna": "art. 2 ustawy o minimalnym wynagrodzeniu za pracę",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1952/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "danina_proc",
    "wartosc": 4.0,
    "podstawa_prawna": "art. 30h ust. 1 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "danina_ponad",
    "wartosc": 1000000.0,
    "podstawa_prawna": "art. 30h ust. 2 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "dzieci_mies",
    "wartosc": [
     92.67,
     92.67,
     166.67,
     225.0
    ],
    "podstawa_prawna": "art. 27f ust. 2 ustawy o PIT",
    "data_obowiazywania": "2014-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "dzieci_limit_dochodu",
    "wartosc": [
     112000.0,
     56000.0
    ],
    "podstawa_prawna": "art. 27f ust. 2 pkt 1 ustawy o PIT",
    "data_obowiazywania": "2013-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "termo_limit",
    "wartosc": 53000.0,
    "podstawa_prawna": "art. 26h ust. 2 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "termo_lat",
    "wartosc": 6,
    "podstawa_prawna": "art. 26h ust. 7 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "rzeczy_miesiecy",
    "wartosc": 6,
    "podstawa_prawna": "art. 10 ust. 1 pkt 8 lit. d ustawy o PIT",
    "data_obowiazywania": "1992-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30e ust. 1 ustawy o PIT",
    "data_obowiazywania": "2009-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_lat",
    "wartosc": 5,
    "podstawa_prawna": "art. 10 ust. 1 pkt 8 ustawy o PIT",
    "data_obowiazywania": "2009-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_cele_lat",
    "wartosc": 3,
    "podstawa_prawna": "art. 21 ust. 1 pkt 131 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_ceny_proc",
    "wartosc": [
     2.1,
     3.6,
     4.2,
     13.3
    ],
    "podstawa_prawna": "art. 22 ust. 6f ustawy o PIT",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_proc",
    "wartosc": [
     8.5,
     12.5
    ],
    "podstawa_prawna": "art. 12 ust. 1 pkt 4 ustawy o ryczałcie",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_prog",
    "wartosc": 100000.0,
    "podstawa_prawna": "art. 12 ust. 1 pkt 4 ustawy o ryczałcie",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_prog_malzonkow",
    "wartosc": 200000.0,
    "podstawa_prawna": "art. 12 ust. 13 ustawy o ryczałcie",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_proc_od_miesiaca",
    "wartosc": [
     [
      1,
      50
     ],
     [
      7,
      75
     ]
    ],
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2018-04-30",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2023/803/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_proc",
    "wartosc": 19.52,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_proc",
    "wartosc": 8.0,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "chorobowa_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "wypadkowa_proc",
    "wartosc": 1.67,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2018-04-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fundusz_pracy_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "ustawa budżetowa i art. 257 ustawy o rynku pracy (Fundusz Pracy i Fundusz Solidarnościowy)",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fgsp_proc",
    "wartosc": 0.1,
    "podstawa_prawna": "art. 29 ustawy o ochronie roszczeń pracowniczych",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_pracownik_proc",
    "wartosc": 9.76,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_pracownik_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "limit_30",
    "wartosc": 208050.0,
    "podstawa_prawna": "art. 19 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2022/1014/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_duzy",
    "wartosc": 4161.0,
    "podstawa_prawna": "art. 18 ust. 8 ustawy o systemie ubezpieczeń społecznych (60% prognozowanego przeciętnego wynagrodzenia)",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2022/1014/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_preferencyjna",
    "wartosc": [
     [
      1,
      1047.0
     ],
     [
      7,
      1080.0
     ]
    ],
    "podstawa_prawna": "art. 18a ust. 1 ustawy o systemie ubezpieczeń społecznych (30% płacy minimalnej)",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2022/1952/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_proc",
    "wartosc": 9.0,
    "podstawa_prawna": "art. 79 ust. 1 ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_liniowy_proc",
    "wartosc": 4.9,
    "podstawa_prawna": "art. 79a ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_rok_podstawa",
    "wartosc": 3490.0,
    "podstawa_prawna": "art. 81 ust. 2b ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_wspolpracujaca_proc",
    "wartosc": 75.0,
    "podstawa_prawna": "art. 81 ust. 2ya ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_min",
    "wartosc": [
     270.9,
     314.1
    ],
    "podstawa_prawna": "art. 81 ust. 2b ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "srednia_iv_kw",
    "wartosc": 6965.94,
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej, obwieszczenie Prezesa GUS",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2023/130/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "srednia_iv_kw_status",
    "wartosc": "ogłoszona",
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej, obwieszczenie Prezesa GUS",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2023/130/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "ryczalt_progi",
    "wartosc": [
     [
      60000.0,
      60.0
     ],
     [
      300000.0,
      100.0
     ],
     [
      null,
      180.0
     ]
    ],
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ike",
    "wartosc": 20805.0,
    "podstawa_prawna": "art. 13 ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2022/1008/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze",
    "wartosc": 8322.0,
    "podstawa_prawna": "art. 13a ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2022/1006/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze_firma",
    "wartosc": 12483.0,
    "podstawa_prawna": "art. 13a ust. 1a ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2022/1006/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "wyplata_ikze_proc",
    "wartosc": 10.0,
    "podstawa_prawna": "art. 30 ust. 1 pkt 14 ustawy o PIT",
    "data_obowiazywania": "2012-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_pracownik_proc",
    "wartosc": 2.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_firma_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 26 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_powitalna",
    "wartosc": 250.0,
    "podstawa_prawna": "art. 31 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_doplata_roczna",
    "wartosc": 240.0,
    "podstawa_prawna": "art. 32 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_do_zus_proc",
    "wartosc": 30.0,
    "podstawa_prawna": "art. 105 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "belka_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30a ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "ceny",
    "nazwa": "indeks",
    "wartosc": 133.9411,
    "podstawa_prawna": "roczne wskaźniki cen GUS",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://stat.gov.pl/download/gfx/portalinformacyjny/pl/defaultstronaopisowa/5239/1/1/rocznewskaznikicentowarowiuslugkonsumpcyjnychod1950roku_2.csv"
   }
  ]
 },
 "2024": {
  "rok": "2024",
  "opis": "Zasady obowiązujące w 2024 roku.",
  "stan_prawny": "2026-12-24",
  "stale": [
   {
    "modul": "pit",
    "nazwa": "stawka_1_proc",
    "wartosc": 12,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "stawka_2_proc",
    "wartosc": 32,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "prog",
    "wartosc": 120000.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "kwota_zmniejszajaca",
    "wartosc": 3600.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "koszty_etat",
    "wartosc": 3000.0,
    "podstawa_prawna": "art. 22 ust. 2 pkt 1 ustawy o PIT",
    "data_obowiazywania": "2019-10-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "liniowy_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30c ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "limit_zdrowotnej_liniowy",
    "wartosc": 11600.0,
    "podstawa_prawna": "art. 30c ust. 2 pkt 2 ustawy o PIT",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot",
    "wartosc": 85528.0,
    "podstawa_prawna": "art. 21 ust. 1 pkt 148 i 152–154 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot_lat",
    "wartosc": 4,
    "podstawa_prawna": "art. 21 ust. 1 pkt 152 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_okres",
    "wartosc": "miesiąc",
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2023-07-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2023/803/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_proc_minimalnej",
    "wartosc": 75,
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2023-07-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2023/803/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "placa_minimalna",
    "wartosc": [
     [
      1,
      4242.0
     ],
     [
      7,
      4300.0
     ]
    ],
    "podstawa_prawna": "art. 2 ustawy o minimalnym wynagrodzeniu za pracę",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2023/1893/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "danina_proc",
    "wartosc": 4.0,
    "podstawa_prawna": "art. 30h ust. 1 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "danina_ponad",
    "wartosc": 1000000.0,
    "podstawa_prawna": "art. 30h ust. 2 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "dzieci_mies",
    "wartosc": [
     92.67,
     92.67,
     166.67,
     225.0
    ],
    "podstawa_prawna": "art. 27f ust. 2 ustawy o PIT",
    "data_obowiazywania": "2014-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "dzieci_limit_dochodu",
    "wartosc": [
     112000.0,
     56000.0
    ],
    "podstawa_prawna": "art. 27f ust. 2 pkt 1 ustawy o PIT",
    "data_obowiazywania": "2013-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "termo_limit",
    "wartosc": 53000.0,
    "podstawa_prawna": "art. 26h ust. 2 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "termo_lat",
    "wartosc": 6,
    "podstawa_prawna": "art. 26h ust. 7 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "rzeczy_miesiecy",
    "wartosc": 6,
    "podstawa_prawna": "art. 10 ust. 1 pkt 8 lit. d ustawy o PIT",
    "data_obowiazywania": "1992-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30e ust. 1 ustawy o PIT",
    "data_obowiazywania": "2009-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_lat",
    "wartosc": 5,
    "podstawa_prawna": "art. 10 ust. 1 pkt 8 ustawy o PIT",
    "data_obowiazywania": "2009-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_cele_lat",
    "wartosc": 3,
    "podstawa_prawna": "art. 21 ust. 1 pkt 131 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_ceny_proc",
    "wartosc": [
     3.6,
     4.2,
     13.3,
     13.2
    ],
    "podstawa_prawna": "art. 22 ust. 6f ustawy o PIT",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_proc",
    "wartosc": [
     8.5,
     12.5
    ],
    "podstawa_prawna": "art. 12 ust. 1 pkt 4 ustawy o ryczałcie",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_prog",
    "wartosc": 100000.0,
    "podstawa_prawna": "art. 12 ust. 1 pkt 4 ustawy o ryczałcie",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_prog_malzonkow",
    "wartosc": 200000.0,
    "podstawa_prawna": "art. 12 ust. 13 ustawy o ryczałcie",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_proc",
    "wartosc": 19.52,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_proc",
    "wartosc": 8.0,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "chorobowa_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "wypadkowa_proc",
    "wartosc": 1.67,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2018-04-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fundusz_pracy_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "ustawa budżetowa i art. 257 ustawy o rynku pracy (Fundusz Pracy i Fundusz Solidarnościowy)",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fgsp_proc",
    "wartosc": 0.1,
    "podstawa_prawna": "art. 29 ustawy o ochronie roszczeń pracowniczych",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_pracownik_proc",
    "wartosc": 9.76,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_pracownik_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "limit_30",
    "wartosc": 234720.0,
    "podstawa_prawna": "art. 19 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2023/1342/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_duzy",
    "wartosc": 4694.4,
    "podstawa_prawna": "art. 18 ust. 8 ustawy o systemie ubezpieczeń społecznych (60% prognozowanego przeciętnego wynagrodzenia)",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2023/1342/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_preferencyjna",
    "wartosc": [
     [
      1,
      1272.6
     ],
     [
      7,
      1290.0
     ]
    ],
    "podstawa_prawna": "art. 18a ust. 1 ustawy o systemie ubezpieczeń społecznych (30% płacy minimalnej)",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2023/1893/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_proc",
    "wartosc": 9.0,
    "podstawa_prawna": "art. 79 ust. 1 ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_liniowy_proc",
    "wartosc": 4.9,
    "podstawa_prawna": "art. 79a ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_rok_podstawa",
    "wartosc": 4242.0,
    "podstawa_prawna": "art. 81 ust. 2b ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_wspolpracujaca_proc",
    "wartosc": 75.0,
    "podstawa_prawna": "art. 81 ust. 2ya ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_min",
    "wartosc": [
     314.1,
     381.78
    ],
    "podstawa_prawna": "art. 81 ust. 2b ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "srednia_iv_kw",
    "wartosc": 7767.85,
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej, obwieszczenie Prezesa GUS",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2024/82/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "srednia_iv_kw_status",
    "wartosc": "ogłoszona",
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej, obwieszczenie Prezesa GUS",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2024/82/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "ryczalt_progi",
    "wartosc": [
     [
      60000.0,
      60.0
     ],
     [
      300000.0,
      100.0
     ],
     [
      null,
      180.0
     ]
    ],
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ike",
    "wartosc": 23472.0,
    "podstawa_prawna": "art. 13 ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2023/1348/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze",
    "wartosc": 9388.8,
    "podstawa_prawna": "art. 13a ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2023/1339/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze_firma",
    "wartosc": 14083.2,
    "podstawa_prawna": "art. 13a ust. 1a ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2023/1339/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "wyplata_ikze_proc",
    "wartosc": 10.0,
    "podstawa_prawna": "art. 30 ust. 1 pkt 14 ustawy o PIT",
    "data_obowiazywania": "2012-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_pracownik_proc",
    "wartosc": 2.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_firma_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 26 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_powitalna",
    "wartosc": 250.0,
    "podstawa_prawna": "art. 31 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_doplata_roczna",
    "wartosc": 240.0,
    "podstawa_prawna": "art. 32 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_do_zus_proc",
    "wartosc": 30.0,
    "podstawa_prawna": "art. 105 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "belka_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30a ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "ceny",
    "nazwa": "indeks",
    "wartosc": 138.763,
    "podstawa_prawna": "roczne wskaźniki cen GUS",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://stat.gov.pl/download/gfx/portalinformacyjny/pl/defaultstronaopisowa/5239/1/1/rocznewskaznikicentowarowiuslugkonsumpcyjnychod1950roku_2.csv"
   }
  ]
 },
 "2025": {
  "rok": "2025",
  "opis": "Zasady obowiązujące w 2025 roku.",
  "stan_prawny": "2026-12-24",
  "stale": [
   {
    "modul": "pit",
    "nazwa": "stawka_1_proc",
    "wartosc": 12,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "stawka_2_proc",
    "wartosc": 32,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "prog",
    "wartosc": 120000.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "kwota_zmniejszajaca",
    "wartosc": 3600.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "koszty_etat",
    "wartosc": 3000.0,
    "podstawa_prawna": "art. 22 ust. 2 pkt 1 ustawy o PIT",
    "data_obowiazywania": "2019-10-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "liniowy_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30c ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "limit_zdrowotnej_liniowy",
    "wartosc": 12900.0,
    "podstawa_prawna": "art. 30c ust. 2 pkt 2 ustawy o PIT",
    "data_obowiazywania": "2025-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot",
    "wartosc": 85528.0,
    "podstawa_prawna": "art. 21 ust. 1 pkt 148 i 152–154 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot_lat",
    "wartosc": 4,
    "podstawa_prawna": "art. 21 ust. 1 pkt 152 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_okres",
    "wartosc": "miesiąc",
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2023-07-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2023/803/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_proc_minimalnej",
    "wartosc": 75,
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2023-07-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2023/803/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "placa_minimalna",
    "wartosc": [
     [
      1,
      4666.0
     ]
    ],
    "podstawa_prawna": "art. 2 ustawy o minimalnym wynagrodzeniu za pracę",
    "data_obowiazywania": "2025-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2024/1362/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "danina_proc",
    "wartosc": 4.0,
    "podstawa_prawna": "art. 30h ust. 1 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "danina_ponad",
    "wartosc": 1000000.0,
    "podstawa_prawna": "art. 30h ust. 2 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "dzieci_mies",
    "wartosc": [
     92.67,
     92.67,
     166.67,
     225.0
    ],
    "podstawa_prawna": "art. 27f ust. 2 ustawy o PIT",
    "data_obowiazywania": "2014-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "dzieci_limit_dochodu",
    "wartosc": [
     112000.0,
     56000.0
    ],
    "podstawa_prawna": "art. 27f ust. 2 pkt 1 ustawy o PIT",
    "data_obowiazywania": "2013-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "termo_limit",
    "wartosc": 53000.0,
    "podstawa_prawna": "art. 26h ust. 2 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "termo_lat",
    "wartosc": 6,
    "podstawa_prawna": "art. 26h ust. 7 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "rzeczy_miesiecy",
    "wartosc": 6,
    "podstawa_prawna": "art. 10 ust. 1 pkt 8 lit. d ustawy o PIT",
    "data_obowiazywania": "1992-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30e ust. 1 ustawy o PIT",
    "data_obowiazywania": "2009-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_lat",
    "wartosc": 5,
    "podstawa_prawna": "art. 10 ust. 1 pkt 8 ustawy o PIT",
    "data_obowiazywania": "2009-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_cele_lat",
    "wartosc": 3,
    "podstawa_prawna": "art. 21 ust. 1 pkt 131 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_ceny_proc",
    "wartosc": [
     4.2,
     13.3,
     13.2,
     3.3
    ],
    "podstawa_prawna": "art. 22 ust. 6f ustawy o PIT",
    "data_obowiazywania": "2025-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_proc",
    "wartosc": [
     8.5,
     12.5
    ],
    "podstawa_prawna": "art. 12 ust. 1 pkt 4 ustawy o ryczałcie",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_prog",
    "wartosc": 100000.0,
    "podstawa_prawna": "art. 12 ust. 1 pkt 4 ustawy o ryczałcie",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_prog_malzonkow",
    "wartosc": 200000.0,
    "podstawa_prawna": "art. 12 ust. 13 ustawy o ryczałcie",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_proc",
    "wartosc": 19.52,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_proc",
    "wartosc": 8.0,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "chorobowa_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "wypadkowa_proc",
    "wartosc": 1.67,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2018-04-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fundusz_pracy_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "ustawa budżetowa i art. 257 ustawy o rynku pracy (Fundusz Pracy i Fundusz Solidarnościowy)",
    "data_obowiazywania": "2025-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fgsp_proc",
    "wartosc": 0.1,
    "podstawa_prawna": "art. 29 ustawy o ochronie roszczeń pracowniczych",
    "data_obowiazywania": "2025-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_pracownik_proc",
    "wartosc": 9.76,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_pracownik_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "limit_30",
    "wartosc": 260190.0,
    "podstawa_prawna": "art. 19 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2025-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2024/1051/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_duzy",
    "wartosc": 5203.8,
    "podstawa_prawna": "art. 18 ust. 8 ustawy o systemie ubezpieczeń społecznych (60% prognozowanego przeciętnego wynagrodzenia)",
    "data_obowiazywania": "2025-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2024/1051/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_preferencyjna",
    "wartosc": [
     [
      1,
      1399.8
     ]
    ],
    "podstawa_prawna": "art. 18a ust. 1 ustawy o systemie ubezpieczeń społecznych (30% płacy minimalnej)",
    "data_obowiazywania": "2025-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2024/1362/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_proc",
    "wartosc": 9.0,
    "podstawa_prawna": "art. 79 ust. 1 ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_liniowy_proc",
    "wartosc": 4.9,
    "podstawa_prawna": "art. 79a ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_rok_podstawa",
    "wartosc": 3499.5,
    "podstawa_prawna": "art. 81 ust. 2b ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2025-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_wspolpracujaca_proc",
    "wartosc": 75.0,
    "podstawa_prawna": "art. 81 ust. 2ya ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_min",
    "wartosc": [
     381.78,
     314.96
    ],
    "podstawa_prawna": "art. 81 ust. 2b ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2025-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "srednia_iv_kw",
    "wartosc": 8549.18,
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej, obwieszczenie Prezesa GUS",
    "data_obowiazywania": "2025-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2025/84/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "srednia_iv_kw_status",
    "wartosc": "ogłoszona",
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej, obwieszczenie Prezesa GUS",
    "data_obowiazywania": "2025-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2025/84/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "ryczalt_progi",
    "wartosc": [
     [
      60000.0,
      60.0
     ],
     [
      300000.0,
      100.0
     ],
     [
      null,
      180.0
     ]
    ],
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ike",
    "wartosc": 26019.0,
    "podstawa_prawna": "art. 13 ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2025-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2024/1053/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze",
    "wartosc": 10407.6,
    "podstawa_prawna": "art. 13a ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2025-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2024/1055/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze_firma",
    "wartosc": 15611.4,
    "podstawa_prawna": "art. 13a ust. 1a ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2025-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2024/1055/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "wyplata_ikze_proc",
    "wartosc": 10.0,
    "podstawa_prawna": "art. 30 ust. 1 pkt 14 ustawy o PIT",
    "data_obowiazywania": "2012-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_pracownik_proc",
    "wartosc": 2.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_firma_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 26 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_powitalna",
    "wartosc": 250.0,
    "podstawa_prawna": "art. 31 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_doplata_roczna",
    "wartosc": 240.0,
    "podstawa_prawna": "art. 32 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_do_zus_proc",
    "wartosc": 30.0,
    "podstawa_prawna": "art. 105 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "belka_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30a ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "ceny",
    "nazwa": "indeks",
    "wartosc": 143.7585,
    "podstawa_prawna": "roczne wskaźniki cen GUS",
    "data_obowiazywania": "2025-01-01",
    "zrodlo_url": "https://stat.gov.pl/download/gfx/portalinformacyjny/pl/defaultstronaopisowa/5239/1/1/rocznewskaznikicentowarowiuslugkonsumpcyjnychod1950roku_2.csv"
   }
  ]
 },
 "2026": {
  "rok": "2026",
  "opis": "Zasady obowiązujące w 2026 roku.",
  "stan_prawny": "2026-12-24",
  "stale": [
   {
    "modul": "pit",
    "nazwa": "stawka_1_proc",
    "wartosc": 12,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "stawka_2_proc",
    "wartosc": 32,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "prog",
    "wartosc": 120000.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "kwota_zmniejszajaca",
    "wartosc": 3600.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "koszty_etat",
    "wartosc": 3000.0,
    "podstawa_prawna": "art. 22 ust. 2 pkt 1 ustawy o PIT",
    "data_obowiazywania": "2019-10-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "liniowy_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30c ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "limit_zdrowotnej_liniowy",
    "wartosc": 14100.0,
    "podstawa_prawna": "art. 30c ust. 2 pkt 2 ustawy o PIT",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot",
    "wartosc": 85528.0,
    "podstawa_prawna": "art. 21 ust. 1 pkt 148 i 152–154 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot_lat",
    "wartosc": 4,
    "podstawa_prawna": "art. 21 ust. 1 pkt 152 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_okres",
    "wartosc": "kwartał",
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1484/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_proc_minimalnej",
    "wartosc": 225,
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1484/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "placa_minimalna",
    "wartosc": [
     [
      1,
      4806.0
     ]
    ],
    "podstawa_prawna": "art. 2 ustawy o minimalnym wynagrodzeniu za pracę",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1242/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "danina_proc",
    "wartosc": 4.0,
    "podstawa_prawna": "art. 30h ust. 1 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "danina_ponad",
    "wartosc": 1000000.0,
    "podstawa_prawna": "art. 30h ust. 2 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "dzieci_mies",
    "wartosc": [
     92.67,
     92.67,
     166.67,
     225.0
    ],
    "podstawa_prawna": "art. 27f ust. 2 ustawy o PIT",
    "data_obowiazywania": "2014-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "dzieci_limit_dochodu",
    "wartosc": [
     112000.0,
     56000.0
    ],
    "podstawa_prawna": "art. 27f ust. 2 pkt 1 ustawy o PIT",
    "data_obowiazywania": "2013-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "termo_limit",
    "wartosc": 53000.0,
    "podstawa_prawna": "art. 26h ust. 2 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "termo_lat",
    "wartosc": 6,
    "podstawa_prawna": "art. 26h ust. 7 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "rzeczy_miesiecy",
    "wartosc": 6,
    "podstawa_prawna": "art. 10 ust. 1 pkt 8 lit. d ustawy o PIT",
    "data_obowiazywania": "1992-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30e ust. 1 ustawy o PIT",
    "data_obowiazywania": "2009-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_lat",
    "wartosc": 5,
    "podstawa_prawna": "art. 10 ust. 1 pkt 8 ustawy o PIT",
    "data_obowiazywania": "2009-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_cele_lat",
    "wartosc": 3,
    "podstawa_prawna": "art. 21 ust. 1 pkt 131 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_ceny_proc",
    "wartosc": [
     13.3,
     13.2,
     3.3,
     4.0
    ],
    "podstawa_prawna": "art. 22 ust. 6f ustawy o PIT",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_proc",
    "wartosc": [
     8.5,
     12.5
    ],
    "podstawa_prawna": "art. 12 ust. 1 pkt 4 ustawy o ryczałcie",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_prog",
    "wartosc": 100000.0,
    "podstawa_prawna": "art. 12 ust. 1 pkt 4 ustawy o ryczałcie",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_prog_malzonkow",
    "wartosc": 200000.0,
    "podstawa_prawna": "art. 12 ust. 13 ustawy o ryczałcie",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_proc",
    "wartosc": 19.52,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_proc",
    "wartosc": 8.0,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "chorobowa_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "wypadkowa_proc",
    "wartosc": 1.67,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2018-04-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fundusz_pracy_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "ustawa budżetowa i art. 257 ustawy o rynku pracy (Fundusz Pracy i Fundusz Solidarnościowy)",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fgsp_proc",
    "wartosc": 0.1,
    "podstawa_prawna": "art. 29 ustawy o ochronie roszczeń pracowniczych",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_pracownik_proc",
    "wartosc": 9.76,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_pracownik_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "limit_30",
    "wartosc": 282600.0,
    "podstawa_prawna": "art. 19 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2025/1206/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_duzy",
    "wartosc": 5652.0,
    "podstawa_prawna": "art. 18 ust. 8 ustawy o systemie ubezpieczeń społecznych (60% prognozowanego przeciętnego wynagrodzenia)",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2025/1206/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_preferencyjna",
    "wartosc": [
     [
      1,
      1441.8
     ]
    ],
    "podstawa_prawna": "art. 18a ust. 1 ustawy o systemie ubezpieczeń społecznych (30% płacy minimalnej)",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1242/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_proc",
    "wartosc": 9.0,
    "podstawa_prawna": "art. 79 ust. 1 ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_liniowy_proc",
    "wartosc": 4.9,
    "podstawa_prawna": "art. 79a ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_rok_podstawa",
    "wartosc": 4806.0,
    "podstawa_prawna": "art. 81 ust. 2b ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_wspolpracujaca_proc",
    "wartosc": 75.0,
    "podstawa_prawna": "art. 81 ust. 2ya ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_min",
    "wartosc": [
     314.96,
     432.54
    ],
    "podstawa_prawna": "art. 81 ust. 2b ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "srednia_iv_kw",
    "wartosc": 9228.64,
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej, obwieszczenie Prezesa GUS",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2026/117/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "srednia_iv_kw_status",
    "wartosc": "ogłoszona",
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej, obwieszczenie Prezesa GUS",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2026/117/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "ryczalt_progi",
    "wartosc": [
     [
      60000.0,
      60.0
     ],
     [
      300000.0,
      100.0
     ],
     [
      null,
      180.0
     ]
    ],
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ike",
    "wartosc": 28260.0,
    "podstawa_prawna": "art. 13 ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2025/1202/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze",
    "wartosc": 11304.0,
    "podstawa_prawna": "art. 13a ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2025/1156/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze_firma",
    "wartosc": 16956.0,
    "podstawa_prawna": "art. 13a ust. 1a ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2025/1156/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "wyplata_ikze_proc",
    "wartosc": 10.0,
    "podstawa_prawna": "art. 30 ust. 1 pkt 14 ustawy o PIT",
    "data_obowiazywania": "2012-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_pracownik_proc",
    "wartosc": 2.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_firma_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 26 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_powitalna",
    "wartosc": 250.0,
    "podstawa_prawna": "art. 31 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_doplata_roczna",
    "wartosc": 240.0,
    "podstawa_prawna": "art. 32 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_do_zus_proc",
    "wartosc": 30.0,
    "podstawa_prawna": "art. 105 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "belka_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30a ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "auto",
    "nazwa": "limit",
    "wartosc": {
     "spalinowe": 100000.0,
     "niskoemisyjne": 150000.0,
     "elektryk": 225000.0
    },
    "podstawa_prawna": "art. 23 ust. 1 pkt 4 i 47a oraz ust. 5e ustawy o PIT",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "auto",
    "nazwa": "vat_proc",
    "wartosc": 23.0,
    "podstawa_prawna": "art. 146ef ustawy o VAT",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1263/text.pdf"
   },
   {
    "modul": "auto",
    "nazwa": "vat_mieszany_proc",
    "wartosc": 50.0,
    "podstawa_prawna": "art. 86a ust. 1 ustawy o VAT",
    "data_obowiazywania": "2014-04-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1263/text.pdf"
   },
   {
    "modul": "auto",
    "nazwa": "poza_kosztami_mieszany_proc",
    "wartosc": 25.0,
    "podstawa_prawna": "art. 23 ust. 1 pkt 46a ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "ceny",
    "nazwa": "indeks",
    "wartosc": 147.9707,
    "podstawa_prawna": "miesięczne wskaźniki cen GUS, te same miesiące 2025 i 2026",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://stat.gov.pl/download/gfx/portalinformacyjny/pl/defaultstronaopisowa/4741/1/1/miesieczne_wskazniki_cen_towarow_i_uslug_konsumpcyjnych_od_1982_roku__3.csv"
   }
  ]
 },
 "2027": {
  "rok": "2027",
  "opis": "Zasady obowiązujące w 2027 roku.",
  "stan_prawny": "2026-12-24",
  "stale": [
   {
    "modul": "pit",
    "nazwa": "stawka_1_proc",
    "wartosc": 12,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "stawka_2_proc",
    "wartosc": 32,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "prog",
    "wartosc": 120000.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "kwota_zmniejszajaca",
    "wartosc": 3600.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "koszty_etat",
    "wartosc": 3000.0,
    "podstawa_prawna": "art. 22 ust. 2 pkt 1 ustawy o PIT",
    "data_obowiazywania": "2019-10-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "liniowy_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30c ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "limit_zdrowotnej_liniowy",
    "wartosc": 15100.0,
    "podstawa_prawna": "art. 30c ust. 2 pkt 2 ustawy o PIT",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot",
    "wartosc": 85528.0,
    "podstawa_prawna": "art. 21 ust. 1 pkt 148 i 152–154 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "ulga_na_powrot_lat",
    "wartosc": 4,
    "podstawa_prawna": "art. 21 ust. 1 pkt 152 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_okres",
    "wartosc": "kwartał",
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1484/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "nierejestrowana_proc_minimalnej",
    "wartosc": 225,
    "podstawa_prawna": "art. 5 ust. 1 Prawa przedsiębiorców",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1484/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "placa_minimalna",
    "wartosc": [
     [
      1,
      4950.0
     ]
    ],
    "podstawa_prawna": "art. 2 ustawy o minimalnym wynagrodzeniu za pracę",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1213/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "danina_proc",
    "wartosc": 4.0,
    "podstawa_prawna": "art. 30h ust. 1 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "danina_ponad",
    "wartosc": 1000000.0,
    "podstawa_prawna": "art. 30h ust. 2 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "dzieci_mies",
    "wartosc": [
     92.67,
     92.67,
     166.67,
     225.0
    ],
    "podstawa_prawna": "art. 27f ust. 2 ustawy o PIT",
    "data_obowiazywania": "2014-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "dzieci_limit_dochodu",
    "wartosc": [
     112000.0,
     56000.0
    ],
    "podstawa_prawna": "art. 27f ust. 2 pkt 1 ustawy o PIT",
    "data_obowiazywania": "2013-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "termo_limit",
    "wartosc": 53000.0,
    "podstawa_prawna": "art. 26h ust. 2 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "termo_lat",
    "wartosc": 6,
    "podstawa_prawna": "art. 26h ust. 7 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "rzeczy_miesiecy",
    "wartosc": 6,
    "podstawa_prawna": "art. 10 ust. 1 pkt 8 lit. d ustawy o PIT",
    "data_obowiazywania": "1992-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30e ust. 1 ustawy o PIT",
    "data_obowiazywania": "2009-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_lat",
    "wartosc": 5,
    "podstawa_prawna": "art. 10 ust. 1 pkt 8 ustawy o PIT",
    "data_obowiazywania": "2009-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_cele_lat",
    "wartosc": 3,
    "podstawa_prawna": "art. 21 ust. 1 pkt 131 ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "mieszkanie_ceny_proc",
    "wartosc": [
     13.2,
     3.3,
     4.0,
     2.9
    ],
    "podstawa_prawna": "art. 22 ust. 6f ustawy o PIT",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_powiazany_proc",
    "wartosc": 15.0,
    "podstawa_prawna": "art. 12 ust. 1 pkt 4 ustawy o ryczałcie w brzmieniu z Dz.U. 2026 poz. 1585",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1585/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_proc",
    "wartosc": [
     8.5,
     12.5
    ],
    "podstawa_prawna": "art. 12 ust. 1 pkt 4 ustawy o ryczałcie",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_prog",
    "wartosc": 100000.0,
    "podstawa_prawna": "art. 12 ust. 1 pkt 4 ustawy o ryczałcie",
    "data_obowiazywania": "2021-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "pit",
    "nazwa": "najem_prog_malzonkow",
    "wartosc": 200000.0,
    "podstawa_prawna": "art. 12 ust. 13 ustawy o ryczałcie",
    "data_obowiazywania": "2023-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_proc",
    "wartosc": 19.52,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_proc",
    "wartosc": 8.0,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "chorobowa_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "wypadkowa_proc",
    "wartosc": 1.67,
    "podstawa_prawna": "art. 22 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2018-04-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fundusz_pracy_proc",
    "wartosc": 2.45,
    "podstawa_prawna": "ustawa budżetowa i art. 257 ustawy o rynku pracy (Fundusz Pracy i Fundusz Solidarnościowy)",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "fgsp_proc",
    "wartosc": 0.1,
    "podstawa_prawna": "art. 29 ustawy o ochronie roszczeń pracowniczych",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://www.zus.pl/baza-wiedzy/skladki-wskazniki-odsetki/skladki/wysokosc-skladek-na-ubezpieczenia-spoleczne"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "emerytalna_pracownik_proc",
    "wartosc": 9.76,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "1999-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "rentowa_pracownik_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 16 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2012-02-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "limit_30",
    "wartosc": 300990.0,
    "podstawa_prawna": "art. 19 ust. 1 ustawy o systemie ubezpieczeń społecznych",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2026/1098/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_duzy",
    "wartosc": 6019.8,
    "podstawa_prawna": "art. 18 ust. 8 ustawy o systemie ubezpieczeń społecznych (60% prognozowanego przeciętnego wynagrodzenia)",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2026/1098/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "podstawa_preferencyjna",
    "wartosc": [
     [
      1,
      1485.0
     ]
    ],
    "podstawa_prawna": "art. 18a ust. 1 ustawy o systemie ubezpieczeń społecznych (30% płacy minimalnej)",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1213/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_proc",
    "wartosc": 9.0,
    "podstawa_prawna": "art. 79 ust. 1 ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_liniowy_proc",
    "wartosc": 4.9,
    "podstawa_prawna": "art. 79a ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_rok_podstawa",
    "wartosc": 4950.0,
    "podstawa_prawna": "art. 81 ust. 2b ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_wspolpracujaca_proc",
    "wartosc": 75.0,
    "podstawa_prawna": "art. 81 ust. 2ya ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "zdrowotna_min",
    "wartosc": [
     432.54,
     445.5
    ],
    "podstawa_prawna": "art. 81 ust. 2b ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "srednia_iv_kw",
    "wartosc": 9782.77,
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej, obwieszczenie Prezesa GUS",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "srednia_iv_kw_status",
    "wartosc": "szacunek",
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej, obwieszczenie Prezesa GUS",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "zus_zdrowotna",
    "nazwa": "ryczalt_progi",
    "wartosc": [
     [
      60000.0,
      60.0
     ],
     [
      300000.0,
      100.0
     ],
     [
      null,
      180.0
     ]
    ],
    "podstawa_prawna": "art. 81 ust. 2e ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ike",
    "wartosc": 30099.0,
    "podstawa_prawna": "art. 13 ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2026/1081/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze",
    "wartosc": 12039.6,
    "podstawa_prawna": "art. 13a ust. 1 ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2026/1062/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ikze_firma",
    "wartosc": 18059.4,
    "podstawa_prawna": "art. 13a ust. 1a ustawy o IKE oraz IKZE",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2026/1062/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "wyplata_ikze_proc",
    "wartosc": 10.0,
    "podstawa_prawna": "art. 30 ust. 1 pkt 14 ustawy o PIT",
    "data_obowiazywania": "2012-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_pracownik_proc",
    "wartosc": 2.0,
    "podstawa_prawna": "art. 27 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_firma_proc",
    "wartosc": 1.5,
    "podstawa_prawna": "art. 26 ust. 1 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_powitalna",
    "wartosc": 250.0,
    "podstawa_prawna": "art. 31 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_doplata_roczna",
    "wartosc": 240.0,
    "podstawa_prawna": "art. 32 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppk_do_zus_proc",
    "wartosc": 30.0,
    "podstawa_prawna": "art. 105 ustawy o PPK",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "belka_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30a ust. 1 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "oipe",
    "wartosc": 30099.0,
    "podstawa_prawna": "art. 12 ust. 1 ustawy o OIPE",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2026/1146/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppe_dodatkowa",
    "wartosc": 45148.5,
    "podstawa_prawna": "art. 25 ust. 4 ustawy o PPE",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2026/1051/text.pdf"
   },
   {
    "modul": "konta_emerytalne",
    "nazwa": "ppe_podstawowa_proc",
    "wartosc": 7.0,
    "podstawa_prawna": "art. 24 ust. 2 ustawy o PPE",
    "data_obowiazywania": "2004-06-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/777/text.pdf"
   },
   {
    "modul": "oki",
    "nazwa": "stawka_proc",
    "wartosc": 0.85,
    "podstawa_prawna": "art. 43 ustawy o OKI",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1098/text.pdf"
   },
   {
    "modul": "oki",
    "nazwa": "czesc_stopy_nbp_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 25 ustawy o OKI",
    "data_obowiazywania": "2028-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1098/text.pdf"
   },
   {
    "modul": "oki",
    "nazwa": "stawka_min_proc",
    "wartosc": 0.1,
    "podstawa_prawna": "art. 25 ustawy o OKI",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1098/text.pdf"
   },
   {
    "modul": "oki",
    "nazwa": "limit_oszczednosci",
    "wartosc": 25000.0,
    "podstawa_prawna": "art. 26 ust. 1 pkt 1 ustawy o OKI",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1098/text.pdf"
   },
   {
    "modul": "oki",
    "nazwa": "limit_laczny",
    "wartosc": 100000.0,
    "podstawa_prawna": "art. 26 ust. 2 ustawy o OKI",
    "data_obowiazywania": "2027-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1098/text.pdf"
   },
   {
    "modul": "spolka",
    "nazwa": "cit_proc",
    "wartosc": 9.0,
    "podstawa_prawna": "art. 19 ust. 1 pkt 2 ustawy o CIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/554/text.pdf"
   },
   {
    "modul": "spolka",
    "nazwa": "estonski_proc",
    "wartosc": 10.0,
    "podstawa_prawna": "art. 28o ust. 1 pkt 1 ustawy o CIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/554/text.pdf"
   },
   {
    "modul": "spolka",
    "nazwa": "dywidenda_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 30a ust. 1 pkt 4 ustawy o PIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "spolka",
    "nazwa": "estonski_odliczenie_proc",
    "wartosc": 90.0,
    "podstawa_prawna": "art. 30a ust. 19 pkt 1 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "spolka",
    "nazwa": "zdrowotna_czesc_sredniej_proc",
    "wartosc": 100.0,
    "podstawa_prawna": "art. 81 ust. 2za ustawy o świadczeniach opieki zdrowotnej",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf"
   },
   {
    "modul": "spolka",
    "nazwa": "cit_zwykly_proc",
    "wartosc": 19.0,
    "podstawa_prawna": "art. 19 ust. 1 pkt 1 ustawy o CIT",
    "data_obowiazywania": "2004-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/554/text.pdf"
   },
   {
    "modul": "spolka",
    "nazwa": "estonski_zwykly_proc",
    "wartosc": 20.0,
    "podstawa_prawna": "art. 28o ust. 1 pkt 2 ustawy o CIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/554/text.pdf"
   },
   {
    "modul": "spolka",
    "nazwa": "estonski_odliczenie_zwykly_proc",
    "wartosc": 70.0,
    "podstawa_prawna": "art. 30a ust. 19 pkt 2 ustawy o PIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "spolka",
    "nazwa": "maly_limit_euro",
    "wartosc": 2000000.0,
    "podstawa_prawna": "art. 4a pkt 10 i art. 19 ust. 1 pkt 2 ustawy o CIT",
    "data_obowiazywania": "2020-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/554/text.pdf"
   },
   {
    "modul": "spolka",
    "nazwa": "ukryte_zyski_krotnosc",
    "wartosc": 5,
    "podstawa_prawna": "art. 28m ust. 4 pkt 1 ustawy o CIT",
    "data_obowiazywania": "2022-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/554/text.pdf"
   },
   {
    "modul": "auto",
    "nazwa": "limit",
    "wartosc": {
     "spalinowe": 100000.0,
     "niskoemisyjne": 150000.0,
     "elektryk": 225000.0
    },
    "podstawa_prawna": "art. 23 ust. 1 pkt 4 i 47a oraz ust. 5e ustawy o PIT",
    "data_obowiazywania": "2026-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "auto",
    "nazwa": "vat_proc",
    "wartosc": 23.0,
    "podstawa_prawna": "art. 146ef ustawy o VAT",
    "data_obowiazywania": "2024-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1263/text.pdf"
   },
   {
    "modul": "auto",
    "nazwa": "vat_mieszany_proc",
    "wartosc": 50.0,
    "podstawa_prawna": "art. 86a ust. 1 ustawy o VAT",
    "data_obowiazywania": "2014-04-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1263/text.pdf"
   },
   {
    "modul": "auto",
    "nazwa": "poza_kosztami_mieszany_proc",
    "wartosc": 25.0,
    "podstawa_prawna": "art. 23 ust. 1 pkt 46a ustawy o PIT",
    "data_obowiazywania": "2019-01-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf"
   },
   {
    "modul": "rodzina",
    "nazwa": "macierzynski_tygodni",
    "wartosc": 20,
    "podstawa_prawna": "art. 180 i 182(1a) Kodeksu pracy",
    "data_obowiazywania": "2023-04-26",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1245/text.pdf"
   },
   {
    "modul": "rodzina",
    "nazwa": "rodzicielski_tygodni",
    "wartosc": 41,
    "podstawa_prawna": "art. 180 i 182(1a) Kodeksu pracy",
    "data_obowiazywania": "2023-04-26",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1245/text.pdf"
   },
   {
    "modul": "rodzina",
    "nazwa": "drugi_rodzic_tygodni",
    "wartosc": 9,
    "podstawa_prawna": "art. 180 i 182(1a) Kodeksu pracy",
    "data_obowiazywania": "2023-04-26",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1245/text.pdf"
   },
   {
    "modul": "rodzina",
    "nazwa": "macierzynski_proc",
    "wartosc": 100.0,
    "podstawa_prawna": "art. 31 ustawy zasiłkowej",
    "data_obowiazywania": "2023-04-26",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/854/text.pdf"
   },
   {
    "modul": "rodzina",
    "nazwa": "rodzicielski_proc",
    "wartosc": 70.0,
    "podstawa_prawna": "art. 31 ustawy zasiłkowej",
    "data_obowiazywania": "2023-04-26",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/854/text.pdf"
   },
   {
    "modul": "rodzina",
    "nazwa": "rowny_proc",
    "wartosc": 81.5,
    "podstawa_prawna": "art. 31 ustawy zasiłkowej",
    "data_obowiazywania": "2023-04-26",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/854/text.pdf"
   },
   {
    "modul": "rodzina",
    "nazwa": "aktywny_praca",
    "wartosc": 1500.0,
    "podstawa_prawna": "art. 10, 11, 15 i 20 ustawy Aktywny Rodzic",
    "data_obowiazywania": "2024-10-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/532/text.pdf"
   },
   {
    "modul": "rodzina",
    "nazwa": "aktywny_zlobek",
    "wartosc": 1500.0,
    "podstawa_prawna": "art. 10, 11, 15 i 20 ustawy Aktywny Rodzic",
    "data_obowiazywania": "2024-10-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/532/text.pdf"
   },
   {
    "modul": "rodzina",
    "nazwa": "aktywny_dom",
    "wartosc": 500.0,
    "podstawa_prawna": "art. 10, 11, 15 i 20 ustawy Aktywny Rodzic",
    "data_obowiazywania": "2024-10-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/532/text.pdf"
   },
   {
    "modul": "rodzina",
    "nazwa": "aktywny_miesiace",
    "wartosc": [
     12,
     36
    ],
    "podstawa_prawna": "art. 10, 11, 15 i 20 ustawy Aktywny Rodzic",
    "data_obowiazywania": "2024-10-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/532/text.pdf"
   },
   {
    "modul": "rodzina",
    "nazwa": "aktywny_kazdy_proc_minimalnej",
    "wartosc": 50.0,
    "podstawa_prawna": "art. 10, 11, 15 i 20 ustawy Aktywny Rodzic",
    "data_obowiazywania": "2024-10-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/532/text.pdf"
   },
   {
    "modul": "rodzina",
    "nazwa": "aktywny_razem_proc_minimalnej",
    "wartosc": 100.0,
    "podstawa_prawna": "art. 10, 11, 15 i 20 ustawy Aktywny Rodzic",
    "data_obowiazywania": "2024-10-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/DU/2026/532/text.pdf"
   },
   {
    "modul": "rodzina",
    "nazwa": "zlobek_limit_oplaty",
    "wartosc": 2200.0,
    "podstawa_prawna": "art. 15 ust. 4 ustawy Aktywny Rodzic",
    "data_obowiazywania": "2026-04-01",
    "zrodlo_url": "https://api.sejm.gov.pl/eli/acts/MP/2026/318/text.pdf"
   }
  ]
 }
}
