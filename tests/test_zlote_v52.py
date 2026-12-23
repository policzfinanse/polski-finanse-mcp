"""Złote testy czterech narzędzi z wersji 5.2. Wzorce policzone ręcznie w komentarzu albo sprawdzone podstawieniem progu do samego porównania."""
import pytest

from finanse_pl_mcp.narzedzia import FUNKCJE as F

G = lambda x: pytest.approx(x, abs=0.005)  # noqa: E731


def W(n, **a):
    return F[n](a)["wynik"]


def test_wyplaty_belka_tylko_od_zysku_i_ikze_od_65():
    # 24 000 zł, w tym połowa zysku: z każdego 1 zł zostaje 90,5 gr; 12 000 zł potrzeby to 13 259,67 zł brutto i 1 259,67 zł podatku
    w = W("kolejnosc_wyplat_emerytura_60_90", koszyki={"zwykle": 24_000, "zwykle_wplacone": 12_000}, wyplata_miesieczna=1000, stopa_zwrotu=0, inflacja=0, wiek=65)
    s = w["strategie"]["zwykle_oki_ikze_ike"]
    assert s["przebieg"][0]["podatek_rok"] == G(12_000 / 0.905 - 12_000) and s["podatki_do_90_lat"] == G(2280)
    assert s["brakuje_pieniedzy_od_wieku"] == 66 and s["starcza_na_lat"] == G(1.81)


def test_wyplaty_zwrot_calego_ikze_przed_65():
    # 14 400 + 32% × 80 000 = 40 000 zł podatku; 160 000 zł na rękę starcza na 160 miesięcy po 1000 zł
    z = F["kolejnosc_wyplat_emerytura_60_90"]({"koszyki": {"ikze": 200_000}, "wyplata_miesieczna": 1000, "stopa_zwrotu": 0, "inflacja": 0})
    for s in z["wynik"]["strategie"].values():
        assert s["przebieg"][0]["podatek_rok"] == G(40_000) and s["podatki_do_90_lat"] == G(40_000) and s["starcza_na_lat"] == G(160 / 12)
    assert "zwrot całego IKZE" in " ".join(z["zalozenia_i_uwagi"])
    # od 65 lat zwykła wypłata z 10%
    z = F["kolejnosc_wyplat_emerytura_60_90"]({"koszyki": {"ikze": 200_000}, "wyplata_miesieczna": 900, "stopa_zwrotu": 0, "inflacja": 0, "wiek": 65})
    assert z["wynik"]["strategie"]["proporcjonalnie"]["przebieg"][0]["podatek_rok"] == G(1200)


def test_wyplaty_oki_stawki_i_zwolnienie():
    # bez wzrostu: 300 000 - 12 000 = 288 000; 2027: 0,85% × 188 000 = 1 598; 2028: 0,71% × (288 000 - 1 598 - 12 000 - 100 000)
    d = {"koszyki": {"oki": 300_000}, "wyplata_miesieczna": 1000, "stopa_zwrotu": 0, "inflacja": 0}
    r = W("kolejnosc_wyplat_emerytura_60_90", **d, aktywa_oki="akcje_i_etf_z_gpw")["strategie"]["zwykle_oki_ikze_ike"]["przebieg"]
    assert r[0]["podatek_rok"] == G(1598) and r[0]["portfel_na_koniec_roku"] == G(286_402)
    assert W("kolejnosc_wyplat_emerytura_60_90", **d, aktywa_oki="bez_zwolnienia")["strategie"]["proporcjonalnie"]["przebieg"][0]["podatek_rok"] == G(2448)


def test_wyplaty_zus_pokrywa_wszystko():
    w = W("kolejnosc_wyplat_emerytura_60_90", koszyki={"ike": 100_000}, wyplata_miesieczna=3000, emerytura_zus_mies=3000, wiek=65, stopa_zwrotu=0, inflacja=0)
    assert all(s["zostaje_w_wieku_90_lat"] == 100_000 and s["brakuje_pieniedzy_od_wieku"] is None for s in w["strategie"].values())


@pytest.mark.parametrize("koszyki", [{"ike": -1}, {"inne": 5}, {}, "x", {"ike": 0}])
def test_wyplaty_bledne_koszyki(koszyki):
    with pytest.raises(ValueError):
        F["kolejnosc_wyplat_emerytura_60_90"]({"koszyki": koszyki, "wyplata_miesieczna": 1000})


PROGI = {"nadplata_vs_etf": {"saldo_kredytu": 400_000, "oprocentowanie": 6.5, "lata_do_konca": 25, "nadwyzka_miesieczna": 1000}, "wynajem_vs_etf": {"cena_mieszkania": 500_000, "lata": 10},
         "uop_vs_jdg": {"pensja_brutto": 12_000, "forma": "liniowy"}, "leasing_vs_gotowka": {"cena_netto": 150_000}, "oki_vs_ike": {"zmienna": "stopa_zwrotu", "kwota": 300_000},
         "lokata_vs_obligacje": {"kod": "COI", "miesiecy": 48}, "dywidendy_vs_etf": {"stopa_dywidendy": 4, "lata": 20}}


@pytest.mark.parametrize("typ", PROGI)
def test_prog_zrownuje_oba_wybory(typ):
    w = W("prog_odwrocenia_porownania", typ=typ, parametry=PROGI[typ])
    assert w["prog"] is not None and abs(w["roznica_przy_progu_zl"]) < 0.05 and w["ponizej_wygrywa"] != w["powyzej_wygrywa"]


def test_prog_zgodny_z_wlasciwym_narzedziem():
    """Próg podstawiony do narzędzia, które liczy samo porównanie."""
    p = W("prog_odwrocenia_porownania", typ="nadplata_vs_etf", parametry=PROGI["nadplata_vs_etf"])["prog"]
    assert p == pytest.approx(W("nadplata_kredytu_vs_etf", **PROGI["nadplata_vs_etf"])["prog_zwrotu_ETF"]["numerycznie_dla_Twojego_wariantu_podatku"], abs=1e-7)
    p = W("prog_odwrocenia_porownania", typ="leasing_vs_gotowka", parametry=PROGI["leasing_vs_gotowka"])["prog"]
    x = W("policz_leasing_co2_2027", cena_netto=150_000, stopa_alternatywna=100 * p)
    assert x["leasing"]["koszt_na_reke_wartosc_biezaca"] == G(x["gotowka"]["koszt_na_reke_wartosc_biezaca"])
    # EDO w pierwszym roku na IKE: 105,35 - 3,00 zł opłaty = 102,35 zł, więc lokata musi dać 2,35%
    assert W("prog_odwrocenia_porownania", typ="lokata_vs_obligacje", parametry={"kod": "EDO", "miesiecy": 12, "konto": "ike"})["prog"] == pytest.approx(0.0235, abs=1e-6)


def test_prog_oki_lata_i_brak_progu():
    w = W("prog_odwrocenia_porownania", typ="oki_vs_ike", parametry={"zmienna": "lata", "kwota": 300_000})
    assert w["zdanie"].startswith(f"Od {w['prog']} lat") and w["roznica_przy_progu_zl"] < 0
    w = W("prog_odwrocenia_porownania", typ="oki_vs_ike", parametry={"lata": 10})
    assert w["prog"] is None and w["ponizej_wygrywa"] == w["powyzej_wygrywa"] == "OKI"


def test_majatek_mediana_i_rok_badania():
    d = F["majatek_netto_percentyl_nbp"]({"aktywa": 300_000, "dlugi": 37_500})
    w = d["wynik"]
    assert w["bez_poprawki_na_inflacje"]["czesc"] == G(0.5) and w["mediana_polska_2016"] == 262_500     # 60,5 tys. euro × 4,3394 zł
    assert w["gospodarstw_z_mniejszym_majatkiem"]["po_uwzglednieniu_inflacji"] < 0.5 and "2016" in w["badanie"] and "2016" in d["zalozenia_i_uwagi"][0]
    assert W("majatek_netto_percentyl_nbp", aktywa=1e7)["gospodarstw_z_mniejszym_majatkiem"]["opis"] == "ponad 90%"


def test_ue_roznice_i_kraje():
    w = W("polska_vs_ue_eurostat", wskaznik="stopa_oszczednosci", kraje=["cz", "UE"])
    assert list(w["kraje"]) == ["PL", "CZ", "UE"] and w["kraje"]["CZ"]["polska_minus_kraj"] == G(9.04 - 19.2)
    with pytest.raises(ValueError):
        F["polska_vs_ue_eurostat"]({"wskaznik": "stopa_oszczednosci", "kraje": ["XX"]})
