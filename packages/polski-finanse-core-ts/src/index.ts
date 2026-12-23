/**
 * Wzory polskich finansów osobistych na 2027 rok: czyste funkcje `funkcja(dane, params) => wynik`.
 *
 * Bez sieci, plików, zegara, DOM i frameworków. Kwoty w złotych, stopy jako ułamek (0.05 = 5%), wyniki bez zaokrągleń.
 * Zaokrąglone do pełnych złotych (Ordynacja podatkowa, art. 63) są tylko pola z końcówką `_zl`.
 * Ten sam kod w Pythonie: `polski-finanse-core-py`. Oba pilnuje `golden_vectors_v2027.json`.
 */
import { PARAMS } from "./params2027.ts";
import type { Params } from "./params2027.ts";
import { blockBootstrapPLN, korelacjePLN } from "./blockBootstrapPLN.ts";

export { PARAMS };
export type { Params };
export * from "./blockBootstrapPLN.ts";

const zl = (x: number): number => Math.floor(x + 0.5 + 1e-9);
/** Do dwóch miejsc po przecinku, połówki w górę, jak odsetki w tabelach Ministerstwa Finansów. */
const grosz = (x: number): number => Math.floor(x * 100 + 0.5 + 1e-7) / 100;
const mies = (r: number): number => (1 + r) ** (1 / 12) - 1;

function wymagaj(warunek: boolean, opis: string): asserts warunek {
  if (!warunek) throw new Error(opis);
}

// ---------------------------------------------------------------- OKI
function stawkaOki(rok: number, stopaRef: number, p: Params): number {
  wymagaj(rok >= 2027, "OKI istnieje od 2027 r.");
  if (rok === 2027) return p.oki.stawka_2027;
  // 19% stopy referencyjnej, w dół do 0,01 pp; pierwsze zaokrąglenie usuwa błąd zapisu liczb
  return Math.max(Math.floor(Math.floor(p.oki.czesc_stopy * stopaRef * 1e10 + 0.5) / 1e6) / 1e4, p.oki.stawka_min);
}

export interface OkiPodatek { oszczednosci?: number; inwestycje?: number; bez_zwolnienia?: number; rok?: number; stopa_ref?: number }

/** Podatek od średnich wartości z roku w trzech grupach aktywów. */
export function okiPodatek(d: OkiPodatek, p: Params = PARAMS) {
  const a = d.oszczednosci ?? 0, b = d.inwestycje ?? 0, c = d.bez_zwolnienia ?? 0;
  wymagaj(Math.min(a, b, c) >= 0, "średnie wartości nie mogą być ujemne");
  const stawka = stawkaOki(d.rok ?? 2027, d.stopa_ref ?? p.oki.stopa_ref, p);
  const zw1 = Math.min(a, p.oki.limit_oszczednosci);
  const zw2 = Math.min(b, p.oki.limit_laczny - zw1);
  const podstawa = a - zw1 + b - zw2 + c;
  return { stawka, zwolnione: zw1 + zw2, podstawa, podatek: podstawa * stawka, podatek_zl: zl(zl(podstawa) * stawka) };
}

export interface OkiPoLatach { kapital: number; zwrot: number; lata: number; grupa?: "oszczednosci" | "inwestycje" | "bez_zwolnienia"; stopa_ref?: number }

/** Jedna wpłata na OKI od 2027 r. Średnia wartość w roku przy równym wzroście: r / ln(1 + r). */
export function okiPoLatach(d: OkiPoLatach, p: Params = PARAMS) {
  const r = d.zwrot;
  wymagaj(r > -1, "zwrot musi być większy niż -100%");
  const limity: Record<string, number> = { oszczednosci: p.oki.limit_oszczednosci, inwestycje: p.oki.limit_laczny, bez_zwolnienia: 0 };
  const limit = limity[d.grupa ?? "inwestycje"];
  wymagaj(limit !== undefined, "nieznana grupa");
  const k = Math.abs(r) < 1e-12 ? 1 : r / Math.log1p(r);
  let v = d.kapital, suma = 0;
  for (let i = 0; i < d.lata; i++) {
    const podatek = stawkaOki(2027 + i, d.stopa_ref ?? p.oki.stopa_ref, p) * Math.max(v * k - limit, 0);
    v = v * (1 + r) - podatek;
    suma += podatek;
  }
  return { na_koniec: v, podatki_razem: suma };
}

// ---------------------------------------------------------------- IKE, IKZE i zwykłe konto
function zwykle(kwota: number, r: number, lata: number, p: Params): number {
  const v = kwota * (1 + r) ** lata;
  return v - p.pit.belka * Math.max(v - kwota, 0);
}

export interface KontaPoLatach { kwota: number; zwrot: number; lata: number; stawka_pit?: number }

/** Ta sama wpłata raz: IKE, IKZE (zwrot PIT po roku trafia na zwykłe konto) i zwykłe konto. Wypłata po spełnieniu warunków. */
export function kontaPoLatach(d: KontaPoLatach, p: Params = PARAMS) {
  const { kwota: k, zwrot: r, lata: n } = d;
  wymagaj(k >= 0 && r > -1 && n >= 1, "kwota od 0, zwrot powyżej -100%, co najmniej 1 rok");
  let coRok = k;
  for (let i = 0; i < n; i++) coRok += coRok * r - p.pit.belka * Math.max(coRok * r, 0);
  const ikze = k * (1 + r) ** n * (1 - p.ikze.podatek_wyplaty);
  const zwrot = zwykle((d.stawka_pit ?? p.pit.stawka_1) * k, r, n - 1, p);
  return {
    ike: k * (1 + r) ** n, ikze: ikze + zwrot, ikze_ze_zwrotu_pit: zwrot, zwykle: zwykle(k, r, n, p), zwykle_podatek_co_rok: coRok,
    ponad_limit_ike: Math.max(k - p.ike.limit, 0), ponad_limit_ikze: Math.max(k - p.ikze.limit, 0),
  };
}

// ---------------------------------------------------------------- obligacje skarbowe
export interface Obligacja { kod: string; kwota: number; miesiecy: number; inflacja?: number; konto?: "zwykle" | "ike" | "oki"; stopa_ref?: number }

/**
 * Obligacje detaliczne z oferty w `params`: sztuki po 100 zł, po wykupie zakup tej samej serii, na końcu wykup (także przed terminem).
 * Według listów emisyjnych MF: kwota z jednej sztuki do grosza, potem razy liczba sztuk; ROR i DOR od 2. miesiąca: `stopa_ref` + marża.
 * Wartość z dopisywanymi odsetkami zaokrąglana dopiero przy wypłacie, nie co rok.
 * Dane nie mają daty zakupu, więc przy wykupie w trakcie okresu odsetki są z pełnych miesięcy,
 * a list emisyjny liczy dni (różnica: najwyżej kilka groszy na sztuce).
 */
export function obligacja(d: Obligacja, p: Params = PARAMS) {
  const o = p.obligacje[d.kod];
  wymagaj(o !== undefined, "nieznana obligacja");
  const konto = d.konto ?? "zwykle", infl = d.inflacja ?? 0.025, ref = d.stopa_ref ?? p.oki.stopa_ref;
  wymagaj(["zwykle", "ike", "oki"].includes(konto), "konto: zwykle, ike albo oki");
  const { kwota, miesiecy } = d;
  wymagaj(kwota >= 100 && miesiecy >= 1, "co najmniej 100 zł i 1 miesiąc");
  const belka = konto === "zwykle" ? p.pit.belka : 0;
  const okres = o.okres_mies, termin = o.miesiecy, kapitalizacja = o.kapitalizacja, limitOki = p.oki.limit_oszczednosci;
  let sztuki = Math.floor(kwota / 100), gotowka = kwota - 100 * sztuki, wartosc = 100, wiek = 0;
  let podatek = 0, oplaty = 0, podatekOki = 0;

  /** Oprocentowanie w okresie odsetkowym `nr` (0 = pierwszy); w ROR i DOR okres to miesiąc. */
  const stopa = (nr: number): number => (nr === 0 || o.typ === "staly" ? o.pierwsza : Math.max(o.typ === "zmienny" ? ref : infl, 0) + o.marza);
  /** Wartość jednej sztuki z odsetkami narosłymi do dziś. */
  const dzis = (): number => {
    if (okres === 1) return 100;
    if (okres === 3) return 100 + grosz((o.odsetki_wykup * wiek) / termin);
    return grosz(wartosc * (1 + (stopa(Math.floor(wiek / 12)) * (wiek % 12)) / 12));
  };

  for (let t = 1; t <= miesiecy; t++) {
    wiek++;
    const r = stopa(Math.floor((wiek - 1) / okres));
    let kupon = 0;
    if (okres === 1) kupon = sztuki * grosz((100 * r) / 12);
    else if (okres === 12 && wiek % 12 === 0) {
      if (kapitalizacja) wartosc *= 1 + r;
      else kupon = sztuki * grosz(100 * r);
    }
    podatek += belka * kupon;
    gotowka += kupon * (1 - belka);
    const wykup = wiek === termin;
    if (wykup) {
      const odsetki = sztuki * (okres === 3 ? o.odsetki_wykup : grosz(wartosc) - 100);
      podatek += belka * odsetki;
      gotowka += 100 * sztuki + odsetki * (1 - belka);
      sztuki = 0; wartosc = 100; wiek = 0;
    }
    if (konto === "oki" && t % 12 === 0) podatekOki += stawkaOki(2026 + t / 12, ref, p) * Math.max(sztuki * dzis() + gotowka - limitOki, 0);
    if (wykup && t < miesiecy) {
      sztuki = Math.floor(gotowka / 100);
      gotowka -= 100 * sztuki;
    }
  }
  const przedTerminem = wiek > 0 && sztuki > 0;
  if (przedTerminem) {
    let narosle = 0, oplata = 0;
    if (o.oplata_tryb !== "brak") {
      narosle = dzis() - 100;
      oplata = o.oplata_tryb === "odsetki" || wiek < okres ? Math.min(o.oplata, narosle) : o.oplata;
    }
    const dochod = sztuki * (narosle - oplata);
    podatek += belka * Math.max(dochod, 0);
    oplaty = sztuki * oplata;
    gotowka += 100 * sztuki + dochod - belka * Math.max(dochod, 0);
  }
  if (konto === "oki" && miesiecy % 12) {
    podatekOki += (stawkaOki(2027 + Math.floor(miesiecy / 12), ref, p) * Math.max(gotowka - limitOki, 0) * (miesiecy % 12)) / 12;
  }
  const koniec = gotowka - podatekOki;
  return {
    na_reke: koniec, podatek: podatek + podatekOki, oplaty, przed_terminem: przedTerminem,
    po_inflacji: koniec / (1 + infl) ** (miesiecy / 12), rocznie: (koniec / kwota) ** (12 / miesiecy) - 1,
  };
}

// ---------------------------------------------------------------- PPK
export interface Ppk {
  pensja: number; lata: number; zwrot?: number; wplata_pracownika?: number; wplata_firmy?: number; stawka_pit?: number; oplata?: number;
}

/** PPK miesiąc po miesiącu: zostać do 60. urodzin, wypłacić wcześniej albo wypisać się i odkładać samemu na zwykłym koncie. */
export function ppk(d: Ppk, p: Params = PARAMS) {
  const { pensja, lata } = d, r = d.zwrot ?? 0.05, q = p.ppk;
  const moja = d.wplata_pracownika ?? 0.02, firma = d.wplata_firmy ?? 0.015, pit = d.stawka_pit ?? p.pit.stawka_1;
  const obnizona = moja < 0.02;
  wymagaj(pensja > 0 && lata >= 1, "pensja powyżej 0 i co najmniej 1 rok");
  wymagaj(!obnizona || pensja <= 1.2 * p.placa_minimalna, "wpłata poniżej 2% tylko przy pensji do 1,2 płacy minimalnej");
  const g = mies((1 + r) * (1 - (d.oplata ?? q.oplata_max)) - 1), ga = mies(r);
  const e = pensja * moja, f = pensja * firma;
  const prog = 0.035 * 6 * p.placa_minimalna * (obnizona ? 0.25 : 1);
  let zMoich = 0, zFirmy = 0, zPanstwa = 0, sam = 0;
  for (let t = 1; t <= 12 * lata; t++) {
    zMoich = zMoich * (1 + g) + e;
    zFirmy = zFirmy * (1 + g) + f;
    zPanstwa = zPanstwa * (1 + g) + (t === 3 ? q.powitalna : 0);
    if (t > 12 && t % 12 === 4 && 12 * (e + f) >= prog - 1e-9) zPanstwa += q.doplata_roczna;
    sam = sam * (1 + ga) + e + f * pit;
  }
  const n = 12 * lata;
  const zysk = zMoich - n * e + 0.7 * (zFirmy - n * f);
  const wlasne = n * (e + f * pit);
  return {
    zostac_do_60: zMoich + zFirmy + zPanstwa, wyplata_przed_60: zMoich + 0.7 * zFirmy - p.pit.belka * Math.max(zysk, 0),
    wyplata_przed_60_do_zus: 0.3 * zFirmy, samemu: sam - p.pit.belka * Math.max(sam - wlasne, 0), z_wlasnej_kieszeni: wlasne,
  };
}

// ---------------------------------------------------------------- etat, zlecenie, działalność
function skala(dochod: number, p: Params): number {
  const s = p.pit, x = Math.max(dochod, 0);
  return Math.max(s.stawka_1 * Math.min(x, s.prog) + s.stawka_2 * Math.max(x - s.prog, 0) - s.kwota_zmniejszajaca, 0);
}

function pensjaRok(brutto: number, chorobowa: boolean, p: Params) {
  const z = p.zus, lim = Math.min(brutto, z.limit_roczny);
  const spoleczne = lim * (z.emerytalna_pracownik + z.rentowa_pracownik) + (chorobowa ? brutto * z.chorobowa : 0);
  return {
    brutto, spoleczne, zdrowotna: z.zdrowotna * (brutto - spoleczne),
    koszt_firmy: brutto + lim * (z.emerytalna_firma + z.rentowa_firma) + brutto * (z.wypadkowa + z.fundusz_pracy + z.fgsp),
  };
}

/** Rok na etacie: 12 równych pensji, podstawowe koszty uzyskania, bez PPK i ulg. */
export function umowaOPrace(d: { brutto_mies: number }, p: Params = PARAMS) {
  wymagaj(d.brutto_mies > 0, "pensja powyżej 0");
  const w = pensjaRok(12 * d.brutto_mies, true, p);
  const pit = skala(w.brutto - w.spoleczne - p.pit.koszty_etat, p);
  return { ...w, pit, na_reke: w.brutto - w.spoleczne - w.zdrowotna - pit };
}

/** Rok na zleceniu jako jedynym tytule do ubezpieczeń, koszty 20%. */
export function umowaZlecenie(d: { brutto_mies: number; chorobowa?: boolean }, p: Params = PARAMS) {
  wymagaj(d.brutto_mies > 0, "kwota powyżej 0");
  const w = pensjaRok(12 * d.brutto_mies, d.chorobowa ?? true, p);
  const pit = skala((w.brutto - w.spoleczne) * (1 - p.pit.koszty_zlecenie), p);
  return { ...w, pit, na_reke: w.brutto - w.spoleczne - w.zdrowotna - pit };
}

export interface Dzialalnosc {
  forma: "skala" | "liniowy" | "ryczalt"; przychod: number; koszty?: number; zus?: "start" | "maly" | "duzy"; stawka_ryczaltu?: number; bez_pit?: number;
}

/** Rok na działalności: skala, liniowy albo ryczałt. `bez_pit`: część przychodu zwolniona z PIT (ulga na powrót). Najniższa zdrowotna za rok kalendarzowy: styczeń od płacy minimalnej z 2026 r., od lutego z 2027 r. */
export function dzialalnosc(d: Dzialalnosc, p: Params = PARAMS) {
  const z = p.zus, forma = d.forma, zus = d.zus ?? "duzy";
  wymagaj(["skala", "liniowy", "ryczalt"].includes(forma) && ["start", "maly", "duzy"].includes(zus), "nieznana forma albo ZUS");
  const przychod = d.przychod, koszty = d.koszty ?? 0, wolne = Math.min(d.bez_pit ?? 0, przychod);
  const skladki = z.emerytalna + z.rentowa + z.chorobowa + z.wypadkowa;
  // „start”: pół roku bez składek społecznych, potem pół roku małego ZUS-u
  const spol = zus === "duzy" ? 12 * 0.6 * z.prognoza_plac * skladki : (zus === "maly" ? 12 : 6) * 0.3 * p.placa_minimalna * skladki;
  const fp = zus === "duzy" ? 12 * 0.6 * z.prognoza_plac * z.fundusz_pracy : 0;
  let zdrowotna: number, pit: number;
  if (forma === "ryczalt") {
    const x = przychod - spol;
    zdrowotna = 12 * z.zdrowotna * z.srednia_iv_kw * (x <= 60_000 ? 0.6 : x <= 300_000 ? 1 : 1.8);
    // ryczałt nie ma kosztów, a składek od przychodu bez PIT nie odliczysz (art. 26 ust. 1 pkt 2 ustawy o PIT)
    const spolOdl = przychod ? (spol * (przychod - wolne)) / przychod : 0;
    pit = Math.max(przychod - wolne - spolOdl - zdrowotna / 2, 0) * (d.stawka_ryczaltu ?? 0.12);
  } else {
    const dochod = przychod - koszty - spol - fp;
    zdrowotna = Math.max((forma === "skala" ? z.zdrowotna : z.zdrowotna_liniowy) * dochod, z.zdrowotna_min_rok);
    pit = forma === "skala" ? skala(dochod - wolne, p) : Math.max(dochod - wolne - Math.min(zdrowotna, z.limit_zdrowotnej_liniowy), 0) * p.pit.liniowy;
  }
  return { spoleczne: spol + fp, zdrowotna, pit, na_reke: przychod - koszty - spol - fp - zdrowotna - pit };
}

export interface UlgaNaPowrot {
  kwota_mies: number; forma?: "uop" | "skala" | "liniowy" | "ryczalt"; koszty_mies?: number; zus?: "start" | "maly" | "duzy"; stawka_ryczaltu?: number;
}

/** PIT bez ulgi i z ulgą (przychód do limitu bez podatku) w jednym roku oraz zysk przez wszystkie lata ulgi. */
export function ulgaNaPowrot(d: UlgaNaPowrot, p: Params = PARAMS) {
  const u = p.ulga_na_powrot, forma = d.forma ?? "uop";
  let bez: number, zUlga: number;
  if (forma === "uop") {
    const e = umowaOPrace({ brutto_mies: d.kwota_mies }, p);
    const reszta = e.brutto - Math.min(e.brutto, u.limit);
    bez = e.pit;
    zUlga = skala(reszta - (e.spoleczne * reszta) / e.brutto - Math.min(p.pit.koszty_etat, reszta), p);
  } else {
    const wspolne: Dzialalnosc = { forma, zus: d.zus, stawka_ryczaltu: d.stawka_ryczaltu, przychod: 12 * d.kwota_mies, koszty: 12 * (d.koszty_mies ?? 0) };
    bez = dzialalnosc(wspolne, p).pit;
    zUlga = dzialalnosc({ ...wspolne, bez_pit: u.limit }, p).pit;
  }
  return { pit_bez_ulgi: bez, pit_z_ulga: zUlga, zysk_rocznie: bez - zUlga, zysk_razem: u.lat * (bez - zUlga) };
}

// ---------------------------------------------------------------- PIT-38
/** Liczba dni od 1.01.1970; błąd dla nieistniejącej daty. */
function dzien(s: string): number {
  wymagaj(typeof s === "string" && /^\d{4}-\d{2}-\d{2}$/.test(s), "data w formacie RRRR-MM-DD");
  const ms = Date.parse(s + "T00:00:00Z");
  wymagaj(!Number.isNaN(ms) && new Date(ms).toISOString().slice(0, 10) === s, "nie ma takiej daty");
  return ms / 86_400_000;
}
const rokZ = (s: string): number => (dzien(s), Number(s.slice(0, 4)));

export interface Transakcja { typ: "kupno" | "sprzedaz"; data: string; instrument: string; ilosc: number; cena: number; kurs?: number; prowizja?: number; rachunek?: string }
export interface Strata { rok: number; kwota: number; odliczono_dotad?: number; jednorazowo?: boolean }

/** Sprzedaż papierów metodą FIFO, osobno dla rachunku i instrumentu; kwoty w walucie razy kurs NBP z dnia roboczego przed transakcją. */
export function pit38(d: { rok: number; transakcje: Transakcja[]; straty?: Strata[] }, p: Params = PARAMS) {
  const kolejki = new Map<string, [number, number][]>();
  let przychod = 0, koszty = 0;
  const ulozone = d.transakcje.filter((t) => rokZ(t.data) <= d.rok).sort((a, b) => (a.data < b.data ? -1 : a.data > b.data ? 1 : 0));
  for (const t of ulozone) {
    const n = t.ilosc, kurs = t.kurs ?? 1, prow = t.prowizja ?? 0;
    wymagaj(["kupno", "sprzedaz"].includes(t.typ) && n > 0 && t.cena >= 0 && kurs > 0 && prow >= 0, "błędna transakcja");
    const klucz = JSON.stringify([t.rachunek ?? "", t.instrument]);
    const partie = kolejki.get(klucz) ?? [];
    kolejki.set(klucz, partie);
    if (t.typ === "kupno") {
      partie.push([n, ((n * t.cena + prow) * kurs) / n]);
      continue;
    }
    wymagaj(partie.reduce((s, x) => s + x[0], 0) >= n - 1e-9, "sprzedaż bez wcześniejszego zakupu");
    let zostalo = n, koszt = prow * kurs;
    for (let x = partie[0]; zostalo > 1e-12 && x; x = partie[0]) {
      const bierz = Math.min(x[0], zostalo);
      koszt += bierz * x[1];
      x[0] -= bierz;
      zostalo -= bierz;
      if (x[0] <= 1e-12) partie.shift();
    }
    if (rokZ(t.data) === d.rok) {
      przychod += n * t.cena * kurs;
      koszty += koszt;
    }
  }
  const dochod = przychod - koszty;
  let odliczono = 0;
  for (const s of [...(d.straty ?? [])].sort((a, b) => a.rok - b.rok)) {
    const zostaje = Math.max(s.kwota - (s.odliczono_dotad ?? 0), 0);
    const limit = Math.min(zostaje, s.jednorazowo ? p.strata.jednorazowo : p.strata.czesc_roczna * s.kwota);
    const ile = d.rok - s.rok;
    if (ile >= 1 && ile <= p.strata.lat) odliczono += Math.max(Math.min(limit, dochod - odliczono), 0);
  }
  const podstawa = zl(Math.max(dochod - odliczono, 0));
  return { przychod, koszty, dochod, odliczone_straty: odliczono, podstawa_zl: podstawa, podatek_zl: zl(podstawa * p.pit.belka), strata_roku: Math.max(-dochod, 0) };
}

/**
 * Dywidenda z zagranicy: 19% minus podatek pobrany u źródła, najwyżej do stawki z umowy podatkowej i do 19%.
 * Limit: `limit_odliczenia` (ułamek) albo `kraj` "USA" (15% z umowy). Bez limitu, gdy podatek pobrano, błąd: stawkę bierzesz z umowy z krajem źródła.
 * `doplata_zl` to pełne złote przy jednej dywidendzie w roku; przy kilku zsumuj `doplata` i zaokrąglij raz.
 */
export function dywidenda(d: { brutto: number; pobrano: number; kurs?: number; limit_odliczenia?: number; kraj?: string }, p: Params = PARAMS) {
  const b = d.brutto * (d.kurs ?? 1), belka = p.pit.belka, pobrany = b * d.pobrano;
  const limit = d.limit_odliczenia ?? (d.kraj === undefined ? undefined : p.dywidendy_umowa[d.kraj]);
  wymagaj(limit !== undefined || pobrany === 0, "podaj limit_odliczenia: stawkę dywidend z umowy podatkowej z krajem źródła");
  const odliczenie = Math.min(pobrany, b * Math.min(limit ?? 0, belka));
  const doplata = belka * b - odliczenie;
  return { brutto_pln: b, pobrany_za_granica: pobrany, odliczenie, doplata, doplata_zl: zl(doplata), na_reke: b - pobrany - doplata };
}

// ---------------------------------------------------------------- XIRR
/** Roczna stopa zwrotu z wpłat (minus) i wypłat (plus) o dowolnych datach, rok = 365 dni. Przy kilku rozwiązaniach: najbliższe zera. */
export function xirr(d: { przeplywy: { data: string; kwota: number }[] }, _p: Params = PARAMS): { stopa: number | null } {
  const pary = d.przeplywy.map((x) => [dzien(x.data), x.kwota] as const);
  wymagaj(pary.some((x) => x[1] < 0) && pary.some((x) => x[1] > 0), "potrzebna co najmniej jedna wpłata i jedna wypłata");
  const start = Math.min(...pary.map((x) => x[0]));
  const lata = pary.map(([x, k]) => [(x - start) / 365, k] as const);
  wymagaj(Math.max(...lata.map((x) => x[0])) > 0, "potrzebne co najmniej dwie różne daty");
  const npv = (g: number): number => lata.reduce((s, [t, k]) => s + k * Math.exp(-g * t), 0);
  const krok = 0.05;
  if (npv(0) === 0) return { stopa: 0 };
  for (let i = 0; i < 400; i++) {
    for (const znak of [1, -1]) {
      let a = znak * i * krok, b = znak * (i + 1) * krok;
      const dodatni = npv(a) > 0;
      if (dodatni === npv(b) > 0) continue;
      for (let j = 0; j < 100; j++) {
        const m = (a + b) / 2;
        if (npv(m) > 0 === dodatni) a = m;
        else b = m;
      }
      return { stopa: Math.exp((a + b) / 2) - 1 };
    }
  }
  return { stopa: null };
}

// ---------------------------------------------------------------- kredyt
export function rata(kapital: number, oprocentowanie: number, miesiecy: number): number {
  if (kapital <= 0 || miesiecy <= 0) return 0;
  const i = oprocentowanie / 12;
  return i === 0 ? kapital / miesiecy : (kapital * i) / (1 - (1 + i) ** -miesiecy);
}

export interface NadplataKredytu {
  kapital: number; oprocentowanie: number; miesiecy: number; tryb?: "okres" | "rata" | "rata_plus_roznica";
  nadplata_mies?: number; nadplata_jednorazowa?: number; miesiac_jednorazowej?: number;
}

/** Równe raty. `tryb`: okres (rata bez zmian, krócej), rata (niższa rata), rata_plus_roznica (niższa rata, a różnicę dopłacasz). */
export function nadplataKredytu(d: NadplataKredytu, _p: Params = PARAMS) {
  const { kapital: k, oprocentowanie: r, miesiecy: n } = d, tryb = d.tryb ?? "okres";
  wymagaj(k > 0 && r >= 0 && n >= 1 && ["okres", "rata", "rata_plus_roznica"].includes(tryb), "błędne dane kredytu");
  const rata0 = rata(k, r, n);
  const splacaj = (stala: number, raz: number): [number, number] => {
    let saldo = k, odsetki = 0, m = 0;
    while (saldo > 1e-9 && m < n) {
      m++;
      const ods = (saldo * r) / 12;
      odsetki += ods;
      let rt = tryb === "okres" ? rata0 : rata(saldo, r, n - m + 1);
      const extra = stala + (tryb === "rata_plus_roznica" ? rata0 - rt : 0) + (m === (d.miesiac_jednorazowej ?? 12) ? raz : 0);
      rt = Math.min(rt, saldo + ods);
      saldo = saldo + ods - rt - Math.min(Math.max(extra, 0), saldo + ods - rt);
    }
    return [m, odsetki];
  };
  const [m0, o0] = splacaj(0, 0);
  const [m1, o1] = splacaj(d.nadplata_mies ?? 0, d.nadplata_jednorazowa ?? 0);
  return { rata: rata0, odsetki_bez_nadplaty: o0, odsetki: o1, oszczednosc: o0 - o1, miesiecy: m1, miesiecy_krocej: m0 - m1 };
}

// ---------------------------------------------------------------- krach w złotych
/** S&P 500 z dywidendami w złotych, dane roczne z `params`: wpłaty na początku roku, bez podatku i opłat. */
export function krachWZlotych(d: { rok_startu: number; lata: number; kwota?: number; wplata_roczna?: number }, p: Params = PARAMS) {
  const h = p.krach, { rok_startu: start, lata } = d;
  wymagaj(lata >= 1 && start in h.akcje_usd && start + lata - 1 in h.akcje_usd, "rok poza danymi");
  let v = 0, usd = 0, ceny = 1, szczyt = 1, jedna = 1, wplacone = 0, spadek = 0;
  for (let i = 0; i < lata; i++) {
    const r = start + i, wplata = (d.wplata_roczna ?? 0) + (i === 0 ? d.kwota ?? 0 : 0);
    const a = 1 + h.akcje_usd[r]!, fx = h.usdpln[r]! / h.usdpln[r - 1]!;
    v = (v + wplata) * a * fx;
    usd = (usd + wplata) * a;
    wplacone += wplata;
    ceny *= 1 + h.inflacja[r]!;
    jedna *= a * fx;
    szczyt = Math.max(szczyt, jedna);
    spadek = Math.min(spadek, jedna / szczyt - 1);
  }
  return { wplacone, wartosc: v, wartosc_bez_zmian_kursu: usd, wartosc_po_inflacji: v / ceny, najwiekszy_spadek: spadek };
}

// ---------------------------------------------------------------- Coast FIRE
/** Wartość dziś stałej kwoty wypłacanej przez `n` miesięcy, na początku miesiąca. */
const renta = (kwota: number, m: number, n: number): number => kwota * (Math.abs(m) < 1e-12 ? n : ((1 - (1 + m) ** -n) / m) * (1 + m));

export interface CoastFire {
  wiek: number; wydatki_mies: number; wiek_docelowy?: number; wiek_emerytury_zus?: number; emerytura_zus_mies?: number; kapital_teraz?: number;
  wplata_mies?: number; zwrot_realny?: number; stopa_wyplaty?: number; konto?: "ike" | "ikze" | "oki" | "zwykle"; inflacja?: number; dochod_barista_mies?: number;
}

/** Ile mieć dziś, żeby bez nowych wpłat dojść do emerytury z portfela. Kwoty w cenach z dziś, na rękę. */
export function coastFire(d: CoastFire, p: Params = PARAMS) {
  let r = d.zwrot_realny ?? 0.04;
  const konto = d.konto ?? "ike", wiek = d.wiek, cel = d.wiek_docelowy ?? 60, zusOd = d.wiek_emerytury_zus ?? 65;
  wymagaj(cel > wiek && r >= 0 && ["ike", "ikze", "oki", "zwykle"].includes(konto), "błędny wiek, zwrot albo konto");
  if (konto === "oki") r = (1 + r) * (1 - stawkaOki(2028, p.oki.stopa_ref, p)) - 1;
  const m = mies(r), n = 12 * (cel - wiek), most = Math.max(12 * (zusOd - cel), 0);
  let f = 1;
  if (konto === "ikze") f = 1 / (1 - p.ikze.podatek_wyplaty);
  else if (konto === "zwykle") f = 1 / (1 - p.pit.belka * Math.max(1 - ((1 + r) * (1 + (d.inflacja ?? 0.025))) ** (wiek - cel), 0));
  const wydatki = d.wydatki_mies;
  const naStale = (12 * Math.max(wydatki - (d.emerytura_zus_mies ?? 0), 0) * f) / (d.stopa_wyplaty ?? 0.04);
  const kapital = naStale * (1 + m) ** -most + (most ? renta(wydatki * f, m, most) : 0);
  let v = d.kapital_teraz ?? 0, za: number | null = null;
  for (let t = 0; t <= n; t++) {
    if (v >= kapital * (1 + m) ** (t - n) - 1e-6) {
      za = t;
      break;
    }
    v = v * (1 + m) + (d.wplata_mies ?? 0);
  }
  const dzis = kapital * (1 + m) ** -n;
  const w: { kapital_na_emeryture: number; coast_dzis: number; coast_za_miesiecy: number | null; barista_dzis?: number } =
    { kapital_na_emeryture: kapital, coast_dzis: dzis, coast_za_miesiecy: za };
  if (d.dochod_barista_mies !== undefined) w.barista_dzis = dzis + renta(Math.max(wydatki - d.dochod_barista_mies, 0) * f, m, n);
  return w;
}

// ---------------------------------------------------------------- z którego konta wypłacać na emeryturze
export interface KolejnoscWyplat {
  zwykle?: number; zwykle_wplacone?: number; oki?: number; ikze?: number; ike?: number; wyplata_mies: number; zus_mies?: number; wiek_zus?: number;
  wiek?: number; do_wieku?: number; zwrot?: number; inflacja?: number; zwolnienie_oki?: number; stopa_ref?: number;
}
type Strategia = "a" | "b" | "c";
export type WynikWyplat = { [K in `${Strategia}_${"podatki" | "podatki_dzis" | "zostaje" | "zostaje_dzis"}`]: number }
  & { [K in `${Strategia}_starcza_na_lat`]: number | null } & { najlepsza: Strategia };

/**
 * Trzy kolejności: a) po równo, b) zwykłe, OKI, IKZE, IKE, c) OKI ponad zwolnienie, zwykłe, IKZE, reszta OKI, IKE.
 * Rok: wypłata na początku, wzrost, podatek OKI. Pola `_dzis` są w cenach z dziś. `starcza_na_lat`: do pierwszego roku bez pełnej wypłaty (null: nie zabrakło do 110 lat).
 */
export function kolejnoscWyplat(d: KolejnoscWyplat, p: Params = PARAMS): WynikWyplat {
  const wiek = d.wiek ?? 60, koniec = d.do_wieku ?? 90, r = d.zwrot ?? 0.05, infl = d.inflacja ?? 0.025;
  const wolne = d.zwolnienie_oki ?? p.oki.limit_laczny, ref = d.stopa_ref ?? p.oki.stopa_ref;
  wymagaj(wiek >= 60 && wiek < koniec && koniec <= 110 && r > -1 && infl > -1 && d.wyplata_mies >= 0, "wiek od 60 lat, zwrot i inflacja powyżej -100%");
  const start = [d.zwykle ?? 0, d.zwykle_wplacone ?? d.zwykle ?? 0, d.oki ?? 0, d.ikze ?? 0, d.ike ?? 0] as const;
  wymagaj(Math.min(...start) >= 0, "kwoty nie mogą być ujemne");
  const sr = Math.abs(r) < 1e-12 ? 1 : r / Math.log1p(r), belka = p.pit.belka, ryczalt = p.ikze.podatek_wyplaty;
  // zwrot IKZE przed 65. urodzinami: skala od całej kwoty, bez kwoty wolnej
  const zwrotIkze = (k: number) => p.pit.stawka_1 * Math.min(k, p.pit.prog) + p.pit.stawka_2 * Math.max(k - p.pit.prog, 0);
  const w: Record<string, number | string | null> = {};
  let najlepsza: Strategia = "a", rekord: [number, number] | null = null;
  for (const s of ["a", "b", "c"] as const) {
    let [z, koszt, o, x, e] = start, podatki = 0, dzis = 0, zostaje = 0, starcza: number | null = null;
    for (let t = 0; t < 110 - wiek; t++) {
      const ceny = (1 + infl) ** t, lat = wiek + t;
      const potrzeba = 12 * Math.max(d.wyplata_mies - (lat >= (d.wiek_zus ?? 65) ? d.zus_mies ?? 0 : 0), 0) * ceny;
      const fz = z > 0 ? 1 - belka * Math.max(1 - koszt / z, 0) : 1; // ile zostaje na rękę z 1 zł ze zwykłego konta
      const fx = lat >= 65 ? 1 - ryczalt : 0; // przed 65. urodzinami nie da się wypłacić części
      let wz: number, wo: number, wx: number, we: number;
      if (s === "a") {
        const razem = z * fz + o + x * fx + e, q = razem > 0 ? Math.min(potrzeba / razem, 1) : 0;
        [wz, wo, wx, we] = [q * z, q * o, fx ? q * x : 0, q * e];
      } else {
        let brak = potrzeba;
        wo = s === "c" ? Math.min(Math.max(o - wolne / sr, 0), brak) : 0;
        brak -= wo;
        wz = Math.min(z, brak / fz);
        brak -= wz * fz;
        if (s === "b") brak -= wo = Math.min(o, brak);
        wx = fx ? Math.min(x, brak / fx) : 0;
        brak -= wx * fx;
        if (s === "c") {
          const reszta = Math.min(o - wo, brak);
          wo += reszta;
          brak -= reszta;
        }
        we = Math.min(e, brak);
      }
      let wzieto = wz * fz + wo + wx * fx + we, daninaIkze = 0;
      if (z > 0) koszt *= 1 - wz / z;
      if (potrzeba - wzieto > 0.005 && lat < 65 && x > 0) { // inne konta są puste, więc wraca całe IKZE, a nadwyżka idzie na zwykłe konto
        const podatek = zwrotIkze(x), zeZwrotu = Math.min(potrzeba - wzieto, x - podatek);
        daninaIkze = podatek + wz * (1 - fz);
        z = koszt = x - podatek - zeZwrotu;
        wz = x = 0;
        wzieto += zeZwrotu;
      }
      if (starcza === null && potrzeba - wzieto > 0.005) starcza = t + wzieto / potrzeba;
      [z, x, e, o] = [(z - wz) * (1 + r), (x - wx) * (1 + r), (e - we) * (1 + r), o - wo];
      const danina = Math.min(stawkaOki(2027 + t, ref, p) * Math.max(o * sr - wolne, 0), o * (1 + r));
      o = o * (1 + r) - danina;
      if (lat < koniec) {
        const rok = wz * (1 - fz) + (fx ? wx * (1 - fx) : 0) + daninaIkze + danina;
        podatki += rok;
        dzis += rok / ceny;
      }
      if (lat === koniec - 1) zostaje = z - belka * Math.max(z - koszt, 0) + o + (koniec >= 65 ? x * (1 - ryczalt) : x - zwrotIkze(x)) + e;
    }
    Object.assign(w, { [`${s}_podatki`]: podatki, [`${s}_podatki_dzis`]: dzis, [`${s}_starcza_na_lat`]: starcza, [`${s}_zostaje`]: zostaje,
      [`${s}_zostaje_dzis`]: zostaje / (1 + infl) ** (koniec - wiek) });
    const lata = starcza ?? 999;
    if (!rekord || lata > rekord[0] + 1e-6 || (Math.abs(lata - rekord[0]) <= 1e-6 && zostaje > rekord[1] + 0.005)) [najlepsza, rekord] = [s, [lata, zostaje]];
  }
  return { ...w, najlepsza } as WynikWyplat;
}

// ---------------------------------------------------------------- kiedy wynik się odwraca
export type ProgOdwrocenia =
  | { typ: "nadplata_vs_etf"; kapital: number; oprocentowanie: number; miesiecy: number; nadplata_mies: number }
  | { typ: "lokata_vs_obligacje"; obligacja: Obligacja }
  | { typ: "oki_vs_zwykle"; zwrot: number; lata: number; grupa?: OkiPoLatach["grupa"] };

/** Pierwsze `x`, przy którym `roznica` zmienia znak na rosnącej siatce, z dokładnością do ostatnich cyfr. `null`: brak zmiany. */
export function znajdzProg(roznica: (x: number) => number, siatka: readonly number[], nazwy: readonly [string, string]) {
  const kto = (z: number): string | null => (z ? nazwy[z > 0 ? 0 : 1] : null);
  let x0 = siatka[0] ?? 0, znak0 = 0;
  for (const x of siatka) {
    const r = roznica(x), znak = Math.abs(r) < 1e-6 ? 0 : Math.sign(r);
    if (znak && znak0 && znak !== znak0) {
      let lo = x0, hi = x;
      for (let i = 0; i < 60; i++) {
        const s = (lo + hi) / 2;
        if (roznica(s) > 0 === znak0 > 0) lo = s;
        else hi = s;
      }
      return { prog: hi, ponizej: kto(znak0), powyzej: kto(znak) };
    }
    if (znak) [x0, znak0] = [x, znak];
  }
  return { prog: null, ponizej: kto(znak0), powyzej: kto(znak0) };
}

const siatka = (ile: number, f: (j: number) => number): number[] => Array.from({ length: ile }, (_, j) => f(j));

/**
 * Wartość jednego założenia, przy której dwa wybory dają tyle samo: pierwsza zmiana zwycięzcy w sprawdzanym zakresie.
 * `nadplata_vs_etf`: zwrot ETF-u na zwykłym koncie; `lokata_vs_obligacje`: oprocentowanie lokaty odnawianej co rok; `oki_vs_zwykle`: jednorazowa wpłata.
 */
export function progOdwrocenia(d: ProgOdwrocenia, p: Params = PARAMS) {
  if (d.typ === "nadplata_vs_etf") {
    const { kapital: k, miesiecy: n, nadplata_mies: e } = d, i = d.oprocentowanie / 12;
    wymagaj(k > 0 && n >= 1 && e > 0 && i >= 0, "błędne dane kredytu");
    const budzet = rata(k, d.oprocentowanie, n) + e, wplaty: number[] = [];
    let saldo = k;
    for (let t = 0; t < n; t++) {
      const zaplacone = Math.min(budzet, saldo * (1 + i));
      saldo = saldo * (1 + i) - zaplacone;
      wplaty.push(budzet - zaplacone);
    }
    const suma = wplaty.reduce((a, b) => a + b, 0);
    const poBelce = (v: number, wplacone: number): number => v - p.pit.belka * Math.max(v - wplacone, 0);
    return znajdzProg((x) => {
      let a = 0, b = 0;
      for (const w of wplaty) [a, b] = [a * (1 + x / 12) + e, b * (1 + x / 12) + w];
      return poBelce(a, e * n) - poBelce(b, suma);
    }, siatka(21, (j) => 0.02 * j), ["etf", "nadplata"]);
  }
  if (d.typ === "lokata_vs_obligacje") {
    const { kwota, miesiecy: n, konto } = d.obligacja, obl = obligacja(d.obligacja, p).na_reke, b = konto === "ike" ? 0 : p.pit.belka;
    return znajdzProg((x) => kwota * (1 + x * (1 - b)) ** Math.floor(n / 12) * (1 + (x * (1 - b) * (n % 12)) / 12) - obl, siatka(61, (j) => 0.01 * j), ["lokata", "obligacje"]);
  }
  wymagaj(d.typ === "oki_vs_zwykle", "nieznany typ porównania");
  const { zwrot, lata, grupa } = d;
  return znajdzProg((x) => okiPoLatach({ kapital: x, zwrot, lata, ...(grupa ? { grupa } : {}) }, p).na_koniec - zwykle(x, zwrot, lata, p),
    siatka(61, (j) => 1000 * 10 ** (j / 12)), ["oki", "zwykle"]);
}

// ---------------------------------------------------------------- rata po zmianie stóp
export interface StresRaty {
  kapital: number; oprocentowanie: number; miesiecy: number; zmiana: number; dochod_mies: number; stala_mies?: number; nadplata_mies?: number; nadplata_miesiecy?: number;
}

/** Rata równa po zmianie oprocentowania. `stala_mies`: ile miesięcy stopa jest jeszcze stała (0 = zmienna już dziś); wtedy działa też nadpłata. */
export function stresRaty(d: StresRaty, _p: Params = PARAMS) {
  const { kapital: k, oprocentowanie: r, miesiecy: n } = d, m = d.stala_mies ?? 0;
  wymagaj(k > 0 && r >= 0 && n >= 1 && m >= 0 && m < n && d.dochod_mies > 0, "błędne dane kredytu");
  const dzis = rata(k, r, n);
  let saldo = k;
  for (let t = 0; t < m; t++) saldo = Math.max(saldo + (saldo * r) / 12 - dzis - (t < (d.nadplata_miesiecy ?? 36) ? d.nadplata_mies ?? 0 : 0), 0);
  const nowa = rata(saldo, Math.max(r + d.zmiana, 0), n - m);
  return { rata_dzis: dzis, saldo_przy_zmianie: saldo, rata_po_zmianie: nowa, wzrost_raty: nowa - dzis, dsti_dzis: dzis / d.dochod_mies,
    dsti_po_zmianie: nowa / d.dochod_mies, poduszka_6_rat: 6 * nowa };
}

// ---------------------------------------------------------------- majątek na tle badania z 2016 r., ceny w minutach pracy
/** Jaka część gospodarstw domowych w badaniu z jesieni 2016 r. miała mniej. Między decylami linia prosta, poza nimi tylko granica: 10% albo 90%. */
export function majatekPercentyl(d: { aktywa: number; dlugi?: number }, p: Params = PARAMS) {
  wymagaj(d.aktywa >= 0 && (d.dlugi ?? 0) >= 0, "aktywa i długi podaj jako kwoty od 0");
  const netto = d.aktywa - (d.dlugi ?? 0), q = p.majatek_2016.decyle_zl, po = netto / p.majatek_2016.ceny_od_badania;
  const czesc = (x: number): [number, boolean] => {
    if (x <= q[0]!) return [0.1, x < q[0]!];
    for (let j = 1; j < 9; j++) if (x <= q[j]!) return [(j + (x - q[j - 1]!) / (q[j]! - q[j - 1]!)) / 10, false];
    return [0.9, true];
  };
  const [percentyl, tylko_granica] = czesc(po);
  return { majatek_netto: netto, w_zlotych_z_2016: po, percentyl, tylko_granica, percentyl_bez_poprawki_na_ceny: czesc(netto)[0] };
}

/** Ile minut pracy kosztuje rzecz za `cena` zł przy miesięcznej płacy `placa_mies` i liczbie godzin pracy w miesiącu. */
export function minutyPracy(d: { cena: number; placa_mies: number; godziny_mies?: number }, _p: Params = PARAMS) {
  const godziny = d.godziny_mies ?? 168;
  wymagaj(d.placa_mies > 0 && godziny > 0, "płaca i liczba godzin muszą być większe od 0");
  const godzina = d.placa_mies / godziny;
  return { placa_za_godzine: godzina, minuty: (60 * d.cena) / godzina };
}

/** Nazwy z `golden_vectors_v2027.json` → funkcje tego pakietu. */
export const FUNKCJE = {
  oki_podatek: okiPodatek, oki_po_latach: okiPoLatach, konta_po_latach: kontaPoLatach, obligacja, ppk, umowa_o_prace: umowaOPrace,
  umowa_zlecenie: umowaZlecenie, dzialalnosc, ulga_na_powrot: ulgaNaPowrot, pit38, dywidenda, xirr, nadplata_kredytu: nadplataKredytu,
  krach_w_zlotych: krachWZlotych, coast_fire: coastFire, block_bootstrap_pln: blockBootstrapPLN, korelacje_pln: korelacjePLN, kolejnosc_wyplat: kolejnoscWyplat,
  prog_odwrocenia: progOdwrocenia, stres_raty: stresRaty, majatek_percentyl: majatekPercentyl, minuty_pracy: minutyPracy,
} as const;
