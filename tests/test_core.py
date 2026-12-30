"""Wspólne wzory (packages/): aktualne pliki, zgodność Pythona, TypeScriptu i wzorca, czysty kod bez zależności."""
import ast
import copy
import re
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import sprawdz_zgodnosc_core as Z  # noqa: E402
import zbuduj_core as B  # noqa: E402

PY = REPO / "packages/polski-finanse-core-py/src/polski_finanse_core"
TS = REPO / "packages/polski-finanse-core-ts"


def _node() -> bool:
    if not shutil.which("node"):
        return False
    v = subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip().lstrip("v").split(".")
    return (int(v[0]), int(v[1])) >= (22, 18)


def test_pliki_pakietow_sa_aktualne():
    assert [p.name for p in B.nieaktualne()] == [], "uruchom: python scripts/zbuduj_core.py"


def test_porownanie_plikow_przepuszcza_tylko_ostatnie_cyfry():
    a = {"x": [1.0, {"y": 2.123456789}], "z": 3}
    assert B.prawie_rowne(a, {"x": [1, {"y": 2.12345679}], "z": 3})
    assert not B.prawie_rowne(a, {"x": [1, {"y": 2.1235}], "z": 3}) and not B.prawie_rowne(a, {"x": [1.0], "z": 3}) and not B.prawie_rowne(a, {**a, "z": 4})


def test_wektory_obejmuja_kazda_funkcje_i_kazdy_wymagany_temat():
    w = B.wektory()["wektory"]
    assert len(w) >= 250 and {x["funkcja"] for x in w} == set(Z.FUNKCJE)
    assert sum(x["wzorzec"] != "serwer" for x in w) >= 50   # wzorce niezależne od jakiegokolwiek kodu z repo


@pytest.mark.parametrize("w", B.wektory()["wektory"], ids=lambda w: w["id"])
def test_python_zgodny_z_wzorcem(w):
    wzor = "blad" if w.get("blad") else w["wynik"]
    pola = None if w["wzorzec"] == "serwer" or wzor == "blad" else list(wzor)
    assert Z.roznice(wzor, Z.python(w), pola)[0] == []


@pytest.mark.skipif(not _node(), reason="potrzebny Node 22.18 albo nowszy")
def test_typescript_python_i_wzorzec_zgodne():
    d = Z.sprawdz()
    assert d["bledy"] == [] and d["wektorow"] >= 250 and d["max_kwota"] < 0.01 and d["max_stopa"] < 0.0001


def test_readme_podaje_prawdziwa_liczbe_wektorow():
    n = len(B.wektory()["wektory"])
    assert f"{n} złot" in (REPO / "README.md").read_text(encoding="utf-8") and f"{n} golden" in (REPO / "README_EN.md").read_text(encoding="utf-8")


def test_porownanie_lapie_rozjazd():
    a = {"na_reke": 100.0, "podatek_zl": 10, "stawka": 0.0085}
    for pole, x in (("na_reke", 100.011), ("podatek_zl", 11), ("stawka", 0.0087), ("na_reke", float("nan")), ("na_reke", None)):
        assert Z.roznice(a, {**a, pole: x})[0], pole
    assert Z.roznice(a, {"na_reke": 100.0})[0] and Z.roznice(a, "blad")[0] and not Z.roznice(a, dict(a))[0]


def test_funkcje_nie_zmieniaja_danych_ani_parametrow():
    params = copy.deepcopy(sys.modules["polski_finanse_core"].PARAMS)
    for w in B.wektory()["wektory"]:
        d = copy.deepcopy(w["dane"])
        Z.python({**w, "dane": d})
        assert d == w["dane"], w["id"]
    assert sys.modules["polski_finanse_core"].PARAMS == params


def test_parametry_mozna_podmienic():
    p = copy.deepcopy(sys.modules["polski_finanse_core"].PARAMS)
    p["pit"]["belka"] = 0.0
    assert Z.FUNKCJE["konta_po_latach"]({"kwota": 1000, "zwrot": 0.1, "lata": 1}, p)["zwykle"] == pytest.approx(1100)


def test_bootstrap_powtarzalny_i_zachowuje_korelacje():
    """Klasy z jednego miesiąca zawsze idą razem, więc korelacje w wylosowanych ciągach są takie jak w historii."""
    b = sys.modules["polski_finanse_core.bootstrap"]
    h, f = b.HISTORIA_PLN, Z.FUNKCJE["block_bootstrap_pln"]
    d = {"udzialy": {"akcje": 6, "obligacje": 3, "zloto": 1}, "lata": 10, "start": 1000, "sciezek": 300}
    assert f(d) == f(dict(d)) and f(d)["p50"] != f({**d, "seed": 5})["p50"]
    real = {k: [(1 + a) / (1 + c) - 1 for a, c in zip(v, h["inflacja"])] for k, v in h["zwroty"].items()}
    wzor = Z.FUNKCJE["korelacje_pln"]({"okno": 1})
    for blok in (12, 24):
        los, nr = b._generator(2027), []
        while len(nr) < 60_000:
            s = int(next(los) * len(h["inflacja"]))
            nr += [(s + i) % len(h["inflacja"]) for i in range(blok)]
        for para, x in wzor.items():
            p, q = para.split("_")
            assert statistics.correlation([real[p][i] for i in nr], [real[q][i] for i in nr]) == pytest.approx(x, abs=0.03), para


def test_bootstrap_wlasnosci():
    f = Z.FUNKCJE["block_bootstrap_pln"]
    d = {"udzialy": {"akcje": 1}, "lata": 10, "start": 1000, "sciezek": 300}
    w, dwa = f(d), f({**d, "start": 2000})
    assert all(a <= b <= c <= e <= g for a, b, c, e, g in zip(w["p10"], w["p25"], w["p50"], w["p75"], w["p90"]))
    assert dwa["p10"] == pytest.approx([2 * x for x in w["p10"]]) and dwa["strata_realna"] == w["strata_realna"]
    assert w["spadek_w_historii"] < -0.5 and w["szczyt_w_historii"] < w["dno_w_historii"]
    plaska = {"od": "2000-01", "zwroty": {k: [0.02] * 24 for k in ("akcje", "obligacje", "zloto", "gotowka")}, "inflacja": [0.02] * 24}
    z = f({**d, "wplata_mies": 100}, plaska)
    assert z["p10"] == z["p90"] == pytest.approx([1000 + 1200 * r for r in range(1, 11)]) and z["strata_realna"] == 0 and z["spadek_typowy"] == 0
    k = f({**d, "wplata_mies": -20}, plaska)
    assert k["zabraklo"] == 1 and k["p50"][3] == pytest.approx(40) and k["p50"][4] == 0 and k["strata_realna"] is None


def test_historia_ma_pelne_serie_i_podpisy():
    h = sys.modules["polski_finanse_core.bootstrap"].HISTORIA_PLN
    n = len(h["inflacja"])
    assert h["od"] == "1995-03" and n >= 379 and {len(v) for v in h["zwroty"].values()} == {n}
    assert "Shiller" in h["podpis_autora"]["tekst"] and {"NBP", "GUS", "Eurostat", "Bank Światowy", "Ministerstwo Finansów", "Robert J. Shiller"} <= {z["instytucja"] for z in h["zrodla"]}


def test_kod_bez_zaleznosci_i_przegladarki():
    imp = {n.name if isinstance(w, ast.Import) else w.module for w in ast.walk(ast.parse((PY / "wzory.py").read_text(encoding="utf-8") + (PY / "bootstrap.py").read_text(encoding="utf-8").replace("from __future__ import annotations", "")))
           if isinstance(w, (ast.Import, ast.ImportFrom)) for n in w.names}
    assert imp <= {"__future__", "bootstrap", "json", "math", "re", "datetime", "pathlib"}
    kod = "".join((TS / "src" / p).read_text(encoding="utf-8") for p in ("index.ts", "blockBootstrapPLN.ts"))
    assert set(re.findall(r'from "([^"]+)"', kod)) == {"./params2027.ts", "./blockBootstrapPLN.ts", "./historiaPln.ts"}
    assert not re.search(r"\b(window|document|fetch|localStorage|process|Date\.now|Math\.random|React)\b", kod)
    assert '"dependencies"' not in (TS / "package.json").read_text(encoding="utf-8")


def test_rowne_setki_po_latach_kupuja_komplet_obligacji():
    # wyrocznia 506, ziarno 603: 242 000 zł było w pamięci 241 999,99999999997 zł i przepadała jedna obligacja (13,92 zł na koniec)
    from finanse_pl_mcp import obligacje as ob
    assert ob.symuluj_obligacje(ob.obligacja("DOR"), 163700, 114, 0.047, "ike", 0.069)["koniec"] == pytest.approx(302364.48, abs=0.005)
    assert [ob.pelne_sztuki(x) for x in (241999.99999999997, 242000, 241999.99, 99.99, 0)] == [2420, 2420, 2419, 0, 0]
