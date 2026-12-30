"""Pytania z życia: 57 sytuacji, większość po 10 zestawów liczb. Każde ma narzędzie, parametry i wynik policzony osobno, z ustaw i ze wzorów.

`wyrocznia_ustaw` nie importuje niczego z serwera. Pytania układał ten sam autor co słownik doboru, więc trafność doboru nie mówi,
jak poradzi sobie z cudzymi pytaniami. Wynik liczbowy jest niezależny.
"""
from __future__ import annotations

import re

import wyrocznia_ustaw as W

ROK, NFZ = 2027, 844.77


def kw(x, i=0):
    """kwota tak, jak piszą ludzie: 12 000 zł, 12000 zł, 12 tys. zł, 1,2 mln zł"""
    pelne = f"{x:,.2f}".replace(",", " ").replace(".", ",").removesuffix(",00")
    if i % 3 == 1 and x >= 1000 and round(x / 1000, 2) * 1000 == x:
        return f"{x / 1e6:g}".replace(".", ",") + " mln zł" if x >= 1e6 and round(x / 1e6, 3) * 1e6 == x else f"{x / 1000:g}".replace(".", ",") + " tys. zł"
    return (pelne.replace(" ", "") if i % 3 == 2 else pelne) + " zł"


def liczby(tekst: str) -> list[float]:
    """wszystkie liczby z pytania po polsku, z „tys.” i „mln”"""
    out = []
    for m in re.finditer(r"(\d{1,3}(?: \d{3})+|\d+)(?:,(\d+))?\s*(tys|mln)?", tekst):
        out.append(float(m[1].replace(" ", "") + "." + (m[2] or "0")) * {"tys": 1000, "mln": 1e6}.get(m[3], 1))
    return out


def droga(d, sciezka):
    for k in sciezka.split("."):
        d = d[int(k)] if isinstance(d, list) else d[k]
    return d


def dochod_etat(b):
    e = W.etat_rok(ROK, b)
    return e["brutto"] - e["emerytalna_rentowa"] - e["chorobowa"] - 3000


def sd(kwota, grupa):
    """Dz.U. 2023 poz. 1226: kwoty wolne i skala"""
    wolne, st = {1: (36120, (3, 5, 7)), 2: (27090, (7, 9, 12)), 3: (5733, (12, 16, 20))}[grupa]
    p = W.zlote(max(kwota - wolne, 0))
    return W.zlote(sum(W.pr(max(min(p, g) - d, 0), s) for d, g, s in ((0, 11833, st[0]), (11833, 23665, st[1]), (23665, 10**12, st[2]))))


def rrso(kwota, rata, n):
    a, b = 0.0, 50.0
    for _ in range(200):
        x = (a + b) / 2
        a, b = (x, b) if sum(rata / (1 + x) ** (k / 12) for k in range(1, n + 1)) > kwota else (a, x)
    return 100 * a


def lawina(dlugi, doplata):
    """[(saldo, proc, rata)]: raty minimalne, a wszystko ponad nie idzie w najdroższy dług"""
    s, razem, ods, m = [list(d) for d in dlugi], sum(d[2] for d in dlugi) + doplata, 0.0, 0
    while any(x[0] > 0.005 for x in s):
        m, budzet = m + 1, razem
        for x in s:
            o = x[0] * x[1] / 1200
            x[0], ods = x[0] + o, ods + o
        for x in s:
            z = min(x[2], x[0], budzet)
            x[0], budzet = x[0] - z, budzet - z
        for x in sorted(s, key=lambda x: -x[1]):
            z = min(x[0], budzet)
            x[0], budzet = x[0] - z, budzet - z
    return ods


def kroki_zysk(mies, wyd, got, dlug, proc):
    rok = 12 * mies
    a = min(dlug, rok)
    b = min(max(3 * wyd - got, 0), rok - a)
    ikze = min(rok - a - b, 12039.60)
    ike = min(rok - a - b - ikze, 30099)
    oki = min(rok - a - b - ikze - ike, 100000)
    return a * proc / 100 + ikze * 0.12 + (ike + oki) * 0.08 * 0.19


def pit_60k(b):
    p = W.zlote(dochod_etat(b))
    nowy = W.zlote(max(W.pr(p, 12) - 7200, 0) if p <= 120000 else 14400 - 7200 + W.pr(p - 120000, 32))
    return W.pit(p) - nowy


def cel_ike(cel, lat):
    m = ((1 + 0.05) * (1 - 0.002)) ** (1 / 12)
    return cel * 1.03**lat / sum(m**k for k in range(1, 12 * lat + 1))


def rosnie(lat, oplata):
    m = (1.08 * (1 - oplata)) ** (1 / 12)
    return 1000 * sum(m**k for k in range(1, 12 * lat + 1))


MIES = "styczeń luty marzec kwiecień maj czerwiec lipiec sierpień wrzesień październik listopad grudzień".split()
B10 = [5200, 6800, 7450, 8300, 9100, 10500, 12000, 13700, 15500, 18000]


# (nazwa, narzędzie, wzory pytań, zestawy, argumenty, gdzie wynik, wynik z wyroczni, dopuszczalna różnica)
def rodziny() -> list:
    r = []

    def a(nazwa, narz, pytania, zestawy, argumenty, gdzie, wynik, tol=1.0):
        assert len(zestawy) in (5, 10), nazwa
        r.append((nazwa, narz, pytania, zestawy, argumenty, gdzie, wynik, tol))

    a("pensja na rękę", "podatki_pensja_2027", ["Zarabiam {0} brutto na umowie o pracę. Ile wyjdzie na rękę przez cały 2027 rok?", "Ile na rękę w 2027 z {0} brutto?", "Dostałam ofertę {0} brutto, ile to będzie netto za rok?"],
      [(b,) for b in B10], lambda b: {"kwota_mies": b}, "rok.na_reke", lambda b: W.etat_rok(ROK, b)["netto"])
    a("pensja ponad 30-krotność", "podatki_pensja_2027", ["Ile na rękę rocznie z pensji {0} brutto? Podobno od pewnej kwoty ZUS przestaje brać.", "Mam {0} brutto na etacie, ile zostaje na rękę po podatkach?"],
      [(b,) for b in (25500, 26000, 28000, 30000, 32500, 36000, 40000, 45000, 52000, 61000)], lambda b: {"kwota_mies": b}, "rok.na_reke", lambda b: W.etat_rok(ROK, b)["netto"])
    a("IKZE na etacie", "ulga_ikze_zwrot_pl", ["Mój dochód do PIT to {0}. Wpłacę na IKZE {1}. Ile dostanę zwrotu podatku?", "Ile zwrotu z IKZE przy dochodzie {0} i wpłacie {1}?", "Dochód roczny {0}, wpłata na IKZE {1}, o ile mniejszy PIT?"],
      [(60000, 5000), (90000, 12000), (121000, 12000), (125000, 12000), (130000, 12039.6), (160000, 12039.6), (200000, 9000), (31000, 4000), (75000, 15000), (180000, 20000)], lambda d, w: {"dochod_rok": d, "wplata": w}, "mniej_podatku", lambda d, w: W.ulga_ikze(ROK, d, w)["mniej_podatku"])
    a("IKZE na firmie", "ulga_ikze_zwrot_pl", ["Mam firmę na podatku liniowym, dochód {0}. Ile zwrotu da mi wpłata {1} na IKZE?", "Prowadzę działalność, liniowy 19%, {0} dochodu, na IKZE wpłacam {1}. O ile mniej podatku?"],
      [(100000, 10000), (120000, 18000), (150000, 18059.4), (200000, 18059.4), (240000, 12000), (90000, 25000), (300000, 18059.4), (70000, 7000), (15000, 18000), (500000, 15000)],
      lambda d, w: {"dochod_rok": d, "wplata": w, "prowadzisz_firme": True, "forma": "liniowy"}, "mniej_podatku", lambda d, w: W.ulga_ikze(ROK, d, w, "liniowy", True)["mniej_podatku"])
    a("OKI i ETF na cały świat", "policz_oki_2027", ["Trzymam na OKI średnio {0} w ETF na cały świat, czyli bez zwolnienia. Jaki podatek z OKI za 2027?", "Ile podatku z OKI w 2027, jeśli przez cały rok mam tam {0} w zagranicznym ETF bez zwolnienia?"],
      [(x,) for x in (10000, 24000, 50000, 75500, 100000, 140000, 200000, 333000, 500000, 1200000)], lambda x: {"srednia_bez_zwolnienia": x}, "podatek_2027.do_zaplaty_zl", lambda x: W.oki_podatek(ROK, bez_zwolnienia=x)["podatek"])
    a("OKI: oszczędności i akcje", "policz_oki_2027", ["Na OKI mam średnio {0} w obligacjach i lokatach oraz {1} w polskich akcjach. Ile podatku z OKI za 2027?", "Jaki podatek z OKI: {0} oszczędności i {1} w akcjach z GPW?"],
      [(30000, 50000), (25000, 75000), (40000, 70000), (60000, 10000), (10000, 95000), (26000, 80000), (100000, 100000), (5000, 20000), (80000, 160000), (25500, 74500)], lambda s, i: {"srednia_oki25": s, "srednia_oki100": i}, "podatek_2027.do_zaplaty_zl", lambda s, i: W.oki_podatek(ROK, s, i)["podatek"])
    a("wspólny PIT, jedna pensja", "para_wspolny_pit_i_limity_2027", ["Mąż zarabia {0} brutto, żona nie pracuje. Ile zyskamy na wspólnym rozliczeniu PIT?", "Ja mam {0} brutto na etacie, małżonek nic nie zarabia. Co da wspólny PIT?"],
      [(b,) for b in B10], lambda x: {"a_kwota_mies": x, "b_zrodlo": "brak"}, "zyskujecie", lambda x: W.pit_malzonkowie(ROK, dochod_etat(x), 0)["zysk"])
    a("wspólny PIT, dwie pensje", "para_wspolny_pit_i_limity_2027", ["Zarabiamy {0} i {1} brutto, jesteśmy małżeństwem. Czy wspólny PIT coś da?", "Małżonkowie, pensje {0} i {1} brutto. Ile zysku ze wspólnego rozliczenia?"],
      [(16000, 4950), (20000, 6000), (12000, 11000), (25000, 5000), (9000, 8000), (30000, 9000), (14000, 6500), (18000, 17000), (13000, 5500), (22000, 4950)], lambda x, y: {"a_kwota_mies": x, "b_kwota_mies": y}, "zyskujecie", lambda x, y: W.pit_malzonkowie(ROK, dochod_etat(x), dochod_etat(y))["zysk"])
    a("wspólny PIT a liniowy", "para_wspolny_pit_i_limity_2027", ["Mam firmę na liniowym i {0} dochodu miesięcznie, żona ma etat za {1} brutto. Czy możemy rozliczyć PIT wspólnie?", "Małżeństwo: jedno na podatku liniowym ({0} miesięcznie), drugie na etacie ({1} brutto). Wspólny PIT?"],
      [(15000 + 1000 * k, 5000 + 700 * k) for k in range(10)], lambda x, y: {"a_zrodlo": "firma_liniowy", "a_kwota_mies": x, "b_kwota_mies": y}, "wspolny_pit_mozliwy", lambda x, y: False, 0)
    a("darowizna od brata bez zgłoszenia", "darowizna_spadek_sdz2", ["Brat dał mi {0} i nie zgłosiłem tego w terminie. Jaki podatek od darowizny?", "Dostałam od siostry {0}, zapomniałam o SD-Z2 na czas. Ile zapłacę?"],
      [(x,) for x in (30000, 37000, 45000, 50000, 60000, 80000, 100000, 150000, 250000, 400000)], lambda x: {"kwota": x, "od_kogo": "rodzenstwo", "zgloszenie_w_terminie": False}, "podatek", lambda x: sd(x, 1))
    a("darowizna dla siostrzeńca", "darowizna_spadek_sdz2", ["Wujek chce mi podarować {0}. Ile podatku od darowizny?", "Dostanę darowiznę {0} od ciotki. Jaki podatek?"],
      [(x,) for x in (20000, 28000, 35000, 45000, 60000, 90000, 120000, 200000, 300000, 500000)], lambda x: {"kwota": x, "od_kogo": "wujek_ciotka"}, "podatek", lambda x: sd(x, 2))
    a("darowizna bez ślubu", "darowizna_spadek_sdz2", ["Partner bez ślubu przelewa mi {0} darowizny. Ile podatku?", "Nie mamy ślubu, partnerka daje mi {0}. Jaki podatek od darowizny?"],
      [(x,) for x in (5000, 6000, 10000, 20000, 30000, 50000, 80000, 100000, 200000, 350000)], lambda x: {"kwota": x, "od_kogo": "partner_bez_slubu"}, "podatek", lambda x: sd(x, 3))
    a("darowizna od rodziców w terminie", "darowizna_spadek_sdz2", ["Rodzice przelali mi {0} na mieszkanie, zgłoszę SD-Z2 w terminie. Zapłacę podatek?", "Mama daje mi przelewem {0}, darowiznę zgłoszę na czas. Jaki podatek?"],
      [(x,) for x in (20000, 37000, 50000, 80000, 120000, 200000, 300000, 450000, 700000, 1000000)], lambda x: {"kwota": x, "od_kogo": "rodzic"}, "podatek", lambda x: 0)
    a("ryczałt i zdrowotna", "ryczalt_zdrowotna_klif_2027", ["Mam ryczałt 12% i {0} przychodu rocznie. Ile zostaje na rękę po zdrowotnej?", "Ryczałt, przychód {0} w roku. Czy wpadam w wyższą składkę zdrowotną i ile mam na rękę?"],
      [(x,) for x in (60000, 80000, 84000, 120000, 180000, 240000, 300000, 325000, 360000, 480000)], lambda x: {"przychod_rok": x}, "na_reke_rok", lambda x: W.firma_rok(ROK, "ryczalt", x)["netto"])
    a("najlepsza forma podatku", "jdg_formy_opodatkowania_2027", ["Działalność, {0} przychodu i {1} kosztów rocznie. Ryczałt, liniowy czy skala?", "Jaka forma opodatkowania firmy przy przychodzie {0} i kosztach {1} w roku?"],
      [(120000, 5000), (180000, 90000), (240000, 20000), (240000, 100000), (300000, 30000), (360000, 200000), (420000, 60000), (90000, 40000), (600000, 100000), (150000, 75000)], lambda p, k: {"przychod_rok": p, "koszty_rok": k}, "formy.0.netto", lambda p, k: max(W.firma_rok(ROK, f, p, k)["netto"] for f in ("skala", "liniowy", "ryczalt")))
    a("nadpłata co miesiąc", "harmonogram_kredytu_pl", ["Kredyt {0} na {1}% przez {2} miesięcy. Ile odsetek oszczędzę, nadpłacając {3} co miesiąc?", "Mam {0} kredytu, {1}%, zostało {2} rat. Co da nadpłata {3} miesięcznie w odsetkach?"],
      [(400000, 7, 360, 500), (300000, 6.5, 240, 1000), (250000, 7.5, 300, 300), (500000, 6, 360, 1500), (150000, 8, 120, 400), (350000, 7.2, 276, 800), (220000, 5.8, 180, 250), (600000, 6.9, 330, 2000), (100000, 9, 96, 200), (280000, 6.1, 252, 700)],
      lambda k, p, n, x: {"kwota": k, "oprocentowanie": p, "miesiecy": n, "nadplata_mies": x}, "oszczednosc", lambda k, p, n, x: W.kredyt(k, p, n, "rowne", x)["oszczednosc"])
    a("raty malejące", "harmonogram_kredytu_pl", ["Jaka będzie pierwsza rata kredytu {0} na {1}% przez {2} miesięcy przy ratach malejących?", "Raty malejące: kredyt {0}, {1}%, {2} miesięcy. Ile wyniesie pierwsza rata?"],
      [(400000, 7, 360), (300000, 6.5, 240), (250000, 7.5, 300), (500000, 6, 360), (150000, 8, 120), (350000, 7.2, 276), (220000, 5.8, 180), (600000, 6.9, 330), (100000, 9, 96), (280000, 6.1, 252)],
      lambda k, p, n: {"kwota": k, "oprocentowanie": p, "miesiecy": n, "raty": "malejace"}, "pierwsza_rata", lambda k, p, n: W.kredyt(k, p, n, "malejace")["pierwsza_rata"])
    a("opłata banku za nadpłatę", "wczesniejsza_splata_rekompensata_pl", ["Kredyt {0}, {1}%, minęło {3} miesięcy od umowy. Jaką opłatę weźmie bank za wcześniejszą spłatę {2}?", "Ile najwyżej może policzyć bank za nadpłatę {2}? Kredyt {0} na {1}%, umowa sprzed {3} miesięcy."],
      [(300000, 7, 50000, 10), (400000, 2.5, 100000, 20), (250000, 6.5, 30000, 36), (250000, 6.5, 30000, 37), (500000, 8, 200000, 6), (350000, 1.9, 40000, 30), (200000, 7.5, 80000, 48), (450000, 2.9, 90000, 35), (280000, 5.5, 25000, 24), (320000, 6.9, 60000, 60)],
      lambda k, p, x, m: {"kwota": k, "oprocentowanie": p, "nadplata": x, "miesiecy_od_umowy": m}, "rekompensata_najwyzej", lambda k, p, x, m: W.rekompensata_banku(x, p, m)["najwyzej"])
    a("działalność bez rejestracji", "dzialalnosc_nierejestrowana_limit_2027", ["Sprzedaję bez zakładania firmy: w styczniu {0}, w lutym {1}, w marcu {2}. O ile przekroczę limit działalności nierejestrowanej?", "Działalność nierejestrowana, przychody od stycznia: {0}, {1} i {2}. Ile ponad limit na kwartał?"],
      [(4000, 4000, 4000), (3000, 3500, 4600), (2000, 9000, 137.5), (2000, 9000, 138), (1000, 500, 800), (5000, 6000, 7000), (3712.5, 3712.5, 3712.5), (10000, 1000, 1000), (12000, 300, 200), (3600, 3700, 3850)],
      lambda x, y, z: {"przychody_miesieczne": [x, y, z]}, "kwartaly.0.ponad_limit", lambda x, y, z: max(x + y + z - 0.75 * 3 * 4950, 0))
    def _pit39(c, z, w, r):
        """art. 22 ust. 6f: cena zakupu rośnie o wskaźniki GUS od roku po zakupie do roku przed sprzedażą; grosze i złotówki zaokrąglone jak w PIT-39"""
        k = W.u(z)
        for rok, proc in ((2023, 1132), (2024, 1033), (2025, 1040), (2026, 1029)):
            k = k * W.F(proc, 1000) if rok > r else k
        gr = lambda x: W.F(int(x * 100 + W.F(1, 2)), 100)
        dochod = max(c - gr(k), W.u(0))
        return W.zlote(W.pr(W.zlote(dochod - gr(dochod * min(W.F(w, c), 1))), 19))
    a("sprzedaż mieszkania przed 5 latami", "ulga_mieszkaniowa_5_lat", ["Kupiłem mieszkanie w {3} za {1}, sprzedaję w 2027 za {0}, a {2} wydam na nowe. Ile podatku przy uldze mieszkaniowej?", "Sprzedaż mieszkania w 2027 za {0}, zakup w {3} za {1}, na własne cele {2}. Jaki podatek z ulgą mieszkaniową?"],
      [(600000, 400000, 300000, 2024), (500000, 350000, 500000, 2023), (450000, 300000, 100000, 2025), (800000, 500000, 600000, 2022), (380000, 360000, 200000, 2026), (700000, 450000, 0, 2024), (550000, 600000, 100000, 2023), (900000, 400000, 450000, 2025), (420000, 300000, 210000, 2024), (650000, 500000, 700000, 2023)],
      lambda c, z, w, r: {"cena_sprzedazy": c, "cena_zakupu": z, "wydatki_na_wlasne_mieszkanie": w, "rok_zakupu": r}, "podatek_z_ulga", _pit39)
    a("sprzedaż po 5 latach", "ulga_mieszkaniowa_5_lat", ["Mieszkanie kupione w {2} za {1} sprzedaję w 2027 za {0}. Czy zapłacę podatek od sprzedaży?", "Kupno w {2} za {1}, sprzedaż mieszkania w 2027 za {0}. Minęło 5 lat, jaki podatek?"],
      [(500000 + 30000 * k, 250000 + 10000 * k, 2012 + k) for k in range(10)], lambda c, z, r: {"cena_sprzedazy": c, "cena_zakupu": z, "rok_zakupu": r}, "podatek_bez_ulgi", lambda c, z, r: 0)
    a("strata z giełdy", "strata_gieldowa_5_lat_pl", ["Straciłem na giełdzie {0}, rok później zarobiłem {1}. O ile mniej podatku dzięki stracie?", "Strata z akcji {0}, w kolejnym roku zysk {1}. Ile zaoszczędzę na odliczeniu straty?"],
      [(20000, 25000), (8000, 5000), (50000, 60000), (12000, 12000), (3000, 40000), (100000, 30000), (15500, 9000), (7000, 7100), (30000, 90000), (64000, 64000)], lambda s, z: {"strata": s, "zyski_w_kolejnych_latach": [z]}, "mniej_podatku", lambda s, z: W.zlote(W.pr(z, 19)) - W.zlote(W.pr(z - min(s, z), 19)))
    a("dywidenda z USA", "dywidenda_zagraniczna_wht_pl", ["Dostałem {0} dolarów dywidendy z USA po kursie {1} zł, pobrali {2}% podatku, umowa mówi 15%. Ile dopłacę w Polsce?", "Dywidenda z Ameryki: {0} USD, kurs {1} zł, u źródła zabrali {2}%, stawka z umowy 15%. Jaka dopłata w PIT-38?"],
      [(200, 4, 15), (1000, 3.65, 15), (500, 3.8, 30), (2500, 3.7, 30), (120, 4.1, 15), (10000, 3.6, 15), (750, 3.9, 30), (3300, 4.05, 15), (90, 3.75, 30), (6400, 3.62, 15)],
      lambda b, k, p: {"brutto": b, "kurs": k, "stawka_pobrana_pct": p, "stawka_upo_pct": 15}, "razem.doplata", lambda b, k, p: b * k * 0.04)
    a("zerwanie IKE", "wyplata_przed_czasem_ike_ikze_ppk", ["Na IKE mam {0}, z czego wpłaciłem {1}. Ile dostanę, jeśli wypłacę przed 60?", "Chcę zlikwidować IKE warte {0} (moje wpłaty {1}) przed czasem. Ile zostanie na rękę?"],
      [(50000, 30000), (120000, 80000), (15000, 14000), (200000, 90000), (30000, 32000), (75000, 60000), (41000, 25000), (98000, 97000), (260000, 130000), (8000, 5000)], lambda w, x: {"ike_wartosc": w, "ike_wplaty": x}, "konta.ike.na_reke", lambda w, x: W.zwrot_ike(ROK, w, x)["na_reke"])
    a("zerwanie IKZE", "wyplata_przed_czasem_ike_ikze_ppk", ["Mam {0} na IKZE i {1} dochodu do PIT w roku. Ile dostanę na rękę, jeśli wypłacę przed czasem?", "Wypłata z IKZE przed 65: konto {0}, mój dochód {1} rocznie. Ile zostanie po podatku?"],
      [(20000, 60000), (50000, 100000), (40000, 119000), (12000, 150000), (80000, 90000), (35000, 45000), (60000, 200000), (9000, 31000), (100000, 70000), (25000, 110000)], lambda w, d: {"ikze_wartosc": w, "dochod_do_pit_rok": d}, "konta.ikze.na_reke", lambda w, d: W.zwrot_ikze(ROK, w, d)["na_reke"])
    a("wypłata z PPK przed 60", "wyplata_przed_czasem_ike_ikze_ppk", ["W PPK mam {0} z moich wpłat ({1} wpłaciłem) i {2} od firmy (firma wpłaciła {3}). Ile na rękę przy wypłacie z PPK przed czasem?", "Chcę wyjąć PPK przed 60: moja część {0}, wpłaty {1}, część firmy {2}, wpłaty firmy {3}. Ile dostanę?"],
      [(10000, 8000, 7500, 6000), (5000, 4600, 3750, 3400), (22000, 15000, 16500, 11000), (3000, 3100, 2250, 2300), (40000, 25000, 30000, 18000), (8800, 7000, 6600, 5200), (15000, 12500, 11000, 9400), (1200, 1100, 900, 825), (60000, 39000, 45000, 29000), (12750, 10100, 9500, 7600)],
      lambda p, pw, f, fw: {"ppk_twoja_czesc": p, "ppk_twoje_wplaty": pw, "ppk_czesc_firmy": f, "ppk_wplaty_firmy": fw}, "konta.ppk.na_reke", lambda p, pw, f, fw: W.ppk_zwrot(ROK, p, pw, f, fw)["na_reke"])
    a("prawdziwy koszt rat", "rrso_raty_pl", ["Telefon za {0} w {2} ratach po {1}. Jakie jest RRSO?", "Sklep daje raty: {0}, {2} rat po {1}. Ile to naprawdę procent, RRSO?"],
      [(3000, 330, 10), (5000, 460, 12), (2400, 240, 10), (12000, 600, 24), (8000, 300, 36), (1500, 160, 10), (6000, 550, 12), (4000, 370, 12), (10000, 520, 24), (7200, 250, 36)], lambda k, x, n: {"kwota": k, "rata": x, "liczba_rat": n}, "rrso_proc", rrso, 0.01)
    a("zakup w godzinach pracy", "koszt_godziny_zycia", ["Zarabiam {0} na rękę. Ile godzin pracy kosztuje mnie rzecz za {1}?", "Ile godzin muszę pracować na zakup za {1}, mając {0} na rękę?"],
      [(5000, 1200), (6000, 4000), (7200, 6500), (8500, 300), (4200, 999), (10000, 15000), (5600, 2800), (12000, 24000), (6300, 450), (9100, 3700)], lambda n, c: {"netto": n, "koszt_zakupu": c}, "zakup_godzin", lambda n, c: c * 2080 / 12 / n)
    a("renta wdowia", "renta_wdowia_2027", ["Mam {0} brutto emerytury, a renta rodzinna po mężu to {1}. Ile dostanę z rentą wdowią w 2027?", "Renta wdowia: moja emerytura {0}, renta rodzinna {1} brutto. Ile razem miesięcznie?"],
      [(3000, 3400), (2500, 4000), (4200, 3100), (1978.49, 2600), (5000, 5200), (2200, 2100), (3600, 3600), (6000, 2500), (2800, 4700), (4000, 4400)], lambda e, f: {"wlasna_emerytura": e, "renta_rodzinna": f}, "brutto_mies", lambda e, f: min(max(e + 0.25 * f, f + 0.25 * e), max(3 * 1978.49, e, f)))
    a("miesiąc limitu 30-krotności", "limit_30_krotnosci_miesiace", ["Mam {0} brutto miesięcznie. W którym miesiącu przekroczę limit 30-krotności?", "Od którego miesiąca przestanę płacić składki emerytalne przy {0} brutto?"],
      [(b,) for b in (25500, 27000, 28000, 30500, 33000, 37000, 43500, 52000, 61000, 76000)], lambda b: {"brutto_mies": b}, "miesiac_przekroczenia", lambda b: MIES[next(m for m in range(1, 13) if m * b > 300990) - 1], None)
    # ---------------- od 301: zasiłki, leasing, obligacje rodzinne
    a("przerwa w pracy", "przerwa_w_pracy_pl", ["Zarabiam {0} brutto i chcę {1} miesięcy przerwy w pracy. Wydaję {2} miesięcznie. Ile muszę odłożyć?", "Sabbatical na {1} miesięcy, wydatki {2}, pensja {0} brutto. Ile pieniędzy potrzebuję?"],
      [(8000, 3, 4500), (10000, 6, 5000), (15000, 12, 6000), (7000, 2, 3800), (9500, 4, 5200), (20000, 9, 8000), (6500, 5, 4100), (12000, 7, 5600), (18000, 10, 7300), (11000, 8, 4900)], lambda b, m, w: {"brutto_mies": b, "miesiecy": m, "wydatki_mies": w}, "potrzebujesz_na_przerwe", lambda b, m, w: m * (w + NFZ))
    a("co najpierw", "kolejnosc_krokow_2027", ["Zostaje mi {0} miesięcznie, wydaję {1}, mam {2} gotówki i {3} długu na karcie na {4}%. Co najpierw zrobić z pieniędzmi?", "Od czego zacząć: {0} nadwyżki, {1} wydatków, {2} odłożone, dług {3} na {4}%?"],
      [(1500, 4000, 2000, 6000, 18), (3000, 5000, 15000, 10000, 14.5), (800, 3500, 0, 4000, 20), (5000, 6000, 18000, 8000, 12), (2000, 4500, 5000, 30000, 14), (10000, 7000, 21000, 5000, 16), (2500, 4200, 12600, 3000, 14.5), (1200, 3000, 1000, 2500, 19), (4000, 5500, 9000, 12000, 11), (15000, 8000, 10000, 20000, 13)],
      lambda m, w, g, d, p: {"wolne_mies": m, "wydatki_mies": w, "gotowka": g, "drogi_dlug": d, "drogi_dlug_proc": p}, "zysk_w_roku_razem", kroki_zysk)
    a("czy mnie stać", "cfo_czy_stac_mnie", ["Czy stać mnie na rzecz za {0}? Mam {1} oszczędności, zarabiam {2} na rękę, wydaję {3}.", "Chcę kupić coś za {0}. Gotówka {1}, pensja {2} na rękę, wydatki {3}. Stać mnie?"],
      [(30000, 25000, 8000, 5000), (4000, 20000, 6000, 4500), (80000, 50000, 12000, 7000), (2500, 9000, 5200, 4000), (15000, 15000, 7000, 5000), (120000, 60000, 15000, 9000), (6000, 12000, 6500, 5100), (45000, 100000, 9000, 6000), (9000, 3000, 5800, 5000), (20000, 32000, 10000, 8000)],
      lambda c, g, d, w: {"cena": c, "gotowka": g, "dochod_na_reke_mies": d, "wydatki_mies": w}, "brakuje", lambda c, g, d, w: max(c - max(g - 3 * w, 0), 0))
    a("wolny piątek", "cztery_piate_etatu_pl", ["Mam {0} brutto. Ile mniej na rękę miesięcznie przy 4/5 etatu?", "Chcę wolne piątki, pensja {0} brutto. Ile stracę na rękę?"], [(b,) for b in B10], lambda b: {"pensja_brutto": b}, "roznica_netto_mies", lambda b: (W.etat_rok(ROK, b)["netto"] - W.etat_rok(ROK, b * W.F(4, 5))["netto"]) / 12)
    a("koszt pracodawcy", "anatomia_pensji_klin_pl", ["Ile kosztuje firmę pracownik z pensją {0} brutto przez cały rok?", "Zarabiam {0} brutto. Ile naprawdę płaci za mnie pracodawca w roku?"], [(b,) for b in B10], lambda b: {"brutto_mies": b}, "rok.koszt_firmy", lambda b: W.etat_rok(ROK, b)["koszt_firmy"])
    a("projekt kwoty wolnej 60 tys.", "symulator_ustawy_pl", ["Ile zyskam rocznie, jeśli kwota wolna wzrośnie do 60 tys.? Mam {0} brutto.", "Projekt: kwota wolna 60 000 zł. Co by mi dał przy pensji {0} brutto?"], [(b,) for b in B10], lambda b: {"brutto_mies": b}, "porownanie.0.roznica_rok", pit_60k)
    a("obligacje TOS", "porownaj_obligacje_skarbowe", ["Które obligacje skarbowe kupić na 3 lata za {0}? Ile dostanę z trzyletnich TOS?", "Mam {0} na 3 lata, które obligacje skarbowe wybrać i ile da TOS?"],
      [(x,) for x in (1000, 2500, 5000, 10000, 15000, 20000, 33000, 50000, 75000, 100000)], lambda x: {"kwota": x, "horyzont_lata": 3}, "TOS", lambda x: W.obligacje_na_reke("TOS", x // 100, [4.4] * 3, do_konca=True)["na_reke"])
    a("kapitał na wypłaty", "policz_emeryture_swr_pln", ["Ile kapitału potrzebuję, żeby wypłacać {0} miesięcznie przy regule 4%?", "Chcę żyć z portfela za {0} na miesiąc. Ile muszę mieć według reguły 4%?"], [(x,) for x in (1000, 2500, 3000, 4200, 5000, 6500, 8000, 10000, 12500, 20000)], lambda x: {"wyplata_netto_mies": x}, "kapital_potrzebny", lambda x: 300 * x)
    a("spłata dwóch długów", "kula_sniezna_vs_lawina", ["Mam dwa długi: {0} na {1}% z ratą {2} i {3} na {4}% z ratą {5}. Dorzucam {6} miesięcznie. Ile odsetek, gdy najpierw spłacę droższy?", "Spłata długów: pierwszy {0}, {1}%, rata {2}; drugi {3}, {4}%, rata {5}; dopłata {6}. Kula śnieżna czy lawina?"],
      [(5000, 20, 300, 9000, 10, 300, 400), (3000, 14.5, 150, 12000, 9, 350, 500), (8000, 18, 400, 2000, 12, 100, 200), (15000, 11, 500, 6000, 14.5, 250, 750), (4000, 14.5, 200, 4000, 8, 200, 300), (20000, 13, 700, 7000, 14, 300, 1000), (2500, 20, 125, 18000, 10, 450, 350), (10000, 14.5, 400, 30000, 9.5, 800, 600), (6000, 16, 250, 5000, 11, 220, 150), (1200, 14.5, 100, 3600, 12, 150, 250)],
      lambda s, p, x, t, q, y, d: {"dlugi": [{"nazwa": "a", "saldo": s, "oprocentowanie": p, "rata": x}, {"nazwa": "b", "saldo": t, "oprocentowanie": q, "rata": y}], "doplata_mies": d}, "lawina.odsetki", lambda s, p, x, t, q, y, d: lawina([(s, p, x), (t, q, y)], d))
    a("koszt PPK na wypłacie", "policz_ppk_zostac_czy_wypisac", ["O ile niższą wypłatę dostanę przez PPK przy pensji {0} brutto? Zostać czy się wypisać?", "PPK przy {0} brutto: ile mi zabierze co miesiąc i czy opłaca się zostać?"], [(b,) for b in B10], lambda b: {"pensja_brutto": b}, "miesiecznie.koszt_netto_pracownika", lambda b: W.ppk_miesiac(ROK, b)["nizsza_wyplata"])
    a("odkładanie na cel", "cel_oszczedzania_pl", ["Ile odkładać miesięcznie, żeby za {1} lat mieć {0} na IKE?", "Chcę uzbierać {0} w {1} lat na IKE. Jaka wpłata co miesiąc?"], [(100000, 5), (50000, 3), (200000, 10), (300000, 15), (80000, 4), (500000, 20), (20000, 2), (1000000, 25), (150000, 8), (60000, 6)], lambda c, n: {"cel": c, "lata": n, "konto": "ike"}, "wplata_mies", cel_ike)
    a("ZUS nowej firmy", "zus_jdg_etapy_2027", ["Zakładam firmę. Ile razem składek ZUS zapłacę przez pierwsze {0} miesięcy z ulgą na start?", "Nowa działalność, ulga na start i preferencyjny ZUS: ile składek przez {0} miesięcy?"],
      [(m,) for m in (3, 6, 7, 9, 12, 15, 18, 21, 24, 30)], lambda m: {"miesiecy": m}, "razem", lambda m: max(m - 6, 0) * W.zus_firma(ROK, "preferencyjny")["razem"])
    a("czekanie z inwestowaniem", "koszt_czekania_start_pl", ["Mam {0} lat i odkładanie {1} miesięcznie zacznę za {2} lat. Ile będę musiał wtedy wpłacać, żeby w wieku 60 lat mieć tyle samo?", "Wiek {0}, wpłata {1}, zwlekam {2} lat z inwestowaniem. O ile wyższa wpłata do 60?"],
      [(30, 1000, 5), (25, 500, 10), (40, 1500, 3), (35, 800, 7), (28, 1200, 2), (45, 2000, 5), (22, 300, 8), (38, 600, 4), (50, 2500, 1), (33, 1100, 9)], lambda w, x, z: {"wiek": w, "wplata_miesieczna": x, "zwloka_lat": z}, "potrzebna_wplata", lambda w, x, z: x * (1.0538 ** (60 - w) - 1) / (1.0538 ** (60 - w - z) - 1))
    a("ulga na powrót", "ulga_na_powrot", ["Wracam z zagranicy na etat za {0} brutto. Ile da mi rocznie ulga na powrót?", "Po latach w Anglii wracam do Polski, pensja {0} brutto. Ile zyskam na uldze na powrót w roku?"], [(b,) for b in B10], lambda b: {"kwota_mies": b}, "zysk_rocznie", lambda b: W.pit_zero(ROK, b, "powrot")["zysk"], 2)
    a("RSU w drugim progu", "policz_rsu_espp", ["Dostałem {0} akcji RSU po {1} dolarów, kurs {2} zł, jestem w drugim progu 32%. Ile PIT przy otrzymaniu?", "RSU: {0} sztuk, cena {1} USD, kurs NBP {2} zł, stawka 32%. Jaki podatek od akcji?"],
      [(50, 100, 4), (10, 250, 3.65), (120, 42, 3.8), (33, 180, 3.7), (200, 15, 4.1), (75, 96, 3.6), (8, 900, 3.9), (400, 22, 4.05), (15, 310, 3.75), (64, 125, 3.62)], lambda n, c, k: {"liczba_akcji": n, "cena_akcji": c, "kurs_nbp": k, "stawka_pit": "32"}, "pit_przy_otrzymaniu", lambda n, c, k: n * c * k * 0.32)
    a("opłata funduszu 2%", "oplata_tfi_vs_etf_i_acc_dist_pl", ["Wpłacam 1000 zł miesięcznie. Ile zabierze mi opłata {1}% w funduszu przez {0} lat?", "Opłata {1}% rocznie przez {0} lat przy 1000 zł miesięcznie: ile stracę na funduszu?"],
      [(10, 2), (20, 2), (30, 2), (15, 1.5), (25, 1.8), (12, 1), (18, 2.2), (8, 2.5), (35, 1.2), (5, 3)], lambda n, o: {"lata": [n], "oplata_funduszu_pct": o}, "OPLATA", lambda n, o: rosnie(n, 0) - rosnie(n, o / 100))
    a("kiedy przestać dopłacać", "coast_fire_pl", ["Mam {0} lat i wydaję {1} miesięcznie. Ile muszę mieć dziś, żeby już nic nie dopłacać do 65?", "Wiek {0}, wydatki {1}. Przy jakiej kwocie mogę przestać wpłacać i czekać do emerytury w wieku 65 lat?"],
      [(30, 4000), (35, 5000), (40, 6000), (45, 4500), (28, 7000), (50, 5500), (33, 3800), (38, 8000), (55, 5000), (25, 6500)], lambda w, x: {"wiek": w, "wydatki_mies": x, "wiek_docelowy": 65}, "coast_dzis", lambda w, x: 300 * x / 1.04 ** (65 - w))
    a("oszczędności po 60 z IKE", "wczesniejsza_emerytura_45_95_pl", ["Mam {0} lat i {1} na IKE, nie pracuję i wydaję {2} miesięcznie. ZUS dostaję już teraz: {3}. Do jakiego wieku starczy pieniędzy, jeśli zysk {4}% to dokładnie inflacja {4}%?", "Koniec pracy w wieku {0}: IKE {1}, wydatki {2}, emerytura z ZUS {3}. Na ile starczy oszczędności przy zysku {4}% i inflacji {4}%?"],
      [(62, 300000, 5000, 3000, 3), (65, 200000, 4500, 2800, 2.5), (60, 500000, 6000, 2500, 3), (66, 150000, 4000, 3100, 4), (63, 420000, 7000, 3500, 2.5), (61, 90000, 3500, 2000, 3), (67, 260000, 5200, 4000, 3), (64, 610000, 8000, 3000, 2), (68, 100000, 3900, 3000, 3), (60, 350000, 5500, 2200, 4)],
      lambda w, k, x, z, p: {"wiek": w, "wiek_odejscia": w, "ike": k, "wydatki_mies": x, "zus_na_reke_mies": z, "wiek_zus": w, "stopa_zwrotu": p, "inflacja": p}, "pieniadze_koncza_sie_w_wieku", lambda w, k, x, z, p: w + k // (12 * (x - z)), 0)
    a("sprzedaż akcji", "pit38_fifo_pl", ["Kupiłem w styczniu {0} akcji po {1} zł, w maju sprzedałem {2} po {3} zł. Ile podatku w PIT-38?", "PIT-38: kupno {0} akcji po {1} zł, sprzedaż {2} akcji po {3} zł w tym samym roku. Jaki podatek?"],
      [(10, 100, 5, 150), (200, 42, 200, 51), (30, 310, 12, 288), (1000, 7.5, 600, 9.25), (55, 80, 55, 140), (8, 1200, 3, 1510), (400, 23, 150, 31), (75, 66, 70, 65), (120, 15, 100, 44), (20, 505, 20, 620)],
      lambda n, c, m, d: {"transakcje": [{"data": "2026-01-10", "typ": "kupno", "ilosc": n, "cena": c}, {"data": "2026-05-12", "typ": "sprzedaz", "ilosc": m, "cena": d}]}, "PIT38", lambda n, c, m, d: W.zlote(W.pr(W.zlote(max(m * (d - c), 0)), 19)))
    a("firma czy spółka", "jdg_vs_spolka_2027", ["Mam {0} przychodu rocznie i na życie biorę {1} miesięcznie. Spółka z o.o. czy działalność? Ile zostanie na ryczałcie?", "Działalność czy spółka z o.o. przy przychodzie {0} i {1} na życie miesięcznie?"],
      [(200000, 8000), (300000, 10000), (400000, 9000), (500000, 12000), (600000, 10000), (750000, 15000), (900000, 14000), (240000, 7000), (1200000, 20000), (350000, 11000)], lambda p, z: {"przychod_rok": p, "na_zycie_mies": z}, "warianty.ryczalt.zostaje_razem", lambda p, z: W.firma_rok(ROK, "ryczalt", p)["netto"])
    a("zasiłek macierzyński", "zasilek_macierzynski_2027_pl", ["Zarabiam {0} brutto, mąż {1}. Ile zasiłku dostaniemy razem na macierzyńskim i rodzicielskim?", "Ile wyniesie zasiłek macierzyński i rodzicielski przy pensji {0} brutto, gdy tata zarabia {1} i weźmie swoje 9 tygodni?"],
      [(5000, 7000), (6500, 6500), (8000, 12000), (4950, 5500), (10000, 9000), (12500, 8000), (7300, 15000), (15000, 6000), (9100, 9900), (5800, 20000)], lambda m, t: {"brutto_mies": m, "brutto_taty_mies": t}, "razem_brutto",
      lambda m, t: W.F(8629, 10000) * W.F(7, 30) * (m * W.F(815, 1000) * 52 + t * (W.F(7, 10) * 9 + 2)))
    a("auto w leasingu ponad limit", "policz_leasing_co2_2027", ["Leasing auta za {0} netto, silnik benzynowy, używam też prywatnie. Jaka część kosztów przepadnie przez limit?", "Auto na firmę za {0} bez VAT, spalinowe. Ile nie wejdzie w koszty przez limit 100 tys.?"],
      [(x,) for x in (80000, 95000, 110000, 135000, 150000, 185000, 210000, 260000, 320000, 400000)], lambda x: {"cena_netto": x}, "poza_kosztami", lambda x: max(x * W.F(1115, 1000) - 100000, 0))
    a("obligacje rodzinne ROD", "porownaj_obligacje_skarbowe", ["Mam {0} z 800+ na 12 lat. Które obligacje skarbowe kupić, ile dadzą rodzinne ROD na zwykłym koncie?", "Obligacje skarbowe ROD czy EDO na 12 lat za {0}? Ile dostanę z ROD po podatku?"],
      [(x,) for x in (800, 2400, 4800, 9600, 10000, 14400, 20000, 28800, 50000, 96000)], lambda x: {"kwota": x, "horyzont_lata": 12}, "ROD", lambda x: rod_na_reke(x // 100))
    a("luka do emerytury na konta", "plan_wplat_na_emeryture_pl", ["Mam {0} lat i na emeryturze zabraknie mi {1} miesięcznie. Ile wpłacać co miesiąc na IKZE, IKE i OKI?", "Wiek {0}, brakuje do emerytury {1}. Jak rozłożyć wpłaty na IKZE i IKE?"],
      [(30, 500), (35, 1000), (40, 800), (45, 600), (50, 400)], lambda w, x: {"wiek": w, "brakuje_mies": x}, "z_kieszeni_mies", na_konta)
    a("stała czy zmienna", "stala_czy_zmienna_stopa_pl", ["Kredyt {0} na {1} lat: stała stopa {2}% czy zmienna {3}%? Ile taniej przez 5 lat, jeśli stopy się nie zmienią?", "Biorę {0} na {1} lat, oprocentowanie stałe {2}% albo zmienne {3}%. Jaka różnica w odsetkach?"],
      [(400000, 25, 6.4, 7.1), (300000, 20, 6, 6.8), (550000, 30, 7.2, 6.9), (250000, 15, 5.9, 7), (720000, 35, 6.3, 7.4)], lambda k, n, s, z: {"kwota": k, "lata": n, "oprocentowanie_stale": s, "oprocentowanie_zmienne": z}, "roznica_odsetek", lambda k, n, s, z: abs(odsetki_5(k, n, s) - odsetki_5(k, n, z)))
    a("prowizja z minimum", "cenniki_etf_prowizja_pl", ["Wpłacam {0} miesięcznie przez {1} lat. Ile zabierze minimalna prowizja przy zakupie ETF-a, gdy najmniej to 19 zł?", "Małe wpłaty po {0} przez {1} lat, prowizja minimalna 19 zł za zakup ETF. Ile opłat razem?"],
      [(200, 20), (500, 10), (1000, 15), (300, 5), (8000, 12)], lambda x, n: {"wplata_mies": x, "lata": n}, "CENNIK_C", lambda x, n: 12 * n * (max(W.F(29, 10000) * x, 19) + W.F(x, 1000)))
    a("pieniądze na termin", "gdzie_trzymac_pieniadze_horyzont_pl", ["Gdzie trzymać pieniądze, {1}, które będą potrzebne za {0} lat?", "Mam {1} i wydam to za {0} lat. Gdzie trzymać takie pieniądze?"],
      [(1, 20000), (3, 60000), (4, 15000), (8, 100000), (25, 50000)], lambda n, x: {"za_ile_lat": n, "kwota": x}, "termin", lambda n, x: "do_roku" if n == 1 else "2_do_4_lat" if n < 5 else "5_do_10_lat" if n <= 10 else "ponad_10_lat", None)
    return r


def odsetki_5(k, lat, proc):
    """odsetki z pierwszych 60 rat równych: suma rat minus spadek długu, ze wzoru na wartość pozostałych rat"""
    q, n = 1 + proc / 1200, 12 * lat
    rata = k * (q - 1) / (1 - q ** -n)
    return 60 * rata - (k - rata * (1 - q ** (60 - n)) / (q - 1))


def na_konta(wiek, brak):
    """kapitał na wypłaty do 95 lat (2% rocznie), potem wpłaty z zyskiem 4%: IKZE do limitu (10% przy wypłacie, 12% zwrotu), reszta na IKE"""
    kapital = sum(brak / 1.02 ** (m / 12) for m in range(12 * 30))
    urosnie = sum(1.04 ** (m / 12) for m in range(1, 12 * (65 - wiek) + 1))
    ikze = min(12039.60 / 12, kapital / (0.9 * urosnie))
    reszta = kapital - 0.9 * ikze * urosnie
    assert reszta / urosnie <= 30099 / 12
    return 0.88 * ikze + reszta / urosnie


def _gr(x):
    return W.F(int(x * 100 + W.F(1, 2)), 100)


def rod_na_reke(sztuk):
    """list emisyjny ROD z grudnia 2026: 5,60% w pierwszym roku, potem inflacja (tu 3%) + 2,50%, 12 lat, kapitalizacja co rok"""
    w = _gr(W.F(100) * W.F(1056, 1000) * W.F(1055, 1000) ** 11)
    return sztuk * w - _gr(sztuk * (w - 100) * W.F(19, 100))      # podatek od całej wypłaty, do grosza


def wynik_z(w, gdzie):
    if gdzie == "TOS":
        return next(x["zwykle_konto_po_Belce"] for x in w["ranking_zwykle_konto"] if x["kod"] == "TOS")
    if gdzie == "CENNIK_C":
        return next(x["co_miesiac"]["oplaty"] for x in w["cenniki"] if x["id"] == "c")
    if gdzie == "ROD":
        return next(x["zwykle_konto_po_Belce"] for x in w["ranking_zwykle_konto"] if x["kod"] == "ROD")
    if gdzie == "PIT38":
        return w["podatek_zl"]
    if gdzie == "OPLATA":
        return next(iter(w["oplaty"].values()))["fundusz_zabiera"]
    return droga(w, gdzie)


def przypadki(ile: int = 550) -> list[dict]:
    out = []
    for nazwa, narz, pytania, zestawy, argumenty, gdzie, wynik, tol in rodziny():
        for i, z in enumerate(zestawy):
            wzor, tekst = pytania[i % len(pytania)], []
            for k, x in enumerate(z):
                przed_zl = f"{{{k}}}%" in wzor or f"{{{k}}} {'lat'}" in wzor or re.search(rf"\{{{k}\}} (rat|miesi|dolar|USD|akcji|sztuk|zł)|(kupion[ey]|zakup|Kupno|mieszkanie|Koniec pracy) w (wieku )?\{{{k}\}}|Wiek \{{{k}\}}|za \{{{k}\}} lat|sprzed \{{{k}\}}|sprzedałem \{{{k}\}}", wzor)
                tekst.append(f"{x:g}".replace(".", ",") if przed_zl else kw(x, i))
            out.append({"nr": len(out) + 1, "sytuacja": nazwa, "narzedzie": narz, "pytanie": wzor.format(*tekst), "argumenty": argumenty(*z), "gdzie": gdzie, "wynik": wynik(*z), "tolerancja": tol})
    return out[:ile]
