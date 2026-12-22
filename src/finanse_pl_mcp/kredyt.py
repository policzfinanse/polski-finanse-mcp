"""Nadpłata kredytu vs ETF: kopia czystych funkcji z modułu nadplata_kredytu.py (stan 18.12.2026).

Konwencja: oprocentowanie kredytu nominalne roczne, odsetki co miesiąc r/12 od salda (rata równa, annuitet).
Stopa ETF w porównaniach podana W TEJ SAMEJ konwencji (nominalna roczna, kapitalizacja miesięczna),
bo tylko wtedy próg r / 0,81 jest równością co do grosza.
Założenia: oprocentowanie stałe przez cały okres, bez prowizji za nadpłatę (nie sprawdzałem umów banków),
bez ubezpieczeń i opłat. Parametry podaje użytkownik.
Tryby:
- "okres": rata stała, nadpłata skraca okres,
- "rata": po każdej nadpłacie bank przelicza ratę na resztę pierwotnego okresu,
- "rata_plus_roznica": jak "rata", ale co miesiąc płacisz łącznie tyle, co w trybie "okres"
  (pierwotna rata + nadpłata), czyli różnicę między starą a nową ratą dokładasz jako nadpłatę.
"""
from .oki import BELKA, LIMIT_IKE_2027  # stałe prawne: tylko w oki.py (Belka: ustawa o PIT, art. 30a ust. 1)

TRYBY = ("okres", "rata", "rata_plus_roznica")


def rata_annuitetowa(kapital: float, r_roczna: float, n_mies: int) -> float:
    if kapital <= 0 or n_mies <= 0:
        return 0.0
    i = r_roczna / 12.0
    if i == 0:
        return kapital / n_mies
    return kapital * i / (1.0 - (1.0 + i) ** (-n_mies))


def symuluj(kapital: float, r_roczna: float, n_mies: int, nadplata_mies: float = 0.0,
            nadplata_jednorazowa: float = 0.0, miesiac_jednorazowej: int = 12,
            tryb: str = "okres") -> dict:
    """Harmonogram miesiąc po miesiącu. Zwraca sumę odsetek, liczbę miesięcy, raty i przepływy."""
    if tryb not in TRYBY:
        raise ValueError(f"nieznany tryb: {tryb}")
    i = r_roczna / 12.0
    rata0 = rata_annuitetowa(kapital, r_roczna, n_mies)
    saldo = float(kapital)
    odsetki_suma = 0.0
    przeplywy = []          # łączna kwota zapłacona bankowi w każdym miesiącu
    raty = []               # rata wymagana przez bank (bez nadpłaty)
    m = 0
    while saldo > 1e-9 and m < n_mies:
        m += 1
        odsetki = saldo * i
        odsetki_suma += odsetki
        if tryb == "okres":
            rata = rata0
        else:
            rata = rata_annuitetowa(saldo, r_roczna, n_mies - (m - 1))
        nadplata = nadplata_mies
        if tryb == "rata_plus_roznica":
            nadplata += rata0 - rata
        if m == miesiac_jednorazowej:
            nadplata += nadplata_jednorazowa
        do_splaty = saldo + odsetki
        rata = min(rata, do_splaty)
        nadplata = min(max(nadplata, 0.0), do_splaty - rata)
        saldo = do_splaty - rata - nadplata
        przeplywy.append(rata + nadplata)
        raty.append(rata)
    return {
        "rata_poczatkowa": rata0,
        "miesiace": m,
        "odsetki": odsetki_suma,
        "suma_wplat": sum(przeplywy),
        "przeplywy": przeplywy,
        "raty": raty,
        "rata_po_roku": raty[12] if len(raty) > 12 else (raty[-1] if raty else 0.0),
        "rata_ostatnia_pelna": raty[-2] if len(raty) > 1 else (raty[-1] if raty else 0.0),
    }


class _Portfel:
    """ETF z podziałem na IKE (bez podatku, roczny limit wpłat) i zwykłe konto (Belka na koniec albo co miesiąc)."""

    def __init__(self, stopa_nom: float, podatek: str, limit_ike: float):
        if podatek not in ("koniec", "co_miesiac", "ike"):
            raise ValueError(f"nieznany podatek: {podatek}")
        self.g = stopa_nom / 12.0
        self.podatek = podatek
        self.limit = limit_ike if podatek == "ike" else 0.0
        self.ike = self.konto = self.wplacone_konto = 0.0
        self.wplacone_w_roku = 0.0

    def miesiac(self, m: int, wplata: float):
        if (m - 1) % 12 == 0:
            self.wplacone_w_roku = 0.0
        self.ike *= 1.0 + self.g
        netto = self.g * (1.0 - BELKA) if self.podatek == "co_miesiac" else self.g
        self.konto *= 1.0 + netto
        do_ike = min(wplata, max(self.limit - self.wplacone_w_roku, 0.0))
        self.ike += do_ike
        self.wplacone_w_roku += do_ike
        self.konto += wplata - do_ike
        self.wplacone_konto += wplata - do_ike

    def wynik(self) -> float:
        konto = self.konto
        if self.podatek in ("koniec", "ike"):
            konto -= BELKA * max(self.konto - self.wplacone_konto, 0.0)
        return self.ike + konto


def nadplata_czy_etf(kapital: float, r_roczna: float, n_mies: int, nadwyzka_mies: float,
                     stopa_etf: float, podatek: str = "koniec",
                     limit_ike: float = LIMIT_IKE_2027) -> dict:
    """Dwie strategie z tym samym budżetem (rata + nadwyżka co miesiąc) przez pierwotny okres kredytu.

    N: nadwyżka idzie w nadpłatę (skrócenie okresu); po spłacie cały budżet co miesiąc idzie do ETF.
    I: płacisz zwykłą ratę, nadwyżka co miesiąc idzie do ETF.
    podatek: 'koniec' (zwykłe konto, Belka przy sprzedaży), 'co_miesiac' (Belka od każdego zysku, jak lokata),
    'ike' (IKE do rocznego limitu, nadwyżka ponad limit na zwykłe konto).
    Wynik: majątek po n_mies (kredyt w obu spłacony), po podatku.
    """
    rata0 = rata_annuitetowa(kapital, r_roczna, n_mies)
    budzet = rata0 + nadwyzka_mies
    harm = symuluj(kapital, r_roczna, n_mies, nadplata_mies=nadwyzka_mies, tryb="okres")
    pn = _Portfel(stopa_etf, podatek, limit_ike)
    pi = _Portfel(stopa_etf, podatek, limit_ike)
    for m in range(1, n_mies + 1):
        zaplacone = harm["przeplywy"][m - 1] if m <= harm["miesiace"] else 0.0
        pn.miesiac(m, budzet - zaplacone)
        pi.miesiac(m, nadwyzka_mies)
    return {
        "nadplata": pn.wynik(),
        "etf": pi.wynik(),
        "miesiace_kredytu_przy_nadplacie": harm["miesiace"],
        "odsetki_zaoszczedzone": symuluj(kapital, r_roczna, n_mies)["odsetki"] - harm["odsetki"],
    }


def prog_belka_wzor(r_roczna: float) -> float:
    """Próg opłacalności: ETF z Belką płaconą na bieżąco bije nadpłatę, gdy stopa > r / (1 − 0,19)."""
    return r_roczna / (1.0 - BELKA)


def prog_numeryczny(kapital: float, r_roczna: float, n_mies: int, nadwyzka_mies: float,
                    podatek: str = "koniec", lo: float = 0.0, hi: float = 0.30) -> float:
    """Stopa ETF, przy której obie strategie dają ten sam majątek (bisekcja, dokładność 1e-10)."""
    def roznica(s):
        w = nadplata_czy_etf(kapital, r_roczna, n_mies, nadwyzka_mies, s, podatek)
        return w["etf"] - w["nadplata"]
    for _ in range(80):
        mid = (lo + hi) / 2.0
        if roznica(mid) > 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2.0
