"""Ocena na pytaniach z życia: narzędzie, parametry i wynik do 1 zł. `python tests/eval_scenariusze.py [ile]`, kod wyjścia 1 poniżej 99%."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "src"), str(Path(__file__).resolve().parent)]

from finanse_pl_mcp import server  # noqa: E402
from finanse_pl_mcp.narzedzia import NARZEDZIA  # noqa: E402
from finanse_pl_mcp.wybor import wybierz  # noqa: E402
from scenariusze_zyciowe import liczby, przypadki, wynik_z  # noqa: E402

POLA = {n["name"]: n["inputSchema"] for n in NARZEDZIA}


def _plaskie(x):
    return [y for v in (x.values() if isinstance(x, dict) else x) for y in _plaskie(v)] if isinstance(x, (dict, list)) else [x]


def ocen(p: dict) -> list[str]:
    zle, s = [], POLA[p["narzedzie"]]
    if (wybierz(p["pytanie"], 1) or [("", 0)])[0][0] != p["narzedzie"]:
        zle.append("narzedzie")
    arg, z_pytania = p["argumenty"], liczby(p["pytanie"])
    kwoty = [x for x in _plaskie(arg) if isinstance(x, (int, float)) and not isinstance(x, bool)]
    if set(arg) - set(s["properties"]) or set(s.get("required", [])) - set(arg) or any(not any(abs(x - y) < 0.005 for y in z_pytania) for x in kwoty):
        zle.append("parametry")
    o = server.obsluz({"jsonrpc": "2.0", "id": p["nr"], "method": "tools/call", "params": {"name": p["narzedzie"], "arguments": arg}})
    if o.get("jsonrpc") != "2.0" or o.get("id") != p["nr"] or "result" not in o or json.loads(o["result"]["content"][0]["text"]) != json.loads(json.dumps(o["result"].get("structuredContent"))):
        return zle + ["schemat"]
    d = o["result"]["structuredContent"]
    if set(d["_meta"]) != {"wersja_regul", "data_stanu", "zrodla_dz_u", "zalozenia", "ostrzezenie_edukacyjne"} or not d["_meta"]["data_stanu"] or not d["_meta"]["ostrzezenie_edukacyjne"]:
        zle.append("meta")
    jest, ma = wynik_z(d["wynik"], p["gdzie"]), p["wynik"]
    if (jest != ma) if p["tolerancja"] is None or isinstance(ma, bool) else jest is None or abs(jest - float(ma)) > p["tolerancja"]:
        zle.append(f"wynik: jest {jest}, ma być {ma if isinstance(ma, (str, bool)) else round(float(ma), 2)}")
    return zle


def main(ile: int = 550) -> int:
    l = przypadki(ile)
    bledy = [(p, b) for p in l if (b := ocen(p))]
    for p, b in bledy:
        print(f"{p['nr']:3} {p['narzedzie']}: {p['pytanie']}\n     {'; '.join(b)}")
    for co in ("narzedzie", "parametry", "wynik", "schemat", "meta"):
        print(f"{co}: {len(l) - sum(any(x.startswith(co) for x in b) for _, b in bledy)}/{len(l)}")
    print(f"wszystko naraz: {len(l) - len(bledy)}/{len(l)} ({100 * (1 - len(bledy) / len(l)):.1f}%)")
    return int(len(bledy) > 0.01 * len(l))


if __name__ == "__main__":
    raise SystemExit(main(int(sys.argv[1]) if len(sys.argv) > 1 else 550))
