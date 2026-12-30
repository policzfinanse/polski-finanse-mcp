"""Przykładowa rozmowa: examples/ROZMOWA_Z_ASYSTENTEM.md. Każda liczba i każdy przepis wzięte z prawdziwej odpowiedzi serwera.

    python scripts/zbuduj_rozmowe.py            # zapis
    python scripts/zbuduj_rozmowe.py --sprawdz  # exit 1, gdy plik jest nieaktualny
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from finanse_pl_mcp.server import obsluz  # noqa: E402

PLIK = REPO / "examples" / "ROZMOWA_Z_ASYSTENTEM.md"


def zl(x, gr=0) -> str:
    return f"{x:,.{gr}f}".replace(",", " ").replace(".", ",") + " zł"


def pytaj(nazwa: str, args: dict) -> dict:
    """Ta sama droga, którą idzie asystent: wiadomość `tools/call`."""
    r = obsluz({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": nazwa, "arguments": args}})["result"]
    return {"blad": r["content"][0]["text"]} if r["isError"] else r["structuredContent"]


def wywolanie(nazwa: str, args: dict, pokaz: dict) -> str:
    return (f"**Asystent wywołuje narzędzie** `{nazwa}`\n\n```json\n{json.dumps(args, ensure_ascii=False)}\n```\n\n"
            f"**Serwer odpowiada** (fragment)\n\n```json\n{json.dumps(pokaz, ensure_ascii=False, indent=2)}\n```\n")


def akty(d: dict, *numery: str) -> list:
    """Przepisy z odpowiedzi serwera. Brak któregokolwiek zatrzymuje skrypt, więc rozmowa nie zacytuje aktu z pamięci."""
    z = {a["akt"]: a["url"] for a in d["_meta"]["zrodla_dz_u"]}
    return [{"akt": n, "url": z[n]} for n in numery]


def tresc() -> str:
    a1 = {"srednia_oki100": 150000}
    d1 = pytaj("policz_oki_2027", a1)
    w1 = d1["wynik"]
    p1 = w1["podatek_2027"]
    m1 = akty(d1, "Dz.U. 2026 poz. 1098")
    a2 = {"a_kwota_mies": 20000, "b_kwota_mies": 6000}
    d2 = pytaj("para_wspolny_pit_i_limity_2027", a2)
    w2 = d2["wynik"]
    m2 = akty(d2, "Dz.U. 2026 poz. 592", "M.P. 2026 poz. 1062")
    d3 = pytaj("dzialalnosc_nierejestrowana_limit_2027", {})
    stawka = f"{p1['stawka'] * 100:.2f}".replace(".", ",") + "%"
    return f"""# Przykładowa rozmowa

> Odpowiedzi serwera są prawdziwe: ten plik buduje `python scripts/zbuduj_rozmowe.py`, a test pilnuje, że jest aktualny.
> Słowa asystenta napisaliśmy sami, żeby pokazać, jak ma używać wyniku. To nie jest zapis rozmowy z konkretnym modelem.

## 1. Podatek na OKI

**Ty:** Mam na OKI średnio 150 tys. zł w polskich akcjach. Ile zapłacę podatku za 2027 rok?

{wywolanie("policz_oki_2027", a1, {"wynik": {"zwolnione": {"razem": w1["zwolnione"]["razem"]}, "podstawa_zl": w1["podstawa_zl"], "podatek_2027": {k: p1[k] for k in ("stawka", "do_zaplaty_zl", "artykul")}}, "stan_danych": d1["stan_danych"], "_meta": {"zrodla_dz_u": m1}})}
**Asystent:** Za 2027 rok zapłacisz **{zl(p1["do_zaplaty_zl"])}**. Pierwsze {zl(w1["zwolnione"]["razem"])} jest zwolnione, a od pozostałych {zl(w1["podstawa_zl"])} podatek wynosi {stawka}.
Podstawa: ustawa o osobistych kontach inwestycyjnych, {m1[0]["akt"]}, {p1["artykul"]}. Stan danych: {d1["stan_danych"]}. To obliczenie edukacyjne, a nie porada.

**Co się tu stało:** asystent nie mnożył sam. Przepisał kwotę, artykuł i datę z odpowiedzi serwera.

## 2. Wspólne rozliczenie

**Ty:** Zarabiam 20 tys. zł brutto, żona 6 tys. zł. Opłaca nam się wspólny PIT?

{wywolanie("para_wspolny_pit_i_limity_2027", a2, {"wynik": {k: w2[k] for k in ("pit_osobno", "pit_razem", "zyskujecie")}, "stan_danych": d2["stan_danych"], "_meta": {"zrodla_dz_u": m2, "zalozenia": d2["_meta"]["zalozenia"][:1]}})}
**Asystent:** Tak, zostanie Wam **{zl(w2["zyskujecie"])}** w roku. Osobno zapłacicie {zl(w2["pit_osobno"])} podatku, razem {zl(w2["pit_razem"])}.
Warunek: małżeństwo ze wspólnością majątkową. Podstawa: ustawa o PIT, {m2[0]["akt"]}, art. 6 ust. 2. Stan danych: {d2["stan_danych"]}. To obliczenie edukacyjne, a nie porada.

## 3. Gdy brakuje danych

**Ty:** Dorabiam bez firmy. Przekroczę limit?

{wywolanie("dzialalnosc_nierejestrowana_limit_2027", {}, {"isError": True, "tekst": d3["blad"]})}
**Asystent:** Nie policzę tego bez Twoich przychodów. Podaj, ile wpłynęło w każdym miesiącu od stycznia.

**Co się tu stało:** serwer nie wymyśla brakujących kwot. Zwraca błąd z opisem, czego brakuje.
"""


def main() -> int:
    t = tresc()
    if "--sprawdz" in sys.argv[1:]:
        ok = PLIK.exists() and PLIK.read_text(encoding="utf-8") == t
        print("OK" if ok else "Nieaktualne: uruchom python scripts/zbuduj_rozmowe.py")
        return 0 if ok else 1
    PLIK.write_text(t, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
