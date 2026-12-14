# Pre-registro: holdout_a6_cripto_taker_flow_7d_20261214 (`CRIPTO_MN_BAJA_ROTACION_20261214`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-14
Etapa del embudo: EF3 / HOLDOUT A5 (apertura única A6-2 autorizada por Nico el 2026-12-14 tras auditoría forense anti-sesgos; `TERMINAL >= 2026-10-01` sellado).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 HOLDOUT-A5 / A6-2 una sola lectura sin tocar TERMINAL; §3 costos `0/10/40 bps` sobre turnover real; §4/#11 lectura en dos preguntas).
Antecedentes: `PISTA_VIVA`: `F-CRIPTO-TAKER-FLOW-7D-DB-REP`, `F-CRIPTO-TAKER-FLOW-7D-DB-PISTA`; `NO_REPETIR`: `F-CRIPTO-MN-4H1D-DESC-NO`, `F-CRIPTO-MN-14D-LVOL-DESC`.
Cambio respecto a falla previa: Motor corregido eliminando completamente el look-ahead `0,427%` sobre `ret_fwd` en selección causal (invarianza por prefijo bit a bit `True` sobre `711` días en `docs/research/auditoria_sesgos_20261214/AUDITORIA_SESGOS.md`, `DESC` causal `Sh 10bps +0,877`, `REP` causal `Sh 10bps +1,200`, `0 bps +1,380`, delay `+4H Sh 10bps +0,830 / +1,110`). Se abre **una sola vez `HOLDOUT A5`** con regla y banda muerta (`top-6 / hold<=12`) congeladas.
Potencia previa: En ~`540` días / `18` meses `HOLDOUT A5` con efecto causal `Sh >= 0,90` y `1` prueba (`alfa 0,05`), potencia >`0,80` (`n_fijo = 540`).

## Justificación económica y cómo podría refutarse

- **Justificación económica:** Flujo agresivo comprador (`taker_qvol / qvol`) acumulado `7d` en universo líquido causal (`top-30` PIT de `221` pares USDT) captura desequilibrio de liquidez/flujo institucional con rotación comprimida (`~0,16/día`), operando 100 % dollar-neutral apto para `Lighter 0 bps` / `Binance Post-Only`.
- **Cómo podría refutarse:** Si en `HOLDOUT A5` cae a `Sharpe <= 0` a `10 bps` o `0 bps`, falla `p_plac >= 0,05` frente al placebo con idéntica banda muerta, o degrada el Sharpe del pilar cripto / Núcleo 3P.

K68: no aplica — perpetuos USDT PIT continuos `< 2026-10-01` sin empalmes CME.
Diagnóstico de mecanismo: no aplica — lectura única de regla congelada en `HOLDOUT A5`.
Pregunta 1: Serie mensual neta en `HOLDOUT A5` bajo `0 bps` (`Lighter Post-Only`), `10 bps` (`fallback`) y `40 bps` (estrés), más `p_boot` y turnover real.
Pregunta 2: Exceso frente a placebo cross-sectional con banda muerta (`B = 400`, `p_plac`) más correlación y efecto `50/50` sobre `CRIPTO_COMBO` y el Núcleo vigente en `HOLDOUT A5`.
Frecuencia: Rebalanceo diario condicional por banda muerta (`~30` pasos/mes, rotación esperada `~0,16/día`); se reportará retorno anualizado, Sharpe `[IC90]`, `MDD`, episodios y aporte al pilar cripto.
