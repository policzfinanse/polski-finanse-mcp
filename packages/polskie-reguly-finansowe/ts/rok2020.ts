// Plik zbudowany przez scripts/zbuduj_reguly.py z katalogu reguly/. Nie edytuj ręcznie.
/* eslint-disable */
export const PIT = {
 "stawka_1_proc": 17,
 "stawka_2_proc": 32,
 "prog": 85528.0,
 "kwota_zmniejszajaca": 525.12,
 "koszty_etat": 3000.0,
 "liniowy_proc": 19.0,
 "limit_zdrowotnej_liniowy": 0.0,
 "ulga_na_powrot": 85528.0,
 "ulga_na_powrot_lat": 4,
 "nierejestrowana_okres": "miesiąc",
 "nierejestrowana_proc_minimalnej": 50,
 "placa_minimalna": [
  [
   1,
   2600.0
  ]
 ],
 "akt_placy_minimalnej": "Dz.U. 2019 poz. 1778",
 "kwota_zmniejszajaca_progi": [
  [
   8000.0,
   1360.0,
   1360.0
  ],
  [
   13000.0,
   1360.0,
   525.12
  ],
  [
   85528.0,
   525.12,
   525.12
  ],
  [
   127000.0,
   525.12,
   0.0
  ]
 ],
 "zdrowotna_od_podatku_proc": 7.75,
 "ryczalt_polowa_zdrowotnej": false,
 "ulgi_pit0": [
  "mlodzi"
 ]
} as const
export const ZUS_ZDROWOTNA = {
 "emerytalna_proc": 19.52,
 "rentowa_proc": 8.0,
 "chorobowa_proc": 2.45,
 "wypadkowa_proc": 1.67,
 "fundusz_pracy_proc": 2.45,
 "fgsp_proc": 0.1,
 "emerytalna_pracownik_proc": 9.76,
 "rentowa_pracownik_proc": 1.5,
 "limit_30": 156810.0,
 "akt_limitu_30": "M.P. 2019 poz. 1147",
 "podstawa_duzy": 3136.2,
 "podstawa_preferencyjna": [
  [
   1,
   780.0
  ]
 ],
 "zdrowotna_proc": 9.0,
 "zdrowotna_stala": 362.34,
 "zdrowotna_stala_od_podatku": 312.02
} as const
export const KONTA_EMERYTALNE = {
 "ike": 15681.0,
 "ikze": 6272.4,
 "ikze_firma": 6272.4,
 "akt_ike": "M.P. 2019 poz. 1055",
 "akt_ikze": "M.P. 2019 poz. 1050",
 "wyplata_ikze_proc": 10.0,
 "ppk_pracownik_proc": 2.0,
 "ppk_firma_proc": 1.5,
 "ppk_powitalna": 250.0,
 "ppk_doplata_roczna": 240.0,
 "ppk_do_zus_proc": 30.0,
 "belka_proc": 19.0
} as const
export const OBLIGACJE = {
 "belka_proc": 19.0
} as const
export const KREDYT = {
 "rekompensata_miesiecy": 36,
 "rekompensata_proc": 3.0
} as const
export const GIELDA = {
 "podatek_proc": 19.0,
 "strata_lat": 5,
 "strata_rocznie_proc": 50.0,
 "strata_jednorazowo": 5000000.0,
 "dywidendy_umowa_proc": {
  "USA": 15.0
 }
} as const
