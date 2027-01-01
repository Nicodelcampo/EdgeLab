# E0 `DESC` A5 — Opciones reales propias de `IWM` (`IWM_options.parquet`) en `RTY` intradía (`M2K`)

Estado: EXPLORACION (**sólo `DESC` A5 `< 2026-09-30T22:00:00Z`**; cero `REP`, cero `HOLDOUT`, cero `HOLDOUT_SELLADO`).
Fecha: `2027-01-01`
Encaje: cuenta=prop_futuros_intradia; ops_mes=4.0; ops_rep=60; potencia_rep=0.70
Mecanismo: La cadena real de opciones de `IWM` (LambdaClass, foto causal `D-1 16:00 NY`, `2008–2025`) mide el miedo y el posicionamiento de dealers específicos de *small-caps*, no de mega-caps (`SPY`/`QQQ`). Se prueban 4 sensores propios de `IWM` sobre `RTY` (`M2K`) en las 2 ventanas más baratas (`POSIBLE` en `LUGAR.csv`: `18:05–09:25 NY` y `09:32–15:55 NY`, más sesión plana CME `18:05–15:55 NY`):
1. `IWM_SKEW25 >= p80(252d)`: asimetría `(p25 - c25) / iv30` propia de `IWM`, más su corte incremental `IWM_SKEW25_ONLY` (`IWM >= p80` y `SPY < p80`).
2. `IWM_PCR30 >= p80(252d)`: ratio volumen put/call con `DTE <= 30` en `IWM`.
3. Estrés relativo small-caps: `IWM_IV30 / SPY_IV30 >= p80(252d)` y pendiente invertida `IWM_IV7 / IWM_IV30 >= 1,05`.
4. `IWM_GEX_LOCAL_NEG` (gamma local ±2 % del spot de `IWM < 0`) como condicionador de reversión (`IBS_prev < 0,10` y `ret_prev < -0,5 * ATR20`) en `RTY`, contrastado contra `IWM_GEX_LOCAL_POS`.
Placebo: Exceso Welch (`EX_usd`, `t_ex`) respecto al retorno incondicional de `RTY` en la misma ventana y partición `DESC`, más control de redundancia (porcentaje de días compartidos con `PANICO` `VIX > 1,2*SMA10`, `IBS10` y `SPY_SKEW25 >= p80`).
Presupuesto_friccion: En `M2K` (`\$5/pt`), costo canónico `1× = \$2,88 RT` (`0,017` rangos) y estrés `2× = \$5,76 RT`. `LUGAR.csv` exige bruto mínimo `\$17,6/op` en `RTY 09:32–15:55` (`puntería 0,096`) y `\$15,5/op` en `RTY 18:05–09:25` (`0,118`).
E0_previo: La compuerta `tools/indagar_previo.py` frenó repetir flujos ya cerrados como `NO_REPETIR`: caja/subastas/recompras del Tesoro (`F-CAJA-TESORO-Y-GLD-INTRADIA-NO-PAGAN`, `F-LIQUIDACION-NETA-TESORO-CORTO-INDICES-NO`), compras/discursos Fed (`F-PAPERS-SSRN-OBLIGADOS-NO-PAGAN`, `F-DISCURSOS-FED-NO`), venta de opciones 1D (`F-VENDER-OPCIONES-DE-UN-DIA-NO`), gamma/paredes/0DTE/charm/vanna (`F-0DTE-VUELTA-30-MINUTOS-NO`, `F-CHARM-Y-PIN-CADENA-COMPLETA-NO`, `F-GAMMA-PAREDES-REGLAS-PROPIAS-NO`, `F-GEX-REGIMEN-DIRECCION-NO`), rotación/COT (`F-ATRAPADOS-RUSSELL-DOW-ORO-NO-PAGA`, `F-ROTACION-NASDAQ-DOW-RUSSELL-NO`) y `flujo_60s` (`F-FLUJO-60S-DIV-Y-ASIMETRIA-NO`). **Cambio de sensor/universo:** `IWM_options.parquet` nunca fue medida como señal/régimen intradía sobre `RTY` (sólo para vender opciones 1D en `riesgo_ajeno_20261230`), y en `SPY→ES/NQ` el GEX local ±2 % sí separó el régimen de `IBS10` (`F-IBS10-GEX-LOCAL-NEGATIVO`).

## Celdas congeladas E0 (`K = 14` + controles `ALL/POS`, sólo `DESC` A5)

### Bloque 1 — Sensores propios `IWM` standalone en `RTY` (`M2K`)
- `IWM_SKEW25_P80` → largo `NOC` (`18:05–09:25 NY`) y largo `RTH` (`09:32–15:55 NY`)
- `IWM_SKEW25_ONLY` (`IWM >= p80` y `SPY < p80`) → largo `NOC` y largo `RTH`
- `IWM_PCR30_P80` → largo `NOC` y largo `RTH`
- `IWM_SPY_IV_RATIO_P80` (`IWM_IV30 / SPY_IV30 >= p80`) → largo `NOC` y largo `RTH`
- `IWM_TERM_INV` (`IWM_IV7 / IWM_IV30 >= 1,05`) → largo `NOC` y largo `RTH`

### Bloque 2 — Régimen `IWM` GEX local ±2 % condicionando reversión en `RTY` (`M2K`)
- `IBS10` (`IBS_prev < 0,10`) en `RTY` (`RTH` y `SES 18:05–15:55 NY`): `ALL`, `GEX_NEG`, `GEX_POS`
- `CAIDA_05ATR` (`ret_prev < -0,5 * ATR20`) en `RTY` (`RTH` y `SES`): `GEX_NEG` vs `GEX_POS`

## Criterio E0 de paso a `PREREGISTRO_REP`
Para que una celda justifique gastar un `PREREGISTRO_REP` futuro (no se lee `REP` en este estudio):
1. `net2x_usd > 0` y `gross_usd >= \$15,5` (`NOC`) / `\$17,6` (`RTH`) según `LUGAR.csv`;
2. `EX_usd > 0` y `t_ex >= 1,65` contra el retorno incondicional `RTY` de la misma ventana en `DESC`;
3. `ea_2017_2021 > 0` y `la_2022_2025 > 0` (no muere post-2022) y `ex5_usd > 0`;
4. No ser redundante con `PANICO`, `IBS10` o `SPY_SKEW25 >= p80` (en `IWM_SKEW25_ONLY`, o separación `GEX_NEG` vs `GEX_POS`).
