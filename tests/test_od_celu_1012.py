"""1012: liczenie od celu zgadza się z polami „Policz od celu” na stronie, a wynik wstawiony z powrotem do zwykłych narzędzi trafia w cel."""
import json
from pathlib import Path

import pytest

from finanse_pl_mcp import narzedzia  # noqa: F401  (najpierw całość, bo narzedzia_v11 z niej korzysta)
from finanse_pl_mcp import narzedzia_v11 as V
from finanse_pl_mcp.kredyt import symuluj
from finanse_pl_mcp.narzedzia import FUNKCJE

W = json.loads((Path(__file__).parent / "wzorce" / "wzorzec_1012_ts.json").read_text(encoding="utf-8"))
od_celu = lambda **d: FUNKCJE["oblicz_od_celu"](d)["wynik"]


@pytest.mark.parametrize("cel", ["poduszka", "nadplata_kredytu", "wklad_wlasny"])
def test_zgodnosc_ze_strona(cel):
    assert len(W[cel]) == 80
    for x in W[cel]:
        assert od_celu(cel=cel, **x["dane"])["co_miesiac"] == x["wynik"], x["dane"]


def test_emerytura_zgodna_ze_strona():
    for x in W["emerytura"]:
        w = od_celu(cel="emerytura", **x["dane"])
        assert w["brakuje_mies"] == pytest.approx(x["luka"], abs=0.005), x["dane"]
        assert -1e-3 <= w["co_miesiac"] - x["wplata"] < 1 + 1e-3, x["dane"]                     # strona podaje kwotę z groszami, tu pełna złotówka w górę


def test_wynik_wstawiony_z_powrotem_trafia_a_zlotowke_mniej_nie():
    for x in W["nadplata_kredytu"]:
        d, k = x["dane"], x["wynik"]
        a, n = (d["kwota_kredytu"], d["oprocentowanie"] / 100, 12 * d["lata_kredytu"]), 12 * (d["lata_kredytu"] - d["o_ile_lat_szybciej"])
        assert symuluj(*a, nadplata_mies=k)["miesiace"] <= n < symuluj(*a, nadplata_mies=k - 1)["miesiace"]
    for x in W["emerytura"]:
        d, w = x["dane"], od_celu(cel="emerytura", **x["dane"])
        ile = lambda k: V.dolozy_do_emerytury(k, d["zysk_realny"] / 100, d["wiek"], d["wiek_emerytalny"])
        assert ile(w["co_miesiac"]) >= w["brakuje_mies"] - 1e-6 and (w["co_miesiac"] == 0 or ile(w["co_miesiac"] - 1) < w["brakuje_mies"])


def test_liczby_z_przykladow_na_stronie():
    assert od_celu(cel="nadplata_kredytu", kwota_kredytu=400_000, oprocentowanie=6.5, lata_kredytu=25, o_ile_lat_szybciej=10)["co_miesiac"] == 784
    # 30 000 potrzeba, 20 000 jest: 10 000 / 7 = 1428,57
    assert od_celu(cel="poduszka", wydatki_mies=5000, odlozone=20_000, za_ile_miesiecy=7)["co_miesiac"] == 1429
    # 20% z 500 000 bez 30 000, przez 36 miesięcy = 1944,44
    assert od_celu(cel="wklad_wlasny", cena=500_000, odlozone=30_000, za_ile_lat=3)["co_miesiac"] == 1945


def test_cel_juz_osiagniety_to_zero_i_zdanie_o_tym():
    for d in ({"cel": "poduszka", "wydatki_mies": 3000, "odlozone": 90_000, "za_ile_miesiecy": 3}, {"cel": "wklad_wlasny", "cena": 300_000, "odlozone": 80_000, "za_ile_lat": 2},
              {"cel": "emerytura", "wiek": 40, "zarobki_mies": 9000, "chce_na_reke_mies": 1000}):
        o = FUNKCJE["oblicz_od_celu"](d)
        assert o["wynik"]["co_miesiac"] == 0 and V.TEKSTY[d["cel"]]["gotowe"] in o["zalozenia_i_uwagi"]


@pytest.mark.parametrize("d,slowo", [({"cel": "poduszka", "wydatki_mies": 3000}, "za_ile_miesiecy"), ({"cel": "jacht"}, "cel"), ({"cel": "emerytura", "wiek": 62, "wiek_emerytalny": 60, "zarobki_mies": 5000, "chce_na_reke_mies": 4000}, "wiek"),
                                     ({"cel": "nadplata_kredytu", "kwota_kredytu": 1e5, "oprocentowanie": 7, "lata_kredytu": 5, "o_ile_lat_szybciej": 5}, "o_ile_lat_szybciej")])
def test_zle_dane_nazywaja_pole(d, slowo):
    with pytest.raises(ValueError, match=slowo):
        FUNKCJE["oblicz_od_celu"](d)


def test_teksty_sa_szkicem_w_osobnym_pliku():
    assert V.TEKSTY["_status"] == "szkic przed redakcją" and set(V.TEKSTY) == {"_status", *V.CELE}
