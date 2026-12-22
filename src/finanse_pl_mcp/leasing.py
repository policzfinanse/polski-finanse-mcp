"""Auto osobowe w JDG: gotówka, kredyt albo leasing operacyjny przy limitach kosztów zależnych od CO2.

Przepisy (ustawa o PIT, Dz.U. 2026 poz. 592, tekst odczytany 22.12.2026): art. 23 ust. 1 pkt 4 (amortyzacja do 100 / 150 / 225 tys. zł),
pkt 47a i ust. 5c (ten sam limit dla kapitałowej części raty leasingu operacyjnego; odsetki poza limitem), ust. 5a (do wartości auta
wchodzi VAT, którego nie odliczasz), ust. 5e (elektryk 225 000 zł).
"""
from __future__ import annotations

from . import oki

NAPEDY = ("spalinowy", "hybryda", "elektryczny", "wodorowy")
FORMY = ("skala_12", "skala_32", "liniowy", "ryczalt")
MIES_AMORTYZACJI = 60   # samochód osobowy: 20% rocznie, liniowo


def limit(naped: str, co2: float | None) -> float:
    if naped in ("elektryczny", "wodorowy"):
        return oki.LIMIT_AUTA_ELEKTRYK
    return oki.LIMIT_AUTA_DO_50G if co2 is not None and co2 < oki.PROG_CO2 else oki.LIMIT_AUTA_OD_50G


def oszczednosc_na_zlotowce(forma: str) -> float:
    """Ile PIT-u i zdrowotnej mniej daje 1 zł kosztu (dochód powyżej minimum zdrowotnej)."""
    if forma == "ryczalt":
        return 0.0
    if forma == "liniowy":   # zdrowotna 4,9% sama też obniża dochód (do rocznego limitu)
        return oki.PIT_LINIOWY + oki.ZDROWOTNA_LINIOWY * (1 - oki.PIT_LINIOWY)
    return (oki.PIT_PROG_1 if forma == "skala_12" else oki.PIT_PROG_2) + oki.SKLADKA_ZDROWOTNA


def rata(kwota: float, r_mies: float, n: int, wykup: float = 0.0) -> float:
    """Równa rata płatna z dołu, po której zostaje do spłaty `wykup`."""
    if r_mies == 0:
        return (kwota - wykup) / n
    q = (1 + r_mies) ** n
    return (kwota * q - wykup) * r_mies / (q - 1)


def _wynik(przeplywy: list, koszty: list, tarcza: float, dysk: float) -> dict:
    """przeplywy i koszty: listy (miesiąc, kwota); oszczędność podatku liczona w miesiącu kosztu."""
    wydane = sum(k for _, k in przeplywy)
    koszt_pod = sum(k for _, k in koszty)
    pv = sum(k / (1 + dysk) ** m for m, k in przeplywy) - tarcza * sum(k / (1 + dysk) ** m for m, k in koszty)
    return {"wydatki_po_odliczeniu_vat": wydane, "koszt_podatkowy": koszt_pod, "oszczednosc_na_podatkach": tarcza * koszt_pod,
            "koszt_na_reke": wydane - tarcza * koszt_pod, "koszt_na_reke_wartosc_biezaca": pv}


def porownaj(cena_netto: float, limit_kwota: float, vat_odliczany: float, tarcza: float, miesiace: int, wplata_wlasna: float,
             stopa_leasingu: float, stopa_kredytu: float, wykup: float, stopa_alternatywna: float) -> dict:
    vat = oki.VAT * cena_netto
    vat_nieodl = 1 + oki.VAT * (1 - vat_odliczany)      # ile kosztuje 1 zł netto po odliczeniu VAT
    wartosc = cena_netto * vat_nieodl
    udzial = min(limit_kwota / wartosc, 1.0)
    dysk = (1 + stopa_alternatywna) ** (1 / 12) - 1
    amort = [(m, wartosc * udzial / MIES_AMORTYZACJI) for m in range(1, MIES_AMORTYZACJI + 1)]

    gotowka = _wynik([(0, cena_netto + vat), (1, -vat * vat_odliczany)], amort, tarcza, dysk)

    brutto, wklad = cena_netto + vat, wplata_wlasna * (cena_netto + vat)
    r, saldo = stopa_kredytu / 12, brutto - wklad
    rata_k, odsetki = rata(saldo, r, miesiace), []
    for m in range(1, miesiace + 1):
        odsetki.append((m, saldo * r))
        saldo -= rata_k - saldo * r
    kredyt = _wynik([(0, wklad), (1, -vat * vat_odliczany)] + [(m, rata_k) for m in range(1, miesiace + 1)], amort + odsetki, tarcza, dysk)

    r, wstepna = stopa_leasingu / 12, wplata_wlasna * cena_netto
    saldo, kwota_wykupu = cena_netto - wstepna, wykup * cena_netto
    rata_l = rata(saldo, r, miesiace, kwota_wykupu)
    plyw, koszty, kapital, ods = [(0, wstepna * vat_nieodl)], [(0, wstepna * vat_nieodl * udzial)], wstepna, 0.0
    for m in range(1, miesiace + 1):
        o = saldo * r
        k = rata_l - o
        saldo -= k
        kapital += k
        ods += o
        plyw.append((m, rata_l * vat_nieodl))
        koszty.append((m, (k * udzial + o) * vat_nieodl))
    plyw.append((miesiace, kwota_wykupu * (1 + oki.VAT)))   # wykup do majątku prywatnego: bez odliczenia VAT i bez kosztu
    leasing = _wynik(plyw, koszty, tarcza, dysk)
    return {"wartosc_do_limitu": wartosc, "limit": limit_kwota, "czesc_w_kosztach": udzial, "poza_kosztami": max(wartosc - limit_kwota, 0.0),
            "podatek_od_kwoty_poza_limitem": tarcza * max(wartosc - limit_kwota, 0.0),
            "gotowka": gotowka, "kredyt": {"wklad_wlasny": wklad, "rata": rata_k, "odsetki": sum(o for _, o in odsetki), **kredyt},
            "leasing": {"oplata_wstepna_netto": wstepna, "rata_netto": rata_l, "czesc_kapitalowa_netto": kapital, "odsetki_netto": ods,
                        "wykup_netto": kwota_wykupu, **leasing}}
