"""Mieszkanie na wynajem kontra ETF i obligacje EDO: te same pieniądze, miesiąc po miesiącu.

Właściciel płaci na starcie wkład, PCC, notariusza i remont, a co miesiąc ratę i koszty; dostaje czynsz bez pustostanów
minus ryczałt. Inwestor wpłaca w ETF (albo EDO) dokładnie to, co właściciel dopłaca z kieszeni. Gdy najem daje nadwyżkę,
właściciel sam inwestuje ją w to samo co inwestor. Na końcu właściciel sprzedaje mieszkanie i spłaca kredyt.
"""
from __future__ import annotations

from . import obligacje, oki
from .kredyt import rata_annuitetowa


def taksa_notarialna(cena: float) -> float:
    """Maksymalna taksa brutto (z VAT) od ceny; progi z § 3 rozporządzenia MS (Dz.U. 2024 poz. 1566)."""
    progi = ((3_000, 100, 0.0, 0), (10_000, 100, 0.03, 3_000), (30_000, 310, 0.02, 10_000), (60_000, 710, 0.01, 30_000),
             (1_000_000, 1_010, 0.004, 60_000), (2_000_000, 4_770, 0.002, 1_000_000))
    for gora, baza, proc, od in progi:
        if cena <= gora:
            netto = baza + proc * (cena - od)
            break
    else:
        netto = min(6_770 + 0.0025 * (cena - 2_000_000), 10_000)
    return netto * (1 + oki.VAT_NOTARIUSZ)


def ryczalt_najmu(przychod_rok: float) -> float:
    return (oki.RYCZALT_NAJEM_1 * min(przychod_rok, oki.PROG_NAJMU)
            + oki.RYCZALT_NAJEM_2 * max(przychod_rok - oki.PROG_NAJMU, 0.0))


def koszty_zakupu(cena: float, rynek: str, remont_start: float) -> dict:
    pcc = oki.PCC_MIESZKANIE * cena if rynek == "wtorny" else 0.0
    n = taksa_notarialna(cena)
    return {"pcc": pcc, "notariusz": n, "remont_na_start": remont_start * cena, "razem": pcc + n + remont_start * cena}


class _Portfel:
    """ETF: Belka raz na końcu. IKE: do rocznego limitu bez podatku, reszta na zwykłe konto. EDO: stopa z oferty, potem
    inflacja + marża, Belka co 10 lat przy wykupie."""

    def __init__(self, rodzaj: str, stopa: float, inflacja: float):
        self.rodzaj, self.stopa, self.inflacja = rodzaj, stopa, inflacja
        self.v = self.koszt = self.ike = self.w_roku = 0.0
        self.edo = obligacje.obligacja("EDO")

    def wplac(self, x: float):
        if self.rodzaj == "ike":
            d = min(x, max(oki.LIMIT_IKE_2027 - self.w_roku, 0.0))
            self.ike += d
            self.w_roku += d
            x -= d
        self.v += x
        self.koszt += x

    def rosnij(self, m: int):
        """m = numer miesiąca od 0."""
        s = obligacje.stopa_okresu(self.edo, (m // 12) % 10, self.inflacja) if self.rodzaj == "edo" else self.stopa
        g = (1 + s) ** (1 / 12)
        self.v *= g
        self.ike *= g
        if (m + 1) % 12 == 0:
            self.w_roku = 0.0
        if self.rodzaj == "edo" and (m + 1) % 120 == 0:
            self.v = self.koszt = self.netto()

    def netto(self) -> float:
        return self.ike + self.v - oki.BELKA * max(self.v - self.koszt, 0.0)


def symuluj(cena: float, czynsz: float, lata_lista: list, wklad: float, stopa_kredytu: float, okres_lat: int, rynek: str,
            remont_start: float, remont_co_5: float, koszty: float, pustostan: float, wzrost_cen: float,
            wzrost_czynszu: float, inflacja: float, stopa_etf: float, konto: str, sprzedaz: float,
            rodzaje=("etf", "edo")) -> dict:
    zak = koszty_zakupu(cena, rynek, remont_start)
    start = cena * wklad + zak["razem"]
    n_kr = okres_lat * 12
    saldo = cena * (1 - wklad)
    rata = rata_annuitetowa(saldo, stopa_kredytu, n_kr)
    pary = {r: (_Portfel("ike" if r == "etf" and konto == "ike" else r, stopa_etf, inflacja),
                _Portfel("ike" if r == "etf" and konto == "ike" else r, stopa_etf, inflacja)) for r in rodzaje}
    for inw, _ in pary.values():
        inw.wplac(start)
    g_cen = (1 + wzrost_cen) ** (1 / 12)
    wartosc, cz = cena, czynsz
    doplaty = suma_podatku = suma_odsetek = 0.0
    wynik, pierwszy, przeplywy, konce_lat = {}, {}, [], []
    for m in range(max(lata_lista) * 12):
        if m % 12 == 0:
            if m:
                cz *= 1 + wzrost_czynszu
            przychod = cz * (12 - pustostan)
            podatek = ryczalt_najmu(przychod)
            suma_podatku += podatek
        rata_m = 0.0
        if saldo > 1e-9:
            ods = saldo * stopa_kredytu / 12
            splata = min(rata - ods, saldo)
            rata_m = ods + splata
            saldo -= splata
            suma_odsetek += ods
        utrzymanie = wartosc * koszty / 12
        remont = wartosc * remont_co_5 if m and m % 60 == 0 else 0.0
        cf = (przychod - podatek) / 12 - utrzymanie - remont - rata_m
        if m == 0:
            pierwszy = {"czynsz_po_pustostanie": przychod, "ryczalt": podatek, "koszty_utrzymania": cena * koszty,
                        "dochod_netto": przychod - podatek - cena * koszty, "rata_kredytu_mies": rata if wklad < 1 else 0.0,
                        "na_plus_minus_mies": cf}
        doplaty += max(-cf, 0.0)
        przeplywy.append(cf)
        for inw, wla in pary.values():
            (inw if cf < 0 else wla).wplac(abs(cf))
            inw.rosnij(m)
            wla.rosnij(m)
        wartosc *= g_cen
        if (m + 1) % 12 == 0:
            konce_lat.append((wartosc, saldo))
        if (m + 1) % 12 == 0 and (m + 1) // 12 in lata_lista:
            n = (m + 1) // 12
            koszt_sp = wartosc * sprzedaz
            # zakup na początku 2027 r.: 5 lat liczy się od końca roku zakupu, więc bez PIT od początku 7. roku
            pit = oki.PIT_LINIOWY * max(wartosc - koszt_sp - cena - zak["razem"], 0.0) if n < 6 else 0.0
            z_mieszkania = wartosc - koszt_sp - pit - saldo
            por = {}
            for r, (inw, wla) in pary.items():
                por[r] = {"wlasciciel": z_mieszkania + wla.netto(), "inwestor": inw.netto(),
                          "roznica_najem_minus": z_mieszkania + wla.netto() - inw.netto()}
            wynik[n] = {"wartosc_mieszkania": wartosc, "saldo_kredytu": saldo, "koszt_sprzedazy": koszt_sp,
                        "podatek_od_sprzedazy": pit, "wlozone_z_kieszeni": start + doplaty, "ryczalt_razem": suma_podatku,
                        "odsetki_kredytu_razem": suma_odsetek, "porownanie": por}
    return {"koszty_zakupu": zak, "start": start, "rata": rata, "pierwszy_rok": pierwszy, "horyzonty": wynik, "przeplywy": przeplywy, "konce_lat": konce_lat}


def czynsz_rownowagi(lata: int, cena: float, **kw) -> float | None:
    """Czynsz startowy, przy którym najem i ETF dają po `lata` latach tyle samo (bisekcja do ok. 0,01 zł)."""
    def roznica(cz):
        s = symuluj(cena, cz, [lata], rodzaje=("etf",), **kw)
        return s["horyzonty"][lata]["porownanie"]["etf"]["roznica_najem_minus"]
    lo, hi = 0.0, cena * 0.05
    if roznica(lo) > 0:
        return 0.0
    if roznica(hi) < 0:
        return None
    while hi - lo > 0.01:
        s = (lo + hi) / 2
        if s in (lo, hi):
            break
        if roznica(s) > 0:
            hi = s
        else:
            lo = s
    return (lo + hi) / 2
