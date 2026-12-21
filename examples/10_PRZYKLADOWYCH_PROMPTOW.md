# 10 przykładowych promptów z prawdziwym wyjściem

Wpisz pytanie w Claude Desktop, Claude Code albo Cursorze z podpiętym `finanse-pl`. Model wybiera narzędzie
i podaje wynik z polami `zrodla`, `stan_danych` i `klauzula`. Niżej: pytanie, wywołanie, jakie powstaje, i
kluczowe liczby z prawdziwej odpowiedzi serwera v1.0.0 (stan danych 18.12.2026, kwoty zaokrąglone do złotych).
Stała stopa zwrotu i inflacja to założenia przykładu, nie prognoza. Materiał edukacyjny, nie porada (KNF/ESMA).

Każda odpowiedź kończy się linkiem „Policz w przeglądarce”, żeby sprawdzić to samo na portalu bez AI.

---

### 1. „Mam średnio 30 tys. zł na koncie oszczędnościowym OKI, 90 tys. zł w polskich akcjach i 40 tys. zł w ETF na cały świat. Ile zapłacę podatku za 2027 i 2028?”

`policz_oki_2027 {"srednia_oki25": 30000, "srednia_oki100": 90000, "srednia_bez_zwolnienia": 40000}`

- Zwolnione: 25 000 zł (OKI 25) + 75 000 zł (OKI 100), razem 100 000 zł: limity się nie sumują (art. 26 ust. 2).
- Podstawa 60 000 zł, podatek 2027: **510 zł** (0,85%), 2028+: **426 zł** (0,71% przy NBP 3,75%, założenie).
- Policz w przeglądarce: https://kalkulatory.pages.dev/kalkulator-oki-2027

### 2. „Czy BETA ETF S&P 500 PLN-Hedged jest zwolniony na OKI? Podaj artykuł.”

`sprawdz_aktywo_w_oki {"aktywo": "BETA ETF S&P 500 PLN-Hedged"}`

- Koszyk **OKI Ø** (bez zwolnienia): art. 26 ust. 1 pkt 2 lit. b, w statucie brak klauzuli 70% (statut 26.05.2026).
- Wolno go trzymać na OKI, ale podatek liczy się od pierwszej złotówki.
- Policz w przeglądarce: https://kalkulatory.pages.dev/porownywarka-etf

### 3. „Mam 200 tys. zł i 32% PIT. Wszystko na OKI czy IKZE → IKE → OKI? Porównaj po 10 i 20 latach przy 8%.”

`kolejnosc_kont_2027 {"kwota": 200000, "prog_pit": 32, "stopa_zwrotu": 8}`

- 10 lat: wszystko na OKI 409 541 zł, IKZE → IKE → OKI → zwykłe 418 198 zł.
- 20 lat: 826 248 zł vs **865 207 zł** (najlepsza kolejność); samo zwykłe konto 793 075 zł.
- Policz w przeglądarce: https://kalkulatory.pages.dev/rentgen-2027

### 4. „Mam 20 tys. zł na 3 lata, inflacja około 3,5%. Które obligacje skarbowe dadzą najwięcej?”

`porownaj_obligacje_skarbowe {"kwota": 20000, "horyzont_lata": 3, "inflacja": 3.5}`

- Zwykłe konto po Belce: EDO 22 310 zł, TOS 22 234 zł, ROR 22 006 zł, COI 21 990 zł (ROD 22 536 zł i ROS
  22 409 zł tylko dla uprawnionych do 800+).
- Na OKI 25 bez podatku, bo 20 000 zł mieści się w limicie 25 000 zł: EDO 22 851 zł, TOS 22 758 zł.
- Policz w przeglądarce: https://kalkulatory.pages.dev/obligacje-skarbowe

### 5. „Kredyt 400 tys. zł, 6,5%, 25 lat, mogę dokładać 1000 zł miesięcznie. Nadpłacać czy inwestować w ETF?”

`nadplata_kredytu_vs_etf {"saldo_kredytu": 400000, "oprocentowanie": 6.5, "lata_do_konca": 25, "nadwyzka_miesieczna": 1000}`

- Rata 2 701 zł. Nadpłata skraca kredyt o 136 miesięcy i oszczędza 206 987 zł odsetek.
- Po 25 latach przy założonych 8% ETF: nadpłata, a potem ETF 764 039 zł, rata i ETF od razu 827 331 zł.
- Próg zwrotu ETF: 6,5% ÷ 0,81 = 8,02% (Belka na bieżąco), 7,14% przy Belce raz przy sprzedaży. ETF ma ryzyko, nadpłata nie.
- Policz w przeglądarce: https://kalkulatory.pages.dev/nadplata-kredytu

### 6. „Mam 70 tys. zł w ETF na świat, 20 tys. zł w EDO i 10 tys. zł w złocie, cel 60/30/10. Gdzie wpłacić 5000 zł?”

`policz_rebalancing_bez_belki {"portfel": [...], "doplata": 5000}`

- Całe **5 000 zł w EDO**, 0 zł w ETF i złoto. Największe odchylenie spada z 10 do 6,7 pp, bez sprzedaży i bez Belki.
- Policz w przeglądarce: https://kalkulatory.pages.dev/rebalancing

### 7. „Wklejam koszty z KID mojego funduszu: koszty bieżące 2,15%, transakcyjne 0,10%. Ile mnie to kosztuje przy 50 tys. zł?”

`wyciagnij_koszty_z_kid {"tekst": "Koszty bieżące: 2,15% ... Koszty transakcji 0,10% ...", "kwota": 50000}`

- Koszt roczny 2,25%. Przy założonych 8% brutto fundusz zjada **21 217 zł** po 10 latach i **81 971 zł** po 20
  latach w porównaniu z ETF-em 0,07%.
- Policz w przeglądarce: https://kalkulatory.pages.dev/audytor-kid

### 8. „Mam 200 sztuk EDO kupionych 2,5 roku temu z marżą 1,25%, lata 7,25%, 6,25%, 5%. Zerwać i kupić nowe EDO?”

`policz_zamiane_obligacji {"stara_kod": "EDO", "sztuk": 200, "miesiace_od_zakupu": 30, "oprocentowanie_okresow": [7.25, 6.25, 5.0], "marza_starej": 1.25, "oplata_wykupu_starej_zl": 2}`

- Zerwanie dziś kosztuje 962 zł (opłata 400 zł + Belka 562 zł); na nowe EDO idzie 22 398 zł (223 sztuki).
- Do wykupu starej serii (90 mies.) przy inflacji 3%: trzymanie 29 740 zł, zamiana 29 932 zł; zamiana wygrywa od
  **54. miesiąca**.
- Policz w przeglądarce: https://kalkulatory.pages.dev/obligacje-skarbowe

### 9. „Chcę 5000 zł na rękę na emeryturze, z ZUS będzie 2000 zł. Ile muszę mieć przy 4% i portfelu 60/40? Ile to potrwa przy 2000 zł miesięcznie?”

`policz_emeryture_swr_pln {"wyplata_netto_mies": 5000, "zus_mies": 2000, "stopa_wyplaty": 4, "portfel": "60/40", "wplata_mies": 2000}`

- Z portfela 3 000 zł miesięcznie: kapitał **900 000 zł** (IKE), 21,4 roku przy 5% realnie (założenie).
- 60/40 przy 4% przetrwało 69 z 69 okien 30-letnich (USA 1928–1996); SAFEMAX 4,20%.
- Policz w przeglądarce: https://kalkulatory.pages.dev/emerytura-4-procent

### 10. „Zarabiam 7575 zł brutto. Zostać w PPK, wypisać się czy wypłacić przed 60.? Policz na 20 lat.”

`policz_ppk_zostac_czy_wypisac {"pensja_brutto": 7575, "horyzont_lat": 20}`

- Do ręki przy założonych 5% rocznie: do 60. r.ż. **109 331 zł**, zwrot przed 60. 82 231 zł, wypisanie i własny
  ETF 61 187 zł.
- Policz w przeglądarce: https://kalkulatory.pages.dev/rentgen-2027
