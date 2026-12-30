"""Wzorce do 50 pytań policzone osobno, wprost z przepisów.

Ten plik celowo nie importuje `finanse_pl_mcp`: stałe są przepisane z aktów, a rachunek idzie na ułamkach dziesiętnych.
Dzięki temu błąd w serwerze nie powtórzy się we wzorcu.

    python evals/wzorce_niezalezne.py            # sprawdza, czy golden_50_polska_2027.json ma te same liczby
    python evals/wzorce_niezalezne.py --zapisz   # wpisuje policzone wzorce do pliku z pytaniami
"""
from __future__ import annotations

import json
import sys
from decimal import ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP, Decimal as D, getcontext
from pathlib import Path

getcontext().prec = 40
PLIK = Path(__file__).with_name("golden_50_polska_2027.json")

# ---------------------------------------------------------------- stałe z aktów
SREDNIA = D(10033)                              # prognozowane przeciętne wynagrodzenie 2027: limit 300 990 zł / 30, M.P. 2026 poz. 1098
OKI_25, OKI_100, OKI_STAWKA = D(25000), D(100000), D("0.0085")   # Dz.U. 2026 poz. 1098, art. 26 i art. 43
BELKA = D("0.19")                               # ustawa o PIT, art. 30a ust. 1
PROG, KWOTA_ZMN = D(120000), D(3600)            # ustawa o PIT, art. 27 ust. 1
KUP = D(3000)                                   # ustawa o PIT, art. 22 ust. 2 pkt 1
ZUS_PRACOWNIK = D("0.0976") + D("0.015") + D("0.0245")           # emerytalna, rentowa, chorobowa
ZUS_FIRMA = D("0.0976") + D("0.065") + D("0.0167") + D("0.0245") + D("0.001")   # emerytalna, rentowa, wypadkowa, FP, FGŚP
ZUS_JDG = D("0.1952") + D("0.08") + D("0.0245") + D("0.0167") + D("0.0245")     # podstawa: 60% średniej
ZDROWOTNA = D("0.09")


def gr(x):
    return x.quantize(D("0.01"), ROUND_HALF_UP)


def gr_gora(x):
    """Ordynacja podatkowa, art. 63 § 1a: podatek od odsetek w górę do pełnego grosza."""
    return x.quantize(D("0.01"), ROUND_CEILING)


def zl(x):
    """Ordynacja podatkowa, art. 63 § 1: do pełnych złotych, 50 groszy w górę."""
    return x.quantize(D(1), ROUND_HALF_UP)


# ---------------------------------------------------------------- OKI
def oki(oszcz=0, inw=0, bez=0, stawka=OKI_STAWKA):
    oszcz, inw, bez = D(oszcz), D(inw), D(bez)
    a = min(oszcz, OKI_25)
    b = min(inw, OKI_100 - a)
    return zl(zl(oszcz - a + inw - b + bez) * stawka)


def stawka_oki_2028(stopa_proc):
    """art. 25 ust. 1: 19% stopy referencyjnej, w dół do 0,01 pp, co najmniej 0,1%."""
    return max((D(stopa_proc) * D("0.19")).quantize(D("0.01"), ROUND_FLOOR), D("0.1")) / 100


def oki_kontra_belka():
    """100 000 zł, 4% w roku, ETF zagraniczny. Średnia wartość przy równym wzroście to K·r / ln(1 + r)."""
    k, r = D(100000), D("0.04")
    na_oki = k * (1 + r) - k * r / (1 + r).ln() * OKI_STAWKA
    return gr(na_oki - (k + k * r * (1 - BELKA)))


# ---------------------------------------------------------------- PIT, IKE, IKZE, PPK
def skala(dochod):
    d = zl(D(dochod))
    p = d * D("0.12") - KWOTA_ZMN if d <= PROG else PROG * D("0.12") - KWOTA_ZMN + (d - PROG) * D("0.32")
    return zl(max(p, D(0)))


IKE, IKZE, IKZE_JDG = 3 * SREDNIA, D("1.2") * SREDNIA, D("1.8") * SREDNIA


def ulga(dochod):
    return skala(dochod) - skala(D(dochod) - IKZE)


def ppk_zwrot(ja, ja_wplaty, firma, firma_wplaty):
    """ustawa o PPK, art. 105: 30% części firmy do ZUS, dopłaty państwa wracają, 19% od zysku."""
    zysk = D(ja) - ja_wplaty + D("0.7") * (D(firma) - firma_wplaty)
    return gr(D(ja) + D("0.7") * D(firma) - zl(zl(zysk) * BELKA))


# ---------------------------------------------------------------- kredyt
def rata(kwota, proc, n):
    i = D(proc) / 1200
    return D(kwota) * i / (1 - (1 + i) ** -n)


def spis(kwota, proc, n, r):
    """suma odsetek i liczba rat przy stałej racie r"""
    s, i, ods, k = D(kwota), D(proc) / 1200, D(0), 0
    while s > D("0.005") and k < n:
        o = s * i
        s -= min(r - o, s)
        ods, k = ods + o, k + 1
    return ods, k


R400 = rata(400000, 7, 300)
ODS400 = R400 * 300 - 400000


def zwrot_refinansowania(koszty):
    roznica = rata(400000, "7.5", 240) - rata(400000, "6.2", 240)
    return (D(koszty) / roznica).to_integral_value(ROUND_CEILING)


# 0,25% za 3 miesiące ubezpieczenia pomostowego (1 pp rocznie), opłaty 300 zł, PCC 19 zł, wycena 700 zł
KOSZTY_BANKU = D(400000) * D("0.01") * 3 / 12 + 300 + 19 + 700


def rrso(dostajesz, r, n):
    a, b = D(0), D(1)
    for _ in range(100):
        m = (a + b) / 2
        a, b = (m, b) if sum(D(r) / (1 + m) ** k for k in range(1, n + 1)) > dostajesz else (a, m)
    return ((1 + a) ** 12 - 1) * 100


# ---------------------------------------------------------------- obligacje: 100 sztuk po 100 zł
def kapitalizacja(stopy, czesc=D(1), oplata=0):
    w = D(100)
    for s in stopy[:-1]:
        w *= 1 + D(s) / 100
    ods = gr(w * (1 + D(stopy[-1]) * czesc / 100) - 100)
    dochod = 100 * (ods - min(D(oplata), ods))
    return 10000 + dochod - gr_gora(dochod * BELKA)


def lokata(kwota, proc, miesiecy):
    ods = gr(D(kwota) * D(proc) / 100 * miesiecy / 12)
    return D(kwota) + ods - gr_gora(ods * BELKA)


# ---------------------------------------------------------------- praca, firma, giełda
def etat_rok(brutto_mies):
    b = 12 * D(brutto_mies)
    spol = gr(D(brutto_mies) * ZUS_PRACOWNIK) * 12
    zdr = gr((D(brutto_mies) - spol / 12) * ZDROWOTNA) * 12
    return b - spol - zdr - skala(b - spol - KUP)


def skala_ciagla(dochod):
    return D(dochod) * D("0.12") - KWOTA_ZMN if dochod <= PROG else D(10800) + (dochod - PROG) * D("0.32")


def b2b_minus_etat():
    """Etat 12 000 zł brutto i faktura równa kosztowi pracodawcy. Etat: 5 dni choroby za 80%. JDG na skali: 31 z 251 dni bez faktury."""
    b = D(12000) * 12 * (1 - D("0.2") * 5 / 251)
    s = b * ZUS_PRACOWNIK
    etat = b - s - (b - s) * ZDROWOTNA - skala_ciagla(b - s - KUP)
    p = D(12000) * (1 + ZUS_FIRMA) * 12 * (1 - D(31) / 251)
    d = p - D("0.6") * SREDNIA * ZUS_JDG * 12
    return gr(d - d * ZDROWOTNA - skala_ciagla(d) - etat)


WZORCE = {
    "OKI-01": lambda: oki(inw=120000),
    "OKI-02": lambda: oki(oszcz=100000),
    "OKI-03": lambda: oki(oszcz=40000, inw=90000),
    "OKI-04": lambda: oki(bez=50000),
    "OKI-05": lambda: oki(bez=(D(200000) * 181 + D(150000) * 184) / 365),
    "OKI-06": lambda: "bez zwolnienia",
    "OKI-07": lambda: oki(inw=D(200000) * 183 / 365),
    "OKI-08": lambda: OKI_STAWKA / BELKA * 100,
    "OKI-09": lambda: oki(bez=90000, stawka=stawka_oki_2028("3.75")),
    "OKI-10": oki_kontra_belka,
    "EMR-01": lambda: IKE + IKZE,
    "EMR-02": lambda: IKZE_JDG,
    "EMR-03": lambda: ulga(90000),
    "EMR-04": lambda: ulga(125000),
    "EMR-05": lambda: ulga(180000),
    "EMR-06": lambda: zl(D(200000) * BELKA) - zl(zl(200000 - IKZE_JDG) * BELKA),
    "EMR-07": lambda: 50000 - zl(D(50000 - 40000) * BELKA),
    "EMR-08": lambda: skala(130000) - skala(100000),
    "EMR-09": lambda: ppk_zwrot(10000, 8000, 7500, 6000),
    "EMR-10": lambda: D(8000) * D("0.02") + D(8000) * D("0.015") * D("0.12"),
    "KRE-01": lambda: gr(ODS400 - spis(350000, 7, 300, R400)[0]),
    "KRE-02": lambda: gr(ODS400 - (rata(350000, 7, 300) * 300 - 350000)),
    "KRE-03": lambda: D(300 - spis(350000, 7, 300, R400)[1]),
    "KRE-04": lambda: min(D(50000) * D("0.03"), D(50000) * D("0.07")),
    "KRE-05": lambda: min(D(50000) * D("0.03"), D(50000) * D("0.02")),
    "KRE-06": lambda: D(0),
    "KRE-07": lambda: zwrot_refinansowania(KOSZTY_BANKU + min(D(400000) * D("0.03"), D(400000) * D("0.075"))),
    "KRE-08": lambda: zwrot_refinansowania(KOSZTY_BANKU),
    "KRE-09": lambda: gr(300 * (1 - (1 + D("8.5") / 1200) ** -300) / (D("8.5") / 1200)),
    "KRE-10": lambda: rrso(D(2850), 300, 10),
    "OBL-01": lambda: kapitalizacja(["4.4"] * 3),
    "OBL-02": lambda: kapitalizacja(["5.35"], oplata=3),
    "OBL-03": lambda: 10000 + D(475) - gr_gora(D(475) * BELKA) - 100 * D(2),
    "OBL-04": lambda: kapitalizacja(["5.35"], D(3) / 12, 3),
    "OBL-05": lambda: kapitalizacja(["4.4"], D(6) / 12, 1),
    "OBL-06": lambda: 100 * gr(D("3.75") / 12) - gr_gora(100 * gr(D("3.75") / 12) * BELKA),
    "OBL-07": lambda: kapitalizacja(["5.35", 5, 5, 5], oplata=3),
    "OBL-08": lambda: kapitalizacja(["4.4"] * 3) - kapitalizacja(["5.35", 3, 3], oplata=3),
    "OBL-09": lambda: lokata(10000, 5, 3),
    "OBL-10": lambda: 10000 + D(49) - gr_gora(D(49) * BELKA),   # list emisyjny OTS: wykup 100,49 zł za sztukę
    "PRA-01": lambda: gr(D(10000) * (1 + ZUS_FIRMA)),
    "PRA-02": lambda: etat_rok(10000),
    "PRA-03": b2b_minus_etat,
    "PRA-04": lambda: gr((D(30000) * 12 - 30 * SREDNIA) * (D("0.0976") + D("0.015"))),
    "PRA-05": lambda: skala(130000),
    "PRA-06": lambda: zl(D(10 * 140 - 10 * 100) * BELKA),
    "PRA-07": lambda: zl(D(12000 - 10000) * BELKA),
    "PRA-08": lambda: D(400) - D(400) * D("0.30") - (D(400) * BELKA - D(400) * D("0.15")),
    "PRA-09": lambda: D(425) * (D("0.26375") - D("0.15")),
    "PRA-10": lambda: zl(D(4000) * BELKA - D(4000) * D("0.15")),
}


def wzorzec(nr: str):
    w = WZORCE[nr]()
    return w if isinstance(w, str) else float(w.quantize(D("0.0001"), ROUND_HALF_UP))


def main() -> int:
    d = json.loads(PLIK.read_text(encoding="utf-8"))
    rozne = [(p["id"], p.get("wzorzec"), wzorzec(p["id"])) for p in d["pytania"] if p.get("wzorzec") != wzorzec(p["id"])]
    if "--zapisz" in sys.argv:
        for p in d["pytania"]:
            p["wzorzec"] = wzorzec(p["id"])
        PLIK.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"Zapisane: {len(rozne)} zmian")
        return 0
    for nr, bylo, jest in rozne:
        print(f"{nr}: w pliku {bylo}, z rachunku {jest}")
    print(f"{len(d['pytania']) - len(rozne)}/{len(d['pytania'])} wzorców zgodnych z rachunkiem z przepisów")
    return 1 if rozne else 0


if __name__ == "__main__":
    sys.exit(main())
