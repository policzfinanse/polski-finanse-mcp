// Plik zbudowany przez scripts/zbuduj_reguly.py z katalogu reguly/. Nie edytuj ręcznie.
/* eslint-disable */
export const PIT = {
 "stawka_1_proc": 12,
 "stawka_2_proc": 32,
 "prog": 120000.0,
 "kwota_zmniejszajaca": 3600.0,
 "koszty_etat": 3000.0,
 "liniowy_proc": 19.0,
 "limit_zdrowotnej_liniowy": 15100.0,
 "ulga_na_powrot": 85528.0,
 "ulga_na_powrot_lat": 4,
 "nierejestrowana_okres": "kwartał",
 "nierejestrowana_proc_minimalnej": 225,
 "placa_minimalna": [
  [
   1,
   4950.0
  ]
 ],
 "akt_placy_minimalnej": "Dz.U. 2026 poz. 1213",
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
 "limit_30": 300990.0,
 "akt_limitu_30": "M.P. 2026 poz. 1098",
 "podstawa_duzy": 6019.8,
 "podstawa_preferencyjna": [
  [
   1,
   1485.0
  ]
 ],
 "zdrowotna_proc": 9.0,
 "zdrowotna_liniowy_proc": 4.9,
 "zdrowotna_min": [
  432.54,
  445.5
 ],
 "srednia_iv_kw": 9782.77,
 "srednia_iv_kw_status": "szacunek",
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
 "ike": 30099.0,
 "ikze": 12039.6,
 "ikze_firma": 18059.4,
 "akt_ike": "M.P. 2026 poz. 1081",
 "akt_ikze": "M.P. 2026 poz. 1062",
 "wyplata_ikze_proc": 10.0,
 "ppk_pracownik_proc": 2.0,
 "ppk_firma_proc": 1.5,
 "ppk_powitalna": 250.0,
 "ppk_doplata_roczna": 240.0,
 "ppk_do_zus_proc": 30.0,
 "belka_proc": 19.0,
 "oipe": 30099.0,
 "ppe_dodatkowa": 45148.5,
 "ppe_podstawowa_proc": 7.0
} as const
export const OKI = {
 "stawka_proc": 0.85,
 "czesc_stopy_nbp_proc": 19.0,
 "stawka_min_proc": 0.1,
 "limit_oszczednosci": 25000.0,
 "limit_laczny": 100000.0
} as const
export const OBLIGACJE = {
 "belka_proc": 19.0,
 "oferta_z": "2026-12",
 "serie": {
  "OTS": {
   "seria": "OTS0327",
   "miesiecy": 3,
   "wyplata": "wykup",
   "pierwsza_proc": 2.0,
   "marza_pp": 0,
   "oplata": 0,
   "url": "https://www.obligacjeskarbowe.pl/oferta/"
  },
  "ROR": {
   "seria": "ROR1227",
   "miesiecy": 12,
   "wyplata": "miesiac",
   "pierwsza_proc": 4.0,
   "marza_pp": 0,
   "oplata": 0.5,
   "url": "https://www.obligacjeskarbowe.pl/oferta/"
  },
  "DOR": {
   "seria": "DOR1228",
   "miesiecy": 24,
   "wyplata": "miesiac",
   "pierwsza_proc": 4.15,
   "marza_pp": 0.15,
   "oplata": 0.7,
   "url": "https://www.obligacjeskarbowe.pl/oferta/"
  },
  "TOS": {
   "seria": "TOS1229",
   "miesiecy": 36,
   "wyplata": "wykup",
   "pierwsza_proc": 4.4,
   "marza_pp": 0,
   "oplata": 1,
   "url": "https://www.obligacjeskarbowe.pl/oferta/"
  },
  "COI": {
   "seria": "COI1230",
   "miesiecy": 48,
   "wyplata": "rok",
   "pierwsza_proc": 4.75,
   "marza_pp": 1.5,
   "oplata": 2,
   "url": "https://www.obligacjeskarbowe.pl/oferta/"
  },
  "EDO": {
   "seria": "EDO1236",
   "miesiecy": 120,
   "wyplata": "wykup",
   "pierwsza_proc": 5.35,
   "marza_pp": 2.0,
   "oplata": 3,
   "url": "https://www.obligacjeskarbowe.pl/oferta/"
  },
  "ROS": {
   "seria": "ROS1232",
   "miesiecy": 72,
   "wyplata": "wykup",
   "pierwsza_proc": 5.0,
   "marza_pp": 2.0,
   "oplata": 2,
   "url": "https://www.obligacjeskarbowe.pl/oferta/"
  },
  "ROD": {
   "seria": "ROD1238",
   "miesiecy": 144,
   "wyplata": "wykup",
   "pierwsza_proc": 5.6,
   "marza_pp": 2.5,
   "oplata": 3,
   "url": "https://www.obligacjeskarbowe.pl/oferta/"
  }
 }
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
 },
 "renta_rodzinna_proc": [
  85.0,
  90.0,
  95.0
 ],
 "renta_wdowia_proc": 25.0,
 "renta_wdowia_limit": 3,
 "najnizsza_emerytura": 1978.49
} as const
export const SPOLKA = {
 "cit_proc": 9.0,
 "estonski_proc": 10.0,
 "dywidenda_proc": 19.0,
 "estonski_odliczenie_proc": 90.0,
 "zdrowotna_czesc_sredniej_proc": 100.0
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
export const RODZINA = {
 "macierzynski_tygodni": 20,
 "rodzicielski_tygodni": 41,
 "drugi_rodzic_tygodni": 9,
 "macierzynski_proc": 100.0,
 "rodzicielski_proc": 70.0,
 "rowny_proc": 81.5,
 "aktywny_praca": 1500.0,
 "aktywny_zlobek": 1500.0,
 "aktywny_dom": 500.0,
 "aktywny_miesiace": [
  12,
  36
 ],
 "aktywny_kazdy_proc_minimalnej": 50.0,
 "aktywny_razem_proc_minimalnej": 100.0,
 "zlobek_limit_oplaty": 2200.0
} as const
