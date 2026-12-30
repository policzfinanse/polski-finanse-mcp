// Liczy złote wektory (albo przypadki z pliku podanego jako argument) pakietem TypeScript i wypisuje wyniki jako JSON.
import { readFileSync } from "node:fs";
import { FUNKCJE } from "../packages/polski-finanse-core-ts/src/index.ts";
import { policz } from "../packages/polskie-reguly-finansowe/ts/index.ts";

const { wektory } = JSON.parse(readFileSync(process.argv[2] ?? new URL("../packages/golden_vectors_v2027.json", import.meta.url), "utf8"));
const wyniki = wektory.map((w: { funkcja: string; dane: unknown }) => {
  if (w.funkcja.startsWith("reguly.")) {
    try {
      return policz(w.funkcja.slice(7), w.dane as Record<string, unknown>);
    } catch {
      return "blad";
    }
  }
  const f = (FUNKCJE as Record<string, (d: any) => unknown>)[w.funkcja];
  if (!f) throw new Error(`brak funkcji ${w.funkcja}`);
  try {
    return f(w.dane);
  } catch {
    return "blad";
  }
});
process.stdout.write(JSON.stringify(wyniki));
