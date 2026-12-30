"""Fuzz i testy właściwościowe: 10 000 losowych i złośliwych wejść dla wszystkich narzędzi (stały seed 2027).

Wejścia budowane ze schematu `inputSchema` każdego narzędzia: liczby z rozkładu „rozsądnego” i z puli przypadków
brzegowych (0, 0,01 zł, 100 mln zł, −99%, +200%, 0 i 60 lat, ujemna inflacja, NaN/Infinity jako tekst, typy nie
te, co trzeba), losowo pomijane pola wymagane, tablice transakcji FIFO w dziwnych kolejnościach.

Niezmienniki:
1. narzędzie zwraca odpowiedź albo zgłasza `ValueError` z komunikatem (żaden inny wyjątek, np. ZeroDivisionError,
   OverflowError, TypeError, KeyError),
2. odpowiedź da się zapisać jako JSON bez NaN i Infinity,
3. żadne pole z „podatek”, „belka” albo „doplata” w nazwie nie jest ujemne,
4. odpowiedź ma źródła, datę stanu danych i klauzulę.
"""
import json
import random

import pytest

from finanse_pl_mcp.narzedzia import FUNKCJE, NARZEDZIA

SEED = 2027
LACZNIE = 10_000
BRZEG = [0, 0.01, -0.01, -1, -99, 200, 1e8, 100_000_000.01, 1e-9, 60, 0.5, 1, 12, 32, "abc", "", None,
         "nan", "NaN", "inf", "-inf", "1e400", True, [], {}, -1e8, 99.99, 3.75]
INSTRUMENTY = ["VWCE", "vwce ", "CSPX", "PKO", "", "ĄĘ€"]


def _rozsadna(rnd, nazwa, prop):
    """Liczba z sensownego zakresu, ale z ekstremami: 0,01 zł … 100 mln zł, stopy −99% … +200%, 0–60 lat."""
    n = nazwa.lower()
    if any(s in n for s in ("pct", "oprocent", "stopa", "inflac", "zwrot", "oplata", "prowizja", "dywidend",
                            "spadek", "marza", "pomost", "wymiar")):
        v = rnd.choice([rnd.uniform(-2, 15), rnd.uniform(-99, 200), rnd.uniform(0, 5)])
    elif "lat" in n or "wiek" in n:
        v = rnd.choice([rnd.randint(0, 60), rnd.randint(1, 30), 18, 40, 65])
    elif "mies" in n:
        v = rnd.choice([rnd.randint(0, 600), rnd.randint(1, 120), 0, 36, 37])
    elif "prog_pit" in n:
        v = rnd.choice([12, 32])
    else:
        v = rnd.choice([0.01, 100_000_000, 10 ** rnd.uniform(-2, 8), 10 ** rnd.uniform(2, 6)])
    return int(round(v)) if prop.get("type") == "integer" else round(v, rnd.choice([0, 2, 6]))


def _liczba(rnd, nazwa, prop, zly=True):
    if not zly:
        return _rozsadna(rnd, nazwa, prop) if rnd.random() < 0.9 else rnd.choice([0, 0.01, 1e8, -1])
    if rnd.random() < 0.25:
        return rnd.choice(BRZEG)
    dom = prop.get("default")
    if isinstance(dom, (int, float)) and not isinstance(dom, bool) and rnd.random() < 0.3:
        return dom * rnd.choice([0.5, 1, 2, 10])
    skala = rnd.choice([1, 10, 100, 10_000, 1_000_000])
    v = rnd.uniform(-0.2, 1.0) * skala
    return int(v) if prop.get("type") == "integer" else round(v, rnd.choice([0, 2, 6]))


def _transakcje_spojne(rnd):
    """Kupna przed sprzedażami, sprzedaż ≤ posiadanie, ale podane w pomieszanej kolejności i kilku walutach."""
    tr, stan = [], {}
    for i in range(rnd.randint(1, 15)):
        instr = rnd.choice(["VWCE", "CSPX", "PKO"])
        rach = rnd.choice(["", "A"])
        data = f"2026-{1 + i // 2:02d}-{rnd.randint(1, 28):02d}"
        kurs = rnd.choice([1.0, 4.27, 3.6, 0.001, 1000.0])
        cena = rnd.choice([0.01, 100.0, 1e6, rnd.uniform(1, 500)])
        if stan.get((rach, instr), 0) > 0 and rnd.random() < 0.5:
            il = rnd.choice([stan[(rach, instr)], stan[(rach, instr)] / 3, 1e-6])
            il = min(il, stan[(rach, instr)])
            stan[(rach, instr)] -= il
            typ = "sprzedaz"
        else:
            il = rnd.choice([1, 10, 0.5, 1e6])
            stan[(rach, instr)] = stan.get((rach, instr), 0) + il
            typ = "kupno"
        tr.append({"typ": typ, "data": data, "instrument": instr, "rachunek": rach, "ilosc": il, "cena": cena,
                   "kurs": kurs, "prowizja": rnd.choice([0, 1, 29])})
    if rnd.random() < 0.5:
        rnd.shuffle(tr)                     # kolejność na liście ≠ kolejność dat: FIFO musi sortować
    return tr


def _transakcje(rnd, zly=True):
    if not zly:
        return _transakcje_spojne(rnd)
    tr = []
    for _ in range(rnd.randint(0, 12)):
        typ = rnd.choice(["kupno", "kupno", "sprzedaz", "sprzedaz", "short", None])
        t = {"typ": typ, "instrument": rnd.choice(INSTRUMENTY),
             "data": rnd.choice(["2026-01-01", "2026-06-30", "2025-12-31", "", "2026-13-45", None]),
             "ilosc": rnd.choice([1, 10, 0.5, 0, -1, 1e8, "x", 3]), "cena": rnd.choice([100, 0, 0.01, 1e6, -5, "1"]),
             "kurs": rnd.choice([1, 4.0, 3.87, 0, -1, None]), "prowizja": rnd.choice([0, 1, 5, -1, 1e9])}
        if rnd.random() < 0.3:
            t["rachunek"] = rnd.choice(["A", "B", ""])
        if rnd.random() < 0.05:
            t.pop(rnd.choice(list(t)))
        tr.append({k: v for k, v in t.items() if v is not None or rnd.random() < 0.5})
    return tr


def _tablica(rnd, nazwa, prop, zly=True):
    if nazwa == "transakcje":
        return _transakcje(rnd, zly)
    if nazwa == "portfel":
        return [{"nazwa": f"s{i}", "wartosc": rnd.choice([0, 1, 1e6, -5, 50_000, "x"]),
                 "waga_docelowa": rnd.choice([0, 10, 60, 100, -1, 150])} for i in range(rnd.randint(0, 5))]
    if nazwa == "straty_lat_ubieglych":
        return [{"rok": rnd.choice([2019, 2021, 2024, 2025, 2026, 2030]), "kwota": rnd.choice([0, 100, 1e7, -5]),
                 "odliczono_dotad": rnd.choice([0, 50, 1e8]), "jednorazowo": rnd.random() < 0.3}
                for _ in range(rnd.randint(0, 3))]
    if nazwa == "dywidendy":
        return [{"brutto": rnd.choice([0, 100, 1e6, -1]), "kurs": rnd.choice([4.0, 0, 1]),
                 "stawka_pobrana_pct": rnd.choice([0, 15, 30, 100, 120]), "kraj": rnd.choice(["USA", "IE", "", None]),
                 "stawka_upo_pct": rnd.choice([None, 0, 15, 19, 50])} for _ in range(rnd.randint(0, 4))]
    if nazwa == "oprocentowanie_okresow":
        return [rnd.choice([0, 5.5, 7.25, -3, 200]) for _ in range(rnd.randint(0, 12))]
    if nazwa == "dlugi":
        return [{"nazwa": rnd.choice(["karta", "", None, 5]), "saldo": rnd.choice([1, 0.01, 5000, 1e8] + ([0, -1, "x"] if zly else [])), "oprocentowanie": rnd.choice([0, 14.5, 100, 7.25] + ([-1, 200] if zly else [])),
                 "rata": rnd.choice([0, 0.01, 300, 1e6] + ([-1, None] if zly else []))} for _ in range(rnd.randint(0 if zly else 1, 6))]
    if nazwa == "ceny_teraz":
        return [{"instrument": i, "cena": rnd.choice([0, 0.01, 100, 1e6] + ([-1, "x", None] if zly else [])), "kurs": rnd.choice([1, 4.27])} for i in ("VWCE", "CSPX", "PKO") if rnd.random() < 0.8]
    if nazwa == "zdarzenia":
        return [{"miesiac": rnd.choice([1, 7, 12] + ([0, 13, "x"] if zly else [])), "kwota": rnd.choice([-9000, 500, 1e8, -1e8]), "opis": rnd.choice(["wakacje", "", None, 5])} for _ in range(rnd.randint(0, 5))]
    if nazwa == "przychody_miesieczne":
        return [rnd.choice([0, 0.01, 3000, 11_137.5, 1e6] + ([-1, "x"] if zly else [])) for _ in range(rnd.randint(0 if zly else 1, 13 if zly else 12))]
    if nazwa == "etfy":
        return [rnd.choice(["VWCE", "sxr8", "IE00BK5BQT80", "XYZ", "", 5]) for _ in range(rnd.randint(0, 4))]
    if nazwa in ("lata", "dywidendy_pct"):
        return [rnd.choice([0, 1, 10, 20, 30, 60, -1, 2, 4, "x"]) for _ in range(rnd.randint(0, 4))]
    return [rnd.choice(BRZEG) for _ in range(rnd.randint(0, 3))]


def _wartosc(rnd, nazwa, prop, zly=True):
    if "enum" in prop:
        return rnd.choice(prop["enum"]) if not zly or rnd.random() < 0.85 else rnd.choice(["zle", 7, None])
    typ = prop.get("type")
    if typ in ("number", "integer"):
        return _liczba(rnd, nazwa, prop, zly)
    if typ == "array":
        if not zly:
            return _tablica(rnd, nazwa, prop, zly)
        return _tablica(rnd, nazwa, prop) if rnd.random() < 0.9 else rnd.choice(["x", 5, None])
    if typ == "boolean":
        return rnd.random() < 0.5
    if nazwa == "koszyki":
        return rnd.choice(["x", {}, {"ike": -1}, {"zle": 5}]) if zly and rnd.random() < 0.2 else {k: rnd.choice([0, 1, 1e9, rnd.uniform(0, 2e6)]) for k in ("zwykle", "zwykle_wplacone", "oki", "ikze", "ike") if rnd.random() < 0.8}
    if nazwa == "parametry":
        pola = {"saldo_kredytu": 4e5, "oprocentowanie": 6.5, "lata_do_konca": 9, "nadwyzka_miesieczna": 900, "cena_mieszkania": 5e5, "pensja_brutto": 9000, "cena_netto": 15e4, "lata": 10,
                "kwota": 20_000, "stopa_dywidendy": 4, "miesiecy": 36, "stopa_zwrotu": 6}
        return {k: v * rnd.choice([1, 1, 1, 2, 0.5] + ([0, -1, 1e9] if zly else [])) for k, v in pola.items() if rnd.random() < 0.9}
    if nazwa == "profil":
        pola = {"brutto_mies": 9000, "gotowka": 40_000, "wydatki_mies": 5000, "drogi_dlug": 8000, "drogi_dlug_proc": 20, "saldo_kredytu": 3e5, "oprocentowanie_kredytu": 7, "lat_do_konca_kredytu": 20, "oferta_refinansowania_proc": 6,
                "koszt_refinansowania": 2000, "fundusz_kwota": 5e4, "fundusz_oplata_proc": 2, "ikze_wplacone": 1000, "malzonek_brutto_mies": 5000, "oprocentowanie_konta": 3}
        return {**{k: v * rnd.choice([1, 1, 0.5, 2] + ([0, -1, 1e6] if zly else [])) for k, v in pola.items() if rnd.random() < 0.7}, **{k: rnd.random() < 0.5 for k in ("ma_ppk", "wspolny_pit") if rnd.random() < 0.6}, **({"imie": "x"} if zly and rnd.random() < 0.1 else {})}
    if nazwa == "dane":
        pola = {"rok": 2027, "brutto_mies": 9000, "kwota": 4e5, "proc": 6.5, "miesiecy": 300, "dochod": 1e5, "forma": "skala", "przychod": 1e5, "wplata": 5000, "kapital": 5e5, "wiek_mies": 780, "rata": 320, "liczba_rat": 10, "kod": "EDO", "sztuki": 100, "inflacja": 3}
        return {k: rnd.choice([v, v, v, *([0, -1, 1e15, "x", None, [], 1e12] if zly else [])]) for k, v in pola.items() if rnd.random() < 0.6}
    if typ == "object":
        return rnd.choice([{}, {"oszcz": {"wyceny": [1, 2, 3]}}, {"inw": {"wyceny": [0] * 365}}, "x"])
    if nazwa == "aktywo":
        return rnd.choice(["VWCE", "BETA ETF WIG20TR", "EDO", "złoto", "opcje", "", "xyz", "S&P 500"])
    if nazwa == "seria":
        return rnd.choice(["EDO0332", "coi0728", "TOS0128", "ROR0127", "DOR0128", "OTS0327", "ROD0737", "ROS0630", "XYZ1234", "", "EDO"])
    if nazwa in ("powiat_a", "powiat_b", "powiat"):
        return rnd.choice(["Radom", "Kielce", "Kraków", "krakowski", "nowy sacz", "", "xyz"])
    if nazwa == "miasto":
        return rnd.choice(["Warszawa", "lodz", "Zielona Góra", "xyz"])
    if nazwa == "rada":
        return rnd.choice(["nadpłacaj kredyt", "złoto chroni przed inflacją", "xyz", "", "a" * 900])
    if nazwa in ("data_zakupu", "data_wyceny", "data"):
        return rnd.choice(["2024-02-29", "2026-12-22", "2025-01-31", "2026-13-01", "", 7, None])
    if nazwa == "tekst":
        return rnd.choice(["Koszty bieżące 1,85% wartości inwestycji rocznie.", "", "Opłata za wejście 4,00%",
                           "abc" * 50, "koszty 0%"])
    if nazwa == "sciezka_pdf":
        return rnd.choice(["", "C:/nie/ma/takiego.pdf"])
    return rnd.choice(["", "x", "USA"])


def wsad(rnd, schemat):
    """60% wsadów „rozsądnych z ekstremami” (poprawne typy, skrajne wartości), 40% złośliwych."""
    zly = rnd.random() < 0.4
    props = schemat.get("properties", {})
    wymagane = set(schemat.get("required", []))
    a = {}
    for nazwa, prop in props.items():
        if nazwa in wymagane:
            if zly and rnd.random() < 0.04:
                continue
        elif rnd.random() < (0.5 if zly else 0.7):
            continue
        a[nazwa] = _wartosc(rnd, nazwa, prop, zly)
    return a


def _ujemne_podatki(obj, sciezka=""):
    zle = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{sciezka}.{k}"
            kl = str(k).lower()
            if isinstance(v, (int, float)) and not isinstance(v, bool) and \
                    any(s in kl for s in ("podatek", "belka", "doplata")) and v < -1e-6:
                zle.append(f"{p} = {v}")
            zle += _ujemne_podatki(v, p)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            zle += _ujemne_podatki(v, f"{sciezka}[{i}]")
    return zle


def przypadki():
    rnd = random.Random(SEED)
    na_narzedzie = LACZNIE // len(NARZEDZIA)
    reszta = LACZNIE - na_narzedzie * len(NARZEDZIA)
    out = []
    for i, t in enumerate(NARZEDZIA):
        for _ in range(na_narzedzie + (1 if i < reszta else 0)):
            out.append((t["name"], wsad(rnd, t["inputSchema"])))
    return out


PRZYPADKI = przypadki()


def test_jest_10000_przypadkow_dla_wszystkich_narzedzi():
    assert len(PRZYPADKI) == LACZNIE
    assert {n for n, _ in PRZYPADKI} == set(FUNKCJE) and len(FUNKCJE) == 128


@pytest.mark.parametrize("nazwa", sorted(FUNKCJE))
def test_fuzz_niezmienniki(nazwa):
    bledy, ok, odrzucone = [], 0, 0
    for i, (n, args) in enumerate(PRZYPADKI):
        if n != nazwa:
            continue
        try:
            d = FUNKCJE[n](json.loads(json.dumps(args)))
        except ValueError as e:
            if not str(e).strip():
                bledy.append(f"#{i} pusty komunikat ValueError: {args}")
            odrzucone += 1
            continue
        except Exception as e:  # noqa: BLE001: każdy inny wyjątek to błąd
            bledy.append(f"#{i} {type(e).__name__}: {e} ← {args}")
            continue
        ok += 1
        try:
            json.dumps(d, allow_nan=False, ensure_ascii=False)
        except ValueError:
            bledy.append(f"#{i} NaN/Infinity w odpowiedzi ← {args}")
        bledy += [f"#{i} ujemny podatek {z} ← {args}" for z in _ujemne_podatki(d["wynik"])]
        if not (d.get("zrodla") and d.get("stan_danych") and d.get("klauzula")):
            bledy.append(f"#{i} brak źródeł / daty / klauzuli")
        if len(bledy) > 20:
            break
    assert not bledy, f"{nazwa}: {len(bledy)} błędów, np.:\n" + "\n".join(bledy[:20])
    assert ok + odrzucone > 0


# ================================================================ regresje: błędy znalezione przez fuzzing (21.12.2026)
@pytest.mark.parametrize("nazwa,args,komunikat", [
    ("koszt_czekania_start_pl", {"wplata_miesieczna": "nan"}, "skończoną"),       # NaN w odpowiedzi
    ("osiemset_plus_18_lat_pl", {"wplata_miesieczna": "inf"}, "skończoną"),
    ("policz_oki_2027", {"srednia_oki100": 1000, "dni_roku": None}, None),        # TypeError na null → domyślne 365
    ("kolejnosc_kont_2027", {"kwota": 1000, "lata": 5}, "lista"),               # TypeError: int nie jest listą
    ("wyciagnij_koszty_z_kid", {"tekst": "koszty 0%", "oplata_roczna": 612989}, "≤"),  # liczby zespolone
    ("wyciagnij_koszty_z_kid", {"tekst": "koszty 0%", "oplata_roczna": []}, "liczbą"),
    ("policz_rebalancing_bez_belki", {"portfel": [{"nazwa": "a", "wartosc": 1, "waga_docelowa": 1}],
                                      "doplata": "1e400"}, "skończoną"),       # OverflowError
    ("dywidenda_zagraniczna_wht_pl", {"dywidendy": 5}, "lista"),
    ("policz_zamiane_obligacji", {"stara_kod": "EDO", "sztuk": "inf", "miesiace_od_zakupu": 3}, "skończoną"),
])
def test_regresje_z_fuzzingu(nazwa, args, komunikat):
    if komunikat is None:
        assert FUNKCJE[nazwa](args)["wynik"]["dzielnik_dni"] == 365
        return
    with pytest.raises(ValueError, match=komunikat):
        FUNKCJE[nazwa](args)
