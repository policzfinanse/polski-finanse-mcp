"""Kopia `scripts/zloty_zbior.py` z pakietu reguł (zlecenie 721): wzory i kwoty przepisane z ustaw, bez importu z serwera. Tylko do testów."""
from __future__ import annotations

from fractions import Fraction as F
from math import ceil, floor


u = lambda x: x if isinstance(x, F) else F(str(x))
zlote = lambda x: F(max(floor(u(x) + F(1, 2)), 0))  # art. 63 § 1 Ordynacji
grosze = lambda x: F(floor(u(x) * 100 + F(1, 2)), 100)
grosze_w_gore = lambda x: F(ceil(u(x) * 100), 100)  # art. 63 § 1a Ordynacji
pr = lambda x, p: u(x) * u(p) / 100

# --- kwoty przepisane z aktów
PLACA = {2022: {1: 3010}, 2023: {1: 3490, 7: 3600}, 2024: {1: 4242, 7: 4300}, 2025: {1: 4666}, 2026: {1: 4806}, 2027: {1: 4950}}
AKT_PLACY = {2022: "Dz.U. 2021 poz. 1690", 2023: "Dz.U. 2022 poz. 1952", 2024: "Dz.U. 2023 poz. 1893", 2025: "Dz.U. 2024 poz. 1362", 2026: "Dz.U. 2025 poz. 1242", 2027: "Dz.U. 2026 poz. 1213"}
PROGNOZA = {2022: 5922, 2023: 6935, 2024: 7824, 2025: 8673, 2026: 9420, 2027: 10033}
AKT_PROGNOZY = {2022: "M.P. 2021 poz. 1056", 2023: "M.P. 2022 poz. 1014", 2024: "M.P. 2023 poz. 1342", 2025: "M.P. 2024 poz. 1051", 2026: "M.P. 2025 poz. 1206", 2027: "M.P. 2026 poz. 1098"}
SREDNIA_IV = {2023: "6965.94", 2024: "7767.85", 2025: "8549.18", 2026: "9228.64", 2027: "9782.77"}
AKT_SREDNIEJ = {2023: "M.P. 2023 poz. 130", 2024: "M.P. 2024 poz. 82", 2025: "M.P. 2025 poz. 84", 2026: "M.P. 2026 poz. 117", 2027: "szacunek, GUS ogłosi kwotę w styczniu 2027 r."}
IKE = {2025: 26019, 2026: 28260, 2027: 30099}
AKT_IKE = {2025: "M.P. 2024 poz. 1053", 2026: "M.P. 2025 poz. 1202", 2027: "M.P. 2026 poz. 1081"}
IKZE = {2025: ("10407.60", "15611.40"), 2026: ("11304", "16956"), 2027: ("12039.60", "18059.40")}
AKT_IKZE = {2025: "M.P. 2024 poz. 1055", 2026: "M.P. 2025 poz. 1156", 2027: "M.P. 2026 poz. 1062"}
PIT, ORD, SUS, NFZ, RYC, PPK, OKI, KH = "Dz.U. 2026 poz. 592", "Dz.U. 2026 poz. 622", "Dz.U. 2026 poz. 1474", "Dz.U. 2025 poz. 1461", "Dz.U. 2025 poz. 843", "Dz.U. 2026 poz. 192", "Dz.U. 2026 poz. 1098", "Dz.U. 2025 poz. 720"
WOLNE = 85528

z_miesiaca = lambda t, m: [k for od, k in sorted(t.items()) if od <= m][-1]


def limit_zdrowotnej(rok):
    """art. 30c ust. 2 pkt 2 i ust. 2b: 8700 zł za 2022 r., potem co rok razy wzrost limitu 30-krotności, do pełnych 100 zł w górę"""
    x = F(8700)
    for r in range(2023, rok + 1):
        x = F(ceil(x * PROGNOZA[r] / PROGNOZA[r - 1] / 100) * 100)
    return x


# --- PIT
def skala(podstawa):
    p = u(podstawa)
    return max(pr(p, 12) - 3600, F(0)) if p <= 120000 else 10800 + pr(p - 120000, 32)


pit = lambda dochod: zlote(skala(zlote(dochod)))


def pit_skala(rok, dochod):
    return {"podstawa": zlote(dochod), "podatek": pit(dochod)}


def pit_malzonkowie(rok, dochod_a, dochod_b):
    o, w = pit(dochod_a) + pit(dochod_b), zlote(2 * skala(zlote((u(dochod_a) + u(dochod_b)) / 2)))
    return {"osobno": o, "wspolnie": w, "zysk": o - w}


def pit_rodzic(rok, dochod):
    w = zlote(2 * skala(zlote(u(dochod) / 2)))
    return {"podatek": w, "zysk": pit(dochod) - w}


def danina_solidarnosciowa(rok, dochod):
    p = zlote(u(dochod) - 1000000)
    return {"podstawa": p, "danina": zlote(pr(p, 4))}


def ulga_na_dzieci(rok, dzieci, podatek, skladki, dochod=0, z_malzonkiem=True):
    wolno = dzieci >= 2 or u(dochod) <= (112000 if z_malzonkiem else 56000)
    ulga = {1: u("1112.04"), 2: u("2224.08"), 3: u("4224.12")}.get(dzieci, u("4224.12") + 2700 * (dzieci - 3)) if wolno else F(0)
    z_podatku = min(ulga, u(podatek))
    zwrot = min(ulga - z_podatku, u(skladki))
    return {"ulga": ulga, "od_podatku": z_podatku, "zwrot": zwrot, "przepada": ulga - z_podatku - zwrot}


def skladki_etat(rok, brutto):
    b = u(brutto)
    return pr(min(b, F(30 * PROGNOZA[rok])), "11.26") + pr(b, "2.45")


def pit_zero(rok, brutto_mies, ulga="mlodzi"):
    rocznie = 12 * u(brutto_mies)
    bez = pit(rocznie - skladki_etat(rok, rocznie) - 3000)
    ponad = max(rocznie - WOLNE, F(0))
    skl = skladki_etat(rok, rocznie) - skladki_etat(rok, min(rocznie, F(WOLNE)))
    z = pit(ponad - skl - min(F(3000), ponad))
    return {"pit_bez_ulgi": bez, "pit_z_ulga": z, "zysk": bez - z}


def koszty_autorskie(rok, przychod, spoleczne=0, bez_pit=0):
    p, limit = (u(przychod) - u(spoleczne)) / 2, max(120000 - u(bez_pit), F(0))
    return {"koszty": grosze(min(p, limit)), "limit": limit, "ponad_limit": grosze(max(p - limit, F(0)))}


def etat_rok(rok, brutto_mies, premia=0):
    b = 12 * u(brutto_mies) + u(premia)
    baza = min(b, F(30 * PROGNOZA[rok]))
    er, ch = pr(baza, "11.26"), pr(b, "2.45")
    zdr, podatek = pr(b - er - ch, 9), pit(b - er - ch - 3000)
    return {"brutto": grosze(b), "emerytalna_rentowa": grosze(er), "chorobowa": grosze(ch), "zdrowotna": grosze(zdr), "pit": podatek, "netto": grosze(b - er - ch - zdr - podatek),
            "koszt_firmy": grosze(b + pr(baza, "16.26") + pr(b, "1.67") + pr(b, "2.45") + pr(b, "0.10"))}


# --- firma
def zus_firma(rok, wariant="duzy", miesiac=1, chorobowa=True, sredni_dochod=0):
    minimalna = u(z_miesiaca(PLACA[rok], miesiac))
    gora, dol = pr(PROGNOZA[rok], 60), pr(PLACA[rok][1], 30)
    p = {"start": F(0), "preferencyjny": pr(minimalna, 30), "maly_plus": min(max(grosze(u(sredni_dochod) / 2), dol), gora), "duzy": gora}[wariant]
    w = {"podstawa": p, "emerytalna": grosze(pr(p, "19.52")), "rentowa": grosze(pr(p, 8)), "wypadkowa": grosze(pr(p, "1.67")), "chorobowa": grosze(pr(p, "2.45")) if chorobowa else F(0),
         "fundusz_pracy": grosze(pr(p, "2.45")) if p >= minimalna else F(0)}
    return w | {"razem": sum(w.values()) - p}


def najnizsza_zdrowotna(rok):
    """12 miesięcy roku kalendarzowego: styczeń należy do poprzedniego roku składkowego (od lutego do stycznia); rok składkowy 2025 ma 75% płacy minimalnej"""
    podstawa = lambda s: pr(PLACA[s][1], 75 if s == 2025 else 100)
    return grosze(pr(podstawa(rok - 1), 9)), grosze(pr(podstawa(rok), 9))


def zdrowotna_firma(rok, forma, kwota, miesiac=12):
    if forma == "ryczalt":
        proc = 60 if u(kwota) <= 60000 else 100 if u(kwota) <= 300000 else 180
        return {"skladka": grosze(pr(grosze(pr(SREDNIA_IV[rok], proc)), 9))}
    return {"skladka": max(grosze(pr(max(u(kwota), F(0)), 9 if forma == "skala" else "4.9")), najnizsza_zdrowotna(rok)[miesiac > 1])}


def firma_rok(rok, forma, przychod, koszty=0, zus="duzy", stawka_proc=12, chorobowa=True):
    m = [zus_firma(rok, zus, k, chorobowa) for k in range(1, 13)]
    fp = sum(x["fundusz_pracy"] for x in m)
    spol = sum(x["razem"] for x in m) - fp
    P, K = u(przychod), u(koszty)
    if forma == "ryczalt":
        zdr = 12 * zdrowotna_firma(rok, "ryczalt", P - spol)["skladka"]
        podatek = zlote(pr(zlote(P - spol - zdr / 2), stawka_proc))
    else:
        dochod = P - K - spol - fp
        styczen, reszta = najnizsza_zdrowotna(rok)
        zdr = max(grosze(pr(max(dochod, F(0)), 9 if forma == "skala" else "4.9")), styczen + 11 * reszta)
        podatek = pit(dochod) if forma == "skala" else zlote(pr(zlote(dochod - min(zdr, limit_zdrowotnej(rok))), 19))
    return {"spoleczne": spol, "fundusz_pracy": fp, "zdrowotna": zdr, "pit": podatek, "netto": P - K - spol - fp - zdr - podatek}


def pit_liniowy(rok, dochod, zdrowotna=0):
    o = min(u(zdrowotna), limit_zdrowotnej(rok))
    p = zlote(u(dochod) - o)
    return {"odliczona_zdrowotna": o, "podstawa": p, "podatek": zlote(pr(p, 19))}


# --- konta
def limity_kont(rok, firma=False):
    z = u(IKZE[rok][firma])
    return {"ike": F(IKE[rok]), "ikze": z, "razem": IKE[rok] + z}


def ulga_ikze(rok, dochod, wplata, forma="skala", firma=False):
    o = min(u(wplata), u(IKZE[rok][firma]), max(u(dochod), F(0)))
    t = pit if forma == "skala" else lambda x: zlote(pr(zlote(x), 19))
    return {"odliczenie": grosze(o), "mniej_podatku": t(u(dochod)) - t(u(dochod) - o)}


def wyplata_ikze(rok, wartosc):
    t = zlote(pr(zlote(wartosc), 10))
    return {"podatek": t, "na_reke": u(wartosc) - t}


def zwrot_ikze(rok, wartosc, inny_dochod):
    t = pit(u(inny_dochod) + u(wartosc)) - pit(inny_dochod)
    return {"wiecej_podatku": t, "na_reke": u(wartosc) - t}


def zwrot_ike(rok, wartosc, wplaty, wyplacasz=None):
    ile = u(wartosc if wyplacasz is None else wyplacasz)
    doch = max(ile * (1 - u(wplaty) / u(wartosc)), F(0))
    t = zlote(pr(zlote(grosze(doch)), 19))
    return {"dochod": grosze(doch), "podatek": t, "na_reke": ile - t}


def ppk_miesiac(rok, brutto_mies, pracownik_proc=2, firma_proc=1.5, stawka_pit_proc=12):
    ja, firma = grosze(pr(brutto_mies, pracownik_proc)), grosze(pr(brutto_mies, firma_proc))
    t = grosze(pr(firma, stawka_pit_proc))
    return {"pracownik": ja, "firma": firma, "podatek_od_wplaty_firmy": t, "nizsza_wyplata": ja + t}


def ppk_zwrot(rok, pracownik, pracownik_wplaty, firma, firma_wplaty, panstwo=0):
    zus = grosze(pr(firma, 30))
    zysk = max(u(pracownik) - u(pracownik_wplaty), F(0)) + pr(max(u(firma) - u(firma_wplaty), F(0)), 70)
    t = zlote(pr(zlote(zysk), 19))
    return {"do_zus": zus, "do_panstwa": u(panstwo), "podatek": t, "na_reke": u(pracownik) + u(firma) - zus - t}


def oki_stawka(rok, stopa_ref_proc=0):
    return {"stawka_proc": F(85, 100) if rok == 2027 else max(F(floor(pr(stopa_ref_proc, 19) * 100), 100), F(1, 10))}


def oki_podatek(rok, oszczednosci=0, inwestycje=0, bez_zwolnienia=0, stopa_ref_proc=0):
    st = oki_stawka(rok, stopa_ref_proc)["stawka_proc"]
    wolne = min(min(u(oszczednosci), F(25000)) + u(inwestycje), F(100000))
    p = zlote(u(oszczednosci) + u(inwestycje) + u(bez_zwolnienia) - wolne)
    return {"stawka_proc": st, "zwolnione": wolne, "podstawa": p, "podatek": zlote(pr(p, st))}


def oki_srednia(odcinki, dni_roku=365):
    return {"srednia": grosze(sum(n * u(w) for n, w in odcinki) / dni_roku)}


# --- obligacje, listy emisyjne serii z grudnia 2026 r.
SERIE = {"EDO": ("5.35", 2, 3), "COI": ("4.75", "1.5", 2), "TOS": ("4.4", 0, 1), "ROR": (4, 0, "0.5"), "DOR": ("4.15", "0.15", "0.7")}


def oprocentowanie_obligacji(kod, okres, wskaznik_proc=0):
    a, marza, _ = SERIE[kod]
    return {"proc": u(a) if okres == 1 or kod == "TOS" else max(u(wskaznik_proc), F(0)) + u(marza)}


def obligacje_na_reke(kod, sztuki, stopy_proc, czesc_okresu=1, do_konca=False):
    q, oplata = u(czesc_okresu), F(0) if do_konca else u(SERIE[kod][2])
    kup = F(0)
    if kod in ("EDO", "TOS"):
        w = F(100)
        for k, s in enumerate(stopy_proc, 1):
            w *= 1 + pr(s, 1) * (q if k == len(stopy_proc) else 1)
        nar = grosze(w - 100)
        oplata = min(oplata, nar)
    else:
        n = 12 if kod in ("ROR", "DOR") else 1
        for s in stopy_proc[: len(stopy_proc) - (q < 1)]:
            k = sztuki * grosze(pr(100, s) / n)
            kup += k - grosze_w_gore(pr(k, 19))
        nar = F(0) if q == 1 else grosze(pr(100, stopy_proc[-1]) / n * q)
        if len(stopy_proc) == 1 and q < 1:
            oplata = min(oplata, nar)
    zysk = sztuki * (nar - oplata)
    t = grosze_w_gore(pr(zysk, 19)) if zysk > 0 else F(0)
    return {"odsetki_sztuki": nar, "oplata_sztuki": oplata, "podatek": t, "kupony": kup, "na_reke": 100 * sztuki + zysk - t, "razem": 100 * sztuki + zysk - t + kup}


# --- najem i kredyt
def ryczalt_najmu(rok, przychod, malzonkowie=False):
    p = zlote(przychod)
    prog = 200000 if malzonkowie and rok >= 2023 else 100000
    return {"podstawa": p, "podatek": zlote(pr(p, "8.5") + pr(max(p - prog, F(0)), 4))}


def _raty(K, proc, n, raty, nm=0, nr=0, kiedy=0, tryb="okres"):
    """kolejne raty: (rata, odsetki, dług po racie)"""
    i, K = u(proc) / 1200, u(K)
    rowna = lambda s, m: s / m if i == 0 else s * i / (1 - 1 / (1 + i) ** m)
    s, R, wyn = K - (u(nr) if kiedy == 0 else 0), rowna(K, n), []
    while s > F(1, 200) and len(wyn) < n:
        ods, m = s * i, n - len(wyn)
        if tryb == "rata":
            rata = rowna(s, m) if raty == "rowne" else s / m + ods
        else:
            rata = R if raty == "rowne" else K / n + ods
        rata = min(rata, s + ods)
        s += ods - rata
        s -= min(s, u(nm) + (u(nr) if kiedy and len(wyn) + 1 == kiedy else 0))
        s = F(round(s * 10**30), 10**30)  # ułamek nie rośnie bez końca
        wyn.append((rata, ods, s))
    return wyn


def kredyt(kwota, proc, miesiecy, raty="rowne", nadplata_mies=0, nadplata_raz=0, po_miesiacu=0, tryb="okres"):
    b, h = _raty(kwota, proc, miesiecy, raty), _raty(kwota, proc, miesiecy, raty, nadplata_mies, nadplata_raz, po_miesiacu, tryb)
    a, c = sum(x[1] for x in b), sum(x[1] for x in h)
    return {"pierwsza_rata": grosze(b[0][0]), "ostatnia_rata": grosze(h[-1][0]), "odsetki_bez_nadplaty": grosze(a), "odsetki": grosze(c), "oszczednosc": grosze(a - c), "miesiecy": F(len(h)), "miesiecy_krocej": F(len(b) - len(h))}


def saldo_kredytu(kwota, proc, miesiecy, po, raty="rowne"):
    h = _raty(kwota, proc, miesiecy, raty)[:po]
    return {"saldo": grosze(h[-1][2]), "splacone_odsetki": grosze(sum(x[1] for x in h))}


def rekompensata_banku(nadplata, proc, miesiecy_od_umowy, miesiecy_do_konca=12):
    if miesiecy_od_umowy > 36:
        return {"najwyzej": F(0)}
    return {"najwyzej": grosze(min(pr(nadplata, 3), pr(nadplata, proc) * min(miesiecy_do_konca, 12) / 12))}


