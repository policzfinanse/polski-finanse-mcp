// Plik zbudowany przez scripts/zbuduj_reguly.py z katalogu reguly/. Nie edytuj ręcznie.
/* eslint-disable */
export const PIT = {
 "stawka_1_proc": 17,
 "stawka_2_proc": 32,
 "prog": 120000.0,
 "kwota_zmniejszajaca": 5100.0,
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
   3010.0
  ]
 ],
 "akt_placy_minimalnej": "Dz.U. 2021 poz. 1690",
 "ryczalt_polowa_zdrowotnej": false,
 "ulga_klasy_sredniej": {
  "od": 68412.0,
  "srodek": 102588.0,
  "do": 133692.0,
  "w_gore": [
   6.68,
   -4566.0
  ],
  "w_dol": [
   -7.35,
   9829.0
  ],
  "dzielnik": 0.17
 }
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
 "limit_30": 177660.0,
 "akt_limitu_30": "M.P. 2021 poz. 1056",
 "podstawa_duzy": 3553.2,
 "podstawa_preferencyjna": [
  [
   1,
   903.0
  ]
 ],
 "zdrowotna_proc": 9.0,
 "zdrowotna_liniowy_proc": 4.9,
 "zdrowotna_min": [
  419.92,
  270.9
 ],
 "srednia_iv_kw": 6221.04,
 "srednia_iv_kw_status": "ogłoszona",
 "ryczalt_progi": [
  [
   60000.0,
   60.0
  ],
  [
   300000.0,
   100.0
  ],
  [
   null,
   180.0
  ]
 ]
} as const
export const KONTA_EMERYTALNE = {
 "ike": 17766.0,
 "ikze": 7106.4,
 "ikze_firma": 10659.6,
 "akt_ike": "M.P. 2021 poz. 1062",
 "akt_ikze": "M.P. 2021 poz. 1055",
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
