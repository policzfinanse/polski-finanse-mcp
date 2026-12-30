"""Z którego konta wypłacać na emeryturze: zwykłe, OKI, IKZE i IKE w trzech kolejnościach, rok po roku.

Rok to: wypłata na początku, wzrost całego portfela, podatek OKI na końcu. Rok 1 to 2027. Kwoty nominalne; wypłata i ZUS rosną z inflacją.
Zwykłe konto: Belka od części zysku w wypłacie, koszt nabycia maleje proporcjonalnie. IKZE: 10% od 65 lat. IKE: bez podatku od 60 lat.
Gdy przed 65. urodzinami inne konta są puste, wraca całe IKZE: podatek według skali od całej kwoty, a nadwyżka idzie na zwykłe konto.
OKI: podatek od średniej wartości ponad zwolnienie, płacony z samego OKI.
"""
from __future__ import annotations

from . import oki

STRATEGIE = {"proporcjonalnie": "po równo ze wszystkich kont",
             "zwykle_oki_ikze_ike": "najpierw zwykłe konto, potem OKI, IKZE i na końcu IKE",
             "nadwyzka_oki_zwykle_ikze_ike": "najpierw OKI ponad zwolnienie, potem zwykłe konto, IKZE, reszta OKI i na końcu IKE"}
WIEK_IKE, WIEK_IKZE, KONIEC_SPRAWDZANIA = 60, 65, 110


def podatek_zwrotu_ikze(kwota: float) -> float:
    """Zwrot IKZE przed 65 rokiem życia to przychód z innych źródeł (art. 20 ust. 1 ustawy o PIT). Bez kwoty wolnej, bo zwykle zużywa ją emerytura."""
    return oki.PIT_PROG_1 * min(kwota, oki.PIT_PROG_KWOTA) + oki.PIT_PROG_2 * max(kwota - oki.PIT_PROG_KWOTA, 0.0)


class Konta:
    def __init__(self, zwykle, koszt, w_oki, ikze, ike):
        self.stan = {"zwykle": zwykle, "oki": w_oki, "ikze": ikze, "ike": ike}
        self.koszt = koszt

    def podatek(self, konto: str, kwota: float) -> float:
        """Podatek od wypłaty `kwota` brutto z konta."""
        if konto == "zwykle":
            v = self.stan["zwykle"]
            return oki.BELKA * kwota * max(1 - self.koszt / v, 0.0) if v > 0 else 0.0
        return oki.IKZE_PODATEK_WYPLATY * kwota if konto == "ikze" else 0.0

    def na_reke(self, konto: str, do_wziecia: float | None = None) -> float:
        kwota = self.stan[konto] if do_wziecia is None else do_wziecia
        return kwota - self.podatek(konto, kwota)

    def wyplac(self, konto: str, netto: float, najwyzej: float | None = None) -> tuple:
        """Wypłaca do `netto` zł na rękę; zwraca (na rękę, podatek)."""
        limit = self.stan[konto] if najwyzej is None else min(najwyzej, self.stan[konto])
        pelne = self.na_reke(konto, limit)
        if pelne <= 0 or netto <= 0:
            return 0.0, 0.0
        brutto = limit * min(netto / pelne, 1.0)
        pod = self.podatek(konto, brutto)
        if konto == "zwykle":
            self.koszt *= 1 - brutto / self.stan["zwykle"]
        self.stan[konto] -= brutto
        return brutto - pod, pod

    def zwroc_ikze(self, netto: float) -> tuple:
        """Zwrot całego IKZE, gdy zwykłe konto jest już puste; zwraca (na rękę, podatek)."""
        pod = podatek_zwrotu_ikze(self.stan["ikze"])
        reszta = self.stan["ikze"] - pod
        wzieto = min(netto, reszta)
        self.stan["ikze"] = 0.0
        self.stan["zwykle"] = self.koszt = reszta - wzieto
        return wzieto, pod


def symuluj(strategia: str, wiek: int, zwykle: float, koszt: float, w_oki: float, ikze: float, ike: float, wyplata_mies: float, zus_mies: float,
            wiek_zus: int, zwrot: float, inflacja: float, zwolnienie_oki: float, stopa_ref: float = oki.STOPA_REF_31_10_2026, do_wieku: int = 90) -> dict:
    k = Konta(zwykle, koszt, w_oki, ikze, ike)
    sr = oki.wsp_sredniej(zwrot)
    podatki = podatki_dzis = 0.0
    brakuje, starcza, koniec, przebieg = None, None, None, []
    for t in range(KONIEC_SPRAWDZANIA - wiek):
        lat = wiek + t
        ceny = (1 + inflacja) ** t
        potrzeba = zostalo = 12 * max(wyplata_mies - (zus_mies if lat >= wiek_zus else 0.0), 0.0) * ceny
        otwarte = [x for x in ("zwykle", "oki", "ikze", "ike") if x not in ("ikze", "ike") or lat >= (WIEK_IKZE if x == "ikze" else WIEK_IKE)]
        rok_pod = 0.0
        if strategia == "proporcjonalnie":
            razem = sum(k.na_reke(x) for x in otwarte)
            czesc = min(potrzeba / razem, 1.0) if razem > 0 else 0.0
            kolejne = [(x, k.na_reke(x) * czesc, None) for x in otwarte]
        elif strategia == "zwykle_oki_ikze_ike":
            kolejne = [(x, None, None) for x in otwarte]
        elif strategia == "ike_oki_zwykle_ikze":     # tylko w cfo_kolejnosc_wyplat_emerytura
            kolejne = [(x, None, None) for x in ("ike", "oki", "zwykle", "ikze") if x in otwarte]
        else:
            nadwyzka = max(k.stan["oki"] - zwolnienie_oki / sr, 0.0)
            kolejne = [("oki", None, nadwyzka)] + [(x, None, None) for x in ("zwykle", "ikze", "oki", "ike") if x in otwarte]
        for konto, ile, najwyzej in kolejne:
            wzieto, pod = k.wyplac(konto, zostalo if ile is None else ile, najwyzej)
            zostalo -= wzieto
            rok_pod += pod
        if zostalo > 0.005 and lat < WIEK_IKZE and k.stan["ikze"] > 0:
            wzieto, pod = k.zwroc_ikze(zostalo)
            zostalo -= wzieto
            rok_pod += pod
        if zostalo > 0.005 and brakuje is None:
            brakuje, starcza = lat, t + 1 - zostalo / potrzeba
        for x in k.stan:
            if x != "oki":
                k.stan[x] *= 1 + zwrot
        v = k.stan["oki"]
        pod_oki = min(oki.stawka(2027 + t, stopa_ref) * max(v * sr - zwolnienie_oki, 0.0), max(v * (1 + zwrot), 0.0))
        k.stan["oki"] = v * (1 + zwrot) - pod_oki
        rok_pod += pod_oki
        if lat < do_wieku:
            podatki += rok_pod
            podatki_dzis += rok_pod / ceny
            przebieg.append({"wiek": lat, "wyplata_na_reke_rok": potrzeba - max(zostalo, 0.0), "podatek_rok": rok_pod, "portfel_na_koniec_roku": sum(k.stan.values())})
        if lat == do_wieku - 1:
            koniec = sum(k.na_reke(x) for x in k.stan) if do_wieku >= WIEK_IKZE else sum(k.na_reke(x) for x in ("zwykle", "oki", "ike")) + k.stan["ikze"] - podatek_zwrotu_ikze(k.stan["ikze"])
        if lat >= do_wieku - 1 and brakuje is not None:
            break
    return {"podatki": podatki, "podatki_dzis": podatki_dzis, "brakuje_od_wieku": brakuje, "starcza_na_lat": starcza, "zostaje": koniec,
            "zostaje_dzis": koniec / (1 + inflacja) ** (do_wieku - wiek), "przebieg": przebieg}


def porownaj(**d) -> dict:
    w = {s: symuluj(s, **d) for s in STRATEGIE}
    najlepsza = None
    for s, x in w.items():     # najpierw liczy się, na jak długo wystarcza, potem ile zostaje; przy remisie wcześniejsza na liście
        klucz = (999.0 if x["starcza_na_lat"] is None else x["starcza_na_lat"], x["zostaje"])
        if najlepsza is None or klucz[0] > najlepsza[1][0] + 1e-6 or (abs(klucz[0] - najlepsza[1][0]) <= 1e-6 and klucz[1] > najlepsza[1][1] + 0.005):
            najlepsza = (s, klucz)
    return {"strategie": w, "najlepsza": najlepsza[0]}
