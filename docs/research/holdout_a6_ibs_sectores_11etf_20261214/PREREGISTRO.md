# Pre-registro: holdout_a6_ibs_sectores_11etf_20261214 (`IBS_GLOBAL_SECTORES_20261214`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-14
Etapa del embudo: EF3 / HOLDOUT A5 (apertura única congelada A6-2 autorizada por Nico el 2026-12-14; `TERMINAL >= 2026-10-01` intacto y sellado).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 HOLDOUT-A5 / A6-2 una sola lectura sin tocar TERMINAL; §3 exceso K66 DTB3 + `2/5 bps`; §4/#11 lectura en dos preguntas).
Antecedentes: `PISTA_VIVA`: `F-IBS-U20-SECTORES-11ETF-REP`, `F-IBS-U20-YM-DESC`; `NO_REPETIR`: `F-IBS-INTL6-M1-Y-XS-MN-NO`, `F-DIV-ORT-HOLDOUT-20261213`.
Cambio respecto a falla previa: `IBS_U20_SECTORES_11ETF` llega al HOLDOUT A5 tras aprobar en **ambos** bloques de desarrollo (`DESC`: `4.730` ops, `11/11` ETFs `+`, `Sh +0.984`, `q_BH 0.0018`, `p_plac 0.0025`; `REP`: `1.271` ops, `10/11` ETFs `+`, `Sh +0.903`, `81%` meses `+`, `p_plac 0.0025`), evitando las patas que fallaron (`IBS_U20_INTL6_M1` y `XS_SECTOR_IBS_MN_9ETF`). Se abre **una sola vez** con regla y costos congelados sin re-optimizar ningún parámetro.
Potencia previa: Con ~`63` meses `HOLDOUT A5` (~`1.850` operaciones esperadas a ~`30 ops/mes`) y efecto observado en `DESC+REP` de `+0.107 R/op` (`Sh ~0.95`), potencia >`0,90` a `alfa = 0,05` unilateral (`n_fijo = 1800`).

## Justificación económica y cómo podría refutarse

- **Justificación económica:** Liquidez al cierre (`IBS <= 0,20`) seguida de reversión hacia equilibrio (`IBS > 0,50`, tope 5 sesiones) en los `11` ETFs sectoriales y globales más líquidos de EE. UU. (`XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, EFA, EEM`), descontando íntegramente financiación `DTB3` (K66) y fricción `2 bps` base / `5 bps` adverso.
- **Cómo podría refutarse:** Si en `HOLDOUT A5` cae por debajo de `0` neto o adverso, `p_boot >= 0,10` o no supera su placebo de momento (`B = 400`, `p >= 0,05`).

K68: no aplica — ETFs al contado con ajuste de exceso K66 (`risk_free_dtb3_prev`); `TERMINAL >= 2026-10-01` sellado.
Diagnóstico de mecanismo: no aplica — lectura única de regla congelada sin grilla ni perillas.
Pregunta 1: Serie neta mensual en `HOLDOUT A5` tras K66 + `2 bps` base / `5 bps` adverso (`n_ops`, `R neto/adv`, `Sharpe [IC90]`, `p_boot`, activos positivos sobre `11`).
Pregunta 2: Exceso frente a placebo de momento (`B = 400`, `p_plac`) y aporte marginal sobre el **Núcleo 3P** y en blend `50/50` dentro del pilar `IBS`.
Frecuencia: ~`30 ops/mes` combinadas entre `11` ETFs (~`1.800` ops esperadas en `63` meses `HOLDOUT A5`); se reportará `ops/mes`, `R/mes`, `t`, `MDD` y episodios.
