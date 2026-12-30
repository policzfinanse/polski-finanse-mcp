# finanse-pl-2027: przykłady i źródła

Przykłady policzone narzędziami `finanse-pl-mcp` 0.2.0 (18.12.2026) i, w sekcjach v1.1–v1.4, wersją 2.0.0 (21.12.2026). Stałe stopy zwrotu to założenia porównania,
nie prognozy.

## Przykłady

**Podatek OKI 2027.** Średnie: 30 000 zł w koszyku z limitem 25 tys. zł, 90 000 zł w koszyku z limitem 100 tys. zł, 40 000 zł w ETF zagranicznym.
Zwolnione 25 000 + 75 000 = 100 000 zł. Podstawa 60 000 zł. Podatek 2027: **510 zł** (0,85%); 2028+ przy 0,71%: 426 zł.

**Rok ze stratą.** 100 000 zł w ETF zagranicznym (bez zwolnienia), −15% w roku: średnia 92 297 zł, podatek **785 zł**;
na zwykłym koncie 0 zł Belki.

**Wpłata w połowie roku.** 200 000 zł wpłacone 2.07.2027 do koszyka z limitem 100 tys. zł, wartość stała: średnia
183 × 200 000 / 365 = 100 274 zł, podatek ok. **2 zł** (dzielnik 365, art. 23 ust. 2).

**Kolejność kont.** 200 000 zł, PIT 32%, 8% rocznie, stawka 0,85% stale: po 10 latach wszystko na OKI 409 541 zł,
IKZE → IKE → OKI → zwykłe 418 198 zł (+8 656 zł); po 20 latach 826 248 zł vs 865 207 zł (+38 959 zł).

**Nadpłata kredytu.** 400 000 zł, 6,5%, 25 lat, +1 000 zł/mies.: okres krótszy o 136 miesięcy, odsetki niższe
o 206 987 zł (przy niższej racie: o 140 663 zł). Przy ETF 8% i Belce przy sprzedaży majątek po 25 latach:
nadpłata, potem ETF 764 039 zł vs rata i ETF 827 331 zł. Próg ze wzoru 6,5% / 0,81 = 8,02%; dla Belki na końcu
(liczony numerycznie) 7,14%.

**Koszt funduszu z KID.** Opłaty bieżące 1,95% + transakcje 0,12%, wejście 4%, 8% brutto, 50 000 zł raz:
po 10 latach fundusz zjada **23 124 zł** względem ETF 0,07%, po 20 latach **82 565 zł**.

**Rebalancing dopłatą.** VWCE 70 000 zł (cel 60%), EDO 20 000 zł (30%), BETA ETF TBSP 10 000 zł (10%),
dopłata 5 000 zł: całość w EDO; największe odchylenie spada z 10 do 6,67 pp, nic nie sprzedajesz.

## Źródła (odczyt 17–18.12.2026)

- Ustawa o osobistych kontach inwestycyjnych, Dz.U. 2026 poz. 1098: https://eli.gov.pl/api/acts/DU/2026/1098/text/T/D20261098L.pdf
- Stopa referencyjna NBP 3,75% (NBP, od 5.03.2026): https://static.nbp.pl/dane/stopy/stopy_procentowe.xml
- Limit IKE 2027: M.P. 2026 poz. 1081; limit IKZE 2027: M.P. 2026 poz. 1062 (https://api.sejm.gov.pl/eli/acts/MP/2026/1062/text.pdf)
- Oferta obligacji MF na styczeń 2027 (listy emisyjne nr 144–151/2026, odczyt 30.12.2026): https://www.gov.pl/web/finanse/obligacje-detaliczne1
- AgioFunds TFI, dokumenty BETA ETF: https://agiofunds.pl/dokumenty/dokumenty-beta-etf/
- Format KID: rozporządzenie delegowane Komisji (UE) 2017/653
- Zaokrąglenie podatku do pełnych złotych: Ordynacja podatkowa, art. 63 § 1 (reguła ogólna)

## Czego nie wiadomo (stan 18.12.2026)

- Stopa NBP z 31.10.2027, więc stawka OKI na 2028.
- Kto płaci odsetki przy błędzie wyceny banku; podatek od spadków z OKI; OKI a wspólność majątkowa.
- Cenniki OKI większości banków i domów maklerskich (pełna tabela tylko BM ING, od 1.01.2027).
- Jak instytucje zaklasyfikują fundusze BETA lewarowane i krótkie w dniach 1.01–ok. 16.02.2027.

## Przykłady v0.2 (narzędzia 8–10)

**Zerwanie EDO.** 200 szt., 30 mies. od zakupu, lata 7,25% / 6,25% / 5,00%, marża 1,25 pp, opłata 2 zł, inflacja 3%:
wartość przed opłatą 23 360,39 zł, opłaty 400 zł, Belka 562,47 zł, na nową EDO 22 397,92 zł (223 szt. + 97,92 zł).
Po 90 miesiącach na gotówkę: trzymanie 29 739,58 zł, zamiana 29 931,73 zł; break-even: 54. miesiąc.

**Emerytura.** 5 000 zł na rękę, ZUS 2 000 zł, 4%, IKE, start 50 000 zł, 2 000 zł/mies., 5% realnie: kapitał
900 000 zł, cel za 233 miesiące (19,4 roku). SAFEMAX (USA 1928–2025): 3,52% / 3,99% / 4,20% / 4,23% dla
100/0, 80/20, 60/40, 50/50.

**PPK.** 7 575 zł brutto, 20 lat, 5%, opłata 0,5%, PIT 12%: wpłaty pracownika 36 360 zł, pracodawcy 27 270 zł,
państwa 4 810 zł (250 + 19 × 240; dopłata za 20. rok wpływa po horyzoncie), PIT 3 272,40 zł. Do ręki: do 60. r.ż.
109 330,53 zł; zwrot przed 60. 82 231,24 zł (ZUS 13 059,37 zł, Fundusz Pracy 7 757,67 zł, Belka 6 282,25 zł);
wypisanie i ETF 0,1% na zwykłym koncie 61 187,01 zł.

Źródła v0.2: ustawa o PPK, Dz.U. 2026 poz. 192 (https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf, art. 26, 27,
31, 32, 49, 99, 105, odczyt 18.12.2026); minimalne wynagrodzenie 2027: Dz.U. 2026 poz. 1213; obligacjeskarbowe.pl
(strona EDO: przykład 101,75 zł i cena zamiany 99,90 zł, odczyt 18.12.2026); Damodaran histretSP (1928–2025) i BLS
CUUR0000SA0.

## Przykłady v1.1 (narzędzia 11–12)

**Refinansowanie.** 400 000 zł, 20 lat, 7,02% → 6,02% (stopy przykładowe),
umowa starsza niż 36 mies.: rata 3 106,00 → 2 870,34 zł (−235,66 zł), koszty 2 019 zł (300 zł sąd, 19 zł PCC,
700 zł wycena, 1 000 zł pomost), zwrot w **9. miesiącu**, do końca kredytu **54 539 zł**. Umowa młodsza niż 36 mies.:
rekompensata min(28 080 zł, 12 000 zł) = 12 000 zł, koszty 14 019 zł, zwrot w 60. miesiącu. Prowizja 1%: 26. miesiąc.

**PPK: zwrot przed 60.** Mediana płac GUS 7 574,76 zł, 84 miesiące (XII 2019 – XI 2026): bez PPK w kieszeni
13 871 zł (wpłaty 2% + PIT 12% od wpłat pracodawcy). Przy koszykach z badania 02 (20 625 / 15 469 / 2 807 zł) zwrot
daje 29 164 zł do ręki (4 641 zł do ZUS, 2 807 zł do Funduszu Pracy, Belka 2 289 zł), czyli o 15 293 zł więcej niż
wypisanie.

Źródła v1.1: ustawa o kredycie hipotecznym, Dz.U. 2017 poz. 819, art. 40 (tekst jednolity Dz.U. 2025 poz. 720, odczyt 23.12.2026); ustawa
o kosztach sądowych w sprawach cywilnych (wpis 200 zł, wykreślenie 100 zł) i ustawa o PCC (19 zł), stawki
powszechnie znane, tekstów nie otwierałem.

## Przykłady v1.2 (narzędzia 13–15)

**800+ do 18 lat (od dziś, 2027–2044).** 800 zł/mies., inflacja 2,5%, ROD 5,60% / ROS 5,00% w 1. roku (oferta MF
XII 2026), ETF 80/20 realnie 5,38% (nominalnie 8,01%): konto 172 800 zł, ROD 253 130 zł, ROS 243 177 zł, ETF po
Belce 336 973 zł; wobec wpłat w cenach 2044: −20,7% / +16,2% / +11,6% / +54,7%.

**Koszt czekania.** Realnie 5,38%, cel 60 lat, 1 000 zł/mies.: zwłoka 1 / 3 / 5 lat od 30. r.ż. = 1 069 / 1 225 /
1 410 zł; od 40. r.ż. = 1 085 / 1 289 / 1 550 zł; od 50. r.ż. = 1 143 / 1 554 / 2 300 zł.

**Auto (przykład, liczby aut wymyślone).** Nowe 120 000 zł (−20% w 1. roku, −11%/rok), 5-letnie 66 000 zł (−9%/rok), 15 000 km, spalanie 6,5 / 7,0 l,
OC+AC 3 200 / 2 200 zł, serwis 1 500 / 3 000 zł, Pb95 5,82 zł: koszty roczne 10 374,50 / 11 311,00 zł, TCO 10 lat
190 111 / 153 409 zł, przewaga używanego z inwestowaniem 70 629 zł (bez inwestowania 36 702 zł).

Źródła v1.2: karty badań PLN 2027 nr 07, 08, 10 (18.12.2026); oferta MF ROD1238 / ROS1232 (obligacjeskarbowe.pl,
odczyt 18.12.2026); Komisja Europejska, Weekly Oil Bulletin (Pb95 14.12.2026); portfel 80/20 2002–2025 (Damodaran, NBP, GUS CPI).

## Przykłady v1.3 (narzędzia 16–17)

**FIFO w USD.** Kupno 10 VWRA po 100 USD (kurs NBP D−1 4,00, prowizja 1 USD) = 4 004 zł kosztu; sprzedaż po 120 USD
(kurs 3,80, prowizja 1 USD): przychód 4 560 zł, koszty 4 007,80 zł, dochód 552,20 zł, podatek **105 zł**.
Częściowa sprzedaż: 10 szt. po 100 zł i 10 po 150 zł, sprzedaż 15 po 200 zł → koszt 10 × 100 + 5 × 150 = 1 750 zł.

**Strata.** Dochód 10 000 zł, strata z 2024 r. 8 000 zł → odliczasz 4 000 zł (50%), podatek 1 140 zł.

**Dywidenda ETF irlandzkiego.** 250 € × 4,25 = 1 062,50 zł, bez podatku u źródła: dopłata 201,88 zł → **202 zł**.

Źródła v1.3: ustawa o PIT (art. 9 ust. 3, 11a, 22 ust. 1, 24 ust. 10, 30a ust. 1 pkt 4, ust. 3, 9, 11, 30b);
tekst: https://api.sejm.gov.pl/eli/acts/DU/2026/592/text.pdf; umowa Polska-USA z 8.10.1974, art. 11 ust. 2 (15%):
https://api.sejm.gov.pl/eli/acts/DU/1976/178/text.pdf; odczyt 23.12.2026.

**WHT od dywidend: dwa warianty, oba jawne (stan 21.12.2026).** Interpretacja nie jest jednoznaczna, więc narzędzie
`dywidenda_zagraniczna_wht_pl` nie wybiera za użytkownika:
- `limit_odliczenia="upo"` (domyślnie): odliczenie najwyżej do stawki z umowy (USA 15%). Tak czytają art. 30a ust. 9
  organy podatkowe (Dyrektor KIS w interpretacjach indywidualnych). Numeru konkretnej interpretacji nie zweryfikowałem,
  więc go tu nie podaję; interpretacje MF/KIS: wyszukiwarka eureka.mf.gov.pl.
- `limit_odliczenia="19"`: odliczenie do 19% bez limitu umowy. Wyrok NSA z 28.02.2023, sygn. II FSK 1171/22
  (wcześniej WSA w Gliwicach, I SA/Gl 24/22): szukaj po sygnaturze w https://orzeczenia.nsa.gov.pl. Samego tekstu
  wyroku nie sprawdziliśmy (serwis nie odpowiadał 23.12.2026), więc mów o nim ostrożnie.
- Przykład USA bez W-8BEN (30% u źródła): wariant „upo” = dopłata 4% w Polsce i 15 pkt proc. do odzyskania w USA;
  wariant „19” = dopłata 0% i 11 pkt proc. do odzyskania w USA (wynik narzędzia, brutto 100). Wybór wariantu to decyzja podatnika i jego doradcy.

Kalkulator w przeglądarce: https://policzfinanse.pl/pit-38-etf-fifo-dywidendy (adres z `kalkulatory/public/sitemap.xml`,
ten sam co `PORTAL` + `SCIEZKI_PORTALU` w `narzedzia.py`; stan 21.12.2026).

## Przykłady v1.4 (narzędzia 18–19)

**4/5 etatu.** 7 575 / 8 000 / 15 000 zł brutto: różnica netto 1 033 / 1 091 / 1 527 zł/mies., za piątek 238 / 252 /
352 zł, ETF po 20 latach 438 969 / 463 612 / 649 204 zł, emerytura −319 / −337 / −631 zł (waloryzacja 0%),
kapitał 4%: 309 819 / 327 212 / 458 200 zł.

**TER** (1 000 zł/mies., 8%): 10 lat 161 909 vs 180 564 zł (wpłacone 120 000 zł), 20 lat 447 516 vs 567 669 zł,
30 lat 951 327 vs 1 397 567 zł. **Acc vs Dist**, dywidenda 2%: +682 / +8 349 / +44 001 zł; 4%: +1 328 / +16 075 /
+83 726 zł po 10 / 20 / 30 latach.

Źródła v1.4: karta badań 06 (18.12.2026; składki 2026, GUS tablica trwania życia 2026/27, M.P. 2026 poz. 319); własny model kosztów ETF (18.12.2026).
