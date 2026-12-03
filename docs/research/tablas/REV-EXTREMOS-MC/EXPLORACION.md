# Exploración — edgelab.research.reversion_extremos_mc (NO confirma nada)

Generado por `edgelab/research/analizar_tabla.py`. Una celda por debajo del percentil 95 del nulo de la búsqueda no se distingue
del azar; las de fricción > 0.08 R no son elegibles. `ops/mes` es informativo (no excluyente; referencia ≥ 2/mes, ideal ~1/día ≥ 15/mes). Lo que se congele se prueba en datos no mirados (`congelar`).

## todos — 22780 eventos, 37 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.46, p95 2.55.

| definición | ejecución | filtro | n | ops/mes | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| REV_EXT_060 | P_obj_stop_fin_t | vwapD_contra | 35 | 0.0 (BAJA) | +0.161 | +0.111 | +0.53 | 2 | 0.254 | 0.047 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vela_rechazo | 243 | 0.2 (BAJA) | +0.054 | -0.009 | -0.16 | 3 | 0.585 | 0.058 | no |
| REV_EXT_110 | P_obj_stop_fin_t | tarde_ny | 775 | 0.7 (BAJA) | +0.040 | -0.019 | -0.52 | 1 | 0.758 | 0.051 | no |
| REV_EXT_060 | P_obj_stop_fin_t | ext_fuerte | 60 | 0.1 (BAJA) | -0.038 | -0.094 | -0.68 | 1 | 0.763 | 0.056 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_lejos_hacia | 1387 | 1.3 (BAJA) | +0.014 | -0.047 | -1.56 | 1 | 0.978 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_lejos | 1387 | 1.3 (BAJA) | +0.014 | -0.047 | -1.56 | 1 | 0.978 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | ext_fuerte | 1394 | 1.3 (BAJA) | +0.014 | -0.047 | -1.57 | 1 | 0.978 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | todos | 1394 | 1.3 (BAJA) | +0.014 | -0.047 | -1.57 | 1 | 0.978 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_hacia | 1394 | 1.3 (BAJA) | +0.014 | -0.047 | -1.57 | 1 | 0.978 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwap_ambos_hacia | 1389 | 1.3 (BAJA) | +0.013 | -0.049 | -1.63 | 1 | 0.983 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_hacia | 1389 | 1.3 (BAJA) | +0.013 | -0.049 | -1.63 | 1 | 0.983 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | manana_ny | 619 | 0.6 (BAJA) | -0.018 | -0.082 | -1.70 | 0 | 0.985 | 0.058 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_lejos_hacia | 1376 | 1.3 (BAJA) | +0.009 | -0.052 | -1.76 | 1 | 0.987 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_lejos | 1376 | 1.3 (BAJA) | +0.009 | -0.052 | -1.76 | 1 | 0.987 | 0.054 | no |
| REV_EXT_085 | P_obj_stop_fin_t | ext_fuerte | 639 | 0.6 (BAJA) | -0.020 | -0.081 | -1.89 | 0 | 0.982 | 0.055 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vela_rechazo | 498 | 0.5 (BAJA) | -0.030 | -0.097 | -2.35 | 1 | 0.996 | 0.059 | no |
| REV_EXT_085 | P_obj_stop_fin_t | tarde_ny | 1542 | 1.4 (BAJA) | -0.008 | -0.065 | -2.77 | 0 | 1.000 | 0.050 | no |
| REV_EXT_085 | P_obj_stop_fin_t | manana_ny | 1570 | 1.5 (BAJA) | -0.023 | -0.086 | -2.86 | 1 | 1.000 | 0.056 | no |
| REV_EXT_060 | P_obj_stop_fin_t | vela_rechazo | 1077 | 1.0 (BAJA) | -0.022 | -0.083 | -3.20 | 0 | 0.999 | 0.053 | no |
| REV_EXT_085 | P_obj_stop_fin_t | todos | 3112 | 2.9 (OK) | -0.016 | -0.075 | -3.87 | 0 | 1.000 | 0.053 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapNY_hacia | 3112 | 2.9 (OK) | -0.016 | -0.075 | -3.87 | 0 | 1.000 | 0.053 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapD_hacia | 3102 | 2.9 (OK) | -0.016 | -0.076 | -3.88 | 0 | 1.000 | 0.053 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwap_ambos_hacia | 3102 | 2.9 (OK) | -0.016 | -0.076 | -3.88 | 0 | 1.000 | 0.053 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapNY_lejos | 3099 | 2.9 (OK) | -0.016 | -0.076 | -3.91 | 0 | 1.000 | 0.053 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapNY_lejos_hacia | 3099 | 2.9 (OK) | -0.016 | -0.076 | -3.91 | 0 | 1.000 | 0.053 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | ops/mes | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|---|
| REV_EXT_060 | vwapD_contra | 0.0 (BAJA) | +0.53 | -0.41 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | vela_rechazo | 0.2 (BAJA) | -0.16 | -1.10 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | tarde_ny | 0.7 (BAJA) | -0.52 | -1.47 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_060 | ext_fuerte | 0.1 (BAJA) | -0.68 | -1.62 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | vwapNY_lejos_hacia | 1.3 (BAJA) | -1.56 | -2.50 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:6E/DESC — 2148 eventos, 34 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.42, p95 2.57.

| definición | ejecución | filtro | n | ops/mes | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| REV_EXT_110 | P_obj_stop_fin_t | tarde_ny | 51 | 0.3 (BAJA) | +0.080 | +0.030 | +0.32 | 4 | 0.361 | 0.047 | no |
| REV_EXT_110 | P_obj_stop_fin_t | todos | 88 | 0.5 (BAJA) | +0.039 | -0.016 | -0.21 | 3 | 0.589 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_hacia | 88 | 0.5 (BAJA) | +0.039 | -0.016 | -0.21 | 3 | 0.589 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | ext_fuerte | 88 | 0.5 (BAJA) | +0.039 | -0.016 | -0.21 | 3 | 0.589 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_lejos_hacia | 88 | 0.5 (BAJA) | +0.039 | -0.016 | -0.21 | 3 | 0.589 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_lejos | 88 | 0.5 (BAJA) | +0.039 | -0.016 | -0.21 | 3 | 0.589 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwap_ambos_hacia | 87 | 0.5 (BAJA) | +0.033 | -0.022 | -0.29 | 3 | 0.616 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_hacia | 87 | 0.5 (BAJA) | +0.033 | -0.022 | -0.29 | 3 | 0.616 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_lejos | 85 | 0.5 (BAJA) | +0.017 | -0.038 | -0.50 | 2 | 0.702 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_lejos_hacia | 85 | 0.5 (BAJA) | +0.017 | -0.038 | -0.50 | 2 | 0.702 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | manana_ny | 37 | 0.2 (BAJA) | -0.019 | -0.079 | -0.62 | 3 | 0.730 | 0.059 | no |
| REV_EXT_085 | P_obj_stop_fin_t | tarde_ny | 142 | 0.8 (BAJA) | +0.013 | -0.037 | -0.77 | 1 | 0.787 | 0.049 | no |
| REV_EXT_060 | P_obj_stop_fin_t | vela_rechazo | 142 | 0.8 (BAJA) | -0.005 | -0.052 | -0.92 | 0 | 0.814 | 0.045 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vela_rechazo | 43 | 0.2 (BAJA) | -0.116 | -0.170 | -1.55 | 1 | 0.943 | 0.054 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapD_lejos_hacia | 246 | 1.4 (BAJA) | -0.027 | -0.080 | -2.00 | 1 | 0.979 | 0.052 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapD_lejos | 246 | 1.4 (BAJA) | -0.027 | -0.080 | -2.00 | 1 | 0.979 | 0.052 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapNY_lejos | 252 | 1.4 (BAJA) | -0.029 | -0.082 | -2.09 | 2 | 0.985 | 0.052 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapNY_lejos_hacia | 252 | 1.4 (BAJA) | -0.029 | -0.082 | -2.09 | 2 | 0.985 | 0.052 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapD_hacia | 250 | 1.4 (BAJA) | -0.032 | -0.085 | -2.16 | 1 | 0.981 | 0.052 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwap_ambos_hacia | 250 | 1.4 (BAJA) | -0.032 | -0.085 | -2.16 | 1 | 0.981 | 0.052 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapNY_hacia | 253 | 1.4 (BAJA) | -0.033 | -0.086 | -2.19 | 2 | 0.985 | 0.052 | no |
| REV_EXT_085 | P_obj_stop_fin_t | todos | 253 | 1.4 (BAJA) | -0.033 | -0.086 | -2.19 | 2 | 0.985 | 0.052 | no |
| REV_EXT_060 | P_obj_stop_fin_t | manana_ny | 407 | 2.3 (OK) | -0.022 | -0.075 | -2.23 | 0 | 0.987 | 0.051 | no |
| REV_EXT_085 | P_obj_stop_fin_t | manana_ny | 111 | 0.6 (BAJA) | -0.092 | -0.148 | -2.28 | 1 | 0.992 | 0.056 | no |
| REV_EXT_060 | P_obj_stop_fin_t | tarde_ny | 324 | 1.8 (BAJA) | -0.020 | -0.070 | -2.31 | 0 | 0.991 | 0.049 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | ops/mes | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|---|
| REV_EXT_110 | tarde_ny | 0.3 (BAJA) | +0.32 | -0.61 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | todos | 0.5 (BAJA) | -0.21 | -1.14 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | vwapNY_hacia | 0.5 (BAJA) | -0.21 | -1.14 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | ext_fuerte | 0.5 (BAJA) | -0.21 | -1.14 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | vwapNY_lejos_hacia | 0.5 (BAJA) | -0.21 | -1.14 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:CL/DESC — 4142 eventos, 35 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.51, p95 2.55.

| definición | ejecución | filtro | n | ops/mes | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| REV_EXT_110 | P_obj_stop_fin_t | tarde_ny | 153 | 1.0 (BAJA) | +0.102 | +0.062 | +1.14 | 4 | 0.121 | 0.037 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vela_rechazo | 48 | 0.3 (BAJA) | +0.076 | +0.036 | +0.32 | 3 | 0.358 | 0.037 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_lejos | 246 | 1.6 (BAJA) | +0.033 | -0.008 | -0.17 | 3 | 0.568 | 0.040 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_lejos_hacia | 246 | 1.6 (BAJA) | +0.033 | -0.008 | -0.17 | 3 | 0.568 | 0.040 | no |
| REV_EXT_110 | P_obj_stop_fin_t | todos | 247 | 1.6 (BAJA) | +0.029 | -0.012 | -0.26 | 2 | 0.596 | 0.040 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_hacia | 247 | 1.6 (BAJA) | +0.029 | -0.012 | -0.26 | 2 | 0.596 | 0.040 | no |
| REV_EXT_110 | P_obj_stop_fin_t | ext_fuerte | 247 | 1.6 (BAJA) | +0.029 | -0.012 | -0.26 | 2 | 0.596 | 0.040 | no |
| REV_EXT_085 | P_obj_stop_fin_t | tarde_ny | 317 | 2.0 (OK) | +0.030 | -0.010 | -0.28 | 1 | 0.599 | 0.038 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwap_ambos_hacia | 246 | 1.6 (BAJA) | +0.027 | -0.015 | -0.31 | 3 | 0.618 | 0.040 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_hacia | 246 | 1.6 (BAJA) | +0.027 | -0.015 | -0.31 | 3 | 0.618 | 0.040 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_lejos | 243 | 1.6 (BAJA) | +0.019 | -0.022 | -0.47 | 2 | 0.688 | 0.040 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_lejos_hacia | 243 | 1.6 (BAJA) | +0.019 | -0.022 | -0.47 | 2 | 0.688 | 0.040 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vela_rechazo | 99 | 0.6 (BAJA) | -0.035 | -0.078 | -1.05 | 2 | 0.829 | 0.040 | no |
| REV_EXT_085 | P_obj_stop_fin_t | ext_fuerte | 123 | 0.8 (BAJA) | -0.049 | -0.091 | -1.19 | 2 | 0.882 | 0.040 | no |
| REV_EXT_110 | P_obj_stop_fin_t | manana_ny | 94 | 0.6 (BAJA) | -0.090 | -0.134 | -1.52 | 1 | 0.934 | 0.043 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapD_hacia | 575 | 3.7 (OK) | -0.010 | -0.051 | -1.67 | 2 | 0.949 | 0.040 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwap_ambos_hacia | 575 | 3.7 (OK) | -0.010 | -0.051 | -1.67 | 2 | 0.949 | 0.040 | no |
| REV_EXT_085 | P_obj_stop_fin_t | todos | 577 | 3.7 (OK) | -0.011 | -0.052 | -1.72 | 3 | 0.962 | 0.040 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapNY_hacia | 577 | 3.7 (OK) | -0.011 | -0.052 | -1.72 | 3 | 0.962 | 0.040 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapNY_lejos | 577 | 3.7 (OK) | -0.011 | -0.052 | -1.72 | 3 | 0.962 | 0.040 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapNY_lejos_hacia | 577 | 3.7 (OK) | -0.011 | -0.052 | -1.72 | 3 | 0.962 | 0.040 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapD_lejos | 567 | 3.7 (OK) | -0.016 | -0.057 | -1.89 | 1 | 0.970 | 0.040 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapD_lejos_hacia | 567 | 3.7 (OK) | -0.016 | -0.057 | -1.89 | 1 | 0.970 | 0.040 | no |
| REV_EXT_085 | P_obj_stop_fin_t | manana_ny | 260 | 1.7 (BAJA) | -0.061 | -0.103 | -1.97 | 1 | 0.977 | 0.041 | no |
| REV_EXT_060 | P_obj_stop_fin_t | tarde_ny | 550 | 3.5 (OK) | -0.018 | -0.057 | -2.38 | 1 | 0.993 | 0.038 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | ops/mes | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|---|
| REV_EXT_110 | tarde_ny | 1.0 (BAJA) | +1.14 | +0.21 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | vela_rechazo | 0.3 (BAJA) | +0.32 | -0.61 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | vwapNY_lejos | 1.6 (BAJA) | -0.17 | -1.11 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | vwapNY_lejos_hacia | 1.6 (BAJA) | -0.17 | -1.11 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | todos | 1.6 (BAJA) | -0.26 | -1.19 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:ES/DESC — 4322 eventos, 35 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.42, p95 2.76.

| definición | ejecución | filtro | n | ops/mes | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| REV_EXT_085 | P_obj_stop_fin_t | tarde_ny | 304 | 1.9 (BAJA) | +0.013 | -0.064 | -1.41 | 1 | 0.925 | 0.073 | no |
| REV_EXT_060 | P_obj_stop_fin_t | tarde_ny | 471 | 2.9 (OK) | -0.032 | -0.105 | -3.23 | 0 | 1.000 | 0.071 | no |
| REV_EXT_060 | P_obj_stop_fin_t | todos | 1285 | 8.0 (OK) | -0.020 | -0.099 | -4.03 | 0 | 1.000 | 0.079 | no |
| REV_EXT_060 | P_obj_stop_fin_t | vwapNY_hacia | 1285 | 8.0 (OK) | -0.020 | -0.099 | -4.03 | 0 | 1.000 | 0.079 | no |
| REV_EXT_060 | P_obj_stop_fin_t | vwapNY_lejos_hacia | 1281 | 8.0 (OK) | -0.021 | -0.100 | -4.07 | 0 | 1.000 | 0.079 | no |
| REV_EXT_060 | P_obj_stop_fin_t | vwapNY_lejos | 1281 | 8.0 (OK) | -0.021 | -0.100 | -4.07 | 0 | 1.000 | 0.079 | no |
| REV_EXT_060 | P_obj_stop_fin_t | vwap_ambos_hacia | 1281 | 8.0 (OK) | -0.021 | -0.100 | -4.08 | 0 | 1.000 | 0.079 | no |
| REV_EXT_060 | P_obj_stop_fin_t | vwapD_hacia | 1281 | 8.0 (OK) | -0.021 | -0.100 | -4.08 | 0 | 1.000 | 0.079 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | ops/mes | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|---|
| REV_EXT_085 | tarde_ny | 1.9 (BAJA) | -1.41 | -2.35 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_060 | tarde_ny | 2.9 (OK) | -3.23 | -4.16 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_060 | todos | 8.0 (OK) | -4.04 | -4.97 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_060 | vwapNY_hacia | 8.0 (OK) | -4.04 | -4.97 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_060 | vwapNY_lejos_hacia | 8.0 (OK) | -4.07 | -5.00 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:GC/DESC — 2966 eventos, 35 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.39, p95 2.65.

| definición | ejecución | filtro | n | ops/mes | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| REV_EXT_060 | P_obj_stop_fin_t | vela_rechazo | 172 | 1.1 (BAJA) | +0.009 | -0.066 | -1.18 | 1 | 0.881 | 0.073 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vela_rechazo | 41 | 0.3 (BAJA) | -0.071 | -0.146 | -1.35 | 2 | 0.907 | 0.073 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vela_rechazo | 82 | 0.5 (BAJA) | -0.049 | -0.124 | -1.42 | 1 | 0.920 | 0.071 | no |
| REV_EXT_085 | P_obj_stop_fin_t | ext_fuerte | 109 | 0.7 (BAJA) | -0.088 | -0.158 | -1.84 | 1 | 0.966 | 0.067 | no |
| REV_EXT_110 | P_obj_stop_fin_t | manana_ny | 97 | 0.6 (BAJA) | -0.096 | -0.164 | -1.86 | 0 | 0.972 | 0.065 | no |
| REV_EXT_060 | P_obj_stop_fin_t | tarde_ny | 335 | 2.1 (OK) | -0.008 | -0.079 | -2.37 | 1 | 0.993 | 0.066 | no |
| REV_EXT_085 | P_obj_stop_fin_t | manana_ny | 213 | 1.3 (BAJA) | -0.086 | -0.155 | -2.59 | 1 | 0.994 | 0.066 | no |
| REV_EXT_110 | P_obj_stop_fin_t | tarde_ny | 90 | 0.6 (BAJA) | -0.133 | -0.204 | -3.02 | 0 | 1.000 | 0.067 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_lejos_hacia | 183 | 1.2 (BAJA) | -0.104 | -0.173 | -3.06 | 0 | 0.999 | 0.065 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_lejos | 183 | 1.2 (BAJA) | -0.104 | -0.173 | -3.06 | 0 | 0.999 | 0.065 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_lejos | 183 | 1.2 (BAJA) | -0.108 | -0.178 | -3.13 | 0 | 0.999 | 0.066 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_lejos_hacia | 183 | 1.2 (BAJA) | -0.108 | -0.178 | -3.13 | 0 | 0.999 | 0.066 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwap_ambos_hacia | 185 | 1.2 (BAJA) | -0.114 | -0.184 | -3.26 | 0 | 1.000 | 0.066 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_hacia | 185 | 1.2 (BAJA) | -0.114 | -0.184 | -3.26 | 0 | 1.000 | 0.066 | no |
| REV_EXT_085 | P_obj_stop_fin_t | tarde_ny | 189 | 1.2 (BAJA) | -0.080 | -0.155 | -3.26 | 1 | 1.000 | 0.070 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_hacia | 187 | 1.2 (BAJA) | -0.114 | -0.183 | -3.26 | 0 | 1.000 | 0.066 | no |
| REV_EXT_110 | P_obj_stop_fin_t | ext_fuerte | 187 | 1.2 (BAJA) | -0.114 | -0.183 | -3.26 | 0 | 1.000 | 0.066 | no |
| REV_EXT_110 | P_obj_stop_fin_t | todos | 187 | 1.2 (BAJA) | -0.114 | -0.183 | -3.26 | 0 | 1.000 | 0.066 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapD_lejos_hacia | 391 | 2.5 (OK) | -0.077 | -0.149 | -3.82 | 0 | 1.000 | 0.067 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapD_lejos | 391 | 2.5 (OK) | -0.077 | -0.149 | -3.82 | 0 | 1.000 | 0.067 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapNY_lejos_hacia | 396 | 2.5 (OK) | -0.082 | -0.153 | -3.93 | 0 | 1.000 | 0.067 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapNY_lejos | 396 | 2.5 (OK) | -0.082 | -0.153 | -3.93 | 0 | 1.000 | 0.067 | no |
| REV_EXT_060 | P_obj_stop_fin_t | vwapD_lejos_hacia | 831 | 5.3 (OK) | -0.030 | -0.100 | -3.95 | 0 | 1.000 | 0.066 | no |
| REV_EXT_060 | P_obj_stop_fin_t | vwapD_lejos | 831 | 5.3 (OK) | -0.030 | -0.100 | -3.95 | 0 | 1.000 | 0.066 | no |
| REV_EXT_085 | P_obj_stop_fin_t | todos | 402 | 2.5 (OK) | -0.083 | -0.155 | -3.99 | 0 | 1.000 | 0.067 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | ops/mes | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|---|
| REV_EXT_060 | vela_rechazo | 1.1 (BAJA) | -1.18 | -2.11 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | vela_rechazo | 0.3 (BAJA) | -1.35 | -2.28 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_085 | vela_rechazo | 0.5 (BAJA) | -1.42 | -2.35 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_085 | ext_fuerte | 0.7 (BAJA) | -1.84 | -2.77 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | manana_ny | 0.6 (BAJA) | -1.86 | -2.79 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:NQ/DESC — 4796 eventos, 35 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.50, p95 2.68.

| definición | ejecución | filtro | n | ops/mes | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| REV_EXT_110 | P_obj_stop_fin_t | vela_rechazo | 49 | 0.3 (BAJA) | +0.046 | -0.015 | -0.13 | 3 | 0.554 | 0.060 | no |
| REV_EXT_060 | P_obj_stop_fin_t | vela_rechazo | 173 | 1.1 (BAJA) | +0.047 | -0.014 | -0.22 | 3 | 0.601 | 0.056 | no |
| REV_EXT_085 | P_obj_stop_fin_t | ext_fuerte | 124 | 0.8 (BAJA) | -0.022 | -0.077 | -0.86 | 2 | 0.808 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | manana_ny | 160 | 1.0 (BAJA) | -0.030 | -0.091 | -1.14 | 1 | 0.870 | 0.058 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vela_rechazo | 88 | 0.6 (BAJA) | -0.047 | -0.113 | -1.27 | 2 | 0.902 | 0.061 | no |
| REV_EXT_110 | P_obj_stop_fin_t | tarde_ny | 160 | 1.0 (BAJA) | -0.038 | -0.091 | -1.42 | 2 | 0.919 | 0.046 | no |
| REV_EXT_085 | P_obj_stop_fin_t | manana_ny | 381 | 2.4 (OK) | -0.024 | -0.086 | -1.76 | 1 | 0.959 | 0.059 | no |
| REV_EXT_110 | P_obj_stop_fin_t | todos | 320 | 2.0 (OK) | -0.034 | -0.091 | -1.78 | 1 | 0.962 | 0.051 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_lejos | 320 | 2.0 (OK) | -0.034 | -0.091 | -1.78 | 1 | 0.962 | 0.051 | no |
| REV_EXT_110 | P_obj_stop_fin_t | ext_fuerte | 320 | 2.0 (OK) | -0.034 | -0.091 | -1.78 | 1 | 0.962 | 0.051 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_hacia | 320 | 2.0 (OK) | -0.034 | -0.091 | -1.78 | 1 | 0.962 | 0.051 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_lejos_hacia | 320 | 2.0 (OK) | -0.034 | -0.091 | -1.78 | 1 | 0.962 | 0.051 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_hacia | 319 | 2.0 (BAJA) | -0.039 | -0.096 | -1.87 | 1 | 0.963 | 0.051 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwap_ambos_hacia | 319 | 2.0 (BAJA) | -0.039 | -0.096 | -1.87 | 1 | 0.963 | 0.051 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_lejos_hacia | 317 | 2.0 (BAJA) | -0.041 | -0.098 | -1.91 | 1 | 0.971 | 0.051 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_lejos | 317 | 2.0 (BAJA) | -0.041 | -0.098 | -1.91 | 1 | 0.971 | 0.051 | no |
| REV_EXT_060 | P_obj_stop_fin_t | tarde_ny | 439 | 2.7 (OK) | -0.030 | -0.082 | -2.49 | 0 | 0.994 | 0.049 | no |
| REV_EXT_085 | P_obj_stop_fin_t | tarde_ny | 292 | 1.8 (BAJA) | -0.060 | -0.111 | -2.57 | 0 | 0.996 | 0.048 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapNY_lejos_hacia | 670 | 4.2 (OK) | -0.039 | -0.096 | -2.87 | 1 | 0.999 | 0.054 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapNY_lejos | 670 | 4.2 (OK) | -0.039 | -0.096 | -2.87 | 1 | 0.999 | 0.054 | no |
| REV_EXT_085 | P_obj_stop_fin_t | todos | 673 | 4.2 (OK) | -0.040 | -0.097 | -2.91 | 1 | 0.999 | 0.054 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapNY_hacia | 673 | 4.2 (OK) | -0.040 | -0.097 | -2.91 | 1 | 0.999 | 0.054 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwap_ambos_hacia | 672 | 4.2 (OK) | -0.042 | -0.099 | -2.98 | 1 | 0.998 | 0.054 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapD_hacia | 672 | 4.2 (OK) | -0.042 | -0.099 | -2.98 | 1 | 0.998 | 0.054 | no |
| REV_EXT_060 | P_obj_stop_fin_t | manana_ny | 966 | 6.0 (OK) | -0.035 | -0.091 | -3.04 | 0 | 0.998 | 0.053 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | ops/mes | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|---|
| REV_EXT_110 | vela_rechazo | 0.3 (BAJA) | -0.13 | -1.06 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_060 | vela_rechazo | 1.1 (BAJA) | -0.22 | -1.15 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_085 | ext_fuerte | 0.8 (BAJA) | -0.86 | -1.79 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | manana_ny | 1.0 (BAJA) | -1.14 | -2.07 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_085 | vela_rechazo | 0.6 (BAJA) | -1.27 | -2.20 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:YM/DESC — 4406 eventos, 35 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.41, p95 2.42.

| definición | ejecución | filtro | n | ops/mes | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| REV_EXT_110 | P_obj_stop_fin_t | tarde_ny | 157 | 1.0 (BAJA) | +0.158 | +0.102 | +1.48 | 5 | 0.068 | 0.052 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_hacia | 272 | 1.7 (BAJA) | +0.130 | +0.072 | +1.25 | 5 | 0.108 | 0.055 | no |
| REV_EXT_110 | P_obj_stop_fin_t | todos | 272 | 1.7 (BAJA) | +0.130 | +0.072 | +1.25 | 5 | 0.108 | 0.055 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwap_ambos_hacia | 272 | 1.7 (BAJA) | +0.130 | +0.072 | +1.25 | 5 | 0.108 | 0.055 | no |
| REV_EXT_110 | P_obj_stop_fin_t | ext_fuerte | 272 | 1.7 (BAJA) | +0.130 | +0.072 | +1.25 | 5 | 0.108 | 0.055 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_hacia | 272 | 1.7 (BAJA) | +0.130 | +0.072 | +1.25 | 5 | 0.108 | 0.055 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_lejos | 271 | 1.7 (BAJA) | +0.125 | +0.068 | +1.16 | 4 | 0.123 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapNY_lejos_hacia | 271 | 1.7 (BAJA) | +0.125 | +0.068 | +1.16 | 4 | 0.123 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_lejos | 271 | 1.7 (BAJA) | +0.125 | +0.067 | +1.16 | 4 | 0.123 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vwapD_lejos_hacia | 271 | 1.7 (BAJA) | +0.125 | +0.067 | +1.16 | 4 | 0.123 | 0.054 | no |
| REV_EXT_110 | P_obj_stop_fin_t | vela_rechazo | 44 | 0.3 (BAJA) | +0.160 | +0.103 | +0.68 | 3 | 0.255 | 0.055 | no |
| REV_EXT_110 | P_obj_stop_fin_t | manana_ny | 115 | 0.7 (BAJA) | +0.091 | +0.032 | +0.32 | 3 | 0.364 | 0.055 | no |
| REV_EXT_085 | P_obj_stop_fin_t | manana_ny | 313 | 2.0 (BAJA) | +0.070 | +0.012 | +0.22 | 3 | 0.415 | 0.056 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vela_rechazo | 94 | 0.6 (BAJA) | +0.066 | +0.004 | +0.05 | 3 | 0.483 | 0.061 | no |
| REV_EXT_085 | P_obj_stop_fin_t | ext_fuerte | 107 | 0.7 (BAJA) | +0.059 | +0.002 | +0.02 | 4 | 0.502 | 0.054 | no |
| REV_EXT_085 | P_obj_stop_fin_t | todos | 611 | 3.8 (OK) | +0.045 | -0.011 | -0.30 | 2 | 0.615 | 0.053 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapD_hacia | 611 | 3.8 (OK) | +0.045 | -0.011 | -0.30 | 2 | 0.615 | 0.053 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapNY_hacia | 611 | 3.8 (OK) | +0.045 | -0.011 | -0.30 | 2 | 0.615 | 0.053 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwap_ambos_hacia | 611 | 3.8 (OK) | +0.045 | -0.011 | -0.30 | 2 | 0.615 | 0.053 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapNY_lejos | 610 | 3.8 (OK) | +0.042 | -0.013 | -0.37 | 2 | 0.635 | 0.053 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapNY_lejos_hacia | 610 | 3.8 (OK) | +0.042 | -0.013 | -0.37 | 2 | 0.635 | 0.053 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapD_lejos | 603 | 3.8 (OK) | +0.033 | -0.022 | -0.63 | 1 | 0.732 | 0.053 | no |
| REV_EXT_085 | P_obj_stop_fin_t | vwapD_lejos_hacia | 603 | 3.8 (OK) | +0.033 | -0.022 | -0.63 | 1 | 0.732 | 0.053 | no |
| REV_EXT_085 | P_obj_stop_fin_t | tarde_ny | 298 | 1.9 (BAJA) | +0.019 | -0.034 | -0.79 | 3 | 0.795 | 0.050 | no |
| REV_EXT_060 | P_obj_stop_fin_t | manana_ny | 857 | 5.4 (OK) | +0.028 | -0.029 | -0.89 | 2 | 0.827 | 0.053 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | ops/mes | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|---|
| REV_EXT_110 | tarde_ny | 1.0 (BAJA) | +1.48 | +0.54 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | vwapNY_hacia | 1.7 (BAJA) | +1.25 | +0.31 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | todos | 1.7 (BAJA) | +1.25 | +0.31 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | vwap_ambos_hacia | 1.7 (BAJA) | +1.25 | +0.31 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| REV_EXT_110 | ext_fuerte | 1.7 (BAJA) | +1.25 | +0.31 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

