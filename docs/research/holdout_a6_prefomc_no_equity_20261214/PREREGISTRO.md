# Pre-registro: holdout_a6_prefomc_no_equity_20261214 (`DEFENSIVO_NO_EQUITY_20261214`, `1` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-14
Etapa del embudo: EF3-HOLDOUT (`A6-2` lectura única congelada sobre bloque `HOLDOUT` de A5 `< 2026-10-01`; `TERMINAL >= 2026-10-01` intacto y sellado).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos` + K33 explícito; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `docs/research/ejecucion_y_tasas_20261214/RESULTADO.md` (`F-PRE-FOMC-NO-EQUITY-BH-20261214`, `DESC+REP` `667` ops, `+0,086 R` neto, `+0,072 R` adverso, `Sh = 0,64`, `q_BH = 0,012`, `6/6` positivos, placebo `pm = -0,035`, `p = 0,00`, corr cola20% vs `IBS = -0,09`).
Cambio respecto a falla previa: regla congelada en `DESC+REP` (`PRE_FOMC_NO_EQUITY_6`), sin ajustes ni variantes nuevas; apertura única `A6-2` informativa sobre bloques `HOLDOUT` de A5.
Potencia previa: En los ~`63` meses `HOLDOUT` de A5 (`~200` ops esperadas entre los 6 futuros `6E, 6B, GC, SI, HG, CL`), potencia informativa A6-2 (`efecto_desc = 0.64`, lectura única sin relectura).

## Justificación económica y cómo podría refutarse

- **Justificación económica:** Menor provisión de liquidez y cobertura previa a los comunicados programados de la Fed (`FOMC`) fuera de renta variable: compra a apertura `18:00 NY` y cierre `13:55 NY` (`c1355` con offset roll K68) en `6E, 6B, GC, SI, HG, CL`.
- **Cómo podría refutarse:** Si en la lectura única de `HOLDOUT A5` rinde neto `<= 0`, se anula bajo costo adverso K33, falla la mayoría de activos (`< 4/6`) o no supera su placebo de momento (`B = 400`).

K68: excluye — ventanas con empalme `roll_nt8` descartadas (`emp[d] == True`); ajuste `offs_roll` en `c1355`; fechas `TERMINAL >= 2026-10-01` excluidas en `cargar_sesiones_nt8`.
Diagnóstico de mecanismo: no aplica — regla congelada exacta de `DESC+REP`.
Pregunta 1: Serie mensual neta y adversa en `HOLDOUT A5` (`6E, 6B, GC, SI, HG, CL`, pesos iguales, K33 dentro de `estimados_permitidos`), Sharpe `IC90` y `p_boot`.
Pregunta 2: Exceso neto frente a placebo de momento (`B = 400` sesiones no-FOMC del propio `HOLDOUT A5`) y contribución marginal (`ΔSh`, `ΔN_eff`, `corr_cola20%`) al agregarse al **Núcleo 3P** en `HOLDOUT A5`.
Frecuencia: Esperada `~3,5 ops/mes` en canasta (`~200–220` ops en `HOLDOUT A5`); se reportan operaciones totales, `ops/mes`, `R/op`, `R/mes`, `Sharpe (IC90)` y episodios.
