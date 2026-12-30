/** Stałe z przepisów z okresem ważności. Dla dnia, na który nic jeszcze nie ogłoszono, wynik to undefined, a nie stara wartość. */
import { WERSJE } from './wersje_dane.ts'

export interface Wersja {
  modul: string; nazwa: string; wartosc: unknown; valid_from: string; valid_to: string | null
  dziennik_ustaw: string; podstawa_prawna: string; eli: string; wariant?: string
}
export { WERSJE }

const DZIEN = /^\d{4}-\d{2}-\d{2}$/

/** Która wersja obowiązuje w dniu `dzien` (RRRR-MM-DD). `wariant` 'zaliczki' daje stawki z pierwszej połowy 2022 roku. */
export function wersja(modul: string, nazwa: string, dzien: string, wariant?: string): Wersja | undefined {
  if (!DZIEN.test(dzien) || new Date(dzien + 'T00:00:00Z').toISOString().slice(0, 10) !== dzien) throw new RangeError('dzień w formacie RRRR-MM-DD')
  return WERSJE.find((w) => w.modul === modul && w.nazwa === nazwa && w.wariant === wariant && w.valid_from <= dzien && (w.valid_to === null || dzien <= w.valid_to))
}
