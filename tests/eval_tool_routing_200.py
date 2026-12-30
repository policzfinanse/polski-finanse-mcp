"""200 zwykłych pytań po polsku i narzędzie, które powinno odpowiedzieć jako pierwsze.

Po dwa pytania na każde narzędzie. Autor pytań i słownika jest ten sam, więc ten test pilnuje, żeby zmiana opisu nic nie
zepsuła, ale nie mówi, jak dobrze dobór działa u obcych ludzi. Na prawdziwych komentarzach wynik jest wyraźnie niższy.
Uruchomienie: python tests/eval_tool_routing_200.py
"""
from __future__ import annotations

import sys
from pathlib import Path

PYTANIA = [  # narzędzie, pytanie A, pytanie B
    ("policz_oki_2027", "Mam 180 tys. zł na OKI, ile podatku zapłacę za 2027?", "jaki podatek wyjdzie mi z OKI jak trzymam tam średnio 250 000"),
    ("sprawdz_aktywo_w_oki", "czy VWCE mogę trzymać na OKI i czy jest zwolniony", "Czy złoto w ETC wejdzie na OKI?"),
    ("kolejnosc_kont_2027", "Dostałem premię 40 tysięcy, najpierw IKE czy IKZE czy OKI?", "mam jednorazowo 60 tys, na które konto to wpłacić"),
    ("porownaj_obligacje_skarbowe", "Które obligacje skarbowe kupić na 3 lata?", "lepiej wziąć COI czy lokatę w banku na cztery lata"),
    ("nadplata_kredytu_vs_etf", "Mam 1000 zł nadwyżki, nadpłacać kredyt czy inwestować w ETF?", "czy lepiej spłacać hipotekę szybciej czy wrzucać na giełdę"),
    ("policz_rebalancing_bez_belki", "Mam za dużo akcji w portfelu, jak rozdzielić dopłatę 5000 żeby wrócić do 80/20 bez sprzedawania", "jak wyrównać portfel nową wpłatą"),
    ("wyciagnij_koszty_z_kid", "Wklejam kartę KID funduszu, wyciągnij z niej koszty", "mam pdf z dokumentem KID, jakie tam są opłaty"),
    ("policz_zamiane_obligacji", "Po ilu miesiącach zwróci mi się zamiana obligacji na nowe?", "od którego miesiąca zamiana EDO na nową serię zaczyna być na plus, marża 1,25"),
    ("policz_emeryture_swr_pln", "Ile muszę mieć, żeby wypłacać 5000 zł miesięcznie i nie pracować?", "ile kapitału trzeba, żeby żyć z portfela za 7 tys. na miesiąc"),
    ("policz_ppk_zostac_czy_wypisac", "Zostać w PPK czy się wypisać?", "czy PPK się w ogóle opłaca przy pensji 8000 brutto"),
    ("refinansowanie_kredytu_pl", "Inny bank daje mi 6,1% zamiast 7,8%, warto przenieść kredyt?", "czy opłaca się zmienić bank z hipoteką, zostało 320 tys"),
    ("ppk_zostac_czy_zwrot_pl", "Ile dostanę na rękę, jak wypłacę PPK po 5 latach?", "chcę wyjąć kasę z PPK wcześniej, ile mi zostanie"),
    ("osiemset_plus_18_lat_pl", "Ile będzie miało dziecko na osiemnastkę, jak będę odkładać całe 800+?", "co miesiąc odkładam 800 plus córki, ile uzbieramy do 18"),
    ("koszt_czekania_start_pl", "Ile stracę, jak zacznę inwestować dopiero za 5 lat?", "mam 28 lat i zwlekam z odkładaniem, co mnie to kosztuje"),
    ("auto_nowe_vs_uzywane_pl", "Kupić nowe auto z salonu czy trzyletnie?", "używany czy nowy samochód, co wyjdzie taniej po 10 latach"),
    ("pit38_fifo_pl", "Kupowałem te same akcje w kilku transzach, które sprzedałem jako pierwsze?", "jak działa FIFO przy moich zakupach akcji"),
    ("dywidenda_zagraniczna_wht_pl", "ile dopłacę w Polsce z dywidendy Apple?", "Dostałem 200 dolarów dywidendy z USA, pobrali 15%, co dalej z podatkiem"),
    ("cztery_piate_etatu_pl", "Ile stracę przechodząc na 4/5 etatu przy 9000 brutto?", "chcę mieć wolne piątki, ile mniej zarobię"),
    ("oplata_tfi_vs_etf_i_acc_dist_pl", "Ile zabierze mi opłata 2% rocznie przez 30 lat?", "ETF akumulujący czy dystrybuujący, jaka różnica po 20 latach"),
    ("kalkulator_uop_vs_jdg_2027", "Mam 14 tys. brutto na etacie, ile faktury na B2B żeby było tyle samo?", "firma proponuje mi przejście na b2b, opłaca się?"),
    ("luka_emerytalna_zus", "Mam 35 lat, ile odkładać żeby na emeryturze mieć 5000 na rękę?", "ile miesięcznie dołożyć samemu do emerytury z ZUS"),
    ("porownaj_etf_pl", "VWCE czy CSPX, który tańszy?", "jaki ETF na cały świat ma najniższą opłatę"),
    ("optymalizuj_kolejnosc_kont", "Odkładam 2000 zł miesięcznie, jak to dzielić między IKE, IKZE i OKI?", "w jakiej kolejności co miesiąc wpłacać na poduszkę, IKZE i resztę"),
    ("zerwij_czy_trzymaj_obligacje", "Mam obligacje, wykupić je i dać na lokatę 5%?", "trzymać stare obligacje czy lokata wypadnie lepiej, mam list emisyjny"),
    ("wynajem_vs_etf", "Kawalerka na wynajem za 450 tys. czy ETF?", "czy lepiej kupić mieszkanie i wynajmować czy włożyć w giełdę"),
    ("sprawdz_fundusz_tfi", "Mój fundusz zarobił 45% przez 5 lat, wygrał z indeksem?", "wynik funduszu z banku to 30% za 3 lata, dobrze czy słabo na tle indeksu"),
    ("ceny_mieszkan_miasto", "Ile kosztuje metr mieszkania w Krakowie?", "o ile podrożały mieszkania w Gdańsku przez 5 lat"),
    ("policz_dywidendy_vs_etf", "Spółki dywidendowe czy zwykły ETF?", "ile muszę mieć, żeby żyć z dywidend 3000 zł miesięcznie"),
    ("policz_rsu_espp", "Dostałem RSU od amerykańskiego pracodawcy, jaki podatek?", "firma dała mi akcje z rabatem 15% w ESPP, ile podatku"),
    ("policz_leasing_co2_2027", "Leasing czy gotówka na auto za 180 tys. na firmę?", "biorę samochód na firmę, ile wrzucę w koszty przy limicie 100 tys."),
    ("policz_luke_zus", "Urodziłam się w 1990, jaka będzie moja emerytura z ZUS?", "rocznik 1985, zarobki 9000, ile dostanę z ZUS"),
    ("policz_koszt_auta_tco", "Ile naprawdę kosztuje mnie auto miesięcznie?", "jaki jest koszt kilometra mojego samochodu z paliwem i ubezpieczeniem"),
    ("koszt_brokera_ike_ikze_oki", "U którego brokera najtaniej kupować ETF na IKE?", "jaka prowizja za zakup za 1000 zł w różnych biurach maklerskich"),
    ("ulga_na_powrot", "Wracam z Niemiec po 6 latach, czy zapłacę PIT?", "przeprowadzam się do Polski z Anglii, jest jakaś ulga"),
    ("podatki_pensja_2027", "Ile na rękę z 10 000 brutto w 2027?", "umowa zlecenie 6000, ile dostanę do ręki"),
    ("krach_historyczny_pln", "Co by było, gdybym zaczął inwestować w 2008?", "jakbym wszedł na szczycie w 2000 roku, to ile bym dziś miał"),
    ("kolejnosc_zwrotow_emerytura", "Co jeśli giełda spadnie zaraz po moim przejściu na emeryturę?", "boję się słabych lat na początku emerytury, czy bufor w obligacjach pomoże"),
    ("coast_fire_pl", "Kiedy mogę przestać wpłacać i tylko czekać do emerytury?", "mam 38 lat i 300 tys., czy już nie muszę nic dokładać"),
    ("obligacje_drabina", "Jak rozłożyć 50 tys. na obligacje z różnymi terminami?", "chcę kupować obligacje co miesiąc, żeby potem co miesiąc coś się kończyło"),
    ("kolejnosc_wyplat_emerytura_60_90", "Z którego konta wypłacać najpierw po 60: IKE, IKZE czy zwykłego?", "jestem na emeryturze, z czego brać pieniądze najpierw żeby zapłacić mniej podatku"),
    ("prog_odwrocenia_porownania", "Przy jakim zwrocie ETF-u nadpłata i inwestowanie wychodzą na zero?", "przy jakiej wartości te dwa warianty dają tyle samo"),
    ("majatek_netto_percentyl_nbp", "Mam 600 tys. majątku, to dużo na tle Polaków?", "ile majątku mają przeciętnie gospodarstwa w Polsce"),
    ("polska_vs_ue_eurostat", "Czy Polacy oszczędzają mniej niż Niemcy?", "jak wypada Polska na tle średniej unijnej w PKB na osobę"),
    ("percentyl_zarobkow_gus", "Zarabiam 9500 brutto, ile osób w Polsce zarabia mniej?", "czy 7 tysięcy brutto to dobra pensja"),
    ("powiat_finanse_gus", "Jakie są zarobki i bezrobocie w powiecie mieleckim?", "pokaż mi dane o moim powiecie, nowosądecki"),
    ("marza_bankow_nbp", "Ile banki zarabiają na różnicy między lokatą a kredytem?", "jakie jest teraz średnie oprocentowanie lokat w Polsce"),
    ("czy_dostales_podwyzke_gus", "W 2019 zarabiałem 5000, teraz 7500, czy to realna podwyżka?", "czy moja pensja nadążyła za inflacją"),
    ("koszt_godziny_zycia", "Ile godzin pracy kosztuje mnie iPhone za 6000?", "ile dni muszę pracować na te buty, zarabiam 5200 na rękę"),
    ("kula_sniezna_vs_lawina", "Mam trzy długi, który spłacać najpierw?", "karta kredytowa, chwilówka i kredyt gotówkowy, jak z tego wyjść najszybciej"),
    ("koszty_tfi_oficjalne_kid", "Ile kosztują fundusze w Polsce, czy 1,9% to dużo?", "jaka jest typowa opłata TFI akcyjnego"),
    ("jdg_vs_spolka_2027", "Zostać na JDG czy założyć spółkę z o.o.?", "czy przy 40 tys. zysku miesięcznie warto estoński CIT"),
    ("timing_vs_dca_pln", "Czekać na spadki czy kupować co miesiąc?", "giełda jest wysoko, wejść teraz czy poczekać na korektę"),
    ("anatomia_pensji_klin_pl", "Szef daje 1000 zł brutto podwyżki, ile zostanie z niej na rękę?", "ile naprawdę płaci za mnie pracodawca przy 8000 brutto"),
    ("limit_30_krotnosci_miesiace", "W którym miesiącu przestanę płacić składki emerytalne przy 32 tys. brutto?", "dlaczego pod koniec roku mam większą wypłatę, czy to 30-krotność"),
    ("ryczalt_zdrowotna_klif_2027", "Jestem na ryczałcie i przekroczę 300 tys. przychodu, co ze zdrowotną?", "zbliżam się do progu 60 tysięcy na ryczałcie, ile dopłacę składki"),
    ("dzialalnosc_nierejestrowana_limit_2027", "Dorabiam szyciem, ile mogę zarobić bez zakładania firmy?", "jaki przychód bez rejestracji działalności w kwartale"),
    ("darowizna_spadek_sdz2", "Dostałem od dziadka 80 tys., czy muszę coś zgłosić?", "ciocia zapisała mi w spadku 150 tysięcy, jaki podatek"),
    ("ulga_mieszkaniowa_5_lat", "Sprzedaję mieszkanie po 3 latach, jaki podatek?", "sprzedałam mieszkanie przed upływem 5 lat i kupuję większe, co z podatkiem"),
    ("obligacje_zamiana_starej_serii", "czy opłaca się zerwać EDO z 2024?", "Mam COI0628, 100 sztuk, ile dostanę za nie dziś?"),
    ("powiat_porownaj_380", "Porównaj powiat wołomiński i piaseczyński", "gdzie lepiej żyć, powiat krakowski czy wielicki"),
    ("koszt_dziecka_0_18_pl", "Ile kosztuje wychowanie dziecka do osiemnastki?", "czy stać nas na drugie dziecko, ile to wychodzi razem"),
    ("sprawdz_rade_empirycznie", "Podobno złoto chroni przed inflacją, to prawda?", "wszyscy mówią, że nieruchomości nigdy nie tanieją, czy to mit"),
    ("para_wspolny_pit_i_limity_2027", "Żona jest na macierzyńskim, rozliczyć się razem?", "ile zyskamy na wspólnym rozliczeniu, ja 15 tys. mąż 5 tys."),
    ("cfo_tlh_multi_broker_fifo", "Co sprzedać ze stratą przed końcem roku, żeby zapłacić mniej Belki?", "mam zyski u jednego brokera i stratę u drugiego, jak obniżyć podatek przed 31 grudnia"),
    ("cfo_nieruchomosc_wynajem_vs_etf", "Jaki XIRR wyjdzie z mieszkania na kredyt z 20% wkładu?", "ile procent rocznie zarabia moja gotówka włożona w mieszkanie na kredyt, policz ROE"),
    ("cfo_kalendarz_plynnosci_12m", "W którym miesiącu zabraknie mi pieniędzy, jak w lipcu wakacje a we wrześniu OC?", "rozpisz mi najbliższe 12 miesięcy wydatków i stan konta"),
    ("cfo_stress_test_rodziny", "Na ile starczy nam pieniędzy, jak stracę pracę?", "czy nasz budżet wytrzyma, gdy mąż ciężko zachoruje"),
    ("cfo_kolejnosc_wyplat_emerytura", "Co mi da przejście na emeryturę 2 lata później?", "czy warto pracować dłużej, do 67, zamiast brać ZUS od razu"),
    ("cfo_czy_stac_mnie", "Czy stać mnie na wakacje za 12 tys.?", "mogę sobie pozwolić na telewizor za 7000, mam 20 tys. oszczędności"),
    ("cfo_optymalizuj_3_ruchy", "Od czego zacząć porządki w finansach?", "przejrzyj moją sytuację i powiedz, co poprawić najpierw, żeby najwięcej zyskać"),
    ("policz_regule_pl", "Uruchom funkcję pit_skala z pakietu reguł dla 150000", "wywołaj surową regułę zus_firma na 2027"),
    ("symulacja_monte_carlo_portfela_pl", "Jaka szansa, że za 20 lat uzbieram milion?", "zrób Monte Carlo dla 70% akcji i 30% obligacji"),
    ("backtest_portfela_pln_1995_2026", "Jak wypadł portfel 60/40 od 1995 roku?", "jakie było najgorsze 15 lat w historii dla portfela z obligacjami i akcjami"),
    ("wrazliwosc_tornado_pl", "Co ma największy wpływ na mój plan oszczędzania: opłata, zwrot czy czas?", "które założenie najmocniej zmienia wynik mojego odkładania"),
    ("cztery_czarne_labedzie_pl", "Ile straciłby mój portfel 80/20 w 2008?", "jak długo portfel odrabiał straty po krachach w 2000 i 2020"),
    ("pit38_pelny_nbp_d1_pl", "Jak rozliczyć PIT-38 za sprzedaż ETF w euro i dywidendy?", "sprzedałem akcje w dolarach, muszę złożyć pit z giełdy za cały rok"),
    ("kurs_nbp_d1_pl", "Jaki kurs NBP wziąć dla sprzedaży 14 marca 2026?", "kurs dolara z dnia poprzedniego dla 5 maja 2025"),
    ("strata_gieldowa_5_lat_pl", "Mam stratę z giełdy z 2024, jak ją odliczyć?", "w zeszłym roku straciłem 12 tys. na akcjach, kiedy najlepiej to rozliczyć"),
    ("plan_darowizn_grupa_zero", "Dostałam pieniądze od rodziców i dziadków na wesele, co zgłosić?", "mama dała 30 tys., tata 20 tys., czy to osobne darowizny"),
    ("renta_wdowia_2027", "Mąż zmarł, ile dostanę renty wdowiej?", "mam swoją emeryturę 2400, a po mężu byłoby 3500, co wybrać jako wdowa"),
    ("subkonto_jdg_2027", "Ile odłożyć z każdej faktury na VAT i ZUS?", "klient zapłacił 12 tys., jaką część przelać na konto na podatki"),
    ("jdg_formy_opodatkowania_2027", "Liniowy czy ryczałt przy 200 tys. przychodu?", "mam firmę, jaka forma podatku wyjdzie najtaniej na 2027"),
    ("zus_jdg_etapy_2027", "Zakładam firmę, ile ZUS-u przez pierwsze lata?", "kończy mi się ulga na start, jakie będą składki dalej"),
    ("straznik_oki_25k_100k", "Ile jeszcze mogę dopłacić na OKI, żeby nie zapłacić podatku?", "mam 92 tys. w inwestycjach na OKI, zmieszczę się w limicie do końca roku?"),
    ("oki_czy_belka_prog", "OKI czy zwykłe konto maklerskie, co lepsze?", "od jakiego zysku OKI wygrywa z podatkiem Belki"),
    ("rolowanie_obligacji_mf_prog", "Jaka marża nowej serii EDO, żeby rolowanie miało sens?", "przy jakiej marży zamienić COI na nowe"),
    ("stopa_ror_dor_dzien_nbp", "Kiedy obniżka stóp wejdzie do moich obligacji ROR?", "ile odsetek dadzą DOR w kolejnych miesiącach po decyzji RPP"),
    ("symulator_ustawy_pl", "Co by mi dała kwota wolna 60 tysięcy?", "gdyby zlikwidowali podatek Belki, ile bym zyskał"),
    ("podatki_2020_2027_pl", "Ile zostawało z 10 000 brutto przed Polskim Ładem, a ile teraz?", "jak zmieniły się podatki od mojej pensji od 2020"),
    ("stala_prawna_pl", "Ile wynosi limit IKE w 2027?", "jaki był drugi próg podatkowy w 2021 i z jakiego przepisu"),
    ("harmonogram_kredytu_pl", "Jaka rata przy kredycie 400 tys. na 25 lat i 7%?", "raty równe czy malejące, ile zapłacę odsetek"),
    ("wczesniejsza_splata_rekompensata_pl", "Ile bank weźmie za wcześniejszą spłatę hipoteki po 2 latach?", "czy jest kara za nadpłatę kredytu ze zmiennym oprocentowaniem"),
    ("rrso_raty_pl", "Pożyczka 5000, rata 480 przez 12 miesięcy, ile to RRSO?", "lodówka na raty 0% z ubezpieczeniem, ile naprawdę kosztuje"),
    ("cel_oszczedzania_pl", "Ile odkładać, żeby za 5 lat mieć 100 tys. na wkład własny?", "chcę uzbierać na auto 60 tysięcy w 3 lata"),
    ("wyplata_przed_czasem_ike_ikze_ppk", "Potrzebuję pieniędzy, lepiej zerwać IKE czy IKZE?", "ile stracę, jak zlikwiduję IKZE przed 65"),
    ("ulga_ikze_zwrot_pl", "Wpłacę 10 tys. na IKZE, ile dostanę zwrotu?", "jaka ulga za IKZE przy pensji 13 tysięcy"),
    ("wyniki_badan_polska", "Co wyszło w waszym badaniu mieszkania kontra giełda?", "pokaż wyniki badania o frankowiczach"),
    ("sprawdz_gmine_pl", "Jak zadłużona jest gmina Kleszczów?", "czy moja gmina się wyludnia, Hajnówka"),
    ("rownowaznik_pensji_18_miast", "ile w Warszawie żeby żyć jak za 6000 w Lublinie?", "mam ofertę pracy we Wrocławiu, teraz zarabiam 7000 w Rzeszowie, ile musieliby dać"),
    ("na_co_ida_moje_podatki_2027", "Ile z moich podatków idzie na wojsko?", "na co państwo wydaje to, co mi zabiera z pensji"),
    ("kolejnosc_krokow_2027", "Mam dług na karcie i trochę oszczędności, co najpierw?", "spłacać dług czy inwestować, od czego zacząć"),
    ("wczesniejsza_emerytura_45_95_pl", "Czy mogę przestać pracować w wieku 55 lat?", "do jakiego wieku starczy mi oszczędności, jeśli rzucę pracę w wieku 50"),
    ("przerwa_w_pracy_pl", "Ile odłożyć na pół roku bez pracy?", "sabbatical na 4 miesiące, ile to kosztuje"),
    ("zasilek_macierzynski_2027_pl", "Ile dostanę na macierzyńskim przy 9 tysiącach brutto?", "lepiej wniosek w 21 dni i 81,5% czy 100 i 70"),
    ("plan_wplat_na_emeryture_pl", "Zabraknie mi 2000 zł na emeryturze, ile wpłacać na PPK, IKZE i IKE?", "jak rozłożyć wpłaty między IKZE, IKE i OKI, żeby dołożyć sobie do emerytury 1500 miesięcznie"),
    ("stala_czy_zmienna_stopa_pl", "Kredyt 500 tysięcy: lepsza stała 6,3% czy zmienna 7%?", "o ile muszą spaść stopy, żeby zmienna się opłaciła"),
    ("cenniki_etf_prowizja_pl", "Wpłacam 200 zł, prowizja minimum 19 zł. Kupować ETF co miesiąc czy co kwartał?", "ile zje mi prowizja minimalna przy małych wpłatach na ETF"),
    ("gdzie_trzymac_pieniadze_horyzont_pl", "Gdzie trzymać pieniądze na remont za rok?", "pieniądze będą potrzebne za 3 lata, gdzie je włożyć"),
    ("sciezka_pierwsze_mieszkanie_pl", "Kupuję pierwsze mieszkanie za 600 tys., od czego zacząć?", "chcę się przygotować do zakupu mieszkania krok po kroku"),
    ("sciezka_etat_na_b2b_pl", "Szef proponuje przejście na B2B, co muszę policzyć przed podpisaniem umowy?", "przechodzę z etatu na własną firmę, od czego zacząć"),
    ("sciezka_wolna_gotowka_30_dni_pl", "Dostałam spadek 150 tys., co zrobić z pieniędzmi?", "mam wolne 100 tysięcy, jak podzielić taką kwotę"),
    ("sciezka_pierwsze_inwestowanie_pl", "Nigdy nie inwestowałem, od czego zacząć?", "pierwsze kroki z inwestowaniem przy 500 zł miesięcznie"),
    ("sciezka_rodzina_i_dziecko_pl", "Spodziewamy się dziecka, jak przygotować finanse?", "dziecko w drodze, plan pieniędzy dla rodziny"),
    ("pobierz_badanie", "Pokaż badanie nr 21 ze źródłami", "spis badań i lista źródeł badania 25"),
    ("pit_z_ulgami_2027", "Mam etat 9000 brutto, dwoje dzieci i wpłacam na IKZE. Ile wyniesie mój PIT z tymi ulgami?", "ulga na dzieci i ulga termomodernizacyjna razem na etacie"),
    ("podatek_od_najmu_2027", "Wynajmuję mieszkanie za 3000 zł miesięcznie, jaki podatek zapłacę?", "ryczałt od najmu dwóch mieszkań w małżeństwie, 230 tysięcy rocznie"),
    ("pit38_z_podsumowania_2027", "Mam 5000 zł straty z akcji i dywidendy z USA, ile wyjdzie w PIT-38?", "znam już roczny wynik z giełdy i dywidendy, policz sam podatek"),
    ("archiwum_stop_kursow_zlota_pl", "Ile kosztował frank w lipcu 2008?", "jaki był WIBOR 3M w październiku 2022"),
    ("waloryzacja_konta_zus_pl", "Ile urosły składki zapisane w ZUS od 2015 roku?", "waloryzacja subkonta w ZUS, 100 tysięcy od 2012 roku"),
    ("kryptowaluty_pit38_lata_pl", "Kupiłem bitcoina w 2024, sprzedaję w 2027, jaki podatek?", "ile zapłacę od kryptowalut, gdy zakup był kilka lat temu"),
    ("sprzedaz_zlota_i_rzeczy_pl", "Kiedy mogę sprzedać złotą sztabkę bez podatku?", "sprzedaję auto po czterech miesiącach, czy zapłacę podatek"),
    ("roczna_skladka_zdrowotna_2027", "Ile dopłacę zdrowotnej w rocznym rozliczeniu przy 120 tysiącach dochodu na skali?", "czy dostanę zwrot składki zdrowotnej na liniowym"),
    ("odsetki_za_zwloke_pl", "Zapłaciłem podatek dwa miesiące po terminie, ile odsetek?", "spóźniłem się z ZUS o 90 dni, ile dopłacę odsetek"),
    ("terminy_finansowe_2027_pl", "Do kiedy trzeba złożyć PIT w 2027 roku?", "termin ZUS wypada w sobotę, kiedy zapłacić"),
    ("spadek_bez_testamentu_i_zachowek_pl", "Ojciec pominął mnie w testamencie, ile zachowku mi się należy?", "kto dziedziczy bez testamentu, gdy jest żona i dwoje dzieci"),
    ("zweryfikuj_stawke_2027", "Czy to prawda, że limit IKZE wynosi 12 039,60 zł? Daj cytat z ustawy", "zweryfikuj stawkę podatku od najmu z cytatem z Dziennika Ustaw"),
    ("oblicz_od_celu", "Ile nadpłacać, żeby spłacić kredyt 10 lat szybciej?", "ile odkładać, żeby mieć poduszkę za 8 miesięcy"),
    ("sciezka_emerytura_po_45_pl", "Mam 50 lat i nic na emeryturę, jaki plan?", "czy po 45 roku życia zdążę odłożyć na emeryturę krok po kroku"),
]


def wynik(zestaw: str = "AB") -> tuple[int, int, list]:
    from finanse_pl_mcp.wybor import wybierz
    zle, ile = [], 0
    for nazwa, a, b in PYTANIA:
        for znak, p in (("A", a), ("B", b)):
            if znak in zestaw:
                ile += 1
                w = wybierz(p)
                if not w or w[0][0] != nazwa:
                    zle.append((znak, p, nazwa, w))
    return ile - len(zle), ile, zle


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
    for z in ("A", "B", "AB"):
        dobre, ile, zle = wynik(z)
        print(f"{z}: {dobre}/{ile} = {100 * dobre / ile:.1f}%")
    for x in zle:
        print(x)
