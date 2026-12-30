"""Lejek open source → portal: każde narzędzie kończy odpowiedź linkiem do właściwego kalkulatora."""
import re

import pytest

from finanse_pl_mcp import narzedzia as N
from finanse_pl_mcp.server import wywolaj_narzedzie

from test_v2 import LICZBA_NARZEDZI, PRZYKLADY


def test_portal_to_czysty_adres_dla_podmien_domene():
    # tools/podmien_domene.py podmienia domenę portalu na https://<domena>; dopiski w tej samej
    # linijce psułyby f"{PORTAL}/{ścieżka}", więc stała to sam adres bez ukośnika na końcu.
    assert re.fullmatch(r"https://[a-z0-9.-]+\.[a-z]{2,}", N.PORTAL)


def test_kazde_narzedzie_ma_sciezke():
    assert set(N.SCIEZKI_PORTALU) == set(N.FUNKCJE) and len(N.FUNKCJE) == LICZBA_NARZEDZI
    znane = {"kalkulator-oki-2027", "porownywarka-etf", "rentgen-2027", "obligacje-skarbowe", "nadplata-kredytu",
             "rebalancing", "prowizja-etf", "horyzont-pieniedzy", "stala-czy-zmienna-stopa", "porownywarka-brokerow", "audytor-kid", "emerytura-4-procent", "kolejnosc-pieniedzy", "refinansowanie-kredytu", "kalkulator-ppk",
             "800-plus-do-18-lat", "koszt-czekania", "nowe-czy-uzywane-auto", "cztery-piate-etatu",
             "pit-38-etf-fifo-dywidendy", "oplaty-ter", "kalkulator-uop-vs-jdg-2027", "kalkulator-emerytura-zus-luka",
             "zrywanie-obligacji-edo-tos-kiedy-sie-oplaca",
             "mieszkanie-na-wynajem-vs-edo-i-etf-polska", "audytor-tfi", "ceny-mieszkan-17-miast",
             "dywidendy-czy-etf-akumulujacy", "kalkulator-rsu-espp",
             "backtester-pln", "bezpieczna-stopa-wyplat-polska", "poduszka-gotowkowa-a-emerytura-sekwencja-stop",
             "zarobki-percentyl-gus", "mapa-polski-powiaty", "marza-bankow-nbp", "majatek-netto-polska", "polska-vs-ue-finanse", "czy-dostales-podwyzke", "ile-godzin-pracy", "raporty/koszty-tfi-2027", "badania/czekanie-na-krach-vs-dca",
             "anatomia-pensji", "spadek-i-darowizna", "sprawdzam", "finanse-w-parze", "poduszka-finansowa",
             "koszt-dziecka-polska", "benchmark-ai", "badania/30-lat-inflacji-w-polsce",
             "macierzynski-i-rodzina-2027", "wklad-10-czy-20-procent", "zacznij-tutaj", "ile-dostane-emerytury-z-zus-luka",
             "mapa-gmin-3d", "ile-warta-pensja-w-innym-miescie", "twoj-rachunek-od-panstwa-2027"}  # sprawdzone HTTP 200 23.12.2026; dwie ostatnie wchodzą razem ze stroną (zlecenia 498 i 511), przed wydaniem 7.0. Trzy z ostatniej linii: zlecenia 642-644, też czekają na publikację strony
    assert {s.split("?")[0] for s in N.SCIEZKI_PORTALU.values()} <= znane
    # zakładki kalkulatorów: tylko te, które strona naprawdę ma
    assert {s for s in N.SCIEZKI_PORTALU.values() if "?" in s} == {
        "backtester-pln?tryb=krachy", "bezpieczna-stopa-wyplat-polska?tryb=kolejnosc", "kalkulator-uop-vs-jdg-2027?tryb=mapa", "emerytura-4-procent?tryb=coast"}


@pytest.mark.parametrize("nazwa", list(PRZYKLADY))
def test_odpowiedz_konczy_sie_linkiem(nazwa):
    args, _ = PRZYKLADY[nazwa]
    d = wywolaj_narzedzie(nazwa, args)["structuredContent"]
    link = f"Policz w przeglądarce: {N.PORTAL}/{N.SCIEZKI_PORTALU[nazwa]}"
    assert d["policz_w_przegladarce"] == link
    assert d["zalozenia_i_uwagi"][-1] == link


def test_security_md_podaje_biezaca_wersje():
    from pathlib import Path

    from finanse_pl_mcp import __version__
    seria = ".".join(__version__.split(".")[:2])
    assert f"| {seria}.x | tak |" in (Path(__file__).parents[1] / "SECURITY.md").read_text(encoding="utf-8")
