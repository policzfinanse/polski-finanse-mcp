"""Wybór narzędzia do pytania zadanego zwykłym polskim językiem, bez sieci i bez losowości.

Dwie rzeczy w jednym miejscu:
- `opisz(NARZEDZIA)` dopisuje do opisu każdego narzędzia, kiedy go użyć, a kiedy sąsiada (dane/wybor_narzedzi.json),
- `wybierz(pytanie)` układa narzędzia od najlepiej pasującego. Służy testom opisów i klientom bez modelu językowego.
"""
from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from importlib import resources

_OGONKI = str.maketrans("ąćęłńóśźż", "acelnoszz")
_PUSTE = set("i a w z o u na do od za po ze we to sie czy jak ile mi mam moj moja moje jest co ma dla przez przy nie te ten ta tak "
             "gdy zeby jesli lub albo oraz juz bo mnie ci sa byc roku rok lat lata zl tys zlotych kiedy the "
             # ogólne słowa z pytań i opisów: same z siebie nie mówią, o co chodzi
             "co cos ktos ktory ktora ktore jaki jaka jakie taki takie tam tu teraz potem dalej jeszcze tylko nawet bardzo raczej wtedy "
             "dostan masz moge mozna chce chcial musze musi trzeba warto lepiej lepsze lepszy dobry dobra dobrze prosze pytani dzieki "
             "placa zaplac zostan kosztu wyjdzi wychod daje dac brac wziac jednej jedno jeden jedna innego inny inne innych calego razem "
             "poprze nowe nowa nowy stare stary liczy liczba wynik wybran podane kazdej kazdy samo sama sam gdzie wiec swoje twoje twoja "
             "twoj twojej ciebie cie was nam nas on ona oni jego jej ich pod nad bez tego tej tym byl bylo bedzie bede ma nic kto".split())


def dane() -> dict:
    return json.loads(resources.files(__package__).joinpath("dane/wybor_narzedzi.json").read_text(encoding="utf-8"))


def rdzenie(tekst: str) -> list[str]:
    """Małe litery, bez polskich znaków, kwoty jako liczby, słowo skrócone do rdzenia (polska odmiana)."""
    t = tekst.lower().translate(_OGONKI)
    t = re.sub(r"(\d)[ \u00a0](?=\d{3}\b)", r"\1", t)
    wynik = []
    for s in re.findall(r"\d+(?:/\d+)?|[a-z]+(?:-?\d+)?", t):
        s = s.replace("-", "")
        wynik.append(s if s[0].isdigit() or len(s) <= 4 else s[: max(4, min(6, len(s) - 2))])
    return wynik


@lru_cache(maxsize=1)
def _indeks():
    from .narzedzia import NARZEDZIA
    d, dok = dane(), {}
    for n in NARZEDZIA:
        w = d[n["name"]]
        frazy = [frozenset(rdzenie(f)) for f in w["slowa"].split(";")]
        slowa = {x for x in rdzenie(" ".join([w["kiedy"], w["slowa"], n["title"], n["name"].replace("_", " ")])) if x not in _PUSTE}
        dok[n["name"]] = (frazy, slowa)
    ile: dict[str, int] = {}
    for _, slowa in dok.values():
        for x in slowa:
            ile[x] = ile.get(x, 0) + 1
    return dok, {x: math.log(1 + len(dok) / k) for x, k in ile.items()}


def najmniej() -> float:
    """Poniżej tego progu zgadza się najwyżej jedno słowo, i to wspólne dla co najmniej dwóch narzędzi. Rośnie z liczbą narzędzi, tak jak waga słów."""
    return math.log(1 + len(_indeks()[0]) / 2) + 0.04


# Jak ludzie nazywają to samo w komentarzach. Lewa strona: wzorzec w pytaniu, prawa: słowa ze słownika narzędzi.
_SYNONIMY = [
    (r"\b(ibkr|trade republic|trading ?212|degiro|revolut)\b.*\b(podat|pit|rozlicz)|\b(podat|pit|rozlicz)\w*.*\b(ibkr|trade republic|trading ?212|degiro|revolut)\b", "rozliczyc gielde pit 38"),
    (r"\b(xtb|mbank|bossa|bos|dif|saxo|degiro|revolut|erste)\b.*\bczy\b", "ktory broker prowizja"),
    (r"\b(edo|coi|tos|rod|ros|ots)\w*\b.*\b(czy|vs)\b.*\b(edo|coi|tos|rod|ros|ots)\w*\b", "ktore obligacje kupic edo czy coi"),
    (r"\bs ?& ?p ?500|\bnasdaq|\bsp500|\bmsci\b", "ktory etf na sp500"),
    (r"\bikze\b.*(oplac|odlicz|zwrot|ryczalt|liniow|pit)|(oplac|odlicz|zwrot|ryczalt|liniow)\w*.*\bikze\b", "ulga ikze"),
    (r"(podpad|kwalifik|kategori|zwolni|bez limitu).*(oki|limit)|(oki|limit).*(podpad|kwalifik|kategori|zwolni)", "zwolnienie na oki dozwolone na oki"),
    (r"\bdlugo?w\b|\bdlugi\b", "splacac dlugi wyjsc z dlugow"),
    (r"\bkurs\w* (funta|dolara|euro|franka)", "kurs waluty kurs nbp"),
]


def wybierz(pytanie: str, ile: int = 3) -> list[tuple[str, float]]:
    """Najlepiej pasujące narzędzia z punktami. Pusta lista: żadne nie pasuje i lepiej dopytać."""
    dok, waga = _indeks()
    prog = najmniej()
    slowa = set(rdzenie(pytanie))
    for wzor, dodaj in _SYNONIMY:
        if re.search(wzor, pytanie.lower().translate(_OGONKI)):
            slowa |= set(rdzenie(dodaj))
    if re.search(r"\b(ots|ror|dor|tos|coi|edo|ros|rod)\d{4}\b", pytanie.lower()):
        slowa.add("kodser")
    if len(_miasta(pytanie)) >= 2:
        slowa.add("dwamia")
    punkty = []
    for nazwa, (frazy, wszystkie) in dok.items():
        p = sum(waga.get(x, 0) for x in slowa & wszystkie)
        for f in frazy:
            if f <= slowa:
                p += 1.5 * sum(waga.get(x, 0.3) for x in f) + len(f)
        if p >= prog:
            punkty.append((nazwa, round(p, 3)))
    return sorted(punkty, key=lambda x: (-x[1], x[0]))[:ile]


_MIASTA = ("warsz", "krak", "wrocl", "pozna", "gdans", "lodz", "lodzi", "lublin", "katow", "bialys", "szczec", "bydgo", "torun", "olszt",
           "rzesz", "kielc", "opol", "zielonej gor", "zielona gor", "gorzow")


def _miasta(pytanie: str) -> set[str]:
    t = pytanie.lower().translate(_OGONKI)
    return {("lodz" if m == "lodzi" else m[:7]) for m in _MIASTA if re.search(r"\b" + m, t)}


ZRODLO = "Źródło: policzfinanse.pl i akty prawne podane w odpowiedzi; samo wyliczenie, bez rekomendacji."


def opisy_en() -> dict:
    """Jedno zdanie po angielsku na narzędzie; ta sama treść jest w tabeli README_EN.md (pilnuje test)."""
    return json.loads(resources.files(__package__).joinpath("dane/opisy_en.json").read_text(encoding="utf-8"))


def opisz(narzedzia: list[dict]) -> None:
    """Dopisuje do opisów „Kiedy” i „Zamiast tego”; model widzi granicę między sąsiednimi narzędziami."""
    d, en = dane(), opisy_en()
    for n in narzedzia:
        w = d[n["name"]]
        if ZRODLO in n["description"]:
            continue
        n["description"] = n["description"].rstrip()
        if "Kiedy użyć:" not in n["description"]:   # `oblicz_od_celu` ma tę część wpisaną ręcznie
            n["description"] += f" Kiedy użyć: {w['kiedy']}."
            if w["nie"]:
                n["description"] += " Kiedy nie: " + "; ".join(f"{gdy}, wtedy `{inne}`" for inne, gdy in w["nie"].items()) + "."
        n["description"] += f" {ZRODLO} EN: {en[n['name']]}."


# ---------------------------------------------------------------- jednostki
_PROCENT = re.compile(r"(_proc|_pct|_pp)$|^(oprocentowanie|stopa|inflacja|marza|wzrost|waloryzacja|zwrot|prog_stopy|oplata_roczna|wskaznik_wart)")
_NIE_PROCENT = re.compile(r"zloty|_zl$|_mies$|_lat_temu|zwroty_realne|zwrot_podatku")
_MUSI_BYC_WIEKSZE = re.compile(r"^(oprocentowanie|stopa_zwrotu|stopa_etf|roczna_stopa_zwrotu|stopa_wyplaty)")


def _to_procent(pole: str, s: dict) -> bool:
    return s.get("type") in ("number", "integer") and bool(_PROCENT.search(pole)) and not _NIE_PROCENT.search(pole)


def dopisz_jednostki(narzedzia: list[dict]) -> None:
    """Każde pole ze stopą ma w opisie jednostkę i przykład, bo 0.065 zamiast 6.5 daje wynik 100 razy za mały."""
    for n in narzedzia:
        for pole, s in n["inputSchema"].get("properties", {}).items():
            if not _to_procent(pole, s) or "6.5 = 6,5%" in s.get("description", ""):
                continue
            jedn = "W punktach procentowych (1 = 1 pp)." if pole.endswith("_pp") else "W procentach (6.5 = 6,5%)."
            o = s.get("description", "").strip()
            s["description"] = (o + (" " if not o or o[-1] in ".!?" else ". ") + jedn).strip()


def sprawdz_jednostki(argumenty: dict) -> None:
    """Oprocentowanie 0.065 to prawie na pewno 6,5% zapisane ułamkiem: lepiej odmówić niż policzyć bzdurę."""
    for pole, x in argumenty.items():
        if _MUSI_BYC_WIEKSZE.search(pole) and isinstance(x, (int, float)) and not isinstance(x, bool) and 0 < abs(x) < 0.25:
            raise ValueError(f"{pole}: podaj w procentach, np. {round(x * 100, 4):g} zamiast {x:g}")
