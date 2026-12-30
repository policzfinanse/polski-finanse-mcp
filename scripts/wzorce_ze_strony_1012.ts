// Wzorce dla narzędzia oblicz_od_celu, liczone kodem strony policzfinanse.pl (pola „Policz od celu”).
// Uruchom w folderze kodu strony jako src/tmp1012.test.ts: W1012=<plik.json> npx vitest run src/tmp1012.test.ts
import { writeFileSync } from 'node:fs'
import { it } from 'vitest'
import { nadplataNaLata } from './math/celNadplata'
import { wplataNaPoduszke } from './math/celPoduszka'
import { kwotaWkladu, wplataNaWklad } from './math/celWklad'
import { policzLuke } from './math/lukaZus'
it('wzorce', () => {
  let z = 1012; const los = () => ((z = (z * 48271) % 2147483647) / 2147483647), wyb = <T,>(t: readonly T[]) => t[Math.floor(los() * t.length)], r2 = (x: number) => Math.round(x * 100) / 100
  const poduszka = [], nadplata = [], wklad = [], emerytura = []
  for (let i = 0; i < 80; i++) {
    const w = 1500 + 50 * Math.floor(los() * 250), m = wyb([3, 6, 9, 12]), o = wyb([0, 1000, 7500, 20000, 90000]), t = 1 + Math.floor(los() * 36)
    poduszka.push({ dane: { wydatki_mies: w, miesiecy_poduszki: m, odlozone: o, za_ile_miesiecy: t }, wynik: wplataNaPoduszke(w, m, o, t) })
    const k = 1000 * Math.floor(50 + los() * 950), s = r2(1 + los() * 9), lata = wyb([5, 10, 15, 20, 25, 30]), sz = 1 + Math.floor(los() * (lata - 1))
    nadplata.push({ dane: { kwota_kredytu: k, oprocentowanie: s, lata_kredytu: lata, o_ile_lat_szybciej: sz }, wynik: nadplataNaLata(k, s / 100, 12 * lata, sz) })
    const c = { cena: 1000 * Math.floor(200 + los() * 1200), procent: wyb([10, 15, 20, 30]), lat: 1 + Math.floor(los() * 10), wzrost: wyb([-2, 0, 3, 5.5]), lokata: wyb([0, 2, 4.5]), masz: wyb([0, 10000, 30000, 200000]) }
    wklad.push({ dane: { cena: c.cena, wklad_proc: c.procent, za_ile_lat: c.lat, wzrost_cen_proc: c.wzrost, lokata_proc: c.lokata, odlozone: c.masz }, wynik: wplataNaWklad(c), cel: kwotaWkladu(c.cena, c.procent, c.lat, c.wzrost) })
    const em = wyb([60, 65] as const), wiek = 20 + Math.floor(los() * (em - 21)), forma = wyb(['uop', 'jdg'] as const), pensja = 4950 + 10 * Math.floor(los() * 2000), cel = 3000 + 100 * Math.floor(los() * 120), zysk = wyb([0.02, 0.04, 0.05])
    const l = policzLuke({ wiek, emerytura: em, forma, pensja, cel, waloryzacja: 0.02, zysk } as Parameters<typeof policzLuke>[0])
    emerytura.push({ dane: { wiek, wiek_emerytalny: em, forma, zarobki_mies: pensja, chce_na_reke_mies: cel, zysk_realny: 100 * zysk }, wplata: l.wplaty[0], luka: l.luka })
  }
  writeFileSync(process.env.W1012!, JSON.stringify({ opis: 'Liczone kodem strony policzfinanse.pl, nie kodem serwera. Przepis: scripts/wzorce_ze_strony_1012.ts', poduszka, nadplata_kredytu: nadplata, wklad_wlasny: wklad, emerytura }))
})
