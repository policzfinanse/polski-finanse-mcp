"""Zlecenie 1179: badania 26-30 i PIT z kilkoma ulgami naraz. Kwoty policzone ręcznie albo z art. ustawy o PIT, nie z tego samego kodu."""
import pytest

from finanse_pl_mcp import narzedzia as M

pit = lambda **k: M.FUNKCJE["pit_z_ulgami_2027"](k)
badanie = lambda nr: M.FUNKCJE["pobierz_badanie"]({"nr": nr})


def test_bez_ulg_to_zwykly_pit():
    d = pit(brutto_mies=9000)
    assert d["wynik_zl"] == 0 and d["wynik"]["podatek"] == d["wynik"]["pit_bez_ulg"]


def test_dwoje_dzieci_i_ikze():
    """108 000 - 13,71% ZUS - 3000 kosztów = 90 193,20 dochodu; bez 5000 na IKZE podatek jest mniejszy o 12% z 5000."""
    w = pit(brutto_mies=9000, dzieci=2, wplata_ikze=5000)["wynik"]
    assert w["dochod"] == pytest.approx(108000 * (1 - 0.1371) - 3000, abs=0.01)
    assert w["dzieci_od_podatku"] == pytest.approx(2 * 1112.04) and w["zysk"] == pytest.approx(2224.08 + 600, abs=1)


@pytest.mark.parametrize("ulga", ["mlodzi", "powrot", "senior"])
def test_jeden_limit_przychodu_bez_podatku(ulga):
    w = pit(brutto_mies=9000, przychod_bez_podatku=ulga)["wynik"]
    assert w["przychod_bez_podatku"] == 85528 and w["podatek"] == 0


def test_ocieplenie_przechodzi_na_kolejne_lata():
    d = pit(brutto_mies=5000, ocieplenie_domu=60000)
    w = d["wynik"]
    assert w["termo_odliczone"] + w["termo_na_kolejne_lata"] == pytest.approx(53000) and w["podatek"] == 0 and "najdalej 6 lat" in str(d)


def test_jedno_dziecko_traci_ulge_po_przekroczeniu_dochodu():
    ma, nie = pit(brutto_mies=11105, dzieci=1)["wynik"], pit(brutto_mies=11106, dzieci=1)["wynik"]
    assert ma["dzieci_od_podatku"] == pytest.approx(1112.04) and nie["dzieci_od_podatku"] == 0


@pytest.mark.parametrize("zle", [{}, {"brutto_mies": 0}, {"brutto_mies": 9000, "dzieci": 1.5}, {"brutto_mies": 9000, "przychod_bez_podatku": "rodzina", "dzieci": 3}, {"brutto_mies": 9000, "przychod_bez_podatku": "student"},
                                 {"brutto_mies": 9000, "z_malzonkiem": False, "dochod_malzonka": 50000}, {"brutto_mies": 9000, "wplata_ikze": -1}])
def test_zle_dane_to_odmowa(zle):
    with pytest.raises(ValueError):
        pit(**zle)


def test_podstawa_prawna_tylko_z_uzytych_ulg():
    p = " ".join(pit(brutto_mies=9000, dzieci=2)["podstawa_prawna"])
    assert "art. 27f" in p and "art. 26h" not in p and "pkt 148" not in p


@pytest.mark.parametrize("nr, pole, ile", [(26, "wydatki_18_lat_pierwsze_dziecko_zl", 321751), (27, "nowy_kompakt_miesiecznie_zl", 1638), (28, "krotszy_okres_500_zl_mniej_odsetek_zl", 127034), (29, "lokata_lat_powyzej_inflacji", 11), (30, "opolskie_zostaje_zl", 2964)])
def test_liczby_z_naglowka_badania(nr, pole, ile):
    w = badanie(nr)["wynik"]
    assert round(w["liczby"][pole]) == ile
    assert f"{ile:,}".replace(",", " ") in w["odpowiedz"] and w["status_opisu"] == "szkic przed redakcją"


def test_badanie_30_ma_16_wojewodztw():
    assert sum(k.endswith("_zostaje_zl") for k in badanie(30)["wynik"]["liczby"]) == 16
