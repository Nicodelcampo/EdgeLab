# Exploración — edgelab.research.externas_estructurales_a5 (NO confirma nada)

Generado por `edgelab/research/analizar_tabla.py`. Una celda por debajo del percentil 95 del nulo de la búsqueda no se distingue
del azar; las de fricción > 0.08 R no son elegibles. Lo que se congele se prueba en datos no mirados (`congelar`).

## todos — 50983 eventos, 124 celdas

Nulo de la búsqueda: mejor t por azar mediana 2.16, p95 3.10.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| ES3 | P_obj_stop_fin | vwapD_lejos_hacia | 53 | +0.230 | +0.163 | +1.12 | 4 | 0.128 | 0.063 | no |
| ES4 | P_obj_stop_fin | ivr_20 | 937 | +0.083 | +0.020 | +0.74 | 4 | 0.217 | 0.054 | no |
| ES2 | P_obj_stop_fin | vwapNY_hacia | 39 | +0.208 | +0.120 | +0.68 | 4 | 0.254 | 0.077 | no |
| ES4 | P_obj_stop_fin | vwapD_contra | 91 | +0.122 | +0.054 | +0.60 | 3 | 0.271 | 0.057 | no |
| ES4 | P_obj_stop_fin | vwapNY_contra | 34 | +0.075 | +0.011 | +0.08 | 3 | 0.472 | 0.051 | no |
| ES8 | P_obj_stop_fin | vwapNY_hacia | 159 | +0.070 | -0.002 | -0.04 | 3 | 0.512 | 0.065 | no |
| ES8 | P_obj_stop_fin | vwapNY_lejos_hacia | 48 | +0.042 | -0.026 | -0.21 | 2 | 0.579 | 0.070 | no |
| ES4 | P_obj_stop_fin | vwapNY_lejos | 1893 | +0.063 | -0.006 | -0.31 | 2 | 0.644 | 0.059 | no |
| ES4 | P_obj_stop_fin | vwap_ambos_contra | 32 | +0.018 | -0.044 | -0.33 | 2 | 0.622 | 0.051 | no |
| ES4 | P_obj_stop_fin | no_fomc | 2023 | +0.063 | -0.006 | -0.33 | 2 | 0.613 | 0.059 | no |
| ES4 | P_obj_stop_fin | vwapNY_lejos_hacia | 1889 | +0.063 | -0.006 | -0.34 | 2 | 0.645 | 0.059 | no |
| ES8 | P_obj_stop_fin | vwap_ambos_hacia | 57 | +0.046 | -0.033 | -0.35 | 2 | 0.629 | 0.078 | no |
| ES8 | P_obj_stop_fin | vwapD_hacia | 100 | +0.051 | -0.025 | -0.35 | 2 | 0.634 | 0.073 | no |
| ES4 | P_obj_stop_fin | vix_40 | 2031 | +0.063 | -0.007 | -0.37 | 2 | 0.658 | 0.060 | no |
| ES4 | P_obj_stop_fin | sin_early_close | 2077 | +0.061 | -0.008 | -0.44 | 2 | 0.659 | 0.059 | no |
| ES4 | P_obj_stop_fin | todos | 2117 | +0.060 | -0.010 | -0.53 | 2 | 0.721 | 0.059 | no |
| ES4 | P_obj_stop_fin | vwapNY_hacia | 2083 | +0.060 | -0.010 | -0.54 | 2 | 0.723 | 0.060 | no |
| ES4 | P_obj_stop_fin | vwapD_hacia | 2026 | +0.057 | -0.012 | -0.68 | 2 | 0.777 | 0.060 | no |
| ES4 | P_obj_stop_fin | vwap_ambos_hacia | 2024 | +0.056 | -0.013 | -0.72 | 2 | 0.777 | 0.060 | no |
| ES4 | P_obj_stop_fin | vix_bajo | 1710 | +0.059 | -0.015 | -0.77 | 2 | 0.799 | 0.063 | no |
| ES6 | P_obj_stop_fin | vwapNY_contra | 841 | +0.040 | -0.022 | -0.84 | 2 | 0.808 | 0.051 | no |
| ES6 | P_obj_stop_fin | vwap_ambos_contra | 206 | +0.014 | -0.051 | -0.99 | 2 | 0.843 | 0.056 | no |
| ES5 | P_obj_stop_fin | vwapNY_lejos | 891 | +0.031 | -0.047 | -1.24 | 1 | 0.893 | 0.064 | no |
| ES5 | P_obj_stop_fin | vwapD_lejos | 950 | +0.028 | -0.048 | -1.32 | 1 | 0.916 | 0.062 | no |
| ES5 | P_obj_stop_fin | vwapNY_lejos_hacia | 152 | -0.047 | -0.120 | -1.33 | 1 | 0.904 | 0.058 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| ES3 | vwapD_lejos_hacia | +1.12 | +0.04 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES4 | ivr_20 | +0.74 | -0.35 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES2 | vwapNY_hacia | +0.68 | -0.40 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES4 | vwapD_contra | +0.60 | -0.49 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES4 | vwapNY_contra | +0.08 | -1.01 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:6E/DESC — 12511 eventos, 110 celdas

Nulo de la búsqueda: mejor t por azar mediana 2.08, p95 2.88.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| ES6 | P_obj_stop_fin | vwapNY_contra | 80 | +0.147 | +0.095 | +1.12 | 4 | 0.121 | 0.050 | no |
| ES2 | P_obj_stop_fin | vix_bajo | 1148 | +0.072 | +0.023 | +0.93 | 5 | 0.169 | 0.046 | no |
| ES5 | P_obj_stop_fin | vwapNY_hacia | 87 | +0.179 | +0.126 | +0.91 | 3 | 0.184 | 0.053 | no |
| ES2 | P_obj_stop_fin | vwapD_lejos | 1411 | +0.066 | +0.020 | +0.91 | 4 | 0.184 | 0.044 | no |
| ES2 | P_obj_stop_fin | vwapD_contra | 1413 | +0.066 | +0.020 | +0.89 | 4 | 0.202 | 0.044 | no |
| ES2 | P_obj_stop_fin | todos | 1413 | +0.066 | +0.020 | +0.89 | 4 | 0.202 | 0.044 | no |
| ES2 | P_obj_stop_fin | vwap_ambos_contra | 1406 | +0.065 | +0.019 | +0.86 | 3 | 0.209 | 0.044 | no |
| ES2 | P_obj_stop_fin | vwapNY_contra | 1406 | +0.065 | +0.019 | +0.86 | 3 | 0.209 | 0.044 | no |
| ES2 | P_obj_stop_fin | ivr_20 | 648 | +0.070 | +0.027 | +0.86 | 3 | 0.204 | 0.040 | no |
| ES2 | P_obj_stop_fin | sin_early_close | 1396 | +0.065 | +0.019 | +0.86 | 4 | 0.201 | 0.044 | no |
| ES2 | P_obj_stop_fin | vix_40 | 1369 | +0.065 | +0.018 | +0.79 | 4 | 0.212 | 0.044 | no |
| ES3 | P_obj_stop_fin | ivr_20 | 527 | +0.077 | +0.030 | +0.69 | 3 | 0.261 | 0.044 | no |
| ES4 | P_obj_stop_fin | vix_bajo | 387 | +0.080 | +0.027 | +0.65 | 4 | 0.268 | 0.052 | no |
| ES2 | P_obj_stop_fin | no_fomc | 1339 | +0.059 | +0.013 | +0.60 | 2 | 0.271 | 0.044 | no |
| ES2 | P_obj_stop_fin | vwapNY_lejos | 1357 | +0.056 | +0.010 | +0.46 | 2 | 0.334 | 0.044 | no |
| ES4 | P_obj_stop_fin | no_fomc | 471 | +0.066 | +0.016 | +0.43 | 3 | 0.316 | 0.049 | no |
| ES6 | P_obj_stop_fin | vwapD_contra | 80 | +0.091 | +0.041 | +0.42 | 4 | 0.346 | 0.049 | no |
| ES4 | P_obj_stop_fin | vix_40 | 473 | +0.062 | +0.011 | +0.30 | 4 | 0.396 | 0.050 | no |
| ES4 | P_obj_stop_fin | vwapNY_lejos | 463 | +0.060 | +0.010 | +0.27 | 3 | 0.400 | 0.050 | no |
| ES3 | P_obj_stop_fin | vwapD_lejos | 914 | +0.058 | +0.007 | +0.22 | 4 | 0.403 | 0.050 | no |
| ES4 | P_obj_stop_fin | vwapNY_lejos_hacia | 461 | +0.056 | +0.006 | +0.16 | 2 | 0.461 | 0.050 | no |
| ES3 | P_obj_stop_fin | vwapNY_lejos | 1040 | +0.055 | +0.005 | +0.15 | 4 | 0.454 | 0.050 | no |
| ES4 | P_obj_stop_fin | sin_early_close | 488 | +0.054 | +0.004 | +0.11 | 2 | 0.463 | 0.049 | no |
| ES4 | P_obj_stop_fin | ivr_20 | 244 | +0.052 | +0.004 | +0.08 | 2 | 0.489 | 0.047 | no |
| ES3 | P_obj_stop_fin | vwapD_contra | 1048 | +0.052 | +0.001 | +0.05 | 3 | 0.475 | 0.050 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| ES6 | vwapNY_contra | +1.12 | +0.05 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES2 | vix_bajo | +0.93 | -0.15 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES5 | vwapNY_hacia | +0.91 | -0.17 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES2 | vwapD_lejos | +0.91 | -0.17 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES2 | vwapD_contra | +0.89 | -0.18 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:CL/DESC — 10521 eventos, 113 celdas

Nulo de la búsqueda: mejor t por azar mediana 2.11, p95 3.10.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| ES4 | P_obj_stop_fin | vwapNY_lejos | 421 | +0.077 | +0.038 | +0.96 | 2 | 0.163 | 0.038 | no |
| ES4 | P_obj_stop_fin | vwapNY_lejos_hacia | 421 | +0.077 | +0.038 | +0.96 | 2 | 0.163 | 0.038 | no |
| ES4 | P_obj_stop_fin | vix_bajo | 374 | +0.082 | +0.040 | +0.94 | 4 | 0.163 | 0.039 | no |
| ES4 | P_obj_stop_fin | vwapNY_hacia | 460 | +0.069 | +0.030 | +0.79 | 3 | 0.208 | 0.038 | no |
| ES4 | P_obj_stop_fin | vwap_ambos_hacia | 448 | +0.069 | +0.030 | +0.79 | 3 | 0.220 | 0.038 | no |
| ES4 | P_obj_stop_fin | vwapD_hacia | 448 | +0.069 | +0.030 | +0.79 | 3 | 0.220 | 0.038 | no |
| ES4 | P_obj_stop_fin | todos | 467 | +0.068 | +0.029 | +0.77 | 3 | 0.217 | 0.038 | no |
| ES4 | P_obj_stop_fin | sin_early_close | 457 | +0.067 | +0.028 | +0.73 | 3 | 0.243 | 0.038 | no |
| ES4 | P_obj_stop_fin | ivr_20 | 198 | +0.077 | +0.042 | +0.72 | 4 | 0.249 | 0.034 | no |
| ES4 | P_obj_stop_fin | vix_40 | 450 | +0.062 | +0.022 | +0.58 | 3 | 0.279 | 0.038 | no |
| ES4 | P_obj_stop_fin | no_fomc | 449 | +0.060 | +0.021 | +0.54 | 3 | 0.312 | 0.037 | no |
| ES6 | P_obj_stop_fin | vwapNY_contra | 337 | +0.052 | +0.014 | +0.32 | 3 | 0.385 | 0.039 | no |
| ES4 | P_obj_stop_fin | vwapD_lejos_hacia | 367 | +0.044 | +0.005 | +0.11 | 2 | 0.452 | 0.038 | no |
| ES4 | P_obj_stop_fin | vwapD_lejos | 369 | +0.038 | -0.001 | -0.03 | 2 | 0.513 | 0.038 | no |
| ES6 | P_obj_stop_fin | vwapNY_lejos | 344 | +0.032 | -0.007 | -0.21 | 2 | 0.581 | 0.039 | no |
| ES5 | P_obj_stop_fin | vwapNY_lejos_hacia | 43 | -0.012 | -0.052 | -0.31 | 2 | 0.639 | 0.038 | no |
| ES2 | P_obj_stop_fin | vix_bajo | 838 | +0.029 | -0.010 | -0.38 | 3 | 0.645 | 0.036 | no |
| ES2 | P_obj_stop_fin | no_fomc | 986 | +0.027 | -0.009 | -0.39 | 3 | 0.667 | 0.034 | no |
| ES2 | P_obj_stop_fin | vwapD_lejos | 1005 | +0.027 | -0.009 | -0.40 | 3 | 0.645 | 0.034 | no |
| ES3 | P_obj_stop_fin | vwapD_lejos | 685 | +0.024 | -0.015 | -0.45 | 2 | 0.690 | 0.039 | no |
| ES8 | P_obj_stop_fin | vwapNY_hacia | 35 | -0.019 | -0.059 | -0.47 | 1 | 0.656 | 0.040 | no |
| ES6 | P_obj_stop_fin | vix_bajo | 607 | +0.028 | -0.014 | -0.49 | 2 | 0.694 | 0.041 | no |
| ES2 | P_obj_stop_fin | vix_40 | 989 | +0.026 | -0.012 | -0.49 | 3 | 0.696 | 0.035 | no |
| ES3 | P_obj_stop_fin | vwapD_hacia | 76 | -0.021 | -0.064 | -0.51 | 2 | 0.683 | 0.039 | no |
| ES2 | P_obj_stop_fin | vwapNY_contra | 1028 | +0.025 | -0.012 | -0.51 | 3 | 0.686 | 0.034 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| ES4 | vwapNY_lejos | +0.96 | -0.11 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES4 | vwapNY_lejos_hacia | +0.96 | -0.11 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES4 | vix_bajo | +0.94 | -0.14 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES4 | vwapNY_hacia | +0.79 | -0.29 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES4 | vwap_ambos_hacia | +0.79 | -0.29 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:HG/DESC — 7156 eventos, 111 celdas

Nulo de la búsqueda: mejor t por azar mediana 2.04, p95 2.97.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| ES2 | P_obj_stop_fin | ivr_20 | 274 | -0.023 | -0.105 | -2.39 | 0 | 0.992 | 0.078 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| ES2 | ivr_20 | -2.39 | -3.46 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:NG/DESC — 10421 eventos, 113 celdas

Nulo de la búsqueda: mejor t por azar mediana 2.17, p95 3.03.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| ES5 | P_obj_stop_fin | vwap_ambos_contra | 264 | +0.152 | +0.070 | +1.06 | 4 | 0.156 | 0.077 | no |
| ES5 | P_obj_stop_fin | vwapNY_contra | 265 | +0.148 | +0.065 | +0.99 | 4 | 0.165 | 0.077 | no |
| ES4 | P_obj_stop_fin | ivr_20 | 194 | +0.117 | +0.045 | +0.77 | 3 | 0.229 | 0.071 | no |
| ES8 | P_obj_stop_fin | vwapNY_hacia | 44 | +0.128 | +0.049 | +0.42 | 3 | 0.332 | 0.079 | no |
| ES5 | P_obj_stop_fin | vwapD_contra | 369 | +0.092 | +0.010 | +0.18 | 3 | 0.422 | 0.079 | no |
| ES4 | P_obj_stop_fin | vwapD_contra | 30 | +0.092 | +0.021 | +0.14 | 3 | 0.415 | 0.073 | no |
| ES4 | P_obj_stop_fin | vix_40 | 419 | +0.076 | -0.003 | -0.07 | 3 | 0.529 | 0.075 | no |
| ES4 | P_obj_stop_fin | no_fomc | 415 | +0.074 | -0.004 | -0.10 | 2 | 0.551 | 0.074 | no |
| ES5 | P_obj_stop_fin | sin_early_close | 380 | +0.075 | -0.007 | -0.13 | 3 | 0.553 | 0.079 | no |
| ES4 | P_obj_stop_fin | sin_early_close | 422 | +0.074 | -0.005 | -0.13 | 3 | 0.565 | 0.075 | no |
| ES4 | P_obj_stop_fin | vwapNY_hacia | 425 | +0.073 | -0.006 | -0.15 | 3 | 0.566 | 0.075 | no |
| ES4 | P_obj_stop_fin | todos | 436 | +0.072 | -0.007 | -0.19 | 3 | 0.595 | 0.075 | no |
| ES5 | P_obj_stop_fin | todos | 388 | +0.070 | -0.012 | -0.22 | 3 | 0.595 | 0.079 | no |
| ES4 | P_obj_stop_fin | vwap_ambos_hacia | 406 | +0.070 | -0.009 | -0.23 | 2 | 0.595 | 0.075 | no |
| ES4 | P_obj_stop_fin | vwapD_hacia | 406 | +0.070 | -0.009 | -0.23 | 2 | 0.595 | 0.075 | no |
| ES5 | P_obj_stop_fin | no_fomc | 371 | +0.063 | -0.019 | -0.33 | 3 | 0.634 | 0.079 | no |
| ES8 | P_obj_stop_fin | ivr_20 | 62 | +0.019 | -0.050 | -0.60 | 2 | 0.709 | 0.065 | no |
| ES4 | P_obj_stop_fin | vwapNY_lejos_hacia | 390 | +0.051 | -0.027 | -0.69 | 1 | 0.753 | 0.075 | no |
| ES2 | P_obj_stop_fin | ivr_20 | 449 | +0.042 | -0.024 | -0.69 | 3 | 0.748 | 0.061 | no |
| ES4 | P_obj_stop_fin | vwapNY_lejos | 392 | +0.049 | -0.030 | -0.76 | 1 | 0.774 | 0.074 | no |
| ES8 | P_obj_stop_fin | sin_early_close | 146 | +0.035 | -0.043 | -0.78 | 3 | 0.783 | 0.074 | no |
| ES2 | P_obj_stop_fin | no_fomc | 915 | +0.052 | -0.018 | -0.81 | 3 | 0.788 | 0.064 | no |
| ES8 | P_obj_stop_fin | todos | 149 | +0.033 | -0.044 | -0.82 | 2 | 0.793 | 0.073 | no |
| ES8 | P_obj_stop_fin | no_fomc | 141 | +0.031 | -0.046 | -0.84 | 2 | 0.781 | 0.073 | no |
| ES2 | P_obj_stop_fin | todos | 935 | +0.051 | -0.019 | -0.87 | 2 | 0.797 | 0.064 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| ES5 | vwap_ambos_contra | +1.06 | -0.02 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES5 | vwapNY_contra | +0.99 | -0.08 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES4 | ivr_20 | +0.77 | -0.31 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES8 | vwapNY_hacia | +0.42 | -0.66 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES5 | vwapD_contra | +0.18 | -0.89 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:SI/DESC — 10374 eventos, 112 celdas

Nulo de la búsqueda: mejor t por azar mediana 2.15, p95 3.02.

| definición | ejecución | filtro | n | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|
| ES8 | P_obj_stop_fin | vix_40 | 172 | +0.054 | -0.040 | -0.66 | 2 | 0.750 | 0.080 | no |
| ES8 | P_obj_stop_fin | sin_early_close | 177 | +0.049 | -0.044 | -0.75 | 2 | 0.768 | 0.080 | no |
| ES8 | P_obj_stop_fin | vwapD_contra | 159 | +0.043 | -0.048 | -0.77 | 2 | 0.783 | 0.078 | no |
| ES8 | P_obj_stop_fin | todos | 180 | +0.047 | -0.046 | -0.80 | 2 | 0.782 | 0.080 | no |
| ES8 | P_obj_stop_fin | vwap_ambos_contra | 144 | +0.036 | -0.054 | -0.82 | 2 | 0.789 | 0.078 | no |
| ES8 | P_obj_stop_fin | vwapNY_contra | 154 | +0.040 | -0.052 | -0.83 | 2 | 0.802 | 0.078 | no |
| ES8 | P_obj_stop_fin | no_fomc | 169 | +0.033 | -0.059 | -1.00 | 2 | 0.851 | 0.078 | no |
| ES2 | P_obj_stop_fin | ivr_20 | 463 | +0.044 | -0.046 | -1.07 | 0 | 0.852 | 0.077 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|
| ES8 | vix_40 | -0.66 | -1.74 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES8 | sin_early_close | -0.75 | -1.83 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES8 | vwapD_contra | -0.77 | -1.84 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES8 | todos | -0.80 | -1.87 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| ES8 | vwap_ambos_contra | -0.82 | -1.90 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

