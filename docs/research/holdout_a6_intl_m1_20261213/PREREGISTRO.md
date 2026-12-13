# Pre-registro: lectura única `HOLDOUT A5` bajo A6-2 para `INTL_MODERNO_IBS_TEMP` (`DEUIDXEUR` IBS y `TEMPORADA_RESULTADOS` M1)

Estado: PRE-REGISTRO
Fecha: 2026-12-13
Etapa del embudo: EF4 (lectura única `HOLDOUT A5` bajo protocolo A6-2 para la familia `INTL_MODERNO_IBS_TEMP`; `TERMINAL >= 2026-10-01` 100% sellado).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado; reglas heredadas y congeladas en `DESC+REP` (`RESULTADO.md` y `RESULTADO_DUKASCOPY_M1.md`) sin cambiar parámetros, utilizando únicamente M1 real Dukascopy con spread `ask - bid` medido.
Antecedentes: `tools/antecedentes.py`: `INTL_MODERNO_IBS_TEMP` (`DEUIDXEUR` `IBS +0,104 R` y `TEMPORADA +0,236 R, p=0,041`; `JPNIDXJPY` `TEMPORADA +0,163 R, p=0,092`; `FRAIDXEUR` `TEMPORADA +0,159 R, p=0,089`; `AUSIDXAUD` `TEMPORADA +0,110 R`), `PRE2006_IBS_TEMPORADA`, `IDEAS_BARATAS_T1`, y `NO_REPETIR` (`F-MOTOR-SWING-PROP`, `F-TEMPORADA-RESULTADOS-VARIANTES-NO`, `F-C2-VBB-DBO-P80`).
Potencia previa: cada celda individual M1 Dukascopy `2016–2026` dispone de ~45–55 operaciones en `HOLDOUT A5` (`~32 meses`, potencia individual ~0,15–0,25) y ~190 ops en la canasta `TEMPORADA_INTL4` (`potencia ~0,35–0,45`); se declara explícitamente lectura informativa A6-2 (`informativa=True`) autorizada por Nico el 2026-12-13.
Cambio respecto a falla previa: en cumplimiento de `F-TEMPORADA-RESULTADOS-VARIANTES-NO` y de lo hallado frente a Yahoo diario, no se prueban variantes ni se usa cierre diario de subasta ni costos sintéticos de `8 bps`; se miden únicamente las 5 celdas congeladas positivas sobre M1 real Dukascopy con spread `ask - bid` medido antes de cierre local.

## Justificación económica y cómo podría refutarse

- **Justificación económica:**
  - `IBS__DEUIDXEUR`: provisión de liquidez al cierre pre-subasta Xetra (`17:25 CET`) cuando el DAX cierra en el decil inferior de la sesión (`IBS < 0,10`), beneficiada por spread real medido (`~0,90 bps`).
  - `TEMPORADA_RESULTADOS` (`DAX`, `CAC 40`, `Nikkei 225`, `ASX 200`): flujos semanales durante la ventana global de balances trimestrales (`10–45` días post-cierre de trimestre), que mostró persistencia tanto en `1990–2005` como en `DESC` y `REP` `2016–2026-09` en estos 4 índices M1.
- **Cómo podría refutarse:**
  - Si en `HOLDOUT A5` (`2016–2026-09`) la canasta `TEMPORADA_INTL4` o `IBS__DEUIDXEUR` rinde `R neto <= 0`, se anula bajo costo adverso `2x spread`, o no supera al placebo de momento (`IBS >= 0,10`) / semanas fuera de temporada.

## Reglas congeladas (`5` celdas A6-2)

1. `IBS__DEUIDXEUR` (`Europe/Berlin`, `09:00–17:30`, cierre `17:25`, `< 0,10 -> > 0,50`, tope `10` sesiones).
2. `TEMPORADA__DEUIDXEUR` (`Europe/Berlin`, lunes apertura a viernes cierre en ventana `10–45` días post-trimestre).
3. `TEMPORADA__FRAIDXEUR` (`Europe/Paris`, misma regla semanal congelada).
4. `TEMPORADA__JPNIDXJPY` (`Asia/Tokyo`, misma regla semanal congelada).
5. `TEMPORADA__AUSIDXAUD` (`Australia/Sydney`, misma regla semanal congelada).

Diagnóstico de mecanismo: no aplica búsqueda de grilla — se leen `5` celdas congeladas (`n_efectivo = 1` por celda) únicamente en `HOLDOUT` de `edgelab.holdout.a5_bloque` sobre `E:\dukascopy_parquet_dev\<INST>\<INST>_m1.parquet`, con `TERMINAL >= 2026-10-01` sellado.
Pregunta 1: serie mensual neta (`R neto/op`, `R/mes`, `Sharpe anual` con `IC90`, `p_boot`) y `BH (q = 0,10)` sobre las `5` celdas + canasta conjunta `TEMPORADA_INTL4`.
Pregunta 2: exceso frente a placebo de momento (`IBS >= 0,10`) para `IBS__DEUIDXEUR` y frente a semanas fuera de temporada en `HOLDOUT A5` para `TEMPORADA_RESULTADOS`.
Frecuencia: `~1,5–1,7` ops/mes por celda (`~7–8` ops/mes combinadas); no operan más porque filtran cierres extremos o las semanas activas de reportes; se reporta `R/mes` y consistencia frente a `DESC+REP`.
