# Bezpieczeństwo

## Model zagrożeń w skrócie

- Serwer działa **lokalnie po stdio**. Nie otwiera portów (poza `finanse-pl http`, które uruchamiasz sam), nie wysyła niczego do sieci, nie potrzebuje klucza API
  i nie zapisuje plików. Logi idą tylko na stderr.
- **Nazwy z pliku, CSV i pytania to dane, nie polecenia.** Dziwna nazwa wraca jako „pozycja 1”, a tekst z innych pól nie wraca wcale. To zmniejsza ryzyko, ale go nie usuwa: model i tak widzi pytanie, które sam wysłał, i może czytać plik innym narzędziem.
- Opcja `--zeszyt-file <plik>` (domyślnie wyłączona) dokłada cztery narzędzia, które **czytają** plan z Zeszytu. Nic nie zapisują.
  Odpowiedź składa się z liczb i słów z list w kodzie. Imiona, nazwy, numery i notatki z pliku nie wychodzą, więc tekst wpisany
  w pliku nie może udawać polecenia dla modelu. Zwrócone kwoty widzi dostawca Twojego asystenta AI. Tryb HTTP nie ma tych narzędzi.
- Poza tym jedyny dostęp do dysku to **odczyt** lokalnego PDF-a KID, gdy sam podasz `sciezka_pdf` w `wyciagnij_koszty_z_kid`
  (wymaga opcjonalnego `pypdf`). Serwer otwiera wtedy plik z uprawnieniami Twojego klienta MCP: podawaj tylko
  ścieżki do własnych dokumentów.
- `finanse-pl http` słucha tylko na tym komputerze. Gdy wystawisz go tunelem (np. dla ChatGPT), adres działa dla każdego, kto go zna.
  Przez HTTP nie działa odczyt plików z dysku ani plan z Zeszytu, a żądania ze stron www dostają 403.
- Zero zależności w czasie działania (biblioteka standardowa Pythona). `pypdf` i `mcp` są opcjonalne.
- Wyniki to matematyka na założeniach z wejścia. Nie są poradą inwestycyjną ani podatkową.

## Wspierane wersje

| wersja | poprawki bezpieczeństwa |
|---|---|
| 14.1.x | tak |
| < 11.5 | nie, zaktualizuj |

## Zgłoszenie podatności

Nie zakładaj publicznego zgłoszenia. Użyj **GitHub → Security → Report a vulnerability** (prywatne zgłoszenie
w tym repozytorium). Opisz wersję, wejście JSON, które wywołuje problem, i skutek. Staram się odpowiedzieć w ciągu 7 dni.

Błędna liczba albo artykuł ustawy to nie podatność: zgłoś je szablonem „Błąd w wyliczeniu”.
