# polski-finanse-mcp

Otwarte kalkulatory finansowe i podatkowe dla Polski (2027) jako serwer MCP dla asystentów AI.

<!-- mcp-name: io.github.policzfinanse/polski-finanse-mcp -->

> **W przeglądarce, bez instalacji.** Nie korzystasz z AI albo nie chcesz nic instalować? Te same wzory działają
> jako darmowe kalkulatory: **[policzfinanse.pl](https://policzfinanse.pl)** (OKI 2027, UoP kontra JDG,
> luka emerytalna, porównywarka ETF, fundusze TFI, ceny mieszkań, akcje pracownicze, obligacje, kredyt). Każda odpowiedź serwera kończy się linkiem
> „Policz w przeglądarce” do właściwego kalkulatora. Autor: [@michal_gorgolewski](https://www.instagram.com/michal_gorgolewski/).
> English: [README_EN.md](README_EN.md).

[![CI](https://github.com/policzfinanse/polski-finanse-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/policzfinanse/polski-finanse-mcp/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue) ![MIT](https://img.shields.io/badge/licencja-MIT-green) ![zero zależności](https://img.shields.io/badge/zale%C5%BCno%C5%9Bci-0-brightgreen)

**Polska matematyka finansów osobistych 2027 dla Twojego AI.** Serwer MCP (Model Context Protocol) i Claude Skill,
które liczą OKI (osobiste konto inwestycyjne, Dz.U. 2026 poz. 1098), IKE, IKZE, 8 obligacji skarbowych i zerwanie
starej serii, PPK, emeryturę z portfela (bezpieczna stopa wypłat), nadpłatę i refinansowanie kredytu, rebalancing, koszty funduszu z KID, PIT-38 metodą FIFO, dywidendy zagraniczne, 800+ dla dziecka, koszt czekania, auto nowe vs używane, 4/5 etatu, umowę o pracę kontra JDG, lukę
emerytalną, porównanie ETF i mieszkanie na wynajem. **Deterministycznie:** ten sam wsad daje zawsze ten sam wynik, każda
odpowiedź ma artykuł ustawy albo źródło, datę danych i klauzulę edukacyjną.

Zwykły czat zgaduje: myli koszyki 25/100 tys. zł, zapomina, że stawka od 2028 jest zaokrąglana w dół, liczy średnią
z dni posiadania konta. Ten serwer nie zgaduje, tylko liczy kodem pokrytym testami (1556 testów, w tym złote przypadki
policzone ręcznie z ustaw, tabel MF i kart badań oraz 10 000 losowych wejść z fuzzingu, CI na Pythonie 3.10–3.12).

- Python 3.10+, **zero zależności** (biblioteka standardowa). PDF z KID: opcjonalnie `pypdf`.
- Działa lokalnie po stdio: nic nie wysyła do sieci, nie potrzebuje klucza API. Płacisz tylko za swój czat.
- Stan danych: **18.12.2026** (narzędzia od wersji 2.1: **22.12.2026**).

> **Nota edukacyjna (KNF / ESMA).** To narzędzie liczy mechanizmy i przepisy na założeniach, które podajesz. Nie jest
> rekomendacją inwestycyjną, doradztwem podatkowym ani ofertą. Przepisy i oferty sprawdzaj u źródła.

## 52 narzędzia

| narzędzie | co liczy |
|---|---|
| `policz_oki_2027` | średnia (art. 23, 365/366 dni), zwolnienia do 25 i do 100 tys. zł (art. 26), podatek 2027 (0,85%, art. 43) i 2028+ (0,71% przy NBP 3,75%, art. 25 ust. 1) w pełnych złotych, próg opłacalności vs Belka 19% |
| `sprawdz_aktywo_w_oki` | koszyk aktywa (VWCE, BETA ETF WIG20TR, BETA ETF S&P 500 PLN-Hedged, EDO, złoto ETC, gotówka u brokera, opcje…) z artykułem ustawy i statusem klauzuli 70% w statutach BETA ETF |
| `kolejnosc_kont_2027` | po 10 i 20 latach: wszystko na OKI vs IKZE (12 039,60 zł) → IKE (30 099 zł) → OKI (100 000 zł) → zwykłe, PIT 12% / 32% |
| `porownaj_obligacje_skarbowe` | 8 obligacji MF z oferty grudzień 2026 (OTS, ROR, DOR, TOS, COI, EDO, ROS, ROD): zwykłe konto z Belką, OKI i IKE, z opłatą za wcześniejszy wykup |
| `nadplata_kredytu_vs_etf` | skrócenie okresu vs niższa rata vs ETF po Belce, próg zwrotu ETF = oprocentowanie ÷ 0,81 |
| `policz_rebalancing_bez_belki` | ile wpłacić w każdy składnik, co do złotówki, żeby wrócić do wag bez sprzedawania |
| `wyciagnij_koszty_z_kid` | koszty z tekstu albo PDF-a KID i ile zjedzą po 10 i 20 latach wobec ETF 0,07% |
| `policz_zamiane_obligacji` | czy zerwać starą serię (EDO, COI, TOS…) i kupić nową z oferty: opłata za wykup + Belka, obie ścieżki na gotówkę do wykupu starej serii, miesiąc break-even |
| `policz_emeryture_swr_pln` | kapitał na wypłatę na rękę (IKE / zwykłe konto z Belką), czas dojścia, przeżywalność 30 lat w 69 oknach 1928–1996 i SAFEMAX dla 100/0, 80/20, 60/40, 50/50 |
| `policz_ppk_zostac_czy_wypisac` | PPK z ustawy (Dz.U. 2026 poz. 192): 2% + 1,5%, PIT od wpłaty pracodawcy, 250 zł + 240 zł z progiem art. 32; do 60. r.ż. vs zwrot (30% do ZUS, art. 105) vs wypisanie i ETF, z terminami autozapisu 2027 |
| `refinansowanie_kredytu_pl` | przeniesienie kredytu: różnica raty, koszty (sąd 300 zł, PCC 19 zł, wycena, pomost, prowizja, rekompensata z art. 40 ustawy o kredycie hipotecznym przed 36. mies.), miesiąc zwrotu i oszczędność do końca; stopa wprost albo marża i WIBOR lub POLSTR |
| `ppk_zostac_czy_zwrot_pl` | PPK prosto: ile w kieszeni bez PPK (wpłata + PIT), wartość konta, ile na rękę przy zwrocie przed 60. (art. 105) i przewaga nad wypisaniem |
| `osiemset_plus_18_lat_pl` | 800+ do 18. urodzin: konto 0% vs ROD vs ROS (transze z oferty MF, odnowienia, Belka, opłata za wykup) vs ETF 80/20 po Belce albo na IKE, nominalnie i realnie |
| `koszt_czekania_start_pl` | o ile wyższa wpłata po 1–10 latach zwłoki, żeby mieć ten sam kapitał w wieku docelowym, i ile mniej przy tej samej wpłacie |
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

Stopy w wejściu podajesz w procentach (`8` = 8%). W wyniku stopy są ułamkami (`0.0085` = 0,85%), a pola z końcówką `_proc` podają procenty.

## Instalacja w 2 minuty

Najprościej przez [`uv`](https://docs.astral.sh/uv/) (`uvx` pobiera i uruchamia serwer, niczego nie klonujesz).
Paczka `polski-finanse-mcp` nie jest jeszcze na PyPI, więc poniższe wpisy biorą kod wprost z GitHuba. Po publikacji
wystarczy `"args": ["polski-finanse-mcp"]`.

### Claude Desktop

Ustawienia → Developer → Edit Config, plik `claude_desktop_config.json`:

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

Zapisz i zrestartuj Claude Desktop. W oknie czatu pojawią się 52 narzędzia `finanse-pl`.

### Claude Code

```bash
claude mcp add --transport stdio finanse-pl -- uvx --from git+https://github.com/policzfinanse/polski-finanse-mcp polski-finanse-mcp
```

### Cursor

Ten sam blok `mcpServers` co wyżej wklej do `~/.cursor/mcp.json` (wszystkie projekty) albo `.cursor/mcp.json` w projekcie.

### VS Code (Copilot)

Plik `.vscode/mcp.json` w projekcie (tu klucz nazywa się `servers`):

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

Serwer jest w Pythonie, dlatego uruchamia go `uvx`, a nie `npx`.

### Google Antigravity

Panel agenta → menu „…” → MCP Servers → Manage MCP Servers → View raw config. Otworzy się `mcp_config.json`
(globalnie `~/.gemini/config/mcp_config.json`): wklej ten sam
blok `mcpServers`, zapisz i odśwież listę serwerów.

Inne klienty MCP (Windsurf, Zed): serwer stdio, ta sama komenda.

### Bez uv: klon i pip

```bash
git clone https://github.com/policzfinanse/polski-finanse-mcp.git
cd polski-finanse-mcp
python -m pip install .
```

W konfiguracji klienta zostaje wtedy samo `"command": "polski-finanse-mcp"`. Bez instalacji pakietu też działa:
`"command": "python"`, `"args": ["-m", "finanse_pl_mcp"]` i `"env": { "PYTHONPATH": "C:\\ścieżka\\polski-finanse-mcp\\src" }`.

### CLI w terminalu

Te same 52 narzędzia, parametry ze schematów MCP:

```bash
finanse-pl lista                                    # narzędzia i ich aliasy
finanse-pl pomoc obligacje                          # parametry jednego narzędzia
finanse-pl oki --srednia-oki100 150000              # podatek OKI 2027: 425 zł
finanse-pl uop --pensja-brutto 12000                # etat kontra JDG
finanse-pl obligacje --kwota 10000 --horyzont-lata 4 --json
finanse-pl mcp                                      # serwer MCP po stdio
```

### Skill (opcjonalnie, także dla osób nietechnicznych)

Folder [`skill/finanse-pl-2027/`](skill/finanse-pl-2027/) to Claude Skill z wiedzą o OKI 2027, limitach,
obligacjach i zasadzie KNF/ESMA. Gdy MCP nie jest podpięty, Skill podaje dokładne wzory.

- Claude (aplikacja): Ustawienia → Capabilities → Skills → wgraj `dist/finanse-pl-2027.zip` (albo artefakt
  `finanse-pl-2027-skill` z ostatniego przebiegu CI; przebudowa: `python scripts/zbuduj_skill_zip.py`).
- Claude Code: skopiuj folder do `~/.claude/skills/finanse-pl-2027/`.

## Dokumentacja

Strona z katalogiem 52 narzędzi: `docs/index.html` (generuje `python scripts/zbuduj_docs.py`). Na GitHubie:
Settings → Pages → Deploy from a branch → `main` / `docs`.

## Claude, ChatGPT, Gemini i inni agenci

Te same 52 narzędzia poza MCP. Schematy generuje `python scripts/eksportuj_schematy.py` (test pilnuje, że są aktualne):

| plik w `schemas/` | do czego |
|---|---|
| `openai_tools.json` | `tools=` w OpenAI (ChatGPT function calling, Chat Completions) |
| `gemini_declarations.json` | `function_declarations` w Gemini API (podzbiór OpenAPI: liczbowe `enum` w opisie, obiekty jako tekst JSON) |
| `openapi_3_1.yaml` | Custom GPT Actions i serwer HTTP `finanse-pl http` |

```bash
python examples/uzycie_python_i_agenci.py          # bez kluczy: wywołanie wprost i symulacja agenta
python examples/uzycie_python_i_agenci.py claude   # pętla narzędzi w Claude (Messages API)
python examples/uzycie_python_i_agenci.py openai   # to samo w OpenAI
python examples/uzycie_python_i_agenci.py gemini   # to samo w Gemini
finanse-pl http --port 8765                        # POST /narzedzia/<nazwa>, GET /openapi.json
```

W każdym wariancie liczy ten sam kod (`finanse_pl_mcp.eksport.wywolaj`), a model tylko wybiera narzędzie i parametry.
Custom GPT potrzebuje publicznego adresu HTTPS: postaw `finanse-pl http` za własnym hostingiem albo tunelem i podmień
`servers` w specyfikacji. W Claude najprościej zostać przy MCP (wyżej).

## Wspólne wzory dla programistów

W folderze [`packages/`](packages/README.md) są te same wzory jako czyste funkcje w Pythonie i TypeScripcie oraz 510 złotych wektorów w JSON,
którymi sprawdzisz własny kod. Zgodność obu języków co do grosza pilnuje `python scripts/sprawdz_zgodnosc_core.py`.

## Przykładowe prompty

10 pytań z prawdziwymi wynikami: [examples/10_PRZYKLADOWYCH_PROMPTOW.md](examples/10_PRZYKLADOWYCH_PROMPTOW.md). Gotowy plik konfiguracji: [examples/claude_desktop_config.json](examples/claude_desktop_config.json).

1. „Mam średnio 30 tys. zł na koncie oszczędnościowym OKI, 90 tys. zł w polskich akcjach i 40 tys. zł w VWCE. Ile zapłacę podatku za 2027 i 2028?”
2. „Czy BETA ETF S&P 500 PLN-Hedged, złoto ETC i gotówka u brokera są zwolnione na OKI? Podaj artykuły.”
3. „Mam 200 tys. zł i 32% PIT. Wszystko na OKI czy IKZE → IKE → OKI? Porównaj po 10 i 20 latach przy 8%.”
4. „Mam 20 tys. zł na 3 lata, inflacja około 3,5%. Które obligacje skarbowe z oferty grudniowej dadzą najwięcej na zwykłym koncie, a które na OKI?”
5. „Kredyt 400 tys. zł, 6,5%, 25 lat, mogę dokładać 1000 zł miesięcznie. Nadpłacać czy inwestować w ETF?”
6. „Mam 200 sztuk EDO kupionych 2,5 roku temu z marżą 1,25%, lata 7,25%, 6,25%, 5%. Zerwać i kupić nowe EDO? Od którego miesiąca to się zwraca?”
7. „Chcę 5000 zł na rękę na emeryturze, z ZUS będzie 2000 zł. Ile muszę mieć przy 4% i portfelu 60/40, ile to potrwa przy 2000 zł miesięcznie i czy 4% przetrwało 30 lat w historii?”
8. „Zarabiam 7575 zł brutto. Zostać w PPK, wypisać się, czy wypłacić przed 60.? Policz na 20 lat.”

## Quick Demo

Serwer mówi JSON-RPC po stdio, więc wystarczy jedna linia w terminalu (bez Claude'a, bez klucza API):

```bash
echo '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"policz_ppk_zostac_czy_wypisac","arguments":{"pensja_brutto":7575,"horyzont_lat":20}}}' \
  | finanse-pl-mcp
```

Prawdziwa odpowiedź (`result.structuredContent`, fragment; kwoty zaokrąglone do groszy, źródła skrócone):

```json
{
  "wynik": {
    "pierwszy_rok": {"pracownik": 1818.0, "pracodawca": 1363.5, "powitalna": 250.0, "doplata_roczna": 240.0, "razem": 3671.5},
    "prog_doplaty_rocznej_zl": 1039.5,
    "zostac_do_60": {"do_reki": 109330.53, "podatek": 0.0, "na_zlotowke_wlasna": 2.76},
    "zostac_zwrot_przed_60": {"do_reki": 82231.24, "podatek_belki": 6282.25, "do_zus": 13059.37, "do_funduszu_pracy": 7757.67},
    "wypisac_i_inwestowac_samemu": {"wplaty": 39632.4, "podatek_belki": 5056.02, "do_reki": 61187.01},
    "ranking_do_reki": ["zostac_do_60", "zwrot_przed_60", "wypisac"]
  },
  "zrodla": ["Ustawa z 4.10.2018 o pracowniczych planach kapitałowych, tekst jednolity Dz.U. 2026 poz. 192 …",
             "Rozporządzenie Rady Ministrów z 14.09.2026 … Dz.U. 2026 poz. 1213 …", "Ustawa o PIT …"],
  "stan_danych": "18.12.2026",
  "klauzula": "Obliczenia edukacyjne, nie stanowią porady inwestycyjnej ani podatkowej (KNF/ESMA). …",
  "policz_w_przegladarce": "Policz w przeglądarce: https://policzfinanse.pl/rentgen-2027",
  "serwer": "finanse-pl-mcp 6.0.0"
}
```

Czytanie: z tych samych 39 632 zł własnych pieniędzy (wpłaty 2% + PIT od wpłaty pracodawcy) PPK do 60. r.ż. daje
109 331 zł, zwrot przed 60. 82 231 zł do ręki, a wypisanie i ETF 0,1% z Belką 61 187 zł, przy stałych 5% rocznie
(założenie, nie prognoza). Pełne założenia są w polu `zalozenia_i_uwagi`.

Inne przykładowe wyniki: `policz_oki_2027` dla 100 000 zł w ETF zagranicznym w roku −15% daje średnią 92 297 zł i
podatek 2027 **785 zł** (na zwykłym koncie 0 zł Belki); `policz_emeryture_swr_pln` daje SAFEMAX 60/40 **4,20%** (start 1966).

## Testy

```bash
python -m pip install -e ".[dev,sdk-test]"
python -m pytest
```

1556 testów sprawdza liczby 1:1 z modelem źródłowym (`tests/wzorce/`: OKI, kolejność kont, nadpłata, 8 obligacji,
rebalancing, emerytura i SWR z kalkulatora TS), zerwanie obligacji 1:1 z portem porównywarki i z przykładem MF
(101,75 zł), PPK na rachunkach ręcznych, koszyki aktywów, ekstrakcję KID (także z PDF), protokół JSON-RPC,
prawdziwy proces po stdio, **każde z 52 narzędzi przez klienta oficjalnego SDK `mcp`** i deterministyczny ZIP Skilla.
**Złote testy** (`tests/test_zlote_ustawa_mf.py`, 26 przypadków) nie porównują kodu z kodem: każda liczba jest
policzona ręcznie z artykułu ustawy OKI (art. 23, 25, 26, 43), ustawy o IKE/IKZE (art. 13, 13a, 34, 34a) albo ze
strony oferty MF (opłaty EDO 3 zł, COI 2 zł, TOS 1 zł, ROR 0,50 zł i ich pułapy), z rachunkiem w komentarzu.
Kolejne złote pliki: `test_zlote_refi_ppk.py` (art. 40 ustawy o kredycie hipotecznym, art. 105 ustawy o PPK),
`test_zlote_13_15.py` (800+, koszt czekania, auto), `test_zlote_pit38_wht.py` (FIFO, straty, waluty, dywidendy),
`test_zlote_18_19.py` (4/5 etatu, TER, Acc vs Dist), `test_zlote_v21.py` (UoP kontra JDG, luka ZUS, ETF, kolejność kont,
zerwanie obligacji, najem: wzorce z osobnej implementacji i rachunki ręczne). `test_fuzz_10k.py` puszcza 10 000 losowych i złośliwych wejść
(seed 2027) i pilnuje: tylko błąd walidacji z komunikatem, zero NaN/Infinity, podatek nigdy ujemny.
`test_zlote_ustawa_mf.py` pilnuje też, żeby stałe prawne stały tylko w `oki.py` i żeby nie wróciły limity z 2025–2026 r.
CI (`.github/workflows/ci.yml`) odpala je na Pythonie 3.10, 3.11 i 3.12 i buduje artefakt `.zip` Skilla.

Chcesz pomóc? [CONTRIBUTING.md](CONTRIBUTING.md). Zmiany wersji: [CHANGELOG.md](CHANGELOG.md). Bezpieczeństwo: [SECURITY.md](SECURITY.md).

## Protokół

Serwer stdio, JSON-RPC 2.0, jedna wiadomość w linii. `initialize` dla rewizji 2024-11-05 … 2025-11-25 oraz
rewizja bezstanowa 2026-07-28 (wersja w `_meta`, `server/discover`). Metody: `ping`, `tools/list`, `tools/call`.
Logi tylko na stderr.

## Ograniczenia

- Dane prawne i oferty: stan 18.12.2026. Oferta obligacji zmienia się co miesiąc (`src/finanse_pl_mcp/dane/`).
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

---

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
| `wskazniki_kredytowe_2026_11.json` | WIBOR 3M, WIBOR 6M i POLSTR, średnie z listopada 2026 | Eurostat, GPW Benchmark |
| `obligacje_mf_2026_12.json` | oferta grudzień 2026 | obligacjeskarbowe.pl |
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

**polski-finanse-mcp** is a deterministic, zero-dependency MCP server (stdio) with 52 tools for Polish personal finance in
2027: the new OKI investment account, IKE/IKZE retirement accounts, treasury bonds, employment vs sole trader, state pension
gap, 50 ETFs, mortgage overpayment, buy-to-let vs ETF, PIT-38 and more. Every answer cites its statute or source, the data date and
an educational disclaimer. No network calls, no API keys, 1556 tests.

Claude Desktop, Cursor and Google Antigravity use the same `mcpServers` entry:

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

Educational tool, not investment or tax advice. Full English README: [README_EN.md](README_EN.md).

Licencja: MIT.
