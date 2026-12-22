# GitHub Launch Kit: finanse-pl-mcp v2.0.0

Gotowe teksty do premiery. Nic z tego nie jest jeszcze wysłane: każdy krok robisz sam, po przejściu checklisty
z sekcji 4. Stan: 21.12.2026 (v2.0.0, 19 narzędzi).

---

## 1. Wpis do `awesome-mcp-servers` (Pull Request)

Repozytorium: `punkpeye/awesome-mcp-servers`, sekcja **Finance & Fintech**, kolejność alfabetyczna. Format
i legendę ikon (🐍 Python, 🏠 lokalnie, 🍎 🪟 🐧 systemy) sprawdź w aktualnym README przed wysłaniem: lista
często zmienia zasady. Nie sprawdzałem ich w tym zleceniu.

**Linijka do listy:**

```markdown
- [gorgol1/polski-finanse-mcp](https://github.com/gorgol1/polski-finanse-mcp) 🐍 🏠 🍎 🪟 🐧 - Deterministic Polish personal-finance math for 2027, 19 tools: OKI investment account tax (statute articles cited), IKE/IKZE, 8 treasury bonds, PPK, mortgage refinancing, PIT-38 FIFO and foreign dividends, 800+ savings, safe withdrawal rate, fund fees. Zero dependencies, 361 tests incl. 10k fuzz cases.
```

**Tytuł PR:** `Add polski-finanse-mcp (Polish personal finance 2027)`

**Opis PR (3 linijki):**

```text
Adds polski-finanse-mcp to Finance & Fintech: a zero-dependency Python stdio server with 19 tools for Polish personal finance (OKI 2027, IKE/IKZE, treasury bonds, PPK, mortgage refinancing, PIT-38 FIFO, foreign dividend tax, retirement SWR, fund costs).
Every answer cites the statute article and data date; 130 golden tests are computed by hand from the law and the Ministry of Finance tables, plus 10,000 seeded fuzz cases.
MIT licensed, runs locally, no network calls and no API keys.
```

---

## 2. Opis na mcp.so i Smithery

**Nazwa:** finanse-pl-mcp
**Kategoria:** Finance
**Krótki opis (do 160 znaków):**

> Polish personal finance 2027 for AI: OKI tax, IKE/IKZE, treasury bonds, PPK, retirement. Deterministic, statute-cited, zero dependencies.

**Długi opis:**

> finanse-pl-mcp gives your AI exact Polish personal-finance math instead of guesses. 19 tools compute the new OKI
> investment account tax (Journal of Laws 2026 item 1098, art. 23, 25, 26, 43), the IKZE → IKE → OKI account order,
> 8 retail treasury bonds from the current Ministry of Finance offer and whether to break an old series, mortgage
> overpayment vs ETF and refinancing break-even, no-sell rebalancing, fund costs from a KID document and 2% fee vs ETF,
> retirement capital with 30-year safe withdrawal rates, PPK, PIT-38 capital gains by FIFO with NBP rates, foreign
> dividend withholding tax, 800+ child savings, cost of waiting, new vs used car and a 4-day work week. Every answer cites its source, data date and an educational disclaimer, and links to
> the matching free browser calculator. Python 3.10+, standard library only, local stdio, no API keys. MIT.
> Educational tool, not investment advice.

**Instalacja (pole „Config”):**

```json
{ "mcpServers": { "finanse-pl": { "command": "uvx", "args": ["--from", "git+https://github.com/gorgol1/polski-finanse-mcp", "finanse-pl-mcp"] } } }
```

Smithery: serwer jest lokalny (stdio). Aktualnych wymagań Smithery dla serwerów stdio w Pythonie (plik
konfiguracyjny, build) nie sprawdzałem; sprawdź je w ich dokumentacji przed zgłoszeniem.

---

## 3. `PROFILE_README_GITHUB.md` (profil gorgol1)

Na GitHubie profil pokazuje README z repozytorium o tej samej nazwie co login: utwórz publiczne repo
`gorgol1/gorgol1` i wklej poniższy tekst jako `README.md`.

```markdown
# Michał Gorgolewski

Inżynier, który buduje otwarte narzędzia do polskich finansów osobistych. Liczę z ustawy, nie z intuicji:
każda liczba ma artykuł, datę i test.

- **[polski-finanse-mcp](https://github.com/gorgol1/polski-finanse-mcp)**: serwer MCP dla Claude'a, Cursora
  i innych klientów AI. OKI 2027, IKE/IKZE, obligacje skarbowe, PPK, emerytura. Python, zero zależności.
- **[Kalkulatory w przeglądarce](https://kalkulatory.pages.dev)**: te same wzory bez instalacji. OKI 2027,
  backtester portfela w PLN, porównywarka ETF, obligacje, nadpłata kredytu.
- **Finanse po inżyniersku** na Instagramie: [@michal_gorgolewski](https://www.instagram.com/michal_gorgolewski/)

Materiały edukacyjne, nie porada inwestycyjna.
```

---

## 4. Checklista: 5 kroków `git push` na publiczne repo

Repozytorium nie jest jeszcze repozytorium git (stan 19.12.2026). Kroki w PowerShellu w
`Desktop\polski-finanse-mcp`.

**Krok 1. Skan sekretów i prywatnych danych (musi dać pusto).**

```powershell
git init -b main
git add -A
git status --short            # lista plików, które pójdą do repo
git grep -n -I -i -E "C:\\\\Users\\\\Micha|Michał\\\\Desktop|api[_-]?key|secret|token|password|hasło|sk-[A-Za-z0-9]{20}|ghp_[A-Za-z0-9]{20}|BEGIN (RSA|OPENSSH|EC) PRIVATE KEY"
```

ZERO trafień poza tą checklistą i opisem `SECURITY.md`. Nie może być: kluczy, tokenów, plików `.env`,
lokalnych ścieżek `C:\Users\Michał`, adresów e-mail.

**Krok 2. Zero prywatnych kwot.** Przykłady w README i `examples/` to kwoty wymyślone do pokazu (20/75/200 tys. zł,
pensja 7 575 zł). Przejrzyj wynik `git status --short` i upewnij się, że nie ma tam Twoich eksportów, wyciągów,
CSV z rachunków ani notatek z prawdziwymi saldami. Pliki robocze (`RAPORT_KONCOWY.md`, `BUILD_IN_PUBLIC.md`,
`LAUNCH_POSTY_GITHUB.md`, `RESEARCH_AI_SKILLS_MCP_FINANSE.md`) przeczytaj raz w całości albo przenieś poza repo,
zanim zrobisz commit.

**Krok 3. Testy lokalnie na czystym środowisku.**

```powershell
python -m venv .venv; .venv\Scripts\activate
python -m pip install -e ".[dev,sdk-test]"
python -m pytest -q          # oczekiwane: 361 passed (w tym 10 000 przypadków fuzz)
```

**Krok 4. Commit i utworzenie publicznego repo.**

```powershell
git commit -m "finanse-pl-mcp v2.0.0"
git tag v2.0.0
# na github.com: New repository → gorgol1/polski-finanse-mcp → Public, BEZ README/licencji (są w repo)
git remote add origin https://github.com/gorgol1/polski-finanse-mcp.git
git push -u origin main --tags
```

**Krok 5. Po pushu.**

- Actions: CI zielone na 3.10, 3.11, 3.12 (odznaka w README zacznie działać).
- Settings → Code security: włącz **Private vulnerability reporting** (z niego korzysta `SECURITY.md`).
- Releases → Draft a new release → tag `v2.0.0`, opis z `CHANGELOG.md`, załącz `dist/finanse-pl-2027.zip`.
- About: opis z sekcji 2 i tematy `mcp`, `model-context-protocol`, `claude`, `finanse`, `polska`, `oki`.
- Dopiero potem PR do `awesome-mcp-servers` (sekcja 1) i zgłoszenia na mcp.so / Smithery (sekcja 2).
