// Plik zbudowany przez scripts/zbuduj_reguly.py z katalogu reguly/. Nie edytuj ręcznie.
/* eslint-disable */
export const PIT = {
 "stawka_1_proc": 12,
 "stawka_2_proc": 32,
 "prog": 120000.0,
 "kwota_zmniejszajaca": 3600.0,
 "koszty_etat": 3000.0,
 "liniowy_proc": 19.0,
 "limit_zdrowotnej_liniowy": 14100.0,
 "ulga_na_powrot": 85528.0,
 "ulga_na_powrot_lat": 4,
 "nierejestrowana_okres": "kwartał",
 "nierejestrowana_proc_minimalnej": 225,
 "placa_minimalna": [
  [
   1,
   4806.0
  ]
 ],
 "akt_placy_minimalnej": "Dz.U. 2025 poz. 1242",
 "danina_proc": 4.0,
 "danina_ponad": 1000000.0,
 "dzieci_mies": [
  92.67,
  92.67,
  166.67,
  225.0
 ],
 "dzieci_limit_dochodu": [
  112000.0,
  56000.0
 ],
 "najem_proc": [
  8.5,
  12.5
 ],
 "najem_prog": 100000.0,
 "najem_prog_malzonkow": 200000.0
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
 "limit_30": 282600.0,
 "akt_limitu_30": "M.P. 2025 poz. 1206",
 "podstawa_duzy": 5652.0,
 "podstawa_preferencyjna": [
  [
   1,
   1441.8
  ]
 ],
 "zdrowotna_proc": 9.0,
 "zdrowotna_liniowy_proc": 4.9,
 "zdrowotna_min": [
  314.96,
  432.54
 ],
 "srednia_iv_kw": 9228.64,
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
 "ike": 28260.0,
 "ikze": 11304.0,
 "ikze_firma": 16956.0,
 "akt_ike": "M.P. 2025 poz. 1202",
 "akt_ikze": "M.P. 2025 poz. 1156",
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
export const CODZIENNE = {
 "belka_proc": 19.0,
 "odsetki_ustawowe_ponad_nbp_pp": 3.5,
 "darowizny": {
  "I": {
   "kwota_wolna": 36120.0,
   "skala": [
    [
     0,
     0,
     3.0
    ],
    [
     11833.0,
     355.0,
     5.0
    ],
    [
     23665.0,
     946.6,
     7.0
    ]
   ]
  },
  "II": {
   "kwota_wolna": 27090.0,
   "skala": [
    [
     0,
     0,
     7.0
    ],
    [
     11833.0,
     828.4,
     9.0
    ],
    [
     23665.0,
     1893.3,
     12.0
    ]
   ]
  },
  "III": {
   "kwota_wolna": 5733.0,
   "skala": [
    [
     0,
     0,
     12.0
    ],
    [
     11833.0,
     1420.0,
     16.0
    ],
    [
     23665.0,
     3313.2,
     20.0
    ]
   ]
  }
 }
} as const
export const AUTO = {
 "limit": {
  "spalinowe": 100000.0,
  "niskoemisyjne": 150000.0,
  "elektryk": 225000.0
 },
 "vat_proc": 23.0,
 "vat_mieszany_proc": 50.0,
 "poza_kosztami_mieszany_proc": 25.0
} as const
