"""Audyt przed publikacją: czy repo i paczka nadają się do pokazania publicznie. Exit 1 = nie publikuj.

    python scripts/audyt_publikacji.py            # pliki repo, dist/ i odpowiedzi wszystkich narzędzi
    python scripts/audyt_publikacji.py --historia # dodatkowo sekrety i maile w całej historii gita

Sprawdza: sekrety i tokeny, ścieżki użytkownika, prywatne maile, nazwy prywatnych projektów, zakazane frazy, długie
myślniki oraz pola `zrodlo` i `uwaga` w każdej odpowiedzi.
"""
from __future__ import annotations

import re
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MAIL_OK = {"kontakt@policzfinanse.pl"}
UWAGA = "Obliczenie edukacyjne, nie porada inwestycyjna ani podatkowa"
SEKRET = re.compile(r"gh[pousr]_[A-Za-z0-9]{20}|github_pat_\w{20}|sk-[A-Za-z0-9_-]{20}|pypi-[A-Za-z0-9_-]{20}|AKIA[0-9A-Z]{16}|AIza[\w-]{30}"
                    r"|xox[bap]-\w|BEGIN [A-Z ]*PRIVATE KEY|(?:api[_-]?key|secret|passw(?:or)?d|token)\s*[=:]\s*['\"][^'\"\s]{12,}", re.I)
SCIEZKA = re.compile(r"[A-Z]:[\\/]+Users[\\/]+(?!TWOJ|<|\.\.\.)\w+|/[ch]/Users/\w+|(?<!www\.ecb\.europa\.eu)/(?:home|Users)/(?!runner)\w+/", re.I)
MAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}", re.I)
# sklejone z kawałków, żeby ten plik sam nie był trafieniem
PROJEKT = re.compile("|".join(("ai-" + "finanse-lab", "system-" + "finansowy", "baza-" + "danych-pl")), re.I)
FRAZA = re.compile("|".join(("po " + "inżyniersku", r"\bdorad" + r"ztwo\b", "System " + "Finansowy Polaka", "bez " + "zgadywania", "w " + "dzisiejszych złotych",
                             r"\bOKI " + r"25\b", chr(0x2014))), re.I)
# nazwa towarzystwa funduszy; AgioFunds jest emitentem ETF-ów BETA z porównywarki
TFI = re.compile(r"\b(?!AgioFunds|Fundusz)[A-ZŁŚŻ][\w&-]+ TFI\b|\bTFI (?!kontra)[A-ZŁŚŻ]{3,}\b")
WZORCE = {"nazwa TFI": TFI, "sekret": SEKRET, "ścieżka użytkownika": SCIEZKA, "prywatny projekt": PROJEKT, "zakazana fraza": FRAZA}


def skanuj(nazwa: str, dane: bytes, tylko_sekrety: bool = False) -> list:
    if b"\0" in dane[:4096]:
        return []
    tekst, zle = dane.decode("utf-8", "replace"), []
    for co, wz in WZORCE.items():
        if tylko_sekrety and co != "sekret":
            continue
        zle += [f"{co}: {nazwa}:{tekst.count(chr(10), 0, m.start()) + 1}: {m.group(0)[:24]!r}" for m in wz.finditer(tekst)]
    return zle + [f"mail: {nazwa}: {m}" for m in MAIL.findall(tekst) if m.lower() not in MAIL_OK]


def _git(*a) -> bytes:
    return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, check=True).stdout


def pliki_repo() -> list:
    nazwy = _git("ls-files", "-z", "--cached", "--others", "--exclude-standard").decode().split("\0")
    return [REPO / n for n in nazwy if n and (REPO / n).is_file()]


def audyt_plikow() -> list:
    zle = []
    for p in pliki_repo():
        zle += _archiwum(p) if p.suffix == ".zip" else skanuj(p.relative_to(REPO).as_posix(), p.read_bytes())
    return zle


def _archiwum(p: Path) -> list:
    if p.name.endswith(".tar.gz"):
        with tarfile.open(p) as t:
            wpisy = [(m.name, t.extractfile(m).read()) for m in t.getmembers() if m.isfile()]
    else:
        with zipfile.ZipFile(p) as z:
            wpisy = [(n, z.read(n)) for n in z.namelist() if not n.endswith("/")]
    zle = []
    for n, dane in wpisy:
        if re.search(r"(^|/)(\.env|\.git/|wrangler\.toml|.*\.(pem|key|sqlite|db))", n):
            zle.append(f"plik nie do publikacji: {p.name}/{n}")
        zle += skanuj(f"{p.name}/{n}", dane)
    return zle


def audyt_paczek() -> list:
    return [z for p in sorted((REPO / "dist").glob("*")) if p.name.endswith((".whl", ".tar.gz")) for z in _archiwum(p)]


def audyt_odpowiedzi() -> list:
    sys.path[:0] = [str(REPO / "src"), str(REPO / "tests")]
    from finanse_pl_mcp.narzedzia import FUNKCJE
    from test_v2 import PRZYKLADY
    zle = [f"brak przykładu dla narzędzia: {n}" for n in FUNKCJE if n not in PRZYKLADY]
    for n, (args, _) in PRZYKLADY.items():
        d = FUNKCJE[n](args)
        if d.get("uwaga") != UWAGA:
            zle.append(f"zła albo brakująca `uwaga`: {n}")
        if not isinstance(d.get("zrodlo"), str) or not 10 <= len(d["zrodlo"]) <= 400:
            zle.append(f"brakujące albo za długie `zrodlo`: {n} ({len(d.get('zrodlo') or '')} znaków)")
        zle += [f"odpowiedź {z}" for z in skanuj(n, repr(d).encode())]
    return zle


def audyt_historii() -> list:
    zle = set()
    for w in _git("rev-list", "--objects", "--all").decode().splitlines():
        h, _, nazwa = w.partition(" ")
        if nazwa and "." in nazwa and not nazwa.endswith((".zip", ".png")):
            zle.update(skanuj(f"historia {nazwa}", _git("cat-file", "-p", h), tylko_sekrety=True))
    autorzy = set(_git("log", "--all", "--format=%ae%n%ce").decode().split())
    return sorted(zle) + [f"mail autora commita: {a}" for a in autorzy if a not in MAIL_OK]


def audyt_nowych_commitow() -> list:
    """Wszystko, co push HEAD dołoży do publicznego `origin/main`, także wersje plików z commitów po drodze."""
    zle = set()
    for w in _git("rev-list", "--objects", "origin/main..HEAD").decode().splitlines():
        h, _, nazwa = w.partition(" ")
        if "." in nazwa and not nazwa.endswith((".zip", ".png")) and not nazwa.endswith(("audyt_publikacji.py", "test_wydanie.py")):
            zle.update(skanuj(f"commit po drodze {nazwa}", _git("cat-file", "-p", h)))
    return sorted(zle)


def main(argv=None) -> int:
    kroki = {"pliki repo": audyt_plikow, "paczki w dist/": audyt_paczek, "odpowiedzi narzędzi": audyt_odpowiedzi}
    if "--historia" in (sys.argv[1:] if argv is None else argv):
        kroki["historia gita"] = audyt_historii
    if "--push" in (sys.argv[1:] if argv is None else argv):
        kroki["push HEAD"] = audyt_nowych_commitow
    razem = 0
    for nazwa, f in kroki.items():
        zle = f()
        razem += len(zle)
        print(f"{'OK  ' if not zle else 'ŹLE '} {nazwa}" + "".join(f"\n     {z}" for z in zle[:40]))
    print("Można publikować." if not razem else f"NIE publikuj: {razem} uwag.")
    return 1 if razem else 0


if __name__ == "__main__":
    raise SystemExit(main())
