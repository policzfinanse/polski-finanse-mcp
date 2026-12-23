"""Złote testy z litery przepisów i tabeli MF (problem wyroczni).

Każda oczekiwana liczba jest policzona RĘCZNIE z przepisu albo ze strony oferty MF, rachunek stoi w komentarzu.
Żadna nie pochodzi z wzorców JSON kalkulatorów (tests/wzorce/) ani z wyniku tego kodu: test porównuje kod z
przepisem, nie kod z kodem.

Źródła (odczyt 18–19.12.2026):
- [OKI]  Ustawa z 3.07.2026 o osobistych kontach inwestycyjnych, Dz.U. 2026 poz. 1098,
         https://eli.gov.pl/api/acts/DU/2026/1098/text/T/D20261098L.pdf (art. 23, 25, 26, 43).
- [IKE]  Ustawa z 20.04.2004 o indywidualnych kontach emerytalnych oraz indywidualnych kontach zabezpieczenia
         emerytalnego, t.j. Dz.U. 2022 poz. 1792, https://api.sejm.gov.pl/eli/acts/DU/2022/1792/text.html
         (art. 13 ust. 1, art. 13a ust. 1 i 1a, art. 34 ust. 1, art. 34a ust. 1).
- [MP]   Obwieszczenia MRPiPS: M.P. 2026 poz. 1081 (IKE 2027 = 30 099 zł), M.P. 2026 poz. 1062 (IKZE 2027 =
         12 039,60 zł, JDG 18 059,40 zł).
- [MF]   obligacjeskarbowe.pl, oferta grudzień 2026, strony /oferta/: EDO1236 (5,35%, opłata 3,00 zł do wysokości
         narosłych odsetek), COI1230 (4,75%, 2,00 zł; do wysokości odsetek tylko w 1. okresie), TOS1229 (4,40%,
         1,00 zł do wysokości odsetek), ROR1227 (4,00%, 0,50 zł; od 2. okresu w pełnej wysokości z należności).
- Belka 19%: ustawa o PIT, art. 30a ust. 1. Zaokrąglenie do pełnych złotych: Ordynacja podatkowa, art. 63 § 1.
"""
import math
import re
from pathlib import Path

import pytest

from finanse_pl_mcp import narzedzia as N, obligacje, oki

SRC = Path(__file__).resolve().parents[1] / "src" / "finanse_pl_mcp"


def grosz(a, b):
    """Równość z dokładnością do 1/100 grosza (błąd float, nie metody)."""
    return math.isclose(a, b, abs_tol=1e-4)


def oki_zl(**sr):
    return N.policz_oki_2027(sr)["wynik"]


# ================================================================ Dz.U. 2026 poz. 1098 (OKI)
def test_art43_stawka_2027_085():
    # art. 43: „od dnia 1 stycznia 2027 r. do dnia 31 grudnia 2027 r.” stawka = 0,85%.
    assert oki.stawka(2027) == 0.0085 == oki.STAWKA_2027


def test_art25_ust1_stawka_2028_071_w_dol_i_minimum_01():
    # art. 25 ust. 1: 19% stopy referencyjnej NBP z 31.10 roku poprzedniego, w dół do 2 miejsc po przecinku, min 0,1%.
    # NBP 3,75%: 0,19 × 3,75 = 0,7125% → w dół → 0,71%. (Zwykłe zaokrąglenie dałoby też 0,71; dlatego drugi przypadek:)
    # NBP 4,50%: 0,19 × 4,50 = 0,855% → w dół → 0,85% (zwykłe zaokrąglenie dałoby 0,86%).
    # NBP 0,50%: 0,19 × 0,50 = 0,095% < 0,1% → minimum 0,10%.
    assert oki.stawka(2028, 0.0375) == 0.0071 == oki.STAWKA_2028_PRZY_NBP_3_75
    assert oki.stawka(2028, 0.0450) == 0.0085
    assert oki.stawka(2028, 0.0050) == 0.001


def test_art26_ust1_pkt1_75_tys_na_4_proc_425_zl_oki_vs_380_zl_belki():
    # 75 000 zł na lokacie / w obligacjach skarbowych (koszyk z art. 26 ust. 1 pkt 1), 4% rocznie, cały rok.
    # Zwolnione: 25 000 zł. Nadwyżka: 75 000 − 25 000 = 50 000 zł.
    # OKI 2027: 50 000 × 0,85% = 425,00 zł.
    # Te same 50 000 zł na zwykłym koncie: odsetki 50 000 × 4% = 2 000 zł, Belka 2 000 × 19% = 380,00 zł.
    w = oki_zl(srednia_oki25=75_000)
    assert w["zwolnione"]["limit 25 tys. zł"] == 25_000
    assert w["podstawa_zl"] == 50_000
    assert w["podatek_2027"]["do_zaplaty_zl"] == 425
    belka = 50_000 - (oki.zwykle_konto_coroczna(50_000, 0.04, 1) - 50_000 * 0.04)  # podatek = brutto − netto
    assert grosz(belka, 380.00)
    # 2028+ przy NBP 3,75%: 50 000 × 0,71% = 355 zł (wtedy OKI wygrywa z Belką 380 zł)
    assert w["podatek_2028_plus"]["do_zaplaty_zl"] == 355


def test_art26_progi_4_47_i_3_74_proc():
    # Nadwyżka na OKI vs zwykłe konto z coroczną Belką: 0,19 × r = t  →  r* = t / 0,19.
    # 2027: 0,85 / 0,19 = 4,4737% → 4,47%.   2028+: 0,71 / 0,19 = 3,7368% → 3,74%.
    # Sprawdzenie na 75 tys.: przy 4% < 4,47% Belka (380 zł) < OKI (425 zł), czyli zwykłe konto wygrywa w 2027.
    assert round(oki.prog_coroczna_belka(0.0085) * 100, 2) == 4.47
    assert round(oki.prog_coroczna_belka(0.0071) * 100, 2) == 3.74
    assert grosz(oki.prog_coroczna_belka(0.0085) * 1_000_000, 0.0085 / 0.19 * 1_000_000)


def test_art26_ust1_pkt2_limit_100_tys_polskie_akcje():
    # Akcje spółek z kapitałem w PLN (art. 26 ust. 1 pkt 2) do 100 000 zł średniej: 0 zł.
    # 120 000 zł: nadwyżka 20 000 × 0,85% = 170 zł.
    assert oki_zl(srednia_oki100=100_000)["podatek_2027"]["do_zaplaty_zl"] == 0
    w = oki_zl(srednia_oki100=120_000)
    assert w["zwolnione"]["limit 100 tys. zł"] == 100_000 and w["podstawa_zl"] == 20_000
    assert w["podatek_2027"]["do_zaplaty_zl"] == 170


def test_art26_ust2_limity_sie_nie_sumuja_najpierw_pkt1():
    # 40 000 zł w limit 25 tys. zł + 90 000 zł w polskich akcjach. Art. 26 ust. 2: razem max 100 000 zł, najpierw pkt 1.
    # pkt 1: zwolnione 25 000 (zostaje 15 000). pkt 2: 100 000 − 25 000 = 75 000 zwolnione (zostaje 15 000).
    # Podstawa: 15 000 + 15 000 = 30 000 zł; podatek 30 000 × 0,85% = 255 zł.
    w = oki_zl(srednia_oki25=40_000, srednia_oki100=90_000)
    assert (w["zwolnione"]["limit 25 tys. zł"], w["zwolnione"]["limit 100 tys. zł"]) == (25_000, 75_000)
    assert w["podstawa_zl"] == 30_000 and w["podatek_2027"]["do_zaplaty_zl"] == 255


def test_art26_globalny_etf_od_pierwszej_zlotowki():
    # ETF zagraniczny (np. na MSCI World, nie spełnia klauzuli 70% z art. 26 ust. 1 pkt 2) nie ma zwolnienia:
    # 10 000 zł średniej × 0,85% = 85 zł, a 1 zł średniej × 0,85% = 0,0085 zł → 0 zł po zaokrągleniu (art. 63 § 1 OP).
    w = oki_zl(srednia_bez_zwolnienia=10_000)
    assert w["zwolnione"]["razem"] == 0 and w["podstawa_zl"] == 10_000
    assert w["podatek_2027"]["do_zaplaty_zl"] == 85
    assert grosz(oki_zl(srednia_bez_zwolnienia=1)["podatek_2027"]["dokladnie"], 0.0085)


def test_art23_ust2_srednia_200_tys_wplacone_183_dni_przed_koncem_roku():
    # Art. 23 ust. 2: suma dziennych wycen / liczba dni roku (365). Wpłata 200 000 zł, trzymana 183 ostatnie dni.
    # Art. 23 ust. 4: zwykłej wpłaty (bez wypłaty tego dnia) nie dolicza się drugi raz.
    # Średnia = 183 × 200 000 / 365 = 36 600 000 / 365 = 100 273,97 zł (polskie akcje, limit 100 tys. zł).
    # Podstawa: 100 274 − 100 000 = 274 zł; podatek 274 × 0,85% = 2,33 zł → 2 zł.
    wyceny = [0.0] * 182 + [200_000.0] * 183
    wplaty = [0.0] * 182 + [200_000.0] + [0.0] * 182
    srednia = oki.srednia_wartosc(wyceny, wplaty, [0.0] * 365)
    assert grosz(srednia, 36_600_000 / 365)
    w = N.policz_oki_2027({"wyceny_dzienne": {"inw": {"wyceny": wyceny, "wplaty": wplaty}}})["wynik"]
    assert w["podstawa_zl"] == 274 and w["podatek_2027"]["do_zaplaty_zl"] == 2


# ================================================================ ustawa o IKE i IKZE
def test_art13_i_13a_limity_2027_z_jednej_podstawy():
    # Art. 13 ust. 1: IKE = 3 × prognozowane przeciętne wynagrodzenie; art. 13a ust. 1: IKZE = 1,2 ×; ust. 1a: 1,8 ×.
    # Wspólna podstawa: 30 099 / 3 = 10 033 zł. IKZE: 1,2 × 10 033 = 12 039,60 zł. JDG: 1,8 × 10 033 = 18 059,40 zł.
    # Ten rachunek niezależnie potwierdza obie kwoty z obwieszczeń (M.P. 2026 poz. 1081 i 1062).
    podstawa = oki.LIMIT_IKE_2027 / 3
    assert podstawa == 10_033
    assert grosz(oki.LIMIT_IKZE_2027, 1.2 * 10_033) and oki.LIMIT_IKZE_2027 == 12_039.60
    assert grosz(oki.LIMIT_IKZE_JDG_2027, 1.8 * 10_033)
    assert oki.LIMIT_IKE_2027 == 30_099


@pytest.mark.parametrize("wiek, lata, uprawnienia, polowa, wynik", [
    (60, 5, False, False, True),    # lit. a: 60 lat i wpłaty w 5 latach kalendarzowych
    (59, 9, False, False, False),   # za młody bez uprawnień emerytalnych
    (60, 4, False, False, False),   # 4 lata wpłat i brak lit. b
    (60, 2, False, True, True),     # lit. b: ponad połowa wpłat ≥ 5 lat przed wnioskiem
    (55, 5, True, False, True),     # uprawnienia emerytalne + ukończone 55 lat
    (54, 5, True, False, False),    # uprawnienia, ale przed 55. r.ż.
])
def test_art34_ust1_ike_wiek_60_albo_55_z_uprawnieniami_i_5_lat(wiek, lata, uprawnienia, polowa, wynik):
    assert oki.wyplata_ike_mozliwa(wiek, lata, uprawnienia, polowa) is wynik


@pytest.mark.parametrize("wiek, lata, wynik", [(65, 5, True), (64, 20, False), (65, 4, False), (70, 5, True)])
def test_art34a_ust1_ikze_65_lat_i_5_lat_kalendarzowych(wiek, lata, wynik):
    assert oki.wyplata_ikze_mozliwa(wiek, lata) is wynik


def test_art34a_ikze_wplata_limitu_przy_zerowej_stopie():
    # Pełny limit IKZE 2027 12 039,60 zł, stopa 0%, próg PIT 12%, 1 rok.
    # Zwrot PIT: 12 039,60 × 12% = 1 444,752 zł. Wypłata po 65 r.ż. z 10%: 12 039,60 × 0,9 = 10 835,64 zł.
    # Razem: 10 835,64 + 1 444,752 = 12 280,392 zł.
    assert grosz(oki.ikze_wynik(12_039.60, 0.0, 1, 0.12), 12_280.392)


# ================================================================ tabela MF, oferta grudzień 2026
def test_mf_oplaty_za_wczesniejszy_wykup_grudzien_2026():
    # Strony /oferta/ (emisje od 1.09.2024): EDO 3,00 zł, COI 2,00 zł, TOS 1,00 zł, ROR 0,50 zł za sztukę.
    oplaty = {k: obligacje.obligacja(k)["oplata"] for k in ("EDO", "COI", "TOS", "ROR")}
    assert oplaty == {"EDO": 3.0, "COI": 2.0, "TOS": 1.0, "ROR": 0.5}
    stopy = {k: obligacje.obligacja(k)["pierwsza"] for k in ("EDO", "COI", "TOS", "ROR")}
    assert stopy == {"EDO": 0.0535, "COI": 0.0475, "TOS": 0.044, "ROR": 0.04}


def _wykup(kod, mies):
    return obligacje.symuluj_obligacje(obligacje.obligacja(kod), 100, mies, 0.03, "zwykle")


def test_mf_edo_oplata_nie_wyzsza_niz_odsetki():
    # EDO po 1 mies.: odsetki 100 × 5,35% × 1/12 = 0,45 zł < 3,00 zł → opłata = 0,45 zł, dochód 0, Belka 0.
    # Dostajesz 100,00 zł (nie 97,45 zł).
    r = _wykup("EDO", 1)
    assert r["przedterminowo"] and grosz(r["koniec"], 100.00) and grosz(r["podatek"], 0.0)
    assert grosz(r["oplaty_wykupu"], 0.45)
    # EDO po 12 mies.: odsetki 5,35 zł ≥ 3,00 zł → opłata 3,00; dochód 2,35; Belka 2,35 × 19% = 0,4465 zł.
    # 100 + 5,35 − 3,00 − 0,4465 = 101,9035 zł.
    r = _wykup("EDO", 12)
    assert grosz(r["oplaty_wykupu"], 3.0) and grosz(r["podatek"], 0.4465) and grosz(r["koniec"], 101.9035)


def test_mf_tos_oplata_1_zl_do_wysokosci_odsetek():
    # TOS po 2 mies.: 100 × 4,40% × 2/12 = 0,7333 zł < 1,00 zł → opłata 0,7333; zwrot 100,00 zł.
    assert grosz(_wykup("TOS", 2)["koniec"], 100.00)
    # TOS po 6 mies.: 100 × 4,40% × 6/12 = 2,20 zł; opłata 1,00; dochód 1,20; Belka 0,228; 100 + 1,20 − 0,228 = 100,972.
    assert grosz(_wykup("TOS", 6)["koniec"], 100.972)


def test_mf_coi_pulap_tylko_w_pierwszym_okresie():
    # COI po 3 mies. (1. okres): odsetki 100 × 4,75% × 3/12 = 1,1875 zł < 2,00 zł → opłata 1,1875; zwrot 100,00 zł.
    assert grosz(_wykup("COI", 3)["koniec"], 100.00)
    # COI po 15 mies. (2. okres, pełna opłata): kupon za rok 1: 4,75 zł − Belka 0,9025 = 3,8475 zł.
    # Rok 2: inflacja 3% + marża 1,50% = 4,50%; narosłe 100 × 4,50% × 3/12 = 1,13 zł < 2,00 zł, ale opłata pełna:
    # 2,00 zł (z należności). Dochód 1,13 − 2,00 < 0 → Belka 0. Wykup: 100 + 1,13 − 2,00 = 99,13.
    # Razem: 3,8475 + 99,13 = 102,9775 zł.
    assert grosz(_wykup("COI", 15)["koniec"], 102.9775)


def test_mf_ror_050_zl_od_drugiego_okresu_z_kapitalu():
    # ROR, wykup po 3 mies.: kupony 0,33 zł (4,00%) i 2 × 0,31 zł (stopa NBP 3,75%), razem 0,95 zł, po Belce 0,7695 zł.
    # Opłata od 2. okresu w pełnej wysokości z należności: 100 − 0,50 = 99,50 zł. Razem 100,2695 zł.
    r = _wykup("ROR", 3)
    assert grosz(r["oplaty_wykupu"], 0.50) and grosz(r["koniec"], 100.2695)


@pytest.mark.parametrize("stopa, odsetki", [(0.0525, 0.44), (0.06, 0.5), (0.065, 0.54), (0.0675, 0.56), (0.0575, 0.48), (0.045, 0.38), (0.0425, 0.35), (0.04, 0.33), (0.0375, 0.31)])
def test_mf_odsetki_miesieczne_ror_z_tabeli_ministerstwa(stopa, odsetki):
    # „Dane dotyczące obligacji detalicznych” (xls, gov.pl), arkusz ROR, serie ROR0623-ROR1126: oprocentowanie i odsetki w zł
    assert obligacje.do_grosza(100 * stopa / 12) == odsetki


def test_mf_ror_od_drugiego_miesiaca_stopa_nbp():
    # list emisyjny nr 116/2026, ust. 15-16: 4,00% tylko w 1. okresie, potem stopa referencyjna + 0,00%
    r = [obligacje.symuluj_obligacje(obligacje.obligacja("ROR"), 10_000, 12, 0.03, "ike", s)["koniec"] for s in (0.0375, 0.0525, 0.0)]
    assert [round(x, 2) for x in r] == [10_374, 10_517, 10_033]


# ================================================================ strażnik stałych: jedno miejsce, bez 2026
STALE = {"0.0085", "0.0071", "100_000", "25_000", "30_099", "12_039.60", "18_059.40"}
# limity IKE / IKZE / IKZE JDG z 2026 r. (28 260 / 11 304 / 16 956 zł) i z 2025 r. (26 019 / 10 407,60 / 15 611,40 zł)
STARE_2026 = re.compile(r"28[ _\u00a0]?260|11[ _\u00a0]?304|16[ _\u00a0]?956|26[ _\u00a0]?019|10[ _\u00a0]?407|15[ _\u00a0]?611")


def test_stale_prawne_tylko_w_oki_py_i_bez_wartosci_z_2026():
    poza = []
    for p in SRC.rglob("*.py"):
        tekst = p.read_text(encoding="utf-8")
        assert not STARE_2026.search(tekst), f"wartość z 2026 r. w {p.name}"
        if p.name == "oki.py":
            continue
        for nr, linia in enumerate(tekst.splitlines(), 1):
            kod = linia.split("#")[0]
            for st in STALE:
                if re.search(rf"(?<![\w.]){re.escape(st)}(?![\d_])", kod) and '"' not in kod and "'" not in kod:
                    poza.append(f"{p.name}:{nr}: {linia.strip()}")
    assert not poza, "stałe prawne poza oki.py:\n" + "\n".join(poza)
