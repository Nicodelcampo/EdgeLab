# Eventos institucionales, flujo de órdenes CME (`5–60 min`) y Binaria vs Lineal — Pre-registro (`DESC` A5)

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; cero `REP`, cero `HOLDOUT`).
Frecuencia: Gotobi `~3–5` días/mes por par; fin de mes Londres `~0,6–1` día/mes `DESC`; flujo CME `5–60 min` `20–200` ops/mes; cartera `1 h–1 D` `~10–30` ops/mes deduplicadas.

## Cambio respecto a falla previa
En `docs/research/binarias_ticks_spot_20261230/EXPLORACION.md` quedaron cerradas (`NO_REPETIR`) las señales micro continuas de Forex spot (`5 s–5 m`), porque los empates en futuros (`57–77 %`) y el spread/latencia `1 s` en spot destruyen todo salvo el flujo obligado de Tokio (`USDJPY SHORT_GOTOBI 00:55:00 UTC`). Este estudio no repite micro continuas de FX spot ni moneda fuerte contra débil: mide **cuatro ángulos nuevos** con datos ya publicados en Kaggle (`edgelab-dukascopy-m1-20261222`, `edgelab-cboe-vol-11-diario-20261228`, `edgelab-flujo-60s-20261226`):

1. **Bloque A — Derrame de Gotobi (`00:55 UTC`) a cruces del yen (M1 `2007–2026-09` `DESC`):**
   - Activos: `USDJPY` (control), `EURJPY`, `GBPJPY`, `AUDJPY`.
   - Comparación controlada en el mismo minuto: `GOTOBI` vs `NON_GOTOBI`.
   - Ventanas: pre-fix largo (`00:40 → 00:55 UTC`, `lat = 1 min` = entra `00:41`), post-fix corto (`00:56 → +5, +15, +30, +60 min` y `→ 07:00 UTC`, `lat = 1 min`).
   - Hipótesis: si el flujo de importadores japoneses es exclusivamente de USD, sólo `USDJPY` gana neto; si es de JPY, `EURJPY/GBPJPY/AUDJPY` replican la caída tras `00:55 UTC`.

2. **Bloque B — Fix de Londres (`16:00 UK`) condicionado a fin de mes / trimestre y desbalance bursátil (M1 `2007–2026-09` `DESC`):**
   - Previamente `M7_LONDON_FIX` midió *todos* los días juntos y dio `t <= 0,93` (`NO_REPETIR`). El rebalanceo de cobertura cambiaria de fondos institucionales ocurre principalmente el **último día hábil del mes (`EOM`) / trimestre (`EOQ`)** proporcional a la diferencia de rendimiento mensual de bolsa US (`USA500`) vs Europa/Reino Unido/Japón (`EUSIDXEUR`, `GBRIDXGBP`, `JPNIDXJPY`).
   - Pares: `EURUSD` (`USA500 − EUSIDXEUR`), `GBPUSD` (`USA500 − GBRIDXGBP`), `USDJPY` (`USA500 − JPNIDXJPY`).
   - Dirección teórica de rebalanceo: si US rindió más en el mes (`diff > 0`), los fondos extranjeros con activos US deben **vender USD** hacia `16:00 UK` (`EURUSD` y `GBPUSD` largos, `USDJPY` corto) y luego revertir post-fix.
   - Control: `EOM` vs `NON_EOM` en exactamente las mismas horas (`15:30→16:00 UK` pre-fix, y reversión `16:01→16:15/16:30/17:00 UK`, `lat = 1 min`).

3. **Bloque C — Order flow real CME (`edgelab-flujo-60s-20261226`, `NQ, ES, GC, 6E, 6B, 6J`, `2025-07..2026-09` `DESC`, `5–60 min`, `lat = 1 min`):**
   - Forex spot no tiene volumen agresivo; futuros CME sí. A `5–60 min` desaparece el empate discreto de `5 s`.
   - Dos reglas limpias en `RTH` (`09:30–15:30 NY`), cooldown igual al horizonte, `K85` por operación:
     - `OF_ABSORPTION`: en `5 min`, `|z_delta_5m| > 2,0` pero el retorno `5 min` se mueve **en contra** del delta o `< 0,25 × vol_5m` → entrar en contra del delta agotado (absorción pasiva).
     - `OF_EXHAUSTION_FADE` y `FOLLOW`: `|z_delta_5m| > 2,5` y `|ret_5m| > 1,5 × vol_5m` en la misma dirección → probar reversión y continuación en `h = 5, 15, 30, 60 min`, `lat = 1 min`.

4. **Bloque D — Comparador «Binaria vs Lineal» y cartera deduplicada `1 h–1 D` (`DESC`):**
   - Reglas representativas de alto WR en `USA500` / `USDJPY` / `USTBOND` con datos M1 + `cboe_11_volatility_daily_dev_ext2006.parquet`:
     - `NOCHE_ARRIBA` (tras día fuerte en `USA500`), `NOCHE_ARRIBA_CON_MIEDO` (`+ VIX alto`), `IBS_US2_1555` (`IBS < 0,2` en `USA500` → noche/siguiente cierre), `PANICO` (caída diaria fuerte + `VIX > 25`), `YEN_PAGO` (`USDJPY SHORT_GOTOBI 00:56 → 07:00 UTC`), `TESOROS_FIN_MES` (`USTBOND` últimos 3 días del mes), `SKEW25` (`SKEW` alto → día siguiente `USA500`).
   - Métricas comparativas: `n`, frecuencia deduplicada (días únicos), `WR`, skewness, `P05/P95`, payout de equilibrio (`pBE`), `EV` binario al `75 %, 80 %, 85 %, 90 %`, crecimiento `¼-Kelly` y MaxDD vs operar el mismo trade lineal (en unidades de retorno porcentual y `Sharpe` por operación), más matriz de correlación de señales diarias.

## Vara de supervivencia
- `t >= 2,5` por operación (K85 agrupado por sesión),
- signo positivo en meses pares e impares,
- signo positivo en primera y segunda mitad de años (`early/late`),
- y en binarias, `EV` positivo también con `payout = 85 %` (equilibrio `54,05 %`) y `90 %` (`52,63 %`).
- Ninguna regla de este estudio lee `REP` ni `HOLDOUT` (`>= 2026-10-01`).
