"""Zlecenie 1121: `pobierz_badanie` (40 badań) i `zweryfikuj_stawke_2027` (stawka z cytatem)."""
import json
import re

import pytest

from finanse_pl_mcp import narzedzia as M, reguly as R
from finanse_pl_mcp.narzedzia_v115 import BADANIA_40, STAWKI, znajdz_stawki

badanie = lambda **k: M.FUNKCJE["pobierz_badanie"](k)
stawka = lambda **k: M.FUNKCJE["zweryfikuj_stawke_2027"](k)
AKT = re.compile(r"https://api\.sejm\.gov\.pl/eli/acts/(DU|MP)/(20\d\d)/(\d+)/text\.pdf")

PYTANIA = [
    ("ile wynosi limit IKE?", "ike", 30099), ("limit ikze dla firmy", "ikze_firma", 18059.4), ("jaki jest limit ikze", "ikze", 12039.6), ("kwota wolna od podatku", "kwota_wolna", 30000), ("drugi próg podatkowy", "pit_prog", 120000),
    ("płaca minimalna 2027", "placa_minimalna", 4950), ("minimalna stawka godzinowa", "stawka_godzinowa", 32.3), ("ile procent składki zdrowotnej płaci liniowiec", "zdrowotna_liniowy", 4.9), ("najniższa składka zdrowotna jdg", "zdrowotna_minimalna", 445.5),
    ("podatek od najmu", "najem_1", 8.5), ("podatek belki", "belka", 19), ("limit oki bez podatku", "oki_limit", 100000), ("stawka oki", "oki_stawka", 0.85), ("ile oszczędności na oki bez podatku", "oki_oszczednosci", 25000),
    ("limit działalności nierejestrowanej", "nierejestrowana", 11137.5), ("ulga na trzecie dziecko", "ulga_dziecko_3", 166.67), ("ulga dla młodych", "pit_zero", 85528), ("ile dopłaca pracodawca do ppk", "ppk_firma", 1.5), ("dopłata roczna ppk", "ppk_doplata", 240),
    ("limit auta elektrycznego", "auto_elektryk", 225000), ("darowizna od rodziców kwota wolna", "darowizna_grupa_1", 36120), ("termin sd-z2", "sdz2_termin", 6), ("ile tygodni macierzyńskiego", "macierzynski", 20), ("babciowe żłobek", "aktywny_zlobek", 1500),
    ("30-krotność", "limit_30", 300990), ("najniższa emerytura", "najnizsza_emerytura", 1978.49), ("renta wdowia", "renta_wdowia", 25), ("cit mała spółka", "cit_maly", 9), ("składka chorobowa", "chorobowa", 2.45), ("duży zus podstawa", "podstawa_duzy_zus", 6019.8),
    ("próg składki zdrowotnej na ryczałcie", "ryczalt_zdrowotna_prog_1", 60000), ("koszty uzyskania przychodu", "koszty_etat", 3000), ("podatek od wypłaty z ikze", "ikze_wyplata", 10), ("limit oipe", "oipe", 30099), ("vat", "vat", 23), ("podatek liniowy", "pit_liniowy", 19),
]
OBCE = ["podatek od psa", "opłata za wywóz śmieci", "stawka podatku od nieruchomości", "limit płatności gotówką", "akcyza na paliwo", "stawka vat na książki", "podatek rolny", "ile wynosi mandat za prędkość", "opłata skarbowa za pełnomocnictwo",
        "limit wypłat z bankomatu", "zasiłek pogrzebowy", "dieta za delegację", "pcc od samochodu", "podatek od spadków drugi próg", "świadczenie 800 plus", "zasiłek dla bezrobotnych", "kosmos i marchewka"]


# pytania tak, jak wpisuje je człowiek
ZWYKLE = [("Jaki jest limit wpłat na IKZE dla przedsiębiorcy w 2027?", "ikze_firma"),
          ("ile mogę wpłacić na IKE w przyszłym roku", "ike"),
          ("ile maksymalnie można wpłacić na IKZE będąc na B2B", "ikze_firma"),
          ("od jakiej kwoty płacę 32% podatku", "pit_prog"),
          ("kiedy wpadam w drugi próg", "pit_prog"),
          ("ile zarobię bez podatku dochodowego", "kwota_wolna"),
          ("jaka będzie najniższa krajowa w 2027", "placa_minimalna"),
          ("ile wynosi najniższa krajowa na godzinę", "stawka_godzinowa"),
          ("ile podatku zapłacę od zysku z akcji", "belka"),
          ("jaki podatek od odsetek z lokaty", "belka"),
          ("ile podatku od wynajmu mieszkania", "najem_1"),
          ("ile mogę zarobić bez zakładania firmy", "nierejestrowana"),
          ("ile mogę dostać od rodziców bez podatku", "darowizna_grupa_1"),
          ("ile procent pensji idzie na PPK", "ppk_pracownik"),
          ("jaki limit na OKI bez podatku", "oki_limit"),
          ("ile wynosi vat w 2027", "vat"),
          ("ile urlopu macierzyńskiego przysługuje", "macierzynski"),
          ("ile dostanę babciowego na żłobek", "aktywny_zlobek"),
          ("do ilu lat ulga dla młodych jaki limit przychodu", "pit_zero"),
          ("ile mam czasu na zgłoszenie darowizny", "sdz2_termin"),
          ("limit amortyzacji samochodu spalinowego", "auto_spalinowe"),
          ("jaka stawka cit dla małej firmy", "cit_maly"),
          ("ile wynosi składka zdrowotna na etacie", "zdrowotna"),
          ("ile odliczę na drugie dziecko", "ulga_dziecko_1"),
          ("jaki jest maksymalny limit IKZE dla samozatrudnionych", "ikze_firma"),
          ("ile wyniesie płaca minimalna brutto", "placa_minimalna"),
          ("podatek od dywidendy z polskiej spółki", "belka"),
          ("jaki procent potrąca zus na emerytalną", "emerytalna"),
          ("ile dopłaty rocznej daje państwo do ppk", "ppk_doplata"),
          ("ile wynosi podatek liniowy dla firmy", "pit_liniowy"),
          ("ile kosztów uzyskania mam na umowie o pracę", "koszty_etat"),
          ("ile wynosi najniższa emerytura brutto", "najnizsza_emerytura"),
          ("limit na zakup elektryka w leasing", "auto_elektryk"),
          ("ile tygodni rodzicielskiego", "rodzicielski"),
          ("ile procent zasiłku na rodzicielskim", "zasilek_rodzicielski"),
          ("darowizna od wujka bez podatku", "darowizna_grupa_2"),
          ("ile vat odliczę od auta", "vat_auto"),
          ("ile wynosi ulga na czwarte dziecko", "ulga_dziecko_4"),
          ("minimalna zdrowotna dla jdg", "zdrowotna_minimalna")]
OBCE += ["limit wpłat na lokatę bankową", "ile wynosi podatek od darowizny samochodu firmowego", "ile kosztuje mandat dla kierowcy ciężarówki", "limit na karcie kredytowej", "ile urlopu wypoczynkowego przysługuje", "podatek od czynności cywilnoprawnych przy zakupie mieszkania", "ile wynosi abonament rtv", "stawka za kilometr własnym autem", "ile dostanę 800 plus", "limit gotówki bez zgłoszenia na granicy", "ile wynosi zasiłek dla bezrobotnych", "kwota wolna od zajęcia komorniczego", "ile wynosi odprawa emerytalna", "ile wynosi becikowe", "ile dostanę za urlop ojcowski", "podatek od wygranej w lotto"]


@pytest.mark.parametrize("pytanie,id_", ZWYKLE)
def test_zwykle_pytanie(pytanie, id_):
    assert stawka(pytanie=pytanie)["wynik"]["id"] == id_


@pytest.mark.parametrize("pytanie,id_,wartosc", PYTANIA)
def test_pytanie_trafia_w_stawke(pytanie, id_, wartosc):
    w = stawka(pytanie=pytanie)["wynik"]
    assert (w["id"], w["wartosc"]) == (id_, wartosc)


@pytest.mark.parametrize("pytanie", OBCE)
def test_nieznana_stawka_to_odmowa_a_nie_zgadywanie(pytanie):
    with pytest.raises(ValueError, match="nie zgaduję"):
        stawka(pytanie=pytanie)


def test_inny_rok_to_odmowa():
    with pytest.raises(ValueError, match="stala_prawna_pl"):
        stawka(pytanie="limit ike w 2025")
    with pytest.raises(ValueError, match="podaj"):
        stawka()


@pytest.mark.parametrize("id_", STAWKI)
def test_kazda_stawka_ma_cytat_akt_i_adres(id_):
    d = stawka(stawka=id_)
    w = d["wynik"]
    m = AKT.fullmatch(w["zrodlo"])
    assert m and w["akt"] == f"{'Dz.U.' if m[1] == 'DU' else 'M.P.'} {m[2]} poz. {m[3]}" and d["zrodlo_pierwotne"] == [w["zrodlo"]]
    assert len(w["cytat"]) >= 10 and w["przepis"] and d["wynik_zl"] == w["wartosc"]
    if not w["wyliczenie"]:                         # liczba stoi w cytacie, a gdy nie, narzędzie mówi, z czego wyszła
        c = f"{w['wartosc']:.2f}"
        t = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "", w["cytat"]).replace(",", ".")
        assert re.search(rf"(?<![\d.])(?:{re.escape(c)}|{re.escape(c.rstrip('0').rstrip('.'))})(?!\d|\.\d)", t), (id_, w["cytat"])


def test_wyliczenia_policzone_osobno():
    v = lambda i: stawka(stawka=i)["wynik"]["wartosc"]
    assert {i for i, s in STAWKI.items() if s["wyliczenie"]} == {"kwota_wolna", "nierejestrowana", "podstawa_duzy_zus", "podstawa_maly_zus", "zdrowotna_minimalna"}
    assert (v("kwota_wolna"), v("nierejestrowana"), v("podstawa_duzy_zus"), v("podstawa_maly_zus"), v("zdrowotna_minimalna")) == (30000, 2.25 * 4950, 0.6 * 10033, 0.3 * 4950, 0.09 * 4950)


def test_stawki_zgodne_z_pakietem_regul():
    st = {(x["modul"], x["nazwa"]): x["wartosc"] for x in R.stale_roku("2027")}
    for id_, klucz in {"pit_prog": ("pit", "prog"), "ike": ("konta_emerytalne", "ike"), "ikze": ("konta_emerytalne", "ikze"), "ikze_firma": ("konta_emerytalne", "ikze_firma"), "oki_stawka": ("oki", "stawka_proc"), "limit_30": ("zus_zdrowotna", "limit_30"),
                       "zlobek_limit": ("rodzina", "zlobek_limit_oplaty"), "limit_zdrowotnej_liniowy": ("pit", "limit_zdrowotnej_liniowy")}.items():
        assert STAWKI[id_]["wartosc"] == st[klucz]


def test_sprawdzenie_liczby_z_internetu():
    assert stawka(stawka="ike", podana_wartosc=30099)["wynik"]["zgadza_sie"] is True
    w = stawka(pytanie="limit ike", podana_wartosc=28260)["wynik"]
    assert w["zgadza_sie"] is False and w["roznica"] == -1839


def test_remis_pokazuje_wszystkie_stawki():
    w = stawka(pytanie="próg składki zdrowotnej na ryczałcie")["wynik"]
    assert [x["id"] for x in w["pasuja_tez"]] == ["ryczalt_zdrowotna_prog_2"]


def test_deterministycznie():
    assert all(znajdz_stawki(p) == znajdz_stawki(p.upper()) == znajdz_stawki(p) for p, *_ in PYTANIA)


NUMERY = ["1", "2", "3", "4", "6", "7", "8", "8b", *map(str, range(9, 41))]


def test_spis_40_badan():
    w = badanie()["wynik"]
    assert w["badan"] == 40 and [x["nr"] for x in w["spis"]] == NUMERY


@pytest.mark.parametrize("nr", NUMERY)
def test_kazde_badanie_ma_liczby_i_zrodla(nr):
    d = badanie(nr=nr)
    w = d["wynik"]
    assert w["nr"] == nr and w["wnioski"] and w["ograniczenia"] and w["okres"] and len(w["liczby"]) >= 2
    assert all(isinstance(x, (int, float)) for x in w["liczby"].values()) and d["wynik_zl"] == next(iter(w["liczby"].values()))
    assert w["zrodla_danych"] and all(z["url"].startswith("https://") and z["instytucja"] and z["co"] for z in w["zrodla_danych"])
    assert (w["status_opisu"] == "opublikowany") == (int(nr.strip("b")) <= 20) == (w["strona"] is not None)
    assert not re.search("\u2014|zwłok|inżyniersk|w dzisiejszych z[ł]otych|dla Polaka|hedg", json.dumps(w, ensure_ascii=False), re.I)


def test_te_same_liczby_co_wyniki_badan_polska():
    for nr, b in list(BADANIA_40.items())[:20]:
        assert M.FUNKCJE["wyniki_badan_polska"]({"badanie": b["id"]})["wynik"]["liczby"] == badanie(nr=nr)["wynik"]["liczby"]


@pytest.mark.parametrize("nr", [0, 41, -1, 2.5, "ala", 5])
def test_zly_numer_i_nieopublikowane_badanie_5(nr):
    with pytest.raises(ValueError):
        badanie(nr=nr)


def test_numer_jako_liczba_i_z_zerem():
    assert badanie(nr=8)["wynik"]["id"] == badanie(nr="08")["wynik"]["id"] == "koszt_banku" and badanie(nr="8B")["wynik"]["id"] == "uop_vs_b2b"
