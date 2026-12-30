"""Dokumentacja docs/ (GitHub Pages): aktualna względem kodu, 43 karty, poprawny HTML, linki działają."""
import pathlib
import subprocess
import sys
from html.parser import HTMLParser

from finanse_pl_mcp.narzedzia import NARZEDZIA, PORTAL, SCIEZKI_PORTALU

REPO = pathlib.Path(__file__).resolve().parents[1]
DOCS = REPO / "docs"
PUSTE = {"meta", "link", "input", "br", "img", "hr"}


class _Parser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stos, self.bledy, self.hrefy, self.idy, self.src = [], [], [], set(), []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            assert a["id"] not in self.idy, f"zdublowane id {a['id']}"
            self.idy.add(a["id"])
        if tag == "a":
            self.hrefy.append(a.get("href"))
        if tag in ("script", "link"):
            self.src.append(a.get("src") or a.get("href"))
        if tag not in PUSTE:
            self.stos.append(tag)

    def handle_endtag(self, tag):
        if tag in PUSTE:
            return
        if not self.stos or self.stos[-1] != tag:
            self.bledy.append(f"</{tag}> przy {self.stos[-3:]}")
        else:
            self.stos.pop()


def _parsuj():
    p = _Parser()
    p.feed((DOCS / "index.html").read_text(encoding="utf-8"))
    return p


def test_docs_aktualne():
    p = subprocess.run([sys.executable, str(REPO / "scripts" / "zbuduj_docs.py"), "--sprawdz"], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr


def test_html_domkniety_i_32_kart():
    p = _parsuj()
    assert not p.bledy and not p.stos, (p.bledy, p.stos)
    assert {n["name"] for n in NARZEDZIA} <= p.idy


def test_linki_kotwice_pliki_i_portal():
    p = _parsuj()
    for h in p.hrefy:
        assert h, "pusty href"
        if h.startswith("#"):
            assert h[1:] in p.idy, h
        elif not h.startswith("https://"):
            assert (DOCS / h).exists(), h
    for s in p.src:
        assert (DOCS / s).exists(), s
    portal = {h for h in p.hrefy if h.startswith(PORTAL + "/")}
    assert portal == {f"{PORTAL}/{s}" for s in SCIEZKI_PORTALU.values()}
    assert sum(h.startswith(PORTAL + "/") for h in p.hrefy) == 128


def test_strona_bez_zasobow_z_sieci():
    tresc = (DOCS / "index.html").read_text(encoding="utf-8") + (DOCS / "style.css").read_text(encoding="utf-8")
    for zakazane in ("<script src=\"http", "@import", "fonts.googleapis", "//cdn.", " src=\"http"):
        assert zakazane not in tresc
    assert (DOCS / ".nojekyll").exists()


def test_przykladowa_rozmowa_ma_prawdziwe_liczby():
    sys.path.insert(0, str(REPO / "scripts"))
    import zbuduj_rozmowe as r
    assert r.PLIK.read_text(encoding="utf-8") == r.tresc(), "uruchom python scripts/zbuduj_rozmowe.py"
