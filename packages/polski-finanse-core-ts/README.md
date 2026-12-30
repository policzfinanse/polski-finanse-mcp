# polski-finanse-core

Wspólne wzory polskich finansów osobistych na 2027 rok. Ta sama matematyka w Pythonie i w TypeScripcie, bez zależności, bez sieci i bez plików z dysku użytkownika.
Każda funkcja dostaje dane i parametry, a zwraca wynik: `funkcja(dane, params)`.

**[English below](#english)**

| funkcja (Python i wektory / TypeScript) | co liczy |
|---|---|
| `oki_podatek` / `okiPodatek` | podatek na OKI od średnich wartości z roku |
| `oki_po_latach` / `okiPoLatach` | jedna wpłata na OKI po latach, z podatkiem co roku |
| `konta_po_latach` / `kontaPoLatach` | ta sama wpłata na IKE, IKZE i zwykłym koncie |
| `obligacja` | 8 obligacji skarbowych według listów emisyjnych: wykup w terminie, przed terminem i zakup kolejnej serii; zwykłe konto, IKE, OKI |
| `ppk` | zostać do 60. urodzin, wypłacić wcześniej albo się wypisać |
| `umowa_o_prace` / `umowaOPrace` | rok na etacie: składki, zdrowotna, PIT, na rękę |
| `umowa_zlecenie` / `umowaZlecenie` | rok na zleceniu |
| `dzialalnosc` | rok na działalności: skala, liniowy, ryczałt; najniższa zdrowotna w roku kalendarzowym 2027 to 5333,04 zł (styczeń od 4806 zł, od lutego od 4950 zł) |
| `ulga_na_powrot` / `ulgaNaPowrot` | PIT z ulgą na powrót i bez niej |
| `pit38` | sprzedaż akcji i ETF-ów metodą FIFO, z kursem i stratami z lat ubiegłych |
| `dywidenda` | dopłata podatku od dywidendy z zagranicy, z limitem odliczenia z umowy (USA 15%, dla innych krajów podajesz go sam) |
| `xirr` | roczna stopa zwrotu z wpłat i wypłat o dowolnych datach |
| `nadplata_kredytu` / `nadplataKredytu` | ile odsetek i miesięcy oszczędza nadpłata |
| `krach_w_zlotych` / `krachWZlotych` | akcje z USA w złotych od wybranego roku (2000-2025, dane roczne) |
| `coast_fire` / `coastFire` | ile mieć dziś, żeby bez nowych wpłat dojść do emerytury z portfela |
| `block_bootstrap_pln` / `blockBootstrapPLN` | wiele możliwych przyszłości portfela z akcji, obligacji, złota i gotówki: pasma P10-P90 po inflacji, szansa straty, spadki od szczytu |
| `korelacje_pln` / `korelacjePLN` | jak te cztery klasy chodziły razem od 1995 r. |
| `kolejnosc_wyplat` / `kolejnoscWyplat` | trzy kolejności wypłat ze zwykłego konta, OKI, IKZE i IKE na emeryturze: podatki, na ile lat starczy, ile zostanie |
| `prog_odwrocenia` / `progOdwrocenia` | wartość jednego założenia, przy której dwa wybory dają tyle samo; `znajdzProg` w TypeScripcie przyjmuje własną funkcję |
| `stres_raty` / `stresRaty` | rata i jej udział w dochodzie po zmianie stóp, także po końcu stałego oprocentowania |
| `majatek_percentyl` / `majatekPercentyl` | majątek na tle gospodarstw domowych z badania NBP i GUS z 2016 r. (dane: EBC, przeliczenie na złote nasze) |
| `minuty_pracy` / `minutyPracy` | cena w minutach pracy |
| `podwyzka` | dawna i dzisiejsza pensja po inflacji GUS od 1995 r. |
| `godzina_zycia` / `godzinaZycia` | stawka za godzinę z dojazdami i kosztami pracy, cena zakupu w godzinach |
| `splata_dlugow` / `splataDlugow` | kilka długów: same raty, lawina i kula śnieżna przy tej samej kwocie co miesiąc |
| `koszty_tfi` / `kosztyTfi` | ile po latach zabiera fundusz z kosztem jak mediana kategorii (KID 12 towarzystw, nie cały rynek) albo z podaną opłatą |
| `jdg_vs_spolka` / `jdgVsSpolka` | działalność w trzech formach obok spółki z o.o. na zwykłym i estońskim CIT |
| `timing_vs_dca` / `timingVsDca` | sześć sposobów zakupu akcji z USA w złotych: od razu, co miesiąc, w najlepszym i najgorszym miesiącu, po spadku i wcale |

Folder [`polskie-reguly-finansowe/`](polskie-reguly-finansowe/) to osobny pakiet 42 reguł podatkowych, składkowych i kredytowych na lata 2020-2027. W Pythonie jest w `finanse_pl_mcp.reguly`.
W wektorach te funkcje mają przedrostek `reguly.` i wzorzec `wyrocznia`: wynik policzył osobny program, a obie wersje muszą go oddać co do grosza.

## Użycie

Kwoty są w złotych, stopy jako ułamek (`0.05` to 5%). Wyniki nie są zaokrąglane, oprócz pól z końcówką `_zl`: to pełne złote, jak w zeznaniu podatkowym.

```python
from polski_finanse_core import umowa_o_prace
umowa_o_prace({"brutto_mies": 10_000})["na_reke"]   # 85762.92 za rok
```

```ts
import { umowaOPrace } from "polski-finanse-core";
umowaOPrace({ brutto_mies: 10_000 }).na_reke; // 85762.92 za rok
```

Pakietów nie ma w PyPI ani w npm. Python: `pip install ./packages/polski-finanse-core-py`. TypeScript: skopiuj folder `polski-finanse-core-ts` do swojego projektu.
Kod jest w plikach `.ts`: działa z Vite, esbuild i Node 22.18 albo nowszym (Node nie uruchamia plików `.ts` z folderu `node_modules`, tam potrzebny jest bundler).

Inny rok albo inna oferta obligacji: przekaż własne `params` o tym samym kształcie co `PARAMS`.

## Losowanie całych kawałków historii

`block_bootstrap_pln` składa możliwe przyszłości z bloków po 12 albo 24 kolejne miesiące prawdziwej historii (od marca 1995 r.). Miesiąc akcji idzie zawsze z inflacją,
złotem i kursem z tego samego miesiąca, więc długie bessy i skoki inflacji zostają w całości. Kwoty są po inflacji. To samo ziarno daje ten sam wynik w obu językach.

```ts
import { blockBootstrapPLN } from "polski-finanse-core";
const w = blockBootstrapPLN({ udzialy: { akcje: 60, obligacje: 30, zloto: 10 }, lata: 20, start: 100_000, wplata_mies: 1000 });
w.p10; w.p50; w.p90; // koniec każdego roku
```

5000 scenariuszy na 30 lat liczy się ok. 40 ms (Node 24, zwykły komputer). Funkcja jest czysta, więc na stronie uruchom ją w Web Workerze.

Dane (`HISTORIA_PLN`) nie są objęte licencją MIT, źródła stoją w polu `zrodla`:
- akcje: S&P 500 z dywidendami według Roberta J. Shillera ([shillerdata.com](https://shillerdata.com/)) razy kurs NBP. To akcje z USA, a nie z całego świata. Przy wykresie podaj autora i link,
- obligacje: wszystkie serie EDO od 2005 r. (Ministerstwo Finansów), wcześniej model: inflacja plus 2 punkty procentowe, bo tych obligacji jeszcze nie było w ofercie,
- złoto: Bank Światowy (CC BY 4.0) razy kurs NBP do 2012 r., potem cena NBP,
- gotówka: stopa NBP, a do lutego 1998 r. stopa jednodniowa z rynku pieniężnego (Eurostat). Zwykłe konto płaciło mniej,
- inflacja: GUS.

Wyniki są przed podatkiem. Historia ma 31 lat, więc losowanie nie pokaże niczego gorszego niż to, co się w tym czasie wydarzyło.

## Złote wektory

`golden_vectors_v2027.json` to lista przypadków: dane i oczekiwany wynik. Możesz sprawdzić nimi własny kod w dowolnym języku. Pole `wzorzec` mówi, skąd jest wynik:
`reczny` (policzony na kartce), `konstrukcja` (dane zbudowane ze znanej odpowiedzi) albo `serwer` (policzył go serwer polski-finanse-mcp, czyli osobny kod).

```
python scripts/zbuduj_core.py              # odświeża parametry i wektory
python scripts/sprawdz_zgodnosc_core.py    # Python, TypeScript i wzorzec: różnica poniżej 0,01 zł
```

## Czego tu nie ma

Średnie wynagrodzenie z IV kwartału 2026 (składka zdrowotna na ryczałcie) to szacunek. GUS poda wartość w styczniu 2027. Oferta obligacji jest z grudnia 2026.
Przy wykupie obligacji w trakcie okresu odsetki liczymy z pełnych miesięcy, a listy emisyjne z dni. Różnica to najwyżej kilka groszy na obligacji.
Zwroty S&P 500 z dywidendami w `krach_w_zlotych`: Aswath Damodaran (NYU Stern), [Historical Returns on Stocks, Bonds and Bills](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html). Kursy: NBP. Inflacja: GUS.
Licencja MIT dotyczy kodu, nie danych źródeł.
To obliczenia edukacyjne, nie porada inwestycyjna ani podatkowa. Licencja MIT.

## English

Shared formulas for Polish personal finance in 2027: the same math in Python and TypeScript, zero dependencies, pure functions `fn(input, params) -> result`.
Covered: OKI wealth tax, IKE and IKZE retirement accounts, treasury bonds, PPK, employment, contract of mandate and sole trader taxes, relief for people moving back to Poland,
PIT-38 capital gains (FIFO), foreign dividends, XIRR, mortgage overpayment, US stocks in PLN, Coast FIRE, pay after inflation, debt avalanche and snowball, sole trader vs limited company, waiting for a crash vs monthly buying, and a block bootstrap of a PLN portfolio (US stocks, inflation-linked bonds, gold, cash; monthly data since 1995).

Amounts are in PLN and rates are fractions (`0.05` means 5%). Results are not rounded, except fields ending in `_zl`, which are full zlotys as on a tax return.
Field names are Polish and identical in both languages, because both read the same `golden_vectors_v2027.json`. Run `python scripts/sprawdz_zgodnosc_core.py` (Node 22.18+)
to check that both packages match the expected values within PLN 0.01. To use another tax year or bond offer, pass your own `params` with the shape of `PARAMS`.

The packages are not on PyPI or npm. Python: `pip install ./packages/polski-finanse-core-py`. TypeScript: copy `polski-finanse-core-ts` into your project; the source is `.ts`,
so use a bundler such as Vite, or Node 22.18+ outside `node_modules`. S&P 500 returns: Aswath Damodaran, NYU Stern ([source](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html)). Educational calculations, not investment or tax advice. MIT license.
