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
    "Domowy budżet": {
        "cfo_kalendarz_plynnosci_12m": "Stan konta miesiąc po miesiącu i najsłabszy miesiąc.",
        "cfo_stress_test_rodziny": "Cztery kryzysy i wynik od 0 do 100.",
        "cfo_czy_stac_mnie": "Czy zakup nie naruszy poduszki i ile naprawdę kosztują raty.",
        "cfo_optymalizuj_3_ruchy": "Trzy ruchy, które dadzą Ci najwięcej w 12 miesięcy.",
    },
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
        "straznik_oki_25k_100k": "Czy zmieścisz się w tym roku w limitach OKI i ile możesz jeszcze dołożyć.",
        "oki_czy_belka_prog": "Od jakiego zysku OKI wygrywa ze zwykłym kontem.",
        "kolejnosc_krokow_2027": "Co najpierw: dług, poduszka, PPK, kredyt, IKZE, IKE czy OKI, z kwotą na każdy krok.",
        "wczesniejsza_emerytura_45_95_pl": "Od jakiego wieku możesz nie pracować, żeby pieniędzy starczyło do 95 lat.",
        "przerwa_w_pracy_pl": "Ile pieniędzy trzeba mieć na kilka miesięcy bez pracy.",
        "zasilek_macierzynski_2027_pl": "Ile zasiłku dostaną mama i tata za cały urlop na dziecko.",
        "plan_wplat_na_emeryture_pl": "Ile wpłacać na PPK, IKZE, IKE i OKI, żeby pokryć to, czego zabraknie do emerytury.",
        "cenniki_etf_prowizja_pl": "Ile zabiera prowizja przy małych wpłatach i czy kupować co miesiąc, czy co kwartał.",
        "gdzie_trzymac_pieniadze_horyzont_pl": "Co pasuje do pieniędzy na rok, kilka lat i na długo, a czego unikać.",
        "sciezka_pierwsze_mieszkanie_pl": "Pierwsze mieszkanie: pieniądze na start, rata, poduszka i pierwsze 5 lat kredytu.",
        "sciezka_etat_na_b2b_pl": "Z etatu na własną firmę: równa faktura, podatek, etapy ZUS i kwota do odkładania.",
        "sciezka_wolna_gotowka_30_dni_pl": "Wolna kwota albo spadek: podatek, dług, poduszka, terminy i limity kont.",
        "sciezka_pierwsze_inwestowanie_pl": "Pierwsze inwestowanie: czy to już czas, koszt czekania i opłat, spadek i prowizja.",
        "sciezka_rodzina_i_dziecko_pl": "Dziecko w drodze: zasiłek, pierwszy rok, PIT, poduszka i 800+ do 18. urodzin.",
        "sciezka_emerytura_po_45_pl": "Emerytura po 45: ZUS na rękę, ile zabraknie, wpłaty na konta i renta wdowia.",
        "pobierz_badanie": "Jedno z 40 badań po numerze, z listą źródeł.",
        "zweryfikuj_stawke_2027": "Stawka na 2027 rok z cytatem z Dziennika Ustaw.",
        "pit_z_ulgami_2027": "Podatek z etatu, gdy masz kilka ulg naraz: młodzi, dzieci, IKZE, ocieplenie domu.",
        "podatek_od_najmu_2027": "Ryczałt od najmu: dwie stawki, próg dla małżonków i najem własnej spółce.",
        "pit38_z_podsumowania_2027": "PIT-38, gdy znasz już roczny wynik z giełdy i sumy dywidend.",
        "archiwum_stop_kursow_zlota_pl": "Stopa NBP, WIBOR, waluty i złoto w dowolnym miesiącu od 2000 roku.",
        "waloryzacja_konta_zus_pl": "Ile urosła kwota zapisana na koncie albo subkoncie w ZUS.",
        "kryptowaluty_pit38_lata_pl": "Podatek od kryptowalut, także gdy kupiłeś je kilka lat temu.",
        "sprzedaz_zlota_i_rzeczy_pl": "Od kiedy sprzedasz złoto albo auto bez podatku.",
        "roczna_skladka_zdrowotna_2027": "Ile dopłacisz albo odzyskasz ze składki zdrowotnej za rok.",
        "spadek_bez_testamentu_i_zachowek_pl": "Kto ile dziedziczy bez testamentu i ile wynosi zachowek.",
        "odsetki_za_zwloke_pl": "Ile odsetek dopłacisz, gdy spóźnisz się z podatkiem albo ZUS.",
        "terminy_finansowe_2027_pl": "Prawdziwe ostatnie dni na PIT, ZUS, VAT i IKE w 2027 roku.",
        "oblicz_od_celu": "Policz od celu: ile wpłacać na emeryturę, poduszkę, wkład albo szybszą spłatę kredytu.",
        "stala_czy_zmienna_stopa_pl": "O ile muszą się zmienić stopy, żeby stała i zmienna kosztowały tyle samo.",
        "ulga_ikze_zwrot_pl": "Ile podatku odzyskasz za wpłatę na IKZE.",
        "wyplata_przed_czasem_ike_ikze_ppk": "Ile dostaniesz na rękę, gdy wypłacisz pieniądze przed czasem.",
        "cel_oszczedzania_pl": "Ile odkładać co miesiąc, żeby uzbierać na cel.",
        "symulacja_monte_carlo_portfela_pl": "Tysiące możliwych przyszłości portfela w złotych.",
        "backtest_portfela_pln_1995_2026": "Portfel sprawdzony na każdym okresie od 1995 roku.",
        "cztery_czarne_labedzie_pl": "Twój portfel w krachach 2000, 2008, 2020 i 2022.",
        "wrazliwosc_tornado_pl": "Które założenie najmocniej zmienia wynik.",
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
        "obligacje_zamiana_starej_serii": "Wpisujesz kod serii i widzisz, czy lepiej trzymać, czy zamienić.",
        "rolowanie_obligacji_mf_prog": "Przy jakiej marży nowej serii warto zamienić starą.",
        "stopa_ror_dor_dzien_nbp": "Z którego dnia bierze się stopa NBP dla ROR i DOR.",
    },
    "Kredyt, długi i mieszkanie": {
        "refinansowanie_kredytu_pl": "Czy opłaca się przenieść kredyt do innego banku. Możesz podać marżę i WIBOR albo POLSTR.",
        "nadplata_kredytu_vs_etf": "Nadpłacać kredyt czy inwestować.",
        "wynajem_vs_etf": "Mieszkanie na wynajem czy te same pieniądze w ETF albo obligacjach.",
        "ceny_mieszkan_miasto": "Ceny mieszkań w miastach z danych NBP i ile to pensji.",
        "kula_sniezna_vs_lawina": "Który z kilku długów spłacać najpierw.",
        "ulga_mieszkaniowa_5_lat": "Podatek od sprzedaży mieszkania przed 5 latami i ulga.",
        "cfo_nieruchomosc_wynajem_vs_etf": "Roczny zwrot z mieszkania na wynajem obok ETF-u i obligacji.",
        "harmonogram_kredytu_pl": "Raty, odsetki, saldo i nadpłaty.",
        "wczesniejsza_splata_rekompensata_pl": "Ile najwyżej może wziąć bank za nadpłatę w pierwszych 3 latach.",
        "rrso_raty_pl": "Prawdziwy koszt rat w złotych i RRSO.",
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
        "anatomia_pensji_klin_pl": "Ile z pensji idzie na składki i podatki, a ile zostaje na rękę.",
        "limit_30_krotnosci_miesiace": "Od którego miesiąca wyższa pensja przez limit składek.",
        "cfo_kolejnosc_wyplat_emerytura": "Cztery kolejności wypłat i późniejsza emerytura z ZUS.",
    },
    "Podatki": {
        "pit38_fifo_pl": "PIT-38 z listy transakcji, także w obcych walutach.",
        "dywidenda_zagraniczna_wht_pl": "Ile dopłacić w Polsce od dywidendy z zagranicy.",
        "policz_rsu_espp": "Podatek od akcji, które dostajesz od pracodawcy.",
        "podatki_pensja_2027": "Gdzie idzie Twoja pensja: składki, PIT i to, co zostaje na rękę.",
        "ulga_na_powrot": "Ile PIT zostaje w kieszeni po powrocie z zagranicy.",
        "policz_leasing_co2_2027": "Auto w firmie: leasing, kredyt czy gotówka przy nowych limitach.",
        "jdg_vs_spolka_2027": "Własna firma czy spółka z o.o., także na estońskim CIT.",
        "ryczalt_zdrowotna_klif_2027": "Ile kosztuje złotówka ponad próg składki zdrowotnej na ryczałcie.",
        "dzialalnosc_nierejestrowana_limit_2027": "Czy możesz dorabiać bez zakładania firmy.",
        "cfo_tlh_multi_broker_fifo": "Które stratne pozycje sprzedać, żeby zapłacić mniejszy PIT-38.",
        "policz_regule_pl": "Jedna z 42 reguł: podatek, składka, rata albo limit.",
        "pit38_pelny_nbp_d1_pl": "Cały PIT-38: sprzedaż, dywidendy, straty i kursy NBP w środku.",
        "kurs_nbp_d1_pl": "Kurs NBP z właściwego dnia, od 2018 roku.",
        "strata_gieldowa_5_lat_pl": "Jak najlepiej odliczyć stratę z giełdy.",
        "jdg_formy_opodatkowania_2027": "Skala, liniowy i ryczałt obok siebie.",
        "subkonto_jdg_2027": "Ile odkładać z każdej faktury na podatki i ZUS.",
        "zus_jdg_etapy_2027": "Składki nowej firmy od ulgi na start do pełnych.",
        "podatki_2020_2027_pl": "Ta sama umowa według przepisów z każdego roku.",
        "symulator_ustawy_pl": "Co zmieniłby projekt ustawy. To symulacja, a nie obowiązujące prawo.",
        "stala_prawna_pl": "Każda kwota i stawka z artykułem i datą.",
    },
    "Rodzina i auto": {
        "osiemset_plus_18_lat_pl": "Ile uzbiera dziecko do 18. urodzin, jeśli odkładasz 800+.",
        "auto_nowe_vs_uzywane_pl": "Nowe czy używane auto po 10 latach.",
        "policz_koszt_auta_tco": "Ile naprawdę kosztuje auto na miesiąc i na kilometr.",
        "darowizna_spadek_sdz2": "Podatek od darowizny albo spadku, formularz i termin.",
        "koszt_dziecka_0_18_pl": "Ile kosztuje dziecko do 18 lat po odjęciu pomocy państwa.",
        "para_wspolny_pit_i_limity_2027": "Wspólny PIT i podwójne limity kont.",
        "plan_darowizn_grupa_zero": "Kilka darowizn: limity, zgłoszenia i terminy dla każdej osoby.",
        "renta_wdowia_2027": "Ile więcej co miesiąc z rentą wdowią od 2027 roku.",
    },
    "Polska w liczbach": {
        "majatek_netto_percentyl_nbp": "Twój majątek obok polskich domów z badania NBP i GUS z 2016 r.",
        "polska_vs_ue_eurostat": "Oszczędności, ceny i koszt mieszkania w Polsce i w innych krajach Unii.",
        "percentyl_zarobkow_gus": "Jaka część zatrudnionych w Polsce zarabia mniej od Ciebie.",
        "powiat_finanse_gus": "Pensje, bezrobocie i ceny mieszkań w Twoim powiecie.",
        "marza_bankow_nbp": "Ile banki płacą na lokatach, a ile biorą za kredyty.",
        "powiat_porownaj_380": "Dwa powiaty obok siebie: pensje, praca i mieszkania.",
        "sprawdz_rade_empirycznie": "50 popularnych rad sprawdzonych na polskich danych.",
        "wyniki_badan_polska": "Wyniki 20 badań na polskich danych.",
        "sprawdz_gmine_pl": "Podatki, wydatki, dług i liczba mieszkańców Twojej gminy na tle 2479.",
        "rownowaznik_pensji_18_miast": "Ile musisz zarabiać po przeprowadzce, żeby po mieszkaniu i bilecie zostało tyle samo.",
        "na_co_ida_moje_podatki_2027": "Paragon podatnika: ile Twoich podatków idzie na zdrowie, emerytury, wojsko i szkoły.",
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
            "Kredyt 400 tys. zł na 25 lat, marża 2,2% i WIBOR 3M. Nowy bank daje 1,9% i POLSTR 3,6%. Kiedy zwrócą się koszty?",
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
