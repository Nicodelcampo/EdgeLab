# Fábrica SQX — resultados en vivo (sólo DESC)

Estado: VIVO — se regenera al terminar cada lote (`tools/sqx_vivo.py`). Última: 2026-12-03 04:37. No selecciona ni lee REP/HOLDOUT: la decisión es `fabrica_sqx.py seleccionar` + `confirmar` (ADENDA_V3).

- `pctl_vs_placebo`: fracción de semillas placebo de la MISMA estrategia con t menor que el real (0,5 = como el azar).
- Mirar esto no elige nada: la selección es mecánica y está pre-registrada; ningún umbral se cambia por lo que muestre.

## Por familia

| familia | estrategias | viables | t_mediano | frac_t_pos | semillas | pctl_mediano |
|---|---|---|---|---|---|---|
| F01 | 12 | 9 | 0.62 | 0.83 | 10 | 0.6 |
| F02 | 12 | 11 | 0.93 | 0.83 | 10 | 0.8 |
| F03 | 16 | 14 | -0.26 | 0.19 | 10 | 0.5 |
| F05 | 12 | 4 | 0.36 | 0.83 | 10 | 0.6 |
| F14 | 4 | 4 | -0.79 | 0.5 | 10 | 0.25 |
| F15 | 2 | 2 | 2.04 | 1 | 10 | 1 |
| F17 | 4 | 4 | -1.99 | 0.25 | 10 | 0.3 |
| F18 | 4 | 4 | -1.87 | 0 | 10 | 0.55 |
| F19 | 16 | 16 | -0.58 | 0.44 | 10 | 0.25 |
| G01 | 8 | 0 | 1.03 | 1 | 4 | 0.9 |
| G06 | 4 | 4 | -2.42 | 0 | 10 | 0.3 |
| G07 | 4 | 3 | -1.55 | 0 | 10 | 0.75 |
| G15 | 2 | 2 | -1.39 | 0.5 | 10 | 0.5 |
| H01 | 4 | 3 | 0.52 | 1 | 5 | 0.75 |
| H02 | 4 | 3 | 0.56 | 0.75 | 10 | 0.55 |
| H03 | 12 | 12 | 0.03 | 0.5 | 10 | 0.45 |
| H04 | 12 | 12 | 0.07 | 0.5 | 10 | 0.55 |
| H05 | 8 | 0 | -0.02 | 0.5 | 10 | 0.65 |
| J01 | 2 | 2 | 2.38 | 1 | 10 | 1 |
| J02 | 2 | 1 | 0.35 | 0.5 | 10 | 0.95 |
| J03 | 3 | 3 | -2.96 | 0 | 0 | 0.4 |
| J04 | 10 | 10 | -2.14 | 0 | 0 | 0.35 |
| J05 | 4 | 4 | -1.72 | 0 | 0 | 0.3 |
| J06 | 3 | 2 | 1.07 | 0.67 | 0 | 0.6 |
| K01 | 12 | 12 | -0.83 | 0.25 | 0 | 1 |
| K02 | 12 | 5 | -0.36 | 0.33 | 0 | 1 |
| K03 | 8 | 8 | -1.12 | 0.12 | 0 | 0.25 |
| K04 | 8 | 8 | -0.47 | 0.12 | 0 | 0.75 |
| K05 | 8 | 5 | -1.46 | 0 | 0 | 0 |

## Por estrategia

| estrategia | familia | inst | estado | ops | neto | t | semillas | t_placebo_medio | pctl_vs_placebo | viable | V1_frecuencia | V2_mov_friccion |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F01__ES__k0.0 | F01 | ES | nueva | 881 | 0.656 | 0.79 | 10 | 0.43 | 0.6 | True | True | True |
| F01__ES__k0.5 | F01 | ES | nueva | 305 | 1.57 | 0.94 | 10 | -0.321 | 0.9 | True | True | True |
| F01__ES__k1.0 | F01 | ES | nueva | 87 | 0.292 | 0.087 | 10 | -0.226 | 0.6 | False | False | True |
| F01__NQ__k0.0 | F01 | NQ | nueva | 930 | 3.06 | 0.892 | 10 | 0.553 | 0.6 | True | True | True |
| F01__NQ__k0.5 | F01 | NQ | nueva | 329 | 2.28 | 0.36 | 10 | 0.404 | 0.4 | True | True | True |
| F01__NQ__k1.0 | F01 | NQ | nueva | 107 | -8.66 | -0.787 | 10 | -0.077 | 0.1 | True | True | True |
| F01__RTY__k0.0 | F01 | RTY | nueva | 522 | 0.549 | 0.693 | 10 | -0.169 | 0.7 | True | True | True |
| F01__RTY__k0.5 | F01 | RTY | nueva | 175 | 1.16 | 0.763 | 10 | -0.762 | 0.9 | True | True | True |
| F01__RTY__k1.0 | F01 | RTY | nueva | 35 | 1.68 | 0.375 | 10 | -0.009 | 0.5 | False | False | True |
| F01__YM__k0.0 | F01 | YM | nueva | 867 | -0.175 | -0.027 | 10 | 0.349 | 0.2 | True | True | True |
| F01__YM__k0.5 | F01 | YM | nueva | 289 | 7.25 | 0.54 | 10 | 0.039 | 0.6 | True | True | True |
| F01__YM__k1.0 | F01 | YM | nueva | 80 | 42.9 | 1.37 | 10 | 0.08 | 0.9 | False | False | True |
| F02__ES__k0.0 | F02 | ES | nueva | 1929 | 0.499 | 0.958 | 10 | 0.544 | 0.5 | True | True | True |
| F02__ES__k0.5 | F02 | ES | nueva | 677 | 1.29 | 1.19 | 10 | -0.013 | 0.8 | True | True | True |
| F02__ES__k1.0 | F02 | ES | nueva | 197 | -1.63 | -0.816 | 10 | -0.321 | 0.2 | True | True | True |
| F02__NQ__k0.0 | F02 | NQ | nueva | 1936 | 5.45 | 2.4 | 10 | 0.646 | 1 | True | True | True |
| F02__NQ__k0.5 | F02 | NQ | nueva | 675 | 6.35 | 1.4 | 10 | 0.457 | 0.9 | True | True | True |
| F02__NQ__k1.0 | F02 | NQ | nueva | 209 | 5.13 | 0.676 | 10 | 0.011 | 0.8 | True | True | True |
| F02__RTY__k0.0 | F02 | RTY | nueva | 1131 | 0.878 | 1.76 | 10 | -0.099 | 1 | True | True | True |
| F02__RTY__k0.5 | F02 | RTY | nueva | 401 | 1.18 | 1.24 | 10 | -0.864 | 1 | True | True | True |
| F02__RTY__k1.0 | F02 | RTY | nueva | 77 | 0.649 | 0.246 | 10 | -0.015 | 0.6 | False | False | True |
| F02__YM__k0.0 | F02 | YM | nueva | 1924 | -0.244 | -0.06 | 10 | 0.413 | 0.3 | True | True | True |
| F02__YM__k0.5 | F02 | YM | nueva | 661 | 4.67 | 0.568 | 10 | 0.114 | 0.6 | True | True | True |
| F02__YM__k1.0 | F02 | YM | nueva | 160 | 18.4 | 0.894 | 10 | 0.164 | 0.9 | True | True | True |
| F03__ES__sentidocont_u0.2 | F03 | ES | nueva | 503 | -2.02 | -2.26 | 10 | -0.995 | 0.1 | True | True | True |
| F03__ES__sentidocont_u0.4 | F03 | ES | nueva | 126 | -2.83 | -1.25 | 10 | -0.453 | 0.2 | True | True | True |
| F03__ES__sentidorev_u0.2 | F03 | ES | nueva | 503 | -0.039 | -0.042 | 10 | -0.284 | 0.5 | True | True | True |
| F03__ES__sentidorev_u0.4 | F03 | ES | nueva | 128 | -0.642 | -0.276 | 10 | -0.501 | 0.6 | True | True | True |
| F03__NQ__sentidocont_u0.2 | F03 | NQ | nueva | 476 | -3.78 | -0.992 | 10 | 0.02 | 0.2 | True | True | True |
| F03__NQ__sentidocont_u0.4 | F03 | NQ | nueva | 118 | -0.31 | -0.036 | 10 | 0.157 | 0.5 | True | True | True |
| F03__NQ__sentidorev_u0.2 | F03 | NQ | nueva | 478 | -0.079 | -0.02 | 10 | -0.941 | 0.9 | True | True | True |
| F03__NQ__sentidorev_u0.4 | F03 | NQ | nueva | 119 | -7 | -0.738 | 10 | -0.818 | 0.5 | True | True | True |
| F03__RTY__sentidocont_u0.2 | F03 | RTY | nueva | 285 | -1.46 | -1.28 | 10 | -0.457 | 0 | True | True | True |
| F03__RTY__sentidocont_u0.4 | F03 | RTY | nueva | 75 | -0.476 | -0.136 | 10 | -0.287 | 0.6 | False | False | True |
| F03__RTY__sentidorev_u0.2 | F03 | RTY | nueva | 289 | 1.01 | 1.09 | 10 | -0.43 | 1 | True | True | True |
| F03__RTY__sentidorev_u0.4 | F03 | RTY | nueva | 77 | 0.806 | 0.395 | 10 | -0.356 | 1 | False | False | True |
| F03__YM__sentidocont_u0.2 | F03 | YM | nueva | 435 | -17.4 | -2.03 | 10 | -0.691 | 0.1 | True | True | True |
| F03__YM__sentidocont_u0.4 | F03 | YM | nueva | 105 | -14.4 | -0.583 | 10 | -0.189 | 0.3 | True | True | True |
| F03__YM__sentidorev_u0.2 | F03 | YM | nueva | 436 | 5.17 | 0.648 | 10 | -0.559 | 0.9 | True | True | True |
| F03__YM__sentidorev_u0.4 | F03 | YM | nueva | 107 | -4.82 | -0.242 | 10 | -0.654 | 0.7 | True | True | True |
| F05__ES__k0.0 | F05 | ES | nueva | 171 | 1.87 | 0.507 | 10 | 0.427 | 0.3 | True | True | True |
| F05__ES__k1.0 | F05 | ES | nueva | 85 | 7.62 | 1.22 | 10 | 0.587 | 0.7 | False | False | True |
| F05__ES__k2.0 | F05 | ES | nueva | 33 | -2.78 | -0.201 | 10 | 0.401 | 0.3 | False | False | True |
| F05__NQ__k0.0 | F05 | NQ | nueva | 167 | 6.7 | 0.435 | 10 | 0.481 | 0.5 | True | True | True |
| F05__NQ__k1.0 | F05 | NQ | nueva | 90 | 27.9 | 1.17 | 10 | 0.271 | 0.8 | False | False | True |
| F05__NQ__k2.0 | F05 | NQ | nueva | 25 | 103 | 3.21 | 10 | -0.183 | 1 | False | False | True |
| F05__RTY__k0.0 | F05 | RTY | nueva | 103 | -0.741 | -0.196 | 10 | -0.172 | 0.6 | True | True | True |
| F05__RTY__k1.0 | F05 | RTY | nueva | 39 | 2.11 | 0.286 | 10 | -0.588 | 0.9 | False | False | True |
| F05__RTY__k2.0 | F05 | RTY | nueva | 16 | 0.069 | 0.005 | 10 | -0.483 | 0.6 | False | False | True |
| F05__YM__k0.0 | F05 | YM | nueva | 163 | 6.32 | 0.211 | 10 | 0.517 | 0.5 | True | True | True |
| F05__YM__k1.0 | F05 | YM | nueva | 77 | 29.1 | 0.528 | 10 | 0.077 | 0.7 | False | False | True |
| F05__YM__k2.0 | F05 | YM | nueva | 31 | 0.602 | 0.005 | 10 | -0.348 | 0.5 | False | False | True |
| F14__CL__sentidocont_u0.0 | F14 | CL | nueva | 420 | 0.027 | 0.662 | 10 | -0.882 | 0.9 | True | True | True |
| F14__CL__sentidocont_u0.15 | F14 | CL | nueva | 171 | 0.012 | 0.212 | 10 | -0.019 | 0.5 | True | True | True |
| F14__CL__sentidorev_u0.0 | F14 | CL | nueva | 420 | -0.083 | -1.79 | 10 | 0.023 | 0 | True | True | True |
| F14__CL__sentidorev_u0.15 | F14 | CL | nueva | 171 | -0.124 | -2.15 | 10 | -0.282 | 0 | True | True | True |
| F15__USDJPY__e0300 | F15 | USDJPY | nueva | 468 | 0.034 | 2.73 | 10 | -2.5 | 1 | True | True | True |
| F15__USDJPY__e0700 | F15 | USDJPY | nueva | 579 | 0.011 | 1.35 | 10 | -3.92 | 1 | True | True | True |
| F17__GC__sentidocont_u0.2 | F17 | GC | nueva | 914 | -0.341 | -0.912 | 10 | -1.47 | 0.4 | True | True | True |
| F17__GC__sentidocont_u0.4 | F17 | GC | nueva | 308 | 0.658 | 0.825 | 10 | -0.877 | 0.8 | True | True | True |
| F17__GC__sentidorev_u0.2 | F17 | GC | nueva | 914 | -1.03 | -3.06 | 10 | -2.6 | 0.2 | True | True | True |
| F17__GC__sentidorev_u0.4 | F17 | GC | nueva | 308 | -2.18 | -3.45 | 10 | -1.67 | 0.2 | True | True | True |
| F18__EURUSD__sentidocont_u0.2 | F18 | EURUSD | nueva | 797 | -0 | -2.86 | 10 | -2.67 | 0.5 | True | True | True |
| F18__EURUSD__sentidocont_u0.4 | F18 | EURUSD | nueva | 195 | -0 | -0.619 | 10 | -1.83 | 0.8 | True | True | True |
| F18__EURUSD__sentidorev_u0.2 | F18 | EURUSD | nueva | 797 | -0 | -1.08 | 10 | -1.62 | 0.6 | True | True | True |
| F18__EURUSD__sentidorev_u0.4 | F18 | EURUSD | nueva | 195 | -0.001 | -2.67 | 10 | -1.06 | 0 | True | True | True |
| F19__ES__k1.5_sentidocont | F19 | ES | nueva | 702 | -4.67 | -4.49 | 10 | -0.222 | 0 | True | True | True |
| F19__ES__k1.5_sentidorev | F19 | ES | nueva | 704 | 0.877 | 0.557 | 10 | -1.06 | 0.9 | True | True | True |
| F19__ES__k2.0_sentidocont | F19 | ES | nueva | 214 | -7.62 | -3.57 | 10 | -0.012 | 0 | True | True | True |
| F19__ES__k2.0_sentidorev | F19 | ES | nueva | 214 | 4.76 | 1.11 | 10 | -0.884 | 0.8 | True | True | True |
| F19__NQ__k1.5_sentidocont | F19 | NQ | nueva | 667 | -20 | -4.53 | 10 | -0.293 | 0 | True | True | True |
| F19__NQ__k1.5_sentidorev | F19 | NQ | nueva | 666 | 15.5 | 2.32 | 10 | -0.238 | 1 | True | True | True |
| F19__NQ__k2.0_sentidocont | F19 | NQ | nueva | 199 | -18 | -1.97 | 10 | -1.03 | 0 | True | True | True |
| F19__NQ__k2.0_sentidorev | F19 | NQ | nueva | 199 | 22.2 | 1.21 | 10 | 0.472 | 0.8 | True | True | True |
| F19__RTY__k1.5_sentidocont | F19 | RTY | nueva | 275 | -1.88 | -1.34 | 10 | 0.166 | 0 | True | True | True |
| F19__RTY__k1.5_sentidorev | F19 | RTY | nueva | 275 | 0.611 | 0.339 | 10 | -0.671 | 1 | True | True | True |
| F19__RTY__k2.0_sentidocont | F19 | RTY | nueva | 101 | -1.74 | -0.791 | 10 | -0.028 | 0.2 | True | True | True |
| F19__RTY__k2.0_sentidorev | F19 | RTY | nueva | 101 | -1.35 | -0.364 | 10 | -0.291 | 0.3 | True | True | True |
| F19__YM__k1.5_sentidocont | F19 | YM | nueva | 651 | -29.5 | -3.48 | 10 | -0.4 | 0 | True | True | True |
| F19__YM__k1.5_sentidorev | F19 | YM | nueva | 652 | 3.62 | 0.303 | 10 | -0.388 | 0.6 | True | True | True |
| F19__YM__k2.0_sentidocont | F19 | YM | nueva | 203 | -56.1 | -3.48 | 10 | -0.242 | 0 | True | True | True |
| F19__YM__k2.0_sentidorev | F19 | YM | nueva | 203 | 38.2 | 1.23 | 10 | -0.358 | 1 | True | True | True |
| G01__ES__k1.0 | G01 | ES | nueva | 57 | 5.08 | 0.951 | 10 | -0.399 | 1 | False | False | True |
| G01__ES__k1.5 | G01 | ES | nueva | 10 | 11.2 | 0.947 | 10 | -0.953 | 1 | False | False | True |
| G01__NQ__k1.0 | G01 | NQ | nueva | 65 | 12.3 | 0.696 | 10 | -0.554 | 0.9 | False | False | True |
| G01__NQ__k1.5 | G01 | NQ | nueva | 13 | 43.1 | 1.24 | 10 | 0.228 | 0.8 | False | False | True |
| G01__RTY__k1.0 | G01 | RTY | nueva | 33 | 2.11 | 0.431 | 10 | -0.117 | 0.7 | False | False | True |
| G01__RTY__k1.5 | G01 | RTY | nueva | 9 | 9.43 | 1.23 | 4 | -1.41 | 1 | False | False | True |
| G01__YM__k1.0 | G01 | YM | nueva | 51 | 38.5 | 1.38 | 10 | -0.618 | 0.9 | False | False | True |
| G01__YM__k1.5 | G01 | YM | nueva | 13 | 65.9 | 1.11 | 10 | -0.629 | 0.8 | False | False | True |
| G06__EURUSD__u0.15 | G06 | EURUSD | nueva | 839 | -0 | -3.09 | 10 | -2.62 | 0.1 | True | True | True |
| G06__EURUSD__u0.3 | G06 | EURUSD | nueva | 281 | -0 | -1.58 | 10 | -0.694 | 0.2 | True | True | True |
| G06__GBPUSD__u0.15 | G06 | GBPUSD | nueva | 871 | -0 | -4.26 | 10 | -4.33 | 0.4 | True | True | True |
| G06__GBPUSD__u0.3 | G06 | GBPUSD | nueva | 261 | -0 | -1.74 | 10 | -2.21 | 0.7 | True | True | True |
| G07__EURUSD__k0.25 | G07 | EURUSD | nueva | 716 | -0 | -0.927 | 10 | -1.86 | 0.8 | True | True | True |
| G07__EURUSD__k0.5 | G07 | EURUSD | nueva | 102 | -0 | -1.29 | 10 | -0.859 | 0.4 | False | False | True |
| G07__USDJPY__k0.25 | G07 | USDJPY | nueva | 1359 | -0.024 | -3.19 | 10 | -4.68 | 0.7 | True | True | True |
| G07__USDJPY__k0.5 | G07 | USDJPY | nueva | 408 | -0.026 | -1.82 | 10 | -2.65 | 0.8 | True | True | True |
| G15__NG__sentidocont | G15 | NG | nueva | 407 | 0.002 | 0.655 | 10 | -1.28 | 1 | True | True | True |
| G15__NG__sentidorev | G15 | NG | nueva | 410 | -0.011 | -3.43 | 10 | -1.01 | 0 | True | True | True |
| H01__ES__u0.75 | H01 | ES | nueva | 213 | 0.604 | 0.621 | 10 | 0.361 | 0.7 | True | True | True |
| H01__NQ__u0.75 | H01 | NQ | nueva | 139 | 1.78 | 0.402 | 8 | -0.356 | 0.625 | True | True | True |
| H01__RTY__u0.75 | H01 | RTY | nueva | 29 | 0.681 | 0.425 | 5 | 2.56 | 0.8 | False | False | True |
| H01__YM__u0.75 | H01 | YM | nueva | 157 | 6.82 | 0.699 | 10 | -0.299 | 0.9 | True | True | True |
| H02__ES__u0.85 | H02 | ES | nueva | 258 | 2.27 | 0.884 | 10 | 0.695 | 0.6 | True | True | True |
| H02__NQ__u0.85 | H02 | NQ | nueva | 215 | 7.62 | 0.778 | 10 | 0.57 | 0.7 | True | True | True |
| H02__RTY__u0.85 | H02 | RTY | nueva | 80 | -0.784 | -0.189 | 10 | -0.17 | 0.4 | False | False | True |
| H02__YM__u0.85 | H02 | YM | nueva | 226 | 7.29 | 0.348 | 10 | 0.145 | 0.5 | True | True | True |
| H03__CL__L21-63-126-252 | H03 | CL | nueva | 224 | 0.05 | 0.147 | 10 | 0.14 | 0.4 | True | True | True |
| H03__ES__L21-63-126-252 | H03 | ES | nueva | 326 | 1.46 | 0.293 | 10 | 0.796 | 0.3 | True | True | True |
| H03__EURUSD__L21-63-126-252 | H03 | EURUSD | nueva | 357 | 0.001 | 0.927 | 10 | -0.893 | 1 | True | True | True |
| H03__GBPUSD__L21-63-126-252 | H03 | GBPUSD | nueva | 353 | -0 | -0.198 | 10 | -0.585 | 0.6 | True | True | True |
| H03__GC__L21-63-126-252 | H03 | GC | nueva | 360 | -0.874 | -0.243 | 10 | 0.619 | 0.2 | True | True | True |
| H03__HG__L21-63-126-252 | H03 | HG | nueva | 221 | -0.007 | -0.719 | 10 | -0.244 | 0.4 | True | True | True |
| H03__NG__L21-63-126-252 | H03 | NG | nueva | 220 | -0.014 | -0.495 | 10 | -0.028 | 0.2 | True | True | True |
| H03__NQ__L21-63-126-252 | H03 | NQ | nueva | 323 | 12.2 | 0.588 | 10 | 0.515 | 0.7 | True | True | True |
| H03__RTY__L21-63-126-252 | H03 | RTY | nueva | 140 | 4.01 | 0.574 | 10 | -0.226 | 0.7 | True | True | True |
| H03__SI__L21-63-126-252 | H03 | SI | nueva | 350 | 0.081 | 0.851 | 10 | -0.133 | 0.9 | True | True | True |
| H03__USDJPY__L21-63-126-252 | H03 | USDJPY | nueva | 368 | -0.009 | -0.08 | 10 | -0.036 | 0.5 | True | True | True |
| H03__YM__L21-63-126-252 | H03 | YM | nueva | 322 | -23.5 | -0.563 | 10 | 0.076 | 0.3 | True | True | True |
| H04__CL__L10-21-42-63 | H04 | CL | nueva | 218 | 0.311 | 0.904 | 10 | 0.336 | 0.7 | True | True | True |
| H04__ES__L10-21-42-63 | H04 | ES | nueva | 321 | 6.38 | 1.27 | 10 | -0.042 | 0.8 | True | True | True |
| H04__EURUSD__L10-21-42-63 | H04 | EURUSD | nueva | 361 | -0.001 | -1.15 | 10 | -0.433 | 0.1 | True | True | True |
| H04__GBPUSD__L10-21-42-63 | H04 | GBPUSD | nueva | 349 | -0.001 | -0.34 | 10 | -0.817 | 0.5 | True | True | True |
| H04__GC__L10-21-42-63 | H04 | GC | nueva | 361 | -2.4 | -0.679 | 10 | 0.334 | 0.2 | True | True | True |
| H04__HG__L10-21-42-63 | H04 | HG | nueva | 218 | -0.008 | -0.737 | 10 | -0.352 | 0.3 | True | True | True |
| H04__NG__L10-21-42-63 | H04 | NG | nueva | 219 | -0.024 | -0.96 | 10 | -0.426 | 0.5 | True | True | True |
| H04__NQ__L10-21-42-63 | H04 | NQ | nueva | 316 | 25.3 | 1.28 | 10 | -0.137 | 0.9 | True | True | True |
| H04__RTY__L10-21-42-63 | H04 | RTY | nueva | 139 | 7.67 | 1.12 | 10 | -0.396 | 0.9 | True | True | True |
| H04__SI__L10-21-42-63 | H04 | SI | nueva | 352 | -0.032 | -0.33 | 10 | -0.644 | 0.6 | True | True | True |
| H04__USDJPY__L10-21-42-63 | H04 | USDJPY | nueva | 369 | 0.094 | 0.863 | 10 | -0.259 | 0.8 | True | True | True |
| H04__YM__L10-21-42-63 | H04 | YM | nueva | 322 | 17.4 | 0.463 | 10 | 0.229 | 0.5 | True | True | True |
| H05__ES__dia | H05 | ES | nueva | 88 | -0.731 | -0.378 | 10 | -0.812 | 0.7 | False | False | True |
| H05__ES__noche | H05 | ES | nueva | 88 | 1.82 | 0.772 | 10 | -0.169 | 0.9 | False | False | True |
| H05__NQ__dia | H05 | NQ | nueva | 88 | -3.97 | -0.358 | 10 | -0.447 | 0.6 | False | False | True |
| H05__NQ__noche | H05 | NQ | nueva | 88 | 5.07 | 0.399 | 10 | -0.302 | 0.8 | False | False | True |
| H05__RTY__dia | H05 | RTY | nueva | 37 | -2.09 | -0.765 | 10 | -0.127 | 0.3 | False | False | True |
| H05__RTY__noche | H05 | RTY | nueva | 37 | 0.999 | 0.293 | 10 | -0.12 | 0.6 | False | False | True |
| H05__YM__dia | H05 | YM | nueva | 88 | -4.74 | -0.333 | 10 | 0.026 | 0.2 | False | False | True |
| H05__YM__noche | H05 | YM | nueva | 88 | 7.39 | 0.406 | 10 | -0.267 | 0.7 | False | False | True |
| J01__USDJPY__e0100 | J01 | USDJPY | nueva | 468 | 0.033 | 2.19 | 10 | -2.04 | 1 | True | True | True |
| J01__USDJPY__e0300 | J01 | USDJPY | nueva | 468 | 0.032 | 2.56 | 10 | -2.53 | 1 | True | True | True |
| J02__USDJPY__u0.0 | J02 | USDJPY | nueva | 363 | -0.001 | -0.071 | 10 | -2.27 | 0.9 | True | True | True |
| J02__USDJPY__u0.25 | J02 | USDJPY | nueva | 98 | 0.019 | 0.78 | 10 | -1.45 | 1 | False | False | True |
| J03__EURUSD__wmr | J03 | EURUSD | nueva | 944 | -0 | -3.65 | 0 |  |  | True | True | True |
| J03__GBPUSD__wmr | J03 | GBPUSD | nueva | 911 | -0 | -2.77 | 0 |  |  | True | True | True |
| J03__USDJPY__wmr | J03 | USDJPY | nueva | 822 | -0.032 | -2.96 | 10 | -2.3 | 0.4 | True | True | True |
| J04__CL__u0.4 | J04 | CL | nueva | 646 | -0.004 | -0.081 | 0 |  |  | True | True | True |
| J04__CL__u0.7 | J04 | CL | nueva | 209 | -0.152 | -1.63 | 0 |  |  | True | True | True |
| J04__ES__u0.4 | J04 | ES | nueva | 667 | -2.76 | -2.2 | 10 | -0.888 | 0.2 | True | True | True |
| J04__ES__u0.7 | J04 | ES | nueva | 199 | -0.64 | -0.23 | 10 | -0.583 | 0.5 | True | True | True |
| J04__EURUSD__u0.4 | J04 | EURUSD | nueva | 1364 | -0 | -3.92 | 0 |  |  | True | True | True |
| J04__EURUSD__u0.7 | J04 | EURUSD | nueva | 520 | -0.001 | -3.43 | 0 |  |  | True | True | True |
| J04__GBPUSD__u0.4 | J04 | GBPUSD | nueva | 1342 | -0.001 | -4.49 | 0 |  |  | True | True | True |
| J04__GBPUSD__u0.7 | J04 | GBPUSD | nueva | 534 | -0.001 | -3.12 | 0 |  |  | True | True | True |
| J04__NQ__u0.4 | J04 | NQ | nueva | 619 | -11.8 | -2.08 | 0 |  |  | True | True | True |
| J04__NQ__u0.7 | J04 | NQ | nueva | 159 | -12.2 | -1 | 0 |  |  | True | True | True |
| J05__CL__mv | J05 | CL | nueva | 1446 | -0.025 | -0.941 | 0 |  |  | True | True | True |
| J05__ES__mv | J05 | ES | nueva | 1990 | -1.25 | -2.16 | 10 | -1.78 | 0.3 | True | True | True |
| J05__EURUSD__mv | J05 | EURUSD | nueva | 2531 | -0 | -3.57 | 0 |  |  | True | True | True |
| J05__NQ__mv | J05 | NQ | nueva | 1893 | -2.75 | -1.28 | 0 |  |  | True | True | True |
| J06__ES__u0.75 | J06 | ES | nueva | 194 | 1.68 | 1.07 | 10 | 0.261 | 0.6 | True | True | True |
| J06__GC__u0.75 | J06 | GC | nueva | 20 | 3.94 | 1.23 | 0 |  |  | False | False | True |
| J06__NQ__u0.75 | J06 | NQ | nueva | 120 | -3.3 | -0.44 | 0 |  |  | True | True | True |
| K01__CL__u0.20_s0.75 | K01 | CL | nueva | 398 | 0.076 | 1.17 | 4 | -0.543 | 1 | True | True | True |
| K01__ES__u0.20_s0.75 | K01 | ES | nueva | 875 | -0.755 | -0.766 | 0 |  |  | True | True | True |
| K01__EURUSD__u0.20_s0.75 | K01 | EURUSD | nueva | 342 | -0 | -0.888 | 0 |  |  | True | True | True |
| K01__GBPUSD__u0.20_s0.75 | K01 | GBPUSD | nueva | 340 | -0.001 | -2.5 | 0 |  |  | True | True | True |
| K01__GC__u0.20_s0.75 | K01 | GC | nueva | 742 | -0.049 | -0.107 | 0 |  |  | True | True | True |
| K01__HG__u0.20_s0.75 | K01 | HG | nueva | 199 | -0.008 | -3.76 | 0 |  |  | True | True | True |
| K01__NG__u0.20_s0.75 | K01 | NG | nueva | 442 | -0.001 | -0.23 | 0 |  |  | True | True | True |
| K01__NQ__u0.20_s0.75 | K01 | NQ | nueva | 1074 | 5.19 | 1.45 | 0 |  |  | True | True | True |
| K01__RTY__u0.20_s0.75 | K01 | RTY | nueva | 536 | 0.097 | 0.107 | 0 |  |  | True | True | True |
| K01__SI__u0.20_s0.75 | K01 | SI | nueva | 682 | -0.034 | -2.33 | 0 |  |  | True | True | True |
| K01__USDJPY__u0.20_s0.75 | K01 | USDJPY | nueva | 219 | -0.081 | -2.02 | 0 |  |  | True | True | True |
| K01__YM__u0.20_s0.75 | K01 | YM | nueva | 974 | -11.3 | -1.71 | 0 |  |  | True | True | True |
| K02__CL__u0.15_c0.85 | K02 | CL | nueva | 71 | 0.291 | 2.07 | 4 | -0.21 | 1 | False | False | True |
| K02__ES__u0.15_c0.85 | K02 | ES | nueva | 224 | -2.87 | -2.23 | 0 |  |  | True | True | True |
| K02__EURUSD__u0.15_c0.85 | K02 | EURUSD | nueva | 44 | -0 | -0.46 | 0 |  |  | False | False | True |
| K02__GBPUSD__u0.15_c0.85 | K02 | GBPUSD | nueva | 44 | -0.001 | -1.43 | 0 |  |  | False | False | True |
| K02__GC__u0.15_c0.85 | K02 | GC | nueva | 112 | 0.909 | 0.944 | 0 |  |  | True | True | True |
| K02__HG__u0.15_c0.85 | K02 | HG | nueva | 31 | -0.015 | -2.54 | 0 |  |  | False | False | True |
| K02__NG__u0.15_c0.85 | K02 | NG | nueva | 86 | 0.002 | 0.227 | 0 |  |  | False | False | True |
| K02__NQ__u0.15_c0.85 | K02 | NQ | nueva | 233 | -1.34 | -0.255 | 0 |  |  | True | True | True |
| K02__RTY__u0.15_c0.85 | K02 | RTY | nueva | 91 | 0.318 | 0.197 | 0 |  |  | False | False | True |
| K02__SI__u0.15_c0.85 | K02 | SI | nueva | 103 | -0.062 | -1.1 | 0 |  |  | True | True | True |
| K02__USDJPY__u0.15_c0.85 | K02 | USDJPY | nueva | 38 | -0.014 | -0.165 | 0 |  |  | False | False | True |
| K02__YM__u0.15_c0.85 | K02 | YM | nueva | 239 | -24.1 | -2.75 | 0 |  |  | True | True | True |
| K03__CL__k0.60_s0.70 | K03 | CL | nueva | 750 | -0.038 | -1.09 | 4 | -0.278 | 0.25 | True | True | True |
| K03__ES__k0.60_s0.70 | K03 | ES | nueva | 857 | -0.364 | -0.409 | 0 |  |  | True | True | True |
| K03__GC__k0.60_s0.70 | K03 | GC | nueva | 1090 | -0.115 | -0.348 | 0 |  |  | True | True | True |
| K03__NG__k0.60_s0.70 | K03 | NG | nueva | 641 | -0.003 | -1.14 | 0 |  |  | True | True | True |
| K03__NQ__k0.60_s0.70 | K03 | NQ | nueva | 1001 | 1.58 | 0.497 | 0 |  |  | True | True | True |
| K03__RTY__k0.60_s0.70 | K03 | RTY | nueva | 455 | -1.19 | -1.47 | 0 |  |  | True | True | True |
| K03__SI__k0.60_s0.70 | K03 | SI | nueva | 1010 | -0.021 | -2.13 | 0 |  |  | True | True | True |
| K03__YM__k0.60_s0.70 | K03 | YM | nueva | 858 | -9.49 | -1.49 | 0 |  |  | True | True | True |
| K04__CL__g0.15_u0.15 | K04 | CL | nueva | 228 | 0.098 | 1.18 | 4 | -0.976 | 0.75 | True | True | True |
| K04__ES__g0.15_u0.15 | K04 | ES | nueva | 442 | -0.503 | -0.423 | 0 |  |  | True | True | True |
| K04__EURUSD__g0.15_u0.15 | K04 | EURUSD | nueva | 182 | -0.001 | -2.1 | 0 |  |  | True | True | True |
| K04__GBPUSD__g0.15_u0.15 | K04 | GBPUSD | nueva | 195 | -0.001 | -1.01 | 0 |  |  | True | True | True |
| K04__GC__g0.15_u0.15 | K04 | GC | nueva | 403 | -0.2 | -0.332 | 0 |  |  | True | True | True |
| K04__NQ__g0.15_u0.15 | K04 | NQ | nueva | 458 | -0.338 | -0.066 | 0 |  |  | True | True | True |
| K04__RTY__g0.15_u0.15 | K04 | RTY | nueva | 205 | -1.78 | -1.25 | 0 |  |  | True | True | True |
| K04__YM__g0.15_u0.15 | K04 | YM | nueva | 497 | -4.35 | -0.514 | 0 |  |  | True | True | True |
| K05__CL__e0.90_s0.75 | K05 | CL | nueva | 111 | -0.471 | -3.27 | 4 | 0.733 | 0 | True | True | True |
| K05__ES__e0.90_s0.75 | K05 | ES | nueva | 169 | -5.22 | -1.7 | 0 |  |  | True | True | True |
| K05__EURUSD__e0.90_s0.75 | K05 | EURUSD | nueva | 43 | -0 | -0.242 | 0 |  |  | False | False | True |
| K05__GC__e0.90_s0.75 | K05 | GC | nueva | 182 | -3.63 | -2.73 | 0 |  |  | True | True | True |
| K05__NQ__e0.90_s0.75 | K05 | NQ | nueva | 162 | -18.8 | -1.7 | 0 |  |  | True | True | True |
| K05__RTY__e0.90_s0.75 | K05 | RTY | nueva | 59 | -2.88 | -0.907 | 0 |  |  | False | False | True |
| K05__USDJPY__e0.90_s0.75 | K05 | USDJPY | nueva | 99 | -0.091 | -1.24 | 0 |  |  | False | False | True |
| K05__YM__e0.90_s0.75 | K05 | YM | nueva | 197 | -1.88 | -0.097 | 0 |  |  | True | True | True |
