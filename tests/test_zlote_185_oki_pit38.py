"""Złote testy: stawka OKI od 2028 r. w obligacjach i rok podatkowy w PIT-38.

Wzorce policzone kodem źródłowym kalkulatorów (obligacje.ts, pit38.ts), a proste przypadki ręcznie w komentarzu."""
import json
from pathlib import Path

import pytest

from finanse_pl_mcp import narzedzia as N, obligacje

WZ = json.loads((Path(__file__).parent / "wzorce" / "wzorzec_pit38_ts.json").read_text(encoding="utf-8"))
GROSZ = pytest.approx


def obl(**kw):
    return N.porownaj_obligacje_skarbowe(kw)["wynik"]


def wiersz(w, kod):
    return next(x for x in w["ranking_zwykle_konto"] if x["kod"] == kod)


# ================================================================ OKI: 0,85% tylko w 2027
def test_stawka_oki_po_latach():
    assert [obligacje.stawka_oki(r) for r in range(4)] == [0.0085, 0.0071, 0.0071, 0.0071]
    assert obligacje.stawka_oki(0, 0.05) == 0.0085          # art. 43: stopa NBP nie zmienia 2027
    assert obligacje.stawka_oki(1, 0.05) == 0.0095          # 19% × 5% = 0,95%
    assert obligacje.stawka_oki(1, 0.0) == 0.001            # art. 25 ust. 1: nie mniej niż 0,1%


def test_lokata_na_oki_recznie_dwa_lata():
    # 100 000 zł na 4%: po 1. roku 104 000, po 2. 108 160
    # 2027: 0,85% × 79 000 = 671,50; 2028: 0,71% × 83 160 = 590,436; razem 1 261,936
    w = wiersz(obl(kwota=100_000, horyzont_lata=2, lokata=4), "LOKATA")
    assert w["podatek_OKI"] == GROSZ(1261.936, abs=0.005) and w["OKI_25"] == GROSZ(108_160 - 1261.936, abs=0.005)


def test_lokata_na_oki_niepelny_drugi_rok():
    # 18 mies.: 104 000 × 1,02 = 106 080; 671,50 + 0,71% × 81 080 × 0,5 = 671,50 + 287,834
    w = wiersz(obl(kwota=100_000, horyzont_miesiace=18, lokata=4), "LOKATA")
    assert w["podatek_OKI"] == GROSZ(959.334, abs=0.005)


def test_stopa_nbp_to_jawny_parametr():
    # stopa 5% → 0,95% od 2028: 671,50 + 0,95% × 83 160 = 671,50 + 790,02
    w = obl(kwota=100_000, horyzont_lata=2, lokata=4, stopa_ref_nbp=5)
    assert wiersz(w, "LOKATA")["podatek_OKI"] == GROSZ(1461.52, abs=0.005)
    assert w["stawka_OKI"] == {"2027": 0.0085, "2028+": 0.0095, "stopa_ref_nbp_zalozona": 0.05}
    assert obl(kwota=1000)["stawka_OKI"]["2028+"] == 0.0071


def test_stopa_nbp_nie_rusza_zwyklego_konta_i_ike():
    a, b = obl(kwota=100_000, horyzont_lata=10), obl(kwota=100_000, horyzont_lata=10, stopa_ref_nbp=8)
    b = {x["kod"]: x for x in b["ranking_zwykle_konto"]}
    for x in a["ranking_zwykle_konto"]:
        y = b[x["kod"]]
        if x["kod"] in ("ROR", "DOR"):   # ich oprocentowanie idzie za stopą NBP
            assert x["IKE"] < y["IKE"]
            continue
        assert (x["zwykle_konto_po_Belce"], x["IKE"]) == (y["zwykle_konto_po_Belce"], y["IKE"])
        assert x["OKI_25"] > y["OKI_25"]


def test_dor_ma_marze_015_pp():
    dor = obligacje.obligacja("DOR")
    assert dor["marza"] == 0.0015 and "listu emisyjnego" in dor["marzaZrodlo"]
    assert all(o["marza"] is not None for o in obligacje.OBLIGACJE)


# ================================================================ PIT-38: tylko wybrany rok, FIFO z całej historii
def t(typ, data, il, cena, kurs=1.0, prow=0.0, **kw):
    return {"typ": typ, "data": data, "instrument": "VWCE", "ilosc": il, "cena": cena, "kurs": kurs, "prowizja": prow, **kw}


def pit(tr, rok, **kw):
    return N.pit38_fifo_pl({"transakcje": tr, "rok_podatkowy": rok, **kw})["wynik"]


def historia():
    z = [t("kupno", f"{r}-03-01", p["sztuk"], p["cena"], p["kurs"], p["prowizja"])
         for r, p in zip((2023, 2024, 2025), WZ["partie"])]
    s = [t("sprzedaz", f"{r}-09-01", x["sztuk"], x["cena"], x["kurs"], x["prowizja"])
         for r, x in ((2025, WZ["sprzedaz_2025"]), (2026, WZ["sprzedaz_2026"]))]
    return z + s


@pytest.mark.parametrize("rok", [2025, 2026])
def test_pit38_rok_po_roku_jak_w_kalkulatorze(rok):
    w = pit(historia(), rok)
    for k in ("przychod", "koszty", "dochod"):
        assert w[k] == GROSZ(WZ[str(rok)][k], abs=0.005), k
    assert (w["podstawa_zl"], w["podatek_zl"]) == (WZ[str(rok)]["podstawa_zl"], WZ[str(rok)]["podatek_zl"])


def test_pit38_wczesniejsza_sprzedaz_zjada_najstarsze_sztuki():
    # 10 po 100 (2024) i 10 po 150 (2025); w 2025 sprzedane 10 po 200, w 2026 kolejne 5 po 200
    # 2026: koszt 5 × 150 = 750 (nie 500), dochód 250, podatek 47,50 → 48 zł; 2025: dochód 1 000, podatek 190
    tr = [t("kupno", "2024-01-02", 10, 100), t("kupno", "2025-01-02", 10, 150), t("sprzedaz", "2025-06-02", 10, 200),
          t("sprzedaz", "2026-06-02", 5, 200)]
    w26, w25 = pit(tr, 2026), pit(tr, 2025)
    assert (w26["dochod"], w26["podatek_zl"], w26["pozostale_sztuki"]) == (250, 48, {"VWCE": 5})
    assert (w25["dochod"], w25["podatek_zl"], w25["pozostale_sztuki"]) == (1000, 190, {"VWCE": 10})
    assert w26["sprzedaze_z_wczesniejszych_lat_pominiete"] == 1 and w25["transakcje_z_pozniejszych_lat_pominiete"] == 1
    assert [s["data"] for s in w26["sprzedaze"]] == ["2026-06-02"]


def test_pit38_granica_roku():
    tr = [t("kupno", "2024-01-02", 3, 100), t("sprzedaz", "2025-12-31", 1, 200), t("sprzedaz", "2026-01-01", 1, 300)]
    assert pit(tr, 2025)["dochod"] == 100 and pit(tr, 2026)["dochod"] == 200


def test_pit38_rok_bez_sprzedazy_i_strata_z_innego_roku():
    tr = [t("kupno", "2024-01-02", 2, 100), t("sprzedaz", "2025-06-02", 1, 40), t("sprzedaz", "2026-06-02", 1, 200)]
    w = pit(tr, 2024)
    assert (w["przychod"], w["dochod"], w["podatek_zl"], w["sprzedaze"]) == (0, 0, 0, [])
    assert pit(tr, 2025)["strata_roku"] == 60
    # strata z 2025 nie obniża 2026 sama; dopiero podana: 50% × 60 = 30 → podstawa 70, podatek 13,30 → 13
    assert pit(tr, 2026)["podstawa_zl"] == 100
    w = pit(tr, 2026, straty_lat_ubieglych=[{"rok": 2025, "kwota": 60}])
    assert (w["podstawa_zl"], w["podatek_zl"]) == (70, 13)


@pytest.mark.parametrize("data", [None, "", "02.06.2026", "2026-02-30"])
def test_pit38_bez_poprawnej_daty_blad(data):
    with pytest.raises(ValueError, match="RRRR-MM-DD"):
        pit([t("kupno", "2024-01-02", 1, 100), t("sprzedaz", data, 1, 200)], 2026)
