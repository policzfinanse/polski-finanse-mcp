# 50 podchwytliwych pytań o polskie finanse 2027

| plik | co zawiera |
|---|---|
| `golden_50_polska_2027.json` | pytania, pułapka w każdym z nich, wzorzec, przepis z linkiem i wywołanie narzędzia |
| `wzorce_niezalezne.py` | rachunek wzorców wprost z przepisów, bez kodu serwera |
| `run_benchmark.py` | test serwera i porównanie modeli |

## Serwer MCP na Twoim komputerze

```bash
python evals/run_benchmark.py --offline
python evals/wzorce_niezalezne.py
```

Pierwsze polecenie wywołuje 50 narzędzi przez prawdziwy serwer. Drugie sprawdza, czy wzorce w pliku zgadzają się z rachunkiem z przepisów. Oba działają bez internetu i bez klucza.

## Modele językowe

Model dostaje samo pytanie z założeniami, bez narzędzi. Liczy się ostatnia linia `WYNIK:`. Odpowiedź bez niej, „nie wiem” i odmowa to zero punktów.

```bash
# zebrane ręcznie: wypisz pytania, wklej do czatu, zapisz odpowiedzi jako {"OKI-01": "170", ...}
python evals/run_benchmark.py --pytania
python evals/run_benchmark.py --odpowiedzi odpowiedzi.json --nazwa "Model X" --tabela

# przez API, za własnym kluczem
python evals/run_benchmark.py --claude NAZWA_MODELU --zapisz wynik.json --tabela
python evals/run_benchmark.py --model NAZWA_MODELU --adres https://adres-api/v1 --zapisz wynik.json --tabela
```

`--claude` używa oficjalnego SDK (`pip install anthropic`) i klucza `ANTHROPIC_API_KEY` albo logowania `ant auth login` ([opis](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart)). `--model` pyta API zgodne z `chat/completions` i bierze klucz z `LLM_API_KEY`. Zapytania są płatne według cennika wybranej firmy.

## Tabela porównawcza

Wiersz do tabeli wypisuje `--tabela`. Wpisuj tylko wyniki, które masz w pliku z `--zapisz`, razem z dniem testu. Jeden przebieg to za mało na ranking, bo model przy drugim pytaniu może odpowiedzieć inaczej.

| Model | Dzień testu | OKI | IKE, IKZE i PPK | Kredyt i mieszkanie | Obligacje i lokaty | Praca, firma i giełda | Razem |
|---|---|---|---|---|---|---|---|
| polski-finanse-mcp 14.1.0 | 30.12.2026 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | **50/50** |
| (model bez narzędzi) |  |  |  |  |  |  |  |

## Czego ten test nie mówi

Serwer dostaje gotowe wywołanie, więc 50/50 oznacza dobry rachunek, a nie to, że asystent zawsze wybierze dobre narzędzie. Wybór narzędzia sprawdza osobny test (`tests/eval_tool_routing_200.py`).
