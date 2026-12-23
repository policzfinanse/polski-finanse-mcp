"""Model OKI 2027: kopia czystych funkcji z modułu oki_2027.py (projekt policzfinanse.pl, stan 18.12.2026,
po poprawkach z 18.12.2026: stawka 2028+ zaokrąglana w dół do 0,71%, art. 23 ust. 4 = min(wpłaty, wypłaty)).

Skopiowane bez zmian w logice; usunięte tylko generowanie raportów i ścieżki plików. Biblioteka standardowa.
"""
from __future__ import annotations

import json
import math

# ================================================================ źródła (odczyt 17.12.2026)
ZRODLA_OKI = {
    "USTAWA": "Ustawa z 3 lipca 2026 r. o osobistych kontach inwestycyjnych, Dz.U. 2026 poz. 1098 (ogł. 18.08.2026, "
              "w życie 1.01.2027, art. 46), https://eli.gov.pl/api/acts/DU/2026/1098/text/T/D20261098L.pdf; odczyt 17.12.2026",
    "ART25": "Dz.U. 2026 poz. 1098, art. 25 ust. 1: stawka = 19% stopy referencyjnej NBP z 31 października roku "
             "poprzedniego, nie mniej niż 0,1%, „zaokrągla się do dwóch miejsc po przecinku w dół”; odczyt 18.12.2026",
    "ART43": "Dz.U. 2026 poz. 1098, art. 43: w 2027 r. stawka wynosi 0,85%; odczyt 17.12.2026",
    "ART26": "Dz.U. 2026 poz. 1098, art. 26 ust. 1–2: zwolnienie do 25 000 zł (pkt 1: PLN na rachunku bankowym, "
             "obligacje skarbowe oszczędnościowe, bony skarbowe w PLN, fundusze PRIIP ryzyka 1) i do 100 000 zł (pkt 2: "
             "fundusze z min. 70% aktywów kwalifikowanych, obligacje i listy zastawne w PLN, akcje spółek z kapitałem "
             "w PLN, PLN na innych rachunkach); łącznie max 100 000 zł; najpierw pkt 1; odczyt 17.12.2026",
    "ART23": "Dz.U. 2026 poz. 1098, art. 23 ust. 1–2 i art. 24 ust. 1: suma średnich wartości wszystkich OKI; średnia = "
             "(suma dziennych wycen na koniec dnia + suma wpłat) / „liczba dni roku podatkowego, w którym podatnik "
             "posiadał to OKI” (365/366); art. 23 ust. 4: sumę wpłat pomniejsza się o wpłaty z dni bez wypłat i o "
             "nadwyżkę wpłat nad wypłatami, więc zostaje min(wpłaty, wypłaty) z każdego dnia; odczyt 18.12.2026",
    "NBP-REF": "NBP, podstawowe stopy procentowe: stopa referencyjna 3,75%, obowiązuje od 5.03.2026, "
               "https://static.nbp.pl/dane/stopy/stopy_procentowe.xml; odczyt 22.12.2026",
    "MP-IKE": "Obwieszczenie MRPiPS z 30.10.2026, M.P. 2026 poz. 1081 (limit IKE 2027); 30 099 zł, "
              "https://api.sejm.gov.pl/eli/acts/MP/2026/1081/text.pdf; odczyt 22.12.2026",
    "MP-IKZE": "Obwieszczenie MRPiPS z 27.10.2026, M.P. 2026 poz. 1062: IKZE 2027 = 12 039,60 zł (art. 13a ust. 1), "
               "18 059,40 zł (ust. 1a, prowadzący działalność), https://api.sejm.gov.pl/eli/acts/MP/2026/1062/text.pdf; "
               "odczyt 17.12.2026",
    "PIT": "Skala PIT 12% / 32% (podatki.gov.pl, „Stawki i limity”) i 10% od wypłaty z IKZE (ustawa o PIT, art. 30 ust. 1 "
           "pkt 14); odczyt 7.12.2026",
    "BELKA": "Ustawa o PIT, art. 30a ust. 1: 19% od dochodów kapitałowych (podatek Belki)",
    "UKH-40": "Ustawa z 23.03.2017 o kredycie hipotecznym (Dz.U. 2017 poz. 819 z późn. zm.), art. 40: przy zmiennej "
              "stopie rekompensata tylko w 36 miesiącach od zawarcia umowy, nie więcej niż odsetki za rok od spłaconej "
              "kwoty i nie więcej niż 3% tej kwoty; przy stałej stopie w okresie stałej stopy do kosztów banku (ust. 7); "
              "tekst jednolity Dz.U. 2025 poz. 720, https://api.sejm.gov.pl/eli/acts/DU/2025/720/text.pdf, odczyt 23.12.2026",
    "UKSC-42": "Ustawa o kosztach sądowych w sprawach cywilnych (Dz.U. 2025 poz. 1228): art. 42 ust. 1 (wpis hipoteki 200 zł), art. 46 (wykreślenie: "
               "połowa, 100 zł), https://api.sejm.gov.pl/eli/acts/DU/2025/1228/text.pdf; ustawa o PCC (Dz.U. 2026 poz. 191), art. 7 ust. 1 "
               "pkt 7 lit. b (19 zł od hipoteki na wierzytelność o nieustalonej wysokości), "
               "https://api.sejm.gov.pl/eli/acts/DU/2026/191/text.pdf; odczyt 23.12.2026",
    "PIT-38": "Ustawa o PIT (Dz.U. 2026 poz. 592): art. 30b ust. 1 (19% od dochodu ze zbycia papierów wartościowych), art. 24 ust. 10 (FIFO, "
              "osobno dla każdego rachunku), art. 11a ust. 1-2 (przychody i koszty w walucie po średnim kursie NBP z ostatniego dnia "
              "roboczego przed dniem przychodu albo kosztu), art. 9 ust. 3 (strata: 5 lat, najwyżej 50% rocznie albo raz do 5 mln zł), "
              "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf; odczyt 23.12.2026",
    "PIT-WHT": "Ustawa o PIT (Dz.U. 2026 poz. 592), art. 30a ust. 1 pkt 4 (19% od dywidend), ust. 9 (odliczenie podatku zapłaconego za granicą, "
               "najwyżej do 19%) i ust. 11 (wykazanie w zeznaniu), https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf; umowa Polska-USA "
               "z 8.10.1974 (Dz.U. 1976 nr 31 poz. 178), art. 11 ust. 2 (15% dywidendy brutto), "
               "https://api.sejm.gov.pl/eli/acts/DU/1976/178/text.pdf; odczyt 23.12.2026",
    "ZUS-SKLADKI": "Składki pracownika: emerytalna 19,52% (połowa po stronie pracownika), rentowa 1,50% i chorobowa 2,45%: ustawa o systemie "
                   "ubezpieczeń społecznych (Dz.U. 2026 poz. 1474), art. 16 i 22, https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf; "
                   "zdrowotna 9%: Dz.U. 2025 poz. 1461, art. 79 ust. 1, https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf; koszty 250 zł "
                   "miesięcznie, skala 12% i 32% od 120 000 zł, kwota zmniejszająca 3 600 zł rocznie: ustawa o PIT (Dz.U. 2026 poz. 592), art. 22 "
                   "ust. 2 i art. 27 ust. 1, https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf; odczyt 23.12.2026",
    "GUS-TRWANIE": "GUS, tablica średniego dalszego trwania życia (komunikat z 25.03.2026, obowiązuje 1.04.2026–31.03.2027): "
                   "60 lat = 268,9 mies., 65 lat = 222,7 mies. (M.P. 2026 poz. 319, "
                   "https://api.sejm.gov.pl/eli/acts/MP/2026/319/text.pdf)",
    "ZUS-2027": "Składki ZUS i zdrowotna 2027: ustawa o systemie ubezpieczeń społecznych (Dz.U. 2026 poz. 1474), płaca "
                "minimalna 4 950 zł (Dz.U. 2026 poz. 1213), w 2026 r. 4 806 zł (Dz.U. 2025 poz. 1242), limit 30-krotności 300 990 zł i prognoza płac 10 033 zł "
                "(M.P. 2026 poz. 1098), limit odliczenia zdrowotnej na liniowym 15 100 zł (M.P. 2026 poz. 1163); "
                "odczyt 22.12.2026",
    "GUS-SREDNIA": "Przeciętne wynagrodzenie z IV kw. 2026 (zdrowotna na ryczałcie) to SZACUNEK 9 782,77 zł: IV kw. 2025 × "
                   "(III kw. 2026 / III kw. 2025), M.P. 2026 poz. 117 i 1032, M.P. 2025 poz. 1118; GUS poda wartość pod "
                   "koniec stycznia 2027",
    "ZUS-MIN": "Najniższa emerytura 1 978,49 zł brutto od 1.03.2026: M.P. 2026 poz. 220; odczyt 22.12.2026",
    "NAJEM": "Najem prywatny: ryczałt 8,5% do 100 000 zł przychodu rocznie i 12,5% od nadwyżki (ustawa o ryczałcie, Dz.U. 2025 poz. 843, art. 12 "
             "ust. 1 pkt 4); PCC 2% od ceny (Dz.U. 2026 poz. 191, art. 7 ust. 1 pkt 1 lit. a); PIT 19% przy sprzedaży przed upływem 5 lat od "
             "końca roku zakupu (Dz.U. 2026 poz. 592, art. 10 ust. 1 pkt 8 i art. 30e); teksty: https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf, "
             "https://api.sejm.gov.pl/eli/acts/DU/2026/191/text.pdf, https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf, odczyt 23.12.2026. "
             "Maksymalna taksa notarialna: § 3 rozporządzenia MS, Dz.U. 2024 poz. 1566 (odczyt 22.12.2026) + 23% VAT",
    "PIT-AUTO": "Ustawa o PIT (Dz.U. 2026 poz. 592), art. 23 ust. 1 pkt 4, 46a, 47 i 47a oraz ust. 5a, 5c i 5e: limity 100 000 / "
                "150 000 / 225 000 zł zależne od emisji CO2, https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf; odczyt 22.12.2026",
    "PIT-AKCJE": "Ustawa o PIT (Dz.U. 2026 poz. 592), art. 11 ust. 2 i 2b, art. 11a ust. 1, art. 22 ust. 1d, art. 24 ust. 11-12a, "
                 "art. 27 i 30b, https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf; odczyt 22.12.2026",
    "PIT-POWROT": "Ustawa o PIT (Dz.U. 2026 poz. 592), art. 21 ust. 1 pkt 152 oraz ust. 39, 43 i 44, art. 22 ust. 3a i 3b, art. 23 ust. 10, art. 26 ust. 1 pkt 2, "
                  "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf; odczyt 23.12.2026",
    "RYCZALT-SKLADKI": "Ustawa o zryczałtowanym podatku dochodowym (Dz.U. 2025 poz. 843), art. 11 ust. 1 i 1a, "
                       "https://api.sejm.gov.pl/eli/acts/DU/2025/843/text.pdf; odczyt 23.12.2026",
    "MF-SKLADKI-KOSZTY": "Ministerstwo Finansów, „Reforma Polski Ład”, stan na 14.01.2022, części o uldze na powrót, dla rodzin 4+ i dla seniorów, "
                         "https://eureka.mf.gov.pl/informacje/podglad/477860; odczyt 23.12.2026",
    "ZDROWOTNA-POWROT": "Ustawa o świadczeniach opieki zdrowotnej (Dz.U. 2025 poz. 1461), art. 81 ust. 2zd pkt 2 i art. 83 ust. 2a i 2b, "
                        "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf; odczyt 23.12.2026",
    "PIT-ZLECENIE": "Ustawa o PIT (Dz.U. 2026 poz. 592), art. 22 ust. 9 pkt 4 (koszty 20%), art. 27 (skala), "
                    "https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf; odczyt 23.12.2026",
    "CIT": "Ustawa o CIT (Dz.U. 2026 poz. 554): art. 19 ust. 1 (19% i 9% do 2 mln euro przychodu), art. 4a pkt 10 (mały podatnik), art. 28j (warunki estońskiego CIT, w tym "
           "zatrudnienie), art. 28o (10% i 20%), https://api.sejm.gov.pl/eli/acts/DU/2026/554/text.pdf; zmiany od 2027 r.: Dz.U. 2026 poz. 1585, "
           "https://api.sejm.gov.pl/eli/acts/DU/2026/1585/text.pdf; kurs euro NBP z 1.10.2026: 4,3770 zł; odczyt 23.12.2026",
    "PIT-SPOLKA": "Ustawa o PIT (Dz.U. 2026 poz. 592), art. 30a ust. 1 pkt 4 (19% od dywidendy), ust. 19 (odliczenie 90% albo 70% estońskiego CIT) i art. 30h (danina 4% ponad "
                  "1 mln zł), https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf; odczyt 23.12.2026",
    "ZUS-WSPOLNIK": "Jedyny wspólnik spółki z o.o.: składki społeczne jak przedsiębiorca (Dz.U. 2026 poz. 1474, art. 8 ust. 6 pkt 4, art. 18 ust. 8; ulga z art. 18a go nie "
                    "obejmuje), zdrowotna od średniej płacy z IV kwartału (Dz.U. 2025 poz. 1461, art. 81 ust. 2za), https://api.sejm.gov.pl/eli/acts/DU/2026/1474/text.pdf, "
                    "https://api.sejm.gov.pl/eli/acts/DU/2025/1461/text.pdf; odczyt 23.12.2026",
    "ZLECENIE": "Profile 20/50/100/250/500 tys. zł i stopa 8% w przykładach: założenia porównania, nie dane rynkowe",
}

# ================================================================ STAŁE PRAWNE 2027 (jedyne miejsce w repo)
# Każda liczba z przepisu albo obwieszczenia stoi TYLKO tutaj; obligacje.py, kredyt.py i narzedzia.py importują
# je stąd. Strażnik stałych (animacje/tools/sprawdz_stale_3_repo.py) czyta ten blok. Limity IKE/IKZE z 2025 i 2026 r.
# nie występują nigdzie w kodzie: pilnuje tego tests/test_zlote_ustawa_mf.py.
STAWKA_2027 = 0.0085            # ART43: 0,85% w 2027
STAWKA_2028_PRZY_NBP_3_75 = 0.0071  # ART25 ust. 1: 19% × 3,75% = 0,7125% → w dół do 0,71% (gdy NBP bez zmian)
WSP_STAWKI = 0.19               # ART25
STAWKA_MIN = 0.001              # ART25
STOPA_REF_31_10_2026 = 0.0375   # NBP-REF (nie wpływa na 2027, bo art. 43 ustala 0,85%)
LIMIT_LACZNY = 100_000.00       # ART26 ust. 2 (łącznie z limitem 25 tys. zł)
LIMIT_OSZCZ = 25_000.00         # ART26 ust. 1 pkt 1
BELKA = 0.19                    # BELKA
LIMIT_IKE_2027 = 30_099.00      # MP-IKE (art. 13 ust. 1 ustawy o IKE/IKZE: 3 × prognozowane wynagrodzenie)
LIMIT_IKZE_2027 = 12_039.60     # MP-IKZE (art. 13a ust. 1: 1,2 × to samo wynagrodzenie)
LIMIT_IKZE_JDG_2027 = 18_059.40 # MP-IKZE (art. 13a ust. 1a: 1,8 ×)
PIT_PROG_1 = 0.12               # PIT
PIT_PROG_2 = 0.32               # PIT
IKZE_PODATEK_WYPLATY = 0.10     # PIT
DNI_ROKU = 365
# spółka z o.o. (v6.0)
CIT, CIT_MALY = 0.19, 0.09                  # CIT, art. 19 ust. 1
ESTONSKI, ESTONSKI_MALY = 0.20, 0.10        # CIT, art. 28o ust. 1
ESTONSKI_ODLICZENIE, ESTONSKI_ODLICZENIE_MALY = 0.70, 0.90      # PIT-SPOLKA, art. 30a ust. 19
LIMIT_2_MLN_EUR_2027 = 8_754_000.00         # 2 000 000 × 4,3770 (NBP 1.10.2026), w zaokrągleniu do 1000 zł: mały podatnik i limit ryczałtu
DANINA_PROG, DANINA_STAWKA = 1_000_000.00, 0.04                 # PIT-SPOLKA, art. 30h
# kredyt hipoteczny (refinansowanie, v1.1)
WPIS_HIPOTEKI = 200.00          # UKSC-42: wpis hipoteki do księgi wieczystej
WYKRESLENIE_HIPOTEKI = 100.00   # UKSC-42: wykreślenie hipoteki
PCC_HIPOTEKA = 19.00            # PCC: hipoteka na zabezpieczenie wierzytelności o nieustalonej wysokości
REKOMPENSATA_LIMIT = 0.03       # UKH-40: max 3% spłaconej kwoty (i max odsetki za rok)
REKOMPENSATA_MIESIACE = 36      # UKH-40: przy zmiennej stopie tylko w 36 mies. od zawarcia umowy
# PIT-38 (v1.3)
STRATA_LAT = 5                  # PIT art. 9 ust. 3: stratę odlicza się w 5 kolejnych latach
STRATA_CZESC_ROCZNA = 0.50      # PIT art. 9 ust. 3 pkt 1: max 50% straty w jednym roku
STRATA_JEDNORAZOWO = 5_000_000.00  # PIT art. 9 ust. 3 pkt 2: albo jednorazowo do 5 mln zł (reszta wg pkt 1)
# etat i ZUS (v1.4)
SKLADKI_PRACOWNIKA = 0.0976 + 0.015 + 0.0245  # ZUS-SKLADKI: emerytalna 9,76% + rentowa 1,50% + chorobowa 2,45%
SKLADKA_EMERYTALNA = 0.1952     # ZUS-SKLADKI: 9,76% pracownik + 9,76% pracodawca
SKLADKA_ZDROWOTNA = 0.09        # ZUS-SKLADKI: od (brutto − społeczne)
KUP_ETAT_ROK = 3000.00          # PIT: koszty uzyskania przychodu 250 zł/mies.
PIT_PROG_KWOTA = 120_000.00     # PIT: próg skali
KWOTA_ZMNIEJSZAJACA = 3600.00   # PIT: 300 zł/mies.
TRWANIE_ZYCIA_65 = 222.7        # GUS-TRWANIE: tablica 1.04.2026–31.03.2027, 65 lat, miesiące
TRWANIE_ZYCIA_60 = 268.9        # GUS-TRWANIE: 60 lat
# UoP kontra JDG i emerytura z ZUS (v2.1, odczyt 22.12.2026)
PLACA_MINIMALNA_2027 = 4950.00  # ZUS-2027: Dz.U. 2026 poz. 1213
PLACA_MINIMALNA_2026 = 4806.00  # ZUS-2027: Dz.U. 2025 poz. 1242
# Najniższa zdrowotna w roku kalendarzowym 2027 (skala, liniowy): styczeń należy do roku składkowego 2026/2027, od lutego płaca z 2027 r.
ZDROWOTNA_MIN_ROK_2027 = SKLADKA_ZDROWOTNA * (PLACA_MINIMALNA_2026 + 11 * PLACA_MINIMALNA_2027)   # 5 333,04 zł
PROGNOZA_PLAC_2027 = 10_033.00  # ZUS-2027: prognozowane przeciętne wynagrodzenie, M.P. 2026 poz. 1098
LIMIT_30_KROTNOSCI_2027 = 300_990.00  # ZUS-2027: M.P. 2026 poz. 1098 (30 × 10 033)
LIMIT_ZDROWOTNEJ_LINIOWY_2027 = 15_100.00  # ZUS-2027: M.P. 2026 poz. 1163
SREDNIA_IV_KW_2026 = 9228.64 * 9386.28 / 8854.61  # SZACUNEK (IV kw. 2025 × wzrost III kw. r/r); GUS poda w I 2027
PODSTAWA_DUZY_ZUS = 0.6 * PROGNOZA_PLAC_2027
PODSTAWA_MALY_ZUS = 0.3 * PLACA_MINIMALNA_2027
SKLADKI_JDG = 0.1952 + 0.08 + 0.0245 + 0.0167  # emerytalna + rentowa + chorobowa + wypadkowa
FUNDUSZ_PRACY = 0.0245
FIRMA_DO_LIMITU = 0.0976 + 0.065  # pracodawca: emerytalna + rentowa (do 30-krotności)
FIRMA_BEZ_LIMITU = 0.0167 + 0.0245 + 0.001  # pracodawca: wypadkowa, Fundusz Pracy, FGŚP
STAWKI_RYCZALTU = (0.085, 0.12, 0.14, 0.15, 0.17)
PIT_LINIOWY = 0.19
ZDROWOTNA_LINIOWY = 0.049
NAJNIZSZA_EMERYTURA = 1978.49   # M.P. 2026 poz. 220: brutto od 1.03.2026
# najem prywatny i zakup mieszkania (v2.1)
RYCZALT_NAJEM_1 = 0.085         # NAJEM: do 100 000 zł przychodu w roku
RYCZALT_NAJEM_2 = 0.125         # NAJEM: od nadwyżki ponad 100 000 zł
PROG_NAJMU = 100_000.00         # NAJEM
PCC_MIESZKANIE = 0.02           # NAJEM: rynek wtórny, 2% ceny
VAT_NOTARIUSZ = 0.23            # NAJEM: VAT od taksy notarialnej

# auto osobowe w firmie (v3.0)
LIMIT_AUTA_ELEKTRYK = 225_000.00   # PIT-AUTO: art. 23 ust. 1 pkt 4 lit. a, ust. 5e
LIMIT_AUTA_DO_50G = 150_000.00     # PIT-AUTO: lit. b, emisja CO2 poniżej 50 g/km
LIMIT_AUTA_OD_50G = 100_000.00     # PIT-AUTO: lit. c, emisja CO2 od 50 g/km
PROG_CO2 = 50.0                    # PIT-AUTO: g/km, z centralnej ewidencji pojazdów
VAT = 0.23                         # stawka podstawowa

GRUPY = ("oszcz", "inw", "niekwal")  # art. 23 ust. 3: trzy grupy aktywów


# ================================================================ warunki wypłaty IKE / IKZE (ustawa o IKE i IKZE)
def wyplata_ike_mozliwa(wiek: int, lata_kalendarzowe_wplat: int, uprawnienia_emerytalne: bool = False,
                        ponad_polowa_wplat_5_lat_przed_wnioskiem: bool = False) -> bool:
    """Art. 34 ust. 1 pkt 1 ustawy o IKE i IKZE (Dz.U. 2022 poz. 1792 t.j.): wypłata z IKE (bez Belki)
    po 60. r.ż. albo po nabyciu uprawnień emerytalnych i ukończeniu 55 lat, gdy wpłaty
    były w co najmniej 5 dowolnych latach kalendarzowych (lit. a) albo ponad połowę wpłat zrobiono nie później niż
    5 lat przed wnioskiem (lit. b)."""
    wiek_ok = wiek >= 60 or (uprawnienia_emerytalne and wiek >= 55)
    staz_ok = lata_kalendarzowe_wplat >= 5 or ponad_polowa_wplat_5_lat_przed_wnioskiem
    return wiek_ok and staz_ok


def wyplata_ikze_mozliwa(wiek: int, lata_kalendarzowe_wplat: int) -> bool:
    """Art. 34a ust. 1 pkt 1 ustawy o IKE i IKZE: wypłata z IKZE (z 10% podatku) po 65. r.ż. i przy wpłatach
    w co najmniej 5 latach kalendarzowych."""
    return wiek >= 65 and lata_kalendarzowe_wplat >= 5


# ================================================================ stawka i podstawa
def stawka(rok: int, stopa_ref: float = STOPA_REF_31_10_2026) -> float:
    """Stawka podatku od wartości aktywów OKI w danym roku (art. 43 dla 2027, art. 25 ust. 1 dla kolejnych)."""
    if rok < 2027:
        raise ValueError("OKI istnieje od 1.01.2027 (art. 46)")
    if rok == 2027:
        return STAWKA_2027
    # art. 25 ust. 1: 19% stopy, zaokrąglone do dwóch miejsc po przecinku w dół (w procentach, czyli do 0,0001),
    # nie mniej niż 0,1%. round(…, 6) usuwa błąd float przed floor (0,19 × 3,75% = 71,25 · 10⁻⁴ → 71 · 10⁻⁴).
    surowa = math.floor(round(WSP_STAWKI * stopa_ref * 10_000, 6)) / 10_000
    return max(surowa, STAWKA_MIN)


def stawki(lata: int, stopa_ref: float = STOPA_REF_31_10_2026, stala: float | None = None) -> list:
    """Lista stawek na lata 2027, 2028, … (stala = jedna stawka na cały okres, np. 0,85%)."""
    if stala is not None:
        return [stala] * lata
    return [stawka(2027 + k, stopa_ref) for k in range(lata)]


def srednia_wartosc(wyceny_dzienne, wplaty_dzienne=None, wyplaty_dzienne=None, dzielnik: int | None = None) -> float:
    """Średnia wartość aktywów jednego OKI (art. 23 ust. 2 i 4, art. 24 ust. 1).

    wyceny_dzienne: wycena na koniec każdego dnia posiadania OKI w roku; wplaty_dzienne i wyplaty_dzienne: wpłaty
    i wypłaty z tych samych dni (listy równoległe, brakujące = 0).
    Art. 23 ust. 4 pomniejsza sumę wpłat o wpłaty z dnia bez wypłat (pkt 1) i o nadwyżkę wpłat nad wypłatami
    (pkt 2), więc do wycen dolicza się z każdego dnia tylko min(wpłaty, wypłaty): pieniądze wpłacone i wypłacone
    tego samego dnia, których nie widać w wycenie na koniec dnia. Zwykła wpłata jest już w wycenie i nie liczy się
    drugi raz (poprawka 18.12.2026; wcześniej model doliczał max(wpłaty − wypłaty, 0), czyli odwrotnie).
    dzielnik: None = 365 dni roku (art. 23 ust. 2, POTWIERDZONE 18.12.2026: „liczba dni roku podatkowego, w którym
    podatnik posiadał to OKI”, „w którym” odnosi się do roku); len(wyceny_dzienne) = odrzucone czytanie, tylko
    do porównania.
    """
    wyceny = list(wyceny_dzienne)
    wplaty = [max(float(w), 0.0) for w in (wplaty_dzienne or [])]
    wyplaty = [max(float(w), 0.0) for w in (wyplaty_dzienne or [])]
    n = max(len(wplaty), len(wyplaty))
    wplaty += [0.0] * (n - len(wplaty))
    wyplaty += [0.0] * (n - len(wyplaty))
    doliczone = sum(min(w, x) for w, x in zip(wplaty, wyplaty))
    d = DNI_ROKU if dzielnik is None else dzielnik
    return (sum(wyceny) + doliczone) / d


def podatek_oki(srednie: dict, stawka_roku: float = STAWKA_2027) -> dict:
    """Podatek od sumy średnich wartości wszystkich OKI podatnika (art. 23 ust. 1, art. 26).

    srednie: {"oszcz": …, "inw": …, "niekwal": …}: sumy średnich ze wszystkich OKI w danej grupie.
    Kolejność z art. 26 ust. 2: najpierw grupa 25 000 zł, potem 100 000 zł minus to, co zużyła grupa oszczędnościowa.
    """
    oszcz = float(srednie.get("oszcz", 0.0))
    inw = float(srednie.get("inw", 0.0))
    niekwal = float(srednie.get("niekwal", 0.0))
    zw1 = min(oszcz, LIMIT_OSZCZ)
    zw2 = min(inw, LIMIT_LACZNY - zw1)
    podstawa = (oszcz - zw1) + (inw - zw2) + niekwal
    return {"zwolnione_oszcz": zw1, "zwolnione_inw": zw2, "podstawa": podstawa,
            "podatek": podstawa * stawka_roku}


# ================================================================ średnia w roku przy stałej stopie
def wsp_sredniej(r: float, rodzaj: str = "etf") -> float:
    """Średnia wartość w roku / wartość na początku roku. ETF: r/ln(1+r); lokata (odsetki na koniec roku): 1."""
    if rodzaj == "lokata" or abs(r) < 1e-12:
        return 1.0
    return r / math.log1p(r)


# ================================================================ jedno konto, wiele lat
def zwykle_konto_akum(kapital: float, r: float, lata: int, belka: float = BELKA) -> float:
    """ETF akumulujący na zwykłym rachunku: Belka raz, od zysku przy sprzedaży (strata = 0 podatku)."""
    brutto = kapital * (1.0 + r) ** lata
    return brutto - belka * max(brutto - kapital, 0.0)


def zwykle_konto_coroczna(kapital: float, r: float, lata: int, belka: float = BELKA) -> float:
    """Lokata / obligacje z wypłatą odsetek / całość zwrotu wypłacana co roku: Belka co roku od dodatniego zwrotu."""
    v = kapital
    for _ in range(lata):
        zysk = v * r
        v += zysk - belka * max(zysk, 0.0)
    return v


def oki_konto(kapital: float, r: float, lata: int, grupa: str = "inw", stawki_lat=None,
              rodzaj: str = "etf", wolne_zwolnienie: float | None = None, cel_przyciecia: float | None = None):
    """OKI z jedną grupą aktywów. Zwraca dict: wartosc_koncowa, podatki (lista), wyplaty_przyciecia (lista).

    grupa: "oszcz" (limit 25 000), "inw" (limit 100 000), "niekwal" (bez zwolnienia: np. ETF zagraniczny, akcje USA,
    waluta). wolne_zwolnienie: ile limitu zostało dla tej grupy (domyślnie pełny limit grupy).
    cel_przyciecia: po każdym roku wypłacam nadwyżkę ponad tę wartość (zwraca się w wyplaty_przyciecia).
    """
    if stawki_lat is None:
        stawki_lat = stawki(lata)
    if wolne_zwolnienie is None:
        wolne_zwolnienie = {"oszcz": LIMIT_OSZCZ, "inw": LIMIT_LACZNY, "niekwal": 0.0}[grupa]
    k = wsp_sredniej(r, rodzaj)
    v = kapital
    podatki, wyplaty = [], []
    for rok in range(lata):
        srednia = v * k
        pod = stawki_lat[rok] * max(srednia - wolne_zwolnienie, 0.0)
        v = v * (1.0 + r) - pod
        podatki.append(pod)
        if cel_przyciecia is not None and v > cel_przyciecia:
            wyplaty.append(v - cel_przyciecia)
            v = cel_przyciecia
        else:
            wyplaty.append(0.0)
    return {"wartosc_koncowa": v, "podatki": podatki, "wyplaty_przyciecia": wyplaty}


# ================================================================ progi opłacalności (nadwyżka ponad limit)
def prog_coroczna_belka(t: float = STAWKA_2027, rodzaj: str = "lokata") -> float:
    """Stopa, od której nadwyżka na OKI bije zwykłe konto z coroczną Belką: 0,19·r = t·k(r).

    Dla lokaty k = 1, więc r* = t / 0,19 (dla 0,85%: 4,4737%) niezależnie od horyzontu.
    Dla rodzaj="etf" (średnia rośnie w roku) rozwiązuje równanie bisekcją.
    """
    if rodzaj == "lokata":
        return t / BELKA
    lo, hi = 1e-9, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if BELKA * mid > t * wsp_sredniej(mid, "etf"):
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def przewaga_oki_akum(r: float, lata: int, t: float = STAWKA_2027, rodzaj: str = "etf") -> float:
    """Wynik nadwyżki (cały kapitał opodatkowany, jak ETF zagraniczny) na OKI minus zwykłe konto akum. (na 1 zł)."""
    oki = oki_konto(1.0, r, lata, grupa="niekwal", stawki_lat=[t] * lata, rodzaj=rodzaj)["wartosc_koncowa"]
    return oki - zwykle_konto_akum(1.0, r, lata)


def prog_akum(lata: int, t: float = STAWKA_2027, r_max: float = 1.0, krok: float = 0.0005):
    """Najniższa stopa (0…r_max), od której nadwyżka na OKI bije ETF akumulujący na zwykłym koncie.

    Zwraca None, gdy w całym przedziale wygrywa zwykłe konto. Skan + bisekcja na pierwszej zmianie znaku.
    """
    r_prev = 0.0
    f_prev = przewaga_oki_akum(r_prev, lata, t)
    r = krok
    while r <= r_max + 1e-12:
        f = przewaga_oki_akum(r, lata, t)
        if f_prev < 0 <= f:
            lo, hi = r_prev, r
            for _ in range(80):
                mid = (lo + hi) / 2
                if przewaga_oki_akum(mid, lata, t) >= 0:
                    hi = mid
                else:
                    lo = mid
            return hi
        r_prev, f_prev = r, f
        r += krok
    return None


def horyzont_przelamania(r: float, t: float = STAWKA_2027, max_lat: int = 100):
    """Pierwszy rok, w którym ETF akumulujący na zwykłym koncie zaczyna bić nadwyżkę na OKI (None = nigdy do max_lat)."""
    for n in range(1, max_lat + 1):
        if przewaga_oki_akum(r, n, t) < 0:
            return n
    return None


def koszt_roku_straty(wartosc_pocz: float, spadek: float, t: float = STAWKA_2027, grupa: str = "inw") -> dict:
    """Rok ze stratą: podatek OKI od średniej ponad limit vs 0 zł Belki na zwykłym koncie."""
    srednia = wartosc_pocz * wsp_sredniej(spadek, "etf")
    wolne = {"oszcz": LIMIT_OSZCZ, "inw": LIMIT_LACZNY, "niekwal": 0.0}[grupa]
    pod = t * max(srednia - wolne, 0.0)
    return {"srednia": srednia, "strata": -wartosc_pocz * spadek, "podatek_oki": pod, "podatek_zwykle": 0.0}


# ================================================================ profile: kolejność kont
def ikze_wynik(wplata: float, r: float, lata: int, pit: float) -> float:
    """IKZE: wpłata raz w 2027; wypłata po 65 r.ż. z 10% podatku; zwrot PIT (pit·wpłata) po roku na zwykłe konto."""
    if wplata <= 0:
        return 0.0
    ikze = wplata * (1.0 + r) ** lata * (1.0 - IKZE_PODATEK_WYPLATY)
    zwrot = zwykle_konto_akum(pit * wplata, r, max(lata - 1, 0)) if lata >= 1 else 0.0
    return ikze + zwrot


def strategia(kapital: float, r: float, lata: int, kolejnosc: tuple, pit: float = PIT_PROG_1,
              stawki_lat=None) -> dict:
    """Kapitał rozlany kaskadą po kontach w podanej kolejności. Konta: "ikze", "ike", "oki", "oki_calosc", "zwykle".

    "oki": do 100 000 zł (aktywa kwalifikowane, grupa inw); "oki_calosc": cała reszta na OKI, nadwyżka opodatkowana.
    IKE i IKZE zakładają wypłatę po spełnieniu warunków wieku na końcu horyzontu (ZAŁOŻENIE).
    """
    if stawki_lat is None:
        stawki_lat = stawki(lata)
    reszta = kapital
    czesci = {}
    wplata_ikze = wplata_oki = 0.0
    for konto in kolejnosc:
        if reszta <= 0:
            break
        if konto == "ikze":
            x = min(reszta, LIMIT_IKZE_2027)
            wplata_ikze = x
            czesci["ikze"] = ikze_wynik(x, r, lata, pit)
        elif konto == "ike":
            x = min(reszta, LIMIT_IKE_2027)
            czesci["ike"] = x * (1.0 + r) ** lata
        elif konto == "oki":
            x = min(reszta, LIMIT_LACZNY)
            wplata_oki = x
            czesci["oki"] = oki_konto(x, r, lata, "inw", stawki_lat)["wartosc_koncowa"]
        elif konto == "oki_calosc":
            x = reszta
            wplata_oki = x
            czesci["oki"] = oki_konto(x, r, lata, "inw", stawki_lat)["wartosc_koncowa"]
        elif konto == "zwykle":
            x = reszta
            czesci["zwykle"] = zwykle_konto_akum(x, r, lata)
        else:
            raise ValueError(konto)
        reszta -= x
    # Zwrot PIT z IKZE: gdy na OKI zostało miejsce w limicie (wpłata OKI · (1+r)^lata + zwrot ≤ 100 000),
    # zwrot idzie na OKI bez podatku; inaczej zostaje na zwykłym koncie (tak liczy ikze_wynik).
    if wplata_ikze and lata >= 1 and any(k.startswith("oki") for k in kolejnosc):
        zwrot = pit * wplata_ikze
        if wplata_oki * (1.0 + r) ** lata + zwrot * (1.0 + r) ** (lata - 1) <= LIMIT_LACZNY:
            czesci["ikze"] += zwrot * (1.0 + r) ** (lata - 1) - zwykle_konto_akum(zwrot, r, lata - 1)
    return {"czesci": czesci, "razem": sum(czesci.values())}


STRATEGIE = {
    "tylko zwykłe konto": ("zwykle",),
    "OKI do 100 tys. → zwykłe": ("oki", "zwykle"),
    "wszystko na OKI": ("oki_calosc",),
    "IKZE → IKE → OKI → zwykłe": ("ikze", "ike", "oki", "zwykle"),
    "IKZE → IKE → wszystko na OKI": ("ikze", "ike", "oki_calosc"),
}


# ================================================================ ucieczka z nadwyżką
def ucieczka_z_nadwyzka(kapital: float = 100_000.0, r: float = 0.08, lata: int = 10, stawki_lat=None) -> dict:
    """100 tys. na OKI rośnie po r. A: trzymam całość. B: co roku przycinam do 100 000/k(r) i nadwyżkę daję na
    zwykłe konto (ETF akum., Belka na końcu). C: nadwyżkę na IKE (mieści się w rocznym limicie; wypłata po 60 r.ż.)."""
    if stawki_lat is None:
        stawki_lat = stawki(lata)
    a = oki_konto(kapital, r, lata, "inw", stawki_lat)
    cel = LIMIT_LACZNY / wsp_sredniej(r, "etf")
    b = oki_konto(kapital, r, lata, "inw", stawki_lat, cel_przyciecia=cel)
    zwykle = ike = 0.0
    for rok, w in enumerate(b["wyplaty_przyciecia"]):
        n = lata - 1 - rok  # wypłata na koniec roku `rok`, rośnie przez resztę lat
        zwykle += zwykle_konto_akum(w, r, n)
        if w > LIMIT_IKE_2027:
            raise ValueError("nadwyżka roczna większa niż limit IKE")
        ike += w * (1.0 + r) ** n
    return {
        "A_trzymam_na_OKI": a["wartosc_koncowa"], "A_suma_podatku": sum(a["podatki"]),
        "B_przycinam_na_zwykle": b["wartosc_koncowa"] + zwykle, "B_suma_podatku_oki": sum(b["podatki"]),
        "C_przycinam_na_IKE": b["wartosc_koncowa"] + ike, "cel_przyciecia": cel,
    }


def wplata_w_polowie_roku(kwota: float = 200_000.0, dzien_wplaty: int = 183) -> dict:
    """Wpłata w trakcie roku, wartość stała: średnia i podatek 2027 (dzielnik 365, potwierdzony) i, dla porównania,
    przy odrzuconym czytaniu art. 23 ust. 2 (dni posiadania)."""
    dni = DNI_ROKU - dzien_wplaty + 1
    wyceny = [kwota] * dni
    wplaty = [kwota] + [0.0] * (dni - 1)
    s365 = srednia_wartosc(wyceny, wplaty)
    sdni = srednia_wartosc(wyceny, wplaty, dzielnik=dni)  # wpłaty bez wypłat tego dnia: art. 23 ust. 4 dolicza 0
    return {"dni_posiadania": dni, "srednia_365": s365, "podatek_365": podatek_oki({"inw": s365})["podatek"],
            "srednia_dni_posiadania": sdni, "podatek_dni_posiadania": podatek_oki({"inw": sdni})["podatek"]}

