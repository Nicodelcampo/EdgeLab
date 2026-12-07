# COMBINACION_HIBRIDA_TERMINAL: Lectura Única de Vigilancia/Tamaño en `TERMINAL >= 2026-10-01` (`Carril2 + INTRADIA8`, pre-registro, 2026-12-06)

Estado: PRE-REGISTRO — **Etapa EF4** (lectura única observacional de vigilancia/tamaño en `TERMINAL >= 2026-10-01`, `2026-10-01 → 2026-11-23`) autorizada explícitamente por Nico en el chat (`2026-12-06`, opción **B**: levantar el sello `TERMINAL` para ver la curva acumulada de la combinación congelada `70% Carril2_Sell15 + 30% INTRADIA8` desde el cierre del `30-sep`). Familia `COMBINACION_HIBRIDA_TERMINAL` (padres `CARRIL2_A5`, `CANASTA_AMPLIA`, `FUNDEDSYNC`). **Pruebas:** `1` (`COMBINACION_HIBRIDA_TERMINAL_CURVA`).
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Autorización explícita K27 / HOLDOUT-A4:** Nico (`2026-12-06`, chat: *«b»* tras explicar la opción B) autorizó levantar el sello `TERMINAL` sobre `C:\EdgeLab\sellado` (`2026-10-01 .. 2026-11-23`) para inspeccionar esta combinación con pesos y escalados estrictamente congelados `< 2026-10-01`.

Cambio respecto a falla previa: ataca las fallas heredadas (`F-FUNDEDSYNC-SIN-VENTAJA`, `F-A20-NO-TRANSFIERE`, `F-VENDEDOR-FUNDEDSYNC-CURVAS-2022`, `F-CARTERA-8-NOV`, `F-MOTOR-MINI-BUILDER-INTRADIA-REFUTA`) porque:
- (1) no depende de módulos intradía sin señal ni de `A20` en otros activos ni toma la curva del vendedor (`2022–2026`) como evidencia confirmatoria; pondera en `70%` la canasta swing `Carril2_Sell15` ya confirmada fuera de muestra en `HOLDOUT A5` y acota `INTRADIA8` a `30%` de presupuesto de volatilidad congelado `< 2026-10-01`;
- (2) todas las reglas, pesos y escalados `sd_DESC_REP` quedan **100% congelados antes de leer `2026-10-01 .. 2026-11-23`**, se respeta `SESIONES_EXCLUIDAS_HOLDOUT` (`edgelab/holdout.py`) y se evalúan con costos canónicos `edgelab/costos.py` y el motor exacto C# `Harness.exe` (`broker`) + `tools/carril2.py`, sin optimización post-hoc.

Antecedentes:
- `python tools/antecedentes.py "carril2 intradia8 combinacion terminal holdout" --familia COMBINACION_HIBRIDA_TERMINAL`
- `docs/research/censo_prop_swing_intradia_20261206/RESULTADO.md` (censo Swing+Intradía previo en `DESC+REP`).
- `docs/research/holdout_a5_nocme_20261127/RESULTADO.md` (`CARRIL2_A5` confirmada en `HOLDOUT A5`, `TERMINAL` previamente sellado).
- `docs/research/carteras_locales_correlacion_20261126/RESULTADO.md` (`INTRADIA8` medida hasta `2026-09-30`).
- `docs/forward/FLUJO_SEMANAL.md` y `docs/incidents/AMENDMENT_HOLDOUT-A4_2026-10-22.md`.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K27 / HOLDOUT-A4: apertura explícita única registrada en `docs/research/HOLDOUT_VENTANAS.jsonl` (`desde=20261001`, `hasta=20261123`) bajo autorización humana expresa para vigilancia/tamaño con pesos congelados.
- K28/K34: costos canónicos únicos (`edgelab/costos.py`) en futuros/micros (`ES, NQ, YM, GC` para Carril 2; `MNQ, MES` para `INTRADIA8`) y paridad verificada en `2025–2026-09` antes de leer el `TERMINAL`.
- K51/K32: pre-registro committeado y contado (`1` prueba en `TRIAL_REGISTRY_GLOBAL.jsonl`) antes de leer un solo tick de `C:\EdgeLab\sellado`.

Potencia previa: con `N ≈ 38` sesiones hábiles (`2026-10-01 → 2026-11-23`) y una expectativa conservadora de Sharpe anualizado `0,65` (`efecto = 0,04095 sd/día`), la potencia estadística de una prueba fija a `α = 0,05` es **`0,082 < 0,80`** (hacen falta `~3.688` días para potencia `0,80`). Compuerta `K27` levantada explícitamente por Nico para lectura única de vigilancia/curva y seguimiento `e-proceso`, declarando de antemano que un signo negativo o positivo en `38` días **no** confirma ni refuta estadísticamente por sí solo, salvo cruce de umbral de futilidad/drawdown.

Diagnóstico de mecanismo: cero búsqueda ni optimización. Composición congelada ex-ante (`<= 2026-09-30`):
1. **Pata Swing (`70%` del presupuesto de volatilidad):** `Carril2_Sell15` = los `15` pares de `PESOS_CARRIL2_SELLADA.json` operables sobre `NQ, ES, YM, GC` (`C2_D7_{ES,GC,NQ}`, `C2_IBS_{ES,NQ}`, `C2_ROT_{ES,GC}`, `C2_TOM_{NQ,YM}`, `C2_TT_{ES,NQ,YM}`, `C2_VBB_{ES,NQ,YM}`; se omite `C2_TOM_RTY` por ausencia de `RTY` en `C:\EdgeLab\sellado`), ejecutada en `D1+M1` continuo (`data/m1nt8` hasta `2026-09-30` + `C:\EdgeLab\sellado` `2026-10-01..2026-11-23`, más `^VIX`/`^VXN` de Yahoo hasta `2026-11-23`) con reconstrucción telescópica de MTM diario incluyendo operaciones abiertas que cruzan desde fines de septiembre.
2. **Pata Intradía (`30%` del presupuesto de volatilidad):** `INTRADIA8` (`T_NQ, R_NQ, Z_NQ, V_NQ, RQ5_NQ, FR_NQ, RQ5_ES, ES5N_ES`) corrida con el motor exacto C# `Harness.exe` en modo `broker` sobre barras M1 continuas (`2025-01-01 → 2026-11-23`), descontando fricción canónica de micros (`MNQ`, `MES`).
3. **Combinación congelada:** `r_comb[t] = 0,70 * (r_c2[t] / sd_c2_DR) + 0,30 * (r_i8[t] / sd_i8_DR)`, escalada a **`10%` volatilidad anual** usando únicamente `sd_comb_DR` calculado sobre `2019-07 → 2026-09-30` (`DESC+REP`).

## Justificación económica
Mostrar sin sesgo de selección la trayectoria real fuera de muestra (`2026-10-01 → 2026-11-23`) de la cartera híbrida Swing+Intradía sobre las primeras `~8` semanas posteriores al cierre del `30-sep`, midiendo en paralelo la curva realizada de `Carril2_Sell15`, `INTRADIA8`, el combinado `@ 10% vol` y la correlación entre ambas patas durante octubre–noviembre de 2026.

## Cómo podría refutarse
- Caída o pérdida sistemática en `TERMINAL` (`Sharpe < -1,5` o drawdown severo de vigilancia) con divergencia fuerte respecto al comportamiento esperado de las patas congeladas.
- Alta correlación positiva intrínseca entre ambas patas durante `oct–nov 2026` que anule el beneficio de diversificación observado en `HOLDOUT A5` previo.
