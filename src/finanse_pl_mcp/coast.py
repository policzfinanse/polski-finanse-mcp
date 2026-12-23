"""Coast FIRE i Barista FIRE z ZUS i polskimi podatkami. Kwoty realne (po inflacji), stały zwrot realny.

Coast: tyle masz dziś, że bez nowych wpłat dojdziesz do kapitału na emeryturę. Barista: zarabiasz mniej niż wydajesz, portfel dopłaca różnicę,
a reszta i tak dorasta do tego samego kapitału.
"""
from __future__ import annotations

from . import oki
from .emerytura import miesieczna

KONTA = ("ike", "ikze", "oki", "zwykle")


def _renta(rok: float, r: float, mies: int) -> float:
    """Wartość dziś stałej kwoty rocznej wypłacanej co miesiąc, na początku miesiąca."""
    m = miesieczna(r)
    return rok / 12 * (mies if abs(m) < 1e-12 else (1 - (1 + m) ** -mies) / m * (1 + m))


def zwrot_na_koncie(r: float, konto: str) -> float:
    return (1 + r) * (1 - oki.STAWKA_2028_PRZY_NBP_3_75) - 1 if konto == "oki" else r


def narzut(konto: str, r: float, inflacja: float, lat: float) -> float:
    """Ile brutto trzeba wypłacić, żeby dostać 1 zł na rękę."""
    if konto == "ikze":
        return 1 / (1 - oki.IKZE_PODATEK_WYPLATY)
    if konto == "zwykle":
        return 1 / (1 - oki.BELKA * max(1 - ((1 + r) * (1 + inflacja)) ** -lat, 0.0))
    return 1.0


def policz(wiek: float, wiek_docelowy: float, wiek_zus: float, wydatki: float, zus: float, kapital: float, wplata: float, r: float, stopa: float,
           konto: str, inflacja: float, dochod_barista: float | None) -> dict:
    """Kwoty `wydatki`, `zus`, `dochod_barista` na miesiąc na rękę."""
    r = zwrot_na_koncie(r, konto)
    n = round(12 * (wiek_docelowy - wiek))
    most = max(round(12 * (wiek_zus - wiek_docelowy)), 0)
    f, m = narzut(konto, r, inflacja, n / 12), miesieczna(r)
    na_stale = 12 * max(wydatki - zus, 0.0) * f / stopa
    kapital_cel = na_stale * (1 + m) ** -most + (_renta(12 * wydatki * f, r, most) if most else 0.0)

    def coast(t):
        return kapital_cel * (1 + m) ** -(n - t)

    def barista(t):
        return coast(t) + _renta(12 * max(wydatki - dochod_barista, 0.0) * f, r, n - t)

    def kiedy(prog):
        v = kapital
        for t in range(n + 1):
            if v >= prog(t) - 1e-6:
                return {"za_miesiecy": t, "wiek": wiek + t / 12, "kapital_wtedy": v}
            v = v * (1 + m) + wplata
        return None
    k = kiedy(coast)
    d = {"kapital_na_emeryture": kapital_cel, "coast_dzis": coast(0), "masz_teraz": kapital, "brakuje_do_coast": max(coast(0) - kapital, 0.0),
         "coast_osiagniesz": k, "lat_bez_nowych_wplat": None if k is None else (n - k["za_miesiecy"]) / 12,
         "bez_nowych_wplat_od_dzis_na_emeryture": kapital * (1 + m) ** n, "zwrot_realny_po_podatku_oki": r, "brutto_na_1_zl_na_reke": f}
    if dochod_barista is not None:
        d["barista"] = {"dochod_mies": dochod_barista, "portfel_doplaca_mies": max(wydatki - dochod_barista, 0.0), "potrzeba_dzis": barista(0),
                        "osiagniesz": kiedy(barista)}
    return d
