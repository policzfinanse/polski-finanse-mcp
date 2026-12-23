# Bezpieczeństwo

## Model zagrożeń w skrócie

- Serwer działa **lokalnie po stdio**. Nie otwiera portów, nie wysyła niczego do sieci, nie potrzebuje klucza API
  i nie zapisuje plików. Logi idą tylko na stderr.
- Jedyny dostęp do dysku to **odczyt** lokalnego PDF-a KID, gdy sam podasz `sciezka_pdf` w `wyciagnij_koszty_z_kid`
  (wymaga opcjonalnego `pypdf`). Serwer otwiera wtedy plik z uprawnieniami Twojego klienta MCP: podawaj tylko
  ścieżki do własnych dokumentów.
- Zero zależności w czasie działania (biblioteka standardowa Pythona). `pypdf` i `mcp` są opcjonalne.
- Wyniki to matematyka na założeniach z wejścia. Nie są poradą inwestycyjną ani podatkową.

## Wspierane wersje

| wersja | poprawki bezpieczeństwa |
|---|---|
| 6.0.x | tak |
| < 6.0 | nie, zaktualizuj |

## Zgłoszenie podatności

Nie zakładaj publicznego zgłoszenia. Użyj **GitHub → Security → Report a vulnerability** (prywatne zgłoszenie
w tym repozytorium). Opisz wersję, wejście JSON, które wywołuje problem, i skutek. Staram się odpowiedzieć w ciągu 7 dni.

Błędna liczba albo artykuł ustawy to nie podatność: zgłoś je szablonem „Błąd w wyliczeniu”.
