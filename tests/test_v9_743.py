"""Trzy narzędzia v9, blok `_meta`, rejestr aktów i pytania z życia przez JSON-RPC."""
import json
import re
from pathlib import Path

import eval_scenariusze as E
import pytest
import pytania_na_slepo
from finanse_pl_mcp import server
from finanse_pl_mcp.narzedzia import FUNKCJE as F, NARZEDZIA
from finanse_pl_mcp.narzedzia_v9 import zyj_z_kont
from scenariusze_zyciowe import przypadki

REJESTR = json.loads((Path(__file__).parent / "akty_sejm.json").read_text(encoding="utf-8"))
B = dict(wolne_mies=1500, wydatki_mies=4000, gotowka=12000, praca="etat_z_ppk", pit_proc=12, na_kiedy="emerytura")
IKZE, IKE = 12039.6, 30099
# te same 25 profili i kwoty co test strony „W jakiej kolejności” (policzone ręcznie z limitów 2027)
PROFILE = [
    ({}, [("ikze", IKZE), ("ike", 5960.4)], IKZE * .12 + 5960.4 * .0152), ({"pit_proc": 32}, [("ikze", IKZE), ("ike", 5960.4)], IKZE * .32 + 5960.4 * .0152), ({"gotowka": 0}, [("poduszka", 12000), ("ikze", 6000)], 720),
    ({"gotowka": 6000}, [("poduszka", 6000), ("ikze", 12000)], 1440), ({"drogi_dlug": 6000}, [("dlug", 6000), ("ikze", 12000)], 2520), ({"drogi_dlug": 6000, "gotowka": 0}, [("dlug", 6000), ("poduszka", 12000)], 1080), ({"drogi_dlug": 50000}, [("dlug", 18000)], 3240),
    ({"praca": "etat_bez_ppk"}, [("ppk", 2092.8), ("ikze", IKZE), ("ike", 3867.6)], 12 * 120 * .88 + 240 + 1444.752 + 3867.6 * .0152), ({"praca": "etat_bez_ppk", "gotowka": 0}, [("poduszka", 12000), ("ppk", 697.6), ("ikze", 5302.4)], 4 * 120 * .88 + 240 + 5302.4 * .12),
    ({"praca": "etat_bez_ppk", "wolne_mies": 100}, [("ikze", 1200)], 144), ({"praca": "firma", "pit_proc": 19, "gotowka": 24000}, [("ikze", 18000)], 3420), ({"praca": "firma", "pit_proc": 19}, [("poduszka", 12000), ("ikze", 6000)], 1140),
    ({"praca": "firma", "pit_proc": 19, "gotowka": 24000, "wolne_mies": 5000}, [("ikze", 18059.4), ("ike", IKE), ("oki", 11841.6)], 18059.4 * .19 + (IKE + 11841.6) * .0152), ({"wolne_mies": 12000}, [("ikze", IKZE), ("ike", IKE), ("oki", 100000), ("zwykle", 1861.4)], 1444.752 + 130099 * .0152),
    ({"wolne_mies": 7000, "znosze_spadki": False}, [("ikze", IKZE), ("ike", IKE), ("oki", 25000), ("zwykle", 16861.4)], 1444.752 + 55099 * .0076), ({"na_kiedy": "3_do_10_lat"}, [("oki", 18000)], 273.6), ({"na_kiedy": "do_3_lat", "wolne_mies": 3000}, [("oki", 25000), ("zwykle", 11000)], 190),
    ({"saldo_kredytu": 3e5, "wolne_mies": 12000}, [("ikze", IKZE), ("ike", IKE), ("oki", 100000), ("kredyt", 1861.4)], 1444.752 + 130099 * .0152 + 1861.4 * .07), ({"saldo_kredytu": 3e5, "oprocentowanie_kredytu": 9}, [("kredyt", 18000)], 1620),
    ({"saldo_kredytu": 5000, "oprocentowanie_kredytu": 9}, [("kredyt", 5000), ("ikze", IKZE), ("ike", 960.4)], 450 + 1444.752 + 960.4 * .0152), ({"saldo_kredytu": 3e5, "oprocentowanie_kredytu": 2, "wolne_mies": 12000}, [("ikze", IKZE), ("ike", IKE), ("oki", 100000), ("zwykle", 1861.4)], 1444.752 + 130099 * .0152),
    ({"saldo_kredytu": 3e5, "oprocentowanie_kredytu": 6, "znosze_spadki": False}, [("kredyt", 18000)], 1080), ({"saldo_kredytu": 3e5, "oprocentowanie_kredytu": 5, "na_kiedy": "do_3_lat"}, [("kredyt", 18000)], 900),
    ({"drogi_dlug": 3000, "drogi_dlug_proc": 12, "saldo_kredytu": 4000, "oprocentowanie_kredytu": 15}, [("dlug", 4000), ("dlug", 3000), ("ikze", 11000)], 2280), ({"wolne_mies": 0}, [], 0)]


@pytest.mark.parametrize("zmiana,kroki,zysk", PROFILE)
def test_kolejnosc_krokow_jak_na_stronie(zmiana, kroki, zysk):
    a = {**B, "drogi_dlug_proc": 18, **zmiana}
    if a["praca"] == "etat_bez_ppk":
        a["brutto_mies"] = 8000
    w = F["kolejnosc_krokow_2027"](a)["wynik"]
    assert [k["id"] for k in w["kroki"]] == [k for k, _ in kroki]
    assert [k["kwota_w_2027"] for k in w["kroki"]] == pytest.approx([x for _, x in kroki], abs=0.01)
    assert w["zysk_w_roku_razem"] == pytest.approx(zysk, abs=0.01) and sum(k["kwota_w_2027"] for k in w["kroki"]) == pytest.approx(12 * a["wolne_mies"], abs=0.02)


def _zyj(konta, koszty, wiek, wyd, zus=0, wz=65, zwrot=0.0, **k):
    return zyj_z_kont({"zwykle": 0, "oki": 0, "ike": 0, "ikze": 0, **konta}, {"zwykle": 0, "ike": 0, **koszty}, wiek, 95, wyd, zus, wz, 0, zwrot, 0.0, False, **k)


def test_podatki_przy_wyplacie_policzone_na_kartce():
    # IKE przed 60: połowa konta to zysk, więc z każdej wypłaty idzie 9,5%; 10 lat po 12 000 zł na rękę
    w = _zyj({"ike": 1e6}, {"ike": 5e5}, 50, 1000, zus=1000, wz=60)
    assert w["podatki"] == pytest.approx(120000 / 0.905 * 0.095) and w["przed_czasem"] == pytest.approx(120000 / 0.905) and w["zostaje"] == pytest.approx(1e6 - 120000 / 0.905)
    # to samo od 60 lat: bez podatku
    assert _zyj({"ike": 1e6}, {"ike": 5e5}, 60, 1000, zus=1000)["podatki"] == 0
    # IKZE od 65: 10% od całości
    assert _zyj({"ikze": 1e6}, {}, 65, 1000, zus=0, wz=75)["podatki"] == pytest.approx(360000 / 9)
    # IKZE przed 65: zwrot całego konta, 60 000 zł wg skali = 3600 zł
    w = _zyj({"ikze": 60000}, {}, 64, 1000, zus=1000)
    assert w["podatki"] == 3600 and w["przed_czasem"] == 60000 and w["zostaje"] == pytest.approx(60000 - 3600 - 12000)


BAZA = {"wiek": 45, "zwykle": 300000, "ike": 200000, "ikze": 80000, "wplata_mies": 4000, "wydatki_mies": 6000, "zus_na_reke_mies": 2800}


def _wiek(**k):
    return F["wczesniejsza_emerytura_45_95_pl"]({**BAZA, **k})["wynik"]


def test_wczesniejsze_odejscie_zachowuje_sie_rozsadnie():
    w = _wiek()
    n = w["najwczesniej_w_wieku"]
    assert w["pieniadze_koncza_sie_w_wieku"] is None and _wiek(wiek_odejscia=n - 1)["pieniadze_koncza_sie_w_wieku"] < 95   # rok wcześniej już nie starcza
    assert w["najwczesniej_gdy_krach_35_proc_w_pierwszym_roku"] > n
    assert _wiek(wydatki_mies=7000)["najwczesniej_w_wieku"] > n > _wiek(zwykle=700000)["najwczesniej_w_wieku"]
    assert _wiek(skladka_nfz_mies=0)["zostaje_w_wieku_95_lat"] > 0 and _wiek(zus_na_reke_mies=0)["najwczesniej_w_wieku"] > n
    assert _wiek(wydatki_mies=60000)["najwczesniej_w_wieku"] is None
    with pytest.raises(ValueError):
        F["wczesniejsza_emerytura_45_95_pl"]({"wiek": 50, "wydatki_mies": 5000})


def test_przerwa_przez_caly_rok_zabiera_cala_pensje():
    w = F["przerwa_w_pracy_pl"]({"brutto_mies": 10000, "miesiecy": 12, "wydatki_mies": 5000, "inne_wplywy_mies": 9000})["wynik"]
    pensja = F["anatomia_pensji_klin_pl"]({"brutto_mies": 10000})["wynik"]["rok"]
    assert w["mniej_na_reke_w_roku"] == pytest.approx(pensja["na_reke"], abs=0.01) and w["mniej_w_zus"] == pytest.approx(120000 * .1952) and w["potrzebujesz_na_przerwe"] == 0


def test_kazda_odpowiedz_ma_meta_z_prawdziwymi_aktami():
    zle, widziane = [], set()
    for p in przypadki():
        d = server.wywolaj_narzedzie(p["narzedzie"], p["argumenty"])["structuredContent"]
        cytaty = {f"{'DU' if w[0] == 'D' else 'MP'}/{r}/{n}" for w, r, n in re.findall(r"(Dz\. ?U\.|M\. ?P\.) (?:z )?(20\d\d)(?: r\.)? poz\. (\d+)", json.dumps(d, ensure_ascii=False))}
        meta = {a["url"].split("/acts/")[1] for a in d["_meta"]["zrodla_dz_u"]}
        widziane |= cytaty
        if not cytaty <= set(REJESTR) or not meta <= cytaty or d["_meta"]["ostrzezenie_edukacyjne"] != d["klauzula"]:
            zle.append((p["narzedzie"], cytaty - set(REJESTR)))
    assert not zle and len(widziane) >= 15


def test_cytowane_akty_sa_w_rejestrze_sejmu():
    import importlib.util
    s = importlib.util.spec_from_file_location("akty", Path(__file__).parents[1] / "scripts" / "sprawdz_akty.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    assert m.cytowane() <= set(REJESTR)
    # tytuł w rejestrze musi pasować do nazwy, którą podajemy obok numeru
    for akt, slowo in {"DU/2026/592": "dochodowym od osób fizycznych", "DU/2026/1098": "osobistych kontach inwestycyjnych", "DU/2026/192": "pracowniczych planach", "DU/2026/478": "od spadków", "DU/2026/1474": "ubezpiecz", "MP/2026/1081": "indywidualne konto emery", "MP/2026/1062": "indywidualne konto zabez"}.items():
        assert slowo in REJESTR[akt]["tytul"], akt


def test_odpowiedz_z_bledem_nie_udaje_wyniku():
    o = server.obsluz({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "przerwa_w_pracy_pl", "arguments": {}}})
    assert o["result"]["isError"]


@pytest.mark.parametrize("od", range(0, 550, 55))
def test_pytania_z_zycia_co_do_zlotowki(od):
    zle = [(p["pytanie"], b) for p in przypadki()[od:od + 55] if (b := E.ocen(p))]
    assert not zle


def test_pytan_jest_550_i_kazde_inne():
    assert len({p["pytanie"] for p in przypadki()}) == 550 and {p["narzedzie"] for p in przypadki()} <= {n["name"] for n in NARZEDZIA}


def test_wyrocznia_nie_korzysta_z_serwera():
    assert "finanse_pl_mcp" not in (Path(__file__).parent / "wyrocznia_ustaw.py").read_text(encoding="utf-8")


def test_dobor_na_nowych_slowach_nie_gorszy_niz_przy_pierwszym_pomiarze():
    pierwsze, trzy, _ = pytania_na_slepo.wynik()
    assert pierwsze >= 29 and trzy >= 38      # 58% i 76%: uczciwy pomiar bez dopasowania słownika


def test_przerwa_na_pol_roku_zgodna_z_osobnym_rachunkiem_z_ustawy():
    import wyrocznia_ustaw as W
    for brutto, m in ((8000, 6), (15000, 3), (30000, 9)):
        w = F["przerwa_w_pracy_pl"]({"brutto_mies": brutto, "miesiecy": m, "wydatki_mies": 5000})["wynik"]
        ma = W.etat_rok(2027, brutto)["netto"] - W.etat_rok(2027, brutto * W.F(12 - m, 12))["netto"]
        assert w["mniej_na_reke_w_roku"] == pytest.approx(float(ma), abs=1)
