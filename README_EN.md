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
cost of waiting, new vs used car, a 4-day work week, employment vs sole trader, the state pension gap, 50 ETFs, mutual funds vs index, home prices, RSU/ESPP, company cars and buy-to-let vs ETF (128 tools).

**Why:** a general chat model guesses. It mixes up the 25k / 100k PLN OKI exemption baskets, forgets that the tax rate
from 2028 is rounded *down*, or divides the average by the days you held the account. This server does not guess:
it runs tested code, including *golden* cases computed by hand straight from the statute text, the Ministry of
Finance bond tables and our research cards (`tests/test_zlote_*.py`), so the tests do not just check the code
against itself, plus 10,000 seeded fuzz cases (`tests/test_fuzz_10k.py`): no unhandled errors, no NaN, no negative tax.

- Python 3.10+, **zero dependencies** (standard library). PDF KID parsing: optional `pypdf`.
- Runs locally over stdio: no network calls, no API key. You only pay for your own chat client.
- Every answer carries `zrodla` (statute article or source), `stan_danych` (data date, 18 Dec 2026), `klauzula`
  (educational disclaimer) and `zalozenia_i_uwagi` (model assumptions).
- Educational tool. Not investment, tax or legal advice (KNF / ESMA rules).

## 128 tools

| tool | what it computes | browser calculator |
|---|---|---|
| `policz_oki_2027` | OKI average value (art. 23, 365/366 days), exemptions up to PLN 25k and 100k (art. 26), tax 2027 (0.85%, art. 43) and 2028+ (19% of the NBP reference rate rounded down, art. 25), break-even vs 19% capital-gains tax | `/kalkulator-oki-2027` |
| `sprawdz_aktywo_w_oki` | tax basket of an asset on OKI (VWCE, BETA ETF WIG20TR, EDO, gold ETC, broker cash, options…) with the statute article | `/porownywarka-etf` |
| `kolejnosc_kont_2027` | after 10 and 20 years: everything on OKI vs IKZE (12,039.60 PLN) → IKE (30,099 PLN) → OKI (100,000 PLN) → taxable | `/rentgen-2027` |
| `porownaj_obligacje_skarbowe` | 8 treasury bonds from the January 2027 offer: taxable vs OKI vs IKE, with early-redemption fees | `/obligacje-skarbowe` |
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
| `anatomia_pensji_klin_pl` | a salary split into employer and employee contributions, health, income tax in three bands and take-home pay; the day of the year you start working for yourself | `/anatomia-pensji` |
| `limit_30_krotnosci_miesiace` | the yearly cap on pension contributions (PLN 300,990): the month you pass it and take-home pay in each of 12 months | `/kalkulator-uop-vs-jdg-2027` |
| `ryczalt_zdrowotna_klif_2027` | lump-sum taxpayers: health contribution, distance to the PLN 60,000 and 300,000 thresholds and the loss just above them | `/kalkulator-uop-vs-jdg-2027` |
| `dzialalnosc_nierejestrowana_limit_2027` | unregistered activity: the quarterly limit of PLN 11,137.50, the month you pass it and the income tax | `/kalkulator-uop-vs-jdg-2027` |
| `darowizna_spadek_sdz2` | gift and inheritance tax by family group, the exemption for close family, the right form and the deadline | `/spadek-i-darowizna` |
| `ulga_mieszkaniowa_5_lat` | selling a flat within 5 years: the 19% tax, the housing relief, how much more to spend and the deadlines | `/mieszkanie-na-wynajem-vs-edo-i-etf-polska` |
| `obligacje_zamiana_starej_serii` | your bond series code (453 live series) → value today, value at maturity and whether a new series pays more | `/zrywanie-obligacji-edo-tos-kiedy-sie-oplaca` |
| `powiat_porownaj_380` | two of 380 counties side by side: pay, unemployment, price per m², years of pay for a flat, population to 2060 | `/mapa-polski-powiaty` |
| `koszt_dziecka_0_18_pl` | the cost of a child from 0 to 18 from official data, after family benefits and tax relief, with a room in one of 17 cities | `/koszt-dziecka-polska` |
| `sprawdz_rade_empirycznie` | 50 popular money tips tested on Polish data: verdict, share of cases, a table of periods and sources | `/sprawdzam` |
| `para_wspolny_pit_i_limity_2027` | two people: separate vs joint income tax, combined IKE, IKZE and OKI limits, and the relief at full IKZE | `/finanse-w-parze` |
| `cfo_tlh_multi_broker_fifo` | losses across brokers: FIFO per account, how many units to sell and how much less tax this year | `/pit-38-etf-fifo-dywidendy` |
| `cfo_nieruchomosc_wynajem_vs_etf` | a mortgaged rental flat: XIRR and ROE after tax, vacancy and repairs, next to an ETF and inflation bonds | `/mieszkanie-na-wynajem-vs-edo-i-etf-polska` |
| `cfo_kalendarz_plynnosci_12m` | a 12-month cash calendar with one-off costs, the weakest month and how much to set aside now | `/poduszka-finansowa` |
| `cfo_stress_test_rodziny` | a 0-100 household stress test: job loss, long illness, higher rates and inflation, with the missing amount | `/poduszka-finansowa` |
| `cfo_kolejnosc_wyplat_emerytura` | 4 withdrawal orders across accounts together with the state pension taken now, 2 or 5 years later | `/poduszka-gotowkowa-a-emerytura-sekwencja-stop` |
| `cfo_czy_stac_mnie` | a big purchase without touching the emergency fund: the gap, months of saving, the real cost of instalments and retirement impact | `/ile-godzin-pracy` |
| `cfo_optymalizuj_3_ruchy` | an anonymous profile → the 3 moves with the largest gain in 12 months: PPK, IKZE, joint tax, debts, mortgage, fund, bonds | `/rentgen-2027` |
| `policz_regule_pl` | 42 functions of the Polish financial rules package 2020-2027 behind one tool | `/benchmark-ai` |
| `symulacja_monte_carlo_portfela_pl` | thousands of futures of a PLN portfolio, drawn from whole years 1995-2026, after inflation | `/backtester-pln` |
| `backtest_portfela_pln_1995_2026` | every rolling period since 1995 for savings or withdrawals, worst start date included | `/backtester-pln` |
| `wrazliwosc_tornado_pl` | which assumption moves your result the most | `/koszt-czekania` |
| `cztery_czarne_labedzie_pl` | your portfolio in the crashes of 2000, 2008, 2020 and 2022, in PLN | `/backtester-pln?tryb=krachy` |
| `pit38_pelny_nbp_d1_pl` | full PIT-38: FIFO, NBP rate of the previous working day, foreign dividends and losses from 5 years | `/pit-38-etf-fifo-dywidendy` |
| `kurs_nbp_d1_pl` | the NBP rate the tax office expects for a given day, 2018-2026 | `/pit-38-etf-fifo-dywidendy` |
| `strata_gieldowa_5_lat_pl` | ways to deduct a stock market loss within 5 years and the tax under each | `/pit-38-etf-fifo-dywidendy` |
| `plan_darowizn_grupa_zero` | several gifts at once: 5-year limits, forms and deadlines per person | `/spadek-i-darowizna` |
| `renta_wdowia_2027` | widow's pension from 2027: two variants, limit and conditions | `/kalkulator-emerytura-zus-luka` |
| `subkonto_jdg_2027` | how much of each invoice to set aside (VAT, ZUS, health, lump-sum tax) | `/kalkulator-uop-vs-jdg-2027` |
| `jdg_formy_opodatkowania_2027` | three tax forms for a sole trader compared | `/kalkulator-uop-vs-jdg-2027` |
| `zus_jdg_etapy_2027` | ZUS contributions of a new business, stage by stage | `/kalkulator-uop-vs-jdg-2027` |
| `straznik_oki_25k_100k` | will you stay within the OKI tax-free limits this year | `/kalkulator-oki-2027` |
| `oki_czy_belka_prog` | from what yearly gain OKI beats a regular account | `/kalkulator-oki-2027` |
| `rolowanie_obligacji_mf_prog` | the margin of a new bond series that makes an early swap worth it | `/zrywanie-obligacji-edo-tos-kiedy-sie-oplaca` |
| `stopa_ror_dor_dzien_nbp` | which day's NBP rate sets ROR and DOR bonds | `/obligacje-skarbowe` |
| `symulator_ustawy_pl` | what a proposed law would change for you (a simulation, not the law in force) | `/anatomia-pensji` |
| `podatki_2020_2027_pl` | the same contract under the rules of each year 2020-2027 | `/anatomia-pensji` |
| `stala_prawna_pl` | any legal constant with its article, date and source link | `/benchmark-ai` |
| `harmonogram_kredytu_pl` | mortgage payments, interest, balance and overpayments | `/nadplata-kredytu` |
| `wczesniejsza_splata_rekompensata_pl` | the most a bank can charge for early repayment | `/nadplata-kredytu` |
| `rrso_raty_pl` | APR and real cost of instalments | `/ile-godzin-pracy` |
| `cel_oszczedzania_pl` | monthly saving needed for a goal in today's prices | `/koszt-czekania` |
| `wyplata_przed_czasem_ike_ikze_ppk` | early withdrawal from IKE, IKZE and PPK, cheapest first | `/kalkulator-ppk` |
| `ulga_ikze_zwrot_pl` | the 2027 IKZE tax refund to the zloty | `/rentgen-2027` |
| `wyniki_badan_polska` | results of 20 studies on Polish data | `/badania/30-lat-inflacji-w-polsce` |
| `sprawdz_gmine_pl` | any of 2,479 municipalities: local taxes, spending, debt, population and rank | `/mapa-gmin-3d` |
| `rownowaznik_pensji_18_miast` | the net and gross salary you need in another city to keep the same money after housing and transit | `/ile-warta-pensja-w-innym-miescie` |
| `na_co_ida_moje_podatki_2027` | where your yearly taxes go, split by the 2027 state budget, ZUS, NFZ and local governments | `/twoj-rachunek-od-panstwa-2027` |
| `kolejnosc_krokow_2027` | what to do first with spare money in 2027: costly debt, emergency fund, PPK, mortgage, IKZE, IKE, OKI, with amounts and months | `/kolejnosc-pieniedzy` |
| `wczesniejsza_emerytura_45_95_pl` | the earliest age (45-70) at which savings last to 95, including the years before the state pension | `/emerytura-4-procent` |
| `przerwa_w_pracy_pl` | a 1-12 month career break: cash needed, lost net pay and lost pension contributions | `/cztery-piate-etatu` |
| `zasilek_macierzynski_2027_pl` | maternity and parental allowance for both parents: 81.5% with a request within 21 days or 100% and 70% | `/finanse-w-parze` |
| `plan_wplat_na_emeryture_pl` | monthly amounts for PPK, IKZE, IKE and OKI that close a given state pension gap | `/kalkulator-emerytura-zus-luka` |
| `stala_czy_zmienna_stopa_pl` | fixed vs variable mortgage rate over 5 years and the break-even change in rates | `/stala-czy-zmienna-stopa` |
| `cenniki_etf_prowizja_pl` | four sample ETF fee schedules plus your own, monthly vs quarterly purchases | `/prowizja-etf` |
| `gdzie_trzymac_pieniadze_horyzont_pl` | money needed at a given date: which treasury bonds mature in time and how often stocks and cash lost value over such periods | `/kolejnosc-pieniedzy` |
| `sciezka_pierwsze_mieszkanie_pl` | buying a first home in five steps: cash needed, payment today and after a 2 pp rise, buffer | `/wklad-10-czy-20-procent` |
| `sciezka_etat_na_b2b_pl` | from employment to B2B in five steps: break-even invoice, tax form, social security stages | `/kalkulator-uop-vs-jdg-2027` |
| `sciezka_wolna_gotowka_30_dni_pl` | a plan for spare cash or an inheritance: tax, debt, buffer, time horizons, account limits | `/spadek-i-darowizna` |
| `sciezka_pierwsze_inwestowanie_pl` | first steps in investing: readiness, cost of waiting and fees, drawdown, commission | `/zacznij-tutaj` |
| `sciezka_rodzina_i_dziecko_pl` | expecting a child: benefit, first-year cost, joint tax return, buffer, child benefit saved to 18 | `/macierzynski-i-rodzina-2027` |
| `sciezka_emerytura_po_45_pl` | retirement plan after 45: net state pension, gap, contributions, survivor pension | `/ile-dostane-emerytury-z-zus-luka` |
| `oblicz_od_celu` | work backwards from a goal: retirement income, emergency fund, down payment or paying a mortgage off years earlier | `/nadplata-kredytu` |
| `pobierz_badanie` | one of 30 studies on Polish data by number: finding, figures, limits and sources | `/badania/30-lat-inflacji-w-polsce` |
| `zweryfikuj_stawke_2027` | a 2027 rate or limit with a verbatim quote from the official journal; also checks a figure you found online | `/benchmark-ai` |
| `pit_z_ulgami_2027` | 2027 income tax from employment with several reliefs combined: under-26, returning residents, 4+ children, seniors, IKZE, home insulation, children | `/anatomia-pensji` |
| `podatek_od_najmu_2027` | 2027 flat tax on private rental income, incl. the couple threshold and the 15% rate for related tenants | `/mieszkanie-na-wynajem-vs-edo-i-etf-polska` |
| `pit38_z_podsumowania_2027` | capital gains tax from yearly totals: gain or loss, past losses, foreign dividends | `/pit-38-etf-fifo-dywidendy` |
| `archiwum_stop_kursow_zlota_pl` | NBP rate, WIBOR, EUR, USD, CHF and gold for any month since 2000 | `/badania/30-lat-inflacji-w-polsce` |
| `waloryzacja_konta_zus_pl` | how an amount recorded in ZUS has been indexed, with the official act for each year | `/kalkulator-emerytura-zus-luka` |
| `kryptowaluty_pit38_lata_pl` | crypto tax for 2020-2027 with unused costs carried forward | `/pit-38-etf-fifo-dywidendy` |
| `sprzedaz_zlota_i_rzeczy_pl` | private sale of gold, coins, cash or a car: first tax-free day and tax if sold earlier | `/pit-38-etf-fifo-dywidendy` |
| `roczna_skladka_zdrowotna_2027` | annual health contribution settlement for the self-employed | `/kalkulator-uop-vs-jdg-2027` |
| `odsetki_za_zwloke_pl` | interest on late tax or ZUS payments, with every rate change | `/kalkulator-uop-vs-jdg-2027` |
| `terminy_finansowe_2027_pl` | 2027 deadlines for income tax, ZUS, VAT and IKE, moved to the next working day | `/kalkulator-uop-vs-jdg-2027` |
| `spadek_bez_testamentu_i_zachowek_pl` | intestate shares and the reserved share (zachowek) under the Civil Code | `/spadek-i-darowizna` |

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
**ChatGPT:** it only connects to a public HTTPS address. Run `finanse-pl http --port 8765`, open a tunnel (for example `cloudflared tunnel --url http://localhost:8765`) and add the tunnel URL ending in `/mcp` as a custom connector in [developer mode](https://help.openai.com/en/articles/12584461-developer-mode-and-mcp-connectors), without authentication. Anyone who knows the URL can use it, so close the tunnel afterwards. Over HTTP the server never reads files from your disk.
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

stdio, JSON-RPC 2.0, one message per line, or `POST /mcp` over HTTP (`finanse-pl http`). `initialize` for revisions 2024-11-05 … 2025-11-25 and the stateless
2026-07-28 revision (`_meta` version, `server/discover`). Methods: `ping`, `tools/list`, `tools/call`. Logs on stderr only.

## Limits

- Law and offers as of 18 Dec 2026 (newer tools: up to 24 Dec 2026, see `stan_danych` in each answer); the bond offer changes monthly (`src/finanse_pl_mcp/dane/`).
- The OKI rate from 2028 depends on the NBP rate of 31 Oct 2027: 0.71% assumes 3.75% stays.
- Models have explicit simplifications (constant return, one-off deposit); each answer lists them.
- Retirement: US history 1928–2025, not Polish; there are no full 30-year PLN windows.

Contributing: [CONTRIBUTING.md](CONTRIBUTING.md) (in Polish). Security: [SECURITY.md](SECURITY.md). License: [MIT](LICENSE).

## Shared formulas for developers

[`packages/`](packages/README.md#english) holds the same math as pure functions in Python and TypeScript, plus 750 golden vectors in JSON to test your own code.
