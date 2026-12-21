---
name: Błąd w wyliczeniu albo w serwerze
about: Narzędzie zwróciło złą liczbę, zły artykuł, błąd protokołu albo nie startuje
title: "[błąd] "
labels: bug
---

**Narzędzie:** (np. `policz_oki_2027`)

**Wejście (JSON `arguments`):**

```json
{}
```

**Co zwróciło (fragment `wynik`):**

```json
{}
```

**Czego się spodziewasz i skąd to wiesz:** podaj źródło: artykuł ustawy, stronę MF / KNF, list emisyjny, kalkulator
z rachunkiem. Bez źródła nie zmienimy liczby, bo całe repo stoi na tym, że każda liczba ma źródło.

**Środowisko:** wersja `finanse-pl-mcp` (pole `serwer` w odpowiedzi), Python, klient MCP (Claude Desktop, Claude Code,
Cursor…), system.

**Log ze stderr (jeśli serwer nie startuje):**

```
```
