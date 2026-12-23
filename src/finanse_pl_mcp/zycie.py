"""Trzy życiowe rachunki v1.2: 800+ do 18 lat, koszt czekania ze startem, nowe vs używane auto.

Port 1:1 z modułów badań PLN 2027 (projekt policzfinanse.pl, 18.12.2026):
- b08_800plus.py (wariant „od dziś”): każda wpłata to transza obligacji; ROD odnawiane co 12 lat, ROS co 6 lat,
  Belka przy każdym wykupie, na koniec przedterminowy wykup (odsetki liniowo w bieżącym roku, opłata od 100 zł
  najwyżej do wysokości odsetek, Belka); ETF: wpłata na początku miesiąca, Belka na koniec,
- b10_zwloka.py: wpłaty na początku miesiąca, stała stopa realna; potrzebna wpłata = cel / FV(krótszy okres),
- b07_samochod.py: TCO = utrata wartości + eksploatacja; kupujący tańsze inwestuje różnicę ceny dziś i różnicę
  kosztów co rok (na początku roku), ujemna różnica pomniejsza portfel.
Parametry obligacji z oferty MF (dane/obligacje_mf_2026_12.json). Biblioteka standardowa.
"""
from __future__ import annotations

from . import obligacje
from .oki import BELKA

# PORTFELE: realna (po CPI GUS) średnia geometryczna portfela 80% S&P 500 w PLN + 20% EDO, 2002–2025, coroczny
# rebalancing, bez podatków (animacje/tools/symulacje/portfele_pln.py, dane pobrane 17.12.2026). Przeszłość, nie prognoza.
ZWROT_REALNY_80_20 = 0.053801778344719775
ZRODLO_80_20 = ("Realna średnia geometryczna portfela 80/20 (80% S&P 500 w PLN = Damodaran × kurs NBP, 20% EDO "
                "przybliżone jako CPI(r−1) + 2 pp), 2002–2025, coroczny rebalancing, bez podatków: 5,38% rocznie "
                "(portfele_pln.py, dane pobrane 17.12.2026); przeszłość, nie prognoza")
ZRODLO_800 = ("Świadczenie wychowawcze 800 zł miesięcznie do 18. r.ż. (ustawa o pomocy państwa w wychowywaniu dzieci, "
              "Dz.U. 2026 poz. 508, art. 5 ust. 1, https://api.sejm.gov.pl/eli/acts/DU/2026/508/text.pdf; odczyt 23.12.2026); ROD/ROS tylko dla beneficjentów 800+")
CENA_PB95 = 5.82
ZRODLO_PALIWO = ("Komisja Europejska, Weekly Oil Bulletin: średnia cena Pb95 w Polsce 14.12.2026: 5,82 zł/l (odczyt 22.12.2026), "
                 "https://energy.ec.europa.eu/data-and-analysis/weekly-oil-bulletin_en; liczby aut "
                 "podaje użytkownik")


# ================================================================ 800+ do 18 lat
def _rodzinna(kod: str) -> dict:
    o = obligacje.obligacja(kod)
    return {"lat": o["miesiecy"] // 12, "pierwsza": o["pierwsza"], "marza": o["marza"],
            "oplata": o["oplata"] / obligacje.NOMINAL}


def transze_obligacji(kod: str, wplata: float, miesiecy: int, inflacja: float, transz: int | None = None) -> float:
    """Wartość na koniec `miesiecy` po przedterminowym wykupie reszty i Belce (b08_800plus.obligacje).
    transz: ile pierwszych miesięcy kupuje się obligacje (domyślnie każdy)."""
    p = _rodzinna(kod)
    okres = p["lat"] * 12

    def stopa(k):
        return p["pierwsza"] if k == 0 else max(inflacja, 0.0) + p["marza"]

    suma = 0.0
    for m0 in range(miesiecy if transz is None else transz):
        kapital = v = wplata
        m, k, start = m0, 0, m0
        while True:
            koniec = m + 12
            if koniec > miesiecy:
                odsetki = v * stopa(k) * (miesiecy - m) / 12 + (v - kapital)
                oplata = min(p["oplata"] * kapital, odsetki) if odsetki > 0 else 0.0
                net = odsetki - oplata
                suma += kapital + net - BELKA * max(net, 0.0)
                break
            v *= 1 + stopa(k)
            m, k = koniec, k + 1
            if m - start >= okres:
                odsetki = v - kapital
                v = kapital + odsetki - BELKA * max(odsetki, 0.0)
                kapital, start, k = v, m, 0
                if m == miesiecy:
                    suma += v
                    break
    return suma


def etf_wplaty(wplata: float, miesiecy: int, r_nom: float, belka: bool = True) -> float:
    v = wpl = 0.0
    for _ in range(miesiecy):
        v += wplata
        wpl += wplata
        v *= (1 + r_nom) ** (1 / 12)
    return v - (BELKA * max(v - wpl, 0.0) if belka else 0.0)


def osiemset_plus(wplata: float = 800.0, lat: int = 18, inflacja: float = 0.025,
                  zwrot_realny_etf: float = ZWROT_REALNY_80_20, ike: bool = False) -> dict:
    n = lat * 12
    r_nom = (1 + zwrot_realny_etf) * (1 + inflacja) - 1
    nom = {"konto_0": wplata * n, "ROD": transze_obligacji("ROD", wplata, n, inflacja),
           "ROS": transze_obligacji("ROS", wplata, n, inflacja), "ETF_80_20": etf_wplaty(wplata, n, r_nom, not ike)}
    deflator = (1 + inflacja) ** (n / 12)
    wpl_ceny = sum(wplata * (1 + inflacja) ** ((n - m) / 12) for m in range(n))
    return {"wplacono": wplata * n, "miesiecy": n, "r_nom_etf": r_nom, "nominalnie": nom,
            "po_uwzglednieniu_inflacji": {k: v / deflator for k, v in nom.items()},
            "wplaty_w_cenach_koncowych": wpl_ceny, "realnie_vs_wplaty": {k: v / wpl_ceny - 1 for k, v in nom.items()}}


# ================================================================ koszt czekania
def fv_wplat(wplata: float, r_roczna: float, miesiecy: int) -> float:
    """Wartość przyszła wpłat na początku każdego miesiąca, stopa miesięczna (1 + r)^(1/12) − 1."""
    i = (1 + r_roczna) ** (1 / 12) - 1
    if abs(i) < 1e-15:
        return wplata * miesiecy
    return wplata * ((1 + i) ** miesiecy - 1) / i * (1 + i)


def koszt_czekania(wiek: int, zwloka: int, r: float, wplata: float = 1000.0, wiek_docelowy: int = 60) -> dict:
    n = (wiek_docelowy - wiek) * 12
    n_z = (wiek_docelowy - wiek - zwloka) * 12
    if n_z <= 0:
        raise ValueError("zwłoka nie może sięgać wieku docelowego")
    cel = fv_wplat(wplata, r, n)
    potrzebna = cel / fv_wplat(1.0, r, n_z)
    return {"cel_kapital": cel, "potrzebna_wplata": potrzebna, "wzrost_wplaty": potrzebna / wplata - 1,
            "strata_przy_tej_samej_wplacie": cel - fv_wplat(wplata, r, n_z),
            "wplacone_bez_zwloki": wplata * n, "wplacone_ze_zwloka": potrzebna * n_z}


# ================================================================ auto: nowe vs używane
def wartosc_auta(cena: float, spadek_1: float, spadek: float, lat: int) -> float:
    v = cena
    for k in range(lat):
        v *= 1 - (spadek_1 if k == 0 else spadek)
    return v


def koszt_roczny_auta(a: dict, paliwo: float, km: float) -> float:
    return km / 100 * a["spalanie"] * paliwo + a["ubezp"] + a["serwis"]


def tco_auta(a: dict, lat: int, paliwo: float, km: float) -> dict:
    koncowa = wartosc_auta(a["cena"], a["spadek_1"], a["spadek"], lat)
    eks = koszt_roczny_auta(a, paliwo, km) * lat
    utrata = a["cena"] - koncowa
    return {"cena": a["cena"], "utrata_wartosci": utrata, "eksploatacja": eks, "koszt_roczny": eks / lat,
            "razem": utrata + eks, "na_miesiac": (utrata + eks) / (lat * 12), "wartosc_koncowa": koncowa}


def przewaga_tanszego(drozsze: dict, tansze: dict, r: float, lat: int, paliwo: float, km: float) -> dict:
    v = drozsze["cena"] - tansze["cena"]
    roczna = koszt_roczny_auta(drozsze, paliwo, km) - koszt_roczny_auta(tansze, paliwo, km)
    wplacone = v + roczna * lat
    for _ in range(lat):
        v = (v + roczna) * (1 + r) if v + roczna > 0 else (v + roczna)
    m_t = v + wartosc_auta(tansze["cena"], tansze["spadek_1"], tansze["spadek"], lat)
    m_d = wartosc_auta(drozsze["cena"], drozsze["spadek_1"], drozsze["spadek"], lat)
    return {"portfel": v, "wplacone": wplacone, "majatek_tanszy": m_t, "majatek_drozszy": m_d,
            "roznica": m_t - m_d, "roznica_kosztow_roczna": roczna}
