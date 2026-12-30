from __future__ import annotations

import json
import math
from datetime import date, timedelta
from pathlib import Path

REGULY = json.loads(Path(__file__).with_name("reguly.json").read_text(encoding="utf-8"))
EMERYTURY = json.loads(Path(__file__).with_name("emerytury.json").read_text(encoding="utf-8"))
DODATKI = json.loads(Path(__file__).with_name("dodatki.json").read_text(encoding="utf-8"))
ODSETKI = json.loads(Path(__file__).with_name("odsetki.json").read_text(encoding="utf-8"))


class BladDanych(ValueError):
    """Dane spoza zakresu pakietu albo niemożliwe."""


def stale_roku(rok) -> list[dict]:
    """każda stała z jednego roku: moduł, nazwa, wartość, podstawa prawna, data obowiązywania i adres źródła"""
    plik = Path(__file__).with_name("lata") / f"{rok}.json"
    _wymagaj(str(rok).replace("_H1", "").isdigit() and plik.exists(), f"brak stałych na rok {rok}")
    return json.loads(plik.read_text(encoding="utf-8"))["stale"]


def _wymagaj(warunek: bool, opis: str) -> None:
    if not warunek:
        raise BladDanych(opis)


def _r(modul: str, rok: int | str) -> dict:
    d = REGULY[modul].get(str(rok))
    _wymagaj(bool(d), f"brak reguł {modul} na rok {rok}")
    return d | DODATKI.get(modul, {}).get(str(rok), {})


def _lata(modul: str) -> list[int]:
    return sorted(int(r) for r, d in REGULY[modul].items() if r.isdigit() and d)


def _najnowsze(modul: str, rok: int | None = None) -> dict:
    """zasady z ostatniego roku w danych; z `rok`: z tego roku albo z ostatniego wcześniejszego"""
    lata = [r for r in _lata(modul) if rok is None or r <= rok]
    _wymagaj(bool(lata), f"brak reguł {modul} na rok {rok}")
    return REGULY[modul][str(lata[-1])]


def _gr(x: float) -> float:
    """do grosza, połówka w górę; liczby ujemne symetrycznie"""
    w = math.floor(abs(x) * 100 + 0.5 + 1e-7) / 100
    return -w if x < 0 and w > 0 else w


def _dodaj(s: list, x: float) -> None:
    """s = [suma, resztka zgubiona przy dodawaniu], |x| nie większe od sumy; bez resztki setki rat gubią ułamki grosza"""
    t = s[0] + x
    s[1] += (s[0] - t) + x
    s[0] = t


def _suma(xs) -> float:
    s = [0.0, 0.0]
    for x in xs:
        _dodaj(s, x)
    return s[0] + s[1]


def _gr_sumy(x: float) -> float:
    """suma setek rat: najpierw bez śladu po dodawaniu liczb zmiennoprzecinkowych, potem do grosza, żeby równe pół grosza zawsze szło w górę"""
    return _gr(math.copysign(math.floor(abs(x) * 1e8 + 0.5) / 1e8, x))


def _gr_gora(x: float) -> float:
    return math.ceil(x * 100 - 1e-7) / 100 if x > 0 else 0.0


def _gr_dol(x: float) -> float:
    """najwyżej tyle, ile pozwala przepis: do grosza w dół"""
    return math.floor(x * 100 + 1e-6) / 100


def _zl(x: float) -> int:
    """do pełnych złotych, od 50 groszy w górę"""
    return math.floor(x + 0.5 + 1e-7) if x > 0 else 0


def _proc(x: float) -> float:
    w = math.floor(abs(x) * 1e4 + 0.5 + 1e-7) / 1e4
    return -w if x < 0 and w > 0 else w


# ---------------------------------------------------------------- PIT
def _skala(p: dict, podstawa: float) -> float:
    prog = p["prog"]
    podatek = podstawa * p["stawka_1_proc"] / 100 if podstawa <= prog else prog * p["stawka_1_proc"] / 100 + (podstawa - prog) * p["stawka_2_proc"] / 100
    return max(podatek - _kwota_zmniejszajaca(p, podstawa), 0.0)


def _kwota_zmniejszajaca(p: dict, podstawa: float) -> float:
    if "kwota_zmniejszajaca_progi" not in p:
        return p["kwota_zmniejszajaca"]
    od = 0.0
    for do, a, b in p["kwota_zmniejszajaca_progi"]:
        if podstawa <= do:
            return a - (a - b) * max(podstawa - od, 0) / (do - od)
        od = do
    return 0.0


def _klasa_srednia(p: dict, przychod: float) -> float:
    """odliczenie od dochodu, tylko zasady ze stycznia 2022 r."""
    u = p.get("ulga_klasy_sredniej")
    if not u or not u["od"] <= przychod <= u["do"]:
        return 0.0
    a, b = u["w_gore"] if przychod <= u["srodek"] else u["w_dol"]
    return (przychod * a / 100 + b) / u["dzielnik"]


def _podatek(p: dict, dochod: float, zdrowotna: float = 0.0, przychod: float = 0.0) -> int:
    """`zdrowotna`: część składki odejmowana od podatku; `przychod`: z etatu i firmy (bez kosztów), od niego zależała ulga dla klasy średniej"""
    podatek = _zl(_skala(p, _zl(dochod - _klasa_srednia(p, przychod))) - zdrowotna)
    if "podatek_hipotetyczny" in p:
        h = _r("pit", p["podatek_hipotetyczny"])
        if _klasa_srednia(h, przychod) > 0:
            podatek = min(podatek, _podatek(h, dochod, zdrowotna, przychod))
    return podatek


def _wspolny(p: dict, da: float, db: float, za: float, zb: float, pa: float, pb: float) -> int:
    ulga = max(_klasa_srednia(p, pa) + _klasa_srednia(p, pb), 2 * _klasa_srednia(p, (pa + pb) / 2))
    podatek = _zl(2 * _skala(p, _zl((da + db - ulga) / 2)) - za - zb)
    if "podatek_hipotetyczny" in p:
        podatek = min(podatek, _wspolny(_r("pit", p["podatek_hipotetyczny"]), da, db, za, zb, pa, pb))
    return podatek


def _od_podatku(p: dict, zdrowotna: float) -> float:
    """2020 i 2021: 7,75 z 9 punktów składki zdrowotnej schodziło z podatku"""
    return _gr(zdrowotna * p.get("zdrowotna_od_podatku_proc", 0) / 9)


def pit_skala(rok, dochod, zdrowotna=0, przychod=0):
    """`zdrowotna` (zapłacona składka) zmienia podatek tylko w 2020 i 2021, a `przychod` z etatu i firmy tylko w 2022"""
    p = _r("pit", rok)
    return {"podstawa": _zl(dochod - _klasa_srednia(p, przychod)), "podatek": _podatek(p, dochod, _od_podatku(p, zdrowotna), przychod)}


def pit_malzonkowie(rok, dochod_a, dochod_b, zdrowotna_a=0, zdrowotna_b=0, przychod_a=0, przychod_b=0):
    """podatek na skali osobno i razem: podwójny podatek od połowy wspólnego dochodu"""
    p = _r("pit", rok)
    _wymagaj(min(dochod_a, dochod_b) >= 0, "dochód nie może być ujemny")
    za, zb = _od_podatku(p, zdrowotna_a), _od_podatku(p, zdrowotna_b)
    osobno = _podatek(p, dochod_a, za, przychod_a) + _podatek(p, dochod_b, zb, przychod_b)
    wspolnie = _wspolny(p, dochod_a, dochod_b, za, zb, przychod_a, przychod_b)
    return {"osobno": osobno, "wspolnie": wspolnie, "zysk": osobno - wspolnie}


def pit_liniowy(rok, dochod, zdrowotna=0):
    """od 2022 składka zmniejsza dochód do limitu, w 2020 i 2021 zmniejszała podatek; `odliczona_zdrowotna` to jedno albo drugie"""
    p = _r("pit", rok)
    return _liniowy(p, dochod, min(zdrowotna, p["limit_zdrowotnej_liniowy"]), _od_podatku(p, zdrowotna))


def _liniowy(p: dict, dochod: float, od_dochodu: float, od_podatku: float) -> dict:
    podstawa = _zl(dochod - od_dochodu)
    return {"odliczona_zdrowotna": _gr(od_dochodu + od_podatku), "podstawa": podstawa, "podatek": _zl(podstawa * p["liniowy_proc"] / 100 - od_podatku)}


def pit_ryczalt(rok, przychod, stawka_proc, spoleczne=0, zdrowotna=0):
    """ryczałt od przychodu po odjęciu składek społecznych i części zapłaconej składki zdrowotnej"""
    p = _r("pit", rok)
    _wymagaj(przychod >= 0 and 0 < stawka_proc <= 17, "przychód od 0, stawka ryczałtu do 17%")
    return _ryczalt(p, przychod, stawka_proc, spoleczne, zdrowotna, _od_podatku(p, zdrowotna))


def _ryczalt(p: dict, przychod: float, stawka_proc: float, spoleczne: float, zdrowotna: float, od_podatku: float) -> dict:
    podstawa = _zl(przychod - spoleczne - (zdrowotna / 2 if p.get("ryczalt_polowa_zdrowotnej", True) else 0))
    return {"podstawa": podstawa, "podatek": _zl(podstawa * stawka_proc / 100 - od_podatku)}


def ryczalt_z_ulga(rok, przychod, stawka_proc, spoleczne=0, zdrowotna=0, ulga="powrot"):
    """firma na ryczałcie z ulgą do 85 528 zł: powrot, rodzina (czworo dzieci) albo senior. Ulga dla młodych nie obejmuje firmy. `spoleczne`: składki, które wolno odliczyć"""
    p = _pit_od_2022(rok)
    _wymagaj(ulga in ("powrot", "rodzina", "senior"), "ta ulga nie obejmuje przychodów z firmy")
    bez = pit_ryczalt(rok, przychod, stawka_proc, spoleczne, zdrowotna)["podatek"]
    wolne = min(przychod, p["ulga_na_powrot"])
    z = pit_ryczalt(rok, przychod - wolne, stawka_proc, spoleczne, zdrowotna)["podatek"]
    return {"wolne": _gr(wolne), "pit_bez_ulgi": bez, "pit_z_ulga": z, "zysk": bez - z}


def ulga_na_powrot(rok, brutto_mies):
    """etat: pierwsze 85 528 zł przychodu w roku bez PIT, składki od tej części bez odliczenia"""
    w = pit_zero(rok, brutto_mies, "powrot")
    return {**w, "zysk_4_lata": _r("pit", rok)["ulga_na_powrot_lat"] * w["zysk"]}


def pit_zero(rok, brutto_mies, ulga="mlodzi"):
    """etat z jedną z ulg po 85 528 zł: mlodzi (do 26 lat, od 2020), powrot, rodzina (czworo dzieci), senior (po wieku emerytalnym bez emerytury), trzy ostatnie od 2022"""
    p, brutto = _r("pit", rok), 12 * brutto_mies
    _wymagaj(ulga in p.get("ulgi_pit0", ("mlodzi", "powrot", "rodzina", "senior")), f"nie ma takiej ulgi w roku {rok}")
    bez = etat_rok(rok, brutto_mies)["pit"]
    wolne = min(brutto, p["ulga_na_powrot"])
    s, w = _skladki_etat(rok, brutto), _skladki_etat(rok, wolne)
    reszta, spol = brutto - wolne, s[0] + s[1] - w[0] - w[1]
    z = _podatek(p, reszta - spol - min(p["koszty_etat"], reszta), _od_podatku(p, (reszta - spol) * 9 / 100), reszta)
    return {"pit_bez_ulgi": bez, "pit_z_ulga": z, "zysk": bez - z}


def _pit_od_2022(rok) -> dict:
    p = _r("pit", rok)
    _wymagaj("danina_proc" in p, f"te przepisy są w pakiecie od 2022 roku, nie dla: {rok}")
    return p


def pit_rodzic(rok, dochod):
    """samotny rodzic na skali: podwójny podatek od połowy dochodu (od 2022); `zysk` to różnica do zwykłego rozliczenia"""
    p = _pit_od_2022(rok)
    _wymagaj(dochod >= 0, "dochód nie może być ujemny")
    sam, podatek = _podatek(p, dochod), _zl(2 * _skala(p, _zl(dochod / 2)))
    return {"podatek": podatek, "zysk": sam - podatek}


def danina_solidarnosciowa(rok, dochod):
    """4% od nadwyżki ponad milion złotych. `dochod`: razem z etatu, firmy (skala, liniowy) i giełdy, po odjęciu składek, które odliczasz, a od 2027 także strat z poprzednich lat (art. 30h ust. 2)"""
    p = _pit_od_2022(rok)
    podstawa = _zl(dochod - p["danina_ponad"])
    return {"podstawa": podstawa, "danina": _zl(podstawa * p["danina_proc"] / 100)}


def ulga_na_dzieci(rok, dzieci, podatek, skladki, dochod=0, z_malzonkiem=True):
    """dzieci przez cały rok. `podatek`: przed ulgą, `skladki`: społeczne i zdrowotne z zeznania (limit zwrotu), `dochod` liczy się tylko przy jednym dziecku.
    `z_malzonkiem`: małżonkowie albo samotny rodzic (limit 112 000 zł); False: rodzice bez ślubu (56 000 zł)"""
    p = _pit_od_2022(rok)
    _wymagaj(dzieci >= 1 and dzieci == int(dzieci) and min(podatek, skladki) >= 0, "co najmniej jedno dziecko, podatek i składki od 0")
    przysluguje = dzieci > 1 or dochod <= p["dzieci_limit_dochodu"][0 if z_malzonkiem else 1]
    ulga = _gr(12 * sum(p["dzieci_mies"][min(i, 3)] for i in range(int(dzieci)))) if przysluguje else 0.0
    odliczone = min(ulga, podatek)
    zwrot = min(_gr(ulga - odliczone), skladki)
    return {"ulga": ulga, "od_podatku": _gr(odliczone), "zwrot": _gr(zwrot), "przepada": _gr(ulga - odliczone - zwrot)}


def limit_pit0(rok, mlodzi=0, powrot=0, rodzina=0, senior=0):
    """przychody z roku objęte ulgami do 85 528 zł: do 26 lat, na powrót, dla rodzin 4+ i dla pracujących seniorów. Limit jest jeden na osobę, także gdy pasuje kilka ulg"""
    limit, t = _pit_od_2022(rok)["ulga_na_powrot"], (mlodzi, powrot, rodzina, senior)
    _wymagaj(min(t) >= 0, "przychód nie może być ujemny")
    razem = _gr(sum(t))
    wolne = min(razem, limit)
    return {"zwolnione": _gr(wolne), "opodatkowane": _gr(razem - wolne), "zostalo_limitu": _gr(limit - wolne)}


def ulga_termomodernizacyjna(rok, dochod, wydatki, dotacja=0, odliczono=0, forma="skala"):
    """wydatki na ocieplenie, okna, pompę ciepła itp. we własnym domu, do 53 000 zł na osobę. `odliczono`: to, co z limitu wykorzystały wcześniejsze lata. `na_kolejne_lata`: nadwyżka ponad dochód, do odliczenia przez 6 lat od końca roku pierwszego wydatku"""
    p = _pit_od_2022(rok)
    _wymagaj(min(wydatki, dotacja, odliczono) >= 0 and dotacja <= wydatki and forma in ("skala", "liniowy"), "kwoty od 0, dotacja nie większa niż wydatki, forma: skala albo liniowy")
    wolno = min(_gr(wydatki - dotacja), max(_gr(_r("pit", rok)["termo_limit"] - odliczono), 0.0))
    odl = min(wolno, max(_gr(dochod), 0.0))
    f = (lambda x: _podatek(p, x)) if forma == "skala" else (lambda x: _liniowy(p, x, 0, 0)["podatek"])
    return {"odliczenie": _gr(odl), "mniej_podatku": f(dochod) - f(dochod - odl), "na_kolejne_lata": _gr(wolno - odl)}


def pit_etat_z_ulgami(rok, brutto_mies, pit0=None, dzieci=0, ikze=0, termo=0, z_malzonkiem=True, dochod_malzonka=0, skladki_malzonka=0):
    """cały rok na etacie, rozliczany osobno: ulga do 85 528 zł (`pit0`: mlodzi, powrot, rodzina, senior albo brak), potem IKZE i termomodernizacja od dochodu, na końcu ulga na dzieci od podatku ze zwrotem do wysokości składek"""
    p, brutto = _pit_od_2022(rok), 12 * brutto_mies
    _wymagaj(brutto_mies > 0 and pit0 in (None, "mlodzi", "powrot", "rodzina", "senior") and dzieci >= 0 and dzieci == int(dzieci) and min(ikze, termo, dochod_malzonka, skladki_malzonka) >= 0, "pensja ponad 0, pozostałe kwoty od 0, ulga z listy")
    _wymagaj(pit0 != "rodzina" or dzieci >= 4, "ulga dla rodzin 4+ wymaga co najmniej czworga dzieci")
    wolne = min(brutto, p["ulga_na_powrot"]) if pit0 else 0
    s, w = _skladki_etat(rok, brutto), _skladki_etat(rok, wolne)
    reszta, wszystkie = brutto - wolne, s[0] + s[1]
    dochod = max(_gr(reszta - (wszystkie - w[0] - w[1]) - min(p["koszty_etat"], reszta)), 0.0)
    odl_ikze = min(ikze, limity_kont(rok)["ikze"], dochod)
    odl_termo = min(termo, _r("pit", rok)["termo_limit"], _gr(dochod - odl_ikze))
    podatek = _podatek(p, _gr(dochod - odl_ikze - odl_termo), 0, reszta)
    skladki = _gr(wszystkie + (brutto - wszystkie) * 9 / 100) + skladki_malzonka
    # do limitu przy jednym dziecku liczy się dochód przed odliczeniem IKZE i termomodernizacji (art. 27f ust. 2a)
    u = ulga_na_dzieci(rok, dzieci, podatek, _gr(skladki), _gr(dochod + dochod_malzonka), z_malzonkiem) if dzieci else {"od_podatku": 0.0, "zwrot": 0.0, "przepada": 0.0}
    bez, do_zaplaty = etat_rok(rok, brutto_mies)["pit"], _zl(podatek - u["od_podatku"])
    return {"dochod": dochod, "ikze_odliczone": _gr(odl_ikze), "termo_odliczone": _gr(odl_termo), "termo_na_kolejne_lata": _gr(min(termo, _r("pit", rok)["termo_limit"]) - odl_termo), "podatek_przed_ulga_na_dzieci": podatek,
            "dzieci_od_podatku": u["od_podatku"], "dzieci_zwrot": u["zwrot"], "dzieci_przepada": u["przepada"], "podatek": do_zaplaty, "pit_bez_ulg": bez, "zysk": _gr(bez - do_zaplaty + u["zwrot"])}


def koszty_autorskie(rok, przychod, spoleczne=0, bez_pit=0):
    """50% przychodu z praw autorskich po odjęciu składek, do limitu równego progowi skali. `bez_pit`: przychód zwolniony w tym roku ulgą (młodzi, powrót, 4+, senior), zmniejsza ten limit"""
    p = _pit_od_2022(rok)
    _wymagaj(przychod >= 0 and 0 <= spoleczne <= przychod and bez_pit >= 0, "przychód od 0, składki nie większe niż przychód")
    polowa, limit = (przychod - spoleczne) / 2, max(p["prog"] - bez_pit, 0.0)
    return {"koszty": _gr(min(polowa, limit)), "limit": _gr(limit), "ponad_limit": _gr(max(polowa - limit, 0.0))}


def ryczalt_najmu(rok, przychod, malzonkowie=False, powiazany=False):
    """najem prywatny: 8,5% i 12,5% od nadwyżki. `malzonkowie`: cały najem rozlicza jedno z nich po złożeniu oświadczenia. `powiazany`: cały przychód płaci firma powiązana z Tobą, np. Twoja spółka; od 2027 nadwyżka ma wtedy stawkę 15%"""
    p = _pit_od_2022(rok)
    _wymagaj(przychod >= 0, "przychód od 0")
    podstawa, prog, (a, b) = _zl(przychod), p["najem_prog_malzonkow" if malzonkowie else "najem_prog"], p["najem_proc"]
    b = p.get("najem_powiazany_proc", b) if powiazany else b
    return {"podstawa": podstawa, "podatek": _zl((min(podstawa, prog) * a + max(podstawa - prog, 0) * b) / 100)}


def sprzedaz_mieszkania(rok, przychod, rok_nabycia, koszty_nabycia=0, naklady=0, koszty_sprzedazy=0, cele=0, amortyzacja=0, za_darmo=False):
    """Prywatna sprzedaż mieszkania, domu albo działki. Po pięciu latach od końca roku nabycia podatku nie ma, wcześniej jest 19% od dochodu.

    `za_darmo`: mieszkanie ze spadku albo z darowizny. W `koszty_nabycia` wpisz wtedy, ile zapłacił spadkodawca, a przy darowiźnie zapłacony od niej podatek; te kwoty nie rosną o wskaźniki GUS. Przy spadku `rok_nabycia` to rok, w którym mieszkanie kupił spadkodawca.
    `cele`: ile z przychodu wydasz na własne cele mieszkaniowe. Zwolniona jest taka część dochodu, jaką częścią przychodu są te wydatki.
    `bez_podatku_od`: pierwszy rok, w którym sprzedaż jest bez podatku; `cele_do`: ostatni rok na wydanie pieniędzy."""
    p = _pit_od_2022(rok)
    _wymagaj(min(przychod, koszty_nabycia, naklady, koszty_sprzedazy, cele, amortyzacja) >= 0 and przychod > koszty_sprzedazy and rok_nabycia == int(rok_nabycia) and rok_nabycia <= rok, "kwoty od 0, cena wyższa niż koszty sprzedaży, rok nabycia nie późniejszy niż rok sprzedaży")
    wolne_od, na_reke = int(rok_nabycia) + p["mieszkanie_lat"] + 1, _gr(przychod - koszty_sprzedazy)
    daty = {"bez_podatku_od": wolne_od, "cele_do": rok + p["mieszkanie_cele_lat"]}
    if rok >= wolne_od:
        return {"przychod": na_reke, "koszty": 0.0, "dochod": 0.0, "zwolnione": 0.0, "podstawa": 0, "podatek": 0, "podatek_bez_ulgi": 0, **daty}
    m = 1.0
    if not za_darmo:
        for c in p["mieszkanie_ceny_proc"][len(p["mieszkanie_ceny_proc"]) - max(rok - int(rok_nabycia) - 1, 0):]:
            m *= 1 + c / 100
    koszty = _gr(koszty_nabycia * m + naklady)
    dochod = max(_gr(na_reke - koszty + amortyzacja), 0.0)
    zwolnione = _gr(dochod * min(cele, na_reke) / na_reke)
    podstawa, t = _zl(dochod - zwolnione), p["mieszkanie_proc"] / 100
    return {"przychod": na_reke, "koszty": koszty, "dochod": dochod, "zwolnione": zwolnione, "podstawa": podstawa, "podatek": _zl(podstawa * t), "podatek_bez_ulgi": _zl(_zl(dochod) * t), **daty}


def nierejestrowana(rok, przychod, miesiac=1):
    """przychód z miesiąca (do 2025) albo z kwartału (od 2026); przy limicie kwartalnym `miesiac` to dowolny miesiąc kwartału"""
    p = _r("pit", rok)
    limit = _gr(_od_miesiaca(p["placa_minimalna"], miesiac) * _od_miesiaca(p.get("nierejestrowana_proc_od_miesiaca", [[1, p["nierejestrowana_proc_minimalnej"]]]), miesiac) / 100)
    return {"limit": limit, "okres": p["nierejestrowana_okres"], "bez_rejestracji": przychod <= limit, "ponad_limit": _gr(max(przychod - limit, 0.0))}


def nierejestrowana_rok(rok, przychody, koszty=0, inny_dochod=0):
    """Cały rok bez rejestrowania firmy. `przychody`: miesiąc po miesiącu, od stycznia, najwyżej 12 kwot. `inny_dochod`: np. z etatu, po kosztach i składkach.

    `limit_przekroczony_w`: numer pierwszego miesiąca, w którym przychód przeszedł ponad limit (do 2025 roku limit był na miesiąc, od 2026 jest na kwartał), albo 0. Od tego dnia to już firma: dochodzą rejestracja i składki ZUS, których tu nie ma.
    `podatek`: o ile rośnie podatek na skali przez tę działalność."""
    _wymagaj(1 <= len(przychody) <= 12 and min(przychody) >= 0 and koszty >= 0 and inny_dochod >= 0, "od 1 do 12 miesięcy, kwoty od 0")
    kwartal, przekroczony = _r("pit", rok)["nierejestrowana_okres"] == "kwartał", 0
    for i in range(len(przychody)):
        razem = _gr_sumy(_suma(przychody[i - i % 3:i + 1])) if kwartal else przychody[i]
        if not przekroczony and not nierejestrowana(rok, razem, i + 1)["bez_rejestracji"]:
            przekroczony = i + 1
    przychod = _gr(_suma(przychody))
    dochod = max(_gr(przychod - koszty), 0.0)
    podatek = pit_skala(rok, _gr(inny_dochod + dochod))["podatek"] - pit_skala(rok, inny_dochod)["podatek"]
    return {"przychod": przychod, "limit_przekroczony_w": przekroczony, "dochod": dochod, "podatek": podatek, "na_reke": _gr(przychod - koszty - podatek)}


def sprzedaz_rzeczy(kupno, sprzedaz, cena, koszt=0, naklady=0, koszty_sprzedazy=0, inny_dochod=0):
    """Prywatna sprzedaż rzeczy: sztabki albo monety ze złota, banknotów obcej waluty, auta, zegarka. `kupno` i `sprzedaz` to dni w zapisie RRRR-MM-DD.

    Po pół roku od końca miesiąca zakupu podatku nie ma. Wcześniej dochód dolicza się do pensji i rozlicza na skali, a straty nie odliczysz od niczego.
    Nie dotyczy złota w ETF (to `pit38`), kryptowalut (`krypto_rok`) ani handlu, który jest już działalnością. Waluta na koncie to nie rzecz i pakiet jej nie rozstrzyga.
    `bez_podatku_od`: pierwszy dzień, w którym sprzedaż jest bez podatku. `podatek`: o ile rośnie podatek na skali."""
    _wymagaj(_dzien(kupno) <= _dzien(sprzedaz) and min(cena, koszt, naklady, koszty_sprzedazy, inny_dochod) >= 0, "zakup przed sprzedażą, kwoty od 0")
    rok = int(sprzedaz[:4])
    m = int(kupno[:4]) * 12 + int(kupno[5:7]) + _pit_od_2022(rok)["rzeczy_miesiecy"]  # pierwszy dzień miesiąca po upływie pół roku
    wolne_od = f"{m // 12:04d}-{m % 12 + 1:02d}-01"
    wynik = _gr(cena - koszty_sprzedazy - koszt - naklady)
    dochod = max(wynik, 0.0) if sprzedaz < wolne_od else 0.0
    podatek = pit_skala(rok, _gr(inny_dochod + dochod))["podatek"] - pit_skala(rok, inny_dochod)["podatek"]
    return {"bez_podatku_od": wolne_od, "bez_podatku": sprzedaz >= wolne_od, "zysk": wynik, "dochod": dochod, "podatek": podatek, "na_reke": _gr(cena - koszty_sprzedazy - podatek)}


def _od_miesiaca(tabela: list, miesiac: int) -> float:
    _wymagaj(1 <= miesiac <= 12, "miesiąc od 1 do 12")
    w = tabela[0][1]
    for od, kwota in tabela:
        if miesiac >= od:
            w = kwota
    return w


# ---------------------------------------------------------------- ZUS i zdrowotna
def _skladki_etat(rok: int, brutto: float) -> tuple[float, float]:
    z = _r("zus_zdrowotna", rok)
    return min(brutto, z["limit_30"]) * (z["emerytalna_pracownik_proc"] + z["rentowa_pracownik_proc"]) / 100, brutto * z["chorobowa_proc"] / 100


def etat_rok(rok, brutto_mies, wymiar=1, premia=0):
    """12 równych pensji i ewentualna premia; podstawowe koszty, bez PPK i ulg. `wymiar` 0.8 to 4/5 etatu."""
    p, z = _r("pit", rok), _r("zus_zdrowotna", rok)
    _wymagaj(brutto_mies > 0 and 0 < wymiar <= 1 and premia >= 0, "pensja powyżej 0, wymiar do 1")
    brutto = 12 * brutto_mies * wymiar + premia
    er, ch = _skladki_etat(rok, brutto)
    zdr = (brutto - er - ch) * z["zdrowotna_proc"] / 100
    pit = _podatek(p, brutto - er - ch - p["koszty_etat"], _od_podatku(p, zdr), brutto)
    firma = min(brutto, z["limit_30"]) * (z["emerytalna_proc"] + z["rentowa_proc"] - z["emerytalna_pracownik_proc"] - z["rentowa_pracownik_proc"]) / 100
    firma += brutto * (z["wypadkowa_proc"] + z["fundusz_pracy_proc"] + z["fgsp_proc"]) / 100
    return {"brutto": _gr(brutto), "emerytalna_rentowa": _gr(er), "chorobowa": _gr(ch), "zdrowotna": _gr(zdr), "pit": pit, "netto": _gr(brutto - er - ch - zdr - pit), "koszt_firmy": _gr(brutto + firma)}


def zus_firma(rok, wariant="duzy", miesiac=1, chorobowa=True, sredni_dochod=0):
    """składki społeczne przedsiębiorcy za jeden miesiąc: start, preferencyjny, maly_plus (połowa średniego dochodu z zeszłego roku), duzy"""
    z, p = _r("zus_zdrowotna", rok), _r("pit", rok)
    _wymagaj(wariant in ("start", "preferencyjny", "maly_plus", "duzy"), "nieznany wariant ZUS")
    pref = _od_miesiaca(z["podstawa_preferencyjna"], miesiac)
    podstawa = {"start": 0.0, "preferencyjny": pref, "maly_plus": min(max(_gr(sredni_dochod / 2), z["podstawa_preferencyjna"][0][1]), z["podstawa_duzy"]), "duzy": z["podstawa_duzy"]}[wariant]
    s = lambda k: _gr(podstawa * z[k] / 100)
    minimalna = _od_miesiaca(p["placa_minimalna"], miesiac)
    w = {"podstawa": podstawa, "emerytalna": s("emerytalna_proc"), "rentowa": s("rentowa_proc"), "wypadkowa": s("wypadkowa_proc"), "chorobowa": s("chorobowa_proc") if chorobowa else 0.0,
         "fundusz_pracy": s("fundusz_pracy_proc") if podstawa >= minimalna else 0.0}
    return {**w, "razem": _gr(sum(v for k, v in w.items() if k != "podstawa"))}


def zdrowotna_firma(rok, forma, kwota, miesiac=12):
    """składka za miesiąc. skala i liniowy: `kwota` to dochód z miesiąca; ryczałt: przychód od początku roku bez składek społecznych. W 2020 i 2021 jedna kwota dla każdego"""
    z = _r("zus_zdrowotna", rok)
    _wymagaj(forma in ("skala", "liniowy", "ryczalt") and 1 <= miesiac <= 12, "nieznana forma albo miesiąc")
    if "zdrowotna_stala" in z:
        return {"skladka": z["zdrowotna_stala"]}
    if forma == "ryczalt":
        proc = next(pr for do, pr in z["ryczalt_progi"] if do is None or kwota <= do)
        return {"skladka": _gr(_gr(z["srednia_iv_kw"] * proc / 100) * z["zdrowotna_proc"] / 100)}
    stopa = z["zdrowotna_proc"] if forma == "skala" else z["zdrowotna_liniowy_proc"]
    return {"skladka": max(_gr(max(kwota, 0) * stopa / 100), z["zdrowotna_min"][0 if miesiac == 1 else 1])}


def zdrowotna_rok(rok, forma, kwota, wplacone=0, miesiecy=12):
    """Roczne rozliczenie składki zdrowotnej z firmy. `kwota`: dochód za rok przy skali i podatku liniowym, a przychód bez składek społecznych przy ryczałcie. `wplacone`: suma składek z miesięcy.

    Przy skali i podatku liniowym rok składkowy trwa od lutego do stycznia, a najniższą podstawę wyznacza płaca minimalna z 1 lutego razy liczba miesięcy.
    Przy ryczałcie próg wybiera przychód z całego roku, więc po przekroczeniu 60 000 albo 300 000 zł dopłacasz także za wcześniejsze miesiące."""
    z = _r("zus_zdrowotna", rok)
    _wymagaj("zdrowotna_rok_podstawa" in z and forma in ("skala", "liniowy", "ryczalt") and miesiecy == int(miesiecy) and 1 <= miesiecy <= 12 and wplacone >= 0, "rok od 2022, znana forma, od 1 do 12 miesięcy")
    if forma == "ryczalt":
        _wymagaj(kwota >= 0, "przychód od 0")
        proc = next(pr for do, pr in z["ryczalt_progi"] if do is None or kwota <= do)
        podstawa = _gr(_gr(z["srednia_iv_kw"] * proc / 100) * miesiecy)
        skladka = _gr(podstawa * z["zdrowotna_proc"] / 100)
    else:
        najnizsza = _gr(z["zdrowotna_rok_podstawa"] * miesiecy)
        podstawa = max(_gr(kwota), najnizsza)
        skladka = _gr(podstawa * z["zdrowotna_proc"] / 100) if forma == "skala" else max(_gr(max(kwota, 0) * z["zdrowotna_liniowy_proc"] / 100), _gr(najnizsza * z["zdrowotna_proc"] / 100))
    return {"podstawa": podstawa, "skladka": skladka, "doplata": _gr(max(skladka - wplacone, 0.0)), "zwrot": _gr(max(wplacone - skladka, 0.0))}


def zdrowotna_inna(rok, tytul, podstawa=0):
    """Składka zdrowotna za miesiąc poza zwykłą firmą. `tytul`:
    `karta`: karta podatkowa, 9% płacy minimalnej z 1 stycznia; `wspolnik`: jedyny wspólnik spółki z o.o. albo wspólnik spółki jawnej, komandytowej i partnerskiej, 9% przeciętnej pensji w firmach;
    `wspolpracujaca`: osoba z rodziny pomagająca w firmie, 9% z 75% tej pensji; `zlecenie`: 9% od `podstawa`, czyli kwoty brutto po odjęciu składek społecznych."""
    z = _r("zus_zdrowotna", rok)
    _wymagaj("zdrowotna_rok_podstawa" in z and tytul in ("karta", "wspolnik", "wspolpracujaca", "zlecenie") and podstawa >= 0, "rok od 2022, znany tytuł, podstawa od 0")
    p = {"karta": _r("pit", rok)["placa_minimalna"][0][1], "wspolnik": z["srednia_iv_kw"], "wspolpracujaca": _gr(z["srednia_iv_kw"] * z["zdrowotna_wspolpracujaca_proc"] / 100), "zlecenie": _gr(podstawa)}[tytul]
    return {"podstawa": p, "skladka": _gr(p * z["zdrowotna_proc"] / 100)}


def firma_rok(rok, forma, przychod, koszty=0, zus="duzy", stawka_proc=12, chorobowa=True):
    """cały rok na jednej formie. Składki społeczne i Fundusz Pracy są kosztem; zdrowotna z dochodu rocznego, nie niższa niż suma najniższych miesięcznych"""
    p, z = _r("pit", rok), _r("zus_zdrowotna", rok)
    _wymagaj(przychod > 0 and koszty >= 0 and forma in ("skala", "liniowy", "ryczalt"), "przychód powyżej 0 i znana forma")
    mies = [zus_firma(rok, zus, m, chorobowa) for m in range(1, 13)]
    fp = sum(m["fundusz_pracy"] for m in mies)
    spol = sum(m["razem"] for m in mies) - fp
    od_podatku = 12 * z.get("zdrowotna_stala_od_podatku", 0)
    if forma == "ryczalt":
        zdr = 12 * zdrowotna_firma(rok, "ryczalt", przychod - spol)["skladka"]
        pit = _ryczalt(p, przychod, stawka_proc, spol, zdr, od_podatku)["podatek"]
    else:
        dochod = przychod - koszty - spol - fp
        if "zdrowotna_stala" in z:
            zdr = 12 * z["zdrowotna_stala"]
        else:
            stopa = z["zdrowotna_proc"] if forma == "skala" else z["zdrowotna_liniowy_proc"]
            zdr = max(_gr(max(dochod, 0) * stopa / 100), z["zdrowotna_min"][0] + 11 * z["zdrowotna_min"][1])
        pit = _podatek(p, dochod, od_podatku, przychod - koszty) if forma == "skala" else _liniowy(p, dochod, min(zdr, p["limit_zdrowotnej_liniowy"]), od_podatku)["podatek"]
    return {"spoleczne": _gr(spol), "fundusz_pracy": _gr(fp), "zdrowotna": _gr(zdr), "pit": pit, "netto": _gr(przychod - koszty - spol - fp - zdr - pit)}


def porownaj_lata(profil, lata=None, ceny_z=None):
    """ta sama umowa w kolejnych latach. `profil`: {"rodzaj": "etat", "brutto_mies": ...} albo {"rodzaj": "firma", "forma": ..., "przychod_mies": ..., "koszty_mies", "zus", "stawka_proc"}.
    `realnie` to kwota na rękę w cenach z roku `ceny_z` (GUS); None, gdy GUS nie podał jeszcze cen. Rok "2022_H1" to zasady ze stycznia 2022 r.
    Bez `lata`: wszystkie lata z danych. Bez `ceny_z`: ostatni rok, za który GUS podał ceny."""
    lata = _lata("pit") if lata is None else lata
    ceny_z = max(r for r in _lata("ceny") if REGULY["ceny"][str(r)]["indeks"] is not None) if ceny_z is None else ceny_z
    _wymagaj(profil.get("rodzaj") in ("etat", "firma") and len(lata) > 0, "rodzaj: etat albo firma, co najmniej jeden rok")
    cel = _r("ceny", ceny_z)["indeks"]
    _wymagaj(cel is not None, f"GUS nie podał jeszcze cen za {ceny_z}")
    wynik = []
    for rok in lata:
        if profil["rodzaj"] == "etat":
            w = etat_rok(rok, profil["brutto_mies"])
            netto, skladki = w["netto"], w["emerytalna_rentowa"] + w["chorobowa"]
        else:
            w = firma_rok(rok, profil["forma"], 12 * profil["przychod_mies"], 12 * profil.get("koszty_mies", 0), profil.get("zus", "duzy"), profil.get("stawka_proc", 12))
            netto, skladki = w["netto"], w["spoleczne"] + w["fundusz_pracy"]
        ceny = _r("ceny", rok)["indeks"]
        wynik.append({"rok": rok, "na_reke": netto, "na_reke_mies": _gr(netto / 12), "skladki": _gr(skladki), "zdrowotna": w["zdrowotna"], "pit": w["pit"],
                      "realnie": None if ceny is None else _gr(netto * cel / ceny)})
    return {"ceny_z": ceny_z, "lata": wynik}


# ---------------------------------------------------------------- IKE, IKZE, PPK
def limity_kont(rok, firma=False):
    """roczne limity wpłat na IKE i IKZE dla jednej osoby; `firma`: wyższy limit IKZE dla prowadzących działalność"""
    k = _r("konta_emerytalne", rok)
    ikze = k["ikze_firma"] if firma else k["ikze"]
    return {"ike": k["ike"], "ikze": ikze, "razem": _gr(k["ike"] + ikze)}


def limity_ppe_oipe(rok, brutto_mies=0):
    """limity na rok obok IKE i IKZE: wpłaty na OIPE, Twoja składka dodatkowa do PPE i najwyższa składka podstawowa pracodawcy (7% pensji)"""
    k = _r("konta_emerytalne", rok)
    _wymagaj("oipe" in k and brutto_mies >= 0, "limity OIPE i PPE są od 2027 roku, pensja od 0")
    return {"oipe": k["oipe"], "ppe_dodatkowa": k["ppe_dodatkowa"], "ppe_podstawowa": _gr(12 * brutto_mies * k["ppe_podstawowa_proc"] / 100)}


def ulga_ikze(rok, dochod, wplata, forma="skala", firma=False):
    """o ile mniej podatku zapłacisz za wpłatę na IKZE, przy odliczeniu najwyżej do limitu"""
    _wymagaj(wplata >= 0 and forma in ("skala", "liniowy"), "wpłata od 0, forma: skala albo liniowy")
    odl = min(wplata, limity_kont(rok, firma)["ikze"], max(dochod, 0))
    f = (lambda x: pit_skala(rok, x)["podatek"]) if forma == "skala" else (lambda x: pit_liniowy(rok, x)["podatek"])
    return {"odliczenie": _gr(odl), "mniej_podatku": f(dochod) - f(dochod - odl)}


def wyplata_ikze(rok, wartosc):
    """wypłata z IKZE po 65. urodzinach: ryczałt 10% od całej kwoty"""
    podatek = _zl(_zl(wartosc) * _r("konta_emerytalne", rok)["wyplata_ikze_proc"] / 100)
    return {"podatek": podatek, "na_reke": _gr(wartosc - podatek)}


def zwrot_ikze(rok, wartosc, inny_dochod):
    """likwidacja przed czasem: cała kwota dolicza się do dochodu na skali"""
    wiecej = pit_skala(rok, inny_dochod + wartosc)["podatek"] - pit_skala(rok, inny_dochod)["podatek"]
    return {"wiecej_podatku": wiecej, "na_reke": _gr(wartosc - wiecej)}


def zwrot_ike(rok, wartosc, wplaty, wyplacasz=None):
    """wypłata z IKE przed czasem: podatek tylko od zysku; `wyplacasz` to część pieniędzy, a bez niej całość"""
    k = _r("konta_emerytalne", rok)
    ile = wartosc if wyplacasz is None else wyplacasz
    _wymagaj(0 < ile <= wartosc and wplaty >= 0, "wypłata od 0 do wartości konta")
    dochod = max(ile - wplaty * ile / wartosc, 0.0)
    podatek = _zl(_zl(_gr(dochod)) * k["belka_proc"] / 100)
    return {"dochod": _gr(dochod), "podatek": podatek, "na_reke": _gr(ile - podatek)}


def ppk_miesiac(rok, brutto_mies, pracownik_proc=2, firma_proc=1.5, stawka_pit_proc=12):
    """wpłaty na PPK z jednej pensji i o ile niższy będzie przelew, razem z podatkiem od wpłaty firmy"""
    _r("konta_emerytalne", rok)
    _wymagaj(0.5 <= pracownik_proc <= 4 and 1.5 <= firma_proc <= 4, "wpłata pracownika 0,5-4%, firmy 1,5-4%")
    ja, firma = _gr(brutto_mies * pracownik_proc / 100), _gr(brutto_mies * firma_proc / 100)
    podatek = _gr(firma * stawka_pit_proc / 100)
    return {"pracownik": ja, "firma": firma, "podatek_od_wplaty_firmy": podatek, "nizsza_wyplata": _gr(ja + podatek)}


def ppk_zwrot(rok, pracownik, pracownik_wplaty, firma, firma_wplaty, panstwo=0):
    """pieniądze z PPK przed 60. urodzinami: 30% części firmy do ZUS, dopłaty wracają do państwa, 19% od zysku"""
    k = _r("konta_emerytalne", rok)
    zostaje = (100 - k["ppk_do_zus_proc"]) / 100
    do_zus = _gr(firma * k["ppk_do_zus_proc"] / 100)
    zysk = max(pracownik - pracownik_wplaty, 0) + zostaje * max(firma - firma_wplaty, 0)
    podatek = _zl(_zl(zysk) * k["belka_proc"] / 100)
    return {"do_zus": do_zus, "do_panstwa": _gr(panstwo), "podatek": podatek, "na_reke": _gr(pracownik + firma - do_zus - podatek)}


# ---------------------------------------------------------------- OKI
def oki_srednia(odcinki, dni_roku=365):
    """[[liczba dni, wartość każdego dnia], ...]; dzielisz przez wszystkie dni roku, także te przed otwarciem konta"""
    _wymagaj(sum(d for d, _ in odcinki) <= dni_roku and all(d >= 0 and w >= 0 for d, w in odcinki), "za dużo dni albo liczba ujemna")
    return {"srednia": _gr(sum(d * w for d, w in odcinki) / dni_roku)}


def oki_stawka(rok, stopa_ref_proc=0):
    """stawka podatku na OKI: w 2027 r. z ustawy, a potem 19% stopy referencyjnej NBP"""
    o = _najnowsze("oki", rok)
    if rok == 2027:
        return {"stawka_proc": o["stawka_proc"]}
    return {"stawka_proc": max(math.floor(stopa_ref_proc * o["czesc_stopy_nbp_proc"] + 1e-7) / 100, o["stawka_min_proc"])}


def oki_podatek(rok, oszczednosci=0, inwestycje=0, bez_zwolnienia=0, stopa_ref_proc=0):
    """średnie wartości z roku: oszczędności (limit 25 000 zł), inwestycje kwalifikowane (razem 100 000 zł), fundusze bez zwolnienia"""
    o, stawka = _najnowsze("oki", rok), oki_stawka(rok, stopa_ref_proc)["stawka_proc"]
    _wymagaj(min(oszczednosci, inwestycje, bez_zwolnienia) >= 0, "średnia wartość nie może być ujemna")
    a = min(oszczednosci, o["limit_oszczednosci"])
    b = min(inwestycje, o["limit_laczny"] - a)
    podstawa = _zl(oszczednosci - a + inwestycje - b + bez_zwolnienia)
    return {"stawka_proc": stawka, "zwolnione": _gr(a + b), "podstawa": podstawa, "podatek": _zl(podstawa * stawka / 100)}


# ---------------------------------------------------------------- obligacje
def _seria(kod: str) -> dict:
    s = _najnowsze("obligacje")["serie"]
    _wymagaj(kod in s, "nieznana seria")
    return s[kod]


def oprocentowanie_obligacji(kod, okres, wskaznik_proc=0, pierwsza_proc=None, marza_pp=None):
    """okres 1 = pierwszy. `wskaznik_proc`: inflacja GUS (COI, EDO, ROS, ROD) albo stopa NBP (ROR, DOR). Bez podanych warunków: oferta z grudnia 2026"""
    s = _seria(kod)
    _wymagaj(okres >= 1, "okres od 1")
    if okres == 1 or kod in ("OTS", "TOS"):
        return {"proc": s["pierwsza_proc"] if pierwsza_proc is None else pierwsza_proc}
    return {"proc": _proc(max(wskaznik_proc, 0) + (s["marza_pp"] if marza_pp is None else marza_pp))}


def obligacje_na_reke(kod, sztuki, stopy_proc, czesc_okresu=1, do_konca=False, oplata=None, bez_podatku=False, dni=90):
    """Ile dostaniesz za `sztuki` obligacji. `stopy_proc`: oprocentowanie kolejnych rozpoczętych okresów (OTS jeden, ROR i DOR miesiące, reszta lata).

    `czesc_okresu`: jaka część ostatniego okresu minęła (1 = cały; 61/365 = 61 dni roku). `do_konca`: wykup w terminie, bez opłaty.
    Odsetki z jednej sztuki do grosza, podatek do grosza w górę od całej wypłaty, jak w listach emisyjnych i Ordynacji.
    `kupony` to odsetki na rękę wypłacone wcześniej, `na_reke` to kwota w dniu wykupu.
    """
    s, belka = _seria(kod), 0.0 if bez_podatku else _najnowsze("obligacje")["belka_proc"] / 100
    _wymagaj(sztuki >= 1 and len(stopy_proc) >= 1 and 0 < czesc_okresu <= 1, "co najmniej jedna sztuka i jeden okres")
    kupony, pelny = 0.0, czesc_okresu == 1
    pierwszy = len(stopy_proc) == 1 and not pelny
    if kod == "OTS":
        narosle = _gr(stopy_proc[0] * dni / 365) if do_konca else 0.0
    elif s["wyplata"] == "wykup":
        w = 100.0
        for r in stopy_proc[:-1]:
            w *= 1 + r / 100
        narosle = _gr(w * (1 + stopy_proc[-1] * czesc_okresu / 100) - 100)
        pierwszy = True  # opłata nigdy nie przekracza narosłych odsetek
    else:
        dziel = 12 if s["wyplata"] == "miesiac" else 1
        for r in stopy_proc if pelny else stopy_proc[:-1]:
            k = sztuki * _gr(r / dziel)
            kupony += k - _gr_gora(k * belka)
        narosle = 0.0 if pelny else _gr(stopy_proc[-1] / dziel * czesc_okresu)
    op = 0.0 if do_konca or kod == "OTS" else s["oplata"] if oplata is None else oplata
    if pierwszy:
        op = min(op, narosle)
    dochod = sztuki * (narosle - op)
    podatek = _gr_gora(dochod * belka) if dochod > 0 else 0.0
    return {"odsetki_sztuki": narosle, "oplata_sztuki": _gr(op), "podatek": podatek, "kupony": _gr(kupony), "na_reke": _gr(100 * sztuki + dochod - podatek), "razem": _gr(100 * sztuki + dochod - podatek + kupony)}


def _wielkanoc(rok: int) -> date:
    a, b, c = rok % 19, rok // 100, rok % 100
    d, e = b // 4, b % 4
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    m = (32 + 2 * e + 2 * i - h - k) % 7
    n = (a + 11 * h + 22 * m) // 451
    x = h + m - 7 * n + 114
    return date(rok, x // 31, x % 31 + 1)


def _roboczy(d: date) -> bool:
    if d.weekday() >= 5:
        return False
    stale = {(1, 1), (1, 6), (5, 1), (5, 3), (8, 15), (11, 1), (11, 11), (12, 25), (12, 26)} | ({(12, 24)} if d.year >= 2025 else set())
    w = _wielkanoc(d.year)
    return (d.month, d.day) not in stale and d not in (w + timedelta(1), w + timedelta(60))


def dzien_stopy_nbp(rok, miesiac):
    """ROR i DOR: z którego dnia bierze się stopę NBP dla okresu odsetkowego zaczynającego się w tym miesiącu (dziesiąty dzień roboczy przed pierwszym dniem miesiąca)"""
    _wymagaj(1 <= miesiac <= 12 and 2022 <= rok <= 2100, "rok od 2022, miesiąc od 1 do 12")
    d, n = date(rok, miesiac, 1), 0
    while n < 10:
        d -= timedelta(1)
        n += _roboczy(d)
    return {"dzien": d.isoformat()}


# ---------------------------------------------------------------- kredyt
def _rata(kwota: float, proc: float, mies: int) -> float:
    i = proc / 1200
    return kwota / mies if abs(i) < 1e-15 else kwota * i / -math.expm1(-mies * math.log1p(i))


def _splacaj(kwota, proc, miesiecy, raty, nadplata_mies=0, nadplata_raz=0, po_miesiacu=0, tryb="okres"):
    _wymagaj(kwota > 0 and proc >= 0 and miesiecy >= 1 and raty in ("rowne", "malejace") and tryb in ("okres", "rata"), "błędne dane kredytu")
    i, saldo = proc / 1200, float(kwota)
    if nadplata_raz and po_miesiacu == 0:
        saldo = max(saldo - nadplata_raz, 0.0)
    stala = _rata(kwota, proc, miesiecy)
    kapital = kwota / miesiecy
    out, n, s = [], 0, [saldo, 0.0]
    while saldo > 0.005 and n < miesiecy:
        zostalo = miesiecy - n
        ods = saldo * i
        if raty == "rowne":
            rata = _rata(saldo, proc, zostalo) if tryb == "rata" else stala
        else:
            rata = ods + (saldo / zostalo if tryb == "rata" else kapital)
        rata = min(rata, saldo + ods)
        _dodaj(s, ods - rata)
        saldo = s[0] + s[1]
        n += 1
        extra = min(saldo, nadplata_mies + (nadplata_raz if po_miesiacu and n == po_miesiacu else 0))
        _dodaj(s, -extra)
        saldo = s[0] + s[1]
        out.append((rata, ods, extra, saldo))
    return out


def kredyt(kwota, proc, miesiecy, raty="rowne", nadplata_mies=0, nadplata_raz=0, po_miesiacu=0, tryb="okres"):
    """`po_miesiacu` 0 = jednorazowa nadpłata od razu. `tryb`: okres (ta sama rata, krócej) albo rata (niższa rata, ten sam okres)"""
    h = _splacaj(kwota, proc, miesiecy, raty, nadplata_mies, nadplata_raz, po_miesiacu, tryb)
    b = _splacaj(kwota, proc, miesiecy, raty)
    ods, ods0 = _suma(x[1] for x in h), _suma(x[1] for x in b)
    return {"pierwsza_rata": _gr(b[0][0]), "ostatnia_rata": _gr(h[-1][0]) if h else 0.0, "odsetki_bez_nadplaty": _gr_sumy(ods0), "odsetki": _gr_sumy(ods), "oszczednosc": _gr_sumy(ods0 - ods), "miesiecy": len(h), "miesiecy_krocej": len(b) - len(h)}


def saldo_kredytu(kwota, proc, miesiecy, po, raty="rowne"):
    """ile kredytu zostało po podanej liczbie rat"""
    _wymagaj(1 <= po <= miesiecy, "po ilu ratach: od 1 do końca kredytu")
    h = _splacaj(kwota, proc, miesiecy, raty)
    return {"saldo": _gr_sumy(h[po - 1][3]), "splacone_odsetki": _gr_sumy(_suma(x[1] for x in h[:po]))}


def koszt_realny(kwota, proc, miesiecy, inflacja_proc, raty="rowne"):
    """suma rat w cenach z dnia wzięcia kredytu, przy stałej inflacji rocznej"""
    h, m = _splacaj(kwota, proc, miesiecy, raty), (1 + inflacja_proc / 100) ** (1 / 12)
    suma = _suma(x[0] for x in h)
    realnie = _suma(x[0] / m ** (n + 1) for n, x in enumerate(h))
    return {"suma_rat": _gr_sumy(suma), "suma_realnie": _gr_sumy(realnie), "koszt": _gr_sumy(suma - kwota), "koszt_realny": _gr_sumy(realnie - kwota)}


def rekompensata_banku(nadplata, proc, miesiecy_od_umowy, miesiecy_do_konca=12, stala_stopa=False):
    """najwyższa rekompensata przy zmiennej stopie: do 36 miesięcy, najwyżej 3% nadpłaty i roczne odsetki od niej; w ostatnim roku umowy odsetki tylko do jej końca.
    `stala_stopa`: trwa okres stałej stopy. Wtedy ustawa nie podaje kwoty, granicą są koszty banku (art. 40 ust. 6 i 7), więc wynik to None"""
    _wymagaj(miesiecy_do_konca >= 0, "miesiące od 0")
    if stala_stopa:
        return {"najwyzej": None}
    k = _najnowsze("kredyt")
    return {"najwyzej": _gr(min(nadplata * k["rekompensata_proc"] / 100, nadplata * proc * min(miesiecy_do_konca, 12) / 1200)) if miesiecy_od_umowy <= k["rekompensata_miesiecy"] else 0.0}


# ---------------------------------------------------------------- giełda
def _odlicz_straty(g, rok, dochod, straty) -> float:
    odliczono = 0.0
    for s in sorted(straty, key=lambda s: s["rok"]):
        if not 1 <= rok - s["rok"] <= g["strata_lat"]:
            continue
        limit = g["strata_jednorazowo"] if s.get("jednorazowo") else s["kwota"] * g["strata_rocznie_proc"] / 100
        odliczono += max(min(s["kwota"] - s.get("odliczono", 0), limit, dochod - odliczono), 0.0)
    return odliczono


def pit38(rok, transakcje, straty=()):
    """FIFO osobno dla rachunku i papieru. Transakcja: data, typ (kupno|sprzedaz), papier, ilosc, cena, opcjonalnie kurs, prowizja, rachunek"""
    g = _r("gielda", rok)
    kolejki: dict = {}
    przychod = koszty = 0.0
    for t in sorted((t for t in transakcje if int(t["data"][:4]) <= rok), key=lambda t: t["data"]):
        n, kurs, prow = t["ilosc"], t.get("kurs", 1), t.get("prowizja", 0)
        _wymagaj(t["typ"] in ("kupno", "sprzedaz") and n > 0 and t["cena"] >= 0 and kurs > 0 and prow >= 0, "błędna transakcja")
        partie = kolejki.setdefault(t.get("rachunek", "") + "|" + t["papier"], [])
        if t["typ"] == "kupno":
            partie.append([n, (n * t["cena"] + prow) * kurs / n])
            continue
        _wymagaj(sum(x[0] for x in partie) >= n - 1e-9, "sprzedaż bez wcześniejszego zakupu")
        zostalo, koszt = n, prow * kurs
        while zostalo > 1e-9:
            bierz = min(partie[0][0], zostalo)
            koszt += bierz * partie[0][1]
            partie[0][0] -= bierz
            zostalo -= bierz
            if partie[0][0] <= 1e-9:
                partie.pop(0)
        if int(t["data"][:4]) == rok:
            przychod += n * t["cena"] * kurs
            koszty += koszt
    dochod = przychod - koszty
    odliczono = _odlicz_straty(g, rok, dochod, straty)
    podstawa = _zl(dochod - odliczono)
    return {"przychod": _gr(przychod), "koszty": _gr(koszty), "dochod": _gr(max(dochod, 0.0)), "strata": _gr(max(-dochod, 0.0)), "odliczona_strata": _gr(odliczono), "podstawa": podstawa, "podatek": _zl(podstawa * g["podatek_proc"] / 100)}


def pit38_straty(wyniki):
    """Zyski i straty z kolejnych lat [{rok, wynik}]: ile podatku po odliczeniu strat z pięciu poprzednich lat.

    Najpierw najstarsza strata. Połowę odliczasz co roku, a raz możesz odliczyć więcej, do 5 mln zł, gdy zysk na to pozwala (art. 9 ust. 3 ustawy o PIT).
    `przepadlo`: straty starsze niż pięć lat, których nie było od czego odliczyć; `zostalo`: te, które odliczysz w następnych latach."""
    w = sorted(wyniki, key=lambda x: x["rok"])
    _wymagaj(len(w) > 0 and len({x["rok"] for x in w}) == len(w), "co najmniej jeden rok, każdy raz")
    straty: list = []
    lata, razem, bez = [], 0, 0
    for x in w:
        rok, g = x["rok"], _r("gielda", x["rok"])
        d = _gr(max(x["wynik"], 0.0))
        odl = 0.0
        for s in straty:
            if rok - s["rok"] > g["strata_lat"]:
                continue
            jest = _gr(d - odl)
            polowa = min(s["zostalo"], _gr_dol(s["kwota"] * g["strata_rocznie_proc"] / 100), jest)
            raz = 0.0 if s["raz"] else min(s["zostalo"], g["strata_jednorazowo"], jest)
            if raz > polowa:
                s["raz"] = True
            s["zostalo"] = _gr(s["zostalo"] - max(raz, polowa))
            odl = _gr(odl + max(raz, polowa))
        if x["wynik"] < 0:
            straty.append({"rok": rok, "kwota": _gr(-x["wynik"]), "zostalo": _gr(-x["wynik"]), "raz": False})
        podatek = _zl(_zl(d - odl) * g["podatek_proc"] / 100)
        razem += podatek
        bez += _zl(_zl(d) * g["podatek_proc"] / 100)
        lata.append({"rok": rok, "odliczono": _gr(odl), "podatek": podatek})
    ostatni, ile = w[-1]["rok"], _r("gielda", w[-1]["rok"])["strata_lat"]
    zostalo = _suma(s["zostalo"] for s in straty if ostatni - s["rok"] < ile)
    return {"lata": lata, "podatek": razem, "mniej_podatku": bez - razem, "przepadlo": _gr(_suma(s["zostalo"] for s in straty) - zostalo), "zostalo": _gr(zostalo)}


def krypto_rok(rok, przychod=0, koszty=0, z_poprzednich_lat=0):
    """Kryptowaluty w PIT-38. `przychod`: wymiana na złote, euro, towar albo usługę; zamiany jednej kryptowaluty na drugą nie wpisujesz. `koszty`: wszystko, co w tym roku wydałeś na zakup i prowizje, nawet gdy nic nie sprzedałeś.

    Nadwyżka kosztów przechodzi na następny rok bez limitu lat, ale tylko w zeznaniu, które składasz. Nie łączy się jej ze stratą z akcji.
    `z_poprzednich_lat`: nadwyżka kosztów z zeznania za poprzedni rok."""
    _wymagaj(min(przychod, koszty, z_poprzednich_lat) >= 0, "kwoty od 0")
    razem = _gr(koszty + z_poprzednich_lat)
    dochod, podstawa = _gr(max(przychod - razem, 0.0)), _zl(przychod - razem)
    return {"przychod": _gr(przychod), "koszty": razem, "dochod": dochod, "na_nastepny_rok": _gr(max(razem - przychod, 0.0)), "podstawa": podstawa, "podatek": _zl(podstawa * _r("gielda", rok)["podatek_proc"] / 100)}


def krypto_lata(lata):
    """Kilka lat kryptowalut po kolei. `lata`: lista {rok, przychod, koszty}, każdy rok raz; rok, którego brakuje w środku, liczy się jako zero. `bez_przenoszenia`: podatek, gdyby nie wpisywać kosztów w latach bez sprzedaży."""
    w = sorted(lata, key=lambda x: x["rok"])
    _wymagaj(len(w) > 0 and len({x["rok"] for x in w}) == len(w) and all(x["rok"] == int(x["rok"]) for x in w), "co najmniej jeden rok, każdy raz")
    zostaje, podatek, bez, out = 0.0, 0, 0, []
    for x in w:
        k = krypto_rok(x["rok"], x.get("przychod", 0), x.get("koszty", 0), zostaje)
        zostaje = k["na_nastepny_rok"]
        podatek += k["podatek"]
        bez += krypto_rok(x["rok"], x.get("przychod", 0), x.get("koszty", 0))["podatek"]
        out.append({"rok": x["rok"], "dochod": k["dochod"], "podatek": k["podatek"], "na_nastepny_rok": zostaje})
    return {"lata": out, "podatek": podatek, "bez_przenoszenia": bez, "na_nastepny_rok": zostaje}


def dywidenda(rok, kwota, kurs=1, pobrano_proc=0, umowa_proc=None, kraj=None):
    """dywidenda z zagranicy; odliczasz podatek pobrany u źródła, ale nie więcej niż stawka z umowy z tym krajem i 19%"""
    g = _r("gielda", rok)
    stawka = umowa_proc if umowa_proc is not None else g["dywidendy_umowa_proc"].get(kraj)
    _wymagaj(stawka is not None or pobrano_proc == 0, "podaj stawkę z umowy podatkowej z krajem spółki")
    b = kwota * kurs
    pobrano, odl = b * pobrano_proc / 100, b * min(pobrano_proc, stawka or 0, g["podatek_proc"]) / 100
    doplata = _zl(b * g["podatek_proc"] / 100 - odl)
    return {"brutto": _gr(b), "pobrano": _gr(pobrano), "odliczenie": _gr(odl), "doplata": doplata, "na_reke": _gr(b - pobrano - doplata)}


def pit38_rok(rok, wynik=0, straty=(), dywidendy=()):
    """Cały PIT-38: zysk albo strata ze sprzedaży i dywidendy z zagranicy z jednego roku. Strata ze sprzedaży nie zmniejsza podatku od dywidend.

    `dywidendy`: lista {kwota, pobrano_proc, kraj albo umowa_proc, kurs}. Bez formularza W-8BEN Stany Zjednoczone pobierają 30%, a w Polsce odliczysz tylko 15% z umowy. Reszta to `przepada`.
    Podatek od wszystkich dywidend zaokrągla się raz, dlatego suma może się różnić o złotówkę od liczenia każdej osobno funkcją `dywidenda`."""
    g, t = _r("gielda", rok), _r("gielda", rok)["podatek_proc"]
    zysk = _gr(max(wynik, 0.0))
    odliczono = _odlicz_straty(g, rok, zysk, straty)
    podstawa = _zl(zysk - odliczono)
    brutto, pobrano, odl = [], [], []
    for d in dywidendy:
        kurs, proc = d.get("kurs", 1), d.get("pobrano_proc", 0)
        stawka = d["umowa_proc"] if d.get("umowa_proc") is not None else g["dywidendy_umowa_proc"].get(d.get("kraj"))
        _wymagaj(d["kwota"] >= 0 and kurs > 0 and 0 <= proc <= 100 and (stawka is not None or proc == 0), "kwota od 0, a przy podatku pobranym za granicą stawka z umowy z tym krajem")
        b = d["kwota"] * kurs
        brutto.append(_gr(b))
        pobrano.append(_gr(b * proc / 100))
        odl.append(_gr(b * min(proc, stawka or 0, t) / 100))
    b, u, o = _gr(_suma(brutto)), _gr(_suma(pobrano)), _gr(_suma(odl))
    od_zysku, od_dywidend = _zl(podstawa * t / 100), _zl(max(_gr(b * t / 100) - o, 0.0))
    return {"zysk": zysk, "strata_na_kolejne_lata": _gr(max(-wynik, 0.0)), "odliczona_strata": _gr(odliczono), "podatek_od_zysku": od_zysku, "dywidendy": b, "pobrano_za_granica": u, "odliczenie": o, "przepada": _gr(u - o),
            "podatek_od_dywidend": od_dywidend, "podatek": od_zysku + od_dywidend}


# ---------------------------------------------------------------- spółka, auto w firmie, rodzina
def spolka_rok(rok, przychod, koszty=0, obsluga=0, estonski=False):
    """Mała spółka z o.o. z jednym wspólnikiem, który wypłaca cały zysk i sam płaci ZUS. `obsluga`: księgowość i inne koszty samej spółki.

    `estonski`: ryczałt od dochodów spółek. Stawki dla małego podatnika, czyli do 2 mln euro przychodu."""
    s, z = _r("spolka", rok), _r("zus_zdrowotna", rok)
    _wymagaj(przychod > 0 and koszty >= 0 and obsluga >= 0, "przychód powyżej 0, koszty od 0")
    zysk = przychod - koszty - obsluga
    cit = _zl(_zl(zysk) * s["estonski_proc" if estonski else "cit_proc"] / 100)
    if estonski:
        pit = _zl(_zl(zysk) * s["dywidenda_proc"] / 100 - cit * s["estonski_odliczenie_proc"] / 100)
    else:
        pit = _zl(_zl(zysk - cit) * s["dywidenda_proc"] / 100)
    skladki = sum(zus_firma(rok, "duzy", m)["razem"] for m in range(1, 13))
    zdr = 12 * _gr(z["srednia_iv_kw"] * s["zdrowotna_czesc_sredniej_proc"] / 100 * z["zdrowotna_proc"] / 100)
    return {"zysk": _gr(zysk), "cit": cit, "podatek_od_dywidendy": pit, "zus": _gr(skladki), "zdrowotna": _gr(zdr), "netto": _gr(zysk - cit - pit - skladki - zdr)}


def stawki_spolki(rok, przychod, kurs_euro, sprzedaz_poprzednia=0, kurs_euro_pazdziernik=None, nowa=False):
    """Które stawki ma spółka. 9% wymaga dwóch rzeczy: przychód z tego roku i sprzedaż z VAT z poprzedniego nie przekraczają 2 mln euro. Dla estońskiego CIT liczy się tylko sprzedaż z poprzedniego roku.

    `nowa`: firma zaczyna w tym roku i nie powstała z przekształcenia ani podziału, wtedy sprzedaż z poprzedniego roku się nie liczy."""
    s = _r("spolka", rok)
    _wymagaj(przychod >= 0 and sprzedaz_poprzednia >= 0 and kurs_euro > 0 and (nowa or (kurs_euro_pazdziernik or 0) > 0), "podaj kurs euro z pierwszego dnia roboczego roku i z pierwszego dnia roboczego października")
    limit = 1000 * _zl(s["maly_limit_euro"] * kurs_euro / 1000)
    limit_sprzedazy = 0 if nowa else 1000 * _zl(s["maly_limit_euro"] * kurs_euro_pazdziernik / 1000)
    status = nowa or sprzedaz_poprzednia <= limit_sprzedazy
    return {"limit_przychodu": limit, "limit_sprzedazy": limit_sprzedazy, "maly_podatnik": status, "cit_proc": s["cit_proc" if status and przychod <= limit else "cit_zwykly_proc"], "estonski_proc": s["estonski_proc" if status else "estonski_zwykly_proc"]}


def cit_spolki(rok, dochod, zyski_kapitalowe=0, maly=True):
    """klasyczny CIT od dochodu z działalności i osobno od zysków kapitałowych, które zawsze mają 19%. `maly`: czy spółka ma stawkę 9%"""
    s = _r("spolka", rok)
    a, b = _zl(dochod), _zl(zyski_kapitalowe)
    podatek = _zl((a * s["cit_proc" if maly else "cit_zwykly_proc"] + b * s["cit_zwykly_proc"]) / 100)
    return {"podstawa": a + b, "podatek": podatek, "zostaje": _gr(dochod + zyski_kapitalowe - podatek)}


def _podatek_wspolnika(s: dict, zysk: float, cit: int, udzial_proc: float, maly: bool, estonski: bool) -> int:
    """19% od dywidendy; przy estońskim CIT mniejsze o 90% albo 70% podatku spółki przypadającego na wspólnika"""
    if estonski:
        odliczenie = cit * udzial_proc / 100 * s["estonski_odliczenie_proc" if maly else "estonski_odliczenie_zwykly_proc"] / 100
        return _zl(_zl(zysk * udzial_proc / 100) * s["dywidenda_proc"] / 100 - odliczenie)
    return _zl(_zl((zysk - cit) * udzial_proc / 100) * s["dywidenda_proc"] / 100)


def dywidenda_ze_spolki(rok, zysk, udzial_proc=100, maly=True, estonski=False):
    """Ile z zysku spółki z o.o. trafia do wspólnika po CIT i podatku od dywidendy. `razem_proc`: jaką część jego zysku zabrały oba podatki.

    `maly`: stawka 9% (albo 10% przy estońskim CIT), inaczej 19% (albo 20%)."""
    s = _r("spolka", rok)
    _wymagaj(zysk > 0 and 0 < udzial_proc <= 100, "zysk powyżej 0, udział do 100%")
    cit = _zl(_zl(zysk) * s[("estonski" if estonski else "cit") + ("_proc" if maly else "_zwykly_proc")] / 100)
    pit = _podatek_wspolnika(s, zysk, cit, udzial_proc, maly, estonski)
    czesc = zysk * udzial_proc / 100
    netto = _gr(czesc - cit * udzial_proc / 100 - pit)
    return {"cit": cit, "podatek_od_dywidendy": pit, "na_reke": netto, "razem_proc": _gr(100 - 100 * netto / czesc)}


def pensja_z_powolania(rok, brutto_mies, inny_dochod=0):
    """Rok wynagrodzenia członka zarządu z powołania: bez ZUS, ze składką zdrowotną 9% i podatkiem ze skali. Koszty jak na jednym etacie.

    `inny_dochod`: dochód ze skali z innych źródeł, na przykład z etatu. Podatek i danina to tyle, ile dokłada sama pensja z powołania."""
    _r("spolka", rok)
    p, z = _pit_od_2022(rok), _r("zus_zdrowotna", rok)
    _wymagaj(brutto_mies >= 600 and inny_dochod >= 0, "pensja od 600 zł miesięcznie; przy niższej składkę zdrowotną ogranicza art. 83 ustawy zdrowotnej")
    dochod = 12 * brutto_mies - p["koszty_etat"]
    pit = _podatek(p, inny_dochod + dochod) - _podatek(p, inny_dochod)
    danina = danina_solidarnosciowa(rok, inny_dochod + dochod)["danina"] - danina_solidarnosciowa(rok, inny_dochod)["danina"]
    zdr = 12 * _gr(brutto_mies * z["zdrowotna_proc"] / 100)
    return {"brutto": _gr(12 * brutto_mies), "koszty": p["koszty_etat"], "pit": pit, "danina": danina, "zdrowotna": _gr(zdr), "netto": _gr(12 * brutto_mies - pit - danina - zdr)}


def ukryte_zyski_z_pensji(rok, wyplata_mies, srednia_w_firmie, srednia_w_sektorze):
    """Estoński CIT: jaka część miesięcznej pensji wspólnika jest ukrytym zyskiem z podatkiem 10% albo 20%.

    Obie średnie bierzesz z miesiąca przed wypłatą: pensję wypłacaną w Twojej spółce i przeciętne wynagrodzenie w firmach z GUS."""
    s = _r("spolka", rok)
    _wymagaj(min(wyplata_mies, srednia_w_firmie, srednia_w_sektorze) >= 0, "kwoty od 0")
    limit = s["ukryte_zyski_krotnosc"] * min(srednia_w_firmie, srednia_w_sektorze)
    return {"limit": _gr(limit), "ukryty_zysk": _gr(max(wyplata_mies - limit, 0))}


def spolka_z_pensja(rok, przychod, koszty=0, brutto_mies=0, maly=True, estonski=False, jeden_wspolnik=True):
    """Rok wspólnika, który ma całą spółkę albo dzieli ją z rodziną: część zysku bierze jako pensję z powołania, resztę jako dywidendę. Pensja zmniejsza zysk spółki.

    `jeden_wspolnik`: płaci wtedy także ZUS i drugą składkę zdrowotną jak przedsiębiorca. Bez tego wynik dotyczy wszystkich wspólników razem."""
    s, z = _r("spolka", rok), _r("zus_zdrowotna", rok)
    _wymagaj(przychod > 0 and koszty >= 0 and brutto_mies >= 0, "przychód powyżej 0, koszty i pensja od 0")
    _wymagaj(not estonski or brutto_mies <= s["ukryte_zyski_krotnosc"] * z["srednia_iv_kw"], "przy tak wysokiej pensji część może być ukrytym zyskiem: ukryte_zyski_z_pensji")
    pensja = pensja_z_powolania(rok, brutto_mies) if brutto_mies else {"pit": 0, "danina": 0, "zdrowotna": 0.0, "netto": 0.0}
    zysk = przychod - koszty - 12 * brutto_mies
    cit = _zl(_zl(zysk) * s[("estonski" if estonski else "cit") + ("_proc" if maly else "_zwykly_proc")] / 100)
    pit = _podatek_wspolnika(s, zysk, cit, 100, maly, estonski)
    zus = sum(zus_firma(rok, "duzy", m)["razem"] for m in range(1, 13)) if jeden_wspolnik else 0
    zdr = pensja["zdrowotna"] + (12 * _gr(z["srednia_iv_kw"] * s["zdrowotna_czesc_sredniej_proc"] / 100 * z["zdrowotna_proc"] / 100) if jeden_wspolnik else 0)
    oddane = cit + pit + pensja["pit"] + pensja["danina"] + zus + zdr
    return {"zysk": _gr(zysk), "cit": cit, "podatek_od_dywidendy": pit, "pit_od_pensji": pensja["pit"] + pensja["danina"], "zus": _gr(zus), "zdrowotna": _gr(zdr), "netto": _gr(przychod - koszty - oddane)}


def _odliczony_vat(a: dict, brutto: float, uzycie: str) -> float:
    """VAT z faktury do grosza, a potem 50% albo całość"""
    return _gr(_gr(brutto * a["vat_proc"] / (100 + a["vat_proc"])) * (a["vat_mieszany_proc"] if uzycie == "mieszany" else 100) / 100)


def auto_w_firmie(rok, cena, naped="spalinowe", uzycie="mieszany"):
    """Ile z ceny auta (z VAT) firma na VAT wpisze w koszty. `naped`: spalinowe, niskoemisyjne (poniżej 50 g CO2 na km) albo elektryk; `uzycie`: mieszany albo firmowy.

    `w_kosztach_proc` to część raty leasingu bez odsetek, która wchodzi w koszty."""
    a = _r("auto", rok)
    _wymagaj(cena > 0 and naped in a["limit"] and uzycie in ("mieszany", "firmowy"), "cena powyżej 0, znany napęd i użycie")
    vat = _odliczony_vat(a, cena, uzycie)
    wartosc, limit = _gr(cena - vat), a["limit"][naped]
    return {"vat_odliczony": vat, "wartosc": wartosc, "limit": limit, "w_kosztach": min(wartosc, limit), "poza_kosztami": _gr(max(wartosc - limit, 0.0)), "w_kosztach_proc": _proc(min(limit / wartosc, 1.0) * 100)}


def leasing_w_kosztach(rok, cena, kapital, odsetki, naped="spalinowe", uzycie="mieszany", eksploatacja=0):
    """Rata leasingu i wydatki na auto z fakturami z VAT: ile VAT-u odliczysz i ile wejdzie w koszty. Limit auta dotyczy tylko kapitału, odsetki wchodzą w całości"""
    a, w = _r("auto", rok), auto_w_firmie(rok, cena, naped, uzycie)
    _wymagaj(min(kapital, odsetki, eksploatacja) >= 0, "kwoty od 0")
    vk, vo, ve = (_odliczony_vat(a, x, uzycie) for x in (kapital, odsetki, eksploatacja))
    k = (kapital - vk) * min(w["limit"] / w["wartosc"], 1.0)
    e = (eksploatacja - ve) * (100 - (a["poza_kosztami_mieszany_proc"] if uzycie == "mieszany" else 0)) / 100
    return {"vat_odliczony": _gr(vk + vo + ve), "koszt_raty": _gr(k + odsetki - vo), "koszt_eksploatacji": _gr(e), "poza_kosztami": _gr(kapital + odsetki + eksploatacja - vk - vo - ve - _gr(k + odsetki - vo) - _gr(e))}


def zasilek_macierzynski(rok, brutto_mies, tygodnie=32, wariant="rowny"):
    """Zasiłek jednego rodzica przed podatkiem, przy stałej pensji z etatu. `tygodnie`: urlop rodzicielski po macierzyńskim, najwyżej 32 dla jednej osoby.

    `rowny`: 81,5% przez cały czas (bez rodzicielskiego macierzyński jest po 100%); `dwa`: 100%, a potem 70%. Dzień to 1/30 podstawy, zaokrąglony do grosza."""
    f = _r("rodzina", rok)
    _wymagaj(brutto_mies > 0 and wariant in ("rowny", "dwa") and 0 <= tygodnie <= f["rodzicielski_tygodni"] - f["drugi_rodzic_tygodni"], "pensja powyżej 0, od 0 do 32 tygodni")
    podstawa = _gr(brutto_mies - _suma(_skladki_etat(rok, 12 * brutto_mies)) / 12)
    p1, p2 = (f["macierzynski_proc"], f["rodzicielski_proc"]) if wariant == "dwa" else (f["rowny_proc"] if tygodnie > 0 else f["macierzynski_proc"], f["rowny_proc"])
    d1, d2 = _gr(podstawa * p1 / 3000), _gr(podstawa * p2 / 3000)
    return {"podstawa": podstawa, "dzien_macierzynski": d1, "dzien_rodzicielski": d2, "macierzynski": _gr(7 * f["macierzynski_tygodni"] * d1), "rodzicielski": _gr(7 * tygodnie * d2), "razem": _gr(7 * f["macierzynski_tygodni"] * d1 + 7 * tygodnie * d2)}


def aktywny_rodzic(rok, miesiac_dziecka, sposob="zlobek", oplata=0, pensja_a=0, pensja_b=0):
    """Świadczenie za jeden miesiąc. `miesiac_dziecka`: ile pełnych miesięcy ma dziecko. `praca`: oboje pracujecie, liczą się pensje brutto; `zlobek`: liczy się `oplata`; `dom`: bez warunków.

    Bez dziecka z niepełnosprawnością i bez dopłat gminy."""
    f, minimalna = _r("rodzina", rok), _r("pit", rok)["placa_minimalna"][0][1]
    _wymagaj(miesiac_dziecka >= 0 and sposob in ("praca", "zlobek", "dom") and min(oplata, pensja_a, pensja_b) >= 0, "wiek i kwoty od 0, znany sposób")
    od, do = f["aktywny_miesiace"]
    if sposob == "zlobek":
        kwota = min(f["aktywny_zlobek"], oplata) if miesiac_dziecka < do and oplata <= f["zlobek_limit_oplaty"] else 0
        return {"kwota": _gr(kwota), "doplacasz": _gr(oplata - kwota)}
    kwota = f["aktywny_dom"] if sposob == "dom" else f["aktywny_praca"]
    if sposob == "praca" and (min(pensja_a, pensja_b) * 100 < minimalna * f["aktywny_kazdy_proc_minimalnej"] or (pensja_a + pensja_b) * 100 < minimalna * f["aktywny_razem_proc_minimalnej"]):
        kwota = 0
    return {"kwota": _gr(kwota if od <= miesiac_dziecka < do else 0), "doplacasz": 0.0}


# ---------------------------------------------------------------- codzienne
def wzrost_cen(procenty):
    """łączny wzrost cen z kolejnych okresów i co stało się z 10 000 zł"""
    w = 1.0
    for p in procenty:
        w *= 1 + p / 100
    return {"proc": _proc(100 * (w - 1)), "z_10000": _gr(10000 * w), "warte_10000": _gr(10000 / w)}


def zysk_realny(nominalnie_proc, inflacja_proc, belka=True):
    """zysk po podatku 19% i po inflacji"""
    n = nominalnie_proc * (1 - (_najnowsze("codzienne")["belka_proc"] / 100 if belka and nominalnie_proc > 0 else 0))
    return {"po_podatku_proc": _proc(n), "realnie_proc": _proc(100 * ((1 + n / 100) / (1 + inflacja_proc / 100) - 1))}


def odkladanie(wplata_mies, lata, stopa_proc, oplata_proc=0, start=0):
    """wpłata na początku miesiąca; stopa i opłata roczna rozłożone na miesiące"""
    m, s = ((1 + stopa_proc / 100) * (1 - oplata_proc / 100)) ** (1 / 12), float(start)
    for _ in range(12 * lata):
        s = (s + wplata_mies) * m
    return {"wplacone": _gr(start + 12 * lata * wplata_mies), "na_koniec": _gr(s)}


def rrso(kwota, rata, liczba_rat):
    """rzeczywista roczna stopa kredytu z równymi ratami co miesiąc"""
    _wymagaj(rata * liczba_rat >= kwota > 0, "suma rat nie może być niższa od kwoty")
    a, b = 0.0, 10000.0
    wartosc = lambda r: sum(rata / (1 + r) ** (k / 12) for k in range(1, liczba_rat + 1))
    _wymagaj(wartosc(b) <= kwota, "RRSO powyżej 1 000 000%, sprawdź kwotę i ratę")
    for _ in range(200):
        r = (a + b) / 2
        if wartosc(r) > kwota:
            a = r
        else:
            b = r
    return {"rrso_proc": _proc(100 * a)}


def odsetki_maksymalne(stopa_ref_proc):
    """najwyższe odsetki od pożyczki: dwa razy (stopa referencyjna NBP + 3,5 punktu)"""
    return {"proc": _proc(2 * (stopa_ref_proc + _najnowsze("codzienne")["odsetki_ustawowe_ponad_nbp_pp"]))}


def darowizna(kwota, grupa="I", najblizsi_zgloszona=False):
    """`najblizsi_zgloszona`: grupa zerowa, zgłoszenie w 6 miesięcy i przelew, gdy to pieniądze"""
    d = _najnowsze("codzienne")["darowizny"]
    _wymagaj(grupa in d and kwota >= 0, "grupa I, II albo III")
    podstawa = _zl(max(kwota - d[grupa]["kwota_wolna"], 0))
    podatek = 0.0
    for od, staly, proc in d[grupa]["skala"]:
        if podstawa > od:
            podatek = staly + (podstawa - od) * proc / 100
    return {"podstawa": 0 if najblizsi_zgloszona else podstawa, "podatek": 0 if najblizsi_zgloszona else _zl(podatek)}


KTO = {"malzonek": "I", "dziecko": "I", "wnuk": "I", "rodzic": "I", "dziadek": "I", "rodzenstwo": "I", "pasierb": "I", "ojczym": "I", "macocha": "I", "ziec": "I", "synowa": "I", "tesc": "I",
       "dziecko_rodzenstwa": "II", "rodzenstwo_rodzica": "II", "malzonek_rodzenstwa": "II", "rodzenstwo_malzonka": "II", "malzonek_wnuka": "II", "obcy": "III"}
_BEZ_ZWOLNIENIA = ("ziec", "synowa", "tesc")  # są w grupie I, ale nie ma ich w art. 4a


def spadek_darowizna(rok, kwota, kto, dlugi=0, wczesniej=(), spadek=False, zgloszona=False, notariusz=False, pieniadze=False, przelew=False, mieszkanie_m2=0):
    """Podatek od jednego spadku albo jednej darowizny. `kto`: kim jesteś dla osoby, od której dostajesz: malzonek, dziecko, wnuk, rodzic, dziadek, rodzenstwo, pasierb, ojczym, macocha, ziec, synowa, tesc, dziecko_rodzenstwa, rodzenstwo_rodzica, malzonek_rodzenstwa, rodzenstwo_malzonka, malzonek_wnuka albo obcy.

    `wczesniej`: co dostałeś od tej samej osoby, lista {rok, kwota, podatek}. Liczy się ten rok i pięć poprzednich; starsze pozycje funkcja pomija.
    Najbliższa rodzina nie płaci nic, gdy suma mieści się w kwocie wolnej albo gdy zgłosisz nabycie w pół roku na SD-Z2 (`zgloszona`); przy akcie notarialnym (`notariusz`) zgłoszenia nie trzeba. Pieniądze z darowizny (`pieniadze`) muszą wtedy przyjść przelewem albo przekazem (`przelew`). Bez tego płacisz jak grupa I.
    `mieszkanie_m2`: powierzchnia mieszkania, gdy `kwota` to jego wartość, a Ty spełniasz warunki art. 16, m.in. mieszkasz w nim pięć lat i nie masz innego. Bez podatku jest wtedy 110 m2. W grupie II tylko przy spadku, a w III tylko przy spadku po osobie, którą opiekowałeś się co najmniej dwa lata na podstawie umowy.
    Funkcja nie liczy stawki 20% za darowiznę ujawnioną dopiero przy kontroli."""
    _wymagaj(kto in KTO, "nieznana osoba: " + ", ".join(KTO))
    grupa = KTO[kto]
    g = _r("codzienne", rok)["darowizny"][grupa]
    _wymagaj(min(kwota, dlugi, mieszkanie_m2) >= 0 and all(w["rok"] <= rok and w["kwota"] >= 0 and w.get("podatek", 0) >= 0 for w in wczesniej), "kwoty od 0, wcześniejsze lata nie późniejsze niż ten rok")
    _wymagaj(mieszkanie_m2 == 0 or grupa == "I" or spadek, "ulga na mieszkanie w grupie II i III jest tylko przy spadku")
    bylo = [w for w in wczesniej if w["rok"] >= rok - 5]
    dawne, czysta = _suma([w["kwota"] for w in bylo]), max(kwota - dlugi, 0.0)
    razem = _gr(dawne + czysta)
    najblizsi = grupa == "I" and kto not in _BEZ_ZWOLNIENIA
    ponad = razem > g["kwota_wolna"]
    dowod = spadek or not pieniadze or przelew
    zwolniona = najblizsi and ponad and (zgloszona or notariusz) and dowod
    do_podatku = _gr(dawne + (czysta * max(mieszkanie_m2 - 110, 0) / mieszkanie_m2 if mieszkanie_m2 else czysta))
    podstawa = 0 if zwolniona else _zl(do_podatku - g["kwota_wolna"])
    nalezny = 0.0
    for od, staly, proc in g["skala"]:
        if podstawa > od:
            nalezny = staly + (podstawa - od) * proc / 100
    return {"grupa": grupa, "razem_z_5_lat": razem, "kwota_wolna": g["kwota_wolna"], "trzeba_zglosic": najblizsi and ponad and not notariusz, "zwolniona": zwolniona, "podstawa": podstawa,
            "podatek": _zl(max(_zl(nalezny) - _suma([w.get("podatek", 0) for w in bylo]), 0.0))}


def termin_zgloszenia(dzien, miesiecy=6):
    """Ostatni dzień na zgłoszenie w urzędzie skarbowym: 6 miesięcy na SD-Z2, 1 miesiąc na SD-3. `dzien`: dzień darowizny, a przy spadku dzień uprawomocnienia się postanowienia sądu albo zarejestrowania aktu u notariusza. Sobota i święto przesuwają termin na następny dzień roboczy."""
    _wymagaj(miesiecy == int(miesiecy) and 1 <= miesiecy <= 12 and "2020" <= _dzien(dzien)[:4] <= "2100", "dzień od 2020 do 2100 roku, od 1 do 12 miesięcy")
    m = int(dzien[:4]) * 12 + int(dzien[5:7]) - 1 + int(miesiecy)
    ostatni = (date(m // 12 + m % 12 // 11, (m + 1) % 12 + 1, 1) - timedelta(1)).day
    d = date(m // 12, m % 12 + 1, min(int(dzien[8:]), ostatni))
    while not _roboczy(d):
        d += timedelta(1)
    return {"ostatni_dzien": d.isoformat()}


def _udzialy(dzieci, malzonek, rodzice, rodzenstwo) -> dict:
    """udział jednej osoby jako (licznik, mianownik); art. 931-933 Kodeksu cywilnego"""
    _wymagaj(all(x == int(x) and x >= 0 for x in (dzieci, rodzice, rodzenstwo)) and rodzice <= 2 and (dzieci or malzonek or rodzice or rodzenstwo), "liczby osób od 0, rodziców najwyżej dwoje, ktoś musi dziedziczyć")
    if dzieci:
        if not malzonek:
            return {"malzonek": (0, 1), "dziecko": (1, dzieci), "rodzic": (0, 1), "rodzenstwo": (0, 1)}
        return {"malzonek": (1, min(dzieci + 1, 4)), "dziecko": (1, dzieci + 1) if dzieci < 3 else (3, 4 * dzieci), "rodzic": (0, 1), "rodzenstwo": (0, 1)}
    if not rodzice and not rodzenstwo:
        return {"malzonek": (1, 1), "dziecko": (0, 1), "rodzic": (0, 1), "rodzenstwo": (0, 1)}
    n = 4 if malzonek else 2  # tyle części, z których po jednej przypada na każde z rodziców
    rodzic = (0, 1) if not rodzice else (1, n) if rodzice == 2 or rodzenstwo else (2, n)
    return {"malzonek": (1, 2) if malzonek else (0, 1), "dziecko": (0, 1), "rodzic": rodzic, "rodzenstwo": (2 - rodzice, n * rodzenstwo) if rodzenstwo and rodzice < 2 else (0, 1)}


def dziedziczenie(majatek, dzieci=0, malzonek=False, rodzice=0, rodzenstwo=0):
    """Kto ile dziedziczy bez testamentu: kwota na jedną osobę z każdej grupy. `majatek`: spadek po odjęciu długów. Przy małżeństwie ze wspólnym majątkiem połowa należy do żyjącego małżonka i do spadku nie wchodzi.

    `dzieci`: licz też dziecko, które zmarło wcześniej i zostawiło swoje dzieci; one dzielą jego część. Tak samo `rodzenstwo`. `rodzice`: ilu żyje."""
    _wymagaj(majatek >= 0, "majątek od 0")
    return {k: _gr(majatek * a / b) for k, (a, b) in _udzialy(dzieci, malzonek, rodzice, rodzenstwo).items()}


def zachowek(majatek, kto, dzieci=0, malzonek=False, rodzice=0, rodzenstwo=0, darowizny=0, otrzymane=0, dwie_trzecie=False, dzieli_na=1):
    """Ile należy się bliskiej osobie pominiętej w testamencie. `kto`: dziecko, malzonek, rodzic; rodzeństwu zachowek się nie należy. Rodzicowi tylko wtedy, gdy zmarły nie miał dzieci.

    Zwykle to połowa tego, co dałoby dziedziczenie bez testamentu, a `dwie_trzecie` tego udziału dostaje małoletnie dziecko albo wnuk i osoba trwale niezdolna do pracy.
    `majatek`: spadek po odjęciu długów. `darowizny`: te, które dolicza się do spadku, razem z darowizną dla tej osoby. `otrzymane`: co ta osoba już dostała w darowiźnie, spadku albo zapisie. `dzieli_na`: ile wnuków dzieli część zmarłego dziecka.
    W liczbie osób pomiń tych, którzy zostali wydziedziczeni albo zrzekli się dziedziczenia, a zostaw tych, którzy spadek odrzucili."""
    _wymagaj(kto in ("dziecko", "malzonek", "rodzic") and min(majatek, darowizny, otrzymane) >= 0 and dzieli_na == int(dzieli_na) and dzieli_na >= 1 and (dzieli_na == 1 or kto == "dziecko"), "dziecko, malzonek albo rodzic, kwoty od 0")
    a, b = _udzialy(dzieci, malzonek, rodzice, rodzenstwo)[kto]
    _wymagaj(a > 0, "tej osobie zachowek się nie należy")
    a, b = a * (2 if dwie_trzecie else 1), b * int(dzieli_na) * (3 if dwie_trzecie else 2)
    n = math.gcd(a, b)
    podstawa = _gr(majatek + darowizny)
    kwota = _gr(podstawa * a / b)
    return {"licznik": a // n, "mianownik": b // n, "podstawa": podstawa, "zachowek": kwota, "do_zaplaty": _gr(max(kwota - otrzymane, 0.0))}


def emerytura(kapital, miesiecy_zycia):
    """miesięczna emerytura brutto: kapitał z konta w ZUS podzielony przez liczbę miesięcy z tablicy GUS"""
    _wymagaj(miesiecy_zycia > 0, "liczba miesięcy powyżej 0")
    return {"brutto": _gr(kapital / miesiecy_zycia)}


def emerytura_z_konta(kapital, roczna_proc, miesiecy_zycia, nowsze=(), kwartalne_proc=()):
    """Emerytura po waloryzacjach: `kapital` (stan na 31 stycznia) rośnie raz o wskaźnik roczny, a składki zapisane później o kolejne wskaźniki kwartalne.
    `nowsze[i]` to składki, które pierwszy raz rosną w kwartale `kwartalne_proc[i]`. Wskaźnik poniżej zera liczy się jako zero"""
    _wymagaj(kapital >= 0 and miesiecy_zycia > 0 and len(nowsze) == len(kwartalne_proc) and all(x >= 0 for x in nowsze), "kwoty od 0, tyle samo składek i wskaźników kwartalnych")
    konto, nowe = _gr(kapital * (100 + max(roczna_proc, 0)) / 100), 0.0
    for x, w in zip(nowsze, kwartalne_proc):
        nowe = _gr((nowe + x) * (100 + max(w, 0)) / 100)
    return {"konto": _gr(konto + nowe), "brutto": _gr(_gr(konto + nowe) / miesiecy_zycia)}


def _dzien(x) -> str:
    try:
        assert date.fromisoformat(x).isoformat() == x
    except (AssertionError, TypeError, ValueError):
        _wymagaj(False, "dzień w zapisie RRRR-MM-DD")
    return x


def _od_marca(lista: list[dict], dzien: str) -> float:
    """kwota, która obowiązywała tego dnia; nowe wchodzą 1 marca"""
    kwoty = [x["kwota"] for x in lista if x["od"] <= dzien]
    _wymagaj(bool(kwoty), f"brak kwoty na dzień {dzien}")
    return kwoty[-1]


def _najnizsza(dzien: str, podana) -> float:
    _wymagaj(podana is not None or dzien <= EMERYTURY["najnizsza_do"], "najniższej emerytury na ten dzień jeszcze nie ogłoszono, podaj ją sam")
    _wymagaj(podana is None or podana > 0, "najniższa emerytura powyżej 0")
    return _od_marca(EMERYTURY["najnizsza_emerytura"], dzien) if podana is None else podana


def tablica_gus(dzien, wiek_lat, wiek_miesiecy=0, dzien_wieku_emerytalnego=None):
    """Przez ile miesięcy ZUS dzieli składki. `dzien`: dzień złożenia wniosku. Tablica obowiązuje od 1 kwietnia do 31 marca.

    `dzien_wieku_emerytalnego`: dzień 60. urodzin kobiety albo 65. urodzin mężczyzny. Z tablicy z tego dnia korzystasz, gdy daje wyższą emeryturę."""
    T = EMERYTURY["tablice"]
    _wymagaj(wiek_lat == int(wiek_lat) and wiek_miesiecy == int(wiek_miesiecy) and 60 <= wiek_lat < 60 + len(next(iter(T.values()))) and 0 <= wiek_miesiecy <= 11, "wiek od 60 do 80 lat, miesiące od 0 do 11")
    w = {}
    for d in (dzien, dzien_wieku_emerytalnego):
        if d is not None:
            rok = int(_dzien(d)[:4]) - (d[5:] < "04-01")
            _wymagaj(str(rok) in T, f"brak tablicy GUS na dzień {d}")
            w[rok] = T[str(rok)][int(wiek_lat) - 60][int(wiek_miesiecy)]
    _wymagaj(dzien is not None and (dzien_wieku_emerytalnego is None or dzien_wieku_emerytalnego <= dzien), "wiek emerytalny osiągasz najpóźniej w dniu wniosku")
    wniosek = max(w)
    najlepsza = min(w, key=lambda r: (w[r], -r))   # przy równych liczbach zostaje tablica z dnia wniosku
    return {"tablica": najlepsza, "miesiecy": w[najlepsza], "miesiecy_z_dnia_wniosku": w[wniosek]}


def emerytura_zus(dzien, kapital, plec, staz_lat, wiek_lat, wiek_miesiecy=0, dzien_wieku_emerytalnego=None, najnizsza_emerytura=None):
    """Emerytura brutto z nowego systemu razem z dopłatą do najniższej. Dopłata należy się po 20 latach stażu kobiecie i po 25 mężczyźnie.

    `kapital`: składki, kapitał początkowy i subkonto po waloryzacjach."""
    _wymagaj(plec in ("k", "m") and kapital >= 0 and staz_lat >= 0, "płeć k albo m, kapitał i staż od 0")
    _wymagaj(wiek_lat >= EMERYTURY["wiek_emerytalny"][plec], "wiek emerytalny to 60 lat dla kobiety i 65 dla mężczyzny")
    t = tablica_gus(dzien, wiek_lat, wiek_miesiecy, dzien_wieku_emerytalnego)
    z_konta = _gr(kapital / t["miesiecy"])
    doplata = 0.0
    if staz_lat >= EMERYTURY["staz_do_minimum"][plec]:
        doplata = _gr(max(_najnizsza(dzien, najnizsza_emerytura) - z_konta, 0))
    return {"tablica": t["tablica"], "miesiecy": t["miesiecy"], "z_konta": z_konta, "doplata": doplata, "brutto": _gr(z_konta + doplata)}


def emerytura_rolnicza(dzien, lata, skladkowa_proc=None, najnizsza_emerytura=None):
    """Emerytura z KRUS brutto na podany dzień. Tak samo liczy się renta rolnicza. Prawo do emerytury daje co najmniej 25 lat ubezpieczenia.

    `lata`: lata przyjęte do części składkowej. `skladkowa_proc`: podaj, gdy to nie jest 1% za rok, na przykład za lata sprzed lipca 1977 r. albo przy wyższych składkach z lat 1983-1990.
    `bez_podwyzszenia`: tyle dostaniesz, gdy masz też emeryturę z ZUS i obie razem przekraczają najniższą."""
    _wymagaj(lata >= 0 and (skladkowa_proc is None or skladkowa_proc >= 0), "lata i procent od 0")
    k, n = EMERYTURY["rolnicza"], _najnizsza(_dzien(dzien), najnizsza_emerytura)
    ogloszone = k["podstawowa_ogloszona"]
    if najnizsza_emerytura is None and dzien < f"{int(ogloszone[-1]['od'][:4]) + 1}-03-01":
        podstawowa = _od_marca(ogloszone, dzien)
    else:
        podstawowa = _gr(n * k["podstawowa_proc_najnizszej"] / 100)
    a = _gr(lata * k["skladkowa_proc_za_rok"] if skladkowa_proc is None else skladkowa_proc)
    pelne = math.floor(lata + 1e-9)
    b = max(k["uzupelniajaca_proc"] - k["uzupelniajaca_mniej_za_rok_proc"] * max(pelne - k["uzupelniajaca_bez_zmian_lat"], 0), k["uzupelniajaca_min_proc"])
    skladkowa, uzupelniajaca = _gr(podstawowa * a / 100), _gr(podstawowa * b / 100)
    razem = _gr(skladkowa + uzupelniajaca)
    return {"podstawowa": podstawowa, "skladkowa": skladkowa, "uzupelniajaca": uzupelniajaca, "bez_podwyzszenia": razem, "brutto": max(razem, n)}


def renta_rodzinna(swiadczenie, osob=1):
    """`swiadczenie`: emerytura, którą miała albo miałaby zmarła osoba; `osob`: ile osób ma prawo do renty"""
    _wymagaj(swiadczenie >= 0 and osob >= 1, "świadczenie od 0, co najmniej jedna osoba")
    return {"brutto": _gr(swiadczenie * _najnowsze("codzienne")["renta_rodzinna_proc"][min(osob, 3) - 1] / 100)}


def renta_wdowia(wlasna, rodzinna, najnizsza_emerytura=None):
    """zasady od 2027 roku: jedno świadczenie w całości i 25% drugiego, razem do trzykrotności najniższej emerytury. Bez podanej kwoty: 1978,49 zł, do końca lutego 2027"""
    d = _najnowsze("codzienne")
    n = d["najnizsza_emerytura"] if najnizsza_emerytura is None else najnizsza_emerytura
    _wymagaj(min(wlasna, rodzinna) >= 0 and n > 0, "kwoty od 0")
    limit, p = d["renta_wdowia_limit"] * n, d["renta_wdowia_proc"] / 100
    a, b = (max(x, min(x + y * p, limit)) for x, y in ((wlasna, rodzinna), (rodzinna, wlasna)))
    return {"limit": _gr(limit), "cala_wlasna": _gr(a), "cala_rodzinna": _gr(b), "najwiecej": _gr(max(a, b)), "wiecej_niz_jedno": _gr(max(a, b) - max(wlasna, rodzinna))}


def inflacja_koszyka(pozycje):
    """[[waga albo kwota, wzrost cen w %], ...]"""
    s = sum(w for w, _ in pozycje)
    _wymagaj(s > 0 and all(w >= 0 for w, _ in pozycje), "wagi od 0, razem powyżej 0")
    return {"proc": _proc(sum(w * x for w, x in pozycje) / s)}


def rebalancing(wartosci, cele_proc, wplata=0):
    """`zmiany`: ile dokupić (plus) albo sprzedać (minus), `wplata_bez_sprzedazy`: najmniejsza wpłata, przy której niczego nie sprzedajesz"""
    _wymagaj(len(wartosci) == len(cele_proc) > 1 and min(wartosci) >= 0 and min(cele_proc) > 0 and abs(sum(cele_proc) - 100) < 1e-9 and wplata >= 0, "wartości od 0, cele razem 100%")
    s = sum(wartosci)
    return {"zmiany": [_gr((s + wplata) * c / 100 - w) for w, c in zip(wartosci, cele_proc)], "wplata_bez_sprzedazy": _gr(max(w * 100 / c for w, c in zip(wartosci, cele_proc)) - s)}


# ---------------------------------------------------------------- terminy i odsetki za zwłokę
_STALE_SWIETA = ((1, 1, "Nowy Rok"), (1, 6, "Trzech Króli"), (5, 1, "Święto Pracy"), (5, 3, "Święto Konstytucji 3 Maja"), (8, 15, "Wniebowzięcie Najświętszej Maryi Panny"), (11, 1, "Wszystkich Świętych"), (11, 11, "Narodowe Święto Niepodległości"),
                 (12, 24, "Wigilia"), (12, 25, "Boże Narodzenie"), (12, 26, "drugi dzień Bożego Narodzenia"))
_RUCHOME_SWIETA = ((0, "Wielkanoc"), (1, "Poniedziałek Wielkanocny"), (49, "Zielone Świątki"), (60, "Boże Ciało"))


def _od_2020(dzien) -> date:
    _wymagaj("2020" <= _dzien(dzien)[:4] <= "2100", "dzień od 2020 do 2100 roku")
    return date.fromisoformat(dzien)


def dni_wolne(rok):
    """Święta w tym roku, po kolei. Wigilia jest wolna od 2025 roku."""
    _wymagaj(rok == int(rok) and 2020 <= rok <= 2100, "rok od 2020 do 2100")
    w = [(date(int(rok), m, d), n) for m, d, n in _STALE_SWIETA if n != "Wigilia" or rok >= 2025] + [(_wielkanoc(int(rok)) + timedelta(k), n) for k, n in _RUCHOME_SWIETA]
    return {"dni": [{"dzien": d.isoformat(), "nazwa": n} for d, n in sorted(w)]}


def termin_podatkowy(dzien):
    """Prawdziwy ostatni dzień terminu w urzędzie skarbowym i ZUS: gdy termin z ustawy wypada w sobotę, niedzielę albo święto, przechodzi na następny dzień roboczy"""
    d = pierwszy = _od_2020(dzien)
    while not _roboczy(d):
        d += timedelta(1)
    return {"ostatni_dzien": d.isoformat(), "przesuniety_o_dni": (d - pierwszy).days}


def _stawka_zwloki(dzien: str) -> int:
    return [s for od, s in ODSETKI["stawki"] if od <= dzien][-1]


def stawka_za_zwloke(dzien):
    """Odsetki za zwłokę w podatkach i ZUS tego dnia, % rocznie: dwie stopy lombardowe NBP i 2 punkty, co najmniej 8%. Na przyszłe dni bierze ostatnią znaną stopę."""
    _od_2020(dzien)
    s = _stawka_zwloki(dzien)
    return {"zwykla_proc": s / 100, "obnizona_proc": s / 200, "podwyzszona_proc": s * 3 / 200}


def odsetki_za_zwloke(kwota, termin, zaplata, stawka="zwykla", do_zus=False):
    """Odsetki od podatku albo składki ZUS po terminie, w pełnych złotych. `termin`: dzień z ustawy, sobota i święto przesuwają go same. `obnizona`: gdy sam poprawisz zeznanie w 6 miesięcy i dopłacisz w 7 dni, `podwyzszona`: VAT i akcyza po kontroli. Do 8,70 zł (w ZUS do 1% płacy minimalnej) odsetek nie ma."""
    mnoznik = {"zwykla": 2, "obnizona": 1, "podwyzszona": 3}.get(stawka)
    _wymagaj(0 <= kwota <= 1e9 and mnoznik and not (do_zus and stawka != "zwykla"), "kwota od 0 do miliarda, stawka: zwykla, obnizona albo podwyzszona, a w ZUS tylko zwykla")
    ostatni = date.fromisoformat(termin_podatkowy(termin)["ostatni_dzien"])
    koniec = _od_2020(zaplata)
    dni = max((koniec - ostatni).days, 0)
    # suma dni razy stawka w liczbach całkowitych: odcinki między zmianami stopy
    od, suma = ostatni + timedelta(1), 0
    zmiany = [date.fromisoformat(d) for d, _ in ODSETKI["stawki"]] + [koniec + timedelta(1)]
    for (_, s), nastepna in zip(ODSETKI["stawki"], zmiany[1:]):
        do = min(nastepna, koniec + timedelta(1))
        if do > od:
            suma += (do - od).days * s
            od = do
    licznik, mianownik = math.floor(kwota * 100 + 0.5) * suma * mnoznik, 2 * 365 * 10000   # w groszach
    if do_zus:
        rok = min(koniec.year, _lata("pit")[-1])
        prog = _gr(_od_miesiaca(_r("pit", rok)["placa_minimalna"], koniec.month if rok == koniec.year else 12) * ODSETKI["zus_prog_proc_placy_minimalnej"] / 100)
    else:
        prog = ODSETKI["prog_gr"] / 100
    nalezne = licznik > round(prog * 100) * mianownik
    odsetki = (2 * licznik + 100 * mianownik) // (200 * mianownik) if nalezne else 0
    return {"ostatni_dzien": ostatni.isoformat(), "dni": dni, "wyliczone": (2 * licznik + mianownik) // (2 * mianownik) / 100, "bez_odsetek_do": prog, "odsetki": odsetki, "razem": _gr(kwota + odsetki)}


FUNKCJE = {f.__name__: f for f in (
    pit_skala, pit_malzonkowie, pit_liniowy, pit_ryczalt, ryczalt_z_ulga, ulga_na_powrot, pit_zero, pit_rodzic, danina_solidarnosciowa, ulga_na_dzieci, limit_pit0, ulga_termomodernizacyjna, pit_etat_z_ulgami, koszty_autorskie, ryczalt_najmu, sprzedaz_mieszkania, nierejestrowana, nierejestrowana_rok, sprzedaz_rzeczy, etat_rok, zus_firma, zdrowotna_firma, zdrowotna_rok, zdrowotna_inna, firma_rok, porownaj_lata,
    limity_kont, ulga_ikze, wyplata_ikze, zwrot_ikze, zwrot_ike, ppk_miesiac, ppk_zwrot, oki_srednia, oki_stawka, oki_podatek,
    oprocentowanie_obligacji, obligacje_na_reke, dzien_stopy_nbp, kredyt, saldo_kredytu, koszt_realny, rekompensata_banku, pit38, pit38_straty, dywidenda, pit38_rok, krypto_rok, krypto_lata,
    limity_ppe_oipe, spolka_rok, stawki_spolki, cit_spolki, dywidenda_ze_spolki, pensja_z_powolania, ukryte_zyski_z_pensji, spolka_z_pensja, auto_w_firmie, leasing_w_kosztach, zasilek_macierzynski, aktywny_rodzic,
    wzrost_cen, zysk_realny, odkladanie, rrso, odsetki_maksymalne, darowizna, spadek_darowizna, termin_zgloszenia, termin_podatkowy, dni_wolne, stawka_za_zwloke, odsetki_za_zwloke, dziedziczenie, zachowek, emerytura, emerytura_z_konta, tablica_gus, emerytura_zus, emerytura_rolnicza, renta_rodzinna, renta_wdowia, inflacja_koszyka, rebalancing)}
__all__ = [*FUNKCJE]


def policz(funkcja: str, dane: dict) -> dict:
    _wymagaj(funkcja in FUNKCJE, "nieznana funkcja")
    return FUNKCJE[funkcja](**dane)
