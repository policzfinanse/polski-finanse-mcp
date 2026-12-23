"""Zlecenie 432: sześć narzędzi v6.0. Wartości policzone na kartce albo wprost z danych, nie przez sprawdzany kod."""
import json
from pathlib import Path

import pytest

from finanse_pl_mcp import oki, podwyzka, spolka, tfi, timing
from finanse_pl_mcp.narzedzia import FUNKCJE as F


def W(n, **a):
    return F[n](a)["wynik"]


def uwagi(n, **a):
    return " ".join(F[n](a)["zalozenia_i_uwagi"])


# ------------------------------------------------------------ podwyżka
def test_podwyzka_rok_do_roku_i_miesiace():
    w = W("czy_dostales_podwyzke_gus", rok_od=2025, miesiac_od=11, pensja_kiedys=5000, pensja_dzis=5000)
    assert w["ceny_wzrosly"] == pytest.approx(0.031) and w["potrzeba_dzis"] == pytest.approx(5155)
    assert w["zdanie"] == "Za dzisiejszą pensję kupisz o 3% mniej niż wtedy."
    w = W("czy_dostales_podwyzke_gus", rok_od=2026, miesiac_od=9, pensja_kiedys=10_000, pensja_dzis=10_000)
    assert w["potrzeba_dzis"] == pytest.approx(10_000 * 0.996 * 0.998)


def test_podwyzka_dane_pelne_i_zakres():
    assert len(podwyzka.D["mm"]) == len(podwyzka.D["rr"]) == 383 and (podwyzka.D["od"], podwyzka.D["do"]) == ("1995-01", "2026-11")
    assert W("czy_dostales_podwyzke_gus", rok_od=1995, pensja_kiedys=500, pensja_dzis=5000)["ceny_wzrosly"] > 3
    for zle in ({"rok_od": 1994}, {"rok_od": 2026, "miesiac_od": 11}, {"rok_od": 2027}, {"rok_od": 2020, "miesiac_od": 13}):
        with pytest.raises(ValueError):
            F["czy_dostales_podwyzke_gus"]({"pensja_kiedys": 1, "pensja_dzis": 1, **zle})


# ------------------------------------------------------------ godzina życia
def test_godzina_zycia():
    w = W("koszt_godziny_zycia", netto=6000, godziny_tygodniowo=36, dojazd_min_dziennie=48, koszty_pracy_mies=800, koszt_zakupu=1560)
    assert (w["prawdziwa_stawka"], w["zakup_godzin"], w["zakup_dni"], w["zakup_miesiecy"]) == pytest.approx((30, 52, 6.5, 0.3))
    assert w["warte_za_15_lat"] == pytest.approx(1560 * 1.05 ** 15)
    with pytest.raises(ValueError, match="koszty pracy"):
        F["koszt_godziny_zycia"]({"netto": 3000, "koszty_pracy_mies": 3000, "koszt_zakupu": 1})


# ------------------------------------------------------------ długi
DLUGI = [{"nazwa": "raty", "saldo": 3000, "oprocentowanie": 0, "rata": 300}, {"nazwa": "gotówkowy", "saldo": 20_000, "oprocentowanie": 12, "rata": 600},
         {"nazwa": "karta", "saldo": 6000, "oprocentowanie": 14.44, "rata": 250}]


def test_dlugi_kolejnosc_i_wynik():
    w = W("kula_sniezna_vs_lawina", dlugi=DLUGI, doplata_mies=500)
    assert w["lawina"]["kolejnosc"] == ["karta", "gotówkowy", "raty"] and w["kula_sniezna"]["kolejnosc"] == ["raty", "karta", "gotówkowy"]
    assert w["lawina_taniej_o"] == pytest.approx(w["kula_sniezna"]["odsetki"] - w["lawina"]["odsetki"]) and w["lawina_taniej_o"] > 0
    assert w["kula_sniezna"]["pierwszy_dlug_znika_po_mies"] < w["lawina"]["pierwszy_dlug_znika_po_mies"]
    assert w["same_raty"]["odsetki"] > w["kula_sniezna"]["odsetki"]
    # wszystko, co wpłacone, to dług i odsetki
    assert (w["lawina"]["miesiecy"] - 1) * 1650 < 29_000 + w["lawina"]["odsetki"] <= w["lawina"]["miesiecy"] * 1650


def test_dlugi_rachunek_reczny():
    # 1000 zł, 12%: miesiąc 1 odsetki 10,00, zostaje 500,00; miesiąc 2 odsetki 5,00
    w = W("kula_sniezna_vs_lawina", dlugi=[{"saldo": 1000, "oprocentowanie": 12, "rata": 510}])
    assert w["lawina"]["odsetki"] == 15 and w["lawina"]["miesiecy"] == 2


def test_dlug_ktory_nie_maleje():
    d = F["kula_sniezna_vs_lawina"]({"dlugi": [{"nazwa": "karta", "saldo": 1000, "oprocentowanie": 12, "rata": 10}]})
    assert d["wynik"]["lawina"] is None and "50 latach" in " ".join(d["zalozenia_i_uwagi"]) and "karta" in " ".join(d["zalozenia_i_uwagi"])
    for zle in ([], "x", [5], [{"saldo": 0, "oprocentowanie": 1, "rata": 1}], [{"saldo": 1, "rata": 1}]):
        with pytest.raises(ValueError):
            F["kula_sniezna_vs_lawina"]({"dlugi": zle})


# ------------------------------------------------------------ fundusze: tylko mediany
def test_mediany_tfi_bez_nazw_funduszy():
    assert tfi.MEDIANY == {"akcje": 0.0281, "dluzne": 0.0157, "mieszane_i_inne": 0.0254, "surowce_i_kryptoaktywa": 0.0241}
    d = F["koszty_tfi_oficjalne_kid"]({"kategoria": "dluzne", "kwota": 10_000, "lata": 2, "zwrot_przed_kosztami": 0, "oplata_funduszu": 1})
    assert d["wynik"]["twoj_fundusz"]["na_koniec"] == pytest.approx(9801) and d["wynik"]["fundusz_z_mediana"]["na_koniec"] == pytest.approx(9688.4649)
    tekst = json.dumps(d, ensure_ascii=False)
    assert "12 towarzystw" in tekst and "nie z całego rynku" in tekst
    with pytest.raises(ValueError, match="KID"):
        F["koszty_tfi_oficjalne_kid"]({"kategoria": "Fundusz Akcji Małych Spółek"})


# ------------------------------------------------------------ JDG i spółka
BEZ = {"wspolnicy": "kilku", "ksiegowosc_spolki_mies": 0}


def test_cit_i_estonski_na_kartce():
    w = W("jdg_vs_spolka_2027", przychod_rok=200_000, koszty_rok=100_000, na_zycie_mies=3000, **BEZ)["warianty"]
    e, c = w["estonski"], w["cit"]
    assert (e["dywidenda"], e["podatek_spolki"], e["podatek_od_dywidendy"], e["zostaje_razem"]) == pytest.approx((40_000, 4000, 4000, 92_000))
    assert (c["podatek_spolki"], c["dywidenda"], c["podatek_od_dywidendy"]) == pytest.approx((9000, 36_000 / 0.81, 36_000 / 0.81 * 0.19))
    assert c["na_reke_gdy_wyplacisz_wszystko"] == pytest.approx(100_000 * 0.91 * 0.81) and e["na_reke_gdy_wyplacisz_wszystko"] == pytest.approx(100_000 / 1.1 * 0.9)


def test_powyzej_2_mln_euro_wyzsze_stawki_i_brak_ryczaltu():
    a = {"koszty_rok": 5_000_000, "na_zycie_mies": 0, **BEZ}
    maly, duzy = (W("jdg_vs_spolka_2027", przychod_rok=p, **a)["warianty"] for p in (8_754_000, 8_754_001))
    assert maly["ryczalt"] and duzy["ryczalt"] is None
    assert maly["cit"]["podatek_spolki"] == pytest.approx(0.09 * 3_754_000) and duzy["cit"]["podatek_spolki"] == pytest.approx(0.19 * 3_754_001)
    assert duzy["estonski"]["na_reke_gdy_wyplacisz_wszystko"] == pytest.approx(3_754_001 / 1.2 * 0.95)
    assert "Ryczałtu nie ma" in uwagi("jdg_vs_spolka_2027", przychod_rok=9e6, **a)


def test_jedyny_wspolnik_placi_pelne_skladki():
    w = W("jdg_vs_spolka_2027", przychod_rok=300_000, koszty_rok=0, na_zycie_mies=0, zus="start")
    zdrowotna = 12 * 0.09 * oki.SREDNIA_IV_KW_2026
    assert w["skladki_wspolnika_rok"] > zdrowotna + 20_000          # duży ZUS mimo ulgi na start w JDG
    assert W("jdg_vs_spolka_2027", przychod_rok=300_000, na_zycie_mies=0, wspolnicy="kilku")["skladki_wspolnika_rok"] == 0


def test_danina_solidarnosciowa_od_miliona():
    assert spolka.danina(1_000_000) == 0 and spolka.danina(1_500_000) == pytest.approx(20_000)


def test_pieniadze_sie_bilansuja():
    for p, k, n in ((300_000, 60_000, 8000), (1_000_000, 300_000, 15_000), (150_000, 10_000, 30_000), (9e6, 5e6, 30_000)):
        w = W("jdg_vs_spolka_2027", przychod_rok=p, koszty_rok=k, na_zycie_mies=n)["warianty"]
        for nazwa, v in w.items():
            if v:
                ksiegowosc = 14_400 if nazwa in ("cit", "estonski") else 0
                assert v["zostaje_razem"] + v["podatki_i_skladki"] == pytest.approx(p - k - ksiegowosc)


def test_spolka_mowi_o_warunkach():
    t = uwagi("jdg_vs_spolka_2027", przychod_rok=300_000, na_zycie_mies=5000)
    assert all(x in t for x in ("doradcą podatkowym", "3 osoby", "tylko od początku roku", "to założenie"))


# ------------------------------------------------------------ czekanie na krach
def test_timing_z_prostego_przebiegu():
    """Ten sam wynik z przebiegu miesiąc po miesiącu, wprost z pliku danych."""
    h = json.loads((Path(timing.__file__).with_name("dane") / "bootstrap_pln_1995_2026.json").read_text(encoding="utf-8"))
    a = 12 * (2008 - 1995) - 2
    od_razu = co_mies = kasa = 0.0
    for t in range(36):
        if t % 12 == 0:
            od_razu, kasa = od_razu + 12_000, kasa + 12_000
        kup = kasa / (12 - t % 12)
        co_mies, kasa = (co_mies + kup) * (1 + h["zwroty"]["akcje"][a + t]), (kasa - kup) * (1 + h["zwroty"]["gotowka"][a + t])
        od_razu *= 1 + h["zwroty"]["akcje"][a + t]
    s = W("timing_vs_dca_pln", rok_startu=2008, lata=3)["sposoby"]
    assert s["od_razu"]["na_koniec"] == pytest.approx(od_razu) and s["co_miesiac"]["na_koniec"] == pytest.approx(co_mies + kasa)


def test_timing_granice():
    for r in range(timing.OD, timing.DO + 1):
        s = {k: v["na_koniec"] for k, v in W("timing_vs_dca_pln", rok_startu=r, lata=1)["sposoby"].items()}
        assert s["najgorszy"] <= s["od_razu"] * 1.03 and s["najlepszy"] >= s["najgorszy"]
    w = W("timing_vs_dca_pln", rok_startu=1996, lata=30)
    assert w["wszystkie_starty_z_tyloma_latami"]["okresow"] == 1 and w["wplacone"] == 360_000
    assert W("timing_vs_dca_pln", rok_startu=2020)["lata"] == 6
    with pytest.raises(ValueError, match="najwyżej 6"):
        F["timing_vs_dca_pln"]({"rok_startu": 2020, "lata": 7})
