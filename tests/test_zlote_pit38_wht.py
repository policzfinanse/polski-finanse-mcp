"""Złote testy v1.3: PIT-38 FIFO (ustawa o PIT art. 24 ust. 10, 30b, 11a, 9 ust. 3) i dywidendy zagraniczne
(art. 30a ust. 1 pkt 4 i ust. 9). Każda liczba policzona ręcznie w komentarzu."""
import pytest

from finanse_pl_mcp import narzedzia as N, pit38 as P


def k(data, instr, il, cena, kurs=1.0, prow=0.0, **kw):
    return {"typ": "kupno", "data": data, "instrument": instr, "ilosc": il, "cena": cena, "kurs": kurs,
            "prowizja": prow, **kw}


def s(data, instr, il, cena, kurs=1.0, prow=0.0, **kw):
    return {"typ": "sprzedaz", "data": data, "instrument": instr, "ilosc": il, "cena": cena, "kurs": kurs,
            "prowizja": prow, **kw}


def pit(tr, **kw):
    return N.pit38_fifo_pl({"transakcje": tr, **kw})["wynik"]


# ================================================================ 16. FIFO
def test_fifo_prosty_zysk_pln():
    # 10 × 100 + 5 zł prowizji = 1 005; sprzedaż 10 × 120 − 5 = przychód 1 200, koszt 1 010 → 190 zł, podatek 36 zł
    w = pit([k("2026-01-10", "PKO", 10, 100, prow=5), s("2026-06-10", "PKO", 10, 120, prow=5)])
    assert w["przychod"] == 1200 and w["koszty"] == pytest.approx(1010) and w["dochod"] == pytest.approx(190)
    assert w["podstawa_zl"] == 190 and w["podatek_zl"] == 36          # 190 × 19% = 36,10 → 36


def test_fifo_czesciowa_sprzedaz_najstarszej_transzy():
    # kupno 10 po 100, potem 10 po 150; sprzedaż 15 po 200: 10 × 100 + 5 × 150 = 1 750 kosztu, przychód 3 000
    w = pit([k("2026-01-02", "X", 10, 100), k("2026-02-02", "X", 10, 150), s("2026-03-02", "X", 15, 200)])
    assert w["koszty"] == pytest.approx(1750) and w["dochod"] == pytest.approx(1250)
    assert [p["ilosc"] for p in w["sprzedaze"][0]["partie_fifo"]] == [10, 5]
    assert w["pozostale_sztuki"] == {"X": 5}


def test_fifo_prowizja_zakupu_proporcjonalnie():
    # 4 szt. po 50 + 8 zł prowizji = 208 → 52 zł/szt.; sprzedaż 1 szt. po 60: dochód 8 zł
    w = pit([k("2026-01-02", "Y", 4, 50, prow=8), s("2026-01-03", "Y", 1, 60)])
    assert w["dochod"] == pytest.approx(8)


def test_fifo_kolejnosc_po_dacie_nie_po_liscie():
    # zakup z marca podany pierwszy, styczniowy drugi: FIFO bierze styczeń (100), dochód 200 − 100 = 100
    w = pit([k("2026-03-01", "Z", 1, 150), k("2026-01-01", "Z", 1, 100), s("2026-04-01", "Z", 1, 200)])
    assert w["dochod"] == pytest.approx(100)


def test_fifo_waluta_usd_kurs_d_minus_1():
    # kupno 10 VWRA po 100 USD, kurs 4,00, prowizja 1 USD: 4 004 zł; sprzedaż po 120 USD, kurs 3,80, prowizja 1 USD:
    # przychód 4 560, koszt 4 004 + 3,80 = 4 007,80 → 552,20 zł, podstawa 552, podatek 104,88 → 105
    w = pit([k("2026-02-02", "VWRA", 10, 100, 4.00, 1), s("2026-09-01", "VWRA", 10, 120, 3.80, 1)])
    assert w["przychod"] == pytest.approx(4560) and w["koszty"] == pytest.approx(4007.80)
    assert w["podstawa_zl"] == 552 and w["podatek_zl"] == 105


def test_fifo_wiele_walut_sumuje_wynik_roku():
    # EUR: kupno 1 po 1 000 € (4,20) = 4 200 zł; sprzedaż po 1 100 € (4,30) = 4 730 zł → +530 zł
    # USD: kupno 1 po 500 $ (4,00) = 2 000; sprzedaż po 400 $ (3,90) = 1 560 → −440; razem +90 zł, podatek 17 zł
    w = pit([k("2026-01-05", "SXR8", 1, 1000, 4.20), s("2026-05-05", "SXR8", 1, 1100, 4.30),
             k("2026-01-05", "CSPX", 1, 500, 4.00), s("2026-05-05", "CSPX", 1, 400, 3.90)])
    assert w["dochod"] == pytest.approx(90) and w["podatek_zl"] == 17   # 90 × 19% = 17,10


def test_fifo_osobno_dla_kazdego_rachunku():
    # ten sam ETF na dwóch rachunkach: sprzedaż z B bierze zakup z B (200), nie starszy z A (100)
    w = pit([k("2026-01-01", "E", 1, 100, rachunek="A"), k("2026-02-01", "E", 1, 200, rachunek="B"),
             s("2026-03-01", "E", 1, 250, rachunek="B")])
    assert w["dochod"] == pytest.approx(50)


def test_fifo_strata_roku_bez_podatku():
    w = pit([k("2026-01-01", "Q", 10, 100), s("2026-02-01", "Q", 10, 80)])
    assert w["dochod"] == pytest.approx(-200) and w["strata_roku"] == pytest.approx(200) and w["podatek_zl"] == 0


def test_strata_z_lat_ubieglych_max_50_proc():
    # dochód 10 000; strata 2024: 8 000 → max 50% = 4 000; podstawa 6 000, podatek 1 140
    w = pit([k("2026-01-01", "A", 1, 10_000), s("2026-02-01", "A", 1, 20_000)],
            straty_lat_ubieglych=[{"rok": 2024, "kwota": 8000}])
    assert w["odliczone_straty"]["odliczono"] == 4000 and w["podstawa_zl"] == 6000 and w["podatek_zl"] == 1140


def test_strata_druga_polowa_w_kolejnym_roku():
    # ta sama strata, 4 000 odliczone w 2026 → w 2027 zostaje 4 000 (≤ 50%), dochód 3 000 → odliczone 3 000
    o = P.odliczenie_strat(3000, [{"rok": 2024, "kwota": 8000, "odliczono_dotad": 4000}], 2027)
    assert o["odliczono"] == 3000 and o["rozpisanie"][0]["zostaje_na_kolejne_lata"] == 1000


def test_strata_jednorazowo_do_5_mln():
    o = P.odliczenie_strat(10_000, [{"rok": 2025, "kwota": 8000, "jednorazowo": True}], 2026)
    assert o["odliczono"] == 8000


def test_strata_starsza_niz_5_lat_przepada():
    o = P.odliczenie_strat(10_000, [{"rok": 2020, "kwota": 8000}], 2026)
    assert o["odliczono"] == 0


def test_fifo_sprzedaz_bez_zakupu_to_blad():
    with pytest.raises(ValueError, match="bez tylu kupionych"):
        pit([k("2026-01-01", "B", 1, 10), s("2026-02-01", "B", 2, 10)])


def test_fifo_zle_wejscie():
    with pytest.raises(ValueError, match="typ"):
        pit([{"typ": "short", "instrument": "B", "ilosc": 1, "cena": 1}])
    with pytest.raises(ValueError, match="transakcje"):
        N.pit38_fifo_pl({})


# ================================================================ 17. dywidendy zagraniczne
def dyw(**kw):
    return N.dywidenda_zagraniczna_wht_pl(kw)["wynik"]


def test_wht_usa_w8ben_15_proc_doplata_4_proc():
    # 100 USD × 4,00 = 400 zł; 19% = 76; pobrane 15% = 60; dopłata 16 zł
    w = dyw(brutto=100, kurs=4.0, stawka_pobrana_pct=15, kraj="USA")
    assert w["razem"]["doplata"] == pytest.approx(16) and w["doplata_pit38_zl"] == 16


def test_wht_usa_bez_w8ben_30_proc_limit_upo():
    # pobrane 30% = 120 zł, odliczenie do 15% UPO = 60 → dopłata 16 zł, 60 zł do odzyskania w USA
    w = dyw(brutto=100, kurs=4.0, stawka_pobrana_pct=30, kraj="USA")
    r = w["razem"]
    assert r["odliczenie"] == pytest.approx(60) and r["doplata"] == pytest.approx(16)
    assert r["nadwyzka_do_odzyskania_za_granica"] == pytest.approx(60)


def test_wht_wariant_19_nsa():
    # ten sam przypadek, limit 19%: odliczenie 76 → dopłata 0, nadwyżka 44 zł
    r = dyw(brutto=100, kurs=4.0, stawka_pobrana_pct=30, kraj="USA", limit_odliczenia="19")["razem"]
    assert r["doplata"] == pytest.approx(0) and r["nadwyzka_do_odzyskania_za_granica"] == pytest.approx(44)


def test_wht_irlandia_0_proc_pelne_19():
    # ETF irlandzki bez podatku u źródła: 250 € × 4,25 = 1 062,50 zł, dopłata 201,875 → 202 zł
    w = dyw(brutto=250, kurs=4.25, stawka_pobrana_pct=0, stawka_upo_pct=15)
    assert w["razem"]["doplata"] == pytest.approx(201.875) and w["doplata_pit38_zl"] == 202


def test_wht_lista_wielu_dywidend():
    w = dyw(dywidendy=[{"brutto": 100, "kurs": 4.0, "stawka_pobrana_pct": 15, "kraj": "USA"},
                       {"brutto": 50, "kurs": 4.3, "stawka_pobrana_pct": 0, "stawka_upo_pct": 15}])
    # 16 + 0,19 × 215 = 16 + 40,85 = 56,85 → 57 zł
    assert w["razem"]["doplata"] == pytest.approx(56.85) and w["doplata_pit38_zl"] == 57


def test_wht_bez_stawki_upo_dla_nieznanego_kraju_to_blad():
    with pytest.raises(ValueError, match="stawka_upo_pct"):
        dyw(brutto=100, kurs=4.0, stawka_pobrana_pct=25, kraj="CH")
    assert dyw(brutto=100, kurs=4.0, stawka_pobrana_pct=25, kraj="CH", limit_odliczenia="19")["razem"]["doplata"] == \
        pytest.approx(0)
