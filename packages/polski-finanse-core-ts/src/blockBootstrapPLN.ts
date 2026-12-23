/**
 * Wiele możliwych przyszłości portfela w złotych, złożonych z kawałków prawdziwej historii od marca 1995 r. (block bootstrap).
 *
 * Losujemy miesiąc startu i bierzemy `blok` kolejnych miesięcy (12 albo 24), potem następny blok, aż do końca. Dzięki temu akcje, obligacje, złoto,
 * gotówka i inflacja z tego samego miesiąca zawsze idą razem, a bessy i drożyzna trwają tak długo jak naprawdę. Po ostatnim miesiącu historii wraca pierwszy.
 * Wszystko liczymy ponad inflację, więc kwoty są w dzisiejszej sile nabywczej. Proporcje portfela wracają do ustawionych co miesiąc.
 * To samo ziarno daje te same ciągi miesięcy, w Pythonie i w TypeScripcie. Funkcja jest czysta, więc można ją uruchomić w Web Workerze.
 */
import { HISTORIA_PLN } from "./historiaPln.ts";
import type { HistoriaPln } from "./historiaPln.ts";

export { HISTORIA_PLN };
export type { HistoriaPln };
export type Klasa = "akcje" | "obligacje" | "zloto" | "gotowka";
export const KLASY: readonly Klasa[] = ["akcje", "obligacje", "zloto", "gotowka"];

export interface BlockBootstrap {
  /** udziały klas; suma dowolna, liczą się proporcje */
  udzialy: Partial<Record<Klasa, number>>;
  lata: number;
  start?: number;
  /** co miesiąc, w dzisiejszych cenach; minus to wypłata */
  wplata_mies?: number;
  /** roczny koszt funduszy jako ułamek */
  koszt?: number;
  /** długość bloku w miesiącach */
  blok?: number;
  sciezek?: number;
  seed?: number;
}

function wymagaj(warunek: boolean, opis: string): asserts warunek {
  if (!warunek) throw new Error(opis);
}

/** mulberry32: mały, powtarzalny generator liczb od 0 do 1 */
function generator(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), a | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function percentyl(posortowane: Float64Array, p: number): number {
  const i = (posortowane.length - 1) * p, d = Math.floor(i);
  const x = posortowane[d]!, y = posortowane[Math.min(d + 1, posortowane.length - 1)]!;
  return x + (y - x) * (i - d);
}

const miesiac = (od: string, o: number): string => {
  const m = Number(od.slice(0, 4)) * 12 + Number(od.slice(5)) - 1 + o;
  return `${Math.floor(m / 12)}-${String((m % 12) + 1).padStart(2, "0")}`;
};

/** realny mnożnik portfela w każdym miesiącu historii */
function mnozniki(d: BlockBootstrap, h: HistoriaPln): Float64Array {
  const u = KLASY.map((k) => d.udzialy[k] ?? 0), suma = u.reduce((a, b) => a + b, 0), koszt = d.koszt ?? 0;
  wymagaj(Math.min(...u) >= 0 && suma > 0, "udziały nie mogą być ujemne, a ich suma musi być większa od zera");
  wymagaj(koszt >= 0 && koszt < 1, "koszt to ułamek od 0 do 1");
  return Float64Array.from(h.inflacja, (c, m) => {
    let z = 0;
    KLASY.forEach((k, i) => { z += (u[i]! / suma) * h.zwroty[k][m]!; });
    return ((1 + z) / (1 + c)) * (1 - koszt / 12);
  });
}

export function blockBootstrapPLN(d: BlockBootstrap, h: HistoriaPln = HISTORIA_PLN) {
  const { lata, start = 0, wplata_mies: wplata = 0, blok = 12, sciezek = 5000, seed = 2027 } = d;
  wymagaj(Number.isInteger(lata) && lata >= 1 && lata <= 80, "lata: od 1 do 80");
  wymagaj(Number.isInteger(blok) && blok >= 1 && blok <= 120, "blok: od 1 do 120 miesięcy");
  wymagaj(Number.isInteger(sciezek) && sciezek >= 100 && sciezek <= 100_000, "sciezek: od 100 do 100000");
  wymagaj(Number.isInteger(seed) && seed >= 0 && seed < 4294967296, "seed: liczba całkowita od 0 do 4294967295");
  wymagaj(start >= 0 && (start > 0 || wplata > 0), "podaj kwotę na start albo wpłatę");
  const q = mnozniki(d, h), N = q.length, n = lata * 12, los = generator(seed);
  const doplata = Math.max(wplata, 0), wyplata = Math.max(-wplata, 0);
  const konce = Array.from({ length: lata }, () => new Float64Array(sciezek)), spadki = new Float64Array(sciezek);
  let puste = 0;
  for (let s = 0; s < sciezek; s++) {
    let pula = start, brak = false, indeks = 1, szczyt = 1, spadek = 0, k = 0, zostalo = 0;
    for (let m = 1; m <= n; m++) {
      if (zostalo === 0) { k = Math.floor(los() * N); zostalo = blok; }
      const x = q[k]!;
      if (++k === N) k = 0;
      zostalo--;
      if (wyplata > 0) { pula -= wyplata; if (pula < 0) { pula = 0; brak = true; } }
      pula = pula * x + doplata;
      indeks *= x;
      if (indeks > szczyt) szczyt = indeks;
      else if (indeks < szczyt * (1 + spadek)) spadek = indeks / szczyt - 1;
      if (m % 12 === 0) konce[m / 12 - 1]![s] = pula;
    }
    if (brak) puste++;
    spadki[s] = spadek;
  }
  const wplacone = start + doplata * n;
  let ponizej = 0;
  for (const x of konce[lata - 1]!) if (x < wplacone) ponizej++;
  for (const t of konce) t.sort();
  spadki.sort();
  const p = (c: number) => konce.map((t) => percentyl(t, c));
  // największy spadek tego samego portfela w prawdziwej historii, bez losowania
  let indeks = 1, szczyt = 1, odSzczytu = -1, spadek = 0, od = 0, dno = 0;
  for (let m = 0; m < N; m++) {
    indeks *= q[m]!;
    if (indeks > szczyt) { szczyt = indeks; odSzczytu = m; }
    else if (indeks / szczyt - 1 < spadek) { spadek = indeks / szczyt - 1; od = odSzczytu; dno = m; }
  }
  return {
    p10: p(0.1), p25: p(0.25), p50: p(0.5), p75: p(0.75), p90: p(0.9),
    wplacone,
    /** część scenariuszy, w których na końcu jest mniej niż wpłacono, po inflacji; przy wypłatach null */
    strata_realna: wyplata > 0 ? null : ponizej / sciezek,
    /** część scenariuszy, w których zabrakło na wypłatę; bez wypłat null */
    zabraklo: wyplata > 0 ? puste / sciezek : null,
    /** największy spadek od szczytu po inflacji: w typowym scenariuszu i w jednym na dziesięć najgorszych */
    spadek_typowy: percentyl(spadki, 0.5), spadek_trudny: percentyl(spadki, 0.1),
    /** największy spadek w prawdziwej historii: miesiąc szczytu i miesiąc dna */
    spadek_w_historii: spadek, szczyt_w_historii: miesiac(h.od, od), dno_w_historii: miesiac(h.od, dno),
  };
}

export interface Korelacje { /** z ilu kolejnych miesięcy liczyć zwroty, domyślnie 12 */ okno?: number }

/** Jak klasy aktywów chodziły razem: korelacja realnych zwrotów z nakładających się okien. */
export function korelacjePLN(d: Korelacje = {}, h: HistoriaPln = HISTORIA_PLN) {
  const okno = d.okno ?? 12, N = h.inflacja.length;
  wymagaj(Number.isInteger(okno) && okno >= 1 && okno <= 60, "okno: od 1 do 60 miesięcy");
  const seria = (k: Klasa) => {
    const x: number[] = [];
    for (let i = 0; i + okno <= N; i++) {
      let w = 1;
      for (let m = i; m < i + okno; m++) w *= (1 + h.zwroty[k][m]!) / (1 + h.inflacja[m]!);
      x.push(w - 1);
    }
    const sr = x.reduce((a, b) => a + b, 0) / x.length;
    return x.map((v) => v - sr);
  };
  const a = seria("akcje"), o = seria("obligacje"), z = seria("zloto"), g = seria("gotowka");
  const kor = (a: number[], b: number[]) => {
    let ab = 0, aa = 0, bb = 0;
    a.forEach((x, i) => { const y = b[i]!; ab += x * y; aa += x * x; bb += y * y; });
    return ab / Math.sqrt(aa * bb);
  };
  return {
    akcje_obligacje: kor(a, o), akcje_zloto: kor(a, z), akcje_gotowka: kor(a, g),
    obligacje_zloto: kor(o, z), obligacje_gotowka: kor(o, g), zloto_gotowka: kor(z, g),
  };
}
