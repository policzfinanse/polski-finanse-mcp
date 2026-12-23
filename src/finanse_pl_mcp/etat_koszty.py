"""v1.4: 4/5 etatu (ile kosztuje wolny piątek) oraz opłata TFI vs ETF i Acc vs Dist.

Port 1:1 z modułów projektu policzfinanse.pl:
- b06_cztery_piate.py (badanie 6, 18.12.2026): netto rocznie ze składkami 13,71%, zdrowotną 9%, KUP 3 000 zł, PIT
  12% / 32% (próg 120 000 zł), kwota zmniejszająca 3 600 zł; emerytura ZUS = 19,52% utraconego brutto, waloryzowane
  realnie, przez dalsze trwanie życia GUS; różnica netto inwestowana co miesiąc (wpłata z góry); „finansowy piątek”
  = kapitał, który przy wypłacie 4% rocznie oddaje różnicę netto. Składka emerytalna i rentowa do limitu
  30-krotności z 2027 r. (od v6.0.1, zlecenie 447),
- podatki_i_koszty_etf.py: stopy efektywne roczne, wpłaty na początku miesiąca, wzrost (1+r)^(1/12),
  TER co miesiąc × (1 − TER)^(1/12); Dist raz w roku wypłaca D = V·d/(1+d), po Belce reinwestuje (koszt nabycia rośnie),
  Acc płaci Belkę dopiero przy sprzedaży.
"""
from __future__ import annotations

from .oki import (BELKA, KUP_ETAT_ROK, KWOTA_ZMNIEJSZAJACA, PIT_PROG_1, PIT_PROG_2, PIT_PROG_KWOTA,
                  LIMIT_30_KROTNOSCI_2027, SKLADKA_EMERYTALNA, SKLADKA_ZDROWOTNA, SKLADKI_PRACOWNIKA, TRWANIE_ZYCIA_65)
from .zycie import fv_wplat


def netto_roczne(brutto_rok: float) -> float:
    ponad = max(brutto_rok - LIMIT_30_KROTNOSCI_2027, 0.0)      # od tej części zostaje sama chorobowa 2,45%
    spol = SKLADKI_PRACOWNIKA * brutto_rok - (0.0976 + 0.015) * ponad
    zdr = SKLADKA_ZDROWOTNA * (brutto_rok - spol)
    doch = max(brutto_rok - spol - KUP_ETAT_ROK, 0.0)
    pit = max(PIT_PROG_1 * min(doch, PIT_PROG_KWOTA) + PIT_PROG_2 * max(doch - PIT_PROG_KWOTA, 0.0)
              - KWOTA_ZMNIEJSZAJACA, 0.0)
    return brutto_rok - spol - zdr - pit


def utrata_emerytury(brutto_mies: float, lata: int, waloryzacja: float, trwanie: float, etat: float) -> float:
    pelny, czesc = (min(12 * brutto_mies * e, LIMIT_30_KROTNOSCI_2027) for e in (1, etat))
    skl_rok = SKLADKA_EMERYTALNA * (pelny - czesc)
    return sum(skl_rok * (1 + waloryzacja) ** (lata - k - 0.5) for k in range(lata)) / trwanie


def cztery_piate(brutto_mies: float, lata: int = 20, r_real: float = 0.0538, etat: float = 0.8, swr: float = 0.04,
                 trwanie: float = TRWANIE_ZYCIA_65) -> dict:
    n5 = netto_roczne(brutto_mies * 12)
    n4 = netto_roczne(brutto_mies * 12 * etat)
    roznica = (n5 - n4) / 12
    kapital = roznica * 12 / swr
    lat_do = None
    for m in range(1, 80 * 12 + 1):
        if fv_wplat(roznica, r_real, m) >= kapital:
            lat_do = m / 12
            break
    return {"netto_mies_pelny": n5 / 12, "netto_mies_czesc": n4 / 12, "roznica_netto_mies": roznica,
            "udzial_roznicy": roznica / (n5 / 12), "koszt_jednego_dnia": roznica * 12 / 52,
            "etf_po_latach": fv_wplat(roznica, r_real, lata * 12),
            "emerytura_mniej_mies": {"waloryzacja_0": utrata_emerytury(brutto_mies, lata, 0.0, trwanie, etat),
                                     "waloryzacja_2": utrata_emerytury(brutto_mies, lata, 0.02, trwanie, etat)},
            "kapital_finansowego_piatku": kapital, "lat_odkladania_do_kapitalu": lat_do}


def portfel_z_ter(wplata: float, lata: int, stopa: float, ter: float) -> dict:
    g = (1 + stopa) ** (1 / 12)
    f = (1 - ter) ** (1 / 12)
    v = oplaty = 0.0
    for _ in range(lata * 12):
        v = (v + wplata) * g
        oplaty += v * (1 - f)
        v *= f
    return {"wartosc": v, "pobrane_oplaty": oplaty, "wplacone": wplata * lata * 12}


def acc_vs_dist(wplata: float, lata: int, laczny: float, dywidenda: float) -> dict:
    g = (1 + laczny) ** (1 / 12)
    acc = dist = baza = wpl = pod_dyw = 0.0
    for m in range(1, lata * 12 + 1):
        acc = (acc + wplata) * g
        dist = (dist + wplata) * g
        baza += wplata
        wpl += wplata
        if m % 12 == 0:
            dyw = dist * dywidenda / (1 + dywidenda)
            pod = BELKA * dyw
            pod_dyw += pod
            dist -= pod
            baza += dyw - pod
    acc_po = acc - BELKA * max(acc - wpl, 0.0)
    dist_po = dist - BELKA * max(dist - baza, 0.0)
    return {"acc_po_belce": acc_po, "dist_po_belce": dist_po, "przewaga_acc": acc_po - dist_po,
            "belka_od_dywidend_po_drodze": pod_dyw, "wplacone": wpl}
