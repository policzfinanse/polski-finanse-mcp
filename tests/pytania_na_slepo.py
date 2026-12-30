"""50 pytań innymi słowami, napisanych po ustawieniu słownika i nigdy do niego niedopasowanych. Pokazują, ile dobór traci na nowych sformułowaniach.

Nie dopisuj słów do `wybor_narzedzi.json` pod te pytania. Gdy trzeba poprawić dobór, napisz nowy zestaw.
"""
import sys
from pathlib import Path

PYTANIA = [
    ("podatki_pensja_2027", "Szef proponuje 11 500 brutto, ile z tego realnie zobaczę na koncie?"), ("podatki_pensja_2027", "Jaka będzie wypłata netto przy 35 tysiącach brutto miesięcznie?"),
    ("ulga_ikze_zwrot_pl", "Wrzucę całe 12 tysięcy na IKZE, ile urząd skarbowy mi odda?"), ("ulga_ikze_zwrot_pl", "Prowadzę firmę na liniowym, o ile spadnie mój podatek po wpłacie na IKZE?"),
    ("policz_oki_2027", "Moje OKI ma średnio 160 tysięcy bez ulgi, jaki rachunek dostanę z urzędu?"), ("policz_oki_2027", "Mam na OKI 35 tys. w lokatach i 90 tys. w polskich spółkach, ile podatku?"),
    ("para_wspolny_pit_i_limity_2027", "Żona siedzi z dzieckiem w domu, ja zarabiam 14 tysięcy, czy opłaca się rozliczać razem?"), ("para_wspolny_pit_i_limity_2027", "Oboje pracujemy, 19 i 7 tysięcy brutto, wspólne zeznanie coś zmieni?"),
    ("para_wspolny_pit_i_limity_2027", "Mąż ma działalność na liniowym, ja etat, możemy złożyć jeden PIT jako małżeństwo?"), ("darowizna_spadek_sdz2", "Siostra przelała mi 70 tysięcy pół roku temu i nic nie zgłosiłam, co teraz z podatkiem?"),
    ("darowizna_spadek_sdz2", "Chrzestny wujek daje 40 tysięcy na wesele, czy fiskus coś weźmie?"), ("darowizna_spadek_sdz2", "Chłopak chce mi dać 25 tysięcy, nie jesteśmy małżeństwem, ile oddam państwu?"),
    ("darowizna_spadek_sdz2", "Ojciec przelewa mi 150 tysięcy na wkład własny, muszę coś płacić?"), ("ryczalt_zdrowotna_klif_2027", "Na ryczałcie dobijam do 300 tysięcy przychodu, co ze składką na zdrowie?"),
    ("jdg_formy_opodatkowania_2027", "Jaki podatek wybrać na firmie przy dużych kosztach: liniówka, skala, ryczałt?"), ("harmonogram_kredytu_pl", "Dorzucam 700 zł do każdej raty hipoteki, ile mniej oddam bankowi?"),
    ("harmonogram_kredytu_pl", "Rozpisz mi kredyt 380 tysięcy na 25 lat w ratach malejących"), ("wczesniejsza_splata_rekompensata_pl", "Czy bank może mi policzyć prowizję, jak spłacę część hipoteki po dwóch latach?"),
    ("dzialalnosc_nierejestrowana_limit_2027", "Dorabiam na Vinted i szyciu, do jakiej kwoty nie muszę zakładać firmy?"), ("ulga_mieszkaniowa_5_lat", "Sprzedaję kawalerkę po trzech latach i kupuję większe mieszkanie, ile podatku?"),
    ("ulga_mieszkaniowa_5_lat", "Mieszkanie mam od 2016, sprzedaję teraz, czy fiskus coś chce?"), ("strata_gieldowa_5_lat_pl", "Rok temu byłem 18 tysięcy w plecy na akcjach, teraz jestem na plusie, jak to odliczyć?"),
    ("dywidenda_zagraniczna_wht_pl", "Coca-Cola wypłaciła mi dywidendę, potrącili 15 procent, co jeszcze w Polsce?"), ("wyplata_przed_czasem_ike_ikze_ppk", "Mam 45 lat i muszę ruszyć IKE, ile stracę?"),
    ("wyplata_przed_czasem_ike_ikze_ppk", "Potrzebuję kasy z IKZE już teraz, ile zabierze podatek?"), ("wyplata_przed_czasem_ike_ikze_ppk", "Co mi zostanie, jak wyciągnę wszystko z IKE, IKZE i PPK przed emeryturą?"),
    ("rrso_raty_pl", "Pralka na raty, 12 razy po 210 zł zamiast 2200 od ręki, ile to procent?"), ("koszt_godziny_zycia", "Ile dni muszę harować na nowego iPhone'a przy mojej pensji?"),
    ("renta_wdowia_2027", "Jestem wdową, mam swoją emeryturę, ile dostanę po mężu?"), ("limit_30_krotnosci_miesiace", "Kiedy w roku wypłata mi wzrośnie, bo skończą się składki emerytalne?"),
    ("przerwa_w_pracy_pl", "Chcę rzucić robotę na pół roku i pojechać w świat, ile kasy przygotować?"), ("kolejnosc_krokow_2027", "Zostaje mi 2 tysiące, mam debet i zero oszczędności, w co najpierw?"),
    ("cfo_czy_stac_mnie", "Czy mogę sobie pozwolić na wakacje za 12 tysięcy?"), ("cztery_piate_etatu_pl", "Pracowałbym cztery dni w tygodniu, ile spadnie mi wypłata?"),
    ("anatomia_pensji_klin_pl", "Ile firma wydaje na mnie łącznie, jak mam 9 tysięcy brutto?"), ("symulator_ustawy_pl", "Co by było, gdyby kwota wolna wynosiła 60 tysięcy?"),
    ("porownaj_obligacje_skarbowe", "Mam 30 tysięcy na trzy lata, jakie papiery od państwa kupić?"), ("policz_emeryture_swr_pln", "Jaki portfel da mi 6 tysięcy co miesiąc bez pracy?"),
    ("kula_sniezna_vs_lawina", "Mam kartę, chwilówkę i pożyczkę, którą spłacać jako pierwszą?"), ("policz_ppk_zostac_czy_wypisac", "Kadry pytają o PPK, zapisać się czy odpuścić?"),
    ("cel_oszczedzania_pl", "Za 6 lat chcę mieć 120 tysięcy na wkład, po ile odkładać?"), ("zus_jdg_etapy_2027", "Startuję z firmą, jakie składki będę płacić na początku i później?"),
    ("koszt_czekania_start_pl", "Mam 27 lat, inwestować zacznę po trzydziestce, ile mnie to będzie kosztować?"), ("ulga_na_powrot", "Wracamy z Niemiec po 8 latach, jakaś zniżka w podatku?"),
    ("policz_rsu_espp", "Pracuję w korpo i dostaję akcje firmy z USA, jak je opodatkować?"), ("oplata_tfi_vs_etf_i_acc_dist_pl", "Bank wcisnął mi fundusz z opłatą 2 procent, ile to zje przez 20 lat?"),
    ("coast_fire_pl", "Odłożyłem 250 tysięcy, czy mogę już przestać inwestować i czekać do emerytury?"), ("wczesniejsza_emerytura_45_95_pl", "Chcę skończyć z robotą w wieku 53 lat, czy kasy wystarczy do śmierci?"),
    ("pit38_fifo_pl", "Kupowałem akcje w kilku ratach i część sprzedałem, jak policzyć koszt i podatek?"), ("jdg_vs_spolka_2027", "Zarabiam na działalności pół miliona, przejść na spółkę z o.o.?"),
]


def wynik() -> tuple[int, int, list]:
    from finanse_pl_mcp.wybor import wybierz
    pierwsze, trzy, zle = 0, 0, []
    for ma, p in PYTANIA:
        w = [n for n, _ in wybierz(p, 3)]
        pierwsze, trzy = pierwsze + (w[:1] == [ma]), trzy + (ma in w)
        if w[:1] != [ma]:
            zle.append((p, ma, w))
    return pierwsze, trzy, zle


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
    a, b, zle = wynik()
    for z in zle:
        print(*z)
    print(f"pierwsze: {a}/{len(PYTANIA)}, w pierwszych trzech: {b}/{len(PYTANIA)}")
