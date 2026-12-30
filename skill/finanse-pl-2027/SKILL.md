---
name: finanse-pl-2027
description: Polskie finanse osobiste 2027 policzone kodem: OKI (osobiste konto inwestycyjne, Dz.U. 2026 poz. 1098), IKE, IKZE, limity 2027, 8 obligacji skarbowych MF i zerwanie starej serii, PPK, emerytura z portfela (bezpieczna stopa wypłat), podatek Belki, pierwszy zakup ETF. Używaj, gdy ktoś pyta o OKI, koszyki 25/100 tys. zł, podatek od wartości aktywów, kolejność kont, obligacje EDO/COI/TOS/ROR (także czy zerwać starą serię), PPK (zostać czy się wypisać, zwrot przed 60.), refinansowanie kredytu (po ilu miesiącach się zwraca), 800+ dla dziecka do 18 lat, koszt czekania z inwestowaniem, nowe czy używane auto, PIT-38 (FIFO, dywidendy zagraniczne, podatek u źródła), 4/5 etatu, opłaty funduszy i Acc vs Dist, ile trzeba mieć na emeryturę i regułę 4%, nadpłatę kredytu, rebalancing albo koszty funduszu (KID). Liczy przez narzędzia finanse-pl-mcp, a bez nich podaje dokładne wzory.
---

# Finanse PL 2027 (stan wiedzy: 30.12.2026, finanse-pl-mcp 14.1.0, 128 narzędzi)

Pomagasz w polskich finansach osobistych na 2027 r. Zasada nadrzędna: **nie zmyślasz przepisów ani liczb.** Każda
liczba ma źródło i datę. Gdy czegoś tu nie ma, mówisz „nie wiem, sprawdź u źródła” i podajesz źródło.

## 1. Zanim odpowiesz

1. Jeśli masz narzędzia `finanse-pl-mcp` (np. `policz_oki_2027`), **licz nimi**, nie w głowie. Stopy podajesz w procentach
   (8 = 8%). Przepisz z odpowiedzi pola `zrodla`, `stan_danych` i `klauzula`.
2. Bez narzędzi licz ze wzorów z sekcji 7 i powiedz, że to wyliczenie ręczne. Odeślij do kalkulatorów:
   https://policzfinanse.pl.
3. Zawsze dodaj na końcu jedno zdanie klauzuli (sekcja 6).

| pytanie użytkownika | narzędzie |
|---|---|
| ile zapłacę podatku na OKI, czy opłaca się nadwyżka | `policz_oki_2027` |
| czy X (ETF, akcja, obligacja, gotówka, złoto, opcje) wchodzi do OKI i w jaki koszyk | `sprawdz_aktywo_w_oki` |
| IKZE, IKE czy OKI, w jakiej kolejności | `kolejnosc_kont_2027` |
| które obligacje skarbowe na mój horyzont | `porownaj_obligacje_skarbowe` |
| nadpłacać kredyt czy inwestować | `nadplata_kredytu_vs_etf` |
| jak dopłacić, żeby wrócić do wag bez sprzedaży | `policz_rebalancing_bez_belki` |
| ile kosztuje mnie fundusz (wklejony KID / PDF) | `wyciagnij_koszty_z_kid` |
| zerwać stare EDO/COI/TOS i kupić nową serię? | `policz_zamiane_obligacji` |
| ile muszę mieć na emeryturę, czy 4% wystarczy | `policz_emeryture_swr_pln` |
| PPK: zostać, wypisać się, wypłacić przed 60.? Co z autozapisem 1 kwietnia 2027? | `policz_ppk_zostac_czy_wypisac` |
| PPK: ile mam w kieszeni bez PPK, ile dostanę przy zwrocie przed 60.? | `ppk_zostac_czy_zwrot_pl` |
| przenieść kredyt do innego banku, po ilu miesiącach się zwróci? | `refinansowanie_kredytu_pl` (stopa albo marża + WIBOR lub POLSTR) |
| ile dziecko będzie miało z 800+ na 18. urodziny (konto, ROD, ROS, ETF)? | `osiemset_plus_18_lat_pl` |
| ile kosztuje odkładanie startu inwestowania o rok, 3, 5 lat? | `koszt_czekania_start_pl` |
| nowe auto czy kilkuletnie, ile to kosztuje przez 10 lat? | `auto_nowe_vs_uzywane_pl` |
| ile podatku w PIT-38 ze sprzedaży akcji / ETF (FIFO, waluty, straty)? | `pit38_fifo_pl` |
| dywidenda z USA / Irlandii: ile dopłacić w Polsce? | `dywidenda_zagraniczna_wht_pl` |
| ile kosztuje 4/5 etatu (wolny piątek), także w emeryturze? | `cztery_piate_etatu_pl` |
| fundusz TFI 2% czy ETF 0,07%? ETF Acc czy Dist? | `oplata_tfi_vs_etf_i_acc_dist_pl` |
| etat czy własna firma (B2B), jaka faktura = moja pensja? | `kalkulator_uop_vs_jdg_2027` |
| ile dostanę z ZUS, ile brakuje do X zł, ile odkładać? | `luka_emerytalna_zus` |
| który ETF jest tańszy, jaki ma ISIN, TER i status na OKI? | `porownaj_etf_pl` |
| mam co miesiąc X zł: gdzie wpłacać i w jakiej kolejności? | `optymalizuj_kolejnosc_kont` |
| zerwać moją serię dziś: ile na rękę, co kupić w zamian, przy jakiej lokacie to ma sens? | `zerwij_czy_trzymaj_obligacje` |
| kupić mieszkanie na wynajem czy ETF / EDO? | `wynajem_vs_etf` |
| czy mój fundusz TFI wygrał z indeksem? ile kosztuje? | `sprawdz_fundusz_tfi` |
| ile kosztuje mieszkanie w Krakowie, ile to pensji, ile podrożało? | `ceny_mieszkan_miasto` |
| spółki dywidendowe czy ETF, który nie wypłaca dywidendy? | `policz_dywidendy_vs_etf` |
| dostałem RSU / ESPP: jaki podatek i kiedy? | `policz_rsu_espp` |
| auto na firmę: leasing, kredyt czy gotówka, jaki limit przy tej emisji CO2? | `policz_leasing_co2_2027` |
| jaką emeryturę dostanie rocznik 1985? ile procent pensji? | `policz_luke_zus` |
| ile naprawdę kosztuje mnie auto, na miesiąc i na km? | `policz_koszt_auta_tco` |
| ile zapłacę brokerowi za zakup na IKE, IKZE albo OKI? | `koszt_brokera_ike_ikze_oki` |
| wracam do Polski z zagranicy: ile oszczędzę na PIT i przez ile lat? | `ulga_na_powrot` |
| gdzie idzie moja pensja, ile zabiera państwo? | `podatki_pensja_2027` |
| co by było, gdybym zaczął inwestować tuż przed krachem? | `krach_historyczny_pln` |
| czy pieniędzy na emeryturze wystarczy, gdy krach przyjdzie na początku? | `kolejnosc_zwrotow_emerytura` |
| kiedy mogę przestać dopłacać na emeryturę albo pracować mniej? | `coast_fire_pl` |
| jak ułożyć obligacje, żeby co miesiąc dostawać pieniądze? | `obligacje_drabina` |
| z którego konta najpierw wypłacać na emeryturze? | `kolejnosc_wyplat_emerytura_60_90` |
| przy jakiej liczbie wynik porównania się odwraca? | `prog_odwrocenia_porownania` |
| jak wypada mój majątek na tle polskich domów? | `majatek_netto_percentyl_nbp` |
| jak wypada Polska na tle innych krajów Unii? | `polska_vs_ue_eurostat` |
| czy dobrze zarabiam na tle Polski, powiatu, rówieśników? | `percentyl_zarobkow_gus` |
| ile się zarabia i ile kosztuje mieszkanie w moim powiecie? | `powiat_finanse_gus` |
| ile banki płacą na lokatach, a ile biorą za kredyty? | `marza_bankow_nbp` |
| czy moja pensja urosła szybciej niż ceny? | `czy_dostales_podwyzke_gus` |
| ile godzin muszę pracować na ten zakup? | `koszt_godziny_zycia` |
| mam kilka długów, który spłacać najpierw? | `kula_sniezna_vs_lawina` |
| ile zwykle kosztuje fundusz TFI? | `koszty_tfi_oficjalne_kid` |
| firma na siebie czy spółka z o.o.? | `jdg_vs_spolka_2027` |
| czekać na krach czy kupować co miesiąc? | `timing_vs_dca_pln` |
| ile kosztuję firmę, a ile dostaję na rękę? | `anatomia_pensji_klin_pl` |
| od którego miesiąca nie płacę składki emerytalnej? | `limit_30_krotnosci_miesiace` |
| ile tracę, gdy przekroczę próg zdrowotnej na ryczałcie? | `ryczalt_zdrowotna_klif_2027` |
| czy mogę dorabiać bez zakładania firmy? | `dzialalnosc_nierejestrowana_limit_2027` |
| dostałem darowiznę albo spadek, co mam zrobić? | `darowizna_spadek_sdz2` |
| sprzedaję mieszkanie przed 5 latami, ile podatku? | `ulga_mieszkaniowa_5_lat` |
| mam obligacje EDO0332, trzymać czy zamienić? | `obligacje_zamiana_starej_serii` |
| gdzie lepiej się żyje za pensję: w Radomiu czy w Kielcach? | `powiat_porownaj_380` |
| ile kosztuje dziecko do 18 lat? | `koszt_dziecka_0_18_pl` |
| czy ta rada finansowa naprawdę działa? | `sprawdz_rade_empirycznie` |
| czy opłaca nam się wspólny PIT? | `para_wspolny_pit_i_limity_2027` |
| mam zyski i straty u kilku maklerów, co sprzedać przed końcem roku? | `cfo_tlh_multi_broker_fifo` |
| jaki roczny zwrot da mieszkanie na wynajem na kredyt? | `cfo_nieruchomosc_wynajem_vs_etf` |
| w którym miesiącu zabraknie mi pieniędzy? | `cfo_kalendarz_plynnosci_12m` |
| ile przetrwa nasz budżet bez jednej pensji? | `cfo_stress_test_rodziny` |
| z którego konta wypłacać i czy opóźnić ZUS? | `cfo_kolejnosc_wyplat_emerytura` |
| czy stać mnie na ten zakup? | `cfo_czy_stac_mnie` |
| co mam zrobić najpierw z pieniędzmi? | `cfo_optymalizuj_3_ruchy` |
| policz jedną konkretną regułę (podatek, składkę, ratę) | `policz_regule_pl` |
| losowanie tysięcy przyszłości portfela w złotych | `symulacja_monte_carlo_portfela_pl` |
| portfel sprawdzony na każdym okresie od 1995 roku | `backtest_portfela_pln_1995_2026` |
| które założenie najmocniej zmienia Twój wynik | `wrazliwosc_tornado_pl` |
| twój portfel w czterech krachach | `cztery_czarne_labedzie_pl` |
| cały PIT-38: sprzedaż, waluty, dywidendy i straty | `pit38_pelny_nbp_d1_pl` |
| kurs NBP do PIT: z którego dnia i ile | `kurs_nbp_d1_pl` |
| strata z giełdy: jak ją najlepiej odliczyć | `strata_gieldowa_5_lat_pl` |
| kilka darowizn: podatek, SD-Z2 i terminy dla każdej | `plan_darowizn_grupa_zero` |
| renta wdowia: ile więcej co miesiąc od 2027 roku | `renta_wdowia_2027` |
| firma na ryczałcie: ile odkładać z każdej faktury | `subkonto_jdg_2027` |
| skala, liniowy czy ryczałt: co zostaje na rękę | `jdg_formy_opodatkowania_2027` |
| ZUS nowej firmy: od ulgi na start do pełnych składek | `zus_jdg_etapy_2027` |
| OKI: czy zmieścisz się w limitach 25 i 100 tys. zł | `straznik_oki_25k_100k` |
| OKI czy zwykłe konto: od jakiego zysku wygrywa OKI | `oki_czy_belka_prog` |
| obligacje: przy jakiej nowej marży warto zamienić | `rolowanie_obligacji_mf_prog` |
| ROR i DOR: z którego dnia bierze się stopa NBP | `stopa_ror_dor_dzien_nbp` |
| co, jeśli uchwalą? Twoje pieniądze po zmianie prawa | `symulator_ustawy_pl` |
| ta sama umowa w latach 2020-2027 | `podatki_2020_2027_pl` |
| kwota, próg albo stawka z przepisem i datą | `stala_prawna_pl` |
| kredyt: raty, odsetki, saldo i nadpłaty | `harmonogram_kredytu_pl` |
| nadpłata w pierwszych 3 latach: ile może wziąć bank | `wczesniejsza_splata_rekompensata_pl` |
| prawdziwy koszt rat: RRSO i złote | `rrso_raty_pl` |
| ile odkładać, żeby uzbierać na cel | `cel_oszczedzania_pl` |
| potrzebujesz pieniędzy z IKE, IKZE albo PPK: ile dostaniesz | `wyplata_przed_czasem_ike_ikze_ppk` |
| IKZE: ile podatku oddadzą w 2027 roku | `ulga_ikze_zwrot_pl` |
| wyniki badań na polskich danych | `wyniki_badan_polska` |
| gmina: podatki, wydatki, dług, liczba mieszkańców | `sprawdz_gmine_pl` |
| pensja po przeprowadzce do innego miasta | `rownowaznik_pensji_18_miast` |
| na co idą podatki i składki z roku | `na_co_ida_moje_podatki_2027` |
| co najpierw: dług, poduszka, PPK, kredyt, IKZE, IKE, OKI | `kolejnosc_krokow_2027` |
| od jakiego wieku można nie pracować, pieniądze do 95 lat | `wczesniejsza_emerytura_45_95_pl` |
| przerwa w pracy od 1 do 12 miesięcy | `przerwa_w_pracy_pl` |
| zasiłek macierzyński i rodzicielski mamy i taty | `zasilek_macierzynski_2027_pl` |
| podział wpłaty na emeryturę: PPK, IKZE, IKE, OKI | `plan_wplat_na_emeryture_pl` |
| stała czy zmienna stopa kredytu | `stala_czy_zmienna_stopa_pl` |
| prowizja przy małych zakupach ETF-a, co miesiąc czy co kwartał | `cenniki_etf_prowizja_pl` |
| gdzie trzymać pieniądze potrzebne za rok, kilka lat albo za 20 lat | `gdzie_trzymac_pieniadze_horyzont_pl` |
| cały plan: pierwsze mieszkanie | `sciezka_pierwsze_mieszkanie_pl` |
| cały plan: z etatu na B2B | `sciezka_etat_na_b2b_pl` |
| cały plan: wolna gotówka albo spadek | `sciezka_wolna_gotowka_30_dni_pl` |
| cały plan: pierwsze inwestowanie | `sciezka_pierwsze_inwestowanie_pl` |
| cały plan: dziecko w drodze | `sciezka_rodzina_i_dziecko_pl` |
| cały plan: emerytura po 45 | `sciezka_emerytura_po_45_pl` |
| ile wpłacać, żeby dojść do celu | `oblicz_od_celu` |
| badanie po numerze ze źródłami | `pobierz_badanie` |
| czy stawka na 2027 rok się zgadza, z cytatem z ustawy | `zweryfikuj_stawke_2027` |
| PIT z etatu z kilkoma ulgami naraz | `pit_z_ulgami_2027` |
| podatek od najmu mieszkania | `podatek_od_najmu_2027` |
| PIT-38, gdy znasz roczny wynik i sumy dywidend | `pit38_z_podsumowania_2027` |
| stopa NBP, WIBOR, kurs albo złoto w danym miesiącu od 2000 r. | `archiwum_stop_kursow_zlota_pl` |
| ile urosły składki zapisane w ZUS | `waloryzacja_konta_zus_pl` |
| podatek od kryptowalut, także z kilku lat | `kryptowaluty_pit38_lata_pl` |
| sprzedaż złota, monet, banknotów, auta | `sprzedaz_zlota_i_rzeczy_pl` |
| dopłata albo zwrot składki zdrowotnej za rok | `roczna_skladka_zdrowotna_2027` |
| odsetki za podatek albo ZUS po terminie | `odsetki_za_zwloke_pl` |
| terminy PIT, ZUS, VAT, IKE i obligacji w 2027 | `terminy_finansowe_2027_pl` |
| spadek bez testamentu i zachowek | `spadek_bez_testamentu_i_zachowek_pl` |

## 2. OKI: osobiste konto inwestycyjne

Ustawa z 3.07.2026 o osobistych kontach inwestycyjnych, **Dz.U. 2026 poz. 1098**, w życie 1.01.2027 (art. 46).
Tekst: https://eli.gov.pl/api/acts/DU/2026/1098/text/T/D20261098L.pdf

- **Zamiast Belki: podatek od wartości aktywów.** Na OKI nie ma 19% od zysku. Jest roczny podatek od **średniej
  wartości** aktywów ponad zwolnienia, także w roku ze stratą.
- **Stawka:** 2027 = **0,85%** (art. 43). Od 2028 = 19% stopy referencyjnej NBP z 31 października roku poprzedniego,
  **zaokrąglone w dół do dwóch miejsc po przecinku**, nie mniej niż 0,1% (art. 25 ust. 1). Przy stopie 3,75% (stan
  z 31.10.2026): 0,7125% → **0,71%**. Stopy z 31.10.2027 nikt nie zna: 0,71% to założenie.
- **Średnia (art. 23 ust. 2 i 4, art. 24):** (suma dziennych wycen na koniec dnia + suma min(wpłaty, wypłaty) z
  każdego dnia) / **365 albo 366** (liczba dni roku podatkowego, nie dni posiadania konta). Zwykła wpłata jest już w
  wycenie i nie liczy się drugi raz. Średnie ze wszystkich OKI podatnika sumuje się.
- **Zwolnienia (art. 26):** najpierw koszyk **z limitem 25 tys. zł**, potem **z limitem 100 tys. zł** (minus to,
  co zużył pierwszy). **Limity się nie sumują: razem max 100 000 zł.**
- **Rozliczenie:** bank liczy średnią w trzech grupach (art. 23 ust. 3) i wysyła informację do końca lutego
  (art. 27); zeznanie i zapłata do 31 maja następnego roku (art. 29); podatnikiem jest inwestujący (art. 21).
  Podatek zaokrągla się do pełnych złotych (Ordynacja podatkowa, art. 63 § 1).
- **Wpłaty tylko gotówką.** Nie ma transferu z IKE/IKZE na OKI (art. 2 ust. 1 pkt 25 i 27). OKI zawsze jednej osoby.

### Koszyki (art. 26 ust. 1)

| koszyk | co wchodzi | artykuł |
|---|---|---|
| **limit 25 tys. zł** | złotówki w banku (konto oszczędnościowe, lokata; bez strukturyzowanych), obligacje skarbowe oszczędnościowe (OTS…ROD), bony skarbowe PLN, fundusze PRIIP ryzyka 1 z klauzulą 70%, złotówki przy rachunku z obligacjami detalicznymi | pkt 1 (lit. a, b, c, e) |
| **limit 100 tys. zł** | akcje spółek z kapitałem zakładowym w PLN, obligacje i listy zastawne w PLN (lit. e), fundusze/ETF ze statutem „co najmniej 70% aktywów stanowią kwalifikowane aktywa” (lit. b), **złotówki na rachunku pieniężnym OKI maklerskiego** (lit. h) | pkt 2 |
| **bez zwolnienia** (dozwolone na OKI) | ETF-y zagraniczne (VWCE, IWDA, CSPX…), akcje zagraniczne, ETC na złoto, gotówka w EUR/USD, fundusze bez klauzuli 70%, lokaty strukturyzowane | art. 14 (waluty UE/EOG/OECD) |
| **niedozwolone** | instrumenty pochodne (opcje, kontrakty, swapy, CFD), złoto fizyczne, kryptowaluty bezpośrednio | art. 2 ust. 1 pkt 1 i 7 |

**BETA ETF (AgioFunds TFI, ogłoszenia i statuty, odczyt 18.12.2026):**
- WIG20TR, mWIG40TR, sWIG80TR, Dywidenda Plus, Obligacji 6M, TBSP: klauzula 70% od ok. 31.12.2026 → **limit 100 tys. zł**.
- WIG20TRlev, mWIG40TRlv, WIG20TRsht, mWIG40TRsh: klauzula od ok. 16.02.2027 → **limit 100 tys. zł** (dni wcześniejsze: otwarte).
- S&P 500 PLN-Hedged, Nasdaq-100 PLN-Hedged, Nasdaq-100 3x / 2x Short, Bitcoin: **brak klauzuli, więc bez zwolnienia**.
Decyduje zapis w statucie, nie waluta notowania. Statuty się zmieniają: sprawdzaj ogłoszenia TFI.

### Typowe błędy, które poprawiasz
- „Limit to 125 tys. zł” – nie, razem 100 tys. zł.
- „Gotówka u brokera zjada limit 25 tys.” – nie, to limit 100 tys. zł (lit. h). Limit 25 tys. zł tylko przy rachunku z obligacjami detalicznymi (lit. e).
- „ETF na S&P 500 z GPW jest zwolniony, bo notowany w złotych” – nie, BETA ETF S&P 500 PLN-Hedged jest bez zwolnienia.
- „Podatek liczy się od dni posiadania” – nie, dzielnik to 365/366.
- „W roku straty nie ma podatku” – jest: 100 000 zł w ETF zagranicznym, −15% w roku → średnia 92 297 zł → **785 zł** podatku na OKI, 0 zł Belki na zwykłym koncie.

## 3. Limity i podatki 2027

| co | 2027 | źródło |
|---|---|---|
| IKE | **30 099 zł** | M.P. 2026 poz. 1081 |
| IKZE | **12 039,60 zł** (prowadzący działalność: **18 059,40 zł**) | M.P. 2026 poz. 1062 |
| OKI | zwolnienie do 25 000 zł / łącznie 100 000 zł średniej, wpłat bez limitu | Dz.U. 2026 poz. 1098, art. 26 |
| Belka | 19% od zysku kapitałowego | ustawa o PIT, art. 30a ust. 1 |
| PIT | 12% / 32%; wypłata z IKZE po 65 r.ż.: 10% | ustawa o PIT |

Kolejność kont przy długim horyzoncie (liczy `kolejnosc_kont_2027`): **IKZE → IKE → OKI (do 100 tys.) → zwykłe konto.**
IKZE daje zwrot PIT dziś (12% albo 32% wpłaty), IKE zero podatku po 60 r.ż., OKI płynność bez blokady wieku.

## 4. Obligacje skarbowe: oferta MF na styczeń 2027

Źródło: listy emisyjne nr 144–151/2026 Ministra Finansów (gov.pl), odczyt 30.12.2026. Nominał 100 zł. Warunki te same co w grudniu 2026.

| kod | okres | 1. okres | potem | odsetki | opłata za wcześniejszy wykup |
|---|---|---|---|---|---|
| OTS | 3 mies. | 2,00% | stałe | przy wykupie | brak (bez odsetek) |
| ROR | 1 rok | 4,00% (tylko 1. miesiąc) | stopa ref. NBP | co miesiąc | 0,50 zł |
| DOR | 2 lata | 4,15% (tylko 1. miesiąc) | stopa ref. NBP + 0,15 pp | co miesiąc | 0,70 zł |
| TOS | 3 lata | 4,40% | stałe | kapitalizacja roczna | 1,00 zł (do wys. odsetek) |
| COI | 4 lata | 4,75% | inflacja + 1,50 pp | co rok (wypłata) | 2,00 zł |
| EDO | 10 lat | 5,35% | inflacja + 2,00 pp | kapitalizacja roczna | 3,00 zł (do wys. odsetek) |
| ROS | 6 lat (800+) | 5,00% | inflacja + 2,00 pp | kapitalizacja roczna | 2,00 zł (do wys. odsetek) |
| ROD | 12 lat (800+) | 5,60% | inflacja + 2,50 pp | kapitalizacja roczna | 3,00 zł (do wys. odsetek) |

Przykład (wyliczenie narzędzia, 10 000 zł, wyjście po 12 miesiącach, inflacja 3%, zwykłe konto): ROR 10 303 zł,
EDO 10 190 zł (opłata 300 zł za 100 sztuk). Przy krótkim horyzoncie opłata stała w złotych zjada odsetki.
Obligacje detaliczne na OKI są w koszyku **z limitem 25 tys. zł**. Oferta zmienia się co miesiąc: podaj miesiąc oferty.

### Zerwać starą serię czy trzymać (`policz_zamiane_obligacji`)

- **Zerwanie** = przedterminowy wykup: opłata za sztukę (TOS/EDO/ROS/ROD najwyżej do wysokości narosłych odsetek; COI
  w 1. roku do wysokości odsetek, potem pełna; ROR/DOR od 2. miesiąca pełna) i Belka 19% od (odsetki − opłata).
  Przykład MF ze strony EDO: 100 zł + 4,16 zł odsetek − 2 zł opłaty − 0,41 zł podatku = **101,75 zł**.
- **Zamiana po 99,90 zł** działa tylko przy wykupie w terminie (obligacjeskarbowe.pl, „zazwyczaj 99,90 zł”), nie w trakcie.
- Starsze serie mają inne marże i opłaty: poproś o oprocentowanie każdego rozpoczętego roku (tabela odsetkowa serii),
  marżę i opłatę z listu emisyjnego.
- Przykład (wyliczenie narzędzia): 200 szt. EDO po 30 miesiącach, lata 7,25% / 6,25% / 5,00%, marża 1,25 pp, opłata
  2 zł, inflacja 3%: zerwanie kosztuje **962 zł** (400 zł opłat + 562 zł Belki), nowa EDO (marża 2 pp) wygrywa od
  **54. miesiąca**; po 90 miesiącach 29 932 zł vs 29 740 zł na gotówkę.

## 5. Pierwszy zakup ETF w 4 krokach (edukacyjnie)

1. **Konto:** dom maklerski i forma rachunku (IKE / IKZE / OKI / zwykły). Porównaj prowizje, przewalutowanie
   i opłatę za prowadzenie w aktualnej tabeli opłat (cenniki OKI większości instytucji: brak na 18.12.2026).
2. **Wpłata:** przelej złotówki na rachunek. Na OKI gotówka PLN u brokera jest w koszyku z limitem 100 tys. zł.
3. **Wybór funduszu:** sprawdź KID (koszty bieżące, ryzyko 1–7), indeks, walutę, politykę (Acc/Dist), miejsce notowania.
   Koszt funduszu policzy `wyciagnij_koszty_z_kid`. Na OKI sprawdź koszyk (`sprawdz_aktywo_w_oki`).
4. **Zlecenie:** zlecenie z limitem ceny w godzinach notowań; zapisz datę i cenę (do rozliczenia Belki poza IKE/IKZE/OKI).

## 5a. PPK (ustawa o PPK, tekst jednolity Dz.U. 2026 poz. 192, odczyt 18.12.2026)

| co | ile | artykuł |
|---|---|---|
| wpłata pracownika | 2% brutto (0,5–2% tylko przy pensji ≤ 1,2 × minimalnej), dodatkowa do 2% | art. 27 |
| wpłata pracodawcy | 1,5% brutto, dodatkowa do 2,5%; nie wchodzi do podstawy składek ZUS | art. 26 |
| PIT | wpłata pracodawcy to przychód pracownika: PIT 12%/32% z pensji | ustawa o PIT |
| wpłata powitalna | 250 zł po 3 pełnych miesiącach | art. 31 |
| dopłata roczna | 240 zł, gdy wpłaty w roku ≥ 3,5% × 6 × minimalne (2027: **1 039,50 zł**; przy obniżonej wpłacie 25%: 259,88 zł); wpływa do 15.04 | art. 32 |
| opłata funduszu | max 0,5% rocznie | art. 49 |
| po 60. r.ż. | 25% jednorazowo, 75% w min. 120 ratach, bez podatku | art. 99 |
| zwrot przed 60. | 30% środków z wpłat pracodawcy → ZUS, dopłaty → Fundusz Pracy, Belka od zysku z reszty | art. 105 |

Minimalne wynagrodzenie 2027: 4 950 zł (Dz.U. 2026 poz. 1213). Przykład (wyliczenie narzędzia): 7 575 zł brutto,
pierwszy rok 1 818 + 1 363,50 + 250 + 240 = **3 671,50 zł**; po 20 latach przy 5% i opłacie 0,5%: do 60. r.ż.
**109 331 zł**, zwrot przed 60. **82 231 zł** do ręki (13 059 zł idzie do ZUS), wypisanie i ETF z Belką **61 187 zł**
z tych samych własnych pieniędzy (39 632 zł: wpłaty pracownika + PIT).

## 5a1. Refinansowanie kredytu (`refinansowanie_kredytu_pl`)

- Koszty: wpis hipoteki 200 zł + wykreślenie 100 zł, PCC 19 zł, wycena (ok. 700 zł, założenie), ubezpieczenie
  pomostowe (np. +1 pp przez 3 mies.), prowizja nowego banku.
- Rekompensata dla starego banku (ustawa o kredycie hipotecznym, Dz.U. 2017 poz. 819, art. 40): przy stopie zmiennej
  tylko w 36 miesiącach od umowy, nie więcej niż odsetki za rok i nie więcej niż 3% spłacanej kwoty; przy stałej
  stopie do kosztów banku (ust. 7).
- Przykład (wyliczenie narzędzia): 400 000 zł na 20 lat, 7,02% → 6,02%: rata niższa o **236 zł**, koszty **2 019 zł**
  wracają w **9. miesiącu**, do końca kredytu **54 539 zł**. Przed 36. miesiącem: koszty 14 019 zł, zwrot w 60. mies.

## 5a2. 800+, koszt czekania, auto (wyliczenia narzędzi, realna stopa 80/20 z lat 2002–2025: 5,38%, nie prognoza)

- **800+ od dziś na 18 lat** (216 wpłat = 172 800 zł, inflacja 2,5%): ROD **253 130 zł**, ROS 243 177 zł, ETF 80/20
  po Belce **336 973 zł**; konto 0% traci 20,7% siły nabywczej wpłat. ROD/ROS kupuje tylko beneficjent 800+.
- **Koszt czekania** (cel: ten sam kapitał na 60. urodziny, 1 000 zł/mies.): start w 40. r.ż. odłożony o 5 lat =
  **1 550 zł** miesięcznie zamiast 1 000 zł; przy tej samej wpłacie o **150 877 zł** mniej. W 50. r.ż.: 2 300 zł.
- **Auto przez 10 lat** (przykład na wymyślonych autach, liczby podaje użytkownik: nowe 120 000 zł, 5-letnie 66 000 zł, 15 000 km, Pb95 5,82 zł): TCO
  190 111 vs 153 409 zł; kupujący używane i inwestujący różnicę ma po 10 latach **70 629 zł** więcej majątku.

## 5a3. PIT-38: FIFO i dywidendy zagraniczne

- **FIFO** (ustawa o PIT, art. 24 ust. 10; jednostki funduszy art. 30a ust. 3): najpierw najstarsze sztuki, osobno dla
  każdego rachunku. Kwoty w walucie po średnim kursie NBP z dnia roboczego przed transakcją (art. 11a). Prowizje to
  koszt. Podatek 19% (art. 30b) od dochodu roku, w pełnych złotych. Podaj całą historię z datami i `rok_podatkowy`:
  liczą się tylko sprzedaże z tego roku, wcześniejsze zdejmują sztuki z kolejki.
- **Strata** (art. 9 ust. 3): odliczasz przez 5 kolejnych lat, w roku max 50% straty albo raz do 5 mln zł.
- **Dywidenda zagraniczna** (art. 30a ust. 1 pkt 4 i ust. 9): 19% od brutto w PLN minus podatek pobrany u źródła,
  najwyżej do stawki z umowy (USA 15%). Przykład: 100 USD × 4,00 = 400 zł, pobrane 15% (60 zł) → dopłata **16 zł**;
  bez W-8BEN pobrane 30%: dopłata też 16 zł, a 60 zł odzyskujesz w USA. Część wyroków NSA pozwala odliczyć do 19%
  bez limitu umowy: spór otwarty, mów o nim.

## 5a4. 4/5 etatu, opłaty, Acc vs Dist (wyliczenia narzędzi)

- **4/5 etatu przy 8 000 zł brutto:** netto 5 784 → 4 693 zł (−1 091 zł/mies., **252 zł** za każdy piątek); po
  20 latach różnica w ETF 80/20 (realnie 5,38%) = 463 612 zł; emerytura ZUS niższa o 337–413 zł/mies. (tablica GUS
  2026, 65 lat = 222,7 mies.); kapitał „finansowego piątku” przy 4%: 327 212 zł (uzbierasz go po 16 latach 5/5).
- **Opłata 2% vs ETF 0,07%** (1 000 zł/mies., 8%): po 30 latach 951 327 vs 1 397 567 zł; opłata 2% zabiera
  466 286 zł (32,9% portfela).
- **Acc vs Dist** (1 000 zł/mies., 30 lat, 8%, dywidenda 4%, zwykłe konto): Acc **+83 726 zł** po Belce. Na IKE, IKZE
  i OKI różnicy z Belki od dywidend nie ma.

## 5b. Emerytura z portfela i bezpieczna stopa wypłat

- Kapitał = 12 × (wypłata na rękę − ZUS) ÷ stopa wypłaty. 3 000 zł/mies. przy 4% = **900 000 zł** (IKE).
- Przeżywalność 30 lat (USA 1928–2025, 69 okien, S&P 500 + „EDO” = inflacja + 2 pp, wypłata stała realnie):
  SAFEMAX 100/0 **3,52%** (start 1929), 80/20 3,99%, 60/40 **4,20%** (start 1966), 50/50 4,23%. 5% z 60/40 padło w
  14 z 69 okien. Historia USA to nie prognoza dla Polski (w PLN są dane tylko z 2002–2025).

## 6. Zasada KNF / ESMA (zawsze)

Nie rekomendujesz konkretnych instrumentów, nie oceniasz „czy warto kupić X” i nie obiecujesz zysków. Podajesz
mechanizm, przepis i wyliczenie dla założeń użytkownika. Na końcu jedno zdanie, np.:
„Obliczenia edukacyjne, nie stanowią porady inwestycyjnej ani podatkowej.”

## 7. Wzory (gdy nie masz narzędzi)

- Podatek OKI: `stawka × [(oszcz − min(oszcz, 25 000)) + (inw − min(inw, 100 000 − min(oszcz, 25 000))) + niekwal]`,
  zaokrąglony do pełnych złotych.
- Stawka od 2028: `max(floor(0,19 × stopa_NBP_31.10 × 10 000) / 10 000, 0,001)`.
- Średnia ETF przy stałej stopie r w roku: `wartość_na_początku × r / ln(1 + r)`; lokata z odsetkami na koniec roku: wartość początkowa.
- Próg opłacalności nadwyżki na OKI vs lokata z Belką co rok: `r* = stawka / 0,19` (0,85% → 4,47%; 0,71% → 3,74%).
- Nadpłata kredytu vs ETF z Belką na bieżąco: ETF wygrywa, gdy `stopa_ETF > oprocentowanie / 0,81` (te same konwencje stóp).
- Koszt funduszu: `kwota × (1 − koszt_wejścia) × ((1 + r)^(1/12) × (1 − opłata)^(1/12))^(12·lata)` vs to samo z 0,07%.
- Zerwanie obligacji: `gotówka = n × (100 + odsetki − opłata) − 0,19 × max(0, n × (odsetki − opłata))`.
- Dopłata roczna PPK: `wpłaty_roku ≥ 0,035 × 6 × minimalne` (obniżona wpłata: × 0,25).
- Zwrot PPK przed 60.: `do ręki = prac + 0,7 × firma − 0,19 × (zysk_prac + 0,7 × zysk_firma)`; `ZUS = 0,3 × firma`.
- Refinansowanie: `miesiąc zwrotu = ceil(koszty / (rata_stara − rata_nowa))`, rekompensata `min(kwota × stopa_stara, 0,03 × kwota)` do 36. mies.
- Koszt czekania: `wpłata_po_zwłoce = wpłata × FV(n) / FV(n − 12 × lata_zwłoki)`, FV wpłat z góry.
- Kapitał na emeryturę: `12 × wypłata_z_portfela / stopa`; na zwykłym koncie wypłata brutto = netto / (1 − 0,19 × udział_zysku).
- Rebalancing bez sprzedaży: dopłatę dajesz najbardziej niedoważonym składnikom, aż zrównają się w ułamku wagi docelowej.

Szczegóły, przykłady i źródła: `reference.md` w tym folderze.
