/**
 * Polskie reguły finansowe 2020-2027: podatki, ZUS, konta emerytalne, OKI, obligacje, kredyt i giełda.
 * Kwoty w złotych, stopy w procentach (4.4 to 4,4%). Każda funkcja bierze jeden obiekt i zwraca obiekt, a kwoty są zaokrąglone do grosza na samym końcu.
 * Ten sam kod istnieje w Pythonie (packages/py). Zgodność obu wersji sprawdza vectors/golden_2027.json.
 * To obliczenia edukacyjne, bez porady podatkowej i inwestycyjnej.
 */
import { EMERYTURY } from './emerytury.ts'
import { REGULY as DANE } from './reguly.ts'
import { DODATKI } from './dodatki.ts'
import { ODSETKI } from './odsetki.ts'
import { gr, grGora, limitStraty, odliczenieZagranicy, podatekSkali, podstawaOki, progRyczaltu, rataRowna as rata, skladkiEtatu, skladkiPracodawcy, sredniaOki, stawkaOki, stopaZMarza, zaokr, zdejmijFifo, zl, zwrotPpk, type Partia } from './rdzen.ts'

/** '2022_H1' to zasady ze stycznia 2022 r. (17% i ulga dla klasy średniej), 2022 to zasady, według których rozliczono cały rok */
export type Rok = keyof typeof DANE.pit extends infer K ? (K extends `${infer N extends number}` ? N : K) : never
export type UlgaPit0 = 'mlodzi' | 'powrot' | 'rodzina' | 'senior'
export type FormaFirmy = 'skala' | 'liniowy' | 'ryczalt'
export type WariantZus = 'start' | 'preferencyjny' | 'maly_plus' | 'duzy'
export type Raty = 'rowne' | 'malejace'
export type Seria = keyof (typeof DANE)['obligacje']['2027']['serie']
export type Grupa = 'I' | 'II' | 'III'
type Wiersz = readonly [number, number]
interface Pit {
  stawka_1_proc: number; stawka_2_proc: number; prog: number; kwota_zmniejszajaca: number; koszty_etat: number; liniowy_proc: number; limit_zdrowotnej_liniowy: number
  ulga_na_powrot: number; ulga_na_powrot_lat: number; nierejestrowana_okres: string; nierejestrowana_proc_minimalnej: number; placa_minimalna: readonly Wiersz[]
  /** tylko 2020 i 2021: [do jakiej podstawy, kwota na początku przedziału, kwota na końcu] */
  kwota_zmniejszajaca_progi?: readonly (readonly [number, number, number])[]
  zdrowotna_od_podatku_proc?: number; ryczalt_polowa_zdrowotnej?: boolean; ulgi_pit0?: readonly string[]; nierejestrowana_proc_od_miesiaca?: readonly Wiersz[]
  /** od 2022 */
  danina_proc?: number; danina_ponad?: number; dzieci_mies?: readonly number[]; dzieci_limit_dochodu?: Wiersz; najem_proc?: Wiersz; najem_prog?: number; najem_prog_malzonkow?: number
  /** tylko 2022 */
  ulga_klasy_sredniej?: { od: number; srodek: number; do: number; w_gore: Wiersz; w_dol: Wiersz; dzielnik: number }; podatek_hipotetyczny?: string
}
interface Zus {
  emerytalna_proc: number; rentowa_proc: number; chorobowa_proc: number; wypadkowa_proc: number; fundusz_pracy_proc: number; fgsp_proc: number; emerytalna_pracownik_proc: number; rentowa_pracownik_proc: number
  limit_30: number; podstawa_duzy: number; podstawa_preferencyjna: readonly Wiersz[]; zdrowotna_proc: number; zdrowotna_liniowy_proc: number; zdrowotna_min: readonly number[]; srednia_iv_kw: number
  ryczalt_progi: readonly (readonly [number | null, number])[]; zdrowotna_stala?: number; zdrowotna_stala_od_podatku?: number; zdrowotna_rok_podstawa?: number; zdrowotna_wspolpracujaca_proc?: number
}
interface Konta { ike: number; ikze: number; ikze_firma: number; wyplata_ikze_proc: number; ppk_do_zus_proc: number; belka_proc: number }

export const REGULY = DANE

/** Dane spoza zakresu pakietu albo niemożliwe. */
export class BladDanych extends Error {
  override name = 'BladDanych'
}
function wymagaj(warunek: boolean, opis: string): asserts warunek {
  if (!warunek) throw new BladDanych(opis)
}
function r<T>(modul: keyof typeof DANE, rok: number | string): T {
  const d = (DANE[modul] as Record<string, object | undefined>)[String(rok)]
  wymagaj(d !== undefined && Object.keys(d).length > 0, `brak reguł ${modul} na rok ${rok}`)
  return { ...d, ...(DODATKI as Record<string, Record<string, object> | undefined>)[modul]?.[String(rok)] } as T
}
const lataDanych = (modul: keyof typeof DANE): number[] =>
  Object.entries(DANE[modul]).filter(([k, d]) => /^\d+$/.test(k) && Object.keys(d).length > 0).map(([k]) => Number(k)) // klucze liczbowe są w JS zawsze rosnąco
/** zasady z ostatniego roku w danych; z `rok`: z tego roku albo z ostatniego wcześniejszego */
function najnowsze<T>(modul: keyof typeof DANE, rok = Infinity): T {
  const lata = lataDanych(modul).filter((x) => x <= rok)
  wymagaj(lata.length > 0, `brak reguł ${modul} na rok ${rok}`)
  return r<T>(modul, lata.at(-1)!)
}
const OBL = najnowsze<(typeof DANE)['obligacje']['2027']>('obligacje'), KRE = najnowsze<(typeof DANE)['kredyt']['2027']>('kredyt'), COD = najnowsze<(typeof DANE)['codzienne']['2027']>('codzienne')

type Suma = [suma: number, resztka: number]
/** |x| nie większe od sumy; bez resztki zgubionej przy dodawaniu setki rat gubią ułamki grosza */
const dodaj = (s: Suma, x: number) => {
  const t = s[0] + x
  s[1] += s[0] - t + x
  s[0] = t
  return s
}
const sumaRat = (t: readonly number[]) => {
  const s = t.reduce<Suma>(dodaj, [0, 0])
  return s[0] + s[1]
}
/** suma setek rat: najpierw bez śladu po dodawaniu liczb zmiennoprzecinkowych, potem do grosza, żeby równe pół grosza zawsze szło w górę */
const grSumy = (x: number) => gr(zaokr(x, 1e8))
const proc = (x: number) => zaokr(x, 1e4)
/** najwyżej tyle, ile pozwala przepis: do grosza w dół */
const grDol = (x: number) => Math.floor(x * 100 + 1e-6) / 100
const suma = (t: readonly number[]) => t.reduce((a, b) => a + b, 0)
const odMiesiaca = (tabela: readonly Wiersz[], miesiac: number) => {
  wymagaj(miesiac >= 1 && miesiac <= 12, 'miesiąc od 1 do 12')
  let w = tabela[0]![1]
  for (const [od, kwota] of tabela) if (miesiac >= od) w = kwota
  return w
}

// ---------------------------------------------------------------- PIT
const kwotaZmniejszajaca = (p: Pit, podstawa: number): number => {
  if (!p.kwota_zmniejszajaca_progi) return p.kwota_zmniejszajaca
  let od = 0
  for (const [gora, a, b] of p.kwota_zmniejszajaca_progi) {
    if (podstawa <= gora) return a - ((a - b) * Math.max(podstawa - od, 0)) / (gora - od)
    od = gora
  }
  return 0
}
const skala = (p: Pit, podstawa: number): number => podatekSkali(p.kwota_zmniejszajaca_progi ? { ...p, kwota_zmniejszajaca: kwotaZmniejszajaca(p, podstawa) } : p, podstawa)

/** odliczenie od dochodu, tylko zasady ze stycznia 2022 r. */
function klasaSrednia(p: Pit, przychod: number): number {
  const u = p.ulga_klasy_sredniej
  if (!u || przychod < u.od || przychod > u.do) return 0
  const [a, b] = przychod <= u.srodek ? u.w_gore : u.w_dol
  return ((przychod * a) / 100 + b) / u.dzielnik
}
/** `zdrowotna`: część składki odejmowana od podatku; `przychod`: z etatu i firmy (bez kosztów), od niego zależała ulga dla klasy średniej */
function podatek(p: Pit, dochod: number, zdrowotna = 0, przychod = 0): number {
  const w = zl(skala(p, zl(dochod - klasaSrednia(p, przychod))) - zdrowotna)
  if (!p.podatek_hipotetyczny) return w
  const h = r<Pit>('pit', p.podatek_hipotetyczny)
  return klasaSrednia(h, przychod) > 0 ? Math.min(w, podatek(h, dochod, zdrowotna, przychod)) : w
}
function wspolny(p: Pit, da: number, db: number, za: number, zb: number, pa: number, pb: number): number {
  const ulga = Math.max(klasaSrednia(p, pa) + klasaSrednia(p, pb), 2 * klasaSrednia(p, (pa + pb) / 2))
  const w = zl(2 * skala(p, zl((da + db - ulga) / 2)) - za - zb)
  return p.podatek_hipotetyczny ? Math.min(w, wspolny(r<Pit>('pit', p.podatek_hipotetyczny), da, db, za, zb, pa, pb)) : w
}
/** 2020 i 2021: 7,75 z 9 punktów składki zdrowotnej schodziło z podatku */
const odPodatku = (p: Pit, zdrowotna: number): number => gr((zdrowotna * (p.zdrowotna_od_podatku_proc ?? 0)) / 9)

/** `zdrowotna` (zapłacona składka) zmienia podatek tylko w 2020 i 2021, a `przychod` z etatu i firmy tylko w 2022 */
export function pit_skala({ rok, dochod, zdrowotna = 0, przychod = 0 }: { rok: number | string; dochod: number; zdrowotna?: number; przychod?: number }) {
  const p = r<Pit>('pit', rok)
  return { podstawa: zl(dochod - klasaSrednia(p, przychod)), podatek: podatek(p, dochod, odPodatku(p, zdrowotna), przychod) }
}

export function pit_malzonkowie({ rok, dochod_a, dochod_b, zdrowotna_a = 0, zdrowotna_b = 0, przychod_a = 0, przychod_b = 0 }: { rok: number | string; dochod_a: number; dochod_b: number; zdrowotna_a?: number; zdrowotna_b?: number; przychod_a?: number; przychod_b?: number }) {
  const p = r<Pit>('pit', rok), za = odPodatku(p, zdrowotna_a), zb = odPodatku(p, zdrowotna_b)
  wymagaj(Math.min(dochod_a, dochod_b) >= 0, 'dochód nie może być ujemny')
  const osobno = podatek(p, dochod_a, za, przychod_a) + podatek(p, dochod_b, zb, przychod_b)
  const wspolnie = wspolny(p, dochod_a, dochod_b, za, zb, przychod_a, przychod_b)
  return { osobno, wspolnie, zysk: osobno - wspolnie }
}

/** od 2022 składka zmniejsza dochód do limitu, w 2020 i 2021 zmniejszała podatek; `odliczona_zdrowotna` to jedno albo drugie */
export function pit_liniowy({ rok, dochod, zdrowotna = 0 }: { rok: number | string; dochod: number; zdrowotna?: number }) {
  const p = r<Pit>('pit', rok)
  return liniowy(p, dochod, Math.min(zdrowotna, p.limit_zdrowotnej_liniowy), odPodatku(p, zdrowotna))
}
function liniowy(p: Pit, dochod: number, odDochodu: number, minus: number) {
  const podstawa = zl(dochod - odDochodu)
  return { odliczona_zdrowotna: gr(odDochodu + minus), podstawa, podatek: zl((podstawa * p.liniowy_proc) / 100 - minus) }
}

export function pit_ryczalt({ rok, przychod, stawka_proc, spoleczne = 0, zdrowotna = 0 }: { rok: number | string; przychod: number; stawka_proc: number; spoleczne?: number; zdrowotna?: number }) {
  const p = r<Pit>('pit', rok)
  wymagaj(przychod >= 0 && stawka_proc > 0 && stawka_proc <= 17, 'przychód od 0, stawka ryczałtu do 17%')
  return ryczalt(p, przychod, stawka_proc, spoleczne, zdrowotna, odPodatku(p, zdrowotna))
}
function ryczalt(p: Pit, przychod: number, stawka: number, spoleczne: number, zdrowotna: number, minus: number) {
  const podstawa = zl(przychod - spoleczne - (p.ryczalt_polowa_zdrowotnej === false ? 0 : zdrowotna / 2))
  return { podstawa, podatek: zl((podstawa * stawka) / 100 - minus) }
}

/** firma na ryczałcie z ulgą do 85 528 zł: powrot, rodzina (czworo dzieci) albo senior. Ulga dla młodych nie obejmuje firmy. `spoleczne`: składki, które wolno odliczyć */
export function ryczalt_z_ulga({ rok, przychod, stawka_proc, spoleczne = 0, zdrowotna = 0, ulga = 'powrot' }: { rok: number | string; przychod: number; stawka_proc: number; spoleczne?: number; zdrowotna?: number; ulga?: UlgaPit0 }) {
  const p = pitOd2022(rok)
  wymagaj(['powrot', 'rodzina', 'senior'].includes(ulga), 'ta ulga nie obejmuje przychodów z firmy')
  const bez = pit_ryczalt({ rok, przychod, stawka_proc, spoleczne, zdrowotna }).podatek, wolne = Math.min(przychod, p.ulga_na_powrot)
  const z = pit_ryczalt({ rok, przychod: przychod - wolne, stawka_proc, spoleczne, zdrowotna }).podatek
  return { wolne: gr(wolne), pit_bez_ulgi: bez, pit_z_ulga: z, zysk: bez - z }
}

/** etat: pierwsze 85 528 zł przychodu w roku bez PIT, składki od tej części bez odliczenia */
export function ulga_na_powrot({ rok, brutto_mies }: { rok: number | string; brutto_mies: number }) {
  const w = pit_zero({ rok, brutto_mies, ulga: 'powrot' })
  return { ...w, zysk_4_lata: r<Pit>('pit', rok).ulga_na_powrot_lat * w.zysk }
}

/** etat z jedną z ulg po 85 528 zł: mlodzi (do 26 lat, od 2020), powrot, rodzina (czworo dzieci), senior (po wieku emerytalnym bez emerytury), trzy ostatnie od 2022 */
export function pit_zero({ rok, brutto_mies, ulga = 'mlodzi' }: { rok: number | string; brutto_mies: number; ulga?: UlgaPit0 }) {
  const p = r<Pit>('pit', rok), brutto = 12 * brutto_mies
  wymagaj((p.ulgi_pit0 ?? ['mlodzi', 'powrot', 'rodzina', 'senior']).includes(ulga), `nie ma takiej ulgi w roku ${rok}`)
  const bez = etat_rok({ rok, brutto_mies }).pit, wolne = Math.min(brutto, p.ulga_na_powrot), reszta = brutto - wolne
  const s = skladkiEtat(rok, brutto), w = skladkiEtat(rok, wolne), spol = s[0] + s[1] - w[0] - w[1]
  const z = podatek(p, reszta - spol - Math.min(p.koszty_etat, reszta), odPodatku(p, ((reszta - spol) * 9) / 100), reszta)
  return { pit_bez_ulgi: bez, pit_z_ulga: z, zysk: bez - z }
}

type PitOd2022 = Pit & Required<Pick<Pit, 'danina_proc' | 'danina_ponad' | 'dzieci_mies' | 'dzieci_limit_dochodu' | 'najem_proc' | 'najem_prog' | 'najem_prog_malzonkow'>>
/** stałe z pliku dodatki */
interface PitDodatki { rzeczy_miesiecy: number; najem_powiazany_proc?: number; mieszkanie_proc: number; mieszkanie_lat: number; mieszkanie_cele_lat: number; mieszkanie_ceny_proc: readonly number[] }
function pitOd2022(rok: number | string): PitOd2022 {
  const p = r<Pit>('pit', rok)
  wymagaj(p.danina_proc !== undefined, `te przepisy są w pakiecie od 2022 roku, nie dla: ${rok}`)
  return p as PitOd2022
}

/** samotny rodzic na skali: podwójny podatek od połowy dochodu (od 2022); `zysk` to różnica do zwykłego rozliczenia */
export function pit_rodzic({ rok, dochod }: { rok: number | string; dochod: number }) {
  const p = pitOd2022(rok)
  wymagaj(dochod >= 0, 'dochód nie może być ujemny')
  const sam = podatek(p, dochod), razem = zl(2 * skala(p, zl(dochod / 2)))
  return { podatek: razem, zysk: sam - razem }
}

/** 4% od nadwyżki ponad milion złotych. `dochod`: razem z etatu, firmy (skala, liniowy) i giełdy, po odjęciu składek, które odliczasz, a od 2027 także strat z poprzednich lat (art. 30h ust. 2) */
export function danina_solidarnosciowa({ rok, dochod }: { rok: number | string; dochod: number }) {
  const p = pitOd2022(rok), podstawa = zl(dochod - p.danina_ponad)
  return { podstawa, danina: zl((podstawa * p.danina_proc) / 100) }
}

/** dzieci przez cały rok. `podatek`: przed ulgą, `skladki`: społeczne i zdrowotne z zeznania (limit zwrotu), `dochod` liczy się tylko przy jednym dziecku.
 * `z_malzonkiem`: małżonkowie albo samotny rodzic (limit 112 000 zł); false: rodzice bez ślubu (56 000 zł) */
export function ulga_na_dzieci({ rok, dzieci, podatek: t, skladki, dochod = 0, z_malzonkiem = true }: { rok: number | string; dzieci: number; podatek: number; skladki: number; dochod?: number; z_malzonkiem?: boolean }) {
  const p = pitOd2022(rok)
  wymagaj(dzieci >= 1 && Number.isInteger(dzieci) && Math.min(t, skladki) >= 0, 'co najmniej jedno dziecko, podatek i składki od 0')
  let suma = 0
  if (dzieci > 1 || dochod <= p.dzieci_limit_dochodu[z_malzonkiem ? 0 : 1]) for (let i = 0; i < dzieci; i++) suma += p.dzieci_mies[Math.min(i, 3)]!
  const ulga = gr(12 * suma), odliczone = Math.min(ulga, t), zwrot = Math.min(gr(ulga - odliczone), skladki)
  return { ulga, od_podatku: gr(odliczone), zwrot: gr(zwrot), przepada: gr(ulga - odliczone - zwrot) }
}


/** przychody z roku objęte ulgami do 85 528 zł: do 26 lat, na powrót, dla rodzin 4+ i dla pracujących seniorów. Limit jest jeden na osobę, także gdy pasuje kilka ulg */
export function limit_pit0({ rok, mlodzi = 0, powrot = 0, rodzina = 0, senior = 0 }: { rok: number | string; mlodzi?: number; powrot?: number; rodzina?: number; senior?: number }) {
  const limit = pitOd2022(rok).ulga_na_powrot
  wymagaj(Math.min(mlodzi, powrot, rodzina, senior) >= 0, 'przychód nie może być ujemny')
  const razem = gr(mlodzi + powrot + rodzina + senior), wolne = Math.min(razem, limit)
  return { zwolnione: gr(wolne), opodatkowane: gr(razem - wolne), zostalo_limitu: gr(limit - wolne) }
}

/** wydatki na ocieplenie, okna, pompę ciepła itp. we własnym domu, do 53 000 zł na osobę. `odliczono`: to, co z limitu wykorzystały wcześniejsze lata.
 * `na_kolejne_lata`: nadwyżka ponad dochód, do odliczenia przez 6 lat od końca roku pierwszego wydatku */
export function ulga_termomodernizacyjna({ rok, dochod, wydatki, dotacja = 0, odliczono = 0, forma = 'skala' }: { rok: number | string; dochod: number; wydatki: number; dotacja?: number; odliczono?: number; forma?: 'skala' | 'liniowy' }) {
  const p = pitOd2022(rok)
  wymagaj(Math.min(wydatki, dotacja, odliczono) >= 0 && dotacja <= wydatki && (forma === 'skala' || forma === 'liniowy'), 'kwoty od 0, dotacja nie większa niż wydatki, forma: skala albo liniowy')
  const wolno = Math.min(gr(wydatki - dotacja), Math.max(gr(r<{ termo_limit: number }>('pit', rok).termo_limit - odliczono), 0)), odl = Math.min(wolno, Math.max(gr(dochod), 0))
  const f = (x: number) => (forma === 'skala' ? podatek(p, x) : liniowy(p, x, 0, 0).podatek)
  return { odliczenie: gr(odl), mniej_podatku: f(dochod) - f(dochod - odl), na_kolejne_lata: gr(wolno - odl) }
}

/** cały rok na etacie, rozliczany osobno: ulga do 85 528 zł (`pit0`: mlodzi, powrot, rodzina, senior albo brak), potem IKZE i termomodernizacja od dochodu,
 * na końcu ulga na dzieci od podatku ze zwrotem do wysokości składek */
export function pit_etat_z_ulgami({ rok, brutto_mies, pit0 = null, dzieci = 0, ikze = 0, termo = 0, z_malzonkiem = true, dochod_malzonka = 0, skladki_malzonka = 0 }: { rok: number | string; brutto_mies: number; pit0?: UlgaPit0 | null; dzieci?: number; ikze?: number; termo?: number; z_malzonkiem?: boolean; dochod_malzonka?: number; skladki_malzonka?: number }) {
  const p = pitOd2022(rok), brutto = 12 * brutto_mies
  wymagaj(brutto_mies > 0 && (pit0 === null || ['mlodzi', 'powrot', 'rodzina', 'senior'].includes(pit0)) && dzieci >= 0 && Number.isInteger(dzieci) && Math.min(ikze, termo, dochod_malzonka, skladki_malzonka) >= 0, 'pensja ponad 0, pozostałe kwoty od 0, ulga z listy')
  wymagaj(pit0 !== 'rodzina' || dzieci >= 4, 'ulga dla rodzin 4+ wymaga co najmniej czworga dzieci')
  const wolne = pit0 ? Math.min(brutto, p.ulga_na_powrot) : 0, s = skladkiEtat(rok, brutto), w = skladkiEtat(rok, wolne), reszta = brutto - wolne, wszystkie = s[0] + s[1]
  const dochod = Math.max(gr(reszta - (wszystkie - w[0] - w[1]) - Math.min(p.koszty_etat, reszta)), 0)
  const odlIkze = Math.min(ikze, limity_kont({ rok }).ikze, dochod), odlTermo = Math.min(termo, r<{ termo_limit: number }>('pit', rok).termo_limit, gr(dochod - odlIkze))
  const t = podatek(p, gr(dochod - odlIkze - odlTermo), 0, reszta), skladki = gr(wszystkie + ((brutto - wszystkie) * 9) / 100) + skladki_malzonka
  // do limitu przy jednym dziecku liczy się dochód przed odliczeniem IKZE i termomodernizacji (art. 27f ust. 2a)
  const u = dzieci ? ulga_na_dzieci({ rok, dzieci, podatek: t, skladki: gr(skladki), dochod: gr(dochod + dochod_malzonka), z_malzonkiem }) : { od_podatku: 0, zwrot: 0, przepada: 0 }
  const bez = etat_rok({ rok, brutto_mies }).pit, doZaplaty = zl(t - u.od_podatku)
  return {
    dochod, ikze_odliczone: gr(odlIkze), termo_odliczone: gr(odlTermo), termo_na_kolejne_lata: gr(Math.min(termo, r<{ termo_limit: number }>('pit', rok).termo_limit) - odlTermo), podatek_przed_ulga_na_dzieci: t,
    dzieci_od_podatku: u.od_podatku, dzieci_zwrot: u.zwrot, dzieci_przepada: u.przepada, podatek: doZaplaty, pit_bez_ulg: bez, zysk: gr(bez - doZaplaty + u.zwrot),
  }
}

/** 50% przychodu z praw autorskich po odjęciu składek, do limitu równego progowi skali. `bez_pit`: przychód zwolniony w tym roku ulgą (młodzi, powrót, 4+, senior), zmniejsza ten limit */
export function koszty_autorskie({ rok, przychod, spoleczne = 0, bez_pit = 0 }: { rok: number | string; przychod: number; spoleczne?: number; bez_pit?: number }) {
  const p = pitOd2022(rok)
  wymagaj(przychod >= 0 && spoleczne >= 0 && spoleczne <= przychod && bez_pit >= 0, 'przychód od 0, składki nie większe niż przychód')
  const polowa = (przychod - spoleczne) / 2, limit = Math.max(p.prog - bez_pit, 0)
  return { koszty: gr(Math.min(polowa, limit)), limit: gr(limit), ponad_limit: gr(Math.max(polowa - limit, 0)) }
}

/** najem prywatny: 8,5% i 12,5% od nadwyżki. `malzonkowie`: cały najem rozlicza jedno z nich po złożeniu oświadczenia.
 * `powiazany`: cały przychód płaci firma powiązana z Tobą, np. Twoja spółka; od 2027 nadwyżka ma wtedy stawkę 15% */
export function ryczalt_najmu({ rok, przychod, malzonkowie = false, powiazany = false }: { rok: number | string; przychod: number; malzonkowie?: boolean; powiazany?: boolean }) {
  const p = pitOd2022(rok)
  wymagaj(przychod >= 0, 'przychód od 0')
  const podstawa = zl(przychod), prog = malzonkowie ? p.najem_prog_malzonkow : p.najem_prog, ponad = (powiazany ? r<PitDodatki>('pit', rok).najem_powiazany_proc : undefined) ?? p.najem_proc[1]
  return { podstawa, podatek: zl((Math.min(podstawa, prog) * p.najem_proc[0] + Math.max(podstawa - prog, 0) * ponad) / 100) }
}

/**
 * Prywatna sprzedaż mieszkania, domu albo działki. Po pięciu latach od końca roku nabycia podatku nie ma, wcześniej jest 19% od dochodu.
 * `za_darmo`: mieszkanie ze spadku albo z darowizny. W `koszty_nabycia` wpisz wtedy, ile zapłacił spadkodawca, a przy darowiźnie zapłacony od niej podatek; te kwoty nie rosną o wskaźniki GUS.
 * Przy spadku `rok_nabycia` to rok, w którym mieszkanie kupił spadkodawca.
 * `cele`: ile z przychodu wydasz na własne cele mieszkaniowe. Zwolniona jest taka część dochodu, jaką częścią przychodu są te wydatki.
 * `bez_podatku_od`: pierwszy rok, w którym sprzedaż jest bez podatku; `cele_do`: ostatni rok na wydanie pieniędzy.
 */
export function sprzedaz_mieszkania({ rok, przychod, rok_nabycia, koszty_nabycia = 0, naklady = 0, koszty_sprzedazy = 0, cele = 0, amortyzacja = 0, za_darmo = false }: { rok: number; przychod: number; rok_nabycia: number; koszty_nabycia?: number; naklady?: number; koszty_sprzedazy?: number; cele?: number; amortyzacja?: number; za_darmo?: boolean }) {
  pitOd2022(rok)
  const p = r<PitDodatki>('pit', rok)
  wymagaj(Math.min(przychod, koszty_nabycia, naklady, koszty_sprzedazy, cele, amortyzacja) >= 0 && przychod > koszty_sprzedazy && Number.isInteger(rok_nabycia) && rok_nabycia <= rok, 'kwoty od 0, cena wyższa niż koszty sprzedaży, rok nabycia nie późniejszy niż rok sprzedaży')
  const naReke = gr(przychod - koszty_sprzedazy), daty = { bez_podatku_od: rok_nabycia + p.mieszkanie_lat + 1, cele_do: rok + p.mieszkanie_cele_lat }
  if (rok >= daty.bez_podatku_od) return { przychod: naReke, koszty: 0, dochod: 0, zwolnione: 0, podstawa: 0, podatek: 0, podatek_bez_ulgi: 0, ...daty }
  const ceny = za_darmo ? [] : p.mieszkanie_ceny_proc.slice(p.mieszkanie_ceny_proc.length - Math.max(rok - rok_nabycia - 1, 0))
  const koszty = gr(koszty_nabycia * ceny.reduce((m, c) => m * (1 + c / 100), 1) + naklady), dochod = Math.max(gr(naReke - koszty + amortyzacja), 0)
  const zwolnione = gr((dochod * Math.min(cele, naReke)) / naReke), podstawa = zl(dochod - zwolnione), t = p.mieszkanie_proc / 100
  return { przychod: naReke, koszty, dochod, zwolnione, podstawa, podatek: zl(podstawa * t), podatek_bez_ulgi: zl(zl(dochod) * t), ...daty }
}

/** przychód z miesiąca (do 2025) albo z kwartału (od 2026); przy limicie kwartalnym `miesiac` to dowolny miesiąc kwartału */
export function nierejestrowana({ rok, przychod, miesiac = 1 }: { rok: number | string; przychod: number; miesiac?: number }) {
  const p = r<Pit>('pit', rok), limit = gr((odMiesiaca(p.placa_minimalna, miesiac) * odMiesiaca(p.nierejestrowana_proc_od_miesiaca ?? [[1, p.nierejestrowana_proc_minimalnej]], miesiac)) / 100)
  return { limit, okres: p.nierejestrowana_okres, bez_rejestracji: przychod <= limit, ponad_limit: gr(Math.max(przychod - limit, 0)) }
}

/**
 * Cały rok bez rejestrowania firmy. `przychody`: miesiąc po miesiącu, od stycznia, najwyżej 12 kwot. `inny_dochod`: np. z etatu, po kosztach i składkach.
 * `limit_przekroczony_w`: numer pierwszego miesiąca, w którym przychód przeszedł ponad limit (do 2025 roku limit był na miesiąc, od 2026 jest na kwartał), albo 0. Od tego dnia to już firma: dochodzą rejestracja i składki ZUS, których tu nie ma.
 * `podatek`: o ile rośnie podatek na skali przez tę działalność.
 */
export function nierejestrowana_rok({ rok, przychody, koszty = 0, inny_dochod = 0 }: { rok: number | string; przychody: readonly number[]; koszty?: number; inny_dochod?: number }) {
  wymagaj(przychody.length >= 1 && przychody.length <= 12 && Math.min(...przychody, koszty, inny_dochod) >= 0, 'od 1 do 12 miesięcy, kwoty od 0')
  const kwartal = r<Pit>('pit', rok).nierejestrowana_okres === 'kwartał'
  const przekroczony = przychody.findIndex((x, i) => !nierejestrowana({ rok, przychod: kwartal ? grSumy(sumaRat(przychody.slice(i - (i % 3), i + 1))) : x, miesiac: i + 1 }).bez_rejestracji) + 1
  const przychod = gr(sumaRat(przychody)), dochod = Math.max(gr(przychod - koszty), 0)
  const podatek = pit_skala({ rok, dochod: gr(inny_dochod + dochod) }).podatek - pit_skala({ rok, dochod: inny_dochod }).podatek
  return { przychod, limit_przekroczony_w: przekroczony, dochod, podatek, na_reke: gr(przychod - koszty - podatek) }
}

/**
 * Prywatna sprzedaż rzeczy: sztabki albo monety ze złota, banknotów obcej waluty, auta, zegarka. `kupno` i `sprzedaz` to dni w zapisie RRRR-MM-DD.
 * Po pół roku od końca miesiąca zakupu podatku nie ma. Wcześniej dochód dolicza się do pensji i rozlicza na skali, a straty nie odliczysz od niczego.
 * Nie dotyczy złota w ETF (to `pit38`), kryptowalut (`krypto_rok`) ani handlu, który jest już działalnością. Waluta na koncie to nie rzecz i pakiet jej nie rozstrzyga.
 * `bez_podatku_od`: pierwszy dzień, w którym sprzedaż jest bez podatku. `podatek`: o ile rośnie podatek na skali.
 */
export function sprzedaz_rzeczy({ kupno, sprzedaz, cena, koszt = 0, naklady = 0, koszty_sprzedazy = 0, inny_dochod = 0 }: { kupno: string; sprzedaz: string; cena: number; koszt?: number; naklady?: number; koszty_sprzedazy?: number; inny_dochod?: number }) {
  wymagaj(dobryDzien(kupno) <= dobryDzien(sprzedaz) && Math.min(cena, koszt, naklady, koszty_sprzedazy, inny_dochod) >= 0, 'zakup przed sprzedażą, kwoty od 0')
  const rok = Number(sprzedaz.slice(0, 4)), { rzeczy_miesiecy } = pitOd2022(rok) as PitOd2022 & PitDodatki
  const bez_podatku_od = new Date(Date.UTC(Number(kupno.slice(0, 4)), Number(kupno.slice(5, 7)) + rzeczy_miesiecy, 1)).toISOString().slice(0, 10)
  const bez_podatku = sprzedaz >= bez_podatku_od, zysk = gr(cena - koszty_sprzedazy - koszt - naklady), dochod = bez_podatku ? 0 : Math.max(zysk, 0)
  const podatek = pit_skala({ rok, dochod: gr(inny_dochod + dochod) }).podatek - pit_skala({ rok, dochod: inny_dochod }).podatek
  return { bez_podatku_od, bez_podatku, zysk, dochod, podatek, na_reke: gr(cena - koszty_sprzedazy - podatek) }
}

// ---------------------------------------------------------------- ZUS i zdrowotna
function skladkiEtat(rok: number | string, brutto: number): [number, number] {
  const { emerytalnaRentowa, chorobowa } = skladkiEtatu(r<Zus>('zus_zdrowotna', rok), brutto)
  return [emerytalnaRentowa, chorobowa]
}

/** 12 równych pensji i ewentualna premia; podstawowe koszty, bez PPK i ulg. `wymiar` 0.8 to 4/5 etatu. */
export function etat_rok({ rok, brutto_mies, wymiar = 1, premia = 0 }: { rok: number | string; brutto_mies: number; wymiar?: number; premia?: number }) {
  const p = r<Pit>('pit', rok), z = r<Zus>('zus_zdrowotna', rok)
  wymagaj(brutto_mies > 0 && wymiar > 0 && wymiar <= 1 && premia >= 0, 'pensja powyżej 0, wymiar do 1')
  const brutto = 12 * brutto_mies * wymiar + premia, [er, ch] = skladkiEtat(rok, brutto)
  const zdr = ((brutto - er - ch) * z.zdrowotna_proc) / 100, pit = podatek(p, brutto - er - ch - p.koszty_etat, odPodatku(p, zdr), brutto)
  return { brutto: gr(brutto), emerytalna_rentowa: gr(er), chorobowa: gr(ch), zdrowotna: gr(zdr), pit, netto: gr(brutto - er - ch - zdr - pit), koszt_firmy: gr(brutto + skladkiPracodawcy(z, brutto)) }
}

/** składki społeczne przedsiębiorcy za jeden miesiąc; maly_plus: połowa średniego dochodu z zeszłego roku */
export function zus_firma({ rok, wariant = 'duzy', miesiac = 1, chorobowa = true, sredni_dochod = 0 }: { rok: number | string; wariant?: WariantZus; miesiac?: number; chorobowa?: boolean; sredni_dochod?: number }) {
  const z = r<Zus>('zus_zdrowotna', rok), p = r<Pit>('pit', rok)
  wymagaj(['start', 'preferencyjny', 'maly_plus', 'duzy'].includes(wariant), 'nieznany wariant ZUS')
  const podstawa = wariant === 'start' ? 0 : wariant === 'duzy' ? z.podstawa_duzy : wariant === 'preferencyjny' ? odMiesiaca(z.podstawa_preferencyjna, miesiac)
    : Math.min(Math.max(gr(sredni_dochod / 2), z.podstawa_preferencyjna[0]![1]), z.podstawa_duzy)
  const s = (stopa: number) => gr((podstawa * stopa) / 100)
  const w = { emerytalna: s(z.emerytalna_proc), rentowa: s(z.rentowa_proc), wypadkowa: s(z.wypadkowa_proc), chorobowa: chorobowa ? s(z.chorobowa_proc) : 0,
    fundusz_pracy: podstawa >= odMiesiaca(p.placa_minimalna, miesiac) ? s(z.fundusz_pracy_proc) : 0 }
  return { podstawa, ...w, razem: gr(suma(Object.values(w))) }
}

/** składka za miesiąc. skala i liniowy: `kwota` to dochód z miesiąca; ryczałt: przychód od początku roku bez składek społecznych. W 2020 i 2021 jedna kwota dla każdego */
export function zdrowotna_firma({ rok, forma, kwota, miesiac = 12 }: { rok: number | string; forma: FormaFirmy; kwota: number; miesiac?: number }) {
  const z = r<Zus>('zus_zdrowotna', rok)
  wymagaj(['skala', 'liniowy', 'ryczalt'].includes(forma) && miesiac >= 1 && miesiac <= 12, 'nieznana forma albo miesiąc')
  if (z.zdrowotna_stala !== undefined) return { skladka: z.zdrowotna_stala }
  if (forma === 'ryczalt') {
    return { skladka: gr((gr((z.srednia_iv_kw * progRyczaltu(z.ryczalt_progi, kwota)) / 100) * z.zdrowotna_proc) / 100) }
  }
  const stopa = forma === 'skala' ? z.zdrowotna_proc : z.zdrowotna_liniowy_proc
  return { skladka: Math.max(gr((Math.max(kwota, 0) * stopa) / 100), z.zdrowotna_min[miesiac === 1 ? 0 : 1]!) }
}

/**
 * Roczne rozliczenie składki zdrowotnej z firmy. `kwota`: dochód za rok przy skali i podatku liniowym, a przychód bez składek społecznych przy ryczałcie. `wplacone`: suma składek z miesięcy.
 * Przy skali i podatku liniowym rok składkowy trwa od lutego do stycznia, a najniższą podstawę wyznacza płaca minimalna z 1 lutego razy liczba miesięcy.
 * Przy ryczałcie próg wybiera przychód z całego roku, więc po przekroczeniu 60 000 albo 300 000 zł dopłacasz także za wcześniejsze miesiące.
 */
export function zdrowotna_rok({ rok, forma, kwota, wplacone = 0, miesiecy = 12 }: { rok: number | string; forma: FormaFirmy; kwota: number; wplacone?: number; miesiecy?: number }) {
  const z = r<Zus>('zus_zdrowotna', rok)
  wymagaj(z.zdrowotna_rok_podstawa !== undefined && ['skala', 'liniowy', 'ryczalt'].includes(forma) && Number.isInteger(miesiecy) && miesiecy >= 1 && miesiecy <= 12 && wplacone >= 0, 'rok od 2022, znana forma, od 1 do 12 miesięcy')
  let podstawa: number, skladka: number
  if (forma === 'ryczalt') {
    wymagaj(kwota >= 0, 'przychód od 0')
    podstawa = gr(gr((z.srednia_iv_kw * progRyczaltu(z.ryczalt_progi, kwota)) / 100) * miesiecy)
    skladka = gr((podstawa * z.zdrowotna_proc) / 100)
  } else {
    const najnizsza = gr(z.zdrowotna_rok_podstawa! * miesiecy)
    podstawa = Math.max(gr(kwota), najnizsza)
    skladka = forma === 'skala' ? gr((podstawa * z.zdrowotna_proc) / 100) : Math.max(gr((Math.max(kwota, 0) * z.zdrowotna_liniowy_proc) / 100), gr((najnizsza * z.zdrowotna_proc) / 100))
  }
  return { podstawa, skladka, doplata: gr(Math.max(skladka - wplacone, 0)), zwrot: gr(Math.max(wplacone - skladka, 0)) }
}

export type TytulZdrowotnej = 'karta' | 'wspolnik' | 'wspolpracujaca' | 'zlecenie'
/**
 * Składka zdrowotna za miesiąc poza zwykłą firmą. `tytul`:
 * `karta`: karta podatkowa, 9% płacy minimalnej z 1 stycznia; `wspolnik`: jedyny wspólnik spółki z o.o. albo wspólnik spółki jawnej, komandytowej i partnerskiej, 9% przeciętnej pensji w firmach;
 * `wspolpracujaca`: osoba z rodziny pomagająca w firmie, 9% z 75% tej pensji; `zlecenie`: 9% od `podstawa`, czyli kwoty brutto po odjęciu składek społecznych.
 */
export function zdrowotna_inna({ rok, tytul, podstawa = 0 }: { rok: number | string; tytul: TytulZdrowotnej; podstawa?: number }) {
  const z = r<Zus>('zus_zdrowotna', rok)
  wymagaj(z.zdrowotna_wspolpracujaca_proc !== undefined && ['karta', 'wspolnik', 'wspolpracujaca', 'zlecenie'].includes(tytul) && podstawa >= 0, 'rok od 2022, znany tytuł, podstawa od 0')
  const p = tytul === 'karta' ? r<Pit>('pit', rok).placa_minimalna[0]![1] : tytul === 'wspolnik' ? z.srednia_iv_kw : tytul === 'zlecenie' ? gr(podstawa) : gr((z.srednia_iv_kw * z.zdrowotna_wspolpracujaca_proc!) / 100)
  return { podstawa: p, skladka: gr((p * z.zdrowotna_proc) / 100) }
}

/** cały rok na jednej formie. Składki społeczne i Fundusz Pracy są kosztem; zdrowotna z dochodu rocznego, nie niższa niż suma najniższych miesięcznych */
export function firma_rok({ rok, forma, przychod, koszty = 0, zus = 'duzy', stawka_proc = 12, chorobowa = true }: { rok: number | string; forma: FormaFirmy; przychod: number; koszty?: number; zus?: WariantZus; stawka_proc?: number; chorobowa?: boolean }) {
  const z = r<Zus>('zus_zdrowotna', rok), p = r<Pit>('pit', rok), minus = 12 * (z.zdrowotna_stala_od_podatku ?? 0)
  wymagaj(przychod > 0 && koszty >= 0 && ['skala', 'liniowy', 'ryczalt'].includes(forma), 'przychód powyżej 0 i znana forma')
  const mies = Array.from({ length: 12 }, (_, i) => zus_firma({ rok, wariant: zus, miesiac: i + 1, chorobowa }))
  const fp = suma(mies.map((m) => m.fundusz_pracy)), spol = suma(mies.map((m) => m.razem)) - fp
  let zdr: number, pit: number
  if (forma === 'ryczalt') {
    zdr = 12 * zdrowotna_firma({ rok, forma, kwota: przychod - spol }).skladka
    pit = ryczalt(p, przychod, stawka_proc, spol, zdr, minus).podatek
  } else {
    const dochod = przychod - koszty - spol - fp, stopa = forma === 'skala' ? z.zdrowotna_proc : z.zdrowotna_liniowy_proc
    zdr = z.zdrowotna_stala !== undefined ? 12 * z.zdrowotna_stala : Math.max(gr((Math.max(dochod, 0) * stopa) / 100), z.zdrowotna_min[0]! + 11 * z.zdrowotna_min[1]!)
    pit = forma === 'skala' ? podatek(p, dochod, minus, przychod - koszty) : liniowy(p, dochod, Math.min(zdr, p.limit_zdrowotnej_liniowy), minus).podatek
  }
  return { spoleczne: gr(spol), fundusz_pracy: gr(fp), zdrowotna: gr(zdr), pit, netto: gr(przychod - koszty - spol - fp - zdr - pit) }
}

export type ProfilLat = { rodzaj: 'etat'; brutto_mies: number } | { rodzaj: 'firma'; forma: FormaFirmy; przychod_mies: number; koszty_mies?: number; zus?: WariantZus; stawka_proc?: number }
/** ta sama umowa w kolejnych latach. `realnie` to kwota na rękę w cenach z roku `ceny_z` (GUS); null, gdy GUS nie podał jeszcze cen. Bez `lata`: wszystkie lata z danych, bez `ceny_z`: ostatni rok z cenami */
export function porownaj_lata({ profil, lata = lataDanych('pit'), ceny_z = lataDanych('ceny').filter((x) => (DANE.ceny as Record<string, { indeks: number | null }>)[x]!.indeks !== null).at(-1)! }: { profil: ProfilLat; lata?: readonly (number | string)[]; ceny_z?: number | string }) {
  wymagaj(['etat', 'firma'].includes(profil.rodzaj) && lata.length > 0, 'rodzaj: etat albo firma, co najmniej jeden rok')
  const cel = r<{ indeks: number | null }>('ceny', ceny_z).indeks
  wymagaj(cel !== null, `GUS nie podał jeszcze cen za ${ceny_z}`)
  return { ceny_z, lata: lata.map((rok) => {
    let w: { netto: number; zdrowotna: number; pit: number }, skladki: number
    if (profil.rodzaj === 'etat') {
      const e = etat_rok({ rok, brutto_mies: profil.brutto_mies })
      w = e; skladki = e.emerytalna_rentowa + e.chorobowa
    } else {
      const f = firma_rok({ rok, forma: profil.forma, przychod: 12 * profil.przychod_mies, koszty: 12 * (profil.koszty_mies ?? 0), zus: profil.zus ?? 'duzy', stawka_proc: profil.stawka_proc ?? 12 })
      w = f; skladki = f.spoleczne + f.fundusz_pracy
    }
    const ceny = r<{ indeks: number | null }>('ceny', rok).indeks
    return { rok, na_reke: w.netto, na_reke_mies: gr(w.netto / 12), skladki: gr(skladki), zdrowotna: w.zdrowotna, pit: w.pit, realnie: ceny === null ? null : gr((w.netto * cel) / ceny) }
  }) }
}

// ---------------------------------------------------------------- IKE, IKZE, PPK
export function limity_kont({ rok, firma = false }: { rok: number | string; firma?: boolean }) {
  const k = r<Konta>('konta_emerytalne', rok), ikze = firma ? k.ikze_firma : k.ikze
  return { ike: k.ike, ikze, razem: gr(k.ike + ikze) }
}

export function ulga_ikze({ rok, dochod, wplata, forma = 'skala', firma = false }: { rok: number | string; dochod: number; wplata: number; forma?: 'skala' | 'liniowy'; firma?: boolean }) {
  wymagaj(wplata >= 0 && ['skala', 'liniowy'].includes(forma), 'wpłata od 0, forma: skala albo liniowy')
  const odl = Math.min(wplata, limity_kont({ rok, firma }).ikze, Math.max(dochod, 0))
  const f = (x: number) => (forma === 'skala' ? pit_skala({ rok, dochod: x }) : pit_liniowy({ rok, dochod: x })).podatek
  return { odliczenie: gr(odl), mniej_podatku: f(dochod) - f(dochod - odl) }
}

export function wyplata_ikze({ rok, wartosc }: { rok: number | string; wartosc: number }) {
  const podatek = zl((zl(wartosc) * r<Konta>('konta_emerytalne', rok).wyplata_ikze_proc) / 100)
  return { podatek, na_reke: gr(wartosc - podatek) }
}

/** likwidacja przed czasem: cała kwota dolicza się do dochodu na skali */
export function zwrot_ikze({ rok, wartosc, inny_dochod }: { rok: number | string; wartosc: number; inny_dochod: number }) {
  const wiecej = pit_skala({ rok, dochod: inny_dochod + wartosc }).podatek - pit_skala({ rok, dochod: inny_dochod }).podatek
  return { wiecej_podatku: wiecej, na_reke: gr(wartosc - wiecej) }
}

export function zwrot_ike({ rok, wartosc, wplaty, wyplacasz }: { rok: number | string; wartosc: number; wplaty: number; wyplacasz?: number }) {
  const k = r<Konta>('konta_emerytalne', rok), ile = wyplacasz ?? wartosc
  wymagaj(ile > 0 && ile <= wartosc && wplaty >= 0, 'wypłata od 0 do wartości konta')
  const dochod = Math.max(ile - (wplaty * ile) / wartosc, 0), podatek = zl((zl(gr(dochod)) * k.belka_proc) / 100)
  return { dochod: gr(dochod), podatek, na_reke: gr(ile - podatek) }
}

export function ppk_miesiac({ rok, brutto_mies, pracownik_proc = 2, firma_proc = 1.5, stawka_pit_proc = 12 }: { rok: number | string; brutto_mies: number; pracownik_proc?: number; firma_proc?: number; stawka_pit_proc?: number }) {
  r<Konta>('konta_emerytalne', rok)
  wymagaj(pracownik_proc >= 0.5 && pracownik_proc <= 4 && firma_proc >= 1.5 && firma_proc <= 4, 'wpłata pracownika 0,5-4%, firmy 1,5-4%')
  const ja = gr((brutto_mies * pracownik_proc) / 100), firma = gr((brutto_mies * firma_proc) / 100), podatek = gr((firma * stawka_pit_proc) / 100)
  return { pracownik: ja, firma, podatek_od_wplaty_firmy: podatek, nizsza_wyplata: gr(ja + podatek) }
}

/** pieniądze z PPK przed 60. urodzinami: 30% części firmy do ZUS, dopłaty wracają do państwa, 19% od zysku */
export function ppk_zwrot({ rok, pracownik, pracownik_wplaty, firma, firma_wplaty, panstwo = 0 }: { rok: number | string; pracownik: number; pracownik_wplaty: number; firma: number; firma_wplaty: number; panstwo?: number }) {
  const k = r<Konta>('konta_emerytalne', rok), w = zwrotPpk(k.ppk_do_zus_proc, pracownik, pracownik_wplaty, firma, firma_wplaty)
  const doZus = gr(w.doZus), podatek = zl((zl(w.zysk) * k.belka_proc) / 100)
  return { do_zus: doZus, do_panstwa: gr(panstwo), podatek, na_reke: gr(pracownik + firma - doZus - podatek) }
}

// ---------------------------------------------------------------- OKI
/** [[liczba dni, wartość każdego dnia], ...]; dzielisz przez wszystkie dni roku, także te przed otwarciem konta */
export function oki_srednia({ odcinki, dni_roku = 365 }: { odcinki: readonly Wiersz[]; dni_roku?: number }) {
  wymagaj(suma(odcinki.map(([d]) => d)) <= dni_roku && odcinki.every(([d, w]) => d >= 0 && w >= 0), 'za dużo dni albo liczba ujemna')
  return { srednia: gr(sredniaOki(suma(odcinki.map(([d, w]) => d * w)), dni_roku)) }
}

export function oki_stawka({ rok, stopa_ref_proc = 0 }: { rok: number; stopa_ref_proc?: number }) {
  return { stawka_proc: stawkaOki(najnowsze('oki', rok), rok, stopa_ref_proc) }
}

/** średnie wartości z roku: oszczędności (limit 25 000 zł), inwestycje kwalifikowane (razem 100 000 zł), fundusze bez zwolnienia */
export function oki_podatek({ rok, oszczednosci = 0, inwestycje = 0, bez_zwolnienia = 0, stopa_ref_proc = 0 }: { rok: number; oszczednosci?: number; inwestycje?: number; bez_zwolnienia?: number; stopa_ref_proc?: number }) {
  const { stawka_proc } = oki_stawka({ rok, stopa_ref_proc })
  wymagaj(Math.min(oszczednosci, inwestycje, bez_zwolnienia) >= 0, 'średnia wartość nie może być ujemna')
  const w = podstawaOki(najnowsze('oki', rok), oszczednosci, inwestycje, bez_zwolnienia), podstawa = zl(w.podstawa)
  return { stawka_proc, zwolnione: gr(w.oszczednosci + w.inwestycje), podstawa, podatek: zl((podstawa * stawka_proc) / 100) }
}

// ---------------------------------------------------------------- obligacje
interface DaneSerii { wyplata: string; pierwsza_proc: number; marza_pp: number; oplata: number }
const seria = (kod: Seria): DaneSerii => {
  wymagaj(Object.hasOwn(OBL.serie, kod), 'nieznana seria')
  return OBL.serie[kod]
}

/** okres 1 = pierwszy. `wskaznik_proc`: inflacja GUS (COI, EDO, ROS, ROD) albo stopa NBP (ROR, DOR). Bez podanych warunków: oferta z grudnia 2026 */
export function oprocentowanie_obligacji({ kod, okres, wskaznik_proc = 0, pierwsza_proc, marza_pp }: { kod: Seria; okres: number; wskaznik_proc?: number; pierwsza_proc?: number; marza_pp?: number }) {
  const s = seria(kod)
  wymagaj(okres >= 1, 'okres od 1')
  if (okres === 1 || kod === 'OTS' || kod === 'TOS') return { proc: pierwsza_proc ?? s.pierwsza_proc }
  return { proc: proc(stopaZMarza(wskaznik_proc, marza_pp ?? s.marza_pp)) }
}

/**
 * Ile dostaniesz za `sztuki` obligacji. `stopy_proc`: oprocentowanie kolejnych rozpoczętych okresów (OTS jeden, ROR i DOR miesiące, reszta lata).
 * `czesc_okresu`: jaka część ostatniego okresu minęła (1 = cały; 61/365 = 61 dni roku). `do_konca`: wykup w terminie, bez opłaty.
 * Odsetki z jednej sztuki do grosza, podatek do grosza w górę od całej wypłaty, jak w listach emisyjnych i Ordynacji.
 * `kupony` to odsetki na rękę wypłacone wcześniej, `na_reke` to kwota w dniu wykupu.
 */
export function obligacje_na_reke({ kod, sztuki, stopy_proc, czesc_okresu = 1, do_konca = false, oplata, bez_podatku = false, dni = 90 }: { kod: Seria; sztuki: number; stopy_proc: readonly number[]; czesc_okresu?: number; do_konca?: boolean; oplata?: number; bez_podatku?: boolean; dni?: number }) {
  const s = seria(kod), belka = bez_podatku ? 0 : OBL.belka_proc / 100
  wymagaj(sztuki >= 1 && stopy_proc.length >= 1 && czesc_okresu > 0 && czesc_okresu <= 1, 'co najmniej jedna sztuka i jeden okres')
  const pelny = czesc_okresu === 1, ostatnia = stopy_proc.at(-1)!
  let kupony = 0, narosle: number, pierwszy = stopy_proc.length === 1 && !pelny
  if (kod === 'OTS') narosle = do_konca ? gr((stopy_proc[0]! * dni) / 365) : 0
  else if (s.wyplata === 'wykup') {
    let w = 100
    for (const x of stopy_proc.slice(0, -1)) w *= 1 + x / 100
    narosle = gr(w * (1 + (ostatnia * czesc_okresu) / 100) - 100)
    pierwszy = true // opłata nigdy nie przekracza narosłych odsetek
  } else {
    const dziel = s.wyplata === 'miesiac' ? 12 : 1
    for (const x of pelny ? stopy_proc : stopy_proc.slice(0, -1)) {
      const k = sztuki * gr(x / dziel)
      kupony += k - grGora(k * belka)
    }
    narosle = pelny ? 0 : gr((ostatnia / dziel) * czesc_okresu)
  }
  let op = do_konca || kod === 'OTS' ? 0 : (oplata ?? s.oplata)
  if (pierwszy) op = Math.min(op, narosle)
  const dochod = sztuki * (narosle - op), podatek = dochod > 0 ? grGora(dochod * belka) : 0
  return { odsetki_sztuki: narosle, oplata_sztuki: gr(op), podatek, kupony: gr(kupony), na_reke: gr(100 * sztuki + dochod - podatek), razem: gr(100 * sztuki + dochod - podatek + kupony) }
}

const DZIEN = 86_400_000
function wielkanoc(rok: number): number {
  const c = (x: number, y: number) => Math.floor(x / y)
  const a = rok % 19, b = c(rok, 100), cc = rok % 100, d = c(b, 4), e = b % 4, g = c(8 * b + 13, 25), h = (19 * a + b - d - g + 15) % 30, i = c(cc, 4), k = cc % 4
  const m = (32 + 2 * e + 2 * i - h - k) % 7, n = c(a + 11 * h + 22 * m, 451), x = h + m - 7 * n + 114
  return Date.UTC(rok, c(x, 31) - 1, (x % 31) + 1)
}
const SWIETA = new Set(['1-1', '1-6', '5-1', '5-3', '8-15', '11-1', '11-11', '12-25', '12-26'])
function roboczy(t: number): boolean {
  const d = new Date(t), rok = d.getUTCFullYear(), dm = `${d.getUTCMonth() + 1}-${d.getUTCDate()}`, w = wielkanoc(rok)
  return d.getUTCDay() % 6 !== 0 && !SWIETA.has(dm) && !(dm === '12-24' && rok >= 2025) && t !== w + DZIEN && t !== w + 60 * DZIEN
}

/** ROR i DOR: z którego dnia bierze się stopę NBP dla okresu odsetkowego zaczynającego się w tym miesiącu (dziesiąty dzień roboczy przed pierwszym dniem miesiąca) */
export function dzien_stopy_nbp({ rok, miesiac }: { rok: number; miesiac: number }) {
  wymagaj(miesiac >= 1 && miesiac <= 12 && rok >= 2022 && rok <= 2100, 'rok od 2022, miesiąc od 1 do 12')
  let t = Date.UTC(rok, miesiac - 1, 1)
  for (let n = 0; n < 10; ) {
    t -= DZIEN
    if (roboczy(t)) n++
  }
  return { dzien: new Date(t).toISOString().slice(0, 10) }
}

// ---------------------------------------------------------------- kredyt
export interface DaneKredytu { kwota: number; proc: number; miesiecy: number; raty?: Raty }
interface Nadplaty { nadplata_mies?: number; nadplata_raz?: number; po_miesiacu?: number; tryb?: 'okres' | 'rata' }

function splacaj({ kwota, proc: p, miesiecy, raty = 'rowne', nadplata_mies = 0, nadplata_raz = 0, po_miesiacu = 0, tryb = 'okres' }: DaneKredytu & Nadplaty) {
  wymagaj(kwota > 0 && p >= 0 && miesiecy >= 1 && ['rowne', 'malejace'].includes(raty) && ['okres', 'rata'].includes(tryb), 'błędne dane kredytu')
  const i = p / 1200, stala = rata(kwota, p, miesiecy), kapital = kwota / miesiecy
  let saldo = nadplata_raz && po_miesiacu === 0 ? Math.max(kwota - nadplata_raz, 0) : kwota
  const out: { rata: number; odsetki: number; saldo: number }[] = [], s: Suma = [saldo, 0]
  while (saldo > 0.005 && out.length < miesiecy) {
    const zostalo = miesiecy - out.length, odsetki = saldo * i
    let x = raty === 'rowne' ? (tryb === 'rata' ? rata(saldo, p, zostalo) : stala) : odsetki + (tryb === 'rata' ? saldo / zostalo : kapital)
    x = Math.min(x, saldo + odsetki)
    dodaj(s, odsetki - x)
    saldo = s[0] + s[1]
    const n = out.length + 1
    dodaj(s, -Math.min(saldo, nadplata_mies + (po_miesiacu && n === po_miesiacu ? nadplata_raz : 0)))
    saldo = s[0] + s[1]
    out.push({ rata: x, odsetki, saldo })
  }
  return out
}

/** `po_miesiacu` 0 = jednorazowa nadpłata od razu. `tryb`: okres (ta sama rata, krócej) albo rata (niższa rata, ten sam okres) */
export function kredyt(d: DaneKredytu & Nadplaty) {
  const h = splacaj(d), b = splacaj({ kwota: d.kwota, proc: d.proc, miesiecy: d.miesiecy, raty: d.raty ?? 'rowne' })
  const ods = sumaRat(h.map((x) => x.odsetki)), ods0 = sumaRat(b.map((x) => x.odsetki))
  return { pierwsza_rata: gr(b[0]!.rata), ostatnia_rata: gr(h.at(-1)?.rata ?? 0), odsetki_bez_nadplaty: grSumy(ods0), odsetki: grSumy(ods), oszczednosc: grSumy(ods0 - ods), miesiecy: h.length, miesiecy_krocej: b.length - h.length }
}

export function saldo_kredytu({ po, ...d }: DaneKredytu & { po: number }) {
  wymagaj(po >= 1 && po <= d.miesiecy, 'po ilu ratach: od 1 do końca kredytu')
  const h = splacaj(d)
  return { saldo: grSumy(h[po - 1]!.saldo), splacone_odsetki: grSumy(sumaRat(h.slice(0, po).map((x) => x.odsetki))) }
}

/** suma rat w cenach z dnia wzięcia kredytu, przy stałej inflacji rocznej */
export function koszt_realny({ inflacja_proc, ...d }: DaneKredytu & { inflacja_proc: number }) {
  const h = splacaj(d), m = (1 + inflacja_proc / 100) ** (1 / 12), razem = sumaRat(h.map((x) => x.rata)), realnie = sumaRat(h.map((x, n) => x.rata / m ** (n + 1)))
  return { suma_rat: grSumy(razem), suma_realnie: grSumy(realnie), koszt: grSumy(razem - d.kwota), koszt_realny: grSumy(realnie - d.kwota) }
}

/** najwyższa rekompensata przy zmiennej stopie: do 36 miesięcy, najwyżej 3% nadpłaty i roczne odsetki od niej; w ostatnim roku umowy odsetki tylko do jej końca. `stala_stopa`: trwa okres stałej stopy, ustawa nie podaje kwoty (granicą są koszty banku, art. 40 ust. 6 i 7), więc wynik to null */
export function rekompensata_banku(d: { nadplata: number; proc: number; miesiecy_od_umowy: number; miesiecy_do_konca?: number; stala_stopa?: false }): { najwyzej: number }
export function rekompensata_banku(d: { nadplata: number; proc: number; miesiecy_od_umowy: number; miesiecy_do_konca?: number; stala_stopa?: boolean }): { najwyzej: number | null }
export function rekompensata_banku({ nadplata, proc: p, miesiecy_od_umowy, miesiecy_do_konca = 12, stala_stopa = false }: { nadplata: number; proc: number; miesiecy_od_umowy: number; miesiecy_do_konca?: number; stala_stopa?: boolean }) {
  wymagaj(miesiecy_do_konca >= 0, 'miesiące od 0')
  if (stala_stopa) return { najwyzej: null }
  return { najwyzej: miesiecy_od_umowy <= KRE.rekompensata_miesiecy ? gr(Math.min((nadplata * KRE.rekompensata_proc) / 100, (nadplata * p * Math.min(miesiecy_do_konca, 12)) / 1200)) : 0 }
}

// ---------------------------------------------------------------- giełda
export interface Transakcja { data: string; typ: 'kupno' | 'sprzedaz'; papier: string; ilosc: number; cena: number; kurs?: number; prowizja?: number; rachunek?: string }
export interface Strata { rok: number; kwota: number; odliczono?: number; jednorazowo?: boolean }
type Gielda = (typeof DANE)['gielda']['2027']

const odliczStraty = (g: Gielda, rok: number, dochod: number, straty: readonly Strata[]): number =>
  [...straty].sort((a, b) => a.rok - b.rok).filter((s) => rok - s.rok >= 1 && rok - s.rok <= g.strata_lat)
    .reduce((o, s) => o + Math.max(Math.min(limitStraty(g, s.kwota, s.odliczono ?? 0, s.jednorazowo ?? false), dochod - o), 0), 0)

/** FIFO osobno dla rachunku i papieru */
export function pit38({ rok, transakcje, straty = [] }: { rok: number; transakcje: readonly Transakcja[]; straty?: readonly Strata[] }) {
  const g = r<Gielda>('gielda', rok), kolejki = new Map<string, Partia[]>(), lata = (t: Transakcja) => Number(t.data.slice(0, 4))
  let przychod = 0, koszty = 0
  for (const t of transakcje.filter((x) => lata(x) <= rok).sort((a, b) => (a.data < b.data ? -1 : a.data > b.data ? 1 : 0))) {
    const { ilosc: n, cena, kurs = 1, prowizja = 0 } = t
    wymagaj(['kupno', 'sprzedaz'].includes(t.typ) && n > 0 && cena >= 0 && kurs > 0 && prowizja >= 0, 'błędna transakcja')
    const klucz = `${t.rachunek ?? ''}|${t.papier}`, partie = kolejki.get(klucz) ?? []
    kolejki.set(klucz, partie)
    if (t.typ === 'kupno') {
      partie.push({ sztuk: n, koszt: ((n * cena + prowizja) * kurs) / n })
      continue
    }
    const s = zdejmijFifo(partie, n), koszt = prowizja * kurs + s.koszt
    wymagaj(s.brak <= 1e-9, 'sprzedaż bez wcześniejszego zakupu')
    for (const x of s.zdjete) partie[x.nr]!.sztuk = x.zostaje
    kolejki.set(klucz, partie.filter((x) => x.sztuk > 1e-9))
    if (lata(t) === rok) {
      przychod += n * cena * kurs
      koszty += koszt
    }
  }
  const dochod = przychod - koszty, odliczono = odliczStraty(g, rok, dochod, straty)
  const podstawa = zl(dochod - odliczono)
  return { przychod: gr(przychod), koszty: gr(koszty), dochod: gr(Math.max(dochod, 0)), strata: gr(Math.max(-dochod, 0)), odliczona_strata: gr(odliczono), podstawa, podatek: zl((podstawa * g.podatek_proc) / 100) }
}

/**
 * Kryptowaluty w PIT-38. `przychod`: wymiana na złote, euro, towar albo usługę; zamiany jednej kryptowaluty na drugą nie wpisujesz. `koszty`: wszystko, co w tym roku wydałeś na zakup i prowizje, nawet gdy nic nie sprzedałeś.
 * Nadwyżka kosztów przechodzi na następny rok bez limitu lat, ale tylko w zeznaniu, które składasz. Nie łączy się jej ze stratą z akcji.
 * `z_poprzednich_lat`: nadwyżka kosztów z zeznania za poprzedni rok.
 */
export function krypto_rok({ rok, przychod = 0, koszty = 0, z_poprzednich_lat = 0 }: { rok: number | string; przychod?: number; koszty?: number; z_poprzednich_lat?: number }) {
  wymagaj(Math.min(przychod, koszty, z_poprzednich_lat) >= 0, 'kwoty od 0')
  const razem = gr(koszty + z_poprzednich_lat), podstawa = zl(przychod - razem)
  return { przychod: gr(przychod), koszty: razem, dochod: gr(Math.max(przychod - razem, 0)), na_nastepny_rok: gr(Math.max(razem - przychod, 0)), podstawa, podatek: zl((podstawa * r<Gielda>('gielda', rok).podatek_proc) / 100) }
}

/** Kilka lat kryptowalut po kolei. `lata`: lista {rok, przychod, koszty}, każdy rok raz; rok, którego brakuje w środku, liczy się jako zero. `bez_przenoszenia`: podatek, gdyby nie wpisywać kosztów w latach bez sprzedaży. */
export function krypto_lata({ lata }: { lata: readonly { rok: number; przychod?: number; koszty?: number }[] }) {
  const w = [...lata].sort((a, b) => a.rok - b.rok)
  wymagaj(w.length > 0 && new Set(w.map((x) => x.rok)).size === w.length && w.every((x) => Number.isInteger(x.rok)), 'co najmniej jeden rok, każdy raz')
  let zostaje = 0, podatek = 0, bez_przenoszenia = 0
  const out = w.map(({ rok, przychod = 0, koszty = 0 }) => {
    const k = krypto_rok({ rok, przychod, koszty, z_poprzednich_lat: zostaje })
    zostaje = k.na_nastepny_rok
    podatek += k.podatek
    bez_przenoszenia += krypto_rok({ rok, przychod, koszty }).podatek
    return { rok, dochod: k.dochod, podatek: k.podatek, na_nastepny_rok: zostaje }
  })
  return { lata: out, podatek, bez_przenoszenia, na_nastepny_rok: zostaje }
}

/** dywidenda z zagranicy; odliczasz podatek pobrany u źródła, ale nie więcej niż stawka z umowy z tym krajem i 19% */
export function dywidenda({ rok, kwota, kurs = 1, pobrano_proc = 0, umowa_proc, kraj }: { rok: number; kwota: number; kurs?: number; pobrano_proc?: number; umowa_proc?: number; kraj?: string }) {
  const g = r<Gielda>('gielda', rok), stawka = umowa_proc ?? (kraj === undefined ? undefined : (g.dywidendy_umowa_proc as Record<string, number>)[kraj])
  wymagaj(stawka !== undefined || pobrano_proc === 0, 'podaj stawkę z umowy podatkowej z krajem spółki')
  const b = kwota * kurs, pobrano = (b * pobrano_proc) / 100, odl = odliczenieZagranicy(b, pobrano_proc, stawka ?? 0, g.podatek_proc), doplata = zl((b * g.podatek_proc) / 100 - odl)
  return { brutto: gr(b), pobrano: gr(pobrano), odliczenie: gr(odl), doplata, na_reke: gr(b - pobrano - doplata) }
}

export interface Dywidenda { kwota: number; pobrano_proc?: number; umowa_proc?: number; kraj?: string; kurs?: number }

/**
 * Cały PIT-38: zysk albo strata ze sprzedaży i dywidendy z zagranicy z jednego roku. Strata ze sprzedaży nie zmniejsza podatku od dywidend.
 * Bez formularza W-8BEN Stany Zjednoczone pobierają 30%, a w Polsce odliczysz tylko 15% z umowy. Reszta to `przepada`.
 * Podatek od wszystkich dywidend zaokrągla się raz, dlatego suma może się różnić o złotówkę od liczenia każdej osobno funkcją `dywidenda`.
 */
export function pit38_rok({ rok, wynik = 0, straty = [], dywidendy = [] }: { rok: number; wynik?: number; straty?: readonly Strata[]; dywidendy?: readonly Dywidenda[] }) {
  const g = r<Gielda>('gielda', rok), t = g.podatek_proc, zysk = gr(Math.max(wynik, 0)), odliczono = odliczStraty(g, rok, zysk, straty), podstawa = zl(zysk - odliczono)
  const suma = (x: readonly number[]) => gr(sumaRat(x))
  const wiersze = dywidendy.map(({ kwota, pobrano_proc = 0, umowa_proc, kraj, kurs = 1 }) => {
    const stawka = umowa_proc ?? (kraj === undefined ? undefined : (g.dywidendy_umowa_proc as Record<string, number>)[kraj]), b = kwota * kurs
    wymagaj(kwota >= 0 && kurs > 0 && pobrano_proc >= 0 && pobrano_proc <= 100 && (stawka !== undefined || pobrano_proc === 0), 'kwota od 0, a przy podatku pobranym za granicą stawka z umowy z tym krajem')
    return [gr(b), gr((b * pobrano_proc) / 100), gr(odliczenieZagranicy(b, pobrano_proc, stawka ?? 0, t))] as const
  })
  const b = suma(wiersze.map((x) => x[0])), u = suma(wiersze.map((x) => x[1])), o = suma(wiersze.map((x) => x[2]))
  const odZysku = zl((podstawa * t) / 100), odDywidend = zl(Math.max(gr((b * t) / 100) - o, 0))
  return {
    zysk, strata_na_kolejne_lata: gr(Math.max(-wynik, 0)), odliczona_strata: gr(odliczono), podatek_od_zysku: odZysku, dywidendy: b, pobrano_za_granica: u, odliczenie: o, przepada: gr(u - o),
    podatek_od_dywidend: odDywidend, podatek: odZysku + odDywidend,
  }
}

// ---------------------------------------------------------------- codzienne
export function wzrost_cen({ procenty }: { procenty: readonly number[] }) {
  const w = procenty.reduce((a, p) => a * (1 + p / 100), 1)
  return { proc: proc(100 * (w - 1)), z_10000: gr(10000 * w), warte_10000: gr(10000 / w) }
}

export function zysk_realny({ nominalnie_proc, inflacja_proc, belka = true }: { nominalnie_proc: number; inflacja_proc: number; belka?: boolean }) {
  const n = nominalnie_proc * (1 - (belka && nominalnie_proc > 0 ? COD.belka_proc / 100 : 0))
  return { po_podatku_proc: proc(n), realnie_proc: proc(100 * ((1 + n / 100) / (1 + inflacja_proc / 100) - 1)) }
}

/** wpłata na początku miesiąca; stopa i opłata roczna rozłożone na miesiące */
export function odkladanie({ wplata_mies, lata, stopa_proc, oplata_proc = 0, start = 0 }: { wplata_mies: number; lata: number; stopa_proc: number; oplata_proc?: number; start?: number }) {
  const m = ((1 + stopa_proc / 100) * (1 - oplata_proc / 100)) ** (1 / 12)
  let s = start
  for (let i = 0; i < 12 * lata; i++) s = (s + wplata_mies) * m
  return { wplacone: gr(start + 12 * lata * wplata_mies), na_koniec: gr(s) }
}

/** rzeczywista roczna stopa kredytu z równymi ratami co miesiąc */
export function rrso({ kwota, rata: x, liczba_rat }: { kwota: number; rata: number; liczba_rat: number }) {
  wymagaj(kwota > 0 && x * liczba_rat >= kwota, 'suma rat nie może być niższa od kwoty')
  let a = 0, b = 10000
  const wartosc = (s: number) => {
    let v = 0
    for (let k = 1; k <= liczba_rat; k++) v += x / (1 + s) ** (k / 12)
    return v
  }
  wymagaj(wartosc(b) <= kwota, 'RRSO powyżej 1 000 000%, sprawdź kwotę i ratę')
  for (let i = 0; i < 200; i++) {
    const s = (a + b) / 2
    if (wartosc(s) > kwota) a = s
    else b = s
  }
  return { rrso_proc: proc(100 * a) }
}

export function odsetki_maksymalne({ stopa_ref_proc }: { stopa_ref_proc: number }) {
  return { proc: proc(2 * (stopa_ref_proc + COD.odsetki_ustawowe_ponad_nbp_pp)) }
}

/** `najblizsi_zgloszona`: grupa zerowa, zgłoszenie w 6 miesięcy i przelew, gdy to pieniądze */
export function darowizna({ kwota, grupa = 'I', najblizsi_zgloszona = false }: { kwota: number; grupa?: Grupa; najblizsi_zgloszona?: boolean }) {
  wymagaj(Object.hasOwn(COD.darowizny, grupa) && kwota >= 0, 'grupa I, II albo III')
  const d = COD.darowizny[grupa], podstawa = zl(Math.max(kwota - d.kwota_wolna, 0))
  let podatek = 0
  for (const [od, staly, p] of d.skala) if (podstawa > od) podatek = staly + ((podstawa - od) * p) / 100
  return najblizsi_zgloszona ? { podstawa: 0, podatek: 0 } : { podstawa, podatek: zl(podatek) }
}

const KTO = {
  malzonek: 'I', dziecko: 'I', wnuk: 'I', rodzic: 'I', dziadek: 'I', rodzenstwo: 'I', pasierb: 'I', ojczym: 'I', macocha: 'I', ziec: 'I', synowa: 'I', tesc: 'I',
  dziecko_rodzenstwa: 'II', rodzenstwo_rodzica: 'II', malzonek_rodzenstwa: 'II', rodzenstwo_malzonka: 'II', malzonek_wnuka: 'II', obcy: 'III',
} as const satisfies Record<string, Grupa>
export type Kto = keyof typeof KTO

/**
 * Podatek od jednego spadku albo jednej darowizny. `kto`: kim jesteś dla osoby, od której dostajesz: malzonek, dziecko, wnuk, rodzic, dziadek, rodzenstwo, pasierb, ojczym, macocha, ziec, synowa, tesc, dziecko_rodzenstwa, rodzenstwo_rodzica, malzonek_rodzenstwa, rodzenstwo_malzonka, malzonek_wnuka albo obcy.
 * `wczesniej`: co dostałeś od tej samej osoby, lista {rok, kwota, podatek}. Liczy się ten rok i pięć poprzednich; starsze pozycje funkcja pomija.
 * Najbliższa rodzina nie płaci nic, gdy suma mieści się w kwocie wolnej albo gdy zgłosisz nabycie w pół roku na SD-Z2 (`zgloszona`); przy akcie notarialnym (`notariusz`) zgłoszenia nie trzeba. Pieniądze z darowizny (`pieniadze`) muszą wtedy przyjść przelewem albo przekazem (`przelew`). Bez tego płacisz jak grupa I.
 * `mieszkanie_m2`: powierzchnia mieszkania, gdy `kwota` to jego wartość, a Ty spełniasz warunki art. 16, m.in. mieszkasz w nim pięć lat i nie masz innego. Bez podatku jest wtedy 110 m2. W grupie II tylko przy spadku, a w III tylko przy spadku po osobie, którą opiekowałeś się co najmniej dwa lata na podstawie umowy.
 * Funkcja nie liczy stawki 20% za darowiznę ujawnioną dopiero przy kontroli.
 */
export function spadek_darowizna({ rok, kwota, kto, dlugi = 0, wczesniej = [], spadek = false, zgloszona = false, notariusz = false, pieniadze = false, przelew = false, mieszkanie_m2 = 0 }: { rok: number; kwota: number; kto: Kto; dlugi?: number; wczesniej?: readonly { rok: number; kwota: number; podatek?: number }[]; spadek?: boolean; zgloszona?: boolean; notariusz?: boolean; pieniadze?: boolean; przelew?: boolean; mieszkanie_m2?: number }) {
  wymagaj(Object.hasOwn(KTO, kto), 'nieznana osoba: ' + Object.keys(KTO).join(', '))
  const grupa = KTO[kto], g = r<typeof COD>('codzienne', rok).darowizny[grupa]
  wymagaj(Math.min(kwota, dlugi, mieszkanie_m2) >= 0 && wczesniej.every((w) => w.rok <= rok && w.kwota >= 0 && (w.podatek ?? 0) >= 0), 'kwoty od 0, wcześniejsze lata nie późniejsze niż ten rok')
  wymagaj(mieszkanie_m2 === 0 || grupa === 'I' || spadek, 'ulga na mieszkanie w grupie II i III jest tylko przy spadku')
  const bylo = wczesniej.filter((w) => w.rok >= rok - 5), dawne = sumaRat(bylo.map((w) => w.kwota)), czysta = Math.max(kwota - dlugi, 0)
  const razem = gr(dawne + czysta), ponad = razem > g.kwota_wolna
  const najblizsi = grupa === 'I' && !['ziec', 'synowa', 'tesc'].includes(kto) // są w grupie I, ale nie ma ich w art. 4a
  const zwolniona = najblizsi && ponad && (zgloszona || notariusz) && (spadek || !pieniadze || przelew)
  const doPodatku = gr(dawne + (mieszkanie_m2 > 0 ? (czysta * Math.max(mieszkanie_m2 - 110, 0)) / mieszkanie_m2 : czysta)), podstawa = zwolniona ? 0 : zl(doPodatku - g.kwota_wolna)
  let nalezny = 0
  for (const [od, staly, p] of g.skala) if (podstawa > od) nalezny = staly + ((podstawa - od) * p) / 100
  return { grupa, razem_z_5_lat: razem, kwota_wolna: g.kwota_wolna, trzeba_zglosic: najblizsi && ponad && !notariusz, zwolniona, podstawa, podatek: zl(zl(nalezny) - sumaRat(bylo.map((w) => w.podatek ?? 0))) }
}

/** Ostatni dzień na zgłoszenie w urzędzie skarbowym: 6 miesięcy na SD-Z2, 1 miesiąc na SD-3. `dzien`: dzień darowizny, a przy spadku dzień uprawomocnienia się postanowienia sądu albo zarejestrowania aktu u notariusza. Sobota i święto przesuwają termin na następny dzień roboczy. */
export function termin_zgloszenia({ dzien, miesiecy = 6 }: { dzien: string; miesiecy?: number }) {
  const rok = Number(dobryDzien(dzien).slice(0, 4)), m = Number(dzien.slice(5, 7)) - 1 + miesiecy
  wymagaj(Number.isInteger(miesiecy) && miesiecy >= 1 && miesiecy <= 12 && rok >= 2020 && rok <= 2100, 'dzień od 2020 do 2100 roku, od 1 do 12 miesięcy')
  let t = Math.min(Date.UTC(rok, m, Number(dzien.slice(8))), Date.UTC(rok, m + 1, 0)) // bez takiego dnia w miesiącu: jego ostatni dzień
  while (!roboczy(t)) t += DZIEN
  return { ostatni_dzien: new Date(t).toISOString().slice(0, 10) }
}

interface Rodzina { dzieci?: number; malzonek?: boolean; rodzice?: number; rodzenstwo?: number }
/** udział jednej osoby jako [licznik, mianownik]; art. 931-933 Kodeksu cywilnego */
function udzialy({ dzieci = 0, malzonek = false, rodzice = 0, rodzenstwo = 0 }: Rodzina): Record<'malzonek' | 'dziecko' | 'rodzic' | 'rodzenstwo', [number, number]> {
  wymagaj([dzieci, rodzice, rodzenstwo].every((x) => Number.isInteger(x) && x >= 0) && rodzice <= 2 && (malzonek || dzieci + rodzice + rodzenstwo > 0), 'liczby osób od 0, rodziców najwyżej dwoje, ktoś musi dziedziczyć')
  const nic: [number, number] = [0, 1]
  if (dzieci > 0) return { malzonek: malzonek ? [1, Math.min(dzieci + 1, 4)] : nic, dziecko: !malzonek ? [1, dzieci] : dzieci < 3 ? [1, dzieci + 1] : [3, 4 * dzieci], rodzic: nic, rodzenstwo: nic }
  if (rodzice + rodzenstwo === 0) return { malzonek: [1, 1], dziecko: nic, rodzic: nic, rodzenstwo: nic }
  const n = malzonek ? 4 : 2 // tyle części, z których po jednej przypada na każde z rodziców
  return { malzonek: malzonek ? [1, 2] : nic, dziecko: nic, rodzic: rodzice === 0 ? nic : [rodzice === 1 && rodzenstwo === 0 ? 2 : 1, n], rodzenstwo: rodzenstwo > 0 && rodzice < 2 ? [2 - rodzice, n * rodzenstwo] : nic }
}

/**
 * Kto ile dziedziczy bez testamentu: kwota na jedną osobę z każdej grupy. `majatek`: spadek po odjęciu długów. Przy małżeństwie ze wspólnym majątkiem połowa należy do żyjącego małżonka i do spadku nie wchodzi.
 * `dzieci`: licz też dziecko, które zmarło wcześniej i zostawiło swoje dzieci; one dzielą jego część. Tak samo `rodzenstwo`. `rodzice`: ilu żyje.
 */
export function dziedziczenie({ majatek, ...rodzina }: { majatek: number } & Rodzina) {
  wymagaj(majatek >= 0, 'majątek od 0')
  const u = udzialy(rodzina), ile = ([a, b]: [number, number]) => gr((majatek * a) / b)
  return { malzonek: ile(u.malzonek), dziecko: ile(u.dziecko), rodzic: ile(u.rodzic), rodzenstwo: ile(u.rodzenstwo) }
}

/**
 * Ile należy się bliskiej osobie pominiętej w testamencie. `kto`: dziecko, malzonek, rodzic; rodzeństwu zachowek się nie należy. Rodzicowi tylko wtedy, gdy zmarły nie miał dzieci.
 * Zwykle to połowa tego, co dałoby dziedziczenie bez testamentu, a `dwie_trzecie` tego udziału dostaje małoletnie dziecko albo wnuk i osoba trwale niezdolna do pracy.
 * `majatek`: spadek po odjęciu długów. `darowizny`: te, które dolicza się do spadku, razem z darowizną dla tej osoby. `otrzymane`: co ta osoba już dostała w darowiźnie, spadku albo zapisie. `dzieli_na`: ile wnuków dzieli część zmarłego dziecka.
 * W liczbie osób pomiń tych, którzy zostali wydziedziczeni albo zrzekli się dziedziczenia, a zostaw tych, którzy spadek odrzucili.
 */
export function zachowek({ majatek, kto, darowizny = 0, otrzymane = 0, dwie_trzecie = false, dzieli_na = 1, ...rodzina }: { majatek: number; kto: 'dziecko' | 'malzonek' | 'rodzic'; darowizny?: number; otrzymane?: number; dwie_trzecie?: boolean; dzieli_na?: number } & Rodzina) {
  wymagaj(['dziecko', 'malzonek', 'rodzic'].includes(kto) && Math.min(majatek, darowizny, otrzymane) >= 0 && Number.isInteger(dzieli_na) && dzieli_na >= 1 && (dzieli_na === 1 || kto === 'dziecko'), 'dziecko, malzonek albo rodzic, kwoty od 0')
  const [x, y] = udzialy(rodzina)[kto]
  wymagaj(x > 0, 'tej osobie zachowek się nie należy')
  const a = x * (dwie_trzecie ? 2 : 1), b = y * dzieli_na * (dwie_trzecie ? 3 : 2), nwd = (p: number, q: number): number => (q === 0 ? p : nwd(q, p % q)), n = nwd(a, b)
  const podstawa = gr(majatek + darowizny), kwota = gr((podstawa * a) / b)
  return { licznik: a / n, mianownik: b / n, podstawa, zachowek: kwota, do_zaplaty: gr(Math.max(kwota - otrzymane, 0)) }
}

export function emerytura({ kapital, miesiecy_zycia }: { kapital: number; miesiecy_zycia: number }) {
  wymagaj(miesiecy_zycia > 0, 'liczba miesięcy powyżej 0')
  return { brutto: gr(kapital / miesiecy_zycia) }
}

/** Emerytura po waloryzacjach: `kapital` (stan na 31 stycznia) rośnie raz o wskaźnik roczny, a składki zapisane później o kolejne wskaźniki kwartalne. `nowsze[i]` pierwszy raz rosną w kwartale `kwartalne_proc[i]`. Wskaźnik poniżej zera liczy się jako zero */
export function emerytura_z_konta({ kapital, roczna_proc, miesiecy_zycia, nowsze = [], kwartalne_proc = [] }: { kapital: number; roczna_proc: number; miesiecy_zycia: number; nowsze?: number[]; kwartalne_proc?: number[] }) {
  wymagaj(kapital >= 0 && miesiecy_zycia > 0 && nowsze.length === kwartalne_proc.length && nowsze.every((x) => x >= 0), 'kwoty od 0, tyle samo składek i wskaźników kwartalnych')
  const konto = gr((kapital * (100 + Math.max(roczna_proc, 0))) / 100)
  const nowe = nowsze.reduce((s, x, i) => gr(((s + x) * (100 + Math.max(kwartalne_proc[i]!, 0))) / 100), 0)
  return { konto: gr(konto + nowe), brutto: gr(gr(konto + nowe) / miesiecy_zycia) }
}

const dobryDzien = (x: unknown): string => {
  const t = typeof x === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(x) ? Date.parse(x + 'T00:00:00Z') : NaN
  wymagaj(!Number.isNaN(t) && new Date(t).toISOString().slice(0, 10) === x, 'dzień w zapisie RRRR-MM-DD')
  return x as string
}

/** kwota, która obowiązywała tego dnia; nowe wchodzą 1 marca */
function odMarca(lista: readonly { od: string; kwota: number }[], dzien: string): number {
  const kwoty = lista.filter((x) => x.od <= dzien)
  wymagaj(kwoty.length > 0, `brak kwoty na dzień ${dzien}`)
  return kwoty[kwoty.length - 1]!.kwota
}

function najnizsza(dzien: string, podana?: number): number {
  wymagaj(podana !== undefined || dzien <= EMERYTURY.najnizsza_do, 'najniższej emerytury na ten dzień jeszcze nie ogłoszono, podaj ją sam')
  wymagaj(podana === undefined || podana > 0, 'najniższa emerytura powyżej 0')
  return podana ?? odMarca(EMERYTURY.najnizsza_emerytura, dzien)
}

/**
 * Przez ile miesięcy ZUS dzieli składki. `dzien`: dzień złożenia wniosku. Tablica obowiązuje od 1 kwietnia do 31 marca.
 * `dzien_wieku_emerytalnego`: dzień 60. urodzin kobiety albo 65. urodzin mężczyzny. Z tablicy z tego dnia korzystasz, gdy daje wyższą emeryturę.
 */
export function tablica_gus({ dzien, wiek_lat, wiek_miesiecy = 0, dzien_wieku_emerytalnego }: { dzien: string; wiek_lat: number; wiek_miesiecy?: number; dzien_wieku_emerytalnego?: string }) {
  const T = EMERYTURY.tablice as unknown as Record<string, readonly (readonly number[])[]>
  wymagaj(Number.isInteger(wiek_lat) && Number.isInteger(wiek_miesiecy) && wiek_lat >= 60 && wiek_lat < 60 + Object.values(T)[0]!.length && wiek_miesiecy >= 0 && wiek_miesiecy <= 11, 'wiek od 60 do 80 lat, miesiące od 0 do 11')
  const z = (d: string) => {
    const rok = Number(dobryDzien(d).slice(0, 4)) - (d.slice(5) < '04-01' ? 1 : 0), t = T[rok]
    wymagaj(t !== undefined, `brak tablicy GUS na dzień ${d}`)
    return { tablica: rok, miesiecy: t![wiek_lat - 60]![wiek_miesiecy]! }
  }
  const wniosek = z(dzien), wiek = dzien_wieku_emerytalnego === undefined ? wniosek : z(dzien_wieku_emerytalnego)
  wymagaj(dzien_wieku_emerytalnego === undefined || dzien_wieku_emerytalnego <= dzien, 'wiek emerytalny osiągasz najpóźniej w dniu wniosku')
  return { ...(wiek.miesiecy < wniosek.miesiecy ? wiek : wniosek), miesiecy_z_dnia_wniosku: wniosek.miesiecy }
}

/**
 * Emerytura brutto z nowego systemu razem z dopłatą do najniższej. Dopłata należy się po 20 latach stażu kobiecie i po 25 mężczyźnie.
 * `kapital`: składki, kapitał początkowy i subkonto po waloryzacjach.
 */
export function emerytura_zus({ dzien, kapital, plec, staz_lat, wiek_lat, wiek_miesiecy, dzien_wieku_emerytalnego, najnizsza_emerytura }: { dzien: string; kapital: number; plec: 'k' | 'm'; staz_lat: number; wiek_lat: number; wiek_miesiecy?: number; dzien_wieku_emerytalnego?: string; najnizsza_emerytura?: number }) {
  wymagaj((plec === 'k' || plec === 'm') && kapital >= 0 && staz_lat >= 0, 'płeć k albo m, kapitał i staż od 0')
  wymagaj(wiek_lat >= EMERYTURY.wiek_emerytalny[plec], 'wiek emerytalny to 60 lat dla kobiety i 65 dla mężczyzny')
  const { tablica, miesiecy } = tablica_gus({ dzien, wiek_lat, wiek_miesiecy, dzien_wieku_emerytalnego })
  const z_konta = gr(kapital / miesiecy)
  const doplata = staz_lat >= EMERYTURY.staz_do_minimum[plec] ? gr(Math.max(najnizsza(dzien, najnizsza_emerytura) - z_konta, 0)) : 0
  return { tablica, miesiecy, z_konta, doplata, brutto: gr(z_konta + doplata) }
}

/**
 * Emerytura z KRUS brutto na podany dzień. Tak samo liczy się renta rolnicza. Prawo do emerytury daje co najmniej 25 lat ubezpieczenia.
 * `lata`: lata przyjęte do części składkowej. `skladkowa_proc`: podaj, gdy to nie jest 1% za rok, na przykład za lata sprzed lipca 1977 r. albo przy wyższych składkach z lat 1983-1990.
 * `bez_podwyzszenia`: tyle dostaniesz, gdy masz też emeryturę z ZUS i obie razem przekraczają najniższą.
 */
export function emerytura_rolnicza({ dzien, lata, skladkowa_proc, najnizsza_emerytura }: { dzien: string; lata: number; skladkowa_proc?: number; najnizsza_emerytura?: number }) {
  wymagaj(lata >= 0 && (skladkowa_proc === undefined || skladkowa_proc >= 0), 'lata i procent od 0')
  const k = EMERYTURY.rolnicza, n = najnizsza(dobryDzien(dzien), najnizsza_emerytura), ogloszone = k.podstawowa_ogloszona
  const doKonca = `${Number(ogloszone[ogloszone.length - 1]!.od.slice(0, 4)) + 1}-03-01`
  const podstawowa = najnizsza_emerytura === undefined && dzien < doKonca ? odMarca(ogloszone, dzien) : gr((n * k.podstawowa_proc_najnizszej) / 100)
  const a = gr(skladkowa_proc ?? lata * k.skladkowa_proc_za_rok), pelne = Math.floor(lata + 1e-9)
  const b = Math.max(k.uzupelniajaca_proc - k.uzupelniajaca_mniej_za_rok_proc * Math.max(pelne - k.uzupelniajaca_bez_zmian_lat, 0), k.uzupelniajaca_min_proc)
  const skladkowa = gr((podstawowa * a) / 100), uzupelniajaca = gr((podstawowa * b) / 100), razem = gr(skladkowa + uzupelniajaca)
  return { podstawowa, skladkowa, uzupelniajaca, bez_podwyzszenia: razem, brutto: Math.max(razem, n) }
}

/** `swiadczenie`: emerytura, którą miała albo miałaby zmarła osoba; `osob`: ile osób ma prawo do renty */
export function renta_rodzinna({ swiadczenie, osob = 1 }: { swiadczenie: number; osob?: number }) {
  wymagaj(swiadczenie >= 0 && osob >= 1, 'świadczenie od 0, co najmniej jedna osoba')
  return { brutto: gr((swiadczenie * COD.renta_rodzinna_proc[Math.min(osob, 3) - 1]!) / 100) }
}

/** zasady od 2027 roku: jedno świadczenie w całości i 25% drugiego, razem do trzykrotności najniższej emerytury. Bez podanej kwoty: 1978,49 zł, do końca lutego 2027 */
export function renta_wdowia({ wlasna, rodzinna, najnizsza_emerytura = COD.najnizsza_emerytura }: { wlasna: number; rodzinna: number; najnizsza_emerytura?: number }) {
  wymagaj(Math.min(wlasna, rodzinna) >= 0 && najnizsza_emerytura > 0, 'kwoty od 0')
  const limit = COD.renta_wdowia_limit * najnizsza_emerytura, p = COD.renta_wdowia_proc / 100
  const razem = (x: number, y: number) => Math.max(x, Math.min(x + y * p, limit)), a = razem(wlasna, rodzinna), b = razem(rodzinna, wlasna)
  return { limit: gr(limit), cala_wlasna: gr(a), cala_rodzinna: gr(b), najwiecej: gr(Math.max(a, b)), wiecej_niz_jedno: gr(Math.max(a, b) - Math.max(wlasna, rodzinna)) }
}

/** [[waga albo kwota, wzrost cen w %], ...] */
export function inflacja_koszyka({ pozycje }: { pozycje: readonly Wiersz[] }) {
  const s = suma(pozycje.map(([w]) => w))
  wymagaj(s > 0 && pozycje.every(([w]) => w >= 0), 'wagi od 0, razem powyżej 0')
  return { proc: proc(suma(pozycje.map(([w, x]) => w * x)) / s) }
}

/** `zmiany`: ile dokupić (plus) albo sprzedać (minus), `wplata_bez_sprzedazy`: najmniejsza wpłata, przy której niczego nie sprzedajesz */
export function rebalancing({ wartosci, cele_proc, wplata = 0 }: { wartosci: readonly number[]; cele_proc: readonly number[]; wplata?: number }) {
  wymagaj(wartosci.length === cele_proc.length && wartosci.length > 1 && Math.min(...wartosci) >= 0 && Math.min(...cele_proc) > 0 && Math.abs(suma(cele_proc) - 100) < 1e-9 && wplata >= 0, 'wartości od 0, cele razem 100%')
  const s = suma(wartosci)
  return { zmiany: wartosci.map((w, i) => gr(((s + wplata) * cele_proc[i]!) / 100 - w)), wplata_bez_sprzedazy: gr(Math.max(...wartosci.map((w, i) => (w * 100) / cele_proc[i]!)) - s) }
}

/** limity na rok obok IKE i IKZE: wpłaty na OIPE, Twoja składka dodatkowa do PPE i najwyższa składka podstawowa pracodawcy (7% pensji) */
export function limity_ppe_oipe({ rok, brutto_mies = 0 }: { rok: number | string; brutto_mies?: number }) {
  const { oipe, ppe_dodatkowa, ppe_podstawowa_proc = 0 } = r<{ oipe?: number; ppe_dodatkowa?: number; ppe_podstawowa_proc?: number }>('konta_emerytalne', rok)
  wymagaj(oipe !== undefined && ppe_dodatkowa !== undefined && brutto_mies >= 0, 'limity OIPE i PPE są od 2027 roku, pensja od 0')
  return { oipe, ppe_dodatkowa, ppe_podstawowa: gr((12 * brutto_mies * ppe_podstawowa_proc) / 100) }
}

/**
 * Zyski i straty z kolejnych lat: ile podatku po odliczeniu strat z pięciu poprzednich lat.
 * Najpierw najstarsza strata. Połowę odliczasz co roku, a raz możesz odliczyć więcej, do 5 mln zł, gdy zysk na to pozwala (art. 9 ust. 3 ustawy o PIT).
 * `przepadlo`: straty starsze niż pięć lat, których nie było od czego odliczyć; `zostalo`: te, które odliczysz w następnych latach.
 */
export function pit38_straty({ wyniki }: { wyniki: readonly { rok: number; wynik: number }[] }) {
  const w = [...wyniki].sort((a, b) => a.rok - b.rok)
  wymagaj(w.length > 0 && new Set(w.map((x) => x.rok)).size === w.length, 'co najmniej jeden rok, każdy raz')
  const straty: { rok: number; kwota: number; zostalo: number; raz: boolean }[] = []
  let podatek = 0, bez = 0
  const lata = w.map(({ rok, wynik }) => {
    const g = r<Gielda>('gielda', rok), d = gr(Math.max(wynik, 0)), z = (x: number) => zl((zl(x) * g.podatek_proc) / 100)
    let odliczono = 0
    for (const s of straty.filter((x) => rok - x.rok <= g.strata_lat)) {
      const jest = gr(d - odliczono), polowa = Math.min(s.zostalo, grDol((s.kwota * g.strata_rocznie_proc) / 100), jest)
      const raz = s.raz ? 0 : Math.min(s.zostalo, g.strata_jednorazowo, jest), ile = Math.max(raz, polowa)
      s.raz ||= raz > polowa
      s.zostalo = gr(s.zostalo - ile)
      odliczono = gr(odliczono + ile)
    }
    if (wynik < 0) straty.push({ rok, kwota: gr(-wynik), zostalo: gr(-wynik), raz: false })
    const p = z(d - odliczono)
    podatek += p
    bez += z(d)
    return { rok, odliczono: gr(odliczono), podatek: p }
  })
  const ostatni = w.at(-1)!.rok, ile = r<Gielda>('gielda', ostatni).strata_lat
  const zostalo = sumaRat(straty.filter((s) => ostatni - s.rok < ile).map((s) => s.zostalo))
  return { lata, podatek, mniej_podatku: bez - podatek, przepadlo: gr(sumaRat(straty.map((s) => s.zostalo)) - zostalo), zostalo: gr(zostalo) }
}

/**
 * Mała spółka z o.o. z jednym wspólnikiem, który wypłaca cały zysk i sam płaci ZUS. `obsluga`: księgowość i inne koszty samej spółki.
 * `estonski`: ryczałt od dochodów spółek. Stawki dla małego podatnika, czyli do 2 mln euro przychodu.
 */
export function spolka_rok({ rok, przychod, koszty = 0, obsluga = 0, estonski = false }: { rok: number | string; przychod: number; koszty?: number; obsluga?: number; estonski?: boolean }) {
  const s = r<{ cit_proc: number; estonski_proc: number; dywidenda_proc: number; estonski_odliczenie_proc: number; zdrowotna_czesc_sredniej_proc: number }>('spolka', rok), z = r<Zus>('zus_zdrowotna', rok)
  wymagaj(przychod > 0 && koszty >= 0 && obsluga >= 0, 'przychód powyżej 0, koszty od 0')
  const zysk = przychod - koszty - obsluga, cit = zl((zl(zysk) * (estonski ? s.estonski_proc : s.cit_proc)) / 100)
  const pit = estonski ? zl((zl(zysk) * s.dywidenda_proc) / 100 - (cit * s.estonski_odliczenie_proc) / 100) : zl((zl(zysk - cit) * s.dywidenda_proc) / 100)
  const zus = suma(Array.from({ length: 12 }, (_, i) => zus_firma({ rok, miesiac: i + 1 }).razem))
  const zdrowotna = 12 * gr((((z.srednia_iv_kw * s.zdrowotna_czesc_sredniej_proc) / 100) * z.zdrowotna_proc) / 100)
  return { zysk: gr(zysk), cit, podatek_od_dywidendy: pit, zus: gr(zus), zdrowotna: gr(zdrowotna), netto: gr(zysk - cit - pit - zus - zdrowotna) }
}

type Spolka = (typeof DANE)['spolka']['2027'] & (typeof DODATKI)['spolka']['2027']
const stawkaSpolki = (s: Spolka, maly: boolean, estonski: boolean): number => (estonski ? (maly ? s.estonski_proc : s.estonski_zwykly_proc) : maly ? s.cit_proc : s.cit_zwykly_proc)

/**
 * Które stawki ma spółka. 9% wymaga dwóch rzeczy: przychód z tego roku i sprzedaż z VAT z poprzedniego nie przekraczają 2 mln euro. Dla estońskiego CIT liczy się tylko sprzedaż z poprzedniego roku.
 * `nowa`: firma zaczyna w tym roku i nie powstała z przekształcenia ani podziału, wtedy sprzedaż z poprzedniego roku się nie liczy.
 */
export function stawki_spolki({ rok, przychod, kurs_euro, sprzedaz_poprzednia = 0, kurs_euro_pazdziernik, nowa = false }: { rok: number | string; przychod: number; kurs_euro: number; sprzedaz_poprzednia?: number; kurs_euro_pazdziernik?: number; nowa?: boolean }) {
  const s = r<Spolka>('spolka', rok), pazdziernik = kurs_euro_pazdziernik ?? 0
  wymagaj(przychod >= 0 && sprzedaz_poprzednia >= 0 && kurs_euro > 0 && (nowa || pazdziernik > 0), 'podaj kurs euro z pierwszego dnia roboczego roku i z pierwszego dnia roboczego października')
  const limit = 1000 * zl((s.maly_limit_euro * kurs_euro) / 1000), limit_sprzedazy = nowa ? 0 : 1000 * zl((s.maly_limit_euro * pazdziernik) / 1000)
  const maly_podatnik = nowa || sprzedaz_poprzednia <= limit_sprzedazy
  return { limit_przychodu: limit, limit_sprzedazy, maly_podatnik, cit_proc: stawkaSpolki(s, maly_podatnik && przychod <= limit, false), estonski_proc: stawkaSpolki(s, maly_podatnik, true) }
}

/** klasyczny CIT od dochodu z działalności i osobno od zysków kapitałowych, które zawsze mają 19%. `maly`: czy spółka ma stawkę 9% */
export function cit_spolki({ rok, dochod, zyski_kapitalowe = 0, maly = true }: { rok: number | string; dochod: number; zyski_kapitalowe?: number; maly?: boolean }) {
  const s = r<Spolka>('spolka', rok), a = zl(dochod), b = zl(zyski_kapitalowe)
  const podatek = zl((a * stawkaSpolki(s, maly, false) + b * s.cit_zwykly_proc) / 100)
  return { podstawa: a + b, podatek, zostaje: gr(dochod + zyski_kapitalowe - podatek) }
}

/** 19% od dywidendy; przy estońskim CIT mniejsze o 90% albo 70% podatku spółki przypadającego na wspólnika */
const podatekWspolnika = (s: Spolka, zysk: number, cit: number, udzial: number, maly: boolean, estonski: boolean): number =>
  estonski
    ? zl((zl((zysk * udzial) / 100) * s.dywidenda_proc) / 100 - (((cit * udzial) / 100) * (maly ? s.estonski_odliczenie_proc : s.estonski_odliczenie_zwykly_proc)) / 100)
    : zl((zl(((zysk - cit) * udzial) / 100) * s.dywidenda_proc) / 100)

/**
 * Ile z zysku spółki z o.o. trafia do wspólnika po CIT i podatku od dywidendy. `razem_proc`: jaką część jego zysku zabrały oba podatki.
 * `maly`: stawka 9% (albo 10% przy estońskim CIT), inaczej 19% (albo 20%).
 */
export function dywidenda_ze_spolki({ rok, zysk, udzial_proc = 100, maly = true, estonski = false }: { rok: number | string; zysk: number; udzial_proc?: number; maly?: boolean; estonski?: boolean }) {
  const s = r<Spolka>('spolka', rok)
  wymagaj(zysk > 0 && udzial_proc > 0 && udzial_proc <= 100, 'zysk powyżej 0, udział do 100%')
  const cit = zl((zl(zysk) * stawkaSpolki(s, maly, estonski)) / 100), pit = podatekWspolnika(s, zysk, cit, udzial_proc, maly, estonski)
  const czesc = (zysk * udzial_proc) / 100, na_reke = gr(czesc - (cit * udzial_proc) / 100 - pit)
  return { cit, podatek_od_dywidendy: pit, na_reke, razem_proc: gr(100 - (100 * na_reke) / czesc) }
}

/**
 * Rok wynagrodzenia członka zarządu z powołania: bez ZUS, ze składką zdrowotną 9% i podatkiem ze skali. Koszty jak na jednym etacie.
 * `inny_dochod`: dochód ze skali z innych źródeł, na przykład z etatu. Podatek i danina to tyle, ile dokłada sama pensja z powołania.
 */
export function pensja_z_powolania({ rok, brutto_mies, inny_dochod = 0 }: { rok: number | string; brutto_mies: number; inny_dochod?: number }) {
  r<Spolka>('spolka', rok)
  const p = pitOd2022(rok), z = r<Zus>('zus_zdrowotna', rok)
  wymagaj(brutto_mies >= 600 && inny_dochod >= 0, 'pensja od 600 zł miesięcznie; przy niższej składkę zdrowotną ogranicza art. 83 ustawy zdrowotnej')
  const dochod = 12 * brutto_mies - p.koszty_etat, pit = podatek(p, inny_dochod + dochod) - podatek(p, inny_dochod)
  const danina = danina_solidarnosciowa({ rok, dochod: inny_dochod + dochod }).danina - danina_solidarnosciowa({ rok, dochod: inny_dochod }).danina
  const zdrowotna = 12 * gr((brutto_mies * z.zdrowotna_proc) / 100)
  return { brutto: gr(12 * brutto_mies), koszty: p.koszty_etat, pit, danina, zdrowotna: gr(zdrowotna), netto: gr(12 * brutto_mies - pit - danina - zdrowotna) }
}

/**
 * Estoński CIT: jaka część miesięcznej pensji wspólnika jest ukrytym zyskiem z podatkiem 10% albo 20%.
 * Obie średnie bierzesz z miesiąca przed wypłatą: pensję wypłacaną w Twojej spółce i przeciętne wynagrodzenie w firmach z GUS.
 */
export function ukryte_zyski_z_pensji({ rok, wyplata_mies, srednia_w_firmie, srednia_w_sektorze }: { rok: number | string; wyplata_mies: number; srednia_w_firmie: number; srednia_w_sektorze: number }) {
  const s = r<Spolka>('spolka', rok)
  wymagaj(Math.min(wyplata_mies, srednia_w_firmie, srednia_w_sektorze) >= 0, 'kwoty od 0')
  const limit = s.ukryte_zyski_krotnosc * Math.min(srednia_w_firmie, srednia_w_sektorze)
  return { limit: gr(limit), ukryty_zysk: gr(Math.max(wyplata_mies - limit, 0)) }
}

/**
 * Rok wspólnika, który ma całą spółkę albo dzieli ją z rodziną: część zysku bierze jako pensję z powołania, resztę jako dywidendę. Pensja zmniejsza zysk spółki.
 * `jeden_wspolnik`: płaci wtedy także ZUS i drugą składkę zdrowotną jak przedsiębiorca. Bez tego wynik dotyczy wszystkich wspólników razem.
 */
export function spolka_z_pensja({ rok, przychod, koszty = 0, brutto_mies = 0, maly = true, estonski = false, jeden_wspolnik = true }: { rok: number | string; przychod: number; koszty?: number; brutto_mies?: number; maly?: boolean; estonski?: boolean; jeden_wspolnik?: boolean }) {
  const s = r<Spolka>('spolka', rok), z = r<Zus>('zus_zdrowotna', rok)
  wymagaj(przychod > 0 && koszty >= 0 && brutto_mies >= 0, 'przychód powyżej 0, koszty i pensja od 0')
  wymagaj(!estonski || brutto_mies <= s.ukryte_zyski_krotnosc * z.srednia_iv_kw, 'przy tak wysokiej pensji część może być ukrytym zyskiem: ukryte_zyski_z_pensji')
  const pensja = brutto_mies ? pensja_z_powolania({ rok, brutto_mies }) : { pit: 0, danina: 0, zdrowotna: 0 }
  const zysk = przychod - koszty - 12 * brutto_mies, cit = zl((zl(zysk) * stawkaSpolki(s, maly, estonski)) / 100), pit = podatekWspolnika(s, zysk, cit, 100, maly, estonski)
  const zus = jeden_wspolnik ? suma(Array.from({ length: 12 }, (_, i) => zus_firma({ rok, miesiac: i + 1 }).razem)) : 0
  const zdrowotna = pensja.zdrowotna + (jeden_wspolnik ? 12 * gr((((z.srednia_iv_kw * s.zdrowotna_czesc_sredniej_proc) / 100) * z.zdrowotna_proc) / 100) : 0)
  const oddane = cit + pit + pensja.pit + pensja.danina + zus + zdrowotna
  return { zysk: gr(zysk), cit, podatek_od_dywidendy: pit, pit_od_pensji: pensja.pit + pensja.danina, zus: gr(zus), zdrowotna: gr(zdrowotna), netto: gr(przychod - koszty - oddane) }
}

export type Naped = 'spalinowe' | 'niskoemisyjne' | 'elektryk'
export type UzycieAuta = 'mieszany' | 'firmowy'
interface Auto { limit: Record<Naped, number>; vat_proc: number; vat_mieszany_proc: number; poza_kosztami_mieszany_proc: number }
/** VAT z faktury do grosza, a potem 50% albo całość */
const odliczonyVat = (a: Auto, brutto: number, uzycie: UzycieAuta) => gr((gr((brutto * a.vat_proc) / (100 + a.vat_proc)) * (uzycie === 'mieszany' ? a.vat_mieszany_proc : 100)) / 100)

/**
 * Ile z ceny auta (z VAT) firma na VAT wpisze w koszty. Niskoemisyjne: poniżej 50 g CO2 na km.
 * `w_kosztach_proc` to część raty leasingu bez odsetek, która wchodzi w koszty.
 */
export function auto_w_firmie({ rok, cena, naped = 'spalinowe', uzycie = 'mieszany' }: { rok: number | string; cena: number; naped?: Naped; uzycie?: UzycieAuta }) {
  const a = r<Auto>('auto', rok)
  wymagaj(cena > 0 && Object.hasOwn(a.limit, naped) && ['mieszany', 'firmowy'].includes(uzycie), 'cena powyżej 0, znany napęd i użycie')
  const vat = odliczonyVat(a, cena, uzycie), wartosc = gr(cena - vat), limit = a.limit[naped]
  return { vat_odliczony: vat, wartosc, limit, w_kosztach: Math.min(wartosc, limit), poza_kosztami: gr(Math.max(wartosc - limit, 0)), w_kosztach_proc: proc(Math.min(limit / wartosc, 1) * 100) }
}

/** Rata leasingu i wydatki na auto z fakturami z VAT: ile VAT-u odliczysz i ile wejdzie w koszty. Limit auta dotyczy tylko kapitału, odsetki wchodzą w całości */
export function leasing_w_kosztach({ rok, cena, kapital, odsetki, naped = 'spalinowe', uzycie = 'mieszany', eksploatacja = 0 }:
  { rok: number | string; cena: number; kapital: number; odsetki: number; naped?: Naped; uzycie?: UzycieAuta; eksploatacja?: number }) {
  const a = r<Auto>('auto', rok), w = auto_w_firmie({ rok, cena, naped, uzycie })
  wymagaj(Math.min(kapital, odsetki, eksploatacja) >= 0, 'kwoty od 0')
  const vk = odliczonyVat(a, kapital, uzycie), vo = odliczonyVat(a, odsetki, uzycie), ve = odliczonyVat(a, eksploatacja, uzycie)
  const raty = gr((kapital - vk) * Math.min(w.limit / w.wartosc, 1) + odsetki - vo), e = gr(((eksploatacja - ve) * (100 - (uzycie === 'mieszany' ? a.poza_kosztami_mieszany_proc : 0))) / 100)
  return { vat_odliczony: gr(vk + vo + ve), koszt_raty: raty, koszt_eksploatacji: e, poza_kosztami: gr(kapital + odsetki + eksploatacja - vk - vo - ve - raty - e) }
}

interface Rodzina {
  macierzynski_tygodni: number; rodzicielski_tygodni: number; drugi_rodzic_tygodni: number; macierzynski_proc: number; rodzicielski_proc: number; rowny_proc: number
  aktywny_praca: number; aktywny_zlobek: number; aktywny_dom: number; aktywny_miesiace: Wiersz; aktywny_kazdy_proc_minimalnej: number; aktywny_razem_proc_minimalnej: number; zlobek_limit_oplaty: number
}
/**
 * Zasiłek jednego rodzica przed podatkiem, przy stałej pensji z etatu. `tygodnie`: urlop rodzicielski po macierzyńskim, najwyżej 32 dla jednej osoby.
 * `rowny`: 81,5% przez cały czas (bez rodzicielskiego macierzyński jest po 100%); `dwa`: 100%, a potem 70%. Dzień to 1/30 podstawy, zaokrąglony do grosza.
 */
export function zasilek_macierzynski({ rok, brutto_mies, tygodnie = 32, wariant = 'rowny' }: { rok: number | string; brutto_mies: number; tygodnie?: number; wariant?: 'rowny' | 'dwa' }) {
  const f = r<Rodzina>('rodzina', rok), z = r<Zus>('zus_zdrowotna', rok)
  wymagaj(brutto_mies > 0 && ['rowny', 'dwa'].includes(wariant) && tygodnie >= 0 && tygodnie <= f.rodzicielski_tygodni - f.drugi_rodzic_tygodni, 'pensja powyżej 0, od 0 do 32 tygodni')
  const s = skladkiEtatu(z, 12 * brutto_mies), podstawa = gr(brutto_mies - (s.emerytalnaRentowa + s.chorobowa) / 12)
  const [p1, p2] = wariant === 'dwa' ? [f.macierzynski_proc, f.rodzicielski_proc] : [tygodnie > 0 ? f.rowny_proc : f.macierzynski_proc, f.rowny_proc]
  const d1 = gr((podstawa * p1) / 3000), d2 = gr((podstawa * p2) / 3000), m = 7 * f.macierzynski_tygodni * d1, x = 7 * tygodnie * d2
  return { podstawa, dzien_macierzynski: d1, dzien_rodzicielski: d2, macierzynski: gr(m), rodzicielski: gr(x), razem: gr(m + x) }
}

/**
 * Świadczenie za jeden miesiąc. `miesiac_dziecka`: ile pełnych miesięcy ma dziecko. `praca`: oboje pracujecie, liczą się pensje brutto; `zlobek`: liczy się `oplata`; `dom`: bez warunków.
 * Bez dziecka z niepełnosprawnością i bez dopłat gminy.
 */
export function aktywny_rodzic({ rok, miesiac_dziecka, sposob = 'zlobek', oplata = 0, pensja_a = 0, pensja_b = 0 }:
  { rok: number | string; miesiac_dziecka: number; sposob?: 'praca' | 'zlobek' | 'dom'; oplata?: number; pensja_a?: number; pensja_b?: number }) {
  const f = r<Rodzina>('rodzina', rok), minimalna = r<Pit>('pit', rok).placa_minimalna[0]![1], [od, doMies] = f.aktywny_miesiace
  wymagaj(miesiac_dziecka >= 0 && ['praca', 'zlobek', 'dom'].includes(sposob) && Math.min(oplata, pensja_a, pensja_b) >= 0, 'wiek i kwoty od 0, znany sposób')
  if (sposob === 'zlobek') {
    const kwota = miesiac_dziecka < doMies && oplata <= f.zlobek_limit_oplaty ? Math.min(f.aktywny_zlobek, oplata) : 0
    return { kwota: gr(kwota), doplacasz: gr(oplata - kwota) }
  }
  const pracuja = Math.min(pensja_a, pensja_b) * 100 >= minimalna * f.aktywny_kazdy_proc_minimalnej && (pensja_a + pensja_b) * 100 >= minimalna * f.aktywny_razem_proc_minimalnej
  const wiek = miesiac_dziecka >= od && miesiac_dziecka < doMies
  return { kwota: gr(!wiek ? 0 : sposob === 'dom' ? f.aktywny_dom : pracuja ? f.aktywny_praca : 0), doplacasz: 0 }
}

// ---------------------------------------------------------------- terminy i odsetki za zwłokę
const STALE_SWIETA = [[1, 1, 'Nowy Rok'], [1, 6, 'Trzech Króli'], [5, 1, 'Święto Pracy'], [5, 3, 'Święto Konstytucji 3 Maja'], [8, 15, 'Wniebowzięcie Najświętszej Maryi Panny'], [11, 1, 'Wszystkich Świętych'], [11, 11, 'Narodowe Święto Niepodległości'],
  [12, 24, 'Wigilia'], [12, 25, 'Boże Narodzenie'], [12, 26, 'drugi dzień Bożego Narodzenia']] as const
const RUCHOME_SWIETA = [[0, 'Wielkanoc'], [1, 'Poniedziałek Wielkanocny'], [49, 'Zielone Świątki'], [60, 'Boże Ciało']] as const
const isoDzien = (t: number) => new Date(t).toISOString().slice(0, 10)
function od2020(dzien: string): number {
  wymagaj(dobryDzien(dzien) >= '2020' && dzien < '2101', 'dzień od 2020 do 2100 roku')
  return Date.parse(dzien + 'T00:00:00Z')
}

/** Święta w tym roku, po kolei. Wigilia jest wolna od 2025 roku. */
export function dni_wolne({ rok }: { rok: number }) {
  wymagaj(Number.isInteger(rok) && rok >= 2020 && rok <= 2100, 'rok od 2020 do 2100')
  const w: [number, string][] = STALE_SWIETA.filter(([, , n]) => n !== 'Wigilia' || rok >= 2025).map(([m, d, n]) => [Date.UTC(rok, m - 1, d), n])
  for (const [k, n] of RUCHOME_SWIETA) w.push([wielkanoc(rok) + k * DZIEN, n])
  return { dni: w.sort((a, b) => a[0] - b[0] || (a[1] < b[1] ? -1 : 1)).map(([t, nazwa]) => ({ dzien: isoDzien(t), nazwa })) }
}

/** Prawdziwy ostatni dzień terminu w urzędzie skarbowym i ZUS: gdy termin z ustawy wypada w sobotę, niedzielę albo święto, przechodzi na następny dzień roboczy */
export function termin_podatkowy({ dzien }: { dzien: string }) {
  const start = od2020(dzien)
  let t = start
  while (!roboczy(t)) t += DZIEN
  return { ostatni_dzien: isoDzien(t), przesuniety_o_dni: (t - start) / DZIEN }
}

/** Odsetki za zwłokę w podatkach i ZUS tego dnia, % rocznie: dwie stopy lombardowe NBP i 2 punkty, co najmniej 8%. Na przyszłe dni bierze ostatnią znaną stopę. */
export function stawka_za_zwloke({ dzien }: { dzien: string }) {
  od2020(dzien)
  const s = ODSETKI.stawki.filter(([od]) => od <= dzien).at(-1)![1]
  return { zwykla_proc: s / 100, obnizona_proc: s / 200, podwyzszona_proc: (s * 3) / 200 }
}

export type StawkaZwloki = 'zwykla' | 'obnizona' | 'podwyzszona'
/** Odsetki od podatku albo składki ZUS po terminie, w pełnych złotych. `termin`: dzień z ustawy, sobota i święto przesuwają go same. `obnizona`: gdy sam poprawisz zeznanie w 6 miesięcy i dopłacisz w 7 dni, `podwyzszona`: VAT i akcyza po kontroli. Do 8,70 zł (w ZUS do 1% płacy minimalnej) odsetek nie ma. */
export function odsetki_za_zwloke({ kwota, termin, zaplata, stawka = 'zwykla', do_zus = false }: { kwota: number; termin: string; zaplata: string; stawka?: StawkaZwloki; do_zus?: boolean }) {
  const mnoznik = { zwykla: 2, obnizona: 1, podwyzszona: 3 }[stawka]
  wymagaj(kwota >= 0 && kwota <= 1e9 && !!mnoznik && !(do_zus && stawka !== 'zwykla'), 'kwota od 0 do miliarda, stawka: zwykla, obnizona albo podwyzszona, a w ZUS tylko zwykla')
  const { ostatni_dzien } = termin_podatkowy({ dzien: termin }), ostatni = Date.parse(ostatni_dzien + 'T00:00:00Z'), koniec = od2020(zaplata), S = ODSETKI.stawki
  // suma dni razy stawka: odcinki między zmianami stopy
  let suma = 0
  S.forEach(([od, s], i) => {
    const a = Math.max(Date.parse(od), ostatni + DZIEN), b = Math.min(i + 1 < S.length ? Date.parse(S[i + 1]![0]) : Infinity, koniec + DZIEN)
    if (b > a) suma += ((b - a) / DZIEN) * s
  })
  const licznik = BigInt(Math.round(kwota * 100)) * BigInt(suma * mnoznik), mianownik = 7_300_000n // w groszach
  const [rok, miesiac] = [Number(zaplata.slice(0, 4)), Number(zaplata.slice(5, 7))], znany = Math.min(rok, lataDanych('pit').at(-1)!)
  const prog = do_zus ? gr((odMiesiaca(r<Pit>('pit', znany as Rok).placa_minimalna, znany === rok ? miesiac : 12) * ODSETKI.zus_prog_proc_placy_minimalnej) / 100) : ODSETKI.prog_gr / 100
  const odsetki = licznik > BigInt(Math.round(prog * 100)) * mianownik ? Number((2n * licznik + 100n * mianownik) / (200n * mianownik)) : 0
  return { ostatni_dzien, dni: Math.max((koniec - ostatni) / DZIEN, 0), wyliczone: Number((2n * licznik + mianownik) / (2n * mianownik)) / 100, bez_odsetek_do: prog, odsetki, razem: gr(kwota + odsetki) }
}

export const FUNKCJE = {
  pit_skala, pit_malzonkowie, pit_liniowy, pit_ryczalt, ryczalt_z_ulga, ulga_na_powrot, pit_zero, pit_rodzic, danina_solidarnosciowa, ulga_na_dzieci, limit_pit0, ulga_termomodernizacyjna, pit_etat_z_ulgami, koszty_autorskie, ryczalt_najmu, sprzedaz_mieszkania, nierejestrowana, nierejestrowana_rok, sprzedaz_rzeczy, etat_rok, zus_firma, zdrowotna_firma, zdrowotna_rok, zdrowotna_inna, firma_rok, porownaj_lata,
  limity_kont, ulga_ikze, wyplata_ikze, zwrot_ikze, zwrot_ike, ppk_miesiac, ppk_zwrot, oki_srednia, oki_stawka, oki_podatek,
  oprocentowanie_obligacji, obligacje_na_reke, dzien_stopy_nbp, kredyt, saldo_kredytu, koszt_realny, rekompensata_banku, pit38, pit38_straty, dywidenda, pit38_rok, krypto_rok, krypto_lata,
  limity_ppe_oipe, spolka_rok, stawki_spolki, cit_spolki, dywidenda_ze_spolki, pensja_z_powolania, ukryte_zyski_z_pensji, spolka_z_pensja, auto_w_firmie, leasing_w_kosztach, zasilek_macierzynski, aktywny_rodzic,
  wzrost_cen, zysk_realny, odkladanie, rrso, odsetki_maksymalne, darowizna, spadek_darowizna, termin_zgloszenia, termin_podatkowy, dni_wolne, stawka_za_zwloke, odsetki_za_zwloke, dziedziczenie, zachowek, emerytura, emerytura_z_konta, tablica_gus, emerytura_zus, emerytura_rolnicza, renta_rodzinna, renta_wdowia, inflacja_koszyka, rebalancing,
}
export type Funkcja = keyof typeof FUNKCJE

/** wywołanie po nazwie, np. do testów i agentów */
export function policz(funkcja: string, dane: object): Record<string, unknown> {
  wymagaj(Object.hasOwn(FUNKCJE, funkcja), 'nieznana funkcja')
  return (FUNKCJE[funkcja as Funkcja] as (d: never) => Record<string, unknown>)(dane as never)
}
