# polski-finanse-mcp

**Polska matematyka finansów osobistych na 2027 rok dla Twojego asystenta AI.** 128 narzędzi: OKI, IKE, IKZE, PPK, ZUS, PIT, etat i firma, obligacje skarbowe, kredyt, ETF-y, mieszkanie i emerytura.

<!-- mcp-name: io.github.policzfinanse/polski-finanse-mcp -->

[![CI](https://github.com/policzfinanse/polski-finanse-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/policzfinanse/polski-finanse-mcp/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue) ![MIT](https://img.shields.io/badge/licencja-MIT-green) ![zero zależności](https://img.shields.io/badge/zale%C5%BCno%C5%9Bci-0-brightgreen)

[English summary](#english-summary) · [Full English README](README_EN.md) · [Instalacja](#instalacja-w-30-sekund) · [Test 50 pytań](#50-podchwytliwych-pytań) · [Przykładowa rozmowa](examples/ROZMOWA_Z_ASYSTENTEM.md) · [Zmiany](CHANGELOG.md)

Model językowy potrafi podać limit z zeszłego roku albo pomylić stawkę. Tutaj model tylko wybiera narzędzie, a liczy zwykły kod:

- **Ten sam wynik za każdym razem.** Bez losowania i bez sieci w trakcie rachunku. Symulacje mają stałe ziarno.
- **Przepis przy wyniku.** Odpowiedź podaje akt z Dziennika Ustaw albo Monitora Polskiego, artykuł i datę danych.
- **Na Twoim komputerze.** Bez klucza API i bez konta. Kwoty widzi tylko Twój asystent, czyli zwykle firma, która go prowadzi.
- **Zero zależności.** Python 3.10 lub nowszy i biblioteka standardowa. Do odczytu KID z PDF potrzebny jest dodatkowo `pypdf`.

Nie chcesz nic instalować? Te same wzory działają w przeglądarce na **[policzfinanse.pl](https://policzfinanse.pl)**. Autor: [@michal_gorgolewski](https://www.instagram.com/michal_gorgolewski/).

> **Nota edukacyjna.** To narzędzie liczy przepisy na kwotach, które podasz. Nie jest poradą inwestycyjną, podatkową ani ofertą. Przepisy i oferty sprawdzaj u źródła.

## Jak to wygląda w rozmowie

> **Ty:** Mam na OKI średnio 150 tys. zł w polskich akcjach. Ile zapłacę podatku za 2027 rok?
>
> *Asystent wywołuje* `policz_oki_2027` *z* `{"srednia_oki100": 150000}`
>
> **Asystent:** Za 2027 rok zapłacisz **425 zł**. Pierwsze 100 000 zł jest zwolnione, a od pozostałych 50 000 zł podatek wynosi 0,85%. Podstawa: Dz.U. 2026 poz. 1098, art. 23, 26 i 43.

Trzy rozmowy z pełnymi odpowiedziami serwera: [examples/ROZMOWA_Z_ASYSTENTEM.md](examples/ROZMOWA_Z_ASYSTENTEM.md).

## Instalacja w 30 sekund

Potrzebujesz [`uv`](https://docs.astral.sh/uv/). Polecenie `uvx` samo pobiera i uruchamia serwer. Paczki nie ma jeszcze na PyPI, dlatego wpisy biorą kod wprost z GitHuba.

### Claude Code

Jedno polecenie w terminalu:

```bash
claude mcp add --transport stdio finanse-pl -- uvx --from git+https://github.com/policzfinanse/polski-finanse-mcp polski-finanse-mcp
```

### Claude Desktop, Cursor i Google Antigravity

Wklej ten blok do pliku ustawień i uruchom program ponownie:

```json
{
  "mcpServers": {
    "finanse-pl": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/policzfinanse/polski-finanse-mcp", "polski-finanse-mcp"]
    }
  }
}
```

| program | gdzie jest plik |
|---|---|
| Claude Desktop | Ustawienia → Developer → Edit Config (`claude_desktop_config.json`) |
| Cursor | `~/.cursor/mcp.json` albo `.cursor/mcp.json` w projekcie |
| Google Antigravity | panel agenta → „…” → MCP Servers → Manage MCP Servers → View raw config (`~/.gemini/config/mcp_config.json`) |

### VS Code (Copilot)

Plik `.vscode/mcp.json` w projekcie. Tu klucz nazywa się `servers`:

```json
{
  "servers": {
    "finanse-pl": {
      "type": "stdio",
      "command": "uvx",
      "args": ["--from", "git+https://github.com/policzfinanse/polski-finanse-mcp", "polski-finanse-mcp"]
    }
  }
}
```

### ChatGPT

ChatGPT łączy się tylko z serwerem pod publicznym adresem HTTPS. Uruchom serwer u siebie i wystaw go tunelem:

```bash
uvx --from git+https://github.com/policzfinanse/polski-finanse-mcp finanse-pl http --port 8765
cloudflared tunnel --url http://localhost:8765
```

Potem w ChatGPT włącz [tryb deweloperski](https://help.openai.com/en/articles/12584461-developer-mode-and-mcp-connectors), dodaj własny konektor i podaj adres tunelu z końcówką `/mcp`, bez logowania. Dostępność zależy od planu, a nazwy w menu się zmieniają.

Adres tunelu działa dla każdego, kto go zna, więc wyłącz go po rozmowie. Przez HTTP serwer nie czyta plików z dysku ani planu z Zeszytu.

### Bez uv

```bash
git clone https://github.com/policzfinanse/polski-finanse-mcp.git
cd polski-finanse-mcp
python -m pip install .
```

W konfiguracji klienta zostaje wtedy samo `"command": "polski-finanse-mcp"`.

## O co pytać

1. „Mam na OKI 40 000 zł na lokacie i 90 000 zł w akcjach polskich spółek. Ile podatku zapłacę za 2027 rok?” Wynik: 255 zł.
2. „Mam 125 000 zł dochodu do PIT i wpłacam na IKZE 12 039,60 zł. O ile spadnie podatek?” Wynik: 2445 zł.
3. „Kredyt 400 000 zł, 7%, 25 lat. Nadpłacam 50 000 zł. Ile odsetek mniej, gdy skrócę okres, a ile, gdy zmniejszę ratę?” Wynik: 175 608,61 zł i 56 016,88 zł.
4. „Kupuję w styczniu 2027 obligacje EDO za 10 000 zł i oddaję po roku. Ile dostanę na rękę?” Wynik: 10 190,35 zł.
5. „Zarabiam 30 000 zł brutto miesięcznie. O ile mniej składek emerytalnych i rentowych zapłacę w 2027 roku dzięki limitowi 30-krotności?” Wynik: 6644,53 zł.

Dziesięć dłuższych pytań z odpowiedziami: [examples/10_PRZYKLADOWYCH_PROMPTOW.md](examples/10_PRZYKLADOWYCH_PROMPTOW.md).

## 50 podchwytliwych pytań

W [`evals/`](evals/README.md) jest test z 50 pytaniami: OKI, IKE, IKZE i PPK, kredyt, obligacje, praca i giełda. Wzorce liczy osobny skrypt wprost z przepisów, bez kodu serwera. Każde pytanie ma artykuł ustawy albo dokument Ministerstwa Finansów lub NBP.

```bash
python evals/run_benchmark.py --offline
```

Serwer w tej wersji odpowiada dobrze na 50 z 50 pytań, z dokładnością do 1 grosza albo 0,01 punktu procentowego. Tym samym testem sprawdzisz dowolny model językowy.

## 128 narzędzi

<details>
<summary>Pokaż całą listę</summary>

| narzędzie | co liczy |
|---|---|
| `policz_oki_2027` | średnia (art. 23, 365/366 dni), zwolnienia do 25 i do 100 tys. zł (art. 26), podatek 2027 (0,85%, art. 43) i 2028+ (0,71% przy NBP 3,75%, art. 25 ust. 1) w pełnych złotych, próg opłacalności vs Belka 19% |
| `sprawdz_aktywo_w_oki` | koszyk aktywa (VWCE, BETA ETF WIG20TR, BETA ETF S&P 500 PLN-Hedged, EDO, złoto ETC, gotówka u brokera, opcje…) z artykułem ustawy i statusem klauzuli 70% w statutach BETA ETF |
| `kolejnosc_kont_2027` | po 10 i 20 latach: wszystko na OKI vs IKZE (12 039,60 zł) → IKE (30 099 zł) → OKI (100 000 zł) → zwykłe, PIT 12% / 32% |
| `porownaj_obligacje_skarbowe` | 8 obligacji MF z oferty na styczeń 2027 (OTS, ROR, DOR, TOS, COI, EDO, ROS, ROD): zwykłe konto z Belką, OKI i IKE, z opłatą za wcześniejszy wykup |
| `nadplata_kredytu_vs_etf` | skrócenie okresu vs niższa rata vs ETF po Belce, próg zwrotu ETF = oprocentowanie ÷ 0,81 |
| `policz_rebalancing_bez_belki` | ile wpłacić w każdy składnik, co do złotówki, żeby wrócić do wag bez sprzedawania |
| `wyciagnij_koszty_z_kid` | koszty z tekstu albo PDF-a KID i ile zjedzą po 10 i 20 latach wobec ETF 0,07% |
| `policz_zamiane_obligacji` | czy zerwać starą serię (EDO, COI, TOS…) i kupić nową z oferty: opłata za wykup + Belka, obie ścieżki na gotówkę do wykupu starej serii, miesiąc break-even |
| `policz_emeryture_swr_pln` | kapitał na wypłatę na rękę (IKE / zwykłe konto z Belką), czas dojścia, przeżywalność 30 lat w 69 oknach 1928–1996 i SAFEMAX dla 100/0, 80/20, 60/40, 50/50 |
| `policz_ppk_zostac_czy_wypisac` | PPK z ustawy (Dz.U. 2026 poz. 192): 2% + 1,5%, PIT od wpłaty pracodawcy, 250 zł + 240 zł z progiem art. 32; do 60. r.ż. vs zwrot (30% do ZUS, art. 105) vs wypisanie i ETF, z terminami autozapisu 2027 |
| `refinansowanie_kredytu_pl` | przeniesienie kredytu: różnica raty, koszty (sąd 300 zł, PCC 19 zł, wycena, pomost, prowizja, rekompensata z art. 40 ustawy o kredycie hipotecznym przed 36. mies.), miesiąc zwrotu i oszczędność do końca; stopa wprost albo marża i WIBOR lub POLSTR |
| `ppk_zostac_czy_zwrot_pl` | PPK prosto: ile w kieszeni bez PPK (wpłata + PIT), wartość konta, ile na rękę przy zwrocie przed 60. (art. 105) i przewaga nad wypisaniem |
| `osiemset_plus_18_lat_pl` | 800+ do 18. urodzin: konto 0% vs ROD vs ROS (transze z oferty MF, odnowienia, Belka, opłata za wykup) vs ETF 80/20 po Belce albo na IKE, nominalnie i realnie |
| `koszt_czekania_start_pl` | o ile wyższa wpłata po 1–10 latach czekania, żeby mieć ten sam kapitał w wieku docelowym, i ile mniej przy tej samej wpłacie |
| `auto_nowe_vs_uzywane_pl` | 10-letni koszt posiadania (utrata wartości, paliwo, OC/AC, serwis) nowego i używanego auta + koszt alternatywny inwestowania różnicy |
| `pit38_fifo_pl` | PIT-38 ze sprzedaży akcji i ETF: FIFO (art. 24 ust. 10) osobno na rachunek, waluty po kursie NBP D−1, prowizje, strata z 5 lat (art. 9 ust. 3), podatek 19% w pełnych złotych |
| `dywidenda_zagraniczna_wht_pl` | dywidendy zagraniczne: 19% minus podatek u źródła z limitem stawki z umowy (USA 15%) albo 19%, nadwyżka do odzyskania, dopłata do PIT-38 |
| `cztery_piate_etatu_pl` | 4/5 etatu: koszt netto miesięcznie i za wolny dzień, niższa emerytura ZUS (19,52%, tablica GUS 2026), różnica w ETF po 20 latach, kapitał „finansowego piątku” przy 4% |
| `oplata_tfi_vs_etf_i_acc_dist_pl` | ile opłata 2% zabiera wobec ETF 0,07% po 10/20/30 latach i przewaga ETF Acc nad Dist przy dywidendzie 2%/4% na zwykłym koncie z Belką |
| `kalkulator_uop_vs_jdg_2027` | umowa o pracę kontra JDG (skala, liniowy, ryczałt 8,5/12/14/15/17%) przy tym samym koszcie dla firmy: ZUS start/mały/duży, zdrowotna 2027, ulga na IKZE i faktura, od której JDG dogania etat |
| `luka_emerytalna_zus` | emerytura z ZUS (etat albo JDG, po uwzględnieniu inflacji), stopa zastąpienia, luka do Twojego celu i wpłata, która ją zamyka, od dziś, za 5 i za 10 lat |
| `porownaj_etf_pl` | katalog 50 ETF-ów (41 UCITS, 9 BETA ETF): ISIN, TER, szacunek podatku u źródła, Acc/Dist, status na OKI i koszt w złotych po latach |
| `optymalizuj_kolejnosc_kont` | comiesięczne wpłaty: poduszka → PPK → IKZE → IKE → OKI → zwykłe konto, ułożone według tego, ile zostaje na rękę ze złotówki, z oszczędnością podatkową w zł |
| `zerwij_czy_trzymaj_obligacje` | na 1 obligację: odsetki, opłata z ochroną kapitału, Belka 19% albo 0% na IKE, kwota na rękę; ranking 8 nowych serii, lokata i próg oprocentowania, od którego zerwanie się opłaca |
| `wynajem_vs_etf` | mieszkanie na wynajem (PCC, notariusz, remont, kredyt, ryczałt 8,5/12,5%, pustostany, remont co 5 lat) kontra ETF i EDO po 10, 20 i 30 latach oraz czynsz równowagi |
| `sprawdz_fundusz_tfi` | wynik i opłata Twojego funduszu obok prostego indeksu po 3, 5 i 10 latach (oba wyniki wpisujesz) i opłaty ETF-u na to samo |
| `ceny_mieszkan_miasto` | ceny transakcyjne 1 m² w 17 miastach (NBP, od 2006 r.), ile średnich pensji kosztuje mieszkanie, zmiana w rok, 5 i 10 lat, także po inflacji |
| `policz_dywidendy_vs_etf` | te same wpłaty w spółki dywidendowe i w ETF akumulujący na zwykłym koncie, IKE, IKZE i OKI: podatek u źródła, Belka, podatek OKI, kwota na rękę |
| `policz_rsu_espp` | akcje pracownicze RSU i ESPP: PIT przy otrzymaniu, Belka przy sprzedaży od razu i później, dzień, z którego bierzesz kurs NBP |
| `policz_leasing_co2_2027` | auto w JDG: leasing operacyjny, kredyt i gotówka przy limitach kosztów 100, 150 i 225 tys. zł zależnych od emisji CO2 |
| `policz_luke_zus` | prognoza emerytury z ZUS dla roczników 1965–2005: stopa zastąpienia, luka co miesiąc, także przy dłuższym życiu |
| `policz_koszt_auta_tco` | ile kosztuje prywatne auto razem, na miesiąc i na kilometr: utrata wartości, paliwo, polisy, serwis, koszt pieniędzy; liczby auta podajesz Ty, ceny paliw są z Komisji Europejskiej |
| `koszt_brokera_ike_ikze_oki` | ile zapłacisz brokerowi za zakup na IKE, IKZE albo OKI: prowizja z minimum, przewalutowanie, opłata za prowadzenie, za zakup i za rok |
| `ulga_na_powrot` | po powrocie do Polski: ile PIT zostaje w kieszeni w roku i przez 4 lata (85 528 zł przychodu bez podatku), lata ulgi do wyboru i warunki z ustawy |
| `podatki_pensja_2027` | gdzie idzie cały koszt pracy: składki pracodawcy, ZUS, zdrowotna, PIT i na rękę; etat, zlecenie, skala, liniowy, ryczałt, opcjonalnie VAT w zakupach |
| `krach_historyczny_pln` | start w wybranym roku od 2000, np. tuż przed krachem: akcje z USA w złotych, wpływ kursu dolara, inflacja i koszt sprzedaży w panice (dane roczne) |
| `kolejnosc_zwrotow_emerytura` | te same stopy zwrotu w dwóch kolejnościach: czy pieniędzy na emeryturze wystarczy, z buforem w obligacjach i bez, na 98 latach historii USA |
| `coast_fire_pl` | ile mieć dziś, żeby bez nowych wpłat dojść do emerytury z portfela; z ZUS, podatkiem na IKE, IKZE, OKI i lżejszą pracą po drodze |
| `obligacje_drabina` | ile obligacji kupować co miesiąc, żeby po latach co miesiąc dostawać wybraną kwotę, albo jak rozłożyć jedną kwotę na różne terminy |
| `kolejnosc_wyplat_emerytura_60_90` | z którego konta najpierw wypłacać między 60. a 90. urodzinami: zwykłe, OKI, IKZE czy IKE; trzy kolejności, podatek, na jak długo starczy i ile zostanie |
| `prog_odwrocenia_porownania` | liczba, przy której wynik się odwraca: zwrot ETF-u przy nadpłacie kredytu, czynsz, faktura na działalności, oprocentowanie lokaty i trzy inne porównania |
| `majatek_netto_percentyl_nbp` | Twój majątek minus długi obok badania NBP i GUS z 2016 r. (nowszego dla Polski nie ma), z poprawką na inflację |
| `polska_vs_ue_eurostat` | Polska obok Niemiec, Czech, Francji, Hiszpanii, Szwecji i średniej Unii: oszczędności, siła nabywcza, ceny, koszt mieszkania od 2005 r. |
| `percentyl_zarobkow_gus` | jaka część zatrudnionych zarabia mniej od Ciebie (GUS, czerwiec 2026) i ile Ci brakuje do mediany w kraju, powiecie i grupie wieku |
| `powiat_finanse_gus` | 380 powiatów: mediana pensji, bezrobocie, cena metra, mieszkańcy w wieku emerytalnym i prognoza ludności do 2060 r., z miejscem w kraju i województwie |
| `marza_bankow_nbp` | średnie oprocentowanie nowych lokat i kredytów od 2015 r. (NBP) i różnica między nimi, obok stopy NBP i obligacji EDO |
| `czy_dostales_podwyzke_gus` | dawna i dzisiejsza pensja po inflacji GUS (od 1995 r.): ile trzeba dziś zarabiać, żeby kupić to samo |
| `koszt_godziny_zycia` | prawdziwa stawka za godzinę z dojazdami i kosztami pracy oraz cena zakupu w godzinach, dniach i miesiącach pracy |
| `kula_sniezna_vs_lawina` | kilka długów naraz: najpierw najdroższy (lawina) albo najmniejszy (kula śnieżna), z odsetkami i końcem każdego długu |
| `koszty_tfi_oficjalne_kid` | mediana kosztu rocznego funduszy w 4 grupach z dokumentów KID 12 towarzystw (nie z całego rynku) i porównanie z Twoim funduszem |
| `jdg_vs_spolka_2027` | JDG na skali, liniowym i ryczałcie obok spółki z o.o. na zwykłym i estońskim CIT: podatki, składki, dywidenda i zysk zostawiony w spółce |
| `timing_vs_dca_pln` | sześć sposobów zakupu akcji z USA w złotych od 1996 r.: w styczniu, co miesiąc, w najlepszym i najgorszym miesiącu, dopiero po spadku i wcale |
| `anatomia_pensji_klin_pl` | pensja rozłożona na składki firmy, Twoje składki, PIT w trzech strefach i kwotę na rękę; dzień roku, od którego pracujesz na siebie |
| `limit_30_krotnosci_miesiace` | limit 30-krotności (300 990 zł): miesiąc przekroczenia, pensja na rękę w każdym z 12 miesięcy, także z premią |
| `ryczalt_zdrowotna_klif_2027` | ryczałt: składka zdrowotna, odległość od progów 60 000 i 300 000 zł i strata po przekroczeniu o złotówkę |
| `dzialalnosc_nierejestrowana_limit_2027` | działalność nierejestrowana: limit kwartalny 11 137,50 zł, miesiąc przekroczenia i PIT od zarobku |
| `darowizna_spadek_sdz2` | podatek od darowizny i spadku według grupy, zwolnienie dla rodziny, formularz SD-Z2 albo SD-3 i termin |
| `ulga_mieszkaniowa_5_lat` | sprzedaż mieszkania przed 5 latami: podatek 19%, ulga na własne mieszkanie, brakująca kwota i terminy |
| `obligacje_zamiana_starej_serii` | kod serii z umowy (453 serie w obiegu) → ile dziś, ile w dniu wykupu i czy nowa seria da więcej |
| `powiat_porownaj_380` | dwa z 380 powiatów obok siebie: pensja, bezrobocie, cena metra, lata pensji na mieszkanie, ludność do 2060 r. |
| `koszt_dziecka_0_18_pl` | koszt dziecka od 0 do 18 lat na danych GUS, po 800+, Aktywnym Rodzicu i uldze PIT, z pokojem w jednym z 17 miast |
| `sprawdz_rade_empirycznie` | 50 popularnych rad sprawdzonych na polskich danych: werdykt, udział przypadków, tabela okresów i źródła |
| `para_wspolny_pit_i_limity_2027` | dwie osoby: PIT osobno i razem, limity IKE, IKZE i OKI dla pary i ulga przy pełnych IKZE |
| `cfo_tlh_multi_broker_fifo` | straty u kilku maklerów: FIFO osobno na rachunek, ile sztuk sprzedać i o ile mniejszy PIT-38 |
| `cfo_nieruchomosc_wynajem_vs_etf` | mieszkanie na kredyt pod wynajem: XIRR i ROE po ryczałcie, pustostanie i remontach, obok ETF i EDO |
| `cfo_kalendarz_plynnosci_12m` | stan konta na 12 miesięcy z jednorazowymi wydatkami, najsłabszy miesiąc i ile odkładać już teraz |
| `cfo_stress_test_rodziny` | test odporności 0-100: utrata pensji, długa choroba, wyższe stopy i drożyzna, z brakującą kwotą |
| `cfo_kolejnosc_wyplat_emerytura` | 4 kolejności wypłat ze zwykłego konta, OKI, IKZE i IKE razem z emeryturą z ZUS teraz, za 2 i za 5 lat |
| `cfo_czy_stac_mnie` | duży zakup bez ruszania poduszki: ile brakuje, ile odkładać, RRSO rat i ile ta kwota dałaby na emeryturze |
| `cfo_optymalizuj_3_ruchy` | anonimowy profil → 3 ruchy z największym zyskiem w 12 miesięcy: PPK, IKZE, wspólny PIT, długi, kredyt, fundusz, obligacje |
| `policz_regule_pl` | 84 funkcje pakietu polskich reguł finansowych 2020-2027 pod jednym narzędziem |
| `symulacja_monte_carlo_portfela_pl` | Losuje całe lata z historii 1995-2026 (akcje USA w złotych, EDO, złoto, gotówka i inflacja) i pokazuje, ile możesz mieć po latach wpłat albo na ile starczy pieniędzy przy wypłatach |
| `backtest_portfela_pln_1995_2026` | Liczy wpłaty albo wypłaty na wszystkich okresach podanej długości od marca 1995 do września 2026, w złotych i po inflacji |
| `wrazliwosc_tornado_pl` | Zmienia po kolei jedno założenie planu oszczędzania (zwrot, lata, wpłatę, inflację, opłatę) i układa je od najważniejszego |
| `cztery_czarne_labedzie_pl` | Pokazuje, ile straciłby podany portfel w złotych w latach 2000-2003, 2007-2009, 2020 i 2022, także po inflacji, i ile miesięcy zajęło odrobienie strat |
| `pit38_pelny_nbp_d1_pl` | Liczy podatek z całego roku: sprzedaż metodą FIFO z kursem NBP z dnia roboczego przed transakcją, dywidendy z podatkiem pobranym za granicą i straty z 5 poprzednich lat |
| `kurs_nbp_d1_pl` | Podaje średni kurs NBP z ostatniego dnia roboczego przed transakcją, czyli ten do PIT-38, i przelicza kwotę na złote |
| `strata_gieldowa_5_lat_pl` | Porównuje odliczanie straty po 50% rocznie z jednorazowym odliczeniem w każdym z 5 lat i wybiera sposób z najniższym podatkiem dla podanych przyszłych zysków |
| `plan_darowizn_grupa_zero` | Dla listy darowizn od różnych osób pilnuje limitu z 5 lat osobno dla każdej, mówi, co i do kiedy zgłosić, i ile podatku grozi za spóźnienie albo gotówkę do ręki |
| `renta_wdowia_2027` | Sprawdza warunki i liczy dwa warianty: cała własna emerytura i 25% renty rodzinnej albo odwrotnie, z limitem trzech najniższych emerytur |
| `subkonto_jdg_2027` | Miesiąc po miesiącu liczy VAT, ZUS, zdrowotną i ryczałt, pilnuje progów 60 000 i 300 000 zł i podaje, jaką część każdej wpłaty przelać na osobne konto |
| `jdg_formy_opodatkowania_2027` | Dla rocznego przychodu i kosztów firmy liczy trzy formy podatku na 2027 rok ze składkami i zdrowotną, układa je od najlepszej i podaje, od jakich kosztów ryczałt przestaje się opłacać |
| `zus_jdg_etapy_2027` | Rozpisuje składki społeczne nowej firmy na etapy: ulga na start, preferencyjne, mały ZUS plus i duże, według kwot na 2027 rok |
| `straznik_oki_25k_100k` | Z dzisiejszego stanu OKI i średniej od początku roku liczy średnią na koniec roku, podatek i kwotę, którą możesz dziś dołożyć, żeby nadal nie płacić |
| `oki_czy_belka_prog` | Porównuje podatek OKI od wartości z podatkiem 19% od zysku dla jednej wpłaty i podaje roczny zysk, od którego OKI daje więcej |
| `rolowanie_obligacji_mf_prog` | Dla COI, EDO, ROS i ROD porównuje trzymanie do wykupu z zerwaniem i kupnem nowej serii, z opłatą i podatkiem |
| `stopa_ror_dor_dzien_nbp` | Podaje dla każdego miesiąca roku dzień, z którego stopa NBP wchodzi do oprocentowania obligacji ROR i DOR, i liczy miesięczne odsetki na rękę |
| `symulator_ustawy_pl` | Liczy, ile zmieniłby projekt ustawy w Twojej pensji, firmie, zyskach z giełdy i OKI |
| `podatki_2020_2027_pl` | Liczy, ile zostawało na rękę z tej samej pensji albo firmy według przepisów z każdego roku od 2020 do 2027, także po inflacji |
| `stala_prawna_pl` | Szuka stałej z polskich przepisów w danym roku (progi PIT, limity IKE i IKZE, stawki ZUS, OKI, obligacje) i zwraca wartość, artykuł, datę obowiązywania i link do źródła |
| `harmonogram_kredytu_pl` | Liczy raty równe albo malejące, sumę odsetek, saldo co rok, efekt nadpłat miesięcznych i jednorazowych oraz koszt kredytu po inflacji |
| `wczesniejsza_splata_rekompensata_pl` | Liczy najwyższą opłatę za wcześniejszą spłatę kredytu hipotecznego ze zmienną stopą i porównuje ją z odsetkami, których nie zapłacisz |
| `rrso_raty_pl` | Z kwoty, raty i liczby rat liczy RRSO, koszt w złotych i na każde 100 zł, a na życzenie, o ile taka rata zmniejsza kredyt hipoteczny |
| `cel_oszczedzania_pl` | Liczy miesięczną wpłatę potrzebną do celu podanego w dzisiejszych cenach, z inflacją, opłatą i podatkiem 19% albo na IKE |
| `wyplata_przed_czasem_ike_ikze_ppk` | Liczy kwotę na rękę po wypłacie przed czasem z IKE, IKZE i PPK, podatek, część dla ZUS i zwrot dopłat |
| `ulga_ikze_zwrot_pl` | Liczy limit wpłaty na IKZE na 2027 r |
| `wyniki_badan_polska` | Odpowiada wynikami 20 badań policzfinanse.pl: mieszkania i giełda, krach, inflacja, konta emerytalne, kredyty, emerytury, banki, B2B, złoto, reguła wypłat, wkład własny i waluty |
| `sprawdz_gmine_pl` | Dla każdej z 2479 gmin: podatki gminy, wydatki i dług na mieszkańca, zmiana ludności i miejsce w kraju |
| `rownowaznik_pensji_18_miast` | Pensja na rękę i brutto w drugim mieście, przy której po mieszkaniu i bilecie zostaje tyle samo |
| `na_co_ida_moje_podatki_2027` | PIT, składki i VAT z roku podzielone według ustawy budżetowej na 2027 r., ZUS, NFZ i wydatków samorządów |
| `kolejnosc_krokow_2027` | wolne pieniądze z całego roku podzielone na kroki: drogi dług, poduszka, PPK, kredyt, IKZE, IKE, OKI; kwota, miesiące i zysk każdego kroku |
| `wczesniejsza_emerytura_45_95_pl` | od jakiego wieku (45-70) oszczędności starczą do 95 lat, z latami przed ZUS, składką NFZ, podatkami i spadkiem o 35% na starcie |
| `przerwa_w_pracy_pl` | przerwa od 1 do 12 miesięcy: ile trzeba mieć obok, ile mniej na rękę po podatku i ile mniej w ZUS |
| `zasilek_macierzynski_2027_pl` | zasiłek mamy i taty za cały urlop: 81,5% po wniosku w 21 dni albo 100% i 70%, 9 tygodni dla drugiego rodzica, urlop ojcowski |
| `plan_wplat_na_emeryture_pl` | ile wpłacać na PPK, IKZE, IKE i OKI, żeby pokryć to, czego zabraknie do emerytury z ZUS |
| `stala_czy_zmienna_stopa_pl` | stała czy zmienna stopa kredytu przez 5 lat i o ile punktów muszą zmienić się stopy, żeby kosztowały tyle samo |
| `cenniki_etf_prowizja_pl` | cztery przykładowe cenniki zakupu ETF-a i Twój własny: opłaty przez lata, zakupy co miesiąc czy co kwartał |
| `gdzie_trzymac_pieniadze_horyzont_pl` | pieniądze na rok, kilka lat i na długo: co mieści się w terminie, jakie jest ryzyko, jak często giełda traciła w takim okresie |
| `sciezka_pierwsze_mieszkanie_pl` | pierwsze mieszkanie: pieniądze na start, rata, poduszka i pierwsze 5 lat kredytu |
| `sciezka_etat_na_b2b_pl` | z etatu na własną firmę: równa faktura, podatek, etapy ZUS i kwota do odkładania |
| `sciezka_wolna_gotowka_30_dni_pl` | wolna kwota albo spadek: podatek, dług, poduszka, terminy i limity kont |
| `sciezka_pierwsze_inwestowanie_pl` | pierwsze inwestowanie: czy to już czas, koszt czekania i opłat, spadek i prowizja |
| `sciezka_rodzina_i_dziecko_pl` | dziecko w drodze: zasiłek, pierwszy rok, PIT, poduszka i 800+ do 18. urodzin |
| `sciezka_emerytura_po_45_pl` | emerytura po 45: ZUS na rękę, ile zabraknie, wpłaty na konta i renta wdowia |
| `oblicz_od_celu` | od celu do wpłaty: emerytura, poduszka, wkład własny i szybsza spłata kredytu |
| `pobierz_badanie` | jedno z 40 badań na polskich danych po numerze: wniosek, liczby, ograniczenia i lista źródeł |
| `zweryfikuj_stawke_2027` | limit albo stawka na 2027 rok z dosłownym cytatem z Dziennika Ustaw lub Monitora Polskiego, także sprawdzenie liczby z internetu |
| `pit_z_ulgami_2027` | PIT z etatu z kilkoma ulgami naraz: młodzi, powrót, 4+, senior, IKZE, ocieplenie domu i dzieci, z kwotą, która przepada |
| `podatek_od_najmu_2027` | ryczałt od najmu: 8,5% i 12,5%, próg dla małżonków i 15% przy najmie własnej spółce |
| `pit38_z_podsumowania_2027` | PIT-38 z samych sum: zysk albo strata, straty z poprzednich lat, dywidendy i kwota, która przepada bez W-8BEN |
| `archiwum_stop_kursow_zlota_pl` | stopa NBP, WIBOR, euro, dolar, frank i gram złota w każdym miesiącu od 2000 roku |
| `waloryzacja_konta_zus_pl` | ile urosła kwota zapisana na koncie albo subkoncie w ZUS, z numerem Monitora Polskiego |
| `kryptowaluty_pit38_lata_pl` | kryptowaluty w PIT-38 za lata 2020-2027, z kosztami przenoszonymi na następny rok |
| `sprzedaz_zlota_i_rzeczy_pl` | złoto, monety, banknoty, auto: od kiedy sprzedaż jest bez podatku i ile zapłacisz wcześniej |
| `roczna_skladka_zdrowotna_2027` | roczne rozliczenie składki zdrowotnej z firmy: dopłata albo zwrot |
| `spadek_bez_testamentu_i_zachowek_pl` | podział spadku bez testamentu i zachowek dla pominiętej osoby |
| `odsetki_za_zwloke_pl` | odsetki za podatek albo ZUS po terminie, ze zmianami stawki po drodze |
| `terminy_finansowe_2027_pl` | ostatnie dni na PIT, ZUS, VAT, IKE i IKZE oraz terminy obligacji w 2027 roku |

</details>

Przykładowe wejście i wynik każdego narzędzia: [docs/index.html](docs/index.html).

Stopy na wejściu podajesz w procentach (`8` to 8%). W wyniku stopy są ułamkami (`0.0085` to 0,85%), a pola z końcówką `_proc` podają procenty.

## Więcej sposobów użycia

### Terminal

```bash
finanse-pl lista                                    # narzędzia i ich krótkie nazwy
finanse-pl pomoc obligacje                          # parametry jednego narzędzia
finanse-pl oki --srednia-oki100 150000              # podatek OKI 2027: 425 zł
finanse-pl obligacje --kwota 10000 --horyzont-lata 4 --json
```

### Twój plan z Zeszytu Finansowego (domyślnie wyłączone)

Podaj przy starcie plik zapisany w Zeszycie, a asystent policzy Twój majątek, pięć ruchów z największym zyskiem w 12 miesięcy, skutek jednej zmiany i wolne limity:

```json
{ "mcpServers": { "finanse-pl": { "command": "polski-finanse-mcp", "args": ["--zeszyt-file", "D:\\finanse\\plan.zeszyt"] } } }
```

- **Plik jest tylko czytany.** Zmiana wraca jako propozycja w JSON, którą sam wpisujesz w Zeszycie.
- **Imiona, nazwy, numery kont i notatki nie wychodzą z pliku.** Asystent dostaje „osoba 1” i „dług nr 2”.
- **Kwoty widzi dostawca Twojego asystenta.** Rachunek robi ten komputer, ale odpowiedź czyta model, zwykle w chmurze. `--zeszyt-zaokraglaj` podaje kwoty zaokrąglone. Pełną prywatność daje tylko model uruchomiony u Ciebie.
- Plik z hasłem nie zadziała. Zapisz w Zeszycie kopię bez hasła i nie podawaj hasła asystentowi.

### Claude Skill

Folder [`skill/finanse-pl-2027/`](skill/finanse-pl-2027/) daje asystentowi te same wzory bez serwera. W aplikacji Claude wgraj [`dist/finanse-pl-2027.zip`](dist/finanse-pl-2027.zip) w ustawieniach umiejętności, a w Claude Code skopiuj folder do `~/.claude/skills/`.

### Własny kod

| plik w `schemas/` | do czego |
|---|---|
| `openai_tools.json` | `tools=` w API OpenAI |
| `gemini_declarations.json` | `function_declarations` w Gemini API |
| `openapi_3_1.yaml` | Custom GPT Actions i serwer `finanse-pl http` |

Gotowa pętla dla trzech dostawców: [examples/uzycie_python_i_agenci.py](examples/uzycie_python_i_agenci.py). W [`packages/`](packages/README.md) są te same wzory jako funkcje w Pythonie i TypeScripcie oraz 750 złotych wektorów w JSON, którymi sprawdzisz własny kod.

## Skąd wiadomo, że liczy dobrze

- Złote testy mają wynik policzony ręcznie z artykułu ustawy albo tabeli Ministerstwa Finansów, z rachunkiem w komentarzu.
- 550 pytań z życia porównujemy z osobnym rachunkiem, napisanym z tekstu ustaw.
- 10 000 losowych i złośliwych wejść nie może dać awarii, `NaN` ani ujemnego podatku.
- 50 prób przejęcia asystenta tekstem z przelewu, nazwy długu albo pliku. Taki tekst nie wraca w odpowiedzi.
- Każde narzędzie wywołuje oficjalny klient `mcp`, na Pythonie 3.10, 3.11 i 3.12.

```bash
python -m pip install -e ".[dev,sdk-test]"
python -m pytest
```

Protokół: JSON-RPC 2.0 po stdio, rewizje od 2024-11-05 do 2026-07-28, albo `POST /mcp` po HTTP. Zasady zgłaszania błędów: [CONTRIBUTING.md](CONTRIBUTING.md). Bezpieczeństwo: [SECURITY.md](SECURITY.md).

## Ograniczenia

- Dane prawne: stan 18.12.2026. Obligacje: oferta na styczeń 2027, odczyt 30.12.2026. Oferta zmienia się co miesiąc: nowy miesiąc to jeden nowy plik `src/finanse_pl_mcp/dane/obligacje_mf_RRRR_MM.json`.
- Stawka OKI od 2028 zależy od stopy NBP z 31.10.2027: 0,71% to założenie (stopa 3,75% bez zmian).
- Modele mają jawne uproszczenia (stała stopa, kapitał wpłacony raz, ROR/DOR przy stałej stopie NBP); każda
  odpowiedź wypisuje je w `zalozenia_i_uwagi`.
- Koszyk aktywa ustala instytucja prowadząca OKI; przy funduszach decyduje aktualny statut.
- Emerytura: historia USA 1928–2025 (S&P 500 + model „EDO”), nie Polski; pełnych 30-letnich okien w PLN nie ma.
- PPK: pensja, minimalne wynagrodzenie (4 950 zł w 2027) i stopa zwrotu stałe w horyzoncie; dopłata roczna za
  ostatni rok wpływa po horyzoncie i nie jest liczona.
- ETF: opłaty przepisane 22.12.2026 z dokumentów KID wydawców (link i data dokumentu przy każdym funduszu); podatek u źródła to szacunek ze stóp dywidend podanych przez wydawców.
- Spółka z o.o.: jeden rok, ze spółki tylko dywidenda. Księgowość 1200 zł miesięcznie to założenie. Zanim zmienisz formę firmy, porozmawiaj z doradcą podatkowym.
- Fundusze TFI: wynik i opłatę podajesz Ty, w danych są tylko indeksy i mediany kosztów z KID 12 towarzystw, a nie z całego rynku. Fundusze globalne często zabezpieczają kurs dolara, ETF nie.
- Emerytura według rocznika: płace, inflacja i waloryzacja od 2026 r. to prognoza Ministerstwa Finansów, a nie wyliczenie ZUS.
- Koszt auta: AC, serwis, opony i spadek wartości po 5. roku są orientacyjne. Wpisz własne kwoty, jeśli je masz.
- Leasing: oprocentowanie i wykup to założenia, podmień je na swoją ofertę. Podatek przy sprzedaży auta jest poza rachunkiem.
- UoP kontra JDG: przeciętna płaca z IV kw. 2026 (zdrowotna na ryczałcie) to szacunek do publikacji GUS w styczniu 2027.
- Zerwanie obligacji: marże i opłaty starej serii podajesz z jej listu emisyjnego; bez nich narzędzie bierze bieżącą ofertę.

## Dane w paczce

Pakiet nie łączy się z siecią. Dane publiczne są w nim zapisane na dzień odczytu, a licencja MIT dotyczy kodu, nie danych źródeł:

| plik | co zawiera | źródło |
|---|---|---|
| `mieszkania_nbp_2026_q3.json` | ceny 1 m² w 17 miastach, III kw. 2006 do III kw. 2026 | NBP (BaRN), GUS |
| `etfy_2026_12.json` | cechy 50 ETF-ów (ISIN, indeks, domicyl, polityka dywidend, replikacja) | KID wydawców |
| `bootstrap_pln_1995_2026.json` | miesięczne zwroty akcji z USA, obligacji EDO, złota i gotówki w złotych oraz inflacja | Robert J. Shiller ([shillerdata.com](https://shillerdata.com/)), NBP, GUS, Ministerstwo Finansów, Eurostat, Bank Światowy |
| `ceny_gus_1995_2026.json` | miesięczne wskaźniki cen: do poprzedniego miesiąca i rok do roku, 1995-01 do 2026-11 | GUS |
| `majatek_netto_2016.json` | majątek netto gospodarstw domowych w Polsce i strefie euro, jesień 2016 r.; złotówki to nasze przeliczenie | EBC (HFCS 2017), badanie w Polsce: NBP i GUS; kurs NBP |
| `eurostat_polska_ue_2005_2025.json` | sześć wskaźników dla Polski, pięciu krajów i Unii, 2005-2025 | Eurostat (CC BY 4.0) |
| `etfy_kid_2026_12.json` | opłaty 78 ETF-ów i ETC oraz stopy dywidend, z linkiem i datą dokumentu | 73 dokumenty KID, 5 kart funduszy u wydawców (Xtrackers, Fidelity, iShares IUSA) |
| `brokerzy_2027.json` | prowizje i przewalutowanie w 10 domach maklerskich | tabele opłat i strony brokerów |
| `wskazniki_kredytowe_2026_11.json` | WIBOR 3M i WIBOR 6M, średnie z listopada 2026 | Eurostat |
| `obligacje_mf_2027_01.json` | oferta na styczeń 2027, z 8 listami emisyjnymi | Ministerstwo Finansów (gov.pl) |
| `usa_1928_2025.json` | roczne zwroty S&P 500 z dywidendami i inflacja w USA, 1928-2025 | Aswath Damodaran (NYU Stern), [Historical Returns](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html); inflacja: U.S. Bureau of Labor Statistics, [CUUR0000SA0](https://data.bls.gov/timeseries/CUUR0000SA0), pobrano 23.12.2026. BLS.gov cannot vouch for the data or analyses derived from these data after the data have been retrieved from BLS.gov. |
| `pln_1999_2025.json` | kurs USD/PLN na koniec roku i inflacja w Polsce | NBP, GUS |
| `zus_prognoza_2026.json` | waloryzacja kont, płace i limit składek 1999–2071 (od 2026 r. prognoza), tablica GUS | ZUS, GUS, Ministerstwo Finansów, Eurostat |
| `paliwa_ke_2026_12.json` | średnie ceny Pb95, ON i LPG w Polsce z 14.12.2026 i ceny bez obniżki podatków, wyliczone ze składników | Komisja Europejska (Weekly Oil Bulletin), Dz.U. 2026 poz. 412, M.P. 2026 poz. 1132 |

## Zastrzeżenie (licencja MIT / edukacja)

Biblioteka służy do nauki i do obliczeń. Dostajesz ją w stanie, w jakim jest (`AS IS`), bez gwarancji, na licencji [MIT](LICENSE).

- Wynik to rachunek na liczbach, które podasz. Nie jest doradztwem inwestycyjnym (art. 76 ustawy o obrocie instrumentami finansowymi) ani doradztwem podatkowym.
- Autor nie odpowiada za decyzje podjęte na podstawie wyników.
- Autor nie odpowiada za aplikacje innych osób, które korzystają z tego pakietu, ani za odpowiedzi modeli AI.
- Przepisy i oferty się zmieniają. Sprawdź je u źródła, zanim podejmiesz decyzję.

## English summary

**polski-finanse-mcp** is a deterministic MCP server with 128 tools for personal finance in Poland in 2027: the new OKI investment account, IKE and IKZE retirement accounts, PPK, state pension, income tax, employment vs sole trader, treasury bonds, mortgages, ETFs and property.

- The model picks a tool. Plain code does the math, so the same input always gives the same result.
- Answers that depend on the law cite the act in the Polish Journal of Laws, the article and the data date.
- It runs on your computer, with no API key and no runtime dependencies (Python 3.10+). Tool names and answers are in Polish; any client model can translate them.

Claude Desktop, Cursor and Google Antigravity use the same entry:

```json
{
  "mcpServers": {
    "finanse-pl": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/policzfinanse/polski-finanse-mcp", "polski-finanse-mcp"]
    }
  }
}
```

Claude Code: `claude mcp add --transport stdio finanse-pl -- uvx --from git+https://github.com/policzfinanse/polski-finanse-mcp polski-finanse-mcp`

ChatGPT needs a public HTTPS address: run `finanse-pl http --port 8765`, open a tunnel and add its URL ending in `/mcp` as a custom connector in developer mode.

Educational tool, not investment or tax advice. Tool list in English: [README_EN.md](README_EN.md).

Licencja: [MIT](LICENSE).
