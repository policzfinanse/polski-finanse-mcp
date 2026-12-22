# Jak pomóc

Dzięki, że chcesz poprawić polską matematykę finansów w AI. Zasada repozytorium jest jedna: **każda liczba ma źródło,
datę i test.** Model językowy może zgadywać; ten serwer nie może.

## Zgłoszenia

- **Zła liczba albo artykuł:** szablon „Błąd w wyliczeniu”. Podaj wejście JSON, wynik i źródło, z którego wiesz, że
  powinno być inaczej.
- **Zmiana przepisu, limitu albo oferty obligacji:** szablon „Nowy przepis”. Potrzebny tekst aktu (Dziennik Ustaw,
  Monitor Polski przez ELI) albo oficjalna strona (obligacjeskarbowe.pl, NBP, GUS, KNF), nie artykuł z portalu.

## Zmiana w kodzie

```bash
git clone https://github.com/policzfinanse/polski-finanse-mcp.git
cd polski-finanse-mcp
python -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev,sdk-test]"
python -m pytest
```

1. **Najpierw test, potem kod.** Nowa reguła = test z liczbą policzoną ręcznie albo z niezależnego wzorca
   (`tests/wzorce/`). W komentarzu testu: skąd ta liczba (akt i artykuł, strona, data odczytu). Przepis albo
   tabela MF: złoty test w `tests/test_zlote_ustawa_mf.py`, z numerem artykułu w nazwie i rachunkiem krok po kroku.
2. **Stałe prawne tylko w `src/finanse_pl_mcp/oki.py`** (sekcja „STAŁE PRAWNE”). Inne moduły je importują;
   test odrzuca liczbę prawną wpisaną gdzie indziej.
3. **Zero zależności w serwerze.** Tylko biblioteka standardowa Pythona 3.10+. `pypdf` i `mcp` są opcjonalne
   (PDF z KID, testy klientem SDK).
4. **Deterministycznie.** Bez losowania, sieci, dat systemowych i zewnętrznego AI w wyliczeniach. Ten sam wsad daje
   zawsze ten sam wynik.
5. **Każda odpowiedź narzędzia** idzie przez `_odp()`: `wynik`, `zrodla`, `stan_danych`, `klauzula`, a założenia
   modelu w `zalozenia_i_uwagi`; dekorator `@_z_portalem` dokleja link do kalkulatora (nowe narzędzie =
   wpis w `SCIEZKI_PORTALU`). Stopy w wejściu w procentach (8 = 8%), w wyniku ułamki.
6. **Dane** (oferty, serie historyczne) w `src/finanse_pl_mcp/dane/*.json`, z polem źródła i datą odczytu. Nowa
   oferta obligacji = nowy plik JSON i zaktualizowane wzorce testów.
7. **Skill:** gdy zmieniasz narzędzie, popraw `skill/finanse-pl-2027/SKILL.md` i przebuduj ZIP:
   `python scripts/zbuduj_skill_zip.py`. Test i CI sprawdzają, czy `dist/` jest aktualny.
8. **Bez doradztwa.** Kod i opisy liczą mechanizm dla założeń użytkownika. Nie rekomendują instrumentów i nie
   obiecują zysków (KNF/ESMA).

## Pull request

- Jeden temat na PR, zielone CI (Python 3.10–3.12), wpis w `CHANGELOG.md` w sekcji „Nieopublikowane”.
- W opisie: co się zmienia, źródło przepisu albo danych z datą odczytu, przykład wejścia i wyniku przed i po.

Licencja wkładu: MIT, jak całe repozytorium.
