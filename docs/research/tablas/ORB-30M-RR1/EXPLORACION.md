# Exploración — edgelab.research.orb_30m_rr1 (NO confirma nada)

Generado por `edgelab/research/analizar_tabla.py`. Una celda por debajo del percentil 95 del nulo de la búsqueda no se distingue
del azar; las de fricción > 0.08 R no son elegibles. `ops/mes` es informativo (no excluyente; referencia ≥ 2/mes, ideal ~1/día ≥ 15/mes). Lo que se congele se prueba en datos no mirados (`congelar`).

## todos — 49434 eventos, 24 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.18, p95 2.46.

| definición | ejecución | filtro | n | ops/mes | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| OR30_SL100_RR1 | P_obj_stop_fin_t | rango_grande | 404 | 0.5 (BAJA) | -0.061 | -0.091 | -2.06 | 2 | 0.998 | 0.025 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | rango_grande | 404 | 0.5 (BAJA) | -0.058 | -0.083 | -2.11 | 2 | 0.998 | 0.021 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapD_hacia | 1349 | 1.7 (BAJA) | +0.014 | -0.078 | -3.14 | 0 | 1.000 | 0.073 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | rango_medio | 4506 | 5.6 (OK) | +0.002 | -0.051 | -3.35 | 0 | 1.000 | 0.047 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | rango_medio | 4506 | 5.6 (OK) | -0.005 | -0.049 | -3.57 | 0 | 1.000 | 0.039 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapD_lejos | 11784 | 14.7 (OK) | +0.008 | -0.059 | -6.25 | 1 | 1.000 | 0.058 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | cuerpo_fuerte | 10588 | 13.2 (OK) | +0.009 | -0.060 | -6.34 | 1 | 1.000 | 0.058 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapD_lejos | 11784 | 14.7 (OK) | +0.015 | -0.067 | -6.49 | 1 | 1.000 | 0.070 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | cuerpo_fuerte | 10588 | 13.2 (OK) | +0.017 | -0.067 | -6.51 | 1 | 1.000 | 0.070 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwap_ambos_contra | 15125 | 18.9 (ALTA) | +0.006 | -0.064 | -7.47 | 1 | 1.000 | 0.059 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapD_contra | 15125 | 18.9 (ALTA) | +0.006 | -0.064 | -7.47 | 1 | 1.000 | 0.059 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | rango_chico | 11970 | 15.0 (OK) | +0.011 | -0.071 | -7.55 | 1 | 1.000 | 0.069 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwap_ambos_contra | 15125 | 18.9 (ALTA) | +0.014 | -0.071 | -7.71 | 1 | 1.000 | 0.071 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapD_contra | 15125 | 18.9 (ALTA) | +0.014 | -0.071 | -7.71 | 1 | 1.000 | 0.071 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapNY_lejos | 16305 | 20.4 (ALTA) | +0.007 | -0.065 | -7.87 | 0 | 1.000 | 0.060 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapNY_contra | 16473 | 20.6 (ALTA) | +0.007 | -0.065 | -7.95 | 0 | 1.000 | 0.060 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | todos | 16474 | 20.6 (ALTA) | +0.007 | -0.065 | -7.96 | 0 | 1.000 | 0.060 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapNY_lejos | 16305 | 20.4 (ALTA) | +0.016 | -0.071 | -8.02 | 1 | 1.000 | 0.072 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapNY_contra | 16473 | 20.6 (ALTA) | +0.015 | -0.071 | -8.17 | 0 | 1.000 | 0.072 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | todos | 16474 | 20.6 (ALTA) | +0.015 | -0.072 | -8.18 | 0 | 1.000 | 0.072 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | ops/mes | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|---|
| OR30_SL100_RR1 | rango_grande | 0.5 (BAJA) | -2.06 | -2.94 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL125_RR1 | rango_grande | 0.5 (BAJA) | -2.11 | -2.99 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL125_RR1 | vwapD_hacia | 1.7 (BAJA) | -3.14 | -4.02 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL100_RR1 | rango_medio | 5.6 (OK) | -3.35 | -4.23 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL125_RR1 | rango_medio | 5.6 (OK) | -3.57 | -4.46 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:CL/DESC — 9840 eventos, 20 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.17, p95 2.57.

| definición | ejecución | filtro | n | ops/mes | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| OR30_SL125_RR1 | P_obj_stop_fin_t | cuerpo_fuerte | 2065 | 13.3 (OK) | +0.061 | +0.007 | +0.41 | 4 | 0.340 | 0.048 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapD_lejos | 1987 | 12.8 (OK) | +0.048 | -0.004 | -0.24 | 1 | 0.585 | 0.046 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | rango_medio | 447 | 2.9 (OK) | +0.022 | -0.008 | -0.26 | 3 | 0.623 | 0.029 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapD_contra | 2811 | 18.1 (ALTA) | +0.042 | -0.012 | -0.78 | 2 | 0.768 | 0.048 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwap_ambos_contra | 2811 | 18.1 (ALTA) | +0.042 | -0.012 | -0.78 | 2 | 0.768 | 0.048 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | rango_medio | 447 | 2.9 (OK) | +0.008 | -0.029 | -0.81 | 1 | 0.793 | 0.035 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | cuerpo_fuerte | 2065 | 13.3 (OK) | +0.046 | -0.018 | -0.95 | 2 | 0.833 | 0.058 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapD_hacia | 468 | 3.0 (OK) | +0.023 | -0.046 | -1.11 | 0 | 0.859 | 0.061 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | rango_chico | 2832 | 18.3 (ALTA) | +0.042 | -0.018 | -1.13 | 1 | 0.867 | 0.054 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapNY_lejos | 3235 | 20.9 (ALTA) | +0.039 | -0.017 | -1.14 | 1 | 0.884 | 0.050 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapD_hacia | 468 | 3.0 (OK) | +0.034 | -0.051 | -1.16 | 1 | 0.876 | 0.074 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | todos | 3279 | 21.2 (ALTA) | +0.039 | -0.017 | -1.16 | 1 | 0.878 | 0.050 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapNY_contra | 3279 | 21.2 (ALTA) | +0.039 | -0.017 | -1.16 | 1 | 0.878 | 0.050 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapD_lejos | 1987 | 12.8 (OK) | +0.039 | -0.024 | -1.23 | 1 | 0.889 | 0.056 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapD_contra | 2811 | 18.1 (ALTA) | +0.032 | -0.034 | -2.02 | 1 | 0.980 | 0.058 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwap_ambos_contra | 2811 | 18.1 (ALTA) | +0.032 | -0.034 | -2.02 | 1 | 0.980 | 0.058 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | rango_chico | 2832 | 18.3 (ALTA) | +0.036 | -0.037 | -2.17 | 0 | 0.986 | 0.065 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapNY_lejos | 3235 | 20.9 (ALTA) | +0.033 | -0.035 | -2.24 | 1 | 0.989 | 0.061 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapNY_contra | 3279 | 21.2 (ALTA) | +0.032 | -0.036 | -2.31 | 1 | 0.990 | 0.061 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | todos | 3279 | 21.2 (ALTA) | +0.032 | -0.036 | -2.31 | 1 | 0.990 | 0.061 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | ops/mes | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|---|
| OR30_SL125_RR1 | cuerpo_fuerte | 13.3 (OK) | +0.41 | -0.45 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL125_RR1 | vwapD_lejos | 12.8 (OK) | -0.24 | -1.09 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL125_RR1 | rango_medio | 2.9 (OK) | -0.26 | -1.11 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL125_RR1 | vwapD_contra | 18.1 (ALTA) | -0.78 | -1.63 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL125_RR1 | vwap_ambos_contra | 18.1 (ALTA) | -0.78 | -1.63 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:ES/DESC — 10020 eventos, 22 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.25, p95 2.45.

| definición | ejecución | filtro | n | ops/mes | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapD_hacia | 82 | 0.5 (BAJA) | -0.022 | -0.157 | -1.53 | 2 | 0.927 | 0.076 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | rango_grande | 90 | 0.6 (BAJA) | -0.089 | -0.126 | -1.68 | 1 | 0.958 | 0.033 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | rango_grande | 90 | 0.6 (BAJA) | -0.083 | -0.114 | -1.72 | 1 | 0.964 | 0.027 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | rango_medio | 992 | 6.2 (OK) | -0.004 | -0.078 | -3.03 | 1 | 1.000 | 0.076 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | rango_medio | 992 | 6.2 (OK) | -0.015 | -0.075 | -3.26 | 0 | 1.000 | 0.062 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | cuerpo_fuerte | 2179 | 13.6 (OK) | +0.002 | -0.085 | -4.94 | 1 | 1.000 | 0.078 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapD_contra | 3257 | 20.4 (ALTA) | -0.008 | -0.096 | -6.74 | 0 | 1.000 | 0.079 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwap_ambos_contra | 3257 | 20.4 (ALTA) | -0.008 | -0.096 | -6.74 | 0 | 1.000 | 0.079 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | todos | 3339 | 20.9 (ALTA) | -0.009 | -0.098 | -6.90 | 0 | 1.000 | 0.079 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapNY_contra | 3339 | 20.9 (ALTA) | -0.009 | -0.098 | -6.90 | 0 | 1.000 | 0.079 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapNY_lejos | 3328 | 20.8 (ALTA) | -0.009 | -0.098 | -6.92 | 0 | 1.000 | 0.079 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | ops/mes | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|---|
| OR30_SL125_RR1 | vwapD_hacia | 0.5 (BAJA) | -1.53 | -2.40 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL100_RR1 | rango_grande | 0.6 (BAJA) | -1.68 | -2.55 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL125_RR1 | rango_grande | 0.6 (BAJA) | -1.72 | -2.59 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL100_RR1 | rango_medio | 6.2 (OK) | -3.03 | -3.90 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL125_RR1 | rango_medio | 6.2 (OK) | -3.26 | -4.13 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:GC/DESC — 9651 eventos, 22 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.24, p95 2.43.

| definición | ejecución | filtro | n | ops/mes | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| OR30_SL125_RR1 | P_obj_stop_fin_t | rango_medio | 520 | 3.3 (OK) | +0.041 | -0.008 | -0.30 | 2 | 0.624 | 0.044 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | rango_medio | 520 | 3.3 (OK) | +0.050 | -0.009 | -0.32 | 2 | 0.638 | 0.055 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | rango_grande | 41 | 0.3 (BAJA) | -0.049 | -0.086 | -1.01 | 2 | 0.823 | 0.035 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | rango_grande | 41 | 0.3 (BAJA) | -0.055 | -0.085 | -1.20 | 1 | 0.866 | 0.028 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapD_lejos | 1817 | 11.5 (OK) | +0.028 | -0.063 | -3.63 | 1 | 1.000 | 0.076 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | cuerpo_fuerte | 2038 | 12.9 (OK) | +0.016 | -0.079 | -4.79 | 0 | 1.000 | 0.079 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | ops/mes | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|---|
| OR30_SL125_RR1 | rango_medio | 3.3 (OK) | -0.30 | -1.17 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL100_RR1 | rango_medio | 3.3 (OK) | -0.32 | -1.19 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL100_RR1 | rango_grande | 0.3 (BAJA) | -1.01 | -1.88 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL125_RR1 | rango_grande | 0.3 (BAJA) | -1.20 | -2.07 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL125_RR1 | vwapD_lejos | 11.5 (OK) | -3.63 | -4.50 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:NQ/DESC — 9993 eventos, 22 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.22, p95 2.47.

| definición | ejecución | filtro | n | ops/mes | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapD_hacia | 68 | 0.4 (BAJA) | +0.045 | -0.032 | -0.28 | 2 | 0.621 | 0.029 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapD_hacia | 68 | 0.4 (BAJA) | -0.076 | -0.139 | -1.28 | 2 | 0.901 | 0.024 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | rango_grande | 142 | 0.9 (BAJA) | -0.054 | -0.077 | -1.51 | 2 | 0.935 | 0.019 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | rango_grande | 142 | 0.9 (BAJA) | -0.060 | -0.089 | -1.56 | 1 | 0.947 | 0.024 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | rango_chico | 1985 | 12.4 (OK) | +0.028 | -0.054 | -2.71 | 1 | 0.996 | 0.071 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | rango_medio | 1346 | 8.4 (OK) | -0.020 | -0.068 | -3.27 | 1 | 1.000 | 0.041 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | cuerpo_fuerte | 2169 | 13.6 (OK) | +0.007 | -0.060 | -3.40 | 1 | 1.000 | 0.054 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | rango_medio | 1346 | 8.4 (OK) | -0.026 | -0.065 | -3.52 | 1 | 1.000 | 0.034 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | rango_chico | 1985 | 12.4 (OK) | -0.001 | -0.068 | -3.71 | 1 | 1.000 | 0.059 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapNY_lejos | 3324 | 20.8 (ALTA) | +0.009 | -0.059 | -4.07 | 1 | 1.000 | 0.055 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | todos | 3331 | 20.8 (ALTA) | +0.008 | -0.059 | -4.11 | 1 | 0.999 | 0.056 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapNY_contra | 3331 | 20.8 (ALTA) | +0.008 | -0.059 | -4.11 | 1 | 0.999 | 0.056 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapD_contra | 3263 | 20.4 (ALTA) | +0.007 | -0.060 | -4.12 | 1 | 1.000 | 0.057 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwap_ambos_contra | 3263 | 20.4 (ALTA) | +0.007 | -0.060 | -4.12 | 1 | 1.000 | 0.057 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | cuerpo_fuerte | 2169 | 13.6 (OK) | -0.017 | -0.072 | -4.45 | 1 | 1.000 | 0.044 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapD_lejos | 2816 | 17.6 (ALTA) | -0.002 | -0.070 | -4.53 | 1 | 1.000 | 0.059 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwap_ambos_contra | 3263 | 20.4 (ALTA) | -0.010 | -0.065 | -4.90 | 1 | 1.000 | 0.046 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapD_contra | 3263 | 20.4 (ALTA) | -0.010 | -0.065 | -4.90 | 1 | 1.000 | 0.046 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapNY_lejos | 3324 | 20.8 (ALTA) | -0.010 | -0.066 | -4.97 | 1 | 1.000 | 0.045 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapD_lejos | 2816 | 17.6 (ALTA) | -0.015 | -0.071 | -5.03 | 1 | 1.000 | 0.049 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | todos | 3331 | 20.8 (ALTA) | -0.011 | -0.067 | -5.04 | 1 | 1.000 | 0.046 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapNY_contra | 3331 | 20.8 (ALTA) | -0.011 | -0.067 | -5.04 | 1 | 1.000 | 0.046 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | ops/mes | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|---|
| OR30_SL100_RR1 | vwapD_hacia | 0.4 (BAJA) | -0.28 | -1.15 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL125_RR1 | vwapD_hacia | 0.4 (BAJA) | -1.28 | -2.15 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL125_RR1 | rango_grande | 0.9 (BAJA) | -1.51 | -2.38 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL100_RR1 | rango_grande | 0.9 (BAJA) | -1.56 | -2.43 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL100_RR1 | rango_chico | 12.4 (OK) | -2.71 | -3.58 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

## M1NT8:YM/DESC — 9930 eventos, 22 celdas

Nulo de la búsqueda: mejor t por azar mediana 1.18, p95 2.61.

| definición | ejecución | filtro | n | ops/mes | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapD_hacia | 145 | 0.9 (BAJA) | +0.040 | -0.030 | -0.41 | 3 | 0.661 | 0.050 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapD_hacia | 145 | 0.9 (BAJA) | +0.026 | -0.059 | -0.77 | 2 | 0.780 | 0.062 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | rango_grande | 113 | 0.7 (BAJA) | -0.026 | -0.053 | -0.86 | 1 | 0.804 | 0.021 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | rango_grande | 113 | 0.7 (BAJA) | -0.033 | -0.055 | -1.02 | 2 | 0.856 | 0.017 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | rango_medio | 1201 | 7.5 (OK) | +0.011 | -0.037 | -1.70 | 1 | 0.960 | 0.045 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | rango_medio | 1201 | 7.5 (OK) | -0.003 | -0.043 | -2.19 | 1 | 0.989 | 0.036 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapD_lejos | 2560 | 16.0 (ALTA) | +0.010 | -0.058 | -3.53 | 0 | 1.000 | 0.059 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapD_lejos | 2560 | 16.0 (ALTA) | +0.000 | -0.056 | -3.73 | 1 | 1.000 | 0.049 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | cuerpo_fuerte | 2137 | 13.4 (OK) | -0.004 | -0.072 | -4.01 | 0 | 1.000 | 0.059 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | rango_chico | 2110 | 13.2 (OK) | -0.005 | -0.072 | -4.05 | 1 | 1.000 | 0.060 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | rango_chico | 2110 | 13.2 (OK) | +0.001 | -0.081 | -4.22 | 1 | 1.000 | 0.072 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | cuerpo_fuerte | 2137 | 13.4 (OK) | -0.015 | -0.071 | -4.31 | 0 | 1.000 | 0.049 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapD_contra | 3164 | 19.8 (ALTA) | +0.003 | -0.065 | -4.39 | 1 | 1.000 | 0.059 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwap_ambos_contra | 3164 | 19.8 (ALTA) | +0.003 | -0.065 | -4.39 | 1 | 1.000 | 0.059 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapNY_contra | 3309 | 20.7 (ALTA) | +0.004 | -0.065 | -4.45 | 0 | 1.000 | 0.059 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | todos | 3309 | 20.7 (ALTA) | +0.004 | -0.065 | -4.45 | 0 | 1.000 | 0.059 | no |
| OR30_SL100_RR1 | P_obj_stop_fin_t | vwapNY_lejos | 3299 | 20.6 (ALTA) | +0.003 | -0.066 | -4.50 | 0 | 1.000 | 0.059 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | todos | 3309 | 20.7 (ALTA) | -0.004 | -0.061 | -4.58 | 1 | 1.000 | 0.049 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapNY_contra | 3309 | 20.7 (ALTA) | -0.004 | -0.061 | -4.58 | 1 | 1.000 | 0.049 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapD_contra | 3164 | 19.8 (ALTA) | -0.006 | -0.063 | -4.61 | 1 | 1.000 | 0.049 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwap_ambos_contra | 3164 | 19.8 (ALTA) | -0.006 | -0.063 | -4.61 | 1 | 1.000 | 0.049 | no |
| OR30_SL125_RR1 | P_obj_stop_fin_t | vwapNY_lejos | 3299 | 20.6 (ALTA) | -0.005 | -0.062 | -4.64 | 1 | 1.000 | 0.049 | no |

### Calibración histórica de confianza (V3)

Confianza V3 [Solo_C1 | N_eff objetivo=3]: Sh_tot=+0.93, Sh_timing=+0.79, p10=-0.43, pesos={'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}

| definición | filtro | ops/mes | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |
|---|---|---|---|---|---|---|---|---|
| OR30_SL125_RR1 | vwapD_hacia | 0.9 (BAJA) | -0.41 | -1.28 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL100_RR1 | vwapD_hacia | 0.9 (BAJA) | -0.78 | -1.65 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL100_RR1 | rango_grande | 0.7 (BAJA) | -0.86 | -1.73 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL125_RR1 | rango_grande | 0.7 (BAJA) | -1.02 | -1.89 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |
| OR30_SL100_RR1 | rango_medio | 7.5 (OK) | -1.70 | -2.57 | `C4` | 0.00 | `DESCARTAR_C4` | -0.29 / +0.14 |

