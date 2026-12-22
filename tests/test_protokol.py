"""Testy protokołu MCP: JSON-RPC 2.0 w pamięci, prawdziwy proces po stdio i klient z oficjalnego SDK `mcp`."""
import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from finanse_pl_mcp import server
from finanse_pl_mcp.narzedzia import FUNKCJE

SRC = str(Path(__file__).resolve().parents[1] / "src")


def rpc(metoda, params=None, id_=1):
    m = {"jsonrpc": "2.0", "id": id_, "method": metoda}
    if params is not None:
        m["params"] = params
    return server.obsluz(m)


def test_initialize_negocjuje_wersje():
    r = rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}})
    assert r["result"]["protocolVersion"] == "2025-06-18"
    assert r["result"]["serverInfo"]["name"] == "finanse-pl-mcp"
    assert "tools" in r["result"]["capabilities"]
    r = rpc("initialize", {"protocolVersion": "1999-01-01"})
    assert r["result"]["protocolVersion"] in server.WERSJE


def test_rewizja_bezstanowa_2026_07_28():
    r = rpc("server/discover")
    assert "2026-07-28" in r["result"]["supportedVersions"]
    meta = {"_meta": {"io.modelcontextprotocol/protocolVersion": "2026-07-28"}}
    assert len(rpc("tools/list", meta)["result"]["tools"]) == len(FUNKCJE)
    zla = rpc("tools/list", {"_meta": {"io.modelcontextprotocol/protocolVersion": "2001-01-01"}})
    assert zla["error"]["code"] == server.INVALID_PARAMS


def test_tools_list_10_narzedzi_ze_schematami():
    tools = rpc("tools/list")["result"]["tools"]
    assert [t["name"] for t in tools] == list(FUNKCJE)
    for t in tools:
        assert t["description"] and t["inputSchema"]["type"] == "object"


def test_tools_call_wynik_i_structured_content():
    r = rpc("tools/call", {"name": "sprawdz_aktywo_w_oki", "arguments": {"aktywo": "BETA ETF S&P 500 PLN-Hedged"}})
    res = r["result"]
    assert res["isError"] is False
    assert res["structuredContent"]["wynik"]["koszyk"] == "bez zwolnienia"
    assert json.loads(res["content"][0]["text"])["wynik"]["koszyk"] == "bez zwolnienia"


def test_bledy_rpc_i_bledy_wejscia():
    assert rpc("nie/ma")["error"]["code"] == server.METHOD_NOT_FOUND
    assert rpc("tools/call", {"name": "nie_ma"})["error"]["code"] == server.INVALID_PARAMS
    r = rpc("tools/call", {"name": "policz_oki_2027", "arguments": {}})
    assert r["result"]["isError"] is True and "Błąd wejścia" in r["result"]["content"][0]["text"]
    assert json.loads(server.obsluz_linie("{zly json"))["error"]["code"] == server.PARSE_ERROR
    assert server.obsluz({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None
    assert rpc("ping")["result"] == {}
    paczka = json.loads(server.obsluz_linie(json.dumps([
        {"jsonrpc": "2.0", "id": 1, "method": "ping"}, {"jsonrpc": "2.0", "method": "notifications/initialized"}])))
    assert len(paczka) == 1


def test_prawdziwy_proces_stdio_z_polskimi_znakami():
    wiad = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25",
                                                                        "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
         "params": {"name": "sprawdz_aktywo_w_oki", "arguments": {"aktywo": "złoto ETC"}}},
    ]
    env = dict(os.environ, PYTHONPATH=SRC)
    p = subprocess.run([sys.executable, "-m", "finanse_pl_mcp"], input="\n".join(json.dumps(m) for m in wiad) + "\n",
                       capture_output=True, text=True, encoding="utf-8", env=env, timeout=30)
    linie = [json.loads(x) for x in p.stdout.splitlines() if x.strip()]
    assert [x["id"] for x in linie] == [1, 2, 3]          # powiadomienie bez odpowiedzi
    assert linie[2]["result"]["structuredContent"]["wynik"]["koszyk"] == "bez zwolnienia"
    assert "złoto" in linie[2]["result"]["structuredContent"]["wynik"]["zapytanie"]
    assert "gotowy" in p.stderr                             # logi na stderr, stdout czysty JSON


def test_oficjalny_klient_sdk_mcp():
    mcp = pytest.importorskip("mcp")
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    async def scenariusz():
        par = StdioServerParameters(command=sys.executable, args=["-m", "finanse_pl_mcp"],
                                    env=dict(os.environ, PYTHONPATH=SRC))
        async with stdio_client(par) as (r, w):
            async with ClientSession(r, w) as s:
                init = await s.initialize()
                tools = await s.list_tools()
                wynik = await s.call_tool("policz_oki_2027", {"srednia_bez_zwolnienia": 92296.94070933053})
                return init, tools, wynik

    init, tools, wynik = asyncio.run(scenariusz())
    assert init.serverInfo.name == "finanse-pl-mcp"
    assert len(tools.tools) == len(FUNKCJE)
    assert not wynik.isError
    assert wynik.structuredContent["wynik"]["podatek_2027"]["do_zaplaty_zl"] == 785
