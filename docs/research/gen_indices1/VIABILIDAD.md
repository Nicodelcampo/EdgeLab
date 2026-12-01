# Generador viable: INDICES1 — compuertas por regla (sin retornos con signo)

Estado: GENERADO (tools/generador_viable.py). Plantillas: `config/generador/plantillas_indices_v1.json`.

- **Reglas generadas:** 84 (todas se cuentan como pruebas en el pre-registro).
- **Viables:** 33. **Elegidas:** 27.
- **Aptas para prop firm** (planas antes de las 16:45 NY y riesgo de 1 micro ≤ 25% del DLL): 27 de las elegidas.
- **Umbrales:**
  - fricción/riesgo ≤ 0.08 R (micro ≤ 0.12);
  - movimiento sin signo ≥ 3.0 × fricción;
  - n ≥ 30 en DESC y esperado en REP y en HOLDOUT;
  - MDE de la lectura REP+HOLDOUT ≤ 0.1 R al nivel LORD++ (potencia 0.8);
  - duplicada si comparte más del 60% de (sesión, lado) con una elegida.

| id | inst | n_desc | por_anio | n_rep_esp | n_hold_esp | friccion_R | friccion_R_micro | mov_friccion | mde_R | prop_intradia | riesgo_usd_micro | elegida | motivo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AFQ_YM | YM | 1529 | 147.4 | 436.9 | 637.6 | 0.0262 | 0.0389 | 9.7 | 0.0407 | True | 96.3 | True |  |
| AFQ_NQ | NQ | 1512 | 145.8 | 436.3 | 630.7 | 0.0271 | 0.0347 | 10.43 | 0.0413 | True | 113.9 | True |  |
| AFQ_ES | ES | 1543 | 148.8 | 445.1 | 643.4 | 0.0422 | 0.0549 | 6.48 | 0.0417 | True | 105.1 | True |  |
| AFQ_RTY | RTY | 710 | 149.5 | 209.4 | 290.6 | 0.0158 | 0.0196 | 14.2 | 0.0593 | True | 140.4 | True |  |
| VCN_ES_u0p8 | ES | 489 | 47.1 | 141.1 | 203.9 | 0.0436 | 0.0567 | 5.63 | 0.0637 | True | 101.9 | True |  |
| AEU_YM_ladorev | YM | 379 | 36.5 | 108.3 | 158.0 | 0.0285 | 0.0422 | 6.93 | 0.0651 | True | 88.8 | True |  |
| AEU_YM_ladocont | YM | 379 | 36.5 | 108.3 | 158.0 | 0.0285 | 0.0422 | 6.93 | 0.0651 | True | 88.8 | True |  |
| AEU_ES_ladorev | ES | 395 | 38.1 | 113.9 | 164.7 | 0.0424 | 0.0551 | 4.79 | 0.0657 | True | 104.8 | True |  |
| AEU_ES_ladocont | ES | 395 | 38.1 | 113.9 | 164.7 | 0.0424 | 0.0551 | 4.79 | 0.0657 | True | 104.8 | True |  |
| D0830_NQ_ladorev | NQ | 161 | 15.5 | 46.5 | 67.2 | 0.0272 | 0.0348 | 4.69 | 0.0659 | True | 113.7 | True |  |
| D0830_NQ_ladocont | NQ | 161 | 15.5 | 46.5 | 67.2 | 0.0272 | 0.0348 | 4.69 | 0.0659 | True | 113.7 | True |  |
| D0830_ES_ladorev | ES | 187 | 18.0 | 53.9 | 78.0 | 0.0472 | 0.0615 | 3.1 | 0.0661 | True | 93.9 | True |  |
| D0830_ES_ladocont | ES | 187 | 18.0 | 53.9 | 78.0 | 0.0472 | 0.0615 | 3.1 | 0.0661 | True | 93.9 | True |  |
| VCN_NQ_u0p8 | NQ | 421 | 40.6 | 121.5 | 175.6 | 0.0286 | 0.0367 | 7.44 | 0.0664 | True | 107.9 | True |  |
| VCN_YM_u0p8 | YM | 438 | 42.2 | 125.2 | 182.6 | 0.0287 | 0.0425 | 8.41 | 0.0681 | True | 88.1 | True |  |
| CRR_NQ | NQ | 322 | 31.1 | 92.9 | 134.3 | 0.0295 | 0.0377 | 7.44 | 0.0693 | True | 104.9 | True |  |
| CRR_YM | YM | 269 | 25.9 | 76.9 | 112.2 | 0.0289 | 0.0429 | 5.74 | 0.0734 | True | 87.4 | True |  |
| NDR_YM_u0p3 | YM | 959 | 92.5 | 274.1 | 399.9 | 0.03 | 0.0445 | 15.04 | 0.074 | True | 84.1 | True |  |
| NDR_ES_u0p3 | ES | 970 | 93.5 | 279.8 | 404.5 | 0.0455 | 0.0592 | 11.27 | 0.0748 | True | 97.5 | True |  |
| CRR_ES | ES | 289 | 27.9 | 83.4 | 120.5 | 0.0453 | 0.0589 | 4.51 | 0.0776 | True | 98.0 | True |  |
| NDR_NQ_u0p3 | NQ | 872 | 84.1 | 251.6 | 363.8 | 0.0264 | 0.0338 | 19.01 | 0.0819 | True | 116.9 | True |  |
| VCN_ES_u0p7 | ES | 221 | 21.3 | 63.7 | 92.2 | 0.0428 | 0.0557 | 5.35 | 0.0827 | True | 103.7 | True |  |
| LNY_YM_ladocont | YM | 478 | 46.1 | 136.6 | 199.3 | 0.0305 | 0.0452 | 11.68 | 0.0846 | True | 82.9 | True |  |
| LNY_YM_ladorev | YM | 478 | 46.1 | 136.6 | 199.3 | 0.0305 | 0.0452 | 11.68 | 0.0846 | True | 82.9 | True |  |
| LNY_ES_ladocont | ES | 458 | 44.2 | 132.1 | 191.0 | 0.0472 | 0.0614 | 8.45 | 0.0859 | True | 94.0 | True |  |
| LNY_ES_ladorev | ES | 458 | 44.2 | 132.1 | 191.0 | 0.0472 | 0.0614 | 8.45 | 0.0859 | True | 94.0 | True |  |
| CRR_RTY | RTY | 140 | 29.5 | 41.3 | 57.3 | 0.0172 | 0.0213 | 11.5 | 0.099 | True | 128.8 | True |  |
| NOCHE_SIEMPRE_NQ | NQ | 2547 | 245.6 | 735.0 | 1062.5 | 0.0303 | 0.0387 | 9.54 | 0.0318 | True | 102.1 | False | control de exposición (no se nomina) |
| NOCHE_SIEMPRE_YM | YM | 2549 | 245.7 | 728.4 | 1062.9 | 0.0293 | 0.0434 | 10.29 | 0.0335 | True | 86.3 | False | control de exposición (no se nomina) |
| NOCHE_SIEMPRE_ES | ES | 2548 | 245.6 | 735.0 | 1062.5 | 0.0452 | 0.0588 | 7.04 | 0.0336 | True | 98.2 | False | control de exposición (no se nomina) |
| QTA_NQ | NQ | 1430 | 137.9 | 412.6 | 596.5 | 0.0285 | 0.0365 | 7.93 | 0.0366 | True | 108.3 | False | falla G6 |
| QTA_ES | ES | 1504 | 145.0 | 433.8 | 627.1 | 0.0429 | 0.0558 | 5.35 | 0.0372 | True | 103.6 | False | falla G6 |
| QTA_YM | YM | 1407 | 135.6 | 402.1 | 586.7 | 0.0279 | 0.0414 | 7.92 | 0.0384 | True | 90.5 | False | falla G6 |
| MIT_NQ_u0p2 | NQ | 1248 | 120.4 | 360.1 | 520.6 | 0.0318 | 0.0407 | 8.33 | 0.0413 | True | 97.2 | False | falla G6 |
| MIT_YM_u0p2 | YM | 1118 | 107.8 | 319.5 | 466.2 | 0.0306 | 0.0453 | 7.82 | 0.0445 | True | 82.6 | False | falla G6 |
| NOCHE_SIEMPRE_RTY | RTY | 1149 | 241.9 | 338.8 | 470.4 | 0.0158 | 0.0196 | 15.78 | 0.0466 | True | 140.4 | False | control de exposición (no se nomina) |
| MIT_ES_u0p2 | ES | 1054 | 101.6 | 304.0 | 439.5 | 0.0495 | 0.0644 | 5.63 | 0.0485 | True | 89.7 | False | falla G6 |
| MIT_RTY_u0p2 | RTY | 598 | 125.9 | 176.4 | 244.8 | 0.0164 | 0.0204 | 10.82 | 0.0568 | True | 134.9 | False | falla G6 |
| QTA_RTY | RTY | 591 | 124.4 | 174.3 | 241.9 | 0.0155 | 0.0192 | 11.95 | 0.0591 | True | 143.3 | False | falla G6 |
| D0830_YM_ladorev | YM | 172 | 16.6 | 49.2 | 71.7 | 0.0317 | 0.0471 | 4.26 | 0.0682 | True | 79.6 | False | tope de mecanismo |
| D0830_YM_ladocont | YM | 172 | 16.6 | 49.2 | 71.7 | 0.0317 | 0.0471 | 4.26 | 0.0682 | True | 79.6 | False | tope de mecanismo |
| MIT_NQ_u0p4 | NQ | 483 | 46.6 | 139.4 | 201.5 | 0.0357 | 0.0457 | 7.76 | 0.0694 | True | 86.6 | False | falla G6 |
| AEU_NQ_ladorev | NQ | 323 | 31.2 | 93.2 | 134.7 | 0.0215 | 0.0275 | 7.93 | 0.0701 | True | 143.8 | False | tope de mecanismo |
| AEU_NQ_ladocont | NQ | 323 | 31.2 | 93.2 | 134.7 | 0.0215 | 0.0275 | 7.93 | 0.0701 | True | 143.8 | False | tope de mecanismo |
| NDC_YM_u0p3 | YM | 959 | 92.5 | 274.1 | 399.9 | 0.03 | 0.0445 | 15.04 | 0.074 | True | 84.1 | False | falla G6 |
| NDC_ES_u0p3 | ES | 970 | 93.5 | 279.8 | 404.5 | 0.0455 | 0.0592 | 11.27 | 0.0748 | True | 97.5 | False | falla G6 |
| MIT_YM_u0p4 | YM | 387 | 37.3 | 110.6 | 161.4 | 0.0327 | 0.0485 | 8.31 | 0.0808 | True | 77.2 | False | falla G6 |
| NDC_NQ_u0p3 | NQ | 872 | 84.1 | 251.6 | 363.8 | 0.0264 | 0.0338 | 19.01 | 0.0819 | True | 116.9 | False | falla G6 |
| MIT_RTY_u0p4 | RTY | 248 | 52.2 | 73.1 | 101.5 | 0.0172 | 0.0213 | 10.37 | 0.0846 | True | 129.1 | False | falla G6 |
| VCN_YM_u0p7 | YM | 187 | 18.0 | 53.4 | 78.0 | 0.0326 | 0.0483 | 6.93 | 0.0898 | True | 77.5 | False | tope de mecanismo |
| MIT_ES_u0p4 | ES | 343 | 33.1 | 98.9 | 143.0 | 0.0525 | 0.0684 | 6.2 | 0.0927 | True | 84.5 | False | falla G6 |
| VCN_NQ_u0p7 | NQ | 151 | 14.6 | 43.6 | 63.0 | 0.029 | 0.0371 | 6.96 | 0.0988 | True | 106.6 | False | tope de mecanismo |
| LNY_NQ_ladocont | NQ | 381 | 36.7 | 109.9 | 158.9 | 0.0316 | 0.0404 | 13.59 | 0.1003 | True | 97.9 | False | falla G4 |
| LNY_NQ_ladorev | NQ | 381 | 36.7 | 109.9 | 158.9 | 0.0316 | 0.0404 | 13.59 | 0.1003 | True | 97.9 | False | falla G4 |
| AEU_RTY_ladorev | RTY | 139 | 29.3 | 41.0 | 56.9 | 0.0159 | 0.0197 | 10.14 | 0.1058 | True | 139.5 | False | falla G4 |
| AEU_RTY_ladocont | RTY | 139 | 29.3 | 41.0 | 56.9 | 0.0159 | 0.0197 | 10.14 | 0.1058 | True | 139.5 | False | falla G4 |
| VCN_RTY_u0p8 | RTY | 153 | 32.2 | 45.1 | 62.6 | 0.0148 | 0.0183 | 13.3 | 0.114 | True | 150.3 | False | falla G4 |
| NDR_RTY_u0p3 | RTY | 391 | 82.3 | 115.3 | 160.1 | 0.0155 | 0.0192 | 27.95 | 0.1162 | True | 143.5 | False | falla G4 |
| NDC_RTY_u0p3 | RTY | 391 | 82.3 | 115.3 | 160.1 | 0.0155 | 0.0192 | 27.95 | 0.1162 | True | 143.5 | False | falla G4,G6 |
| D0830_RTY_ladorev | RTY | 84 | 17.7 | 24.8 | 34.4 | 0.0151 | 0.0187 | 11.16 | 0.1243 | True | 146.8 | False | falla G3,G4 |
| D0830_RTY_ladocont | RTY | 84 | 17.7 | 24.8 | 34.4 | 0.0151 | 0.0187 | 11.16 | 0.1243 | True | 146.8 | False | falla G3,G4 |
| HRV_NQ | NQ | 137 | 13.2 | 39.5 | 57.1 | 0.0324 | 0.0415 | 9.22 | 0.1466 | True | 95.3 | False | falla G4 |
| LNY_RTY_ladocont | RTY | 181 | 38.1 | 53.4 | 74.1 | 0.0157 | 0.0194 | 22.54 | 0.1471 | True | 141.4 | False | falla G4 |
| LNY_RTY_ladorev | RTY | 181 | 38.1 | 53.4 | 74.1 | 0.0157 | 0.0194 | 22.54 | 0.1471 | True | 141.4 | False | falla G4 |
| NDR_YM_u0p6 | YM | 271 | 26.1 | 77.4 | 113.0 | 0.0292 | 0.0433 | 17.81 | 0.1478 | True | 86.5 | False | falla G4 |
| NDC_YM_u0p6 | YM | 271 | 26.1 | 77.4 | 113.0 | 0.0292 | 0.0433 | 17.81 | 0.1478 | True | 86.5 | False | falla G4,G6 |
| NDR_ES_u0p6 | ES | 264 | 25.5 | 76.1 | 110.1 | 0.0421 | 0.0548 | 12.53 | 0.1494 | True | 105.3 | False | falla G4 |
| NDC_ES_u0p6 | ES | 264 | 25.5 | 76.1 | 110.1 | 0.0421 | 0.0548 | 12.53 | 0.1494 | True | 105.3 | False | falla G4,G6 |
| VCN_RTY_u0p7 | RTY | 51 | 10.7 | 15.0 | 20.9 | 0.0128 | 0.0159 | 15.55 | 0.1568 | True | 172.8 | False | falla G3,G4 |
| HRV_ES | ES | 125 | 12.1 | 36.1 | 52.1 | 0.0432 | 0.0562 | 7.04 | 0.1615 | True | 102.7 | False | falla G4 |
| HRV_YM | YM | 117 | 11.3 | 33.4 | 48.8 | 0.032 | 0.0475 | 8.51 | 0.1635 | True | 78.8 | False | falla G4 |
| NDR_NQ_u0p6 | NQ | 212 | 20.4 | 61.2 | 88.4 | 0.0241 | 0.0309 | 22.81 | 0.1804 | True | 128.0 | False | falla G4 |
| NDC_NQ_u0p6 | NQ | 212 | 20.4 | 61.2 | 88.4 | 0.0241 | 0.0309 | 22.81 | 0.1804 | True | 128.0 | False | falla G4,G6 |
| VIS_ES | ES | 87 | 8.4 | 25.1 | 36.3 | 0.0344 | 0.0448 | 8.45 | 0.1907 | True | 129.0 | False | falla G3,G4 |
| VIS_NQ | NQ | 87 | 8.4 | 25.1 | 36.3 | 0.0232 | 0.0297 | 13.91 | 0.1909 | True | 133.4 | False | falla G3,G4 |
| VIS_YM | YM | 87 | 8.4 | 24.9 | 36.3 | 0.0215 | 0.0319 | 15.64 | 0.1953 | True | 117.4 | False | falla G3,G4 |
| VIE_NQ | NQ | 76 | 7.3 | 21.9 | 31.7 | 0.0243 | 0.0311 | 15.77 | 0.2193 | True | 127.3 | False | falla G3,G4 |
| HRV_RTY | RTY | 67 | 14.1 | 19.8 | 27.4 | 0.017 | 0.0211 | 19.16 | 0.2401 | True | 130.4 | False | falla G3,G4 |
| NDR_RTY_u0p6 | RTY | 92 | 19.4 | 27.1 | 37.7 | 0.0153 | 0.019 | 32.8 | 0.2526 | True | 144.9 | False | falla G3,G4 |
| NDC_RTY_u0p6 | RTY | 92 | 19.4 | 27.1 | 37.7 | 0.0153 | 0.019 | 32.8 | 0.2526 | True | 144.9 | False | falla G3,G4,G6 |
| VIE_YM | YM | 56 | 5.4 | 16.0 | 23.4 | 0.0266 | 0.0395 | 13.26 | 0.2566 | True | 94.9 | False | falla G3,G4 |
| VIE_ES | ES | 66 | 6.4 | 19.0 | 27.5 | 0.0352 | 0.0458 | 10.28 | 0.2666 | True | 126.2 | False | falla G3,G4 |
| VIS_RTY | RTY | 39 | 8.2 | 11.5 | 16.0 | 0.0111 | 0.0138 | 25.02 | 0.2698 | True | 199.3 | False | falla G3,G4 |
| VIE_RTY | RTY | 42 | 8.8 | 12.4 | 17.2 | 0.0162 | 0.0201 | 18.71 | 0.312 | True | 136.5 | False | falla G3,G4 |
