"""Zlecenie 939: narzędzia 105-108 i raty w cenie godziny życia. Wzorce liczy kod strony, a nie serwera."""
import json
from pathlib import Path

import pytest
from finanse_pl_mcp.narzedzia import FUNKCJE as F

W = json.loads((Path(__file__).parent / "wzorce" / "wzorzec_939_ts.json").read_text(encoding="utf-8"))
ok = lambda x, tol=0.01: pytest.approx(x, abs=tol)


@pytest.mark.parametrize("w", W["plan"])
def test_plan_wplat_jak_na_stronie(w):
    x = F["plan_wplat_na_emeryture_pl"](w["dane"])["wynik"]
    assert x["potrzebny_kapital"] == ok(w["kapital"]) and x["z_kieszeni_mies"] == ok(w["kieszen"])
    assert [p["konto"] for p in x["podzial"]] == [p[0] for p in w["pozycje"]]
    for a, b in zip(x["podzial"], w["pozycje"]):
        assert [a["wplata_mies"], a["z_kieszeni_mies"], a["uzbierasz"]] == ok(b[1:])


@pytest.mark.parametrize("w", W["stopa"])
def test_stala_czy_zmienna_jak_na_stronie(w):
    x = F["stala_czy_zmienna_stopa_pl"](w["dane"])["wynik"]
    assert [x["odsetki_stala"], x["odsetki_zmienna"], x["najwyzsza_rata_zmienna"]] == ok([w["stala"], w["zmienna"], w["rata"]])
    for a, b in ((x["stopy_musza_zmienic_sie_o_pp"], w["prog"]), (x["to_samo_gdy_po_roku_zamienisz_stala_na_nizsza_pp"], w["progZmiana"])):
        assert a is None if b is None else a == ok(b, 0.0002)


@pytest.mark.parametrize("w", W["cen"])
def test_cenniki_jak_na_stronie(w):
    x = F["cenniki_etf_prowizja_pl"](w["dane"])["wynik"]["cenniki"]
    for a, b in zip(x, w["wynik"], strict=True):
        assert [[a[k][p] for p in ("na_start_proc", "oplaty", "mniej_na_koncu")] for k in ("co_miesiac", "co_kwartal")] == [ok(b[0]), ok(b[1])]


@pytest.mark.parametrize("w", W["godz"])
def test_raty_i_abonament_jak_na_stronie(w):
    x = F["koszt_godziny_zycia"](w["dane"])["wynik"]
    assert [x["zakup_godzin"], x.get("zaplacisz_razem", x.get("zaplacisz_w_rok")), x["wplacone_przez_15_lat"], x["warte_za_15_lat"]] == ok([w["godziny"], w["suma"], w["wplacone"], w["zaLat"]])


def test_wlasny_cennik_bez_oplat_nic_nie_zabiera():
    x = F["cenniki_etf_prowizja_pl"]({"wplata_mies": 500, "prowizja_proc": 0})["wynik"]
    assert x["najtanszy"] == "moj" and x["cenniki"][-1]["co_miesiac"]["mniej_na_koncu"] == 0


@pytest.mark.parametrize("lat,termin,kody", [(0, "do_roku", []), (0.25, "do_roku", ["OTS"]), (2, "2_do_4_lat", ["OTS", "ROR", "DOR"]), (4.5, "2_do_4_lat", ["OTS", "ROR", "DOR", "TOS", "COI"]), (10, "5_do_10_lat", ["OTS", "ROR", "DOR", "TOS", "COI", "EDO"]), (60, "ponad_10_lat", ["OTS", "ROR", "DOR", "TOS", "COI", "EDO"])])
def test_obligacje_koncza_sie_przed_terminem(lat, termin, kody):
    x = F["gdzie_trzymac_pieniadze_horyzont_pl"]({"za_ile_lat": lat})["wynik"]
    assert x["termin"] == termin and [o["kod"] for o in x["obligacje_ktore_skoncza_sie_na_czas"]] == kody


def test_najgorszy_rok_policzony_wprost():
    from finanse_pl_mcp import symulacje as s
    f = []
    for a in range(s.MIESIECY - 11):
        v = 1.0
        for m in range(a, a + 12):
            v *= (1 + s.ZWROTY["akcje"][m]) / (1 + s.INFLACJA[m])
        f.append(v)
    x = F["gdzie_trzymac_pieniadze_horyzont_pl"]({"za_ile_lat": 1, "kwota": 1000})["wynik"]
    assert x["najgorzej_na_akcjach_z_tej_kwoty"] == ok(1000 * min(f)) and x["akcje_usa_w_zlotych_w_przeszlosci"]["strata_po_inflacji_proc"] == ok(100 * sum(v < 1 for v in f) / len(f))


@pytest.mark.parametrize("n,a", [("plan_wplat_na_emeryture_pl", {"brakuje_mies": 1000, "wiek": 70}), ("plan_wplat_na_emeryture_pl", {"brakuje_mies": 1000, "wiek": 40, "firma": True, "brutto_mies": 9000, "ppk": True}),
                                 ("koszt_godziny_zycia", {"netto": 5000, "koszt_zakupu": 100, "platnosc": "raty"}), ("gdzie_trzymac_pieniadze_horyzont_pl", {"za_ile_lat": -1})])
def test_zle_dane_daja_blad_z_opisem(n, a):
    with pytest.raises(ValueError, match="."):
        F[n](a)


@pytest.mark.parametrize("lat,termin", [(0, "do_roku"), (1, "do_roku"), (1.5, "2_do_4_lat"), (4, "2_do_4_lat"), (5, "5_do_10_lat"), (10, "5_do_10_lat"), (15, "ponad_10_lat"), (40, "ponad_10_lat")])
def test_progi_horyzontu_jak_na_stronie(lat, termin):
    """916 (src/horyzont/dane.ts): do 1 roku, 2-4 lata, 5-10 lat, 15 lat i dłużej. Lata 11-14 strona pomija, tu należą do najdłuższego terminu."""
    w = F["gdzie_trzymac_pieniadze_horyzont_pl"]({"za_ile_lat": lat})["wynik"]
    assert w["termin"] == termin and ("giełda" in w["ryzyko_w_tym_terminie"]) == (termin != "ponad_10_lat")
