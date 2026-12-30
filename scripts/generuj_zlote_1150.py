"""Zamraża 1150 wzorców dla testu: 540 z biblioteki reguł przez `policz_regule_pl`, 476 dla własnych narzędzi i 134 policzone kodem strony.

Oczekiwane kwoty liczy ORYGINALNA biblioteka z jej repozytorium, a nie kopia w tym pakiecie, więc test pilnuje też, czy kopia jest wierna.

    python scripts/generuj_zlote_1150.py ../polskie-reguly-finansowe wzorce_ze_strony.json

Drugi plik zapisuje `scripts/wzorce_ze_strony.ts`, uruchomiony w folderze kodu strony. Strona liczy innym językiem i innym kodem niż serwer.
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

from wlasne_narzedzia import WLASNE

CEL = Path(__file__).resolve().parents[1] / "tests" / "zlote_1150_v81.json"


def przypadki(rnd: random.Random) -> list:
    kw = lambda a, b, krok=100: rnd.randrange(a, b, krok)
    p = []
    dodaj = lambda n, ile, f: p.extend((n, f()) for _ in range(ile))

    def transakcje():
        r = rnd.choice(range(2021, 2028))
        t = [{"data": f"{r - 1}-0{rnd.randint(1, 9)}-1{rnd.randint(0, 9)}", "typ": "kupno", "papier": "A", "ilosc": rnd.randint(20, 60), "cena": round(rnd.uniform(20, 300), 2), "prowizja": rnd.choice((0, 5, 9.9)), "kurs": round(rnd.uniform(3.6, 4.9), 4)} for _ in range(2)]
        t.append({"data": f"{r}-10-0{rnd.randint(1, 9)}", "typ": "sprzedaz", "papier": "A", "ilosc": rnd.randint(10, 40), "cena": round(rnd.uniform(20, 400), 2), "prowizja": 5, "kurs": round(rnd.uniform(3.6, 4.9), 4)})
        s = [{"rok": r - rnd.randint(1, 6), "kwota": kw(500, 30000), "odliczono": 0, "jednorazowo": rnd.random() < 0.5}] if rnd.random() < 0.6 else []
        return {"rok": r, "transakcje": t, "straty": s}
    dodaj("pit38", 70, transakcje)

    def dyw():
        pob = rnd.choice((0, 15, 26.375, 30))
        d = {"rok": rnd.randint(2020, 2027), "kwota": round(rnd.uniform(5, 5000), 2), "kurs": round(rnd.uniform(1, 5), 4), "pobrano_proc": pob}
        return d | ({"umowa_proc": rnd.choice((5, 10, 15))} if pob else {})
    dodaj("dywidenda", 35, dyw)
    dodaj("kredyt", 45, lambda: {"kwota": kw(5000, 900000, 1000), "proc": rnd.randint(0, 48) / 4, "miesiecy": rnd.randint(6, 420), "raty": rnd.choice(("rowne", "malejace")), "nadplata_mies": rnd.choice((0, 0, 200, 1000)), "nadplata_raz": rnd.choice((0, 0, 3000)), "tryb": rnd.choice(("okres", "rata"))})
    dodaj("saldo_kredytu", 25, lambda: {"kwota": kw(50000, 900000, 1000), "proc": rnd.randint(4, 48) / 4, "miesiecy": 360, "po": rnd.randint(1, 360), "raty": rnd.choice(("rowne", "malejace"))})
    dodaj("koszt_realny", 15, lambda: {"kwota": kw(50000, 900000, 1000), "proc": rnd.randint(4, 40) / 4, "miesiecy": rnd.randint(12, 360), "inflacja_proc": rnd.randint(0, 40) / 4})
    dodaj("rekompensata_banku", 15, lambda: {"nadplata": kw(1000, 200000), "proc": rnd.randint(1, 40) / 4, "miesiecy_od_umowy": rnd.randint(0, 60)})
    dodaj("rrso", 15, lambda: (lambda k, n: {"kwota": k, "rata": round(k / n * rnd.uniform(1.01, 1.4), 2), "liczba_rat": n})(kw(500, 50000), rnd.randint(3, 60)))
    dodaj("odsetki_maksymalne", 8, lambda: {"stopa_ref_proc": rnd.randint(0, 40) / 4})
    dodaj("etat_rok", 45, lambda: {"rok": rnd.randint(2020, 2027), "brutto_mies": kw(5000, 45000, 50)})
    dodaj("firma_rok", 45, lambda: {"rok": 2027, "forma": rnd.choice(("skala", "liniowy", "ryczalt")), "przychod": kw(60000, 1200000, 500), "koszty": kw(0, 40000, 500), "zus": rnd.choice(("duzy", "preferencyjny", "start")), "stawka_proc": rnd.choice((8.5, 12, 14, 15))})
    dodaj("zus_firma", 10, lambda: {"rok": 2027, "wariant": rnd.choice(("duzy", "preferencyjny", "maly_plus")), "miesiac": 6, "chorobowa": rnd.random() < 0.5, "sredni_dochod": kw(1000, 9000)})
    p.extend(("limity_kont", {"rok": r}) for r in range(2020, 2028))
    dodaj("ulga_ikze", 25, lambda: {"rok": 2027, "dochod": kw(20000, 300000), "wplata": kw(1000, 20000), "firma": rnd.random() < 0.4})
    dodaj("wyplata_ikze", 5, lambda: {"rok": 2027, "wartosc": kw(1000, 500000)})
    dodaj("zwrot_ikze", 20, lambda: {"rok": 2027, "wartosc": kw(1000, 300000), "inny_dochod": kw(0, 250000)})
    dodaj("zwrot_ike", 15, lambda: (lambda w: {"rok": 2027, "wartosc": w, "wplaty": round(w * rnd.uniform(0.4, 1.2))})(kw(1000, 500000)))
    dodaj("ppk_zwrot", 15, lambda: (lambda a: {"rok": 2027, "pracownik": a, "pracownik_wplaty": round(a * 0.8), "firma": round(a * 0.75), "firma_wplaty": round(a * 0.6), "panstwo": 730})(kw(1000, 90000)))
    dodaj("oki_podatek", 30, lambda: {"rok": rnd.randint(2027, 2031), "oszczednosci": kw(0, 120000), "inwestycje": kw(100, 600000), "stopa_ref_proc": rnd.randint(0, 40) / 4})
    dodaj("darowizna", 18, lambda: {"kwota": kw(1000, 300000), "grupa": rnd.choice(("I", "II", "III"))})
    p.extend(("dzien_stopy_nbp", {"rok": r, "miesiac": m}) for r in (2027, 2028) for m in (1, 4, 5, 11, 12))
    p.extend(("renta_wdowia", {"wlasna": kw(1500, 7000, 10), "rodzinna": kw(1500, 7000, 10)}) for _ in range(476 - len(p)))
    return p


if __name__ == "__main__":
    zrodlo = Path(sys.argv[1]).resolve()
    sys.path.insert(0, str(zrodlo / "packages/py/src"))
    from polskie_reguly_finansowe import FUNKCJE, __version__
    rnd = random.Random(82027)
    wzorce = [{"narzedzie": "policz_regule_pl", "dane": {"funkcja": x["funkcja"], "dane": x["dane"]}, **({"blad": True} if x.get("blad") else {"oczekiwane": x["wynik"]})} for x in json.loads((zrodlo / "vectors/golden_2027.json").read_text(encoding="utf-8"))["wektory"]]
    for nazwa, arg in przypadki(rnd):
        narz, dane, pola = WLASNE[nazwa](**arg)
        w = FUNKCJE[nazwa](**arg)
        wzorce.append({"narzedzie": narz, "dane": dane, "oczekiwane": {sciezka: w[pole] for pole, sciezka in pola.items()}})
    wzorce += json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    assert len(wzorce) == 1150, len(wzorce)
    CEL.write_text('{"opis":"1016 wzorców policzonych przez polskie-reguly-finansowe ' + __version__ + ' i 134 kodem strony policzfinanse.pl","wzorce":[\n' + ",\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in wzorce) + "\n]}\n", encoding="utf-8", newline="\n")
    print(len(wzorce), "wzorców,", sum(len(x["oczekiwane"]) for x in wzorce[540:]), "liczb we własnych narzędziach,", CEL.stat().st_size // 1024, "KB")
