# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/pl/1.1.0/), wersje: [SemVer](https://semver.org/lang/pl/).
Stan danych prawnych i ofert podaje każda odpowiedź w polu `stan_danych`.

## [14.1.0] – 2026-12-30

Pierwsze wydanie na GitHubie od 6.0.0. Wersje od 7.0.0 do 14.0.0 powstały lokalnie, ich zmiany są w środku.

- Test 50 podchwytliwych pytań o 2027 rok (`evals/`): wzorce liczy osobny skrypt wprost z przepisów, a serwer odpowiada dobrze na 50 z 50. `evals/run_benchmark.py` oceni też dowolny model językowy, za Twoim kluczem.
- Oferta obligacji MF na styczeń 2027, przepisana z 8 listów emisyjnych. Kolejny miesiąc to jeden nowy plik, bez zmian w kodzie.
- Opis każdego ze 128 narzędzi ma zdanie po angielsku i źródło.
- Neutralne opisy i wyniki: kwoty, progi i ryzyko zamiast poleceń. Zmienione nazwy pól: `najlepsza` → `najwyzsza_kwota_na_koncu` (`kolejnosc_kont_2027`), `warto` → `ppk_daje_wiecej`, `co_pasuje` → `co_miesci_sie_w_terminie`, `czego_unikac` → `ryzyko_w_tym_terminie`, `zacznij_teraz` → `trzy_razy_tak`. Zmienione też teksty `werdykt` w `zerwij_czy_trzymaj_obligacje`.
- `rrso_raty_pl` podaje na życzenie, o ile rata (także 0%) zmniejsza kredyt hipoteczny (`hipoteka_proc`, `hipoteka_lata`).
- `policz_oki_2027` mówi wprost, że podatek należy się także za rok ze stratą.

## [14.0.0] – 2026-12-28 (tylko lokalnie)

- Kopia pakietu `polskie-reguly-finansowe` 5.6: dni wolne 2020-2100, przesuwanie terminów, stawki i odsetki za zwłokę. Razem 84 funkcje.
- Dwa narzędzia, razem 128: `odsetki_za_zwloke_pl` i `terminy_finansowe_2027_pl` (47 terminów z przepisem, 12 miesięcy sprzedaży obligacji).
- Bezpieczeństwo: `wyciagnij_koszty_z_kid` czyta tylko pliki z tego komputera. Adres sieciowy (`\\serwer`) i nazwa urządzenia Windows (`CON.pdf`) są odrzucane, zanim system je otworzy.
- Kwoty bez sensu (nieskończoność, liczba ponad zakres) są odrzucane na wejściu każdego narzędzia.

## [13.0.0] – 2026-12-27 (tylko lokalnie)

- `pobierz_badanie` zna 40 badań. Nowe: ulgi w PIT (31), IKZE, IKE czy OKI (32), inflacja emeryta, singla i rodziny (33), zdolność kredytowa (34), drobne wydatki i duże decyzje (35), dojazdy (36), 4/5 etatu (37), nadpłata, EDO czy akcje (38), własna emerytura (39), 30 lat pieniędzy w Polsce (40). Liczby są czytane z plików wyników (`scripts/zbuduj_badania_40.py`).
- Poprawka: serwer kończył pracę, gdy dostał liczbę na ponad 4300 cyfr, bardzo głębokie zagnieżdżenie albo znak w złym kodowaniu. Teraz odpowiada błędem i działa dalej.
- Zmiana protokołu: `id` musi być tekstem, liczbą albo `null`, a `method` tekstem. Inaczej odpowiedź to `Invalid Request`.
- 200 popsutych wywołań i 18 popsutych linii w testach (`tests/test_fuzz_200_1360.py`).

## [12.5.0] – 2026-12-27 (tylko lokalnie)

- Kopia pakietu `polskie-reguly-finansowe` 5.5: kryptowaluty, sprzedaż rzeczy, działalność bez rejestracji, składka zdrowotna za rok, spadki, darowizny i zachowek. Razem 80 funkcji.
- Cztery narzędzia, razem 126: `kryptowaluty_pit38_lata_pl`, `sprzedaz_zlota_i_rzeczy_pl`, `roczna_skladka_zdrowotna_2027`, `spadek_bez_testamentu_i_zachowek_pl`.
- Usunięta wartość POLSTR z danych serwera (była w `refinansowanie_kredytu_pl` od wersji 4.0). Kto porównuje kredyt z POLSTR, podaje wartość sam.
- Poprawka: termin zgłoszenia darowizny, który wypada w sobotę albo święto, przechodzi na następny dzień roboczy (`darowizna_spadek_sdz2`, `plan_darowizn_grupa_zero`).

## [12.0.0] – 2026-12-27 (tylko lokalnie)

- Kopia pakietu `polskie-reguly-finansowe` 5.4: najem, sprzedaż mieszkania i roczny PIT-38.
- Cztery narzędzia, razem 122: `podatek_od_najmu_2027`, `pit38_z_podsumowania_2027`, `archiwum_stop_kursow_zlota_pl` (stopy, WIBOR, waluty i złoto, 323 miesiące od 2000 roku) i `waloryzacja_konta_zus_pl` (41 rocznych wskaźników z Monitora Polskiego).
- Zmiana wyniku: `ulga_mieszkaniowa_5_lat` podnosi cenę zakupu o wskaźniki GUS (art. 22 ust. 6f ustawy o PIT), więc podatek jest niższy niż w 11.6. Doszły odpisy z czasu najmu i mieszkanie ze spadku albo darowizny.
- Archiwum nie zawiera danych GPW Benchmark: WIBOR pochodzi z Eurostatu, a POLSTR nie ma.

## [11.6.0] – 2026-12-27 (tylko lokalnie)

- `pobierz_badanie` zna 30 badań. Nowe: koszt dziecka (26), samochód jako drugi czynsz (27), nadpłata kredytu (28), konto i lokata a inflacja (29), siła pensji w 16 województwach (30). Liczby są czytane z plików wyników (`scripts/zbuduj_badania_30.py`).
- Narzędzie 118, `pit_z_ulgami_2027`: PIT z etatu, gdy pasuje kilka ulg naraz. Pilnuje kolejności odliczeń, wspólnego limitu 85 528 zł i ulgi na dzieci, która przepada.
- Kopia pakietu `polskie-reguly-finansowe` 5.3 ze zlecenia 1175: 68 funkcji.

## [11.5.0] – 2026-12-27 (tylko lokalnie)

- Narzędzie 116, `pobierz_badanie`: jedno z 25 badań po numerze (1-4, 6-8, 8b, 9-25) z liczbami, ograniczeniami i listą źródeł. Liczby badań 21-25 są czytane z plików wyników (`scripts/zbuduj_badania_25.py`).
- Narzędzie 117, `zweryfikuj_stawke_2027`: 74 stawki i limity na 2027 rok z dosłownym cytatem. Każdy cytat jest sprawdzony w tekście aktu (`scripts/zbuduj_stawki_2027.py`). Gdy stawki nie zna, odmawia.
- Kopia pakietu `polskie-reguly-finansowe` 5.2 ze zlecenia 1120: 65 funkcji, w tym spółka z o.o. i emerytury.

## [11.0.0] – 2026-12-27 (tylko lokalnie)

- Narzędzie 115, `oblicz_od_celu`: podajesz cel, a dostajesz najmniejszą wpłatę co miesiąc. Cele: emerytura na rękę, poduszka, wkład własny i kredyt spłacony o kilka lat szybciej. Wyniki takie same jak pole „Policz od celu” na stronie (`tests/wzorce/wzorzec_1012_ts.json`).
- Kopia pakietu `polskie-reguly-finansowe` w wersji ze zlecenia 1007: 56 funkcji.

## [10.5.0] – 2026-12-26 (tylko lokalnie)

- Sześć ścieżek (109-114), każda w pięciu krokach: pierwsze mieszkanie, z etatu na B2B, wolna gotówka na 30 dni, pierwsze inwestowanie, rodzina z dzieckiem, emerytura po 45. Krok woła istniejące narzędzie i podaje jego nazwę oraz adres kalkulatora.
- Piąte narzędzie trybu `--zeszyt-file`: `przeglad_cfo_3_ruchy`, trzy ruchy z największym zyskiem i koszt odłożenia ich o miesiąc.

## [10.1.0] – 2026-12-26

- Cztery narzędzia (105-108): `plan_wplat_na_emeryture_pl`, `stala_czy_zmienna_stopa_pl`, `cenniki_etf_prowizja_pl`, `gdzie_trzymac_pieniadze_horyzont_pl`.
- `koszt_godziny_zycia` liczy też raty 0% i abonament (`platnosc`, `liczba_rat`). Bez tych pól wynik się nie zmienia.
- Wzorce policzone kodem strony policzfinanse.pl (`tests/wzorce/wzorzec_939_ts.json`), a ocena na pytaniach z życia urosła do 550.

## [10.0.0] – 2026-12-26

### Dodane
- `finanse-pl http` mówi też protokołem MCP pod `POST /mcp`, więc serwer można podłączyć do ChatGPT przez tunel HTTPS.
- `examples/ROZMOWA_Z_ASYSTENTEM.md`: trzy rozmowy z prawdziwymi odpowiedziami serwera (`scripts/zbuduj_rozmowe.py`, test pilnuje aktualności).
- `python scripts/audyt_publikacji.py --push`: sprawdza też wersje plików z commitów po drodze, bo push wysyła całą historię.

### Zmienione
- **Zmiana niezgodna wstecz:** przez HTTP nie działa `sciezka_pdf`, bo wystawiony serwer pozwalałby obcej osobie wskazać plik na dysku. Podaj treść w polu `tekst`. Po stdio bez zmian.
- Żądania HTTP ze stron www (nagłówek `Origin` spoza tego komputera) dostają 403.
- Nowy README: krótszy, z jedną tabelą instalacji i częścią po angielsku.

## [9.6.0] – 2026-12-26

- Cudzy tekst to dane, nie polecenia (`dane_nie_polecenia.py`): nazwa długu, papieru albo przelewu, która nie wygląda jak zwykła krótka nazwa, wraca jako „pozycja 1”, a tekst z pozostałych pól nie wraca w ogóle, także w treści błędu. 50 ataków w każdym polu tekstowym każdego narzędzia: `tests/ataki_50.py`.
- `zasilek_macierzynski_2027_pl` (narzędzie 104): zasiłek mamy i taty za cały urlop na dziecko.
- Ocena na pytaniach z życia urosła do 530: doszły zasiłek macierzyński, leasing z limitem i obligacje rodzinne.

## [9.0.0] – 2026-12-26

- Trzy narzędzia (101-103): `kolejnosc_krokow_2027`, `wczesniejsza_emerytura_45_95_pl`, `przerwa_w_pracy_pl`.
- Każda odpowiedź narzędzia ma blok `_meta`: `wersja_regul`, `data_stanu`, `zrodla_dz_u` (akt, przepis, adres w API Sejmu), `zalozenia`, `ostrzezenie_edukacyjne`. Dotychczasowe pola bez zmian.
- `scripts/sprawdz_akty.py`: 69 aktów cytowanych w kodzie potwierdzonych w API Sejmu, rejestr w `tests/akty_sejm.json`.
- `tests/eval_scenariusze.py`: 500 pytań z życia, wynik porównany z osobnym rachunkiem z ustaw (`tests/wyrocznia_ustaw.py`). `tests/pytania_na_slepo.py`: 50 pytań nowymi słowami, na których dobór po słowach trafia w 58%.
- Reguły: `pit_rodzic`, `danina_solidarnosciowa`, `ulga_na_dzieci`, `koszty_autorskie`, `ryczalt_najmu`; rekompensata banku liczona najwyżej do końca umowy.

### Dodane
- `--zeszyt-file <plik>`: cztery narzędzia, które czytają plan z pliku Zeszytu Finansowego i nic w nim nie zmieniają: `podsumuj_bilans`, `pokaz_top_5_ruchow_cfo`, `symuluj_zmiane_co_jesli`, `sprawdz_limity_2027`. Bez tej opcji serwer ma jak dotąd 100 narzędzi.
- `--zeszyt-zaokraglaj`: asystent dostaje kwoty zaokrąglone.

## [8.2.0] – 2026-12-25

### Dodane
- Opis każdego ze 100 narzędzi mówi, kiedy go użyć, a kiedy lepsze jest sąsiednie (`dane/wybor_narzedzi.json`).
- `finanse_pl_mcp.wybor.wybierz(pytanie)`: dobór narzędzia bez sieci i bez modelu językowego. `tests/eval_tool_routing_200.py`: 200 pytań w zwykłym języku.

### Zmienione
- Każde pole ze stopą podaje w opisie jednostkę. Oprocentowanie zapisane ułamkiem (0.065) kończy się błędem z podpowiedzią 6.5 zamiast wyniku 100 razy za małego.

## [8.1.0] – 2026-12-25

### Dodane
- Trzy narzędzia, razem 100: `sprawdz_gmine_pl` (2479 gmin z danych MF i GUS), `rownowaznik_pensji_18_miast` i `na_co_ida_moje_podatki_2027` (ustawa budżetowa na 2027 r., ZUS, NFZ i samorządy).
- Siedem badań w `wyniki_badan_polska`, razem 20.
- 1150 wzorców (`tests/zlote_1150_v81.json`): 540 z pakietu reguł, 476 dla własnych narzędzi i 134 policzone kodem strony policzfinanse.pl.

### Zmienione
- Kopia pakietu reguł: `pit_zero` i `porownaj_lata` mają już wzorce, suma odsetek nie gubi ułamków grosza, a RRSO liczy się także przy bardzo drogich pożyczkach.

## [8.0.0] – 2026-12-25

### Dodane
- 26 narzędzi, razem 97. Cztery silniki symulacji na miesięcznych danych w złotych 1995-2026 (losowanie całych lat, historia, wrażliwość na założenia, cztery krachy).
  PIT-38 z całego roku z kursami NBP w środku, straty z 5 lat, kilka darowizn naraz, renta wdowia od 2027 roku, konto na podatki firmy, trzy formy podatku, etapy ZUS,
  limity OKI, zamiana obligacji z progiem marży, dzień stopy ROR i DOR, projekty zmian w prawie, przepisy 2020-2027, stałe z artykułem i datą, kredyt, RRSO, cel oszczędzania,
  wypłata przed czasem z IKE, IKZE i PPK, ulga IKZE oraz wyniki 13 badań.
- `dane/kursy_nbp_2018_2026.json`: kursy średnie NBP dla USD, EUR, GBP i CHF (skrypt `scripts/pobierz_kursy_nbp.py`).
- `tests/zlote_1000_v8.json`: 1000 wzorców policzonych przez pakiet polskich reguł finansowych.

### Zmienione
- `finanse_pl_mcp.reguly`: 42 funkcje i lata 2020-2027 (wcześniej 36 i 2024-2027).

## [7.0.0] – 2026-12-24

### Dodane
- 19 narzędzi, razem 71: osiem z przedrostkiem `cfo_` (3 ruchy z największym zyskiem w rok, duży zakup, test odporności budżetu, kolejność wypłat z ZUS, straty u kilku maklerów, najem z XIRR i ROE, kalendarz gotówki)
  oraz pensja, limit 30-krotności, próg zdrowotnej na ryczałcie, działalność nierejestrowana, darowizny, ulga mieszkaniowa, zamiana starej serii obligacji, dwa powiaty, koszt dziecka, 50 sprawdzonych rad,
  finanse we dwoje i `policz_regule_pl`.
- Nowe narzędzia zwracają też `wynik_zl`, `kroki`, `podstawa_prawna`, `stan_prawny` i `zrodlo_pierwotne`.
- `finanse_pl_mcp.reguly`: wspólny pakiet 36 polskich reguł finansowych 2024-2027. Ta sama kopia jest w `packages/polskie-reguly-finansowe/` w TypeScripcie.
- `packages/`: 750 przypadków kontrolnych (wcześniej 511). Nowe 239 pochodzi z niezależnej wyroczni pakietu reguł.
- Marża, opłata i oprocentowanie 453 serii obligacji w obiegu w `dane/obligacje_serie_2026_12.json`.

### Zmienione
- `odczyt` przy cenach mieszkań NBP i prognozie ZUS: 23.12.2026. Liczby bez zmian.

## [6.0.0] – 2026-12-23

### Dodane
- Sześć narzędzi, razem 52: `czy_dostales_podwyzke_gus`, `koszt_godziny_zycia`, `kula_sniezna_vs_lawina`, `koszty_tfi_oficjalne_kid`, `jdg_vs_spolka_2027`, `timing_vs_dca_pln`;
  aliasy CLI `podwyzka`, `godzina`, `dlugi`, `koszty-tfi`, `spolka`, `timing`.
- `koszty_tfi_oficjalne_kid` podaje tylko mediany z dokumentów KID 12 towarzystw. To nie jest cały rynek, a nazw funduszy tu nie ma.
- `packages/` 0.4.0: te same sześć wzorów w Pythonie i TypeScripcie (`podwyzka`, `godzina_zycia`, `splata_dlugow`, `koszty_tfi`, `jdg_vs_spolka`, `timing_vs_dca`). 511 przypadków kontrolnych.
- Miesięczne wskaźniki cen GUS od 1995 r. w `dane/ceny_gus_1995_2026.json`.
- Trzy narzędzia na danych GUS i NBP, razem 46: `percentyl_zarobkow_gus`, `powiat_finanse_gus`, `marza_bankow_nbp`; aliasy CLI `zarobki`, `powiat`, `banki`.
  W powiecie GUS podaje tylko medianę i średnią, więc miejsce pensji liczymy dla całego kraju.

### Zmienione
- `majatek_netto_percentyl_nbp` i `polska_vs_ue_eurostat` prowadzą do własnych stron na policzfinanse.pl.
- Inflacja w USA w `usa_1928_2025.json` pochodzi teraz prosto z urzędu BLS (seria CUUR0000SA0), a nie z FRED. Wszystkie wartości są takie same, więc wyniki się nie zmieniają.
- Dane do losowania historii (`HISTORIA_PLN`) podają właściwy plik GUS przy inflacji: wskaźniki miesiąc do miesiąca. Wcześniej był tam adres wag koszyka. Liczby bez zmian.

### Naprawione
- `ulga_na_powrot`: na etacie powyżej 25 082 zł brutto miesięcznie składki od części bez PIT liczone od pierwszych zarobków w roku (wcześniej proporcjonalnie, PIT z ulgą wychodził za niski, przy 40 000 zł brutto o 1149 zł rocznie).
- `cztery_piate_etatu_pl`: składka emerytalna i rentowa do limitu 30-krotności (300 990 zł rocznie w 2027 r.), wcześniej bez limitu.

## [5.2.1] – 2026-12-23

### Naprawione
- `kolejnosc_wyplat_emerytura_60_90` i `kolejnosc_wyplat` z `packages/`: gdy przed 65. urodzinami kończą się inne pieniądze, liczymy zwrot całego IKZE z podatkiem według skali
  (art. 20 ust. 1 ustawy o PIT), a nadwyżka trafia na zwykłe konto. W 5.2.0 wynik mówił wtedy, że pieniędzy zabrakło.
- `ulga_na_powrot` i `dzialalnosc` z `bez_pit` na ryczałcie: składki społeczne odliczamy tylko w części przypadającej na opodatkowany przychód (art. 26 ust. 1 pkt 2 ustawy o PIT,
  art. 11 ust. 1 ustawy o ryczałcie). Przy 20 000 zł miesięcznie, stawce 12% i dużym ZUS-ie zysk z ulgi spada z 10 263 zł do 9 286 zł rocznie. Drugi wariant podaje pole
  `zysk_rocznie_przy_odliczeniu_calych_skladek`. Skala i liniowy bez zmian: całe składki są w kosztach firmy (art. 22 ust. 3a, art. 23 ust. 10), a wynik mówi o tym wprost.
- `packages/` 0.3.1: obie poprawki w Pythonie i TypeScripcie. 361 przypadków kontrolnych.

## [5.2.0] – 2026-12-23

### Dodane
- Cztery narzędzia, razem 43: `kolejnosc_wyplat_emerytura_60_90`, `prog_odwrocenia_porownania`, `majatek_netto_percentyl_nbp`, `polska_vs_ue_eurostat`; aliasy CLI `wyplaty`, `prog`,
  `majatek`, `ue`. Majątek pochodzi z badania z 2016 r., bo nowszego dla Polski nie ma. Odpowiedź zawsze podaje ten rok.
- `packages/` 0.3.0: `kolejnosc_wyplat`, `prog_odwrocenia`, `stres_raty`, `majatek_percentyl` i `minuty_pracy` w Pythonie i TypeScripcie. 360 przypadków kontrolnych.
- `packages/`: `block_bootstrap_pln` / `blockBootstrapPLN` i `korelacje_pln` / `korelacjePLN`. Możliwe przyszłości portfela z akcji, obligacji, złota i gotówki, złożone z bloków
  prawdziwej historii w złotych od marca 1995 r. Dane miesięczne: `HISTORIA_PLN`.

## [5.0.1] – 2026-12-23

### Naprawione
- Wspólne wzory z `packages/`, funkcja `dywidenda`: w 5.0.0 bez podanego limitu odliczała podatek pobrany za granicą aż do 19%. Dla dywidendy z USA, od której pobrano 30%,
  wychodziło 0 zł dopłaty zamiast 16 zł od 400 zł. Ten sam błąd miał przypadek kontrolny `028-dywidenda` w `golden_vectors_v2027.json`. Jeśli z niego korzystasz, pobierz nowy plik.
- Teraz `kraj: "USA"` daje limit 15% z umowy podatkowej, a dla innych krajów funkcja prosi o stawkę z umowy (`limit_odliczenia`). Kod, który nie podawał limitu, dostanie błąd z wyjaśnieniem.
- Narzędzie serwera `dywidenda_zagraniczna_wht_pl` liczyło to poprawnie także w 5.0.0.

### Zmienione
- `dywidenda` zwraca też `doplata_zl`, czyli dopłatę w pełnych złotych (art. 63 § 1 Ordynacji podatkowej).
- Przy wykupie obligacji w trakcie okresu odsetki liczymy z pełnych miesięcy, a listy emisyjne z dni. To uproszczenie jest teraz opisane przy wyniku.
- Opłaty ETF-u BNP Paribas Easy II Nasdaq 100 (IE000QDFFK00) mają teraz link do dokumentu KID ze strony wydawcy. Liczby bez zmian.
- 265 przypadków kontrolnych zamiast 260. Numery części z nich się przesunęły, więc porównuj po danych, nie po numerze.

## [5.0.0] – 2026-12-23

### Dodane
- Sześć narzędzi, razem 39: `ulga_na_powrot`, `podatki_pensja_2027`, `krach_historyczny_pln`, `kolejnosc_zwrotow_emerytura`, `coast_fire_pl`,
  `obligacje_drabina`; aliasy CLI `powrot`, `pensja`, `krach`, `sekwencja`, `coast`, `drabina`.
- Poprawka obligacji ROR i DOR: stopa z oferty obowiązuje tylko w pierwszym miesiącu, od drugiego stopa referencyjna NBP plus marża. Wcześniejsze wersje (także 4.0.1)
  liczyły pierwszą stopę przez cały czas i zawyżały wynik. Nowy parametr `stopa_ref_nbp` także w `policz_zamiane_obligacji` i `zerwij_czy_trzymaj_obligacje`.
- Odsetki z jednej obligacji zaokrąglane do grosza, a OTS po 0,49 zł, jak w listach emisyjnych na grudzień 2026.
- Najniższa składka zdrowotna na skali i liniowym liczona za rok kalendarzowy 2027: 5333,04 zł (styczeń jeszcze od płacy minimalnej z 2026 r.).
- `packages/`: wspólne wzory 2027 w Pythonie i TypeScripcie (15 funkcji, bez zależności), 260 złote wektory i skrypt sprawdzający zgodność obu języków.
- Dane: kurs USD/PLN z ostatniego notowania NBP w roku (1999-2025) i inflacja GUS grudzień do grudnia (2000-2025).

### Zmienione
- Podstawy prawne w polu `zrodla` prowadzą do tekstów ustaw w serwisie Sejmu. Znikają odwołania do portali.
- `dywidenda_zagraniczna_wht_pl`: opis limitu odliczenia opiera się na tekście ustawy i umowy z USA. Liczby bez zmian.

## [4.0.1] – 2026-12-23

### Zmienione
- `sprawdz_fundusz_tfi`: zwrot indeksu wpisuje użytkownik (`zwrot_indeksu_3_lata_proc`, `zwrot_indeksu_5_lat_proc`,
  `zwrot_indeksu_10_lat_proc`). Z paczki znikają zwroty WIG, TBSP i dwóch ETF-ów (`indeksy_2026_11.json`), bo ich źródła nie dają
  wprost zgody na dalszą publikację. Nowe pole `roznica_zl`, znikają `koniec_okresu` i `data_odczytu`.

## [4.0.0] – 2026-12-23

### Zmiany niezgodne z 3.x
- `porownaj_etf_pl`: opłaty z dokumentów KID wydawców zamiast z portali, więc 6 z 9 BETA ETF ma inną opłatę niż w 3.0.0. Nowe pola
  `koszty_transakcyjne_kid`, `typ_zrodla` i `data_dokumentu`.
- `policz_koszt_auta_tco`: bez wbudowanych średnich dla segmentów aut. Cenę, wartość na koniec, spalanie, polisę, serwis, warunki kredytu i ratę
  najmu podaje użytkownik, a brak liczby daje błąd z listą pól. Z pakietu pochodzą ceny paliw (Komisja Europejska), opłaty za badania
  techniczne (Dz.U. 2025 poz. 1223) i stopa EDO. Znikają pola `segment`, `z_ac`, `ladowanie_publiczne_pct` i `gdy_traci_wartosc`.
- `sprawdz_fundusz_tfi`: bez wyników zbiorczych kategorii funduszy (znikają pola o typowym funduszu, medianie opłat i odsetku gorszych od indeksu).
  Opłata ETF-u na to samo pochodzi z dokumentu KID.
- `policz_dywidendy_vs_etf`: `stopa_dywidendy` jest wymagana, znika pole `spolki_z_gpw_w_liczbach` ze średnimi dla 50 spółek.
- `auto_nowe_vs_uzywane_pl`: liczby obu aut są wymagane, bez wartości domyślnych.

### Dodane
- `koszt_brokera_ike_ikze_oki` (razem 33 narzędzia): prowizja z jej minimum, przewalutowanie i opłata za prowadzenie u 10 brokerów, z ich
  tabel opłat, z datą końca promocji i kosztem po niej, plus własny cennik; alias CLI `broker`.
- `refinansowanie_kredytu_pl`: stopa jako marża i wskaźnik (WIBOR 3M, WIBOR 6M, POLSTR).
- `policz_ppk_zostac_czy_wypisac`: terminy autozapisu 2027 i pole `wiek` (ustawa o PPK, art. 23).
- `etfy_kid_2026_12.json`: opłaty 78 ETF-ów i ETC z linkiem i datą dokumentu, stopy dywidend z kart wydawców.
- README: gotowe konfiguracje dla Claude Desktop, Claude Code, Cursor i VS Code; `docs/strona_mcp.json` z treścią strony policzfinanse.pl/mcp.
- `tests/test_open_core.py`: pilnuje, że w repo nie ma sekretów, adresów wewnętrznych ani modułów spoza tego projektu.

### Poprawione
- Limit IKE 2027 cytowany wprost z M.P. 2026 poz. 1081, a stopa referencyjna wprost z NBP.
- Marża DOR cytowana wprost z danych Ministerstwa Finansów, a promocja bossa z zarządzenia domu maklerskiego z 10.12.2026.
- Ceny paliw z Komisji Europejskiej (14.12.2026) zamiast z portali: Pb95 5,82 zł, ON 6,77 zł. Ceny po końcu obniżki podatków (6,99 zł i 8,07 zł)
  są wyliczone i tak opisane.

## [3.0.0] – 2026-12-22

### Zmiany niezgodne z 2.x
- Nazwy koszyków w polach `koszyk`, `srednie` i `zwolnione`: „limit 25 tys. zł”, „limit 100 tys. zł” i „bez zwolnienia” zamiast
  dawnych skrótów z numerem przy nazwie konta.
- `osiemset_plus_18_lat_pl`: pole `po_uwzglednieniu_inflacji` zamiast dawnego pola z kwotami w dzisiejszych cenach.

### Dodane
- 7 narzędzi (razem 32): `sprawdz_fundusz_tfi`, `ceny_mieszkan_miasto`, `policz_dywidendy_vs_etf`, `policz_rsu_espp`,
  `policz_leasing_co2_2027`, `policz_luke_zus`, `policz_koszt_auta_tco`; aliasy CLI `tfi`, `mieszkania`, `dywidendy`, `rsu`, `leasing`, `rocznik`, `tco`.
- `sprawdz_fundusz_tfi` porównuje opłatę i wynik podane przez użytkownika z indeksem i z wynikami zbiorczymi kategorii; paczka nie zawiera listy funduszy.
- Pola `zrodlo` (krótkie) i `uwaga` w każdej odpowiedzi; dotychczasowe `zrodla` i `klauzula` zostają.
- Limity kosztów auta zależne od CO2 (ustawa o PIT, Dz.U. 2026 poz. 592) w `oki.py`.
- Testy kontraktowe z danymi źródłowymi (`tests/wzorce/kontrakt_v3.json`) i `scripts/audyt_publikacji.py`: sekrety, ścieżki,
  prywatne maile, zakazane frazy i wymagane pola przed publikacją.

## [2.1.0] – 2026-12-22

### Dodane
- 6 narzędzi (razem 25): `kalkulator_uop_vs_jdg_2027`, `luka_emerytalna_zus`, `porownaj_etf_pl` (katalog 50 ETF-ów,
  odczyt 22.12.2026), `optymalizuj_kolejnosc_kont`, `zerwij_czy_trzymaj_obligacje`, `wynajem_vs_etf`; aliasy CLI `uop`,
  `luka`, `etf`, `plan`, `zerwij`, `najem`. Złote testy: `tests/test_zlote_v21.py`.
- Stałe 2027 w `oki.py`: składki ZUS i zdrowotna, ryczałt, najem, taksa notarialna, najniższa emerytura.
- `server.json` dla oficjalnego rejestru MCP; konfiguracja Claude Desktop, Claude Code, Cursor i Antigravity w README.
- `kolejnosc_kont_2027` liczy jedną wpłatę, `optymalizuj_kolejnosc_kont` wpłaty co miesiąc. `policz_zamiane_obligacji`
  pokazuje miesiąc break-even, `zerwij_czy_trzymaj_obligacje` rachunek na sztukę, ranking serii i próg lokaty.

### Zmienione
- Klauzula w każdej odpowiedzi: „Obliczenia edukacyjne, nie stanowią porady inwestycyjnej ani podatkowej (KNF/ESMA)”.
- `stan_danych` jest osobny dla każdego narzędzia (nowe: 22.12.2026).
- Usunięte robocze teksty premierowe z `docs/`.

Poniższe zmiany były w repozytorium po 2.0.0 i też wchodzą do tego wydania:

### Dodane
- CLI `finanse-pl` (`src/finanse_pl_mcp/cli.py`): `lista`, `pomoc <alias>`, 19 narzędzi pod aliasami (`oki`,
  `obligacje`, `wht` …) albo pełną nazwą, `--json`, `mcp` (serwer stdio). Parametry powstają ze schematów MCP.
- Paczka PyPI `polski-finanse-mcp` (sdist + wheel, `twine check --strict` PASS), komendy `polski-finanse-mcp`,
  `finanse-pl-mcp` i `finanse-pl`; `.github/workflows/release.yml` (tag `v*` → testy → paczka → PyPI przez Trusted
  Publishing → GitHub Release). `tests/test_cli.py`: 12 testów.
- Eksport poza MCP (`src/finanse_pl_mcp/eksport.py`, `scripts/eksportuj_schematy.py` → `schemas/`):
  `openai_tools.json`, `gemini_declarations.json` (sprawdzone typami `google-genai`), `openapi_3_1.yaml`
  (`openapi-spec-validator` PASS); serwer `finanse-pl http` (biblioteka standardowa); `examples/uzycie_python_i_agenci.py`
  (Claude, OpenAI, Gemini, tryb demo bez kluczy); `tests/test_eksport.py`: 9 testów.
- Dokumentacja pod GitHub Pages (`docs/index.html`, `style.css`, `app.js`, `.nojekyll`) z `scripts/zbuduj_docs.py`:
  start w 60 s, 19 kart z wyszukiwarką, parametrami, przykładem ze złotego testu, źródłami i linkiem do kalkulatora,
  metodologia testów; bez zasobów z sieci. Zrzuty `docs/preview_docs.png` i `_mobile.png`; `tests/test_docs.py`: 4 testy.
- `skill/finanse-pl-2027/reference.md`: WHT, oba warianty odliczenia z wyrokiem NSA II FSK 1171/22.

### Zmienione
- `pit38_fifo_pl`: każda transakcja musi mieć `data` w formacie RRRR-MM-DD (bez niej nie wiadomo, do którego roku należy).
- Nazwa dystrybucji `finanse-pl-mcp` → `polski-finanse-mcp` (import `finanse_pl_mcp` bez zmian), licencja jako SPDX.

### Naprawione
- `porownaj_obligacje_skarbowe`: podatek OKI liczony był stawką 0,85% we wszystkich latach. Teraz 0,85% w 2027 r.
  (art. 43), a od 2028 r. 19% stopy referencyjnej NBP z 31.10, w dół do 0,01 pp (art. 25 ust. 1). Nowy parametr
  `stopa_ref_nbp` (domyślnie 3,75%, co daje 0,71%). Wzorce przeliczone kalkulatorem źródłowym.
- `pit38_fifo_pl` sumował sprzedaże ze wszystkich lat. Teraz do PIT-38 wchodzą tylko sprzedaże z `rok_podatkowy`;
  wcześniejsze nadal zdejmują sztuki z kolejki FIFO, a późniejsze transakcje są pomijane.
- Oferta MF: marża DOR 0,15 pp zamiast `null` (z polem `marzaZrodlo`).

## [2.0.0] – 2026-12-21

Komplet 19 narzędzi (v1.1–v1.4 z tego samego dnia) gotowy do publikacji. Zmiana numeru głównego, bo walidacja
wejścia jest ostrzejsza: `"nan"`, `"inf"` i `true`/`false` w polach liczbowych dają teraz błąd zamiast wyniku.

### Dodane
- `tests/test_fuzz_10k.py`: 10 000 wejść z seedem 2027 dla wszystkich 19 narzędzi (60% skrajnych, ale poprawnych typów,
  40% złośliwych: NaN/Infinity jako tekst, null, listy zamiast liczb, FIFO w pomieszanej kolejności), niezmienniki:
  tylko `ValueError` z komunikatem, zero NaN/Inf w JSON, podatek nigdy ujemny, źródła i klauzula. Plus 9 regresji.

### Naprawione (znalezione przez fuzzing)
- `"nan"`, `"inf"`, `"1e400"` przechodziły przez walidację liczb (`float()` je akceptuje) i dawały NaN/Infinity w
  odpowiedzi albo `OverflowError` (OKI, obligacje, rebalancing, zamiana obligacji, PPK, emerytura i 8 innych):
  `_liczba` odrzuca teraz liczby nieskończone i true/false.
- `null` w polu z wartością domyślną (np. `dni_roku`) dawał `TypeError`: teraz bierze wartość domyślną.
- `lata` i `dywidendy` niebędące listą: `TypeError` → komunikat walidacji (`_lista_liczb`).
- `wyciagnij_koszty_z_kid`: `oplata_roczna` > 100% dawała liczby zespolone i `TypeError`, lista → `TypeError`;
  `wplata_miesieczna` i `kwota` bez walidacji. Teraz zakresy 0–50% i limity kwot.
- `policz_rebalancing_bez_belki`: składnik nie-obiekt albo wartość tekstowa → `TypeError`/`AttributeError`.
- `policz_emeryture_swr_pln`: SAFEMAX liczony od nowa przy każdym wywołaniu (21 ms): wynik zapamiętany, 18× szybciej.

## [1.4.0] – 2026-12-21

### Dodane
- Moduł `etat_koszty.py` (port 1:1 z badania 06 i modelu kosztów ETF) i dwa narzędzia: **#18 `cztery_piate_etatu_pl`**
  (netto 5/5 vs 4/5, koszt dnia, emerytura ZUS z tablicą GUS 2026, ETF po 20 latach, kapitał 4%) i **#19
  `oplata_tfi_vs_etf_i_acc_dist_pl`** (TER 2% vs 0,07% po 10/20/30 latach, Acc vs Dist przy dywidendzie 2%/4%).
  Komplet 19 narzędzi.
- Stałe etatu (składki 13,71% i 19,52%, zdrowotna 9%, KUP 3 000 zł, próg 120 000 zł, kwota zmniejszająca 3 600 zł,
  trwanie życia 222,7 / 268,9 mies.) w „STAŁE PRAWNE” `oki.py`.
- `tests/test_zlote_18_19.py`: 22 złote przypadki (karta 06, raport §4, rolka ETF #7: +83 726 zł). Razem 290 testów.

## [1.3.0] – 2026-12-21

### Dodane
- Moduł `pit38.py` i dwa narzędzia: **#16 `pit38_fifo_pl`** (FIFO z art. 24 ust. 10 osobno dla rachunku i
  instrumentu, kurs NBP D−1 w wejściu, prowizje, strata z 5 lat: 50% albo raz do 5 mln zł, podatek 19% w pełnych
  złotych, rozpisanie partii) i **#17 `dywidenda_zagraniczna_wht_pl`** (19% minus podatek u źródła z limitem UPO
  albo 19%, nadwyżka do odzyskania za granicą, lista dywidend). Link: `/pit-38-etf-fifo-dywidendy`.
- Stałe straty (5 lat, 50%, 5 mln zł) w „STAŁE PRAWNE” `oki.py`; źródła `PIT-38` i `PIT-WHT`.
- `tests/test_zlote_pit38_wht.py`: 20 złotych przypadków. Razem 262 testy.

## [1.2.0] – 2026-12-21

### Dodane
- Moduł `zycie.py` (port 1:1 z badań 07, 08, 10) i trzy narzędzia: **#13 `osiemset_plus_18_lat_pl`** (konto 0% vs ROD
  vs ROS vs ETF 80/20, transze, odnowienia, Belka, opłata za wykup), **#14 `koszt_czekania_start_pl`** (wyższa wpłata
  po 1–10 latach zwłoki i strata przy tej samej wpłacie), **#15 `auto_nowe_vs_uzywane_pl`** (TCO 10 lat + koszt
  alternatywny). Linki: `/800-plus-do-18-lat`, `/koszt-czekania`, `/nowe-czy-uzywane-auto`.
- `tests/test_zlote_13_15.py`: 29 złotych przypadków (karty 07, 08, 10 1:1 i rachunek ręczny). Razem 236 testów.

### Zmienione
- Narzędzia #11 i #12 linkują do nowych kalkulatorów `/refinansowanie-kredytu` i `/kalkulator-ppk` (sitemap portalu,
  odczyt 21.12.2026).

## [1.1.0] – 2026-12-21

### Dodane
- **#11 `refinansowanie_kredytu_pl`** (moduł `refinansowanie.py`, logika z badania 04): różnica raty, koszty
  przeniesienia (sąd 300 zł, PCC 19 zł, wycena 700 zł, pomost +1 pp × 3 mies., prowizja, inne), rekompensata z art. 40
  ustawy o kredycie hipotecznym (zmienna stopa: do 36. mies., min(odsetki za rok, 3%); stała: koszt banku), miesiąc
  zwrotu i oszczędność do końca. 400 tys. zł, 20 lat, 7,02% → 6,02%: −236 zł, 9. miesiąc, 54 539 zł.
- **#12 `ppk_zostac_czy_zwrot_pl`**: w kieszeni bez PPK, wartość konta, zwrot przed 60. (art. 105), przewaga nad
  wypisaniem; `ppk.zwrot_przed_60()` jako jedna funkcja art. 105 dla obu narzędzi PPK.
- `tests/test_zlote_refi_ppk.py`: 18 złotych przypadków (karty 04 i 02 1:1, rachunek ręczny).
- Stałe prawne kredytu (wpis 200 zł, wykreślenie 100 zł, PCC 19 zł, 3%, 36 mies.) w sekcji „STAŁE PRAWNE” `oki.py`.

### Zmienione
- Testy liczby narzędzi czytają jedną stałą `LICZBA_NARZEDZI`; wersja serwera z `__version__`. Razem 198 testów.

## [1.0.0] – 2026-12-19

Pierwsze wydanie publiczne (GitHub, katalogi MCP).

### Dodane
- **Lejek do portalu:** każde z 10 narzędzi kończy odpowiedź polem `policz_w_przegladarce` i ostatnią uwagą
  „Policz w przeglądarce: https://policzfinanse.pl/<kalkulator>” (mapa narzędzie → kalkulator w
  `SCIEZKI_PORTALU`). `PORTAL` to sam adres, zgodny z `podmien_domene.py`.
- **Złote testy** `tests/test_zlote_ustawa_mf.py` (26 przypadków): liczby policzone ręcznie z ustawy OKI (art. 23,
  25, 26, 43: 0,85%, 0,71%, limity 25 i 100 tys. zł, ETF zagraniczny od 1. zł, 75 tys. zł na 4%: 425 zł OKI vs
  380 zł Belki, progi 4,47% i 3,74%), ustawy o IKE/IKZE (art. 13, 13a, 34, 34a: wiek 60/55/65, 5 lat
  kalendarzowych, limity 30 099 zł i 12 039,60 zł z jednej podstawy 10 033 zł) i oferty MF z grudnia 2026
  (opłaty EDO 3 zł, COI 2 zł, TOS 1 zł, ROR 0,50 zł i ich pułapy do wysokości odsetek).
- `oki.wyplata_ike_mozliwa()` i `oki.wyplata_ikze_mozliwa()`: warunki wypłaty z art. 34 i 34a.
- `tests/test_lejek_portal.py`, `README_EN.md`, `SECURITY.md`, `examples/claude_desktop_config.json`,
  `examples/10_PRZYKLADOWYCH_PROMPTOW.md`, `docs/GITHUB_LAUNCH_KIT.md`. Razem 174 testy.

### Zmienione
- Stałe prawne (0,85%, 0,71%, 25 000, 100 000, 30 099, 12 039,60, 18 059,40 zł) tylko w sekcji „STAŁE PRAWNE”
  w `oki.py`; `obligacje.py` i `kredyt.py` je importują. Test odrzuca stałą wpisaną gdzie indziej i limity z 2025–2026.
- README: sekcja „W przeglądarce, bez instalacji”, opis złotych testów, adres repozytorium.

## [0.2.0] – 2026-12-18

### Dodane
- `policz_zamiane_obligacji`: czy zerwać starą serię obligacji skarbowych (dowolny stan: miesiące od zakupu,
  oprocentowanie rozpoczętych okresów, marża i opłata z listu emisyjnego) i kupić nową z oferty MF z grudnia 2026.
  Koszt zerwania (opłata + Belka), obie ścieżki na gotówkę do wykupu starej serii, miesiąc break-even. Zgodne 1:1
  z porównywarką obligacji w każdym miesiącu i z przykładem MF ze strony EDO (101,75 zł).
- `policz_emeryture_swr_pln`: kapitał na wypłatę na rękę (IKE albo zwykłe konto z Belką od udziału zysku), czas
  dojścia, przeżywalność 30 lat w 69 oknach 1928–1996 (USA: S&P 500 z dywidendami, Damodaran; CPI-U, FRED) i SAFEMAX
  dla 100/0, 80/20, 60/40, 50/50 (3,52% / 3,99% / 4,20% / 4,23%). Port 1:1 z kalkulatora #13.
- `policz_ppk_zostac_czy_wypisac`: PPK z ustawy (tekst jednolity Dz.U. 2026 poz. 192, art. 26, 27, 31, 32, 49, 99,
  105): wpłaty 2% + 1,5%, PIT od wpłaty pracodawcy, 250 zł powitalnej i 240 zł dopłaty z progiem 3,5% × 6 ×
  minimalne (2027: 1 039,50 zł), do 60. r.ż. vs zwrot przed 60. (30% do ZUS, dopłaty do Funduszu Pracy, Belka) vs
  wypisanie i samodzielny ETF.
- Dane `dane/usa_1928_2025.json` (98 lat) ze źródłami.
- CI na GitHub Actions: pytest na Pythonie 3.10, 3.11, 3.12, test serwera po stdio i artefakt `.zip` Skilla.
- `scripts/zbuduj_skill_zip.py`: deterministyczny ZIP Skilla (stała data, LF), sprawdzany w testach i CI.
- `CONTRIBUTING.md`, szablony zgłoszeń (błąd w wyliczeniu, nowy przepis), `.gitattributes`.
- 56 nowych testów (razem 136), w tym każde z 10 narzędzi przez klienta oficjalnego SDK `mcp`.

### Zmienione
- Skill `finanse-pl-2027`: sekcje o zerwaniu obligacji, PPK i bezpiecznej stopie wypłat, nowe wzory, tabela 10 narzędzi.
- README: tabela 10 narzędzi, 8 przykładowych promptów, Quick Demo z prawdziwym wywołaniem JSON.

## [0.1.0] – 2026-12-18

### Dodane
- Serwer MCP po stdio bez zależności (JSON-RPC 2.0, rewizje 2024-11-05 … 2025-11-25 i bezstanowa 2026-07-28).
- 7 narzędzi: `policz_oki_2027`, `sprawdz_aktywo_w_oki`, `kolejnosc_kont_2027`, `porownaj_obligacje_skarbowe`,
  `nadplata_kredytu_vs_etf`, `policz_rebalancing_bez_belki`, `wyciagnij_koszty_z_kid`.
- Skill `finanse-pl-2027` i `dist/finanse-pl-2027.zip`; 80 testów.
