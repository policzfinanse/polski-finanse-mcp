"""Rejestry publiczne: rozkład wynagrodzeń i 380 powiatów (GUS), oprocentowanie nowych umów w bankach (NBP)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from .mieszkania import normalizuj

D = json.loads((Path(__file__).with_name("dane") / "rejestry_gus_nbp_2026.json").read_text(encoding="utf-8"))
ZAROBKI, BANKI = D["zarobki"], [dict(zip(D["banki"]["kolumny"], w)) for w in D["banki"]["wiersze"]]
POWIATY = [dict(zip(D["powiaty"]["kolumny"], w)) for w in D["powiaty"]["wiersze"]]
OKRESY = D["powiaty"]["okresy"]
MIESIACE = [m["miesiac"] for m in BANKI]
MEDIANA, D9 = ZAROBKI["decyle"][4], ZAROBKI["decyle"][8]
WIEK = {"do_24": "24 lata i mniej", "25-34": "25-34", "35-44": "35-44", "45-54": "45-54", "55-64": "55-64", "65_i_wiecej": "65 lat i więcej"}


# ---------------------------------------------------------------- zarobki
def _krzywa(x: list, y: list):
    """Gładka krzywa przez punkty, która nigdy nie cofa się między nimi (F. Fritsch, R. Carlson 1980; wariant PCHIP)."""
    n = len(x)
    h = [b - a for a, b in zip(x, x[1:])]
    s = [(b - a) / k for a, b, k in zip(y, y[1:], h)]

    def koniec(h0, h1, s0, s1):
        m = ((2 * h0 + h1) * s0 - h0 * s1) / (h0 + h1)
        return min(max(m, 0.0), 3 * s0)          # wszystkie odcinki rosną, więc s0 > 0
    m = [koniec(h[0], h[1], s[0], s[1])]
    for i in range(1, n - 1):
        a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        m.append((a + b) / (a / s[i - 1] + b / s[i]))
    m.append(koniec(h[-1], h[-2], s[-1], s[-2]))

    def f(v: float) -> float:
        i = max(j for j in range(n - 1) if x[j] <= v)
        t = (v - x[i]) / h[i]
        c = 3 * s[i] - 2 * m[i] - m[i + 1]
        return y[i] + h[i] * t * (m[i] + t * (c + t * (m[i] + m[i + 1] - 2 * s[i])))
    return f


_CZESC = _krzywa(ZAROBKI["decyle"], [ZAROBKI["minimalna_lub_mniej_proc"] / 100, *(i / 10 for i in range(2, 10))])


def miejsce(brutto: float) -> tuple:
    """(część zatrudnionych z niższą pensją, gdzie). Do płacy minimalnej i od dziewiątego progu GUS podaje tylko granicę."""
    if brutto <= ZAROBKI["minimalna"]:
        return ZAROBKI["minimalna_lub_mniej_proc"] / 100, "minimalna"
    return (0.9, "gora") if brutto >= D9 else (_CZESC(brutto), "srodek")


# ---------------------------------------------------------------- powiaty
_MIASTA = {p["teryt"] for p in POWIATY if not p["nazwa"].startswith("powiat ")}


def _krotko(p: dict) -> str:
    return normalizuj(p["nazwa"].removeprefix("powiat "))


def pelna_nazwa(p: dict) -> str:
    return f"{p['nazwa']} ({p['wojewodztwo']})"


def szukaj(tekst: str) -> list:
    """Powiaty pasujące do nazwy, kodu TERYT albo nazwy z województwem w nawiasie. Kilka = nazwa się powtarza."""
    t = tekst.strip()
    if re.fullmatch(r"\d{4}", t):
        return [p for p in POWIATY if p["teryt"] == t]
    czesci = re.fullmatch(r"(.*?)(?:\((.*)\))?", t)
    q, woj = normalizuj(czesci[1]), normalizuj(czesci[2] or "")
    ziemski, q = q.startswith("powiat "), q.removeprefix("powiat ")
    kand = [p for p in POWIATY if not (woj and normalizuj(p["wojewodztwo"]) != woj) and not (ziemski and p["teryt"] in _MIASTA)]
    return [p for p in kand if _krotko(p) == q] or ([p for p in kand if _krotko(p).startswith(q)] if len(q) >= 3 else [])


def pozycja(p: dict, pole: str) -> dict:
    """Miejsce od najwyższej wartości; równe wartości mają to samo miejsce."""
    v = sorted((x[pole] for x in POWIATY), reverse=True)
    w = sorted((x[pole] for x in POWIATY if x["wojewodztwo"] == p["wojewodztwo"]), reverse=True)
    return {"wartosc": p[pole], "miejsce_w_kraju": v.index(p[pole]) + 1, "powiatow_w_kraju": len(v), "miejsce_w_wojewodztwie": w.index(p[pole]) + 1,
            "powiatow_w_wojewodztwie": len(w), "srodkowy_powiat": (v[189] + v[190]) / 2}


# ---------------------------------------------------------------- banki
def roznice(od: str, do: str, kredyt: str) -> dict:
    """Oprocentowanie lokat i kredytów w procentach, różnica w punktach procentowych, miesiąc po miesiącu."""
    w = [{"miesiac": m["miesiac"], "lokaty_proc": m["depozyty_ogolem_proc"], "kredyty_proc": m[f"kredyty_{kredyt}_proc"],
          "roznica_pp": round(m[f"kredyty_{kredyt}_proc"] - m["depozyty_ogolem_proc"], 2), "stopa_nbp_proc": m["stopa_referencyjna_proc"],
          "edo_pierwszy_rok_proc": m["edo_proc"]} for m in BANKI if od <= m["miesiac"] <= do]
    r = [x["roznica_pp"] for x in w]
    return {"miesiecy": len(w), "ostatni": w[-1], "pierwszy": w[0], "srednia_roznica_pp": sum(r) / len(r), "najwieksza_roznica": w[r.index(max(r))],
            "najmniejsza_roznica": w[r.index(min(r))], "seria": w}
