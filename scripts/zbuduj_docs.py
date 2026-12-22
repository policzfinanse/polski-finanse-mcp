"""Generuje statyczną dokumentację pod GitHub Pages: docs/index.html (+ style.css, app.js, .nojekyll).

    python scripts/zbuduj_docs.py            # zapis do docs/
    python scripts/zbuduj_docs.py --sprawdz  # exit 1, gdy docs/ jest nieaktualne (CI, test)

Jedno źródło prawdy: schematy narzędzi (`narzedzia.NARZEDZIA`), przykładowe wejścia ze złotych testów
(`tests/test_v2.py`, słownik PRZYKLADY: każdy przykład ma tam sprawdzony wynik) i prawdziwe odpowiedzi narzędzi.
Zero zależności i zero zewnętrznych zasobów (fonty systemowe, bez CDN), więc strona działa offline.
"""
from __future__ import annotations

import html
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from finanse_pl_mcp import __version__  # noqa: E402
from finanse_pl_mcp.cli import _ALIAS_NARZEDZIA  # noqa: E402
from finanse_pl_mcp.narzedzia import FUNKCJE, NARZEDZIA, PORTAL, STAN_DANYCH, SCIEZKI_PORTALU  # noqa: E402

REPO_URL = "https://github.com/policzfinanse/polski-finanse-mcp"
e = lambda s: html.escape(str(s), quote=True)  # noqa: E731


def _przyklady() -> dict:
    spec = importlib.util.spec_from_file_location("_test_v2", REPO / "tests" / "test_v2.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return {k: v[0] for k, v in mod.PRZYKLADY.items()}


def _cli(nazwa: str, args: dict) -> str:
    czesci = ["finanse-pl", _ALIAS_NARZEDZIA.get(nazwa, nazwa)]
    for k, v in args.items():
        wart = json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else str(v)
        if isinstance(v, (list, dict)) or " " in wart:
            wart = "'" + wart + "'"
        czesci.append(f"--{k.replace('_', '-')} {wart}")
    return " ".join(czesci)


def _typ(s: dict) -> str:
    t = s.get("type", "")
    if "enum" in s:
        return f"{t}: " + " | ".join(map(str, s["enum"]))
    if t == "array":
        return f"lista ({s.get('items', {}).get('type', '')})"
    return t


def _parametry(schemat: dict) -> str:
    wiersze = []
    wym = set(schemat.get("required", []))
    for k, s in schemat.get("properties", {}).items():
        dom = json.dumps(s["default"], ensure_ascii=False) if "default" in s else ""
        znak = ' <b class="wym">wymagany</b>' if k in wym else ""
        wiersze.append(f"<tr><td><code>{e(k)}</code>{znak}</td>"
                       f"<td>{e(_typ(s))}</td><td>{e(dom)}</td><td>{e(s.get('description', ''))}</td></tr>")
    if not wiersze:
        return "<p class=\"male\">Bez parametrów.</p>"
    return ("<div class=\"tabela\"><table><thead><tr><th>parametr</th><th>typ</th><th>domyślnie</th><th>opis</th>"
            "</tr></thead><tbody>" + "".join(wiersze) + "</tbody></table></div>")


def _zaokr(x):
    """Do 6 miejsc: Python 3.12 sumuje ułamki dokładniej niż 3.10 i 3.11, a strona ma być identyczna na każdym."""
    if isinstance(x, float):
        return round(x, 6)
    if isinstance(x, dict):
        return {k: _zaokr(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_zaokr(v) for v in x]
    return x


def _karta(n: dict, nr: int, args: dict) -> str:
    nazwa = n["name"]
    odp = FUNKCJE[nazwa](args)
    link = f"{PORTAL}/{SCIEZKI_PORTALU[nazwa]}"
    wynik = json.dumps(_zaokr(odp["wynik"]), ensure_ascii=False, indent=2)
    zrodla = "".join(f"<li>{e(z)}</li>" for z in odp["zrodla"])
    szukaj = " ".join([nazwa, n.get("title", ""), n["description"], _ALIAS_NARZEDZIA.get(nazwa, "")]).lower()
    return f"""
<article class="karta" id="{e(nazwa)}" data-szukaj="{e(szukaj)}">
  <header>
    <span class="nr">{nr:02d}</span>
    <div>
      <h3>{e(n.get('title', nazwa))}</h3>
      <p class="nazwa"><code>{e(nazwa)}</code> · CLI: <code>finanse-pl {e(_ALIAS_NARZEDZIA.get(nazwa, nazwa))}</code></p>
    </div>
  </header>
  <p>{e(n['description'])}</p>
  <a class="przycisk" href="{e(link)}" rel="noopener">Policz w przeglądarce →</a>
  <details><summary>Parametry</summary>{_parametry(n['inputSchema'])}</details>
  <details><summary>Przykład: wywołanie i wynik</summary>
    <p class="male">Wejście (złoty test <code>tests/test_v2.py</code>):</p>
    <pre><code>{e(_cli(nazwa, args))}</code></pre>
    <pre><code>{e(json.dumps(args, ensure_ascii=False))}</code></pre>
    <p class="male">Pole <code>wynik</code> odpowiedzi:</p>
    <pre class="wynik"><code>{e(wynik)}</code></pre>
  </details>
  <details><summary>Podstawa prawna i źródła</summary><ul class="zrodla">{zrodla}</ul></details>
</article>"""


STYL = """:root{--papier:#F9F5FF;--kratka:#D9D3EE;--tusz:#26214F;--tusz2:#4B4675;--zakreslacz:#F5CB5C;--koral:#C8553D;--blok:#FFFFFF;
--font:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;--mono:ui-monospace,"Cascadia Code",Consolas,monospace}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;font:17px/1.55 var(--font);color:var(--tusz);background-color:var(--papier);
background-image:linear-gradient(var(--kratka) 1px,transparent 1px),linear-gradient(90deg,var(--kratka) 1px,transparent 1px);
background-size:24px 24px}
a{color:var(--tusz)}
.strona{max-width:980px;margin:0 auto;padding:24px 16px 64px}
.naglowek{padding:28px 0 8px}
.naglowek h1{font-size:clamp(28px,6vw,44px);line-height:1.1;margin:0 0 12px}
.zakr{background:linear-gradient(transparent 55%,var(--zakreslacz) 55%);padding:0 .1em}
.lead{font-size:clamp(17px,2.6vw,20px);color:var(--tusz2);margin:0 0 16px}
.tagi{display:flex;flex-wrap:wrap;gap:8px;padding:0;margin:0 0 8px;list-style:none}
.tagi li{background:var(--blok);border:1.5px solid var(--tusz);border-radius:999px;padding:2px 12px;font-size:14px}
nav.menu{display:flex;flex-wrap:wrap;gap:8px 18px;margin:12px 0 8px;font-weight:600}
section{margin-top:40px}
h2{font-size:clamp(22px,4.5vw,30px);margin:0 0 12px}
h2::before{content:"";display:inline-block;width:12px;height:12px;background:var(--koral);border-radius:50%;margin-right:10px;vertical-align:middle}
.kroki{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(260px,1fr))}
.blok,.karta{background:var(--blok);border:2px solid var(--tusz);border-radius:14px;padding:16px;box-shadow:4px 4px 0 var(--tusz)}
.blok h3{margin:0 0 8px;font-size:18px}
pre{background:#F3EFFC;border:1px solid var(--kratka);border-radius:10px;padding:12px;overflow-x:auto;font:14px/1.45 var(--mono);margin:8px 0;max-width:100%}
pre.wynik{max-height:420px}
code{font-family:var(--mono);font-size:.92em;overflow-wrap:anywhere}
.szukaj{position:sticky;top:0;z-index:2;background:var(--papier);padding:10px 0;border-bottom:2px solid var(--kratka)}
.szukaj input{width:100%;font:17px var(--font);padding:12px 14px;border:2px solid var(--tusz);border-radius:12px;background:var(--blok);color:var(--tusz)}
.szukaj input:focus{outline:3px solid var(--zakreslacz);outline-offset:2px}
.licznik{font-size:14px;color:var(--tusz2);margin:6px 2px 0}
.katalog{display:grid;gap:18px;margin-top:16px}
.karta header{display:flex;gap:12px;align-items:flex-start}
.karta .nr{font:700 22px var(--mono);color:var(--koral);min-width:2.2em}
.karta h3{margin:0;font-size:20px;line-height:1.25}
.nazwa{margin:4px 0 0;font-size:14px;color:var(--tusz2)}
.przycisk{display:inline-block;margin:4px 0 8px;padding:10px 16px;background:var(--tusz);color:#fff;border-radius:10px;font-weight:700;text-decoration:none;min-height:44px}
.przycisk:hover,.przycisk:focus{background:var(--koral);color:#fff}
details{border-top:1px dashed var(--kratka);padding:8px 0}
summary{cursor:pointer;font-weight:700;min-height:32px;padding-top:4px}
.tabela{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{border-bottom:1px solid var(--kratka);padding:6px 8px;text-align:left;vertical-align:top}
.wym{color:var(--koral);font-size:12px}
.male{font-size:14px;color:var(--tusz2);margin:8px 0 0}
.zrodla{font-size:14px;padding-left:20px}
.ukryta{display:none}
footer{margin-top:48px;font-size:14px;color:var(--tusz2)}
.klauzula{border-left:4px solid var(--koral);padding:8px 12px;background:var(--blok)}
@media (max-width:480px){body{font-size:16px}.strona{padding:12px 12px 48px}.blok,.karta{padding:14px;box-shadow:3px 3px 0 var(--tusz)}}
"""

SKRYPT = """(function(){var p=document.getElementById('szukaj'),k=[].slice.call(document.querySelectorAll('.karta')),
l=document.getElementById('licznik');function f(){var q=(p.value||'').toLowerCase().trim().split(/\\s+/),n=0;
k.forEach(function(c){var t=c.getAttribute('data-szukaj'),ok=q.every(function(s){return t.indexOf(s)>-1});
c.classList.toggle('ukryta',!ok);if(ok)n++});l.textContent=n+' z '+k.length+' narzędzi'}p.addEventListener('input',f);f()})();
"""


def strona() -> str:
    przyklady = _przyklady()
    karty = "".join(_karta(n, i, przyklady[n["name"]]) for i, n in enumerate(NARZEDZIA, 1))
    from finanse_pl_mcp.narzedzia import KLAUZULA
    return f"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>polski-finanse-mcp: {len(NARZEDZIA)} narzędzia polskich finansów osobistych 2027</title>
<meta name="description" content="Deterministyczny serwer MCP i CLI: OKI, IKE, IKZE, obligacje skarbowe, PPK, PIT-38 i inne. Źródła w każdej odpowiedzi.">
<link rel="stylesheet" href="style.css">
</head>
<body>
<div class="strona">
<header class="naglowek">
  <h1>polski-finanse-mcp <span class="zakr">2027</span></h1>
  <p class="lead">{len(NARZEDZIA)} deterministycznych wyliczeń polskich finansów osobistych dla Claude, ChatGPT, Gemini i terminala.
  Każda odpowiedź podaje artykuł ustawy, stan danych i klauzulę. Wersja {e(__version__)}, stan danych {e(STAN_DANYCH)}.</p>
  <ul class="tagi"><li>zero zależności</li><li>zero sieci</li><li>zero danych osobowych</li><li>MIT</li></ul>
  <nav class="menu"><a href="#start">Start w 60 sekund</a><a href="#katalog">{len(NARZEDZIA)} narzędzia</a><a href="#testy">Metodologia testów</a>
  <a href="{REPO_URL}">GitHub</a><a href="{e(PORTAL)}">Kalkulatory w przeglądarce</a></nav>
</header>

<section id="start">
  <h2>Start w 60 sekund</h2>
  <div class="kroki">
    <div class="blok"><h3>Claude Desktop</h3>
      <p class="male">Ustawienia → Developer → Edit Config, potem restart:</p>
      <pre><code>{{
  "mcpServers": {{
    "finanse-pl": {{
      "command": "uvx",
      "args": ["polski-finanse-mcp"]
    }}
  }}
}}</code></pre>
      <p class="male">Działa po publikacji paczki na PyPI; do tego czasu wariant z gita z bloku „uvx / pip”.</p></div>
    <div class="blok"><h3>uvx / pip</h3>
      <pre><code>uvx polski-finanse-mcp
pip install polski-finanse-mcp</code></pre>
      <p class="male">Przed publikacją na PyPI: <code>uvx --from git+{REPO_URL} polski-finanse-mcp</code></p>
      <p class="male">Claude Code: <code>claude mcp add finanse-pl -- uvx polski-finanse-mcp</code></p></div>
    <div class="blok"><h3>CLI w terminalu</h3>
      <pre><code>finanse-pl lista
finanse-pl oki --srednia-oki100 150000
finanse-pl pomoc obligacje
finanse-pl http --port 8765</code></pre>
      <p class="male">ChatGPT i Gemini: gotowe schematy w <a href="{REPO_URL}/tree/main/schemas"><code>schemas/</code></a>.</p></div>
  </div>
</section>

<section id="katalog">
  <h2>{len(NARZEDZIA)} narzędzia</h2>
  <div class="szukaj"><label for="szukaj" class="male">Szukaj po nazwie, temacie albo słowie (np. „obligacje”, „PPK”, „dywidenda”):</label>
    <input id="szukaj" type="search" placeholder="Szukaj narzędzia…" autocomplete="off">
    <p class="licznik" id="licznik" aria-live="polite"></p></div>
  <div class="katalog">{karty}
  </div>
</section>

<section id="testy">
  <h2>Metodologia testów</h2>
  <div class="kroki">
    <div class="blok"><h3>Złote testy z ustawy</h3><p>Przypadki policzone ręcznie z tekstu ustaw (OKI Dz.U. 2026 poz. 1098, PIT, PPK) i tabel MF
      obligacji. Każdy przykład na tej stronie pochodzi z takiego testu i ma sprawdzony wynik.</p></div>
    <div class="blok"><h3>Zero sieci</h3><p>Narzędzia liczą lokalnie z danych w paczce. Nic nie wysyłają i niczego nie pobierają w trakcie
      wyliczenia, więc wynik jest powtarzalny co do grosza.</p></div>
    <div class="blok"><h3>Zero danych osobowych</h3><p>Wejście to kwoty i stopy, nie imiona ani numery kont. Serwer nie zapisuje
      zapytań, logi idą tylko na stderr.</p></div>
    <div class="blok"><h3>Fuzzing 10 000 wejść</h3><p>Skrajne i złośliwe dane (NaN, nieskończoność, listy zamiast liczb): zawsze komunikat
      walidacji, nigdy ujemny podatek ani NaN w odpowiedzi. CI na Pythonie 3.10–3.12.</p></div>
  </div>
</section>

<footer>
  <p class="klauzula">{e(KLAUZULA)}</p>
  <p>Strona wygenerowana przez <code>python scripts/zbuduj_docs.py</code> z kodu narzędzi. <a href="{REPO_URL}">Kod źródłowy</a> · licencja MIT.</p>
</footer>
</div>
<script src="app.js"></script>
</body>
</html>
"""


def pliki() -> dict[str, str]:
    return {"index.html": strona(), "style.css": STYL, "app.js": SKRYPT, ".nojekyll": ""}


def main(argv) -> int:
    cel = REPO / "docs"
    sprawdz = "--sprawdz" in argv
    zle = []
    for nazwa, tresc in pliki().items():
        p = cel / nazwa
        if sprawdz:
            if not p.exists() or p.read_text(encoding="utf-8") != tresc:
                zle.append(nazwa)
        else:
            p.write_text(tresc, encoding="utf-8", newline="\n")
            print(p.relative_to(REPO))
    if zle:
        print("Nieaktualne w docs/:", ", ".join(zle), "→ python scripts/zbuduj_docs.py", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
