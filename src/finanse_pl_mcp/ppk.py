"""PPK: zostać czy się wypisać. Ustawowa matematyka wpłat, dopłat państwa, PIT od wpłaty pracodawcy i zwrotu.

Przepisy: ustawa z 4.10.2018 o pracowniczych planach kapitałowych, tekst jednolity Dz.U. 2026 poz. 192 (PDF z
api.sejm.gov.pl otwarty 18.12.2026):
- art. 26 ust. 1: wpłata podstawowa pracodawcy 1,5% wynagrodzenia; ust. 2: dodatkowa do 2,5%; ust. 5: wpłaty
  pracodawcy nie wchodzą do podstawy składek emerytalnych i rentowych,
- art. 27 ust. 1: wpłata podstawowa uczestnika 2%; ust. 2: można obniżyć do min. 0,5%, gdy wynagrodzenie ze
  wszystkich źródeł w miesiącu ≤ 1,2 × minimalne wynagrodzenie; ust. 3: dodatkowa do 2%,
- art. 31 ust. 1: wpłata powitalna 250 zł po co najmniej 3 pełnych miesiącach uczestnictwa,
- art. 32 ust. 1–3: dopłata roczna 240 zł, gdy wpłaty uczestnika i pracodawcy w roku ≥ wpłaty podstawowe (3,5%)
  od 6 × minimalne wynagrodzenie; przy obniżonej wpłacie ≥ 25% tej kwoty,
- art. 49 ust. 1: opłata za zarządzanie najwyżej 0,5% aktywów rocznie,
- art. 99 ust. 1: po 60. r.ż. 25% jednorazowo, 75% w co najmniej 120 ratach (krócej: podatek z art. 30a ust. 1
  pkt 11b ustawy o PIT),
- art. 105 ust. 2: zwrot przed 60. r.ż.: 30% środków z wpłat pracodawcy do ZUS (jako składka emerytalna), 70% tych
  środków i 100% środków z wpłat uczestnika do ręki po podatku, wpłata powitalna i dopłaty roczne do Funduszu Pracy.
Minimalne wynagrodzenie 2027: 4 950 zł (rozporządzenie RM z 14.09.2026, Dz.U. 2026 poz. 1213).
"""
from __future__ import annotations

BELKA = 0.19
POWITALNA = 250.0
DOPLATA_ROCZNA = 240.0
MINIMALNE_2027 = 4950.0
OPLATA_MAX = 0.005

ZRODLO_USTAWA = ("Ustawa z 4.10.2018 o pracowniczych planach kapitałowych, tekst jednolity Dz.U. 2026 poz. 192 "
                 "(https://api.sejm.gov.pl/eli/acts/DU/2026/192/text.pdf), odczyt art. 26, 27, 31, 32, 49, 99, 105: "
                 "18.12.2026")
ZRODLO_MINIMALNE = ("Rozporządzenie Rady Ministrów z 14.09.2026 w sprawie minimalnego wynagrodzenia w 2027 r., "
                    "Dz.U. 2026 poz. 1213 (https://eli.gov.pl/eli/DU/2026/1213/ogl/pol): 4 950 zł; kwotę "
                    "potwierdzają wyniki wyszukiwania z 18.12.2026, tekstu rozporządzenia nie otwierałem")
ZRODLO_PIT = ("Ustawa o PIT: wpłata pracodawcy do PPK jest przychodem pracownika ze stosunku pracy i podlega PIT wg skali "
              "(art. 12 ust. 1; reguła ogólna, tekstu nie otwierałem w tym repozytorium); Belka 19% (art. 30a ust. 1)")


def miesieczna(r: float) -> float:
    return (1 + r) ** (1 / 12) - 1


def prog_doplaty(minimalne: float, obnizona: bool) -> float:
    """Art. 32 ust. 2–3: 3,5% × 6 × minimalne wynagrodzenie (przy obniżonej wpłacie 25% tej kwoty)."""
    p = 0.035 * 6 * minimalne
    return 0.25 * p if obnizona else p


def zwrot_przed_60(z_wplat_pracownika: float, z_wplat_pracodawcy: float, wplaty_pracownika: float,
                   wplaty_pracodawcy: float, z_doplat_panstwa: float = 0.0) -> dict:
    """Art. 105 ust. 2: do ręki koszyk pracownika + 70% koszyka pracodawcy, minus Belka 19% od zysku z tej części
    (zysk pracownika + 70% zysku pracodawcy); 30% koszyka pracodawcy do ZUS, dopłaty państwa do Funduszu Pracy."""
    zysk = (z_wplat_pracownika - wplaty_pracownika) + 0.7 * (z_wplat_pracodawcy - wplaty_pracodawcy)
    belka = BELKA * max(0.0, zysk)
    return {"do_reki": z_wplat_pracownika + 0.7 * z_wplat_pracodawcy - belka, "podatek_belki": belka,
            "do_zus": 0.3 * z_wplat_pracodawcy, "do_funduszu_pracy": z_doplat_panstwa}


def symuluj(pensja: float, lat: int, wplata_prac: float = 0.02, wplata_firmy: float = 0.015, stopa: float = 0.05,
            oplata: float = OPLATA_MAX, pit: float = 0.12, minimalne: float = MINIMALNE_2027,
            stopa_alt: float | None = None, oplata_alt: float = 0.0, konto_alt: str = "zwykle") -> dict:
    """Miesiąc po miesiącu. Wpłaty i dopłaty na koniec miesiąca; powitalna po 3. miesiącu, dopłata roczna za rok y
    w kwietniu roku y+1 (art. 32, wypłata do 15.04), liczona tylko gdy wpływa w horyzoncie."""
    if wplata_prac < 0.02 and pensja > 1.2 * minimalne:
        raise ValueError("wpłata uczestnika < 2% tylko przy wynagrodzeniu ≤ 1,2 × minimalne (art. 27 ust. 2): "
                         f"{1.2 * minimalne:,.2f} zł".replace(",", " "))
    obnizona = wplata_prac < 0.02
    g = miesieczna((1 + stopa) * (1 - oplata) - 1)
    ga = miesieczna((1 + (stopa if stopa_alt is None else stopa_alt)) * (1 - oplata_alt) - 1)
    prac = firm = pans = 0.0
    wpl_prac = wpl_firm = wpl_pans = 0.0
    alt = alt_wpl = 0.0
    pit_suma = 0.0
    E, P = pensja * wplata_prac, pensja * wplata_firmy
    prog = prog_doplaty(minimalne, obnizona)
    dop_lata = []
    for t in range(1, lat * 12 + 1):
        prac *= 1 + g
        firm *= 1 + g
        pans *= 1 + g
        alt *= 1 + ga
        prac += E
        firm += P
        wpl_prac += E
        wpl_firm += P
        podatek = P * pit
        pit_suma += podatek
        alt += E + podatek
        alt_wpl += E + podatek
        if t == 3:
            pans += POWITALNA
            wpl_pans += POWITALNA
        if t % 12 == 4 and t > 12:
            rok = (t - 4) // 12            # rok, za który przysługuje dopłata (1 = pierwszy)
            if 12 * (E + P) >= prog - 1e-9:
                pans += DOPLATA_ROCZNA
                wpl_pans += DOPLATA_ROCZNA
                dop_lata.append(rok)
    do_60 = prac + firm + pans
    zw = zwrot_przed_60(prac, firm, wpl_prac, wpl_firm, pans)
    podatek_zwrotu, zwrot_do_reki = zw["podatek_belki"], zw["do_reki"]
    alt_podatek = BELKA * max(0.0, alt - alt_wpl) if konto_alt == "zwykle" else 0.0
    alt_netto = alt - alt_podatek
    wlasne = wpl_prac + pit_suma
    return {
        "miesiecznie": {"pracownik": E, "pracodawca": P, "pit_od_wplaty_pracodawcy": P * pit,
                        "koszt_netto_pracownika": E + P * pit, "razem_na_rachunek": E + P},
        "pierwszy_rok": {"pracownik": 12 * E, "pracodawca": 12 * P, "powitalna": POWITALNA,
                         "doplata_roczna": DOPLATA_ROCZNA if 12 * (E + P) >= prog - 1e-9 else 0.0,
                         "razem": 12 * (E + P) + POWITALNA + (DOPLATA_ROCZNA if 12 * (E + P) >= prog - 1e-9 else 0.0)},
        "prog_doplaty_rocznej_zl": prog, "obnizona_wplata": obnizona,
        "doplaty_roczne_w_horyzoncie": len(dop_lata),
        "wplaty": {"pracownik": wpl_prac, "pracodawca": wpl_firm, "panstwo": wpl_pans, "pit_zaplacony": pit_suma,
                   "wlasne_pieniadze": wlasne},
        "wartosci": {"z_wplat_pracownika": prac, "z_wplat_pracodawcy": firm, "z_doplat_panstwa": pans},
        "zostac_do_60": {"do_reki": do_60, "podatek": 0.0, "na_zlotowke_wlasna": do_60 / wlasne if wlasne else None},
        "zostac_zwrot_przed_60": {"do_reki": zwrot_do_reki, "podatek_belki": podatek_zwrotu, "do_zus": 0.3 * firm,
                                  "do_funduszu_pracy": pans,
                                  "na_zlotowke_wlasna": zwrot_do_reki / wlasne if wlasne else None},
        "wypisac_i_inwestowac_samemu": {"wplaty": alt_wpl, "wartosc_brutto": alt, "podatek_belki": alt_podatek,
                                        "do_reki": alt_netto, "konto": konto_alt,
                                        "na_zlotowke_wlasna": alt_netto / alt_wpl if alt_wpl else None},
    }


def autozapis(wiek: int | None = None) -> dict:
    """Ponowny zapis po rezygnacji: co 4 lata od 1 kwietnia (art. 23 ust. 5–10). Przepis działa od 2023 r., więc kolejny jest w 2027."""
    d = {"kogo_dotyczy": "osób, które wcześniej złożyły deklarację o rezygnacji", "firma_informuje_do": "2027-02-28",
         "wplaty_ruszaja_od": "2027-04-01", "podstawa": "ustawa o PPK, Dz.U. 2026 poz. 192, art. 23 ust. 4–10",
         "jak_zrezygnowac": "Złóż pracodawcy nową pisemną deklarację o rezygnacji. Stara przestaje działać 1 kwietnia 2027.",
         "gdy_sie_spoznisz": "Zrezygnować możesz w każdym czasie. Wpłaty ustają od miesiąca, w którym złożysz deklarację, a pobrane w tym miesiącu wracają."}
    if wiek is not None:
        if wiek >= 70:
            d["u_ciebie"] = "Po 70. urodzinach firma nie zapisuje ponownie i nie wpłaca, także na wniosek."
        elif wiek >= 55:
            d["u_ciebie"] = "Po 55. urodzinach firma zapisuje ponownie tylko na Twój wniosek, złożony do końca lutego 2027."
        else:
            d["u_ciebie"] = "Zapis jest automatyczny. Nic nie robisz: wracasz do PPK. Nie chcesz: składasz nową deklarację o rezygnacji."
    return d
