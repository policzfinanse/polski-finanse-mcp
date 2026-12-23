// Plik zbudowany przez scripts/zbuduj_core.py, nie edytuj ręcznie.
export interface ParametryObligacji {
  miesiecy: number; okres_mies: number; kapitalizacja: boolean; typ: string; pierwsza: number;
  marza: number; odsetki_wykup: number; oplata: number; oplata_tryb: string;
}

const DANE = {
 "opis": "Parametry na 2027 rok. Źródła: ustawy i obwieszczenia opisane w src/finanse_pl_mcp/oki.py (ZRODLA_OKI). Zwroty akcji: A. Damodaran (NYU Stern), https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html, kursy: NBP, inflacja: GUS.",
 "placa_minimalna": 4950.0,
 "pit": {
  "stawka_1": 0.12,
  "stawka_2": 0.32,
  "prog": 120000.0,
  "kwota_zmniejszajaca": 3600.0,
  "koszty_etat": 3000.0,
  "koszty_zlecenie": 0.2,
  "liniowy": 0.19,
  "belka": 0.19
 },
 "zus": {
  "emerytalna": 0.1952,
  "rentowa": 0.08,
  "chorobowa": 0.0245,
  "wypadkowa": 0.0167,
  "fundusz_pracy": 0.0245,
  "fgsp": 0.001,
  "emerytalna_pracownik": 0.0976,
  "rentowa_pracownik": 0.015,
  "emerytalna_firma": 0.0976,
  "rentowa_firma": 0.065,
  "zdrowotna": 0.09,
  "zdrowotna_min_rok": 5333.04,
  "zdrowotna_liniowy": 0.049,
  "limit_zdrowotnej_liniowy": 15100.0,
  "limit_roczny": 300990.0,
  "prognoza_plac": 10033.0,
  "srednia_iv_kw": 9782.768417716872
 },
 "oki": {
  "stawka_2027": 0.0085,
  "czesc_stopy": 0.19,
  "stawka_min": 0.001,
  "stopa_ref": 0.0375,
  "limit_oszczednosci": 25000.0,
  "limit_laczny": 100000.0
 },
 "dywidendy_umowa": {
  "USA": 0.15
 },
 "ike": {
  "limit": 30099.0
 },
 "ikze": {
  "limit": 12039.6,
  "limit_firma": 18059.4,
  "podatek_wyplaty": 0.1
 },
 "ppk": {
  "powitalna": 250.0,
  "doplata_roczna": 240.0,
  "oplata_max": 0.005
 },
 "strata": {
  "lat": 5,
  "czesc_roczna": 0.5,
  "jednorazowo": 5000000.0
 },
 "ulga_na_powrot": {
  "limit": 85528.0,
  "lat": 4
 },
 "obligacje": {
  "OTS": {
   "miesiecy": 3,
   "okres_mies": 3,
   "kapitalizacja": false,
   "typ": "staly",
   "pierwsza": 0.02,
   "marza": 0,
   "odsetki_wykup": 0.49,
   "oplata": 0,
   "oplata_tryb": "brak"
  },
  "ROR": {
   "miesiecy": 12,
   "okres_mies": 1,
   "kapitalizacja": false,
   "typ": "zmienny",
   "pierwsza": 0.04,
   "marza": 0,
   "odsetki_wykup": 0,
   "oplata": 0.5,
   "oplata_tryb": "pierwszyOkres"
  },
  "DOR": {
   "miesiecy": 24,
   "okres_mies": 1,
   "kapitalizacja": false,
   "typ": "zmienny",
   "pierwsza": 0.0415,
   "marza": 0.0015,
   "odsetki_wykup": 0,
   "oplata": 0.7,
   "oplata_tryb": "pierwszyOkres"
  },
  "TOS": {
   "miesiecy": 36,
   "okres_mies": 12,
   "kapitalizacja": true,
   "typ": "staly",
   "pierwsza": 0.044,
   "marza": 0,
   "odsetki_wykup": 0,
   "oplata": 1,
   "oplata_tryb": "odsetki"
  },
  "COI": {
   "miesiecy": 48,
   "okres_mies": 12,
   "kapitalizacja": false,
   "typ": "inflacja",
   "pierwsza": 0.0475,
   "marza": 0.015,
   "odsetki_wykup": 0,
   "oplata": 2,
   "oplata_tryb": "pierwszyOkres"
  },
  "EDO": {
   "miesiecy": 120,
   "okres_mies": 12,
   "kapitalizacja": true,
   "typ": "inflacja",
   "pierwsza": 0.0535,
   "marza": 0.02,
   "odsetki_wykup": 0,
   "oplata": 3,
   "oplata_tryb": "odsetki"
  },
  "ROS": {
   "miesiecy": 72,
   "okres_mies": 12,
   "kapitalizacja": true,
   "typ": "inflacja",
   "pierwsza": 0.05,
   "marza": 0.02,
   "odsetki_wykup": 0,
   "oplata": 2,
   "oplata_tryb": "odsetki"
  },
  "ROD": {
   "miesiecy": 144,
   "okres_mies": 12,
   "kapitalizacja": true,
   "typ": "inflacja",
   "pierwsza": 0.056,
   "marza": 0.025,
   "odsetki_wykup": 0,
   "oplata": 3,
   "oplata_tryb": "odsetki"
  }
 },
 "majatek_2016": {
  "decyle_zl": [
   7800.0,
   75100.0,
   141500.0,
   199600.0,
   262500.0,
   344500.0,
   444400.0,
   579300.0,
   842700.0
  ],
  "ceny_od_badania": 1.645153,
  "ceny_do": "2026-09"
 },
 "krach": {
  "akcje_usd": {
   "2000": -0.0903,
   "2001": -0.1185,
   "2002": -0.2197,
   "2003": 0.2836,
   "2004": 0.1074,
   "2005": 0.0483,
   "2006": 0.1561,
   "2007": 0.0548,
   "2008": -0.3655,
   "2009": 0.2594,
   "2010": 0.1482,
   "2011": 0.021,
   "2012": 0.1589,
   "2013": 0.3215,
   "2014": 0.1352,
   "2015": 0.0138,
   "2016": 0.1177,
   "2017": 0.2161,
   "2018": -0.0423,
   "2019": 0.3121,
   "2020": 0.1802,
   "2021": 0.2847,
   "2022": -0.1804,
   "2023": 0.2606,
   "2024": 0.2488,
   "2025": 0.1778
  },
  "usdpln": {
   "1999": 4.1483,
   "2000": 4.1432,
   "2001": 3.9863,
   "2002": 3.8388,
   "2003": 3.7405,
   "2004": 2.9904,
   "2005": 3.2613,
   "2006": 2.9105,
   "2007": 2.435,
   "2008": 2.9618,
   "2009": 2.8503,
   "2010": 2.9641,
   "2011": 3.4174,
   "2012": 3.0996,
   "2013": 3.012,
   "2014": 3.5072,
   "2015": 3.9011,
   "2016": 4.1793,
   "2017": 3.4813,
   "2018": 3.7597,
   "2019": 3.7977,
   "2020": 3.7584,
   "2021": 4.06,
   "2022": 4.4018,
   "2023": 3.935,
   "2024": 4.1012,
   "2025": 3.6016
  },
  "inflacja": {
   "2000": 0.085,
   "2001": 0.036,
   "2002": 0.008,
   "2003": 0.017,
   "2004": 0.044,
   "2005": 0.007,
   "2006": 0.014,
   "2007": 0.04,
   "2008": 0.033,
   "2009": 0.035,
   "2010": 0.031,
   "2011": 0.046,
   "2012": 0.024,
   "2013": 0.007,
   "2014": -0.01,
   "2015": -0.005,
   "2016": 0.008,
   "2017": 0.021,
   "2018": 0.011,
   "2019": 0.034,
   "2020": 0.024,
   "2021": 0.086,
   "2022": 0.166,
   "2023": 0.062,
   "2024": 0.047,
   "2025": 0.024
  }
 }
};

export type Params = Omit<typeof DANE, "obligacje" | "krach" | "dywidendy_umowa"> & {
  dywidendy_umowa: Record<string, number>;
  obligacje: Record<string, ParametryObligacji>;
  krach: { akcje_usd: Record<string, number>; usdpln: Record<string, number>; inflacja: Record<string, number> };
};

export const PARAMS: Params = DANE;
