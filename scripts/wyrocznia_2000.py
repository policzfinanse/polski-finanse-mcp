"""Niezależna wyrocznia nowych wzorów: 2000 losowych profili, osobny rachunek kontra Python i TypeScript z `packages/`.

    python scripts/wyrocznia_2000.py

Wzory są tu zapisane od nowa, bez importu z serwera i z pakietów, i jeśli się dało, inną metodą (bisekcja zamiast wzoru, wartość przyszła zamiast pętli).
Próg: 1 zł i 0,02 punktu procentowego. Kod 1 = znaleziono różnicę.
"""
from __future__ import annotations

import json
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "scripts"), str(REPO / "packages/polski-finanse-core-py/src")]
import wzorzec_bootstrap  # noqa: E402

ZL, STOPA = 1.0, 0.0002
DECYLE_EUR = (1.8, 17.3, 32.6, 46.0, 60.5, 79.4, 102.4, 133.5, 194.2)     # EBC, HFCS 2017, Polska, tys. euro
KURS = 4.3394


def bisekcja(f, lo, hi, n=200):
    """Miejsce zerowe funkcji rosnącej."""
    for _ in range(n):
        s = (lo + hi) / 2
        lo, hi = (s, hi) if f(s) < 0 else (lo, s)
    return hi


# ---------------------------------------------------------------- wypłaty: brutto szukane bisekcją, zysk liczony z kwot, nie z ułamków
def wyplaty(d):
    wy = {}
    for s in "abc":
        k = {"z": d["zwykle"], "o": d["oki"], "x": d["ikze"], "e": d["ike"]}
        baza, i, r, g = d["zwykle_wplacone"], d["inflacja"], d["zwrot"], d["zwolnienie_oki"]
        sr = 1 if r == 0 else r / math.log(1 + r)
        podatki = realne = zostaje = 0.0
        starcza = None

        def pod(co, kw):
            if co == "z":
                return 0.19 * max(kw - baza * kw / k["z"], 0) if kw > 0 else 0.0
            return 0.1 * kw if co == "x" else 0.0
        for lat in range(d["wiek"], 110):
            t = lat - d["wiek"]
            cena = math.exp(t * math.log1p(i))
            cel = 12 * cena * max(d["wyplata_mies"] - d["zus_mies"] * (lat >= d["wiek_zus"]), 0)
            wolno = [c for c in "zoxe" if c != "x" or lat >= 65]
            wzieto = dict.fromkeys("zoxe", 0.0)

            def netto(w):
                return sum(w[c] - pod(c, w[c]) for c in w)
            if s == "a":
                f = lambda q: netto({c: q * k[c] for c in wolno}) - cel  # noqa: E731
                q = 1.0 if f(1.0) <= 0 else bisekcja(f, 0, 1, 80)
                wzieto.update({c: q * k[c] for c in wolno})
            else:
                kroki = [(c, k[c]) for c in wolno] if s == "b" else [("o", min(max(k["o"] - g / sr, 0), k["o"])), *[(c, k[c]) for c in "zxoe" if c in wolno]]
                for c, ile in kroki:
                    juz = wzieto[c]
                    pelne = {**wzieto, c: max(ile, juz)}
                    if netto(pelne) <= cel:
                        wzieto = pelne
                    else:
                        wzieto[c] = bisekcja(lambda y: netto({**wzieto, c: y}) - cel, juz, pelne[c], 80)
            brak = cel - netto(wzieto)
            rok = sum(pod(c, wzieto[c]) for c in wzieto)
            if k["z"] > 0:
                baza -= baza * wzieto["z"] / k["z"]
            k = {c: (k[c] - wzieto[c]) for c in k}
            if brak > 0.005 and lat < 65 and k["x"] > 0:     # zwrot całego IKZE według skali
                calosc = k["x"]
                p_zwrotu = 0.12 * calosc if calosc <= 120_000 else 14_400 + 0.32 * (calosc - 120_000)
                na_zycie = min(brak, calosc - p_zwrotu)
                rok, brak, k["x"] = rok + p_zwrotu, brak - na_zycie, 0.0
                k["z"] = baza = calosc - p_zwrotu - na_zycie
            if brak > 0.005 and starcza is None:
                starcza = t + 1 - brak / cel
            st = 0.0085 if t == 0 else 0.0071
            op = max(k["o"] * sr - g, 0) * st
            k = {c: v * (1 + r) for c, v in k.items()}
            op = min(op, k["o"])
            k["o"] -= op
            if lat < d["do_wieku"]:
                podatki += rok + op
                realne += (rok + op) / cena
            if lat == d["do_wieku"] - 1:
                zostaje = sum(k.values()) - 0.19 * max(k["z"] - baza, 0) - 0.1 * k["x"]
        wy |= {f"{s}_podatki": podatki, f"{s}_podatki_dzis": realne, f"{s}_starcza_na_lat": starcza, f"{s}_zostaje": zostaje,
               f"{s}_zostaje_dzis": zostaje * (1 + i) ** (d["wiek"] - d["do_wieku"])}
    return wy


# ---------------------------------------------------------------- kredyt
def annuitet(k, r, n):
    return k / sum((1 + r / 12) ** -j for j in range(1, n + 1))


def stres(d):
    k, r, n, m = d["kapital"], d["oprocentowanie"], d["miesiecy"], d["stala_mies"]
    a, s = annuitet(k, r, n), k
    for j in range(m):
        s = s * (1 + r / 12) - a - (d["nadplata_mies"] if j < d["nadplata_miesiecy"] else 0)
    b = annuitet(s, max(r + d["zmiana"], 0), n - m) if s > 0 else 0.0
    return {"rata_dzis": a, "saldo_przy_zmianie": max(s, 0), "rata_po_zmianie": b, "wzrost_raty": b - a, "dsti_dzis": a / d["dochod_mies"], "dsti_po_zmianie": b / d["dochod_mies"],
            "poduszka_6_rat": 6 * b}


def roznica_nadplata(d, x):
    """ETF minus nadpłata po całym okresie kredytu, każda wpłata z osobną wartością przyszłą."""
    n, r, e = d["miesiecy"], d["oprocentowanie"] / 12, d["nadplata_mies"]
    a, s, w = annuitet(d["kapital"], d["oprocentowanie"], n), d["kapital"], []
    for _ in range(n):
        p = min(a + e, s * (1 + r))
        s = s * (1 + r) - p
        w.append(a + e - p)

    def po(wpl):
        v = math.fsum(q * (1 + x / 12) ** (n - 1 - j) for j, q in enumerate(wpl) if q)
        return v - 0.19 * max(v - math.fsum(wpl), 0)
    return po([e] * n) - po(w)


def roznica_oki(d, k):
    v, r, g = k, d["zwrot"], {"inwestycje": 100_000, "oszczednosci": 25_000, "bez_zwolnienia": 0}[d["grupa"]]
    for j in range(d["lata"]):
        v = v * (1 + r) - (0.0085 if j == 0 else 0.0071) * max(v * r / math.log(1 + r) - g, 0)
    z = k * (1 + r) ** d["lata"]
    return v - (z - 0.19 * (z - k))


# TOS 4,40% co rok z kapitalizacją, EDO 5,35% i potem inflacja + 2 pp, COI 4,75% i potem inflacja + 1,5 pp z wypłatą co rok; oferta z grudnia 2026
def do_konca(o):
    b, i, sz = 0.0 if o["konto"] == "ike" else 0.19, o["inflacja"], o["kwota"] // 100
    if o["kod"] == "COI":
        ods = sz * (round(475, 2) / 100 + 3 * math.floor(100 * 100 * (i + 0.015) + 0.5 + 1e-7) / 100)
    else:
        v = 100 * (1.044 ** 3 if o["kod"] == "TOS" else 1.0535 * (1 + i + 0.02) ** 9)
        ods = sz * (math.floor(v * 100 + 0.5 + 1e-7) / 100 - 100)
    return o["kwota"] + ods * (1 - b)


def majatek(d, ceny):
    def cz(x):
        q = [round(e * KURS, 1) * 1000 for e in DECYLE_EUR]
        if x < q[0] or x > q[-1]:
            return (0.1, True) if x < q[0] else (0.9, True)
        # suma pokrytych części przedziałów
        return 0.1 + sum(0.1 * min(max((x - a) / (b - a), 0), 1) for a, b in zip(q, q[1:])), False
    n = d["aktywa"] - d["dlugi"]
    p, g = cz(n / ceny)
    return {"majatek_netto": n, "w_zlotych_z_2016": n / ceny, "percentyl": p, "tylko_granica": g, "percentyl_bez_poprawki_na_ceny": cz(n)[0]}


def profile():
    los = random.Random(390)
    u, w = los.uniform, []
    for _ in range(600):
        z = round(u(0, 1.5e6), 2) * (los.random() < 0.85)
        w.append(("kolejnosc_wyplat", {"zwykle": z, "zwykle_wplacone": round(z * u(0, 1.2), 2), "oki": round(u(0, 1.5e6), 2) * (los.random() < 0.85), "ikze": round(u(0, 6e5), 2) * (los.random() < 0.8),
                                       "ike": round(u(0, 1.5e6), 2) * (los.random() < 0.8), "wyplata_mies": round(u(1500, 20_000), 2), "zus_mies": round(u(0, 6000), 2), "wiek": los.randint(60, 80),
                                       "wiek_zus": los.randint(60, 70), "do_wieku": los.choice((90, 90, 85, 95)), "zwrot": los.choice((0, round(u(-0.03, 0.1), 4))), "inflacja": round(u(0, 0.06), 4),
                                       "zwolnienie_oki": los.choice((100_000, 25_000, 0)), "stopa_ref": 0.0375}))
    for _ in range(300):
        n = los.randint(61, 420)
        w.append(("stres_raty", {"kapital": round(u(5e4, 1.5e6), 2), "oprocentowanie": round(u(0.001, 0.12), 4), "miesiecy": n, "zmiana": los.choice((0.02, 0.04, -0.015, round(u(-0.05, 0.08), 4))),
                                 "dochod_mies": round(u(4000, 40_000), 2), "stala_mies": los.choice((0, 60, los.randint(0, 60))), "nadplata_mies": los.choice((0, round(u(0, 3000), 2))), "nadplata_miesiecy": 36}))
    for _ in range(200):
        w.append(("prog_odwrocenia", {"typ": "nadplata_vs_etf", "kapital": round(u(5e4, 1e6), 2), "oprocentowanie": round(u(0.02, 0.12), 4), "miesiecy": los.randint(24, 360), "nadplata_mies": round(u(200, 4000), 2)}))
    for _ in range(150):
        kod = los.choice(("TOS", "EDO", "COI"))
        w.append(("prog_odwrocenia", {"typ": "lokata_vs_obligacje", "obligacja": {"kod": kod, "kwota": 100 * los.randint(1, 5000), "miesiecy": {"TOS": 36, "EDO": 120, "COI": 48}[kod],
                                                                                     "inflacja": round(u(0, 0.1), 4), "konto": los.choice(("zwykle", "ike"))}}))
    for _ in range(150):
        w.append(("prog_odwrocenia", {"typ": "oki_vs_zwykle", "zwrot": round(u(0.01, 0.12), 4), "lata": los.randint(1, 45), "grupa": los.choice(("inwestycje", "oszczednosci", "bez_zwolnienia"))}))
    for _ in range(300):
        w.append(("majatek_percentyl", {"aktywa": round(10 ** u(2, 6.7), 2), "dlugi": los.choice((0, round(u(0, 8e5), 2)))}))
    for _ in range(100):
        w.append(("minuty_pracy", {"cena": round(u(0.5, 500), 2), "placa_mies": round(u(1500, 30_000), 2), "godziny_mies": los.choice((160, 168, 176))}))
    for _ in range(200):
        ud = {k: round(u(0, 100), 1) for k in los.sample(wzorzec_bootstrap.KLASY, los.randint(1, 4))}
        w.append(("block_bootstrap_pln", {"udzialy": ud, "lata": los.randint(1, 30), "start": round(u(1, 1e6), 2), "wplata_mies": los.choice((0, round(u(0, 5000), 2), -round(u(500, 8000), 2))),
                                          "koszt": round(u(0, 0.02), 4), "blok": los.choice((12, 24)), "sciezek": 200, "seed": los.randrange(2 ** 32)}))
    return w


def wzorzec(f, d, ceny):
    if f == "prog_odwrocenia":
        return None
    if f == "block_bootstrap_pln":
        return wzorzec_bootstrap.bootstrap(**d)
    return {"kolejnosc_wyplat": wyplaty, "stres_raty": stres, "majatek_percentyl": lambda x: majatek(x, ceny),
            "minuty_pracy": lambda x: {"minuty": x["cena"] / (x["placa_mies"] / (60 * x["godziny_mies"]))}}[f](d)


def zly_prog(d, w):
    """Sprawdzenie wsteczne: próg zrównuje oba wybory, a zwycięzcy po obu stronach są tacy, jak mówi wynik. Zwraca opis błędu albo None."""
    if d["typ"] == "nadplata_vs_etf":
        f, siatka, a = (lambda x: roznica_nadplata(d, x)), [0.0, 0.4], "etf"
    elif d["typ"] == "lokata_vs_obligacje":
        o = d["obligacja"]
        cel, b, n = do_konca(o), 0.0 if o["konto"] == "ike" else 0.19, o["miesiecy"] // 12
        f, siatka, a = (lambda x: o["kwota"] * (1 + x * (1 - b)) ** n - cel), [0.0, 0.6], "lokata"
    else:
        f, siatka, a = (lambda x: roznica_oki(d, x)), [1000 * 10 ** (j / 7) for j in range(36)], "oki"
    znaki = [(f(x) > 0) for x in siatka if abs(f(x)) > 1e-6]
    if w["prog"] is None:
        return None if len(set(znaki)) <= 1 and (not znaki or (w["ponizej"] == a) == znaki[0]) else "jest próg, a funkcja go nie widzi"
    x = w["prog"]
    # różnica przy progu na 1 mln zł kapitału, żeby duże kwoty nie zawyżały błędu zapisu liczb
    if abs(f(x)) > ZL * max(1, x / 1e6 if d["typ"] == "oki_vs_zwykle" else 1):
        return f"przy progu różnica {f(x):.2f} zł"
    if d["typ"] != "oki_vs_zwykle":
        y = bisekcja(f, 0, siatka[-1])
        if abs(x - y) > STOPA:
            return f"próg {x} zamiast {y}"
    return None if (f(x * 0.98) > 0) == (w["ponizej"] == a) and (f(x * 1.02) > 0) == (w["powyzej"] == a) else "zwycięzcy odwrotnie"


def pole_stopy(k):
    return any(s in k for s in ("dsti", "percentyl", "strata", "zabraklo", "spadek", "starcza"))


def porownaj(oczek, w):
    zle = []
    for k, a in oczek.items():
        b = w.get(k)
        if isinstance(a, (int, float)) and not isinstance(a, bool) and isinstance(b, (int, float)):
            zle += [f"{k}: {a} i {b}"] if abs(a - b) > (STOPA if pole_stopy(k) else ZL) else []
        elif isinstance(a, list):
            zle += [f"{k}: różnica {max(abs(p - q) for p, q in zip(a, b)):.2f}"] if len(a) != len(b) or max(abs(p - q) for p, q in zip(a, b)) > ZL else []
        elif a != b:
            zle.append(f"{k}: {a} i {b}")
    return zle


def typescript(przyp):
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "profile.json"
        p.write_text(json.dumps({"wektory": [{"funkcja": f, "dane": d} for f, d in przyp]}), encoding="utf-8")
        r = subprocess.run([shutil.which("node") or "node", "--no-warnings", str(REPO / "scripts/wektory_core.ts"), str(p)], capture_output=True, encoding="utf-8", env=os.environ)
    if r.returncode:
        raise RuntimeError(r.stderr[-800:])
    return json.loads(r.stdout)


def main() -> int:
    import polski_finanse_core as py
    przyp, wszystko, zle = profile(), {}, []
    ceny = 1.0
    for v in wzorzec_bootstrap.H["inflacja"][-(9 * 12 + 11):]:     # listopad 2016 - wrzesień 2026
        ceny *= 1 + v
    ts = typescript(przyp)
    for (f, d), t in zip(przyp, ts):
        nazwa = f if f != "prog_odwrocenia" else f"{f}: {d['typ']}"
        o = wzorzec(f, d, ceny)
        for jezyk, w in (("Python", py.FUNKCJE[f](d)), ("TypeScript", t)):
            if o is None:
                b = zly_prog(d, w)
                bledy = [b] if b else []
            else:
                bledy = porownaj(o, w)
            zle += [f"{nazwa} {jezyk}: {b} | {json.dumps(d, ensure_ascii=False)}" for b in bledy[:1]]
        wszystko[nazwa] = wszystko.get(nazwa, 0) + 1
    for n, i in wszystko.items():
        print(f"{n}: {i} profili, różnice: {sum(z.startswith(n + ' ') for z in zle)}")
    print(f"razem {len(przyp)} profili, różnice: {len(zle)}")
    print("\n".join(z[:420] for z in zle[:12]))
    return 1 if zle else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
