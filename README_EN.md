# polski-finanse-mcp

> **In your browser, no install.** Not using an AI client, or don't want to install anything? The same formulas run
> as free calculators (in Polish): **[policzfinanse.pl](https://policzfinanse.pl)**: OKI 2027, treasury
> bonds, mortgage overpayment, rebalancing, KID fund costs, 4% retirement. Every server answer ends with a
> "Policz w przeglądarce" (compute it in your browser) link to the matching calculator. Author:
> [@michal_gorgolewski](https://www.instagram.com/michal_gorgolewski/).
> Polish README: [README.md](README.md).

**Polish personal-finance math for 2027, for your AI.** A deterministic MCP (Model Context Protocol) server plus a
Claude Skill that compute Poland's new OKI personal investment account (Journal of Laws 2026 item 1098), IKE / IKZE
retirement accounts, the 8 retail treasury bonds and whether to break an old series, the PPK employee capital plan,
retirement capital with historical safe withdrawal rates, mortgage overpayment vs ETF and refinancing, no-sell
rebalancing, fund costs from a KID document, PIT-38 capital gains by FIFO, foreign dividend tax, 800+ child savings,
cost of waiting, new vs used car, a 4-day work week, employment vs sole trader, the state pension gap, 50 ETFs, mutual funds vs index, home prices, RSU/ESPP, company cars and buy-to-let vs ETF (52 tools).

**Why:** a general chat model guesses. It mixes up the 25k / 100k PLN OKI exemption baskets, forgets that the tax rate
from 2028 is rounded *down*, or divides the average by the days you held the account. This server does not guess:
it runs code covered by 1556 tests, including *golden* cases computed by hand straight from the statute text, the Ministry of
Finance bond tables and our research cards (`tests/test_zlote_*.py`), so the tests do not just check the code
against itself, plus 10,000 seeded fuzz cases (`tests/test_fuzz_10k.py`): no unhandled errors, no NaN, no negative tax.

- Python 3.10+, **zero dependencies** (standard library). PDF KID parsing: optional `pypdf`.
- Runs locally over stdio: no network calls, no API key. You only pay for your own chat client.
- Every answer carries `zrodla` (statute article or source), `stan_danych` (data date, 18 Dec 2026), `klauzula`
  (educational disclaimer) and `zalozenia_i_uwagi` (model assumptions).
- Educational tool. Not investment, tax or legal advice (KNF / ESMA rules).

## 52 tools

| tool | what it computes | browser calculator |
|---|---|---|
| `policz_oki_2027` | OKI average value (art. 23, 365/366 days), exemptions up to PLN 25k and 100k (art. 26), tax 2027 (0.85%, art. 43) and 2028+ (19% of the NBP reference rate rounded down, art. 25), break-even vs 19% capital-gains tax | `/kalkulator-oki-2027` |
| `sprawdz_aktywo_w_oki` | tax basket of an asset on OKI (VWCE, BETA ETF WIG20TR, EDO, gold ETC, broker cash, options…) with the statute article | `/porownywarka-etf` |
| `kolejnosc_kont_2027` | after 10 and 20 years: everything on OKI vs IKZE (12,039.60 PLN) → IKE (30,099 PLN) → OKI (100,000 PLN) → taxable | `/rentgen-2027` |
| `porownaj_obligacje_skarbowe` | 8 treasury bonds from the December 2026 offer: taxable vs OKI vs IKE, with early-redemption fees | `/obligacje-skarbowe` |
| `nadplata_kredytu_vs_etf` | shorter term vs lower instalment vs ETF after tax; ETF hurdle = loan rate ÷ 0.81 | `/nadplata-kredytu` |
| `policz_rebalancing_bez_belki` | how much to add to each holding, to the złoty, to get back to target weights without selling | `/rebalancing` |
| `wyciagnij_koszty_z_kid` | costs from a KID text or PDF and what they eat over 10 and 20 years vs a 0.07% ETF | `/audytor-kid` |
| `policz_zamiane_obligacji` | break an old bond series and buy a new one? fee + tax, both paths in cash, break-even month | `/obligacje-skarbowe` |
| `policz_emeryture_swr_pln` | capital for a monthly net payout, time to get there, 30-year survival in 69 US windows 1928–1996, SAFEMAX | `/emerytura-4-procent` |
| `policz_ppk_zostac_czy_wypisac` | PPK by the statute: stay to 60 vs early withdrawal vs opt out and invest yourself | `/rentgen-2027` |
| `refinansowanie_kredytu_pl` | mortgage refinancing: instalment difference, all costs incl. the art. 40 early-repayment compensation before month 36, break-even month and savings to the end | `/refinansowanie-kredytu` |
| `ppk_zostac_czy_zwrot_pl` | PPK made simple: cash kept without PPK, account value, net payout on early withdrawal before 60 (art. 105), advantage over opting out | `/kalkulator-ppk` |
| `osiemset_plus_18_lat_pl` | 800+ child benefit saved until 18: 0% account vs ROD vs ROS family bonds vs 80/20 ETF after tax | `/800-plus-do-18-lat` |
| `koszt_czekania_start_pl` | how much higher the monthly payment must be after 1–10 years of delay to reach the same capital | `/koszt-czekania` |
| `auto_nowe_vs_uzywane_pl` | 10-year total cost of a new vs used car plus the opportunity cost of investing the difference | `/nowe-czy-uzywane-auto` |
| `pit38_fifo_pl` | PIT-38 capital gains on shares and ETFs: FIFO per account, NBP D−1 FX rates, fees, 5-year loss carry-forward, 19% tax | `/pit-38-etf-fifo-dywidendy` |
| `dywidenda_zagraniczna_wht_pl` | foreign dividends: 19% minus withholding tax capped at the treaty rate (US 15%) or 19%, top-up for PIT-38 | `/pit-38-etf-fifo-dywidendy` |
| `cztery_piate_etatu_pl` | 4-day week (80% FTE): net cost per month and per day off, lower state pension, the gap invested for 20 years, capital that replaces it at 4% | `/cztery-piate-etatu` |
| `oplata_tfi_vs_etf_i_acc_dist_pl` | what a 2% fund fee takes vs a 0.07% ETF over 10/20/30 years and accumulating vs distributing ETF after 19% dividend tax | `/oplaty-ter` |
| `kalkulator_uop_vs_jdg_2027` | employment contract vs sole trader (progressive, 19% flat, lump-sum 8.5/12/14/15/17%) at the same cost to the company: social and health contributions 2027, IKZE relief, invoice that matches the salary | `/kalkulator-uop-vs-jdg-2027` |
| `luka_emerytalna_zus` | state pension estimate in today's money, replacement rate, gap to your target and the monthly payment that closes it | `/kalkulator-emerytura-zus-luka` |
| `porownaj_etf_pl` | 50 ETFs for Polish investors (41 UCITS, 9 Warsaw-listed): ISIN, TER, withholding tax estimate, Acc/Dist, OKI status, cost in PLN | `/porownywarka-etf` |
| `optymalizuj_kolejnosc_kont` | where each monthly contribution goes: cushion, PPK, IKZE, IKE, OKI, taxable, with tax savings in PLN | `/rentgen-2027` |
| `zerwij_czy_trzymaj_obligacje` | redeem a treasury bond early or hold: accrued interest, capped fee, tax, 8 replacement series and the break-even deposit rate | `/zrywanie-obligacji-edo-tos-kiedy-sie-oplaca` |
| `wynajem_vs_etf` | buy-to-let with a mortgage vs the same money in an ETF or EDO bonds after 10, 20 and 30 years, plus the break-even rent | `/mieszkanie-na-wynajem-vs-edo-i-etf-polska` |
| `sprawdz_fundusz_tfi` | your Polish mutual fund vs a simple index after 3, 5 and 10 years (you enter both returns and the fee) and the fee of a comparable ETF | `/audytor-tfi` |
| `ceny_mieszkan_miasto` | transaction prices per m² in 17 Polish cities (National Bank of Poland, since 2006), in average salaries and after inflation | `/ceny-mieszkan-17-miast` |
| `policz_dywidendy_vs_etf` | dividend stocks vs an accumulating ETF in a taxable, IKE, IKZE and OKI account: withholding tax, 19% tax, net result | `/dywidendy-czy-etf-akumulujacy` |
| `policz_rsu_espp` | RSU and ESPP: income tax at vesting, 19% tax at sale, the date of the exchange rate to use | `/kalkulator-rsu-espp` |
| `policz_leasing_co2_2027` | company car: operating lease vs loan vs cash with the CO2-based cost limits of PLN 100k, 150k and 225k | `/nowe-czy-uzywane-auto` |
| `policz_luke_zus` | state pension forecast for birth years 1965–2005: replacement rate and the monthly gap, also with longer life expectancy | `/kalkulator-emerytura-zus-luka` |
| `policz_koszt_auta_tco` | total cost of owning a private car: depreciation, fuel, insurance, service and cost of money, per month and per km | `/nowe-czy-uzywane-auto` |
| `koszt_brokera_ike_ikze_oki` | what a Polish broker charges per purchase and per year on IKE, IKZE and OKI: commission with its minimum, currency conversion, account fee | `/porownywarka-brokerow` |
| `ulga_na_powrot` | relief for people moving (back) to Poland: income tax saved per year and over 4 years, with the PLN 85,528 cap and the statutory conditions | `/kalkulator-uop-vs-jdg-2027` |
| `podatki_pensja_2027` | where the full cost of your work goes: employer and employee contributions, health, income tax, net pay; employment, contract of mandate, sole trader; optional VAT | `/kalkulator-uop-vs-jdg-2027?tryb=mapa` |
| `krach_historyczny_pln` | starting to invest in US stocks right before a crash (since 2000), in PLN: currency effect, inflation and the cost of panic selling, yearly data | `/backtester-pln?tryb=krachy` |
| `kolejnosc_zwrotow_emerytura` | sequence-of-returns risk: the same returns in two orders, with a bond buffer, fixed mix or a ±15% payout band, plus every US start year since 1928 | `/bezpieczna-stopa-wyplat-polska?tryb=kolejnosc` |
| `coast_fire_pl` | Coast and Barista FIRE with the Polish state pension and tax on IKE, IKZE, OKI and taxable accounts | `/emerytura-4-procent?tryb=coast` |
| `obligacje_drabina` | treasury bond ladder: how many bonds to buy each month for a chosen monthly payout, or one amount split across maturities | `/obligacje-skarbowe` |
| `kolejnosc_wyplat_emerytura_60_90` | retirement withdrawal order from age 60 to 90 across taxable, OKI, IKZE and IKE accounts: total tax, how long the money lasts, what is left | `/poduszka-gotowkowa-a-emerytura-sekwencja-stop` |
| `prog_odwrocenia_porownania` | break-even finder for seven comparisons: ETF return vs mortgage overpayment, rent, contractor invoice, leasing, OKI, deposit rate vs bonds, ETF fee vs dividends | `/nadplata-kredytu` |
| `majatek_netto_percentyl_nbp` | household net worth against the 2016 NBP and Statistics Poland survey (the latest for Poland), adjusted for inflation | `/majatek-netto-polska` |
| `polska_vs_ue_eurostat` | Poland vs Germany, Czechia, France, Spain, Sweden and the EU average: saving rate, purchasing power, prices, housing cost since 2005 | `/polska-vs-ue-finanse` |
| `percentyl_zarobkow_gus` | share of employees in Poland earning less than you (Statistics Poland, June 2026), and your pay against the median in the country, county and age group | `/zarobki-percentyl-gus` |
| `powiat_finanse_gus` | 380 counties: median pay, unemployment, price per m², residents of retirement age and the population forecast to 2060, with national and regional rank | `/mapa-polski-powiaty` |
| `marza_bankow_nbp` | average rates on new deposits and loans since 2015 (NBP) and the gap between them, next to the NBP rate and EDO bonds | `/marza-bankow-nbp` |
| `czy_dostales_podwyzke_gus` | past and present pay after Polish CPI (since 1995): what you need today to buy the same | `/czy-dostales-podwyzke` |
| `koszt_godziny_zycia` | real hourly pay including commute and work costs, and a price in hours, days and months of work | `/ile-godzin-pracy` |
| `kula_sniezna_vs_lawina` | several debts at once: highest rate first (avalanche) or smallest first (snowball), with interest and end dates | `/nadplata-kredytu` |
| `koszty_tfi_oficjalne_kid` | median yearly cost in 4 fund groups from KID documents of 12 Polish fund companies (not the whole market), next to your own fund | `/raporty/koszty-tfi-2027` |
| `jdg_vs_spolka_2027` | sole trader (3 tax forms) next to a limited company on standard and Estonian CIT: taxes, contributions, dividend and retained profit | `/kalkulator-uop-vs-jdg-2027` |
| `timing_vs_dca_pln` | six ways to buy US stocks in PLN since 1996: in January, monthly, best and worst month, only after a drop, never | `/badania/czekanie-na-krach-vs-dca` |

Rates in the input are percentages (`8` = 8%). Rates in the output are fractions (`0.0085` = 0.85%); fields ending in `_proc` are percentages.

## Install in 2 minutes

```bash
git clone https://github.com/policzfinanse/polski-finanse-mcp.git
cd polski-finanse-mcp
python -m pip install .          # or: uv pip install .
```

**Claude Desktop:** Settings → Developer → Edit Config, then paste [examples/claude_desktop_config.json](examples/claude_desktop_config.json):

```json
{ "mcpServers": { "finanse-pl": { "command": "finanse-pl-mcp" } } }
```

**Claude Code:** `claude mcp add finanse-pl -- finanse-pl-mcp`
**Cursor:** the same `mcpServers` block in `~/.cursor/mcp.json`.
**Google Antigravity:** agent panel → "…" → MCP Servers → Manage MCP Servers → View raw config, then the same `mcpServers` block.
**No clone, with uv:** `"command": "uvx", "args": ["--from", "git+https://github.com/policzfinanse/polski-finanse-mcp", "polski-finanse-mcp"]` (the package is not on PyPI yet).

The optional Claude Skill (`skill/finanse-pl-2027/`, ZIP in `dist/`) carries the same rules for chats without MCP.

## Quick demo, no AI needed

```bash
echo '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"policz_oki_2027","arguments":{"srednia_oki25":75000}}}' | finanse-pl-mcp
```

75,000 PLN in savings on OKI at 4%: 25,000 PLN exempt, tax 50,000 × 0.85% = **425 PLN** in 2027. The same 50,000 PLN
on a regular account pays 2,000 × 19% = **380 PLN** of capital-gains tax, so below 4.47% (0.85% ÷ 0.19) the surplus
is better off outside OKI. Example prompts with real outputs (in Polish): [examples/10_PRZYKLADOWYCH_PROMPTOW.md](examples/10_PRZYKLADOWYCH_PROMPTOW.md).

## Tests

```bash
python -m pip install -e ".[dev,sdk-test]"
python -m pytest
```

CI runs on Python 3.10, 3.11 and 3.12, starts the real stdio server and calls every tool through the official `mcp`
SDK client. All legal constants live in one audited block in `src/finanse_pl_mcp/oki.py`; a test fails if a legal
number appears anywhere else, or if a 2025/2026 limit comes back.

## Protocol

stdio, JSON-RPC 2.0, one message per line. `initialize` for revisions 2024-11-05 … 2025-11-25 and the stateless
2026-07-28 revision (`_meta` version, `server/discover`). Methods: `ping`, `tools/list`, `tools/call`. Logs on stderr only.

## Limits

- Law and offers as of 18 Dec 2026 (tools 20 to 25: 22 Dec 2026); the bond offer changes monthly (`src/finanse_pl_mcp/dane/`).
- The OKI rate from 2028 depends on the NBP rate of 31 Oct 2027: 0.71% assumes 3.75% stays.
- Models have explicit simplifications (constant return, one-off deposit); each answer lists them.
- Retirement: US history 1928–2025, not Polish; there are no full 30-year PLN windows.

Contributing: [CONTRIBUTING.md](CONTRIBUTING.md) (in Polish). Security: [SECURITY.md](SECURITY.md). License: [MIT](LICENSE).

## Shared formulas for developers

[`packages/`](packages/README.md#english) holds the same math as pure functions in Python and TypeScript, plus 511 golden vectors in JSON to test your own code.
