"""Buduje dane/stawki_2027.json: stawki i limity na 2027 rok z dosłownym cytatem z Dziennika Ustaw albo Monitora Polskiego.

    python scripts/zbuduj_stawki_2027.py <folder z tekstami aktów>             # sprawdza cytaty w tekstach aktów i zapisuje plik
    python scripts/zbuduj_stawki_2027.py <folder z tekstami aktów> --sprawdz   # exit 1 = cytatu nie ma w akcie albo plik jest nieaktualny

Wartość bierze z pakietu reguł (`reguly/lata/2027.json`), a nie z tego pliku. Skrypt zatrzymuje się, gdy liczby nie ma w cytacie i nie ma dla niej wyliczenia.
Teksty aktów to `/text.pdf` z api.sejm.gov.pl zamienione na tekst. Porównanie pomija odstępy, bo PDF gubi je przy łamaniu wierszy.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from finanse_pl_mcp import reguly as R  # noqa: E402

PLIK = REPO / "src/finanse_pl_mcp/dane/stawki_2027.json"
ST = {(x["modul"], x["nazwa"]): x["wartosc"] for x in R.stale_roku("2027")}
P, Z, K, O, A, F = (lambda m: lambda n: ST[m, n])("pit"), *[(lambda m: lambda n: ST[m, n])(m) for m in ("zus_zdrowotna", "konta_emerytalne", "oki", "auto", "rodzina")]
PIT, SUS, ZDR, OKI, PPK = "DU/2026/592", "DU/2026/1474", "DU/2025/1461", "DU/2026/1098", "DU/2026/192"
MIN = P("placa_minimalna")[0][1]
SKALA = "12 % minus kwota zmniejszająca podatek 3600 zł 120 000 10 800 zł + 32 % nadwyżki ponad 120 000 zł"
SKLADKI = "19,52 % podstawy wymiaru – na ubezpieczenie emerytalne, z zastrzeżeniem ust. 3 i 4; 2) 8,00 % podstawy wymiaru – na ubezpieczenia rentowe; 3) 2,45 % podstawy wymiaru – na ubezpieczenie chorobowe"
DZIECI = "92,67 zł odpowiednio na pierwsze i drugie dziecko, b) 166,67 zł na trzecie dziecko, c) 225 zł na czwarte i każde kolejne dziecko"

# id, tytuł, słowa z pytań, wartość, jednostka, akt, przepis, cytat, [wyliczenie, gdy liczby nie ma w cytacie]
S = [
    ("pit_prog", "Próg podatkowy: od tej kwoty dochodu płacisz 32%", "drugi próg podatkowy 32 pit skala dochód wpadam 32", P("prog"), "zł rocznie", PIT, "art. 27 ust. 1", SKALA),
    ("pit_stawka_1", "Pierwsza stawka PIT", "pierwszy próg podatkowy 12 pit skala stawka niższa", P("stawka_1_proc"), "%", PIT, "art. 27 ust. 1", SKALA),
    ("pit_stawka_2", "Druga stawka PIT", "drugi próg stawka pit wyższa procent", P("stawka_2_proc"), "%", PIT, "art. 27 ust. 1", SKALA),
    ("kwota_wolna", "Kwota wolna od podatku", "kwota wolna pit bez podatku dochód zarobię dochodowy nie płacę", 100 * P("kwota_zmniejszajaca") / P("stawka_1_proc"), "zł rocznie", PIT, "art. 27 ust. 1", SKALA, "3600 zł / 12%"),
    ("kwota_zmniejszajaca", "Kwota zmniejszająca podatek", "kwota zmniejszająca podatek pit2", P("kwota_zmniejszajaca"), "zł rocznie", PIT, "art. 27 ust. 1", SKALA),
    ("koszty_etat", "Zwykłe koszty pracownika na etacie", "koszty uzyskania przychodu etat umowa o pracę", P("koszty_etat"), "zł rocznie", PIT, "art. 22 ust. 2 pkt 1", "wynoszą 250 zł miesięcznie, a za rok podatkowy łącznie nie więcej niż 3000 zł"),
    ("pit_liniowy", "Podatek liniowy", "podatek liniowy firma 19 działalność stawka", P("liniowy_proc"), "%", PIT, "art. 30c ust. 1", "wynosi 19 % podstawy obliczenia podatku"),
    ("limit_zdrowotnej_liniowy", "Ile składki zdrowotnej odliczysz przy podatku liniowym", "odliczenie składki zdrowotnej liniowy limit", P("limit_zdrowotnej_liniowy"), "zł rocznie", "MP/2026/1163", "limit z art. 23 ust. 1 pkt 58 i art. 30c ust. 2 pkt 2 ustawy o PIT", "w roku 2027 nie może przekroczyć 15 100 zł"),
    ("pit_zero", "Ulga dla młodych, na powrót, dla rodzin 4+ i pracujących seniorów", "pit zero ulga dla młodych do 26 lat na powrót czworo dzieci senior limit przychodu wiek bez pit", P("ulga_na_powrot"), "zł rocznie", PIT, "art. 21 ust. 1 pkt 148 i 152-154", "do wysokości nieprzekraczającej w roku podatkowym kwoty 85 528 zł"),
    ("ulga_dziecko_1", "Ulga na pierwsze i drugie dziecko", "ulga prorodzinna na dziecko jedno pierwsze drugie odliczę", P("dzieci_mies")[0], "zł miesięcznie", PIT, "art. 27f ust. 2", DZIECI),
    ("ulga_dziecko_3", "Ulga na trzecie dziecko", "ulga prorodzinna na trzecie dziecko trójka", P("dzieci_mies")[2], "zł miesięcznie", PIT, "art. 27f ust. 2 pkt 3", DZIECI),
    ("ulga_dziecko_4", "Ulga na czwarte i kolejne dziecko", "ulga prorodzinna na czwarte kolejne dziecko", P("dzieci_mies")[3], "zł miesięcznie", PIT, "art. 27f ust. 2 pkt 3", DZIECI),
    ("ulga_dziecko_dochod", "Ulga na jedno dziecko: najwyższy dochód małżonków", "ulga na jedno dziecko limit dochodu małżonków", P("dzieci_limit_dochodu")[0], "zł rocznie", PIT, "art. 27f ust. 2 pkt 1", "nie przekroczyły w roku podatkowym kwoty 112 000 zł"),
    ("danina_stawka", "Danina solidarnościowa", "danina solidarnościowa stawka procent", P("danina_proc"), "%", PIT, "art. 30h ust. 1", "daniny solidarnościowej w wysokości 4 % podstawy obliczenia"),
    ("danina_prog", "Danina solidarnościowa: od jakiego dochodu", "danina solidarnościowa próg od miliona dochodu", P("danina_ponad"), "zł rocznie", PIT, "art. 30h ust. 2", "stanowi nadwyżka ponad 1 000 000 zł sumy dochodów"),
    ("najem_1", "Ryczałt od najmu do progu", "podatek od najmu ryczałt wynajem mieszkania stawka mieszkanie wynajmu wynajmowanie", P("najem_proc")[0], "%", "DU/2025/843", "art. 12 ust. 1 pkt 4 ustawy o ryczałcie", "8,5 % przychodów do kwoty 100 000 zł oraz 12,5 % przychodów od nadwyżki ponad kwotę 100 000 zł"),
    ("najem_2", "Ryczałt od najmu ponad progiem", "podatek od najmu ryczałt wynajem wyższa stawka ponad próg", P("najem_proc")[1], "%", "DU/2025/843", "art. 12 ust. 1 pkt 4 ustawy o ryczałcie", "8,5 % przychodów do kwoty 100 000 zł oraz 12,5 % przychodów od nadwyżki ponad kwotę 100 000 zł"),
    ("najem_prog", "Najem: próg wyższej stawki", "próg najem ryczałt 100 tysięcy limit", P("najem_prog"), "zł rocznie", "DU/2025/843", "art. 12 ust. 1 pkt 4 ustawy o ryczałcie", "8,5 % przychodów do kwoty 100 000 zł oraz 12,5 % przychodów od nadwyżki ponad kwotę 100 000 zł"),
    ("najem_prog_malzonkow", "Najem małżonków: próg wyższej stawki", "próg najem małżonkowie wspólnie limit", P("najem_prog_malzonkow"), "zł rocznie", "DU/2025/843", "art. 12 ust. 13 ustawy o ryczałcie", "w ust. 1 pkt 4, wynosi 200 000 zł"),
    ("nierejestrowana", "Działalność nierejestrowana: limit przychodu na kwartał", "działalność nierejestrowana limit bez firmy kwartał zarobić zakładanie dorabianie", P("nierejestrowana_proc_minimalnej") / 100 * MIN, "zł na kwartał", "DU/2026/1484", "art. 5 ust. 1 Prawa przedsiębiorców", "nie przekracza w żadnym kwartale 225 % kwoty minimalnego wynagrodzenia", "225% z 4950 zł (Dz.U. 2026 poz. 1213)"),
    ("placa_minimalna", "Płaca minimalna", "płaca minimalna krajowa najniższa pensja brutto wynagrodzenie zarobki", MIN, "zł brutto miesięcznie", "DU/2026/1213", "§ 1", "Od dnia 1 stycznia 2027 r. ustala się minimalne wynagrodzenie za pracę w wysokości 4950 zł"),
    ("stawka_godzinowa", "Minimalna stawka godzinowa", "minimalna stawka godzinowa zlecenie za godzinę najniższa krajowa godzina", 32.3, "zł brutto za godzinę", "DU/2026/1213", "§ 2", "ustala się minimalną stawkę godzinową w wysokości 32,30 zł"),
    ("emerytalna", "Składka emerytalna", "składka emerytalna zus procent", Z("emerytalna_proc"), "%", SUS, "art. 22 ust. 1", SKLADKI),
    ("rentowa", "Składka rentowa", "składka rentowa zus procent", Z("rentowa_proc"), "%", SUS, "art. 22 ust. 1", SKLADKI),
    ("chorobowa", "Składka chorobowa", "składka chorobowa zus procent", Z("chorobowa_proc"), "%", SUS, "art. 22 ust. 1", SKLADKI),
    ("limit_30", "Limit składek emerytalnych i rentowych (30-krotność)", "limit 30 krotności trzydziestokrotność zus roczny podstawa składek", Z("limit_30"), "zł rocznie", "MP/2026/1098", "limit z art. 19 ust. 1 ustawy o systemie ubezpieczeń społecznych", "w roku 2027 wynosi 300 990 zł"),
    ("prognozowana_placa", "Prognozowane przeciętne wynagrodzenie", "prognozowane przeciętne wynagrodzenie średnia pensja prognoza", Z("limit_30") / 30, "zł brutto miesięcznie", "MP/2026/1098", "obwieszczenie", "kwota prognozowanego przeciętnego wynagrodzenia wynosi 10 033 zł"),
    ("podstawa_duzy_zus", "Podstawa składek firmy: duży ZUS", "duży zus podstawa składek firma jdg", Z("podstawa_duzy"), "zł miesięcznie", SUS, "art. 18 ust. 8", "60 % prognozowanego przeciętnego wynagrodzenia miesięcznego", "60% z 10 033 zł (M.P. 2026 poz. 1098)"),
    ("podstawa_maly_zus", "Podstawa składek nowej firmy: składki preferencyjne", "preferencyjny zus nowa firma podstawa składek 24 miesiące", Z("podstawa_preferencyjna")[0][1], "zł miesięcznie", SUS, "art. 18a ust. 1", "nie niższa jednak niż 30 % kwoty minimalnego wynagrodzenia", "30% z 4950 zł (Dz.U. 2026 poz. 1213)"),
    ("zdrowotna", "Składka zdrowotna: etat i skala", "składka zdrowotna procent etat skala nfz umowa pracownik", Z("zdrowotna_proc"), "%", ZDR, "art. 79 ust. 1", "Składka na ubezpieczenie zdrowotne wynosi 9 % podstawy"),
    ("zdrowotna_liniowy", "Składka zdrowotna przy podatku liniowym", "składka zdrowotna liniowy procent firma", Z("zdrowotna_liniowy_proc"), "%", ZDR, "art. 79a", "wynosi 4,9 % podstawy"),
    ("zdrowotna_minimalna", "Najniższa składka zdrowotna firmy od 1 lutego 2027 r.", "minimalna najniższa składka zdrowotna firma jdg", Z("zdrowotna_min")[1], "zł miesięcznie", ZDR, "art. 81 ust. 2b i art. 79 ust. 1", "i minimalnego wynagrodzenia obowiązującego w pierwszym dniu roku składkowego", "9% z 4950 zł (Dz.U. 2026 poz. 1213)"),
    ("ryczalt_zdrowotna_prog_1", "Ryczałt: pierwszy próg składki zdrowotnej", "ryczałt składka zdrowotna próg 60 tysięcy przychód", Z("ryczalt_progi")[0][0], "zł przychodu rocznie", ZDR, "art. 81 ust. 2e pkt 1", "nie przekroczyły w tym okresie kwoty 60 000 zł"),
    ("ryczalt_zdrowotna_prog_2", "Ryczałt: drugi próg składki zdrowotnej", "ryczałt składka zdrowotna drugi próg 300 tysięcy przychód", Z("ryczalt_progi")[1][0], "zł przychodu rocznie", ZDR, "art. 81 ust. 2e pkt 2", "kwotę 60 000 zł i nie przekroczyły kwoty 300 000 zł"),
    ("ike", "Limit wpłat na IKE", "limit ike wpłata konto emerytalne", K("ike"), "zł rocznie", "MP/2026/1081", "limit z art. 13 ustawy o IKE oraz IKZE", "konto emerytalne w roku 2027 wynosi 30 099 zł"),
    ("ikze", "Limit wpłat na IKZE", "limit ikze wpłata etat", K("ikze"), "zł rocznie", "MP/2026/1062", "limit z art. 13a ust. 1 ustawy o IKE oraz IKZE", "w art. 13a ust. 1 wymienionej ustawy, w roku 2027 wynosi 12 039,60 zł"),
    ("ikze_firma", "Limit wpłat na IKZE dla prowadzących firmę", "limit ikze firma jdg działalność samozatrudniony przedsiębiorca b2b własna firmowy", K("ikze_firma"), "zł rocznie", "MP/2026/1062", "limit z art. 13a ust. 1a ustawy o IKE oraz IKZE", "w art. 13a ust. 1a wymienionej ustawy, w roku 2027 wynosi 18 059,40 zł"),
    ("oipe", "Limit wpłat na OIPE", "limit oipe wpłata europejski produkt emerytalny", K("oipe"), "zł rocznie", "MP/2026/1146", "limit z art. 12 ust. 1 ustawy o OIPE", "w roku 2027 wynosi 30 099 zł"),
    ("ppe_dodatkowa", "Limit składki dodatkowej w PPE", "limit ppe składka dodatkowa", K("ppe_dodatkowa"), "zł rocznie", "MP/2026/1051", "limit z art. 25 ust. 4 ustawy o PPE", "45 148,50 zł"),
    ("ikze_wyplata", "Podatek przy wypłacie z IKZE po 65. urodzinach", "podatek wypłata ikze ryczałt 10 procent", K("wyplata_ikze_proc"), "%", PIT, "art. 30 ust. 1 pkt 14", "indywidualnych kontach zabezpieczenia emerytalnego (Dz. U. z 2026 r. poz. 91) – w wysokości 10 % przychodu"),
    ("ppk_pracownik", "PPK: podstawowa wpłata pracownika", "ppk wpłata pracownik procent ile potrącają pensja idzie zabierają", K("ppk_pracownik_proc"), "% pensji brutto", PPK, "art. 27 ust. 1", "Wpłata podstawowa finansowana przez uczestnika PPK wynosi 2 %"),
    ("ppk_firma", "PPK: podstawowa wpłata pracodawcy", "ppk wpłata pracodawca firma dopłaca procent", K("ppk_firma_proc"), "% pensji brutto", PPK, "art. 26 ust. 1", "finansowana przez podmiot zatrudniający wynosi 1,5 %"),
    ("ppk_powitalna", "PPK: wpłata powitalna", "ppk wpłata powitalna od państwa", K("ppk_powitalna"), "zł, raz", PPK, "art. 31", "wpłatę powitalną w kwocie równej 250 zł"),
    ("ppk_doplata", "PPK: dopłata roczna", "ppk dopłata roczna od państwa", K("ppk_doplata_roczna"), "zł rocznie", PPK, "art. 32", "dopłatę roczną do PPK w wysokości 240 zł"),
    ("ppk_zwrot", "PPK: część wpłat firmy, która przy zwrocie idzie do ZUS", "ppk zwrot wypłata wcześniej do zus 30 procent", K("ppk_do_zus_proc"), "%", PPK, "art. 105", "kwotę równą 30 % środków pieniężnych"),
    ("belka", "Podatek od zysków z inwestycji i odsetek", "podatek belki giełda zysk odsetki lokata sprzedaż akcji 19 akcje fundusz etf dywidenda kapitałowe lokaty odsetek zysku dywidendy spółki polska", K("belka_proc"), "%", PIT, "art. 30b ust. 1", "podatek dochodowy wynosi 19 % uzyskanego dochodu"),
    ("oki_stawka", "Stawka podatku na OKI w 2027 roku", "oki stawka podatek od aktywów procent", O("stawka_proc"), "% wartości rocznie", OKI, "art. 43", "stawka podatku od wartości aktywów, o której mowa w art. 25 ust. 1, wynosi 0,85 %"),
    ("oki_limit", "OKI: ile jest bez podatku razem", "oki limit bez podatku 100 tysięcy łącznie wolne ile wolne", O("limit_laczny"), "zł", OKI, "art. 26 ust. 2", "nie może w roku podatkowym przekroczyć kwoty 100 000 zł"),
    ("oki_oszczednosci", "OKI: ile oszczędności jest bez podatku", "oki limit oszczędności lokaty obligacje 25 tysięcy wolne", O("limit_oszczednosci"), "zł", OKI, "art. 26 ust. 1 pkt 1", "25 000 zł – łączną średnią wartość następujących aktywów OKI"),
    ("oki_od_2028", "OKI od 2028 roku: jaka część stopy NBP", "oki stawka od 2028 stopa nbp referencyjna", O("czesc_stopy_nbp_proc"), "% stopy referencyjnej NBP z 31 października", OKI, "art. 25", "Stawka podatku od wartości aktywów w roku podatkowym wynosi 19 % wartości stopy referencyjnej"),
    ("strata_gieldowa", "Strata z giełdy: ile odliczysz w jednym roku", "strata giełda odliczenie rocznie połowa 50", 50.0, "% straty (albo raz do 5 000 000 zł)", PIT, "art. 9 ust. 3", "nie może przekroczyć 50 % wysokości tej straty"),
    ("auto_spalinowe", "Limit wartości auta spalinowego w firmie", "limit auto samochód spalinowy firma leasing amortyzacja 100 tysięcy samochodu benzyna diesel", A("limit")["spalinowe"], "zł", PIT, "art. 23 ust. 1 pkt 4 i 47a", "c) 100 000 zł – jeśli emisja CO2 silnika spalinowego"),
    ("auto_niskoemisyjne", "Limit wartości auta o niskiej emisji w firmie", "limit auto samochód hybryda niska emisja firma leasing 150 tysięcy", A("limit")["niskoemisyjne"], "zł", PIT, "art. 23 ust. 1 pkt 4 i 47a", "b) 150 000 zł – jeśli emisja CO2 silnika spalinowego"),
    ("auto_elektryk", "Limit wartości auta elektrycznego w firmie", "limit auto samochód elektryczny elektryk firma leasing 225 tysięcy", A("limit")["elektryk"], "zł", PIT, "art. 23 ust. 5e", "kwota limitu, o którym mowa w ust. 1 pkt 47a, wynosi 225 000 zł"),
    ("vat", "Podstawowa stawka VAT", "vat stawka podstawowa procent 23", A("vat_proc"), "%", "DU/2026/1263", "art. 146ef", "wynosi 23 %"),
    ("vat_auto", "VAT od auta do użytku mieszanego", "vat auto samochód prywatnie i firmowo połowa odliczenie", A("vat_mieszany_proc"), "% VAT z faktury", "DU/2026/1263", "art. 86a ust. 1", "stanowi 50 % kwoty podatku"),
    ("macierzynski", "Urlop macierzyński przy jednym dziecku", "urlop macierzyński ile tygodni", F("macierzynski_tygodni"), "tygodni", "DU/2026/1245", "art. 180 § 1 Kodeksu pracy", "20 tygodni – w przypadku urodzenia jednego dziecka przy jednym porodzie"),
    ("rodzicielski", "Urlop rodzicielski przy jednym dziecku", "urlop rodzicielski ile tygodni", F("rodzicielski_tygodni"), "tygodni", "DU/2026/1245", "art. 182(1a) § 1 Kodeksu pracy", "41 tygodni – w przypadku, o którym mowa w art. 180 § 1 pkt 1"),
    ("rodzicielski_drugi", "Urlop rodzicielski: część tylko dla drugiego rodzica", "urlop rodzicielski ojciec drugi rodzic 9 tygodni", F("drugi_rodzic_tygodni"), "tygodni", "DU/2026/1245", "art. 182(1a) § 4 Kodeksu pracy", "przysługuje wyłączne prawo do 9 tygodni urlopu rodzicielskiego"),
    ("zasilek_caly_urlop", "Zasiłek 81,5% przez cały urlop macierzyński i rodzicielski", "zasiłek macierzyński cały rok 81,5 procent", F("rowny_proc"), "% podstawy", "DU/2026/854", "art. 31 ust. 3", "wynosi 81,5 % podstawy wymiaru zasiłku"),
    ("zasilek_rodzicielski", "Zasiłek za urlop rodzicielski", "zasiłek rodzicielski 70 procent", F("rodzicielski_proc"), "% podstawy", "DU/2026/854", "art. 31 ust. 2", "urlopu rodzicielskiego wynosi 70 % podstawy wymiaru zasiłku"),
    ("aktywny_zlobek", "Aktywny Rodzic: żłobek", "aktywny rodzic babciowe żłobek dopłata babciowego dostanę", F("aktywny_zlobek"), "zł miesięcznie", "DU/2026/532", "art. 15 ust. 3", "przysługuje w wysokości 1500 zł miesięcznie na dziecko w żłobku"),
    ("aktywny_praca", "Aktywny Rodzic: oboje rodzice pracują", "aktywny rodzic babciowe praca oboje pracują", F("aktywny_praca"), "zł miesięcznie", "DU/2026/532", "art. 10", "przysługuje w wysokości 1500 zł miesięcznie na dziecko, a w przypadku"),
    ("aktywny_dom", "Aktywny Rodzic: dziecko w domu", "aktywny rodzic babciowe w domu", F("aktywny_dom"), "zł miesięcznie", "DU/2026/532", "art. 20 ust. 1", "przysługuje w wysokości 500 zł miesięcznie na dziecko w rodzinie"),
    ("zlobek_limit", "Najwyższa opłata za żłobek z dopłatą, do 31 marca 2027 r.", "opłata za żłobek limit aktywny rodzic najwyższa", F("zlobek_limit_oplaty"), "zł miesięcznie", "MP/2026/318", "art. 15 ust. 4 ustawy Aktywny Rodzic", "do dnia 31 marca 2027 r. wynosi 2200 zł"),
    ("darowizna_grupa_1", "Darowizna i spadek bez podatku: I grupa", "darowizna spadek kwota wolna pierwsza grupa rodzice dzieci rodzina dostać od rodziców prezent mama tata", 36120.0, "zł od jednej osoby przez 5 lat", "DU/2023/1059", "§ 1", "36 120 zł – jeżeli nabywcą jest osoba zaliczona do I grupy podatkowej"),
    ("darowizna_grupa_2", "Darowizna i spadek bez podatku: II grupa", "darowizna spadek kwota wolna druga grupa siostrzeniec bratanek wujek wujka ciocia od wujka rodzeństwo rodziców", 27090.0, "zł od jednej osoby przez 5 lat", "DU/2023/1059", "§ 1", "27 090 zł – jeżeli nabywcą jest osoba zaliczona do II grupy podatkowej"),
    ("darowizna_grupa_3", "Darowizna i spadek bez podatku: III grupa", "darowizna spadek kwota wolna trzecia grupa obca osoba znajomy partner", 5733.0, "zł od jednej osoby przez 5 lat", "DU/2023/1059", "§ 1", "5733 zł – jeżeli nabywcą"),
    ("sdz2_termin", "Ile masz na zgłoszenie darowizny od najbliższej rodziny", "termin sd z2 zgłoszenie darowizny najbliższa rodzina miesięcy czas zgłosić formularz", 6, "miesięcy", "DU/2026/478", "art. 4a ust. 1 pkt 1", "w terminie 6 miesięcy od dnia powstania obowiązku podatkowego"),
    ("najnizsza_emerytura", "Najniższa emerytura do 28 lutego 2027 r.", "najniższa minimalna emerytura", 1978.49, "zł brutto miesięcznie", "MP/2026/220", "komunikat Prezesa ZUS", "1978,49 zł miesięcznie – emerytura"),
    ("renta_rodzinna", "Renta rodzinna dla jednej osoby", "renta rodzinna po mężu po żonie procent", 85.0, "% świadczenia zmarłej osoby", "DU/2026/1533", "art. 73 ust. 1", "dla jednej osoby uprawnionej – 85 % świadczenia, które przysługiwałoby zmarłemu"),
    ("renta_wdowia", "Renta wdowia: część drugiego świadczenia", "renta wdowia drugie świadczenie procent 25", 25.0, "% drugiego świadczenia", "DU/2026/1533", "art. 95a ust. 1", "przysługującą rentę rodzinną oraz 25 % emerytury"),
    ("cit_maly", "CIT dla małej spółki", "cit spółka zoo mały podatnik 9 procent mała firma", ST["spolka", "cit_proc"], "%", "DU/2026/554", "art. 19 ust. 1 pkt 2 ustawy o CIT", "9 % podstawy opodatkowania od przychodów (dochodów) innych niż z zysków kapitałowych"),
    ("cit", "CIT, zwykła stawka", "cit spółka duża stawka 19 procent", ST["spolka", "cit_zwykly_proc"], "%", "DU/2026/554", "art. 19 ust. 1 pkt 1 ustawy o CIT", "19 % podstawy opodatkowania"),
]

goly = lambda t: re.sub(r"\s+", "", t)


def zapisy(x: float) -> set[str]:
    c = f"{x:.2f}".rstrip("0").rstrip(".").replace(".", ",")
    return {c, f"{x:.2f}".replace(".", ",")}


def zbuduj(akty: Path) -> dict:
    out, bledy = [], []
    for id_, tytul, slowa, wart, jedn, akt, przepis, cytat, *wyl in S:
        tekst = goly((akty / f"{akt.replace('/', '_')}.txt").read_text(encoding="utf-8"))
        if goly(cytat) not in tekst:
            bledy.append(f"{id_}: cytatu nie ma w {akt}")
        if not wyl and not any(re.search(rf"(?<![\d,]){re.escape(z)}(?![\d]|,\d)", re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "", cytat)) for z in zapisy(wart)):
            bledy.append(f"{id_}: liczby {wart} nie ma w cytacie")
        dz, r, p = akt.split("/")
        out.append({"id": id_, "tytul": tytul, "slowa": slowa, "wartosc": round(wart, 2), "jednostka": jedn, "akt": f"{'Dz.U.' if dz == 'DU' else 'M.P.'} {r} poz. {p}", "przepis": przepis, "cytat": cytat,
                    "wyliczenie": wyl[0] if wyl else None, "url": f"https://api.sejm.gov.pl/eli/acts/{akt}/text.pdf"})
    if len({x["id"] for x in out}) != len(out):
        bledy.append("powtórzone id")
    if bledy:
        sys.exit("\n".join(bledy))
    return {"rok": 2027, "opis": "Stawki i limity z cytatem z tekstu aktu. Buduje scripts/zbuduj_stawki_2027.py, nie poprawiaj ręcznie.", "stawki": out}


if __name__ == "__main__":
    tekst = json.dumps(zbuduj(Path(sys.argv[1])), ensure_ascii=False, indent=1) + "\n"
    if "--sprawdz" in sys.argv:
        ok = PLIK.exists() and PLIK.read_text(encoding="utf-8") == tekst
        print("plik aktualny" if ok else "plik jest nieaktualny")
        sys.exit(not ok)
    PLIK.write_text(tekst, encoding="utf-8", newline="\n")
    print(f"stawki z cytatem: {len(S)}")
