# Pre-registro: cobertura_cola_y_ibs_no_equity_20261214 (`COBERTURA_COLA_IBS_20261214`, `2` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-14
Etapa del embudo: EF2/EF3 (`DESC` primero; lectura única congelada en `REP` SÓLO para pruebas que superen `BH q=0,10` + placebo `p<0,05` en `DESC`; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 exceso K66 DTB3 + `2/5 bps`, causalidad K61 `VIX` cierre previo; §4/#11 lectura en dos preguntas).
Antecedentes: `PISTA_VIVA`: `F-IBS-U20-SECTORES-11ETF-HOLDOUT`, `F-TOM-DURACION-4-PISTA-20261214`; `NO_REPETIR`: `F-FTQ-VIX-GC-HOLDOUT-NO`, `F-PRE-FOMC-NO-EQUITY-HOLDOUT-NO`.
Cambio respecto a falla previa: Se evita comprar futuros de oro/materias primas en pánico (`FTQ_VIX__GC` / `PRE_FOMC_NO_EQUITY_6`). Aquí atacamos la cola izquierda conjunta del pilar `IBS` (`corr_cola20% = 0,9746`) por dos mecanismos no probados sobre `IBS_11ETF`: (1) `IBS_U20_BONOS_ORO_6ETF` (regla congelada `IBS <= 0,20 -> > 0,50` en `6` ETFs no-equity `IEF, TLT, LQD, HYG, GLD, DBC` con K66 `DTB3 + 2/5 bps`), y (2) `IBS11_VIX_REGIMEN_SIZING` (escalador causal K61: reducir a `0,5x` el tamaño de `IBS_11ETF` cuando `vix_close_prev > 1,15 * sma20_prev`, midiendo exceso neto contra exposición constante equivalente y `ΔRet/MDD`).
Potencia previa: En `DESC` (`2006–2026`, `~147` meses), `IBS_U20_BONOS_ORO_6ETF` genera ~`2.300` operaciones (~`16 ops/mes`) y `IBS11_VIX_REGIMEN_SIZING` evalúa `4.730` operaciones de `IBS_11ETF`; potencia >`0,85` para detectar mejora de `Sharpe` / cobertura estadísticamente separable.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** (1) Reversión de liquidez a corto plazo (`IBS <= 0,20`) en renta fija, crédito y materias primas opera bajo tasas libres de riesgo descorrelacionadas con equity en crisis; (2) Escalar a la mitad la exposición `IBS` cuando el estrés de volatilidad (`VIX > 1,15 * SMA20`) apenas estalla recorta las rachas de caídas secuenciales en crash bursátil.
- **Cómo podría refutarse:** Si `IBS_U20_BONOS_ORO_6ETF` rinde `<= 0` neto tras K66 + `2/5 bps` o correlaciona positivamente en cola con equity; o si el escalado `VIX` recorta retorno más que drawdown (no supera exposición constante ni permutación de días `0,5x`).

K68: no aplica — ETFs al contado con ajuste de exceso K66 (`risk_free_dtb3_prev`).
Diagnóstico de mecanismo: no aplica — 2 hipótesis prespecificadas sin búsqueda de grilla.
Pregunta 1: Serie mensual neta en `DESC` (`K66 + 2/5 bps` para ETFs; exceso neto sobre exposición constante `m_scaled - mean_scale * m_base` para VIX sizing) con BH (`q = 0,10`) sobre 2 pruebas; `REP` única sólo si pasa ambas puertas.
Pregunta 2: Exceso frente a placebo (`B = 400`, no-IBS / permutación aleatoria de flags `0,5x`) más correlación de cola izquierda (`20%`) y `ΔRet/MDD` sobre `IBS_U20_SECTORES_11ETF`.
Frecuencia: ~`16 ops/mes` en `IBS_U20_BONOS_ORO_6ETF` y `~32 ops/mes` en `IBS11_VIX_REGIMEN_SIZING`; se declarará `ops/mes`, `R neto/adv`, `Sharpe [IC90]`, `MDD`, `Ret/MDD` y episodios.
