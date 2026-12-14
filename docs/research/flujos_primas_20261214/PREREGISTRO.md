# Pre-registro: flujos_primas_20261214 (`FLUJOS_PRIMAS_20261214`, `3` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-14
Etapa del embudo: EF2/EF3 (`DESC` primero; lectura única congelada en `REP` SÓLO para pruebas que superen `BH q=0,10` + placebo `p<0,05` en `DESC`; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos` con `estimados_permitidos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `NO_REPETIR`: `F-FLUJOS-INST-20Y`, `F-SUBASTAS-TESORO-CICLO`, `F-CARRY-FUTUROS-EMPALME`, `F-TRANSFER-TESOROS-FIN-MES-OTRAS-CLASES`, `F-CATALOGO-MECANISMOS-V5-D1-SIN-COMBINACION`.
Cambio respecto a falla previa: A diferencia de `F-FLUJOS-INST-20Y` (rebalanceo mensual fijo 60/40 T-1..T+1), `F-SUBASTAS-TESORO-CICLO` (ventanas de subasta), `F-CARRY-FUTUROS-EMPALME` (roll-yield por salto de empalme), `F-TRANSFER-TESOROS-FIN-MES-OTRAS-CLASES` (compra mensual T-3..T en 12 futuros) y `F-CATALOGO-MECANISMOS-V5-D1-SIN-COMBINACION` (reglas técnicas D1), se evalúan 3 mecanismos multi-día no explorados exactamente en M1 NT8 causal con costos `base`/`adverso` y K68 estricto: (1) `QUARTER_END_STOCK_BOND_REBAL` (rebalanceo trimestral de pensiones en los últimos 3 días hábiles del trimestre Mar/Jun/Sep/Dic, largo/corto `(ZN+ZB)` vs `(ES+YM)` opuesto al drift acumulado del trimestre previo), (2) `NON_EQUITY_TSMOM_9FUT` (momentum multi-mes 252d-skip-21d mensual sobre 9 futuros no-equity `ZN, ZB, 6E, 6B, GC, SI, HG, CL, NG` ponderado por `1/ATR20`), y (3) `TURN_OF_QUARTER_NON_EQUITY` (ventana cambio de trimestre `[último día Q, primeros 3 días Q+1]` largo equiponderado en riesgo sobre los mismos 9 futuros no-equity).
Potencia previa: En `DESC` (A5 2006–2025, ~`120–140` meses `DESC`), `QUARTER_END_STOCK_BOND_REBAL` y `TURN_OF_QUARTER_NON_EQUITY` suman ~`45` trimestres `DESC` (~`180` ventanas/meses-evento); `NON_EQUITY_TSMOM_9FUT` evalúa ~`120+` meses multi-activo con potencia para detectar `Sharpe >= 0,55` tras costo canónico.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** (1) Mandatos institucionales de fondos de pensión y balanceados ejecutan rebalanceo trimestre-a-trimestre entre renta variable y bonos cuando el spread trimestral se desvía; (2) Tendencia macro multi-mes (`12m-1m`) refleja ajuste gradual de inventarios, bancos centrales y flujos comerciales en tasas, divisas, metales y energía fuera de renta variable US; (3) Flujos institucionales de cambio de trimestre en futuros no-equity concentran aportes nuevos fuera de la ventana mensual ya refutada.
- **Cómo podría refutarse:** Si en `DESC` alguna hipótesis rinde `Sharpe <= 0` tras costo `base`/`adverso`, falla `BH (q = 0,10)` o no supera su placebo de fechas/momento (`B = 400`, `p < 0,05`), queda descartada sin leer `REP` ni `HOLDOUT`.

K68: excluye — saltos de empalme `roll_nt8` excluidos al construir retornos diarios limpios y ventanas multi-día en M1 NT8.
Diagnóstico de mecanismo: no aplica — 3 hipótesis prespecificadas sin búsqueda de grilla.
Pregunta 1: Serie mensual neta en `DESC` (`base` y `adverso`) con corrección BH (`q = 0,10`) sobre 3 pruebas; lectura única congelada en `REP` únicamente para las ganadoras.
Pregunta 2: Exceso frente a placebo de momento/fechas permutadas (`B = 400`) y correlación mensual contra el Núcleo 3P vigente (`IBS_US2 + TEMPORADA_INTL4 + CRIPTO_COMBO`) en `DESC`.
Frecuencia: Ventanas trimestrales (~`1–4` eventos/mes equivalente) en `QUARTER_END_STOCK_BOND_REBAL` / `TURN_OF_QUARTER_NON_EQUITY` y rebalanceo mensual multi-activo en `NON_EQUITY_TSMOM_9FUT`; el reporte declarará `ops/mes`, `R/mes`, `t`, `IC90`, `MDD`, episodios y correlación con Núcleo 3P.
