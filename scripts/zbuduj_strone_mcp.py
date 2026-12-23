"""Treść strony https://policzfinanse.pl/mcp w jednym pliku: docs/strona_mcp.json (teksty, konfiguracje do skopiowania, lista narzędzi).

    python scripts/zbuduj_strone_mcp.py

Lista narzędzi i linki do kalkulatorów powstają z kodu serwera, więc strona nie rozjedzie się z tym, co serwer potrafi.
"""
from __future__ import annotations

import base64
import json
import sys
from pathlib import Path
from urllib.parse import quote

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from finanse_pl_mcp import __version__  # noqa: E402
from finanse_pl_mcp.narzedzia import NARZEDZIA, PORTAL, SCIEZKI_PORTALU  # noqa: E402

PLIK = REPO / "docs" / "strona_mcp.json"
GITHUB = "https://github.com/policzfinanse/polski-finanse-mcp"
NAZWA = "finanse-pl"
SERWER = {"command": "uvx", "args": ["--from", f"git+{GITHUB}", "polski-finanse-mcp"]}


# krótkie opisy na stronę, pogrupowane; test pilnuje, że każde narzędzie jest tu dokładnie raz
GRUPY = {
    "OKI, IKE, IKZE i inwestowanie": {
        "policz_oki_2027": "Podatek na OKI za 2027 rok i kolejne lata.",
        "sprawdz_aktywo_w_oki": "Czy dany ETF, akcja albo obligacja jest na OKI zwolniona z podatku i do jakiego limitu.",
        "kolejnosc_kont_2027": "Czy lepiej wpłacać tylko na OKI, czy najpierw na IKZE i IKE. Wynik po 10 i 20 latach.",
        "optymalizuj_kolejnosc_kont": "Gdzie wpłacać co miesiąc: poduszka, PPK, IKZE, IKE, OKI czy zwykłe konto.",
        "koszt_brokera_ike_ikze_oki": "Ile zapłacisz brokerowi za zakup na IKE, IKZE albo OKI.",
        "porownaj_etf_pl": "50 ETF-ów: opłata z dokumentu KID, dywidendy, podatek i miejsce na OKI.",
        "policz_dywidendy_vs_etf": "Spółki dywidendowe czy ETF, który sam reinwestuje dywidendy.",
        "policz_rebalancing_bez_belki": "Jak podzielić nową wpłatę, żeby wyrównać portfel bez sprzedawania.",
        "policz_emeryture_swr_pln": "Ile trzeba mieć, żeby wypłacać co miesiąc wybraną kwotę.",
        "koszt_czekania_start_pl": "Ile kosztuje każdy rok odkładania startu na później.",
        "krach_historyczny_pln": "Start tuż przed krachem 2000, 2008 albo 2022, policzony w złotych.",
        "kolejnosc_zwrotow_emerytura": "Czy pieniędzy na emeryturze wystarczy, gdy krach przyjdzie na początku.",
        "coast_fire_pl": "Ile mieć dziś, żeby bez nowych wpłat dojść do emerytury z portfela.",
        "kolejnosc_wyplat_emerytura_60_90": "Z którego konta najpierw wypłacać na emeryturze: zwykłe, OKI, IKZE czy IKE.",
        "prog_odwrocenia_porownania": "Przy jakiej liczbie wynik się odwraca, np. ile musi zarobić ETF, żeby wygrał z nadpłatą kredytu.",
        "timing_vs_dca_pln": "Czekać na spadek czy kupować co miesiąc.",
    },
    "Fundusze i opłaty": {
        "wyciagnij_koszty_z_kid": "Czyta KID funduszu i pokazuje, ile zjedzą jego opłaty.",
        "oplata_tfi_vs_etf_i_acc_dist_pl": "Ile kosztuje droższy fundusz w porównaniu z tanim ETF-em.",
        "sprawdz_fundusz_tfi": "Twój fundusz obok prostego indeksu i taniego ETF-u.",
        "koszty_tfi_oficjalne_kid": "Ile zwykle kosztują fundusze akcji, dłużne i mieszane.",
    },
    "Obligacje skarbowe": {
        "porownaj_obligacje_skarbowe": "8 obligacji z oferty Ministerstwa Finansów dla Twojej kwoty i liczby lat.",
        "policz_zamiane_obligacji": "Czy zamienić starą serię na nową i kiedy to się zwróci.",
        "zerwij_czy_trzymaj_obligacje": "Ile dostaniesz dziś za jedną obligację i czy lepiej ją trzymać.",
        "obligacje_drabina": "Jak kupować obligacje, żeby po latach co miesiąc dostawać pieniądze.",
    },
    "Kredyt, długi i mieszkanie": {
        "refinansowanie_kredytu_pl": "Czy opłaca się przenieść kredyt do innego banku. Możesz podać marżę i WIBOR albo POLSTR.",
        "nadplata_kredytu_vs_etf": "Nadpłacać kredyt czy inwestować.",
        "wynajem_vs_etf": "Mieszkanie na wynajem czy te same pieniądze w ETF albo obligacjach.",
        "ceny_mieszkan_miasto": "Ceny mieszkań w miastach z danych NBP i ile to pensji.",
        "kula_sniezna_vs_lawina": "Który z kilku długów spłacać najpierw.",
    },
    "Praca, PPK i emerytura": {
        "policz_ppk_zostac_czy_wypisac": "PPK: zostać czy się wypisać, razem z ponownym zapisem 1 kwietnia 2027.",
        "ppk_zostac_czy_zwrot_pl": "Ile dostaniesz z PPK, gdy wypłacisz pieniądze przed 60. urodzinami.",
        "kalkulator_uop_vs_jdg_2027": "Umowa o pracę czy własna firma: ile zostaje na rękę.",
        "cztery_piate_etatu_pl": "Ile kosztuje czterodniowy tydzień pracy, dziś i na emeryturze.",
        "luka_emerytalna_zus": "Ile zabraknie Ci do emerytury, którą chcesz mieć.",
        "policz_luke_zus": "Prognoza emerytury z ZUS dla roczników 1965–2005.",
        "czy_dostales_podwyzke_gus": "Czy Twoja pensja rośnie szybciej niż ceny.",
        "koszt_godziny_zycia": "Ile godzin pracy kosztuje zakup, razem z dojazdami.",
    },
    "Podatki": {
        "pit38_fifo_pl": "PIT-38 z listy transakcji, także w obcych walutach.",
        "dywidenda_zagraniczna_wht_pl": "Ile dopłacić w Polsce od dywidendy z zagranicy.",
        "policz_rsu_espp": "Podatek od akcji, które dostajesz od pracodawcy.",
        "podatki_pensja_2027": "Gdzie idzie Twoja pensja: składki, PIT i to, co zostaje na rękę.",
        "ulga_na_powrot": "Ile PIT zostaje w kieszeni po powrocie z zagranicy.",
        "policz_leasing_co2_2027": "Auto w firmie: leasing, kredyt czy gotówka przy nowych limitach.",
        "jdg_vs_spolka_2027": "Własna firma czy spółka z o.o., także na estońskim CIT.",
    },
    "Rodzina i auto": {
        "osiemset_plus_18_lat_pl": "Ile uzbiera dziecko do 18. urodzin, jeśli odkładasz 800+.",
        "auto_nowe_vs_uzywane_pl": "Nowe czy używane auto po 10 latach.",
        "policz_koszt_auta_tco": "Ile naprawdę kosztuje auto na miesiąc i na kilometr.",
    },
    "Polska w liczbach": {
        "majatek_netto_percentyl_nbp": "Twój majątek obok polskich domów z badania NBP i GUS z 2016 r.",
        "polska_vs_ue_eurostat": "Oszczędności, ceny i koszt mieszkania w Polsce i w innych krajach Unii.",
        "percentyl_zarobkow_gus": "Jaka część zatrudnionych w Polsce zarabia mniej od Ciebie.",
        "powiat_finanse_gus": "Pensje, bezrobocie i ceny mieszkań w Twoim powiecie.",
        "marza_bankow_nbp": "Ile banki płacą na lokatach, a ile biorą za kredyty.",
    },
}


def odmiana(n: int) -> str:
    """33 narzędzia, 37 narzędzi, 12 narzędzi."""
    return "narzędzia" if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else "narzędzi"


def _ladnie(d: dict) -> str:
    return json.dumps(d, ensure_ascii=False, indent=2).replace('[\n        "--from",\n        ', '["--from", ').replace(
        ',\n        "polski-finanse-mcp"\n      ]', ', "polski-finanse-mcp"]')


def konfiguracje() -> list:
    wspolny = _ladnie({"mcpServers": {NAZWA: SERWER}})
    cursor = base64.b64encode(json.dumps(SERWER, separators=(",", ":")).encode()).decode()
    vscode = quote(json.dumps({"name": NAZWA, **SERWER}, separators=(",", ":")), safe="")
    return [
        {"id": "claude-desktop", "nazwa": "Claude Desktop", "przycisk": "Skopiuj konfigurację dla Claude", "jezyk": "json", "tresc": wspolny,
         "gdzie": "Ustawienia → Developer → Edit Config, plik claude_desktop_config.json. Zapisz i uruchom Claude Desktop od nowa."},
        {"id": "claude-code", "nazwa": "Claude Code", "przycisk": "Skopiuj polecenie dla Claude Code", "jezyk": "bash",
         "tresc": f"claude mcp add --transport stdio {NAZWA} -- {SERWER['command']} {' '.join(SERWER['args'])}",
         "gdzie": "Wklej w terminalu. Sprawdzenie: /mcp w Claude Code."},
        {"id": "cursor", "nazwa": "Cursor", "przycisk": "Skopiuj konfigurację dla Cursor", "jezyk": "json", "tresc": wspolny,
         "gdzie": "Plik ~/.cursor/mcp.json (wszystkie projekty) albo .cursor/mcp.json w projekcie.",
         "link_instalacji": f"cursor://anysphere.cursor-deeplink/mcp/install?name={NAZWA}&config={quote(cursor, safe='')}"},
        {"id": "vscode", "nazwa": "VS Code (Copilot)", "przycisk": "Skopiuj konfigurację dla VS Code", "jezyk": "json",
         "tresc": _ladnie({"servers": {NAZWA: {"type": "stdio", **SERWER}}}), "gdzie": "Plik .vscode/mcp.json w projekcie.",
         "link_instalacji": f"vscode:mcp/install?{vscode}"},
    ]


def strona() -> dict:
    n, tytuly = len(NARZEDZIA), {t["name"]: t["title"] for t in NARZEDZIA}
    return {
        "adres": f"{PORTAL}/mcp", "wersja": __version__, "liczba_narzedzi": n,
        "seo": {"title": "Polskie finanse w Twoim AI: darmowy serwer MCP",
                "description": f"{n} {odmiana(n)} do polskich finansów dla Claude, Cursor i VS Code: OKI, IKE, IKZE, PPK, obligacje, kredyt, "
                               "PIT-38. Otwarty kod MIT, działa na Twoim komputerze."},
        "naglowek": "Policz polskie finanse prosto w swoim AI",
        "wstep": f"To darmowy dodatek do Claude, Cursor i VS Code. Pytasz zwykłym zdaniem, a odpowiedź liczy kod, nie model. Serwer ma {n} {odmiana(n)}, zna "
                 "polskie przepisy na 2027 rok i przy każdym wyniku podaje źródło.",
        "zalety": ["Przy każdym wyniku dostajesz źródło danych i datę, z której pochodzą.",
                   "Serwer liczy na Twoim komputerze i niczego nie wysyła. Samo pytanie widzi jednak Twój asystent AI, tak jak każdą rozmowę.",
                   "Nie potrzebuje konta ani klucza. Kod jest otwarty (licencja MIT)."],
        "wymagania": {"tekst": "Potrzebujesz programu uv. Instaluje się jednym poleceniem i sam pobiera Pythona.",
                      "link": "https://docs.astral.sh/uv/getting-started/installation/"},
        "konfiguracje": konfiguracje(),
        "przykladowe_pytania": [
            "Mam średnio 30 tys. zł na koncie oszczędnościowym OKI i 90 tys. zł w polskich akcjach. Ile podatku zapłacę za 2027 rok?",
            "Zrezygnowałem z PPK, mam 41 lat i zarabiam 8000 zł brutto. Co się stanie 1 kwietnia 2027 i czy warto zostać?",
            "Kredyt 400 tys. zł na 25 lat, marża 2,2% i WIBOR 3M. Nowy bank daje 1,9% i POLSTR. Kiedy zwrócą się koszty?",
            "Kupuję co miesiąc ETF za 500 zł na IKE. Ile zapłacę u różnych brokerów?"],
        "grupy_narzedzi": [{"nazwa": g, "narzedzia": [{"nazwa": n, "tytul": tytuly[n], "opis": o, "kalkulator": f"/{SCIEZKI_PORTALU[n]}"}
                                                      for n, o in x.items()]} for g, x in GRUPY.items()],
        "linki": {"github": GITHUB, "licencja": f"{GITHUB}/blob/main/LICENSE", "zgloszenia": f"{GITHUB}/issues"},
        "zastrzezenie": "Obliczenia edukacyjne, nie porada inwestycyjna ani podatkowa. Wynik zależy od danych, które podasz. "
                        "Przepisy i oferty sprawdź u źródła.",
    }


def tekst() -> str:
    return json.dumps(strona(), ensure_ascii=False, indent=1) + "\n"


if __name__ == "__main__":
    PLIK.write_text(tekst(), encoding="utf-8", newline="\n")
    print(PLIK)
