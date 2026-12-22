# finanse-pl-mcp

> **W przeglądarce, bez instalacji.** Nie korzystasz z AI albo nie chcesz nic instalować? Te same wzory działają
> jako darmowe kalkulatory: **[kalkulatory.pages.dev](https://kalkulatory.pages.dev)** (OKI 2027, obligacje
> skarbowe, nadpłata kredytu, rebalancing, koszty z KID, emerytura 4%). Każda odpowiedź serwera kończy się linkiem
> „Policz w przeglądarce” do właściwego kalkulatora. Autor: [@michal_gorgolewski](https://www.instagram.com/michal_gorgolewski/)
> („Finanse po inżyniersku”). English: [README_EN.md](README_EN.md).

[![CI](https://github.com/policzfinanse/polski-finanse-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/policzfinanse/polski-finanse-mcp/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue) ![MIT](https://img.shields.io/badge/licencja-MIT-green) ![zero zależności](https://img.shields.io/badge/zale%C5%BCno%C5%9Bci-0-brightgreen)

**Polska matematyka finansów osobistych 2027 dla Twojego AI.** Serwer MCP (Model Context Protocol) i Claude Skill,
które liczą OKI (osobiste konto inwestycyjne, Dz.U. 2026 poz. 1098), IKE, IKZE, 8 obligacji skarbowych i zerwanie
starej serii, PPK, emeryturę z portfela (bezpieczna stopa wypłat), nadpłatę i refinansowanie kredytu, rebalancing, koszty funduszu z KID, PIT-38 metodą FIFO, dywidendy zagraniczne, 800+ dla dziecka, koszt czekania, auto nowe vs używane i 4/5 etatu. **Deterministycznie:** ten sam wsad daje zawsze ten sam wynik, każda
odpowiedź ma artykuł ustawy albo źródło, datę danych i klauzulę edukacyjną.

Zwykły czat zgaduje: myli koszyki 25/100 tys. zł, zapomina, że stawka od 2028 jest zaokrąglana w dół, liczy średnią
z dni posiadania konta. Ten serwer nie zgaduje, tylko liczy kodem pokrytym testami (361 testów, w tym 130 złotych przypadków
policzonych ręcznie z ustaw, tabel MF i kart badań oraz 10 000 losowych wejść z fuzzingu, CI na Pythonie 3.10–3.12).

- Python 3.10+, **zero zależności** (biblioteka standardowa). PDF z KID: opcjonalnie `pypdf`.
- Działa lokalnie po stdio: nic nie wysyła do sieci, nie potrzebuje klucza API. Płacisz tylko za swój czat.
- Stan danych: **18.12.2026**.

> **Nota edukacyjna (KNF / ESMA).** To narzędzie liczy mechanizmy i przepisy na założeniach, które podajesz. Nie jest
> rekomendacją inwestycyjną, doradztwem podatkowym ani ofertą. Przepisy i oferty sprawdzaj u źródła.

## 19 narzędzi

| narzędzie | co liczy |
|---|---|
| `policz_oki_2027` | średnia (art. 23, 365/366 dni), zwolnienia OKI 25 / OKI 100 / OKI Ø (art. 26), podatek 2027 (0,85%, art. 43) i 2028+ (0,71% przy NBP 3,75%, art. 25 ust. 1) w pełnych złotych, próg opłacalności vs Belka 19% |
| `sprawdz_aktywo_w_oki` | koszyk aktywa (VWCE, BETA ETF WIG20TR, BETA ETF S&P 500 PLN-Hedged, EDO, złoto ETC, gotówka u brokera, opcje…) z artykułem ustawy i statusem klauzuli 70% w statutach BETA ETF |
| `kolejnosc_kont_2027` | po 10 i 20 latach: wszystko na OKI vs IKZE (12 039,60 zł) → IKE (30 099 zł) → OKI (100 000 zł) → zwykłe, PIT 12% / 32% |
| `porownaj_obligacje_skarbowe` | 8 obligacji MF z oferty grudzień 2026 (OTS, ROR, DOR, TOS, COI, EDO, ROS, ROD): zwykłe konto z Belką vs OKI 25 vs IKE, z opłatą za wcześniejszy wykup |
| `nadplata_kredytu_vs_etf` | skrócenie okresu vs niższa rata vs ETF po Belce, próg zwrotu ETF = oprocentowanie ÷ 0,81 |
| `policz_rebalancing_bez_belki` | ile wpłacić w każdy składnik, co do złotówki, żeby wrócić do wag bez sprzedawania |
| `wyciagnij_koszty_z_kid` | koszty z tekstu albo PDF-a KID i ile zjedzą po 10 i 20 latach wobec ETF 0,07% |
| `policz_zamiane_obligacji` | czy zerwać starą serię (EDO, COI, TOS…) i kupić nową z oferty: opłata za wykup + Belka, obie ścieżki na gotówkę do wykupu starej serii, miesiąc break-even |
| `policz_emeryture_swr_pln` | kapitał na wypłatę na rękę (IKE / zwykłe konto z Belką), czas dojścia, przeżywalność 30 lat w 69 oknach 1928–1996 i SAFEMAX dla 100/0, 80/20, 60/40, 50/50 |
| `policz_ppk_zostac_czy_wypisac` | PPK z ustawy (Dz.U. 2026 poz. 192): 2% + 1,5%, PIT od wpłaty pracodawcy, 250 zł + 240 zł z progiem art. 32; do 60. r.ż. vs zwrot (30% do ZUS, art. 105) vs wypisanie i ETF |
| `refinansowanie_kredytu_pl` | przeniesienie kredytu: różnica raty, koszty (sąd 300 zł, PCC 19 zł, wycena, pomost, prowizja, rekompensata z art. 40 ustawy o kredycie hipotecznym przed 36. mies.), miesiąc zwrotu i oszczędność do końca |
| `ppk_zostac_czy_zwrot_pl` | PPK prosto: ile w kieszeni bez PPK (wpłata + PIT), wartość konta, ile na rękę przy zwrocie przed 60. (art. 105) i przewaga nad wypisaniem |
| `osiemset_plus_18_lat_pl` | 800+ do 18. urodzin: konto 0% vs ROD vs ROS (transze z oferty MF, odnowienia, Belka, opłata za wykup) vs ETF 80/20 po Belce albo na IKE, nominalnie i realnie |
| `koszt_czekania_start_pl` | o ile wyższa wpłata po 1–10 latach zwłoki, żeby mieć ten sam kapitał w wieku docelowym, i ile mniej przy tej samej wpłacie |
| `auto_nowe_vs_uzywane_pl` | 10-letni koszt posiadania (utrata wartości, paliwo, OC/AC, serwis) nowego i używanego auta + koszt alternatywny inwestowania różnicy |
| `pit38_fifo_pl` | PIT-38 ze sprzedaży akcji i ETF: FIFO (art. 24 ust. 10) osobno na rachunek, waluty po kursie NBP D−1, prowizje, strata z 5 lat (art. 9 ust. 3), podatek 19% w pełnych złotych |
| `dywidenda_zagraniczna_wht_pl` | dywidendy zagraniczne: 19% minus podatek u źródła z limitem stawki z umowy (USA 15%) albo 19%, nadwyżka do odzyskania, dopłata do PIT-38 |
| `cztery_piate_etatu_pl` | 4/5 etatu: koszt netto miesięcznie i za wolny dzień, niższa emerytura ZUS (19,52%, tablica GUS 2026), różnica w ETF po 20 latach, kapitał „finansowego piątku” przy 4% |
| `oplata_tfi_vs_etf_i_acc_dist_pl` | ile opłata 2% zabiera wobec ETF 0,07% po 10/20/30 latach i przewaga ETF Acc nad Dist przy dywidendzie 2%/4% na zwykłym koncie z Belką |

Stopy w wejściu podajesz w procentach (`8` = 8%). W wyniku stopy są ułamkami (`0.0085` = 0,85%).

## Instalacja w 2 minuty

### 0. Jedną komendą (PyPI, po pierwszym wydaniu paczki)

```bash
pip install polski-finanse-mcp      # albo bez instalacji: uvx polski-finanse-mcp
```

W kliencie MCP: `"command": "uvx", "args": ["polski-finanse-mcp"]`. Paczka nie ma zależności.
Do czasu publikacji na PyPI działa wariant z gita poniżej.

**CLI w terminalu** (te same 19 narzędzi, parametry ze schematów MCP):

```bash
finanse-pl lista                                    # narzędzia i ich aliasy
finanse-pl pomoc obligacje                          # parametry jednego narzędzia
finanse-pl oki --srednia-oki100 150000              # podatek OKI 2027: 425 zł
finanse-pl obligacje --kwota 10000 --horyzont-lata 4 --json
finanse-pl mcp                                      # serwer MCP po stdio
```

### 1. Pobierz

```bash
git clone https://github.com/policzfinanse/polski-finanse-mcp.git
cd polski-finanse-mcp
python -m pip install .          # albo: uv pip install .
```

Bez instalacji też działa: `PYTHONPATH=src python -m finanse_pl_mcp`.

### 2a. Claude Desktop

Ustawienia → Developer → Edit Config, plik `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "finanse-pl": {
      "command": "finanse-pl-mcp"
    }
  }
}
```

Bez instalacji pakietu (Windows, ścieżka do sklonowanego folderu):

```json
{
  "mcpServers": {
    "finanse-pl": {
      "command": "python",
      "args": ["-m", "finanse_pl_mcp"],
      "env": { "PYTHONPATH": "C:\\Users\\Ty\\polski-finanse-mcp\\src" }
    }
  }
}
```

Z `uv`, bez klonowania: `"command": "uvx", "args": ["--from", "git+https://github.com/policzfinanse/polski-finanse-mcp", "finanse-pl-mcp"]`.

Zrestartuj Claude Desktop. W oknie czatu pojawi się 19 narzędzi `finanse-pl`.

### 2b. Claude Code

```bash
claude mcp add finanse-pl -- finanse-pl-mcp
```

### 2c. Cursor

`~/.cursor/mcp.json` (albo `.cursor/mcp.json` w projekcie): ten sam blok `mcpServers` co w Claude Desktop.

Inne klienty MCP (ChatGPT z MCP, Windsurf, Zed, Antigravity): serwer stdio, komenda `finanse-pl-mcp`.

### 3. Skill (opcjonalnie, także dla osób nietechnicznych)

Folder [`skill/finanse-pl-2027/`](skill/finanse-pl-2027/) to Claude Skill z wiedzą o OKI 2027, limitach,
obligacjach i zasadzie KNF/ESMA. Gdy MCP nie jest podpięty, Skill podaje dokładne wzory.

- Claude (aplikacja): Ustawienia → Capabilities → Skills → wgraj `dist/finanse-pl-2027.zip` (albo artefakt
  `finanse-pl-2027-skill` z ostatniego przebiegu CI; przebudowa: `python scripts/zbuduj_skill_zip.py`).
- Claude Code: skopiuj folder do `~/.claude/skills/finanse-pl-2027/`.

## Dokumentacja

Strona z katalogiem 19 narzędzi: `docs/index.html` (generuje `python scripts/zbuduj_docs.py`). Na GitHubie:
Settings → Pages → Deploy from a branch → `main` / `docs`.

## Claude, ChatGPT, Gemini i inni agenci

Te same 19 narzędzi poza MCP. Schematy generuje `python scripts/eksportuj_schematy.py` (test pilnuje, że są aktualne):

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

Prawdziwa odpowiedź (v0.2.0; od v1.0.0 dochodzi pole `policz_w_przegladarce`) (`result.structuredContent`, fragment; kwoty zaokrąglone do groszy, źródła skrócone):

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
  "klauzula": "Materiał edukacyjny i wyliczenie matematyczne, nie rekomendacja inwestycyjna ani doradztwo podatkowe (KNF/ESMA). …",
  "serwer": "finanse-pl-mcp 0.2.0"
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

361 testów sprawdza liczby 1:1 z modelem źródłowym (`tests/wzorce/`: OKI, kolejność kont, nadpłata, 8 obligacji,
rebalancing, emerytura i SWR z kalkulatora TS), zerwanie obligacji 1:1 z portem porównywarki i z przykładem MF
(101,75 zł), PPK na rachunkach ręcznych, koszyki aktywów, ekstrakcję KID (także z PDF), protokół JSON-RPC,
prawdziwy proces po stdio, **każde z 19 narzędzi przez klienta oficjalnego SDK `mcp`** i deterministyczny ZIP Skilla.
**Złote testy** (`tests/test_zlote_ustawa_mf.py`, 26 przypadków) nie porównują kodu z kodem: każda liczba jest
policzona ręcznie z artykułu ustawy OKI (art. 23, 25, 26, 43), ustawy o IKE/IKZE (art. 13, 13a, 34, 34a) albo ze
strony oferty MF (opłaty EDO 3 zł, COI 2 zł, TOS 1 zł, ROR 0,50 zł i ich pułapy), z rachunkiem w komentarzu.
Kolejne złote pliki: `test_zlote_refi_ppk.py` (art. 40 ustawy o kredycie hipotecznym, art. 105 ustawy o PPK),
`test_zlote_13_15.py` (800+, koszt czekania, auto), `test_zlote_pit38_wht.py` (FIFO, straty, waluty, dywidendy),
`test_zlote_18_19.py` (4/5 etatu, TER, Acc vs Dist). `test_fuzz_10k.py` puszcza 10 000 losowych i złośliwych wejść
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
- Zerwanie obligacji: marże i opłaty starej serii podajesz z jej listu emisyjnego; bez nich narzędzie bierze bieżącą ofertę.

---

## English summary

**finanse-pl-mcp** is a deterministic, zero-dependency MCP server (stdio, JSON-RPC 2.0) plus a Claude Skill for Polish
personal finance in 2027: the new OKI personal investment account (Journal of Laws 2026 item 1098), IKE/IKZE
retirement accounts, 8 Polish retail treasury bonds (December 2026 offer) and whether to break an old bond series,
the PPK employee capital plan (stay, opt out or early withdrawal), retirement capital with historical 30-year safe
withdrawal rates (69 US windows 1928–1996, SAFEMAX), mortgage overpayment vs ETF, no-sell rebalancing and fund cost
extraction from KID documents. Every answer cites the statute article or source, the data
date (18 Dec 2026) and an educational disclaimer. No network calls, no API keys; 361 pytest tests (CI on Python 3.10–3.12),
including 26 golden cases computed by hand from the statutes and the Ministry of Finance bond tables. Install with `pip install .` and point your MCP client at the `finanse-pl-mcp` command.
Educational tool, not investment or tax advice. Full English README: [README_EN.md](README_EN.md).

Licencja: MIT.
