# Tablas generadas por `python tools/vias_rentabilidad.py --write` (no editar a mano)

Estado: GENERADO — síntesis descriptiva del libro `LIBRO_EVIDENCIA.json`; sin pruebas nuevas ni lecturas de holdout.

## 1. Posterior del Sharpe neto en vivo por candidata

| Candidata | Prior | Muestras limpias | Peso del dato | **Media** | Desvío | P(>0) | P(>0,3) | Cuantil 20 % | Meses de forward hasta P(>0) ≥ 0,95 si el Sharpe real es la media (si es el componente «real») |
|---|---|---|---|---|---|---|---|---|---|
| CRIPTO_COMBO | N(0,00; 0,50) | 2 | 0,49 | **0,95** | 0,36 | 1,00 | 0,97 | 0,65 | 0 |
| TEMPORADA_INTL4 | N(0,20; 0,40) | 2 | 0,66 | **0,59** | 0,23 | 0,99 | 0,89 | 0,39 | 0 |
| IBS_US2 | N(0,15; 0,40) | 1 | 0,43 | **0,56** | 0,30 | 0,97 | 0,80 | 0,30 | 0 |
| PRIMAS_CANASTA | N(0,30; 0,30) | 2 | 0,33 | **0,49** | 0,25 | 0,98 | 0,78 | 0,28 | 0 |
| CARRIL2 | N(0,20; 0,50) | 2 | 0,77 | **0,47** | 0,24 | 0,98 | 0,77 | 0,27 | 0 |
| CM4 | N(0,00; 0,50) | 1 | 0,36 | **0,54** | 0,40 | 0,91 | 0,73 | 0,21 | 36 |
| OFI | N(0,00; 0,50) | 2 | 0,49 | **0,49** | 0,36 | 0,91 | 0,70 | 0,19 | 42 |
| MOTOR_V2 | N(0,00; 0,40) | 1 | 0,38 | **0,42** | 0,31 | 0,91 | 0,65 | 0,16 | 64 |
| PRE_FOMC | N(0,00; 0,40) | 2 | 0,67 | **0,30** | 0,23 | 0,90 | 0,50 | 0,10 | 143 |
| MACRO_RP | N(0,30; 0,30) | 1 | 0,32 | **0,30** | 0,25 | 0,89 | 0,50 | 0,09 | 172 |
| MVC1 | N(0,20; 0,30) | 2 | 0,54 | **0,24** | 0,20 | 0,88 | 0,39 | 0,07 | 273 |
| SOM_FRANKLIN | N(0,15; 0,30) | 1 | 0,14 | **0,27** | 0,28 | 0,83 | 0,45 | 0,03 | 308 |
| TESOROS_FIN_MES_LARGO | N(0,25; 0,30) | 0 | 0,00 | **0,25** | 0,30 | 0,80 | 0,43 | -0,00 | — |
| IBS_NQ | N(0,00; 0,40) | 1 | 0,36 | **0,26** | 0,32 | 0,79 | 0,45 | -0,01 | 358 |
| C2VZ_GLOBEX | N(0,10; 0,30) | 2 | 0,37 | **0,18** | 0,24 | 0,78 | 0,31 | -0,02 | — |
| NQ_TR | 0,55·N(1,20; 0,40) + 0,45·N(0,00; 0,15) | 0 | 0,00 | **0,66** | 0,67 | 0,77 | 0,55 | -0,02 | 119 (30) |
| RQ5 | N(0,00; 0,40) | 1 | 0,45 | **0,15** | 0,30 | 0,69 | 0,30 | -0,10 | — |
| CRIPTO_V3 | N(0,00; 0,50) | 1 | 0,27 | **0,13** | 0,43 | 0,62 | 0,35 | -0,22 | — |
| FXF3 | N(0,00; 0,30) | 1 | 0,17 | **0,00** | 0,27 | 0,50 | 0,14 | -0,23 | — |
| BONOS_GD30_AL30 | N(0,00; 0,50) | 1 | 0,19 | **-0,16** | 0,45 | 0,36 | 0,15 | -0,54 | — |

## 2. Vías (carteras por lugar de ejecución)

| Vía | Pesos de riesgo | **Sharpe esperado** | Desvío | P(>0) | Cuantil 20 % | ½ Kelly sobre q20 | Vol objetivo (tope del libro) | Retorno esperado a esa vol |
|---|---|---|---|---|---|---|---|---|
| E_TODO_CAPITAL_PROPIO | CARRIL2 0,11, MACRO_RP 0,07, MVC1 0,01, PRE_FOMC 0,09, MOTOR_V2 0,07, OFI 0,07, TESOROS_FIN_MES_LARGO 0,04, PRIMAS_CANASTA 0,05, CRIPTO_COMBO 0,21, TEMPORADA_INTL4 0,14, IBS_US2 0,14 | **1,53** | 0,49 | 1,00 | 1,11 | 55,7 % | 10,0 % | 15,3 %/año |
| A_SWING_PERSONAL | CARRIL2 0,15, MACRO_RP 0,10, MVC1 0,00, PRE_FOMC 0,13, MOTOR_V2 0,12, TESOROS_FIN_MES_LARGO 0,05, PRIMAS_CANASTA 0,06, TEMPORADA_INTL4 0,20, IBS_US2 0,19 | **1,16** | 0,42 | 1,00 | 0,81 | 40,3 % | 10,0 % | 11,6 %/año |
| A0_SWING_SOLO_CONFIRMADO | CARRIL2 0,17, MACRO_RP 0,12, MVC1 0,09, PRE_FOMC 0,14, TESOROS_FIN_MES_LARGO 0,09, TEMPORADA_INTL4 0,21, IBS_US2 0,20 | **1,11** | 0,42 | 1,00 | 0,76 | 37,8 % | 10,0 % | 11,1 %/año |
| B_CRIPTO_PERPETUOS | OFI 0,24, CRIPTO_COMBO 0,76 | **0,99** | 0,36 | 1,00 | 0,68 | 34,2 % | 10,0 % | 9,9 %/año |
| D_FTMO_SWING | CARRIL2 0,60, PRE_FOMC 0,40 | **0,57** | 0,27 | 0,98 | 0,34 | 17,1 % | 10,0 % | 5,7 %/año |
| C_PROP_INTRADIA | NQ_TR 0,72, RQ5 0,28 | **0,71** | 0,71 | 0,84 | 0,11 | 5,7 % | 5,7 % | 4,1 %/año |
| F_BONOS_AR | ninguna con media > 0 | **0,00** | 0,00 | 0,50 | 0,00 | 0,0 % | 0,0 % | 0,0 %/año |

## 3. Valor de la información de las pruebas pendientes

| Candidata | Prueba | Meses | Cuándo | P(confirmar) | Desvío antes → después | Reducción |
|---|---|---|---|---|---|---|
| IBS_NQ | pre-muestra: índices diarios antes de 2006 | 120 | requiere descarga | 0,28 | 0,32 → 0,23 | 30 % |
| CRIPTO_COMBO | forward en perpetuos con ejecución real (taker vs post-only) | 12 | desde ya | 0,26 | 0,36 → 0,34 | 6 % |
| NQ_TR | forward e-proceso desde 2026-11-14 | 12 | corriendo; necesita subida semanal de M1 | 0,21 | 0,67 → 0,56 | 17 % |
| CM4 | forward en perpetuos | 12 | desde ya | 0,15 | 0,40 → 0,37 | 7 % |
| TEMPORADA_INTL4 | forward e-proceso mensual TERMINAL | 12 | desde ya | 0,15 | 0,23 → 0,23 | 3 % |
| IBS_US2 | forward e-proceso TERMINAL | 12 | desde ya | 0,15 | 0,30 → 0,29 | 4 % |
| OFI | forward en perpetuos | 12 | desde ya | 0,14 | 0,36 → 0,34 | 6 % |
| PRIMAS_CANASTA | forward en papel de la canasta | 12 | desde ya (tramo sellado en Kaggle) | 0,13 | 0,25 → 0,24 | 3 % |
| CARRIL2 | forward en papel o micro | 12 | desde ya | 0,13 | 0,24 → 0,23 | 3 % |
| MOTOR_V2 | forward en papel de la cartera vigente | 12 | desde ya | 0,12 | 0,31 → 0,30 | 5 % |
| MACRO_RP | forward | 12 | desde ya | 0,10 | 0,25 → 0,24 | 3 % |
| PRE_FOMC | forward | 12 | 8 comunicados por año | 0,09 | 0,23 → 0,23 | 3 % |
| IBS_NQ | forward | 12 | desde ya (papel, cartera débil) | 0,09 | 0,32 → 0,30 | 5 % |
| SOM_FRANKLIN | forward | 12 | corriendo | 0,09 | 0,28 → 0,27 | 4 % |
| TESOROS_FIN_MES_LARGO | forward desde 2026-12 con la regla congelada | 12 | desde ya | 0,09 | 0,30 → 0,29 | 4 % |
| MVC1 | forward | 12 | si pasa a operable | 0,08 | 0,20 → 0,20 | 2 % |
| FXF3 | HOLDOUT A5 sellado | 63 | apertura con plan de potencia (K27) | 0,08 | 0,27 → 0,23 | 15 % |
| CRIPTO_V3 | forward | 12 | desde ya | 0,08 | 0,43 → 0,39 | 8 % |
| C2VZ_GLOBEX | forward | 12 | en papel | 0,08 | 0,24 → 0,23 | 3 % |
| RQ5 | forward | 12 | a decidir | 0,08 | 0,30 → 0,28 | 4 % |
| BONOS_GD30_AL30 | intradía histórico (BYMADATA Prefer) | 12 | si Nico lo compra | 0,05 | 0,45 → 0,41 | 9 % |
| BONOS_GD30_AL30 | grabación diaria Masella | 3 | corriendo | 0,05 | 0,45 → 0,44 | 2 % |

## 4. Sensibilidad a los supuestos declarados

Variantes: prior escéptico (mu0 = 0 en todas; NQ_TR con p(real) 0,15); heterogeneidad ×2 (+0,15 a los holdouts); errores de los posteriores con correlación 0,6; motor con correlación 0,8 con Carril 2 y 0,6 con Macro.

| Vía | base | prior_escéptico | heterogeneidad_x2 | errores_correlacionados_0,6 | motor_corr_0,8 |
|---|---|---|---|---|---|
| A_SWING_PERSONAL | 1,16 (P 1,00; q20 0,81) | 1,00 (P 0,99; q20 0,65) | 1,07 (P 0,99; q20 0,66) | 1,16 (P 0,98; q20 0,71) | 1,09 (P 1,00; q20 0,75) |
| A0_SWING_SOLO_CONFIRMADO | 1,11 (P 1,00; q20 0,76) | 0,91 (P 0,99; q20 0,58) | 1,04 (P 0,99; q20 0,64) | 1,11 (P 0,98; q20 0,66) | 1,11 (P 1,00; q20 0,76) |
| B_CRIPTO_PERPETUOS | 0,99 (P 1,00; q20 0,68) | 0,99 (P 1,00; q20 0,68) | 0,86 (P 0,99; q20 0,54) | 0,99 (P 0,99; q20 0,66) | 0,99 (P 1,00; q20 0,68) |
| C_PROP_INTRADIA | 0,71 (P 0,84; q20 0,11) | 0,26 (P 0,70; q20 -0,17) | 0,71 (P 0,84; q20 0,11) | 0,71 (P 0,83; q20 0,09) | 0,71 (P 0,84; q20 0,11) |
| D_FTMO_SWING | 0,57 (P 0,98; q20 0,34) | 0,53 (P 0,97; q20 0,30) | 0,63 (P 0,98; q20 0,36) | 0,57 (P 0,97; q20 0,32) | 0,57 (P 0,98; q20 0,34) |
| E_TODO_CAPITAL_PROPIO | 1,53 (P 1,00; q20 1,11) | 1,40 (P 1,00; q20 1,00) | 1,37 (P 0,99; q20 0,91) | 1,53 (P 0,99; q20 1,00) | 1,22 (P 1,00; q20 0,83) |
| F_BONOS_AR | 0,00 (P 0,50; q20 0,00) | 0,00 (P 0,50; q20 0,00) | 0,00 (P 0,50; q20 0,00) | 0,00 (P 0,50; q20 0,00) | 0,00 (P 0,50; q20 0,00) |

| Candidata (media) | base | prior_escéptico | heterogeneidad_x2 | errores_correlacionados_0,6 | motor_corr_0,8 |
|---|---|---|---|---|---|
| CRIPTO_COMBO | 0,95 | 0,95 | 0,82 | 0,95 | 0,95 |
| TEMPORADA_INTL4 | 0,59 | 0,52 | 0,50 | 0,59 | 0,59 |
| IBS_US2 | 0,56 | 0,47 | 0,42 | 0,56 | 0,56 |
| PRIMAS_CANASTA | 0,49 | 0,29 | 0,41 | 0,49 | 0,49 |
| CARRIL2 | 0,47 | 0,43 | 0,55 | 0,47 | 0,47 |
| CM4 | 0,54 | 0,54 | 0,43 | 0,54 | 0,54 |
| OFI | 0,49 | 0,49 | 0,44 | 0,49 | 0,49 |
| MOTOR_V2 | 0,42 | 0,42 | 0,36 | 0,42 | 0,42 |
| PRE_FOMC | 0,30 | 0,30 | 0,29 | 0,30 | 0,30 |
| MACRO_RP | 0,30 | 0,09 | 0,30 | 0,30 | 0,30 |
| MVC1 | 0,24 | 0,15 | 0,26 | 0,24 | 0,24 |
| SOM_FRANKLIN | 0,27 | 0,14 | 0,26 | 0,27 | 0,27 |
| TESOROS_FIN_MES_LARGO | 0,25 | 0,00 | 0,25 | 0,25 | 0,25 |
| IBS_NQ | 0,26 | 0,26 | 0,26 | 0,26 | 0,26 |
| C2VZ_GLOBEX | 0,18 | 0,12 | 0,18 | 0,18 | 0,18 |
| NQ_TR | 0,66 | 0,18 | 0,66 | 0,66 | 0,66 |
| RQ5 | 0,15 | 0,15 | 0,14 | 0,15 | 0,15 |
| CRIPTO_V3 | 0,13 | 0,13 | 0,13 | 0,13 | 0,13 |
| FXF3 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| BONOS_GD30_AL30 | -0,16 | -0,16 | -0,16 | -0,16 | -0,16 |
