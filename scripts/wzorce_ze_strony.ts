// 134 wzorce dla narzędzi 98-100, liczone kodem strony policzfinanse.pl, a nie kodem serwera.
// Uruchom w folderze kodu strony: esbuild wzorce_ze_strony.ts --bundle --platform=node --format=esm --outfile=w.mjs, potem node w.mjs wzorce.json
import { writeFileSync } from 'node:fs'
import { GMINY, szukajGminy } from './src/math/gminyDane'
import { MIASTA, porownaj, type Dom } from './src/math/pensjaMiasta'
import { rachunek, zTysiaca } from './src/math/rachunekPanstwa'
let z = 664
const los = () => ((z = (z * 48271) % 2147483647) / 2147483647), wyb = <T,>(t: readonly T[]) => t[Math.floor(los() * t.length)], kw = (a: number, b: number, k: number) => a + k * Math.floor(los() * ((b - a) / k))
const gr = (x: number) => Math.round(x * 100) / 100
const w: object[] = []
const zapytania = ['Kleszczów', '2007062', 'lodz', 'Klesczów', 'zakopnae', 'dobra szczecińska', 'gmina Lesznowola', 'Warszwa', 'bolesławiec', 'nowy']
while (zapytania.length < 44) { const g = wyb(GMINY); zapytania.push(los() < 0.5 ? g.teryt : `${g.nazwa} ${g.powiat}`.trim()) }
for (const q of zapytania) {
  const g = /^\d+$/.test(q) ? GMINY.find((x) => x.teryt === q)! : szukajGminy(q)[0]
  w.push({ narzedzie: 'sprawdz_gmine_pl', dane: { nazwa_lub_teryt: q }, oczekiwane: { teryt: g.teryt, wojewodztwo: g.woj, mieszkancow: g.osoby, podatki_gminy_na_osobe: g.dochody, wydatki_na_osobe: g.wydatki, dlug_na_osobe: g.dlug, 'miejsca.podatki_gminy.kraj': g.miejsca.dochody.kraj, 'miejsca.podatki_gminy.wojewodztwo': g.miejsca.dochody.woj, 'miejsca.ludnosc.kraj': g.miejsca.ludnosc.kraj, 'miejsca.dlug.z_wojewodztwa': g.miejsca.dlug.zWoj } })
}
for (let i = 0; i < 45; i++) {
  const [a, b] = i ? [wyb(MIASTA), wyb(MIASTA)] : [MIASTA.find((m) => m.id === 'lublin')!, MIASTA.find((m) => m.id === 'warszawa')!], dom: Dom = i ? wyb(['wynajem', 'kredyt', 'wlasne'] as const) : 'wynajem', netto = i ? kw(3800, 20000, 100) : 6000, drozej = i && los() < 0.4 ? kw(-10, 40, 5) : 0
  const p = porownaj({ netto, a, b, dom, drozej })
  w.push({ narzedzie: 'rownowaznik_pensji_18_miast', dane: { miasto_a: a.n, miasto_b: b.n, pensja_netto: netto, status_mieszkaniowy: dom, reszta_drozsza_proc: drozej }, tolerancja: 0.5, oczekiwane: { potrzeba_netto: gr(p.potrzeba), potrzeba_brutto: gr(p.bruttoB), obecne_brutto: gr(p.bruttoA), 'mieszkanie.a': p.domA, 'mieszkanie.b': p.domB, zostaje_po_mieszkaniu_i_bilecie: gr(p.zostaje), 'drugi_prog_pit.b': Number(p.progB) } })
}
for (let i = 0; i < 45; i++) {
  const forma = i < 2 ? 'etat' : wyb(['etat', 'etat', 'ryczalt', 'liniowy', 'skala'] as const), k = i < 2 ? 8000 : kw(4950, 60000, 50), stawka = forma === 'ryczalt' ? wyb([8.5, 12, 14, 15, 17]) : 12, vat = i ? i === 1 || los() < 0.6 : false
  const r = rachunek(k, forma, vat, stawka), t = zTysiaca(r)
  const ocz: Record<string, number> = { razem_rok: r.razem, na_reke_mies: gr(r.netto / 12), 'dokad.samorzady': gr(r.samorzady), 'skad.vat_i_akcyza_szacunek': gr(r.vat), skladki_placone_przez_firme_dodatkowo: gr(r.firma) }
  for (const id of ['zdrowie', 'emerytury', 'obrona', 'dlug', 'edukacja', 'zasilki', 'ue']) ocz[`pozycje[id=${id}].rok`] = r.pozycje.find((x) => x.id === id)!.kwota
  ocz['pozycje[id=zdrowie].z_1000_zl'] = t.find((x) => x.id === 'zdrowie')!.kwota
  w.push({ narzedzie: 'na_co_ida_moje_podatki_2027', dane: { brutto_mies: k, forma, stawka_ryczaltu_proc: stawka, z_vat_w_zakupach: vat }, tolerancja: 1.01, oczekiwane: ocz })
}
writeFileSync(process.argv[2], JSON.stringify(w)); console.log(w.length)
