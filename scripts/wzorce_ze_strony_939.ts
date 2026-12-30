// Wzorce dla narzędzi 105-107 i rat w koszt_godziny_zycia, liczone kodem strony policzfinanse.pl.
// Uruchom w folderze kodu strony jako src/tmp939.test.ts: W939=<plik.json> npx vitest run src/tmp939.test.ts
import { writeFileSync } from 'node:fs'
import { it } from 'vitest'
import { planKont } from './math/planKont'
import { zasyp } from './math/lukaZus'
import { porownaj, progStop, progZeZmianaStalej } from './math/stalaZmienna'
import { CO_ILE, MODELE, policzModel } from './math/modeleOplat'
import { policzWydatek } from './math/godzinyZycia'
it('wzorce', () => {
  let z = 939; const los = () => ((z = (z * 48271) % 2147483647) / 2147483647), wyb = <T,>(t: readonly T[]) => t[Math.floor(los() * t.length)], r2 = (x: number) => Math.round(x * 100) / 100
  const plan = [], stopa = [], cen = [], godz = []
  for (let i = 0; i < 60; i++) {
    const wiek = 20 + Math.floor(los() * 40), em = wyb([60, 65, 67, 70]), firma = i % 3 === 0, brutto = i % 3 === 1 ? 4950 + Math.floor(los() * 15000) : null, pit = wyb([12, 32]), zysk = wyb([2, 4, 5]), brak = Math.floor(los() * 9000)
    if (wiek >= em) continue
    const { kapitalLuki } = zasyp(brak, em, em - wiek, zysk / 100), p = planKont({ kapital: kapitalLuki, lataDo: em - wiek, zysk: zysk / 100, bruttoPpk: brutto, jdg: firma, pit: pit / 100 })!
    plan.push({ dane: { brakuje_mies: brak, wiek, wiek_emerytury: em, firma, pit_proc: pit, zysk_realny: zysk, ...(brutto ? { brutto_mies: brutto } : {}) }, kapital: kapitalLuki, kieszen: p.zKieszeni, pozycje: p.pozycje.map((x) => [x.id, x.wplata, x.zKieszeni, x.kapital]) })
  }
  for (let i = 0; i < 60; i++) {
    const o = { kwota: 1000 * Math.floor(100 + los() * 900), lata: wyb([5, 10, 20, 25, 30, 35]), stala: r2(3 + los() * 6), zmienna: r2(3 + los() * 6) }, pp = wyb([-3, -2, -1, 0, 1, 2.5]), w = porownaj(o, pp)
    stopa.push({ dane: { kwota: o.kwota, lata: o.lata, oprocentowanie_stale: o.stala, oprocentowanie_zmienne: o.zmienna, zmiana_stop_pp: pp }, stala: w.stala.odsetki, zmienna: w.zmienna.odsetki, rata: Math.max(...w.zmienna.raty), prog: progStop(o), progZmiana: progZeZmianaStalej(o) })
  }
  for (const wplata of [200, 750, 3000]) for (const lata of [5, 20]) cen.push({ dane: { wplata_mies: wplata, lata }, wynik: MODELE.map((m) => CO_ILE.map((co) => { const x = policzModel(m, wplata, co, lata); return [100 * x.naStart, x.oplaty, x.mniej] })) })
  for (let i = 0; i < 40; i++) {
    const d = { pensja: 4000 + Math.floor(los() * 12000), godziny: wyb([20, 40, 50]), dojazd: wyb([0, 45, 90]), koszty: wyb([0, 300, 800]) }, platnosc = wyb(['raty', 'abonament'] as const), kwota = 20 + Math.floor(los() * 2000), ile = 2 + Math.floor(los() * 58), w = policzWydatek(d, { platnosc, kwota, ile })!
    godz.push({ dane: { netto: d.pensja, godziny_tygodniowo: d.godziny, dojazd_min_dziennie: d.dojazd, koszty_pracy_mies: d.koszty, koszt_zakupu: kwota, platnosc, ...(platnosc === 'raty' ? { liczba_rat: ile } : {}) }, godziny: w.godziny, suma: w.suma, wplacone: w.wplacone, zaLat: w.zaLat })
  }
  writeFileSync(process.env.W939!, JSON.stringify({ opis: 'Liczone kodem strony policzfinanse.pl, nie kodem serwera. Przepis: scripts/wzorce_ze_strony_939.ts', plan, stopa, cen, godz }))
})
