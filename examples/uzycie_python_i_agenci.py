"""32 narzędzia finanse-pl w Pythonie i w agentach: bezpośrednio, Claude, ChatGPT (OpenAI) i Gemini.

    python examples/uzycie_python_i_agenci.py           # bez kluczy API: wywołanie wprost + symulacja pętli agenta
    python examples/uzycie_python_i_agenci.py claude    # ANTHROPIC_API_KEY, pip install anthropic
    python examples/uzycie_python_i_agenci.py openai    # OPENAI_API_KEY,    pip install openai
    python examples/uzycie_python_i_agenci.py gemini    # GEMINI_API_KEY,    pip install google-genai

Model ustawisz zmienną MODEL (domyślne nazwy niżej mogą się zestarzeć: sprawdź w dokumentacji dostawcy).
W każdym wariancie liczy ten sam kod (`finanse_pl_mcp.eksport.wywolaj`), model tylko wybiera narzędzie i parametry.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # działa też bez instalacji paczki

from finanse_pl_mcp.eksport import gemini_declarations, openai_tools, wywolaj  # noqa: E402
from finanse_pl_mcp.narzedzia import NARZEDZIA  # noqa: E402

PYTANIE = "Mam 150 tys. zł w polskich akcjach na OKI przez cały 2027 rok. Ile zapłacę podatku?"


def wprost() -> None:
    odp = wywolaj("policz_oki_2027", {"srednia_oki100": 150_000})
    print("Wprost:", odp["wynik"]["podatek_2027"]["do_zaplaty_zl"], "zł;", odp["zrodla"][0][:60], "…")


def symulacja_agenta() -> None:
    """Tak wygląda wywołanie narzędzia, które zwraca model (format OpenAI): nazwa + argumenty jako tekst JSON."""
    wywolanie = {"name": "porownaj_obligacje_skarbowe", "arguments": json.dumps({"kwota": 10_000, "horyzont_lata": 4})}
    odp = wywolaj(wywolanie["name"], json.loads(wywolanie["arguments"]))
    print("Agent (symulacja):", list(odp["wynik"])[:4], "…", odp["klauzula"][:50], "…")


def claude() -> None:
    import anthropic

    tools = [{"name": n["name"], "description": n["description"], "input_schema": n["inputSchema"]} for n in NARZEDZIA]
    klient = anthropic.Anthropic()
    model = os.environ.get("MODEL", "claude-sonnet-5-5")
    wiadomosci = [{"role": "user", "content": PYTANIE}]
    while True:
        r = klient.messages.create(model=model, max_tokens=2000, tools=tools, messages=wiadomosci)
        if r.stop_reason != "tool_use":
            print("".join(b.text for b in r.content if b.type == "text"))
            return
        wiadomosci.append({"role": "assistant", "content": r.content})
        wiadomosci.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": b.id, "content": json.dumps(wywolaj(b.name, b.input), ensure_ascii=False)}
            for b in r.content if b.type == "tool_use"]})


def openai() -> None:
    from openai import OpenAI

    klient = OpenAI()
    model = os.environ.get("MODEL", "gpt-5")
    wiadomosci = [{"role": "user", "content": PYTANIE}]
    while True:
        r = klient.chat.completions.create(model=model, messages=wiadomosci, tools=openai_tools())
        m = r.choices[0].message
        if not m.tool_calls:
            print(m.content)
            return
        wiadomosci.append(m)
        for w in m.tool_calls:
            wynik = wywolaj(w.function.name, json.loads(w.function.arguments or "{}"))
            wiadomosci.append({"role": "tool", "tool_call_id": w.id, "content": json.dumps(wynik, ensure_ascii=False)})


def gemini() -> None:
    from google import genai
    from google.genai import types

    klient = genai.Client()
    model = os.environ.get("MODEL", "gemini-2.5-flash")
    konfig = types.GenerateContentConfig(tools=[types.Tool(**{"function_declarations": gemini_declarations()["functionDeclarations"]})])
    tresc = [types.Content(role="user", parts=[types.Part(text=PYTANIE)])]
    while True:
        r = klient.models.generate_content(model=model, contents=tresc, config=konfig)
        if not r.function_calls:
            print(r.text)
            return
        tresc.append(r.candidates[0].content)
        tresc.append(types.Content(role="user", parts=[
            types.Part.from_function_response(name=w.name, response=wywolaj(w.name, dict(w.args or {})))
            for w in r.function_calls]))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # Windows: polskie znaki w konsoli
    except (AttributeError, ValueError):
        pass
    tryb = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if tryb == "demo":
        wprost()
        symulacja_agenta()
    else:
        {"claude": claude, "openai": openai, "gemini": gemini}[tryb]()
