# Przykładowa rozmowa

> Odpowiedzi serwera są prawdziwe: ten plik buduje `python scripts/zbuduj_rozmowe.py`, a test pilnuje, że jest aktualny.
> Słowa asystenta napisaliśmy sami, żeby pokazać, jak ma używać wyniku. To nie jest zapis rozmowy z konkretnym modelem.

## 1. Podatek na OKI

**Ty:** Mam na OKI średnio 150 tys. zł w polskich akcjach. Ile zapłacę podatku za 2027 rok?

**Asystent wywołuje narzędzie** `policz_oki_2027`

```json
{"srednia_oki100": 150000}
```

**Serwer odpowiada** (fragment)

```json
{
  "wynik": {
    "zwolnione": {
      "razem": 100000.0
    },
    "podstawa_zl": 50000,
    "podatek_2027": {
      "stawka": 0.0085,
      "do_zaplaty_zl": 425,
      "artykul": "art. 43 (0,85% w 2027), art. 26 (zwolnienia), art. 23 (średnia)"
    }
  },
  "stan_danych": "18.12.2026",
  "_meta": {
    "zrodla_dz_u": [
      {
        "akt": "Dz.U. 2026 poz. 1098",
        "url": "https://api.sejm.gov.pl/eli/acts/DU/2026/1098"
      }
    ]
  }
}
```

**Asystent:** Za 2027 rok zapłacisz **425 zł**. Pierwsze 100 000 zł jest zwolnione, a od pozostałych 50 000 zł podatek wynosi 0,85%.
Podstawa: ustawa o osobistych kontach inwestycyjnych, Dz.U. 2026 poz. 1098, art. 43 (0,85% w 2027), art. 26 (zwolnienia), art. 23 (średnia). Stan danych: 18.12.2026. To obliczenie edukacyjne, a nie porada.

**Co się tu stało:** asystent nie mnożył sam. Przepisał kwotę, artykuł i datę z odpowiedzi serwera.

## 2. Wspólne rozliczenie

**Ty:** Zarabiam 20 tys. zł brutto, żona 6 tys. zł. Opłaca nam się wspólny PIT?

**Asystent wywołuje narzędzie** `para_wspolny_pit_i_limity_2027`

```json
{"a_kwota_mies": 20000, "b_kwota_mies": 6000}
```

**Serwer odpowiada** (fragment)

```json
{
  "wynik": {
    "pit_osobno": 41206,
    "pit_razem": 29032,
    "zyskujecie": 12174
  },
  "stan_danych": "24.12.2026",
  "_meta": {
    "zrodla_dz_u": [
      {
        "akt": "Dz.U. 2026 poz. 592",
        "url": "https://api.sejm.gov.pl/eli/acts/DU/2026/592"
      },
      {
        "akt": "M.P. 2026 poz. 1062",
        "url": "https://api.sejm.gov.pl/eli/acts/MP/2026/1062"
      }
    ],
    "zalozenia": [
      "Wspólne rozliczenie jest tylko dla małżeństw ze wspólnością majątkową. Podatek spada, gdy jedna osoba wchodzi w 32% albo prawie nie ma dochodu."
    ]
  }
}
```

**Asystent:** Tak, zostanie Wam **12 174 zł** w roku. Osobno zapłacicie 41 206 zł podatku, razem 29 032 zł.
Warunek: małżeństwo ze wspólnością majątkową. Podstawa: ustawa o PIT, Dz.U. 2026 poz. 592, art. 6 ust. 2. Stan danych: 24.12.2026. To obliczenie edukacyjne, a nie porada.

## 3. Gdy brakuje danych

**Ty:** Dorabiam bez firmy. Przekroczę limit?

**Asystent wywołuje narzędzie** `dzialalnosc_nierejestrowana_limit_2027`

```json
{}
```

**Serwer odpowiada** (fragment)

```json
{
  "isError": true,
  "tekst": "Błąd wejścia: `przychody_miesieczne`: lista od 1 do 12 kwot, od stycznia"
}
```

**Asystent:** Nie policzę tego bez Twoich przychodów. Podaj, ile wpłynęło w każdym miesiącu od stycznia.

**Co się tu stało:** serwer nie wymyśla brakujących kwot. Zwraca błąd z opisem, czego brakuje.
