"""Zlecenia 623 i 664: 1150 wzorców. Oczekiwane kwoty policzyła oryginalna biblioteka reguł (1016) i kod strony (134), a nie kod tego serwera."""
import json
from pathlib import Path

import pytest

from finanse_pl_mcp.narzedzia import FUNKCJE

W = json.loads((Path(__file__).with_name("zlote_1150_v81.json")).read_text(encoding="utf-8"))["wzorce"]


def pole(d, sciezka):
    for k in sciezka.split("."):
        k, _, filtr = k.partition("[")
        d = d[int(k)] if isinstance(d, list) else d[k]
        if filtr:
            a, b = filtr.rstrip("]").split("=")
            d = next(x for x in d if str(x[a]) == b)
    return d


def test_jest_dokladnie_1150():
    assert len(W) == 1150 and sum(w["narzedzie"] != "policz_regule_pl" for w in W) == 610
    assert len({json.dumps(w, sort_keys=True) for w in W}) > 1130


@pytest.mark.parametrize("nr", range(1150))
def test_wzorzec(nr):
    w = W[nr]
    if w.get("blad"):
        with pytest.raises(ValueError):
            FUNKCJE[w["narzedzie"]](w["dane"])
        return
    wynik = FUNKCJE[w["narzedzie"]](w["dane"])["wynik"]
    if w["narzedzie"] == "policz_regule_pl":
        assert json.loads(json.dumps(wynik["odpowiedz"])) == w["oczekiwane"]
        return
    for sciezka, ma in w["oczekiwane"].items():
        jest = pole(wynik, sciezka)
        if ma is None or isinstance(ma, str):
            assert jest == ma, sciezka
        else:
            assert abs(jest - ma) < w.get("tolerancja", 0.005), (sciezka, jest, ma)
