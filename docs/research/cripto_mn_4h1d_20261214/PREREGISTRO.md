# Pre-registro: cripto_mn_4h1d_20261214 (`CRIPTO_MN_4H1D_20261214`, `3` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-14
Etapa del embudo: EF2/EF3 (`DESC < 2026-04-01` primero; lectura única congelada en `REP` SÓLO para pruebas que superen `BH q=0,10` + placebo `p<0,05` en `DESC`; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos `0/10/40 bps` con turnover real; §4/#11 lectura en dos preguntas).
Antecedentes: `docs/research/vias_rentabilidad_20261129/LIBRO_EVIDENCIA.json` (`CRIPTO_COMBO` `1D+4H` `Sh=1,73`, `OFI`, `CM4`); `NO_REPETIR`: `F-CRIPTO-OI-POSICIONAMIENTO-SIN-VENTAJA`, `F-CRIPTO-FUNDING-CARRY-PIT`.
Cambio respecto a falla previa: Se evita posicionamiento OI/funding y rupturas direccionales; se evalúan 3 factores cross-sectional **100% dollar-neutral** (top-6 largos vs bottom-6 cortos del top-30 líquido causal 30d sin sesgo de supervivencia en `data/crypto_binance_pit_4h`) con rebalanceo `24h` (`00:00 UTC`), descontando costos exactos sobre turnover real (`0/10/40 bps`): (1) `XS_TAKER_IMBALANCE_24H`, (2) `XS_SHORT_REVERSAL_VOL_ADJ_24H`, (3) `XS_MOM_7D_SKIP24H`.
Potencia previa: En `DESC` (`2020-10 → 2026-03`, ~`40–45` meses `A5 DESC`), rebalanceo diario `24h` (~`1.200+` rebalanceos), potencia suficiente para detectar Sharpe anualizado `>= 1,0` tras costos `10 bps`.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** (1) Flujo taker agresivo `24h` en perpetuos líquidos refleja presión institucional/desequilibrio de corto plazo; (2) Reversión de corto plazo ajustada por volatilidad captura provisión pasiva de liquidez entre altcoins líquidas; (3) Momentum `7d` con skip `24h` evita el rebote microestructural inmediato preservando deriva cross-sectional. Todos operan en cuentas neutrales en dólar aptas para `Lighter 0 bps` / `Binance Post-Only -> 15m`.
- **Cómo podría refutarse:** Si bajo costo `10 bps` (`fallback`) rinden Sharpe `<= 0` en `DESC`, colapsan bajo estrés `40 bps`, o no superan el placebo cross-sectional permutado (`B = 400`).

K68: no aplica (perpetuos spot/USDT continuos PIT sin empalme CME; corte estricto `< 2026-10-01`).
Diagnóstico de mecanismo: no aplica — 3 hipótesis prespecificadas sin grilla de parámetros.
Pregunta 1: Serie mensual neta en `DESC` (`10 bps` fallback y `0 bps` Lighter Post-Only) con corrección BH (`q = 0,10`) sobre 3 pruebas; lectura única congelada en `REP` únicamente para las ganadoras.
Pregunta 2: Exceso frente a placebo cross-sectional (`B = 400` permutaciones diarias de ranking manteniendo universo y volatilidad) más correlación frente a `CRIPTO_COMBO`.
Frecuencia: Rebalanceo diario `00:00 UTC` (~`30` rebalanceos/mes en universo top-30); el reporte declarará turnover diario promedio, retorno por costo `0/10/40 bps`, Sharpe mensual (`IC90`), `MDD`, episodios y correlación con `CRIPTO_COMBO`.
