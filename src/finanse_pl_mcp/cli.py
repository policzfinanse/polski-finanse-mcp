"""CLI `finanse-pl`: te same 128 narzędzi co serwer MCP, wywoływane z terminala.

    finanse-pl lista                       # 128 narzędzi z opisem i aliasem
    finanse-pl oki --srednia-oki100 100000 # alias albo pełna nazwa narzędzia
    finanse-pl obligacje --kwota 10000 --horyzont-lata 4 --json
    finanse-pl pomoc obligacje             # parametry narzędzia ze schematu
    finanse-pl mcp                         # serwer MCP po stdio (to samo co `finanse-pl-mcp`)
    finanse-pl http --port 8765            # serwer HTTP zgodny z OpenAPI 3.1 (schemas/openapi_3_1.yaml)

Parametry powstają ze schematu `inputSchema` narzędzia (jedno źródło prawdy z serwerem MCP), więc CLI
nie rozjedzie się z narzędziami. Tablice i obiekty podajesz jako JSON, np. `--lata "[10, 20]"`.
"""
from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .dane_nie_polecenia import bezpiecznie
from .narzedzia import FUNKCJE, NARZEDZIA

ALIASY = {
    "oki": "policz_oki_2027",
    "aktywo": "sprawdz_aktywo_w_oki",
    "kolejnosc": "kolejnosc_kont_2027",
    "obligacje": "porownaj_obligacje_skarbowe",
    "nadplata": "nadplata_kredytu_vs_etf",
    "rebalancing": "policz_rebalancing_bez_belki",
    "kid": "wyciagnij_koszty_z_kid",
    "zamiana": "policz_zamiane_obligacji",
    "emerytura": "policz_emeryture_swr_pln",
    "ppk": "policz_ppk_zostac_czy_wypisac",
    "refinansowanie": "refinansowanie_kredytu_pl",
    "ppk-zwrot": "ppk_zostac_czy_zwrot_pl",
    "800plus": "osiemset_plus_18_lat_pl",
    "czekanie": "koszt_czekania_start_pl",
    "auto": "auto_nowe_vs_uzywane_pl",
    "pit38": "pit38_fifo_pl",
    "wht": "dywidenda_zagraniczna_wht_pl",
    "etat": "cztery_piate_etatu_pl",
    "ter": "oplata_tfi_vs_etf_i_acc_dist_pl",
    "uop": "kalkulator_uop_vs_jdg_2027",
    "luka": "luka_emerytalna_zus",
    "etf": "porownaj_etf_pl",
    "plan": "optymalizuj_kolejnosc_kont",
    "zerwij": "zerwij_czy_trzymaj_obligacje",
    "najem": "wynajem_vs_etf",
    "tfi": "sprawdz_fundusz_tfi",
    "mieszkania": "ceny_mieszkan_miasto",
    "dywidendy": "policz_dywidendy_vs_etf",
    "rsu": "policz_rsu_espp",
    "leasing": "policz_leasing_co2_2027",
    "rocznik": "policz_luke_zus",
    "tco": "policz_koszt_auta_tco",
    "broker": "koszt_brokera_ike_ikze_oki",
    "powrot": "ulga_na_powrot",
    "pensja": "podatki_pensja_2027",
    "krach": "krach_historyczny_pln",
    "sekwencja": "kolejnosc_zwrotow_emerytura",
    "coast": "coast_fire_pl",
    "drabina": "obligacje_drabina",
    "wyplaty": "kolejnosc_wyplat_emerytura_60_90",
    "prog": "prog_odwrocenia_porownania",
    "majatek": "majatek_netto_percentyl_nbp",
    "ue": "polska_vs_ue_eurostat",
    "zarobki": "percentyl_zarobkow_gus",
    "powiat": "powiat_finanse_gus",
    "banki": "marza_bankow_nbp",
    "podwyzka": "czy_dostales_podwyzke_gus",
    "godzina": "koszt_godziny_zycia",
    "dlugi": "kula_sniezna_vs_lawina",
    "koszty-tfi": "koszty_tfi_oficjalne_kid",
    "spolka": "jdg_vs_spolka_2027",
    "timing": "timing_vs_dca_pln",
    "klin": "anatomia_pensji_klin_pl",
    "limit30": "limit_30_krotnosci_miesiace",
    "klif": "ryczalt_zdrowotna_klif_2027",
    "nierejestrowana": "dzialalnosc_nierejestrowana_limit_2027",
    "darowizna": "darowizna_spadek_sdz2",
    "ulga-mieszkaniowa": "ulga_mieszkaniowa_5_lat",
    "seria": "obligacje_zamiana_starej_serii",
    "dwa-powiaty": "powiat_porownaj_380",
    "dziecko": "koszt_dziecka_0_18_pl",
    "rada": "sprawdz_rade_empirycznie",
    "para": "para_wspolny_pit_i_limity_2027",
    "straty": "cfo_tlh_multi_broker_fifo",
    "najem-xirr": "cfo_nieruchomosc_wynajem_vs_etf",
    "kalendarz": "cfo_kalendarz_plynnosci_12m",
    "odpornosc": "cfo_stress_test_rodziny",
    "wyplaty-zus": "cfo_kolejnosc_wyplat_emerytura",
    "czy-stac": "cfo_czy_stac_mnie",
    "3-ruchy": "cfo_optymalizuj_3_ruchy",
    "regula": "policz_regule_pl",
    "monte-carlo": "symulacja_monte_carlo_portfela_pl",
    "backtest": "backtest_portfela_pln_1995_2026",
    "wrazliwosc": "wrazliwosc_tornado_pl",
    "4-krachy": "cztery_czarne_labedzie_pl",
    "pit38-rok": "pit38_pelny_nbp_d1_pl",
    "kurs-nbp": "kurs_nbp_d1_pl",
    "strata-5-lat": "strata_gieldowa_5_lat_pl",
    "darowizny": "plan_darowizn_grupa_zero",
    "renta-wdowia": "renta_wdowia_2027",
    "konto-na-podatki": "subkonto_jdg_2027",
    "formy-firmy": "jdg_formy_opodatkowania_2027",
    "zus-firmy": "zus_jdg_etapy_2027",
    "oki-limity": "straznik_oki_25k_100k",
    "oki-prog": "oki_czy_belka_prog",
    "obligacje-prog": "rolowanie_obligacji_mf_prog",
    "ror-dor": "stopa_ror_dor_dzien_nbp",
    "projekt-ustawy": "symulator_ustawy_pl",
    "przepisy-2020-2027": "podatki_2020_2027_pl",
    "stala": "stala_prawna_pl",
    "kredyt": "harmonogram_kredytu_pl",
    "oplata-za-nadplate": "wczesniejsza_splata_rekompensata_pl",
    "rrso": "rrso_raty_pl",
    "cel": "cel_oszczedzania_pl",
    "wyplata-przed-czasem": "wyplata_przed_czasem_ike_ikze_ppk",
    "ulga-ikze": "ulga_ikze_zwrot_pl",
    "badania": "wyniki_badan_polska",
    "gmina": "sprawdz_gmine_pl",
    "pensja-miasto": "rownowaznik_pensji_18_miast",
    "na-co-podatki": "na_co_ida_moje_podatki_2027",
    "kroki": "kolejnosc_krokow_2027",
    "koniec-pracy": "wczesniejsza_emerytura_45_95_pl",
    "przerwa": "przerwa_w_pracy_pl",
    "macierzynski": "zasilek_macierzynski_2027_pl",
    "plan-emerytura": "plan_wplat_na_emeryture_pl",
    "stala-zmienna": "stala_czy_zmienna_stopa_pl",
    "cenniki-etf": "cenniki_etf_prowizja_pl",
    "horyzont": "gdzie_trzymac_pieniadze_horyzont_pl",
    "plan-mieszkanie": "sciezka_pierwsze_mieszkanie_pl",
    "plan-b2b": "sciezka_etat_na_b2b_pl",
    "plan-gotowka": "sciezka_wolna_gotowka_30_dni_pl",
    "plan-start": "sciezka_pierwsze_inwestowanie_pl",
    "plan-dziecko": "sciezka_rodzina_i_dziecko_pl",
    "plan-po-45": "sciezka_emerytura_po_45_pl",
    "od-celu": "oblicz_od_celu",
    "badanie": "pobierz_badanie",
    "stawka-2027": "zweryfikuj_stawke_2027",
    "pit-ulgi": "pit_z_ulgami_2027",
    "podatek-najem": "podatek_od_najmu_2027",
    "pit38-sumy": "pit38_z_podsumowania_2027",
    "archiwum": "archiwum_stop_kursow_zlota_pl",
    "waloryzacja-zus": "waloryzacja_konta_zus_pl",
    "krypto": "kryptowaluty_pit38_lata_pl",
    "zloto": "sprzedaz_zlota_i_rzeczy_pl",
    "zdrowotna-rok": "roczna_skladka_zdrowotna_2027",
    "zachowek": "spadek_bez_testamentu_i_zachowek_pl",
    "odsetki": "odsetki_za_zwloke_pl",
    "terminy": "terminy_finansowe_2027_pl",
}
_PO_NAZWIE = {n["name"]: n for n in NARZEDZIA}
_ALIAS_NARZEDZIA = {v: k for k, v in ALIASY.items()}


def _nazwa(polecenie: str) -> str | None:
    return ALIASY.get(polecenie) or (polecenie if polecenie in _PO_NAZWIE else None)


def _typ(schemat: dict):
    typ = schemat.get("type")
    if typ == "number":
        return float
    if typ == "integer":
        return int
    if typ == "boolean":
        return lambda s: {"tak": True, "true": True, "1": True, "nie": False, "false": False, "0": False}[s.lower()]
    if typ in ("array", "object"):
        return json.loads
    return str


def _parser_narzedzia(nazwa: str) -> argparse.ArgumentParser:
    n = _PO_NAZWIE[nazwa]
    p = argparse.ArgumentParser(prog=f"finanse-pl {_ALIAS_NARZEDZIA.get(nazwa, nazwa)}",
                                description=f"{n.get('title', nazwa)}: {n['description']}".replace("%", "%%"))
    schemat = n.get("inputSchema", {})
    wymagane = set(schemat.get("required", []))
    for klucz, s in schemat.get("properties", {}).items():
        opis = s.get("description", "")
        if "enum" in s:
            opis += f" [{' | '.join(map(str, s['enum']))}]"
        if "default" in s:
            opis += f" (domyślnie {s['default']})"
        if s.get("type") in ("array", "object"):
            opis += " (JSON)"
        p.add_argument("--" + klucz.replace("_", "-"), dest=klucz, type=_typ(s), required=klucz in wymagane,
                       help=opis.strip().replace("%", "%%") or None)
    p.add_argument("--json", action="store_true", help="cała odpowiedź jako JSON (wynik, źródła, klauzula)")
    return p


def _drukuj(wartosc, wciecie: int = 0) -> None:
    pre = "  " * wciecie
    if isinstance(wartosc, dict):
        for k, v in wartosc.items():
            if isinstance(v, (dict, list)) and v:
                print(f"{pre}{k}:")
                _drukuj(v, wciecie + 1)
            else:
                print(f"{pre}{k}: {v}")
    elif isinstance(wartosc, list):
        for el in wartosc:
            if isinstance(el, (dict, list)):
                print(f"{pre}-")
                _drukuj(el, wciecie + 1)
            else:
                print(f"{pre}- {el}")
    else:
        print(f"{pre}{wartosc}")


def lista() -> int:
    for n in NARZEDZIA:
        alias = _ALIAS_NARZEDZIA.get(n["name"], "")
        print(f"{alias:<15} {n['name']:<34} {n.get('title', '')}")
    print(f"\n{len(NARZEDZIA)} narzędzi. Parametry: finanse-pl pomoc <alias>. Serwer MCP: finanse-pl mcp")
    return 0


def uruchom(nazwa: str, argv: list[str]) -> int:
    ns = vars(_parser_narzedzia(nazwa).parse_args(argv))
    jako_json = ns.pop("json")
    args = {k: v for k, v in ns.items() if v is not None}
    try:
        odp, _ = bezpiecznie(FUNKCJE[nazwa], args)
    except (ValueError, TypeError, KeyError) as e:
        print(f"Błąd danych wejściowych: {e}", file=sys.stderr)
        return 2
    if jako_json:
        print(json.dumps(odp, ensure_ascii=False, indent=2))
        return 0
    _drukuj(odp.get("wynik", odp))
    for pole in ("zalozenia_i_uwagi", "zrodla"):
        if odp.get(pole):
            print(f"\n{pole}:")
            _drukuj(odp[pole], 1)
    for pole in ("stan_danych", "klauzula"):
        if odp.get(pole):
            print(f"\n{pole}: {odp[pole]}")
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # Windows: polskie znaki w konsoli
    except (AttributeError, ValueError):
        pass
    if not argv or argv[0] in ("-h", "--help", "pomoc") and len(argv) == 1:
        print(__doc__.strip())
        return 0
    if argv[0] in ("-V", "--version", "wersja"):
        print(f"finanse-pl {__version__}")
        return 0
    polecenie, reszta = argv[0], argv[1:]
    if polecenie == "lista":
        return lista()
    if polecenie == "mcp":
        from .server import main as serwer
        return serwer(reszta)
    if polecenie == "http":
        p = argparse.ArgumentParser(prog="finanse-pl http", description="Serwer HTTP zgodny z OpenAPI 3.1")
        p.add_argument("--host", default="127.0.0.1")
        p.add_argument("--port", type=int, default=8765)
        a = p.parse_args(reszta)
        from .http_serwer import uruchom as http
        return http(a.host, a.port)
    if polecenie == "pomoc":
        nazwa = _nazwa(reszta[0]) if reszta else None
        if not nazwa:
            print(f"Nieznane narzędzie: {reszta[0] if reszta else ''}. Lista: finanse-pl lista", file=sys.stderr)
            return 2
        _parser_narzedzia(nazwa).print_help()
        return 0
    nazwa = _nazwa(polecenie)
    if not nazwa:
        print(f"Nieznane polecenie: {polecenie}. Lista narzędzi: finanse-pl lista", file=sys.stderr)
        return 2
    return uruchom(nazwa, reszta)


if __name__ == "__main__":
    raise SystemExit(main())
