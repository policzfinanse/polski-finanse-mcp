/**
 * Wzory bez zaokrągleń i bez stałych: kwoty z przepisów podajesz z rok2026.ts albo rok2027.ts, wynik zaokrąglasz na końcu.
 * Z tych funkcji składa się index.ts. Ten sam plik, bajt w bajt, działa w kalkulatorach policzfinanse.pl i w Portfelu Obligacji.
 * Kwoty w złotych, stawki w procentach (19 to 19%).
 */
export type WierszRyczaltu = readonly [doKwoty: number | null, procentSredniej: number]
export interface SkalaPit { stawka_1_proc: number; stawka_2_proc: number; prog: number; kwota_zmniejszajaca: number }
export interface StopyZus {
  emerytalna_proc: number; rentowa_proc: number; chorobowa_proc: number; wypadkowa_proc: number; fundusz_pracy_proc: number; fgsp_proc: number
  emerytalna_pracownik_proc: number; rentowa_pracownik_proc: number; limit_30: number
}
export interface ZasadyOki { stawka_proc: number; czesc_stopy_nbp_proc: number; stawka_min_proc: number; limit_oszczednosci: number; limit_laczny: number }

// ---------------------------------------------------------------- zaokrąglenia
export const zaokr = (x: number, m: number): number => {
  const w = Math.floor(Math.abs(x) * m + 0.5 + 1e-7) / m
  return x < 0 && w > 0 ? -w : w
}
/** do grosza, połówka w górę; liczby ujemne symetrycznie */
export const gr = (x: number): number => zaokr(x, 100)
/** do grosza w górę */
export const grGora = (x: number): number => (x > 0 ? Math.ceil(x * 100 - 1e-7) / 100 : 0)
/** do pełnych złotych, od 50 groszy w górę; poniżej zera zero (Ordynacja podatkowa, art. 63) */
export const zl = (x: number): number => (x > 0 ? Math.floor(x + 0.5 + 1e-7) : 0)

// ---------------------------------------------------------------- PIT i ZUS
export const podatekSkali = (p: SkalaPit, podstawa: number): number => {
  const d = Math.max(podstawa, 0)
  const podatek = d <= p.prog ? (d * p.stawka_1_proc) / 100 : (p.prog * p.stawka_1_proc) / 100 + ((d - p.prog) * p.stawka_2_proc) / 100
  return Math.max(podatek - p.kwota_zmniejszajaca, 0)
}

/** składki pracownika za rok: emerytalna i rentowa do limitu 30-krotności, chorobowa od całości */
export const skladkiEtatu = (z: StopyZus, brutto: number): { emerytalnaRentowa: number; chorobowa: number } => ({
  emerytalnaRentowa: (Math.min(brutto, z.limit_30) * (z.emerytalna_pracownik_proc + z.rentowa_pracownik_proc)) / 100,
  chorobowa: (brutto * z.chorobowa_proc) / 100,
})

/** co firma dopłaca do pensji brutto za rok */
export const skladkiPracodawcy = (z: StopyZus, brutto: number): number =>
  (Math.min(brutto, z.limit_30) * (z.emerytalna_proc + z.rentowa_proc - z.emerytalna_pracownik_proc - z.rentowa_pracownik_proc)) / 100
  + (brutto * (z.wypadkowa_proc + z.fundusz_pracy_proc + z.fgsp_proc)) / 100

/** ryczałt: od jakiej części przeciętnego wynagrodzenia (w %) liczy się składka zdrowotna */
export const progRyczaltu = (progi: readonly WierszRyczaltu[], przychod: number): number => progi.find(([gora]) => gora === null || przychod <= gora)![1]

// ---------------------------------------------------------------- OKI
/** suma dziennych wycen przez wszystkie dni roku, także te przed otwarciem konta (ustawa o OKI, art. 23 ust. 2) */
export const sredniaOki = (sumaWycen: number, dniRoku = 365): number => sumaWycen / dniRoku

/** stawka w %: na 2027 rok z art. 43, potem 19% stopy NBP z 31 października, w dół do dwóch miejsc, nie mniej niż 0,1% */
export const stawkaOki = (o: ZasadyOki, rok: number, stopaRefProc: number): number =>
  rok === 2027 ? o.stawka_proc : Math.max(Math.floor(stopaRefProc * o.czesc_stopy_nbp_proc + 1e-7) / 100, o.stawka_min_proc)

/** co z rocznych średnich jest bez podatku: najpierw oszczędności, potem inwestycje do wspólnego limitu */
export const podstawaOki = (o: ZasadyOki, oszczednosci: number, inwestycje: number, bezZwolnienia: number): { oszczednosci: number; inwestycje: number; podstawa: number } => {
  const a = Math.min(oszczednosci, o.limit_oszczednosci), b = Math.min(inwestycje, o.limit_laczny - a)
  return { oszczednosci: a, inwestycje: b, podstawa: oszczednosci - a + (inwestycje - b) + bezZwolnienia }
}

// ---------------------------------------------------------------- obligacje
/** od drugiego okresu: inflacja albo stopa NBP (nie mniej niż zero) i marża; te same jednostki na wejściu i wyjściu */
export const stopaZMarza = (wskaznik: number, marza: number): number => Math.max(wskaznik, 0) + marza

// ---------------------------------------------------------------- PPK
/** wypłata przed 60. urodzinami, przed podatkiem: część firmy dla ZUS i zysk, od którego płacisz 19% */
export const zwrotPpk = (doZusProc: number, pracownik: number, wplatyPracownika: number, firma: number, wplatyFirmy: number): { doZus: number; zysk: number } => ({
  doZus: (firma * doZusProc) / 100,
  zysk: Math.max(pracownik - wplatyPracownika, 0) + ((100 - doZusProc) / 100) * Math.max(firma - wplatyFirmy, 0),
})

// ---------------------------------------------------------------- giełda
export interface Partia { sztuk: number; /** koszt jednej sztuki w złotych, z prowizją */ koszt: number }
/** sprzedaż najstarszych sztuk (FIFO, ustawa o PIT, art. 24 ust. 10): co schodzi z której partii i ile sztuk zabrakło */
export function zdejmijFifo(partie: readonly Partia[], ile: number): { zdjete: { nr: number; sztuk: number; zostaje: number; koszt: number }[]; koszt: number; brak: number } {
  const zdjete: { nr: number; sztuk: number; zostaje: number; koszt: number }[] = []
  let brak = ile, koszt = 0
  partie.forEach((p, nr) => {
    const sztuk = Math.min(p.sztuk, brak)
    if (sztuk <= 0) return
    zdjete.push({ nr, sztuk, zostaje: p.sztuk - sztuk, koszt: sztuk * p.koszt })
    koszt += sztuk * p.koszt
    brak -= sztuk
  })
  return { zdjete, koszt, brak }
}

/** ile straty z jednego roku odliczysz teraz: połowa rocznie albo raz do 5 mln zł, nigdy więcej, niż zostało */
export const limitStraty = (g: { strata_rocznie_proc: number; strata_jednorazowo: number }, kwota: number, odliczono: number, jednorazowo: boolean): number =>
  Math.max(Math.min(kwota - odliczono, jednorazowo ? g.strata_jednorazowo : (kwota * g.strata_rocznie_proc) / 100), 0)

/** podatek pobrany za granicą, który odejmiesz w Polsce: nie więcej niż stawka z umowy i 19% */
export const odliczenieZagranicy = (brutto: number, pobranoProc: number, umowaProc: number, podatekProc: number): number => (brutto * Math.min(pobranoProc, umowaProc, podatekProc)) / 100

// ---------------------------------------------------------------- kredyt
/** równa rata; `procRocznie` w % */
export const rataRowna = (kwota: number, procRocznie: number, miesiecy: number): number => {
  const i = procRocznie / 1200
  return Math.abs(i) < 1e-15 ? kwota / miesiecy : (kwota * i) / -Math.expm1(-miesiecy * Math.log1p(i))
}
